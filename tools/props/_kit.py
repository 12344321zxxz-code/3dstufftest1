"""KIT helpers shared by arch/doors/dungeon/loot: worn blocks, beams, chains, roots, voussoirs, candles, skulls."""
from holelib import *
pi=math.pi
def rng(s): return np.random.default_rng((int(s)*7919+11)%(2**31))
def uvshift(m,seed=0):
    """each stone / plank gets its own patch of the texture"""
    r=rng(seed+500); n=m.copy(); o=r.uniform(0,1,2); n.parts={k:(v,f,u+o) for k,(v,f,u) in n.parts.items()}; return n
def warp(m,amt,seed=0,chip=0.0):
    """trilinear corner displacement of a boxy thing: never opens seams. chip = knocks some corners in"""
    r=rng(seed); C=r.normal(0,1,(2,2,2,3))*amt; lo,hi=m.bounds(); s=np.maximum(hi-lo,1e-6)
    if chip:
        for _ in range(2):
            i,j,k=r.integers(0,2,3); C[i,j,k]-=np.array([2*i-1,2*j-1,2*k-1])*chip*r.uniform(.4,1)
    def fn(v):
        t=np.clip((v-lo)/s,0,1); o=0
        for i in (0,1):
            for j in (0,1):
                for k in (0,1): o=o+((t[:,0] if i else 1-t[:,0])*(t[:,1] if j else 1-t[:,1])*(t[:,2] if k else 1-t[:,2]))[:,None]*C[i,j,k]
        return v+o
    return m.map(fn)
def block(mat,w,h,d,b=.016,seed=0,rough=.005,seg=1,chip=0.0,center=False):
    """worn, slightly crooked bevelled stone / timber. base y=0"""
    r=rng(seed+77); m=box(mat,w,h,d,bevel=b*r.uniform(.7,1.5),seg=seg); m=warp(uvshift(m,seed),rough,seed,chip)
    if seg>1: m=m.jitter(rough*1.6,4,seed)
    return m.move(0,-h/2,0) if center else m
def orient(m,a,b,roll=0):
    """mesh built along +y from the origin -> starts at a and points to b"""
    a=np.asarray(a,float);b=np.asarray(b,float); Y=b-a; Y=Y/(np.linalg.norm(Y)+1e-12); ref=np.array([0,0,1.]) if abs(Y[2])<.9 else np.array([1.,0,0]); X=np.cross(Y,ref); X/=np.linalg.norm(X); Z=np.cross(X,Y)
    c,s=math.cos(math.radians(roll)),math.sin(math.radians(roll)); X,Z=c*X+s*Z,-s*X+c*Z; R=np.stack([X,Y,Z],1); return m.map(lambda v:v@R.T+a)
def beam(mat,a,b,w,t,bevel=.008,seed=0,roll=0,rough=.002,seg=1):
    L=np.linalg.norm(np.asarray(b,float)-np.asarray(a,float)); return orient(block(mat,w,L,t,bevel,seed,rough,seg),a,b,roll)
def rod(mat,a,b,r,seg=6,r2=None): return tube(mat,[a,b],[r,r if r2 is None else r2],seg)
def loop(mat,P,r,k=6,normal=(0,0,1)):
    """closed ring along closed path P (last point != first) lying about a plane with this normal"""
    P=np.asarray(P,float); n=len(P); T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.asarray(normal,float); B=B/np.linalg.norm(B); N=np.cross(T,B); N/=np.linalg.norm(N,axis=1)[:,None]
    th=np.linspace(0,2*pi,k+1); i=np.arange(n+1)%n; r=np.broadcast_to(np.asarray(r,float),(n,))[i][:,None,None]; V=P[i][:,None]+r*(N[i][:,None]*np.cos(th)[None,:,None]+B[None,None]*np.sin(th)[None,:,None])
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(P[i[1:]]-P[i[:-1]],axis=1))]); t=tile(mat); UV=np.stack([np.tile(np.linspace(0,1,k+1),n+1)*max(1,round(2*pi*float(r.max())/t)),np.repeat(L/t,k+1)],1); F=[];w=k+1
    for a in range(n):
        for j in range(k): p,q,c,d=a*w+j,a*w+j+1,(a+1)*w+j+1,(a+1)*w+j; F+=[[p,q,c],[p,c,d]]
    m=Mesh().add(mat,V.reshape(-1,3),F,UV); v,f,_=m.parts[mat]; a=v[f]; 
    return m if np.einsum('ij,ij->i',a[:,0]-P.mean(0),np.cross(a[:,1]-P.mean(0),a[:,2]-P.mean(0))).sum()>0 else m.flip()
