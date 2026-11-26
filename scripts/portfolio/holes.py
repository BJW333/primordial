import pandas as pd, numpy as np, sys
sys.argv=['x']
src = open('sleeves.py').read().split("S = pd.DataFrame")[0].replace("if fn is not None:","if False:")
# --- variants of the momentum sleeve: size N and pick month
def mom_sleeve(N=15, month=12, cap=3, skip=21):
    g = {}
    exec(src.replace("years = range(2016, 2026)","years = []"), g)
    px, stocks, ADD, feats, top, r = g['px'], g['stocks'], g['ADD'], g['feats'], g['top'], g['r']
    out=[]; 
    dates = [px.index[px.index <= pd.Timestamp(f'{Y}-{month:02d}-01')+pd.offsets.MonthEnd(0)][-1] for Y in range(2016,2027)]
    dates = [d for d in dates if d >= pd.Timestamp('2016-12-01')]
    for d0, d1 in zip(dates[:-1], dates[1:]+[]):
        elig=[s for s in stocks if not (s in ADD and pd.notna(ADD[s]) and ADD[s]>d0)]
        w = px.loc[d0-pd.DateOffset(years=1, days=10):d0, elig]
        ok = w.columns[w.notna().mean()>0.95]
        mom = w[ok].iloc[-skip]/w[ok].bfill().iloc[0]-1
        f = pd.DataFrame({'mom':mom}); picks = top(f,'mom',N, sector_cap=cap)
        out.append(r.loc[d0:d1, picks].iloc[1:].mean(axis=1))
    last = dates[-1]
    return pd.concat(out)
def stats(x):
    x = x.dropna(); m=(1+x).resample('ME').prod()-1
    cagr=(1+m).prod()**(12/len(m))-1; sh=m.mean()/m.std()*np.sqrt(12); eq=(1+m).cumprod(); dd=(eq/eq.cummax()-1).min()
    return f"CAGR {cagr:6.1%}  Sharpe {sh:4.2f}  MaxDD {dd:6.1%}"
px = pd.read_pickle('px15.pkl'); R = px.pct_change(fill_method=None)
print("Mom sleeve variants (2017-2026):")
base = mom_sleeve()
for lab,kw in [('N=15 Dec (base)',{}),('N=10',{'N':10}),('N=30',{'N':30}),('N=50',{'N':50}),('pick in June',{'month':6}),('no sector cap',{'cap':99})]:
    s = base if not kw else mom_sleeve(**kw); print(f"  {lab:18s}", stats(s))
# portfolio #1 sensitivity
M = base.loc['2017-01-01':]
def port(parts):
    df = pd.concat(parts,axis=1).dropna(); m=(1+df).resample('ME').prod()-1; return m.mean(axis=1)
def st(m):
    cagr=(1+m).prod()**(12/len(m))-1; sh=m.mean()/m.std()*np.sqrt(12); eq=(1+m).cumprod(); dd=(eq/eq.cummax()-1).min()
    return f"CAGR {cagr:6.1%}  Sharpe {sh:4.2f}  MaxDD {dd:6.1%}"
D = R.loc['2017-01-01':]
print("\nPortfolio #1 (Mom15/DGRO/GLD) sensitivity:")
p1 = port([M, D.DGRO, D.GLD]); print("  base               ", st(p1))
print("  GLD -> IEF         ", st(port([M, D.DGRO, D.IEF])))
print("  GLD -> SPY         ", st(port([M, D.DGRO, D.SPY])))
print("  ex-2025-26         ", st(p1.loc[:'2024-12-31']))
spy=(1+D.SPY).resample('ME').prod()-1
print("  SPY ex-2025-26     ", st(spy.loc[:'2024-12-31']))
# bootstrap: P(Sharpe#1 > Sharpe SPY), 12-month block bootstrap
rng=np.random.default_rng(0); a=p1.values; b=spy.loc[p1.index].values; n=len(a); wins=0; diffs=[]
for _ in range(5000):
    starts=rng.integers(0,n-12,n//12+1); ii=np.concatenate([np.arange(s,s+12) for s in starts])[:n]
    da=a[ii]; db=b[ii]; d=da.mean()/da.std()-db.mean()/db.std(); diffs.append(d*np.sqrt(12))
diffs=np.array(diffs); print(f"\nSharpe(#1) - Sharpe(SPY): {np.median(diffs):.2f}, 90% CI [{np.percentile(diffs,5):.2f}, {np.percentile(diffs,95):.2f}], P(>0)={np.mean(diffs>0):.0%}")
# turnover of mom sleeve
