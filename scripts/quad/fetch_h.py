import yfinance as yf, pandas as pd, pickle
T = ["TQQQ","TECL","SOXL","SQQQ","UVXY","SVIX","SVXY","XLK","KMLM","TLT","QQQE","VTV","VOX","VOOG","VOOV","XLP","XLY","FAS",
     "SPXL","LABU","SPY","IOO","XLF","TECS","SOXS","QQQ","PSQ","QLD","BTAL","BIL","AGG","SH","BND","IEF","BSV","SMH","UVIX"]
d = yf.download(T, period="730d", interval="1h", auto_adjust=False, progress=False, group_by="ticker", threads=4, prepost=False)
out = {}
for t in T:
    x = d[t].dropna(subset=["Close"]); x.index = x.index.tz_convert("America/New_York"); out[t] = x
    g = x.groupby(x.index.date)
print(len(out), out["SPY"].index[0], out["SPY"].index[-1], "bars/day:", out["SPY"].groupby(out["SPY"].index.date).size().value_counts().to_dict())
print(out["SPY"].loc["2026-11-20"][["Open","Close"]].round(2).to_string())
print({t: int(out[t].groupby(out[t].index.date).ngroups) for t in ["SPY","KMLM","IOO","QQQE","BTAL","UVIX"]})
pickle.dump(out, open("data/hourly.pkl","wb"))
