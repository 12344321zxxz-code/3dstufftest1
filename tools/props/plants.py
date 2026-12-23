"""Black jungle, ivy, mushrooms, algae, ferns, grass. Foliage is bent geometry, never flat crosses."""
from holelib import *
from props.roots import *
from props.roots import _unit,_tang,_drop,_smooth,_edge_dist
import holelib.world as _W

def _rs(s): return np.random.default_rng(int(s)*7+3)
def _arc(p,yaw,L,e0,e1,n=6,tw=0.,seed=0):
    """path from p, starts at elevation e0 deg, ends at e1 deg, heading yaw, drifting tw deg sideways"""
    e=np.radians(np.linspace(e0,e1,n-1)); y=np.radians(yaw+np.linspace(0,tw,n-1)); d=np.stack([np.sin(y)*np.cos(e),np.sin(e),np.cos(y)*np.cos(e)],1)*L/(n-1); return np.vstack([[0,0,0],np.cumsum(d,0)])+np.asarray(p,float)
def _side(yaw): a=math.radians(yaw); return np.array([math.cos(a),0,-math.sin(a)])
def leaf_blade(mat,p,yaw,L,w,e0=70,e1=-20,seed=0,n=6,fold=.22,shape='lance',tw=0,wave=0.):
    """solid leaf with a real outline (opaque material, two-sided). shape: lance | sword | spoon | heart"""
    P=_arc(p,yaw,L,e0,e1,n,tw); t=np.linspace(0,1,n); t=np.clip(t,0,1); sn=lambda q:np.maximum(np.sin(np.pi*q),0); W={'lance':sn(np.clip(t*.93+.07,0,1))**.75,'sword':np.where(t<.25,.62+1.5*t,1-np.maximum((t-.25)/.75,0)**1.6),'spoon':sn(np.clip(t,0,1)**1.7)**.7*.95+.12*(1-t),'heart':sn(np.clip(t,.0,1)**.62)**.6*.97+.05*(1-t)}[shape]*w
    W[-1]=.002; m=ribbon(mat,P,W,_side(yaw),fold=fold,metres=True,both=False)
    if wave: m=m.map(lambda v:v+np.array([0,1,0])*(wave*w*noise3(v*(4/max(w,.05))+seed*3))[:,None])
    k=mat; V,F,U=m.parts[k]; e1_=V[F[:,1]]-V[F[:,0]]; nn=np.cross(e1_,V[F[:,2]]-V[F[:,0]]); vn=np.zeros_like(V);
    for j in range(3): np.add.at(vn,F[:,j],nn)
    m.add(k,V-_unit(vn)*.0012,F[:,::-1],U); return m
def picture_leaf(mat,p,yaw,L,e0=70,e1=-25,seed=0,n=5,fold=.16,w=None,tw=0):
    """cutout picture (its bottom at p) on a bent strip"""
    return ribbon(mat,_arc(p,yaw,L,e0,e1,n,tw),w or L*ASPECT.get(mat,1),_side(yaw),fold=fold,u=(1,0) if seed%2 else (0,1))

# ------------------------------------------------------------------ big black plants
def plant_agave(seed=0,h=1.1):
    """spiky rosette of thick black swords"""
    g=_rs(seed); b=Bag(); N=22
    for i in range(N): s=i/N; yaw=i*137.5+g.uniform(-9,9); L=h*(1.12-.35*s)*g.uniform(.85,1.08); e=12+72*s**.8+g.uniform(-5,5); b.add(leaf_blade('leaf_black',[.05*math.sin(math.radians(yaw))*(1-s),.02+.06*s,.05*math.cos(math.radians(yaw))*(1-s)],yaw,L,h*.115*(1.1-.3*s),e+14,e-20*(1-s)-6,seed+i,5,.42,'sword',g.uniform(-10,10)))
    b.add(limb('bark_black',[[0,-.05,0],[0,.05,0],[0,.12,0]],[.09,.08,.03],7,seed));
    if seed%2==0:         # flower spike
        P=_arc([0,.08,0],g.uniform(0,360),h*1.35,88,66,8); b.add(limb('bark_black',P,taper(.018,.006,8),5,seed))
        for i in range(12): q=P[3]+(P[-1]-P[3])*(i/11); y=i*137; b.add(leaf_blade('leaf_black',q,y,.09,.035,50,-10,i,4,.3,'lance'));
        for i in range(5): q=P[4]+(P[-1]-P[4])*(i/4); a=g.uniform(0,6.28); b.add(_fruit(.018,lod=1).move(q[0]+.03*math.cos(a),q[1],q[2]+.03*math.sin(a)))
    return b.mesh()
def plant_broad(seed=0,h=1.5):
    """elephant-ear plant: tall bent stems with huge drooping leaves"""
    g=_rs(seed); b=Bag(); N=int(9+h*2)
    for i in range(N):
        s=i/N; yaw=i*137.5+g.uniform(-15,15); hh=h*(.45+.6*s)*g.uniform(.85,1.05); st=_arc([.04*math.sin(i),-.03,.04*math.cos(i)],yaw,hh*.92,86,48-20*(1-s),7); b.add(limb('bark_black',st,taper(.016*h,.007*h,7),4,seed+i,cap=False,knot=.1)); L=h*g.uniform(.38,.52); e=g.uniform(0,22)
        b.add(picture_leaf('leaf_black_big',st[-1]-_unit(st[-1]-st[-2])*.03,yaw+g.uniform(-12,12),L*1.15,e,e-75,seed+i,6,.17,L*.92,g.uniform(-18,18)))
    for i in range(6): yaw=i*60+g.uniform(0,40); b.add(picture_leaf('fern_black',[0,.0,0],yaw,h*.4,55,-15,i,5,.14))
    return b.mesh()
