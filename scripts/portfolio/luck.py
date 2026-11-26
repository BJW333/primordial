import numpy as np, pandas as pd
exec(open('ddcut2.py').read().split("\nC = {'B0")[0])
TR = slice('2005-01-01','2020-12-31')
m_me = rm[me].loc['2004-12-01':]
def score(mult_me, legs):
    m = mult_me.reindex(idx).ffill().fillna(1.0)
    x = run(S0*m, G0*(m if legs=='both' else const)).loc[TR]; s = st(x, rf.reindex(x.index))
    return s['Sharpe'], s['MaxDD']
rng = np.random.default_rng(1)
for legs, name in [('stock','R2 stock leg'),('both','R1 both legs')]:
    real = score(m_me, legs); sh, dd = [], []
    vals = m_me.values
    for _ in range(500):
        k = rng.integers(12, len(vals)-12)
        fake = pd.Series(np.roll(vals, k), m_me.index)
        a, b = score(fake, legs); sh.append(a); dd.append(b)
    sh, dd = np.array(sh), np.array(dd)
    print(f"{name}: real Sharpe {real[0]:.3f} MaxDD {real[1]:.3f} | random-timing Sharpe 95th pct {np.percentile(sh,95):.3f}, "
          f"p(Sharpe>=real)={np.mean(sh>=real[0]):.3f}, p(MaxDD>=real)={np.mean(dd>=real[1]):.3f}")
