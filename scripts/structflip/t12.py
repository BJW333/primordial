from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
SYD=mk('D')
DIP=dip_series(); DIP0=dip_series(realistic=False); MES=monthend_series('stock'); MEB=monthend_series('bond')
CR={'U':crash_series(['BTCUSD','ETHUSD'],'2020-10-25'),'A':crash_series(A),'P':crash_series(P,'2016-04-01','2021-01-01'),'E':pd.Series(dtype=float)}
RUNS={}
def ev(prm, post=None, syd=None):
    out={}
    for k in NM:
        r=run(NM[k],prm,syms=(syd or SY)[k],start=None); eq=r['eq']
        if post is not None: eq=post(eq,r,k)
        out.update(cal(eq,k)); out['eq'+k]=eq; out['r'+k]=r
    return out
def ens(prms, syds=None):
    out={}
    for k in NM:
        rs=[run(NM[k],p,syms=(syds[i] if syds else SY)[k],start=None)['eq'].pct_change().fillna(0) for i,p in enumerate(prms)]
        R=pd.concat(rs,axis=1).fillna(0).mean(axis=1); eq=(1+R).cumprod(); out.update(cal(eq,k)); out['eq'+k]=eq
    return out
print('columns: yearly return % / worst drop % / Calmar   (U = his 7; H1 2021-23; H2 2024-26; E 19 other ETFs; A 9 other coins; P BTC+ETH 2016-2020)')
b=ev(N); line('N  BASELINE',b); RES={'N':b}
print('--- entry / structure')
for lab,m,sc in [('31 no zone entries',dict(zone_entries=False),'all'),('32 breakout entry',dict(bos_entry=True),'all'),
    ('33 daily-structure agreement',dict(gate_long='htf_up',gate_short='htf_dn'),'all'),('34 strong breaks only (1.5 ATR)',dict(min_break_atr=1.5),'all'),
    ('35 sweep-and-reclaim entry',dict(sweep_entry=True),'all'),('36 pyramid (2 adds) + structure trail',dict(pyramid=2),'all'),
    ('37 structure trail only',dict(struct_trail=True),'all'),('51 relative strength gate',dict(gate_long='rs_long',gate_short='rs_short'),'all')]:
    o=ev(dict(N,**m)); line(lab,o,b,sc); RES[lab]=o
print('--- risk / portfolio')
o=ens([dict(N,swing=8),dict(N,swing=10),dict(N,swing=12)]); line('38 swing ensemble 8/10/12',o,b); RES['38']=o
o=ens([N,N],[SY,SYD]); line('39 timeframe ensemble 4h + daily',o,b); RES['39']=o
o=ev(N,syd=SYD); line('   (daily bars alone, for reference)',o); RES['D']=o
for lab,m,sc in [('40 risk dial on new trades',dict(risk_dial=0.10),'all'),('41 position cap 30%',dict(max_notional=0.30),'all'),('42 cluster sizing',dict(cluster=True),'all')]:
    o=ev(dict(N,**m)); line(lab,o,b,sc); RES[lab]=o
o=ev(N,post=lambda eq,r,k: add_sleeve(eq,tbill_ret(r))); line('43 idle cash in T-bills (interest)',o,b); RES['43']=o
print('--- add-ons from the catalog')
for lab,s,sc in [('44 dip sleeve, 15:50 read',lambda k:DIP,'all'),('   dip sleeve, final-close read (rd 2)',lambda k:DIP0,'all'),('45 month-end stock sleeve',lambda k:MES,'all'),
                 ('46 month-end bond sleeve',lambda k:MEB,'all'),('47 coin crash-bounce sleeve',lambda k:CR[k],'coin')]:
    o=ev(N,post=lambda eq,r,k: add_sleeve(eq,s(k))); line(lab,o,b,sc); RES[lab]=o
print('sleeves alone (full / H1 / H2):')
for lab,s in [('44 dip 15:50',DIP),('dip final close',DIP0),('45 month-end stock',MES),('46 month-end bond',MEB),('47 crash U',CR['U']),('47 crash A',CR['A']),('47 crash P',CR['P'])]:
    a0='2016-08-01' if lab.endswith(' P') else ('2022-03-05' if lab.endswith(' A') else '2021-01-01')
    if lab.endswith(' P'): print(f"  {lab:22s} {ser_stats(s,a0)}  n-days {int((s!=0).sum())}")
    else: print(f"  {lab:22s} {ser_stats(s,a0)} | H1 {ser_stats(s,a0,'2024-01-01')} | H2 {ser_stats(s,'2024-01-01')}  n-days {int((s!=0).sum())}")
# 48 swap
rU=b['rU']; ex=rU['expo']; ex=ex[ex.index>=pd.Timestamp('2021-01-01',tz='UTC')]
ws=ex[['SPY','QQQ','AAPL']].clip(lower=0).sum(axis=1).mean(); wg=ex[['GLD','SLV']].clip(lower=0).sum(axis=1).mean()
print(f'avg long exposure of SMC legs: stocks {ws:.2f}, gold/silver {wg:.2f}; shorts avg {(-ex[["SPY","QQQ","AAPL","GLD","SLV"]].clip(upper=0)).sum(axis=1).mean():.2f}; coins {ex[["BTCUSD","ETHUSD"]].sum(axis=1).mean():.2f}')
reg=REG['U']; regd=reg.resample('1D').ffill().shift(1)
rc=run(P,N,syms={n:SY['U'][n] for n in P},start=None)['eq'].pct_change().fillna(0)
spy=YD['SPY'].adj.pct_change(); gld=YD['GLD'].adj.pct_change()
for lab,dial,k in [('48a coins SMC + static SPY/gold same avg size',False,1.0),('48b same with REGIME dial on SPY',True,1.0),('48c 48b at 2x the static size',True,2.0)]:
    m=regd.reindex(spy.index,method='ffill').fillna(1.0) if dial else 1.0
    st_=(spy*m*ws+gld*wg)*k
    eq=(1+rc+st_.reindex(rc.index).fillna(0)).cumprod()
    print(f"{lab:46s} U {fmt(stats(eq,'2021-01-01'))} | H1 {fmt(stats(eq,'2021-01-01','2024-01-01'))} | H2 {fmt(stats(eq,'2024-01-01'))}")
    RES[lab]={'eqU':eq}
eqs=run(['SPY','QQQ','AAPL','GLD','SLV'],N,syms=SY['U'],start=None)['eq']
print(f"{'   SMC stock/commodity legs alone':46s} U {fmt(stats(eqs,'2021-01-01'))} | H1 {fmt(stats(eqs,'2021-01-01','2024-01-01'))} | H2 {fmt(stats(eqs,'2024-01-01'))}")
st_=(spy*ws+gld*wg); eq=(1+st_[st_.index>=pd.Timestamp('2021-01-01',tz='UTC')].fillna(0)).cumprod()
print(f"{'   static SPY/gold same avg size alone':46s} U {fmt(stats(eq))}")
eqc=(1+rc).cumprod(); print(f"{'   SMC coin legs alone (BTC, ETH long only)':46s} U {fmt(stats(eqc,'2021-01-01'))} | H1 {fmt(stats(eqc,'2021-01-01','2024-01-01'))} | H2 {fmt(stats(eqc,'2024-01-01'))}")
pickle.dump({k:{kk:vv for kk,vv in v.items() if not kk.startswith('r')} for k,v in RES.items()},open(D+'R12.pkl','wb'))
