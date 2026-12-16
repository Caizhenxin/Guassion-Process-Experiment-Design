"""v5.7 核查。项目根目录执行 python -B -X utf8 5_Reference/05_交付件/_tools/audit_v57.py。仅读取数据，输出汇总。"""
from pathlib import Path
import contextlib, io, json, runpy, sys
import numpy as np
import pandas as pd
from scipy import stats
base=Path(__file__).resolve().parents[3]
data=base/'2_Data/Real_Data'
sys.path[:0]=[str(base/'1_Code'/s) for s in ['DDM_Core','Experiment']]
import stage8_run as S
from mapping import MappingParams
parts=json.loads((data/'New_Design/_pipeline/stage8_phase_a/participants.json').read_text(encoding='utf8'))
with contextlib.redirect_stdout(io.StringIO()):
 people,rej=S.collect([Path(q['path']) for q in parts],None,MappingParams(shape_model="lin"))
assert len(people)==29 and not rej
frames=[];effects=[]
for i,person in enumerate(people):
 t=person['tr']
 resp=np.array(t['omission'])==0
 m=np.array(t['is_match'])==1
 sf=np.array(t['is_self'])==1
 correct=(np.array(t['side'])==1)==m
 rt=np.asarray(t['rt'])*1000
 frames.append(pd.DataFrame(dict(Subject=str(i),Level="all",Matching=np.where(m,'matching','nonmatching'),
  Shape_Standardized_Identity=np.where(sf,'Self','Stranger'),RT_ms=np.where(resp,rt,np.nan),ACC=np.where(resp,correct,np.nan))))
 def diff(k):
  return np.median(rt[~sf&k])-np.median(rt[sf&k]), np.mean(correct[sf&k])-np.mean(correct[~sf&k])
 effects.append([*diff(resp),*diff(resp&m),*diff(resp&~m),*diff(resp&correct)[:1]])
a=pd.concat(frames,ignore_index=True)
print('两组变化不替换原有拟合，ΔRT 为他人减自我，ΔACC 为自我减他人')
print('拟合输入 / 响应 / 匹配响应',len(a),a.ACC.count(),a[a.Matching=='matching'].ACC.count())
assert a.ACC.count()==13541
pe=runpy.run_path(str(base.parent/'SPE_Database_backup/Datasets/11_Practice-Effect/practice_effect_workflow.py'))
x=pe['prep_trials'](a)
w=pe['compute_subject_level_spe'](x,'Level',min_cell=5)
assert len(w)==29
print('匹配正确范围内 / MAD后',x.is_rt_trial.sum(),x.RT_trim.count())
b=pd.read_csv(data/'_spe_baseline/spe_level_summary_all.csv')
lit=b[(b.source=='lit')&(b.other_identity=='Stranger')].dropna(subset=['dRT_mean','dACC_mean'])
assert len(lit)==71
print('数据库条目及可计算数',b[b.source=='lit'].groupby('other_identity').agg({'dataset':'size','dRT_mean':'count','dACC_mean':'count'}))
print('基准正值数', (lit[['dRT_mean','dACC_mean']]>0).sum().to_dict())
print(lit[['dRT_mean','dACC_mean']].describe(percentiles=[.05,.25,.5,.75,.95]))
assert (lit.dACC_mean>0).sum()==66
records=pd.read_csv(data/'_spe_baseline/spe_subject_level_lit.csv')
print('被试与身份记录',len(records),records[['dRT','dACC']].count().to_dict())
def report(label,v,dist=None):
 v=np.array(v,float)
 assert np.isfinite(v).all()
 se=stats.sem(v);h=se*stats.t.ppf(.975,len(v)-1)
 print(label,len(v),*(round(float(t),6) for t in (v.mean(),se,v.mean()-h,v.mean()+h)),(v>0).sum(),('P=%.4f'%stats.percentileofscore(lit[dist],v.mean(),kind='mean')) if dist else '')
