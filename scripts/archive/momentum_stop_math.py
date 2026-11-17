"""
momentum_stop_math.py -- before refining any buy-back signal: how much room
does a stop-and-buy-back on momentum actually have?

For every time the STEADY momentum book (data/momentum_cap_daily.csv) falls
20% (and 25%) from its running high, it prints:
  after stop   how much further it fell to its lowest close
  days to low  trading days from the stop to that low
  break-even   how far off the low you can buy back and still come out
               ahead of never selling (sold at the stop price, so buying
               back below it is a win): stop price / low - 1
  bounce at N  how far off the low the book was N days after the low
A buy-back signal can only help if it fires BEFORE the bounce passes the
break-even. Descriptive only -- no pass/fail, nothing is tuned here.

Run (repo root):  python3.10 scripts/momentum_stop_math.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "momentum_cap_daily.csv")


def episodes(S, stop):
    out, i, n = [], 0, len(S)
    peak = S.iloc[0]
    while i < n:
        peak = max(peak, S.iloc[i])
        if S.iloc[i] / peak - 1 <= -stop:
            s_i, s_px = i, S.iloc[i]
            j = i
            while j < n and S.iloc[j] < peak:        # until back at the old high
                j += 1
            seg = S.iloc[s_i:j]
            lo_i = s_i + int(np.argmin(seg.values))
            lo = S.iloc[lo_i]
            row = {"stop": S.index[s_i].date(), "low": S.index[lo_i].date(),
                   "after_stop": lo / s_px - 1, "days_to_low": lo_i - s_i,
                   "break_even": s_px / lo - 1,
                   "recovered": S.index[j].date() if j < n else "not yet"}
            for k in (10, 20, 40):
                row[f"b{k}"] = S.iloc[min(lo_i + k, n - 1)] / lo - 1
            out.append(row)
            i, peak = j, S.iloc[j] if j < n else peak
        i += 1
    return pd.DataFrame(out)


def main():
    if "--smoke" in sys.argv:
        d = pd.bdate_range("2017-03-01", periods=2300)
        r = np.random.default_rng(3).normal(0.0009, 0.022, len(d))
        m = pd.Series(r, d)
    else:
        m = pd.read_csv(SRC, index_col=0, parse_dates=True)["STEADY"]
    S = (1 + m).cumprod()
    for stop in (0.20, 0.25):
        df = episodes(S, stop)
        print(f"\n  ===== stop at -{stop:.0%} from the high: {len(df)} episodes =====")
        print(f"  {'stop':<11} {'low':<11} {'after stop':>10} {'days':>5} "
              f"{'break-even':>10} {'+10d':>6} {'+20d':>6} {'+40d':>6}  recovered")
        for _, x in df.iterrows():
            print(f"  {str(x['stop']):<11} {str(x['low']):<11} "
                  f"{x['after_stop']*100:>+9.0f}% {x['days_to_low']:>5} "
                  f"{x['break_even']*100:>+9.0f}% {x['b10']*100:>+5.0f}% "
                  f"{x['b20']*100:>+5.0f}% {x['b40']*100:>+5.0f}%  {x['recovered']}")
        if len(df):
            print(f"  median: further fall {df['after_stop'].median()*100:+.0f}%, "
                  f"break-even bounce {df['break_even'].median()*100:+.0f}%, "
                  f"bounce 10 days after the low {df['b10'].median()*100:+.0f}%")


if __name__ == "__main__":
    main()
