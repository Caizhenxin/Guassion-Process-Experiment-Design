from pathlib import Path
import runpy,sys
import numpy as np,pandas as pd
dest=Path(__file__).resolve().parent
ref=dest.parents[1]/'05_交付件/_tools/ppc_v57.py'
sys.path.insert(0,str(ref.parents[3]/'1_Code/DDM_Core'))
import stage8
original=stage8.ppc_table
records=[]
def capture(obs,design,*args,**kw):
    sims=[obs]
    sample=stage8.sample_ppc
    def tap(*a,**k):
        x=sample(*a,**k)
        sims.append(x)
        return x
    stage8.sample_ppc=tap
    try: result=original(obs,design,*args,**kw)
    finally: stage8.sample_ppc=sample
    assert len(sims)==21
    records.append((design,np.stack([x['omission'] for x in sims]).astype(bool),np.stack([x['rt'] for x in sims])))
    return result
stage8.ppc_table=capture
env=runpy.run_path(str(ref))
stage8.ppc_table=original
import json,itertools,warnings
old=pd.DataFrame(sum(json.loads((env['d']/'v54_29/ppc_29.json').read_text(encoding='utf8')).values(),[]))
print(old.groupby(old.n_flipped>0).omission_rate_diff.agg(['size','mean']),old[['omission_rate_obs','omission_rate_pred','rt_p90_diff']].mean())
old.groupby(old.n_flipped>0).agg(n=('group','size'),obs=('omission_rate_obs','mean'),pred=('omission_rate_pred','mean'),delta=('omission_rate_diff','mean'),p90_delta=('rt_p90_diff','mean')).to_csv(dest/'legacy.csv')
groups=env['fits']['groups']
rows=[]
for j,((design,om,rt),g) in enumerate(zip(records,env['df'].query("stat=='omission_rate'").group)):
    z=pd.DataFrame(design)
    dims=['W','T','is_self','is_match']
    for col in dims[:2]:
        if z[col].max()<10:z[col]=(1000*z[col]).round().astype(int)
    rt=np.where(om|~np.isfinite(rt),np.nan,rt*1000)
    for keys in [[]]+[[k] for k in dims]+[dims]:
        total=np.zeros(21)
        for val,ix in (z.groupby(keys).indices.items() if keys else [('all',np.arange(len(z)))]):
            a=om[:,ix].mean(1)*100
            total+=a*len(ix)/len(z)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                b=np.nanpercentile(rt[:,ix],90,axis=1)
                p=np.nanmean(b[1:])
            rows.append([j,g,groups[str(g)]['converged'],'+'.join(keys) or 'all',str(tuple(map(int,val))) if isinstance(val,tuple) else str(val),len(ix),a[0],a[1:].mean(),a[1:].mean()-a[0],b[0],p,p-b[0],np.isfinite(b[1:]).sum()])
        np.testing.assert_allclose(total,om.mean(1)*100)
f=pd.DataFrame(rows,columns='id g strict axis level trials obs pred pp rt_obs rt_pred ms draws'.split())
for stat,c,k in [('omission_rate','pp',100),('rt_p90','ms',1000)]:
    np.testing.assert_allclose(f[f.axis=='all'][c],env['df'][env['df'].stat==stat]['diff']*k,atol=1e-7)
    np.testing.assert_allclose(f[f.axis=='all']['obs' if k==100 else 'rt_obs'],old[stat+'_obs']*k)
def summary(u):
    v=u.dropna(subset=['ms'])
    return dict(n=len(u),paired=len(v),min_draws=u.draws.min(),**u[['trials','obs','pred','pp','rt_obs','rt_pred','ms']].mean(),over=sum(v.pp>0),slow=sum(v.ms>0),both=sum((v.pp>0)&(v.ms>0)),over_fast=sum((v.pp>0)&(v.ms<0)),r=v.pp.corr(v.ms) if len(v)>2 else np.nan)
tab=pd.DataFrame([dict(scope=s,axis=a,level=l,**summary(u)) for s,t in [('all',f),('strict',f[f.strict]),('other',f[~f.strict])]+[(str(g),f[(f.g==g)&(f.axis=='all')]) for g in range(1,5)] for (a,l),u in t.groupby(['axis','level'])])
assert tab.n.min()>=6 and len(tab.query("scope=='all'"))==60
tab.to_csv(dest/'summary.csv',index=False)
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei']
w=tab.query("scope=='all' and axis=='W'").copy()
w['W']=w.level.astype(float).astype(int)
w=w.sort_values('W')
fig,ax=plt.subplots(figsize=(7,4))
for i,(c,label,color) in enumerate([('obs','观测','#245271'),('pred','预测','#ca602d')]):
    bars=ax.bar(np.arange(len(w))+(i-.5)*.36,w[c],.36,label=label,color=color)
    ax.bar_label(bars,fmt='%.2f',padding=3)
ax.set(xticks=range(len(w)),xticklabels=w.W,xlabel='响应窗口 W（ms）',ylabel='遗漏率（%）',ylim=(0,w.pred.max()*1.25),title='M-T3 条件预测与观测遗漏率（29 人等权）')
ax.legend()
fig.tight_layout()
fig.savefig(dest/'W.png',dpi=300)

