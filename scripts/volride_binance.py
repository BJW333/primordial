#!/usr/bin/env python3
"""
volride_binance.py -- Blake's "volume-spike ride": every hour take the coins
whose trading volume just spiked, buy the ones a TREND indicator likes, take
+10% (or +15%) and get out. Does any trend indicator pick the winners?

DATA: the Binance hourly history already on disk (data/binance_1h, fetched by
combo_binance.py). Same base universe: USDT coins, no stablecoins / wrapped /
tokenized stocks, at least $1M a day, the 20 biggest left out.

SPIKED UNIVERSE (decided each hour from the past only): a coin whose last
3 hours of volume are at least 2x its own normal pace (median hour of the
prior 7 days). If more than 100 coins qualify, the 100 biggest spikes.

THE TRADE (frozen): rule fires at an hour's close -> buy next hour's open.
  * a sell order rests at +10% (variant A) or +15% (variant B);
  * at every hourly close, if the price is 10% or more below the buy, sell
    at that close (so a stop can fill worse than -10%);
  * otherwise sell at the close 12 hours after buying.
One trade per coin per 13-hour block. Cost 0.35% each way; double cost shown.

SEVEN TREND CONDITIONS (known at the hour's close; thresholds frozen):
   1 up_3h         up 3%+ over the last 3 hours
   2 up_24h        up 5%+ over the last 24 hours
   3 above_avg     price above its own 24-hour average
   4 new_high      highest hourly close of the last 48 hours
   5 buyers_lead   buyers were 55%+ of the last 3 hours' volume
   6 steady_climb  at least 4 of the last 6 hourly closes were up
   7 market_up     Bitcoin is up over the last 24 hours
RULES = every single, pair and triple = 63, each with exit A and exit B = 126.

VERDICT (pre-stated; prereg/VOLRIDE_PREREG.md):
  EXPLORE 2021-06-01 .. 2025-10-31. Score = average daily total profit / its
  day-to-day wobble. Winner = best score over all 126 (rule, exit) pairs with
  >= 1,000 trades on >= 250 days. Shuffle test, 300 runs: each coin's
  conditions slid 200+ hours along its own history, best score over all 126.
  PASS = winner beats 95% of shuffled winners AND average trade > 0 after
  costs AND > 0 at double costs.
  HOLDOUT 2025-11-01 .. 2026-10-31, winner only, ONE look:
  FINAL PASS = >= 100 trades, average trade > 0 after costs, score >= 2.

RUN (repo root):
    python3.10 scripts/volride_binance.py --smoke
    python3.10 scripts/volride_binance.py --explore | tee logs/volride_explore.txt
    python3.10 scripts/volride_binance.py --final   | tee logs/volride_final.txt
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_screen as cs                                    # rules, score, shuffle
import combo_binance as cb                                   # data cache, universe filters

OUT = os.path.join(cb.ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "volride_explore.json")
FINAL_JSON = os.path.join(OUT, "volride_final.json")
CKPT = os.path.join(OUT, "volride_explore.ckpt.json")

CFG = dict(
    h_first=cb.CFG["h_first"], h_judge=cb.CFG["h_judge"],
    h_hold=cb.CFG["h_hold"], h_end=cb.CFG["h_end"],
    exits={"A +10%": 0.10, "B +15%": 0.15}, stop=0.10, hold_bars=12, cost_side=0.0035,
    spike_mult=2.0, top_n=100, min_dollar_day=1_000_000, drop_top=20,
    min_trades=1000, min_days=250, perms=300, alpha=0.05,
    final_min_trades=100, final_min_score=2.0,
    shuffle_guard=200)       # longest look-back (48h) + 24h + the 13h trade, with room

CONDS = ["up_3h", "up_24h", "above_avg", "new_high", "buyers_lead",
         "steady_climb", "market_up"]


def prepare(syms, load, cfg):
    """One row per (coin, hour) in the base universe, flagged spiked or not,
    with the 7 conditions and what each exit variant would have returned."""
    H, STOP = cfg["hold_bars"], cfg["stop"]
    syms = [s for s in syms if not cb.BAD.search(s)
            and not cb.stock_token(s, int(load(s)["h"][0]))]
    d0, nd = cfg["h_first"] // 24, (cfg["h_end"] - cfg["h_first"]) // 24 + 1
    nh = cfg["h_end"] - cfg["h_first"]

    V = np.full((nd, len(syms)), np.nan, np.float32)        # dollars traded per day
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

    btc24 = np.full(nh, np.nan)                              # Bitcoin's 24-hour move
    if "BTCUSDT" in syms:
        a = load("BTCUSDT")
        c = dense(a, "c", a["h"][0], a["h"][-1] - a["h"][0] + 1)
        r = np.full(len(c), np.nan)
        r[24:] = c[24:] / c[:-24] - 1
        i = a["h"][0] + np.arange(len(c)) - cfg["h_first"]
        ok = (i >= 0) & (i < nh)
        btc24[i[ok]] = r[ok]

    parts = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for j, s in enumerate(syms):
            a = load(s)
            h0, L = int(a["h"][0]), int(a["h"][-1] - a["h"][0] + 1)
            if L < 200:
                continue
            o, hi, c, qv, tb = (dense(a, k, h0, L) for k in ("o", "hi", "c", "qv", "tb"))
            hh = h0 + np.arange(L)
            S = pd.Series

            def ret(w):
                out = np.full(L, np.nan)
                out[w:] = c[w:] / c[:-w] - 1
                return out
            r1, r3, r24 = ret(1), ret(3), ret(24)
            pace = S(qv).rolling(168, min_periods=72).median().shift(1).to_numpy()
            q3 = S(qv).rolling(3).sum().to_numpy()
            tb3 = S(tb).rolling(3).sum().to_numpy()
            spike = q3 / (3 * pace)                         # 3h volume vs normal

            C = np.zeros((len(CONDS), L), bool)
            C[0] = r3 >= 0.03
            C[1] = r24 >= 0.05
            C[2] = c > S(c).rolling(24, min_periods=24).mean().to_numpy()
            C[3] = c > S(c).rolling(48, min_periods=48).max().shift(1).to_numpy()
            C[4] = tb3 / q3 >= 0.55
            C[5] = S((r1 > 0).astype(float)).rolling(6, min_periods=6).sum().to_numpy() >= 4
            gi = hh - cfg["h_first"]
            inside = (gi >= 0) & (gi < nh)
            b = np.full(L, np.nan)
            b[inside] = btc24[gi[inside]]
            C[6] = b > 0

            def fwd(x, k):
                out = np.full(L, np.nan)
                out[:-k] = x[k:]
                return out
            entry = fwd(o, 1)                               # buy next hour's open
            gross = {}
            for name, T in cfg["exits"].items():
                g = np.full(L, np.nan)
                done = ~np.isfinite(entry)
                last = np.full(L, np.nan)
                for k in range(1, H + 1):
                    hk, ck = fwd(hi, k), fwd(c, k)
                    hit = ~done & (hk >= entry * (1 + T))   # resting sell fills
                    g[hit] = T
                    done |= hit
                    cut = ~done & (ck <= entry * (1 - STOP))  # stop, checked at the close
                    g[cut] = ck[cut] / entry[cut] - 1
                    done |= cut
                    last = np.where(np.isfinite(ck), ck, last)
                rest = ~done & np.isfinite(last)            # time exit / data ended
                g[rest] = last[rest] / entry[rest] - 1
                gross[name] = g

            di = hh // 24 - d0
            u = np.zeros(L, bool)
            ok = (di >= 0) & (di < nd)
            u[ok] = uni_day[di[ok], j]
            u &= np.isfinite(c) & (hh >= cfg["h_judge"]) & (hh < cfg["h_end"])
            if u.any():
                parts.append(dict(coin=np.full(int(u.sum()), j), h=hh[u], C=C[:, u],
                                  spike=np.nan_to_num(spike[u], nan=0.0),
                                  **{"g_" + k: v[u] for k, v in gross.items()}))
    if not parts:
        sys.exit("no coin-hours in the universe")
    cat = lambda k: np.concatenate([p[k] for p in parts], axis=-1)
    coin, h, C, spike = cat("coin"), cat("h"), cat("C"), cat("spike")

    # spiked universe: >= 2x normal, and among the 100 biggest spikes that hour
    cand = np.flatnonzero(spike >= cfg["spike_mult"])
    order = cand[np.lexsort((-spike[cand], h[cand]))]
    first = np.r_[True, h[order][1:] != h[order][:-1]]
    rank = np.arange(len(order)) - np.maximum.accumulate(np.where(first, np.arange(len(order)), 0))
    spiked = np.zeros(len(h), bool)
    spiked[order[rank < cfg["top_n"]]] = True

    P = dict(coin=coin, h=h, C_all=C, spiked_all=spiked, day_all=(h // 24).astype(int),
             block_all=coin.astype(np.int64) * 10_000_000 + (h - cfg["h_first"]) // (H + 1))
    net = lambda g, m: (1 + g) * (1 - m * cfg["cost_side"]) ** 2 - 1
    valid = np.ones(len(h), bool)
    for name in cfg["exits"]:
        g = cat("g_" + name)
        P["net_all_" + name], P["net2_all_" + name] = net(g, 1), net(g, 2)
        valid &= np.isfinite(g)
    P["valid_all"] = valid
    return P


def table(C, X, block, day, cfg):
    """Score every (rule, exit). X = {exit: (net, net at double cost)}."""
    rows = []
    for r, idx in cs.all_rules(C):
        for name, (net, net2) in X.items():
            n, nd, mean, sc, tr = cs.score(idx, net, block, day, cfg)
            rows.append(dict(rule=r, exit=name, n=n, days=nd, mean=mean, score=sc,
                             mean2x=net2[tr].mean() if n else np.nan))
    return rows


def explore(P, win, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    """win = which base rows (a time window) to use. Trades come only from the
    spiked rows inside it. SHUFFLE: each coin's conditions are slid along its
    FULL hourly history inside the window (not just its spiked hours), at
    least shuffle_guard hours away, then read off at the spiked hours -- so
    every shuffle is different even for a coin with few spiked hours."""
    say = (lambda *a: None) if quiet else print
    B = np.flatnonzero(win)                                  # base rows in the window
    inK = (P["spiked_all"] & P["valid_all"])[B]
    K, posK, segB = B[inK], np.flatnonzero(inK), P["coin"][B]
    C, block, day = P["C_all"][:, K], P["block_all"][K], P["day_all"][K]
    X = {name: (P["net_all_" + name][K], P["net2_all_" + name][K]) for name in cfg["exits"]}
    say(f"\nspiked coin-hours: {len(K):,} of {len(B):,}   days: {len(np.unique(day))}")
    say("\ncontrols (not judged), average trade after costs:")
    V = B[P["valid_all"][B]]
    for name in cfg["exits"]:
        a = cs.score(np.arange(len(V)), P["net_all_" + name][V], P["block_all"][V], P["day_all"][V], cfg)
        s = cs.score(np.arange(len(K)), X[name][0], block, day, cfg)
        say(f"  exit {name}:  every coin, no volume filter {100 * a[2]:+.2f}% (n={a[0]:,})   "
            f"every SPIKED coin {100 * s[2]:+.2f}% (n={s[0]:,}, score {s[3]:+.2f})")
    rows = pd.DataFrame(table(C, X, block, day, cfg))
    ok = rows[rows["score"].notna()].sort_values("score", ascending=False)
    say(f"\n(rule, exit) pairs with enough trades: {len(ok)} of {len(rows)}\n\ntop by score:")
    for _, x in ok.head(12).iterrows():
        say(f"  {cs.rule_name(x['rule']):40s} exit {x['exit']}  trades {int(x['n']):6d}  days {int(x['days']):4d}  "
            f"avg {100 * x['mean']:+6.2f}%  2x-cost {100 * x['mean2x']:+6.2f}%  score {x['score']:+6.2f}")
    if ok.empty:
        say("\nEXPLORE FAIL: nothing has enough trades.")
        return dict(passed=False, reason="nothing with enough trades")
    win = ok.iloc[0]
    best = []                 # ckpt + budget: do the shuffle test in sittings; shuffle i
    mark = [len(K), round(float(win["score"]), 6), cfg["perms"]]   # always uses the same numbers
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
        slid = cs.shuffle_index(segB, np.random.default_rng([seed, i]), cfg["shuffle_guard"])
        Cs = P["C_all"][:, B[slid[posK]]]
        sc = [x["score"] for x in table(Cs, X, block, day, cfg) if x["score"] == x["score"]]
        best.append(max(sc) if sc else -np.inf)
    if ckpt:
        json.dump(dict(mark=mark, best=best), open(ckpt, "w"))
    best = np.array(best)
    p = (1 + int((best >= win["score"]).sum())) / (1 + len(best))
    passed = bool(p <= cfg["alpha"] and win["mean"] > 0 and win["mean2x"] > 0)
    say(f"\nwinner: {cs.rule_name(win['rule'])}, exit {win['exit']}")
    say(f"  score {win['score']:+.2f}; shuffled winners scored {np.median(best):+.2f} typically, "
        f"{np.quantile(best, 0.95):+.2f} at the 95% mark; chance of this by luck {p:.3f}")
    say(f"  avg trade {100 * win['mean']:+.2f}% after costs, {100 * win['mean2x']:+.2f}% at double costs")
    say("\nEXPLORE " + ("PASS -> holdout decides." if passed else "FAIL."))
    return dict(passed=passed, rule=[int(i) for i in win["rule"]], exit=win["exit"],
                rule_name=cs.rule_name(win["rule"]), score=float(win["score"]), p=float(p),
                mean=float(win["mean"]), mean2x=float(win["mean2x"]), trades=int(win["n"]),
                null95=float(np.quantile(best, 0.95)), null_median=float(np.median(best)))


def trades_of(P, win, rule, name, cfg):
    K = np.flatnonzero(win & P["spiked_all"] & P["valid_all"])
    idx = np.flatnonzero(np.logical_and.reduce([P["C_all"][i][K] for i in rule]))
    return K, cs.score(idx, P["net_all_" + name][K], P["block_all"][K], P["day_all"][K], cfg)


def by_year(P, win, rule, name, cfg):
    K, (n, nd, mean, sc, tr) = trades_of(P, win, rule, name, cfg)
    yr = pd.to_datetime(P["day_all"][K][tr] * 86400, unit="s").year
    r = P["net_all_" + name][K][tr]
    print("  winner by year: " + "  ".join(
        f"{y} {100 * r[yr == y].mean():+.2f}% (n={int((yr == y).sum())})" for y in np.unique(yr)))


# ------------------------------------------------------------------ smoke
def synth(seed, cfg, planted=False):
    """combo_binance's fake coins; planted=True hides one rule: in a spiked
    hour, buyers_lead + market_up is followed by a ~15% climb."""
    coins = cb.synth(seed, cfg=cfg)
    if not planted:
        return coins
    rng = np.random.default_rng(seed + 1)
    b = coins["BTCUSDT"]["c"]
    up = np.r_[np.zeros(24, bool), b[24:] > b[:-24]]
    for s, a in coins.items():
        if s in ("BTCUSDT", "ETHUSDT"):
            continue
        q, t = pd.Series(a["qv"]), pd.Series(a["tb"])
        pace = q.rolling(168, min_periods=72).median().shift(1)
        with np.errstate(invalid="ignore"):
            trig = ((q.rolling(3).sum() / (3 * pace) >= 2)
                    & (t.rolling(3).sum() / q.rolling(3).sum() >= 0.55)).to_numpy() & up
        T = len(q)
        drift = 0.035 * (np.convolve(trig, np.r_[0, np.ones(4)], "full")[:T] > 0)
        c = a["c"] * np.cumprod(1 + drift)
        o = np.r_[c[0], c[:-1]]
        a.update(c=c, o=o, hi=np.maximum(o, c) * 1.002)
    return coins


def smoke(seeds):
    base = dict(CFG, h_first=cb.hour_of("2026-01-01"))
    cfg = dict(base, h_judge=base["h_first"] + 40 * 24, h_end=base["h_first"] + 200 * 24,
               min_trades=150, min_days=40, perms=100, drop_top=2)
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")

    def run(coins, c=cfg):
        return prepare(sorted(coins), lambda s: coins[s], c)
    print("1) the trade is booked correctly (hand-made prices)")
    coins = synth(0, cfg)
    sym, t = "C005USDT", 100 * 24 + 7
    cost = (1 - cfg["cost_side"]) ** 2

    def trade(edit, exit="A +10%"):
        d = dict(coins)
        d[sym] = {k: v.copy() for k, v in coins[sym].items()}
        for k in ("o", "hi", "c"):
            d[sym][k][:] = 1.0
        edit(d[sym])
        P = run(d)
        m = (P["coin"] == sorted(d).index(sym)) & (P["h"] == cfg["h_first"] + t)
        return P["net_all_" + exit][m][0] if m.any() else None

    def touch(a): a["hi"][t + 3] = 1.11
    def stop(a): a["c"][t + 2] = 0.85; a["hi"][t + 5] = 1.2
    def both(a): a["hi"][t + 2] = 1.11; a["c"][t + 2] = 0.80
    def late(a): a["c"][t + 12:] = 1.04
    def ends(a):
        for k in a:
            a[k] = a[k][:t + 4]
        a["c"][t + 3] = 0.95
    near = lambda x, y: x is not None and abs(x - y) < 1e-9
    check("touches +10%: books +10% minus costs", near(trade(touch), 1.10 * cost - 1))
    check("same touch does not fill the +15% order", near(trade(touch, "B +15%"), 1.0 * cost - 1))
    check("closes 15% down: sold at that close, later rally ignored", near(trade(stop), 0.85 * cost - 1))
    check("target and stop in the same hour: the resting sell wins", near(trade(both), 1.10 * cost - 1))
    check("neither: sold at the close 12 hours after buying", near(trade(late), 1.04 * cost - 1))
    check("coin's data ends mid-trade: sold at its last price", near(trade(ends), 0.95 * cost - 1))
    print("2) nothing looks ahead; the spiked universe is what it says")
    A = run(coins)
    cut = cfg["h_first"] + 120 * 24
    B = run({s: {k: v[a["h"] <= cut] for k, v in a.items()} for s, a in coins.items()},
            dict(cfg, h_end=cut + 1))
    ia = pd.MultiIndex.from_arrays([A["coin"], A["h"]]).get_indexer(
        pd.MultiIndex.from_arrays([B["coin"], B["h"]]))
    check("dropping all later data leaves every earlier condition and spike flag unchanged",
          len(ia) > 1000 and (ia >= 0).all() and (A["C_all"][:, ia] == B["C_all"]).all()
          and (A["spiked_all"][ia] == B["spiked_all"]).all())
    few = run(coins, dict(cfg, top_n=3))
    per_hour = np.bincount(few["h"][few["spiked_all"]] - cfg["h_first"])
    check("never more than top_n spiked coins in an hour", per_hour.max() <= 3)
    share = A["spiked_all"].mean()
    check(f"spiked share is a minority of coin-hours ({100 * share:.1f}%)", 0.005 < share < 0.5)
    print(f"3) fake data, no real rule, costs off ({seeds} runs): should pass about 1 time in 20")
    free = dict(cfg, cost_side=0.0)
    passes = 0
    for s in range(seeds):
        P = run(synth(100 + s, cfg), free)
        for name in cfg["exits"]:
            P["net2_all_" + name] = P["net_all_" + name] + 1e-9
        passes += explore(P, np.ones(len(P["h"]), bool), free, seed=s, quiet=True)["passed"]
    print(f"     false passes: {passes} of {seeds}")
    check("false-pass rate is not inflated", passes <= max(1, int(0.15 * seeds)))
    print("4) fake data WITH costs, no real rule: must fail")
    P = run(synth(5, cfg))
    check("noise fails", not explore(P, np.ones(len(P["h"]), bool), cfg, quiet=True)["passed"])
    print("5) fake data with one planted rule (buyers_lead + market_up): must be found")
    P = run(synth(6, cfg, planted=True))
    res = explore(P, np.ones(len(P["h"]), bool), cfg)
    check("planted rule passes and the winner contains both planted conditions",
          res["passed"] and {4, 6} <= set(res["rule"]))
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "explore", "final", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=4)
    ap.add_argument("--budget", type=int, default=0,
                    help="explore: stop the shuffle test after N seconds; re-run to continue")
    a = ap.parse_args()
    cs.CONDS[:] = CONDS
    if a.smoke:
        return smoke(a.smoke_seeds)
    syms, load = cb.cache()
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/volride_explore.json). One look only.")
        P = prepare(syms, load, CFG)
        win = P["h"] < CFG["h_hold"]
        os.makedirs(OUT, exist_ok=True)
        res = explore(P, win, CFG, ckpt=CKPT, budget=a.budget or None)
        if res.get("unfinished"):
            return
        if "rule" in res:
            by_year(P, win, res["rule"], res["exit"], CFG)
        json.dump(dict(res, cfg=CFG, forced=a.force), open(EXPLORE_JSON, "w"), indent=1)
    elif a.final:
        if not os.path.exists(EXPLORE_JSON):
            sys.exit("run --explore first.")
        ex = json.load(open(EXPLORE_JSON))
        if not ex["passed"]:
            sys.exit("explore FAILED -- there is no winner to test. Closed.")
        if os.path.exists(FINAL_JSON) and not a.force:
            sys.exit("final already run once. One look only.")
        P = prepare(syms, load, CFG)
        loose = dict(CFG, min_trades=CFG["final_min_trades"], min_days=5)
        _, (n, nd, mean, sc, _) = trades_of(P, P["h"] >= CFG["h_hold"], ex["rule"], ex["exit"], loose)
        passed = bool(n >= CFG["final_min_trades"] and mean > 0 and sc == sc
                      and sc >= CFG["final_min_score"])
        print(f"\nHOLDOUT, one look -- {ex['rule_name']}, exit {ex['exit']}")
        print(f"  trades {n}  days {nd}  avg trade {100 * mean:+.2f}% after costs  score {sc:+.2f}")
        print("FINAL " + ("PASS" if passed else "FAIL"))
        json.dump(dict(passed=passed, trades=int(n), mean=float(mean), score=float(sc),
                       rule=ex["rule_name"], exit=ex["exit"], forced=a.force),
                  open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
