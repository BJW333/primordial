from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
B=pickle.load(open(D+'builds.pkl','rb')); GUESS=B['GUESS']; DIP=dip_series()
def ev(prm, tb=False, dip=None):
    out={}
    for k in NM:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if tb: eq=add_sleeve(eq,tbill_ret(r))
        if dip is not None: eq=add_sleeve(eq,dip)
        out.update(cal(eq,k)); out['eq'+k]=eq; out['r'+k]=r
    return out
b=ev(N); line('N  BASELINE',b)
o=ev(dict(N,zone_entries=False,fvg=True)); line('F1 gap entry replaces zone entry',o,b); t=o['rU']['trades']; print('     ',t.groupby('kind').agg(n=('pnl','size'),pnl=('pnl','sum'),R=('R','mean')).round(2).to_dict('index'))
o=ev(dict(N,fvg=True)); line('   gap entry added to zone entry',o,b)
print('--- GUESS robustness reads (his 7): yearly return / worst drop / Calmar / Sharpe')
def one(prm):
    r=run(U,prm,syms=SY['U'],start=None); eq=add_sleeve(add_sleeve(r['eq'],tbill_ret(r)),DIP); s=stats(eq,'2021-01-01'); return f"{s['cagr']*100:4.1f}/{s['maxdd']*100:5.1f}/{s['calmar']:4.2f}/{s['sharpe']:4.2f}",eq
print('  dial target  8%:',one(dict(GUESS,risk_dial=0.08))[0],'| 10%:',one(GUESS)[0],'| 12%:',one(dict(GUESS,risk_dial=0.12))[0],'| 15%:',one(dict(GUESS,risk_dial=0.15))[0])
print('  risk/trade 0.35%:',one(dict(GUESS,risk=0.0035))[0],'| 0.5%:',one(GUESS)[0],'| 0.75%:',one(dict(GUESS,risk=0.0075))[0],'| 1.0%:',one(dict(GUESS,risk=0.01))[0])
print('  stop 1.5 ATR:',one(dict(GUESS,sl_atr=1.5))[0],'| 2:',one(GUESS)[0],'| 3:',one(dict(GUESS,sl_atr=3.0))[0])
print('  fib .50-.618:',one(dict(GUESS,fib_start=0.5,fib_end=0.618))[0],'| .60-.70:',one(GUESS)[0],'| .618-.786:',one(dict(GUESS,fib_start=0.618,fib_end=0.786))[0])
# bootstrap
rng=np.random.default_rng(3)
for lab,prm,kw in [('N',N,0),('GUESS',GUESS,1)]:
    r=run(U,prm,syms=SY['U'],start=None); eq=r['eq']
    if kw: eq=add_sleeve(add_sleeve(eq,tbill_ret(r)),DIP)
    x=eq[eq.index>=pd.Timestamp('2021-01-01',tz='UTC')].pct_change().dropna().values; n=len(x); bl=30; dds=[]; cg=[]
    for _ in range(2000):
        idx=np.concatenate([np.arange(s,s+bl)%n for s in rng.integers(0,n,n//bl+1)])[:n]; p=np.cumprod(1+x[idx]); dds.append((p/np.maximum.accumulate(p)-1).min()); cg.append(p[-1]**(365.25/n)-1)
    dds=np.array(dds); cg=np.array(cg)
    print(f"  bootstrap {lab}: worst drop median {np.median(dds)*100:.0f}%, 1-in-4 {np.percentile(dds,25)*100:.0f}%, 1-in-20 {np.percentile(dds,5)*100:.0f}% | yearly return 5th-95th pct {np.percentile(cg,5)*100:.0f}% to {np.percentile(cg,95)*100:.0f}%")
# bigger coin book
UA=U+A; sy={**SY['U'],**{n:Sym(n,'2020-10-25') for n in A}}; feats3(sy)
for lab,prm in [('N',N),('GUESS',GUESS)]:
    r=run(UA,prm,syms=sy,start=None); eq=add_sleeve(add_sleeve(r['eq'],tbill_ret(r)),DIP) if lab=='GUESS' else r['eq']
    eqq=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')]; y=(eqq.resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist()
    print(f"  his 7 + 9 more coins, {lab}: {fmt(stats(eq,'2022-03-05'))} from 2022-03 | years 2022-26 {y}")
r=run(U,GUESS,syms=SY['U'],start=None); eq=add_sleeve(add_sleeve(r['eq'],tbill_ret(r)),DIP); pickle.dump(dict(eq=eq,expo=r['expo'],gross=r['gross']),open(D+'GUESS_U.pkl','wb'))
print('  GUESS from 2022-03 for comparison:',fmt(stats(eq,'2022-03-05')))
spy=YD['SPY'].adj; spy=spy[spy.index>=pd.Timestamp('2021-01-01',tz='UTC')]; print('  SPY hold:',fmt(stats(spy)), '| monthly correlation of GUESS with SPY: %.2f'%eq.resample('ME').last().pct_change().corr(YD['SPY'].adj.resample('ME').last().pct_change()))
