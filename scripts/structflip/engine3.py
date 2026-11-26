"""Replication of SMCFibEngine (QuantConnect) on hourly data + variant knobs.
Signals on 4h bars (crypto: UTC 4h blocks; equities: 9:30-13:30 and 13:30-16:00),
orders fill on hourly bars. Market orders fill at the next hourly open after the signal bar.
"""
import numpy as np, pandas as pd, math
from collections import deque

D = '/home/claude/data/'
CRYPTO = {'BTCUSD', 'ETHUSD', 'SOLUSD', 'XRPUSD', 'DOGEUSD', 'ADAUSD', 'LTCUSD', 'LINKUSD', 'AVAXUSD', 'BCHUSD', 'DOTUSD'}


STOCKS = {'SPY','QQQ','AAPL','DIA','IWM','EEM','EFA','SMH','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY'}


class Sym:
    def __init__(s, name, start=None, end=None, tf='4h'):
        h = pd.read_pickle(D + name + '_1h.pkl')
        h.index = h.index.as_unit('ns')
        h = h[~h.index.duplicated()].sort_index()
        if start: h = h[h.index >= pd.Timestamp(start, tz='UTC')]
        if end: h = h[h.index < pd.Timestamp(end, tz='UTC')]
        s.name = name; s.crypto = name in CRYPTO
        s.idx = h.index
        s.t = h.index.values.astype('datetime64[ns]').astype(np.int64)
        s.o, s.h, s.l, s.c = [h[k].values.astype(float) for k in ['open', 'high', 'low', 'close']]
        if tf == 'D':
            grp = (s.t // (86400 * 10**9)) if s.crypto else np.asarray(h.index.tz_convert('America/New_York').normalize().values.astype(np.int64) // 10**9)
        elif s.crypto:
            grp = s.t // (4 * 3600 * 10**9)
        else:
            ny = h.index.tz_convert('America/New_York')
            grp = ny.normalize().values.astype(np.int64) // 10**9 * 2 + ((ny.hour * 60 + ny.minute) >= 13 * 60 + 30).astype(np.int64)
            grp = np.asarray(grp)
        g = pd.DataFrame({'g': grp, 'o': s.o, 'h': s.h, 'l': s.l, 'c': s.c, 'j': np.arange(len(h))})
        b = g.groupby('g', sort=True).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), j=('j', 'last'))
        s.O4, s.H4, s.L4, s.C4 = b.o.values, b.h.values, b.l.values, b.c.values
        s.end = b.j.values
        s.n4 = len(b)
        s.sync4 = np.ones(len(b), bool) if (s.crypto or tf == 'D') else (b.index.values % 2 == 0)
        s.lev = 1.0 if s.crypto else 2.0
        s.t4 = s.idx[s.end]
        pc = np.r_[np.nan, s.C4[:-1]]
        tr = np.nanmax(np.c_[s.H4 - s.L4, np.abs(s.H4 - pc), np.abs(s.L4 - pc)], axis=1)
        s.atr = pd.Series(tr).rolling(14).mean().values
        H, L = pd.Series(s.H4), pd.Series(s.L4)
        s.piv = {}
        for k in (5, 6, 8, 10, 12, 14):
            s.piv[k] = ((H.shift(k) >= H.rolling(2 * k + 1).max()).values, (L.shift(k) <= L.rolling(2 * k + 1).min()).values)
        s.is_ph, s.is_pl = s.piv[10]
        s.end_to_i = {int(j): i for i, j in enumerate(s.end)}
        # daily closes (for filters) — value usable at a 4h bar = last COMPLETED prior day
        dc = h['close'].resample('1D').last().dropna()
        s.daily = dc
        s.cluster = 'coin' if s.crypto else ('stock' if name in STOCKS else name)
        s.feat = {}

    def daily_feat_to_4h(s, ser):
        """ser indexed by day (computed from that day's close) -> array over 4h bars using the prior completed day"""
        ser = ser.shift(1)  # known the next day
        days = s.t4.normalize()
        return ser.reindex(days, method='ffill').values


