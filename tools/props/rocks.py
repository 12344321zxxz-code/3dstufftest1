"""Boulders, dripstone, crystals + helpers that dress the real cave shell."""
from holelib import *
from props.roots import *
from props.roots import _unit,_tang,_smooth,_edge_dist
import holelib.world as _W

def _rs(s): return np.random.default_rng(int(s)*11+5)
def facet(m,e=.0004):
    """force flat facets (crystals): nudge every triangle out along its own normal so normals do not merge"""
    o=Mesh()
    for k,(v,f,u) in m.parts.items(): T=v[f]; n=_unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])); o.add(k,(T+n[:,None]*e).reshape(-1,3),np.arange(len(f)*3).reshape(-1,3),u[f].reshape(-1,2))
    return o
def moss_layer(m,mat='moss',amount=.5,thick=.05,seed=0,up=.35,freq=2.2,only=None,subdiv=None):
    """second skin of lumpy moss on the up-facing parts of ANY mesh. The skin dives under the surface where it ends, so the edge is organic. amount 0..1"""
    V=[];F=[];o=0
    for k,(v,f,u) in m.parts.items():
        if only and k not in only: continue
        V.append(v);F.append(f+o);o+=len(v)
    if not V: return Mesh()
    V=np.vstack(V);F=np.vstack(F); key=np.round(V*2000).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=V[fi];F=inv.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    def nrm(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,j],n) for j in range(3)]; return _unit(N)
    N=nrm(V,F)
    def field(V,N): return (np.clip((N[:,1]-up)/.55,-1,1)*.55+.75*noise3(V*freq+seed*3.1)+.35*noise3(V*freq*3.1+seed)+(amount-.5)*1.6)
    g=field(V,N); F=F[(g[F]>-.35).any(1)]
    if len(F)==0: return Mesh()
    if subdiv or (subdiv is None and len(F)<420):
        E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); U,ie=np.unique(E,axis=0,return_inverse=True); ie=ie.ravel()+len(V); n=len(F); a,b,c=ie[:n],ie[n:2*n],ie[2*n:]; V2=np.vstack([V,V[U].mean(1)]); N2=np.vstack([N,_unit(N[U].sum(1))]); F=np.vstack([np.stack(q,1) for q in ((F[:,0],a,c),(a,F[:,1],b),(c,b,F[:,2]),(a,b,c))]); V,N=V2,N2; g=field(V,N); F=F[(g[F]>-.2).any(1)]
    if len(F)==0: return Mesh()
    d=np.clip(g,-.3,1.1)*thick*(1+.5*noise3(V*freq*6)); d=np.where(g<0,np.minimum(d*1.6,-.004),d); W=V+N*d[:,None]; u,iv=np.unique(F,return_inverse=True); return Mesh().add(mat,W[u],iv.reshape(-1,3),np.zeros((len(u),2))).boxuv()

@lru_cache(None)
def _boulder(seed,size,mat,tris,squash,craggy):
    g=_rs(seed); D=_unit(g.normal(0,1,(15,3))*[1,.8,1]); o=size*g.uniform(.27,.46,15); D[0]=[0,-1,0]; o[0]=size*.27*1.0; ax=_unit(np.array([g.normal(0,.3),1,g.normal(0,.3)])); s=seed*5.3
    def f(p):
        q=p/np.array([1,squash,1]); d=np.linalg.norm(q,axis=1)-size*.5
        for n,k in zip(D,o): d=smax(d,q@n-k,size*.022)
        h=p@ax/size; st=np.abs(((h*4.2+.35*noise3(p/size*2+s))%1)-.5)*2; d=d+size*.045*craggy*(1-np.clip(st*2.6,0,1))+size*.03*craggy*np.sign(st-.55)*.5; d=d-size*.075*craggy*fbm(p/size*2.6+s,4)-size*.045*craggy*ridge(p/size*3.4+s,3); return d*.8
    e=size*.72; m=sculpt(mat,f,[-e,-e*squash,-e],[e,e*squash,e],res=size/20,tris=tris); m=_slim(m,tris); lo,hi=m.bounds(); return m.move(0,-lo[1]-size*.05,0)