def plant_fern_black(seed=0,h=1.0):
    """tree-fern crown: many arching fronds around a hairy stump"""
    g=_rs(seed); b=Bag(); N=15; H=h*.28
    b.add(limb('bark_black',[[0,-.05,0],[.01,H*.5,.01],[0,H,0]],[.085*h,.07*h,.06*h],8,seed,knot=.5))
    for i in range(N): s=i/N; yaw=i*137.5+g.uniform(-10,10); L=h*g.uniform(.85,1.15)*(1.05-.35*s); e=30+52*s; b.add(picture_leaf(('fern_black','frond_black')[i%2],[.03*math.sin(math.radians(yaw)),H,.03*math.cos(math.radians(yaw))],yaw,L,e+18,e-78+15*s,seed+i,7,.2,L*(.46 if i%2==0 else .42),g.uniform(-15,15)))
    for i in range(4): yaw=g.uniform(0,360); b.add(leaf_blade('leaf_black',[0,H,0],yaw,h*.28,.03,85,g.uniform(-200,-80),i,8,.1,'sword'))     # curled fiddleheads
    return b.mesh()
def plant_palm(seed=0,h=1.8):
    """black palmetto: short ringed trunk, fans on stalks"""
    g=_rs(seed); b=Bag(); H=h*.42; P=wander([0,-.05,0],[g.normal(0,.12),1,g.normal(0,.12)],H,8,.08,seed); R=.06*h*(1+.16*(np.arange(8)%2)); b.add(limb('bark_black',P,R,8,seed,knot=.2)); top=P[-1]
    for i in range(12): s=i/11; b.add(leaf_blade('leaf_black',P[0]+(top-P[0])*s*.95,i*137,.13*h,.05*h,70,20,i,4,.3,'lance'))
    for i in range(11): s=i/11; yaw=i*137.5+g.uniform(-12,12); st=_arc(top,yaw,h*g.uniform(.22,.38),25+58*s,5+58*s,5); b.add(limb('bark_black',st,.007*h,4,i,cap=False,knot=0)); e=math.degrees(math.asin(np.clip(_unit(st[-1]-st[-2])[1],-1,1))); L=h*g.uniform(.4,.52); b.add(picture_leaf('palm_black',st[-1]-_unit(st[-1]-st[-2])*.02,yaw,L,e+8,e-62,seed+i,6,.3,L*1.05))
    return b.mesh()
def plant_cabbage(seed=0,h=.7):
    """bulb-cabbage bush: overlapping cupped leaves round a swollen glossy heart"""
    g=_rs(seed); b=Bag(); b.add(sculpt('leaf_black',lambda p:sd_ellipsoid(p,(0,h*.34,0),(h*.24,h*.30,h*.24))+.02*h*np.cos(5*np.arctan2(p[:,2],p[:,0])+p[:,1]*7/h),(-h*.3,-.02,-h*.3),(h*.3,h*.72,h*.3),h*.045,160))
    for k,(N,e0,e1,L,w) in enumerate(((5,86,48,.62,.46),(7,66,8,.74,.50),(8,42,-34,.82,.52))):
        for i in range(N): yaw=360*i/N+k*23+g.uniform(-8,8); r=h*(.06+.05*k); a=math.radians(yaw); b.add(leaf_blade('leaf_black',[math.sin(a)*r,.01,math.cos(a)*r],yaw,h*L*g.uniform(.9,1.1),h*w,e0+g.uniform(-5,5),e1+g.uniform(-8,8),seed+i+k*10,6,.26+.1*(k==0),'spoon',g.uniform(-10,10),wave=.10))
    for i in range(4): a=g.uniform(0,6.28); b.add(_fruit(.03*g.uniform(.8,1.3),lod=1).move(math.cos(a)*h*.26,h*g.uniform(.1,.35),math.sin(a)*h*.26))
    return b.mesh()
SPECIES=[plant_broad,plant_agave,plant_fern_black,plant_palm,plant_cabbage]
def plant_black_big(seed=0,h=1.5):
    """big-leaved black jungle plant, species by seed%5: broad, agave, fern, palm, cabbage"""
    f=SPECIES[seed%5]; return f(seed,h*{0:1,1:.75,2:.85,3:1.1,4:.55}[seed%5])

