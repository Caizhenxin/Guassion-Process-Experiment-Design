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
ink='#20364a';blue='#18668b';gold='#b75c16';grey='#687886';colors=[grey]*2+[gold]*2+[blue]*4
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8998a4','axes.linewidth':.6,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':2,'ytick.major.size':2,'xtick.labelsize':7.4,'ytick.labelsize':7.4,'pdf.fonttype':42,'mathtext.fontset':'dejavusans'})
def save(f,n):
 f.savefig(O/(n+'.png'),dpi=400)
 f.savefig(O/(n+'.pdf'))
 plt.close(f)

mpl.rcParams.update({'xtick.labelsize':8,'ytick.labelsize':8,'font.size':8.3})

from docx.oxml.ns import qn
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator
base=D/'Generate_Data/TenRules_Revision_20260912'
gp=D/'Generate_Data/GP_Sigmoid_Frozen6'
data=[pd.read_csv(gp/(k+'.csv')).sort_values(gid) for k,gid in [('step4_gp_sigmoid_predictions_frozen6','source_group_ids'),('step4_locv_results_cleaned','held_source_group_ids')]]
params=['v_self','v_stranger','a','t','z','SPE_v']
labels=['自我漂移率','陌生人漂移率','边界间距','非决策时间 (s)','相对起点','漂移率差']
def head(ax,t):ax.set_title(t,loc='left',fontsize=8.2,pad=6,fontweight='bold')
groups=np.arange(3,9)
def legs(f,ls):
 f.legend(handles=ls,loc='lower center',frameon=False,ncol=len(ls),columnspacing=1.4)
for j,d in enumerate(data):
 assert list(d.iloc[:,1])==list(groups)
 mt=pd.read_csv(gp/['step4_training_metrics_frozen6.csv','step4_locv_metrics_cleaned.csv'][j]).set_index('target')
 f,axes=plt.subplots(3,2,figsize=(5.14,5.65))
 f.subplots_adjust(left=.108,right=.984,bottom=.115,top=.94,wspace=.30,hspace=.65)
 for i,(k,lab,ax) in enumerate(zip(params,labels,axes.flat)):
  v=d[k+'_real'].to_numpy();w=d[k+'_pred'].to_numpy()
  assert np.allclose(v,data[0][k+'_real'])
  rmse=np.mean((v-w)**2)**.5
  assert np.isclose(rmse,mt.at[k,'rmse'])
  lim=[(-2.35,3.3),(-2.35,3.3),(.8,2.65),(.28,.73),(.4,.78),(-.28,1.15)][i]
  head(ax,chr(65+i)+'   '+lab)
  ax.set(xlim=(2.55,8.45),ylim=lim,xticks=groups,xticklabels=['G'+str(g) for g in groups])
  ax.yaxis.set_major_locator(MaxNLocator(4))
  if lim[0]<0:ax.axhline(0,ls=':',color=grey,lw=.7)
  ax.vlines(groups,v,w,color='#8596a2',lw=1.15)
  ax.scatter(groups,v,facecolors='none',edgecolors=blue,s=36,lw=1.15,zorder=3)
  ax.scatter(groups,w,marker='D',s=8,color=gold,zorder=4)
  ax.text(.995,1.062,'RMSE '+('< 0.001' if rmse<.001 else f'= {rmse:.3f}'),ha='right',va='bottom',transform=ax.transAxes,fontsize=7.6)
 legs(f,[Line2D([],[],marker='o',mfc='none',color=blue,ls='',label='HDDM 后验均值'),Line2D([],[],marker='D',ms=4,color=gold,ls='',label=['样本内拟合值','留出条件预测值'][j])])
 save(f,'图7-'+str(j+1))