def torus(mat,R,r,n=12,k=6,axis='z'):
    a=np.arange(n)/n*2*pi; c,s=np.cos(a)*R,np.sin(a)*R; z=c*0
    P,N={'z':(np.stack([c,s,z],1),(0,0,1)),'y':(np.stack([c,z,s],1),(0,1,0)),'x':(np.stack([z,c,s],1),(1,0,0))}[axis]; return loop(mat,P,r,k,N)
def link(mat,L=.09,W=.055,r=.009,n=6,k=4):
    """chain link in the xy plane, long side along y, centred"""
    a=(np.arange(n)+.5)/n*2*pi; P=np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.6*(W/2-r),np.sin(a)*(L/2-r),a*0],1); return loop(mat,P,r,k)
def resample(P,step):
    P=np.asarray(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(2,int(round(L[-1]/step))+1); s=np.linspace(0,L[-1],n); return np.stack([np.interp(s,L,P[:,i]) for i in range(3)],1)
def chain(mat,path,L=.09,W=.055,r=.009,seed=0):
    p=L-2.6*r; Q=resample(path,p); m=Mesh(); R=rng(seed); l=link(mat,L,W,r)
    for i in range(len(Q)-1):
        q=uvshift(l,seed+i).rot(0,90*(i%2)+R.uniform(-14,14),0); m+=orient(q,(Q[i]+Q[i+1])/2,Q[i+1]+(Q[i+1]-Q[i]))
    return m
def stud(mat,r=.012,h=.008,seg=6): return lathe(mat,[(r,0),(r*.8,h*.7),(0,h)],seg)
def studz(mat,x,y,z,r=.012,h=.009,s=1,seg=6): return stud(mat,r,h,seg).rot(90*s,0,0).move(x,y,z)
def root(mat,pts,r0,r1,seed=0,n=14,seg=6,lump=.18,cap=True):
    """knotty tapering root / branch along a spline"""
    P=spline(pts,n); t=np.linspace(0,1,n); r=(r0+(r1-r0)*t)*(1+lump*noise3(np.stack([t*7+seed*3.1,t*0+seed,t*0],1))); return uvshift(tube(mat,P,r,seg,cap),seed)
def voussoir(mat,a0,a1,ri,th,d,seed=0,b=.014,rough=.004,ey=1.0,joint=.004):
    """wedge of an arch in the xy plane about the origin, angles in degrees (0=+x, 90=top)"""
    rm=ri+th/2; am=math.radians((a0+a1)/2); w=abs(math.radians(a1-a0))*rm-joint; m=block(mat,w,th,d,b,seed,rough,seg=2 if abs(a1-a0)>24 else 1)
    def fn(v): q=am-v[:,0]/rm; r=ri+v[:,1]; return np.stack([r*np.cos(q),r*np.sin(q)*ey,v[:,2]],1)
    return m.map(fn)
def arch_ring(mat,w,hs,th,d,n=11,seed=0,key=.03,ey=1.0,rough=.004,matk=None):
    """round arch of n voussoirs springing at height hs over clear width w; keystone proud by `key`"""
    m=Mesh(); r=rng(seed); e=np.linspace(180,0,n+1); e[1:-1]+=r.uniform(-1.2,1.2,n-1)
    for i in range(n):
        k=(i==n//2) and key>0; m+=voussoir(matk if (k and matk) else mat,e[i+1],e[i],w/2-(0.0),th*(1.18 if k else r.uniform(.94,1.05)),d+(2*key if k else r.uniform(-.012,.012)),seed*31+i,ey=ey,rough=rough)
    return m.move(0,hs,0)
def outline(w,h,n=12,ry=None):
    """(x,y) outline of a round-headed opening from bottom-left over the top to bottom-right"""
    ry=w/2 if ry is None else ry; hs=h-ry; a=np.radians(np.linspace(180,0,n+1)); arc=np.stack([np.cos(a)*w/2,hs+np.sin(a)*ry],1); k=max(1,int(hs/.45)); y=np.linspace(0,hs,k+1)[:-1]
    return np.vstack([np.stack([y*0-w/2,y],1),arc,np.stack([y*0+w/2,y],1)[::-1]])
def panel(mat,W,H,O,d,nr=3,intr=None,back=True):
    """wall slab W x H x d with opening outline O (from outline()). seen from both sides + soffit"""
    O=np.asarray(O,float); n=len(O); hs=O[np.abs(np.abs(O[:,0])-np.abs(O[0,0]))<1e-6][:,1].max(); Q=[]
    for x,y in O:
        if y<=hs+1e-6: Q.append((math.copysign(W/2,x),y)); continue
        a=math.atan2(y-hs,x); c,s=math.cos(a),math.sin(a); t=min(W/2/max(abs(c),1e-6),(H-hs)/max(s,1e-6)); Q.append((c*t,hs+s*t))
    Q=np.array(Q); cr=[]   # snap nearest points to the corners
    for sx in (-1,1): i=int(np.argmin(np.hypot(Q[:,0]-sx*W/2,Q[:,1]-H))); Q[i]=(sx*W/2,H)
    t=tile(mat); m=Mesh()
    for s in (1,-1) if back else (1,):
        V=[];F=[]
        for j in range(nr+1): V.append(O+(Q-O)*j/nr)
        V=np.vstack(V); V3=np.stack([V[:,0],V[:,1],V[:,0]*0+s*d/2],1)
        for j in range(nr):
            for i in range(n-1): a,b,c,e=j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i; F+=[[a,b,c],[a,c,e]] if s<0 else [[a,c,b],[a,e,c]]
        T=V3[np.array(F)]; 
        if np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2].sum()*s<0: F=[f[::-1] for f in F]
        m.add(mat,V3,F,V/t)
    it=intr or mat; t=tile(it); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(O,axis=0).T))]); V=np.vstack([np.stack([O[:,0],O[:,1],O[:,0]*0+z],1) for z in (-d/2,0,d/2)]); U=np.vstack([np.stack([L/t,L*0+z/t],1) for z in (-d/2,0,d/2)]); F=[]
    for j in (0,1):
        for i in range(n-1): a,b,c,e=j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i; F+=[[a,b,c],[a,c,e]]
    F=np.array(F); T=V[F]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); c=T.mean(1); 
    if (nn[:,:2]*(np.array([0,hs*.6])-c[:,:2])).sum()<0: F=F[:,::-1]
    return m.add(it,V,F,U)
