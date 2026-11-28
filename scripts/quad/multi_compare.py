"""How several QuantConnect backtests move together. usage: python3 multi_compare.py name=path.json name=path.json ..."""
import json, sys, itertools
import numpy as np, pandas as pd
pd.set_option("display.width", 250)
def curve(path, key="Strategy Equity", ser="Equity"):
    d = json.load(open(path)); vals = d["charts"][key]["series"][ser]["values"]
    ts = pd.to_datetime([v[0] for v in vals], unit="s", utc=True).tz_convert("America/New_York"); s = pd.Series([v[-1] for v in vals], index=ts, dtype=float)
    x = s[ts.strftime("%H:%M") == "00:00"]                       # midnight points carry the previous day's close
    q = pd.Series(x.values, index=x.index.normalize().tz_localize(None) - pd.Timedelta(days=1)); q = q[~q.index.duplicated(keep="last")]
    return q[q.index.dayofweek < 5]
def st(e):
    r = e.pct_change().dropna(); yrs = (e.index[-1] - e.index[0]).days / 365.25; dd = e / e.cummax() - 1
    return dict(ret=((e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1) * 100, vol=r.std() * 252 ** .5 * 100, sharpe=r.mean() / r.std() * 252 ** .5, maxdd=dd.min() * 100, worst_day=r.min() * 100, worst_month=e.resample("ME").last().pct_change().min() * 100)
def yrs(e):
    y = e.groupby(e.index.year).last(); out = ((y / y.shift(1).fillna(e.iloc[0]) - 1) * 100).round(0).astype(int).to_dict(); return {k: v for k, v in out.items() if k >= e.index[5].year}
items = [a.split("=", 1) for a in sys.argv[1:]]; names = [n for n, _ in items]
E = {n: curve(p) for n, p in items}; bench = curve(items[0][1], "Benchmark", "Benchmark")
idx = bench.index
for n in names: idx = idx.intersection(E[n].index)
bench = bench.loc[idx]; keep = bench.pct_change().fillna(1) != 0; keep.iloc[0] = True; idx = idx[keep.values]
E = {n: E[n].loc[idx] for n in names}; bench = bench.loc[idx]; R = pd.DataFrame({n: E[n].pct_change() for n in names}).dropna(); R["SPY"] = bench.pct_change()
print("overlap:", idx[0].date(), "->", idx[-1].date(), len(idx), "days")
for n in names + ["SPY"]:
    e = E[n] if n != "SPY" else bench; print("  %-18s" % n, {k: round(float(v), 1) for k, v in st(e).items()}, yrs(e))
print("\ndaily correlation:\n", R.corr().round(2).to_string())
M = pd.DataFrame({n: (E[n] if n != "SPY" else bench).resample("ME").last().pct_change() for n in names + ["SPY"]}).dropna(); print("monthly correlation:\n", M.corr().round(2).to_string())
print("\naverage return of each (columns) on the 30 worst days of the one in the row; normal day:", (R.mean() * 100).round(2).to_dict())
rows = {}
for n in names + ["SPY"]:
    w = R[n].nsmallest(30).index; rows[n] = (R.loc[w].mean() * 100).round(2)
print(pd.DataFrame(rows).T.to_string())
DD = pd.DataFrame({n: E[n] / E[n].cummax() - 1 for n in names})
print("\nworst drop of each, and where the others stood that day:")
for n in names: t = DD[n].idxmin(); print("  %-12s %s  %s" % (n, t.date(), (DD.loc[t] * 100).round(1).to_dict()))
print("share of days more than 5%% under water:", ((DD < -.05).mean() * 100).round(0).to_dict(), "| all at once: %.0f%%" % ((DD < -.05).all(axis=1).mean() * 100))
print("months all down together: %d of %d; months at least one up: %d" % ((M[names] < 0).all(axis=1).sum(), len(M), (M[names] >= 0).any(axis=1).sum()))
def mix(w):
    eq = []; v = np.array(w, float); last = None
    for t, row in R[names].iterrows():
        m = (t.year, t.month)
        if m != last: v = v.sum() * np.array(w, float) / sum(w); last = m
        v = v * (1 + row.values); eq.append(v.sum())
    return pd.Series(eq, index=R.index)
print("\nmixes, re-set monthly:")
combos = [[1 / len(names)] * len(names)] + [[1.0 if i == j else 0.0 for i in range(len(names))] for j in range(len(names))]
for a, b in itertools.combinations(range(len(names)), 2):
    w = [0.0] * len(names); w[a] = w[b] = 0.5; combos.append(w)
iv = 1 / R[names].std(); combos.append(list((iv / iv.sum()).values))
for w in combos:
    e = mix(w); s = st(e); lab = " + ".join("%.0f%% %s" % (x * 100, n) for x, n in zip(w, names) if x > 0)
    print("  %-52s %5.1f%% a year, worst drop %5.1f%%, Sharpe %.2f, worst day %.1f%%, worst month %.1f%% | %s" % (lab, s["ret"], s["maxdd"], s["sharpe"], s["worst_day"], s["worst_month"], yrs(e)))
