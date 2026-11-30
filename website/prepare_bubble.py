"""Export the notebook's ±0.20 local-linear chart; leave research files unchanged."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
out = root / 'data' / 'half-a-bubble'
out.mkdir(parents=True, exist_ok=True)
hotels = pd.read_csv(root.parent / 'experiment5-half-a-bubble/data/data_rdd.csv', encoding='latin1', usecols=['score_adjusted', 'bubble_rating', 'views'])
sample = hotels.dropna().copy()
sample['distance'] = sample.score_adjusted - 4.25
sample = sample.loc[sample.distance.abs() < .20].copy()
sample['above'] = (sample.distance >= 0).astype(int)
fit = smf.wls('views ~ distance * above', data=sample, weights=1-sample.distance.abs()/.20).fit(cov_type='HC3')
low, high = fit.conf_int().loc['above']
assert len(hotels) == 4599 and len(sample) == 888
assert round(fit.params['above'], 3) == -.120
assert round(low, 3) == -.529 and round(high, 3) == .289
payload = {'cutoff':4.25, 'window':.20, 'listings':len(hotels), 'hotels_in_window':len(sample), 'jump':float(fit.params['above']), 'ci_low':float(low), 'ci_high':float(high), 'sides':[]}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':'#122e27','axes.labelcolor':'#122e27','xtick.color':'#576b62','ytick.color':'#576b62','svg.fonttype':'none'})
fig, ax = plt.subplots(figsize=(10,5.7), facecolor='#f8faf6')
ax.set_facecolor('#f8faf6')
for above, group in sample.groupby('above'):
    means = group.groupby(np.floor(group.distance/.025))[['score_adjusted','views']].mean()
    distance = np.linspace(0, .20 if above else -.20, 50)
    predicted = fit.predict(pd.DataFrame({'distance':distance,'above':above}))
    color = ['#174d3c','#8361b2'][above]
    ax.scatter(means.score_adjusted, means.views, color=color, s=42, zorder=3)
    ax.plot(4.25+distance, predicted, color=color, linewidth=2.5, zorder=4)
    ax.scatter([4.25],[predicted.iloc[0]],facecolors='#f8faf6',edgecolors=color,s=52,zorder=5,linewidths=2)
    payload['sides'].append({'above':int(above),'bins':[{'score':float(r.score_adjusted),'views':float(r.views)} for r in means.itertuples()], 'line':[{'score':float(x),'views':float(y)} for x,y in zip(4.25+distance,predicted)]})
ax.axvline(4.25, color='#576b62', linestyle=':', linewidth=1.5)
ax.set(xlabel='Underlying guest score', ylabel='Average number of people\nviewing the hotel page', xlim=(4.04,4.46))
ax.set_ylim(bottom=0)
ax.set_xticks([4.05,4.15,4.25,4.35,4.45])
ax.text(.25,1.07,'Shows 4 bubbles',transform=ax.transAxes,ha='center',color='#174d3c',weight='bold')
ax.text(.75,1.07,'Shows 4½ bubbles',transform=ax.transAxes,ha='center',color='#8361b2',weight='bold')
ax.spines[['top','right']].set_visible(False)
ax.spines[['left','bottom']].set_color('#b7c7b9')
ax.grid(axis='y',color='#d6dfd7',linewidth=.6)
fig.tight_layout(pad=2)
fig.savefig(out/'viewer-chart.svg')
# Browsers may not have the plotting font installed; retain a sans-serif fallback.
svg_path = out/'viewer-chart.svg'
svg_path.write_text(svg_path.read_text().replace("'DejaVu Sans'", "'DejaVu Sans', sans-serif"))
fig.savefig(out/'viewer-chart.png', dpi=160)
(out/'chart-data.json').write_text(json.dumps(payload,indent=2)+'\n')
print(f'Notebook chart reproduced: {len(sample)} hotels; gap {fit.params["above"]:.3f}, 95% interval [{low:.3f}, {high:.3f}].')
