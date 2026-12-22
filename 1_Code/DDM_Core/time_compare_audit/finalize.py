"""Audit retained split and report conditional prediction uncertainty, no full-data refits."""
from report import *
def finalize():
    D={(d['group'],d['model'],d['sd'],d['start']):d for d in fits()}
    assert len(D)==44
    assert all(d['success'] for d in D.values())
    pp=[Person(q,771+i) for i,q in enumerate(data())]
    assert sum(len(p.test) for p in pp)==16537 and sum(p.test.sum() for p in pp)==2784
    profiles=[]
    stats=[]
    rng=np.random.default_rng(20261222)
    for g in range(1,5):
        rows=[D[g,s,.55,0] for s in ['T3','R1.5','R2','R2.5','R3']]
        best=min(d['objective'] for d in rows)
        for r,d in zip([1,1.5,2,2.5,3],rows):
            profiles.append([g,r,d['objective']-best,np.array(d['scores'])[:,-1,1].sum()])
    pd.DataFrame(profiles,columns=['group','fixed_rho','penalized_loss_above_minimum','test_score']).to_csv(out/'profile.csv',index=False)
    for m in ['T3','T1','T2']:
        for start in [0,1]:
            ds=[D[g,m,.55,start] for g in range(1,5)]
            scores=np.vstack([d['scores'] for d in ds])
            physical=np.vstack([d['physical'] for d in ds])
            subjects=[p for g in range(1,5) for p in pp if p.group==g]
            early=0
            for p,x in zip(subjects,physical):
                raw=p.raw
                ix=np.array(p.indices)[p.test]
                early+=np.sum((raw['omission'][ix]==0)&(raw['rt'][ix]<=x[6]))
            stats.append([m,start,scores[:,-1,1].sum(),early,np.median(physical[:,2]),np.median(physical[:,7]),np.median(physical[:,8]) if m!='T3' else 1.,sum(physical[:,8]>2.65) if m!='T3' else 0,np.median(physical[:,9]) if m=='T2' else None])
    z=pd.DataFrame(stats,columns=['model','start','test_score','early_responses','median_betaS','median_dz','median_rho','rho_above_2.65','median_tau'])
    print(z.to_string(index=False));z.to_csv(out/'starts.csv',index=False)
    for a,b in [('T2','T3'),('T1','T3'),('T2','T1')]:
        def scores(m):return np.vstack([D[g,m,.55,0]['scores'] for g in range(1,5)])[:,-1,1]
        x=scores(a)-scores(b)
        print(a,b,'conditional bootstrap 95%',np.quantile(rng.choice(x,(20000,29)).sum(axis=1),[.025,.975]))
if __name__=='__main__':finalize()
