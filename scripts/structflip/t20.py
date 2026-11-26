from r3lib import *
import r3lib
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
B=pickle.load(open(D+'builds.pkl','rb')); GUESS=B['GUESS']; RULE=B['RULE']; DIP=dip_series(); POS=r3lib.DIP_POS[(True,2,False)]
print('dip sleeve in use on %.0f%% of trading days, avg weight when on %.2f'%((POS>0).mean()*100,POS[POS>0].mean()))
def full(k,prm,dip=True,tb=True):
    r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
    if tb: eq=add_sleeve(eq,tbill_ret(r,POS if dip else None))
    if dip: eq=add_sleeve(eq,DIP)
    return eq,r
def yrs(eq):
    e=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')]; return (e.resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist()
b={}; 
for k in NM: b.update(cal(run(NM[k],N,syms=SY[k],start=None)['eq'],k))
for lab,prm,kw in [('GUESS (T-bill interest net of sleeve cash)',GUESS,{}),('GUESS long only',dict(GUESS,allow_short=False),{}),('RULE',RULE,dict(dip=False))]:
    o={}; 
    for k in NM:
        eq,r=full(k,prm,**kw); o.update(cal(eq,k)); 
        if k=='U': eU=eq
    line(lab,o,b); m=eU[eU.index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('ME').last().pct_change().dropna()
    print('      years 2021-26',yrs(eU),'| worst month %.1f%% | months up %.0f%%'%(m.min()*100,(m>0).mean()*100))
C2={'crypto':0.0070,'equity':0.0002}; eq,r=full('U',dict(GUESS,cost=C2)); print('GUESS double costs:',fmt(stats(eq,'2021-01-01')))
eq,r=full('U',GUESS); rng=np.random.default_rng(3); x=eq[eq.index>=pd.Timestamp('2021-01-01',tz='UTC')].pct_change().dropna().values; n=len(x); bl=30; dds=[]
for _ in range(2000):
    idx=np.concatenate([np.arange(s,s+bl)%n for s in rng.integers(0,n,n//bl+1)])[:n]; p=np.cumprod(1+x[idx]); dds.append((p/np.maximum.accumulate(p)-1).min())
print('bootstrap GUESS worst drop: median %.0f%%, 1-in-4 %.0f%%, 1-in-20 %.0f%%'%tuple(np.percentile(dds,[50,25,5])*100))
dd=eq/eq.cummax()-1; e=eq[eq.index>=pd.Timestamp('2021-01-01',tz='UTC')]; d2=e/e.cummax()-1; t=d2.idxmin(); print('GUESS worst drop low',t.date(),'peak',e[:t].idxmax().date(), '| 2026 window low %.1f%%'%(d2[d2.index>=pd.Timestamp('2026-01-01',tz='UTC')].min()*100))
print('time under water: longest stretch below a prior high: %d days'%max((g.index[-1]-g.index[0]).days for _,g in d2[d2<0].groupby((d2>=0).cumsum()) if len(g)))
