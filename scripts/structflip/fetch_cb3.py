import requests, pandas as pd, time, json, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
S=requests.Session(); B="https://api.exchange.coinbase.com/products"; D='/home/claude/data/cb/'
def get(url,params,tries=6):
    for k in range(tries):
        try:
            r=S.get(url,params=params,timeout=20)
            if r.status_code==200: return r.json()
            if r.status_code==404: return []
            time.sleep(0.5+k)
        except Exception: time.sleep(1+k)
    return []
prods=[x for x in get(B,{}) if x['quote_currency']=='USD' and x['status']=='online']
SKIP={'USDT','PAX','DAI','USDS','USD1','CBETH','LSETH','MSOL','JITOSOL','PAXG','GUSD','PYUSD','EURC','USDC','WBTC','CBBTC','BTC','ETH','WAXL'}
ids=[x['id'] for x in prods if x['base_currency'] not in SKIP]
def daily(pid):
    rows=[]; t=pd.Timestamp('2020-09-01',tz='UTC'); end=pd.Timestamp.now('UTC')
    while t<end:
        e=min(t+pd.Timedelta(days=300),end); rows+=get(f"{B}/{pid}/candles",dict(granularity=86400,start=t.isoformat(),end=e.isoformat()),tries=4); t=e
    if not rows: return pid,None
    df=pd.DataFrame(rows,columns=['t','low','high','open','close','volume']).drop_duplicates('t').sort_values('t'); df['t']=pd.to_datetime(df.t,unit='s',utc=True); df=df.set_index('t')
    return pid,(df.volume*df.close)
with ThreadPoolExecutor(8) as ex: res=list(ex.map(daily,ids))
dv=pd.DataFrame({p:s for p,s in res if s is not None}).sort_index(); dv.to_pickle(D+'all_dollar_vol.pkl'); print('coins with daily data',dv.shape,flush=True)
m=dv.rolling(30,min_periods=30).mean(); rk=m.rank(axis=1,ascending=False); rk=rk[rk.index>=pd.Timestamp('2020-10-25',tz='UTC')]
need=sorted(c for c in rk.columns if (rk[c]<=10).any()); print('ever top 10:',len(need),need,flush=True); print('ever top 6:',sorted(c for c in rk.columns if (rk[c]<=6).any()),flush=True)
def fetch(pid):
    out=D+f"{pid}.pkl"
    if os.path.exists(out): return pid,-1
    first=dv[pid].dropna().index[0]; t=max(pd.Timestamp('2020-10-01',tz='UTC'),first-pd.Timedelta(days=1)); end=pd.Timestamp.now('UTC'); rows=[]
    while t<end:
        e=min(t+pd.Timedelta(hours=300),end); rows+=get(f"{B}/{pid}/candles",dict(granularity=3600,start=t.isoformat(),end=e.isoformat())); t=e
    if not rows: return pid,0
    df=pd.DataFrame(rows,columns=['t','low','high','open','close','volume']).drop_duplicates('t').sort_values('t'); df['t']=pd.to_datetime(df.t,unit='s',utc=True)
    df.set_index('t')[['open','high','low','close','volume']].to_pickle(out); return pid,len(df)
with ThreadPoolExecutor(8) as ex:
    for pid,n in ex.map(fetch,need): print(pid,n,end=' | ',flush=True)
json.dump(need,open(D+'top10_ever.json','w')); print('\nDONE')
