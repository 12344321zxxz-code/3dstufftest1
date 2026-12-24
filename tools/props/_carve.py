"""SDF sculpting tools shared by statues.py and bones.py: sparse voxel carving, importance-weighted decimation, soft primitives.
(kept in its own file so that numba's compile cache survives edits to the models)"""
from holelib import *
import numpy as np, math, heapq
from functools import lru_cache
A=np.array
# ===================================================================== sculpting tools
def _njit(f):
    try: import numba; return numba.njit(cache=True)(f)
    except Exception: return None
def _qem_py(V,F,W,target,reg):
    """edge collapse with a real priority queue. W = importance per vertex (faces get polygons, backs don't)"""
    nv=len(V);nf=len(F); Q=np.zeros((nv,10)); al=np.ones(nf,np.bool_); FN=np.zeros((nf,3)); head=np.full(nv,-1); tail=np.full(nv,-1); nxt=np.full(nf*3,-1); ver=np.zeros(nv,np.int64); mark=np.full(nv,-1); st=0
    for f in range(nf):
        a,b,c=V[F[f,0]],V[F[f,1]],V[F[f,2]]; e1=b-a;e2=c-a; n=np.array([e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]]); l=math.sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])
        if l>0: n=n/l
        d=-(n[0]*a[0]+n[1]*a[1]+n[2]*a[2])
        for k in range(3):
            v=F[f,k]; w=l*W[v]; q=Q[v]; q[0]+=w*n[0]*n[0];q[1]+=w*n[0]*n[1];q[2]+=w*n[0]*n[2];q[3]+=w*n[0]*d;q[4]+=w*n[1]*n[1];q[5]+=w*n[1]*n[2];q[6]+=w*n[1]*d;q[7]+=w*n[2]*n[2];q[8]+=w*n[2]*d;q[9]+=w*d*d
            r=w*reg; p=V[v]; q[0]+=r;q[4]+=r;q[7]+=r;q[3]-=r*p[0];q[6]-=r*p[1];q[8]-=r*p[2];q[9]+=r*(p[0]*p[0]+p[1]*p[1]+p[2]*p[2])
            i=3*f+k
            if head[v]<0: head[v]=i
            else: nxt[tail[v]]=i
            tail[v]=i
    def err(q,x,y,z): return q[0]*x*x+2*q[1]*x*y+2*q[2]*x*z+2*q[3]*x+q[4]*y*y+2*q[5]*y*z+2*q[6]*y+q[7]*z*z+2*q[8]*z+q[9]
    def best(u,v):
        q=Q[u]+Q[v]; a,b,c,d,e,f=q[0],q[1],q[2],q[4],q[5],q[7]; A0=d*f-e*e;A1=c*e-b*f;A2=b*e-c*d; D=a*A0+b*A1+c*A2; L=(V[u,0]-V[v,0])**2+(V[u,1]-V[v,1])**2+(V[u,2]-V[v,2])**2
        mx,my,mz=(V[u,0]+V[v,0])/2,(V[u,1]+V[v,1])/2,(V[u,2]+V[v,2])/2
        if abs(D)>1e-9*(a+d+f)**3+1e-300:
            x=-(A0*q[3]+A1*q[6]+A2*q[8])/D; y=-(A1*q[3]+(a*f-c*c)*q[6]+(b*c-a*e)*q[8])/D; z=-(A2*q[3]+(b*c-a*e)*q[6]+(a*d-b*b)*q[8])/D
            if (x-mx)**2+(y-my)**2+(z-mz)**2<L*2.25: return max(0.,err(q,x,y,z)),x,y,z
        k0=err(q,V[u,0],V[u,1],V[u,2]);k1=err(q,V[v,0],V[v,1],V[v,2]);k2=err(q,mx,my,mz)
        if k2<=k0 and k2<=k1: return max(0.,k2),mx,my,mz
        if k0<=k1: return max(0.,k0),V[u,0],V[u,1],V[u,2]
        return max(0.,k1),V[v,0],V[v,1],V[v,2]
    H=[(0.,0,0,0,0)]; H.pop()
    for f in range(nf):
        for k in range(3):
            u,v=F[f,k],F[f,(k+1)%3]
            if u<v: H.append((best(u,v)[0],u,v,0,0))
    heapq.heapify(H); cur=nf; lim=.3; tries=0
    while cur>target:
        if len(H)==0:                                    # stuck: requeue everything with a laxer flip test
            tries+=1; lim-=.12
            if tries>4: break
            for f in range(nf):
                if al[f]:
                    for k in range(3):
                        u,v=F[f,k],F[f,(k+1)%3]
                        if u<v: H.append((best(u,v)[0],u,v,ver[u],ver[v]))
            heapq.heapify(H)
        c,u,v,a_,b_=heapq.heappop(H)
        if ver[u]!=a_ or ver[v]!=b_: continue
        _,x,y,z=best(u,v); st+=1; ok=True; com=0; i=head[u]
        while i>=0:                                      # link condition: exactly two shared neighbours
            f=i//3
            if al[f]:
                for k in range(3): mark[F[f,k]]=st
            i=nxt[i]
        i=head[v]; m=0
        while i>=0 and m<4000:
            f=i//3
            if al[f]:
                for k in range(3):
                    t=F[f,k]
                    if t!=u and t!=v and mark[t]==st: mark[t]=-1; com+=1
            i=nxt[i]
        if com!=2: continue
        for w in (u,v):                                  # no flipped faces
            i=head[w]
            while i>=0 and ok:
                f=i//3
                if al[f]:
                    A_,B_,C_=F[f,0],F[f,1],F[f,2]
                    if not ((A_==u or B_==u or C_==u) and (A_==v or B_==v or C_==v)):
                        P=np.zeros((3,3)); O=np.zeros((3,3))
                        for k in range(3):
                            t=F[f,k]; O[k]=V[t]
                            if t==w: P[k,0]=x;P[k,1]=y;P[k,2]=z
                            else: P[k]=V[t]
                        e1=P[1]-P[0];e2=P[2]-P[0];g1=O[1]-O[0];g2=O[2]-O[0]; n0=e1[1]*e2[2]-e1[2]*e2[1];n1=e1[2]*e2[0]-e1[0]*e2[2];n2=e1[0]*e2[1]-e1[1]*e2[0]; m0=g1[1]*g2[2]-g1[2]*g2[1];m1=g1[2]*g2[0]-g1[0]*g2[2];m2=g1[0]*g2[1]-g1[1]*g2[0]
                        ln=math.sqrt(n0*n0+n1*n1+n2*n2); lm=math.sqrt(m0*m0+m1*m1+m2*m2)
                        e3=P[2]-P[1]; g3=O[2]-O[1]; lg=max(e1[0]**2+e1[1]**2+e1[2]**2,e2[0]**2+e2[1]**2+e2[2]**2,e3[0]**2+e3[1]**2+e3[2]**2); lo=max(g1[0]**2+g1[1]**2+g1[2]**2,g2[0]**2+g2[1]**2+g2[2]**2,g3[0]**2+g3[1]**2+g3[2]**2); so=lm/(lo+1e-30); sn=ln/(lg+1e-30)
                        if so>.03 and n0*m0+n1*m1+n2*m2<lim*ln*lm: ok=False
                        if sn<.03 and sn<so*.999: ok=False
                i=nxt[i]
        if not ok: continue
        V[u,0]=x;V[u,1]=y;V[u,2]=z; Q[u]+=Q[v]; ver[u]+=1; ver[v]=-1; i=head[v]
        while i>=0:
            f=i//3
            if al[f]:
                if F[f,0]==u or F[f,1]==u or F[f,2]==u: al[f]=False; cur-=1
                else: F[f,i%3]=u
            i=nxt[i]
        nxt[tail[u]]=head[v]; tail[u]=tail[v]; st+=1; i=head[u]; pr=-1
        while i>=0:
            f=i//3; j=nxt[i]
            if al[f]:
                for k in range(3):
                    t=F[f,k]
                    if t!=u and mark[t]!=st:
                        mark[t]=st; a,b=(u,t) if u<t else (t,u); heapq.heappush(H,(best(a,b)[0],a,b,ver[a],ver[b]))
                pr=i
            else:
                if pr>=0: nxt[pr]=j
                else: head[u]=j
                if j<0: tail[u]=pr
            i=j
    return V,F[al]
