"""halls: the Hall of Kings and its two vestibules, the skull arch corridor, the weeping statues, the control room.
Cold daylight falling down old wells against small warm votive candles; further south milk-white and hard machine light."""
from holelib import *
from holelib.world import *
from zones._ho import *
from zones._crit import retile, calm_moss, unstretch
XW,ZN=P(620,585); XE,ZS=P(780,938); XC=(XW+XE)/2; HW=(XE-XW)/2; SP=3.05; RISE=1.42           # hall outline, vault springing and rise
RZ=(-4.22,-1.21,1.87,4.96,8.02)                                                               # where the ribs stand
WELLS=((-16.95,-16.15,-3.25,-2.25),(-17.35,-15.75,2.75,4.25),(-16.95,-16.15,8.55,9.45))       # x0,x1,z0,z1 of the shafts up to daylight
KZ=(-5.50,-2.75,.33,3.42,6.50,9.40); KS=(4,0,2,3,5,1)
def vy(x): return SP+RISE*np.sqrt(np.clip(1-((np.asarray(x,float)-XC)/HW)**2,0,1))
def hall_shell(z):
    z.hide.append('a22'); m=Mesh()
    for mat,v,f,u in shell()['a22']:
        k=v[f][:,:,1].mean(1)<SP-.02 if mat=='stone_ceil' else np.ones(len(f),bool)
        if k.any(): m.add(mat,v,f[k],u)
    a=np.linspace(math.pi,0,25); xs=sorted(set(np.round(XC+HW*np.cos(a),4))|{w for q in WELLS for w in q[:2]}); xs=np.array([x for i,x in enumerate(xs) if i==0 or x-xs[i-1]>.02]); xs[0],xs[-1]=XW,XE
    zs=sorted(set(np.round(np.linspace(ZN,ZS,29),4))|{w for q in WELLS for w in q[2:]}); zs=np.array([q for i,q in enumerate(zs) if i==0 or q-zs[i-1]>.02]); zs[0],zs[-1]=ZN,ZS
    ys=vy(xs); s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(ys)))]); t=tile('stone_ceil'); V=[];U=[];n=len(xs)
    for q in zs:
        for i,x in enumerate(xs): V.append((x,ys[i]+(.025*noise3(np.array([[x*1.7,q*1.7,4.]]))[0] if 0<i<n-1 else 0),q)); U.append((s[i]/t,q/t))
    F=[]
    for j in range(len(zs)-1):
        for i in range(n-1):
            cx,cq=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
            if any(w[0]<cx<w[1] and w[2]<cq<w[3] for w in WELLS): continue
            k=j*n+i; F+=[[k,k+1,k+n+1],[k,k+n+1,k+n]]
    V=np.array(V);F=np.array(F);T=V[F]
    if np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1].sum()>0: F=F[:,::-1]
    m.add('stone_ceil',V,F,U); t=tile('stone_wall')
    for q,sg in ((ZN,1),(ZS,-1)):                                                             # lunettes over the end walls
        for i in range(n-1):
            v=[(xs[i],SP,q),(xs[i+1],SP,q),(xs[i+1],ys[i+1],q),(xs[i],ys[i],q)]; f=[[0,1,2],[0,2,3]]; m.add('stone_wall',v,f if sg>0 else [x[::-1] for x in f],[(p[0]/t,p[1]/t) for p in v])
    for x0,x1,q0,q1 in WELLS:                                                                 # the shafts
        Y=6.6; c=[(x0,q0),(x1,q0),(x1,q1),(x0,q1)]
        for a_,b_ in zip(c,c[1:]+c[:1]):
            mid=np.array([(x0+x1)/2,(q0+q1)/2]); y0,y1=float(vy(a_[0]))-.03,float(vy(b_[0]))-.03; L=math.dist(a_,b_); v=np.array([(a_[0],y0,a_[1]),(b_[0],y1,b_[1]),(b_[0],Y,b_[1]),(a_[0],Y,a_[1])]); f=np.array([[0,1,2],[0,2,3]]); nn=np.cross(v[1]-v[0],v[2]-v[0])
            if nn[0]*(mid[0]-a_[0])+nn[2]*(mid[1]-a_[1])<0: f=f[:,::-1]
            m.add('stone_wall',v,f,[(0,y0/t),(L/t,y1/t),(L/t,Y/t),(0,Y/t)])
        m.add('coal',[(x0,Y,q0),(x1,Y,q0),(x1,Y,q1),(x0,Y,q1)],[[0,1,2],[0,2,3]],[(0,0),(1,0),(1,1),(0,1)])
    for q0,q1 in ((ZN,1.40),(2.70,ZS)):                                                       # the low step the kings stand on
        n=int(round((q1-q0)/1.35)); e=np.linspace(q0,q1,n+1)
        for i in range(n): m+=box('stone_floor',1.44,.14,e[i+1]-e[i]-.008,.022).move(XW+.72,0,(e[i]+e[i+1])/2)
    z.shell(m,'a22')
def vrib(seed=0,d=.44,th=.24,half=0):
    """transverse vault rib of 17 wedge stones, in world height, centred on x=0 z=0"""
    from props._kit import block, uvshift
    a=np.linspace(math.pi,0,400); x,y=HW*np.cos(a),RISE*np.sin(a); s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(y)))]); n=17; e=np.interp(np.linspace(0,s[-1],n+1),s,a); m=Mesh(); R=np.random.default_rng(seed)
    for i in range(n):
        k=i==n//2; mt='statue_stone' if k or i%5==1 else 'statue_dark'; q=block(mt,1,th*(1.25 if k else 1),d*(1.12 if k else R.uniform(.95,1.03)),.02,seed*31+i,.004,seg=1,chip=.02 if R.random()<.3 else 0)
        def fn(v,a0=e[i],a1=e[i+1],k=k): u=(a0+a1)/2+v[:,0]*(a1-a0)*.985; o=v[:,1]-th-(.07 if k else 0)+.03; return np.stack([(HW+o)*np.cos(u),SP+(RISE+o)*np.sin(u),v[:,2]],1)
        g=q.map(fn); v,f,_=g.parts[mt]; T=v[f]-v.mean(0); m+=uvshift(g if np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()>0 else g.flip(),i)
    return m
def crop(m,fn):
    o=Mesh()
    for k,(v,f,u) in m.parts.items():
        q=fn(v[f].mean(1))
        if q.any(): i,inv=np.unique(f[q],return_inverse=True); o.add(k,v[i],inv.reshape(-1,3),u[i])
    return o
