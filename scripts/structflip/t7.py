import pandas as pd, numpy as np
from engine import *
RC={'crypto':0.0035,'equity':0.0001}
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
sy={n:Sym(n,'2020-10-25') for n in U}
for lab,prm in [('S',dict(cost=RC,faithful_adds=False,no_brackets=True)),('Q',dict(cost=RC,sync_bug=True,margin_cap=True)),('I',dict(cost=RC,faithful_adds=False))]:
    r=run(U,prm,syms=sy); eq=r['eq']; dd=eq/eq.cummax()-1
    # top 3 drawdown episodes
    print('==',lab)
    d=dd.copy(); 
    for _ in range(3):
        t=d.idxmin(); pk=eq[:t].idxmax(); rec=eq[t:][eq[t:]>=eq[pk]].index; rc=rec[0] if len(rec) else eq.index[-1]
        ex=r['expo'][pk:t]; contrib={}
        for n in U:
            ret=sy[n].daily.pct_change().reindex(ex.index).fillna(0); contrib[n]=round(float((ex[n].shift(1).fillna(0)*ret).sum())*100,1)
        print(f"  DD {d.min()*100:.1f}%  peak {pk.date()} trough {t.date()} recovered {rc.date()}  gross at peak {r['gross'][pk]:.2f}  contrib% {contrib}")
        d[pk:rc]=0
    print('  gross lev: mean %.2f  95th %.2f max %.2f'%(r['gross'].mean(),r['gross'].quantile(.95),r['gross'].max()))
    print('  per-position |notional|/equity 95th pct:', r['expo'].abs().quantile(.95).round(2).to_dict())
