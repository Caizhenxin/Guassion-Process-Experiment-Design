from pathlib import Path
import sys,json
import numpy as np,pandas as pd
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'start_audit'))
import summarize as s
rows=[];checks=[];effects=[];sub=[];comparisons=[]
for split in (1,2):
    d=here/f'split{split}'
    b=s.root if split==1 else s.root/'check2'
    datasets={'observed':s.observed(b)}
    for k in ['specific','shared','combined','joint']:
        path=d if k=='joint' else b
        datasets[k]=pd.concat([pd.read_csv(path/f'{k}_{g}.csv') for g in range(1,5)])
    for name,df in datasets.items():
        assert len(df)==1392
        rows.append(dict(split=split,kind=name,**s.metrics(df)))
        for g in range(1,5):
            sub.append(dict(split=split,kind=name,omit=g,**s.metrics(df[df.g!=g])))
    def get(path,k):return [json.loads((path/f'{k}_{g}.json').read_text()) for g in range(1,5)]
    q=get(d,'joint')
    for i,r in enumerate(q):
        checks.append(dict(split=split,group=i+1,clipped_subjects=sum(np.array(r['clipped'])>0),**{k:r[k] for k in ['success','message','gradient','iterations']}))
    assert all(r['success'] for r in q)
    def cat(key):return np.concatenate([np.array(x[key]) for x in q])
    score=cat('scores')[:,:,1];a=cat('z_other');c=cat('z_self');gam=cat('gamma')
    effects.append(dict(split=split,z_other=np.median(a),z_self=np.median(c),self_delta=np.median(c-a),gamma=np.median(gam),negative_gamma=sum(gam<0),score=score[:,-1].sum(),grid_shift=np.diff(score,axis=1).sum(),gain_mis=cat('parts')[:,0].sum(),gain_match=cat('parts')[:,1].sum()))
    for k in ['specific','shared','combined']:
        y=np.vstack([r['scores'] for r in get(b,k)])[:,-1,1]
        diff=score[:,-1]-y
        comparisons.append(dict(split=split,baseline=k,delta=diff.sum(),se=diff.std(ddof=1)*np.sqrt(29),positive=sum(diff>0)))
for name,data in [('predictions',rows),('diagnostics',checks),('estimates',effects),('contrasts',comparisons),('sensitivity',sub)]:
    df=pd.DataFrame(data);df.to_csv(here/(name+'.csv'),index=False)
    if name=='sensitivity':print(df[df.kind=='joint'][['split','omit','mis','match_rt']])
    else:print(df.round(4).to_string(index=False))
