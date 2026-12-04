import sys, json, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1]); from series import S, YEARLY
b = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True)
b.index = b.index.to_period('M')
br = b.pct_change()
out = {}
for u,(start,vals) in S.items():
    idx = pd.period_range(start, periods=len(vals), freq='M')
    r = pd.Series(np.array(vals)/100, index=idx)
    # check yearly compounding
    chk = {y: round((np.prod(1+r[r.index.year==y])-1)*100,2) for y in YEARLY[u]}
    res = {"start":str(idx[0]),"end":str(idx[-1]),"n_months":len(r),"yearly_check":{y:(chk[y],YEARLY[u][y]) for y in YEARLY[u]}}
    for bn in ['URTH','ACWI','SPY','QQQ']:
        m = br[bn].reindex(idx)
        df = pd.concat([r,m],axis=1).dropna(); df.columns=['p','m']
        n=len(df); X=np.c_[np.ones(n),df.m]; beta,*_=np.linalg.lstsq(X,df.p,rcond=None)
        resid=df.p-X@beta; s2=resid.var(ddof=2); cov=s2*np.linalg.inv(X.T@X)
        a_m=beta[0]; t_a=a_m/np.sqrt(cov[0,0])
        ex=df.p-df.m; te=ex.std(ddof=1)*np.sqrt(12); exa=ex.mean()*12
        t_ex=ex.mean()/(ex.std(ddof=1)/np.sqrt(n))
        te_resid=np.sqrt(s2*12)
        ir=a_m*12/te_resid
        res[bn]={"beta":round(beta[1],2),"alpha_ann_pct":round(a_m*12*100,1),"t_alpha":round(t_a,2),
          "resid_vol_ann_pct":round(te_resid*100,1),"IR":round(ir,2),"years_for_t2_at_this_IR":round((2/ir)**2,1) if ir>0 else None,
          "excess_vs_bench_ann_pct":round(exa*100,1),"TE_ann_pct":round(te*100,1),"t_excess":round(t_ex,2),
          "cagr_trader_pct":round(((np.prod(1+df.p))**(12/n)-1)*100,1),"cagr_bench_pct":round(((np.prod(1+df.m))**(12/n)-1)*100,1),
          "vol_trader_pct":round(df.p.std()*np.sqrt(12)*100,1),"vol_bench_pct":round(df.m.std()*np.sqrt(12)*100,1)}
    out[u]=res
print(json.dumps(out,indent=1))
