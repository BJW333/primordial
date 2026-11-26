import pandas as pd, numpy as np
px = pd.read_pickle('pit_px_raw.pkl'); px.columns = [c.replace('-','.') for c in px.columns]
px = px[px.notna().sum(axis=1) > 50]
h = pd.read_pickle('pit_members.pkl').set_index('date')
cur = set(h.tickers.iloc[-1])
ever = sorted({t for L in h.tickers for t in L}); departed = [t for t in ever if t not in cur]
have = set(px.columns[px.notna().any()])
print(f"ever-members {len(ever)}, departed {len(departed)}, departed with ANY yahoo data {sum(t in have for t in departed)} ({np.mean([t in have for t in departed]):.0%})")
rows=[]
for d in pd.date_range('1999-12-31','2026-10-31',freq='YE'):
    mem = h.tickers[h.index <= d].iloc[-1]; row = px.loc[:d].iloc[-1]
    ok = [t for t in mem if t in row and pd.notna(row[t])]
    dep = [t for t in mem if t not in cur]; depok = [t for t in dep if t in row and pd.notna(row[t])]
    rows.append((d.year, len(mem), len(ok)/len(mem), len(dep), len(depok)/max(len(dep),1)))
c = pd.DataFrame(rows, columns=['year','members','coverage','departed_members','departed_cov']).set_index('year')
print(c.round(2).to_string())
