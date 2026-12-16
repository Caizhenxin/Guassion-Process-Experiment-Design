from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(sys.argv[1]);tmp.mkdir(exist_ok=True,parents=True)
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=ck/'06_样本量修订.docx'
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]
from docx.shared import Cm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from copy import deepcopy
from PIL import Image
import csv
def csvrows(file):
 with file.open(encoding='utf-8-sig') as fr:return list(csv.DictReader(fr))
def fill(q,s):
 nodes=q._p.xpath('./w:r/w:t')
 assert not q._p.xpath('.//w:instrText|.//w:hyperlink|.//w:drawing')
 if not nodes:q.add_run(s);return
 nodes[0].text=s
 for x in nodes[1:]:x.text=''
def setp(i,s):
 q=P[i]
 links=q._p.xpath('./w:hyperlink')
 if not links:fill(q,s);return
 first=q._p.xpath('./w:r[w:t]')[0]
 seq=[]
 for link in links:
  label=''.join(link.xpath('.//w:t/text()'))
  assert label in s,(i,label,s)
  a,s=s.split(label,1)
  seq.extend([a,link])
 seq.append(s)
 for x in list(q._p):
  if x.tag in [qn('w:r'),qn('w:hyperlink')]:q._p.remove(x)
 for x in seq:
  if type(x)!=str:q._p.append(x);continue
  if not x:continue
  r=deepcopy(first)
  for n in list(r):
   if n.tag!=qn('w:rPr'):r.remove(n)
  r.add_t(x);q._p.append(r)
def patch(lines):
 for l in lines.strip().splitlines():
  if l.strip():
   j,v=l.split(' ',1);setp(int(j),v)
def rm(*nums):
 for i in nums:
  x=P[i]._p
  assert not x.xpath('.//w:hyperlink|.//w:instrText|.//w:drawing')
  x.getparent().remove(x)
def cell(t,j,k,s):fill(T[t].cell(j,k).paragraphs[0],str(s))
def fmt(t,widths,size=10):
 for col,w in zip(T[t].columns,widths):col.width=Cm(w)
 for row in T[t].rows:
  for k,(c,w) in enumerate(zip(row.cells,widths)):
   c.width=Cm(w)
   for q in c.paragraphs:
    q.alignment=Align.CENTER if k else Align.LEFT
    q.paragraph_format.line_spacing=Pt(14)
    q.paragraph_format.space_before=Pt(2)
    q.paragraph_format.space_after=Pt(2)
    for run in q.runs:run.font.size=Pt(size)
def pic(i,id):
 sh=D.inline_shapes[i];part=D.part.related_parts[sh._inline.xpath('.//a:blip')[0].get(qn('r:embed'))]
 assert part.content_type=='image/png'
 path=ck/'03-04_插图'/f'图{id}.png'
 part._blob=path.read_bytes()
 with Image.open(path) as im:sh.height=round(sh.width*im.height/im.width)
def block(a,b,target):
 nd=P[a]._p
 while nd is not P[b]._p:
  nxt=nd.getnext();P[target]._p.addprevious(nd);nd=nxt

assert hashlib.sha256(f.read_bytes()).hexdigest()=='3e948741bff8978ff0a22399014cec60521714dc06d41353af25f5ecc5970212'
def grid(i,rows,widths,size=10):
 assert len(T[i].rows)==len(rows)
 for j,vals in enumerate(rows):
  assert len(vals)==len(T[i].columns)
  for k,v in enumerate(vals):cell(i,j,k,v)
 fmt(i,widths,size)
def lines(i,spacing,pad=1):
 for j,r in enumerate(T[i].rows):
  for c in r.cells:
   pr=c._tc.tcPr
   template=T[0].cell(0 if j==0 else -1 if j==len(T[i].rows)-1 else 1,0)._tc.tcPr
   old=pr.find(qn('w:tcBorders'))
   if old is not None:pr.replace(old,deepcopy(template.find(qn('w:tcBorders'))))
   for q in c.paragraphs:
    q.paragraph_format.line_spacing=Pt(spacing)
    q.paragraph_format.space_before=Pt(pad)
    q.paragraph_format.space_after=Pt(pad)
    q.paragraph_format.keep_with_next=j==0
