"""项目根目录执行 python -B -X utf8 .../05_样本与精度.py。只输出汇总，按正式拟合输入重算。"""
from pathlib import Path
import contextlib,io,json,sys,math
import numpy as np
import pandas as pd
from scipy import stats
root=Path.cwd()
sys.path[:0]=[str(root/'1_Code'/s) for s in ('DDM_Core','Experiment')]
import stage8_run as S,stage8_stage_in as SI,stage8_phase_a as A,intake as I
from mapping import MappingParams
data=root/'2_Data/Real_Data/New_Design'
tab=SI.screen(data,'w1800')
assert len(tab)==55 and tab.n_formal.sum()==31680
assert (tab.n_w1800==192).all()
hard=set();csv_qc=[]
for row in tab.itertuples():
 g,s=row.group,row.subject
 csv=data/f'Condition {g}'/f'EXP_data_group{g}_{s}.csv'
 raw,_=S.RF.load_file(csv)
 tr=S.RF.to_trials(raw);h,w=S.RF.validate_split(raw,tr)
 assert len(tr['T'])==576
 csv_qc.append([bool(h),bool(w),S.RF.tech_bad_rows(raw,tr).sum()])
 qc=I.quality_one(SI.R.load_files([csv]))
 if qc['hard']:
  hard.add(row.subject_id)
  print('质检硬警告',g, qc['hard'],qc['metrics']['acc_resp'],qc['metrics']['rt_med'],row.omit_w1800)
print('CSV 硬项文件/提示文件/超帧行',np.sum(csv_qc,axis=0))
print('质检名单是否等于建模排除表',hard==set(A.HARD_EXCLUDE))
tab['keep']=~tab.subject_id.isin(A.HARD_EXCLUDE)
print(tab.groupby(['group','keep','tier']).size().unstack(fill_value=0))
assert tab.keep.sum()==54 and sum(tab.tier=='main')==30
selected=tab[tab.tier=='main']
files=[data/f'Condition {r.group}'/f'exp_group{r.group}_subject{r.subject}.txt' for r in tab.itertuples()]
with contextlib.redirect_stdout(io.StringIO()):
 people,rej=S.collect(files,None,MappingParams(shape_model='lin',beta_P=0.,beta_SP=0.))
print('严格读取通过与未通过',len(people),len(rej))
people={(b['group'],b['subject']):b for b in people}
clean=[];qclist=[];effects=[];main=set()
for row in tab.itertuples():
 rec,_=S.RF.load_file(files[row.Index],stage='formal')
 full=S.RF.to_trials(rec)
 err,warn=S.RF.validate_split(rec,full)
 qclist.append([len(err),bool(warn),S.RF.tech_bad_rows(rec,full).sum()])
 from collections import Counter
 counts=Counter(zip(np.rint(full['T']*100).astype(int),np.rint(full['W']*10).astype(int),full['is_self'],full['is_match']))
 if err:print('TXT 正式段行数/设计格数/每格频次',len(full['T']),len(counts),Counter(counts.values()))
 assert list(dict.fromkeys(np.rint(full['W']*10)))==[8,12,18]
 if err:print('未通过结构检查',row.group,row.tier,[e[:12] for e in err])
 if row.tier!='main': continue
 t=people[(row.group,row.subject)]['tr']
 if row.keep:
  fast=(full['omission']==0)&(full['rt']<.20)
  dev=S.RF.dev_mask(full,rec)
  clean.append([fast.sum(),dev.sum(),(dev&fast).sum(),(dev&(full['omission']==1)).sum(),(dev|fast).sum()])
 resp=np.array(t['omission'])==0
 sf=np.array(t['is_self'])==1
 correct=(np.array(t['side'])==1)==np.array(t['is_match'])
 rt=np.asarray(t['rt'])*1000
 a=resp&~sf;c=resp&sf
 d=np.quantile(rt[a],[.1,.5,.9])-np.quantile(rt[c],[.1,.5,.9])
 effects.append([row.group,row.keep,row.subject_id not in hard,d[1],correct[c].mean()-correct[a].mean(),d[2]-d[0],len(rt),resp.sum()])
 if row.keep:main.add((row.group,row.subject))
ref=json.loads((data/'_pipeline/stage8_phase_a/participants.json').read_text(encoding='utf8'))
assert main=={(q['group'],q['subject']) for q in ref}
print('主分析过快/时长偏离/重合/偏离中遗漏/剔除',np.sum(clean,axis=0))
print('TXT 结构错误条目/有警告文件/技术异常行',np.sum(qclist,axis=0))
E=pd.DataFrame(effects,columns=['g','keep','strict','rt','acc','span','trials','responses'])
for e in [E[E.keep],E,E[E.strict]]:
 print('样本量',len(e),'拟合与作答数',e.trials.sum(),e.responses.sum())
 v=e[['rt','acc','span']]
 print('全体均值及标准误',v.mean().values,v.sem().values)
 print('组内标准误',v.groupby(e.g).sem().round(6))
 need=np.ceil((v.groupby(e.g).std()/[10,.03,30])**2).astype(int)
 print('据此重估',need,'最大值合计',need.max(axis=1).sum())
print('按留存比例换算总人数',math.ceil(55/(29/55)))
for n in [6,7,8,9,13,14,16,41]:
 se=32.6*(2/n)**.5
 print('组间差精度',n,round(32.6/n**.5,2),round(se,2),round(se*1.96,2))
for f in [0.2,0.244,0.3,0.354,0.45,0.244*math.sqrt(5)/6]:
 def pw(n):return stats.ncf.sf(stats.f.isf(.05,3,n-4),3,n-4,n*f*f)
 n=next(n for n in range(8,4000,4) if pw(n)>=.8)
 print('非中心F',f,n,n//4,pw(n),pw(n-4))
print('GPower算例',stats.ncf.sf(stats.f.isf(.05,15,54),15,54,30.72))

pilot=(root/'4_Reports/筛查_New_Design_20261024.md').read_text(encoding='utf-8-sig').splitlines()[23:35]
ns=np.array([math.ceil((float(q.split('|')[5])/float(q.split('|')[8]))**2) for q in pilot]).reshape(4,3)
print('预试归档SD反算',ns,ns.max(axis=1).sum())
g=pd.read_csv(root/'2_Data/Generate_Data/_power/power_precision_subjects.csv')
z=np.ceil((g.groupby('P')[['drt_med','d_acc','slope']].std()/[10,.03,30])**2).astype(int)
print('模拟归档反算',z,z.max(axis=1).sum())
assert ns.max(axis=1).sum()==55 and z.max(axis=1).sum()==57

