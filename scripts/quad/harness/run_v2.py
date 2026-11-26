import sys, time, pickle, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/quad/harness"); sys.path.insert(0, "/home/claude/quad")
import importlib.util, pandas as pd, numpy as np
import engine as E
spec = importlib.util.spec_from_file_location("v2", "/home/claude/quad/quad_ensemble_v2.py"); v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)
def go(label, cash=10_000, start=(2020,1,1), end=(2026,12,31), midnight=False, **kw):
    cls = type("A", (v2.QuadEnsembleV2,), dict(kw)); a = cls(); a.END_AT_MIDNIGHT = midnight
    orig = a.initialize
    def init():
        orig(); a.set_cash(cash); a.set_start_date(*start); a.set_end_date(*end)
    a.initialize = init
    t0 = time.time(); e = a.run(); s = E.stats(e, label); s["yrs"] = str(E.years(e)); s["changes"] = a._trade_count; s["orders"] = a.orders; s["fees$"] = round(a.fees); s["secs"] = round(time.time() - t0)
    return e, s, a
if __name__ == "__main__":
    which = sys.argv[1]; rows = []; out = {}
    if which == "plain":      # v2 with overlays off and full size = v1 as intended
        e, s, a = go("v2 file, SIZE 1.0, overlays off, $10k whole shares, IB fees", SIZE=1.0, USE_REGIME=False, USE_THROTTLE=False, PARK=None); rows.append(s); out["plain"] = e
    if which == "default":
        e, s, a = go("v2 file as shipped (SIZE 0.35 + REGIME + throttle), $10k", ); rows.append(s); out["default"] = e; print("\n".join(a.logs[-4:]))
    if which == "full":
        e, s, a = go("v2 file, SIZE 1.0 + REGIME + throttle, $10k", SIZE=1.0); rows.append(s); out["full"] = e
    if which == "old":
        e, s, a = go("v2 file as shipped, 2013-2019", start=(2013,1,1), end=(2019,12,31)); rows.append(s); out["old"] = e
    if which == "big":
        e, s, a = go("v2 as shipped, $100k", cash=100_000); rows.append(s); out["big"] = e
    if which == "midnight":
        e, s, a = go("v2 as shipped, bars stamped at midnight, 2024-2026", start=(2024,1,1), midnight=True); rows.append(s); out["mid"] = e
        e, s, a = go("v2 as shipped, bars stamped at 16:00, 2024-2026", start=(2024,1,1)); rows.append(s); out["mid16"] = e
    pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 120)
    print(pd.DataFrame(rows).set_index("label").round(2).to_string())
    pickle.dump(out, open(f"/home/claude/quad/out/v2_{which}.pkl", "wb"))
