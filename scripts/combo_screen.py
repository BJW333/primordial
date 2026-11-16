#!/usr/bin/env python3
"""
combo_screen.py -- can any COMBINATION of simple conditions spot a trending
pump.fun coin BEFORE it jumps? Reads what pumpfun_recorder.py saved.

UNIVERSE (decided at each moment, never in hindsight): coins that are on the
trending list AT THAT 5-minute snapshot, whose address ends in "pump", with
at least $20,000 in the pool and a pool at least 1 hour old.

THE TRADE (same for every rule, frozen):
  A rule fires at one snapshot. Buy at the NEXT snapshot's price (5 minutes
  later). Sell at the first later snapshot where the price is +25% or more
  above the buy (booked as exactly +25%), otherwise sell 60 minutes after
  buying. One trade per coin per 65-minute block.
  Costs: exchange fee each way (1.25% for small coins sliding to 0.30% for
  $20M+ coins, an approximation of pump.fun's published schedule) + the price
  you move with a $500 order (bigger in small pools) + 0.25% each way for
  network tips. If the coin can no longer be sold at the exit (pool under
  $1,000, or the data source no longer lists it), the trade is booked -100%.

THE 12 CONDITIONS (all known at the snapshot; thresholds frozen):
   1 dip_count      third or later lower low in a row (5-minute prices, 2h)
   2 small_buyers   buys this 5m >= 1.5x the hourly pace AND buy count is up
                    more than dollars traded (many small buyers)
   3 hidden_buying  different buyers >= 1.5x different sellers over 15m while
                    the price moved less than 3%
   4 not_pumped     up less than 20% in the last hour and less than 10% in 5m
   5 rotation       another trending pump.fun coin is up 30%+ in 30m and this
                    one is up less than 5%
   6 volume_waking  15m volume >= 2x its 6-hour pace, price moved less than 3%
   7 us_daytime     13:00-21:00 UTC
   8 quiet_climb    up 3% to 15% in the last hour on volume <= 1.5x its pace
   9 quiet_dip      down 8%+ in 30m on below-pace volume
  10 leader_moved   Solana's own coin up 0.5%+ in 15m, this coin up < 2%
  11 repeat_jumper  up 50%+ over 24h but 10% or less in the last hour
  12 down_on_day    down 20%+ over 24h
RULES = every single condition, every pair, every triple: 298 rules.

HOW A WINNER IS JUDGED (pre-stated):
  EXPLORE = the first 30 full days recorded. Score of a rule = how steadily
  it made money day after day (average daily total profit / its day-to-day
  wobble; a day with no trade counts as zero).
  Winner = best score among rules with >= 200 trades on >= 15 days.
  SHUFFLE TEST: slide every coin's conditions to random times so they cannot
  know anything, re-run all 298 rules, keep the best score. 1,000 times.
  EXPLORE PASS = winner beats 95% of those lucky winners AND its average
  trade is > 0 after costs AND still > 0 with costs doubled.
  HOLDOUT = the next 14 full days, looked at ONCE, winner only:
  FINAL PASS = >= 50 trades, average trade > 0 after costs, score >= 2.
  Anything else = FAIL. No re-tuning, no second look.
  Controls printed alongside (not judged): ALL (buy every trending coin),
  SPIKE (buy after a +10% 5-minute jump -- the trade that already failed on
  Binance), RANDOM.

RUN (repo root):
    python3.10 scripts/combo_screen.py --smoke     # fake-data self-test
    python3.10 scripts/combo_screen.py --status    # how much is recorded
    python3.10 scripts/combo_screen.py --explore   # day 31+, ONE look
    python3.10 scripts/combo_screen.py --final     # day 45+, ONE look
"""
import argparse
import glob
import itertools
import json
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "pumpfun_snapshots")
OUT = os.path.join(ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "combo_screen_explore.json")
FINAL_JSON = os.path.join(OUT, "combo_screen_final.json")

CFG = dict(
    cycle_s=300, target=0.25, hold_bars=12,
    min_reserve=20_000, dead_reserve=1_000, min_age_s=3600,
    trade_usd=500, tip_side=0.0025,
    explore_days=30, holdout_days=14, min_cover_days=20,
    min_trades=200, min_days=15, perms=1000, alpha=0.05,
    final_min_trades=50, final_min_score=2.0, seg_gap=36,
    shuffle_guard=301)       # 24h look-back (288 bars) + the 13-bar trade

