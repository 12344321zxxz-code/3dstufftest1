"""KIT architecture. Floor things: base y=0, centred. WALL things: back plane z=0, stick out to +z. CEILING things (ceiling_beam, roof_boss): top at y=0, hang down.
Frames/arches: opening centred on x=0, you walk along z, centred in the wall (z=0)."""
from props._kit import *
TRIM='statue_dark'; PALE='statue_stone'
# ------------------------------------------------------------------ moss helpers
def moss_lump(w,d,h=.025,seed=0,mat='moss',n=7):
    """soft irregular cushion lying on y=0"""
    s=seed*5.1
    def hf(x,z): q=np.stack([x*5+s,z*5,x*0],1); e=np.hypot(x/(w/2),z/(d/2))+.35*noise3(q*1.3); return np.where(e<1,h*np.sqrt(np.clip(1-e,0,1))*(1+.5*noise3(q*2.5)),-.02)
    m=grid(mat,w,d,n,n,hf); v,f,u=m.parts[mat]; keep=(v[f][:,:,1]>-.015).any(1); return Mesh().add(mat,v,f[keep],u)
# ------------------------------------------------------------------ frames
def _jambs(mat,w,h,d,seed,out,sizes,hs=(.24,.36),rough=.005,b=.014,chip=.012):
    m=Mesh(); R=rng(seed)
    for s in (-1,1):
        y=0;i=int(s>0)
        while y<h-.01:
            hh=R.uniform(*hs); hh=h-y if h-y-hh<hs[0]*.6 else hh
            L=sizes[i%2]*R.uniform(.92,1.08); D=d+2*out*R.uniform(.8,1.15); k=seed*97+i*13+(s>0)*7
            m+=block(mat,L,hh-.005,D,b,k,rough,chip=chip if R.random()<.35 else 0).move(s*(w/2-.004+L/2),y,0); y+=hh;i+=1
    return m
def threshold(w,d,mat='stone_floor',seed=0):
    m=box(mat,w+.06,.07,d,bevel=.018,seg=4); m=uvshift(m,seed)
    return m.map(lambda v:v+np.stack([v[:,0]*0,-.010*np.exp(-(v[:,0]/(w*.3))**2)*(v[:,1]>.03)+.003*noise3(v*6+seed),v[:,0]*0],1)).move(0,-.054,0)
