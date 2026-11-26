from r4lib import *
SY=load(U7+G1+G2+G6)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
rG=run(U7,G,syms=SY,start=None); bG=trio(rG['eq']); row('G  his 7',bG,extra=f"| avg gross {rG['gross'].mean():.2f}")
dv=pd.read_pickle(D+'cb_dollar_vol.pkl'); dv.index=dv.index.as_unit('ns'); dvrank=dv.rolling(30).mean().rank(axis=1,ascending=False)
def to4h(S,ser,default=1.0):
    a=S.daily_feat_to_4h(ser); return np.where(np.isnan(a),default,a)
alt=lambda S:S.crypto and S.name not in('BTCUSD','ETHUSD')
def go(lab,pool,fn,extra={}):
    ncls={}
    for n in pool: ncls[klass(SY[n])]=ncls.get(klass(SY[n]),0)+1
    for n in pool: SY[n].feat['sel']=fn(SY[n],ncls)
    r=run(pool,dict(G,gate_long='sel',**extra),syms=SY,start=None); t=trio(r['eq']); row(lab,t,bG,extra=f"| avg gross {r['gross'].mean():.2f} max {r['gross'].max():.2f} | years {yearly(r['eq']).set_index('year').ret.round(0).astype(int).tolist()}")
    for n in pool: SY[n].feat['sel']=np.ones(SY[n].n4)
    return r
gate=lambda S:(S.feat['coin_up'] if alt(S) else np.ones(S.n4))
top6=lambda S:(to4h(S,(dvrank[S.name]<=6).astype(float),0.0) if alt(S) else np.ones(S.n4))
bud=lambda S,nc:min(1.0,2.0/nc[klass(S)])
C=U7+G1+G2; R={}
R['K1']=go('K1 all coins: BTC gate + class budget',C,lambda S,nc:gate(S)*bud(S,nc))
R['K2']=go('K2 all coins: BTC gate + 6 most traded',C,lambda S,nc:gate(S)*top6(S))
R['K3']=go('K3 all coins: gate + 6 most traded + budget',C,lambda S,nc:gate(S)*top6(S)*min(1.0,2.0/8))
R['K4']=go('K4 all coins: BTC gate + cluster sizing',C,lambda S,nc:gate(S),dict(cluster=True))
R['K5']=go('K5 his 7 + 5 large coins, BTC gate',U7+G2,lambda S,nc:gate(S))
R['K6']=go('K6 K5 + class budget',U7+G2,lambda S,nc:gate(S)*bud(S,nc))
R['K7']=go('K7 his 7 + sectors at half risk',U7+G6,lambda S,nc:np.full(S.n4,0.5 if S.name in G6 else 1.0))
R['K8']=go('K8 his 7, stock-fund trades at double risk',U7,lambda S,nc:np.full(S.n4,2.0 if S.name in('SPY','QQQ','AAPL') else 1.0))
R['K9']=go('K9 his 7 + sectors + 5 large coins, gate + budget',U7+G6+G2,lambda S,nc:gate(S)*bud(S,nc))
# sector exposure check: static hold of 11 sectors at the same average weight as the SMC sector legs
rs=run(G6,G,syms=SY,start=None); w=rs['expo'][rs['expo'].index>=pd.Timestamp('2021-01-01',tz='UTC')].sum(axis=1).mean()
px=pd.DataFrame({n:SY[n].daily for n in G6}); px.index=px.index.as_unit('ns'); hold=(1+px.pct_change().mean(axis=1).fillna(0)*w).cumprod()
print(f"sector legs: average exposure {w:.2f}; SMC sector book {fmt(stats(rs['eq'],'2021-01-01'))} | holding the 11 sectors at that same weight {fmt(stats(hold,'2021-01-01'))}")
pickle.dump({k:v['eq'] for k,v in R.items()},open(D+'R23.pkl','wb'))
print('--- dip sleeve on more funds (alone; total weight 60%)')
base=dip_series(); 
def ss(s,a,b=None):
    s=s[s.index>=pd.Timestamp(a,tz='UTC')]; 
    if b: s=s[s.index<pd.Timestamp(b,tz='UTC')]
    eq=(1+s).cumprod(); yrs=(s.index[-1]-s.index[0]).days/365.25; return f"{(eq.iloc[-1]**(1/yrs)-1)*100:4.1f}%/yr Sh {s.mean()/s.std()*np.sqrt(252):4.2f} dd {(eq/eq.cummax()-1).min()*100:5.1f}%"
for lab,funds,w in [('SPY+QQQ 30% each (current)',('SPY','QQQ'),0.3),('P1 SPY QQQ IWM DIA 15% each',('SPY','QQQ','IWM','DIA'),0.15),
                    ('P2 four index + 11 sectors, 4% each',('SPY','QQQ','IWM','DIA')+tuple(G6),0.04),('P3 four index + EFA EEM, 10% each',('SPY','QQQ','IWM','DIA','EFA','EEM'),0.10)]:
    s=dip_series(w=w,funds=funds); print(f"  {lab:38s} full {ss(s,'2021-01-01')} | H1 {ss(s,'2021-01-01','2024-01-01')} | H2 {ss(s,'2024-01-01')} | years { {y:round(((1+s[s.index.year==y]).prod()-1)*100,1) for y in range(2021,2027)} }")