def torn(mat,w,L,seed,nx=6,nz=12,v0=0.,v1=1.,rag=.5,amp=.02):
    """worn piece of carpet: wrinkled sheet with eaten edges, lies flat, length along z"""
    m=quad(mat,(-w/2,0,L/2),(w/2,0,L/2),(w/2,0,-L/2),(-w/2,0,-L/2),nx,nz,uv='fit'); v,f,u=m.parts[mat]; c=v[f].mean(1); e=np.maximum(np.abs(c[:,0])/(w/2)*.93,np.abs(c[:,2])/(L/2)); n=noise3(c*[4,1,4]+seed*7.7); k=e+rag*.35*n<.93; u=u*[1,v1-v0]+[0,v0]
    v=v+np.stack([v[:,0]*0+.03*noise3(v*2+seed),.012+amp*np.maximum(0,noise3(v*[3,1,5]+seed+3)),v[:,0]*0],1); return Mesh().add(mat,v,f[k],u)
def milk(st,eyes,seed=0,y1=.42,mat='wax_white'):
    """white tears: runs that follow the front of a statue mesh from the eyes down"""
    import trimesh
    V=[];F=[];o=0
    for v,f,_ in st.parts.values(): V.append(v);F.append(f+o);o+=len(v)
    T=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False); R=np.random.default_rng(seed); m=Mesh()
    for i,(x,y) in enumerate(eyes):
        for b in range(2):
            ys=np.arange(y-.01*b,y1 if b==0 else y-R.uniform(.3,.9),-.03); xs=x+np.cumsum(R.normal(0,.006,len(ys)))+b*np.sign(x)*.012*np.arange(len(ys))**.5; loc,ri,_=T.ray.intersects_location(np.stack([xs,ys,xs*0+1.],1),np.tile([0,0,-1.],(len(xs),1)),multiple_hits=False)
            Z=np.full(len(xs),np.nan); Z[ri]=loc[:,2]; ok=~np.isnan(Z)
            if ok.sum()<4: continue
            P_=np.stack([xs[ok],ys[ok],Z[ok]+.003],1); cut=np.where(np.abs(np.diff(P_[:,2]))>.035)[0]+1       # a run ends where the stone falls away, the next begins below
            for Q_ in np.split(P_,cut):
                if len(Q_)<3: continue
                r=.0095*(1+.45*np.sin(np.arange(len(Q_))*1.3+i))*(1 if b==0 else .65); r[0]*=.5; r[-1]=.016; m+=tube(mat,Q_,r,5)
    return m
