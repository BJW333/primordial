# region imports
from AlgorithmImports import *
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA LAB -- CHIMERA-REGIME plus two new stock-selection switches, and
    a switch to run on the NEVER-TESTED years 2007-2016.

    WHY: the losing years (2018, 2022, weak 2023) are leadership flips. The
    20 stocks are secretly one bet (all growth/tech in late 2018 and Jan 2022,
    energy/defensive in early 2023), and a 12-month ranking keeps holding
    yesterday's leaders for months after the flip. Sizing and timing rules
    can't fix WHAT we hold. These switches change the stock list instead.

    NEW SWITCHES (all off = CHIMERA-REGIME exactly)
      SPEED_BLEND  rank stocks on the AVERAGE of two rankings: the usual
                   12-month score and a 6-month score (6 months ago -> 1 month
                   ago, / volatility). New leaders after a flip show up in the
                   6-month ranking months sooner. (Jegadeesh-Titman 6-month
                   momentum; Goulding-Harvey-Mazzoleni: blending speeds beats
                   either speed alone.)
      TREND_SWAP   every Friday, any holding that closed below its own
                   50-day average is SWAPPED for the next-best-ranked stock
                   that is above its 50-day average. Money never leaves the
                   market (every stop-loss we tested died by going to cash and
                   missing rebounds) -- broken leaders are replaced by
                   working ones. If no replacement qualifies, the stock stays.
      HOLDOUT      True = run 2007-07 -> 2016-12, years never used in any test
                   (includes 2008 and the 2009 momentum crash). MTUM starts
                   2013, so REGIME sits at 70% (normal) until it has 3 years
                   of history -- set REGIME = False for clean holdout runs.

    PLAN (pass rules fixed before running)
      H0  HOLDOUT=True, REGIME=False, SPEED_BLEND=False, TREND_SWAP=False
      H1  same + SPEED_BLEND=True
      H2  same + TREND_SWAP=True
      An idea passes if, vs H0: Sharpe higher AND worst drop smaller AND
      CAGR no more than 2 points lower. A passing idea then runs on
      2017-2026 with REGIME on, vs CHIMERA-REGIME (24.1% / 0.95 / -19.1%).

    BASE STRATEGY (unchanged)
      Momentum ("STEADY"), first trading day of each month: US common stocks,
      price >= $10, >= $20M/day, >= 240 of 252 closes; score = 12-1 month
      return / 1-year volatility; top 20, equal weight. REGIME (MTUM): calm
      100% / normal 70% / stressed 35% momentum, rest BIL. Yearly lock: up
      30% -> 11 sector ETFs until Jan 1.

    BACKTESTS (QC, 2017-01 -> 2026-06, $1M start)
      lock 30%, 70% size  (CHIMERA-70)      24.0%/yr  Sharpe 0.86  worst -30.8%
      lock 30%, REGIME  (CHIMERA-REGIME)    24.1%/yr  Sharpe 0.95  worst -19.1%
      REGIME robustness (25/75, stressed 50%) 24.6%/yr Sharpe 0.93 worst -23.8%
    """

    # ---- new switches
    HOLDOUT = True            # True = 2007-07 -> 2016-12 (never-tested years)
    SPEED_BLEND = False       # average of 12-month and 6-month rankings
    TREND_SWAP = False        # weekly: swap holdings below their 50-day average
    POOL = 60                 # ranked stocks kept subscribed as swap candidates
    SWAP_SMA = 50

    # ---- switches
    VOL_TARGET = 0.00         # REJECTED -- leave 0 (off)
    MAX_LEV = 1.5
    MARKET_FILTER = False     # REJECTED -- leave False (off)
    YEAR_LOCK = 0.30
    MOM_SIZE = 0.70
    REGIME = False            # set True for 2017-2026 runs (needs MTUM history)
    CALM, NORMAL, STRESS = 1.00, 0.70, 0.35
    RANK_DAYS, RANK_MIN = 1260, 756
    SECTORS = ["XLK", "XLF", "XLV", "XLY", "XLP", "XLE", "XLI", "XLB",
               "XLU", "XLRE", "XLC"]

    # ---- momentum
    TOP, MIN_PRICE, MIN_DV = 20, 10.0, 20e6
    LOOKBACK, SKIP, MIN_BARS = 252, 22, 240
    VOL_DAYS, SMA_DAYS = 126, 200

    def initialize(self):
        if self.HOLDOUT:
            self.set_start_date(2007, 7, 1)
            self.set_end_date(2016, 12, 31)
        else:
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
        self.mtum = self.add_equity("MTUM", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        self.sectors = [self.add_equity(t, Resolution.DAILY).symbol for t in self.SECTORS]
        self.cur_year, self.year_start, self.locked = None, None, False

        self.last_month = -1
        self.targets, self.ranked, self.pending = [], [], False
        self.cur_share, self.last_swap = 0.0, None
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
        s12, s6 = {}, {}
        for sym in closes.columns:
            c = closes[sym].dropna()
            if len(c) < self.MIN_BARS:
                continue
            vol = c.pct_change().dropna().std() * np.sqrt(252)
            if vol and np.isfinite(vol) and vol > 0:
                s12[sym] = (c.iloc[-self.SKIP] / c.iloc[0] - 1.0) / vol
                s6[sym] = (c.iloc[-self.SKIP] / c.iloc[-127] - 1.0) / vol
        if len(s12) < 100:
            return Universe.UNCHANGED
        if self.SPEED_BLEND:
            r12 = pd.Series(s12).rank(ascending=False)
            r6 = pd.Series(s6).rank(ascending=False)
            score = -(r12 + r6) / 2.0                          # higher = better
        else:
            score = pd.Series(s12)
        self.ranked = list(score.sort_values(ascending=False).index[:self.POOL])
        self.targets = self.ranked[:self.TOP]
        self.pending = True
        self.target_closes = closes[self.targets].iloc[-self.VOL_DAYS - 1:]
        return self.ranked if self.TREND_SWAP else self.targets

    # ------------------------------------------------------------- sizing
    def regime(self):
        """Momentum share for this month: calm 100%, normal 70%, stressed 35%."""
        if not self.REGIME:
            return self.MOM_SIZE, "regime off"
        h = self.history(self.mtum, self.RANK_DAYS + 300, Resolution.DAILY)
        if h.empty or "close" not in h:
            return self.NORMAL, "regime: no MTUM data -> normal"
        c = h["close"].unstack(level=0).iloc[:, 0].dropna()
        vol = c.pct_change().rolling(21).std().dropna()
        win = vol.iloc[-self.RANK_DAYS:]
        if len(win) < self.RANK_MIN or len(c) < 253:
            return self.NORMAL, "regime: not enough history -> normal"
        rank = float((win <= win.iloc[-1]).mean())
        yr = c.iloc[-1] / c.iloc[-253] - 1
        why = f"swings rank {rank:.0%}, MTUM 12m {yr:+.0%}"
        if rank >= 0.80 or yr <= 0:
            return self.STRESS, f"STRESSED ({why})"
        if rank <= 0.20:
            return self.CALM, f"CALM ({why})"
        return self.NORMAL, f"normal ({why})"

    def exposure(self):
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
        tpv = self.portfolio.total_portfolio_value
        if self.time.year != self.cur_year:
            if self.cur_year is not None:
                self.log(f"YEAR {self.cur_year}: {tpv / self.year_start - 1:+.1%}")
            self.cur_year, self.year_start = self.time.year, tpv
            if self.locked:
                self.locked = False
                self.pending = bool(self.targets)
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

    def trend_swap(self):
        """Swap holdings below their 50-day average for the next-best ranked
        stocks that are above theirs. Money stays in the market."""
        pool = [s for s in self.ranked
                if self.securities.contains_key(s) and self.securities[s].price > 0]
        if len(pool) < self.TOP:
            return
        h = self.history(pool, self.SWAP_SMA, Resolution.DAILY)
        if h.empty or "close" not in h:
            return
        closes = h["close"].unstack(level=0)
        last, sma = closes.iloc[-1], closes.mean()
        above = {s for s in closes.columns if pd.notna(last[s]) and last[s] >= sma[s]}
        held = [s for s in self.targets]
        broken = [s for s in held if s in closes.columns and s not in above]
        spares = [s for s in pool if s not in held and s in above]
        swaps = list(zip(broken, spares))
        if not swaps:
            return
        for out_s, in_s in swaps:
            held[held.index(out_s)] = in_s
            self.liquidate(out_s)
        self.targets = held
        w = self.cur_share / len(self.targets)
        self.set_holdings([PortfolioTarget(in_s, w) for _, in_s in swaps])
        self.log(f"{self.time.date()}: trend swap " + ", ".join(
            f"{o.value}->{i.value}" for o, i in swaps))

    def on_data(self, data):
        if self.is_warming_up:
            return
        if self.year_lock():
            self.pending = False
            return
        if self.pending:
            if not all(data.contains_key(s) and data[s] is not None for s in self.targets):
                return
            self.pending = False
            size, rnote = self.regime()
            expo, note = self.exposure()
            share = min(1.0, size * expo)
            self.cur_share = share
            wanted = set(self.targets) if share > 0 else set()
            for kvp in self.portfolio:
                sym, h = kvp.key, kvp.value
                if h.invested and sym not in wanted and sym != self.bil:
                    self.liquidate(sym)
            orders = [PortfolioTarget(s, share / len(self.targets)) for s in wanted]
            orders.append(PortfolioTarget(self.bil, max(0.0, 1.0 - share)))
            self.set_holdings(orders)
            self.log(f"{self.time.date()}: momentum {share:.0%} -- {rnote} {note}")
            return
        if (self.TREND_SWAP and self.cur_share > 0 and self.time.weekday() == 4
                and self.last_swap != self.time.date()):
            self.last_swap = self.time.date()
            self.trend_swap()

    def on_securities_changed(self, changes):
        keep = set(self.targets) | {self.bil, self.mtum}
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol not in keep and not self.locked:
                self.liquidate(sec.symbol)

    def on_end_of_algorithm(self):
        if self.year_start:
            tpv = self.portfolio.total_portfolio_value
            self.log(f"YEAR {self.cur_year} (to date): {tpv / self.year_start - 1:+.1%}")