def door_frame(w=.9,h=1.95,d=.4,style='stone',seed=0,mat=None):
    """surround of a rectangular opening: clear width w, height h, wall thickness d"""
    R=rng(seed+3); m=Mesh()
    if style=='brick':
        a=mat or 'brick_old'; m+=_jambs(a,w,h,d,seed,.035,(.2,.31),(.225,.235),.003,.008,0)
        n=11
        for i in range(n):
            t0=(i/n-.5);t1=((i+1)/n-.5); W=w+.36; H=.25; x0,x1=t0*W,t1*W; b=block(a,(x1-x0)-.006,H,d+.09+(.03 if i==n//2 else R.uniform(-.01,.01)),.008,seed+i,.002)
            m+=b.map(lambda v,xm=(x0+x1)/2:np.stack([(v[:,0]+xm)*(.86+.14*(v[:,1]/H)),v[:,1],v[:,2]],1)).move(0,h-.004,0)
        m+=block(a,w+.5,.055,d+.13,.01,seed+50).move(0,h+.252,0)
        return m+threshold(w,d+.2,'stone_floor',seed)
    if style=='wood':
        a=mat or 'wood_dark'; D=d+.09
        for s in (-1,1):
            m+=block(a,.15,h+.02,D,.014,seed+s+5,.004,seg=3).jitter(.006,3,seed).move(s*(w/2+.073),0,0)
            m+=block('stone_floor',.21,.13,D+.07,.02,seed+s+9,.006).move(s*(w/2+.10),-.01,0)
            for z in (-1,1): m+=beam(a,(s*(w/2+.10),h-.32,z*(D/2-.01)),(s*(w/2-.17),h+.035,z*(D/2-.01)),.075,.055,.01,seed+s+z)
            for z in (-1,1):
                for y in (.3,h*.55): m+=studz('iron_rust',s*(w/2+.075),y,z*D/2,.016,.012,z)
        m+=block(a,w+.52,.2,D+.05,.02,seed+20,.006,seg=3).jitter(.008,3,seed+1).move(0,h-.002,0)
        for s in (-1,1):
            for z in (-1,1): m+=studz('wood_rough',s*(w/2+.075),h+.1,z*(D/2+.022),.02,.012,z)
        return m+threshold(w,D+.06,'wood_plank',seed)
    if style=='root':
        a=mat or 'root_bark'
        for z in (-1,1):
            Z=z*(d/2)
            for k in range(4):
                o=.07+.045*k; r0=(.085,.06,.05,.036)[k]*R.uniform(.9,1.1); s=(-1)**k; P=[]
                q=lambda:R.uniform(-.03,.03)
                P=[(s*(w/2+o+.16),-.05,Z+z*.14),(s*(w/2+o+.03),.18,Z+z*.04),(s*(w/2+o+q()),h*.42,Z+z*(.03+q())),(s*(w/2+o+q()*.6),h*.82,Z+z*(.03+q())),(s*(w/2-.06),h+o+.02,Z+z*.04),(0,h+o+.06+q(),Z+z*(.05+q())),(-s*(w/2-.05),h+o+.03,Z+z*.03),(-s*(w/2+o+.05),h*.8,Z+z*.02),(-s*(w/2+o+.13+q()),h*(.55-.12*k),Z)]
                m+=root(a,P,r0,r0*.32,seed*9+k+(z>0)*4,24,7,.22)
            for k in range(5):
                s=1 if k%2 else -1; y=R.uniform(.25,h); m+=root(a,[(s*(w/2+.1),y,Z+z*.03),(s*(w/2+.26),y+R.uniform(-.1,.25),Z+z*.05),(s*(w/2+.42),y+R.uniform(-.2,.45),Z+z*.01),(s*(w/2+.55),y+R.uniform(-.2,.6),Z-z*.05)],.03,.007,seed+k*3,9,5)
        for k in range(3):   # through the reveal
            s=1 if k%2 else -1; y=.5+.55*k; m+=root(a,[(s*(w/2+.09),y,-d/2-.05),(s*(w/2+.03),y+.12,0),(s*(w/2+.09),y+.2,d/2+.05)],.045,.035,seed+k+40,9,6)
        m+=root(a,[(-w/2-.1,h+.04,-d/2),(0,h+.055,0),(w/2+.1,h+.04,d/2)],.055,.04,seed+60,10,6)
        for z in (-1,1):
            for k in range(2): c=card('roots_hang_%d'%(1+(k+seed)%3),.34,.42).move(0,-.42,0).rot(0,R.uniform(-20,20),0); m+=c.move(R.uniform(-w*.4,w*.4),h+.1,z*(d/2+.09))
        m+=moss_lump(.34,.2,.03,seed).move(-.12,h+.2,d/2-.02)+moss_lump(.26,.18,.03,seed+3).move(w/2+.08,0,d/2+.05)
        return m+threshold(w,d+.1,'mud_floor',seed)
    if style=='cave':
        a=mat or 'cave_wall'; m+=_jambs(a,w,h,d,seed,.07,(.22,.32),(.32,.5),.017,.045,.03).jitter(.012,4,seed).uvscale(1.6)
        m+=block(a,w+.62,.3,d+.2,.06,seed+9,.02,seg=4,chip=.05).jitter(.03,3,seed+2).map(lambda v:np.stack([v[:,0],np.maximum(v[:,1],0)+.0,v[:,2]],1)).move(0,h-.003,0)
        return m+threshold(w,d+.3,'cave_floor',seed)
    a=mat or TRIM; m+=_jambs(a,w,h,d,seed,.045,(.19,.29))
    n=5; W=w+.44; H=.27                                     # flat arch of wedges
    e=np.linspace(-.5,.5,n+1)
    for i in range(n):
        k=i==n//2; b=block(a,1,H*(1.2 if k else 1),d+.1+(.05 if k else R.uniform(-.012,.012)),.015,seed+i,.003); x0,x1=e[i],e[i+1]
        def fn(v,x0=x0,x1=x1): s=(.80+.2*v[:,1]/H); u=v[:,0]+.5; return np.stack([(x0+(x1-x0)*(.015+.97*u))*W*s,v[:,1],v[:,2]],1)
        m+=b.map(fn).move(0,h-.004,0)
    m+=block(a,w+.6,.06,d+.17,.014,seed+31,.003,seg=2).move(0,h+.262,0)
    for s in (-1,1): m+=block(a,.27,.16,d+.16,.02,seed+40+s,.004).move(s*(w/2-.003+.135),-.01,0)
    return m+threshold(w,d+.24,'stone_floor',seed)
def arch_portal(w=1.3,h=2.3,d=.45,style='stone',seed=0,fill=None):
    """round-headed arch: clear width w, crown at h. fill=(W,H) also builds the wall around it up to a corridor section W x H"""
    a,k={'stone':(TRIM,PALE),'brick':('brick_old','brick_old'),'cave':('cave_wall','cave_wall'),'pale':(PALE,TRIM),'wood':('wood_dark','wood_dark'),'root':('root_bark','root_bark')}.get(style,(TRIM,PALE)); ry=min(w/2,h*.45); hs=h-ry; m=Mesh(); ro={'cave':.016}.get(style,.004)
    if style=='root':
        R=rng(seed); m+=door_frame(w,hs+ry*.75,d,'root',seed); return m
    m+=_jambs(a,w,hs-.1,d,seed,.03,(.24,.3),rough=ro); n=2*int(round(pi*(w/2+.13)/.25/2))+1
    m+=arch_ring(a,w-.008,hs,.26,d+.05,n,seed,.035,ey=ry/(w/2),rough=ro,matk=k)
    for s in (-1,1):
        m+=block(k,.36,.10,d+.13,.022,seed+s+60,.004).move(s*(w/2+.165),hs-.105,0); m+=block(a,.36,.2,d+.13,.03,seed+s+70,.005).move(s*(w/2+.175),0,0)
    if fill: m+=panel('stone_wall' if style!='brick' else 'brick_old',fill[0],fill[1],outline(w+.04,h+.02,12,ry+.02),max(.1,d-.06))
    return m+threshold(w,d+.14,'stone_floor',seed)
# ------------------------------------------------------------------ hero arches
def _archpath(w,h,n):
    """centre line around a round-headed opening, equally spaced; returns pts (x,y) and outward normals"""
    hs=h-w/2; a=np.radians(np.linspace(180,0,40)); P=np.vstack([[(-w/2,0)],np.stack([np.cos(a)*w/2,hs+np.sin(a)*w/2],1),[(w/2,0)]]); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); s=np.linspace(0,L[-1],n); q=np.stack([np.interp(s,L,P[:,i]) for i in (0,1)],1)
    T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; return q,np.stack([-T[:,1],T[:,0]],1),s/L[-1]
@lru_cache(None)
def serpent_head(tris=420,mat='statue_stone'):
    """carved open-mouthed serpent head, .3 long, neck at the origin, looks to +z"""
    def f(p):
        q=p.copy(); q[:,0]=np.abs(q[:,0])
        d=sd_capsule(p,(0,0,-.03),(0,.012,.06),.058,.066)*1.0; d=smin(d,sd_ellipsoid(p,(0,.022,.12),(.082,.046,.095)),.04)     # skull
        d=smin(d,sd_ellipsoid(p,(0,.016,.235),(.050,.030,.075)),.04); d=smin(d,sd_capsule(q,(.028,.052,.115),(.045,.05,.20),.019,.010),.012)       # snout, brow ridge
        d=smin(d,sd_ellipsoid(q,(.068,-.012,.075),(.032,.03,.05)),.03)                 # jaw muscle
        jaw=sd_capsule(p,(0,-.035,.08),(0,-.092,.255),.042,.026); jaw=smax(jaw,-(p[:,1]+.030+(p[:,2]-.08)*.36),.01); d=smin(d,jaw,.018)
        d=smax(d,-sd_ellipsoid(p,(0,-.040,.225),(.040,.034,.115)),.008)                # mouth hollow
        d=smax(d,-sd_ellipsoid(q,(.052,.037,.165),(.013,.012,.018)),.004)              # eye pit
        d=smax(d,-sd_ellipsoid(q,(.020,.040,.292),(.007,.007,.012)),.003)              # nostril
        return d+.0022*np.cos(p[:,2]*120)*np.cos(q[:,0]*110)*(p[:,2]<.1)
    m=sculpt(mat,f,(-.12,-.14,-.1),(.12,.09,.33),.0095,tris); 
    for s in (-1,1):
        m+=tube('bone',[(s*.028,-.002,.27),(s*.029,-.035,.272),(s*.026,-.064,.258)],[.0085,.006,.001],5,False); m+=tube('bone',[(s*.02,-.088,.262),(s*.021,-.062,.268),(s*.021,-.048,.266)],[.006,.004,.001],4,False)
        m+=sphere('enamel_red',.0125,6,5).move(s*.049,.024,.165)
    t=[(0,-.05,.13),(0,-.060,.24),(0,-.052,.31),(0,-.068,.35)]; m+=tube('cloth_red_felt',t,[.012,.010,.006,.004],4)
    for s in (-1,1): m+=tube('cloth_red_felt',[(0,-.068,.348),(s*.012,-.082,.375),(s*.024,-.082,.395)],[.004,.003,.001],3,False)
    return m
def arch_serpent(W=1.52,H=3.05,h=1.86,w=.98,d=.34,mat='statue_stone',seed=0):
    """HERO. three carved serpents twine up one side and down the other; closes a corridor W x H, opening w x h"""
    sk=have('stone_scales',mat); m=panel('stone_wall',W,H,outline(w+.16,h+.08,14),d-.1); c=.125; P,N,t=_archpath(w+2*c,h+c,96); n=len(P); L=(h-w/2)*2+pi*(w/2+c); turns=4.5
    for k in range(3):
        ph=t*2*pi*turns+k*2*pi/3; fl=np.clip(np.minimum(t,1-t)*L/.35,0,1); ax=.080+(1-fl)*.02; az=.150+(1-fl)*.035
        q=np.stack([P[:,0]+N[:,0]*ax*np.cos(ph),P[:,1]+N[:,1]*ax*np.cos(ph),az*np.sin(ph)],1); r=.060*(1+.055*np.cos(np.arange(n)*pi))*(.92+.12*np.sin(t*pi)); m+=uvshift(tube(sk,q,r,8,False),k)
    m+=tube(TRIM,np.stack([P[:,0],P[:,1],P[:,0]*0],1)[::4],.07,6,False)
    hd=serpent_head(460,sk)
    def neck(p,yaw,pit,sc=1.0,k=0):
        """neck leaves the braid at p, rears out to +z and ends in a head"""
        p=np.array(p); R=rotmat(pit,yaw,0); f=R@np.array([0,0,1.]); up=np.array([0,1.,0]); e=p+np.array([0,.10,.12])+f*.05
        q=spline([p+[.10*(1 if k else -1),-.03,-.16],p+[.03*(1 if k else -1),.02,-.02],p+[0,.10,.05],e],12); return tube(sk,q,np.linspace(.05,.058,12)*sc,8,False)+hd.scale(sc).map(lambda v:v@R.T+e)
    H1=neck((0,h+c,.13),0,22,1.05)+neck((-(w/2+c)*.80,h-w/2+(w/2+c)*.64,.12),-24,14,.86,1)+neck(((w/2+c)*.80,h-w/2+(w/2+c)*.64,.12),24,14,.86,0)
    m+=H1; m+=H1.rot(0,180,0)
    for s in (-1,1):                                   # coiled tails on worn plinths
        m+=block(TRIM,W/2-w/2+.02,.16,d+.22,.03,s+5,.005,seg=2,chip=.03).move(s*(W/4+w/4+.0),0,0)
        for z in (-1,1): a=np.linspace(0,2.6*pi,22); rr=np.linspace(.10,.045,22); m+=tube(sk,np.stack([s*(w/2+c)+np.cos(a)*rr,.18+np.linspace(0,.09,22),z*(.17)+np.sin(a)*rr*.62],1),np.linspace(.040,.008,22),6)
    return m+threshold(w,d+.3,'stone_floor',seed)
def arch_skulls(W=1.52,H=3.05,h=2.44,w=1.0,d=.36,seed=0,blade=True):
    """HERO. arch of stacked carved skulls; the EAST (+x) jamb has a vertical slot for a swinging blade"""
    m=panel('stone_wall',W,H,outline(w+.02,h+.01,14),d-.02,intr=TRIM); R=rng(seed); S=[skull_lo(i,170).remat('statue_stone') for i in range(4)]+[skull_lo(5,150,True,False).remat('statue_stone')]; hs=h-w/2; c=.125; k=0
    for z in (1,-1):
        for s in (-1,1):
            y=.26
            while y<hs+.02:
                q=S[R.integers(5)].scale(1.44,1.28,1.05).rot(R.uniform(-9,9),R.uniform(-16,16),R.uniform(-10,10)).move(s*(w/2+c+R.uniform(-.012,.012)),y,d/2-.012); m+=uvshift(q if z>0 else q.rot(0,180,0),k); y+=.218;k+=1
        n=11
        for i in range(n):
            a=math.radians(180*(i+.5)/n); q=S[R.integers(4)].scale(1.26*(1.28 if i==n//2 else 1),1.18*(1.2 if i==n//2 else 1),1.05).rot(R.uniform(0,12),R.uniform(-12,12),0).rot(0,0,math.degrees(a)-90).move(math.cos(a)*(w/2+c),hs+math.sin(a)*(w/2+c),d/2-.012); m+=uvshift(q if z>0 else q.rot(0,180,0),k); k+=1
        for i in range(9): # small skulls packed into the corners above
            a=22+17*i+R.uniform(-5,5); rr=w/2+c+R.uniform(.19,.24); x,y=math.cos(math.radians(a))*rr,hs+math.sin(math.radians(a))*rr
            if abs(x)<W/2-.07: q=S[R.integers(5)].scale(.80).rot(0,R.uniform(-20,20),R.uniform(-30,30)).move(x,y,d/2-.012); m+=q if z>0 else q.rot(0,180,0)
    for s in (-1,1): m+=block(TRIM,W/2-w/2+.02,.15,d+.14,.025,s+3,.005,seg=2,chip=.03).move(s*(W/4+w/4+.0),0,0)
    for s in (-1,1):     # skulls set into the reveals
        for i in range(8):
            if s>0 and blade: 
                for z in (-1,1): q=S[(i+z)%4].scale(.62).rot(0,90,0).rot(0,180,0).move(w/2+.004,.36+.215*i,z*.115); m+=q
            else: m+=S[i%4].scale(1.05).rot(0,90,0).move(-w/2-.008,.36+.215*i,0)
    if blade:
        x=w/2-.008; y0,y1=.28,1.98; m+=quad('coal',(x-.004,y0,.022),(x-.004,y0,-.022),(x-.004,y1,-.022),(x-.004,y1,.022))
        for z in (-1,1): m+=box('iron_rust',.02,y1-y0+.06,.018,.004).move(x-.004,y0-.03,z*.032); 
        for y in (y0-.03,y1): m+=box('iron_rust',.02,.03,.08,.004).move(x-.004,y,0)
        for i in range(7):
            for z in (-1,1): m+=stud('iron_rust',.009,.007).rot(0,0,90).move(x-.013,y0+.1+i*.25,z*.032)
        m+=quad('decal_scratches',(x-.0065,.5,.17),(x-.0065,.5,-.17),(x-.0065,1.75,-.17),(x-.0065,1.75,.17),uv='fit')
    return m+threshold(w,d+.3,'stone_floor',seed)
def _leaf(mat,L,w,seed=0):
    """thin carved leaf along +z, ribbed top, slightly lower underside"""
    V=np.array([(0,0,0),(w/2,.012,L*.42),(0,.022,L*.45),(-w/2,.012,L*.42),(0,-.01,L),(0,.006,L*.45)]); t=tile(mat); return Mesh().add(mat,V,[(0,2,1),(0,3,2),(2,4,1),(3,4,2),(0,1,5),(0,5,3),(5,1,4),(3,5,4)],V[:,[0,2]]/t+seed*.13)
def arch_trees(W=1.52,H=2.44,h=1.86,w=.98,d=.32,mat='statue_stone',seed=0,leaf='moss'):
    """HERO. two carved trees whose branches knit together overhead"""
    R=rng(seed+8); m=panel('stone_wall',W,H,outline(w+.12,h+.06,14),d-.12); hs=h-w/2; J=(W-w)/2; bk=mat
    for s in (-1,1):
        for k in range(3):       # twisted trunk
            t=np.linspace(0,1,20); ph=t*2*pi*1.15+k*2*pi/3+(s>0); ax=.062*(1+.5*(1-t)**3); az=.10*(1+.6*(1-t)**3); y=t*(hs+.02); P=np.stack([s*(w/2+J*.5+.01)+ax*np.cos(ph)*1.0,y,az*np.sin(ph)],1); P[:,0]=s*np.clip(s*P[:,0],w/2+.05,W/2+.05)
            m+=uvshift(tube(bk,P,.062*(1+.45*(1-t)**4)*(1+.12*noise3(np.stack([t*9,t*0+k,t*0+s],1))),8,False),k+s)
        for z in (-1,1):
            for k in range(4): x=s*(w/2+J*.5); a=(k-1.5)*.55+R.uniform(-.2,.2); L=R.uniform(.34,.62); q=[(x+a*.05,.30+.05*(k%2),z*.09),(x+a*.10,.11,z*.17),(x+a*.17+R.uniform(-.03,.03),.035,z*(.17+L*.4)),(x+a*.16+R.uniform(-.08,.08),.012,z*(.17+L*.75)),(x+a*.22+R.uniform(-.1,.1),-.03,z*(.17+L))]; m+=root(bk,[(np.clip(p[0],-W/2+.04,W/2-.04),p[1],p[2]) for p in q],.052,.009,seed+k+s*9+z*3,10,6)
        # limbs sweep over to the other side
        for z in (-1,1):
            for k in range(3):
                rr=(w/2+.075+.085*k); a=np.radians(np.linspace(180,[34,12,52][k],16)); wob=R.uniform(-1,1,16)*.012; X=-s*np.cos(a)*-1; x=s*np.abs(rr)*(-np.cos(a)) ; yy=hs-.05+np.sin(a)*(rr+wob)+.05*np.sin(a); zz=z*(.055+.045*np.sin(a*3+k*2.1+(s>0)*pi))+0*a; x=np.clip(x,-W/2+.03,W/2-.03); yy=np.minimum(yy,H-.04)
                Rr=np.linspace(.050-.006*k,.012,16)*(1+.18*np.sin(np.arange(16)*2.2+k)); m+=uvshift(tube(bk,np.stack([x,yy,zz],1),Rr,6,True),k*3+s)
                for j in range(4,16,3):
                    p=np.array([x[j],yy[j],zz[j]]); dr=np.array([R.uniform(-.8,.8),R.uniform(.0,1),z*R.uniform(.15,.7)]); dr/=np.linalg.norm(dr); L=R.uniform(.12,.22); q=p+dr*L; q[0]=np.clip(q[0],-W/2+.04,W/2-.04); q[1]=min(q[1],H-.05); m+=tube(bk,[p,(p+q)/2+[0,.02,0],q],[.014,.010,.004],5)
                    for _ in range(3): l=_leaf(leaf if R.random()<.55 else bk,R.uniform(.07,.11),R.uniform(.045,.065),j); m+=l.rot(R.uniform(-50,30),R.uniform(-80,80)+(0 if z>0 else 180),0).move(*(q+R.uniform(-.03,.03,3)))
    for z in (-1,1): m+=moss_lump(.2,.2,.03,seed+z).move(-w/2-.12,.0,z*.26)
    return m+threshold(w,d+.3,'stone_floor',seed)
# ------------------------------------------------------------------ pillars, ribs, courses
def pillar(h=3.05,style='square',r=.2,mat=TRIM,seed=0):
    """square | round (drums) | engaged (half pillar: back plane z=0, sticks out +z). r = half width of the shaft"""
    m=Mesh(); cp=PALE if mat==TRIM else mat
    if style=='round':
        m+=block(mat,r*3,.14,r*3,.025,seed,.005,seg=2,chip=.03); prof=[(r*1.42,.14),(r*1.46,.18),(r*1.40,.225),(r*1.18,.24),(r*1.15,.27),(r*1.24,.295),(r*1.05,.33)]; m+=lathe(mat,prof,16); y=.33; top=h-.40; n=max(2,int(round((top-y)/.62)))
        for i in range(n):
            a=y+(top-y)*i/n;b=y+(top-y)*(i+1)/n; q=lathe(mat,[(r*.96,a),(r*1.02,a+.018),(r*1.03,(a+b)/2),(r*.995,b-.016),(r*.95,b)],16); m+=uvshift(q.move(*(rng(seed+i).uniform(-.006,.006,2).tolist()[0:1]+[0]+[0])),seed+i)
        m+=lathe(cp,[(r*.98,top),(r*1.13,top+.02),(r*1.02,top+.05),(r*1.1,top+.12),(r*1.5,top+.25),(r*1.55,top+.28)],16)
        for i in range(8): a=i*pi/4; m+=_leaf(cp,.24,.13,i).rot(-68,0,0).rot(0,math.degrees(a),0).move(math.sin(a)*r*1.03,top+.03,math.cos(a)*r*1.03)
        return m+block(cp,r*3.2,.12,r*3.2,.02,seed+9,.004).move(0,h-.12,0)
    eng=style=='engaged'; D=r*1.3 if eng else 2*r
    def pc(w,hh,dd,y,b,k,mt=mat,seg=1): return block(mt,w,hh,dd,b,seed+k,.004,seg=seg,chip=.015).move(0,y,(dd/2-.01) if eng else 0)
    m+=pc(2*r+.18,.2,D+.12,0,.025,1,seg=2)+pc(2*r+.09,.09,D+.06,.2,.03,2); y=.29; top=h-.34; n=max(2,int(round((top-y)/.55)))
    for i in range(n): a=y+(top-y)*i/n; m+=pc(2*r*(1+.02*(-1)**i),(top-y)/n-.004,D,a,.035,3+i)
    m+=pc(2*r+.07,.05,D+.05,top,.018,30,cp)+pc(2*r+.02,.12,D+.02,top+.05,.02,31)+pc(2*r+.13,.08,D+.09,top+.17,.03,32,cp)+pc(2*r+.22,.10,D+.15,top+.24,.02,33,cp)
    if not eng or True:
        for z in ((1,) if eng else (1,-1)): m+=skullless_boss(.055).rot(0,0 if z>0 else 180,0).move(0,top+.105,(D+.0) if eng else z*(r+.005))
    return m
def skullless_boss(r=.06,mat=PALE): 
    """little carved rosette facing +z"""
    m=stud(mat,r*.42,r*.35,8).rot(90,0,0)
    for i in range(8): m+=_leaf(mat,r*1.0,r*.56,i).rot(-14,0,0).rot(90,0,0).rot(0,0,i*45).move(0,0,.004)
    return m
def rib(w=1.52,h=2.44,style='vault',d=.24,mat=TRIM,seed=0,legs=True):
    """cross rib inside a corridor of width w, height h, walk along z. 'vault' follows the shell's arch vault, 'flat' = stone beam on corbels, 'wood' = timber frame"""
    m=Mesh(); R=rng(seed)
    if style=='flat':
        m+=block(mat,w,.17,d,.022,seed,.004,seg=3).move(0,h-.17,0)
        for s in (-1,1): m+=corbel(d*.9,.26,.17,PALE,seed+s).rot(0,-s*90,0).move(s*w/2,h-.17-.26,0)
        if legs:
            for s in (-1,1):
                y=0;i=0
                while y<h-.44: hh=min(R.uniform(.3,.42),h-.43-y); hh=h-.43-y if h-.43-y-hh<.2 else hh; m+=block(mat,.09+.012*(i%2),hh-.004,d*(.92+.08*(i%2)),.016,seed+i+(s>0)*9,.003).move(s*(w/2-.04),y,0); y+=hh;i+=1
        return m
    if style=='wood':
        a='wood_dark'
        for s in (-1,1): m+=block(a,.14,h-.16,.17,.016,seed+s,.006,seg=3).jitter(.01,2,seed).move(s*(w/2-.06),0,0); m+=beam(a,(s*(w/2-.08),h-.55,0),(s*(w/2-.42),h-.14,0),.1,.09,.012,seed+s+4)
        m+=block(a,w+.06,.18,.19,.018,seed+9,.006,seg=3).move(0,h-.18,0)
        for s in (-1,1):
            for z in (-1,1): m+=studz('iron_rust',s*(w/2-.06),h-.09,z*.096,.018,.014,z)
        return m
    hs=h*.62; ry=h-hs-.10; n=9; rx=w/2-.09
    e=np.linspace(180,0,n+1)
    for i in range(n):
        k=i==n//2; am=(e[i]+e[i+1])/2; q=block(PALE if k else mat,1,.12*(1.35 if k else 1),d*(1.12 if k else R.uniform(.95,1.03)),.016,seed+i,.003,seg=2)
        def fn(v,a0=e[i],a1=e[i+1],k=k): a=np.radians((a0+a1)/2-v[:,0]*(a1-a0)*-.985); o=v[:,1]-(.03 if k else 0); return np.stack([(rx+o)*np.cos(a),hs+(ry+o)*np.sin(a),v[:,2]],1)
        g=q.map(fn); f=g.parts[PALE if k else mat]; T=f[0][f[1]]; 
        vol=np.einsum('ij,ij->i',T[:,0]-T.mean((0,1)),np.cross(T[:,1]-T.mean((0,1)),T[:,2]-T.mean((0,1)))).sum(); m+=g if vol>0 else g.flip()
    for s in (-1,1):
        m+=block(PALE,.17,.08,d+.08,.02,seed+s+20,.003).move(s*(w/2-.075),hs-.085,0)
        if legs:
            y=0;i=0
            while y<hs-.1: hh=R.uniform(.28,.42); hh=hs-.085-y if hs-.085-y-hh<.2 else hh; m+=block(mat,.1+.014*(i%2),hh-.004,d*(.94+.07*(i%2)),.016,seed+i+(s>0)*9+30,.003).move(s*(w/2-.045),y,0); y+=hh;i+=1
        else: m+=corbel(d*.9,.24,.14,mat,seed+s).rot(0,-s*90,0).move(s*w/2,hs-.085-.24,0)
    return m
def _course(mat,L,prof,seed,bl=(.45,.8)):
    """run of separate moulded blocks along x with side profile [(z,y)..] from bottom-back round the front to top-back"""
    R=rng(seed); m=Mesh(); x=-L/2; t=tile(mat); P=np.array(prof,float); i=0
    while x<L/2-.01:
        l=R.uniform(*bl); l=L/2-x if L/2-x-l<bl[0]*.6 else l; a,b=x+.0025,x+l-.0025; o=R.uniform(0,1,2); dz=R.uniform(-.006,.006); dy=R.uniform(-.003,.003); ns=max(2,int(l/.35)); xs=np.linspace(a,b,ns+1); n=len(P); c=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))])
        V=np.array([[q,p[1]+dy,p[0]+dz*(p[0]>.005)] for q in xs for p in P]); V=V+.004*np.stack([V[:,0]*0,noise3(V*5+seed),noise3(V*5+seed+9)],1)*(V[:,2:3]>.005); U=np.array([[q/t,k/t] for q in xs for k in c])+o; F=[]
        for j in range(ns):
            for k in range(n-1): e=j*n+k; F+=[[e,e+n,e+n+1],[e,e+n+1,e+1]]
        T=V[np.array(F)]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); F=np.array(F); F=F if nn[:,2].sum()>0 else F[:,::-1]; m.add(mat,V,F,U)
        for e,sg in ((0,-1),(ns*n,1)):
            cc=V[e:e+n]; C=np.vstack([cc.mean(0)*[1,1,.3],cc]); f=np.array([[0,k+1,k+2] for k in range(n-1)]); T=C[f]; 
            if (np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,0].sum())*sg<0: f=f[:,::-1]
            m.add(mat,C,f,C[:,[2,1]]/t+o)
        x+=l;i+=1
    return m
