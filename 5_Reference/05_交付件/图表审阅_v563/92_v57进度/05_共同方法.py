from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(sys.argv[1]);tmp.mkdir(exist_ok=True,parents=True)
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=ck/'04_研究五与全稿校验.docx'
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
def desc(t):
 return t.get(qn('w:name'))
assert hashlib.sha256(f.read_bytes()).hexdigest()=='de337df76d5aa19f35fb59e7b3c2fcec6a5dd5aabb941ebddb0a25f465217bcc'
assert p[287].startswith('第3章') and p[347].startswith('第4章')
patch("""287 第3章 数据来源、实验时序与共同方法
288 3.1 数据来源与研究框架
289 本研究考察实验设计如何影响自我优势的测量。以设计条件 Ω 约束决策参数 θ，再由模型预测反应时、选择与遗漏。相同的潜在优势在不同的反应期限下，可能表现为不同的反应时差或正确率差。
290 图3-1 将这一问题分为四层。设计决定哪些反应可以观察，似然规定如何使用遗漏信息，模型决定哪些参数可以解释行为差异，跨研究比较还需统一身份与试次类型。
293 注：研究一至三使用第一批数据和模拟，研究四分析第二批数据，研究五将本研究与文献对照。研究三侧重预测，研究四侧重机制解释。
295 3.2 两代程序的设计与计时
296 设计空间 Ω = (P, T, W) 中，P 为正式实验前额外练习的试次数，T 为刺激呈现时长，W 为反应窗参数。所有被试均先学习图形与身份的联结 60 s，P = 0 仅表示不再练习。第一批实验的八种组合见图3-2。
300 两代程序均以刺激出现为反应时零点，在刺激消失后立即呈现 200 ms 掩蔽。旧程序在掩蔽结束后轮询按键，轮询持续 W − 200 ms，名义截止时刻为 M = T + W。例如 T = 30 ms、W = 300 ms 时，只剩约 100 ms 轮询，截止时刻为 330 ms。
301 新程序从刺激出现起记录按键，截止时刻为 W。若尚未作答，掩蔽后还剩 W − T − 200 ms。因此，同一 W 下，旧程序的名义截止晚 T，开始轮询的时点也不同。实际呈现时间还受屏幕刷新与程序执行影响。
302 表3-1 第一批实验的设计条件与历史分析分档
303 注：旧程序的 W 含掩蔽。遗漏率按历史分析中 88 份记录的匹配试次计算。表5-2 排除 G2 一份按键映射异常记录，按其余 87 份记录的全部正式试次重算。两表分母不同。
304 G1 与 G2、G3 与 G7、G4 与 G8 各自保持 P、T 不变。现存 G8 的 11 份文件均可在 G7 找到对应记录。除组号与 T 外，其余 14 列逐行相同，共 7,040 行（含练习）。无法据此确认被试是否重合，故涉及这两组的历史检验不能作为独立组证据，亦不能据此分离 T 的作用。
305 3.3 行为指标与试次筛选
306 第一批数据由课题组前期研究采集，每份记录含 520 个正式试次，其中 260 个为匹配试次。第二批由作者按四种练习量采集，每人 576 个正式试次。两批的 G 编号分别表示各自的设计条件，不代表相同的组。
307 两批数据的设计与记录方式见表3-2。跨批次仅比较定义一致的行为指标，不直接比较模型参数。
308 表3-2 两批实验的设计、计时与分析用途
309 第一批数据经课题组与导师许可使用，与温佳慧（2025）的学位论文部分重合。前项研究考察设计条件对自我优势的调节。本研究由作者整理和核查数据，完成 HDDM 拟合、遗漏敏感性分析、参数恢复、Sigmoid 与高斯过程建模、模型比较、预测检验及外部数据库整合，重点考察效应能否被观测、归因和比较。
311 3.4 第二批实验的扩散模型与截止似然
312 刺激消失后，被试仍可能利用已编码的信息。研究四用两个嵌套模型检验这一阶段能否与刺激期区分。以 t 表示决策时间，M-T1 假定漂移幅度在 T 处改变。
315 ρ 为刺激结束后的漂移倍率。ρ < 1 表示减慢，ρ > 1 表示加快。固定 ρ = 1 即恒定漂移模型 M-T3。图3-3 另示意加工逐渐减弱的可能过程，实际拟合只比较阶跃与恒定两种形式。
318 注：灰带表示紧接刺激的 200 ms 掩蔽。绿色曲线示意尚未拟合的渐降假设。下方三条轨迹从同一无偏起点出发，分别到达两个边界或在截止前未越界。图中省略非决策时间，越界位置不代表按键时刻。
319 式（3-2）至（3-5）分别描述漂移幅度、练习函数、边界间距与起点。T、W 在计算中以秒计，P 以试次计。
325 P 在组内恒定，练习效应与组内截距无法分离。逐组拟合固定 β_P = β_SP = 0，不估计练习饱和常数 τ_P。T 和 W 分别线性进入漂移与边界，避免在 12 个时长组合上再估计两个不稳定的时间常数。实现中 d 与 a 的下限分别为 10⁻⁶ 和 10⁻³。
327 匹配试次以到达上边界为正确，v = +d。不匹配试次以到达下边界为正确，v = −d。对按键试次使用所选边界的首次通过密度，对遗漏使用截至期限仍未越界的概率（Leng 等，2026）。
330 f_side 为所选边界的首次通过密度，S 为生存概率。M-T3 用单阶段级数计算，M-T1 在切换后对尚未越界的证据位置积分，采用 81 个空间网格点。遗漏提供截止信息，单凭遗漏无法区分证据不足与注意脱失。第6章比较的两种历史编码均未直接检验式（3-6）。
332 实验以刺激出现为零点，物理时间到 T 时开始掩蔽。模型以 τ = RT − t₀ 计量决策时间，按 τ = T 切换漂移。t₀ 合并编码与运动等延迟，取值下限为 50 ms，上限取 600 ms 与个人最短有效 RT 减 20 ms 中较小者。模型不定位各段延迟，也未把掩蔽时长计入固定延迟。
333 3.5 参数估计与模型诊断
334 研究四在变换后的参数空间设组内个体参数服从对角协方差的正态分布。M-T3 估计 d_ref、β_T、β_S、β_ST、a_ref、Δa、t₀ 和 dz_S，M-T1 另估计 ρ。EM 算法以 Laplace 近似求个体后验众数与协方差，再据此更新组均值和方差。超参数 μ 与 log σ 的正态先验依次以 0、log(0.5) 为中心，标准差为 2、1。
335 先检查迭代收敛、参数是否集中在边界及超参数 Hessian 的曲率。局部曲率不能单独证明参数可识别。逐试次留一预测还需检查 Pareto-k（Vehtari et al., 2017），本次未获得两模型可比的留一预测结果。
336 研究三从 HDDM 采样轨迹生成预测。研究四在 M-T3 的组层估计给定时，按各人保留的试次设计进行条件性后验预测检验（PPC），比较 RT 第 10、25、50、75、90 百分位、已响应正确率及遗漏率。解释参数前须检查预测偏差。
337 3.6 各项研究的证据范围与复现
338 ΔRT 按他人减自我、ΔACC 按自我减他人计算，正值均表示自我优势。保留历史符号的表格另注明方向。研究一以匹配试次为主，研究四的总体指标包括全部有效响应，研究五按文献基准另算。被试内差值报告配对检验、效应量及区间（Cumming, 2014；Lakens, 2013）。
339 第二批主分析的 29 人共完成 16,704 个正式试次。155 次响应快于 200 ms，81 次刺激实际时长偏离目标超过 16.7 ms，两项重叠 69 次，共剔除 167 次。保留 13,541 次响应与 2,996 次遗漏，后者进入截止似然。被试筛选见第4.1节。
340 研究三以留一条件预测与模型恢复评价复杂度。研究四的身份与匹配性交互、信号检测分解和通道模拟均为事后探索。表3-3 概括各项研究的证据范围。各章区分样本与模型配置，并报告失败结果（Wagenmakers, 2007；Simmons et al., 2011；胡传鹏 等, 2016；Open Science Collaboration, 2015）。
346 统计量及来源见附录 A，程序与复算入口见附录 B。
930 • 研究四的筛选与拟合程序包括 1_Code/Experiment/{intake.py, stage8_stage_in.py, stage8_phase_a.py, read_formal_data.py} 和 1_Code/DDM_Core/{stage8_run.py, mapping.py, twophase.py, likelihood.py, hier.py}。两代程序的时序换算见 1_Code/AutoRA_SPE/spe_timing_convention.py。""")
# 原有 Word 数学对象保留在“其中”与定义之间。
nodes=P[324]._p.xpath('./w:r/w:t')
nodes[2].text=' 为参考练习量 30 次、刺激时长 100 ms 时的他人漂移幅度。β_T 表示每秒变化量，I_self 为自我指示变量，β_S 和 β_ST 分别表示自我条件下截距与斜率的增量。a_ref 为 W = 1.2 s 时的边界间距，Δa 为其斜率。起点 z 自下边界量起，dz_S 限于 ±0.45，故 z/a 介于 0.05 与 0.95。'
for n in nodes[3:]:n.text=''
block(306,307,290);block(309,310,290)
block(307,310,305)
block(338,340,311)
rm(294,310,313,326,328,331,341,342,344,345)
cell(2,0,5,'记录数')
for j,r in [(0,['项目','第一批（旧程序）','第二批（新程序）']),(1,['名义截止','刺激出现后 T + W','刺激出现后 W']),(8,['样本','历史 88 份，重算 87 份','采集 55 人，主分析 29 人']),(9,['用途','研究一至三及研究五的补充分析','研究四与研究五']),(10,['模型','单阶段 HDDM','阶跃 M-T1 与恒定 M-T3'])]:
 for k,s in enumerate(r):cell(3,j,k,s)
cell(4,0,1,'分析层次');cell(4,4,1,'模型层');cell(4,1,2,'不同窗口下可观测的 SPE 如何变化')
fmt(3,[3,5.55,6.1]);fmt(4,[1.65,2,4.1,5.25,1.65])
for i in [312,319,327,340,307]:P[i].paragraph_format.keep_with_next=True
D.save(tmp/'stage5.docx')

