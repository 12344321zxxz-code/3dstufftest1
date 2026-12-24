"""models + helpers that only the lizards zone uses"""
from holelib import *; from holelib.world import *
import holelib.world as _W, importlib, math, numpy as np
from props.roots import rays,sample_surface,_tang,hang_card,patch_on_surface,Bag,_edge_dist
from props.rocks import rock_big,rock_cluster,stalactite,stalagmite,column_drip,_peb,crystal_cluster,ledge_rock,moss_layer,_xtal
import holelib.mesh as _HM
def tube(mat,path,r,seg=6,cap=True,**k):
    path=np.asarray(path,float); r=np.interp(np.linspace(0,1,len(path)),np.linspace(0,1,len(r)),r) if not np.isscalar(r) and len(r)!=len(path) else r; return _HM.tube(mat,path,r,seg,cap,**k)
def rs(s): return np.random.default_rng(int(s)*101+13)
def _mods():
    d=os.path.join(ROOT,'tools','props'); r=[]
    for f in sorted(os.listdir(d)):
        if f.endswith('.py') and f[0]!='_':
            try: r.append(importlib.import_module('props.'+f[:-3]))
            except Exception as e: print('!! props',f,e)
    return r
MISS=set()
def model(names,*a,**k):
    """first model function that exists and works, else None"""
    for n in ([names] if isinstance(names,str) else names):
        for m in _mods():
            f=getattr(m,n,None)
            if callable(f):
                try:
                    r=f(*a,**k); 
                    if r is not None: return r
                except Exception as e: print('!! model',n,type(e).__name__,e)
    if str(names) not in MISS: MISS.add(str(names)); print('-- missing model',names)
    return None
def has(n): return n in PROPS or any(callable(getattr(m,n,None)) for m in _mods())
def pick(names):
    for n in ([names] if isinstance(names,str) else names):
        if n in PROPS: return n
    if str(names) not in MISS: MISS.add(str(names)); print('-- missing prop',names)
    return None

# --------------------------------------------------------------- shell surgery
def reshell(z,area,keep,mats=None):
    """take the generated shell of an area, keep only triangles where keep(centre,normal,mat) is True, optional material remap"""
    if area not in z.hide: z.hide.append(area)
    m=Mesh()
    for mat,v,f,u in _W.shell()[area]:
        T=v[f]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; k=keep(T.mean(1),n,mat); mt=(mats or {}).get(mat,mat)
        if k.any(): m.add(mt,v,f[k],u*tile(mat)/tile(mt))
    z.shell(m,area)
class Holes:
    """collects round holes to punch out of shells"""
    def __init__(s): s.h=[]
    def add(s,p,n,r,depth=.45): s.h.append((np.array(p,float),np.array(n,float),r,depth))
    def keep(s,c):
        k=np.ones(len(c),bool)
        for p,n,r,d in s.h: q=c-p; a=q@n; k&=~((np.linalg.norm(q-a[:,None]*n,axis=1)<r)&(np.abs(a)<d))
        return k

# --------------------------------------------------------------- projection helpers
def floor_decal(z,mat,x,q,w,d=None,yaw=0,h=.014,area=None,y=None):
    d=w if d is None else d; nu,nv=max(1,int(w/.3)),max(1,int(d/.3)); a=area or area_at(x,q) or z.ids[0]
    m=quad(mat,(-w/2,0,d/2),(w/2,0,d/2),(w/2,0,-d/2),(-w/2,0,-d/2),nu,nv,uv='fit').rot(0,yaw,0).move(x,0,q); y0=(AREAS[a]['y']+.9) if not AREAS[a].get('river') else .6
    def f(v):
        o=v.copy(); o[:,1]=y0; ok,hp,hn,_=rays(o,np.repeat([[0,-1.,0]],len(o),0),6); v=v.copy(); v[:,1]=np.where(ok,hp[:,1],0)+h; return v
    z.put(m.map(f) if y is None else m.move(0,y+h,0),0,0,0,area=a)
