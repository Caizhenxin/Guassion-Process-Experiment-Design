"""接第07步，重组讨论与结论，同步摘要。"""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('07_绪论与综述.py'))).items() if not k.startswith('__')})
patch("""24 自我联结通常能加快判断，但测得的优势为何随任务而异？本研究用五项相互关联的研究，考察自我—他人匹配任务中的反应期限、遗漏处理及匹配性如何影响效应估计，并检验漂移扩散模型能否区分证据加工与判断偏向。
26 研究一比较八组历史资料。正式试次中，反应窗为 300 和 1500 ms 的两组分别遗漏 71.6% 和 5.3%，反应时优势为 −3.3 和 +68.5 ms。练习量与刺激时长也随组别变化，且部分组间记录重合，故无法分离窗口效应。研究二在模拟中发现，将遗漏编码为截止时错误和删除遗漏，对自我漂移率的均方根误差分别为 0.84 和 0.36，对身份差值则为 0.07 和 0.19。研究三在六个设计点上比较预测模型，加入高斯过程残差后，留一条件预测误差从 0.695 增至 0.732。早期恢复检验中，含残差的模型在 40 次模拟中均未被选回。
27 研究四将练习量分为四组，在被试内改变刺激时长与反应窗。55 人中有 29 人进入主分析。已响应试次中，自我条件的反应时中位数平均短 32.7 ms，正确率高 4.4 个百分点。事后分析显示，匹配试次的反应时优势比不匹配试次大 35.3 ms，95% 置信区间为 [15.5, 55.2] ms。辨别力提高与匹配判据降低并存。自由估计刺激后的漂移倍率时，模型未收敛，27 人的估计接近上界。固定倍率为 1 后仅一组严格收敛，模型高估反应时离散程度和正确率。
28 研究五统一匹配试次的筛选和汇总规则后，29 人的反应时与正确率优势分别为 47.1 ms 和 9.5 个百分点，在 71 个自我与陌生人对比中分别位于第 26.8 和第 60.6 百分位。
29 自我优势的量级需要结合反应记录时段、试次类型和汇总方法解释。匹配性调节为区分加工与判断偏向提供了线索，现有模型仍无法确定两者的相对贡献。
34 Why does the advantage for self-associated stimuli vary across tasks? Five studies examined response windows, omissions and match status in a shape–label matching task. We tested whether a drift diffusion model could distinguish evidence accumulation from response bias.
36 Study 1 compared eight historical groups. At 300 and 1,500 ms, omission rates were 71.6% and 5.3%, and reaction time (RT) advantages were −3.3 and +68.5 ms. Practice and stimulus duration also varied, and some records overlapped. Study 2 compared coding omissions as deadline errors with dropping them in simulations. The respective root mean square errors were 0.84 and 0.36 for self drift but 0.07 and 0.19 for the drift contrast. In Study 3, adding a Gaussian process residual increased leave-one-condition-out error from 0.695 to 0.732 across six design points. Earlier recovery tests selected the simpler model in all 40 simulations generated with the residual.
37 Study 4 varied practice between groups and stimulus duration and deadline within participants. Among the 29 of 55 participants included in the primary analysis, responses to self-associated stimuli were faster by 32.7 ms on average across individual medians and more accurate by 4.4 percentage points. The RT advantage was 35.3 ms larger on matching than nonmatching trials (post hoc 95% CI [15.5, 55.2] ms). Sensitivity increased and the match criterion decreased. With a free post-stimulus drift multiplier, the model failed to converge and 27 estimates approached the upper bound. Fixing it at one yielded strict convergence in only one group and overpredicted RT dispersion and accuracy.
38 Applying common rules to matching trials in Study 5 yielded advantages of 47.1 ms and 9.5 percentage points, at the 26.8th and 60.6th percentiles of 71 self–stranger contrasts.
39 Estimates depend on the recording window, trial selection and summary statistic. Match status helps test competing accounts, but the relative contributions of evidence accumulation and response bias remain uncertain.
682 10.1 什么条件下的自我优势可以比较
683 同一批 29 人的反应时优势，按全部有效响应的个人中位数计算为 32.7 ms，按文献基准重算为 47.1 ms。两次计算同时改变了试次类型、正确性要求、极端值处理和汇总统计量。两数的差不能全部归因于匹配性。要直接检验匹配性的作用，应在同一套筛选规则下比较匹配与不匹配试次，如第8章的被试内对比。
684 表10-1 从行为记录到跨研究比较的推断限制
685 旧实验进一步说明，反应时差小可以伴随大量遗漏。只比较已按键的试次，会把一部分本来可能表现为慢反应的差异留在观察范围之外。即使比较窗口长度相同的组，也须核实按键从何时开始记录，不能按 W 的数值直接合并两代实验。
686 10.2 辨别力与判断偏向能否区分
687 自我条件下，命中率由 .801 增至 .896，虚报率仅由 .195 变为 .206。辨别力 d′ 取决于命中和虚报的标准正态分位数之差，判据 c 则为两者平均数的相反数。仅命中率上升就可能同时带来 d′ 增大与 c 降低。因此，两项指标同时变化，尚不足以证明两个独立的心理过程。
688 表10-2 区分证据加工与判断偏向的三项后续检验
689 若自我联结有助于整合图形与身份表征（Sui & Humphreys, 2015），这种帮助可能在确认一致时更加明显。另一种解释是，被试面对自我相关图形时更倾向于报告匹配。两种解释都能预期匹配反应加快，对不匹配试次的反应速度和虚报率却可能给出不同预测。
690 第8章的通道模拟在不匹配试次上预测了与实测相反的反应时差。即使简化校准接近总体中位差和正确率差，仍未复现分位差的形状。这使不匹配判断与反应时分布成为区分解释的关键证据。表10-2 列出可在独立样本中检验的预测。
691 10.3 理论联系与方法贡献
693 自我优先的注意网络解释强调早期加工优势（Humphreys & Sui, 2016）。恒定漂移模型中四组 β_S 点估计均为正，但其估计对象覆盖整个决策期，无法定位优势产生的时刻。三组尚未严格收敛，且模型预测的反应时过于分散、正确率偏高。因此不能把正向漂移差直接解释为早期注意增强。
694 任务条件可能调节自我优先（Golubickis & Macrae, 2021, 2023）。本研究进一步区分两类变化。改变匹配与不匹配试次在汇总中的权重，可以直接改变平均正确率差。改变实验中的匹配概率，还可能改变被试采用的判断策略。前者可以在已有数据上重算，后者需要独立操纵。
695 模型比较也需要相应的对照。简单模型在六个设计点上预测较好，但在含 GP 残差的数据上也反复被选中。较低的预测误差支持在当前范围内采用较简洁的预测器，却不能排除更复杂的生成机制（Pitt & Myung, 2002）。同理，固定漂移倍率便于描述当前数据，不能据此认定刺激消失后加工速度不变。
701 10.4 推广限制与后续设计
702 第一批资料中，G7 与 G8 的记录重合尚未查清。涉及这两组的比较和跨条件预测均可能受影响。新实验的主分析只保留最长窗口遗漏率低于 10% 且通过名单筛选的被试，结论对高遗漏人群的适用性未知。每组仅 6–8 人，G1 有两项标准误高于目标。后续招募须逐组检查精度。
703 第二批按固定顺序延长反应窗，窗口与练习、疲劳效应无法分开。后续可平衡区块顺序，在控制刺激时长和练习量后单独改变截止时间。旧实验的 800 ms 窗口与新实验掩蔽后最短的 350 ms 反映各自程序设置，均不能当作通用下限。
704 探索性模拟另将线性、指数、Sigmoid 和幂函数在 100、250 ms 两点对齐。相对线性函数的最大预测偏离，在 150 ms 约为 8.8 ms，在 400 ms 约为 17.7 ms。该换算采用局部漂移灵敏度，100 ms 并非新实验的实际水平。原先约 16 ms 的两倍标准误也以 20 人为例，不能据此断言新实验增加一个时长水平是否足够。
705 本实验只比较自我与陌生人。文献中亲密他人对比的优势较小，但材料、样本与设计也不同。若要判断亲密程度的作用，需在同一任务中设置多种身份，并统一练习次数和材料熟悉度。
707 稳定的群体平均效应不保证个体差异具有良好的测量可靠性（Hedge et al., 2018）。本研究未检验重测信度，暂不能将结果用于个体判断。
708 10.5 下一轮模型检验
709 后续应先模拟拟采用的时长组合，比较不同参数约束下 ρ 和 β_P 的恢复表现，再决定新增哪些设计点。针对反应时预测过散，可分别检查跨试次变异、个体参数补偿及模拟设置。新增参数是否有用，应在独立数据上同时比较两类判断的反应时分位数、正确率与遗漏率。
713 在有截止时间的自我—他人匹配任务中，反应时优势的大小取决于可观测的反应范围和试次构成。短窗口组遗漏较多，观察到的优势较小。练习量、刺激时长和记录方式同时变化，现有资料无法给出普遍适用的反应时限。
715 新实验中，进入主分析的 29 人在自我条件下反应更快、正确率更高。事后比较显示，匹配试次的优势更强。按文献规则重算匹配试次后，反应时与正确率优势分别位于 71 个自我与陌生人对比的第 26.8 和第 60.6 百分位。
716 辨别力提高与匹配判据降低均与行为数据相容。模型恢复、收敛和预测检验尚不足以区分证据加工与判断偏向的相对贡献，也不足以支持由现有模型直接选择最优设计。""")
block(689,691,688)
rm(25,30,35,40,692,*range(696,701),706,712,714,*range(717,725))
grid(33,[['环节','观测或比较','证据','推断限制','出处'],['设计','短窗与长窗','两端组遗漏率为 71.6% 与 5.3%','多因素共变，组间记录有重合','第5章'],['遗漏','截止时记错与剔除','漂移差区间分别覆盖真值 18/18、16/18','不能外推到绝对漂移率或右删失似然','第6章'],['模型','加入 GP 残差','混合模型恢复 0/40','不能断言残差不存在','第7章'],['基准','仅比较匹配试次','本研究 ΔRT 为 47.1 ms，文献中位数 75.9 ms','百分位描述位置，不能确定差异来源','第9章']],[1.45,2.8,4.45,4.2,1.75])
grid(34,[['待检验的解释','独立操纵或比较','预期结果','削弱该解释的结果'],['匹配预期改变判断倾向','改变匹配概率，固定刺激质量','判据随概率改变，辨别力相对稳定','只有辨别力改变，判据稳定'],['自我联结改善证据加工','改变刺激可辨度，保持匹配概率不变','身份差异随可辨度改变，并反映在辨别力上','只有匹配键选择倾向出现变化'],['同一模型可解释两类判断','在留出样本中分开两类试次检验','两类判断的反应时分位数与正确率均可复现','仅总体中位数接近，分组预测方向错误']],[3.2,3.75,3.85,3.85])
for i in (33,34):lines(i,14,2)
cell(36,10,3,'图7-7、第10.5节')
setp(811,p[811]+' 第10章形状比较见 1_Code/DDM_Core/_scratch/_l1_shape_curvature.py。')
for i in [683,690]:P[i].paragraph_format.keep_with_next=True
for i in [*range(182,365),*range(681,726)]:
 if P[i].style.name.startswith('Heading'):P[i].paragraph_format.keep_with_next=True
