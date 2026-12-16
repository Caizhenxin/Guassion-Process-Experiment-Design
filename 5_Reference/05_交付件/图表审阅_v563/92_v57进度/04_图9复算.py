from pathlib import Path
import numpy as np,pandas as pd,sys,io,contextlib,runpy,importlib.util
from scipy import stats
R=Path.cwd()
A=R/'1_Code'
D=R/'2_Data'
G=D/'Generate_Data/TenRules_Revision_20260912'
V=A/'Python_for_Check/Visualization/V4'
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
# 在内存重建两种模拟与作答分布。沿用原图种子，省去原脚本写文件部分。
with open(__import__("os").devnull,"w",encoding="utf8") as nul, contextlib.redirect_stdout(nul):
 m=runpy.run_path(str(A/'DDM_Core/_scratch/_v54_fig_spe_old_vs_new.py'))
 spec=importlib.util.spec_from_file_location('oldgen',m['OLD_SCRIPT'])
 old=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(old)
 od,_=old.generate_dataset_s2(n_subjects=8,trials_per_sub=60,seed=42)
 rt,ism,corr,_,_=m['simulate_truth']()
 people,rej=m['S'].collect([Path(x['path']) for x in m['json'].loads(m['PARTS'].read_text(encoding='utf8'))],None,m['MappingParams'](shape_model='lin'))
 assert len(people)==29 and not rej
M=[]
for q in people:
 d=q['tr'];k=np.array(d['omission'])==0
 M.append(np.stack([np.array(d['rt'])[k],np.array(d['is_self'])[k],(np.array(d['side'])[k]==1)==(np.array(d['is_match'])[k]==1)]))
u,v,w=np.concatenate(M,axis=1)
print('旧生成器各反应',od.response.value_counts().to_dict())
def sample(dd):
 return dd.RT.to_numpy(),(dd.label=='self').to_numpy(),(dd.response==1).to_numpy()
def measures(t,s,c):
 return np.array([(np.median(t[~s])-np.median(t[s]))*1000,c[s].mean()-c[~s].mean()])
datasets=[sample(od[od.response!=0]),(rt,ism,corr),(u,v==1,w)]
baseline=pd.read_csv(D/'Real_Data/_spe_baseline/spe_level_summary_all.csv')
lit=baseline[(baseline.source=='lit')&(baseline.other_identity=='Stranger')].dropna(subset=['dRT_mean','dACC_mean'])
for ar in [sample(od)]+datasets:
 d=measures(*ar)
 print(len(ar[0]),round(ar[0].min(),4),round(ar[0].max(),4),d,[stats.percentileofscore(lit[k],x,kind='mean') for x,k in zip(d,['dRT_mean','dACC_mean'])])
for x,k in [(221,'dRT_mean'),(8,'dRT_mean'),(.258,'dACC_mean'),(.054,'dACC_mean')]:print('登记数值百分位',x,stats.percentileofscore(lit[k],x,kind='mean'))
with open(__import__("os").devnull,"w",encoding="utf8") as nul, contextlib.redirect_stdout(nul):
 s=runpy.run_path(str(V/'spe_reaction_window_analysis.py'))
 raw=s['load_all_data'](D/'Real_Data/UnExtact/raw')
 curves,tr=s['analyze_spe_windows_global'](raw)
print('滑窗',len(tr),tr.groupby(['groupID','Condition']).size().to_dict(),tr[['groupID','subjectID']].drop_duplicates().shape)
print('按键核查',pd.crosstab(tr.CorrectKey==tr.MatchKey,tr.Condition))
for ww,x in curves.items():
 b=pd.read_csv(V/f'outputs/spe_sliding_window_{ww}ms.csv')
 print(ww,len(x),len(b),np.allclose(x.spe,b.spe,equal_nan=True) if len(b)==len(x) else None,x.loc[x.spe.idxmax(),['rt_center_ms','spe']].values, x.loc[x.significant_05,['rt_lo_ms','rt_hi_ms']].agg(['min','max']).values)
