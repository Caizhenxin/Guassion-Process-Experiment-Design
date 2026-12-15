from pathlib import Path
import numpy as np,pandas as pd,docx,matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from docx.shared import Cm,Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image
O=Path(__file__).resolve().parent
R=O.parents[3]
D=R/'2_Data'; S=D/'Generate_Data/Omission_Sensitivity'
a=pd.read_csv(S/'data_summary.csv').set_index('group_id').sort_index()
s=pd.read_csv(S/'sensitivity_comparison.csv')
assert np.allclose(a.omission_rate,a.n_omission*100/a.n_total_trials)
assert np.allclose(s.delta,s.drop_mean-s.censor_mean)
assert (s.ci_overlap==((s.drop_q975>=s.censor_q025)&(s.censor_q975>=s.drop_q025))).all()
v=pd.read_csv(R/'3_Figures/Thesis_v3_20260912/T5-1b_subject_level_spe.csv')
assert v.groupby('group_id').size().equals(a.n_subjects)
ink='#20364a';blue='#18668b';gold='#b75c16';grey='#687886';colors=[grey]*2+[gold]*2+[blue]*4
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8998a4','axes.linewidth':.6,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':2,'ytick.major.size':2,'xtick.labelsize':7.4,'ytick.labelsize':7.4,'pdf.fonttype':42,'mathtext.fontset':'dejavusans'})
def save(f,n):
 f.savefig(O/(n+'.png'),dpi=400)
 f.savefig(O/(n+'.pdf'))
 plt.close(f)
def grid(ax):
 ax.set_axisbelow(True);ax.grid(axis='y',lw=.5,color='#dae3e9')
def head(ax,t):
 ax.set_title(t,loc='left',fontweight='bold',fontsize=8.6,pad=6)
f,axs=plt.subplots(3,1,figsize=(5.14,5.6),sharex=True)
f.subplots_adjust(left=.13,right=.97,top=.94,bottom=.16,hspace=.51)
for j,(ax,k,title,lim) in enumerate(zip(axs,['v_self','a','SPE_v'],['A   自我漂移率  $v_{self}$','B   决策边界  $a$','C   漂移率差  $SPE_v$'],[(-.8,7.8),(-.69,.135),(-.09,1.15)])):
 grid(ax);head(ax,title);ax.set(xlim=(0,80),ylim=lim,ylabel='Drop − Censor')
 ax.axvspan(15,35,color='#f6eddb',zorder=-3);ax.axhline(0,lw=.75,color=grey,ls='--')
 ax.set_xticks(range(0,81,10))
 offsets=[[(0,8),(0,8),(11,-6),(-8,8),(-4,20),(-9,9),(15,-4),(18,10)],[(0,8),(0,8),(12,-5),(-7,8),(-15,-6),(11,3),(14,10),(13,-8)],[(0,8),(0,8),(11,3),(-10,4),(-13,3),(-9,7),(10,9),(14,-4)]][j]
 for i,r in s[s.parameter==k].set_index('group_id').sort_index().iterrows():
  i=int(i);x=a.at[i,'omission_rate'];y=r.delta
  ax.scatter(x,y,s=18,marker='s' if r.ci_overlap else 'o',color=blue if r.ci_overlap else gold,edgecolor='white',lw=.4,zorder=4)
  if j==0 and i==7:continue
  ax.annotate(('G7/8' if j==0 and i==8 else f'G{i}'),(x,y),xytext=offsets[i-1],textcoords='offset points',fontsize=7,ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=.5,color=grey,shrinkA=0,shrinkB=2.6))