# ------------------------------------------------------------------ fruit
def _fruit(r=.04,seed=0,stalk=True,lod=0):
    if lod:       # ~50 tris for clusters
        m=lathe('fruit_black',[(0,0),(r*.86,r*.36),(r*.93,r*1.12),(0,r*1.58)],6); A=np.arange(5)*1.2566+seed; V=[[0,r*1.60,0]]; F=[]
        for i,a in enumerate(A): V+=[[math.cos(a-.35)*r*.32,r*1.60,math.sin(a-.35)*r*.32],[math.cos(a)*r*.98,r*1.38,math.sin(a)*r*.98],[math.cos(a+.35)*r*.32,r*1.60,math.sin(a+.35)*r*.32]]; F+=[[0,3*i+2,3*i+1],[0,3*i+3,3*i+2]]
        V=np.array(V); return m.add('leaf_black',V,F,V[:,[0,2]]/.5)
    A=np.linspace(-.5,.5,6)*math.pi; m=lathe('fruit_black',[(max(0,r*math.cos(a)*(1+.05*math.sin(a))),r*.86*(1+math.sin(a))-(r*.16 if a>1.5 else 0)) for a in A],9); m=m.map(lambda v:v*np.stack([1+.055*np.cos(5*np.arctan2(v[:,2],v[:,0])+seed)]*3,1)*[1,1,1])
    if stalk: m+=join(*[leaf_blade('leaf_black',[0,r*1.58,0],i*72+seed*20,r*.85,r*.3,15,-45,i,3,.2,'lance') for i in range(5)])+tube('bark_black',[[0,r*1.5,0],[r*.12,r*1.95,.0],[r*.3,r*2.3,.05*r]],[r*.1,r*.08,r*.09],4)
    return m