e=np.array(effects).T
for i,n in enumerate(['全部RT','全部ACC','匹配RT','匹配ACC','非匹配RT','非匹配ACC','正确RT']):report(n,e[i],['dRT_mean','dACC_mean'][i] if i<2 else None)
report('RT交互',e[2]-e[4]);report('ACC交互',e[3]-e[5])
report('基准RT',w.SPE_RT,'dRT_mean');report('基准ACC',w.SPE_ACC,'dACC_mean')
print('最少单元',w[['n_rt_self','n_rt_other','n_acc_self','n_acc_other']].min().to_dict())
print('文献中位数',lit[['dRT_mean','dACC_mean']].median().to_dict())
# 两水平被试内对比的 F 等于差值单样本 t 的平方。先从每人的逐试次数据重建四格。
cell_data=[]
for fr in frames:
 r={}
 for k,id_,cond in [('sm','Self','matching'),('sn','Self','nonmatching'),('om','Stranger','matching'),('on','Stranger','nonmatching')]:
  z=fr[(fr.Shape_Standardized_Identity==id_)&(fr.Matching==cond)].dropna()
  r[k+'_n']=len(z)
  r[k+'_rt']=z.RT_ms.median()/1000
  r[k+'_acc']=z.ACC.mean()
 for prefix,tag in [('s','self'),('o','other')]:
  n1,n2=[r[prefix+k+'_n'] for k in 'mn']
  h=stats.norm.ppf((r[prefix+'m_acc']*n1+.5)/(n1+1))
  fa=stats.norm.ppf(((1-r[prefix+'n_acc'])*n2+.5)/(n2+1))
  r[tag+'_d']=h-fa
  r[tag+'_c']=-(h+fa)/2
 cell_data.append(r)
cells=pd.DataFrame(cell_data)
cache=pd.DataFrame(json.loads((data/'New_Design/_pipeline/v54_29/spe_interaction_29.json').read_text(encoding='utf8')))
assert np.allclose(cache[cells.columns],cells)
print('四格池化中位数',a.groupby(['Shape_Standardized_Identity','Matching']).RT_ms.median())
print('池化分位',a.groupby('Shape_Standardized_Identity').RT_ms.quantile([.1,.25,.5,.75,.9]))
print('总体中位及正确率',a.RT_ms.median(),a.ACC.mean(),a.groupby('Shape_Standardized_Identity').ACC.mean())
print('四格逐人中位数的中位数与均值',cells.filter(regex='_rt').agg(['median','mean'])*1000)
for g in range(1,5):
 ix=cache.group==g
 print(g,e[0,ix].mean(),e[1,ix].mean(),np.median(e[0,ix]))
for metric in ['rt','acc']:
 sm,sn,om,on=[cells[k+'_'+metric] for k in ('sm','sn','om','on')]
 for key,d in [('身份',(sm+sn-om-on)/2),('匹配',(sm+om-sn-on)/2),('交互',(sm-om)-(sn-on))]:
  t,pval=stats.ttest_1samp(d,0)
  print(metric,key,'F(1,28)',round(t*t,6),'p',pval)
for key in ['d','c']:
 v=cells['self_'+key]-cells['other_'+key]
 report('SDT '+key,v)
print('命中与虚报',cells.sm_acc.mean(),cells.om_acc.mean(),1-cells.sn_acc.mean(),1-cells.on_acc.mean())
# 文献阶段比较按身份及阶段分别计数。
practice=pd.read_csv(data/'_spe_baseline/spe_level_summary_practice.csv')
s=practice[practice.other_identity=='Stranger']
q=s.pivot(index='dataset',columns='level',values=['dRT_mean','dRT_dz','n_dRT']).dropna()
print('练习库数据集数、陌生人数据集及阶段条目、完整两阶段数据集数',practice.dataset.nunique(),s.dataset.nunique(),len(s),len(q))
assert len(q)==6
print(q.to_string())
for k in ['dRT_mean','dRT_dz']:
 change=q[k].practice-q[k].main
 print(k,'练习减正式正值数',sum(change>0),'分位数',change.quantile([.25,.5,.75]).values)
raw=data/'UnExtact/raw'
pairs=[]
for file in raw.glob('EXP_data_group8_*.csv'):
 u=pd.read_csv(file);v=pd.read_csv(raw/file.name.replace('group8_','group7_'))
 assert u.drop(columns=['groupID','T']).equals(v.drop(columns=['groupID','T']))
 pairs.append(len(u))