cell(35,23,2,'G1 与 G6 的 ΔRT 为 −3.3、+68.5 ms，遗漏率为 71.6%、5.3%')
cell(35,14,1,'历史 LOCV（6 折）')
cell(35,8,1,'历史匹配试次遗漏率（8 组）')
setp(348,p[348].replace('取 .244 作示例源于文献库中六个自我与陌生人数据集的练习阶段与正式阶段标准化效应差 Δd_z（中位数 .244，四分位区间 [.108, .570]，五个为正）。阶段内的标准化效应之差无法直接确定四组的 f_D。','示例中的 .244 来自六个自我与陌生人数据集。练习与正式阶段的标准化效应差 Δd_z 中位数为 .244，四分位区间为 [.108, .570]，五个为正。阶段间变化不能直接确定四组的 f_D。'))
setp(318,'通用质检还标记了提前按键等异常，正式名单未逐项据此排除。仅按遗漏率筛选时有 30 人（8、6、9、7）。对这 30 人应用全部行为质量硬阈值时，除上述一人外，另有一人因提前按键率达 23.1% 被排除，余 28 人。两种事后检查的 ΔRT 分别为 31.65、32.66 ms，ΔACC 分别为 .0424、.0447。两次检查均只重算行为指标。')
for i in [10,11]:lines(i,12,0.75)
for i in [0,1,2,3,4,5,6,7,8,9,10,11,12,33,34]:
 for row in T[i].rows:
  for c in row.cells:
   for q in c.paragraphs:
    if i not in [2,11]:q.paragraph_format.keep_with_next=(row._tr is T[i].rows[0]._tr)
