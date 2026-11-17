"""
signal_bench6_notes.py -- a second look at batch 6's 46 KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. Dips: is each pass anything beyond the known dip bounce, and
does it survive being bought at the next open. Coin trends: against simply holding, a day late, since
2022, and how alike they are. Patterns: the two that passed.

  python3.10 scripts/signal_bench6_notes.py [dips coinfall trends patterns]
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench6 as b6  # noqa: E402

DIPS = [351, 352, 353, 354, 355, 357, 363, 364, 365, 366, 367, 368, 369, 370, 372, 373, 374, 377, 378, 379, 380, 384, 385, 386, 387, 389, 390, 392, 393, 394, 395]
TRENDS = [407, 408, 409, 410, 411, 413, 418, 419, 421, 425, 426, 427]


def parts(sid, shift=0):
    G, P = b6.panel(sid)
    if shift:
        P = P.shift(shift)
    R, Day = b5.returns(G), b5.returns(G, True)
    On = b5.each(G, lambda d: d.o / d.c.shift(1) - 1).reindex(G["idx"])
    ok = (P.notna().all(1) & R.notna().all(1) & On.notna().all(1)).values
    return G, P.values[ok].astype(float), R.values[ok], On.values[ok], Day.values[ok], G["idx"][ok]


def sig(P, R, cost, ix, ann=252, On=None, Day=None):
    pm = P.mean(0)

    def net(p, cm):
        if On is None:
            return (p * R - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)
        return (np.r_[p[:1], p[:-1]] * On + p * Day - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(P if rng is None else np.roll(P, int(rng.integers(60, len(P) - 60)), axis=0), cm), (pm * R).mean(1)
    return dict(id=0, name="", kind="edge", ann=ann, index=ix, run=run, note="", info=None, n_act=len(ix))


def thirds(x, b, ix, ann=252):
    n = len(x) // 3
    return " / ".join(f"{sb.score('edge', x[a:e], b[a:e], ann):+.2f}" for a, e in ((0, n), (n, 2 * n), (2 * n, len(x))))


def dips():
    print("  DIPS THAT PASSED (31 on funds and stocks; the coin one is below)")
    print("    For each: score; by third of its history; BOUGHT AT THE NEXT OPEN (score, luck p); next-day return on its days against other days")
    for sid in DIPS:
        G, P, R, On, Day, ix = parts(sid)
        x, b = sig(P, R, G["cost"], ix)["run"](1.0, None)
        j = sb.judge(sig(P, R, G["cost"], ix, On=On, Day=Day), 500)
        inn = P > 0.5
        print(f"    #{sid} {b6.SPECS[sid][0]:34s} {b6.SPECS[sid][1]:5s} {sb.score('edge', x, b, 252):+.2f}; thirds {thirds(x, b, ix)};"
              f" next open {j['T']:+.2f} (halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, p {j['p']:.3f}); {R[inn].mean() * 100:+.2f}% against {R[~inn].mean() * 100:+.2f}%")
    for g, sid in (("WORLD", 385), ("SECT", 377), ("STK", 392)):
        G, P, R, On, Day, ix = parts(sid)
        per = sorted(((R[:, k][P[:, k] > 0.5].mean() - R[:, k][P[:, k] < 0.5].mean()) * 100, s) for k, s in enumerate(G["names"]))
        print(f"    #{sid} gap by member (% next day on its days minus other days): " + ", ".join(f"{s} {v:+.2f}" for v, s in per[::-1]))
    # market-wide or the laggard?
    print("    MARKET DIP OR LAGGARD? scores from the log: sector fell with the S&P +0.26 (#384) against sector fell while the S&P rose -0.08 (#383);"
          " large stock fell while the S&P rose -0.81 (#398); coin fell while Bitcoin rose -0.96 (#405). The bounce belongs to the market's fall, not to the one that lagged.")
    G, P, R, On, Day, ix = parts(385)
    x = sig(P, R, G["cost"], ix)["run"](1.0, None)[0]
    xo = sig(P, R, G["cost"], ix, On=On, Day=Day)["run"](1.0, None)[0]
    spy = b5.bars("SPY").c.pct_change().reindex(ix).values
    st = sb.steady_daily()
    eq = np.cumprod(1 + x)
    print(f"    #385 weak close on 11 foreign stock funds, held alone: in {P.mean():.0%} of days, {x.mean() * 252 * 100:+.1f}% a year after costs, Sharpe {sb.sh(x, 252):.2f},"
          f" worst drop {(eq / np.maximum.accumulate(eq) - 1).min() * 100:.0f}%; bought at the next open {xo.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(xo, 252):.2f};"
          f" correlation with the S&P fund's same-day return {np.corrcoef(x, np.nan_to_num(spy))[0, 1]:+.2f}"
          + (f", with CHIMERA's picker {pd.concat([pd.Series(x, ix), st], axis=1).dropna().corr().iloc[0, 1]:+.2f}" if st is not None else ""))
    yr = pd.Series(x, ix).groupby(ix.year).sum()
    print(f"        positive in {(yr > 0).sum()} of {len(yr)} years; last five: " + ", ".join(f"{y} {v * 100:+.1f}%" for y, v in yr.tail(5).items()))


def coinfall():
    print("  #401 A COIN THE DAY AFTER IT FALLS 8%+ (8 coins, 2020-2026)")
    G, P, R, On, Day, ix = parts(401)
    x, b = sig(P, R, G["cost"], ix, ann=365)["run"](1.0, None)
    inn = P > 0.5
    yr = pd.Series(x, ix).groupby(ix.year).sum() * 100
    cnt = pd.Series(inn.sum(1), ix).groupby(ix.year).sum()
    print(f"    {int(inn.sum())} coin-days; next day {R[inn].mean() * 100:+.2f}% against {R[~inn].mean() * 100:+.2f}%; by year (falls, summed return of the rule): "
          + "; ".join(f"{y}: {int(cnt[y])}, {yr[y]:+.0f}%" for y in yr.index))
    G2, P2, R2, *_, ix2 = parts(401, shift=1)
    j = sb.judge(sig(P2, R2, G["cost"], ix2, ann=365), 1000)
    print(f"    a day late: score {j['T']:+.2f}, halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, luck p {j['p']:.4f}")
    per = sorted(((R[:, k][inn[:, k]].mean()) * 100, int(inn[:, k].sum()), s[:-4]) for k, s in enumerate(G["names"]))
    print("    by coin (next-day % after the fall, number of falls): " + ", ".join(f"{s} {v:+.1f} ({n})" for v, n, s in per[::-1]))


def trends():
    print("  COIN TRENDS THAT PASSED (12). Trend rules on index funds, 24 funds, sectors, foreign funds and large stocks: 0 of 30.")
    E = {}
    for sid in TRENDS:
        G, P, R, On, Day, ix = parts(sid)
        x, b = sig(P, R, G["cost"], ix, ann=365)["run"](1.0, None)
        hold = R.mean(1)
        eqx, eqh = np.cumprod(1 + x), np.cumprod(1 + hold)
        G2, P2, R2, *_, ix2 = parts(sid, shift=1)
        jl = sb.judge(sig(P2, R2, G["cost"], ix2, ann=365), 500)
        m = ix >= "2022-01-01"
        j22 = sb.judge(sig(P[m], R[m], G["cost"], ix[m], ann=365), 500)
        E[sid] = pd.Series(x - b, ix)
        print(f"    #{sid} {b6.SPECS[sid][0]:36s} {x.mean() * 365 * 100:+.0f}% a year, Sharpe {sb.sh(x, 365):.2f}, worst drop {(eqx / np.maximum.accumulate(eqx) - 1).min() * 100:.0f}%"
              f" | holding {hold.mean() * 365 * 100:+.0f}%, {sb.sh(hold, 365):.2f}, {(eqh / np.maximum.accumulate(eqh) - 1).min() * 100:.0f}%"
              f" | a day late {jl['T']:+.2f} (p {jl['p']:.3f}) | 2022-26 only {j22['T']:+.2f} (p {j22['p']:.3f})")
    C = pd.DataFrame(E).dropna().corr()
    print(f"    how alike: average correlation between the 12 daily edges {C.values[np.triu_indices(12, 1)].mean():+.2f} (lowest {C.values[np.triu_indices(12, 1)].min():+.2f})")
    for sid in (427, 421, 407):
        G, P, R, On, Day, ix = parts(sid)
        x = sig(P, R, G["cost"], ix, ann=365)["run"](1.0, None)[0]
        yr = (np.log1p(pd.DataFrame({"s": x, "h": R.mean(1)}, ix)).groupby(ix.year).sum().apply(np.expm1)) * 100
        print(f"    #{sid} by year (compounded), rule / holding: " + "; ".join(f"{y}: {a:+.0f}% / {b:+.0f}%" for y, a, b in zip(yr.index, yr.s, yr.h)))
    G, P, R, On, Day, ix = parts(421)
    per = []
    for k, s in enumerate(G["names"]):
        xx, bb = sig(P[:, [k]], R[:, [k]], G["cost"], ix, ann=365)["run"](1.0, None)
        per.append(f"{s[:-4]} {sb.score('edge', xx, bb, 365):+.2f}")
    print("    #421 above the cloud, score coin by coin: " + ", ".join(per))


def patterns():
    print("  BAR PATTERNS THAT PASSED (2 of 42)")
    for sid, ann in ((496, 365), (483, 252)):
        G, P, R, On, Day, ix = parts(sid)
        x, b = sig(P, R, G["cost"], ix, ann=ann)["run"](1.0, None)
        if ann == 252:
            j = sb.judge(sig(P, R, G["cost"], ix, On=On, Day=Day), 1000)
            late = f"bought at the next open {j['T']:+.2f} (halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, p {j['p']:.3f})"
        else:
            G2, P2, R2, *_, ix2 = parts(sid, shift=1)
            j = sb.judge(sig(P2, R2, G["cost"], ix2, ann=ann), 1000)
            late = f"a day late {j['T']:+.2f} (halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, p {j['p']:.3f})"
        inn = P > 0.5
        print(f"    #{sid} {b6.SPECS[sid][0]}: thirds {thirds(x, b, ix, ann)}; {late}; next day {R[inn].mean() * 100:+.2f}% against {R[~inn].mean() * 100:+.2f}%")
    G, P, R, On, Day, ix = parts(496)
    Gc, Pc, Rc, *_ , ixc = parts(407)
    d = pd.concat([pd.Series((P * R).mean(1), ix).rename("a"), pd.Series(Pc.mean(1), ixc).rename("t")], axis=1).dropna()
    print(f"    #496: share of its days that are also above the 50-day average (the trend rule #407): {(d.t[d.a != 0] > 0).mean():.0%}")


if __name__ == "__main__":
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in sys.argv[1:] or ["dips", "coinfall", "trends", "patterns"]:
        globals()[k]()