@lru_cache(1)
def _qem(): return _njit(_qem_py)
def decimate(V,F,tris,weight=None,reg=2e-3):
    """V[n,3],F[m,3] closed mesh -> about `tris` faces. weight(V)->importance (1 = normal, 4 = twice the density)"""
    if len(F)<=tris: return V,F
    q=_qem(); W=np.ones(len(V)) if weight is None else np.asarray(weight(V),float)
    if q is None:
        import fast_simplification as fs; return fs.simplify((V*500).astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=7)[0]/500,fs.simplify((V*500).astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=7)[1]
    return q(V.astype(np.float64).copy(),F.astype(np.int64).copy(),W,int(tris),reg)
def carve(mat,sdf,lo,hi,res=.02,tris=1200,slack=1.4,uv=True,weight=None):
    """like holelib.sculpt but only evaluates blocks near the surface (affords a 3x finer grid) and decimates carefully"""
    from skimage.measure import marching_cubes
    B=6; lo=A(lo,float)-res*2.137; hi=A(hi,float)+res*2; nb=np.ceil((hi-lo)/(res*B)).astype(int)+1
    I=np.stack(np.meshgrid(*[np.arange(k) for k in nb],indexing='ij'),-1).reshape(-1,3)
    c=sdf(lo+(I*B+(B-1)/2)*res); keep=np.where(np.abs(c)<B*res*.87*slack)[0]
    O=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).reshape(-1,3)
    D=np.repeat(c[:,None],B**3,1)
    for k in np.array_split(keep,max(1,len(keep)//600)):
        if len(k): D[k]=sdf((lo+(I[k][:,None]*B+O[None])*res).reshape(-1,3)).reshape(len(k),-1)
    D=D.reshape(*nb,B,B,B).transpose(0,3,1,4,2,5).reshape(*(nb*B)); D=np.where(np.abs(D)<res*.12,np.where(D<0,-res*.12,res*.12),D)   # no needle triangles from the marching cubes
    for ax in range(3):                                   # close the mesh at the box so that decimation stays manifold
        ix=[slice(None)]*3
        for e in (0,-1): ix[ax]=e; D[tuple(ix)]=np.maximum(D[tuple(ix)],res*.5)
    V,F,_,_=marching_cubes(D,0,spacing=(res,)*3); V=V.astype(float)+lo; a=V[F]
    if np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()<0: F=F[:,::-1]
    F=_big_parts(V,F); V,F=decimate(V,F,tris,weight)
    m=tidy(Mesh().add(mat,V,F,np.zeros((len(V),2)))); return m.boxuv() if uv else m
def _big_parts(V,F,frac=.01):
    """drop floating crumbs"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),len(V))),directed=False); c=np.bincount(l[F[:,0]],minlength=n); return F[c[l[F[:,0]]]>=len(F)*frac]
def tidy(m,eps=.0006):
    """collapse hair-thin edges and drop dead faces (they crash Blender's normal import)"""
    o=Mesh()
    for k,(v,f,u) in m.parts.items():
        pid=np.unique(np.round(v*1e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); first=np.zeros(pid.max()+1,int); first[pid]=np.arange(len(v)); P=v[first].copy(); g=np.arange(len(P)); fp=pid[f]
        for _ in range(4):
            gf=g[fp]; e=np.vstack([gf[:,[0,1]],gf[:,[1,2]],gf[:,[2,0]]]); l=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1); e=np.sort(e[(l<eps)&(e[:,0]!=e[:,1])],1)
            if not len(e): break
            r=np.arange(len(P)); r[e[:,1]]=e[:,0]; g=r[r[g]]
        gf=g[fp]; ok=(gf[:,0]!=gf[:,1])&(gf[:,1]!=gf[:,2])&(gf[:,0]!=gf[:,2]); v2=P[g[pid]]; T=v2[f]; ok&=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>2e-8
        o.add(k,v2,f[ok],u)
    return o
def _noise_py(p,P,G,out):
    for n in range(len(p)):
        a,b,c=math.floor(p[n,0]),math.floor(p[n,1]),math.floor(p[n,2]); x=p[n,0]-a;y=p[n,1]-b;z=p[n,2]-c; x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z); a=int(a)&255;b=int(b)&255;c=int(c)&255; r=0.
        for i in range(2):
            u=x if i else 1-x; pi=P[(a+i)&255]
            for j in range(2):
                v=y if j else 1-y; pj=P[pi+((b+j)&255)]; r+=u*v*((1-z)*G[P[pj+c]]+z*G[P[pj+((c+1)&255)]])
        out[n]=r
    return out
@lru_cache(1)
def _noise(): return _njit(_noise_py)
from holelib import mesh as _M
def noise3(p):
    """same field as holelib.noise3, compiled"""
    f=_noise(); return _M.noise3(p) if f is None else f(np.ascontiguousarray(p,float),_M._P,_M._G,np.empty(len(p)))
def fbm(p,oct=4,gain=.5,lac=2.03):
    p=np.asarray(p,float); a=1;s=0;t=0
    for o in range(oct): s=s+a*noise3(p+o*19.1); t+=a; a*=gain; p=p*lac
    return s/t
def leg_sdf(p,H,K,An,toe,boot=True,r=1.):
    """thigh, knee, calf, boot. toe = foot direction (x,z)"""
    H,K,An=[A(q,float) for q in (H,K,An)]; t=A([toe[0],0,toe[1]],float); t/=np.linalg.norm(t); bk=-t*.022
    d=smin(cap(p,H,K,.088*r,.056*r),ell(p,K+t*.018,(.050*r,.058*r,.050*r)),.03); d=smin(d,chain(p,[K,K*.62+An*.38+bk,K*.2+An*.8,An],A([.050,.058,.040,.040])*r,.02),.025)
    f=chain(p,[An+[0,-.03,0]-t*.035,An+t*.07+[0,-.052,0],An+t*.165+[0,-.066,0]],[.040,.040,.028],.03); d=smin(d,f,.03)
    if boot:
        u=(K-An)/np.linalg.norm(K-An); al=(p-An)@u; L=np.linalg.norm(K-An); d=np.minimum(d,smax(cap(p,An,K,.052*r,.074*r),np.abs(al-L*.78)-.028,.01)); d=np.where(al<L*.78,d-.008+.004*fold(al*110+3*noise3(p*9)),d); d=np.minimum(d,smax(f-.010,p[:,1]-An[1]+.075,.004))
    return smax(d,-p[:,1]+An[1]-.095,.004)
def U(k,*ds):
    d=ds[0]
    for e in ds[1:]: d=smin(d,e,k)
    return d
def cut(d,*ds,k=.01):
    for e in ds: d=smax(d,-e,k)
    return d
def step(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fold(ph,sharp=.68): return np.abs(np.sin(ph*.5))**sharp          # round ridges, tight valleys: carved cloth, hair, bark. 0..1
def sym(p): return np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1)
def cap(p,a,b,r1,r2=None): return sd_capsule(p,a,b,r1,r2)
def ell(p,c,r): return sd_ellipsoid(p,c,r)
def chain(p,pts,rs,k=.01):
    """soft chain of tapered capsules"""
    rs=np.broadcast_to(rs,(len(pts),)); return U(k,*[cap(p,pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)])
def sd_tri(p,a,b,c):
    a,b,c=[A(q,float) for q in (a,b,c)]; ba,cb,ac=b-a,c-b,a-c; pa,pb,pc=p-a,p-b,p-c; n=np.cross(ba,ac)
    ins=(np.sign(pa@np.cross(ba,n))+np.sign(pb@np.cross(cb,n))+np.sign(pc@np.cross(ac,n)))<2
    e=lambda q,s:np.sum((s*np.clip(q@s/(s@s),0,1)[:,None]-q)**2,1)
    return np.sqrt(np.where(ins,np.minimum(np.minimum(e(pa,ba),e(pb,cb)),e(pc,ac)),(pa@n)**2/(n@n)))
def ik(S,W,l1,l2,pole):
    """two-bone limb: elbow position for shoulder S and wrist W"""
    S,W,pole=A(S,float),A(W,float),A(pole,float); d=W-S; D=np.linalg.norm(d); u=d/D; L=min(D,(l1+l2)*.998); a=(l1*l1-l2*l2+L*L)/(2*L)
    q=pole-u*(pole@u); q/=np.linalg.norm(q)+1e-9; return S+u*a+q*math.sqrt(max(0,l1*l1-a*a)), S+u*L
def frame(f,n):
    """rotation whose Y axis is f and Z axis is (about) n"""
    f=A(f,float); f/=np.linalg.norm(f); n=A(n,float); n=n-f*(n@f); n/=np.linalg.norm(n); return np.stack([np.cross(f,n),f,n],1)
def paint(m,src,dst,test):
    """hand the faces whose centre passes test(centre[n,3],normal[n,3]) over to another material"""
    o=Mesh()
    for k,(v,f,u) in m.parts.items():
        if k!=src: o.add(k,v,f,u); continue
        T=v[f]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; q=test(T.mean(1),n)
        o.add(src,v,f[~q],u); o.add(dst,v,f[q],u)
    return o.boxuv()
def worn(p,amt=.004,fr=9.,seed=0): return amt*fbm(p*fr+seed*3.7,3)
def chip(d,p,c,r,seed=0,k=.008):
    """break a lump off"""
    return smax(d,-(np.linalg.norm(p-A(c,float),axis=1)-r*(1+.55*fbm(p*(1.6/r)+seed*5.1,3))),k)

# ------------------------------------------------------------------ disk cache: a sculpt is carved once, later builds load it in milliseconds
def _source(fn,seen):
    """source text of fn and of everything from tools/props that it uses"""
    import inspect,types
    fn=inspect.unwrap(fn)
    if id(fn) in seen: return ''
    seen.add(id(fn)); out=[inspect.getsource(fn)]
    def names(c):
        r=set(c.co_names)
        for k in c.co_consts:
            if isinstance(k,types.CodeType): r|=names(k)
        return r
    g=fn.__globals__
    for n in sorted(names(fn.__code__)):
        o=g.get(n)
        if o is None: continue
        if callable(o) and str(getattr(inspect.unwrap(o),'__module__','')).startswith(('props','holelib.mesh')):
            try: out.append(_source(o,seen))
            except (TypeError,AttributeError,OSError): pass
        elif isinstance(o,(dict,list,tuple,str,int,float)): out.append(repr(o))
    return ''.join(out)
def kept(fn):
    """like lru_cache, plus a copy in build/sculpt/ that is valid as long as the code behind it does not change. Returns a fresh Mesh each time"""
    import functools,hashlib,os,inspect
    from holelib.mesh import ROOT
    mem={}; h=[]; sig=inspect.signature(fn)
    @functools.wraps(fn)
    def f(*a,**k):
        b=sig.bind(*a,**k); b.apply_defaults(); key=repr(sorted(b.arguments.items()))
        if key not in mem:
            if not h:
                from holelib.mesh import _mats; h.append(_source(fn,set())+repr(sorted((k,v.get('tile')) for k,v in _mats().items())))
            d=os.path.join(ROOT,'build','sculpt'); p=os.path.join(d,fn.__name__+'_'+hashlib.md5((h[0]+key).encode()).hexdigest()[:16]+'.npz'); m=None
            if os.path.exists(p):
                try:
                    z=np.load(p); m=Mesh(); [m.add(str(n),z['v'+str(i)],z['f'+str(i)],z['u'+str(i)]) for i,n in enumerate(z['names'])]
                except Exception: m=None
            if m is None:
                m=fn(*a,**k); os.makedirs(d,exist_ok=True); z={'names':np.array(list(m.parts))}
                for i,(v,f_,u) in enumerate(m.parts.values()): z['v'+str(i)]=np.asarray(v,np.float32); z['f'+str(i)]=np.asarray(f_,np.int32); z['u'+str(i)]=np.asarray(u,np.float32)
                t=p+'.%d.npz'%os.getpid(); np.savez(t,**z); os.replace(t,p)
            mem[key]=m
        return mem[key].copy()
    return f
