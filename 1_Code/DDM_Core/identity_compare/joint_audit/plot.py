from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
kinds=['specific','shared','combined','joint']
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11})
fig,axs=plt.subplots(1,2,figsize=(12,5.7),sharex=True)
fig.subplots_adjust(left=.164,right=.963,bottom=.21,top=.72,wspace=.15)
fig.text(.04,.894,'同时放宽漂移率与起点后，匹配和不匹配的自我优势能否同时复现？',fontsize=18,weight='bold',color='#142E47')
fig.text(.04,.81,'正确反应时差（毫秒）  /  陌生人减自我  /  正值表示自我更快',color='#53657D')
colors=['#087B72','#BD5027']
fig.legend(handles=[Line2D([],[],color=c,marker='o',lw=0,label=t) for c,t in zip(colors,['匹配','不匹配'])],loc='upper right',bbox_to_anchor=(.964,.874),frameon=False,ncol=2)
for col,path in enumerate([root,root/'check2']):
    ax=axs[col]
    df=pd.read_csv(root/'predictions.csv').query('split == @col + 1').set_index('kind')
    ax.axvline(0,color='#8A99A9',lw=1)
    ax.axhspan(-.47,.47,color='#E9F0F6')
    ax.axhspan(3.54,4.46,color='#E8F5EE')
    ax.set_title(['第一次划分','第二次划分'][col],loc='left',fontsize=12)
    for j,name in enumerate(['observed']+kinds):
        for k,c,o in zip(['match_rt','mis'],colors,[-.15,.15]):
            v=df.loc[name,k]
            ax.scatter(v,j+o,s=46,color=c,zorder=4)
            ax.annotate(f'{v:+.1f}',(v,j+o),xytext=(7,0),textcoords='offset points',va='center',color=c)
    ax.set_xlim(-23,74);ax.set_ylim(4.55,-.55)
    ax.set_yticks(range(5),['留出观测','原模型（自我偏移）','仅共同偏移','共同＋自我偏移','再放宽漂移率'] if not col else ['']*5)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=8,colors='#415773')
    ax.grid(axis='x',alpha=.13)
fig.text(.04,.075,'同一批 29 名被试，每次留出 2,784 个试次，两批测试试次不重叠。四种模型均允许身份影响漂移率。图示为点估计。',fontsize=10,color='#42536A')
fig.savefig(root/'joint.png',dpi=170);fig.savefig(root/'preview.png',dpi=80)