@prop('fruit_black',col='ball',mass=.15,sound='foliage',brk='fruit_black')
def fruit_black(): return _fruit(.045,2)
@prop('fruit_black_small',col='ball',mass=.08,sound='foliage',brk='fruit_black')
def fruit_black_small(): return _fruit(.03,1)
@prop('fruit_cluster',col='hull',mass=.4,sound='foliage',brk='fruit_black')
def fruit_cluster(): return _cluster(5,3).move(0,.26,0)
def _cluster(n=5,seed=0,r=.034):
    """fruits on a branching stalk; attach point at origin, hangs down"""
    g=_rs(seed); b=Bag(); P=wander([0,.01,0],[.1,-1,.05],.17,5,.3,seed); b.add(limb('bark_black',P,taper(.007,.003,5),4,seed,cap=False,knot=0))
    for i in range(n): a=i*2.4; q=P[min(4,1+i*4//n)]; R=r*g.uniform(.75,1.2); e=q+np.array([math.cos(a)*R*1.25,-R*1.0,math.sin(a)*R*1.25]); b.add(tube('bark_black',[q,(q+e)/2+[0,.012,0],e],.0025,3,False)); b.add(_fruit(R,i,lod=1).rot(x=g.uniform(-25,25),z=g.uniform(-25,25)).move(e[0],e[1]-R*1.75,e[2]))
    return b.mesh()
def fruit_hang(seed=0,n=5):
    """static hanging cluster, attach point at the origin"""
    return _cluster(n,seed)

# ------------------------------------------------------------------ ivy
def _ivy_rosette(b,g,p,nn,size,seed,mat=None,thorn=.25,arms=4,down=1.25,lift=.03):
    """ivy clump on a wall: sheets radiate from p so that every outer edge is a ragged leafy one (no square cards)"""
    nn=_unit(np.asarray(nn,float)); d0=_tang(nn[None],np.array([0,-1.,0]) if abs(nn[1])<.85 else g.normal(0,1,3))[0]; s0=np.cross(nn,d0)
    for k in range(arms):
        a=k*2*math.pi/arms+g.uniform(-.38,.38); d=d0*math.cos(a)+s0*math.sin(a); L=size*(down if k==0 else .62 if k!=arms//2 else .5)*g.uniform(.8,1.15); w=size*g.uniform(.8,1.15); t=np.linspace(0,1,4); o=p-d*size*.12+nn*(lift+.018*k); P=o+d*L*t[:,None]+nn*(L*.16*np.sin(t*2.6)*g.uniform(.5,1.4))[:,None]
        if k and abs(math.sin(a))>.5: P=P+np.array([0,-1,0])*(L*.22*t**2)[:,None]          # side arms droop
        m=mat or('ivy_black_thorn' if g.random()<thorn else 'ivy_black'); b.add(ribbon(m,P[::-1],w,np.cross(d,nn),v=(0,1),u=(1,0) if g.random()<.5 else (0,1),fold=.10))
def ivy_wall_black(w=1.6,h=2.0,seed=0,fruit=True,mat=None):
    """layered hanging ivy for a wall patch (wall plane z=0, faces +z), woody stems and black fruit. Outline stays ragged"""
    g=_rs(seed); b=Bag(); nn=np.array([0,0,1.]); n=max(2,int(w*h*2.4))
    for i in range(n): x=(((i*.618+seed*.37)%1)-.5)*max(.1,w-.5); y=.35+((i+.5)/n)*max(.1,h-.65); _ivy_rosette(b,g,np.array([x,y,0]),nn,g.uniform(.42,.62)*min(1.2,.6+h*.3),seed*50+i,mat)
    for i in range(max(2,int(w/.45))): x=(-.5+(i+g.uniform(.2,.8))/max(2,int(w/.45)))*w*.9; hh=min(h*.95,g.uniform(.6,1.2)); m=mat or 'ivy_black_thorn'; b.add(hang_card(m,[x,h*g.uniform(.93,1.0),.06],hh*.85,hh,g.normal(0,12),.12,seed*3+i,4,.16))
    for i in range(int(w*3)): x=g.uniform(-w/2,w/2)*.8; P=wander([x,h*g.uniform(.0,.2),.015],[g.normal(0,.3),1,0],h*g.uniform(.5,.9),8,.3,seed*5+i); P[:,2]=.012+.01*np.sin(P[:,1]*7); b.add(limb('bark_black',P,taper(.016,.004,8),4,i,cap=False))
    if fruit:
        for i in range(int(w*h*1.3)): b.add(_cluster(int(g.integers(2,6)),seed+i,g.uniform(.022,.036)).move(g.uniform(-w/2,w/2)*.8,h*g.uniform(.3,.95),g.uniform(.12,.18)))
    return b.mesh()
def cover_ivy(z,area,density=1.0,seed=0,fruit=True,where='wall|ceil',mat=None,thorn=.2,size=(.55,1.15),away=(),box=None,ymin=.7,stems=True):
    """drown an area in layered black ivy + stems + fruit, all hung from the REAL surfaces. density ~ sheets per m2 (1 = lush, .4 = patchy). mat='ivy_green' for ordinary ivy"""
    from props.roots import _areatris; T,fn,ar,vn=_areatris(area); k=np.abs(fn[:,1])<.6; A=ar[k].sum()+(ar[fn[:,1]<-.5].sum() if 'ceil' in where else 0); n=int(min(A*density*1.25,420)); g=np.random.default_rng(seed*19+_W.hash_(area)); P,N=sample_surface(area,n,where,seed+1,.3,ymin,None,away,box); b=Bag()
    for i,(p,nn) in enumerate(zip(P,N)):
        h=g.uniform(*size)
        if nn[1]<-.55: h=min(h*.7,_drop(area,p,1.85)+.02)
        else: h=min(h,max(0,p[1]-AREAS[area]['y']+.05))
        if h<.16: continue
        if nn[1]<-.55:
            b.add(*[hang_card(mat or('ivy_black_thorn' if g.random()<.5 else 'ivy_black'),p+[0,.05,0]+g.normal(0,.08,3)*[1,0,1],h*1.1,h*g.uniform(.7,1.1),g.uniform(0,60)+q*90,.15,seed*99+i*3+q,3,.15) for q in range(2)])
            if g.random()<.5: _ivy_rosette(b,g,p,nn,size[0]*.8,i,mat,thorn,3,.8)
        else: _ivy_rosette(b,g,p,nn,h*.66,seed*99+i,mat,thorn)
        if fruit and g.random()<.20 and h>.35: b.add(_cluster(int(g.integers(2,6)),i%9,g.uniform(.02,.036)).move(*(p+nn*.11-np.array([0,g.uniform(.05,h*.5),0]))))
    M=b.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    if stems: M+=roots_on_walls(z,area,int(n*.22)+3,seed+4,(.010,.028),where,(1,3.2),'bark_black',.7,True,False,away,box)
    return M

# ------------------------------------------------------------------ black jungle trees
def tree_jungle_black(h=8.5,seed=0,lean=.6,r=.26,fruit=True):
    """twisted black tree: buttress roots, crooked trunk, umbrella canopy of fronds, hanging vines. Trunk ~700 tris + cards"""
    g=_rs(seed); b=Bag(); n=15; s=np.linspace(0,1,n); a=g.uniform(0,6.28); tw=g.uniform(2.5,5); P=np.stack([lean*np.sin(s*tw+a)*s+.15*np.sin(s*11+a),s*h*.80-.15,lean*np.cos(s*tw*.8+a)*s+.15*np.cos(s*9+a)],1); P[:,[0,2]]-=P[0,[0,2]]; R=r*(1-.62*s)*(1+.9*np.exp(-s*16))*(1+.12*np.sin(s*23+a)); b.add(limb('bark_black',P,R,9,seed,lobe=.24,knot=.30,twist=2.6))
    for i in range(6):     # buttress roots
        t=i*1.047+g.uniform(-.25,.25); L=r*g.uniform(3.4,5.6); c,q=math.cos(t),math.sin(t); hh=r*g.uniform(2.6,4.6); W=spline([[c*r*.35,hh,q*r*.35],[c*r*1.05,hh*.45,q*r*1.05],[c*L*.55,.10,q*L*.55],[c*L,-.06,q*L]],9); b.add(limb('bark_black',W+np.array([0,1,0])*0,[r*.18,r*.34,r*.42,r*.40,r*.36,r*.3,r*.22,r*.15,.02],6,seed+i,cap=False));
        e=W[5]; b.add(limb('bark_black',wander(e,[c+g.normal(0,.8),-.05,q+g.normal(0,.8)],r*2.4,6,.35,seed*3+i,up=-.6),taper(r*.17,.01,6),4,cap=False))
    top=P[-1]; tips=[]
    for i in range(8):     # crown limbs
        t=i*.785+g.uniform(-.3,.3); k=int(g.integers(9,n-1)) if i<4 else n-1; o=P[k]; L=h*g.uniform(.24,.38); Q=wander(o,[math.cos(t),g.uniform(.35,.8),math.sin(t)],L,9,.34,seed*11+i,up=-.25); q=R[k]*g.uniform(.45,.62); b.add(limb('bark_black',Q,taper(q,q*.22,9),5,seed+i,cap=False)); tips.append((Q,t))
        for j in(4,6): Q2=wander(Q[j],[math.cos(t+g.choice([-1,1])*.9),.35,math.sin(t+g.choice([-1,1])*.9)],L*.5,5,.4,seed*7+i*3+j); b.add(limb('bark_black',Q2,taper(q*.38,.008,5),3,cap=False)); tips.append((Q2,t))
    for i,(Q,t) in enumerate(tips):
        for j in range(8 if len(Q)>6 else 5):
            p=Q[-1-j%4]; yaw=math.degrees(math.pi/2-t)+g.uniform(-110,110); m=('frond_black','palm_black','frond_black','fern_black')[(i+j)%4]; L=g.uniform(1.2,2.1)*h/8.5; e=g.uniform(8,70); b.add(picture_leaf(m,p,yaw,L,e,e-g.uniform(60,115),i+j,5,.2 if j%2 else 0,L*(.55 if m!='palm_black' else 1.0),g.uniform(-25,25)))
    for i in range(9):     # hanging vines
        Q,t=tips[g.integers(len(tips))]; p=Q[g.integers(2,len(Q))]; L=min(g.uniform(1.4,4.2),p[1]-.6);
        if L<.6: continue
        V=np.array([p+[.10*math.sin(q*5+i),-L*q,.10*math.cos(q*4+i)] for q in np.linspace(0,1,8)]);
        if i%2: b.add(limb('bark_black',V,.011,3,i,cap=False,knot=.1,lobe=.1))
        a_=ASPECT['vine_strip']; w=.26; u0=(.0,.27,.50,.74)[i%4]; [b.add(ribbon('ivy_black_thorn',V[4*k2:4*k2+(5 if k2==0 else 4)][::-1],.30,_side(i*40+k2*50),v=(.02 if k2 else .25,1.),u=(u0,u0+.25),fold=.25)) for k2 in (0,1)]
        if fruit and i%3==0: b.add(_cluster(5,i,.045).move(*V[-1]))
    for i in range(7): t=g.uniform(0,6.28); hh=g.uniform(1.0,h*.6); k=int(np.argmin(abs(P[:,1]-hh))); q=P[k]+np.array([math.cos(t),0,math.sin(t)])*R[k]*.9; b.add(hang_card('ivy_black',q,.7,g.uniform(.7,1.2),math.degrees(math.pi/2-t),.08,seed+i,4,.25))
    return b.mesh()
def vine_hang(L=2.,seed=0,black=True):
    """single hanging vine, attach point at origin"""
    g=_rs(seed); V=np.array([[.08*math.sin(q*5+seed),-L*q,.08*math.cos(q*4+seed)] for q in np.linspace(0,1,8)]); m='bark_black' if black else 'root_bark'; return limb(m,V,taper(.014,.006,8),4,seed,cap=False)+join(*[(ribbon('ivy_black_thorn',V[k:k+3][::-1],.30,_side(seed*50+k*40),v=(.25 if k<5 else .02,1.),u=((k%4)*.25,(k%4)*.25+.25),fold=.25) if black else ribbon('vine_strip',V[k:k+3][::-1],.24,_side(seed*50+k*40),fold=.25)) for k in range(0,6,2)])

# ------------------------------------------------------------------ mushrooms
KINDS={'red':('mushroom_cap',1.0,.55),'flat':('mushroom_cap',1.35,.25),'bell':('mushroom_cap',.62,1.25),'glow':('moss_glow',.85,.8),'puff':('mushroom_stem',.9,1.0),'ink':('leaf_black',.75,1.1)}
def mushroom(h=.12,r=.06,kind='red',seed=0,seg=10,lod=0):
    """one mushroom: curved stem, domed cap with a lip and pale gills"""
    g=_rs(seed); mat,kr,kh=KINDS[kind]; r=r*kr; a=g.uniform(0,6.28); l=h*g.uniform(.05,.28); P=spline([[0,-.01,0],[l*.7*math.cos(a),h*.45,l*.7*math.sin(a)],[l*math.cos(a),h,l*math.sin(a)]],3 if lod else 5); m=limb('mushroom_stem',P,[r*.30,r*.19,r*.2] if lod else [r*.30,r*.22,r*.19,r*.18,r*.2],4 if lod else 6,seed,lobe=.06,knot=.12,cap=False); H=r*kh
    if kind!='puff': m+=lathe('mushroom_stem',[(0.0,H*.12),(r*.95,-H*.02)],seg).move(*P[-1])
    cap=lathe(mat,[(r,0),(r*.90,H*.40),(r*.52,H*.85),(0,H)] if lod else [(r*.94,-H*.04),(r,H*.05),(r*.93,H*.34),(r*.70,H*.70),(r*.36,H*.93),(0,H)],seg,uv_rep=1); w=g.uniform(0,9); cap=cap.map(lambda v:v*np.array([1,1,1])+np.stack([v[:,0]*0,.07*r*np.cos(3*np.arctan2(v[:,2],v[:,0])+w)*(np.hypot(v[:,0],v[:,2])/r)**2,v[:,2]*0],1)).rot(x=g.uniform(-14,14),z=g.uniform(-14,14)); m+=cap.move(*P[-1]);
    if kind=='red' and not lod:       # warts
        for i in range(6): t=i*2.4; q=.35+.09*i; m+=sphere('mushroom_stem',r*.085,5,3,.6).move(P[-1][0]+math.cos(t)*r*q,P[-1][1]+H*math.sqrt(max(0,1-q*q))*.93,P[-1][2]+math.sin(t)*r*q)
    return m
def mushroom_cluster(seed=0,kind=None,n=9,size=1.0,r=.22):
    """kinds: red, flat, bell, glow(faintly self-lit), puff, ink. None -> by seed"""
    kind=kind or list(KINDS)[seed%6]; g=_rs(seed); b=Bag(); b.add(patch_free('moss',r*1.15,.035,seed))
    pts=[]
    for i in range(n*4):
        if len(pts)>=n: break
        q=r*math.sqrt(g.random()); a=g.uniform(0,6.28); s=size*g.uniform(.45,1.25)*(1.15-.5*q/r);
        if any(math.hypot(q*math.cos(a)-x,q*math.sin(a)-y)<(s+t)*.045 for x,y,t in pts): continue
        pts.append((q*math.cos(a),q*math.sin(a),s)); b.add(mushroom(.15*s*(1.35 if kind=='bell' else 1),.062*s,kind,seed*13+i,8 if s>.8 else 6,s<.95).move(pts[-1][0],.012,pts[-1][1]))
    return b.mesh()
def patch_free(mat,r,h,seed=0,sec=12,rings=3):
    """low lumpy mound on a flat floor (rim just under the floor)"""
    A=np.linspace(0,2*math.pi,sec,endpoint=False); rr=r*(1+.35*noise3(np.stack([np.cos(A)*1.3+seed*3,np.sin(A)*1.3,A*0],1))); V=[[0,h,0]]
    for k in range(1,rings+1): s=k/rings; V+=[[math.cos(a)*x*s,h*(1-s**2.2)*(1+.6*float(noise3(np.array([[math.cos(a)*s*3+seed,math.sin(a)*s*3,k]]))[0]))-.012*(k==rings),math.sin(a)*x*s] for a,x in zip(A,rr)]
    F=[[0,1+(j+1)%sec,1+j] for j in range(sec)]
    for k in range(rings-1):
        a,b=1+k*sec,1+(k+1)*sec
        for j in range(sec): j2=(j+1)%sec; F+=[[a+j,a+j2,b+j2],[a+j,b+j2,b+j]]
    V=np.array(V); return Mesh().add(mat,V,F,V[:,[0,2]]/tile(mat)+seed*.37)
def mushroom_shelf(seed=0,n=5,w=.18,mat='mushroom_cap'):
    """bracket fungus stack for tree trunks / walls (grows from z=0 toward +z)"""
    g=_rs(seed); b=Bag()
    for i in range(n):
        r=w*g.uniform(.45,1); A=np.linspace(0,math.pi,9); ed=[[math.cos(a)*r,0,math.sin(a)*r*.8] for a in A]; th=r*.22; V=np.array([[0,th*.9,-.02]]+[[x,0+.03*r*math.sin(5*a),z] for (x,_,z),a in zip(ed,A)]+[[x*.62,th,z*.62] for x,_,z in ed]); F=[[1+j,2+j,11+j] for j in range(8)]+[[1+j,11+j,10+j] for j in range(8)]+[[0,10+j,11+j] for j in range(8)];
        T=Mesh().add(mat,V,np.array(F)[:,::-1] if False else F,np.stack([V[:,0],V[:,2]],1)/tile(mat)); vv,ff,uu=T.parts[mat]; nn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]); T=T if nn[:,1].sum()>0 else T.flip()
        U=Mesh().add('mushroom_stem',np.array([[0,-th*.35,-.02]]+ed),[[0,1+j,2+j] for j in range(8)],np.array([[0,0]]+[[x*4,z*4] for x,_,z in ed])); vv,ff,uu=U.parts['mushroom_stem']; nn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]); U=U if nn[:,1].sum()<0 else U.flip(); b.add((T+U).rot(z=g.uniform(-10,10)).move(g.uniform(-.5,.5)*w,i*w*.42+.02,0))
    return b.mesh()
