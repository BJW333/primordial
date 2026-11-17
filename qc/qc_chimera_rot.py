# region imports
from AlgorithmImports import *
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA + INDUSTRY ROTATION -- two ways to bring Blake's industry-rotation
    algorithm into CHIMERA, chosen with ROT_MODE.

    BASE (unchanged)
      Momentum ("STEADY"), first trading day of each month: US common stocks,
      price >= $10, >= $20M/day, >= 240 of the last 252 closes; score =
      return 12 months -> 1 month ago / last year's daily volatility; hold the
      top 20, equal dollars. MOM_SIZE of the account goes into them.
      Yearly lock: account up YEAR_LOCK this calendar year -> whole account
      into the 11 S&P sector ETFs until Jan 1, then momentum again.

    ROT_MODE
      "off"     plain CHIMERA (anything not in momentum sits in T-bills, BIL)
      "crash"   Blake's idea. While in momentum, if SPY has fallen far enough
                below its highest close of the last 252 days (CRASH_TRIGGER:
                fixed 20%, or dynamic = more than 1x its own yearly volatility,
                so ~12% in a calm year, ~25% in a wild one) AND is below its
                200-day average (downtrend), move the WHOLE account into industry
                rotation until Jan 1, then back to momentum. (The lock still
                applies if the account reaches YEAR_LOCK.)
      "sleeve"  the part of the account NOT in momentum (1 - MOM_SIZE) goes
                into industry rotation instead of T-bills, all the time.

    INDUSTRY ROTATION (same rule as the IndustryRotationShadow port)
      58 ETFs in 20 industries; per-ETF score = mean of the 5/21/63/126/252-
      day % changes, z-scored across ETFs; industry = mean z of its ETFs;
      hold the top 5 industries, keep one until it falls out of the top 10;
      hold every ETF of each chosen industry, weighted by 1 / 63-day
      volatility; rebalanced with momentum at each month start; if every
      held industry scores < 0 -> T-bills.

    RUNS (pre-stated: pass = higher Sharpe AND worst drop no worse)
      ROT_MODE "crash",  MOM_SIZE 1.0, YEAR_LOCK 0.35  vs CHIMERA-100
                                                (27.8%/yr, Sharpe 0.82, -42.9%)
      ROT_MODE "sleeve", MOM_SIZE 0.7, YEAR_LOCK 0.35  vs CHIMERA-70
                                                (23.5%/yr, Sharpe 0.83, -30.8%)
      Caveat for "crash": few events (fixed 20% fired 2020-03-12, 2022-06-13
      -> 25.0%/yr, Sharpe 0.75, -38.2%: FAIL). Dynamic is one pre-set run.

    LOCK_INTO (new): when the lock fires, park the account in industry rotation
      (rebalanced monthly) instead of the 11 sector ETFs. Run: ROT_MODE "off",
      MOM_SIZE 0.70, YEAR_LOCK 0.35, LOCK_INTO "rotation" vs CHIMERA-70.
      Results so far: crash fixed 25.0%/0.75/-38.2% FAIL; crash dynamic FAIL;
      sleeve 25.5%/0.80/-39.7% FAIL.

    Rejected switches kept OFF: VOL_TARGET (18.9%/yr, -51.7%), MARKET_FILTER
    (15.3%/yr, -57.3%).
    """

    # ---- switches
    ROT_MODE = "off"          # "off", "crash" or "sleeve"  (crash + sleeve: tested, FAILED)
    MOM_SIZE = 0.70           # share of the account in the 20 momentum stocks
    LOCK_INTO = "rotation"    # where the yearly lock parks the account:
                              # "sectors"  = 11 S&P sector ETFs, equal weight (CHIMERA-70)
                              # "rotation" = industry rotation, rebalanced monthly
    YEAR_LOCK = 0.35          # lock the year once the account is up 35%; 0 = off
    CRASH_TRIGGER = "dynamic" # "fixed" = CRASH_DROP below the 1-year high;
                              # "dynamic" = drop bigger than CRASH_SIGMA x SPY's
                              # own yearly volatility (adapts to calm/wild markets)
    CRASH_SIGMA = 1.0         # dynamic only; fixed before running -- do not tune
    CRASH_DROP, CRASH_SMA = 0.20, 200
    VOL_TARGET = 0.00         # REJECTED -- leave 0
    MAX_LEV = 1.5
    MARKET_FILTER = False     # REJECTED -- leave False
    SECTORS = ["XLK", "XLF", "XLV", "XLY", "XLP", "XLE", "XLI", "XLB",
               "XLU", "XLRE", "XLC"]   # where the lock parks the account

    # ---- momentum
    TOP, MIN_PRICE, MIN_DV = 20, 10.0, 20e6
    LOOKBACK, SKIP, MIN_BARS = 252, 22, 240
    VOL_DAYS, SMA_DAYS = 126, 200

    # ---- industry rotation
    INDUSTRIES = {
        "semis": ["SMH", "SOXX", "XSD", "PSI"], "oil_ep": ["XOP", "IEO", "PXE"],
        "oil_svc": ["OIH", "XES", "PXJ"], "reg_banks": ["KRE", "IAT", "KBWB"],
        "real_estate": ["IYR", "VNQ", "SCHH"], "homebuild": ["ITB", "XHB"],
        "retail": ["XRT", "RTH"], "biotech": ["IBB", "XBI", "BBH"],
        "insurance": ["KIE", "IAK"], "aero_def": ["ITA", "XAR", "PPA"],
        "gold_mine": ["GDX", "GDXJ", "RING"], "energy": ["XLE", "VDE", "IYE"],
        "financials": ["XLF", "VFH", "IYF"], "tech": ["XLK", "VGT", "IYW"],
        "industrials": ["XLI", "VIS", "IYJ"], "health": ["XLV", "VHT", "IYH"],
        "staples": ["XLP", "VDC", "IYK"], "utilities": ["XLU", "VPU", "IDU"],
        "materials": ["XLB", "VAW", "IYM"], "discretion": ["XLY", "VCR", "IYC"],
    }
    ROC_PERIODS, ROT_VOL, ROT_TOP, ROT_BUFFER, ROT_BARS = \
        [5, 21, 63, 126, 252], 63, 5, 2.0, 257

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

        self.etf, self.ind_of = {}, {}
        if self.ROT_MODE != "off" or self.LOCK_INTO == "rotation":
            for ind, tks in self.INDUSTRIES.items():
                for t in tks:
                    self.etf[t] = self.add_equity(t, Resolution.DAILY).symbol
                    self.ind_of[t] = ind
        self.rot_book, self.rot_on = [], False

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
        self.target_closes = closes[self.targets].iloc[-self.VOL_DAYS - 1:]
        return self.targets

    # ------------------------------------------------------------- sizing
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

    # --------------------------------------------------- industry rotation
    def rotation_weights(self):
        """{symbol: weight} summing to 1 (T-bills if nothing qualifies)."""
        h = self.history(list(self.etf.values()), 260, Resolution.DAILY)
        if h.empty or "close" not in h:
            return {self.bil: 1.0}
        closes = h["close"].unstack(level=0)
        back = {sym: t for t, sym in self.etf.items()}
        raw, vol = {}, {}
        for col in closes.columns:
            t = back.get(col)
            c = closes[col].dropna().values.astype(float)
            if t is None or len(c) < self.ROT_BARS:
                continue
            rocs = [c[-1] / c[-1 - p] - 1.0 for p in self.ROC_PERIODS]
            r = np.diff(c[-(self.ROT_VOL + 1):]) / c[-(self.ROT_VOL + 1):-1]
            sd = float(np.std(r, ddof=1))
            if all(np.isfinite(rocs)) and np.isfinite(sd) and sd > 0:
                raw[t], vol[t] = float(np.mean(rocs)), sd
        if len(raw) < self.ROT_TOP:
            return {self.bil: 1.0}
        v = np.array(list(raw.values()))
        z = {t: (x - v.mean()) / v.std(ddof=1) for t, x in raw.items()}
        acc = {}
        for t, x in z.items():
            acc.setdefault(self.ind_of[t], []).append(x)
        sc = {k: float(np.mean(x)) for k, x in acc.items()}
        ranked = sorted(sc, key=sc.get, reverse=True)
        pos = {k: i for i, k in enumerate(ranked)}
        exit_rank = int(round(self.ROT_BUFFER * self.ROT_TOP))
        keep = [k for k in self.rot_book if k in pos and pos[k] < exit_rank][:self.ROT_TOP]
        for k in ranked:
            if len(keep) >= self.ROT_TOP:
                break
            if k not in keep:
                keep.append(k)
        self.rot_book = keep
        if all(sc[k] < 0 for k in keep):
            return {self.bil: 1.0}
        picks = [t for k in keep for t in self.INDUSTRIES[k] if t in z]
        iv = np.array([1.0 / vol[t] for t in picks])
        return {self.etf[t]: float(w) for t, w in zip(picks, iv / iv.sum())}

    def crash_signal(self):
        h = self.history(self.spy, 252, Resolution.DAILY)
        if h.empty or "close" not in h:
            return False
        c = h["close"].values
        drop = 1 - c[-1] / c.max()
        if self.CRASH_TRIGGER == "dynamic":
            need = self.CRASH_SIGMA * np.std(np.diff(c) / c[:-1], ddof=1) * np.sqrt(252)
        else:
            need = self.CRASH_DROP
        self.crash_note = f"SPY down {drop:.0%} from its 1-year high (trigger {need:.0%})"
        return drop >= need and c[-1] < c[-self.CRASH_SMA:].mean()

    # ------------------------------------------------------------- trading
    def year_lock(self):
        """True while the year's gain is locked in sector ETFs."""
        tpv = self.portfolio.total_portfolio_value
        if self.time.year != self.cur_year:                 # new year: reset
            self.cur_year, self.year_start = self.time.year, tpv
            if self.locked or self.rot_on:
                self.locked = self.rot_on = False
                self.pending = bool(self.targets)            # back to momentum
                self.log(f"{self.time.date()}: new year -> momentum again")
            return False
        if self.locked or self.YEAR_LOCK <= 0:
            return self.locked
        ytd = tpv / self.year_start - 1
        if ytd >= self.YEAR_LOCK:
            if self.LOCK_INTO == "rotation":
                tgt, where = self.rotation_weights(), "industry rotation"
            else:
                live = [s for s in self.sectors if self.securities[s].price > 0]
                tgt, where = {s: 1.0 / len(live) for s in live}, f"{len(live)} sector ETFs"
            self.set_holdings([PortfolioTarget(s, w) for s, w in tgt.items()],
                              liquidate_existing_holdings=True)
            self.locked, self.pending, self.rot_on = True, False, False
            self.log(f"{self.time.date()}: up {ytd:.0%} this year -> "
                     f"locked into {where} until Jan 1")
        return self.locked

    def rebalance(self):
        expo, note = self.exposure()
        tgt = {}
        if self.rot_on:
            tgt = self.rotation_weights()
            note = "CRASH MODE: industry rotation"
        else:
            mom = self.MOM_SIZE * expo if self.targets else 0.0
            for s in self.targets:
                tgt[s] = tgt.get(s, 0.0) + mom / len(self.targets)
            rest = 1.0 - mom
            if rest > 0:
                side = self.rotation_weights() if self.ROT_MODE == "sleeve" else {self.bil: 1.0}
                for s, w in side.items():
                    tgt[s] = tgt.get(s, 0.0) + w * rest
        self.set_holdings([PortfolioTarget(s, w) for s, w in tgt.items()],
                          liquidate_existing_holdings=True)
        self.log(f"{self.time.date()}: momentum {0 if self.rot_on else self.MOM_SIZE * expo:.2f} {note}")

    def on_data(self, data):
        if self.is_warming_up:
            return
        if self.year_lock():
            if self.LOCK_INTO == "rotation" and self.pending:     # monthly rotation rebalance
                self.set_holdings([PortfolioTarget(s, w) for s, w in self.rotation_weights().items()],
                                  liquidate_existing_holdings=True)
            self.pending = False
            return
        if self.ROT_MODE == "crash" and not self.rot_on and self.crash_signal():
            self.rot_on = True
            self.log(f"{self.time.date()}: {self.crash_note}, below its "
                     f"{self.CRASH_SMA}-day average -> industry rotation until Jan 1")
            self.rebalance()
            self.pending = False
            return
        if not self.pending:
            return
        if not self.rot_on and not all(data.contains_key(s) and data[s] is not None
                                       for s in self.targets):
            return
        self.pending = False
        self.rebalance()

    def on_securities_changed(self, changes):
        keep = {self.bil, *self.sectors, *self.etf.values()}
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol not in keep and not self.locked and not self.rot_on:
                self.liquidate(sec.symbol)
