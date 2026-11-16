#!/usr/bin/env python3
"""
volride2_binance.py -- round 2 of Blake's volume-spike ride. Round 1 (buy the
spiked coins a trend indicator likes, sell at +10/+15%) lost the fee on every
version. This tests EIGHT ALTERED VERSIONS of the idea, all frozen up front.

DATA / BASE UNIVERSE: as volride_binance.py (Binance hourly, USDT coins, at
least $1M a day, the 20 biggest left out). "spiked" = last 3 hours' volume at
least 2x the coin's own normal pace, among the 100 biggest spikes that hour.

THE EIGHT ENTRY SIGNALS (all known at the hour's close; thresholds frozen):
   1 trend        spiked, up 5%+ over 24h, above its 24h average, Bitcoin up
                  over 24h (round 1's best picks)
   2 extreme      spiked at 8x normal or more, and up 3%+ over 3 hours
   3 washout      spiked, and DOWN 8%+ over 3 hours (buy the panic)
   4 second_leg   pumped 25%+ inside the last 4 days on a volume spike, has
                  given back 10%+ of the high, still 5%+ above where the pump
                  began, and this hour closed up (buy the pullback)
   5 young        spiked, up 3%+ over 3 hours, coin listed 90 days ago or less
   6 hot_market   spiked, up 3%+ over 3 hours, and the share of all coins
                  spiking this hour is in the top 10% of the last 90 days
   7 top3         one of the 3 biggest spikes this hour, and up 3%+ over 3 hours
   8 base_break   spiked, new 7-day closing high, after a week in which the
                  coin's closes stayed inside a 20% range (quiet, then breaks out)

TWO EXITS (buy at next hour's open; cost 0.35% each way, double cost shown):
   A cap    resting sell at +10%; sold at any hourly close 10%+ below the buy;
            otherwise sold at the close 12 hours after buying  (round 1's exit)
   R run    NO profit cap. Sold at the first hourly close 15%+ below the highest
            close since buying (the buy price counts as the first high);
            otherwise sold at the close 7 days after buying
One trade per coin per block (13 hours for A, 169 hours for R).

TESTS = every signal with both exits, except trend + cap (that was round 1's
winner; it is not looked at twice) = 15.

VERDICT (pre-stated; prereg/VOLRIDE2_PREREG.md):
  EXPLORE 2021-06-01 .. 2025-10-31 (a trade must be able to finish before the
  holdout starts). Score = average daily total profit / its day-to-day wobble,
  every day of the window counted. Winner = best score among tests with
  >= 500 trades on >= 150 days.
  SHIFT TEST, 300 runs: every signal is moved in time by the SAME random amount
  for all coins (at least 750 hours), so signals keep their clustering but
  lose any link to what prices did next; all 15 re-scored, best kept.
  PASS = winner beats 95% of shifted winners AND average trade > 0 after costs
  AND > 0 at double costs.
  HOLDOUT 2025-11-01 .. 2026-10-31, winner only, ONE look:
  FINAL PASS = >= 60 trades, average trade > 0 after costs, score >= 2.

RUN (repo root):
    python3.10 scripts/volride2_binance.py --smoke
    python3.10 scripts/volride2_binance.py --explore | tee logs/volride2_explore.txt
    python3.10 scripts/volride2_binance.py --final   | tee logs/volride2_final.txt
  --cache DIR --budget N : do the slow parts in sittings of N seconds.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_binance as cb                                   # data cache, universe filters

OUT = os.path.join(cb.ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "volride2_explore.json")
FINAL_JSON = os.path.join(OUT, "volride2_final.json")
CKPT = os.path.join(OUT, "volride2_explore.ckpt.json")

CFG = dict(
    h_first=cb.CFG["h_first"], h_judge=cb.CFG["h_judge"],
    h_hold=cb.CFG["h_hold"], h_end=cb.CFG["h_end"],
    cost_side=0.0035, spike_mult=2.0, top_n=100, min_dollar_day=1_000_000, drop_top=20,
    cap_target=0.10, cap_stop=0.10, cap_hold=12, run_trail=0.15, run_hold=168,
    extreme_mult=8.0, washout=-0.08, young_hours=90 * 24, hot_q=0.90, hot_window=90 * 24,
    min_trades=500, min_days=150, perms=300, alpha=0.05,
    final_min_trades=60, final_min_score=2.0,
    roll_guard=750)          # longest look-back (7 days) + the 7-day trade, with room

SIGNALS = ["trend", "extreme", "washout", "second_leg", "young", "hot_market", "top3", "base_break"]
EXITS = {"A cap": "cap_hold", "R run": "run_hold"}            # exit -> its hold length key
TESTS = [(k, e) for k in range(len(SIGNALS)) for e in EXITS if not (k == 0 and e == "A cap")]
PARTS = ["up3", "dn", "trendok", "leg2", "base", "young", "uni"]


def simulate(o, hi, c, cfg):
    """What each exit returns (before costs) for a buy at the NEXT hour's open."""
    L = len(c)

    def fwd(x, k):
        out = np.full(L, np.nan)
        out[:-k] = x[k:]
        return out
    entry = fwd(o, 1)
    T, STOP = cfg["cap_target"], cfg["cap_stop"]
    gA, gR = np.full(L, np.nan), np.full(L, np.nan)
    doneA = ~np.isfinite(entry)
    doneR = doneA.copy()
    lastA = np.full(L, np.nan)
    last = np.full(L, np.nan)
    peak = entry.copy()
    with np.errstate(invalid="ignore"):
        for k in range(1, cfg["run_hold"] + 1):
            ck = fwd(c, k)
            if k <= cfg["cap_hold"]:
                hit = ~doneA & (fwd(hi, k) >= entry * (1 + T))    # resting sell fills
                gA[hit] = T
                doneA |= hit
                cut = ~doneA & (ck <= entry * (1 - STOP))         # stop, checked at the close
                gA[cut] = ck[cut] / entry[cut] - 1
                doneA |= cut
                lastA = np.where(np.isfinite(ck), ck, lastA)
            out = ~doneR & (ck <= peak * (1 - cfg["run_trail"]))  # trailing stop at the close
            gR[out] = ck[out] / entry[out] - 1
            doneR |= out
            peak = np.fmax(peak, ck)
            last = np.where(np.isfinite(ck), ck, last)
        rest = ~doneA & np.isfinite(lastA)                        # time exit / data ended
        gA[rest] = lastA[rest] / entry[rest] - 1
        rest = ~doneR & np.isfinite(last)
        gR[rest] = last[rest] / entry[rest] - 1
    return gA, gR


