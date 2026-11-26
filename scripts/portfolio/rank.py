import pandas as pd, numpy as np, sys
sys.path.insert(0,'.'); from tranche_bt import PRESETS
px = pd.read_pickle('sp500_px.pkl'); px = px[px.notna().mean(axis=1) > 0.9]; sp = pd.read_csv('sp500.csv').set_index('Symbol')
ARIS = set(PRESETS['aristocrats'].split())

def metrics(p):
    p = p.dropna(); lp = np.log(p.values); t = np.arange(len(lp))
    b, a = np.polyfit(t, lp, 1); r2 = 1 - ((lp-(a+b*t))**2).sum()/((lp-lp.mean())**2).sum()
    yrs = len(p)/252; cagr = (p.iloc[-1]/p.iloc[0])**(1/yrs)-1
    dd = p/p.cummax()-1; ulcer = np.sqrt((dd**2).mean())
    y = p.resample('YE').last().pct_change().dropna()
    return dict(R2=r2, CAGR=cagr, MaxDD=dd.min(), Ulcer=ulcer, UpYrs=(y>0).mean(), Martin=cagr/ulcer)

def rank(start, end, pool=None):
    w = px.loc[start:end]
    ok = [c for c in w if c!='SPY' and w[c].iloc[:5].notna().all() and w[c].iloc[-5:].notna().all()]
    if pool: ok = [c for c in ok if c in pool]
    m = pd.DataFrame({c: metrics(w[c]) for c in ok}).T
    m['Sector'] = sp.loc[m.index,'GICS Sector']
    return m

def climbers(m, n=15, per_sector=3):
    f = m[(m.R2>=0.85)&(m.CAGR>=0.12)&(m.MaxDD>=-0.40)&(m.UpYrs>=0.8)]
    f = f.assign(Score=f.R2*f.Martin).sort_values('Score', ascending=False)
    return f.groupby('Sector').head(per_sector).head(n)

def divs(m, exclude, n=10):
    f = m[m.index.isin(ARIS) & ~m.index.isin(exclude)]
    f = f.assign(Score=f.R2*f.Martin).sort_values('Score', ascending=False)
    return f.groupby('Sector').head(3).head(n)

if __name__ == '__main__':
    for lab, s, e in [('FULL 2016-2026','2016-11-24','2026-11-24'), ('IN-SAMPLE 2016-2021','2016-11-24','2021-11-23')]:
        m = rank(s, e); c = climbers(m); d = divs(rank(s, e), c.index)
        print(f'\n=== {lab}: {len(m)} stocks scanned, {len(m[(m.R2>=0.85)&(m.CAGR>=0.12)&(m.MaxDD>=-0.40)&(m.UpYrs>=0.8)])} pass filters')
        fmt = lambda df: df[['Sector','CAGR','MaxDD','R2','UpYrs']].assign(CAGR=lambda x:(x.CAGR*100).round(1),MaxDD=lambda x:(x.MaxDD*100).round(0),R2=lambda x:x.R2.round(2),UpYrs=lambda x:(x.UpYrs*100).round(0)).to_string()
        print('-- climbers'); print(fmt(c)); print('-- dividend'); print(fmt(d))
        pd.Series(list(c.index)).to_csv(f"pick_climb_{s[:4]}_{e[:4]}.txt", index=False, header=False)
        pd.Series(list(d.index)).to_csv(f"pick_div_{s[:4]}_{e[:4]}.txt", index=False, header=False)
