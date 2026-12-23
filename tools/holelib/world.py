"""World geometry queries + the Zone builder used by tools/zones/*.py. World = metres, origin at map centre."""
import numpy as np, os, sys, json, math, importlib
from functools import lru_cache
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union, nearest_points
from .mesh import *
sys.path.insert(0,os.path.join(ROOT,'tools'))
import world_data as WD
S=WD.S
def P(px,py): 
    """map pixel -> world (x,z)"""
    return ((px-WD.CX)*S,(py-WD.CY)*S)
def wpoly(pts,holes=()): return Polygon([P(*p) for p in pts],[[P(*p) for p in h] for h in holes])
AREAS={a['id']:dict(a,W=wpoly(a['poly'],a['holes'])) for a in WD.A}
DOORS={d['id']:dict(d,W=sbox(*P(*d['rect'][:2]),*P(*d['rect'][2:]))) for d in WD.D}
def is_cave(a): return AREAS[a]['shape']=='cave'

# ------------------------------------------------------------------ registries for props/models
PROPS={}
def prop(name,col='box',mass=1.0,sound='wood',brk=None,**kw):
    """register a MOVABLE object. col: box|cyl|ball|hull. brk: shard material if it shatters. fn() -> Mesh with base on y=0"""
    def d(fn): PROPS[name]=dict(fn=fn,col=col,mass=mass,sound=sound,brk=brk,**kw); fn.prop_name=name; return fn
    return d
@lru_cache(None)
def prop_mesh(name): return PROPS[name]['fn']()
def load_props():
    d=os.path.join(ROOT,'tools','props')
    for f in sorted(os.listdir(d)):
        if f.endswith('.py') and f[0]!='_': importlib.import_module('props.'+f[:-3])

# ------------------------------------------------------------------ shell access
BUILD=os.path.join(ROOT,'build')
@lru_cache(1)
def shell():
    """dict area -> list of (mat,V,F,UV)  (made by build_shell.py)"""
    d=np.load(os.path.join(BUILD,'shell.npz'),allow_pickle=True); return d['shell'].item()
@lru_cache(1)
def _scene():
    import trimesh
    V=[];F=[];o=0
    for parts in shell().values():
        for m,v,f,u in parts: V.append(v);F.append(f+o);o+=len(v)
    return trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)
def ray(o,d,maxd=60):
    """cast against floors/walls/ceilings. returns (point, normal, dist) or None"""
    d=np.asarray(d,float); d=d/np.linalg.norm(d); t=_scene(); loc,_,tri=t.ray.intersects_location([o],[d],multiple_hits=False)
    if len(loc)==0: return None
    L=np.linalg.norm(loc[0]-np.asarray(o,float))
    n=t.face_normals[tri[0]]; n=-n if n@d>0 else n
    return (loc[0],n,L) if L<=maxd else None
def floor_y(x,z,y=None,area=None):
    """floor height under (x,z)"""
    if y is None:
        a=area or area_at(x,z); y=(AREAS[a]['y'] if a else 0)+.9
        if a and AREAS[a].get('river'): y=0
    h=ray((x,y,z),(0,-1,0)); return float(h[0][1]) if h else (AREAS[area]['y'] if area else 0.)
def ceil_y(x,z,y=None):
    a=area_at(x,z); y=(AREAS[a]['y'] if a else 0)+.9 if y is None else y; h=ray((x,y,z),(0,1,0)); return float(h[0][1]) if h else y+2
def area_at(x,z):
    p=Point(x,z); b=None;bd=.35
    for k,a in AREAS.items():
        q=a['W'].distance(p)
        if q<bd: b,bd=k,q
        if q==0: return k
    return b
def yaw_to(nx,nz): 
    """yaw (deg) that turns a model facing +z towards direction (nx,nz)"""
    return math.degrees(math.atan2(nx,nz))