mod=base/'model_comparison'
scores=pd.read_csv(mod/'model_comparison_summary.csv').sort_values('rank')
mat=pd.read_csv(mod/'model_recovery_confusion.csv',index_col=0)
assert (mat.sum(axis=1)==40).all()
assert np.allclose(scores.iloc[:,1:4].mean(axis=1),scores.aggregate_rmse)
order=scores.model.tolist();mat=mat.loc[order,order]
names=['Sigmoid','Sigmoid + GP','均值基线','线性']
f,(ax,b)=plt.subplots(2,1,figsize=(5.14,4.72),gridspec_kw={'height_ratios':[1,1.7]})
f.subplots_adjust(left=.25,right=.972,top=.93,bottom=.125,hspace=.58)
head(ax,'A   留一条件预测误差（越小越好）')
for j,v in enumerate(scores.aggregate_rmse):
 ax.barh(j,v,height=.56,color=blue);ax.text(v+.13,j,f'{v:.3f}',va='center')
ax.set(xlim=(0,10),yticks=range(4),yticklabels=names,xticks=range(0,10,2),xlabel='聚合 RMSE');ax.invert_yaxis()
head(b,'B   模型恢复（每行 40 次）')
b.set(xlim=(0,4),ylim=(4,0),xticks=np.arange(4)+.5,yticks=np.arange(4)+.5,yticklabels=names,xticklabels=['Sigmoid','Sigmoid\n+ GP','均值基线','线性'],xlabel='胜出模型',ylabel='生成模型')
for (i,j),v in np.ndenumerate(mat.values):
 b.add_patch(Rectangle((j,i),1,1,fc=plt.cm.Blues(.04+.88*v/40),ec='white'))
 b.text(j+.5,i+.5,str(v),ha='center',va='center',color='white' if v>=23 else ink,weight='bold')
 if i==j:b.add_patch(Rectangle((j+.025,i+.03),.95,.94,fill=False,ec=gold,lw=1.25))
save(f,'图7-3')
raw=pd.read_csv(base/'ppc/ppc_by_identity.csv')
ref=pd.read_csv(base/'refit/ppc_refit_by_identity.csv')
stats=['acc_all','acc_responded','correct_rt_mean_ms','correct_rt_q50_ms','omission_rate']
for frame in [raw,ref]:
 assert frame.groupby('stat').size().eq(18).all()
 assert (frame.observed.between(frame.pred_lo95,frame.pred_hi95)==frame.inside95).all()
f,axes=plt.subplots(2,2,figsize=(5.14,6.15))
f.subplots_adjust(left=.186,right=.978,top=.938,bottom=.106,hspace=.34,wspace=.22)
ids=['all','self','stranger']
idx=[(g,idn) for g in groups for idn in ids]
for j,(ax,k,title) in enumerate(zip(axes.flat,[stats[i] for i in (0,4,2,3)],['A   正确率','B   遗漏率','C   正确 RT 均值（ms）','D   正确 RT 中位数（ms）'])):
 h=raw[raw.stat==k].set_index(['group_id','identity']).loc[idx]
 head(ax,title)
 for i in [0,6,12]:ax.axhspan(i-.5,i+2.5,color='#edf3f6',lw=0)
 ax.hlines(range(18),h.pred_lo95,h.pred_hi95,color=blue,lw=1.65)
 ax.scatter(h.pred_median,range(18),color=blue,s=8)
 ax.scatter(h.observed,range(18),color=gold,s=14,marker='x',lw=1)
 ax.set(ylim=(17.5,-.5),yticks=range(18),yticklabels=[('G'+str(g)+'   ' if ident=='all' else '')+dict(all='合并',self='自我',stranger='陌生人')[ident] for g,ident in idx] if j%2==0 else ['']*18)
 ax.tick_params(axis='y',length=0,labelsize=7.5)
 ax.xaxis.set_major_locator(MaxNLocator(4))
 if j>=2:ax.set_xlim(245,1030)
legs(f,[Line2D([],[],marker='o',ms=3,color=blue,label='预测中位数及 95% 预测区间'),Line2D([],[],marker='x',ls='',color=gold,label='观测值')])
save(f,'图7-4')
f,ax=plt.subplots(figsize=(5.14,3.35))
f.subplots_adjust(left=.125,right=.988,bottom=.26,top=.92)
for i,(frame,c,lab) in enumerate([(raw,blue,'早期配置'),(ref,gold,'配置 C')]):
 counts=frame.groupby('stat').inside95.sum().reindex(stats)
 print(lab,counts.tolist())
 xs=np.arange(5)+(i-.5)*.38
 ax.bar(xs,counts/18*100,width=.34,color=c,label=lab)
 for pos,n in zip(xs,counts):
  ax.text(pos,4 if pd.isna(n) else n/18*100+2,'缺项' if pd.isna(n) else f'{int(n)}/18',ha='center',color=c,fontsize=7.4)
