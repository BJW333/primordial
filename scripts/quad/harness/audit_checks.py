"""Audit of qc/quad_ensemble_v2.py before the first QuantConnect run (2026-11-25). Logic checks, then end-to-end checks on the stand-in API."""
import sys, time, warnings, random; warnings.filterwarnings("ignore"); sys.argv = ["x", "none"]
import run_v2 as R, engine as E, numpy as np, pandas as pd
from s5 import REG
V = R.v2
S = E.Signals("2020-01-01"); SL = S.all()
Cc = S.C.drop(columns=["^VIX", "GLD"]); Oo = E.ADJO.loc[S.idx].drop(columns=["^VIX", "GLD"]); L = V.QuadLogic(Cc, Oo)
dec = lambda L_, i: dict(T10=L_.t10(i), T11=L_.t11(i), S2=L_.s2(i), S3=L_.s3(i))
print("1. sleeve decisions identical to the test engine, 2020-26:", sum(dec(L, S.first + j) == sl for j, sl in enumerate(SL)), "of", len(SL))
S13 = E.Signals("2013-01-01", "2019-12-31"); SL13 = S13.all(); L13 = V.QuadLogic(S13.C.drop(columns=["^VIX", "GLD"]), E.ADJO.loc[S13.idx].drop(columns=["^VIX", "GLD"]))
print("   2013-19:", sum(dec(L13, S13.first + j) == sl for j, sl in enumerate(SL13)), "of", len(SL13))
random.seed(1); ok = 0; ks = random.sample(range(len(SL)), 250)
for j in ks:
    i = S.first + j; lo = max(0, i - 422); Lw = V.QuadLogic(Cc.iloc[lo:i + 1], Oo.iloc[lo:i + 1]); ok += dec(Lw, Lw.n - 1) == SL[j]
print("   with the 423-bar window v2 sees each day:", ok, "of 250 sampled days")
c = Cc["TQQQ"]; d = c.diff(); ref = 100 - 100 / (1 + d.clip(lower=0).ewm(alpha=1 / 10, adjust=False).mean() / (-d).clip(lower=0).ewm(alpha=1 / 10, adjust=False).mean())
print("2. RSI(10) TQQQ vs an independent calculation, max abs diff after 300 bars: %.4f; SMA(200) SPY: %.6f" % (np.nanmax(np.abs(L.rsi("TQQQ", 10)[300:] - ref.values[300:])), np.nanmax(np.abs(L.sma("SPY", 200)[250:] - Cc["SPY"].rolling(200).mean().values[250:]))))
C2 = Cc.copy(); O2 = Oo.copy()
for t in C2: f = random.Random(t).uniform(0.001, 5000); C2[t] *= f; O2[t] *= f
L2 = V.QuadLogic(C2, O2); rng = range(S.first, len(Cc))
print("3. decisions unchanged when every price series is rescaled:", sum(L.ensemble(i) == L2.ensemble(i) for i in rng), "of", len(rng), "| throttle record max diff %.1e" % np.max(np.abs(np.array(L.shadow_returns(300)) - np.array(L2.shadow_returns(300)))))
w = L.ensemble(len(Cc) - 1); print("4. largest total book weight: %.4f | scaled book total %.4f vs %.4f" % (max(sum(L.ensemble(i).values()) for i in rng), sum(V.QuadLogic.scaled(w, 0.1225, "BIL").values()), sum(w.values())))
spy = E.ADJC["SPY"]; me = set(E.CAL[[i for i in range(len(E.CAL) - 1) if E.CAL[i].month != E.CAL[i + 1].month]]); bad = []
for dd in E.CAL[E.CAL >= "2013-01-01"]:
    if V.QuadLogic.regime_scale(spy.loc[:dd].iloc[-1600:], dd in me) != float(REG.loc[dd]): bad.append(dd)
print("5. REGIME dial differs from the tested series on %d days, all in %s..%s (the test divided by 60 with 59 readings; v2 is right); 2020-26: %d" % (len(bad), bad[0].date() if bad else "-", bad[-1].date() if bad else "-", sum(b >= pd.Timestamp("2020-01-01") for b in bad)))
print("6. drawdown([-10%%,-10%%]) = %.3f; throttle at -14/-16/-31%%: %s" % (V.QuadLogic.drawdown([-0.1, -0.1]), [V.QuadLogic.throttle_scale(x) for x in (-0.14, -0.16, -0.31)]))
e1, s1, a1 = R.go("16:00", start=(2026, 8, 3)); e2, s2, a2 = R.go("midnight", start=(2026, 8, 3), midnight=True)
print("7. Aug-Nov 2026 end to end: NAV %.2f (bars stamped 16:00) vs %.2f (midnight); changes %d vs %d; orders %d vs %d; throttle record %d / %d entries" % (e1.iloc[-1], e2.iloc[-1], a1._trade_count, a2._trade_count, a1.orders, a2.orders, len(a1._shadow), len(a2._shadow)))
print("   " + "\n   ".join(a1.logs[:3]))
byday = {}; bad = 0
for d_, t_, q in a1.order_log: byday.setdefault(d_, []).append(q)
for qs in byday.values():
    seen = False
    for q in qs:
        if q > 0: seen = True
        elif seen: bad += 1
print("8. order batches with a sell after a buy:", bad, "of", len(byday))
try:
    a = type("A", (V.QuadEnsembleV2,), {})(); a.HISTORY_LAGS = True; o = a.initialize
    def init(): o(); a.set_start_date(2026, 10, 1)
    a.initialize = init; a.run(); print("9. FAIL: stale history not detected")
except Exception as ex: print("9. stale history stops the run:", str(ex)[:90])
for lab, kw in [("PARK=None", dict(PARK=None)), ("dials off, SIZE 1", dict(SIZE=1.0, USE_REGIME=False, USE_THROTTLE=False, PARK=None)), ("PARK='GLD' (not in list)", dict(PARK="GLD"))]:
    e, s, a = R.go(lab, start=(2026, 9, 1), **kw); print("10. %-26s runs: NAV %.2f, changes %d" % (lab, e.iloc[-1], a._trade_count))
a = type("A", (V.QuadEnsembleV2,), {})(); o2 = a.initialize
def init2(): o2(); a.set_start_date(2026, 11, 2)
a.initialize = init2; orig = a.history; dropped = [0]
def holey(symbols, n, res, data_normalization_mode=None):
    df = orig(symbols, n, res, data_normalization_mode=data_normalization_mode)
    if not isinstance(symbols, list): return df
    last = df.index.get_level_values(1).max(); drop = [ix for ix in df.index if ix[1] == last and ix[0].value in ("VOX", "IOO", "BTAL")]; dropped[0] += len(drop)
    return df.drop(index=drop)
a.history = holey; e = a.run()
b = type("B", (V.QuadEnsembleV2,), {})(); ob = b.initialize
def initb(): ob(); b.set_start_date(2026, 11, 2)
b.initialize = initb; eb = b.run()
print("11. three thin funds missing their latest bar every day (%d bars removed): changes %d vs %d normal; NAV %.2f vs %.2f" % (dropped[0], a._trade_count, b._trade_count, e.iloc[-1], eb.iloc[-1]))
