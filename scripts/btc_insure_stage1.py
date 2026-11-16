#!/usr/bin/env python3
"""
btc_insure_stage1.py -- FIRST SCREEN for "sell Bitcoin option insurance":
do Bitcoin options price in more movement than Bitcoin then delivers?

Each calendar month since the option index began (2021):
  PRICED IN  = Deribit's Bitcoin volatility index (their 30-day "how much will
               it move" number, in % a year) at the start of the month.
  HAPPENED   = how much Bitcoin actually moved that month (hourly prices on
               disk, same % a year scale).
  INSURER'S RESULT = what a seller of one month of movement-insurance at that
               price would have made or lost, in volatility points:
               (priced_in^2 - happened^2) / (2 x priced_in).
This is an index, not real option prices: no trading costs, no hedging slips.
One published check found the real-world edge about half the index edge.

PASS to stage 2 (real option quotes) -- pre-stated, prereg/BTC_INSURE_PREREG.md:
  1 Sharpe of the monthly results (yearly scale) >= 1.0
  2 results sum to a profit in each half of the sample
  3 return per unit of worst drop (yearly average / worst running loss) >= 1.7
  4 correlation with Bitcoin's monthly return and with CHIMERA's monthly
    return both between -0.30 and +0.30
  5 the insurer does not lose on average in CHIMERA's six worst months

    python3.10 scripts/btc_insure_stage1.py --smoke
    python3.10 scripts/btc_insure_stage1.py --fetch
    python3.10 scripts/btc_insure_stage1.py --run | tee logs/btc_insure_stage1.txt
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

DVOL = os.path.join(cb.ROOT, "data", "deribit_dvol_btc.csv")
RESULT = os.path.join(cb.ROOT, "out", "btc_insure_stage1.json")
API = "https://www.deribit.com/api/v2/public/get_volatility_index_data"


def fetch():
    import requests
    rows, end = [], int(time.time() * 1000)
    while True:
        r = requests.get(API, params=dict(currency="BTC", start_timestamp=1577836800000, end_timestamp=end,
                                          resolution="1D"), timeout=30)
        r.raise_for_status()
        res = r.json()["result"]
        rows += res["data"]
        if not res.get("continuation") or not res["data"]:
            break
        end = res["continuation"]
        time.sleep(0.3)
    d = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close"]).drop_duplicates("t").sort_values("t")
    d["date"] = pd.to_datetime(d["t"], unit="ms").dt.strftime("%Y-%m-%d")
    d[["date", "open", "high", "low", "close"]].to_csv(DVOL, index=False)
    print(f"saved {len(d)} days, {d.date.iloc[0]} .. {d.date.iloc[-1]} -> {DVOL}")


def happened(hours, close, start, end):
    """Bitcoin's actual movement between two timestamps, % a year, from hourly closes."""
    m = (hours >= start) & (hours <= end)
    r = np.diff(np.log(close[m]))
    return 100 * np.sqrt((r ** 2).sum() * 8760 / len(r)) if len(r) > 100 else np.nan


def table(dvol, hours, close):
    """One row per calendar month: priced in, happened, insurer's result, Bitcoin's return."""
    iv = pd.Series(dvol["close"].to_numpy(), pd.to_datetime(dvol["date"]))
    h_of = lambda ts: int(ts.timestamp()) // 3600
    px = pd.Series(close, hours)
    rows = []
    for start in pd.date_range(iv.index[0] + pd.Timedelta(days=1), iv.index[-1], freq="MS"):
        end = start + pd.offsets.MonthBegin(1)
        prev = start - pd.Timedelta(days=1)                   # the index's close at 00:00 on the 1st
        if prev not in iv.index or h_of(end) - 1 > hours[-1] or h_of(start) < hours[0]:
            continue
        rv = happened(hours, close, h_of(start) - 1, h_of(end) - 1)
        p = float(iv[prev])
        a, b = px.get(h_of(start) - 1, np.nan), px.get(h_of(end) - 1, np.nan)
        rows.append(dict(month=f"{start:%Y-%m}", priced_in=p, happened=rv, result=(p * p - rv * rv) / (2 * p),
                         btc=b / a - 1))
    return pd.DataFrame(rows).dropna()


