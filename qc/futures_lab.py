# region imports
from AlgorithmImports import *
# endregion
import json
import urllib.parse

import numpy as np
import pandas as pd
try:
    import lab_data            # made on your Mac by scripts/futures_lab_data.py
except Exception:  # noqa: BLE001
    lab_data = None

"""
FUTURES LAB -- research-only QC backtest (places no trades). Tests eight
non-stock strategies on QC's full futures chains (May 2009 -> 2026) and
writes one results table to the logs. Run once, send back the logs.

Why QC and not Primordial's data: five of the eight need the SECOND futures
contract (curve shape) or roll-clean returns; Yahoo/Alpaca only carry the
front month. QC has every contract, back-adjusted at rolls.

THE EIGHT (rules fixed before any run; monthly unless noted; every position
sized to equal risk: weight = 10% / its own 60-day volatility / positions)
  COMMODITIES (CL NG HO RB GC SI HG PL PA ZC ZW KE ZS ZL ZM LE HE GF + softs
  if QC has them)
  1 BASIS_MOM  basis-momentum (Boons-Prado JF 2019): 12m return of the front
               contract minus 12m return of the 2nd contract; long top 25%,
               short bottom 25%
  2 SKEW       skewness (Fernandez-Perez et al. 2018): skew of the last 252
               daily returns; long most negative 25%, short most positive 25%
  3 CARRY_MOM  carry + momentum double sort (Fuertes-Miffre-Rallis 2010):
               carry = front vs 2nd contract price, annualised; in the top
               carry third go long the above-median 12m movers, in the bottom
               third go short the below-median movers
  4 HEDGE_PR   hedging pressure (Basu-Miffre 2013): producers'/merchants'
               long share of their positions (CFTC, usable 3 days after the
               Tuesday report); long the bottom third (hedgers most short),
               short the top third
  5 NATGAS_EIA natural gas storage report (Energy Journal 2021): short NG
               from Wednesday's close to Thursday's close, every week
  RATES / FX
  6 AUCTION    Treasury auction cycle (Lou-Yan-Zhang RFS 2013): short 10y
               note futures (ZN) from 5 trading days before each 10-year note
               auction (incl. reopenings) to the auction-day close, then long
               for 3 trading days
  7 TSY_CARRY  Treasury curve carry: ZT ZF ZN ZB, carry = front vs 2nd
               contract annualised, divided by volatility; long the top
               half, short the bottom half
  8 FX_CARRY   currency carry: 6E 6J 6B 6A 6C 6S 6N 6M; carry from the
               front vs 2nd contract (= interest-rate gap); long top third,
               short bottom third
  Also judged: CURVE = 1+2 and RATES = 6+7 (equal-risk blends).
  ADDED 2026-11-04 after run 1 (which showed results for 1,2,3,5,7,8 and
  failed to load 4 and 6), built ONLY from ingredients not yet seen on this
  data, registered before run 2:
  9 MONTH_END  long ZF + ZN over the last 3 trading days of each month
               (Hartley-Schwarz: Treasury excess returns cluster at month-end,
               gross Sharpe ~1, 1990-2018; weaker 2015-18)
  A PRESSURE   carry x hedging pressure, one mechanism (hedgers paying a
               premium): long = top carry third AND bottom hedger-long-share
               third; short = bottom carry third AND top hedger third
               (carry alone was seen in run 1 inside CARRY_MOM; hedging
               pressure is unseen)
  B TSY_CAL    Treasury calendar flows = AUCTION + MONTH_END, equal risk
  13 judged rows now -> chance any noise row passes ~4%.
  Control: RANDOM = random monthly long/short on the commodities (must FAIL).

COSTS per unit of position traded: commodities 3 bp, natural gas 5 bp,
rates and FX 2 bp.

PRE-STATED PASS, ALL of:
  (a) Sharpe >= 0.7 over the last five years (2021-06 -> 2026-05)
  (b) Sharpe >= 0.5 over 2010-07 -> 2021-05 (it has to have worked before)
  (c) blending it 50/50 (equal risk, monthly) with CHIMERA-REGIME-GUARD's
      QC paper-version returns (2017-02 -> 2026-05) raises CHIMERA's Sharpe
Printed, not judged: 2022 return, worst drop, correlation with CHIMERA.
Bar history (recorded honestly): drafted at 0.5 / 0.3 (commodities_test.py's
bar); the planted-answer smoke run let one pure-noise strategy pass, and a
Monte Carlo put the noise pass rate at 1.2% per row (~11% that one of the 10
judged rows passes by luck). Tightened to 0.7 / 0.5 BEFORE any real-data run:
noise pass 0.3% per row (~3% any row); a true Sharpe-1.0 strategy passes ~70%.
"""

