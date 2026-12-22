"""One real condition per group. Fixed parameters only, no model comparison."""
from ramp_reference import *
import stage8_run as S, hier, json, io, contextlib, time,csv
from mapping import MappingParams
base=Path(__file__).resolve().parents[3]/'2_Data/Real_Data/New_Design/_pipeline'
def read(f):return json.loads((base/f).read_text(encoding='utf8'))
paths=[Path(p['path']) for p in read('stage8_phase_a/participants.json')]
with contextlib.redirect_stdout(io.StringIO()):
    people,rej=S.collect(paths,None,MappingParams(shape_model='lin',beta_P=0.,beta_SP=0.))
assert len(people)==29 and not rej
b=read('stage8_phase_a_mt3_continue/continuation_results.json')['groups']
names=S.WITHIN_FREE_LIN
rows=[]
print('total trial groups',sum(len(trial_groups(q['tr'])) for q in people))
for g in range(1,5):
    q=next(q for q in people if int(q['group'])==g)
    lo,hi=hier._bounds_with_rho(names,q['t0_bounds'])
    th=hier._from_x(np.array(b[str(g)]['fit']['modes'][0]),lo,hi)
    p=q['p_base'].with_vector(names,th)
    tr=q['tr']
    mask=max(trial_groups(tr),key=lambda m:(m.sum(),-np.flatnonzero(m)[0]))
    sub={k:np.asarray(tr[k])[mask] for k in ['P','T','W','is_self','is_match','rt','side','omission']}
    s=time.perf_counter()
    vals=[per_trial_loglik_ramp(p,sub,1.,.06,n) for n in [160,320,640]]
    assert all(v is not None for v in vals)
    row=[g,mask.sum(),sum(sub['omission']),max(abs(vals[0]-vals[1])),max(abs(vals[1]-vals[2])),time.perf_counter()-s]
    print(*row)
    rows.append(row)
with Path(__file__).with_name('smoke.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['group','trials','omitted','max_logdiff160_320','max_logdiff320_640','seconds_three_grids'])
    w.writerows(rows)
