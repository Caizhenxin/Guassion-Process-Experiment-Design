"""v5.7 条件性预测核查。默认使用层级拟合的条件协方差，--individual 改用个体似然曲率作对照。"""
from pathlib import Path
import sys,io,json,contextlib
import numpy as np
import pandas as pd
base=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(base/'1_Code'/s) for s in ['DDM_Core','Experiment']]
import stage8_run as S,stage8 as S8,hier
from mapping import MappingParams
d=base/'2_Data/Real_Data/New_Design/_pipeline'
fits=json.loads((d/'stage8_phase_a_mt3_continue/continuation_results.json').read_text(encoding='utf8'))
assert fits['config']['p_between_neutral'] and fits['config']['model']=='M-T3'
paths=[Path(p['path']) for p in json.loads((d/'stage8_phase_a/participants.json').read_text(encoding='utf8'))]
with contextlib.redirect_stdout(io.StringIO()):
 people,rej=S.collect(paths,None,MappingParams(shape_model='lin',beta_P=0.,beta_SP=0.))
assert len(people)==29 and not rej
names=S.WITHIN_FREE_LIN
out=[]
# 逐次抽样核查，单独区分原模块计算的辅助统计量警告。
from collections import Counter
finite_counts=Counter()
fn=S8._aggregate_rows
def capture(obs,sims,stats,alpha,key=None):
 if key is None:
  for stat in stats:
   finite_counts[stat]+=int(sum(np.isfinite(s[stat]) for s in sims))
 return fn(obs,sims,stats,alpha,key=key)
S8._aggregate_rows=capture
for g in range(1,5):
 r=fits['groups'][str(g)]
 ppl=[q for q in people if int(q['group'])==g]
 assert len(ppl)==r['n_subjects']
 print('组',g,'N',len(ppl),flush=True)
 for i,q in enumerate(ppl):
  tb=q['t0_bounds']
  xm=np.asarray(r['fit']['modes'][i],float)
  lo,hi=hier._bounds_with_rho(names,tb)
  th=hier._from_x(xm,lo,hi)
  mp=q['p_base'].with_vector(names,th[:len(names)])
  cov=np.array(r['fit']['covs'][i],float)
  assert r['fit']['n_flipped']==0 and np.linalg.eigvalsh(cov).min()>0
  rng=np.random.default_rng(2000+100*g+i)
  xs=rng.multivariate_normal(xm,cov,size=20,check_valid='raise')
  dr=dict(names=names,p_map=mp,theta=np.array([hier._from_x(z,lo,hi) for z in xs]),n_flipped=0)
  if '--individual' in sys.argv:
   dr=S8.subject_laplace(q['tr'],names,mp,n_draws=20,seed=1000+i,bounds_override=tb)
  design={k:np.asarray(q['tr'][k]) for k in ('P','T','W','is_self','is_match')}
  pred=S8.ppc_table(q['tr'],design,dr,n_rep_draw=20,seed=(1000+i if '--individual' in sys.argv else 3000+100*g+i),with_cells=False)
  for x in pred['rows']:
   if x['stat'] in ['rt_p10','rt_p25','rt_p50','rt_p75','rt_p90','acc','omission_rate']:
    out.append(dict(group=g,stat=x['stat'],obs=x['obs'],pred=x['mean'],diff=x['mean']-x['obs'],inside=int(x['ok']),flipped=dr['n_flipped']))
df=pd.DataFrame(out)
assert len(df)==203 and np.isfinite(df[['obs','pred','diff']]).all().all()
print('有效次数',finite_counts)
print(df.groupby('stat')[['obs','pred','diff','inside']].mean().round(6))
print(df[df.stat=='acc'].groupby('group')[['obs','pred','diff']].mean().round(6))
tab=df.groupby(['group','stat'])[['obs','pred']].mean().unstack()
for v in ['obs','pred']:
 print(v,((tab[v]['rt_p90']-tab[v]['rt_p10'])/tab[v]['rt_p50']).round(5).to_list())

