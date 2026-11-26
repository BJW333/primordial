"""v2 sleeves — point-in-time S&P 500 momentum sleeves per PREREG_PORTFOLIO_V2.md"""
import pandas as pd, numpy as np
from scipy.stats import norm, skew, kurtosis

px = pd.read_pickle('pit_px_raw.pkl'); px.columns = [c.replace('-', '.') for c in px.columns]
px = px[px.notna().sum(axis=1) > 50]
E = pd.read_pickle('etf_long.pkl').reindex(px.index).ffill()
H = pd.read_pickle('pit_members.pkl').set_index('date').tickers
dr = px.pct_change(fill_method=None)
idx = px.index
me = pd.Series(idx, index=idx).groupby(idx.to_period('M')).last().values   # month-end trading days
me = pd.DatetimeIndex(me)
N, COST = 50, 0.0010

def members(d): return H[H.index <= d].iloc[-1]

rows = []          # per month: picks for each sleeve + availEW
hold = {}
for k in range(12, len(me) - 1):
    d, d2 = me[k], me[k + 1]
    if d < pd.Timestamp('1999-12-01'): continue
    mem = [t for t in members(d) if t in px.columns]
    p_d, p_1, p_12 = px.loc[d, mem], px.loc[me[k - 1], mem], px.loc[me[k - 12], mem]
    win = dr.loc[me[k - 12]:me[k - 1], mem].iloc[1:]
    ok = p_d.notna() & p_1.notna() & p_12.notna() & (win.notna().sum() >= 200)
    el = list(ok[ok].index)
    if len(el) < 150: continue
    R = (p_1[el] / p_12[el] - 1)
    w = win[el]; pos = (w > 0).mean(); neg = (w < 0).mean()
    ID = np.sign(R) * (neg - pos)
    hi = px.loc[:d, el].iloc[-252:].max()
    HI = p_d[el] / hi
    picks = {
        'MOM': list(R.nlargest(N).index),
        'FIP': list(ID[R >= R.quantile(0.8)].nsmallest(N).index),
        'HI52': list(HI.nlargest(N).index),
        'COMP': list((R.rank(pct=True) + HI.rank(pct=True) + (-ID).rank(pct=True)).nlargest(N).index),
    }
    # holding-period return: to last valid price in (d, d2]; none -> 0 (cash)
    seg = px.loc[d:d2, el].iloc[1:]
    last = seg.ffill().iloc[-1]
    ret = (last / p_d[el] - 1).fillna(0.0)
    out = {'d': d, 'd2': d2, 'EW': ret.mean(), 'n_el': len(el), 'n_mem': len(mem)}
    for s, pk in picks.items():
        out[s] = ret[pk].mean()
        prev = hold.get(s, [])
        out[s + '_to'] = 1 - len(set(pk) & set(prev)) / N if prev else 1.0
        hold[s] = pk
        # daily sleeve returns for vol estimate
        out[s + '_daily'] = dr.loc[d:d2, pk].iloc[1:].mean(axis=1)
    rows.append(out)
    if k % 60 == 0: print(d.date(), len(el), flush=True)

M = pd.DataFrame(rows).set_index('d2')
daily = {s: pd.concat(list(M[s + '_daily'])) for s in ['MOM', 'FIP', 'HI52', 'COMP']}
M = M.drop(columns=[c for c in M.columns if c.endswith('_daily')])
cash = (E['^IRX'] / 100 / 12).reindex(M['d']).values          # monthly T-bill, known at d
M['CASH'] = cash
spy_me = E['SPY'].reindex(me)
sma10 = spy_me.rolling(10).mean()
M['TREND_ON'] = (spy_me.reindex(M['d']) >= sma10.reindex(M['d'])).values
for s, ds in daily.items():
    vol = ds.rolling(126).std() * np.sqrt(252)
    M[s + '_vol'] = vol.reindex(M['d'], method='ffill').values
M.to_pickle('v2_monthly.pkl')
pd.to_pickle(daily, 'v2_daily.pkl')
print('done', M.index[0].date(), M.index[-1].date(), len(M))
