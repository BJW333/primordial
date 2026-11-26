"""Python replication of QuadEnsemble (QC). Signals at the close of day t, orders fill at the open of t+1."""
import pickle, numpy as np, pandas as pd
from datetime import datetime

RAW = pickle.load(open("/home/claude/quad/data/px.pkl", "rb"))
CAL = RAW["SPY"].index
def _panel(col):
    return pd.DataFrame({t: RAW[t][col] for t in RAW}).reindex(CAL)
_c, _o, _a = _panel("Close"), _panel("Open"), _panel("Adj Close")
ADJC = _a                                   # split + dividend adjusted close (what QC's default ADJUSTED mode shows)
ADJO = _o * (_a / _c)
ADJH = _panel("High") * (_a / _c); ADJL = _panel("Low") * (_a / _c)
# raw (as-traded) prices: undo later splits
def _raw_factor(t):
    s = RAW[t]["Stock Splits"].reindex(CAL).fillna(0.0).replace(0.0, 1.0)
    f = s[::-1].cumprod()[::-1].shift(-1).fillna(1.0)      # product of splits AFTER each date
    return f
RAWC = pd.DataFrame({t: _c[t] * _raw_factor(t) for t in RAW})
SVIX_LIVE = UVIX_LIVE = pd.Timestamp("2022-03-30")

