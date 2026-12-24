"""THE BURROW (areas 5-9 + passages c67 c78 c89): the sheep-fauns' home. Storybook-cosy, gone wrong.
Green moss glow in the mud tunnel -> amber lamp in the waiting room -> golden study -> hearth-orange kitchen -> dim passage -> red closet."""
from holelib import *
from holelib.world import *
import shapely
WARM=(1,.60,.27); HEARTH=(1,.42,.13); GREEN=(.42,1,.22); COLD=(.30,.55,.75); RED=(1,.40,.15); VIOLET=(.55,.28,1)
def build(z):
    global RT,FU,KI,BL,AR,PL,RK,KT,HM,BB
    from props import roots as RT, furniture as FU, kitchen as KI, books_light as BL, arch as AR, plants as PL, rocks as RK, _kit as KT, _home as HM, burrow_bits as BB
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
    c=np.asarray(c,float); n=np.array(n,float); n=n/np.linalg.norm(n); up=np.array(up,float); up=up-n*(up@n); up/=np.linalg.norm(up); s=np.cross(up,n)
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
            for t in g.integers(3,14,1): bag.add(RT.limb(mat,RT.wander(Q[t],s*g.choice([-1,1])*.8+N2[t]*.15+np.array([0,-.5,0]),g.uniform(.2,.6),6,.4,seed*7+j*9+i*3+int(t)),RT.taper(rr*.32,.004,6),4,cap=False))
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
class Top:
    """local frame of a piece of furniture: place things on it by local x (right) / z (front)"""
    def __init__(s,z,x,y,w,yaw,area): s.z,s.x,s.y,s.w,s.yaw,s.a=z,x,y,w,yaw,area; a=math.radians(yaw); s.c,s.s=math.cos(a),math.sin(a)
    def at(s,dx,dz): return s.x+dx*s.c+dz*s.s, s.w-dx*s.s+dz*s.c
    def prop(s,n,dx,dz,dy=0,yaw=0,**k): x,w=s.at(dx,dz); s.z.prop(n,x,s.y+dy,w,s.yaw+yaw,area=s.a,**k)
    def put(s,m,dx,dz,dy=0,yaw=0,**k): x,w=s.at(dx,dz); return s.z.put(m,x,s.y+dy,w,s.yaw+yaw,area=s.a,**k)
    def candle(s,kind,dx,dz,dy=0,p=3,**k): x,w=s.at(dx,dz); candle(s.z,x,s.y+dy,w,kind,p,s.yaw,area=s.a,**k)
    def fx(s,t,dx,dz,dy,*a,**k): x,w=s.at(dx,dz); s.z.fx(t,x,s.y+dy,w,*a,**k)
def wall_lantern(z,x,w,yaw,h=1.30,kind='lantern_iron',p=8,seed=0,area=None,**k):
    """lantern on a root that grows out of the wall and curls into a hook. h = lantern base"""
    top=prop_mesh(kind).bounds()[1][1]; H=h+top; X,_,Z,yy=wall(z,x,w,yaw,H+.05); n=np.array([math.sin(math.radians(yy)),0,math.cos(math.radians(yy))]); o=np.array([X,H,Z]); q=rnd(seed); s=np.array([n[2],0,-n[0]])*q.uniform(-.1,.1)
    z.put(RT.root([o-n*.10+[0,-.10,0]+s*2,o+n*.03+[0,.03,0]+s,o+n*.12+[0,.075,0],o+n*.20+[0,.045,0],o+n*.215+[0,-.012,0],o+n*.185+[0,-.022,0],o+n*.165+[0,.018,0]],.030,.009,seed,True,n=18),0,0,0,area=area)
    for i in range(2): z.put(RT.root([o-n*.05+[0,.02,0]+s,o+n*.02+s*3+[0,-.22-.1*i,0]+np.array([n[2],0,-n[0]])*.12*(1-2*i),o-n*.04+[0,-.5,0]+np.array([n[2],0,-n[0]])*.2*(1-2*i)],.024,.006,seed*5+i,False,n=9),0,0,0,area=area)
    L=o+n*.202; lantern(z,L[0],h,L[2],kind,p,yy+20,area=area,**k); return L
def frame(z,x,w,yaw,h,mat,ww=.28,hh=.35,style='gold',seed=0,roll=0,area=None): return onwall(z,FU.picture_frame(mat,ww,hh,style,seed),x,w,yaw,h,-.004,roll,area=area)
def pile(z,x,w,names,yaw=0,seed=0,y=0,area=None):
    """movable stack of books: each lies exactly on the last"""
    g=rnd(seed)
    for n in names: z.prop(n,x+g.normal(0,.010),y,w+g.normal(0,.010),yaw+g.normal(0,16)+90*(g.random()<.12),area=area); y+=prop_mesh(n).bounds()[1][1]+.002
    return y
def shell_y(x,w,a): return floor_y(x,w,area=a)
# =============================================================== shell dressing
def walls_dress(z,a):
    S={'a5':(34,.024,.075),'a6':(15,.024,.055),'c67':(10,.024,.06),'a7':(12,.024,.055),'c78':(18,.024,.06),'a8':(0,0,0),'c89':(18,.024,.065),'a9':(11,.02,.04)}[a]
    if S[0]: RT.roots_on_walls(z,a,S[0],3,(S[1],S[2]),length=(1.,3.6))
def portals(z):
    """root arches in every mouth between two spaces"""
    L=[((552,968),(566,940),1.90,'a5'),((478,909),(464,938),2.04,'a6'),((372,931),(400,951),2.04,'a7'),((325,1033),(357,1030),2.04,'a7'),((425,1150),(415,1184),2.04,'c78'),((498,1143),(502,1174),2.04,'c89'),((480,1067),(488,1022),2.02,'a9')]
    for i,(p,q,h,a) in enumerate(L):
        A_,B_=np.array(P(*p)),np.array(P(*q)); c=(A_+B_)/2; d=B_-A_; w=np.linalg.norm(d); w=min(w,1.75); z.put(RT.root_arch(w-.14,h-.06,.42,seed=20+i,n=4,r=.095),c[0],0,c[1],yaw_to(-d[1],d[0]),area=a)
# =============================================================== rooms
COATS=['cloth_tweed','cloth_green','cloth_mustard','cloth_red_velvet','cloth_purple_felt','cloth_blue','leather_old']
def nook(px,py,yaw,area='a5'):
    """-> f(t): centre x,w and half width of a side nook, t metres in from its mouth"""
    x,w=P(px,py); d=np.array([math.sin(math.radians(yaw)),0,math.cos(math.radians(yaw))]); s=np.array([d[2],0,-d[0]])
    def f(t,h=.8):
        o=np.array([x,h,w])+d*t; a=ray(o,s); b=ray(o,-s); A_,B_=min(a[2],1.),min(b[2],1.); c=o+s*(A_-B_)/2; return c[0],c[2],(A_+B_)/2
    f.d=d; f.s=s; f.yaw=yaw; return f