print('旧记录对数/行数',len(pairs),sum(pairs))
gen=base/'2_Data/Generate_Data/TenRules_Revision_20260912'
for folder in ('model_comparison','model_comparison_refit'):
 print(folder,pd.read_csv(gen/folder/'model_comparison_summary.csv').set_index('model').aggregate_rmse.round(5).to_dict())
print(pd.read_csv(gen/'refit/ppc_refit_by_identity.csv').groupby('stat').inside95.agg(['sum','size']))
def old_stats(files):
 rows=[]
 for file in files:
  d=pd.read_csv(file)
  d=d[d.stage=='formal']
  assert len(d)==520
  ok=d[(d.Correct==1)&d.RT.between(.150,d['T'].iloc[0]+d.W.iloc[0])]
  labels=ok.Label.str.lower()
  assert min(sum(labels=='self'),sum(labels=='stranger'))>=5
  assert (d.Response.isna()==d.RT.isna()).all()
  diff=1000*(ok.RT[labels=='stranger'].mean()-ok.RT[labels=='self'].mean())
  rows.append((int(d.groupID.iloc[0]),diff,100*(1-d.Correct.mean()),100*d.RT.isna().mean()))
 return pd.DataFrame(rows,columns=['group','dRT','incorrect','omission'])
old=old_stats(sorted(raw.glob('EXP_data_group*.csv')))
print('仅正式试次')
print(old.groupby('group').agg({'dRT':['mean','sem','count'],'incorrect':'mean','omission':'mean'}).round(4))
emp=raw.parent/'emp_data'
print('原编号')
print(old_stats(sorted(emp.glob('EXP_data_group[89]_*.csv'))).groupby('group').mean())
print('分组P',[(int(g),list(set(float(np.array(q['tr']['P'])[0]) for q in people if q['group']==g))) for g in sorted(set(q['group'] for q in people))])
print('按毫秒保留六位后正/负/零',[(sum(v>0),sum(v<0),sum(v==0)) for v in [np.round(e[i],6) for i in (2,4)]])
print('反应时<=400',np.mean(a.RT_ms.dropna()<=400),a.loc[a.RT_ms<=400,'ACC'].mean(),a.loc[a.RT_ms>400,'ACC'].mean())
print('分组按键秒',[(g,round(float(np.median(np.concatenate([np.array(q['tr']['rt'])[np.array(q['tr']['omission'])==0] for q in people if q['group']==g]))),3)) for g in range(1,5)])
print('第2组原汇总（原脚本 RT 按自我减他人，论文已换向）',[(k,v) for k,v in json.loads((data/'New_Design/_pipeline/v54_29/channel_source_29.json').read_text(encoding='utf8'))['observed'].items() if isinstance(v,(int,float))][:9])
cc=pd.read_csv(gen/'convergence/convergence_summary.csv')
core=['v(0)','v(1)','a','t','z_trans']
cc=cc[cc.param.isin(core)].copy()
cc['ok']=(cc.rhat_split<=1.01)&(cc.ess>=400)
print(cc.groupby('scheme').agg({'ok':['sum','count'],'rhat_split':'max','ess':'min'}))
print(cc[cc.scheme=='main'].groupby('group').ok.mean())
multi=pd.read_csv(gen/'refit/convergence_multichain.csv')
print(multi.groupby('param').agg({'rhat':'max','ess':'min'}))
r=pd.read_csv(gen/'param_recovery_refit/recovery_by_job.csv')
r=r[(r.kind=='condition')&(r.group_id>=3)]
for k,g in r.groupby('scheme'):
 print(k,len(g),g.v_self_true.corr(g.v_self_est),g.t_true.corr(g.t_est),g.SPE_v_true.corr(g.SPE_v_est))
