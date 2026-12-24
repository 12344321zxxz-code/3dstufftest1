"""wizard: teleport rotunda, the tiny people, the hunter, serpent arch, north passage, treasure and pit.
Violet magic and red-gold candlelight in the brick rotunda, sickly green for the jars, silver blue for the hunter."""
from holelib import *; from holelib.world import *
FIRE=(1,.55,.22); VIO=(.62,.30,1.0); SICK=(.66,1.0,.26); SILV=(.50,.68,1.0); TEAL=(.25,.95,.70); COLD=(.30,.72,.95); GOLD=(1,.72,.28)
from zones._crit import retile, calm_moss, unstretch
def follow_rib(x0,q0,x1,q1,area,w=.24,t=.13,mat='brick_old',n=18,y0=.2,seed=0):
    """brick rib that runs up a wall and over the vault along the plan line from the wall (x0,q0) to (x1,q1)"""
    import props.roots as RT
    d=np.array([x1-x0,q1-q0]); L=np.linalg.norm(d); d/=L; e=np.array([-d[1],d[0]]); c=np.array([x1,.95,q1]); A_=np.radians(np.linspace(-32,88,n)); D=np.stack([-d[0]*np.cos(A_),np.sin(A_),-d[1]*np.cos(A_)],1)
    h,p,nn,_=RT.rays(np.repeat(c[None],n,0),D); h&=nn[:,1]<.5; p=p[h]; D=D[h]; p=np.vstack([p[:1]*[1,0,1],p]); D=np.vstack([D[:1],D]); D[0,1]=0
    N=-D; rings=[]
    for q,m_ in zip(p,N): E=np.array([e[0],0,e[1]]); rings.append([q-E*w/2-m_*.05,q-E*w/2+m_*t,q+E*w/2+m_*t,q+E*w/2-m_*.05])
    R=np.array(rings); s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])/tile(mat); M=Mesh(); us=np.array([0,t+.05,t+.05+w,2*t+.1+w])/tile(mat)
    for j in range(3):
        for i in range(len(R)-1):
            V=[R[i,j],R[i,j+1],R[i+1,j+1],R[i+1,j]]; n_=np.cross(V[1]-V[0],V[2]-V[0]); f=[[0,1,2],[0,2,3]]
            if n_@N[i]<0 if j==1 else (n_@(np.array([e[0],0,e[1]])*(-1 if j==0 else 1)))<0: f=[[0,2,1],[0,3,2]]
            M.add(mat,V,f,[[us[j],s_[i]],[us[j+1],s_[i]],[us[j+1],s_[i+1]],[us[j],s_[i+1]]])
    return M
def folded_rug(R=1.95,s0=.62,seed=0):
    """round rug whose front edge (+z) is folded back over itself, dull backing showing. centre at origin"""
    g=np.random.default_rng(seed); N=30; m=Mesh(); un=np.linspace(-1,1,N+1); bump=lambda x,z:.026+.016*np.clip(noise3(np.stack([x*1.5+3,x*0,z*1.5],1)),0,1)+.020*np.exp(-((x*.8+z*.6+.5)/.06)**2)*np.exp(-((x*.6-z*.8)/.8)**2)
    def sheet_(ss,fn,mat,flip,uvf):
        V=[];U=[]
        for s in ss: c=math.sqrt(max(1e-6,R*R-s*s)); x=un*c; V.append(fn(x,np.full(N+1,s))); U.append(uvf(x,np.full(N+1,s)))
        V=np.vstack(V);U=np.vstack(U);F=[]
        for j in range(len(ss)-1):
            for i in range(N): k=j*(N+1)+i; F+=[[k,k+N+1,k+N+2],[k,k+N+2,k+1]]
        F=np.array(F); m.add(mat,V,F[:,::-1] if flip else F,U)
    pic=lambda x,z:np.stack([.5+x/(2*R)*.985,.5-z/(2*R)*.985],1)
    sheet_(np.linspace(-R*.999,s0,26),lambda x,z:np.stack([x,bump(x,z)+.03*np.clip((z-s0+.12)/.12,0,1)**2,z],1),'rug_circle',False,pic)
    def fl(x,z):                                   # roll over at s0, then lie back, slightly lifted and wavy at the free edge
        t=z-s0; r0=.035; a=np.minimum(t/r0,math.pi); q=np.clip(t-math.pi*r0,0,None); e=q/(R-s0); return np.stack([x*(1+.02*e),.028+r0*(1-np.cos(a))+bump(x,s0-q)*.6+e**2*(.05+.035*np.sin(x*5+1)),s0+r0*np.sin(a)-q],1)
    ss=np.concatenate([s0+np.linspace(0,.11,7),np.linspace(s0+.17,R*.995,12)]); sheet_(ss,fl,'cloth_sack',True,lambda x,z:np.stack([x,z],1)/tile('cloth_sack')*.8); return m
def floor_candelabrum(h=1.38,arms=4,seed=0,mat='iron_cast'):
    """standing iron candle tree. returns mesh, wick tips"""
    from props._kit import candle as cn,torus
    m=lathe(mat,[(0,.0),(.03,.0),(.028,.05),(.014,.09),(.012,h*.45),(.024,h*.47),(.024,h*.50),(.012,h*.52),(.011,h*.92),(.02,h*.94),(.045,h),(.047,h+.012),(0,h+.008)],8); tips=[]; g=np.random.default_rng(seed)
    for i in range(3): a=i*2.094+.3; c,s=math.cos(a),math.sin(a); m+=tube(mat,spline([(c*.01,.13,s*.01),(c*.11,.12,s*.11),(c*.19,.02,s*.19),(c*.23,.012,s*.23)],7),[.012,.012,.011,.010,.010,.011,.014],6)
    for i in range(arms):
        a=i*2*math.pi/arms+.5; c,s=math.cos(a),math.sin(a); r_=.20; y=h*.84; m+=tube(mat,spline([(c*.01,y-.10,s*.01),(c*.10,y-.15,s*.10),(c*r_,y-.06,s*r_),(c*r_,y+.01,s*r_)],8),.0075,5)+lathe(mat,[(0,0),(.012,.0),(.038,.012),(.040,.020),(0,.014)],9).move(c*r_,y+.01,s*r_)
        if g.random()<.85: q=g.uniform(.03,.13); m+=cn(q,.016,seed*9+i,'wax_white').move(c*r_,y+.022,s*r_); tips.append((c*r_,y+.022+q,s*r_))
    q=.13; m+=cn(q,.019,seed+50,'wax_white').move(0,h+.008,0); tips.append((0,h+.008+q,0)); return m,tips
def lectern():
    from props._kit import beam as bm,block
    m=block('wood_dark',.42,.06,.34,.012,1)+bm('wood_dark',(0,.05,0),(0,1.0,0),.075,.075,.012,2); m+=block('wood_fancy',.52,.028,.40,.008,3).rot(28,0,0).move(0,1.02,.02)+block('wood_fancy',.52,.035,.02,.006,4).move(0,.965,.215)
    for s in(-1,1): m+=bm('wood_dark',(s*.17,.06,0),(s*.02,.36,0),.04,.03,.006,5)
    return m
def magnifier():
    from props._kit import torus
    return torus('brass',.052,.0055,18,6,'y').move(0,.008,0)+cyl('glass_clear',.050,.004,18).move(0,.006,0)+tube('wood_dark',[(0,.009,.056),(0,.010,.10),(0,.011,.17)],[.006,.010,.009],7)
