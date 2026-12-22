from summary import *
for k in ['common','interaction']:
    d=json.loads((root/f'retry_{k}_1.json').read_text())
    o=json.loads((root/f'{k}_1.json').read_text())
    a=load(k)
    a=pd.concat([a[a.g!=1],pd.read_csv(root/f'retry_{k}_1.csv')])
    print(k,d['success'],d['gradient'],'objective change',d['objective']-o['objective'],'test change',(np.array(d['scores'])-np.array(o['scores']))[:,-1,1].sum())
    print(summary(a,['match']).round(3))
