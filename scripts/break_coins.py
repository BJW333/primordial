#!/usr/bin/env python3
"""
break_coins.py -- BREAK_COINS (2026-11-16): the "break of the top of the day's expected range
keeps going" rule on the largest coins OTHER than Bitcoin and Ether, plus three combinations
from the research note claude/2026-11-16-range-break-combos.md. Blake, 18:38 ET: "test them".
PRE-REGISTERED 2026-11-16 (prereg/BREAK_COINS_PREREG.md). No tuning after results.

Why these coins: RANGE_BREAK used up Bitcoin and Ether history. No coin below was ever run
through this rule.

Universe (each UTC day, from prior days only): the 10 USDT coins on Binance with the highest
  median daily dollar volume over the prior 30 days, Bitcoin and Ether excluded; no stablecoins,
  leveraged or wrapped tokens, tokenized stocks.
Base rule (per coin, one trade a day at most, long only, flat by the end of the UTC day)
  expected move = standard deviation of the last 30 daily returns x 1.13 (as RANGE_BREAK)
  ceiling  = yesterday's close x (1 + expected move); the day must open under it
  break    the first hour whose high is over the ceiling
  entry    buy at the CLOSE of that hour (no assumption about being filled at the level; RANGE_BREAK's
           after-the-verdict check showed this later entry still works on BTC / ETH). No trade if
           the break comes in the last hour.
  exit     sell at the day's close (midnight UTC)
  size     1% / expected move, in one of 10 equal slots
  costs    10 bp a side
Judged rows (four)
  PLAIN      the base rule
  NO_PUSH    PLAIN, only when aggressive buyers did NOT dominate the breaking hour: taker-buy share
             of that hour's dollar volume at or under THRESH_PUSH (set from counts, before returns)
  QUIET      PLAIN, only after a calm stretch: standard deviation of the last 7 daily returns at or
             under THRESH_QUIET x that of the last 30 (through yesterday)
  MINUS_BTC  PLAIN, with the same dollars of Bitcoin sold short from the entry hour's close to the
             day's close (costs doubled: 20 bp a side in total)
PASS (per row, all six): >= 100 trades in each window; Sharpe >= 0.5 in 2021-03 -> 2023-12;
  >= 0.7 in 2024-01 -> 2026-10; 50/50 equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0
  at 2x costs; luck test share <= 0.05.
  Luck test, 300 books each: PLAIN and MINUS_BTC against RANDOM books (same number of trades, random
  coin-days from the same universe, entered at the real trades' hours, same sizing) -- "is it more
  than being long these coins on random days"; NO_PUSH and QUIET against books that keep the same
  NUMBER of PLAIN trades at random -- "does the filter beat keeping trades blindly".
  NO_PUSH and QUIET count as an improvement only if they pass AND beat PLAIN's whole Sharpe.
EFFECT (second, weaker verdict per row; stated because the bar needs roughly +50 bp a trade on
  fake data and BTC / ETH showed +30 since 2021): CONFIRMED if the average trade before costs is
  above the row's round trip, with t >= 2 on daily totals and luck share <= 0.05.
GOAL FIT, reported for every row: daily correlation with Bitcoin <= 0.30; yearly return / worst
  drop >= 1.7. A pass that misses either is real and not a main-strategy candidate.
Info rows, not judged: PLAIN filled at the level (RANGE_BREAK's assumption); PLAIN at 35 bp a side;
  PUSH and LOUD (the trades the two filters throw away); by coin; by year.

Run (repo root):
    python3.10 scripts/break_coins.py --smoke
    python3.10 scripts/break_coins.py --counts
    python3.10 scripts/break_coins.py --run | tee logs/break_coins.txt
"""
import argparse
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import structural_screen as ss  # noqa: E402
import floor_touch_x as ftx  # noqa: E402
import combo_binance as cb  # noqa: E402

