from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'time_compare_audit'))
from report import *
from concurrent.futures import ProcessPoolExecutor,as_completed
out=root/'real'
blocked={'null':[2,3,7],'v':[7],'z':[2,3],'both':[]}
def init():
    global people,old
    people=[Person(q,771+i) for i,q in enumerate(data())]
    old={(r['group'],r['model']):r for r in fits() if r['sd']==.55 and r['start']==0 and r['model'] in ['T2','T3']}
def optimize(ps,warm,kind):
    k=len(warm[0]);free=np.delete(np.arange(k),blocked[kind])
    m0=np.array([-1.5,-.1,.2,0,-.7,.1,.6,0,-.693,-2.])[:k][free]
    sc=np.array([.16,.55,.22,.65,.07,.2,.35,.17,.4,.6][:k])[free]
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
                z=x[i].copy();z[j]+=1e-5
                grad[i,h]+=(eval1(z)-a)/1e-5
        return value,grad.ravel()*scale
    y=np.asarray(warm)[:,free].ravel()/scale
    it=0
    for _ in range(2):
        r=minimize(objective,y,method='L-BFGS-B',jac=True,bounds=list(zip(-7/scale,7/scale)),options={'ftol':1e-10,'gtol':.0005,'maxiter':180,'maxls':40})
        it+=r.nit;y=r.x
        if r.success:break
    return expand(y),dict(success=bool(r.success),iterations=it,gradient=float(abs(r.jac/scale).max()),objective=r.fun,message=str(r.message))
def run(job):
    g,m,h=job
    tag=f'{g}_{m}_{h}'
    f=out/(tag+'.json')
    if f.exists():return tag+' cached'
    ps=[p for p in people if p.group==g]
    d=old[g,m]
    warm=np.array(d['x'])
    begin=time.time()
    if h=='both':
        x=warm;meta={key:d[key] for key in ['success','iterations','gradient','objective','message']}
    else:x,meta=optimize(ps,warm,h)
    scores=[]
    for p,z in zip(ps,x):
        assert np.allclose(p.physical(z)[blocked[h]],0)
        vals=[]
        for n,dt in [(96,.002),(192,.0008)]:
            a=p.evaluate(z,n,dt)
            assert a is not None
            vals.append([a[~p.test].sum(),a[p.test].sum()])
        scores.append(vals)
    if h=='both':assert np.allclose(scores,np.array(d['scores'])[:,1:])
    row=dict(group=g,model=m,kind=h,x=x.tolist(),scores=scores,seconds=time.time()-begin,**meta)
    tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(row));tmp.replace(f)
    return tag,meta['success'],meta['iterations'],meta['gradient'],row['seconds']
if __name__=='__main__':
    out.mkdir(exist_ok=True)
    jobs=[(g,m,h) for m in ['T2','T3'] for h in ['both','v','z','null'] for g in range(1,5)]
    with ProcessPoolExecutor(10,initializer=init) as pool:
        for t in as_completed([pool.submit(run,j) for j in jobs]):print(t.result(),flush=True)