def plinth_course(L=2.0,h=.2,d=.07,mat=TRIM,seed=0):
    """skirting blocks along x. WALL thing (back z=0)"""
    return _course(mat,L,[(0,0),(d,0),(d,h*.68),(d*.86,h*.76),(d*.45,h*.88),(d*.36,h),(0,h)],seed)
def cornice(L=2.0,h=.17,d=.12,mat=TRIM,seed=0):
    """moulding along x, top at y=h. WALL thing"""
    return _course(mat,L,[(0,0),(d*.18,0),(d*.22,h*.18),(d*.36,h*.24),(d*.42,h*.42),(d*.78,h*.60),(d*.86,h*.62),(d,h*.70),(d,h),(0,h)],seed)
def corbel(w=.22,h=.28,d=.22,mat=TRIM,seed=0):
    """scrolled bracket, WALL thing, top at y=h"""
    pr=[(0,0),(d*.22,.0),(d*.36,h*.06),(d*.34,h*.2),(d*.30,h*.32),(d*.42,h*.48),(d*.70,h*.58),(d*.88,h*.66),(d*.92,h*.78),(0,h*.78)]; P=np.array(pr); m=prism(mat,[(z,y) for z,y in pr],w).map(lambda v:np.stack([v[:,1]-w/2,v[:,2],v[:,0]],1)); v,f,u=m.parts[mat]; T=v[f]; 
    if np.einsum('ij,ij->i',T[:,0]-v.mean(0),np.cross(T[:,1]-v.mean(0),T[:,2]-v.mean(0))).sum()<0: m=m.flip()
    return warp(uvshift(m,seed),.003,seed)+block(mat,w*1.16,h*.22,d*1.08,.014,seed+3,.003,chip=.01).move(0,h*.78,d*.54-.004)
