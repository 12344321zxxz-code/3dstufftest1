"""Tiny numpy mesh kit. Y is UP, metres, right-handed: +x east, +z south. Faces are CCW seen from outside.
A Mesh is a triangle soup grouped by material: self.parts = {material: (V[n,3], F[m,3], UV[n,2])}.
All primitives sit with their BASE on y=0 and centre on x=z=0 unless stated. UVs are in TILE units (metres / mat tile)."""
import numpy as np, math
from functools import lru_cache
import json, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
def _mats():
    p=os.path.join(ROOT,'assets','materials.json')
    m=json.load(open(p)) if os.path.exists(p) else {}
    return m
def tile(mat):
    return float(_matcache().get(mat,{}).get('tile',1.0))
@lru_cache(1)
def _matcache(): return _mats()

class Mesh:
    def __init__(s): s.parts={}
    def add(s,mat,V,F,UV):
        V=np.asarray(V,float).reshape(-1,3);F=np.asarray(F,int).reshape(-1,3);UV=np.asarray(UV,float).reshape(-1,2)
        if len(F)==0: return s
        assert len(UV)==len(V),'uv count'
        if mat in s.parts:
            v,f,u=s.parts[mat]; s.parts[mat]=(np.vstack([v,V]),np.vstack([f,F+len(v)]),np.vstack([u,UV]))
        else: s.parts[mat]=(V,F,UV)
        return s
    def copy(s):
        m=Mesh(); m.parts={k:(v.copy(),f.copy(),u.copy()) for k,(v,f,u) in s.parts.items()}; return m
    def __add__(s,o): m=s.copy(); return m.__iadd__(o)
    def __iadd__(s,o):
        for k,(v,f,u) in o.parts.items(): s.add(k,v,f,u)
        return s
    # transforms return NEW meshes, chainable
    def map(s,fn):
        m=s.copy(); m.parts={k:(np.asarray(fn(v),float),f,u) for k,(v,f,u) in m.parts.items()}; return m
    def move(s,x=0,y=0,z=0): return s.map(lambda v:v+np.array([x,y,z],float))
    def scale(s,x,y=None,z=None):
        y=x if y is None else y; z=x if z is None else z; m=s.map(lambda v:v*np.array([x,y,z],float))
        return m.flip() if x*y*z<0 else m
    def flip(s): m=s.copy(); m.parts={k:(v,f[:,::-1],u) for k,(v,f,u) in m.parts.items()}; return m
    def rot(s,x=0,y=0,z=0):
        """degrees; applied x, then z, then y (yaw last)"""
        R=rotmat(x,y,z); return s.map(lambda v:v@R.T)
    def remat(s,a,b=None):
        """remat('new') sets all; remat('old','new') swaps one"""
        m=Mesh()
        for k,(v,f,u) in s.parts.items(): m.add(a if b is None else (b if k==a else k),v,f,u)
        return m
    def jitter(s,amt,scale=3.0,seed=0):
        """organic wobble by smooth 3D noise; amt metres, scale = noise frequency per metre"""
        return s.map(lambda v:v+amt*np.stack([noise3(v*scale+seed*7.3+o) for o in (0,31.7,67.1)],1))
    def bend(s,fn): return s.map(fn)
    def uvscale(s,a,b=None):
        b=a if b is None else b; m=s.copy(); m.parts={k:(v,f,u*np.array([a,b])) for k,(v,f,u) in m.parts.items()}; return m
    def boxuv(s):
        """re-project UVs in world metres by dominant face normal (splits verts). Good for rock, SDF, anything lumpy"""
        m=Mesh()
        for k,(v,f,u) in s.parts.items():
            t=tile(k); T=v[f]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ax=np.abs(n).argmax(1)
            ui=np.where(ax==0,2,0); vi=np.where(ax==1,2,1); r=np.arange(len(f))
            U=np.stack([np.take_along_axis(T[:,j],ui[:,None],1)[:,0]/t for j in range(3)],1); W=np.stack([np.take_along_axis(T[:,j],vi[:,None],1)[:,0]/t for j in range(3)],1)
            m.add(k,T.reshape(-1,3),np.arange(len(f)*3).reshape(-1,3),np.stack([U.ravel(),W.ravel()],1))
        return m
    def bounds(s):
        A=np.vstack([v for v,_,_ in s.parts.values()]); return A.min(0),A.max(0)
    def tris(s): return sum(len(f) for _,f,_ in s.parts.values())

