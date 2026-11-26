from r4lib import *
import os
T1=['MSFT','GOOGL','AMZN','NVDA','META','TSLA']
T2=T1+['BRK-B','LLY','AVGO','JPM','V','UNH','XOM','MA','JNJ','PG','HD','COST','MRK']
T3=['AMGN','AXP','BA','CAT','CRM','CSCO','CVX','DIS','DOW','GS','HD','HON','IBM','INTC','JNJ','JPM','KO','MCD','MMM','MRK','MSFT','NKE','PG','TRV','UNH','V','VZ','WMT']
def yh(t):
    j=json.load(open(D+f'y_{t}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]
    d=pd.DataFrame({k:q[k] for k in ['open','high','low','close']},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York')).dropna()
    d=d.between_time('09:30','15:59'); d.index=d.index.tz_convert('UTC').as_unit('ns'); return d
nm=lambda t:t.replace('-','')
for t in sorted(set(T2+T3)):
    d=yh(t); r=d.close.pct_change().abs()
    if r.max()>0.3: print('jump',t,round(r.max(),2),str(r.idxmax())[:10])
    if len(d)<4500: print('short',t,len(d),str(d.index[0])[:10])
    d.to_pickle(D+nm(t)+'_1h.pkl')
T2=[nm(t) for t in T2]; engine3.STOCKS.update(T2+T3)
SY=load(U7); SY.update({n:Sym(n) for n in sorted(set(T2+T3))}); add_feats(SY)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
A0,MID='2024-03-01','2025-07-01'
tr3=lambda eq:trio(eq,a=A0,mid=MID)
rG=run(U7,G,syms=SY,start=None); bG=tr3(rG['eq'])
print('window 2024-03-01 to 2026-11-25; H1 = to 2025-06, H2 = from 2025-07. columns: yearly return % / worst drop %, Sharpe, Calmar')
row('G  his 7 (v3 rules, long only)',bG,extra=f"| avg gross {rG['gross'][rG['gross'].index>=pd.Timestamp(A0,tz='UTC')].mean():.2f}")
a=rG['trades']; a=a[(a.sym=='AAPL')&(a.t0>=pd.Timestamp(A0,tz='UTC'))]; print(f"   AAPL inside G since 2024-03: {len(a)} trades, closed P&L {a.pnl.sum()/rG['eq'][rG['eq'].index>=pd.Timestamp(A0,tz='UTC')].iloc[0]*100:.1f}% of equity")
RES={}
def setsel(pool,f):
    for n in pool: SY[n].feat['sel']=np.full(SY[n].n4,f(n))
for lab,names in [('T1 six other Magnificent-7 stocks',T1),('T2 19 other largest stocks',T2),('T3 28 other Dow stocks',T3)]:
    print('---',lab)
    ra=run(names,G,syms=SY,start=None); ta=tr3(ra['eq']); act,med,p=luck(ra,SY,names,A0)
    ex=ra['expo'][ra['expo'].index>=pd.Timestamp(A0,tz='UTC')]; w=ex.sum(axis=1).mean()
    px=pd.DataFrame({n:SY[n].daily for n in names}); px.index=px.index.as_unit('ns'); px=px[px.index>=pd.Timestamp(A0,tz='UTC')]; hold=(1+px.pct_change().mean(axis=1).fillna(0)*w).cumprod(); hs=stats(hold)
    row('  alone (long only)',ta,extra=f"| luck: actual {act:.2f} vs shifted {med:.2f}, p {p:.3f} | avg exposure {w:.2f}")
    print(f"  holding the same stocks at that weight: {hs['cagr']*100:.1f}/{hs['maxdd']*100:.1f} Sh {hs['sharpe']:.2f} | full buy-and-hold of the list: {stats((1+px.pct_change().mean(axis=1).fillna(0)).cumprod())['cagr']*100:.1f}%/yr, drop {stats((1+px.pct_change().mean(axis=1).fillna(0)).cumprod())['maxdd']*100:.1f}%")
    rs=run(names,GUESS,syms=SY,start=None); row('  alone, shorts on',tr3(rs['eq']))
    tt=ra['trades']; tt=tt[tt.t0>=pd.Timestamp(A0,tz='UTC')]; print(f"  trades {len(tt)}, win {(tt.pnl>0).mean()*100:.0f}%, avg R {tt.R.mean():.2f}; stocks with positive closed P&L: {(tt.groupby('sym').pnl.sum()>0).sum()} of {tt.sym.nunique()}")
    if lab.startswith('T1'):
        e0=ra['eq'][ra['eq'].index>=pd.Timestamp(A0,tz='UTC')].iloc[0]
        print('  by stock, closed P&L % of equity:',(tt.groupby('sym').pnl.sum()/e0*100).round(1).to_dict(),'| avg R',tt.groupby('sym').R.mean().round(2).to_dict())
    pool=U7+names; nst=len(names)+3
    for vlab,f,prm in [('his 7 + list, full risk',lambda n:1.0,G),('his 7 + list, half risk on added',lambda n:0.5 if n in names else 1.0,G),
                       ('his 7 + list, stock budget 1% shared',lambda n:min(1.0,2.0/nst) if (n in names or n in('SPY','QQQ','AAPL')) else 1.0,G),
                       ('his 7 + list, full risk, shorts on',lambda n:1.0,GUESS)]:
        setsel(pool,f); r=run(pool,dict(prm,gate_long='sel',gate_short='sel'),syms=SY,start=None); t=tr3(r['eq'])
        base=bG if prm is G else None
        g=r['gross'][r['gross'].index>=pd.Timestamp(A0,tz='UTC')]; row('  '+vlab,t,base,extra=f"| avg gross {g.mean():.2f} max {g.max():.2f}"); RES[lab[:2]+vlab]=r['eq']
    setsel(pool,lambda n:1.0)
rS=run(U7,GUESS,syms=SY,start=None); row('G with shorts on (for the shorts-on lines)',tr3(rS['eq']))
pickle.dump(RES,open(D+'R26.pkl','wb'))