DEF = dict(
    risk=0.005, rr_target=12.0, sl_atr=2.0, fib_start=0.60, fib_end=0.70,
    partial=True, tp=((0.30, 3.0), (0.70, 12.0)),
    faithful_adds=True,       # original: CHOCH reversal can add to an existing same-side position (orphan qty, no stop)
    choch_reverse=True,       # open opposite trade on structure failure
    choch_exit=True,
    allow_long=True, allow_short=True,
    cost=0.0,                 # per side, fraction of notional (dict by 'crypto'/'equity' or float)
    be_after_tp1=False, trail_atr=None, trail_start_r=None, time_stop=None, time_stop_r=None,
    reentry_cooldown=0,       # 4h bars after a stop-out before a new zone entry
    max_open=None,            # portfolio cap on concurrent positions
    max_open_risk=None,
    dynamic_risk=False,
    regime=False, regime_threshold=42,
    gate_long=None, gate_short=None,   # name of feature array in Sym.feat (size multiplier, 0 blocks)
    dd_throttle=None,         # (dd_level, mult) list
    warm_days=60, compound=True, swing=10,
    sync_bug=False,           # QC backtest: OnOrderEvent fires before entry_ticket is assigned on synchronous fills -> no brackets
    margin_cap=False, no_brackets=False, stop_mult=1.0, max_notional=None,
    coin_short=True, zone_entries=True, bos_entry=False, min_break_atr=None, sweep_entry=False,
    pyramid=0, struct_trail=False, risk_dial=None, cluster=False,
    zone_coin=True, trail_coin=False, rel_dial=False, vol_trim=None, w_cap=None, ratchet=None, giveback=None, year_lock=None, fvg=False,
)


class DynRisk:
    def __init__(s, base=0.005):
        s.base = base; s.cur = base; s.state = 'MOMENTUM'; s.cl = 0; s.cw = 0

    def rec(s, win):
        if win:
            if s.state in ('DRAWDOWN', 'MOMENTUM'):
                s.state = 'MOMENTUM'; s.cw += 1; s.cl = 0
                if s.cw <= 3: s.cur *= 1.30
            else:
                s.cur = s.base; s.cw = 0; s.cl = 0
        else:
            if s.state == 'MOMENTUM':
                s.state = 'NORMAL'; s.cur = s.base; s.cw = 0; s.cl = 0
            else:
                s.state = 'DRAWDOWN'; s.cl += 1; s.cw = 0
                s.cur = s.base * (0.80 if s.cl == 1 else 0.60 if s.cl == 2 else 0.50)


class Ctx:
    def __init__(s, prm):
        s.prm = prm; s.eq = 1.0; s.peak = 1.0; s.dyn = DynRisk(prm['risk']); s.states = []; s.risk_mult = 1.0; s.deq = []; s.rvs = []; s.y0 = 1.0; s.lock = 1.0

    def n_open(s):
        return sum(1 for st in s.states if st.pos != 0)

    def risk_frac(s):
        p = s.prm
        r = s.dyn.cur if p['dynamic_risk'] else p['risk']
        if p['dd_throttle']:
            dd = 1 - s.eq / s.peak
            for lvl, m in p['dd_throttle']:
                if dd >= lvl: r_m = m
            r *= locals().get('r_m', 1.0)
        return r * s.risk_mult * s.lock


