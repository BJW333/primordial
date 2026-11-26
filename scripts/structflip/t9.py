exec(open('t6.py').read().split("print('columns")[0])
import pickle
RES=pickle.load(open('/home/claude/data/R8.pkl','rb'))
I=dict(cost=RC,faithful_adds=False); S=dict(cost=RC,faithful_adds=False,no_brackets=True); NT=dict(cost=RC,faithful_adds=False,tp=())
print('columns: CAGR% / MaxDD% / Calmar')
chk=ev(I); line('I baseline (recheck after engine edit)',chk)
print('--- fragility: I baseline and #18, his 7 tickers + outside sets')
for bl,bp in [('I',I),('18',NT)]:
    for lab,m in [('swing 6',dict(swing=6)),('swing 8',dict(swing=8)),('swing 12',dict(swing=12)),('swing 14',dict(swing=14)),
              ('fib .50-.618',dict(fib_start=0.5,fib_end=0.618)),('fib .618-.786',dict(fib_start=0.618,fib_end=0.786)),
              ('stop 1 ATR',dict(sl_atr=1.0)),('stop 3 ATR',dict(sl_atr=3.0))]:
        o=ev(dict(bp,**m)); line(f'{bl} {lab}',o)
print('--- combinations (run once)')
def ev2(prm, posts, sets=('U','E','A')):
    out={}
    for k in sets:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if 'dip' in posts: eq=dip_sleeve(eq)
        if 'vt' in posts: eq=voltarget(eq,gross=r['gross']+0.6)
        if k=='U': out['U']=stats(eq,ST[k]); out['H1']=stats(eq,ST[k],'2024-01-01'); out['H2']=stats(eq,'2024-01-01'); out['eq']=eq; out['r']=r
        else: out[k]=stats(eq,ST[k])
    return out
C={}
for lab,prm,posts in [('C1 I + dip sleeve',I,['dip']),('C2 #18 + dip sleeve',NT,['dip']),('C3 #18 + dip + vol target',NT,['dip','vt']),
                      ('C4 #18 long only + dip',dict(NT,allow_short=False),['dip']),('C5 #18 long only + dip + vt',dict(NT,allow_short=False),['dip','vt']),
                      ('C6 I long only + dip',dict(I,allow_short=False),['dip']),('C7 S + dip + vol target',S,['dip','vt'])]:
    o=ev2(prm,posts); line(lab,o); C[lab]=o
    print('     yearly %', (o['eq'].resample('YE').last().pct_change()*100).round(1).dropna().tolist())
pickle.dump({k:v['eq'] for k,v in C.items()},open('/home/claude/data/C.pkl','wb'))
