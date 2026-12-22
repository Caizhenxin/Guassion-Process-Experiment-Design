from ramp_reference import *
import wfpt,csv
from mapping import MappingParams
from twophase import per_trial_loglik_step
from likelihood import per_trial_loglik
t=np.array([.05,.12,.25,.5,1.,1.6])
rows=[]
for rho in [1.,.65,2.7]:
    for v in [-1.4,1.4]:
        a,z,T=1.3,.717,.16
        arg=(t,v,a,z,T,rho)
        exact=np.column_stack((*wfpt.density_step(t,v,v*rho,a,z,T,n_x=801),wfpt.survival_step(v,v*rho,a,z,T,t,n_x=801)))
        near=solve(*arg,1e-6,640)
        x,y,w=[solve(*arg,.06,n) for n in [80,160,320]]
        err=lambda x,y:abs(x[:,:3]-y[:,:3]).max()
        rows.append([rho,v,err(near,exact),err(x,y),err(y,w),abs(w[:,3]-1).max(),w[:,:3].min()])
tr=dict(P=np.full(6,120),T=np.full(6,.16),W=np.full(6,1.2),is_self=np.array([1,1,1,0,0,0]),is_match=np.array([1,1,1,0,0,0]),rt=np.array([.55,.74,np.nan,.55,.74,np.nan]),side=np.array([1,0,0,1,0,0]),omission=np.array([0,0,1,0,0,1]))
p=MappingParams(shape_model='lin')
for r in [1.,.65,2.7]:
    ref=per_trial_loglik(p,tr) if r==1 else per_trial_loglik_step(p,tr,r,n_x=801)
    diff=abs(per_trial_loglik_ramp(p,tr,r,1e-6,640)-ref).max()
    print('trial max abs log difference',r,diff)
    assert diff<.005
print(np.array(rows))
with Path(__file__).with_name('checks.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['rho','v','limit_abs','grid80_160','grid160_320','mass_error','min_value'])
    writer.writerows(rows)
for _,_,lim,e1,e2,m,val in rows:
    assert lim<.005 and e2<e1 and m<1e-8 and val>=0

