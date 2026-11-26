import json
from r3lib import *
import r3lib, engine3
U7=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
uni=json.load(open(D+'cb/universe.json'))
G1=[p.replace('-USD','USD') for p in uni['old'] if p not in('BTC-USD','ETH-USD')]
G2=['SOLUSD','ADAUSD','DOGEUSD','AVAXUSD','DOTUSD']
G3=['TLT','LQD','HYG','UUP']; G4=['EEM','EFA']; G5=['DIA','IWM']; G6=['XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY','SMH']
G7=json.load(open(D+'stocks59.json'))
engine3.CRYPTO.update(G1+G2); engine3.STOCKS.update(G7)
B=pickle.load(open(D+'builds.pkl','rb')); GUESS=B['GUESS']; G=dict(GUESS,allow_short=False)
ALL=U7+G1+G2+G3+G4+G5+G6+G7
def load(names,start='2020-10-25',end=None):
    sy={n:Sym(n,start,end) for n in names}; add_feats(sy); return sy
def klass(S):
    if S.crypto: return 'coin'
    if S.name in('GLD','SLV'): return 'metal'
    if S.name in G3: return 'bond'
    if S.name in G4: return 'intl'
    return 'usstock'
def st(eq,a,b=None):
    s=stats(eq,a,b); return s
def trio(eq,a='2021-01-01',mid='2024-01-01',end=None):
    return dict(F=stats(eq,a,end),H1=stats(eq,a,mid),H2=stats(eq,mid,end))
def row(lab,t,base=None,extra=''):
    c=lambda k:f"{t[k]['cagr']*100:5.1f}/{t[k]['maxdd']*100:5.1f} Sh {t[k]['sharpe']:4.2f} Cal {t[k]['calmar']:4.2f}"
    fl=''
    if base is not None:
        ok=all(t[k]['sharpe']>base[k]['sharpe'] and t[k]['calmar']>base[k]['calmar'] for k in('H1','H2')); fl='  BEATS G both halves' if ok else ''
    print(f"{lab:44s} {c('F')} | H1 {c('H1')} | H2 {c('H2')} {extra}{fl}",flush=True)
def luck(r,syms,names,a,b=None,n=1000,seed=5):
    ex=r['expo'][names]; ex=ex[ex.index>=pd.Timestamp(a,tz='UTC')]
    if b: ex=ex[ex.index<pd.Timestamp(b,tz='UTC')]
    px=pd.DataFrame({m:syms[m].daily for m in names}); px.index=px.index.as_unit('ns'); ret=px.reindex(ex.index).ffill().pct_change().fillna(0)
    E_=ex.shift(1).fillna(0).values; R_=ret.values; rng=np.random.default_rng(seed)
    sh=lambda Em:(lambda p:p.mean()/p.std()*np.sqrt(365) if p.std()>0 else 0)((Em*R_).sum(axis=1)); act=sh(E_); T=len(E_)
    sims=np.array([sh(np.column_stack([np.roll(E_[:,j],rng.integers(60,T-60)) for j in range(E_.shape[1])])) for _ in range(n)])
    return act,float(np.median(sims)),((sims>=act).sum()+1)/(n+1)
def yearly(eq,a='2021-01-01',r=None,ann=365):
    eq=eq[eq.index>=pd.Timestamp(a,tz='UTC')-pd.Timedelta(days=1)]; rows=[]
    for y in sorted(set(eq.index.year)):
        e=eq[eq.index.year<=y]; e=pd.concat([e[e.index.year<y].iloc[-1:],e[e.index.year==y]])
        if len(e)<20: continue
        d=e.pct_change().dropna(); m=e.resample('ME').last(); m=pd.concat([e.iloc[:1],m]).pct_change().dropna()
        rows.append(dict(year=y,ret=(e.iloc[-1]/e.iloc[0]-1)*100,sharpe=d.mean()/d.std()*np.sqrt(ann) if d.std()>0 else 0,dd=(e/e.cummax()-1).min()*100,worst_m=m.min()*100,best_m=m.max()*100,up_m=int((m>0).sum()),n_m=len(m),
                         trades=(int((r['trades'].t1.dt.year==y).sum()) if r is not None and len(r['trades']) else 0),gross=(r['gross'][r['gross'].index.year==y].mean() if r is not None else np.nan)))
    return pd.DataFrame(rows)
