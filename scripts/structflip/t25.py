from r4lib import *
L=pickle.load(open(D+'L1.pkl','rb')); V=pickle.load(open(D+'V_eq.pkl','rb')); DIPc=dip_series(realistic=False)
eq=add_sleeve(L['eq'],DIPc); s=stats(eq,'2021-01-01'); m=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('ME').last().pct_change().dropna()
print('v3 default + liquid-coin sleeve (L1):',fmt(s),'| H1',fmt(stats(eq,'2021-01-01','2024-01-01')),'| H2',fmt(stats(eq,'2024-01-01')),f"| months up {(m>0).mean()*100:.0f}% worst {m.min()*100:.1f}%")
print(yearly(eq,r=dict(trades=L['trades'],gross=L['gross'])).round(2).to_string(index=False))
b=V['v3 file default (long only)']; print('v3 default:',fmt(stats(b,'2021-01-01')),'| H1',fmt(stats(b,'2021-01-01','2024-01-01')),'| H2',fmt(stats(b,'2024-01-01')))
me=pd.read_pickle(D+'monthly_curves.pkl'); me['v3 + liquid coins']=eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')].resample('ME').last()/eq[eq.index>=pd.Timestamp('2020-12-31',tz='UTC')].iloc[0]*100
q=me.iloc[::3]; print(q.round(0).astype(int).to_string())
print(me.iloc[-1].round(0).to_dict())
