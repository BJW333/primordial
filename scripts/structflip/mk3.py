src=open('engine.py').read()
def rep(a,b,cnt=1):
    global src
    assert src.count(a)==cnt,(a,src.count(a)); src=src.replace(a,b)
# --- Sym: timeframe option
rep("    def __init__(s, name, start=None, end=None):\n        h = pd.read_pickle","    def __init__(s, name, start=None, end=None, tf='4h'):\n        h = pd.read_pickle")
rep("        if s.crypto:\n            grp = s.t // (4 * 3600 * 10**9)\n        else:",
    "        if tf == 'D':\n            grp = (s.t // (86400 * 10**9)) if s.crypto else np.asarray(h.index.tz_convert('America/New_York').normalize().values.astype(np.int64) // 10**9)\n        elif s.crypto:\n            grp = s.t // (4 * 3600 * 10**9)\n        else:")
rep("        s.sync4 = np.ones(len(b), bool) if s.crypto else (b.index.values % 2 == 0)","        s.sync4 = np.ones(len(b), bool) if (s.crypto or tf == 'D') else (b.index.values % 2 == 0)")
rep("        for k in (6, 8, 10, 12, 14):","        for k in (5, 6, 8, 10, 12, 14):")
rep("        s.daily = dc\n","        s.daily = dc\n        s.cluster = 'coin' if s.crypto else ('stock' if name in STOCKS else name)\n")
rep("class Sym:","STOCKS = {'SPY','QQQ','AAPL','DIA','IWM','EEM','EFA','SMH','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY'}\n\n\nclass Sym:")
# --- params
rep("    margin_cap=False, no_brackets=False, stop_mult=1.0, max_notional=None,\n",
    "    margin_cap=False, no_brackets=False, stop_mult=1.0, max_notional=None,\n    coin_short=True, zone_entries=True, bos_entry=False, min_break_atr=None, sweep_entry=False,\n    pyramid=0, struct_trail=False, risk_dial=None, cluster=False,\n")
# --- ctx
rep("s.dyn = DynRisk(prm['risk']); s.states = []","s.dyn = DynRisk(prm['risk']); s.states = []; s.risk_mult = 1.0; s.deq = []")
rep("            r *= locals().get('r_m', 1.0)\n        return r","            r *= locals().get('r_m', 1.0)\n        return r * s.risk_mult")
# --- state init
rep("        s.gross = 0.0\n\n    # ---------- fills","        s.gross = 0.0; s.adds = 0\n\n    # ---------- fills")
rep("        s.hh = None; s.entry_i = None; s.tp1_done = False\n\n    def place_brackets","        s.hh = None; s.entry_i = None; s.tp1_done = False; s.adds = 0\n\n    def place_brackets")
# --- pending add
rep("                if act[0] == 'liq':\n                    if s.pos != 0: s._fill(-s.pos, o, j, act[1])\n                    s.reset()\n                else:",
    "                if act[0] == 'liq':\n                    if s.pos != 0: s._fill(-s.pos, o, j, act[1])\n                    s.reset()\n                elif act[0] == 'add':\n                    if s.pos != 0 and s.stop is not None and np.sign(act[1]) == np.sign(s.pos):\n                        s._fill(act[1], o, j, 'add'); s.open_qty = abs(s.pos); s.stop[0] = -s.pos; s.adds += 1\n                else:")
# --- BOS filter
rep("        bull = both and pc <= s.last_high and cc > s.last_high\n        bear = both and pc >= s.last_low and cc < s.last_low\n",
    "        bull = both and pc <= s.last_high and cc > s.last_high\n        bear = both and pc >= s.last_low and cc < s.last_low\n        if p['min_break_atr'] is not None and (ch - cl_) < p['min_break_atr'] * S.atr[i]: bull = bear = False\n")
