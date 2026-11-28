"""Audit of qc/quad_ensemble_v3.py (decision moved to before the open) against v2 and against live-trading faults, on the stand-in API."""
import sys, pickle, warnings; warnings.filterwarnings("ignore"); sys.argv = ["x", "none"]
import run_v3 as R, engine as E, numpy as np, pandas as pd
V = R.v3; CAL = E.CAL; nxt = dict(zip(CAL[:-1], CAL[1:]))
# 1. same decisions as v2, one session later on the clock (same closes, same opens)
v2 = pickle.load(open("/home/claude/quad/out/v2_default_full.pkl", "rb")); v3 = pickle.load(open("/home/claude/quad/out/v3_default.pkl", "rb"))
a = pd.DataFrame(v2["order_log"], columns=["day", "sym", "qty"]); a["fill"] = pd.to_datetime(a.day).map(nxt)
b = pd.DataFrame(v3["order_log"], columns=["day", "sym", "qty"]); b["fill"] = pd.to_datetime(b.day)
A, B = set(a.fill.dropna()), set(b.fill)
print("1. sessions with fills: v2 %d, v3 %d, in common %d | v2 only %s | v3 only %s" % (len(A), len(B), len(A & B), [str(x.date()) for x in sorted(A - B)][:5], [str(x.date()) for x in sorted(B - A)][:5]))
m = pd.concat([a.groupby(["fill", "sym"]).qty.sum(), b.groupby(["fill", "sym"]).qty.sum()], axis=1, keys=["v2", "v3"]); both = m.dropna()
print("   order lines in both %d of v2 %d / v3 %d; same direction %.1f%%; same quantity %.1f%%; within 1 share %.1f%%" % (len(both), m.v2.notna().sum(), m.v3.notna().sum(), (np.sign(both.v2) == np.sign(both.v3)).mean() * 100, (both.v2 == both.v3).mean() * 100, ((both.v2 - both.v3).abs() <= 1).mean() * 100))
e2, e3 = v2["e"], v3["e"]; j = pd.concat([e2.pct_change(), e3.pct_change()], axis=1).dropna().iloc[3:]
print("   daily returns v2 vs v3: correlation %.5f, largest gap %.3f%%; final NAV %.2f vs %.2f" % (j.corr().iloc[0, 1], (j.iloc[:, 0] - j.iloc[:, 1]).abs().max() * 100, e2.iloc[-1], e3.iloc[-1]))
W = (2026, 8, 3); base, sb, ab = R.go("base", start=W)
# 2. bar stamps
e, s, a_ = R.go("midnight", start=W, midnight=True); print("2. bars stamped at midnight: NAV %.2f vs %.2f, orders %d vs %d" % (e.iloc[-1], base.iloc[-1], a_.orders, ab.orders))
# 3. live: data late at 09:00 on ten days, fine at 09:20
late = tuple(base.index[5:60:6]); e, s, a_ = R.go("late first", start=W, attrs=dict(LATE_FIRST_TRY=late, live_mode=True))
print("3. history a day short at the first try on %d mornings (live): NAV %.2f vs %.2f; SKIPPED lines %d; orders %d vs %d" % (len(late), e.iloc[-1], base.iloc[-1], sum(l.startswith("SKIPPED") for l in a_.logs), a_.orders, ab.orders))
# 4. live: data late all morning on three days -> those days are sat out, record rebuilt, no crash
late = tuple(base.index[[10, 30, 50]]); e, s, a_ = R.go("late all", start=W, attrs=dict(LATE_ALL_DAY=late, live_mode=True))
print("4. history short all morning on 3 days (live): NAV %.2f vs %.2f; SKIPPED lines %d; throttle record %d entries ending %s (last bar %s)" % (e.iloc[-1], base.iloc[-1], sum(l.startswith("SKIPPED") for l in a_.logs), len(a_._shadow), a_._shadow_day.date(), base.index[-2].date()))
ref = ab._shadow; print("   throttle record equals the uninterrupted run's: max diff %.1e" % np.max(np.abs(np.array(ref) - np.array(a_._shadow))))
# 5. backtest: stale history stops the run
try:
    R.go("stale", start=W, attrs=dict(LATE_ALL_DAY=(base.index[3],))); print("5. FAIL: stale history not detected")
except Exception as ex: print("5. stale history stops a backtest:", str(ex)[:95])
# 6. outage: algorithm down for 4 sessions, then restarted state continues
down = tuple(base.index[20:24]); e, s, a_ = R.go("down", start=W, attrs=dict(DOWN_ON=down, live_mode=True))
print("6. down for 4 sessions: NAV %.2f vs %.2f; throttle record max diff vs uninterrupted %.1e; changes %d vs %d" % (e.iloc[-1], base.iloc[-1], np.max(np.abs(np.array(ref) - np.array(a_._shadow))), a_._trade_count, ab._trade_count))
# 7. first morning after a deployment: securities have no price yet -> sized from raw history
e, s, a_ = R.go("noprice", start=W, attrs=dict(NO_PRICE_ON=(base.index[0],)))
o1 = [(t, q) for d_, t, q in a_.order_log if d_ == base.index[0]]; o0 = [(t, q) for d_, t, q in ab.order_log if d_ == base.index[0]]
print("7. no prices on the first morning: first-day orders identical to normal: %s (%d orders); NAV %.2f vs %.2f" % (o1 == o0, len(o1), e.iloc[-1], base.iloc[-1]))
# 8. a reverse split overnight while holding the fund, and an order in it that morning
import AlgorithmImports as F
sp = F.SPLIT.loc["2020-01-01":]; ev = [(d_, t) for t in sp.columns for d_ in sp.index[sp[t] != 1.0] if t in V.Tetrad.TICKERS]
log3 = pd.DataFrame(v3["order_log"], columns=["day", "sym", "qty"]); hit = [(d_, t) for d_, t in ev if ((log3.day == d_) & (log3.sym == t)).any()]
print("8. split days in 2020-26 across the funds: %d; of those with an order in that fund the same morning: %d %s" % (len(ev), len(hit), [(str(d_.date()), t, float(sp.loc[d_, t])) for d_, t in hit][:4]))
for d_, t in hit[:3]:
    q = int(log3[(log3.day == d_) & (log3.sym == t)].qty.sum()); px_before = F.RAWC[t].loc[CAL[CAL.get_loc(d_) - 1]]; px_open = F.RAWO[t].loc[d_]
    print("   %s %s: order %d shares, prior raw close %.2f, open %.2f, order value $%.0f (account about $%.0f)" % (d_.date(), t, q, px_before, px_open, abs(q) * px_open, e3.loc[d_]))
