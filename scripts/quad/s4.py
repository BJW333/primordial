import sys, warnings; sys.path.insert(0,'/home/claude/quad'); warnings.filterwarnings("ignore")
from engine import *
pd.set_option("display.width", 250)
def show(rows): print(pd.DataFrame(rows).set_index("label").round(2).to_string())
def run(start, end, bps=5, fill="open", P=None, only=None, w=None):
    S = Signals(start, end, P=P); SL = S.all(); D = S.idx[S.first:]
    T = [(qc_label(sl) if not only else tuple((n, tuple(sorted(sl[n].items()))) for n in only), combine(sl, w=w, only=only)) for sl in SL]
    e, info = simulate(T, D, integer=False, fee=None, bps=bps, fill=fill); return e, info, SL, D
rows = []
# --- earlier window
e0, i0, SL0, D0 = run("2013-01-01", "2019-12-31"); rows.append(stats(e0, "ENSEMBLE 2013-2019 (next open, 5bp)"))
ec0, _, _, _ = run("2013-01-01", "2019-12-31", fill="close"); rows.append(stats(ec0, "ENSEMBLE 2013-2019, close fill"))
for n in ["T10","T11","S2","S3"]:
    en, _, _, _ = run("2013-01-01", "2019-12-31", only=[n], w={n:1.0}); rows.append(stats(en, n+" alone 2013-2019"))
for lab, tg in [("hold TQQQ 2013-2019", {"TQQQ":1.0}), ("hold SPY 2013-2019", {"SPY":1.0})]:
    en, _ = simulate([tg]*len(D0), D0, integer=False, fee=None, bps=5); rows.append(stats(en, lab))
sma = ADJC["TQQQ"].rolling(200).mean().loc[D0]; ab = ADJC["TQQQ"].loc[D0] > sma
en, _ = simulate([{"TQQQ":1.0} if a else {"BIL":1.0} for a in ab], D0, integer=False, fee=None, bps=5); rows.append(stats(en, "TQQQ above 200-day else T-bills 2013-2019"))
show(rows); print("years 2013-19 ensemble:", years(e0)); print("years close fill:", years(ec0))
r = e0.pct_change(); print("worst days 2013-19:", {str(d.date()): round(v*100,1) for d, v in r.nsmallest(6).items()})
pickle.dump(dict(e0=e0, SL0=SL0, D0=D0), open("out/s4.pkl","wb"))
# --- costs
rows = []
for b in [0, 5, 10, 20, 30]:
    e, info, _, D = run("2020-01-01", "2026-12-31", bps=b); s = stats(e, f"2020-26, {b} bp a side"); s["turnover_x_per_yr"] = info["traded"]/e.mean()/6.9 if False else np.nan; rows.append(s)
show(rows)
# turnover: traded value / equity per year
S = Signals("2020-01-01"); SL = S.all(); D = S.idx[S.first:]
W = pd.DataFrame([combine(sl) for sl in SL], index=D).fillna(0.0)
print("one-way turnover per year (sum |dW|/2):", round((W.diff().abs().sum(axis=1)/2).sum()/6.9, 1), "x equity;  label changes per year:", round(674/6.9))
# --- fragility: thresholds and averages shifted together across all sleeves
rows = []
for lab, P in [("overbought lines -3", dict(ob=-3)), ("overbought lines -1", dict(ob=-1)), ("overbought lines +1", dict(ob=1)), ("overbought lines +3", dict(ob=3)),
               ("oversold lines -3", dict(os=-3)), ("oversold lines +3", dict(os=3)), ("long averages 150 (S3 152)", dict(sma_long=150, sma3=152)), ("long averages 250 (S3 252)", dict(sma_long=250, sma3=252))]:
    e, _, _, _ = run("2020-01-01", "2026-12-31", P=P); rows.append(stats(e, lab))
show(rows)
