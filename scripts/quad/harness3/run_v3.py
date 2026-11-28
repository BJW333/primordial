import sys, time, pickle, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/quad/harness3"); sys.path.insert(0, "/home/claude/quad")
import importlib.util, pandas as pd, numpy as np
import engine as E
spec = importlib.util.spec_from_file_location("v3", "/home/claude/quad/quad_ensemble_v3.py"); v3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v3)
def go(label, cash=10_000, start=(2020, 1, 1), end=(2026, 12, 31), midnight=False, attrs=None, **kw):
    cls = type("A", (v3.Tetrad,), dict(kw)); a = cls(); a.END_AT_MIDNIGHT = midnight
    for k, v in (attrs or {}).items(): setattr(a, k, v)
    orig = a.initialize
    def init():
        orig(); a.set_cash(cash); a.set_start_date(*start); a.set_end_date(*end)
    a.initialize = init
    t0 = time.time(); e = a.run(); s = E.stats(e, label); s["yrs"] = str(E.years(e)); s["changes"] = a._trade_count; s["orders"] = a.orders; s["fees$"] = round(a.fees); s["secs"] = round(time.time() - t0)
    return e, s, a
if __name__ == "__main__":
    which = sys.argv[1]; rows = []
    cfg = dict(default=dict(label="v3 as shipped (SIZE 0.35 + REGIME + throttle), $10k"), plain=dict(label="v3, SIZE 1.0, dials off, $10k", SIZE=1.0, USE_REGIME=False, USE_THROTTLE=False, PARK=None),
               big=dict(label="v3 as shipped, $100k", cash=100_000), old=dict(label="v3 as shipped, 2013-2019", start=(2013, 1, 1), end=(2019, 12, 31)))[which]
    e, s, a = go(**cfg); rows.append(s)
    pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 120)
    print("\n".join(a.logs[:7])); print("..."); print("\n".join(a.logs[-3:])); print(pd.DataFrame(rows).set_index("label").round(2).to_string())
    pickle.dump(dict(e=e, order_log=a.order_log, logs=a.logs, fees=a.fees), open(f"/home/claude/quad/out/v3_{which}.pkl", "wb"))
