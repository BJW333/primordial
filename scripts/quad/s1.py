import sys; sys.path.insert(0,'/home/claude/quad')
from engine import *
pd.set_option("display.width", 250)
S = Signals("2020-01-01"); SL = S.all(); D = S.idx[S.first:]
def show(rows):
    df = pd.DataFrame(rows).set_index("label").round(2); print(df.to_string())
T = [ (qc_label(sl), combine(sl)) for sl in SL ]
rows = []
e_qc, i_qc = simulate(T, D, 10_000, integer=True, fee="ib");            rows.append(stats(e_qc, "QC as run: $10k, whole shares at adjusted prices, IB fees"))
e_qc1m, i1 = simulate(T, D, 1_000_000, integer=True, fee="ib");         rows.append(stats(e_qc1m, "same, $1M"))
e_fr, i_fr = simulate(T, D, 10_000, integer=False, fee=None, bps=0);    rows.append(stats(e_fr, "as intended: fractional, no cost"))
e_b, i_b = simulate(T, D, 10_000, integer=False, fee=None, bps=5);      rows.append(stats(e_b, "as intended, 5 bp a side  [BASE]"))
e_c, i_c = simulate(T, D, 10_000, integer=False, fee=None, bps=5, fill="close"); rows.append(stats(e_c, "as intended, filled at the signal close"))
show(rows)
print("changes", i_qc["changes"], "fees QC $10k", round(i_qc["fees"]), "turnover x equity/yr (BASE)", )
for n, e in [("QC10k", e_qc), ("QC1M", e_qc1m), ("BASE", e_b), ("close", e_c)]: print(n, years(e), "final", round(e.iloc[-1]/e.iloc[0],2))
pickle.dump(dict(SL=SL, D=D, e_qc=e_qc, e_b=e_b, e_c=e_c, e_fr=e_fr), open("out/s1.pkl","wb"))
# zero-share check: days where target wants a ticker but QC $10k buys 0
z = {}
for k,(lab,tg) in enumerate(T):
    for s,w in tg.items():
        p = ADJC[s].loc[D[k]]
        if not np.isnan(p) and e_qc.iloc[k]*w/p < 1: z[s] = z.get(s,0)+1
print("days a wanted position rounds to 0 shares in the $10k QC run:", z, "of", len(D))
