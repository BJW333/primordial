"""
signal_bench9_notes.py -- a second look at batch 9's 18 KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. The questions: is the stock side of month-end rebalancing a
flow or just a dip bounce (a placebo window mid-month answers it); what the bond rules earn fund by fund
and lately; whether the slices of the weak close differ by more than chance; and what the coin rules
rest on.

  python3.10 scripts/signal_bench9_notes.py [night flows fear coins]
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench7 as b7  # noqa: E402
import signal_bench8 as b8  # noqa: E402
import signal_bench9 as b9  # noqa: E402
from signal_bench5 import cpos, each  # noqa: E402

pc = lambda v: f"{np.nanmean(v) * 100:+.2f}%"  # noqa: E731


def dd(x):
    e = np.cumprod(1 + np.nan_to_num(x))
    return (e / np.maximum.accumulate(e) - 1).min() * 100


def thirds(dates, vals):
    k = np.array_split(np.arange(len(vals)), 3)
    return " / ".join(f"{str(dates[i[0]])[:4]}-{str(dates[i[-1]])[:4]} {np.nanmean(np.asarray(vals)[i]) * 100:+.2f}%" for i in k)


def perm_p(v, lab, n=5000, seed=1):
    v, lab = np.asarray(v, float), np.asarray(lab, bool)
    d = v[lab].mean() - v[~lab].mean()
    g = np.random.default_rng(seed)
    k = 0
    for _ in range(n):
        l2 = g.permutation(lab)
        k += abs(v[l2].mean() - v[~l2].mean()) >= abs(d)
    return d, (k + 1) / (n + 1)


def night():
    print("  NIGHT AGAINST DAY (none kept: the night earns more nearly everywhere, but two trades a day cost about 5% a year at 1 bp a side)")
    for sid, (name, g) in b9.NIGHT.items():
        G = b5.group(g)
        N, D = each(G, b8.RET["on"]).reindex(G["idx"]).dropna(), each(G, b8.RET["oc"]).reindex(G["idx"]).dropna()
        N, D = N.mean(1), D.mean(1).reindex(N.index)
        m = len(N) // 2
        print(f"    #{sid} {name[12:]:36s} night {N.mean() * 25200:+5.1f}% a year, day {D.mean() * 25200:+5.1f}%;  first half {N[:m].mean() * 25200:+5.1f} / {D[:m].mean() * 25200:+5.1f},"
              f" second half {N[m:].mean() * 25200:+5.1f} / {D[m:].mean() * 25200:+5.1f}")
    print("    Read: the prediction for foreign funds was wrong: Asian funds earn as much in New York hours as at night. The night does earn more than the day in US index and sector"
          " funds, gold and silver and bond funds, but against holding half the fund all the time the gain is smaller than 5% a year of costs in all but gold and silver, and that one"
          " turns negative at double costs. In sector funds the gap has narrowed from 20 points a year (1999-2012) to 3.5 (2013-2026).")


def flows():
    print("  THE STOCK SIDE OF MONTH-END REBALANCING (#665, #666, #687)")
    r = b9.cret("SPY")
    idx, rv = r.index, r.values
    S = b9.bars("SPY").c.reindex(idx).values
    T = b9.bars("TLT").c.reindex(idx).values
    led, ms = b9.stocks_led(idx), b9.months(idx)
    w1 = b9.weak().shift(1).reindex(idx).values
    rows = []
    for k, (p, ix) in enumerate(ms):
        if p in led and k > 0:
            pv = ms[k - 1][1]
            plc = (S[ix[-15]] / S[pv[-11]] > T[ix[-15]] / T[pv[-11]]) if np.isfinite(T[pv[-11]]) else np.nan
            rows.append(dict(p=p, led=led[p], end=rv[ix[-4:]].sum(), nxt3=rv[ms[k + 1][1][:3]].sum() if k + 1 < len(ms) else np.nan,
                             mtd=S[ix[-5]] / S[ix[0] - 1] - 1, plc_led=plc, plc=rv[ix[-14:-10]].sum(),
                             aw=np.nansum(rv[ix[-4:]] * (w1[ix[-4:]] == 1)), nw=np.nansum(rv[ix[-4:]] * (w1[ix[-4:]] != 1)), n_w=int((w1[ix[-4:]] == 1).sum())))
    m = pd.DataFrame(rows)
    a, b = m[~m.led], m[m.led]
    print(f"    S&P fund, last 4 trading days of the month, 2002-2026. Months when stocks had trailed bonds: {len(a)}, average {pc(a.end)}, {np.mean(a.end > 0):.0%} positive."
          f" Months when stocks had led: {len(b)}, average {pc(b.end)}, {np.mean(b.end > 0):.0%} positive.")
    print(f"        by third, trailed: {thirds([str(x) for x in a.p], a.end.values)};  led: {thirds([str(x) for x in b.p], b.end.values)}")
    print(f"        last 36 months: trailed {pc(a[a.p >= m.p.iloc[-36]].end)} in {int((a.p >= m.p.iloc[-36]).sum())} months, led {pc(b[b.p >= m.p.iloc[-36]].end)} in {int((b.p >= m.p.iloc[-36]).sum())}")
    dn, up = a[a.mtd < 0], a[a.mtd >= 0]
    print(f"        the trailing months split by the stock market's own month: stocks down {len(dn)} months, {pc(dn.end)}; stocks up but less than bonds {len(up)} months, {pc(up.end)}")
    print(f"        how much is the dip bounce? In trailing months the 4 days held {a.n_w.sum()} days that followed a weak close ({a.n_w.sum() / (4 * len(a)):.0%} of them; led months"
          f" {b.n_w.sum() / (4 * len(b)):.0%}). Per window: {pc(a.aw)} came on days after a weak close, {pc(a.nw)} on the other days.")
    q = m.dropna(subset=["plc_led"])
    qa, qb = q[q.plc_led == False], q[q.plc_led == True]  # noqa: E712
    print(f"    PLACEBO (the same rule moved 10 trading days earlier: a 4-day window mid-month, trigger read the day before it): stocks had trailed {pc(qa.plc)} in {len(qa)} months,"
          f" had led {pc(qb.plc)} in {len(qb)}. If this gap were as large as at month-end, the effect would be a plain reversal, not a month-end flow.")
    pos = pd.Series(0.0, idx)
    for p, ix in ms:
        if led.get(p) is False:
            pos.iloc[ix[-4:]] = 1.0
    x = pos.values * rv - 0.0001 * np.abs(np.diff(pos.values, prepend=0))
    yr = pd.Series(x, idx)["2002-09":].groupby(lambda t: t.year).sum()
    xs = pd.Series(x, idx)["2002-09":].values
    print(f"    #665 as a rule: in the market {pos['2002-09':].mean():.0%} of days, {xs.mean() * 25200:+.1f}% a year, Sharpe {sb.sh(xs, 252):.2f}, worst drop {dd(xs):.0f}%, positive in {(yr > 0).sum()} of {(yr != 0).sum()} years it traded")
    print(f"    #687 the first 3 days of the next month: after stocks had led {pc(b.nxt3)} ({np.mean(b.nxt3.dropna() > 0):.0%} positive), after they had trailed {pc(a.nxt3)}."
          f" Whole turn (last 4 + first 3 days): led {pc(b.end + b.nxt3)}, trailed {pc(a.end + a.nxt3)}")

    print("  BOND FUNDS INTO MONTH-END (#658, #659) AND THE GIVE-BACK (#664)")
    for s in ("TLT", "IEF", "AGG", "LQD", "HYG", "EMB", "TIP", "MUB"):
        rr = b9.cret(s)
        mm = b9.months(rr.index)
        e = np.array([rr.values[ix[-4:]].sum() for _, ix in mm])
        f = np.array([rr.values[ix[:3]].sum() for _, ix in mm])
        print(f"    {s}: last 4 days {pc(e)} a month ({np.mean(e > 0):.0%} positive; {e.mean() * 1200:+.1f}% a year; last 13 month-ends {e[-13:].sum() * 100:+.1f}% in all);"
              f" first 3 days {pc(f)} ({f.mean() * 1200:+.1f}% a year); by third, last 4: {thirds([str(p) for p, _ in mm], e)}; first 3: {thirds([str(p) for p, _ in mm], f)}")

    print("  REBALANCING ON A THRESHOLD (#667, #668)")
    fl1 = b9.rebal_flag().shift(1)
    t, s = b9.cret("TLT"), b9.cret("SPY")
    d = pd.concat([t.rename("t"), s.rename("s"), fl1.rename("f")], axis=1).dropna()
    me = b9.cal_pos(d.index, b9.L4).fillna(0).values == 1
    on = d.f.values == 1
    print(f"    the day after stocks outran bonds over 5 days by a top-tenth margin ({on.mean():.0%} of days): TLT {pc(d.t[on])} against {pc(d.t[~on])} on other days;"
          f" S&P fund {pc(d.s[on])} against {pc(d.s[~on])}. Leaving out month-end days: TLT {pc(d.t[on & ~me])} against {pc(d.t[~on & ~me])}")
    print(f"        TLT on those days by third: {thirds(d.index[on], d.t.values[on])};  S&P fund: {thirds(d.index[on], d.s.values[on])}")
    S5, T5 = b9.bars("SPY").c.pct_change(5), b9.bars("TLT").c.pct_change(5)
    fs = (S5 > S5.rolling(252).quantile(0.9)).shift(1).reindex(d.index).fillna(False).values
    ft = (T5 < T5.rolling(252).quantile(0.1)).shift(1).reindex(d.index).fillna(False).values
    print(f"        which half drives it? TLT the day after stocks had a top-tenth 5 days: {pc(d.t[fs])}; after bonds had a bottom-tenth 5 days: {pc(d.t[ft])};"
          f" both: {pc(d.t[fs & ft])} ({int((fs & ft).sum())} days)")
    x = on * d.t.values - 0.0001 * np.abs(np.diff(on.astype(float), prepend=0))
    print(f"    #667 as a rule: {x.mean() * 25200:+.1f}% a year, Sharpe {sb.sh(x, 252):.2f}, worst drop {dd(x):.0f}%")

    print("  THE TREASURY AUCTION CYCLE (#671 kept, #670 not)")
    a = pd.read_csv(os.path.join(b9.b4.D4, "auctions.csv"), parse_dates=["date"])
    ti = t.index
    rows = []
    for dte, term in zip(a.date, a.term):
        k = int(ti.searchsorted(dte, side="right"))
        if 3 <= k and k + 5 <= len(ti) and dte >= ti[0]:
            rows.append((dte, term, t.values[k - 3:k].sum(), t.values[k:k + 5].sum()))
    A = pd.DataFrame(rows, columns=["d", "term", "pre", "post"]).sort_values("d")
    print(f"    TLT over the 3 days ending on auction day: {pc(A.pre)} ({len(A)} auctions; an average 3 days makes {t.mean() * 300:+.2f}%); 10-year {pc(A[A.term == '10-Year'].pre)},"
          f" 30-year {pc(A[A.term == '30-Year'].pre)}; by third: {thirds(A.d.values, A.pre.values)}")
    print(f"    TLT over the 5 days after: {pc(A.post)} (an average 5 days makes {t.mean() * 500:+.2f}%); by third: {thirds(A.d.values, A.post.values)}")


def fear():
    print("  THE WEAK CLOSE, SLICED (index funds, 2000-2026; next-day return after a weak close)")
    G = b5.group("IDX")
    Wk = each(G, lambda d: (cpos(d) < 0.2)).reindex(G["idx"]).fillna(False).astype(bool)
    Nx = each(G, lambda d: d.c.shift(-1) / d.c - 1).reindex(G["idx"])
    Gp = each(G, lambda d: d.o.shift(-1) / d.c - 1).reindex(G["idx"])
    Ss = each(G, lambda d: d.c.shift(-1) / d.o.shift(-1) - 1).reindex(G["idx"])
    any_ = Wk.any(axis=1).values
    day = (Nx.where(Wk).mean(1))[any_]                              # one number per date: the funds that closed weak
    di = day.index
    print(f"    all weak closes: {pc(Nx.values[Wk.values])} ({int(any_.sum())} dates)")
    print("    by weekday of the weak close: " + "; ".join(f"{n} {pc(Nx.values[Wk.values & (G['idx'].weekday == k)[:, None]])}" for k, n in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"])))
    fr = (G["idx"].weekday == 4)[:, None] & Wk.values
    d_, p_ = perm_p(day.values, di.weekday == 4)
    print(f"        Friday against the rest: {d_ * 100:+.2f}% a trade, chance p {p_:.3f}. After a weak Friday the weekend gap is {pc(Gp.values[fr])} and Monday's session {pc(Ss.values[fr])}"
          f" (other weak closes: night {pc(Gp.values[Wk.values & ~fr])}, session {pc(Ss.values[Wk.values & ~fr])})")
    K = each(G, lambda d: b9.prior_weak(d, 5)).reindex(G["idx"]).values
    print("    by other weak closes in the prior 5 days: " + "; ".join(f"{lab} {pc(Nx.values[Wk.values & m])} ({int((Wk.values & m).sum())} fund-days)"
                                                                     for lab, m in (("none", K == 0), ("one", K == 1), ("two or more", K >= 2))))
    kd = pd.DataFrame(K, G["idx"]).where(Wk.values).mean(1)[any_]
    d_, p_ = perm_p(day.values, kd.values >= 2)
    print(f"        two or more against fewer: {d_ * 100:+.2f}% a trade, chance p {p_:.3f}")
    ow, oa = b9.opex_week(G["idx"]).values, b9.opex_week(G["idx"], True).values
    print("    by week: " + "; ".join(f"{lab} {pc(Nx.values[Wk.values & m[:, None]])}" for lab, m in (("option-expiry week", ow), ("the week after", oa), ("other weeks", ~ow & ~oa))))
    d_, p_ = perm_p(day.values, ow[any_])
    d2, p2 = perm_p(day.values, oa[any_])
    print(f"        expiry week against the rest: {d_ * 100:+.2f}%, chance p {p_:.3f}; the week after against the rest: {d2 * 100:+.2f}%, chance p {p2:.3f}")
    print("    Read: the bounce is small after a weak Friday, after a first weak close and in option-expiry week. Only the expiry-week gap is unlikely to be chance on its own (p 0.015;"
          " with three cuts tried, about a 1-in-20 chance that one of them looks this good by luck). The Friday and the cluster gaps could be chance (p 0.12, 0.15). Leads, not rules.")
    print("  WEAK CLOSE ON 12 INDUSTRY FUNDS (#677)")
    G = b5.group("IND")
    Wk = each(G, lambda d: (cpos(d) < 0.2)).reindex(G["idx"]).fillna(False).astype(bool)
    Nx = each(G, lambda d: d.c.shift(-1) / d.c - 1).reindex(G["idx"])
    Oo = each(G, lambda d: d.o.shift(-2) / d.o.shift(-1) - 1).reindex(G["idx"])
    sw = (cpos(b9.bars("SPY")) < 0.2).reindex(G["idx"]).fillna(False).values[:, None]
    print("    next day after a weak close, by fund: " + ", ".join(f"{s} {Nx[s][Wk[s]].mean() * 100:+.2f}" for s in sorted(G["names"], key=lambda s: -Nx[s][Wk[s]].mean())))
    print(f"    all 12: {pc(Nx.values[Wk.values])} close to close; {pc(Oo.values[Wk.values])} from the next open to the open after; other days {pc(Nx.values[~Wk.values])}."
          f" When the S&P fund also closed weak: {pc(Nx.values[Wk.values & sw])}; when it did not: {pc(Nx.values[Wk.values & ~sw])}."
          f" The S&P fund itself the day after its own weak close, same years: {pc(b9.bars('SPY').c.pct_change().shift(-1).reindex(G['idx']).values[sw[:, 0]])}")
    G = b5.group("IDX")
    P = each(G, lambda d: b9.btc_weekend(d.index)).reindex(G["idx"]).dropna()
    R = each(G, b8.RET["oc"]).reindex(P.index)
    mon = P.index.weekday == 0
    on = (P.values[:, 0] == 1)
    print(f"  #686 (not kept, p 0.0575): Monday's session after Bitcoin fell 1%+ over the weekend {pc(R.values[on])} ({int(on.sum())} Mondays); other Mondays {pc(R.values[mon & ~on])}")


def coins():
    print("  COIN UPTREND, STRETCHED (#695: more than 30% above the 50-day average; 8 coins, 2020-2026)")
    G, P, _ = b8.panel(695)
    R = each(G, b8.ret).reindex(G["idx"])
    ok = (P.notna().all(1) & R.notna().all(1)).values
    Pv, Rv, ix = P.values[ok], R.values[ok], G["idx"][ok]
    x = (Pv * Rv - G["cost"] * np.abs(np.diff(Pv, axis=0, prepend=Pv[:1]))).mean(1)
    hold = Rv.mean(1)
    yr = pd.DataFrame({"x": x, "n": Pv.sum(1), "h": hold}, ix).groupby(ix.year).agg({"x": lambda v: (np.prod(1 + v) - 1) * 100, "n": "sum", "h": lambda v: (np.prod(1 + v) - 1) * 100})
    cagr = lambda v: (np.prod(1 + v) ** (365 / len(v)) - 1) * 100  # noqa: E731
    print(f"    in the market {Pv.mean():.0%} of coin-days; {cagr(x):+.0f}% a year, Sharpe {sb.sh(x, 365):.2f}, worst drop {dd(x):.0f}%; holding the 8: {cagr(hold):+.0f}%, {sb.sh(hold, 365):.2f}, {dd(hold):.0f}%")
    print("    by year (coin-days held, rule's return, holding's return): " + "; ".join(f"{y}: {int(n)}, {a:+.0f}%, {h:+.0f}%" for y, a, n, h in zip(yr.index, yr.x, yr.n, yr.h)))
    print("    next day on stretched days, by coin (days): " + ", ".join(f"{s[:-4]} {Rv[:, k][Pv[:, k] > 0.5].mean() * 100:+.2f}% ({int(Pv[:, k].sum())})" for k, s in enumerate(G["names"])))
    late = np.roll(Pv, 1, axis=0)
    late[0] = 0
    srt = np.sort((Pv * Rv).sum(1))[::-1]
    print(f"    a day late: {Rv[late > 0.5].mean() * 100:+.2f}% a day (on time {Rv[Pv > 0.5].mean() * 100:+.2f}%); the 10 best days are {srt[:10].sum() / srt.sum():.0%} of the total;"
          f" since 2022 alone: {Rv[(Pv > 0.5) & (ix.year >= 2022)[:, None]].mean() * 100:+.2f}% a day on {int(Pv[ix.year >= 2022].sum())} coin-days")
    print("  OLD COINS WITH THE TREND GATE (#688)")
    cp = b3.coin_panel()
    blocks = b8._blocks(b3, "sig_137", "tpicker")
    x, _ = b9.gated9(688, "", blocks, sub=7)["run"](1.0, None)
    Rc, Pp, btc = cp["Rc"], cp["P"], cp["col"]["BTCUSDT"]
    B = [(a, min(a + 7, e), el, top) for s, e, el, top in blocks for a in range(s, e, 7)]
    ii = np.concatenate([np.arange(a, e) for a, e, _, _ in B])
    plain = np.concatenate([np.nan_to_num(np.nanmean(Rc[a:e][:, top], 1)) for a, e, _, top in B])
    gate = np.concatenate([np.full(e - a, bool(Pp[a - 1, btc] > np.nanmean(Pp[max(0, a - 50):a, btc]))) for a, e, _, _ in B])
    hb = np.nan_to_num(Rc[ii, btc])
    print(f"    gated: {cagr(x):+.0f}% a year, Sharpe {sb.sh(x, 365):.2f}, worst drop {dd(x):.0f}%, in the market {gate.mean():.0%} of the time. The same picks with no gate (#137): {cagr(plain):+.0f}%,"
          f" {sb.sh(plain, 365):.2f}, {dd(plain):.0f}%. Bitcoin with the same gate: {cagr(hb * gate):+.0f}%, {sb.sh(hb * gate, 365):.2f}, {dd(hb * gate):.0f}%. Bitcoin held: {cagr(hb):+.0f}%, {sb.sh(hb, 365):.2f}, {dd(hb):.0f}%")
    dts = cp["dates"][ii]
    y = (np.log1p(pd.DataFrame({"g": x, "p": plain, "b": hb * gate}, dts)).groupby(dts.year).sum().apply(np.expm1)) * 100
    print("    by year, gated / not gated / Bitcoin gated: " + "; ".join(f"{k}: {a:+.0f}% / {b:+.0f}% / {c:+.0f}%" for k, a, b, c in zip(y.index, y.g, y.p, y.b)))
    def by_gate(B2):
        i2 = np.concatenate([np.arange(a, e) for a, e, _, _ in B2])
        g2 = np.concatenate([np.full(e - a, bool(Pp[a - 1, btc] > np.nanmean(Pp[max(0, a - 50):a, btc]))) for a, e, _, _ in B2])
        pk = np.concatenate([np.nan_to_num(np.nanmean(Rc[a:e][:, top], 1)) for a, e, _, top in B2]) * g2
        hb2 = np.nan_to_num(Rc[i2, btc]) * g2
        d2 = cp["dates"][i2]
        f = lambda v: (np.prod(1 + v[d2.year == 2022]) - 1) * 100  # noqa: E731
        return f"picks {cagr(pk):+.0f}% a year, worst drop {dd(pk):.0f}%, 2022 {f(pk):+.0f}%; Bitcoin {cagr(hb2):+.0f}%, {dd(hb2):.0f}%, {f(hb2):+.0f}%"

    Bm = []
    for s, e, el, top in blocks:
        cut = [s] + [a for a in range(s + 1, e) if cp["dates"][a].weekday() == 0] + [e]
        Bm += [(a, b, el, top) for a, b in zip(cut[:-1], cut[1:])]
    Bd = [(a, a + 1, el, top) for s, e, el, top in blocks for a in range(s, e)]
    print("    HOW MUCH DEPENDS ON WHEN THE GATE IS READ (before costs)? Every 7 days from the month's start (the rule as tested): " + by_gate(B))
    print("        read on Mondays: " + by_gate(Bm))
    print("        read every day: " + by_gate(Bd))
    for sid, mod, fn, bld in ((622, b3, "sig_140", "tpicker"), (623, b9.b4, "sig_297", "fpicker")):
        bl = b8._blocks(mod, fn, bld)
        print(f"        the same question for batch 8's #{sid}: read on Mondays (as tested): " + by_gate(bl))
        print("            read every day: " + by_gate([(a, a + 1, el, top) for s, e, el, top in bl for a in range(s, e)]))
    print("  THE CRASH BOUNCE, WITH AND WITHOUT BITCOIN (#689, #690)")
    for sid in (689, 690):
        G, P = b7.positions(sid)
        P, R = np.nan_to_num(P[G["warm"]:]), G["R"][G["warm"]:]
        ix = G["idx"][G["warm"]:]
        x = P * R - G["cost"] * np.abs(np.diff(P, axis=0, prepend=P[:1]))
        ent = np.diff(P, axis=0, prepend=0) > 0
        P1 = np.roll(P, 1, axis=0)
        x1 = P1 * R - G["cost"] * np.abs(np.diff(P1, axis=0, prepend=P1[:1]))
        yy = pd.DataFrame({"x": x.sum(1), "n": ent.sum(1)}, ix).groupby(ix.year).sum()
        print(f"    #{sid} {b9.NAMES[sid]}: {int(ent.sum())} trades, {x.sum() / ent.sum() * 100:+.2f}% a trade after costs; an hour late {x1.sum() / ent.sum() * 100:+.2f}%; by year (trades, % a trade): "
              + "; ".join(f"{k}: {int(n)}, {v / max(n, 1) * 100:+.2f}" for k, v, n in zip(yy.index, yy.x, yy.n)))
    print("    Read: in coins the bounce does not need the market to have fallen. A coin that crashed alone bounces as much as one that fell with Bitcoin: the opposite of stocks.")
    print("    #697 (both quiet measures, gated) beat luck but its second half is negative (-0.11): combining the two measures is no better than either alone (#622, #623).")


if __name__ == "__main__":
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in sys.argv[1:] or ["night", "flows", "fear", "coins"]:
        globals()[k]()