FIRST = ("2021-03-01", "2024-01-01")
SECOND = ("2024-01-01", "2026-11-01")
WINS = (FIRST, SECOND)
D0 = pd.Timestamp("2021-01-01")
D1 = pd.Timestamp("2026-11-01")
TOP, SCALE, COST = 10, 1.13, 10.0
THRESH_PUSH = 0.50        # taker-buy share of the breaking hour's dollar volume
THRESH_QUIET = 0.75       # 7-day / 30-day standard deviation of daily returns
N_LUCK = 300
LEAD = ("BTCUSDT", "ETHUSDT")
JUDGED = ("PLAIN", "NO_PUSH", "QUIET", "MINUS_BTC")


# ------------------------------------------------------------------ data
def prepare(syms, load):
    """-> dict with per-coin day x 24 matrices for every coin ever in the list, the daily
    membership table, and Bitcoin's matrices."""
    syms = [s for s in syms if not cb.BAD.search(s) and not cb.stock_token(s, int(load(s)["h"][0]))]
    h0 = int(D0.timestamp()) // 3600
    nd = (D1 - D0).days
    nh = nd * 24
    V = np.full((nd, len(syms)), np.nan)
    for j, s in enumerate(syms):
        a = load(s)
        i = a["h"].astype("int64") - h0
        ok = (i >= 0) & (i < nh)
        day = i[ok] // 24
        tot = np.bincount(day, np.nan_to_num(a["qv"][ok].astype(float)), minlength=nd)
        has = np.bincount(day, minlength=nd) > 0
        V[has, j] = tot[has]
    med = pd.DataFrame(V).rolling(30, min_periods=20).median().shift(1)      # prior days only
    lead = [j for j, s in enumerate(syms) if s in LEAD]
    med.iloc[:, lead] = np.nan
    top = (med.rank(axis=1, ascending=False) <= TOP).to_numpy() & (med >= 1_000_000).to_numpy()
    keep = sorted(set(np.flatnonzero(top.any(0)).tolist()) | set(lead))
    out = dict(days=pd.date_range(D0, periods=nd), coins={}, top={})
    for j in keep:
        a = load(syms[j])
        i = a["h"].astype("int64") - h0
        ok = (i >= 0) & (i < nh)
        m = {}
        for k in ("o", "hi", "c", "qv", "tb"):
            x = np.full(nh, np.nan)
            x[i[ok]] = a[k][ok]
            m[k] = x.reshape(nd, 24)
        out["coins"][syms[j]] = m
        out["top"][syms[j]] = top[:, j]
    return out


def daily(m):
    nb = np.isfinite(m["c"]).sum(axis=1)
    dc = pd.Series(np.where(nb >= 23, m["c"][:, 23], np.nan))
    r = np.log(dc).diff()
    s30 = r.rolling(30).std().shift(1)
    s7 = r.rolling(7).std().shift(1)
    return dc, s30 * SCALE, (s7 / s30), nb


def find_trades(P):
    """every base-rule break in the universe -> DataFrame (one row per trade)."""
    B = P["coins"][LEAD[0]]
    bdc, _s, _q, _n = daily(B)
    rows = []
    for name, m in P["coins"].items():
        if name in LEAD:
            continue
        dc, sig, q, nb = daily(m)
        prev = dc.shift(1)
        ceil = (prev * (1 + sig)).to_numpy()
        ok = P["top"][name] & np.isfinite(ceil) & (nb >= 23) & (m["o"][:, 0] < ceil) & np.isfinite(dc.to_numpy())
        over = m["hi"] > ceil[:, None]
        for d in np.flatnonzero(ok & over.any(axis=1)):
            j = int(np.argmax(over[d]))
            px = m["c"][d, j]
            if j > 22 or not np.isfinite(px):
                continue
            vol = m["qv"][d, j]
            share = m["tb"][d, j] / vol if vol > 0 else np.nan
            bpx = B["c"][d, j]
            btc = bdc.iloc[d] / bpx - 1 if np.isfinite(bpx) and np.isfinite(bdc.iloc[d]) else np.nan
            rows.append((d, name, j, dc.iloc[d] / px - 1, dc.iloc[d] / ceil[d] - 1, 0.01 / sig.iloc[d] / TOP,
                         share, q.iloc[d], btc))
    T = pd.DataFrame(rows, columns=["d", "coin", "j", "g", "g_stop", "w", "share", "q", "btc"])
    T["date"] = P["days"][T["d"].to_numpy()] if len(T) else pd.NaT
    T = T[(T.date >= FIRST[0]) & (T.date < SECOND[1])].sort_values("date").reset_index(drop=True)
    return T