def a5(z):
    A='a5'; z.mood(A,(.014,.024,.018),1.5,13,'amb_burrow',.18)
    RT.root_ribs(z,A,2.1,2,4,.055); RT.moss_patches(z,A,24,1,True,(.16,.48),'wall|ceil'); RT.moss_patches(z,A,10,5,False,(.2,.5),'wall|floor')
    RT.cards_on_surface(z,A,'moss_hang_glow',12,(.2,.42),'ceil',2); RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),24,(.25,.6),'ceil',4); RT.cards_on_surface(z,A,'cobweb_corner',5,(.35,.6),'wall|ceil',9,flat=True,ymin=1.2)
    for px,py,h,p in ((577,1217,1.35,2.2),(608,1165,.9,2.4),(607,1100,1.5,2.6),(600,1038,1.3,1.6),(583,985,1.2,1.1)): x,w=P(px,py); z.light(x,h,w,GREEN,p,.25,'A',0,5,'moss',False)
    # mud: hoof prints walk home, puddles, half-sunk boards
    path=[(560,1236),(578,1215),(597,1180),(610,1140),(615,1100),(613,1060),(604,1022),(588,990),(570,964)]; Q=spline([P(*p) for p in path],60)
    for i,k in enumerate(range(3,58,6)): d=Q[min(k+1,59)]-Q[k-1]; fdecal(z,'decal_hoofprints',Q[k][0]+(.12 if i%2 else -.12),Q[k][1],.62,1.05,yaw_to(-d[0],-d[1]),6,A)
    for px,py,s in ((600,1175,1.1),(620,1085,1.2),(596,1000,1.),(575,1222,1.)): fdecal(z,'decal_mud',*P(px,py),s,s,px,6,A)
    for px,py,sx,sy in ((606,1158,.75,.5),(621,1108,.6,.8),(609,1046,.6,.45)): fdecal(z,'decal_puddle',*P(px,py),sx,sy,px*3,6,A,.012)
    g=rnd(7)
    for k in (15,16.6,18.3,20,21.7,34,35.6,37.4,39): 
        j=int(k); c=Q[j]+(Q[j+1]-Q[j])*(k-j); d=Q[j+1]-Q[j]; z.put(HM.board('wood_rough',g.uniform(.72,.95),.15,.032,HM.R(int(k*9)),.006,4,.008,.012),c[0]+g.normal(0,.04),shell_y(*c,A)-.004,c[1],yaw_to(d[0],d[1])+g.normal(0,8),rx=g.normal(0,1.5),rz=g.normal(0,1.5),area=A)
    RK.pebble_scatter(z,A,70,2,'cave_floor',(.015,.06))
    for px,py,k,s in ((604,1128,'glow',1),(629,1128,'glow',2),(594,1062,'flat',3),(575,1212,'glow',4),(566,968,'bell',5),(613,1183,'red',6)): x,w=P(px,py); z.put(PL.mushroom_cluster(s,k,7,.95,.16),x,None,w,s*50,area=A)
    # nook 1: the cosy cloaks (middle)
    N=nook(612,1002,109); L=[]
    for i,(t,side,m,l) in enumerate(((.42,1,'cloth_tweed',1.05),(.42,-1,'cloth_green',.98),(.80,1,'cloth_red_velvet',1.08),(.78,-1,'cloth_mustard',1.),(1.18,1,'cloth_purple_felt',.95),(1.16,-1,'leather_old',1.04))):
        x,w,hf=N(t,1.2); d=N.s*side; r=ray((x,1.22,w),d); q=r[0]-d*.015; z.put(FU.coat_hanging(m,i+1,l,True,False,.17),q[0],1.30+.03*math.sin(i*2),q[2],yaw_to(-d[0],-d[2])+(-1)**i*8,area=A); e=np.array([q[0],1.32+.03*math.sin(i*2),q[2]]); z.put(RT.root([e+d*.10+[0,.02,0],e+[0,.0,0],e-d*.07+[0,.012,0],e-d*.10+[0,.05,0]],.020,.008,i,False,n=8),0,0,0,area=A)
    x,w,hf=N(1.86,1.2); r=ray((N(1.3)[0],1.15,N(1.3)[1]),N.d); z.put(FU.coat_hanging('cloth_polka',9,.95,False,False,.20),r[0][0]-N.d[0]*.02,1.27,r[0][2]-N.d[2]*.02,N.yaw+180,area=A)
    x,w,_=N(1.38); lantern(z,x,shell_y(x,w,A),w,'lantern_iron',7,30,area=A,halo=.5)
    for i,(t,o,n,yw) in enumerate(((.55,.22,'bu_welly',-70),(.70,.24,'bu_welly',-62),(.95,.26,'bu_welly_small',-80),(1.05,.24,'bu_welly_small',-100),(.62,-.26,'bu_welly_lying',30),(1.02,-.28,'tr_boot',80),(1.22,-.27,'tr_boot',95))): x,w,_=N(t); z.prop(n,x+N.s[0]*o,None,w+N.s[2]*o,N.yaw+yw,area=A) if n in PROPS else None
    x,w,_=N(.95); z.put(FU.cloak_heap('cloth_blue',4,.5,.13),x,None,w,20,area=A)
    # nook 2: the portrait (north) with a little shrine of candles
    N=nook(601,966,99); x,w,_=N(.55); r=ray((x,1.05,w),N.d); e=r[0]; yy=N.yaw+180; z.put(FU.picture_frame('portrait_nook',.38,.475,'gold',3),e[0]-N.d[0]*.03,.80,e[2]-N.d[2]*.03,yy,rx=5,area=A); y0=.60
    z.put(HM.board('wood_dark',.52,.20,.030,HM.R(4),.006,5,.006),e[0]-N.d[0]*.11,y0,e[2]-N.d[2]*.11,yy,area=A); T=Top(z,e[0]-N.d[0]*.11,y0+.031,e[2]-N.d[2]*.11,yy,A)
    for s in (-1,1): a_=np.array([*T.at(s*.18,-.06)]); z.put(RT.root([(a_[0],y0-.30,a_[1]),(T.at(s*.19,.02)[0],y0-.16,T.at(s*.19,.02)[1]),(T.at(s*.18,.06)[0],y0-.005,T.at(s*.18,.06)[1])],.026,.014,s+4,True,n=9),0,0,0,area=A)
    T.candle('candle_stub',-.19,.035,0,2.6); T.candle('candle_red',.20,.02,0,2.6); T.candle('candle_stub',.10,.055,0,0,light=False); T.prop('bu_vase_wilted',-.07,-.01); T.prop('tr_coin',.02,.06); T.prop('tr_coin_silver',.045,.05); T.prop('crumpet',.0,.02,0)
    x,w,_=N(.75); z.put(FU.rug('rug_small',.66,.44,3),x,None,w,N.yaw,area=A)
    # nook 3: hat stand (south), twelve felt hats
    N=nook(622,1034,111); x,w,hf=N(.98); H=1.22; z.put(FU.hat_stand(2,H),x,0,w,15,area=A); z.solid(x,0,w,.1,1.2,.1,0,'wood')
    for i,(hx,hy,hz,an,t) in enumerate(FU.hat_hooks(H)): a=math.radians(15); X=x+(hx*math.cos(a)+hz*math.sin(a))*1.04; Z=w+(-hx*math.sin(a)+hz*math.cos(a))*1.04; z.prop(BB.HATS[(i*5+i//4)%6],X,hy-.035-.045*(t>0),Z,an*1.7+i*47,rx=(8,-10,14,-6)[i%4],rz=(-9,12,6,-12)[i%4],area=A,sc=(.92,1,.86)[i%3])
    x,w,_=N(1.52); candle(z,x,shell_y(x,w,A),w,'candle_stub',2.6,area=A); x,w,_=N(.35); z.put(PL.mushroom_cluster(8,'glow',5,.8,.12),x+N.s[0]*.35,None,w+N.s[2]*.35,area=A)
    z.light(*[N(.5)[0],1.45,N(.5)[1]],GREEN,1.0,.2,'A',0,4,'moss',False)
    # by the way out: boot scraper, brolly, pail
    x,w=P(571,985); z.prop('pail_water',x-.02,None,w+.05,40,area=A); z.prop('bu_umbrella',*[P(577,1003)[0],None,P(577,1003)[1]],20,area=A)
    for px,py in ((594,1185),(616,1125),(611,1075),(603,1012)): x,w=P(px,py); z.fx('motes',x,1.0,w,(1.2,1.5,2.2),(.5,1,.35),.7)
    for px,py in ((606,1158),(609,1046)): x,w=P(px,py); z.fx('drip',x,z.ceil(x,w)-.03,w,(.1,.1,.1),(1,1,1),.8)
    x,w=P(607,1110); z.sound('moss_hum',x,1.4,w,.5,2.); x,w=P(590,1010); z.sound('root_creak',x,1.5,w,.6,2.)
def az(x,w,yaw,d=1.): return x+math.sin(math.radians(yaw))*d,w+math.cos(math.radians(yaw))*d
def a6(z):
    A='a6'; z.mood(A,(.030,.022,.012),2,14,'amb_burrow',.25); cx,cz=z.c(A)
    dome_ribs(z,A,cx,cz,[-140,-76,-30,31,99,136,180],1); skirt(z,A,1); RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),16,(.18,.42),'ceil',4,clear=1.9); z.put(RT.root_hang(.45,3,7),cx+.1,z.ceil(cx,cz),cz,area=A)
    RT.moss_patches(z,A,7,2,False,(.12,.3),'wall|ceil',ymax=2.2); RT.cards_on_surface(z,A,'cobweb_corner',4,(.3,.5),'ceil|wall',5,flat=True,ymin=1.5)
    fdecal(z,'decal_water_stain',cx-1.2,cz-1.0,.9,.7,40,3); z.put(FU.rug('rug_circle',2.3,2.3,1,flat=True),*P(515,934)[:1],0,P(515,934)[1],20,area=A)
    # the reception table
    tx,tz=P(515,934); z.put(FU.table(1.25,.70,.74,'fancy',3),tx,0,tz,63,col='box'); T=Top(z,tx,.741,tz,63,A)
    lantern(z,*[T.at(-.42,-.10)[0],.741,T.at(-.42,-.10)[1]],'oil_lamp',13,area=A,halo=.6); z.put(BB.table_runner(1.25,.34,.16,'cloth_mustard',2),tx,.741,tz,63,area=A)
    T.put(BL.plaque_brass('sign_ring',.21),.13,.235,.007,0,rx=-24); x,w=T.at(.13,.27); z.trigger('sign',p=[x,.82,w],r=.18,text='PLEASE RING'); T.prop('bell_tin',.13,.09,.006); x,w=T.at(.13,.09); z.trigger('bell',p=[x,.80,w],r=.16)
    T.prop('bu_vase_wilted',.46,-.10,.006); T.prop('book_open',-.10,-.02,.006,-6); T.prop('inkpot',.10,-.13,.006); T.prop('quill',.02,.17,.006,24); T.prop('saucer',-.33,.17,.006); T.prop('teacup',-.33,.17,.014,200); T.prop('crumpet',-.20,.24,.004); T.prop('playing_card',.36,.19,.006,30); T.prop('playing_card_b',.42,.16,.007,-14); T.fx('steam',-.33,.17,.07,(.03,.22,.03),(1,.95,.85),.4)
    x,w=P(490,933); z.prop('bu_stool',x,None,w,20,area=A)
    # south wall: bench with cushions, old magazines, prints
    x,w=az(cx,cz,0,1.0); m,bx,bz,yw=against(z,FU.bench(1.35,.36,.44,3,'wood_dark'),x,w,0,.10,col='box'); B=Top(z,bx,.44,bz,yw,A); B.prop('bu_cushion',-.38,-.02,0,8); B.prop('bu_cushion',.40,.0,0,-14)
    for i,n in enumerate(('book_d','book_b','book_f')): B.prop(n,.02+.012*i,.01,(.0,.026,.062)[i],20*i-14)
    B.prop('bu_yarn_red',-.05,.13,0); pile(z,*B.at(-.42,.34),['book_f','book_b','book_d'],yw+10,4,area=A); B.prop('mug',.56,.05,0,120)
    for d,h,mt,ww,hh,st,s,rl in ((-13,.98,'portrait_2',.26,.325,'gold',1,3),(1,1.02,'map_forest',.44,.33,'wood',2,-2),(15,.96,'portrait_5',.24,.30,'gold',3,-4)): frame(z,cx,cz,d,h,mt,ww,hh,st,s,rl,A)
    # north wall: three chairs that do not match, one guest never came back for his hat
    for d,mk,s in ((-164,lambda:FU.chair_plain(2,1.,'wood_dark'),1),(-184,lambda:FU.chair_fancy(.92,3,'wood_fancy','cloth_green',False),2)): x,w=az(cx,cz,d,1.0); against(z,opt(mk) or FU.chair_plain(4),x,w,d,.10,col='box')
    x,w=az(cx,cz,-163,1.72); z.prop('bu_hat_purple_a',x,.47,w,70,area=A); x,w=az(cx,cz,-184,1.68); z.prop('book_e',x,.50,w,30,area=A)
    x,w=az(cx,cz,-204,1.0); m,qx,qz,yw=against(z,RT.root_table(5,.24,.52),x,w,-204,.05,col='cyl'); T=Top(z,qx,.525,qz,yw,A); T.candle('candle_tall',.05,.0,0,4.5); T.prop('saucer',-.11,.06); T.prop('crumpet',-.11,.06,.01); T.prop('egg_cup',.0,.14)
    for d,h,mt,ww,hh,st,s,rl in ((-172,1.17,'portrait_1',.30,.375,'gold',5,2),(-196,1.05,'portrait_7',.22,.275,'wood',6,-5)): frame(z,cx,cz,d,h,mt,ww,hh,st,s,rl,A)
    x,w=az(cx,cz,118,1.0); m,qx,qz,yw=against(z,BB.clock_long(1.72,2),x,w,118,.06,col='box'); z.trigger('sign',p=[qx-.1,1.45,qz],r=.25,text='It has stopped at teatime.')
    # south-east + west corners
    x,w=az(cx,cz,42,1.0); m,qx,qz,_=against(z,BB.umbrella_stand(3,3),x,w,42,.02,col='cyl'); x,w=az(cx,cz,-52,1.0); m,qx,qz,_=against(z,BB.plant_pot(3,.6),x,w,-52,-.12); z.solid(qx,0,qz,.26,.2,.26); x,w=az(cx,cz,28,1.75); z.put(BB.footstool('cloth_red_velvet',1),x,0,w,10,area=A)
    onwall(z,FU.hooks_rail(.55,4,2),cx,cz,36,1.32,area=A); X,_,Z,yw=wall(z,cx,cz,36,1.3,.05); R_=Top(z,X,1.36,Z,yw,A); R_.put(FU.coat_hanging('cloth_tweed',12,.85,False,False,.15),-.14,.01); R_.prop('bu_hat_red_b',.17,.05,-.05,40,rx=70)
    x,w=P(549,948); z.put(BB.doormat(.74,.46,1),x,0,w,63,area=A); z.prop('bu_welly',x-.10,None,w-.62,200,area=A); z.prop('bu_welly',x+.03,None,w-.68,170,area=A)
    for px,py,yw in ((540,945,-70),(522,951,-80),(505,950,-95),(486,937,-110)): fdecal(z,'decal_hoofprints',*P(px,py),.5,.85,yw+180,3)
    fdecal(z,'decal_mud',*P(552,953),.9,.7,63,3); z.light(cx-1.3,1.9,cz+1.1,COLD,1.0,.3,'A',0,4,'seep',False); z.fx('dust',cx,1.2,cz,(3,2,3),(1,.8,.5),1.); z.sound('candle_flutter',tx,.9,tz,.4,1.); 
    x,w=az(cx,cz,-60,1.8); z.put(PL.mushroom_cluster(12,'bell',6,.7,.12),x,0,w,area=A)
def c67(z):
    A='c67'; z.mood(A,(.030,.022,.012),2,14,'amb_burrow',.2); RT.root_ribs(z,A,1.8,3,3,.05); x,w=P(432,926); wall_lantern(z,x,w,180,1.30,'lantern_brass',6.5,3,A)
    runner(z,[(468,923),(445,925),(418,931),(396,939)],.72,seed=1,area=A); frame(z,*P(452,925),180,1.05,'portrait_3',.22,.275,'gold',1,-4,A); frame(z,*P(414,928),180,1.02,'portrait_6',.20,.25,'wood',2,5,A); frame(z,*P(440,925),0,1.0,'portrait_4',.24,.30,'gold',3,3,A)
    onwall(z,FU.hooks_rail(.5,4,5),*P(422,928),0,1.28,area=A); X,_,Z,yw=wall(z,*P(422,928),0,1.27,.05); R_=Top(z,X,1.32,Z,yw,A); R_.put(FU.coat_hanging('cloth_polka',5,.95,False,False,.14),-.10,.01); R_.put(BB.garlic_string(.5,3),.16,.02,-.02)
    RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),9,(.2,.4),'ceil',4); RT.moss_patches(z,A,5,2,False,(.12,.3),'wall|floor|ceil'); x,w=P(446,934); z.put(PL.mushroom_cluster(3,'flat',6,.8,.13),x,None,w,area=A); scat(z,A,['book_d','parchment','jigsaw_piece'],4,3)
