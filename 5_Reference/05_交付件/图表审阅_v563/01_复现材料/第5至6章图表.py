from pathlib import Path
import numpy as np,pandas as pd,docx,matplotlib as mpl,io
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from PIL import Image
B=Path(__file__).resolve().parents[1]
R=B.parents[2];D=R/'2_Data'
O=B/'01_复现材料'/'高清图';O.mkdir(exist_ok=True)
K=B/'00_当前交付';K.mkdir(exist_ok=True)
a=pd.read_csv(D/'Real_Data/HDDM_Traces/all_groups_ddm_params.csv').sort_values('group_id')
root=D/'Generate_Data/TenRules_Revision_20260912/param_recovery_refit'
x=pd.read_csv(root/'recovery_by_job.csv')
z=x[(x.kind=='condition') & x.group_id.between(3,8)]
q=x[x.kind=='curve'].copy()
q['bin']=pd.cut(q.realized_omission,[0,.05,.10,.15,.20,.25,.35,.50,1])
params=['v_self','v_stranger','a','t','z','SPE_v']
for k in params:
 assert np.allclose(x[k+'_est']-x[k+'_true'],x[k+'_bias'])
 assert (z[k+'_true'].between(z[k+'_lo'],z[k+'_hi'])==z[k+'_covered']).all()
assert len(z)==36 and z.groupby(['group_id','scheme']).size().eq(3).all()
means=q.groupby(['scheme','bin'],observed=True).mean(numeric_only=True)
counts=q.groupby(['scheme','bin'],observed=True).size()
summary=pd.read_csv(root/'recovery_summary_main_scope.csv').set_index(['scheme','param'])
doc=docx.Document(next((B/'第四轮').glob('毕业论文*第四轮审阅.docx')))
def val(c):return float(c.text.replace('−','-').rstrip('%'))
for j,scheme in enumerate(['censor','drop']):
 m=means.loc[scheme]
 for i,(_,r) in enumerate(m.iterrows()):
  cells=doc.tables[15].rows[i+1].cells
  assert round(100*r.realized_omission)==val(cells[0])
  for n,k in enumerate(['v_self','a','SPE_v']):
   assert abs(r[k+'_bias']-val(cells[1+3*j+n]))<.00051
 for i,k in enumerate(params):
  row=summary.loc[(scheme,k)]
  sel=z[z.scheme==scheme]
  assert np.allclose([sel[k+'_bias'].mean(),(sel[k+'_bias']**2).mean()**.5,sel[k+'_covered'].mean()],[row.bias,row.rmse,row.coverage])
  assert round(100*row.coverage)==val(doc.tables[16].rows[i+1].cells[3+3*j])
print(counts.loc['censor'].tolist())
ink='#20364a';blue='#18668b';gold='#b75c16';grey='#687886';colors=[grey]*2+[gold]*2+[blue]*4
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8998a4','axes.linewidth':.6,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':2,'ytick.major.size':2,'xtick.labelsize':7.4,'ytick.labelsize':7.4,'pdf.fonttype':42,'mathtext.fontset':'dejavusans'})
def save(f,n):
 f.savefig(O/(n+'.png'),dpi=400)
 f.savefig(O/(n+'.pdf'))
 plt.close(f)

mpl.rcParams.update({'xtick.labelsize':8,'ytick.labelsize':8,'font.size':8.3})
styles=[('censor',blue,'o','-'),('drop',gold,'s','--')]
def legend(f,diagonal=False):
 handles=[Line2D([],[],ls='none' if diagonal else ls,marker=mk,color=c,ms=4,lw=1.2,label=g.title()) for g,c,mk,ls in styles]
 if diagonal:handles.append(Line2D([],[],ls='--',color=grey,lw=.9,label='完全恢复'))
 f.legend(handles=handles,loc='lower center',ncol=len(handles),frameon=False)
def head(ax,t):
 ax.set_title(t,loc='left',fontsize=8.6,fontweight='bold',pad=6)
# Paired forest plot of the historical three parameters
f,(l,r)=plt.subplots(1,2,figsize=(5.14,4.12),sharey=True,gridspec_kw={'width_ratios':[1.72,1]})
f.subplots_adjust(left=.085,right=.98,top=.90,bottom=.18,wspace=.12)
head(l,'A   漂移率');head(r,'B   边界间距 $a$')
l.axvline(0,ls='--',lw=.7,color=grey)
for ax in (l,r):
 ax.set_ylim(8.55,.45);ax.set_yticks(range(1,9),[f'G{i}' for i in range(1,9)])
 for j in [1,3,5,7]:ax.axhspan(j-.5,j+.5,fc='#f1f5f7',zorder=-3)
