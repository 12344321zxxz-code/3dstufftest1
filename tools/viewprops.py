"""python3 tools/viewprops.py out.png name [name|file.func|'file.func(seed=2)' ...]  -> labelled contact sheet, textured, lit"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from holelib import *; from holelib.world import *; import holelib.render as R
import importlib,cv2
out=sys.argv[1]; names=sys.argv[2:]; load_props(); ims=[]
def get(n):
    if n in PROPS: return prop_mesh(n)
    f,g=n.split('.',1); m=importlib.import_module('props.'+f); return eval('m.'+g+('' if '(' in g else '()'),dict(m=m))
sz=300 if len(names)>1 else 700
for n in names:
    m=get(n); im=R.turntable(m,sz); lo,hi=m.bounds(); cv2.putText(im,f'{n} {m.tris()}t {"x".join("%.2f"%v for v in hi-lo)}',(5,14),0,.36,(255,255,255),1,cv2.LINE_AA); ims.append(im)
c=min(len(ims),5); rows=[]
while len(ims)%c: ims.append(ims[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])); print('ok',out)
