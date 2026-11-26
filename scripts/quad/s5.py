import sys, warnings, time; sys.path.insert(0,'/home/claude/quad'); warnings.filterwarnings("ignore")
from engine import *
pd.set_option("display.width", 280); pd.set_option("display.max_rows", 200)
L3 = {"TQQQ","TECL","SOXL","SPXL","LABU"}
SMA200Q = ADJC["QQQ"].rolling(200).mean(); VIX = ADJC["^VIX"]
# REGIME dial (month-end)
spy = ADJC["SPY"]; v21 = spy.pct_change().rolling(21).std()
me = CAL[[i for i in range(len(CAL)-1) if CAL[i].month != CAL[i+1].month]]
vme = v21.loc[me]; pct = vme.rolling(60, min_periods=24).apply(lambda x: (x <= x[-1]).mean(), raw=True)
mom = (spy / spy.shift(252) - 1).loc[me]
reg = pd.Series(0.7, index=me); reg[(pct <= 0.20) & (mom > 0)] = 1.0; reg[(pct >= 0.80) | (mom < 0)] = 0.35
REG = reg.reindex(CAL).ffill().fillna(0.7)

def scaled(w, k):
    out = {s: x * k for s, x in w.items() if x * k > 1e-9}; left = sum(w.values()) * (1 - k)
    if left > 1e-9: out["BIL"] = out.get("BIL", 0) + left
    return out
def key(w, q=4): return tuple(sorted((s, round(x, q)) for s, x in w.items() if x > 1e-6))

class Lab:
    def __init__(self, start, end):
        S = Signals(start, end); self.S = S; self.SL = S.all(); self.D = S.idx[S.first:]; n = len(self.D)
        self.dip = []
        for j, sl in enumerate(self.SL):
            i = S.first + j; d = {}
            d["T10"] = len(sl["T10"]) == 1 and next(iter(sl["T10"])) in ("TECL","SOXL","SPXL","LABU")
            d["T11"] = sl["T11"] == {"SPXL": 1.0} or (sl["T11"] == {"TQQQ": 1.0} and S.rsi("TQQQ", 10)[i] < 30)
            d["S2"] = sl["S2"] in ({"TECL": 1.0}, {"SOXL": 1.0}); d["S3"] = sl["S3"] == {"SOXL": 1.0}
            self.dip.append(d)
        self.base, self.binfo = self.run(lambda k, sl: combine(sl), base_label=True)
        r = self.base.pct_change()
        self.vol21 = (r.rolling(21).std() * 252 ** .5).values
        self.bdd = (self.base / self.base.cummax() - 1).values
        # sleeves alone, for inverse-vol weights
        se = {}
        for nme in ["T10","T11","S2","S3"]:
            en, _ = simulate([dict(sl[nme]) for sl in self.SL], self.D, integer=False, fee=None, bps=5); se[nme] = en.pct_change()
        iv = 1 / pd.DataFrame(se).rolling(63).std().shift(1); iv = iv.div(iv.sum(axis=1), axis=0)
        self.ivw = iv.fillna(0.25).round(2)
    def run(self, f, base_label=False, **kw):
        T = []
        for k, sl in enumerate(self.SL):
            w = f(k, sl); T.append((qc_label(sl) if base_label else key(w), w))
        a = dict(integer=False, fee=None, bps=5); a.update(kw)
        return simulate(T, self.D, **a)

