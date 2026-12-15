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
ink='#20364a';blue='#18668b';gold='#b75c16';grey='#687886';colors=[grey]*2+[gold]*2+[blue]*4
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8998a4','axes.linewidth':.6,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':2,'ytick.major.size':2,'xtick.labelsize':7.4,'ytick.labelsize':7.4,'pdf.fonttype':42,'mathtext.fontset':'dejavusans'})
def save(f,n):
 f.savefig(O/(n+'.png'),dpi=400)
 f.savefig(O/(n+'.pdf'))
 plt.close(f)
# The two drawing regions share a clock and shading; no nondecision interval is assigned.
T,mask,W=150,200,800
f=plt.figure(figsize=(5.14,3.94))
b=f.add_axes([.14,.237,.814,.442])
u=f.add_axes([.14,.679,.814,.203],sharex=b)
b.set(xlim=(0,W),ylim=(-.61,.61),ylabel='累积证据',yticks=[-.5,0,.5],xticks=[0,T,T+mask,W])
b.set_yticklabels(['−a/2','0','+a/2'])
b.set_xticklabels(['0','T = 150','T + 200 = 350','W = 800'])
b.get_xticklabels()[-1].set_ha('right')
b.set_xlabel('自刺激出现起的时间（ms）',labelpad=4)
u.set(ylim=(0,1.22),yticks=[0],ylabel='漂移率 $v(t)$')
u.tick_params(axis='x',which='both',bottom=False,labelbottom=False)
u.spines['bottom'].set_color('#aab6bc')
for ax in [b,u]:
 for l,h,t,c in [(0,T,'刺激呈现','#f1f4f6'),(T,T+mask,'掩蔽 200 ms','#d5d9dd'),(T+mask,W,'空白屏等待响应','#ffffff')]:
  ax.axvspan(l,h,fc=c,zorder=-2)
  if ax is u:ax.text((l+h)/2,1.42,t,ha='center',va='center',weight='bold',fontsize=8.5)
 for x in [T,T+mask,W]:
  ax.axvline(x,color=grey,lw=.72,ls=(0,(4,3)),clip_on=False)
# Illustrative persistence hypothesis ONLY. Not the step function in ramp.py.
t=np.arange(W+1,dtype=float)
rate=(1-np.exp(-np.minimum(t,T)/53))*np.exp(-np.maximum(t-T,0)/250)
assert rate.argmax()==T and np.all(np.diff(rate[T:])<0)
u.plot(t,rate,lw=1.6,color='#106e63',solid_capstyle='round')
u.text(400,.80,'刺激消失后逐渐减弱（假设）',ha='left',va='center',color='#105d54',fontsize=8.2)
u.annotate('',xy=(302,rate[302]),xytext=(393,.8),arrowprops=dict(arrowstyle='->',color='#106e63',lw=.7))
for y in [-.5,.5]:b.axhline(y,color=ink,lw=.96)
b.axhline(0,color=grey,lw=.7,ls=':')
# Stylized paths, constrained to the labeled first passages, not fitted samples.
for k,(end,z,c,l) in enumerate([(107,.5,blue,'上界首达'),(298,-.5,gold,'下界首达'),(W,.12,'#505a65','截止时未越界（遗漏）')]):
 x=np.arange(end+1);w=np.r_[0,np.random.default_rng(42+k).normal(0,.012,end).cumsum()]
 y=z*x/end+(w-w[-1]*x/end)*np.minimum(1,(end-x)/85)*.62
 if k==2:y+=.085*np.sin(x/61)
 assert np.max(abs(y[:-1]))<.5 and y[0]==0 and (k!=2 or abs(y[-1])<.5)
 b.plot(x,y,color=c,ls=(0,(3,2)) if k==2 else '-',lw=1.13,label=l)
 b.scatter(end,y[-1],s=18,c=c,clip_on=False,zorder=5)
b.text(788,.395,'按键截止',ha='right',va='center',color=ink,fontsize=8)
f.legend(loc='lower center',bbox_to_anchor=(.52,.015),frameon=False,ncol=3,columnspacing=1.28,handletextpad=.55)
save(f,'图3-3')
# Preserve the approved figures and tables, and verify the DOCX after editing.
import io,shutil
prev=O.parent/'第三轮'
for name in ('图3-1','图3-2','图5-1','图6-1'):
 for ext in ('.png','.pdf'):shutil.copyfile(prev/(name+ext),O/(name+ext))
src=next(prev.glob('毕业论文*第三轮审阅.docx'))
doc=docx.Document(src)
ps=doc.paragraphs
i=next(i for i,p in enumerate(ps) if p.text.startswith('图3-3 '))
assert ps[i+1]._p.xpath('.//w:drawing') and ps[i+2].text.startswith('注')
def replace(p,t):
 p.runs[0].text=t
 for r in p.runs[1:]:r.text=''
ps[1].runs[0].text='第四轮审阅稿 ｜ 图3-3 掩蔽与证据累积'
replace(ps[i],'图3-3 掩蔽前后的漂移率变化假设与证据累积示意')
ps[i+1].clear().add_run().add_picture(str(O/'图3-3.png'),width=Cm(13.06))
replace(ps[i+2],'注  灰带表示刺激结束后立即呈现的 200 ms 掩蔽。绿色曲线示意一种可能的加工过程：刺激消失后，已编码的信息仍可用于判断，漂移率逐渐减小。下方三条轨迹从同一无偏起点出发，示意两种越界结果及遗漏。图中省略非决策时间，越界位置不代表实际按键时刻。曲线均为示意，渐降假设尚未拟合。')
out=O/'毕业论文_图表合集_v5.6.3_第四轮审阅.docx'
doc.save(out)
def blob(d,j):
 s=d.inline_shapes[j]
 return d.part.related_parts[s._inline.graphic.graphicData.pic.blipFill.blip.embed].blob
before,after=docx.Document(src),docx.Document(out)
assert len(after.tables)==38 and len(after.inline_shapes)==26
assert all(x._tbl.xml==y._tbl.xml for x,y in zip(before.tables,after.tables))
assert [j for j in range(26) if blob(before,j)!=blob(after,j)]==[2]
assert blob(after,2)==(O/'图3-3.png').read_bytes()
print(ps[1].text,Image.open(io.BytesIO(blob(after,2))).width/after.inline_shapes[2].width.inches)

