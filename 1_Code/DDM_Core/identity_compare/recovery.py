from identity import *
import identity as I
import copy
dst=root/'recovery'
def recover(job):
    g,truth,kind=job
    tag=f'{g}_{truth}_{kind}'
    path=dst/(tag+'.json')
    if path.exists():return tag+' cached'
    ps=copy.deepcopy([p for p in I.people if p.group==g])
    with np.load(root/'sim'/f'{g}_T2_{truth}.npz') as d:
        left=0
        for p in ps:
            idx=left+np.array(p.indices)
            left+=len(idx)
            om=d['omission'][idx].astype(bool)
            w=p.raw['W'][p.indices]
            t=np.where(om,w,d['rt'][idx])
            s=np.where(om,-1,d['side'][idx])
            off=0;order=[]
            for j,(a,b) in enumerate(p.blocks):
                q=off+np.argsort(t[off:off+len(a)])
                order.extend(q)
                p.blocks[j]=(t[q],s[q]);off+=len(a)
            p.test=p.test[order]
            p.noise=np.where(om,0.,.005/(2*w))[order]
        assert left==len(d['rt'])
    # Same initial values across all four generating models. Original training bounds held fixed.
    warm=np.array(I.old[g,'T2']['x'])
    x,meta=optimize(ps,warm,kind)
    scores=[]
    for p,z in zip(ps,x):
        vals=[]
        for n,dt in [(96,.002),(192,.0008)]:
            v=p.evaluate(z,n,dt)
            assert v is not None
            vals.append([v[~p.test].sum(),v[p.test].sum()])
        scores.append(vals)
    row=dict(group=g,truth=truth,kind=kind,scores=scores,x=x.tolist(),**meta)
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(row));tmp.replace(path)
    return tag,meta['success'],meta['iterations'],meta['gradient']
if __name__=='__main__':
    dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(10,initializer=init) as pool:
        jobs=[(g,t,k) for g in range(1,5) for t in blocked for k in blocked]
        for f in as_completed([pool.submit(recover,j) for j in jobs]): print(f.result(),flush=True)
