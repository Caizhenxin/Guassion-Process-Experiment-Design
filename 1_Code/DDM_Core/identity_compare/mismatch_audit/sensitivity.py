from summary import *
names=['symmetric','common','interaction']
scores={}
for k in names:
    a=[];clip=[];gg=[]
    for g in range(1,5):
        d=json.loads((root/f'{k}_{g}.json').read_text())
        pars=np.array(d['physical'])
        gg.extend([g]*len(pars))
        a.extend(np.array(d['scores'])[:,-1,1])
        for dr,bt,bs,bst,_,_,_,_,_,_,bm,bi in pars:
            vals=[dr+bt*(t-.1)+s*(bs+bst*(t-.1))+u*(bm+s*bi) for t in [.03333,.08333,.14999,.24998] for s in [0,1] for u in [0,1]]
            clip.append(min(vals))
    scores[k]=np.array(a)
    print(k,'subjects with clipping',sum(np.array(clip)<=1e-6),'near zero',sum(np.abs(clip)<.0001))
for a,b in [('common','symmetric'),('interaction','symmetric'),('interaction','common')]:
    z=scores[a]-scores[b]
    print(a,b,'delta,SE',z.sum(),z.std(ddof=1)*np.sqrt(len(z)),'group scores',[z[np.array(gg)==g].sum() for g in range(1,5)])
rows=[]
for k in ['obs','off_z']+names:
    df=load(k)
    for g in [0,1,2,3,4]:
        z=summary(df[df.g!=g],['match'])
        rows.append([k,g,z.loc[0,'adv'],z.loc[1,'adv']])
z=pd.DataFrame(rows,columns=['kind','excluded_group','mismatch','match'])
print(z.pivot(index='excluded_group',columns='kind',values='mismatch').round(2))
z.to_csv(root/'group_sensitivity.csv',index=False)