def a7(z):
    A='a7'; z.mood(A,(.034,.023,.010),2,15,'amb_burrow',.2); cx,cz=z.c(A); dome_ribs(z,A,cx,cz,[-150,-89,-39,53,106],2); skirt(z,A,2,(.04,.06)); RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),16,(.18,.4),'ceil',4,clear=1.95); RT.moss_patches(z,A,8,2,True,(.08,.2),'ceil',hang=False)
    SH=[]
    for i,(d,w,h) in enumerate(((184,1.40,1.95),(-120,1.55,2.0),(-62,1.45,1.90),(31,1.15,1.92),(79,1.45,1.98))): x,y=az(cx,cz,d,.9); m,qx,qz,yw=against(z,FU.bookshelf_root(w,h,i+1,.32),x,y,d,.05,hs=(.3,1.0),col='box'); SH.append(Top(z,qx,0,qz,yw,A))
    x1,z1=P(343,958); x2,z2=P(348,992); ex,ez=P(384,940)
    z.put(FU.chair_wing('cloth_red_velvet',1),x1,0,z1,yaw_to(ex-x1,ez-z1),col='box'); C1=Top(z,x1,0,z1,yaw_to(ex-x1,ez-z1),A); z.put(FU.chair_wing('cloth_green',2),x2,0,z2,yaw_to(ex-x2,ez-z2),col='box'); C2=Top(z,x2,0,z2,yaw_to(ex-x2,ez-z2),A)
    for C in (C1,C2): x,w=C.at(.02,-.35); fdecal(z,'decal_scratches',x,w,.9,.9,C.yaw,3)
    C1.prop('bu_cushion',.02,.08,.50,12,rx=0); C2.prop('book_open',.0,.12,.505,170); C2.prop('bu_hat_red_a',-.02,-.18,.98,0,rx=-14)
    # table between them: the lamp, the tea that is still warm
    tx,tz=P(337,976); z.put(RT.root_table(2,.31,.58),tx,0,tz,30,col='cyl'); T=Top(z,tx,.585,tz,C1.yaw,A); lantern(z,*[T.at(-.08,-.10)[0],.585,T.at(-.08,-.10)[1]],'oil_lamp',15,area=A,halo=.7); T.prop('saucer',.10,.10); T.prop('teacup',.10,.10,.008,40); T.fx('steam',.10,.10,.06,(.03,.25,.03),(1,.95,.85),.5); T.prop('crumpet',-.06,.16); T.prop('spoon',.18,.02,0,30); T.prop('monkey_brass',.13,-.11,0,-20)
    # rugs, papers, toys: somebody grown-up plays here
    x,w=P(366,972); z.put(FU.rug('rug_circle',1.7,1.7,4,curl=False),x,0,w,30,area=A); R=Top(z,x,.012,w,30,A); R.prop('toy_blocks',.15,-.2,.01,20); R.prop('bu_toy_sheep',-.35,.15,.01,130); R.prop('dice_big',.42,.22,.01,33); R.prop('bu_ball',-.1,.5,.01); R.put(BL.board_game_set(3,.42),.12,.28,.012,24); R.prop('music_box',-.42,-.30,.01,-30); R.prop('chess_knight_white',.55,-.25,.0,70); R.prop('chess_king_black',.62,-.08,.03,10,rx=86); R.prop('chess_rook_white',-.62,-.05,0,0)
    x,w=C2.at(.62,.12); z.put(BB.knitting_basket(1),x,0,w,C2.yaw+20,area=A); z.solid(x,0,w,.3,.13,.26); x,w=C1.at(-.10,.80); z.put(BB.footstool('cloth_mustard',2),x,0,w,20,area=A,col='cyl'); z.prop('violin_small',x,.292,w,60,area=A); x2_,w2=x+.36,w+.12; fdecal(z,'music_sheet',x2_,w2,.21,.28,50,2); fdecal(z,'music_sheet',x2_+.18,w2+.20,.21,.28,-20,2)
    # stacks of books at the feet of the shelves; a candle on one of them, of course
    for (px,py,n,s) in ((328,942,7,1),(394,958,8,2),(383,1004,6,3),(322,1010,7,4)): x,w=P(px,py); m=BL.book_pile(n,s*3); z.put(m,x,0,w,s*70,area=A,col='box'); h=m.bounds()[1][1]; (candle(z,x,h,w,'candle_stub',4,area=A) if s in (1,3) else z.prop('globe_small',x,h,w,30,area=A) if s==2 else z.prop('hourglass',x,h,w,area=A))
    B=['book_a','book_b','book_c','book_d','book_e','book_f']
    for px,py,n,s in ((336,1012,4,1),(392,945,3,2),(330,950,3,3),(372,1005,5,4),(309,978,4,5)): g=rnd(s); pile(z,*P(px,py),sorted([B[k] for k in g.integers(0,6,n)],key=lambda b:-prop_mesh(b).bounds()[1][0]),g.uniform(0,360),s,0,A)
    scat(z,A,B+['book_open'],10,5,avoid=[(x1,z1,.62),(x2,z2,.62),(tx,tz,.45)],margin=.55,near=False,mind=.35)
    g=rnd(12); k=0
    for (x,y,w,a) in z.scatter(A,30,.35,9,[(x1,z1,.55),(x2,z2,.55),(tx,tz,.4)],.2): 
        if k%5<2: z.prop(('parchment','scroll')[k%5],x,None,w,a,area=A)
        else: fdecal(z,('parchment_1','parchment_2','parchment_3')[k%3],x,w,.20,.27,a,2,A)
        k+=1
    x,w=SH[0].at(.30,.62); z.put(BB.ladder(1.75,.34,2),x,0,w,SH[0].yaw,rx=-15,area=A); T=SH[3]; T.prop('jigsaw_box',.12,.40,0,25)
    # books caught in mid-flight on threads
    for i,(d,r,h) in enumerate(((60,.55,2.02),(170,.8,1.98),(-60,.9,1.95),(-140,.45,2.08),(10,1.1,1.93))): x,w=az(cx,cz,d,r); c=z.ceil(x,w); z.put(prop_mesh('book_open').rot(12*(-1)**i,0,8-5*i),x,h,w,d*1.7,area=A); z.put(KT.tube('rope',[(x,h+.04,w),(x+.01,(h+c)/2,w),(x,c+.02,w)],.0016,3),0,0,0,area=A)
    for d,h,mt,ww,hh,st,s,rl in ((108,1.0,'portrait_8',.24,.30,'gold',5,4),(-38,.98,'portrait_1',.20,.25,'wood',6,-6)): frame(z,cx,cz,d,h,mt,ww,hh,st,s,rl,A)
    z.light(cx+1.3,2.0,cz-.3,(.45,.40,1),1.0,.3,'A',0,4,'gloom',False); z.fx('dust',cx,1.3,cz,(3.4,2,3.4),(1,.8,.45),1.2); z.fx('motes',tx,1.2,tz,(1.2,1,1.2),(1,.7,.35),.5); z.sound('candle_flutter',tx,.9,tz,.4,1.2); z.sound('stone_murmur',cx,1.4,cz,.12,1.); z.sound('root_creak',cx-1.5,1.6,cz,.5,1.5)