CONDS = ["dip_count", "small_buyers", "hidden_buying", "not_pumped", "rotation",
         "volume_waking", "us_daytime", "quiet_climb", "quiet_dip",
         "leader_moved", "repeat_jumper", "down_on_day"]
RULES = [r for n in (1, 2, 3) for r in itertools.combinations(range(len(CONDS)), n)]


def rule_name(r):
    return " + ".join(CONDS[i] for i in r)


# ----------------------------------------------------------------- pieces
def fee_side(fdv):
    """Exchange fee per side: 1.25% up to $300k market value, sliding to
    0.30% at $20M+ (approximation of pump.fun's 25-step schedule)."""
    f = np.clip(np.nan_to_num(np.asarray(fdv, float), nan=1.0), 1.0, None)
    x = (np.log(f) - np.log(3e5)) / (np.log(2e7) - np.log(3e5))
    return 0.0125 - np.clip(x, 0, 1) * (0.0125 - 0.0030)


def small_buyers_rule(buys_m5, buys_h1, vol_m5, vol_h1):
    with np.errstate(divide="ignore", invalid="ignore"):
        rb = buys_m5 / (buys_h1 / 12.0)
        rv = vol_m5 / (vol_h1 / 12.0)
    return (rb >= 1.5) & (rb > rv)


def load():
    files = sorted(glob.glob(os.path.join(DIR, "snapshots_*.csv*")))
    if not files or not os.path.exists(os.path.join(DIR, "heartbeat.csv")):
        sys.exit("nothing recorded yet -- start scripts/pumpfun_recorder.py")
    df = pd.concat((pd.read_csv(f, low_memory=False) for f in files),
                   ignore_index=True)
    return df, pd.read_csv(os.path.join(DIR, "heartbeat.csv"))


def windows(hb, cfg):
    """First full day recorded, and the explore / holdout day ranges."""
    d0 = int(hb["cycle"].min()) // 86400 + 1
    return d0, d0 + cfg["explore_days"], d0 + cfg["explore_days"] + cfg["holdout_days"]