def changes(L):
    D = L.D
    def net(k, sl):
        w = combine(sl)
        for a, b in [("TQQQ","SQQQ"),("SOXL","SOXS"),("TECL","TECS"),("QQQ","PSQ")]:
            x, y = w.get(a, 0), w.get(b, 0); m = min(x, y)
            if m > 0:
                w[a] = x - m; w[b] = y - m; w["BIL"] = w.get("BIL", 0) + 2 * m
        lu = 1.5 * w.get("UVXY", 0) + 2 * w.get("UVIX", 0); su = w.get("SVIX", 0) + 0.5 * w.get("SVXY", 0)
        if lu > 0 and su > 0:
            before = sum(w.get(s, 0) for s in ("UVXY","UVIX","SVIX","SVXY"))
            if lu >= su:
                f = (lu - su) / lu
                for s in ("UVXY","UVIX"): w[s] = w.get(s, 0) * f
                w["SVIX"] = 0; w["SVXY"] = 0
            else:
                f = (su - lu) / su
                for s in ("SVIX","SVXY"): w[s] = w.get(s, 0) * f
                w["UVXY"] = 0; w["UVIX"] = 0
            w["BIL"] = w.get("BIL", 0) + before - sum(w.get(s, 0) for s in ("UVXY","UVIX","SVIX","SVXY"))
        return {s: x for s, x in w.items() if x > 1e-9}
    def cap3(k, sl, cap=0.60):
        w = combine(sl); g = sum(x for s, x in w.items() if s in L3)
        if g > cap:
            f = cap / g
            for s in list(w):
                if s in L3: w[s] *= f
            w["BIL"] = w.get("BIL", 0) + g - cap
        return w
    def capsoxl(k, sl, cap=0.15):
        w = combine(sl); x = w.get("SOXL", 0)
        if x > cap: w["SOXL"] = cap; w["TQQQ"] = w.get("TQQQ", 0) + x - cap
        return w
    def alltqqq(k, sl):
        w = combine(sl); x = w.pop("SOXL", 0) + w.pop("TECL", 0)
        if x: w["TQQQ"] = w.get("TQQQ", 0) + x
        return w
    def halfdip(k, sl):
        out = {}
        for n, d in sl.items():
            dd = scaled(d, 0.5) if L.dip[k][n] else d
            for s, x in dd.items(): out[s] = out.get(s, 0) + 0.25 * x
        return out
    def swap(frm, to, frac=1.0):
        def f(k, sl):
            w = combine(sl)
            for s in frm:
                x = w.get(s, 0)
                if x:
                    w[s] = x * (1 - frac); w[to] = w.get(to, 0) + x * frac
            return {s: x for s, x in w.items() if x > 1e-9}
        return f
    def voltarget(k, sl, tgt=0.40):
        v = L.vol21[k]; sc = 1.0 if (np.isnan(v) or v <= 0) else min(1.0, tgt / v)
        return scaled(combine(sl), max(0.1, round(sc, 1)))
    def vixgate(k, sl): return scaled(combine(sl), 0.5) if VIX.loc[D[k]] > 30 else combine(sl)
    def regime(k, sl): return scaled(combine(sl), float(REG.loc[D[k]]))
    def throttle(k, sl):
        dd = L.bdd[k]; return scaled(combine(sl), 0.25 if dd < -0.30 else (0.5 if dd < -0.15 else 1.0))
    def invvol(k, sl): return combine(sl, w=L.ivw.iloc[k].to_dict())
    def gold(k, sl):
        w = {s: x * 0.8 for s, x in combine(sl).items()}; w["GLD"] = 0.2; return w
    def trendhalf(k, sl):
        w = combine(sl)
        if ADJC["QQQ"].loc[D[k]] < SMA200Q.loc[D[k]]:
            for s in list(w):
                if s in L3: w["BIL"] = w.get("BIL", 0) + w[s] * 0.5; w[s] *= 0.5
        return w
    C = {
      "1 re-set weights daily": (lambda k, sl: combine(sl), dict(rebalance="daily", band=0.02)),
      "2 net opposite funds": (net, {}),
      "3 cap 3x-long at 60%": (cap3, {}),
      "4 cap SOXL at 15%": (capsoxl, {}),
      "5 SOXL, TECL -> TQQQ": (alltqqq, {}),
      "6 dip buys half size": (halfdip, {}),
      "7 long-vol leg off": (swap(("UVXY","UVIX"), "BIL"), {}),
      "8 long-vol leg half": (swap(("UVXY","UVIX"), "BIL", 0.5), {}),
      "9 short-vol leg off": (swap(("SVIX","SVXY"), "BIL"), {}),
      "10 vol target 40%": (voltarget, {}),
      "11 VIX > 30 half": (vixgate, {}),
      "12 REGIME dial": (regime, {}),
      "13 drawdown throttle": (throttle, {}),
      "14 inverse-vol sleeves": (invvol, {}),
      "15 20% gold": (gold, {}),
      "16 QQQ < 200d: 3x half": (trendhalf, {}),
      "17 trade at the same close": (lambda k, sl: combine(sl), dict(fill="close", base_label=True)),
    }
    for drop in ["T10","T11","S2","S3"]:
        keep = [n for n in ["T10","T11","S2","S3"] if n != drop]
        C[f"info: without {drop}"] = ((lambda keep: lambda k, sl: combine(sl, w={n: 1/3 for n in keep}, only=keep))(keep), {})
    return C

