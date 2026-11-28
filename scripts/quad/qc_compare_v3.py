"""Compare the QuantConnect backtest of quad_ensemble_v3.py with the stand-in run of the same file, and with QuantConnect's run of v2.
usage: python3 qc_compare_v3.py <v3 result.json> [<v2 result.json>]"""
import sys, pickle, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/quad"); sys.path.insert(0, "/home/claude/quad/harness3")
import numpy as np, pandas as pd
from engine import stats, years, CAL
import AlgorithmImports as F
def curve(d):
    vals = d["charts"]["Strategy Equity"]["series"]["Equity"]["values"]
    ts = pd.to_datetime([v[0] for v in vals], unit="s", utc=True).tz_convert("America/New_York"); s = pd.Series([v[-1] for v in vals], index=ts, dtype=float)
    x = s[ts.strftime("%H:%M") == "00:00"]; q = pd.Series(x.values, index=x.index.normalize().tz_localize(None) - pd.Timedelta(days=1)); q = q[~q.index.duplicated(keep="last")]
    return q[q.index.dayofweek < 5]
d = json.load(open(sys.argv[1]))
print("QuantConnect's own statistics:", {k: d["statistics"][k] for k in ["Compounding Annual Return", "Drawdown", "End Equity", "Sharpe Ratio", "Total Orders", "Total Fees", "Beta"]})
print("state:", {k: d["state"][k] for k in ["Status", "RuntimeError", "LogCount", "OrderCount", "Name"]}, "| end date", d["algorithmConfiguration"]["endDate"][:10])
q = curve(d); H = pickle.load(open("/home/claude/quad/out/v3_default.pkl", "rb")); h = H["e"]; qq = q.reindex(h.index).dropna(); hh = h.loc[qq.index]
keys = ("cagr", "vol", "sharpe", "maxdd", "worst_day", "ulcer")
print("common days:", len(qq), qq.index[0].date(), "->", qq.index[-1].date())
print("QC  :", {k: round(float(v), 2) for k, v in stats(qq).items() if k in keys}, "final %.2f" % qq.iloc[-1], years(qq))
print("mine:", {k: round(float(v), 2) for k, v in stats(hh).items() if k in keys}, "final %.2f" % hh.iloc[-1], years(hh))
j = pd.concat([qq.pct_change(), hh.pct_change()], axis=1, keys=["qc", "me"]).dropna(); g = j.qc - j.me; ratio = qq / hh
print("daily return corr %.4f | mean abs gap %.3f%% | largest %.2f%% on %s | equity ratio QC/mine %.4f..%.4f" % (j.corr().iloc[0, 1], g.abs().mean() * 100, g.abs().max() * 100, g.abs().idxmax().date(), ratio.min(), ratio.max()))
ddq = qq / qq.cummax() - 1; ddh = hh / hh.cummax() - 1; print("worst drop: QC %s %.2f%% | mine %s %.2f%%" % (ddq.idxmin().date(), ddq.min() * 100, ddh.idxmin().date(), ddh.min() * 100))
rows = [dict(id=int(k), sym=o["symbol"]["value"], px=o["price"], qty=o["quantity"], status=o["status"], type=o["type"], created=pd.Timestamp(o["createdTime"]).tz_convert("America/New_York"),
             filled=(pd.Timestamp(o["lastFillTime"]).tz_convert("America/New_York") if o.get("lastFillTime") else pd.NaT)) for k, o in d["orders"].items()]
