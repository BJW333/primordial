# region imports
from AlgorithmImports import *
import json
# endregion
"""
TSY_CAL on real Treasury futures -- QuantConnect CONFIRMATION of the
Primordial pass (scripts/flows_screen.py, 2026-11-10: 2012-21 Sharpe 0.98,
last 5y 0.72, blend with CHIMERA 1.75 vs 1.42, corr -0.08).

SAME RULES as the screen (nothing changed after seeing its result):
  MONTH_END  long 5-year (ZF) + 10-year (ZN) futures over the last 3 trading
             days of every month (enter at the close 4 days before month end)
  AUCTION    short ZN from 5 trading days before each 10-year auction date
             to the auction-day close, then long for 3 trading days
             (dates = the same 320 used by the screen; that list includes
             10-year TIPS auctions -- kept as-is so this is the same test)
  TSY_CAL    both sleeves together at EQUAL RISK (as in the screen): each
             sized to 10% / 60-day vol, month-end scaled up by
             sqrt(auction days / month-end days) since it trades fewer days
Futures: continuous, open-interest mapping; trades the mapped contract.

V2 (2026-11-15) -- SAME RULES, two plumbing fixes found by the audit of the first run:
  1 COSTS   v1 set slippage/fees on the continuous future, but orders go to the mapped contract,
            which never got them (every fill was exactly at the bid/ask, no slippage). v2 sets
            costs on every contract through the security initializer. Pre-stated cost stays
            "~1 tick per side": fills already cross the spread (about half a tick from the
            middle), so v2 adds SLIP_TICKS = 0.5 tick on top, plus IB fees.
            (Sensitivity only, not the verdict: set the project parameter slip_ticks to 0 or 1.)
  2 ROLLS   v1 liquidated the old contract at 01:00 and its order for the new one was rejected
            (price 0), so the book sat flat until 16:50 on all 114 roll days. v2 rolls inside the
            daily rebalance: sell the old contract and buy the new one in the same minute.
CONFIRM (pre-stated): 2012-07 -> 2021-10 Sharpe >= 0.5 AND 2021-11 -> end
Sharpe >= 0.7 AND monthly blend with CHIMERA > 1.42. All printed at the end.
"""


class TickSlippage:
    """slippage = a fixed number of ticks per side, on top of the bid/ask fill."""
    def __init__(self, ticks):
        self.ticks = ticks

    def get_slippage_approximation(self, asset, order):
        return float(asset.symbol_properties.minimum_price_variation) * self.ticks


class CostInit(BrokerageModelSecurityInitializer):
    """applies the cost model to EVERY futures contract that gets traded (the v1 bug)."""
    def __init__(self, brokerage_model, seeder, ticks):
        super().__init__(brokerage_model, seeder)
        self.ticks = ticks

    def initialize(self, security):
        super().initialize(security)
        if security.type == SecurityType.FUTURE:
            security.set_slippage_model(TickSlippage(self.ticks))
            security.set_fee_model(InteractiveBrokersFeeModel())


