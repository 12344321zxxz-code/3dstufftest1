"""THE BURROW (areas 5-9 + passages c67 c78 c89): the sheep-fauns' home. Storybook-cosy, gone wrong.
Green moss glow in the mud tunnel -> amber lamp in the waiting room -> golden study -> hearth-orange kitchen -> dim passage -> red closet."""
from holelib import *
from holelib.world import *
import shapely
WARM=(1,.60,.27); HEARTH=(1,.42,.13); GREEN=(.42,1,.22); COLD=(.30,.55,.75); RED=(1,.16,.07); VIOLET=(.55,.28,1)
def build(z):
    global RT,FU,KI,BL,AR,PL,RK,KT,HM
    from props import roots as RT, furniture as FU, kitchen as KI, books_light as BL, arch as AR, plants as PL, rocks as RK, _kit as KT, _home as HM
    for a in z.ids: walls_dress(z,a)
    portals(z); a5(z); a6(z); c67(z); a7(z); c78(z); a8(z); c89(z); a9(z)
# =============================================================== helpers
def rnd(s): return np.random.default_rng(s)
def V2(dx,dz): l=math.hypot(dx,dz); return dx/l,dz/l
def opt(fn,*a,**k):
    try: return fn(*a,**k)
    except Exception as e: print('  skip',getattr(fn,'__name__',fn),repr(e)[:90]); return None
def have(*names):
    for n in names:
        if n in PROPS: return n
def wall(z,x,w,yaw,h=1.4,off=.0): return z.on_wall(x,w,yaw,h,off)
def onwall(z,mesh,x,w,yaw,h,off=.0,roll=0,**k):
    """hang a wall model (back at z=0) on the wall met from (x,w) in direction yaw, model base at height h"""
    lo,hi=mesh.bounds(); X,_,Z,yy=wall(z,x,w,yaw,h+(lo[1]+hi[1])/2,off); return z.put(mesh,X,h,Z,yy,rz=roll,**k)
def against(z,mesh,x,w,yaw,off=.02,y=0,hs=(.3,),**k):
    """stand furniture with its back against a curved wall: closest of three probes"""
    lo,hi=mesh.bounds(); d=np.array([math.sin(math.radians(yaw)),0,math.cos(math.radians(yaw))]); s=np.array([d[2],0,-d[0]]); D=[]
    for q in (-.46,-.23,0,.23,.46):
        for h in hs:
            o=np.array([x,h+y,w])+s*q*(hi[0]-lo[0]); r=ray(o,d)
            if r: D.append(r[2])
    D=min(D)-off+lo[2]; p=np.array([x,0,w])+d*D; return z.put(mesh,p[0],y,p[2],yaw+180,**k),p[0],p[2],yaw+180
def drape(mat,c,n,up,w,h,nx=5,ny=5,off=.008,lift=.35):
    """picture projected on the real shell"""
    c=np.asarray(c,float); n=np.asarray(n,float); n/=np.linalg.norm(n); up=np.asarray(up,float); up=up-n*(up@n); up/=np.linalg.norm(up); s=np.cross(up,n)
    m=quad(mat,(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),nx,ny,uv='fit')
    def fn(v):
        P_=c+np.outer(v[:,0]*w,s)+np.outer(v[:,1]*h,up); ok,p,nn,_=RT.rays(P_+n*lift,np.repeat(-n[None],len(P_),0),lift+.5); return np.where(ok[:,None],p,P_)+n*off
    return m.map(fn)
_dk=[0]
def fdecal(z,mat,x,w,sx,sz,yaw=0,n=5,area=None,off=None):
    _dk[0]=(_dk[0]+1)%5; y=floor_y(x,w,area=area); a=math.radians(yaw); z.put(drape(mat,(x,y,w),(0,1,0),(-math.sin(a),0,-math.cos(a)),sx,sz,n,n,.005+.0016*_dk[0] if off is None else off),0,0,0,area=area or area_at(x,w))