axs[-1].set_xlabel('冻结分析中的遗漏率（%）')
f.legend(handles=[Line2D([],[],ls='',marker=m,color=c,ms=5,label=t) for m,c,t in [('o',gold,'95% 可信区间不重叠'),('s',blue,'区间重叠')]]+[Patch(color='#f6eddb',label='无实测组（15%–35%）')],loc='lower center',frameon=False,ncol=3,fontsize=7.5,handlelength=1,columnspacing=1.1)
save(f,'图6-1')
f,axs=plt.subplots(2,1,figsize=(5.14,4.65),sharex=True)
f.subplots_adjust(left=.14,right=.98,top=.92,bottom=.205,hspace=.36)
for ax,col,title,unit in zip(axs,['SPE_RT_ms','SPE_ACC'],['A   正确反应时差（自我 − 陌生人）','B   正确率差（自我 − 陌生人）'],['毫秒','比例差']):
 head(ax,title);grid(ax);ax.set_ylabel(unit);ax.axhline(0,color=grey,lw=.8,ls='--')
 for i,g in v.groupby('group_id'):
  z=g[col].values;c=colors[i-1]
  ax.boxplot(z,positions=[i],widths=.48,showfliers=False,patch_artist=True,boxprops=dict(facecolor=c+'24',edgecolor=c),medianprops=dict(color=ink),whiskerprops=dict(color=c),capprops=dict(color=c))
  ax.scatter(i+np.random.default_rng(i).uniform(-.17,.17,len(z)),z,s=8,color=c,alpha=.8,lw=0,zorder=3)
  ax.scatter(i,z.mean(),marker='D',color='black',edgecolor='white',lw=.5,s=18,zorder=4)
 ax.set_xlim(.5,8.5)
axs[-1].set_xticks(range(1,9),[f'G{i}\nn={r.n_subjects:.0f}\n{r.omission_rate:.1f}%' for i,r in a.iterrows()])
f.legend(handles=[Patch(color=c,label=l) for c,l in zip([grey,gold,blue],['排除','谨慎','核心'])]+[Line2D([],[],ls='',marker='D',color='black',ms=4,label='组均值')],loc='lower center',frameon=False,ncol=4,handlelength=1)
save(f,'图5-1')
f,axs=plt.subplots(1,3,figsize=(5.14,2.55),sharey=True)
f.subplots_adjust(left=.125,right=.975,top=.83,bottom=.23,wspace=.12)
for ax,p in zip(axs,[0,8,120]):
 head(ax,f'P = {p} 次');ax.set_xticks(range(4),[30,80,100,500]);ax.set_yticks(range(5),[300,600,800,1100,1500])
 ax.set(xlim=(-.5,3.5),ylim=(-.46,4.46));ax.grid(color='#dae3e9',lw=.6)
 for i,row in a[a.P==p].iterrows():
  x=[30,80,100,500].index(row.T_ms);y=[300,600,800,1100,1500].index(row.W_ms)
  ax.scatter(x,y,s=290,color=blue,zorder=3)
  ax.text(x,y,f'G{i}',ha='center',va='center',color='white',fontsize=7.4,zorder=4)
axs[0].set_ylabel('反应窗 W（ms）');axs[1].set_xlabel('刺激时长 T（ms）')
save(f,'图3-2')
f,(ax,b)=plt.subplots(2,1,figsize=(5.14,3.9),gridspec_kw={'height_ratios':[1,3.4]})
f.subplots_adjust(left=.135,right=.96,top=.925,bottom=.22,hspace=.68)
head(ax,'A   程序时间（自刺激出现起）')
ax.set(xlim=(0,800),ylim=(0,1),xticks=[0,150,350,800],yticks=[])
for l,h,t,c in [(0,150,'刺激','#dcebf4'),(150,350,'掩蔽','#f5e7d3'),(350,800,'掩蔽结束至截止','#edf1f4')]:
 ax.axvspan(l,h,color=c);ax.text((l+h)/2,.5,t,ha='center',va='center')
