#!/usr/bin/env python3
"""
majors_screen.py -- two opposite ideas on the BIGGEST coins (BTC, ETH, SOL, ...):
  * the GRID from Blake's TikTok video (buy each step down, sell each step back up)
  * the TREND RIDE that the research says belongs on big liquid coins
Which one, if either, makes money for a reason other than "it was long crypto"?

DATA: Binance hourly history already on disk (data/binance_1h).
UNIVERSE (decided each day from the past only): the 10 most-traded USDT coins
(median daily dollars over the prior 30 days), no stablecoins / wrapped / stock
tokens. A coin that falls out of the top 10 takes no NEW buys; open positions
are still managed. Capital: 10 equal slots, one per coin, no leverage.

FIVE ROWS (rules frozen; every decision uses closes, acted on one hour later):
  GRID (per coin; "anchor" = 20-day average of log price; "step" = half the
  typical 24-hour move over the prior 60 days; long only, 5 units max, each
  unit = 1/5 of the coin's slot):
   G1 grid_no_stop   k steps below the anchor -> hold k units; each unit is
                     sold when price comes back up one step. Never stops out.
   G2 grid_stop      G1, but at 6 steps below everything is sold and the coin
                     is locked until price is back within 1 step of the anchor.
   G3 grid_stop_up   G2, and new units only while price is above its 200-day
                     average (the "lockout" idea).
  TREND (per coin, daily closes, all-in or out):
   T1 breakout       buy when the close is the highest of the last 20 days;
                     sell when it is the lowest of the last 10 days.
   T2 above_avg      hold while the close is above its 50-day average.

COSTS: 0.10% each way (limit orders on big coins); 0.20% shown as double;
0.35% (the house taker number) shown for information.

NOT JUDGED, printed for scale: HOLD (always own every top-10 coin).

VERDICT (pre-stated; prereg/MAJORS_PREREG.md):
  EXPLORE 2021-06-01 .. 2025-10-31. Score = Sharpe of daily profit.
  Winner = best score of the five.
  SHUFFLE TEST, 200 runs: every coin's hourly moves are re-dealt in random
  order (same re-deal for all coins; each coin's calm and wild periods stay
  where they were), all five rows re-run, best score kept. This keeps "crypto
  went up" and removes any pattern in the ORDER of moves.
  PASS = winner beats 95% of shuffled winners AND Sharpe >= 0.7 AND profit in
  both halves AND Sharpe > 0 at double costs.
  HOLDOUT 2025-11-01 .. 2026-10-31, winner only, ONE look:
  FINAL PASS = Sharpe >= 0.7 AND profit greater than HOLD scaled to the same
  average amount invested.

RUN (repo root):
    python3.10 scripts/majors_screen.py --smoke
    python3.10 scripts/majors_screen.py --explore [--budget N] | tee logs/majors_explore.txt
    python3.10 scripts/majors_screen.py --final | tee logs/majors_final.txt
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

OUT = os.path.join(cb.ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "majors_explore.json")
FINAL_JSON = os.path.join(OUT, "majors_final.json")
CKPT = os.path.join(OUT, "majors_explore.ckpt.json")

CFG = dict(
    h_first=cb.CFG["h_first"], h_judge=cb.CFG["h_judge"],
    h_hold=cb.CFG["h_hold"], h_end=cb.CFG["h_end"],
    top=10, min_dollar_day=1_000_000, cost_side=0.0010,
    anchor_h=480, step_h=1440, step_mult=0.5, units=5, stop_steps=6, relock=1,
    up_h=4800, brk_in=20, brk_out=10, avg_d=50, vol_h=168, max_gap_h=24,
    perms=200, alpha=0.05, min_sharpe=0.7, final_min_sharpe=0.7)
ROWS = ["grid_no_stop", "grid_stop", "grid_stop_up", "breakout", "above_avg"]


def latch(on, off):
    """Yes/no switch: turns on where `on`, off where `off` (off wins), else keeps."""
    ev = np.where(off, -1, np.where(on, 1, 0))
    idx = np.maximum.accumulate(np.where(ev != 0, np.arange(len(ev)), -1))
    return np.where(idx >= 0, ev[np.maximum(idx, 0)], -1) == 1


def positions(c, elig, cfg):
    """c = hourly closes (NaN where missing, already forward-filled inside the
    coin's life), elig = may take NEW buys this hour. Returns {row: share of the
    coin's slot held, decided at each hour's close}."""
    S, L = pd.Series, len(c)
    lp = np.log(c)
    with np.errstate(invalid="ignore", divide="ignore"):
        anchor = S(lp).rolling(cfg["anchor_h"], min_periods=cfg["anchor_h"]).mean().to_numpy()
        d24 = np.full(L, np.nan)
        d24[24:] = lp[24:] - lp[:-24]
        step = cfg["step_mult"] * S(d24).rolling(cfg["step_h"], min_periods=cfg["step_h"] // 2).std().to_numpy()
        z = (anchor - lp) / step                              # steps BELOW the anchor
        ok = np.isfinite(z) & elig
        zf = np.where(np.isfinite(z), z, 0.0)
        above = c > S(c).rolling(cfg["up_h"], min_periods=cfg["up_h"] // 2).mean().to_numpy()
        out = {}
        for name, stop, need_up in (("grid_no_stop", False, False), ("grid_stop", True, False),
                                    ("grid_stop_up", True, True)):
            hit = (zf >= cfg["stop_steps"]) if stop else np.zeros(L, bool)
            locked = latch(hit, zf <= cfg["relock"]) if stop else np.zeros(L, bool)
            may = ok & ~locked & (above if need_up else True)
            units = np.zeros(L)
            for j in range(1, cfg["units"] + 1):
                units += latch(may & (zf >= j), (zf <= j - 1) | hit | ~np.isfinite(z))
            out[name] = units / cfg["units"]
        # daily rows: decided at the last hour of each UTC day, held through the next day
        day_end = np.zeros(L, bool)
        day_end[23::24] = True                                # arrays start on a day boundary
        cd = S(c[23::24])
        hi_in = cd.rolling(cfg["brk_in"], min_periods=cfg["brk_in"]).max().shift(1).to_numpy()
        lo_out = cd.rolling(cfg["brk_out"], min_periods=cfg["brk_out"]).min().shift(1).to_numpy()
        avg = cd.rolling(cfg["avg_d"], min_periods=cfg["avg_d"]).mean().to_numpy()
        cdv, ed = cd.to_numpy(), elig[23::24]
        gone = ~np.isfinite(cdv)
        daily = {"breakout": latch(ed & (cdv > hi_in), (cdv < lo_out) | gone),
                 "above_avg": latch(ed & (cdv > avg), (cdv < avg) | gone)}
        for name, d in daily.items():
            p = np.zeros(L)
            n = len(d)
            p[23:23 + 24 * n] = np.repeat(d.astype(float), 24)[:L - 23]
            out[name] = p
    return out


def prepare(syms, load, cfg):
    """Dense coin x hour closes for every coin that was ever in the top 10."""
    syms = [s for s in syms if not cb.BAD.search(s)
            and not cb.stock_token(s, int(load(s)["h"][0]))]
    T = cfg["h_end"] - cfg["h_first"]
    d0, nd = cfg["h_first"] // 24, T // 24
    V = np.full((nd, len(syms)), np.nan, np.float32)
    for j, s in enumerate(syms):
        a = load(s)
        day = a["h"] // 24 - d0
        ok = (day >= 0) & (day < nd)
        tot = np.bincount(day[ok], np.nan_to_num(a["qv"][ok].astype(float)), minlength=nd)
        V[np.bincount(day[ok], minlength=nd) > 0, j] = 0
        V[:, j] += tot.astype(np.float32)
    med = pd.DataFrame(V).rolling(30, min_periods=20).median().shift(1)        # prior days only
    top = ((med >= cfg["min_dollar_day"])
           & (med.rank(axis=1, ascending=False) <= cfg["top"])).to_numpy()
    keep = np.flatnonzero(top.any(0))
    elig = np.repeat(top[:, keep].T, 24, axis=1)[:, :T]
    C, E, names = [], [], []
    for i, j in enumerate(keep):
        a = load(syms[j])
        gi = a["h"] - cfg["h_first"]
        m = (gi >= 0) & (gi < T)
        g, px = gi[m], a["c"][m]
        # a hole of more than a day ENDS the coin (delisted); whatever trades under
        # the same ticker afterwards is a different coin (LUNA, May 2022)
        cuts = np.r_[0, np.flatnonzero(np.diff(g) > cfg["max_gap_h"]) + 1, len(g)]
        for k, (s0, s1) in enumerate(zip(cuts[:-1], cuts[1:])):
            if s1 - s0 < 200:
                continue
            row = np.full(T, np.nan)
            row[g[s0:s1]] = px[s0:s1]
            first, last = g[s0], g[s1 - 1]
            row[first:last + 1] = pd.Series(row[first:last + 1]).ffill().to_numpy()   # short holes
            e = np.zeros(T, bool)
            e[first:last + 1] = elig[i, first:last + 1]
            C.append(row)
            E.append(e)
            names.append(syms[j] + ("" if k == 0 else f"#{k + 1}"))
    return dict(C=np.array(C), E=np.array(E), syms=names, T=T)


def run_rows(C, E, cfg, cost=None):
    """Hourly profit of each row for the whole book (10 equal slots)."""
    cost = cfg["cost_side"] if cost is None else cost
    N, T = C.shape
    pnl = {r: np.zeros(T) for r in ROWS}
    expo = {r: np.zeros(T) for r in ROWS}
    hold, hold_x = np.zeros(T), np.zeros(T)
    with np.errstate(invalid="ignore", divide="ignore"):
        for i in range(N):
            c = C[i]
            r = np.zeros(T)
            r[1:] = np.nan_to_num(c[1:] / c[:-1] - 1)
            for name, p in dict(positions(c, E[i], cfg), HOLD=(E[i] & np.isfinite(c)).astype(float)).items():
                eff = np.r_[0.0, p[:-1]]                      # decided at a close, traded one hour later
                held = np.r_[0.0, eff[:-1]]                   # ... so it earns from the hour after that
                g = held * r - cost * np.abs(eff - held)
                if name == "HOLD":
                    hold += g / cfg["top"]
                    hold_x += held / cfg["top"]
                else:
                    pnl[name] += g / cfg["top"]
                    expo[name] += held / cfg["top"]
    return pnl, expo, hold, hold_x


def stats(g, lo, hi):
    d = g[lo:hi][:(hi - lo) // 24 * 24].reshape(-1, 24).sum(1)
    eq = np.cumprod(1 + d)
    sh = d.mean() / d.std(ddof=1) * np.sqrt(365) if d.std(ddof=1) > 0 else 0.0
    return dict(sharpe=float(sh), ann=float(eq[-1] ** (365 / len(d)) - 1),
                worst=float((eq / np.maximum.accumulate(eq) - 1).min()), total=float(eq[-1] - 1))


def shuffled(C, cfg, rng):
    """Re-deal each coin's hourly moves in random order (same re-deal for all
    coins), keeping each coin's calm / wild periods where they were."""
    N, T = C.shape
    key = rng.random(T)
    out = np.full_like(C, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        for i in range(N):
            c = C[i]
            live = np.flatnonzero(np.isfinite(c))
            if len(live) < 100:
                continue
            x = c[live]
            r = np.r_[0.0, x[1:] / x[:-1] - 1]
            vol = pd.Series(r).rolling(cfg["vol_h"], min_periods=24).std().shift(1).bfill().to_numpy()
            vol = np.where(vol > 0, vol, np.nanmedian(vol[vol > 0]) if (vol > 0).any() else 1e-4)
            zs = r / vol
            r2 = np.clip(zs[np.argsort(key[live], kind="stable")] * vol, -0.9, 9.0)
            out[i, live] = x[0] * np.cumprod(1 + r2)
    return out


def explore(P, lo, hi, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    say = (lambda *a: None) if quiet else print
    mid = lo + (hi - lo) // 48 * 24
    pnl, expo, hold, hold_x = run_rows(P["C"], P["E"], cfg)
    pnl2 = run_rows(P["C"], P["E"], cfg, 2 * cfg["cost_side"])[0]
    pnl35 = run_rows(P["C"], P["E"], cfg, 0.0035)[0]
    h = stats(hold, lo, hi)
    say(f"\ncoins ever in the top {cfg['top']}: {len(P['syms'])}   days: {(hi - lo) // 24}")
    say(f"\nHOLD (not judged): {100 * h['ann']:+.1f}% a year, Sharpe {h['sharpe']:+.2f}, worst drop {100 * h['worst']:.0f}%")
    say("\nrow              a year  Sharpe  worst  invested  1st half  2nd half  Sharpe@2x  Sharpe@0.35%  vs HOLD same size")
    tab = []
    for r in ROWS:
        s, a, b = stats(pnl[r], lo, hi), stats(pnl[r], lo, mid), stats(pnl[r], mid, hi)
        x = float(expo[r][lo:hi].mean() / max(hold_x[lo:hi].mean(), 1e-9))
        row = dict(row=r, **s, invested=x, half1=a["total"], half2=b["total"],
                   sharpe2x=stats(pnl2[r], lo, hi)["sharpe"], sharpe35=stats(pnl35[r], lo, hi)["sharpe"],
                   vs_hold=s["total"] - x * h["total"])
        tab.append(row)
        say(f"{r:15s} {100 * s['ann']:+6.1f}%  {s['sharpe']:+5.2f}  {100 * s['worst']:4.0f}%  {100 * x:6.0f}%  "
            f"{100 * a['total']:+7.1f}%  {100 * b['total']:+7.1f}%  {row['sharpe2x']:+8.2f}  {row['sharpe35']:+10.2f}  "
            f"{100 * row['vs_hold']:+8.1f}%")
    win = max(tab, key=lambda x: x["sharpe"])
    best = []
    mark = [len(P["syms"]), round(win["sharpe"], 6), cfg["perms"]]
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
        Cs = shuffled(P["C"], cfg, np.random.default_rng([seed, i]))
        ps = run_rows(Cs, P["E"], cfg)[0]
        best.append(max(stats(ps[r], lo, hi)["sharpe"] for r in ROWS))
    if ckpt:
        json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
    best = np.array(best)
    p = (1 + int((best >= win["sharpe"]).sum())) / (1 + len(best))
    passed = bool(p <= cfg["alpha"] and win["sharpe"] >= cfg["min_sharpe"]
                  and win["half1"] > 0 and win["half2"] > 0 and win["sharpe2x"] > 0)
    say(f"\nwinner: {win['row']}  Sharpe {win['sharpe']:+.2f}")
    say(f"  shuffled winners scored {np.median(best):+.2f} typically, {np.quantile(best, 0.95):+.2f} at the 95% mark; "
        f"chance of this by luck {p:.3f}")
    say("\nEXPLORE " + ("PASS -> holdout decides." if passed else "FAIL."))
    return dict(passed=passed, winner=win["row"], sharpe=win["sharpe"], p=float(p),
                null95=float(np.quantile(best, 0.95)), null_median=float(np.median(best)),
                hold=h, table=tab)


# ------------------------------------------------------------------ smoke
def synth(seed, cfg, days=420, n=14, plant=None):
    """Fake coins: shared market move, calm and wild spells, upward drift.
    plant='snap' -> moves partly undo themselves over the next day (grid wins);
    plant='trend' -> long stretches of steady drift up or down (trend wins)."""
    rng = np.random.default_rng(seed)
    T = days * 24
    wild = np.convolve(rng.random(T) < 0.003, np.ones(72), "same") > 0
    mkt = rng.normal(0.00005, 0.005, T) * np.where(wild, 2.5, 1.0)
    coins = {}
    for i in range(n):
        w = wild | (np.convolve(rng.random(T) < 0.004, np.ones(36), "same") > 0)
        r = rng.uniform(0.7, 1.3) * mkt + rng.normal(0, 0.007, T) * np.where(w, 3.0, 1.0)
        if plant == "snap":
            r = r - 0.6 * np.r_[np.zeros(12), pd.Series(r).rolling(12).mean().to_numpy()[:-12]] * 1.0
            r = np.nan_to_num(r)
        if plant == "trend":
            reg = np.repeat(rng.choice([-1.0, 1.0, 1.0], T // 720 + 1), 720)[:T]
            r = r + 0.0012 * reg
        c = 100 * np.cumprod(1 + np.clip(r, -0.5, 0.5))
        coins[f"C{i:02d}USDT"] = dict(h=cfg["h_first"] + np.arange(T), c=c,
                                      qv=np.full(T, 1e5 * (n - i)) * rng.lognormal(0, 0.3, T))
    return coins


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
    run = lambda coins, c=cfg: prepare(sorted(coins), lambda s: coins[s], c)
    print("1) the rows do what they say (hand-made prices)")
    L = 3000
    c = np.full(L, 100.0)
    c[:2000] *= np.exp(0.02 * np.sin(np.arange(2000) / 7.0))          # some wobble so a step exists
    probe = positions(c, np.ones(L, bool), cfg)
    lp = np.log(c)
    anchor = pd.Series(lp).rolling(480).mean().to_numpy()[2400]
    d24 = np.r_[np.full(24, np.nan), lp[24:] - lp[:-24]]
    step = 0.5 * pd.Series(d24).rolling(1440, min_periods=720).std().to_numpy()[2400]

    def at(k):                                                # price k steps below the anchor
        return float(np.exp(anchor - k * step))
    path = c.copy()
    path[2400:2410] = at(2.5)
    path[2410:2420] = at(1.5)
    path[2420:2430] = at(0.5)
    path[2430:2440] = at(4.5)
    path[2440:2450] = at(9.0)
    path[2450:2460] = at(3.0)
    path[2460:] = at(0.2)
    g = positions(path, np.ones(L, bool), cfg)
    check("flat price -> the grid holds nothing", probe["grid_no_stop"][2390] == 0)
    check("2.5 steps below -> 2 of 5 units", abs(g["grid_no_stop"][2400] - 0.4) < 1e-9)
    check("back to 1.5 steps -> still 2 units (the 2nd sells only at 1 step)", abs(g["grid_no_stop"][2410] - 0.4) < 1e-9)
    check("back to 0.5 steps -> 1 unit left", abs(g["grid_no_stop"][2420] - 0.2) < 1e-9)
    check("never more than 5 units, however far it falls", g["grid_no_stop"].max() <= 1.0 + 1e-9
          and abs(g["grid_no_stop"][2440] - 1.0) < 1e-9)
    check("stop version: sells everything at 6+ steps and stays out until back within 1 step",
          g["grid_stop"][2440] == 0 and g["grid_stop"][2450] == 0)
    off = positions(path, np.zeros(L, bool), cfg)
    check("coin outside the top 10 takes no new buys", max(v.max() for v in off.values()) == 0)
    up = np.r_[np.full(1440, 100.0), 100 * 1.01 ** np.arange(1, 31).repeat(24), np.full(1680, 80.0)]
    t = positions(up, np.ones(len(up), bool), cfg)
    check("breakout: out while flat, in after a new 20-day high, out after a new 10-day low; above_avg likewise",
          t["breakout"][1400] == 0 and t["breakout"][1540] == 1 and t["breakout"][2860] == 0
          and t["above_avg"][1540] == 1 and t["above_avg"][2860] == 0)
    print("2) nothing looks ahead")
    coins = synth(0, cfg)
    A = run(coins)
    cut = 300 * 24
    B = run({s: {k: v[:cut] for k, v in a.items()} for s, a in coins.items()}, dict(cfg, h_end=cfg["h_first"] + cut))
    same = all(np.array_equal(positions(A["C"][i], A["E"][i], cfg)[r][:cut - 24],
                              positions(B["C"][i], B["E"][i], cfg)[r][:cut - 24])
               for i in range(len(A["syms"])) for r in ROWS)
    check("dropping all later data leaves every earlier position unchanged",
          same and A["syms"] == B["syms"] and np.array_equal(A["E"][:, :cut], B["E"]))
    check("never more than 10 coins allowed new buys at once", A["E"].sum(0).max() <= cfg["top"])
    relist = {s: dict(a) for s, a in coins.items()}
    v = relist["C00USDT"]
    keep = np.r_[np.arange(0, 6000), np.arange(6500, len(v["h"]))]          # 500-hour hole ...
    relist["C00USDT"] = dict(h=v["h"][keep], qv=v["qv"][keep],
                             c=np.r_[v["c"][:6000] * np.linspace(1, 1e-6, 6000), v["c"][6500:] * 1000])
    R = run(relist)
    gap_pnl = run_rows(R["C"], R["E"], cfg)[0]
    check("a coin that dies and is relisted under the same name: nobody is paid the jump",
          "C00USDT#2" in R["syms"] and max(g[5990:6510].max() for g in gap_pnl.values()) < 0.05)
    print(f"3) fake data with no pattern, only drift ({seeds} runs): should pass about 1 time in 20")
    ps = []
    for s in range(seeds):
        ps.append(explore(run(synth(100 + s, cfg)), lo, hi, cfg, seed=s, quiet=True)["p"])
    n05 = sum(p <= 0.05 for p in ps)
    print(f"     luck-test results at or under 5%: {n05} of {seeds}; under 20%: {sum(p <= 0.2 for p in ps)}")
    check("false-pass rate is not inflated", n05 <= max(1, int(0.2 * seeds)))
    print("4) planted patterns must be found by the right kind of row")
    a = explore(run(synth(7, cfg, plant="snap")), lo, hi, cfg, quiet=True)
    check(f"planted snap-back -> a grid row wins and passes ({a['winner']}, p {a['p']:.3f})",
          a["passed"] and a["winner"].startswith("grid"))
    b = explore(run(synth(8, cfg, plant="trend")), lo, hi, cfg, quiet=True)
    check(f"planted trends -> a trend row wins and passes ({b['winner']}, p {b['p']:.3f})",
          b["passed"] and b["winner"] in ("breakout", "above_avg"))
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "explore", "final", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=6)
    ap.add_argument("--budget", type=int, default=0, help="stop the shuffle test after N seconds; re-run to continue")
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    syms, load = cb.cache()
    lo, mid, T = (CFG[k] - CFG["h_first"] for k in ("h_judge", "h_hold", "h_end"))
    os.makedirs(OUT, exist_ok=True)
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/majors_explore.json). One look only.")
        P = prepare(syms, load, CFG)
        res = explore(P, lo, mid, CFG, ckpt=CKPT, budget=a.budget or None)
        if res.get("unfinished"):
            return
        json.dump(dict(res, coins=P["syms"], cfg=CFG, forced=a.force), open(EXPLORE_JSON, "w"), indent=1)
    elif a.final:
        if not os.path.exists(EXPLORE_JSON):
            sys.exit("run --explore first.")
        ex = json.load(open(EXPLORE_JSON))
        if not ex["passed"]:
            sys.exit("explore FAILED -- there is no winner to test. Closed.")
        if os.path.exists(FINAL_JSON) and not a.force:
            sys.exit("final already run once. One look only.")
        P = prepare(syms, load, CFG)
        pnl, expo, hold, hold_x = run_rows(P["C"], P["E"], CFG)
        r = ex["winner"]
        s, h = stats(pnl[r], mid, T), stats(hold, mid, T)
        x = float(expo[r][mid:T].mean() / max(hold_x[mid:T].mean(), 1e-9))
        passed = bool(s["sharpe"] >= CFG["final_min_sharpe"] and s["total"] > x * h["total"])
        print(f"\nHOLDOUT, one look -- {r}")
        print(f"  profit {100 * s['total']:+.1f}%  Sharpe {s['sharpe']:+.2f}  worst drop {100 * s['worst']:.0f}%  "
              f"HOLD at the same size {100 * x * h['total']:+.1f}%")
        print("FINAL " + ("PASS" if passed else "FAIL"))
        json.dump(dict(passed=passed, row=r, **s, hold_same_size=x * h["total"], forced=a.force),
                  open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