def wall_decal(z,mat,x,y,q,yaw_from,w,hh=None,off=.012,roll=0,area=None):
    """picture glued on the wall you meet when walking from x,q in direction yaw_from (0=+z, 90=+x)"""
    hh=w if hh is None else hh; d=np.array([math.sin(math.radians(yaw_from)),0,math.cos(math.radians(yaw_from))]); s=np.array([-d[2],0,d[0]])*-1.; s=np.cross([0,1.,0],-d); c=np.array([x,y,q],float); a=math.radians(roll); u=s*math.cos(a)+np.array([0,math.sin(a),0]); v=-s*math.sin(a)+np.array([0,math.cos(a),0])
    m=quad(mat,c-u*w/2-v*hh/2,c+u*w/2-v*hh/2,c+u*w/2+v*hh/2,c-u*w/2+v*hh/2,max(1,int(w/.3)),max(1,int(hh/.3)),uv='fit')
    def f(V): ok,hp,hn,dd=rays(V,np.repeat(d[None],len(V),0),9); t=np.where(ok,np.linalg.norm(hp-V,axis=1),np.nan); t=np.where(np.isnan(t),np.nanmedian(t),t); t=np.clip(t,np.median(t)-.3,np.median(t)+.3); return V+d*(t[:,None]-off)
    z.put(m.map(f),0,0,0,area=area or area_at(x,q))
def wall_at(x,y,q,yaw_from,maxd=20):
    d=np.array([[math.sin(math.radians(yaw_from)),0,math.cos(math.radians(yaw_from))]]); ok,hp,hn,_=rays(np.array([[x,y,q]],float),d,maxd)
    return (hp[0],hn[0]) if ok[0] else (None,None)
def tube_between(mat,a,b,r,sag=0.,n=8,seg=5):
    a=np.array(a,float);b=np.array(b,float);t=np.linspace(0,1,n)[:,None]; p=a+(b-a)*t; p[:,1]-=sag*4*(t*(1-t))[:,0]; return tube(mat,p,r,seg)
def puddle(z,x,q,rx,rz,y,mat='water_still',seed=0,area=None,n=22):
    """irregular still sheet of water at height y"""
    a=np.linspace(0,2*math.pi,n,endpoint=False); k=1+.18*noise3(np.stack([np.cos(a)*1.5+seed*3.3,np.sin(a)*1.5,a*0],1)); X=np.cos(a)*rx*k;Z=np.sin(a)*rz*k; V=[[0,0,0]]; F=[]
    for s in (.5,1.): V+=[[u*s,0,w*s] for u,w in zip(X,Z)]
    for j in range(n): i=(j+1)%n; F+=[[0,1+i,1+j],[1+j,1+i,1+n+i],[1+j,1+n+i,1+n+j]]
    V=np.array(V,float); t=tile(mat); z.put(Mesh().add(mat,V,F,V[:,[0,2]]/t),x,y,q,area=area)

# --------------------------------------------------------------- wall holes (a43)
def rock_hole(r=.17,depth=.5,seed=0,rim=.30,mat='cave_wall',tall=1.25):
    """a natural hole with a swollen lip. wall plane z=0, faces +z, centre at the origin. inside floor is flat-ish at y=-r*.8"""
    s=seed*5.7; R=r+rim
    def f(p):
        q=p.copy(); q[:,1]=q[:,1]/tall; rad=np.linalg.norm(q[:,:2],axis=1); w=noise3(np.stack([p[:,0]*3+s,p[:,1]*3,p[:,2]*2],1))
        lip=smax(rad-(R*(1+.22*w)),np.abs(p[:,2]+.02)-(.045+.10*np.exp(-((rad-r*1.25)/(r*.75))**2)),.09)
        tun=sd_capsule(q,(0,0,-depth),(0,0,.0),r+.07,r+.09); solid=smin(lip,tun,.07)
        c=sd_capsule(q*np.array([1,1,1]),(.03*w[0],-.0,-depth+.05),(0,0,.4),r*.86,r*1.02)-0; c=smax(c,-(p[:,1]+r*.80*tall)+0.,.03)
        return smax(solid,-c,.035)-.028*fbm(p*7+s,3)
    m=sculpt(mat,f,[-R*1.35,-R*1.35*tall,-depth-.2],[R*1.35,R*1.35*tall,.22],res=.045,tris=520)
    v,F,u=m.parts[mat]; T=v[F]; c=T.mean(1); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); rad=np.hypot(c[:,0],c[:,1]/tall); k=~((c[:,2]<-.10)&((n[:,:2]*c[:,:2]).sum(1)>0)&(rad>r*.95)); k&=~((c[:,2]<-.04)&(n[:,2]<0)&(rad>r*1.0)) 
    return Mesh().add(mat,v,F[k],u)