def rock_big(seed=0,size=1.0,mat='cave_wall',tris=420,squash=.75,craggy=1.0,moss=.0):
    """craggy boulder with strata, sunk slightly into the ground. moss 0..1 adds a moss skin"""
    m=_boulder(seed,round(float(size),2),mat,tris,squash,craggy).rot(y=seed*67);
    return m+moss_layer(m,amount=moss,thick=.03+.03*size,seed=seed) if moss else m.copy()
def rock_cluster(r=.8,seed=0,mat='cave_wall',n=7,moss=0.):
    """one big rock leaning on smaller ones with rubble"""
    g=_rs(seed); b=Bag(); b.add(rock_big(seed,r*1.05,mat,320,.8).rot(z=g.uniform(-10,10)))
    for i in range(n): a=i*2.4+g.uniform(-.4,.4); q=r*g.uniform(.5,1.0); s=r*g.uniform(.16,.52)*(1.2-.5*q/r); b.add(rock_big(seed%4*10+i%6+1,.5,mat,110,.7).scale(s/.5).rot(x=g.uniform(-20,20),y=g.uniform(0,360)).move(math.cos(a)*q,-.02*s,math.sin(a)*q))
    for i in range(n*2): a=g.uniform(0,6.28); q=r*g.uniform(.8,1.35); b.add(_peb(int(g.integers(6)),mat).scale(r*g.uniform(.03,.10)).move(math.cos(a)*q,0,math.sin(a)*q))
    m=b.mesh(); return m+moss_layer(m,amount=moss,thick=.04,seed=seed) if moss else m
@lru_cache(None)
def _peb(k,mat):
    """unit pebble (radius ~1, 20 tris), base slightly sunk"""
    f=(1+5**.5)/2; V=_unit(np.array([[-1,f,0],[1,f,0],[-1,-f,0],[1,-f,0],[0,-1,f],[0,1,f],[0,-1,-f],[0,1,-f],[f,0,-1],[f,0,1],[-f,0,-1],[-f,0,1]],float)); F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]]
    V=V*(1+.42*noise3(V*1.1+k*5.7))[:,None]*[1,.68,1]; return Mesh().add(mat,V+[0,.42,0],F,np.zeros((12,2))).boxuv()
def _slim(m,tris):
    """decimate harder when sculpt() stops early"""
    import fast_simplification as fs; o=Mesh()
    for k,(v,f,u) in m.parts.items():
        key=np.round(v*20000).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=v[fi];F=inv.ravel()[f]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        if len(F)>tris*1.15: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=7)
        o.add(k,V,F,np.zeros((len(V),2)))
    return o.boxuv()
def ledge_rock(w=1.6,d=.7,h=.35,seed=0,mat='cave_wall',tris=360):
    """natural shelf that sticks out of a wall (wall at z=0, sticks out to +z)"""
    s=seed*4.1; g=_rs(seed)
    def f(p): x,y,z=p.T; e=d*np.sqrt(np.clip(1-(2*x/w)**2,.0,1))*(1+.25*noise3(np.stack([x*2+s,x*0,x*0],1))); q=smax(z-e+(h-y)*.9*(z>0)*np.clip((h-y)/h,0,1),y-h+.02*np.abs(((y*14)%1)-.5),.05); q=smax(q,-y+.35*np.clip(z,0,9)*0-.0,.04); return (smax(q,-z-.25,.02)-.05*fbm(p*3.2+s,4))*.75
    return sculpt(mat,f,[-w/2-.1,-.1,-.3],[w/2+.1,h+.12,d*1.35],res=max(.035,w/38),tris=tris)

# ------------------------------------------------------------------ dripstone
def _drip_profile(L,r,n,g):
    s=np.linspace(0,1,n); R=r*((1-s)**1.35*.78+.22*(1-s)**.4)*(1+.09*np.sin(s*g.uniform(18,30)+g.uniform(0,6)))+r*.75*np.exp(-s*13); return s,R
