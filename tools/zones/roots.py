"""roots: bottom of the shaft, junction, grabbing roots, faces of the deep, long sandy tunnel.
Cold dusk blue from the hole, toxic moss green in the east, violet magic in the north, tiny warm candles between."""
from holelib import *; from holelib.world import *
COOL=(.30,.52,1.0); GREEN=(.40,1.0,.28); TEAL=(.25,.95,.70); VIO=(.62,.32,1.0); FIRE=(1,.55,.22)
def doll(seed=0):
    """home-made rag doll lying on its back, head -z, .27 long"""
    m=sphere('cloth_linen',.042,10,7,1.05).move(0,-.01,-.095); m+=lathe('cloth_red_felt',[(0,0),(.052,.0),(.056,.01),(.040,.06),(.024,.105),(0,.11)],10).rot(-90,0,0).scale(1,.62,1).move(0,.034,.045)
    for s in(-1,1):
        m+=tube('cloth_linen',[(s*.022,.036,-.045),(s*.065,.030,-.030),(s*.10,.018,.005+.02*s)],[.012,.012,.014],6); m+=tube('cloth_linen',[(s*.020,.030,.04),(s*.026,.026,.09),(s*.032,.018,.135)],[.014,.013,.015],6); m+=cyl('coal',.0075,.004,8).move(s*.015,.0745,-.10)
    for i in range(9): a=-1.4+i*.35; m+=tube('hair_ginger',[(math.sin(a)*.03,.05,-.12),(math.sin(a)*.055,.035,-.135),(math.sin(a)*.07,.012,-.115)],[.006,.005,.002],4)
    return m
def lite(m,keep):
    """fewer triangles for the small faces"""
    import fast_simplification as fs
    o=Mesh()
    for mt,(v,f,u) in m.parts.items():
        if len(f)<200: o.add(mt,v,f,u); continue
        key=np.round(v*4000).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V,F=fs.simplify(v[fi].astype(np.float32),inv.ravel()[f].astype(np.int32),target_reduction=1-keep,agg=3); o+=Mesh().add(mt,V,F,np.zeros((len(V),2))).boxuv()
    return o