def web3d(w=1.4,h=1.1,seed=0,n=13,rings=9,r=.0028):
    """real orb web of thin threads in the xy plane, centre of the box at the origin"""
    g=np.random.default_rng(seed); c=np.array([g.uniform(-.12,.12)*w,g.uniform(-.05,.12)*h,0]); m=Mesh(); E=[]
    for i in range(n):
        a=2*math.pi*(i+g.uniform(-.28,.28))/n; d=np.array([math.cos(a),math.sin(a),0]); L=min((w/2-c[0]*np.sign(d[0]))/max(abs(d[0]),1e-3),(h/2-c[1]*np.sign(d[1]))/max(abs(d[1]),1e-3)); e=c+d*L+[0,0,g.uniform(-.06,.06)]; E.append(e); m+=tube('wax_white',[c,(c+e)/2+[0,-.012,.01],e],r,3,cap=False)
    for k in range(rings):
        t=.10+.80*((k+1)/rings)**1.15
        for i in range(n):
            if g.random()<.10+.02*k: continue
            a,b=c+(E[i]-c)*(t+.012*i/n),c+(E[(i+1)%n]-c)*(t+.012*(i+1)/n); m+=tube('wax_white',[a,(a+b)/2*.985+c*.015+[0,-.012,0],b],r*.7,3,cap=False)
    return m
def silk_bundle(L=.7,r=.13,seed=0):
    """something wrapped in silk, hangs from the origin"""
    m=lathe('cloth_linen',[(0,-L),(r*.45,-L*.98),(r*.9,-L*.82),(r,-L*.62),(r*.72,-L*.42),(r*.80,-L*.30),(r*.4,-L*.14),(.012,-L*.05),(.006,0)],11).jitter(.022,9,seed); g=np.random.default_rng(seed)
    for i in range(9): y=-L*g.uniform(.15,.95); q=r*1.02*(.55+.45*math.sin(min(1,abs(y)/L*1.1)*3.0)); t=g.uniform(-.5,.5); m+=tube('wax_white',[(math.cos(a)*q,y+t*q*math.cos(a+i),math.sin(a)*q) for a in np.linspace(0,6.28,11)],.0035,3,cap=False)
    for i in range(3): a=i*2.1; m+=tube('wax_white',[(0,-L*.1,0),(math.cos(a)*.10,.06,math.sin(a)*.10)],.0025,3)
    return m