# --------------------------------------------------------------- ledge along a polyline
def ledge_path(P3,w=.72,thick=.8,seed=0,mat='cave_wet',tris=5200,wall=None):
    """walkable shelf following 3D points (top surface). w=width"""
    P3=np.array(P3,float); Q=spline(P3,max(8,len(P3)*6)); out=Mesh(); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q[:,[0,2]],axis=0),axis=1))]); nseg=max(1,int(round(L[-1]/3.2))); s=seed*3.1
    def f(p):
        d=np.full(len(p),1e9); y=np.zeros(len(p)); 
        for a,b in zip(Q,Q[1:]):
            ab=(b-a)[[0,2]]; q=p[:,[0,2]]-a[[0,2]]; t=np.clip((q@ab)/(ab@ab+1e-9),0,1); e=np.linalg.norm(q-t[:,None]*ab,axis=1); k=e<d; d=np.where(k,e,d); y=np.where(k,a[1]+(b[1]-a[1])*t,y)
        n=fbm(p*np.array([1.7,1.7,1.7])+s,4); below=np.clip((y-p[:,1])/thick,0,1.4); side=d-(w/2*(1.05-.62*below**1.4))-.13*n*(.35+below); top=p[:,1]-y-.022*noise3(p*4+s)-.02*fbm(p*8+s,2); return smax(smax(side,top,.07),y-thick-p[:,1],.12)
    for i in range(nseg):
        a,b=L[-1]*i/nseg,L[-1]*(i+1)/nseg; k=(L>=a-1.2)&(L<=b+1.2); q=Q[k]; lo=q.min(0)-[w,thick+.2,w]; hi=q.max(0)+[w,.15,w]
        m=sculpt(mat,f,lo,hi,res=.085,tris=100000); v,F,u=m.parts[mat]; c=v[F].mean(1)
        dd=np.stack([np.linalg.norm(c[:,[0,2]]-g,axis=1) for g in Q[:,[0,2]]],1).argmin(1); lc=L[dd]; kk=(lc>=a)&(lc<b+ (1e-6 if i<nseg-1 else 9)); out.add(mat,v,F[kk],u)
    v,F,u=out.parts[mat]; import fast_simplification as fs
    key=np.round(v*3000).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=v[fi]; F=inv.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    if len(F)>tris: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=3)
    V=np.asarray(V,float); return Mesh().add(mat,V,F,np.zeros((len(V),2))).boxuv()

