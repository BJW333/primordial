import os
from r4lib import *
need=json.load(open(D+'cb/top10_ever.json')); names=[]
for p in need:
    f=D+f'cb/{p}.pkl'
    if not os.path.exists(f): print('missing',p); continue
    d=pd.read_pickle(f); d.index=d.index.as_unit('ns'); n=p.replace('-USD','USD'); d[['open','high','low','close']].to_pickle(D+n+'_1h.pkl'); names.append(n)
engine3.CRYPTO.update(names)
SY=load(U7+names)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
dv=pd.read_pickle(D+'cb/all_dollar_vol.pkl'); dv.index=dv.index.as_unit('ns'); rk=dv.rolling(30,min_periods=30).mean().rank(axis=1,ascending=False); rk.columns=[c.replace('-USD','USD') for c in rk.columns]
rG=run(U7,G,syms=SY,start=None); bG=trio(rG['eq']); row('G  his 7',bG)
def to4h(S,ser,default=0.0):
    a=S.daily_feat_to_4h(ser); return np.where(np.isnan(a),default,a)
OUT={}
for lab,k,gate in [('L1 top 6 by volume + BTC gate',6,True),('L2 top 3 + BTC gate',3,True),('L3 top 10 + BTC gate',10,True),('   top 6, no BTC gate',6,False),('   all 72 ever-top-10 coins, BTC gate',999,True)]:
    for n in names:
        S=SY[n]; S.feat['sel']=to4h(S,(rk[n]<=k).astype(float))*(S.feat['coin_up'] if gate else 1.0)
    r=run(U7+names,dict(G,gate_long='sel'),syms=SY,start=None); t=trio(r['eq'])
    row(lab,t,bG,extra=f"| avg gross {r['gross'].mean():.2f} max {r['gross'].max():.2f} | years {yearly(r['eq']).set_index('year').ret.round(0).astype(int).tolist()}"); OUT[lab]=r
    if k==6 and gate:
        tr=r['trades']; a=tr[tr.sym.isin(names)]; print('      added-coin trades:',len(a),'| closed P&L % of start equity by year',(a.groupby(a.t1.dt.year).pnl.sum()*100).round(1).to_dict(),'| coins traded',a.sym.nunique(),'| top contributors',(a.groupby('sym').pnl.sum()*100).round(1).sort_values().iloc[[0,1,2,-3,-2,-1]].to_dict())
        act,med,p=luck(r,SY,names,'2021-01-01'); print(f'      luck test on the added-coin legs: actual {act:.2f} vs shifted {med:.2f}, p {p:.3f}')
        ra=run(names,dict(G,gate_long='sel'),syms=SY,start=None); print('      added coins alone:',fmt(stats(ra['eq'],'2021-01-01')),'| H1',fmt(stats(ra['eq'],'2021-01-01','2024-01-01')),'| H2',fmt(stats(ra['eq'],'2024-01-01')),'| years',yearly(ra['eq']).set_index('year').ret.round(0).astype(int).tolist())
        pickle.dump(dict(eq=r['eq'],gross=r['gross'],expo=r['expo'],trades=r['trades']),open(D+'L1.pkl','wb'))
top=rk[rk.index>=pd.Timestamp('2021-01-01',tz='UTC')]; print('who was in the top 6, share of days:',((top<=6).mean().sort_values(ascending=False).head(14)*100).round(0).astype(int).to_dict())
