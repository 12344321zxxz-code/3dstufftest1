"""Roots: gnarled limbs, arches, ladders, barriers and helpers that crawl over the REAL generated shell.
Also holds the organic toolkit (Bag, limb, ribbon, hang_card, sample_surface, rays) shared by plants/rocks/forest."""
from holelib import *
import holelib.world as _W
from shapely.geometry import Point as _Pt

# ================================================================== organic toolkit
class Bag:
    """collect many small meshes, merge once (fast)"""
    def __init__(s): s.p={}
    def add(s,*ms):
        for m in ms:
            if isinstance(m,(list,tuple)): s.add(*m); continue
            for k,(v,f,u) in m.parts.items(): s.p.setdefault(k,[]).append((v,f,u))
        return s
    def mesh(s):
        m=Mesh()
        for k,L in s.p.items():
            o=np.cumsum([0]+[len(v) for v,_,_ in L[:-1]]); m.parts[k]=(np.vstack([v for v,_,_ in L]),np.vstack([f+q for (_,f,_),q in zip(L,o)]),np.vstack([u for _,_,u in L]))
        return m
def _unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def frames(P,up=None):
    """tangent, normal, binormal by parallel transport"""
    P=np.asarray(P,float); T=_unit(np.gradient(P,axis=0)); N=np.zeros_like(P); a=np.array([0,1.,0]) if abs(T[0,1])<.9 else np.array([1.,0,0])
    if up is not None: a=np.asarray(up,float)
    N[0]=_unit(np.cross(T[0],a)+1e-9)
    for i in range(1,len(P)):
        q=N[i-1]-T[i]*(N[i-1]@T[i]); l=np.linalg.norm(q); N[i]=q/l if l>1e-6 else N[i-1]
    return T,N,np.cross(T,N)
def limb(mat,path,r,seg=7,seed=0,lobe=.16,knot=.28,twist=1.6,flat=1.0,point=False,cap=True,vscale=1.0):
    """a tube that looks GROWN: fluted, knotted, twisting. r = number or per-point list. point=True ends in a sharp tip.
    UVs are mirrored round the back, so there is never a seam and the bark keeps its scale."""
    P=np.asarray(path,float); n=len(P); r=np.full(n,float(r)) if np.ndim(r)==0 else np.asarray(r,float).copy()
    if point: r[-1]=0
    T,N,B=frames(P); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); th=np.linspace(0,2*math.pi,seg+1); C,S=np.cos(th),np.sin(th); rm=max(r.max(),1e-4); t=tile(mat)
    A=th[None]+0*L[:,None]; q=L[:,None]/max(rm*9,1e-3); ph=seed*2.399
    d=1+lobe*(.65*np.cos(2*A+twist*q*2+ph)+.35*np.cos(3*A-twist*q*3+ph*1.7))
    if knot:
        p3=np.stack([np.broadcast_to(C[None],A.shape)*.9+seed*3.17,np.broadcast_to(S[None],A.shape)*.9+seed*1.3,np.broadcast_to(L[:,None]/(rm*3.2),A.shape)],-1).reshape(-1,3); d=d+knot*noise3(p3).reshape(A.shape)
    R=r[:,None]*d
    V=(P[:,None]+R[...,None]*(N[:,None]*C[None,:,None]+B[:,None]*S[None,:,None]*flat)).reshape(-1,3)
    up=(seg+1)//2; J=np.arange(seg+1); U=np.where(J<=up,J/up,1-(J-up)/max(seg-up,1))*max(math.pi*rm/t,.12); UV=np.stack([np.repeat(U[None],n,0),np.repeat(L[:,None]/t*vscale,seg+1,1)],-1).reshape(-1,2)
    w=seg+1; i,j=np.meshgrid(np.arange(n-1),np.arange(seg),indexing='ij'); a=(i*w+j).ravel(); b=a+1; c=a+w+1; e=a+w
    F=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,e],1)]);
    if r[-1]<1e-6: F=F[~((F[:,1]>=(n-1)*w)&(F[:,2]>=(n-1)*w))]
    m=Mesh().add(mat,V,F,UV)
    if cap:
        for e,sg in ((0,-1),(n-1,1)):
            if r[e]<.003: continue
            ring=V[e*w:e*w+seg]; f=np.array([[0,1+j,1+(j+1)%seg] for j in range(seg)]); f=f[:,::-1] if sg<0 else f
            m.add(mat,np.vstack([ring.mean(0),ring]),f,np.vstack([[0,0],np.stack([C[:seg],S[:seg]],1)*r[e]/t]))
    return m
def taper(r0,r1,n,p=1.0): return r1+(r0-r1)*(1-np.linspace(0,1,n))**p
def wander(p0,d,L,n=10,amp=.25,seed=0,up=0.0,freq=1.5):
    """gnarled path from p0 in direction d, length L. amp = sideways wiggle as fraction, up = tendency to rise(+)/sag(-)"""
    r=np.random.default_rng(seed); d=_unit(np.asarray(d,float)); P=[np.asarray(p0,float)]; s=L/(n-1); o=r.uniform(0,99,3)
    for i in range(n-1):
        q=np.array([[i*freq/n*4+o[0],o[1],o[2]]]); w=np.array([noise3(q)[0],noise3(q+31)[0],noise3(q+77)[0]])*1.5; dd=_unit(d+amp*2.2*w+np.array([0,up*(i/n),0])); d=_unit(d*.75+dd*.5) if amp else d; P.append(P[-1]+dd*s)
    return np.array(P)
def ribbon(mat,path,width,side,v=(0,1),u=(0,1),fold=0.,metres=False,both=False,cross=None):
    """bent strip along a path (leaf, frond, hanging card). side = width direction (vector or per point). v = texture v from path start to end.
    fold>0 = V-shaped cross-section (3 columns). metres=True: tile UVs. both=True adds real back faces (for opaque materials)."""
    P=np.asarray(path,float); n=len(P); w=np.broadcast_to(np.asarray(width,float),(n,)); T=_unit(np.gradient(P,axis=0)); S_=np.broadcast_to(np.asarray(side,float),(n,3)); S_=_unit(S_-T*(S_*T).sum(1,keepdims=True)); N=np.cross(S_,T)
    c=[-.5,0,.5] if fold else [-.5,.5]; k=len(c); V=np.stack([P+S_*(w*x)[:,None]+N*(fold*w*abs(x)*2)[:,None] for x in c],1).reshape(-1,3); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); t=tile(mat)
    if metres: UV=np.stack([np.stack([w*x/t for x in c],1),np.repeat(L[:,None]/t,k,1)],-1).reshape(-1,2)
    else: UV=np.stack([np.repeat(np.array([[u[0]+(u[1]-u[0])*(x+.5) for x in c]]),n,0),np.repeat((v[0]+(v[1]-v[0])*L/max(L[-1],1e-9))[:,None],k,1)],-1).reshape(-1,2)
    F=[]
    for i in range(n-1):
        for j in range(k-1): a=i*k+j; F+=[[a,a+1,a+k+1],[a,a+k+1,a+k]]
    F=np.array(F); m=Mesh().add(mat,V,F,UV)
    if both: m.add(mat,V-np.repeat(N,k,0)*.0008,F[:,::-1],UV)
    return m
