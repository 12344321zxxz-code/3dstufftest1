# How to write models (tools/props/*.py)
```python
from holelib import *
@prop('mug', col='cyl', mass=.3, sound='ceramic', brk='ceramic_white')   # MOVABLE thing the player can grab/kick
def mug(): return lathe('ceramic_white',[(0,0),(.04,0),(.042,.09),(.036,.09),(.034,.01),(0,.01)],10) + tube(...)
def cupboard(w=1.0,h=1.8,d=.45,seed=0,open=False): return Mesh...        # STATIC model = plain function returning a Mesh, with parameters
```
- Base on y=0, centred on x=z=0, front faces +z. Metres, believable real sizes. `python3 tools/viewprops.py out.png name1 name2 ...` (props or functions as `file.func`) renders a labelled, lit, textured sheet: LOOK at it (Read tool) and iterate.
- Triangle budget: small movable things 40-300, furniture 150-900, hero sculptures 1500-4000. Spend them on silhouette: bevel edges (box(...,bevel=.01)), taper legs, bow planks, add nails, handles, hinges, trim, chips, sag. Every hand-made object gets slight irregularity (jitter, seed). Nothing may look like a plain box or plain cylinder.
- Materials: only names from docs/CONTRACT.md lists. Mix 2-5 per object. Pictures/cards: use `card`/`decal`/`quad(...,uv='fit')`.
- For atlases use sub-rect UVs: m.uvscale + shift by editing parts.
- SDF `sculpt()` is the way for skulls, statues, faces, fruit, lumpy organic things; use `tube(spline(...),[radii])` for roots, limbs, ropes, horns; `lathe` for anything turned; `grid(...,hfun)` + `bend` for cloth with folds.
- Everything is import-safe and fast: no work at import time; each function < 3 s; heavy sculpts cached with functools.lru_cache.
- No living creatures. Statues, skeletons, traces are fine. Nothing gory beyond classic fantasy dungeon grime.