def rotmat(x=0,y=0,z=0):
    x,y,z=np.radians([x,y,z]); cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Ry@Rz@Rx
def join(*ms):
    m=Mesh()
    for a in ms:
        if isinstance(a,(list,tuple)): a=join(*a)
        m+=a
    return m

# ------------------------------------------------------------------ noise
_rng=np.random.default_rng(1234); _P=_rng.permutation(256); _P=np.concatenate([_P,_P,_P]); _G=_rng.uniform(-1,1,512)
def noise3(p):
    """smooth value noise, about -1..1. p: [n,3]"""
    p=np.asarray(p,float); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); i&=255
    def g(a,b,c): return _G[_P[_P[_P[(i[:,0]+a)&255]+((i[:,1]+b)&255)]+((i[:,2]+c)&255)]]
    x,y,z=f[:,0],f[:,1],f[:,2]; L=lambda a,b,t:a+(b-a)*t
    return L(L(L(g(0,0,0),g(1,0,0),x),L(g(0,1,0),g(1,1,0),x),y),L(L(g(0,0,1),g(1,0,1),x),L(g(0,1,1),g(1,1,1),x),y),z)
def fbm(p,oct=4,gain=.5,lac=2.03):
    p=np.asarray(p,float); a=1;s=0;t=0
    for o in range(oct): s=s+a*noise3(p+o*19.1); t+=a; a*=gain; p=p*lac
    return s/t
def ridge(p,oct=4): return 1-2*np.abs(fbm(p,oct))

# ------------------------------------------------------------------ primitives
def quad(mat,a,b,c,d,nu=1,nv=1,uv=None):
    """a,b,c,d CCW from the front. a->b is u, a->d is v. uv='fit' maps 0..1 (for unique pictures: a=bottom-left)."""
    a,b,c,d=[np.asarray(q,float) for q in (a,b,c,d)]; u=np.linspace(0,1,nu+1);w=np.linspace(0,1,nv+1);U,W=np.meshgrid(u,w)
    U=U.ravel()[:,None];W=W.ravel()[:,None]; V=(1-W)*((1-U)*a+U*b)+W*((1-U)*d+U*c)
    F=[];n=nu+1
    for j in range(nv):
        for i in range(nu): k=j*n+i; F+=[[k,k+1,k+n+1],[k,k+n+1,k+n]]
    t=tile(mat); su,sv=(1,1) if uv=='fit' else (np.linalg.norm(b-a)/t,np.linalg.norm(d-a)/t)
    return Mesh().add(mat,V,F,np.hstack([U*su,W*sv]))
def card(mat,w,h,double=True):
    """upright textured card facing +z, base at y=0, picture fitted. For cutout plants, cobwebs, decals"""
    m=quad(mat,(-w/2,0,0),(w/2,0,0),(w/2,h,0),(-w/2,h,0),uv='fit')
    return m   # materials with double:true render both sides
def decal(mat,w,d,y=.006):
    """flat picture on the floor (top of picture towards -z)"""
    return quad(mat,(-w/2,y,d/2),(w/2,y,d/2),(w/2,y,-d/2),(-w/2,y,-d/2),uv='fit')
