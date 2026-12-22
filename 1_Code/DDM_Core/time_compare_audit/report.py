from fast import *
import pandas as pd
out=here/'diagnostic_v1'
def fits():
    rows=[]
    for f in sorted(out.glob('*.json')):
        d=json.loads(f.read_text())
        candidate=out/'restart'/f.name
        if candidate.exists():
            updated=json.loads(candidate.read_text())
            if updated['objective']<=d['objective']+1e-6:
                updated['iterations']+=d['iterations']
                updated['seconds']+=d['seconds']
                d=updated
        rows.append(d)
    return rows
def summary():
    rows=[]
    for d in fits():
        s=np.array(d['scores']);p=np.array(d['physical'])
        rows.append({k:d[k] for k in ('group','model','sd','start','iterations','success','gradient','seconds','objective')}|dict(train=s[:,-1,0].sum(),test=s[:,-1,1].sum(),grid_change=s[:,-1,1].sum()-s[:,-2,1].sum(),rho=np.median(p[:,8]) if p.shape[1]>8 else None,tau=np.median(p[:,9]) if p.shape[1]>9 else None))
    if not rows:return
    df=pd.DataFrame(rows)
    df.to_csv(out/'diagnostics.csv',index=False)
    print(df[['group','model','sd','start','iterations','success','gradient','seconds','test','grid_change','rho','tau']].round(4).to_string(index=False))
    D={(d['group'],d['model'],d['sd'],d['start']):d for d in fits()}
    contrasts=[]
    for sd,start in [(.55,0),(.55,1),(.3,0)]:
        for a,b in ([('T3','T3')] if sd==.3 else [('T1','T3'),('T2','T3'),('T2','T1')]):
            try:
                def vals(m,scale):return np.vstack([D[g,m,scale,start]['scores'] for g in range(1,5)])[:,:,1]
                diff=vals(a,sd)-vals(b,.55)
            except KeyError:continue
            x=diff[:,-1]
            contrasts.append(dict(model=a,baseline=b,start=start,sd=sd,difference=x.sum(),paired_se=x.std(ddof=1)*np.sqrt(len(x)),positive=int((x>0).sum()),grid_shift=sum(x-diff[:,-2]),median=np.median(x)))
    if contrasts:
        print(pd.DataFrame(contrasts).round(3))
        pd.DataFrame(contrasts).to_csv(out/'contrasts.csv',index=False)
if __name__=='__main__':summary()
