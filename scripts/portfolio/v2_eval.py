import pandas as pd, numpy as np, sys
from scipy.stats import norm, skew, kurtosis
M = pd.read_pickle('v2_monthly.pkl')
SHOW_HOLDOUT = '--holdout' in sys.argv
COST = 0.0010

def cell(s, ov):
    r = M[s]; c = M['CASH']
    e = pd.Series(1.0, M.index)
    if 'VOL' in ov: e = np.minimum(1.0, 0.15 / M[s + '_vol']).fillna(1.0)
    if 'TREND' in ov: e = e * M['TREND_ON'].astype(float)
    cost = 2 * M[s + '_to'] * COST * e + e.diff().abs().fillna(0) * COST
    return e * r + (1 - e) * c - cost

def tstat(x): return x.mean() / x.std() * np.sqrt(len(x))
TR = M.index <= '2020-12-31'; H1 = M.index <= '2010-12-31'; H2 = TR & ~H1; HO = ~TR
cells = {}
for s in ['MOM', 'FIP', 'HI52', 'COMP']:
    for ov in ['none', 'VOL', 'TREND', 'VOL+TREND']:
        cells[f'{s}|{ov}'] = cell(s, ov)
rows = []
for k, r in cells.items():
    ex = r - M['EW']
    rows.append(dict(cell=k, tr_ex_ann=ex[TR].mean() * 12, tr_t=tstat(ex[TR]),
                     h1=ex[H1].mean() * 12, h2=ex[H2].mean() * 12,
                     tr_SR_ex=ex[TR].mean() / ex[TR].std() * np.sqrt(12),
                     PASS=(tstat(ex[TR]) > 2) and ex[H1].mean() > 0 and ex[H2].mean() > 0))
T = pd.DataFrame(rows).set_index('cell')
# deflated Sharpe on monthly excess SR, N = 16 trials
srs = np.array([cells[c][TR].sub(M['EW'][TR]).pipe(lambda x: x.mean() / x.std()) for c in T.index])
V = srs.var(ddof=1); g = 0.5772156649; Ntr = len(srs)
SR0 = np.sqrt(V) * ((1 - g) * norm.ppf(1 - 1 / Ntr) + g * norm.ppf(1 - 1 / (Ntr * np.e)))
dsr = []
for c in T.index:
    x = (cells[c] - M['EW'])[TR]; sr = x.mean() / x.std(); n = len(x)
    dsr.append(norm.cdf((sr - SR0) * np.sqrt(n - 1) / np.sqrt(1 - skew(x) * sr + (kurtosis(x, fisher=False) - 1) / 4 * sr ** 2)))
T['DSR'] = dsr
pd.set_option('display.width', 200)
print(f"TRAIN 2000-01..2020-12 (n={TR.sum()} months). Excess vs available-PIT equal-weight. SR0(N=16)={SR0*np.sqrt(12):.2f} ann")
print(T.round(3).to_string())
passing = T[T.PASS]
choice = passing.tr_t.idxmax() if len(passing) else None
print('\nchosen (highest train t among passing):', choice)
if SHOW_HOLDOUT:
    print('\n===== HOLDOUT 2021-01..2026-11 (single look) =====')
    for c in T.index:
        ex = (cells[c] - M['EW'])[HO]
        print(f"{c:18s} excess {ex.mean()*12:+.2%}/yr  t {tstat(ex):+.2f}  abs CAGR {(1+cells[c][HO]).prod()**(12/HO.sum())-1:.1%}")
    print('availEW abs CAGR', f"{(1+M['EW'][HO]).prod()**(12/HO.sum())-1:.1%}")
pd.to_pickle(dict(cells=cells, T=T, choice=choice), 'v2_cells.pkl')
