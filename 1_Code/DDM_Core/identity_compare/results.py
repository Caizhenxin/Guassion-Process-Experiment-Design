from identity import *
import itertools
def readrows(folder):
    rows=[]
    for f in sorted((root/folder).glob('*.json')):
        d=json.loads(f.read_text())
        s=np.array(d.pop('scores'))
        d.pop('x')
        rows.append(dict(**d,score=s[:,-1,1].sum(),shift=(s[:,-1,1]-s[:,0,1]).sum()))
    df=pd.DataFrame(rows);df.to_csv(root/(folder+'_diagnostics.csv'),index=False)
    return df
def observed():
    df=readrows('real')
    assert len(df)==32 and df.success.all()
    print(df.groupby(['model','kind'])[['score','shift']].sum())
    con=[]
    for m in ['T2','T3']:
        def score(h):
            return np.vstack([json.loads((out/f'{g}_{m}_{h}.json').read_text())['scores'] for g in range(1,5)])[:,-1,1]
        for a,b in [('v','null'),('z','null'),('both','null'),('both','v'),('both','z'),('z','v')]:
            x=score(a)-score(b)
            con.append([m,a,b,x.sum(),x.std(ddof=1)*np.sqrt(29),sum(x>0),np.median(x)])
    z=pd.DataFrame(con,columns='time candidate baseline delta paired_se positive median'.split())
    z.to_csv(root/'contrasts.csv',index=False);print(z.round(3).to_string(index=False))
def behavior():
    files=list((root/'cells').glob('*.csv'))
    assert len(files)==32
    f=pd.concat([pd.read_csv(p,keep_default_na=False) for p in files],ignore_index=True)
    print('max mass error',f.error.max())
    z=f.groupby(['model','kind','match','self'])[['correct','crt','yes','om','obs_correct','obs_crt','obs_yes','obs_om']].mean()
    for pre in ['','obs_']:z[pre+'rt']=1000*z.pop(pre+'crt')/z[pre+'correct']
    z.to_csv(root/'behavior.csv')
    u=z.xs(1,level='self')-z.xs(0,level='self')
    for c in u.columns:u[c]*=-1 if c.endswith('rt') else 100
    u.to_csv(root/'advantages.csv')
    print(u[['rt','obs_rt','yes','obs_yes']].round(2))
def recovery():
    df=readrows('recovery')
    assert len(df)==64 and df.success.all()
    z=df.pivot_table(index='truth',columns='kind',values='score',aggfunc='sum')
    z['selected']=z.idxmax(axis=1)
    print(z);z.to_csv(root/'selection.csv')
if __name__=='__main__':
    observed();behavior()
    if (root/'recovery').exists():recovery()