def candle(h=.12,r=.018,seed=0,mat='wax_white',drip=2,wick=True):
    R=rng(seed); m=lathe(mat,[(r*1.5,0),(r*1.12,.006),(r,h*.35),(r*1.02,h*.9),(r*1.1,h),(r*.75,h*1.0-.004),(0,h-.008)],8).jitter(r*.12,30,seed)
    for i in range(drip): a=R.uniform(0,2*pi); L=R.uniform(.3,.8)*h; c,s=math.cos(a),math.sin(a); m+=tube(mat,[(c*r*1.02,h,s*r*1.02),(c*r*1.1,h-L*.5,s*r*1.1),(c*r*1.14,h-L,s*r*1.14)],[r*.18,r*.2,r*.32],4)
    if wick: m+=tube('coal',[(0,h-.01,0),(.001,h+.008,0),(.004,h+.014,.001)],.0016,3,False)
    return m
def patch(mat,w,h,fn,nx=5,ny=5):
    """picture draped on any surface: fn(u,v in 0..1 arrays)->xyz (u right, v up as seen from outside)"""
    m=quad(mat,(0,0,0),(1,0,0),(1,1,0),(0,1,0),nx,ny,uv='fit'); return m.map(lambda v:np.asarray(fn(v[:,0],v[:,1]),float))
def shard_poly(w,L,seed,teeth=5,depth=.18):
    """plank outline (x across, z along) straight at one end, splintered at the other"""
    R=rng(seed); x=np.linspace(-w/2,w/2,teeth*2+1); z=L/2-np.where(np.arange(len(x))%2==0,R.uniform(.35,1,len(x)),R.uniform(0,.35,len(x)))*depth; return [(-w/2,-L/2)]+[(w/2,-L/2)]+[(a,b) for a,b in zip(x[::-1],z[::-1])]
def splint(mat,w,L,t,seed=0,depth=.18,teeth=5): 
    """splintered plank lying flat, along z"""
    m=prism(mat,shard_poly(w,L,seed,teeth,depth),t); k=list(m.parts)[0]; v,f,u=m.parts[k]; m.parts[k]=(v,f,u[:,::-1].copy()); return uvshift(m,seed)
