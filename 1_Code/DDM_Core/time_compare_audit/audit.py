"""Run with python audit.py. Uses saved fits, no refit."""
from pathlib import Path
import json,csv,sys
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from stage8_run import WITHIN_FREE_LIN
base=here.parents[2]/'2_Data/Real_Data/New_Design/_pipeline'
def read(path):
    return json.loads((base/path).read_text(encoding='utf8'))['groups']
a=read('stage8_phase_a/phase_a_results.json')
b=read('stage8_phase_a_mt3_continue/continuation_results.json')
with (here/'steps.csv').open('w',newline='',encoding='utf8') as fp:
    out=csv.writer(fp)
    out.writerow(['group','model','n','iterations','step','largest_change','signed_change','leading_in_last10','flipped'])
    for g in a:
        for model,f in [('T1',a[g]['M-T1']['fit']),('T3',b[g]['fit'])]:
            h=f['history']
            labels=[k+'_'+n for k in ['mu','log_sigma'] for n in WITHIN_FREE_LIN+(['rho'] if model=='T1' else [])]
            dx=np.diff([r['mu']+r['log_sigma'] for r in h],axis=0)
            ix=np.abs(dx).argmax(axis=1)
            j=ix[-1]
            row=[g,model,len(f['modes']),len(h),h[-1]['step'],labels[j],dx[-1,j],int(sum(ix[-10:]==j)),f['n_flipped']]
            print(*row)
            out.writerow(row)
