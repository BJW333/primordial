import pandas as pd, numpy as np, pickle
from engine import *
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
syms={n:Sym(n,'2020-10-25') for n in U}
RC={'crypto':0.0035,'equity':0.0001}
def go(label, prm, names=U, sy=syms, a='2021-01-01',show=False):
    r=run(names,prm,syms=sy); tr=r['trades']
    s=stats(r['eq'],a); h1=stats(r['eq'],a,'2024-01-01'); h2=stats(r['eq'],'2024-01-01')
    print(f"{label:40s} {fmt(s)} | n={len(tr):4d} | 21-23 {h1['cagr']*100:5.1f}%/{h1['maxdd']*100:5.1f}  24-26 {h2['cagr']*100:5.1f}%/{h2['maxdd']*100:5.1f} | lev {r['gross'].mean():.2f}/{r['gross'].max():.2f}")
    if show:
        print('   yearly %', (r['eq'].resample('YE').last().pct_change()*100).round(1).dropna().tolist())
        print(tr.groupby(['sym','dir']).agg(n=('R','size'),pnl=('pnl','sum')).round(3).unstack())
        print(tr.groupby('exit').agg(n=('R','size'),pnl=('pnl','sum')).round(3))
    return r
B={'sync_bug':True,'margin_cap':True}
R={}
R['q0']=go('QC-actual (sync bug), zero crypto fee',dict(B,cost={'crypto':0,'equity':0.0001}),show=True)
R['qr']=go('QC-actual, real cost',dict(B,cost=RC))
R['qlo']=go('QC-actual long only, real cost',dict(B,cost=RC,allow_short=False))
R['qso']=go('QC-actual short only, real cost',dict(B,cost=RC,allow_long=False))
R['qeq']=go('QC-actual equities only',dict(B,cost=RC),names=['SPY','QQQ','AAPL','GLD','SLV'])
R['qcr']=go('QC-actual crypto only, zero fee',dict(B),names=['BTCUSD','ETHUSD'])
R['qcrr']=go('QC-actual crypto only, real cost',dict(B,cost=RC),names=['BTCUSD','ETHUSD'])
R['imc']=go('intended brackets + margin cap, real',dict(margin_cap=True,cost=RC))
pickle.dump({k:(v['eq'],v['trades'],v['gross']) for k,v in R.items()},open('/home/claude/data/R2.pkl','wb'))
# buy & hold benchmarks, same window
px=pd.DataFrame({n:syms[n].daily for n in U}).ffill()
px=px[px.index>='2021-01-01']
for n in ['SPY','QQQ','GLD','BTCUSD','ETHUSD']: print(n,'B&H',fmt(stats(px[n].dropna())))
ret=px.pct_change()
ew=(1+ret[['SPY','QQQ','GLD','BTCUSD','ETHUSD']].mean(axis=1).fillna(0)).cumprod(); print('EW 5 B&H',fmt(stats(ew)))
# beta regression of QC-actual vs B&H
y=R['q0']['eq'].pct_change(); X=ret[['SPY','GLD','BTCUSD']].reindex(y.index); d=pd.concat([y.rename('y'),X],axis=1).dropna()
# weekly to reduce async
w=(1+d).resample('W').prod()-1
A=np.c_[np.ones(len(w)),w[['SPY','GLD','BTCUSD']].values]; b,res,_,_=np.linalg.lstsq(A,w.y.values,rcond=None)
e=w.y.values-A@b; se=np.sqrt(np.diag(np.linalg.inv(A.T@A))*e.var(ddof=4)); print('weekly reg alpha/yr %.1f%% t=%.2f; betas SPY %.2f GLD %.2f BTC %.2f; R2 %.2f'%(b[0]*52*100,b[0]/se[0],b[1],b[2],b[3],1-e.var()/w.y.var()))