def wdecal(z,mat,x,w,yaw,h,sx,sy,n=5,off=.008):
    d=(math.sin(math.radians(yaw)),0,math.cos(math.radians(yaw))); r=ray((x,h,w),d); z.put(drape(mat,r[0],r[1],(0,1,0),sx,sy,n,n,off),0,0,0,area=area_at(x,w))
def cat_static(z,ms,area): z.put(join(*ms),0,0,0,area=area)
def candle(z,x,y,w,kind='candle_stub',p=4,yaw=0,sc=1,col=WARM,halo=.30,light=True,fxs=1,reach=4.5,area=None):
    """unlit model + animated flame(s) + one baked light"""
    F=BL.FLAME[kind]; z.put(prop_mesh(kind),x,y,w,yaw,sc=sc,area=area); a=math.radians(yaw); c,s=math.cos(a),math.sin(a); q=[]
    for (fx,fy,fz) in F: X=x+(fx*c+fz*s)*sc; Z=w+(-fx*s+fz*c)*sc; Y=y+fy*sc; q.append((X,Y,Z)); z.fx('flame',X,Y-.004,Z,(.026*sc,.055*sc,.026*sc))
    if light: X,Y,Z=np.mean(q,0); z.light(X,max(b[1] for b in q)+.05,Z,col,p,.03,'F',halo,reach,'candle')
def lantern(z,x,y,w,kind='lantern_iron',p=14,yaw=0,col=WARM,below=False,halo=.55,reach=7,r=.05,area=None,**k):
    z.put(prop_mesh(kind),x,y,w,yaw,area=area,**k); fy=BL.FLAME[kind][0][1]; z.light(x,y-.07 if below else y+fy+.02,w,col,p,.09 if below else r,'F',halo,reach,'lantern')
def hung_lantern(z,x,w,y,kind='lantern_iron',p=14,yaw=0,seed=0,area=None,**k):
    """lantern on a root that curls down out of the ceiling. y = lantern base"""
    top=prop_mesh(kind).bounds()[1][1]; c=z.ceil(x,w); q=rnd(seed); t=y+top-.012; ox,oz=q.uniform(-.12,.12,2)
    P_=[(x+ox*1.6,c+.05,w+oz*1.6),(x+ox,c-(c-t)*.35,w+oz),(x-ox*.4+.03,t+.10,w-oz*.4),(x+.035,t+.02,w),(x+.004,t-.016,w),(x-.032,t+.012,w),(x-.030,t+.055,w+.01)]
    z.put(RT.root(P_,.030,.009,seed,True,n=20),0,0,0,area=area)
    for i in range(3): a=q.uniform(0,6.28); z.put(RT.root([(x+ox*1.6+math.cos(a)*.35,c+.03,w+oz*1.6+math.sin(a)*.35),(x+ox*1.6+math.cos(a)*.14,c-.04,w+oz*1.6+math.sin(a)*.14),(x+ox*1.2,c-(c-t)*.25,w+oz*1.2)],.026,.012,seed*3+i,False,n=8),0,0,0,area=area)
    lantern(z,x,y,w,kind,p,yaw,area=area,**k)
