"""trogs: troglodyte hall, secret stash, drowned corridor, ghoul bay, fishing bay, east passage, west river.
Cold blue-green river light and mist against a few small dirty orange torches."""
from holelib import *
from holelib.world import *
FIRE=(1,.55,.22); COLD=(.30,.82,.88); TEAL=(.25,.95,.70); GREEN=(.45,1,.30); ICE=(.45,.72,1)
def build(z):
    import props.trogs as T, props.arch as A, props.rocks as K, props.roots as RT, props.plants as PL, props.statues as ST
    from props._kit import skull_lo, bone_long, ribcage, rock
    r=np.random.default_rng(16); S=S_=None
    def opt(fn,*a,**k):
        try: return fn(*a,**k)
        except Exception as e: print('  (skipped',getattr(fn,'__name__',fn),e,')'); return Mesh()
    # ------------------------------------------------------------ helpers
    def fd(mat,x,y0,w,d,yaw=0,y=None,a=None): z.put(decal(mat,w,d,.007+.001*(len(z.statics)%7)),x,y,y0,yaw,area=a)              # flat floors
    def fdrape(mat,x,q,w,d,yaw=0,a=None,n=6,off=.014,top=1.0):                                                                 # follows sand and rock
        c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); X,Z_=U.ravel()*w,W.ravel()*d; px,pz=x+X*c+Z_*s,q-X*s+Z_*c
        h,p,nn,_=RT.rays(np.stack([px,np.full(len(px),top),pz],1),np.tile([0,-1.,0],(len(px),1))); p=p+nn*off; b=(n+1); F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,(j+1)*b+i,(j+1)*b+i+1,j*b+i+1]; ys=p[k][:,1]
                if h[k].all() and ys.max()-ys.min()<1.1*max(w,d)/n+.12: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,.5-W.ravel()],1)),0,0,0,area=a or area_at(x,q))
    def wdrape(mat,x,y,q,yaw_from,w,h,n=6,off=.014,a=None,rz=0,maxd=6):                                                         # projected on any wall, like a slide
        t=math.radians(yaw_from); d=np.array([math.sin(t),0,math.cos(t)]); right=np.array([-d[2],0,d[0]]); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); c,s=math.cos(math.radians(rz)),math.sin(math.radians(rz)); u,v=U.ravel()*w,W.ravel()*h
        O=np.array([x,y,q])+(u*c-v*s)[:,None]*right+(u*s+v*c)[:,None]*[0,1,0]; ht,p,nn,ds=RT.rays(O,np.tile(d,(len(O),1))); p=p-d*off+nn*off*.5; b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,j*b+i+1,(j+1)*b+i+1,(j+1)*b+i]
                if ht[k].all() and ds[k].max()<maxd and ds[k].max()-ds[k].min()<.5: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,W.ravel()+.5],1)),0,0,0,area=a or area_at(x,q))
    def wall(x,q,yaw_from,h): return z.on_wall(x,q,yaw_from,h,0)
    def wd(mat,x,q,yaw_from,h,w,ht,rz=0,a=None):                                                                               # flat masonry
        X,Y,Z,yw=wall(x,q,yaw_from,h); z.put(quad(mat,(-w/2,-ht/2,0),(w/2,-ht/2,0),(w/2,ht/2,0),(-w/2,ht/2,0),uv='fit').rot(0,0,rz).move(0,0,.010+.0012*(len(z.statics)%6)),X,Y,Z,yw,area=a or area_at(x,q))
    def torch(x,q,yaw_from,h=1.72,power=13,name='torch',reach=7,a=None,smoke=True,col=FIRE):
        X,Y,Z,yw=wall(x,q,yaw_from,h); z.put(opt(T.torch_wall,len(z.lights)),X,h-.62,Z,yw,area=a); t=math.radians(yw); fx,fz=X+math.sin(t)*.17,Z+math.cos(t)*.17
        z.light(X+math.sin(t)*.24,h+.10,Z+math.cos(t)*.24,col,power,.06,'F',.24,reach,name); z.fx('flame',fx,h-.02,fz,(.13,.24,.13)); z.fx('embers',fx,h+.05,fz,(.12,1.0,.12),rate=.5)
        wd('decal_soot',x,q,yaw_from,min(h+.75,AREAS[a or area_at(x,q)]['h']-.5),.62,.95,a=a); z.sound('candle_flutter',fx,h,fz,.35,1.2); return fx,fz
    def solid(x,q,rad,h,y=0,surf='bone'): z.cyls.append(dict(c=np.array([x,y+h/2,q]),r=float(rad),hh=h/2,q=[0,0,0,1],surface=surf))
    topof={}
    def hang(n,x,q,yaw=None,ceil=None,a=None,st=True):
        if n not in PROPS: return
        if n not in topof: topof[n]=prop_mesh(n).bounds()[1][1]
        c=ceil if ceil is not None else z.ceil(x,q); z.prop(n,x,c-.052-topof[n],q,r.uniform(0,360) if yaw is None else yaw,area=a,hang=True)
        if st: z.put(T.staple(len(z.props)),x,c+.004,q,area=a)
    paths=[]
    def clear(x,q,m=.42): return all(LineString(p).distance(Point(x,q))>m for p in paths)
    placed=[]
    def heap(names,cx,cq,rad,n,seed=0,a=None,tilt=6,y=None,mind=.16,free=False):
        R=np.random.default_rng(seed+77); a=a or area_at(cx,cq); W=AREAS[a]['W'].buffer(-.16); k=0
        for i in range(n):
            for _ in range(24):
                an=R.uniform(0,6.283); d=rad*R.random()**.75; x,q=cx+d*math.cos(an),cq+d*math.sin(an)
                if W.contains(Point(x,q)) and (free or clear(x,q)) and all((x-u)**2+(q-v)**2>mind**2 for u,v in placed): break
            else: continue
            nm=names[i%len(names)]
            if nm not in PROPS: continue
            placed.append((x,q)); z.prop(nm,x,y,q,R.uniform(0,360),R.uniform(-tilt,tilt)*.4,R.uniform(-tilt,tilt)*.4,area=a)
    for i,s in enumerate([]): pass
    # doorways this zone owns
    def dframe(did,style='stone',seed=0,d=None,mat=None):
        D=DOORS[did]; x0,q0,x1,q1=D['W'].bounds; ax=D['axis']=='x'; w=(q1-q0) if ax else (x1-x0); t=(x1-x0) if ax else (q1-q0); z.put(A.door_frame(w,D['h'],d or t,style,seed,mat),(x0+x1)/2,0,(q0+q1)/2,90 if ax else 0,col=None,area=D.get('area') or next(a for a in z.ids if AREAS[a]['W'].distance(D['W'])<.05))
    for i,d in enumerate(('d16w1','d16w2','d16e')): dframe(d,'stone',i+1)
    for i,d in enumerate(('s17n','s17e','s17s')): dframe(d,'stone',i+5,d=.27 if d!='s17e' else .30)
    # ================================================================ a16  the hall of hooks
    a='a16'; H=3.66; X0,Q0=P(298,360); X1,Q1=P(487,650); BX=P(395,0)[0]; BN=P(0,455)[1]; BS=P(0,552)[1]; BW=P(389,0)[0]
    nd,ed,sd=DOORS['s17n']['W'].centroid,DOORS['s17e']['W'].centroid,DOORS['s17s']['W'].centroid
    paths[:]=[[(X0,-14.72),(-31,-14.75),(-27.6,-14.2),(-27.4,-10.2),(X1,-10.2)],[(-27.4,-10.2),(-27.6,-6.2),(-31,-5.65),(X0,-5.65)],[(nd.x,BN),(nd.x,-14.7)],[(sd.x,BS),(sd.x,-5.65)],[(BX,ed.y),(-27.4,ed.y)]]
    for i,(x,q,yw) in enumerate(((nd.x,BN,180),(BX,ed.y,90),(sd.x,BS,0))):          # the three gawping faces
        z.put(T.gawping_face(i),x,0,q,yw,area=a); z.put(T.gawp_eye(i),x,0,q,yw,area=a); z.put(T.tongue(i),x,0,q,yw,col='mesh',area=a,surface='stone')
        t=math.radians(yw); f=np.array([math.sin(t),math.cos(t)]); rt=np.array([math.cos(t),-math.sin(t)]); ex,ey,ez=T.GAWP_EYE(i); e=np.array([x,q])+rt*ex+f*(ez+.16)
        z.light(e[0],ey,e[1],(.40,.75,1),.55,.02,'A',.16,1.6,'eye'); z.sound('stone_murmur',x,1.8,q,.35,1.0)
        for s in(-1,1): c=np.array([x,q])+rt*s*.86+f*.14; z.solid(c[0],0,c[1],.72,2.6,.30,yw)
        for k in range(4): s=(-1)**k; c=rt*s*r.uniform(1.45,1.8); wd('decal_scratches',x+c[0]+f[0]*1.2,q+c[1]+f[1]*1.2,yw+180,r.uniform(.8,1.9),.8,.8,r.uniform(-30,30))
        c=np.array([x,q])+f*.55; fd('decal_slime',c[0]+rt[0]*.5,c[1]+rt[1]*.5,.7,.6,r.uniform(0,360))
    # bones of the room: engaged pillars, tie beams, skirting
    pil=[(X1,-13.9,-90),(X1,-7.4,-90),(X0+.0,-16.9,90),(-30.1,Q0,0),(-30.1,Q1,180),(BX,BN+.19,90),(BX,BS-.19,90)]
    for i,(x,q,yw) in enumerate(((X1,-12.62,-90),(X1,-7.94,-90),(-30.05,Q0,0),(-30.05,Q1,180))): z.put(A.pillar(H,'engaged',.22,seed=i),x,0,q,yw,col='box',area=a,surface='stone')
    for i,(x,q) in enumerate(((BX-.10,BN+.10),(BX-.10,BS-.10))): z.put(A.pillar(H,'square',.17,seed=i+7),x,0,q,0,col='box',area=a,surface='stone')
    z.put(A.ceiling_beam(X1-BX+.3,.24,.27,seed=1),(BX+X1)/2,H+.01,-12.62,0,area=a); z.put(A.ceiling_beam(X1-BX+.3,.24,.27,seed=2),(BX+X1)/2,H+.01,-7.94,0,area=a)
    z.put(A.ceiling_beam(BN-Q0+.2,.24,.27,seed=3),-30.05,H+.01,(BN+Q0)/2,90,area=a); z.put(A.ceiling_beam(Q1-BS+.2,.24,.27,seed=4),-30.05,H+.01,(BS+Q1)/2,90,area=a)
    for i,w in enumerate(z.walls(a,.5)):
        m=(w['p0']+w['p1'])/2; L=w['len']; k=max(1,int(L/2.4)); t=(w['p1']-w['p0'])/L
        for j in range(k):
            if (i*3+j)%5==4: continue
            c=w['p0']+t*L*(j+.5)/k; z.put(A.plinth_course(L/k-.02,.24+.03*((i+j)%2),.085,seed=i*7+j),c[0],0,c[1],w['yaw'],area=a)
    # north wall has come down: spill of blocks, seep and cold glow from the crack
    cx,cq=P(371,362); z.put(A.rubble_pile(1.25,3,h=1.05),cx,0,cq+.42,0,col='mesh',area=a,surface='stone'); z.put(A.rubble_pile(.7,8,h=.45),cx+1.35,0,cq+.5,60,col='mesh',area=a,surface='stone')
    hole=[(math.cos(t)*(.62+.13*math.sin(t*3+1)+.07*math.sin(t*7)),math.sin(t)*(.50+.09*math.sin(t*4))) for t in np.arange(18)/18*2*pi_]
    V=np.array([[0,0,.012]]+[[x,y,.014] for x,y in hole]); z.put(Mesh().add('coal',V,[[0,i+1,(i+1)%18+1] for i in range(18)],V[:,:2]),cx,2.35,cq,0,area=a)
    for i,(x,y) in enumerate(hole): z.put(A.broken_block(i%9).rot(r.uniform(-20,20),r.uniform(0,360),r.uniform(-20,20)).scale(r.uniform(.7,1.05)),cx+x*1.14,2.35+y*1.16-.12,cq+.03,0,area=a)
    z.put(RT.root_hang(1.1,3,9,spread=.34),cx-.1,2.75,cq+.10,area=a); z.put(RT.root_hang(.8,5,7,spread=.2),cx+.42,2.55,cq+.08,area=a)
    for i in range(3): z.put(PL.algae_drape(.7+.2*i,1.1+.2*(i%2),i),cx-.55+.55*i,1.15,cq+.015,0,area=a)
    z.light(cx+.05,2.2,cq+.62,COLD,12,.18,'A',0,8,'seep',glow=False); z.fx('mist',cx,.35,cq+1.5,(3.4,.7,2.4),COLD,.8); z.fx('drip',cx+.35,2.3,cq+.35,(.3,0,.1),rate=1.6); z.fx('drip',cx-.4,2.4,cq+.45,(.2,0,.1),rate=1.1)
    for i,(dx,dq,w) in enumerate(((.2,1.9,1.9),(-.9,2.3,1.2),(1.5,1.7,1.1))): fd('decal_puddle',cx+dx,cq+dq,w,w*.8,40*i,a=a)
    # torches, cauldron fire
    torch(-34.05,-13.5,0,1.75,6.5); torch(-26.5,-14.6,90,1.78,12,name='torch_e'); torch(-26.4,-6.0,90,1.70,9); torch(-29.0,-4.4,0,1.74,7)
    fx,fq=-32.75,-4.25; z.put(T.embers(.52,2),fx,0,fq,col=None,area=a); z.put(T.cauldron(1),fx,.02,fq,20,area=a); solid(fx,fq,.46,.88,surf='metal')
    z.light(fx+.42,.30,fq-.42,FIRE,15,.10,'F',.5,7,'hearth'); z.light(fx-.45,.26,fq+.10,(1,.42,.14),9,.10,'F',0,5,'hearth'); z.fx('fire',fx,.05,fq-.1,(.55,.30,.5)); z.fx('embers',fx,.3,fq,(.7,1.4,.7),rate=1.0); z.fx('steam',fx,.95,fq,(.5,.9,.5),(.6,.8,.5),.8); z.fx('smoke',fx,1.2,fq,(.5,1.8,.5),(.4,.42,.38),.6); z.sound('fire_crackle',fx,.3,fq,.8,1.6)
    fd('decal_soot',fx,fq,1.9,1.8,30); wd('decal_soot',fx,-4.6,0,1.9,2.0,2.4)
    # three nests in the south-east, each with its owner's trinkets
    for i,(x,q,rad,big) in enumerate(((-26.75,-4.55,.92,True),(-28.75,-4.15,.62,False),(-26.45,-6.75,.66,False))):
        z.put(T.nest(i+1,rad,big),x,0,q,i*70,col=None,area=a); z.fx('dust',x,.9,q,(1.6,1.4,1.6),rate=.3)
    for n,x,q,y in (('tr_club',-27.45,-3.75,.02),('tr_boot',-26.2,-3.75,.0),('tr_boot_flat',-26.55,-3.62,0),('tr_skull',-26.05,-4.95,0.02),('hat_felt_red',-28.55,-3.72,.06),('tr_jawbone',-28.4,-4.4,.06),('tr_belt',-28.95,-3.75,.06),('tr_fish_rot_a',-26.7,-6.45,.07),('tr_fishskull',-26.1,-7.1,.02),('tr_float',-26.2,-6.3,.05),('tr_bracelet',-28.75,-4.1,.07)): z.prop(n,x,y,q,r.uniform(0,360),area=a)
    # middens of fish bone where the map shows them
    m1=P(442,437); m2=P(447,567); m3=P(345,412); hp=T.bone_heap(.80,.42,1,9,9,64)
    z.put(hp,m1[0]+.55,0,m1[1]-.1,0,area=a); solid(m1[0]+.55,m1[1]-.1,.50,.30); z.put(T.bone_heap(.55,.24,2,4,6,34),m2[0]+.9,0,m2[1],40,area=a); z.put(T.bone_heap(.46,.18,4,3,3,26),-33.85,0,-13.35,40,area=a); z.put(T.bone_heap(.5,.2,6,4,5,28),P(465,470)[0],0,P(465,470)[1],100,area=a)
    fishy_=('tr_fishbone_a','tr_fishbone_b','tr_fish_rot_a','tr_bone_a','tr_fishskull','tr_fishbone_b','tr_fish_head','tr_bone_b')
    heap(fishy_,m1[0]+.4,m1[1],1.5,12,1); heap(fishy_,m2[0]+.7,m2[1],1.1,8,2); heap(('tr_fishbone_a','tr_fishskull','tr_bone_c','tr_fishbone_b'),m3[0],m3[1]+.3,1.0,6,3); heap(('tr_bone_a','tr_skull_jaw','tr_bone_c','tr_blade_b'),*P(470,470),.7,5,4)
    # gutting slab: broken block table by the east wall
    sx,sq=-26.05,-15.55; z.put(A.broken_block(4,.46).scale(1.5,.8,1.2),sx-.45,0,sq,8,area=a); z.put(A.broken_block(2,.46).scale(1.3,.85,1.2),sx+.42,0,sq,-14,area=a); z.put(A.step_block(1.55,.72,.13,seed=5),sx,.50,sq,2,area=a); z.solid(sx,0,sq,1.5,.62,.68,2)
    ty=.50+.118
    fd('decal_fishguts',sx,sq,.95,.62,10,y=ty,a=a); z.prop('tr_fish_rot_b',sx-.28,ty,sq+.05,24,area=a); z.prop('tr_fish_head',sx+.12,ty,sq-.12,140,area=a); z.prop('tr_blade_b',sx+.32,ty,sq+.12,70,area=a); z.prop('tr_fishbone_a',sx+.45,ty,sq-.12,10,area=a); z.prop('tr_hook_loose',sx-.02,ty,sq+.2,200,area=a)
    fd('decal_fishguts',sx-.2,sq+.75,1.2,1.1,120); fd('decal_blood_old',sx+.1,sq+1.2,1.3,1.2,60); z.prop('tr_bucket_guts',sx-1.15,None,sq+.1,30,area=a); z.prop('tr_bucket_guts',-31.6,None,-4.0,200,area=a)
    # barrels, net, spears, traps
    b1=(-34.0,-16.55)
    for i,(x,q,kw) in enumerate(((-34.0,-16.6,dict(fill='fish_rot',lid=False)),(-33.35,-16.72,dict()),(-34.05,-15.95,dict(lid=False,fill='algae')))): z.put(T.barrel(seed=i,**kw),x,0,q,i*50,col='cyl',area=a)
    z.put(T.barrel(seed=5,lid=False,broken=True).rot(0,0,88),-32.55,.27,-16.35,35,area=a); z.solid(-32.6,0,-16.35,.8,.45,.5,35); heap(('tr_fish_rot_a','tr_fish_rot_b','tr_fishbone_b'),-32.2,-15.9,.55,5,8)
    z.prop('tr_fish_rot_a',-34.0,.72,-16.6,20,rz=20,area=a); z.prop('tr_cage',-33.35,.80,-16.7,15,area=a); z.prop('tr_cage',-31.75,None,-16.6,80,area=a)
    wd('net_fishing',-33.1,-16.0,180,2.25,2.3,2.1,2); wd('net_fishing',-33.6,-4.2,-90,2.2,1.7,1.9,-3)
    for i in range(3): z.prop('tr_spear',-31.05+.16*i,.78,-16.93,0,rz=78-3*i,area=a)
    z.put(T.barrel(seed=9,fill='algae',lid=False),-33.95,0,-3.95,0,col='cyl',area=a); z.put(T.barrel(seed=11),-34.05,0,-7.55,0,col='cyl',area=a); z.prop('tr_skull_jaw',-34.05,.80,-7.55,70,area=a); z.prop('tr_bone_a',-33.75,None,-7.0,20,area=a)
    X,Y,Q,yw=wall(-27.75,-4.3,0,1.9); fr=[T.root('wood_grey',[(-.75,0,.05),(0,.03,.07),(.75,0,.05)],.026,.02,k,7,6).move(0,h_,0) for k,h_ in enumerate((-.62,.66))]+[T.root('wood_grey',[(sx_,-.8,.05),(sx_+.02,0,.07),(sx_,.82,.05)],.026,.02,k+3,7,6) for k,sx_ in enumerate((-.62,.62))]; hd=quad('leather_old',(-.52,-.52,.05),(.52,-.52,.05),(.55,.56,.05),(-.55,.56,.05),8,8).map(lambda v:v*[1-.10*np.abs(np.sin(v[0,1]*0+1))*0,1,1]+np.stack([.05*np.sin(v[:,1]*13),.05*np.sin(v[:,0]*12),.05*np.sin(v[:,0]*3)*np.sin(v[:,1]*3)],1)); z.put(join(*fr,hd),X,Y,Q,yw,rz=5,area=a)
    for i,(x,q,yf,h) in enumerate(((-30.9,-4.2,0,1.8),(-28.2,-4.2,0,1.3),(-26.3,-5.2,90,1.4),(-33.9,-4.9,-90,1.5))): wd('decal_scratches',x,q,yf,h,1.1,1.1,-20+i*25,a)
    # hooks and rotting fish: clusters over the middens and along the way, low enough to brush past
    HF=['tr_hang_fish_a','tr_hang_fish_b','tr_hang_fish_c','tr_hang_fish_d','tr_hang_fish_e','tr_hang_bones','tr_hang_hook_a','tr_hang_hook_b']
    spots=[(-27.0,-16.2),(-26.35,-15.0),(-27.7,-15.55),(-28.5,-16.5),(-28.6,-14.0),(-27.75,-13.2),(-26.5,-13.35),(-29.4,-15.3),(-31.3,-15.6),(-32.6,-15.4),(-33.6,-14.1),(-31.3,-13.6),(-28.75,-11.6),(-26.4,-11.7),(-26.95,-9.2),(-28.9,-8.9),(-26.3,-8.6),(-28.2,-7.2),(-27.1,-6.0),(-28.6,-5.6),(-29.6,-7.2),(-31.1,-6.6),(-31.4,-4.6),(-33.4,-6.6),(-29.2,-4.9)]
    for i,(x,q) in enumerate(spots): hang(HF[(i*5+i//8)%8],x,q,ceil=H,a=a)
    for i,x in enumerate((-29.3,-28.4,-27.5,-26.6)): hang(HF[(i*3+1)%8],x,-12.62,ceil=H-.27,a=a); 
    for i,x in enumerate((-29.0,-27.9,-26.5)): hang(HF[(i*3+6)%8],x,-7.94,ceil=H-.27,a=a)
    for i in range(46):         # background chains, high and out of reach
        x,q=r.uniform(X0+.3,X1-.3),r.uniform(Q0+.3,Q1-.3)
        if x<BX+.3 and BN-.45<q<BS+.45 or area_at(x,q)!=a or any((x-u)**2+(q-v)**2<.2 for u,v in spots): continue
        L=r.uniform(.6,1.15); z.put(T.chain_card(L,seed=i),x,H,q,area=a)
        if i%3: fl=r.uniform(.34,.50); z.put(T._fish(fl,i,('fish_rot','skin_fish')[i%2],gut=i%4==1).rot(0,0,90),x+.05,H-L-.12-fl*.46,q,r.uniform(0,360),area=a)
    # floor: loose slabs, water, slime, drag trails, cracks
    for i,(x,q) in enumerate(((-28.6,-12.0),(-29.2,-6.9),(-32.9,-15.4),(-26.6,-9.0),(-31.4,-6.9))): z.put(A.floor_slab_loose(i),x,0,q,i*67,col=None,area=a)
    for i,(x,q,w) in enumerate(((-27.8,-11.2,1.8),(-26.5,-12.4,1.0),(-28.3,-8.4,1.5),(-30.9,-13.9,1.3),(-33.2,-6.3,1.4),(-26.6,-16.4,1.2),(-29.3,-3.95,1.0))): fd('decal_puddle',x,q,w,w*r.uniform(.7,1),r.uniform(0,360),a=a)
    for i in range(15): x,_,q,yw=z.scatter(a,1,.4,seed=300+i)[0]; fd(('decal_slime','decal_mud','decal_fishguts','decal_blood_old','decal_mud')[i%5],x,q,(w:=r.uniform(.7,1.5)),w,yw,a=a)
    for i,(x,q,yw,L) in enumerate(((-28.0,-9.4,8,2.2),(-29.0,-14.6,96,2.4),(-31.6,-5.2,80,2.2))): fd('decal_blood_drag',x,q,.65,L,yw,a=a)
    # walls: stains, scratches, cracks, rust streaks, algae
    W=[w for w in z.walls(a,1.2)]
    for i in range(30):
        w=W[int(r.integers(len(W)))]; t=r.uniform(.12,.88); p=w['p0']+(w['p1']-w['p0'])*t+w['n']*.8
        if min((p[0]-u)**2+(p[1]-v)**2 for u,v in ((nd.x,BN),(BX,ed.y),(sd.x,BS)))<3.2: continue
        k=('decal_water_stain','decal_scratches','decal_crack_1','decal_water_stain','decal_slime','decal_crack_2','decal_scratches','decal_moss')[i%8]; s=r.uniform(.9,1.7) if 'crack' in k or 'stain' in k else r.uniform(.6,1.0); h=r.uniform(.9,2.5) if 'scr' not in k else r.uniform(.8,1.7)
        try: wd(k,p[0],p[1],w['yaw']+180,h,s*(.75 if 'stain' in k else 1),s,0 if 'stain' in k else r.uniform(-25,25),a)
        except Exception: pass
    for i,(x,q,yf) in enumerate(((-26.4,-9.0,90),(-33.9,-7.2,-90),(-31.0,-4.0,0),(-26.4,-15.8,90),(-34.0,-15.6,-90),(-28.4,-16.3,180))):
        X,Y,Q,yw=wall(x,q,yf,3.0); z.put(PL.algae_drape(1.0+.3*(i%3),1.5+.3*(i%2),i+4),X,H-1.72,Q,yw,area=a)
    for i,(x,q,yf,s) in enumerate(((X0,Q0,45,1.1),(X1,Q0,-45,1.3),(X1,Q1,-135,1.2),(X0,Q1,135,1.0))): z.put(card('cobweb_corner',s,s),x+math.sin(math.radians(yf))*.25,H-s,q+math.cos(math.radians(yf))*.25,yf,area=a)
    # cold corner glow so the south-east isn't dead black
    g=(X1-.05,-8.55); z.light(X1-.45,2.55,-9.0,GREEN,3.0,.12,'A',0,4,'algae',glow=False); 
    z.light(-34.0,2.4,-7.6,TEAL,2.6,.12,'A',0,4,'algae',glow=False)
    heap(('tr_rag_a','tr_leather','tr_bone_b','tr_blade_c','tr_fishbone_b','tr_rag_b'),-29.35,-3.9,.6,4,11); heap(('rock_small_a','rock_small_b','rock_small_c'),cx+.4,cq+1.6,1.1,7,12); heap(('rock_small_b','tr_bone_c','tr_fishbone_a'),-26.3,-11.3,.6,4,13); heap(('tr_fishbone_b','tr_bone_b','rock_small_b'),-28.9,-7.4,.7,4,14)
    for i in range(7): z.fx('drip',r.uniform(-29,-26),H-.02,r.uniform(-16.5,-4),(.05,0,.05),rate=.6)
    z.fx('mist',-27.6,.25,-9.5,(3.6,.5,7),(.5,.8,.7),.6); z.fx('dust',-28,1.8,-14.5,(5,2.6,4),rate=.8); z.fx('dust',-30,1.6,-5.6,(7,2.4,3.4),(1,.8,.5),.8)
    z.mood(a,(.022,.034,.032),3,20,'amb_river',.75); z.sound('drip_cave',-28,2.6,-12.5,.8,3); z.sound('drip_cave',-32,2.6,-5.5,.5,2.5); z.sound('rat_scratch_far',-26,.3,-3.6,.35,2)
    # ================================================================ a17  the secret stash
    a='a17'; H=3.05; x0,q0=P(298,460); x1,q1=P(389,547); cxs,cqs=P(313,503); paths[:]=[[(nd.x,q0),(nd.x,q1)],[(nd.x,ed.y),(x1,ed.y)],[(nd.x,ed.y),(cxs+.6,cqs)]]
    z.put(T.chest_slimy(2),x0+.40,0,cqs,90,area=a); z.solid(x0+.40,0,cqs,.95,.44,.56,90,'wood'); z.solid(x0+.10,.4,cqs,.95,.5,.18,90,'wood')
    z.light(x0+.80,1.05,cqs+.05,(.62,1,.42),2.6,.16,'A',.18,5,'vapour'); z.fx('steam',x0+.45,.42,cqs,(.7,1.2,.4),(.42,.75,.32),.45); z.fx('mist',x0+1.0,.12,cqs,(2.2,.3,2.6),(.38,.75,.32),.6); z.fx('bubbles',x0+.75,.30,cqs,(.25,.1,.8),(.5,1,.3),1); z.sound('stove_hum',x0+.4,.5,cqs,.3,1.2)
    fd('algae' if False else 'decal_slime',x0+1.0,cqs-.1,1.5,1.7,20,a=a); fd('decal_slime',x0+.7,cqs+.95,1.0,.8,200,a=a)
    for n,x,q in (('tr_coin',.95,.2),('tr_coin',1.05,-.15),('tr_coin_silver',.85,-.35),('tr_coin',1.2,.4),('tr_coin_silver',1.3,.05),('tr_coin_silver',.9,.45),('tr_bracelet',1.12,-.42),('tr_coin',1.5,-.3)): z.prop(n,x0+x,None,cqs+q,r.uniform(0,360),area=a)
    # trash heaps
    def trash(x,q,rad,h,seed):
        R=np.random.default_rng(seed); g=grid('leather_old',2*rad,2*rad,10,10,lambda u,v:h*np.clip(1-(np.hypot(u,v)/rad)**1.6,-.1,1)*(1+.4*noise3(np.stack([u*5+seed,v*5,u*0],1)))+.03*noise3(np.stack([u*16,v*16,u*0+seed],1))-.01); m=g
        for i in range(17): t=R.uniform(0,6.28); d=rad*R.random()**.6; u,v=d*math.cos(t),d*math.sin(t); y=h*max(0,1-(d/rad)**1.6); m+=T.rag(('cloth_linen','cloth_blue','leather_old','cloth_green','cloth_sack','cloth_tweed','leather','cloth_red_felt')[i%8],R.uniform(.35,.6),R.uniform(.25,.45),i+seed,.09).rot(R.uniform(-18,18),R.uniform(0,360),R.uniform(-18,18)).move(u,y+.01,v)
        for i,n in enumerate(('tr_blade_a','tr_blade_c','tr_blade_a','tr_bone_a','tr_blade_b','tr_belt')): t=R.uniform(0,6.28); d=rad*R.uniform(.2,.8); m+=prop_mesh(n).rot(R.uniform(-30,30),R.uniform(0,360),R.uniform(20,65)).move(d*math.cos(t),h*max(0,1-(d/rad)**1.6)+.06,d*math.sin(t))
        z.put(m,x,0,q,area=a); solid(x,q,rad*.62,h*.8,surf='cloth')
    trash(x1-.80,q0+.72,.82,.46,3); trash(x0+.72,q1-.62,.66,.34,9)
    heap(('tr_rag_a','tr_blade_b','tr_leather','tr_boot_flat','tr_belt','tr_blade_a','tr_rag_b','tr_helmet'),x1-1.0,q0+1.0,1.1,11,21); heap(('tr_boot','tr_leather','tr_rag_b','tr_blade_c','tr_bone_b','tr_rag_a'),x0+1.0,q1-.9,.95,8,22); heap(('tr_fishbone_a','tr_bone_c','tr_fishskull','tr_skull'),x1-.8,q1-.7,.7,6,23)
    for i,(n,x,q) in enumerate((('tr_hang_big_a',-33.35,-11.55),('tr_hang_big_b',-31.15,-9.05),('tr_hang_big_c',-33.30,-9.35),('tr_hang_big_a',-30.95,-10.95),('tr_hang_hook_b',-32.9,-8.7),('tr_hang_hook_a',-31.6,-11.9))): hang(n,x,q,ceil=H,a=a)
    for i,(x,q) in enumerate(((-33.35,-11.55),(-31.15,-9.05),(-33.3,-9.35),(-30.95,-10.95))): fd('decal_blood_old' if i%2 else 'decal_fishguts',x,q,1.0,1.0,i*77,a=a); z.fx('drip',x,1.0,q,(.05,0,.05),rate=.8)
    z.put(A.broken_block(3,.36),x1-.33,0,ed.y+.95,20,col='box',area=a); z.prop('candle_stub_lit' if 'candle_stub_lit' in PROPS else 'candle_stub',x1-.33,.30,ed.y+.95,0,area=a); z.light(x1-.42,.60,ed.y+.92,FIRE,11,.03,'F',.20,5,'candle'); z.fx('flame',x1-.33,.385,ed.y+.95,(.03,.07,.03))
    for i,(x,q,yf,h,k) in enumerate(((-33.6,-11.2,-90,1.6,'decal_slime'),(-33.4,-9.4,-90,1.9,'decal_water_stain'),(-31.0,-9.3,90,1.5,'decal_scratches'),(-33.4,-11.7,180,1.7,'decal_water_stain'),(-31.3,-8.9,0,1.8,'decal_crack_1'),(-31.2,-11.5,180,1.3,'decal_scratches'),(-33.5,-8.9,0,1.2,'decal_slime'))): wd(k,x,q,yf,h,1.0,1.2,0 if 'stain' in k else r.uniform(-30,30),a)
    for w in z.walls(a,.6): m=(w['p0']+w['p1'])/2; z.put(A.plinth_course(w['len']-.02,.2,.07,seed=int(abs(m[0]*7))),m[0],0,m[1],w['yaw'],area=a)
    for i,(x,q,yf) in enumerate(((x0,q0,45),(x1,q1,-135),(x0,q1,135))): z.put(card('cobweb_corner',.9,.9),x+math.sin(math.radians(yf))*.2,H-.9,q+math.cos(math.radians(yf))*.2,yf,area=a)
    X,Y,Q,yw=wall(-33.6,-10.4,-90,2.2); z.put(PL.algae_drape(1.5,1.3,8),X,H-1.45,Q,yw,area=a); fd('decal_puddle',-31.6,-10.9,1.2,1.0,30,a=a)
    z.mood(a,(.026,.042,.014),2,12,'amb_river',.45); z.sound('drip_cave',-32,2.6,-10.3,.4,2)
    # ================================================================ a18  the drowned corridor
    a='a18'; H=3.05; NX0,NQ0=P(134,262); NX1,NQ1=P(296,296); WX1=P(166,0)[0]; SQ0=P(0,394)[1]; SQ1=P(0,425)[1]; SX1=P(290,0)[0]; mq=(NQ0+NQ1)/2; mx=(NX0+WX1)/2; ms=(SQ0+SQ1)/2; wN=NQ1-NQ0; wW=WX1-NX0; wS=SQ1-SQ0
    paths[:]=[[(NX1,mq),(mx,mq),(mx,ms),(SX1,ms)]]
    for i,x in enumerate((-36.9,-39.3)): z.put(A.rib(wN,H,('vault','flat')[i],.26,seed=i),x,0,mq,90,area=a)
    for i,q in enumerate((-19.2,-16.7)): z.put(A.rib(wW,H,('flat','vault')[i],.26,seed=i+3),mx,0,q,0,area=a)
    for i,x in enumerate((-39.7,-35.75)): z.put(A.rib(wS,H,('vault','flat')[i],.26,seed=i+6),x,0,ms,90,area=a)
    jx=(P(231,0)[0]+P(263,0)[0])/2; z.put(A.arch_portal(1.18,2.22,.42,'stone',4),jx,0,SQ1+.14,0,area=a)
    z.put(A.arch_portal(1.22,2.10,.5,'stone',9,fill=(wN+.1,H)),NX1+.02,0,mq,90,area=a)
    L_=[(172,287,0,1.45),(214,271,4,1.5),(262,288,-3,1.35),(158,322,90,1.4),(142,362,88,1.5),(178,417,2,1.4),(215,401,-4,1.3)]
    for i,(px,py,yw,L) in enumerate(L_): x,q=P(px,py); x=np.clip(x,NX0+.30,None); z.put(T.weed_lump(i,L,.52,.23),x,0,q,yw+(180 if i%3==1 else 0),area=a); z.solid(x,0,q,L*.72,.13,.36,yw,'foliage')
    for i in range(11):         # silt, everywhere, drifted against the walls
        t=i/10*21; x,q=(NX1-t,mq) if t<6.9 else (mx,mq+(t-6.9)) if t<13 else (mx+(t-13),ms); fd('decal_mud',x+r.uniform(-.2,.2),q+r.uniform(-.2,.2),1.5,1.5,r.uniform(0,360),a=a)
    for w in z.walls(a,.5):     # mud banks along the walls instead of a hard edge
        n=max(1,int(w['len']/1.3)); t=(w['p1']-w['p0'])/w['len']
        for j in range(n):
            c=w['p0']+t*w['len']*(j+.5)/n; ln=w['len']/n+.12; sd_=float(r.uniform(0,50)); g=quad('mud_floor',(-ln/2,0,.34),(ln/2,0,.34),(ln/2,0,0),(-ln/2,0,0),7,4).map(lambda v,s=sd_:np.stack([v[:,0],np.where(v[:,2]>.335,-.01,(.11+.07*noise3(np.stack([v[:,0]*2+s,v[:,2],v[:,0]*0],1)))*np.clip(1-v[:,2]/.34,0,1)**1.3+.012*noise3(np.stack([v[:,0]*9+s,v[:,2]*9,v[:,0]*0],1))),v[:,2]*(1+.35*noise3(np.stack([v[:,0]*3+s,v[:,0]*0,v[:,0]*0],1)))],1)); z.put(g,c[0],0,c[1],w['yaw'],area=a)
    for i,(x,q,yw,L) in enumerate(((-37.6,mq,90,2.6),(-40.2,mq+.1,90,2.2),(mx+.05,-17.8,0,2.6),(-38.6,ms,92,2.2))): fd('decal_blood_drag',x,q,.7,L,yw,a=a); fd('decal_puddle',x+.3,q-.1,.8,1.5,yw,a=a)
    torch(mx,-17.95,90,1.62,5.5,'dying_torch',5); z.light(NX0+.45,2.1,NQ0+.45,ICE,4.4,.12,'A',0,5,'seep',glow=False); z.fx('drip',NX0+.4,H-.02,NQ0+.4,(.15,0,.15),rate=2); z.fx('drip',-37.8,H-.02,mq+.2,(.1,0,.1),rate=1.1); z.fx('drip',mx,H-.02,-15.4,(.1,0,.1),rate=1.2); z.fx('drip',-36.2,H-.02,ms,(.1,0,.1))
    z.light(-36.6,1.9,ms-.2,TEAL,2.2,.10,'A',0,4,'mosslight',glow=False); RT.moss_patches(z,a,7,9,glow=True,size=(.12,.30),where='wall|ceil'); z.light(-39.3,.75,ms+.3,TEAL,2.6,.10,'A',0,4,'weedglow',glow=False); z.light(NX1-.8,1.9,mq,COLD,5.6,.15,'A',0,6,'riverlight',glow=False)
    for i,(x,q,yf,h) in enumerate(((-36.0,mq,180,1.2),(-38.2,mq,0,1.4),(-41,mq,-90,1.5),(mx,-18.6,-90,1.1),(mx,-15.9,90,1.3),(mx,-14.8,180-180,1.6),(-38.5,ms,180,1.2),(-35.3,ms,0,1.4),(-37.6,mq,180,1.9),(mx,-17.0,-90,1.8))): wd(('decal_water_stain','decal_slime','decal_scratches','decal_moss')[i%4],x,q,yf,h,.9,1.2,0 if i%4==0 else r.uniform(-20,20),a)
    X,Y,Q,yw=wall(mx,mq,-90,2); z.put(PL.algae_drape(1.2,1.8,3),X,H-1.95,Q,yw,area=a); X,Y,Q,yw=wall(-38.0,ms,180,2); z.put(PL.algae_drape(1.0,1.3,6),X,H-1.5,Q,yw,area=a)
    z.put(RT.root_hang(.8,2,7),-40.6,H,mq+.3,area=a); z.put(RT.root_hang(.6,6,6),mx+.4,H,-16.0,area=a)
    heap(('tr_bone_a','rock_small_b','tr_bone_b','tr_wood_b'),-38.2,mq,.9,5,31,mind=.25); heap(('tr_bone_c','rock_small_a','tr_boot_flat','tr_jawbone'),mx,-15.6,.8,5,32); heap(('tr_belt','tr_bone_b','rock_small_b'),-36.4,ms,.7,4,33); heap(('tr_wood_a','tr_fishbone_b','tr_bone_b','rock_small_b'),-35.6,mq,.7,4,34)
    z.fx('mist',-37.5,.2,mq,(6,.5,1.3),COLD,.9); z.fx('mist',mx,.2,-17.8,(1.3,.5,5),(.5,.8,.8),.9); z.mood(a,(.018,.036,.038),1.2,11,'amb_river',.7); z.sound('drip_cave',mx,2.4,mq,.9,2.5); z.sound('drip_cave',-37,2.4,ms,.6,2.5)
    # ================================================================ a19  ghoul bay
    a='a19'
    def shoal(px,py,ux,uq,w,L,y0,sl,area,seed):           # gentle sand bank running down under the water, so you can always walk out
        n0=np.array([ux,uq])/math.hypot(ux,uq); t0=np.array([-n0[1],n0[0]]); x,q=P(px,py)
        def fn(v): s=v[:,2]+L/2; e=np.abs(v[:,0])/(w/2); y=y0-sl*s-.55*np.clip(e-.62,0,1)**1.5*3-.05+.05*noise3(np.stack([v[:,0]*1.4+seed,s*1.4,s*0],1)); c=np.array([x,q])+t0*v[:,0:1]+n0*s[:,None]; return np.stack([c[:,0],np.maximum(y,-3.25),c[:,1]],1)
        m=grid('sand_floor',w,L,12,14).map(fn); v,f,u=m.parts['sand_floor']; T_=v[f]
        if np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])[:,1].sum()<0: m=m.flip()
        z.shell(m,area)
    shoal(350,287,.27,-.96,3.0,3.8,-.27,.72,'a19',1)
    paths[:]=[[P(298,279),P(340,292),P(380,300),P(430,301)]]
    wx,wq=P(366,297); z.put(T.plate_wreck(1).rot(0,0,0),wx,z.floor(wx,wq)-.0,wq-.05,8,rx=9,area=a); fdrape('decal_blood_old',wx-.1,wq,1.7,1.5,20,a); fdrape('decal_blood_drag',*P(336,288),.9,2.3,-80,a); fdrape('decal_blood_old',*P(415,300),1.2,1.1,70,a); fdrape('decal_blood_drag',*P(405,303),.7,1.7,95,a); fdrape('decal_mud',*P(310,281),1.6,1.4,10,a)
    for n,px,py in (('tr_helmet',384,304),('tr_gauntlet',352,291),('tr_pauldron',377,311),('tr_blade_a',349,303),('tr_boot_flat',392,296)): z.prop(n,*[(c:=P(px,py))[0],None,c[1]],r.uniform(0,360),area=a)
    lx,lq=P(352,300); ly=z.floor(lx,lq); z.prop('lantern_iron',lx,ly,lq,30,area=a); z.light(lx+.02,ly+.42,lq-.02,FIRE,9,.05,'F',.35,6,'lantern'); z.fx('flame',lx,ly+.10,lq,(.03,.07,.03))
    # eastern pile of bones and driftwood, treasure half buried
    ex_,eq=P(441,302); ey_=z.floor(ex_,eq); m=T.bone_heap(.62,.34,7,5,16,16).remat('fish_rot','sand_floor')
    for i in range(9): q=T.root('wood_grey',[(-.5,0,0),(-.1,.06*(i%3),.06),(.5,.02,-.03)],.045-.002*i,.016,i,9,6,.3); m+=q.rot(r.uniform(-16,16),i*40+r.uniform(-14,14),r.uniform(-24,24)).move(r.uniform(-.22,.22),.14+.035*i,r.uniform(-.2,.2))
    m+=ribcage(.42,3).rot(10,40,16).move(-.30,.20,.22)+skull_lo(1,420,front=False,jaw=False).rot(-14,200,8).move(-.42,.17,-.18)+skull_lo(2,420,front=False,jaw=True).rot(-10,235,-12).move(.02,.46,.05)
    z.put(m,ex_,ey_-.10,eq,0,rx=12,area=a); solid(ex_,eq,.42,.45,ey_-.05,'wood')
    def by(dx,dq,n,yw,up=0,**k): x,q=ex_+dx,eq+dq; z.prop(n,x,z.floor(x,q)+up,q,yw,area=a,**k)
    by(-.75,.02,'tr_sack',60,.0); by(-.62,-.32,'tr_dagger_crystal',35,.03,rz=14); by(-.55,.28,'tr_ruby',0,.02); by(-.95,-.15,'tr_coin',0); by(-.88,.20,'tr_coin',0); by(-1.05,.05,'tr_coin',0); by(-.8,-.42,'tr_coin_silver',0); by(-.45,-.55,'tr_skull',200); by(-1.1,-.4,'tr_bone_a',30); by(-1.3,.22,'tr_wood_a',60); by(-1.55,-.35,'tr_wood_b',120); by(-1.4,-.05,'tr_bone_c',10)
    z.light(ex_-.55,ey_+.42,eq-.35,(.5,.75,1),1.4,.03,'A',.14,2,'dagger')
    px_,pq=P(383,281); py_=z.floor(px_,pq); z.put(T.post_moor(1.0,2),px_,py_,pq,20,rx=-6,col=None,area=a); solid(px_,pq,.10,1.0,py_,'wood')
    bx,bq=P(424,238); rp=spline([(px_+.03,py_+.66,pq),(px_+.35,py_+.18,pq-.45),(px_+.62,-1.42,pq-.95),(px_+1.0,-1.62,pq-1.25),(bx-1.42*.92,-1.60,bq-1.42*.10),(bx-1.30,-1.30,bq-.13)],22); z.put(tube('rope',rp,.013,5),0,0,0,area=a); z.trigger('boat',p=[bx,-1.55,bq],yaw=84)
    fdrape('riverweed',*P(330,268),.6,1.2,70,a); fdrape('riverweed',*P(397,279),.5,1.1,110,a)
    heap(('tr_bone_b','rock_small_b','tr_wood_b','tr_bone_a','rock_small_a','tr_fishbone_a','tr_skull_jaw','tr_wood_a'),*P(395,300),1.5,13,41,free=False); heap(('tr_bone_c','rock_small_b','tr_rag_b','tr_plank'),*P(325,275),.6,5,42)
    K.pebble_scatter(z,a,90,3); K.stalactite_field(z,a,22,5,.12,.5,mites=.15); RT.cards_on_surface(z,a,'algae_hang',14,(.3,.7),'ceil|wall',3); RT.moss_patches(z,a,7,4,glow=True,size=(.12,.34),where='wall|ceil')
    for i,(px,py,s) in enumerate(((318,300,.34),(408,317,.45),(470,300,.42),(336,305,.28))): x,q=P(px,py); z.put(K.rock_big(i+20,s,'cave_wet',220),x,z.floor(x,q)-.06,q,i*80,col='box',area=a)
    z.light(*[(c:=P(330,258))[0],1.0,c[1]],COLD,9,.2,'A',0,8,'river',glow=False); z.light(*[(c:=P(430,276))[0],.8,c[1]],COLD,8,.2,'A',0,7,'river',glow=False)
    z.fx('mist',-30.5,-.9,-22.2,(8,.7,2.4),COLD,1.0); z.fx('drip',-31,2.1,-20.6,(.4,0,.4)); z.fx('drip',-28.6,2.0,-20.4,(.4,0,.4)); z.mood(a,(.020,.058,.062),2.5,22,'amb_river',.55); z.sound('river_rush',-30,-1.4,-23,.9,3.5)
    # ================================================================ a20  troglodyte fishing bay
    a='a20'; mx2=P(571,0)[0]; paths[:]=[[(mx2,P(0,488)[1]),(mx2,P(0,380)[1]),P(580,350)]]
    shoal(577,366,.05,-1,2.5,3.7,-.30,.70,'a20',2)
    z.put(A.arch_portal(1.16,2.02,.5,'cave',3),(P(555,0)[0]+P(586,0)[0])/2,0,P(0,488)[1]-.12,0,area=a)
    wdrape('chalk_feed',mx2+.15,1.32,P(0,437)[1],-90,2.15,.81,14,.012,a); wdrape('decal_dust',mx2+.15,1.28,P(0,418)[1],-90,.8,.6,8,.02,a); fdrape('decal_dust',mx2-.45,P(0,437)[1],.6,.9,0,a)
    cl=(mx2-.30,P(0,456)[1]); 
    z.prop('candle_stub',mx2-.50,None,P(0,425)[1],0,area=a); z.light(mx2-.36,.34,P(0,425)[1],FIRE,3.6,.03,'F',.22,3.5,'candle'); z.fx('flame',mx2-.50,.075,P(0,425)[1],(.03,.07,.03))
    rx_,rq=P(566,363); z.put(T.rod_stand(2),rx_+.05,z.floor(rx_,rq)-.05,rq-.15,180,area=a)
    lx,lq=P(594,352); ly=z.floor(lx-.15,lq+.1); z.put(K.rock_big(31,.42,'cave_wet',220),lx,ly-.1,lq+.05,0,col='box',area=a); z.prop('lantern_brass' if 'lantern_brass' in PROPS else 'lantern_iron',lx-.05,ly+.24,lq+.03,0,area=a); z.light(lx-.10,ly+.72,lq,FIRE,13,.06,'F',.42,7,'lantern'); z.fx('flame',lx-.05,ly+.33,lq+.03,(.03,.07,.03))
    for i,(px,py) in enumerate(((566,372),(576,366),(582,378),(570,390),(578,402))): x,q=P(px,py); hang(('tr_hang_short_hook','tr_hang_short_fish')[i%2],x,q,ceil=z.ceil(x,q)+.03,a=a,st=False)
    for i,(px,py,w,k) in enumerate(((572,372,1.2,'decal_fishguts'),(579,358,1.0,'decal_blood_old'),(568,400,1.1,'decal_puddle'),(573,455,1.2,'decal_mud'),(576,385,.8,'decal_slime'),(570,428,1.0,'decal_puddle'))): fdrape(k,*P(px,py),w,w,i*50,a)
    heap(('tr_fish_rot_b','tr_fishbone_a','tr_fish_head','tr_hook_loose','tr_fishbone_b','tr_fishskull','tr_float','tr_blade_b','rock_small_b','tr_fish_rot_a'),*P(574,372),1.0,14,51,free=False,mind=.13); z.prop('tr_cage',*[(c:=P(561,392))[0],None,c[1]],85,area=a); z.prop('tr_bucket_guts',*[(c:=P(583,364))[0],None,c[1]],20,area=a); z.prop('stool_small',*[(c:=P(583,356))[0],None,c[1]],20,area=a); z.prop('tr_float',*[(c:=P(561,381))[0],None,c[1]],0,area=a)
    wdrape('net_fishing',mx2,1.25,P(0,378)[1],-90,1.5,1.3,8,.05,a); K.pebble_scatter(z,a,50,7); K.stalactite_field(z,a,12,9,.10,.35,mites=0); RT.cards_on_surface(z,a,'algae_hang',9,(.25,.55),'ceil|wall',8); RT.moss_patches(z,a,5,6,glow=True,size=(.10,.26),where='wall|ceil'); RT.cards_on_surface(z,a,'roots_hang_1',5,(.3,.6),'ceil',12)
    z.light(*[(c:=P(578,330))[0],.7,c[1]],COLD,8,.2,'A',0,7,'river',glow=False); z.light(mx2,1.75,P(0,470)[1],TEAL,1.8,.1,'A',0,3.5,'moss',glow=False)
    z.fx('mist',*[(c:=P(578,334))[0],-.8,c[1]],(2.6,.7,2),COLD,1.2); z.fx('drip',mx2,2.0,P(0,410)[1],(.3,0,.8)); z.mood(a,(.020,.050,.052),2,18,'amb_river',.5); z.sound('river_rush',*[(c:=P(580,325))[0],-1.3,c[1]],.8,3)
    # ================================================================ c20  east passage
    a='c20'; H=3.05; cq0,cq1=P(0,488)[1],P(0,520)[1]; mc=(cq0+cq1)/2; w=cq1-cq0; lx=(P(651,0)[0]+P(683,0)[0])/2; paths[:]=[[(P(496,0)[0],mc),(lx,mc),(lx,P(0,585)[1])]]
    for i,x in enumerate((-23.3,-18.6)): z.put(A.rib(w,H,('flat','vault')[i],.26,seed=i+11),x,0,mc,90,area=a)
    z.put(A.rib(1.52,H,'flat',.26,seed=15),lx,0,-8.2,0,area=a)
    fx_=P(620,0)[0]; bl=A.block('stone_wall',.34,1.62,.30,.03,3,.012,seg=3,chip=.05) if hasattr(A,'block') else box('stone_wall',.34,1.6,.3,.03)
    z.put(bl,fx_-.15,.02,cq0+.52,12,rx=-24,rz=5,area=a); z.solid(fx_-.12,0,cq0+.28,.42,1.4,.44,12); z.put(A.rubble_pile(.52,5,h=.30),fx_+.5,0,cq0+.40,0,col='mesh',area=a,surface='stone'); z.put(A.broken_block(5,.42),fx_-.75,0,cq0+.27,30,col='box',area=a); z.put(A.broken_block(1,.3),fx_-.1,0,cq1-.2,70,col='box',area=a)
    z.put(RT.root_hang(1.15,4,10,spread=.3),fx_,H,cq0+.45,area=a); z.put(RT.root_hang(.75,8,7,spread=.22),fx_-.8,H,mc,area=a); X,Y,Q,yw=wall(fx_+.2,mc,180,1.5); z.put(RT.root_drape(1.7,2.5,4),X,.5,Q,yw,area=a); wd('decal_crack_2',fx_,mc,180,2.3,1.6,1.6,0,a)
    torch(lx,mc+.10,90,1.70,9.5,'torch_corner'); z.light(-24.2,2.3,mc-.3,TEAL,2.6,.1,'A',0,4,'moss',glow=False); RT.moss_patches(z,a,9,3,glow=False,size=(.15,.42),where='wall|floor'); RT.moss_patches(z,a,4,5,glow=True,size=(.12,.25),where='wall|ceil',box=(-25,-11.1,-22.8,-9.4))
    for i,(x,q,s,k) in enumerate(((-23.9,mc,1.3,'decal_puddle'),(-21.6,mc+.2,1.5,'decal_puddle'),(-19.4,mc,1.2,'decal_puddle'),(lx,-8.9,1.2,'decal_puddle'),(-22.6,mc,1.2,'decal_mud'),(lx,-7.4,1.1,'decal_mud'),(-20.4,mc,1.1,'decal_bootprints'),(-24.3,mc+.1,1.0,'decal_fishguts'))): fd(k,x,q,s,s*(1 if 'boot' not in k else 1.8),r.uniform(0,360) if 'boot' not in k else 90,a=a)
    for i,(x,q,yf,h) in enumerate(((-24.4,mc,180,1.6),(-22.4,mc,0,1.4),(-20.3,mc,0,1.7),(-17.9,mc,0,1.5),(lx,-8.7,-90,1.4),(lx,-7.1,90,1.6),(-19.0,mc,180,1.4))): wd(('decal_water_stain','decal_moss','decal_crack_1','decal_water_stain','decal_slime')[i%5],x,q,yf,h,1.0,1.3,0 if i%5 in(0,3) else r.uniform(-20,20),a)
    for i,w_ in enumerate(z.walls(a,.8)): m=(w_['p0']+w_['p1'])/2; z.put(A.plinth_course(min(w_['len']-.02,2.6),.2,.07,seed=i+40),m[0],0,m[1],w_['yaw'],area=a)
    heap(('rock_small_a','rock_small_b','tr_bone_b','tr_fishbone_b'),fx_+.3,cq0+.7,.8,6,61); heap(('tr_fishbone_a','tr_fish_head','tr_bone_c','rock_small_b'),-24.2,mc,.7,4,62); heap(('tr_bone_a','rock_small_c','root_piece','rock_small_b'),lx,-7.6,.8,4,63)
    X,Q=P(683,488); z.put(card('cobweb_corner',.8,.8),X-.2,H-.8,Q+.2,-45,area=a); z.fx('drip',-21.6,H-.02,mc+.2,(.1,0,.1),rate=1.4); z.fx('drip',-23.9,H-.02,mc,(.1,0,.1)); z.fx('dust',-19,1.5,mc,(5,2,1.2),(1,.8,.6),.7); z.mood(a,(.024,.034,.032),2.5,15,'amb_river',.7); z.sound('drip_cave',-21.6,2.4,mc,.7,2.5)
    # ================================================================ riverW
    river(z,T,A,K,RT,PL,r,solid)
pi_=math.pi
def river(z,T,A,K,RT,PL,r,solid):
    from props._kit import skull_lo
    a='riverW'; WY=-1.55; C=np.array([P(*p) for p in [(112,138),(180,160),(240,182),(300,200),(360,220),(420,240),(470,254),(520,265),(570,282),(620,300),(670,328),(720,355),(780,362),(840,370),(890,376),(935,378)]]); sg=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); TL=sg[-1]
    def at(s): p=np.array([np.interp(s,sg,C[:,i]) for i in (0,1)]); q=np.array([np.interp(s+.4,sg,C[:,i]) for i in (0,1)])-np.array([np.interp(s-.4,sg,C[:,i]) for i in (0,1)]); return p,q/np.linalg.norm(q)
    def side(s,sd,h):          # point on the wall: sd=+1 right bank going downstream (south), -1 north
        p,t=at(s); n=np.array([-t[1],t[0]])*sd; ht,q,nn,ds=RT.rays(np.array([[p[0],h,p[1]]]),np.array([[n[0],0,n[1]]])); return q[0],nn[0],float(ds[0]),t
    # the two ends: culvert grate downstream, rockfall upstream
    ex,eq=P(938,378); z.put(T.culvert(3.9,4.1,1),ex,-3.0,eq,-90,area=a); z.solid(ex+.05,-3.2,eq,5.2,6.4,.5,90)
    for i,(dq,y,s) in enumerate(((-2.35,-3.0,1.5),(2.35,-3.0,1.4),(-2.5,-1.7,1.2),(2.55,-1.8,1.1),(-2.2,1.1,.9),(2.2,1.0,.9))): z.put(K.rock_big(i+3,s,'cave_wet',240),ex-.15,y,eq+dq,i*50,area=a)
    z.light(ex-1.5,.2,eq,(.35,.75,1),7,.25,'A',0,9,'grate',glow=False); z.fx('mist',ex-2.0,-1.2,eq,(3.5,1.0,4),COLD,1.1)
    wx,wq=P(104,136); p,t=at(0.4); yw=yaw_to(*t); nrm=np.array([-t[1],t[0]])
    for i,(o,y,d,s) in enumerate(((-1.75,-3.2,0,1.9),(1.7,-3.2,.1,1.8),(0,-3.4,-.35,2.0),(-1.0,-2.2,-.25,1.5),(1.05,-2.2,-.2,1.6),(-1.8,-1.2,0,1.5),(1.75,-1.1,-.05,1.5),(-1.35,.4,-.1,1.3),(1.45,.35,-.1,1.4),(.1,1.35,-.1,1.7),(-.85,1.9,-.2,1.2),(.95,1.9,-.2,1.2),(.7,-1.95,.55,.8),(-.8,-2.0,.6,.7),(-.1,-2.6,.9,1.0))): c=np.array([wx,wq])+nrm*o+t*(d+.15); z.put(K.rock_big(i+40,s,'cave_wet',240),c[0],y,c[1],i*67,area=a)
    c=np.array([wx,wq])+t*.35; z.put(A.iron_grate(1.9,2.3,3,bars=8).scale(1,1,1.8),c[0],-1.55,c[1],yw,rz=4,area=a); z.solid(c[0]-t[0]*.1,-3.2,c[1]-t[1]*.1,5.4,6.4,.6,yw); z.light(c[0]+t[0]*1.4,.3,c[1]+t[1]*1.4,TEAL,4.5,.2,'A',0,7,'west',glow=False); z.fx('mist',c[0]+t[0]*1.6,-1.1,c[1]+t[1]*1.6,(3,.9,3.4),COLD,1.0)
    z.put(T.culvert.__globals__['chain_card'](1.6,.12,3),c[0]+.5,1.0,c[1]+.35,area=a)
    # cold lights along the water: crystals and fungi in turn, far apart so the river keeps its rhythm of dark and glitter
    ls=[(3.6,-1,.1,'x'),(7.6,1,-.5,'f'),(11.4,-1,.6,'x'),(15.4,-1,-.35,'f'),(19.0,-1,.75,'x'),(22.8,-1,-.4,'f'),(26.4,-1,.55,'x'),(29.8,1,.1,'x'),(32.4,-1,-.45,'f'),(36.0,1,.2,'x')]
    for i,(s,sd,h,k) in enumerate(ls):
        if s>TL-1: continue
        q,n,ds,t=side(s,sd,h)
        if ds>3.6: print('  river light',s,'fell into a side passage'); continue
        yw=yaw_to(n[0],n[2]); nn=np.array([n[0],0,n[2]]); nn/=np.linalg.norm(nn)+1e-9; tt=np.array([nn[2],0,-nn[0]])
        led=K.ledge_rock(1.7+.3*(i%3),.62,.40,i,'cave_wet'); z.put(led,q[0]-nn[0]*.12,h-.42,q[2]-nn[2]*.12,yw,col='mesh',area=a)
        if k=='x':
            for j,(o,sz) in enumerate(((0,.62),(.42,.36),(-.46,.42))): z.put(K.crystal_cluster(i*3+j,sz,5 if j else 9),q[0]+tt[0]*o+nn[0]*.16,h-.08,q[2]+tt[2]*o+nn[2]*.16,yw+j*50,rx=24,area=a)
            col=(ICE,COLD,(.30,.70,1))[i%3]; z.light(q[0]+nn[0]*.75,h+.35,q[2]+nn[2]*.75,col,9.5,.18,'A',.22,9,'crystal'); z.fx('motes',q[0]+nn[0]*.6,h+.4,q[2]+nn[2]*.6,(1.6,1.2,1.6),(.5,.8,1),.6)
        else:
            for j in range(4): o=-.55+.36*j; z.put(PL.mushroom_cluster(i*5+j,'glow',5,1.35 if j%2 else 1.0,.18),q[0]+tt[0]*o+nn[0]*.20,h-.05,q[2]+tt[2]*o+nn[2]*.20,j*70,area=a)
            for j in range(3): z.put(PL.mushroom_shelf(i+j,5,.20),q[0]+tt[0]*(-.4+.4*j)-nn[0]*.02,h+.25+.22*(j%2),q[2]+tt[2]*(-.4+.4*j)-nn[2]*.02,yw,area=a)
            z.light(q[0]+nn[0]*.70,h+.30,q[2]+nn[2]*.70,(TEAL,(.35,1,.55))[i%2],7.5,.16,'A',.18,8,'fungi'); z.fx('fireflies',q[0]+nn[0]*.8,h+.4,q[2]+nn[2]*.8,(1.8,1.2,1.8),(.4,1,.6),.5)
    # boulders at the banks and a natural arch half way
    pr=np.random.default_rng(5); bays=[P(385,262),P(350,250),P(577,335),P(424,238)]
    for i in range(22):
        s=1.8+(TL-3.6)*i/21; sd=(-1)**i; q,n,_,t=side(s,sd,-2.2); 
        if any(math.hypot(q[0]-b[0],q[2]-b[1])<2.6 for b in bays) and sd>0: continue
        sz=pr.uniform(.55,1.15); z.put(K.rock_big(60+i%9,sz,'cave_wet',220,squash=pr.uniform(.8,1.35)),q[0]+n[0]*sz*.12,-3.05+pr.uniform(0,.5),q[2]+n[2]*sz*.12,pr.uniform(0,360),col='mesh',area=a)
    s=26.8; p,t=at(s); q0,n0,_,_=side(s,-1,1.3); q1,n1,_,_=side(s+.5,1,1.0); arch=T.sculpt('cave_wet',lambda p_:sd_capsule(p_*[1,1,1]-np.stack([p_[:,0]*0,.42*np.cos(np.clip(p_[:,0]/2.3,-1,1)*pi_/2),p_[:,0]*0],1),(-2.6,0,0),(2.6,0,0),.42)-.13*fbm(p_*1.7,3)-.20*np.clip(np.abs(p_[:,0])-1.3,0,2),(-3,-1,-1),(3,1.4,1),.09,900) if True else Mesh(); L=np.linalg.norm(q1-q0); z.put(arch.scale(L/4.6,1,1.25),(q0[0]+q1[0])/2,1.15,(q0[2]+q1[2])/2,math.degrees(math.atan2(-(q1[2]-q0[2]),q1[0]-q0[0])),area=a)
    # reeds, weed, algae along the waterline; dripstone above
    for i in range(20):
        s=pr.uniform(1.5,TL-1.5); sd=pr.choice([-1,1]); q,n,_,t=side(s,sd,-2.4); o=pr.uniform(.2,.6); z.put(PL.weed_river(i%6,pr.uniform(1.25,1.75),6),q[0]+n[0]*o,-3.02,q[2]+n[2]*o,math.degrees(math.atan2(-t[1],t[0])),area=a)
    RT.cards_on_surface(z,a,'algae_hang',46,(.4,1.1),'wall',21,mind=.5,ymin=1.3,ymax=3.6); RT.cards_on_surface(z,a,['moss_hang','roots_hang_2','algae_hang'],26,(.4,1.2),'ceil',22,mind=.6); RT.moss_patches(z,a,16,7,glow=False,size=(.3,.8),where='wall'); RT.moss_patches(z,a,9,8,glow=True,size=(.14,.36),where='wall|ceil')
    K.stalactite_field(z,a,34,3,.35,1.7,mites=0,low=False,thick=1.35); K.flowstone_on_walls(z,a,16,4,(.05,.13)); K.crystals_on_surface(z,a,7,6,(.10,.26),'wall|ceil')
    # wreckage caught on the ledges
    for i,(s,sd,h) in enumerate(((5.5,1,-1.35),(13.4,-1,-1.30),(21.4,-1,-1.32),(30.6,1,-1.35))):
        q,n,_,t=side(s,sd,h); nn=np.array([n[0],0,n[2]]); nn/=np.linalg.norm(nn)+1e-9; yw=yaw_to(*nn[[0,2]]); z.put(K.ledge_rock(2.0,.95,.5,30+i,'cave_wet'),q[0]-nn[0]*.1,h-.5,q[2]-nn[2]*.1,yw,col='mesh',area=a); c=q+nn*.42; tt=np.array([nn[2],0,-nn[0]])
        if i==0: z.put(T.barrel(seed=21,lid=False,broken=True).rot(0,0,84),c[0],h+.24,c[2],yw+20,area=a)
        elif i==1: z.put(skull_lo(5,420,front=False).rot(-10,20,8),c[0],h+.10,c[2],yw,area=a); z.put(T.ribcage(.34,2).rot(8,30,0),c[0]+tt[0]*.4,h-.02,c[2]+tt[2]*.4,yw,area=a)
        elif i==2: z.put(T.oar(1.6),c[0],h+.02,c[2],yw+12,rz=5,area=a); z.put(T.rag('net_fishing',.9,.7,3,.1),c[0]+tt[0]*.4,h+.01,c[2]+tt[2]*.4,yw,area=a)
        else: z.put(T.tr_cage(),c[0],h+.01,c[2],yw+15,area=a); z.put(T.tr_wood_a(),c[0]-tt[0]*.5,h+.03,c[2]-tt[2]*.5,yw+70,area=a)
    for s in np.linspace(2.5,TL-2.5,7): p,t=at(s); z.fx('mist',p[0],-1.25,p[1],(5.6,.6,2.6),COLD,.9)
    for s in np.linspace(4,TL-4,6): p,t=at(s); z.fx('drip',p[0]+r.uniform(-1,1),1.9,p[1]+r.uniform(-.8,.8),(.6,0,.6),rate=1.2)
    for s in (4,13,22,31): p,t=at(s); z.sound('river_rush' if s%2 else 'river_rush_far',p[0],WY+.1,p[1],1.0,4.5)
    z.mood(a,(.018,.060,.070),4,34,'amb_river',.8)
    # ================================================================ finish
    from zones._crit import retile, calm_moss, unstretch
    retile(z,('a18','c20'),1.6); retile(z,'a20',1.9); retile(z,'a17',1.35); calm_moss(z); unstretch(z)