ax.set_xticklabels(['0','T = 150','350','W = 800 ms'])
ax.get_xticklabels()[-1].set_ha('right')
head(b,'B   决策时间（示例取 $t_0$ = 250 ms）')
b.set(xlim=(0,550),ylim=(-.57,.72),ylabel='累积证据',yticks=[-.5,0,.5],xticks=[0,150,550])
b.set_xticklabels(['0','T = 150','W − $t_0$ = 550 ms']);b.set_yticklabels(['−a/2','0','+a/2'])
for y in [-.5,.5]:b.axhline(y,color=ink,lw=1)
b.axhline(0,color=grey,lw=.65,ls=':');b.axvspan(0,150,color='#eaf3f8');b.axvline(150,color=grey,lw=.75,ls='--');b.axvline(550,color=ink,lw=1.4)
b.get_xticklabels()[-1].set_ha('right')
for x,t in [(75,'漂移率 $v$'),(350,'漂移率 $ρv$')]:b.text(x,.61,t,ha='center',fontsize=7.5)
for k,(end,z,c,l) in enumerate([(103,.5,blue,'上界首达'),(388,-.5,gold,'下界首达'),(550,.12,grey,'截止仍未越界')]):
 t=np.arange(end+1);w=np.r_[0,np.random.default_rng(42+k).normal(0,.012,end).cumsum()];y=z*t/end+(w-w[-1]*t/end)*np.minimum(1,(end-t)/85)*.55
 if k==2:y+=.14*np.sin(t/61)
 assert np.max(abs(y[:-1]))<.5 and y[0]==0
 b.plot(t,y,color=c,ls='--' if k==2 else '-',lw=1.05,label=l);b.scatter(end,z if k!=2 else y[-1],s=16,c=c,clip_on=False,zorder=5)
f.legend(loc='lower center',frameon=False,ncol=3)
save(f,'图3-3')

# Check source lineages separately. Preserve the frozen results.
raw=D/'Real_Data/UnExtact'
audit=[]
for f in sorted((raw/'raw').glob('*group8_*.csv')):
 sid=f.stem.split('_')[-1]
 def read(folder,g):return pd.read_csv(raw/folder/f'EXP_data_group{g}_{sid}.csv')
 g7,g8,old8,old9=read('raw',7),read('raw',8),read('emp_data',8),read('emp_data',9)
 assert [k for k in g7 if not g7[k].equals(g8[k])]==['groupID','T']
 audit.append([sid,len(g8),g7.RT.equals(old8.RT),g8.RT.equals(old9.RT),g7.RT.equals(g8.RT)])
pd.DataFrame(audit,columns=['被试序号','逐对相同行数（剔除组号及T列）','G7与旧8的RT相同','G8与旧9的RT相同','G7与G8的RT相同']).to_csv(O/'重编号核查.csv',index=False,encoding='utf-8-sig')
print(audit)
comp=[]
for i,r in a.iterrows():
 df=pd.read_csv(next((D/'Real_Data/HDDM_Ready').glob(f'*group{i}_*.csv')))
 c=pd.read_csv(next((S/'censored').glob(f'*group{i}_*.csv')))
 assert c.omission.sum()==r.n_omission
 for j,z in df.groupby('subj_idx'):
  correct=(z.response==1)&(z.omission==0)
  rt=z[correct].groupby('identity').rt.mean()
  ac=correct.groupby(z.identity).mean()
  ref=v[(v.group_id==i)&(v.subj_idx==j)].iloc[0]
  assert np.allclose([(rt[1]-rt[0])*1000,ac[1]-ac[0]],[ref.SPE_RT_ms,ref.SPE_ACC])
 comp.append([i,len(df),df.omission.sum(),100*df.omission.mean(),int(r.n_omission),r.omission_rate])
