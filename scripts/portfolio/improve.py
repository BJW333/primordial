import pandas as pd, numpy as np, yfinance as yf
E = pd.read_pickle('etf_long.pkl')
x = yf.download(['QQQ','IJS'], start='2003-01-01', end='2026-11-24', auto_adjust=True, progress=False)['Close']
P = E[['SPY','GLD','AGG']].join(x).resample('ME').last(); R = P.pct_change()
cash = (E['^IRX'].resample('ME').last()/100/12).shift(1)
borrow = cash + 0.005/12                       # T-bill + 0.5%/yr financing (futures/box-spread-like)
def mix(w, lev=1.0):                           # w: dict weights summing to 1; lev: gross exposure
    r = sum(R[k]*v for k,v in w.items())
    return lev*r - (lev-1)*borrow - 0.00002
base = {'SPY':2/3,'GLD':1/3}
C = {
 'BASE 2/3 SPY + 1/3 GLD':        mix(base),
 'C1 base levered 1.25x':          mix(base, 1.25),
 'C1b base levered 1.5x':          mix(base, 1.5),
 'C2 stack 100 SPY + 50 GLD':      R.SPY + 0.5*R.GLD - 0.5*borrow,
 'C3 80 SPY / 20 GLD':             mix({'SPY':.8,'GLD':.2}),
 'C4 2/3 QQQ + 1/3 GLD (hindsight-prone)': mix({'QQQ':2/3,'GLD':1/3}),
 'C5 1/3 SPY+1/3 IJS(small value)+1/3 GLD': mix({'SPY':1/3,'IJS':1/3,'GLD':1/3}),
 'SPY':                            R.SPY,
 'SPY levered 1.25x':              mix({'SPY':1}, 1.25),
}
D = pd.DataFrame(C).loc['2005-01-31':'2026-11-30']; rf = cash.reindex(D.index)
def st(x, rf):
    ex=x-rf; y=len(x)/12; cagr=(1+x).prod()**(1/y)-1; eq=(1+x).cumprod(); mdd=(eq/eq.cummax()-1).min()
    so=ex.mean()*12/(np.sqrt((np.minimum(ex,0)**2).mean())*np.sqrt(12))
    return dict(CAGR=cagr, Vol=x.std()*np.sqrt(12), Sharpe=ex.mean()/x.std()*np.sqrt(12), Sortino=so, MaxDD=mdd, Calmar=cagr/-mdd)
Y=(1+D).groupby(D.index.year).prod()-1
pd.set_option('display.width',230)
for lab,m in [('TRAIN 2005-2020',slice(None,'2020-12-31')),('HOLDOUT 2021-2026',slice('2021-01-01',None)),('FULL',slice(None))]:
    S=pd.DataFrame({c:st(D[c].loc[m],rf.loc[m]) for c in D}).T
    if lab=='FULL': S['WorstYr']=Y.min(); S['DownYrs']=(Y<0).sum(); S['Yrs>SPY']=(Y.gt(Y.SPY,axis=0)).sum()
    print(f'\n== {lab}'); print(S.to_string(float_format=lambda v:f'{v:.2f}'))
print((Y[['BASE 2/3 SPY + 1/3 GLD','C1 base levered 1.25x','C2 stack 100 SPY + 50 GLD','C5 1/3 SPY+1/3 IJS(small value)+1/3 GLD','SPY']]*100).round(1).to_string())
Y.to_csv('improve_yearly.csv')