@lru_cache(None)
def skull_lo(seed=0,tris=190,front=True,jaw=True):
    """carved skull about .2 high, faces +z, origin at centre back when front=True (flat back at z=0)"""
    R=rng(seed+40); a,b,c=R.uniform(-.004,.004,3); w=R.uniform(.94,1.07)
    def f(p):
        p=p/[w,1,1]; q=p.copy(); q[:,0]=np.abs(q[:,0])
        d=sd_ellipsoid(p,(0,.035,-.005),(.078,.078,.092)); d=smin(d,sd_ellipsoid(p,(0,-.02,.045),(.052,.055,.05)),.03)
        d=smin(d,sd_capsule(q,(.034,-.012,.074),(.068,-.004,.02),.014,.011),.014)      # cheekbone
        d=smin(d,sd_capsule(q,(.0,.036,.084),(.052,.034,.066),.012,.012),.014)          # brow
        if jaw: d=smin(d,sd_box(p,(0,-.072+b,.052),(.034,.022,.03),.014),.012); d=smin(d,sd_capsule(q,(.034,-.075+b,.05),(.055,-.035,.005),.012,.012),.012)
        else: d=smin(d,sd_box(p,(0,-.055,.058),(.032,.014,.026),.012),.012)
        d=smax(d,-sd_ellipsoid(q,(.031,.008+a,.092),(.021,.02,.034)),.008)                # sockets
        d=smax(d,-(np.maximum(np.abs(p[:,0])*1.5+(p[:,1]+.028)*.75-.012,np.maximum(-(p[:,1]+.040),-(p[:,2]-.07)))),.004) # nose
        t=(np.abs(p[:,1]+.0605)<.013)&(p[:,2]>.05); d=d+np.where(t,.0035*np.maximum(0,np.cos(p[:,0]*2*pi/.0125))*(1-np.abs(p[:,1]+.0605)/.013),0)
        d=smax(d,-sd_box(p,(0,-.0605,.095),(.03,.0022,.02),.001),.003)
        return d
    m=sculpt('bone_old',f,(-.1,-.115,-.11),(.1,.125,.115),.0055,int(tris*1.45) if front else tris,5)
    if front: v,fc,u=m.parts['bone_old']; m=Mesh().add('bone_old',v,fc[(v[fc][:,:,2]>-.004).any(1)],u)
    return m
# ---- own SDF mesher: reaches the triangle budget even for tiny things (works in unit scale) -> replaces holelib's in the kit files
def sculpt(mat,sdf,lo,hi,res=.02,tris=600,agg=7):
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    lo=np.asarray(lo,float)-res*2;hi=np.asarray(hi,float)+res*2; n=np.ceil((hi-lo)/res).astype(int)+1; ax=[lo[i]+np.arange(n[i])*res for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=np.concatenate([sdf(c) for c in np.array_split(G,max(1,len(G)//200000))]).reshape(n); V,F,_,_=marching_cubes(d,0,spacing=(res,)*3); V=V+lo; k=1/float((hi-lo).max())
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    _,lb=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),)*2),directed=False); c=np.bincount(lb[F[:,0]]); F=F[c[lb[F[:,0]]]>.04*c.max()]     # drop crumbs
    for a in (3,5,7,8.5):
        if len(F)<=tris*1.04: break
        V,F=fs.simplify((V*k).astype(np.float32),F.astype(np.int32),target_count=int(tris),agg=a); V=V.astype(float)/k
    a=V[F]
    if np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()<0: F=F[:,::-1]
    return Mesh().add(mat,V,F,np.zeros((len(V),2))).boxuv()
def rock(mat,r=.3,seed=0,tris=80,squash=.7,rough=.35):
    s=seed*13.7; return sculpt(mat,lambda p:np.linalg.norm(p/[1,squash,1],axis=1)-r*(1+rough*fbm(p/r*1.1+s,3)),[-r*1.4]*3,[r*1.4]*3,r/6,tris).move(0,r*squash*.6,0)
def swapuv(m): n=m.copy(); n.parts={k:(v,f,u[:,::-1].copy()) for k,(v,f,u) in n.parts.items()}; return n
def two(m,t=.0007):
    """thin sheet visible from both sides: two skins t apart (coplanar twins would bake black)"""
    def push(q,s):
        o=Mesh()
        for k,(v,f,u) in q.parts.items():
            T=v[f]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.zeros_like(v)
            for j in range(3): np.add.at(n,f[:,j],fn)
            o.add(k,v+s*n/(np.linalg.norm(n,axis=1)[:,None]+1e-12),f,u)
        return o
    return push(m,t)+push(m,-t).flip()
def ground(m): lo,_=m.bounds(); return m.move(0,-lo[1],0)
def loft(mat,rings,closed=True,cap=True,uv=None):
    """rings: [n][k][3] points -> skin. closed = wrap around each ring"""
    A=np.asarray(rings,float); n,k,_=A.shape
    if closed: A=np.concatenate([A,A[:,:1]],1); k+=1
    t=tile(mat); du=np.concatenate([np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(A,axis=1),axis=2),1)],1); dv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=2).mean(1))]); U=np.stack([np.repeat(dv[:,None],k,1)/t,np.repeat(du.max(0)[None],n,0)/t],-1).reshape(-1,2)
    F=[]
    for i in range(n-1):
        for j in range(k-1): a=i*k+j; F+=[[a,a+1,a+k+1],[a,a+k+1,a+k]]
    F=np.array(F); V=A.reshape(-1,3); m=Mesh(); T=V[F]; c=V.mean(0); s=np.einsum('ij,ij->i',T[:,0]-c,np.cross(T[:,1]-c,T[:,2]-c)).sum() if closed else 1; m.add(mat,V,F if s>0 else F[:,::-1],U)
    if closed and cap:
        for i,o in ((0,A[0]-A[1]),(n-1,A[-1]-A[-2])):
            r=A[i][:-1]; c=r.mean(0); f=np.array([[0,j+1,(j+1)%len(r)+1] for j in range(len(r))]); VV=np.vstack([c,r]); T=VV[f]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]).sum(0)
            if np.linalg.norm(nn)<1e-9: continue
            m.add(mat,VV,f if nn@o.mean(0)>0 else f[:,::-1],VV[:,[0,2]]/t)
    return m
