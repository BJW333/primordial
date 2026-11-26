import sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
HOLD = '--holdout' in sys.argv
D = pd.read_pickle('bigwin_data.pkl')
FEAT = ['mom', 'vol', 'hi52', 'lmcap', 'revg', 'gm', 'gpa', 'nm', 'roe', 'rnd', 'ps', 'dgm']
R = D.groupby('form')[FEAT].rank(pct=True)
D[[f + '_r' for f in FEAT]] = R
X_COLS = [f + '_r' for f in FEAT]
D['y'] = (D.fwd >= 1.0).astype(int)
D['fwd_rank'] = D.groupby('form').fwd.rank(pct=True)
tr = D[D.form <= '2018-12-31']; ho = D[D.form >= '2021-06-30']

def models():
    return {'MOM only': None,
            'Logistic': LogisticRegression(C=1.0, max_iter=2000),
            'GBM': HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.05)}
def fit_pred(name, m, A, B):
    if name == 'MOM only': return B['mom_r'].fillna(0.5).values
    XA = A[X_COLS].fillna(0.5) if name == 'Logistic' else A[X_COLS]
    XB = B[X_COLS].fillna(0.5) if name == 'Logistic' else B[X_COLS]
    m.fit(XA, A.y); return m.predict_proba(XB)[:, 1]
def evaluate(B, score):
    B = B.assign(s=score); out = []
    for f, g in B.groupby('form'):
        top = g[g.s >= g.s.quantile(0.9)]
        out.append(dict(form=f, base=g.y.mean(), hit=top.y.mean(), top_ret=top.fwd.mean(), ew_ret=g.fwd.mean(),
                        ic=g.s.corr(g.fwd, method='spearman')))
    o = pd.DataFrame(out)
    auc = roc_auc_score(B.y, B.s) if B.y.nunique() > 1 else np.nan
    return dict(AUC=auc, base_rate=o.base.mean(), top10_hit=o.hit.mean(), lift=o.hit.mean() / o.base.mean(),
                top10_24m=o.top_ret.mean(), univ_24m=o.ew_ret.mean(), edge_24m=(o.top_ret - o.ew_ret).mean(),
                edge_t=(o.top_ret - o.ew_ret).mean() / (o.top_ret - o.ew_ret).std() * np.sqrt(len(o)),
                IC=o.ic.mean()), o

pd.set_option('display.width', 220)
# TRAIN: leave-one-year-out CV over formation years (train period only)
print(f'TRAIN 2010-12..2018-12  ({tr.form.nunique()} formations, {len(tr)} stock-dates), leave-one-year-out CV')
res = {}
for name in models():
    preds = pd.Series(index=tr.index, dtype=float)
    for yr in sorted(tr.form.dt.year.unique()):
        A, B = tr[tr.form.dt.year != yr], tr[tr.form.dt.year == yr]
        preds.loc[B.index] = fit_pred(name, models()[name], A, B)
    res[name] = evaluate(tr, preds.values)[0]
print(pd.DataFrame(res).T.round(3).to_string())
# feature view (train, univariate IC vs fwd return and doubling)
ic = {f: tr.groupby('form').apply(lambda g: g[f + '_r'].corr(g.fwd, method='spearman')).mean() for f in FEAT}
print('\nTrain univariate rank IC with 24m fwd return:', {k: round(v, 3) for k, v in ic.items()})
m = models()['Logistic']; m.fit(tr[X_COLS].fillna(0.5), tr.y)
print('Logistic coefs:', dict(zip(FEAT, m.coef_[0].round(2))))
if HOLD:
    print(f'\n===== HOLDOUT formations 2021-06..2024-06 ({ho.form.nunique()} formations) — single look =====')
    res, per = {}, {}
    for name in models():
        r, o = evaluate(ho, fit_pred(name, models()[name], tr, ho)); res[name] = r; per[name] = o
    print(pd.DataFrame(res).T.round(3).to_string())
    print('\nper-formation (GBM):'); print(per['GBM'].round(3).to_string(index=False))
    # what did the top decile look like at the last formation
    last = ho[ho.form == ho.form.max()].copy()
    g = models()['GBM']; g.fit(tr[X_COLS], tr.y); last['s'] = g.predict_proba(last[X_COLS])[:, 1]
    print('\nGBM top 15 at 2024-06:', ' '.join(last.nlargest(15, 's').t), '| their 24m avg', f"{last.nlargest(15,'s').fwd.mean():.0%}")
    print('Actual top 15 doublers 2024-06:', ' '.join(last.nlargest(15, 'fwd').t))
