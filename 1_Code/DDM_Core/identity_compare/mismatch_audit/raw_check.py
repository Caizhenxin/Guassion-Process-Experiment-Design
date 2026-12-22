from relax import *
import relax as r
r.setup()
rows=[]
for i,p in enumerate(r.pp):
    t=p.raw;ix=np.asarray(p.indices)
    valid=t['omission'][ix]==0
    correct=valid&(t['side'][ix]==t['is_match'][ix])
    for subset,mask in [('holdout',p.test),('train',~p.test),('all',np.ones_like(p.test))]:
        for m in [0,1]:
            for s in [0,1]:
                hit=mask&correct&(t['is_match'][ix]==m)&(t['is_self'][ix]==s)
                rt=t['rt'][ix][hit]*1000
                rows.append([subset,i,m,s,len(rt),rt.sum(),rt.mean(),*np.quantile(rt,[.1,.5,.9])])
df=pd.DataFrame(rows,columns='subset i match self n sum mean q10 q50 q90'.split())
a=df.set_index(['subset','match','i','self'])
b=a.xs(0,level=3)-a.xs(1,level=3)
z=b.groupby(level=[0,1])[['mean','q10','q50','q90']].mean()
z['positive']=b['mean'].gt(0).groupby(level=[0,1]).sum()
q=a.groupby(level=[0,1,3]).sum();rt=q['sum']/q['n']
z['pooled']=rt.xs(0,level=2)-rt.xs(1,level=2)
print(z.round(2));z.to_csv(folder/'raw_check.csv')
