#!/usr/bin/env python3
"""
pumpfun_recorder.py -- record the TRENDING pump.fun coins every 5 minutes,
so combo_screen.py can test "what did a coin look like BEFORE it jumped"
without cheating.

WHY A RECORDER: today's trending list is made of coins that already jumped.
A fair test needs the list as it stood at each past moment, and nobody
gives that history away for free. So we save it ourselves, going forward.

SOURCE (free, no key): GeckoTerminal public API, Solana trending pools.
A "pump.fun coin" = a token whose address ends in "pump" (every pump.fun
mint does), on any Solana exchange it trades on after launch.

EVERY 5 MINUTES it saves, per coin:
  price, pool size in dollars, market value, pool age,
  price change over 5m/15m/30m/1h/6h/24h,
  number of buys/sells and of DIFFERENT buyers/sellers over 5m/15m/30m/1h,
  dollars traded over 5m/15m/30m/1h/6h/24h.
A coin that drops off the trending list is still followed for 3 more
hours, so a trade entered while it was trending can be closed out. If the
data source stops returning a followed coin, that is written down as
"missing" (the screen books it as a total loss, not as "no data").

FILES (data/ is not in git):
  data/pumpfun_snapshots/snapshots_YYYY-MM-DD.csv(.gz)  one row per coin per cycle
  data/pumpfun_snapshots/heartbeat.csv                  one row per cycle (did it run?)
  data/pumpfun_snapshots/state.json                     coins being followed

RUN (repo root). It must run around the clock for ~6.5 weeks:
    python3.10 scripts/pumpfun_recorder.py --once      # one cycle, to test
    nohup python3.10 scripts/pumpfun_recorder.py > logs/pumpfun_recorder.log 2>&1 &
    python3.10 scripts/pumpfun_recorder.py --status
Safe to stop and restart; a gap just becomes missing cycles.
"""
import argparse
import csv
import glob
import gzip
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "pumpfun_snapshots")
STATE = os.path.join(DIR, "state.json")
HEART = os.path.join(DIR, "heartbeat.csv")
API = "https://api.geckoterminal.com/api/v2/networks/solana"

CYCLE_S = 300          # one snapshot every 5 minutes
PAGES = 5              # 5 pages x 20 = the top 100 trending Solana pools
GAP_S = 6.5            # pause between calls (free limit is ~10 calls a minute)
TAIL_S = 3 * 3600      # keep following a coin this long after it stops trending
MIN_TAIL_S = 75 * 60   # never drop a coin sooner than this (a trade lasts 65 min)
MAX_TAIL = 540         # most off-list coins followed at once (18 calls of 30)

WIN_TX = ["m5", "m15", "m30", "h1"]
WIN_PX = ["m5", "m15", "m30", "h1", "h6", "h24"]
FIELDS = (["cycle", "ts", "pool", "token", "name", "dex", "status", "trending",
           "rank", "price_usd", "sol_usd", "reserve_usd", "fdv_usd", "created"]
          + ["chg_" + w for w in WIN_PX]
          + [f"{k}_{w}" for w in WIN_TX for k in ("buys", "sells", "buyers", "sellers")]
          + ["vol_" + w for w in WIN_PX])
HB_FIELDS = ["cycle", "ok", "n_trending", "n_pump", "n_tail", "n_missing",
             "calls", "errors", "seconds"]
SESSION = requests.Session()
SOL = "solana_So11111111111111111111111111111111111111112"


def log(msg):
    print(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


class Net:
    calls = 0
    errors = 0
    last = 0.0


def get(path):
    """One polite API call. Returns the 'data' list, or None if it failed."""
    for attempt in range(4):
        wait = GAP_S - (time.time() - Net.last)
        if wait > 0:
            time.sleep(wait)
        Net.last = time.time()
        Net.calls += 1
        try:
            r = SESSION.get(API + path, headers={"accept": "application/json"},
                            timeout=25)
            if r.status_code == 200:
                return r.json().get("data", [])
            if r.status_code == 429:                      # too fast: back off
                time.sleep(20 * (attempt + 1))
                continue
            log(f"  http {r.status_code} on {path[:60]}")
        except Exception as e:                            # network hiccup
            log(f"  error {type(e).__name__} on {path[:60]}")
        time.sleep(5)
    Net.errors += 1
    return None


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return ""


def epoch(iso):
    try:
        return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())
    except Exception:
        return ""


def row_from(p, cycle, trending, rank):
    a, rel = p["attributes"], p["relationships"]
    token = rel["base_token"]["data"]["id"].replace("solana_", "")
    quote_is_sol = rel["quote_token"]["data"]["id"] == SOL
    row = {"cycle": cycle, "ts": int(time.time()), "pool": a["address"],
           "token": token, "name": (a.get("name") or "").replace(",", " "),
           "dex": rel["dex"]["data"]["id"], "status": "ok",
           "trending": int(trending), "rank": rank,
           "price_usd": num(a.get("base_token_price_usd")),
           "sol_usd": num(a.get("quote_token_price_usd")) if quote_is_sol else "",
           "reserve_usd": num(a.get("reserve_in_usd")),
           "fdv_usd": num(a.get("fdv_usd")),
           "created": epoch(a.get("pool_created_at") or "")}
    chg, tx, vol = (a.get("price_change_percentage") or {},
                    a.get("transactions") or {}, a.get("volume_usd") or {})
    for w in WIN_PX:
        row["chg_" + w] = num(chg.get(w))
        row["vol_" + w] = num(vol.get(w))
    for w in WIN_TX:
        for k in ("buys", "sells", "buyers", "sellers"):
            row[f"{k}_{w}"] = num((tx.get(w) or {}).get(k))
    return row


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {}


