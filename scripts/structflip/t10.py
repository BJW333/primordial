exec(open('t6.py').read().split("print('columns")[0])
exec(open('t5.py').read().split("E=['DIA'")[0].split("rng=np.random.default_rng(7)")[1].join(["rng=np.random.default_rng(7)",""]) if False else "")
rng=np.random.default_rng(11)
def luck(r, names, sy, a, n=2000):
    tot=0; sims=np.zeros(n); better=0
    for k in names:
        d=sy[k].daily; ret=d.pct_change(); e=r['expo'][k].reindex(d.index).ffill().shift(1)
        m=(d.index>=pd.Timestamp(a,tz='UTC')); x=e[m].fillna(0).values; y=ret[m].fillna(0).values
        act=(x*y).sum(); sh=rng.integers(20,len(x)-20,n); sm=np.array([(np.roll(x,s)*y).sum() for s in sh]); tot+=act; sims+=sm; better+=act>sm.mean()
    return tot, sims.mean(), (sims>=tot).mean(), better
NT=dict(cost=RC,faithful_adds=False,tp=()); I=dict(cost=RC,faithful_adds=False)
for lab,prm in [('#18 stop only, no targets',NT),('#18 long only',dict(NT,allow_short=False)),('I brackets',I)]:
    for k in ('U','E','A'):
        r=run(NM[k],prm,syms=SY[k],start=None); t,m,p,b=luck(r,NM[k],SY[k],ST[k])
        print(f"{lab:28s} {k}: actual {t:6.3f} shifted {m:6.3f} p={p:.4f} better on {b}/{len(NM[k])}")
        if k=='U' and 'long only' not in lab:
            tr=r['trades']; print(tr.groupby(['sym','dir']).pnl.sum().unstack().round(3).T.to_string()); print('   by kind:',tr.groupby('kind').pnl.sum().round(3).to_dict(),' exits:',tr.groupby('exit').pnl.agg(['size','sum']).round(3).to_dict())
flat=pd.Series(1.0,index=pd.date_range('2021-01-01','2026-11-25',tz='UTC'))
d=dip_sleeve(flat); print('dip sleeve alone (30% SPY + 30% QQQ, day after weak close):',fmt(stats(d)),' H1',fmt(stats(d,None,'2024-01-01')),' H2',fmt(stats(d,'2024-01-01')))
cs={n:Sym(n,'2016-07-01','2021-01-01') for n in ['BTCUSD','ETHUSD']}; add_feats(cs)
for lab,prm in [('#18',NT),('I',I),('S no brackets',dict(I,no_brackets=True)),('#18 long only',dict(NT,allow_short=False))]:
    r=run(['BTCUSD','ETHUSD'],prm,syms=cs,start=None); print('BTC+ETH 2016-09..2020',lab,fmt(stats(r['eq'],'2016-09-01')),'n',len(r['trades']),'yearly',(r['eq'].resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist())