def box(mat,w,h,d,bevel=0.0,seg=1,faces='all',center=False):
    """w=x h=y d=z. bevel (m) gives chamfered edges: USE IT on furniture, it catches light. seg subdivides faces."""
    b=min(bevel,w/2.01,h/2.01,d/2.01); hx,hy,hz=w/2,h/2,d/2; m=Mesh(); t=tile(mat)
    ax=[((1,0,0),(0,0,-1),(0,1,0),hx,hz,hy),((-1,0,0),(0,0,1),(0,1,0),hx,hz,hy),((0,1,0),(1,0,0),(0,0,-1),hy,hx,hz),((0,-1,0),(1,0,0),(0,0,1),hy,hx,hz),((0,0,1),(1,0,0),(0,1,0),hz,hx,hy),((0,0,-1),(-1,0,0),(0,1,0),hz,hx,hy)]
    for n,u,v,hn,hu,hv in ax:
        n,u,v=map(np.array,(n,u,v)); c=n*hn; A=hu-b;B=hv-b
        long=hu>=hv   # run the wood grain (texture u... v) along the long side
        q=quad(mat,c-u*A-v*B,c+u*A-v*B,c+u*A+v*B,c-u*A+v*B,seg,seg)
        k=list(q.parts)[0]; V,F,UV=q.parts[k]
        if hv>hu: UV=UV[:,::-1].copy()
        q.parts[k]=(V,F,UV); m+=q
    if b>0:
        sg=(-1,1)
        for a in range(3):
            o=[i for i in range(3) if i!=a]; H=[hx,hy,hz]
            for s1 in sg:
                for s2 in sg:
                    def P(sa,which):
                        p=np.zeros(3); p[a]=sa*(H[a]-b); i,j=o
                        p[i]=s1*(H[i]-(0 if which==0 else b)); p[j]=s2*(H[j]-(b if which==0 else 0)); return p
                    a0,a1,b0,b1=P(-1,0),P(1,0),P(-1,1),P(1,1); nn=np.zeros(3);nn[o[0]]=s1;nn[o[1]]=s2
                    pts=[a0,a1,b1,b0]
                    if np.dot(np.cross(pts[1]-pts[0],pts[2]-pts[0]),nn)<0: pts=pts[::-1]
                    L=2*(H[a]-b)/t; uv=[[0,0],[L,0],[L,b*1.4/t],[0,b*1.4/t]]
                    m.add(mat,pts,[[0,1,2],[0,2,3]],uv)
        for s0 in sg:
            for s1 in sg:
                for s2 in sg:
                    p=[np.array([s0*hx,s1*(hy-b),s2*(hz-b)]),np.array([s0*(hx-b),s1*hy,s2*(hz-b)]),np.array([s0*(hx-b),s1*(hy-b),s2*hz])]
                    if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),[s0,s1,s2])<0: p=p[::-1]
                    m.add(mat,p,[[0,1,2]],[[0,0],[b/t,0],[0,b/t]])
    return m if center else m.move(0,h/2,0)
def lathe(mat,profile,seg=12,cap=True,arc=360,uv_rep=None):
    """profile: [(radius,y),...] from BOTTOM to TOP on the outside. Close hollow pots by coming back down inside."""
    P=np.asarray(profile,float); n=len(P); full=arc>=360; th=np.radians(np.linspace(0,arc,seg+1)); t=tile(mat)
    V=np.stack([np.outer(P[:,0],np.sin(th)),np.repeat(P[:,1:2],seg+1,1),np.outer(P[:,0],np.cos(th))],-1).reshape(-1,3)
    L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); R=max(P[:,0].max(),1e-4)
    rep=max(1,round(2*math.pi*R/t)) if uv_rep is None else uv_rep
    UV=np.stack([np.repeat(np.linspace(0,1,seg+1)[None]*rep,n,0),np.repeat(L[:,None]/t,seg+1,1)],-1).reshape(-1,2)
    F=[];w=seg+1
    for i in range(n-1):
        for j in range(seg):
            a,b,c,d=i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j
            if P[i,0]>1e-6: F.append([a,b,c])
            if P[i+1,0]>1e-6: F.append([a,c,d])
    m=Mesh().add(mat,V,F,UV)
    return m
def cyl(mat,r,h,seg=12,r2=None,caps=True,bevel=0):
    r2=r if r2 is None else r2; b=min(bevel,h/2.1,min(r,r2)*.9 if min(r,r2)>0 else 0)
    p=([(0,0)] if caps else [])+([(r-b,0),(r,b)] if b else [(r,0)])+([(r2,h-b),(r2-b,h)] if b else [(r2,h)])+([(0,h)] if caps and r2>0 else [])
    return lathe(mat,p,seg)
def sphere(mat,r,seg=12,rings=8,sy=1.0):
    a=np.linspace(-math.pi/2,math.pi/2,rings+1); return lathe(mat,[(max(0,r*math.cos(q)),r*sy*(1+math.sin(q))) for q in a],seg)
