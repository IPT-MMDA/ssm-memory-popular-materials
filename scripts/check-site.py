"""Static publication checks: links, IDs, SVGs and numeric-animation consistency."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json, math
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.image_alts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for key in ['href','src']:
            if key in a:self.links.append(a[key])
        if tag=='img':self.image_alts.append(a.get('alt',''))
p=Parser();p.feed((ROOT/'index.html').read_text())
assert len(p.ids)==len(set(p.ids)), 'Duplicate HTML IDs'
for link in p.links:
    url=urlsplit(link)
    if url.scheme or url.netloc:continue
    if url.path:assert (ROOT/unquote(url.path)).is_file(),f'Missing file: {link}'
    elif url.fragment:assert url.fragment in p.ids,f'Broken anchor: {link}'
assert all(p.image_alts),'An image is missing alt text'
for svg in (ROOT/'assets').glob('*.svg'):ElementTree.parse(svg)
data=json.loads((ROOT/'assets/demo-data.json').read_text())
state=[0]*4
for s in data['steps']:
    expected=[math.exp(s['delta']*a)*h+s['delta']*b*s['event']['x'] for a,h,b in zip(data['A'],state,s['B'])]
    assert all(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12) for a,b in zip(expected,s['h']))
    state=expected
assert len(data['steps'])==12
print(f'Passed: {len(p.ids)} unique IDs; {len(p.links)} links/resources; image alt text; SVG XML; 12 exact numeric steps.')
