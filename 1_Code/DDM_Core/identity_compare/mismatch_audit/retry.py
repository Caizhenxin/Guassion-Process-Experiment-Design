from pathlib import Path
import sys
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from identity import *
blocked.update(common=[11],interaction=[],symmetric=[10,11])
class Extended(Person):
    def __init__(self,q,i):
        super().__init__(q,771+i)
        self.lo=np.r_[self.lo,-2.,-2.]
        self.hi=np.r_[self.hi,2.,2.]
    def evaluate(self,x,n=52,dt=.004,fixed=None):
        th=self.physical(x)
        d,bt,bs,bst,a,da,t0,dz=th[:8]
        rho=fixed if fixed is not None else (th[8] if len(x)>8 else 1.)
        tau=th[9] if len(x)>9 else 0.
        v=(2*self.M-1)*np.maximum(1e-6,d+bt*(self.T-.1)+self.I*(bs+bst*(self.T-.1))+(1-self.M)*(th[10]+self.I*th[11]))
        A=a+da*(self.W-1.2)
        if A.min()<.15:return None
        Z=A*(.5+self.I*dz)
        buf=bytearray(struct.pack('<iid',len(A),n,dt))
        for i,(t,s) in enumerate(self.blocks):
            buf.extend(struct.pack('<6di',v[i],A[i],Z[i],self.T[i],rho,tau,len(t)))
            for tt,ss in zip(t,s):buf.extend(struct.pack('<di',max(tt-t0,.000001),int(ss)))
        val=call(buf,len(self.test))
        if not np.all(np.isfinite(val)) or np.any(val<0):return None
        val=.995*val+self.noise
        if np.any(val<=0):return None
        return np.log(val)
def flux(p,x,n=128,dt=.001):
    d,bt,bs,bst,a,da,t0,dz,*rest=p.physical(x)
    rho,tau=rest[:2]
    v=(2*p.M-1)*np.maximum(1e-6,d+bt*(p.T-.1)+p.I*(bs+bst*(p.T-.1))+(1-p.M)*(rest[2]+p.I*rest[3]))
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
def optimize(ps,warm,kind):
    k=len(warm[0]);free=np.delete(np.arange(k),blocked[kind])
    m0=np.array([-1.5,-.1,.2,0,-.7,.1,.6,0,-.693,-2.,0.,0.])[:k][free]
    sc=np.array([.16,.55,.22,.65,.07,.2,.35,.17,.4,.6,.22,.22][:k])[free]
    scale=np.tile(sc,len(ps))
    def expand(y):
        x=np.zeros((len(ps),k));x[:,free]=(y*scale).reshape(len(ps),-1);return x
    def objective(y):
        x=expand(y);u=x[:,free]
        mu=(u.sum(0)+.55**2*m0/4)/(len(ps)+.55**2/4)
        grad=(u-mu)/.55**2
        value=.5*np.sum(((u-mu)/.55)**2)+.125*np.sum((mu-m0)**2)
        for i,p in enumerate(ps):
            def eval1(z):
                a=p.evaluate(z,44,.005)
                return -a[~p.test].sum() if a is not None else 1e8
            a=eval1(x[i]);value+=a
            for h,j in enumerate(free):
                z=x[i].copy();z[j]+=1e-7
                grad[i,h]+=(eval1(z)-a)/1e-7
        return value,grad.ravel()*scale
    y=np.asarray(warm)[:,free].ravel()/scale
    it=0
    for _ in range(2):
        r=minimize(objective,y,method='L-BFGS-B',jac=True,bounds=list(zip(-7/scale,7/scale)),options={'ftol':1e-12,'gtol':.0005,'maxiter':180,'maxls':40})
        it+=r.nit;y=r.x
        if r.success:break
    return expand(y),dict(success=bool(r.success),iterations=it,gradient=float(abs(r.jac/scale).max()),objective=r.fun,message=str(r.message))
def setup():
    global pp
    pp=[Extended(q,i) for i,q in enumerate(data())]
def run(job):
    g,kind=job
    ps=[p for p in pp if p.group==g]
    orig=json.loads((out/f'{g}_T2_both.json').read_text())
    warm=np.column_stack((np.array(orig['x']),np.zeros((len(ps),2))))
    initial=np.array(json.loads((folder/f'{kind}_{g}.json').read_text())['physical'])
    warm=np.array([logit(np.clip((z-p.lo)/(p.hi-p.lo),1e-9,1-1e-9)) for p,z in zip(ps,initial)])
    if kind in ['common','interaction']:
        x,meta=optimize(ps,warm,kind)
    else:
        meta={'success':True};x=warm.copy()
        if kind=='off_z':x[:,7]=0.
    scores=[];rows=[]
    for i,(p,z) in enumerate(zip(ps,x)):
        vals=[]
        for n,dt in [(96,.002),(192,.0008)]:
            a=p.evaluate(z,n,dt)
            assert a is not None
            vals.append([a[~p.test].sum(),a[p.test].sum()])
        scores.append(vals)
        for j,(W,t0,t,mass,surv,err) in enumerate(flux(p,z)):
            M=int(p.M[j]);c=1-M
            cor=mass[:,c].sum()*.995+.0025
            crt=mass[:,c]@((t[:-1]+t[1:])*.5+t0)*.995+.0025*W/2
            rows.append([g,i,kind,int(p.I[j]),M,p.T[j],W,cor,crt,.995*surv,.995*mass[:,0].sum()+.0025])
    if kind=='symmetric':assert np.allclose(scores,orig['scores'])
    pd.DataFrame(rows,columns='g i kind self match T W correct crt om yes'.split()).to_csv(folder/f'retry_{kind}_{g}.csv',index=False)
    (folder/f'retry_{kind}_{g}.json').write_text(json.dumps(dict(**meta,scores=scores,physical=[p.physical(z).tolist() for p,z in zip(ps,x)])))
    return job,meta
if __name__=='__main__':
    with ProcessPoolExecutor(2,initializer=setup) as pool:
        for t in pool.map(run,[(1,'common'),(1,'interaction')]):print(t,flush=True)
