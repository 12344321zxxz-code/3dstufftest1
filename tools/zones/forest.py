"""The magical forest glade. Local frame: origin = hole, +Z = towards the player's start, +X = his right (world yaw -30)."""
from holelib import *; from holelib.world import *
from scipy.interpolate import CubicSpline
from props.roots import Bag,limb,taper,wander,ribbon,hang_card,grow_card,_unit
YAW=30.07; TOP=WD.SHAFT['top']; HX,HZ=P(*WD.SHAFT['px']); FW=np.array([-math.sin(math.radians(YAW)),-math.cos(math.radians(YAW))]); RT=np.array([math.cos(math.radians(YAW)),-math.sin(math.radians(YAW))])
def W(X,Z): q=np.array([HX,HZ])+RT*X-FW*Z; return float(q[0]),float(q[1])
_cx=CubicSpline([-1,0,1.4,3.8,7.2,11,14,18,24],[0,0,.0,.35,-.70,.10,1.1,2.6,4.4])
SUN=np.array([13.,15.5,-51.])        # local position of the low sun
def sm(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def pathd(X,Z): X=np.asarray(X,float);Z=np.asarray(Z,float); zz=np.clip(Z,0,24); return np.where(Z<0,np.hypot(X,Z),np.abs(X-_cx(zz))/np.sqrt(1+_cx(zz,1)**2)+np.maximum(Z-24,0))
def edge(X,Z): return np.hypot(X,np.asarray(Z,float)-1.)          # distance from the middle of the glade
RING=(6.6,-1.6)          # stone ring centre
def gh(X,Z):
    """ground height above 6.1"""
    X=np.asarray(X,float);Z=np.asarray(Z,float); sh=X.shape; X=X.ravel();Z=Z.ravel(); q=np.stack([X,0*X,Z],1); r=np.hypot(X,Z); e=edge(X,Z); f=sm((pathd(X,Z)-.55)/2.2); n=fbm(q*.21+5,3)*.42+.07*fbm(q*1.0+2,3)+.04
    y=n*f*sm((r-2.2)/3.5)*(1-.7*np.exp(-((X-RING[0])**2+(Z-RING[1])**2)/9))-.05*(1-f)*sm((r-1.6)/1.5)
    gap=np.exp(-((np.degrees(np.arctan2(X,-Z+1e-9))-14)/11)**2)      # the ground stays low where the sun comes in
    y=y+(sm((e-11.6)/6.5)*(1.05+.55*noise3(q*.16+40))+np.clip((e-18)/26,0,1)**1.3*3.0*(1+.4*noise3(q*.07+9)))*(.35+.65*f)*(1-.72*gap)
    y=np.where(r<2.5,y*sm((r-.9)/1.6)+.366*np.clip(1-(r-.6)/1.85,0,1)**1.7,y); return y.reshape(sh)
def g1(X,Z): return float(gh(np.array([X]),np.array([Z]))[0])
def world(m,y=TOP): return m.rot(y=YAW).move(HX,y,HZ)          # local-frame mesh -> world

def ground():
    rr=[.6]
    while rr[-1]<20.5: rr.append(rr[-1]+min(.62,.11+rr[-1]*.085))
    rr=np.array(rr); S_=118; t=np.linspace(0,2*np.pi,S_,endpoint=False); X=rr[:,None]*np.cos(t);Z=rr[:,None]*np.sin(t); n,m=X.shape; I=np.arange(n*m).reshape(n,m); a=I[:-1];b=np.roll(I,-1,1)[:-1];c=np.roll(I,-1,1)[1:];d=I[1:]; F=np.concatenate([np.stack([a,c,b],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3)]); V=np.stack([X.ravel(),gh(X,Z).ravel(),Z.ravel()],1); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if nn[:,1].sum()>0 else F[:,::-1]
    uv=lambda V,mt:V[:,[0,2]]*[1,-1]/tile(mt); o=Mesh(); o.add('leaf_litter',V,F,uv(V,'leaf_litter')); q=V*[1,0,1]; x,_,z=V.T; D=pathd(x,z); r=np.hypot(x,z); e=edge(x,z); ok=np.hypot(x+.25,z+3.15)
    G={'grass_ground':(1.5*fbm(q*.30+31,3)+.35*noise3(q*1.7)+.34-np.clip(1.25-D,0,1.25)*1.3-np.clip(5.2-ok,0,3)*.55-np.clip(e-10.5,0,9)*.16,.07),
       'mud_floor':(np.clip(1.0-D/.72,-1,1)+.50*noise3(q*1.5+4)-.08-np.clip(e-14,0,9)*.1+.3*np.clip(1.9-r,0,1),.04),
       'moss':(1.4*fbm(q*.45+77,3)-.30+.4*noise3(q*2.1+9)-np.clip(1.0-D,0,1.)*1.2+.42*np.exp(-np.maximum(ok-2.6,0)/2.2)+.25*np.exp(-((x-RING[0])**2+(z-RING[1])**2)/7),.11)}
    for mt,(g,k) in G.items(): Y=V+np.array([0,1,0])*(np.clip(g,-.5,.55)*k)[:,None]; Y[r<.63,1]=np.minimum(Y[r<.63,1],V[r<.63,1]-.01); f=F[(g[F]>-.03).any(1)]; u,iv=np.unique(f,return_inverse=True); o.add(mt,Y[u],iv.reshape(-1,3),uv(Y[u],mt)*(1.7 if mt=='moss' else 1))
    # earthen collar that hides the cut edge of the shaft
    ys=[g1(.6,0),g1(.6,0)-.05,-.05,-.42]; rs=[.605,.572,.575,.60]; tt=np.linspace(0,2*np.pi,41); CV=np.array([[math.cos(q)*R_,y,math.sin(q)*R_] for R_,y in zip(rs,ys) for q in tt]); f=[]
    for i in range(3):
        for j in range(40): a=i*41+j; f+=[[a,a+1,a+42],[a,a+42,a+41]]
    f=np.array(f); cn=CV[f].mean(1); nq=np.cross(CV[f[:,1]]-CV[f[:,0]],CV[f[:,2]]-CV[f[:,0]]); f=f if (nq*-cn*[1,0,1]).sum()>0 else f[:,::-1]; o.add('root_wall',CV,f,np.stack([np.tile(tt*.6,4),CV[:,1]],1)/tile('root_wall')); return o
def far_ground():
    rr=np.array([19.6,21,23,26,30,35,41,48,56,64.]); t=np.linspace(0,2*np.pi,73); V=[];U=[]
    for R_ in rr:
        for q in t: V.append([math.cos(q)*R_,0,math.sin(q)*R_])
    V=np.array(V); V[:,1]=gh(V[:,0],V[:,2])-.04*(np.repeat(rr,73)<20); F=[]
    for i in range(len(rr)-1):
        for j in range(72): a=i*73+j; F+=[[a,a+74,a+1],[a,a+73,a+74]]
    F=np.array(F); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if n[:,1].sum()>0 else F[:,::-1]; return Mesh().add('leaf_litter',V,F,V[:,[0,2]]*[1,-1]/tile('leaf_litter'))
def conform(mat,X,Z,w,d,yaw=0,lift=.016,n=None):
    """decal pressed onto the ground, top of the picture away from the player at yaw 0"""
    nx=n or max(2,int(w/.28)); nz=n or max(2,int(d/.28)); m=quad(mat,(-w/2,0,d/2),(w/2,0,d/2),(w/2,0,-d/2),(-w/2,0,-d/2),nx,nz,uv='fit').rot(y=yaw).move(X,0,Z); return m.map(lambda v:np.stack([v[:,0],gh(v[:,0],v[:,2])+lift,v[:,2]],1))
def sky(R=63.):
    """dome; the picture's golden dusk (u .493) sits behind the sun, its forest feet on the horizon"""
    el=np.radians(np.concatenate([[-9,-4],np.linspace(0,30,9),[38,48,60,74,90]])); az=np.linspace(0,2*np.pi,65); s0=math.atan2(SUN[0],-SUN[2]); V=[];U=[]
    for e in el:
        t=(max(0,np.degrees(e))/90)**(1/1.7); v=.564*(1-t)+max(0,-np.degrees(e))*.012
        for a in az: V.append([math.sin(a)*math.cos(e)*R,math.sin(e)*R*.92,-math.cos(a)*math.cos(e)*R]); U.append([.493+(a-s0)/(2*np.pi),1-v])
    F=[]
    for i in range(len(el)-1):
        for j in range(64): a=i*65+j; F+=[[a,a+66,a+1],[a,a+65,a+66]]
    return Mesh().add('sky_dome',V,np.array(F)[:,::-1],U)
FOL={'leaf_branch_oak','leaf_branch_autumn','bush_card','fern','grass_tuft','wildflowers','ivy_green','moss_hang','vine_strip','tree_far','leaf_fall','mist_sheet','roots_hang_1','roots_hang_2','roots_hang_3'}
def sunflip(m,up=.45):
    """leaves are lit on their front only, so turn every card's front to the light: seen from the dark side they then glow like real backlit leaves"""
    o=Mesh(); s=world(Mesh().add('x',[SUN],[[0,0,0]],[[0,0]]),0).parts['x'][0][0]-[HX,0,HZ]; s=s/np.linalg.norm(s)*.8+np.array([0,up,0])
    for k,(v,f,u) in m.parts.items():
        if k in FOL: T=v[f]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=np.where((n@s<0)[:,None],f[:,::-1],f)
        o.add(k,v,f,u)
    return o

def build(z):
    from props import glade as G, forest as NF, plants as PL_, rocks as RK, roots as RT_
    g=np.random.default_rng(11); A='forest'; z.hide.append(A)          # no generated shell up here
    def put(m,X,Z,yaw=0,dy=0.,col=None,y=None,flip=True,surface=None,**k):
        """static model at local (X,Z), standing on the ground"""
        wx,wz=W(X,Z); m=m.rot(y=0); M=m if not flip else m
        r=z.put(M,wx,TOP+(g1(X,Z) if y is None else y)+dy,wz,yaw+YAW,col=col,area=A,surface=surface,**k); 
        if flip: z.statics[-1]['mesh']=sunflip(z.statics[-1]['mesh'])
        return r
    def loc(m,col=None,flip=True): return z.put(sunflip(world(m)) if flip else world(m),0,0,0,col=col,area=A)
    def prop(n,X,Z,yaw=0,y=None,**k): wx,wz=W(X,Z); z.prop(n,wx,TOP+(g1(X,Z)+.006 if y is None else y),wz,yaw+YAW,area=A,**k)
    def light(X,y,Z,*a,**k): wx,wz=W(X,Z); z.light(wx,TOP+y,wz,*a,**k)
    def fx(t,X,y,Z,size,color=(1,1,1),rate=1.,**k): wx,wz=W(X,Z); z.fx(t,wx,TOP+y,wz,size,color,rate,**k)
    def solid(X,Z,w,h,d,yaw=0,y=None,surface='wood'): wx,wz=W(X,Z); z.solid(wx,TOP+(g1(X,Z) if y is None else y)-.3,wz,w,h+.3,d,yaw+YAW,surface)
    # ================================================================ ground, sky
    z.shell(world(ground()),A); D=Mesh()
    def dec(mat,X,Z,w,d,yaw=0,lift=.02): nonlocal D; D+=conform(mat,X,Z,w,d,yaw,lift)
    for i,Zc in enumerate(np.arange(1.9,16.5,1.62)): X=float(_cx(Zc)); a=-math.degrees(math.atan(float(_cx(Zc,1)))); dec('decal_hoofprints' if i%3!=1 else 'decal_bootprints',X+g.uniform(-.16,.16),Zc,.62,1.3,180*0+a*-1+g.uniform(-8,8),.034+.004*(i%2))
    for i,Zc in enumerate((2.6,5.0,9.2)): dec('decal_bootprints',float(_cx(Zc))+(.2,-.22,.24)[i],Zc,.55,1.15,g.uniform(-12,12),.046)
    for i in range(6): t=i/5; dec('decal_gnome_footprints',-2.05+1.4*t,6.1-4.0*t,.34,.75,-19,.05)
    for i in range(34):
        a=g.uniform(0,6.28); r=g.uniform(2.6,12.5); X,Z=math.cos(a)*r,math.sin(a)*r+1; 
        if pathd(X,Z)>.75 and math.hypot(X+.25,Z+3.15)>2.6: dec(('decal_leaves','decal_leaves','decal_moss')[i%3],X,Z,s:=g.uniform(1.1,2.3),s,g.uniform(0,360),.03+.003*(i%7))
    for X,Z in((-1.25,3.3),(1.2,4.9),(-1.5,8.8),(1.25,10.4),(.9,2.3)): dec('decal_leaves',X,Z,1.5,1.5,g.uniform(0,360),.056)
    dec('decal_puddle',6.9,6.6,1.3,1.1,20,.05); dec('decal_soot',-4.7,3.6,2.3,2.3,0,.06)
    z.shell(world(D),A); z.put(world(far_ground()),0,0,0,area=A); z.put(world(sky()),0,0,0,area=A,nobake=True)
    # ================================================================ the oak
    wood,inner,leaves,dress,limbs=G.oak_giant(0); dress.parts.pop('ivy_green',None); sink=lambda m:m.map(lambda v:v+np.array([0,1,0])*(gh(v[:,0],v[:,2])*np.clip(1-v[:,1]/2.2,0,1))[:,None])
    loc(sink(wood),'mesh',False); loc(sink(inner),'mesh',False); loc(leaves); loc(dress)
    b=Bag()          # surface roots that dive in and out of the ground, and knuckles over the rim of the hole
    for i in range(26):
        a=math.radians(g.uniform(-200,20) if i%4 else (38,142,28,150,22,158,45)[i//4]); r0=g.uniform(2.6,4.2); L=g.uniform(2.,4.4); p0=np.array([-.25+math.cos(a)*r0,0,-3.15+math.sin(a)*r0]); q=wander(p0,[math.cos(a),0,math.sin(a)],L,12,.4,i+3); q[:,1]=gh(q[:,0],q[:,2])+.07*np.sin(np.linspace(0,g.uniform(5,10),12)+g.uniform(0,3))+.015
        if (np.hypot(q[:,0],q[:,2])<.85).any() or (pathd(q[:,0],q[:,2])[q[:,2]>0]<.8).any(): continue
        b.add(limb('bark_oak' if i%2 else 'root_bark',q,taper(g.uniform(.07,.15),.02,12),6,i))
    for i,(a,s,e) in enumerate([(200,.05,150),(-20,.055,35),(-75,.06,-20),(-110,.05,-165),(160,.045,115),(20,.05,62),(-95,.05,-50),(230,.04,262)]):       # rim roots, none across the approach at 90 deg
        t=np.radians(np.linspace(a,e,11)); R_=.66+.05*np.sin(np.linspace(0,5,11)+i); q=np.stack([np.cos(t)*R_,g1(.62,0)+.0+.03*np.sin(np.linspace(0,math.pi,11)),np.sin(t)*R_],1); q[0]+=[math.cos(t[0])*.35,-.12,math.sin(t[0])*.35]; q[-1]+=[math.cos(t[-1])*.3,-.10,math.sin(t[-1])*.3]; b.add(limb('root_bark',q,s*(1+.25*np.sin(np.linspace(0,7,11)+i)),6,i))
    for i in range(9): a=math.radians((150,185,215,250,275,300,335,5,30)[i]); q=spline([[math.cos(a)*.95,g1(.9,0)-.03,math.sin(a)*.95],[math.cos(a)*.66,g1(.62,0)+.05,math.sin(a)*.66],[math.cos(a)*.565,g1(.6,0)-.10,math.sin(a)*.565],[math.cos(a+.15)*.56,-.25,math.sin(a+.15)*.56],[math.cos(a+.1)*.57,-.7-.3*(i%2),math.sin(a+.1)*.57]],10); b.add(limb('root_bark',q,taper(.038,.012,10),5,i+40)); 
    loc(b.mesh(),None,False)
    # ladder head: two rails that climb out of the hole at the right rim, where the root ladder below ends
    lb=Bag(); LA=math.radians(0)
    for s in(-1,1): a=LA+s*.46; lb.add(limb('root_bark',spline([[math.cos(a)*.55,-.9,math.sin(a)*.55],[math.cos(a)*.555,-.1,math.sin(a)*.555],[math.cos(a)*.57,.52,math.sin(a)*.57],[math.cos(a)*.74,.68,math.sin(a)*.74],[math.cos(a)*1.05,.42,math.sin(a)*1.02],[math.cos(a)*1.3,.02,math.sin(a)*1.25]],15),[.044]*8+[.05,.05,.052,.055,.055,.05,.04],6,s+5))
    for y in(-.55,-.24,.07,.36): p=[np.array([math.cos(LA+s*.6)*.565,y+.02*s,math.sin(LA+s*.6)*.565]) for s in(-1,1)]; lb.add(limb('root_bark',spline([p[0],(p[0]+p[1])/2*[.97,1,1]-[0,.03,0],p[1]],7),.024,6,int(y*50)+60))
    loc(lb.mesh(),None,False)
    # rope: knotted round the left guardian root, over the rim and down
    kx,kz=-1.84,.62; ky=1.05; rp=Bag()
    for k in range(3): rp.add(tube('rope',[(kx+.02*k,ky-.10+.62*math.cos(t)*.86+.0,kz+.05*k+.10*math.sin(t)) if False else (kx+math.cos(t)*.58,ky-.12+math.sin(t)*.60,kz-.12+.055*k+.02*math.sin(t*2)) for t in np.linspace(0,2*math.pi,17)],.017,5,cap=False))
    rp.add(tube('rope',spline([(kx+.56,ky-.0,kz),(kx+.66,ky-.28,kz-.03),(-.80,.62,.36),(-.60,.50,.24),(-.525,.30,.18),(-.50,-.4,.16),(-.48,-1.6,.17),(-.50,-3.0,.13),(-.47,-4.6,.16)],34),.017,6)); rp.add(sphere('rope',.05,8,6).move(kx+.57,ky-.05,kz)); rp.add(tube('rope',spline([(kx+.57,ky-.02,kz),(kx+.70,ky-.12,kz+.12),(kx+.68,ky-.38,kz+.15)],6),[.015,.015,.015,.016,.02,.024],5)); loc(rp.mesh(),None,False)
    # ================================================================ the wood around the glade
    sunaz=math.degrees(math.atan2(SUN[0],-SUN[2])); az=lambda X,Z:(math.degrees(math.atan2(X,-(Z-1)))-sunaz+180)%360-180; trees=[]
    def free(X,Z,m): return all((X-a)**2+(Z-b_)**2>(m+c)**2 for a,b_,c in trees)
    def tree(X,Z,seed,h,r,col=True,**k): m,P_,R_=G.tall_tree(seed,h,r,**{**k,'ivy':0}); put(m,X,Z,(seed*77)%360,dy=-.05); trees.append((X,Z,.4)); (solid(X,Z,r*1.9,4,r*1.9,seed*31%90) if col else None)
    ring1=[(-150,14.6),(-122,14.2),(-101,15.2),(-80,13.9),(-63,15.6),(-47,14.4),(-33,16.8),(-20,15.4),(22,16.6),(35,14.8),(50,15.9),(66,14.0),(84,15.2),(103,14.1),(121,15.4),(140,14.4),(158,16.),(176,15.),(-168,16.2)]
    for i,(a,r) in enumerate(ring1):
        t=math.radians(a+sunaz+g.uniform(-3,3)); X,Z=math.sin(t)*r,1-math.cos(t)*r
        if abs(X-_cx(np.clip(Z,0,24)))<1.6 and Z>8: X+=2.4
        kind=i%6; h=g.uniform(14,19); tree(X,Z,i+2,h,g.uniform(.30,.52),leafmats=('leaf_branch_oak',)*3+('leaf_branch_autumn',) if kind!=3 else ('leaf_branch_autumn',),cards=54,size=(2.2,3.6),dead=False) if kind!=5 else tree(X,Z,i+2,h*.8,.34,cards=0,dead=True,ivy=3)
    for i in range(29):            # second row, thinner; the sun's alley stays open
        a=-180+360*(i+g.uniform(-.3,.3))/29; r=g.uniform(20,27)
        if abs(a)<11: continue
        t=math.radians(a+sunaz); X,Z=math.sin(t)*r,1-math.cos(t)*r; m,_,_=G.tall_tree(i+40,g.uniform(15,21),g.uniform(.28,.46),leafmats=('leaf_branch_oak',)*2+('leaf_branch_autumn',)*(i%3==0),cards=26,size=(3.2,5.0),nl=4,seg=6,roots=3,ivy=0,crown=.5,n=7,bn=4); put(m,X,Z,i*50,dy=-.1)
    for i in range(40):            # third row: trunks and big masses
        a=-180+360*(i+g.uniform(-.4,.4))/40; r=g.uniform(28.5,40); h=g.uniform(15,22)*(.75 if abs(a)<8 else 1); t=math.radians(a+sunaz); X,Z=math.sin(t)*r,1-math.cos(t)*r; m,_,_=G.tall_tree(i+90,h,g.uniform(.28,.42),cards=9 if abs(a)>9 else 0,size=(5.,7.5),nl=2,seg=5,roots=0,ivy=0,crown=.45,n=5,bn=3); put(m,X,Z,i*50,dy=-.2)
    tl=NF.tree_line_ring(45.,15.,58,3,2).map(lambda v:v+np.array([0,2.2,0])); v,f,u=tl.parts['tree_far']; f=f[np.abs(np.array([az(*q) for q in v[f].mean(1)[:,[0,2]]]))>8.5]; loc(Mesh().add('tree_far',v,f,u))
    # two birches inside the glade, one with the birdhouse
    def birch(X,Z,seed,h,r,lean=.06): m,P_,R_=G.tall_tree(seed,h,r,'bark_pale',('leaf_branch_autumn','leaf_branch_oak','leaf_branch_autumn'),40,(1.2,2.0),.4,7,8,lean,4,0,False); put(m,X,Z); solid(X,Z,r*2,4,r*2); trees.append((X,Z,.3)); return P_,R_
    P_,R_=birch(-9.3,-1.2,201,11.,.17); birch(-10.1,-2.0,202,9.,.13,.1); birch(9.4,5.4,203,10.5,.16,.08); birch(10.2,4.7,204,12.,.19)
    j=int(np.argmin(abs(P_[:,1]-2.75))); put(G.birdhouse(),-9.3+P_[j][0]+.10,-1.2+P_[j][2]+.14,38,y=g1(-9.3,-1.2)+2.45); loc(tube('rope',[(-9.3+P_[j][0]+math.cos(t)*R_[j]*1.25,g1(-9.3,-1.2)+2.60,-1.2+P_[j][2]+math.sin(t)*R_[j]*1.25) for t in np.linspace(0,6.283,13)],.010,4,cap=False),None,False)
    # ================================================================ the living fence: trunks, boulders, thickets
    for X,Z,yw,L,sd,r in((2.2,15.3,14,6.2,1,.46),(-11.6,-6.2,62,5.6,2,.44),(12.2,-6.4,-58,5.0,3,.38)): put(G.simp(NF.fallen_trunk(L,sd,r),dict(moss=.4,soil_black=.5)),X,Z,yw,dy=-.06); solid(X,Z,L+.6,r*2.1,r*2.,yw)
    rk=[(-6.2,13.3,1.9),(-9.6,10.6,1.5),(-12.6,5.4,2.2),(-13.2,1.6,1.3),(-9.4,-9.2,2.0),(8.6,-11.0,1.7),(13.0,-2.2,1.8),(12.6,7.0,2.1),(8.4,11.6,1.6),(5.6,13.6,1.3),(-3.4,14.6,1.5),(13.4,2.8,1.2),(4.6,-11.8,1.2)]
    for i,(X,Z,s) in enumerate(rk):
        put(G.simp(RK.rock_big(i,s,'cave_wall',300,.72+.1*(i%3),1.0,.55),dict(moss=.45)),X,Z,i*67,dy=-.12*s,col='mesh'); 
        for k in range(3): a=g.uniform(0,6.28); q=s*g.uniform(.55,.95); put(RK.rock_big(i%5+k*3,.5,'cave_wall',90,.7).scale(g.uniform(.5,1.1)),X+math.cos(a)*q,Z+math.sin(a)*q,g.uniform(0,360),dy=-.05)
    def thicket(seed,w,h,mats=('bush_card',)):
        q=np.random.default_rng(seed); o=Bag()
        for i in range(7): yw=i*51+q.uniform(-20,20); L=h*q.uniform(.85,1.2); e=q.uniform(55,88); a=math.radians(yw); o.add(PL_.picture_leaf(mats[i%len(mats)],[math.sin(a)*w*.22,-.12,math.cos(a)*w*.22],yw,L,e+6,e-q.uniform(10,32),i,3,.12,L*1.2))
        return o.mesh()
    for i in range(74):
        a=360*i/74+g.uniform(-2.4,2.4); t=math.radians(a); r=g.uniform(13.4,15.6) if i%3 else g.uniform(16,18.5); X,Z=math.sin(t)*r,1-math.cos(t)*r; low=abs(az(X,Z))<13; h=g.uniform(1.2,2.3)*(.5 if low else 1); put(thicket(i,h*1.2,h,('bush_card','bush_card','leaf_branch_oak') if i%4 else ('bush_card','leaf_branch_autumn')),X,Z,g.uniform(0,360))
    for i in range(30): a=g.uniform(0,6.28); r=g.uniform(19,30); X,Z=math.sin(a)*r,1-math.cos(a)*r; h=g.uniform(1.6,3.0)*(.5 if abs(az(X,Z))<12 else 1); put(thicket(i+100,h*1.2,h),X,Z,i*40)
    for i in range(4): a=(35,100,-160,-70)[i]+sunaz; t=math.radians(a); put(PL_.bramble(i%3,.9,.9,6),math.sin(t)*12.7,1-math.cos(t)*12.7,i*50)
    for i in range(30): a=math.radians(i*12); X,Z=math.sin(a)*14.2,1-math.cos(a)*14.2; solid(X,Z,3.1,5.,.5,-i*12,y=-.5,surface='foliage')
    # ================================================================ carpet: grass, ferns, flowers, twigs
    busy=[(-4.7,3.6,2.5),(3.5,5.8,1.25),(RING[0],RING[1],1.2),(-1.9,6.2,.5),(1.35,6.4,.3),(-7.6,.4,1.0)]
    def spots(n,rmin,rmax,clear,seed,b_=True):
        q=np.random.default_rng(seed); o=[]; k=0
        while len(o)<n and k<n*80:
            k+=1; a=q.uniform(0,6.283); r=math.sqrt(q.uniform(rmin**2,rmax**2)); X,Z=math.cos(a)*r,math.sin(a)*r+1
            if float(pathd(X,Z))<clear or math.hypot(X,Z)<2.4 or math.hypot(X+.25,Z+3.15)<3.1 or b_ and any(math.hypot(X-c[0],Z-c[1])<c[2] for c in busy): continue
            o.append((X,Z))
        return o
    c=Bag(); add=lambda m,X,Z,dy=0:c.add(m.move(X,g1(X,Z)+dy,Z))
    for i,(X,Z) in enumerate(spots(120,1.5,14.5,.85,1)): add(PL_.grass_patch(g.uniform(.3,.75),int(g.integers(5,10)),i,g.uniform(.22,.5)),X,Z)
    for i in range(34): Zc=g.uniform(1.6,15); s=g.choice([-1,1]); X=float(_cx(Zc))+s*g.uniform(.62,1.05); add(PL_.grass_patch(.26,5,i+300,g.uniform(.16,.30)),X,Zc)          # fringe of the path
    for i,(X,Z) in enumerate(spots(46,4,14.8,1.5,2)): add(PL_.fern(i,g.uniform(.45,.95),n=8).rot(y=i*47),X,Z)
    for i,(X,Z) in enumerate(spots(15,3.5,11,1.1,3)): add(PL_.grass_patch(.5,4,i+90,.30,False,6),X,Z)
    for i,(X,Z) in enumerate(spots(6,3.5,11,1.2,4)): add(PL_.dead_branch(i%5,g.uniform(.8,1.9)).rot(y=g.uniform(0,360)),X,Z)
    for i,(X,Z) in enumerate(spots(8,3.2,11.5,1.2,5)): add(PL_.mushroom_cluster(i*3+1,('flat','bell','red','flat')[i%4],5,1.1),X,Z)
    for i in range(12): a=(200+i*13 if i<8 else 300+i*9)*math.pi/180; r=g.uniform(3.6,5.2); X,Z=-.25+math.cos(a)*r,-3.15+math.sin(a)*r; add(PL_.fern(i+60,g.uniform(.6,1.),n=8).rot(y=i*50),X,Z)
    loc(c.mesh())
    p=Bag(); q=np.random.default_rng(8)             # loose leaves everywhere, thicker under the oak
    for i in range(330): a=q.uniform(0,6.28); r=abs(q.normal(0,5.5))+.9; X,Z=math.cos(a)*r,math.sin(a)*r-(.5 if i%2 else -2); p.add(NF._leaf(q,.10).move(X,g1(X,Z)+.045,Z)) if math.hypot(X,Z)>.72 and edge(X,Z)<14 else None
    loc(p.mesh())
    # ================================================================ story: offerings at the mouth of the oak
    flat=lambda sd,s:RK.rock_big(sd,1.,'cave_wall',110,.34,.6,.35).scale(s,s*.8,s)
    for i,(X,Z,s) in enumerate(((-1.02,1.55,.62),(1.05,1.42,.70),(-1.18,2.35,.42),(1.22,2.15,.38))): put(flat(i+3,s),X,Z,i*70,dy=-.03,col='mesh')
    cand=[(-1.02,1.52,.115,'candle_tall_lit'),(-.86,1.66,.10,'candle_stub_lit'),(-1.17,1.70,.10,'candle_red_lit'),(1.0,1.35,.13,'candle_tall_lit'),(1.18,1.52,.125,'candle_stub_lit'),(.86,1.52,.12,'candle_red'),(1.22,2.12,.05,'candle_stub_lit'),(-1.2,2.38,.055,'candle_stub')]
    for X,Z,h,n in cand:
        prop(n,X,Z,g.uniform(0,360),y=g1(X,Z)+h)
        if n.endswith('_lit'): H=dict(tall=.235,stub=.068,red=.158)[n.split('_')[1]]; light(X,g1(X,Z)+h+H+.02,Z,power=2.2,r=.03,halo=.26,reach=4,name='candle'); fx('flame',X,g1(X,Z)+h+H-.022,Z,(.030,.055,.03),(1,.85,.6))
    prop('crumpet',1.12,1.22,30,y=g1(1.12,1.22)+.13); prop('crumpet',.93,1.20,80,y=g1(.93,1.2)+.12); prop('bowl_wood',-1.12,1.36,0,y=g1(-1.12,1.36)+.105); prop('bottle_green',-1.33,2.02,0); prop('bread_loaf',1.40,1.78,120)
    for i in range(12): a=g.uniform(0,6.28); r=g.uniform(0,.2); X,Z=(-1.18,2.33) if i<7 else (1.2,1.95); prop('glade_coin' if i%3 else 'glade_coin_silver',X+math.cos(a)*r,Z+math.sin(a)*r,g.uniform(0,360),y=g1(X,Z)+(.075 if r<.1 else .05)+.004*i)
    prop('glade_boot',.62,2.75,205); prop('stick',-.7,4.0,40); prop('stick',1.5,8.9,110)
    r_=Bag(); g3=np.random.default_rng(5); cols=('cloth_red_felt','cloth_blue','cloth_mustard','cloth_red_velvet','cloth_linen','cloth_purple_felt')
    print('swing limb',limbs[0][0][8:13].round(2).tolist()); LP,LR,_=limbs[0]; RP,RR,_=limbs[1]
    for i in range(15): Pp,Rr=(LP,LR) if i%2 else (RP,RR); k=5+i%11; k=min(k,17); q=Pp[k]+(Pp[k+1]-Pp[k])*g3.random(); r_.add(G.ribbon_tied(i,g3.uniform(.45,.95),cols[i%6],.045).move(q[0],q[1]-Rr[k]*.8,q[2]))
    for i,(X,y,Z) in enumerate(((-1.02,2.05,-.55),(1.05,1.95,-.5),(1.22,1.35,.35),(-1.18,1.42,.4))): r_.add(G.ribbon_tied(i+30,.42,cols[(i*2+1)%6],.032).move(X,y,Z))
    loc(r_.mesh(),None,False)
    # swing on the long left limb
    ks=10; q=LP[ks]; ay=q[1]-LR[ks]*.6; sw=prop_mesh('glade_swing').bounds()[1][1]; prop('glade_swing',q[0],q[2],62,y=ay-sw,hang=True); loc(join(*[tube('rope',[(q[0]+math.cos(a)*0+.03*e,q[1]+math.sin(a)*LR[ks]*1.12,q[2]+math.cos(a)*LR[ks]*1.12) for a in np.linspace(0,6.283,13)],.014,5,cap=False) for e in(-1,0,1)]),None,False)
    # ================================================================ the camp of a party that went down and never came back
    X0,Z0=-4.7,3.6; put(G.firepit(1),X0,Z0,20); solid(X0,Z0,.7,.2,.7,surface='stone'); prop('glade_pan',X0+.55,Z0+.62,40); prop('spoon',X0+.62,Z0+.95,70)
    put(G.simp(PL_.log_mossy(1.7,4,.2),dict(moss=.4)),X0-.35,Z0+1.55,8); solid(X0-.35,Z0+1.55,1.7,.38,.38,8); put(G.simp(PL_.log_mossy(1.4,7,.18),dict(moss=.4)),X0+1.5,Z0-.35,82); solid(X0+1.5,Z0-.35,1.4,.34,.34,82)
    put(G.bedroll_open(1),X0-1.75,Z0+.35,112); put(G.bedroll_open(4),X0-.75,Z0-1.65,28); prop('glade_bedroll',X0+.65,Z0-1.75,30); prop('glade_backpack',X0-2.2,Z0+1.35,140); prop('glade_backpack',X0+1.95,Z0-1.15,-60,rx=-78,y=g1(X0+1.95,Z0-1.15)+.13)
    prop('glade_tankard',X0+.05,Z0+1.52,10,y=g1(X0-.35,Z0+1.55)+.40); prop('glade_tankard',X0+.98,Z0+.55,0,rz=92,y=g1(X0+.98,Z0+.55)+.05); prop('lantern_iron',X0-1.05,Z0-.65,15); prop('glade_helmet',X0-1.35,Z0-2.05,200); prop('plate',X0+.1,Z0-.85,0); prop('jerky' if 'jerky' in PROPS else 'bread_loaf',X0+.12,Z0-.85,20,y=g1(X0+.1,Z0-.85)+.025); prop('bottle_wine',X0-.95,Z0+1.05,0,rx=88,y=g1(X0-.95,Z0+1.05)+.045); prop('parchment',X0-1.25,Z0+.75,40,y=g1(X0-1.25,Z0+.75)+.10); prop('dice',X0+.62,Z0-.62,10); prop('dice',X0+.68,Z0-.55,50); prop('playing_card',X0+.55,Z0-.5,200); prop('playing_card_b',X0+.72,Z0-.72,120); prop('playing_card_c',X0+.42,Z0-.63,20)
    prop('glade_crate',X0-2.85,Z0-.55,20); prop('glade_crate',X0-2.80,Z0-.52,37,y=g1(X0-2.85,Z0-.55)+.44); prop('glade_crate',X0-2.95,Z0+.22,-8); put(G.crate_open(.62,.40,.46,5),X0-2.35,Z0-1.35,64,col='box'); prop('sack_flour',X0-3.35,Z0-1.0,0); prop('bucket_wood',X0-2.0,Z0-1.95,0)
    for i in range(5): prop('glade_log',X0-1.35+.13*(i%3)+.06*(i>2),Z0+2.35+.02*i,84+3*i,y=g1(X0-1.3,Z0+2.35)+.11*(i>2)+.005)
    put(G.axe_stump(2),-7.75,.55,10); solid(-7.75,.55,.6,.44,.6)
    for i in range(6): a=i*1.1; prop('glade_log',-7.75+math.cos(a)*(.75+.12*(i%2)),.55+math.sin(a)*(.72+.1*(i%3)),i*63)
    # ================================================================ the stone ring, half sunk; the stag of the forest cut into its tallest stone
    for i,(a,h,w,ex) in enumerate([(-150,1.95,.86,0),(-104,1.35,.7,0),(-62,1.75,.8,1),(-18,.62,.75,0),(30,1.15,.7,0),(74,.45,.8,0),(118,1.55,.72,0),(168,.9,.7,0)]):
        t=math.radians(a); X,Z=RING[0]+math.cos(t)*2.75,RING[1]+math.sin(t)*2.55; yw=math.degrees(math.atan2(RING[0]-X,RING[1]-Z)); m=G.simp(NF.standing_stone(i+1,max(h,1.1)+.1,w,.36,.45),dict(statue_stone=.5,moss=.4)); m=m.rot(x=(6,-9,4,3,-13,8,5,-16)[i],z=(4,-7,3,12,-5,0,8,-10)[i]); put(m,X,Z,yw,dy=-.12-(max(0,1.15-h)),col='mesh',surface='stone')
    t=math.radians(-150); sx_,sz_=RING[0]+math.cos(t)*2.75,RING[1]+math.sin(t)*2.55
    put(RK.rock_big(6,1.25,'cave_wall',260,.34,.7,.35),RING[0]-.1,RING[1],25,dy=-.08,col='mesh')
    hs=G.simp(NF.standing_stone(12,2.55,1.05,.44,.40),dict(statue_stone=.7,moss=.5)); X,Z=RING[0]-.75,RING[1]-2.75; put(hs,X,Z,-12,dy=-.15,col='mesh',surface='stone'); put(quad('white_league_shield',(-.36,0,0),(.36,0,0),(.36,.84,0),(-.36,.84,0),uv='fit'),X-.055,Z+.262,-12,dy=1.12)
    prop('candle_stub',RING[0]+.1,RING[1]+.05,0,y=g1(*RING)+.33); prop('glade_coin',RING[0]-.2,RING[1]+.12,0,y=g1(*RING)+.33); prop('fruit_black_small' if False else 'mushroom_a',RING[0]+.3,RING[1]-.1,0,y=g1(*RING)+.31)
    # ================================================================ fairy ring, sign, the little picker's basket
    f=Bag()
    for i in range(15): a=i/15*6.283+g.uniform(-.09,.09); r=1.05*g.uniform(.94,1.07); X,Z=3.5+math.cos(a)*r,5.8+math.sin(a)*r; f.add(PL_.mushroom(g.uniform(.11,.22),g.uniform(.05,.095),('red','red','bell','red')[i%4],i,7).move(X,g1(X,Z)+.01,Z))
    loc(f.mesh()); fx('fireflies',3.5,.7,5.8,(2.,1.,2.),(.8,1.,.5),.7); prop('teacup',3.5,5.75,20); prop('saucer',3.5,5.75,0,y=g1(3.5,5.75)+.001)
    put(G.arrow_sign(),1.55,6.3,-14); solid(1.55,6.3,.1,1.1,.1); wx,wz=W(1.55,6.3); z.trigger('sign',p=[wx,TOP+g1(1.55,6.3)+.85,wz],text='Mind the hole')
    prop('glade_basket',-1.95,6.35,25); 
    for X,Z,n in((-1.62,6.12,'mushroom_a'),(-1.75,6.72,'mushroom_b'),(-2.3,6.1,'mushroom_b')): prop(n,X,Z,g.uniform(0,360),rx=80,y=g1(X,Z)+.05)
    for X,Z,n in((2.3,3.1,'rock_small_a'),(-2.2,8.3,'rock_small_b'),(1.9,10.7,'rock_small_c'),(-1.3,10.2,'rock_small_a'),(2.0,1.2,'rock_small_b'),(-3.0,6.9,'stick'),(3.9,8.9,'stick'),(6.1,3.2,'stick')): prop(n,X,Z,g.uniform(0,360))
    # ================================================================ light
    GOLD=(1.,.60,.26); BLUE=(.36,.62,1.); TEAL=(.30,.85,.80)
    light(SUN[0],SUN[1],SUN[2],GOLD,27000,r=1.3,group='A',halo=0,reach=0,name='sun')
    light(-27.,12.,-44.,(1.,.50,.30),6000,r=2.5,group='A',halo=0,reach=0,name='sun2')
    light(1.,34.,10.,BLUE,4200,r=8,group='A',halo=0,reach=0,name='sky'); light(22.,20.,20.,TEAL,1500,r=7,group='A',halo=0,reach=0,name='sky2'); light(-20.,17.,18.,(.45,.6,1.),1100,r=6,group='A',halo=0,reach=0,name='sky3')
    light(0,1.0,-1.6,(.42,1.,.36),1.6,r=.25,group='A',halo=0,reach=4,name='moss'); light(0,-1.3,0,(.45,1.,.42),5.,r=.2,group='A',halo=0,reach=5,name='moss')
    for X,y,Z,s in((-.72,.05,-1.55,1),(.66,.0,-1.72,2),(-.35,.0,-2.15,3),(.80,.02,-.95,4)): put(PL_.mushroom_cluster(s,'glow',6,1.25,.17),X,Z,s*40)
    # sun disc behind the trees and shafts of light through the crowns
    s=SUN/np.linalg.norm(SUN); u=_unit(np.cross([0,1,0],s)); v=np.cross(s,u); d=Mesh()
    for R_,k in((56.,30.),(55.,9.)): c_=s*R_; d+=Mesh().add('glow_soft',[c_-u*k/2-v*k/2,c_+u*k/2-v*k/2,c_+u*k/2+v*k/2,c_-u*k/2+v*k/2],[[0,1,2],[0,2,3]],[[0,0],[1,0],[1,1],[0,1]])
    for i,(X,Z,wd,L) in enumerate([(4.6,-2.6,1.7,15),(7.4,-4.8,2.4,17),(2.9,-.2,1.1,13),(9.6,-1.2,1.9,15),(-3.6,-2.2,1.5,14),(-6.4,-5.4,2.2,17),(5.6,2.4,1.3,13),(11.4,-6.,2.4,16),(-8.6,-1.8,1.3,13)]):
        foot=np.array([X,g1(X,Z)-.3,Z]); r=s+np.array([.05*math.sin(i*3),.16+.03*math.cos(i*2),0]); r/=np.linalg.norm(r); top=foot+r*L
        for e in(0,1): sd=_unit(np.cross(r,[math.sin(e*1.25),0,math.cos(e*1.25)])); d+=Mesh().add('godray',[foot-sd*wd*.62,foot+sd*wd*.62,top+sd*wd*.38,top-sd*wd*.38],[[0,1,2],[0,2,3]],[[0,0],[1,0],[1,1],[0,1]])
    loc(d,None,False)
    m=Bag()                                 # sheets of mist lying between the trunks
    for i in range(26): a=math.radians(sunaz+(i/26*360)+g.uniform(-6,6)); r=g.uniform(13.5,27); X,Z=math.sin(a)*r,1-math.cos(a)*r; w_=g.uniform(8,14); m.add(quad('mist_sheet',(-w_/2,0,0),(w_/2,0,0),(w_/2,w_*.32,0),(-w_/2,w_*.32,0),uv='fit').rot(y=-math.degrees(a)+g.uniform(-14,14)).move(X,g1(X,Z)-.3,Z))
    loc(m.mesh())
    # ================================================================ things that move in the air, sounds, mood
    for X,Z,sx_,sz_,rt in((0,-9,16,7,1.3),(-9,3,6,12,1.),(9,-3,7,10,1.),(0,1.5,9,7,.45)): fx('mist',X,.45,Z,(sx_,1.3,sz_),(1.,1.02,.98),rt)
    fx('mist',0,.35,-.3,(1.5,.9,1.6),(.75,1.35,.75),1.2); fx('steam',0,-.1,0,(.7,1.9,.7),(.55,1.1,.55),.55)
    for X,y,Z,s_,rt in((-1.5,1.2,-1.,(5,2.2,4),1.),(6.6,1.,-1.6,(5,1.8,5),1.2),(-7,1.1,-4,(6,2,5),1.),(-4.5,1.,7.5,(5,1.6,4),.7),(4.5,1.1,9,(5,1.6,4),.6),(0,1.5,-11,(16,3,4),1.6),(0,.6,-.4,(1.6,1.6,1.8),.4)): fx('fireflies',X,y,Z,s_,(.85,1.,.45),rt)
    for X,Z,s_,rt in((0,-2,(11,8,9),2.),(-6,3,(9,7,8),1.2),(6,3,(9,7,8),1.2)): fx('falling_leaves',X,4.2,Z,s_,(1,1,1),rt)
    for X,Z in((4.6,-3.),(7.4,-5.5),(-4,-3)): fx('motes',X,2.2,Z,(3.5,4,3.5),(1.,.8,.5),1.)
    for n,X,y,Z,v,rf in(('wind_forest',0,9,-6,.8,9),('birds',-9,7,-9,.5,6),('birds',11,8,3,.4,6),('stone_murmur',0,-.6,0,.45,1.6),('root_creak',LP[ks][0],LP[ks][1],LP[ks][2],.35,2.5),('candle_flutter',1.05,.6,1.45,.3,.8)): wx,wz=W(X,Z); z.sound(n,wx,TOP+y,wz,v,rf)
    z.mood(A,fog=(.070,.108,.112),near=4,far=95,amb='amb_forest',reverb=.12)
