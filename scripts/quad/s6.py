import sys, warnings; sys.path.insert(0,'/home/claude/quad'); warnings.filterwarnings("ignore")
from engine import *
from s5 import Lab, scaled, key, REG, frontier, ref, WINS, win
pd.set_option("display.width", 280)
def show(rows): print(pd.DataFrame(rows).set_index("label").round(2).to_string())
# ---------- A. combination of the two kept changes, run once
def combo(L):
    def f(k, sl):
        dd = L.bdd[k]; th = 0.25 if dd < -0.30 else (0.5 if dd < -0.15 else 1.0)
        return scaled(combine(sl), round(float(REG.loc[L.D[k]]) * th, 4))
    return f
LA = Lab("2020-01-01", "2026-12-31"); LO = Lab("2013-01-01", "2019-12-31")
z = pickle.load(open("out/s5.pkl", "rb")); FA, FO = z["FA"], z["FO"]
ea, _ = LA.run(combo(LA)); eo, _ = LO.run(combo(LO))
for w, (a, b) in WINS.items():
    s = win(ea, a, b); rd, ru, rk = ref(FA[w], s["cagr"]); print(f"COMBO {w}: {s['cagr']:.0f}% / {s['maxdd']:.0f}%  sharpe {s['sharpe']:.2f} ulcer {s['ulcer']:.1f} worst day {s['worst_day']:.0f} | same-return fixed base: drop {rd:.0f}, ulcer {ru:.1f}, size {rk:.2f}")
s = stats(eo); rd, ru, rk = ref(FO["O"], s["cagr"]); print(f"COMBO 2013-19: {s['cagr']:.0f}% / {s['maxdd']:.0f}% sharpe {s['sharpe']:.2f} | same-return fixed base drop {rd:.0f}")
print("COMBO years:", years(ea)); print("BASE years:", years(LA.base))
sc = pd.Series([round(float(REG.loc[d]) * (0.25 if LA.bdd[k] < -0.30 else (0.5 if LA.bdd[k] < -0.15 else 1.0)), 3) for k, d in enumerate(LA.D)], index=LA.D)
print("COMBO size: mean %.2f; share of days by size:" % sc.mean(), (sc.value_counts(normalize=True).sort_index() * 100).round(0).to_dict())
print("REGIME now:", float(REG.iloc[-1]), " base drawdown now: %.0f%%" % (LA.bdd[-1] * 100), " size now:", sc.iloc[-1])
# combo at smaller fixed sizes (what it takes to reach a given worst drop)
rows = []
for kk in [1.0, 0.75, 0.5, 0.35, 0.25, 0.15]:
    e, _ = LA.run(lambda k, sl, kk=kk: scaled(combo(LA)(k, sl), kk) if kk < 1 else combo(LA)(k, sl)); s = stats(e, f"COMBO x {kk}"); s["H2 ret/drop"] = "%.0f/%.0f" % (win(e, *WINS["H2"])["cagr"], win(e, *WINS["H2"])["maxdd"])
    e2, _ = LO.run(lambda k, sl, kk=kk: scaled(combo(LO)(k, sl), kk) if kk < 1 else combo(LO)(k, sl)); s["2013-19 ret/drop"] = "%.0f/%.0f" % (stats(e2)["cagr"], stats(e2)["maxdd"]); s["yrs"] = str(years(e)); rows.append(s)
show(rows)
pickle.dump(dict(ea=ea, eo=eo, sc=sc), open("out/s6.pkl", "wb"))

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
print("\n15:30 price vs close, |move| median by fund (bp):", (RATIO.sub(1).abs().median() * 1e4).round(0).sort_values(ascending=False).head(8).to_dict())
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
start = "2024-01-10"
S0 = Signals(start); SL0 = S0.all(); D = S0.idx[S0.first:]
S1 = Prov(start); SL1 = S1.all()
# self-check: Prov with ratio 1 must equal Signals
sv = RATIO.copy(); RATIO.loc[:, :] = 1.0; S2 = Prov(start); same = sum(a == b for a, b in zip(S2.all(), SL0)); RATIO.loc[:, :] = sv.values
print("self-check (15:30 price := close): identical decisions on", same, "of", len(SL0), "days")
agree = np.mean([a == b for a, b in zip(SL1, SL0)]); print("decisions at 15:30 equal the at-close decisions on %.0f%% of days" % (agree * 100))
rows = []
T0 = [(qc_label(sl), combine(sl)) for sl in SL0]; T1 = [(qc_label(sl), combine(sl)) for sl in SL1]
for lab, T, fill in [("next open (the file as written)", T0, "open"), ("decide at 15:30, fill at the close", T1, "close"), ("decide at 15:30, fill at the close, 10 bp a side", T1, "close"), ("ideal: read the close, fill at it", T0, "close")]:
    e, info = simulate(T, D, integer=False, fee=None, bps=10 if "10 bp" in lab else 5, fill=fill); s = stats(e, lab + f"  [{start[:7]} to 2026-11]"); s["yrs"] = str(years(e)); rows.append(s)
    if lab.startswith("decide at 15:30, fill at the close") and "10" not in lab: e1530 = e
    if lab.startswith("next"): enext = e
show(rows)
for a, b in [("2024-01-10", "2024-12-31"), ("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-12-31")]:
    print(a[:4], "next open: %.0f%% / %.0f%%   15:30->close: %.0f%% / %.0f%%" % (win(enext, a, b)["cagr"], win(enext, a, b)["maxdd"], win(e1530, a, b)["cagr"], win(e1530, a, b)["maxdd"]))
pickle.dump(dict(enext=enext, e1530=e1530), open("out/s6b.pkl", "wb"))
