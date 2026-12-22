from identity import *
import identity as I
init()
rows=[]
for f in sorted(out.glob('*.json')):
    d=json.loads(f.read_text())
    if d['model']!='T2':continue
    for i,(p,x) in enumerate(zip([p for p in I.people if p.group==d['group']],d['x'])):
        ll=p.evaluate(np.array(x),192,.0008)
        ix=np.array(p.indices)
        assert np.isclose(ll[p.test].sum(),d['scores'][i][-1][-1])
        for m in [0,1]:
            for om in [0,1]:
                ok=p.test & (p.raw['is_match'][ix]==m) & (p.raw['omission'][ix]==om)
                rows.append([d['group'],i,m,om,d['kind'],ll[ok].sum()])
df=pd.DataFrame(rows,columns='group i match omitted kind score'.split())
z=df.pivot_table(index=['match','omitted'],columns='kind',values='score',aggfunc='sum')
z['add_z']=z.both-z.v;z['add_v']=z.both-z.z
print(z);z.to_csv(root/'score_parts.csv')
w=df.pivot_table(index=['group','i'],columns='kind',values='score',aggfunc='sum')
for key in ['v','z']:
    diff=w.both-w[key]
    print(key,'leave-one-person score range',diff.sum()-diff.max(),diff.sum()-diff.min())
a=pd.concat([pd.read_csv(f) for f in (root/'cells').glob('*T2_both.csv')])
t=a.groupby(['g','i','match','self'])[['obs_crt','obs_correct','correct','crt']].sum()
rng=np.random.default_rng(20261222)
idx=rng.integers(0,29,(10000,29))
report=[]
for m in [0,1]:
    x=t.xs(m,level='match').values.reshape(29,2,4)
    u=x[idx].sum(axis=1)
    obs=(u[:,0,0]/u[:,0,1]-u[:,1,0]/u[:,1,1])*1000
    pred=(u[:,0,3]/u[:,0,2]-u[:,1,3]/u[:,1,2])*1000
    for name,v in [('observed',obs),('predicted',pred),('obs_minus_pred',obs-pred)]:
        report.append([m,name,*np.quantile(v,[.025,.975])])
z=pd.DataFrame(report,columns=['match','metric','q025','q975']);print(z);z.to_csv(root/'rt_intervals.csv',index=False)
