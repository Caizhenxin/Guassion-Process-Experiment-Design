"""v5.7 阶段3和4。依次运行 03_预测复核.py、04_图9复算.py 和本文件。"""
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
here=Path(__file__).resolve().parent
base=Path('2_Data/Generate_Data/TenRules_Revision_20260912')
out=here/'03-04_插图'
out.mkdir(exist_ok=True)
blue,red,green,orange,gray='#26679a','#be4835','#087565','#bd690d','#53687a'
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'font.size':10.5,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.unicode_minus':False,'axes.titleweight':'bold','axes.titlepad':9,'axes.titlesize':11,'xtick.major.size':0,'ytick.major.size':0,'text.color':'#162f41','axes.labelcolor':'#162f41','legend.frameon':False,'legend.fontsize':10})
def save(f,i):
 f.savefig(out/f'图{i}.png',dpi=360,facecolor='white');plt.close(f)
def grid(ax,axis='y'):
 ax.grid(axis=axis,color='#d1dce3',ls=':',lw=.75);ax.set_axisbelow(True)
def zero(ax):ax.axhline(0,color=gray,ls='--',lw=.85)
def head(ax,t):ax.set_title(t,loc='left')
fig,ax=plt.subplots(figsize=(7.6,3.35))
fig.subplots_adjust(left=.1,right=.982,bottom=.2,top=.855)
keys=['acc_all','acc_responded','correct_rt_mean_ms','correct_rt_q50_ms','omission_rate']
for i,(path,label,c) in enumerate([(base/'ppc/ppc_by_identity.csv','早期配置',gray),(here/'03_配置C预测复核.csv','配置 C',blue)]):
 a=pd.read_csv(path)
 assert a.groupby('stat').size().eq(18).all()
 counts=a.groupby('stat').inside95.sum().reindex(keys).values
 print(label,counts)
 pos=np.arange(5)+(i-.5)*.39
 ax.bar(pos,100*counts/18,width=.34,color=c,label=label)
 for x,n in zip(pos,counts):ax.text(x,100*n/18+2,f'{int(n)}/18',ha='center',color=c,fontsize=9.5)
ax.set(xticks=range(5),xticklabels=['正确率\n遗漏计错','正确率\n仅已响应','正确 RT\n均值','正确 RT\n中位数','遗漏率'],ylim=(0,101),ylabel='区间覆盖率（%）')
ax.set_yticks([0,20,40,60,80,95]);grid(ax)
ax.axhline(95,color=gray,ls='--',lw=1)
ax.text(.02,.86,'名义覆盖率 95%',color=gray,transform=ax.transAxes,fontsize=9)
fig.legend(loc='upper center',ncol=2)
save(fig,'7-5')
# 同一参照下标出效应位置，模拟量不参与文献排序。
b=pd.read_csv('2_Data/Real_Data/_spe_baseline/spe_level_summary_all.csv')
b=b[b.source=='lit']
lit=b[b.other_identity=='Stranger'].dropna(subset=['dRT_mean','dACC_mean'])
assert len(lit)==71
fig,axes=plt.subplots(1,2,figsize=(8.1,3.86))
fig.subplots_adjust(left=.087,right=.979,top=.88,bottom=.27,wspace=.32)
for ix,(ax,key,title,col,xval,med) in enumerate(zip(axes,['dRT_mean','dACC_mean'],['A   反应时优势（ms）','B   正确率优势（百分点）'],[blue,green],[47.102627,9.4888],[75.8664,7.236])):
 vals=lit[key].values*(100 if ix else 1)
 vals=np.sort(vals);y=100*(np.arange(len(vals))+.5)/len(vals)
 ax.scatter(vals,y,s=18,color=col,alpha=.76,lw=0)
 r=100*(vals<xval).mean()
 ax.plot([xval,xval],[0,r],ls='--',color=red,lw=1.25)
 ax.axvline(med,color=gray,ls=':',lw=1.25)
 ax.scatter([xval],[r],s=53,color=red,marker='D',edgecolors='white',zorder=5)
 ax.annotate(f'第 {r:.1f} 百分位',(xval,r),xytext=(-9,10) if ix==0 else (11,-10),textcoords='offset points',ha='right' if ix==0 else 'left',fontsize=9,color=red)
 ax.set_ylim(0,102);ax.set_yticks([0,25,50,75,100]);grid(ax);head(ax,title)
 ax.set_xlabel('他人减自我' if ix==0 else '自我减他人')
axes[0].set_ylabel('文献数据集百分位')
fig.legend(handles=[Line2D([],[],marker='D',color=red,ls='',label='本研究（匹配试次）'),Line2D([],[],color=gray,ls=':',label='文献中位数')],loc='lower center',ncol=2)
save(fig,'9-1')
hist=pd.read_csv(here/'04_直方分布.csv')
fig,axes=plt.subplots(1,3,figsize=(8.35,3.32),sharey=True)
fig.subplots_adjust(left=.078,right=.988,top=.74,bottom=.21,wspace=.12)
for j,(ax,label) in enumerate(zip(axes,['A   旧生成器','B   新生成器','C   研究四实测'])):
 block=hist[hist.panel==j];t=block.iloc[0]
 for cat,c,nm in [('self',red,'自我'),('other',blue,'他人')]:
  a=block[block.identity==cat]
  ax.stairs(a.density,np.r_[a.left.values,a.left.values[-1]+.05],fill=True,alpha=.49,color=c,label=nm)
 ax.set_title(label+'（'+str(int(t.n))+' 次）',loc='left',fontsize=10.7,pad=21)
 ax.text(0,1.033,f'中位数差  {t.dRT:+.1f} ms',transform=ax.transAxes,fontsize=9.5)
 ax.set_xlim(.14,2.25);ax.set_xticks([.5,1,1.5,2]);grid(ax)
