"""Predict response and omission by integrating flux at fixed fitted parameters."""
from report import *
def predict(p,x,n=192,dt=.0008):
    d,bt,bs,bst,a,da,t0,dz,*rest=p.physical(x)
    rho,tau=(rest+[1.,0.])[:2] if not rest else (rest+[0.])[:2]
    v=(2*p.M-1)*np.maximum(1e-6,d+bt*(p.T-.1)+p.I*(bs+bst*(p.T-.1)))
    A=a+da*(p.W-1.2)
    Z=A*(.5+p.I*dz)
    for j,W in enumerate(p.W):
        t=np.linspace(1e-8,W-t0,601)
        buf=struct.pack('<iid6di',1,n,dt,v[j],A[j],Z[j],p.T[j],rho,tau,len(t)*2+1)
        buf+=b''.join(struct.pack('<di',s,k) for s in t for k in [1,0])+struct.pack('<di',t[-1],-1)
        y=call(buf,len(t)*2+1)
        dens=y[:-1].reshape(-1,2)
        assert y.min()>=0
        om=.995*y[-1]
        mass=np.trapezoid(dens,t,axis=0)
        error=abs(mass.sum()+y[-1]-1)
        c=.995*mass[1-int(p.M[j])]+.0025
        rt=.995*np.trapezoid(dens.sum(axis=1)*(t+t0),t)+.005*W/2
        yield om,c,rt,error
def main():
    pp=[Person(q,771+i) for i,q in enumerate(data())]
    print('trials',sum(len(p.test) for p in pp),'test',sum(p.test.sum() for p in pp))
    results=[]
    for d in fits():
        if d['start'] or d['sd']!=.55 or not d['model'].startswith('T'):continue
        ps=[p for p in pp if p.group==d['group']]
        for p,x in zip(ps,d['x']):
            ix=0
            for j,(om,c,rt,e) in enumerate(predict(p,np.array(x))):
                times,side=p.blocks[j]
                m=p.test[ix:ix+len(side)]
                ix+=len(side)
                results.append([d['model'],round(p.W[j],2),round(p.T[j],3),p.I[j],p.M[j],om,c,rt,e,np.mean(side[m]==-1),np.mean(side[m]==p.M[j]),np.mean(times[m]*(side[m]!=-1))])
    df=pd.DataFrame(results,columns='model W T self match pred_om pred_correct pred_time error obs_om obs_correct obs_time'.split())
    for label,cols in [('overall',['model']),('window',['model','W']),('conditions',['model','W','T','self','match'])]:
        z=df.groupby(cols)[['pred_om','pred_correct','pred_time','obs_om','obs_correct','obs_time']].mean()
        for pref in ['pred','obs']:
            z[pref+'_rt']=z.pop(pref+'_time')/(1-z[pref+'_om'])
        z.to_csv(out/(label+'.csv'))
        if label=='overall':print(z.to_string(),df.error.max())
if __name__=='__main__':main()