def stalactite(L=1.0,r=.12,seed=0,mat='stalactite',seg=None):
    """dripstone cone hanging from the ORIGIN down to y=-L, wide root for burying in the ceiling"""
    g=_rs(seed); n=int(np.clip(L*7,6,13)); s,R=_drip_profile(L,r,n,g); P=np.stack([L*.03*np.sin(s*3+seed),.12*r*4-s*(L+.48*r),L*.03*np.cos(s*2.3+seed)],1); R[-1]=0; m=limb(mat,P,R,seg or(8 if r>.09 else 6),seed,lobe=.10,knot=.22,twist=.5,cap=False)
    if L>.7:
        for i in range(2): a=g.uniform(0,6.28); m+=stalactite(L*g.uniform(.18,.4),r*g.uniform(.3,.5),seed*3+i+1,mat,5).move(math.cos(a)*r*1.35,0,math.sin(a)*r*1.35)
    return m
def stalagmite(L=.8,r=.16,seed=0,mat='stalactite'):
    """grows up from y=0, blunt wet tip, flowstone foot"""
    g=_rs(seed); n=int(np.clip(L*8,6,12)); s=np.linspace(0,1,n); R=r*((1-s)**.8*.72+.28)*(1+.08*np.sin(s*26+seed))+r*1.1*np.exp(-s*11); R[-1]=r*.10; P=np.stack([L*.04*np.sin(s*3+seed),-.04+s*L,L*.04*np.cos(s*2+seed)],1); m=limb(mat,P,R,9,seed,lobe=.10,knot=.20,twist=.4)
    for i in range(int(g.integers(1,4))): a=g.uniform(0,6.28); q=r*g.uniform(1.3,2.1); l=L*g.uniform(.15,.5); m+=limb(mat,[[math.cos(a)*q,-.03,math.sin(a)*q],[math.cos(a)*q,l*.4,math.sin(a)*q],[math.cos(a)*q,l,math.sin(a)*q]],[r*.62,r*.38,r*.1],6,seed+i)
    return m
def column_drip(h=3.0,seed=0,r=.22,mat='stalactite'):
    """stalactite and stalagmite grown together, floor (y=0) to ceiling (y=h)"""
    g=_rs(seed); n=int(np.clip(h*4.5,9,22)); s=np.linspace(0,1,n); w=g.uniform(.38,.62); R=r*(.55+1.5*np.abs(s-w)**1.6+.10*np.sin(s*h*9+seed))+r*1.0*np.exp(-s*h*3.2)+r*1.2*np.exp(-(1-s)*h*3.0); P=np.stack([.05*h*.4*np.sin(s*4+seed),-.06+s*(h+.14),.05*h*.4*np.cos(s*3+seed)],1); b=Bag().add(limb(mat,P,R,11,seed,lobe=.13,knot=.20,twist=.5,cap=False))
    for i in range(6): a=i*1.05+g.uniform(-.3,.3); q=r*g.uniform(1.2,2.0); L=h*g.uniform(.07,.28); b.add(stalactite(L,r*g.uniform(.2,.4),seed*7+i,mat,6).move(math.cos(a)*q,h,math.sin(a)*q))
    for i in range(4): a=i*1.6+g.uniform(-.4,.4); q=r*g.uniform(1.7,2.5); b.add(stalagmite(h*g.uniform(.05,.16),r*.3,seed*5+i,mat).move(math.cos(a)*q,0,math.sin(a)*q))
    for i in range(7):     # drapery ribs down the shaft
        a=i*.9; k=np.linspace(0,1,8); y=h*(1-k*g.uniform(.3,.6)); q=np.interp(y/h,s,R)*.96; b.add(limb(mat,np.stack([np.interp(y/h,s,P[:,0])+np.cos(a+k*.4)*q,y,np.interp(y/h,s,P[:,2])+np.sin(a+k*.4)*q],1),taper(r*.17,r*.03,8),4,i,cap=False))
    return b.mesh()
