"""python3 tools/creatures/build.py <file> [id ...] [-s] [-x] [-f clip]   builds creatures of tools/creatures/<file>.py
-s contact sheet -> /tmp/crt/<id>.jpg   -x export -> assets/creatures/<id>.json   -f NAME film strip of a clip -> /tmp/crt/<id>_NAME.jpg   (default: -s -x)"""
import sys,os,time,importlib; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from creatures.anim import *
def main():
    a=sys.argv[1:]; mod=importlib.import_module('creatures.'+a[0].replace('.py','')); ids=[]; films=[]; s='-s' in a; x='-x' in a; i=1
    while i<len(a):
        if a[i]=='-f': films.append(a[i+1]); i+=1
        elif a[i][0]!='-': ids.append(a[i])
        i+=1
    if not s and not x and not films: s=x=True
    os.makedirs('/tmp/crt',exist_ok=True)
    for f in mod.ALL:
        if ids and f.__name__ not in ids: continue
        t=time.time(); c=f(); c.build(); t1=time.time()
        if s: sheet(c,f'/tmp/crt/{c.id}.jpg')
        for n in films: film(c,n,f'/tmp/crt/{c.id}_{n}.jpg')
        k=export(c) if x else 0; print(f'{c.id}: {len(c.F)} tris, {len(c.P)} verts, {len(c.bones)} bones, {len(c.clips)} clips, cuts {[q["name"] for q in c.capinfo]}, {k//1024} KB, build {t1-t:.0f}s total {time.time()-t:.0f}s',flush=True)
if __name__=='__main__': main()
