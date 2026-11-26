import pandas as pd, numpy as np, pickle
from engine import *
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
syms={n:Sym(n,'2020-10-25') for n in U}
RC={'crypto':0.0035,'equity':0.0001}
rng=np.random.default_rng(7)
def luck(r, names, sy, a='2021-01-01', n=2000, label=''):
    """Circular-shift test: same exposures moved in time vs actual. Per symbol on its own trading days."""
    tot_act=0; sims=np.zeros(n); rows=[]
    for k in names:
        d=sy[k].daily; ret=d.pct_change()
        e=r['expo'][k].reindex(d.index).ffill().shift(1)
        m=(d.index>=pd.Timestamp(a,tz='UTC')); x=e[m].fillna(0).values; y=ret[m].fillna(0).values
        act=(x*y).sum(); L=len(x)
        sh=rng.integers(20, L-20, n)
        sm=np.array([(np.roll(x,s)*y).sum() for s in sh])
        tot_act+=act; sims+=sm
        rows.append((k, act, sm.mean(), (sm>=act).mean(), x.mean(), np.abs(x).mean(), y.mean()*np.abs(x).mean()*L))
    df=pd.DataFrame(rows,columns=['sym','actual','shift_mean','p','net_expo','gross_expo','drift_if_always_long']).set_index('sym').round(3)
    print(label); print(df); print('  TOTAL actual %.3f  shifted mean %.3f  p=%.4f'%(tot_act,sims.mean(),(sims>=tot_act).mean()))
B={'sync_bug':True,'margin_cap':True}
rq=run(U,dict(B,cost=RC),syms=syms); luck(rq,U,syms,label='QC-actual mode, luck test (sum of exposure x next-day return)')
ri=run(U,dict(cost=RC,faithful_adds=False),syms=syms); luck(ri,U,syms,label='Intended brackets, no adds')
rl=run(U,dict(B,cost=RC,allow_short=False),syms=syms); luck(rl,U,syms,label='QC-actual long only')