def hang_card(mat,p,w,h,yaw=0,lean=.12,seed=0,n=3,fold=.12):
    """card hanging from p (picture top at p), gently curved. yaw deg = way it faces"""
    r=np.random.default_rng(seed); a=math.radians(yaw); f=np.array([math.sin(a),0,math.cos(a)]); s=np.array([math.cos(a),0,-math.sin(a)]); t=np.linspace(0,1,n); b=lean*h*r.uniform(.4,1.2)
    P=np.asarray(p,float)+f*(b*np.sin(t*2.2+r.uniform(-.4,.4)))[:,None]+s*(r.uniform(-.1,.1)*h*t**2)[:,None]-np.array([0,h,0])*t[:,None]
    fl=r.random()<.5; return ribbon(mat,P[::-1],w,s,v=(0,1),u=(1,0) if fl else (0,1),fold=fold*r.choice([-1,1]))
def grow_card(mat,p,w,h,yaw=0,lean=.3,seed=0,n=4,fold=.12,rise=1.0,v=(0,1)):
    """card growing out of p (picture bottom at p), arching over in direction yaw. rise 1 = upright, 0 = lies out sideways"""
    r=np.random.default_rng(seed); a=math.radians(yaw); f=np.array([math.sin(a),0,math.cos(a)]); s=np.array([math.cos(a),0,-math.sin(a)]); e0=math.asin(min(1,max(-1,rise))); ang=e0-lean*2.2*np.linspace(0,1,n)**1.2; ds=h/(n-1); P=[np.asarray(p,float)]
    for q in ang[:-1]+np.diff(ang)/2: P.append(P[-1]+(f*math.cos(q)+np.array([0,math.sin(q),0]))*ds)
    return ribbon(mat,np.array(P),w,s,v=v,u=(1,0) if r.random()<.5 else (0,1),fold=fold)
ROOT_CARDS=('roots_hang_1','roots_hang_2','roots_hang_3')
ASPECT={'ivy_black':1,'ivy_black_thorn':1,'leaf_black_big':.75,'fern_black':1,'palm_black':1,'grass_black':1.333,'frond_black':.5,'vine_strip':.25,'roots_hang_1':.5,'roots_hang_2':.5,'roots_hang_3':.5,'roots_flat':1,'moss_hang':.5,'moss_hang_glow':.5,'algae_hang':.5,'riverweed':.5,'grass_tuft':1.333,'fern':1,'ivy_green':1,'leaf_branch_oak':1,'leaf_branch_autumn':1,'wildflowers':1,'mushrooms_card':1.5,'bush_card':1.143,'tree_far':.5}

# ------------------------------------------------------------------ real surfaces
def rays(o,d,maxd=60.):
    """batch raycast on the shell -> hit(bool), points, normals(facing the ray), dist"""
    sc=_W._scene(); o=np.asarray(o,float).reshape(-1,3); d=_unit(np.asarray(d,float).reshape(-1,3)); n=len(o); hit=np.zeros(n,bool); P=o.copy(); N=-d.copy(); D=np.full(n,np.inf)
    if n==0: return hit,P,N,D
    loc,ir,it=sc.ray.intersects_location(o,d,multiple_hits=False)
    if len(loc): D[ir]=np.linalg.norm(loc-o[ir],axis=1); P[ir]=loc; nn=sc.face_normals[it]; nn=np.where((nn*d[ir]).sum(1,keepdims=True)>0,-nn,nn); N[ir]=nn; hit[ir]=True
    hit&=D<=maxd; return hit,P,N,D
@lru_cache(None)
def _areatris(area):
    T=[];N=[]
    for mat,v,f,u in _W.shell()[area]:
        t=np.asarray(v)[f]; T.append(t)
    T=np.vstack(T); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); k=a>1e-9; T=T[k];n=n[k]/a[k][:,None];a=a[k]/2
    key=np.round(T.reshape(-1,3)*500).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); vn=np.zeros((inv.max()+1,3)); np.add.at(vn,inv,np.repeat(n*a[:,None],3,0)); vn=_unit(vn)[inv].reshape(-1,3,3)
    return T,n,a,vn
def _edge_dist(area,X,Z):
    b=AREAS[area]['W'].boundary; import shapely; return shapely.distance(b,shapely.points(np.asarray(X),np.asarray(Z)))
def sample_surface(area,n,where='wall',seed=0,mind=0.,ymin=None,ymax=None,away=(),box=None):
    """n points spread evenly over the real surface of an area. where: 'wall'|'ceil'|'floor'|'any' or combos 'wall|ceil'.
    ymin/ymax = height above the area's floor level. away=[(x,z,r)] to keep clear, box=(x0,z0,x1,z1) to stay inside. -> points[n,3], normals[n,3]"""
    T,fn,ar,vn=_areatris(area); r=np.random.default_rng(seed*7919+_W.hash_(area)); w=where.split('|'); k=np.zeros(len(T),bool); cy=T[:,:,1].mean(1); y0=AREAS[area]['y']
    if 'wall' in w: k|=np.abs(fn[:,1])<.6
    if 'ceil' in w: k|=fn[:,1]<-.5
    if 'floor' in w: k|=fn[:,1]>.6
    if 'any' in w: k[:]=True
    if ymin is not None: k&=cy>y0+ymin
    if ymax is not None: k&=cy<y0+ymax
    if box is not None: c=T.mean(1); k&=(c[:,0]>box[0])&(c[:,0]<box[2])&(c[:,2]>box[1])&(c[:,2]<box[3])
    ids=np.where(k)[0]
    if len(ids)==0: return np.zeros((0,3)),np.zeros((0,3))
    m=n*(8 if mind or len(away) else 1); i=r.choice(ids,m,p=ar[ids]/ar[ids].sum()); a,b=r.random((2,m)); s=a+b>1; a[s],b[s]=1-a[s],1-b[s]; c=np.stack([1-a-b,a,b],1)[:,:,None]; P=(T[i]*c).sum(1); N=_unit((vn[i]*c).sum(1)*.6+fn[i]*.6)
    for x,z,q in away: k=(P[:,0]-x)**2+(P[:,2]-z)**2>q*q; P,N=P[k],N[k]
    if mind:
        out=[]
        for j in range(len(P)):
            if len(out)>=n: break
            if not out or ((P[out]-P[j])**2).sum(1).min()>mind*mind: out.append(j)
        P,N=P[out],N[out]
    return P[:n],N[:n]
