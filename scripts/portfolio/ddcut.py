import pandas as pd, numpy as np
E = pd.read_pickle('etf_long.pkl')[['SPY','GLD','^IRX']].loc['2004-01-01':].ffill().dropna()
r = E[['SPY','GLD']].pct_change(); rf = (E['^IRX']/100/252).shift(1); bor = rf + 0.005/252
S0, G0 = 0.945, 0.495
base = S0*r.SPY + G0*r.GLD
idx = E.index; fri = idx.to_series().dt.weekday == 4
me = idx.to_series().groupby(idx.to_period('M')).transform('max') == idx.to_series()
def run(es, eg):
    es, eg = es.shift(1).fillna(S0), eg.shift(1).fillna(G0)       # set at close t -> used t+1
    gross = es + eg
    ret = es*r.SPY + eg*r.GLD + (1-gross).clip(lower=0)*rf - (gross-1).clip(lower=0)*bor
    ret -= ((es.diff().abs() + eg.diff().abs()).fillna(0)) * 0.0002
    return ret
def hold(sig, mask):          # only update on mask days, carry forward otherwise
    return sig.where(mask).ffill()
const = pd.Series(1.0, idx)
vol21 = base.rolling(21).std()*np.sqrt(252); vol20 = base.rolling(20).std()*np.sqrt(252); vol63 = base.rolling(63).std()*np.sqrt(252)
k1 = hold((0.17/vol21).clip(0,1.5), me).fillna(1); k2 = hold((0.17/vol20).clip(0,1.5), fri).fillna(1); k3 = hold((0.17/vol63).clip(0,1.5), fri).fillna(1)
ts = hold((E.SPY > E.SPY.rolling(200).mean()).astype(float), fri).fillna(1)
tg = hold((E.GLD > E.GLD.rolling(200).mean()).astype(float), fri).fillna(1)
C = {'B0 base': run(S0*const, G0*const),
     'V1 voltarget monthly 21d': run(S0*k1, G0*k1),
     'V2 voltarget weekly 20d': run(S0*k2, G0*k2),
     'V3 voltarget weekly 63d': run(S0*k3, G0*k3),
     'V4 trend both legs': run(S0*ts, G0*tg),
     'V5 trend stock leg only': run(S0*ts, G0*const),
     'SPY': r.SPY}
D = pd.DataFrame(C).loc['2005-01-01':]; rfx = rf.reindex(D.index)
def st(x, rf):
    ex=x-rf; y=len(x)/252; cagr=(1+x).prod()**(1/y)-1; eq=(1+x).cumprod(); mdd=(eq/eq.cummax()-1).min()
    return dict(CAGR=cagr, Vol=x.std()*np.sqrt(252), Sharpe=ex.mean()/x.std()*np.sqrt(252), MaxDD=mdd, Calmar=cagr/-mdd)
pd.set_option('display.width',200)
for lab,m in [('TRAIN 2005-2020',slice(None,'2020-12-31')),('HOLDOUT 2021-2026',slice('2021-01-01',None)),('FULL',slice(None))]:
    S = pd.DataFrame({c: st(D[c].loc[m], rfx.loc[m]) for c in D}).T
    if lab.startswith('TRAIN'):
        b = S.loc['B0 base']; S['PASS'] = (S.CAGR >= b.CAGR-0.005) & (S.MaxDD >= b.MaxDD+0.05)
    print(f'\n== {lab}'); print(S.to_string(float_format=lambda v:f'{v:.3f}'))
Y = (1+D).groupby(D.index.year).prod()-1; print((Y*100).round(1).to_string())
D.to_pickle('ddcut.pkl')

print('\n--- post-hoc implementability check (NOT preregistered): cap 1.0 = only de-lever')
k1c = hold((0.17/vol21).clip(0,1.0), me).fillna(1); x = run(S0*k1c, G0*k1c).loc['2005-01-01':]
for lab,m in [('TRAIN',slice(None,'2020-12-31')),('HOLDOUT',slice('2021-01-01',None)),('FULL',slice(None))]:
    print(lab, {k:round(v,3) for k,v in st(x.loc[m], rfx.loc[m]).items()})
print('avg multiplier V1:', round(k1.loc['2005':].mean(),2), ' share of days >1:', round((k1.loc['2005':]>1).mean(),2))
