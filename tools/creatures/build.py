"""python3 tools/creatures/build.py <file> [id ...] [-s] [-x] [-f clip]   builds creatures of tools/creatures/<file>.py
-c clay: shape only, in 2 seconds -> /tmp/crt/<id>_clay.jpg (do this first, again and again, until the shape is right)
-s contact sheet -> /tmp/crt/<id>.jpg   -x export -> assets/creatures/<id>.json   -f NAME film strip of a clip -> /tmp/crt/<id>_NAME.jpg   (default: -s -x)"""
import sys,os,time,importlib; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from creatures.anim import *
def slot():
    """two builds at a time on this machine, the others wait"""
    import fcntl; L=[open(f'/tmp/crt_slot{i}','w') for i in (0,1)]
    while True:
        for f in L:
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); return f
            except OSError: pass
        time.sleep(1)
def clays(c,out):
    """shape only, no texture: face from 4 sides, whole figure from 4 sides"""
    r=[clay(c,a,8,cell=440) for a in (0,40,90,180)]
    if 'head' in c.bi: h=c.h('head'); d=np.linalg.norm(c.t('head')-h); z=(h+(c.t('head')-h)*.4+A([0,0,d*.25]),d*1.15); r=[np.vstack([clay(c,a,8,z,440),q]) for a,q in zip((0,40,90,200),r)]
    cv2.imwrite(out,np.hstack(r))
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
        t=time.time(); c=f()
        if '-c' in a: clays(c,f'/tmp/crt/{c.id}_clay.jpg'); print(c.id,'clay ->',f'/tmp/crt/{c.id}_clay.jpg',f'{time.time()-t:.0f}s',flush=True); continue
        lk=slot(); t=time.time(); c.build(); t1=time.time()
        if s: sheet(c,f'/tmp/crt/{c.id}.jpg')
        for n in films: film(c,n,f'/tmp/crt/{c.id}_{n}.jpg')
        k=export(c) if x else 0; print(f'{c.id}: {len(c.F)} tris, {len(c.P)} verts, {len(c.bones)} bones, {len(c.clips)} clips, cuts {[q["name"] for q in c.capinfo]}, {k//1024} KB, build {t1-t:.0f}s total {time.time()-t:.0f}s',flush=True); lk.close()
if __name__=='__main__': main()
