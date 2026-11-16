#!/usr/bin/env python3
"""
majors_confirm.py -- ONE question: does the "breakout ride" from majors_screen.py
(buy a 20-day closing high, sell a 10-day closing low, on the 10 most-traded
coins) hold up on years nobody has looked at?

In MAJORS (2021-06 .. 2025-10) it made +35% a year, Sharpe 1.05, but the luck
test said 18%: not proven. This runs the SAME row, nothing changed, on
2018-01-01 .. 2020-12-31 (Binance hourly, fetched here into a separate folder;
2017-08 .. 2017-12 is warm-up only).

Everything comes from majors_screen.py: universe rule, slots, the breakout
row, 0.10% a side, the shuffle test. Only one thing is new and it is about
data, not rules: an hour in which NO coin on the exchange traded is an exchange
outage, not a delisting, and is bridged with the last price.

VERDICT (pre-stated; prereg/MAJORS_CONFIRM_PREREG.md) -- one row, one look:
  CONFIRMED = Sharpe >= 0.7
          AND profit in both halves (2018-01 .. 2019-06, 2019-07 .. 2020-12)
          AND Sharpe > 0 at double costs
          AND profit > HOLD's profit scaled to the same average amount invested
          AND the row beats 95% of 200 shuffled runs (hourly moves re-dealt,
              each coin's calm / wild periods kept).
  Anything else = NOT CONFIRMED.

RUN (repo root):
    python3.10 scripts/majors_confirm.py --smoke
    python3.10 scripts/majors_confirm.py --fetch        # resumable; re-run until done
    python3.10 scripts/majors_confirm.py --status       # coverage only, no returns
    python3.10 scripts/majors_confirm.py --run [--budget N] | tee logs/majors_confirm.txt
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_binance as cb
import majors_screen as mj

EARLY = os.path.join(cb.ROOT, "data", "binance_1h_early")
OUT = os.path.join(cb.ROOT, "out")
RESULT = os.path.join(OUT, "majors_confirm.json")
CKPT = os.path.join(OUT, "majors_confirm.ckpt.json")
ROW = "breakout"

CFG = dict(mj.CFG, h_first=cb.hour_of("2017-08-01"), h_judge=cb.hour_of("2018-01-01"),
           h_hold=cb.hour_of("2021-01-01"), h_end=cb.hour_of("2021-01-01"))


def early_cache():
    done = os.path.join(EARLY, "done")
    syms = sorted(f[:-4] for f in os.listdir(EARLY) if f.endswith(".npz")
                  and os.path.exists(os.path.join(done, f[:-4]))) if os.path.isdir(done) else []
    if not syms:
        sys.exit("no early data yet -- run: python3.10 scripts/majors_confirm.py --fetch")
    return syms, lambda s: dict(np.load(os.path.join(EARLY, s + ".npz")))


def bridge(syms, load, cfg):
    """Hours in which no coin at all traded = the exchange was down. Give every
    coin a flat bar for those hours so the outage is not read as a delisting."""
    T = cfg["h_end"] - cfg["h_first"]
    alive, raw = np.zeros(T, bool), {}
    for s in syms:
        raw[s] = a = load(s)
        gi = a["h"] - cfg["h_first"]
        alive[gi[(gi >= 0) & (gi < T)]] = True
    seen = np.flatnonzero(alive)
    down = cfg["h_first"] + np.flatnonzero(~alive)
    down = down[(down > cfg["h_first"] + seen[0]) & (down < cfg["h_first"] + seen[-1])] if len(seen) else down[:0]

    def load2(s):
        a = raw[s]
        h = a["h"]
        add = down[(down > h[0]) & (down < h[-1])]
        if not len(add):
            return a
        last = np.searchsorted(h, add) - 1                    # last real bar before each missing hour
        hh = np.r_[h, add]
        order = np.argsort(hh, kind="stable")
        out = {k: np.r_[v, a["c"][last] if k in ("o", "hi", "c") else np.zeros(len(add))][order]
               for k, v in a.items() if k != "h"}
        out["h"] = hh[order]
        return out
    return load2, down


def evaluate(P, lo, hi, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    say = (lambda *a: None) if quiet else print
    mid = lo + (hi - lo) // 48 * 24
    pnl, expo, hold, hold_x = mj.run_rows(P["C"], P["E"], cfg)
    g = pnl[ROW]
    s, a, b, h = mj.stats(g, lo, hi), mj.stats(g, lo, mid), mj.stats(g, mid, hi), mj.stats(hold, lo, hi)
    s2 = mj.stats(mj.run_rows(P["C"], P["E"], cfg, 2 * cfg["cost_side"])[0][ROW], lo, hi)["sharpe"]
    s35 = mj.stats(mj.run_rows(P["C"], P["E"], cfg, 0.0035)[0][ROW], lo, hi)["sharpe"]
    x = float(expo[ROW][lo:hi].mean() / max(hold_x[lo:hi].mean(), 1e-9))
    say(f"\ncoins ever in the top {cfg['top']}: {len(P['syms'])}   days judged: {(hi - lo) // 24}")
    say(f"\nHOLD (not judged):  {100 * h['ann']:+.1f}% a year, Sharpe {h['sharpe']:+.2f}, worst drop {100 * h['worst']:.0f}%, "
        f"total {100 * h['total']:+.1f}%")
    say(f"BREAKOUT:           {100 * s['ann']:+.1f}% a year, Sharpe {s['sharpe']:+.2f}, worst drop {100 * s['worst']:.0f}%, "
        f"total {100 * s['total']:+.1f}%")
    say(f"  invested on average {100 * x:.0f}% of what HOLD has invested; HOLD at that size made {100 * x * h['total']:+.1f}%")
    say(f"  first half {100 * a['total']:+.1f}%   second half {100 * b['total']:+.1f}%   "
        f"Sharpe at double costs {s2:+.2f}   at 0.35% a side {s35:+.2f}")
    d0 = (cfg["h_first"] + lo) // 24
    days = pd.to_datetime((d0 + np.arange((hi - lo) // 24)) * 86400, unit="s")
    dg = g[lo:hi][:(hi - lo) // 24 * 24].reshape(-1, 24).sum(1)
    dh = hold[lo:hi][:(hi - lo) // 24 * 24].reshape(-1, 24).sum(1)
    say("  by year (breakout / HOLD): " + "   ".join(
        f"{y} {100 * (np.prod(1 + dg[days.year == y]) - 1):+.0f}% / {100 * (np.prod(1 + dh[days.year == y]) - 1):+.0f}%"
        for y in np.unique(days.year)))
    best = []
    mark = [len(P["syms"]), round(s["sharpe"], 6), cfg["perms"]]
    if ckpt and os.path.exists(ckpt):
        saved = json.load(open(ckpt))
        if saved["mark"] != mark:
            sys.exit("checkpoint does not match this data/config -- stop and look.")
        best = saved["best"]
    t0 = time.time()
    for i in range(len(best), cfg["perms"]):
        if budget and time.time() - t0 > budget:
            json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
            say(f"\nshuffle test {len(best)}/{cfg['perms']} done -- run again to continue")
            return dict(unfinished=True, done=len(best))
        Cs = mj.shuffled(P["C"], cfg, np.random.default_rng([seed, i]))
        best.append(mj.stats(mj.run_rows(Cs, P["E"], cfg)[0][ROW], lo, hi)["sharpe"])
    if ckpt:
        json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
    best = np.array(best)
    p = (1 + int((best >= s["sharpe"]).sum())) / (1 + len(best))
    legs = {"Sharpe >= 0.7": s["sharpe"] >= cfg["min_sharpe"],
            "profit in both halves": a["total"] > 0 and b["total"] > 0,
            "Sharpe > 0 at double costs": s2 > 0,
            "beats HOLD at the same size": s["total"] > x * h["total"],
            "beats 95% of shuffled runs": p <= cfg["alpha"]}
    say(f"\nluck test: shuffled runs scored {np.median(best):+.2f} typically, {np.quantile(best, 0.95):+.2f} at the 95% mark; "
        f"chance of this by luck {p:.3f}")
    for k, v in legs.items():
        say(f"  [{'yes' if v else 'NO '}] {k}")
    passed = bool(all(legs.values()))
    say("\n" + ("CONFIRMED." if passed else "NOT CONFIRMED."))
    return dict(passed=passed, legs={k: bool(v) for k, v in legs.items()}, p=float(p), **s,
                half1=a["total"], half2=b["total"], sharpe2x=s2, sharpe35=s35, invested=x, hold=h,
                null95=float(np.quantile(best, 0.95)), null_median=float(np.median(best)))


# ------------------------------------------------------------------ smoke
def smoke(seeds):
    base = dict(CFG, h_first=cb.hour_of("2026-01-01"))
    cfg = dict(base, h_judge=base["h_first"] + 120 * 24, h_hold=base["h_first"] + 420 * 24,
               h_end=base["h_first"] + 420 * 24, perms=60, up_h=1200)
    lo, hi = cfg["h_judge"] - cfg["h_first"], cfg["h_hold"] - cfg["h_first"]
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")

    def run(coins):
        syms = sorted(coins)
        load, down = bridge(syms, lambda s: coins[s], cfg)
        return mj.prepare(syms, load, cfg), down
    print("1) an exchange outage is bridged; a single coin's hole still ends that coin")
    coins = mj.synth(0, cfg)
    cut = {s: {k: np.r_[v[:5000], v[5030:]] for k, v in a.items()} for s, a in coins.items()}   # 30h, every coin
    v = cut["C03USDT"]
    keep = np.r_[np.arange(0, 7000), np.arange(7040, len(v["h"]))]                               # 40h, one coin
    cut["C03USDT"] = {k: x[keep] for k, x in v.items()}
    P, down = run(cut)
    check("the 30-hour outage is found and no coin is split by it; the one-coin hole splits that coin only",
          len(down) == 30 and [s for s in P["syms"] if "#" in s] == ["C03USDT#2"])
    Q, _ = run(coins)
    i, j = P["syms"].index("C05USDT"), Q["syms"].index("C05USDT")
    check("during the outage the price is held flat, and the rest of the series is untouched",
          np.all(P["C"][i, 5000:5030] == Q["C"][j, 4999]) and np.array_equal(P["C"][i, 5030:], Q["C"][j, 5030:]))
    print(f"2) fake data with no pattern ({seeds} runs): should come in under 5% about 1 time in 20")
    ps = [evaluate(run(mj.synth(300 + s, cfg))[0], lo, hi, cfg, seed=s, quiet=True) for s in range(seeds)]
    n05 = sum(r["p"] <= 0.05 for r in ps)
    print(f"     luck-test results at or under 5%: {n05} of {seeds}; under 20%: {sum(r['p'] <= 0.2 for r in ps)}; "
          f"confirmed outright: {sum(r['passed'] for r in ps)}")
    check("false-pass rate is not inflated", n05 <= max(1, int(0.2 * seeds)))
    print("3) planted trends must be confirmed")
    r = evaluate(run(mj.synth(8, cfg, plant="trend"))[0], lo, hi, cfg, quiet=True)
    check(f"planted trends -> CONFIRMED (Sharpe {r['sharpe']:+.2f}, p {r['p']:.3f})", r["passed"])
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "run", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=6)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--budget", type=int, default=0)
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    if a.fetch:
        cb.DIR = EARLY                                         # same downloader, separate folder
        return cb.fetch(dict(h_first=CFG["h_first"], h_end=CFG["h_end"]), 0, a.workers)
    syms, load = early_cache()
    load, down = bridge(syms, load, CFG)
    P = mj.prepare(syms, load, CFG)
    lo, hi = CFG["h_judge"] - CFG["h_first"], CFG["h_hold"] - CFG["h_first"]
    if a.status:
        d = pd.to_datetime(down * 3600, unit="s")
        print(f"coins on disk: {len(syms)}   ever in the top {CFG['top']}: {len(P['syms'])}")
        print(f"exchange-outage hours bridged: {len(down)}" + (f"  ({d.min():%Y-%m-%d} .. {d.max():%Y-%m-%d})" if len(down) else ""))
        print("coins split by their own hole > 24h:", [s for s in P["syms"] if "#" in s])
        n = P["E"][:, lo:hi].sum(0)
        print(f"coins allowed new buys per hour in the judged window: min {n.min()}, median {int(np.median(n))}, max {n.max()}")
        first = np.flatnonzero(P["E"].any(0))
        print("first hour with any coin in the universe:", pd.to_datetime((CFG["h_first"] + first[0]) * 3600, unit="s"))
        return
    if a.run:
        if os.path.exists(RESULT) and not a.force:
            sys.exit("already run once (out/majors_confirm.json). One look only.")
        os.makedirs(OUT, exist_ok=True)
        res = evaluate(P, lo, hi, CFG, ckpt=CKPT, budget=a.budget or None)
        if res.get("unfinished"):
            return
        json.dump(dict(res, coins=P["syms"], outage_hours=int(len(down)), cfg=CFG, forced=a.force),
                  open(RESULT, "w"), indent=1)


if __name__ == "__main__":
    main()