def c78(z):
    A='c78'; z.mood(A,(.028,.020,.012),2,14,'amb_burrow',.2); RT.root_ribs(z,A,2.0,4,3,.05)
    wall_lantern(z,*P(341,1068),90,1.30,'lantern_iron',7,4,A); wall_lantern(z,*P(378,1149),-40,1.30,'lantern_iron',7.5,6,A)
    runner(z,[(341,1040),(340,1055),(342,1075),(346,1095)],.74,seed=2,area=A); runner(z,[(352,1112),(362,1129),(376,1146),(392,1159)],.74,seed=5,area=A)
    frame(z,*P(340,1050),-90,1.02,'portrait_5',.22,.275,'gold',1,4,A); frame(z,*P(341,1062),-90,.95,'portrait_2',.20,.25,'wood',2,-3,A); frame(z,*P(345,1090),-80,1.03,'portrait_7',.24,.30,'gold',3,-6,A); frame(z,*P(352,1112),60,1.0,'portrait_4',.22,.275,'gold',4,5,A); frame(z,*P(366,1134),130,1.0,'map_forest',.36,.27,'bark',5,2,A)
    X,_,Z,yw=wall(z,*P(343,1080),-90,1.27,.05); onwall(z,FU.hooks_rail(.7,5,7),*P(343,1080),-90,1.28,area=A); R_=Top(z,X,1.32,Z,yw,A); R_.put(FU.coat_hanging('cloth_polka',3,1.0,False,False,.15),-.20,.01); R_.put(FU.coat_hanging('cloth_black_lace',6,1.02,False,False,.15),.06,.01); R_.prop('bu_hat_red_c',.28,.05,-.05,20,rx=70)
    # larder end: sacks, baskets, mushrooms, milk pail
    for px,py,n,yw in ((396,1144,'sack_flour',20),(388,1138,'sack_flour',80),(403,1175,'basket_bread',60),(379,1165,'bucket_wood',0),(408,1177,'jar_raisins',0),(333,1048,'bu_welly',60),(332,1054,'bu_welly',70)): x,w=P(px,py); z.prop(n,x,None,w,yw,area=A)
    RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),18,(.2,.45),'ceil',4); RT.moss_patches(z,A,10,2,False,(.12,.35),'wall|floor|ceil'); RT.moss_patches(z,A,4,6,True,(.08,.2),'wall|ceil')
    for px,py,k,s in ((332,1100,'red',1),(357,1144,'flat',2),(353,1066,'bell',3)): x,w=P(px,py); z.put(PL.mushroom_cluster(s+4,k,7,.85,.14),x,None,w,area=A)
    onwall(z,HM.board('wood_dark',.42,.15,.028,HM.R(3),.005,4,.006).rot(0,0,0).move(0,0,.07),*P(350,1105),-70,.92,area=A); X,_,Z,yw=wall(z,*P(350,1105),-70,.93,.07); T=Top(z,X,.948,Z,yw,A); T.candle('candlestick_brass',.10,.0,0,3.5); T.prop('teacup',-.08,.01); T.prop('egg_cup',-.16,-.01)
    x,w=P(343,1085); z.fx('dust',x,1.2,w,(1,1.4,4),(1,.8,.5),.6); x,w=P(385,1155); z.fx('dust',x,1.2,w,(2,1.4,1.5),(1,.8,.5),.5); scat(z,A,['parchment','book_d','rock_small_b','mushroom_a'],5,3)
