"""在项目根目录运行。原始指数模型与线性 M-T3 同网格、同模拟次数对照。仅进程内设定参数名，不更改源文件。"""
from pathlib import Path
import sys,numpy as np,pandas as pd
root=Path.cwd()
sys.path[:0]=[str(root/'1_Code'/s) for s in ('DDM_Core','Experiment')]
import design_fim as df, design_grid as grid, mapping,make_sim_figures as M
ref=pd.read_csv(root/'5_Reference/03_论文写作/figures_sim/sim_crlb.csv').set_index('param')
print('grid',M.T_LEVELS,M.W_LEVELS)
old=df.NAMES
try:
 for mode,truth,names in [('exp',df.TRUTH,old),('lin',grid.TRUTH_LIN.replace(dz_S=.10,beta_P=0.,beta_SP=0.,P_ref=30.),mapping.WITHIN_FREE_LIN)]:
  df.NAMES=list(names)
  print(mode,truth)
  for reps in ([12] if mode=='exp' else [12,120]):
   res=df.design_se(M.T_LEVELS,M.W_LEVELS,12,truth=truth,n_fim=reps,seed=0)
   print('simulation',reps,'trials',res['n_trials'],'omission',res['omission'],'n_bad',res['n_bad'],'cond',res['cond'])
   for i,k in enumerate(names):
    se=res['se'][i];tv=getattr(truth,k)
    cnt=int(np.ceil((se/.1/abs(tv))**2))
    print(k,round(tv,7),round(se,7),cnt)
    if mode=='exp':assert cnt==ref.loc[k,'n_for_10pct'] and abs(se-ref.loc[k,'se_per_subject'])<1.e-6
   print('delta_a vs beta_ST corr',res['corr'][names.index('delta_a'),names.index('beta_ST')])
finally:df.NAMES=old