def win(e, a, b):
    x = e.loc[a:b]; return stats(x)
WINS = {"full": ("2020-01-01", "2026-12-31"), "H1": ("2020-01-01", "2022-12-31"), "H2": ("2023-01-01", "2026-12-31")}
def frontier(L, wins):
    ks = np.round(np.arange(0.05, 1.0001, 0.05), 2); F = {w: [] for w in wins}
    for kk in ks:
        e, _ = L.run(lambda k, sl, kk=kk: scaled(combine(sl), kk) if kk < 1 else combine(sl), base_label=(kk == 1))
        for w, (a, b) in wins.items(): F[w].append(win(e, a, b))
    return ks, {w: pd.DataFrame(v) for w, v in F.items()}
def ref(Fw, c):
    cg = Fw["cagr"].values
    if c >= cg[-1]: return Fw.iloc[-1]["maxdd"], Fw.iloc[-1]["ulcer"], 1.0
    if c <= cg[0]: return Fw.iloc[0]["maxdd"] * max(c, 0) / cg[0], Fw.iloc[0]["ulcer"] * max(c, 0) / cg[0], 0.05 * max(c, 0) / cg[0]
    return np.interp(c, cg, Fw["maxdd"].values), np.interp(c, cg, Fw["ulcer"].values), np.interp(c, cg, np.round(np.arange(0.05, 1.0001, 0.05), 2))

if __name__ == "__main__":
    t0 = time.time()
    LA = Lab("2020-01-01", "2026-12-31"); LO = Lab("2013-01-01", "2019-12-31")
    ks, FA = frontier(LA, WINS); _, FO = frontier(LO, {"O": ("2013-01-01", "2019-12-31")})
    print("fixed-size base, 2020-26:"); print(FA["full"].assign(k=ks)[["k","cagr","vol","sharpe","maxdd","calmar","ulcer","worst_day"]].round(2).iloc[[0,1,2,3,4,5,7,9,11,14,19]].to_string(index=False))
    print("fixed-size base, 2013-19:"); print(FO["O"].assign(k=ks)[["k","cagr","vol","sharpe","maxdd","calmar","ulcer","worst_day"]].round(2).iloc[[1,3,5,9,14,19]].to_string(index=False))
    rows = []; EQ = {}
    CA, CO = changes(LA), changes(LO)
    for name in CA:
        fa, kwa = CA[name]; fo, kwo = CO[name]
        ea, ia = LA.run(fa, **kwa); eo, io = LO.run(fo, **kwo); EQ[name] = (ea, eo)
        row = dict(change=name); ok = True
        for w, (a, b) in WINS.items():
            s = win(ea, a, b); rd, ru, rk = ref(FA[w], s["cagr"])
            row[f"{w} ret/drop"] = f"{s['cagr']:.0f}/{s['maxdd']:.0f}"; row[f"{w} same-ret base drop"] = round(rd)
            if w == "full":
                row["ulcer/base"] = f"{s['ulcer']:.1f}/{ru:.1f}"; row["sharpe"] = round(s["sharpe"], 2); row["worst day"] = round(s["worst_day"]); row["base size"] = round(rk, 2)
                ok &= (s["maxdd"] > rd) and (s["ulcer"] < ru)
            else: ok &= s["maxdd"] > rd
        s = stats(eo); rd, ru, rk = ref(FO["O"], s["cagr"]); row["O ret/drop"] = f"{s['cagr']:.0f}/{s['maxdd']:.0f}"; row["O same-ret base drop"] = round(rd); ok &= s["maxdd"] > rd
        row["KEEP"] = "yes" if ok else "no"; rows.append(row)
    print(pd.DataFrame(rows).set_index("change").to_string())
    pickle.dump(dict(rows=rows, EQ=EQ, FA=FA, FO=FO, ks=ks, baseA=LA.base, baseO=LO.base), open("out/s5.pkl", "wb"))
    print("secs", round(time.time() - t0))
