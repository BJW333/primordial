# region imports
from AlgorithmImports import *
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA -- monthly stock momentum with a yearly profit lock, sized to 70%,
    plus optional drawdown control (DD_CTRL).

    WHAT IT DOES
      1. Momentum ("STEADY"), first trading day of each month:
           universe : US common stocks (NYSE/Nasdaq/AMEX), price >= $10,
                      >= $20M traded per day, >= 240 of the last 252 closes
           score    : return from 12 months ago to 1 month ago
                      / volatility of daily returns over the last year
                      (rewards stocks that climbed smoothly, not in spikes)
           hold     : top 20 scores, equal dollars, until next month
      2. Size: MOM_SIZE (70%) of the account goes into the 20 stocks; the rest
         sits in T-bills (BIL). QC pays no interest on idle cash.
      3. Drawdown control (DD_CTRL > 0): each day, momentum share =
         MOM_SIZE x (1 - drawdown / DD_CTRL), where drawdown = account below
         its high since Jan 1. Rebalanced only when the target moves 5+ points.
         Shrinks as losses grow, buys back automatically as the account
         recovers. Back to MOM_SIZE every Jan 1. 0 = off.
      4. Yearly lock: once the account is up YEAR_LOCK for the calendar year,
         sell everything and hold the 11 S&P sector ETFs (equal weight, whole
         account) until Jan 1, then back to momentum.

    BACKTESTS (QC, 2017-01 -> 2026-06, $1M start)
      plain momentum (no lock, full size)   24.9%/yr  Sharpe 0.64  worst -55.9%
      lock 30%, full size                   25.2%/yr  Sharpe 0.75  worst -42.9%
      lock 35%, 70% size                    23.5%/yr  Sharpe 0.83  worst -30.8%
      lock 30%, 70% size  (CHIMERA-70)      24.0%/yr  Sharpe 0.86  worst -30.8%
      + DD_CTRL 0.30                        pending
      DD_CTRL research (Primordial, buyback_lab.py): best of 8 buy-back
      switches on 1927-1989; beat plain 70% on untouched 1990-2016 and
      2017-2026 (Sharpe 1.11 -> 1.17, worst -27.4% -> -19.6%).

    TESTED AND REJECTED (kept as switches, leave OFF)
      VOL_TARGET     scale to the top 20's volatility: 18.9%/yr, worst -51.7%
      MARKET_FILTER  T-bills when SPY < 200-day average: 15.3%/yr, worst -57.3%
      Also failed in research (not in this file): futures trend, attention
      fade, stop-loss + buy-back rules, ~3,800 early-warning rules (price,
      economic, crowding, beta), momentum gap, residual / frog-in-the-pan /
      52-week-high momentum, value blend, industry rotation combos.
    """

    # ---- switches
    VOL_TARGET = 0.00         # REJECTED -- leave 0 (off)
    MAX_LEV = 1.5             # cap on exposure when VOL_TARGET is on
    MARKET_FILTER = False     # REJECTED -- leave False (off)
    YEAR_LOCK = 0.30          # 0 = off; once the account is up 30% this calendar
                              # year, sell momentum and hold the S&P sector ETFs
                              # (equal weight) until Jan 1, then momentum again
    MOM_SIZE = 0.70           # share of the account in the 20 momentum stocks;
                              # the rest sits in T-bills (BIL). 1.0 = full size
    DD_CTRL = 0.30            # 0 = off; momentum share hits 0 when the account
                              # is this far below its high since Jan 1
    DD_STEP = 0.05            # only rebalance when the target share moves this much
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
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        self.sectors = [self.add_equity(t, Resolution.DAILY).symbol for t in self.SECTORS]
        self.cur_year, self.year_start, self.locked = None, None, False
        self.year_peak, self.share = None, self.MOM_SIZE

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
    def exposure(self):
        """Fraction of the account to put in the top 20 this month."""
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
            self.cur_year, self.year_start, self.year_peak = self.time.year, tpv, tpv
            if self.share != self.MOM_SIZE:
                self.share = self.MOM_SIZE
                self.pending = bool(self.targets)            # back to full size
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

    def place(self, share, expo=1.0):
        """Momentum stocks at `share` of the account (equal weight), rest BIL."""
        names = [s for s in self.targets if self.securities[s].price > 0]
        wanted = set(names) if share * expo > 0 else set()
        for kvp in self.portfolio:
            sym, h = kvp.key, kvp.value
            if h.invested and sym not in wanted and sym != self.bil:
                self.liquidate(sym)
        orders = [PortfolioTarget(s, share * expo / len(names)) for s in wanted]
        orders.append(PortfolioTarget(self.bil, max(0.0, 1.0 - share * expo)))
        self.set_holdings(orders)

    def drawdown_control(self):
        """Daily: shrink / regrow the momentum share with the year's drawdown."""
        tpv = self.portfolio.total_portfolio_value
        self.year_peak = max(self.year_peak, tpv)
        if self.DD_CTRL <= 0 or not self.targets:
            return
        dd = 1 - tpv / self.year_peak
        tgt = self.MOM_SIZE * max(0.0, 1 - dd / self.DD_CTRL)
        if abs(tgt - self.share) >= self.DD_STEP:
            self.log(f"{self.time.date()}: drawdown {dd:.1%} -> momentum share "
                     f"{self.share:.0%} -> {tgt:.0%}")
            self.share = tgt
            if not self.pending:
                self.place(self.share)

    def on_data(self, data):
        if self.is_warming_up:
            return
        if self.year_lock():
            self.pending = False
            return
        self.drawdown_control()
        if not self.pending:
            return
        if not all(data.contains_key(s) and data[s] is not None for s in self.targets):
            return
        self.pending = False
        expo, note = self.exposure()
        self.place(self.share, expo)
        self.log(f"{self.time.date()}: rebalance, momentum share {self.share * expo:.0%} {note}")

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol != self.bil and not self.locked:
                self.liquidate(sec.symbol)
