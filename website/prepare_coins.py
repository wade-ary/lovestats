"""Extract the saved JSON output, without executing the research notebook."""
import json,itertools
from pathlib import Path
root=Path(__file__).resolve().parent
nb=json.loads((root.parent/'experiment7-coin-patterns/coin-patterns.ipynb').read_text())
for c in nb['cells']:
 for o in c.get('outputs',[]):
  try: data=json.loads(''.join(o.get('text',[])))
  except (ValueError,TypeError):continue
  if isinstance(data,dict) and 'still_waiting' in data:break
 else:continue
 break
assert data['flips']==list(range(31))
for target,values in data['still_waiting'].items():
 assert len(values)==31 and all(0<=v<=1 for v in values)
 for n in range(11):
  histories=[''.join(s) for s in itertools.product('HT',repeat=n)]
  assert values[n]==sum(target not in s for s in histories)/len(histories)
(root/'data/coin-patterns/exact.json').write_text(json.dumps(data,indent=2)+'\n')
print('Extracted saved arrays; verified all histories through flip 10.')
