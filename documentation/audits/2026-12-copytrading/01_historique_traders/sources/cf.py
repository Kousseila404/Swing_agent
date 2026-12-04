import json,pandas as pd,numpy as np
OUT='/home/swing/swingquant/documentation/audits/2026-12-copytrading/01_historique_traders/'
E=json.load(open(OUT+'copier_effective_deposit_date.json')); C=json.load(open(OUT+'copier_real_results_2026-12-04.json'))
d=pd.read_csv('idx_daily.csv',index_col=0,parse_dates=True).ffill()
def growth(col,month):
    x=d[col].dropna(); s=pd.Timestamp(month+'-01'); a=x[x.index<s].iloc[-1]; return x.iloc[-1]/a
def growth_eur_vwce(month): return growth('VWCE.DE',month)
fx=d['EURUSD=X'].dropna()
out={}
for u,e in E.items():
    k1,k2,g1,g2=e['effective_single_deposit_month']; t=e['target_multiple']
    w=(t-g2)/(g1-g2)  # weight on k1
    cf={c:w*growth(c,k1)+(1-w)*growth(c,k2) for c in ['URTH','SPY','QQQ','IWN','DFNS.L']}
    # EUR view: copier in EUR vs VWCE EUR
    fx1=fx[fx.index<pd.Timestamp(k1+'-01')].iloc[-1]; fx2=fx[fx.index<pd.Timestamp(k2+'-01')].iloc[-1]; fxe=fx.iloc[-1]
    cop_eur=w*(t*fx1/fxe)+(1-w)*(t*fx2/fxe)
    vw=w*growth_eur_vwce(k1)+(1-w)*growth_eur_vwce(k2)
    nf=C[u]['net_funding']
    out[u]=dict(weight_on_first_month=w,months=(k1,k2),copier_multiple_usd=t,index_multiple_same_flows=cf,
       copier_multiple_eur_approx=cop_eur,VWCE_multiple_eur_same_flows=vw,
       copier_value_usd=C[u]['value'],counterfactual_URTH_value_usd=nf*cf['URTH'],shortfall_vs_URTH_usd=C[u]['value']-nf*cf['URTH'])
    print(u,k1,k2,round(w,2),'copier',round(t,3),{c:round(v,3) for c,v in cf.items()},'EUR copier',round(cop_eur,3),'VWCE',round(vw,3),'shortfall$',round(out[u]['shortfall_vs_URTH_usd'],1))
tot=sum(v['shortfall_vs_URTH_usd'] for v in out.values()); print('total shortfall vs URTH $',round(tot,1))
out['_total_shortfall_vs_URTH_usd']=tot
out['_method']="Hypothèse : suivi copieur ≈ trader (vérifié sur 2 semaines, écart ≤0,6 pt). Le multiple réel valeur/financement est reproduit par un dépôt unique réparti entre deux mois adjacents (date effective) ; le contrefactuel applique les mêmes dates à l'indice. Approximation : les vraies dates/montants de dépôts ne sont pas exposés par l'API."
json.dump(out,open(OUT+'copier_vs_index_counterfactual.json','w'),indent=1,default=float)
