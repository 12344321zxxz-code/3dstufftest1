"""The opening glade: the giant oak over the hole, tall woodland trees, and what the lost adventurers left behind.
Model space of the oak: origin = hole centre on the ground, +z = towards the player's first view, +x = his right."""
from holelib import *
from props.roots import Bag,limb,taper,wander,ribbon,hang_card,frames,_unit,ROOT_CARDS
from props.plants import picture_leaf,mushroom_shelf,mushroom_cluster,fern
from props.rocks import moss_layer
def _rs(s): return np.random.default_rng(int(s)*17+5)

# ------------------------------------------------------------------ skeleton distance field with bark that follows every limb
class Bones:
    def __init__(s): s.L=[]
    def add(s,P,R): P=np.asarray(P,float);R=np.asarray(R,float); T,N,B=frames(P); s.L.append((P,R,np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]),T,N,B))
    @staticmethod
    def one(l,p,pad=.9):
        P,R=l[0],l[1]; lo=P.min(0)-R.max()-pad; hi=P.max(0)+R.max()+pad; d=np.full(len(p),9.); k=((p>lo)&(p<hi)).all(1)
        if not k.any(): return d
        q=p[k]; A,ab=P[:-1],P[1:]-P[:-1]; t=np.clip(((q[:,None]-A)*ab).sum(-1)/((ab*ab).sum(-1)+1e-12),0,1); d[k]=(np.linalg.norm(q[:,None]-(A+t[...,None]*ab),axis=-1)-(R[:-1]+(R[1:]-R[:-1])*t)).min(1); return d
    def uv(s,V,F,t):
        c=V[F].mean(1); D=np.stack([s.one(l,c) for l in s.L],1); far=D>8.9; D[far]=99+np.stack([np.linalg.norm(c[:,None]-l[0][None],axis=-1).min(1) for l in s.L],1)[far]; b=D.argmin(1); UV=np.zeros((len(F),3,2))
        for i,(P,R,L,T,N,B) in enumerate(s.L):
            k=np.where(b==i)[0]
            if len(k)==0: continue
            q=V[F[k]].reshape(-1,3); A,ab=P[:-1],P[1:]-P[:-1]; l2=(ab*ab).sum(-1); cc=c[k]; tc=np.clip(((cc[:,None]-A)*ab).sum(-1)/l2,0,1); sg=np.repeat(np.linalg.norm(cc[:,None]-(A+tc[...,None]*ab),axis=-1).argmin(1),3); w=np.clip(((q-A[sg])*ab[sg]).sum(-1)/l2[sg],-.6,1.6); o=q-(A[sg]+ab[sg]*w[:,None]); wc=np.clip(w,0,1)[:,None]
            n_=N[sg]*(1-wc)+N[sg+1]*wc; b_=B[sg]*(1-wc)+B[sg+1]*wc; th=np.arctan2((o*b_).sum(1),(o*n_).sum(1)); r=np.average(R,weights=np.gradient(L)+1e-6); reps=max(.5,round(2*math.pi*r/t)/2.); UV[k]=np.stack([np.abs(th)/math.pi*reps+i*.31,(L[sg]+w*np.sqrt(l2[sg]))/t],1).reshape(-1,3,2)
        return UV
