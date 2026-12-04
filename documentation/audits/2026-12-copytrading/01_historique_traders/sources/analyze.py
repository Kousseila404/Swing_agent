import json, numpy as np, pandas as pd
OUT='/home/swing/swingquant/documentation/audits/2026-12-copytrading/01_historique_traders/'
G=json.load(open(OUT+'trader_gain_history_2026-12-04.json'))['traders']
idx=pd.read_csv('idx_monthly.csv',index_col=0,parse_dates=True)
dfn=pd.read_csv('def_monthly.csv',index_col=0,parse_dates=True)
idx.index=idx.index.to_period('M'); dfn.index=dfn.index.to_period('M')
R=idx.pct_change()
# defense basket in USD
eu=dfn['EURUSD=X'] if 'EURUSD=X' in dfn else idx['EURUSD=X'].reindex(dfn.index)
eurusd=idx['EURUSD=X'].reindex(dfn.index)
gbpusd=eurusd/dfn['EURGBP=X']; sekusd=eurusd/dfn['EURSEK=X']
px={}
for s in ['RHM.DE','SAF.PA','LDO.MI','HO.PA','AIR.PA']: px[s]=dfn[s]*eurusd
for s in ['BA.L','RR.L']: px[s]=dfn[s]*gbpusd
px['SAAB-B.ST']=dfn['SAAB-B.ST']*sekusd
P=pd.DataFrame(px); R['DEF_EU_EW']=P.pct_change().mean(axis=1)
R['RHM_USD']=P['RHM.DE'].pct_change()
rf=(dfn['^IRX'].shift(1)/100/12).reindex(R.index)
R['RF']=rf.fillna(0.0003)
R['EURUSD']=idx['EURUSD=X'].pct_change()
def series(u):
    s=pd.Series({pd.Period(m['month'],'M'):m['gain_pct']/100 for m in G[u]['monthly']})
    return s.iloc[1:-1]  # drop partial first month and Dec-2026 MTD
def stats(r):
    n=len(r); cagr=(1+r).prod()**(12/n)-1; vol=r.std()*np.sqrt(12)
    w=(1+r).cumprod(); dd=(w/w.cummax()-1).min()
    return dict(n_months=n,cagr=cagr,vol=vol,maxdd_monthly=dd)
def reg(y,x,rf):
    df=pd.concat([y,x,rf],axis=1,keys=['y','x','rf']).dropna()
    Y=(df.y-df.rf).values; X=np.column_stack([np.ones(len(df)),(df.x-df.rf).values])
    b,res,_,_=np.linalg.lstsq(X,Y,rcond=None); e=Y-X@b; n=len(Y)
    s2=e@e/(n-2); cov=s2*np.linalg.inv(X.T@X); se=np.sqrt(np.diag(cov))
    # Newey-West 3 lags
    L=3; Xe=X*e[:,None]; S=Xe.T@Xe
    for l in range(1,L+1):
        w=1-l/(L+1); G_=Xe[l:].T@Xe[:-l]; S+=w*(G_+G_.T)
    XtXi=np.linalg.inv(X.T@X); covnw=XtXi@S@XtXi; senw=np.sqrt(np.diag(covnw))
    te=e.std(ddof=2)*np.sqrt(12)
    r2=1-e@e/((Y-Y.mean())@(Y-Y.mean()))
    return dict(n=n,alpha_ann=b[0]*12,alpha_se_ann=se[0]*12,t_alpha=b[0]/se[0],t_alpha_nw=b[0]/senw[0],beta=b[1],r2=r2,tracking_error=te,ir=b[0]*12/te)
def reg2(y,X1,X2,rf):
    df=pd.concat([y,X1,X2,rf],axis=1,keys=['y','a','b','rf']).dropna()
    Y=(df.y-df.rf).values; X=np.column_stack([np.ones(len(df)),df.a-df.rf,df.b-df.rf])
    b,_,_,_=np.linalg.lstsq(X,Y,rcond=None); e=Y-X@b; n=len(Y)
    cov=(e@e/(n-3))*np.linalg.inv(X.T@X); se=np.sqrt(np.diag(cov))
    return dict(n=n,alpha_ann=b[0]*12,t_alpha=b[0]/se[0],betas=list(b[1:]))
bench={'leandrool':['URTH','SPY','QQQ'],'FundManagerZech':['URTH','SPY','IWN'],'robchamow':['URTH','SPY','QQQ'],'petelu':['URTH','DEF_EU_EW','RHM_USD']}
res={}
for u in G:
    y=series(u); st=stats(y)
    out={'stats_full':st,'start':str(y.index[0]),'end':str(y.index[-1])}
    for b in bench[u]:
        out['capm_'+b]=reg(y,R[b],R['RF'])
        xb=R[b].reindex(y.index).dropna(); out['bench_stats_'+b]=stats(xb)
    if u=='petelu': out['2f_URTH_DEF']=reg2(y,R['URTH'],R['DEF_EU_EW'],R['RF'])
    if u in('leandrool','robchamow'): out['2f_SPY_QQQ']=reg2(y,R['SPY'],R['QQQ'],R['RF'])
    if u=='FundManagerZech': out['2f_SPY_IWN']=reg2(y,R['SPY'],R['IWN'],R['RF'])
    # halves persistence vs URTH
    h=len(y)//2
    out['capm_URTH_first_half']=reg(y.iloc[:h],R['URTH'],R['RF']); out['capm_URTH_second_half']=reg(y.iloc[h:],R['URTH'],R['RF'])
    out['first_half']=f'{y.index[0]}..{y.index[h-1]}'; out['second_half']=f'{y.index[h]}..{y.index[-1]}'
    # last 24 / 36 months
    out['capm_URTH_last24']=reg(y.iloc[-24:],R['URTH'],R['RF'])
    # yearly table vs indices (calendar years full)
    yr={}
    for Y in sorted(set(p.year for p in y.index)):
        m=[p for p in y.index if p.year==Y]
        row={'trader':(1+y[m]).prod()-1,'months':len(m)}
        for b in ['URTH','SPY','QQQ','IWN','ACWI','DEF_EU_EW']:
            rb=R[b].reindex(m).dropna()
            if len(rb)==len(m): row[b]=(1+rb).prod()-1
        rb=R['EURUSD'].reindex(m); row['EURUSD_chg']=(1+rb).prod()-1
        yr[str(Y)]=row
    out['yearly_vs_index']=yr
    res[u]=out
json.dump(res,open(OUT+'trader_vs_index_stats.json','w'),indent=1,default=float)
for u,o in res.items():
    s=o['stats_full']; print('\n==',u,o['start'],o['end'],{k:round(v,3) for k,v in s.items()})
    for k,v in o.items():
        if k.startswith('capm') or k.startswith('2f'): print(' ',k,{a:(round(b,3) if isinstance(b,float) else b) for a,b in v.items()})
    for Y,r in o['yearly_vs_index'].items(): print('  ',Y,{a:round(b,3) for a,b in r.items()})