def dome_ribs(z,area,cx,cz,azs,seed=0,r=.06,k=3,top=1.0,mat='root_bark'):
    """living ribs: twisted roots that grow up the real wall and over the vault to meet above the middle"""
    bag=RT.Bag(); g=rnd(seed); A=AREAS[area]; sp=A['h']*.6
    for j,az in enumerate(azs):
        a=math.radians(az); d=np.array([math.sin(a),0,math.cos(a)]); s=np.array([d[2],0,-d[0]]); D=ray((cx,.7,cz),d)
        if D is None: continue
        D=D[2]; e0=math.atan2(sp-1,D); el=np.linspace(e0+.06,math.pi/2*top,8); O=[];R_=[]
        for h in (.02,.35,.75,1.15,sp-.04): O.append((cx,h,cz));R_.append(d)
        for e in el: O.append((cx,1.,cz)); R_.append(d*math.cos(e)+np.array([0,math.sin(e),0]))
        ok,P_,N,_=RT.rays(O,R_,6); P_,N=P_[ok],N[ok]; n=len(P_); u=np.linspace(0,1,n); m=17; q=np.linspace(0,1,m); P2=np.stack([np.interp(q,u,P_[:,c]) for c in range(3)],1); N2=np.stack([np.interp(q,u,N[:,c]) for c in range(3)],1)
        for i in range(k):
            rr=r*g.uniform(.6,1.25); ph=g.uniform(0,6.28); tw=g.uniform(1.2,2.4); fl=np.exp(-q*9); off=(.10*np.sin(ph+q*6.28*tw)*(1-.5*q)+(i-(k-1)/2)*(.05+.20*fl)); o=P2+s*off[:,None]+N2*.3; ok,h,nn,_=RT.rays(o,-N2,.9); Q=np.where(ok[:,None],h,P2+s*off[:,None]); Q=Q+N2*(rr*(.30+.55*np.cos(ph*1.7+q*6.28*tw))+.05*fl)[:,None]; Q[0,1]=-.06
            R2=rr*(1-.45*q)*(1+1.1*fl)*(1+.16*np.sin(q*21+ph)); bag.add(RT.limb(mat,RT._smooth(Q,1),R2,7 if rr>.05 else 6,seed*11+j*5+i))
            for t in g.integers(3,14,2): bag.add(RT.limb(mat,RT.wander(Q[t],s*g.choice([-1,1])*.8+N2[t]*.15+np.array([0,-.5,0]),g.uniform(.2,.6),6,.4,seed*7+j*9+i*3+int(t)),RT.taper(rr*.32,.004,6),4,cap=False))
    z.put(bag.mesh(),0,0,0,area=area)
def skirt(z,area,seed=0,r=(.045,.075),mat='root_bark',y=.03,strands=2):
    """roots creeping along the foot of the walls so that no floor edge is a hard line"""
    g=rnd(seed+5); bag=RT.Bag(); runs=[]
    for w in z.walls(area):
        if runs and np.linalg.norm(runs[-1][-1][0]-w['p0'])<.06: runs[-1].append((w['p1'],w['n']))
        else: runs.append([(w['p0'],w['n']),(w['p1'],w['n'])])
    for j,R_ in enumerate(runs):
        p=np.array([a for a,_ in R_]); n=np.array([b for _,b in R_]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); m=max(6,int(L[-1]/.16)); q=np.linspace(0,L[-1],m); X=np.stack([np.interp(q,L,p[:,i]) for i in (0,1)],1); N=np.stack([np.interp(q,L,n[:,i]) for i in (0,1)],1); N/=np.linalg.norm(N,axis=1)[:,None]
        for i in range(strands):
            rr=g.uniform(*r)*(1-.3*i); ph=g.uniform(0,6.28); o=rr*.35+.05*i+.03*np.sin(ph+q*2.3); Y=y+.045*i+.035*np.sin(ph*2+q*3.1); Y[0]=Y[-1]=-.05; bag.add(RT.limb(mat,np.stack([X[:,0]+N[:,0]*o,Y,X[:,1]+N[:,1]*o],1),rr*(1+.2*np.sin(q*7+ph)),6,seed+j*3+i))
    z.put(bag.mesh(),0,0,0,area=area)