df = pd.DataFrame(rows); df["cday"] = df.created.dt.normalize().dt.tz_localize(None); f = df[df.status == 3].copy(); f["fday"] = pd.to_datetime(f.filled).dt.tz_localize(None).dt.normalize()
print("orders %d (types %s; 4 = market on open) | filled %d | open at the end %d | invalid %d | cancelled %d" % (len(df), sorted(int(x) for x in df.type.unique()), len(f), (df.status == 1).sum(), (df.status == 7).sum(), (df.status == 5).sum()))
print("time of day orders were placed:", df.created.dt.strftime("%H:%M").value_counts().to_dict(), "| filled:", pd.to_datetime(f.filled).dt.strftime("%H:%M").value_counts().head(4).to_dict())
print("POINT 1  fills on the SAME day as the order (that morning's open): %d of %d" % ((f.fday == f.cday).sum(), len(f)))
late = f[f.fday != f.cday]
if len(late): print(late[["id", "sym", "qty", "created", "filled"]].head(10).to_string())
f["my_open"] = [F.RAWO[s_].get(d_, np.nan) for s_, d_ in zip(f.sym, f.fday)]; rel = (f.px / f.my_open - 1).abs()
print("   fill price vs Yahoo raw open that day: median gap %.2f bp, within 0.5%%: %.1f%%, largest %.2f%%" % (rel.median() * 1e4, (rel < 0.005).mean() * 100, rel.max() * 100))
mo = pd.DataFrame(H["order_log"], columns=["day", "sym", "qty"]); mo["day"] = pd.to_datetime(mo.day)
A, B = set(mo.day), set(df.cday); print("days with orders: QC %d, mine %d, both %d | QC only %s | mine only %s" % (len(B), len(A), len(A & B), [str(x.date()) for x in sorted(B - A)][:8], [str(x.date()) for x in sorted(A - B)][:8]))
m1 = mo.groupby(["day", "sym"]).qty.sum(); q1 = df.groupby(["cday", "sym"]).qty.sum(); q1.index.names = ["day", "sym"]; both = pd.concat([m1, q1], axis=1, keys=["me", "qc"]).dropna()
print("order lines in both: %d (QC %d, mine %d); same direction %.1f%%; same quantity %.1f%%; within 1 share %.1f%%" % (len(both), q1.size, m1.size, (np.sign(both.me) == np.sign(both.qc)).mean() * 100, (both.me == both.qc).mean() * 100, ((both.me - both.qc).abs() <= 1).mean() * 100))
sp = F.SPLIT.loc["2020-01-01":]; ev = [(d_, t) for t in sp.columns for d_ in sp.index[sp[t] != 1.0]]
print("POINT 2  orders placed on a morning when that fund split overnight:")
n = 0
for d_, t in sorted(ev):
    x = df[(df.cday == d_) & (df.sym == t)]
    if len(x):
        n += 1; mine = m1.get((d_, t), np.nan); prev = CAL[CAL.get_loc(d_) - 1]
        print("   %s %-5s split %.3g: QC ordered %d at $%.2f (value $%.0f) | stand-in ordered %s | prior raw close $%.2f, account $%.0f" % (d_.date(), t, sp.loc[d_, t], x.qty.sum(), x.px.iloc[0], abs(x.qty.sum()) * x.px.iloc[0], "n/a" if np.isnan(mine) else int(mine), F.RAWC[t].loc[prev], qq.get(d_, np.nan)))
print("   split mornings with an order in the split fund:", n)
# holdings through each split: running position from fills must never go negative for funds without splits
for s_ in ["BIL", "SVIX", "QQQ", "BSV", "TLT", "BTAL", "SPXL", "QLD"]:
    z = f[f.sym == s_].sort_values("filled").qty.cumsum()
    if len(z): print("   %s lowest running position %d" % (s_, z.min()), end=" |")
print()
u = f[(f.sym == "UVXY") & (f.fday < "2021-01-01")]; print("UVXY fills in 2020: %d at $%.2f to $%.2f" % (len(u), u.px.min(), u.px.max()), "| fees: QC %s vs mine $%.0f" % (d["statistics"]["Total Fees"], H["fees"]))
if len(sys.argv) > 2:
    d2 = json.load(open(sys.argv[2])); q2 = curve(d2); c = q.index.intersection(q2.index); a, b = q.loc[c], q2.loc[c]; jj = pd.concat([a.pct_change(), b.pct_change()], axis=1).dropna().iloc[2:]
    print("v3 on QC vs v2 on QC: %d days, daily-return corr %.5f, largest daily gap %.2f%%, end %.2f vs %.2f; years v3 %s | v2 %s" % (len(c), jj.corr().iloc[0, 1], (jj.iloc[:, 0] - jj.iloc[:, 1]).abs().max() * 100, a.iloc[-1], b.iloc[-1], years(a), years(b)))
    print("   QC stats v2:", {k: d2["statistics"][k] for k in ["Compounding Annual Return", "Drawdown", "End Equity", "Total Orders"]})
