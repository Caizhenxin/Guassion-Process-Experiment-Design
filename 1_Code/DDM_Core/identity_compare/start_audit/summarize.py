from pathlib import Path
import pandas as pd,numpy as np,json
root=Path(__file__).resolve().parent
kinds=['center','specific','shared','combined']
def observed(path):
    if path!=root:return pd.read_csv(path/'obs.csv')
    a=pd.concat([pd.read_csv(p) for p in (root.parent/'cells').glob('*T2_both.csv')])
    for k in ['crt','correct','om','yes']:a[k]=a['obs_'+k]
    return a
def metrics(d):
    a=d.groupby(['match','self'])[['crt','correct','yes','om']].mean()
    a['rt']=1000*a.crt/a.correct
    x=a.xs(0,level=1);y=a.xs(1,level=1)
    return dict(mis=x.rt[0]-y.rt[0],match_rt=x.rt[1]-y.rt[1],reject_other=x.rt[0],reject_self=y.rt[0],false_alarm_diff=100*(y.yes[0]-x.yes[0]),hit_diff=100*(y.yes[1]-x.yes[1]),om=100*a.om.mean(),mis_om_diff=100*(y.om[0]-x.om[0]))
def summarize(path):
    print(path.name)
    obs=observed(path)
    rows=[dict(model='observed',**metrics(obs))]
    vals={};diag=[];drop=[]
    for k in kinds:
        files=[path/f'{k}_{i}.json' for i in range(1,5)]
        if not all(f.exists() for f in files):continue
        ds=[json.loads(f.read_text()) for f in files]
        for i,d in enumerate(ds):diag.append(dict(model=k,group=i+1,**{key:d[key] for key in ['iterations','gradient','success','message']}))
        assert all(d['success'] for d in ds)
        scores=np.vstack([d['scores'] for d in ds])
        vals[k]=scores[:,-1,1]
        z0=np.concatenate([d['z_other'] for d in ds]);z1=np.concatenate([d['z_self'] for d in ds])
        a=pd.concat([pd.read_csv(f.with_suffix('.csv')) for f in files])
        assert len(a)==len(obs)==1392
        for i in range(1,5):drop.append(dict(model=k,excluded=i,**metrics(a[a.g!=i])))
        rows.append(dict(model=k,**metrics(a),score=vals[k].sum(),grid_diff=np.diff(scores[:,:,1]).sum(),z0=np.median(z0),z1=np.median(z1),diff=np.median(z1-z0),other_above_half=(z0>.500001).sum(),self_more=(z1>z0+.000001).sum()))
    z=pd.DataFrame(rows);z.to_csv(path/'results.csv',index=False);print(z.round(3).to_string(index=False))
    if not vals:return
    pd.DataFrame(diag).to_csv(path/'diagnostics.csv',index=False)
    pd.DataFrame(drop).to_csv(path/'omit_group.csv',index=False)
    con=[]
    for k,b in [('shared','center'),('specific','center'),('combined','specific'),('combined','shared'),('shared','specific')]:
        if k in vals and b in vals:
            diff=vals[k]-vals[b]
            con.append([k,b,diff.sum(),diff.std(ddof=1)*np.sqrt(len(diff)),(diff>0).sum(),np.median(diff)])
    c=pd.DataFrame(con,columns='model baseline delta paired_se positive median'.split())
    c.to_csv(path/'contrasts.csv',index=False);print(c.round(3).to_string(index=False))
if __name__=='__main__':
    for p in [root,root/'check2']:summarize(p)