def save_state(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, STATE)


def append(path, fields, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerows(rows)


def zip_old_days(today):
    for p in glob.glob(os.path.join(DIR, "snapshots_*.csv")):
        if today not in p:
            with open(p, "rb") as a, gzip.open(p + ".gz", "wb") as b:
                shutil.copyfileobj(a, b)
            os.remove(p)


def run_cycle(cycle):
    """Take one snapshot. cycle = start of the 5-minute slot (unix seconds)."""
    t0, Net.calls, Net.errors = time.time(), 0, 0
    state, rows, seen, ok = load_state(), [], set(), True

    # 1) the trending list, as it stands right now
    rank = 0
    for page in range(1, PAGES + 1):
        data = get(f"/trending_pools?page={page}")
        if data is None:
            ok = False                     # a hole in the list = cycle not usable
            break
        for p in data:
            rank += 1
            r = row_from(p, cycle, True, rank)
            if r["pool"] in seen:
                continue
            seen.add(r["pool"])
            rows.append(r)
            if r["token"].endswith("pump"):
                state[r["pool"]] = {"last": cycle, "token": r["token"]}
    n_trending = len(rows)
    n_pump = sum(1 for r in rows if r["token"].endswith("pump"))

    # 2) coins that dropped off the list: keep following them for a while
    tail = sorted((p for p, s in state.items()
                   if p not in seen and cycle - s["last"] <= TAIL_S),
                  key=lambda p: -state[p]["last"])
    keep = [p for i, p in enumerate(tail)
            if i < MAX_TAIL or cycle - state[p]["last"] <= MIN_TAIL_S]
    n_missing = 0
    for i in range(0, len(keep), 30):
        chunk = keep[i:i + 30]
        data = get("/pools/multi/" + ",".join(chunk))
        if data is None:
            ok = False
            continue
        got = set()
        for p in data:
            r = row_from(p, cycle, False, "")
            got.add(r["pool"])
            rows.append(r)
        for pool in chunk:                 # asked for it, source did not return it
            if pool not in got:
                n_missing += 1
                rows.append({"cycle": cycle, "ts": int(time.time()), "pool": pool,
                             "token": state[pool]["token"], "status": "missing",
                             "trending": 0})
    for p in [p for p in state if p not in seen and p not in keep]:
        del state[p]

    day = datetime.fromtimestamp(cycle, timezone.utc).strftime("%Y-%m-%d")
    append(os.path.join(DIR, f"snapshots_{day}.csv"), FIELDS, rows)
    append(HEART, HB_FIELDS, [{
        "cycle": cycle, "ok": int(ok), "n_trending": n_trending, "n_pump": n_pump,
        "n_tail": len(keep), "n_missing": n_missing, "calls": Net.calls,
        "errors": Net.errors, "seconds": round(time.time() - t0)}])
    save_state(state)
    zip_old_days(day)
    log(f"cycle {datetime.fromtimestamp(cycle, timezone.utc):%H:%M}  ok={int(ok)}  "
        f"trending={n_trending} (pump.fun {n_pump})  followed={len(keep)}  "
        f"missing={n_missing}  calls={Net.calls}  {time.time() - t0:.0f}s")
    return ok


def status():
    if not os.path.exists(HEART):
        print("nothing recorded yet")
        return
    with open(HEART) as f:
        hb = list(csv.DictReader(f))
    good = [h for h in hb if h["ok"] == "1"]
    first, last = int(hb[0]["cycle"]), int(hb[-1]["cycle"])
    slots = (last - first) // CYCLE_S + 1
    f2 = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"first cycle {f2(first)}   last cycle {f2(last)}")
    print(f"good cycles {len(good)} of {slots} possible "
          f"({100 * len(good) / slots:.0f}% coverage)")
    files = glob.glob(os.path.join(DIR, "snapshots_*"))
    print(f"{len(files)} day files, {sum(os.path.getsize(p) for p in files) / 1e6:.1f} MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="one cycle, then exit")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    os.makedirs(DIR, exist_ok=True)
    if a.status:
        return status()
    if a.once:
        ok = run_cycle(int(time.time()) // CYCLE_S * CYCLE_S)
        sys.exit(0 if ok else 1)
    log("recorder started; Ctrl+C to stop")
    while True:
        nxt = (int(time.time()) // CYCLE_S + 1) * CYCLE_S
        time.sleep(max(0, nxt - time.time()))
        try:
            run_cycle(nxt)
        except Exception as e:             # never die on one bad cycle
            log(f"cycle failed: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
