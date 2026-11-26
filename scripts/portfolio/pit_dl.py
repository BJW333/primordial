import pandas as pd, yfinance as yf
h = pd.read_csv('ext/sp500/S&P 500 Historical Components & Changes (Updated).csv', parse_dates=['date'])
h['tickers'] = h.tickers.str.split(',')
h = h[h.date >= '1998-12-01'].reset_index(drop=True); h.to_pickle('pit_members.pkl')
allt = sorted({t for L in h.tickers for t in L}); print('ever-members since 1999:', len(allt))
yt = [t.replace('.','-') for t in allt]
px = yf.download(yt, start='1998-01-01', end='2026-11-24', auto_adjust=True, progress=False, threads=True)['Close']
px.to_pickle('pit_px_raw.pkl'); print(px.shape)