def _tang(N,d):
    """d projected into the surface plane"""
    N=np.asarray(N,float); d=np.broadcast_to(np.asarray(d,float),N.shape); t=d-N*(d*N).sum(-1,keepdims=True); bad=np.linalg.norm(t,axis=-1)<.05; alt=np.cross(N,np.array([1.,.3,.2])); t=np.where(bad[...,None],alt,t); return _unit(t)
def crawl(P,N,D,L,step=.13,seed=0,wiggle=.5,area=None,bias=None):
    """march m curves along the shell at once. P,N,D [m,3]; L [m] lengths. -> list of (points,normals)"""
    r=np.random.default_rng(seed); P=np.array(P,float);N=np.array(N,float);D=_tang(N,D); m=len(P); L=np.broadcast_to(L,(m,)); out=[[(P[i].copy(),N[i].copy())] for i in range(m)]; live=np.ones(m,bool); o=r.uniform(0,500,m); W=AREAS[area]['W'].buffer(.3) if area else None
    for k in range(int(L.max()/step) if m else 0):
        live&=(k+1)*step<=L; i=np.where(live)[0]
        if len(i)==0: break
        s=k*step; q=np.stack([np.full(len(i),s*1.9),o[i],o[i]*.7],1); tw=wiggle*1.7*noise3(q)+wiggle*.7*noise3(q*2.7+50); p,nn,d=P[i],N[i],D[i]; b=np.cross(nn,d); d2=_unit(d*np.cos(tw)[:,None]+b*np.sin(tw)[:,None]+(np.asarray(bias)*.1 if bias is not None else 0)); d2=_tang(nn,d2)
        o1=p+nn*.16; h,hp,hn,hd=rays(o1,d2,step*1.25)         # inner corner
        o2=o1+d2*step; h2,p2,n2,_=rays(o2,-nn,.46)             # normal case
        o3=o2-nn*.34; h3,p3,n3,_=rays(o3,-d2,.5)               # outer corner
        np_=np.where(h[:,None],hp,np.where(h2[:,None],p2,p3)); nn_=np.where(h[:,None],hn,np.where(h2[:,None],n2,n3)); ok=h|h2|h3
        # outer corner only valid if the ray start is in the open
        for j,ii in enumerate(i):
            if not ok[j] or np.linalg.norm(np_[j]-p[j])>step*3.2 or (W is not None and not W.contains(_Pt(np_[j,0],np_[j,2]))): live[ii]=False; continue
            nv=_unit(nn[j]*.45+nn_[j]*.75); dd=d2[j]+ (nn[j]*.8 if h[j] else -nn[j]*.8 if not h2[j] else 0); P[ii]=np_[j]; N[ii]=nv; D[ii]=_tang(nv[None],dd[None])[0]; out[ii].append((np_[j].copy(),nv))
    return [(np.array([a for a,_ in c]),np.array([b for _,b in c])) for c in out]
def _smooth(A,k=1):
    A=A.copy()
    for _ in range(k): A[1:-1]=A[:-2]*.25+A[1:-1]*.5+A[2:]*.25
    return A
def surface_limb(mat,P,N,r0,r1,seg=5,seed=0,sink=.35,**kw):
    """a root half-buried in the surface along a crawled path; both ends dive into the wall"""
    n=len(P)
    if n<4: return Mesh()
    r=taper(r0,r1,n,.8); r=r*(1+.22*np.sin(np.arange(n)*1.7+seed)); off=r*sink; off[0]=-r0*.9; off[-1]=-r1; Q=_smooth(P,1)+_smooth(N,1)*off[:,None]; return limb(mat,Q,r,seg,seed,cap=False,**kw)
def roots_on_walls(z,area,n,seed=0,r=(.02,.07),where='wall|ceil',length=(1.2,4.2),mat='root_bark',down=.5,side=True,tendrils=True,away=(),box=None,ymin=.15,wiggle=.55,drift=.35):
    """n roots crawl over the actual walls/ceiling of `area`, with rootlets and thin hanging tendrils; put into z as ONE static mesh. Returns the mesh."""
    g=np.random.default_rng(seed*31+_W.hash_(area)); P,N=sample_surface(area,n,where,seed,mind=.22,ymin=ymin,away=away,box=box); m=len(P)
    if m==0: return Mesh()
    vert=g.random(m)<down; D=np.where(vert[:,None],np.array([0,-1.,0])+g.normal(0,drift,(m,3)),g.normal(0,1,(m,3))*[1,.25,1]); q=g.random(m)**2.2; R0=r[0]+(r[1]-r[0])*q; L=g.uniform(*length,m)*(.55+.6*q); bag=Bag(); kids=[]
    for i,(p,nn) in enumerate(crawl(P,N,D,L,.14,seed,wiggle,area,[0,-3.,0] if wiggle<.2 else None)):
        if len(p)<5: continue
        bag.add(surface_limb(mat,p,nn,R0[i],R0[i]*.28,6 if R0[i]>.045 else 5,seed+i))
        if side and R0[i]>r[0]*1.25:
            for k in range(g.integers(1,4)): j=g.integers(1,len(p)-2); t=_unit(p[j+1]-p[j]); s=np.cross(nn[j],t)*g.choice([-1,1]); kids.append((p[j],nn[j],t*.7+s*g.uniform(.5,1.1),R0[i]*g.uniform(.3,.5)*(1-.5*j/len(p))))
        if tendrils:
            for j in range(1,len(p)-1):
                if g.random()<.10 and nn[j][1]<.2:
                    h=g.uniform(.12,.5); lim=_drop(area,p[j]); h=min(h,lim)
                    if h>.08: bag.add(limb(mat,wander(p[j],[g.normal(0,.2),-1,g.normal(0,.2)]+nn[j]*.35,h,5,.3,seed*50+i*9+j),taper(max(.004,R0[i]*.16),.002,5),3,cap=False,lobe=0,knot=0))
    if kids:
        for i,(p,nn) in enumerate(crawl([k[0] for k in kids],[k[1] for k in kids],[k[2] for k in kids],g.uniform(.4,1.5,len(kids)),.14,seed+5,.8,area)):
            if len(p)>=4: bag.add(surface_limb(mat,p,nn,max(.008,kids[i][3]),.004,4,seed+300+i,sink=.2))
    M=bag.mesh();
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M
def _drop(area,p,clear=1.8,edge=.38):
    """how far something may hang down from p without hitting the player's face"""
    fl=AREAS[area]['y'] if not AREAS[area].get('river') else -1.5
    if float(_edge_dist(area,[p[0]],[p[2]])[0])<edge: return max(0,p[1]-fl-.25)
    return max(0,p[1]-fl-clear)
