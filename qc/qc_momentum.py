# region imports
from AlgorithmImports import *
# endregion


class SteadyMomentum(QCAlgorithm):
    """
    Engine 1 of 3: all-US STEADY momentum (mirror of momentum_v2.py STEADY).

    Once a month (first trading day, using the prior month-end closes):
      universe : US common stocks, price >= $10, dollar volume >= $20M/day,
                 >= 240 of the last 252 daily closes present
      score    : (close 22 days ago / close 252 days ago - 1)
                 / (annualized std of daily returns over the last 252 days)
      hold     : top 20 by score, equal dollars, until next month
    No stop, no indicators, no news.

    Expected from the Primordial backtest (2017-03 -> 2026-05):
      ~26.6%/yr, worst drop ~-31%, swings ~33%/yr. 2020 and 2026 are the
      big years; 2018, 2022, 2025 roughly flat or negative.
    """

    TOP = 20
    MIN_PRICE = 10.0
    MIN_DOLLAR_VOL = 20e6
    LOOKBACK = 252          # one year of daily bars
    SKIP = 22               # skip the most recent month
    MIN_BARS = 240

    def initialize(self):
        self.set_start_date(2017, 1, 1)
        self.set_end_date(2026, 6, 1)
        self.set_cash(100_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE,
                                 AccountType.MARGIN)
        self.settings.minimum_order_margin_portfolio_percentage = 0

        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = \
            DataNormalizationMode.ADJUSTED
        self.add_universe(self.select_coarse, self.select_fine)

        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        self.last_month = -1
        self.targets = []           # symbols chosen this month
        self.pending = False        # a new list is waiting to be traded

    # ------------------------------------------------------------ universe
    def select_coarse(self, coarse):
        # only rebuild the list on the first trading day of each month
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        liquid = [c for c in coarse
                  if c.has_fundamental_data
                  and c.price >= self.MIN_PRICE
                  and c.dollar_volume >= self.MIN_DOLLAR_VOL]
        return [c.symbol for c in liquid]

    def select_fine(self, fine):
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        self.last_month = self.time.month
        # common stock only (drops ETFs, funds, ADR preferreds etc.)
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
            mom = c.iloc[-self.SKIP] / c.iloc[0] - 1.0
            vol = c.pct_change().dropna().std() * np.sqrt(252)
            if vol and np.isfinite(vol) and vol > 0:
                scores[sym] = mom / vol
        if len(scores) < 100:
            return Universe.UNCHANGED
        ranked = sorted(scores, key=scores.get, reverse=True)
        self.targets = ranked[:self.TOP]
        self.pending = True
        self.log(f"{self.time.date()} eligible {len(scores)}, "
                 f"top score {scores[ranked[0]]:.2f}")
        return self.targets

    # ------------------------------------------------------------- trading
    def on_data(self, data):
        if self.is_warming_up or not self.pending:
            return
        # wait until every target has a price today
        if not all(data.contains_key(s) and data[s] is not None
                   for s in self.targets):
            return
        self.pending = False
        wanted = set(self.targets)
        for kvp in self.portfolio:
            sym, holding = kvp.key, kvp.value
            if holding.invested and sym not in wanted and sym != self.spy:
                self.liquidate(sym)
        w = 1.0 / len(self.targets)
        self.set_holdings([PortfolioTarget(s, w) for s in self.targets])

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested:
                self.liquidate(sec.symbol)