def book_x(P, dates, contrib):
    """daily book series (weekend days folded into Monday) from per-trade contributions."""
    lo, hi = pd.Timestamp(FIRST[0]), pd.Timestamp(SECOND[1])
    idx = P["days"][(P["days"] >= lo) & (P["days"] < hi)]
    x = pd.Series(np.asarray(contrib, float)).groupby(pd.DatetimeIndex(dates)).sum().reindex(idx).fillna(0.0)
    return ftx.bday(x)


def row_series(P, T, kind, cmult=1.0, cost=COST, stop=False):
    if kind == "MINUS_BTC":
        T = T[np.isfinite(T.btc)]
        g = T.g - T.btc
        c = 4 * cost / 1e4 * cmult
    else:
        g = T.g_stop if stop else T.g
        c = 2 * cost / 1e4 * cmult
    return book_x(P, T.date, T.w * (g - c)), g, T


def tot_t(g, dates):
    s = pd.Series(np.asarray(g, float)).groupby(pd.DatetimeIndex(dates)).sum()
    return s.mean() / s.std() * np.sqrt(len(s)) if len(s) > 5 and s.std() > 0 else np.nan


def nwin(T, w):
    return int(((T.date >= w[0]) & (T.date < w[1])).sum())


def stats(x0):
    x, lev = ftx.to_vol(x0)
    return dict(x=x, lev=lev, s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                blend=ss.blend_d(x)[0])


def show(name, x0, g, T, quiet=False):
    if len(T) < 30:
        if not quiet:
            print(f"  {name:<17}| too few trades ({len(T)})")
        return None
    x, lev = ftx.to_vol(x0)
    extra = (f"{nwin(T, FIRST):4d}/{nwin(T, SECOND):4d}  {g.mean()*1e4:+6.1f} ({tot_t(g, T.date):+.1f})"
             f"  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x")
    if quiet:
        d = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                 blend=ss.blend_d(x)[0])
    else:
        d = ss.line(name, x, WINS, extra)
    d["x"] = x
    return d


def random_books(P, T, kind, n, seed=11):
    """whole-Sharpe of n RANDOM books: random coin-days from the universe, real entry hours."""
    rng = np.random.default_rng(seed)
    B = P["coins"][LEAD[0]]
    bdc = daily(B)[0].to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        RB = np.nan_to_num(bdc[:, None] / B["c"] - 1)
    lo = int((pd.Timestamp(FIRST[0]) - D0).days)
    R, SG, cid, did = [], [], [], []
    for name, m in P["coins"].items():
        if name in LEAD:
            continue
        dc, sig, _q, nb = daily(m)
        dcv, sgv = dc.to_numpy(), sig.to_numpy()
        ok = P["top"][name] & np.isfinite(sgv) & (nb >= 23) & np.isfinite(dcv)
        ok[:lo] = False
        with np.errstate(invalid="ignore", divide="ignore"):
            r = np.nan_to_num(dcv[:, None] / m["c"] - 1)
        days_ok = np.flatnonzero(ok)
        cid.append(np.full(len(days_ok), len(R)))
        did.append(days_ok)
        R.append(r)
        SG.append(sgv)
    R, SG, cid, did = np.stack(R), np.stack(SG), np.concatenate(cid), np.concatenate(did)
    hours = T.j.to_numpy()
    c = (4 if kind == "MINUS_BTC" else 2) * COST / 1e4
    out = np.empty(n)
    for k in range(n):
        i = rng.integers(len(cid), size=len(T))
        js = rng.permutation(hours)
        g = R[cid[i], did[i], js]
        if kind == "MINUS_BTC":
            g = g - RB[did[i], js]
        out[k] = ss.sh_d(book_x(P, P["days"][did[i]], 0.01 / SG[cid[i], did[i]] / TOP * (g - c)))
    return out


