from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
B=pickle.load(open(D+'builds.pkl','rb')); RULE,GUESS=B['RULE'],B['GUESS']
DIP=dip_series(); DIP4=dip_series(lag=4)
def yrs(eq,a):
    eq=eq[eq.index>=pd.Timestamp(a,tz='UTC')]; y=eq.resample('YE').last(); y=pd.concat([eq.iloc[:1],y]).pct_change().dropna()
    return {int(k.year):int(round(v*100)) for k,v in y.items()}
def book(k,prm,tb=False,dip=None):
    r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
    if tb: eq=add_sleeve(eq,tbill_ret(r))
    if dip is not None: eq=add_sleeve(eq,dip)
    return eq,r
print('--- years by set (structure only, no dip sleeve, no T-bills)')
for k in ['U','E','A','P']:
    for lab,prm in [('N',N),('GUESS structure',GUESS)]:
        eq,r=book(k,prm); print(f"  {k} {lab:16s} {fmt(stats(eq,ST[k]))} | {yrs(eq,ST[k])}")
print('--- double costs (stocks 2 bp, coins 70 bp a side), his 7')
C2={'crypto':0.0070,'equity':0.0002}
for lab,prm,kw in [('N',N,{}),('RULE',RULE,dict(tb=True)),('GUESS',GUESS,dict(tb=True,dip=DIP))]:
    eq,r=book('U',dict(prm,cost=C2),**kw); print(f"  {lab:6s} {fmt(stats(eq,'2021-01-01'))} | H1 {fmt(stats(eq,'2021-01-01','2024-01-01'))} | H2 {fmt(stats(eq,'2024-01-01'))}")
print('--- dip sleeve read 20 min before the close instead of 10 (for a market-on-close order)')
for lab,s in [('15:50 read',DIP),('15:40 read',DIP4)]:
    eq,r=book('U',GUESS,tb=True,dip=s); print(f"  GUESS, {lab}: {fmt(stats(eq,'2021-01-01'))} | sleeve alone {ser_stats(s,'2021-01-01')} | H1 {ser_stats(s,'2021-01-01','2024-01-01')} | H2 {ser_stats(s,'2024-01-01')} | by year { {y:round(((1+s[s.index.year==y]).prod()-1)*100,1) for y in range(2021,2027)} }")
print('--- where GUESS earns it (his 7): closed-trade P&L by symbol and side, % of start equity (compounded sizes, so later years weigh more)')
eq,r=book('U',GUESS); t=r['trades']; print('  ',(t.groupby(['sym','dir']).pnl.sum()*100).round(0).unstack().fillna(0).astype(int).to_dict('index'))
print('   share of total closed P&L:',((t.groupby('sym').pnl.sum()/t.pnl.sum())*100).round(0).astype(int).to_dict(),'| by entry type',(t.groupby('kind').pnl.sum()*100).round(0).astype(int).to_dict(),'| exits',t.exit.value_counts().to_dict())
print('   win rate %.0f%%, avg win %.1fR, avg loss %.1fR, trades/yr %.0f'%((t.pnl>0).mean()*100,t[t.pnl>0].R.mean(),t[t.pnl<=0].R.mean(),len(t)/5.9))
print('--- luck test: same daily positions shifted in time (2000 shifts per book), Sharpe of positions x returns')
rng=np.random.default_rng(7)
for k in ['U','E','A','P']:
    for lab,prm in [('N',N),('GUESS structure',GUESS)]:
        eq,r=book(k,prm); ex=r['expo']; ex=ex[ex.index>=pd.Timestamp(ST[k],tz='UTC')]
        px=pd.DataFrame({n:SY[k][n].daily for n in NM[k]}); px.index=px.index.as_unit('ns'); ret=px.reindex(ex.index).ffill().pct_change().fillna(0)
        E_=ex.shift(1).fillna(0).values; R_=ret.values
        def sh(Em):
            p=(Em*R_).sum(axis=1); return p.mean()/p.std()*np.sqrt(365) if p.std()>0 else 0
        act=sh(E_); n=len(E_); sims=[]
        for _ in range(2000):
            Em=np.column_stack([np.roll(E_[:,j],rng.integers(60,n-60)) for j in range(E_.shape[1])]); sims.append(sh(Em))
        sims=np.array(sims); print(f"  {k} {lab:16s} actual {act:5.2f} | shifted median {np.median(sims):5.2f} | p {((sims>=act).sum()+1)/2001:.4f}")