# --------------------------------------------------------------- colossal things for the gorge
@lru_cache(None)
def lizard_colossus(tris=2600,mat='sandstone'):
    """giant carved lizard head: base y=0, looks to +z, about 1 unit = head height 1, snout length 1. scale it up"""
    def f(p):
        x=np.abs(p[:,0]); q=np.stack([x,p[:,1],p[:,2]],1)
        neck=sd_capsule(q,(0,.05,-.45),(0,.55,-.18),.42,.36); skull=sd_ellipsoid(q,(0,.66,.02),(.36,.30,.42)); d=smin(neck,skull,.12)
        up=sd_capsule(q*np.array([.82,1.25,1]),(0,.80,.20),(0,.72,.80),.20,.115); d=smin(d,up,.09)
        lo=sd_capsule(q*np.array([.85,1.5,1]),(0,.60,.10),(0,.60,.72),.17,.10); d=smin(d,lo,.05)
        d=smax(d,-(sd_box(q,(0,.505,.62),(.30,.035,.42),.02)),.02)                 # open mouth
        for i in range(9): zz=.30+i*.062; xx=.200-.0105*i; d=np.minimum(d,sd_capsule(q,(xx,.545,zz),(xx-.004,.495,zz+.004),.018,.004))
        for i in range(8): zz=.33+i*.062; xx=.185-.0105*i; d=np.minimum(d,sd_capsule(q,(xx,.470,zz),(xx,.515,zz+.004),.015,.004))
        eye=sd_sphere(q,(.285,.78,.14),.105); d=smin(d,eye,.03); d=smax(d,-(np.abs(np.linalg.norm(q-[.30,.785,.15],axis=1)-.088)-.008+(x<.33)*.03),.01); d=smin(d,sd_sphere(q,(.350,.785,.165),.045),.008)
        brow=sd_capsule(q,(.17,.90,.30),(.34,.88,-.02),.045,.06); d=smin(d,brow,.04)
        crest=sd_box(q,(0,.98,-.20),(.022,.20,.34),.02); crest=smax(crest,np.hypot((p[:,1]-.72)/1.0,(p[:,2]+.12)/1.15)-.46,.03); crest=crest-.012*np.abs(np.sin(np.arctan2(p[:,1]-.6,p[:,2]+.1)*15)); d=smin(d,crest,.03)
        d=smin(d,sd_capsule(q,(.05,.79,.80),(.055,.80,.85),.03),.02); d=smax(d,-sd_sphere(q,(.055,.80,.88),.022),.008)
        for i in range(5): a=i*.42; d=smin(d,sd_capsule(q,(.30+.02*i,.36-.07*i,-.10-.05*i),(.40+.015*i,.30-.09*i,-.26-.06*i),.032,.01),.02)       # frill spines
        sc=np.sin(p[:,0]*46+np.sin(p[:,1]*30))*np.sin(p[:,1]*46)*np.sin(p[:,2]*46); d=d-.006*sc*(p[:,1]>.1); d=d+.012*fbm(p*7,3); return smax(d,-p[:,1],.02)
    return sculpt(mat,f,[-.55,0,-.95],[.55,1.35,1.0],res=.024,tris=tris)
def big_column(h=5.,r=.45,seed=0,mat='sandstone',broken=False,seg=12):
    g=rs(seed); H=h*(g.uniform(.35,.6) if broken else 1); prof=[(r*1.5,0),(r*1.5,.18),(r*1.2,.26),(r*1.25,.4),(r*1.02,.5)]; n=max(2,int(H/1.1))
    for i in range(n): a=.5+(H-.5-(0 if broken else .6))*i/n; b=.5+(H-.5-(0 if broken else .6))*(i+1)/n; prof+=[(r*(1-.12*i/n)*.97,a+.02),(r*(1-.12*(i+.5)/n),(a+b)/2),(r*(1-.12*(i+1)/n)*.97,b-.02)]
    if not broken: prof+=[(r*1.0,H-.55),(r*1.35,H-.35),(r*1.45,H-.3),(r*1.45,H-.02),(0,H)]
    m=lathe(mat,prof,seg).jitter(.03,1.6,seed)
    if broken: m=m.map(lambda v:v-np.stack([v[:,0]*0,(v[:,1]>H-.9)*.5*(noise3(v*1.7+seed)+.6),v[:,0]*0],1))+rock(mat,r*.9,seed,60,.5).move(0,H-.5,0)
    return m
def stair_flight(w,n,rise,run,mat='sandstone',seed=0):
    """grand stair climbing towards -z, first riser at z=0"""
    m=Mesh(); g=rs(seed); t=tile(mat)
    for i in range(n):
        k=max(2,int(w/2.2)); e=np.linspace(-w/2,w/2,k+1)
        for a,b in zip(e,e[1:]): o=g.uniform(-.03,.02); m+=box(mat,b-a-.01,rise+.02,run+.12,.03).move((a+b)/2,i*rise+o,-i*run-run/2)
    return m
