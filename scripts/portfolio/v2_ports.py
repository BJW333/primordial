import pandas as pd, numpy as np
E = pd.read_pickle('etf_long.pkl')
P = E[['SPY', 'EFA', 'IEF', 'GLD', 'RSP', 'AGG']].resample('ME').last()
R = P.pct_change()
cash = (E['^IRX'].resample('ME').last() / 100 / 12).shift(1)        # yield known at start of month
R['CASH'] = cash
mom12 = P.pct_change(12)
cash12 = (1 + cash).rolling(12).apply(np.prod, raw=True) - 1
# GEM signal at month-end t -> hold during t+1
sig = pd.Series(index=P.index, dtype=object)
for t in P.index:
    a, b = mom12.loc[t, 'SPY'], mom12.loc[t, 'EFA']
    if np.isnan(a) or np.isnan(b): continue
    win = 'SPY' if a >= b else 'EFA'
    sig[t] = win if mom12.loc[t, win] > cash12.loc[t] else 'IEF'
held = sig.shift(1)
gem = pd.Series([R.loc[t, h] if isinstance(h, str) else np.nan for t, h in held.items()], index=R.index)
gem -= (held != held.shift(1)).astype(float) * 0.0002 * 2
R['GEM'] = gem
reb = 0.0002 * 0.1   # tiny monthly rebalancing cost for fixed-weight blends
ports = {
    'P1 CORE 2/3 SPY + 1/3 GLD': (2/3) * R.SPY + (1/3) * R.GLD - reb,
    'P2 GEM (dual momentum)':     R.GEM,
    'P3 BLEND 50 SPY / 50 GEM':   0.5 * R.SPY + 0.5 * R.GEM - reb,
    'SPY':                        R.SPY,
    'RSP (equal-wt S&P)':         R.RSP,
    '60/40 SPY/AGG':              0.6 * R.SPY + 0.4 * R.AGG - reb,
}
D = pd.DataFrame(ports).loc['2005-01-31':'2026-11-30']
rf = R.CASH.reindex(D.index)
def stats(x, rf):
    ex = x - rf; yrs = len(x) / 12
    cagr = (1 + x).prod() ** (1 / yrs) - 1; vol = x.std() * np.sqrt(12)
    sh = ex.mean() / x.std() * np.sqrt(12)
    so = ex.mean() * 12 / (np.sqrt((np.minimum(ex, 0) ** 2).mean()) * np.sqrt(12))
    eq = (1 + x).cumprod(); mdd = (eq / eq.cummax() - 1).min()
    return dict(CAGR=cagr, Vol=vol, Sharpe=sh, Sortino=so, MaxDD=mdd, Calmar=cagr / -mdd)
Y = (1 + D).groupby(D.index.year).prod() - 1
pd.set_option('display.width', 220)
for lab, m in [('FULL 2005-2026', slice(None)), ('TRAIN 2005-2020', slice(None, '2020-12-31')), ('HOLDOUT 2021-2026', slice('2021-01-01', None))]:
    S = pd.DataFrame({c: stats(D[c].loc[m], rf.loc[m]) for c in D}).T
    if lab.startswith('FULL'):
        S['WorstYr'] = Y.min(); S['Yrs>SPY'] = (Y.gt(Y['SPY'], axis=0)).sum().astype(int).astype(str) + f"/{len(Y)}"
        S['DownYrs'] = (Y < 0).sum()
    print(f'\n== {lab}'); print(S.to_string(float_format=lambda v: f'{v:.2f}'))
print('\nCalendar-year returns %'); print((Y * 100).round(1).to_string())
D.to_pickle('v2_ports.pkl'); Y.to_csv('v2_yearly.csv')
