"""Reference solver for unit diffusion. Times in seconds, z in (0,a).
Grid n denotes intervals. Central finite-volume rates, absorbing endpoints.
For testing; not optimized for hierarchical fits.
"""
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import diags
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from twophase import trial_groups,trial_params

def solve(t,v,a,z,T,rho,tau,n=160):
    t=np.asarray(t,float)
    if not (0<z<a and T>0 and tau>0 and rho>=0 and np.all(t>0) and np.isfinite([v,a,z,T,rho,tau,*t]).all()):
        raise ValueError('invalid inputs')
    dx=a/n
    if abs(v)*max(1,rho)*dx>=1 or min(z,a-z)<dx:
        raise ValueError('refine grid')
    y=np.zeros(n+1)
    i=int(z/dx)
    y[i:i+2]=[1-(z/dx-i),z/dx-i]
    # States 0,n accumulate hits, interior entries store surviving mass.
    q=0.5/dx**2
    def rates(u):
        return q-u/(2*dx),q+u/(2*dx)
    def mat(u):
        l,r=rates(u)
        return diags([np.r_[0,np.full(n-1,r)],np.r_[0,np.full(n-1,-2*q),0],np.r_[np.full(n-1,l),0]],[-1,0,1],format='csc')
    out=np.empty((len(t),4))
    for post,lo,hi in [(False,0,min(T,t.max())),(True,T,t.max())]:
        if hi<=lo: continue
        def drift(s):
            return -v*rho*np.expm1(-T/tau) if post else -v*np.expm1(-s/tau)
        def rhs(s,x):
            l,r=rates(drift(s))
            d=np.zeros_like(x)
            d[1:-1]=-2*q*x[1:-1]
            d[:-2]+=l*x[1:-1]
            d[2:]+=r*x[1:-1]
            return d
        sol=solve_ivp(rhs,(lo,hi),y,method='BDF',jac=lambda s,x:mat(drift(s)),rtol=1e-8,atol=1e-13,dense_output=True)
        if not sol.success: raise RuntimeError(sol.message)
        y=sol.y[:,-1]
        mask=(t>lo)&(t<=hi)
        if mask.any():
            u=sol.sol(t[mask])
            l,r=rates(drift(t[mask]))
            out[mask]=np.column_stack((u[-2]*r,u[1]*l,u[1:-1].sum(axis=0),u.sum(axis=0)))
    return out

def per_trial_loglik_ramp(p,tr,rho,tau,n=160):
    tp=trial_params(tr,p)
    om=np.asarray(tr['omission'],bool)
    side=np.asarray(tr['side'])
    W=np.asarray(tr['W'])
    rt=np.asarray(tr['rt'])
    if not np.all(np.isin(side[~om],[0,1])) or np.any(rt[~om]>W[~om]): return None
    times=np.where(om,W,rt)-tp['t0']
    if np.any(times<=0): return None
    ans=np.empty(len(times))
    for m in trial_groups(tr):
        i=np.flatnonzero(m)[0]
        y=solve(times[m],tp['v'][i],tp['a'][i],tp['z'][i],tr['T'][i],rho,tau,n)
        ans[m]=np.where(om[m],y[:,2],np.where(side[m]==1,y[:,0],y[:,1]))
    if not np.all(np.isfinite(ans)&(ans>0)): return None
    return np.log(ans)

