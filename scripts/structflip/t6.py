import pandas as pd, numpy as np, pickle, time
from engine import *
RC={'crypto':0.0035,'equity':0.0001}
U=['SPY','QQQ','AAPL','GLD','SLV','BTCUSD','ETHUSD']
E=['DIA','EEM','EFA','HYG','IWM','LQD','SMH','TLT','UUP','XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
A=['SOLUSD','XRPUSD','DOGEUSD','ADAUSD','LTCUSD','LINKUSD','AVAXUSD','BCHUSD','DOTUSD']
SY={'U':{n:Sym(n,'2020-10-25') for n in U},'E':{n:Sym(n) for n in E},'A':{n:Sym(n) for n in A}}
for k in SY: add_feats(SY[k])
ST={'U':'2021-01-01','E':'2021-03-10','A':'2022-03-05'}; NM={'U':U,'E':E,'A':A}
def voltarget(eq, tgt=0.10, cap=1.5, gross=None):
    r=eq.pct_change().fillna(0); rv=r.rolling(21).std()*np.sqrt(365); sc=(tgt/rv).clip(upper=cap).shift(1).fillna(1.0)
    cost=sc.diff().abs().fillna(0)*0.0002*(gross.reindex(eq.index).fillna(0) if gross is not None else 1)
    return (1+r*sc-cost).cumprod()
def dip_sleeve(eq, w=0.3):
    tot=0
    for n in ['SPY','QQQ']:
        h=pd.read_pickle(D+n+'_1h.pkl'); h.index=h.index.as_unit('ns'); d=h.resample('1D').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
        weak=((d.close-d.low)/(d.high-d.low).replace(0,np.nan)<0.2); ret=d.close.pct_change()
        s=(weak.shift(1,fill_value=False)*ret - (weak.astype(int).diff().abs().fillna(0))*0.0001)*w
        tot=tot+s.reindex(eq.index).fillna(0)
    return (1+eq.pct_change().fillna(0)+tot).cumprod()
def ev(prm, post=None, sets=('U','E','A')):
    out={}
    for k in sets:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if post=='vt': eq=voltarget(eq,gross=r['gross'])
        if post=='dip': eq=dip_sleeve(eq)
        if k=='U': out['U']=stats(eq,ST[k]); out['H1']=stats(eq,ST[k],'2024-01-01'); out['H2']=stats(eq,'2024-01-01')
        else: out[k]=stats(eq,ST[k])
        out['n'+k]=len(r['trades'])
    return out
def line(lab,o,base=None):
    def c(k): 
        s=o[k]; return f"{s['cagr']*100:5.1f}/{s['maxdd']*100:5.1f}/{s['calmar']:4.2f}"
    flag=''
    if base is not None:
        up=o['H1']['calmar']>base['H1']['calmar'] and o['H2']['calmar']>base['H2']['calmar']
        oe=o['E']['calmar']>=base['E']['calmar']; oa=o['A']['calmar']>=base['A']['calmar']
        flag=('U+' if up else 'U-')+(' E+' if oe else ' E-')+(' A+' if oa else ' A-')
    print(f"{lab:34s} U {c('U')} Sh {o['U']['sharpe']:4.2f} | H1 {c('H1')} | H2 {c('H2')} | E {c('E')} | A {c('A')} | {flag}",flush=True)
print('columns: CAGR% / MaxDD% / Calmar')
I=dict(cost=RC,faithful_adds=False); S=dict(cost=RC,faithful_adds=False,no_brackets=True); Q=dict(cost=RC,sync_bug=True,margin_cap=True)
RES={}
bq=ev(Q); line('Q  QC-actual (reference)',bq); RES['Q']=bq
for bl,bp in [('I',I),('S',S)]:
    b=ev(bp); line(f'{bl}  BASELINE',b); RES[bl]=b
    mods=[('1 long only',dict(allow_short=False),None),
      ('5 own 150d gate',dict(gate_long='up150',gate_short='dn150'),None),
      ('6 own 50d gate',dict(gate_long='up50',gate_short='dn50'),None),
      ('7 coin gate BTC>50d',dict(gate_long='coin_up',gate_short='coin_dn'),None),
      ('8 REGIME dial equities',dict(gate_long='regime'),None),
      ('9 max 3 open',dict(max_open=3),None),
      ('11 DD throttle',dict(dd_throttle=[(0.05,0.5),(0.10,0.25)]),None),
      ('12 his dynamic risk',dict(dynamic_risk=True),None),
      ('13 his regime-score filter',dict(regime=True),None),
      ('14 vol target 10%',{}, 'vt'),
      ('15 dip sleeve added',{}, 'dip')]
    if bl=='I': mods+=[('2 stop to entry after TP1',dict(be_after_tp1=True),None),
      ('3 trail 3ATR after 2R',dict(tp=((0.3,3.0),(0.7,None)),trail_atr=3.0,trail_start_r=2.0),None),
      ('4 time stop 30 bars',dict(time_stop=30,time_stop_r=0.5),None),
      ('10 cooldown 6 bars',dict(reentry_cooldown=6),None)]
    for lab,m,post in mods:
        o=ev(dict(bp,**m),post); line(f'{bl}  {lab}',o,b); RES[bl+lab]=o
pickle.dump(RES,open('/home/claude/data/R6.pkl','wb'))
