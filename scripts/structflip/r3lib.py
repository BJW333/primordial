import warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np, pickle
from engine3 import *
RC={'crypto':0.0035,'equity':0.0001}
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
E=['DIA','EEM','EFA','HYG','IWM','LQD','SMH','TLT','UUP','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
A=['SOLUSD','XRPUSD','DOGEUSD','ADAUSD','LTCUSD','LINKUSD','AVAXUSD','BCHUSD','DOTUSD']
P=['BTCUSD','ETHUSD']
NM={'U':U,'E':E,'A':A,'P':P}; ST={'U':'2021-01-01','E':'2021-03-10','A':'2022-03-05','P':'2016-08-01'}
def mk(tf='4h'):
    return {'U':{n:Sym(n,'2020-10-25',tf=tf) for n in U},'E':{n:Sym(n,tf=tf) for n in E},'A':{n:Sym(n,tf=tf) for n in A},
            'P':{n:Sym(n,'2016-04-01','2021-01-01',tf=tf) for n in P}}
def struct_trend(H,L,C,k,fs=0.6,fe=0.7):
    n=len(C); out=np.zeros(n); lh=ll=None; trend=0; ih=il=None; zone=False; bzb=rzt=None
    for i in range(2*k,n):
        if H[i-k]>=H[i-2*k:i+1].max(): lh=H[i-k]
        if L[i-k]<=L[i-2*k:i+1].min(): ll=L[i-k]
        both=lh is not None and ll is not None
        bull=both and C[i-1]<=lh and C[i]>lh; bear=both and C[i-1]>=ll and C[i]<ll
        if bull: trend,il,ih,zone=1,ll,H[i],True
        elif bear: trend,ih,il,zone=-1,lh,L[i],True
        if trend==1 and zone and ih is not None: ih=max(ih,H[i])
        elif trend==-1 and zone and il is not None: il=min(il,L[i])
        if ih is not None and il is not None and ih-il>0:
            d=ih-il; bzb=ih-d*fe; rzt=il+d*fe
        if trend==1 and bzb is not None and C[i]<bzb: trend,zone=-1,False
        elif trend==-1 and rzt is not None and C[i]>rzt: trend,zone=1,False
        out[i]=trend
    return out
def feats3(syms):
    reg=add_feats(syms)
    r63={}
    for n,S in syms.items():
        day=(S.idx.tz_convert('America/New_York').normalize().tz_localize(None).tz_localize('UTC') if not S.crypto else S.idx.normalize())
        g=pd.DataFrame({'h':S.h,'l':S.l,'c':S.c},index=day).groupby(level=0).agg(h=('h','max'),l=('l','min'),c=('c','last'))
        tr=pd.Series(struct_trend(g.h.values,g.l.values,g.c.values,5),index=g.index)
        a=S.daily_feat_to_4h(tr); a=np.where(np.isnan(a),0,a)
        S.feat['htf_up']=(a>=0).astype(float); S.feat['htf_dn']=(a<=0).astype(float)
        r63[n]=g.c.pct_change(63)
    R=pd.DataFrame(r63).sort_index().ffill(limit=5); rk=R.rank(axis=1,pct=True)
    for n,S in syms.items():
        a=S.daily_feat_to_4h(rk[n]); S.feat['rs_long']=np.where(np.isnan(a),1.0,(a>0.5).astype(float)); S.feat['rs_short']=np.where(np.isnan(a),1.0,(a<=0.5).astype(float))
    return reg
def utc(ix): return pd.DatetimeIndex(ix).tz_localize('UTC') if pd.DatetimeIndex(ix).tz is None else pd.DatetimeIndex(ix)
YD={t:pd.read_pickle(D+f'{t}_d.pkl') for t in ['SPY','QQQ','TLT','GLD','SGOV']}
for t in YD: YD[t].index=utc(YD[t].index)
# ---------- sleeves (daily return series, UTC-normalised dates) ----------
DIP_POS={}
def dip_series(w=0.3, realistic=True, lag=2, until_up=False, funds=('SPY','QQQ')):
    tot=None
    for n in funds:
        m5=pd.read_parquet(f'/mnt/user-data/uploads/.primordial_cache/alpaca_{n}_5m_2021-01-01_2026-06-01.parquet')
        m5.index=m5.index.tz_localize('UTC').tz_convert('America/New_York'); m5=m5.between_time('09:30','15:55')
        rows=[]
        for d,g in m5.groupby(m5.index.normalize()):
            if len(g)<20: continue
            pre=g.iloc[:-lag]; hi,lo=pre.high.max(),pre.low.min(); px=pre.close.iloc[-1]
            fhi,flo=g.high.max(),g.low.min(); cl=g.close.iloc[-1]
            rows.append((d.tz_localize(None), (px-lo)/(hi-lo) if hi>lo else 1, (cl-flo)/(fhi-flo) if fhi>flo else 1, cl))
        h=pd.read_pickle(D+n+'_1h.pkl'); h.index=h.index.as_unit('ns').tz_convert('America/New_York'); last=rows[-1][0]
        for d,g in h.groupby(h.index.normalize()):
            if d.tz_localize(None)<=last or len(g)<4: continue
            pre=g.iloc[:-1]; hi,lo=pre.high.max(),pre.low.min(); px=g.open.iloc[-1]; fhi,flo=g.high.max(),g.low.min(); cl=g.close.iloc[-1]
            rows.append((d.tz_localize(None), (px-lo)/(hi-lo) if hi>lo else 1, (cl-flo)/(fhi-flo) if fhi>flo else 1, cl))
        df=pd.DataFrame(rows,columns=['d','early','final','close']).set_index('d'); df.index=utc(df.index)
        weak=(df['early' if realistic else 'final']<0.2); ret=df.close.pct_change()
        if until_up:
            pos=np.zeros(len(df)); up=(ret>0).values; wk=weak.values
            for i in range(1,len(df)):
                pos[i]=1.0 if (wk[i] or (pos[i-1]==1 and not up[i])) else 0.0
            weak=pd.Series(pos==1,index=df.index)
        s=(weak.shift(1,fill_value=False)*ret-weak.astype(int).diff().abs().fillna(0)*0.0001)*w
        tot=s if tot is None else tot.add(s,fill_value=0)
        DIP_POS[(realistic,lag,until_up,funds,w)]=DIP_POS.get((realistic,lag,until_up,funds,w),0)+weak.shift(1,fill_value=False).astype(float)*w
    return tot.fillna(0)
def monthend_series(kind, w=0.5):
    spy,tlt=YD['SPY'].adj,YD['TLT'].adj; idx=spy.index; ym=idx.year*100+idx.month
    out=pd.Series(0.0,index=idx); rs,rt=spy.pct_change(),tlt.pct_change()
    for m in np.unique(ym):
        pos=np.where(ym==m)[0]
        if len(pos)<10: continue
        win=pos[-4:]; sig=pos[-5]; first=pos[0]-1
        if first<0: continue
        if kind=='stock':
            if spy.iloc[sig]/spy.iloc[first] < tlt.iloc[sig]/tlt.iloc[first]:
                out.iloc[win]=rs.iloc[win].values*w; out.iloc[win[0]]-=0.0001*w; out.iloc[win[-1]]-=0.0001*w
        else:
            out.iloc[win]=rt.iloc[win].values*w; out.iloc[win[0]]-=0.0001*w; out.iloc[win[-1]]-=0.0001*w
    return out
def crash_series(names, start=None, end=None, w=0.10, fee=0.0035):
    tot=None
    for n in names:
        h=pd.read_pickle(D+n+'_1h.pkl'); h.index=h.index.as_unit('ns'); h=h[~h.index.duplicated()].sort_index()
        if start: h=h[h.index>=pd.Timestamp(start,tz='UTC')]
        if end: h=h[h.index<pd.Timestamp(end,tz='UTC')]
        c,o=h.close.values,h.open.values; t=0; ev=[]
        i=6
        while i<len(c)-8:
            if c[i]/c[i-6]-1<=-0.06:
                ev.append((h.index[i+7].normalize(), (o[i+7]/o[i+1]-1-2*fee)*w)); i+=7
            else: i+=1
        s=pd.Series(dict()) if not ev else pd.DataFrame(ev,columns=['d','r']).groupby('d').r.sum()
        tot=s if tot is None else tot.add(s,fill_value=0)
    return tot
def tbill_ret(r, used=None):
    lg=r['expo'].clip(lower=0).sum(axis=1)
    if used is not None: lg=lg+used.reindex(lg.index).fillna(0).shift(-1).fillna(0)
    idle=(1-lg).clip(0,1).shift(1).fillna(1)
    sg=YD['SGOV'].adj.pct_change().reindex(idle.index).fillna(0)
    return sg*idle
def add_sleeve(eq, s):
    return (1+eq.pct_change().fillna(0)+s.reindex(eq.index).fillna(0)).cumprod()
def ser_stats(s, a, b=None):
    s=s[s.index>=pd.Timestamp(a,tz='UTC')]
    if b: s=s[s.index<pd.Timestamp(b,tz='UTC')]
    eq=(1+s).cumprod(); yrs=(s.index[-1]-s.index[0]).days/365.25
    return f"{((eq.iloc[-1])**(1/yrs)-1)*100:5.1f}%/yr dd {(eq/eq.cummax()-1).min()*100:5.1f}%"
def voltarget(eq, tgt=0.10, cap=1.5, gross=None):
    r=eq.pct_change().fillna(0); rv=r.rolling(21).std()*np.sqrt(365); sc=(tgt/rv).clip(upper=cap).shift(1).fillna(1.0)
    cost=sc.diff().abs().fillna(0)*0.0002*(gross.reindex(eq.index).fillna(0) if gross is not None else 1)
    return (1+r*sc-cost).cumprod()
N=dict(cost=RC,faithful_adds=False,tp=(),coin_short=False)
def cal(eq,k):
    if k=='U': return {'U':stats(eq,ST[k]),'H1':stats(eq,ST[k],'2024-01-01'),'H2':stats(eq,'2024-01-01')}
    return {k:stats(eq,ST[k])}
def line(lab,o,base=None,scope='all'):
    def c(k):
        s=o[k]; return f"{s['cagr']*100:5.1f}/{s['maxdd']*100:5.1f}/{s['calmar']:5.2f}"
    flag=''
    if base is not None:
        up=o['H1']['calmar']>base['H1']['calmar'] and o['H2']['calmar']>base['H2']['calmar']
        need={'all':['E','A','P'],'stock':['E'],'coin':['A','P']}[scope]
        outs={k:o[k]['calmar']>=base[k]['calmar']-1e-9 for k in need}
        flag=('U+' if up else 'U-')+''.join(f" {k}{'+' if v else '-'}" for k,v in outs.items())+('  KEEP' if up and all(outs.values()) else '')
    print(f"{lab:38s} U {c('U')} Sh {o['U']['sharpe']:4.2f} | H1 {c('H1')} | H2 {c('H2')} | E {c('E')} | A {c('A')} | P {c('P')} | {flag}",flush=True)
