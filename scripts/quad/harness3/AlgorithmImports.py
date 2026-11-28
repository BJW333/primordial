"""Stand-in for QuantConnect's AlgorithmImports for the v3 file (decides before the open through scheduled events).
Backed by the Yahoo data. Day d: midnight dividends and splits -> scheduled events before the open (history ends at d-1)
-> market-on-open fills at d's raw open with IB fees -> mark at d's close."""
import sys; sys.path.insert(0, "/home/claude/quad")
from datetime import datetime, timedelta
import numpy as np, pandas as pd
import engine as E

class Resolution: DAILY = "daily"; MINUTE = "minute"
class DataNormalizationMode: RAW = "raw"; ADJUSTED = "adj"
class BrokerageName: INTERACTIVE_BROKERS_BROKERAGE = 1
class AccountType: MARGIN = 1
class Slice: pass
class BrokerageModelSecurityInitializer:
    def __init__(self, *a): pass
class FuncSecuritySeeder:
    def __init__(self, *a): pass
class Symbol:
    def __init__(self, v): self.value = v
    def __hash__(self): return hash(self.value)
    def __eq__(self, o): return isinstance(o, Symbol) and o.value == self.value
    def __repr__(self): return self.value
    def __lt__(self, o): return self.value < o.value

SPLIT = pd.DataFrame({t: E.RAW[t]["Stock Splits"] for t in E.RAW}).reindex(E.CAL).fillna(0.0).replace(0.0, 1.0)
FUT = SPLIT[::-1].cumprod()[::-1].shift(-1).fillna(1.0)            # product of splits after each date
CS = pd.DataFrame({t: E.RAW[t]["Close"] for t in E.RAW}).reindex(E.CAL)
OS = pd.DataFrame({t: E.RAW[t]["Open"] for t in E.RAW}).reindex(E.CAL)
RAWC = CS * FUT; RAWO = OS * FUT
DIV = (E.ADJC / E.ADJC.shift(1)) / (CS / CS.shift(1)) - 1

class _Hours:
    def get_next_market_open(self, dt, ext):
        i = E.CAL.searchsorted(pd.Timestamp(dt.date()), side="right")
        d = E.CAL[i] if i < len(E.CAL) else pd.Timestamp(dt.date()) + pd.Timedelta(days=3)
        return datetime(d.year, d.month, d.day, 9, 30)
class _Exch: hours = _Hours()
class _Sec:
    exchange = _Exch()
    def __init__(self, algo, sym): self.a, self.s = algo, sym
    @property
    def price(self): return self.a._px(self.s.value)
class _Hold:
    def __init__(self, algo, sym): self.a, self.symbol = algo, sym
    @property
    def quantity(self): return self.a._sh.get(self.symbol.value, 0)
    @property
    def invested(self): return self.quantity != 0
class _Port:
    def __init__(self, a): self.a = a
    def __getitem__(self, sym): return _Hold(self.a, sym)
    def values(self): return [_Hold(self.a, Symbol(t)) for t in list(self.a._sh)]
    @property
    def total_portfolio_value(self): return self.a._cash + sum(q * self.a._px(t, True) for t, q in self.a._sh.items())
class _Secs:
    def __init__(self, a): self.a = a
    def __getitem__(self, sym): return _Sec(self.a, sym)
class _Settings: minimum_order_margin_portfolio_percentage = 0.0
class _Eq:
    def __init__(self, s): self.symbol = s
class _Rules:
    def every_day(self, sym): return "every_day"
    def before_market_open(self, sym, minutes): return minutes
class _Schedule:
    def __init__(self): self.items = []
    def on(self, date_rule, minutes, fn): self.items.append((minutes, fn))