def prepare(syms, load, cfg, cache=None, budget=None):
    """Coin x hour tables: the 8 signals and what each exit would have returned.
    cache = folder: the slow per-coin part is saved there and can be resumed."""
    t0 = time.time()
    syms = [s for s in syms if not cb.BAD.search(s)
            and not cb.stock_token(s, int(load(s)["h"][0]))]
    N, T = len(syms), cfg["h_end"] - cfg["h_first"]
    d0, nd = cfg["h_first"] // 24, T // 24 + 1

    def table(name, dtype):
        if not cache:
            return np.zeros((N, T), dtype)
        p = os.path.join(cache, name + ".npy")
        if os.path.exists(p):
            return np.lib.format.open_memmap(p, mode="r+")
        return np.lib.format.open_memmap(p, mode="w+", dtype=dtype, shape=(N, T))
    if cache:
        os.makedirs(cache, exist_ok=True)
    mark = os.path.join(cache, "coins_done.json") if cache else None
    start = json.load(open(mark))["done"] if mark and os.path.exists(mark) else 0
    D = dict(gA=table("gA", np.float32), gR=table("gR", np.float32), spike=table("spike", np.float32))
    D.update({k: table(k, bool) for k in PARTS})

    if start < N:
        V = np.full((nd, N), np.nan, np.float32)             # dollars traded per day
        for j, s in enumerate(syms):
            a = load(s)
            day = a["h"] // 24 - d0
            ok = (day >= 0) & (day < nd)
            tot = np.bincount(day[ok], np.nan_to_num(a["qv"][ok].astype(float)), minlength=nd)
            V[np.bincount(day[ok], minlength=nd) > 0, j] = 0
            V[:, j] += tot.astype(np.float32)
        med = pd.DataFrame(V).rolling(30, min_periods=20).median().shift(1)   # prior days only
        uni_day = ((med >= cfg["min_dollar_day"])
                   & (med.rank(axis=1, ascending=False) > cfg["drop_top"])).to_numpy()

    def dense(a, key, h0, L):
        out = np.full(L, np.nan)
        out[a["h"] - h0] = a[key]
        return out

    for j in range(start, N):
        if budget and time.time() - t0 > budget:
            for v in D.values():
                v.flush()
            json.dump(dict(done=j), open(mark, "w"))
            print(f"prepared {j}/{N} coins -- run again to continue")
            return None
        a = load(syms[j])
        h0, L = int(a["h"][0]), int(a["h"][-1] - a["h"][0] + 1)
        if L < 200:
            continue
        o, hi, c, qv = (dense(a, k, h0, L) for k in ("o", "hi", "c", "qv"))
        hh = h0 + np.arange(L)
        S = pd.Series
        with np.errstate(invalid="ignore", divide="ignore"):
            def ret(w):
                out = np.full(L, np.nan)
                out[w:] = c[w:] / c[:-w] - 1
                return out
            r1, r3, r24 = ret(1), ret(3), ret(24)
            pace = S(qv).rolling(168, min_periods=72).median().shift(1).to_numpy()
            spike = S(qv).rolling(3).sum().to_numpy() / (3 * pace)
            hi48 = S(c).rolling(48, min_periods=48).max().to_numpy()      # highest close, last 48h
            c96 = np.full(L, np.nan)
            c96[96:] = c[:-96]
            pumped = S(np.nan_to_num(spike, nan=0.0)).rolling(48, min_periods=1).max().to_numpy() \
                >= cfg["spike_mult"]
            hi7 = S(c).rolling(168, min_periods=120).max().shift(1).to_numpy()   # prior week
            lo7 = S(c).rolling(168, min_periods=120).min().shift(1).to_numpy()
            parts = dict(
                up3=r3 >= 0.03,
                dn=r3 <= cfg["washout"],
                trendok=(r24 >= 0.05) & (c > S(c).rolling(24, min_periods=24).mean().to_numpy()),
                leg2=(hi48 / c96 >= 1.25) & (c <= 0.90 * hi48) & (c >= 1.05 * c96) & (r1 > 0) & pumped,
                base=(hi7 / lo7 - 1 <= 0.20) & (c > hi7),
                young=(hh - h0) <= cfg["young_hours"])
            gA, gR = simulate(o, hi, c, cfg)
        di = hh // 24 - d0
        ok = (di >= 0) & (di < nd)
        u = np.zeros(L, bool)
        u[ok] = uni_day[di[ok], j]
        parts["uni"] = u & np.isfinite(c)
        gi = hh - cfg["h_first"]
        m = (gi >= 0) & (gi < T)
        D["gA"][j, gi[m]], D["gR"][j, gi[m]] = gA[m], gR[m]
        D["spike"][j, gi[m]] = np.nan_to_num(spike[m], nan=0.0, posinf=0.0)
        for k in PARTS:
            D[k][j, gi[m]] = parts[k][m]
    if mark:
        for v in D.values():
            v.flush()
        json.dump(dict(done=N), open(mark, "w"))

    # ---- cross-section: who is "spiked" this hour, how hot is the market
    btc_up = np.zeros(T, bool)
    if "BTCUSDT" in syms:
        a = load("BTCUSDT")
        c = dense(a, "c", a["h"][0], a["h"][-1] - a["h"][0] + 1)
        i = a["h"][0] + np.arange(len(c)) - cfg["h_first"]
        up = np.r_[np.zeros(24, bool), c[24:] > c[:-24]]
        ok = (i >= 0) & (i < T)
        btc_up[i[ok]] = up[ok]
    uni = np.asarray(D["uni"])
    sp = np.where(uni, np.asarray(D["spike"]), 0).astype(np.float32)
    big = sp >= cfg["spike_mult"]
    order = np.argsort(-sp, axis=0, kind="stable")           # biggest spike first, each hour
    rank = np.empty((N, T), np.int16)
    np.put_along_axis(rank, order, np.arange(N, dtype=np.int16)[:, None], axis=0)
    del order
    spiked = big & (rank < cfg["top_n"])
    share = pd.Series(big.sum(0) / np.maximum(uni.sum(0), 1))
    bar = share.rolling(cfg["hot_window"], min_periods=30 * 24).quantile(cfg["hot_q"]).shift(1)
    hot = (share >= bar).to_numpy() & (share > 0).to_numpy()
    up3 = np.asarray(D["up3"])
    sig = np.zeros((len(SIGNALS), N, T), bool)
    sig[0] = spiked & np.asarray(D["trendok"]) & btc_up
    sig[1] = spiked & (sp >= cfg["extreme_mult"]) & up3
    sig[2] = spiked & np.asarray(D["dn"])
    sig[3] = uni & np.asarray(D["leg2"])
    sig[4] = spiked & up3 & np.asarray(D["young"])
    sig[5] = spiked & up3 & hot
    sig[6] = big & (rank < 3) & up3
    sig[7] = spiked & np.asarray(D["base"])
    return dict(sig=sig, uni=uni, spiked=spiked, gA=D["gA"], gR=D["gR"], syms=syms, T=T)


