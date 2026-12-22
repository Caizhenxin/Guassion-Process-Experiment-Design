import sys,json
from pathlib import Path
import pandas as pd,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'start_audit'))
from summarize import metrics
rows=[]
for split in (1,2):
    d=here/f'split{split}'/'smooth'
    f=pd.concat([pd.read_csv(d/f'joint_{i}.csv') for i in range(1,5)])
    ds=[json.loads((d/f'joint_{i}.json').read_text()) for i in range(1,5)]
    rows.append(dict(split=split,success=all(x['success'] for x in ds),max_gradient=max(x['gradient'] for x in ds),score=np.vstack([x['scores'] for x in ds])[:,-1,1].sum(),**metrics(f)))
z=pd.DataFrame(rows);print(z.round(4).to_string(index=False));z.to_csv(here/'smooth_check.csv',index=False)