def blade(mat,L,w,t,tip=.18,wave=0,waves=3,n=None,base=1.0,edge=None):
    """flat diamond-section blade along +x from 0 to L, in the xz plane (thickness y), centred y=0"""
    n=n or (18 if wave else 6); s=np.concatenate([np.linspace(0,1-tip,n),[1-tip*.45,1]]) if tip else np.linspace(0,1,n); R=[]
    for q in s: a=w/2*(base+(1-base)*q)*(1 if q<=1-tip else max(.02,((1-q)/tip)**.6)); z=wave*math.sin(q*2*pi*waves); h=t/2*(1 if q<1 else .1); R.append([(q*L,0,z-a),(q*L,h,z-a*.25),(q*L,h,z+a*.25),(q*L,0,z+a),(q*L,-h,z+a*.25),(q*L,-h,z-a*.25)])
    return loft(mat,R)
def fishy(L=.4,mat='skin_fish',seed=0,deep=.24,wide=.12,n=11,k=8,gut=False,open_=.3,fin=None):
    """fish along x (head at +x), upright (back = +y), centre at origin"""
    R=rng(seed); s=np.linspace(0,1,n); fin=fin or mat; hp=np.interp(s,[0,.06,.2,.45,.75,.92,1],[.30,.24,.55,.96,.92,.55,.16]); wp=np.interp(s,[0,.1,.45,.78,.94,1],[.10,.2,.85,1.0,.62,.2]); rg=[]; bend=R.uniform(-.05,.05)
    for q,h,w in zip(s,hp,wp):
        a=np.arange(k)/k*2*pi+pi/k; x=(q-.5)*L*.86+L*.05; rg.append(np.stack([np.full(k,x),np.sin(a)*h*deep*L/2*np.where(np.sin(a)<0,1.06,.94),np.cos(a)*w*wide*L/2+bend*L*math.sin(q*pi)],1))
    m=loft(mat,rg)
    x0=-L*.5+L*.12; tl=[(x0+.02*L,0),(x0-.12*L,deep*L*.46),(x0-.055*L,0),(x0-.13*L,-deep*L*.50)]
    def f2(P): V=np.array([(x,y,0) for x,y in P]); t=tile(fin); return two(Mesh().add(fin,V,[[0,1,2],[0,2,3]] if len(P)==4 else [[0,1,2]],V[:,:2]/t))
    m+=f2(tl); top=deep*L*.42; m+=f2([(L*.16,top*.98),(L*.02,top*1.62),(-L*.16,top*1.12),(-L*.12,top*.7)])+f2([(-L*.05,-top*.9),(-L*.14,-top*1.5),(-L*.2,-top*.8)])
    for z in (-1,1):
        m+=f2([(0,top*.10),(-L*.115,-top*.10),(-L*.095,-top*.42),(-L*.01,-top*.10)]).rot(0,16*z,0).move(L*.24,-top*.12,z*wide*L*.40)
        m+=sphere('eggshell',L*.022,6,4).scale(1,1,.5).move(L*.385,deep*L*.06,z*wide*L*.268)+sphere('obsidian',L*.012,5,4).scale(1,1,.6).move(L*.386,deep*L*.07,z*wide*L*.302)
    if gut: 
        u=np.linspace(.18,.72,7); P=[(((q-.5)*L*.86+L*.05),-np.interp(q,s,hp)*deep*L*.53,0) for q in u]; W=np.sin(np.linspace(0,pi,7))*open_*wide*L*.5+.002; V=np.array([[(x,y+.004-.0,-w),(x,y+.05*L,0),(x,y+.004,w)] for (x,y,_),w in zip(P,W)]).reshape(-1,3); F=[]
        for i in range(6):
            for j in range(2): a=i*3+j; F+=[[a,a+1,a+4],[a,a+4,a+3]]
        m+=two(Mesh().add('flesh_raw',V-[0,.006,0],F,V[:,[0,2]]/tile('flesh_raw')))
    return m
