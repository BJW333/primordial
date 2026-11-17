"""
attention_short_trade.py -- confirm "attention fades" as an actual SHORT
trade, on FRESH stocks never used in any test.

FINDING BEING CONFIRMED (attention2_test.py, commit e6786d8): small caps
with a good-news Wikipedia spike trailed other small caps by ~6% over the
next 3 months (last 5y, t -6.1). The 3-month horizon was noticed AFTER
looking -> this test fixes it in advance and uses new stocks.

UNIVERSE (judged): MID = liquid US stocks (>= $5, >= $5M/day, point-in-
  time) NOT in the S&P 500 and AT/ABOVE the median dollar volume of that
  list each month. (attention2_test used the BELOW-median half: SMALL.)
  SMALL is re-run here as context only (already seen).

EVENT (pre-stated): a day where the stock's Wikipedia views are >= 3x their
  prior-90-day median AND the stock rose > 2% that day ("good-news
  attention spike"); first per stock in 30 days; stock in the universe.

TRADE: short the stock at the close of the next trading day (that day's
  views are complete by then); hedge by buying the universe's equal-weight
  average (an IWM stand-in) for the same amount. Hold 63 trading days.
  STOP: if the stock closes 50% or more above the entry, cover at that
  close (squeeze protection). Costs: 0.25% round trip (stock + hedge).
  Borrow fee charged for the days held, at 1%, 5% and 20% per year.

PASS (pre-stated): with a 5%/yr borrow fee and the stop, the average
  hedged short trade is > 0 with t > 2.5 over the last five years
  (2021-06 -> 2026-05, by entry date) AND > 0 over 2017 -> 2021-05.
  t from monthly averages of trades, 3-lag Newey-West.

Run (repo root; prices and page views already saved):
    python3.10 scripts/attention_short_trade.py --smoke
    python3.10 scripts/attention_short_trade.py | tee logs/attention_short_trade.txt
"""
import argparse
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attention_short_test as AS  # noqa: E402
import blowup_scan as B            # noqa: E402
import blowup_us as U              # noqa: E402
import factor_portfolio as FP      # noqa: E402

RECENT, FIRST = AS.RECENT, pd.Timestamp("2017-01-01")
HOLD, STOP, COST = 63, 0.50, 0.0025
FEES = (0.01, 0.05, 0.20)


# --------------------------------------------------------------- universe
def split_universe(sp_members):
    """MID (>= median $vol) and SMALL (< median) among liquid non-S&P."""
    px, vol, spy, feed = U.load()
    px = px[[c for c in px.columns if "~" not in c]]
    vol = vol[px.columns]
    U.MIN_PX = 5.0
    sets, _ = U.liquid_members(px, vol, 5e6 if feed == "sip" else 1.5e5)
    dv = (px * vol).rolling(63, min_periods=40).mean()
    days = sorted(sets)
    mid, small = {}, {}
    for d in days:
        sp = sp_members(d)
        live = [s for s in sets[d] if s not in sp]
        if not live:
            mid[d], small[d] = set(), set()
            continue
        med = dv.loc[d, live].median()
        mid[d] = {s for s in live if dv.at[d, s] >= med}
        small[d] = {s for s in live if dv.at[d, s] < med}

    def make(book):
        def members(t):
            past = [d for d in days if d <= t]
            return book[past[-1]] if past else set()
        return members
    out = {}
    for name, book in (("MID", mid), ("SMALL", small)):
        keep = sorted(set().union(*book.values()))
        p = px[keep]
        r = p.pct_change(fill_method=None).clip(-0.5, 1.0)
        mask = pd.DataFrame(False, p.index, p.columns)
        for d in days:
            rows = (p.index > d - pd.offsets.MonthEnd(1)) & (p.index <= d)
            mask.loc[rows, [c for c in book[d] if c in p.columns]] = True
        bench = (1 + r.where(mask).mean(axis=1).fillna(0)).cumprod()
        out[name] = (p, make(book), bench)
        print(f"  {name}: {len(keep)} stocks ever, ~"
              f"{np.mean([len(v) for v in book.values()]):.0f} per month")
    return out


# ----------------------------------------------------------------- events
def good_spikes(views, px, members):
    v = views.reindex(columns=[c for c in views.columns if c in px.columns])
    v = v.asfreq("D")
    ratio = v / v.shift(1).rolling(90, min_periods=60).median() \
        .replace(0, np.nan)
    rr = ratio.reindex(px.index)
    r = px.pct_change(fill_method=None)
    ev = []
    for c in rr.columns:
        x, y = rr[c], r[c]
        hit = x.notna() & y.notna() & (x >= 3) & (y > 0.02)
        last = None
        for d in x[hit].index:
            if d < FIRST or (last is not None and (d - last).days < 30):
                continue
            if c not in members(d):
                continue
            last = d
            ev.append((c, d))
    return pd.DataFrame(ev, columns=["sym", "d"])