def build(z):
    from zones._rw import Kit,heapmesh,sin,cos
    import props.roots as RT, props.plants as PL, props.statues as ST, props.arch as A, props.rocks as RK, props.dungeon as D, props.books_light as BL, props.trogs as TG, props.furniture as F, props.loot as LO, props.bones as BN
    from props._kit import block,splint,torus
    k=Kit(z,5); r=k.r; pt=lambda px,py,y=1.:np.array([P(px,py)[0],y,P(px,py)[1]]); dv=lambda yw,p=0:np.array([sin(yw)*cos(p),sin(p),cos(yw)*cos(p)])
    def dframe(did,style='stone',seed=0,a=None,d=None):
        Dd=DOORS[did]; x0,q0,x1,q1=Dd['W'].bounds; ax=Dd['axis']=='x'; w=(q1-q0) if ax else (x1-x0); t=(x1-x0) if ax else (q1-q0); z.put(A.door_frame(w,Dd['h'],d or t,style,seed),(x0+x1)/2,0,(q0+q1)/2,90 if ax else 0,area=a)
    def skirt(a,h=.22,every=2.0,skip=0.,mat=None,minl=.5):
        for i,w in enumerate(z.walls(a,minl)):
            L=w['len']; n=max(1,round(L/every)); t=(w['p1']-w['p0'])/L
            for j in range(n):
                if r.random()<skip: continue
                c=w['p0']+t*L*(j+.5)/n; z.put(A.plinth_course(L/n-.01,h+.03*((i+j)%2),.075,**(dict(mat=mat) if mat else {}),seed=i*7+j),c[0],None,c[1],w['yaw'],area=a)
    def web(x,y,q,yaw,s=.8,a=None): z.put(card('cobweb_corner',s,s),x+sin(yaw)*.2,y-s,q+cos(yaw)*.2,yaw,area=a)
    # ================================================================ a11  the rotunda with the rug
    a='a11'; cx,cq=P(247.5,760); H=3.05
    for i,yw in enumerate((27,63,117,153,207,243,297,333)):
        X,Y,Q,_=z.on_wall(cx,cq,yw,.9,0); z.put(follow_rib(X,Q,cx,cq,a,.26,.14,seed=i),0,0,0,area=a); z.put(A.pillar(1.72,'engaged',.17,'brick_old',i),X,0,Q,yw+180,area=a); z.solid(X-sin(yw)*.12,0,Q-cos(yw)*.12,.5,1.75,.34,yw)
    z.put(A.roof_boss(.30,'statue_stone',3,'flower').scale(1.25),cx,z.ceil(cx,cq)+.02,cq,0,area=a); skirt(a,.20,1.1,.12)
    z.put(RT.root_hang(.8,3,10,spread=.42),cx+1.3,z.ceil(cx+1.3,cq+.9)+.02,cq+.9,0,area=a); z.put(RT.root_hang(.75,8,7,spread=.30),cx-1.2,z.ceil(cx-1.2,cq-1.1)+.02,cq-1.1,60,area=a)
    RT.roots_on_walls(z,a,30,3,(.02,.075),length=(1.0,3.4)); RT.moss_patches(z,a,9,3,False,(.12,.34)); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','roots_hang_3'],20,(.25,.6),'wall',4,.4,ymin=1.4)
    rz=cq; rug=folded_rug(1.95,1.02); FD=26; z.put(rug,cx,0,rz,FD,area=a)
    z.put(decal('runes_circle',3.72,3.72,.007),cx,0,rz,0,area=a); z.trigger('teleport',p=[cx,0,rz],r=1.72,to='a33',to_p=[P(1700,1225)[0],.1,P(1700,1225)[1]],yaw=270,delay=.35)
    fo=np.array([cx+1.52*sin(FD),rz+1.52*cos(FD)]); fe=np.array([cos(FD),-sin(FD)])
    for e_,pw in((-.62,1.3),(0,1.9),(.62,1.3)): z.light(fo[0]+fe[0]*e_,.24,fo[1]+fe[1]*e_,VIO,pw,.12,'A',.0,4.5,'runes',glow=False)
    CH=2.05; wheel=torus('iron_cast',.52,.020,20,6,'y')+torus('iron_cast',.10,.014,10,5,'y')                                  # candle wheel over the rug
    for i in range(6):
        t=i*math.pi/3; c,q_=math.cos(t),math.sin(t); wheel+=tube('iron_cast',[(c*.10,0,q_*.10),(c*.52,0,q_*.52)],.011,5)+lathe('iron_cast',[(0,.012),(.030,.014),(.040,.030),(0,.022)],8).move(c*.52,0,q_*.52)
        if i!=4: h_=.05+.05*((i*5)%3)/2; k.candle(cx+c*.52,CH+.024,cq+q_*.52,h_,.019,i+30,'wax_white',i in(0,2,3,5),0,a)
    for i in range(3): t=i*2.094+.5; wheel+=tube('iron_chain',[(math.cos(t)*.52,.01,math.sin(t)*.52),(math.cos(t)*.05,.62,math.sin(t)*.05)],.008,4)
    wheel+=tube('iron_chain',[(0,.60,0),(0,1.0,0)],.012,5); z.put(wheel,cx,CH,cq,0,area=a); z.light(cx,CH-.10,cq,FIRE,4.6,.30,'F',.5,7,'candle wheel'); z.light(cx,CH+.34,cq,FIRE,1.2,.2,'F',0,5,'candle wheel',glow=False)
    z.fx('motes',fo[0],.9,fo[1],(2.6,1.7,1.4),(.75,.4,1),2.0); z.fx('mist',fo[0],.10,fo[1],(3,.25,2),(.5,.25,1),.7); z.fx('dust',cx,1.7,cq,(6,2.4,6),(1,.75,.5),1.0); z.sound('moss_hum',cx,.2,rz+1.2,.8,2.0)
    for i,(an,lit) in enumerate(((18,1),(62,0),(108,1),(160,1),(205,1),(252,1),(292,0),(340,1))):       # the old ring of candle trees
        x,q=cx+3.02*sin(an),cq+3.02*cos(an); m,tips=floor_candelabrum(1.30+.10*(i%3),4,i); tl=0
        if i==6: z.put(m.rot(0,0,84),x+.45,.21,q-.15,60,area=a); z.solid(x,0,q,1.0,.25,.35,60,'metal'); continue
        z.put(m,x,0,q,an+i*40,area=a); z.cyls.append(dict(c=np.array([x,.7,q]),r=.15,hh=.7,q=[0,0,0,1],surface='metal')); k.flat('decal_wax',x,q,.7,.7,i*50,a=a)
        if lit:
            R_=rotmat(0,an+i*40,0)
            for t in tips[-3:]: t=R_@np.array(t); k.flame(x+t[0],t[1]-.004,q+t[2])
            z.light(x-.0,1.58+.05*(i%3),q,FIRE,2.0+.5*(i%2),.08,'F',.30,6,'candles')
    # leftovers of the wizard: west side study corner, north-west robe, south-east chest of books
    x,q=cx-2.75,cq+1.75; z.put(lectern().rot(0,0,90),x+.35,.20,q-.05,-48,area=a); z.solid(x+.1,0,q,1.1,.34,.4,-48,'wood')
    k.set([('book_open',x+.75,None,q+.42,30),('book_c',x+.05,None,q+.62,80),('book_a',x+.42,None,q+.80,200),('book_e',x+.40,.055,q+.78,150),('scroll',x+.95,None,q+.10,60),('parchment',x+.62,None,q-.55,10),('parchment',x+1.05,None,q+.60,80),('inkpot',x+.80,None,q+.72,0,0,84),('quill',x+.98,None,q+.80,20),('hourglass',x-.12,None,q-.45,0,0,86),('star_brass',x+.18,None,q+.98,0),('candle_stub',x+1.1,None,q+.34,0)],a)
    X,Y,Q,yw=z.on_wall(cx,cq,228,1.62,0); 
    z.put(F.hooks_rail(.72,4,2),X,1.62,Q,yw,area=a); fx_,fz_=X+sin(yw)*.07,Q+cos(yw)*.07; z.put(F.coat_hanging('cloth_purple_felt',2,1.35),fx_-cos(yw)*.12,1.665,fz_+sin(yw)*.12,yw,area=a); z.prop('hat_felt_purple',X+sin(yw)*.30+cos(yw)*.42,None,Q+cos(yw)*.30-sin(yw)*.42,30,area=a); z.put(tube('bark_pale',spline([(0,0,.0),(.02,.6,.02),(-.02,1.2,-.02),(.0,1.55,.0),(.06,1.66,.0),(.10,1.58,0),(.05,1.52,0)],15),[.016]*9+[.018,.02,.018,.015,.012,.008],7)+sphere('crystal_blue',.032,10,8).move(.045,1.56,0),X+sin(yw)*.22+cos(yw)*.46,0,Q+cos(yw)*.22-sin(yw)*.46,yw,-7,0,area=a)
    X,Y,Q,yw=z.on_wall(cx,cq,134,1.0,0); u=np.array([sin(yw),cos(yw)]); w_=np.array([cos(yw),-sin(yw)]); c=np.array([X,Q])+u*.42      # chest, books, globe
    z.put(LO.chest(True,False,.78,.46,.36,4,None),c[0],0,c[1],yw,area=a); z.solid(c[0],0,c[1],.8,.42,.48,yw,'wood'); z.put(BL.book_pile(7,3),*(c+w_*.72)[[0]],0,(c+w_*.72)[1],yw,area=a); z.solid(*(c+w_*.72)[[0]],0,(c+w_*.72)[1],.26,.28,.2,yw,'wood')
    k.set([('globe_small',*(c+w_*.70)[[0]],.29,(c+w_*.70)[1],20),('scroll',*(c+u*.05)[[0]],.20,(c+u*.05)[1],yw),('book_b',*(c-w_*.62+u*.1)[[0]],None,(c-w_*.62+u*.1)[1],40),('bottle_flask',*(c-w_*.78)[[0]],None,(c-w_*.78)[1],0),('scroll',*(c+u*.55)[[0]],None,(c+u*.55)[1],100),('monkey_brass',*(c-w_*.95+u*.2)[[0]],None,(c-w_*.95+u*.2)[1],yw)],a)
    X,Y,Q,yw=z.on_wall(cx,cq,45,1.0,0); u=np.array([sin(yw),cos(yw)]); w_=np.array([cos(yw),-sin(yw)]); c=np.array([X,Q])+u*.20      # what is left of the library, south-east
    z.put(F.bookshelf_plain(.95,1.75,True,6),c[0],0,c[1],yw,0,-3,area=a); z.solid(c[0],0,c[1],1.0,1.7,.30,yw,'wood'); z.put(BL.book_pile(6,8),*(c+w_*.70+u*.05)[[0]],0,(c+w_*.70+u*.05)[1],yw+30,area=a); z.put(BL.book_pile(4,5),*(c-w_*.66+u*.12)[[0]],0,(c-w_*.66+u*.12)[1],yw,area=a)
    k.set([(n,*(c+w_*dx+u*dd)[[0]],None,(c+w_*dx+u*dd)[1],yy) for n,dx,dd,yy in (('book_a',-.25,.42,20),('book_f',.12,.48,140),('book_open',.42,.62,200),('book_d',-.52,.62,70),('parchment',.05,.80,30),('toy_blocks',.80,.38,0),('oil_lamp',-.78,.40,0),('scroll',-.10,.66,100))],a)
    X,Y,Q,yw=z.on_wall(cx,cq,315,1.65,0); z.put(quad('rune_strip',(-.95,-.12,.02),(.95,-.12,.02),(.95,.12,.02),(-.95,.12,.02),4,1,uv='fit').map(lambda v:v+np.stack([v[:,0]*0,v[:,0]*0,.16*(v[:,0]/.95)**2],1)),X+sin(yw)*.02,1.62,Q+cos(yw)*.02,yw,area=a); z.light(X+sin(yw)*.4,1.6,Q+cos(yw)*.4,VIO,.7,.15,'A',0,3,'runes',glow=False)
    for i,(an,s_) in enumerate(((83,.9),(322,1.0),(150,.7),(222,.8))): X,Y,Q,yw=z.on_wall(cx,cq,an,1.3,0); k.opt(z.put,A.brick_patch(.7*s_,.55*s_,seed=i),X,.75+.35*(i%2),Q,yw,area=a)
    for i,(an,d_,s_) in enumerate(((342,3.2,.42),(98,3.15,.34),(262,3.2,.38))): x,q=cx+d_*sin(an),cq+d_*cos(an); (k.clear(x,q) and z.put(A.rubble_pile(s_,i+2,'brick_old',h=.22),x,0,q,i*50,area=a)); k.heap(('brick_loose','rock_small_b','brick_loose'),x,q,.65,5,70+i,a)
    k.paths=[[(cx,cq+3.9),(cx-2.35,cq+1.1),(cx-2.4,cq),(cx-2.35,cq-1.1),(cx,cq-3.9)],[(cx,cq+3.9),(cx+2.35,cq+1.1),(cx+2.4,cq-1),(cx,cq-3.9)],[(cx+2.4,cq),(cx+3.9,cq)],[(cx-2.4,cq),(cx-3.9,cq)]]
    k.heap(('candle_stub','book_d','rock_small_b','root_piece','parchment','brick_loose','candle_red','coin_silver'),cx,cq,3.5,24,75,a); k.heap(('coin_copper','candle_stub'),cx-1,cq-2.3,.7,4,76,a)
    for i,(an,d_,s_,m) in enumerate(((180,2.6,1.1,'decal_crack_1'),(140,2.7,1.0,'decal_dust'),(40,2.6,1.2,'decal_dust'),(230,2.8,1.1,'decal_water_stain'),(0,2.9,1.0,'decal_soot'),(300,2.5,1.0,'decal_crack_2'),(90,2.7,.9,'decal_scratches'))): k.flat(m,cx+d_*sin(an),cq+d_*cos(an),s_,s_,an,a=a)
    for i,an in enumerate((78,232,318)): k.flat('chalk_arrow',cx+2.45*sin(an),cq+2.45*cos(an),.62,.31,an+90,a=a)
    for i,an in enumerate((20,100,160,200,290,340)): X,Y,Q,yw=z.on_wall(cx,cq,an,2.0,0); k.drape(('decal_water_stain','decal_moss','decal_crack_3','decal_soot')[i%4],cx,1.5+.2*(i%3),cq,an,.8,1.3,0,a)
    for an in (45,225,315): X,Y,Q,yw=z.on_wall(cx,cq,an,2.0,0); web(X,2.35,Q,yw,.8,a)
    dframe('d11_12','stone',2,a); z.put(A.arch_portal(1.24,2.12,.34,'brick',5,fill=None),P(330,762)[0]+.05,0,P(330,762.5)[1],90,area=a); z.put(A.arch_portal(1.26,2.10,.34,'brick',6),P(247,684)[0],0,P(247,684)[1]-.05,0,area=a)
    z.mood(a,(.030,.020,.040),3,19,'amb_wizard',.55); z.sound('candle_flutter',cx+2.5,1.4,cq,.4,1.5); z.sound('wind_tunnel_far',cx,1.2,cq-3.6,.4,2.5)
    # ================================================================ a12  tiny people
    a='a12'; tx,tq=P(119,768); H=3.05; ty=.60; WX=P(100.5,0)[0]
    tb=F.table(.95,1.85,ty,'fancy',3); z.put(tb,tx,0,tq,0,col='box',area=a,surface='wood'); skirt(a,.22,1.2)
    # glowing fungus tank behind the jars: the light that makes them readable
    n1=A.wall_niche(.95,.85,.24,'statue_stone',2,'moss'); X,Y,Q,yw=z.on_wall(tx,tq,-90,1.2,0); z.put(n1,X,.72,Q,yw,area=a); z.put(PL.mushroom_cluster(4,'glow',12,1.2,.24).scale(1.1,1.2,.55),X+.10,.79,Q-.18,0,area=a); z.put(PL.mushroom_cluster(9,'glow',9,1.0,.2).scale(1.1,1.2,.55),X+.10,.79,Q+.24,0,area=a)
    for i,(dy,dq,s_) in enumerate(((.42,-.10,.17),(.22,.27,.12),(.62,.14,.10),(.18,-.33,.11),(.50,-.34,.07))): z.put(PL.patch_free('moss_glow',s_,.05,i).rot(90,0,0),X+.012,.78+dy,Q+dq,90,area=a)
    z.light(X+.34,1.06,Q-.34,SICK,1.5,.10,'A',.0,5,'fungus',glow=False); z.light(X+.34,1.06,Q+.36,SICK,1.5,.10,'A',.0,5,'fungus',glow=False); z.light(tx+.9,2.35,tq+1.0,(.35,.55,1),1.4,.2,'A',0,5,'cold',glow=False)
    z.put(block('wood_dark',.22,.12,1.45,.01,4),tx-.30,ty,tq,0,area=a); z.solid(tx-.30,ty,tq,.22,.12,1.45,0,'wood')                 # little riser for the back row
    n=0
    for row,(dx,y,cnt) in enumerate(((-.30,ty+.12,9),(-.13,ty,8),(.03,ty,7),(.20,ty,5))):
        for i in range(cnt):
            dq=(i-(cnt-1)/2)*.165+r.uniform(-.018,.018)
            if row==2 and abs(dq)<.12 or row==3 and dq>.15: continue
            z.prop('jar_tinyperson' if (i+row)%6 else ('jar_empty','jar_teeth')[row%2],tx+dx+r.uniform(-.015,.015),y,tq+dq,r.uniform(60,120),area=a); n+=1
    k.set([('bottle_green',tx+.06,ty,tq+.01,20),('scroll',tx+.24,ty,tq+.62,70),('book_open',tx+.22,ty,tq+.32,90),('candle_stub',tx+.34,ty,tq+.80,0),('jar_empty',tx+.36,ty,tq-.78,40,0,87)],a); z.put(magnifier(),tx+.36,ty+.002,tq+.10,70,area=a); z.trigger('sign',p=[tx,ty+.15,tq-.35],r=.4,text='Dozens of jars. In each, a person one inch tall')
    k.candle(tx+.36,ty,tq-.42,.10,.018,3,'wax_red',True,5.5,a,4); z.light(tx+.62,1.55,tq-.05,(1,.80,.52),1.6,.18,'A',0,3.5,'fungus spill',glow=False)                                                               # warm accent
    ch=F.chair_plain(4,.16); 
    for i,(dx,dq,yw) in enumerate(((.30,-.62,200),(.38,-.56,250))): z.put(ch,tx+dx,ty,tq+dq,yw,area=a)
    z.put(F.stool('3-leg',3,.45).scale(.17),tx+.27,ty,tq-.54,0,area=a); z.put(F.bed_double(1.5,2.0,'fancy',2).scale(.085),tx+.36,ty,tq-.25,100,area=a)
    for i,(yf,dx) in enumerate(((180,.65),(0,.65))):                    # shelves with more of them, north and south
        X,Y,Q,yw=z.on_wall(tx+dx,tq,yf,1.2,0); z.put(F.shelf_wall(.92,2,i+3),X,.92,Q,yw,area=a); e=np.array([cos(yw),-sin(yw)]); f=np.array([sin(yw),cos(yw)])
        for s_ in range(2):
            for j in range(6):
                if r.random()<.36: continue
                c=np.array([X,Q])+e*((j-2.5)*.145)+f*.115; z.prop(('jar_tinyperson','jar_hair','jar_tinyperson','jar_insects','jar_empty','jar_tinyperson')[(j+i*2+s_*3)%6],c[0],.92+.20+.34*s_,c[1],r.uniform(0,360),area=a)
        web(X-.5,2.7,Q,yw,.7,a)
    k.paths=[[P(160,762),(tx+.95,tq),(tx+.95,tq-1.6)],[(tx+.95,tq),(tx+.95,tq+1.6)]]
    z.prop('bu_stool',tx+.80,None,tq+.95,30,area=a); k.set([('jar_empty',tx+.55,None,tq-1.35,20,0,87),('book_b',tx+.80,.46,tq+.95,30),('bucket_wood',tx+.1,None,tq+1.62,0),('basket_empty',tx-.1,None,tq-1.62,0),('scroll',tx+.95,None,tq-1.15,20)],a)
    for i in range(10): t=r.uniform(0,6.28); d_=r.uniform(.05,.3); s_=r.uniform(.012,.035); z.put(Mesh().add('glass_clear',[[0,.004,0],[s_,.006,s_*.3],[s_*.4,.010,s_]],[[0,2,1]],[[0,0],[.1,0],[.05,.1]]),tx+.72+d_*math.cos(t),0,tq-1.3+d_*math.sin(t),r.uniform(0,360),area=a)
    k.heap(('rock_small_b','candle_stub','parchment','bone_vertebra','coin_copper'),tx+.6,tq,1.7,14,80,a); k.flat('decal_dust',tx+.85,tq+.3,1.4,1.6,20,a=a); k.flat('decal_slime',tx+.7,tq-1.3,.8,.8,0,a=a); k.flat('decal_scratches',tx+1.0,tq-.2,.9,.9,60,a=a)
    for i,(yf,h) in enumerate(((150,1.9),(30,2.0),(-60,2.0),(-125,2.0))): k.drape(('decal_water_stain','decal_crack_1','decal_moss','decal_crack_2')[i],tx,h,tq,yf,.9,1.2,0,a)
    z.fx('motes',tx,1.2,tq,(1.2,1.2,2.2),(.6,1,.3),1.2); z.fx('dust',tx+.8,1.5,tq,(2.4,2.2,4),(.8,1,.6),.9); z.sound('jars_ring',tx,.9,tq,.8,1.4); z.mood(a,(.030,.044,.016),2,10,'amb_wizard',.4)
    # ================================================================ c13w + a13  passage and the hunter
    a='c13w'; mq=P(0,762.5)[1]; x0,x1=P(330,0)[0],P(392,0)[0]; skirt(a,.24,1.5)
    z.put(A.rib(1.47,3.05,'flat',seed=3),(x0+x1)/2,0,mq,90,area=a); z.put(A.arch_portal(1.12,2.45,.36,'stone',4,fill=(1.52,3.07)),x1+.02,0,mq,90,area=a); 
    k.wall('decal_water_stain',(x0+x1)/2+.7,mq,0,1.8,.9,1.6,a=a); k.wall('decal_crack_1',(x0+x1)/2-.8,mq,180,1.5,1.2,1.2,a=a); k.wall('chalk_arrow',(x0+x1)/2+.6,mq,180,1.35,.6,.3,a=a); k.flat('decal_puddle',(x0+x1)/2+.4,mq+.2,1.0,.8,30,a=a)
    k.set([('torch_dead',x0+.7,None,mq-.55,15),('arrow',x1-.7,None,mq+.5,160),('arrow',x1-.45,None,mq-.52,200),('book_d',x0+.4,None,mq+.58,40),('rock_small_b',x0+1.6,None,mq+.6,0),('rock_small_a',x0+2.3,None,mq-.6,0)],a); z.mood(a,(.022,.026,.040),2.5,16,'amb_wizard',.5)
    a='a13'; X0,Q0=P(392,712); X1,Q1=P(458,810); H=3.05; mx=(X0+X1)/2; skirt(a,.26,1.6)
    px_,pq=mx+.02,1.02; z.put(block('statue_stone',2.12,.17,1.62,.03,2,.006,3)+block('statue_stone',1.90,.16,1.42,.03,3,.005,3).move(0,.165,0),px_,0,pq,0,area=a); z.solid(px_,0,pq,2.12,.33,1.62)
    z.put(ST.hunter_statue().uvscale(.2),px_+.42,.31,pq-.02,-72,area=a); z.put(ST.hound_statue(0).uvscale(.2),px_-.42,.31,pq-.44,-104,area=a); z.put(ST.hound_statue(2).uvscale(.2),px_-.38,.31,pq+.42,-74,area=a); z.solid(px_,.33,pq,1.8,1.6,1.2)
    for yf,s_ in((180,0),(0,1)):                                       # the two mirrors
        X,Y,Q,yw=z.on_wall(P(424,0)[0],1.9,yf,1.2,.01); z.put(F.mirror_frame('mirror_haunted',.92,1.72,'gold',s_).remat('gold','silver').remat('brass','silver'),X,.62,Q,yw,area=a); f=np.array([sin(yw),cos(yw)]); z.light(X+f[0]*.45,1.55,Q+f[1]*.45,SILV,2.0 if s_ else 1.4,.22,'A',0,5,'mirror',glow=False); z.trigger('sign',p=[X,1.5,Q],r=.5,text='The face in the glass is not yours'); z.fx('motes',X+f[0]*.4,1.4,Q+f[1]*.4,(1,1.6,.5),(.6,.8,1),.7)
        for sg in(-1,1): z.put(A.corbel(.18,.22,.18,'statue_stone',s_+sg+2),X+sg*.72,.98,Q,yw,area=a); k.candle(X+sg*.72,1.20 if 0 else .985,Q+f[1]*.10,.10+.03*sg,.018,s_*3+sg,'wax_white',bool(s_) or sg>0,.9,a,3,.14)
    z.light(px_-.75,2.86,pq+.35,SILV,4.6,.10,'A',0,6,'moonshaft',glow=False); z.fx('shaft',px_-.45,3.0,pq+.2,(1.1,2.8,1.0),(1.3,1.7,2.4),1.6)
    z.put(A.iron_grate(.8,.62,2).rot(90,0,0),px_-.55,3.02,pq+.35,0,area=a); z.put(A.rib(1.47,3.05,'flat',seed=6),X1-.02,0,mq,90,area=a) if 0 else None
    z.put(A.ceiling_beam(X1-X0+.2,.22,.24,'wood_grey',2),mx,H+.01,2.55,0,area=a); z.put(A.ceiling_beam(X1-X0+.2,.22,.24,'wood_grey',4),mx,H+.01,-.02,0,area=a)
    PL.cover_ivy(z,a,.30,3,False,'wall',mat='ivy_green',size=(.45,.9),away=[(P(424,0)[0],Q0,.75),(P(424,0)[0],Q1,.75),(X0,mq,.8),(X1,mq,.8)])
    for i,(x,y,q,yw,rx) in enumerate(((X0+.02,1.75,3.45,90,8),(X0+.02,1.42,3.72,82,-6),(X1-.02,1.9,3.35,-95,5),(X1-.02,1.55,.25,-88,-9),(X0+.02,2.05,.35,96,3))): z.put(prop_mesh('arrow').rot(0,90,0),x+(.30 if yw>0 else -.30),y,q,yw,rx,area=a)
    X,Y,Q,yw=z.on_wall(mx,3.6,90,2.1,0); z.put(BN.antler('horn',1).rot(-24,0,20).move(.05,.06,.05)+BN.antler('horn',-1).rot(-24,0,-20).move(-.05,.06,.05)+block('wood_dark',.22,.30,.03,.01,1).move(0,-.12,.012),X,2.0,Q,yw,area=a)
    X,Y,Q,yw=z.on_wall(mx,3.6,-90,1.3,0); z.put(F.hooks_rail(.6,3,3),X,1.55,Q,yw,area=a); z.put(prop_mesh('horn_hunting').rot(90,0,-20),X+.07,1.42,Q,yw,area=a)
    k.paths=[[(X0,mq),(X0+.35,2.35),(X1-.35,2.35),(X1,mq)]]
    k.set([('bow',X0+.45,None,3.85,70),('arrow',X0+.8,None,3.55,20),('arrow',X0+1.0,None,3.75,55),('arrow',X1-.7,None,3.2,130),('horn_antler',X1-.5,None,3.9,40),('skull_human_jaw',X1-.35,None,3.55,-110),('dagger_serrated',X1-.95,None,3.95,10),('mirror_hand',mx+.3,None,3.95,200),('pouch',X0+.35,None,3.2,0),('glade_boot',X1-.42,None,2.95,60,0,80)],a)
    for i,(dx,dq,h_) in enumerate(((-.92,.66,.08),(-.80,.72,.05),(-.98,-.60,.06),(.2,.70,.05))): k.candle(px_+dx,.17,pq+dq*1.03,h_,.02,i+20,'wax_white',i<3,1.3 if i==0 else .9 if i==2 else 0,a,4)
    k.heap(('rock_small_b','coin_silver','candle_stub','rock_small_a','bone_long','stick'),mx,3.5,1.6,11,90,a); k.heap(('rock_small_b','rock_small_a'),mx,.1,1.5,5,91,a)
    for m,x,q,s_,yw in (('decal_scratches',mx,2.75,1.3,30),('decal_blood_old',X1-.8,3.5,1.1,60),('decal_leaves',X0+.6,3.6,1.0,10),('decal_leaves',X1-.5,.1,.9,80),('decal_dust',mx,3.3,1.8,0),('decal_crack_1',mx-.5,2.6,1.1,140)): k.flat(m,x,q,s_,s_,yw,a=a)
    for x,q,yf,h,m,s_ in ((mx+.9,2.,0,2.0,'decal_water_stain',1.1),(mx-1.0,2.0,0,1.5,'decal_crack_2',1.0),(mx+1,1.5,180,2.0,'decal_water_stain',1.1),(mx,3.5,90,1.2,'decal_scratches',.9),(mx,3.7,-90,2.2,'decal_moss',.9)): k.wall(m,x,q,yf,h,s_,s_*1.2,a=a)
    for x,q,yw in ((X0,Q0,45),(X1,Q1,-135),(X0,Q1,135)): web(x,H,q,yw,.95,a)
    z.fx('dust',mx,1.5,2.2,(3,2.6,4),(.6,.8,1),1.0); z.sound('stone_murmur',px_,1.7,pq,.5,1.6); z.mood(a,(.020,.028,.046),2.5,14,'amb_wizard',.6)
    # ================================================================ a14  serpent arch and the empty web
    a='a14'; X0,X1=P(458,0)[0],P(612,0)[0]; mq=P(0,763)[1]; w=P(0,778)[1]-P(0,748)[1]; ax,_=P(522,763); skirt(a,.24,1.8,.1)
    z.put(A.arch_serpent(w+.06,3.06,1.86,.98,.34).uvscale(.6),ax,0,mq,90,area=a); [z.solid(ax,0,mq+sg*(.49+.14),.28,1.9,.34,90) for sg in(-1,1)]; z.solid(ax,1.95,mq,w,1.1,.30,90)
    for i,(dx,y,s_,yw,rx) in enumerate(((-.32,2.38,1.35,90,8),(-.62,2.55,1.25,80,24),(-.95,2.62,1.2,97,38),(.34,2.4,1.35,90,-8),(.75,2.6,1.2,84,-32),(-1.35,2.78,1.1,90,62),(1.2,2.8,1.1,95,-60))): z.put(card('cobweb_sheet',s_,s_*.95).move(0,-s_*.47,0),ax+dx,y,mq+.02*(-1)**i,yw,rx,area=a)
    for x,q,yw in ((ax-.18,mq-w/2,-45),(ax-.18,mq+w/2,-135),(ax+.18,mq-w/2,45),(ax+.18,mq+w/2,135),(X1,mq-w/2,-45),(X1,mq+w/2,-135)): web(x,3.04,q,yw,1.0,a)
    for i,(dx,dq,L,r_) in enumerate(((-.55,.38,.85,.13),(-.95,-.40,.62,.10),(-1.4,.42,.48,.08),(.60,-.40,.95,.14),(1.05,.38,.55,.09),(.45,.46,.36,.06))): z.put(silk_bundle(L,r_,i),ax+dx,3.05,mq+dq,i*60,area=a); 
    z.put(silk_bundle(1.0,.17,9).rot(0,0,78),ax+1.75,.10,mq-.42,8,area=a)
    for i,(dx,y,w_,h_,yw,rx) in enumerate(((-.27,2.42,1.38,1.20,90,4),(-.80,2.62,1.36,1.0,84,34),(.30,2.44,1.38,1.16,90,-4),(1.0,2.72,1.3,.9,96,-42))): z.put(web3d(w_,h_,i+2),ax+dx,y,mq,yw,rx,area=a)
    z.light(ax-.75,2.35,mq,(.62,.86,.90),2.2,.15,'A',0,4,'web',glow=False); z.light(ax+1.1,2.45,mq,(.55,.95,.75),1.6,.15,'A',0,5,'web',glow=False); k.torch(X1-1.05,mq,180,1.72,5.5,a,6)
    k.paths=[[(X0,mq),(X1,mq)]]
    k.heap(('bone_long','skull_human','bone_rib','bone_vertebra','tr_rag_a','bone_jaw','bone_hand','skull_rat'),ax-.65,mq,.85,11,95,a,margin=.06); k.heap(('bone_rib','bone_long','skull_gnome','tr_blade_c','bone_vertebra','boot_leather'),ax+.9,mq,.9,8,96,a,margin=.06); k.heap(('rock_small_b','rock_small_a','arrow','stick'),X0+1,mq,1.0,6,97,a,margin=.06); k.heap(('rock_small_b','coin_silver','bone_vertebra'),X1-1.4,mq,1.0,6,98,a,margin=.06)
    for m,x,yf,h,s_ in (('decal_water_stain',X0+.8,0,1.9,1.2),('decal_crack_1',X0+1.7,180,1.5,1.2),('decal_scratches',ax-1.0,0,1.5,1.0),('decal_scratches',ax+.9,180,1.8,1.1),('decal_moss',X1-2.1,0,1.0,1.0),('decal_water_stain',X1-.6,0,1.9,1.1),('decal_crack_3',ax+1.7,0,1.6,.8)): k.wall(m,x,mq,yf,h,s_,s_*1.1,a=a)
    for m,x,s_ in (('decal_dust',ax-.8,1.35),('decal_blood_old',ax+.7,1.0),('decal_dust',ax+1.4,1.3),('decal_crack_2',X0+1.2,1.2),('decal_puddle',X1-1.6,1.0)): k.flat(m,x,mq,s_,s_*.9,x*70,a=a)
    z.put(A.rib(w+.02,3.05,'flat',seed=8),X0+1.45,0,mq,90,area=a); z.put(A.rib(w+.02,3.05,'flat',seed=9),X1-1.9,0,mq,90,area=a)
    z.fx('dust',ax,1.9,mq,(5,2,1.3),(.8,.95,.9),1.2); z.sound('stone_murmur',ax,2,mq,.45,1.4); z.mood(a,(.024,.032,.034),2.5,13,'amb_wizard',.6)
    # ================================================================ c15  the long north passage + c15b
    a='c15'; mx=P(247,0)[0]; zz=lambda py:P(0,py)[1]; w=1.52; W0,E0=P(231,0)[0],P(263,0)[0]
    for i,py in enumerate((655,628,574,540,472,440)): z.put(A.rib(1.52,2.44,'vault',.22,seed=i),mx,0,zz(py),0,area=a); [z.solid(mx+sg*.70,0,zz(py),.14,1.5,.22) for sg in(-1,1)]
    skirt(a,.24,1.7,.15); RT.roots_on_walls(z,a,8,6,(.012,.035),length=(.8,2.0),box=(-60,zz(690),0,zz(600)) if 0 else (-60,-6.2,0,-1.5)); RT.moss_patches(z,a,7,8,False,(.12,.3))
    k.torch(mx,zz(520),90,1.70,7.5,a,7); k.torch(mx,zz(643),-90,1.70,0,a,1,False,False); k.torch(mx,zz(458),-90,1.70,0,a,1,False,False)
    z.light(mx,2.0,zz(432),COLD,4.2,.2,'A',0,6,'river',glow=False); z.light(mx-.35,1.9,zz(486),COLD,1.6,.2,'A',0,4,'seep',glow=False); z.light(P(280,0)[0],1.6,zz(600),TEAL,1.3,.15,'A',0,5,'algae',glow=False); z.light(mx+.4,1.7,zz(668),VIO,1.1,.15,'A',0,5,'spill',glow=False)
    k.paths=[[(mx,zz(684)),(mx,zz(425))],[(mx,zz(600)),(P(290,0)[0],zz(601))],[(mx,zz(505)),(W0,zz(505))]]
    for i,py in enumerate(range(436,684,18)): k.heap((('rock_small_b','bone_vertebra','rock_small_a'),('candle_stub','rock_small_b','stick'),('tr_fishbone_b','rock_small_b','coin_copper'),('brick_loose','rock_small_a','parchment'))[i%4],mx,zz(py),.75,2,100+i,a,margin=.09)
    k.set([('torch_dead',mx-.5,None,zz(612),100),('bucket_iron',mx-.52,None,zz(566),0),('helmet_rusty',mx+.50,None,zz(560),200),('skull_human',mx+.52,None,zz(464),-80),('boot_leather',mx-.5,None,zz(452),70),('crate_small',mx+.46,None,zz(664),8),('shovel',mx-.52,None,zz(478),88)],a)
    k.candle(mx+.44,.283,zz(664),.10,.02,31,'wax_white',True,4.0,a,5); k.candle(mx+.53,.283,zz(661),.05,.02,32,'wax_white',True,0,a)
    for i,(py,s_,dx) in enumerate(((666,1.0,-.1),(636,1.2,.1),(604,1.0,0),(583,.8,-.2),(548,1.3,.1),(490,1.1,-.1),(460,1.35,0),(436,1.2,.1))): k.flat('decal_puddle',mx+dx,zz(py),s_,s_*1.2,i*37,a=a)
    for i,(py,yf,h,m,s_) in enumerate(((670,-90,1.2,'decal_water_stain',1.0),(663,90,1.35,'chalk_arrow',.62),(640,90,1.2,'decal_crack_1',1.1),(612,-90,1.15,'decal_scratches',.9),(590,-90,1.2,'decal_water_stain',1.1),(560,90,1.2,'decal_water_stain',1.1),(556,-90,1.25,'chalk_feed',.95),(484,90,1.2,'decal_moss',1.0),(480,-90,1.2,'decal_water_stain',1.1),(450,90,1.2,'decal_slime',.9),(436,-90,1.2,'decal_water_stain',1.0))): k.wall(m,mx,zz(py),yf,h,s_,s_*(.5 if m=='chalk_arrow' else .375 if m=='chalk_feed' else 1.1),a=a)
    for i,(py,m) in enumerate(((650,'decal_mud'),(622,'decal_crack_2'),(575,'decal_slime'),(530,'decal_soot'),(515,'decal_crack_1'),(470,'decal_mud'),(445,'decal_slime'))): k.flat(m,mx+.15*(-1)**i,zz(py),1.0,1.1,i*51,a=a)
    for py in (674,632,596,552,486,456,434): z.fx('drip',mx+r.uniform(-.3,.3),2.42,zz(py),(.08,0,.08),rate=r.uniform(.4,1.1))
    web(W0,2.0,zz(577),90,.7,a); web(E0,2.0,zz(652),-90,.7,a); dframe('d15','stone',4,'a15')
    z.put(PL.algae_drape(.8,1.3,2),W0+.01,.75,zz(462),90,area=a); z.put(PL.algae_drape(.7,1.1,5),E0-.01,.85,zz(442),-90,area=a); z.put(A.floor_slab_loose(2),mx-.2,0,zz(588),20,area=a); z.put(A.floor_slab_loose(4),mx+.15,0,zz(500),70,area=a)
    z.fx('mist',mx,.2,zz(455),(1.4,.5,3),(.5,.8,.9),.7); z.fx('mist',mx,.2,zz(600),(1.6,.4,2.5),(.4,.9,.7),.5); z.fx('dust',mx,1.3,zz(540),(1.4,2,5),(1,.8,.6),.7); z.sound('drip_cave',mx,2.2,zz(600),.7,2.5); z.sound('drip_cave',mx,2.2,zz(455),.7,2.5); z.sound('river_rush_far',mx,1,zz(430),.6,3); z.mood(a,(.018,.028,.034),2,14,'amb_wizard',.7)
    a='c15b'; ex,eq=P(276.5,600.5); bx1=P(290,0)[0]; z.put(A.arch_portal(1.12,2.05,.28,'stone',8),E0+.05,0,eq,90,area=a); skirt(a,.22,1.2)
    for m,x,q,s_ in (('decal_fishguts',ex+.1,eq,1.1),('decal_slime',ex-.3,eq+.3,.9),('decal_fishguts',mx+.45,eq-.2,.9)): k.flat(m,x,q,s_,s_,x*90,a='c15b')
    k.wall('decal_slime',ex,eq,180,1.0,1.0,1.1,a=a); k.wall('decal_fishguts',ex,eq,0,1.05,.9,.9,15,a=a); k.set([('tr_bucket_guts',ex+.25,None,eq-.52,0),('tr_fishbone_a',ex-.2,None,eq+.50,30),('tr_fish_head',ex+.35,None,eq+.48,120),('tr_fishskull',ex-.35,None,eq-.52,200),('tr_hook_loose',ex+.1,None,eq+.38,10)],a)
    k.hang('tr_hang_short_fish',ex+.1,eq-.45,20,2.42,a); k.hang('tr_hang_short_hook',ex-.1,eq+.48,70,2.42,a); z.put(PL.algae_drape(.9,1.4,7),ex+.05,.95,P(0,585)[1]+.01,0,area=a); z.mood(a,(.018,.040,.034),2,10,'amb_wizard',.5)
    # ================================================================ a15  the pit and the gold that is not there
    a='a15'; X0,X1=P(102,0)[0],P(226,0)[0]; Q0,Q1=P(0,488)[1],P(0,520)[1]; mq=(Q0+Q1)/2; gx0,gx1=P(140,0)[0],P(195,0)[0]; gq0,gq1=P(0,492)[1],P(0,516)[1]; PY=-3.05; WY=PY+.61; H=2.44; gm=(gx0+gx1)/2; gq=(gq0+gq1)/2
    skirt(a,.24,1.6)
    for x in (X1-.55,gx1+.18,gx0-.16): z.put(A.rib(1.52,2.44,'flat',.22,seed=int(-x*3)),x,0,mq,90,area=a)
    z.put(quad('water_still',(gx0,WY,gq1),(gx1,WY,gq1),(gx1,WY,gq0),(gx0,WY,gq0)),0,0,0,area=a)
    n=13                                                                 # worn kerb stones round the pit
    for i in range(n):
        x=gx0+(gx1-gx0)*(i+.5)/n
        for q,s_ in((gq0-.055,0),(gq1+.055,1)):
            if (i*7+s_*3)%6==0: continue
            z.put(block('stone_floor',(gx1-gx0)/n-.012,.045,.13,.012,i+s_*20,.006),x,-.002,q,0,area=a)
    # planks along the south side: the way over
    for j,(q,L,dx,sd) in enumerate(((gq1-.145,3.25,.02,1),(gq1-.425,3.12,-.05,2))): z.put(block('wood_rough',L,.052,.262,.010,sd,.007,6).map(lambda v:v-np.stack([v[:,0]*0,.020*np.clip(1-(v[:,0]/1.3)**2,0,1),v[:,0]*0],1)),gm+dx,.004,q,(0,.5)[j],area=a); z.solid(gm+dx,-.02,q,L,.068,.262,0,'wood')
    z.put(splint('wood_rough',.24,.9,.05,3).rot(0,90,0),gx0-.30,.002,gq0+.25,0,area=a); z.put(splint('wood_rough',.24,1.2,.05,5).rot(18,0,-38),gm-.55,PY+.45,gq-.15,70,area=a)
    sk=k.opt(BN.skeleton_sitting,1,'mail'); z.put(sk,gx1-.34,PY+.02,gq-.10,-90,area=a); z.solid(gx1-.4,PY,gq-.1,.6,.7,.6,0,'bone'); k.set([('helmet_rusty',gx1-.95,PY,gq+.25,40),('sword_rusty',gx1-1.2,PY,gq-.30,70),('skull_human',gx0+.4,PY,gq+.3,10),('tr_plank',gm,WY-.02,gq+.1,30)],a)
    for x,q,yf,s_,h in ((gm-.6,gq,180,1.3,-1.3),(gm+.7,gq,180,1.2,-1.0),(gm,gq,0,1.4,-1.2),(gm+.8,gq,0,1.1,-1.6)): 
        X,Y,Q,yw=z.on_wall(x,q,yf,h,.01); z.put(PL.algae_drape(s_,s_*1.05,int(x*9)%7),X,h-s_*.55,Q,yw,area=a)
    for i,(x,yf,h,m,s_) in enumerate(((gm-.9,0,-.7,'decal_water_stain',1.1),(gm+.3,180,-1.9,'decal_slime',1.0),(gm+.2,0,-2.0,'decal_slime',1.2),(gm+1,180,-.8,'decal_water_stain',1.1),(gm-.2,180,-.6,'decal_water_stain',1.0))): k.wall(m,x,gq,yf,h,s_,s_,a=a)
    z.light(gm-.5,PY+1.25,gq-.05,TEAL,3.0,.15,'A',0,5,'pitglow',glow=False); z.put(RT.patch_on_surface('moss_glow',np.array([gm-.5,PY+1.1,gq0]),np.array([0,0,1.]),.22,3,.05,4,12),0,0,0,area=a) ; z.fx('mist',gm,WY+.12,gq,(2.4,.3,1.1),(.35,.8,.7),.8); z.fx('drip',gm+.3,2.40,gq,(.8,0,.3),rate=1.2); z.sound('drip_cave',gm,-2,gq,.9,2)
    # the hoard
    hx,hq=X0+.72,mq-.02; hp=LO.coin_pile(.46,4); z.put(hp.scale(1.18,1.25,1.12),hx,-.005,hq,20,area=a); z.cyls.append(dict(c=np.array([hx,.11,hq]),r=.40,hh=.11,q=[0,0,0,1],surface='metal'))
    lo,hi=hp.bounds(); top=hi[1]*1.0
    z.put(heapmesh('gold',.40,.36,.30,5,11,.2),hx-.05,.02,hq,0,area=a) if 0 else None
    z.prop('chess_king_black',hx-.30,.115,hq-.16,30,-14,10,area=a); k.set([('chalice_silver',hx+.10,.26,hq+.06,20,6,4),('crown_small',hx-.05,.22,hq+.34,40,14,8),('box_silver',hx-.38,None,hq+.46,60),('chest_small',hx-.42,None,hq-.52,70),('necklace_serpent',hx+.62,None,hq-.22,10),('gem_ruby',hx+.66,None,hq+.12,0),('gem_sapphire',hx+.72,None,hq-.02,0),('gem_emerald',hx+.58,None,hq+.30,0),('statuette_unicorn',hx+.36,None,hq-.52,200),('plate' if 0 else 'bowl_gecko_gold',hx+.34,None,hq+.52,0),('bracelet',hx+.80,None,hq+.26,0)],a)
    for i in range(16): t=r.uniform(-1.5,1.5); d_=r.uniform(.60,1.05); z.prop(('coin_gold','coin_gold','coin_silver')[i%3],hx+d_*math.cos(t),None if d_>.7 else .012,min(max(hq+d_*math.sin(t)*.72,Q0+.12),Q1-.12),r.uniform(0,360),area=a)
    z.light(hx+.12,2.2,hq,(1,.62,.22),2.4,.10,'A',0,5,'chalice',glow=False); z.light(hx+.45,.55,hq+.05,GOLD,.5,.10,'A',.30,3,'chalice'); z.fx('shaft',hx,2.40,hq,(1.0,2.3,.95),(2.6,1.7,.6),2,tag='chalice'); z.fx('motes',hx,1.0,hq,(1.1,1.6,1.1),(1,.8,.35),1.6,tag='chalice'); z.sound('jars_ring',hx,.5,hq,.35,1.2)
    k.paths=[[(X1,zz(505)),(gx1,gq1-.28),(gx0,gq1-.28),(hx+.9,mq)]]
    k.heap(('rock_small_b','bone_vertebra','torch_dead','rock_small_a','bone_hand'),X1-.75,mq,.75,6,120,a,margin=.08); k.set([('rope_coil',gx1+.42,None,Q0+.26,20),('backpack',gx1+.80,None,Q0+.24,10)],a)
    for m,x,s_,yw in (('decal_bootprints',X1-.65,1.0,90),('decal_dust',gx0-.6,1.2,0),('decal_crack_1',X1-.9,1.1,40),('decal_water_stain',gx1+.4,1.0,10)): k.flat(m,x,mq+.05,s_*.7,s_,yw,a=a)
    for i,(x,yf,h,m,s_) in enumerate(((X1-.7,0,1.3,'decal_water_stain',1.1),(X1-1.3,180,1.2,'decal_crack_2',1.0),(gm,180,1.4,'decal_water_stain',1.3),(gm+.6,0,1.3,'decal_crack_1',1.1),(gm-.9,0,1.6,'decal_moss',.9),(hx+.5,180,1.4,'decal_scratches',.9))): k.wall(m,x,mq,yf,h,s_,s_*1.1,a=a)
    web(X0,2.42,Q0,45,.8,a); web(X0,2.42,Q1,135,.7,a); web(X1,2.42,Q1,-135,.7,a); k.candle(X1-.35,0,Q0+.18,.05,.02,3,'wax_white',True,5.0,a,4); k.candle(X1-.24,0,Q0+.24,.09,.018,4,'wax_white',True,0,a)
    z.fx('dust',gm,1.2,mq,(5,2,1.3),(1,.85,.6),.9); z.mood(a,(.030,.030,.024),2.5,13,'amb_wizard',.65)
    # ================================================================ finish
    z.light(-31.4,2.3,2.05,(.45,.62,1),1.6,.2,'A',0,4,'moon spill',glow=False)
    retile(z,('c13w','a14','c15','c15b','a15'),1.6); retile(z,'a12',1.8); retile(z,'a13',1.25); calm_moss(z); unstretch(z)
