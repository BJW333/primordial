import pandas as pd, numpy as np
exec(open('ddcut.py').read().split("C = {")[0])
spy_me = E.SPY[me]; v_me = (r.SPY.rolling(21).std()*np.sqrt(252))[me]
pct = v_me.rolling(60, min_periods=36).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)
up12 = spy_me.pct_change(12) > 0
def regime_mult():
    m = pd.Series(1.0, v_me.index)
    m[(pct <= 0.2) & up12] = 1.43; m[(pct >= 0.8) | ~up12] = 0.5
    m[pct.isna()] = 1.0
    return m.reindex(idx).ffill().fillna(1.0)
rm = regime_mult()
def st(x, rf):
    ex=x-rf; y=len(x)/252; cagr=(1+x).prod()**(1/y)-1; eq=(1+x).cumprod(); mdd=(eq/eq.cummax()-1).min()
    return dict(CAGR=cagr, Vol=x.std()*np.sqrt(252), Sharpe=ex.mean()/x.std()*np.sqrt(252), MaxDD=mdd, Calmar=cagr/-mdd)

# LOCK: path-dependent
def lock_run():
    es, eg = S0, G0; out = []; yr = None; eq = 1.0; ystart = 1.0; locked = False
    for i in range(1, len(idx)):
        d = idx[i]
        if d.year != yr: yr = d.year; ystart = eq; locked = False; es, eg = S0, G0
        gross = es + eg
        ret = es*r.SPY.iloc[i] + eg*r.GLD.iloc[i] + max(1-gross,0)*rf.iloc[i] - max(gross-1,0)*bor.iloc[i]
        eq *= 1 + ret; out.append(ret)
        if not locked and eq/ystart - 1 >= 0.30:
            locked = True; es, eg = S0/1.5, G0/1.5; eq *= 1 - 0.0002*(S0+G0)/3
    return pd.Series([0.0] + out, idx)
C = {'B0 base': run(S0*const, G0*const),
     'V1 voltarget monthly (round1 pass)': run(S0*k1, G0*k1),
     'R1 REGIME both legs': run(S0*rm, G0*rm),
     'R2 REGIME stock leg': run(S0*rm, G0*const),
     'L1 30% LOCK': lock_run()}
D = pd.DataFrame(C).loc['2005-01-01':]; rfx = rf.reindex(D.index)
TR = slice(None, '2020-12-31'); HO = slice('2021-01-01', None)
def fixed(scale):
    return run(S0*scale*const, G0*scale*const).loc['2005-01-01':]
def match(target):
    lo, hi = 0.2, 2.5
    for _ in range(40):
        mid = (lo+hi)/2; c = st(fixed(mid).loc[TR], rfx.loc[TR])['CAGR']
        lo, hi = (mid, hi) if c < target else (lo, mid)
    return (lo+hi)/2
pd.set_option('display.width', 220); rows = []
for c in D:
    a = st(D[c].loc[TR], rfx.loc[TR]); s = match(a['CAGR']); f = st(fixed(s).loc[TR], rfx.loc[TR])
    rows.append(dict(rule=c, tr_CAGR=a['CAGR'], tr_Sharpe=a['Sharpe'], tr_MaxDD=a['MaxDD'],
                     fixed_scale=s, fixed_Sharpe=f['Sharpe'], fixed_MaxDD=f['MaxDD'],
                     PASS=(a['Sharpe'] > f['Sharpe']+1e-9) and (a['MaxDD'] > f['MaxDD']+1e-9)))
print('TRAIN 2005-2020 vs fixed-size base at SAME train return'); print(pd.DataFrame(rows).set_index('rule').round(3).to_string())
print('\nHOLDOUT 2021-2026 (single look)')
for c in D:
    a = st(D[c].loc[HO], rfx.loc[HO]); print(f"{c:38s}", {k: round(v,3) for k,v in a.items()})
print('\nFULL'); 
for c in D:
    a = st(D[c], rfx); print(f"{c:38s}", {k: round(v,3) for k,v in a.items()})
Y=(1+D).groupby(D.index.year).prod()-1; print((Y*100).round(1).to_string())
print('REGIME share calm/normal/stressed:', rm.loc['2005':].value_counts(normalize=True).round(2).to_dict())