COMMOD = {"CL": "067651", "NG": "023651", "HO": "022651", "RB": "111659",
          "GC": "088691", "SI": "084691", "HG": "085692", "PL": "076651",
          "PA": "075651", "ZC": "002602", "ZW": "001602", "KE": "001612",
          "ZS": "005602", "ZL": "007601", "ZM": "026603", "LE": "057642",
          "HE": "054642", "GF": "061641", "SB": "080732", "KC": "083731",
          "CC": "073732", "CT": "033661"}
RATES = ["ZT", "ZF", "ZN", "ZB"]
FX = ["6E", "6J", "6B", "6A", "6C", "6S", "6N", "6M"]
GAP = {"CL": 1, "NG": 1, "HO": 1, "RB": 1, "GC": 2, "SI": 2, "HG": 2, "PL": 3,
       "PA": 3, "ZC": 2.4, "ZW": 2.4, "KE": 2.4, "ZS": 1.7, "ZL": 1.5, "ZM": 1.5,
       "LE": 2, "HE": 1.7, "GF": 1.5, "SB": 3, "KC": 2.4, "CC": 2.4, "CT": 2.4}
TGT = 0.10
COST = {"commod": 0.0003, "ng": 0.0005, "rates": 0.0002, "fx": 0.0002}
CTX = (pd.Timestamp("2010-07-01"), pd.Timestamp("2021-06-01"))
RECENT = (pd.Timestamp("2021-06-01"), pd.Timestamp("2026-06-01"))
CHIM = {"2017-02": 0.05638, "2017-03": -0.00502, "2017-04": 0.0516, "2017-05": 0.05944, "2017-06": -0.04716, "2017-07": 0.08036, "2017-08": 0.04121, "2017-09": -0.0082, "2017-10": 0.01275, "2017-11": 0.06163, "2017-12": 0.00984, "2018-01": 0.05409, "2018-02": -0.04113, "2018-03": -0.00773, "2018-04": -0.00085, "2018-05": 0.02454, "2018-06": -0.02166, "2018-07": -0.03758, "2018-08": 0.04259, "2018-09": 0.01471, "2018-10": -0.09646, "2018-11": -0.00262, "2018-12": -0.03574, "2019-01": 0.05253, "2019-02": 0.02498, "2019-03": 0.01921, "2019-04": -0.01715, "2019-05": -0.0174, "2019-06": 0.06728, "2019-07": 0.04436, "2019-08": 0.01406, "2019-09": -0.03595, "2019-10": 0.02579, "2019-11": 0.03318, "2019-12": 0.08462, "2020-01": 0.00542, "2020-02": -0.0347, "2020-03": -0.03995, "2020-04": 0.10273, "2020-05": 0.02383, "2020-06": 0.08567, "2020-07": 0.04235, "2020-08": -0.0517, "2020-09": -0.00151, "2020-10": -0.00627, "2020-11": 0.17142, "2020-12": 0.03592, "2021-01": 0.20194, "2021-02": 0.1025, "2021-03": 0.05749, "2021-04": 0.04693, "2021-05": 0.0169, "2021-06": 0.00755, "2021-07": 0.01409, "2021-08": 0.02306, "2021-09": -0.03898, "2021-10": 0.06648, "2021-11": -0.02027, "2021-12": 0.05834, "2022-01": -0.13833, "2022-02": 0.03776, "2022-03": 0.07138, "2022-04": 0.04416, "2022-05": 0.01971, "2022-06": -0.03329, "2022-07": 0.01483, "2022-08": 0.04692, "2022-09": 0.00549, "2022-10": 0.01113, "2022-11": -0.07182, "2022-12": -0.03874, "2023-01": -0.00446, "2023-02": 0.00744, "2023-03": -0.01724, "2023-04": 0.00149, "2023-05": 0.04634, "2023-06": -0.00555, "2023-07": 0.01982, "2023-08": -0.02555, "2023-09": -0.03562, "2023-10": -0.05146, "2023-11": 0.03769, "2023-12": 0.07371, "2024-01": 0.04383, "2024-02": 0.10113, "2024-03": 0.02381, "2024-04": -0.00117, "2024-05": 0.09167, "2024-06": 0.00586, "2024-07": 0.03194, "2024-08": 0.02881, "2024-09": 0.02354, "2024-10": -0.01373, "2024-11": 0.05931, "2024-12": -0.05531, "2025-01": 0.04376, "2025-02": -0.03464, "2025-03": 0.01805, "2025-04": 0.01726, "2025-05": 0.0183, "2025-06": 0.02993, "2025-07": 0.00038, "2025-08": 0.00485, "2025-09": 0.17491, "2025-10": -0.00345, "2025-11": 0.01746, "2025-12": -0.00032, "2026-01": 0.11679, "2026-02": 0.11839, "2026-03": 0.04071, "2026-04": 0.05341, "2026-05": 0.00883}