axes[0].set_ylabel('概率密度')
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,bbox_to_anchor=(.5,1.035))
fig.text(.53,.024,'反应时（秒）',ha='center')
save(fig,'9-2')
fig,axes=plt.subplots(2,2,figsize=(8.1,5.45),sharex=True,sharey=True)
fig.subplots_adjust(left=.113,right=.977,top=.92,bottom=.145,wspace=.125,hspace=.328)
for j,(ax,width) in enumerate(zip(axes.flat,[100,200,300,400])):
 s=pd.read_csv(f'1_Code/Python_for_Check/Visualization/V4/outputs/spe_sliding_window_{width}ms.csv')
 a=s.loc[s.spe.idxmax()]
 head(ax,f'{"ABCD"[j]}   窗宽 {width} ms')
 grid(ax);zero(ax)
 ax.fill_between(s.rt_center_ms,100*s.spe_ci_lo,100*s.spe_ci_hi,alpha=.135,color=blue)
 ax.plot(s.rt_center_ms,100*s.spe,'o-',ms=3.3,lw=1.5,color=blue)
 ax.plot(a.rt_center_ms,100*a.spe,'D',color=red,ms=4.5)
 ax.text(.95,.91,f'峰值  {100*a.spe:.1f}',color=red,fontsize=9.3,ha='right',va='top',transform=ax.transAxes)
 ax.set(xticks=[300,500,700,900,1100],ylim=(-15,30),xlim=(234,1210))
fig.text(.027,.52,'匹配键选择比例差（百分点）',rotation=90,va='center')
fig.text(.54,.032,'反应时窗口中心（ms）',ha='center')
save(fig,'9-3')
sim=pd.read_csv(base/'crf/simulated_crf.csv')
obs=pd.read_csv(here/'04_分位复核.csv')
diff=pd.read_csv(base/'crf/crf_difference.csv')
fig,axes=plt.subplots(1,2,figsize=(8,3.65),sharey=True)
fig.subplots_adjust(left=.1,right=.968,top=.766,bottom=.205,wspace=.14)
for j,(ax,engine) in enumerate(zip(axes,['Wiener','HDDM'])):
 head(ax,('A   ' if not j else 'B   ')+engine)
 for typ,val,c,mark,ls in zip(['neutral','small','medium','large'],[.5,.55,.6,.65],[gray,blue,green,red],['o','^','s','D'],[':','--','-.','-']):
  a=sim[(sim.engine==engine)&(sim.condition==typ)]
  ax.plot(a.rt_mean_ms,100*a.p_matching,ls=ls,marker=mark,ms=4,color=c,lw=1.5,label=f'z = {val:.2f}')
 ax.set(ylim=(36,93),xticks=[400,600,800,1000],xlim=(260,1180))
 grid(ax)
axes[0].set_ylabel('匹配键选择比例（%）')
fig.legend(*axes[0].get_legend_handles_labels(),ncol=4,loc='upper center')
fig.text(.54,.038,'分位箱内的平均反应时（ms）',ha='center')
save(fig,'9-4')
fig,axes=plt.subplots(1,2,figsize=(8.3,4.2))
fig.subplots_adjust(left=.095,right=.982,top=.865,bottom=.275,wspace=.33)
ax,bx=axes
head(ax,'A   旧实验的匹配判断');head(bx,'B   实测与模拟的差值')
for ident,lab,c,mk in [('Self','自我',red,'o'),('Stranger','陌生人',blue,'s')]:
 a=obs[obs.identity==ident]
 ax.errorbar(a.bin,100*a.p_matching,yerr=100*np.vstack([a.p_matching-a.ci_lo,a.ci_hi-a.p_matching]),marker=mk,ms=5,color=c,lw=1.65,capsize=3,label=lab)
for src,lab,c,mk,ls in [('observed(Self-Stranger)','实测',red,'o','-'),('sim_Wiener','Wiener',blue,'s','--'),('sim_HDDM','HDDM',green,'^',':')]:
 a=diff[diff.source==src]
 bx.plot(a.bin,100*a['diff'],ls=ls,marker=mk,ms=4.6,color=c,lw=1.65,label=lab)
for aa in axes:
 aa.set_xticks(range(1,6));aa.set_xlim(.78,5.22);grid(aa)
 aa.set_xlabel('反应时分位箱（由快到慢）')
 aa.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.30),handlelength=1.6,columnspacing=.84,fontsize=9.5)
ax.set_ylabel('匹配试次正确率（%）');bx.set_ylabel('差值（百分点）');zero(bx)
save(fig,'9-5')

