from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(os.environ['TEMP'])/'spe-v57-1216-r5'
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=Path(sys.argv[1])
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]
base=next(root.glob('*v5.6.3_图版_20261214.docx'))
O=docx.Document(base)
old=[txt(x) for x in O.paragraphs]
ref=Path('4_Reports/毕业论文_v5.6.3_结构审读与精简方案.md').read_text(encoding='utf-8-sig')
groups=[[int(x) for x in l.split('|')[-2].strip().split('、')] for l in ref.split('<details>')[-1].splitlines() if l.startswith('| §')]
def length(s):return len(re.sub(r'\s+','',s))
def split(s):return [x.strip() for x in re.findall(r'[^。？！]+[。？！]?',s) if x.strip()]

from collections import Counter
import csv
assert hashlib.sha256(base.read_bytes()).hexdigest().lower().startswith('7cadfa1d2a0e519e')
# 按原稿一基段号，点后为一基句号序号，可用逗号列多句。无后缀表示整段。
# 每行分别标记删除的复述、保守按全长扣回的近义复述、因纠错或越界另处置的句子。未列者按实质信息或必要承接处理。
coding=[
('§1.1、§2.1、§9.3','举例、文献分布和任务定义','205.4 206.2,4 207.2,3 240.1,3','206.1','206.3 240.2'),
('表1-1、§3.1、§3.6','逐章报幕、层级与路线复述','211.1,5,7,9,10 212 222 223.1,3 224.1 225.1,2 226.1 232','211.2,3 224.2','211.6 223.2'),
('§1.3、§3.1、表3-3','重复贡献、无条件的意义说明','228.2 230 285.3 290.1,2,3 340','229.1','290.4'),
('§2.2–2.5、§3.4、§8.3','重复教程、方法预告和未实施流程','247.5 250.1,3 252.4 258.2,3 259.1 265.3 266 269.2 271.3 272.1,2','268.2','247.1 250.2,4 252.3,5 259.3,5 272.3 278'),
('§3.3–3.5、§4.1、§4.4、§8.2','样本与模型信息的多次交代','306.1,3,5,6 332.2 355.1,2','348.2,3 683.3','306.2,4,7 322 332.1 353.3 354.3 355.3 683.1,2'),
('§3.5、§4.2、表4-6','精度法概述与反复的事后提醒','345 368.1 369.1 375.1,4 385.1,3 404 408 411','413.1','413.2'),
('§4.3、表4-5、表4-6','通用定义与重复的方法取舍','416.2 418.1,3 419.1 420 436.2 438.2 440 441.1 442 443 444 446.2,3 450.1,2','450.3','418.2'),
('§4.1–4.4、表4-8','小结重复列举限制与定编结果','453 455.1 464 465.1,2,5 466.1 467 469 470 472.2,3 473 475 477.1,3 479.1,2,4 480.5','477.2 480.1','454 455.3,4 466.2 471 472.1 474 479.3 480.2,3,4'),
('§5.3–5.4、§6.3','拟合配置、组间检验与章末总结','513.1 514.3 521.2 523 524.1,3 525.1,4 526.1 529.4 531.1,3','529.1,3','514.2 526.2 528.1,3 529.2 530.2'),
('§6.1–6.4、表6-1至6-4','问题枚举、连续读表以及末段复述','535.1 536.1 548.1 553.1 571.1 585 598.3','598.2','550.2 553.2 571.2'),
('§7.3–7.4、表7-1至7-4','三处模型优劣复述、重复图表提示','606.1 623.2 628 638.1 642.1,2 643 669.1,3 670.3 671.2 672.3','671.1 672.1','651.2'),
('§3.4–3.5、§4.4、§8.2–8.4','前章结果再述、参数清单与讨论重复','676 677.2,3 689.1,2 691.1 748 749.1,3 750.1 752.1,3','688 689.3','749.2 751.1 752.4'),
('§9.3–9.4、§10.1、§10.4','重复定位和对身份顺序的重复讨论','768.1 807 808.2 809.1,3 810.1','809.4','789.1 802.2 808.1 810.2,3'),
('§10.1–10.5、第11章','重复贡献、结果复列与两套展望','823 824.1,2 825 826.1 840.1 849 850 852 854 855','844 847.1','845.1,2 846.2,4 851')]
def keys(sel):
 out=set()
 for a in sel.split():
  i,sep,q=a.partition('.');i=int(i)
  for j in map(int,q.split(',')) if sep else range(1,len(split(old[i-1]))+1):out.add((i,j))
 return out
assert len(groups)==len(coding)==14
rows=[];totals=Counter()
for ix,(g,(where,why,deleted,kept,correct)) in enumerate(zip(groups,coding),1):
 d,k,c=map(keys,(deleted,kept,correct));cc=Counter()
 assert not ((d&k)|(k&c)|(d&c))
 for i in g:
  for j,s in enumerate(split(old[i-1]),1):
   z=(i,j)
   action='删除复述' if z in d else '近义仍存' if z in k else '纠错或收窄' if z in c else '实质内容或必要承接'
   rows.append([ix,i,j,length(s),action,where,why,s[:12].replace('G3_S1','该被试'),hashlib.sha256(s.encode()).hexdigest()[:12]])
   cc[action]+=length(s)
 assert len([a for a in rows if a[0]==ix and a[4] in ['删除复述','近义仍存','纠错或收窄']])==len(d|k|c)
 totals.update(cc)
 print(ix,where,sum(cc.values()),cc['删除复述'],cc['近义仍存'])
assert sum(totals.values())==20358
print('total',len(rows),totals,totals['删除复述']/(totals['近义仍存']+totals['删除复述']))
def body(d):
 ps=d.paragraphs
 start=next(i for i,q in enumerate(ps) if q.style.name=='Heading 1' and txt(q).startswith('第1章'))
 end=next(i for i,q in enumerate(ps) if i>start and q.style.name=='Heading 1' and txt(q).startswith('参考文献'))
 return sum(length(txt(q)) for q in ps[start:end] if q.style.name=='Normal' and not re.match(r'^(?:[图表]\d+[-－.]\d+\s|注[:：])',txt(q).strip()))
print('v563',body(O),'v57',body(D))
assert body(O)==47795
with (ck/'08_逐句核查.csv').open('w',encoding='utf-8-sig',newline='') as cf:
 w=csv.writer(cf);w.writerow(['候选组','原稿段号','句序','非空白字符','编辑判断','核对位置','组内审阅主题','句首定位','原句指纹']);w.writerows(rows)

