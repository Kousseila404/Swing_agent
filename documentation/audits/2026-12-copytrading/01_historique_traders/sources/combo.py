exec(open('analyze.py').read().split('res={}')[0])
w={'leandrool':1771.70,'FundManagerZech':1695.20,'robchamow':1240.65,'petelu':1175.92}
tw=sum(w.values()); w={k:v/tw for k,v in w.items()}
Y=pd.concat({u:series(u) for u in w},axis=1).dropna()
port=(Y*pd.Series(w)).sum(axis=1)
o={'weights':w,'period':f'{port.index[0]}..{port.index[-1]}','stats':stats(port),'URTH_stats':stats(R['URTH'].reindex(port.index)),'capm_URTH':reg(port,R['URTH'],R['RF']),
   'capm_URTH_since_2024':reg(port[port.index>=pd.Period('2024-01','M')],R['URTH'],R['RF']),'corr_matrix':Y.corr().round(2).to_dict()}
yr={}
for yy in sorted(set(p.year for p in port.index)):
    m=[p for p in port.index if p.year==yy]; yr[yy]={'copies_mix':float((1+port[m]).prod()-1),'URTH':float((1+R['URTH'].reindex(m)).prod()-1)}
o['yearly']=yr
json.dump(o,open(OUT+'copies_mix_portfolio_stats.json','w'),indent=1,default=float)
print(o['period'],{k:round(v,3) for k,v in o['stats'].items()},{k:round(v,3) for k,v in o['URTH_stats'].items()})
print({k:round(v,3) for k,v in o['capm_URTH'].items()}); print({k:round(v,3) for k,v in o['capm_URTH_since_2024'].items()})
print(Y.corr().round(2)); print({k:{a:round(b,3) for a,b in v.items()} for k,v in yr.items()})