def subset_books(P, T, n_take, n, seed=13):
    """whole-Sharpe of n books that keep n_take PLAIN trades at random."""
    rng = np.random.default_rng(seed)
    con = (T.w * (T.g - 2 * COST / 1e4)).to_numpy()
    out = np.empty(n)
    for k in range(n):
        pick = rng.choice(len(T), size=n_take, replace=False)
        out[k] = ss.sh_d(book_x(P, T.date.to_numpy()[pick], con[pick]))
    return out


def subsets(T):
    return {"PLAIN": T, "NO_PUSH": T[T.share <= THRESH_PUSH], "QUIET": T[T.q <= THRESH_QUIET],
            "MINUS_BTC": T, "PUSH": T[T.share > THRESH_PUSH], "LOUD": T[T.q > THRESH_QUIET]}


def report(P, quiet=False, n_luck=N_LUCK):
    T = find_trades(P)
    S = subsets(T)
    B = P["coins"][LEAD[0]]
    btc_ret = ftx.bday(pd.Series(daily(B)[0].pct_change().to_numpy(), P["days"]).dropna())
    if not quiet:
        print(f"  {T.coin.nunique()} coins traded, {len(T):,} breaks, {T.date.min().date()} -> {T.date.max().date()}")
        print(ss.HDR.replace("early", "21-23").replace("recent", "24-26 ")
              + "trades 1/2  bp/trade before cost (t, daily totals)  win%  leverage")
    res = {}
    plain_sw = None
    for k in JUDGED:
        x0, g, Tk = row_series(P, S[k], k)
        d = show(k + (" (judged)" if not quiet else ""), x0, g, Tk, quiet)
        if d is None:
            res[k] = dict(ok=False, sw=np.nan, p=np.nan, fit=False)
            continue
        s2 = ss.sh_d(row_series(P, S[k], k, cmult=2.0)[0])
        if k in ("PLAIN", "MINUS_BTC"):
            null = random_books(P, Tk, k, n_luck)
        else:
            null = subset_books(P, T, len(Tk), n_luck)
        p = float((null >= d["sw"]).mean())
        ok = bool(nwin(Tk, FIRST) >= 100 and nwin(Tk, SECOND) >= 100 and d["s0"] >= 0.5 and d["s1"] >= 0.7
                  and d["blend"] > ss.CHIM_SH and s2 > 0 and p <= 0.05)
        x = d["x"]
        j = pd.concat([x, btc_ret], axis=1).dropna()
        cbt = j.iloc[:, 0].corr(j.iloc[:, 1])
        ann, worst = ss.ann_d(x), ss.dd(x)
        fit = bool(cbt <= 0.30 and worst < 0 and ann / abs(worst) >= 1.7)
        if k == "PLAIN":
            plain_sw = d["sw"]
        res[k] = dict(ok=ok, sw=d["sw"], p=p, s2=s2, null50=float(np.median(null)), null95=float(np.quantile(null, 0.95)),
                      cbt=cbt, ann=ann, worst=worst, fit=fit, x=x, T=Tk, g=g)
    if quiet:
        return res
    show("  PLAIN at the level", *row_series(P, T, "PLAIN", stop=True))
    show("  PLAIN, 35 bp/side", *row_series(P, T, "PLAIN", cost=35.0))
    show("  PUSH (dropped)", *row_series(P, S["PUSH"], "PLAIN"))
    show("  LOUD (dropped)", *row_series(P, S["LOUD"], "PLAIN"))
    print()
    for k in JUDGED:
        r = res[k]
        if "x" not in r:
            continue
        print(f"  {k:<10} 2x costs {r['s2']:+.2f} | luck: random median {r['null50']:+.2f}, 95th {r['null95']:+.2f}, real"
              f" {r['sw']:+.2f}, share at or above {r['p']:.3f} | at 10% vol {r['ann']*100:+.1f}% a year, worst"
              f" {r['worst']*100:.0f}%, ratio {r['ann']/abs(r['worst']):.2f} | Bitcoin correlation {r['cbt']:+.2f}")
    print("  EFFECT (average trade before costs above the row's round trip, t >= 2 on daily totals, luck share <= 0.05): "
          + " | ".join(
              f"{k} {'CONFIRMED' if (res[k]['g'].mean()*1e4 > (40 if k == 'MINUS_BTC' else 20) and tot_t(res[k]['g'], res[k]['T'].date) >= 2 and res[k]['p'] <= 0.05) else 'no'}"
              for k in JUDGED if 'x' in res[k]))
    print("\n  by year, % at 10% vol:  " + "  ".join(f"{k:>10}" for k in JUDGED))
    for y in range(2021, 2027):
        vals = []
        for k in JUDGED:
            x = res[k].get("x")
            xs = x[x.index.year == y] if x is not None else []
            vals.append(f"{((1 + xs).prod() - 1) * 100:+10.1f}" if len(xs) else "       n/a")
        print(f"    {y}                " + "  ".join(vals))
    bc = T.groupby("coin").g.agg(["size", "mean"]).sort_values("size", ascending=False)
    print("\n  PLAIN by coin (trades, bp before costs): " + "  ".join(
        f"{c[:-4]} {int(v['size'])} {v['mean']*1e4:+.0f}" for c, v in bc.head(24).iterrows()))
    print("\n  pass = >= 100 trades per window AND Sharpe >= 0.5 (2021-03 -> 2023-12) AND >= 0.7 (2024-01 -> 2026-10)"
          " AND blend with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs AND luck share <= 0.05")
    v = []
    for k in JUDGED:
        r = res[k]
        tag = "PASS" if r["ok"] else "FAIL"
        if r["ok"] and k in ("NO_PUSH", "QUIET") and not (r["sw"] > plain_sw):
            tag = "PASS (no better than PLAIN)"
        if r["ok"]:
            tag += f", goal fit {'yes' if r['fit'] else 'NO'}"
        v.append(f"{k} {tag}")
    print("  VERDICT: " + " | ".join(v))
    return res


