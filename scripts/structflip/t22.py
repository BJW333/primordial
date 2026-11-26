from r4lib import *
import time
t0=time.time(); SY=load(ALL); print('loaded',len(SY),'symbols',round(time.time()-t0),'s',flush=True)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
def bk(names,prm=G): return run(names,prm,syms=SY,start=None)
END7='2025-12-31'
rG=bk(U7); bG=trio(rG['eq']); bG7=trio(rG['eq'],end=END7)
print('columns: yearly return % / worst drop %, Sharpe, Calmar. H1 = 2021-23, H2 = 2024-26 (stock tests stop at 2025-12)')
row('G  his 7 (v3 rules, long only, structure book)',bG); row('G  same, to 2025-12',bG7)
print('--- groups: alone, then added to his 7')
RES={}
for lab,names,start,end in [('G1 20 old Coinbase coins',G1,'2021-01-01',None),('G2 5 large newer coins',G2,'2021-11-01',None),('G3 bonds and dollar',G3,'2021-01-01',None),
        ('G4 foreign stock funds',G4,'2021-01-01',None),('G5 US broad funds',G5,'2021-01-01',None),('G6 11 sector funds',G6,'2021-01-01',None),('G7 59 single stocks',G7,'2021-01-01',END7)]:
    ra=bk(names); ta=trio(ra['eq'],a=start,end=end); act,med,p=luck(ra,SY,names,start,end)
    row(lab+' ALONE',ta,extra=f"| luck: actual {act:.2f} vs shifted {med:.2f}, p {p:.3f}")
    rc=bk(U7+names); base=bG7 if end else bG; tc=trio(rc['eq'],end=end); row('   his 7 + '+lab[:2],tc,base,extra=f"| avg gross {rc['gross'].mean():.2f} max {rc['gross'].max():.2f}")
    RES[lab[:2]]=dict(alone=ta,comb=tc,p=p)
r8=bk(ALL); t8=trio(r8['eq'],end=END7); row('G8 everything (110 assets)',t8,bG7,extra=f"| avg gross {r8['gross'].mean():.2f} max {r8['gross'].max():.2f}")
COINS=U7+G1+G2; rc=bk(COINS); tcn=trio(rc['eq']); row('his 7 + all 25 added coins',tcn,bG,extra=f"| avg gross {rc['gross'].mean():.2f} max {rc['gross'].max():.2f}")
print('years his 7 + all coins:',yearly(rc['eq']).set_index('year').ret.round(0).astype(int).to_dict(),'| G:',yearly(rG['eq']).set_index('year').ret.round(0).astype(int).to_dict())
# stocks 2016-2020
SY16={n:Sym(n,'2016-01-01','2021-01-01') for n in G7 if n!='GEV'}; add_feats(SY16)
r16=run(list(SY16),G,syms=SY16,start=None); act,med,p=luck(r16,SY16,list(SY16),'2016-04-01')
print(f"G7 stocks alone 2016-04..2020-12: {fmt(stats(r16['eq'],'2016-04-01'))} | luck actual {act:.2f} vs shifted {med:.2f}, p {p:.3f} | years {yearly(r16['eq'],'2016-04-01').set_index('year').ret.round(0).astype(int).to_dict()}")
pickle.dump(RES,open(D+'R22.pkl','wb'))
# ---------- selection / sizing ----------
print('--- picking / sizing inside a pool (vs G)')
def setsel(fn,pool):
    for n in pool: SY[n].feat['sel']=fn(SY[n])
def ranks(pool,metric):
    M=pd.DataFrame({n:metric(SY[n]) for n in pool}).sort_index().ffill(limit=5); return M.rank(axis=1,pct=True)
def volm(S): return S.daily.pct_change().rolling(60).std()*np.sqrt(365 if S.crypto else 252)
def effm(S):
    d=S.daily; return (d/d.shift(120)-1).abs()/d.pct_change().abs().rolling(120).sum()
def to4h(S,ser,default=1.0):
    a=S.daily_feat_to_4h(ser); return np.where(np.isnan(a),default,a)
paper={}
def paper_sel(S):
    if S.name not in paper:
        tr=run([S.name],dict(G,risk_dial=None,compound=False),syms=SY,start=None)['trades']; paper[S.name]=tr
    tr=paper[S.name]; out=np.ones(S.n4)
    if len(tr)==0: return out
    t1=tr.t1.values.astype('datetime64[ns]').astype(np.int64); R=tr.R.values; t4=S.t4.values.astype('datetime64[ns]').astype(np.int64); yr=365*86400*10**9
    for i,t in enumerate(t4):
        m=(t1<=t)&(t1>t-yr)
        if m.sum()>=3 and R[m].sum()<=0: out[i]=0.0
    return out
dv=pd.read_pickle(D+'cb_dollar_vol.pkl'); dv.index=dv.index.as_unit('ns'); dv30=dv.rolling(30).mean(); dvrank=dv30.rank(axis=1,ascending=False)
for plab,pool,base,end in [('ALL',ALL,bG7,END7),('COINS',COINS,bG,None)]:
    ncls={}
    for n in pool: ncls[klass(SY[n])]=ncls.get(klass(SY[n]),0)+1
    rkv=ranks(pool,volm); rke=ranks(pool,effm)
    tests=[('S1 top half by 60-day volatility',lambda S:to4h(S,(rkv[S.name]>0.5).astype(float)),{}),
           ('S2 top half by 120-day trend efficiency',lambda S:to4h(S,(rke[S.name]>0.5).astype(float)),{}),
           ('S3 self-check on own paper trades',paper_sel,{}),
           ('S4 class risk budget',lambda S:np.full(S.n4,min(1.0,2.0/ncls[klass(S)])),{}),
           ('S5 cluster sizing',lambda S:np.ones(S.n4),dict(cluster=True)),
           ('S6 at most 10 open positions',lambda S:np.ones(S.n4),dict(max_open=10)),
           ('S7 added coins need BTC > 50-day',lambda S:(S.feat['coin_up'] if (S.crypto and S.name not in('BTCUSD','ETHUSD')) else np.ones(S.n4)),{}),
           ('S8 only the 6 most-traded added coins',lambda S:(to4h(S,(dvrank[S.name]<=6).astype(float),0.0) if (S.crypto and S.name not in('BTCUSD','ETHUSD')) else np.ones(S.n4)),{})]
    for lab,fn,extra in tests:
        setsel(fn,pool); r=run(pool,dict(G,gate_long='sel',**extra),syms=SY,start=None); t=trio(r['eq'],end=end)
        row(f'{plab}: {lab}',t,base,extra=f"| avg gross {r['gross'].mean():.2f} max {r['gross'].max():.2f}"); RES[plab+lab[:2]]=dict(t=t,eq=r['eq'])
    setsel(lambda S:np.ones(S.n4),pool)
pickle.dump({k:v for k,v in RES.items()},open(D+'R22.pkl','wb')); print('done',round(time.time()-t0),'s')
