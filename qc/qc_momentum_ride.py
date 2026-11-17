# region imports
from AlgorithmImports import *
# endregion


class Chimera(QCAlgorithm):
    """
    CHIMERA -- momentum only (trend and fade removed: both failed on real data).

    Once a month (first trading day):
      universe : US common stocks (NYSE/Nasdaq/AMEX), price >= $10,
                 dollar volume >= $20M/day, >= 240 of the last 252 closes
      score    : (close 22 days ago / close 252 days ago - 1)
                 / annualized volatility of daily returns over the last year
      hold     : top 20 by score, equal dollars, until next month

    Drawdown switches (both OFF = plain momentum, should match the
    24.9%/yr, -56% QC run):
      VOL_TARGET    : 0 = off. e.g. 0.30 -> size the book so the new top 20's
                      last-6-month volatility is ~30%/yr (less in wild
                      markets, more in calm ones, capped at MAX_LEV).
      MARKET_FILTER : True -> if SPY closes below its 200-day average on
                      rebalance day, hold BIL (T-bills) instead of stocks.
    Anything not in stocks sits in BIL (QC pays no interest on idle cash).
    """

    # ---- switches
    VOL_TARGET = 0.00          # 0 = off; try 0.30
    MAX_LEV = 1.5             # cap on exposure when VOL_TARGET is on
    MARKET_FILTER = False     # True = step aside when SPY < 200-day average
    YEAR_LOCK = 0.30          # 0 = off; once the account is up 30% this calendar
                              # year, sell momentum and hold the S&P sector ETFs
                              # (equal weight) until Jan 1, then momentum again
    RIDE = True               # at +30%: if SPY's ADX says the uptrend is strong,
                              # keep momentum; sell half at +40%, rest at +50%;
                              # fall back to +30% -> sell all (floor)
    ADX_MIN = 25              # textbook "strong trend" level
    SECTORS = ["XLK", "XLF", "XLV", "XLY", "XLP", "XLE", "XLI", "XLB",
               "XLU", "XLRE", "XLC"]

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
        self.mom_share, self.riding = 1.0, False
        self.adx_spy = self.adx(self.spy, 14, Resolution.DAILY)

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
    def live_sectors(self):
        return [s for s in self.sectors if self.securities[s].price > 0]

    def trend_ok(self):
        a = self.adx_spy
        return (a.is_ready and a.current.value > self.ADX_MIN and
                a.positive_directional_index.current.value >
                a.negative_directional_index.current.value)

    def set_mix(self, share, why):
        """share of the account left in momentum; the rest in sector ETFs."""
        live = self.live_sectors()
        held = [k.key for k in self.portfolio if k.value.invested
                and k.key not in self.sectors and k.key != self.bil]
        orders = [PortfolioTarget(s, share / len(held)) for s in held] if share > 0 else []
        for s in held if share == 0 else []:
            self.liquidate(s)
        if self.portfolio[self.bil].invested:
            self.liquidate(self.bil)
        orders += [PortfolioTarget(s, (1 - share) / len(live)) for s in live]
        self.set_holdings(orders)
        self.mom_share = share
        self.locked = share == 0
        if self.locked:
            self.riding, self.pending = False, False
        ytd = self.portfolio.total_portfolio_value / self.year_start - 1
        self.log(f"{self.time.date()}: up {ytd:.0%} this year -> {why}, "
                 f"momentum {share:.0%} / sector ETFs {1 - share:.0%}")

    def year_lock(self):
        """Returns True while the whole account is locked in sector ETFs."""
        tpv = self.portfolio.total_portfolio_value
        if self.time.year != self.cur_year:                 # new year: reset
            self.cur_year, self.year_start = self.time.year, tpv
            if self.mom_share < 1:
                self.mom_share, self.locked, self.riding = 1.0, False, False
                self.pending = bool(self.targets)            # back to momentum
                self.log(f"{self.time.date()}: new year -> momentum again")
            return False
        if self.locked or self.YEAR_LOCK <= 0:
            return self.locked
        ytd = tpv / self.year_start - 1
        if not self.riding:
            if ytd >= self.YEAR_LOCK:
                if self.RIDE and self.trend_ok():
                    self.riding = True
                    self.log(f"{self.time.date()}: up {ytd:.0%}, SPY ADX "
                             f"{self.adx_spy.current.value:.0f} -> keep riding")
                else:
                    self.set_mix(0.0, "lock all")
        elif ytd < self.YEAR_LOCK:
            self.set_mix(0.0, "fell back to the floor, lock all")
        elif ytd >= self.YEAR_LOCK + 0.20:
            self.set_mix(0.0, "second target hit, lock the rest")
        elif ytd >= self.YEAR_LOCK + 0.10 and self.mom_share == 1.0:
            self.set_mix(0.5, "first target hit, lock half")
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
        expo, note = self.exposure()
        share = self.mom_share
        wanted = set(self.targets) if expo > 0 else set()
        keep = set(self.sectors) if share < 1 else set()
        for kvp in self.portfolio:
            sym, h = kvp.key, kvp.value
            if h.invested and sym not in wanted and sym != self.bil and sym not in keep:
                self.liquidate(sym)
        orders = [PortfolioTarget(s, share * expo / len(self.targets)) for s in wanted]
        orders.append(PortfolioTarget(self.bil, max(0.0, share * (1.0 - expo))))
        if share < 1:
            live = self.live_sectors()
            orders += [PortfolioTarget(s, (1 - share) / len(live)) for s in live]
        self.set_holdings(orders)
        self.log(f"{self.time.date()}: exposure {expo:.2f} {note}")

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol != self.bil and sec.symbol not in self.sectors:
                self.liquidate(sec.symbol)