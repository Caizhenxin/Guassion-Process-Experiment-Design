from pathlib import Path
import docx,re,os,sys,hashlib
from docx.oxml.ns import qn
tmp=Path(sys.argv[1]);tmp.mkdir(parents=True,exist_ok=True)
root=Path('5_Reference/05_交付件')
ck=root/'图表审阅_v563/92_v57进度'
out=root/'毕业论文_蔡振辛_初稿v5.7_图版_20261216.docx'
f=ck/'08_结构精简与全稿校验.docx'
D=docx.Document(f)
P=D.paragraphs;T=D.tables
def txt(q):return ''.join(q._p.xpath('.//w:t/text()'))
p=[txt(q) for q in P]
assert hashlib.sha256(f.read_bytes()).hexdigest()=='cc5b29d84d2adecc7e2530bcfee673262a72e67445b4f323e6c7aee40b53fa3d'
for n in [196,574]:
 r,=[r for r in P[n].runs if r.text=='Cai et al., in press']
 r.text='Cai et al., n.d.'
P[655].runs[0].text='Cai, Z., Wang, F., Sui, J., & Hu, C.-P. (n.d.). '
from copy import deepcopy
from docx.text.run import Run
for x,b in [('SPE Database: Curated trial-level data for the self-prioritization effect',True),(' [Data set]. GitHub. https://github.com/Chuan-Peng-Lab/SPE_Database',False)]:
 r=deepcopy(P[655].runs[0]._r)
 P[655]._p.append(r);rr=Run(r,P[655]);rr.text=x;rr.italic=b
assert [i for i,q in enumerate(D.paragraphs) if txt(q)!=p[i]]==[196,574,655]
D.save(tmp/'stage9.docx')