class Window:
    """Hours [lo, hi) of the tables; everything the scoring needs, in memory."""

    def __init__(self, P, lo, hi, cfg):
        self.cfg, self.W, self.ND, self.lo = cfg, hi - lo, -(-(hi - lo) // 24), lo
        self.g = {"A cap": np.array(P["gA"][:, lo:hi]), "R run": np.array(P["gR"][:, lo:hi])}
        self.valid = {}
        for e, hk in EXITS.items():
            v = P["uni"][:, lo:hi] & np.isfinite(self.g[e])
            v[:, self.W - cfg[hk] - 1:] = False              # the trade must finish inside
            self.valid[e] = v
        self.where = [np.nonzero(P["sig"][k][:, lo:hi]) for k in range(len(SIGNALS))]
        self.spiked = np.nonzero(P["spiked"][:, lo:hi])
        self.every = np.nonzero(P["uni"][:, lo:hi])

    def score(self, where, e, shift=0, m=1, rows=False):
        """Trades of one signal with one exit, signal moved `shift` hours later."""
        cfg, W = self.cfg, self.W
        ci, ti = where
        if shift:
            ti = ti + shift
            ti[ti >= W] -= W
        ok = self.valid[e][ci, ti]
        key = ci[ok].astype(np.int64) * W + ti[ok]
        if shift:
            key.sort()
        ci, ti = key // W, key % W
        blk = ci * W + ti // (cfg[EXITS[e]] + 1)
        first = np.r_[True, blk[1:] != blk[:-1]] if len(blk) else np.zeros(0, bool)
        ci, ti = ci[first], ti[first]
        r = (1 + self.g[e][ci, ti].astype(float)) * (1 - m * cfg["cost_side"]) ** 2 - 1
        day = ti // 24
        tot = np.bincount(day, r, minlength=self.ND)
        days = int((np.bincount(day, minlength=1) > 0).sum())
        sc = np.nan
        if len(r) >= cfg["min_trades"] and days >= cfg["min_days"] and tot.std(ddof=1) > 0:
            sc = tot.mean() / (tot.std(ddof=1) / np.sqrt(len(tot)))
        out = dict(n=len(r), days=days, mean=r.mean() if len(r) else np.nan, score=sc,
                   win=(r > 0).mean() if len(r) else np.nan)
        if rows:
            out.update(r=r, ti=ti)
        return out


def explore(P, lo, hi, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    say = (lambda *a: None) if quiet else print
    Wn = Window(P, lo, hi, cfg)
    say(f"\nhours in window: {Wn.W:,}   coin-hours in universe: {len(Wn.every[0]):,}   "
        f"spiked: {len(Wn.spiked[0]):,}")
    say("\ncontrols (not judged), average trade after costs:")
    for e in EXITS:
        a, s = Wn.score(Wn.every, e), Wn.score(Wn.spiked, e)
        say(f"  exit {e}:  every coin, any hour {100 * a['mean']:+.2f}% (n={a['n']:,}, wins {100 * a['win']:.0f}%)   "
            f"every SPIKED coin {100 * s['mean']:+.2f}% (n={s['n']:,}, wins {100 * s['win']:.0f}%)")
    rows = []
    for k, e in TESTS:
        x = Wn.score(Wn.where[k], e)
        x.update(signal=SIGNALS[k], k=k, exit=e, mean2x=Wn.score(Wn.where[k], e, m=2)["mean"])
        rows.append(x)
    say("\nall 15 tests, best score first (score needs >= "
        f"{cfg['min_trades']} trades on >= {cfg['min_days']} days):")
    rows.sort(key=lambda x: (-np.inf if x["score"] != x["score"] else x["score"]), reverse=True)
    for x in rows:
        sc = f"{x['score']:+6.2f}" if x["score"] == x["score"] else "   n/a"
        say(f"  {x['signal']:11s} exit {x['exit']:5s}  trades {x['n']:6d}  days {x['days']:4d}  wins {100 * x['win']:3.0f}%  "
            f"avg {100 * x['mean']:+6.2f}%  2x-cost {100 * x['mean2x']:+6.2f}%  score {sc}")
    ok = [x for x in rows if x["score"] == x["score"]]
    tab = [{k: (None if isinstance(v, float) and v != v else v) for k, v in x.items()} for x in rows]
    if not ok:
        say("\nEXPLORE FAIL: nothing has enough trades.")
        return dict(passed=False, reason="nothing with enough trades", table=tab)
    win = ok[0]
    best = []
    mark = [len(Wn.every[0]), round(float(win["score"]), 6), cfg["perms"]]
    if ckpt and os.path.exists(ckpt):
        saved = json.load(open(ckpt))
        if saved["mark"] != mark:
            sys.exit("checkpoint does not match this data/config -- stop and look.")
        best = saved["best"]
    t0 = time.time()
    for i in range(len(best), cfg["perms"]):
        if budget and time.time() - t0 > budget:
            json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
            say(f"\nshift test {len(best)}/{cfg['perms']} done -- run again to continue")
            return dict(unfinished=True, done=len(best))
        g = cfg["roll_guard"]
        shift = int(np.random.default_rng([seed, i]).integers(g, Wn.W - g + 1))
        sc = [Wn.score(Wn.where[k], e, shift=shift)["score"] for k, e in TESTS]
        sc = [s for s in sc if s == s]
        best.append(max(sc) if sc else -1e9)
    if ckpt:
        json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
    best = np.array(best)
    p = (1 + int((best >= win["score"]).sum())) / (1 + len(best))
    passed = bool(p <= cfg["alpha"] and win["mean"] > 0 and win["mean2x"] > 0)
    say(f"\nwinner: {win['signal']}, exit {win['exit']}")
    say(f"  score {win['score']:+.2f}; shifted winners scored {np.median(best):+.2f} typically, "
        f"{np.quantile(best, 0.95):+.2f} at the 95% mark; chance of this by luck {p:.3f}")
    say(f"  avg trade {100 * win['mean']:+.2f}% after costs, {100 * win['mean2x']:+.2f}% at double costs")
    x = Wn.score(Wn.where[win["k"]], win["exit"], rows=True)
    yr = pd.to_datetime((cfg["h_first"] + lo + x["ti"]) * 3600, unit="s").year
    say("  winner by year: " + "  ".join(
        f"{y} {100 * x['r'][yr == y].mean():+.2f}% (n={int((yr == y).sum())})" for y in np.unique(yr)))
    say("\nEXPLORE " + ("PASS -> holdout decides." if passed else "FAIL."))
    return dict(passed=passed, signal=win["signal"], k=win["k"], exit=win["exit"],
                score=float(win["score"]), p=float(p), mean=float(win["mean"]),
                mean2x=float(win["mean2x"]), trades=int(win["n"]),
                null95=float(np.quantile(best, 0.95)), null_median=float(np.median(best)), table=tab)


# ------------------------------------------------------------------ smoke
def synth(seed, cfg, days=300, n_coins=60, planted=False):
    """Fake hourly bars with the awkward real-world features left in: a shared
    market move, calm and wild spells, volume that jumps when prices do, coins
    listed at different times. No signal predicts anything -- unless
    planted=True, where a washout is followed by a bounce."""
    rng = np.random.default_rng(seed)
    T = days * 24
    wild_m = np.convolve(rng.random(T) < 0.002, np.ones(48), "same") > 0      # market-wide wild spells
    mkt = rng.normal(0, 0.006, T) * np.where(wild_m, 2.5, 1.0)
    coins = {}
    for i in range(n_coins + 2):
        sym = ("BTCUSDT", "ETHUSDT")[i] if i < 2 else f"C{i:03d}USDT"
        t0 = 0 if i < 12 else int(rng.integers(0, T // 2))                    # listing time
        n = T - t0
        wild = (np.convolve(rng.random(n) < 0.006, np.ones(8), "same") > 0) | wild_m[t0:]
        ret = (1.0 if i < 2 else rng.uniform(0.6, 1.4)) * mkt[t0:] \
            + rng.normal(0, 0.011, n) * np.where(wild, 3.5, 1.0)
        scale = 5e8 if i < 2 else rng.uniform(1e5, 6e5)
        qv = scale * rng.lognormal(0, 0.5, n) * np.where(wild, rng.uniform(2, 9, n), 1.0)
        if planted and i >= 2:
            q = pd.Series(qv)
            pace = q.rolling(168, min_periods=72).median().shift(1)
            c0 = np.cumprod(1 + ret)
            r3 = np.r_[np.zeros(3), c0[3:] / c0[:-3] - 1]
            with np.errstate(invalid="ignore"):
                trig = ((q.rolling(3).sum() / (3 * pace) >= 2).to_numpy() & (r3 <= -0.08))
            ret = ret + 0.03 * (np.convolve(trig, np.r_[0, np.ones(4)], "full")[:n] > 0)
        c = np.cumprod(1 + ret)
        o = np.r_[c[0], c[:-1]]
        coins[sym] = dict(h=cfg["h_first"] + t0 + np.arange(n), o=o, hi=np.maximum(o, c) * 1.002,
                          c=c, qv=qv, n=qv / 100, tb=qv / 2)
    return coins


def smoke(seeds):
    base = dict(CFG, h_first=cb.hour_of("2026-01-01"))
    cfg = dict(base, h_judge=base["h_first"] + 40 * 24, h_hold=base["h_first"] + 300 * 24,
               h_end=base["h_first"] + 300 * 24, min_trades=60, min_days=30, perms=100,
               drop_top=2, top_n=20, young_hours=60 * 24, roll_guard=400)
    lo, hi = cfg["h_judge"] - cfg["h_first"], cfg["h_hold"] - cfg["h_first"]
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")

    def run(coins, c=cfg):
        return prepare(sorted(coins), lambda s: coins[s], c)
    print("1) the two exits are booked correctly (hand-made prices)")
    flat = lambda: dict(o=np.ones(400), hi=np.ones(400), c=np.ones(400))
    t = 100

    def trade(edit, which):
        a = flat()
        edit(a)
        return simulate(a["o"], a["hi"], a["c"], cfg)[which][t]
    near = lambda x, y: abs(x - y) < 1e-9

    def touch(a): a["hi"][t + 3] = 1.11
    def stop(a): a["c"][t + 2] = 0.85; a["hi"][t + 5] = 1.2
    def late(a): a["c"][t + 12:] = 1.04
    def climb(a): a["c"][t + 1:t + 60] = np.linspace(1.01, 1.60, 59); a["c"][t + 60:] = 1.30
    def drift(a): a["c"][t + 1:] = 1.07
    def slow(a): a["c"][t + 1:] = np.linspace(0.999, 0.90, 400 - t - 1)
    def gap(a): a["c"][t + 4:] = 0.70
    check("cap: touches +10% -> +10%", near(trade(touch, 0), 0.10))
    check("cap: closes 15% down -> sold at that close, later rally ignored", near(trade(stop, 0), -0.15))
    check("cap: neither -> sold at the close 12 hours after buying", near(trade(late, 0), 0.04))
    check("run: the +10% touch does NOT sell; nothing else happens -> flat", near(trade(touch, 1), 0.0))
    check("run: climbs to +60% then drops to +30% (19% off the high) -> sold at +30%",
          near(trade(climb, 1), 0.30))
    check("run: sits at +7% all week -> sold at the close 7 days after buying", near(trade(drift, 1), 0.07))
    check("run: slow slide never 15% below the buy within 7 days -> held to day 7",
          near(trade(slow, 1), np.linspace(0.999, 0.90, 400 - t - 1)[167] - 1))
    check("run: gaps 30% down -> sold at that close (worse than -15%)", near(trade(gap, 1), -0.30))
    print("2) nothing looks ahead")
    coins = synth(0, cfg)
    A = run(coins)
    cut = cfg["h_first"] + 180 * 24
    B = run({s: {k: v[a["h"] <= cut] for k, v in a.items()} for s, a in coins.items()
             if a["h"][0] < cut - 200}, dict(cfg, h_end=cut + 1, h_hold=cut + 1))
    ia = [A["syms"].index(s) for s in B["syms"]]
    TB = B["T"]
    check("dropping all later data leaves every earlier signal unchanged",
          B["sig"].sum() > 500 and (A["sig"][:, ia, :TB] == B["sig"]).all())
    counts = A["sig"].reshape(len(SIGNALS), -1).sum(1)
    check("every signal fires on the fake data: " + ", ".join(f"{s} {n}" for s, n in zip(SIGNALS, counts)),
          (counts > 0).all())
    check("never more than top_n spiked coins in an hour; top3 never more than 3",
          A["spiked"].sum(0).max() <= cfg["top_n"] and A["sig"][6].sum(0).max() <= 3)
    Wn = Window(A, lo, hi, cfg)
    x = Wn.score(Wn.where[2], "R run", rows=True)
    check("a run trade can never start in the last 7 days of the window",
          x["n"] > 0 and x["ti"].max() < Wn.W - cfg["run_hold"] - 1)
    print(f"3) fake data, no real signal, costs off ({seeds} runs): should pass about 1 time in 20")
    free = dict(cfg, cost_side=0.0)
    passes, ps = 0, []
    for s in range(seeds):
        res = explore(run(synth(100 + s, cfg), free), lo, hi, free, seed=s, quiet=True)
        if "p" in res:
            ps.append(res["p"])
            passes += res["p"] <= free["alpha"]
    print(f"     luck-test results at or under 5%: {passes} of {len(ps)}"
          + (f"; under 20%: {sum(p <= 0.2 for p in ps)}; under 50%: {sum(p <= 0.5 for p in ps)}" if ps else ""))
    check("false-pass rate is not inflated", len(ps) == seeds and passes <= max(1, int(0.15 * seeds)))
    print("4) fake data WITH costs, no real signal: must fail")
    check("noise fails", not explore(run(synth(5, cfg)), lo, hi, cfg, quiet=True)["passed"])
    print("5) fake data with a planted bounce after washouts: must be found")
    res = explore(run(synth(6, cfg, planted=True)), lo, hi, cfg)
    check("planted signal passes and the winner is washout", res["passed"] and res["signal"] == "washout")
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "explore", "final", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=4)
    ap.add_argument("--cache", default="", help="folder for the prepared tables (resumable)")
    ap.add_argument("--budget", type=int, default=0, help="stop after N seconds; re-run to continue")
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    syms, load = cb.cache()
    lo, mid, T = (CFG[k] - CFG["h_first"] for k in ("h_judge", "h_hold", "h_end"))
    os.makedirs(OUT, exist_ok=True)
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/volride2_explore.json). One look only.")
        P = prepare(syms, load, CFG, cache=a.cache or None, budget=a.budget or None)
        if P is None:
            return
        res = explore(P, lo, mid, CFG, ckpt=CKPT, budget=a.budget or None)
        if res.get("unfinished"):
            return
        json.dump(dict(res, cfg=CFG, forced=a.force), open(EXPLORE_JSON, "w"), indent=1)
    elif a.final:
        if not os.path.exists(EXPLORE_JSON):
            sys.exit("run --explore first.")
        ex = json.load(open(EXPLORE_JSON))
        if not ex["passed"]:
            sys.exit("explore FAILED -- there is no winner to test. Closed.")
        if os.path.exists(FINAL_JSON) and not a.force:
            sys.exit("final already run once. One look only.")
        P = prepare(syms, load, CFG, cache=a.cache or None, budget=a.budget or None)
        if P is None:
            return
        loose = dict(CFG, min_trades=CFG["final_min_trades"], min_days=5)
        Wn = Window(P, mid, T, loose)
        x = Wn.score(Wn.where[ex["k"]], ex["exit"])
        passed = bool(x["n"] >= CFG["final_min_trades"] and x["mean"] > 0
                      and x["score"] == x["score"] and x["score"] >= CFG["final_min_score"])
        print(f"\nHOLDOUT, one look -- {ex['signal']}, exit {ex['exit']}")
        print(f"  trades {x['n']}  days {x['days']}  avg trade {100 * x['mean']:+.2f}% after costs  "
              f"score {x['score']:+.2f}")
        print("FINAL " + ("PASS" if passed else "FAIL"))
        json.dump(dict(passed=passed, trades=int(x["n"]), mean=float(x["mean"]), score=float(x["score"]),
                       signal=ex["signal"], exit=ex["exit"], forced=a.force),
                  open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