pd.DataFrame(comp,columns=['组','匹配试次','HDDM_Ready遗漏数','HDDM_Ready遗漏率%','冻结遗漏数','冻结遗漏率%']).to_csv(O/'遗漏分母核查.csv',index=False,encoding='utf-8-sig')
s[s.parameter.isin(['a','SPE_v','v_self'])].to_csv(O/'图6-1数据.csv',index=False,encoding='utf-8-sig')
src=O.parent.parent/'毕业论文_图表合集_v5.6.3.docx'
doc=docx.Document(src)
notes={'图3-2':'按练习次数 P 分面。T、W 按实际取值等距排列，空格表示未取样。组号沿用旧程序冻结设计，实际数据归属另核。','图3-3':'两行时间轴分别计时。示意轨迹均从无偏起点出发，实线对应上、下界首次到达密度，虚线对应截至 W − t₀ 的生存概率。T 是决策过程的漂移切换点，掩蔽结束不再切换。轨迹用于说明似然，不代表实测或拟合结果。','图5-1':'每点为一名被试的匹配试次摘要。反应时仅取正确响应，正确率将遗漏计错。箱为四分位距，横线为中位数，须延至 1.5 倍四分位距内的最远观测。组下百分数取表3-1同源冻结分析，非本图逐试次重算值。','图6-1':'差值均为 Drop 减 Censor。点形只描述两套边际区间是否重叠。A 中 G7、G8 坐标近乎重合。横轴取冻结分析，阴影仅表示取样空缺，不能据此判定阈值。'}
def note(p,txt,warn=False):
 r=p.add_run(txt);r.font.size=Pt(9);r.font.name='Microsoft YaHei';r._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微软雅黑')
 r.font.color.rgb=docx.shared.RGBColor.from_string('973820' if warn else '364E60')
doc.paragraphs[1].text='第一轮审阅稿 ｜ 更新图3-2、3-3、5-1、6-1及表6-1'
note(doc.paragraphs[1],'\n旧数据中 G7、G8 存在逐试次重复。相关结果保留冻结值供核查，暂不用于独立组推断。',True)
for idx,p in reversed(list(enumerate(doc.paragraphs))):
 key=p.text.split(' ')[0]
 if key not in notes:continue
 q=doc.paragraphs[idx+1];q.clear();q.add_run().add_picture(str(O/(key+'.png')),width=Cm(13.06));q.paragraph_format.keep_with_next=True
 p.paragraph_format.page_break_before=True
 new=OxmlElement('w:p');q._p.addnext(new);n=docx.text.paragraph.Paragraph(new,q._parent)
 note(n,'注  '+notes[key])
 if key in ['图5-1','图6-1']:note(n,'\n审阅提示  G7、G8 的样本归属待核，暂不作独立组比较。',True)
tab=doc.tables[14]
for j,t in enumerate(['条件','遗漏率（%）','Censor 及 95% 可信区间','Drop 及 95% 可信区间','Δv_self','区间重叠','ΔSPE_v']):
 tab.cell(0,j).text=t
for i,r in a.iterrows():
 z=s[(s.group_id==i)].set_index('parameter')
 h=z.loc['v_self']
 vals=[f'G{i}',f'{r.omission_rate:.1f}']+[f'{h[t+"_mean"]:+.2f} [{h[t+"_q025"]:+.2f}, {h[t+"_q975"]:+.2f}]' for t in ['censor','drop']]+[f'{h.delta:+.2f}','是' if h.ci_overlap else '否',f'{z.at["SPE_v","delta"]:+.4f}']
 for cell,t in zip(tab.rows[i].cells,vals):cell.text=t
for j,row in enumerate(tab.rows):
 row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
 for cell in row.cells:
  for p in cell.paragraphs:
   p.paragraph_format.space_after=Pt(3);p.paragraph_format.keep_with_next=j<8
   for r in p.runs:r.font.size=Pt(8.5);r.bold=j==0
new=OxmlElement('w:p');tab._tbl.addnext(new)
note(docx.text.paragraph.Paragraph(new,tab._parent),'注  两方案列为自我漂移率。Δ = Drop − Censor，先用未舍入值作差。G2 的 ΔSPE_v 为 +0.9997。G4 按 1011/2860 直接取一位小数为 35.3%，原表3-1、5-1写作35.4%。')
out=O/'毕业论文_图表合集_v5.6.3_第一轮审阅.docx';doc.save(out)
check=docx.Document(out)
assert len(check.tables)==38 and len(check.inline_shapes)==26
for i in (1,2,3,5):
 im=check.inline_shapes[i];assert Image.open(__import__('io').BytesIO(check.part.related_parts[im._inline.graphic.graphicData.pic.blipFill.blip.embed].blob)).width/im.width.inches>399

