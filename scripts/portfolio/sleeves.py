import pandas as pd, numpy as np, sys
sys.path.insert(0,'.'); from tranche_bt import PRESETS
px = pd.read_pickle('px15.pkl'); sp = pd.read_csv('sp500.csv').set_index('Symbol')
stocks = [s for s in sp.index if s in px]
ADD = pd.read_csv('sp_added.csv',parse_dates=['added']).set_index('Symbol').added
ARIS = set(PRESETS['aristocrats'].split())
r = px.pct_change(fill_method=None)

def feats(w):
    """per-stock signals from a lookback window w (prices)."""
    out = {}
    for c in w:
        p = w[c].dropna()
        if len(p) < 0.95*len(w): continue
        lp = np.log(p.values); t = np.arange(len(lp)); b,a = np.polyfit(t,lp,1)
        r2 = 1-((lp-(a+b*t))**2).sum()/((lp-lp.mean())**2).sum()
        yrs = len(p)/252; cagr = (p.iloc[-1]/p.iloc[0])**(1/yrs)-1
        dd = p/p.cummax()-1; ulcer = np.sqrt((dd**2).mean())
        dr = p.pct_change().dropna()
        mom = p.iloc[-21]/p.iloc[-min(252,len(p))]-1          # 12-1 month momentum
        out[c] = dict(smooth=r2*cagr/max(ulcer,1e-3) if cagr>0 else -1, mom=mom, lowvol=-dr[-252:].std(),
                      R2=r2, martin=cagr/max(ulcer,1e-3))
    return pd.DataFrame(out).T

def top(f, col, n, pool=None, sector_cap=3):
    f = f if pool is None else f[f.index.isin(pool)]
    f = f.assign(Sector=sp.loc[f.index,'GICS Sector']).sort_values(col, ascending=False)
    return list(f.groupby('Sector').head(sector_cap).head(n).index)

years = range(2016, 2026)   # pick at end of Dec of year Y, hold Y+1
sleeves = {k: [] for k in ['Smooth15','Mom15','LowVol15','DivSmooth10','Combo_MomLowVol15']}
pred = []
for Y in years:
    end = px.index[px.index <= f'{Y}-12-31'][-1]
    elig = [s for s in stocks if not (s in ADD and pd.notna(ADD[s]) and ADD[s] > end)]
    look = px.loc[end - pd.DateOffset(years=3):end, elig]
    f = feats(look)
    nxt = px.loc[end:f'{Y+1}-12-31', stocks]
    fn = feats(nxt) if len(nxt) > 200 else None
    f['ml'] = f.mom.rank(pct=True) + f.lowvol.rank(pct=True)
    picks = {'Smooth15': top(f,'smooth',15), 'Mom15': top(f,'mom',15), 'LowVol15': top(f,'lowvol',15),
             'DivSmooth10': top(f,'smooth',10,ARIS), 'Combo_MomLowVol15': top(f,'ml',15)}
    hold = r.loc[end:f'{Y+1}-12-31'].iloc[1:]
    for k,v in picks.items(): sleeves[k].append(hold[v].mean(axis=1))
    if fn is not None:   # does signal predict NEXT year's smoothness (R2*martin)?
        j = f.join(fn[['R2','martin']], rsuffix='_next').dropna()
        tgt = j.R2_next * j.martin_next
        pred.append({'year':Y+1, **{s: j[s].corr(tgt, method='spearman') for s in ['smooth','mom','lowvol','ml']}})
S = pd.DataFrame({k: pd.concat(v) for k,v in sleeves.items()})
S = S[~S.index.duplicated()]; S.to_pickle('sleeves.pkl')
P = pd.DataFrame(pred).set_index('year')
print("Rank correlation: signal (past 3y) vs NEXT-year smoothness score")
print(P.round(2).to_string()); print('mean', P.mean().round(3).to_dict())
