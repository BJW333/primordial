#!/usr/bin/env python3
"""
clockshock_screen.py -- two STRUCTURAL, higher-frequency crypto effects on the
10 biggest coins, each with a published source and a reason to exist:

  CLOCK  (who is awake): Quantpedia found Bitcoin's gains bunch into 21:00-23:00
         UTC (every big stock market shut), and that US stock-market hours beat
         the rest of the day.
  SHOCK  (forced sellers): leveraged traders are liquidated in a crash, price
         overshoots, then snaps back over the next hours (Miralles-Quiros 2022
         found this on Bitcoin after large hourly drops).

DATA / UNIVERSE / SLOTS: exactly as majors_screen.py (Binance hourly, the 10
most-traded coins each day, 10 equal slots, long only).

FIVE ROWS (frozen):
  K1 late_us       hold every top-10 coin from 21:00 to 23:00 UTC, every day
  K2 us_hours      hold from 15:00 to 21:00 UTC, Monday to Friday
  S1 rebound_6h    after a CRASH HOUR, buy at that hour's close, sell 6h later
  S2 rebound_24h   same, sell 24h later
  S3 rebound_mkt   S2, only if Bitcoin also had a crash hour (3x) that same hour
  "crash hour" = the coin fell at least 2% in the hour AND at least 4x its usual
  hourly move (trailing 7 days). A new crash while holding restarts the clock.

COSTS: 0.10% each way (judged); before-cost and double-cost Sharpe also shown.
Rebound rows are also shown bought ONE HOUR LATE (is it a speed game?).

VERDICT (pre-stated; prereg/CLOCKSHOCK_PREREG.md):
  EXPLORE 2021-06-01 .. 2025-10-31. Score = Sharpe of daily profit. Rebound rows
  need >= 100 trades. Winner = best score.
  SHUFFLE TEST, 200 runs, as majors_screen (hourly moves re-dealt in one common
  random order, each coin's calm / wild periods kept): all rows re-run, best kept.
  PASS = winner beats 95% of shuffled winners AND Sharpe >= 0.7 AND profit in
  both halves AND Sharpe > 0 at double costs.
  HOLDOUT 2025-11-01 .. 2026-10-31, winner only, ONE look: Sharpe >= 0.7 and
  profit > 0.

RUN (repo root):
    python3.10 scripts/clockshock_screen.py --smoke
    python3.10 scripts/clockshock_screen.py --explore [--budget N] | tee logs/clockshock_explore.txt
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

OUT = os.path.join(cb.ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "clockshock_explore.json")
FINAL_JSON = os.path.join(OUT, "clockshock_final.json")
CKPT = os.path.join(OUT, "clockshock_explore.ckpt.json")

CFG = dict(mj.CFG, crash_mult=4.0, crash_min=0.02, btc_mult=3.0, min_trades=100)
ROWS = ["late_us", "us_hours", "rebound_6h", "rebound_24h", "rebound_mkt"]
CLOCK = ("late_us", "us_hours")


def crash(r, cfg, mult):
    with np.errstate(invalid="ignore"):
        vol = pd.Series(r).rolling(cfg["vol_h"], min_periods=72).std().shift(1).to_numpy()
        return (r <= -cfg["crash_min"]) & (r <= -mult * vol)


def after(sig, hold, late=0):
    """Held during the `hold` hours after each signal hour (bought at its close;
    late=1 -> bought one hour later, sold at the same time)."""
    kernel = np.r_[np.zeros(1 + late), np.ones(hold - late)]
    return np.convolve(sig.astype(float), kernel, "full")[:len(sig)] > 0


def run_rows(C, E, syms, cfg, cost=None, late=0):
    cost = cfg["cost_side"] if cost is None else cost
    N, T = C.shape
    hod = (cfg["h_first"] + np.arange(T)) % 24                    # UTC hour each bar starts
    dow = ((cfg["h_first"] + np.arange(T)) // 24 + 3) % 7         # 0 = Monday
    clock = {"late_us": (hod >= 21) & (hod < 23), "us_hours": (hod >= 15) & (hod < 21) & (dow < 5)}
    ret = np.zeros((N, T))
    with np.errstate(invalid="ignore", divide="ignore"):
        ret[:, 1:] = np.nan_to_num(C[:, 1:] / C[:, :-1] - 1)
    btc = syms.index("BTCUSDT") if "BTCUSDT" in syms else None
    btc_crash = crash(ret[btc], cfg, cfg["btc_mult"]) if btc is not None else np.zeros(T, bool)
    pnl = {r: np.zeros(T) for r in ROWS}
    ntr = {r: 0 for r in ROWS}
    for i in range(N):
        live = np.isfinite(C[i])
        sig = crash(ret[i], cfg, cfg["crash_mult"]) & E[i] & live
        held = {"late_us": clock["late_us"] & E[i] & live, "us_hours": clock["us_hours"] & E[i] & live,
                "rebound_6h": after(sig, 6, late), "rebound_24h": after(sig, 24, late),
                "rebound_mkt": after(sig & btc_crash, 24, late)}
        for name, h in held.items():
            h = (h & live).astype(float)
            prev = np.r_[0.0, h[:-1]]
            pnl[name] += (h * ret[i] - cost * np.abs(h - prev)) / cfg["top"]   # pays on the way in and out
            ntr[name] += int(((h > 0) & (prev == 0)).sum())
    return pnl, ntr


def explore(P, lo, hi, cfg, seed=7, quiet=False, ckpt=None, budget=None):
    say = (lambda *a: None) if quiet else print
    mid = lo + (hi - lo) // 48 * 24
    C, E, syms = P["C"], P["E"], P["syms"]
    pnl, ntr = run_rows(C, E, syms, cfg)
    gross = run_rows(C, E, syms, cfg, 0.0)[0]
    twice = run_rows(C, E, syms, cfg, 2 * cfg["cost_side"])[0]
    late = run_rows(C, E, syms, cfg, late=1)[0]
    say(f"\ncoins ever in the top {cfg['top']}: {len(syms)}   days: {(hi - lo) // 24}")
    say("\nrow           trades   a year  Sharpe  worst  1st half  2nd half  Sharpe before costs  Sharpe@2x  Sharpe 1h late")
    tab = []
    for r in ROWS:
        s, a, b = mj.stats(pnl[r], lo, hi), mj.stats(pnl[r], lo, mid), mj.stats(pnl[r], mid, hi)
        row = dict(row=r, trades=ntr[r], **s, half1=a["total"], half2=b["total"],
                   sharpe_gross=mj.stats(gross[r], lo, hi)["sharpe"], sharpe2x=mj.stats(twice[r], lo, hi)["sharpe"],
                   sharpe_late=mj.stats(late[r], lo, hi)["sharpe"])
        row["judged"] = bool(r in CLOCK or row["trades"] >= cfg["min_trades"])
        tab.append(row)
        say(f"{r:12s} {row['trades']:7d}  {100 * s['ann']:+6.1f}%  {s['sharpe']:+5.2f}  {100 * s['worst']:4.0f}%  "
            f"{100 * a['total']:+7.1f}%  {100 * b['total']:+7.1f}%  {row['sharpe_gross']:+18.2f}  {row['sharpe2x']:+8.2f}  "
            f"{row['sharpe_late']:+13.2f}" + ("" if row["judged"] else "   (too few trades, not judged)"))
    ok = [x for x in tab if x["judged"]]
    win = max(ok, key=lambda x: x["sharpe"])
    best = []
    mark = [len(syms), round(win["sharpe"], 6), cfg["perms"]]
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
        Cs = mj.shuffled(C, cfg, np.random.default_rng([seed, i]))
        ps, ns = run_rows(Cs, E, syms, cfg)
        best.append(max(mj.stats(ps[r], lo, hi)["sharpe"] for r in ROWS
                        if r in CLOCK or ns[r] >= cfg["min_trades"]))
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
                null95=float(np.quantile(best, 0.95)), null_median=float(np.median(best)), table=tab)


# ------------------------------------------------------------------ smoke
def planted(seed, cfg, kind):
    coins = mj.synth(seed, cfg)
    for s, a in coins.items():
        r = np.r_[0.0, a["c"][1:] / a["c"][:-1] - 1]
        hod = a["h"] % 24
        if kind == "clock":
            r = r + 0.004 * ((hod == 21) | (hod == 22))
        if kind == "rebound":
            big = crash(r, cfg, cfg["crash_mult"])
            r = r + 0.004 * (np.convolve(big, np.r_[0.0, np.ones(8)], "full")[:len(r)] > 0)
        a["c"] = a["c"][0] * np.cumprod(1 + r)
    return coins


def smoke(seeds):
    base = dict(CFG, h_first=cb.hour_of("2026-01-01"))
    cfg = dict(base, h_judge=base["h_first"] + 120 * 24, h_hold=base["h_first"] + 420 * 24,
               h_end=base["h_first"] + 420 * 24, perms=60, min_trades=30)
    lo, hi = cfg["h_judge"] - cfg["h_first"], cfg["h_hold"] - cfg["h_first"]
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")
    run = lambda coins: mj.prepare(sorted(coins), lambda s: coins[s], cfg)
    print("1) the rows do what they say (hand-made prices)")
    T = 24 * 60
    C = np.full((2, T), 100.0)
    C[0] = 100 * np.cumprod(1 + 0.001 * np.sin(np.arange(T) / 3.0))         # BTC, gentle wobble
    C[1] = C[0].copy()
    C[1, 1000:] *= 0.90                                                      # coin 2 crashes alone at bar 1000
    C[:, 1200:] *= 0.90                                                      # both crash at bar 1200
    C[:, 1206:] *= 1.05                                                      # ... and bounce 6 hours later
    E = np.ones((2, T), bool)
    zero = dict(cfg, cost_side=0.0)
    pnl, ntr = run_rows(C, E, ["BTCUSDT", "XUSDT"], zero)
    day = slice(48, 72)                                                      # 2026-01-03, a Saturday
    r1 = np.r_[0.0, C[0, 1:] / C[0, :-1] - 1]
    hod = np.arange(T) % 24
    check("late_us earns exactly the 21:00-23:00 UTC bars",
          abs(pnl["late_us"][day].sum() - 2 * r1[day][(hod[day] == 21) | (hod[day] == 22)].sum() / 10) < 1e-12)
    check("us_hours earns nothing on a Saturday, something on a Monday",
          pnl["us_hours"][48:72].sum() == 0 and pnl["us_hours"][96:120].sum() != 0)
    check("a coin-only crash starts rebound_6h and rebound_24h but not rebound_mkt",
          pnl["rebound_6h"][1001:1007].any() and not pnl["rebound_mkt"][1001:1025].any())
    check("a market-wide crash starts all three; the bounce 6 hours later is earned",
          pnl["rebound_mkt"][1206] > 0 and pnl["rebound_6h"][1206] > 0 and pnl["rebound_6h"][1207] == 0)
    check("the crash hour itself is never earned (bought at its close)",
          pnl["rebound_24h"][1000] == 0 and pnl["rebound_24h"][1200] == 0)
    latep = run_rows(C, E, ["BTCUSDT", "XUSDT"], zero, late=1)[0]
    check("one hour late: the first hour after the crash is not earned",
          latep["rebound_6h"][1201] == 0 and latep["rebound_6h"][1206] > 0)
    c1, _ = run_rows(C, E, ["BTCUSDT", "XUSDT"], cfg)
    check("costs: each rebound trade pays twice the one-way cost",
          abs((pnl["rebound_6h"].sum() - c1["rebound_6h"].sum()) - ntr["rebound_6h"] * 2 * cfg["cost_side"] / 10) < 1e-9)
    print("2) nothing looks ahead")
    coins = mj.synth(0, cfg)
    A = run(coins)
    cut = 300 * 24
    a1 = run_rows(A["C"], A["E"], A["syms"], cfg)[0]
    a2 = run_rows(A["C"][:, :cut], A["E"][:, :cut], A["syms"], dict(cfg, h_end=cfg["h_first"] + cut))[0]
    check("dropping all later data leaves earlier profit unchanged",
          all(np.allclose(a1[r][:cut - 30], a2[r][:cut - 30]) for r in ROWS))
    print(f"3) fake data with no pattern ({seeds} runs): should pass about 1 time in 20")
    ps = [explore(run(mj.synth(100 + s, cfg)), lo, hi, cfg, seed=s, quiet=True)["p"] for s in range(seeds)]
    n05 = sum(p <= 0.05 for p in ps)
    print(f"     luck-test results at or under 5%: {n05} of {seeds}; under 20%: {sum(p <= 0.2 for p in ps)}")
    check("false-pass rate is not inflated", n05 <= max(1, int(0.2 * seeds)))
    print("4) planted patterns must be found by the right kind of row")
    a = explore(run(planted(7, cfg, "clock")), lo, hi, cfg, quiet=True)
    check(f"planted 21-23 UTC drift -> late_us wins and passes ({a['winner']}, p {a['p']:.3f})",
          a["passed"] and a["winner"] == "late_us")
    b = explore(run(planted(8, cfg, "rebound")), lo, hi, cfg, quiet=True)
    check(f"planted bounce after crashes -> a rebound row wins and passes ({b['winner']}, p {b['p']:.3f})",
          b["passed"] and b["winner"].startswith("rebound"))
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "explore", "final", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=6)
    ap.add_argument("--budget", type=int, default=0)
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    syms, load = cb.cache()
    lo, mid, T = (CFG[k] - CFG["h_first"] for k in ("h_judge", "h_hold", "h_end"))
    os.makedirs(OUT, exist_ok=True)
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/clockshock_explore.json). One look only.")
        P = mj.prepare(syms, load, CFG)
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
        P = mj.prepare(syms, load, CFG)
        s = mj.stats(run_rows(P["C"], P["E"], P["syms"], CFG)[0][ex["winner"]], mid, T)
        passed = bool(s["sharpe"] >= CFG["final_min_sharpe"] and s["total"] > 0)
        print(f"\nHOLDOUT, one look -- {ex['winner']}: profit {100 * s['total']:+.1f}%  Sharpe {s['sharpe']:+.2f}")
        print("FINAL " + ("PASS" if passed else "FAIL"))
        json.dump(dict(passed=passed, row=ex["winner"], **s, forced=a.force), open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
