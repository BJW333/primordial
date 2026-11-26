import requests, pandas as pd, time, sys, datetime as dt
prod=sys.argv[1]; start=pd.Timestamp(sys.argv[2],tz='UTC'); end=pd.Timestamp.utcnow()
rows=[]; t=start
while t<end:
    e=min(t+pd.Timedelta(hours=300),end)
    for k in range(5):
        r=requests.get(f"https://api.exchange.coinbase.com/products/{prod}/candles",params=dict(granularity=3600,start=t.isoformat(),end=e.isoformat()),timeout=20)
        if r.status_code==200: break
        time.sleep(1+k)
    rows+=r.json(); t=e; time.sleep(0.12)
df=pd.DataFrame(rows,columns=['t','low','high','open','close','volume']).drop_duplicates('t').sort_values('t')
df['t']=pd.to_datetime(df.t,unit='s',utc=True)
df[['t','open','high','low','close','volume']].to_csv(f"/home/claude/data/{prod}.csv",index=False); print(prod,len(df),df.t.min(),df.t.max())
