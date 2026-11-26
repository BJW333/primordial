import pandas as pd, numpy as np, pickle
from engine import *
exec(open('t4.py').read().split("B={'sync_bug'")[0].split("rng=np.random")[1].join(['rng=np.random','']) if False else '')
RC={'crypto':0.0035,'equity':0.0001}
rng=np.random.default_rng(7)
def luck(r, names, sy, a='2021-01-01', n=2000, label='', show=True):
    tot_act=0; sims=np.zeros(n); rows=[]
    for k in names:
        d=sy[k].daily; ret=d.pct_change()
        e=r['expo'][k].reindex(d.index).ffill().shift(1)
        m=(d.index>=pd.Timestamp(a,tz='UTC')); x=e[m].fillna(0).values; y=ret[m].fillna(0).values
        act=(x*y).sum(); L=len(x); sh=rng.integers(20, L-20, n)
        sm=np.array([(np.roll(x,s)*y).sum() for s in sh]); tot_act+=act; sims+=sm
        rows.append((k, act, sm.mean(), (sm>=act).mean(), x.mean(), np.abs(x).mean()))
    df=pd.DataFrame(rows,columns=['sym','actual','shift_mean','p','net_expo','gross_expo']).set_index('sym').round(3)
    print(label); 
    if show: print(df.T.to_string())
    print('  TOTAL actual %.3f  shifted mean %.3f  p=%.4f   | symbols with actual>shift_mean: %d/%d'%(tot_act,sims.mean(),(sims>=tot_act).mean(),(df.actual>df.shift_mean).sum(),len(df)))
E=['DIA','EEM','EFA','HYG','IWM','LQD','SMH','TLT','UUP','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
A=['SOLUSD','XRPUSD','DOGEUSD','ADAUSD','LTCUSD','LINKUSD','AVAXUSD','BCHUSD','DOTUSD']
se={n:Sym(n) for n in E}; sa={n:Sym(n) for n in A}
B={'sync_bug':True,'margin_cap':True}
for lab,names,sy,a in [('19 other ETFs',E,se,'2021-03-10'),('9 other coins',A,sa,'2022-03-05')]:
    for ml,prm in [('QC-actual',dict(B,cost=RC)),('intended no-adds',dict(cost=RC,faithful_adds=False)),('QC-actual long-only',dict(B,cost=RC,allow_short=False)),('intended long-only',dict(cost=RC,faithful_adds=False,allow_short=False))]:
        r=run(names,prm,syms=sy,start=None); tr=r['trades']
        print(f"== {lab} / {ml}: {fmt(stats(r['eq'],a))} n={len(tr)} lev {r['gross'].mean():.2f}/{r['gross'].max():.2f}")
        print('   yearly %', (r['eq'].resample('YE').last().pct_change()*100).round(1).dropna().tolist())
        luck(r,names,sy,a=a,label='',show=(ml in('QC-actual','intended no-adds')))
