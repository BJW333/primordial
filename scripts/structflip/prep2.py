import pandas as pd, glob, os, re
D='/home/claude/data/'; U='/mnt/user-data/uploads/.primordial_cache/'
for f in sorted(glob.glob(U+'alpaca_*_5m_*.parquet')):
    t=re.search(r'alpaca_(\w+)_5m',f).group(1)
    if os.path.exists(D+f'{t}_1h.pkl'): continue
    d=pd.read_parquet(f); d.index=d.index.tz_localize('UTC').tz_convert('America/New_York'); d=d.between_time('09:30','15:55')
    h=d.resample('60min',offset='30min').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
    h.index=h.index.tz_convert('UTC'); h.to_pickle(D+f'{t}_1h.pkl'); print(t,len(h),h.index[0].date(),h.index[-1].date())
for f in sorted(glob.glob(U+'coinbase_*_1h_*.parquet')):
    t=re.search(r'coinbase_([\w-]+)_1h',f).group(1).replace('-USD','USD')
    d=pd.read_parquet(f); 
    if d.index.tz is None: d.index=d.index.tz_localize('UTC')
    d=d[['open','high','low','close']].dropna(); d.to_pickle(D+f'{t}_1h.pkl'); print(t,len(d),d.index[0],d.index[-1])
for p in ['BTC-USD','ETH-USD']:
    if os.path.exists(D+p+'.csv'):
        d=pd.read_csv(D+p+'.csv',parse_dates=['t']).set_index('t')[['open','high','low','close']]; d.to_pickle(D+p.replace('-','')+'_1h.pkl'); print(p,len(d),d.index[0],d.index[-1])
