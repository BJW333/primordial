import time, pandas as pd, numpy as np
from engine import *
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
t=time.time(); syms={n:Sym(n,'2020-10-25') for n in U}; print('load',time.time()-t)
t=time.time(); r=run(U,syms=syms); print('run',time.time()-t)
print('FAITHFUL zero cost', fmt(stats(r['eq'],'2021-01-01')))
tr=r['trades']; print(len(tr), 'trades; open', len(r['open']))
print(tr.groupby(['sym','dir']).agg(n=('R','size'),sumR=('R','sum'),meanR=('R','mean'),win=('R',lambda x:(x>0).mean())).round(2))
print(tr.groupby('kind').agg(n=('R','size'),sumR=('R','sum'),meanR=('R','mean')).round(2))
print(tr.groupby('exit').agg(n=('R','size'),sumR=('R','sum'),meanR=('R','mean')).round(2))
print('gross lev mean/max', r['gross'].mean().round(2), r['gross'].max().round(2))
print((r['eq'].resample('YE').last().pct_change()*100).round(1))
tr['dur']=(tr.t1-tr.t0).dt.total_seconds()/86400; print(tr.dur.describe().round(1)); print(tr.sort_values('pnl').tail(8)[['sym','dir','t0','t1','kind','R','pnl','exit']]); print(tr.sort_values('pnl').head(5)[['sym','dir','t0','t1','kind','R','pnl','exit']])
