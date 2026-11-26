import sys, warnings; sys.path.insert(0,'/home/claude/quad'); warnings.filterwarnings("ignore")
from engine import *
# ---------- B. execution check with hourly bars: decide on the 15:30 price, fill at the close
H = pickle.load(open("data/hourly.pkl", "rb"))
def p1530(t):
    x = H[t]; x = x[x.index.date < pd.Timestamp("2026-11-25").date()]
    out = {}
    for d, g in x.groupby(x.index.date):
        last_close = g["Close"].iloc[-1]
        g2 = g[g.index.time >= pd.Timestamp("15:30").time()]
        if len(g2): p = g2["Open"].iloc[0]
        else: p = g["Open"].iloc[-1] if len(g) <= 4 else g["Close"].iloc[-1]     # half day: last bar's open; thin fund: last trade
        out[pd.Timestamp(d)] = p / last_close
    return pd.Series(out)
RATIO = pd.DataFrame({t: p1530(t) for t in H}).reindex(CAL)
#print(", |move| median by fund (bp):", (RATIO.sub(1).abs().median() * 1e4).round(0).sort_values(ascending=False).head(8).to_dict())
class Prov(Signals):
    """indicators as they stand at 15:30: today's close replaced by the 15:30 price"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.Pv = (self.C * RATIO.reindex(self.idx).reindex(columns=self.C.columns))
    def px(self, t): return self.Pv[t].values
    def rsi(self, t, n):
        if (t, n) in self._rsi: return self._rsi[(t, n)]
        c = self.C[t].values; p = self.Pv[t].values; out = np.full(len(c), np.nan)
        idx = np.where(~np.isnan(c))[0]
        if len(idx) >= n + 1:
            cc = c[idx]; d = np.diff(cc); g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0)
            ag, al = g[:n].mean(), l[:n].mean()
            for i in range(n, len(d) + 1):            # state after change i-1 is (ag, al); provisional for position i+... 
                j = idx[i] if i < len(idx) else None
                # provisional value for day idx[i] uses state through idx[i-1]
                if i >= n + 0 and i < len(idx):
                    pass
                if i < len(d):
                    # day idx[i+1]'s provisional RSI from state after change i (i.e. through close idx[i])
                    ag2 = (ag * (n - 1) + g[i]) / n if i >= n else ag
                    al2 = (al * (n - 1) + l[i]) / n if i >= n else al
                if i >= n:
                    ag = (ag * (n - 1) + g[i]) / n if i < len(d) else ag; al = (al * (n - 1) + l[i]) / n if i < len(d) else al
        # simpler and exact: recompute states in a second clean pass
        out = np.full(len(c), np.nan)
        if len(idx) >= n + 1:
            cc = c[idx]; d = np.diff(cc); g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0)
            AG = np.full(len(cc), np.nan); AL = np.full(len(cc), np.nan)      # state after close m (m >= n)
            AG[n], AL[n] = g[:n].mean(), l[:n].mean()
            for m in range(n + 1, len(cc)):
                AG[m] = (AG[m - 1] * (n - 1) + g[m - 1]) / n; AL[m] = (AL[m - 1] * (n - 1) + l[m - 1]) / n
            for m in range(n + 1, len(cc)):
                pp = p[idx[m]]
                if np.isnan(pp): continue
                dd = pp - cc[m - 1]; a = (AG[m - 1] * (n - 1) + max(dd, 0)) / n; b = (AL[m - 1] * (n - 1) + max(-dd, 0)) / n
                out[idx[m]] = 100.0 if b == 0 else 100 - 100 / (1 + a / b)
        self._rsi[(t, n)] = out; return out
    def sma(self, t, n):
        if (t, n) not in self._sma:
            s = self.C[t]; self._sma[(t, n)] = ((s.rolling(n - 1).sum().shift(1) + self.Pv[t]) / n).values
        return self._sma[(t, n)]
