from identity import *
import identity as I
def flux(p,x,n=128,dt=.001):
    d,bt,bs,bst,a,da,t0,dz,*rest=p.physical(x)
    rho,tau=rest or [1.,0.]
    v=(2*p.M-1)*np.maximum(1e-6,d+bt*(p.T-.1)+p.I*(bs+bst*(p.T-.1)))
    A=a+da*(p.W-1.2)
    Z=A*(.5+p.I*dz)
    for j,W in enumerate(p.W):
        t=np.linspace(1e-8,W-t0,601)
        buf=struct.pack('<iid6di',1,n,dt,v[j],A[j],Z[j],p.T[j],rho,tau,len(t)*2+1)
        buf+=b''.join(struct.pack('<di',s,k) for s in t for k in [1,0])+struct.pack('<di',t[-1],-1)
        y=call(buf,len(t)*2+1)
        assert y.min()>=0
        dens=y[:-1].reshape(-1,2)
        mass=(dens[:-1]+dens[1:])*.5*np.diff(t)[:,None]
        err=abs(mass.sum()+y[-1]-1)
        assert err<.005,err
        yield W,t0,t,mass,y[-1],err
def generate(f):
    d=json.loads(f.read_text());g=d['group'];m=d['model'];h=d['kind']
    assert d['success']
    ps=[p for p in I.people if p.group==g]
    records=[];sims=[]
    for i,(p,x) in enumerate(zip(ps,d['x'])):
        rng=np.random.default_rng(333100+g*100+i)
        ix=0;raw={k:np.array(p.raw[k],copy=True) for k in ['side','omission','rt']}
        for j,(W,t0,t,mass,surv,err) in enumerate(flux(p,np.array(x))):
            times,side=p.blocks[j];L=len(side)
            test=p.test[ix:ix+L]
            M=int(p.M[j]);c=1-M
            cor=mass[:,c].sum()*.995+.0025
            crt=mass[:,c]@((t[:-1]+t[1:])*.5+t0)*.995+.0025*W/2
            records.append([g,i,m,h,int(p.I[j]),M,p.T[j],W,err,cor,crt,.995*surv,.995*mass[:,0].sum()+.0025,np.mean(side[test]==M),np.mean(times[test]*(side[test]==M)),np.mean(side[test]==-1),np.mean(side[test]==1)])
            if m=='T2':
                # Identical random numbers across generating mechanisms. Keep actual cell counts.
                probs=np.r_[mass.ravel(),surv];probs/=probs.sum()
                draw=np.searchsorted(probs.cumsum(),rng.random(L))
                om=draw==mass.size
                s=1-draw%2
                rt=t0+(np.minimum(draw//2,599)+rng.random(L))*t[1]
                lapse=rng.random(L)<.005
                rt=np.where(lapse,rng.uniform(0,W,L),rt)
                s=np.where(lapse,rng.integers(0,2,L),s)
                om=om&~lapse
                indices=np.array(p.indices[ix:ix+L])
                raw['rt'][indices]=np.where(om,np.nan,rt)
                raw['side'][indices]=np.where(om,0,s)
                raw['omission'][indices]=om
            ix+=L
        sims.append(raw)
    if m=='T2':
        np.savez(root/'sim'/(f.stem+'.npz'),**{k:np.concatenate([r[k] for r in sims]) for k in raw})
    pd.DataFrame(records,columns='g i model kind self match T W error correct crt om yes obs_correct obs_crt obs_om obs_yes'.split()).to_csv(root/'cells'/(f.stem+'.csv'),index=False)
    return f.stem,max(row[8] for row in records)
if __name__=='__main__':
    for folder in ['sim','cells']:(root/folder).mkdir(exist_ok=True)
    import time
    with ProcessPoolExecutor(3,initializer=init) as pool:
        jobs={}
        while len(jobs)<32:
            for f in sorted(out.glob('*.json')):
                if f not in jobs:jobs[f]=pool.submit(generate,f)
            if len(jobs)<32:time.sleep(8)
        for t in as_completed(jobs.values()):print(t.result(),flush=True)
