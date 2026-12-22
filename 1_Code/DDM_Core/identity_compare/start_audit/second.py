from start import *
import start as s
dest=folder/'check2'
def setup2():
    s.folder=dest
    s.setup()
    for i,p in enumerate(s.pp):
        rng=np.random.default_rng(55199+i)
        old=p.test.copy();p.test[:]=False
        ix=0
        for t,side in p.blocks:
            indices=ix+np.arange(len(t))
            eligible=indices[~old[indices]]
            assert len(eligible)>=2
            eligible=eligible[np.argsort(np.array(p.indices)[eligible])]
            p.test[rng.choice(eligible,2,replace=False)]=True
            ix+=len(t)
        assert not (old&p.test).any() and p.test.sum()==96
        train=np.asarray(p.indices)[~p.test]
        p.hi[6]=S.RF.t0_bounds({k:np.asarray(p.raw[k])[train] for k in ['rt','omission']})['t0'][1]
def observed():
    setup2()
    rows=[]
    for g in range(1,5):
        for i,p in enumerate([q for q in s.pp if q.group==g]):
            off=0
            for j,(t,side) in enumerate(p.blocks):
                mask=p.test[off:off+len(t)]
                off+=len(t)
                M=p.M[j];a=side[mask]
                rows.append([g,i,int(p.I[j]),int(M),p.T[j],p.W[j],np.mean(a==M),np.mean(t[mask]*(a==M)),np.mean(a==-1),np.mean(a==1)])
    pd.DataFrame(rows,columns='g i self match T W correct crt om yes'.split()).to_csv(dest/'obs.csv',index=False)
if __name__=='__main__':
    observed()
    with ProcessPoolExecutor(8,initializer=setup2) as pool:
        for t in as_completed([pool.submit(s.run,(g,k)) for k in ['combined','shared','specific','center'] for g in range(1,5)]):print(t.result(),flush=True)