def wall_niche(w=.5,h=.8,d=.24,mat=TRIM,seed=0,back='statue_dark'):
    """shallow arched shrine niche built out from the wall by d. shelf surface at y=.07, clear w x h. WALL thing"""
    m=Mesh(); D=d; ry=w/2; hs=h-ry
    for s in (-1,1): m+=_jambs(mat,w,hs,D,seed,0,(.1,.13),(.2,.3)).move(0,.07,D/2) if s<0 else Mesh()
    m+=arch_ring(mat,w-.006,hs+.07,.13,D+.01,7,seed,.02,matk=PALE).move(0,0,D/2)
    m+=block(PALE,w+.36,.08,D+.07,.018,seed+3,.003,seg=2).move(0,-.01,(D+.07)/2); m+=corbel(.13,.18,D*.8,mat,seed).move(-w*.42,-.19,0)+corbel(.13,.18,D*.8,mat,seed+1).move(w*.42,-.19,0)
    O=outline(w+.02,h+.01,10); O=O+[0,.07]; V=np.vstack([[0,hs*.6+.07],O]); f=[[0,i+2,i+1] for i in range(len(O)-1)]+[[0,1,len(O)]]; V3=np.stack([V[:,0],V[:,1],V[:,0]*0+.012],1); return m.add(back,V3,f,V/tile(back))
