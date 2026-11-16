"""
play_orb_tick.py -- PLAY_ORB_TICK: the opening breakout on the 20 busiest stocks, LONG AND SHORT,
re-judged with trade-by-trade (tick) data. NEW TEST, PRE-REGISTERED 2026-11-16 before any tick was
downloaded. No tuning after results.

Why: play_orb.py (1-minute bars) failed long-only, and showed two things 1-minute bars cannot settle:
  (a) in 2,639 of 41,376 breakouts the entry minute touched the stop but closed back above it. If the
      dip came BEFORE the fill the trade lives (and those trades carried the whole profit); if AFTER,
      it was stopped out. (b) what a stop order really fills at. This test measures both.
Blake asked for the long-and-short version (the paper's strategy), so that is the judged row here.
Picks, setups, stops, sizing and exits are exactly play_orb.py's. Only fills and costs change.

Tick rules (trades from Alpaca SIP; a trade can TRIGGER a stop order only if it is a regular
round-lot print, conditions within {@, F}; odd lots (I) count for fill prices only; all others ignored)
  1. RESOLVE the 2,639 doubtful entries: trigger = first triggering trade beyond the breakout level in
     the entry minute. Stopped if any later triggering trade in that minute reaches the stop
     (level -/+ 10% of ATR). Not stopped -> the trade continues as under the 1-minute "close" rule.
     If the entry minute cannot be matched to its ticks, the trade counts as STOPPED.
  2. MEASURE slippage on 1,000 breakouts drawn at random (seed 7) from the other 38,737:
     entry fill = the WORST price traded in the second after the trigger (highest for a buy, lowest
     for a sell; next trade if none in that second); stop fill = the worst price in the second after
     the first triggering trade through the stop. Slippage = fill vs the price play_orb.py assumed.
     The two averages (each floored at 1 bp) are charged on EVERY trade: entry on all, stop on
     stop-outs; exits at the close pay 1 bp. Commission $0.0035 a share as before.
JUDGED ROW (one): LONG+SHORT.
PASS (all): Sharpe >= 0.5 in 2017-02 -> 2021-10; >= 0.7 in 2021-11 -> 2026-05; 50/50 equal-risk
  monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at twice the measured slippage.
Control (must NOT pass): RANDOM_TIME (play_orb.py's random-minute long entries) at the same costs.
Info rows: long only, short only, average-price fills instead of worst-price.
NOT modelled (stated now): whether shares can be borrowed to short a news stock at 9:35, and size --
  the report prints how big a 20% position is next to the first five minutes' trading.

Run (repo root; ALPACA keys needed for the fetch only):
    python3.10 scripts/archive/play_orb_tick.py --smoke
    python3.10 scripts/archive/play_orb_tick.py fetch      # resumable, ~30 minutes
    python3.10 scripts/archive/play_orb_tick.py | tee logs/archive/play_orb_tick.txt
"""
import argparse
import glob
import os
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import play_orb as po  # noqa: E402
import structural_screen as ss  # noqa: E402

DIR = po.DIR
TDIR = os.path.join(DIR, "ticks")
N_SAMPLE, SEED, FLOOR, EOD_SLIP = 1000, 7, 0.0001, 0.0001
TRIG, FILL = {"@", "F"}, {"@", "F", "I"}
WINS = po.WINS


# ================================================================== plan (from the 1-minute bars)
def sim2(side, level, atr, o, h, l, c):
    """play_orb.sim (close rule) with bar numbers. Prices come back in real terms."""
    if side < 0:
        o, h, l, c, level = -o, -l, -h, -c, -level
    trig = np.flatnonzero(h > level)
    if not len(trig):
        return None
    i = int(trig[0])
    gap = bool(o[i] > level)
    entry = o[i] if gap else level
    stop = entry - po.STOP_ATR * atr
    amb = bool((not gap) and l[i] <= stop and c[i] > stop)
    hit = (l[i] <= stop) if gap else (c[i] <= stop)
    if hit:
        j, ex, kind = i, stop, "stop"
    else:
        later = np.flatnonzero(l[i + 1:] <= stop)
        if len(later):
            j = int(i + 1 + later[0])
            ex, kind = (o[j], "gapstop") if o[j] < stop else (stop, "stop")
        else:
            j, ex, kind = len(c) - 1, c[-1], "eod"
    amb = amb and kind != "stop"          # stopped later at the same price either way: nothing to resolve
    s = -1.0 if side < 0 else 1.0
    bar = lambda k: (s * o[k], s * (h[k] if side > 0 else l[k]), s * (l[k] if side > 0 else h[k]), s * c[k])  # noqa
    return dict(i=i, j=j, gap=gap, amb=amb, entry=s * entry, stop=s * stop, x=s * ex, kind=kind,
                bi=bar(i), bj=bar(j))


