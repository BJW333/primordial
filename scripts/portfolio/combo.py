import pandas as pd, numpy as np, yfinance as yf
from tranche_bt import simulate, stats
px = pd.read_pickle('sp500_px.pkl'); px = px[px.notna().mean(axis=1) > 0.9]
ETFS = ['SCHD','VIG','DGRO','QUAL']
ex = yf.download(ETFS+['QQQ'], start='2016-11-24', auto_adjust=True, progress=False)['Close']
px = px.join(ex, how='left')
rd = lambda f: open(f).read().split()

def basket(cl, dv, w=(0.4,0.3,0.3)):
    b = {}
    for grp, wt in zip([cl, dv, ETFS], w):
        for s in grp: b[s] = b.get(s,0) + wt/len(grp)
    return b

def run(label, cl, dv, start, end):
    p = px.loc[start:end]
    bs = {'Combo': basket(cl,dv), 'Climbers': {s:1 for s in cl}, 'DivStocks': {s:1 for s in dv},
          'ETFs': {s:1 for s in ETFS}, 'SPY': {'SPY':1}, 'QQQ': {'QQQ':1}}
    rows, yrs = {}, {}
    for n, b in bs.items():
        eq, r, _ = simulate(p, b, 'quarterly', 10000)
        st, y, _ = stats(r); st['$10k→'] = eq.iloc[-1]; rows[n], yrs[n] = st, y
    print(f'\n##### {label}  ({p.index[0]:%Y-%m-%d} → {p.index[-1]:%Y-%m-%d})')
    s = pd.DataFrame(rows).T[['CAGR','Vol','Sharpe','MaxDD','$10k→']]
    print(s.to_string(formatters={'CAGR':'{:.1%}'.format,'Vol':'{:.1%}'.format,'MaxDD':'{:.1%}'.format,'Sharpe':'{:.2f}'.format,'$10k→':'${:,.0f}'.format}))
    y = pd.DataFrame(yrs); y.index.name=None
    print((y*100).round(1).to_string())
    return s, y

a = run('HINDSIGHT picks (chosen with 2016-26 data)', rd('pick_climb_2016_2026.txt'), rd('pick_div_2016_2026.txt'), '2016-11-24','2026-11-24')
b = run('HONEST test: picked w/ 2016-21 data, held 2021-26', rd('pick_climb_2016_2021.txt'), rd('pick_div_2016_2021.txt'), '2021-11-24','2026-11-24')
pd.concat({'hindsight':a[1],'honest':b[1]},axis=1).to_csv('combo_yearly.csv')
