# region imports
from AlgorithmImports import *
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA -- monthly stock momentum with a yearly profit lock, sized by REGIME.

    WHAT IT DOES
      1. Momentum ("STEADY"), first trading day of each month:
           universe : US common stocks (NYSE/Nasdaq/AMEX), price >= $10,
                      >= $20M traded per day, >= 240 of the last 252 closes
           score    : return from 12 months ago to 1 month ago
                      / volatility of daily returns over the last year
                      (rewards stocks that climbed smoothly, not in spikes)
           hold     : top 20 scores, equal dollars, until next month
      2. Size -- REGIME (switch REGIME = True). Once a month, check how
         momentum stocks as a group have been behaving, using the MTUM ETF
         (US momentum stocks) as the thermometer:
           calm     : MTUM's last-month swings are in the quietest 20% of the
                      last 5 years AND MTUM is up over the past 12 months
                      -> 100% of the account in the 20 stocks
           stressed : swings in the wildest 20% of the last 5 years OR MTUM
                      down over the past 12 months -> 35%
           normal   : anything else -> 70%
         The rest sits in T-bills (BIL). REGIME = False -> always MOM_SIZE (70%).
      3. Yearly lock: once the account is up YEAR_LOCK for the calendar year,
         sell everything and hold the 11 S&P sector ETFs (equal weight, whole
         account) until Jan 1, then back to momentum.

    BACKTESTS (QC, 2017-01 -> 2026-06, $1M start)
      plain momentum (no lock, full size)   24.9%/yr  Sharpe 0.64  worst -55.9%
      lock 30%, full size                   25.2%/yr  Sharpe 0.75  worst -42.9%
      lock 35%, 70% size                    23.5%/yr  Sharpe 0.83  worst -30.8%
      lock 30%, 70% size  (CHIMERA-70)      24.0%/yr  Sharpe 0.86  worst -30.8%
      lock 30%, REGIME                      pending
      REGIME research (Primordial, regime_sizer.py, US momentum winners):
      vs a fixed size with the same return, worst drop smaller in all three
      periods (1927-89 -50% vs -61%, 1990-2016 -29% vs -42%, 2017-26 -18% vs
      -28%) at about the same return. NOT PROVEN: its Sharpe edge failed the
      luck test (p = 0.15). Research used Ken French's winners series; this
      file uses MTUM (history from 2013) as the closest live substitute.

    TESTED AND REJECTED (kept as switches, leave OFF)
      VOL_TARGET     scale to the top 20's volatility: 18.9%/yr, worst -51.7%
      MARKET_FILTER  T-bills when SPY < 200-day average: 15.3%/yr, worst -57.3%
      Also failed in research (not in this file): futures trend, attention
      fade, stop-loss + buy-back rules, ~3,800 early-warning rules, momentum
      gap, residual / frog-in-the-pan / 52-week-high momentum, value blend,
      industry rotation combos, profit guards, drawdown dimmers (DDCTRL, DD2).
    """

    # ---- switches
    VOL_TARGET = 0.00         # REJECTED -- leave 0 (off)
    MAX_LEV = 1.5             # cap on exposure when VOL_TARGET is on
    MARKET_FILTER = False     # REJECTED -- leave False (off)
    YEAR_LOCK = 0.30          # 0 = off; once the account is up 30% this calendar
                              # year, sell momentum and hold the S&P sector ETFs
                              # (equal weight) until Jan 1, then momentum again
    MOM_SIZE = 0.70           # size when REGIME is off (and the "normal" size)
    REGIME = True             # True = size by regime; False = CHIMERA-70
    CALM, NORMAL, STRESS = 1.00, 0.70, 0.35   # momentum share per regime
    RANK_DAYS, RANK_MIN = 1260, 756           # compare swings to last 5y (min 3y)
    SECTORS = ["XLK", "XLF", "XLV", "XLY", "XLP", "XLE", "XLI", "XLB",
               "XLU", "XLRE", "XLC"] # where the lock parks the account

    # ---- momentum
    TOP, MIN_PRICE, MIN_DV = 20, 10.0, 20e6
    LOOKBACK, SKIP, MIN_BARS = 252, 22, 240
    VOL_DAYS, SMA_DAYS = 126, 200

    def initialize(self):
        self.set_start_date(2017, 1, 1)
        self.set_end_date(2026, 6, 1)
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE,
                                 AccountType.MARGIN)
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED

        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.mtum = self.add_equity("MTUM", Resolution.DAILY).symbol   # regime thermometer
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        self.sectors = [self.add_equity(t, Resolution.DAILY).symbol for t in self.SECTORS]
        self.cur_year, self.year_start, self.locked = None, None, False

        self.last_month = -1
        self.targets, self.pending = [], False
        self.add_universe(self.select_coarse, self.select_fine)

    # ------------------------------------------------------------ universe
    def select_coarse(self, coarse):
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        return [c.symbol for c in coarse if c.has_fundamental_data
                and c.price >= self.MIN_PRICE and c.dollar_volume >= self.MIN_DV]

    def select_fine(self, fine):
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        self.last_month = self.time.month
        stocks = [f.symbol for f in fine
                  if f.security_reference.security_type == "ST00000001"
                  and f.security_reference.exchange_id in ("NYS", "NAS", "ASE")]
        if not stocks:
            return Universe.UNCHANGED
        hist = self.history(stocks, self.LOOKBACK + 1, Resolution.DAILY)
        if hist.empty or "close" not in hist:
            return Universe.UNCHANGED
        closes = hist["close"].unstack(level=0)
        scores = {}
        for sym in closes.columns:
            c = closes[sym].dropna()
            if len(c) < self.MIN_BARS:
                continue
            vol = c.pct_change().dropna().std() * np.sqrt(252)
            if vol and np.isfinite(vol) and vol > 0:
                scores[sym] = (c.iloc[-self.SKIP] / c.iloc[0] - 1.0) / vol
        if len(scores) < 100:
            return Universe.UNCHANGED
        self.targets = sorted(scores, key=scores.get, reverse=True)[:self.TOP]
        self.pending = True
        # keep the closes for the volatility switch
        self.target_closes = closes[self.targets].iloc[-self.VOL_DAYS - 1:]
        return self.targets

    # ------------------------------------------------------------- sizing
    def regime(self):
        """Momentum share for this month: calm 100%, normal 70%, stressed 35%."""
        if not self.REGIME:
            return self.MOM_SIZE, "regime off"
        h = self.history(self.mtum, self.RANK_DAYS + 300, Resolution.DAILY)
        if h.empty or "close" not in h:
            return self.NORMAL, "regime: no MTUM data -> normal"
        c = h["close"].unstack(level=0).iloc[:, 0].dropna()
        vol = c.pct_change().rolling(21).std().dropna()      # last-month swings
        win = vol.iloc[-self.RANK_DAYS:]
        if len(win) < self.RANK_MIN or len(c) < 253:
            return self.NORMAL, "regime: not enough history -> normal"
        rank = float((win <= win.iloc[-1]).mean())            # 0 = quietest, 1 = wildest
        yr = c.iloc[-1] / c.iloc[-253] - 1                    # MTUM past 12 months
        why = f"swings rank {rank:.0%}, MTUM 12m {yr:+.0%}"
        if rank >= 0.80 or yr <= 0:
            return self.STRESS, f"STRESSED ({why})"
        if rank <= 0.20:
            return self.CALM, f"CALM ({why})"
        return self.NORMAL, f"normal ({why})"

    def exposure(self):
        """Extra scaling from the rejected switches (1.0 when they are off)."""
        expo, note = 1.0, ""
        if self.MARKET_FILTER:
            h = self.history(self.spy, self.SMA_DAYS, Resolution.DAILY)
            if not h.empty and "close" in h:
                c = h["close"].values
                if c[-1] < c.mean():
                    return 0.0, "SPY below 200d -> out"
        if self.VOL_TARGET > 0:
            r = self.target_closes.pct_change().dropna(how="all").mean(axis=1)
            vol = r.std() * np.sqrt(252)
            if vol and np.isfinite(vol) and vol > 0:
                expo = min(self.VOL_TARGET / vol, self.MAX_LEV)
                note = f"basket vol {vol:.0%}"
        return expo, note

    # ------------------------------------------------------------- trading
    def year_lock(self):
        """Returns True while the year's gain is locked in sector ETFs."""
        tpv = self.portfolio.total_portfolio_value
        if self.time.year != self.cur_year:                 # new year: reset
            self.cur_year, self.year_start = self.time.year, tpv
            if self.locked:
                self.locked = False
                self.pending = bool(self.targets)            # back to momentum
                self.log(f"{self.time.date()}: new year -> momentum again")
            return False
        if self.locked or self.YEAR_LOCK <= 0:
            return self.locked
        ytd = tpv / self.year_start - 1
        if ytd >= self.YEAR_LOCK:
            live = [s for s in self.sectors if self.securities[s].price > 0]
            for kvp in self.portfolio:
                if kvp.value.invested and kvp.key not in live:
                    self.liquidate(kvp.key)
            self.set_holdings([PortfolioTarget(s, 1.0 / len(live)) for s in live])
            self.locked, self.pending = True, False
            self.log(f"{self.time.date()}: up {ytd:.0%} this year -> "
                     f"locked into {len(live)} sector ETFs until Jan 1")
        return self.locked

    def on_data(self, data):
        if self.is_warming_up:
            return
        if self.year_lock():
            self.pending = False
            return
        if not self.pending:
            return
        if not all(data.contains_key(s) and data[s] is not None for s in self.targets):
            return
        self.pending = False
        size, rnote = self.regime()
        expo, note = self.exposure()
        share = min(1.0, size * expo)
        wanted = set(self.targets) if share > 0 else set()
        for kvp in self.portfolio:
            sym, h = kvp.key, kvp.value
            if h.invested and sym not in wanted and sym != self.bil:
                self.liquidate(sym)
        orders = [PortfolioTarget(s, share / len(self.targets)) for s in wanted]
        orders.append(PortfolioTarget(self.bil, max(0.0, 1.0 - share)))
        self.set_holdings(orders)
        self.log(f"{self.time.date()}: momentum {share:.0%} -- {rnote} {note}")

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol not in (self.bil, self.mtum) and not self.locked:
                self.liquidate(sec.symbol)