for ax,k,off,col,mk,label in [(l,'v_self',-.16,blue,'o','自我'),(l,'v_stranger',.16,gold,'s','陌生人'),(r,'a',0,ink,'D','边界间距')]:
 v=a[k+'_mean'];ax.errorbar(v,a.group_id+off,xerr=[v-a[k+'_q025'],a[k+'_q975']-v],fmt=mk,color=col,ms=3.8,capsize=2,lw=1,label=label)
l.set(xlim=(-9.7,5),xticks=[-9,-6,-3,0,3]);r.set(xlim=(.3,3.7),xticks=[.5,1.5,2.5,3.5])
f.legend(loc='lower center',ncol=3,frameon=False)
save(f,'图5-2')
f,axes=plt.subplots(3,1,figsize=(5.14,5.32),sharex=True)
f.subplots_adjust(left=.153,right=.96,top=.946,bottom=.16,hspace=.55)
for ax,k,label in zip(axes,['v_self','a','SPE_v'],['A   自我漂移率 $v_{self}$','B   边界间距 $a$','C   漂移率差 $SPE_v$']):
 head(ax,label);ax.axhline(0,color=grey,lw=.7,ls=':');ax.set_ylabel('平均偏倚')
 for g,c,mk,ls in styles:
  m=means.loc[g];ax.plot(m.realized_omission*100,m[k+'_bias'],ls=ls,marker=mk,lw=1.25,ms=4,color=c)
 ax.set_xlim(1,67);ax.set_xticks([5,9,12,15,23,35,43,63])
 ax.margins(y=.15)
axes[0].set_yticks([-3,-2,-1,0])
axes[-1].set_xlabel('分组后的平均遗漏率（%）')
legend(f);save(f,'图6-2')
f,axes=plt.subplots(2,2,figsize=(5.14,5.38))
f.subplots_adjust(left=.135,right=.97,top=.94,bottom=.15,hspace=.48,wspace=.34)
for i,(ax,k,label,lims,ticks) in enumerate(zip(axes.flat,['v_self','v_stranger','a','SPE_v'],['A   自我漂移率','B   陌生人漂移率','C   边界间距','D   漂移率差'],[(-2.25,2.1),(-2.25,2.1),(.82,1.56),(-.07,1.17)],[[-2,-1,0,1,2],[-2,-1,0,1,2],[.9,1.1,1.3,1.5],[0,.3,.6,.9]])):
 head(ax,label);ax.set(xlim=lims,ylim=lims,xticks=ticks,yticks=ticks)
 ax.set_aspect('equal');ax.plot(lims,lims,'--',color=grey,lw=.8)
 if i%2==0:ax.set_ylabel('恢复值')
 if i>=2:ax.set_xlabel('真值')
 for g,c,mk,ls in styles:
  sub=z[z.scheme==g];ax.scatter(sub[k+'_true'],sub[k+'_est'],s=15,marker=mk,facecolor='none' if g=='drop' else c,edgecolor=c,lw=.85,alpha=.8)
legend(f,True);save(f,'图6-3')
f,ax=plt.subplots(figsize=(5.14,3.48))
f.subplots_adjust(left=.13,right=.99,top=.92,bottom=.25)
ax.axhline(95,color=grey,ls='--',lw=.9,zorder=0)
ax.text(.12,98,'名义覆盖率 95%',color=ink,fontsize=8)
for j,(g,c,mk,ls) in enumerate(styles):
 pct=np.array([summary.loc[(g,k),'coverage']*100 for k in params])
 xx=np.arange(6)+(j-.5)*.375
 ax.bar(xx,pct,width=.34,color=c,label=g.title())
 for h,y in zip(xx,pct):
  ax.text(h,y+1.6,f'{round(y*18/100)}',ha='center',fontsize=8,color=c,fontweight='bold')
