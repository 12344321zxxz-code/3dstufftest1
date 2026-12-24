"""shared placing helpers of the roots + wizard zones"""
from holelib import *; from holelib.world import *
import math, numpy as np
import props.roots as RT, props.trogs as TG
from props._kit import candle as _cndl
sin=lambda d:math.sin(math.radians(d)); cos=lambda d:math.cos(math.radians(d))
FIRE=(1,.55,.22)
class Kit:
    def __init__(s,z,seed=1): s.z=z; s.r=np.random.default_rng(seed); s.placed=[]; s.paths=[]; s.top={}
    def opt(s,fn,*a,**k):
        try: return fn(*a,**k)
        except Exception as e: print('  (skipped',getattr(fn,'__name__',fn),type(e).__name__,e,')'); return Mesh()
    # -------------------------------------------------- pictures on floor and walls
    def floor(s,mat,x,q,w,d,yaw=0,a=None,n=6,off=.012,top=.9):
        """decal draped over whatever floor there is"""
        c,k_=cos(yaw),sin(yaw); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); X,Z_=U.ravel()*w,W.ravel()*d; px,pz=x+X*c+Z_*k_,q-X*k_+Z_*c; off=off+.0012*(len(s.z.statics)%6)
        h,p,nn,_=RT.rays(np.stack([px,np.full(len(px),top),pz],1),np.tile([0,-1.,0],(len(px),1))); p=p+nn*off; b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,(j+1)*b+i,(j+1)*b+i+1,j*b+i+1]; ys=p[k][:,1]
                if h[k].all() and ys.max()-ys.min()<1.1*max(w,d)/n+.12: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: s.z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,.5-W.ravel()],1)),0,0,0,area=a or area_at(x,q))
    def flat(s,mat,x,q,w,d,yaw=0,y=None,a=None): s.z.put(decal(mat,w,d,.007+.001*(len(s.z.statics)%7)),x,y,q,yaw,area=a)
    def wall(s,mat,x,q,yaw_from,h,w,ht,rz=0,a=None):
        """decal on a flat wall seen from x,q"""
        X,Y,Z,yw=s.z.on_wall(x,q,yaw_from,h,0); s.z.put(quad(mat,(-w/2,-ht/2,0),(w/2,-ht/2,0),(w/2,ht/2,0),(-w/2,ht/2,0),uv='fit').rot(0,0,rz).move(0,0,.010+.0012*(len(s.z.statics)%6)),X,Y,Z,yw,area=a or area_at(x,q))
    def drape(s,mat,x,y,q,yaw_from,w,h,rz=0,a=None,n=6,off=.016,maxd=6):
        """decal projected on any uneven wall"""
        d=np.array([sin(yaw_from),0,cos(yaw_from)]); right=np.array([-d[2],0,d[0]]); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); c,k_=cos(rz),sin(rz); u,v=U.ravel()*w,W.ravel()*h
        O=np.array([x,y,q])+(u*c-v*k_)[:,None]*right+(u*k_+v*c)[:,None]*[0,1,0]; ht,p,nn,ds=RT.rays(O,np.tile(d,(len(O),1))); p=p-d*off+nn*off*.5; b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,j*b+i+1,(j+1)*b+i+1,(j+1)*b+i]
                if ht[k].all() and ds[k].max()<maxd and ds[k].max()-ds[k].min()<.5: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: s.z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,W.ravel()+.5],1)),0,0,0,area=a or area_at(x,q))
    # -------------------------------------------------- things pressed on uneven surfaces
    def hit(s,o,d,spread=.15):
        """mean point, mean normal of the surface seen from o along d (d = vector)"""
        d=np.asarray(d,float); d=d/np.linalg.norm(d); a=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); O=np.array([np.asarray(o,float)+a*i*spread+b*j*spread for i in(-1,0,1) for j in(-1,0,1)])
        h,p,n,ds=RT.rays(O,np.tile(d,(9,1)))
        if not h[4]: raise ValueError('nothing there')
        ok=h&(np.abs(ds-ds[4])<spread*2.5); nn=n[ok].mean(0); nn/=np.linalg.norm(nn); return p[4],nn
    def frame(s,p,n,roll=0,up=(0,1,0)):
        n=np.asarray(n,float); u=np.asarray(up,float); u=u-n*(u@n)
        if np.linalg.norm(u)<.15: u=np.array([0,0,1.])-n*n[2]
        u/=np.linalg.norm(u); x=np.cross(u,n); c,k=cos(roll),sin(roll); x,u=x*c+u*k,u*c-x*k; return np.stack([x,u,n],1)
    def press(s,m,o,d,sc=1.,sink=.03,roll=0,a=None,spread=.15,up=(0,1,0),lean=1.):
        """flat-backed relief (back z=0) centred where the ray hits, turned to the mean surface normal. lean<1 keeps it more upright"""
        p,n=s.hit(o,d,spread); n=n*[1,lean,1]; n/=np.linalg.norm(n); M=s.frame(p,n,roll,up); lo,hi=m.bounds(); c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,0]); s.z.put(m.map(lambda v:((v-c)*sc)@M.T+p-n*sink),0,0,0,area=a or area_at(o[0],o[2])); return p,n,M
    def stuck(s,m,o,d,sc=1.,roll=0,a=None,seed=0,r=.016,n=3,w=.16,sink=.012):
        """thing held in the wall by small roots that crawl across it"""
        p,nn,M=s.press(m,o,d,sc,sink,roll,a,.08); g=np.random.default_rng(seed); b=RT.Bag()
        for i in range(n):
            t=g.uniform(0,3.14); y=(i-(n-1)/2)*w*.55; e=np.array([math.cos(t)*.35+.9,math.sin(t)*.5,0]); e/=np.linalg.norm(e); q=[np.array([0,y,.0])+e*k*w+[0,g.uniform(-.02,.02),z_] for k,z_ in((-1.5,-.03),(-.8,.02),(0,.050+.01*i),(.8,.02),(1.5,-.03))]; b.add(RT.root([M@np.array(v)+p for v in q],r*g.uniform(.8,1.3),r*.4,seed+i,True,'root_bark',5,9))
        s.z.put(b.mesh(),0,0,0,area=a or area_at(o[0],o[2])); return p,nn
    def moss(s,o,d,size=.3,power=1.5,color=(.40,1,.30),glow=True,a=None,seed=0,off=.35,reach=5,halo=.0,hang=True,n=4,up=0.):
        """cushion of (glowing) moss where the ray hits + its light"""
        p,nn=s.hit(o,d,.1); g=np.random.default_rng(seed+5); mt='moss_glow' if glow else 'moss'; b=RT.Bag(); b.add(RT.patch_on_surface(mt,p,nn,size,seed,.05*(.5+size),4,12,.85)); t=RT._tang(nn[None],np.array([0,1.,.01]))[0]; e=np.cross(nn,t)
        for i in range(n): q=g.uniform(0,6.28); o2=p+(t*math.cos(q)+e*math.sin(q))*size*g.uniform(.95,1.7); b.add(RT.patch_on_surface(mt,o2,nn,size*g.uniform(.18,.45),seed*7+i,.03,2,8))
        if hang and nn[1]<.3:
            for i in range(3): h=g.uniform(.6,1.1)*size+.08; q=p+e*g.uniform(-.8,.8)*size-t*size*g.uniform(.1,.7); b.add(RT.hang_card('moss_hang_glow' if glow else 'moss_hang',q+nn*.03,h*.6,h,yaw_to(nn[0],nn[2]) if abs(nn[1])<.85 else g.uniform(0,360),.1,seed+i))
        s.z.put(b.mesh(),0,0,0,area=a or area_at(o[0],o[2]))
        if power: l=p+nn*off+[0,up,0]; s.z.light(l[0],l[1],l[2],color,power,.10,'A',halo,reach,'moss',glow=halo>0)
        return p,nn
    # -------------------------------------------------- movable things
    def clear(s,x,q,m=.40): return all(LineString(p).distance(Point(x,q))>m for p in s.paths)
    def heap(s,names,cx,cq,rad,n,seed=0,a=None,tilt=6,y=None,mind=.13,free=False,margin=.14):
        R=np.random.default_rng(seed+77); a=a or area_at(cx,cq); W=AREAS[a]['W'].buffer(-margin)
        for i in range(n):
            for _ in range(30):
                an=R.uniform(0,6.283); d=rad*R.random()**.75; x,q=cx+d*math.cos(an),cq+d*math.sin(an)
                if W.contains(Point(x,q)) and (free or s.clear(x,q)) and all((x-u)**2+(q-v)**2>mind**2 for u,v in s.placed): break
            else: continue
            nm=names[i%len(names)]
            if nm not in PROPS: print('!! no prop',nm); continue
            s.placed.append((x,q)); s.z.prop(nm,x,y,q,R.uniform(0,360),R.uniform(-tilt,tilt)*.4,R.uniform(-tilt,tilt)*.4,area=a)
    def set(s,items,a=None):
        """[(name,x,y,z,yaw[,rx[,rz]])]"""
        for t in items:
            t=list(t)+[0]*(7-len(t)); s.placed.append((t[1],t[3])); s.z.prop(t[0],t[1],t[2],t[3],t[4],t[5],t[6],area=a)
    def hang(s,n,x,q,yaw=0,ceil=None,a=None):
        if n not in s.top: s.top[n]=prop_mesh(n).bounds()[1][1]
        c=s.z.ceil(x,q) if ceil is None else ceil; s.z.prop(n,x,c-.05-s.top[n],q,yaw,area=a,hang=True); s.z.put(TG.staple(len(s.z.props)),x,c+.004,q,area=a)
    # -------------------------------------------------- fire
    def flame(s,x,y,q,w=.026,h=.055): s.z.fx('flame',x,y,q,(w,h,w))
    def candle(s,x,y,q,h=.10,r=.018,seed=0,mat='wax_white',lit=True,power=0,a=None,reach=4,halo=.18):
        """static candle with melted foot"""
        s.z.put(_cndl(h,r,seed,mat),x,y,q,seed*77,area=a)
        if lit: s.flame(x,y+h-.002,q)
        if lit and power: s.z.light(x,y+h+.055,q,FIRE,power,.03,'F',halo,reach,'candle')
    def torch(s,x,q,yaw_from,h=1.70,power=7,a=None,reach=7,soot=True,lit=True,col=FIRE):
        X,Y,Z,yw=s.z.on_wall(x,q,yaw_from,h,0); s.z.put(TG.torch_wall(len(s.z.lights),lit),X,h-.62,Z,yw,area=a); fx,fz=X+sin(yw)*.17,Z+cos(yw)*.17
        if lit: s.z.light(X+sin(yw)*.24,h+.10,Z+cos(yw)*.24,col,power,.06,'F',.24,reach,'torch'); s.z.fx('flame',fx,h-.02,fz,(.13,.24,.13)); s.z.fx('embers',fx,h+.05,fz,(.12,1.,.12),rate=.4); s.z.sound('candle_flutter',fx,h,fz,.35,1.2)
        if soot: s.wall('decal_soot',x,q,yaw_from,h+.42,.62,.95,a=a)
        return fx,fz
def heapmesh(mat,rx,rz,h,seed=0,n=13,rag=.3):
    """soft mound with an irregular rim (leaves, sand, earth). base y=0, dives under at its edge"""
    o=seed*3.7
    def f(x,z):
        d=np.hypot(x/rx,z/rz); a=np.arctan2(z,x); e=d/(1+rag*noise3(np.stack([np.cos(a)*1.6+o,np.sin(a)*1.6,a*0],1))); q=np.clip(1-e*e,-.35,1); return h*q*(1+.35*noise3(np.stack([x*4+o,z*4,x*0],1)))+.012*noise3(np.stack([x*13+o,z*13,x*0+5],1))*(q>0)
    g=grid(mat,2*rx*1.15,2*rz*1.15,n,n,f); v,F,u=g.parts[mat]; k=(v[F][:,:,1]>-h*.3).any(1); return Mesh().add(mat,v,F[k],u)