# 使用 --channels 复算旧脚本和固定练习效应后的 M-T3，对照同一组与种子。
if '--channels' in sys.argv:
 sys.argv.remove('--channels')
 # 同步改变第二段漂移倍率与练习量固定项，保留原模板、其他参数、随机种子和采样器。
 from dataclasses import replace
 from unittest.mock import patch
 import twophase as tp
 c=runpy.run_path(str(base/'1_Code/DDM_Core/_scratch/_v54_channel_source_29.py'))
 g2=next(q for q in people if int(q['group'])==2)
 u,n=c['cells_from_design'](g2['tr'])
 g=c['group_params']('2',g2['t0_bounds'])
 print('设计模板',g.shape_model, g.P_ref,g.beta_P,g.t0,len(n),n.sum())
 orig=tp.sample_step
 expected=json.loads((data/'New_Design/_pipeline/v54_29/channel_source_29.json').read_text(encoding='utf8'))['fitted']
 for ratio,neutral in [(0.8,False),(1.,True)]:
  if neutral:g=replace(g,beta_P=0.,beta_SP=0.,P_ref=30.)
  def simulate(v,v2,*args,**kwargs):
   assert np.isclose(v2,.8*v)
   return orig(v,ratio*v,*args,**kwargs)
  for label,changes in [('全部通道（拟合值）',{}),('dz_S = 0',dict(dz_S=0)),('beta_S = 0',dict(beta_S=0)),('beta_ST = 0',dict(beta_ST=0)),('三条全关',dict(beta_S=0,beta_ST=0,dz_S=0))]:
   with patch.object(tp,'sample_step',simulate),contextlib.redirect_stdout(io.StringIO()):
    out=c['report'](label,*c['sim'](u,n,replace(g,**changes)))
   vals=[out[k] for k in ('d_rt_match','d_rt_nonmatch','d_acc_match','d_acc_nonmatch')]
   if ratio==.8:
    assert all(np.isclose(expected[label][k],out[k]) for k in out if k!='cells')
   print(ratio,label,'RT/ACC',np.round(np.array(vals)*[-1,-1,1,1],5),flush=True)
 
# 如需重绘，额外传入图形输出目录，数据来自同一次复算。
if len(sys.argv)<2: sys.exit(0)
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
dest=Path(sys.argv[1]); dest.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':9,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.unicode_minus':False,'axes.titleweight':'bold','axes.titlepad':9,'axes.titlesize':10,'xtick.major.size':0,'ytick.major.size':0,'text.color':'#132f43','axes.labelcolor':'#132f43'})
blue,red,green,grey='#26679a','#bd4935','#107769','#627785'
def grid(ax,axis='y'):
 ax.set_axisbelow(True);ax.grid(axis=axis,ls=':',lw=.6,color='#ced7dd')
def bars(ax,values,names,colors):
 for i,(v,c) in enumerate(zip(values,colors)):
  av=np.mean(v); h=stats.sem(v)*stats.t.ppf(.975,len(v)-1)
  ax.scatter(i+np.random.default_rng(i).uniform(-.15,.15,len(v)),v,color=c,alpha=.42,s=11,lw=0)
  ax.errorbar(i+.22,av,yerr=h,color=c,marker='D',ms=4,capsize=3,lw=1.5)
 ax.set_xticks(range(len(names)),names);ax.set_xlim(-.38,len(names)-.56);grid(ax)
 ax.axhline(0,color=grey,ls='--',lw=.7)
rows=pd.DataFrame(json.loads((data/'New_Design/_pipeline/v54_29/spe_interaction_29.json').read_text(encoding='utf8')))
assert np.allclose((rows.om_rt-rows.sm_rt)*1000,e[2])
fig,axes=plt.subplots(2,2,figsize=(8.3,5.85))
a1,a2,a3,a4=axes.ravel()
for ax,vv,title in [(a1,[e[2],e[4]],'A   反应时优势（ms）'),(a2,[e[3]*100,e[5]*100],'B   正确率优势（百分点）')]:
 bars(ax,vv,['匹配','非匹配'],[red,blue]);ax.set_title(title,loc='left')
for i,(col,label,c) in enumerate([('s','自我',red),('o','他人',blue)]):
 v=[rows[col+k+'_rt']*1000 for k in ('m','n')]
 a3.errorbar(np.arange(2)+(i-.5)*.065,[q.mean() for q in v],yerr=[stats.sem(q)*stats.t.ppf(.975,28) for q in v],color=c,marker=['o','s'][i],capsize=3,lw=1.3,ls=['-','--'][i],label=label)
