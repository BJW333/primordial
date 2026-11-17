# region imports
from AlgorithmImports import *
# endregion
"""
BRAIN_LS -- market-neutral news-sentiment test. PRE-REGISTERED 2026-11-10, before any run.

Rules (fixed, no tuning after seeing results)
  every day   : Brain 7-day news sentiment for ~4,500 US stocks; keep names with
                > 15 articles in 7 days AND price >= $5 AND dollar volume >= $5M
  weekly      : first trading day of the week, orders placed 9:00 -> fill at the open
                (uses only data published before that morning)
  rank        : by 7-day sentiment; long the top fifth, short the bottom fifth,
                equal weight, $0.50 long + $0.50 short per $1 (market-neutral)
                fewer than 50 eligible names -> flat
  costs       : IB commissions + 10 bps slippage per trade + 1%/yr borrow on the short half
Pass bar (same as every daily idea)
  Sharpe >= 0.5 data start -> 2021-10, >= 0.7 2021-11 -> end,
  50/50 equal-risk monthly blend with CHIMERA beats CHIMERA's 1.42.
Control: set CONTROL = True and run again -> same pipeline, random ranking. Must FAIL.
Output: VERDICT block at the end of the log.
"""
import numpy as np
import pandas as pd

CONTROL = False
MIN_MENTIONS = 15
MIN_PRICE = 5.0
MIN_DOLLAR_VOL = 5e6
MIN_NAMES = 50
SLIP = 0.001
BORROW = 0.01
EARLY_END = "2021-10-31"

CHIM = {"2017-02": 0.05638, "2017-03": -0.00502, "2017-04": 0.0516, "2017-05": 0.05944, "2017-06": -0.04716, "2017-07": 0.08036, "2017-08": 0.04121, "2017-09": -0.0082, "2017-10": 0.01275, "2017-11": 0.06163, "2017-12": 0.00984, "2018-01": 0.05409, "2018-02": -0.04113, "2018-03": -0.00773, "2018-04": -0.00085, "2018-05": 0.02454, "2018-06": -0.02166, "2018-07": -0.03758, "2018-08": 0.04259, "2018-09": 0.01471, "2018-10": -0.09646, "2018-11": -0.00262, "2018-12": -0.03574, "2019-01": 0.05253, "2019-02": 0.02498, "2019-03": 0.01921, "2019-04": -0.01715, "2019-05": -0.0174, "2019-06": 0.06728, "2019-07": 0.04436, "2019-08": 0.01406, "2019-09": -0.03595, "2019-10": 0.02579, "2019-11": 0.03318, "2019-12": 0.08462, "2020-01": 0.00542, "2020-02": -0.0347, "2020-03": -0.03995, "2020-04": 0.10273, "2020-05": 0.02383, "2020-06": 0.08567, "2020-07": 0.04235, "2020-08": -0.0517, "2020-09": -0.00151, "2020-10": -0.00627, "2020-11": 0.17142, "2020-12": 0.03592, "2021-01": 0.20194, "2021-02": 0.1025, "2021-03": 0.05749, "2021-04": 0.04693, "2021-05": 0.0169, "2021-06": 0.00755, "2021-07": 0.01409, "2021-08": 0.02306, "2021-09": -0.03898, "2021-10": 0.06648, "2021-11": -0.02027, "2021-12": 0.05834, "2022-01": -0.13833, "2022-02": 0.03776, "2022-03": 0.07138, "2022-04": 0.04416, "2022-05": 0.01971, "2022-06": -0.03329, "2022-07": 0.01483, "2022-08": 0.04692, "2022-09": 0.00549, "2022-10": 0.01113, "2022-11": -0.07182, "2022-12": -0.03874, "2023-01": -0.00446, "2023-02": 0.00744, "2023-03": -0.01724, "2023-04": 0.00149, "2023-05": 0.04634, "2023-06": -0.00555, "2023-07": 0.01982, "2023-08": -0.02555, "2023-09": -0.03562, "2023-10": -0.05146, "2023-11": 0.03769, "2023-12": 0.07371, "2024-01": 0.04383, "2024-02": 0.10113, "2024-03": 0.02381, "2024-04": -0.00117, "2024-05": 0.09167, "2024-06": 0.00586, "2024-07": 0.03194, "2024-08": 0.02881, "2024-09": 0.02354, "2024-10": -0.01373, "2024-11": 0.05931, "2024-12": -0.05531, "2025-01": 0.04376, "2025-02": -0.03464, "2025-03": 0.01805, "2025-04": 0.01726, "2025-05": 0.0183, "2025-06": 0.02993, "2025-07": 0.00038, "2025-08": 0.00485, "2025-09": 0.17491, "2025-10": -0.00345, "2025-11": 0.01746, "2025-12": -0.00032, "2026-01": 0.11679, "2026-02": 0.11839, "2026-03": 0.04071, "2026-04": 0.05341, "2026-05": 0.00883}


