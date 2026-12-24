"""The undead (kit 2): Jorg the wight (a32), seven river ghouls (a18), the crawling man (a19), the buried robber (a29), the shadow gardener (a28).
Book: ghouls are grotesque, animalistic undead humans, silent until they strike, claws and bite; here sodden corpses in river weed, naked otherwise, rended."""
from creatures.anim import *
Z3=np.zeros(3)
def lerp(a,b,t): return A(a,float)*(1-t)+A(b,float)*t
# ============================================================ small makers
def ribbon(pts,w,nrm=(0,0,1),n=8,tw=0.,ph=0.,wav=.25,th=.0012):
    """two-sided strip along a spline: weed, hair, rags, straps"""
    P=spline([A(v,float) for v in pts],n); n=len(P); u=np.linspace(0,1,n); w=np.interp(u,np.linspace(0,1,len(np.atleast_1d(w))),np.atleast_1d(w))*(1+wav*np.sin(11*u+ph*3)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    S=np.cross(T,A(nrm,float)); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; N=np.cross(S,T); a=(tw*u+ph)[:,None]; S,N=S*np.cos(a)+N*np.sin(a),N*np.cos(a)-S*np.sin(a); m=Mesh()
    for s in (1,-1):
        V=np.vstack([P-S*w[:,None]+N*th*s,P+S*w[:,None]+N*th*s]); F=[]
        for i in range(n-1): F+=[[i,i+n,i+n+1],[i,i+n+1,i+1]]
        m.add('x',V,F if s>0 else [f[::-1] for f in F],np.zeros((2*n,2)))
    return m
def blade(o,d,side,st,t=.004):
    """diamond section along d: st=[(distance,left width,right width),...]"""
    o,d,side=A(o,float),unit(d),unit(side); side=unit(side-d*(side@d)); N=np.cross(side,d); V=[];F=[]
    for q in st: x,a,b=q[:3]; k=min(1,(a+b)/.02); V+=[o+d*x+side*a,o+d*x+side*(a-b)*.5+N*t*k,o+d*x-side*b,o+d*x+side*(a-b)*.5-N*t*k]
    for i in range(len(st)-1):
        for j in range(4): a,b=i*4+j,i*4+(j+1)%4; F+=[[a,b,b+4],[a,b+4,a+4]]
    e=(len(st)-1)*4; F+=[[0,2,1],[0,3,2],[e,e+1,e+2],[e,e+2,e+3]]; m=Mesh().add('x',V,F,np.zeros((len(V),2)))
    v0=A(V); c=v0.mean(0); f=A(F); nn=np.cross(v0[f[:,1]]-v0[f[:,0]],v0[f[:,2]]-v0[f[:,0]]); s=(nn*(v0[f].mean(1)-A([o+d*((q-o)@d) for q in v0[f].mean(1)]))).sum(); return m if s>0 else m.flip()
def plate(o,X,Y,poly,th=.006):
    """flat star-shaped plate from a 2d outline (x,y)"""
    o,X,Y=A(o,float),unit(X),unit(Y); N=np.cross(X,Y); q=A(poly,float); 
    if (q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()<0: q=q[::-1]
    n=len(q); R=o+q[:,:1]*X+q[:,1:]*Y; C=R.mean(0); V=np.vstack([R+N*th/2,[C+N*th/2],R-N*th/2,[C-N*th/2]]); F=[]
    for i in range(n): j=(i+1)%n; F+=[[i,j,n],[j+n+1,i+n+1,2*n+1],[i,i+n+1,j+n+1],[i,j+n+1,j]]
    return Mesh().add('x',V,F,np.zeros((len(V),2)))
def ring(o,ax,r,w,n=12,k=5,wob=0.,sx=1.,front=(0,0,1)):
    B=np.stack([unit(np.cross(ax,front)),unit(ax),unit(np.cross(unit(np.cross(ax,front)),ax))],1); a=np.linspace(0,2*np.pi,n+1); return tube('x',A([(r*sx*math.sin(t),wob*math.sin(3*t),r*math.cos(t)) for t in a])@B.T+A(o,float),w,k,cap=False)
# ============================================================ how they move
def lie(P,st,k,face=0,arms=((0,62,10),(0,38,26)),head=(0,26,0),sit=0.):
    c=P.c; H=c.H; m=1 if face else -1; hy=c.h('hips')[1]; z=dict(st); z['pose']={b:tuple(A(v,float)*(1-k)) for b,v in st.get('pose',{}).items()}; f=st.get('arm',(0,12,18))
    for s,a in zip('lr',arms): z['arm_'+s]=tuple(lerp(st.get('arm_'+s,f),a,k))
    stand(P,z); P.move('hips',0,-(hy-.095*H)*k,-m*-.0*k); P.rot('hips',m*87*k); P.rot('spine',-m*3*k+sit*42); P.rot('chest',sit*24); P.rot('head',head[0]*k-sit*20,head[1]*k,head[2]*k)
    if 'leg_l' not in c.limbs: return P
    for s,x in (('l',1),('r',-1)):
        an=c.h('foot_'+s); L=np.linalg.norm(c.h('shin_'+s)-c.h('thigh_'+s))+np.linalg.norm(an-c.h('shin_'+s)); T=A([an[0]*(1.5 if x>0 else 1.05),.055*H,-m*L*(.955 if x>0 else .88)]); q=ease(k); P.ik('leg_'+s,lerp(an,T,q)+A([0,.10*H*math.sin(math.pi*q),0]),pole=lerp((x*.12,0,1),(x*.8,-m*.7,.1),q),end=(m*62*q,0,0))
    return P
def hands_at(P,s,off,pole=None,end=None): x=1 if s=='l' else -1; S=P.world('uparm_'+s)[1]; P.ik('arm_'+s,A([S[0]*.6,0,S[2]])+A([x*off[0],off[1],off[2]]),pole=pole or (x*1,.7,-.4),end=end or (-48,0,0))
def crawl(c,st,T=1.05,reach=.17,low=.13,name='crawl',lame=0.,head=(-42,0,0),roll=9,legs=True):
    H=c.H; hy=c.h('hips')[1]
    def f(P,t,u):
        for b,v in st.get('pose',{}).items():
            if b in('jaw','head'): P.rot(b,*v)
        w=wave(u); P.move('hips',.02*H*w,-(hy-low*H),-.30*H); P.rot('hips',78,8*w,roll*w); P.rot('spine',-13,0,-6*w); P.rot('chest',-14,0,-roll*w); P.rot('neck',-18); P.rot('head',head[0]+5*wave(u*2),12*w,0)
        for s,x,ph in (('l',1,0.),('r',-1,.5)):
            q=(u+ph)%1.; a=q/.62; b=(q-.62)/.38; z=reach*(1-2*a) if q<.62 else reach*(-1+2*ease(b)); y=.035 if q<.62 else .035+.10*math.sin(math.pi*b); hands_at(P,s,(.13*H,y*H,(z+.10)*H))
            if legs and 'leg_l' in c.limbs: S=P.world('thigh_'+s)[1]; e=lame if x>0 else 0; P.ik('leg_'+s,A([S[0]+x*.07*H*(1-e),.05*H,S[2]-(.34+.08*wave(u,ph+.5)*(1-e)+.08*e)*H]),pole=(x*1,.25,.2),end=(66,0,0))
    clip(c,name,T,f,True,speed=2*reach*H/(.62*T),events={'step':0.,'step2':T/2})
def gallop(c,st,T=.52,stride=1.0,head=(-52,0,0),name='run'):
    H=c.H; hy=c.h('hips')[1]; 
    def f(P,t,u):
        for b,v in st.get('pose',{}).items():
            if b in('jaw',): P.rot(b,*v)
        w=wave(u); P.move('hips',0,-hy*(.40-.05*wave(u,.1)),-.22*H); P.rot('hips',64-8*w); P.rot('spine',2+16*w); P.rot('chest',4+10*w); P.rot('neck',-14); P.rot('head',head[0]-10*w)
        for s,x,ph in (('l',1,.0),('r',-1,.13)):
            q=(u+ph)%1.; d=.42; a=q/d; b=(q-d)/(1-d); z=stride*.36*(1-2*a) if q<d else stride*.36*(-1+2*ease(b)); y=.03 if q<d else .03+.13*math.sin(math.pi*b); hands_at(P,s,(.07*H,y*H,(z+.10)*H),pole=(x*.6,.4,-1))
            q=(u+ph+.55)%1.; a=q/d; b=(q-d)/(1-d); z=stride*.36*(1-2*a) if q<d else stride*.36*(-1+2*ease(b)); y=.0 if q<d else .10*math.sin(math.pi*b); P.foot('leg_'+s,x*.03,y*H,-.20*H+z*H*.55,18)
    clip(c,name,T,f,True,speed=stride*.72*H/(.42*T),events={'step':0.,'step2':T/2})
def rake(c,st,s='r',T=1.,w=.42,name='atk1',step_=.30,up=145,tw=32,low=.08,jaw=24):
    m=1 if s=='l' else -1; a,b='uparm_'+s,'forearm_'+s; o='l' if s=='r' else 'r'; L,R='leg_'+o+'>','leg_'+s+'>'; J=st.get('jawrest',0)
    K=[(0,{L:(0,0,0),R:(0,0,0)}),(w,{'hips@':(0,-low,-.05),'spine':(-12,m*tw,-m*8),'head':(4,-m*tw*.7,m*14),a:(-up,0,m*30),b:(-58,0,0),'uparm_'+o:(24,0,-m*14),'jaw':(jaw*.5,0,0),L:(0,.03,.02,-8),R:(0,0,-.08)}),(w+.16,{'hips@':(-m*.02,-low*1.6,.16),'spine':(30,-m*tw,m*6),'head':(-22,m*tw*.6,0),a:(-30,0,-m*28),b:(-6,0,0),'uparm_'+o:(34,0,-m*30),'jaw':(jaw,0,0),L:(0,0,step_),R:(0,0,-.08,18)},'snap'),(w+.34,{'hips@':(-m*.02,-low*1.6,.15),'spine':(32,-m*tw*1.15,m*8),'head':(-22,m*tw*.6,0),a:(-10,0,-m*36),b:(-4,0,0),'uparm_'+o:(34,0,-m*30),'jaw':(jaw*.4,0,0),L:(0,0,step_),R:(0,0,-.08,18)}),(T,{L:(0,0,0),R:(0,0,0)})]
    clip(c,name,T,lambda P,t,u:(stand(P,st),seq(P,t,K)),events={'hit':w+.12})
def lunge(c,st,T=1.25,w=.45,name='atk2',far=.50,jaw=44,shake=22,hop=.05):
    def f(P,t,u):
        stand(P,st); seq(P,t,[(0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(w,{'hips@':(0,-.20,-.14),'spine':(26,0,0),'head':(-34,0,12),'uparm_l':(38,0,22),'uparm_r':(38,0,-22),'forearm_l':(-50,0,0),'forearm_r':(-50,0,0),'jaw':(8,0,0),'leg_l>':(0,0,.02),'leg_r>':(0,0,-.10,14)}),(w+.18,{'hips@':(0,-.10+hop,far*.72),'spine':(26,0,0),'head':(-38,0,0),'uparm_l':(-88,0,-10),'uparm_r':(-88,0,10),'forearm_l':(-10,0,0),'forearm_r':(-10,0,0),'jaw':(jaw,0,0),'leg_l>':(0,0,far),'leg_r>':(0,.04,.06,34)},'snap'),(w+.26,{'hips@':(0,-.14,far*.75),'spine':(32,0,0),'head':(-18,0,0),'uparm_l':(-74,0,-24),'uparm_r':(-74,0,24),'forearm_l':(-62,0,0),'forearm_r':(-62,0,0),'jaw':(-4,0,0),'leg_l>':(0,0,far),'leg_r>':(0,.02,.05,34)},'snap'),(w+.55,{'hips@':(0,-.14,far*.70),'spine':(30,0,0),'head':(-14,0,0),'uparm_l':(-70,0,-24),'uparm_r':(-70,0,24),'forearm_l':(-70,0,0),'forearm_r':(-70,0,0),'jaw':(-2,0,0),'leg_l>':(0,0,far),'leg_r>':(0,.02,.05,34)}),(T,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)})]); 
        if w+.24<t<w+.6: k=math.sin((t-w-.24)/.36*math.pi); P.rot('head',0,shake*k*wave((t-w)*5.5),12*k*wave((t-w)*5.5,.2))
    clip(c,name,T,f,events={'hit':w+.18})
def dead(c,st,face=0,T=1.6,**kw):
    clip(c,'sig_playdead',3.,lambda P,t,u:(lie(P,st,1.,face,**kw),P.rot('hand_l',-26*max(0,wave(u,.1))**10),P.rot('jaw',6+3*wave(u))),True)
    def f(P,t,u):
        s=snap((u-.06)/.16)*(1-ease((u-.40)/.35)); k=1-ease((u-.30)/.52); a=ease((u-.30)/.2)*(1-ease((u-.70)/.28)); lie(P,st,k,face,sit=s*(1 if not face else -.8),**kw); P.rot('spine',26*a); P.rot('head',-30*s*(1-k)-16*a,24*wave(u*3)*a*.6,18*a); P.rot('jaw',34*max(s*.5,a))
        for q,m in (('l',1),('r',-1)): P.rot('uparm_'+q,-30*a if not face else -70*s*k,0,m*18*a)
    clip(c,'sig_rise',T,f,events={'voice':T*.12})
def ghoul_clips(c,st,face=0,run='reach',dk={},rk={},lk={},ck={},runst={}):
    st.setdefault('pose',{}); st['pose'].setdefault('jaw',(5,0,0))
    if run=='quad': biped_clips(c,**st); gallop(c,st,**runst)
    else:
        a={'reach':(74,10,14),'trail':(-58,20,8),'low':(30,36,40)}[run]; z=dict(st); z.update(arm=a,runlean=26); [z.pop(q,None) for q in('arm_l','arm_r')]; z.update(runst); biped_clips(c,**z); r=next(k for k in c.clips if k['name']=='run'); biped_clips(c,**st); c.clips=[r if k['name']=='run' else k for k in c.clips]
    crawl(c,st,**ck); dead(c,st,face,**dk); rake(c,st,**rk); lunge(c,st,**lk)
def twohand(P,st,t,K): stand(P,st); seq(P,t,K)
F0={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}
def nolegs(c):
    for b in ('thigh_l','thigh_r','shin_l','shin_r','foot_l','foot_r'): c.B(b)['skin']=False
def axrot(a,d): x,y,z=unit(a); d=math.radians(d); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return I3+math.sin(d)*K+(1-math.cos(d))*K@K
def sword(P,G,d,s=1.):
    """right hand carries the weapon so that its handle is at G and the blade points along d, exactly"""
    c=P.c; o,ax,f=c.grip('r'); a1=unit(d); S=P.world('uparm_r')[1]; f1=G-S+A([0,-.02,.06]); f1=unit(f1-a1*(f1@a1)); a0=unit(ax); f0=unit(f-a0*(f@a0)); Rw=np.stack([f1,a1,np.cross(f1,a1)],1)@np.stack([f0,a0,np.cross(f0,a0)],1).T
    P.ik('arm_r',G-Rw@(o-c.h('hand_r')),pole=(-1,-.55,-.35),keep=False); P.R['hand_r']=P.world('forearm_r')[0].T@Rw
def swordplay(P,t,K,gp,ax):
    """K=[(time,(x,y,z) from the shoulder | None = where the arm is anyway, blade direction,easing)]"""
    S=P.world('uparm_r')[1]; g0,d0=P.point('hand_r',gp),P.world('hand_r')[0]@ax; i=0
    while i<len(K)-2 and t>K[i+1][0]: i+=1
    a,b=K[i],K[i+1]; f={'snap':snap,'ease':ease,'lin':lin}[b[3] if len(b)>3 else 'ease']((t-a[0])/(b[0]-a[0])); g=lambda q:(g0,d0) if q[1] is None else (S+A(q[1],float),unit(q[2]))
    if a[1] is None and b[1] is None: return
    (ga,da),(gb,db)=g(a),g(b); m=math.acos(max(-1,min(1,da@db))); d=da if m<1e-3 else (da*math.sin((1-f)*m)+db*math.sin(f*m))/math.sin(m) if m<3.1 else unit(lerp(da,db,f)+A([0,.2,0])); sword(P,lerp(ga,gb,f)+A([0,0,.04])*math.sin(math.pi*f),d)
# ============================================================ kit 2: dead flesh
def nrmz(l): return np.clip(l/(l.mean()+1e-6),.35,1.8)
def rag(p,f=14,s=0): return noise3(p*f+s)*.6+noise3(p*f*2.7+s+5)*.4
def strip(P,N,W,th=.0010,ripple=.35,ph=0.):
    """two-sided ribbon with a normal per point; W half widths"""
    P=A(P); n=len(P); u=np.linspace(0,1,n); W=np.interp(u,np.linspace(0,1,len(W)),W)*(1+ripple*np.sin(17*u+ph)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=A(N)*1.; S=np.cross(T,N); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; N=np.cross(S,T); m=Mesh()
    for s in (1,-1):
        V=np.vstack([P-S*W[:,None]+N*th*s,P+S*W[:,None]+N*th*s]); F=[]
        for i in range(n-1): F+=[[i,i+n,i+n+1],[i,i+n+1,i+1]]
        m.add('x',V,F if s>0 else [f[::-1] for f in F],np.zeros((2*n,2)))
    return m
def ray(c,o,d,R=.20,w=.032,off=0.):
    """where a line from o along d leaves the body, + normal"""
    X=c._hum['X']; vs=c._bv if hasattr(c,'_bv') else None
    if vs is None: vs=c._bv=np.unique(c._hum['b']['f_body'])
    X,N=X[vs],c._hum['N'][vs]; o,d=A(o,float),unit(d); r=X-o; a=r@d; q=np.linalg.norm(r-a[:,None]*d,axis=1); ok=(a>0)&(a<R); s=np.where(ok,a-q*q*14-(q>w)*(q-w)*8,-9); i=np.argsort(-s)[:4]; k=np.maximum(1e-3,.045-q[i]); k=k/k.sum(); D=(a[i]*k).sum(); return o+d*(D+off),unit((N[i]*k[:,None]).sum(0))
def P_weed(seed=0,a='#46562a',b='#161d0c',brown='#3c3015',f=.26):
    def g(p,n,k): h=nrmz(lum(photo(p,n,'riverweed',f))); q=mix(b,a,np.clip(.42*h+.5*nz(p,9,seed),0,1)); q=mix(q,brown,step(.0,.4,nz(p,6,seed+3))*.7); q=mix(q,'#8a9a52',step(.55,.85,nz(p,55,seed+1))*.35); return q*h[:,None]**.6,np.clip(.72+.25*nz(p,20,seed),.4,.95)
    return g
def P_flesh(seed=0,a='#7c2a24',b='#1c0a0a',fat='#a08a62'):
    def g(p,n,k): h=nrmz(lum(photo(p,n,'flesh_raw',.16))); q=mix(tint(photo(p,n,'flesh_raw',.16),a,.45),b,np.clip(.35-1.4*k.cav+.8*nz(p,24,seed)+.7*(1-k.ao),0,1)); q=mix(q,fat,step(.25,.55,nz(p,38,seed+2))*.45); return q,np.clip(.72+.2*nz(p,40,seed),.4,.95)
    return g
class Hole:
    """a rended wound: takes the skin away and puts a wet crater (with ribs or a bone) behind it"""
    def __init__(s,pr,bone,t,d,a,b,ang=0,kind='meat',depth=.034,seed=0,off=(0,0,0)):
        o=pr.at(bone,t)+A(off,float); q,N=ray(pr,o,d); N=unit(N+unit(d)*.5); s.o,s.N,s.a,s.b,s.kind,s.D,s.seed,s.bone=q,N,a,b,kind,depth,seed,bone; Y=unit(A([0,1,0])-N*N[1]) if abs(N[1])<.9 else unit(A([0,0,1])-N*N[2]); X=np.cross(Y,N); r=math.radians(ang); s.X,s.Y=X*math.cos(r)+Y*math.sin(r),Y*math.cos(r)-X*math.sin(r)
        V=pr._hum['X'][pr._bv]-q; u,v,w=V@s.X,V@s.Y,V@N; ok=(np.hypot(u/a,v/b)<1.9)&(np.abs(w)<.07)&(pr._hum['N'][pr._bv]@N>.1); M=lambda u,v:np.stack([u*0+1,u,v,u*u,u*v,v*v],1); s.q=np.linalg.lstsq(np.vstack([M(u[ok],v[ok]),np.diag([1e-3,.01,.01,.02,.02,.02])]),np.concatenate([w[ok],np.zeros(6)]),rcond=None)[0]; s.M=M
    def uvw(s,p): V=p-s.o; u,v,w=V@s.X,V@s.Y,V@s.N; return u,v,w-s.M(u,v)@s.q
    def rr(s,p): u,v,w=s.uvw(p); a=np.arctan2(v/s.b,u/s.a); return np.hypot(u/s.a,v/s.b)*(1+.16*np.sin(a*3+s.seed)+.10*np.sin(a*7+s.seed*2)),w
    def hide(s,p): r,w=s.rr(p); return (r<1.0)&(np.abs(w)<.05)
    def build(s,c,name,fl=None):
        R=max(s.a,s.b)*1.5+.02
        def f(p):
            u,v,w=s.uvw(p); r,_=s.rr(p); n=.0035*nz(p,45,s.seed)+.002*nz(p,110,s.seed); bowl=np.abs(w+s.D*np.clip(1-r*r,-.1,1)+n)-.0055; bowl=np.maximum(bowl,(r-1.12)*min(s.a,s.b)); lip=np.hypot((r-1.03)*min(s.a,s.b)*.8,w-.0005)-.0062-.004*noise3(p*40+s.seed); d=smin(bowl,lip,.006)
            if s.kind=='ribs':
                for i in range(-2,3):
                    y=i*.031+.004; dd=np.hypot(v-y-.30*u-.8*u*u,(w+.013+.008*(i%2))*1.25)-.0068; dd=np.maximum(dd,(r-1.05)*min(s.a,s.b)); 
                    if i in(1,-2): dd=np.maximum(dd,-(np.abs(u-.012*i)-.014-.004*noise3(p*70)))
                    d=np.minimum(d,dd)
            if s.kind=='bone': dd=np.maximum(np.hypot(u,w+s.D*.55)-.0105-.003*np.abs(v/s.b)**2,(r-1.0)*min(s.a,s.b)); d=smin(d,dd,.003)
            return d*.8
        F=P_flesh(s.seed)
        def pf(p,n,k):
            u,v,w=s.uvw(p); r,_=s.rr(p); q,g=F(p,n,k); q=mix(q,'#0e0606',step(.45,1.,-w/s.D)*.75); q=mix(q,'#5c4a44',step(.98,1.10,r)*.55)
            if s.kind=='ribs':
                m=np.zeros(len(p),bool)
                for i in range(-2,3): m|=np.hypot(v-i*.031-.004-.30*u-.8*u*u,(w+.013+.008*(i%2))*1.25)<.0088
                q=np.where((m&(r<1.02))[:,None],mix(c_bone(p,n,s.seed,'#cdbd92','#7a4a30'),'#5a1a14',step(.1,.5,nz(p,30,s.seed))*.6),q)
            if s.kind=='bone': q=np.where(((np.hypot(u,w+s.D*.55)<.0135)&(r<.97))[:,None],mix(c_bone(p,n,s.seed,'#cdbd92','#7a4a30'),'#5a1a14',step(.2,.6,nz(p,30,s.seed))*.5),q)
            return q,g
        near=[b for b in (s.bone,)+{'chest':('spine',),'spine':('chest','hips'),'hips':('spine','thigh_l','thigh_r'),'neck':('chest','head'),'thigh_l':('hips',),'thigh_r':('hips',),'uparm_l':('chest',),'uparm_r':('chest',)}.get(s.bone,())]
        c.part(name,f,s.o-R,s.o+R,.0052,1700 if s.kind=='ribs' else 1100,fl or pf,bones=near,p=5,dens=1.4)
def ribs_h(c,p):
    """height of rib relief on the rib cage"""
    o=c.at('chest',.35); q=p-o; f=A([0,0,1.]); y=q[:,1]+.32*np.abs(q[:,0])-.25*q[:,2]; m=step(-.17,-.12,q[:,1])*step(.14,.06,q[:,1])*step(.30,.22,np.abs(q[:,0]))*step(.012,.05,np.abs(q[:,0])); return np.sin(y*2*np.pi/.036)*m
def dead(c,pt,drain='#8d9488',k1=.72,livid='#54465a',rot='#2c2a18',mud='#2a2416',veins='#31424a',W=(),gash=(),blood=.6,wet=.45,ribs=1.,mouth=1.,hands='#5d5a50',seed=0,scalp=None,extra=None,mudy=.35,k=1.,lids='#2e1e2a',rotk=.5):
    """paint + bump of a corpse on top of the skin photo. gash=[(a,b,width)] claw marks"""
    ey=(pt['eye_l']+pt['eye_r'])/2; mo=pt['mouth']; hw=c.h('hand_l'),c.h('hand_r'); H=c.H; sym_e=lambda p:np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); gash=[(A(a,float),A(b,float),w) for a,b,w in gash]
    def gd(p): 
        d=np.full(len(p),9.); 
        for i,(a,b,w) in enumerate(gash): d=np.minimum(d,cap(p+.004*np.stack([nz(p,40,i),nz(p,40,i+9),nz(p,40,i+5)],1),a,b,w,w*.25))
        return d
    def f(p,n,q):
        l=nrmz(lum(q.skin)); r=mix(q.skin,tint(q.skin,drain,1.),k1)*(.86+.22*nz(p,120,seed)+.10*nz(p,30,seed+1))[:,None]; g=np.full(len(p),wet)
        r=mix(r,col(livid)*l[:,None]*1.05,step(-.05,.5,nz(p,4.2,seed+2)+.35*nz(p,13,seed)-.25*n[:,1]-.4*n[:,2]*0)*.62); r=mix(r,'#a39a72',step(.25,.6,nz(p,5.5,seed+7))*.28)
        vn=np.abs(nz(p*[1,.75,1],8.5,seed+3)+.42*nz(p,21,seed+4)); vm=step(-.15,.25,nz(p,3.3,seed+6)); r=mix(r,veins,step(.060,.012,vn)*vm*.62)
        r=mix(r,rot,step(.18,.55,nz(p,6.5,seed+8)+.55*nz(p,23,seed+9))*rotk*1.3); r=mix(r,'#1a1410',step(.48,.75,nz(p,6.5,seed+8)+.55*nz(p,23,seed+9))*rotk)
        r=mix(r,'#33222a',np.clip(-q.cav*1.5,0,.65)); 
        if ribs: r=r*(1+.16*ribs*ribs_h(c,p))[:,None]
        e=np.linalg.norm((sym_e(p)-sym_e(ey[None]+A([[pt['eye_l'][0],0,0]])))/A([1.25,1,1.6]),axis=1); r=mix(r,lids,step(.036*k,.014*k,e)*.80)
        m=np.linalg.norm((p-mo)/A([1.5,1,1.4]),axis=1)-.006*nz(p,60,seed); r=mix(r,'#3a1a20',step(.030*k,.012*k,m)*.75*mouth); dr=step(.02,-.01,p[:,1]-mo[1])*step(.045*k,.012*k,np.abs(p[:,0]-mo[0])+.012*nz(p*[1,.2,1],45,seed))*step(-.30*k,-.02,p[:,1]-mo[1])*step(-.03,.0,p[:,2]-mo[2]+.10); r=mix(r,'#2c0c0a',dr*(.45+.5*step(-.1,.3,nz(p*[1,.15,1],60,seed)))*blood); g=np.maximum(g,dr*.8*blood)
        for hd in hw: d=np.linalg.norm(p-hd,axis=1); a=step(.10,.0,(d-.02)*0+np.maximum(0,0*d))*0; side=(p[:,0]>0)==(hd[0]>0); s=side*np.clip(((p-hd)@unit(c.t('hand_l' if hd[0]>0 else 'hand_r')-hd)+.09)/.16,0,1); r=mix(r,col(hands)*l[:,None],s*.72); r=mix(r,'#2a2420',step(.0,-.25,q.cav)*s*.6)
        ft=step(.16,.03,p[:,1]); r=mix(r,col(hands)*l[:,None]*.9,ft*.6)
        for w in W: rr,ww=w.rr(p); ok=np.abs(ww)<.06; r=mix(r,'#35141a',step(1.75,1.05,rr+.35*nz(p,22,seed))*ok*.80); r=mix(r,'#120708',step(1.22,1.02,rr)*ok*.7); u,v,_=w.uvw(p); run=step(.9,.2,np.abs(u)/w.a+.5*nz(p*[1,.12,1],50,seed))*(v<0)*step(-w.b*4.5,-w.b*.6,v)*ok; r=mix(r,'#2e0d0b',run*.62*blood); g=np.maximum(g,run*.7*blood)
        if gash:
            d=gd(p); r=mix(r,'#45202a',step(.022,.0,d+.008*nz(p,30,seed))*.7); fl=photo(p,n,'flesh_raw',.12); r=np.where((d<.0)[:,None],mix(tint(fl,'#8a2a22',.5),'#160606',np.clip(-d/.007,0,1)*.7),r); g=np.where(d<0,.85,g)
        r=mix(r,mud,step(mudy*H,.0,p[:,1]+.10*nz(p,7,seed+5))*.62*step(-.5,.3,nz(p,11,seed+12))); r=mix(r,tint(photo(p,n,'mud_floor',.4),mud,.6),step(.30,.62,nz(p,8,seed+13)-.5*n[:,2]*0-.5*q.cav)*.55)
        dw=step(.30,.68,noise3(p*[60,3.2,60]+seed)); r=r*(1-.22*dw)[:,None]; g=np.clip(g+.35*dw+.18*nz(p,34,seed),.12,.95)
        if scalp is not None: r=scalp(p,n,q,r)
        if extra: r,g=extra(p,n,q,r,g)
        return r,g
    def bp(p):
        h=.0032*ribs*ribs_h(c,p)+.0009*nz(p,150,seed)+.0012*nz(p,42,seed); vn=np.abs(nz(p*[1,.75,1],8.5,seed+3)+.42*nz(p,21,seed+4)); h=h+.0011*step(.07,.0,vn)*step(-.15,.25,nz(p,3.3,seed+6))
        for s in 'lr': hd=c.h('hand_'+s); d=unit(c.t('hand_'+s)-hd); a=(p-hd)@d; on=((p[:,0]>0)==(hd[0]>0))*step(-.06,.02,a); h=h+.0010*on*np.sin((a+.004*nz(p,40,seed))*2*np.pi/.0085)                     # washerwoman's skin
        if gash: h=h-.006*step(.002,-.006,gd(p))+.002*step(.010,.002,np.abs(gd(p)-.004))
        return h
    return f,bp
def fangs(c,pt,n=15,L=.016,seed=0,skew=.35,cols=('#c4b47e','#4e3816'),low=1.,span=82):
    """too many teeth: a second, longer, crooked row in front of the human one"""
    b=c._hum['b']; X=c._hum['X']; g=np.random.default_rng(seed); 
    for gn,bn,sg in (('helper-upper-teeth','head',-1),('helper-lower-teeth','jaw',1)):
        V=X[np.unique(b['f_'+gn])]; z0=V[:,2].min()+.35*(V[:,2].max()-V[:,2].min()); a=np.degrees(np.arctan2(V[:,0],V[:,2]-z0)); rr=np.hypot(V[:,0],V[:,2]-z0); P,D,Ls=[],[],[]
        for t in np.linspace(-span,span,n):
            q=np.abs(a-t)<11; 
            if not q.any(): continue
            R=rr[q].max(); y=V[q][rr[q]>R-.004][:,1]; yb=y.max() if sg<0 else y.min(); r_=math.radians(t+g.normal()*2.5); P.append([R*1.03*math.sin(r_),yb*.7+y.mean()*.3,z0+R*1.03*math.cos(r_)]); D.append([.35*skew*g.normal()+.25*math.sin(r_),sg,.35*skew*g.normal()+.20*math.cos(r_)]); Ls.append(L*(.6+.9*g.random())*(1.45 if 14<abs(t)<34 else 1)*(1 if sg<0 else low)+.006)
        c.mesh('fang_'+bn,spikes(A(P),A([unit(d) for d in D]),A(Ls),L*.19,seed=seed+1),lambda p,n_,k:(mix(cols[0],cols[1],np.clip(.4+.8*nz(p,80,seed)-k.cav,0,1)),.65),rigid=bn,dens=.9)
def drool(c,pt,n=3,seed=0,L=.07,color='#b9b6a0'):
    g=np.random.default_rng(seed); m=Mesh(); a=pt['mouth']+A([0,-.012,.004]); c.bone('drool','jaw',a,a-[0,L,0],.01,spring=(.10,.2,1.),skin=False)
    for i in range(n): x=(g.random()-.5)*.034; l=L*(.4+.8*g.random()); q=a+A([x,0,-abs(x)*.5]); m+=tube('x',[q,q-[0,l*.4,0],q-[0,l*.85,0],q-[0,l,0]],[.0022,.0009,.0011,.0024],5)
    c.mesh('drool',m,lambda p,n_,k:(mix(color,'#5a2018',step(.0,.5,nz(p,60,seed))*.6),.97),rigid='drool',dens=.6)
def wethair(c,pt,L=.25,n=26,cols=('#2a2418','#0c0a07'),seed=0,a0=-170,a1=170,top=.10,w=.0060,k=1.,lo=.035,fall=.75,skip=None,back=1.):
    """thin wet strands plastered over the scalp, then hanging"""
    g=np.random.default_rng(seed); ey=(pt['eye_l']+pt['eye_r'])/2; C=A([0,ey[1]+.022*k,-.026*k+ey[2]-.056]); G={'l':Mesh(),'r':Mesh(),'b':Mesh()}
    for sd,x,z in (('l',.085,-.03),('r',-.085,-.03),('b',0,-.11)): q=C+A([x,-.03,z])*k; c.bone('hair_'+sd,'head',q,q-[0,max(.08,L*.8),0],.02,spring=(.16,.2,1.),skin=False)
    for i in range(n):
        t=math.radians(a0+(a1-a0)*(i+.8*g.random())/n)
        if skip and skip(math.degrees(t)): continue
        s,z=math.sin(t),math.cos(t); s,z=s,z; P=[];N=[]; e0=math.degrees(math.acos(min(1,top/.12)))*g.uniform(.75,1.15) if top<.12 else g.uniform(2,30); wob=g.normal()*.10
        for e in np.linspace(max(4,e0),94,7): r=math.radians(e); tt=t+wob*(e/90)**2; d=A([math.sin(r)*math.sin(tt),math.cos(r),math.sin(r)*math.cos(tt)]); q,nn=ray(c,C,d,.17*k,.030,.0022+.0015*g.random()); P.append(q); N.append(unit(nn+d))
        l=L*g.uniform(.55,1.1)*(fall if z>.3 else 1); q=P[-1]; o=A([s*.012,0,z*.012-.01*back]); P+=[q+o-[0,l*.33,0],q+o*1.3-[0,l*.66,0]+A([g.normal(),0,g.normal()])*.008,q+o*1.2-[0,l,0]+A([g.normal(),0,g.normal()])*.014]; N+=[N[-1]]*3
        sd='l' if s>.6 and z>-.75 else 'r' if s<-.6 and z>-.75 else 'b'; G[sd]+=strip(spline([A(q) for q in P],15),A(spline([A(q) for q in N],15)),[w*.6,w,w*1.1,w*.8,w*.15],ripple=.25,ph=i)
    pa=lambda p,n_,k_:(mix(cols[0],cols[1],np.clip(.4+.9*nz(p*[1,.15,1],95,seed),0,1)),.8)
    for sd,m in G.items():
        if m.parts: c.mesh('hair_'+sd,m,pa,bones=['head','hair_'+sd],p=4,dens=.8)
    def scalp(p,n_,q,r):
        v=(p-C)/k; hy=np.where(v[:,2]>.045,.050+.15*np.clip(v[:,2]-.045,0,1),np.where(v[:,2]>-.02,.005,-.055)); m=step(-.012,.016,v[:,1]-hy+.010*nz(p,40,seed))*(np.linalg.norm(v,axis=1)<.22); 
        if skip is not None: m=m*~np.vectorize(skip)(np.degrees(np.arctan2(v[:,0],v[:,2])))
        return mix(r,mix(cols[0],cols[1],.5+.8*nz(p*[1,.25,1],70,seed)),m*step(-.25,.25,nz(p*[1,.3,1],45,seed+2)+.15)*.72)
    return scalp
def weed_wrap(c,bone,f0,f1,turns,ph=0.,w=.016,n=26,R=.10,off=.005,seed=0,name=None,P=None,bones=None,drop=.0):
    """a strand wound round a limb or the trunk, lying on the skin"""
    a,b=c.h(bone),c.t(bone); d=unit(b-a); x=unit(np.cross(d,[.13,.2,1.])); y=np.cross(d,x); L=np.linalg.norm(b-a); Q,N=[],[]
    for i in range(n): u=i/(n-1); t=ph+u*2*np.pi*turns; dv=x*math.cos(t)+y*math.sin(t); q,nn=ray(c,a+d*L*(f0+(f1-f0)*u),dv,R,.035,off+.003*math.sin(i*1.9+seed)); Q.append(q); N.append(unit(nn+dv))
    Q=A(Q); Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4+A(N)[1:-1]*.002; return strip(Q,N,[w*.3,w,w*.8,w*1.1,w*.9,w*.2],ph=seed)
def weed_hang(c,name,parent,a,L,w=.012,n=3,seed=0,out=(0,0,1),P=None,spring=(.14,.14,1.)):
    g=np.random.default_rng(seed+77); a=A(a,float); out=unit(out); c.bone(name,parent,a,a-[0,L,0],.02,spring=spring,skin=False); m=Mesh(); s=unit(np.cross([0,1,0],out))
    for i in range(n): x=s*(i-(n-1)/2)*w*1.5; l=L*g.uniform(.55,1.05); q=[a+x+A([0,.01,0]),a+x*1.1+out*.008-[0,l*.3,0],a+x*1.3+out*.004+s*g.normal()*.01-[0,l*.65,0],a+x*1.2+s*g.normal()*.02-[0,l,0]]; m+=strip(spline(q,9),[unit(out+s*.5*g.normal())]*9,[w*.7,w,w*1.1,w*.7,w*.1],ph=i*2.1+seed)
    c.mesh(name,m,P or P_weed(seed),bones=[parent,name],p=4,dens=.8)
def weed_cloth(c,y0,y1,P,name='weedcloth',bl=('hips','thigh_l','thigh_r','spine'),off=.010,seed=0,frag=.05,extra=None):
    """the matted weed that covers what has to be covered: torn hem, strand relief"""
    st=lambda p:np.sin(p[:,1]*150+6*nz(p,9,seed)+p[:,0]*40)*.5+np.sin(p[:,0]*130+p[:,2]*110+5*nz(p,7,seed+1))*.5
    def pa(p,n,k): r,g=P(p,n,k); s=st(p); return mix(r*(1+.35*s)[:,None],'#0a0d06',step(-.35,-.8,s)*.7),g
    rg=lambda p,n,w:np.minimum(np.minimum(y1+.018*rag(p,16,seed)-p[:,1],p[:,1]-(y0+frag*rag(p,20,seed+3)+frag*.6*np.sin(p[:,0]*60+p[:,2]*45))),(w(list(bl))-.5)*.12)
    dress(c,name,rg if extra is None else (lambda p,n,w:np.minimum(rg(p,n,w),extra(p,n,w))),off=off,push=lambda p,n:.006*nz(p,22,seed)+.004,paint=pa,bump=lambda p:.004*st(p),sub=0)
def eyes(c,pt,look=(0,0,1),**kw):
    d=dict(iris='#aeb6ae',white='#b4b09a',pupil='round',psize=.16,veins=1.3); d.update(kw)
    for s in 'lr': c.eye(s,pt['eye_r_']*1.0,pos=pt['eye_'+s],look=look,**d)
def exprs(**k): return {('expression/units/caucasian/'+a.replace('_','-')):v for a,v in k.items()}