def ceiling_beam(L=3.0,w=.2,h=.24,mat='wood_dark',seed=0,sag=.02,straps=True):
    """heavy timber along x. CEILING thing: top at y=0"""
    m=block(mat,L,h,w,.022,seed,.006,seg=5).map(lambda v:v+np.stack([v[:,0]*0,-sag*np.cos(np.clip(v[:,0]/L,-.5,.5)*pi)*(v[:,1]<h*.5)+.006*noise3(v*[3,9,9]+seed),.007*noise3(v*[3,8,8]+seed+5)],1)).move(0,-h,0)
    if straps:
        for s in (-1,1):
            x=s*L*.36
            for q in (box('iron_rust',.05,.008,w+.02,.002).move(x,-h-.014,0),box('iron_rust',.05,h*.95,.008,.002).move(x,-h*.98,w/2+.010),box('iron_rust',.05,h*.95,.008,.002).move(x,-h*.98,-w/2-.010)): m+=q
            for y in (-.06,-h+.05):
                for z in (-1,1): m+=studz('iron_rust',x,y,z*(w/2+.013),.011,.008,z)
    return m
def roof_boss(r=.2,mat=PALE,seed=0,style='flower'):
    """carved boss for the crown of a vault. CEILING thing: top at y=0"""
    m=lathe(TRIM,[(0,-r*.42),(r*.5,-r*.40),(r*.86,-r*.28),(r*.97,-r*.12),(r*1.0,0)],14)
    for k,(n,L,wd,rr,y) in enumerate(((8,r*.62,r*.42,r*.36,-r*.36),(6,r*.44,r*.32,r*.10,-r*.47))):
        for i in range(n): a=i*2*pi/n+k*.4; m+=_leaf(mat,L,wd,i).flip().scale(1,-1,1).rot(-14-14*k,0,0).rot(0,math.degrees(a),0).move(math.sin(a)*rr,y,math.cos(a)*rr)
    return m+sphere(mat,r*.17,8,5).move(0,-r*.70,0)
