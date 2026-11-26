import pandas as pd, numpy as np, itertools as it
px = pd.read_pickle('px15.pkl'); S = pd.read_pickle('sleeves.pkl')
ETF = 'SPY QQQ SCHD VIG DGRO QUAL USMV SPLV GLD TLT IEF VNQ EFA MTUM NOBL XLV XLP'.split()
d = px[ETF+['BIL','AGG']].pct_change(fill_method=None).join(S, how='inner').loc['2017-01-01':].fillna(0)
m = (1+d).resample('ME').prod()-1
rf = m.pop('BIL'); agg = m.pop('AGG')
assets = list(m.columns); R = m.values; rfv = rf.values
idx = m.index
IS  = idx <= '2021-12-31'; IS1 = idx <= '2019-06-30'; IS2 = IS & ~IS1; OOS = ~IS

def metr(P, mask):   # P: (T, N) monthly portfolio returns
    x = P[mask]; ex = x - rfv[mask][:,None]
    yrs = mask.sum()/12; cagr = np.prod(1+x,0)**(1/yrs)-1
    vol = x.std(0)*np.sqrt(12); sharpe = ex.mean(0)/x.std(0)*np.sqrt(12)
    dn = np.sqrt((np.minimum(ex,0)**2).mean(0))*np.sqrt(12); sortino = ex.mean(0)*12/dn
    eq = np.cumprod(1+x,0); mdd = (eq/np.maximum.accumulate(eq,0)-1).min(0)
    return dict(CAGR=cagr, Vol=vol, Sharpe=sharpe, Sortino=sortino, MaxDD=mdd, Calmar=cagr/-mdd)

# single-asset table
single = pd.DataFrame({k: pd.Series(v, assets) for k,v in metr(R, OOS).items()})
single_is = pd.DataFrame({k: pd.Series(v, assets) for k,v in metr(R, IS).items()})

def grids(k, step=10):
    return [np.array(c)/100 for c in it.product(range(step,101,step), repeat=k) if sum(c)==100]
rows = []
for k in [2,3,4]:
    G = np.array(grids(k))                       # (g, k)
    for combo in it.combinations(range(len(assets)), k):
        P = R[:, combo] @ G.T                    # (T, g)
        a, a1, a2 = metr(P, IS), metr(P, IS1), metr(P, IS2)
        for gi in range(len(G)):
            rows.append((combo, tuple(G[gi]), a['Sharpe'][gi], a['Calmar'][gi], a['CAGR'][gi], a['MaxDD'][gi],
                         min(a1['Sharpe'][gi], a2['Sharpe'][gi])))
df = pd.DataFrame(rows, columns=['combo','w','IS_Sharpe','IS_Calmar','IS_CAGR','IS_MaxDD','IS_minHalfSharpe'])
print('portfolios tested:', len(df))
df.to_pickle('perm.pkl')
pd.to_pickle(dict(R=R, rfv=rfv, idx=idx, assets=assets, agg=agg.values), 'permdata.pkl')
print('\nSINGLE ASSETS  in-sample(2017-21) vs out-of-sample(2022-26):')
t = pd.DataFrame({'IS_CAGR':single_is.CAGR,'IS_Sharpe':single_is.Sharpe,'OOS_CAGR':single.CAGR,'OOS_Sharpe':single.Sharpe,'OOS_MaxDD':single.MaxDD}).sort_values('OOS_Sharpe',ascending=False)
print(t.round(2).to_string())
