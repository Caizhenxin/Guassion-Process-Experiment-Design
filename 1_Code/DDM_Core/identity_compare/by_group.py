import pandas as pd
d=pd.read_csv('recovery_diagnostics.csv',keep_default_na=False)
p=d.pivot(index=['truth','group'],columns='kind',values='score')
p['best']=p.idxmax(axis=1)
print(p.best.to_string())
print(d.gradient.max())
p.to_csv('recovery_by_group.csv')
