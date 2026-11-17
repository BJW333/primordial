"""
commodity_spikes.py -- after a commodity spikes on news (pipeline outage,
cold snap, drought, war headline), does it snap back or keep going?
Tested on commodity ETFs, which are what you can actually trade (and their
inverse/leveraged twins -- KOLD, SCO -- let you bet on a fall WITHOUT
shorting).

UNIVERSE: ~20 commodity ETFs/ETNs, Yahoo daily prices from 2008 (prices
include the funds' futures-roll costs = the real tradeable return). Some
long-dead commodity ETNs are missing from Yahoo; noted, not fixable here.

SPIKE (known at that day's close):
  |day return| >= 2.5x the fund's std-dev of daily returns over the prior
  60 days AND volume >= 2x its prior 20-day median. One per fund per 5
  trading days. Up-spikes and down-spikes are separate.

TRADE: enter at the spike day's close (market-on-close), exit at the close
5 trading days later (also printed: 1, 3, 10, 20 days). 0.20% round trip.
t-stats cluster events by date (oil, gasoline, energy baskets spike on the
same day -- they are one bet, not four).

PRE-STATED
  1. For UP spikes and for DOWN spikes separately, the direction (fade or
     ride) is chosen on 2010-01 -> 2021-05 by the sign of the 5-day mean.
  2. That choice PASSES if, on the last five years (2021-06 -> 2026-05),
     mean >= +0.5% per trade net, median > 0, and t > 2.5 (two kinds of
     spike tested -> Bonferroni).

Run (repo root):
    python3.10 scripts/commodity_spikes.py --smoke
    python3.10 scripts/commodity_spikes.py | tee logs/commodity_spikes.txt
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FUNDS = {
    "USO": "crude oil", "BNO": "Brent oil", "UGA": "gasoline",
    "UNG": "natural gas", "DBE": "energy basket", "DBO": "oil (DB)",
    "GLD": "gold", "SLV": "silver", "PPLT": "platinum", "PALL": "palladium",
    "CPER": "copper", "DBB": "base metals", "DBA": "agriculture",
    "CORN": "corn", "WEAT": "wheat", "SOYB": "soybeans", "CANE": "sugar",
    "DBC": "broad commodities", "GSG": "broad (GSCI)", "URA": "uranium",
}
START, CONTEXT0 = "2008-01-01", pd.Timestamp("2010-01-01")
RECENT, END = pd.Timestamp("2021-06-01"), pd.Timestamp("2026-06-01")
Z, VOL_X, GAP, COST = 2.5, 2.0, 5, 0.0020
HOLDS = [1, 3, 5, 10, 20]
PRIMARY = 5


def events(df, sym):
    c, v = df["close"], df["volume"]
    r = c.pct_change()
    sd = r.shift(1).rolling(60, min_periods=40).std()
    vm = v.shift(1).rolling(20, min_periods=15).median()
    z = r / sd
    hit = (z.abs() >= Z) & (v >= VOL_X * vm) & (vm > 0)
    out, last = [], -10 ** 9
    idx = c.index
    for i in np.flatnonzero(hit.values):
        if i - last < GAP:
            continue
        last = i
        rec = {"sym": sym, "date": idx[i], "dir": "up" if r.iloc[i] > 0
               else "down", "z": z.iloc[i], "day_ret": r.iloc[i]}
        for h in HOLDS:
            rec[f"r{h}"] = c.iloc[i + h] / c.iloc[i] - 1 \
                if i + h < len(c) else np.nan
        out.append(rec)
    return out


def date_t(x, dates):
    s = pd.Series(np.asarray(x, float), index=pd.to_datetime(dates)) \
        .dropna()
    g = s.groupby(s.index).mean()
    return g.mean() / (g.std(ddof=1) / np.sqrt(len(g))) if len(g) > 5 \
        else np.nan


def table(ev, label):
    print(f"\n  ===== {label}: {len(ev)} spikes, {ev['sym'].nunique()} "
          f"funds =====")
    out = {}
    for d in ("up", "down"):
        g = ev[ev["dir"] == d]
        print(f"  {d.upper()} spikes ({len(g)}): price change after the "
              f"spike close (gross)")
        print(f"    {'hold':<6} {'mean':>7} {'median':>7} {'% higher':>9} "
              f"{'t':>6}")
        for h in HOLDS:
            x = g[f"r{h}"].dropna()
            if len(x) < 10:
                continue
            print(f"    {h:>2}d    {x.mean()*100:>+6.2f}% "
                  f"{x.median()*100:>+6.2f}% {(x > 0).mean()*100:>8.0f}% "
                  f"{date_t(x, g.loc[x.index, 'date']):>+6.2f}")
        out[d] = g
    return out


def judge(ctx, rec):
    print("\n  ===== VERDICT (direction chosen on 2010-2021, judged on "
          "last 5 years, 5-day hold, 0.2% cost) =====")
    for d in ("up", "down"):
        c = ctx[d][f"r{PRIMARY}"].dropna()
        sign = 1 if c.mean() > 0 else -1          # +1 = ride, -1 = fade
        if d == "up":
            play = "ride (buy)" if sign > 0 else "fade (inverse ETF)"
        else:
            play = "fade (buy the drop)" if sign > 0 else \
                "ride (inverse ETF)"
        g = rec[d]
        x = sign * g[f"r{PRIMARY}"].dropna() - COST
        t = date_t(x, g.loc[x.index, "date"])
        ok = len(x) > 20 and x.mean() >= 0.005 and x.median() > 0 and t > 2.5
        by = (sign * g[f"r{PRIMARY}"] - COST).groupby(
            g["date"].dt.year).mean()
        print(f"  {d.upper()} spikes -> {play} (2010-21 mean "
              f"{sign * c.mean()*100:+.2f}% gross for this play)")
        print(f"    last 5y: mean {x.mean()*100:+.2f}% median "
              f"{x.median()*100:+.2f}% t {t:+.2f} n {len(x)} -> "
              f"{'PASS' if ok else 'FAIL'}")
        print("    by year: " + "  ".join(f"{y}:{v*100:+.2f}%"
                                         for y, v in by.items()))
    by_fund = rec["up"].groupby("sym").size().add(
        rec["down"].groupby("sym").size(), fill_value=0).sort_values(
            ascending=False)
    print("  spikes per fund (last 5y): " + "  ".join(
        f"{s}:{int(n)}" for s, n in by_fund.head(12).items()))


def smoke():
    rng = np.random.default_rng(2)
    idx = pd.bdate_range("2008-01-01", "2026-06-30")
    evs = []
    for k in range(20):
        r = rng.normal(0, 0.015, len(idx))
        v = rng.lognormal(12, 0.2, len(idx))
        for i in rng.choice(np.arange(100, len(idx) - 30), 60,
                            replace=False):
            s = rng.choice([-1, 1]) * 0.07
            r[i] += s
            v[i] *= 4
            r[i + 1:i + 6] -= s * 0.5 / 5        # gives back half in 5 days
        df = pd.DataFrame({"close": 100 * np.exp(np.cumsum(r)),
                           "volume": v}, idx)
        evs += events(df, f"F{k}")
    return pd.DataFrame(evs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        ev = smoke()
        print("  smoke: planted spikes that give back half within 5 days "
              "(FADE should pass both ways)")
    else:
        from primordial.data import fetch  # noqa: E402
        data = fetch("yfinance", list(FUNDS), "1d", START, "2026-10-01",
                     min_bars=500)
        miss = [s for s in FUNDS if s not in data]
        print(f"  {len(data)} funds loaded" + (f"; missing: {miss}" if miss
                                               else ""))
        ev = pd.DataFrame([e for s, d in data.items()
                           for e in events(d, s)])
    ev = ev[(ev["date"] >= CONTEXT0) & (ev["date"] < END)]
    ctx = table(ev[ev["date"] < RECENT], "CONTEXT 2010 -> 2021-05")
    rec = table(ev[ev["date"] >= RECENT],
                "DECIDING: LAST FIVE YEARS 2021-06 -> 2026-05")
    judge(ctx, rec)


if __name__ == "__main__":
    main()
