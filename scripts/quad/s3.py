import sys, warnings; sys.path.insert(0,'/home/claude/quad'); warnings.filterwarnings("ignore")
from engine import *
pd.set_option("display.width", 250)
z = pickle.load(open("out/s1.pkl","rb")); SL, D, e = z["SL"], z["D"], z["e_b"]
def show(rows): print(pd.DataFrame(rows).set_index("label").round(2).to_string())
# --- engine check: independent vectorised daily-rebalance, close fill, no cost
W = pd.DataFrame([combine(sl) for sl in SL], index=D).fillna(0.0)
cc = ADJC.loc[D, W.columns].pct_change()
r_vec = (W.shift(1) * cc).sum(axis=1); e_vec = (1 + r_vec).cumprod()
e_eng, _ = simulate([combine(sl) for sl in SL], D, integer=False, fee=None, bps=0, fill="close", rebalance="daily")
print("engine check (daily rebalance, close fill): engine x%.1f vs vectorised x%.1f" % (e_eng.iloc[-1]/e_eng.iloc[0], e_vec.iloc[-1]/e_vec.iloc[1]))
# --- sleeves alone (each at 100%), next-open fill, 5bp
rows = []; SE = {}
for n in ["T10","T11","S2","S3"]:
    T = [((n, tuple(sorted(sl[n].items()))), dict(sl[n])) for sl in SL]
    en, info = simulate(T, D, integer=False, fee=None, bps=5); SE[n] = en
    s = stats(en, n + " alone"); s["changes/yr"] = info["changes"]/6.9; rows.append(s)
    ec, _ = simulate(T, D, integer=False, fee=None, bps=5, fill="close"); s2 = stats(ec, n + " alone, close fill"); rows.append(s2)
rows.append(stats(e, "ENSEMBLE (BASE)"))
# benchmarks
def bench(tg, label, reb="daily", band=0.02):
    en, _ = simulate(tg, D, integer=False, fee=None, bps=5, rebalance=reb, band=band); return en, stats(en, label)
BN = {}
BN["TQQQ"], s = bench([{"TQQQ":1.0}]*len(D), "hold TQQQ", "change"); rows.append(s)
BN["SOXL"], s = bench([{"SOXL":1.0}]*len(D), "hold SOXL", "change"); rows.append(s)
BN["SPY"], s = bench([{"SPY":1.0}]*len(D), "hold SPY", "change"); rows.append(s)
sma = ADJC["TQQQ"].rolling(200).mean().loc[D]; above = (ADJC["TQQQ"].loc[D] > sma)
BN["TQ200"], s = bench([{"TQQQ":1.0} if a else {"BIL":1.0} for a in above], "TQQQ above its 200-day avg, else T-bills", "change"); rows.append(s)
avg = W.mean().to_dict()
BN["FIX"], s = bench([avg]*len(D), "fixed mix = the ensemble's average weights, rebalanced daily"); rows.append(s)
show(rows)
for n in ["T10","T11","S2","S3"]: print(n, years(SE[n]))
for n in BN: print(n, years(BN[n]))
R = pd.DataFrame({n: SE[n].pct_change() for n in SE}).dropna()
print("\ndaily correlation between sleeves:\n", R.corr().round(2).to_string())
print("correlation on the ensemble's 50 worst days:\n", R.loc[e.pct_change().nsmallest(50).index].corr().round(2).to_string())
print("ensemble vs TQQQ daily corr:", round(e.pct_change().corr(BN["TQQQ"].pct_change()),2), " vs SOXL:", round(e.pct_change().corr(BN["SOXL"].pct_change()),2))
# agreement: how often do all four point the same way
def side(d):
    L = sum(w for s,w in d.items() if s in ("TQQQ","TECL","SOXL","SPXL","LABU","QLD","QQQ","SVIX","SVXY"))
    S_ = sum(w for s,w in d.items() if s in ("SQQQ","SOXS","TECS","PSQ","SH","UVXY","UVIX"))
    return "L" if L > 0.5 else ("S" if S_ > 0.5 else "N")
sd = pd.DataFrame([{n: side(sl[n]) for n in sl} for sl in SL], index=D)
nl = (sd == "L").sum(1); ns = (sd == "S").sum(1)
print("\nsleeves long (count): share of days", (nl.value_counts(normalize=True).sort_index()*100).round(0).to_dict(), " sleeves short/vol (count):", (ns.value_counts(normalize=True).sort_index()*100).round(0).to_dict())
gross3 = W.reindex(columns=["TQQQ","TECL","SOXL","SPXL","LABU"]).sum(1)
print("share of days with >=90% of equity in 3x long funds:", round((gross3>=0.9).mean()*100), "%;  avg gross long-3x", round(gross3.mean()*100), "%")
nxt = e.pct_change().shift(-1)
print("next-day return by number of sleeves long:", (nxt.groupby(nl).mean()*100).round(2).to_dict(), "std:", (nxt.groupby(nl).std()*100).round(1).to_dict())
pickle.dump(dict(SE=SE, BN=BN, W=W), open("out/s3.pkl","wb"))