def tube(mat,path,r,seg=8,cap=True,uv_rep=None,flat=1.0):
    """sweep a circle along a polyline. r: number or list per point (taper!). Roots, ropes, chains links, arms, branches."""
    P=np.asarray(path,float); n=len(P); r=np.broadcast_to(np.asarray(r,float),(n,)) if np.ndim(r)==0 else np.asarray(r,float); t=tile(mat)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    N=np.zeros_like(P); a=np.array([0,1.,0]) if abs(T[0,1])<.9 else np.array([1.,0,0]); N[0]=np.cross(T[0],a); N[0]/=np.linalg.norm(N[0])
    for i in range(1,n):
        q=N[i-1]-T[i]*np.dot(N[i-1],T[i]); l=np.linalg.norm(q); N[i]=q/l if l>1e-6 else N[i-1]
    B=np.cross(T,N); th=np.linspace(0,2*math.pi,seg+1); C,S=np.cos(th),np.sin(th)
    V=(P[:,None]+r[:,None,None]*(N[:,None]*C[None,:,None]+B[:,None]*S[None,:,None]*flat)).reshape(-1,3)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); rep=max(1,round(2*math.pi*r.max()/t)) if uv_rep is None else uv_rep
    UV=np.stack([np.repeat(np.linspace(0,1,seg+1)[None]*rep,n,0),np.repeat(L[:,None]/t,seg+1,1)],-1).reshape(-1,2)
    F=[];w=seg+1
    for i in range(n-1):
        for j in range(seg): a_,b_,c_,d_=i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j; F+=[[a_,b_,c_],[a_,c_,d_]]
    m=Mesh().add(mat,V,F,UV)
    if cap:
        for e,sg in ((0,-1),(n-1,1)):
            if r[e]<.0015: continue
            ring=V[e*w:e*w+seg]; vv=np.vstack([P[e],ring]); f=[[0,1+j,1+(j+1)%seg] for j in range(seg)]
            if sg<0: f=[x[::-1] for x in f]
            m.add(mat,vv,f,np.vstack([[0,0],np.stack([C[:seg],S[:seg]],1)*r[e]/t]))
    return m
def spline(pts,n=16):
    """smooth Catmull-Rom curve through points (any dimension)"""
    P=np.asarray(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); k=len(P)-3; o=[]
    for t in np.linspace(0,k-1e-9,n):
        i=int(t);f=t-i;a,b,c,d=P[i:i+4]; o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o)
def prism(mat,poly2d,h,bevel=0,side_mat=None):
    """extrude a 2D polygon [(x,z)...] upward by h"""
    import mapbox_earcut as E
    P=np.asarray(poly2d,float)
    if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])<0: P=P[::-1]
    t=tile(mat); f=E.triangulate_float64(P,np.array([len(P)],dtype=np.uint32)).reshape(-1,3); n=len(P); m=Mesh()
    top=np.stack([P[:,0],np.full(n,h),P[:,1]],1); bot=top*[1,0,1]
    a=top[f[0]]; up=np.cross(a[1]-a[0],a[2]-a[0])[1]>0
    m.add(mat,top,f if up else f[:,::-1],P/t); m.add(mat,bot,f[:,::-1] if up else f,P/t)
    sm=side_mat or mat; ts=tile(sm); L=0
    for i in range(n):
        j=(i+1)%n; l=np.linalg.norm(P[j]-P[i]); V=[bot[i],top[i],top[j],bot[j]]
        m.add(sm,V,[[0,1,2],[0,2,3]],[[L/ts,0],[L/ts,h/ts],[(L+l)/ts,h/ts],[(L+l)/ts,0]]); L+=l
    return m
def grid(mat,w,d,nx,nz,hfun=None):
    """horizontal sheet centred on 0; hfun(x,z)->y arrays. Blankets, sand, cloth, rugs"""
    m=quad(mat,(-w/2,0,d/2),(w/2,0,d/2),(w/2,0,-d/2),(-w/2,0,-d/2),nx,nz)
    if hfun is None: return m
    def fn(v): v=v.copy(); v[:,1]=hfun(v[:,0],v[:,2]); return v
    return m.map(fn)

