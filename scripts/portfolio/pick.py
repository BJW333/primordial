import pandas as pd, numpy as np
from perm import metr  # reuse
D = pd.read_pickle('permdata.pkl'); R, idx, A = D['R'], D['idx'], D['assets']
df = pd.read_pickle('perm.pkl')
OOS = idx > '2021-12-31'; IS = ~OOS; ALL = np.ones(len(idx),bool)
def evalp(combo, w):
    P = (R[:, list(combo)] @ np.array(w))[:,None]
    return {p: {k: v[0] for k,v in metr(P, m).items()} for p,m in [('IS',IS),('OOS',OOS),('ALL',ALL)]}
def name(c,w): return ' / '.join(f"{int(round(x*100))}% {A[i]}" for i,x in zip(c,w))
def topn(col, n=3, extra=None):
    d = df if extra is None else df[extra(df)]
    d = d.sort_values(col, ascending=False); out, seen = [], set()
    for _, r in d.iterrows():
        key = frozenset(r.combo)
        if key in seen: continue
        seen.add(key); out.append(r)
        if len(out) == n: break
    return out
# selection rules — all use ONLY 2017-2021 data
rules = {
 'A: max in-sample Sharpe (naive)':          ('IS_Sharpe', None),
 'B: max worst-half Sharpe (robust)':        ('IS_minHalfSharpe', None),
 'C: max in-sample Calmar, DD<=15%':         ('IS_Calmar', lambda d: d.IS_MaxDD >= -0.15),
}
res = []
for rname,(col,ex) in rules.items():
    for r in topn(col, 3, ex):
        e = evalp(r.combo, r.w)
        res.append(dict(rule=rname, port=name(r.combo,r.w),
            IS_CAGR=e['IS']['CAGR'], IS_Sh=e['IS']['Sharpe'],
            OOS_CAGR=e['OOS']['CAGR'], OOS_Sh=e['OOS']['Sharpe'], OOS_Sortino=e['OOS']['Sortino'], OOS_MaxDD=e['OOS']['MaxDD'], OOS_Calmar=e['OOS']['Calmar']))
res = pd.DataFrame(res); pd.set_option('display.width',250); pd.set_option('display.max_colwidth',70)
print(res.round(2).to_string(index=False))
# benchmarks
spy = A.index('SPY'); 
for lab,c,w in [('SPY',(spy,),(1.0,))]:
    e=evalp(c,w); print(lab, {k:round(v,2) for k,v in e['OOS'].items()})
x = 0.6*R[:,spy]+0.4*D['agg']; e={k:round(v[0],2) for k,v in metr(x[:,None],OOS).items()}; print('60/40', e)
res.to_csv('top_ports.csv', index=False)
