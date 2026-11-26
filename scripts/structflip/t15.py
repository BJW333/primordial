from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
DIP=dip_series()
def ev(prm, tb=False, dip=False, vt=False):
    out={}
    for k in NM:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if tb: eq=add_sleeve(eq,tbill_ret(r))
        if dip: eq=add_sleeve(eq,DIP)
        if vt: eq=voltarget(eq,gross=r['gross']+(0.6 if dip else 0))
        out.update(cal(eq,k)); out['eq'+k]=eq; out['r'+k]=r
    return out
def detail(lab,o):
    eq=o['eqU']; eq=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')]; m=eq.resample('ME').last().pct_change().dropna()
    y=(eq.resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist(); y0=round((eq[eq.index.year==2021].iloc[-1]/eq.iloc[0]-1)*100)
    g=o['rU']['gross']; print(f"      years 2021-26: {[y0]+y} | worst month {m.min()*100:.1f}% | months up {(m>0).mean()*100:.0f}% | avg/max gross {g.mean():.2f}/{g.max():.2f} | trades {len(o['rU']['trades'])}")
b=ev(N); line('N  BASELINE',b); detail('N',b)
c1=ev(dict(N,giveback=6.0)); line('C1 give-back limit 6R',c1,b); detail('C1',c1)
t=c1['rU']['trades']; print('      exits:',t.exit.value_counts().to_dict(),'| give-back exits by symbol:',t[t.exit=='giveback'].groupby('sym').size().to_dict())
up=c1['H1']['calmar']>b['H1']['calmar'] and c1['H2']['calmar']>b['H2']['calmar']; keep=up and all(c1[k]['calmar']>=b[k]['calmar'] for k in 'EAP')
print('C1 passes rule:',keep,'| better in both his halves:',up)
RULE=dict(N,trail_coin=True); 
if keep: RULE['giveback']=6.0
GUESS=dict(RULE,zone_coin=False,risk_dial=0.10)
if up: GUESS['giveback']=6.0
print('RULE params:',{k:v for k,v in RULE.items() if k not in N}); print('GUESS params:',{k:v for k,v in GUESS.items() if k not in N})
print('--- builds (each once)')
OUT={}
for lab,prm,kw in [('RULE build (B2 + T-bills'+(' + C1)' if keep else ')'),RULE,dict(tb=True)),
                   ('GUESS build',GUESS,dict(tb=True,dip=True)),
                   ('  GUESS without dip sleeve',GUESS,dict(tb=True)),
                   ('  GUESS without risk dial',dict(GUESS,risk_dial=None),dict(tb=True,dip=True)),
                   ('  GUESS without give-back limit',dict(GUESS,giveback=None),dict(tb=True,dip=True)),
                   ('  GUESS, stocks long only',dict(GUESS,allow_short=False),dict(tb=True,dip=True)),
                   ('ref: N + dip + overlay vol target (rd 2 style)',N,dict(dip=True,vt=True))]:
    o=ev(prm,**kw); line(lab,o,b); detail(lab,o); OUT[lab]=o
print('--- swing-length spread (his 7): yearly return / worst drop / Calmar')
for lab,prm,kw in [('N',N,{}),('RULE',RULE,dict(tb=True)),('GUESS',GUESS,dict(tb=True,dip=True))]:
    row=[]
    for sw in (6,8,10,12,14):
        r=run(U,dict(prm,swing=sw),syms=SY['U'],start=None); eq=r['eq']
        if kw.get('tb'): eq=add_sleeve(eq,tbill_ret(r))
        if kw.get('dip'): eq=add_sleeve(eq,DIP)
        s=stats(eq,'2021-01-01'); row.append(f"sw{sw}: {s['cagr']*100:4.1f}/{s['maxdd']*100:5.1f}/{s['calmar']:4.2f}")
    print(f"  {lab:6s}", ' | '.join(row))
pickle.dump({k:v['eqU'] for k,v in OUT.items()}|{'N':b['eqU'],'C1':c1['eqU']},open(D+'R15.pkl','wb'))
pickle.dump(dict(RULE=RULE,GUESS=GUESS),open(D+'builds.pkl','wb'))