def counts(P):
    T = find_trades(P)
    print(f"  COUNTS ONLY, no returns. {T.coin.nunique()} coins, {len(T):,} breaks {T.date.min().date()} -> {T.date.max().date()}")
    print(f"  per window: {nwin(T, FIRST)} / {nwin(T, SECOND)};  by year: "
          + " ".join(f"{y}:{n}" for y, n in T.date.dt.year.value_counts().sort_index().items()))
    print("  taker-buy share of the breaking hour: " + " ".join(
        f"q{int(q*100)}={T.share.quantile(q):.3f}" for q in (0.1, 0.25, 0.5, 0.75, 0.9)))
    for th in (0.48, 0.50, 0.52):
        s = T[T.share <= th]
        print(f"    share <= {th}: {len(s)} trades ({nwin(s, FIRST)} / {nwin(s, SECOND)})")
    print("  7-day / 30-day volatility before the break: " + " ".join(
        f"q{int(q*100)}={T.q.quantile(q):.2f}" for q in (0.1, 0.25, 0.5, 0.75, 0.9)))
    for th in (0.6, 0.75, 0.9):
        s = T[T.q <= th]
        print(f"    ratio <= {th}: {len(s)} trades ({nwin(s, FIRST)} / {nwin(s, SECOND)})")
    print("  break hour (UTC): " + " ".join(f"{h}:{n}" for h, n in T.j.value_counts().sort_index().items()))
    print("  most traded: " + " ".join(f"{c[:-4]}:{n}" for c, n in T.coin.value_counts().head(20).items()))


