import requests, pandas as pd, time, sys, json, os
from concurrent.futures import ThreadPoolExecutor
S=requests.Session(); B="https://api.exchange.coinbase.com/products"
def get(url,params,tries=6):
    for k in range(tries):
        try:
            r=S.get(url,params=params,timeout=20)
            if r.status_code==200: return r.json()
            time.sleep(0.5+k)
        except Exception: time.sleep(1+k)
    return []
prods=[x for x in get(B,{}) if x['quote_currency']=='USD' and x['status']=='online']
STABLE={'USDT','PAX','DAI','USDS','USD1','CBETH','LSETH','MSOL','JITOSOL','PAXG','GUSD','PYUSD','EURC','USDC','WBTC','CBBTC'}
ids=[x['id'] for x in prods if x['base_currency'] not in STABLE]
def existed(pid):
    j=get(f"{B}/{pid}/candles",dict(granularity=86400,start='2020-10-01T00:00:00Z',end='2020-10-20T00:00:00Z'),tries=3); return pid,len(j)
with ThreadPoolExecutor(6) as ex: res=list(ex.map(existed,ids))
old=sorted(p for p,n in res if n>=10); print('listed before 2020-10:',len(old),old,flush=True)
extra=['SOL-USD','ADA-USD','DOGE-USD','AVAX-USD','DOT-USD','XRP-USD']
json.dump(dict(old=old,extra=extra),open('/home/claude/data/cb/universe.json','w'))
def fetch(pid):
    out=f"/home/claude/data/cb/{pid}.pkl"
    if os.path.exists(out): return pid,0
    t=pd.Timestamp('2020-10-01',tz='UTC'); end=pd.Timestamp.now('UTC'); rows=[]
    while t<end:
        e=min(t+pd.Timedelta(hours=300),end); rows+=get(f"{B}/{pid}/candles",dict(granularity=3600,start=t.isoformat(),end=e.isoformat())); t=e
    if not rows: return pid,0
    df=pd.DataFrame(rows,columns=['t','low','high','open','close','volume']).drop_duplicates('t').sort_values('t'); df['t']=pd.to_datetime(df.t,unit='s',utc=True)
    df=df.set_index('t')[['open','high','low','close','volume']]; df.to_pickle(out); return pid,len(df)
with ThreadPoolExecutor(8) as ex:
    for pid,n in ex.map(fetch,[p for p in old+extra if p not in ('BTC-USD','ETH-USD')]): print(pid,n,flush=True)
print('DONE')