patch("""183 1.1 自我优势的大小为何因任务而异
184 当一个原本陌生的图形与“我”建立联结后，人们通常能更快或更准确地判断该图形与身份标签是否匹配（Sui et al., 2012）。这种现象称为自我优势效应（self-prioritization effect, SPE）。自我整合理论认为，自我参照有助于联结知觉和记忆表征（Sui & Humphreys, 2015；Humphreys & Sui, 2016）。
185 这一解释引出一个可以通过行为数据检验的问题。如果自我联结普遍提高信息加工效率，确认匹配与识别不匹配时都可能表现出优势。如果自我联结还使人更倾向于按下匹配键，两种判断的优势就可能不同。只看合并后的平均差值，难以区分这两种可能。
186 任务条件也会改变测得的效应（Golubickis & Macrae, 2023）。例如，若他人条件中的慢反应更多，缩短反应窗就可能优先排除这些反应，使剩余试次的自我优势变小。观察到较小的反应时差时，需要同时考察哪些试次没有得到回答。
188 1.2 从行为差异到机制解释
189 在自我—他人匹配任务（self-matching task, SMT）中，练习量 P 可能改变联结强度，刺激呈现时长 T 限制视觉信息的获取，反应窗 W 决定记录反应的时限。三者共同变化时，即使两组的自我优势相差很大，也难以把差异单独归因于某一个设计因素。
190 模型推断面临另一重困难。遗漏试次没有可观测的按键方向，把它删除或记作错误可能改变漂移率估计（Leng 等，2026）。即使保留了截止信息，不同参数组合也可能产生相近的反应时和正确率。需要检验现有设计能否区分这些解释，并在统一试次类型与统计量后判断效应在既有研究中的位置。
192 1.3 研究目的与问题
193 本研究考察哪些测量条件会改变自我优势的估计，以及在这些条件下能否区分证据加工与判断偏向。表1-1 将这一目标分解为五个可检验的问题。研究三和研究四分别从跨条件预测与个体决策模型两方面回答第三个问题。
199 表1-1 研究问题、证据与章节安排
201 第一批实验覆盖八种设计组合，用于比较反应分布与遗漏处理，并检验模型能否预测留出的设计条件。第二批实验让同一名被试经历不同刺激时长和反应窗，因而可以在个人内部比较两种判断，再以跨研究数据检验分析规则对效应定位的影响。
207 原先设想依据实验设计预测决策参数，进而选择更有利于观测自我优势的条件。为评估这一目标能否实现，本研究分别检验行为效应能否测得、参数能否恢复、模型能否预测未参与拟合的数据（Pitt & Myung, 2002）。若不同机制产生相似预测，研究结论就限于可观察的行为模式。
213 第2章 自我优势的竞争解释与测量条件
214 2.1 加工优势与匹配倾向
216 在 SMT 中，被试先学习图形与身份的配对，再判断每次出现的组合是否符合所学规则。例如，若圆形代表自己，圆形和“我”同时呈现时应按匹配键，圆形和“陌生人”同时呈现时则应按不匹配键（Sui et al., 2012）。与姓名、面孔或所有物相比，新习得的图形联结有助于减少既有熟悉度和所有权的影响（Cunningham et al., 2008）。
217 匹配判断涉及确认一致，不匹配判断涉及排除错误联结（Enock et al., 2018）。若两种身份的证据质量相同，仅提高选择匹配键的倾向，就可能同时增加匹配试次的命中和不匹配试次的虚报。若辨别力提高，则在同一判据下应更容易区分一致和不一致的组合。因此，比较身份差异时需要同时看两类判断的速度、正确率和按键方向。
220 联结练习可能巩固自我配对，也可能使他人配对逐渐熟练，从而缩小优势（Dutilh et al., 2011）。自我联结的价值属性也可能影响优势大小（Hu et al., 2020）。这些因素提示，身份标签相同的实验未必提供相同的判断依据。
222 参照对象同样重要。亲密他人、陌生人和名人在熟悉度与情感意义上存在差异（Constable et al., 2019；Dalmaso et al., 2019）。即使是新形成的群体归属，也可能带来优先加工（Enock et al., 2020）。因此，比较自我与不同身份的效应时，不宜预先假定它们按亲密程度单调排列。
224 2.2 反应时与选择怎样约束决策模型
225 2.2.1 积累速度与起点偏向
226 漂移扩散模型（drift diffusion model, DDM）用一个随机过程描述二选一决策。证据从起点 z 出发，以平均漂移率 v 变化，先到达哪一条边界就决定选择哪一项。两边界相距 a。观测反应时由首次越界时间与编码、运动等非决策时间 t₀ 相加得到（Ratcliff, 1978；Ratcliff & McKoon, 2008）。
227 反应时分布比单一均值提供更多约束（Luce, 1986）。若证据更有利于正确选项，朝正确边界的平均漂移幅度可增大。若起点更靠近匹配边界，匹配反应所需的证据就会减少。缩小边界间距也能缩短反应时，却可能牺牲正确率（Voss et al., 2004；Matzke & Wagenmakers, 2009；Bogacz et al., 2010；Heitz, 2014；刘逸康、胡传鹏, 2023）。相同的速度优势因此可能有不同来源。
229 线性弹道累积模型也能解释选择与反应时，它允许各选项的累积速率在试次间变化（Brown & Heathcote, 2008；Donkin et al., 2011）。本研究选择 DDM，便于分别改变相同决策过程的漂移和起点，并检验它们对匹配与不匹配判断的联合预测。仅凭反应时右偏无法选择模型。
230 2.2.2 估计是否可靠
231 层级模型借助群体分布约束个体参数（Gelman et al., 2013）。采用 HDDM 抽样时，可用多链 R̂ 和有效样本量检查抽样质量（Gelman & Rubin, 1992；Wiecki et al., 2013）。采用近似优化时，则须检查迭代是否稳定、估计是否集中在边界。两种检查都不能单独证明心理参数可识别。
233 可识别性关心不同参数能否产生可区分的观测分布。参数恢复则从已知真值出发，检验特定样本量和估计程序能否找回这些值（Myung, 2003；Wilson & Collins, 2019）。恢复表现随估计方法、任务及参数相关结构而变（Heathcote et al., 2002；Tran et al., 2021）。例如，两种身份的漂移率若同时偏高，二者之差仍可能接近真值，绝对水平和身份差值需要分别检验。
235 2.3 截止时间如何改变可观测的反应
237 反应截止后，研究者只知道被试未在窗口内提交有效按键。若慢反应更容易超时，已响应试次的反应时分布就会偏向快端。自我与他人条件受影响的程度取决于各自分布的尾部，因此遗漏率与反应时差需要一起报告（Leng 等，2026）。
238 三种处理保留的信息不同。Drop 只拟合已响应试次。历史程序称为 Censor 的做法把遗漏记作截止时刻的错误，因而补入了未观察到的选择方向。右删失似然则用截止时仍未越界的概率表示未响应，不指定按键方向。研究二比较前两种编码，研究四才采用第三种，三个处理没有在同一设计中直接比较。
241 截止前的加工也可能随刺激消失而变化。已编码的信息若仍可使用，漂移率可能逐渐下降，也可能在可观测时段内近似恒定。要区分这些过程，需要知道刺激和掩蔽相对于按键记录的时点，还要检验改变其他参数能否补偿漂移的变化。
242 2.4 设计条件能否区分更复杂的模型
244 增加参数常能改善样本内拟合，但模型的灵活性还取决于函数形状（Pitt & Myung, 2002；Myung et al., 2013）。当两条曲线在已有设计点上十分接近时，增加同一点的被试可以提高均值精度，却没有提供新位置的观测。
247 以高斯过程（Gaussian process, GP）为例，它可以描述参数相对于基准曲线的平滑偏离，预测不确定性也可为下一轮取点提供依据（Rasmussen & Williams, 2006；Schulz et al., 2018）。在稀疏设计下，额外曲线可能吸收抽样噪声。关键是检验加入残差项后能否更准确地预测留出条件，以及在模拟数据确实含有该项时能否选回生成模型。
250 预测和恢复回答不同问题。即使简单模型的预测误差较小，若恢复检验也倾向于选择它，现有结果就无法排除更复杂的生成过程。相同的逻辑也适用于刺激消失后的漂移变化。
252 2.5 跨研究比较需要哪些共同条件
254 同样以毫秒报告的反应时优势，可能分别来自全部响应的中位数和正确匹配响应的均值。SPE 数据库把身份、条件和试次类型编码为可核对的字段（Cai et al., in press）。比较时仍须统一身份参照、有效试次、极端值处理与被试权重，并区分收录的数据和可计算目标对比的数据。
256 条件反应函数（conditional response function, CRF）描述反应比例随反应时的变化（Dutilh et al., 2011）。比较快慢反应中的匹配键比例，有助于检验起点偏移的预测。漂移和边界也会影响曲线形状，因此旧实验的曲线只能提供补充线索，无法直接验证另一套计时程序下的参数。
258 2.6 现有证据的局限
259 文献为加工效率与判断偏向提供了不同预测。要区分它们，还需确认观察到的差异是否受反应记录方式影响，并检验模型在当前设计下的分辨能力。表2-1 汇总这些问题及其所需证据。
260 表2-1 从现有证据到可检验的比较""")
rm(187,191,*range(194,199),200,*range(202,207),*range(208,212),215,218,219,221,223,228,232,234,236,239,240,243,245,246,248,249,251,253,255,257)
grid(0,[['编号','研究问题','对应研究','主要证据','章节'],['Q1','反应窗不同，遗漏和自我优势如何变化？','研究一','各组反应时差、错误与遗漏','第5章'],['Q2','处理遗漏的方式怎样影响漂移率及其身份差值？','研究二','同一数据的编码比较与模拟恢复','第6章'],['Q3','设计能区分哪些预测模型与漂移变化？','研究三、四','留一条件预测、模型恢复与估计诊断','第7、8章'],['Q4','自我优势是否随匹配性变化？哪些机制与之相容？','研究四','交互对比、信号检测指标与通道模拟','第8章'],['Q5','统一测量规则后，效应在文献中处于什么位置？','研究五','匹配试次的百分位与身份比较','第9章']],[1.25,5.1,2.2,4.15,1.95])
grid(1,[['比较对象','仅凭当前指标难以判断','需要补充的证据','章节'],['反应窗口','效应小是否源于慢反应未被记录','对照窗口定义，分开计算错误和遗漏','第5章'],['遗漏处理','真实数据的两种估计中哪一种更接近真值','按遗漏率比较已知真值下的偏差与区间覆盖','第6章'],['模型复杂度','拟合改善能否推广到新条件','留出设计点，检查预测与模型恢复','第7章'],['加工与偏向','较快反应来自证据变化还是匹配倾向','分开两类判断，比较命中、虚报与反应时分布','第8章'],['跨研究效应','样本差异能否与统计规则的影响分离','固定参照身份与计算规则，再比较分布位置','第9章']],[2.75,4.75,5.35,1.8])
setp(318,p[318].replace('若再排除所有触发行为质量硬阈值者','在这 30 人中应用全部行为质量硬阈值时').replace('主分析中另有一人','除上述一人外，另有一人'))
setp(364,'练习量的组间比较受人数限制，窗口效应又与区块顺序混杂。提高行为估计精度仍不能替代参数恢复与预测检验。')
setp(358,'注：人数按组计。先各模拟 12 次，再将线性模型扩至 120 次。每次模拟一人，ρ = 1。仅列两个模型共有的参数，时间以秒计。设定与种子见附录 B。')
setp(359,'线性模拟中，Δa 与 β_ST 的精度下界已要求每组约 47 和 1,577 人，远超现有的 6–8 人。两者的局部估计相关仅为 −.003，不能据精度不足推断高度共线。ρ 的估计另见第8章。')
setp(361,'练习参数 β_P 只能跨组估计。组层模拟设 β_P = .35，固定 τ_P = 30 时，每组 10、20、40 人对应的相对标准差为 17.9%、12.7%、8.5%。每组 40 人且同时估计 τ_P 时约为 9.8%。这些取点未确定达到 10% 所需的最少人数。')
setp(362,'表4-8 区分行为与模型证据。事后交互对比的精度由个人交互差值的变异决定，不能由单组均值的规划推出。')
setp(356,'表4-7 对照早期指数模型与线性 M-T3。前者另估计两个时间常数，后者取同一设计范围内的近似真值。两者的斜率尺度不同。下界未计入个体异质性、试次剔除及模型失配，只作设计参照。')
for i in (5,7,8,9,10,11,12):lines(i,13,1)
for i in range(182,365):
 if P[i].style.name.startswith('Heading'):P[i].paragraph_format.keep_with_next=True
for i in [193,259,322,324,342,356]:P[i].paragraph_format.keep_with_next=True
for i in [2,11]:
 for row in T[i].rows[:-1]:
  for c in row.cells:c.paragraphs[0].paragraph_format.keep_with_next=True
D.save(tmp/'stage7.docx')

