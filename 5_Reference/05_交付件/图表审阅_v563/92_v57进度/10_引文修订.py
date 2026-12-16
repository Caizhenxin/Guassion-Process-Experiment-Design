from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(sys.argv[1]);tmp.mkdir(parents=True,exist_ok=True)
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=ck/'09_数据库引用.docx'
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]
assert hashlib.sha256(f.read_bytes()).hexdigest()=='d10ce6eaa35bead701932f6cd94373b7aaa454f367cdf02e22faadd70be20591'
from copy import deepcopy
from docx.text.paragraph import Paragraph
def sub(n,a,b):
 q=P[n-1];s=txt(q);assert s.count(a)==1,(n,a,s)
 rs=q.runs;assert ''.join(r.text for r in rs)==s
 start=s.index(a);end=start+len(a);k=0
 for r in rs:
  t=r.text;j=k+len(t)
  if k<end and j>start:
   r.text=(t[:start-k]+b if k<=start else '')+t[max(0,end-k):]
  k=j
 assert txt(q)==s.replace(a,b)
def ref(i,a,b):sub(i+650,a,b)
ref(2,p[651].split('(2018)')[0],'Boehm, U., Annis, J., Frank, M. J., Hawkins, G. E., Heathcote, A., Kellen, D., Krypotos, A.-M., Lerche, V., Logan, G. D., Palmeri, T. J., van Ravenzwaaij, D., Servant, M., Singmann, H., Starns, J. J., Voss, A., Wiecki, T. V., Matzke, D., & Wagenmakers, E.-J. ')
ref(72,'王非, 宋梦迪','王非, 过继成思, 宋梦迪')
ref(70,'(2023)','(2024)')
sub(183,'刘逸康、胡传鹏, 2023','刘逸康、胡传鹏，2024')
for i,a,b in [(15,'Hewstone, M. R.,','Hewstone, M. R. C.,'),(27,'good self','good-self'),(39,'modelling','modeling'),(46,'57(3)','57(3–4)'),(62,'Tran, N. H.','Tran, N.-H.'),(68,'Collins, A. G.','Collins, A. G. E.'),(69,'... 胡传鹏','郭双双, 甘怡群, 李会杰, 吕小康, 任志洪, 徐鹏飞, 袁博, 左西年, 胡传鹏')]:ref(i,a,b)
import json
urls=json.loads((ck/'09_来源.json').read_text(encoding='utf-8-sig'))
for i in [15,27,39,46,62,69,70,72]:
 q=P[649+i]
 if 'doi.org' not in txt(q):q.add_run(' '+urls[str(i)])
sub(177,p[176].split('。')[0],'被试根据学习阶段的配对规则判断图形与标签是否一致')
sub(178,p[177].split('。')[0],'练习效应可能与任务本身或特定刺激有关（Dutilh et al., 2011）。据此推测，若练习使他人配对的熟练程度逐渐接近自我配对，自我优势可能缩小')
sub(179,p[178].split('。')[1],'各研究选用的参照对象包括亲密他人、陌生人和名人')
sub(198,'条件反应函数','本文用条件反应函数')
sub(198,'描述反应比例随反应时的变化（Dutilh et al., 2011）','描述各反应时窗口内选择匹配键的比例')
sub(250,p[249].split('。')[-2],'为减少分析选择对结论的影响并便于复核（Simmons et al., 2011；Open Science Collaboration, 2015；胡传鹏等，2016），各章分别说明样本与模型配置，并报告未达到预期的结果')
sub(321,'采用组别哑变量回归计算','参照混合 g 先验回归框架（Liang et al., 2008），本研究用 Python 将组别编码为哑变量，计算含组别模型相对于仅含截距模型的')
sub(321,'（Morey & Rouder, 2024；Rouder et al., 2009, 2012），参照','。参照')
for n in [167,189,241,360]:sub(n,'Leng 等，2026','Leng et al., 2026')
for n in [388,418]:sub(n,'（Leng 等，2026）','')
sub(482,p[481].split('。')[1],'扩散模型可以纳入跨试次变异（Boehm et al., 2018）。本研究尚不能区分跨试次变异、注意脱失、猜测和时变边界对预测偏差的影响')
sub(530,'相应分母加 1，','相应分母加 1（Hautus, 1995），')
sub(530,'1966, Macmillan','1966；Macmillan')
sub(566,'试次组成可能影响总体效应（Golubickis & Macrae, 2021），这一事后发现有待独立操纵匹配比例加以验证','由此提出一个事后假设，匹配试次所占比例可能影响总体效应。检验这一假设需要独立操纵匹配比例')
sub(568,'参数估计可量化不确定性（Kruschke, 2013），但本研究','本研究')
sub(575,'刘宇 等，2021','刘宇等，2021')
sub(740,p[739],'本研究参照 Wilson 与 Collins（2019）的十条规则组织模型验证（表 C-1），另检查模型可识别性与仿真器自洽性。')
def add(i,x,y,z):
 q=P[649+i];el=deepcopy(q._p);q._p.addnext(el);a=Paragraph(el,q._parent);a.clear()
 for t,b in [(x,None),(y,True),(z,None)]:a.add_run(t).italic=b
add(23,'Hautus, M. J. (1995). Corrections for extreme proportions and their biasing effects on estimated values of d′. ','Behavior Research Methods, Instruments, & Computers, 27','(1), 46–51. https://doi.org/10.3758/BF03203619')
add(39,'Liang, F., Paulo, R., Molina, G., Clyde, M. A., & Berger, J. O. (2008). Mixtures of g priors for Bayesian variable selection. ','Journal of the American Statistical Association, 103','(481), 410–423. https://doi.org/10.1198/016214507000001337')
for i in [10,18,34,38,52,54,64,1,7,12,16,33,44,55,56,66]:
 el=P[649+i]._p;el.getparent().remove(el)
D.save(tmp/'stage10.docx')