# ------------------------------------------------------------------ broken bits
def broken_block(seed=0,s=.3,mat=TRIM):
    R=rng(seed); w,h,d=s*R.uniform(.9,1.4),s*R.uniform(.55,.8),s*R.uniform(.7,1.05); c=R.uniform(.1,.35); n=R.normal(0,1,3); n[1]=abs(n[1]); n/=np.linalg.norm(n); o=seed*3.3
    def f(p): q=sd_box(p,(0,h/2,0),(w/2,h/2,d/2),.012); e=(p-[0,h/2,0])@n-(.28+.1*c)*min(w,d)-.035*fbm(p*9+o,3); return smax(q+.004*fbm(p*14+o,2),e,.006)
    return sculpt(mat,f,(-w/2,0,-d/2),(w/2,h,d/2),max(w,d)/20,130)
def rubble_pile(r=.6,seed=0,mat=TRIM,n=None,h=None):
    """heap of broken blocks and grit"""
    R=rng(seed); h=h or r*.42; s=seed*2.7; m=grid('cave_floor',2*r,2*r,9,9,lambda x,z:np.maximum(h*.62*np.clip(1-np.hypot(x,z)/r-.12*noise3(np.stack([x*4+s,z*4,x*0],1)),0,1)**.8+.02*noise3(np.stack([x*13+s,z*13,x*0],1)),-.02)-.004)
    v,f,u=m.parts['cave_floor']; keep=(np.hypot(v[f][:,:,0],v[f][:,:,2])<r*1.02).any(1); m=Mesh().add('cave_floor',v,f[keep],u); n=n or int(10+16*r)
    for i in range(n):
        a=R.uniform(0,2*pi); q=r*(i/n)**.7*R.uniform(.8,1.1); y=h*.62*max(0,1-q/r)**.8; sz=R.uniform(.09,.26)*min(1.2,.6+r*.6)*(1.15-.6*q/r); b=broken_block(int(R.integers(0,12)),.3,mat).scale(sz/.3); m+=uvshift(b.rot(R.uniform(-35,35),R.uniform(0,360),R.uniform(-35,35)),i).move(q*math.cos(a),y-sz*.22,q*math.sin(a))
    for i in range(n): a=R.uniform(0,2*pi); q=r*R.uniform(.5,1.35); m+=rock(mat,.022+.02*R.random(),i%5,16).rot(0,R.uniform(0,360),0).move(q*math.cos(a),max(0,h*.62*max(0,1-q/r)**.8)-.004,q*math.sin(a))
    return m
