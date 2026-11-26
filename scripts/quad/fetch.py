import yfinance as yf, pandas as pd, pickle
T = ["TQQQ","TECL","SOXL","SQQQ","UVXY","SVIX","SVXY","XLK","KMLM","TLT","QQQE","VTV","VOX","VOOG","VOOV","XLP","XLY","FAS",
     "SPXL","LABU","SPY","IOO","XLF","TECS","SOXS","QQQ","PSQ","QLD","BTAL","BIL","AGG","SH","BND","IEF","BSV","SMH","UVIX","GLD","^VIX"]
d = yf.download(T, start="2009-01-01", auto_adjust=False, progress=False, group_by="ticker", threads=4, actions=True)
out = {}
for t in T:
    x = d[t].dropna(subset=["Close"]).copy()
    x = x[x.index < "2026-11-25"]          # today's bar is not finished
    out[t] = x
    print(f"{t:6s} {x.index[0].date()} -> {x.index[-1].date()} n={len(x)} splits={int((x['Stock Splits']!=0).sum())} adj/close first={x['Adj Close'].iloc[0]/x['Close'].iloc[0]:.3f}")
pickle.dump(out, open("data/px.pkl","wb"))