# =================================================================== maths
def month_ends(idx):
    s = pd.Series(idx, idx)
    return pd.DatetimeIndex(sorted(s.groupby([idx.year, idx.month]).max()))


def vol60(R):
    return R.rolling(60, min_periods=40).std() * np.sqrt(252)


def size(sign, vol):
    """sign rows at decision dates -> weights, equal risk per position."""
    v = vol.reindex(sign.index)
    n = (sign.fillna(0) != 0).sum(axis=1).replace(0, np.nan)
    return (sign * (TGT / v)).div(n, axis=0).replace([np.inf, -np.inf], np.nan)


def book(R, W, cost):
    """Weights W set at a close, earn from the next day's return."""
    W = W.reindex(R.index).ffill().fillna(0.0)
    W = W.reindex(columns=R.columns).fillna(0.0)
    pnl = (W.shift(1) * R.fillna(0.0)).sum(axis=1)
    turn = W.diff().abs().sum(axis=1).fillna(0.0)
    return pnl - turn * cost


def ls_sign(score, frac, high_long=True):
    """Cross-sectional long/short: top `frac` long, bottom `frac` short."""
    rk = score.rank(axis=1, pct=True)
    n = score.notna().sum(axis=1)
    s = pd.DataFrame(0.0, score.index, score.columns)
    hi, lo = (rk > 1 - frac), (rk <= frac)
    s[hi] = 1.0 if high_long else -1.0
    s[lo] = -1.0 if high_long else 1.0
    s = s.where(score.notna())
    s[n < 4] = np.nan                                  # too few markets
    return s


def carry_of(P0, P1, gap):
    return np.log(P0 / P1) * (12.0 / gap)


# ============================================================== strategies
def s_basis_mom(D):
    A0, A1, R, v = D["A0c"], D["A1c"], D["Rc"], D["vc"]
    me = month_ends(R.index)
    bm = (A0 / A0.shift(252) - A1 / A1.shift(252)).reindex(me)
    return book(R, size(ls_sign(bm, 0.25), v), COST["commod"])


def s_skew(D):
    R, v = D["Rc"], D["vc"]
    me = month_ends(R.index)
    sk = R.rolling(252, min_periods=200).skew().reindex(me)
    return book(R, size(ls_sign(sk, 0.25, high_long=False), v), COST["commod"])


def s_carry_mom(D):
    R, v, A0 = D["Rc"], D["vc"], D["A0c"]
    me = month_ends(R.index)
    car = D["carry_c"].reindex(me)
    mom = (A0 / A0.shift(252) - 1).reindex(me)
    rk = car.rank(axis=1, pct=True)
    s = pd.DataFrame(np.nan, me, R.columns)
    for d in me:
        c, m = rk.loc[d], mom.loc[d]
        ok = c.notna() & m.notna()
        if ok.sum() < 6:
            continue
        row = pd.Series(0.0, R.columns)
        top = c[ok & (c > 2 / 3)].index
        bot = c[ok & (c <= 1 / 3)].index
        if len(top):
            row[[k for k in top if m[k] >= m[top].median()]] = 1.0
        if len(bot):
            row[[k for k in bot if m[k] <= m[bot].median()]] = -1.0
        s.loc[d] = row.where(ok)
    return book(R, size(s, v), COST["commod"])