@prop('mushroom_a',col='cyl',mass=.05,sound='foliage',brk='mushroom_stem')
def mushroom_a(): return mushroom(.12,.055,'red',1)
@prop('mushroom_b',col='cyl',mass=.05,sound='foliage',brk='mushroom_stem')
def mushroom_b(): return mushroom(.10,.06,'flat',4)
@prop('mushroom_glow',col='cyl',mass=.05,sound='foliage',brk='mushroom_stem')
def mushroom_glow(): return mushroom(.13,.05,'glow',3)

# ------------------------------------------------------------------ wet things
def algae_drape(w=1.2,h=1.4,seed=0):
    """slimy algae sheet hanging on a wall (plane z=0, faces +z): lumpy mat + long dripping strands"""
    g=_rs(seed); nx,ny=10,9; m=quad('algae',(-w/2,0,0),(w/2,0,0),(w/2,h,0),(-w/2,h,0),nx,ny);
    def f(v): v=v.copy(); e=1-np.maximum(np.abs(v[:,0])/(w/2),np.clip((v[:,1]/h-.5)*2,0,1))**3; lo=.30*h*(noise3(np.stack([v[:,0]*5+seed,v[:,0]*0,v[:,0]*0+seed],1))*.8+.5)*(1-v[:,1]/h); v[:,1]+=lo; v[:,2]=-.02+e*(.035+.045*(noise3(v*np.array([9,2.5,1])+seed)+.6)); v[:,0]*=1+.12*noise3(v*3+seed); return v
    b=Bag().add(m.map(f))
    for i in range(int(8*w)+3): x=(-.5+(i+g.random())/(int(8*w)+3))*w; hh=g.uniform(.3,.75)*min(1,h); b.add(hang_card('algae_hang',[x,min(h*g.uniform(.35,1.02),h),.04+.03*g.random()],hh*.5,hh,g.normal(0,16),.08,seed*3+i))
    return b.mesh()
