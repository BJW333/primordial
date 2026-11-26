from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
r=run(U,N,syms=SY['U'],start=None); eq=r['eq'][r['eq'].index>=pd.Timestamp('2021-01-01',tz='UTC')]
print('N yearly %',(eq.resample('YE').last().pct_change()*100).round(1).dropna().tolist(), '2021:',round((eq[eq.index.year==2021].iloc[-1]/eq.iloc[0]-1)*100,1))
dd=eq/eq.cummax()-1
# top 4 drawdown episodes
x=dd.copy(); eps=[]
for _ in range(4):
    t=x.idxmin(); 
    if x[t]>-0.03: break
    pk=eq[:t].idxmax(); rec=eq[t:][eq[t:]>=eq[pk]]; end=rec.index[0] if len(rec) else eq.index[-1]
    eps.append((pk,t,end,x[t])); x[pk:end]=0
tr=r['trades']
for pk,t,end,v in eps:
    w=tr[(tr.t1>pk)&(tr.t1<=t+pd.Timedelta(days=1))]
    print(f"drop {v*100:5.1f}%  peak {pk.date()} low {t.date()} back {end.date()} | gross at peak {r['gross'][pk]:.2f} | trade P&L by symbol (% of equity):",(w.groupby('sym').pnl.sum()/eq[pk]*100).round(1).to_dict(), '| by exit', (w.groupby('exit').pnl.sum()/eq[pk]*100).round(1).to_dict(), '| long/short',(w.groupby('dir').pnl.sum()/eq[pk]*100).round(1).to_dict())
    big=w.nsmallest(4,'pnl'); print('    worst trades:',[(a.sym,a.dir,str(a.t0.date()),str(a.t1.date()),round(a.R,1),a.exit,a.kind) for a in big.itertuples()])
print('R distribution of stop exits:',tr[tr.exit=='stop'].R.describe().round(2).to_dict())
print('trades with R<-1.5:',len(tr[tr.R<-1.5]),' sum pnl %',round(tr[tr.R<-1.5].pnl.sum()*100,1),tr[tr.R<-1.5].groupby('sym').size().to_dict())
m=eq.resample('ME').last().pct_change().dropna(); print('months: worst',round(m.min()*100,1),'best',round(m.max()*100,1),'positive',round((m>0).mean()*100),'%')
print('exposure avg by sym',r['expo'].mean().round(2).to_dict())