def s_hedge(D):
    R, v = D["Rc"], D["vc"]
    me = month_ends(R.index)
    if D.get("hp_m") is not None and not D["hp_m"].empty:   # monthly, lag applied
        sc = D["hp_m"].reindex(me.strftime("%Y-%m"))
        sc.index = me
    else:
        hp = D.get("hp")
        if hp is None or hp.empty:
            return None
        avail = hp.copy()
        avail.index = avail.index + pd.Timedelta(days=3)   # Friday release
        sc = avail.reindex(avail.index.union(me)).ffill(limit=10).reindex(me)
    sc = sc.reindex(columns=R.columns)
    return book(R, size(ls_sign(sc, 1 / 3, high_long=False), v), COST["commod"])


def s_natgas(D):
    R = D["Rc"]
    if "NG" not in R:
        return None
    ng = R[["NG"]]
    v = vol60(ng)
    idx = ng.index
    w = pd.DataFrame(0.0, idx, ["NG"])
    wed = idx.weekday == 2
    nxt_thu = np.r_[idx.weekday[1:] == 3, False]
    w.loc[wed & nxt_thu, "NG"] = -1.0                  # set Wed close, earn Thu
    return book(ng, w * (TGT / v), COST["ng"])


def s_auction(D):
    if "ZN" not in D["Rr"] or not D.get("auctions"):
        return None
    R = D["Rr"][["ZN"]]
    idx = R.index
    v = vol60(R)
    w = pd.Series(0.0, idx)
    for a in D["auctions"]:
        pos = idx.searchsorted(pd.Timestamp(a))
        if pos >= len(idx) or pos < 5:
            continue
        if abs((idx[pos] - pd.Timestamp(a)).days) > 3:
            continue
        w.iloc[pos - 5:pos] = -1.0                     # held into auction close
        w.iloc[pos:pos + 3] = 1.0                      # 3 days after
    W = w.to_frame("ZN") * (TGT / v)
    return book(R, W, COST["rates"])


def s_tsy_carry(D):
    R, v = D["Rr"], D["vr"]
    if R.shape[1] < 3:
        return None
    me = month_ends(R.index)
    sc = (D["carry_r"] / v).reindex(me)
    return book(R, size(ls_sign(sc, 0.5), v), COST["rates"])


def s_fx_carry(D):
    R, v = D["Rf"], D["vf"]
    if R.shape[1] < 5:
        return None
    me = month_ends(R.index)
    sc = D["carry_f"].reindex(me)
    return book(R, size(ls_sign(sc, 1 / 3), v), COST["fx"])


def s_month_end(D):
    """Long ZF + ZN over the last 3 trading days of each month (Hartley-Schwarz:
    Treasury excess returns cluster at month-end, gross Sharpe ~1, 1990-2018)."""
    cols = [c for c in ("ZF", "ZN") if c in D["Rr"]]
    if not cols:
        return None
    R = D["Rr"][cols]
    v = vol60(R)
    idx = R.index
    ym = idx.year * 12 + idx.month
    last = np.r_[ym[1:] != ym[:-1], True]
    pos = np.flatnonzero(last)
    w = pd.DataFrame(0.0, idx, cols)
    for p in pos:
        if p >= 3:
            w.iloc[p - 3:p] = 1.0          # set at close of day -3, earn last 3 days
    return book(R, w * (TGT / v) / len(cols), COST["rates"])


def s_pressure(D):
    """Carry x hedging pressure: both measure the premium hedgers pay to
    offload risk. Long = backwardated (top carry third) AND hedgers most short
    (bottom hedger-long-share third); short = contango (bottom third) AND
    hedgers most long (top third); otherwise flat."""
    if D.get("hp_m") is None or D["hp_m"].empty:
        return None
    R, v = D["Rc"], D["vc"]
    me = month_ends(R.index)
    car = D["carry_c"].reindex(me)
    hp = D["hp_m"].reindex(me.strftime("%Y-%m"))
    hp.index = me
    hp = hp.reindex(columns=R.columns)
    ok = car.notna() & hp.notna()
    cr = car.where(ok).rank(axis=1, pct=True)
    hr = hp.where(ok).rank(axis=1, pct=True)
    s = pd.DataFrame(0.0, me, R.columns)
    s[(cr > 2 / 3) & (hr <= 1 / 3)] = 1.0
    s[(cr <= 1 / 3) & (hr > 2 / 3)] = -1.0
    s = s.where(ok)
    s[ok.sum(axis=1) < 8] = np.nan
    return book(R, size(s, v), COST["commod"])


