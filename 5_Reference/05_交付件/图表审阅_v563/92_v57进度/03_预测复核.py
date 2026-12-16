"""复算配置C，按原函数和原随机数逐次提取仅作答正确率。只读仓库分析输入。"""
from pathlib import Path
import sys,numpy as np,pandas as pd
from unittest.mock import patch
src=Path.cwd()/'1_Code/Python_for_Check/TenRules_Revision_20260912'
sys.path.insert(0,str(src))
import refit_downstream_update as m
target=Path(__file__).resolve().parent
base=m.OUT_DATA_DIR/'refit'
original=m.behavior_stats
buf=[]
def capture(*args,**kwargs):
 q=original(*args,**kwargs)
 buf.append(q)
 if len(buf)%603==0:print('完成组数',len(buf)//603,flush=True)
 return q
with patch.object(m,'behavior_stats',capture),patch.object(pd.DataFrame,'to_csv',lambda *args,**kw:None):
 m.run_ppc_refit(200,42)
assert len(buf)==6*201*3
stats=['acc_all','omission_rate','correct_rt_mean_ms','correct_rt_q50_ms','acc_responded']
summ=[]
for i,g in enumerate(m.FROZEN_GROUPS):
 for j,lab in enumerate(['all','self','stranger']):
  rows=buf[i*603+j:(i+1)*603:3]
  for k in stats:
   obs=rows[0][k]
   sims=np.array([z[k] for z in rows[1:]])
   assert np.isfinite(sims).all()
   lo,md,hi=np.percentile(sims,[2.5,50,97.5])
   summ.append([g,lab,k,obs,md,lo,hi,int(lo<=obs<=hi)])
b=pd.read_csv(base/'ppc_refit_by_identity.csv')
a=pd.DataFrame(summ,columns=b.columns)
r=a.merge(b,on=['group_id','identity','stat'])
assert len(r)==72
for key in list(b)[3:]:
 delta=np.max(abs(r[key+'_x']-r[key+'_y']))
 print(key,delta)
 assert delta<1e-8
print(a.groupby('stat').inside95.sum())
a.to_csv(target/'03_配置C预测复核.csv',index=False,encoding='utf-8-sig')