def plan():
    p = os.path.join(DIR, "tick_plan.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    P = po.picks()
    key = {(r.day, r.sym): r for r in P.itertuples()}
    rows = []
    for day, sym, o, h, l, c in po.real_minutes():
        r = key.get((day, sym))
        if r is None or len(c) < 30 or r.c == r.o or not np.isfinite(r.atr):
            continue
        side = 1 if r.c > r.o else -1
        level = r.h if side > 0 else r.l
        a = sim2(side, level, r.atr, o, h, l, c)
        if a is None:
            continue
        rows.append((day, sym, side, r.atr, level, a["i"], a["j"], a["gap"], a["amb"], a["entry"], a["stop"],
                     a["x"], a["kind"]) + a["bi"] + a["bj"])
    D = pd.DataFrame(rows, columns=["day", "sym", "side", "atr", "level", "i", "j", "gap", "amb", "entry", "stop",
                                    "x", "kind", "oi", "hi", "li", "ci", "oj", "hj", "lj", "cj"])
    rest = D.index[~D["amb"]]
    D["samp"] = False
    D.loc[np.random.default_rng(SEED).choice(rest, size=min(N_SAMPLE, len(rest)), replace=False), "samp"] = True
    D.to_parquet(p)
    return D


def jobs(D):
    """Minutes whose ticks are needed: (day, sym, bar number, bar high, bar low)."""
    need = D[D["amb"] | D["samp"]]
    out = {(r.day, r.sym, int(r.i)): (r.hi, r.li) for r in need.itertuples()}
    for r in D[D["samp"] & D["kind"].isin(["stop", "gapstop"]) & (D["j"] != D["i"])].itertuples():
        out[(r.day, r.sym, int(r.j))] = (r.hj, r.lj)
    return out


# ================================================================== fetch
class Ticks(po.Api):
    def call(self, url, prm):
        import requests
        for k in range(8):
            with self.lock:
                wait = self.next - time.time()
                self.next = max(self.next, time.time()) + self.gap
                self.n += 1
            if wait > 0:
                time.sleep(wait)
            try:
                r = requests.get(url, headers=self.h, params=prm, timeout=60)
            except Exception:  # noqa: BLE001
                time.sleep(2 + 2 * k)
                continue
            if r.status_code == 200:
                return r.json()
            if r.status_code in (400, 404, 422):
                return {}
            time.sleep(4 + 3 * k if r.status_code == 429 else 2 + 2 * k)
        return {}

    def trades(self, sym, t0):
        prm = {"start": t0.isoformat(), "end": (t0 + pd.Timedelta(seconds=59, milliseconds=999)).isoformat(),
               "limit": 10000, "feed": "sip"}
        out, tok = [], None
        for _ in range(12):
            j = self.call(f"https://data.alpaca.markets/v2/stocks/{sym}/trades", dict(prm, page_token=tok) if tok else prm)
            out += j.get("trades") or []
            tok = j.get("next_page_token")
            if not tok:
                break
        return out

    def bar_times(self, sym, day):
        j = self.call(f"https://data.alpaca.markets/v2/stocks/{sym}/bars",
                      {"timeframe": "1Min", "start": po.ts(day, "09:35:00"), "end": po.ts(day, "15:59:59"),
                       "limit": 10000, "adjustment": "raw", "feed": "sip"})
        return [pd.Timestamp(x["t"]) for x in (j.get("bars") or [])]


def to_rows(tr):
    rows = []
    for x in tr:
        c = {y for y in (x.get("c") or []) if y.strip()}     # NYSE-listed tapes mark a regular trade with a blank
        e = 1 if c <= TRIG else (2 if c <= FILL else 0)
        if e:
            rows.append((pd.Timestamp(x["t"]).value, float(x["p"]), int(x["s"]), e))
    return rows


def matches(rows, hi, lo):
    p = [r[1] for r in rows if r[3] == 1]
    return bool(p) and abs(max(p) - hi) <= 0.0101 and abs(min(p) - lo) <= 0.0101


def fetch(budget):
    os.makedirs(TDIR, exist_ok=True)
    D = plan()
    J = jobs(D)
    done = set()
    for f in glob.glob(os.path.join(TDIR, "*.parquet")):
        k = pd.read_parquet(f, columns=["day", "sym", "idx", "ok"]).drop_duplicates()
        done |= {(a, b, int(c)) for a, b, c, o in k.itertuples(index=False) if o}   # unmatched minutes are retried
    todo = sorted(k for k in J if k not in done)
    api, deadline = Ticks(), time.time() + budget

    def one(k):
        if time.time() > deadline:
            return None
        day, sym, idx = k
        hi, lo = J[k]
        t0 = pd.Timestamp(f"{pd.Timestamp(day).date()} 09:35", tz=po.NY) + pd.Timedelta(minutes=idx)
        rows = to_rows(api.trades(sym, t0))
        ok = matches(rows, hi, lo)
        if not ok:                                   # a quiet minute earlier in the day shifted the count
            bt = api.bar_times(sym, day)
            if idx < len(bt) and bt[idx] != t0.tz_convert("UTC"):
                rows2 = to_rows(api.trades(sym, bt[idx]))
                if matches(rows2, hi, lo) or not rows:
                    rows, ok = rows2, matches(rows2, hi, lo)
        return [(day, sym, idx, ok) + r for r in rows] or [(day, sym, idx, False, 0, np.nan, 0, 0)]
    part = len(glob.glob(os.path.join(TDIR, "*.parquet")))
    with ThreadPoolExecutor(8) as ex:
        for a in range(0, len(todo), 120):
            if time.time() > deadline:
                break
            res = list(ex.map(one, todo[a:a + 120]))
            rows = [r for rr in res if rr for r in rr]
            if rows:
                pd.DataFrame(rows, columns=["day", "sym", "idx", "ok", "t", "p", "s", "e"]).to_parquet(
                    os.path.join(TDIR, f"part_{part:04d}_{int(time.time())}.parquet"))
                part += 1
    seen, good = set(), set()
    for f in glob.glob(os.path.join(TDIR, "*.parquet")):
        for a_, b_, c_, o_ in pd.read_parquet(f, columns=["day", "sym", "idx", "ok"]).drop_duplicates().itertuples(index=False):
            seen.add((a_, b_, int(c_)))
            if o_:
                good.add((a_, b_, int(c_)))
    print(f"  tick minutes: {len(seen)}/{len(J)} fetched, {len(good)} matched their bar ({api.n} requests this run)")


# ================================================================== tick analysis
def read_minute(tk, r, idx):
    """-> (q, t, e) arrays for one minute, prices times side; None if missing."""
    g = tk.get((r.day, r.sym, int(idx)))
    if g is None or not g[3]:
        return None
    return r.side * g[1], g[0], g[2]


def entry_look(r, q, t, e):
    """-> (trigger position, worst fill, average fill) in q-space, or None."""
    lv = r.side * r.level
    cand = np.flatnonzero(e == 1) if r.gap else np.flatnonzero((e == 1) & (q > lv))
    if not len(cand):
        return None
    k = int(cand[0])
    return (k,) + fill_after(q, t, k, worst=np.max)


def fill_after(q, t, k, worst):
    w = np.flatnonzero((np.arange(len(q)) > k) & (t <= t[k] + 1_000_000_000))
    if not len(w):
        w = np.arange(k + 1, min(k + 2, len(q)))
    if not len(w):
        return q[k], q[k]
    return worst(q[w]), float(np.mean(q[w]))


def analyse(D, tk):
    """Adds: res (stopped | alive | unmatched) for doubtful entries; slippage samples."""
    res, se_w, se_a, sx_w, sx_a = {}, [], [], [], []
    for r in D[D["amb"]].itertuples():
        m = read_minute(tk, r, r.i)
        look = entry_look(r, *m) if m else None
        if look is None:
            res[r.Index] = "unmatched"
            continue
        q, t, e = m
        k = look[0]
        after = (np.arange(len(q)) > k) & (e == 1)
        res[r.Index] = "stopped" if (q[after] <= r.side * r.stop).any() else "alive"
    for r in D[D["samp"]].itertuples():
        m = read_minute(tk, r, r.i)
        look = entry_look(r, *m) if m else None
        if look is None:
            continue
        q, t, e = m
        k, fw, fa = look
        base = abs(r.entry)
        se_w.append((fw - r.side * r.entry) / base)
        se_a.append((fa - r.side * r.entry) / base)
        if r.kind in ("stop", "gapstop"):
            if r.j == r.i:
                q2, t2, e2, lo = q, t, e, k
            else:
                m2 = read_minute(tk, r, r.j)
                if m2 is None:
                    continue
                q2, t2, e2, lo = m2[0], m2[1], m2[2], -1
            ok = (np.arange(len(q2)) > lo) & (e2 == 1)
            if r.kind == "stop":
                ok &= q2 <= r.side * r.stop
            cand = np.flatnonzero(ok)
            if not len(cand):
                continue
            fw2, fa2 = fill_after(q2, t2, int(cand[0]), worst=np.min)
            sx_w.append((r.side * r.x - fw2) / base)
            sx_a.append((r.side * r.x - fa2) / base)
    return pd.Series(res), map(np.array, (se_w, se_a, sx_w, sx_a))


def book(D, res, slip_e, slip_x, days, sides=(1, -1), mult=1.0):
    d = D[D["side"].isin(sides)].copy()
    dead = d.index.isin(res.index[res != "alive"]) & d["amb"]
    d.loc[dead, "x"], d.loc[dead, "kind"] = d.loc[dead, "stop"], "stop"
    stopped = d["kind"].isin(["stop", "gapstop"])
    net = d["side"] * (d["x"] / d["entry"] - 1) - mult * slip_e - np.where(stopped, mult * slip_x, EOD_SLIP) \
        - 2 * po.COMM / d["entry"]
    wgt = np.minimum(po.RISK / (po.STOP_ATR * d["atr"] / d["entry"]), po.CAP)
    return (wgt * net).groupby(d["day"]).sum().reindex(days).fillna(0.0), net


def report(D, res, samples, days, T=None, P=None):
    se_w, se_a, sx_w, sx_a = samples
    n = res.value_counts()
    print(f"  doubtful entries: {len(res):,} -> really stopped {n.get('stopped', 0):,} "
          f"({n.get('stopped', 0) / max(len(res), 1) * 100:.0f}%), alive {n.get('alive', 0):,}, "
          f"not matched to ticks (counted as stopped) {n.get('unmatched', 0):,}")
    bp = lambda a: f"{np.mean(a)*1e4:+.1f} bp (median {np.median(a)*1e4:+.1f}, n {len(a)})" if len(a) else "n/a"  # noqa
    print(f"  measured slippage, worst price in the next second: entry {bp(se_w)}; stop exit {bp(sx_w)}")
    print(f"  measured slippage, average price in the next second: entry {bp(se_a)}; stop exit {bp(sx_a)}")
    E, X = max(np.mean(se_w), FLOOR), max(np.mean(sx_w), FLOOR)
    Ea, Xa = max(np.mean(se_a), FLOOR), max(np.mean(sx_a), FLOOR)

    def row(name, extra="", **kw):
        x, net = book(D, res, kw.pop("e", E), kw.pop("x", X), days, **kw)
        d = ss.line(name, x, WINS, f"{len(net):6d} {(net > 0).mean()*100:4.0f}% {net.mean()*1e4:+6.1f}  {extra}")
        return d, x
    print(ss.HDR + "trades  win  bp/trade net")
    d, LS = row("LONG+SHORT (judged)")
    _, LS2 = row("L+S 2x slippage", mult=2.0)
    row("L+S average fills", "(info)", e=Ea, x=Xa)
    row("LONG only", "(info)", sides=(1,))
    row("SHORT only", "(info)", sides=(-1,))
    ok = bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(LS2) > 0)
    okc = False
    if T is not None:
        t = T[T["e_rand"].notna()]
        wgt = np.minimum(po.RISK / (po.STOP_ATR * t["atr"] / t["e_rand"]), po.CAP)
        c1 = lambda m: (wgt * (t["x_rand"] / t["e_rand"] - 1 - m * (E + X) - 2 * po.COMM / t["e_rand"])  # noqa
                        ).groupby(t["day"]).sum().reindex(days).fillna(0.0)
        dc = ss.line("ctl RANDOM_TIME", c1(1.0), WINS)
        okc = bool(dc["s0"] >= 0.5 and dc["s1"] >= 0.7 and dc["blend"] > ss.CHIM_SH and ss.sh_d(c1(2.0)) > 0)
    print("\n  by year, %:   LONG+SHORT")
    for y in sorted(set(days.year)):
        print(f"    {y}      {((1 + LS[LS.index.year == y]).prod() - 1)*100:+7.1f}")
    m = (1 + LS).groupby(LS.index.to_period("M")).prod() - 1
    print(f"  worst months: " + ", ".join(f"{p} {v*100:+.1f}%" for p, v in m.nsmallest(4).items())
          + f" | months down: {(m < 0).mean()*100:.0f}%")
    if P is not None:
        dv = (P["v"] * P["c"]).median()
        print(f"  size: a pick trades ${dv/1e6:.1f}M in its first 5 minutes (median); a 20% position is "
              f"{0.2e6/dv*100:.0f}% of that on a $1M account and {2e6/dv*100:.0f}% on $10M")
    print("\n  pass = LONG+SHORT Sharpe >= 0.5 (2017-02 -> 2021-10) AND >= 0.7 (2021-11 -> 2026-05) AND blend with"
          " CHIMERA > 1.42 AND whole Sharpe > 0 at twice the measured slippage")
    print(f"  VERDICT: LONG+SHORT {'PASS -> next: QuantConnect / paper confirmation' if ok else 'FAIL -> closed'}"
          + ("" if T is None else f" | control RANDOM_TIME {'PASSED (bad!)' if okc else 'fails (good)'}"))
    return ok


