from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
B=pickle.load(open(D+'builds.pkl','rb')); GUESS=B['GUESS']; DIP=dip_series(); DIPF=dip_series(realistic=False)
def show(lab,prm,tb,dip):
    r=run(U,prm,syms=SY['U'],start=None); eq=r['eq']
    if tb: eq=add_sleeve(eq,tbill_ret(r))
    if dip is not None: eq=add_sleeve(eq,dip)
    e=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')]; y=(e.resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist(); m=e.resample('ME').last().pct_change().dropna()
    print(f"{lab:52s} {fmt(stats(eq,'2021-01-01'))} | H1 {stats(eq,'2021-01-01','2024-01-01')['cagr']*100:4.1f}/{stats(eq,'2021-01-01','2024-01-01')['maxdd']*100:5.1f} H2 {stats(eq,'2024-01-01')['cagr']*100:4.1f}/{stats(eq,'2024-01-01')['maxdd']*100:5.1f} | years {y} | worst month {m.min()*100:.1f}% | gross max {(r['gross'].max()+(0.6 if dip is not None else 0)):.2f}")
LO=dict(GUESS,allow_short=False)
show('GUESS (shorts on, T-bills, dip 15:50)',GUESS,True,DIP)
show('GUESS long only (T-bills, dip 15:50)',LO,True,DIP)
show('QC v3 default: long only, no T-bills, dip close read',LO,False,DIPF)
show('QC v3 AllowEquityShorts=true, same',GUESS,False,DIPF)
show('QC v3 long only, dip sleeve off',LO,False,None)
show('QC v3 long only, dip off, dial off',dict(LO,risk_dial=None),False,None)
show('v2 default (stop only, long only)',dict(N,allow_short=False),False,None)
show('N (v2 with stock shorts)',N,False,None)
Q=dict(cost={'crypto':0.0,'equity':0.0001},sync_bug=True,margin_cap=True); show('original as QC runs it (zero coin fee)',Q,False,None)
show('original as QC runs it (real coin fee)',dict(Q,cost=RC),False,None)