cell(37,11,1,'刺激结束后相对于刺激期的漂移倍率。M-T1 自由估计，M-T3 固定为 1。')
cell(3,4,2,'33.3 / 83.3 / 150 / 250 ms')
cell(3,5,2,'800 / 1200 / 1800 ms（固定顺序）')
cell(3,7,2,'576（3 个区块，每区块 192 次）')
cell(3,9,1,'研究一至三及研究五的补充分析')
fmt(2,[1.15,1.4,1.5,1.55,2.18,1.55,1.85,1.98,1.49],9.5)
for i in (2,3):lines(i,13,1)
for i in (2,3):
 for r in T[i].rows[:-1]:
  for c in r.cells:c.paragraphs[0].paragraph_format.keep_with_next=True
setp(358,'注：每次模拟一人，ρ = 1。只列两模型共有的参数，时间以秒计。程序及种子见附录 B。')
setp(359,'线性模型重复模拟 120 次时，Δa 与 β_ST 的人数下界估计为每组 47 和 1,577 人，远超现有的 6–8 人。两者的局部估计相关仅为 −.003，不能据精度不足推断高度共线。ρ 的估计另见第8章。')
setp(350,'贝叶斯因子 BF₁₀ = p(D | H₁)/p(D | H₀) 比较两个模型对数据的相对预测支持（Kass & Raftery, 1995）。贝叶斯因子设计分析（BFDA）需指定先验、证据阈值和停止规则（Schönbrodt & Wagenmakers, 2018）。四组练习效应缺少可靠的先验依据，故未用 BFDA 规划人数。')
setp(355,'按每人 576 个试次模拟数据，对逐试次对数似然梯度的外积求和，再对模拟所得的信息矩阵取均值。逆矩阵对角元的平方根近似单人标准误的下界（Cramér, 1946；Rao, 1945；Kay, 1993）。假定独立个体共享同一真值，将下界除以真值绝对值的 10%，平方后向上取整。')
setp(351,'三种方法的用途见表4-6。练习量组间差异仅作描述。')
setp(356,'表4-7 比较指数模型与线性 M-T3。前者另估两个时间常数，后者取同一设计范围内的近似真值。两者斜率尺度不同。计算未考虑个体差异、试次剔除及模型失配。')
for i in (10,11):lines(i,12,0.5)
setp(292,'注：灰带为 200 ms 掩蔽，绿线为未拟合的渐降假设。三条轨迹示意两种越界及遗漏，省略非决策时间。')
P[292].paragraph_format.keep_together=True
for i in [290,291]:P[i].paragraph_format.keep_with_next=True
setp(287,'研究四比较两种假设。恒定模型假定刺激消失前后的漂移率相同。阶跃模型 M-T1 则假定漂移幅度在决策时间 t = T 时改变。')
setp(289,'ρ 为刺激结束后的漂移倍率，小于 1 表示减慢，大于 1 表示加快。固定 ρ = 1 即恒定漂移模型 M-T3。图3-3 另示意信息加工逐渐减弱的可能过程。')
setp(285,'29 名主分析被试完成 16,704 次正式判断。155 次响应快于 200 ms，81 次刺激时长偏差超过 16.7 ms，两项重叠 69 次，剔除 167 次。保留 13,541 次响应与 2,996 次遗漏，后者进入截止似然。选人规则见第4.1节。')
setp(285,txt(P[285]).replace('完成 16,704 次正式判断','共记录 16,704 个正式试次').replace('选人规则','被试筛选'))
def repair_anchor(E):
 q=next(q for q in E.paragraphs if txt(q).startswith('表10-1 从行为记录'))
 mark=E._element.xpath('.//w:bookmarkStart[@w:name="Table_10_1"]')[0]
 end=E._element.xpath('.//w:bookmarkEnd[@w:id="'+mark.get(qn('w:id'))+'"]')[0]
 if mark.getparent() is not q._p:
  q._p.find(qn('w:r')).addprevious(mark)
  q._p.append(end)
 for a in E._element.xpath('.//w:bookmarkStart'):
  name=a.get(qn('w:name'))
  if name.startswith(('Table_','Fig_','Figure_')):
   label=('表' if name.startswith('Table') else '图')+name.split('_',1)[1].replace('_','-')
   assert ''.join(a.getparent().xpath('.//w:t/text()')).startswith(label+' '),name
repair_anchor(D)
D.save(tmp/'stage8.docx')