def load_ticks():
    tk = {}
    for f in sorted(glob.glob(os.path.join(TDIR, "*.parquet"))):
        g = pd.read_parquet(f)
        for (day, sym, idx), x in g.groupby(["day", "sym", "idx"], sort=False):
            x = x[x["e"] > 0].sort_values("t", kind="stable")
            new = (x["t"].values, x["p"].values, x["e"].values, bool(x["ok"].iloc[0]) if len(x) else False)
            old = tk.get((day, sym, int(idx)))
            if old is None or (new[3], len(new[0])) > (old[3], len(old[0])):      # keep the matched / fuller copy
                tk[(day, sym, int(idx))] = new
    return tk


def run():
    D = plan()
    tk = load_ticks()
    need = jobs(D)
    have = sum(1 for k in need if k in tk)
    print(f"  {len(D):,} breakouts; {int(D['amb'].sum()):,} doubtful entries; {int(D['samp'].sum()):,} sampled for slippage;"
          f" tick minutes on disk {have:,}/{len(need):,} ({sum(1 for k in need if k in tk and tk[k][3]):,} matched their bar)")
    if have < len(need):
        sys.exit("  ticks incomplete: run `fetch` again first")
    res, samples = analyse(D, tk)
    P = po.picks()
    days = pd.DatetimeIndex(sorted(po.universe()["day"].unique()))
    report(D, res, list(samples), days[days >= P["day"].min()], pd.read_parquet(os.path.join(DIR, "trades.parquet")), P)