def wilder_rsi(close: np.ndarray, n: int) -> np.ndarray:
    """LEAN RSI with Wilders smoothing: seed = simple mean of the first n changes, then Wilder. NaN until ready."""
    out = np.full(len(close), np.nan)
    idx = np.where(~np.isnan(close))[0]
    if len(idx) < n + 1: return out
    c = close[idx]; d = np.diff(c)
    g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0)
    ag, al = g[:n].mean(), l[:n].mean()
    def val(ag, al): return 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
    out[idx[n]] = val(ag, al)
    for i in range(n, len(d)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n
        out[idx[i + 1]] = val(ag, al)
    return out

class Signals:
    """Indicators built from `warm` bars before `start` (QC warm-up), sleeve weights for every day."""
    def __init__(self, start="2020-01-01", end="2026-12-31", warm=215, P=None):
        self.P = dict(ob=0.0, os=0.0, sma_long=200, sma3=202)      # shifts used only by the fragility check
        if P: self.P.update(P)
        i0 = max(0, CAL.searchsorted(pd.Timestamp(start)) - warm)
        self.idx = CAL[i0:CAL.searchsorted(pd.Timestamp(end), side="right")]
        self.C = ADJC.loc[self.idx]; self.first = CAL.searchsorted(pd.Timestamp(start)) - i0
        self._rsi, self._sma = {}, {}
    def rsi(self, t, n):
        if (t, n) not in self._rsi: self._rsi[(t, n)] = wilder_rsi(self.C[t].values, n)
        return self._rsi[(t, n)]
    def sma(self, t, n):
        if (t, n) not in self._sma: self._sma[(t, n)] = self.C[t].rolling(n).mean().values
        return self._sma[(t, n)]
    def px(self, t): return self.C[t].values

    # each sleeve returns {ticker: weight} summing to <= 1 (the ensemble multiplies by 0.25)
    def t10(self, i):
        ob, os_ = self.P["ob"], self.P["os"]
        r = lambda t: self.rsi(t, 10)[i]
        g = lambda t, d: (d if np.isnan(r(t)) else r(t))
        core = ["VTV", "VOX", "TECL", "XLP", "TQQQ", "XLY", "FAS", "SPY", "SOXL", "SPXL", "XLK"]
        if any(np.isnan(r(t)) for t in core): return {}
        if (g("QQQE",0)>79+ob or g("VTV",0)>79+ob or g("VOX",0)>79+ob or g("TECL",0)>79+ob or g("VOOG",0)>79+ob or g("VOOV",0)>79+ob
                or g("XLP",0)>75+ob or g("TQQQ",0)>79+ob or g("XLY",0)>80+ob or g("FAS",0)>80+ob or g("SPY",0)>80+ob):
            return {"UVXY": 1.0}
        if g("TQQQ",50) < 30+os_: return {"TECL": 1.0}
        if g("SOXL",50) < 30+os_: return {"SOXL": 1.0}
        if g("SPXL",50) < 30+os_: return {"SPXL": 1.0}
        if not np.isnan(r("LABU")) and r("LABU") < 25+os_: return {"LABU": 1.0}
        vs = "SVIX" if self.idx[i] >= SVIX_LIVE else "SVXY"
        if np.isnan(r("KMLM")) or r("XLK") > r("KMLM"):
            return {"TECL": 1/3, "SOXL": 1/3, vs: 1/3}
        return {"SQQQ": 0.5, "TLT": 0.5}

    def _bb(self, i, r10, r20, tq, tqs, rsh):
        if r20("TLT") > r20("PSQ"): return "QQQ"
        if tq > tqs:
            if r10("PSQ") < 35: return "PSQ"
            if r20("AGG") > rsh: return "TQQQ"
            return "PSQ"
        return "PSQ" if r10("IEF") > r20("PSQ") else "SQQQ"
    def _fb(self, i, r10, r20, tq, tqs, rsh):
        q = self.px("QQQ"); q60 = (q[i] / q[i - 60] - 1) * 100 if i >= 60 else 0.0
        if q60 < -12: return "QLD" if r10("BND") > r10("QQQ") else "BTAL"
        if tq > tqs:
            if r10("PSQ") < 35: return "PSQ"
            if r20("AGG") > rsh: return "TQQQ"
            return "PSQ"
        return "PSQ" if r10("IEF") > r20("PSQ") else "SQQQ"
    def t11(self, i):
        ob, os_ = self.P["ob"], self.P["os"]
        r10 = lambda t: self.rsi(t, 10)[i]; r20 = lambda t: self.rsi(t, 20)[i]
        rsh = self.rsi("SH", 60)[i]
        sp, tq = self.px("SPY")[i], self.px("TQQQ")[i]
        sps, tqs = self.sma("SPY", self.P["sma_long"])[i], self.sma("TQQQ", 20)[i]
        need = [r10(t) for t in ["SPY","IOO","TQQQ","VTV","XLF","XLK","PSQ","BND","QQQ","IEF"]] + [r20(t) for t in ["TLT","PSQ","AGG"]] + [rsh, sps, tqs]
        if any(np.isnan(x) for x in need): return {}
        five = ["SPY","IOO","TQQQ","VTV","XLF"]
        if any(r10(t) > 79+ob for t in five):
            if any(r10(t) > 81+ob for t in five): return {"UVXY": 1.0}
            return {"UVXY": 1/3, "BIL": 1/3, "BTAL": 1/3}
        if r10("TQQQ") < 30+os_: return {"TQQQ": 1.0}
        if r10("SPY") < 30+os_: return {"SPXL": 1.0}
        if sp > sps:
            kr, ks = r10("KMLM"), self.sma("KMLM", 20)[i]
            bull = {"TECL": 1/3, "SOXL": 1/3, "TQQQ": 1/3}
            if np.isnan(kr) or np.isnan(ks) or r10("XLK") > kr: return bull
            if self.px("KMLM")[i] < ks: return bull
            return {"TECS": 1/3, "SOXS": 1/3, "SQQQ": 1/3}
        w = {}
        for s in (self._bb(i, r10, r20, tq, tqs, rsh), self._fb(i, r10, r20, tq, tqs, rsh)): w[s] = w.get(s, 0) + 0.5
        return w
    def s2(self, i):
        ob, os_ = self.P["ob"], self.P["os"]
        tq = self.px("TQQQ")[i]; tr, sr, qr, br = self.rsi("TQQQ",10)[i], self.rsi("SOXL",10)[i], self.rsi("SQQQ",10)[i], self.rsi("BSV",10)[i]
        s200, s20 = self.sma("TQQQ", self.P["sma_long"])[i], self.sma("TQQQ", 20)[i]
        if any(np.isnan(x) for x in [tr, sr, qr, br, s200, s20]): return {}
        if tq > s200: return {"UVXY": 1.0} if tr > 79+ob else {"TQQQ": 1.0}
        if tr < 31+os_: return {"TECL": 1.0}
        if sr < 30+os_: return {"SOXL": 1.0}
        if tq < s20: return {"SQQQ": 1.0} if qr > br else {"BSV": 1.0}
        return {"TQQQ": 1.0}
    def s3(self, i):
        ob, os_ = self.P["ob"], self.P["os"]; n = self.P["sma3"]
        names = ["SPY", "QQQ", "SMH", "SOXL"]
        sm = [self.sma(t, n)[i] for t in names]; r15 = [self.rsi(t, 15)[i] for t in names]
        r8q, r8s = self.rsi("QQQ", 8)[i], self.rsi("SMH", 8)[i]
        if any(np.isnan(x) for x in sm + r15 + [r8q, r8s]): return {}
        bull = sum(self.px(t)[i] > s for t, s in zip(names, sm)) >= 3
        if bull:
            if any(x > 72+ob for x in r15):
                uv = self.px("UVIX")[i]
                return {"UVIX": 1.0} if (self.idx[i] >= UVIX_LIVE and not np.isnan(uv) and uv > 0) else {"UVXY": 1.0}
            return {"TQQQ": 0.5, "SOXL": 0.5}
        if r8q < 29+os_ or r8s < 31+os_: return {"SOXL": 1.0}
        return {}
    def all(self):
        """list over days (from `first`) of dict sleeve -> weights"""
        return [dict(T10=self.t10(i), T11=self.t11(i), S2=self.s2(i), S3=self.s3(i)) for i in range(self.first, len(self.idx))]

def ib_fee(qty, px):
    f = 0.005 * abs(qty); val = abs(qty) * px
    if f < 1.0: return 1.0
    return min(f, 0.005 * val)

def simulate(targets, dates, cash0=10_000.0, integer=True, fee="ib", bps=0.0, fill="open", rebalance="change", band=0.0):
    """targets: list (one per day in `dates`) of {ticker: weight of equity}; decided at that day's close.
    rebalance: 'change' = trade only when the target dict changes (as the QC file does); 'daily' = re-set weights every day.
    fill: 'open' = next day's open (QC file); 'close' = the same close the signal is read from.
    Returns equity series (close marks), turnover, fees."""
    O = ADJO.loc[dates]; C = ADJC.loc[dates]
    cash, sh, pend = cash0, {}, {}
    last = None; eq = np.empty(len(dates)); fees = 0.0; traded = 0.0; nchg = 0
    def execute(orders, price_row):
        nonlocal cash, fees, traded
        for s, q in orders.items():
            p = price_row[s]
            if np.isnan(p) or q == 0: continue
            v = q * p
            f = (ib_fee(q, p) if fee == "ib" else 0.0) + abs(v) * bps / 1e4
            cash -= v + f; fees += f; traded += abs(v)
            sh[s] = sh.get(s, 0.0) + q
            if abs(sh[s]) < 1e-12: del sh[s]
    for k in range(len(dates)):
        if pend: execute(pend, O.iloc[k]); pend = {}
        crow = C.iloc[k]
        pv = cash + sum(q * crow[s] for s, q in sh.items())
        tg = targets[k]
        key = tuple(sorted((s, round(w, 6)) for s, w in tg.items())) if not isinstance(tg, tuple) else tg
        if isinstance(tg, tuple): key, tg = tg         # (label, weights) form
        if (rebalance == "daily") or key != last:
            orders = {}
            for s, q in sh.items():
                if s not in tg: orders[s] = -q
            for s, w in tg.items():
                p = crow[s]
                if np.isnan(p) or p <= 0: continue
                tq = pv * w / p
                if integer: tq = int(tq)
                cur = int(sh.get(s, 0)) if integer else sh.get(s, 0.0)
                d = tq - cur
                if rebalance == "daily" and key == last and band > 0 and abs(d * p) < band * pv: continue
                if d != 0: orders[s] = d
            if key != last: nchg += 1
            last = key
            if fill == "close":
                execute(orders, crow); pv = cash + sum(q * crow[s] for s, q in sh.items())
            else: pend = orders
        eq[k] = pv
    e = pd.Series(eq, index=dates)
    return e, dict(fees=fees, traded=traded, changes=nchg)

def stats(e, label=""):
    r = e.pct_change().dropna(); yrs = (e.index[-1] - e.index[0]).days / 365.25
    cagr = (e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1
    dd = e / e.cummax() - 1
    vol = r.std() * 252 ** .5
    return dict(label=label, cagr=cagr * 100, vol=vol * 100, sharpe=r.mean() * 252 / vol if vol > 0 else np.nan, maxdd=dd.min() * 100,
                calmar=cagr / abs(dd.min()) if dd.min() < 0 else np.nan, worst_day=r.min() * 100,
                ulcer=float(np.sqrt((dd ** 2).mean()) * 100), underwater=float((dd < -0.10).mean() * 100))

def years(e):
    y = e.groupby(e.index.year).last(); first = e.iloc[0]
    return ((y / y.shift(1).fillna(first) - 1) * 100).round(0).astype(int).to_dict()

def combine(sl, w=None, only=None):
    w = w or dict(T10=.25, T11=.25, S2=.25, S3=.25); out = {}
    for name, d in sl.items():
        if only and name not in only: continue
        for s, x in d.items(): out[s] = out.get(s, 0.0) + x * w[name]
    return out

def qc_label(sl):
    """the QC file's change label: per-sleeve picks"""
    return tuple((n, tuple(sorted((s, round(x, 6)) for s, x in d.items()))) for n, d in sl.items())
