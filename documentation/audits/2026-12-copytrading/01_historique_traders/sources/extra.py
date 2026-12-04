import json,numpy as np,pandas as pd
exec(open('analyze.py').read().split('res={}')[0])
OUTF=OUT+'trader_vs_index_stats.json'; S=json.load(open(OUTF))
ext={}
for u in G:
    y=series(u)
    ext[u]={'bench_URTH_stats':S[u]['bench_stats_URTH'],'trader_stats':S[u]['stats_full']}
    # excluding 2020-2021
    y2=y[[p.year not in (2020,2021) for p in y.index]]
    ext[u]['capm_URTH_ex_2020_2021']=reg(y2,R['URTH'],R['RF'])
    # since copy start (TWR, out-of-sample after selection)
    st={'leandrool':'2023-12','FundManagerZech':'2024-01','robchamow':'2024-08','petelu':'2025-08'}[u]
    y3=y[y.index>=pd.Period(st,'M')]
    ext[u]['capm_URTH_since_copy']=reg(y3,R['URTH'],R['RF']); ext[u]['since_copy_start_month']=st
    ext[u]['years_needed_t2']=(2/S[u]['capm_URTH']['ir'])**2 if S[u]['capm_URTH']['ir']>0 else None
    # best/worst month, % positive months, skew
    ext[u]['best_month']=float(y.max()); ext[u]['worst_month']=float(y.min()); ext[u]['pct_pos']=float((y>0).mean())
    ext[u]['corr_URTH']=float(pd.concat([y,R['URTH']],axis=1).dropna().corr().iloc[0,1])
    print(u, 'ex20-21', {k:round(v,3) for k,v in ext[u]['capm_URTH_ex_2020_2021'].items()})
    print('   since copy', {k:round(v,3) for k,v in ext[u]['capm_URTH_since_copy'].items()})
    print('   URTH stats', {k:round(v,3) for k,v in S[u]['bench_stats_URTH'].items()}, 'yrs t2', round(ext[u]['years_needed_t2'],1), 'corr',round(ext[u]['corr_URTH'],2), 'best/worst',round(ext[u]['best_month'],3),round(ext[u]['worst_month'],3),'pos',round(ext[u]['pct_pos'],2))
# multiple testing threshold
from math import sqrt,log
for N in (100,1000,5000): print('N',N,'E[max t]~',round(sqrt(2*log(N)),2))
json.dump(ext,open(OUT+'trader_alpha_robustness.json','w'),indent=1,default=float)
