import pandas as pd, numpy as np
E = pd.read_pickle('etf_long.pkl')
P = E[['SPY','GLD','RSP']].resample('ME').last(); R = P.pct_change()
cash = (E['^IRX'].resample('ME').last()/100/12).shift(1); borrow = cash + 0.005/12
M = pd.read_pickle('v2_monthly.pkl'); C = pd.read_pickle('v2_cells.pkl')['cells']
mom = C['MOM|none'].copy(); ew = M['EW'].copy()
for s in (mom, ew): s.index = s.index.to_period('M').to_timestamp('M')
mom_adj = (mom - (ew - R.RSP.reindex(ew.index))).reindex(R.index)   # survivorship-adjusted via RSP
def lev(spy, gld, momw=0.0):
    gross = spy + gld + momw
    return spy*R.SPY + gld*R.GLD + momw*mom_adj - max(gross-1,0)*borrow - 0.00002
F = {
 'A  100 SPY + 50 GLD (1.5x)':            lev(1.0, 0.5),
 'B  85 SPY + 15 MOM50 + 50 GLD (1.5x)':  lev(0.85, 0.5, 0.15),
 'C  133 SPY + 67 GLD (2.0x)':            lev(4/3, 2/3),
 'D  83 SPY + 42 GLD (1.25x)':            lev(5/6, 5/12),
 'base 67 SPY + 33 GLD (1.0x)':           lev(2/3, 1/3),
 'SPY':                                   R.SPY,
}
D = pd.DataFrame(F).loc['2005-01-31':'2026-11-30'].dropna(); rf = cash.reindex(D.index)
def st(x,rf):
    ex=x-rf; y=len(x)/12; cagr=(1+x).prod()**(1/y)-1; eq=(1+x).cumprod(); mdd=(eq/eq.cummax()-1).min()
    return dict(CAGR=cagr, Vol=x.std()*np.sqrt(12), Sharpe=ex.mean()/x.std()*np.sqrt(12),
                Sortino=ex.mean()*12/(np.sqrt((np.minimum(ex,0)**2).mean())*np.sqrt(12)), MaxDD=mdd, Calmar=cagr/-mdd,
                **{'$10k->':10000*eq.iloc[-1]})
Y=(1+D).groupby(D.index.year).prod()-1
pd.set_option('display.width',220)
for lab,m in [('FULL 2005-2026',slice(None)),('TRAIN 2005-20',slice(None,'2020-12-31')),('HOLDOUT 2021-26',slice('2021-01-01',None))]:
    S=pd.DataFrame({c:st(D[c].loc[m],rf.loc[m]) for c in D}).T
    if lab.startswith('FULL'): S['WorstYr']=Y.min(); S['DownYrs']=(Y<0).sum(); S['Yrs>SPY']=Y.gt(Y.SPY,axis=0).sum()
    print(f'\n== {lab}'); print(S.to_string(float_format=lambda v:f'{v:,.2f}'))
print((Y*100).round(1).to_string())