class TsyCal(QCAlgorithm):
    AUCTIONS = ['2009-01-06', '2009-01-08', '2009-02-11', '2009-03-11', '2009-04-07', '2009-04-09', '2009-05-06', '2009-06-10', '2009-07-06', '2009-07-08', '2009-08-12', '2009-09-09', '2009-10-05', '2009-10-07', '2009-11-10', '2009-12-09', '2010-01-11', '2010-01-13', '2010-02-10', '2010-03-10', '2010-04-05', '2010-04-07', '2010-05-12', '2010-06-09', '2010-07-08', '2010-07-13', '2010-08-11', '2010-09-02', '2010-09-08', '2010-10-13', '2010-11-04', '2010-11-09', '2010-12-08', '2011-01-12', '2011-01-20', '2011-02-09', '2011-03-09', '2011-03-24', '2011-04-13', '2011-05-11', '2011-05-19', '2011-06-08', '2011-07-13', '2011-07-21', '2011-08-10', '2011-09-13', '2011-09-22', '2011-10-12', '2011-11-09', '2011-11-17', '2011-12-13', '2012-01-11', '2012-01-19', '2012-02-08', '2012-03-13', '2012-03-22', '2012-04-11', '2012-05-09', '2012-05-17', '2012-06-13', '2012-07-11', '2012-07-19', '2012-08-08', '2012-09-12', '2012-09-20', '2012-10-10', '2012-11-07', '2012-11-21', '2012-12-12', '2013-01-09', '2013-01-24', '2013-02-13', '2013-03-13', '2013-03-21', '2013-04-10', '2013-05-08', '2013-05-23', '2013-06-12', '2013-07-10', '2013-07-18', '2013-08-07', '2013-09-11', '2013-09-19', '2013-10-09', '2013-11-13', '2013-11-21', '2013-12-11', '2014-01-08', '2014-01-23', '2014-02-12', '2014-03-12', '2014-03-20', '2014-04-09', '2014-05-07', '2014-05-22', '2014-06-11', '2014-07-09', '2014-07-24', '2014-08-13', '2014-09-10', '2014-09-18', '2014-10-08', '2014-11-12', '2014-11-20', '2014-12-10', '2015-01-13', '2015-01-22', '2015-02-11', '2015-03-11', '2015-03-19', '2015-04-08', '2015-05-13', '2015-05-21', '2015-06-10', '2015-07-08', '2015-07-23', '2015-08-12', '2015-09-09', '2015-09-18', '2015-10-07', '2015-11-10', '2015-11-19', '2015-12-09', '2016-01-13', '2016-01-21', '2016-02-10', '2016-03-09', '2016-03-17', '2016-04-13', '2016-05-11', '2016-05-19', '2016-06-08', '2016-07-12', '2016-07-21', '2016-08-10', '2016-09-12', '2016-09-22', '2016-10-12', '2016-11-09', '2016-11-17', '2016-12-12', '2017-01-11', '2017-01-19', '2017-02-08', '2017-03-08', '2017-03-23', '2017-04-11', '2017-05-10', '2017-05-18', '2017-06-12', '2017-07-12', '2017-07-20', '2017-08-09', '2017-09-12', '2017-09-21', '2017-10-11', '2017-11-08', '2017-11-16', '2017-12-11', '2018-01-10', '2018-01-18', '2018-02-07', '2018-03-12', '2018-03-22', '2018-04-11', '2018-05-09', '2018-05-17', '2018-06-11', '2018-07-11', '2018-07-19', '2018-08-08', '2018-09-12', '2018-09-20', '2018-10-10', '2018-11-06', '2018-11-21', '2018-12-12', '2019-01-09', '2019-01-17', '2019-02-06', '2019-03-12', '2019-03-21', '2019-04-10', '2019-05-08', '2019-05-23', '2019-06-12', '2019-06-21', '2019-07-10', '2019-07-18', '2019-08-07', '2019-09-11', '2019-09-19', '2019-10-09', '2019-11-05', '2019-11-06', '2019-11-21', '2019-12-10', '2020-01-08', '2020-01-23', '2020-02-12', '2020-03-11', '2020-03-19', '2020-04-07', '2020-05-12', '2020-05-21', '2020-06-09', '2020-07-08', '2020-07-23', '2020-08-12', '2020-09-09', '2020-09-17', '2020-10-07', '2020-11-10', '2020-11-19', '2020-12-09', '2021-01-12', '2021-01-21', '2021-02-10', '2021-03-10', '2021-03-18', '2021-04-12', '2021-05-12', '2021-05-20', '2021-06-09', '2021-07-12', '2021-07-22', '2021-08-11', '2021-09-08', '2021-09-23', '2021-10-12', '2021-11-09', '2021-11-18', '2021-12-08', '2022-01-12', '2022-01-20', '2022-02-09', '2022-03-09', '2022-03-24', '2022-04-12', '2022-05-11', '2022-05-19', '2022-06-08', '2022-07-12', '2022-07-21', '2022-08-10', '2022-09-12', '2022-09-22', '2022-10-12', '2022-11-09', '2022-11-17', '2022-12-12', '2023-01-11', '2023-01-19', '2023-02-08', '2023-03-08', '2023-03-23', '2023-04-12', '2023-05-10', '2023-05-18', '2023-06-12', '2023-07-12', '2023-07-20', '2023-08-09', '2023-09-12', '2023-09-21', '2023-10-11', '2023-11-08', '2023-11-21', '2023-12-11', '2024-01-10', '2024-01-18', '2024-02-07', '2024-03-12', '2024-03-21', '2024-04-10', '2024-05-08', '2024-05-23', '2024-06-11', '2024-07-10', '2024-07-18', '2024-08-07', '2024-09-11', '2024-09-19', '2024-10-09', '2024-11-05', '2024-11-21', '2024-12-11', '2025-01-07', '2025-01-23', '2025-02-12', '2025-03-12', '2025-03-20', '2025-04-09', '2025-05-06', '2025-05-22', '2025-06-11', '2025-07-09', '2025-07-24', '2025-08-06', '2025-09-10', '2025-09-18', '2025-10-08', '2025-11-12', '2025-11-20', '2025-12-09', '2026-01-12', '2026-01-22', '2026-02-11', '2026-03-11', '2026-03-19', '2026-04-08', '2026-05-12', '2026-05-21', '2026-06-10', '2026-07-08', '2026-07-23', '2026-08-12', '2026-09-09', '2026-09-17', '2026-10-07']
    CHIM = {"2017-02": 0.05638, "2017-03": -0.00502, "2017-04": 0.0516, "2017-05": 0.05944, "2017-06": -0.04716, "2017-07": 0.08036, "2017-08": 0.04121, "2017-09": -0.0082, "2017-10": 0.01275, "2017-11": 0.06163, "2017-12": 0.00984, "2018-01": 0.05409, "2018-02": -0.04113, "2018-03": -0.00773, "2018-04": -0.00085, "2018-05": 0.02454, "2018-06": -0.02166, "2018-07": -0.03758, "2018-08": 0.04259, "2018-09": 0.01471, "2018-10": -0.09646, "2018-11": -0.00262, "2018-12": -0.03574, "2019-01": 0.05253, "2019-02": 0.02498, "2019-03": 0.01921, "2019-04": -0.01715, "2019-05": -0.0174, "2019-06": 0.06728, "2019-07": 0.04436, "2019-08": 0.01406, "2019-09": -0.03595, "2019-10": 0.02579, "2019-11": 0.03318, "2019-12": 0.08462, "2020-01": 0.00542, "2020-02": -0.0347, "2020-03": -0.03995, "2020-04": 0.10273, "2020-05": 0.02383, "2020-06": 0.08567, "2020-07": 0.04235, "2020-08": -0.0517, "2020-09": -0.00151, "2020-10": -0.00627, "2020-11": 0.17142, "2020-12": 0.03592, "2021-01": 0.20194, "2021-02": 0.1025, "2021-03": 0.05749, "2021-04": 0.04693, "2021-05": 0.0169, "2021-06": 0.00755, "2021-07": 0.01409, "2021-08": 0.02306, "2021-09": -0.03898, "2021-10": 0.06648, "2021-11": -0.02027, "2021-12": 0.05834, "2022-01": -0.13833, "2022-02": 0.03776, "2022-03": 0.07138, "2022-04": 0.04416, "2022-05": 0.01971, "2022-06": -0.03329, "2022-07": 0.01483, "2022-08": 0.04692, "2022-09": 0.00549, "2022-10": 0.01113, "2022-11": -0.07182, "2022-12": -0.03874, "2023-01": -0.00446, "2023-02": 0.00744, "2023-03": -0.01724, "2023-04": 0.00149, "2023-05": 0.04634, "2023-06": -0.00555, "2023-07": 0.01982, "2023-08": -0.02555, "2023-09": -0.03562, "2023-10": -0.05146, "2023-11": 0.03769, "2023-12": 0.07371, "2024-01": 0.04383, "2024-02": 0.10113, "2024-03": 0.02381, "2024-04": -0.00117, "2024-05": 0.09167, "2024-06": 0.00586, "2024-07": 0.03194, "2024-08": 0.02881, "2024-09": 0.02354, "2024-10": -0.01373, "2024-11": 0.05931, "2024-12": -0.05531, "2025-01": 0.04376, "2025-02": -0.03464, "2025-03": 0.01805, "2025-04": 0.01726, "2025-05": 0.0183, "2025-06": 0.02993, "2025-07": 0.00038, "2025-08": 0.00485, "2025-09": 0.17491, "2025-10": -0.00345, "2025-11": 0.01746, "2025-12": -0.00032, "2026-01": 0.11679, "2026-02": 0.11839, "2026-03": 0.04071, "2026-04": 0.05341, "2026-05": 0.00883}
    TGT = 0.10

    def initialize(self):
        self.set_start_date(2010, 1, 1)
        self.set_end_date(2026, 10, 31)
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE,
                                 AccountType.MARGIN)
        self.slip_ticks = float(self.get_parameter("slip_ticks", 0.5))
        self.set_security_initializer(CostInit(self.brokerage_model,
                                               FuncSecuritySeeder(self.get_last_known_prices),
                                               self.slip_ticks))
        self.held = {}
        self.rolls = 0
        self.log(f"TSY_CAL v2: slippage {self.slip_ticks} tick per side on top of bid/ask fills + IB fees")
        self.zn = self._fut(Futures.Financials.Y_10_TREASURY_NOTE)
        self.zf = self._fut(Futures.Financials.Y_5_TREASURY_NOTE)
        self.auc = sorted(pd.Timestamp(d).date() for d in self.AUCTIONS)
        self.days = None
        self.equity = []
        self.schedule.on(self.date_rules.every_day(self.zn.symbol),
                         self.time_rules.before_market_close(self.zn.symbol, 10),
                         self.rebalance)
        self.set_warm_up(timedelta(days=100))

    def _fut(self, ticker):
        f = self.add_future(ticker, Resolution.MINUTE,
                            data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                            data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                            contract_depth_offset=0)
        return f                                   # costs: see CostInit (applies to every contract)

    # --------------------------------------------------------- calendar
    def trading_days(self):
        """business days of the bond futures calendar, 2009 -> 2027."""
        if self.days is None:
            hrs = self.zn.exchange.hours
            d, end, out = datetime(2009, 1, 1), datetime(2027, 12, 31), []
            while d <= end:
                if d.weekday() < 5 and hrs.is_date_open(d):
                    out.append(d.date())
                d += timedelta(days=1)
            self.days = out
            self.pos = {x: i for i, x in enumerate(out)}
            self.month_last = {}
            for x in out:
                self.month_last[(x.year, x.month)] = self.pos[x]
            self.auc_idx = sorted(self.pos[a] for a in self.auc if a in self.pos)
            # which days each sleeve is in the market (schedule is public in advance)
            n = len(out)
            self.me_on = np.zeros(n, bool)
            self.au_on = np.zeros(n, bool)
            for L in set(self.month_last.values()):
                self.me_on[max(0, L - 2):L + 1] = True
            for A in self.auc_idx:
                self.au_on[max(0, A - 4):min(n, A + 4)] = True
        return self.days

    def vol60(self, fut):
        h = self.history(fut.symbol, 61, Resolution.DAILY)
        if h.empty or "close" not in h:
            return None
        c = h["close"].dropna()
        if len(c) < 40:
            return None
        v = c.pct_change().dropna().std() * np.sqrt(252)
        return v if v > 0 else None

    # --------------------------------------------------------- trading
    def rebalance(self):
        if self.is_warming_up:
            return
        self.equity.append((self.time.date(), self.portfolio.total_portfolio_value))
        self.trading_days()
        today = self.time.date()
        if today not in self.pos:
            return
        t = self.pos[today]
        L = self.month_last[(today.year, today.month)]
        me = 1 <= L - t <= 3                      # next day is in the last 3
        a_short = a_long = False
        for A in self.auc_idx:
            k = A - t
            if 1 <= k <= 5:
                a_short = True
            if -2 <= k <= 0:
                a_long = True
        vz, vf = self.vol60(self.zn), self.vol60(self.zf)
        if not vz or not vf:
            return
        # EQUAL RISK like the screen: the month-end sleeve is in the market far
        # fewer days, so it is scaled up by sqrt(auction days / month-end days)
        # measured over the previous 2 years of the (public) calendar
        lo = max(0, t - 504)
        fm, fa = self.me_on[lo:t].mean(), self.au_on[lo:t].mean()
        k = np.sqrt(fa / fm) if fm > 0 and fa > 0 else 1.0
        w_zn = (0.5 * self.TGT / vz * k if me else 0.0)
        w_zf = (0.5 * self.TGT / vf * k if me else 0.0)
        if a_short:
            w_zn -= self.TGT / vz
        elif a_long:
            w_zn += self.TGT / vz
        self.target(self.zn, w_zn)
        self.target(self.zf, w_zf)

    def target(self, fut, w):
        sym = fut.mapped
        if sym is None or not self.securities.contains_key(sym) or not self.securities[sym].has_data:
            return
        price = self.securities[sym].price
        mult = self.securities[sym].symbol_properties.contract_multiplier
        if price <= 0:
            return
        root = fut.symbol
        old = self.held.get(root)
        if old is not None and old != sym and self.portfolio[old].quantity != 0:
            self.liquidate(old, tag="roll")           # roll: out of the old contract ...
            self.rolls += 1
        qty = int(round(w * self.portfolio.total_portfolio_value / (price * mult)))
        held = self.portfolio[sym].quantity
        if qty != held:
            self.market_order(sym, qty - held)        # ... and into the new one, same minute
        self.held[root] = sym

    # --------------------------------------------------------- verdict
    def on_end_of_algorithm(self):
        if len(self.equity) < 300:
            self.log("not enough history for a verdict")
            return
        e = pd.Series([v for _, v in self.equity], pd.DatetimeIndex([d for d, _ in self.equity]))
        e = e[~e.index.duplicated(keep="last")]
        r = e.pct_change().dropna()
        sh = lambda x: x.mean() / x.std() * np.sqrt(252) if len(x) > 60 and x.std() > 0 else float("nan")
        early = r[(r.index >= "2012-07-01") & (r.index < "2021-11-01")]
        recent = r[r.index >= "2021-11-01"]
        m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
        m.index = m.index.strftime("%Y-%m")
        j = pd.concat([pd.Series(self.CHIM), m], axis=1, keys=["c", "s"]).dropna()
        msh = lambda x: x.mean() / x.std() * np.sqrt(12)
        b = 0.5 * j["c"] + 0.5 * j["s"] * j["c"].std() / j["s"].std()
        yrs = r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1)
        self.log("BY YEAR " + " ".join(f"{y}:{v * 100:+.1f}%" for y, v in yrs.items()))
        ok = sh(early) >= 0.5 and sh(recent) >= 0.7 and msh(b) > msh(j["c"])
        self.log(f"VERDICT {'CONFIRMED' if ok else 'NOT CONFIRMED'} | Sharpe 2012-07..2021-10 "
                 f"{sh(early):.2f} (need 0.5) | 2021-11..end {sh(recent):.2f} (need 0.7) | "
                 f"corr CHIM {j['c'].corr(j['s']):+.2f} | CHIM {msh(j['c']):.2f} -> blend "
                 f"{msh(b):.2f} | whole run Sharpe {sh(r):.2f} | slip_ticks {self.slip_ticks} | "
                 f"rolls done in rebalance {self.rolls}")
