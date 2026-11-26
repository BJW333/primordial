from r4lib import *
import time
SY=load(U7); r=run(U7,G,syms=SY,start=None); print('check G structure book:',fmt(stats(r['eq'],'2021-01-01')))
DIPc=dip_series(realistic=False); DIP=dip_series(); POS=r3lib.DIP_POS[(True,2,False,('SPY','QQQ'),0.3)]
def book(prm,dip=None,tb=False):
    r=run(U7,prm,syms=SY,start=None); eq=r['eq']
    if tb: eq=add_sleeve(eq,tbill_ret(r,POS))
    if dip is not None: eq=add_sleeve(eq,dip)
    return eq,r
V={}
V['v3 file default (long only)']=book(G,DIPc); V['v3 file, AllowEquityShorts=true']=book(GUESS,DIPc)
V['best build (shorts, cash interest)']=book(GUESS,DIP,True)
Q=dict(cost={'crypto':0.0,'equity':0.0001},sync_bug=True,margin_cap=True); V['original as QC runs it']=book(Q)
pd.set_option('display.width',250)
for k,(eq,r) in V.items():
    y=yearly(eq,r=r); s=stats(eq,'2021-01-01'); m=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('ME').last().pct_change().dropna()
    print(f"\n=== {k}: {fmt(s)} | months up {(m>0).mean()*100:.0f}% | worst month {m.min()*100:.1f}% | best month {m.max()*100:.1f}%"); print(y.round(2).to_string(index=False))
spy=YD['SPY'].adj; y=yearly(spy,ann=252); print('\n=== SPY buy and hold',fmt(stats(spy[spy.index>=pd.Timestamp('2021-01-01',tz='UTC')]))); print(y.round(2).to_string(index=False))
# per-piece yearly contribution for v3 default
eq0,r0=book(G); print('\nv3 default pieces by year (%): structure book', {int(a.year):round(b,1) for a,b in (pd.concat([eq0[eq0.index<pd.Timestamp('2021-01-01',tz='UTC')].iloc[-1:],eq0[eq0.index>=pd.Timestamp('2021-01-01',tz='UTC')].resample('YE').last()]).pct_change().dropna()*100).items()},'| dip sleeve',{y:round(((1+DIPc[DIPc.index.year==y]).prod()-1)*100,1) for y in range(2021,2027)})
t=r0['trades']; t['yr']=t.t1.dt.year; t['cls']=t.sym.map(lambda s:'coins' if s.endswith('USD') else ('metals' if s in('GLD','SLV') else 'stocks'))
print('closed-trade P&L by year and class, % of start-of-test equity:'); print((t.pivot_table(index='yr',columns='cls',values='pnl',aggfunc='sum')*100).round(1).to_string())
print('trades by year: n, win %, avg R:'); print(t.groupby('yr').agg(n=('pnl','size'),win=('pnl',lambda x:round((x>0).mean()*100)),avgR=('R','mean')).round(2).to_string())
me=pd.DataFrame({k:v[0][v[0].index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('ME').last() for k,v in V.items()}); me['SPY']=spy.resample('ME').last().reindex(me.index,method='ffill'); me=me/me.iloc[0]*100; me.to_pickle(D+'monthly_curves.pkl')
pickle.dump({k:v[0] for k,v in V.items()},open(D+'V_eq.pkl','wb'))
