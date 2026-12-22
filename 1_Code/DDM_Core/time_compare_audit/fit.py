from fast import *
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.optimize import minimize
import multiprocessing
out=here/'diagnostic_v1'
def initialize():
    global ppl
    ppl=[Person(q,771+i) for i,q in enumerate(data())]
def run(job,warm=None,target=None):
    g,model,sd,start=job
    tag=f'g{g}_{model}_{sd}_{start}'
    file=out/(tag+'.json')
    if target is not None:file=target
    if file.exists():return tag+' cached'
    ps=[p for p in ppl if p.group==g]
    k={'T3':8,'T1':9,'T2':10}.get(model,8)
    fixed=float(model[1:]) if model.startswith('R') else None
    # priors on original code's unconstrained logit coordinates
    m0=np.array([-1.5,-.1,.2,0,-.7,.1,.6,0,-.693,-2.])[:k]
    x0=np.tile(m0,(len(ps),1))
    if start:x0+=np.array([-.4,.1,0,0,-.15,0,.5,.08,1.8,1.])[:k]
    def obj(xx):
        x=xx.reshape(len(ps),k)
        mu=(x.sum(axis=0)+sd**2*m0/4)/(len(ps)+sd**2/4)
        grad=(x-mu)/sd**2
        val=.5*np.sum(((x-mu)/sd)**2)+.125*np.sum((mu-m0)**2)
        for i,p in enumerate(ps):
            def one(z):
                v=p.evaluate(z,44,.005,fixed)
                return -v[~p.test].sum() if v is not None else 1e8
            a=one(x[i])
            val+=a
            for j in range(k):
                z=x[i].copy(); z[j]+=1e-5
                grad[i,j]+=(one(z)-a)/1e-5
        return val,grad.ravel()
    begin=time.time()
    if warm is not None:
        scale=np.tile([.16,.55,.22,.65,.07,.2,.35,.17,.4,.6][:k],len(ps))
        def scaled(z):
            v,jac=obj(z*scale)
            return v,jac*scale
        r=minimize(scaled,warm.ravel()/scale,method='L-BFGS-B',jac=True,bounds=list(zip(-7/scale,7/scale)),options={'ftol':1e-11,'gtol':.0004,'maxiter':160,'maxls':35})
        r.x*=scale
        r.jac/=scale
    else:
        r=minimize(obj,x0.ravel(),method='L-BFGS-B',jac=True,bounds=[(-7,7)]*x0.size,options={'ftol':1e-10,'gtol':.002,'maxiter':200,'maxls':30})
    x=r.x.reshape(len(ps),k)
    scores=[]
    for i,p in enumerate(ps):
        vals=[]
        for n,dt in [(44,.005),(96,.002),(192,.0008)]:
            v=p.evaluate(x[i],n,dt,fixed)
            if v is None:raise ValueError(tag)
            vals.append([float(v[~p.test].sum()),float(v[p.test].sum())])
        scores.append(vals)
    row=dict(group=g,model=model,sd=sd,start=start,objective=r.fun,iterations=r.nit,success=bool(r.success),message=str(r.message),gradient=float(abs(r.jac).max()),seconds=time.time()-begin,x=x.tolist(),physical=[p.physical(y).tolist() for p,y in zip(ps,x)],scores=scores)
    tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(row));tmp.replace(file)
    return (tag,r.nit,r.success,row['gradient'],row['seconds'])
if __name__=='__main__':
    out.mkdir(exist_ok=True)
    jobs=[(g,m,.55,0) for m in ['T3','T1','T2'] for g in range(1,5)]
    jobs+=[(g,m,.55,0) for m in ['R1.5','R2','R2.5','R3'] for g in range(1,5)]
    jobs+=[(g,m,.55,1) for m in ['T3','T1','T2'] for g in range(1,5)]
    jobs+=[(g,'T3',.30,0) for g in range(1,5)]
    with ProcessPoolExecutor(10,initializer=initialize) as pool:
        for result in pool.map(run,jobs):print(result,flush=True)
