import sys; sys.path.insert(0,'/home/claude/quad')
from engine import *
pd.set_option("display.width", 250)
z = pickle.load(open("out/s1.pkl","rb")); SL, D, e = z["SL"], z["D"], z["e_b"]
r = e.pct_change()
def held(k):  # weights decided at close k-1 are held during day k+... ; position during day k = target decided at k-1 (filled at open k)
    return {s: round(w,2) for s,w in combine(SL[k]).items()}
print("== 12 worst days (BASE): return, what was decided the night before, and the fund moves open->close / close->close")
for d in r.nsmallest(12).index:
    k = D.get_loc(d); tg = combine(SL[k-1]); prev = combine(SL[k-2])
    mv = {s: f"{(ADJC[s].loc[d]/ADJO[s].loc[d]-1)*100:+.0f}oc/{(ADJC[s].loc[d]/ADJC[s].loc[D[k-1]]-1)*100:+.0f}cc" for s in set(tg)|set(prev)}
    print(d.date(), f"{r[d]*100:+.1f}%", "new:", {s: round(w,2) for s,w in tg.items()}, "old:", {s: round(w,2) for s,w in prev.items()}, mv)
print("\n== drawdown episodes deeper than 25%")
dd = e/e.cummax()-1; peak = None; eps = []
i = 0; idx = e.index
cm = e.cummax()
start = None
for k in range(len(e)):
    if dd.iloc[k] < 0 and start is None: start = k-1
    if dd.iloc[k] == 0 and start is not None:
        seg = dd.iloc[start:k+1]
        if seg.min() < -0.25: eps.append((idx[start].date(), seg.idxmin().date(), idx[k].date(), round(seg.min()*100,1)))
        start = None
if start is not None:
    seg = dd.iloc[start:]; eps.append((idx[start].date(), seg.idxmin().date(), "open", round(seg.min()*100,1)))
for x in eps: print(x)
print("\n== time in each fund (share of total target weight) and P&L contribution by fund (BASE, close-to-close attribution)")
W = pd.DataFrame([combine(sl) for sl in SL], index=D).fillna(0.0)
print((W.mean()*100).sort_values(ascending=False).round(1).to_dict(), "cash", round((1-W.sum(1)).mean()*100,1))
# per-fund attribution: weight decided at k-1, earns open(k)->open(k+1) approx; use log attribution
oo = ADJO.loc[D].shift(-1)/ADJO.loc[D]-1          # open k -> open k+1
contrib = (W.shift(1)*oo.reindex(columns=W.columns)).fillna(0)
print("sum of daily weighted returns by fund (%):", (contrib.sum()*100).sort_values(ascending=False).round(0).to_dict())
print("by year, vol funds (UVXY+UVIX):", (contrib[["UVXY","UVIX"]].sum(1).groupby(D.year).sum()*100).round(0).to_dict())
print("by year, short-vol (SVXY+SVIX):", (contrib[["SVXY","SVIX"]].sum(1).groupby(D.year).sum()*100).round(0).to_dict())
long3 = ["TQQQ","TECL","SOXL","SPXL","LABU","QLD","QQQ"]; inv = ["SQQQ","SOXS","TECS","PSQ","SH"]
print("by year, long equity:", (contrib[[c for c in long3 if c in contrib]].sum(1).groupby(D.year).sum()*100).round(0).to_dict())
print("by year, inverse:", (contrib[[c for c in inv if c in contrib]].sum(1).groupby(D.year).sum()*100).round(0).to_dict())