def brazier(r=.24,h=.95,seed=0,mat='bronze',legs=3,fire=True,coal='coal'):
    """three-legged fire bowl with a rim of lizard claws; flame cards included. fire at y=h"""
    m=lathe(mat,[(0,h-.17),(r*.45,h-.16),(r*.82,h-.09),(r*1.0,h-.005),(r*1.10,h),(r*1.10,h+.022),(r*.96,h+.022),(r*.80,h-.06),(0,h-.07)],14)
    for i in range(legs):
        a=2*math.pi*i/legs+.3; c,s=math.cos(a),math.sin(a); m+=tube(mat,spline([(c*r*.75,h-.12,s*r*.75),(c*r*1.05,h*.62,s*r*1.05),(c*r*.62,h*.30,s*r*.62),(c*r*1.05,.05,s*r*1.05),(c*r*1.35,.012,s*r*1.35)],11),[.020,.019,.018,.017,.016,.016,.016,.018,.022,.020,.010],6)
        for q in (-.35,0,.35): m+=tube(mat,[(c*r*1.05,.03,s*r*1.05),(math.cos(a+q)*r*1.42,.012,math.sin(a+q)*r*1.42)],[.013,.004],4)
        m+=sphere(mat,.024,6,4).move(c*r*1.1,h+.012,s*r*1.1)
    m+=tube(mat,[(math.cos(t)*r*.68,h*.32,math.sin(t)*r*.68) for t in np.linspace(0,2*math.pi,15)],.008,4,cap=False); g=rs(seed)
    for i in range(9): a=g.uniform(0,6.28); q=r*.72*math.sqrt(g.random()); m+=rock(coal if i%3 else 'ember',.05,i,24).move(math.cos(a)*q,h-.045,math.sin(a)*q)
    if fire: m+=join([card('fire_%d'%(i%4+1),r*2.0,r*2.6).move(0,h-.02,0).rot(0,60*i,0) for i in range(3)])
    return m

# --------------------------------------------------------------- bones, nest
def bone(L=.3,r=.012,mat='bone_old',seg=5):
    return tube(mat,[(-L/2,0,0),(-L*.40,0,0),(0,.02*L,0),(L*.40,0,0),(L/2,0,0)],[r*1.9,r*1.15,r*.85,r*1.15,r*1.9],seg)
def nest(R=1.5,seed=0,bones=95):
    """wide dish of river weed, driftwood and bones; inner floor at y~.10, rim ~.42 high"""
    g=rs(seed); b=Bag(); A=np.linspace(0,2*math.pi,37)
    prof=[(0,.07),(.35,.08),(.55,.13),(.70,.30),(.82,.40),(.92,.34),(1.04,.14),(1.12,-.03)]; V=[];U=[]
    for q,y in prof:
        for a in A: k=1+.07*math.sin(3*a+seed)+.05*math.sin(5*a+1); yy=y*(1+.30*math.sin(7*a+q*4)*.6+.25*noise3(np.array([[math.cos(a)*3,q*4,math.sin(a)*3]]))[0]) if y>0 else y; V.append([math.cos(a)*q*R*k,yy,math.sin(a)*q*R*k]); U.append([a*q*R/1.2,q*R/1.2])
    F=[]
    for i in range(len(prof)-1):
        for j in range(36): a=i*37+j; F+=[[a,a+1,a+38],[a,a+38,a+37]]
    b.add(Mesh().add('algae',V,F,U))
    for i in range(70):                                   # weed ropes woven round the rim
        a=g.uniform(0,6.28); L=g.uniform(.5,1.3); q=g.uniform(.66,1.02)*R; y=np.interp(q/R,[p[0] for p in prof],[p[1] for p in prof])+.02; t=np.linspace(0,L/q,7); w=g.uniform(-.10,.10); P=np.stack([np.cos(a+t)*(q+w*t/ (L/q)),y+.05*np.sin(t*9+i)+.015,np.sin(a+t)*(q+w*t/(L/q))],1); b.add(tube(['straw','moss','root_bark','algae'][i%4],P,[.005,.012,.015,.014,.014,.011,.004],4,False))
    for i in range(bones):
        a=g.uniform(0,6.28); q=g.uniform(.55,1.12)*R; y=max(.02,np.interp(q/R,[p[0] for p in prof],[p[1] for p in prof])); L=g.uniform(.12,.46); t=math.degrees(-a)+90+g.normal(0,32); b.add(bone(L,L*.036+.003).rot(g.uniform(0,90),0,g.normal(0,16)).rot(0,t,0).move(math.cos(a)*q,y+.03,math.sin(a)*q))
    for i in range(16): a=g.uniform(0,6.28); q=R*g.uniform(.8,1.1); b.add(tube('bark_oak',spline([(-.35,.0,0),(-.1,.05,.03),(.15,.02,-.03),(.38,.06,0)],6),[.016,.014,.011,.005],5).scale(g.uniform(.6,1.2)).rot(0,math.degrees(-a)+90+g.normal(0,25),g.normal(0,9)).move(math.cos(a)*q,.26,math.sin(a)*q))
    for i in range(20): a=g.uniform(0,6.28); q=R*g.uniform(.86,1.05); b.add(card('riverweed',.34,.5).move(0,-.05,0).rot(g.uniform(35,80),0,0).rot(0,90-math.degrees(a)+g.normal(0,20),0).move(math.cos(a)*q,.30,math.sin(a)*q))
    return b.mesh()
