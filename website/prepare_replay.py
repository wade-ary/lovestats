"""Run the supplied replay calculations without rewriting research artifacts."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parent
source = root.parent / 'experiment1-does the best team win'
notebook = json.loads((source / 'world-cup-replay.ipynb').read_text())
namespace = {}
previous = Path.cwd()
try:
    os.chdir(source)
    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            code = ''.join(cell['source']).replace('titles.to_csv("title-chances.csv")', '')
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, 'world-cup-replay.ipynb', 'exec'), namespace)
finally:
    os.chdir(previous)
np, pd = namespace['np'], namespace['pd']
saved = pd.read_csv(source / 'title-chances.csv', index_col='team')
titles = namespace['titles']
assert np.allclose(saved.loc[titles.index, titles.columns], titles, atol=1e-12, rtol=0)
competitive = namespace['competitive_only']
assert abs(competitive.sum()-1) < 1e-12
assert round(100*competitive['Spain'],1) == 21.0
assert round(100*competitive['England'],1) == 20.8
raw = namespace['raw']
autumn = raw[(raw.date > '2026-07-19') & (raw.date <= '2026-11-17')]
included = set(namespace['games'].index)
teams = []
for team in namespace['field']:
    games = []
    for idx, row in autumn[(autumn.home_team == team) | (autumn.away_team == team)].sort_values('date').iterrows():
        games.append({'date':row.date.strftime('%Y-%m-%d'), 'home':row.home_team, 'away':row.away_team,
                      'home_score':int(row.home_score), 'away_score':int(row.away_score),
                      'competition':row.tournament, 'neutral':bool(row.neutral),
                      'friendly':row.tournament in ['Friendly','FIFA Series'], 'in_model':idx in included})
    teams.append({'team':team, 'original':[float(saved.loc[team,d]) for d in namespace['dates']],
                  'competitive_november':float(competitive[team]), 'autumn':games})
payload = {'dates':namespace['dates'], 'teams':teams, 'matches':len(namespace['games']),
           'holdout':{'matches':len(namespace['test']), 'model_log_loss':float(namespace['model_loss']),
                      'baseline_log_loss':float(namespace['base_loss']), 'start':'2026-01-01','end':'2026-06-10'},
           'source_sha256':{name:hashlib.sha256((source/name).read_bytes()).hexdigest() for name in ['world-cup-replay.ipynb','title-chances.csv','results.csv','shootouts.csv']}}
out = root / 'data' / 'world-cup-replay'
out.mkdir(parents=True,exist_ok=True)
(out/'replay.json').write_text(json.dumps(payload,indent=2)+'\n')
competitive.rename_axis('team').rename('2026-11-17').to_csv(out/'competitive-only-november.csv')
print(f'Validated all 24 original probabilities; exported 8 full-precision competitive-only values and autumn matches. Holdout: {payload["holdout"]}')
