"""lizards: beetles' feast, crawlway, dripping grotto, holes corridor, den, drowned bathhouse, lizard shrine, two bays,
the east river with the slippery ledge and the waterfall viewpoint over the gorge temple. Emerald, turquoise, sandstone gold."""
from zones._lizards_kit import *
from zones._lizards_kit import _tang,_xtal,_peb,_W
from zones._softmoss import soft_moss,MP
GG=(.72,1,.26); TURQ=(.18,1,.80); EMER=(.25,1,.42); AMBER=(1,.42,.10); WARM=(1,.60,.26); ICE=(.50,.78,1); ROSE=(1,.42,.60); MOSS=(.42,1,.28)
def build(z):
    import props.arch as A, props.rocks as K, props.roots as RT, props.plants as PL, props.statues as ST, props.bones as B, props.dungeon as D, props.trogs as T, props.loot as L
    r=np.random.default_rng(39); W=lambda a:AREAS[a]['W']; pi=math.pi
    # ------------------------------------------------------------------ helpers
    def fd(mat,x,q,w,d=None,yaw=0,a=None,h=None): floor_decal(z,mat,x,q,w,d,yaw,(.012+.0016*(len(z.statics)%6)) if h is None else h,a)
    def wd(mat,x,y,q,yf,w,h=None,roll=0,a=None): wall_decal(z,mat,x,y,q,yf,w,h,.012+.0015*(len(z.statics)%5),roll,a)
    paths=[]; placed=[]
    def clear(x,q,m=.40): return all(LineString(p).distance(Point(x,q))>m for p in paths)
    def heap(names,cx,cq,rad,n,seed=0,a=None,tilt=5,y=None,mind=.13,free=False):
        R=np.random.default_rng(seed+77); a=a or area_at(cx,cq); w=W(a).buffer(-.17)
        for i in range(n):
            for _ in range(24):
                an=R.uniform(0,6.283); d=rad*R.random()**.75; x,q=cx+d*math.cos(an),cq+d*math.sin(an)
                if w.contains(Point(x,q)) and (free or clear(x,q)) and all((x-u)**2+(q-v)**2>mind**2 for u,v in placed): break
            else: continue
            placed.append((x,q)); z.prop(names[i%len(names)],x,y,q,R.uniform(0,360),R.uniform(-tilt,tilt)*.4,R.uniform(-tilt,tilt)*.4,area=a)
    def glow_moss(p,n,s=.35,power=1.6,seed=0,col=MOSS,a=None,reach=4):
        """self-lit moss cushion on a real surface plus its light"""
        a=a or area_at(p[0],p[2]) or z.ids[0]; m=soft_moss(p,n,s*1.1,seed)
        if m.parts: z.put(m,0,0,0,area=a)
        c=p+n*.28; z.light(c[0],c[1],c[2],col,power,.10,'A',.34,reach,'moss'); seed%3==0 and z.fx('motes',c[0],c[1]+.2,c[2],(.9,.9,.9),(.6,1,.5),.35)
    def moss_at(x,y,q,yf,s=.35,power=1.6,seed=0,**k):
        p,n=wall_at(x,y,q,yf)
        if p is not None: glow_moss(p,n,s,power,seed,**k)
    def sconce(x,q,yf,h=1.55,power=4.5,a=None):
        """bronze claw bowl with the green-gold flame that never goes out"""
        X,Y,Z,yw=z.on_wall(x,q,yf,h,0); t=math.radians(yw); f=np.array([math.sin(t),math.cos(t)]); g=lathe('bronze',[(0,-.10),(.03,-.10),(.055,-.06),(.115,-.01),(.125,.015),(.105,.015),(.0,-.03)],12).move(0,0,.20)
        for s in(-1,0,1): g+=tube('bronze',spline([(s*.02,-.24,.0),(s*.055,-.20,.09),(s*.075,-.10,.16),(s*.085,.03,.20+.09*(s==0)),(s*.075,.075,.19+.06*(s==0))],8),[.016,.015,.013,.012,.008,.003],5)
        g+=lathe('bronze',[(.075,0),(.07,.012),(.03,.03),(0,.034)],10).rot(90,0,0).move(0,-.22,.0); g+=rock('ember',.055,3,30).move(0,-.02,.20); z.put(g,X,h,Z,yw,area=a); c=np.array([X,Z])+f*.20
        z.fx('flame',c[0],h+.02,c[1],(.12,.24,.12),(.62,1.05,.38)); z.light(X+f[0]*.30,h+.17,Z+f[1]*.30,GG,power,.05,'F',.26,6,'greenfire'); z.sound('candle_flutter',c[0],h,c[1],.3,1.2); wd('decal_soot',x,min(h+.62,AREAS[a or area_at(x,q)]['h']*.62+.5),q,yf,.42,.62,a=a)
    def lantern(x,y,q,power=7,name='lantern',a=None,yaw=20): z.prop('lantern_iron',x,y,q,yaw,area=a); z.light(x,y+.13,q,WARM,power,.05,'F',.30,7,name); z.fx('flame',x,y+.07,q,(.035,.07,.035))
    def courses(a,h=.2,d=.07,step=2.0,top=True,mat='statue_dark',skip=5):
        for i,w in enumerate(z.walls(a,.5)):
            L_=w['len']; k=max(1,int(L_/step)); t=(w['p1']-w['p0'])/L_
            for j in range(k):
                c=w['p0']+t*L_*(j+.5)/k
                if (i*3+j)%skip!=skip-1: z.put(A.plinth_course(L_/k-.02,h,d,mat,i*7+j),c[0],0,c[1],w['yaw'],area=a)
    def rocks(a,pts,size=(.4,.9),mat='cave_wall',moss=.0,sink=.10,tris=170,seed=0,col='mesh'):
        R=rs(seed+5); b=Mesh()
        for i,(x,q) in enumerate(pts): s=R.uniform(*size); b+=rock_big(int(R.integers(9)),.8,mat,tris,.75).scale(s/.8).rot(R.uniform(-15,15),R.uniform(0,360),R.uniform(-15,15)).move(x,floor_y(x,q,area=a)-sink*s,q)
        if moss: b+=moss_layer(b,amount=moss,thick=.045,seed=seed)
        z.put(b,0,0,0,area=a,col=col)
    def edge(a,step=1.0,off=.18,jit=.3,seed=0,skip=lambda x,q:False):
        """points along the walls of an area"""
        R=rs(seed); g=W(a).buffer(-off); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area); e=g.exterior; n=int(e.length/step); o=[]
        for i in range(n): p=e.interpolate((i+R.uniform(-jit,jit))*step); 
        for i in range(n):
            p=e.interpolate((i+R.uniform(-jit,jit))*step%e.length)
            if W(a).exterior.distance(p)<off+.05 and not skip(p.x,p.y) and clear(p.x,p.y,.55): o.append((p.x,p.y))
        return o
    door_near=lambda a,m=.9:(lambda x,q:any(W(b).distance(Point(x,q))<m for b in AREAS if b!=a and W(b).distance(W(a))<.02))
    def curtain(w,h,seed=0):
        """ragged algae, plane z=0, top edge uneven around y=h"""
        R=rs(seed); b=Mesh(); n=max(2,int(w/.24)); 
        for i in range(n):
            u=(i+.5+R.uniform(-.3,.3))/n-.5; hh=h*R.uniform(.45,1.)*(1.15-1.3*abs(u)); top=h*(1.02-.55*u*u)+R.uniform(-.14,.05)*h; b+=hang_card(('algae_hang','moss_hang','moss_hang')[i%3],[u*w,top,.025+.05*R.random()],hh*.55+.10,hh,R.normal(0,14),.10,seed*7+i)
        for i in range(n): u=R.uniform(-.5,.5); s=R.uniform(.05,.13); b+=lathe('algae',[(s,0),(s*.75,.02),(0,.03)],8).rot(90,0,0).scale(1,R.uniform(.6,1.4),1).move(u*w,h*(1.0-.5*u*u)+R.uniform(-.1,.05),-.004)
        return b
    def slime_wall(x,q,yf,seed=0,w=1.2,h=1.4,y=.8,a=None): X,Y,Z,yw=z.on_wall(x,q,yf,1.2,0); z.put(curtain(w,h,seed),X,y,Z,yw,area=a)

    # ================================================================== a39  the fire beetles' feast
    a='a39'; cx,cq=41.75,27.95; paths[:]=[[(34.8,26.2),(38.6,26.3),(40.6,25.3),(42.1,24.6),(42.1,23.8)]]
    z.put(B.giant_lizard_skeleton(3.1,1),cx,None,cq,62,area=a); z.solid(cx,0,cq,.62,.42,2.0,62,'bone'); fl=floor_y(cx,cq,area=a)
    
    for i,(x,q,w,y) in enumerate(((cx,cq,2.6,20),(cx-.9,cq-.8,1.6,80),(40.3,26.3,1.5,140),(38.4,26.4,1.3,95),(36.6,26.1,1.2,88),(42.2,25.3,1.2,10),(42.2,24.4,1.0,5))): fd('decal_slime',x,q,w,w*.8,y,a)
    fd('decal_blood_old',cx+.4,cq+.3,2.0,1.7,30,a); fd('decal_blood_drag',cx+.2,cq-1.6,1.0,1.8,8,a)
    def glob(x,q,s=.09,y=None,power=3.,a=a,c=AMBER,lit=True):
        y=floor_y(x,q,area=a) if y is None else y; g=sphere('ember',s*.62,9,6,.75).move(0,.01,0)+sphere('glass_amber',s,10,7,.72)
        for i in range(4): t=i*1.7+x; g+=sphere('glass_amber',s*r.uniform(.22,.45),7,5,.6).move(math.cos(t)*s*1.4,0,math.sin(t)*s*1.4)
        z.put(g,x,y-.012,q,r.uniform(0,360),area=a)
        if lit: z.light(x,y+s*1.6+.07,q,c,power*.72,.05,'A',.32,5,'gland')
    for i,(x,q,s,pw) in enumerate(((cx+.15,cq-.62,.13,4.5),(cx-1.25,cq+.55,.10,2.6),(43.35,26.5,.11,3.0),(39.55,27.4,.09,2.4),(41.2,29.55,.12,3.0),(37.6,25.75,.075,1.7),(35.6,26.65,.07,1.4),(42.75,24.75,.06,1.2))): glob(x,q,s,None,pw)
    for x,q,s in ((cx+.7,cq+.5,.05),(cx-.5,cq-.9,.05),(40.6,28.3,.05),(38.7,26.0,.045),(43.1,27.6,.06)): glob(x,q,s,lit=False)
    rocks(a,edge(a,.95,.20,seed=1,skip=door_near(a,.8)),(.35,1.0),moss=.25,seed=1); rocks(a,[(43.1,29.0),(39.6,29.1),(38.9,27.75)],(.8,1.2),moss=.3,seed=2)
    K.stalactite_field(z,a,18,1,.15,1.1,gap=.8,away=[(42,24.6,.8)]); K.pebble_scatter(z,a,60,1); MP(z,a,12,1,size=(.15,.45),where='wall|floor'); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2','moss_hang'],12,(.3,.7),'ceil',2)
    moss_at(39.5,1.6,27.0,205,.34,1.5,3,col=(.35,.95,.75)); moss_at(42.6,2.1,27,60,.28,1.2,4,col=(.35,.95,.75)); K.flowstone_on_walls(z,a,4,2)
    heap(['tr_bone_a','bone_rib','tr_bone_b','bone_vertebra','bone_jaw','rock_small_b','tooth_big'],cx-.4,cq+.4,2.0,13,1,a); heap(['tr_helmet','tr_spear','tr_boot_flat','tr_leather','tr_belt'],39.6,28.0,.8,5,2,a); heap(['rock_small_a','rock_small_b','rock_small_c','stick'],37.2,26.3,1.8,6,3,a)
    z.put(card('cobweb_sheet',1.1,.8),43.3,2.0,28.6,230,area=a)
    for i in range(2): z.fx('drip',r.uniform(39.6,43.4),3.2,r.uniform(25.6,29.4),(.3,.1,.3),rate=.5)
    z.fx('dust',41.5,1.2,27.3,(4,2.2,4),AMBER,.9); z.fx('steam',cx,fl+.35,cq,(.8,.5,.8),rate=.35); z.sound('drip_cave',41,1.6,27.5,.7,2.5)
    z.mood(a,(.030,.016,.008),2,17,'amb_cavern',.45)

    # ================================================================== a41  crawlway
    a='a41'; paths[:]=[]
    for i,(x,q,w,y) in enumerate(((42.2,23.4,1.0,5),(42.35,22.3,.95,-10),(42.4,21.2,1.0,6),(42.2,20.4,.9,20))): fd('decal_blood_drag' if i%2 else 'decal_slime',x,q,w,1.2,y,a); fd('decal_puddle',x+.1,q+.5,.7,.6,y*7,a)
    for i,(x,q,yf) in enumerate(((42.3,23.2,-90),(42.4,22.0,90),(42.3,21.3,-90),(42.4,20.7,90))):
        p,n=wall_at(x,.45,q,yf)
        if p is None: continue
        z.put(join(*[_xtal(.05+.05*(k%3),.009,i*5+k,'crystal_blue').rot(z=-55+k*22).rot(y=k*40) for k in range(6)]).rot(0,0,0),p[0],p[1]-.05,p[2],yf+180,area=a); z.light(p[0]+n[0]*.14,p[1]+.05,p[2]+n[2]*.14,ICE if i%2 else TURQ,.42,.03,'A',.14,2.2,'crystal')
    K.pebble_scatter(z,a,45,2,size=(.012,.05)); K.stalactite_field(z,a,16,2,.05,.14,mites=0,thick=.6); MP(z,a,9,2,size=(.08,.22),hang=False)
    heap(['tr_bone_b','rock_small_b','stone_small','tr_boot_flat'],42.4,22.3,1.4,6,4,a,free=True,mind=.35); z.fx('drip',42.3,1.0,21.6,(.4,0,1.2),rate=.8); z.sound('drip_cave',42.3,.6,21.8,.4,1.2)
    z.mood(a,(.012,.030,.030),1.5,12,'amb_cavern',.35)

    # ================================================================== a42  dripping grotto
    a='a42'; paths[:]=[[(34.8,20.0),(37.4,19.6),(39.0,18.6),(41.1,18.9),(42.2,20.3)],[(39.0,18.6),(40.6,16.6),(39.6,14.9),(39.8,13.0)]]
    way=[(x,q,.62) for p in paths for x,q in [LineString(p).interpolate(t).coords[0] for t in np.arange(0,LineString(p).length,.45)]]
    K.stalactite_field(z,a,28,4,1.4,2.9,mites=.45,gap=.62,low=True,away=way,thick=1.15); K.stalactite_field(z,a,60,5,.25,1.5,mites=.0,thick=.85)
    for i,(x,q) in enumerate(((38.35,15.6),(42.45,16.4),(41.9,14.6),(37.95,17.6))): fy=floor_y(x,q,area=a); z.put(K.column_drip(z.ceil(x,q)-fy,i+3,.15),x,fy,q,area=a); z.cyls.append(dict(c=np.array([x,1.4,q]),r=.2,hh=1.4,q=[0,0,0,1],surface='stone'))
    for i,(x,q,s,c,m) in enumerate(((42.4,17.6,.62,ICE,'crystal_blue'),(38.6,16.7,.55,ROSE,'glass_purple'),(41.7,15.3,.5,ICE,'crystal_blue'),(38.8,14.2,.42,ROSE,'glass_purple'),(36.2,20.45,.40,ICE,'crystal_blue'),(41.0,19.9,.42,ICE,'crystal_blue'),(37.9,18.55,.38,TURQ,'crystal_blue'))):
        z.put(crystal_cluster(i+2,s,12,m,'cave_wall'),x,None,q,i*50,area=a); fy=floor_y(x,q,area=a); z.light(x+(40.2-x)*.18,fy+s*.9+.15,q+(17-q)*.18,c,[4.2,4.6,3.4,2.8,2.2,2.6,2.0][i],.07,'A',.45,6,'crystal'); i%3==0 and z.fx('motes',x,fy+.6,q,(1.6,1.2,1.6),c,.8)
    K.crystals_on_surface(z,a,11,3,(.08,.26)); K.crystals_on_surface(z,a,8,5,(.08,.2),mat='glass_purple')
    for i,(x,q,rx,rz) in enumerate(((40.9,17.6,.85,.7),(39.2,16.0,.6,.8),(38.6,19.4,.8,.5),(41.6,19.6,.7,.45),(40.6,14.6,.5,.6),(36.3,19.7,.75,.4))): puddle(z,x,q,rx,rz,floor_y(x,q,area=a)+.028,seed=i,area=a)
    for x,q in((40.4,18.9),(39.8,13.9),(37.3,20.0)): fd('decal_puddle',x,q,1.1,.9,r.uniform(0,360),a)
    z.light(40.2,2.2,16.4,(.42,.66,1),2.2,.35,'A',0,6,'seep',False); K.flowstone_on_walls(z,a,7,3,(.03,.10)); K.pebble_scatter(z,a,60,3); MP(z,a,10,3,size=(.12,.36))
    heap(['stalactite_shard','crystal_shard','rock_small_b','stone_flat','crystal_shard'],40.2,16.8,2.6,13,5,a); heap(['mushroom_glow','mushroom_b'],37.6,19.0,.7,6,6,a); z.prop('bucket_iron',42.55,None,18.7,40,area=a); z.prop('tr_boot',35.4,None,19.55,70,area=a)
    for i in range(7): x,q=way[int(r.integers(len(way)))][:2] if i<4 else (r.uniform(38.2,42.6),r.uniform(14.2,19.6)); z.fx('drip',x,2.7,q,(.25,0,.25),rate=.8+.5*r.random())
    z.fx('mist',40.2,.35,17,(4.5,.6,5.5),(.7,.9,1),.6); z.sound('drip_cave',40.3,1.8,16.6,1.0,3.5); z.sound('drip_cave',36.5,1.5,19.8,.6,2)
    z.mood(a,(.016,.024,.036),2.5,17,'amb_cavern',.65)

    # ================================================================== a43  holes and crevices
    a=a43='a43'; ln=lambda q:(lambda b:(b[0]+b[2])/2)(W(a43).intersection(LineString([(30,q),(50,q)])).bounds)
    paths[:]=[[(ln(q),q) for q in np.arange(-8.2,13.1,1.5)]]; H=Holes(); jobs=[]
    for i,q in enumerate((10.2,6.9,3.6,-2.6,-5.6)): z.light(ln(q)+.35*(-1)**i,2.15,q,((.34,.90,.62),(.30,.62,.95))[i%2],4.2,.25,'A',0,6,'seep',False)
    lx=ln(1.9)-.62; lantern(lx,floor_y(lx,1.9,area=a43),1.9,7.5,a=a43); heap(['rope_coil','tr_bone_a','stick'],lx+.05,2.4,.4,3,41,a43,free=True)      # somebody marked the low side passage
    items=[('gem_emerald',(.2,1,.35),1.3),('statuette_unicorn',(1,.72,.25),.9),(None,None,0),('dagger_serrated',(.55,.8,1),.45),('key_iron',(1,.62,.25),.5),(None,TURQ,.45),('scroll',(1,.8,.45),.55),('mummified_rat',None,0),('star_brass',(1,.75,.3),.7),('glove_leather',(.6,.9,.7),.35),(None,None,0),('tr_bone_b',(.9,.3,.25),.35),(None,MOSS,.5),('coin_silver',(.6,.8,1),.4)]
    for i,(nm,col,pw) in enumerate(items):
        q=11.6-i*1.42+(.25 if i%3 else -.2); yf=90 if i%2 else -90; y=(1.28,1.05,1.5,1.18,.92)[i%5]
        if yf==-90 and (-.95<q<1.5 or -7.2<q<-4.9): yf=90; y+=.12
        p,n=wall_at(ln(q),y,q,yf)
        if p is None: continue
        n=np.array([-math.copysign(1,yf),0,n[2]*.6]); n/=np.linalg.norm(n); rr=(.17,.20,.15,.19)[i%4]; H.add(p,n,rr*1.02,.5); jobs.append((p,n,rr,nm,col,pw,i))
    def keep43(c,n,m): return H.keep(c)
    def keepv(area,holes):
        if area not in z.hide: z.hide.append(area)
        me=Mesh()
        for mat,v,f,u in _W.shell()[area]:
            kv=holes.keep(v); k=kv[f].all(1)&holes.keep(v[f].mean(1)); me.add(mat,v,f[k],u)
        z.shell(me,area)
    keepv(a,H)
    for p,n,rr,nm,col,pw,i in jobs:
        z.put(rock_hole(rr,.52,i,.56),*(p+n*.01),yaw_to(n[0],n[2]),area=a,col='mesh',surface='stone'); fy=p[1]-rr*.80*1.25+.015; c=p-n*.13
        t=np.linspace(0,2*pi,17); vr=np.vstack([np.stack([np.cos(t)*k,np.sin(t)*k*1.2,t*0-d_],1) for k,d_ in((rr*1.12,.03),(.55,.05),(.95,.12))]); z.put(Mesh().add('cave_wall',vr,[f for q_ in(0,17) for j in range(16) for f in([q_+j,q_+j+17,q_+j+18],[q_+j,q_+j+18,q_+j+1])],vr[:,:2]/4),*p,yaw_to(n[0],n[2]),area=a)      # backing behind the ragged cut
        if nm: z.prop(nm,c[0],fy,c[2],yaw_to(n[0],n[2])+r.uniform(-40,40),area=a)
        if nm=='star_brass':
            for k in range(4): z.prop('star_brass',c[0]+r.uniform(-.04,.04),fy+.02*k,c[2]+r.uniform(-.06,.06),k*70,area=a)
        if nm=='coin_silver':
            for k in range(3): z.prop('coin_silver',c[0]+r.uniform(-.05,.05),fy,c[2]+r.uniform(-.05,.05),k*70,area=a)
        if col: e=p-n*.02; z.light(e[0],p[1]+rr*.80,e[2],col,pw*.30,.02,'A',.16,2.0,'hole')
        if i%3==0: z.put(hang_card('moss_hang',p+n*.10+[0,rr*1.2,0],.34,.30,yaw_to(n[0],n[2]),.1,i),0,0,0,area=a)
        if i%4==1: wd('decal_slime',ln(p[2]),p[1]-.45,p[2],90 if n[0]<0 else -90,.5,.7,a=a)
    for i,(q,yf,y,c,pw) in enumerate(((10.6,90,2.0,MOSS,1.9),(7.0,-90,1.9,(.3,1,.75),2.0),(3.2,90,2.1,MOSS,1.9),(-2.4,90,1.9,(.3,1,.75),2.0),(-3.9,-90,2.2,MOSS,1.7),(-7.3,90,1.8,TURQ,1.8))): moss_at(ln(q),y,q,yf,.32,pw,i+20,col=c)
    rocks(a,edge(a,1.5,.16,seed=3,skip=door_near(a,.7)),(.25,.6),moss=.35,seed=3,tris=130); K.stalactite_field(z,a,32,6,.15,1.0,mites=.12,gap=.95); K.flowstone_on_walls(z,a,6,4); K.pebble_scatter(z,a,75,4); MP(z,a,16,4,size=(.12,.4)); RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_3','moss_hang'],20,(.25,.7),'ceil',4)
    z.put(K.column_drip(z.ceil(37.95,6.0)-floor_y(37.95,6.0,area=a),8,.16),37.95,None,6.0,area=a,col=None); z.cyls.append(dict(c=np.array([37.95,1.4,6.0]),r=.24,hh=1.4,q=[0,0,0,1],surface='stone')); K.crystals_on_surface(z,a,10,6,(.07,.2))
    for q in(9.5,5.1,1.8,-2.6,-6.4): fd('decal_puddle' if int(q)%2 else 'decal_guano',ln(q)+r.uniform(-.4,.4),q,.9,.8,r.uniform(0,360),a); fd('decal_slime',ln(q),q-1,.7,1.4,r.uniform(-20,20),a); int(q)%2 and z.fx('drip',ln(q)+.3,2.8,q-.6,(.3,0,.6),rate=.6)
    heap(['rock_small_a','stick','tr_bone_b','rock_small_b','stone_flat'],ln(8),8,2.2,6,8,a); heap(['rock_small_b','tr_bone_a','bone_vertebra','stone_small'],ln(-3),-3,2.6,6,9,a); heap(['star_brass','pouch'],ln(3.4),3.4,.7,3,10,a)
    z.fx('dust',ln(4),1.4,4,(3,2,8),(.6,1,.7),.8); z.fx('mist',ln(-5),.3,-5,(2.4,.5,5),(.7,1,.9),.5); z.sound('wind_tunnel_far',ln(6),1.5,6,.5,4); z.sound('river_rush_far',ln(-7),1.5,-7,.5,4); z.sound('rat_scratch_far',ln(2)+1.5,1.2,2,.4,1.5)
    z.mood(a,(.012,.028,.020),2.5,19,'amb_cavern',.55)

    # ================================================================== portals between masonry and cave / rooms
    z.put(A.rib(1.56,2.1,'flat',.30,'sandstone',1),37.50,0,.26,90,area='c44'); z.put(A.rib(1.56,2.1,'flat',.30,'sandstone',2),31.42,0,.26,90,area='c44')
    z.put(A.arch_portal(1.04,2.04,.42,'pale',3,fill=(1.42,2.42)),37.55,0,-6.03,90,area='c45e'); z.put(A.arch_portal(1.04,2.04,.42,'pale',4,fill=(1.42,2.42)),27.02,0,-6.03,90,area='c45e')
    z.put(A.arch_portal(1.04,2.04,.42,'pale',5,fill=(1.42,2.42)),22.28,0,-5.94,90,area='c45w'); z.put(A.arch_portal(1.04,2.04,.42,'stone',6,fill=(1.42,2.42)),20.62,0,-5.94,90,area='c45w')
    z.put(A.arch_portal(1.12,2.06,.42,'pale',7,fill=(1.54,2.42)),36.05,0,-12.17,90,area='c47'); z.put(A.arch_portal(1.12,2.06,.46,'pale',8,fill=(1.54,2.42)),29.78,0,-12.17,90,area='c47'); z.put(A.arch_portal(1.04,2.04,.42,'stone',9,fill=(1.42,2.42)),19.89,0,-8.02,0,area='c48')
    for s in(-1,1): z.put(A.pillar(2.62,'square',.19,'sandstone',5+s),39.2+s*1.52,0,-8.33,0,area='a46',col='box',surface='stone')
    z.put(A.ceiling_beam(3.5,.34,.36,'sandstone',4,0,False),39.2,3.0,-8.33,0,area='a46')

    # ================================================================== c44 + a44  the den
    a='c44'; paths[:]=[[(31.3,.26),(37.6,.26)]]; courses(a,.2,.06)
    for i,x in enumerate((33.3,35.4)): z.put(A.rib(1.56,2.1,'flat',.22,seed=i+5),x,0,.26,90,area=a)
    for i,x in enumerate((32.2,34.2,36.3)): fd('decal_slime',x,.2,1.3,.9,85+i*7,a); wd('decal_moss',x,.8,.26,180*(i%2),.9,.9,a=a); slime_wall(x+.4,.26,180*((i+1)%2),i,.8,1.1,.75,a)
    for i in range(7): x=32+i*.78; z.put(card('riverweed',.35,.45).rot(78,0,0).rot(0,r.uniform(60,120),0),x,.03,.26+(-1)**i*.45,area=a)
    moss_at(34.4,1.2,.26,0,.26,1.4,31,col=(.4,1,.55),a=a); heap(['tr_bone_b','eggshell_half','rock_small_b','bone_rib','stick'],34.3,.26,2.8,8,11,a); z.fx('mist',34.4,.25,.26,(5,.3,1),(.8,1,.8),.4); z.mood(a,(.028,.022,.010),2,13,'amb_lizard',.35)
    a='a44'; nx,nq=28.85,.10; paths[:]=[[(31.3,.26),(30.6,.3)]]; z.put(D.nest_giant(1.42,2),nx,0,nq,20,col='mesh',area=a,surface='foliage')
    for i,(x,q) in enumerate(((0,.05),(.27,.12),(-.24,.17),(.10,-.25),(-.18,-.20),(.36,-.17),(-.02,.36))): z.prop('egg_lizard',nx+x,.12+.02*(i%2),nq+q,i*51,r.uniform(-14,14),r.uniform(-14,14),1.0,area=a)
    for i,w in enumerate(z.walls(a,.7)): m=(w['p0']+w['p1'])/2; z.put(A.plinth_course(w['len']-.02,.18,.06,'statue_dark',i),m[0],0,m[1],w['yaw'],area=a); (i%3==0) and z.put(A.pillar(1.34,'engaged',.13,'sandstone',i),*np.insert(m,1,0),w['yaw'],area=a,col='box',surface='stone')
    for i in range(9): t=i*.7+.2; m=rock('ember' if i%3 else 'coal',.07+.03*(i%2),i,40,.5); z.put(m,nx+1.50*math.cos(t),-.01,nq+1.46*math.sin(t),i*40,area=a)
    for x,q,p in((nx+1.05,nq+1.0,3.2),(nx-1.0,nq-1.05,3.0),(nx+.9,nq-1.15,2.2)): z.light(x,.34,q,(1,.46,.16),p,.09,'F',.30,5,'warm stones'); z.fx('steam',x,.1,q,(.4,.9,.4),rate=.3)
    z.light(nx,.95,nq,(1,.62,.30),2.0,.25,'A',0,4,'nest',False); moss_at(29.4,1.0,.1,150,.26,1.0,33,col=(.35,1,.7),a=a)
    z.put(shed_skin(1.9,2).scale(1,1.2,1),30.35,.01,1.45,148,area=a); z.put(shed_skin(1.3,5),30.5,.01,-1.2,35,area=a); wd('decal_scratches',29,.9,.1,-90,1.1,.8,a=a); wd('decal_scratches',29,1.0,.1,30,.9,.8,20,a=a)
    for i,(x,q) in enumerate(((30.6,.9),(30.4,-.8),(28.9,1.9))): fd('decal_guano',x,q,.8,.7,i*70,a); fd('decal_straw',x-.2,q,.9,.8,i*40,a)
    z.prop('ring_silver',30.75,None,-.35,10,area=a); z.prop('bone_hand',30.70,None,-.52,200,area=a); z.prop('pouch_coins',30.35,None,1.05,40,area=a); heap(['coin_gold','coin_silver','coin_gold'],30.4,1.1,.35,7,12,a,free=True,mind=.05); heap(['eggshell_half','tr_bone_b','bone_rib','tr_fishbone_a','skull_lizard'],30.1,0,1.6,10,13,a)
    RT.cards_on_surface(z,a,['roots_hang_1','roots_hang_2'],8,(.15,.35),'ceil',5); z.sound('fire_crackle',nx,.2,nq,.18,1.0); z.fx('dust',29.2,.9,.1,(3,1.3,3),AMBER,.7); z.mood(a,(.040,.022,.008),1.5,10,'amb_lizard',.25)

    # ================================================================== a45  the drowned bathhouse
    a='a45'; C=W(a).centroid; cx,cq=C.x,C.y; reshell(z,a,lambda c,n,m:~((n[:,1]>.9)&(c[:,1]<.05))); RX,RZ=1.32,1.95; N=40; th=np.linspace(0,2*pi,N+1); E=[]
    for t in th: d=np.array([math.cos(t)*RX,math.sin(t)*RZ]); far=W(a).exterior.intersection(LineString([(cx,cq),(cx+d[0]*5,cq+d[1]*5)])); far=far if far.geom_type=='Point' else far.geoms[0]; E.append((far.x-cx,far.y-cq))
    E=np.array(E); I=np.stack([np.cos(th)*RX,np.sin(th)*RZ],1); m=Mesh(); tt=tile('tile_green')
    def ringq(P0,y0,P1,y1,uvh=None):
        V=np.vstack([np.stack([P0[:,0],np.full(N+1,y0),P0[:,1]],1),np.stack([P1[:,0],np.full(N+1,y1),P1[:,1]],1)]); s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P0,axis=0).T))]); U=V[:,[0,2]]/tt if uvh is None else np.vstack([np.stack([s,s*0],1),np.stack([s,s*0+uvh],1)])/tt
        F=[f for j in range(N) for f in ([j,j+1,N+2+j],[j,N+2+j,N+1+j])]; F=np.array(F); t3=V[F]; nn=np.cross(t3[:,1]-t3[:,0],t3[:,2]-t3[:,0]); w=np.array([0,1.,0]) if uvh is None else None
        s_=(nn[:,1] if w is not None else -(nn[:,[0,2]]*t3.mean(1)[:,[0,2]]).sum(1)); F[s_<0]=F[s_<0][:,::-1]; m.add('tile_green',V+[cx,0,cq],F,U)
    for k in range(3): ringq(I+(E-I)*k/3,0,I+(E-I)*(k+1)/3,0)
    P0=I; y=0
    for k in range(3): ringq(P0,y,P0,y-.16,.16); y-=.16; q=1-.17*(k+1) if k<2 else 0; P1=I*q; ringq(P0,y,P1,y); P0=P1
    z.shell(m,a); z.put(tube('statue_stone',np.stack([I[:,0]*1.03,I[:,0]*0+.005,I[:,1]*1.03],1),.055,7,False).map(lambda v:v*[1,.7,1]),cx,0,cq,area=a)
    puddle(z,cx,cq,RX*.86,RZ*.86,-.115,seed=2,area=a,n=30); V=np.vstack([[0,0,0],np.stack([I[:,0],I[:,0]*0,I[:,1]],1)]); z.put(Mesh().add('water_still',V,[[0,j+2,j+1] for j in range(N)],V[:,[0,2]]/2.5),cx,-.12,cq,area=a)
    for i in range(17): t=r.uniform(0,6.28); q=math.sqrt(r.random())*.88; s=r.uniform(.06,.21); z.put(lathe('algae',[(s,0),(s*.8,.012),(0,.016)],9).scale(1,1,r.uniform(.6,1)),cx+math.cos(t)*q*RX,-.112,cq+math.sin(t)*q*RZ,r.uniform(0,360),area=a)
    for x,q,p in((0,0,4.2),(.45,1.05,2.8),(-.45,-1.05,2.8)): z.light(cx+x,-.27,cq+q,TURQ,p,.03,'A',.30,6,'pool')
    z.light(cx+.2,2.55,cq-.3,(.62,1,.86),4.5,.10,'A',.2,6,'oculus'); z.fx('shaft',cx+.1,2.9,cq-.2,(.9,2.9,.9),(.45,.9,.75),1.2); hole=[(math.cos(t)*(.34+.09*math.sin(t*3)+.05*math.sin(t*7)),math.sin(t)*(.30+.06*math.sin(t*4))) for t in np.arange(16)/16*2*pi]; V=np.array([[0,0,0]]+[[x,0,q] for x,q in hole]); z.put(Mesh().add('coal',V,[[0,i+1,(i+1)%16+1] for i in range(16)],V[:,[0,2]]),cx,z.ceil(cx,cq)-.05,cq,area=a); z.put(Mesh().add('coal',V,[[0,(i+1)%16+1,i+1] for i in range(16)],V[:,[0,2]]),cx,z.ceil(cx,cq)-.05,cq,area=a); z.put(RT.root_hang(.8,4,8,spread=.22),cx+.15,2.98,cq,area=a)
    s0=0
    for i,w in enumerate(z.walls(a,.6)):
        L_=w['len']; m0=(w['p0']+w['p1'])/2; yw=w['yaw']; hb=.62; b=quad('wall_band_lettering',(-L_/2-.02,0,.022),(L_/2+.02,0,.022),(L_/2+.02,hb,.022),(-L_/2-.02,hb,.022),3,1,uv='fit').map(lambda v:v); v,f,u=b.parts['wall_band_lettering']; b.parts['wall_band_lettering']=(v,f,u*[(L_+.04)/3.31,1]+[s0/3.31,0]); s0+=L_
        for yy in(-.05,hb): b+=box('bronze',L_+.05,.05,.05,.012).move(0,yy,.022)
        z.put(b,m0[0],1.08,m0[1],yw,area=a); z.put(A.plinth_course(L_,.14,.05,'statue_stone',i),m0[0],0,m0[1],yw,area=a)
        n=w['n']
        if abs(m0[1]-cq)>1.9: z.put(box('tile_green',L_+.10,.40,.36,.025,2)+box('statue_stone',L_+.14,.05,.40,.018).move(0,.40,.01),m0[0]+n[0]*.17,0,m0[1]+n[1]*.17,yw,area=a,col='box',surface='ceramic')
        if i%3!=1: z.put(curtain(.7+.4*(i%2),.7,i),m0[0]+n[0]*.02,1.02 if i%2 else .55,m0[1]+n[1]*.02,yw,area=a)
    for s in(-1,1):
        q=cq+s*2.98; yw=0 if s<0 else 180; z.put(lizard_colossus(1500).scale(.40),cx,.72,q-s*.06,yw,area=a); z.put(quad('waterfall',(-.045,0,0),(.045,0,0),(.03,.27,-.05),(-.03,.27,-.05),1,3),cx,.68,q-s*.42,yw,area=a); z.put(lathe('statue_stone',[(0,0),(.12,0),(.10,.12),(.14,.2),(.24,.24),(.24,.27),(.20,.27),(.0,.22)],14),cx,.42,q-s*.42,area=a); z.sound('drip_cave',cx,.9,q-s*.4,.5,1.2)
    for i in range(9): t=i*.7+.3; e=np.array([math.cos(t)*1.9,math.sin(t)*2.45]); fd('decal_slime' if i%2 else 'decal_puddle',cx+e[0],cq+e[1],1.0,.9,i*50,a,h=.012+.002*(i%3))
    paths[:]=[[(22.3,cq),(27,cq)]]; heap(['bucket_wood','bottle_green','tr_rag_a','bowl','tr_boot_flat'],cx-1.2,cq+2.2,.8,5,14,a,mind=.25); heap(['stone_flat','brick_loose','tr_bone_b','tr_fishbone_a','bottle_flask'],cx+1.3,cq-2.1,.9,7,15,a,mind=.2); z.prop('candle_stub',cx+.6,.45,cq-2.72,area=a); z.prop('tr_rag_b',cx-.75,.45,cq+2.68,40,area=a); z.prop('mug',cx-.35,.45,cq+2.75,40,area=a)
    z.fx('mist',cx,.15,cq,(2.4,.3,3.4),(.5,1,.85),.9); z.fx('bubbles',cx,-.10,cq,(1.6,.05,2.4),rate=.8); z.fx('drip',cx+.2,2.8,cq+.1,(.2,0,.2),rate=1.2); z.fx('drip',cx-.7,2.5,cq-1.2,(.3,0,.3),rate=.6); z.mood(a,(.010,.045,.036),2,14,'amb_lizard',.75)

    # ================================================================== corridors c45e c45w c47 c48
    a='c45e'; qc=-6.03; paths[:]=[[(27,qc),(37.6,qc)]]; courses(a,.22,.07,1.8)
    for i,x in enumerate((29.0,31.1,33.2,35.4)): z.put(A.arch_portal(1.06,2.04,.22,'pale' if i%2 else 'stone',i+20,fill=(1.42,2.42)),x,0,qc,90,area=a)
    sconce(30.0,qc,0,1.5,4.2,a); sconce(34.3,qc,180,1.5,4.2,a); moss_at(32.2,.9,qc,180,.24,1.1,41,col=TURQ,a=a); None
    for i,x in enumerate((28.0,32.0,36.5)): slime_wall(x,qc,180*(i%2),i+7,1.1,1.2,.45,a); fd('decal_puddle',x+.7,qc+.1,1.2,.9,i*60,a); wd('decal_water_stain',x+.9,1.0,qc,180*((i+1)%2),1.1,1.3,a=a)
    wd('serpent_panel',28.3,1.1,qc,180,.9,.9,a=a); wd('sign_jorg',32.15,1.35,qc,0,1.7,.26,a=a); [z.put(A.broken_block(k+2,.3),35.0+(k%3-1)*.34,-.02,qc+.60-(k//3)*.2,k*50,area=a) for k in range(5)]; z.put(RT.root_drape(1.0,1.3,3),33.9,1.05,qc-.70,0,area=a)
    heap(['brick_loose','rock_small_b','tr_bone_b','stick','tr_fishbone_b','stone_flat'],32.2,qc,4.6,10,16,a); z.fx('mist',32.3,.25,qc,(9,.35,1.1),(.6,1,.8),.5); z.fx('drip',31.8,2.3,qc,(1,0,.4),rate=.7); z.mood(a,(.014,.030,.018),2,16,'amb_lizard',.55)
    a='c45w'; courses(a,.2,.06); fd('decal_puddle',21.4,-5.9,1.1,.9,20,a); slime_wall(21.4,-5.9,180,3,.9,1.1,.5,a); sconce(21.45,-5.9,0,1.5,3.2,a); heap(['stone_flat','tr_fishbone_b'],21.4,-5.9,.6,3,17,a,free=True); z.mood(a,(.012,.034,.026),2,14,'amb_lizard',.55)
    a='c47'; qc=-12.17; paths[:]=[[(29.7,qc),(36.1,qc)]]; courses(a,.22,.07)
    for i,x in enumerate((31.4,34.2)): z.put(A.arch_portal(1.14,2.06,.24,'pale',i+24,fill=(1.54,2.42)),x,0,qc,90,area=a)
    for s in(0,180): sconce(35.1,qc,s,1.5,3.6,a)
    for i,x in enumerate((30.5,32.8,35.2)): slime_wall(x,qc,180*(i%2),i+11,1.0,1.2,.45,a); fd('decal_slime' if i%2 else 'decal_guano',x,qc,1.2,1.0,i*70,a)
    [z.put(A.broken_block(k+2,.3),32.7+(k%3-1)*.34,-.02,qc+.64-(k//3)*.2,k*50,area=a) for k in range(5)]; wd('sign_jorg',32.8,1.45,qc,180,1.8,.28,a=a); heap(['tr_fishbone_a','tr_bone_a','brick_loose','rock_small_b','driftwood_small'],32.5,qc,2.8,7,18,a); fd('decal_moss',33.4,qc-.3,1.3,1.0,30,a); z.fx('mist',32,.3,qc,(6,.4,1.2),(.6,1,.9),.6); z.mood(a,(.012,.036,.028),2,16,'amb_lizard',.55)
    a='c48'; xc=19.89; paths[:]=[[(xc,.9),(xc,-8.1)]]; courses(a,.2,.06)
    for i,q in enumerate((-.7,-2.8,-4.7,-6.95)): z.put(A.rib(1.43 if i%2 else 1.34,2.44 if i%2 else 2.35,'wood' if i%2 else 'vault',.2,seed=i+9),xc,0,q,0,area=a)
    hy=1.66; z.put(T.hook(1.0,2),xc-.53,1.93,-1.75,90,area=a); lantern(xc-.46,hy-.05,-1.75,6.0,'gnome lantern',a); z.put(box('wood_dark',.30,.05,.07,.01),xc-.60,hy-.07,-1.75,area=a)
    z.prop('crate_small',xc+.50,0,-1.55,86,area=a); z.prop('basket_fish',xc+.50,.285,-1.55,80,area=a); z.prop('basket_empty',xc+.46,None,-2.2,30,area=a); z.prop('bu_welly_small',xc-.48,None,-1.1,80,area=a); z.prop('bu_welly_small',xc-.42,None,-1.35,65,area=a); z.prop('rope_coil',xc+.44,None,-3.6,0,area=a); z.prop('oar',xc-.60,None,-3.4,0,-78,area=a)
    for i,q in enumerate((.3,-1.0,-2.4,-3.8,-5.2,-6.6)): fd('decal_gnome_footprints',xc+(-1)**i*.12,q,.5,1.0,180 if i%2 else 4,a)
    moss_at(xc,1.0,-6.0,90,.22,1.1,44,col=TURQ,a=a); slime_wall(xc,-7.4,-90,5,.8,1.1,.5,a); wd('decal_water_stain',xc,1.0,-3.7,90,1.1,1.2,a=a); wd('decal_crack_2',xc,1.1,-.1,-90,.9,.9,a=a); heap(['tr_float','fish_a','tr_fishbone_b','stone_small','hook_chain'],xc,-4.6,3.2,6,19,a); z.put(card('net_fishing',1.1,1.0),xc+.655,.95,-5.75,-90,area=a); z.fx('dust',xc,1.3,-2,(1.2,1.6,4),WARM,.6); z.mood(a,(.018,.024,.018),2,15,'amb_gnome',.45)

    # ================================================================== a46  the lizard shrine
    a='a46'; X0,Q0,X1,Q1=W(a).bounds; zc=-12.94; paths[:]=[[(36.1,-12.17),(41.2,-12.6)],[(39.2,-8.3),(39.2,-12.4)],[(39.2,-12.4),(39.2,-16.0)]]
    alt=god_relief(slim(ST.lizard_god_altar(6.0,3.3),.72,.4)).scale(-1,1,1); z.put(alt,X1,0,zc,-90,area=a,col='mesh',surface='stone'); z.statics[-1]['slim']=1
    al=lambda x,y,zz:(X1-zz,y,zc+x)            # altar-local (x along the wall seen from the front, zz out of the wall) -> world
    bx,by,bz=al(1.95,1.30,1.35); z.prop('bowl_gecko_gold',bx,by,bz,20,area=a); z.light(bx-.10,by+.30,bz,(1,.74,.28),3.2,.05,'A',.26,4,'gold bowl')
    for i in range(6): z.prop('coin_gold' if i%3 else 'coin_silver',bx+r.uniform(-.05,.05),by+.05+.012*i,bz+r.uniform(-.05,.05),i*40,area=a)
    for q,yw,s in((P(0,366)[1],-68,1),(P(0,527)[1],-112,2)): x=P(1928,0)[0]-.15; q=float(np.clip(q,Q0+.62,Q1-.62)); z.put(slim(ST.lizardman_dancer(s),.6,.7),x,0,q,yw,area=a); z.cyls.append(dict(c=np.array([x,.95,q]),r=.42,hh=.95,q=[0,0,0,1],surface='stone')); z.light(x-.75,.32,q,EMER,1.8,.06,'A',.16,4,'emerald moss'); z.put(patch_free_glow(.24,int(s)),x-.72,.0,q,area=a)
    for q,yw,s in((Q0+.52,48,1),(Q1-.52,132,2)): z.put(ST.black_skeleton(s,'guard' if s==1 else 'rest'),X0+.55,0,q,yw,area=a); z.cyls.append(dict(c=np.array([X0+.55,.9,q]),r=.3,hh=.9,q=[0,0,0,1],surface='bone'))
    gly=['sign_jorg','serpent_panel']
    for i,(x,q) in enumerate(((37.75,-15.45),(40.45,-15.75),(37.75,-10.15),(40.75,-9.95))):
        h=z.ceil(x,q)-.02; z.put(A.pillar(h,'round',.19,'sandstone',i),x,0,q,i*30,area=a); z.cyls.append(dict(c=np.array([x,h/2,q]),r=.24,hh=h/2,q=[0,0,0,1],surface='stone')); b=Mesh()
        for k,(y0,hh) in enumerate(((.72,.30),(1.32,.42),(2.0,.26))): t=np.linspace(0,2*pi,13); V=np.vstack([np.stack([np.sin(t)*.203,t*0+y,np.cos(t)*.203],1) for y in(y0,y0+hh)]); U=np.vstack([np.stack([t/(2*pi)*(1.27/(hh*6.5)) if k!=1 else t/(2*pi)*3,t*0+v],1) for v in(0,1)]); b.add('sign_jorg' if k!=1 else 'serpent_panel',V,[f for j in range(12) for f in([j,j+1,j+14],[j,j+14,j+13])],U)
        z.put(b,x,0,q,i*40,area=a); z.put(curtain(.34,.8,i),x-.20,1.5,q,-90,area=a)
    def fire(x,q,power=8,s=1.,h=.95):
        z.put(brazier(.26*s,h,int(x*10)%7,fire=False),x,0,q,20,area=a); z.cyls.append(dict(c=np.array([x,h/2,q]),r=.26*s,hh=h/2,q=[0,0,0,1],surface='metal')); z.fx('fire',x,h-.02,q,(.42*s,.62*s,.42*s),(.55,1.05,.34)); z.fx('embers',x,h+.2,q,(.4,1.4,.4),(.5,1.6,.5),.7); z.light(x,h+.36,q,GG,power,.09,'F',.55,9,'greenfire'); z.sound('fire_crackle',x,h,q,.6,2.0)
    fire(41.25,-15.75,8); fire(41.25,-10.1,8); fire(36.75,-14.1,3.2,.85,.85); fire(36.75,-10.2,3.2,.85,.85)
    z.light(42.3,.30,zc,TURQ,3.2,.12,'A',0,6,'altar foot',False); z.light(X1-.35,3.05,zc,(.3,1,.62),2.8,.2,'A',0,5,'behind the crest',False); z.light(39.1,3.1,zc,(.45,.95,.85),2.2,.3,'A',0,7,'dome',False)
    for i,(x,zz,s) in enumerate(((-1.35,1.62,1),(.55,1.55,2))): p=al(x,.92,zz); z.put(D.candle_cluster(4,s,'wax_white'),*p,i*70,area=a); (1) and (z.light(p[0]-.02,p[1]+.24,p[2],WARM,3.0,.03,'F',.18,4,'candle'),z.fx('flame',p[0],p[1]+.15,p[2],(.03,.07,.03)))
    for i,(n_,x,zz) in enumerate((('fish_a',.1,1.75),('egg_lizard',-.9,1.6),('egg_lizard',-.72,1.72),('skull_sheep',.9,1.45),('gem_emerald',-.2,1.55),('gem_emerald',-.12,1.62),('coin_gold',.3,1.5),('coin_gold',.36,1.58),('tr_fishbone_a',-1.7,1.7),('fruit_cluster',1.6,1.5),('horn_ram',-.15,1.38),('chalice_silver',.72,1.85),('bracelet',-1.1,1.85))): p=al(x,.93,zz); z.prop(n_,p[0],p[1],p[2],i*47,area=a)
    for i,(x,y,zz,w,h) in enumerate(((-2.55,1.0,.55,1.0,1.5),(2.6,1.1,.55,1.0,1.4),(-1.1,.15,2.10,.9,.75),(.9,.12,2.10,1.1,.8),(1.95,.55,1.62,.5,.7),(-1.95,.9,1.30,.5,.7),(0,2.2,1.0,.8,.6))): p=al(x,y,zz); z.put(curtain(w,h,i+30),p[0],p[1],p[2],-90,area=a)
    for i,(x,q,yf) in enumerate(((38,-13,180),(40.3,-13,180),(38.5,-14.5,-90),(38.5,-9.6,-90),(37,-16.6,180),(41.6,-9.2,0))): slime_wall(x,q,yf,i+20,1.4,1.6,.4,a)
    courses(a,.24,.08,1.9)
    for i,(x,q,w) in enumerate(((39.0,-13.2,2.2),(40.2,-11.3,1.8),(37.4,-11.4,1.7),(39.4,-15.2,1.6),(41.0,-13.6,1.6),(38.9,-9.4,1.8))): fd('decal_slime',x,q,w,w*.85,i*57,a); fd('decal_puddle',x+.5,q-.5,w*.75,w*.6,i*77,a); fd(('decal_guano','decal_mud','decal_moss')[i%3],x-.6,q+.5,w*.7,w*.7,i*33,a)
    z.put(T.weed_lump(1,1.5,.6,.24),37.0,0,-16.6,20,area=a); z.put(T.weed_lump(4,1.3,.55,.22),42.6,0,-8.95-.2,170,area=a) if False else None; z.put(D.driftwood(3,1.3),38.9,0,-17.2,5,area=a)
    for i,(x,q) in enumerate(((37.1,-12.9),(39.9,-14.4),(38.6,-10.9),(41.5,-9.0))): z.put(D.guano_mound(.24,i).remat('mud_floor'),x,0,q,i*40,area=a) if clear(x,q,.3) else None
    wd('decal_crack_1',38,1.2,-11,180,1.6,1.6,a=a); wd('decal_moss',38,.8,-12.9-1.4,-90,1.5,1.5,a=a); MP(z,a,14,8,size=(.15,.45),where='wall|ceil'); RT.cards_on_surface(z,a,['moss_hang','algae_hang'],16,(.3,.8),'ceil',8,clear=2.1)
    heap(['tr_fishbone_a','tr_bone_a','tr_fish_rot_a','bone_rib','tr_fishskull','tr_bone_b','skull_lizard'],38.8,-15.8,2.4,8,20,a); heap(['tr_fishbone_b','rock_small_b','brick_loose','tr_bone_b','bone_vertebra','horn_hunting'],37.6,-9.6,1.5,7,21,a); heap(['tr_fish_rot_b','candle_stub','eggshell_half','tr_bone_b','coin_gold'],41.2,zc,1.5,9,22,a)
    z.fx('mist',39.6,.2,zc,(6,.35,7.5),(.5,1,.55),.7); z.fx('dust',40,1.8,zc,(5,2.6,7),GG,1.0); z.fx('shaft',42.6,3.4,zc,(1.6,3.2,2.2),(.30,.75,.45),1.0); z.fx('drip',40.0,3.2,-11.8,(.5,0,.8),rate=1.0); z.fx('drip',38.2,2.8,-14.6,(.5,0,.8),rate=.8); z.sound('moss_hum',42.8,1.6,zc,.5,2.5); z.sound('drip_cave',38.5,2,-14,.5,2); z.sound('waterfall_roar',37.2,1.5,-16.9,.25,2.5)
    z.mood(a,(.012,.042,.022),3,20,'amb_lizard',.7)

    # ================================================================== a47  lizard bay
    a='a47'; paths[:]=[[(29.7,-12.17),(27.6,-12.0),(25.0,-10.8),(22.7,-10.7)],[(28.3,-12.4),(28.9,-14.0),(28.4,-15.0)]]
    for i,(x,q,yw,l) in enumerate(((26.9,-10.0,24,1.6),(28.4,-10.7,120,1.0),(24.9,-10.15,-12,1.2))): z.put(D.driftwood(i+1,l),x,None,q,yw,area=a)
    z.put(B.fish_skeleton_big(1.45,1),26.2,floor_y(26.2,-11.0,area=a)+.01,-11.0,205,area=a); z.put(B.fish_skeleton_big(.9,3),28.2,floor_y(28.2,-11.45,area=a)+.01,-11.45,40,area=a); z.put(T.weed_lump(3,1.2,.5,.2),24.1,floor_y(24.1,-11.0,area=a)-.02,-11.0,20,area=a)
    for i in range(17): t=i/16; x,q=29.0-t*5.6,-12.2+1.2*math.sin(t*2.6)+(-1)**i*.17; print3(z,x,q,-84+18*math.sin(t*5),.17,a)
    for i in range(6): x,q=26.4+i*.36,-12.9+.12*i+(-1)**i*.15; print3(z,x,q,70,.15,a)
    rocks(a,edge(a,1.15,.18,seed=6,skip=lambda x,q:W('riverE').distance(Point(x,q))<1.2 or W('c47').distance(Point(x,q))<.7 or W('a48').distance(Point(x,q))<.5),(.4,1.1),moss=.4,seed=6,mat='cave_wet'); K.stalactite_field(z,a,20,8,.2,1.3,mites=0); K.pebble_scatter(z,a,70,6); K.flowstone_on_walls(z,a,3,6); MP(z,a,14,6,size=(.15,.5),where='wall|ceil')
    moss_at(27.5,1.7,-11.2,20,.42,2.8,51,a=a,col=(.4,1,.4)); moss_at(24.6,1.5,-11,0,.34,2.0,52,a=a,col=TURQ); moss_at(28.6,1.3,-13.6,90,.34,2.2,53,a=a,col=MOSS); z.light(26.6,2.9,-12.2,(.45,.85,1),3.6,.3,'A',0,7,'river light',False)
    heap(['tr_fishbone_a','tr_fishbone_b','tr_fishskull','driftwood_small','tr_bone_b','stone_flat','tr_fish_head'],26.8,-10.7,2.6,15,23,a); z.prop('skull_gnome',27.6,None,-10.05,150,area=a); z.prop('bu_hat_red_b',27.95,None,-9.95,40,12,0,area=a); z.prop('dagger_serrated',27.25,None,-10.35,70,area=a); heap(['coin_silver','coin_silver','coin_copper'],27.5,-10.4,.45,8,24,a,free=True,mind=.05); heap(['driftwood_small','stick','tr_wood_b'],24.6,-10.4,1.2,6,25,a)
    for x,q in((27.0,-12.9),(25.0,-11.9)): fd('decal_puddle',x,q,1.2,.9,r.uniform(0,360),a)
    z.fx('mist',26.6,.2,-12.6,(5,.6,3),(.7,1,1),.9); z.fx('drip',27.4,3.4,-11.6,(.8,0,.8),rate=.9); z.sound('river_rush',26.4,-1,-14,.7,3.5); z.sound('waterfall_roar',29.2,.5,-15.5,.35,3.5); z.mood(a,(.014,.040,.042),3,26,'amb_river',.6)
    # ================================================================== a48  the gnomes' fishing bay
    a='a48'; paths[:]=[[(19.9,-8.0),(20.4,-9.2),(22.6,-10.6)]]
    for i,(px,py,yw,d) in enumerate(((1440,460,78,0),(1465,440,64,1))): x,q=P(px,py); z.put(D.net_fishing_stretched(2.3,1.6,i),x,-2.18,q,yw,area=a)
    px_,pq=21.45,-9.62; z.put(post(1.75,.045,2,lean=(2,-4)),px_,None,pq,area=a); fy=floor_y(px_,pq,area=a); z.put(tube('iron_cast',[(0,0,0),(.12,.05,0),(.24,.03,0)],.010,5)+tube('iron_cast',[(.24,.03,0),(.24,-.05,0)],.006,4),px_-.1,fy+1.66,pq,150,area=a); lx,lq=px_-.1+.24*math.cos(math.radians(150)),pq-.24*math.sin(math.radians(150)); lb=prop_mesh('lantern_iron').bounds()[1][1]; z.put(prop_mesh('lantern_iron'),lx,fy+1.62-lb,lq,30,area=a); z.light(lx,fy+1.62-lb+.13,lq,WARM,8.5,.05,'F',.40,8,'fishing lantern'); z.fx('flame',lx,fy+1.62-lb+.07,lq,(.035,.07,.035))
    z.prop('stool_small',20.75,None,-9.95,20,area=a); z.prop('bottle_flask',21.05,None,-9.75,10,area=a); z.prop('mug',21.10,None,-10.0,140,area=a); z.prop('basket_fish',20.3,None,-10.1,30,area=a); z.prop('bucket_wood',19.6,None,-9.4,0,area=a); z.prop('hat_felt_red',20.75,floor_y(20.75,-9.95,area=a)+prop_mesh('stool_small').bounds()[1][1]+.005,-9.95,200,area=a); z.prop('bread_loaf',21.3,None,-9.35,area=a); z.put(T.rod_stand(6),19.35,None,-9.9,60,area=a); z.prop('rope_coil',18.9,None,-9.8,area=a); z.prop('crate_small',21.9,None,-9.25,15,area=a)
    for i in range(7): t=i/6; fd('decal_gnome_footprints',19.95+t*.7,-8.4-t*1.5,.42,.8,155+(-1)**i*8,a)
    heap(['tr_float','fish_a','fish_b','stone_flat','tr_fishbone_b','stick'],20.2,-9.8,1.6,8,26,a); rocks(a,[(17.8,-10.6),(18.6,-10.2),(22.3,-9.7),(18.2,-11.1)],(.5,1.0),moss=.45,seed=8,mat='cave_wet'); K.stalactite_field(z,a,14,9,.15,.7,mites=0); K.pebble_scatter(z,a,40,8); moss_at(20.5,1.2,-9.8,-60,.26,1.4,55,a=a,col=TURQ); MP(z,a,8,9)
    z.fx('mist',20,-.6,-11.5,(4,.7,2.4),(.75,1,1),.7); z.sound('river_rush',20,-1.2,-12.8,.7,3.5); z.mood(a,(.016,.034,.036),3,24,'amb_river',.55)
    river(z,locals())
    keep_=[i for i,q in enumerate(z.statics) if q['mesh'].tris()>420 and not q.get('slim')]          # triangle diet: everything lumpy loses what nobody sees
    for i in keep_:
        q=z.statics[i]; t=q['mesh'].tris()
        if q['col'] and t>2400 and q['area']=='riverE': continue
        q['mesh']=slim(q['mesh'],.29 if t>2500 else .40 if t>1000 else .55,{'sandstone':.7}.get(max(q['mesh'].parts,key=lambda k:len(q['mesh'].parts[k][1])),1.) if q['area']=='riverE' else 1.)

def patch_free_glow(s,seed):
    from props.plants import patch_free
    return patch_free('moss_glow',s,.07,seed)

# ====================================================================== the river, the ledge, the falls, the gorge
def river(z,G):
    import props.arch as A, props.rocks as K, props.roots as RT, props.plants as PL, props.trogs as T, props.dungeon as D
    a='riverE'; W=AREAS[a]['W']; r=np.random.default_rng(50); MX=40.45; moss_at=G['moss_at']; glow=G['glow_moss']; pi=math.pi
    reshell(z,a,lambda c,n,m:c[:,0]<MX)
    # --- culvert at the west end
    z.put(T.culvert(4.0,3.5,2),7.25,-3.0,(P(0,385)[1]+P(0,480)[1])/2,90,area=a,col='box'); z.light(8.2,-.2,-13.6,(.30,.75,.85),3.2,.2,'A',0,7,'culvert seep',False)
    inner=W.buffer(-.12).exterior; bridge=lambda x:12.0<x<15.7; bays=unary_union([AREAS[b]['W'] for b in('a47','a48','c30','c31')]); b=Mesh(); n=int(inner.length/1.5)
    for i in range(n):
        p=inner.interpolate((i+r.uniform(-.3,.3))*1.5%inner.length); x,q=p.x,p.y
        if bridge(x) or x>39.6 or x<8.3 or bays.distance(p)<.9 or (x>27.5 and W.exterior.distance(p)<.3 and q>-24.9+(38-x)*0 and _south(W,x,q)): continue
        s=r.uniform(.7,1.7); b+=rock_big(int(r.integers(9)),.8,'cave_wet',110,.8).scale(s/.8,s/.8*r.uniform(.8,1.3),s/.8).rot(0,r.uniform(0,360),0).move(x,-2.75,q)
    b+=moss_layer(b,amount=.30,thick=.05,seed=3); z.put(b,0,0,0,area=a,col='mesh',surface='wet')
    i0=len(z.statics)
    K.stalactite_field(z,a,34,11,.3,1.8,mites=0,away=[(39.5,-26.8,2.2),(13.8,-12.5,2.0)]); K.flowstone_on_walls(z,a,4,11,(.05,.12),box=(8,-24,27,-10)); MP(z,a,12,11,size=(.2,.7),where='wall'); K.crystals_on_surface(z,a,7,11,(.12,.4)); RT.cards_on_surface(z,a,['algae_hang','moss_hang'],20,(.4,1.0),'wall',11,ymin=2.0,ymax=4.6)
    for st in z.statics[i0:]:                                                 # the shell ends at MX: nothing that was scattered on the part cut away may float there
        o=Mesh()
        for k,(v,f,u) in st['mesh'].parts.items(): q=np.asarray(v)[f][:,:,0].max(1)<MX-.45; q.any() and o.add(k,v,np.asarray(f)[q],u)
        st['mesh']=o
    z.statics[i0:]=[st for st in z.statics[i0:] if st['mesh'].parts]
    for i,(px,py,yf,s,pw,c) in enumerate(((1235,460,170,.36,2.4,MOSS),(1390,455,160,.40,2.6,TURQ),(1500,430,-140,.38,2.4,MOSS),(1575,370,-110,.40,2.8,TURQ),(1640,250,-150,.42,2.8,MOSS),(1735,185,-170,.40,2.6,TURQ),(1255,455,10,.34,2.0,TURQ))): x,q=P(px,py); moss_at(x,.3+.5*(i%3),q,yf,s,pw,60+i,a=a,col=c,reach=7)
    for i,(px,py) in enumerate(((1420,450),(1560,400),(1640,290),(1760,180))): x,q=P(px,py); z.light(x,1.7,q,(.30,.72,.95),[5,7,9,9][i],.35,'A',0,10,'river sheen',False)
    for px,py,s in((1210,450,1),(1400,460,1),(1530,420,1),(1600,320,1.1),(1660,240,1.2),(1750,180,1.4),(1835,165,1.8)): x,q=P(px,py); z.fx('mist',x,-1.2,q,(4.5*s,.9*s,3.2),(.75,1,1),.6+.3*s); z.sound('river_rush',x,-1.3,q,.65,3.5)
    # --- the slippery ledge
    ins=W.buffer(-.44).exterior; bd=W.exterior; pts=[(29.45,-.95,-13.05),(29.15,-.12,-13.75),(28.75,-.20,-14.55)]
    for (px,py),y in zip(((1622,382),(1630,345),(1642,325),(1650,303),(1668,290),(1680,272),(1700,250),(1720,235),(1740,222),(1770,214),(1800,206),(1822,204)),(-.34,-.50,-.66,-.80,-.84,-.74,-.80,-.68,-.56,-.62,-.50,-.42)):
        p=ins.interpolate(ins.project(Point(*P(px,py)))); pts.append((p.x,y,p.y))
    led=ledge_path(pts,.98,1.0,3,'cave_wet',4600); led=finer(led,.24,lambda c:c[:,2]>-17.); led+=moss_layer(led,amount=.10,thick=.02,seed=5,up=.75) if False else Mesh(); z.put(led,0,0,0,area=a,col='mesh',surface='wet')
    Q=spline(pts,60); Lh=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); at=lambda s:np.array([np.interp(s,Lh,Q[:,k]) for k in range(3)]); prev=None
    for i,s in enumerate(np.arange(1.2,Lh[-1]-.2,1.3)):
        c=at(s); w=bd.interpolate(bd.project(Point(c[0],c[2]))); yf=math.degrees(math.atan2(w.x-c[0],w.y-c[2])); p,nn=wall_at(c[0],c[1]+1.12,c[2],yf)
        if p is None: prev=None; continue
        nn=np.array([nn[0],0,nn[2]]); nn/=np.linalg.norm(nn)+1e-9; tip=p+nn*.13+[0,.02,0]; g=tube('iron_rust',[p-nn*.05,p+nn*.07,tip,tip+[0,.05,0]],[.013,.012,.012,.010],5)+torus_('rope',tip-[0,.0,0]-nn*.02,nn,.028)
        if prev is not None and np.linalg.norm(prev-tip)<2.4: g+=tube_between('rope',prev,tip,.012,.10,9,5)
        z.put(g,0,0,0,area=a); prev=tip
        h2,n2=wall_at(c[0],c[1]+.55,c[2],yf)                                   # hand and footholds, wet marks
        if h2 is not None: z.put(ledge_rock(.42,.12,.12,i,'cave_wet',70),*h2,yaw_to(n2[0],n2[2]),area=a)
        if i%2==0: q2,n3=wall_at(c[0],c[1]+(.35 if i%4 else 1.75),c[2],yf); (q2 is not None) and glow(q2,n3,.30,3.4,80+i,(.38,1,.42) if i%4 else TURQ,a,6)
        fd=G['fd']; fd('decal_puddle' if i%2 else 'decal_moss',c[0],c[2],.6,.6,i*63,a) if False else None
    for s in np.arange(.6,Lh[-1],2.1): c=at(s); z.put(join(*[_peb(int(r.integers(6)),'cave_wall').scale(r.uniform(.015,.04)).move(r.uniform(-.35,.35),.01,r.uniform(-.35,.35)) for _ in range(7)]),c[0],c[1],c[2],area=a)
    c=at(5.2); z.prop('bu_welly_small',c[0],c[1]+.06,c[2],30,area=a); c=at(9.4); z.prop('tr_float',c[0],c[1]+.06,c[2],area=a); c=at(12.0); z.prop('tr_hook_loose',c[0],c[1]+.06,c[2],70,area=a)
    z.put(rock_big(3,.8,'cave_wet',240,.8).scale(1.5,1.0,1.3).rot(0,40,0),28.72,-.92,-13.85,0,area=a,col='mesh',surface='wet')      # closes the end of the ledge under the sand
    # --- viewpoint platform
    PY=-.36; plat=ledge_path([(38.35,PY-.03,-24.85),(39.3,PY,-25.15),(40.3,PY,-25.45),(41.15,PY,-25.62)],1.75,2.6,9,'cave_wet',2600); z.put(plat,0,0,0,area=a,col='mesh',surface='wet')
    ax=np.array([.93,0,-.36]); sd_=np.array([.36,0,.93]); e0=np.array([41.25,PY,-25.65])
    for i in range(9): u,v=(i//3)*.62-1.45,(i%3-1)*.50; c=e0+ax*u+sd_*v; z.put(box('sandstone',.60,.07,.47,.018).jitter(.008,6,i),c[0],PY-.035+.008*(i%2),c[2],math.degrees(math.atan2(-ax[2],ax[0]))+r.uniform(-3,3),area=a)
    for s in(-1,1):
        c=e0+ax*.32+sd_*s*.66; yw=yaw_to(ax[0],ax[2]); z.put(box('sandstone',.34,.42,.34,.03)+box('sandstone',.42,.07,.42,.02).move(0,.42,0)+lizard_colossus(3600).scale(.46).uvscale(.7).rot(0,s*128,0).move(0,.47,.0),c[0],PY-.05,c[2],yw,area=a); z.solid(c[0],PY,c[2],.40,1.0,.40,yw)
    p0,p1=e0+ax*.34-sd_*.47+[0,.56,0],e0+ax*.34+sd_*.47+[0,.56,0]; z.put(tube_between('iron_chain',p0,p1,.022,.10,10,6),0,0,0,area=a); c=e0+ax*.36; z.solid(c[0],PY,c[2],1.2,.62,.08,yaw_to(ax[0],ax[2]))
    for (bx_,by_,bz_),(hx,hy,hz),sd2 in (((40.05,-3.,-22.35),(1.0,9.3,2.45),1),((40.35,-3.,-31.0),(.85,9.3,2.1),2)):      # cliff on both sides of the cave mouth
        f=lambda p,c=(bx_,by_,bz_),h=(hx,hy,hz),k=sd2: (sd_box(p,c,h,.35)-.55*fbm(p*.55+k*9,4)-.18*ridge(p*1.3+k,3)*(1-.6*np.exp(-((p[:,1]-.6)/1.3)**2)))*.8
        z.put(sculpt('cave_wet',f,[bx_-hx-.6,by_-hy,bz_-hz-.6],[bx_+hx+.6,by_+hy,bz_+hz+.6],res=.24,tris=1700),0,0,0,area=a,col='mesh' if sd2==1 else None,surface='stone')
    c=np.array([40.15,PY+1.62,-24.72]); g=lathe('bronze',[(0,-.12),(.04,-.12),(.08,-.07),(.16,-.01),(.175,.02),(.15,.02),(.0,-.04)],14)
    for q in(-1,0,1): g+=tube('bronze',spline([(q*.12,-.30,.42),(q*.10,-.30,.18),(q*.11,-.12,.10),(q*.15,.05,.02),(q*.12,.12,-.03)],9),[.026,.022,.019,.016,.012,.004],6)
    g+=join(*[rock('ember' if k%2 else 'coal',.06,k,26).move(.06*math.cos(k*1.6),-.03,.06*math.sin(k*1.6)) for k in range(4)]); z.put(g,*c,area=a); z.fx('fire',c[0],c[1]-.02,c[2],(.30,.46,.30),(.55,1.05,.34)); z.light(c[0],c[1]+.26,c[2]-.30,GG,4.0,.07,'F',.45,8,'greenfire'); z.light(40.55,PY+1.35,-25.75,(1,.70,.30),2.6,.1,'F',0,3.5,'temple glow',False); z.fx('embers',c[0],c[1]+.1,c[2],(.3,1.4,.3),(.5,1.6,.5),.6)
    # --- rocks at the lip that split the water
    b=Mesh()
    for i,(x,q,s,y) in enumerate(((39.5,-28.6,1.7,-2.9),(39.9,-27.75,1.0,-2.75),(39.75,-26.6,.75,-2.45),(38.7,-28.9,1.5,-2.7),(37.4,-28.2,.9,-2.6),(40.0,-26.35,.9,-2.8),(36.4,-26.4,.8,-2.55))): b+=rock_big(i+1,.8,'cave_wet',240,1.0).scale(s/.8,s/.8*1.25,s/.8).rot(0,i*77,0).move(x,y,q)
    b+=moss_layer(b,amount=.35,thick=.05,seed=8); z.put(b,0,0,0,area=a,col='mesh',surface='wet')
    gorge(z,a,MX,r)
    # the gap between the two guardians is the finale's window: no greenery within .8 m of the chain, nor in front of the temple up to y 1.6
    gc=np.array([41.55,.1,-25.75])
    for st in z.statics:
        if st['area']!=a: continue
        o=Mesh()
        for k,(v,f,u) in st['mesh'].parts.items():
            if 'moss' in k or 'algae' in k:
                f=np.asarray(f); c=np.asarray(v)[f]; d=np.linalg.norm(c-gc,axis=2).min(1); g_=(np.abs((c-gc)@sd_)<.62)&(np.abs((c-gc)@ax)<1.4)&(c[:,:,1]>PY+.05)&(c[:,:,1]<1.6); f=f[(d>.8)&~g_.any(1)]
                if len(f)==0: continue
            o.add(k,v,f,u)
        st['mesh']=o
    z.statics[:]=[st for st in z.statics if st['mesh'].parts]
    z.sound('waterfall_roar',40.8,-3,-27,1.0,7); z.sound('waterfall_roar',38,-1.3,-27,.6,5); z.sound('moss_hum',50,-6,-30,.5,8)
    z.mood(a,(.010,.046,.048),5,80,'amb_river',.7)
def _south(W,x,q):
    """on the southern bank between the bay and the falls"""
    c=W.exterior; p=Point(x,q); s=[P(*k) for k in((1618,398),(1630,345),(1650,303),(1680,272),(1700,250),(1740,222),(1800,206),(1840,203),(1900,180))]; return LineString(s).distance(p)<.6
def torus_(mat,c,n,R_): t=np.linspace(0,2*math.pi,9); u=np.array([0,1.,0]); w=np.cross(n,u); return tube(mat,[c+u*math.cos(k)*R_+w*math.sin(k)*R_*.6 for k in t],.010,4,False)

def gorge(z,a,MX,r):
    """what you see from the falls: a flooded cavern with the sunken temple, glow-worm sky, far falls"""
    LY=-10.5; pi=math.pi; c0=np.array([59,-1.5,-33.]); rad=np.array([21.,12.5,18.5])
    def f(p):
        d=sd_ellipsoid(p,c0,rad); d=smax(d,40.9-p[:,0],1.2); d=smax(d,-12.3-p[:,1],.8); n=fbm(p*.16+3,4); rr=ridge(p*np.array([.22,.10,.22])+11,3); return d+2.6*n+1.0*rr*(p[:,1]>-12)
    from skimage.measure import marching_cubes; import fast_simplification as fs
    R=.55; lo=np.array([39.5,-14,-54.]); hi=np.array([83.,13.5,-12.]); n=np.ceil((hi-lo)/R).astype(int); ax=[lo[i]+np.arange(n[i])*R for i in range(3)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); F_=np.concatenate([f(c) for c in np.array_split(g,8)]).reshape(n)
    F_=np.pad(F_,1,constant_values=3.); V,F,_,_=marching_cubes(F_,0,spacing=(R,)*3); V=V+lo-R; V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-7000/len(F),agg=8); V=np.asarray(V,float)
    T_=V[F]; c=T_.mean(1); nn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; k=f(c+nn*.3)>f(c-nn*.3); F[k]=F[k][:,::-1]; nn[k]*=-1
    keep=~((c[:,0]<45)&(c[:,2]>-29.6)&(c[:,2]<-23.9)&(c[:,1]>-12)&(c[:,1]<5.6)&(nn[:,0]>.25)); z.put(Mesh().add('cave_wet',V,F[keep],V[:,:2]).boxuv().uvscale(.45),0,0,0,area=a)
    # rim of the cave mouth
    b=Mesh()
    for i,(y,q,s) in enumerate(((4.9,-28.6,2.6),(5.6,-26.8,2.4),(5.0,-24.9,2.2),(3.0,-23.5,2.1),(1.2,-23.55,1.7),(-.6,-23.6,1.7),(-2.8,-24.1,2.2),(-5.2,-24.2,2.4),(-7.6,-24.4,2.6),(-9.8,-24.6,2.8),(3.4,-29.9,3.3),(1.2,-30.0,3.2),(-1.2,-29.9,3.0),(-3.8,-29.6,2.4),(-6.4,-29.5,2.6),(-9,-29.3,2.8),(-10.6,-27,2.6))): b+=rock_big(i%8,.8,'cave_wet',170,1.).scale(s/.8*.7,s/.8,s/.8).rot(r.uniform(-15,15),i*67,0).move(41.0+(.5 if y<-9 else 0),y-s*.45,q)
    b+=moss_layer(b,amount=.4,thick=.10,seed=2,freq=1.2,subdiv=False); z.put(b,0,0,0,area=a)
    # the lake
    lk=grid('water_still',44,42,14,14); z.put(lk.uvscale(.7),61,LY,-33,area=a)
    # --- temple, local frame: front +z
    Tm=Mesh(); st=stair_flight(7.2,14,.36,.44,'sandstone',1).move(0,-.1,0); Tm+=st; top=14*.36-.1
    Tm+=box('sandstone',26,top+1.2,9,.12,4).jitter(.05,.6,1).move(0,-1.2,-10.8)
    for s in(-1,1):
        Tm+=box('sandstone',7.6,3.4+1.2,6.4,.12,3).jitter(.05,.7,3+s).move(s*7.5,-1.2,-3.0)+box('sandstone',8.0,.35,6.8,.08,3).move(s*7.5,3.4,-3.0)
        Tm+=lizard_colossus().scale(4.3).move(0,0,0).rot(0,s*-9,0).move(s*7.4,3.6,-2.4)
        Tm+=box('sandstone',.9,1.6,6.4,.06,2).map(lambda v:v+np.stack([v[:,0]*0,(v[:,1])*0-(v[:,2]+3.2)*.78+2.3,v[:,0]*0],1)).move(s*4.0,.4,-3.1)
        for x in(2.1,4.9): Tm+=big_column(6.2,.55,int(x*3)+s,'sandstone').move(s*x,top,-8.2)
        Tm+=big_column(6.2,.55,20+s,'sandstone',True).move(s*8.6,top,-8.6)+big_column(6.2,.55,24+s,'sandstone',s>0).move(s*11.4,top,-9.4)
    Tm+=box('sandstone',12.6,.9,2.2,.10,5).jitter(.03,.8,2).move(0,top+6.2,-8.2)+box('sandstone',13.4,.35,2.7,.08,5).move(0,top+7.1,-8.2)
    Tm+=box('sandstone',11.4,6.2,.8,.05,4).move(0,top,-12.4) if False else Mesh()
    for s in(-1,1): Tm+=box('sandstone',4.4,6.2,1.0,.05,3).move(s*3.9,top,-11.0)
    Tm+=box('sandstone',3.6,2.0,1.0,.05,2).move(0,top+4.2,-11.0); Tm+=lizard_colossus().scale(4.6).move(0,top+7.35,-8.6)
    Tm+=quad('gold',(-1.75,0,0),(1.75,0,0),(1.75,4.3,0),(-1.75,4.3,0),3,4).move(0,top,-13.2)
    for s in(-1,1): Tm+=quad('sandstone',(s*1.72,0,-13.2) if s>0 else (-1.72,0,-10.6),(s*1.72,0,-10.6) if s>0 else (-1.72,0,-13.2),(s*1.72,4.3,-10.6) if s>0 else (-1.72,4.3,-13.2),(s*1.72,4.3,-13.2) if s>0 else (-1.72,4.3,-10.6),2,3).flip().move(0,top,0)
    ml=moss_layer(Tm,amount=.30,thick=.10,seed=4,freq=.9,up=.5,subdiv=False); Tm+=ml
    TX,TQ=64.5,-35.0; yw=yaw_to(39.6-TX,-25.3-TQ); Rm=rotmat(0,yw,0); loc=lambda x,y,q:Rm@np.array([x,y,q],float)+[TX,LY,TQ]; z.put(Tm,TX,LY,TQ,yw,area=a)
    # causeway, broken columns and half-drowned heads in the lake
    C=Mesh()
    for i in range(9): C+=box('sandstone',2.2+r.uniform(-.3,.3),1.6,1.5,.08).rot(r.uniform(-7,7),r.uniform(-10,10),r.uniform(-7,7)).move(r.uniform(-.4,.4)-.03*i*i,-1.42+r.uniform(-.12,.12),1.6+i*1.75)
    for i,(x,q,h) in enumerate(((-4.4,4.0,4.5),(4.6,5.2,7.5),(-5.6,9.6,6.5),(5.4,11,3.8),(-3.6,14.8,3.0))): C+=big_column(h,.5,i+40,'sandstone',i%3!=1).rot(r.uniform(-8,8),0,r.uniform(-9,9)).move(x,-1.4,q)
    C+=lizard_colossus().scale(3.0).rot(-14,38,16).move(-8.6,-1.1,8.2); z.put(C,TX,LY,TQ,yw,area=a)
    # fires on the temple
    for i,(x,y,q,s,pw) in enumerate(((-4.0,3.4,.4,2.0,85),(4.0,3.4,.4,2.0,85),(-3.55,top,-6.6,1.7,60),(3.55,top,-6.6,1.7,60),(-10.6,3.75,-.6,1.5,34),(10.6,3.75,-.6,1.5,34))):
        p=loc(x,y,q); z.put(brazier(.30*s,.7*s,i,fire=False),*p,area=a); h=.7*s; z.fx('fire',p[0],p[1]+h-.03,p[2],(.62*s,1.05*s,.62*s),(.60,1.05,.32),1.3); z.light(p[0],p[1]+h+.5*s,p[2],GG,pw,.25,'F',1.4,16,'temple fire')
        if i<2: z.put(box('sandstone',1.3,3.4+1.4,1.3,.08),*(p-[0,3.4+1.4,0]),yw,area=a)
    p=loc(0,top+1.8,-12.2); z.light(*p,(1,.66,.22),95,.5,'A',2.2,18,'inner gold'); p=loc(0,top+1.5,-9.4); z.light(*p,(1,.70,.28),28,.4,'A',0,12,'gate',False)
    for i in range(9): s=(-1)**i; k=i//2; p=loc(s*3.35,-.1+.36*(2+k*2.6),-.44*(2+k*2.6)+.2); z.put(join(*[sphere('ember',.06,6,4).move(.0,0,0),lathe('gold',[(0,0),(.16,.02),(.20,.09)],8)]),*p,area=a); z.light(p[0],p[1]+.35,p[2],(1,.70,.26),4.0,.05,'F',.60,5,'stair lamp') if i in(0,1,4,5,8) else None
    # glow under the falls, in the lake and high in the vault
    for x,y,q,c_,pw in((43.6,-9.2,-27.2,TURQ,75),(47.5,-7.5,-29.5,(.15,.95,.85),70),(54,-9.2,-26.5,(.12,.85,.95),60),(56.5,-9.0,-40,TURQ,60),(66,3.5,-25,(.20,.55,.95),70),(60,6.5,-40,(.25,.60,1),75),(74,-4,-46,(.15,.8,.7),50)): z.light(x,y,q,c_,pw,.8,'A',0,20,'gorge glow',False)
    G_=Mesh(); th=r.uniform(0,2*pi,420); ph=np.arccos(r.uniform(.30,1,420)); D_=np.stack([np.sin(ph)*np.cos(th),np.cos(ph),np.sin(ph)*np.sin(th)],1)
    for i,d in enumerate(D_):                                                 # glow-worms on the vault
        t=np.arange(4,24,.5); q=c0+d*t[:,None]; v=f(q); j=np.argmax(v>0); 
        if v[j]<=0 or q[j][0]<43: continue
        if noise3(q[j][None]*.18+4)[0]<-.15: continue
        p=q[j]-d*.35; s=r.uniform(.035,.085); G_.add('moss_glow' if i%3 else 'crystal_blue',p+np.array([[s,0,0],[-s,0,0],[0,0,s],[0,0,-s],[0,-s*r.uniform(1.5,5),0]]),[[0,4,2],[2,4,1],[1,4,3],[3,4,0]],np.random.default_rng(i).uniform(0,1,(5,2)))
    z.put(G_,0,0,0,area=a)
    b=Mesh()                                                                   # hanging stone, seen as black teeth against the glow
    for i in range(34):
        d=np.array([r.normal(0,.75),1.1,r.normal(0,.75)]); d/=np.linalg.norm(d); t=np.arange(4,24,.4); q=c0+d*t[:,None]; v=f(q); j=np.argmax(v>0)
        if v[j]>0 and q[j][0]>45: Ls=r.uniform(1.2,4.5); b+=tube('stalactite',q[j]+np.array([[0,.6,0],[.03,-Ls*.2,.02],[-.02,-Ls*.55,0],[0,-Ls,0]]),np.array([1.7,.9,.45,.03])*(.16+.10*Ls),6,False)
    z.put(b,0,0,0,area=a)
    for x,q,h,w,yy in((62,-49.6,13,1.6,20),(77.5,-27,12,1.3,-65),(50.5,-46.5,10,1.0,35)):   # far falls
        for k in range(2): z.put(quad('waterfall',(-w*.75,0,.5),(w*.75,0,.5),(w/2,h,-.3),(-w/2,h,-.3),3,8).rot(0,k*14,0),x,LY,q,yy,area=a)
        z.fx('mist',x,LY+1,q,(4,2.4,4),(.5,1,.95),1.2)
    for x,y,q,sx,sy,sz,k in((44.5,-9.3,-27,6,3.0,7,2.2),(50,-9.6,-29,9,2.2,12,1.5),(58,-9.8,-31,10,1.6,14,1.2),(64,-9.5,-34,14,1.8,14,1.0),(43.2,-5,-27,3,5,5,1.5)): z.fx('mist',x,y,q,(sx,sy,sz),(.45,1,.92),k)
    z.fx('steam',42.2,-9.8,-27,(3.5,5,4),(.7,1,1),2.2); z.fx('fireflies',52,-5,-30,(16,7,16),(.5,1,.8),1.6); z.fx('shaft',58,8,-33,(6,18,6),(.10,.35,.40),1.5)
def god_relief(m):
    """the wall slab behind the god goes to dark stone so that the figure stands out; two burning eyes"""
    v,f,u=m.parts['sandstone']; c=v[f].mean(1); k=c[:,2]<.40; o=Mesh()
    for a,b in m.parts.items():
        if a!='sandstone': o.add(a,*b)
    o.add('sandstone',v,f[~k],u); o.add('statue_dark',v,f[k],u)
    for s in(-1,1):
        q=v[(np.abs(v[:,0]-s*.30)<.05)&(np.abs(v[:,1]-2.10)<.06)]
        if len(q): o+=sphere('ember',.075,10,7).move(s*.30,2.10,float(q[:,2].max())-.02)
    return o
def finer(m,size,where):
    """split long triangles: light is baked per vertex, and big ones whose corners are buried in sand or rock turn black"""
    o=Mesh()
    for k,(v,f,u) in m.parts.items():
        v=np.asarray(v,float); u=np.asarray(u,float); f=np.asarray(f,int); w=where(v[f].mean(1)); o.add(k,v,f[~w],u); T=v[f[w]]; U=u[f[w]]
        for _ in range(9):
            e=np.linalg.norm(T-np.roll(T,-1,1),axis=2); j=e.argmax(1); b=e.max(1)>size
            if not b.any(): break
            i=np.arange(len(T))[b]; j=j[b]; a,b_,c=j,(j+1)%3,(j+2)%3; P=lambda X:(X[i,a],X[i,b_],X[i,c]); n=[]
            for X in(T,U): p,q,r=P(X); h=(p+q)/2; n.append(np.concatenate([X[~b],np.stack([p,h,r],1),np.stack([h,q,r],1)]))
            T,U=n
        o.add(k,T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),U.reshape(-1,2))
    return o
