from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
for k in SY:
    for n,S in SY[k].items(): S.feat['short_stress']=np.ones(S.n4) if S.crypto else (S.feat['regime']==0.5).astype(float)
B=pickle.load(open(D+'builds.pkl','rb')); GUESS=B['GUESS']
DIP=dip_series(); DIPU=dip_series(until_up=True)
def ev(prm, tb=False, dip=None):
    out={}
    for k in NM:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if tb: eq=add_sleeve(eq,tbill_ret(r))
        if dip is not None: eq=add_sleeve(eq,dip)
        out.update(cal(eq,k)); out['eq'+k]=eq
    return out
b=ev(N); line('N  BASELINE',b); g=ev(GUESS,tb=True,dip=DIP); line('GUESS build',g)
for lab,m,sc in [('D1 yearly 30% lock',dict(year_lock=0.30),'all'),('D2 coin gate BTC > 50-day',dict(gate_long='coin_up'),'coin'),('D8 shorts only in stress',dict(gate_short='short_stress'),'stock')]:
    o=ev(dict(N,**m)); line(lab+' on N',o,b,sc)
    o=ev(dict(GUESS,**m),tb=True,dip=DIP); line(lab+' on GUESS',o,g,sc)
o=ev(N,dip=DIPU); o0=ev(N,dip=DIP); line('D9 dip until first up close, on N',o,o0); line('   (one-day dip sleeve on N)',o0)
o=ev(GUESS,tb=True,dip=DIPU); line('D9 on GUESS',o,g)
print('dip until-up alone:',ser_stats(DIPU,'2021-01-01'),'| H1',ser_stats(DIPU,'2021-01-01','2024-01-01'),'| H2',ser_stats(DIPU,'2024-01-01'),'| days in',int((DIPU!=0).sum()))
# luck test, stock/commodity legs of his 7 only
rng=np.random.default_rng(11)
for lab,prm in [('N',N),('GUESS structure',GUESS)]:
    names=['SPY','QQQ','AAPL','GLD','SLV']; r=run(U,prm,syms=SY['U'],start=None); ex=r['expo'][names]; ex=ex[ex.index>=pd.Timestamp('2021-01-01',tz='UTC')]
    px=pd.DataFrame({n:SY['U'][n].daily for n in names}); px.index=px.index.as_unit('ns'); ret=px.reindex(ex.index).ffill().pct_change().fillna(0)
    E_=ex.shift(1).fillna(0).values; R_=ret.values; sh=lambda Em:(lambda p:p.mean()/p.std()*np.sqrt(365))((Em*R_).sum(axis=1)); act=sh(E_); n=len(E_)
    sims=np.array([sh(np.column_stack([np.roll(E_[:,j],rng.integers(60,n-60)) for j in range(5)])) for _ in range(2000)])
    print(f"luck test, his 5 stock/commodity legs, {lab}: actual {act:.2f} | shifted median {np.median(sims):.2f} | p {((sims>=act).sum()+1)/2001:.4f}")
    for j,nm in enumerate(names):
        s1=lambda e:(lambda p:p.mean()/p.std()*np.sqrt(365) if p.std()>0 else 0)(e*R_[:,j]); a=s1(E_[:,j]); ss=np.array([s1(np.roll(E_[:,j],rng.integers(60,n-60))) for _ in range(1000)])
        print(f"     {nm}: actual {a:.2f} shifted {np.median(ss):.2f} p {((ss>=a).sum()+1)/1001:.3f}",end='')
    print()