def shed_skin(L=1.7,seed=0,mat='skin_fish'):
    """collapsed ghostly sheath a big lizard left behind"""
    g=rs(seed); n=22; P=spline([(-L/2,.05,0),(-L*.25,.07,.12),(0,.06,.02),(L*.25,.05,-.16),(L/2,.03,.05)],n); r=np.interp(np.linspace(0,1,n),[0,.12,.2,.35,.55,.7,1],[.05,.085,.06,.12,.10,.05,.01])*(1+.18*np.sin(np.arange(n)*2.1)); m=tube(mat,P,r,9,False).map(lambda v:v*[1,.42,1]+[0,.012,0]).jitter(.012,9,seed)
    for x,s in ((-.22,1),(-.22,-1),(.12,1),(.12,-1)): i=int((x+.5)*n); p=P[i]*[1,.4,1]; m+=tube(mat,spline([p,p+[.05,.01,s*.16],p+[.16,0,s*.26],p+[.20,-.01,s*.36]],7),[.035,.030,.024,.02,.016,.012,.004],6,False).map(lambda v:v*[1,.6,1]+[0,.01,0])
    return m
def fish_bones(L=.28,seed=0,mat='bone_old'):
    m=tube(mat,[(-L*.35,.012,0),(0,.02,0),(L*.4,.01,0)],[.005,.004,.002],4)
    for i in range(7): x=-L*.28+i*L*.09; h=L*(.17-.017*i); m+=tube(mat,[(x,.014,-h),(x+.012,.02,0),(x,.014,h)],[.0012,.0025,.0012],3)
    m+=lathe(mat,[(0,0),(.022,.01),(.026,.03),(.014,.06),(0,.07)],7).scale(L/.28).rot(0,0,90).scale(1,.6,1).move(-L*.33,.012,0); m+=prism(mat,[(L*.38,0),(L*.52,-L*.13),(L*.47,0),(L*.52,L*.13)],.004).move(0,.006,0); return m
def driftwood(L=1.2,seed=0):
    g=rs(seed); m=tube('wood_grey',spline([(-L/2,.05,0),(-L*.2,.09,.08),(L*.1,.06,-.05),(L/2,.12,.06)],12),np.interp(np.linspace(0,1,12),[0,.3,.7,1],[.035,.06,.045,.012])*(1+.12*g.normal(0,1,12)),7).jitter(.012,8,seed)
    for i in range(3): x=(-.25+.22*i)*L; s=(-1)**i; m+=tube('wood_grey',spline([(x,.08,0),(x+.08,.14,s*.10),(x+.20,.20+.05*i,s*.20)],6),[.025,.02,.016,.012,.008,.003],5)
    return m