ax.axhline(95,color=grey,ls='--',lw=.8);ax.text(-.38,97,'名义覆盖率 95%',fontsize=8)
ax.set(xticks=range(5),xticklabels=['正确率\n遗漏计错','正确率\n仅已响应','正确 RT\n均值','正确 RT\n中位数','遗漏率'],ylabel='覆盖率（%）',ylim=(0,105))
f.legend(loc='lower center',ncol=2,frameon=False)
save(f,'图7-5')

qp=pd.read_csv(base/'ppc/ppc_quantile_table.csv')
for ident,suffix in [('all',''),('self','_自我补图'),('stranger','_陌生人补图')]:
 f,axes=plt.subplots(3,2,figsize=(5.14,5.65))
 f.subplots_adjust(left=.132,right=.97,top=.945,bottom=.16,hspace=.55,wspace=.27)
 for ax,g in zip(axes.flat,groups):
  trials=pd.read_csv(next((D/'Real_Data/HDDM_Ready').glob(f'hddm_data_group{g}_*.csv')))
  if ident!='all':trials=trials[trials.identity==int(ident=='self')]
  cor=trials.response.eq(1)&trials.omission.eq(0)
  obs=np.quantile(1000*trials.loc[cor,'rt'],[.1,.3,.5,.7,.9])
  acc=cor.mean()
  q=qp[(qp.group_id==g)&(qp.identity==ident)].iloc[0]
  pr=q[[f'correct_rt_q{k}_median' for k in [10,30,50,70,90]]].to_numpy(float)
  refg=raw[(raw.group_id==g)&(raw.identity==ident)].set_index('stat')
  assert np.allclose([acc,obs[2]],[refg.at['acc_all','observed'],refg.at['correct_rt_q50_ms','observed']])
  head(ax,f'G{g}   '+{'all':'合并','self':'自我','stranger':'陌生人'}[ident])
  ax.plot(pr,[q.acc_all_median]*5,'o-',color=blue,lw=1,ms=3)
  ax.plot(obs,[acc]*5,'x--',color=gold,lw=.9,ms=5)
  ax.set_ylim(min(acc,q.acc_all_median)-.035,max(acc,q.acc_all_median)+.035)
  ax.yaxis.set_major_locator(MaxNLocator(3))
  ax.xaxis.set_major_locator(MaxNLocator(4,integer=True))
 f.text(.008,.55,'正确率（遗漏计错）',rotation=90,va='center')
 f.text(.54,.089,'正确反应时分位数（ms）',ha='center')
 legs(f,[Line2D([],[],marker='o',ms=4,color=blue,label='预测中位数'),Line2D([],[],marker='x',ls='--',color=gold,label='观测值')])
 save(f,'图7-6'+suffix)
 
pts=pd.read_csv(gp/'step6_candidate_design_points.csv')
assert len(pts)==20 and np.allclose(pts.filter(regex='_std$').sum(axis=1),pts.total_uncertainty)
assert not pts.duplicated(['P','T_ms','W_ms']).any()
f,ax=plt.subplots(figsize=(5.14,3.2))
f.subplots_adjust(left=.175,right=.98,top=.79,bottom=.17)
ax.set(xlim=(0,6),ylim=(7,0),yticks=np.arange(7)+.5,yticklabels=range(0,35,5),xticks=np.arange(6)+.5,xticklabels=[300,350,400]*2,ylabel='练习次数 P',xlabel='反应窗 W（ms）')
ax.tick_params(length=0)
for i,t in enumerate([480,500]):
 ax.text(1.5+3*i,-.57,f'T = {t} ms',ha='center',weight='bold',fontsize=9)
