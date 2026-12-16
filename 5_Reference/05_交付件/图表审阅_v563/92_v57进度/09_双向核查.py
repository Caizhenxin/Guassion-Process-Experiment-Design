from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(os.environ['TEMP'])/'spe-v57-1216-r5'
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=ck/'09_数据库引用.docx'
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]
import csv
assert hashlib.sha256(f.read_bytes()).hexdigest()=='d10ce6eaa35bead701932f6cd94373b7aaa454f367cdf02e22faadd70be20591'
refs=p[650:722]
assert len(refs)==72 and all(refs)
cit={i:[] for i in range(1,73)}
rows=[]
for line in """161 61 60 28
163 22
166 39
171 48
175 61 11
176 16
177 14 27
178 7 12 15
181 51 53
182 40 65 42 3 26 70
183 5 13
185 20 19 67
186 45 68 24 62
188 39
192 48 46
193 50 57
196 6
197 14
206 71
224 9 36
240 39
246 63
249 66 59 72 47
262 31 32 43 37
281 17 35
290 29 58
295 8 49 30
314 4
320 44 56 55 29
359 39
387 39
417 39
432 50
481 2 39
529 23 41
565 21
567 33
574 6 69
628 60
632 28
633 21 22
634 48
640 25
739 68 1""".splitlines():
 n,*ids=map(int,line.split())
 section=next(p[i] for i in range(n,0,-1) if P[i].style.name.startswith('Heading') and p[i]).split()[0]
 for j in ids:
  a=refs[j-1];surname=re.split('[,.]',a)[0];year=re.search(r'\((\d{4}|n\.d\.)\)',a)[1]
  assert surname in p[n] and year in p[n],(n,j)
  cit[j].append(f'{section} ¶{n+1}')
  rows.append([f'R{j:02}',surname,year,section,n+1,p[n][:24]])
print(len(rows),len([x for x in cit.values() if x]),[i for i in cit if not cit[i]])
def save(name,data):
 with (ck/name).open('w',encoding='utf-8-sig',newline='') as o:csv.writer(o).writerows(data)
save('09_文内引文.csv',[['编号','首作者','年份','位置','Word段序','段首定位']]+rows)
save('09_文末回查.csv',[['编号','次数','引用位置','原条目']]+[[f'R{i:02}',len(cit[i]),' / '.join(cit[i]),r] for i,r in enumerate(refs,1)])

