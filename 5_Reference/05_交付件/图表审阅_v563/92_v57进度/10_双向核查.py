from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(os.environ['TEMP'])/'spe-v57-1216-r5'
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=Path(sys.argv[1]) if len(sys.argv)>1 else ck/'10_引文修订.docx'
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]

import csv,collections
start=p.index('参考文献')
end=next(i for i in range(start+1,len(p)) if p[i].startswith('附录A'))
refs=[s for s in p[start+1:end] if s.strip()]
year=r'(?:19\d\d|20\d\d|n\.d\.)'
index={}
for j,a in enumerate(refs,1):
 au,y=re.split(r'\s+\((' + year + r')\)',a)[:2]
 key=(re.split('[,.]',au)[0],y)
 assert key not in index,key
 index[key]=(j,au)
hits=collections.defaultdict(list);rows=[];rest=[]
def scan(s,loc):
 original=s
 for m in re.finditer('（([^（）]*'+year+'[^（）]*)）',s):
  for part in m[1].split('；'):
   ys=re.findall(year,part)
   if not ys: continue
   pre=part.split(ys[0])[0].strip('，, ')
   if not pre:
    pre=re.search(r'(温佳慧|[A-Za-z]+ 与 [A-Za-z]+)$',s[:m.start()])[1]
   names=re.split(r' et al\.| & | 与 |、|等',pre)
   for y in ys:
    k=(names[0],y)
    assert k in index,(loc,part,k)
    j,au=index[k]
    assert all(x in au for x in names),(loc,pre,au)
    assert ('et al.' in pre or '等' in pre)==(au.count('&') and au.count(',')>3 or au.startswith(('刘宇','胡传鹏')) or False),(pre,au)
    hits[k].append(loc);rows.append([loc,pre,y,j,original[:25]])
 s=re.sub('（[^（）]*'+year+'[^（）]*）','',s)
 if re.search(year,s):rest.append((loc,re.findall('.{0,9}'+year+'.{0,9}',s)))
for i,s in enumerate(p):
 if not start<=i<end:scan(s,'¶'+str(i+1))
for i,t in enumerate(T,1):
 for j,r in enumerate(t.rows,1):
  for l,c in enumerate(r.cells,1):scan(c.text,f'表序{i}-{j}-{l}')
print('refs, hits, unique, unused',len(refs),len(rows),len(hits),set(index)-set(hits))
print('other',len(rest),rest[:11])
assert set(index)==set(hits)
def save(name,data):
 with (ck/('10_'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as o:csv.writer(o).writerows(data)
save('文内引文',[['位置','原文作者','年份','新书目序号','段首']]+rows)
save('文末回查',[['新序号','次数','位置','完整条目']]+[[j,len(hits[k]),' / '.join(hits[k]),refs[j-1]] for k,(j,_) in index.items()])
save('非引文数字复核',[['位置','年份形数字上下文']]+rest)
print(hashlib.sha256(f.read_bytes()).hexdigest())

