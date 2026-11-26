exec(open('t6.py').read().split("print('columns")[0])
import pickle
RES=pickle.load(open('/home/claude/data/R6.pkl','rb'))
I=dict(cost=RC,faithful_adds=False); S=dict(cost=RC,faithful_adds=False,no_brackets=True)
NT=dict(cost=RC,faithful_adds=False,tp=())   # stop only, no targets
print('columns: CAGR% / MaxDD% / Calmar')
line('S  BASELINE',RES['S']); line('I  BASELINE',RES['I'])
for lab,prm,post,base in [
 ('16 S + disaster stop 2x',dict(NT,stop_mult=2.0),None,'S'),
 ('17 S + position cap 20%',dict(S,max_notional=0.20),None,'S'),
 ('18 I no profit targets',NT,None,'I'),
 ('19 I at 1.0% risk',dict(I,risk=0.01),None,'I'),
 ('20 16+17',dict(NT,stop_mult=2.0,max_notional=0.20),None,'S')]:
    o=ev(prm,post); line(lab,o,RES[base]); RES[lab]=o
pickle.dump(RES,open('/home/claude/data/R8.pkl','wb'))