def build(z):
    import props.arch as A, props.statues as ST, props.dungeon as D, props.bones as B, props.roots as RT, props.plants as PL, props.furniture as F, props.loot as L, props.books_light as BL, props.halls_bits as HB
    from props._kit import arch_ring, block, rock, torus
    h=H(z,22); r=h.r
    # ================================================================ a22  the Hall of Kings
    a='a22'; hall_shell(z)
    h.paths[:]=[[(-17.0,ZN),(-15.6,-4.4),(-15.2,2.0),(-15.0,7.0),(-15.38,ZS)],[(XW,2.04),(-15.2,2.04)],[(XE,-4.2),(-15.5,-4.2)],[(XE,.38),(-15.2,.6)],[(XE,5.03),(-15.0,5.03)],[(XE,8.1),(-15.0,8.1)]]
    # cold bounce under the shafts: lifts the kings and the vault out of the black
    for q,pw in ((-3.6,5),(3.5,8),(8.6,5)): z.light(-15.9,2.5,q,(.40,.62,1),pw,.5,'A',0,7,'day bounce',glow=False)
    z.light(-13.2,2.4,-4.6,(.42,.60,1),2.4,.4,'A',0,6,'day bounce',glow=False); z.light(-13.0,2.4,8.6,(.42,.60,1),2.4,.4,'A',0,6,'day bounce',glow=False)
    for i,q in enumerate(RZ): z.put(vrib(i),XC,0,q,area=a); z.put(A.roof_boss(.34,seed=i),XC,SP+RISE-.27,q,i*20,area=a)
    for i,q in enumerate((ZN+.17,ZS-.17)): z.put(vrib(i+7,.34),XC,0,q,area=a)
    for i,q in enumerate(RZ):                                                                  # what carries the ribs
        for x,yw,door in ((XW,90,i==2),(XE,-90,i in(0,3,4))):
            if door: z.put(A.corbel(.42,.44,.44,seed=i),x,SP-.44,q,yw,area=a)
            else: z.put(A.pillar(SP,'engaged',.25,seed=i*3+(yw>0)),x,.14 if yw>0 and 0 else 0,q,yw,col='box',area=a,surface='stone')
    for i,(q0,q1) in enumerate(((-6.4,-4.5),(-3.94,-1.5),(-.92,1.58),(2.16,4.68),(5.24,7.74),(8.30,10.35))): z.put(A.cornice(q1-q0,.2,.15,seed=i),XW,SP-.2,(q0+q1)/2,90,area=a)
    for i,(q0,q1) in enumerate(((-6.4,-4.5),(-3.94,-1.5),(1.2,1.58),(2.16,4.2),(5.86,7.74),(8.30,10.35))): z.put(A.cornice(q1-q0,.2,.15,seed=i+9),XE,SP-.2,(q0+q1)/2,-90,area=a)
    for i,(x0,x1,q,yw) in enumerate(((-16.1,XE,ZN,0),(XW,-16.24,ZS,180),(-14.5,XE,ZS,180))): z.put(A.cornice(x1-x0,.2,.15,seed=i+19),(x0+x1)/2,SP-.2,q,yw,area=a)
    # blind arches behind the kings, a dark back so the figures stand out
    for i,(q,w) in enumerate(((-5.44,1.36),(-2.72,1.62),(.33,1.62),(3.42,1.62),(6.49,1.62),(9.32,1.36))):
        hs=1.72; g=arch_ring('statue_dark',w,hs,.20,.26,11,i,.04,matk='statue_stone')
        for s in (-1,1): g+=block('statue_dark',.20,hs-.12-.14,.24,.02,i+s,.004,seg=2).move(s*(w/2+.10),.14,0)+block('statue_stone',.27,.11,.30,.02,i+s+3,.004).move(s*(w/2+.10),hs-.12,0)
        n=14; t=np.linspace(math.pi,0,n); O=np.vstack([[(-w/2,.14)],np.stack([np.cos(t)*w/2,hs+np.sin(t)*w/2],1),[(w/2,.14)]]); V=np.vstack([[0,1.2],O]); g.add('statue_dark',np.stack([V[:,0],V[:,1],V[:,0]*0+.012],1),[[0,k+2,k+1] for k in range(len(O)-1)],V/tile('statue_dark'))
        z.put(g,XW,0,q,90,area=a)
    KEEP=[]          # only these turn to gold with lever 3
    # the six kings
    for i,(q,s) in enumerate(zip(KZ,KS)):
        KEEP.append(z.put(ST.king_statue(s).uvscale(.24),-18.45,.14,q,90+(-6,4,0,5,-4,7)[i],area=a)); z.solid(-18.45,.14,q,.74,2.2,.74,90)
    hd=crop(ST.king_statue(0).uvscale(.24),lambda c:c[:,1]>2.06); lo,hi=hd.bounds(); hd=hd.move(*(-(lo+hi)/2)); hz=max(hi-lo)
    KEEP.append(z.put(hd.rot(0,0,78).rot(20,0,0),-16.95,.17,2.74,40,area=a)); h.solid(-16.95,2.74,.17,.3)
    # rubble under the broken vault, light, life
    bx,bq=-16.45,3.72; z.put(A.rubble_pile(1.0,5,h=.50,n=20),bx-.1,0,bq+.15,20,col='mesh',area=a,surface='stone'); z.put(A.rubble_pile(.5,8,h=.2,n=8),-17.5,.0,4.55,60,area=a)
    for i,(dx,dq,s,yw) in enumerate(((.95,-.75,.5,20),(-.5,1.25,.42,70),(1.15,.55,.34,130),(-.95,-.55,.40,200),(.35,-1.15,.30,300))): z.put(A.broken_block(i+2,s),bx+dx,-.01,bq+dq,yw,col='box',area=a,surface='stone')
    z.put(crop(vrib(0),lambda c:np.abs(c[:,0]-1.1)<.42).move(-1.1,-4.3,0).rot(14,0,160),bx+.5,.24,bq+1.05,35,area=a)
    x0,x1,q0,q1=WELLS[1]
    for i in range(22):                                                                        # ragged rim of the broken hole
        t=i/22*2; e=int(i/22*4); f=i/22*4-e; x,q=[(x0+(x1-x0)*f,q0),(x1,q0+(q1-q0)*f),(x1-(x1-x0)*f,q1),(x0,q1-(q1-q0)*f)][e]; z.put(A.broken_block(i%11,r.uniform(.24,.42)).rot(r.uniform(-25,25),r.uniform(0,360),r.uniform(-25,25)),x+r.normal(0,.05),float(vy(x))-r.uniform(.05,.22),q+r.normal(0,.05),area=a)
    for i,(x,q,l) in enumerate(((x0+.2,q0+.15,1.5),(x1-.15,q1-.2,1.2),(x0+.25,q1-.15,1.0),(x1-.3,q0+.1,.8))): z.put(RT.root_hang(l,i+2,8,spread=.22),x,float(vy(x))+.35,q,i*80,area=a)
    for i in range(2): x0_,x1_,q0_,q1_=WELLS[i*2]; z.put(RT.root_hang(.8,i+7,6,spread=.16),x0_+.15,float(vy(x0_))+.25,q0_+.2,area=a); z.put(A.iron_grate(.84,1.02,i).rot(90,0,0),(x0_+x1_)/2,float(vy((x0_+x1_)/2))+.55,(q0_+q1_)/2-.5,area=a)
    for (x0_,x1_,q0_,q1_),pw,hl in zip(WELLS,(75,150,75),(.9,1.3,.9)):
        cx,cq=(x0_+x1_)/2,(q0_+q1_)/2; z.light(cx,6.05,cq,ICE,pw,.22,'A',hl,9,'daylight'); z.put(card('glow_soft',(x1_-x0_)*2.2,(q1_-q0_)*2.2).rot(90,0,0).move(0,0,-(q1_-q0_)*1.1),cx,6.55,cq,area=a,nobake=True)
        z.fx('shaft',cx,5.4,cq,((x1_-x0_)*1.25,5.4,.9),(.60,.82,1.1),1.6,area=a); z.fx('motes',cx,2.2,cq,(1.1,4.2,1.1),(.7,.85,1.1),1.1)
        z.light(cx+.1,.55,cq,ICE,2.2,.25,'A',0,5,'floor glow',glow=False)
    z.fx('mist',bx,.25,bq,(3.4,.5,3.2),(.55,.75,.95),.6)
    z.put(PL.grass_patch(.75,20,3,.26,flowers=4),bx-.15,.05,bq+.1,area=a); z.put(PL.fern(2,.5),bx+.65,.05,bq-.75,30,area=a); z.put(PL.fern(5,.42),bx-.85,.05,bq+.65,120,area=a); z.put(PL.wildflower_patch(.35,2,7),bx+.75,.0,bq+.85,area=a); z.put(PL.grass_patch(.35,10,8,.2),-16.5,.0,-2.7,area=a); z.put(PL.grass_patch(.38,11,9,.22,flowers=3),-16.55,.0,9.0,area=a)
    h.fd('decal_puddle',bx+1.25,bq-.3,1.5,1.2,30,a=a); h.fd('decal_puddle',-16.4,-1.9,1.1,.8,80,a=a); h.fd('decal_puddle',-16.2,8.2,1.0,.8,10,a=a)
    for x,q,rt in ((bx+.9,bq-.5,1.3),(-16.45,-2.4,.7),(-16.3,8.7,.7),(-12.4,2.9,.5)): z.fx('drip',x,float(vy(x)),q,(.15,0,.15),rate=rt)
    RT.moss_patches(z,a,4,3,size=(.2,.5),where='floor',box=(-17.6,-6.2,-15.6,10.2)); RT.moss_patches(z,a,8,4,size=(.18,.45),where='wall')
    # votive candles and offerings, a different little story at every king
    fx_=-17.93
    h.candles(fx_,.14,-5.12,5,1,1.15,power=2.3,a=a); h.candles(fx_+.02,.14,-5.86,3,2,.9,'wax_red',1.2,a=a)
    h.candles(fx_,.14,.02,6,3,1.25,power=2.6,a=a); h.candles(fx_+.05,.14,.72,4,4,1.0,'wax_red',1.5,a=a)
    h.candles(fx_,.14,9.02,5,5,1.15,power=2.3,a=a); h.candles(fx_+.03,.14,9.78,4,6,.95,'wax_red',1.4,a=a)
    h.candles(fx_+.02,.14,6.92,3,7,.9,power=1.7,a=a); h.candles(fx_,.14,-2.30,2,8,.8,power=1.2,a=a)
    z.sound('candle_flutter',fx_,.3,.02,.3,1.2); z.sound('candle_flutter',fx_,.3,9.0,.3,1.2)
    Y=.14
    for n,x,q,yw,kw in (('boot_leather',-18.98,-5.98,200,{}),('bowl_wood',-17.86,-5.50,0,{}),('coin_copper',-17.90,-5.62,0,{}),('coin_silver',-17.80,-5.42,0,{}),('egg_cup',-17.98,-5.32,40,{}),
        ('sword_rusty',-17.92,-2.75,82,{}),('bottle_wine',-17.88,-3.22,10,{}),('tankard',-18.0,-3.38,120,{}),('gauntlet',-18.02,-2.42,60,{}),
        ('bowl',-17.92,.34,0,{}),('teacup',-17.86,.52,0,{}),('statuette_unicorn',-18.02,1.02,70,{}),('coin_gold',-17.82,.28,0,{}),('coin_silver',-17.86,.20,0,{}),('scroll',-18.0,-.36,20,{}),('candle_stub',-17.86,1.22,0,{}),
        ('skull_human',-17.95,6.26,80,{}),('helmet_rusty',-17.95,6.02,60,{}),('torch_dead',-17.9,7.24,95,{}),
        ('chalice_silver',-17.9,9.42,0,{}),('coin_gold',-17.82,9.56,0,{}),('coin_gold',-17.88,9.30,0,{}),('coin_silver',-17.80,9.36,0,{}),('necklace_serpent',-17.95,9.56,30,{}),('horn_hunting',-17.95,10.08,110,{}),('candle_stub',-18.0,8.62,0,{})): h.p(n,x,q,yw,Y,a,**kw)
    z.prop('shield_wood',-17.96,.30,5.72,90,rx=-68,area=a); h.heap(('coin_gold','coin_silver','coin_gold','coin_copper'),-17.86,9.66,.16,9,41,a,Y,.03,free=True)
    for i,(q,w) in enumerate(((-2.75,.5),(.55,.4),(6.6,.45))): z.put(card('wildflowers',w*.5,w).rot(-78,0,0),-17.84,.165,q+.1,90+20*i,area=a)
    # old runner, worn to scraps
    for i,(x,q,L_,yw,v0,v1) in enumerate(((-15.5,-4.6,2.6,4,0,.45),(-15.3,-1.35,2.2,-3,.3,.7),(-15.05,1.0,.9,14,.1,.3),(-14.95,4.75,1.5,-9,.5,.8),(-15.1,7.35,2.8,2,.45,.95),(-15.42,9.65,.9,-12,.05,.25))): z.put(torn('rug_runner',1.12,L_,i+1,8,max(4,int(L_*6)),v0,v1),x,.004,q,yw,area=a)
    for i,(x,q,yw) in enumerate(((-13.4,-1.6,30),(-13.0,6.6,100),(-14.2,-5.5,10),(-12.4,2.4,200),(-13.9,9.2,60))): z.put(A.floor_slab_loose(i),x,0,q,yw,area=a)
    for i,(m_,x,q,w,yw) in enumerate((('decal_crack_1',-13.4,3.6,2.2,40),('decal_crack_2',-12.9,9.0,1.8,100),('decal_crack_3',-14.4,-.4,1.7,10),('decal_dust',-12.3,-1.7,1.9,0),('decal_dust',-13.3,7.0,2.2,70),('decal_dust',-14.1,-5.6,1.8,20),('decal_moss',-17.4,-1.6,1.1,60),('decal_moss',-17.2,5.2,1.3,120),('decal_leaves',-16.3,4.9,1.4,0),('decal_leaves',-16.6,-3.4,1.0,90),('decal_bootprints',-13.0,-4.15,.6,95),('decal_mud',-12.5,.5,1.2,40))): h.fd(m_,x,q,w,w*(2 if 'boot' in m_ else 1),yw,a=a)
    h.fd('chalk_arrow',-12.35,-4.28,.62,.31,-8,a=a)
    # east side: niches, tired banners, fallen things
    for i,(q,it) in enumerate(((-2.62,'skull'),(3.1,'candle'))):
        z.put(A.wall_niche(.46,.74,.24,seed=i),XE,1.12,q,-90,area=a); xx=XE-.15
        if it=='skull': z.prop('skull_human' if i else 'skull_human_jaw',xx,1.20,q,-90,area=a); z.prop('candle_stub',xx-.02,1.20,q+.17,area=a)
        else: h.candles(xx-.01,1.20,q-.02,4,11,.8,power=1.7,a=a,wax=False)
    for i,(q,m_) in enumerate(((-1.95,'cloth_red_velvet'),(.0,None),(2.42,'cloth_red_velvet'),(9.45,None))):
        if m_: g=F.wall_hanging(m_,.62,1.5,i+3,4,True,.03); z.put(g,XE-.03,1.28 if i!=2 else 1.3,q,-90,area=a)
    z.put(A.broken_block(4,.5),-12.15,0,2.55,20,col='box',area=a,surface='stone'); z.put(A.broken_block(7,.38),-12.0,0,9.75,70,col='box',area=a,surface='stone'); z.put(A.rubble_pile(.4,14,h=.2,n=5),-12.05,0,9.9,140,area=a)
    z.put(D.stone_seat(2,'statue_dark') if 0 else A.step_block(1.35,.42,.42,'statue_dark',4),-11.86,0,-2.6,-90,col='box',area=a,surface='stone')
    h.p('book_c',-11.9,-2.95,70,.425,a); h.p('candlestick_brass',-11.88,-2.3,0,.425,a); h.p('quill',-11.98,-2.62,20,.425,a); h.p('parchment',-11.92,-2.68,100,.425,a)
    h.p('hat_felt_red',-12.05,-1.75,40,None,a); h.p('backpack',-12.0,7.2,-120,None,a); h.p('bedroll',-12.1,6.75,80,None,a); h.p('tankard',-12.35,7.05,0,None,a); h.p('bone_long',-12.5,6.6,60,None,a)
    small=('rock_small_a','stone_small','rock_small_b','stone_flat','rock_small_c','brick_loose')
    h.heap(small,bx+.2,bq+.2,1.9,17,1,a); h.heap(small,-12.2,2.8,.8,6,2,a); h.heap(small,-12.1,9.6,.8,7,3,a); h.heap(small,-12.1,-5.8,.7,6,4,a); h.heap(('bone_vertebra','rock_small_c','bone_rib','rock_small_b'),-17.6,7.4,.5,5,5,a,Y); h.heap(('stick','rock_small_b'),bx,bq,1.4,6,6,a)
    h.skirt(a,.24,.09,seed=3); h.stains(a,16,SP,5,away=[(XW,q,1.0) for q in KZ])
    for x,q,yf,s in ((XE,ZN,-45,1.3),(XE,ZS,-135,1.4),(XW,ZS,135,1.1),(XW,ZN,45,1.0)): h.cob(x,q,yf,SP-.02,s,a)
    for i,(q,yf) in enumerate(((-4.0,60),(-1.0,120),(1.6,60),(5.2,60),(7.75,120))): h.cob(XW,q,yf,2.95,.75,a,.16)
    for i,(x,q,s) in enumerate(((-13.6,1.87,.9),(-14.6,-4.22,.8),(-13.0,8.02,.9))): z.put(card('cobweb_sheet',s*1.3,s),x,float(vy(x))-.22-s,q+.05,r.uniform(-10,10),area=a)
    # openings
    h.frame('d14_22',seed=1); h.frame('d22_26',seed=2); h.frame('d22_23',seed=3)
    z.put(A.arch_portal(1.24,2.68,.5,'stone',3,fill=(1.56,SP)),XE,0,.38,90,area=a); z.put(A.arch_portal(1.24,2.68,.5,'stone',6,fill=(1.56,SP)),XE,0,5.03,90,area=a)
    z.put(A.corbel(.42,.40,.42,seed=8),XE-.2,SP-.40,4.96,-90,area=a); z.put(A.arch_portal(1.26,2.62,.55,'stone',9,fill=(1.56,SP)),P(667,0)[0],0,ZN,0,area=a); z.put(A.arch_portal(1.26,2.72,.55,'stone',12,fill=(1.56,SP)),-15.38,0,ZS,0,area=a)
    for i,(x,q,yw) in enumerate(((XE-.3,-.55,-90),(XE-.3,1.32,-90))): h.stub(('candle_tall_lit','candle_red_lit')[i],x,0,q,(.24,.16)[i],1.2,a)
    for i in range(5): z.fx('dust',XC+r.uniform(-1,2.6),1.7,-5+i*3.6,(4,3,3),(.7,.8,1),.5)
    z.mood(a,(.014,.021,.032),4,26,'amb_halls',.85); z.sound('wind_tunnel_far',bx,4.2,bq,.5,4); z.sound('drip_cave',bx,.5,bq,.7,3); z.sound('stone_murmur',-18.4,1.8,.3,.25,2)
    # ================================================================ c22a, c22b  vestibules
    a='c22a'; h.frame('d22_25',seed=7); x=-10.8
    z.light(-10.04,.09,.36,(1,.50,.18),4.5,.05,'F',.12,3.0,'door gap'); z.light(-11.0,2.4,.6,ICE,4.2,.2,'A',0,4,'hall spill',glow=False); h.fd('decal_mud',-10.6,.4,1.2,1.0,90,a=a); h.fd('decal_scratches',-10.4,.35,.9,.9,90,a=a); h.wd('decal_soot',-10.7,.38,180,1.9,.9,1.2,a=a); h.wd('decal_water_stain',-10.7,.38,0,1.8,.8,1.2,a=a); h.skirt(a)
    h.p('bone_long',-11.0,-.12,35,None,a); h.p('skull_sheep',-10.45,-.15,-50,None,a); h.p('bone_jaw',-10.8,.92,120,None,a); h.p('plate_dirty',-10.35,.92,0,None,a); h.p('bone_rib',-11.1,.95,0,None,a); h.p('rock_small_a',-11.2,-.2,0,None,a); h.cob(-10.0,-.38,-45,3.0,.8,a); h.cob(-11.3,1.14,135,3.0,.7,a); z.fx('dust',x,1.5,.4,(1.4,2.4,1.4),(1,.8,.5),.5)
    z.mood(a,(.02,.02,.02),3,16,'amb_halls',.6)
    a='c22b'; h.skirt(a,seed=4); z.sound('battle_far',-9.7,1.4,5.03,.9,1.6); h.wd('decal_crack_1',-10.7,5.0,180,1.7,1.1,1.1,a=a); h.wd('decal_scratches',-10.7,5.0,0,1.4,1,1,20,a); h.fd('decal_dust',-10.7,5,1.3,1.3,a=a); h.cob(-10.0,4.27,-45,3.0,.85,a)
    h.p('shield_white_league',-10.4,4.48,150,None,a,rx=-0); h.p('arrow',-10.9,5.5,70,None,a); h.p('arrow',-10.6,5.62,20,None,a); h.p('dagger_serrated',-11.0,4.6,60,None,a); h.p('rock_small_c',-10.2,5.6,0,None,a); h.p('bone_hand',-11.1,5.62,0,None,a)
    z.light(-10.35,2.45,5.4,ICE,3.6,.15,'A',0,4,'seep',glow=False); z.mood(a,(.014,.02,.03),3,16,'amb_halls',.6)
    # ================================================================ a21  the skull arch
    a='a21'; x=-15.38; aq=P(0,1005)[1]; q0,q1=ZS,P(0,1236)[1]; h.paths[:]=[[(x,q0),(x,aq),(x+.12,aq+1),(x,q1)]]
    z.put(A.arch_skulls(1.54,3.05,2.44,1.0,.36,seed=2),x,0,aq,0,area=a)
    for s in (-1,1): z.solid(x+s*.64,0,aq,.28,2.2,.36)
    z.solid(x,2.42,aq,1.5,.6,.34); z.trigger('blade',p=[x,3.02,aq],len=1.95,axis='x',period=3.2,amp=52)
    for i,(q,st) in enumerate(((11.85,'flat'),(16.1,'flat'),(18.7,'flat'),(21.4,'flat'))): z.put(A.rib(1.54,3.05,st,.27,seed=i+2),x,0,q,0,area=a)
    z.put(B.skeleton_sprawled(1,'mail'),x-.12,.012,aq+.62,14,area=a); h.fd('decal_blood_old',x,aq+.55,1.45,1.7,20,a=a); h.fd('decal_blood_drag',x+.1,aq-.55,.7,1.3,4,a=a); h.fd('decal_blood_old',x+.3,aq+1.7,.7,.7,120,a=a); h.wd('decal_blood_old',x,aq+.75,90,1.0,.9,.8,20,a); h.wd('decal_scratches',x,aq-.7,90,1.3,.9,1.0,0,a)
    for n,xx,q,yw,k in (('sword_rusty',x+.42,aq+1.25,70,{}),('backpack',x-.48,aq+1.95,150,{}),('coin_gold',x-.18,aq+1.75,0,{}),('coin_gold',x-.02,aq+1.95,0,{}),('coin_gold',x-.25,aq+2.1,0,{}),('coin_silver',x+.1,aq+1.8,0,{}),('coin_gold',x+.15,aq+2.15,0,{}),('coin_silver',x-.1,aq+2.3,0,{}),('coin_gold',x+.02,aq+1.62,0,{}),('pouch_coins',x-.35,aq+1.55,40,{}),('rope_coil',x-.42,aq+2.45,0,{}),('necklace_serpent',x+.28,aq+.95,30,{}),('gauntlet',x+.5,aq+.45,60,{}),('helmet_rusty',x+.48,aq+1.85,-40,{}),('bread_loaf',x-.5,aq+2.8,30,{}),('torch_dead',x+.45,aq+2.6,80,{}),('bone_vertebra',x+.35,aq+2.2,0,{})): h.p(n,xx,q,yw,None,a,**k)
    h.candles(x-.60,.0,aq-.52,5,21,1.05,'wax_red',2.2,a=a); h.candles(x+.60,.0,aq-.50,3,22,.9,'wax_red',1.4,a=a); h.stub('candle_stub_lit',x-.62,0,aq+.50,.09,1.5,a)
    z.light(x,2.35,aq+3.6,(.55,.80,.62),4.0,.2,'A',0,6,'seep',glow=False); z.light(x,2.3,q1-1.2,(.70,.85,.42),4.0,.2,'A',0,6,'cavern haze',glow=False); z.light(x+.2,2.5,11.0,ICE,1.5,.2,'A',0,4,'hall light',glow=False)
    RT.moss_patches(z,a,7,5,glow=True,size=(.12,.32),where='wall|ceil',box=(x-1,aq+2.6,x+1,aq+5)); RT.moss_patches(z,a,4,6,size=(.15,.4),where='wall|floor',box=(x-1,14.6,x+1,24))
    for i,(m_,q,w) in enumerate((('decal_guano',23.6,1.3),('decal_guano',22.4,1.0),('decal_ammonia',24.0,1.4),('decal_guano',20.2,.7),('decal_dust',17.6,1.3),('decal_puddle',19.4,1.1),('decal_crack_1',12.6,1.2),('decal_bootprints',11.2,.45))): h.fd(m_,x+r.uniform(-.15,.15),q,w,w*(2 if 'boot' in m_ else 1),r.uniform(0,360) if 'boot' not in m_ else 3,a=a)
    h.skirt(a,.22,.07,seed=8); h.stains(a,13,3.05,9,away=[(x,aq,.9)])
    for q,yf in ((q0+.15,40),(16.4,-40),(21.1,140)): h.cob(x-.7 if abs(yf)<90 and yf>0 else x+.7,q,yf,2.85,.7,a,.12)
    for i,(xx,q,yw) in enumerate(((x+.52,15.7,30),(x-.54,18.4,80),(x+.5,20.6,140),(x-.5,22.8,10))): z.put(A.broken_block(i+3,.28),xx,0,q,yw,area=a)
    h.heap(('bone_rib','rock_small_b','rock_small_a','stone_small'),x,17.2,.9,6,11,a,m=.2); h.heap(('rock_small_c','skull_rat','stone_flat','rock_small_b'),x,21.8,1.3,7,12,a,m=.2); h.heap(('rock_small_c','rock_small_b'),x,12.2,.7,4,13,a,m=.25)
    z.put(D.guano_mound(.30,2),x-.5,0,23.7,area=a); z.put(RT.root_hang(.6,4,6),x+.45,3.04,19.9,area=a); z.fx('mist',x,.2,21.5,(3,.4,4),(.75,.85,.5),.6); z.fx('dust',x,1.6,aq,(1.4,2.4,3),(1,.75,.5),.7); z.fx('drip',x+.2,3.0,19.4,(.1,0,.1),rate=.7)
    z.mood(a,(.026,.024,.018),2,15,'amb_halls',.6); z.sound('wind_tunnel_far',x,1.5,q1,.6,3); z.sound('candle_flutter',x-.6,.3,aq-.5,.3,1)
    # ================================================================ c23  the bent passage
    a='c23'; X0=P(787,0)[0]; X1=P(878,0)[0]; XI=P(846,0)[0]; Q0=P(0,875)[1]; Q1=P(0,906)[1]; QA=P(0,1003)[1]; xm=(XI+X1)/2; qm=(Q0+Q1)/2; h.paths[:]=[[(X0,qm),(xm,qm),(xm,QA)]]
    for i,xx in enumerate((-10.6,-8.75)): z.put(A.rib(Q1-Q0+.02,2.44,'vault',.26,seed=i+4),xx,0,qm,90,area=a)
    for i,q in enumerate((9.15,11.3)): z.put(A.rib(X1-XI+.02,2.44,'vault',.26,seed=i+6),xm,0,q,0,area=a)
    h.skirt(a,.2,.07,seed=2); h.stains(a,9,2.44,11,away=()); h.fd('decal_crack_2',-9.4,qm,1.4,1.3,20,a=a); h.fd('decal_dust',xm,8.1,1.3,a=a); h.fd('decal_puddle',xm,10.3,1.1,1.0,a=a); h.fd('decal_dust',-10.6,qm,1.3,a=a)
    z.put(A.broken_block(5,.34),-7.15,0,7.6,30,col='box',area=a,surface='stone'); h.p('lantern_iron',-7.45,7.72,20,None,a); z.light(-7.5,.42,7.80,FIRE,7,.04,'F',.35,5.5,'lantern'); z.fx('flame',-7.45,.11,7.72,(.026,.06,.026))
    h.p('bone_long',-9.5,8.55,75,None,a); h.p('rock_small_a',-9.2,7.6,0,None,a); h.p('skull_rat',-9.9,8.6,30,None,a); h.p('umbrella_broken',-8.3,7.62,100,None,a); h.p('rock_small_b',-7.2,9.9,0,None,a); h.p('stone_flat',-8.2,11.9,0,None,a); h.p('arrow',-8.2,12.6,20,None,a); h.p('rock_small_c',-7.15,12.4,0,None,a); h.p('playing_card',-7.7,8.15,30,None,a); h.p('playing_card_b',-7.9,8.4,80,None,a)
    h.cob(X1,Q0,-45,2.3,.9,a); h.cob(XI,QA-.4,60,2.3,.6,a); z.put(RT.root_hang(.45,3,6),-9.7,2.38,qm+.5,area=a); z.fx('dust',-8,1.4,8.2,(3,2,1.6),(1,.8,.5),.6); z.mood(a,(.018,.020,.024),2,14,'amb_halls',.5)
    # ================================================================ a23  the weeping statues
    a='a23'; QB=P(0,1036)[1]; QC=P(0,1069)[1]; sq=P(0,1018.5)[1]; h.paths[:]=[[(xm,QA),(xm,QC)]]
    sf=ST.fishman_statue().uvscale(.24); sm=ST.mantisman_statue().uvscale(.24); fx0,mx0=P(894,0)[0],P(829,0)[0]
    z.put(sf+milk(sf,((-.060,2.05),(.060,2.05)),1),fx0,.0,sq,-90,area=a); z.put(sm+milk(sm,((-.052,2.09),(.052,2.09)),2),mx0,.0,sq,90,area=a); z.solid(fx0,0,sq,.72,2.2,.72); z.solid(mx0,0,sq,.72,2.2,.72)
    for s,xx,ex in ((-1,fx0,X1),(1,mx0,XI)):
        n=26; t=np.linspace(0,2*math.pi,n+1)[:-1]; R_=np.array([.62*(1+.16*math.sin(3*q+s)+.09*math.sin(7*q)) for q in t]); V=np.vstack([[0,.016,0],np.stack([np.cos(t)*R_,t*0+.013,np.sin(t)*R_*.95],1),np.stack([np.cos(t)*(R_+.03),t*0+.001,np.sin(t)*(R_+.03)*.95],1)]); fc=[[0,1+(i+1)%n,1+i] for i in range(n)]+[q for i in range(n) for q in ([1+i,1+(i+1)%n,1+n+(i+1)%n],[1+i,1+n+(i+1)%n,1+n+i])]
        g=Mesh().add('wax_white',V,fc,V[:,[0,2]]*1.5); z.put(g.move(s*.36,0,0) if 0 else g,xx+s*.30,0,sq,area=a)
        for i in range(5): z.put(g.scale(r.uniform(.10,.22)),xx+s*r.uniform(.75,1.05),0,sq+r.uniform(-.5,.5),r.uniform(0,360),area=a)
        z.light(xx+s*.58,.20,sq+.02,MILK,3.0,.10,'A',.30,4,'milk'); z.light(xx+s*.45,1.5,sq-.38,MILK,.9,.12,'A',0,3,'milk rim',glow=False); h.fd('decal_puddle',xx+s*.55,sq,1.25,1.3,a=a)
        for dz in (-.08,.08): z.fx('drip',xx+s*.34,1.55,sq+dz,(.03,0,.03),(1.6,1.6,1.7),1.5)
        z.fx('mist',xx+s*.3,.12,sq,(3,.25,3),(.8,.9,1),.35); z.sound('drip_cave',xx,.5,sq,.6,1.5)
        for q in (QA-.02,QB+.03): z.put(A.pillar(2.44,'round',.085,'statue_dark',int(q)),ex+s*-.02,0,q,area=a)
        z.put(arch_ring('statue_dark',QB-QA-.16,1.62,.17,.30,11,int(xx),.03,ey=.80,matk='statue_stone'),ex,0,(QA+QB)/2,90,area=a)
        RT.moss_patches(z,a,2,int(abs(xx)),size=(.12,.3),where='wall')
    h.p('crossbow_broken',xm+.12,sq+.22,35,None,a); h.p('arrow',xm-.3,sq+.55,70,None,a); h.p('arrow',xm+.35,sq-.35,200,None,a); h.p('driftwood_small',xm+.25,sq+.55,20,None,a) if 0 else None; h.p('glove_leather',xm-.35,sq+1.35,0,None,a); h.p('rock_small_b',xm+.55,sq+1.5,0,None,a); h.p('stone_flat',xm-.55,sq+1.75,0,None,a); h.p('teacup',mx0+.62,sq+.42,0,None,a); h.p('bowl',fx0-.66,sq-.40,0,None,a); h.p('bone_rib',xm+.5,sq+1.9,0,None,a)
    h.fd('decal_crack_1',xm,sq+.1,1.2,1.2,a=a); h.fd('decal_scratches',xm,QC-.5,1.0,1.0,a=a); h.skirt(a,.18,.06,seed=6,minlen=.5); z.put(A.rib(X1-XI+.02,2.44,'vault',.26,seed=12),xm,0,15.75,0,area=a)
    z.mood(a,(.026,.030,.036),1.5,12,'amb_halls',.6); z.fx('motes',xm,1.2,sq,(3,2,1.4),(.8,.9,1),.5)
    # ================================================================ a24  the control room
    a='a24'; XW4,QN4=P(781,1069); XE4,QS4=P(942,1166); H4=3.66; qc=(QN4+QS4)/2; h.paths[:]=[[(xm,QN4),(xm,20.2)],[(-9.6,20.55),(-5.6,20.5)]]
    bxx=XW4+1.44; z.prop('boulder_big',bxx,0,qc,30,area=a); z.trigger('boulder',p=[bxx,1.38,qc],to=[XE4-1.6,1.38,qc],r=1.38,area=a,prop='boulder_big')
    LX=[P(q,0)[0] for q in (822,837,854,869,887,899)]; LX=np.linspace(-5.60,-8.90,6); cx=LX.mean(); W_=LX[0]-LX[-1]+.95
    g=box('steel',W_,.92,.07,.012,seg=6).move(0,.78,.035)+box('brass',W_+.08,.05,.11,.012,seg=6).move(0,1.70,.05)+box('brass',W_+.08,.05,.11,.012,seg=6).move(0,.74,.05)
    for i in range(int(W_/.24)+1):
        for yy in (.83,1.64): g+=A.studz('iron_cast',-W_/2+.06+i*.24,yy,.07,.012,.010)
    z.put(g,cx,0,QS4,180,area=a,nobake=False)
    for i,xx in enumerate(LX): z.put(D.lever_stand(i+1).scale(1.12),xx,1.0,QS4-.072,180,area=a); z.trigger('lever',n=i+1,p=[float(xx),1.0+.22*1.12,float(QS4-.072-.075*1.12)],yaw=180)
    z.put(BL.plaque_brass('sign_auth',1.05),cx,2.18,QS4-.004,180,area=a); z.trigger('sign',p=[float(cx),2.38,float(QS4-.02)],r=.6)
    z.put(BL.plaque_brass('sign_levers',1.5),cx,1.80,QS4-.004,180,area=a)
    # pipes, dials, boilers: whatever makes a floor tip
    for i,(xx,yy,rr,an,fc) in enumerate(((cx-1.48,2.22,.15,35,'ceramic_white'),(cx-1.08,2.42,.11,-60,'ceramic_white'),(cx-1.84,2.42,.10,80,'paper_old'),(cx+1.10,2.20,.16,-20,'ceramic_white'),(cx+1.52,2.42,.12,100,'paper_old'),(cx+1.90,2.24,.09,-90,'ceramic_white'))):
        if rr: z.put(HB.gauge(rr,an,fc),xx,yy,QS4-.02,180,area=a)
    pp=lambda pts,r_=.045,m_='copper': z.put(HB.pipe([(x_,y_,q_) for x_,y_,q_ in pts],r_,m_),0,0,0,area=a)
    QW=QS4-.09; pp([(cx-2.55,.0,QW),(cx-2.55,2.85,QW),(cx+2.55,2.85,QW),(cx+2.55,0,QW)],.06); pp([(cx-2.40,1.2,QW-.02),(cx-2.40,2.68,QW-.02),(cx-1.48,2.68,QW-.02),(cx-1.48,2.38,QW)],.03,'brass'); pp([(cx+1.10,2.36,QW),(cx+1.10,2.70,QW),(cx+2.36,2.70,QW),(cx+2.36,1.4,QW),(XE4-.05,1.4,QW)],.03,'brass'); pp([(cx-.9,2.86,QW),(cx-.9,H4-.05,QW)],.05); pp([(cx+.9,2.86,QW),(cx+.9,3.30,QW),(cx+.9,3.30,QN4+.1)],.05); pp([(cx-2.0,.74,QW+.03),(cx-2.0,.02,QW+.03)],.035,'steel'); pp([(cx+2.0,.74,QW+.03),(cx+2.0,.02,QW+.03)],.035,'steel')
    for x_,y_,m_ in ((cx-2.55,1.95,'enamel_red'),(cx+2.55,1.55,'enamel_red'),(cx+2.55,2.3,'brass')): z.put(HB.wheel(.15,m_),x_,y_,QW-.05,180,area=a)
    ex,eq=XE4-.48,QS4-.50; z.put(HB.boiler(.36,1.75,1),ex,0,eq,-135,area=a); h.solid(ex,eq,.40,1.8,surf='metal'); pp([(ex,1.75,eq),(ex,3.1,eq),(ex,3.1,QN4+.5)],.07); z.put(HB.boiler(.24,1.15,2,'steel'),XE4-.36,0,eq-.86,-90,area=a); h.solid(XE4-.36,eq-.86,.28,1.2,surf='metal'); pp([(XE4-.36,1.15,eq-.86),(XE4-.36,1.5,eq-.86),(XE4-.05,1.5,eq-.86)],.035,'brass'); z.put(HB.gauge(.13,20),XE4-.0,1.9,eq-.5,-90,area=a); z.fx('steam',ex,1.8,eq,(.12,.9,.12),(.8,.8,1),.5); z.put(HB.gauge(.11,-70),XE4,1.55,eq-1.4,-90,area=a)
    for i,q in enumerate((QN4+.95,QS4-.95)):                                                   # steel ceiling beams and cold lamps
        z.put(box('steel',XE4-XW4,.16,.14,.012,seg=6),(XW4+XE4)/2,H4-.16,q,area=a)
    for i,(x_,q_) in enumerate(((-9.4,qc-.1),(-7.65,qc+.25),(-5.3,qc-.3))): z.put(HB.lamp_cage(1.0),x_,H4,q_,90 if i==1 else 0,area=a); z.light(x_,H4-.42,q_,(.72,.86,1),(6,9,6)[i],.10,'A',.55,7,'cold lamp')
    z.light(cx-1.9,1.55,QS4-.42,VIO,2.4,.08,'A',.22,3.5,'violet tube'); z.light(ex-.42,1.05,eq-.42,VIO,3.2,.06,'A',.30,3.5,'violet glass'); z.put(sphere('glass_purple',.05,10,6)+lathe('brass',[(.05,0),(.055,.02),(.03,.03)],10),cx-1.9,1.75,QS4-.13,area=a)
    for w in z.walls(a,.5): m_=(w['p0']+w['p1'])/2; z.put(box('steel',w['len']-.02,.16,.035,.008,seg=4),m_[0]+w['n'][0]*.016,0,m_[1]+w['n'][1]*.016,w['yaw'],area=a)
    # the ball has hit the far wall many times
    h.wd('decal_crack_1',XE4-.8,qc,90,1.35,2.1,2.1,10,a); h.wd('decal_crack_2',XE4-.8,qc+.1,90,1.5,1.5,1.5,80,a); h.heap(('rock_small_a','stone_small','rock_small_b','rock_small_c'),XE4-.3,qc,.7,7,3,a); h.fd('decal_scratches',-7.4,qc,3.4,.9,2,a=a); h.fd('decal_scratches',-6.2,qc+.1,3.0,.8,-3,a=a)
    h.wd('decal_soot',-5.0,17.2,180,2.2,1.2,1.6,a=a); h.stains(a,6,3.3,8,('decal_water_stain','decal_rust_streak','decal_crack_3'),away=[(cx,QS4,3.4),(XE4,qc,1.4)])
    flat=lambda n,sy:prop_mesh(n).scale(1.15,sy,1.15); z.put(flat('hat_felt_purple',.07),-6.7,.004,qc-.15,40,area=a); z.put(flat('boot_leather',.10),-7.35,.004,qc+.3,160,area=a)     # somebody was not quick enough
    h.p('key_iron',-6.4,20.75,30,None,a); h.p('scroll',-10.5,20.75,70,None,a); h.p('mug',-5.0,16.95,0,None,a); h.p('stool_small',-4.6,17.05,20,None,a); h.p('book_open',-5.15,17.2,-20,None,a); h.p('bucket_iron',-9.2,16.95,0,None,a); h.p('hammer_gnome',-8.95,17.1,60,None,a); h.p('glove_leather',-4.75,17.45,0,None,a); h.p('inkpot',-4.95,17.3,0,None,a)
    z.put(A.door_frame(1.40,2.30,.34,'stone',14),xm,0,QN4,0,area=a) if 0 else z.put(A.arch_portal(1.20,2.24,.42,'stone',14,fill=(1.52,2.44)),xm,0,QN4,0,area=a)
    z.mood(a,(.022,.026,.040),4,20,'amb_halls',.7); z.sound('stove_hum',ex,1.0,eq,.5,1.6); z.sound('jars_ring',cx-1.9,1.6,QS4-.3,.35,1.3); z.fx('dust',-7.6,1.8,qc,(6,3,3.6),(.8,.85,1),.6)
    # ================================================================ finish
    for s in z.statics:
        if s['area']=='a22' and not any(s['mesh'] is w for w in KEEP): s['mesh']=s['mesh'].remat('statue_stone','statue_dark')
    retile(z,('a21','c22a','c22b'),1.6); retile(z,'c23',1.5); retile(z,'a23',1.35); calm_moss(z); unstretch(z)