ax.set(ylim=(0,112),xlim=(-.55,5.55),yticks=range(0,101,20),xticks=range(6),xticklabels=['自我\n漂移率','陌生人\n漂移率','边界\n间距','非决策\n时间','相对\n起点','漂移率\n差'],ylabel='覆盖率（%）')
f.legend(ncol=2,loc='lower center',frameon=False)
save(f,'图6-4')
# Five core parameter diagnostics, same selection for all three single-chain fits
base=root.parent
diag=pd.read_csv(base/'convergence/convergence_summary.csv')
core=diag[diag.param.isin(['v(0)','v(1)','a','t','z_trans'])]
assert core.groupby(['scheme','group']).size().eq(5).all() and len(core)==120
w=core.groupby(['scheme','group']).agg({'rhat_split':'max','ess':'min'})
f,axes=plt.subplots(1,2,figsize=(5.14,3.84))
f.subplots_adjust(left=.08,right=.99,top=.81,bottom=.15,wspace=.16)
for j,(ax,k,title) in enumerate(zip(axes,['rhat_split','ess'],['A   最大 Split-$\\hat{R}$','B   最小 ESS'])):
 ax.set(xlim=(0,3),ylim=(8,0),xticks=[.5,1.5,2.5],xticklabels=['主拟合','Censor','Drop'],yticks=np.arange(8)+.5,yticklabels=[f'G{i}' for i in range(1,9)] if not j else ['']*8)
 ax.xaxis.tick_top();ax.tick_params(length=0)
 for sp in ax.spines.values():sp.set_visible(False)
 ax.set_title(title,pad=10,weight='bold',fontsize=9)
 for h,g in enumerate(['main','censor','drop']):
  for idx,value in enumerate(w.loc[g,k]):
   fail=value>1.01 if j==0 else value<400
   ax.add_patch(plt.Rectangle((h,idx),1,1,fc='#f9e6d5' if fail else '#eff4f7',ec='white'))
   label=f'{value:.4f}' if j==0 else f'{value:.1f}'
   ax.text(h+.5,idx+.5,label,ha='center',va='center',fontsize=8,color='#933d0f' if fail else ink,weight='bold' if fail else 'normal')
f.text(.52,.055,'橙色粗体表示未达标：Split-$\\hat{R}$ > 1.01 或 ESS < 400',ha='center',fontsize=8)
save(f,'图6-5')
# Parameter intervals read from the three original summaries
ref=pd.read_csv(base/'refit/refit_vs_old.csv')
sens=pd.read_csv(D/'Generate_Data/Omission_Sensitivity/sensitivity_comparison.csv')
f,axes=plt.subplots(3,1,figsize=(5.14,5.75),sharex=True)
f.subplots_adjust(left=.145,right=.97,top=.945,bottom=.13,hspace=.52)
for i,(ax,k,label) in enumerate(zip(axes,['v_self','a','z'],['A   自我漂移率','B   边界间距','C   相对起点'])):
 head(ax,label)
 if i==0:ax.axhline(0,color=grey,lw=.7,ls=':')
 groups=np.arange(3,9)
 orig=a.set_index('group_id').loc[groups]
 mid=sens[sens.parameter==k].set_index('group_id').loc[groups]
 last=ref[ref.param==k].set_index('group_id').loc[groups]
 assert np.allclose(last.old_est,orig[k+'_mean'])
 for j,(data,cols,c,mk,lab) in enumerate([(orig,[k+'_mean',k+'_q025',k+'_q975'],grey,'o','A  历史主拟合'),(mid,['censor_mean','censor_q025','censor_q975'],gold,'s','B  单链 Censor'),(last,['new_est','new_lo','new_hi'],blue,'D','C  四链重跑')]):
  v,lo,hi=data[cols].values.T
  assert ((v>=lo)&(v<=hi)).all()
  ax.errorbar(groups+(j-1)*.22,v,yerr=[v-lo,hi-v],color=c,fmt=mk,lw=1,capsize=2,ms=3.6,label=lab if i==0 else None)
 ax.set_xlim(2.5,8.5);ax.margins(y=.12)