def stalactite_field(z,area,n=40,seed=0,minlen=.2,maxlen=1.6,mat='stalactite',mites=.35,gap=.7,low=False,away=(),box=None,thick=1.0):
    """dripstone hung on the REAL ceiling, in clusters. Long ones grow where the ceiling is high; nothing goes below 2.05 m unless low=True
    (then it gets a collision cylinder and a walkable gap of `gap` to walls and neighbours). mites = share that has a stalagmite below."""
    g=np.random.default_rng(seed*23+_W.hash_(area)); y0=AREAS[area]['y'] if not AREAS[area].get('river') else -1.55; P,N=sample_surface(area,n*3,'ceil',seed+7,.10,ymin=1.3,away=away,box=box); b=Bag(); lows=[]; c=0
    if len(P)==0: return Mesh()
    f=noise3(P*np.array([.7,0,.7])+seed*5); o=np.argsort(-f+g.normal(0,.25,len(P)))
    for i in o:
        if c>=n: break
        p=P[i]; H=p[1]-y0; L=minlen+(maxlen-minlen)*g.random()**2.4*(1.0 if f[i]>0 else .5); r=(.035+.085*L**.75)*thick*g.uniform(.75,1.25); lim=H-2.05
        if L>lim:
            e=float(_edge_dist(area,[p[0]],[p[2]])[0])
            if low and L>lim+.2 and (e>gap+r or e<r*.8) and all(math.hypot(p[0]-q[0],p[2]-q[1])>gap+r+q[2] for q in lows): L=min(L,H-.05); lows.append((p[0],p[2],r)); k=r*.8; z.cyls.append(dict(c=np.array([p[0],p[1]-L*.45,p[2]]),r=float(k),hh=float(L*.45),q=quat(np.eye(3)),surface='stone')) if z is not None else None
            else: L=lim
        if L<max(.10,minlen*.5): continue
        b.add(stalactite(L,r,seed*100+int(i),mat).rot(y=g.uniform(0,360)).move(*p)); c+=1
        if g.random()<mites and not AREAS[area].get('river'):
            fl=floor_y(p[0],p[2],y=y0+.9); e=float(_edge_dist(area,[p[0]],[p[2]])[0]); l=min(L*g.uniform(.2,.6),.9); rr=r*g.uniform(.9,1.4)
            if (e>gap+rr*2 or e<rr*3) and all(math.hypot(p[0]-q[0],p[2]-q[1])>gap+rr+q[2] for q in lows): b.add(stalagmite(l,rr,seed*90+int(i),mat).move(p[0],fl,p[2])); lows.append((p[0],p[2],rr)); z.cyls.append(dict(c=np.array([p[0],fl+l*.4,p[2]]),r=float(rr),hh=float(l*.4),q=quat(np.eye(3)),surface='stone')) if z is not None else None
    M=b.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M
def cave_teeth(w=1.8,h=2.2,seed=0,mat='stalactite',gap=1.2):
    """a mouth: stalactites and stalagmites along the edges of an opening w x h (plane z=0), middle `gap` metres stays open below 1.95 m"""
    g=_rs(seed); b=Bag()
    for i in range(int(w*7)): x=g.uniform(-w/2,w/2); side=abs(x)>gap/2; L=g.uniform(.5,1.25)*h*.6 if side else min(g.uniform(.1,.35),h-1.95+.0); L=max(L,.1); b.add(stalactite(L,.03+.07*L,seed*9+i,mat).move(x,h+.03,g.uniform(-.18,.18)))
    for i in range(int(w*4)): x=g.choice([-1,1])*g.uniform(gap/2+.08,max(w/2,gap/2+.1)); l=g.uniform(.15,.6); b.add(stalagmite(l,.05+.08*l,seed*7+i,mat).move(x,0,g.uniform(-.2,.2)))
    return b.mesh()
