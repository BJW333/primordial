"""Compare a QuantConnect backtest result file (json downloaded from the backtest page) with the stand-in run of the same v2 file.
usage: python3 qc_compare.py <result.json>   (needs out/v2_default_full.pkl from harness/dump_default.py)"""
import sys, pickle, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/quad"); sys.path.insert(0, "/home/claude/quad/harness")
import numpy as np, pandas as pd
from engine import stats, years, CAL
import AlgorithmImports as F
d = json.load(open(sys.argv[1]))
print("QuantConnect's own statistics:", {k: d["statistics"][k] for k in ["Compounding Annual Return", "Drawdown", "End Equity", "Sharpe Ratio", "Total Orders", "Total Fees", "Beta", "Estimated Strategy Capacity", "Lowest Capacity Asset"]})
print("state:", {k: d["state"][k] for k in ["Status", "RuntimeError", "LogCount", "OrderCount", "Name"]})
vals = d["charts"]["Strategy Equity"]["series"]["Equity"]["values"]
ts = pd.to_datetime([v[0] for v in vals], unit="s", utc=True).tz_convert("America/New_York"); s = pd.Series([v[-1] for v in vals], index=ts, dtype=float)
x = s[ts.strftime("%H:%M") == "00:00"]          # the chart's midnight points carry the previous close
q = pd.Series(x.values, index=x.index.normalize().tz_localize(None) - pd.Timedelta(days=1)); q = q[~q.index.duplicated(keep="last")]
H = pickle.load(open("/home/claude/quad/out/v2_default_full.pkl", "rb")); h = H["e"]; q = q.reindex(h.index).dropna(); hh = h.loc[q.index]
keys = ("cagr", "vol", "sharpe", "maxdd", "worst_day", "ulcer")
print("common days:", len(q), q.index[0].date(), "->", q.index[-1].date())
print("QC  :", {k: round(float(v), 2) for k, v in stats(q).items() if k in keys}, "final %.2f" % q.iloc[-1], years(q))
print("mine:", {k: round(float(v), 2) for k, v in stats(hh).items() if k in keys}, "final %.2f" % hh.iloc[-1], years(hh))
j = pd.concat([q.pct_change(), hh.pct_change()], axis=1, keys=["qc", "me"]).dropna(); g = j.qc - j.me; ratio = q / hh
print("daily return corr %.4f | mean abs gap %.3f%% | largest %.2f%% | equity ratio QC/mine %.4f..%.4f" % (j.corr().iloc[0, 1], g.abs().mean() * 100, g.abs().max() * 100, ratio.min(), ratio.max()))
ddq = q / q.cummax() - 1; ddh = hh / hh.cummax() - 1; print("worst drop: QC %s %.2f%% | mine %s %.2f%%" % (ddq.idxmin().date(), ddq.min() * 100, ddh.idxmin().date(), ddh.min() * 100))
bil = F.E.ADJC["BIL"].loc[q.index].pct_change(); r = q.pct_change(); ex = (r - bil).dropna()
print("Sharpe of the QC curve on trading days: %.2f above T-bills, %.2f at a zero rate (QC reports %s: it deducts the rate and samples weekends)" % (ex.mean() / ex.std() * 252 ** .5, r.mean() / r.std() * 252 ** .5, d["statistics"]["Sharpe Ratio"]))
rows = [dict(id=int(k), sym=o["symbol"]["value"], px=o["price"], qty=o["quantity"], status=o["status"], type=o["type"], created=pd.Timestamp(o["createdTime"]).tz_convert("America/New_York"),
             filled=(pd.Timestamp(o["lastFillTime"]).tz_convert("America/New_York") if o.get("lastFillTime") else pd.NaT)) for k, o in d["orders"].items()]
df = pd.DataFrame(rows); df["cday"] = df.created.dt.normalize().dt.tz_localize(None); f = df[df.status == 3].copy(); f["fday"] = pd.to_datetime(f.filled).dt.tz_localize(None).dt.normalize()
print("orders %d (type %s; 4 = market on open) | filled %d | open at the end %d | invalid or cancelled %d" % (len(df), sorted(df.type.unique()), len(f), (df.status == 1).sum(), df.status.isin([5, 7]).sum()))
nxt = dict(zip(CAL[:-1], CAL[1:])); print("fills dated the next trading day: %d of %d" % ((f.fday == f.cday.map(nxt)).sum(), len(f)))
f["my_open"] = [F.RAWO[s_].get(d_, np.nan) for s_, d_ in zip(f.sym, f.fday)]; rel = (f.px / f.my_open - 1).abs()
print("fill price vs Yahoo raw open: median gap %.2f bp, 95th pct %.1f bp, within 0.5%%: %.1f%%, largest %.2f%%" % (rel.median() * 1e4, rel.quantile(.95) * 1e4, (rel < 0.005).mean() * 100, rel.max() * 100))
u = f[(f.sym == "UVXY") & (f.fday < "2021-01-01")]; print("UVXY fills in 2020: %d, at $%.2f to $%.2f a share" % (len(u), u.px.min(), u.px.max()))
A = set(pd.Timestamp(d_) for d_, _, _ in H["order_log"]); B = set(df.cday)
print("days with orders: QC %d, mine %d, both %d | QC only %s | mine only %s" % (len(B), len(A), len(A & B), [str(x.date()) for x in sorted(B - A)], [str(x.date()) for x in sorted(A - B)]))
mo = pd.DataFrame(H["order_log"], columns=["day", "sym", "qty"]); mo["day"] = pd.to_datetime(mo.day)
m1 = mo.groupby(["day", "sym"]).qty.sum(); q1 = df.groupby(["cday", "sym"]).qty.sum(); q1.index.names = ["day", "sym"]; both = pd.concat([m1, q1], axis=1, keys=["me", "qc"]).dropna()
print("order lines in both: %d (QC %d, mine %d); same direction %.1f%%; quantity within 1 share %.1f%%" % (len(both), q1.size, m1.size, (np.sign(both.me) == np.sign(both.qc)).mean() * 100, ((both.me - both.qc).abs() <= 1).mean() * 100))
for s_ in ["BIL", "SVIX", "QQQ", "BSV", "TLT", "BTAL", "SPXL", "QLD"]:
    z = f[f.sym == s_].sort_values("filled").qty.cumsum()
    if len(z): print("   %s (no split in the window): lowest running position %d" % (s_, z.min()))
print("fees: QC %s vs mine $%.0f" % (d["statistics"]["Total Fees"], H["fees"]))
