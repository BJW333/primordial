import pandas as pd, numpy as np, yfinance as yf, sys
sp = pd.read_csv('sp500.csv')
syms = sp.Symbol.tolist() + ['SPY']
px = yf.download(syms, start='2016-11-24', auto_adjust=True, progress=False)['Close'].dropna(how='all')
px.to_pickle('sp500_px.pkl'); print(px.shape)