class State:
    def __init__(s, S, prm, ctx):
        s.S, s.p, s.ctx = S, prm, ctx
        c = prm['cost']
        s.cost = c if not isinstance(c, dict) else c['crypto' if S.crypto else 'equity']
        if getattr(S, 'cost_side', None) is not None: s.cost = S.cost_side
        s.last_high = s.last_low = None; s.trend = 0
        s.ih = s.il = None; s.zone = False
        s.bzt = s.bzb = s.rzb = s.rzt = None
        s.pos = 0.0; s.cash = 0.0; s.val = 0.0
        s.stop = None; s.tps = []
        s.efp = None; s.stop_price = None; s.open_qty = 0.0; s.dir = 0
        s.pending = []
        s.trades = []; s.cur_trade = None
        s.ph = deque(maxlen=8); s.pl = deque(maxlen=8); s.atr_hist = deque(maxlen=30)
        s.cool_until = -1; s.hh = None; s.entry_i = None; s.init_r = None; s.tp1_done = False
        s.gl = S.feat[prm['gate_long']] if prm['gate_long'] else None
        s.gs = S.feat[prm['gate_short']] if prm['gate_short'] else None
        s.warm_t = S.t[0] + prm['warm_days'] * 86400 * 10**9
        s.fv = None
        s.gross = 0.0; s.adds = 0; s.atr0 = None; s.q0 = None; s.best = 0.0; s.bestp = -1e9

    # ---------- fills ----------
    def _fill(s, qty, price, j, tag):
        was = s.pos
        s.cash -= qty * price + abs(qty) * price * s.cost
        s.pos += qty
        if abs(s.pos) < 1e-12: s.pos = 0.0
        if was == 0 and s.pos != 0:
            s.cur_trade = dict(sym=s.S.name, dir=1 if s.pos > 0 else -1, t0=s.S.idx[j], cash0=s.cash + qty * price + abs(qty) * price * s.cost,
                               kind=tag, risk_amt=s._pending_risk, px=price)
        elif was != 0 and s.pos == 0 and s.cur_trade is not None:
            tr = s.cur_trade; tr['t1'] = s.S.idx[j]; tr['pnl'] = s.cash - tr['cash0']; tr['R'] = tr['pnl'] / tr['risk_amt'] if tr['risk_amt'] else np.nan
            tr['exit'] = tag; s.trades.append(tr); s.cur_trade = None

    def reset(s):
        s.efp = None; s.stop_price = None; s.open_qty = 0.0; s.dir = 0; s.stop = None; s.tps = []
        s.hh = None; s.entry_i = None; s.tp1_done = False; s.adds = 0; s.atr0 = None; s.q0 = None; s.best = 0.0; s.bestp = -1e9

    def place_brackets(s, q, stop_price):
        risk_dist = abs(s.efp - stop_price)
        if risk_dist <= 1e-12: return
        sign = 1 if q > 0 else -1; tot = abs(q)
        if s.p['stop_mult'] != 1.0:
            stop_price = s.efp - sign * risk_dist * s.p['stop_mult']; s.stop_price = stop_price
        s.stop = [-q, stop_price]; s.tps = []
        if s.p['partial']:
            for frac, rr in s.p['tp']:
                if rr is None: continue
                s.tps.append([-sign * tot * frac, s.efp + sign * risk_dist * rr, rr])
        else:
            s.tps.append([-q, s.efp + sign * risk_dist * s.p['rr_target'], s.p['rr_target']])
        s.init_r = risk_dist

    def on_hour(s, j):
        S = s.S; o, h, l, c = S.o[j], S.h[j], S.l[j], S.c[j]
        if s.pending:
            for act in s.pending:
                if act[0] == 'liq':
                    if s.pos != 0: s._fill(-s.pos, o, j, act[1])
                    s.reset()
                elif act[0] == 'trim':
                    if s.pos != 0 and s.stop is not None and np.sign(act[1]) == -np.sign(s.pos) and abs(act[1]) < abs(s.pos):
                        s._fill(act[1], o, j, 'trim'); s.open_qty = abs(s.pos); s.stop[0] = -s.pos
                elif act[0] == 'add':
                    if s.pos != 0 and s.stop is not None and np.sign(act[1]) == np.sign(s.pos):
                        s._fill(act[1], o, j, 'add'); s.open_qty = abs(s.pos); s.stop[0] = -s.pos; s.adds += 1
                else:
                    _, q, sp, tag, ramt, sync = act
                    s._pending_risk = ramt
                    s._fill(q, o, j, tag)
                    if (s.p['sync_bug'] and sync) or s.p['no_brackets']:
                        s.stop_price = sp
                        continue
                    s.efp = o; s.dir = 1 if q > 0 else -1; s.open_qty = abs(q); s.stop_price = sp
                    s.stop = None; s.tps = []
                    s.place_brackets(q, sp)
                    s.hh = o; s.entry_i = None; s.tp1_done = False
            s.pending = []
        if s.stop is not None:
            sq, spx = s.stop
            hit = (l <= spx) if sq < 0 else (h >= spx)
            if hit:
                px = min(o, spx) if sq < 0 else max(o, spx)
                win = (px - s.efp) * s.dir > 0
                s._fill(sq, px, j, 'stop')
                if s.p['dynamic_risk']: s.ctx.dyn.rec(False)
                if not s.tp1_done: s.cool_until = s.S_i + s.p['reentry_cooldown']
                s.reset()
        if s.tps:
            for k, (tq, tpx, rr) in enumerate(list(s.tps)):
                hit = (h >= tpx) if tq < 0 else (l <= tpx)
                if hit:
                    s._fill(tq, tpx, j, 'tp')
                    s.open_qty = max(0.0, s.open_qty - abs(tq))
                    s.tps = [x for x in s.tps if x[1] != tpx or x[0] != tq]
                    s.tp1_done = True
                    if not s.tps and not any(rr2 is None for _, rr2 in s.p['tp']) or s.open_qty <= 1e-12:
                        if s.p['dynamic_risk']: s.ctx.dyn.rec(True)
                        s.reset()
                    else:
                        npx = s.stop_price
                        if s.p['be_after_tp1']: npx = s.efp
                        s.stop_price = npx
                        s.stop = [-s.dir * s.open_qty, npx]
        nv = s.cash + s.pos * c
        s.ctx.eq += nv - s.val; s.val = nv
        s.gross = abs(s.pos) * c
        i = S.end_to_i.get(j)
        if i is not None:
            s.S_i = i
            s.on_4h(i, j)

    S_i = 0

    # ---------- regime (ported) ----------
    def regime_score(s, i):
        S = s.S
        lo = max(0, i - 20); bars = slice(lo, i + 1)
        H, L, O, C = S.H4[bars], S.L4[bars], S.O4[bars], S.C4[bars]
        n = len(H); atr = S.atr[i]
        s.atr_hist.append(atr)
        cl = lambda x: max(0.0, min(1.0, float(x)))
        tot = np.abs(np.diff(C)).sum(); eff = abs(C[-1] - C[0]) / tot if tot > 1e-12 else 0.0
        comp = cl(1.0 - (H.max() - L.min()) / max(atr * math.sqrt(n), 1e-12))
        range_score = cl(0.65 * (1 - eff) + 0.35 * comp)
        rng = H - L; ok = rng > 1e-12
        uw = H - np.maximum(O, C); lw = np.minimum(O, C) - L; body = np.abs(C - O)
        wr = (uw + lw)[ok] / rng[ok]; wb = (uw + lw)[ok] / np.maximum(body[ok], 1e-12); wbs = wb / (1 + wb)
        wick = cl(np.mean(0.6 * np.clip(wr, 0, 1) + 0.4 * np.clip(wbs, 0, 1))) if ok.any() else 0.5

        def mono(v, d):
            if len(v) < 3: return 0.5
            dv = np.diff(v); return float(((dv > 0) if d > 0 else (dv < 0)).mean())
        hs, ls = list(s.ph), list(s.pl)
        struct = cl(max(0.5 * mono(hs, 1) + 0.5 * mono(ls, 1), 0.5 * mono(hs, -1) + 0.5 * mono(ls, -1)))
        if len(s.atr_hist) < 8: vol = 0.5
        else:
            a = list(s.atr_hist); rv = list(rng[-min(n, 10):])
            sl_, ll_ = min(5, len(a)), min(15, len(a))
            a_s, a_l = sum(a[-sl_:]) / sl_, sum(a[-ll_:]) / ll_
            r_s = sum(rv[-sl_:]) / min(sl_, len(rv)); r_l = sum(rv) / len(rv)
            vol = cl(0.4 * cl((a_s / max(a_l, 1e-12) - 1) * 2) + 0.3 * cl((r_s / max(r_l, 1e-12) - 1) * 2) + 0.3 * cl((a[-1] / max(a[-2], 1e-12) - 1) * 2))
        base = 0.42 * struct + 0.30 * vol + 0.16 * (1 - range_score) + 0.12 * (1 - wick)
        bonus = (4.0 if (vol >= 0.55 and struct >= 0.45) else 0) + (4.0 if (range_score >= 0.55 and vol >= 0.50) else 0) + (2.0 if struct >= 0.65 else 0)
        score = min(100.0, max(0.0, base * 100 + bonus))
        return range_score, struct, vol, score

    # ---------- signal ----------
    def on_4h(s, i, j):
        S, p = s.S, s.p
        k = p['swing']
        if i < 2 * k or np.isnan(S.atr[i]): return
        ch, cl_, cc, pc = S.H4[i], S.L4[i], S.C4[i], S.C4[i - 1]
        if S.piv[k][0][i]: s.last_high = S.H4[i - k]; s.ph.append(S.H4[i - k])
        if S.piv[k][1][i]: s.last_low = S.L4[i - k]; s.pl.append(S.L4[i - k])
        both = s.last_high is not None and s.last_low is not None
        bull = both and pc <= s.last_high and cc > s.last_high
        bear = both and pc >= s.last_low and cc < s.last_low
        if p['min_break_atr'] is not None and (ch - cl_) < p['min_break_atr'] * S.atr[i]: bull = bear = False
        if bull: s.trend, s.il, s.ih, s.zone = 1, s.last_low, ch, True
        elif bear: s.trend, s.ih, s.il, s.zone = -1, s.last_high, cl_, True
        if s.trend == 1 and s.zone and s.ih is not None: s.ih = max(s.ih, ch)
        elif s.trend == -1 and s.zone and s.il is not None: s.il = min(s.il, cl_)
        if s.ih is not None and s.il is not None:
            d = s.ih - s.il
            if d > 0:
                s.bzt = s.ih - d * p['fib_start']; s.bzb = s.ih - d * p['fib_end']
                s.rzb = s.il + d * p['fib_start']; s.rzt = s.il + d * p['fib_end']
        allow = True
        if p['regime']:
            rs, st, vo, sc = s.regime_score(i)
            th = p['regime_threshold']
            allow = sc >= th or ((st >= 0.45 and vo >= 0.50 and rs <= 0.80) and sc >= th - 8)
        if S.t[j] < s.warm_t or j + 1 >= len(S.t): return
        atr = S.atr[i]
        # trailing / time stop management on open position
        if s.pos != 0 and s.dir != 0 and s.stop is not None and s.efp is not None:
            if s.entry_i is None: s.entry_i = i
            if p['trail_atr'] is not None:
                s.hh = max(s.hh, ch) if s.dir == 1 else min(s.hh, cl_)
                prog = (s.hh - s.efp) * s.dir / s.init_r
                if p['trail_start_r'] is None or prog >= p['trail_start_r']:
                    ns = s.hh - s.dir * p['trail_atr'] * atr
                    if (ns - s.stop[1]) * s.dir > 0: s.stop[1] = ns; s.stop_price = ns
            if p['time_stop'] is not None and i - s.entry_i >= p['time_stop']:
                prog = (cc - s.efp) * s.dir / s.init_r
                if prog < p['time_stop_r']:
                    s.pending.append(('liq', 'time')); return
        if s.pos != 0 and s.stop is not None and s.efp is not None and not s.pending:
            dd_ = 1 if s.pos > 0 else -1
            if s.atr0 is None: s.atr0 = atr; s.q0 = abs(s.pos); s.best = 0.0
            tgt = abs(s.pos)
            if p['vol_trim'] is not None and atr > (1 + p['vol_trim']) * s.atr0: tgt = min(tgt, s.q0 * s.atr0 / atr)
            if p['w_cap'] is not None: tgt = min(tgt, p['w_cap'] * s.ctx.eq / cc)
            if tgt < abs(s.pos) * 0.98: s.pending.append(('trim', -dd_ * (abs(s.pos) - tgt)))
            if p['giveback'] is not None and s.cur_trade is not None and s.cur_trade['risk_amt']:
                pr = (s.cash + s.pos * cc - s.cur_trade['cash0']) / s.cur_trade['risk_amt']
                s.bestp = max(s.bestp, pr)
                if s.bestp - pr >= p['giveback']:
                    s.pending = [('liq', 'giveback')]; s.bestp = -1e9; return
            if p['ratchet'] is not None:
                s.best = max(s.best, (cc - s.efp) * dd_ / s.init_r)
                if s.best >= p['ratchet']:
                    ns = s.efp + dd_ * 0.5 * s.best * s.init_r
                    if (ns - s.stop[1]) * dd_ > 0 and (cc - ns) * dd_ > 0: s.stop[1] = ns; s.stop_price = ns
        if (p['pyramid'] or p['struct_trail'] or (p['trail_coin'] and S.crypto)) and s.pos != 0 and s.stop is not None and s.efp is not None and ((bull and s.pos > 0) or (bear and s.pos < 0)):
            dd_ = 1 if s.pos > 0 else -1
            ns = (s.last_low - atr * p['sl_atr']) if dd_ == 1 else (s.last_high + atr * p['sl_atr'])
            if (ns - s.stop[1]) * dd_ > 0 and (cc - ns) * dd_ > 0: s.stop[1] = ns; s.stop_price = ns
            if p['pyramid'] and s.adds + sum(1 for a in s.pending if a[0] == 'add') < p['pyramid'] and (cc - s.efp) * dd_ / s.init_r >= 1.0:
                dist = (cc - s.stop[1]) * dd_
                if dist > 0:
                    eq_ = s.ctx.eq if p['compound'] else 1.0
                    s.pending.append(('add', dd_ * 0.5 * eq_ * s.ctx.risk_frac() / dist))
        invested = s.pos != 0; is_long = s.pos > 0; is_short = s.pos < 0
        if p['fvg']:
            if s.fv is not None and s.fv[2] != s.trend: s.fv = None
            newfv = None
            if s.trend == 1 and cl_ > S.H4[i - 2]: newfv = (S.H4[i - 2], cl_, 1)
            elif s.trend == -1 and ch < S.L4[i - 2]: newfv = (ch, S.L4[i - 2], -1)
        zl = p['zone_entries'] and (p['zone_coin'] or not S.crypto)
        long_entry = (zl and s.trend == 1 and s.zone and s.bzt is not None and cl_ <= s.bzt and cc > s.bzb and not invested)
        short_entry = (zl and s.trend == -1 and s.zone and s.rzb is not None and ch >= s.rzb and cc < s.rzt and not invested)
        long_fail = s.trend == 1 and s.bzb is not None and cc < s.bzb
        short_fail = s.trend == -1 and s.rzt is not None and cc > s.rzt
        if long_fail:
            if is_long and p['choch_exit']:
                s.pending.append(('liq', 'choch')); invested = False; is_short = False
            s.trend, s.zone = -1, False
            sl = ch + atr * p['sl_atr']
            if allow and p['choch_reverse']: s.enter(-1, sl, sl - cc, cc, i, 'choch', invested)
        elif short_fail:
            if is_short and p['choch_exit']:
                s.pending.append(('liq', 'choch')); invested = False; is_long = False
            s.trend, s.zone = 1, False
            sl = cl_ - atr * p['sl_atr']
            if allow and p['choch_reverse']: s.enter(1, sl, cc - sl, cc, i, 'choch', invested)
        elif long_entry and allow and i >= s.cool_until:
            sl = s.bzb - atr * p['sl_atr']
            s.enter(1, sl, cc - sl, cc, i, 'zone', False)
        elif short_entry and allow and i >= s.cool_until:
            sl = s.rzt + atr * p['sl_atr']
            s.enter(-1, sl, sl - cc, cc, i, 'zone', False)
        elif p['fvg'] and s.fv is not None and not invested and allow and ((s.fv[2] == 1 and s.trend == 1 and cl_ <= s.fv[1] and cc > s.fv[0]) or (s.fv[2] == -1 and s.trend == -1 and ch >= s.fv[0] and cc < s.fv[1])):
            if s.fv[2] == 1: sl = s.fv[0] - atr * p['sl_atr']; s.enter(1, sl, cc - sl, cc, i, 'fvg', False)
            else: sl = s.fv[1] + atr * p['sl_atr']; s.enter(-1, sl, sl - cc, cc, i, 'fvg', False)
            s.fv = None
        elif p['bos_entry'] and not invested and allow and (bull or bear):
            if bull: sl = cl_ - atr * p['sl_atr']; s.enter(1, sl, cc - sl, cc, i, 'bos', False)
            else: sl = ch + atr * p['sl_atr']; s.enter(-1, sl, sl - cc, cc, i, 'bos', False)
        elif p['sweep_entry'] and not invested and allow and both:
            if cl_ < s.last_low and cc > s.last_low: sl = cl_ - atr * p['sl_atr']; s.enter(1, sl, cc - sl, cc, i, 'sweep', False)
            elif ch > s.last_high and cc < s.last_high: sl = ch + atr * p['sl_atr']; s.enter(-1, sl, sl - cc, cc, i, 'sweep', False)
        if p['fvg'] and newfv is not None: s.fv = newfv

    def enter(s, d, sl, risk_dist, ref, i, tag, invested):
        p = s.p
        if risk_dist <= 0: return
        if d == 1 and not p['allow_long']: return
        if d == -1 and (not p['allow_short'] or (s.S.crypto and not p['coin_short'])): return
        if invested and not p['faithful_adds']: return
        m = 1.0
        g = s.gl if d == 1 else s.gs
        if g is not None:
            m = g[i]
            if not (m > 0): return
        if p['max_open'] is not None and not invested and s.ctx.n_open() >= p['max_open']: return
        eq = s.ctx.eq if p['compound'] else 1.0
        ramt = eq * s.ctx.risk_frac() * m
        if p['cluster']:
            ramt /= 1 + sum(1 for st in s.ctx.states if st is not s and st.pos * d > 0 and st.S.cluster == s.S.cluster)
        if ramt <= 0: return
        q = ramt / risk_dist
        if p['max_notional'] is not None: q = min(q, p['max_notional'] * eq / ref)
        if p['margin_cap']:
            free = s.ctx.eq - sum(st.gross / st.S.lev for st in s.ctx.states)
            if free <= 0: return
            q = min(q, 0.9 * free / ref)
        s.pending.append(('mkt', d * q, sl, tag, ramt, bool(s.S.sync4[i])))