def runner(z,pts,width=.8,mat='rug_runner',seed=0,area=None,n=14):
    """one strip of floor runner that follows path points and the bumpy floor. picture length along the path"""
    P_=spline([P(*p) for p in pts],n); g=rnd(seed); T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; S_=np.stack([-T_[:,1],T_[:,0]],1); k=6; U=np.linspace(-.5,.5,k+1); G=np.stack([P_+S_*(u*width) for u in U],1); O=np.concatenate([G.reshape(-1,2)[:,:1],np.full((n*(k+1),1),1.),G.reshape(-1,2)[:,1:]],1); ok,p,_,_=RT.rays(O,np.repeat([[0,-1.,0]],len(O),0),3); Y=np.where(ok,p[:,1],0).reshape(n,k+1); Y=np.maximum(Y,(np.roll(Y,1,0)+np.roll(Y,-1,0))/2*0+Y)+.014+.012*noise3(np.concatenate([G.reshape(-1,2)*2.3,np.full((n*(k+1),1),seed)],1)).reshape(n,k+1).clip(0)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]); V=np.stack([G[...,0],Y,G[...,1]],-1).reshape(-1,3); UV=np.stack([np.repeat(U[None]+.5,n,0),np.repeat((L/L[-1])[:,None],k+1,1)],-1).reshape(-1,2); F=[]
    for i in range(n-1):
        for j in range(k): a=i*(k+1)+j; F+=[[a,a+k+1,a+k+2],[a,a+k+2,a+1]]
    m=Mesh().add(mat,V,F,UV); v,f,u=m.parts[mat]; nn=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]]); z.put(m if nn[1]>0 else m.flip(),0,0,0,area=area or area_at(*P_[n//2]))
def scat(z,area,names,n,seed=0,box=None,avoid=(),margin=.2,near=True,lie=False,mind=.12):
    g=rnd(seed)
    for (x,y,w,a) in z.scatter(area,n,margin,seed,avoid,mind,near): z.prop(names[g.integers(len(names))],x,None,w,a)
# =============================================================== shell dressing
def walls_dress(z,a):
    S={'a5':(46,.02,.075),'a6':(20,.02,.055),'c67':(14,.02,.06),'a7':(16,.02,.055),'c78':(26,.02,.06),'a8':(0,0,0),'c89':(26,.02,.065),'a9':(16,.015,.04)}[a]
    if S[0]: RT.roots_on_walls(z,a,S[0],3,(S[1],S[2]),length=(1.,3.6))
def portals(z):
    """root arches in every mouth between two spaces"""
    L=[((552,968),(566,940),1.90,'a5'),((478,909),(464,938),2.04,'a6'),((372,931),(400,951),2.04,'a7'),((325,1033),(357,1030),2.04,'a7'),((425,1150),(415,1184),2.04,'c78'),((498,1143),(502,1174),2.04,'c89'),((480,1067),(488,1022),2.02,'a9')]
    for i,(p,q,h,a) in enumerate(L):
        A_,B_=np.array(P(*p)),np.array(P(*q)); c=(A_+B_)/2; d=B_-A_; w=np.linalg.norm(d); w=min(w,1.75); z.put(RT.root_arch(w-.14,h-.06,.42,seed=20+i,n=6,r=.085),c[0],0,c[1],yaw_to(-d[1],d[0]),area=a)
# =============================================================== rooms
def a5(z):
    z.mood('a5',(.012,.030,.012),1.5,13,'amb_burrow',.18)
    RT.root_ribs(z,'a5',2.1,2,4,.055); RT.moss_patches(z,'a5',26,1,True,(.16,.5),'wall|ceil'); RT.moss_patches(z,'a5',10,5,False,(.2,.5),'wall|floor')
    RT.cards_on_surface(z,'a5','moss_hang_glow',12,(.2,.42),'ceil',2); RT.cards_on_surface(z,'a5',list(RT.ROOT_CARDS),26,(.25,.6),'ceil',4)
    for px,py,h,p in ((585,1212,1.35,2.4),(610,1160,.9,2.6),(607,1095,1.5,2.6),(622,1062,.6,1.6),(600,1040,1.3,2.2),(583,985,1.2,1.6)): x,w=P(px,py); z.light(x,h,w,GREEN,p,.25,'A',0,5,'moss',False)
def a6(z):
    z.mood('a6',(.030,.022,.012),2,14,'amb_burrow',.25); cx,cz=z.c('a6')
    dome_ribs(z,'a6',cx,cz,[-165,-128,-45,0,48,95,135,172],1); skirt(z,'a6',1)
    tx,tz=P(517,934); T_=FU.table(1.25,.72,.74,'fancy',3); z.put(T_,tx,0,tz,108,col='box'); lantern(z,*P(521,925)[:1],.74,P(521,925)[1],'oil_lamp',15,area='a6')
    z.light(cx-1.2,1.9,cz+1.2,COLD,1.2,.3,'A',0,4,'seep',False)
def c67(z):
    z.mood('c67',(.030,.022,.012),2,14,'amb_burrow',.2); x,w=P(430,925); RT.root_ribs(z,'c67',1.8,3,3,.05); hung_lantern(z,x,w,1.72,'lantern_iron',7,seed=3,area='c67',below=False)
def a7(z):
    z.mood('a7',(.032,.022,.010),2,15,'amb_burrow',.2); cx,cz=z.c('a7'); dome_ribs(z,'a7',cx,cz,[-150,-90,-45,20,60,100,140],2); skirt(z,'a7',2)
    for i,(px,py,w) in enumerate(((353,945,1.5),(326,962,1.7),(328,996,1.6),(366,1012,1.5),(385,986,1.6))):
        x,y=P(px,py); wx,wz=cx-x,cz-y; against(z,FU.bookshelf_root(w,1.95,i+1,.32),cx+(x-cx)*.4,cz+(y-cz)*.4,yaw_to(x-cx,y-cz),col='box')
    for px,py,s in ((347,966,1),(364,1000,2)): x,y=P(px,py); ex,ey=P(386,940); z.put(FU.chair_wing('cloth_red_velvet' if s==1 else 'cloth_green',s),x,0,y,yaw_to(ex-x,ey-y),col='box')
    x,y=P(352,985); z.put(RT.root_table(2,.33,.60),x,0,y,30,col='cyl'); lantern(z,x+.05,.60,y-.05,'oil_lamp',16,area='a7')
    z.light(cx-1.3,2.0,cz-1.3,COLD,1.2,.3,'A',0,4,'seep',False)
def c78(z):
    z.mood('c78',(.028,.020,.012),2,14,'amb_burrow',.2); RT.root_ribs(z,'c78',2.0,4,3,.05)
    for px,py,s in ((339,1072,1),(382,1150,2)): x,w=P(px,py); hung_lantern(z,x,w,1.72,'lantern_iron',7,seed=10+s,area='c78')
def a8(z):
    z.mood('a8',(.040,.022,.010),2,14,'amb_burrow',.3); cx,cz=z.c('a8')
    x,w=P(460,1160); z.put(FU.table(1.35,.8,.75,'rough',5),x,0,w,4,col='box'); hung_lantern(z,x-.1,w,1.62,'lantern_brass',18,seed=5,area='a8',below=True)
    X,w=P(460,1180); against(z,KI.range_iron(1.55,.72,.86,2.5,1),X,w,0,col='box',hs=(.3,.8)); 
    z.light(X-.5,.45,P(460,1184)[1]-.05,HEARTH,34,.12,'F',.7,6,'hearth')
def c89(z):
    z.mood('c89',(.030,.014,.010),2,12,'amb_burrow',.2); RT.root_ribs(z,'c89',2.0,6,3,.05)
    x,w=P(548,1128); hung_lantern(z,x,w,1.72,'lantern_iron',6,seed=21,area='c89')
def a9(z):
    z.mood('a9',(.040,.008,.008),1.5,11,'amb_burrow',.25); cx,cz=z.c('a9'); dome_ribs(z,'a9',cx,cz,[-160,-110,-60,-10,30,150],4,.045); skirt(z,'a9',4,(.03,.05))
    x,w=P(445,1040); z.put(FU.bed_double(1.95,1.9,'faun',2,'cloth_patch'),x,0,w,17,col='box'); hung_lantern(z,cx+.7,cz+.8,1.7,'lantern_iron',9,seed=31,area='a9',col=RED,below=True)
