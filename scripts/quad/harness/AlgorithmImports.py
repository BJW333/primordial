"""Stand-in for QuantConnect's AlgorithmImports: just enough API, backed by the Yahoo data, to execute the v2 file end to end."""
import sys; sys.path.insert(0, "/home/claude/quad")
from datetime import datetime, timedelta
import numpy as np, pandas as pd
import engine as E

class Resolution: DAILY = "daily"; MINUTE = "minute"
class DataNormalizationMode: RAW = "raw"; ADJUSTED = "adj"; SCALED_RAW = "scaled_raw"
class BrokerageName: INTERACTIVE_BROKERS_BROKERAGE = 1
class AccountType: MARGIN = 1
class _Bars:
    def __init__(self, has): self.has = has
    def contains_key(self, sym): return self.has
class Slice:
    def __init__(self, has_bars=True): self.bars = _Bars(has_bars)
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
        d = E.CAL[i] if i < len(E.CAL) else pd.Timestamp(dt.date()) + pd.Timedelta(days=1)
        return datetime(d.year, d.month, d.day, 9, 30)
class _Exch: hours = _Hours()
class _Sec:
    exchange = _Exch()
    def __init__(self, algo, sym): self.a, self.s = algo, sym
    @property
    def price(self):
        p = RAWC[self.s.value].loc[self.a._day]; return 0.0 if np.isnan(p) else float(p)
    close = price
    @property
    def has_data(self): return self.price > 0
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
    def total_portfolio_value(self): return self.a._cash + sum(q * RAWC[t].loc[self.a._day] for t, q in self.a._sh.items())
class _Secs:
    def __init__(self, a): self.a = a
    def __getitem__(self, sym): return _Sec(self.a, sym)
class _Settings: minimum_order_margin_portfolio_percentage = 0.0
class _Eq:
    def __init__(self, s): self.symbol = s

class QCAlgorithm:
    END_AT_MIDNIGHT = False            # older LEAN stamps daily bars at the next midnight
    HISTORY_LAGS = False               # fault injection: history misses the bar just delivered
    live_mode = False
    def __init__(self):
        self._cash, self._sh, self._pend, self._day = 0.0, {}, {}, None
        self.portfolio, self.securities, self.settings = _Port(self), _Secs(self), _Settings()
        self.is_warming_up = False; self.logs = []; self.fees = 0.0; self._now = None; self.orders = 0; self.order_log = []
    def set_start_date(self, y, m, d): self._start = pd.Timestamp(y, m, d)
    def set_end_date(self, y, m, d): self._end = pd.Timestamp(y, m, d)
    def set_cash(self, c): self._cash = float(c)
    def set_brokerage_model(self, *a): pass
    def set_benchmark(self, *a): pass
    def add_equity(self, t, res=None, data_normalization_mode=None):
        assert data_normalization_mode == DataNormalizationMode.RAW; return _Eq(Symbol(t))
    def log(self, m): self.logs.append(m)
    def _stamp(self, d): return d + (pd.Timedelta(days=1) if self.END_AT_MIDNIGHT else pd.Timedelta(hours=16))
    def history(self, symbols, n, res, data_normalization_mode=None):
        assert data_normalization_mode == DataNormalizationMode.ADJUSTED
        single = isinstance(symbols, Symbol); syms = [symbols] if single else symbols
        i = E.CAL.get_loc(self._day) - (1 if self.HISTORY_LAGS else 0); win = E.CAL[max(0, i - n + 1): i + 1]; fr = []
        for s in syms:
            t = s.value; c = E.ADJC[t].loc[win].dropna()
            if c.empty: continue
            df = pd.DataFrame({"open": E.ADJO[t].loc[c.index], "close": c})
            df.index = pd.MultiIndex.from_arrays([[s] * len(df), df.index + (pd.Timedelta(days=1) if self.END_AT_MIDNIGHT else pd.Timedelta(hours=16))], names=["symbol", "time"]); fr.append(df)
        return pd.concat(fr) if fr else pd.DataFrame()
    def market_on_open_order(self, sym, q):
        self._pend[sym.value] = self._pend.get(sym.value, 0) + q; self.orders += 1; self.order_log.append((self._day, sym.value, q))
    @property
    def time(self): return (self._now if self._now is not None else self._stamp(self._day)).to_pydatetime()
    # ---- driver
    def run(self):
        self.initialize(); days = E.CAL[(E.CAL >= self._start) & (E.CAL <= self._end)]; eq = []
        prev = None
        for d in days:
            if prev is not None:
                for t in list(self._sh):                      # dividends in cash, then splits on the holdings
                    dv = DIV[t].loc[d]
                    if dv > 1e-9: self._cash += self._sh[t] * RAWC[t].loc[prev] * dv
                    s = SPLIT[t].loc[d]
                    if s != 1.0: self._sh[t] = self._sh[t] * s
                for t in list(self._pend):
                    s = SPLIT[t].loc[d]
                    if s != 1.0: self._pend[t] = int(self._pend[t] * s)
            for t, q in self._pend.items():                    # market-on-open fills, IB fees
                p = RAWO[t].loc[d]
                if np.isnan(p) or q == 0: continue
                f = E.ib_fee(q, p); self._cash -= q * p + f; self.fees += f
                self._sh[t] = self._sh.get(t, 0) + q
                if self._sh[t] == 0: del self._sh[t]
            self._pend = {}; self._day = d
            self.on_data(Slice())
            self._now = d + pd.Timedelta(days=1); self.on_data(Slice(False)); self.on_data(Slice(True)) if self.END_AT_MIDNIGHT else None; self._now = None   # a notice-only slice at midnight
            eq.append(self.portfolio.total_portfolio_value); prev = d
        self.on_end_of_algorithm()
        return pd.Series(eq, index=days)
