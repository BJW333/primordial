import sys, pickle, warnings; warnings.filterwarnings("ignore"); sys.argv=["x","none"]
import run_v2 as R
e, s, a = R.go("default")
pickle.dump(dict(e=e, order_log=a.order_log, logs=a.logs, fees=a.fees), open("/home/claude/quad/out/v2_default_full.pkl", "wb")); print("done", s["cagr"], s["maxdd"], len(a.order_log))
