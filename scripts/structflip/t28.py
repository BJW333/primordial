from r4lib import *
C5=['GDX','GDXJ','SIL','XME','COPX','URA']
def S252(eq,a=None,b=None):
    s=stats(eq,a,b); s['sharpe']*=np.sqrt(252/365); return s
SY=load(U7)
for n in C5: SY[n]=Sym(n); SY[n].cost_side=0.0003
add_feats(SY)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
A0,MID='2024-03-01','2025-07-01'; T0=pd.Timestamp(A0,tz='UTC')
print('--- miners alone: settings and luck test stability')
for lab,prm in [('swing 8',dict(swing=8)),('swing 10 (as tested)',{}),('swing 12',dict(swing=12)),('swing 14',dict(swing=14))]:
    r=run(C5,dict(G,**prm),syms=SY,start=None); s=S252(r['eq'],A0); print(f"  {lab:22s} {s['cagr']*100:5.1f}/{s['maxdd']*100:5.1f} Sh {s['sharpe']:.2f} | H1 {S252(r['eq'],A0,MID)['cagr']*100:5.1f} H2 {S252(r['eq'],MID)['cagr']*100:5.1f}")
for n in C5: SY[n].cost_side=0.0006
r=run(C5,G,syms=SY,start=None); s=S252(r['eq'],A0); print(f"  double costs (6 bp)    {s['cagr']*100:5.1f}/{s['maxdd']*100:5.1f} Sh {s['sharpe']:.2f}")
for n in C5: SY[n].cost_side=0.0003
ra=run(C5,G,syms=SY,start=None)
for seed in (1,2,3):
    act,med,p=luck(ra,SY,C5,A0,n=4000,seed=seed); print(f"  luck test, 4000 shifts, seed {seed}: actual {act:.2f} vs shifted {med:.2f}, p {p:.3f}")
for n in C5:
    a_,m_,p_=luck(ra,SY,[n],A0,n=1000,seed=9); print(f"     {n}: actual {a_:.2f} shifted {m_:.2f} p {p_:.2f}",end='')
print()
rG=run(U7,G,syms=SY,start=None); rm=run(['GLD','SLV'],G,syms=SY,start=None)
x=pd.DataFrame({'miners':ra['eq'].pct_change(),'gold+silver legs':rm['eq'].pct_change(),'his 7':rG['eq'].pct_change()}); x=x[x.index>=T0].dropna(); w=(1+x).resample('W').prod()-1
print('  weekly correlation of the miners book with: gold+silver legs %.2f, whole his-7 book %.2f'%(w.corr().loc['miners','gold+silver legs'],w.corr().loc['miners','his 7']))
print('--- full v3 file (trend trades + dip sleeve read at the close, long only), 2024-03 on')
DIPc=dip_series(realistic=False)
def full(pool,scale,prm=G):
    for n in pool: SY[n].feat['sel']=np.full(SY[n].n4,scale if n in C5 else 1.0)
    r=run(pool,dict(prm,gate_long='sel',gate_short='sel'),syms=SY,start=None); return add_sleeve(r['eq'],DIPc),r
def yr(eq,r):
    out=[]
    for y,(a,b) in {'2024 (Mar-Dec)':('2024-03-01','2025-01-01'),'2025':('2025-01-01','2026-01-01'),'2026 (to Nov 25)':('2026-01-01',None)}.items():
        e=eq[eq.index>=pd.Timestamp(a,tz='UTC')-pd.Timedelta(days=1)]
        if b: e=e[e.index<pd.Timestamp(b,tz='UTC')]
        d=e.pct_change().dropna(); m=e.resample('ME').last().pct_change().dropna()
        out.append(f"{y}: {(e.iloc[-1]/e.iloc[0]-1)*100:+.1f}%, Sharpe {d.mean()/d.std()*np.sqrt(365):.2f}, drop {(e/e.cummax()-1).min()*100:.1f}%, worst month {m.min()*100:.1f}%")
    return ' | '.join(out)
OUT={}
for lab,pool,sc,prm in [('v3 as is',U7,1.0,G),('v3 + miners at half risk',U7+C5,0.5,G),('v3 + miners at full risk',U7+C5,1.0,G),('v3 shorts on',U7,1.0,GUESS),('v3 shorts on + miners half risk (miners long and short)',U7+C5,0.5,GUESS)]:
    eq,r=full(pool,sc,prm); s=stats(eq,A0); g=r['gross'][r['gross'].index>=T0]
    print(f"{lab:40s} {fmt(s)} | H1 Sh {stats(eq,A0,MID)['sharpe']:.2f} Cal {stats(eq,A0,MID)['calmar']:.2f} | H2 Sh {stats(eq,MID)['sharpe']:.2f} Cal {stats(eq,MID)['calmar']:.2f} | avg invested {g.mean():.2f} max {g.max():.2f}"); print('      ',yr(eq,r)); OUT[lab]=eq
    if 'half' in lab and prm is G:
        t=r['trades']; t=t[t.t0>=T0]; e0=r['eq'][r['eq'].index>=T0].iloc[0]; print('       closed P&L % of equity by group:',{'coins':round(t[t.sym.str.endswith('USD')].pnl.sum()/e0*100,1),'gold+silver':round(t[t.sym.isin(['GLD','SLV'])].pnl.sum()/e0*100,1),'stocks':round(t[t.sym.isin(['SPY','QQQ','AAPL'])].pnl.sum()/e0*100,1),'miners':round(t[t.sym.isin(C5)].pnl.sum()/e0*100,1)})
pickle.dump(OUT,open(D+'R28.pkl','wb'))
