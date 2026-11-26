import time, pandas as pd, numpy as np, pickle
from engine import *
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
syms={n:Sym(n,'2020-10-25') for n in U}
RC={'crypto':0.0035,'equity':0.0001}; PC={'crypto':0.0005,'equity':0.0001}
def go(label, prm, names=U, sy=syms, a='2021-01-01'):
    r=run(names,prm,syms=sy); tr=r['trades']
    s=stats(r['eq'],a); h1=stats(r['eq'],a,'2024-01-01'); h2=stats(r['eq'],'2024-01-01')
    print(f"{label:38s} {fmt(s)} | n={len(tr):4d} meanR {tr.R.mean():5.2f} | 21-23 {h1['cagr']*100:5.1f}%/{h1['maxdd']*100:5.1f}  24-26 {h2['cagr']*100:5.1f}%/{h2['maxdd']*100:5.1f} | lev {r['gross'].mean():.2f}/{r['gross'].max():.2f}")
    return r
R={}
R['f0']=go('faithful, zero cost',{})
R['fr']=go('faithful, real cost (Coinbase spot)',{'cost':RC})
R['fp']=go('faithful, perp-like crypto cost',{'cost':PC})
R['na']=go('no orphan adds, real cost',{'cost':RC,'faithful_adds':False})
R['na0']=go('no orphan adds, zero cost',{'faithful_adds':False})
R['lo']=go('long only (faithful), real cost',{'cost':RC,'allow_short':False})
R['so']=go('short only (faithful), real cost',{'cost':RC,'allow_long':False})
R['lona']=go('long only, no adds, real cost',{'cost':RC,'allow_short':False,'faithful_adds':False})
R['zo']=go('zone entries only (no CHOCH rev)',{'cost':RC,'choch_reverse':False})
R['dyn']=go('faithful + dynamic risk, real cost',{'cost':RC,'dynamic_risk':True})
R['reg']=go('faithful + regime filter, real cost',{'cost':RC,'regime':True})
R['np']=go('faithful, single 12R TP, real cost',{'cost':RC,'partial':False})
R['eqo']=go('equities only, real cost',{'cost':RC},names=['SPY','QQQ','AAPL','GLD','SLV'])
R['cro']=go('crypto only, real cost',{'cost':RC},names=['BTCUSD','ETHUSD'])
R['cro0']=go('crypto only, zero cost',{},names=['BTCUSD','ETHUSD'])
R['crlo']=go('crypto long only, real cost',{'cost':RC,'allow_short':False},names=['BTCUSD','ETHUSD'])
# crypto long history
cs={n:Sym(n,'2016-07-01') for n in ['BTCUSD','ETHUSD']}
for lab,prm in [('crypto 2016-2020, zero cost',{}),('crypto 2016-2020, real cost',{'cost':RC}),('crypto 2016-2020 long only, real',{'cost':RC,'allow_short':False})]:
    r=run(['BTCUSD','ETHUSD'],prm,syms=cs); s=stats(r['eq'],'2016-09-01','2021-01-01'); print(f"{lab:38s} {fmt(s)}"); print('   yearly', (r['eq'].resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist())
pickle.dump({k:(v['eq'],v['trades']) for k,v in R.items()},open('/home/claude/data/R1.pkl','wb'))
