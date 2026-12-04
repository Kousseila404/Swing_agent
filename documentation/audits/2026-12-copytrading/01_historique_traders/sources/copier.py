import json, pandas as pd, numpy as np
OUT='/home/swing/swingquant/documentation/audits/2026-12-copytrading/01_historique_traders/'
G=json.load(open(OUT+'trader_gain_history_2026-12-04.json'))['traders']
d=pd.read_csv('idx_daily.csv',index_col=0,parse_dates=True).ffill()
mir={ # source: execute-read POST /api/v1/trading/info/aggregate-portfolio 2026-12-04T10:35Z
 'leandrool':dict(mirrorId=8866909,net_funding=1555.0,withdrawals=0.0,value=1771.70,positions_pnl=201.97,closed_pnl=293.80,active_margin=1569.73,cash=1.24,start='2023-12-01',start_evidence='plus ancienne position ouverte du mirror (id 2568056425/26, GOOG ouverte 2023-12-01T19:02Z)'),
 'FundManagerZech':dict(mirrorId=8878024,net_funding=1500.0,withdrawals=0.0,value=1695.20,positions_pnl=103.34,closed_pnl=294.82,active_margin=1591.86,cash=76.26,start='2023-12-04',start_evidence='plus ancienne position id 2570169050 (entre 2023-12-01 et 2024-02-16) + interpolation mirrorId (≈ 4 j après 8866909)'),
 'robchamow':dict(mirrorId=9495062,net_funding=1000.0,withdrawals=0.0,value=1240.65,positions_pnl=230.27,closed_pnl=388.70,active_margin=1010.38,cash=1.42,start='2024-07-05',start_evidence='plus ancienne position (AXP id 2759942551 ouverte 2024-07-05T13:31Z) ; interpolation mirrorId → 2024-07-04'),
 'petelu':dict(mirrorId=10567953,net_funding=1043.33,withdrawals=0.0,value=1175.92,positions_pnl=113.85,closed_pnl=137.14,active_margin=1062.07,cash=17.86,start='2025-07-07',start_evidence='lot de positions ouvertes simultanément 2025-07-07T13:47Z (ids 3062568155…, copie des positions existantes)'),
}
END=pd.Timestamp('2026-12-03')
res={}
def cum_daily(col,s,e):
    x=d[col].dropna(); a=x[x.index<pd.Timestamp(s)].iloc[-1]; b=x[x.index<=e].iloc[-1]; return b/a-1
for u,m in mir.items():
    s=pd.Timestamp(m['start']); yrs=(pd.Timestamp('2026-12-04')-s).days/365.25
    gain=m['value']-m['net_funding']; r=gain/m['net_funding']
    ann=(1+r)**(1/yrs)-1
    # trader over same window from monthly series (start month included fully)
    ser={mm['month']:mm['gain_pct']/100 for mm in G[u]['monthly']}
    months=[k for k in ser if k>=m['start'][:7]]
    tr=np.prod([1+ser[k] for k in months])-1
    tr_ann=(1+tr)**(1/yrs)-1
    fx0=d['EURUSD=X'].dropna(); fx_s=fx0[fx0.index<s].iloc[-1]; fx_e=fx0.iloc[-1]
    r_eur=(m['value']/fx_e)/(m['net_funding']/fx_s)-1
    idx={c:cum_daily(c,s,END) for c in ['URTH','SPY','ACWI','QQQ','IWN','VWCE.DE','IWDA.AS','DFNS.L','RHM.DE']}
    idx_ann={c:(1+v)**(1/yrs)-1 for c,v in idx.items()}
    # VWCE in USD
    vw_usd=(1+idx['VWCE.DE'])*fx_e/fx_s-1
    res[u]=dict(**m,years=round(yrs,3),copier_gain_usd=round(gain,2),copier_return_usd=r,copier_return_ann_usd=ann,
       copier_return_eur=r_eur,copier_return_ann_eur=(1+r_eur)**(1/yrs)-1,
       residual_not_in_positions_pnl=round(m['active_margin']-m['net_funding'],2),
       trader_return_same_window=tr,trader_return_ann=tr_ann,months_used=f'{months[0]}..{months[-1]}',
       index_return_same_window=idx,index_return_ann=idx_ann,VWCE_in_USD=vw_usd,EURUSD_start=fx_s,EURUSD_end=fx_e,
       gap_copier_minus_trader=r-tr, copier_minus_URTH=r-idx['URTH'], copier_eur_minus_VWCE=r_eur-idx['VWCE.DE'])
tot_f=sum(m['net_funding'] for m in mir.values()); tot_v=sum(m['value'] for m in mir.values())
res['_total']=dict(net_funding=tot_f,value=tot_v,gain=tot_v-tot_f,ret=(tot_v-tot_f)/tot_f,sum_closed_pnl=sum(m['closed_pnl'] for m in mir.values()),sum_positions_pnl=sum(m['positions_pnl'] for m in mir.values()),sum_residual=sum(m['active_margin']-m['net_funding'] for m in mir.values()))
res['_note']='Rendement copieur = (valeur liquidative du mirror − financement net)/financement net. Hypothèse : tout le financement versé à la date de début (dépôts additionnels non datés : mirrorDepositTotal = initialInvestment + depositSummary, ventilation non exposée). Indices : rendements totaux (yfinance auto_adjust) du dernier cours avant la date de début au 2026-12-03.'
json.dump(res,open(OUT+'copier_real_results_2026-12-04.json','w'),indent=1,default=float)
for u,v in res.items():
    if u.startswith('_'): print(u,v); continue
    print(f"\n{u} start {v['start']} yrs {v['years']} copier {v['copier_return_usd']:.3f} (ann {v['copier_return_ann_usd']:.3f}) EUR {v['copier_return_eur']:.3f} (ann {v['copier_return_ann_eur']:.3f}) | trader {v['trader_return_same_window']:.3f} (ann {v['trader_return_ann']:.3f}) {v['months_used']}")
    print('  idx', {k:round(x,3) for k,x in v['index_return_same_window'].items()}, 'VWCE_usd',round(v['VWCE_in_USD'],3))
    print('  idx ann', {k:round(x,3) for k,x in v['index_return_ann'].items()})