a3.set_xticks([0,1],['匹配','非匹配']);a3.set_xlim(-.23,1.23);a3.set_title('C   逐人反应时中位数的均值（ms）',loc='left');grid(a3)
a3.legend(frameon=False,ncol=2,loc='upper left',fontsize=8,handlelength=1.2)
a3.set_ylim(590,817)
bars(a4,[rows.self_d-rows.other_d,rows.self_c-rows.other_c],['辨别力 Δd′','判据 Δc'],[green,grey]);a4.set_title('D   信号检测指标差值（自我减他人）',loc='left')
fig.subplots_adjust(left=.075,right=.975,bottom=.085,top=.93,wspace=.27,hspace=.45)
fig.savefig(dest/'fig82.png',dpi=320);plt.close(fig)
fig=plt.figure(figsize=(8.3,6.0))
gs=fig.add_gridspec(2,2,height_ratios=[1,1.13],left=.09,right=.979,bottom=.12,top=.88,wspace=.27,hspace=.62)
aa=fig.add_subplot(gs[0,:]);ab=fig.add_subplot(gs[1,0]);ac=fig.add_subplot(gs[1,1])
q=lit.sort_values('dRT_mean')
aa.scatter(q.dRT_mean,np.arange(1,len(q)+1),s=np.clip(q.n_subj,8,130)*.56,c=blue,alpha=.72,edgecolors='white',lw=.35)
aa.set_xlabel('反应时优势（ms）');aa.set_ylabel('数据集排序');aa.set_yticks([1,20,40,60,71]);aa.set_ylim(-3,76)
for v,c,ls,txt in [(w.SPE_RT.mean(),red,'--','本研究 47.1'),(q.dRT_mean.median(),green,':','文献中位数 75.9'),(8,grey,'-.','新生成器 8'),(221,'#856199','--','旧生成器 221')]:
 aa.axvline(v,color=c,ls=ls,lw=1.35,label=txt)
aa.legend(loc='lower left',bbox_to_anchor=(0,1.0),ncol=4,frameon=False,fontsize=8.5)
fig.text(.09,.955,'A   自我与陌生人的反应时差（71 个数据集）',weight='bold',fontsize=10)
grid(aa,'x')
ab.set_title('B   不同对比身份的反应时优势（ms）',loc='left')
for i,(name,label) in enumerate(zip(['Acquaintance','Close','NonPerson','Stranger','Celebrity'],['熟人','亲密他人','非人对象','陌生人','名人'])):
 v=b[(b.source=='lit')&(b.other_identity==name)].dRT_mean.dropna()
 ab.scatter(v,i+np.random.default_rng(7).uniform(-.22,.22,len(v)),s=11,alpha=.5,color=blue,lw=0)
 ab.plot(v.median(),i,'D',color=red,ms=4)
ab.set_yticks(range(5),['熟人','亲密他人','非人对象','陌生人','名人'],fontsize=8);ab.invert_yaxis();ab.axvline(0,c=grey,ls='--',lw=.7);grid(ab,'x')
order=[1,2,3,4,7,8,5,6]
ac.set_title('C   旧实验正式试次的反应时优势（ms）',loc='left')
for i,k in enumerate(order):
 v=old[old.group==k].dRT;ac.errorbar(i,v.mean(),yerr=stats.sem(v),color=red if k in (7,8) else blue,marker='o',ms=4,capsize=2,lw=1)
ac.set_xticks(range(8),[f'G{k}\n{t}' for k,t in zip(order,[300,600,600,600,800,800,1100,1500])],fontsize=7.3)
ac.set_xlabel('设计组与 W（ms）');ac.axhline(0,c=grey,ls='--',lw=.7);grid(ac)
fig.savefig(dest/'fig91.png',dpi=320);plt.close(fig)


