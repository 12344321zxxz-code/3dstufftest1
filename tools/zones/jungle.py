"""jungle: stair, black subterranean jungle with the bronze colossus, stone bridge, hall of queens, hidden crypt.
Gold from the crack above the chalice against cold teal and violet; everything else is silhouette."""
from holelib import *
from holelib.world import *
from zones._softmoss import soft_moss,MP
GOLD=(1,.74,.30); COLD=(.36,.66,1); TEAL=(.18,.95,.80); VIOLET=(.58,.34,1); GREEN=(.50,1,.36); FIRE=(1,.58,.24); ICE=(.52,.74,1)
def build(z):
    import props.arch as A, props.rocks as K, props.roots as RT, props.plants as PL, props.statues as ST, props.dungeon as DG, props.loot as LT, props.trogs as T, props.crypt as CR
    r=np.random.default_rng(29); sin,cos,rad=math.sin,math.cos,math.radians
    def opt(fn,*a,**k):
        try: return fn(*a,**k)
        except Exception as e: print('  (skipped',getattr(fn,'__name__',fn),e,')'); return Mesh()
    # ------------------------------------------------------------ helpers
    def fd(mat,x,q,w,d,yaw=0,y=None,a=None): z.put(decal(mat,w,d,.007+.001*(len(z.statics)%7)),x,y,q,yaw,area=a)
    def fdrape(mat,x,q,w,d,yaw=0,a=None,n=6,off=.016,top=2.6):
        c,s=cos(rad(yaw)),sin(rad(yaw)); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); X,Z_=U.ravel()*w,W.ravel()*d
        h,p,nn,_=RT.rays(np.stack([x+X*c+Z_*s,np.full(len(X),top),q-X*s+Z_*c],1),np.tile([0,-1.,0],(len(X),1))); p=p+nn*off; b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,(j+1)*b+i,(j+1)*b+i+1,j*b+i+1]
                if h[k].all(): F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,.5-W.ravel()],1)),0,0,0,area=a or area_at(x,q))
    def wd(mat,x,q,yaw_from,h,w,ht,rz=0,a=None):
        X,Y,Z,yw=z.on_wall(x,q,yaw_from,h,0); z.put(quad(mat,(-w/2,-ht/2,0),(w/2,-ht/2,0),(w/2,ht/2,0),(-w/2,ht/2,0),uv='fit').rot(0,0,rz).move(0,0,.010+.0012*(len(z.statics)%6)),X,Y,Z,yw,area=a or area_at(x,q))
    def web(x,q,yf,s,H,a): z.put(card('cobweb_corner',s,s),x+sin(rad(yf))*s*.3,H-s,q+cos(rad(yf))*s*.3,yf,area=a)
    def post(x,q,rd,h,y=0,surf='wood'): z.cyls.append(dict(c=np.array([x,y+h/2,q]),r=float(rd),hh=h/2,q=[0,0,0,1],surface=surf))
    def skirts(a,h=.22,d=.075,skip=()):
        for i,w in enumerate(z.walls(a,.45)):
            L=w['len']; k=max(1,int(L/2.2)); t=(w['p1']-w['p0'])/L
            for j in range(k):
                c=w['p0']+t*L*(j+.5)/k; z.put(A.plinth_course(L/k-.02,h+.03*((i+j)%2),d,seed=i*7+j),c[0],AREAS[a]['y'],c[1],w['yaw'],area=a)
    def candles(x,y,q,n=4,seed=0,power=2.6,col='wax_white',lit=2,a=None,sc=1.0,name='candle',c=FIRE):
        z.put(DG.candle_cluster(n,seed,col,sc),x,y,q,area=a); tp=DG.candle_tops(n,seed,sc); m=np.array([0.,0,0])
        for p in tp[:lit]: z.fx('flame',x+p[0],y+p[1]-.004,q+p[2],(.026,.058,.026),c); m+=np.array(p)/max(1,lit)
        if lit: z.light(x+m[0],y+m[1]+.07,q+m[2],c,power,.03,'F',.20,5,name)
    def drop(m,pred):
        """cut triangles whose centre lies in a forbidden volume"""
        o=Mesh()
        for k,(v,f,u) in m.parts.items():
            c=v[f].mean(1); f2=f[~pred(c)]
            if len(f2): i,inv=np.unique(f2,return_inverse=True); o.add(k,v[i],inv.reshape(-1,3),u[i])
        return o
    def dframe(did,style='stone',seed=0,d=.3,dz=0,area=None):
        D=DOORS[did]; x0,q0,x1,q1=D['W'].bounds; z.put(A.door_frame(x1-x0,D['h'],d,style,seed),(x0+x1)/2,0,(q0+q1)/2+dz,0,area=area)

    # ================================================================ c29  stair up into the black jungle
    a='c29'; X0,X1,Q0,Q1=.76,2.28,-11.20,-4.94; xc=1.52; JY=1.2
    for i in range(6): z.put(A.step_block(1.52,.56,.2,seed=i+3),xc,.2*i,-5.32-.538*(i+.5),0,area=a)
    th=math.atan2(1.2,3.228); n_=np.array([0,cos(th),sin(th)]); z.boxes.append(dict(c=np.array([xc,.60,-6.66])-n_*.15,h=np.array([.80,.15,3.444/2]),q=quat(rotmat(math.degrees(th),0,0)),surface='stone'))      # smooth ramp half way up the treads: no stumbling
    z.put(A.arch_portal(1.12,2.26,.42,'stone',3,fill=(1.52,2.44)),xc,0,Q1+.02,0,area=a)
    z.put(A.rib(1.52,4.25-.02,'flat',.26,seed=2,legs=False),xc,0,-6.3,0,area=a); z.put(A.rib(1.52,3.05,'flat',.26,seed=5,legs=False),xc,JY,-8.75,0,area=a)
    for i in range(9):                                                              # the jungle mouth: black roots grown round the last arch
        s=-1 if i%2 else 1; dz=-11.35+.13*i+(1.2 if i>6 else 0); w=.70-.03*(i%3); h=2.72+.10*(i%4); R0=(.13,.12,.09,.10,.07,.08,.05,.07,.06)[i]
        z.put(RT.limb('bark_black',spline([(xc+s*(w+.35),JY-.1,dz-.25),(xc+s*w,JY+.25,dz),(xc+s*(w+.03),JY+1.3,dz+.05*sin(i)),(xc+s*w*.75,JY+h*.86,dz+.03),(xc+s*.05,JY+h,dz+.08*cos(i)),(xc-s*w*.7,JY+h*.84,dz+.1),(xc-s*(w+.02),JY+1.5+.2*(i%3),dz+.12)],16),RT.taper(R0,.02,16),6,i+3,cap=False),0,0,0,area=a)
    for i in range(9):                                                              # black tendrils creep down over the treads
        x=X0+.10+(X1-X0-.2)*r.random(); s=-1 if i%2 else 1; x=(X0+.13+.16*r.random()) if s<0 else (X1-.13-.16*r.random()); L=int(r.integers(3,7)); pts=[]
        for k in range(12):
            q=-10.9+k*(L*.538+2.2)/11; y=JY if q<-8.55 else JY-.2*math.ceil((q+8.55)/.538-1e-6); pts.append([x+.09*sin(k*1.3+i),max(0,y)+.018+.012*sin(k*2+i),q])
        z.put(RT.limb('bark_black',spline(pts,26),RT.taper(.034,.006,26),5,i,cap=False),0,0,0,area=a)
    RT.roots_on_walls(z,a,7,3,(.014,.05),'wall|ceil',(1.4,3.2),'bark_black',.7,tendrils=False)
    PL.cover_ivy(z,a,.38,4,fruit=False,where='wall|ceil',size=(.4,.95),stems=False)
    for i,(x,q,h) in enumerate(((.98,-10.6,.55),(2.08,-10.2,.5),(.95,-9.3,.42),(2.10,-9.0,.4))): z.put(PL.fern(i,h,'fern_black',8),x,JY,q,i*50,area=a)
    z.put(DG.sand_pile(.62,1.25,.10,5,'soil_black'),xc-.15,JY-.012,-10.35,0,area=a); z.put(A.moss_lump(.34,.30,.03,2),1.0,.60,-7.15,20,area=a); z.put(A.moss_lump(.30,.26,.03,4),2.02,.20,-6.1,70,area=a)
    MP(z,a,5,2,size=(.15,.4),where='wall'); MP(z,a,4,5,glow=True,size=(.10,.22),where='wall')
    z.light(1.5,3.55,-10.6,(.90,1,.46),6,.2,'A',0,7,'spill',glow=False); z.light(1.05,1.5,-7.0,GREEN,.35,.06,'A',.05,4,'moss'); z.light(xc,2.05,-5.5,COLD,1.6,.1,'A',0,4,'seep',glow=False)
    z.fx('motes',xc,2.6,-9.5,(1.3,2.2,3),(.9,1,.5),.9); z.fx('falling_leaves',xc,3.0,-9.4,(1.2,2.2,3),(.3,.3,.35),.4)
    for n,x,q in (('fruit_black',1.05,-8.9),('fruit_black_small',2.0,-7.9),('rock_small_b',.96,-5.1),('root_piece',2.05,-9.6),('fruit_black',1.9,-5.15)): z.prop(n,x,(JY-.2*max(0,math.ceil((q+8.55)/.538)) if q>-8.55 else JY) if q<-5.32 else 0,q,r.uniform(0,360),area=a)
    z.mood(a,(.010,.020,.016),2.5,16,'amb_jungle',.55); z.sound('root_creak',xc,2.5,-9,.35,2)

    # ================================================================ a29  THE BLACK JUNGLE
    a='a29'; px,pq=1.52,-17.0; sx,sq=1.52,-22.2; F=lambda x,q:floor_y(x,q,y=2.6)
    # --- the crack: open the generated roof above the plinth and hang a rough chimney over it. The lamp sits 3 m up, so the pool on the ground is a true 3 m circle
    z.hide.append(a); TOP=float(RT.rays([[px,8,pq]],[[0,1,0]])[1][0][1]); HS=Mesh()
    for m,v,f,u in shell()[a]:
        c=v[f].mean(1); k=~((np.hypot(c[:,0]-px,c[:,2]-pq)<.75)&(c[:,1]>11)); HS.add(m,v,f[k],u*(tile(m)/tile('cave_wet')) if m=='cave_wall' else u)
    z.shell(HS.remat('cave_wall','cave_wet'),a); LY=TOP+3.2; ap=1.56*(LY-TOP)/(LY-JY)
    n=22; V=[];Fc=[]
    prof=[(1.75,.55),(1.2,-.02),(ap*1.5,-.22),(ap,-.05),(ap*1.05,.35),(ap*2.0,1.2),(ap*2.6,3.0),(0,3.9)]
    for i,(rr,dy) in enumerate(prof):
        for j in range(n):
            t=j/n*2*math.pi; w=1+(.05 if 1<i<5 else .22)*float(noise3(np.array([[cos(t)*1.7+i*.3,sin(t)*1.7,i*.6]]))[0]); V.append([px+cos(t)*rr*w,TOP+dy+(0 if 1<i<5 else .15*float(noise3(np.array([[cos(t)*2,sin(t)*2,i+7.]]))[0])),pq+sin(t)*rr*w])
    for i in range(len(prof)-1):
        for j in range(n): b=(j+1)%n; Fc+=[[i*n+j,i*n+b,(i+1)*n+b],[i*n+j,(i+1)*n+b,(i+1)*n+j]]
    ch=Mesh().add('cave_wet',V,Fc,np.zeros((len(V),2))).boxuv(); v,f,u=ch.parts['cave_wet']; v2=v[f]; nn=np.cross(v2[:,1]-v2[:,0],v2[:,2]-v2[:,0]); z.put(ch if nn[:,1].mean()<0 else ch.flip(),0,0,0,area=a); z.put(ch.flip() if nn[:,1].mean()<0 else ch,0,.02,0,area=a)
    z.light(px,LY,pq,(1,.80,.42),3000,.10,'A',0,24,'chalice',glow=False)
    z.light(px,TOP-.5,pq,GOLD,5,.1,'A',.9,9,'chalice'); z.light(px,4.3,pq+.1,GOLD,78,.35,'A',0,13,'chalice',glow=False)      # lit dust in the beam throws gold up at the smiling face
    z.light(px,JY+1.62,pq,(1,.86,.55),1.6,.04,'A',.14,4,'chalice')
    z.fx('shaft',px,TOP-.1,pq,(2.6,TOP-JY,2.6),(2.3,1.65,.72),2.0,name='chalice'); z.fx('shaft',px,TOP-.1,pq,(1.3,TOP-JY,1.3),(2.4,1.95,1.1),1.,name='chalice'); z.fx('motes',px,3.4,pq,(2.6,4.6,2.6),(1,.85,.45),1.2,name='chalice'); z.fx('mist',px,JY+.25,pq,(3.6,.5,3.6),(1,.85,.55),.6,name='chalice')
    # --- gaps to the rivers: rock face on this side, barred culvert on the east river's side (trogs built the west one)
    def rockface(x0,q0,q1,y0,y1,s,seed):
        ny,nq=11,14; V=[];Fc=[]
        for i in range(ny):
            for j in range(nq):
                u,w=j/(nq-1),i/(ny-1); q=q0+(q1-q0)*u; y=y0+(y1-y0)*w; e=min(1,min(u,1-u)*5,(1-w)*4); d=.10+.42*float(fbm(np.array([[q*.8+seed,y*.8,seed*3.]]),4)[0])+.22*float(ridge(np.array([[q*1.7,y*1.9+seed,2.]]),3)[0]); V.append([x0+s*(.30*(1-w)*e+max(0,d)*e-(1-e)*.55),y,q])
        for i in range(ny-1):
            for j in range(nq-1): b=i*nq+j; Fc+=[[b,b+1,b+nq+1],[b,b+nq+1,b+nq]]
        m=Mesh().add('cave_wet',V,Fc,np.zeros((len(V),2))); v,f,_=m.parts['cave_wet']; t=v[f]; nx=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,0].mean(); m=m if nx*s>0 else m.flip(); z.shell(m.boxuv(),a)
    rockface(6.80,-17.0,-10.9,.3,8.2,-1,3); rockface(-3.52,-19.6,-12.9,.3,5.6,1,8)
    ex,eq=7.45,P(0,432)[1]; z.put(opt(T.culvert,3.9,4.1,2),ex+.15,-3.0,eq,90,area='riverE'); z.solid(ex-.35,-3.2,eq,5.6,9.4,.5,90)
    for i,(dq,y,s) in enumerate(((-2.4,-3.0,1.6),(2.4,-3.0,1.5),(-2.5,-1.6,1.4),(2.5,-1.7,1.3),(-2.3,.2,1.5),(2.3,.2,1.4),(-1.4,1.25,1.5),(0,1.5,1.7),(1.4,1.25,1.5),(-.7,2.5,1.5),(.9,2.6,1.4))): z.put(K.rock_big(i+3,s,'cave_wet',200),ex-.05,y,eq+dq,i*50,area='riverE')
    # --- the colossus
    CO=ST.bronze_colossus().uvscale(.25); z.put(CO,sx,JY-.04,sq,0,col='mesh',area=a,surface='metal')
    z.put(CR.thin(opt(K.moss_layer,CO,'moss',.30,.05,3,.45,1.1),'moss',.5),sx,JY-.04,sq,0,area=a)
    hit,hp,hn,_=RT_rays(CO,sx,JY-.04,sq)
    for i,(x,q) in enumerate(((-1.35,-20.2),(4.3,-20.4),(.2,-20.6),(3.0,-20.9),(1.5,-21.3),(-.6,-22.6),(3.8,-22.7))):       # ferns and ivy have climbed him
        y=hit(x,q)
        if y and y<6.2: z.put(PL.fern(i,.55,'fern_black',7),x,y-.03,q,i*70,area=a); (z.put(RT.hang_card('ivy_black',(x,y+.02,q-.3),.7,.8,180,.10,i),0,0,0,area=a) if i>4 else None)
    y=hit(-1.1,-19.7)
    if y:
        for i in range(5): z.prop('fruit_black' if i%2 else 'fruit_black_small',-1.15+.10*cos(i*2.4),hit(-1.15+.10*cos(i*2.4),-19.75+.1*sin(i*2.4)) or y,-19.75+.10*sin(i*2.4),i*60,area=a)
    # --- plinth in its pool of gold: worn dais, chalice, offerings
    for i in range(15):
        t=i*2.4; q=.42+1.12*math.sqrt(i/14); w=.62+.12*sin(i*3); m=A.block('statue_stone' if i%3 else 'stone_floor',w,.10,w*.8,.022,i,.01,seg=2,chip=.04) if hasattr(A,'block') else Mesh(); z.put(m,px+cos(t)*q,JY-.055+.012*(i%3),pq+sin(t)*q,-math.degrees(t)+r.uniform(-12,12),r.uniform(-2,2),r.uniform(-2,2),area=a)
    z.put(DG.plinth_chalice(1.2,2),px,JY+.02,pq,10,col='cyl',area=a,surface='stone'); z.prop('chalice_platinum',px,JY+1.222,pq,20,area=a)
    for i,(n,dx,dq,yw) in enumerate((('coin_gold',.45,.62,0),('coin_gold',.52,.55,30),('coin_silver',.36,.74,10),('bowl_wood',-.62,.70,0),('fruit_black',-.62,.70,0),('bu_vase_wilted',.78,.18,0),('necklace_serpent',.0,.88,40),('candle_stub',-.82,.28,0),('candle_stub',-.90,.12,0),('star_brass',-.35,.95,20),('bracelet',.88,.52,0))):
        if n=='necklace_serpent': continue
        z.prop(n,px+dx,F(px+dx,pq+dq)+(.07 if n!='fruit_black' else .12),pq+dq,yw+r.uniform(-20,20),area=a)
    fdrape('decal_moss',px-.7,pq-.7,1.5,1.4,60,a)
    # --- path of flat stones
    main=[(1.52,-11.0),(1.05,-11.9),(.22,-12.75),(-.12,-13.75),(.18,-14.75),(.95,-15.45)]; east=[(2.7,-15.8),(4.2,-16.1),(5.55,-17.5),(5.95,-19.8),(5.9,-22.4),(5.2,-24.6),(3.9,-26.4),(1.9,-28.1)]
    lp=LineString(main+[(px,pq)]); le=LineString([(px,pq)]+east)
    for li,(pts,st) in enumerate(((main,.56),(east,.82))):
        L=LineString(pts); k=int(L.length/st)
        for i in range(k+1):
            q=L.interpolate(min(L.length,i*st)); x,qz=q.x+r.uniform(-.07,.07),q.y+r.uniform(-.05,.05); R=r.uniform(.25,.34); ang=np.sort(r.uniform(0,2*math.pi,7)); ang=np.linspace(0,2*math.pi,8)[:-1]+r.uniform(-.25,.25,7)
            m=prism('stone_floor',[(cos(t)*R*r.uniform(.85,1.12),sin(t)*R*r.uniform(.75,1.0)) for t in ang],.09).jitter(.012,6,i+li*40); z.put(m,x,F(x,qz)-.052,qz,r.uniform(0,360),r.uniform(-2.5,2.5),r.uniform(-2.5,2.5),area=a)
            if i%3==1: z.put(A.moss_lump(.26,.18,.03,i),x+R*.8,F(x+R*.8,qz)-.005,qz+.1,i*40,area=a)
    # --- trees
    TR=[(-.72,-14.25,8.2,1,.30),(4.75,-12.9,9.2,2,.28),(-2.55,-17.4,9.6,0,.32),(6.15,-15.3,8.8,3,.24),(-2.45,-12.3,8.4,4,.26),(5.7,-27.3,9.4,5,.28),(-1.4,-25.8,10.2,7,.32),(-2.95,-21.9,10.0,9,.24)]
    def free(c):      # beam, face of the statue and the view up to it, and the stone path, stay open
        x,y,q=c.T; beam=(np.hypot(x-px,q-pq)<1.75)&(y>3.0); face=(np.abs(x-1.5)<2.9)&(q>-24.4)&(q<-15.3)&(y>3.3)&(y<JY+8.4); body=(np.abs(x-1.5)<3.2)&(np.abs(q+21.6)<2.6)&(y<JY+5); return beam|face|body|(y>TOP+.2)
    for i,(x,q,h,sd,rd) in enumerate(TR):
        m=opt(PL.tree_jungle_black,h,sd,.55 if i else .35,rd,i in(0,4)).move(x,JY-.03,q); z.put(CR.thin(drop(m,free),'bark_black',.38),0,0,0,area=a); post(x,q,rd*1.15,4,JY)
        if i%2==0: z.put(PL.mushroom_shelf(i,4,.17,'mushroom_stem').remat('mushroom_stem','bone'),x+sin(i)*rd*.8,JY+1.0+.15*i%1,q+cos(i)*rd*.8,math.degrees(i),area=a)
    for i in range(13):                                                              # lianas down from the roof
        x,q=r.uniform(-3,6.3),r.uniform(-28.8,-12); c=RT.rays([[x,8,q]],[[0,1,0]]); L=r.uniform(4,8.5); 
        if free(np.array([[x,6.,q]]))[0] or not c[0][0]: continue
        z.put(PL.vine_hang(L,i),x,c[1][0][1]+.05,q,area=a)
    # --- undergrowth: shoulder, waist and knee high. big leaves lean over the path near the stair
    hero=[(2.42,-12.25,0,2.4),(-.75,-11.95,5,2.1),(1.02,-13.75,2,1.7),(-1.30,-13.35,3,2.5),(-1.15,-14.85,0,2.2),(-2.2,-15.0,8,2.4),(3.1,-13.4,3,2.6),(4.0,-14.7,10,2.2),(3.35,-11.95,2,1.8),(5.6,-12.1,1,1.9),(-2.7,-13.9,6,1.7),(3.0,-14.9,1,1.3),
          (-2.9,-19.7,0,2.1),(-2.7,-24.2,3,2.6),(4.55,-24.4,1,1.6),(6.35,-24.6,0,2.3),(6.4,-21.2,2,1.6),(4.85,-18.35,5,1.7),(3.6,-28.5,3,2.7),(-.6,-28.6,0,2.0),(-3.0,-26.3,1,2.0),(-2.9,-16.0,9,1.5)]
    taken=[]
    for i,(x,q,sp,h) in enumerate(hero):
        m=opt(PL.plant_black_big,sp,h).rot(0,r.uniform(0,360),0).move(x,F(x,q)-.03,q); z.put(drop(m,lambda c:(np.hypot(c[:,0]-px,c[:,2]-pq)<1.35)),0,0,0,area=a); taken.append((x,q,.45))
    def grow(n,m1,m2,fn,mind,seed):
        R=np.random.default_rng(seed); W=AREAS[a]['W'].buffer(-.3); k=0; tr=0
        while k<n and tr<n*50:
            tr+=1; x,q=R.uniform(-3.4,6.7),R.uniform(-29.2,-11.4); p=Point(x,q); d=min(lp.distance(p),le.distance(p))
            if not W.contains(p) or d<m1 or R.random()<max(0,(d-m2)/3.5) or math.hypot(x-px,q-pq)<1.65 or (abs(x-1.5)<2.9 and -24.6<q<-18.9) or any(math.hypot(x-t[0],q-t[1])<max(mind,t[2]) for t in taken): continue
            taken.append((x,q,mind)); fn(k,x,F(x,q)-.02,q,R); k+=1
    grow(18,.62,1.6,lambda i,x,y,q,R:z.put(PL.fern(i,R.uniform(.5,.85),'fern_black',8),x,y,q,R.uniform(0,360),area=a),.5,1)
    grow(20,.50,1.2,lambda i,x,y,q,R:z.put(PL.grass_patch(R.uniform(.3,.55),12,i,R.uniform(.28,.5),True),x,y,q,R.uniform(0,360),area=a),.42,2)
    grow(7,.75,2.5,lambda i,x,y,q,R:(z.put(K.rock_big(i+2,s:=R.uniform(.45,1.0),'cave_wall',220,moss=.0),x,y,q,R.uniform(0,360),col='mesh',area=a,surface='stone')),.75,3)
    # glowing fungi: teal and violet colonies light their own corner
    def fungi(x,q,col,mat,power,seed,sz=1.5,h=0):
        m=PL.mushroom_cluster(seed,'glow',4,sz,.20).remat('moss_glow',mat).remat('moss','soil_black').remat('mushroom_stem','bone'); y=F(x,q); z.put(m,x,y-.01+h,q,seed*50,area=a); z.light(x,y+.42+h,q,col,power,.10,'A',.24,5,'fungi'); z.fx('fireflies',x,y+.7+h,q,(1.3,1.0,1.3),col,.35)
    for i,(x,q,c,p,s) in enumerate(((-.95,-13.95,TEAL,2.6,1.5),(2.35,-13.1,VIOLET,2.6,1.4),(-2.3,-16.4,VIOLET,3.2,2.0),(4.45,-15.2,TEAL,3.0,1.8),(-2.35,-20.4,TEAL,4.2,2.2),(5.15,-19.0,VIOLET,3.4,1.8),(6.25,-23.4,TEAL,4.0,2.1),(4.5,-26.9,VIOLET,3.8,2.0),(-1.7,-24.5,VIOLET,3.6,2.0),(.2,-27.8,TEAL,3.8,1.7),(5.9,-13.6,TEAL,3.0,1.8))): fungi(x,q,c,'crystal_blue' if c==TEAL else 'glass_purple',p,i+1,s)
    # cold light from a second crack far behind him: everything black gets an edge
    z.light(1.6,9.6,-26.6,(.26,.60,1),46,.5,'A',0,16,'backlight',glow=False); z.fx('shaft',1.9,12.4,-27.2,(2.6,10.5,2.0),(.45,.85,1.5),1.4)
    z.light(-2.9,7.6,-19.6,(.24,.62,.95),9,.35,'A',0,9,'rim',glow=False); z.light(6.3,7.4,-20.6,(.40,.40,1),9,.35,'A',0,9,'rim',glow=False); z.light(5.6,5.2,-12.6,(.24,.80,.85),6,.3,'A',0,8,'rim',glow=False); z.light(-2.6,5.0,-13.6,(.30,.60,1),6,.3,'A',0,8,'rim',glow=False)
    # --- soil, roots, walls
    for i in range(15):
        x,q=r.uniform(-3.2,6.5),r.uniform(-28.8,-11.8); d=r.uniform(0,6.28); Pp=RT.wander([x,0,q],[cos(d),0,sin(d)],r.uniform(1.6,3.2),14,.4,i+60); ok=[(p[0],F(p[0],p[2]),p[2]) for p in Pp if AREAS[a]['W'].buffer(-.15).contains(Point(p[0],p[2])) and math.hypot(p[0]-px,p[2]-pq)>1.7]
        if len(ok)>6: R0=r.uniform(.03,.075); z.put(RT.limb('bark_black',[(u,v+R0*(.25+.5*sin(k*1.1+i)),w) for k,(u,v,w) in enumerate(ok)],RT.taper(R0,.010,len(ok)),5,i,cap=False),0,0,0,area=a)
    RT.roots_on_walls(z,a,11,5,(.03,.10),'wall',(2,5),'bark_black',.8,tendrils=False)
    RT.cards_on_surface(z,a,['ivy_black','ivy_black','ivy_black_thorn','frond_black','roots_hang_1'],74,(1.1,2.9),'wall',6,mind=.7,ymin=2.6,ymax=9.5,hang=True); RT.cards_on_surface(z,a,['frond_black','fern_black','palm_black'],18,(.9,1.6),'wall',9,mind=.8,ymin=1.6,ymax=5,hang=False); MP(z,a,5,4,glow=False,size=(.3,.8),where='wall'); RT.cards_on_surface(z,a,['moss_hang_glow'],10,(.4,.9),'wall',8,ymin=1.8,ymax=6)
    K.stalactite_field(z,a,8,5,.5,2.2,mites=0,thick=1.6,away=((px,pq,1.9),))
    for i in range(7): fdrape(('roots_flat','decal_moss','roots_flat')[i%3],r.uniform(-2.5,5.8),r.uniform(-28,-12.5),r.uniform(1.0,2.0),r.uniform(1.0,1.8),i*50,a)
    # --- someone has been digging here
    hx,hq=-1.95,-15.75 if False else -13.0
    hx,hq=3.85,-17.05; rr=.62; g=lathe('soil_black',[(rr*1.55,-.04),(rr*1.35,.10),(rr*1.12,.24),(rr*.95,.22),(rr*.72,.06),(rr*.45,.012),(0,.010)],18).jitter(.07,3.2,4); z.put(g,hx,F(hx,hq)+.0,hq,area=a); fdrape('decal_mud',hx-.5,hq+.6,1.7,1.4,20,a); z.put(decal('decal_soot',.95,.95,.03),hx,F(hx,hq),hq,area=a)
    z.prop('shovel',hx+.62,F(hx,hq)+.62,hq-.30,60,rz=-68,area=a,fixed=True); z.prop('bone_long',hx+.10,F(hx,hq)+.05,hq+.06,40,area=a); z.prop('arrow',hx-.22,F(hx,hq)+.10,hq+.1,120,rz=20,area=a); z.prop('arrow',hx-.12,F(hx,hq)+.08,hq-.05,150,area=a); z.prop('skull_human',hx-.55,F(hx,hq)+.20,hq-.52,200,rx=14,area=a); z.prop('bone_hand',hx-.95,F(hx,hq)+.03,hq+.35,20,area=a)
    for i in range(5): z.prop('coin_gold' if i%2 else 'coin_silver',hx+.8*cos(i*1.9),F(hx,hq)+.12,hq+.8*sin(i*1.9),i*40,area=a)
    z.prop('chest_small',-1.55,F(-1.55,-16.55)-.17,-16.55,52,rx=-20,rz=16,sc=1.7,area=a,fixed=True); z.solid(-1.55,JY-.1,-16.55,.7,.42,.45,52,'wood'); z.put(DG.sand_pile(.62,.42,.17,3,'soil_black'),-1.75,F(-1.7,-16.7)-.01,-16.72,30,area=a); z.prop('coin_gold',-1.15,None,-16.2,area=a); z.prop('coin_copper',-1.05,None,-16.4,area=a)
    bx,bq=4.95,-16.9; m=sculpt('iron_rust',lambda p:np.linalg.norm(p,axis=1)-.45-.008*fbm(p*9,3),[-.47]*3,[.47]*3,.05,420); z.put(m,bx+.75,F(bx,bq)+.17,bq+1.15,area=a); z.solid(bx+.75,JY,bq+1.15,.7,.6,.7,20,'metal')
    c0=np.array([bx+.52,F(bx,bq)+.40,bq+.80]); lk=[c0+np.array([-.10*k,max(-.37,-.06*k*k*.35)+.0,-.055*k+.05*sin(k)]) for k in range(17)]
    for k in range(16): p,q_=lk[k],lk[k+1]; d=q_-p; z.put(torus_link(),*((p+q_)/2),math.degrees(math.atan2(d[0],d[2])),rx=-math.degrees(math.asin(np.clip(d[1]/np.linalg.norm(d),-1,1))),rz=90*(k%2)+12,area=a)
    z.prop('chess_knight_white',.72,F(.72,-13.35)+.0,-13.02,150,rx=0,rz=14,area=a)
    for i,(n,x,q) in enumerate((('boot_leather',-.62,-13.15),('rock_small_a',.95,-12.55),('fruit_black',-.55,-12.45),('fruit_cluster',.62,-14.35),('stick',-.45,-14.4),('root_piece',.75,-12.0),('hat_felt_red',4.7,-15.75),('pouch',3.0,-15.35),('torch_dead',.55,-15.05),('bone_rib',5.5,-20.6),('skull_gnome',6.25,-20.3),('fruit_black',5.35,-21.6),('stick',5.6,-23.2),('rock_small_c',4.6,-25.0),('fruit_black_small',3.4,-27.2),('eggshell_half',-.2,-15.6),('fruit_black',2.6,-14.6),('rock_small_b',5.2,-18.4),('fruit_black_small',-.5,-15.9),('feather',0,0))):
        if n in PROPS: z.prop(n,x,F(x,q)+.01,q,r.uniform(0,360),area=a)
    # --- low altar at the north wall
    ax,aq=P(1056,105)[0],-29.0; z.put(A.block('statue_dark',1.6,.16,.78,.03,3,.008,seg=4,chip=.05),ax,JY+.40,aq,0,col='box',area=a,surface='stone'); z.put(A.block('statue_stone',1.18,.42,.52,.03,4,.008,seg=3,chip=.04),ax,JY-.01,aq,0,col='box',area=a,surface='stone'); ty=JY+.562
    for s in(-1,1): z.put(A.skullless_boss(.10),ax+s*.36,JY+.22,aq+.265,0,area=a)
    candles(ax-.60,ty,aq-.1,3,3,2.6,'wax_white',3,a,1.1); candles(ax+.62,ty,aq-.05,2,6,2.0,'wax_red',2,a,1.0)
    fd('decal_wax',ax-.5,aq+.08,.5,.4,0,ty,a); fd('decal_moss',ax+.1,aq,.7,.45,20,ty,a)
    for n,dx,dq,yw,kw in (('mirror_hand',.05,.12,20,{}),('bowl_wood',.30,.05,0,{}),('bu_vase_wilted',-.28,-.12,0,{}),('bu_vase_wilted',.40,-.20,0,{}),('fruit_black',-.12,.20,0,{}),('ring_silver',-.18,.05,0,{}),('monkey_brass',.10,-.16,0,{}),('toy_blocks',-.36,.14,30,{})): z.prop(n,ax+dx,ty,aq+dq,yw,area=a,**kw)
    for n,dx,dq in (('candle_stub',-.95,.35),('fruit_cluster',.95,.4),('skull_gnome',1.05,.05),('bowl',-1.1,-.05),('hat_felt_purple',-.55,.75),('music_box',.55,.62)): z.prop(n,ax+dx,F(ax+dx,aq+dq),aq+dq,r.uniform(0,360),area=a)
    # --- air and sound
    for x,q in ((1.2,-13.2),(-2.2,-17.5),(5.6,-19),(1.5,-26.8),(5,-27)): z.fx('mist',x,JY+.3,q,(4,.8,4),(.55,.85,1),.9)
    z.fx('fireflies',1.0,2.6,-13.6,(4,2.4,3.4),(.75,1,.45),1.2); z.fx('fireflies',5.4,2.8,-20.5,(2.4,2.6,6),(.5,1,.7),1.); z.fx('fireflies',1.5,3.2,-27,(8,3,3.5),(.6,.8,1),1.1); z.fx('falling_leaves',2,7,-17,(8,8,9),(.35,.35,.45),1.4); z.fx('drip',4.1,11.5,-24.8,(.4,0,.4)); z.fx('drip',-1.0,11.5,-15.2,(.4,0,.4))
    for x,y,q in ((4.7,8,-13),(-2.5,8.5,-18),(2,9,-27)): z.sound('jungle_chirp',x,y,q,.5,5)
    z.sound('moss_hum',px,2.4,pq,.55,2.6); z.sound('drip_cave',4,2,-24.8,.4,3); z.sound('root_creak',1.8,4,-13.7,.4,3); z.sound('river_rush_far',6.4,1.4,-13.8,.5,3); z.mood(a,(.010,.026,.034),4,30,'amb_jungle',.65)

    # ================================================================ c30, c31 landings and the bridge
    xm=(13.06+14.53)/2
    for a,qa,qb,sd in (('c30',-10.11,-8.40,1),('c31',-15.90,-14.20,-1)):
        qr=qa if sd>0 else qb; z.put(A.arch_portal(1.12,2.42,.46,'cave',5+sd,fill=(1.47,3.05)),xm,0,qr+sd*.24,0,area=a); skirts(a)
        z.put(A.rib(1.47,3.05,'flat',.22,seed=7+sd,legs=False),xm,0,(qa+qb)/2+sd*.25,0,area=a)
        for i in range(5): x=13.2+1.2*r.random(); z.put(PL.algae_drape(.45,.9,i+20).remat('algae','moss').remat('algae_hang','moss_hang'),13.075 if i%2 else 14.515,1.2+.3*(i%3),qa+.35+.24*i,90 if i%2 else -90,area=a)
        fd('decal_puddle',xm+.1,(qa+qb)/2,1.0,.9,20,0,a); fd('decal_moss',xm-.35,(qa+qb)/2-sd*.3,.8,.9,70,0,a); MP(z,a,3,3,size=(.12,.32),where='wall|ceil'); RT.cards_on_surface(z,a,['algae_hang','moss_hang'],7,(.25,.55),'ceil',4,clear=2.1)
        z.mood(a,(.014,.034,.050),2.5,22,'amb_river',.6)
    a='c30'; dframe('d28_30','stone',4,.28,area=a)
    for i in range(11): t=i/10; x=13.25+1.18*t; z.put(RT.hang_card('ivy_black' if i%3 else 'ivy_black_thorn',(x,2.42-.1*(i%2),-8.43),.5,(1.5 if i in(0,1,9,10) else .55)*r.uniform(.8,1.1),180,.08,i),0,0,0,area=a)
    for i in range(4): x=13.18+i*.42; z.put(RT.limb('bark_black',spline([(x,0,-8.47),(x+.1,.8,-8.44),(x-.08,1.7,-8.45),(x+.15,2.6,-8.43)],14),RT.taper(.03,.01,14),5,i),0,0,0,area=a)
    z.light(13.35,1.9,-9.2,GREEN,.8,.08,'A',.08,4,'moss'); z.put(soft_moss([13.06,1.9,-9.2],[1.,0,0],.24,3),0,0,0,area=a); MP(z,a,3,9,glow=True,size=(.10,.2),where='wall')
    for n,x,q in (('lantern_iron',14.15,-8.85),('rope_coil',14.2,-9.55),('oar',13.27,-9.05),('stone_flat',13.35,-8.75),('bone_rib',13.9,-8.65)): z.prop(n,x,0,q,r.uniform(0,360) if n!='oar' else 88,area=a)
    z.light(14.15,.20,-8.85,FIRE,4.5,.04,'F',.3,5,'lantern')
    a='c31'
    for n,x,q in (('candle_stub',13.25,-15.5),('stone_small',14.3,-14.7),('coin_copper',13.7,-15.3),('helmet_rusty',14.28,-15.45)): z.prop(n,x,0,q,r.uniform(0,360),area=a)
    bz=(-10.11-14.20)/2; z.put(CR.thin(A.bridge_stone(4.18,1.40,.9,.44,2),'statue_dark',.62),xm,0,bz,0,col='mesh',area=a,surface='stone')
    for i,(x,q,y) in enumerate(((13.0,-10.35,-1.1),(14.75,-10.3,-1.3),(12.9,-14.0,-1.2),(14.8,-14.05,-1.0),(12.4,-10.4,-2.4),(15.3,-14.0,-2.3))): z.put(K.rock_big(i+4,1.3,'cave_wet',200),x,y,q,i*60,area=a)
    z.light(12.2,2.6,-12.2,COLD,12,.4,'A',0,10,'river',glow=False); z.light(16.2,-.6,-12.0,(.20,.70,1),8,.3,'A',0,8,'river',glow=False)
    for y,s in ((-.95,1.3),(.3,.6)): z.fx('mist',xm,y,bz,(6,.9*s,4),(.6,.85,1),1.2*s)
    z.fx('shaft',11.9,5.8,-12.4,(1.6,7,1.4),(.35,.60,1),1.2); z.fx('drip',xm-.3,5.2,bz,(.8,0,1.4),rate=1.6); z.sound('river_rush',xm,-1.4,bz,1.,5); z.sound('wind_tunnel_far',xm,1.5,bz,.4,4)
    z.prop('stone_small',14.25,.80,bz+.35,30,area=a); z.prop('stone_flat',13.75,.70,bz-1.05,80,area=a)

    # ================================================================ a31  the hall of queens
    a='a31'; H=3.048; X0,Q0,X1,Q1=11.49,-22.08,17.66,-15.90
    C1,C2,C3,C4=12.25,13.45,14.30,16.85
    QN=[(C1,-21.37,0,30),(C2,-21.42,1,4),(C3,-21.35,3,-14),(C4,-21.37,4,-28),(C1,-19.80,5,75),(C1,-18.18,6,100),(C1,-16.66,2,128),(C4,-19.80,7,-80),(C4,-18.18,8,-104),(C4,-16.66,9,-132),(15.29,-16.60,10,176)]
    for i,(x,q,s,yw) in enumerate(QN):
        m=CR.queen_lite(s); z.put(m.uvscale(.5),x,0,q,yw,area=a); z.solid(x,0,q,.56,2.5,.56,yw); z.put(CR.slime_cards(m,11+i%4,i),x,0,q,yw,area=a)
        for k in range(2): t=i*1.7+k*2.6; z.put(A.moss_lump(.26,.20,.035,i+k,'moss'),x+.22*sin(t),.40,q+.22*cos(t),i*40+k*90,area=a)
        fd('decal_slime',x+.25*sin(rad(yw)),q+.25*cos(rad(yw)),1.05,1.0,i*47,0,a)
    # she once stood in front of the door: an arc scraped into the floor
    m=Mesh(); A0=np.linspace(0,1,9)
    for k in (-1,1): m+=RT.ribbon('decal_scratches',np.stack([15.29+(C3-15.29)*A0+.05*k,0*A0+.012,-21.36+.24*np.sin(A0*math.pi)+.22*k],1),.40,np.array([0,0,1.]))
    z.put(m,0,0,0,area=a); fd('decal_scratches',15.25,-21.55,.85,.95,0,0,a); fd('decal_scratches',14.85,-21.25,.9,.7,90,0,a); fd('decal_dust',15.3,-21.75,.95,.5,0,0,a)
    z.prop('candle_stub',15.72,None,-21.6,area=a); z.fx('dust',15.31,.5,-21.85,(.9,.9,.3),(.8,.9,1),.4)
    for i,(q,sd) in enumerate(((-17.42,1),(-18.99,2),(-20.58,3))): z.put(A.rib(X1-X0,H,'flat',.26,seed=sd,legs=False),(X0+X1)/2,0,q,0,area=a)
    for i,(x,q) in enumerate(((X0+.13,Q0+.13),(X1-.13,Q0+.13),(X0+.13,Q1-.13),(X1-.13,Q1-.13))): z.put(A.pillar(H,'square',.13,seed=i+2),x,0,q,0,col='box',area=a,surface='stone')
    skirts(a); z.put(A.arch_portal(1.12,2.42,.40,'pale',6,fill=(1.47,H)),xm,0,Q1+.10,0,area='c31')
    for i,w in enumerate(z.walls(a,.8)):
        L=w['len']; t=(w['p1']-w['p0'])/L; k=max(1,int(L/1.15))
        for j in range(k):
            c=w['p0']+t*L*(j+.5+r.uniform(-.15,.15))/k+w['n']*.012; x,q=c
            if 14.7<x<15.95 and q<-21.8: continue
            z.put(PL.algae_drape(r.uniform(.8,1.3),r.uniform(1.1,1.9),i*9+j).remat('algae','moss').remat('algae_hang','moss_hang'),x,H-r.uniform(1.4,2.1)-.15,q,w['yaw'],area=a)
    z.swap(a,'floor','stone_floor'); RT.cards_on_surface(z,a,['moss_hang'],26,(.25,.7),'ceil',5,clear=2.0,mind=.4); MP(z,a,10,6,size=(.2,.5),where='wall|ceil')
    for i in range(6): fd('decal_puddle' if i%2 else 'decal_slime',14.6+r.uniform(-1.6,1.6),-18.8+r.uniform(-1.9,1.9),r.uniform(.8,1.6),r.uniform(.7,1.3),i*70,0,a)
    for i,(x,q,n,s,l) in enumerate(((12.72,-21.05,3,1,2),(13.45,-20.95,2,5,2),(16.35,-21.05,3,3,3),(12.78,-19.65,2,8,2),(12.72,-17.95,3,6,2),(16.32,-19.55,3,9,3),(16.35,-18.0,2,4,1),(15.05,-17.1,2,7,2))): candles(x,0,q,n,s,1.5 if l==2 else 1.8,'wax_white' if i%3 else 'wax_red',l,a,1.05)
    z.light(14.65,2.86,-18.9,ICE,8,.25,'A',0,7,'shaft',glow=False); z.put(A.iron_grate(.72,.72,3),14.65,H-.03,-18.55,0,rx=-90,area=a); z.fx('shaft',14.65,3.0,-18.9,(1.0,2.95,1.0),(.42,.65,1),1.3); z.fx('motes',14.65,1.5,-18.9,(1.5,2.4,1.5),(.7,.85,1),.8); z.light(12.3,2.5,-20.6,GREEN,.6,.1,'A',0,4,'slime',glow=False); z.light(17.2,2.5,-17.4,TEAL,1.6,.1,'A',0,4,'slime',glow=False)
    for x,q in ((13.4,-17.8),(15.9,-20.4),(14.3,-20.0),(12.3,-18.9)): z.fx('drip',x,H-.02,q,(.15,0,.15),rate=.9)
    for i,(n,x,q) in enumerate((('chalice_silver',13.05,-21.05),('coin_silver',13.2,-20.75),('coin_gold',13.55,-20.7),('coin_silver',16.4,-20.75),('bu_vase_wilted',12.75,-20.7),('bu_vase_wilted',16.15,-19.2),('bracelet',16.4,-18.35),('gem_emerald',12.85,-18.55),('ring_silver',15.35,-17.0),('crown_small',14.0,-20.78),('candle_tall',12.9,-17.55),('candle_tall',16.0,-17.5),('mirror_hand',16.55,-20.55),('rock_small_b',14.9,-16.35),('fruit_black',13.75,-20.75),('bowl',12.65,-19.1),('key_iron',12.9,-16.45),('glove_leather',15.0,-19.9),('box_silver',16.3,-16.45),('stone_small',14.0,-17.5),('torch_dead',14.95,-20.2),('coin_copper',15.5,-20.2))): z.prop(n,x,0,q,r.uniform(0,360),area=a)
    z.put(A.floor_slab_loose(3),14.95,.0,-19.6,30,area=a); z.put(A.rubble_pile(.38,4,n=9),12.05,0,-17.42,0,area=a); fd('decal_crack_2',15.35,-19.3,1.3,1.2,0,0,a)
    z.sound('drip_cave',14.6,1.5,-19,.7,3); z.sound('stone_murmur',14.6,1.6,-21,.25,2); z.sound('candle_flutter',13,.3,-21,.5,1.2); z.mood(a,(.012,.030,.024),2.5,16,'amb_crypt',.65)

    # ================================================================ c32  hidden passage
    a='c32'; dframe('s31_32','stone',2,.18,-.17,a); xk=15.315
    web(14.58,-22.41,135,.8,3.0,a); web(16.05,-22.41,-135,.7,3.0,a); fd('decal_dust',xk,-22.95,1.4,1.1,0,0,a); fd('decal_scratches',xk,-22.75,.9,.7,0,0,a)
    z.light(xk,2.3,-22.95,(.40,.62,1),1.1,.1,'A',0,3.5,'seep',glow=False); z.prop('bone_rib',14.75,0,-22.7,30,area=a); z.prop('torch_dead',15.9,0,-23.1,80,area=a); z.fx('dust',xk,1.2,-22.95,(1.3,1.8,1),rate=.6); z.mood(a,(.010,.014,.022),2,12,'amb_crypt',.7)

    # ================================================================ a32  the crypt of Jorg
    a='a32'; X0,Q0,X1,Q1=13.01,-28.25,20.65,-23.64; cx,cq=P(1400,174)
    z.put(A.block('stone_floor',3.3,.14,2.0,.03,5,.006,seg=5,chip=.05),cx,0,cq,0,col='mesh',area=a,surface='stone'); by=.138
    z.put(ST.sarcophagus(True).uvscale(.7),cx,by,cq,0,area=a)
    for dx,dq,w,d in ((0,.42,2.3,.12),(0,-.42,2.3,.12),(1.08,0,.14,.9),(-1.08,0,.14,.9)): z.solid(cx+dx,by,cq+dq,w,.82,d)
    z.solid(cx,by,cq,2.0,.2,.7); z.put(ST.wight_remains(),cx,by+.20,cq,0,area=a)
    z.prop('sword_azure',cx+.10,by+.20+.315,cq+.02,8,area=a); z.prop('necklace_serpent',cx-.40,by+.20+.27,cq+.0,90,rx=0,area=a)
    z.light(cx+.12,by+.78,cq,(.34,.62,1),2.4,.12,'A',.65,3.5,'sword'); z.fx('motes',cx,by+.9,cq,(1.8,.8,.8),(.5,.75,1),.7)
    z.prop('sarcophagus_lid',cx+.15,.10,cq+1.28,4,rx=-62,area=a,fixed=True); z.solid(cx+.15,0,cq+1.05,2.3,.75,.35,4)
    fd('decal_scratches',cx-.4,cq+.95,1.6,.7,10,by,a)
    for i,(x,q) in enumerate(((15.0,Q0),(18.0,Q0),(20.65,-25.94),(13.01,-25.94))): z.put(A.pillar(H,'engaged',.18,seed=i+20),x,0,q,(0,0,-90,90)[i],col='box',area=a,surface='stone')
    for i,x in enumerate((14.35,16.45,19.45)): z.put(A.rib(Q1-Q0,H,'flat',.28,seed=30+i,legs=False),x,0,(Q0+Q1)/2,90,area=a)
    skirts(a); 
    for i,(x,w) in enumerate(((16.5,.95),(19.2,.95))): z.put(join(quad('serpent_panel',(-w/2,0,.03),(w/2,0,.03),(w/2,w*1.33,.03),(-w/2,w*1.33,.03),uv='fit'),A.block('statue_stone',w+.2,.10,.10,.015,i,.004).move(0,-.10,.05),A.block('statue_stone',w+.2,.12,.12,.015,i+4,.004).move(0,w*1.33,.06),A.block('statue_stone',.10,w*1.33,.08,.015,i+8,.004).move(-w/2-.05,0,.04),A.block('statue_stone',.10,w*1.33,.08,.015,i+9,.004).move(w/2+.05,0,.04)),x,.95,Q0+.002,0,area=a)
    z.put(A.wall_niche(.5,.8,.24,seed=3),20.64,1.15,-24.75,-90,area=a); z.prop('skull_human',20.50,1.225,-24.75,-90,area=a); z.put(A.wall_niche(.5,.8,.24,seed=5),20.64,1.15,-27.1,-90,area=a); z.prop('urn_burial_small',20.50,1.225,-27.1,-90,area=a)
    z.put(quad('sign_jorg',(-1.0,0,0),(1.0,0,0),(1.0,.25,0),(-1.0,.25,0),uv='fit'),17.85,2.42,Q0+.012,0,area=a); z.trigger('sign',p=[17.85,2.54,Q0+.02],r=1.0,text='JORG THE DEFILER')
    # six rusty snakes stand watch; two still hold a flame
    for i,(x,q,l) in enumerate(((16.25,-26.85,1),(16.25,-24.95,0),(19.45,-26.85,0),(19.45,-24.95,1),(14.0,-27.75,0),(20.15,-27.8,0))):
        z.prop('candlestick_snake',x,by if False else (.138 if abs(x-cx)<1.65 and abs(q-cq)<1.0 else 0),q,(120,60,-120,-60,45,-45)[i],area=a); y0=.138 if abs(x-cx)<1.65 and abs(q-cq)<1.0 else 0
        t=rad((120,60,-120,-60,45,-45)[i]); wx,wq=x+sin(t)*CR.SNAKE_TOP[2],q+cos(t)*CR.SNAKE_TOP[2]
        if l: z.fx('flame',wx,y0+CR.SNAKE_TOP[1]-.004,wq,(.028,.062,.028),(1,.8,.5)); z.light(wx,y0+CR.SNAKE_TOP[1]+.10,wq,FIRE,3.4,.035,'F',.24,5,'candle')
    z.light(cx+.1,2.92,cq-.05,ICE,10,.16,'A',0,7,'beam',glow=False); z.fx('shaft',cx+.1,3.02,cq,(1.3,2.7,.9),(.55,.82,1.25),1.2); z.put(A.iron_grate(.7,.7,5),cx+.1,H-.03,cq+.35,0,rx=-90,area=a); z.fx('dust',cx,1.5,cq,(3,2.4,2.4),(.9,.95,1),1.2)
    z.light(13.6,1.9,-24.3,(.35,.55,1),1.6,.15,'A',0,4,'seep',glow=False); z.light(20.0,1.8,-27.0,(.45,.40,1),1.6,.15,'A',0,4,'seep',glow=False)
    # grave goods in heaps, urns along the walls
    z.put(LT.chest(True,False,.70,.42,.32,4),14.0,0,-27.78,20,col='box',area=a); z.put(LT.coin_pile(.34,3,n=60),14.95,0,-27.55,area=a) if LT.coin_pile(.34,3,n=60).tris()<3500 else None
    UR=[(13.35,-27.0,0),(13.32,-26.55,1),(13.7,-24.0,0),(13.32,-24.3,1),(18.75,-27.95,0),(19.2,-27.98,1),(20.35,-26.35,0),(20.35,-25.45,0),(20.3,-24.05,0),(19.85,-23.95,1),(17.0,-23.95,0),(17.4,-23.92,1),(16.6,-27.98,1)]
    for i,(x,q,k) in enumerate(UR): z.prop('urn_burial_small' if k else 'urn_burial',x,0,q,r.uniform(0,360),area=a)
    for i,(n,x,q) in enumerate((('sword_rusty',14.75,-28.0),('helmet_rusty',15.5,-27.85),('shield_wood',15.55,-28.0),('bowl_gecko_gold',14.55,-27.35),('statuette_unicorn',13.55,-27.4),('chalice_silver',14.7,-27.75),('coin_gold',14.5,-27.0),('coin_gold',14.75,-27.1),('coin_silver',14.3,-26.95),('gem_ruby',14.65,-27.2),('gem_ruby',cx-.95,cq+.98),('nugget_gold',15.2,-27.25),('dagger_serrated',18.3,-27.75),('bone_long',19.7,-24.4),('bone_jaw',20.1,-24.6),('skull_human_jaw',19.95,-27.45),('bone_vertebra',19.7,-27.2),('gauntlet',cx+1.35,cq+.75),('candle_stub',16.1,-27.6),('candle_stub',16.2,-24.4),('scroll',18.9,-24.1),('horn_hunting',18.4,-23.95),('bracelet',15.0,-27.0),('crown_small',14.2,-27.3),('mummified_rat',13.4,-25.4),('pouch_coins',14.35,-27.7),('stone_small',17.2,-24.35),('brick_loose',20.0,-25.0),('bone_rib',18.1,-24.2))): z.prop(n,x,.14 if abs(x-cx)<1.6 and abs(q-cq)<.98 else 0,q,r.uniform(0,360),area=a)
    for i in range(11): fd('decal_dust',X0+.7+(X1-X0-1.4)*((i*.37)%1),Q0+.6+(Q1-Q0-1.2)*((i*.61)%1),r.uniform(1.3,2.2),r.uniform(1.2,1.9),i*50,0,a)
    fd('decal_dust',cx,cq+.78,2.6,.5,0,by,a); fd('decal_crack_1',14.9,-25.2,1.5,1.4,30,0,a); fd('decal_crack_3',19.6,-26.0,1.2,1.1,80,0,a)
    web(X0,Q0,45,1.4,H,a); web(X1,Q0,-45,1.3,H,a); web(X1,Q1,-135,1.4,H,a); web(X0,Q1,135,1.2,H,a)
    for i,(p0,p1,s0,s1) in enumerate((((19.5,1.3,-26.8),(18.9,1.0,-26.3),.8,.5),((20.6,2.3,-26.6),(19.5,1.4,-26.85),.9,.7),((14.4,2.7,-27.9),(14.0,1.35,-27.75),1.,.6))):      # sheets of web between things
        p0,p1=np.array(p0),np.array(p1); up=np.array([0,1.,0]); m=quad('cobweb_sheet',p0-up*s0*.5,p1-up*s1*.5,p1+up*s1*.4,p0+up*s0*.4,3,3,uv='fit').map(lambda v:v-np.stack([v[:,0]*0,.06*np.sin(np.clip((v[:,0]-min(p0[0],p1[0]))/(abs(p1[0]-p0[0])+1e-6),0,1)*math.pi),v[:,0]*0],1)); z.put(m,0,0,0,area=a)
    RT.cards_on_surface(z,a,'cobweb_sheet',14,(.35,.9),'ceil',6,clear=1.95,mind=.5); RT.cards_on_surface(z,a,list(RT.ROOT_CARDS),9,(.3,.7),'ceil',7,clear=2.0)
    z.sound('wind_tunnel_far',cx,1.5,cq,.35,3); z.sound('stone_murmur',cx,1,cq,.35,2); z.mood(a,(.012,.016,.028),2.5,15,'amb_crypt',.8)
# ------------------------------------------------------------------ small tools
def torus_link(L=.17,w=.052,r=.017):
    t=np.linspace(0,2*math.pi,13); return tube('iron_rust',[(math.sin(a)*w,0,math.cos(a)*L*.5) for a in t],r,5,cap=False)
def ST_top(m): return m.bounds()[1][1]
def RT_rays(m,x0,y0,z0):
    """height lookup on top of a placed mesh"""
    import trimesh; V=[];F=[];o=0
    for v,f,_ in m.parts.values(): V.append(v+[x0,y0,z0]);F.append(f+o);o+=len(v)
    t=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)
    def hit(x,q):
        l,_,_=t.ray.intersects_location([[x,20,q]],[[0,-1,0]],multiple_hits=False); return float(l[0][1]) if len(l) else None
    return hit,None,None,None