def prepare(df, hb, cfg):
    """Turn raw snapshots into: one row per moment a coin was in the universe,
    its 12 yes/no conditions, and what the frozen trade would have returned."""
    H, cyc = cfg["hold_bars"], cfg["cycle_s"]
    df = df[df["token"].astype(str).str.endswith("pump")].copy()
    df["k"] = (df["cycle"] // cyc).astype("int64")
    df = (df.drop_duplicates(["pool", "k"], keep="last")
            .sort_values(["pool", "k"]).reset_index(drop=True))
    num = lambda c: pd.to_numeric(df[c], errors="coerce").to_numpy(float)
    k = df["k"].to_numpy()
    coin = pd.factorize(df["pool"])[0]
    okrow = (df["status"] == "ok").to_numpy() & (num("price_usd") > 0)
    price = np.where(okrow, num("price_usd"), np.nan)
    reserve, fdv = num("reserve_usd"), num("fdv_usd")

    # lay each coin out on an unbroken 5-minute strip (a new strip after a
    # 3-hour hole), so "N snapshots later" is plain arithmetic
    new = np.r_[True, (coin[1:] != coin[:-1]) | (np.diff(k) > cfg["seg_gap"])]
    seg = np.cumsum(new) - 1
    k0 = k[new]
    seg_len = k[np.r_[new[1:], True]] - k0 + 1
    off = np.r_[0, np.cumsum(seg_len)[:-1]]
    pos = off[seg] + (k - k0[seg])
    N = int(seg_len.sum())
    d_seg = np.repeat(np.arange(len(seg_len)), seg_len)
    d_price = np.full(N, np.nan); d_price[pos] = price
    d_res = np.full(N, np.nan); d_res[pos] = np.where(okrow, reserve, np.nan)
    d_gone = np.zeros(N, bool); d_gone[pos] = (df["status"] == "missing").to_numpy()

    def ahead(a, h, fill):
        j = pos + h
        good = j < N
        good[good] = d_seg[j[good]] == seg[good]
        out = np.full(len(pos), fill, dtype=a.dtype)
        out[good] = a[j[good]]
        return out

    # ---- the frozen trade: buy next snapshot, sell at +target or after H bars
    entry = ahead(d_price, 1, np.nan)
    res_in = ahead(d_res, 1, np.nan)
    gross = np.full(len(pos), np.nan)
    res_out = np.full(len(pos), np.nan)
    done = ~np.isfinite(entry)                      # no entry price: no trade
    gross_ok = np.zeros(len(pos), bool)
    for h in range(2, H + 2):                       # target hit on the way
        ph = ahead(d_price, h, np.nan)
        hit = ~done & (ph >= entry * (1 + cfg["target"]))
        gross[hit], res_out[hit] = cfg["target"], ahead(d_res, h, np.nan)[hit]
        done |= hit; gross_ok |= hit
    gone = np.zeros(len(pos), bool)
    for h in (H + 1, H + 2, H + 3):                 # time exit (2 bars of slack)
        ph = ahead(d_price, h, np.nan)
        got = ~done & np.isfinite(ph)
        gross[got], res_out[got] = ph[got] / entry[got] - 1, ahead(d_res, h, np.nan)[got]
        done |= got; gross_ok |= got
        gone |= ahead(d_gone, h, False)
    dead = (~gross_ok & np.isfinite(entry) & gone) | \
           (gross_ok & (res_out < cfg["dead_reserve"]))

    def net(mult):
        c_in = mult * (fee_side(fdv) + cfg["tip_side"] + cfg["trade_usd"] / (res_in / 2))
        c_out = mult * (fee_side(fdv) + cfg["tip_side"] + cfg["trade_usd"] / (res_out / 2))
        r = (1 + gross) * (1 - np.clip(c_in, 0, 1)) * (1 - np.clip(c_out, 0, 1)) - 1
        r[dead] = -1.0
        return r
    net1, net2 = net(1.0), net(2.0)

    # ---- universe at each snapshot (nothing here looks forward)
    age = df["cycle"].to_numpy(float) - num("created")
    uni = (okrow & (num("trending") == 1) & (reserve >= cfg["min_reserve"])
           & (age >= cfg["min_age_s"]))

    # ---- the 12 conditions
    g = lambda c: np.nan_to_num(num(c), nan=0.0)
    c5, c15, c30, c1h, c24 = g("chg_m5"), g("chg_m15"), g("chg_m30"), g("chg_h1"), g("chg_h24")
    v15, v30, v1h, v6h = g("vol_m15"), g("vol_m30"), g("vol_h1"), g("vol_h6")
    C = np.zeros((len(CONDS), len(pos)), bool)

    # 1 dip_count: a low is confirmed one bar later, when price turns up
    prev, nxt = np.r_[np.nan, d_price[:-1]], np.r_[d_price[1:], np.nan]
    same_p, same_n = np.r_[False, d_seg[1:] == d_seg[:-1]], np.r_[d_seg[1:] == d_seg[:-1], False]
    low = (d_price < prev) & (d_price < nxt) & same_p & same_n
    lp = np.flatnonzero(low)
    if len(lp) > 1:
        lower = np.zeros(len(lp), bool)
        lower[1:] = ((d_price[lp][1:] < d_price[lp][:-1])
                     & (d_seg[lp][1:] == d_seg[lp][:-1]) & (np.diff(lp) <= 24))
        cs = np.cumsum(lower)
        run = cs - np.maximum.accumulate(np.where(~lower, cs, 0))
        d_dip = np.zeros(N, bool)
        d_dip[lp[run >= 2] + 1] = True              # third low in a row, confirmed
        C[0] = d_dip[pos]
    C[1] = small_buyers_rule(g("buys_m5"), g("buys_h1"), g("vol_m5"), v1h)
    C[2] = (g("buyers_m15") >= 1.5 * g("sellers_m15")) & (g("buyers_m15") > 0) & (np.abs(c15) <= 3)
    C[3] = (c1h < 20) & (c5 < 10)
    top30 = np.full(int(k.max() - k.min()) + 1, -np.inf)       # best 30m move per snapshot
    np.maximum.at(top30, (k - k.min())[uni], c30[uni])
    C[4] = (top30[k - k.min()] >= 30) & (c30 < 5)
    C[5] = (v15 >= 2 * v6h / 24) & (v15 > 0) & (np.abs(c15) <= 3)
    hour = (df["cycle"].to_numpy() % 86400) // 3600
    C[6] = (hour >= 13) & (hour < 21)
    C[7] = (c1h >= 3) & (c1h <= 15) & (v1h <= 1.5 * v6h / 6)
    C[8] = (c30 <= -8) & (v30 <= v6h / 12)
    sol = df.assign(s=num("sol_usd")).groupby("k")["s"].median()
    sol_chg = (sol / sol.reindex(sol.index - 3).to_numpy() - 1).reindex(k).to_numpy()
    C[9] = (np.nan_to_num(sol_chg, nan=0.0) >= 0.005) & (c15 < 2)
    C[10] = (c24 >= 50) & (c1h <= 10)
    C[11] = c24 <= -20

    ran = np.isin(k, (hb.loc[hb["ok"] == 1, "cycle"] // cyc).to_numpy())
    keep = uni & ran & np.isfinite(net1) & np.isfinite(net2)
    kk = k[keep]
    return dict(C=C[:, keep], net=net1[keep], net2=net2[keep],
                day=(df["cycle"].to_numpy()[keep] // 86400).astype(int),
                block=coin[keep].astype(np.int64) * 10_000_000 + (kk - k.min()) // (H + 1),
                seg=seg[keep], spike=c5[keep] >= 10, pool=df["pool"].to_numpy()[keep], k=kk,
                C_all=C[:, uni], pool_all=df["pool"].to_numpy()[uni], k_all=k[uni])


def score(idx, net, block, day, cfg):
    """Rows where a rule is true -> (trades, days, average trade, steadiness score).
    Score = average DAILY TOTAL profit / (its day-to-day wobble / sqrt(days)),
    over every day in the window (a day with no trade counts as 0).
    Daily totals, not daily averages: a rule that keeps buying after a loss
    would otherwise water its bad days down and look better than it is."""
    if idx.size == 0:
        return 0, 0, np.nan, np.nan, idx
    b = block[idx]
    tr = idx[np.r_[True, b[1:] != b[:-1]]]          # first signal in each block
    r, d = net[tr], day[tr] - day.min()
    ndays = int(day.max() - day.min()) + 1
    tot = np.bincount(d, r, minlength=ndays)
    traded = int((np.bincount(d, minlength=ndays) > 0).sum())
    sc = np.nan
    if tr.size >= cfg["min_trades"] and traded >= cfg["min_days"] and tot.std(ddof=1) > 0:
        sc = tot.mean() / (tot.std(ddof=1) / np.sqrt(ndays))
    return tr.size, traded, r.mean(), sc, tr


def all_rules(C):
    """Every single, pair and triple, as the list of rows where it is true.
    Pairs and triples are filtered from the smaller list, not rebuilt."""
    n = C.shape[0]
    for i in range(n):
        ii = np.flatnonzero(C[i])
        yield (i,), ii
        for j in range(i + 1, n):
            ij = ii[C[j][ii]]
            yield (i, j), ij
            for l in range(j + 1, n):
                yield (i, j, l), ij[C[l][ij]]


def shuffle_index(seg, rng, guard=0):
    """Slide each coin strip's conditions by a random amount (wrapping round).
    guard = the longest look-back of any condition plus the hold time: the
    slide is always at least that far both ways, so a slid condition can
    never have been computed from the very prices its trade is about to earn
    (strips too short for that are slid by half their length)."""
    start = np.flatnonzero(np.r_[True, seg[1:] != seg[:-1]])
    length = np.diff(np.r_[start, len(seg)])
    lo = np.minimum(guard, length // 2)
    shift = lo + (rng.random(len(start)) * (length - 2 * lo + 1)).astype(np.int64)
    shift = np.minimum(shift, length - 1)
    s, L, o = (np.repeat(x, length) for x in (start, length, shift))
    return s + (np.arange(len(seg)) - s + o) % L


def explore(P, mask, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    """ckpt + budget: do the shuffle test in sittings. Shuffle number i always
    uses the same random numbers, so stopping and resuming changes nothing."""
    C, net, net2 = P["C"][:, mask], P["net"][mask], P["net2"][mask]
    block, day, seg = P["block"][mask], P["day"][mask], P["seg"][mask]
    say = (lambda *a: None) if quiet else print
    rows = []
    for r, idx in all_rules(C):
        n, nd, mean, sc, tr = score(idx, net, block, day, cfg)
        rows.append(dict(rule=r, n=n, days=nd, mean=mean, score=sc,
                         mean2x=net2[tr].mean() if n else np.nan))
    tab = pd.DataFrame(rows)
    ok = tab[tab["score"].notna()].sort_values("score", ascending=False)
    say(f"\nmoments in the universe: {len(net):,}   days: {len(np.unique(day))}   "
        f"rules with enough trades: {len(ok)} of {len(RULES)}")
    say("\ncontrols (not judged):")
    rng = np.random.default_rng(seed)
    ones = np.ones(len(net), bool)
    for name, sig in (("ALL (every coin)", ones),
                      ("SPIKE (just jumped 10%)", P["spike"][mask]),
                      ("RANDOM 5%", rng.random(len(net)) < 0.05)):
        n, nd, mean, sc, _ = score(np.flatnonzero(sig), net, block, day, cfg)
        say(f"  {name:22s} trades {n:6d}  avg trade {100 * mean:+6.2f}%  score {sc:+6.2f}")
    say("\ntop rules by score:")
    for _, x in ok.head(12).iterrows():
        say(f"  {rule_name(x['rule']):48s} trades {int(x['n']):5d}  days {int(x['days']):3d}  "
            f"avg {100 * x['mean']:+6.2f}%  2x-cost {100 * x['mean2x']:+6.2f}%  score {x['score']:+6.2f}")
    if ok.empty:
        say("\nEXPLORE FAIL: no rule has enough trades.")
        return dict(passed=False, reason="no rule with enough trades")
    win = ok.iloc[0]
    best = []                                        # the shuffle test
    mark = [len(net), round(float(net.sum()), 6), round(float(win["score"]), 6), cfg["perms"]]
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
        Cs = C[:, shuffle_index(seg, np.random.default_rng([seed, i]),
                                cfg.get("shuffle_guard", 0))]
        m = -np.inf
        for r, idx in all_rules(Cs):
            sc = score(idx, net, block, day, cfg)[3]
            if sc == sc and sc > m:
                m = sc
        best.append(m)
        if not quiet and not budget and i == 9:
            print(f"  shuffle test: ~{(time.time() - t0) / 10 * cfg['perms'] / 60:.0f} min total")
    if ckpt:
        json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
    best = np.array(best)
    p = (1 + int((best >= win["score"]).sum())) / (1 + len(best))
    passed = bool(p <= cfg["alpha"] and win["mean"] > 0 and win["mean2x"] > 0)
    say(f"\nwinner: {rule_name(win['rule'])}")
    say(f"  score {win['score']:+.2f}; lucky winners scored {np.median(best):+.2f} typically, "
        f"{np.quantile(best, 0.95):+.2f} at the 95% mark; chance of this by luck {p:.3f}")
    say(f"  avg trade {100 * win['mean']:+.2f}% after costs, {100 * win['mean2x']:+.2f}% at double costs")
    say("\nEXPLORE " + ("PASS -> holdout decides." if passed else "FAIL."))
    return dict(passed=passed, rule=[int(i) for i in win["rule"]],
                rule_name=rule_name(win["rule"]), score=float(win["score"]), p=float(p),
                mean=float(win["mean"]), mean2x=float(win["mean2x"]), trades=int(win["n"]),
                null95=float(np.quantile(best, 0.95)))


def final(P, mask, rule, cfg):
    sig = np.logical_and.reduce([P["C"][i][mask] for i in rule])
    loose = dict(cfg, min_trades=cfg["final_min_trades"], min_days=5)
    n, nd, mean, sc, _ = score(np.flatnonzero(sig), P["net"][mask], P["block"][mask],
                               P["day"][mask], loose)
    passed = bool(n >= cfg["final_min_trades"] and mean > 0 and sc == sc
                  and sc >= cfg["final_min_score"])
    print(f"\nHOLDOUT, one look -- {rule_name(rule)}")
    print(f"  trades {n}  days {nd}  avg trade {100 * mean:+.2f}% after costs  score {sc:+.2f}")
    print("FINAL " + ("PASS" if passed else "FAIL"))
    return dict(passed=passed, trades=int(n), mean=float(mean), score=float(sc))


# ----------------------------------------------------------------- status
def status(df, hb, cfg):
    d0, d1, d2 = windows(hb, cfg)
    f = lambda d: datetime.fromtimestamp(d * 86400, timezone.utc).strftime("%Y-%m-%d")
    cov = (hb[hb["ok"] == 1].assign(d=lambda x: x["cycle"] // 86400)
           .groupby("d").size() / (86400 // cfg["cycle_s"]))
    full = int((cov.reindex(range(d0, d1)).fillna(0) >= 0.8).sum())
    pump = df[df["token"].astype(str).str.endswith("pump")]
    print(f"rows {len(df):,}   pump.fun coins seen {pump['pool'].nunique():,}")
    print(f"explore window {f(d0)} .. {f(d1 - 1)}   ({full} days so far with 80%+ coverage)")
    print(f"holdout window {f(d1)} .. {f(d2 - 1)}")
    print(f"--explore unlocks {f(d1)} 00:00 UTC, --final unlocks {f(d2)} 00:00 UTC")
    return d0, d1, d2, full


# ------------------------------------------------------------------ smoke
def synth(seed, days=12, n_coins=40, planted=False):
    """Fake recorder output. planted=True hides one real rule in it:
    half the time, us_daytime + small_buyers is followed by a ~19% climb."""
    rng = np.random.default_rng(seed)
    T, k0 = days * 288, 1767225600 // 300          # 2026-01-01 00:00 UTC
    cyc = (k0 + np.arange(T)) * 300
    sol = 70 * np.cumprod(1 + rng.normal(0, 0.001, T))

    def roll(x, w):
        c = np.cumsum(np.r_[0.0, x])
        return c[1:] - c[np.maximum(np.arange(len(x)) + 1 - w, 0)]
    frames = []
    for i in range(n_coins):
        burst = np.convolve(rng.random(T) < 0.01, np.ones(4), "same") > 0
        buys = rng.poisson(20 * np.where(burst, 2.5, 1.0)).astype(float)
        sells = rng.poisson(18, T).astype(float)
        vol = (buys + sells) * rng.lognormal(3.0, 0.6, T)
        hour = (cyc % 86400) // 3600
        ret = rng.normal(0, 0.012, T)
        if planted:
            trig = ((hour >= 13) & (hour < 21)
                    & small_buyers_rule(buys, roll(buys, 12), vol, roll(vol, 12)))
            trig &= rng.random(T) < 0.5                 # only half of them pay off
            ret += 0.03 * (np.convolve(trig, np.r_[0, 0, np.ones(6)], "full")[:T] > 0)
        px = 0.001 * np.cumprod(1 + ret)

        def chg(w):
            out = np.zeros(T)
            out[w:] = (px[w:] / px[:-w] - 1) * 100
            return out
        d = {"cycle": cyc, "ts": cyc, "pool": f"POOL{i}", "token": f"TOK{i}pump",
             "name": f"C{i}", "dex": "pumpswap", "status": "ok", "trending": 1,
             "rank": i + 1, "price_usd": px, "sol_usd": sol, "reserve_usd": 300_000.0,
             "fdv_usd": 30e6, "created": cyc[0] - 10 * 86400}
        for w, n in (("m5", 1), ("m15", 3), ("m30", 6), ("h1", 12), ("h6", 72), ("h24", 288)):
            d["chg_" + w], d["vol_" + w] = chg(n), roll(vol, n)
        for w, n in (("m5", 1), ("m15", 3), ("m30", 6), ("h1", 12)):
            d["buys_" + w], d["sells_" + w] = roll(buys, n), roll(sells, n)
            d["buyers_" + w], d["sellers_" + w] = roll(buys, n) * 0.7, roll(sells, n) * 0.7
        frames.append(pd.DataFrame(d))
    hb = pd.DataFrame({"cycle": cyc, "ok": 1})
    return pd.concat(frames, ignore_index=True), hb


def smoke(seeds):
    cfg = dict(CFG, explore_days=12, min_trades=100, min_days=8, perms=200)
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")
    print("1) the trade is booked correctly (hand-made prices)")
    base = synth(0, days=1, n_coins=1)[0].iloc[:60].copy()
    hb = pd.DataFrame({"cycle": base["cycle"], "ok": 1})
    base["price_usd"] = 1.0
    cost = 2 * (0.003 + 0.0025 + 500 / 150_000)

    def trade(edit, hb=hb):
        d = base.copy()
        edit(d)
        P = prepare(d, hb, cfg)
        j = np.flatnonzero(P["k"] == d["cycle"].iloc[20] // 300)
        return P["net"][j[0]] if len(j) else None
    def hit(d): d.loc[d.index[24], "price_usd"] = 1.30
    def late(d): d.loc[d.index[33]:, "price_usd"] = 0.90
    def vanish(d): d.loc[d.index[30]:, "status"] = "missing"
    check("target hit books +25% minus costs", abs(trade(hit) - (1.25 * (1 - cost / 2) ** 2 - 1)) < 1e-9)
    check("no target: sold after 60 minutes at that price",
          abs(trade(late) - (0.90 * (1 - cost / 2) ** 2 - 1)) < 1e-9)
    check("coin no longer listed at the exit books -100%", trade(vanish) == -1.0)
    d = base.iloc[:30].copy()
    check("recorder was off at the exit: trade not counted",
          20 not in (prepare(d, hb, cfg)["k"] - d["cycle"].iloc[0] // 300))
    print("2) conditions never look ahead")
    full = synth(1, days=3, n_coins=6)
    cut = full[0]["cycle"].iloc[400]
    A = prepare(*full, cfg)
    B = prepare(full[0][full[0]["cycle"] <= cut], full[1], cfg)
    ka = pd.MultiIndex.from_arrays([A["pool_all"], A["k_all"]])
    kb = pd.MultiIndex.from_arrays([B["pool_all"], B["k_all"]])
    ia = ka.get_indexer(kb)
    check("dropping all later data leaves every earlier condition unchanged",
          (ia >= 0).all() and (A["C_all"][:, ia] == B["C_all"]).all())
    d = base.copy()
    d["price_usd"] = np.r_[np.ones(10), [.98, .96, .97, .95, .93, .94, .92, .90, .91], np.ones(41)]
    P = prepare(d, hb, cfg)
    got = P["k_all"][P["C_all"][0]] - d["cycle"].iloc[0] // 300
    check("dip_count fires one bar after the third lower low", list(got) == [18])
    print(f"3) fake data, no real rule in it, costs switched off ({seeds} runs): "
          "should pass by luck about 1 time in 20")
    free = dict(cfg, tip_side=0.0, trade_usd=0.0)
    passes = 0
    for s in range(seeds):
        df, hb2 = synth(100 + s)
        df["fdv_usd"] = 1e12
        P = prepare(df, hb2, free)
        P["net"] = (1 + P["net"]) / (1 - 0.003) ** 2 - 1; P["net2"] = P["net"] + 1e-9
        res = explore(P, np.ones(len(P["net"]), bool), free, seed=s, quiet=True)
        passes += res["passed"]
    print(f"     false passes: {passes} of {seeds}")
    check("false-pass rate is not inflated", passes <= max(1, int(0.15 * seeds)))
    print("4) fake data WITH costs, no real rule: must fail")
    P = prepare(*synth(5), cfg)
    check("noise fails", not explore(P, np.ones(len(P["net"]), bool), cfg, quiet=True)["passed"])
    print("5) fake data with one planted rule (us_daytime + small_buyers): must be found")
    P = prepare(*synth(6, planted=True), cfg)
    res = explore(P, np.ones(len(P["net"]), bool), cfg)
    check("planted rule passes and the winner contains both planted conditions",
          res["passed"] and {6, 1} <= set(res["rule"]))
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=4)
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--explore", action="store_true")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help="override a lock. A PROCESS VIOLATION: write it in the prereg.")
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    df, hb = load()
    d0, d1, d2, full = status(df, hb, CFG)
    today = int(time.time()) // 86400
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/combo_screen_explore.json). One look only.")
        if (today < d1 or full < CFG["min_cover_days"]) and not a.force:
            sys.exit("not enough recorded yet for the explore look.")
        P = prepare(df, hb, CFG)
        res = explore(P, (P["day"] >= d0) & (P["day"] < d1), CFG)
        os.makedirs(OUT, exist_ok=True)
        json.dump(dict(res, cfg=CFG, forced=a.force), open(EXPLORE_JSON, "w"), indent=1)
    elif a.final:
        if not os.path.exists(EXPLORE_JSON):
            sys.exit("run --explore first.")
        ex = json.load(open(EXPLORE_JSON))
        if not ex["passed"]:
            sys.exit("explore FAILED -- there is no winner to test. Closed.")
        if os.path.exists(FINAL_JSON) and not a.force:
            sys.exit("final already run once. One look only.")
        if today < d2 and not a.force:
            sys.exit("holdout window not finished yet.")
        P = prepare(df, hb, CFG)
        res = final(P, (P["day"] >= d1) & (P["day"] < d2), ex["rule"], CFG)
        json.dump(dict(res, rule=ex["rule_name"], forced=a.force), open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
