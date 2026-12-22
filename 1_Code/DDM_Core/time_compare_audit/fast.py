import os
for s in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[s]='1'
from ramp_reference import *
import struct,subprocess,atexit,json,io,contextlib,time
import stage8_run as S,hier
from mapping import MappingParams
from scipy.special import expit,logit
from scipy.optimize import minimize
here=Path(__file__).resolve().parent
base=here.parents[2]/'2_Data/Real_Data/New_Design/_pipeline'
def read(f):return json.loads((base/f).read_text(encoding='utf8'))
def data():
    paths=[Path(p['path']) for p in read('stage8_phase_a/participants.json')]
    with contextlib.redirect_stdout(io.StringIO()):
        people,rej=S.collect(paths,None,MappingParams(shape_model='lin',beta_P=0.,beta_SP=0.))
    assert len(people)==29 and not rej
    return people
proc=None
def call(buf,count):
    global proc
    if proc is None:
        proc=subprocess.Popen([str(here/'Solver.exe')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        atexit.register(proc.stdin.close)
    proc.stdin.write(buf);proc.stdin.flush()
    return np.frombuffer(proc.stdout.read(count*8),dtype='<f8')
class Person:
    def __init__(self,q,seed):
        tr=q['tr']
        rng=np.random.default_rng(seed)
        self.keys=[];self.blocks=[];self.test=[];self.indices=[]
        for m in sorted(trial_groups(tr),key=lambda m:np.flatnonzero(m)[0]):
            ix=np.flatnonzero(m)
            i=ix[0]
            self.keys.append([tr[k][i] for k in ['T','W','is_self','is_match']])
            om=tr['omission'][ix].astype(bool)
            t=np.where(om,tr['W'][ix],tr['rt'][ix])
            side=np.where(om,-1,tr['side'][ix])
            order=np.argsort(t)
            test=np.zeros(len(t),bool)
            test[rng.choice(len(t),2,replace=False)]=True
            self.test.extend(test[order]);self.indices.extend(ix[order])
            self.blocks.append((t[order],side[order]))
        self.test=np.array(self.test)
        self.T,self.W,self.I,self.M=np.array(self.keys).T
        self.lo,self.hi=hier._bounds_with_rho(S.WITHIN_FREE_LIN+['rho','tau_T'],q['t0_bounds'])
        train=np.array(self.indices)[~self.test]
        self.hi[6]=S.RF.t0_bounds({k:np.asarray(tr[k])[train] for k in ['rt','omission']})['t0'][1]
        self.noise=np.where(np.asarray(tr['omission'])[self.indices],0.,.005/(2*np.asarray(tr['W'])[self.indices]))
        self.group=int(q['group'])
        self.raw=tr
    def physical(self,x):
        n=len(x)
        return self.lo[:n]+(self.hi[:n]-self.lo[:n])*expit(x)
    def evaluate(self,x,n=52,dt=.004,fixed=None):
        th=self.physical(x)
        d,bt,bs,bst,a,da,t0,dz=th[:8]
        rho=fixed if fixed is not None else (th[8] if len(x)>8 else 1.)
        tau=th[9] if len(x)>9 else 0.
        v=(2*self.M-1)*np.maximum(1e-6,d+bt*(self.T-.1)+self.I*(bs+bst*(self.T-.1)))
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
if __name__=='__main__':
    q=data()[0];p=Person(q,0)
    x=np.array(read('stage8_phase_a_mt3_continue/continuation_results.json')['groups']['1']['fit']['modes'][0]+[-.693,-2.])
    print(p.physical(x))
    for n,dt in [(40,.005),(64,.003),(128,.001)]:
        s=time.perf_counter()
        for _ in range(8):v=p.evaluate(x,n,dt)
        print(n,(time.perf_counter()-s)/8,v.sum() if v is not None else None)