# ------------------------------------------------------------------ SDF sculpting (skulls, faces, statues, lumpy things)
def smin(a,b,k=.05): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k=.05): return -smin(-a,-b,k)
def sd_sphere(p,c,r): return np.linalg.norm(p-np.asarray(c,float),axis=1)-r
def sd_ellipsoid(p,c,r):
    r=np.asarray(r,float); q=(p-np.asarray(c,float)); k0=np.linalg.norm(q/r,axis=1); k1=np.linalg.norm(q/(r*r),axis=1)+1e-9; return k0*(k0-1)/k1
def sd_capsule(p,a,b,r1,r2=None):
    a=np.asarray(a,float);b=np.asarray(b,float); r2=r1 if r2 is None else r2; ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab+1e-12),0,1); return np.linalg.norm(p-(a+t[:,None]*ab),axis=1)-(r1+(r2-r1)*t)
def sd_box(p,c,h,r=0): q=np.abs(p-np.asarray(c,float))-np.asarray(h,float)+r; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def sculpt(mat,sdf,lo,hi,res=.02,tris=600,smooth=True):
    """sdf(p[n,3])->distance (negative inside). lo/hi = bounding box. Meshes it, decimates to `tris`, box-projects UVs."""
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    lo=np.asarray(lo,float)-res*2;hi=np.asarray(hi,float)+res*2; n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*res for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=np.concatenate([sdf(c) for c in np.array_split(G,max(1,len(G)//200000))]).reshape(n)
    V,F,_,_=marching_cubes(d,0,spacing=(res,)*3); V=V+lo
    if len(F)>tris:
        V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=4)
    a=V[F]; vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
    if vol<0: F=F[:,::-1]
    return Mesh().add(mat,V,F,np.zeros((len(V),2))).boxuv()
def rock(mat,r=.3,seed=0,tris=80,squash=.7,rough=.35):
    s=seed*13.7
    return sculpt(mat,lambda p:np.linalg.norm(p/[1,squash,1],axis=1)-r*(1+rough*fbm(p/r*1.1+s,3)),[-r*1.5]*3,[r*1.5]*3,res=r/7,tris=tris).move(0,r*squash*.6,0)

# ------------------------------------------------------------------ smooth normals with crease angle (used on export)
def split_normals(V,F,UV,crease=62):
    T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-12; F=F[ok];T=T[ok];fn=fn[ok];ar=ar[ok]
    if len(F)==0: return V[:0],V[:0],UV[:0],F
    un=fn/ar[:,None]; e=[T[:,(k+1)%3]-T[:,k] for k in range(3)]
    ang=np.stack([np.arccos(np.clip(np.einsum('ij,ij->i',e[k],-e[k-1])/(np.linalg.norm(e[k],axis=1)*np.linalg.norm(e[k-1],axis=1)+1e-12),-1,1)) for k in range(3)],1)
    key=np.round(T.reshape(-1,3)*5000).astype(np.int64); _,pid=np.unique(key,axis=0,return_inverse=True); pid=pid.ravel()
    fid=np.repeat(np.arange(len(F)),3); order=np.argsort(pid,kind='stable'); cnt=np.bincount(pid); cc=math.cos(math.radians(crease))
    N=np.zeros((len(fid),3)); st=np.concatenate([[0],np.cumsum(cnt)]); w=ang.ravel()
    # group points by valence for vectorisation
    for c in np.unique(cnt):
        ids=np.where(cnt==c)[0]; idx=order[st[ids][:,None]+np.arange(c)[None]]; n=un[fid[idx]]; ww=w[idx]
        for s in range(0,len(ids),20000):
            a=n[s:s+20000]; d=np.einsum('bik,bjk->bij',a,a)>=cc; N[idx[s:s+20000].ravel()]=np.einsum('bij,bj,bjk->bik',d,ww[s:s+20000],a).reshape(-1,3)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    P=T.reshape(-1,3);U=UV[F].reshape(-1,2)
    k=np.hstack([key,np.round(N*120).astype(np.int64),np.round(U*2000).astype(np.int64)]); _,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True)
    F2=inv.ravel().reshape(-1,3); ok=(F2[:,0]!=F2[:,1])&(F2[:,1]!=F2[:,2])&(F2[:,0]!=F2[:,2])   # snapping can collapse tiny triangles; Blender crashes on those
    return P[fi],N[fi],U[fi],F2[ok]