def cards_on_surface(z,area,mat,n,size=(.35,.8),where='ceil',seed=0,mind=.25,away=(),box=None,tilt=.25,clear=1.8,ymin=None,ymax=None,hang=None,mats=None,flat=False):
    """cards on the real surface, properly oriented. mat may be a list. size=(min,max) height in m.
    ceil: hang straight down in curved clusters | wall: hang against the wall, bulging into the room (flat=True: lie on the wall, for roots_flat/cobwebs) | floor: grow upward, arching.
    hang=True/False overrides whether the picture hangs from its top or grows from its bottom. Never drops below `clear` m in the walkway."""
    ms=[mat] if isinstance(mat,str) else list(mat); g=np.random.default_rng(seed*17+_W.hash_(area)); P,N=sample_surface(area,n,where,seed+3,mind,ymin,ymax,away,box); bag=Bag()
    for i,(p,nn) in enumerate(zip(P,N)):
        k=ms[g.integers(len(ms))]; h=g.uniform(*size); a=ASPECT.get(k,1.); up=nn[1]>.55; hg=(not up) if hang is None else hang; yw=yaw_to(nn[0],nn[2]) if abs(nn[1])<.8 else g.uniform(0,360)
        if flat:
            t=_tang(nn[None],np.array([0,1.,0]) if abs(nn[1])<.8 else g.normal(0,1,3))[0]; s=np.cross(t,nn); w=h*a; e=.02; c=p+nn*e
            pts=[c-s*w/2-t*h/2,c+s*w/2-t*h/2,c+s*w/2+t*h/2,c-s*w/2+t*h/2]; o=np.array(pts)+nn*.25; ok,hp,hn,_=rays(o,np.repeat(-nn[None],4,0),.6); q=np.where(ok[:,None],hp+nn*e,pts); bag.add(quad(k,*q,2,2,uv='fit').map(lambda v:_hug(v,nn,e)))
        elif hg:
            h=min(h,_drop(area,p,clear)) if nn[1]<.55 else h
            if h<size[0]*.45: continue
            q=p-nn*.02; m=2 if nn[1]<-.5 else 1
            for j in range(m): bag.add(hang_card(k,q+[0,.03,0]+g.normal(0,.03,3)*[1,0,1]*(j>0),h*a*g.uniform(.85,1.2),h*(1-.2*j),yw+j*g.uniform(60,120)+g.normal(0,18),tilt,seed*99+i*3+j))
        else:
            for j in range(3): bag.add(grow_card(k,p-[0,.03,0]+g.normal(0,.04,3)*[1,0,1],h*a*g.uniform(.8,1.1),h*g.uniform(.8,1.1),g.uniform(0,40)+j*120,g.uniform(.12,.4),seed*99+i*3+j,rise=g.uniform(.8,.97)))
    M=bag.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M
def _hug(V,nn,e):
    ok,hp,hn,_=rays(V+nn*.25,np.repeat(-nn[None],len(V),0),.6); return np.where(ok[:,None],hp+nn*e,V)
def patch_on_surface(mat,p,n,r,seed=0,lump=.04,rings=5,sec=13,sq=1.0):
    """lumpy disc draped over the real surface around p; its rim sinks into the wall"""
    g=np.random.default_rng(seed); t=_tang(n[None],g.normal(0,1,3))[0]; b=np.cross(n,t); A=np.linspace(0,2*math.pi,sec,endpoint=False); rr=r*(1+.55*noise3(np.stack([np.cos(A)*1.3+seed*3.1,np.sin(A)*1.3,A*0+seed],1))); q=[(0,0)]; f=[0.]
    for k in range(1,rings+1):
        s=k/rings
        for a,x in zip(A+k*.25,rr): q.append((math.cos(a)*x*s,math.sin(a)*x*s*sq)); f.append(s)
    q=np.array(q); f=np.array(f); o=p+n*.3+t*q[:,:1]+b*q[:,1:]; ok,hp,hn,hd=rays(o,np.repeat(-n[None],len(o),0),.75)
    if ok.mean()<.7: return Mesh()
    hp=np.where(ok[:,None],hp,o-n*.3); fr=3.2/max(r,.12); d=lump*(1.25*(1-f**2)+1.15*noise3(hp*fr+seed*1.7)+.5*noise3(hp*fr*2.6+seed)-.22); d=np.where(f>.97,np.minimum(d,-.02),d); d=np.where(d<0,np.minimum(d*1.8,-.006),d); V=hp+np.where(ok[:,None],_unit(hn*.5+n),n)*d[:,None]; F=[[0,1+j,1+(j+1)%sec] for j in range(sec)]
    for k in range(rings-1):
        a0=1+k*sec;a1=a0+sec
        for j in range(sec): j2=(j+1)%sec; F+=[[a0+j,a1+j,a1+j2],[a0+j,a1+j2,a0+j2]]
    F=np.array(F); bad=~ok; F=F[~(bad[F].any(1))]; nrm=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (nrm@n).sum()<0: F=F[:,::-1]
    return Mesh().add(mat,V,F,q/tile(mat)+g.uniform(0,1,2))
