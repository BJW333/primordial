from r3lib import *
SY=mk('4h'); REG={k:feats3(SY[k]) for k in SY}
def ev(prm, post=None):
    out={}
    for k in NM:
        r=run(NM[k],prm,syms=SY[k],start=None); eq=r['eq']
        if post is not None: eq=post(eq,r,k)
        out.update(cal(eq,k)); out['eq'+k]=eq; out['r'+k]=r
    return out
b=ev(N); line('N  BASELINE',b)
r=b['rU']; ex=r['expo']; w=slice(pd.Timestamp('2026-01-28',tz='UTC'),pd.Timestamp('2026-03-22',tz='UTC'))
px=pd.DataFrame({n:SY['U'][n].daily for n in U}).ffill(); px.index=px.index.as_unit('ns'); ret=px.pct_change().reindex(ex.index)
con=(ex.shift(1)*ret)[w].sum()*100; print('Jan28-Mar22 2026 mark-to-market by symbol (% of equity):',con.round(1).to_dict()); print('exposure at peak:',ex.loc[pd.Timestamp('2026-01-28',tz='UTC')].round(2).to_dict())
print('--- round 3b')
RES={'N':b}
for lab,m,sc in [('B1 no zone entries, coins only',dict(zone_coin=False),'coin'),('B2 structure trail, coins only',dict(trail_coin=True),'coin'),
                 ('B3 scale-free risk dial',dict(rel_dial=True),'all'),('B4 constant-risk trim',dict(vol_trim=0.25),'all'),
                 ('B5 weight cap 30% rebalanced',dict(w_cap=0.30),'all'),('B6 profit ratchet 5R / half',dict(ratchet=5.0),'all')]:
    o=ev(dict(N,**m)); line(lab,o,b,sc); RES[lab]=o
    print('      trims:',sum((st_.trades and 0) or 0 for st_ in o['rU']['states']), 'U yearly',(o['eqU'][o['eqU'].index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('YE').last().pct_change()*100).round(0).dropna().astype(int).tolist())
pickle.dump({k:{kk:vv for kk,vv in v.items() if not kk.startswith('r')} for k,v in RES.items()},open(D+'R14.pkl','wb'))