def weed_river(seed=0,h=.9,n=7):
    """clump of river weed, grows from the bed, all swept by the current towards +x"""
    g=_rs(seed); b=Bag()
    for i in range(n): L=h*g.uniform(.6,1.25); b.add(picture_leaf('riverweed',[g.normal(0,.13),-.03,g.normal(0,.13)],90+g.normal(0,38),L,82,g.uniform(8,40),i,6,.2,L*.5,g.uniform(-20,20)))
    return b.mesh()
def nest_straw(r=.45,seed=0,bed=False):
    """messy straw nest (bed=True: flat sleeping pile)"""
    g=_rs(seed); h=.10 if not bed else .07; b=Bag(); A=np.linspace(0,2*math.pi,19)
    prof=[(0,.035),(.45,.045),(.72,h*1.2),(.9,h*1.05),(1.08,.02),(1.16,-.02)] if not bed else [(0,h),(.5,h*.95),(.8,h*.7),(1.05,.015),(1.12,-.02)]
    V=[];U=[]
    for q,y in prof: V+=[[math.cos(a)*q*r*(1+.09*math.sin(3*a+seed)),y*(1+.35*math.sin(7*a+seed*2+q*5)),math.sin(a)*q*r*(1+.07*math.cos(4*a))] for a in A]; U+=[[a*q*r/.8,q*r/.8] for a in A]
    F=[]
    for i in range(len(prof)-1):
        for j in range(18): a=i*19+j; F+=[[a,a+1,a+20],[a,a+20,a+19]]
    b.add(Mesh().add('straw',V,F,U))
    for i in range(46): a=g.uniform(0,6.28); q=r*g.uniform(.3,1.2); L=g.uniform(.12,.34); t=a+1.57+g.normal(0,.7); c=np.array([math.cos(a)*q,h*(.5 if q>r else .9),math.sin(a)*q]); d=np.array([math.cos(t),g.normal(0,.22),math.sin(t)])*L/2; b.add(tube('straw',[c-d,c+[0,.018,0],c+d],.0035,3,False))
    return b.mesh()