# 图8-1。按人整组重抽，在每个样本中重算池化分位数，保留同一人的配对关系。
fig=plt.figure(figsize=(8.3,5.8))
gs=fig.add_gridspec(2,2,left=.086,right=.97,bottom=.104,top=.929,hspace=.59,wspace=.29)
a1=fig.add_subplot(gs[0,0]);a2=fig.add_subplot(gs[0,1]);a3=fig.add_subplot(gs[1,0])
ds=gs[1,1].subgridspec(1,2,wspace=.27)
a4=fig.add_subplot(ds[0,0]);a5=fig.add_subplot(ds[0,1])
qlevels=np.array([10,25,50,75,90])
arr=[[fr.loc[fr.Shape_Standardized_Identity==lab,'RT_ms'].dropna().values for fr in frames] for lab in ['Self','Stranger']]
def paired_stats(idx):
 vals=[np.concatenate([s[k] for k in idx]) for s in arr]
 return np.percentile(vals[1],qlevels)-np.percentile(vals[0],qlevels)
for s,c,lab in zip(arr,[red,blue],['自我','他人']):
 v=np.concatenate(s)
 a1.hist(v/1000,bins=np.arange(.15,1.91,.025),density=True,alpha=.5,color=c,label=f'{lab}  {np.median(v):.0f} ms')
 a1.axvline(np.median(v)/1000,color=c,ls='--',lw=1)
a1.set_title('A   已响应试次的反应时分布',loc='left',pad=10)
a1.set_ylabel('概率密度');a1.set_xlabel('反应时（秒）');a1.set_xlim(.15,1.85)
a1.legend(frameon=False,fontsize=8,loc='upper right',title='池化中位数',title_fontsize=8)
dn=paired_stats(range(29))
sd=np.mean([fr.RT_ms.std() for fr in frames])
print('组内标准差均值 / 正态等方差重叠近似',sd,2*stats.norm.cdf(-dn[2]/(2*sd)))
rng=np.random.default_rng(7)
lo,hi=np.percentile([paired_stats(rng.integers(0,29,29)) for _ in range(2000)],[2.5,97.5],axis=0)
print('被试整组重抽区间',lo,hi)
a2.set_title('B   池化反应时的分位差',loc='left',pad=10)
a2.axhline(0,color=grey,ls='--',lw=.8)
a2.errorbar(qlevels,dn,yerr=[dn-lo,hi-dn],fmt='o-',color=green,ms=4,capsize=3,lw=1.25)
a2.set_ylabel('他人减自我（ms）');a2.set_xlabel('反应时百分位');a2.set_xticks(qlevels)
a2.set_xlim(2,98);grid(a2)
a3.set_title('C   逐人的反应时中位数差',loc='left',pad=11)
a3.barh(range(1,30),np.sort(e[0]),color=blue,height=.72)
a3.set_ylabel('按差值排序的被试');a3.set_xlabel('他人减自我（ms）');a3.set_yticks([1,8,15,22,29]);a3.set_ylim(0,30)
a3.set_xlim(0,115);grid(a3,'x')
a3.axvline(e[0].mean(),color=red,ls='--',lw=1)
a3.text(38,5,'均值 +32.7 ms',color=red,fontsize=8.5)
groupvals=[]
for g in range(1,5):
 ix=np.flatnonzero((cache.group==g).values)
 v=pd.concat([frames[k] for k in ix]).groupby('Shape_Standardized_Identity').ACC.mean()
 groupvals.append([paired_stats(ix)[2],100*(v['Self']-v['Stranger'])])
print('练习量组池化 RT差 / 准确率差（百分点）',groupvals)
a4.set_title('D   各练习量组的池化差值',loc='left',pad=11)
for ax,values,c,label,lim in zip([a4,a5],np.array(groupvals).T,[blue,green],['ΔRT（ms）','ΔACC（百分点）'],[42,12]):
 ax.barh(range(4),values,color=c,height=.53)
 ax.set_xlim(0,lim);ax.set_ylim(3.55,-.55);ax.set_xlabel(label)
 ax.set_yticks(range(4),['0','8','32','120'] if ax is a4 else ['']*4)
 for j,v in enumerate(values):
  ax.text(v+lim*.025,j,f'{v:.0f}' if ax is a4 else f'{v:.1f}',fontsize=8,va='center')
 ax.set_xticks([0,15,30] if ax is a4 else [0,4,8]);grid(ax,'x')
a4.set_ylabel('练习量（次）')
fig.savefig(dest/'fig81.png',dpi=320);plt.close(fig)