# ------------------------------------------------------------------ fake data
def fake(seed, k_cont=0.0, only_no_push=False, n_alts=12):
    """Bitcoin, Ether and n_alts fake coins: hourly bars with a shared market move, a taker-buy
    share that leans with each hour's return, and constant relative volumes. k_cont: after a
    coin's breaking hour the rest of its day drifts up by k_cont x its expected move (its own
    move, not the market's). only_no_push: that drift only when the breaking hour's taker-buy
    share is at or under THRESH_PUSH."""
    rng = np.random.default_rng(seed)
    nd = (D1 - D0).days
    mkt = rng.normal(0, 0.006, (nd, 24))
    names = list(LEAD) + [f"A{i:02d}USDT" for i in range(n_alts)]
    P = dict(days=pd.date_range(D0, periods=nd), coins={}, top={})
    for ci, name in enumerate(names):
        own = 0.0 if name == LEAD[0] else 0.007 + 0.004 * rng.random()
        r = mkt + rng.normal(0, 1, (nd, 24)) * own
        share = np.clip(0.5 + 0.02 * r / 0.009 + rng.normal(0, 0.03, (nd, 24)), 0.05, 0.95)
        wig = np.abs(rng.normal(0, 0.002, (nd, 24)))
        level = 5e7 * np.exp(rng.normal(0, 1.0)) * (20 if name in LEAD else 1)
        qv = level * np.exp(rng.normal(0, 0.4, (nd, 24)))
        o, hi, c = (np.zeros((nd, 24)) for _ in range(3))
        px, closes = 100.0, [100.0]
        for d in range(nd):
            path = px * np.cumprod(1 + r[d])
            op = np.concatenate([[px], path[:-1]])
            h = np.maximum(op, path) * (1 + wig[d])
            if k_cont and name not in LEAD and len(closes) > 31:
                sig = np.std(np.diff(np.log(closes[-31:])), ddof=1) * SCALE
                ceil = px * (1 + sig)
                over = np.flatnonzero(h > ceil)
                if op[0] < ceil and len(over) and over[0] <= 22:
                    j = int(over[0])
                    if not only_no_push or share[d, j] <= THRESH_PUSH:
                        r[d, j + 1:] += k_cont * sig / (23 - j)
                        path = px * np.cumprod(1 + r[d])
                        op = np.concatenate([[px], path[:-1]])
                        h = np.maximum(op, path) * (1 + wig[d])
            o[d], hi[d], c[d] = op, h, path
            px = path[-1]
            closes.append(px)
        P["coins"][name] = dict(o=o, hi=hi, c=c, qv=qv, tb=qv * share)
    V = pd.DataFrame({n: m["qv"].sum(axis=1) for n, m in P["coins"].items()})
    med = V.rolling(30, min_periods=20).median().shift(1)
    med[list(LEAD)] = np.nan
    top = (med.rank(axis=1, ascending=False) <= TOP).to_numpy()
    for i, n in enumerate(V.columns):
        P["top"][n] = top[:, i]
    return P


def smoke():
    def verdicts(res):
        return " | ".join(f"{k} {'PASS' if res[k]['ok'] else 'fail'} ({res[k]['sw']:+.2f}, luck {res[k]['p']:.2f})" for k in JUDGED)
    print("===== SMOKE 1: NOISE (all four should fail)")
    report(fake(1), n_luck=60)
    print("\n===== SMOKE 2: PLANTED own-coin continuation after every break (PLAIN and MINUS_BTC should PASS)")
    print("  " + verdicts(report(fake(1, k_cont=0.5), quiet=True, n_luck=60)))
    print("\n===== SMOKE 3: PLANTED continuation only after no-push breaks (NO_PUSH should PASS and beat PLAIN)")
    r = report(fake(1, k_cont=0.9, only_no_push=True), quiet=True, n_luck=60)
    print("  " + verdicts(r) + f"   NO_PUSH beats PLAIN: {r['NO_PUSH']['sw'] > r['PLAIN']['sw']}")
    print("\n===== SMOKE 4: false-pass count on 6 noise histories x 4 rows")
    fp = 0
    for s in range(40, 46):
        r = report(fake(s), quiet=True, n_luck=40)
        fp += sum(r[k]["ok"] for k in JUDGED)
        print(f"    history {s}: " + verdicts(r))
    print(f"  false passes: {fp} of 24")


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "counts", "run"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.counts or a.run:
        syms, load = cb.cache()
        P = prepare(syms, load)
        return counts(P) if a.counts else report(P)
    ap.print_help()


if __name__ == "__main__":
    main()