# ------------------------------------------------------------------ surface plants
def grass_patch(r=.6,n=22,seed=0,h=.32,black=False,flowers=0):
    """clump of bent grass cards of varied height, thinning towards the rim"""
    g=_rs(seed); b=Bag(); m='grass_black' if black else 'grass_tuft'
    for i in range(n): q=r*g.random()**.6; a=g.uniform(0,6.28); hh=h*g.uniform(.6,1.25)*(1.1-.5*q/r); p=[math.cos(a)*q,-.02,math.sin(a)*q]; b.add(ribbon(m,_arc(p,g.uniform(0,360),hh,g.uniform(70,88),g.uniform(35,70),3),hh*1.33*g.uniform(.9,1.2),_side(g.uniform(0,360)),fold=.2,u=(1,0) if i%2 else (0,1)))
    for i in range(flowers): q=r*g.random()**.5; a=g.uniform(0,6.28); b.add(grow_card('wildflowers',[math.cos(a)*q,-.02,math.sin(a)*q],h*1.1,h*g.uniform(.9,1.4),g.uniform(0,360),.15,i,3,.2,.97))
    return b.mesh()
def wildflower_patch(r=.5,seed=0,n=9): return grass_patch(r,10,seed,.26,False,n)
def fern(seed=0,h=.6,mat='fern',n=11):
    """shuttlecock fern: arching fronds from one crown"""
    g=_rs(seed); b=Bag()
    for i in range(n): s=i/n; yaw=i*137.5+g.uniform(-12,12); L=h*g.uniform(.95,1.3)*(1.1-.35*s); e=42+44*s; b.add(picture_leaf(mat,[0,-.01,0],yaw,L,e+12,e-74+20*s,i,6,.2,L*.62,g.uniform(-14,14)))
    return b.mesh()