def bone_long(L=.4,r=.014,seed=0,mat='bone_old',seg=5):
    """leg bone along x, centred"""
    R=rng(seed); b=R.uniform(-.06,.06)*L; x=np.array([-.5,-.47,-.40,-.15,.15,.40,.47,.5])*L; P=np.stack([x,b*np.cos(x/L*pi),x*0],1); m=tube(mat,P,np.array([.7,1.7,1.0,.75,.72,1.0,1.8,.8])*r,seg); m=m.map(lambda v:v*[1,1,1]+np.stack([v[:,0]*0,v[:,0]*0,np.sign(v[:,2])*r*.5*(np.abs(v[:,0])>L*.44)],1)); return uvshift(m,seed)
def ribcage(s=.3,seed=0,mat='bone_old',n=6):
    """row of curved ribs lying, spine along x"""
    m=tube(mat,[(-s*.6,.02*s,0),(0,.05*s,0),(s*.6,.02*s,0)],s*.045,5); 
    for i in range(n):
        x=(-.45+.9*i/(n-1))*s; k=1-.35*abs(i/(n-1)-.45)
        for z in (-1,1): m+=tube(mat,[(x,.05*s,0),(x-.02*s,.42*s*k,z*.26*s*k),(x-.05*s,.46*s*k,z*.55*s*k),(x-.1*s,.12*s*k,z*.62*s*k)],[s*.03,s*.028,s*.024,s*.012],4)
    return m
def straw_heap(r=.5,h=.10,seed=0,blades=36,mat='straw'):
    R=rng(seed); s=seed*3.3; g=grid(mat,2*r,2*r,8,8,lambda x,z:h*np.clip(1-(np.hypot(x,z)/r)**2+.35*noise3(np.stack([x*6+s,z*6,x*0],1)),-.1,1)*(1+.35*noise3(np.stack([x*13+s,z*13,x*0+3],1)))-.004); v,f,u=g.parts[mat]; m=Mesh().add(mat,v,f[(v[f][:,:,1]>.0).any(1)],u)
    for i in range(blades):
        a=R.uniform(0,2*pi); q=r*R.uniform(.1,1.15); x,z=q*math.cos(a),q*math.sin(a); L=R.uniform(.12,.3); b=R.uniform(0,2*pi); y=h*max(0,1-(q/r)**2)+.006; m+=tube(mat,[(x,y,z),(x+math.cos(b)*L*.5,y+R.uniform(.0,.05),z+math.sin(b)*L*.5),(x+math.cos(b)*L,max(.004,y+R.uniform(-.05,.05)),z+math.sin(b)*L)],.0028,3,False)
    return m
def scatter_bones(r,n,seed,smin=.12,smax=.4):
    R=rng(seed); m=Mesh()
    for i in range(n): a=R.uniform(0,2*pi); q=r*math.sqrt(R.random()); L=R.uniform(smin,smax); m+=bone_long(L,L*.036+.003,i,'bone_old' if i%3 else 'bone').rot(0,R.uniform(0,360),R.uniform(-8,8)).move(q*math.cos(a),L*.055,q*math.sin(a))
    return m
def have(mat,alt):
    """mat if the material table knows it, else alt"""
    from holelib.mesh import _matcache
    return mat if mat in _matcache() else alt