class SlipInit(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder):
        super().__init__(brokerage_model, seeder)

    def initialize(self, security):
        super().initialize(security)
        security.set_slippage_model(ConstantSlippageModel(SLIP))


class BrainSentimentLS(QCAlgorithm):

    def initialize(self) -> None:
        self.set_start_date(2016, 8, 1)
        self.set_end_date(2026, 10, 31)
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)
        self.set_security_initializer(
            SlipInit(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self.universe_settings.resolution = Resolution.DAILY

        self.liquid = set()
        self.sent = {}
        self.first_brain = None
        self.eq = {}
        self.sides = []
        self.prev = None          # (longs {sym: px}, shorts {sym: px}) for the gross diagnostic
        self.gross = {}
        self.last_log_month = None
        self.rng = np.random.default_rng(7)

        self.add_universe(self._liquid_filter)
        self.add_universe(BrainSentimentIndicatorUniverse, self._select)
        self.schedule.on(self.date_rules.week_start("SPY"), self.time_rules.at(9, 0),
                         self._rebalance)

    # ---------------------------------------------------------------- universes
    def _liquid_filter(self, fundamental):
        self.liquid = {f.symbol for f in fundamental
                       if f.price >= MIN_PRICE and f.dollar_volume >= MIN_DOLLAR_VOL}
        return []                                  # price/volume feed only

    def _select(self, data):
        sent = {}
        for d in data:
            m, s = d.total_article_mentions_7_days, d.sentiment_7_days
            if m is not None and s is not None and m > MIN_MENTIONS:
                sent[d.symbol] = float(s)
        if sent and self.first_brain is None:
            self.first_brain = self.time.date()
            self.log(f"first Brain data {self.first_brain}: {len(sent)} names with > {MIN_MENTIONS} articles")
        self.sent = {s: v for s, v in sent.items() if s in self.liquid}
        return list(self.sent)

    # ---------------------------------------------------------------- trading
    def _px(self, s):
        return self.securities[s].price if self.securities.contains_key(s) else 0

    def _rebalance(self) -> None:
        if self.prev:                              # gross long-short spread since last rebalance
            lr = [self._px(s) / p - 1 for s, p in self.prev[0].items() if self._px(s) > 0]
            sr = [self._px(s) / p - 1 for s, p in self.prev[1].items() if self._px(s) > 0]
            if lr and sr:
                self.gross[self.time.date()] = 0.5 * (np.mean(lr) - np.mean(sr))

        c = [(v, s) for s, v in self.sent.items() if self._px(s) > 0]
        if len(c) < MIN_NAMES:
            if self.portfolio.invested:
                self.liquidate()
            self.prev = None
            return
        if CONTROL:
            c = [(self.rng.random(), s) for _, s in c]
        c.sort(key=lambda x: x[0])
        q = len(c) // 5
        shorts = [s for _, s in c[:q]]
        longs = [s for _, s in c[-q:]]
        targets = ([PortfolioTarget(s, 0.5 / q) for s in longs]
                   + [PortfolioTarget(s, -0.5 / q) for s in shorts])
        self.set_holdings(targets, True)
        self.prev = ({s: self._px(s) for s in longs}, {s: self._px(s) for s in shorts})
        self.sides.append(q)
        if self.time.month != self.last_log_month:
            self.last_log_month = self.time.month
            self.log(f"{self.time.date()} eligible {len(c)} -> {q} long / {q} short | "
                     f"sentiment cut low {c[q - 1][0]:+.2f} high {c[-q][0]:+.2f}")

    def on_data(self, slice: Slice) -> None:
        self.eq[self.time.date()] = self.portfolio.total_portfolio_value

    # ---------------------------------------------------------------- verdict
    def on_end_of_algorithm(self) -> None:
        e = pd.Series(self.eq).sort_index()
        e.index = pd.to_datetime(e.index)
        r = e.pct_change().dropna()
        r = r[r.index >= pd.Timestamp(self.first_brain or "2016-08-01")]
        r = r - 0.5 * BORROW / 252                 # borrow on the short half

        def st(x):
            if len(x) < 120 or x.std() == 0:
                return (float("nan"),) * 4
            q = (1 + x).cumprod()
            vol = x.std() * np.sqrt(252)
            return q.iloc[-1] ** (252 / len(x)) - 1, vol, x.mean() * 252 / vol, (q / q.cummax() - 1).min()

        cut = pd.Timestamp(EARLY_END)
        a0, v0, s0, d0 = st(r[r.index <= cut])
        a1, v1, s1, d1 = st(r[r.index > cut])
        aw, vw, sw, dw = st(r)

        m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
        m.index = m.index.strftime("%Y-%m")
        j = pd.concat([pd.Series(CHIM), m], axis=1, keys=["c", "s"]).dropna()
        sh = lambda x: x.mean() / x.std() * np.sqrt(12)  # noqa: E731
        b = 0.5 * j["c"] + 0.5 * j["s"] * (j["c"].std() / j["s"].std())
        csh, bsh, corr = sh(j["c"]), sh(b), j["c"].corr(j["s"])
        bad = j.loc[j["c"] < -0.03, "s"].mean()

        g = pd.Series(self.gross)
        gsh = g.mean() / g.std() * np.sqrt(52) if len(g) > 20 and g.std() > 0 else float("nan")

        tag = "CONTROL (random ranking)" if CONTROL else "REAL (sentiment ranking)"
        self.log(f"===== BRAIN_LS {tag}")
        self.log(f"data from {self.first_brain}, avg {np.mean(self.sides) if self.sides else 0:.0f} names per side, "
                 f"{len(self.sides)} rebalances")
        self.log(f"whole : {aw*100:+.1f}%/yr  vol {vw*100:.1f}%  Sharpe {sw:.2f}  worst {dw*100:.1f}%  "
                 f"(at 10% vol: {aw / vw * 0.10 * 100 if vw else 0:+.1f}%/yr)")
        self.log(f"early : -> {EARLY_END}  {a0*100:+.1f}%/yr  Sharpe {s0:.2f}  worst {d0*100:.1f}%   need >= 0.5")
        self.log(f"recent: {EARLY_END} ->  {a1*100:+.1f}%/yr  Sharpe {s1:.2f}  worst {d1*100:.1f}%   need >= 0.7")
        self.log(f"CHIMERA months {len(j)}: corr {corr:+.2f} | CHIM {csh:.2f} -> blend {bsh:.2f}   need > CHIM")
        self.log(f"avg month when CHIMERA < -3%: {bad*100:+.2f}%")
        self.log(f"diagnostic (not in the bar): gross weekly spread before costs, Sharpe {gsh:.2f}")
        for y, x in r.groupby(r.index.year):
            self.log(f"  {y}: {((1 + x).prod() - 1) * 100:+.1f}%")
        ok = (s0 >= 0.5) and (s1 >= 0.7) and (bsh > csh)
        self.log(f"VERDICT: {'PASS' if ok else 'FAIL'}")