def claw_print(w=.22,mat='decal_mud'): return decal(mat,w,w)
def print3(z,x,q,yaw,s=.16,area=None,depth=.004,mat='soil_black'):
    """three-toed footprint pressed in sand: thin dark wedges hugging the ground"""
    m=Mesh()
    for a in (-32,0,32): L=s*(1.15 if a==0 else .95); m+=quad(mat,(-.016,0,0),(.016,0,0),(.005,0,-L),(-.005,0,-L)).rot(0,-a,0)
    m+=quad(mat,(-.028,0,.05),(.028,0,.05),(.024,0,-.02),(-.024,0,-.02)); m=m.rot(0,-yaw,0); y=floor_y(x,q); m=m.move(x,0,q)
    def f(v): o=v.copy();o[:,1]=y+.5; ok,hp,hn,_=rays(o,np.repeat([[0,-1.,0]],len(o),0),2); v=v.copy(); v[:,1]=np.where(ok,hp[:,1],y)+.007; return v
    z.put(m.map(f),0,0,0,area=area)
# --------------------------------------------------------------- nets, poles
def fishing_net(a,b,sag=.35,h=1.25,drift=(0,0),n=9):
    """net curtain between two posts a,b (top points), belly pushed by the current (drift x,z)"""
    a=np.array(a,float);b=np.array(b,float); W=np.linalg.norm(b-a); V=[];U=[];F=[]; k=5
    for j in range(k+1):
        for i in range(n+1): s=i/n;t=j/k; p=a+(b-a)*s; e=math.sin(s*math.pi); V.append([p[0]+drift[0]*e*t**1.2,p[1]-sag*4*s*(1-s)*(1-t*.5)-h*t,p[2]+drift[1]*e*t**1.2]); U.append([s*W/1.0,1-t])
    for j in range(k):
        for i in range(n): q=j*(n+1)+i; F+=[[q,q+n+1,q+n+2],[q,q+n+2,q+1]]
    m=Mesh().add('net_fishing',V,F,U); top=np.array(V[:n+1]); m+=tube('rope',top,.011,5)
    for i in range(1,n): m+=sphere('wood_plank',.032,6,4).scale(1,.8,1).move(*(top[i]+[0,.01,0]))
    return m
def post(h=1.4,r=.045,seed=0,mat='wood_grey',lean=(3,2)):
    m=tube(mat,[(0,-.3,0),(.008,h*.4,.006),(0,h,0)],[r*1.05,r,r*.85],7).jitter(.006,7,seed); return (m+tube('rope',[(math.cos(a)*r*1.08,h-.10+.010*a/1.5,math.sin(a)*r*1.08) for a in np.linspace(0,18,26)],.007,4)).rot(lean[0],0,lean[1])
# --------------------------------------------------------------- triangle diet
SLIM={'stalactite','cave_wet','cave_wall','moss','sandstone','obsidian','statue_dark','statue_stone','bronze','bone_old','bone','algae','rock_slime','mud_floor','leather_old','ember','coal','moss_glow','river_bed'}
def slim(m,ratio=.5,uv=1.,minf=60,boxed=True):
    """weld + quadric decimation per material, box-projected UVs (scaled by uv)"""
    import fast_simplification as fs; o=Mesh()
    for k,(v,f,u) in m.parts.items():
        if k not in SLIM or len(f)<minf: o.add(k,v,f,u); continue
        key=np.round(v*2500).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=v[fi]; F=inv.ravel()[f]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        try: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-ratio,agg=4)
        except Exception as e: print('slim',k,e); o.add(k,v,f,u); continue
        q=Mesh().add(k,np.asarray(V,float),F,np.zeros((len(V),2))).boxuv(); vv,ff,uu=q.parts[k]; o.add(k,vv,ff,uu*uv)
    return o