def floor_slab_loose(seed=0,mat='stone_floor'):
    """heaved, cracked paving slab with a dark gap beneath, ~.65 x .55"""
    R=rng(seed); w,d=R.uniform(.55,.75),R.uniform(.45,.6); c=R.uniform(-.1,.1); k=[(-w/2+R.uniform(0,.03),-d/2),(c-.02,-d/2+.01),(c+.05,-d*.12),(c-.03,d*.16),(c+.03,d/2),(-w/2,d/2-R.uniform(0,.04))]; e=[(w/2-R.uniform(0,.03),-d/2),(w/2,d/2),(c+.045,d/2),(c-.012,d*.16),(c+.066,-d*.12),(c-.002,-d/2+.01)]
    m=uvshift(prism(mat,k,.06),seed).rot(R.uniform(3,7),0,R.uniform(-7,-3)).move(0,-.02,0)+uvshift(prism(mat,e,.06),seed+1).rot(R.uniform(-5,-1),0,R.uniform(2,8)).move(0,-.012,0)
    m=m.jitter(.006,7,seed); m+=grid('soil_black',w*1.12,d*1.12,3,3).move(0,.004,0)
    for i in range(9): a=R.uniform(0,2*pi); m+=rock(TRIM,R.uniform(.012,.03),i,16).move(math.cos(a)*w*.62,0,math.sin(a)*d*.62)
    return m+moss_lump(.22,.12,.02,seed).move(c,.035,d*.2)
def step_block(w=1.5,d=.32,h=.2,mat='stone_floor',seed=0):
    """one stair tread, front +z, worn in the middle"""
    R=rng(seed); m=Mesh(); x=-w/2; n=max(1,int(round(w/.6))); e=np.linspace(-w/2,w/2,n+1); e[1:-1]+=R.uniform(-.06,.06,n-1)
    for i in range(n): m+=block(mat,e[i+1]-e[i]-.004,h,d,.02,seed+i,.003,seg=3,chip=.012 if R.random()<.4 else 0).move((e[i]+e[i+1])/2,0,0)
    return m.map(lambda v:v-np.stack([v[:,0]*0,.022*np.exp(-(v[:,0]/(w*.26))**2)*np.clip(v[:,1]/h*2-1,0,1)*(.6+.8*np.clip(v[:,2]/d+.5,0,1)),v[:,0]*0],1))
def buttress(h=2.2,w=.4,d=.5,mat=TRIM,seed=0):
    """stepped buttress. WALL thing"""
    m=Mesh(); R=rng(seed); y=0;i=0
    while y<h-.2:
        t=y/h; D=d*(1 if t<.38 else .68 if t<.72 else .4); hh=min(R.uniform(.26,.36),h-y); n=1 if i%2 else 2
        for k in range(n): W=w*(1+.02*(i%2)); m+=block(mat,W/n-.003,hh-.004,D,.02,seed+i*3+k,.004,chip=.02).move((k-(n-1)/2)*W/n,y,D/2-.01)
        y+=hh; t2=y/h
        for lim,D2 in ((.38,.68),(.72,.4)):
            if t<lim<=t2: q=box(PALE,w+.06,.12,d*.34+.05,.016); m+=uvshift(q.map(lambda v:np.stack([v[:,0],v[:,1]*np.clip(1-(v[:,2]+.1)/(d*.42)*.72,.3,1),v[:,2]],1)),i).move(0,y,d*(D2+.17)-.01); 
        i+=1
    return m+block(PALE,w+.08,.1,d*.4+.07,.02,seed+90,.004).move(0,y,d*.2+.02)
def brick_patch(w=.7,h=.6,mat='brick_old',seed=0):
    """old repair: irregular patch of proud bricks in mortar. WALL thing, vertical centre at y=h/2"""
    R=rng(seed); m=Mesh(); bh,bw=.068,.215; rows=int(h/bh)
    for j in range(rows):
        for i in range(-int(w/bw/2)-1,int(w/bw/2)+2):
            x=(i+.5*(j%2))*bw; e=(x/(w/2))**2+((j+.5)/rows*2-1)**2+.3*noise3(np.array([[x*4+seed,j*.4,0]]))[0]
            if e<1: L=bw-.012; z=.035*R.uniform(.5,1.3); m+=uvshift(warp(box(mat,L,bh-.011,z,bevel=.006),.0018,seed+i+j*20),i+j*17).move(x+R.uniform(-.003,.003),j*bh,z/2)
    n=16; a=np.linspace(0,2*pi,n+1)[:-1]; rr=1+.12*np.sin(a*3+seed)+.08*np.sin(a*7); V=np.vstack([[0,h/2,.013],np.stack([np.cos(a)*w*.53*rr,h/2+np.sin(a)*h*.53*rr,a*0+.004],1)]); return m.add('stone_ceil',V,[[0,i+1,(i+1)%n+1] for i in range(n)],V[:,:2]/tile('stone_ceil'))
def iron_grate(w=.8,h=.6,seed=0,mat='iron_rust',frame=True,bars=None):
    """barred culvert grate standing in the xy plane (z=0 centre)"""
    R=rng(seed); m=Mesh(); n=bars or max(3,int(w/.12))
    for i in range(n):
        x=-w/2+w*(i+.5)/n; b=R.uniform(-.012,.012); m+=tube(mat,[(x,.01,0),(x+b,h*.5,R.uniform(-.008,.008)),(x,h-.01,0)],[.0125,.0105,.0125],5)
    for y in (h*.3,h*.72): m+=box(mat,w,.034,.012,.003).move(0,y,.0)
    if frame:
        for s in (-1,1): m+=box(mat,.045,h+.06,.05,.008).move(s*(w/2+.01),-.03,0)
        for y in (-.03,h-.01): m+=box(mat,w+.06,.045,.05,.008).move(0,y,0)
        for s in (-1,1):
            for y in (.03,h*.5,h-.03): m+=studz(mat,s*(w/2+.01),y,.025,.014,.01)
    return m+card('algae_hang',.3,.4).move(R.uniform(-.2,.2)*w,.12*h-.1,.03)
