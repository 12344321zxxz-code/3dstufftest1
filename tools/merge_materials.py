"""Merge assets/materials_a.json (tileables) + materials_b.json (unique art) -> assets/materials.json"""
import json, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
out = {}
for f in ('materials_a.json', 'materials_b.json','materials_kit.json'):
    p = os.path.join(A, f)
    if os.path.exists(p): out.update(json.load(open(p)))
tmp = os.path.join(A, '.materials.tmp.%d' % os.getpid())
json.dump(out, open(tmp, 'w'), indent=0, separators=(',', ':')); os.replace(tmp, os.path.join(A, 'materials.json'))
print(len(out), 'materials merged')