def moss_patches(z,area,n,seed=0,glow=False,size=(.18,.6),where='wall|ceil|floor',mat=None,hang=True,away=(),box=None,lump=.045,ymax=None):
    """lumpy moss cushions that follow the real surface, with little fringes hanging from them. glow=True -> toxic green self-lit moss"""
    mt=mat or('moss_glow' if glow else 'moss'); g=np.random.default_rng(seed*13+_W.hash_(area)); P,N=sample_surface(area,n,where,seed+11,.3,away=away,box=box,ymax=ymax); bag=Bag()
    for i,(p,nn) in enumerate(zip(P,N)):
        s=g.uniform(*size)*g.uniform(.6,1.); bag.add(patch_on_surface(mt,p,nn,s,seed*50+i,lump*(.6+s),4 if s<.3 else 6,10 if s<.3 else 15,g.uniform(.6,1)))
        for k in range(g.integers(1,4)): a=g.uniform(0,6.28); t=_tang(nn[None],np.array([math.cos(a),math.sin(a)*.6,math.sin(a)]))[0]; o=p+t*s*g.uniform(.9,1.6); bag.add(patch_on_surface(mt,o,nn,s*g.uniform(.2,.42),seed*50+i*7+k,lump*.7,3,8))
        if hang and nn[1]<.25 and g.random()<.7:
            h=min(g.uniform(.15,.42),_drop(area,p));
            if h>.1: bag.add(hang_card('moss_hang_glow' if glow else 'moss_hang',p+nn*.02,h*.6,h,yaw_to(nn[0],nn[2]) if abs(nn[1])<.8 else g.uniform(0,360),.1,seed+i))
    M=bag.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M
def rib_profile(x,z_,y,yaw,n=22):
    """real cross-section of a tunnel at (x,z_): rays fan out in the plane across direction yaw. -> points, normals from floor-left over the top to floor-right"""
    a=math.radians(yaw); s=np.array([math.cos(a),0,-math.sin(a)]); th=np.linspace(-.35*math.pi/2,math.pi+.35*math.pi/2,n); d=np.cos(th)[:,None]*s+np.sin(th)[:,None]*np.array([0,1.,0]); o=np.repeat(np.array([[x,y+.95,z_]]),n,0); return rays(o,d,4)
def root_rib(area,x,z_,yaw,seed=0,k=4,r=.06,mat='root_bark'):
    """living rib: k roots that follow the tunnel's REAL walls and ceiling around the walker (yaw = walking direction)"""
    g=np.random.default_rng(seed); ok,P,N,D=rib_profile(x,z_,AREAS[area]['y'],yaw)
    if ok.mean()<.8 or np.median(D)>2.6: return Mesh()
    a=math.radians(yaw); f=np.array([math.sin(a),0,math.cos(a)]); P=P[ok];N=N[ok]; bag=Bag(); u=np.linspace(0,1,len(P))
    for i in range(k):
        rr=r*g.uniform(.55,1.25); w=np.interp(np.linspace(0,1,15),u,np.arange(len(P))); Q=np.stack([np.interp(w,np.arange(len(P)),P[:,c]) for c in range(3)],1); M=np.stack([np.interp(w,np.arange(len(P)),N[:,c]) for c in range(3)],1); s=np.linspace(0,1,15); ph=g.uniform(0,6.28); q=g.uniform(1,2.2); z0,z1=g.uniform(-.28,.28,2)
        A=f*(z0+(z1-z0)*s+.10*np.sin(ph+s*6.28*q))[:,None]; o=Q+A+M*.25; h,hp,hn,_=rays(o,-M,.7); Q=np.where(h[:,None],hp,Q+A); off=rr*(.25+.55*np.sin(ph*2+s*6.28*q)); Q=Q+M*off[:,None]; R=rr*(1+.25*np.sin(s*17+ph)); R[0]*=1.5;R[-1]*=1.5; bag.add(limb(mat,_smooth(Q,1),R,6,seed*9+i))
        for j in range(3): t=g.integers(3,12); bag.add(limb(mat,wander(Q[t],f*g.choice([-1,1])*.6+M[t]*-.1+np.array([0,-.5,0]),g.uniform(.2,.5),5,.4,seed*7+i*5+j),taper(rr*.35,.004,5),4,cap=False))
    return bag.mesh()
def tunnel_points(area,every=3.,seed=0):
    """(x,z,yaw) stations along the middle of a tunnel, yaw = direction of the tunnel"""
    import shapely; W=AREAS[area]['W']; x0,z0,x1,z1=W.bounds; X,Z=np.meshgrid(np.arange(x0,x1,.2),np.arange(z0,z1,.2)); X=X.ravel();Z=Z.ravel(); k=shapely.contains_xy(W,X,Z); X,Z=X[k],Z[k]; d=_edge_dist(area,X,Z); o=np.argsort(-d+np.random.default_rng(seed).uniform(0,.12,len(d))); out=[]; med=np.median(d)*1.15
    for i in o:
        if d[i]<med*.9: break
        if any((X[i]-a[0])**2+(Z[i]-a[1])**2<every**2 for a in out): continue
        best=0;by=0
        for y in range(0,180,10):
            c,s=math.sin(math.radians(y)),math.cos(math.radians(y)); L=LineString([(X[i]-c*9,Z[i]-s*9),(X[i]+c*9,Z[i]+s*9)]).intersection(W); L=[q for q in getattr(L,'geoms',[L]) if q.distance(Point(X[i],Z[i]))<.05]; l=sum(q.length for q in L)
            if l>best: best,by=l,y
        out.append((float(X[i]),float(Z[i]),float(by)))
    return out
def root_ribs(z,area,every=3.,seed=0,k=4,r=.06):
    """dress a whole tunnel with living ribs every `every` metres"""
    bag=Bag()
    for i,(x,zz,y) in enumerate(tunnel_points(area,every,seed)): bag.add(root_rib(area,x,zz,y,seed*40+i,k,r))
    M=bag.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M

# ================================================================== free-standing models
def root(path,r0=.08,r1=.012,seed=0,side=True,mat='root_bark',seg=7,n=None,tips=True):
    """gnarled tapering root along a few control points, with rootlets"""
    P=np.asarray(path,float); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=n or int(np.clip(L/(r0*1.7),6,26)); Q=spline(P,n); g=np.random.default_rng(seed)
    w=np.sin(np.linspace(0,math.pi,n))[:,None]; Q=Q+w*r0*.8*np.stack([noise3(Q/max(r0*7,.05)+seed*3+o) for o in (0,31,67)],1); R=taper(r0,r1,n,.85); bag=Bag().add(limb(mat,Q,R,seg,seed,cap=not tips,point=tips))
    if side:
        for k in range(int(g.integers(2,5)+L*1.2)):
            i=g.integers(1,n-1); T=_unit(Q[min(i+1,n-1)]-Q[i-1]); d=_unit(np.cross(T,g.normal(0,1,3)))*.9+T*.7; l=g.uniform(1.6,5)*R[i]+.06; q=R[i]*g.uniform(.25,.5); bag.add(limb(mat,wander(Q[i],d,l,6,.35,seed*31+k,up=-.5),taper(q,.003,6),4,seed+k,cap=False))
    return bag.mesh()