def flowstone_on_walls(z,area,n=8,seed=0,r=(.035,.10),mat='stalactite',away=(),box=None):
    """n curtains of dripstone: tight groups of ribs that run straight down the real walls, with drip tips at the top edge"""
    g=np.random.default_rng(seed*37+_W.hash_(area)); y0=AREAS[area]['y']; P,N=sample_surface(area,n,'wall',seed+41,.8,1.1,None,away,box); b=Bag(); S=[];M=[];L=[];R=[]
    for p,nn in zip(P,N):
        t=_tang(np.cross(nn,[0,1.,0])[None],np.cross(nn,[0,1.,0]))[0]; k=int(g.integers(4,9)); w=g.uniform(.10,.16)
        for i in range(k): u=(i-(k-1)/2)*w; q=p+t*u+[0,.18*math.cos(u*3)+g.normal(0,.05),0]; S.append(q+nn*.35);M.append(nn);R.append(g.uniform(*r)*(1.1-abs(u)*.6)); L.append(max(.5,(p[1]-y0)*g.uniform(.45,1.05)))
    if not S: return Mesh()
    ok,hp,hn,_=rays(np.array(S),-np.array(M),.8); i=np.where(ok)[0]
    for j,(p,nn) in enumerate(crawl(hp[i],hn[i],np.repeat([[0,-1.,0]],len(i),0),np.array(L)[i],.16,seed,.10,area,[0,-4.,0])):
        if len(p)<4: continue
        n_=len(p); s=np.linspace(0,1,n_); q=R[i[j]]; rr=q*(.55+.75*np.exp(-s*7)+.35*s**3)*(1+.14*np.sin(s*n_*1.3+j)); off=rr*.25; off[0]=-q*1.2; b.add(limb(mat,_smooth(p,2)+nn*off[:,None],rr,6,seed+j,lobe=.10,knot=.25,twist=.4,cap=False))
    m=b.mesh()
    if z is not None and m.parts: z.put(m,0,0,0,area=area)
    return m

# ------------------------------------------------------------------ crystals
def _xtal(L,r,seed,mat):
    g=_rs(seed); A=np.linspace(0,2*math.pi,7)+g.uniform(0,1); R=r*g.uniform(.8,1.15,7); R[-1]=R[0]; t=tile(mat); lay=[(0,.82),(L*.72,1.),(L*.80,.93)]; V=[];
    for y,k in lay: V+=[[math.cos(a)*q*k,y,math.sin(a)*q*k] for a,q in zip(A,R)]
    V+=[[g.normal(0,r*.3),L,g.normal(0,r*.3)]]; F=[]
    for i in range(2):
        for j in range(6): a=i*7+j; F+=[[a,a+7,a+8],[a,a+8,a+1]]
    for j in range(6): F.append([14+j,21,14+j+1])
    V=np.array(V); U=np.stack([np.append(np.tile(np.arange(7)/6.,3),.5)*r*6.28/t*1.0,V[:,1]/t],1); return facet(Mesh().add(mat,V,F,U))
def crystal_cluster(seed=0,size=.5,n=11,mat='crystal_blue',base='cave_wall'):
    """scintillating crystals bursting from a rock foot"""
    g=_rs(seed); b=Bag().add(rock_big(seed+2,size*.95,base,150,.45))
    for i in range(n): a=i*2.399; q=size*.34*math.sqrt(i/n); L=size*g.uniform(.45,1.15)*(1.15-.8*i/n); d=q/size*95+g.uniform(-9,9); b.add(_xtal(L,L*g.uniform(.10,.17),seed*31+i,mat).rot(z=-d).rot(y=-math.degrees(a)).move(math.cos(a)*q,size*.10,math.sin(a)*q))
    for i in range(6): a=g.uniform(0,6.28); q=size*g.uniform(.4,.75); b.add(_xtal(size*g.uniform(.08,.2),size*.03,seed*7+i,mat).rot(z=g.uniform(-50,50)).rot(y=g.uniform(0,360)).move(math.cos(a)*q,-.01,math.sin(a)*q))
    return b.mesh()
def crystals_on_surface(z,area,n=8,seed=0,size=(.12,.4),where='wall|ceil',mat='crystal_blue',away=(),box=None):
    """crystal sprays growing out of the real walls/ceiling"""
    g=np.random.default_rng(seed*3+_W.hash_(area)); P,N=sample_surface(area,n,where,seed+21,.5,.3,None,away,box); b=Bag()
    for i,(p,nn) in enumerate(zip(P,N)):
        s=g.uniform(*size); t=_tang(nn[None],np.array([.3,1,.2]))[0]; w=np.cross(t,nn); M=np.stack([t,nn,w],1); b.add(join(*[_xtal(s*g.uniform(.4,1.),s*g.uniform(.06,.12),seed*50+i*9+k,mat).rot(z=g.uniform(-52,52)).rot(y=k*51) for k in range(7)]).map(lambda v:v@M.T+p-nn*.03))
    m=b.mesh()
    if z is not None and m.parts: z.put(m,0,0,0,area=area)
    return m