def a8(z):
    A='a8'; z.mood(A,(.042,.022,.009),2,14,'amb_burrow',.3); cx,cz=z.c(A)
    RT.roots_on_walls(z,A,20,6,(.02,.055),'ceil',(1.,3.)); RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),24,(.16,.42),'ceil',4,clear=1.95); 
    # table laid for four (the fauns are three)
    tx,tz=P(461,1160); z.put(FU.table(1.35,.8,.75,'rough',5),tx,0,tz,4,col='box'); T=Top(z,tx,.751,tz,4,A); z.put(BB.table_runner(1.35,.40,.20,'cloth_polka',5),tx,.751,tz,4,area=A)
    hung_lantern(z,tx-.05,tz,1.50,'lantern_brass',13,seed=5,area=A,below=True,halo=.7)
    for i,(dx,dz,yw) in enumerate(((-.40,.25,0),(.36,.25,0),(-.36,-.26,180),(.38,-.25,180))): s=1 if dz>0 else -1; T.prop('plate' if i!=1 else 'plate_dirty',dx,dz,0,yw); T.prop('saucer',dx+.19*s,dz-.05*s,0); T.prop('teacup',dx+.19*s,dz-.05*s,.008,yw+30*i); T.prop('spoon',dx+.27*s,dz+.02*s,0,yw); T.prop('knife_kitchen' if i<3 else 'cleaver',dx-.17*s,dz,0,yw); T.fx('steam',dx+.19*s,dz-.05*s,.06,(.03,.2,.03),(1,.95,.85),.35)
    T.prop('crumpet',-.40,.25,.012); T.prop('crumpet',-.37,.27,.036,40); T.prop('crumpet',.38,-.25,.012); T.prop('teapot',.02,.02,.006,30); T.fx('steam',.15,-.03,.16,(.04,.3,.04),(1,.95,.85),.7); T.prop('butter_dish',-.17,-.05,.006,10); T.prop('salt_cellar',.18,.13,.006); T.prop('jar_raisins',-.17,.13,.006); T.prop('bread_mushroom',.20,-.13,.006,50); T.candle('candle_stub',-.02,-.14,.006,1.6); 
    for px,py,s in ((484,1151,1),(485,1170,2),(437,1172,3)): x,w=P(px,py); z.prop('bu_stool',x,None,w,s*40,area=A)
    # the range
    x,w=P(460,1180); m,rx,rz,ry=against(z,KI.range_iron(1.55,.72,.86,2.5,1),x,w,0,.03,hs=(.3,.8),col='box'); R=Top(z,rx,.872,rz,ry,A)
    fx,fw=R.at(-.545,.40); z.light(*[R.at(-.52,.56)[0],.40,R.at(-.52,.56)[1]],HEARTH,26,.12,'F',.8,6,'hearth'); z.fx('fire',fx,.33,fw,(.26,.15,.06),(1,.8,.6),.6); z.fx('embers',*[R.at(-.52,.44)[0],.36,R.at(-.52,.44)[1]],(.25,.8,.1),(1,1,1),.5)
    R.prop('kettle',-.12,.12,0,200); R.fx('steam',-.02,.12,.24,(.05,.5,.05),(.62,.60,.56),.45); R.prop('pot_big',.27,.10,0,20); R.prop('frying_pan',-.48,.10,0,-70); R.prop('crumpet',-.50,.09,.012); R.prop('crumpet',-.44,.13,.012); R.prop('crumpet',-.47,.05,.03); R.prop('pot_small',.56,.10,0,-40); R.prop('ladle',.40,.27,0,80)
    for i,(n,dx) in enumerate((('jar_herbs',-.62),('jar_mushroom',-.46),('salt_cellar',-.32),('bottle_flask',-.20),('jar_teeth',-.05),('egg_cup',.09),('jar_sweets',.22))): R.prop(n,dx,-.21,.323,i*50)
    R.put(BB.cloth_over(.34,.40,'cloth_polka',3),.10,.415,-.055); R.put(BB.cloth_over(.26,.34,'cloth_linen',5),.48,.415,-.055); wdecal(z,'decal_soot',rx,rz-1.2,0,1.55,1.5,1.1,6); fdecal(z,'decal_soot',*R.at(-.5,.62),.8,.6,10,3); fdecal(z,'decal_flour',tx+.55,tz+.65,.7,.7,40,3)
    x,w=R.at(-.98,.05); z.prop('bucket_wood',x,None,w,20,area=A); 
    for i in range(6): z.put(RT.limb('bark_oak',[(-.17,0,0),(0,.004,0),(.17,0,0)],[.045,.048,.044],7,i),*R.at(1.02+.0*i,.02+(i%3)*.10)[:1],.05+.085*(i//3),R.at(1.02,.02+(i%3)*.10+.05*(i//3))[1],ry+4*i,area=A)
    # cupboards on the north wall
    m,qx,qz,yw=against(z,FU.cupboard(1.02,1.72,.42,3,True),-27.25,20.0,180,.03,col='box'); C=Top(z,qx,0,qz,yw,A)
    m,qx,qz,yw=against(z,FU.cupboard(.80,1.12,.42,8,False),-26.28,20.0,180,.03,col='box'); C=Top(z,qx,1.115,qz,yw,A)
    C.put(prop_mesh('book_open'),-.16,.05,0,8); C.prop('jar_herbs',.12,-.06); C.prop('jar_mushroom',.24,-.04); C.prop('cleaver',.20,.10,0,70); C.candle('candle_red',.33,.08,0,3)
    # knives, more than a tea kitchen needs
    onwall(z,BB.knife_board(.62,8,2),cx,cz,146,1.22,.0,area=A); onwall(z,BB.knife_board(.42,5,5),cx,cz,122,1.18,.0,area=A)
    # north-west: jars, spice rack, horns
    onwall(z,FU.shelf_wall(.85,2,3,'wood_dark',.30,.19),cx,cz,-128,.72,.0,area=A); X,_,Z,yw=wall(z,cx,cz,-128,1.0,.10); S_=Top(z,X,.92,Z,yw,A); S_.put(KI.jar_shelf_fill(.78,3,.22,.14),0,.0,.002); S_.put(KI.jar_shelf_fill(.78,8,.20,.14),0,.0,.302); x,w=S_.at(-.1,.18); z.put(BB.horn_basket(2),x,0,w,30,area=A,col='cyl'); z.prop('sack_flour',*[S_.at(.30,.16)[0],None,S_.at(.30,.16)[1]],15,area=A)
    # south-west: sink, washing up, the drain
    m,qx,qz,yw=against(z,KI.sink_stone(.85,.50,.80,2),*az(cx,cz,-49,.8),-49,.06,hs=(.3,.7),col='box'); S_=Top(z,qx,.80,qz,yw,A); S_.put(KI.dish_stack(7,3),.33,.12); S_.put(KI.dish_stack(5,6),-.35,.08); S_.fx('drip',0,.10,.36,(.01,.01,.01),(1,1,1),1.2); S_.prop('mug',.36,-.12)
    x,w=S_.at(.05,.75); z.put(AR.iron_grate(.34,.34,3).rot(-90,0,0),x,.012,w+.15,yw,area=A); fdecal(z,'decal_blood_old',x,w,.95,.95,30,3,off=.004); fdecal(z,'decal_water_stain',x+.1,w-.1,1.2,1.0,80,3); z.prop('pail_water',*[S_.at(-.62,.25)[0],None,S_.at(-.62,.25)[1]],30,area=A)
    for i,(dx,dz) in enumerate(((-.12,.62),(.20,.66))): x,w=S_.at(dx,dz); c=z.ceil(x,w); z.put(BB.meat_hook(c-1.95+.05,i),x,c,w,40+90*i,area=A)
    # herbs, garlic and pans hang from the roots
    for i,(d,r,L) in enumerate(((172,1.35,.40),(196,1.25,.44),(150,1.25,.38),(-140,1.2,.42),(-112,1.3,.36),(118,1.35,.42),(38,1.35,.40),(100,1.45,.34),(-20,1.7,.38),(20,1.7,.42))): x,w=az(cx,cz,d,r); c=z.ceil(x,w); z.put(BB.herb_bundle(i,min(L,c-1.55),i),x,c+.02,w,i*50,area=A)
    for d,r in ((205,1.5),(132,1.55)): x,w=az(cx,cz,d,r); z.put(BB.garlic_string(.42,int(r*10)),x,z.ceil(x,w),w,area=A)
    for i,(n,dx) in enumerate((('frying_pan',-.55),('pot_small',-.30),('colander',-.02),('frying_pan',.24),('pot_small',.50))):
        x,w=R.at(dx,.0); c=z.ceil(x,w); pm=prop_mesh(n); q=pm.rot(0,0,90) if n!='colander' else pm.rot(0,0,80); lo,hi=q.bounds(); y=1.93; z.put(q.move(-(lo[0]+hi[0])/2,-hi[1],-(lo[2]+hi[2])/2),x,y,w,ry+(-1)**i*18+90,area=A); z.put(RT.limb('iron_cast',[(x,c+.02,w),(x+.004,(c+y)/2,w),(x,y+.02,w),(x+.012,y-.012,w)],.0045,4),0,0,0,area=A)
    z.put(BB.bunting((-28.25,1.98,20.35),(-25.35,2.0,19.95),11,.12,3),0,0,0,area=A)
    for d,n in ((60,'sack_flour'),(52,'basket_bread'),(68,'bowl_wood')): x,w=az(cx,cz,d,(1.55,1.5,1.35)[d%3]); z.prop(n,x,None,w,d,area=A)
    scat(z,A,['mushroom_a','mushroom_b','spoon','crumpet','fruit_black_small'],9,4,margin=.3); z.light(cx-1.2,2.05,cz-1.0,(.45,.35,1),1.1,.3,'A',0,4,'gloom',False)
    z.sound('fire_crackle',fx,.4,fw,.8,1.5); z.sound('kettle_simmer',R.at(-.12,.1)[0],1.0,R.at(-.12,.1)[1],.8,1.4); z.fx('dust',cx,1.4,cz,(3,1.6,3),(1,.7,.4),1.)
def c89(z):
    A='c89'; z.mood(A,(.030,.014,.010),2,12,'amb_burrow',.2); RT.root_ribs(z,A,1.7,6,4,.055)
    wall_lantern(z,*P(533,1138),30,1.30,'lantern_iron',6,9,A); runner(z,[(505,1157),(520,1150),(535,1138),(545,1122)],.72,seed=7,area=A)
    frame(z,*P(550,1108),90,1.02,'portrait_6',.24,.30,'gold',1,-13,A); frame(z,*P(549,1090),90,.96,'portrait_8',.26,.325,'gold',2,6,A); x,w=P(536,1084); z.put(FU.picture_frame('portrait_3',.24,.30,'gold',4),x,None,w+.05,-70,rx=-64,area=A)
    for px,py,sy,yw in ((551,1100,1.5,8),(545,1072,1.4,40),(525,1053,1.4,70),(500,1046,1.4,85)): fdecal(z,'decal_blood_drag',*P(px,py),.5,sy,yw,7,A)
    x,w=P(537,1060); candle(z,x,shell_y(x,w,A)+0,w-.0,'candle_red',2.4,col=(1,.42,.18),area=A); x,w=P(504,1040); candle(z,x,shell_y(x,w,A),w,'candle_red',2.0,col=(1,.38,.15),area=A); x,w=P(507,1041); candle(z,x,shell_y(x,w,A),w,'candle_stub',0,light=False,area=A)
    for px,py,n,yw in ((556,1080,'bu_welly_small',70),(541,1050,'bu_rope',0),(512,1060,'tr_skull',200),(531,1125,'tr_bone_b',30),(558,1112,'bucket_wood',0),(515,1140,'mushroom_b',0),(508,1064,'tr_bone_a',80)): x,w=P(px,py); z.prop(n,x,None,w,yw,area=A) if n in PROPS else None
    X,_,Z,yw=wall(z,*P(553,1096),-90,1.27,.05); onwall(z,FU.hooks_rail(.6,4,9),*P(553,1096),-90,1.28,area=A); R_=Top(z,X,1.32,Z,yw,A); R_.put(FU.coat_hanging('leather_old',3,.95,False,False,.14),-.15,.01); R_.put(BB.meat_hook(.18,3),.10,.05); R_.put(BB.meat_hook(.26,4),.22,.05)
    onwall(z,BB.wreath_bones(.20,2),*P(518,1050),180,1.25,.0,area=A)
    RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),26,(.25,.55),'ceil',4); RT.moss_patches(z,A,9,2,False,(.12,.35),'wall|floor|ceil'); RT.cards_on_surface(z,A,'cobweb_corner',6,(.35,.6),'wall|ceil',9,flat=True,ymin=1.2)
    x,w=P(530,1070); z.light(x,1.7,w,COLD,.7,.3,'A',0,4,'seep',False); z.fx('dust',x,1.2,w,(1.5,1.4,2),(1,.5,.35),.6); z.sound('root_creak',x,1.5,w,.7,1.8)