axes[-1].set_xticks(groups,[f'G{i}' for i in groups])
f.legend(loc='lower center',ncol=3,frameon=False,fontsize=8,columnspacing=1,handlelength=1)
save(f,'图6-6')
import json,joblib
from sklearn.model_selection import train_test_split
op=D/'Generate_Data/OPN_Training'
arr=np.load(op/'opn_training_data_fast.npz')
_,test,_,truth=train_test_split(arr['X'],arr['y'],test_size=.2,random_state=42)
pred=joblib.load(op/'opn_model.joblib').predict(joblib.load(op/'opn_scaler.joblib').transform(test))
err=pred-truth
metric=json.loads((op/'opn_metrics.json').read_text())
scores=[1-(err**2).sum()/((truth-truth.mean())**2).sum(),abs(err).mean(),np.mean(err**2)**.5]
print(scores,len(pred),pred.min(),pred.max(),sum((pred<0)|(pred>1)))
assert len(pred)==940 and np.allclose(scores,[metric['test_'+k] for k in ['r2','mae','rmse']])
f,(l,r)=plt.subplots(1,2,figsize=(5.14,2.86))
f.subplots_adjust(left=.12,right=.98,top=.84,bottom=.22,wspace=.37)
head(l,'A   测试集预测');head(r,'B   预测误差分布')
l.scatter(truth,pred,s=5,alpha=.38,color=blue,lw=0)
l.plot([0,1],[0,1],ls='--',c=ink,lw=.7)
l.set(xlim=(min(-.07,pred.min()-.02),max(1.07,pred.max()+.02)),ylim=(min(-.07,pred.min()-.02),max(1.07,pred.max()+.02)),xticks=[0,.5,1],yticks=[0,.5,1],xlabel='模拟遗漏概率',ylabel='网络原始输出')
l.set_aspect('equal')
l.text(.04,.87,f'$R^2$ = {scores[0]:.3f}',transform=l.transAxes)
r.hist(err,bins=36,color=blue,edgecolor='white',lw=.35);r.axvline(0,c=ink,ls='--',lw=.8)
r.set(xlabel='预测值 − 模拟值',ylabel='频数')
r.set_ylim(0,r.get_ylim()[1]*1.18)
r.text(.95,.88,f'MAE = {scores[1]:.4f}',transform=r.transAxes,ha='right',bbox=dict(fc='white',ec='none',pad=1))
save(f,'图6-7')
notes={
'图6-5':'每格汇总一组单链拟合中自我及陌生人漂移率、边界间距、非决策时间和变换后的起点五个参数。左侧取最大分链诊断值，右侧取最小有效样本量。单链拆分只用于初筛，不能替代独立多链诊断。',
'图6-6':'点为后验均值，线段为 95% 可信区间。A 的离群反应概率为 0.05，B 与 C 为 0。A、B 为单链，C 为四链。历史拟合部分参数未通过收敛诊断，仅供对照。',
'图6-7':'在 940 组留出模拟数据上评估网络。左图虚线为完全一致线，右图虚线表示零误差。MAE 为平均绝对误差。展示未经截断的网络输出，其中 279 个小于 0、14 个大于 1。',
'图5-2':'点为各组后验均值，横线为 95% 可信区间。A 中自我与陌生人共用漂移率刻度，虚线为零。B 为边界间距。沿用历史 HDDM 估计（表6-5配置 A），仅作描述。组间差异需直接检验参数对比。',
'图6-2':'偏倚为估计值减真值。按实际遗漏率分组后取均值，各组每种方法从左至右分别有 2、1、2、1、4、1、2、3 次模拟。刻度按表6-2取整，连线仅辅助阅读。各面板纵轴范围不同。',
'图6-3':'每种方法含 G3–G8 六个条件，每条件模拟三次。每点表示一次恢复，部分点重叠。虚线上方为高估，下方为低估。漂移率差为自我减陌生人。各面板内两轴等比例。',
'图6-4':'每个参数、每种方法均有 18 次恢复（6 个条件 × 3 次重复）。覆盖率为 95% 区间包含真值的次数除以 18。柱高为覆盖率，柱顶数字为覆盖次数。虚线为名义覆盖率。'}
from docx.oxml.ns import qn
ps=doc.paragraphs
ps[1].runs[0].text='图表审阅稿 ｜ 本轮更新图6-4至图6-7'
for i,p in enumerate(ps):
 key=p.text.split(' ')[0]
 if key not in notes:continue
 img=ps[i+1];assert img._p.xpath('.//w:drawing')
 p.paragraph_format.page_break_before=True
 img.clear().add_run().add_picture(str(O/(key+'.png')),width=Cm(13.06))
 img.paragraph_format.keep_with_next=True
 el=OxmlElement('w:p');img._p.addnext(el)
 n=docx.text.paragraph.Paragraph(el,img._parent);run=n.add_run('注  '+notes[key]);run.font.name='Microsoft YaHei';run.font.size=Pt(9);run.font.color.rgb=RGBColor.from_string('364E60')
 run._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微软雅黑')
out=K/'毕业论文_图表合集_v5.6.3_第6章审阅稿.docx'
doc.save(out)
def blob(d,j):
 im=d.inline_shapes[j]
 return d.part.related_parts[im._inline.graphic.graphicData.pic.blipFill.blip.embed].blob
old=docx.Document(next((B/'第四轮').glob('毕业论文*第四轮审阅.docx')))
new=docx.Document(out)
assert len(new.inline_shapes)==26 and len(new.tables)==38
assert all(v._tbl.xml==w._tbl.xml for v,w in zip(old.tables,new.tables))
assert [i for i in range(26) if blob(old,i)!=blob(new,i)]==[4,6,7,8,9,10,11]
for i in [4,6,7,8,9,10,11]:assert Image.open(io.BytesIO(blob(new,i))).width/new.inline_shapes[i].width.inches>399