def bramble(seed=0,r=.8,h=.75,n=9):
    """arching thorny canes with sparse leaves"""
    g=_rs(seed); b=Bag()
    for i in range(n):
        yaw=i*360/n+g.uniform(-25,25); L=(r+h)*g.uniform(.9,1.4); P=_arc([g.normal(0,.1),-.04,g.normal(0,.1)],yaw,L,78,-68,11,g.uniform(-60,60)); P[:,1]=np.maximum(P[:,1],.02); b.add(limb('root_bark',P,taper(.013,.005,11),4,seed+i,cap=False,knot=.1))
        for k in range(12): j=g.integers(1,10); q=P[j]+(P[j+1]-P[j] if j<10 else 0)*g.random(); d=_unit(g.normal(0,1,3)); b.add(Mesh().add('root_bark',[q+np.cross(d,[0,1,0])*.006,q-np.cross(d,[0,1,0])*.006,q+d*.028+[0,-.008,0]],[[0,1,2],[2,1,0]],[[0,0],[.05,0],[.02,.1]]))
        for k in range(4): j=g.integers(2,10); b.add(grow_card('leaf_branch_oak',P[j],.2,.22,g.uniform(0,360),.4,i+k,3,.2,g.uniform(-.1,.8)))
    return b.mesh()
def dead_branch(seed=0,L=1.3,mat='bark_oak'):
    """fallen crooked branch lying on the ground along x"""
    g=_rs(seed); P=wander([-L/2,.05,0],[1,.06,0],L,11,.22,seed+2); P[:,1]=.045+np.abs(P[:,1]-.045)*.8; b=Bag().add(limb(mat,P,taper(.042,.010,11),6,seed))
    for i in range(6): j=g.integers(2,10); d=_unit(P[min(j+1,10)]-P[j-1])*.7+np.array([0,g.uniform(.1,.8),g.choice([-1,1])*g.uniform(.4,.9)]); l=L*g.uniform(.12,.34); Q=wander(P[j],d,l,6,.35,seed*3+i); Q[:,1]=np.maximum(Q[:,1],.012); b.add(limb(mat,Q,taper(.017,.004,6),4,i,cap=False));
    return b.mesh()
@prop('stick',col='hull',mass=.3,sound='wood',brk='bark_oak')
def stick(): return limb('bark_oak',wander([-.28,.02,0],[1,.03,0],.56,8,.16,5),taper(.017,.009,8),6,2)+limb('bark_oak',wander([.05,.025,0],[.7,.3,.6],.14,4,.2,3),taper(.008,.004,4),4)
def log_mossy(len=2.2,seed=0,r=.24):
    """rotten hollow log lying along x, broken ends, moss blanket on top, shelf fungi and ferns"""
    g=_rs(seed); b=Bag(); n=11; s=np.linspace(-.5,.5,n)*len; P=np.stack([s,r*.86+.04*np.sin(s*2+seed),.07*np.sin(s*1.7+seed)],1); R=r*(1+.08*np.sin(s*5+seed)); lg=limb('bark_moss',P,R,13,seed,lobe=.06,knot=.16,twist=.4,cap=False)
    def rag(v): v=v.copy(); e=np.abs(v[:,0])>len*.49; v[e,0]+=np.sign(v[e,0])*.16*noise3(v[e]*[0,17,17]+seed); return v
    b.add(lg.map(rag));
    for sg in(-1,1):        # hollow inside
        c=P[0 if sg<0 else -1]; b.add(lathe('end_grain',[(r*.96,.0),(r*.68,-.03),(r*.60,-.35),(0,-.42)],12,uv_rep=1).map(lambda v:v*[1,1,1]).rot(z=-90*sg).flip().flip().move(c[0]+sg*.0,c[1],c[2]))
    mo=grid('moss',len*.82,r*1.75,12,6).map(lambda v:np.stack([v[:,0],0*v[:,0],v[:,2]],1)); hw=r*.875
    def drape(v):
        a=v[:,2]/hw; edge=np.maximum(np.abs(a),np.abs(v[:,0])/(len*.41)); t=a*1.25+.25*noise3(v*4+seed); cy=np.interp(v[:,0],s,P[:,1]); cz=np.interp(v[:,0],s,P[:,2]); q=np.interp(v[:,0],s,R)*1.07+.035*(1-edge**4)*(1+.9*noise3(v*8+seed))-.05*(edge>.98); return np.stack([v[:,0]+.12*noise3(v*3.3+9)*(np.abs(v[:,0])>len*.36),cy+np.cos(t)*q,cz+np.sin(t)*q],1)
    b.add(mo.map(drape))
    for i in range(3): b.add(mushroom_shelf(seed+i,4,.13).rot(y=g.choice([0,180])).move(g.uniform(-.38,.38)*len,r*.7,0).map(lambda v:v+np.array([0,0,1])*np.where(v[:,2:3]>=0,r*.93,-r*.93)))
    for i in range(4): sg=g.choice([-1,1]); b.add(fern(seed+i,.34,n=6).move(g.uniform(-.45,.45)*len,0,sg*r*1.05))
    for i in range(3): b.add(limb('bark_moss',wander([g.uniform(-.4,.4)*len,r*1.5,0],[g.normal(0,.5),1,g.normal(0,.7)],g.uniform(.12,.4),5,.3,seed+i),taper(.045,.018,5),6,i))
    return b.mesh()
