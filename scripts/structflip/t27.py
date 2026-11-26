from r4lib import *
C1=['PPLT','PALL']; C2=['USO','BNO','UNG','UGA']; C3=['CPER','DBB','DBA','CORN','WEAT','SOYB']; C4=['DBC','PDBC','GSG']; C5=['GDX','GDXJ','SIL','XME','COPX','URA']; CA=C1+C2+C3+C4
def daily(t,pref='yd_'):
    j=json.load(open(D+f'{pref}{t}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]; adj=j['indicators']['adjclose'][0]['adjclose']
    d=pd.DataFrame({'open':q['open'],'high':q['high'],'low':q['low'],'close':q['close'],'adj':adj},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).normalize()).dropna()
    f=d.adj/d.close; 
    for k in ['open','high','low','close']: d[k]=d[k]*f
    return d,f
def hourly(t):
    j=json.load(open(D+f'y_{t}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]
    d=pd.DataFrame({k:q[k] for k in ['open','high','low','close']},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York')).dropna()
    d=d.between_time('09:30','15:59'); d.index=d.index.tz_convert('UTC').as_unit('ns'); return d
for t in CA+C5:
    dd,f=daily(t); h=hourly(t); fac=f.reindex(h.index.normalize(),method='ffill').values; fac=np.where(np.isnan(fac),1.0,fac); h=h.mul(fac,axis=0)
    r=h.close.pct_change().abs(); 
    if r.max()>0.25: print('hourly jump',t,round(r.max(),2),str(r.idxmax())[:10])
    h.to_pickle(D+t+'_1h.pkl')
for t,pref in [(x,'yd_') for x in CA+C5]+[(x,'ydl_') for x in ['GLD','SLV','SPY','QQQ','AAPL']]:
    dd,f=daily(t,pref); x=dd[['open','high','low','close']].copy(); x.index=(x.index+pd.Timedelta(hours=14,minutes=30)).as_unit('ns'); x.to_pickle(D+'D_'+t+'_1h.pkl')
    r=x.close.pct_change().abs()
    if r.max()>0.3: print('daily jump',t,round(r.max(),2),str(r.idxmax())[:10])
    if x.index[0]>pd.Timestamp('2011-07-01',tz='UTC'): print('daily starts late',t,str(x.index[0])[:10])
def S252(eq,a=None,b=None):
    s=stats(eq,a,b); s['sharpe']*=np.sqrt(252/365); return s
def tri(eq,a,mid,end=None,f=stats): return dict(F=f(eq,a,end),H1=f(eq,a,mid),H2=f(eq,mid,end))
SY=load(U7); 
for n in CA+C5: SY[n]=Sym(n); SY[n].cost_side=0.0003
add_feats(SY)
for S in SY.values(): S.feat['sel']=np.ones(S.n4)
A0,MID='2024-03-01','2025-07-01'
rG=run(U7,G,syms=SY,start=None); bG=tri(rG['eq'],A0,MID)
print('HOURLY, 2024-03-01 to 2026-11-25; H1 to 2025-06, H2 from 2025-07. yearly return % / worst drop %, Sharpe, Calmar (fund-only books annualized on 252 days)')
row('G  his 7 (v3 rules, long only)',bG)
a=rG['trades']; a=a[(a.sym.isin(['GLD','SLV']))&(a.t0>=pd.Timestamp(A0,tz='UTC'))]; e0=rG['eq'][rG['eq'].index>=pd.Timestamp(A0,tz='UTC')].iloc[0]; print(f"   GLD+SLV inside G since 2024-03: {len(a)} trades, closed P&L {a.pnl.sum()/e0*100:.1f}% of equity")
OUT={}
def setsel(pool,f):
    for n in pool: SY[n].feat['sel']=np.full(SY[n].n4,f(n))
for lab,names in [('C1 platinum, palladium',C1),('C2 energy',C2),('C3 industrial and farm',C3),('C4 broad baskets',C4),('CA all 15 commodity funds',CA),('C5 miners and producers',C5)]:
    print('---',lab)
    ra=run(names,G,syms=SY,start=None); ta=tri(ra['eq'],A0,MID,f=S252); act,med,p=luck(ra,SY,names,A0)
    ex=ra['expo'][ra['expo'].index>=pd.Timestamp(A0,tz='UTC')]; w=ex.sum(axis=1).mean()
    px=pd.DataFrame({n:SY[n].daily for n in names}); px.index=px.index.as_unit('ns'); px=px[px.index>=pd.Timestamp(A0,tz='UTC')]; hr=px.pct_change().mean(axis=1).fillna(0); hs=S252((1+hr*w).cumprod()); hf=S252((1+hr).cumprod())
    row('  alone',ta,extra=f"| luck p {p:.3f} (actual {act:.2f} vs shifted {med:.2f}) | avg invested {w:.2f}")
    tt=ra['trades']; tt=tt[tt.t0>=pd.Timestamp(A0,tz='UTC')]; e0=ra['eq'][ra['eq'].index>=pd.Timestamp(A0,tz='UTC')].iloc[0]
    print(f"  holding them at that weight: {hs['cagr']*100:.1f}/{hs['maxdd']*100:.1f} Sh {hs['sharpe']:.2f} | plain hold of the group: {hf['cagr']*100:.1f}/{hf['maxdd']*100:.1f} | trades {len(tt)}, win {(tt.pnl>0).mean()*100:.0f}%, avg R {tt.R.mean():.2f} | by fund % of equity {(tt.groupby('sym').pnl.sum()/e0*100).round(1).to_dict()}")
    pool=U7+names; ncm=len(names)+2
    for vlab,f in [('his 7 + group, full risk',lambda n:1.0),('his 7 + group, half risk on added',lambda n:0.5 if n in names else 1.0),
                   ('his 7 + group, one shared 1% metals/commodity budget',lambda n:min(1.0,2.0/ncm) if (n in names or n in('GLD','SLV')) else 1.0)]:
        setsel(pool,f); r=run(pool,dict(G,gate_long='sel'),syms=SY,start=None); t=tri(r['eq'],A0,MID); g=r['gross'][r['gross'].index>=pd.Timestamp(A0,tz='UTC')]
        row('  '+vlab,t,bG,extra=f"| avg invested {g.mean():.2f} max {g.max():.2f}"); OUT[lab[:2]+vlab]=dict(eq=r['eq'],r=None)
    setsel(pool,lambda n:1.0)
pickle.dump({k:v['eq'] for k,v in OUT.items()},open(D+'R27.pkl','wb'))
# ---------- daily long history ----------
print('\nDAILY bars, same rules, 2012-01 to 2026-11; H1 2012-2018, H2 2019-2026 (252-day Sharpe)')
allD=['GLD','SLV','SPY','QQQ','AAPL']+CA+C5; SD={}
for n in allD:
    S=Sym('D_'+n,'2011-06-01',tf='D'); S.name=n; S.cost_side=0.0003 if n in CA+C5 else 0.0001; SD[n]=S
add_feats(SD)
for lab,names in [('GLD + SLV (his metals)',['GLD','SLV']),('SPY QQQ AAPL (his stocks)',['SPY','QQQ','AAPL']),('C1 platinum, palladium',C1),('C2 energy',C2),('C3 industrial and farm',C3),('C4 broad baskets',C4),('CA all 15 commodity funds',CA),('C5 miners and producers',C5),('his 5 + CA',['GLD','SLV','SPY','QQQ','AAPL']+CA)]:
    names=[n for n in names if SD[n].idx[0]<pd.Timestamp('2012-06-01',tz='UTC')]
    r=run(names,dict(G,risk_dial=None),syms=SD,start=None); t=tri(r['eq'],'2012-01-01','2019-01-01',f=S252); act,med,p=luck(r,SD,names,'2012-01-01')
    ex=r['expo'][r['expo'].index>=pd.Timestamp('2012-01-01',tz='UTC')]; w=ex.sum(axis=1).mean()
    px=pd.DataFrame({n:SD[n].daily for n in names}); px.index=px.index.as_unit('ns'); px=px[px.index>=pd.Timestamp('2012-01-01',tz='UTC')]; hs=S252((1+px.pct_change().mean(axis=1).fillna(0)*w).cumprod())
    row(f'  {lab} ({len(names)})',t,extra=f"| luck p {p:.3f} | avg invested {w:.2f} | holding at that weight {hs['cagr']*100:.1f}/{hs['maxdd']*100:.1f} Sh {hs['sharpe']:.2f} | trades {len(r['trades'])}")