def judge(t, chim, say=print):
    r = t.result.to_numpy()
    sharpe = r.mean() / r.std(ddof=1) * np.sqrt(12)
    run = np.cumsum(r)
    drop = float((run - np.maximum.accumulate(np.r_[0.0, run])[1:]).min())
    per_drop = r.mean() * 12 / abs(drop) if drop < 0 else float("inf")
    half = len(r) // 2
    c = pd.Series(chim).reindex(t.month).to_numpy()
    ok = np.isfinite(c)
    corr_btc = float(np.corrcoef(r, t.btc)[0, 1])
    corr_ch = float(np.corrcoef(r[ok], c[ok])[0, 1]) if ok.sum() > 12 else np.nan
    worst_ch = t[ok].assign(chim=c[ok]).nsmallest(6, "chim")
    say(f"\nmonths: {len(t)}  ({t.month.iloc[0]} .. {t.month.iloc[-1]})")
    say(f"priced in, average {t.priced_in.mean():.1f}%   happened, average {t.happened.mean():.1f}%   "
        f"gap {t.priced_in.mean() - t.happened.mean():+.1f} points")
    say(f"insurer won {100 * (r > 0).mean():.0f}% of months; average month {r.mean():+.2f} points; "
        f"average winning month {r[r > 0].mean():+.2f}, average losing month {r[r <= 0].mean():+.2f}; "
        f"best {r.max():+.1f}, worst {r.min():+.1f}")
    say("\nyear   priced in  happened   insurer's total   months won")
    for y, k in t.groupby(t.month.str[:4]):
        say(f"{y}   {k.priced_in.mean():8.1f}  {k.happened.mean():8.1f}   {k.result.sum():+12.1f}   {int((k.result > 0).sum())} of {len(k)}")
    say("\nthe insurer's six worst months:")
    for x in t.nsmallest(6, "result").itertuples():
        say(f"  {x.month}: priced in {x.priced_in:.0f}%, happened {x.happened:.0f}%, result {x.result:+.1f} points, Bitcoin {100 * x.btc:+.0f}%")
    say("in Bitcoin's six worst months the insurer averaged "
        f"{t.nsmallest(6, 'btc').result.mean():+.1f} points; in its six best, {t.nlargest(6, 'btc').result.mean():+.1f}")
    say(f"in CHIMERA's six worst months ({', '.join(worst_ch.month)}) the insurer averaged {worst_ch.result.mean():+.1f} points")
    legs = {"Sharpe >= 1.0": (sharpe >= 1.0, f"{sharpe:+.2f}"),
            "profit in both halves": (r[:half].sum() > 0 and r[half:].sum() > 0, f"{r[:half].sum():+.0f} / {r[half:].sum():+.0f} points"),
            "return per unit of worst drop >= 1.7": (per_drop >= 1.7, f"{per_drop:.2f} (worst running loss {drop:.0f} points)"),
            "moves with neither Bitcoin nor CHIMERA (within 0.30)": (abs(corr_btc) <= 0.30 and abs(corr_ch) <= 0.30, f"Bitcoin {corr_btc:+.2f}, CHIMERA {corr_ch:+.2f}"),
            "no average loss in CHIMERA's six worst months": (worst_ch.result.mean() >= 0, f"{worst_ch.result.mean():+.1f} points")}
    say("")
    for k, (v, note) in legs.items():
        say(f"  [{'yes' if v else 'NO '}] {k}: {note}")
    passed = bool(all(v for v, _ in legs.values()))
    say(f"\nat the size where the worst running loss is 10% of the account, this index-level result is "
        f"{10 * per_drop:.1f}% a year BEFORE costs and hedging slips (a published check suggests about half survives)")
    say("\nSTAGE 1 " + ("PASS -> worth a real-quotes test." if passed else "FAIL."))
    return dict(passed=passed, sharpe=float(sharpe), per_drop=float(per_drop), worst_run=drop, corr_btc=corr_btc,
                corr_chimera=corr_ch, legs={k: bool(v) for k, (v, _) in legs.items()},
                months=t.round(4).to_dict("records"))


def smoke():
    rng = np.random.default_rng(1)
    hours = np.arange(473352, 473352 + 24 * 400)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.50 / np.sqrt(8760), len(hours))))
    rv = happened(hours, close, hours[0], hours[-1])
    ok = abs(rv - 50) < 2
    print(f"  [{'ok' if ok else 'FAILED'}] a fake price built to move 50% a year measures as {rv:.1f}%")
    days = pd.date_range(pd.Timestamp(int(hours[0]) * 3600, unit="s").normalize(), periods=400, freq="D")
    dv = pd.DataFrame(dict(date=days.strftime("%Y-%m-%d"), close=60.0))
    t = table(dv, hours, close)
    exp = (3600 - 2500) / 120
    ok2 = len(t) >= 10 and abs(t.result.mean() - exp) < 1.5 and (t.result > 0).all()
    print(f"  [{'ok' if ok2 else 'FAILED'}] insurance priced at 60% on a 50% mover pays the seller about {exp:.1f} points a month (got {t.result.mean():.1f})")
    dv2 = dv.assign(close=40.0)
    ok3 = (table(dv2, hours, close).result < 0).all()
    print(f"  [{'ok' if ok3 else 'FAILED'}] priced at 40% on the same mover, the seller loses every month")
    a = table(dv, hours, close); b = table(dv.iloc[:200], hours, close)
    ok4 = a.iloc[:len(b)].equals(b)
    print(f"  [{'ok' if ok4 else 'FAILED'}] dropping later index data leaves earlier months unchanged")
    print("\nSMOKE " + ("OK" if ok and ok2 and ok3 and ok4 else "FAILED"))
    sys.exit(0 if ok and ok2 and ok3 and ok4 else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "run", "force"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.fetch:
        return fetch()
    if a.run:
        if os.path.exists(RESULT) and not a.force:
            sys.exit("already run once (out/btc_insure_stage1.json).")
        import flows_screen as fs
        b = np.load(os.path.join(cb.DIR, "BTCUSDT.npz"))
        t = table(pd.read_csv(DVOL), b["h"], b["c"])
        res = judge(t, fs.CHIM)
        os.makedirs(os.path.dirname(RESULT), exist_ok=True)
        json.dump(res, open(RESULT, "w"), indent=1)


if __name__ == "__main__":
    main()
