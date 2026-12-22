from relax import *
import relax as r
r.setup()
rng=np.random.default_rng(20261223)
num=np.zeros((2,2,5000));den=np.zeros_like(num)
rows=[]
for p in r.pp:
    for j,(t,s) in enumerate(p.blocks):
        m=int(p.M[j]);i=int(p.I[j])
        a=rng.integers(len(t),size=5000)
        b=rng.integers(len(t)-1,size=5000)
        b+=b>=a
        for k in [a,b]:
            num[m,i]+=t[k]*(s[k]==m)
            den[m,i]+=s[k]==m
        rows.append([m,i,t[s==m].sum(),sum(s==m)])
rt=1000*num/den
df=pd.DataFrame(rows,columns=['match','self','sum','n']).groupby(['match','self']).sum()
df['rt']=1000*df['sum']/df['n']
print(df);df.to_csv(folder/'all_rt.csv')
adv=rt[:,0]-rt[:,1]
print(np.quantile(adv,[.025,.5,.975],axis=1),np.mean(adv[0]>=28.7132),np.mean(adv[0]<=0))
pd.DataFrame(adv.T,columns=['mismatch','match']).to_csv(folder/'splits.csv',index=False)