def mesh_sdf(sdf,lo,hi,res,tris):
    """marching cubes that only evaluates the fine grid near the surface; keeps the biggest piece"""
    from skimage.measure import marching_cubes; import fast_simplification as fs,trimesh
    lo=np.asarray(lo,float); k=4; n=(np.ceil((np.asarray(hi,float)-lo)/(res*k)).astype(int)+1); ax=[lo[i]+np.arange(n[i])*res*k for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); D=np.concatenate([sdf(c) for c in np.array_split(G,max(1,len(G)//60000))]).reshape(n).astype(np.float32); N=(n-1)*k+1
    for a in range(3): x=np.arange(N[a])/k; i0=np.minimum(x.astype(int),n[a]-2); sh=[1,1,1]; sh[a]=-1; f=(x-i0).reshape(sh).astype(np.float32); D=np.take(D,i0,a)*(1-f)+np.take(D,i0+1,a)*f
    I=np.where(np.abs(D)<res*k*1.2); p=np.stack([lo[a]+I[a]*res for a in range(3)],1); D[I]=np.concatenate([sdf(c) for c in np.array_split(p,max(1,len(p)//60000))]); V,F,_,_=marching_cubes(D,0,spacing=(res,)*3); V=V+lo
    cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(V,F,process=False).face_adjacency,len(F)); F=F[cc==np.bincount(cc).argmax()]
    if len(F)>tris: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=6)
    V=V.astype(float); a=V[F]; return V,(F[:,::-1] if np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()<0 else F)

# ------------------------------------------------------------------ THE oak
TC=np.array([-.25,0,-3.15])          # trunk centre; the hole is at the origin
def _bones(seed):
    g=_rs(seed); sk=Bones(); cx,_,cz=TC
    y=np.array([-.7,0,.6,1.4,2.4,3.5,4.6,5.6,6.5]); tx=cx+np.array([0,0,.05,.12,.02,-.16,-.22,-.05,.10]); tz=cz+np.array([0,0,0,-.04,-.12,-.18,-.10,.02,.05]); R=np.array([2.75,2.6,2.42,2.24,2.06,1.94,1.98,1.98,1.2]); sk.add(spline(np.stack([tx,y,tz],1),17),np.interp(np.linspace(0,8,17),np.arange(9),R))
    # the two huge roots that reach out on both sides of the hole like forearms: left long and curling, right short and forked
    gl=[[-1.35,3.7,-1.75],[-1.75,2.65,-1.10],[-1.86,1.72,-.30],[-1.84,1.05,.62],[-1.95,.62,1.70],[-2.45,.42,2.75],[-3.35,.34,3.35],[-4.35,.24,3.20],[-5.2,.02,2.55],[-5.7,-.4,2.0]]; gr=[[1.10,3.1,-1.70],[1.62,2.15,-1.15],[1.82,1.36,-.35],[1.92,.86,.62],[2.30,.60,1.55],[3.05,.42,2.25],[3.95,.25,2.6],[4.7,.05,3.2],[5.2,-.35,3.8]]; f2=[[1.95,.84,.7],[1.98,.58,1.7],[2.02,.36,2.7],[2.35,.14,3.6],[2.9,-.3,4.3]]
    guard=[(spline(gl,25),np.interp(np.linspace(0,9,25),range(10),[.40,.52,.56,.52,.46,.40,.34,.27,.19,.08])),(spline(gr,23),np.interp(np.linspace(0,8,23),range(9),[.40,.54,.54,.50,.42,.34,.27,.18,.08])),(spline(f2,13),np.linspace(.36,.09,13))]
    for k,(q0,d0) in enumerate((((-2.0,2.5,-1.7),(-1,-.95,.42)),((1.95,2.2,-1.9),(1,-.9,.25)),((-1.15,3.1,-1.35),(-.25,-1,.55)),((1.0,3.4,-1.35),(.22,-1,.42)))):   # smaller buttresses that fill the flanks
        q0=np.array(q0); d0=np.array(d0); Lk=(3.6,3.4,2.2,1.9)[k]; Pk=spline([q0-d0*.2,q0+d0*Lk*.35,q0+d0*Lk*.6+[0,.25,0],np.array([q0[0]+d0[0]*Lk*1.05,.22,q0[2]+d0[2]*Lk*1.1]),np.array([q0[0]+d0[0]*Lk*1.5,-.35,q0[2]+d0[2]*Lk*1.6])] if k<2 else [q0,q0+d0*Lk*.4,q0+d0*Lk*.75,q0+d0*Lk+[(-.18,.18)[k-2],0,-.1]],13); guard.append((Pk,np.interp(np.linspace(0,1,13),[0,.3,.7,1],[.30,.38,.30,.08] if k<2 else [.10,.21,.20,.10])))
    roots_=list(guard)
    for i,a in enumerate([-24,-62,-98,-135,-172,-205]):       # degrees, 0=+x, negative goes round the back
        a=math.radians(a+g.uniform(-7,7)); L=g.uniform(5.2,7.2); h0=g.uniform(1.9,3.1); w=g.uniform(-.5,.5,3); f=lambda r,yy,t:[cx+math.cos(a+t)*r,yy,cz+math.sin(a+t)*r]
        P=spline([f(1.35,h0,0),f(2.35,h0*.55,.03),f(3.1,.62,w[0]*.25),f(4.2,.32+.12*g.random(),w[0]*.45),f(L*.80,.14+.14*g.random(),w[1]*.5),f(L,-.35,w[2]*.55)],17); r0=g.uniform(.52,.72); RR=np.interp(np.linspace(0,1,17),[0,.2,.4,.6,.8,1],[r0*.8,r0,r0*.82,r0*.56,r0*.36,.10]); roots_.append((P,RR))
        j=8; d=_unit(P[j+1]-P[j-1]); q=np.cross([0,1,0],d)*g.choice([-1,1]); roots_.append((spline([P[j],P[j]+d*.9+q*.6-[0,.05,0],P[j]+d*1.8+q*1.5-[0,P[j][1]*.85,0],P[j]+d*2.2+q*2.4-[0,P[j][1]+.3,0]],10),np.linspace(RR[j]*.72,.08,10)))
    for P,r in roots_: sk.add(P,r)
    limbs=[]         # (azimuth deg from +x towards +z, start height, reach, rise, radius, droop)
    for i,(a,h,L,up,r0,dr) in enumerate([(158,4.35,9.0,.75,.66,-.6),(22,5.3,7.6,1.6,.60,-.2),(100,5.9,6.2,2.6,.50,.2),(205,5.7,8.0,2.4,.58,0),(-28,5.0,8.6,1.9,.62,-.3),(250,5.5,7.4,2.8,.55,.2),(300,5.9,7.2,3.3,.52,.3),(62,6.2,5.6,3.6,.46,.4)]):
        a=math.radians(a); c,s=math.cos(a),math.sin(a); k=g.uniform(-1,1,(4,2)); o=np.array([cx+c*.55,h,cz+s*.55]); p=lambda t,y,q:o+[c*L*t-s*q,y,s*L*t+c*q]
        P=spline([o,p(.16,.25,.0),p(.34,up*.38+k[0,1]*.18,k[0,0]*.55),p(.55,up*.55+k[1,1]*.35,k[1,0]*.9),p(.78,up*.85+k[2,1]*.3+dr*.4,k[2,0]*1.0),p(1.,up+dr,k[3,0]*1.2)],19); limbs.append((P,np.interp(np.linspace(0,1,19),[0,.16,.42,.72,1],[r0*1.2,r0*.92,r0*.64,r0*.38,.07]),a))
    limbs.append((spline([[cx,6.2,cz],[cx+.35,7.7,cz+.2],[cx-.45,9.2,cz+.1],[cx+.25,10.8,cz-.3],[cx,12.6,cz]],15),np.linspace(.85,.09,15),0.))
    return sk,roots_,limbs
@lru_cache(2)
def _oak(seed=0,tris=13500):
    """slow sculpt, kept in build/ until its code changes"""
    import pickle,hashlib,inspect; key=hashlib.md5((inspect.getsource(_sculpt_oak)+inspect.getsource(_bones)+inspect.getsource(mesh_sdf)+str(TC)+str((seed,tris))).encode()).hexdigest()[:10]; p=os.path.join(ROOT,'build',f'oak_{key}.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    r=_sculpt_oak(seed,tris); os.makedirs(os.path.dirname(p),exist_ok=True); pickle.dump(r,open(p,'wb')); return r
def _sculpt_oak(seed,tris):
    sk,roots_,limbs=_bones(seed); cut=6; cx,_,cz=TC
    al=Bones(); al.L=list(sk.L)
    for P,R,a in limbs: al.add(P[:cut+1],R[:cut+1])
    n=len(sk.L)
    burl=[((-2.0,3.6,-2.6),.5),((1.65,4.3,-2.4),.55),((.15,5.1,-1.35),.42),((-1.5,5.1,-1.9),.42),((2.1,2.0,-3.3),.55),((-2.35,1.5,-3.8),.55)]; eyes=[((-.95,4.35,-1.36),.33,.26),((.72,4.62,-1.34),.27,.24)]
    def f(p):
        x,y,z=p.T; X,Z=x-cx,z-cz; th=np.arctan2(Z,X); d=Bones.one(al.L[0],p,2.); w=np.clip(1-y/8.5,.35,1)*np.clip((6.6-y)/1.4,0,1)*np.clip(np.hypot(X,Z)/1.2,0,1); tw=y*.42
        d=d-w*(.19*np.cos(5*th+tw+seed)+.13*np.cos(9*th-tw*1.3+1.3)+.075*np.cos(16*th+tw*1.6)+.04*np.cos(27*th-tw))
        for i,l in enumerate(al.L[1:]): d=smin(d,Bones.one(l,p),.42 if i<n-1 else .36)
        for c,r in burl: d=smin(d,sd_sphere(p,c,r)+.05*np.cos(13*np.linalg.norm(p-np.array(c),axis=1)/r),.28)
        for c,r,h in eyes: c=np.array(c); o=_unit(np.array([(c[0]-cx)*.5,.08,1.])); q=p-c; u=q@o; rr=np.linalg.norm(q-u[:,None]*o,axis=1); d=smin(d,np.hypot(rr-r*1.12,u*.7)-.11,.13); d=smax(d,-(sd_capsule(p,c-o*h*3,c+o*.8,r*.70,r*.92)),.07)
        # the hollow: a gothic mouth over the hole that runs back into the trunk
        lim=1.06-.13*np.clip(-z-.7,0,3)+.10*np.clip(z,0,3); top=2.75+.12*np.sin(x*5)-.55*np.clip(-z-1.0,0,3)+.45*np.clip(z+.9,0,5); yy=np.clip(y/top,0,2); half=lim*np.sqrt(np.clip(1-yy**2.3,0,1)); hol=np.maximum(np.maximum(np.abs(x+.02*np.sin(y*3))-half,y-top),(-2.45)-z+.45*np.maximum(y-.8,0)); hol=np.maximum(hol,z-6)+.07*noise3(p*1.9+3)+.03*noise3(p*5)
        d=smax(d,-hol*.85,.15); return (d-.055*ridge(p*np.array([1.1,.34,1.1])+seed,3)-.06*fbm(p*.95+7,3))*.78
    V,F=mesh_sdf(f,[-7.,-.55,-10.2],[6.9,7.6,5.2],.088,tris); c=V[F].mean(1); F=F[c[:,1]>-.42]; T=V[F]; c=T.mean(1); nn=_unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])); UV=al.uv(V,F,tile('bark_oak'))
    ins=(np.abs(c[:,0])<1.05)&(c[:,1]<2.7)&(c[:,2]<-1.35)&(c[:,2]>-3.0)
    m=Mesh(); ix=lambda q:np.arange(q.sum()*3).reshape(-1,3); m.add('bark_oak',T[~ins].reshape(-1,3),ix(~ins),UV[~ins].reshape(-1,2)); inner=Mesh().add('root_wall',T[ins].reshape(-1,3),ix(ins),np.zeros((ins.sum()*3,2))).boxuv() if ins.any() else Mesh(); return m,inner,roots_,limbs,(V,F)
def leaf_sprays(b,g,tips,mats,n,size,droop=(10,55),up=.68):
    """n bent leafy sprays on the twigs. Each is 4 triangles; stems start INSIDE the previous spray so the crown reads as masses, not as single cards"""
    for i in range(n):
        q,s=tips[i%len(tips)]; k=max(0,len(q)-1-int(g.integers(0,max(1,len(q)//2+1)))); p=q[k]+(q[max(0,k-1)]-q[k])*g.random()+g.normal(0,.12,3); L=g.uniform(*size)*s; yaw=g.uniform(0,360); hi=g.random()<up; e=g.uniform(48,112) if hi else g.uniform(-100,-25); b.add(picture_leaf(mats[int(g.integers(len(mats)))],p-np.array([0,L*.16*hi,0]),yaw,L,e+10,e-g.uniform(*droop),i,3,0,L*g.uniform(.95,1.2),g.uniform(-25,25)))
def oak_giant(seed=0,tris=13500,leaves=1500,autumn=.22):
    """-> (wood, inner, leaves, dressing, limbs). wood+inner collide"""
    g=_rs(seed+300); core,inner,roots_,limbs,(V,F)=_oak(seed,tris); wood=Bag().add(core); b=Bag(); lv=Bag(); tips=[]; cut=6
    for i,(P,R,a) in enumerate(limbs):
        wood.add(limb('bark_oak',P[cut-1:],R[cut-1:],9,seed+i,lobe=.12,knot=.30,twist=1.5,cap=False))
        for j in range(7,len(P)-1,2):
            d=_unit(P[min(j+1,len(P)-1)]-P[j-1]); sd=np.cross(d,[0,1,0])*(1 if (j//2)%2 else -1); L=g.uniform(1.8,3.3); q=wander(P[j],d*.6+sd*g.uniform(.6,1.1)+[0,g.uniform(-.05,.65),0],L,7,.36,seed*77+i*20+j,up=.2); r=max(.04,R[j]*.52); wood.add(limb('bark_oak',q,taper(r,.012,7),5,j+i,cap=False)); tips.append((q,1.))
            for e in(3,5): q2=wander(q[e],_unit(q[e]-q[e-1])*.7+g.normal(0,.6,3)+[0,.12,0],L*.55,5,.35,seed*5+i*31+j*3+e); wood.add(limb('bark_oak',q2,taper(r*.42,.008,5),3,cap=False)); tips.append((q2,.85))
        tips.append((P[-6:],1.1))
    na=int(leaves*autumn); leaf_sprays(lv,g,tips,['leaf_branch_oak'],leaves-na,(1.15,1.95)); leaf_sprays(lv,g,tips[::-1],['leaf_branch_autumn'],na,(1.0,1.7))
    b.add(moss_layer(core,amount=.36,thick=.07,seed=seed+3,up=.48,freq=.8,subdiv=False))
    for i,(P,R,a) in enumerate(limbs[:8]):        # beards of moss, ivy ropes
        for j in range(3,15):
            for _ in range(2):
                if g.random()<.55: t=g.random(); p=P[j]*(1-t)+P[j+1]*t; l=g.uniform(.4,1.35); ivy=g.random()<.2; b.add(hang_card('ivy_green' if ivy else 'moss_hang',p-[0,R[j]*.7,0],l*(.8 if ivy else .5),l,g.uniform(0,360),.12,seed*9+i*20+j,3,.2))
        if i in(1,3,4,6): p=P[9]; L=g.uniform(1.8,3.0); q=np.array([p+[.12*math.sin(t*5+i),-L*t,.12*math.cos(t*4)] for t in np.linspace(0,1,8)]); b.add(limb('root_bark',q,.016,4,i,cap=False)); [b.add(ribbon('vine_strip',q[::-1],.32,[math.cos(y),0,math.sin(y)],v=(0,round(L/1.2)),fold=.3)) for y in(i,i+1.6)]
    import trimesh; t=trimesh.Trimesh(V,F,process=False)
    def on(p0,d):
        loc,_,it=t.ray.intersects_location([p0],[d],multiple_hits=False)
        if len(loc)==0: return None
        n=t.face_normals[it[0]]; return loc[0],n if n@np.asarray(d,float)<0 else -n
    cx,_,cz=TC
    for i in range(64):         # ivy climbs the left flank and the back
        a=math.radians(g.uniform(120,215) if i%3 else g.uniform(-60,20)); y=g.uniform(.6,6.0)*(1 if i%3 else .55); h=on([cx+math.cos(a)*6,y,cz+math.sin(a)*6],[-math.cos(a),0,-math.sin(a)])
        if h: l=g.uniform(.7,1.2); yw=math.degrees(math.atan2(h[1][0],h[1][2])); [b.add(hang_card('ivy_green',h[0]+h[1]*(.03+.05*k),l,l*g.uniform(.9,1.1),yw+g.normal(0,14),.10,seed*3+i*2+k,3,.2)) for k in range(2)]
    for i,(a,y,w) in enumerate([(62,1.9,.34),(58,2.5,.26),(118,2.2,.30),(140,1.3,.36),(30,1.5,.34),(205,1.6,.3),(320,1.9,.3),(76,3.9,.22),(20,2.6,.24)]):
        a=math.radians(a); h=on([cx+math.cos(a)*6,y,cz+math.sin(a)*6],[-math.cos(a),0,-math.sin(a)])
        if h: b.add(mushroom_shelf(seed+i,int(g.integers(3,6)),w).rot(y=math.degrees(math.atan2(h[1][0],h[1][2]))).move(*(h[0]-h[1]*.03)))
    for i in range(26):         # rootlets that dangle in the mouth of the hollow
        x=g.uniform(-.85,.85); z=g.uniform(-2.1,.1); h=on([x,1.3,z],[0,1,0])
        if h and h[0][1]>2.05: l=min(g.uniform(.25,.75),h[0][1]-1.95); b.add(hang_card(ROOT_CARDS[i%3],h[0]+[0,.05,0],l*.6,l,g.uniform(-40,40),.1,seed+i))
    return wood.mesh(),inner,lv.mesh(),b.mesh(),limbs

# ------------------------------------------------------------------ the wood around
def simp(m,ratio):
    """thin out dense lumpy parts: ratio={material: keep}. UVs are re-projected, so only for rock, moss and the like"""
    import fast_simplification as fs; o=Mesh()
    for k,(v,f,u) in m.parts.items():
        if k not in ratio: o.add(k,v,f,u); continue
        key=np.round(v*3000).astype(np.int64); _,fi,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=v[fi]; F=iv.ravel()[f]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-ratio[k],agg=4); q=Mesh().add(k,V.astype(float),F,np.zeros((len(V),2))).boxuv(); o.add(k,*q.parts[k])
    return o
def tall_tree(seed=0,h=16.,r=.34,mat='bark_oak',leafmats=('leaf_branch_oak',),cards=46,size=(2.2,3.6),crown=.48,nl=6,seg=9,lean=.05,roots=5,ivy=6,dead=False,moss=True,n=9,bn=5):
    """forest tree with a high crown: light can come in under the leaves. ~700 tris"""
    g=_rs(seed); b=Bag(); s=np.linspace(0,1,n)**1.15; a=g.uniform(0,6.28); P=np.stack([h*lean*(np.sin(s*3.4+a)-math.sin(a))*s**.6,s*h*.86-.25,h*lean*(np.cos(s*2.7+a)-math.cos(a))*s**.6],1); R=r*(1-.74*s)*(1+.85*np.exp(-s*20)); b.add(limb(mat,P,R,seg,seed,lobe=.14,knot=.22,twist=1.2,cap=False))
    for i in range(roots): t=i*6.28/roots+g.uniform(-.35,.35); c,q=math.cos(t),math.sin(t); L=r*g.uniform(3.2,5.5); b.add(limb(mat,spline([[c*r*.55,r*2.3,q*r*.55],[c*r*1.4,r*.65,q*r*1.4],[c*L*.6,.06,q*L*.6],[c*L,-.12,q*L]],6),[r*.34,r*.44,r*.38,r*.28,r*.17,.02],5,seed+i,cap=False))
    tips=[(P[-3:],1.)]
    for i in range(nl):
        k=crown+(1-crown)*(i+g.uniform(0,.6))/nl; j=min(n-2,int(np.searchsorted(s,k))); t=i*2.4+a; L=h*g.uniform(.20,.30)*(1.15-.5*k); Q=wander(P[j],[math.cos(t),g.uniform(.2,.9),math.sin(t)],L,bn,.3,seed*9+i,up=.3); q=R[j]*g.uniform(.45,.62); b.add(limb(mat,Q,taper(q,q*.12,bn),5 if seg>6 else 4,seed+i,cap=False)); tips.append((Q[2:],1.))
        if dead: 
            for e in(2,3): b.add(limb(mat,wander(Q[e],[math.cos(t+1-e*.5),.5,math.sin(t+1-e*.5)],L*.5,5,.4,seed*3+i+e),taper(q*.4,.008,5),4,cap=False))
    for i in range((2 if seg>6 else 0) if not dead else 5): t=g.uniform(0,6.28); y=g.uniform(.18,.42)*h; j=int(np.argmin(abs(P[:,1]-y))); b.add(limb(mat,wander(P[j],[math.cos(t),g.uniform(-.1,.5),math.sin(t)],g.uniform(.5,1.6),5,.35,seed*13+i),taper(R[j]*.25,.01,5),4,cap=False))   # dead stubs
    if cards: leaf_sprays(b,g,tips,list(leafmats),cards,size,up=.72)
    for i in range(ivy): t=g.uniform(0,6.28); y=g.uniform(.5,3.6); j=int(np.argmin(abs(P[:,1]-y))); d=np.array([math.cos(t),0,math.sin(t)]); w=max(.7,r*2.4); b.add(hang_card('ivy_green',P[j]+d*R[j]*1.04+[0,y-P[j][1],0],w,w*1.15,math.degrees(math.atan2(d[0],d[2])),.05,seed+i,3,-.35))
    return b.mesh(),P,R

# ------------------------------------------------------------------ people's things
def _j(m,seed,a=.004,f=9): return m.jitter(a,f,seed)
def crate_open(w=.62,h=.44,d=.46,seed=0,mat='wood_rough',lid=False):
    """slatted crate with corner posts and nails"""
    g=_rs(seed); b=Bag(); t=.018; n=3; sh=h/n
    for s in(-1,1):
        for i in range(n):
            y=i*sh+.012; b.add(_j(box(mat,w*g.uniform(.985,1.02),sh*.86,t,.004),seed+i).rot(z=g.uniform(-1.2,1.2)).move(0,y,s*(d/2))); b.add(_j(box(mat,t,sh*.86,d*.97,.004),seed+i+9).rot(x=g.uniform(-1,1)).move(s*(w/2),y,0))
        for q in(-1,1): b.add(box('wood_dark',.04,h+.01,.04,.006).move(s*(w/2-.03),0,q*(d/2-.03)))
        for x in(-1,1):
            for i in range(n): b.add(lathe('iron_rust',[(.008,0),(.006,.005),(0,.006)],5).rot(x=90*s).move(x*(w/2-.03),i*sh+sh*.45,s*(d/2+t/2)))
    b.add(box(mat,w*.96,.016,d*.94,0).move(0,.01,0))
    if lid:
        for i in range(4): b.add(_j(box(mat,w*1.03,.016,d/4*.93,.004),seed+30+i).rot(y=g.uniform(-1.5,1.5)).move(0,h+.004,(i-1.5)*d/4))
    return b.mesh()
@prop('glade_crate',col='box',mass=9,sound='wood',brk='wood_rough')
def glade_crate(): return crate_open(.56,.42,.44,1,lid=True)
@prop('glade_tankard',col='cyl',mass=.45,sound='wood')
def glade_tankard():
    b=Bag(); n=9
    b.add(lathe('wood_plank',[(0,.008),(.040,.006),(.043,0),(.047,.004),(.044,.06),(.041,.13),(.044,.136),(.038,.137),(.036,.12),(.038,.02),(0,.018)],n))
    for y,r in((.018,.0485),(.105,.0445)): b.add(lathe('iron_rust',[(r-.003,y),(r,y+.002),(r,y+.014),(r-.003,y+.016)],n))
    b.add(tube('wood_dark',spline([(.040,.112,0),(.075,.118,0),(.085,.075,0),(.070,.034,0),(.042,.032,0)],8),.008,6)); return b.mesh()
@prop('glade_backpack',col='box',mass=4.,sound='cloth')
def glade_backpack():
    b=Bag(); f=lambda p:sd_box(p,(0,.22,0),(.155,.20,.085),.07)-.012*noise3(p*9)-.010*np.sin(p[:,1]*26+noise3(p*6)*2)*(p[:,1]<.3); b.add(sculpt('leather_old',f,(-.22,-.01,-.15),(.22,.45,.15),.022,420))
    b.add(sculpt('leather',lambda p:np.maximum(sd_box(p,(0,.345,.02),(.165,.085,.105),.06),-(sd_box(p,(0,.27,-.02),(.15,.10,.10),.05)))-.006*noise3(p*11),(-.2,.2,-.13),(.2,.47,.16),.02,260))
    b.add(sculpt('leather',lambda p:sd_box(p,(0,.13,.105),(.085,.065,.03),.03)-.006*noise3(p*14),(-.12,.04,.05),(.12,.22,.16),.016,140))
    for x in(-.075,.075): b.add(tube('leather',spline([(x,.42,.09),(x,.34,.135),(x,.24,.128),(x,.19,.115)],7),.011,5,flat=.4)); b.add(tube('brass',[(x-.014,.235,.137),(x+.014,.235,.137),(x+.014,.262,.139),(x-.014,.262,.139),(x-.014,.235,.137)],.0025,4)); b.add(tube('leather',spline([(x*1.2,.40,-.07),(x*1.5,.30,-.17),(x*1.6,.14,-.16),(x*1.5,.05,-.08)],9),.014,5,flat=.35))
    b.add(tube('cloth_green',spline([(-.21,.475,.0),(-.1,.485,.004),(.1,.483,-.003),(.21,.47,.0)],7),[.052,.058,.057,.057,.057,.058,.051],10)); b.add(tube('rope',spline([(.16,.40,.05),(.21,.33,.07),(.215,.22,.06),(.18,.17,.05),(.16,.26,.06),(.17,.38,.05)],10),.008,5)); return b.mesh()
@prop('glade_bedroll',col='cyl',mass=2.,sound='cloth')
def glade_bedroll():
    b=Bag(); 
    for i in range(3): r=.11-.028*i; b.add(tube('cloth_tweed' if i!=1 else 'cloth_linen',[(-.30+.012*i,.115,0),(-.1,.112,.004),(.1,.118,-.003),(.30-.012*i,.115,0)],[r*.96,r*1.02,r,r*.97],12))
    for x in(-.17,.17): b.add(lathe('leather',[(.114,-.012),(.119,-.009),(.119,.009),(.114,.012)],14).rot(z=90).move(x,.115,0))
    return b.mesh()
def bedroll_open(seed=0,l=1.75,w=.68):
    """slept-in bedroll, blanket thrown back, a dent where the sleeper lay"""
    f=lambda x,z:.035+.045*np.exp(-((np.abs(x)-w*.40)/.09)**2)*1+.012*noise3(np.stack([x*6,z*4,x*0+seed],1))-.02*np.exp(-(x/.2)**2-((z+.2)/.5)**2); e=lambda x,z:np.clip(np.minimum((w/2-np.abs(x))/.06,(l/2-np.abs(z))/.06),0,1)
    b=Bag().add(grid('cloth_linen',w,l,10,16,lambda x,z:f(x,z)*e(x,z))); k=lambda x,z:.055+.05*np.abs(np.sin(x*7+z*5+seed))*np.clip(.3+z,0,1)+.03*noise3(np.stack([x*4,z*4,x*0+3],1))
    m=grid('cloth_tweed',w*1.25,l*.62,14,14,lambda x,z:k(x,z)*np.clip(np.minimum((w*.625-np.abs(x))/.05,(l*.31-np.abs(z))/.05),0.05,1)); b.add(m.rot(y=9).move(.10,.02,l*.24)); b.add(sculpt('cloth_sack',lambda p:sd_ellipsoid(p,(0,.07,0),(.22,.075,.13))-.012*noise3(p*10),(-.25,-.01,-.16),(.25,.17,.16),.025,200).rot(y=8).move(-.02,.02,-l*.40)); return b.mesh()
@prop('glade_boot',col='box',mass=.7,sound='cloth')
def glade_boot():
    f=lambda p:smin(smin(sd_capsule(p,(0,.06,-.05),(0,.27,-.06),.052,.062),sd_ellipsoid(p,(0,.045,.06),(.043,.042,.125)),.05),sd_ellipsoid(p,(0,.03,-.05),(.042,.035,.06)),.03)-.005*np.sin(p[:,1]*70+4*noise3(p*12))*(p[:,1]>.09)
    m=sculpt('leather_old',lambda p:np.maximum(np.maximum(f(p),-p[:,1]+.008),-(sd_capsule(p,(0,.16,-.057),(0,.4,-.062),.040,.052))),(-.08,0,-.14),(.08,.30,.20),.013,520); s=prism('leather',[(-.036,-.10),(.036,-.10),(.042,-.02),(.036,.03),(.048,.10),(.034,.175),(0,.192),(-.034,.175),(-.048,.10),(-.036,.03),(-.042,-.02)],.012); m+=s
    for i in range(4): y=.10+.035*i; m+=tube('rope',[(-.03,y,-.0+.006*i),(0,y+.012,.012-.004*i),(.03,y,-.0+.006*i)],.0035,4)
    return m
@prop('glade_basket',col='box',mass=.6,sound='wood')
def glade_basket():
    """tiny wicker basket heaped with picked mushrooms"""
    b=Bag(); n=16; b.add(lathe('wicker',[(0,.006),(.085,.006),(.088,0),(.108,.05),(.120,.095),(.124,.10),(.116,.102),(.104,.052),(.084,.014),(0,.014)],n).scale(1.15,1,.85)); b.add(tube('wicker',[(math.cos(t)*.139,.098+.004*math.sin(t*9),math.sin(t)*.103) for t in np.linspace(0,6.283,19)],.009,5)); b.add(tube('wicker',spline([(-.135,.095,0),(-.12,.20,.0),(0,.255,0),(.12,.20,0),(.135,.095,0)],13),.008,5))
    from props.plants import mushroom
    for i in range(9): a=i*2.4; r=.09*math.sqrt(i/9); b.add(mushroom(.06,.034,('flat','red','bell')[i%3],i,7).rot(x=40*math.cos(a*2),z=70*math.sin(a)).move(math.cos(a)*r*1.1,.075+.02*(i<4),math.sin(a)*r*.8))
    return b.mesh()
@prop('glade_log',col='cyl',mass=1.6,sound='wood',axis='x')
def glade_log(): return limb('bark_oak',[(-.21,.055,0),(-.07,.052,.006),(.08,.056,-.004),(.21,.055,0)],[.052,.055,.054,.05],8,3,cap=False)+lathe('end_grain',[(.052,0),(0,.004)],8,uv_rep=1).rot(z=-90).move(.21,.055,0)+lathe('end_grain',[(.052,0),(0,.004)],8,uv_rep=1).rot(z=90).move(-.21,.055,0)
@prop('glade_helmet',col='cyl',mass=1.4,sound='metal')
def glade_helmet():
    b=Bag().add(lathe('steel',[(.128,0),(.131,.004),(.126,.03),(.123,.07),(.105,.135),(.068,.180),(.025,.200),(0,.203),(.0,.198),(.064,.172),(.099,.13),(.117,.07),(.122,.0)],14).scale(.88,1,1.06)); b.add(lathe('iron_rust',[(.130,.004),(.135,.008),(.133,.034),(.127,.036)],14).scale(.88,1,1.06)); b.add(tube('iron_rust',spline([(0,.03,.136),(0,.09,.130),(0,.155,.095),(0,.200,.02),(0,.17,-.075),(0,.06,-.128)],12),.010,5,flat=.5)); b.add(box('iron_rust',.026,.11,.006,.002).move(0,-.055,.139)); return b.mesh().move(0,.055,0)
@prop('glade_coin',col='cyl',mass=.02,sound='metal')
def glade_coin(): return lathe('gold',[(0,0),(.013,0),(.014,.001),(.013,.0024),(.010,.0020),(0,.0022)],10,uv_rep=1)
@prop('glade_coin_silver',col='cyl',mass=.02,sound='metal')
def glade_coin_silver(): return lathe('silver',[(0,0),(.012,0),(.013,.001),(.012,.0022),(.009,.0018),(0,.002)],10,uv_rep=1)
@prop('glade_pan',col='cyl',mass=1.6,sound='metal')
def glade_pan():
    return lathe('iron_cast',[(0,0),(.07,.002),(.108,.022),(.128,.075),(.134,.13),(.140,.134),(.130,.136),(.122,.075),(.10,.028),(0,.012)],14)+tube('iron_cast',spline([(-.132,.122,0),(-.12,.23,.0),(0,.275,0),(.12,.23,0),(.132,.122,0)],11),.006,5)
@prop('glade_swing',col='hull',mass=5.,sound='wood')
def glade_swing():
    """plank seat on two old ropes that meet at one knot"""
    b=Bag().add(_j(box('wood_grey',.62,.035,.21,.007,seg=2),2,.004,5)); H=3.05; g=_rs(4)
    for s in(-1,1):
        b.add(tube('rope',spline([(s*.255,-.02,0),(s*.255,.05,0),(s*.25,.55,.004),(s*.19,1.5,-.006),(s*.10,2.4,.004),(s*.015,H,0)],16),.0125,5)); b.add(sphere('rope',.024,7,5).move(s*.255,-.045,0))
        for y in(.42,1.25): x=np.interp(y,[.05,.55,1.5,2.4,H],[.255,.25,.19,.10,.015])*s; b.add(hang_card('ivy_green',(x,y+.25,.0),.20,.32,g.uniform(0,360),.1,int(y*9),3,.3))
    return b.mesh().move(0,.069,0)
def birdhouse(seed=0):
    """crooked little house with a round door and a mossy roof; back at z=0 for hanging on a trunk"""
    b=Bag(); w,h,d=.21,.24,.17; hole=[(.034*math.cos(a),.145+.034*math.sin(a)) for a in np.linspace(0,6.283,11)[:-1]]
    b.add(prism('wood_grey',[(-w/2,0),(w/2,0),(w/2,h*.78),(0,h*1.22),(-w/2,h*.78)],.016).rot(x=-90).map(lambda v:v*[1,1,1]).move(0,0,0).map(lambda v:np.stack([v[:,0],v[:,1],v[:,2]+d],1)))
    b.add(prism('wood_grey',[(-w/2,0),(w/2,0),(w/2,h*.78),(0,h*1.22),(-w/2,h*.78)],.016).rot(x=-90)); [b.add(box('wood_grey',.014,h*.78,d,.003).move(s*(w/2-.007),0,d/2)) for s in(-1,1)]; b.add(box('wood_grey',w+.03,.014,d+.05,.003).move(0,-.012,d/2+.01))
    b.add(lathe('coal',[(.034,0),(0,.0005)],12).rot(x=90).move(0,.125,d+.0175)); b.add(tube('wood_dark',[(.040*math.cos(a),.125+.040*math.sin(a),d+.018) for a in np.linspace(0,6.283,13)],.006,5)); b.add(tube('wood_dark',[(0,.07,d),(0,.072,d+.075)],.007,5))
    for s in(-1,1): b.add(_j(box('wood_dark',.165,.014,d+.07,.004,seg=2),seed+s+3,.004,14).rot(z=-s*41).move(s*.060,h*1.03,d/2+.012)); b.add(_j(box('moss',.13,.016,d+.02,.006,seg=3),s+7,.012,18).rot(z=-s*41).move(s*.062,h*1.03+.014,d/2+.0))
    return b.mesh()
def arrow_sign(seed=0):
    """small crooked post with an arrow-shaped board pointing to -z when yaw=0 ... the board's face looks +z, the tip points to -x"""
    b=Bag().add(limb('bark_oak',[(0,-.2,0),(.008,.3,.01),(-.012,.75,0),(.004,1.06,.004)],[.038,.034,.031,.028],7,seed+2)); A=[(-.40,.10),(-.27,.205),(-.262,.165),(.285,.178),(.30,.02),(.262,.024),(-.255,.03),(-.268,-.01)]; b.add(_j(prism('wood_plank',A,.024).rot(x=-90),seed,.004,8).rot(z=-5).move(.02,.76,.058)); b.add(quad('chalk_arrow',(.20,.0,0),(-.24,.0,0),(-.24,.13,0),(.20,.13,0),uv='fit').flip().rot(z=-5).move(.02,.80,.0625))
    for x in(-.012,.03): b.add(lathe('iron_rust',[(.009,0),(.007,.005),(0,.007)],6).rot(x=90).move(x,.835,.060))
    return b.mesh()
def axe_stump(seed=0,r=.36,h=.44):
    """chopping block with the axe still biting in"""
    from props.rocks import moss_layer as ml
    g=_rs(seed); A=np.linspace(0,2*math.pi,19); q=lambda y,k:[(math.cos(a)*r*k*(1+.07*math.sin(5*a+seed)+.05*math.sin(3*a)),y,math.sin(a)*r*k*(1+.07*math.sin(5*a+seed)+.05*math.sin(3*a))) for a in A]; V=[];U=[]; ys=[(-.1,1.5),(.06,1.22),(.2,1.05),(h*.8,1.0),(h,.98)]
    for y,k in ys: V+=q(y,k); U+=[(a/6.283*3,y/1.6) for a in A]
    F=[]; 
    for i in range(4):
        for j in range(18): a=i*19+j; F+=[[a,a+19,a+20],[a,a+20,a+1]]
    m=Mesh().add('bark_oak',V,F,U); T=np.array(q(h,.98)); m.add('end_grain',np.vstack([[0,h+.008,0],T]),[[0,1+(j+1),1+j] for j in range(18)],np.vstack([[.5,.5],np.stack([.5+T[:,0]/r*.46,.5+T[:,2]/r*.46],1)])); m+=ml(m,amount=.42,thick=.03,seed=seed,up=.1,freq=4)
    for i in range(6): a=i*1.05; m+=limb('bark_oak',spline([[math.cos(a)*r*.9,.16,math.sin(a)*r*.9],[math.cos(a)*r*1.4,.05,math.sin(a)*r*1.4],[math.cos(a+.2)*r*2.1,-.06,math.sin(a+.2)*r*2.1]],6),taper(.09,.02,6),5,i,cap=False)
    ax=Bag().add(tube('wood_grey',spline([(0,0,0),(.01,.25,.0),(-.005,.50,0),(.02,.72,0)],10),[.016,.0165,.015,.015,.015,.0155,.016,.017,.020,.021],7,flat=1.35)); hd=prism('iron_rust',[(-.045,-.05),(-.05,.045),(.03,.035),(.10,.075),(.135,.0),(.105,-.085),(.03,-.04)],.034).move(0,-.017,0); V,F_,U_=hd.parts['iron_rust']; V=V.copy(); V[:,1]*=np.interp(V[:,0],[-.05,.03,.135],[1.1,1.,.06]); hd.parts['iron_rust']=(V,F_,U_); ax.add(hd.rot(x=90).move(0,.0,0)); return m+ax.mesh().rot(z=-52).rot(y=35).move(-.02,h+.075,.03)
def ribbon_tied(seed=0,L=.7,mat='cloth_red_felt',w=.035):
    """strip of cloth tied to a branch, hangs from the origin, two uneven tails"""
    g=_rs(seed); b=Bag().add(sphere(mat,.022,7,5).move(0,-.03,0))
    for k in range(2): l=L*g.uniform(.65,1.); t=np.linspace(0,1,8); a=g.uniform(0,6.28); P=np.stack([.05*k+.05*np.sin(t*7+seed+k)*t,-.01-l*t,.05*np.cos(t*6+k*2)*t],1); b.add(ribbon(mat,P,w,[math.cos(a),0,math.sin(a)],metres=True,both=True))
    return b.mesh()
def rope_down(h=6.,seed=0,drop=5.2):
    """rope knotted round a root at the origin, runs along the ground (+z) for .0 and over the rim. see zone file"""
    return None
def firepit(seed=0,r=.42):
    """ring of sooty stones, ash and burnt log ends, long cold"""
    g=_rs(seed); b=Bag(); from props.plants import patch_free
    b.add(patch_free('coal',r*.92,.05,seed,14,3)); 
    for i in range(11): a=i*.571+g.uniform(-.1,.1); s=g.uniform(.10,.165); b.add(rock('cave_wall',s,seed*20+i%5,70,.7,.4).rot(y=g.uniform(0,360)).move(math.cos(a)*r,-.03,math.sin(a)*r))
    for i in range(6): a=i*1.05+.3; L=g.uniform(.28,.5); b.add(limb('bark_black',[(math.cos(a)*L,.05,math.sin(a)*L),(math.cos(a)*L*.5,.085,math.sin(a)*L*.5),(math.cos(a)*.04,.11,math.sin(a)*.04)],[.045,.042,.018],6,seed+i)) 
    for i in range(9): a=g.uniform(0,6.28); q=g.uniform(.05,.3); b.add(rock('coal',.03,i%4,24,.7,.5).move(math.cos(a)*q,.045,math.sin(a)*q))
    return b.mesh()