class QCAlgorithm:
    END_AT_MIDNIGHT = False      # older LEAN stamps daily bars at the next midnight
    LATE_FIRST_TRY = ()          # fault injection: dates on which the 09:00 history is a day short (fine at 09:20)
    LATE_ALL_DAY = ()            # ... and still short at 09:20
    NO_PRICE_ON = ()             # dates on which securities have no price before the open (first morning after a deployment)
    DOWN_ON = ()                 # dates the algorithm is not running (outage)
    live_mode = False
    brokerage_model = None
    def __init__(self):
        self._cash, self._sh, self._pend = 0.0, {}, {}
        self._d = None; self._prev = None; self._now = None; self._lag = 0
        self.portfolio, self.securities, self.settings = _Port(self), _Secs(self), _Settings()
        self.schedule, self.date_rules, self.time_rules = _Schedule(), _Rules(), _Rules()
        self.is_warming_up = False; self.logs = []; self.fees = 0.0; self.orders = 0; self.order_log = []
    def set_start_date(self, y, m, d): self._start = pd.Timestamp(y, m, d)
    def set_end_date(self, y, m, d): self._end = pd.Timestamp(y, m, d)
    def set_cash(self, c): self._cash = float(c)
    def set_brokerage_model(self, *a): pass
    def set_benchmark(self, *a): pass
    def set_security_initializer(self, *a): pass
    def get_last_known_prices(self, *a): return []
    def add_equity(self, t, res=None, data_normalization_mode=None):
        assert data_normalization_mode == DataNormalizationMode.RAW; return _Eq(Symbol(t))
    def log(self, m): self.logs.append(m)
    def _px(self, t, for_value=False):
        """before the open: yesterday's close in today's share terms (a split has already been applied)"""
        if not for_value and self._d in self.NO_PRICE_ON: return 0.0
        p = CS[t].loc[self._prev] * FUT[t].loc[self._d]; return 0.0 if np.isnan(p) else float(p)
    def history(self, symbols, n, res, data_normalization_mode=None):
        single = isinstance(symbols, Symbol); syms = [symbols] if single else symbols
        i = E.CAL.get_loc(self._prev) - self._lag; win = E.CAL[max(0, i - n + 1): i + 1]; fr = []
        for s in syms:
            t = s.value; c = E.ADJC[t].loc[win].dropna()
            if c.empty: continue
            if data_normalization_mode == DataNormalizationMode.ADJUSTED: df = pd.DataFrame({"open": E.ADJO[t].loc[c.index], "close": c})
            else:
                assert data_normalization_mode == DataNormalizationMode.RAW; df = pd.DataFrame({"open": RAWO[t].loc[c.index], "close": RAWC[t].loc[c.index]})
            df.index = pd.MultiIndex.from_arrays([[s] * len(df), df.index + (pd.Timedelta(days=1) if self.END_AT_MIDNIGHT else pd.Timedelta(hours=16))], names=["symbol", "time"]); fr.append(df)
        return pd.concat(fr) if fr else pd.DataFrame()
    def market_on_open_order(self, sym, q):
        self._pend[sym.value] = self._pend.get(sym.value, 0) + q; self.orders += 1; self.order_log.append((self._d, sym.value, q))
    @property
    def time(self): return self._now.to_pydatetime()
    def run(self):
        self.initialize(); days = E.CAL[(E.CAL >= self._start) & (E.CAL <= self._end)]; eq = []
        for d in days:
            self._prev = E.CAL[E.CAL.get_loc(d) - 1]; self._d = d
            for t in list(self._sh):                               # midnight: dividends in cash, then splits on the holdings
                dv = DIV[t].loc[d]
                if dv > 1e-9: self._cash += self._sh[t] * RAWC[t].loc[self._prev] * dv
                s = SPLIT[t].loc[d]
                if s != 1.0: self._sh[t] = self._sh[t] * s
            if d not in self.DOWN_ON:
                for minutes, fn in sorted(self.schedule.items, key=lambda x: -x[0]):   # 09:00 then 09:20
                    self._now = d + pd.Timedelta(hours=9, minutes=30) - pd.Timedelta(minutes=minutes)
                    self._lag = 1 if (d in self.LATE_ALL_DAY or (d in self.LATE_FIRST_TRY and minutes == max(m for m, _ in self.schedule.items))) else 0
                    fn()
            self._lag = 0
            for t, q in self._pend.items():                        # market-on-open fills, IB fees
                p = RAWO[t].loc[d]
                if np.isnan(p) or q == 0: continue
                f = E.ib_fee(q, p); self._cash -= q * p + f; self.fees += f
                self._sh[t] = self._sh.get(t, 0) + q
                if self._sh[t] == 0: del self._sh[t]
            self._pend = {}
            eq.append(self._cash + sum(q * RAWC[t].loc[d] for t, q in self._sh.items()))
        self._now = days[-1] + pd.Timedelta(hours=16); self._prev = days[-1]; self._d = days[-1]
        self.on_end_of_algorithm()
        return pd.Series(eq, index=days)