def root_bundle(length=1.6,n=5,r=.05,seed=0,mat='root_bark'):
    """n roots twisted together, lying along x, base on y=0"""
    g=np.random.default_rng(seed); bag=Bag(); m=14; s=np.linspace(0,1,m); R=r*(1+.55*math.sqrt(n))
    for i in range(n):
        ph=6.28*i/n+g.uniform(-.3,.3); q=r*g.uniform(.7,1.25); tw=g.uniform(3.5,6.5); spread=1+.9*np.abs(2*s-1)**4; rad=(R-r)*g.uniform(.6,1)*spread
        P=np.stack([(s-.5)*length*g.uniform(.94,1.05),R+rad*np.sin(ph+tw*s),rad*np.cos(ph+tw*s)],1); P[:,1]=np.maximum(P[:,1],q*.7); bag.add(limb(mat,P,q*(1-.25*s if i%2 else .75+.25*s),6,seed*7+i))
        for k in range(2): j=g.integers(1,m-1); bag.add(limb(mat,wander(P[j],g.normal(0,1,3)*[1,.5,1],g.uniform(.12,.35),5,.4,seed*5+i*3+k,up=-.6),taper(q*.35,.003,5),4,cap=False))
    return bag.mesh()
def root_drape(w=1.6,h=1.9,seed=0,mat='root_bark',cards=True):
    """relief of roots crawling down a wall patch (wall plane z=0, faces +z)"""
    g=np.random.default_rng(seed); bag=Bag()
    def run(x,y,dx,dy,r,L,lv,sd):
        n=max(5,int(L/.13)); s=np.linspace(0,1,n); a=math.atan2(dy,dx); P=[];p=np.array([x,y])
        for i in range(n): P.append([p[0],p[1],0]); a+=.55*noise3(np.array([[i*.6+sd*3.3,sd*1.7,lv]]))[0]; a=a*.93+(-math.pi/2)*.07; p=p+np.array([math.cos(a),math.sin(a)])*L/n; p[0]=np.clip(p[0],-w/2,w/2)
        P=np.array(P); P[:,1]=np.maximum(P[:,1],.0); R=taper(r,r*.25,n,.8); P[:,2]=R*.45+.02*(lv==0)+.015*np.sin(s*9+sd); P[0,2]=-r*.5; P[-1,2]=-r*.4; bag.add(limb(mat,P,R,6 if r>.035 else 4,sd,cap=False))
        if lv<2:
            for k in range(g.integers(2,4)): j=g.integers(1,n-2); run(P[j,0],P[j,1],g.choice([-1,1])*g.uniform(.4,1),-g.uniform(.3,1),R[j]*g.uniform(.4,.65),L*g.uniform(.3,.55),lv+1,sd*3+k+1)
    for i in range(max(3,int(w*3.2))): run((-.5+(i+g.uniform(.2,.8))/max(3,int(w*3.2)))*w,h*g.uniform(.88,1),g.normal(0,.4),-1,g.uniform(.025,.065),h*g.uniform(.6,1.05),0,seed*10+i)
    if cards:
        for i in range(int(3+w*2)): hh=g.uniform(.3,.7)*min(1,h/1.5); bag.add(hang_card(ROOT_CARDS[g.integers(3)],[g.uniform(-w/2,w/2)*.9,h*g.uniform(.55,.98),.03],hh*.5,hh,g.normal(0,14),.08,seed*7+i))
    return bag.mesh()
def root_hang(len=.9,seed=0,n=6,mat='root_bark',spread=.16):
    """hanging tuft of tendrils. NOTE base convention: attach point at the ORIGIN, hangs down to y=-len"""
    g=np.random.default_rng(seed); bag=Bag()
    for i in range(n): l=len*g.uniform(.45,1); q=g.uniform(.006,.016)*(1+len*.5); m=7; bag.add(limb(mat,wander([g.normal(0,spread*.5),.04,g.normal(0,spread*.5)],[g.normal(0,.22),-1,g.normal(0,.22)],l,m,.28,seed*13+i),taper(q,.002,m,.7),4,seed+i,cap=False))
    for i in range(3): l=len*g.uniform(.6,1); bag.add(hang_card(ROOT_CARDS[(seed+i)%3],[g.normal(0,spread*.3),.03,g.normal(0,spread*.3)],l*.5,l,i*60+g.uniform(0,30),.1,seed*5+i))
    return bag.mesh()
def _arch_core(w,h,R,n):
    """inverted-U path around an opening w x h, offset R outward, from left foot to right foot"""
    a=w/2+R; t=np.linspace(0,1,n); leg=max(h-a,.1)*.98+0; arc=math.pi*(a+(h+R-leg))/2; tot=2*leg+arc; s=t*tot; P=[]
    for q in s:
        if q<leg: P.append([-a,q])
        elif q>tot-leg: P.append([a,tot-q])
        else: b=(q-leg)/arc*math.pi; P.append([-a*math.cos(b),leg+(h+R-leg)*math.sin(b)])
    return np.array(P)
