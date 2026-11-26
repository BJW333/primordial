import json, glob, os, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
HOLD = '--holdout' in sys.argv

# ---------- fundamentals panel (cik, quarter-end) ----------
if not os.path.exists('fund_panel.pkl'):
    rows = []
    for f in glob.glob('frames/*.json'):
        name = os.path.basename(f)
        if name == 'company_tickers.json': continue
        concept = name.rsplit('_', 1)[0]
        d = json.load(open(f)).get('data', [])
        for x in d: rows.append((x['cik'], concept, pd.Timestamp(x['end']), x['val']))
    F = pd.DataFrame(rows, columns=['cik', 'concept', 'end', 'val'])
    F['q'] = F.end.dt.to_period('Q')
    F = F.groupby(['cik', 'q', 'concept']).val.last().unstack()
    F.to_pickle('fund_panel.pkl')
F = pd.read_pickle('fund_panel.pkl')
F['REV'] = F['Revenues'].fillna(F['RevenueFromContractWithCustomerExcludingAssessedTax']).fillna(F['SalesRevenueNet'])
F['GP'] = F['GrossProfit'].fillna(F['REV'] - F['CostOfRevenue'])
tick = json.load(open('frames/company_tickers.json'))
cik2t = {v['cik_str']: v['ticker'].replace('-', '.') for v in tick.values()}

px = pd.read_pickle('pit_px_raw.pkl'); px.columns = [c.replace('-', '.') for c in px.columns]
px = px[px.notna().sum(axis=1) > 50]
H = pd.read_pickle('pit_members.pkl').set_index('date').tickers
t2cik = {}
for c, t in cik2t.items():
    if t in px.columns and t not in t2cik: t2cik[t] = c
dr = px.pct_change(fill_method=None)

def ttm(g, qs, col):
    v = g.reindex(qs)[col].dropna()
    return v.mean() * 4 if len(v) >= 2 else np.nan

forms = [pd.Timestamp(f'{y}-{m}') + pd.offsets.MonthEnd(0) for y in range(2010, 2025) for m in ('06-01', '12-01')]
forms = [f for f in forms if f >= pd.Timestamp('2010-12-31') and f <= pd.Timestamp('2024-06-30')]
data = []
for F0 in forms:
    d = px.index[px.index <= F0][-1]
    end = px.index[px.index <= d + pd.DateOffset(months=24)][-1]
    mem = [t for t in H[H.index <= d].iloc[-1] if t in px.columns and t in t2cik]
    avail_q = (d - pd.Timedelta(days=90)).to_period('Q')
    q4 = [avail_q - i for i in range(4)]; q8 = [avail_q - i for i in range(4, 8)]
    for t in mem:
        p = px[t]
        if pd.isna(p.loc[d]) or p.loc[:d].iloc[-260:].notna().sum() < 240: continue
        pe = p.loc[d:end].dropna()
        if len(pe) < 2: continue
        fwd = pe.iloc[-1] / p.loc[d] - 1          # delisted early -> return to last price
        cik = t2cik[t]
        if cik not in F.index.get_level_values(0): continue
        g = F.loc[cik]
        rev, rev0 = ttm(g, q4, 'REV'), ttm(g, q8, 'REV')
        gp, gp0 = ttm(g, q4, 'GP'), ttm(g, q8, 'GP')
        ni, rnd = ttm(g, q4, 'NetIncomeLoss'), ttm(g, q4, 'ResearchAndDevelopmentExpense')
        gi = g.reindex(q4)
        assets = gi['Assets'].dropna().iloc[0] if gi['Assets'].notna().any() else np.nan
        eq = gi['StockholdersEquity'].dropna().iloc[0] if gi['StockholdersEquity'].notna().any() else np.nan
        sh = gi['WeightedAverageNumberOfDilutedSharesOutstanding'].dropna().iloc[0] if gi['WeightedAverageNumberOfDilutedSharesOutstanding'].notna().any() else np.nan
        w = p.loc[:d].iloc[-260:]
        mcap = p.loc[d] * sh if sh == sh else np.nan
        data.append(dict(form=F0, t=t, fwd=fwd,
            mom=w.iloc[-21] / w.iloc[0] - 1, vol=w.pct_change().std() * np.sqrt(252), hi52=p.loc[d] / w.max(),
            lmcap=np.log(mcap) if mcap and mcap > 0 else np.nan,
            revg=rev / rev0 - 1 if rev0 and rev0 > 0 else np.nan,
            gm=gp / rev if rev and rev > 0 else np.nan, gpa=gp / assets if assets and assets > 0 else np.nan,
            nm=ni / rev if rev and rev > 0 else np.nan, roe=ni / eq if eq and eq > 0 else np.nan,
            rnd=(rnd / rev if rev and rev > 0 and rnd == rnd else 0.0),
            ps=mcap / rev if mcap and rev and rev > 0 else np.nan,
            dgm=(gp / rev - gp0 / rev0) if rev and rev0 and rev > 0 and rev0 > 0 else np.nan))
    print(F0.date(), len(mem), flush=True)
D = pd.DataFrame(data); D.to_pickle('bigwin_data.pkl')
