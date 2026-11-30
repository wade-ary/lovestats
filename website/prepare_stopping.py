"""Validate and copy the notebook's exported data; never rerun the notebook."""
import json, math, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
source=root.parent/'experiment6-optimal-stopping/data/optimal-stopping.json'
d=json.loads(source.read_text());previous=None
for p in d['policy']:
    if previous is None: assert p['pass_value'] is None
    else: assert abs(p['pass_value']-previous)<1e-10
    offers=range(d['offer_min'],d['offer_max']+1)
    expected=sum(x if previous is None else max(x,previous) for x in offers)/len(offers)
    assert abs(expected-p['expected_before_offer'])<1e-10
    assert p['minimum_accept']==(math.ceil(previous) if previous is not None else d['offer_min'])
    previous=expected
assert len(d['worked_example'])==d['default_buyers']
assert all(d['offer_min']<=x<=d['offer_max'] for x in d['worked_example'])
assert all(g['participants']>0 and d['offer_min']<=g['mean_cutoff']<=d['offer_max'] for g in d['human_thresholds'])
out=root/'data/optimal-stopping/optimal-stopping.json';out.parent.mkdir(exist_ok=True)
shutil.copyfile(source,out)
print('Validated policy recurrence and copied optimal-stopping.json unchanged.')