def root_arch(w=1.5,h=2.0,d=.5,seed=0,n=6,r=.10,mat='root_bark',cards=True):
    """thick intertwined roots framing a tunnel mouth. Inner clear opening w x h stays free. Walk through along z"""
    g=np.random.default_rng(seed); bag=Bag(); m=24
    for i in range(n):
        q=r*g.uniform(.55,1.2); ex=min(.11,r*.95); core=_arch_core(w,h,ex+q*1.25+.03,m); s=np.linspace(0,1,m); ph=6.28*i/n; tw=g.uniform(5,10)*g.choice([-1,1]); T=np.gradient(core,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; O=np.stack([-T[:,1],T[:,0]],1); O*=np.where((O*(core-[0,h*.4])).sum(1)<0,-1,1)[:,None]
        a=ex*np.cos(ph+tw*s); zz=(d*.5-q)*np.sin(ph+tw*s)*.9; P=np.stack([core[:,0]+O[:,0]*a,core[:,1]+O[:,1]*a,zz],1); foot=np.clip(1-np.minimum(s,1-s)*m/3.5,0,1); P[:,0]+=np.sign(P[:,0])*foot**2*g.uniform(.05,.22); P[:,2]+=foot**2*g.normal(0,.16); P[0,1]=P[-1,1]=-.06; R=q*(1+.18*np.sin(s*13+ph))*(1+.45*foot); bag.add(limb(mat,P,R,7,seed*11+i,cap=False))
        for k in range(3):
            j=g.integers(3,m-3); o=np.array([O[j,0]*.5,O[j,1]*.3-.2,g.choice([-1,1])*1.]); bag.add(limb(mat,wander(P[j],o,g.uniform(.25,.7),6,.35,seed*7+i*4+k,up=-.4),taper(q*.38,.004,6),4,cap=False))
    for sx in(-1,1):       # toes that grip the floor, pointing away from the path
        for k in range(3): bag.add(limb(mat,spline([[sx*(w/2+.16),.22,g.uniform(-.2,.2)],[sx*(w/2+.32),.06,g.uniform(-.4,.4)],[sx*(w/2+.6),-.03,g.uniform(-.6,.6)]],7),taper(r*.6,.015,7),5,seed+k,cap=False))
    if cards:
        for k in range(int(4+w*2)): x=g.uniform(-w/2,w/2); top=h+.05-.25*(2*x/w)**2*0; l=g.uniform(.12,.3); bag.add(hang_card(ROOT_CARDS[k%3],[x*1.02,top+.06,g.uniform(-.2,.2)*d*2],l*.6,l,g.uniform(-40,40),.1,seed*3+k))
    return bag.mesh()
def root_frame_ring(w=1.5,h=1.95,seed=0,mat='root_bark'):
    """lighter rib for tunnels (free size). Prefer root_ribs(z,area) which follows the real tunnel section"""
    return root_arch(w,h,.34,seed,3,.055,mat,cards=False)
def root_ladder(h=6.2,seed=0,R=.62,mat='root_bark',side_yaw=180):
    """roots forming a ladder inside a vertical shaft of radius R; ladder on the side_yaw side (180 = -z wall). Centre stays clear"""
    g=np.random.default_rng(seed); bag=Bag(); m=int(h*3.2); y=np.linspace(-.05,h,m); rails=[]
    for sx in(-1,1):
        a=sx*(.50+.07*noise3(np.stack([y*.9,y*0+sx*9,y*0+seed],1))); rad=R-.07+.02*np.sin(y*2+sx); P=np.stack([np.sin(a)*rad,y,-np.cos(a)*rad],1); rails.append(P); bag.add(limb(mat,P,.044+.012*np.sin(y*3.1+sx),6,seed+sx+3))
    yy=.28
    while yy<h-.1:
        L=[np.array([np.interp(yy+o,y,P[:,c]) for c in range(3)]) for P,o in zip(rails,g.uniform(-.05,.05,2))]; mid=(L[0]+L[1])/2*np.array([.98,1,.86])+[0,-.03,0]; e0=L[0]+(L[0]-mid)*.35; e1=L[1]+(L[1]-mid)*.35; bag.add(limb(mat,spline([e0,L[0],mid,L[1],e1],9),[.012,.02,.026,.028,.027,.026,.024,.018,.01],6,int(yy*50)+seed,cap=False));
        if g.random()<.5: bag.add(limb(mat,wander(L[0] if g.random()<.5 else L[1],[g.normal(0,.3),-1,.1],g.uniform(.15,.4),5,.3,int(yy*99)),taper(.01,.002,5),3,cap=False))
        yy+=g.uniform(.27,.33)
    for i in range(7):     # roots winding down the rest of the shaft wall
        a0=g.uniform(.9,5.4); tw=g.uniform(-.25,.25); y0=h; y1=g.uniform(-.1,h*.5); n=int((y0-y1)*3)+4; s=np.linspace(0,1,n); yv=y0+(y1-y0)*s; a=math.pi+a0+tw*yv+.3*noise3(np.stack([yv*1.3,yv*0+i*9,yv*0],1)); q=g.uniform(.018,.05); rad=R-q*.35+.03; bag.add(limb(mat,np.stack([np.sin(a)*rad,yv,np.cos(a)*rad],1),taper(q,q*.3,n),5,seed+i*3,cap=False))
    for i in range(int(h*1.6)): a=g.uniform(0,6.28); l=g.uniform(.25,.6); p=[math.sin(a)*(R-.01),g.uniform(l,h),math.cos(a)*(R-.01)]; bag.add(hang_card(ROOT_CARDS[i%3],p,l*.5,l,math.degrees(a)+180,.06,seed*9+i))
    M=bag.mesh(); return M.rot(y=side_yaw-180) if side_yaw!=180 else M
def root_barrier(w=1.6,h=1.9,seed=0,n=10,mat='root_bark'):
    """LIST of ~n root Meshes that block a w x h tunnel (plane z=0). Each has .pivot=(x,y,z), its anchor on the tunnel edge, to swing/part around"""
    g=np.random.default_rng(seed); out=[]
    for i in range(n):
        sd=i%4; t=(i//4+g.uniform(.2,.8))/math.ceil(n/4)
        if sd==0: a=np.array([-w/2-.08,.1+t*(h-.2),0]); d=np.array([1,g.uniform(-.35,.45),0])
        elif sd==1: a=np.array([w/2+.08,.1+t*(h-.2),0]); d=np.array([-1,g.uniform(-.35,.45),0])
        elif sd==2: a=np.array([(t-.5)*w*.9,h+.08,0]); d=np.array([g.uniform(-.4,.4),-1,0])
        else: a=np.array([(t-.5)*w*.9,-.08,0]); d=np.array([g.uniform(-.5,.5),1,0])
        a[2]=g.uniform(-.10,.10); L=(w if sd<2 else h)*g.uniform(.8,1.02); b=a+d/np.linalg.norm(d)*L; b[2]=g.uniform(-.12,.12); b[1]=np.clip(b[1],.02,h); m1=a+(b-a)*.35+g.normal(0,.11,3)*[1,1,.8]; m2=a+(b-a)*.7+g.normal(0,.15,3)*[1,1,.8]; r0=g.uniform(.045,.085)
        m=root([a,m1,m2,b],r0,.012,seed*17+i,True,mat,7,14)
        for k in range(2): l=g.uniform(.2,.4); q=a+(b-a)*g.uniform(.3,.8); m+=hang_card(ROOT_CARDS[(i+k)%3],q,l*.5,l,g.uniform(-30,30),.1,seed+i*3+k)
        m.pivot=tuple(a); out.append(m)
    return out
def root_table(seed=0,r=.48,h=.70,mat='root_bark'):
    """a tree-slice table top held up by living roots that come out of the floor"""
    g=np.random.default_rng(seed); A=np.linspace(0,2*math.pi,17)[:-1]; rr=r*(1+.09*np.sin(3*A+seed)+.05*np.sin(5*A+1)+g.normal(0,.015,16)); poly=np.stack([np.cos(A)*rr,np.sin(A)*rr*.86],1); bag=Bag()
    top=prism('bark_oak',poly,.055); T=Mesh(); T.add('bark_oak',*top.parts['bark_oak']); bag.add(T.move(0,h-.055,0)); c=np.vstack([[0,h+.003,0],np.stack([poly[:,0]*.955,np.full(16,h+.003),poly[:,1]*.955],1)]); F=[[0,1+(j+1)%16,1+j] for j in range(16)]; bag.add(Mesh().add('end_grain',c,F,np.stack([.5+c[:,0]/r*.46,.5+c[:,2]/r*.5],1)))
    for i in range(6):
        a=i*1.047+g.uniform(-.25,.25); q=g.uniform(.035,.055); p=[[math.cos(a)*r*1.02,h-.02,math.sin(a)*r*.9],[math.cos(a)*r*.8,h-.13,math.sin(a)*r*.7],[math.cos(a+.7)*r*.25,h*.5,math.sin(a+.7)*r*.25],[math.cos(a+1.1)*r*.42,h*.2,math.sin(a+1.1)*r*.42],[math.cos(a+1.3)*r*.95,-.05,math.sin(a+1.3)*r*.95]]; P=spline(p,14); bag.add(limb(mat,P,np.interp(np.linspace(0,1,14),[0,.15,.5,.8,1],[q*.5,q,q*.9,q,q*1.5]),6,seed*3+i))
        for k in range(2): j=g.integers(2,12); bag.add(limb(mat,wander(P[j],g.normal(0,1,3)*[1,.6,1],g.uniform(.1,.25),5,.4,seed*9+i*2+k),taper(q*.35,.003,5),4,cap=False))
    return bag.mesh()
def root_finger(seed=0,L=1.0,mat='root_bark',r=.06):
    """one knuckled, finger-like root that comes out of the ground/wall at the origin and POINTS along +z (slightly up)"""
    g=np.random.default_rng(seed); s=np.linspace(0,1,17); P=spline([[0,-.08,-.10*L],[g.normal(0,.03),.10*L,.05*L],[g.normal(0,.04),.36*L,.30*L],[g.normal(0,.03),.47*L,.62*L],[0,.46*L,.86*L],[0,.44*L,1.05*L]],17)
    R=taper(r*1.5,r*.42,17,.9)
    for k,a in((.36,.38),(.62,.42),(.82,.34)): R*=1+a*np.exp(-((s-k)/.035)**2)
    R*=1-.12*np.exp(-((s-.5)/.05)**2)-.12*np.exp(-((s-.73)/.04)**2); bag=Bag().add(limb(mat,P,R,8,seed,lobe=.08,knot=.16)); e=P[-1]; bag.add(limb('bone_old',[e+[0,.012,-.05*L],e+[0,.014,.02*L],e+[0,-.004,.085*L]],[r*.30,r*.26,0],6,cap=False,lobe=0,knot=0,flat=.5))
    for i in range(5): a=g.uniform(0,6.28); bag.add(limb(mat,spline([[0,.04,0],[math.cos(a)*.16*L,.03,math.sin(a)*.16*L],[math.cos(a+.3)*.34*L,-.03,math.sin(a+.3)*.34*L]],6),taper(r*.7,.008,6),5,seed+i,cap=False))
    for i in range(4): j=g.integers(3,13); bag.add(limb(mat,wander(P[j],[g.normal(0,.4),-1,g.normal(0,.3)],g.uniform(.08,.25),5,.3,seed+40+i),taper(.007,.002,5),3,cap=False))
    return bag.mesh()
def root_claw_floor(seed=0,r=.42,h=.55,n=5,mat='root_bark'):
    """gnarled claw of roots clutching up out of the floor, tips curling over the middle (nice cradle for an item)"""
    g=np.random.default_rng(seed); bag=Bag()
    for i in range(n):
        a=6.28*i/n+g.uniform(-.18,.18) if n!=5 else -.5+i*.98+g.uniform(-.1,.1); hh=h*g.uniform(.8,1.2); q=.045*g.uniform(.8,1.2); c,s=math.cos(a),math.sin(a); f=lambda R_,y,t=0:[math.cos(a+t)*R_,y,math.sin(a+t)*R_]; P=spline([f(r*.5,-.08),f(r*1.0,hh*.22,.1),f(r*1.12,hh*.6,.05),f(r*.8,hh*.98,-.05),f(r*.38,hh*1.02,-.1),f(r*.16,hh*.86,-.1)],15); t=np.linspace(0,1,15); R=taper(q*1.6,q*.35,15,.9)
        for k in(.42,.68): R*=1+.35*np.exp(-((t-k)/.04)**2)
        bag.add(limb(mat,P,R,7,seed*5+i,point=True)); bag.add(limb(mat,spline([f(r*.8,.1),f(r*1.2,.03,.2),f(r*1.7,-.04,.35)],7),taper(q,.008,7),5,seed+i,cap=False))
        for k in range(2): j=g.integers(2,12); bag.add(limb(mat,wander(P[j],g.normal(0,1,3)*[1,.4,1]+[0,-.6,0],g.uniform(.08,.22),5,.4,seed*7+i*2+k),taper(q*.3,.002,5),3,cap=False))
    bag.add(limb(mat,spline([[-r*.7,.0,.1],[0,.05,0],[r*.7,-.01,-.1]],8),.05,6,seed)); return bag.mesh()
@prop('root_piece',col='hull',mass=.8,sound='wood')
def root_piece(): return root([[-.2,.03,0],[-.05,.07,.03],[.08,.04,-.03],[.22,.05,.02]],.032,.008,4,True,n=9)