def s_random(D):
    R, v = D["Rc"], D["vc"]
    me = month_ends(R.index)
    rng = np.random.default_rng(7)
    s = pd.DataFrame(rng.choice([-1.0, 0.0, 1.0], size=(len(me), R.shape[1])),
                     me, R.columns)
    return book(R, size(s, v), COST["commod"])


# ================================================================ judging
def stats(x):
    x = x.dropna()
    if len(x) < 120 or x.std() == 0:
        return (np.nan,) * 4
    eq = (1 + x).cumprod()
    ann = eq.iloc[-1] ** (252 / len(x)) - 1
    vol = x.std() * np.sqrt(252)
    return ann, vol, x.mean() * 252 / vol, (eq / eq.cummax() - 1).min()


def win(x, w):
    return x[(x.index >= w[0]) & (x.index < w[1])]


def blend(daily):
    m = (1 + daily).resample("ME").prod() - 1
    m.index = m.index.strftime("%Y-%m")
    c = pd.Series(CHIM)
    j = pd.concat([c, m], axis=1, keys=["c", "s"]).dropna()
    if len(j) < 36 or j["s"].std() == 0:
        return np.nan, np.nan, np.nan
    sh = lambda x: x.mean() / x.std() * np.sqrt(12)  # noqa: E731
    b = 0.5 * j["c"] + 0.5 * j["s"] * (j["c"].std() / j["s"].std())
    return sh(j["c"]), sh(b), j["c"].corr(j["s"])


