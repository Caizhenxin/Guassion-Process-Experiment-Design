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
f,ax=plt.subplots(figsize=(5.14,3.6));f.subplots_adjust(left=.218,right=.80,top=.84,bottom=.25)
names=['自我漂移率','陌生人漂移率','边界间距','非决策时间','相对起点','漂移率差']
ax.set(yticks=range(6),yticklabels=names,ylim=(5.5,-.5),xlim=(-2,104),xticks=[0,20,40,60,80,100],xlabel='覆盖率（%）')
ax.axvline(95,color=grey,lw=.85,ls='--');ax.text(95,-.69,'名义 95%',ha='center',fontsize=8)
for i in range(6):
 if i%2==0:ax.axhspan(i-.5,i+.5,fc='#eff4f7',zorder=-2)
 for j,(g,c,mk,ls) in enumerate(styles):
  pct=summary.loc[(g,params[i]),'coverage']*100
  ax.scatter(pct,i+(j-.5)*.36,marker=mk,s=19,c=c)
  ax.text(1.06+j*.17,i,str(round(pct*18/100)),color=c,transform=ax.get_yaxis_transform(),ha='center',va='center',weight='bold')
for j,t in enumerate(['实际覆盖次数','（各 18 次）']):ax.text(1.145,-1.17+j*.36,t,ha='center',transform=ax.get_yaxis_transform(),fontsize=7.5)
for j,(g,c,mk,ls) in enumerate(styles):ax.scatter(1.06+j*.17,-.37,color=c,marker=mk,s=14,transform=ax.get_yaxis_transform(),clip_on=False)
f.legend(handles=[Line2D([],[],marker=mk,ls='',color=c,label=g.title(),ms=4) for g,c,mk,ls in styles],loc='lower center',ncol=2,frameon=False)
save(f,'图6-4')

notes={
'图5-2':'点为各组后验均值，横线为 95% 可信区间。A 中自我与陌生人共用漂移率刻度，虚线为零。B 为边界间距。沿用历史 HDDM 估计（表6-5配置 A），仅作描述。组间差异需直接检验参数对比。',
'图6-2':'偏倚为估计值减真值。按实际遗漏率分组后取均值，各组每种方法从左至右分别有 2、1、2、1、4、1、2、3 次模拟。刻度按表6-2取整，连线仅辅助阅读。各面板纵轴范围不同。',
'图6-3':'每种方法含 G3–G8 六个条件，每条件模拟三次。每点表示一次恢复，部分点重叠。虚线上方为高估，下方为低估。漂移率差为自我减陌生人。各面板内两轴等比例。',
'图6-4':'每个参数、每种方法均有 18 次恢复（6 个条件 × 3 次重复）。覆盖率为 95% 区间包含真值的次数除以 18。右侧圆点列为 Censor，方点列为 Drop。虚线为名义覆盖率。'}
from docx.oxml.ns import qn
ps=doc.paragraphs
ps[1].runs[0].text='图表审阅稿 ｜ 本轮更新图5-2、图6-2至图6-4'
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
out=K/'毕业论文_图表合集_v5.6.3_审阅稿.docx'
doc.save(out)
def blob(d,j):
 im=d.inline_shapes[j]
 return d.part.related_parts[im._inline.graphic.graphicData.pic.blipFill.blip.embed].blob
old=docx.Document(next((B/'第四轮').glob('毕业论文*第四轮审阅.docx')))
new=docx.Document(out)
assert len(new.inline_shapes)==26 and len(new.tables)==38
assert all(v._tbl.xml==w._tbl.xml for v,w in zip(old.tables,new.tables))
assert [i for i in range(26) if blob(old,i)!=blob(new,i)]==[4,6,7,8]
for i in [4,6,7,8]:assert Image.open(io.BytesIO(blob(new,i))).width/new.inline_shapes[i].width.inches>399