obs=pd.read_csv(G/'crf/observed_crf.csv')
sim=pd.read_csv(G/'crf/simulated_crf.csv')
diff=pd.read_csv(G/'crf/crf_difference.csv')
full=pd.concat([pd.read_csv(a).assign(g=i) for i,a in enumerate(sorted((D/'Real_Data/HDDM_Ready').glob('hddm_data_group*_*.csv')))])
print('HDDM',len(full),len(full[full.omission==0]),full.subj_idx.nunique(),len(full[['g','subj_idx']].drop_duplicates()))
for lab,n in [('Self',1),('Stranger',0)]:
 z=full[(full.omission==0)&(full.identity==n)].copy()
 z['bin']=pd.qcut(z.rt.rank(method='first'),5,labels=range(1,6)).astype(int)
 zz=z.groupby('bin').response.mean()
 print(lab,len(z),zz.values, np.allclose(zz,obs[obs.identity==lab].p_matching))
print('模拟各档',sim.pivot_table(index=['engine','condition'],columns='bin',values='p_matching').round(3))
sens=pd.read_csv(D/'Generate_Data/Omission_Sensitivity/sensitivity_comparison.csv')
print('表6-1',sens[sens.parameter=='SPE_v'][['group_id','delta']].round(5))
print('LOCV',pd.read_csv(G/'model_comparison_refit/model_comparison_locv.csv').pivot(index='model',columns='target',values='locv_rmse').round(4))

# 保存汇总直方图和以文件为单位的描述性重抽区间，不保留个体记录。
hist=[]
for j,(t,sel,c) in enumerate(datasets):
 for mask,lab in [(sel,'self'),(~sel,'other')]:
  y,bins=np.histogram(t[mask],bins=np.arange(.15,2.401,.05),density=True)
  assert sum(np.histogram(t[mask],bins=bins)[0])==mask.sum()
  for l,v1 in zip(bins,y):hist.append([j,lab,l,v1,*measures(t,sel,c),len(t)])
pd.DataFrame(hist,columns=['panel','identity','left','density','dRT','dACC','n']).to_csv(dest/'04_直方分布.csv',index=False)
# 沿用原始分位分箱，按组和组内序号组成的文件单位成对抽样，固定原随机种子。
rawblocks=[a[['rt','response','identity']].values for _,a in full[full.omission==0].groupby(['g','subj_idx'])]
assert len(rawblocks)==88
def calc(z):
 out=[]
 for x in [1,0]:
  k=z[z[:,2]==x];order=np.argsort(k[:,0],kind='stable')
  bins=np.ceil(np.arange(len(k))*5/(len(k)-1)).astype(int).clip(1,5)
  out.append(np.bincount(bins,weights=k[order,1])[1:]/np.bincount(bins)[1:])
 return np.array(out)
orig=calc(np.concatenate(rawblocks))
assert np.allclose(orig.ravel(),obs[obs.identity!='all'].p_matching)
rng=np.random.default_rng(42)
boot=np.array([calc(np.concatenate([rawblocks[i] for i in rng.integers(0,88,88)])) for _ in range(500)])
lo,hi=np.percentile(boot,[2.5,97.5],axis=0)
z=obs[obs.identity!='all'].copy()
z['ci_lo']=lo.ravel();z['ci_hi']=hi.ravel()
z.to_csv(dest/'04_分位复核.csv',index=False)
print('旧实验分箱',z[['identity','bin','p_matching','ci_lo','ci_hi']].round(4).to_string(index=False))
tab=pd.read_csv(G/'refit/input_conditions_g3g8_refit.csv')
ms=tab[tab._gid>=3].M_ms.values
assert min(ms)>600
from importlib import import_module
sys.path.insert(0,str(A/'Python_for_Check/TenRules_Revision_20260912'))
mc=import_module('model_comparison_frozen6')
cp=pd.read_csv(G/'refit/sigmoid_params_old_vs_new.csv').set_index('param').new.to_dict()
pred=mc.sigmoid_a(ms,cp)
for b2 in [-1,0,1]:
 assert np.allclose(mc.sigmoid_a(ms,dict(cp,beta2=b2)),pred)
print('M',ms,'边界共同乘数',cp['base_scale_a']*(1+cp['beta1']),'低段参数变化后预测完全相同')