class Zone:
    def __init__(s,name):
        s.name=name; s.ids=[a for a in AREAS if AREAS[a]['zone']==name]; s.statics=[]; s.props=[]; s.lights=[]; s.fx_=[]; s.sounds=[]; s.triggers=[]; s.boxes=[]; s.cyls=[]; s.shells=[]; s.matswap={}; s.hide=[]; s.moods={}
        s.rng=np.random.default_rng(abs(hash(name))%2**31 if False else sum(map(ord,name)))
    # --- queries
    def poly(s,a): return AREAS[a]['W']
    def c(s,a): p=AREAS[a]['W'].representative_point() if not AREAS[a]['W'].contains(AREAS[a]['W'].centroid) else AREAS[a]['W'].centroid; return p.x,p.y
    def walls(s,a,minlen=.3):
        """solid straight wall runs (openings removed): list of dict(p0,p1,len,n=(nx,nz) inward normal,yaw)"""
        W=AREAS[a]['W']; op=[AREAS[b]['W'].buffer(.03) for b in AREAS if b!=a and AREAS[b]['W'].distance(W)<.02]+[d['W'].buffer(.06) for d in DOORS.values() if d['W'].distance(W)<.05]
        op=unary_union(op) if op else Polygon(); out=[]
        for ring in [W.exterior,*W.interiors]:
            co=list(ring.coords)
            for p0,p1 in zip(co,co[1:]):
                L=LineString([p0,p1]).difference(op)
                for g in getattr(L,'geoms',[L]):
                    if g.is_empty or g.length<minlen: continue
                    q0,q1=np.array(g.coords[0]),np.array(g.coords[-1]); t=(q1-q0)/np.linalg.norm(q1-q0); n=np.array([-t[1],t[0]]); m=(q0+q1)/2
                    if not W.contains(Point(m+n*.02)): n=-n
                    out.append(dict(p0=q0,p1=q1,len=g.length,n=n,yaw=yaw_to(*n)))
        return out
    def on_wall(s,x,z,yaw_from,h=1.5,off=.01):
        """walk from a point INSIDE a room in compass direction yaw_from (deg, 0=+z south, 90=+x east) to the wall. -> x,y,z,yaw (yaw makes a +z-facing model look back into the room)"""
        d=(math.sin(math.radians(yaw_from)),0,math.cos(math.radians(yaw_from))); hit=ray((x,h,z),d)
        if hit is None: raise ValueError('no wall there')
        q,n,_=hit; l=math.hypot(n[0],n[2])+1e-9; return q[0]+n[0]*off,h,q[2]+n[2]*off,yaw_to(n[0]/l,n[2]/l)
    def floor(s,x,z): return floor_y(x,z)
    def ceil(s,x,z): return ceil_y(x,z)
    def scatter(s,a,n,margin=.25,seed=0,avoid=(),mind=.25,near_wall=False):
        """n random floor points in area a: [(x,y,z,yaw)]. avoid=[(x,z,r)]. near_wall=True hugs the edges (looks more natural)"""
        r=np.random.default_rng(seed+hash_(a)); W=AREAS[a]['W'].buffer(-margin); out=[]; tries=0
        if W.is_empty: return out
        x0,z0,x1,z1=W.bounds
        while len(out)<n and tries<n*60:
            tries+=1; x,z=r.uniform(x0,x1),r.uniform(z0,z1); q=Point(x,z)
            if not W.contains(q): continue
            if near_wall and AREAS[a]['W'].exterior.distance(q)>margin+r.exponential(.25): continue
            if any((x-o[0])**2+(z-o[-3 if len(o)>3 else 2 if False else 1])**2<(o[2] if len(o)==3 else mind)**2 for o in avoid) or any((x-o[0])**2+(z-o[2])**2<mind**2 for o in out): continue
            out.append((x,floor_y(x,z,area=a),z,r.uniform(0,360)))
        return out
    # --- placing
    def put(s,mesh,x,y,z,yaw=0,rx=0,rz=0,sc=1,col=None,area=None,surface=None,nobake=False):
        """STATIC mesh. col: None | 'box' (its bounding box) | 'mesh' (exact, for walk-on things) | 'cyl'. y=None -> on the floor"""
        a=area or area_at(x,z) or s.ids[0]
        if y is None: y=floor_y(x,z,area=a)
        m=mesh if sc==1 else mesh.scale(sc) if np.isscalar(sc) else mesh.scale(*sc); lo,hi=m.bounds()
        w=m.rot(rx,yaw,rz).move(x,y,z); s.statics.append(dict(area=a,mesh=w,col=col=='mesh',nobake=nobake))
        if col in('box','cyl'):
            R=rotmat(rx,yaw,rz); c=R@((lo+hi)/2)+[x,y,z]; h=(hi-lo)/2; q=quat(R)
            surf=surface or 'wood'
            if col=='box': s.boxes.append(dict(c=c,h=h,q=q,surface=surf))
            else: s.cyls.append(dict(c=c,r=float(max(h[0],h[2])),hh=float(h[1]),q=q,surface=surf))
        return w
    def solid(s,x,y,z,w,h,d,yaw=0,surface='stone'):
        """invisible collision box, base at y"""
        s.boxes.append(dict(c=np.array([x,y+h/2,z]),h=np.array([w/2,h/2,d/2]),q=quat(rotmat(0,yaw,0)),surface=surface))
    def prop(s,name,x,y,z,yaw=0,rx=0,rz=0,sc=1.0,area=None,**flags):
        """MOVABLE object from tools/props (starts asleep). y=None -> on floor. flags: hang=True (swings from its top), kick=True"""
        if name not in PROPS: print('!! unknown prop',name); return
        a=area or area_at(x,z) or s.ids[0]
        if y is None: y=floor_y(x,z,area=a)
        s.props.append(dict(n=name,p=[x,y+.004,z],q=quat(rotmat(rx,yaw,rz)),s=float(sc),area=a,**flags))
    def light(s,x,y,z,color=(1,.62,.3),power=6,r=.05,group='F',halo=.35,reach=6,name='',glow=True):
        """point light that is BAKED. power in watts (candle 3-6, lantern 12-20, hearth 40-80). group 'F' flickers (flame), 'A' steady."""
        s.lights.append(dict(p=[x,y,z],c=list(color),i=power,rad=r,r=reach,g=group,halo=halo if glow else 0,name=name))
    def fx(s,t,x,y,z,size=(.3,.3,.3),color=(1,1,1),rate=1.0,**kw): s.fx_.append(dict(t=t,p=[x,y,z],s=list(size),c=list(color),rate=rate,**kw))
    def sound(s,n,x,y,z,vol=1.0,ref=2.0): s.sounds.append(dict(n=n,p=[x,y,z],vol=vol,ref=ref))
    def trigger(s,t,**kw): s.triggers.append(dict(t=t,**kw))
    def shell(s,mesh,area,floor=False): 
        """extra shell geometry: gets a lightmap and exact collision. Use for big flat custom surfaces (forest ground, ledges)"""
        s.shells.append((area,mesh))
    def swap(s,area,part,mat):
        """change the generated shell material: part = 'walls'|'floor'|'ceil'"""
        s.matswap[(area,AREAS[area][part])]=mat
    def mood(s,area,fog=(.02,.03,.03),near=2,far=18,amb='',reverb=.3): s.moods[area]=dict(fog=list(fog),near=near,far=far,amb=amb,reverb=reverb)
def hash_(t): return sum((i+1)*ord(c) for i,c in enumerate(str(t)))
def quat(R):
    t=np.trace(R)
    if t>0: w=math.sqrt(1+t)/2; return [(R[2,1]-R[1,2])/(4*w),(R[0,2]-R[2,0])/(4*w),(R[1,0]-R[0,1])/(4*w),w]
    i=int(np.argmax(np.diag(R)));j,k=(i+1)%3,(i+2)%3; r=math.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k])); q=[0]*4; q[i]=r/2;q[j]=(R[j,i]+R[i,j])/(2*r);q[k]=(R[k,i]+R[i,k])/(2*r);q[3]=(R[k,j]-R[j,k])/(2*r); return q
def build_zone(name):
    load_props(); m=importlib.import_module('zones.'+name); z=Zone(name); m.build(z); return z
