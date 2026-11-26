import pandas as pd, yfinance as yf
sp = pd.read_csv('sp500.csv').Symbol.tolist()
etf = 'SPY QQQ SCHD VIG DGRO QUAL USMV SPLV GLD TLT IEF AGG VNQ EFA MTUM NOBL XLV XLP BIL'.split()
px = yf.download(sp+etf, start='2011-11-01', end='2026-11-24', auto_adjust=True, progress=False)['Close']
px = px[px.notna().mean(axis=1) > 0.9]; px.to_pickle('px15.pkl'); print(px.shape, px.index[0], px.index[-1])
print(px[etf].apply(lambda s: s.first_valid_index().date()).to_string())
