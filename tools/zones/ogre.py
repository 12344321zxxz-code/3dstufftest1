"""ogre: the mutagenic ogre's den (he is out: the bed is still warm), the tree arch, the black fruits, the shadow gardener's plot.
Greasy orange hearth light against dark ends; then violet and moss green; then a false moon over black leaves."""
from holelib import *
from holelib.world import *
from zones._ho import *
def build(z):
    import props.arch as A, props.dungeon as D, props.bones as B, props.roots as RT, props.plants as PL, props.furniture as F, props.kitchen as K, props.loot as L, props.halls_bits as HB
    from props._kit import block, chain, torus, ground
    h=H(z,25); r=h.r
    # ================================================================ c25  threshold of the den
    a='c25'; H3=3.05; z.put(A.arch_portal(1.26,2.55,.5,'stone',4,fill=(1.54,H3)),-8.50,0,.38,90,area=a); h.skirt(a,.2,.07); h.fd('decal_mud',-9.2,.4,1.3,1.3,a=a); h.fd('decal_blood_drag',-9.0,.35,.8,1.5,85,a=a); h.wd('decal_soot',-9.2,.38,180,1.9,1,1.3,a=a); h.wd('decal_scratches',-9.2,.38,0,1.5,1,1,20,a)
    h.p('bone_long',-9.5,-.1,40,None,a); h.p('bone_vertebra',-9.1,.92,0,None,a); h.p('rock_small_a',-9.6,.95,0,None,a); h.cob(-8.6,1.14,-135,3.0,.8,a); z.mood(a,(.034,.022,.012),2,16,'amb_ogre',.4)
    # ================================================================ a25  the den
    a='a25'; HC=3.66; X0,Q0=P(845,680); X1,Q1=P(1166,776); qa=P(0,727)[1]
    h.paths[:]=[[(X0,.38),(-8.0,-.6),(-7.4,-1.15),(-4.9,-1.05),(-4.25,-.3),(-3.9,.35),(-1.4,.55),(-.6,1.15),(1.3,1.0),(3.6,.42),(X1,.33)]]
    bx,bq=-6.12,.98; z.put(F.bed_double(2.0,3.0,'filthy',3).scale(.98,.86,.90),bx,0,bq,180-9,col='mesh',area=a,surface='cloth')
    # the hollow he left, a blanket thrown aside, steam of a warm body
    z.put(F.drape('cloth_tweed',1.25,1.05,.05,.12,9,9,8,.08,.06,rumple=.07) if hasattr(F,'drape') else F.cloak_heap('cloth_tweed',9,1.2,.18),bx+1.12,.40,bq+.15,18,area=a); z.put(F.cloak_heap('cloth_sack',4,1.3,.26),bx+1.42,0,bq+.75,60,area=a); z.put(F.pelt(1.15,.85,3),bx-.35,.50,bq-.05,30,area=a); z.put(F.pelt(1.2,.9,5),bx+1.45,.012,bq-.75,100,area=a); z.put(F.cloak_heap('cloth_sack',7,.9,.20),bx-.95,0,bq+1.15,10,area=a)
    z.fx('steam',bx,.62,bq,(1.0,.6,1.4),(.9,.75,.5),.35); h.fd('decal_mud',bx+1.7,bq-.2,1.6,1.8,20,a=a); h.fd('decal_straw',bx-1.45,bq-.7,1.2,1.5,40,a=a); h.fd('decal_straw',bx+.4,bq-1.95,1.8,1.2,10,a=a)
    for n,x,q,yw in (('bone_long',bx+.55,bq-.55,40),('skull_sheep',bx-.70,bq+.95,150)): z.prop(n,x,.60,q,yw,area=a)
    h.p('boot_ogre',bx+1.75,bq+1.25,-150,None,a); h.p('tankard',bx+1.62,bq-.3,0,None,a); h.p('bucket_iron',X0+.32,Q1-.35,0,None,a); h.p('bone_rib',bx-1.55,bq-.15,0,None,a); h.p('sack',X0+.42,Q1-1.05,60,None,a)
    z.put(A.broken_block(3,.44),-5.45,0,-1.62,20,col='box',area=a); yb=A.broken_block(3,.44).bounds()[1][1]; h.candles(-5.45,yb-.02,-1.62,4,33,1.1,'wax_red',4.2,a=a,reach=5.5); z.prop('tankard',-5.33,yb-.02,-1.50,30,area=a)
    z.put(HB.ogre_club(1.35,1).rot(0,0,62),bx+1.62,.02,bq+1.36,-70,area=a)                                  # his club, leaning by the bed
    # cages, all bent open
    cg=[(-3.30,-1.24,6,1,1.0),(-1.78,-1.20,-9,2,1.0),(-2.75,1.90,196,3,1.0),(-4.02,2.02,168,5,.92)]
    for x,q,yw,sd,s in cg:
        cm=D.cage(1.12,1.72,1.0,True,sd).scale(s); [cm.parts.pop(k_,None) for k_ in (('iron_chain',) if sd<3 else ('iron_chain','straw','bone_old'))]; z.put(cm,x,0,q,yw,area=a); z.solid(x,0,q,1.12*s,1.8*s,1.0*s,yw,'wood'); h.fd('decal_straw',x+r.normal(0,.1),q+(.75 if q<0 else -.75),1.3,1.1,r.uniform(0,360),a=a); h.fd('decal_scratches',x,q+(.95 if q<0 else -.95),1.0,.8,r.uniform(-20,20),a=a)
    for x,q,yw in ((-2.95,-.42,30),(-1.15,1.75,-60)): h.p('bone_long',x,q,yw,None,a)
    h.heap(('bone_rib','bone_jaw','bone_vertebra','tr_rag_a','bone_long','tr_rag_b'),-2.8,-.45,.9,7,2,a); h.heap(('tr_rag_b','bone_vertebra','bone_hand','bowl_wood'),-3.3,1.15,.7,5,3,a); h.p('key_ring',-1.0,-.55,40,None,a)
    # the hearth
    hx,hq=.34,-.52; z.put(D.hearth_ogre(.82,2),hx,0,hq,25,area=a); h.solid(hx,hq,.86,.45); z.light(hx+.02,.62,hq,HOT,30,.16,'F',.42,9,'hearth'); z.light(hx,1.45,hq+.95,FIRE,10,.25,'F',0,8,'hearth bounce',glow=False)
    z.fx('fire',hx,.36,hq,(.62,.34,.6)); z.fx('embers',hx,.4,hq,(.8,1.8,.8),rate=1.2); z.fx('smoke',hx,1.4,hq,(.5,2.2,.5),(.5,.4,.3),.8); z.fx('steam',hx,1.05,hq,(.4,.8,.4),(.9,.8,.6),.7); z.sound('fire_crackle',hx,.4,hq,1,2.2); z.sound('kettle_simmer',hx,.9,hq,.5,1.2)
    h.fd('decal_soot',hx,hq,3.0,3.0,15,a=a); h.wd('decal_soot',hx,Q0+.5,180,2.2,2.2,2.6,a=a); h.fd('decal_dust',hx+1.3,hq+1.2,1.5,1.4,70,a=a); z.put(quad('decal_soot',(-1.3,0,1.2),(-1.3,0,-1.2),(1.3,0,-1.2),(1.3,0,1.2),3,3,uv='fit'),hx,HC-.012,hq,area=a); z.put(quad('decal_soot',(-1.3,0,-1.2),(1.3,0,-1.2),(1.3,0,1.2),(-1.3,0,1.2),3,3,uv='fit'),hx,HC-.014,hq,area=a)
    h.p('ladle',hx+1.05,hq+.42,60,None,a); h.p('hat_felt_red',hx-1.15,hq+.75,30,None,a); h.p('skull_gnome',hx+1.18,hq-.30,-30,None,a); h.p('bowl_wood',hx-1.02,hq+.45,0,None,a); h.p('knife_kitchen',hx+.98,hq+.70,110,None,a); h.p('cleaver',hx-1.18,hq-.2,20,None,a); h.p('bone_long',hx+.6,hq+1.12,15,None,a); h.p('hat_felt_red',hx+1.35,hq+.05,140,None,a); h.p('stick',hx-.7,hq+1.0,80,None,a)
    h.heap(('bone_long','bone_rib','skull_sheep','bone_long','bone_vertebra','bone_jaw','bone_long','bone_rib'),-.98,-1.45,.34,9,21,a,mind=.07,tilt=30)
    # wood store by the south wall
    for i in range(7): z.put(RT.limb('bark_oak',[(-.42,0,0),(0,.01,.01),(.42,0,0)],[.06,.065,.058],7,seed=i)+lathe('end_grain',[(.060,0),(0,.006)],7).rot(0,0,-90).move(.42,0,0)+lathe('end_grain',[(.062,0),(0,.006)],7).rot(0,0,90).move(-.42,0,0),-.10+(i%4)*.135-(i//4)*-.07,.065+.115*(i//4),Q1-.42,90+r.normal(0,3),area=a)
    z.solid(.12,0,Q1-.42,.62,.28,.86); h.p('axe',.58,Q1-.85,30,None,a); h.p('stick',.75,Q1-.35,80,None,a)
    # two carved tables, chairs, and every dish he owns
    t1,t2=(2.86,-1.02,90),(2.72,1.86,-7); TT=[]
    for i,(x,q,yw) in enumerate((t1,t2)): t=F.table(1.72,.92,.80,'fancy',i+1); z.put(t,x,0,q,yw,area=a); z.solid(x,0,q,1.66,.80,.88,yw,'wood'); TT.append(t.bounds()[1][1])
    ch=F.chair_fancy(1.12,2); ch2=F.chair_fancy(1.12,5,cloth='cloth_green')
    for c,x,q,yw,rx,y in ((ch,3.92,-1.25,-82,0,0),(ch2,3.55,1.05,-168,0,0)): z.put(c.rot(rx,0,0) if rx else c,x,y,q,yw,area=a); z.solid(x,0,q,.62,.9 if not rx else .45,.62 if not rx else 1.2,yw,'wood')
    y1,y2=TT[0]+.002,TT[1]+.002
    for x,q,n,sd in ((2.72,-1.55,8,1),(3.02,-1.62,4,2)): z.put(K.dish_stack(n,sd,True),x,y1,q,sd*40,area=a)
    for x,q,n,sd in ((2.10,1.98,4,4),(2.42,2.12,9,5)): z.put(K.dish_stack(n,sd,True),x,y2,q,sd*40,area=a)
    def on(y,L_):
        for n,x,q,yw in L_: z.prop(n,x,y,q,yw,area=a)
    on(y1,(('plate_dirty',2.95,-.85,0),('tankard',2.68,-.92,100),('fork',3.12,-.72,20),('bone_long',2.86,-1.18,65),('bowl_wood',3.08,-1.18,0),('bread_loaf',2.62,-1.22,40),('mug',3.12,-.42,0),('spoon',2.86,-.60,140)))
    on(y2,(('plate_dirty',2.78,1.80,0),('plate_dirty',3.02,2.08,0),('mug',2.62,1.62,40),('bottle_wine',3.38,1.72,0),('knife_kitchen',2.86,1.62,15),('cheese' if 'cheese' in PROPS else 'crumpet',2.35,1.66,0),('salt_cellar',3.08,1.70,0),('bone_jaw',2.16,1.62,50)))
    h.candles(2.94,y1,-.22,4,31,.9,power=2.4,a=a,wax=True); h.candles(3.42,y2,2.10,3,32,.85,'wax_red',1.8,a=a)
    for x,q,n,sd in ((1.62,-1.62,6,7),(1.45,2.36,8,9),(4.75,-1.62,8,11),(5.05,-1.55,3,12),(X1-.35,2.30,9,14)): z.put(K.dish_stack(n,sd,True),x,0,q,sd*50,area=a)
    h.heap(('plate_dirty','bowl','plate_dirty','mug','plate','fork','spoon','bowl_wood'),4.75,-1.2,.75,9,5,a); h.heap(('plate_dirty','mug','bowl','spoon'),1.7,2.05,.6,6,6,a); h.heap(('plate_dirty','teacup','bowl','bone_rib','fork','tankard'),5.95,2.0,.8,8,7,a)
    z.put(K.sink_stone(.9,.5,.8,2,False) if 0 else Mesh(),0,0,0,area=a) if 0 else None
    h.onwall(F.pelt(1.25,.95,8).rot(90,0,90),-.05,1.9,0,1.75,.0,area=a) if 1 else 0; h.onwall(F.hooks_rail(1.3,6,2,'wood_rough','iron_rust'),1.45,1.9,0,1.72,area=a); h.wd('decal_soot',1.4,1.9,0,2.1,1.6,1.5,a=a); h.wd('decal_fishguts',4.4,1.9,0,1.3,1.0,1.0,a=a)
    for i,(n,dx) in enumerate((('ladle',-.42),('cleaver',-.05),('frying_pan',.40))): X_,Y_,Z_,_w=h.wall(1.45+dx,1.9,0,1.5); z.put(prop_mesh(n).rot(90,0,0) if n!='cleaver' else prop_mesh(n).rot(90,0,0),X_,1.38,Z_-.06,180,area=a)
    # birds hacked from logs
    for i,(x,q,yw,k,s) in enumerate(((5.35,-1.42,-25,0,1.15),(6.25,-1.38,-48,1,1.05),(X1-.42,-1.0,-80,2,.95),(4.95,2.28,165,2,1.1),(X0+.42,-1.50,60,0,1.0),(1.02,2.32,190,1,.8))):
        if s and not(i==4): z.put(D.bird_log_statue(k).scale(s),x,0,q,yw,area=a); h.solid(x,q,.24*s,.7*s,surf='wood')
    z.put(D.bird_log_statue(4).scale(.9),X0+.38,0,-1.52,55,area=a); h.p('hammer_gnome',5.75,-1.05,30,None,a); h.p('driftwood_small',5.6,2.4,70,None,a); h.fd('decal_sawdust',5.7,-1.2,1.7,1.3,0,a=a); h.fd('decal_sawdust',5.0,2.1,1.1,1.0,60,a=a)
    # structure: beams, pillars, soot, hanging stores
    for i,x in enumerate((-4.85,-.62,1.95,4.62)): z.put(A.ceiling_beam(Q1-Q0+.1,.24,.27,seed=i),x,HC+.01,(Q0+Q1)/2,90,area=a)
    for i,x in enumerate((-4.85,-.62,4.62)):
        for q,yw in ((Q0,0),(Q1,180)): z.put(A.pillar(HC-.24,'engaged',.16,seed=i*2+(yw>0)),x,0,q,yw,area=a) if i!=1 or yw else z.put(A.corbel(.3,.34,.30,seed=i),x,HC-.6,q,yw,area=a)
    top={}
    def hang(n,x,q,y,yw=0): top.setdefault(n,prop_mesh(n).bounds()[1][1]); z.prop(n,x,y-top[n],q,yw,area=a,hang=True)
    for n,x,q in (('hook_chain',-.62,.95),('tr_hang_bones','x',0),('chain_hang',1.95,-.2),('tr_hang_big_b',1.95,1.25),('hook_chain',4.62,-.75),('tr_hang_big_a',-4.85,1.55),('tr_hang_bones',-.62,-1.2),('tr_hang_bones',4.62,1.5)):
        if x!='x': hang(n,x,q,HC-.27)
    for x,q,yf,s in ((X0,Q0,45,1.5),(X1,Q0,-45,1.6),(X1,Q1,-135,1.4),(X0,Q1,135,1.5)): h.cob(x,q,yf,HC-.02,s,a,.25)
    z.put(card('cobweb_sheet',1.6,.9),-4.85,HC-1.15,.9,88,area=a)
    # one lamp over the pens: bars throw long shadows, the bed is readable from the door
    z.put(chain('iron_chain',[(0,0,0),(0,-.78,0)],.09,.05,.008,3),-4.85,HC-.25,.12,area=a); hang('lantern_iron',-4.85,.12,HC-1.03); z.light(-4.85,HC-1.03-top['lantern_iron']+.13,.12,(1,.62,.30),13,.05,'F',.30,7,'lantern'); z.fx('flame',-4.85,HC-1.03-top['lantern_iron']+.08,.12,(.035,.06,.035))
    h.p('lantern_iron',-9.62,.98,20,None,'c25'); z.light(-9.55,.42,.86,FIRE,4.8,.04,'F',.28,5,'lantern'); z.fx('flame',-9.62,.11,.98,(.03,.055,.03))
    h.skirt(a,.26,.08,seed=5); h.stains(a,20,3.4,4,('decal_mud','decal_soot','decal_scratches','decal_water_stain','decal_fishguts','decal_crack_1','decal_blood_old'),(.8,1.6),away=[(hx,Q0,1.6)])
    for i,(m_,x,q,w,d) in enumerate((('decal_puddle',-4.3,.45,1.4,1.0),('decal_puddle',4.25,.35,1.2,.9),('decal_puddle',5.9,.9,1.3,1.2),('decal_mud',-1.3,.4,1.8,1.4),('decal_mud',2.0,.5,1.8,1.5),('decal_mud',5.1,.1,1.7,1.5),('decal_blood_old',-1.6,-.2,1.1,1.0),('decal_blood_old',1.6,.75,1.0,1.0),('decal_blood_drag',-.7,.55,.9,2.6),('decal_fishguts',1.35,-.95,1.0,.9),('decal_slime',5.4,1.75,1.2,1.0),('decal_slime',-5.0,-.7,1.1,.9),('decal_mud',-7.3,-1.3,1.6,1.1),('decal_bootprints',-4.6,-.55,.9,1.8),('decal_dust',6.1,-.6,1.3,1.2))): h.fd(m_,x,q,w,d,(84 if 'drag' in m_ else r.uniform(0,360)),a=a)
    h.heap(('bone_long','bone_vertebra','bone_rib','tr_rag_a','bone_long','skull_rat','bone_jaw'),4.6,.0,1.3,9,8,a); h.heap(('bone_rib','rock_small_b','bone_vertebra','tr_rag_b'),-5.0,-1.2,.8,5,9,a); h.heap(('bone_long','bone_vertebra','bone_rib'),1.6,.9,.8,5,10,a); h.p('barrel',X1-.40,1.55,0,None,a); h.p('barrel_broken',X0+.42,1.65,40,None,a)
    z.light(X1-.7,2.7,-1.1,(.36,.50,.85),2.6,.25,'A',0,6,'seep',glow=False); z.light(X0+.7,2.5,-1.3,(.34,.52,.60),3.0,.25,'A',0,6,'seep',glow=False); z.light(-3.0,2.8,.5,(.90,.50,.22),4.5,.4,'F',0,6,'smoke glow',glow=False)
    h.p('lantern_iron',X0+.62,-.62 if 0 else -1.05,0,None,a) if 0 else None; z.fx('drip',4.25,HC-.02,.35,(.1,0,.1),rate=.8); z.fx('drip',-4.3,HC-.02,.45,(.1,0,.1),rate=.7); z.fx('dust',-3,1.8,.4,(8,3,4),(1,.7,.4),.8); z.fx('dust',4,1.8,.4,(5,3,4),(1,.7,.4),.8); z.fx('mist',-1,2.9,.4,(9,.6,3.4),(.7,.5,.3),.5)
    z.mood(a,(.040,.024,.011),3,22,'amb_ogre',.45); z.sound('rat_scratch_far',6.0,.3,2.2,.4,2); z.sound('drip_cave',4.3,.5,.4,.4,2)
    # ================================================================ a25b  the larder of boots and cloaks
    a='a25b'; XB=P(1230,0)[0]; Q2,Q3=P(0,711)[1],P(0,743)[1]; h.paths[:]=[[(X1,.33),(XB-.9,.33)]]
    z.put(A.arch_portal(1.26,2.60,.5,'stone',8,fill=(1.54,H3)),X1,0,(Q2+Q3)/2,90,area=a)
    for i,(m_,x,q,s,hh) in enumerate((('cloth_tweed',XB-.45,Q2+.35,1.1,.55),('leather_old',XB-.40,Q3-.38,1.1,.48),('cloth_sack',XB-1.1,Q2+.25,.8,.30),('cloth_mustard',XB-.55,.32,.9,.36),('cloth_green',XB-1.35,Q3-.26,.75,.26))): z.put(F.cloak_heap(m_,i+2,s,hh),x,0,q,i*70,area=a)
    z.solid(XB-.42,0,.33,.7,.35,1.4,0,'cloth')
    for i,(x,q,yw,rx) in enumerate(((7.35,Q2+.24,100,0),(7.72,Q2+.22,80,0),(8.08,Q2+.26,112,0),(7.30,Q3-.24,-70,0),(7.66,Q3-.30,-100,84),(8.02,Q3-.24,-85,0),(7.95,Q3-.62,-20,86))): z.prop('boot_ogre',x,.02 if not rx else .14,q,yw,rx=rx,area=a)
    z.prop('boot_ogre',7.55,.56,Q2+.26,40,rz=80,area=a)
    for i,m_ in enumerate(('cloth_tweed','leather_old','cloth_sack')): h.onwall(F.coat_hanging(m_,i+3,1.25,True,True),7.75+.52*i,.33,180 if i%2 else 0,2.15,area=a)
    z.put(D.stone_seat(1) if 0 else A.broken_block(6,.42),XB-1.02,0,.40,30,col='box',area=a); sy=.42*.70; bb=A.broken_block(6,.42).bounds()[1][1]
    z.prop('skull_human',XB-1.02,bb-.01,.40,-90,area=a); z.put(quad('rune_strip',(-.10,0,.0),(.10,0,.0),(.10,.028,0),(-.10,.028,0),6,1).map(lambda v:np.stack([.076*np.sin(v[:,0]*13),v[:,1],.092*np.cos(v[:,0]*13)],1)),XB-1.02,bb+.135,.40,-90,area=a); z.light(XB-1.22,bb+.16,.40,VIO,1.8,.05,'A',.26,3.6,'rune skull'); z.fx('motes',XB-1.02,bb+.35,.4,(.6,.7,.6),(.9,.5,1.6),.8); z.sound('stone_murmur',XB-1.02,.5,.4,.7,1.0); z.trigger('sign',p=[XB-1.02,bb+.12,.40],r=.22) if 0 else None
    for i,(x,q) in enumerate(((XB-1.32,.10),(XB-1.42,.62),(XB-1.18,.78),(XB-1.55,.36),(XB-1.28,-.05),(XB-1.62,.80))): z.prop('pouch' if i%3 else 'pouch_coins',x,None,q,r.uniform(0,360),area=a)
    for x,q in ((XB-1.75,.45),(XB-1.65,.12),(XB-1.85,.66),(XB-1.5,.2)): z.prop('coin_gold',x,None,q,area=a)
    h.fd('decal_mud',7.8,.3,1.7,1.4,a=a); h.fd('decal_straw',8.6,.4,1.4,1.3,40,a=a); h.stains(a,5,3,6,('decal_mud','decal_water_stain','decal_scratches')); h.cob(XB,Q2,-45,3.0,1.1,a); h.cob(XB,Q3,-135,3.0,1.0,a); h.skirt(a); z.light(7.6,2.5,.3,(1,.6,.3),1.6,.2,'F',0,4,'den spill',glow=False); z.fx('dust',8.3,1.3,.3,(2.6,2.2,1.4),rate=.5); z.mood(a,(.026,.016,.026),2,14,'amb_ogre',.3)
    # ================================================================ a26  the tree arch and the dead dwarf
    X6,Q6=P(787,616); X7,Q7=P(1000,648); X8=P(1235,0)[0]; qm=(Q6+Q7)/2; ax=P(876,0)[0]; H8=2.44; sx0,sx1=P(1040,0)[0],P(1072,0)[0]
    a='a26'; h.paths[:]=[[(X6,qm+.1),(-9.3,qm+.35),(-7.6,qm),(X7,qm)]]
    z.put(A.arch_trees(1.54,2.44,1.86,.98,.32,seed=1),ax,0,qm,90,area=a)
    for s in (-1,1): z.solid(ax,0,qm+s*.63,.34,1.9,.27)
    z.solid(ax,1.90,qm,.3,.5,1.5)
    z.put(B.dwarf_remains(),-10.32,.012,Q6+.42,97,area=a); h.fd('decal_dust',-10.3,Q6+.45,1.7,1.0,a=a)
    z.put(RT.limb('bark_black',spline([(-9.62,.10,Q6+.25),(-9.72,.17,Q6+.40),(-9.78,.12,Q6+.56),(-9.4,.03,Q6+.60),(-8.7,.02,Q6+.35),(-8.0,.05,Q6+.12),(-7.4,.4,Q6+.06)],16),np.linspace(.008,.022,16),5,1),0,0,0,area=a)     # the vine that did it
    for n,x,q,yw in (('boot_leather',-10.95,Q6+.20,30),('axe',-10.2,Q7-.20,100),('coin_gold',-10.72,Q6+.82,0),('coin_silver',-10.80,Q6+.72,0),('coin_silver',-10.62,Q6+.90,0),('parchment',-10.05,Q6+.88,25),('pouch',-9.9,Q6+.12,0),('helmet_rusty',-9.25,Q6+.22,50),('rock_small_b',-8.6,Q7-.18,0),('stone_flat',-10.9,Q7-.2,0)): h.p(n,x,q,yw,None,a)
    h.stub('candle_red_lit',-10.95,0,Q7-.26,.16,2.6,a); h.stub('candle_stub_lit',-9.98,0,Q6+.92,.09,1.4,a)
    h.p('lantern_iron',-9.0,Q7-.28,20,None,a); z.light(-9.0,.40,Q7-.36,FIRE,4.6,.04,'F',.34,5,'lantern'); z.fx('flame',-9.0,.11,Q7-.28,(.026,.06,.026))
    z.put(A.rib(1.54,H8,'vault',.26,seed=5),-9.35,0,qm,90,area=a); h.skirt(a,.2,.06,seed=3); h.stains(a,6,2.4,12,away=[(ax,qm,1.2)]); h.cob(X6,Q7,135,2.4,.8,a); h.cob(-9.2,Q6,45,2.4,.6,a,.12); h.fd('decal_bootprints',-9.6,Q7-.5,.42,.9,94,a=a); h.fd('decal_leaves',-6.6,qm,1.2,1.1,a=a)
    def ivy(area,x,q,yw,w,hh,sd,fruit=True,top=None): z.put(PL.ivy_wall_black(w,hh,sd,fruit),x,(top or AREAS[area]['h'])-hh+.02,q,yw,area=area)
    k=0
    for x in np.arange(ax+.85,X7,1.45):                                  # thorny, grabbing, no fruit
        for q,yw in ((Q6,0),(Q7,180)): k+=1; ivy(a,x+r.normal(0,.1),q,yw,1.5,r.uniform(1.7,2.15),k,False)
    RT.cards_on_surface(z,a,['ivy_black_thorn','ivy_black'],16,(.35,.7),'ceil',3,box=(ax+.4,Q6,X7,Q7),clear=1.75)
    for i,(x,s) in enumerate(((-6.2,-1),(-4.7,1),(-3.1,-1),(-1.9,1))):
        q=Q6+.08 if s<0 else Q7-.08; z.put(RT.limb('bark_black',spline([(x,1.5,q),(x+.15,1.35,q-s*.22),(x+.42,1.15,q-s*.34),(x+.5,.95,q-s*.30),(x+.38,.86,q-s*.24)],10),np.linspace(.018,.005,10),5,i),0,0,0,area=a)     # feelers reaching into the way
        z.put(RT.limb('bark_black',spline([(x-.5,.0,q),(x-.1,.03,q-s*.35),(x+.5,.02,q-s*.42),(x+1.1,.04,q-s*.15)],10),np.linspace(.024,.008,10),5,i+4),0,0,0,area=a)
    h.p('glove_leather',-5.3,Q6+.35,0,None,a); h.p('skull_human_jaw',-3.5,Q7-.32,160,None,a); h.p('bone_rib',-4.2,Q6+.4,0,None,a); h.p('sword_rusty',-2.6,Q7-.42,95,None,a)
    glow=[]
    def shroom(x,q,s,sd,col,pw,area): z.put(PL.mushroom_cluster(sd,'glow',7,s,.16),x,0,q,sd*40,area=area); z.light(x,.22,q,col,pw,.07,'A',.22,3.6,'glow cap'); z.fx('fireflies',x,.8,q,(1.2,1.4,.9),col,.35)
    shroom(-5.6,Q7-.24,1.1,3,GREEN,1.5,a); shroom(-2.2,Q6+.24,1.2,5,VIO,2.4,a); z.light(-4.0,2.05,qm,VIO,4.6,.15,'A',0,5,'violet air',glow=False)
    z.mood(a,(.015,.012,.020),2,15,'amb_jungle',.35); z.sound('root_creak',-4.5,1.5,qm,.6,2); z.fx('dust',-8.8,1.3,qm,(4,2,1.4),(1,.8,.5),.5); z.fx('mist',-4,.15,qm,(4.5,.35,3),(.6,.5,.8),.6)
    # ================================================================ a27  the black fruits
    a='a27'; h.paths[:]=[[(X7,qm),(X8,qm)],[(1.52,qm),(1.52,Q6)]]
    for x in np.arange(X7+.6,X8,1.55):
        for q,yw in ((Q6,0),(Q7,180)):
            if yw==0 and sx0-.95<x<sx1+.95: continue
            k+=1; ivy(a,x+r.normal(0,.08),q,yw,1.5,r.uniform(1.8,2.3),k)
    RT.cards_on_surface(z,a,['ivy_black','ivy_black_thorn'],26,(.3,.62),'ceil',5,clear=1.72)
    for i in range(17): x=r.uniform(X7+.3,X8-.3); z.put(PL.fruit_hang(i,int(r.integers(4,8))),x,H8-r.uniform(.0,.1),(Q6+.28 if i%2 else Q7-.28)+r.normal(0,.05),r.uniform(0,360),area=a)
    for x,q,yw in ((-.4,Q7-.36,0),(3.3,Q6+.36,0),(5.9,Q7-.34,0),(8.2,Q6+.36,0)):
        for j in range(3): h.p('fruit_black',x+r.normal(0,.16),q+r.normal(0,.10),None,None,a)
    for i,(x,q,sd,c,pw) in enumerate(((.2,Q6+.24,1,VIO,2.4),(3.1,Q7-.24,2,GREEN,1.6),(5.3,Q6+.24,4,VIO,2.6),(7.6,Q7-.24,6,GREEN,1.7),(9.4,Q6+.22,7,VIO,2.2))): shroom(x,q,1.25,sd,c,pw,a)
    for x in (1.5,4.4,7.0): z.light(x,2.0,qm,(.58,.38,1),6.0,.2,'A',0,4.5,'violet air',glow=False)
    z.light(1.52,2.2,Q6+.1,(.40,.75,.45),2.2,.2,'A',0,4,'jungle light',glow=False)
    h.p('bucket_wood',2.75,Q6+.30,0,None,a); h.p('basket_empty',4.3,Q7-.36,0,None,a)
    for j in range(4): z.prop('fruit_black',4.3+r.normal(0,.07),.06+.05*j,Q7-.36+r.normal(0,.05),r.uniform(0,360),area=a)
    h.p('tankard',6.6,Q6+.32,0,None,a); h.p('rock_small_a',-.2,Q6+.3,0,None,a); h.p('hat_felt_purple',9.0,Q7-.36,60,None,a)
    for i,(x,w) in enumerate(((0,1.3),(2.4,1.2),(4.9,1.4),(7.4,1.3),(9.4,1.4))): h.fd('decal_leaves' if i%2 else 'decal_moss',x,qm+r.normal(0,.15),w,w,r.uniform(0,360),a=a)
    h.fd('decal_mud',9.5,qm,1.3,1.2,a=a); h.skirt(a,.18,.05,seed=9)
    z.mood(a,(.016,.010,.027),1.5,15,'amb_jungle',.35); z.sound('moss_hum',5.3,1,qm,.5,2.5); z.sound('jungle_chirp',1.5,1.6,Q6-.5,.5,2.5); z.fx('mist',4.4,.18,qm,(10.5,.4,3),(.62,.5,.95),.8); z.fx('motes',4.4,1.2,qm,(10.5,2,1.4),(.8,.55,1.4),.9)
    # ================================================================ a28  the shadow gardener's plot
    a='a28'; X9,X10=P(1235,0)[0],P(1329,0)[0]; Q8,Q9=P(0,548)[1],P(0,678)[1]; HG=3.05; dx=P(1315.5,0)[0]
    h.paths[:]=[[(X9,qm),(11.3,qm+.05),(12.75,-4.3),(12.95,-6.2),(dx,-7.4),(dx,Q8)]]
    # raked beds, slightly raised
    for i,(x,q,w,d,yw) in enumerate(((11.0,-6.7,1.75,2.5,2),(11.35,-2.75,2.3,1.2,-3),(13.85,-3.1,1.1,1.9,3),(14.02,-5.75,.80,1.8,0))): z.shell(grid('soil_black',w,d,14,16,lambda u,v,w=w,d=d,i=i:np.maximum(-.02,.13*np.clip((1-np.abs(u)/(w/2))*5,0,1)*np.clip((1-np.abs(v)/(d/2))*5,0,1)+.028*np.sin(u*21+i)+.02*noise3(np.stack([u*6+i,v*6,u*0],1))-.012)).rot(0,yw,0).move(x,0,q),a)
    pl=[(PL.plant_palm,10.78,-7.15,1.95,1),(PL.plant_cabbage,11.55,-6.05,.75,2),(PL.plant_broad,10.85,-5.75,1.6,3),(PL.plant_fern_black,12.05,-7.45,1.15,4),(PL.plant_agave,10.72,-2.75,1.25,5),(PL.plant_broad,11.9,-2.65,1.7,6),(PL.plant_palm,13.85,-2.65,1.9,7),(PL.plant_fern_black,13.95,-3.75,1.1,8),(PL.plant_agave,14.15,-5.35,1.0,9),(PL.plant_cabbage,14.05,-6.35,.6,10),(PL.plant_cabbage,11.55,-3.25,.55,11),(PL.plant_fern_black,11.65,-7.0,.95,12)]
    for f,x,q,hh,sd in pl: z.put(f(sd,hh),x,.09,q,sd*47,area=a)
    for i,w in enumerate(z.walls(a,.5)):                                 # ivy on every wall, with one gap the shape of a man
        L_=w['len']; t=(w['p1']-w['p0'])/L_; n=max(1,int(round(L_/1.62)))
        for j in range(n):
            c=w['p0']+t*L_*(j+.5)/n
            if w['n'][0]<-.9 and abs(c[1]+4.62)<.72: continue
            k+=1; ivy(a,c[0],c[1],w['yaw'],min(1.7,L_/n+.1),r.uniform(1.9,2.7),k,k%4!=0)
    z.put(PL.ivy_wall_black(.95,1.25,90,False),dx,1.80,Q8,0,area=a); z.put(PL.vine_hang(1.5,4),dx-.38,2.0,Q8+.08,area=a); z.put(PL.vine_hang(1.3,7),dx+.36,2.05,Q8+.08,area=a); z.put(PL.vine_hang(1.1,9),dx+.08,2.05,Q8+.06,area=a)     # the overgrown door, still passable
    RT.cards_on_surface(z,a,['ivy_black','ivy_black_thorn'],30,(.35,.8),'ceil',7,clear=1.95)
    # the emptiness: hoe upright, gloves on it, boot prints leading up, a lighter shape on the wall
    ex,eq=13.42,-4.62; z.put(HB.hoe(1.42),ex,.03,eq,-100,area=a); z.put(prop_mesh('glove_leather').rot(0,0,86).rot(0,30,0),ex-.02,1.02,eq-.04,area=a); z.put(prop_mesh('glove_leather').rot(0,0,80).rot(0,200,0),ex+.03,1.22,eq+.03,area=a)
    m=Mesh(); V=np.array([(0,1.68),(.11,1.62),(.12,1.48),(.07,1.40),(.25,1.32),(.30,1.05),(.27,.72),(.20,.74),(.19,.98),(.17,.70),(.20,.06),(.03,.06),(0,.62)]); V=np.vstack([V,(V*[-1,1])[::-1][1:-1]]); 
    import mapbox_earcut as E; f=E.triangulate_float64(V,np.array([len(V)],dtype=np.uint32)).reshape(-1,3); e1,e2=V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]]; f=f if e1[0]*e2[1]-e1[1]*e2[0]>0 else f[:,::-1]; z.put(Mesh().add('coal',np.stack([V[:,0],V[:,1],V[:,0]*0+.012],1),f,V),X10,.02,eq,-90,area=a)
    for x,q,yw in ((12.4,-4.35,78),(12.95,-4.5,82)): h.fd('decal_bootprints',x,q,.34,.66,yw,.0,a)
    z.prop('watering_can',ex-.42,None,eq+.45,-140,area=a)
    # false moon, cans on ropes, trellises, tools
    mx,mq=12.35,-5.15; z.put(HB.moon_lamp(.19),mx,HG-.42,mq,20,area=a); z.put(chain('silver',[(0,.42,0),(0,0,0)],.05,.028,.0042,2),mx,HG-.42,mq,area=a); z.light(mx,HG-1.10,mq,MOON,11,.19,'A',.45,8,'false moon'); z.light(mx,HG-.35,mq,MOON,12,.25,'A',0,8,'moon top',glow=False)
    z.light(11.0,.9,-3.4,VIO,4.0,.2,'A',0,5,'violet air',glow=False); z.light(13.9,1.5,-7.3,(.5,.7,1),3.0,.2,'A',0,4,'moon spill',glow=False); z.fx('shaft',mx,HG-.6,mq,(1.9,2.5,1.9),(.5,.62,.85),1.2); z.fx('motes',mx,1.4,mq,(3.6,2.4,4.5),(.7,.85,1.3),1.2); z.fx('mist',12.3,.2,-5,(4.2,.45,6),(.6,.72,1),.6)
    for i,(x,q,y) in enumerate(((11.55,-6.15,1.55),(13.2,-2.75,1.45),(11.95,-3.35,1.75),(13.55,-6.6,1.95))):
        z.put(tube('rope',spline([(0,0,0),(.012,-(HG-y)*.5,.01),(0,-(HG-y),0)],7),.009,5),x,HG,q,area=a); z.prop('watering_can',x,y-prop_mesh('watering_can').bounds()[1][1],q,r.uniform(0,360),area=a,hang=True); z.fx('drip',x+.2,y-.25,q,(.03,0,.03),rate=.9)
    for x,q,yw,w in ((X9+.10,-6.6,90,1.3),(12.0,Q9-.14,180,1.4),(X10-.12,-6.0,-90,1.1),(11.6,Q8+.10,0,1.3)): z.put(HB.trellis(w,2.2,int(abs(x*3+q))),x,.0,q,yw,area=a,rx=0)
    for x,q in ((10.35,-6.2),(12.5,Q9+.3 if 0 else -2.35),(14.1,-5.9),(11.3,-7.75)): z.put(PL.fruit_hang(int(abs(q*9)),7),x,1.75,q,area=a); z.put(PL.fruit_hang(int(abs(q*7)),6),x+.12,1.25,q+.1,area=a)
    z.prop('box_silver',11.62,.10,-6.62,25,area=a); z.light(11.70,.40,-6.45,MOON,.35,.03,'A',0,1.2,'silver glint',glow=False)
    h.p('shovel',12.45,-2.55,15,None,a); h.p('bucket_wood',12.95,-2.45,0,None,a); h.p('bucket_iron',10.45,-3.35 if 0 else -5.05,0,None,a); h.p('basket_empty',12.75,-7.65,0,None,a); h.p('sack',12.3,-7.85 if 0 else -2.45,70,None,a) if 0 else None; h.p('jar_herbs',12.55,-7.9,0,None,a); h.p('knife_kitchen',12.9,-7.2,40,None,a); h.p('rope_coil',10.4,-5.4 if 0 else -4.9,0,None,a) if 0 else None
    h.heap(('fruit_black','rock_small_b','fruit_black','fruit_black_small'),11.3,-4.6,.9,7,3,a,m=.3); h.heap(('fruit_black','rock_small_c','fruit_black_small'),13.3,-7.0,.8,5,4,a,m=.25); h.heap(('fruit_black','stick','rock_small_a'),12.6,-3.2,.6,5,5,a,m=.3)
    for i,(x,q,w) in enumerate(((12.4,-5.2,1.6),(11.9,-4.3,1.3),(13.3,-6.9,1.2))): h.fd('decal_leaves',x,q,w,w,i*77,a=a)
    z.mood(a,(.008,.012,.024),2,16,'amb_jungle',.45); z.sound('river_rush_far',dx,1.4,Q8,.8,2); z.sound('moss_hum',mx,2.4,mq,.5,2); z.sound('stone_murmur',ex,1.5,eq,.35,1.2)