def build(z):
    from zones._rw import Kit,heapmesh,sin,cos
    import props.roots as RT, props.plants as PL, props.statues as ST, props.arch as A, props.rocks as RK, props.dungeon as D, props.books_light as BL, props.trogs as TG
    k=Kit(z,3); r=k.r; pt=lambda px,py,y=1.:np.array([P(px,py)[0],y,P(px,py)[1]]); dv=lambda yw,p=0:np.array([sin(yw)*cos(p),sin(p),cos(yw)*cos(p)])
    # ================================================================ a1  bottom of the shaft
    a='a1'; sx,sz=P(*WD.SHAFT['px'])
    z.light(sx,5.75,sz,COOL,190,.22,'A',0,9,'dusk',glow=False); z.light(sx+.05,2.75,sz,(.24,.44,1),15,.25,'A',0,6,'dusk2',glow=False)
    z.fx('shaft',sx,5.9,sz,(1.15,5.8,1.15),(1.3,2.1,3.4),2); z.fx('falling_leaves',sx,2.4,sz,(.9,4.2,.9),rate=1.5); z.fx('motes',sx,1.5,sz,(1.5,2.8,1.5),(.6,.8,1),1.6); z.fx('dust',sx+.6,1.2,sz-.2,(3.4,2,3),(.6,.8,1),.8); z.fx('drip',sx+.3,5.4,sz+.2,(.2,0,.2),rate=.5)
    z.put(RT.root_ladder(6.2,3,.62,'root_bark',270),sx,0,sz,0,area=a)
    z.put(heapmesh('leaf_litter',1.02,.90,.11,2,15),sx+.03,z.floor(sx,sz)-.012,sz,0,area=a)
    for i in range(16):
        t=r.uniform(0,6.28); d=1.25*r.random()**.6; k.floor('decal_leaves',sx+d*math.cos(t),sz+d*math.sin(t)*.85,w:=r.uniform(.45,.9),w,r.uniform(0,360),a,4,.02)
    for i,(px,py,h) in enumerate(((122,1262,.44),(127,1291,.36),(150,1249,.40),(163,1262,.26))): z.put(PL.fern(i,h),*(lambda c:(c[0],z.floor(c[0],c[2])-.02,c[2]))(pt(px,py)),i*70,area=a)
    for i,(px,py) in enumerate(((112,1262),(113,1287),(146,1236),(178,1246),(157,1306),(182,1291))): c=pt(px,py); z.put(PL.grass_patch(.28,9,i,.22),c[0],z.floor(c[0],c[2])-.02,c[2],i*50,area=a)
    # THE root: comes out of the south-west wall, runs along the south side, climbs out through the east wall
    W=[pt(99,1290,.30),pt(110,1301,.24),pt(126,1304.5,.27),pt(142,1304,.31),pt(158,1300,.36),pt(172,1291,.60),pt(183,1279,1.15),pt(194,1268,1.75),pt(206,1262,2.15)]
    Q=spline(W,34); u=np.linspace(0,1,34); big=RT.limb('root_bark',Q,.235-.10*u**1.6+.012*np.sin(u*21),14,5,lobe=.09,knot=.10,twist=1.1)
    kids=RT.Bag()
    for i,(j,pts,q) in enumerate(((9,[(0,0,0),(.10,.10,-.30),(.05,-.12,-.62),(.02,-.34,-.80)],.055),(21,[(0,0,0),(-.05,.35,-.25),(-.25,.95,-.45),(-.40,1.55,-.55)],.075),(24,[(0,0,0),(-.1,.30,.25),(-.28,.75,.42),(-.30,1.3,.5)],.06),(17,[(0,0,0),(.05,-.05,-.28),(.20,-.25,-.55),(.42,-.42,-.72)],.05),(5,[(0,0,0),(-.05,.35,.05),(.05,.9,.12),(.2,1.6,.05)],.07),(27,[(0,0,0),(.1,-.4,-.15),(.16,-.95,-.20),(.2,-1.5,-.25)],.06))): kids.add(RT.root([Q[j]+np.array(p) for p in pts],q,.014,40+i,True,'root_bark',7,14))
    z.put(big,0,0,0,col='mesh',area=a,surface='wood'); z.put(kids.mesh(),0,0,0,area=a)
    import trimesh; tv,tf,_=big.parts['root_bark']; TM=trimesh.Trimesh(tv,tf,process=False)
    def onroot(o,d):
        L,_,_=TM.ray.intersects_location([o],[d],multiple_hits=False); return L[0] if len(L) else None
    c=Q[13]; f=np.array([.10,.62,-1.]); f/=np.linalg.norm(f); rt=np.array([-1,0,0.])-f*(-f[0]); rt/=np.linalg.norm(rt); up=np.cross(f,rt); N=12; M_=5; V=[]
    for j in range(M_+1):
        for i in range(N+1): o=c+rt*(i/N-.5)*.92+up*(j/M_-.5)*.315+f*.7; h=onroot(o,-f); V.append((h if h is not None else o-f*.5)+f*.010)
    F=[q for j in range(M_) for i in range(N) for b in [j*(N+1)+i] for q in ([b,b+1,b+N+2],[b,b+N+2,b+N+1])]; z.put(Mesh().add('sign_nolly',V,F,[[i/N,j/M_] for j in range(M_+1) for i in range(N+1)]),0,0,0,area=a); z.trigger('sign',p=list(c+f*.24),r=.5,text="NOLLY'S KINGDOM")
    for j,(dx,h_) in enumerate(((.0,.055),(.085,.10),(-.07,.035))):            # candle stubs on the root, just above the name
        q=onroot([Q[16][0]+dx+.12,1.4,Q[16][2]+.02*j],[0,-1,0])
        if q is not None: k.candle(q[0],q[1]-.012,q[2],h_,.021,j,'wax_white',j<2,1.1 if j==1 else 0,a)
    RT.roots_on_walls(z,a,25,2,(.022,.085),length=(1.2,3.6)); RT.moss_patches(z,a,13,2,False,(.16,.46),away=[(sx,sz,.75)]); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','roots_hang_3','moss_hang'],26,(.25,.7),'ceil|wall',3,.25,away=[(sx,sz,.7)],ymin=1.0)
    RK.pebble_scatter(z,a,46,1)
    k.moss(pt(196,1245),dv(170,8),.22,.9,GREEN,seed=3)                       # first hint of green by the way out
    k.moss(pt(118,1262),dv(280,12),.30,1.1,TEAL,seed=8,off=.4)
    # what earlier visitors left: rope cut off in the shaft, spilled pack, broken lantern, an umbrella that did not help
    ry=2.55; rp=[(sx+.40,6.1,sz+.30),(sx+.43,5.0,sz+.33),(sx+.42,3.9,sz+.36),(sx+.46,ry,sz+.34)]; z.put(tube('rope',spline(rp,12),.013,6)+join([tube('rope',[(sx+.46,ry+.01,sz+.34),(sx+.46+.03*math.cos(t),ry-.09,sz+.34+.03*math.sin(t)),(sx+.46+.045*math.cos(t),ry-.17-.02*(i%2),sz+.34+.05*math.sin(t))],[.006,.004,.002],4) for i,t in enumerate(np.arange(5)*1.26)]),0,0,0,area=a)
    b=pt(171,1279); k.paths=[[P(140,1262),P(170,1254),P(214,1240)]]
    k.set([('backpack',b[0],None,b[2],-28,-14),('bedroll',*(q:=pt(163,1285))[[0]],None,q[2],20),('tankard',*(q:=pt(179,1266))[[0]],None,q[2],40,0,88),('rope_coil',*(q:=pt(121,1275))[[0]],None,q[2],100),('boot_leather',*(q:=pt(124,1244))[[0]],None,q[2],215),('umbrella_broken',*(q:=pt(131,1254))[[0]],None,q[2],130),('parchment',*(q:=pt(165,1270))[[0]],None,q[2],60),('glade_coin',*(q:=pt(168,1268))[[0]],None,q[2],0),('coin_silver',*(q:=pt(172,1267))[[0]],None,q[2],0),('coin_copper',*(q:=pt(164,1275))[[0]],None,q[2],0),('coin_gold',*(q:=pt(176,1271))[[0]],None,q[2],0),('spoon',*(q:=pt(176,1262))[[0]],None,q[2],200),('hat_bowler',*(q:=pt(186,1284))[[0]],None,q[2],30,8,14),('stick',*(q:=pt(150,1238))[[0]],None,q[2],20),('stick',*(q:=pt(116,1283))[[0]],None,q[2],120),('dagger_serrated',*(q:=pt(118,1292))[[0]],None,q[2],75)],a)
    c=pt(153,1285); y=z.floor(c[0],c[2]); L=BL._lantern('iron_rust','glass_amber',6,.075,.17,False,3).jitter(.006,9,2).rot(0,0,84); lo,_=L.bounds(); z.put(L.move(0,-lo[1],0),c[0],y,c[2],35,area=a)
    for i in range(9): t=r.uniform(0,6.28); d=r.uniform(.08,.34); s_=r.uniform(.014,.034); z.put(Mesh().add('glass_amber',[[0,.004,0],[s_,.005,s_*.3],[s_*.4,.012,s_]],[[0,2,1]],[[0,0],[.1,0],[.05,.1]]),c[0]+d*math.cos(t),y+.004,c[2]+d*math.sin(t),r.uniform(0,360),area=a)
    k.heap(('rock_small_b','stick','root_piece','mushroom_a','mushroom_b'),*P(145,1236),.75,8,1,a); k.heap(('stick','root_piece','mushroom_a','rock_small_a'),*P(112,1272),.7,6,2,a); k.heap(('mushroom_b','mushroom_a'),*P(180,1240),.35,5,3,a); z.prop('skull_rat',*P(188,1240)[:1],None,P(188,1240)[1],40,area=a); z.prop('eggshell_half',*P(184,1252)[:1],None,P(184,1252)[1],10,area=a)
    for i,(px,py,yw,m) in enumerate(((160,1258,75,'decal_hoofprints'),(178,1250,68,'decal_bootprints'),(196,1243,78,'decal_hoofprints'),(150,1244,120,'decal_bootprints'),(212,1238,82,'decal_bootprints'),(176,1258,95,'decal_hoofprints'))): q=P(px,py); k.floor(m,q[0],q[1],.5,1.0,-yw,a)
    for i,(px,py,s_) in enumerate(((111,1290,0),(150,1310,4),(186,1258,2),(106,1254,1))): c=pt(px,py); z.put(PL.mushroom_cluster(i+3,None,7,.8,.17),c[0],z.floor(c[0],c[2])-.015,c[2],i*80,area=a)
    z.put(RT.root_arch(1.5,1.92,.55,2,6,.10),*(q:=pt(214,1239.5,0))[[0]],0,q[2],86,area=a)
    z.sound('wind_forest',sx,5.5,sz,.45,2.5); z.sound('root_creak',*P(170,1290)[:1],.6,P(170,1290)[1],.5,1.8); z.mood(a,(.016,.026,.042),2.5,16,'amb_roots',.18)
    # ================================================================ a2  junction
    a='a2'; RT.roots_on_walls(z,a,30,5,(.02,.075),length=(1,3)); RT.moss_patches(z,a,18,4,False,(.16,.5)); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','roots_hang_3','moss_hang'],26,(.2,.55),'ceil|wall',5,.22,ymin=.9); RK.pebble_scatter(z,a,40,2)
    z.put(RT.root_arch(1.3,1.88,.5,4,6,.085),*(q:=pt(285,1177,0))[[0]],0,q[2],28,area=a); z.put(RT.root_arch(1.38,1.88,.5,7,6,.09),*(q:=pt(319,1219,0))[[0]],0,q[2],60,area=a)
    c=pt(263,1212); fy=z.floor(c[0],c[2]); fing=RT.root_finger(3,.74,'root_bark',.060); z.put(fing,c[0],fy-.02,c[2],78,col='mesh',area=a,surface='wood')   # a root like a pointing finger, wearing the glove
    tip=lambda s_,h:(c[0]+sin(78)*s_,fy+h,c[2]+cos(78)*s_); G=prop_mesh('glove_leather').scale(1.2); G=G.map(lambda v:np.stack([v[:,0]*(1-1.3*np.clip(np.abs(v[:,0])-.04,0,1)),v[:,1]*.9-1.15*np.clip(np.abs(v[:,0])-.03,0,1),v[:,2]],1)); q=tip(.46,.365); z.put(G,q[0],q[1]-.005,q[2],-108,area=a); k.moss(pt(262,1218),dv(168,28),.20,1.0,GREEN,seed=15,off=.45)
    z.trigger('sign',p=list(q),r=.22,text='An old left glove, laid over the root as if to dry')
    k.moss(pt(292,1208),dv(20,-18),.30,2.0,GREEN,seed=11,off=.42,up=.1); k.moss(pt(306,1206),dv(125,18),.32,2.6,GREEN,seed=12,off=.4); k.moss(pt(303,1200),dv(60,40),.22,0,GREEN,seed=13)
    z.light(*(q:=pt(279,1171,1.15)),VIO,1.3,.2,'A',0,4,'far magic',glow=False); k.moss(pt(255,1228),dv(195,20),.24,.55,TEAL,seed=14)
    z.put(PL.mushroom_cluster(2,'glow',9,.9,.2),*(q:=pt(300,1222))[[0]],z.floor(q[0],q[2])-.01,q[2],0,area=a); z.put(PL.mushroom_cluster(5,'glow',6,.7,.15),*(q:=pt(276,1191))[[0]],z.floor(q[0],q[2])-.01,q[2],0,area=a)
    k.paths=[[P(216,1240),P(250,1231),P(275,1214),P(290,1200),P(314,1217)],[P(290,1200),P(284,1178)]]
    k.heap(('rock_small_b','root_piece','mushroom_b','stick'),*P(262,1216),.8,7,5,a,margin=.1); k.heap(('mushroom_glow','rock_small_a','mushroom_glow','root_piece'),*P(303,1220),.7,7,6,a,margin=.1); k.heap(('root_piece','mushroom_a','rock_small_c','bone_vertebra'),*P(298,1188),.6,6,7,a,margin=.1); k.set([('coin_copper',*P(283,1212)[:1],None,P(283,1212)[1],0),('fork',*P(270,1224)[:1],None,P(270,1224)[1],50),('skull_human',*P(247,1238)[:1],None,P(247,1238)[1],10,0,12),('horn_ram',*P(290,1186)[:1],None,P(290,1186)[1],70)],a)
    for px,py,yw,m in ((235,1234,82,'decal_hoofprints'),(258,1226,62,'decal_bootprints'),(274,1212,50,'decal_hoofprints'),(296,1203,115,'decal_hoofprints'),(309,1214,128,'decal_bootprints'),(287,1190,-10,'decal_bootprints')): q=P(px,py); k.floor(m,q[0],q[1],.5,1.0,-yw,a)
    q=pt(296,1204); z.fx('motes',q[0],1.0,q[2],(2.4,1.6,2.4),(.5,1,.4),.8); z.sound('river_rush_far',*pt(285,1176,1.2),.55,2.2); z.sound('moss_hum',*pt(312,1214,.8),.35,1.5); z.mood(a,(.018,.028,.026),2,12,'amb_roots',.2)
    # ================================================================ a3  grabbing roots
    a='a3'; RT.roots_on_walls(z,a,44,8,(.018,.08),length=(.9,3)); RT.moss_patches(z,a,20,6,False,(.14,.4)); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','roots_hang_3'],52,(.2,.6),'ceil|wall',9,.2,ymin=.7); RK.pebble_scatter(z,a,50,3)
    for i,(px,py,yw) in enumerate(((350,1243,60),(383,1263,72),(412,1272,76),(440,1277,83),(480,1280,90))): z.put(RT.root_rib(a,*P(px,py),yw,20+i,5 if i in(1,2,3) else 3,.075 if i in(1,2,3) else .055),0,0,0,area=a)
    for i,(px,py,yw) in enumerate(((391,1266,74),(427,1274.5,80))): q=P(px,py); z.trigger('roots',p=[q[0],z.floor(*q),q[1]],w=1.55,h=1.9,yaw=yw,n=17)
    for i,(px,py,yw) in enumerate(((376,1259,72),(404,1269.5,76),(441,1277,84))):          # thick arms that reach in from both sides, never across the middle
        for j,sg in enumerate((-1,1)):
            o=pt(px,py,.55+.45*((i+j)%3)); d=dv(yw+90*sg); p,n=k.hit(o,d,.08); e=o+d*.36; z.put(RT.root([p+d*.12,p-d*.10+[0,.10,0],e+[0,.16,0],e-d*.02+[0,-.10,0]],.062,.010,60+i*3+j,True,'root_bark',7,12),0,0,0,area=a)
    loot=(('spoon',pt(361,1251,1.3),150,10,1.5),('coin_gold',pt(367,1254,1.15),-22,0,2.0),('dagger_serrated',pt(395,1267,1.32),166,35,1.1),('coin_silver',pt(396,1267,1.1),-14,0,2.0),('key_iron',pt(426,1274,1.35),-10,20,1.5),('pouch',pt(456,1279,1.05),174,0,1.2),('ring_silver',pt(455,1279,1.25),-4,0,2.4),('mirror_hand',pt(368,1255,.95),160,70,1.1),('hat_felt_red',pt(466,1280,1.2),-3,15,.9),('goblet' if 0 else 'fork',pt(424,1273,1.05),170,-30,1.4))
    for i,(n,o,yw,rl,s_) in enumerate(loot): k.opt(k.stuck,prop_mesh(n).rot(90,0,0),o,dv(yw),s_,rl,a,i*9,.011,2,.12,-.012)
    k.opt(k.stuck,doll().rot(90,0,0),pt(421,1272.5,1.22),dv(-12),1.3,-14,a,91,.013,2,.17,-.02); z.light(*pt(421,1274,1.45),GREEN,.5,.08,'A',0,2.5,'moss',glow=False)
    k.moss(pt(346,1239),dv(150,25),.26,1.1,GREEN,seed=21); k.moss(pt(398,1268),dv(-10,30),.28,1.5,GREEN,seed=22); k.moss(pt(430,1275),dv(165,-10),.24,1.3,GREEN,seed=23); k.moss(pt(470,1280),dv(5,20),.32,1.9,GREEN,seed=24); k.moss(pt(498,1281),dv(178,5),.34,2.2,GREEN,seed=25,off=.4)
    k.paths=[[P(318,1219),P(350,1244),P(395,1267),P(440,1278),P(518,1281)]]
    for i,px in enumerate(range(340,515,26)): py=np.interp(px,[318,350,395,440,518],[1219,1244,1267,1278,1281]); k.heap(('root_piece','mushroom_glow','rock_small_b','stick','bone_rib','mushroom_b'),*P(px,py),.8,5,20+i,a,margin=.07)
    for px,py,yw,m in ((335,1232,132,'decal_hoofprints'),(362,1251,118,'decal_bootprints'),(412,1271,104,'decal_hoofprints'),(455,1280,95,'decal_bootprints'),(490,1281,92,'decal_hoofprints')): q=P(px,py); k.floor(m,q[0],q[1],.5,1.0,-yw,a)
    k.set([('boot_leather',*P(377,1254)[:1],None,P(377,1254)[1],100,0,80),('torch_dead',*P(433,1287)[:1],None,P(433,1287)[1],15),('lantern_iron',*P(470,1291)[:1],None,P(470,1291)[1],40)],a)
    q=pt(460,1279); z.fx('mist',q[0],.22,q[2],(4.5,.4,1.4),(.45,.75,.5),.35); z.fx('motes',q[0],1,q[2],(5,1.6,1.2),(.5,1,.4),.9); z.sound('root_creak',*pt(410,1270,1.2),.9,1.6); z.mood(a,(.018,.032,.024),1.8,12,'amb_roots',.15)
    # ================================================================ a4  faces of the deep
    a='a4'; C=pt(553,1274,1.12); z.swap(a,'walls','soil_black'); RT.roots_on_walls(z,a,30,11,(.02,.095),length=(.9,2.6)); RT.moss_patches(z,a,12,9,False,(.2,.45),ymax=1.9); RT.moss_patches(z,a,20,10,True,(.05,.13),where='wall|ceil'); RT.cards_on_surface(z,a,['roots_hang_1','moss_hang_glow','roots_hang_2','moss_hang'],34,(.2,.6),'ceil|wall',12,.24,ymin=1.0); RK.pebble_scatter(z,a,40,4)
    # (seed, compass from the middle: 0 south 90 east, up, size, roll, light power, light side)
    faces=((7,2,6,4.0,3,2.0,-.45),(10,226,4,3.5,-4,1.8,.40),(1,125,4,2.7,-3,1.3,.3),(9,47,4,2.7,7,1.0,-.2),(0,-39,4,2.8,-6,1.3,.2),(3,197,2,2.3,6,.0,0),(4,72,-2,1.7,-5,0,0),(6,-64,4,2.0,9,0,0),(5,-20,-24,1.25,-12,0,0),(3,25,-26,1.3,14,0,0),(8,248,18,1.9,-9,0,0),(5,206,-32,1.1,9,0,0),(4,24,24,1.35,-16,0,0),(6,-19,25,1.4,12,0,0),(11,24,52,1.9,5,0,0),(2,222,54,2.1,-6,0,0),(4,118,56,1.5,8,0,0),(9,-48,50,1.8,-10,0,0),(6,146,-24,1.0,-8,0,0),(3,60,30,1.1,18,0,0))
    for i,(sd,yw,pi_,s_,rl,pw,side) in enumerate(faces):
        try: p,n,M=k.press(lite(ST.root_face(sd),.34 if s_<1.5 else .5 if s_<2.4 else 1.).remat('root_bark','stalactite').uvscale(.5),C,dv(yw,pi_),s_,.02*s_,rl,a,.10*s_,lean=.8 if pi_<40 else 1)
        except Exception as e: print('face',i,e); continue
        if pw:                                       # each big face is lit from below by the moss at its feet
            d=np.array([n[0],0,n[2]]); d/=np.linalg.norm(d); e=np.array([d[2],0,-d[0]]); o=p+d*(.20+.17*s_)+e*side; k.moss(np.array([o[0],.8,o[2]]),(0,-1,0),.13+.05*s_,0,seed=31+i); z.light(o[0],z.floor(o[0],o[2])+.26,o[2],(GREEN,(.55,1,.22),TEAL)[i%3],pw*1.45,.06,'A',0,4,'moss',glow=False)
        for q in range(5 if s_>2.2 else 2):          # hair: roots stream from the brow over the wall
            t=math.radians(90+(-70,70,-35,35,0)[q]+r.uniform(-12,12)); u_=M@np.array([math.cos(t),math.sin(t),0]); P0,N0=[RT.sample_surface]*2 if 0 else (p+u_*s_*.20+n*.02,n)
            for pp,nn in RT.crawl([P0],[N0],[u_],[s_*r.uniform(.45,.8)],.12,i*7+q,.35,a): 
                if len(pp)>4: z.put(RT.surface_limb('root_bark',pp,nn,.030*s_**.7,.008,6,i*9+q,sink=.5),0,0,0,area=a)
    k.moss(C,dv(100,78),.30,.45,GREEN,seed=35,off=.30)
    c=pt(556,1312); fy=z.floor(c[0],c[2]); z.put(RT.root_claw_floor(2,.30,.40),c[0],fy,c[2],20,col='cyl',area=a,surface='wood')      # gifts for the biggest face
    for j,(dx,dq,h_) in enumerate(((-.42,-.12,.07),(-.50,.02,.04),(.45,-.10,.09),(.38,-.24,.05))): k.candle(c[0]+dx,z.floor(c[0]+dx,c[2]+dq)-.004,c[2]+dq,h_,.02,j+4,('wax_white','wax_red')[j%2],True,3.2 if j in(0,2) else 0,a,4)
    k.set([('mug',c[0]-.28,None,c[2]-.36,30),('bowl_wood',c[0]+.20,None,c[2]-.42,0),('crumpet',c[0]+.21,fy+.03,c[2]-.42,0),('skull_sheep',c[0],None,c[2]-.44,180),('coin_silver',c[0]-.12,None,c[2]-.55,0),('coin_copper',c[0]+.05,None,c[2]-.62,0),('bone_long',c[0]+.52,None,c[2]-.36,60),('bu_toy_sheep',c[0]-.52,None,c[2]-.30,150),('bottle_wine',c[0]+.62,None,c[2]-.12,0),('gem_emerald',c[0]-.02,fy+.10,c[2]+.02,0)],a)
    k.paths=[[P(518,1281),P(553,1278),P(592,1281)],[P(553,1278),P(566,1232)]]
    for i,(px,py) in enumerate(((530,1305),(578,1306),(532,1246),(584,1254),(540,1236))): k.heap(('mushroom_glow','root_piece','rock_small_a','tooth_big','mushroom_glow','bone_vertebra'),*P(px,py),.5,6,40+i,a,margin=.1); c=pt(px,py); z.put(PL.mushroom_cluster(i+7,'glow' if i%2 else None,8,.9,.2),c[0],z.floor(c[0],c[2])-.01,c[2],i*66,area=a)
    for px,py,yw,m in ((532,1281,88,'decal_hoofprints'),(553,1281,60,'decal_bootprints'),(575,1282,92,'decal_hoofprints'),(562,1252,20,'decal_hoofprints')): q=P(px,py); k.floor(m,q[0],q[1],.5,1.0,-yw,a)
    for i,(px,py) in enumerate(((545,1300),(575,1262),(535,1262))): q=pt(px,py); z.fx('steam',q[0],.03,q[2],(.4,1.3,.4),(.36,.55,.40),.22)
    z.fx('mist',C[0],.25,C[2],(3.2,.5,4.2),(.40,.70,.45),.45); z.fx('motes',C[0],1.2,C[2],(3,2,4),(.5,1,.35),1.8); z.fx('drip',C[0]-.8,2.2,C[2]+.9,(.4,0,.4),rate=.8)
    z.put(RT.root_arch(1.5,1.9,.5,9,6,.09),*(q:=pt(517,1280.5,0))[[0]],0,q[2],90,area=a); z.sound('moss_hum',*C,.7,2); z.sound('stone_murmur',C[0],1.4,C[2]+1.6,.55,1.6); z.sound('stone_murmur',C[0]-1.1,1.3,C[2]-1.4,.4,1.4); z.mood(a,(.018,.036,.024),2,12,'amb_roots',.35)
    # ================================================================ a10  the long sandy tunnel
    a='a10'; mid=lambda py:np.interp(py,[846,1000,1050,1095,1130,1155,1178],[246.5,244.5,245,249,257,270,285]); dirn=lambda py:float(np.interp(py,[846,1050,1095,1130,1178],[0,1,8,20,30]))
    RT.roots_on_walls(z,a,34,14,(.014,.055),length=(.8,2.8)); RT.moss_patches(z,a,9,12,False,(.14,.34),box=(-60,P(0,1060)[1],0,40)); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','roots_hang_3'],110,(.2,.75),'ceil|wall',15,.18,ymin=.8,clear=1.72); RK.pebble_scatter(z,a,90,5)
    for i,py in enumerate((1112,1066,985,905)):
        q=P(mid(py),py); m=A.rib(1.42,1.86,'wood',.17,'wood_grey' if i%2 else 'wood_rough',i+2); z.put(m.rot(0,0,(0,-2.2,1.4,0)[i]),q[0],-.02,q[1],-dirn(py),area=a)
        for sg in(-1,1): z.solid(q[0]+sg*.72*cos(dirn(py)),0,q[1]+sg*.72*sin(dirn(py)),.16,1.7,.18,-dirn(py),'wood')
    q=P(mid(1030),1030); z.put(RT.root([(q[0]-.72,1.62,q[1]-.4),(q[0]-.3,1.80,q[1]-.1),(q[0]+.3,1.83,q[1]+.2),(q[0]+.75,1.55,q[1]+.5)],.07,.03,71),0,0,0,area=a)
    for i,(py,sg,rx,h) in enumerate(((1090,1,.9,.20),(1040,-1,1.2,.26),(1000,1,1.1,.22),(955,-1,1.3,.28),(925,1,.9,.22),(880,-1,1.0,.24),(862,1,.6,.18),(1128,-1,.7,.18))): x,q=P(mid(py)+sg*14.5,py); z.put(heapmesh('sand_floor',.34,rx,h,i,11),x,z.floor(P(mid(py),py)[0],q)-.02,q,0,area=a)
    # half buried in the drifts
    def bury(m,py,sg,off,y,yaw,rx=0,rz=0): x,q=P(mid(py)+sg*off,py); z.put(m,x,z.floor(P(mid(py),py)[0],q)+y,q,yaw,rx,rz,area=a)
    bury(prop_mesh('barrel_broken'),1042,-1,13.5,-.16,30,14,22); bury(prop_mesh('helmet_rusty'),1000,1,11.5,.03,250,-18,24); bury(prop_mesh('skull_human'),958,-1,11.5,.12,70,-10,20); bury(prop_mesh('bone_hand'),962,-1,9.5,.10,20,-35); bury(prop_mesh('sword_rusty'),948,-1,12.0,.36,10,0,-68); bury(prop_mesh('book_c'),924,1,11.0,.10,40,24,18); bury(prop_mesh('hourglass'),884,-1,10.5,.12,0,20,30); bury(prop_mesh('umbrella_broken'),1090,1,11.5,.04,190,10,-14); z.prop('box_silver',*P(mid(879)-11,879)[:1],None,P(0,879)[1],70,-12,16,area=a); bury(prop_mesh('shield_wood'),1004,1,13.2,.18,0,20,62); bury(prop_mesh('globe_small'),860,1,11.0,.05,20,28,-24)
    # niches dug into the wall
    for i,(py,yf,h,things) in enumerate(((1052,90,.98,'candle'),(972,-90,1.02,'skull'),(898,90,1.05,'orb'))):
        q=P(mid(py),py); p,n=k.hit([q[0],h+.2,q[1]],dv(yf),.12); yw=yaw_to(n[0],n[2]); m=A.wall_niche(.40,.46,.20,'sandstone',i,'earth_wall'); z.put(m,p[0]-n[0]*.13,h,p[2]-n[2]*.13,yw,area=a); f=np.array([sin(yw),0,cos(yw)]); s_=np.array([cos(yw),0,-sin(yw)]); b=p-f*.02; Y=h+.072
        if things=='candle':
            for j,(dx,h_) in enumerate(((0,.09),(.09,.05),(-.10,.035))): c=b+s_*dx; k.candle(c[0],Y,c[2],h_,.02,j+11,'wax_white',j!=2,4.0 if j==0 else 0,a,5)
            k.floor('decal_wax',p[0]-.25,p[2],.4,.4,0,a)
        elif things=='skull': z.prop('skull_gnome',b[0],Y,b[2],yw,area=a); z.prop('coin_copper',*(b+s_*.12)[[0]],Y,(b+s_*.12)[2],0,area=a); k.candle(*(b-s_*.13)[[0]],Y,(b-s_*.13)[2],.03,.02,21,'wax_white',True,2.6,a,4)
        else: z.put(sphere('crystal_blue',.062,14,10),b[0],Y+.015,b[2],0,area=a); z.put(torus_('brass',.045,.008),b[0],Y+.012,b[2],0,area=a); z.light(*(b+f*.16+[0,.16,0]),(.5,.42,1),2.2,.05,'A',.22,4,'orb')
        k.drape('decal_scratches',q[0],h+.1,q[1]+.75,yf,.7,.7,20*i,a)
    # light: moss in the south, candle niche, then the wizard's violet
    k.moss(pt(258,1130),dv(60,20),.26,1.0,GREEN,seed=41); k.moss(pt(247,1080),dv(-80,25),.24,.8,TEAL,seed=42)
    for py,pw,y in ((1015,1.0,1.2),(945,1.5,1.3),(905,2.0,.7),(866,2.8,1.15)): z.light(*pt(mid(py)+(4 if py<900 else -4),py,y),(.55,.40,1),pw,.2,'A',0,5,'magic',glow=False)
    for py,rt_,ln in ((880,1.8,3.2),(930,1.0,3.0),(1000,.4,4)): q=pt(mid(py),py); z.fx('motes',q[0],1.0,q[2],(1.2,1.6,ln),(.72,.42,1),rt_)
    z.fx('dust',*pt(245,1010,1.),(1.3,1.7,9),(.8,.7,.6),.9); z.fx('mist',*pt(246,875,.2),(3,.4,3.4),(.55,.35,1),.6)
    for i,py in enumerate((1045,1008,930,890)): z.fx('dust',*pt(mid(py),py,1.5),(.5,.8,.5),(.8,.65,.45),.35)
    k.paths=[[P(mid(py),py) for py in (846,905,985,1050,1095,1130,1178)]]
    for i,py in enumerate(range(862,1170,24)): k.heap((('root_piece','rock_small_b','bone_rib','stick'),('rock_small_a','parchment','root_piece','candle_stub'),('stone_flat','rock_small_b','bone_vertebra'),('root_piece','stick','rock_small_c','book_d'))[i%4],*P(mid(py),py),.85,4,60+i,a,margin=.09)
    for i,py in enumerate((900,960,1020,1075,1125)): x,q=P(mid(py),py); k.floor(('decal_scratches','decal_mud','decal_bootprints','decal_dust','decal_leaves')[i],x+.1,q,.8,1.0,i*30,a)
    q=P(246.5,847); z.put(A.arch_portal(1.24,1.90,.5,'brick',3,fill=(1.64,2.06)),q[0],0,q[1]-.02,0,area=a)
    for sg in(-1,1): z.solid(q[0]+sg*.76,0,q[1],.26,1.9,.5,0)
    z.put(RT.root_drape(.9,1.2,4),q[0]-.45,.72,q[1]+.24,0,area=a)
    z.sound('wind_tunnel_far',*pt(246,870,1.2),.8,3); z.sound('root_creak',*pt(245,1010,1.5),.35,1.5); z.sound('moss_hum',*pt(246,880,1),.35,2); z.mood(a,(.030,.024,.044),2.4,17,'amb_roots',.25)
    # ================================================================ finish
    q=P(470,1291); fy=z.floor(*q); z.light(q[0]-.03,fy+.42,q[1]-.10,FIRE,6.5,.04,'F',.30,5,'lantern'); z.fx('flame',q[0],fy+.11,q[1],(.026,.06,.026))          # a lantern somebody left burning, warm goal in the green tunnel
    c=pt(256,1220); fy=z.floor(c[0],c[2]); k.candle(c[0],fy-.004,c[2],.12,.022,51,'wax_white',True,3.4,a='a2',reach=4); k.candle(c[0]-.09,fy-.004,c[2]+.05,.06,.02,52,'wax_red',True,0,a='a2')
    z.light(*pt(228,1236,1.5),COOL,2.4,.2,'A',0,4,'dusk spill',glow=False)
    from zones._crit import retile, calm_moss, unstretch
    retile(z,'a2',1.9); retile(z,'a3',1.9,[(318,1219),(350,1244),(395,1267),(440,1278),(518,1281)]); retile(z,'a4',1.5); retile(z,'a10',1.5,[(246.5,846),(245,920),(244.5,1000),(245,1050),(249,1095),(257,1130),(270,1155),(285,1178)])
    calm_moss(z); unstretch(z)
def torus_(mat,R,r):
    from props._kit import torus
    return torus(mat,R,r,14,5,'y')
