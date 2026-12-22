import pandas as pd,numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parent
def load(kind):
    if kind=='obs':
        df=pd.concat([pd.read_csv(p) for p in (root.parent/'cells').glob('*T2_both.csv')])
        for k in ['correct','crt','yes','om']:df[k]=df['obs_'+k]
    else:
        df=pd.concat([pd.read_csv(root/f'{kind}_{g}.csv') for g in range(1,5)])
    df['T']=(df['T']*1000).round().astype(int);df['W']=(df['W']*1000).round().astype(int)
    return df
def summary(df,keys):
    z=df.groupby(keys+['self'])[['crt','correct','yes','om']].mean()
    z['rt']=z.pop('crt')/z.correct*1000
    a=z.xs(0,level='self');b=z.xs(1,level='self')
    return pd.DataFrame(dict(other=a.rt,self_rt=b.rt,adv=a.rt-b.rt,yes=100*(b.yes-a.yes),om=100*(b.om-a.om),correct=100*(b.correct-a.correct)))
def compare(kinds):
    rows=[]
    for k in kinds:
        d=load(k)
        p=summary(d,['match','g','i']).loc[0].adv
        print(k,'positive',sum(p>0),'mean',p.mean(),'median',p.median())
        for keys in [[],['W'],['T'],['g']]:
            z=summary(d,['match']+keys).reset_index()
            z['kind']=k;rows.append(z)
    df=pd.concat(rows)
    df.to_csv(root/'breakdown.csv',index=False)
    x=df.fillna(0)
    print(x[x.match==0].pivot(index=['g','W','T'],columns='kind',values='adv').round(1).to_string())
    print(x[(x.g+x.W+x['T'])==0].round(2).to_string(index=False))
if __name__=='__main__':
    compare(['obs','symmetric','off_z','common','interaction'])
    rows=[]
    for k in ['symmetric','common','interaction']:
        ds=[json.loads((root/f'{k}_{g}.json').read_text()) for g in range(1,5)]
        assert all(r['success'] for r in ds)
        phys=np.vstack([d['physical'] for d in ds])
        a=np.vstack([d['scores'] for d in ds])[:,:,1]
        if k=='symmetric':base=a
        x=a[:,-1]-base[:,-1]
        rows.append([k,a[:,-1].sum(),x.sum(),x.std(ddof=1)*np.sqrt(29),sum(x>0),np.diff(a,axis=1).sum(),*np.median(phys[:,[2,7,10,11]],axis=0)])
    z=pd.DataFrame(rows,columns='kind score delta se positive grid_shift betaS dz mismatch interaction'.split())
    print(z.round(4).to_string(index=False));z.to_csv(root/'scores.csv',index=False)
