import json,sys,collections
import pandas as pd, numpy as np
j=json.load(open(sys.argv[1]))
eqs=j['charts']['Strategy Equity']['series']['Equity']['values']
print('equity points',len(eqs),eqs[0],eqs[-1])
rows=[(v[0],v[-1]) if isinstance(v,list) else (v['x'],v.get('y',v.get('close'))) for v in eqs]
eq=pd.Series([r[1] for r in rows],index=pd.to_datetime([r[0] for r in rows],unit='s',utc=True)); eq=eq[~eq.index.duplicated(keep='last')].resample('1D').last().dropna()
def st(e):
    r=e.pct_change().dropna(); yrs=(e.index[-1]-e.index[0]).days/365.25
    return f"CAGR {((e.iloc[-1]/e.iloc[0])**(1/yrs)-1)*100:5.1f}%  Sharpe {r.mean()/r.std()*np.sqrt(len(r)/yrs):4.2f}  worst drop {(e/e.cummax()-1).min()*100:5.1f}%"
print('full 2015-2026:',st(eq)); 
for a,b in [('2015-01-01','2021-01-01'),('2021-01-01',None),('2015-01-01','2018-01-01'),('2018-01-01','2021-01-01'),('2021-01-01','2024-01-01'),('2024-01-01',None)]:
    e=eq[eq.index>=pd.Timestamp(a,tz='UTC')-pd.Timedelta(days=1)]; 
    if b: e=e[e.index<pd.Timestamp(b,tz='UTC')]
    print(f"  {a[:4]} to {(b or '2026-11')[:7]}: {st(e)}")
print('year: return, Sharpe, worst drop in year, worst month, months up')
for y in range(2015,2027):
    e=pd.concat([eq[eq.index.year<y].iloc[-1:],eq[eq.index.year==y]]); r=e.pct_change().dropna(); m=eq[eq.index.year<=y].resample('ME').last().pct_change(); m=m[m.index.year==y].dropna()
    print(f"  {y}: {(e.iloc[-1]/e.iloc[0]-1)*100:+6.1f}%  Sh {r.mean()/r.std()*np.sqrt(len(r)) if r.std()>0 else 0:5.2f}  dd {(e/e.cummax()-1).min()*100:6.1f}%  worst month {m.min()*100:+5.1f}%  up {int((m>0).sum())}/{len(m)}")
dd=eq/eq.cummax()-1; t=dd.idxmin(); print('worst drop low',t.date(),'peak',eq[:t].idxmax().date())
eq.to_pickle('/home/claude/qc/eq.pkl')
# orders
O=list(j['orders'].values()); print('\norders',len(O),'status counts',collections.Counter(o['status'] for o in O),'type counts',collections.Counter(o['type'] for o in O))
by=collections.defaultdict(lambda: collections.Counter())
for o in O: by[o['symbol']['value']][(o['type'],o['status'],'buy' if o['quantity']>0 else 'sell')]+=1
for s,c in by.items(): print(' ',s,dict(c))
bad=[o for o in O if o['status'] not in (3,5)]; print('non filled/canceled:',len(bad)); 
for o in bad[:6]: print('   ',o['symbol']['value'],o['type'],o['status'],o['time'],o['quantity'],o.get('tag','')[:120])
print('order keys',sorted(O[0].keys()))
# closed trades
T=pd.DataFrame([dict(sym=t['symbols'][0]['value'],t0=t['entryTime'],t1=t['exitTime'],pnl=t['profitLoss'],fees=t['totalFees'],qty=t['quantity'],dir=t['direction'],px0=t['entryPrice'],px1=t['exitPrice']) for t in j['totalPerformance']['closedTrades']])
T['t1']=pd.to_datetime(T.t1,format='ISO8601'); T['t0']=pd.to_datetime(T.t0,format='ISO8601'); T['yr']=T.t1.dt.year
print('\nclosed trades',len(T),'directions',T.dir.value_counts().to_dict())
print((T.pivot_table(index='yr',columns='sym',values='pnl',aggfunc='sum').fillna(0)/1000).round(0).astype(int).to_string())
print('total by symbol $k:',(T.groupby('sym').pnl.sum()/1000).round(0).to_dict()); print('trades by symbol:',T.groupby('sym').size().to_dict(),'win %',(T.groupby('sym').pnl.apply(lambda x:(x>0).mean())*100).round(0).to_dict())
print('largest winners:'); print(T.nlargest(6,'pnl')[['sym','t0','t1','pnl','px0','px1','qty']].to_string(index=False))
print('largest losers:'); print(T.nsmallest(6,'pnl')[['sym','t0','t1','pnl','px0','px1','qty']].to_string(index=False))
T.to_pickle('/home/claude/qc/trades.pkl')
ex=j['charts']['Exposure']['series']
for k,v in ex.items():
    vals=[(x[1] if isinstance(x,list) else x.get('y')) for x in v['values']]; print('exposure',k,'avg %.2f max %.2f'%(np.mean(vals),np.max(vals)))
print('analysis:',json.dumps(j.get('analysis'))[:1500])