# ------------------------------------------------------------------ floor scatter + pillars
def pebble_scatter(z,area,n=60,seed=0,mat=None,size=(.015,.09),near_wall=True,away=(),big=.05):
    """rubble on the real floor: many pebbles, some fist to head-size stones hugging the walls. One static mesh, no collision"""
    mat=mat or{'cave_floor':'cave_wall','sand_floor':'cave_wall','mud_floor':'cave_wall'}.get(AREAS[area]['floor'],'stone_floor' if AREAS[area]['walls']=='stone_wall' else 'cave_wall'); g=np.random.default_rng(seed*29+_W.hash_(area)); P,N=sample_surface(area,n*3,'floor',seed+2,0,away=away);
    if len(P)==0: return Mesh()
    d=_edge_dist(area,P[:,0],P[:,2]); w=np.exp(-d/.45)+.12 if near_wall else np.ones(len(P)); i=g.choice(len(P),min(n,len(P)),False,p=w/w.sum()); b=Bag()
    for p,e in zip(P[i],d[i]): s=size[0]+(size[1]-size[0])*g.random()**3; s=s*2.4 if e<.3 and g.random()<big*4 else s; b.add(_peb(int(g.integers(6)),mat).scale(s,s*g.uniform(.7,1.1),s*g.uniform(.7,1.2)).rot(y=g.uniform(0,360)).move(*p))
    M=b.mesh()
    if z is not None: z.put(M,0,0,0,area=area)
    return M
def rock_pillar_dress(z,area,seed=0,mat='cave_wall',which=None,moss=True):
    """dress the free-standing pillars of a cavern (holes of the area): rock feet, dripstone skirts, flow ribs, moss. which = list of pillar indices"""
    W=AREAS[area]['W']; g=np.random.default_rng(seed+77); out=[]
    for k,ring in enumerate(W.interiors):
        if which is not None and k not in which: continue
        n=max(4,int(ring.length/1.5)); b=Bag()
        for i in range(n):
            q=ring.interpolate((i+g.uniform(-.3,.3))/n,normalized=True); c=Polygon(ring).centroid; d=np.array([q.x-c.x,q.y-c.y]); d/=np.linalg.norm(d)+1e-9; s=g.uniform(.35,.95); x,zz=q.x-d[0]*s*.12,q.y-d[1]*s*.12
            b.add(rock_big(int(g.integers(12)),.8,mat,170,.8).scale(s/.8,s/.8*g.uniform(.6,1.3),s/.8).rot(y=g.uniform(0,360)).move(x,floor_y(q.x+d[0]*.25,q.y+d[1]*.25,y=AREAS[area]['y']+.9),zz))
        m=b.mesh(); z.put(m,0,0,0,area=area,col='mesh'); x0,z0,x1,z1=ring.bounds; bx=(x0-.5,z0-.5,x1+.5,z1+.5); flowstone_on_walls(z,area,max(2,int(ring.length*.35)),seed+k,box=bx)
        if moss: moss_patches(z,area,int(ring.length*.7),seed+k,box=bx,where='wall',ymax=3.5)
        out.append(m)
    return out

# ------------------------------------------------------------------ movable
@prop('rock_small_a',col='hull',mass=1.2,sound='stone')
def rock_small_a(): return _boulder(1,.19,'cave_wall',70,.7,.8)
@prop('rock_small_b',col='hull',mass=.7,sound='stone')
def rock_small_b(): return _boulder(5,.15,'cave_wall',60,.62,.8)
@prop('rock_small_c',col='hull',mass=2.4,sound='stone')
def rock_small_c(): return _boulder(8,.26,'cave_wall',90,.8,.8)
@prop('stalactite_shard',col='hull',mass=.9,sound='stone',brk='stalactite')
def stalactite_shard(): return stalactite(.36,.05,4,seg=7).rot(z=90).move(-.18,.05,0)
@prop('crystal_shard',col='hull',mass=.25,sound='glass',brk='crystal_blue')
def crystal_shard(): return _xtal(.17,.022,3,'crystal_blue').rot(z=82).move(.08,.022,0)