def a9(z):
    A='a9'; z.mood(A,(.036,.007,.007),1.5,11,'amb_burrow',.25); cx,cz=z.c(A); dome_ribs(z,A,cx,cz,[-146,-105,-65,-18,22,125],4,.045); skirt(z,A,4,(.03,.05)); RT.cards_on_surface(z,A,list(RT.ROOT_CARDS),24,(.2,.5),'ceil',4,clear=1.9)
    bx,bz=-27.55,14.98; z.put(FU.bed_double(1.9,1.88,'faun',2,'cloth_patch'),bx,0,bz,17,area=A); z.solid(bx,0,bz,2.0,.52,2.0,17,'cloth'); B=Top(z,bx,.60,bz,17,A); B.prop('bu_toy_sheep',.15,-.62,.10,20); B.prop('bu_yarn_wool',-.45,.45,.06)
    # ossuary band pressed into the earth, neat as wallpaper
    g=rnd(3); bag=RT.Bag()
    for d in np.arange(-232,42,9.2):
        r=ray((cx,1.0,cz),(math.sin(math.radians(d)),0,math.cos(math.radians(d))))
        if r is None or r[2]>3 or area_at(r[0][0],r[0][2])!=A or -262<d<-240: continue
        i=int(round(d/9.2)); n=r[1]; yy=yaw_to(n[0],n[2]); p=r[0]
        if i%2: bag.add(KT.skull_lo(i%4,190,True,i%3==0).rot(0,0,g.normal(0,6)).rot(0,yy,0).move(p[0]-n[0]*.012,1.03+g.normal(0,.012),p[2]-n[2]*.012))
        else:
            for s in (-1,1): bag.add(KT.bone_long(.30,.0135,i*2+s,'bone_old' if i%4 else 'bone').rot(0,0,s*g.uniform(38,50)).rot(0,yy,0).move(p[0]+n[0]*(.008+.012*(s>0)),1.03,p[2]+n[2]*(.008+.012*(s>0))))
        for h in ((.80,1.23)[i%2],): bag.add(KT.bone_long(.27,.011,i+int(h*9),'bone_old').rot(0,0,g.normal(0,4)).rot(0,yy,0).move(p[0]+n[0]*.008,h+g.normal(0,.008),p[2]+n[2]*.008))
    z.put(bag.mesh(),0,0,0,area=A)
    # four rune-carved ram skulls that listen
    for i,(d,h) in enumerate(((-168,1.52),(-126,1.50),(-84,1.52),(-40,1.50))): X,_,Z,yy=wall(z,cx,cz,d,1.42,.0); n=np.array([math.sin(math.radians(yy)),0,math.cos(math.radians(yy))]); z.put(BB.ram_skull(i+1,True).scale(1.18),X+n[0]*.16,h-.02,Z+n[2]*.16,yy,rx=14,area=A); z.light(X+n[0]*.44,h+.06,Z+n[2]*.44,VIOLET,.60,.05,'A',.30,3,'rune')
    # red lantern, candles
    hung_lantern(z,cx+.35,cz+1.05,1.62,'lantern_iron',8,seed=31,area=A,col=RED,below=True)
    x,w=az(cx,cz,-52,1.25); m,qx,qz,yy=against(z,RT.root_table(7,.27,.50),x,w,-52,.04,col='cyl'); T=Top(z,qx,.505,qz,yy,A); T.candle('candelabra',-.03,-.04,0,4,col=(1,.46,.18)); T.prop('book_c',.12,.12,0,30); T.prop('teacup',-.16,.13,0,10)
    x,w=az(cx,cz,12,1.75); candle(z,x,0,w,'candle_red',2.6,col=(1,.40,.16),area=A); candle(z,x+.11,0,w-.05,'candle_stub',0,light=False,area=A)
    # the chest nobody may open
    m,qx,qz,yy=against(z,BB.chest_locked(.82,.46,.34,2),*az(cx,cz,141,.8),141,.05,col='box'); C=Top(z,qx,0,qz,yy,A); fdecal(z,'decal_blood_old',*C.at(-.05,.45),.8,.8,20,3); C.prop('bu_rope',.62,.10,0,40); C.prop('tr_coin',.25,.42); C.prop('tr_coin_silver',.31,.38); C.prop('tr_coin',.10,.50)
    x,w=P(473,1052); z.put(FU.pelt(1.25,.9,3),x,0,w+.32,60,area=A); z.put(FU.pelt(.95,.7,5),bx+.75,0,bz+1.15,-30,area=A)
    onwall(z,BB.wreath_bones(.24,1),cx,cz,2,1.30,.0,area=A)
    for d,m_,l in ((-14,'cloth_black_lace',1.05),(14,'cloth_tweed',.95)): X,_,Z,yy=wall(z,cx,cz,d,1.36,.02); z.put(FU.coat_hanging(m_,int(d)+20,l,False,True,.15),X,1.40,Z,yy,area=A)
    z.put(BB.bunting((-28.75,1.72,15.9),(-26.2,1.82,16.75),11,.12,4,kind='bones'),0,0,0,area=A)
    for i,(d,r,n) in enumerate(((158,1.75,'tr_skull'),(168,1.80,'tr_bone_a'),(176,1.78,'tr_skull_jaw'),(186,1.82,'tr_bone_b'),(-20,2.0,'tr_bone_c'),(26,1.6,'jar_teeth'),(34,1.5,'bu_welly_small'),(30,1.75,'tr_boot'),(-30,1.95,'bu_ram_skull'),(-8,1.95,'jar_hair'),(4,1.95,'bu_yarn_ginger'))): x,w=az(cx,cz,d,r); z.prop(n,x,None,w,i*57,area=A) if n in PROPS else None
    z.put(KT.scatter_bones(.45,9,4,.1,.3),*az(cx,cz,176,1.85)[:1],0,az(cx,cz,176,1.85)[1],area=A); fdecal(z,'decal_blood_drag',-25.95,15.55,.5,1.5,80,3,A); scat(z,A,['tr_bone_b','tr_bone_c','bone_none'][:2],4,6)
    z.fx('dust',cx,1.2,cz,(3,1.8,3),(1,.35,.25),.9); z.sound('stone_murmur',cx-1,1.5,cz-.8,.4,1.4); z.sound('candle_flutter',qx,.8,qz,.3,1.)
    # overlit in the first look: calmer flames, so the glowing moss and the shadows get their say
    K={'a6':.6,'a7':.85,'a8':.5,'a9':1.,'c67':.6,'c78':.6,'c89':.65}
    for l in z.lights:
        if l['g']=='F': l['i']*=K.get(area_at(l['p'][0],l['p'][2]),1); l['c']=[l['c'][0],l['c'][1]*.98+.03,l['c'][2]*1.0+.08] if l['c'][1]>.5 else l['c']
        else: l['i']*=2.4 if l['name'] in('gloom','seep') else 1.3        # cool shadows against the warm lamps
    from zones._crit import retile, calm_moss, unstretch
    retile(z,'a5',1.9); retile(z,'a9',1.35); retile(z,'c67',1.9,[(474,924),(440,927),(412,931),(384,940)]); retile(z,'c78',1.9,[(341,1031),(340,1055),(345,1090),(355,1125),(378,1148),(400,1162),(420,1167)]); retile(z,'c89',1.9,[(500,1158),(520,1150),(545,1120),(549,1090),(535,1062),(510,1048),(484,1045)])
    calm_moss(z,power=.55); unstretch(z)