def eq_risk(*xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    df = pd.concat(xs, axis=1).fillna(0.0)
    sd = df.std().replace(0, np.nan)
    return (df / sd).mean(axis=1) * sd.mean()


def run_lab(D):
    out = []
    S = {"1 BASIS_MOM": s_basis_mom(D), "2 SKEW": s_skew(D),
         "3 CARRY_MOM": s_carry_mom(D), "4 HEDGE_PR": s_hedge(D),
         "5 NATGAS_EIA": s_natgas(D), "6 AUCTION": s_auction(D),
         "7 TSY_CARRY": s_tsy_carry(D), "8 FX_CARRY": s_fx_carry(D)}
    S["CURVE (1+2)"] = eq_risk(S["1 BASIS_MOM"], S["2 SKEW"])
    S["RATES (6+7)"] = eq_risk(S["6 AUCTION"], S["7 TSY_CARRY"])
    S["9 MONTH_END"] = s_month_end(D)
    S["A PRESSURE"] = s_pressure(D)
    S["B TSY_CAL(6+9)"] = eq_risk(S["6 AUCTION"], S["9 MONTH_END"])
    S["control RANDOM"] = s_random(D)
    out.append(f"{'strategy':<15}| 2010-21 ann  shp | last5y ann  vol  shp  worst  2022 |"
               f" corrCHIM  CHIM  blend | verdict")
    for k, x in S.items():
        if x is None:
            out.append(f"{k:<15}| no data (see notes above)")
            continue
        a0, _, s0, _ = stats(win(x, CTX))
        a1, v1, s1, dd1 = stats(win(x, RECENT))
        y22 = (1 + x[x.index.year == 2022]).prod() - 1
        csh, bsh, corr = blend(x)
        ok = (s1 >= 0.7) and (s0 >= 0.5) and (bsh > csh)
        out.append(f"{k:<15}| {a0*100:+7.1f}% {s0:5.2f} | {a1*100:+7.1f}% {v1*100:4.0f}% "
                   f"{s1:5.2f} {dd1*100:5.0f}% {y22*100:+5.0f}% | {corr:+6.2f} {csh:6.2f} "
                   f"{bsh:6.2f} | {'PASS' if ok else 'fail'}")
    out.append("CHIM/blend = monthly Sharpe 2017-02..2026-05 (raw monthly, reads higher than "
               "QC's daily excess Sharpe); pass needs blend > CHIM")
    return out


def prepare(px):
    """px: {ticker: {"A0","A1","P0","P1": Series, "gap": Series or None}}"""
    def frame(keys, field):
        return pd.DataFrame({k: px[k][field] for k in keys if k in px and
                             px[k].get(field) is not None}).sort_index()

    def carry(keys):
        c = {}
        for k in keys:
            if k not in px or px[k].get("P1") is None:
                continue
            g = px[k].get("gap")
            g = g if g is not None else pd.Series(GAP.get(k, 3.0), px[k]["P0"].index)
            g = g.clip(0.5, 6.0).fillna(GAP.get(k, 3.0))
            c[k] = carry_of(px[k]["P0"], px[k]["P1"], g)
        return pd.DataFrame(c).sort_index()

    cm = [k for k in COMMOD if k in px]
    rt = [k for k in RATES if k in px]
    fx = [k for k in FX if k in px]
    D = {}
    D["A0c"], D["A1c"] = frame(cm, "A0"), frame(cm, "A1")
    D["Rc"] = D["A0c"].pct_change(fill_method=None).clip(-0.3, 0.3)
    D["vc"] = vol60(D["Rc"])
    D["carry_c"] = carry(cm).reindex(D["Rc"].index)
    A0r = frame(rt, "A0")
    D["Rr"] = A0r.pct_change(fill_method=None).clip(-0.1, 0.1)
    D["vr"] = vol60(D["Rr"])
    D["carry_r"] = carry(rt).reindex(D["Rr"].index)
    A0f = frame(fx, "A0")
    D["Rf"] = A0f.pct_change(fill_method=None).clip(-0.1, 0.1)
    D["vf"] = vol60(D["Rf"])
    D["carry_f"] = carry(fx).reindex(D["Rf"].index)
    return D


# =================================================================== QC
class FuturesLab(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2026, 5, 20)
        self.set_end_date(2026, 6, 1)
        self.set_cash(1_000_000)
        self.syms = {}
        for t in list(COMMOD) + RATES + FX:
            try:
                self.syms[t] = self.add_future(t, Resolution.DAILY).symbol
            except Exception as e:  # noqa: BLE001
                self.log(f"skip {t}: {e}")

    def on_end_of_algorithm(self):
        try:
            self.run()
        except Exception:
            import traceback
            for line in traceback.format_exc().splitlines():
                self.log("LAB ERROR: " + line)

    def series(self, sym, depth, norm):
        t0, t1 = datetime(2009, 5, 1), datetime(2026, 6, 1)
        try:
            h = self.history(sym, t0, t1, Resolution.DAILY, False, False,
                             DataMappingMode.OPEN_INTEREST, norm, depth)
        except Exception as ex:  # noqa: BLE001
            if not getattr(self, "_warned", False):
                self.log(f"  note positional history failed ({str(ex)[:120]}); trying keywords")
                self._warned = True
            h = self.history(sym, t0, t1, Resolution.DAILY, fill_forward=False,
                             extended_market_hours=False,
                             data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                             data_normalization_mode=norm, contract_depth_offset=depth)
        if h is None or h.empty or "close" not in h:
            return None, None
        df = h.reset_index()
        if not getattr(self, "_shown", False):
            self.log(f"  history columns: {list(df.columns)[:12]}")
            self._shown = True
        tcol = "time" if "time" in df else df.columns[-1]
        df["d"] = (pd.to_datetime(df[tcol]) - pd.Timedelta(hours=1)).dt.normalize()
        s = df.groupby("d")["close"].last()
        e = df.groupby("d")["expiry"].last() if "expiry" in df else None
        return s, (pd.to_datetime(e) if e is not None else None)

    def run(self):
        self.log("futures lab: loading QC futures chains 2009-2026 ...")
        px, notes = {}, []
        for t, sym in self.syms.items():
            try:
                A0, _ = self.series(sym, 0, DataNormalizationMode.BACKWARDS_RATIO)
                A1, _ = self.series(sym, 1, DataNormalizationMode.BACKWARDS_RATIO)
                P0, e0 = self.series(sym, 0, DataNormalizationMode.RAW)
                P1, e1 = self.series(sym, 1, DataNormalizationMode.RAW)
            except Exception as ex:  # noqa: BLE001
                notes.append(f"{t}: history error {str(ex)[:80]}")
                continue
            if A0 is None or len(A0) < 300:
                notes.append(f"{t}: no data")
                continue
            gap = None
            if e0 is not None and e1 is not None:
                gap = ((e1 - e0.reindex(e1.index)).dt.days / 30.4).where(lambda g: g > 0)
            px[t] = {"A0": A0, "A1": A1, "P0": P0, "P1": P1, "gap": gap}
        self.log(f"markets loaded ({len(px)}): " + " ".join(
            f"{t}:{px[t]['A0'].index[0].year}" for t in px))
        for n in notes:
            self.log("  note " + n)
        D = prepare(px)
        if lab_data is not None:
            rows = [r.split(",") for r in lab_data.HP.strip().splitlines()]
            hp = pd.DataFrame(rows, columns=["m", "t", "v"])
            hp["v"] = hp["v"].astype(float)
            D["hp_m"] = hp.pivot(index="m", columns="t", values="v")
            D["auctions"] = list(lab_data.AUCTIONS)
            self.log(f"  lab_data.py: {len(D['auctions'])} auctions "
                     f"({D['auctions'][0]} -> {D['auctions'][-1]}), hedging pressure "
                     f"{D['hp_m'].shape[1]} markets {D['hp_m'].index[0]} -> {D['hp_m'].index[-1]}")
        else:
            self.log("  lab_data.py not found -> trying downloads")
            D["hp"] = self.load_cftc()
            D["auctions"] = self.load_auctions()
        for line in run_lab(D):
            self.log(line)

    def load_cftc(self):
        base = "https://publicreporting.cftc.gov/resource/72hh-3qpy.csv"
        try:
            head = self.download(base + "?$limit=1").splitlines()[0]
            cols = [c.strip('"') for c in head.split(",")]
            pick = lambda key: [c for c in cols if key in c]  # noqa: E731
            lo, sh = pick("prod_merc_positions_long"), pick("prod_merc_positions_short")
            dt, cd = pick("report_date_as_yyyy_mm_dd"), pick("cftc_contract_market_code")
            if not (lo and sh and dt and cd):
                self.log(f"  note CFTC columns not found; header starts: {head[:300]}")
                return None
            codes = ",".join(f"'{c}'" for c in COMMOD.values())
            q = {"$select": f"{dt[0]},{cd[0]},{lo[0]},{sh[0]}",
                 "$where": f"{cd[0]} in ({codes}) AND {dt[0]} > '2008-01-01T00:00:00'",
                 "$limit": "200000"}
            txt = self.download(base + "?" + urllib.parse.urlencode(q))
            rows = [r.split(",") for r in txt.splitlines()[1:]]
            df = pd.DataFrame(rows, columns=["d", "code", "lo", "sh"])
            for c in df:
                df[c] = df[c].str.strip('"')
            df["d"] = pd.to_datetime(df["d"]).dt.normalize()
            df["lo"] = pd.to_numeric(df["lo"], errors="coerce")
            df["sh"] = pd.to_numeric(df["sh"], errors="coerce")
            code2t = {v: k for k, v in COMMOD.items()}
            df["t"] = df["code"].map(code2t)
            df["hp"] = df["lo"] / (df["lo"] + df["sh"])
            hp = df.dropna().drop_duplicates(["d", "t"]).pivot(index="d", columns="t", values="hp")
            self.log(f"  CFTC hedger positions: {hp.shape[1]} markets, {hp.index[0].date()} -> "
                     f"{hp.index[-1].date()}")
            return hp.sort_index()
        except Exception as ex:  # noqa: BLE001
            self.log(f"  note CFTC download failed: {str(ex)[:150]}")
            return None

    def load_auctions(self):
        url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/"
               "accounting/od/auctions_query?fields=auction_date,security_type,security_term,"
               "original_security_term&filter=security_type:eq:Note,auction_date:gte:2009-01-01"
               "&page%5Bsize%5D=10000")
        try:
            data = json.loads(self.download(url))["data"]
            ds = sorted({r["auction_date"] for r in data
                         if "10-Year" in (r.get("original_security_term") or "")
                         or (r.get("security_term") or "").startswith("10-Year")})
            self.log(f"  10-year note auctions: {len(ds)} ({ds[0]} -> {ds[-1]})")
            return ds
        except Exception as ex:  # noqa: BLE001
            self.log(f"  note auction-date download failed: {str(ex)[:150]}")
            return []