for x in range(6):
 for y in range(7):
  p=pts[(pts.P==y*5)&(pts.T_ms==(480 if x<3 else 500))&(pts.W_ms==[300,350,400][x%3])]
  ax.add_patch(Rectangle((x,y),1,1,fc='#f1f4f6' if p.empty else blue,ec='white'))
  if not p.empty:ax.text(x+.5,y+.5,str(int(p['rank'].iloc[0])),color='white',ha='center',va='center',weight='bold')
ax.axvline(3,color='white',lw=5)
for sp in ax.spines.values():sp.set_visible(False)
save(f,'图7-7')
src=B/'91_过程校样'/'毕业论文_图表合集_v5.6.3_第6章审阅稿.docx'
if not src.exists():src=K/src.name
doc=docx.Document(src)
notes={
'图7-1':'每组圆圈表示历史 HDDM 估计，菱形表示同一条件的拟合值。两者接近时菱形落在圆内。RMSE 为六个条件的均方根误差。样本内拟合仅反映插值表现。',
'图7-2':'每折用五个条件预测剩余一个条件。竖线连接同组的估计与预测。各面板沿用图7-1的刻度。这里使用原混合模型流程，图7-3另用统一的模型比较流程。',
'图7-3':'聚合误差为自我漂移率、陌生人漂移率与边界间距三个 RMSE 的算术平均。矩阵每行表示用一种模型生成的 40 次模拟，格内数字为各模型胜出次数。橙框表示正确恢复。',
'图7-4':'早期配置。每组依次列出合并、自我和陌生人。正确率将遗漏计错。蓝线表示 95% 预测区间，蓝点为预测中位数，叉号为观测值。区间较窄时蓝线与蓝点重合。',
'图7-5':'每项按 6 个条件 × 3 个身份层次统计，分子为观测值落入 95% 预测区间的单元数。配置 C 的重跑文件未报告仅已响应试次的正确率，缺项不计为零。',
'图7-6':'早期配置，合并两种身份。每条线上的五个点从左至右依次为第 10、30、50、70、90 百分位数。各组坐标范围不同，请在同一面板内比较观测与预测。',
'图7-7':'格内数字为候选点排名，空白表示未进入前 20 名。分数为五个参数的 GP 预测标准差之和，范围为 3.25729–3.25787。此排序只描述不确定性，未评价可行性或最优性。'}
ps=doc.paragraphs
ps[1].runs[0].text='图表审阅稿 ｜ 本轮更新图7-1至图7-7'
for i,p in enumerate(ps):
 key=p.text.split(' ')[0]
 if key not in notes:continue
 if key=='图7-5':p.text='图7-5 后验预测检验的覆盖率（早期配置与配置 C）'
 img=ps[i+1];assert img._p.xpath('.//w:drawing')
 p.paragraph_format.page_break_before=True
 img.clear().add_run().add_picture(str(O/(key+'.png')),width=Cm(13.06))
 img.paragraph_format.keep_with_next=True
 el=OxmlElement('w:p');img._p.addnext(el)
 n=docx.text.paragraph.Paragraph(el,img._parent);run=n.add_run('注  '+notes[key]);run.font.name='Microsoft YaHei';run.font.size=Pt(9);run.font.color.rgb=RGBColor.from_string('364E60')
 run._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微软雅黑')
out=K/'毕业论文_图表合集_v5.6.3_第7章审阅稿.docx'
doc.save(out)
def blob(d,j):
 im=d.inline_shapes[j]
 return d.part.related_parts[im._inline.graphic.graphicData.pic.blipFill.blip.embed].blob
old=docx.Document(src);new=docx.Document(out)
assert len(new.inline_shapes)==26 and len(new.tables)==38
assert all(v._tbl.xml==w._tbl.xml for v,w in zip(old.tables,new.tables))
assert [i for i in range(26) if blob(old,i)!=blob(new,i)]==list(range(12,19))
for i in range(12,19):assert Image.open(io.BytesIO(blob(new,i))).width/new.inline_shapes[i].width.inches>399

