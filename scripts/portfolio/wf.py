import pandas as pd, numpy as np, itertools as it
from perm import metr
D = pd.read_pickle('permdata.pkl'); R, idx, A, rfv = D['R'], D['idx'], D['assets'], D['rfv']
px = pd.read_pickle('px15.pkl'); S = pd.read_pickle('sleeves.pkl')
# monthly prices for trend filter (ETFs only, from 2013)
mp = px[[a for a in A if a in px]].resample('ME').last()
ix = {a:i for i,a in enumerate(A)}
T = len(idx)
def run(wfun):
    W = np.zeros((T, len(A)))
    for t in range(T):
        W[t] = wfun(t)
    return (W*R).sum(1), W
def eqw(names): 
    w=np.zeros(len(A)); 
    for n in names: w[ix[n]]=1/len(names)
    return w
def trend(names, months=10):
    def f(t):
        d = idx[t-1] if t>0 else idx[0] - pd.offsets.MonthEnd(1)   # signal at prior month-end
        keep=[]
        for n in names:
            s = mp[n].loc[:d].dropna()
            if len(s)>=months and s.iloc[-1] > s.iloc[-months:].mean(): keep.append(n)
        w = np.zeros(len(A)); 
        for n in keep: w[ix[n]] = 1/len(names)          # unfilled slots -> cash (0 return ~ BIL)
        return w
    return f
def invvol(names, look=12):
    def f(t):
        if t < 3: return eqw(names)
        x = R[max(0,t-look):t, [ix[n] for n in names]]
        iv = 1/np.maximum(x.std(0),1e-4); w=np.zeros(len(A)); w[[ix[n] for n in names]] = iv/iv.sum(); return w
    return f
def wf_maxsharpe(names, look=36):
    G = [np.array(c)/10 for c in it.product(range(0,11), repeat=len(names)) if sum(c)==10]
    G = np.array(G); cols=[ix[n] for n in names]
    def f(t):
        if t < 12: return eqw(names)
        x = R[max(0,t-look):t][:,cols] @ G.T
        sh = x.mean(0)/x.std(0); w=np.zeros(len(A)); w[cols]=G[sh.argmax()]; return w
    return f
cands = {
 'SPY (benchmark)':                         lambda t: eqw(['SPY']),
 'Equal: SPY/QQQ/DGRO/GLD':                 lambda t: eqw(['SPY','QQQ','DGRO','GLD']),
 'Equal: Mom15/DGRO/GLD':                   lambda t: eqw(['Mom15','DGRO','GLD']),
 'Equal: Mom15/SPY/SCHD/GLD':               lambda t: eqw(['Mom15','SPY','SCHD','GLD']),
 'Inverse-vol: SPY/QQQ/SCHD/GLD/IEF':       invvol(['SPY','QQQ','SCHD','GLD','IEF']),
 'Inverse-vol: Mom15/DGRO/USMV/GLD/IEF':    invvol(['Mom15','DGRO','USMV','GLD','IEF']),
 'Trend 10mo: SPY/EFA/GLD/IEF/VNQ':         trend(['SPY','EFA','GLD','IEF','VNQ']),
 'Trend 10mo: SPY/QQQ/DGRO/GLD/IEF':        trend(['SPY','QQQ','DGRO','GLD','IEF']),
 'Walk-fwd max-Sharpe: SPY/QQQ/DGRO/GLD/IEF': wf_maxsharpe(['SPY','QQQ','DGRO','GLD','IEF']),
}
ALL=np.ones(T,bool); OOS = idx > '2021-12-31'
rows, yrs = {}, {}
for n,f in cands.items():
    p,_ = run(f); a = {k:v[0] for k,v in metr(p[:,None],ALL).items()}; o = {k:v[0] for k,v in metr(p[:,None],OOS).items()}
    rows[n] = dict(CAGR=a['CAGR'],Vol=a['Vol'],Sharpe=a['Sharpe'],Sortino=a['Sortino'],MaxDD=a['MaxDD'],Calmar=a['Calmar'],
                   OOS_CAGR=o['CAGR'],OOS_Sharpe=o['Sharpe'])
    yrs[n] = pd.Series(p,idx).add(1).groupby(idx.year).prod().sub(1)
res = pd.DataFrame(rows).T.sort_values('Sharpe',ascending=False)
pd.set_option('display.width',250); print(res.round(2).to_string())
Y = pd.DataFrame(yrs); print((Y*100).round(1).to_string())
res.to_csv('wf_results.csv'); Y.to_csv('wf_yearly.csv')
