import pandas as pd, json, numpy as np, glob, os
D='/home/claude/data/'
def yh(t):
    j=json.load(open(D+f'y_{t}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]
    d=pd.DataFrame({k:q[k] for k in ['open','high','low','close']},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York')).dropna()
    d=d.between_time('09:30','15:59'); d.index=d.index.tz_convert('UTC'); return d
for t in ['DIA','EEM','EFA','HYG','IWM','LQD','SMH','TLT','UUP','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']:
    a=pd.read_pickle(D+f'{t}_1h.pkl'); a.index=a.index.as_unit('ns'); a=a[a.index<pd.Timestamp('2026-05-30',tz='UTC')]; y=yh(t); y.index=y.index.as_unit('ns')
    ov=a.index.intersection(y.index); rt=(a.close[ov]/y.close[ov]).iloc[-50:].median()
    h=pd.concat([a,y[y.index>a.index[-1]]*rt]); h.to_pickle(D+f'{t}_1h.pkl'); print(t,len(h),str(h.index[-1])[:10],'ratio',round(rt,4),end=' | ')
print()
u=json.load(open(D+'cb/universe.json')); vol={}
for p in u['old']+u['extra']:
    if p in('BTC-USD','ETH-USD'): continue
    f=D+f'cb/{p}.pkl'
    if not os.path.exists(f): print('missing',p); continue
    d=pd.read_pickle(f); d.index=d.index.as_unit('ns'); n=p.replace('-USD','USD'); d[['open','high','low','close']].to_pickle(D+n+'_1h.pkl')
    vol[n]=(d.volume*d.close).resample('1D').sum(); print(n,len(d),str(d.index[0])[:10],str(d.index[-1])[:10],end=' | ')
pd.DataFrame(vol).to_pickle(D+'cb_dollar_vol.pkl'); print()
s=pd.read_parquet('/mnt/user-data/uploads/.primordial_intraday/_claude_stocks59_1h.parquet'); names=[]
for sym,g in s.groupby('sym'):
    g=g[['open','high','low','close']].sort_index(); g.index=g.index.as_unit('ns')
    day=g.index.normalize(); first=np.r_[True,day[1:]!=day[:-1]]; ratio=(g.open/g.close.shift(1)).where(first)
    fac=pd.Series(1.0,index=g.index)
    for t,x in ratio.dropna().items():
        for k in (0.5,1/3,0.25,2/3,2.0,3.0,4.0,1.5):
            if abs(x/k-1)<0.012:
                fac[fac.index<t]*=k; print('split',sym,str(t)[:10],round(x,3)); break
    g=g.mul(fac,axis=0); r=g.close.pct_change().abs()
    if len(g)<15000: print('short',sym,len(g),str(g.index[0])[:10]); 
    if r.max()>0.45: print('jump',sym,round(r.max(),2),str(r.idxmax())[:10])
    g.to_pickle(D+sym+'_1h.pkl'); names.append(sym)
json.dump(names,open(D+'stocks59.json','w')); print(len(names),'stocks')
