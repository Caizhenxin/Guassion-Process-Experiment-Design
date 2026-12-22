from pathlib import Path
# Reuse objective but rescale optimizer coordinates before a warm restart.
from fit import *
import fit
def retry(file):
    d=json.loads(file.read_text())
    target=out/'restart'/file.name
    if target.exists():return
    f=fit.run((d['group'],d['model'],d['sd'],d['start']),np.array(d['x']),target)
    print(f,flush=True)
if __name__=='__main__':
    (out/'restart').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3,initializer=initialize) as pool:
        for v in pool.map(retry,[f for f in out.glob('*.json') if not json.loads(f.read_text())['success']]):pass
