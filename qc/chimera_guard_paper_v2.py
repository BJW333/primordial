# region imports
from AlgorithmImports import *
import json
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA-REGIME-GUARD -- monthly stock momentum with a yearly profit lock,
    sized by REGIME, spare money in the GUARD sleeve.  FINAL (2026-11-03).
    PAPER v2 (2026-11-06): live Nov-2026 rebalance bought only 1 of 20 picks
      (readiness was checked per data batch, and MAX_WAIT counted batches,
      not days). Fixed: price seeder, readiness = has a price, wait counted in
      days, never trade with fewer than TOP/2 picks priced, new STATE_KEY.
    PAPER-READY version: same strategy, plus four live-trading fixes
      1. a stock with no price no longer blocks the monthly rebalance
         (waits up to MAX_WAIT days, then trades the stocks that have prices)
      2. year start / lock state / last rebalance month are saved to the
         ObjectStore in live mode, so a restart mid-year keeps the lock right
         and does not re-trade a month already traded
      3. only trades picks made THIS month (no January double rebalance with
         December's stale picks)
      4. YEAR log and lock threshold measured from Dec 31's close (true
         calendar year)
    BROKERAGE: QC paper trading works as is. For Alpaca paper, change the
    set_brokerage_model line to BrokerageName.ALPACA.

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
         The rest sits in the SLEEVE. GUARD (used): gold (GLD) when calm or
         normal; when STRESSED, managed futures (KMLM) if KMLM beat T-bills
         over the last 12 months, otherwise T-bills (BIL). Gold gets sold
         with everything in panics (Oct 2008, Mar 2020), so stress = cash.
         Other SLEEVE options kept for testing: "BIL", "GLD", "TREND", "SWITCH".
         REGIME = False -> always MOM_SIZE (70%).
      3. Yearly lock: once the account is up YEAR_LOCK for the calendar year,
         sell everything and hold the 11 S&P sector ETFs (equal weight, whole
         account) until Jan 1, then back to momentum.

    BACKTESTS (QC, 2017-01 -> 2026-06, $1M start)
      plain momentum (no lock, full size)   24.9%/yr  Sharpe 0.64  worst -55.9%
      lock 30%, full size                   25.2%/yr  Sharpe 0.75  worst -42.9%
      lock 35%, 70% size                    23.5%/yr  Sharpe 0.83  worst -30.8%
      lock 30%, 70% size  (CHIMERA-70)      24.0%/yr  Sharpe 0.86  worst -30.8%
      lock 30%, REGIME, T-bill sleeve       24.1%/yr  Sharpe 0.95  worst -19.1%
      REGIME robustness (25/75, stress 50%) 24.6%/yr  Sharpe 0.93  worst -23.8%
      ... gold sleeve                       27.0%/yr  Sharpe 1.02  worst -23.6%
      ... TREND sleeve (gold/KMLM)          27.1%/yr  Sharpe 1.02  worst -23.6%
      ... GUARD sleeve  (THIS SETUP)        25.7%/yr  Sharpe 0.98  worst -19.4%
      This setup by year (vs SPY): 2017 +38/+22, 2018 -10/-5, 2019 +31/+32,
      2020 +36/+18, 2021 +61/+30, 2022 -5/-18, 2023 +4/+26, 2024 +38/+25,
      2025 +31/+18, 2026 (Jan-May) +36/+11.  $1M -> $8.66M.
      Lock basket (lock_lab.py, 234 windows 2000-2025): the 11 sectors tied SPY
      for best average return; nothing passed. Sectors-above-10-month-average
      (EWF) cut the worst case from -34% to -8% for ~1 pt less per lock.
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
    SLEEVE = "GUARD"          # "GUARD" (used), "BIL", a ticker ("GLD",...), "TREND", "SWITCH"
    CALM, NORMAL, STRESS = 1.00, 0.70, 0.35   # momentum share per regime
    RANK_DAYS, RANK_MIN = 1260, 756           # compare swings to last 5y (min 3y)
    MAX_WAIT = 3              # days to wait for missing prices before trading anyway
    STATE_KEY = "chimera_guard_state_v2"   # v2: fresh state so November re-trades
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
        # FIX: give every newly added stock its last known price right away
        self.set_security_initializer(BrokerageModelSecurityInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED

        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.mtum = self.add_equity("MTUM", Resolution.DAILY).symbol   # regime thermometer
        dynamic = self.SLEEVE in ("GUARD", "TREND", "SWITCH")
        self.alt = (self.add_equity(self.SLEEVE, Resolution.DAILY).symbol
                    if self.SLEEVE != "BIL" and not dynamic else None)
        self.gld = self.add_equity("GLD", Resolution.DAILY).symbol if dynamic else None
        self.kmlm = self.add_equity("KMLM", Resolution.DAILY).symbol if dynamic else None
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        self.sectors = [self.add_equity(t, Resolution.DAILY).symbol for t in self.SECTORS]
        self.cur_year, self.year_start, self.locked = None, None, False

        self.last_month = -1
        self.targets, self.pending = [], False
        self.targets_month = None     # (year, month) the current picks were made
        self.traded_month = None      # (year, month) of the last momentum rebalance
        self.wait_days, self.last_tpv = 0, None
        self.wait_date = None
        self.load_state()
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
        scores = {}
        for i in range(0, len(stocks), 200):          # chunked: fits in 1GB RAM
            hist = self.history(stocks[i:i + 200], self.LOOKBACK + 1, Resolution.DAILY)
            if hist.empty or "close" not in hist:
                continue
            closes = hist["close"].unstack(level=0)
            for sym in closes.columns:
                c = closes[sym].dropna()
                if len(c) < self.MIN_BARS:
                    continue
                vol = c.pct_change().dropna().std() * np.sqrt(252)
                if vol and np.isfinite(vol) and vol > 0:
                    scores[sym] = (c.iloc[-self.SKIP] / c.iloc[0] - 1.0) / vol
            del hist, closes
        if len(scores) < 100:
            return Universe.UNCHANGED
        self.targets = sorted(scores, key=scores.get, reverse=True)[:self.TOP]
        self.targets_month = (self.time.year, self.time.month)
        self.pending, self.wait_days, self.wait_date = True, 0, None
        self.target_closes = None   # only used by the rejected VOL_TARGET switch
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
            prev = self.last_tpv if self.last_tpv is not None else tpv   # Dec 31 close
            if self.cur_year is not None and self.year_start:
                self.log(f"YEAR {self.cur_year}: {prev / self.year_start - 1:+.1%}")
            self.cur_year, self.year_start = self.time.year, prev
            if self.locked:
                self.locked = False
                self.pending = True                          # back to momentum (fresh picks only)
                self.log(f"{self.time.date()}: new year -> momentum again")
            self.save_state()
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
            self.save_state()
        return self.locked

    def on_data(self, data):
        if self.is_warming_up:
            return
        self.trade(data)
        self.last_tpv = self.portfolio.total_portfolio_value

    def trade(self, data):
        if self.year_lock():
            self.pending = False
            return
        if not self.pending:
            return
        now = (self.time.year, self.time.month)
        if self.targets_month != now or self.traded_month == now:
            self.pending = False             # stale picks, or this month already traded
            return
        # FIX: a pick is ready if it HAS a price (seeded or traded), not only if
        # it happens to be in this exact data batch
        ready = [s for s in self.targets
                 if s in self.securities and self.securities[s].price > 0]
        new_day = self.wait_date != self.time.date()
        if len(ready) < len(self.targets) and self.wait_days < self.MAX_WAIT:
            if new_day:                      # FIX: count DAYS, not data batches
                self.wait_date = self.time.date()
                self.wait_days += 1
            return
        if len(ready) < self.TOP // 2:       # FIX: never pile into a handful of stocks
            if new_day:
                self.wait_date = self.time.date()
                self.log(f"{self.time.date()}: only {len(ready)}/{len(self.targets)} "
                         f"picks priced -> not trading yet")
            return
        self.pending = False
        size, rnote = self.regime()
        expo, note = self.exposure()
        share = min(1.0, size * expo)
        sleeve = self.sleeve(size)
        wanted = set(ready) if share > 0 else set()
        for kvp in self.portfolio:
            sym, h = kvp.key, kvp.value
            if h.invested and sym not in wanted and sym != sleeve:
                self.liquidate(sym)
        orders = [PortfolioTarget(s, share / len(ready)) for s in wanted]
        orders.append(PortfolioTarget(sleeve, max(0.0, 1.0 - share)))
        self.set_holdings(orders)
        self.traded_month = now
        self.save_state()
        skipped = len(self.targets) - len(ready)
        self.log(f"{self.time.date()}: momentum {share:.0%} -- {rnote} {note}"
                 f" | sleeve {sleeve.value}" + (f" | {skipped} picks skipped (no price)" if skipped else ""))

    # ------------------------------------------------------------- live state
    def save_state(self):
        if not self.live_mode:
            return
        self.object_store.save(self.STATE_KEY, json.dumps({
            "cur_year": self.cur_year, "year_start": self.year_start,
            "locked": self.locked, "traded_month": self.traded_month}))

    def load_state(self):
        if not self.live_mode or not self.object_store.contains_key(self.STATE_KEY):
            return
        d = json.loads(self.object_store.read(self.STATE_KEY))
        self.cur_year, self.year_start = d.get("cur_year"), d.get("year_start")
        self.locked = bool(d.get("locked", False))
        tm = d.get("traded_month")
        self.traded_month = tuple(tm) if tm else None
        self.log(f"restored state: year {self.cur_year}, start {self.year_start}, "
                 f"locked {self.locked}, last rebalance {self.traded_month}")

    def sleeve(self, size):
        """Where the money not in momentum goes."""
        if self.SLEEVE == "GUARD":
            if size == self.STRESS:
                kr, br = self.yr(self.kmlm), self.yr(self.bil)
                return self.kmlm if kr is not None and kr > (br or 0.0) else self.bil
            return self.gld if self.securities[self.gld].price > 0 else self.bil
        if self.SLEEVE == "TREND":
            return self.trend_pick()
        if self.SLEEVE == "SWITCH":
            if size == self.STRESS and self.securities[self.kmlm].price > 0:
                return self.kmlm
            return self.gld if self.securities[self.gld].price > 0 else self.bil
        if self.alt is not None and self.securities[self.alt].price > 0:
            return self.alt
        return self.bil

    def yr(self, sym):
        """12-month return, or None if under a year of data."""
        if self.securities[sym].price <= 0:
            return None
        h = self.history(sym, 253, Resolution.DAILY)
        if h.empty or "close" not in h:
            return None
        c = h["close"].unstack(level=0).iloc[:, 0].dropna()
        return c.iloc[-1] / c.iloc[0] - 1 if len(c) >= 250 else None

    def trend_pick(self):
        """GLD or KMLM, whichever rose more over 12 months, if it beat T-bills."""
        best, best_r = self.bil, self.yr(self.bil)
        best_r = -1.0 if best_r is None else best_r
        for sym in (self.gld, self.kmlm):
            r = self.yr(sym)
            if r is not None and r > best_r:
                best, best_r = sym, r
        return best

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol not in (self.bil, self.mtum, self.alt,
                                                   self.gld, self.kmlm) \
                    and not self.locked:
                self.liquidate(sec.symbol)

    def on_end_of_algorithm(self):
        tpv = self.portfolio.total_portfolio_value
        self.save_state()
        if self.year_start:
            self.log(f"YEAR {self.cur_year} (to date): {tpv / self.year_start - 1:+.1%}")