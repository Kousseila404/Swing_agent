import sys, json, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1]); from series import S
b = pd.concat([pd.read_csv(sys.argv[2], index_col=0, parse_dates=True),pd.read_csv(sys.argv[3], index_col=0, parse_dates=True)],axis=1)
b.index=b.index.to_period('M'); br=b.pct_change()
def ols(y,Xs):
    n=len(y); X=np.c_[np.ones(n),Xs]; be,*_=np.linalg.lstsq(X,y,rcond=None); e=y-X@be
    s2=(e**2).sum()/(n-X.shape[1]); cov=s2*np.linalg.inv(X.T@X); return be, be/np.sqrt(np.diag(cov)), np.sqrt(s2*12)
print("== split-half CAPM alpha vs URTH (ann %, t) ==")
for u,(st,v) in S.items():
    idx=pd.period_range(st,periods=len(v),freq='M'); r=pd.Series(np.array(v)/100,index=idx)
    df=pd.concat([r,br['URTH'].reindex(idx)],axis=1).dropna(); df.columns=['p','m']; h=len(df)//2
    for name,part in [('H1',df.iloc[:h]),('H2',df.iloc[h:])]:
        be,t,rv=ols(part.p.values,part.m.values)
        print(u,name,str(part.index[0]),str(part.index[-1]),'alpha',round(be[0]*1200,1),'t',round(t[0],2),'beta',round(be[1],2))
print("== 2026 YTD (Jan-Nov) USD and EUR ==")
for u,(st,v) in S.items():
    idx=pd.period_range(st,periods=len(v),freq='M'); r=pd.Series(np.array(v)/100,index=idx)
    y=r[r.index.year==2026]; print(u, 'USD', round((np.prod(1+y)-1)*100,1))
y=br['URTH'][(br.index.year==2026)&(br.index.month<=11)]; ru=np.prod(1+y)-1
fx0=b['EURUSD=X'][pd.Period('2025-12','M')]; fx1=b['EURUSD=X'][pd.Period('2026-11','M')]
print('URTH USD',round(ru*100,1),'EURUSD',fx0,fx1,'fx factor',round(fx0/fx1,4))
for u,(st,v) in S.items():
    idx=pd.period_range(st,periods=len(v),freq='M'); r=pd.Series(np.array(v)/100,index=idx)
    y=r[r.index.year==2026]; print(u,'EUR',round(((np.prod(1+y))*fx0/fx1-1)*100,1))
print('URTH EUR', round(((1+ru)*fx0/fx1-1)*100,1))
print("== multi-factor: URTH + sector/style ==")
for u,f in [('petelu',['URTH','ITA']),('FundManagerZech',['URTH','XLF']),('leandrool',['URTH','IWF','IWD']),('robchamow',['URTH','IWF','IWD']),('leandrool',['URTH','MTUM']),('petelu',['URTH','ITA','MTUM'])]:
    st,v=S[u]; idx=pd.period_range(st,periods=len(v),freq='M'); r=pd.Series(np.array(v)/100,index=idx)
    df=pd.concat([r]+[br[x].reindex(idx) for x in f],axis=1).dropna()
    be,t,rv=ols(df.iloc[:,0].values,df.iloc[:,1:].values)
    print(u,f,'alpha',round(be[0]*1200,1),'t',round(t[0],2),'betas',np.round(be[1:],2),'resid',round(rv*100,1))
