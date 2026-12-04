import json,pandas as pd,numpy as np
OUT='/home/swing/swingquant/documentation/audits/2026-12-copytrading/01_historique_traders/'
G=json.load(open(OUT+'trader_gain_history_2026-12-04.json'))['traders']
C=json.load(open(OUT+'copier_real_results_2026-12-04.json'))
d=pd.read_csv('idx_daily.csv',index_col=0,parse_dates=True).ffill()
res={}
for u in ['leandrool','FundManagerZech','robchamow','petelu']:
    m=C[u]; target=m['value']/m['net_funding']
    ser=[(x['month'],1+x['gain_pct']/100) for x in G[u]['monthly'] if x['month']>=m['start'][:7]]
    # growth from start of month k to now
    rows=[]
    for i,(k,_) in enumerate(ser):
        g=np.prod([f for _,f in ser[i:]]); rows.append((k,g))
    # find month where growth crosses target (interpolate)
    eff=None
    for (k1,g1),(k2,g2) in zip(rows,rows[1:]):
        if (g1-target)*(g2-target)<=0:
            eff=(k1,k2,g1,g2); break
    print(u,'target',round(target,3),'growth from copy start',round(rows[0][1],3),'eff between',eff)
    print('   ', [(k,round(g,3)) for k,g in rows])
    res[u]=dict(target_multiple=target,growth_trader_from_copy_start=rows[0][1],effective_single_deposit_month=eff,trader_growth_by_start_month=rows)
json.dump(res,open(OUT+'copier_effective_deposit_date.json','w'),indent=1,default=float)