def run(names, prm=None, start='2020-10-25', end=None, syms=None):
    p = dict(DEF); p.update(prm or {})
    ctx = Ctx(p)
    syms = syms or {n: Sym(n, start, end) for n in names}
    states = [State(syms[n], p, ctx) for n in names]
    ctx.states = states
    # merged timeline
    ev = np.concatenate([np.c_[S.S.t, np.full(len(S.S.t), k), np.arange(len(S.S.t))] for k, S in enumerate(states)])
    ev = ev[np.lexsort((ev[:, 1], ev[:, 0]))]
    times = []; eqs = []; gross = []; expo = []
    last_t = None
    day_ns = 86400 * 10**9
    ann = 365 if any(st.S.crypto for st in states) else 252
    for t, k, j in ev:
        if last_t is not None and t // day_ns != last_t // day_ns:
            times.append(last_t); eqs.append(ctx.eq); gross.append(sum(st.gross for st in states) / ctx.eq); expo.append([st.gross * np.sign(st.pos) / ctx.eq for st in states])
            if ctx.eq > ctx.peak: ctx.peak = ctx.eq
            if p['year_lock'] is not None:
                if pd.Timestamp(t).year != pd.Timestamp(last_t).year: ctx.y0 = ctx.eq
                ctx.lock = 0.5 if ctx.eq / ctx.y0 - 1 >= p['year_lock'] else 1.0
            if p['rel_dial']:
                ctx.deq.append(ctx.eq)
                if len(ctx.deq) >= 22:
                    a_ = np.array(ctx.deq[-22:]); rv = np.std(np.diff(a_) / a_[:-1], ddof=1); ctx.rvs.append(rv)
                    if len(ctx.rvs) >= 60 and rv > 0: ctx.risk_mult = float(np.clip(np.median(ctx.rvs[-ann:]) / rv, 0.5, 1.5))
            if p['risk_dial']:
                ctx.deq.append(ctx.eq)
                if len(ctx.deq) >= 22:
                    a_ = np.array(ctx.deq[-22:]); rv = np.std(np.diff(a_) / a_[:-1], ddof=1) * np.sqrt(ann)
                    ctx.risk_mult = float(np.clip(p['risk_dial'] / rv, 0.5, 1.5)) if rv > 0 else 1.5
        states[k].on_hour(j)
        last_t = t
    times.append(last_t); eqs.append(ctx.eq); gross.append(sum(st.gross for st in states) / ctx.eq); expo.append([st.gross * np.sign(st.pos) / ctx.eq for st in states])
    eq = pd.Series(eqs, index=pd.to_datetime(np.array(times) // day_ns * day_ns, utc=True))
    tr = pd.DataFrame([t for st in states for t in st.trades])
    opn = [dict(st.cur_trade, sym=st.S.name) for st in states if st.cur_trade]
    return dict(eq=eq, expo=pd.DataFrame(expo, index=eq.index, columns=names), trades=tr, gross=pd.Series(gross, index=eq.index), open=opn, states=states)


def stats(eq, a=None, b=None):
    if a: eq = eq[eq.index >= pd.Timestamp(a, tz='UTC')]
    if b: eq = eq[eq.index < pd.Timestamp(b, tz='UTC')]
    r = eq.pct_change().dropna()
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1
    sh = r.mean() / r.std() * np.sqrt(365) if r.std() > 0 else 0
    dd = (eq / eq.cummax() - 1).min()
    return dict(cagr=cagr, sharpe=sh, maxdd=dd, calmar=cagr / abs(dd) if dd < 0 else np.nan)


def fmt(st):
    return f"CAGR {st['cagr']*100:6.1f}%  Sh {st['sharpe']:5.2f}  DD {st['maxdd']*100:6.1f}%  Cal {st['calmar']:5.2f}"


def add_feats(syms):
    spy = pd.read_parquet('/mnt/user-data/uploads/.primordial_cache/yfinance_SPY_1d_2004-01-01_2026-11-01.parquet')
    c = spy['close'] if 'close' in spy else spy['Close']
    c.index = pd.to_datetime(c.index).tz_localize('UTC') if c.index.tz is None else c.index.tz_convert('UTC')
    vol = c.pct_change().rolling(21).std(); me = vol.resample('ME').last(); r12 = c.resample('ME').last().pct_change(12)
    pct = me.rolling(60).apply(lambda x: (x[:-1] <= x[-1]).mean() if len(x) > 1 else np.nan, raw=True)
    reg = pd.Series(1.0, index=me.index); reg[(pct <= 0.2) & (r12 > 0)] = 1.43; reg[(pct >= 0.8) | (r12 < 0)] = 0.5
    reg_d = reg.resample('1D').ffill()
    btc = pd.read_pickle(D + 'BTCUSD_1h.pkl')['close'].resample('1D').last().dropna(); btc.index = btc.index.as_unit('ns')
    btc_up = (btc > btc.rolling(50).mean()).astype(float)
    for n, S in syms.items():
        d = S.daily
        for w in (50, 150):
            up = (d > d.rolling(w).mean()).astype(float); up[d.rolling(w).mean().isna()] = np.nan
            a = S.daily_feat_to_4h(up)
            S.feat[f'up{w}'] = np.where(np.isnan(a), 1.0, a); S.feat[f'dn{w}'] = np.where(np.isnan(a), 1.0, 1 - a)
        if S.crypto:
            a = btc_up.shift(1).reindex(S.t4.normalize(), method='ffill').values
            S.feat['coin_up'] = np.where(np.isnan(a), 1.0, a); S.feat['coin_dn'] = np.where(np.isnan(a), 1.0, 1 - a)
            S.feat['regime'] = np.ones(S.n4)
        else:
            S.feat['coin_up'] = np.ones(S.n4); S.feat['coin_dn'] = np.ones(S.n4)
            a = reg_d.shift(1).reindex(S.t4.normalize(), method='ffill').values
            S.feat['regime'] = np.where(np.isnan(a), 1.0, a)
    return reg
