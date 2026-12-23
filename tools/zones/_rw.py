"""small shared helpers for the roots + wizard zones (own file of that builder)"""
from holelib import *; from holelib.world import *
import importlib, math, numpy as np
MODS=['roots','plants','rocks','arch','furniture','kitchen','statues','doors']
def _mods():
    d=os.path.join(ROOT,'tools','props'); r=[]
    for f in sorted(os.listdir(d)):
        if f.endswith('.py') and f[0]!='_':
            try: r.append(importlib.import_module('props.'+f[:-3]))
            except Exception as e: print('!! props',f,e)
    return r
def model(names,*a,**k):
    """first function that exists (and works) among names -> Mesh or None"""
    for n in ([names] if isinstance(names,str) else names):
        for m in _mods():
            f=getattr(m,n,None)
            if callable(f):
                try: return f(*a,**k)
                except Exception as e: print('!! model',n,type(e).__name__,e)
    print('-- missing model',names); return None
def helper(name):
    for m in _mods():
        f=getattr(m,name,None)
        if callable(f): return f
    print('-- missing helper',name); return lambda *a,**k:Mesh()
def pick(names):
    """first registered movable prop among names, or None"""
    for n in ([names] if isinstance(names,str) else names):
        if n in PROPS: return n
    print('-- missing prop',names); return None
class K:
    """thin layer over Zone: map-pixel placing, silent skipping"""
    def __init__(s,z): s.z=z; s.r=np.random.default_rng(7)
    def put(s,m,px,py,y=None,yaw=0,**k):
        if m is None: return
        x,q=P(px,py); return s.z.put(m,x,y,q,yaw,**k)
    def prop(s,n,px,py,y=None,yaw=None,**k):
        n=pick(n)
        if n is None: return
        x,q=P(px,py); s.z.prop(n,x,y,q,s.r.uniform(0,360) if yaw is None else yaw,**k)
    def light(s,px,py,y,color,power,**k): x,q=P(px,py); s.z.light(x,y,q,color,power,**k)
    def fx(s,t,px,py,y,size=(.3,.3,.3),color=(1,1,1),rate=1.,**k): x,q=P(px,py); s.z.fx(t,x,y,q,size,color,rate,**k)
    def snd(s,n,px,py,y=1.,vol=1.,ref=2.): x,q=P(px,py); s.z.sound(n,x,y,q,vol,ref)
    def decal(s,mat,px,py,w,d,yaw=0,y=None,h=.012,tiltfollow=True):
        """floor decal that follows the real floor"""
        x,q=P(px,py); m=quad(mat,(-w/2,0,d/2),(w/2,0,d/2),(w/2,0,-d/2),(-w/2,0,-d/2),max(1,int(w/.3)) if tiltfollow else 1,max(1,int(d/.3)) if tiltfollow else 1,uv='fit').rot(0,yaw,0).move(x,0,q)
        if y is None:
            from props.roots import rays
            def f(v):
                o=v.copy(); o[:,1]=.9; ok,hp,hn,_=rays(o,np.repeat([[0,-1.,0]],len(o),0),2.2); v=v.copy(); v[:,1]=np.where(ok,hp[:,1],0)+h; return v
            m=m.map(f)
        else: m=m.move(0,y+h,0)
        s.z.put(m,0,0,0,area=area_at(x,q)); return m
def heap(mat,rx,rz,h,seed=0,n=13,rag=.3):
    """soft mound with irregular rim (leaves, sand, earth). base y=0, sinks at its edge"""
    o=seed*3.7
    def f(x,z):
        d=np.hypot(x/rx,z/rz); a=np.arctan2(z,x); e=d/(1+rag*noise3(np.stack([np.cos(a)*1.6+o,np.sin(a)*1.6,a*0],1))); q=np.clip(1-e*e,-.35,1); return h*q*(1+.35*noise3(np.stack([x*4+o,z*4,x*0],1)))+.012*noise3(np.stack([x*13+o,z*13,x*0+5],1))*(q>0)
    g=grid(mat,2*rx*1.1,2*rz*1.1,n,n,f); v,F,u=g.parts[mat]; k=(v[F][:,:,1]>-h*.3).any(1); return Mesh().add(mat,v,F[k],u)
def wallcard(z,mat,x,zz,yaw_from,h,w,hh,off=.012,area=None):
    """picture flat on the wall seen from (x,zz) looking to yaw_from (0=south 90=east)"""
    X,Y,Z,yw=z.on_wall(x,zz,yaw_from,h,off); z.put(card(mat,w,hh).move(0,-hh/2,0),X,Y,Z,yw,area=area or area_at(x,zz)); return X,Y,Z,yw