# ================================================================== smoke
def smoke():
    """Fake ticks for fake breakouts: checks the resolver and the slippage meter, then the judge."""
    days = pd.bdate_range("2017-01-03", "2026-05-29")
    for label, edge, dip_after in (("NOISE (should FAIL)", 0.0, 0.5),
                                   ("PLANTED (winners real, dips come before the fill: should PASS)", 0.004, 0.0)):
        rng = np.random.default_rng(11)
        rows, tk = [], {}
        for d in days:
            for j in range(12):
                side = 1 if rng.random() < 0.5 else -1
                level, atr = 50.0, 1.5
                entry, stop = level, level - side * 0.15
                amb = rng.random() < 0.06
                win = rng.random() < 0.21
                after = amb and (rng.random() < dip_after)
                kind = "eod" if win else "stop"
                x = entry * (1 + side * (0.0113 + edge * 2)) if win else stop   # 0.0113: zero edge before costs
                sym = f"S{j}"
                base = [level - side * 0.05, level + side * 0.01, level + side * 0.02, level + side * 0.02]
                if amb:
                    base = ([level - side * 0.20] if not after else []) + base[:2] + ([level - side * 0.20] if after else []) + base[2:]
                t0 = pd.Timestamp(d).value
                tk[(d, sym, 0)] = (t0 + np.arange(len(base)) * 200_000_000, np.array(base), np.ones(len(base), int), True)
                if kind == "stop" and not amb:
                    tk[(d, sym, 5)] = (t0 + np.arange(3) * 200_000_000,
                                       np.array([stop + side * 0.02, stop - side * 0.0, stop - side * 0.01]), np.ones(3, int), True)
                rows.append((d, sym, side, atr, level, 0, 0 if amb else 5, False, amb, entry, stop, x, kind))
        D = pd.DataFrame(rows, columns=["day", "sym", "side", "atr", "level", "i", "j", "gap", "amb", "entry", "stop", "x", "kind"])
        D["samp"] = ~D["amb"] & (np.random.default_rng(1).random(len(D)) < 0.05)
        print(f"\n===== SMOKE {label}")
        res, samples = analyse(D, tk)
        report(D, res, list(samples), days)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="run", choices=["run", "fetch"])
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--budget", type=float, default=1e9)
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.cmd == "fetch":
        return fetch(a.budget)
    run()


if __name__ == "__main__":
    main()
