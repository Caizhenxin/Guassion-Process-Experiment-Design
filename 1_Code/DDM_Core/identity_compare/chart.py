from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
root=Path(__file__).resolve().parent
df=pd.read_csv(root/'advantages.csv',keep_default_na=False)
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11})
fig,axs=plt.subplots(1,3,figsize=(13.6,5.6))
fig.subplots_adjust(left=.092,right=.966,bottom=.23,top=.71,wspace=.23)
colors=['#087B72','#BA572D']
fig.text(.03,.90,'双机制模型接近匹配试次的速度优势，在不匹配试次中却预测反向',fontsize=19,weight='bold',color='#172F49')
fig.text(.03,.81,'M-T2  爬升模型    /    29 人    /    2,784 个留出试次',color='#53657D',fontsize=12)
fig.legend(handles=[Line2D([],[],color=c,marker='o',lw=0,label=t) for c,t in zip(colors,['匹配','不匹配'])],loc='upper right',bbox_to_anchor=(.967,.87),frameon=False,ncol=2)
for j,(ax,k,label,limits) in enumerate(zip(axs,['rt','yes','om'],['正确反应时优势（ms）','回答“匹配”比例差（百分点）','遗漏率差（百分点）'],[(-43,83),(-3.5,14),(-7.6,5)])):
    ax.axvline(0,color='#9AA8B9',lw=1)
    ax.axhspan(-.45,.45,color='#EAF1F7')
    for i,h in enumerate(['obs','both','v','z','null']):
        for c,m,o in zip(colors,[1,0],[-.14,.14]):
            sub=df[(df.model=='T2')&(df.kind==('both' if h=='obs' else h))&(df.match==m)]
            x=sub[('obs_' if h=='obs' else '')+k].iloc[0]
            if abs(x)<.05:x=0
            ax.scatter(x,i+o,c=c,s=43,zorder=4)
            ax.annotate(f'{x:.1f}',(x,i+o),xytext=(7,0),textcoords='offset points',va='center',color=c,fontsize=10)
    ax.set_xlim(*limits);ax.set_ylim(4.5,-.55)
    ax.set_title(label,loc='left',fontsize=12,pad=10)
    ax.set_yticks(range(5),['留出观测','双机制','仅漂移率','仅起点','无身份差异'] if not j else ['']*5)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=7,colors='#415773')
    ax.grid(axis='x',alpha=.12)
fig.text(.03,.085,'反应时按陌生人减自我计算，正值表示自我更快。两项比例按自我减陌生人计算，分母均包含遗漏。',color='#42536A')
fig.text(.03,.033,'按留出试次汇总的点估计。图中未显示不确定性，与论文全样本被试内统计口径不同。',color='#42536A')
fig.savefig(root/'comparison.png',dpi=165)
fig.savefig(root/'preview.png',dpi=75)
