"""
signal_bench8_notes.py -- a second look at batch 8's 21 KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. The questions: what makes the dip bounce bigger (each
condition against its other half), whether a self-check adds anything to the plain rule, and whether the
combined findings beat their parts.

  python3.10 scripts/signal_bench8_notes.py [pairs selfcheck combos cross]
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench4 as b4  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench7 as b7  # noqa: E402
import signal_bench8 as b8  # noqa: E402

RES = {r["id"]: r for r in b8.load_dir(os.path.join(sb.ROOT, "out", "signal_bench8"))}


def pr(sid):
    G, P, mode = b8.panel(sid)
    R = b5.each(G, b8.RET[mode]).reindex(G["idx"])
    ok = (P.notna().all(1) & R.notna().all(1)).values
    return G, P.values[ok].astype(float), R.values[ok], G["idx"][ok], mode


def xb(P, R, cost, mode="cc"):
    x = (P * (R - 2 * cost)).mean(1) if mode != "cc" else (P * R - cost * np.abs(np.diff(P, axis=0, prepend=P[:1]))).mean(1)
    return x, (P.mean(0) * R).mean(1)


def line(sid):
    G, P, R, ix, mode = pr(sid)
    inn = P > 0.5
    r = RES[sid]
    return f"#{sid} {b8.NAMES[sid]:42s} score {r['T']:+.2f} (p {r['p']:.4f}); on {inn.mean():.0%} of days; {R[inn].mean() * 100:+.3f}% next day against {R[~inn].mean() * 100:+.3f}%"


def pairs():
    print("  WHAT MAKES THE DIP BOUNCE BIGGER (index funds; a weak close plus one condition; each against its other half)")
    G, P, R, ix, _ = pr(613)
    w = b5.each(G, b5.r_weak).reindex(G["idx"]).reindex(ix).values
    print(f"    for scale: any weak close {R[w > 0.5].mean() * 100:+.3f}% next day against {R[w < 0.5].mean() * 100:+.3f}% on other days (2002-2026)")
    for a, b, q in ((611, 612, "fear"), (613, 614, "bonds"), (615, 616, "breadth"), (618, 617, "trend"), (619, 620, "volatility"), (627, 628, "time of month"), (637, 640, "volume")):
        print(f"    {q}:")
        print("      " + line(a))
        print("      " + line(b))
    print("      " + line(636))
    print("    Read: the bounce is paid for taking the other side of fear. It is there when the VIX jumps, in downtrends, in rough months and"
          " into month-end; it is absent when the VIX does not rise and in the first days of a month. Bonds, breadth and volume matter less.")


def selfcheck():
    print("  DOES A SELF-CHECK ADD ANYTHING TO THE PLAIN RULE?")
    for sid, plain, label in ((601, b5.r_weak, "weak close on 24 funds"), (609, b5.r_weak, "weak close on index funds"), (608, b5.r_weak, "weak close on index funds")):
        G, P, R, ix, _ = pr(sid)
        P0 = b5.each(G, plain).reindex(G["idx"]).reindex(ix).fillna(0).values
        x, b = xb(P, R, G["cost"])
        x0, b0 = xb(P0, R, G["cost"])
        off = (P0 > 0.5) & (P < 0.5)
        print(f"    #{sid} {b8.NAMES[sid]}: score {sb.score('edge', x, b, 252):+.2f}, {x.mean() * 252 * 100:+.1f}% a year; the plain {label} on the same days: {sb.score('edge', x0, b0, 252):+.2f},"
              f" {x0.mean() * 252 * 100:+.1f}% a year. Days the check switched off: {off.mean():.1%} of all, next day {R[off].mean() * 100:+.3f}%"
              f" (days kept {R[(P > 0.5)].mean() * 100:+.3f}%)")
    G, P, R, ix, _ = pr(601)
    P0 = b5.each(G, b5.r_weak).reindex(G["idx"]).reindex(ix).fillna(0).values
    cls = {"stock funds": ["EFA", "EEM", "VNQ", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"], "bond funds": ["TLT", "IEF", "LQD", "HYG", "TIP"],
           "gold, oil, commodities": ["GLD", "SLV", "USO", "DBC", "DBA"], "currencies": ["UUP", "FXE"]}
    print("    #601 share of each group's weak closes that the self-check let through: "
          + ", ".join(f"{k} {P[:, [G['names'].index(s) for s in v]].sum() / P0[:, [G['names'].index(s) for s in v]].sum():.0%}" for k, v in cls.items()))
    r = b4.mkt()
    d3 = ((r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0)).astype(float).shift(1)
    s = (d3 * r).rolling(756).sum().shift(1)
    g = d3 * (s > 0).astype(float).where(s.notna())
    for lo, hi in (("1929", "1960"), ("1960", "1993"), ("1993", "2027")):
        m = (r.index >= lo) & (r.index < hi) & g.notna()
        print(f"    #607 {lo}-{int(hi) - 1}: plain rule {(d3 * r)[m].sum() / m.sum() * 252 * 100:+.1f}% a year, self-checked {(g * r)[m].sum() / m.sum() * 252 * 100:+.1f}% a year;"
              f" the check had the rule on for {g[m].sum() / max(d3[m].sum(), 1):.0%} of its days")


def combos():
    print("  DO THE FINDINGS ADD UP?")
    # 621 bond month-end with the pension trigger, against plain month-end
    r = sb.px_ret("TLT")
    S, T = b5.bars("SPY").c.reindex(r.index), b5.bars("TLT").c.reindex(r.index)
    rows, last = [], None
    for per, ixs in pd.Series(np.arange(len(r)), r.index.to_period("M")).groupby(level=0):
        ixs = ixs.values
        if last is not None and len(ixs) >= 12 and per != r.index.to_period("M")[-1]:
            j = ixs[-5]
            rows.append((per, bool(S.iloc[j] / S.iloc[last] > T.iloc[j] / T.iloc[last]), float(r.iloc[ixs[-4:]].sum())))
        last = ixs[-1]
    m = pd.DataFrame(rows, columns=["per", "trig", "ret"])
    a, b = m[m.trig], m[~m.trig]
    print(f"    #621 long bonds on the last 4 days of the month. Months when stocks had beaten bonds: {len(a)}, average {a.ret.mean() * 100:+.2f}%, {np.mean(a.ret > 0):.0%} positive."
          f" Months when they had not: {len(b)}, average {b.ret.mean() * 100:+.2f}%, {np.mean(b.ret > 0):.0%} positive.")
    yr = a.groupby(a.per.dt.year).ret.sum()
    print(f"        with the trigger: {a.ret.sum() / (len(m) / 12) * 100:+.1f}% a year from {len(a) / (len(m) / 12):.1f} month-ends a year; positive in {(yr > 0).sum()} of {len(yr)} years;"
          f" last 13 month-ends of any kind {m.ret.tail(13).sum() * 100:+.1f}%, of which with the trigger {m.tail(13)[m.tail(13).trig].ret.sum() * 100:+.1f}% in {int(m.tail(13).trig.sum())} months."
          f" Plain month-end, every month: {m.ret.sum() / (len(m) / 12) * 100:+.1f}% a year.")
    # 622, 623: coins with the trend gate
    cp = b3.coin_panel()
    for sid, mod, fn, bld, base in ((622, b3, "sig_140", "tpicker", 140), (623, b4, "sig_297", "fpicker", 297)):
        blocks = b8._blocks(mod, fn, bld)
        s = b8.gated_coins(sid, "", blocks)
        x, _ = s["run"](1.0, None)
        R, P, btc = cp["Rc"], cp["P"], cp["col"]["BTCUSDT"]
        ix = np.concatenate([np.arange(a, e) for a, e, _, _ in blocks])
        plain = np.concatenate([np.nan_to_num(np.nanmean(R[a:e][:, top], 1)) for a, e, _, top in blocks])
        gate = np.concatenate([np.full(e - a, bool(P[a - 1, btc] > np.nanmean(P[max(0, a - 50):a, btc]))) for a, e, _, _ in blocks])
        hb = np.nan_to_num(R[ix, btc])
        dd = lambda v: (np.cumprod(1 + v) / np.maximum.accumulate(np.cumprod(1 + v)) - 1).min() * 100  # noqa: E731
        cagr = lambda v: (np.prod(1 + v) ** (365 / len(v)) - 1) * 100  # noqa: E731
        print(f"    #{sid} {b8.NAMES[sid]}: {cagr(x):+.0f}% a year compounded, Sharpe {sb.sh(x, 365):.2f}, worst drop {dd(x):.0f}%, in the market {gate.mean():.0%} of the time")
        print(f"        the same picks with no gate (#{base}): {cagr(plain):+.0f}%, Sharpe {sb.sh(plain, 365):.2f}, worst drop {dd(plain):.0f}%."
              f" Bitcoin with the same gate: {cagr(hb * gate):+.0f}%, Sharpe {sb.sh(hb * gate, 365):.2f}, worst drop {dd(hb * gate):.0f}%. Bitcoin held: {cagr(hb):+.0f}%, {sb.sh(hb, 365):.2f}, {dd(hb):.0f}%")
        dts = cp["dates"][ix]
        yr = (np.log1p(pd.DataFrame({"g": x, "p": plain}, dts)).groupby(dts.year).sum().apply(np.expm1)) * 100
        print("        by year, gated / not gated: " + "; ".join(f"{y}: {a:+.0f}% / {b:+.0f}%" for y, a, b in zip(yr.index, yr.g, yr.p)))
    # 624, 625: crash bounce by trend
    for sid in (624, 625):
        G, P = b7.positions(sid)
        P, R = np.nan_to_num(P[G["warm"]:]), G["R"][G["warm"]:]
        x = P * R - G["cost"] * np.abs(np.diff(P, axis=0, prepend=P[:1]))
        n = (np.diff(P, axis=0, prepend=0) > 0).sum()
        print(f"    #{sid} {b8.NAMES[sid]}: {int(n)} trades, {x.sum() / n * 100:+.2f}% a trade after costs (score {RES[sid]['T']:+.2f}, halves {RES[sid]['T_h1']:+.2f} / {RES[sid]['T_h2']:+.2f})")


def cross():
    print("  CROSS-MARKET AND THE REST")
    G, P, R, ix, mode = pr(643)
    x, b = xb(P, R, G["cost"], mode)
    inn = P > 0.5
    n = len(x) // 3
    yr = pd.Series(x, ix).groupby(ix.year).sum()
    eq = np.cumprod(1 + x)
    print(f"    #643 foreign stock funds bought at the US close after the S&P fund closed weak, sold at the next open: {inn[:, 0].mean():.0%} of nights; {R[inn].mean() * 100:+.3f}% a night against"
          f" {R[~inn].mean() * 100:+.3f}% on other nights; after 1 bp a side {x.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(x, 252):.2f}, worst drop {(eq / np.maximum.accumulate(eq) - 1).min() * 100:.0f}%;"
          f" by third {' / '.join(f'{sb.score(chr(101) + chr(100) + chr(103) + chr(101), x[a:e], b[a:e], 252):+.2f}' for a, e in ((0, n), (n, 2 * n), (2 * n, len(x))))}; positive years {(yr > 0).sum()} of {len(yr)}")
    per = sorted((R[:, k][inn[:, k]].mean() * 100, s) for k, s in enumerate(G["names"]))
    print("        by fund (% a night after a weak US close): " + ", ".join(f"{s} {v:+.2f}" for v, s in per[::-1]))
    G2, P2, R2, ix2, _ = pr(644)
    i2 = P2 > 0.5
    print(f"    #644 the mirror: after a STRONG US close the foreign funds' night is {R2[i2].mean() * 100:+.3f}% against {R2[~i2].mean() * 100:+.3f}% on other nights (score {RES[644]['T']:+.2f}:"
          f" worse than nearly every broken version). Their gains after a strong US day are already in the US close.")
    G, P, R, ix, mode = pr(646)
    x, b = xb(P, R, G["cost"])
    inn = P > 0.5
    day = inn.any(1)
    spy = b5.bars("SPY").c.pct_change().reindex(ix).values
    G3, P3, R3, ix3, _ = pr(647)
    i3 = P3 > 0.5
    print(f"    #646 on weak S&P days ({day.mean():.0%} of days) the 3 sectors that fell most: {R[inn].mean() * 100:+.3f}% next day; the 3 that fell least: {R3[i3].mean() * 100:+.3f}%;"
          f" all 9 sectors on those days: {R[day].mean() * 100:+.3f}%; the S&P fund on those days: {np.nanmean(spy[day]) * 100:+.3f}%."
          f" By third {' / '.join(f'{sb.score(chr(101) + chr(100) + chr(103) + chr(101), x[a:e], b[a:e], 252):+.2f}' for a, e in ((0, len(x) // 3), (len(x) // 3, 2 * len(x) // 3), (2 * len(x) // 3, len(x))))}")
    G, P, R, ix, mode = pr(648)
    x, b = xb(P, R, G["cost"])
    d = P[:, 0] > 0.5
    yr = pd.Series(x, ix).groupby(ix.year).sum() * 100
    n = pd.Series(d, ix).groupby(ix.year).sum()
    late = np.r_[False, d[:-1]]
    print(f"    #648 broad coin dip (6+ of 8 coins down 5%+): {int(d.sum())} days; next day {R[d].mean() * 100:+.2f}% against {R[~d].mean() * 100:+.2f}%; by year (days, summed): "
          + "; ".join(f"{y}: {int(n[y])}, {yr[y]:+.0f}%" for y in yr.index) + f"; the day after that {R[late].mean() * 100:+.2f}%")
    print("    New data that showed nothing: implied correlation, the dispersion index, 1-month over 3-month correlation, the hump in the yield curve, 9-day over 1-month fear,"
          " the Bitcoin order book (1% and 5% depth), stocks and VIX moving the same way, coins against tech-stock trend. Both prunings of CHIMERA's picks lose (-0.44, -0.41).")


def addendum():
    print("  ADDENDUM: is #643 anything more than #385 (a foreign fund's own weak close)?")
    G, P, R, ix, mode = pr(643)
    own = b5.each(G, b5.r_weak).reindex(G["idx"]).reindex(ix).fillna(0).values > 0.5
    us = P > 0.5
    for lab, m in (("US weak and the fund itself weak", us & own), ("US weak, the fund itself not weak", us & ~own), ("the fund weak, US not weak", ~us & own), ("neither", ~us & ~own)):
        print(f"    {lab:36s} {m.mean():5.1%} of fund-nights, {R[m].mean() * 100:+.3f}% a night")
    for lab, m in (("US weak, fund not weak", us & ~own), ("fund weak, US not weak", ~us & own)):
        x = (m * (R - 2 * G["cost"])).mean(1)
        n = len(x) // 3
        print(f"    {lab}: {x.mean() * 252 * 100:+.1f}% a year after costs, Sharpe {sb.sh(x, 252):.2f}; by third (% a year) "
              + " / ".join(f"{x[a:e].mean() * 252 * 100:+.1f}" for a, e in ((0, n), (n, 2 * n), (2 * n, len(x)))))


if __name__ == "__main__":
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in sys.argv[1:] or ["pairs", "selfcheck", "combos", "cross", "addendum"]:
        globals()[k]()