# ------------------------------------------------------------------ bridge
def bridge_stone(span=4.4,w=1.5,rise=.9,curve=0.0,seed=0,mat=TRIM):
    """HERO. hump-backed bridge along z, no parapet, deck ends at y=0. curve = sideways bow (+x) at mid span. Use col='mesh'"""
    R=rng(seed+2); m=Mesh(); H=span/2
    def dk(z): t=np.clip(np.abs(z)/H,0,1); return rise*(.6*.5*(1+np.cos(pi*t))+.4*(1-t*t))
    def cx(z): return curve*np.cos(np.clip(z/H,-1,1)*pi/2)
    ro=H*.82; ysp=-1.05; cr=rise-.42; ry=cr-ysp                      # intrados half-ellipse
    n=15; e=np.linspace(180,0,n+1); e[1:-1]+=R.uniform(-1,1,n-1); th=.27; wo=w-.10
    for i in range(n):                                                # barrel: each ring split in 3 across the width
        cut=[-wo/2-.05,-wo*.18+R.uniform(-.09,.09),wo*.2+R.uniform(-.09,.09),wo/2+.05]
        for k in range(3):
            W=cut[k+1]-cut[k]; q=block(mat,1,th*(1.0 if k==1 else R.uniform(.95,1.1)),W-.006,.02,seed+i*3+k,.006,chip=.02 if k!=1 else 0,seg=1)
            def fn(v,a0=e[i],a1=e[i+1],k=k,x0=(cut[k]+cut[k+1])/2): a=np.radians((a0+a1)/2+v[:,0]*(a1-a0)*.982); z=-(ro+v[:,1])*np.cos(a); y=ysp+(ry+v[:,1])*np.sin(a); return np.stack([v[:,2]+x0+cx(z),y,z],1)
            g=q.map(fn); v,f,_=g.parts[mat]; T=v[f]-v.mean(0); m+=g if np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()>0 else g.flip()
    # spandrel courses between ring and deck, both sides
    for s in (-1,1):
        zs=np.linspace(-H,H,17); t=tile('stone_wall'); V=[];U=[]
        for z in np.linspace(-H,H,33):
            u=abs(z)/(ro+th*.6); lo=ysp+(ry+th*.6)*math.sqrt(1-u*u) if u<1 else ysp-.55; hi=float(dk(np.array([z]))[0])-.06
            for k in range(4): y=lo+(hi-lo)*k/3; V.append((s*(w/2-.075)+cx(z)+s*.012*noise3(np.array([[z*2.2,y*2.2,s*5.]]))[0],y,z)); U.append((z/t,y/t))
        F=[]
        for i in range(32):
            for k in range(3): a=i*4+k; F+=[[a,a+4,a+5],[a,a+5,a+1]] if s<0 else [[a,a+5,a+4],[a,a+1,a+5]]
        T=np.array(V)[np.array(F)]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,0].sum(); F=np.array(F); m.add('stone_wall',V,F if nn*s>0 else F[:,::-1],U)
    for s in (-1,1):                                                 # end walls, normally buried in the bank
        t=tile('stone_wall'); q=quad('stone_wall',(-w/2+.075,-1.6,H),(w/2-.075,-1.6,H),(w/2-.075,-.05,H),(-w/2+.075,-.05,H),2,2); m+=(q if s>0 else q.rot(0,180,0)).move(cx(H*s),0,0)
    # paving: rows of slabs following the deck, outer edges broken
    z=-H; j=0
    while z<H-.02:
        l=R.uniform(.24,.36); l=H-z if H-z-l<.18 else l; cuts=np.array([-w/2,-w*.18,w*.17,w/2])+np.append(np.append(0,R.uniform(-.11,.11,2)),0); 
        for k in range(3):
            a,b=cuts[k],cuts[k+1]
            if k==0: a+=R.choice([0,.02,.05,.16],p=[.4,.3,.2,.1])
            if k==2: b-=R.choice([0,.02,.05,.16],p=[.4,.3,.2,.1])
            q=block('stone_floor',b-a-.008,.10,l-.008,.016,seed+j*3+k,.004,seg=2,chip=.04 if (k!=1 and R.random()<.5) else 0).move((a+b)/2,-.095+R.uniform(-.007,.007),z+l/2); m+=q.map(lambda v:np.stack([v[:,0]+cx(v[:,2]),v[:,1]+dk(v[:,2]),v[:,2]],1))
        z+=l;j+=1
    t=tile('soil_black'); q=grid('soil_black',w-.16,span,2,22); m+=q.map(lambda v:np.stack([v[:,0]+cx(v[:,2]),dk(v[:,2])-.028,v[:,2]],1))
    # moss + weeds
    for i in range(13):
        z=R.uniform(-H*.95,H*.95); s=R.choice([-1,1]); l=moss_lump(R.uniform(.25,.6),R.uniform(.3,.7),R.uniform(.025,.045),i,n=6).move(s*(w/2-R.uniform(.05,.22)),0,z); m+=l.map(lambda v:np.stack([np.clip(v[:,0],-w/2-.02,w/2+.02)+cx(v[:,2]),v[:,1]+dk(v[:,2])+.002,v[:,2]],1))
    for i in range(12):
        z=-H*.88+i*H*1.76/11+R.uniform(-.1,.1); s=1 if i%2 else -1; h=R.uniform(.35,.8); c=card(['moss_hang','algae_hang','ivy_green','roots_hang_2'][i%4],R.uniform(.35,.6),h).move(0,-h,0).rot(-4,s*90,0); y=float(dk(np.array([z]))[0]); m+=c.move(s*(w/2+.012)+float(cx(z)),y+.0,z)
    for s in (-1,1):
        u=np.linspace(0,1,2)
        for i in range(3): z0=R.uniform(-1.5,1.1); m+=patch('decal_moss',1,1,lambda U,V,s=s,z0=z0:np.stack([s*(w/2-.050)+cx(z0+U*.8),dk(z0+U*.8)-.75+V*.72,z0+(U if s<0 else 1-U)*.8],1),3,3)
    return m
