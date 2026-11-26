import pandas as pd, json, numpy as np
D='/home/claude/data/'
def yh(t):
    j=json.load(open(D+f'y_{t}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]
    d=pd.DataFrame({k:q[k] for k in ['open','high','low','close']},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York')).dropna()
    return d.between_time('09:30','15:59')
def from5m(t):
    d=pd.read_parquet(f'/mnt/user-data/uploads/.primordial_cache/alpaca_{t}_5m_2021-01-01_2026-06-01.parquet')
    d.index=d.index.tz_localize('UTC').tz_convert('America/New_York'); d=d.between_time('09:30','15:55')
    h=d.resample('60min',offset='30min').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
    return h
for t in ['SPY','QQQ','GLD','AAPL','SLV']:
    y=yh(t)
    if t in ['SPY','QQQ','GLD']:
        a=from5m(t); ov=a.index.intersection(y.index)
        print(t,'overlap close ratio',(a.close[ov]/y.close[ov]).describe()[['mean','min','max']].round(4).tolist())
        h=pd.concat([a,y[y.index>a.index[-1]]])
    else: h=y
    h.index=h.index.tz_convert('UTC'); h.to_pickle(D+f'{t}_1h.pkl'); print(t,len(h),h.index[0],h.index[-1])