# --- pyramid / structure trail (before entries, after trailing block)
rep("        invested = s.pos != 0; is_long = s.pos > 0; is_short = s.pos < 0\n",
    "        if (p['pyramid'] or p['struct_trail']) and s.pos != 0 and s.stop is not None and s.efp is not None and ((bull and s.pos > 0) or (bear and s.pos < 0)):\n"
    "            dd_ = 1 if s.pos > 0 else -1\n"
    "            ns = (s.last_low - atr * p['sl_atr']) if dd_ == 1 else (s.last_high + atr * p['sl_atr'])\n"
    "            if (ns - s.stop[1]) * dd_ > 0 and (cc - ns) * dd_ > 0: s.stop[1] = ns; s.stop_price = ns\n"
    "            if p['pyramid'] and s.adds + sum(1 for a in s.pending if a[0] == 'add') < p['pyramid'] and (cc - s.efp) * dd_ / s.init_r >= 1.0:\n"
    "                dist = (cc - s.stop[1]) * dd_\n"
    "                if dist > 0:\n"
    "                    eq_ = s.ctx.eq if p['compound'] else 1.0\n"
    "                    s.pending.append(('add', dd_ * 0.5 * eq_ * s.ctx.risk_frac() / dist))\n"
    "        invested = s.pos != 0; is_long = s.pos > 0; is_short = s.pos < 0\n")
# --- entries
rep("        long_entry = (s.trend == 1 and s.zone and","        zl = p['zone_entries']\n        long_entry = (zl and s.trend == 1 and s.zone and")
rep("        short_entry = (s.trend == -1 and s.zone and","        short_entry = (zl and s.trend == -1 and s.zone and")
rep("        elif short_entry and allow and i >= s.cool_until:\n            sl = s.rzt + atr * p['sl_atr']\n            s.enter(-1, sl, sl - cc, cc, i, 'zone', False)\n",
    "        elif short_entry and allow and i >= s.cool_until:\n            sl = s.rzt + atr * p['sl_atr']\n            s.enter(-1, sl, sl - cc, cc, i, 'zone', False)\n"
    "        elif p['bos_entry'] and not invested and allow and (bull or bear):\n"
    "            if bull: sl = cl_ - atr * p['sl_atr']; s.enter(1, sl, cc - sl, cc, i, 'bos', False)\n"
    "            else: sl = ch + atr * p['sl_atr']; s.enter(-1, sl, sl - cc, cc, i, 'bos', False)\n"
    "        elif p['sweep_entry'] and not invested and allow and both:\n"
    "            if cl_ < s.last_low and cc > s.last_low: sl = cl_ - atr * p['sl_atr']; s.enter(1, sl, cc - sl, cc, i, 'sweep', False)\n"
    "            elif ch > s.last_high and cc < s.last_high: sl = ch + atr * p['sl_atr']; s.enter(-1, sl, sl - cc, cc, i, 'sweep', False)\n")
# --- enter: coin shorts, cluster
rep("        if d == -1 and not p['allow_short']: return\n","        if d == -1 and (not p['allow_short'] or (s.S.crypto and not p['coin_short'])): return\n")
rep("        ramt = eq * s.ctx.risk_frac() * m\n","        ramt = eq * s.ctx.risk_frac() * m\n        if p['cluster']:\n            ramt /= 1 + sum(1 for st in s.ctx.states if st is not s and st.pos * d > 0 and st.S.cluster == s.S.cluster)\n")
# --- run: risk dial
rep("            if ctx.eq > ctx.peak: ctx.peak = ctx.eq\n","            if ctx.eq > ctx.peak: ctx.peak = ctx.eq\n            if p['risk_dial']:\n                ctx.deq.append(ctx.eq)\n                if len(ctx.deq) >= 22:\n                    a_ = np.array(ctx.deq[-22:]); rv = np.std(np.diff(a_) / a_[:-1], ddof=1) * np.sqrt(ann)\n                    ctx.risk_mult = float(np.clip(p['risk_dial'] / rv, 0.5, 1.5)) if rv > 0 else 1.5\n")
rep("    last_t = None\n    day_ns = 86400 * 10**9\n","    last_t = None\n    day_ns = 86400 * 10**9\n    ann = 365 if any(st.S.crypto for st in states) else 252\n")
open('engine3.py','w').write(src); print('ok')
