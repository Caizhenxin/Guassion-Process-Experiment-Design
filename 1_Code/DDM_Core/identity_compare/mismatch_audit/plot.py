from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
df=pd.read_csv(root/'breakdown.csv')
z=df[df.W.isna()&df.g.isna()&df['T'].isna()]
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11})
fig,axs=plt.subplots(1,2,figsize=(12,5.3))
fig.subplots_adjust(left=.135,right=.955,bottom=.24,top=.73,wspace=.28)
fig.text(.035,.89,'匹配与不匹配条件下，模型如何预测自我优势？',weight='bold',fontsize=18,color='#142E47')
fig.text(.035,.81,'29 名被试  /  留出 2,784 试次  /  正确反应时，陌生人减自我（毫秒）',color='#546579')
for m,ax in enumerate(axs):
    vals=z[z.match==m].set_index('kind').loc[['obs','symmetric','off_z','common','interaction'],'adv']
    ax.set_title(['不匹配 · 正确拒绝','匹配 · 正确确认'][m],loc='left',fontsize=12)
    ax.axvline(0,color='#7E8F9A',lw=.95)
    ax.axhspan(-.45,.45,color='#E9F0F6')
    for j,x in enumerate(vals):
        c=['#162F4A','#B55135','#816AA6','#00756F','#00756F'][j]
        ax.plot([0,x],[j,j],c=c,lw=2.8)
        ax.scatter(x,j,color=c,s=45,zorder=3)
        ax.annotate(f'{x:+.1f}',(x,j),xytext=(8 if x>=0 else -8,0),textcoords='offset points',ha='left' if x<0 else 'right',alpha=0)
        ax.annotate(f'{x:+.1f}',(x,j),xytext=(8 if x>=0 else -8,0),textcoords='offset points',va='center',ha='left' if x>=0 else 'right',color=c)
    ax.set_xlim(min(-30,vals.min()-18),max(80,vals.max()+20));ax.set_ylim(4.55,-.55)
    ax.set_yticks(range(5),['留出观测','原模型','关闭起点偏移*','允许不匹配主效应','再加身份交互'] if m==0 else ['']*5)
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=7,colors='#415773')
    ax.grid(axis='x',alpha=.13)
fig.text(.035,.091,'正值表示自我更快，负值表示自我更慢。* 仅关闭起点偏移，固定其他参数。后两行均重新拟合。',color='#42536A')
fig.text(.035,.037,'同一留出集上的探索性对比，图示为点估计。',color='#42536A')
fig.savefig(root/'mismatch.png',dpi=170);fig.savefig(root/'preview.png',dpi=80)
