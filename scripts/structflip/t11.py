exec(open('t6.py').read().split("print('columns")[0])
NT=dict(cost=RC,faithful_adds=False,tp=()); PC={'crypto':0.0005,'equity':0.0001}
def show(lab,eq,a,extra=''):
    print(f"{lab:46s} {fmt(stats(eq,a))} | yearly {(eq[eq.index>=pd.Timestamp(a,tz='UTC')].resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist()} {extra}")
print('--- delivered QC config on his 7 tickers (2021-01 to 2026-11)')
for lab,prm in [('stop only, long only (file default)',dict(NT,allow_short=False)),('stop only, long+short',NT),('brackets as written, long only',dict(cost=RC,faithful_adds=False,allow_short=False))]:
    r=run(U,prm,syms=SY['U'],start=None); show(lab,r['eq'],'2021-01-01',f"| H1 {fmt(stats(r['eq'],'2021-01-01','2024-01-01'))} | H2 {fmt(stats(r['eq'],'2024-01-01'))} lev {r['gross'].mean():.2f}/{r['gross'].max():.2f}")
    show(lab+' + vol target',voltarget(r['eq'],gross=r['gross']),'2021-01-01')
print('--- 11-coin book (BTC ETH + 9), 2022-03 to 2026-05')
CO=['BTCUSD','ETHUSD']+A; sc={n:Sym(n,'2021-12-25','2026-06-01') for n in CO}; add_feats(sc)
for lab,prm in [('stop only, long+short, spot cost',NT),('stop only, long+short, perp cost',dict(NT,cost=PC)),('stop only, long only, spot cost',dict(NT,allow_short=False)),
                ('stop only, long only + BTC>50d gate',dict(NT,allow_short=False,gate_long='coin_up')),('stop only, L+S, risk 0.25%',dict(NT,risk=0.0025)),('brackets as written, L+S',dict(cost=RC,faithful_adds=False))]:
    r=run(CO,prm,syms=sc,start=None); show(lab,r['eq'],'2022-03-05',f"lev {r['gross'].mean():.2f}/{r['gross'].max():.2f} n={len(r['trades'])}")
    show(lab+' + vol target 10%',voltarget(r['eq'],gross=r['gross']),'2022-03-05')
bh=pd.DataFrame({n:sc[n].daily for n in CO}).pct_change().mean(axis=1); show('equal-weight hold of the 11 coins',(1+bh.fillna(0)).cumprod(),'2022-03-05')