def trades(ev, px, bench):
    idx = px.index
    pxf = px.ffill()
    b = bench.reindex(idx).ffill()
    rows = []
    for s, d in zip(ev["sym"], ev["d"]):
        i = idx.searchsorted(d) + 1            # next trading day's close
        if i + 5 >= len(idx) or not np.isfinite(px[s].iloc[i]):
            continue
        p0, b0 = px[s].iloc[i], b.iloc[i]
        path = pxf[s].iloc[i + 1:i + 1 + HOLD].values / p0
        if not len(path):
            continue
        hit = np.flatnonzero(path >= 1 + STOP)
        k = hit[0] if len(hit) else len(path) - 1
        stock = path[k] - 1
        hedge = b.iloc[i + 1 + k] / b0 - 1
        days = k + 1
        rows.append({"e": idx[i], "sym": s, "stock": stock, "hedge": hedge,
                     "days": days, "stopped": bool(len(hit)),
                     "full": days == HOLD})
    t = pd.DataFrame(rows)
    for f in FEES:
        t[f"pnl_{int(f*100)}"] = -t["stock"] + t["hedge"] - COST - \
            f * t["days"] / 252
    return t


def summarize(t, label):
    print(f"\n  ===== {label}: {len(t)} short trades, {t['sym'].nunique()} "
          f"stocks =====")
    out = {}
    for lab, part in (("2017-2021", t[t["e"] < RECENT]),
                      ("last 5 years", t[t["e"] >= RECENT])):
        if len(part) < 20:
            print(f"    {lab}: too few trades ({len(part)})")
            out[lab] = (np.nan, np.nan)
            continue
        line = []
        for f in FEES:
            x = part[f"pnl_{int(f*100)}"]
            m = x.groupby(part["e"].dt.to_period("M")).mean()
            tt = B.nw_t(m, 3)
            line.append(f"fee {int(f*100)}%: {x.mean()*100:+.2f}% "
                        f"(med {x.median()*100:+.2f}%, t {tt:+.2f})")
            if f == 0.05:
                out[lab] = (x.mean(), tt)
        print(f"    {lab:<13} n {len(part):>4} | stock {part['stock'].mean()*100:+.1f}%"
              f" hedge {part['hedge'].mean()*100:+.1f}% | stopped "
              f"{part['stopped'].mean():.0%} | win rate "
              f"{(part['pnl_5'] > 0).mean():.0%}")
        print("      " + " | ".join(line))
    w = t.nsmallest(5, "pnl_5")
    print("    worst trades (5% fee): " + ", ".join(
        f"{s} {e:%Y-%m-%d} {p*100:+.0f}%" for s, e, p in
        zip(w["sym"], w["e"], w["pnl_5"])))
    by = t.groupby(t["e"].dt.year)["pnl_5"].agg(["mean", "size"])
    print("    by year (5% fee): " + "  ".join(
        f"{y}:{m*100:+.1f}% (n {n})" for y, (m, n) in by.iterrows()))
    return out


# ------------------------------------------------------------------ smoke
def smoke():
    import turbo_portfolio as T
    px, vol, spy, members = T.smoke()
    rng = np.random.default_rng(33)
    px = px.copy()
    days = pd.date_range(px.index[0], px.index[-1], freq="D")
    views = pd.DataFrame(rng.lognormal(7, 0.2, (len(days), px.shape[1])),
                         days, px.columns)
    for j, c in enumerate(px.columns[::3]):   # spike + up day, then fade -8%
        for i in range(500 + j * 13, len(days) - 150, 200):
            d = days[i]
            views.iloc[i, views.columns.get_loc(c)] *= 6
            k = px.index.searchsorted(d)
            if k + 70 >= len(px):
                continue
            jump = np.ones(len(px))
            jump[k:] = 1.04
            fade = np.ones(len(px))
            fade[k + 2:k + 65] = np.linspace(1, 0.92, 63)
            fade[k + 65:] = 0.92
            px[c] = px[c] * jump * fade
    bench = px.pct_change().mean(axis=1).fillna(0).add(1).cumprod()
    return px, members, bench, views


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        px, mem, bench, views = smoke()
        res = summarize(trades(good_spikes(views, px, mem), px, bench),
                        "SMOKE (planted -8% fade after spikes)")
        verdicts = {"SMOKE": res}
    else:
        views = AS.norm_index(pd.read_parquet(AS.ATT))
        sp_members, _ = FP.membership()
        uni = split_universe(sp_members)
        verdicts = {}
        for name in ("MID", "SMALL"):
            px, mem, bench = uni[name]
            ev = good_spikes(views, px, mem)
            lab = (f"{name} (JUDGED: fresh stocks)" if name == "MID" else
                   f"{name} (context: already seen)")
            verdicts[name] = summarize(trades(ev, px, bench), lab)
    print("\n  ===== VERDICT (pre-stated: 5% borrow fee, 50% stop, last 5y "
          "mean > 0 with t > 2.5, and 2017-21 mean > 0) =====")
    for name, r in verdicts.items():
        (m0, _), (m1, t1) = r.get("2017-2021", (np.nan,) * 2), \
            r.get("last 5 years", (np.nan,) * 2)
        ok = bool(np.isfinite(t1) and m1 > 0 and t1 > 2.5 and m0 > 0)
        tag = "" if name in ("MID", "SMOKE") else "  (context only)"
        print(f"  {name:<6} last 5y {m1*100:+.2f}% t {t1:+.2f}, 2017-21 "
              f"{m0*100:+.2f}% -> {'PASS' if ok else 'FAIL'}{tag}")


if __name__ == "__main__":
    main()
