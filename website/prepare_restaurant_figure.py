"""Digitize Figure 2's third panel. Usage: python3 website/prepare_restaurant_figure.py PAPER.pdf
Requires PyMuPDF. Reads vector dot centers, not raw restaurant observations.
"""
import csv, hashlib, json, sys
from pathlib import Path
import fitz
source=Path(sys.argv[1]); page=fitz.open(source)[30]
rows=[]
for d in page.get_drawings():
    r=d['rect']
    if r.y0>500 and r.x0>203 and 2.9<r.width<3.1 and 2.9<r.height<3.1 and d['fill'] and all(i[0]=='c' for i in d['items']):
        x,y=(r.x0+r.x1)/2,(r.y0+r.y1)/2
        score=3.8+(x-211.02220153808594)*.6/(413.642333984375-211.02220153808594)
        availability=(660.281494140625-y)*.8/(660.281494140625-504.4390869140625)
        rows.append(dict(score=round(score,4),availability=round(availability,6),unavailable_pct=round(100*(1-availability),4),pdf_x=x,pdf_y=y))
rows.sort(key=lambda r:r['score'])
assert len(rows)==17 and sum(r['score']<4.25 for r in rows)==12
assert all(0<=r['unavailable_pct']<=100 for r in rows)
out=Path(__file__).resolve().parent/'data'/'restaurant';out.mkdir(exist_ok=True)
with (out/'figure2-425.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
(out/'provenance.json').write_text(json.dumps({'source':'https://www.ocf.berkeley.edu/~jmagruder/Anderson%20and%20Magruder.pdf','sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'page':31,'panel':'Figure 2, bottom, cutoff 4.25','method':'Vector dot bounding-box centers calibrated to x ticks 3.8 and 4.4 and y ticks 0 and .8. Approximate plotted values, not raw observations. No fitted lines.','transformation':'100 * (1 - availability)','points':17},indent=2)+'\n')
x=lambda v:60+(v-3.76)/.7*610
y=lambda v:340-v*2.8
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 410" role="img" aria-labelledby="title desc"><title id="title">No table available around the 4.25 Yelp cutoff</title><desc id="desc">17 approximate grouped points digitized from Figure 2. Twelve below 4.25 and five above. The points above the cutoff show a higher share of checks with no table available. This panel is not the pooled 19-point estimate.</desc><style>text{font-family:Arial,sans-serif;fill:#122e27;font-size:16px}</style>']
for v in range(0,101,20):
    svg.append(f'<path d="M60 {y(v)}H670" stroke="#d6dfd7"/><text x="49" y="{y(v)+5}" text-anchor="end">{v}</text>')
svg.append(f'<path d="M{x(4.25)} 48V340" stroke="#576b62" stroke-width="1.5" stroke-dasharray="6 6"/>')
svg.append(f'<text x="{x(4.0)}" y="25" text-anchor="middle">Displays 4 stars</text><text x="{x(4.35)}" y="25" text-anchor="middle">Displays 4½ stars</text>')
for r in rows:
    svg.append(f'<circle cx="{x(r["score"]):.3f}" cy="{y(r["unavailable_pct"]):.3f}" r="5.5" fill="{"#174d3c" if r["score"]<4.25 else "#8361b2"}" stroke="#f8faf6" stroke-width="1.5"><title>Review score ≈ {r["score"]:.2f}; no table available ≈ {r["unavailable_pct"]:.1f}%</title></circle>')
for v in [3.8,4,4.2,4.25,4.4]:
    svg.append(f'<text x="{x(v)}" y="{379 if v==4.25 else 362}" text-anchor="middle" font-weight="{"700" if v==4.25 else "400"}">{v:g}</text>')
svg.append('<text x="365" y="403" text-anchor="middle">Average Yelp review score</text></svg>')
(out/'figure2-425.svg').write_text(''.join(svg))
print(f'Digitized {len(rows)} points; availability transformed to unavailable percentage.')
# A narrower composition keeps both sides of the cutoff visible on phones.
import xml.etree.ElementTree as ET
ET.register_namespace('', 'http://www.w3.org/2000/svg')
mobile=ET.fromstring(''.join(svg));mobile.set('viewBox','0 0 420 410')
mx=lambda v:40+(float(v)-60)*350/610
for el in list(mobile):
    tag=el.tag.split('}')[-1]
    if tag=='style':el.text='text{font-family:Arial,sans-serif;fill:#122e27;font-size:14px}'
    if 'x' in el.attrib:el.set('x',str(mx(el.get('x'))))
    if 'cx' in el.attrib:el.set('cx',str(mx(el.get('cx'))));el.set('r','4.5')
    if tag=='path':
        d=el.get('d')
        if 'H670' in d:el.set('d',d.replace('M60','M40').replace('H670','H390'))
        else:el.set('d',f'M{mx(x(4.25))} 48V340')
    if tag=='text' and el.text=='4.2':mobile.remove(el)
    if tag=='text' and el.text and el.text.startswith('Displays'):
        label=el.text.replace('Displays ','');el.text=None;el.set('y','16')
        ET.SubElement(el,'{http://www.w3.org/2000/svg}tspan',{'x':el.get('x')}).text='Displays'
        ET.SubElement(el,'{http://www.w3.org/2000/svg}tspan',{'x':el.get('x'),'dy':'18'}).text=label
(out/'figure2-425-mobile.svg').write_text(ET.tostring(mobile,encoding='unicode'))
