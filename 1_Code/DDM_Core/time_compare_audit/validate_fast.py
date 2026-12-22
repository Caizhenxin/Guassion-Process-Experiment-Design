from fast import *
import csv
def check():
    rows=[]
    for rho in [1.,.65,2.7]:
        for v in [-1.4,1.4]:
            for tau in [.06,0.]:
                a,z,T=1.3,.717,.16
                times=np.array([.05,.12,.16,.25,.5,1.,1.6])
                ref=solve(times,v,a,z,T,rho,tau or 1e-6,640)[:,:3]
                row=[rho,v,tau]
                for n,dt in [(44,.005),(96,.002),(192,.0008)]:
                    buf=struct.pack('<iid6di',1,n,dt,v,a,z,T,rho,tau,len(times)*3)
                    buf+=b''.join(struct.pack('<di',t,s) for t in times for s in [1,0,-1])
                    r=call(buf,len(times)*3).reshape(-1,3)
                    row.extend([abs(r-ref).max(),abs(np.log(r/ref)).max()])
                rows.append(row)
    with (here/'validation.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['rho','v','tau']+[f'{s}_{n}' for n in [44,96,192] for s in ['abs','log']]);w.writerows(rows)
    print(np.max(np.array(rows)[:,3:],axis=0))
if __name__=='__main__':check()
