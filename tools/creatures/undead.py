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
def playdead(c,st,face=0,T=1.6,**kw):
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
    crawl(c,st,**ck); playdead(c,st,face,**dk); rake(c,st,**rk); lunge(c,st,**lk)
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
def P_weed(seed=0,a='#4c5230',b='#14180d',brown='#40301a',f=.20):
    """river weed: wet dark strands, olive to brown, slime in the light"""
    def g(p,n,k):
        h=nrmz(lum(photo(p*A([1,.42,1]),n,'algae',f))); s_=nz(p*[1,.10,1],62,seed)+.6*nz(p*[1,.16,1],130,seed+2); q=mix(b,a,np.clip(.40*h+.55*s_+.25*nz(p,9,seed),0,1)); q=mix(q,brown,step(-.05,.35,nz(p*[1,.3,1],8,seed+3))*.75); q=mix(q,'#87905a',step(.45,.9,s_)*.45); q=mix(q,'#080a06',step(-.25,-.7,s_)*.8); return q*h[:,None]**.5,np.clip(.24+.2*nz(p,20,seed),.08,.40)
    return g
def P_flesh(seed=0,a='#7c2a24',b='#1c0a0a',fat='#a08a62'):
    def g(p,n,k): h=nrmz(lum(photo(p,n,'flesh_raw',.16))); q=mix(tint(photo(p,n,'flesh_raw',.16),a,.45),b,np.clip(.35-1.4*k.cav+.8*nz(p,24,seed)+.7*(1-k.ao),0,1)); q=mix(q,fat,step(.25,.55,nz(p,38,seed+2))*.45); return q,np.clip(.44+.2*nz(p,40,seed),.2,.6)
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
            if s.kind=='teeth':
                for i in range(-3,4): q=np.stack([u,v,w],1); x=i*.0078; d=np.minimum(d,np.minimum(cap(q,A([x,.017,-.006]),A([x+.001*(i%2),.0015,-.0045]),.0044,.0024),cap(q,A([x+.003,-.016,-.007]),A([x+.003,-.0015-.002*(i%2),-.005]),.0042,.0022)))
            if s.kind=='bone': dd=np.maximum(np.hypot(u,w+s.D*.55)-.0105-.003*np.abs(v/s.b)**2,(r-1.0)*min(s.a,s.b)); d=smin(d,dd,.003)
            return d*.8
        F=P_flesh(s.seed)
        def pf(p,n,k):
            q_=k; u,v,w=s.uvw(p); r,_=s.rr(p); q,g=F(p,n,k); q=mix(q,'#0e0606',step(.45,1.,-w/s.D)*.75); q=mix(q,'#5c4a44',step(.98,1.10,r)*.55)
            if s.kind=='ribs':
                m=np.zeros(len(p),bool)
                for i in range(-2,3): m|=np.hypot(v-i*.031-.004-.30*u-.8*u*u,(w+.013+.008*(i%2))*1.25)<.0088
                q=np.where((m&(r<1.02))[:,None],mix(c_bone(p,n,s.seed,'#cdbd92','#7a4a30'),'#5a1a14',step(.1,.5,nz(p,30,s.seed))*.6),q)
            if s.kind=='teeth': m=(np.abs(v)<.017)&(w>-.0115)&(w<.0)&(np.abs(u)<.030)&(r<1.0); q=np.where(m[:,None],mix(mix('#b8a670','#4e3414',np.clip(.35+nz(p,70,s.seed)-q_.cav,0,1)),'#4a1210',step(.008,.017,np.abs(v))*.8),q)
            if s.kind=='bone': q=np.where(((np.hypot(u,w+s.D*.55)<.0135)&(r<.97))[:,None],mix(c_bone(p,n,s.seed,'#cdbd92','#7a4a30'),'#5a1a14',step(.2,.6,nz(p,30,s.seed))*.5),q)
            return q,g
        near=[b for b in (s.bone,)+{'chest':('spine',),'spine':('chest','hips'),'hips':('spine','thigh_l','thigh_r'),'neck':('chest','head'),'head':('jaw',),'thigh_l':('hips',),'thigh_r':('hips',),'uparm_l':('chest',),'uparm_r':('chest',)}.get(s.bone,())]
        c.part(name,f,s.o-R,s.o+R,.0052,1500 if s.kind=='ribs' else 750,fl or pf,bones=near,p=5,dens=1.4)
def ribs_h(c,p):
    """height of rib relief on the rib cage"""
    o=c.at('chest',.35); q=p-o; f=A([0,0,1.]); y=q[:,1]+.32*np.abs(q[:,0])-.25*q[:,2]; m=step(-.17,-.12,q[:,1])*step(.14,.06,q[:,1])*step(.19,.12,np.abs(q[:,0]))*step(.012,.05,np.abs(q[:,0]))*np.clip(.65+.9*nz(p,9,2),.15,1.1); return np.sin((y+.006*nz(p,14,5))*2*np.pi/.036)*m
def dead(c,pt,drain='#8d9488',k1=.72,livid='#54465a',rot='#2c2a18',mud='#2a2416',veins='#31424a',W=(),gash=(),blood=.6,wet=.45,ribs=1.,mouth=1.,hands='#5d5a50',seed=0,scalp=None,extra=None,mudy=.35,k=1.,lids='#2e1e2a',rotk=.5,glow=None):
    """paint + bump of a corpse on top of the skin photo. gash=[(a,b,width)] claw marks"""
    ey=(pt['eye_l']+pt['eye_r'])/2; mo=pt['mouth']; hw=c.h('hand_l'),c.h('hand_r'); H=c.H; sym_e=lambda p:np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); gash=[(A(g_[0],float),g_[-1]) if len(g_)==2 else (A([g_[0],g_[1]],float),g_[2]) for g_ in gash]
    def gd(p): 
        d=np.full(len(p),9.); 
        for i,(Q,w) in enumerate(gash):
            z=p+.004*np.stack([nz(p,40,i),nz(p,40,i+9),nz(p,40,i+5)],1); n_=len(Q)-1; W_=w*np.sin(np.linspace(.35,2.95,n_+1))**.7
            for j in range(n_): d=np.minimum(d,cap(z,Q[j],Q[j+1],W_[j],W_[j+1]))
        return d
    def f(p,n,q):
        l=nrmz(lum(q.skin)); r=mix(q.skin,tint(q.skin,drain,1.),k1)*(.94+.07*nz(p,120,seed)+.10*nz(p,30,seed+1))[:,None]; g=np.full(len(p),wet)
        r=mix(r,col(livid)*l[:,None]*1.05,step(-.05,.5,nz(p,4.2,seed+2)+.35*nz(p,13,seed)-.25*n[:,1]-.4*n[:,2]*0)*.62); r=mix(r,'#a39a72',step(.25,.6,nz(p,5.5,seed+7))*.28)
        vn=np.abs(nz(p*[1,.75,1],8.5,seed+3)+.42*nz(p,21,seed+4)); vm=step(-.15,.25,nz(p,3.3,seed+6)); r=mix(r,veins,step(.060,.012,vn)*vm*.62)
        r=mix(r,rot,step(.18,.55,nz(p,6.5,seed+8)+.55*nz(p,23,seed+9))*rotk*1.3); r=mix(r,'#1a1410',step(.48,.75,nz(p,6.5,seed+8)+.55*nz(p,23,seed+9))*rotk)
        fm=getattr(q,'form',None); fm=np.zeros((len(p),3)) if fm is None else fm; r=mix(r,'#5c3a34',np.clip(-q.cav*.9-fm[:,1]*.8,0,.45)); r=mix(r,'#2a1a20',np.clip(-q.cav*1.5-.2-fm[:,0]*.6,0,.70)); r=mix(r,np.clip(r*1.18+[.02,.025,.03],0,1),np.clip(fm[:,1]*.9+q.cav*.5,0,.5)); r=mix(r,r*[.90,1.0,1.10],step(-.1,.8,n[:,1])*.7)
        
        if ribs: r=r*(.84+.10*ribs*ribs_h(c,p))[:,None]
        e=np.linalg.norm((sym_e(p)-sym_e(ey[None]+A([[pt['eye_l'][0],0,0]])))/A([1.25,1,1.6]),axis=1); r=mix(r,lids,step(.036*k,.014*k,e)*.80)
        m=np.linalg.norm((p-mo)/A([1.5,1,1.4]),axis=1)-.006*nz(p,60,seed); r=mix(r,'#3a1a20',step(.030*k,.012*k,m)*.75*mouth); dr=step(.02,-.01,p[:,1]-mo[1])*step(.045*k,.012*k,np.abs(p[:,0]-mo[0])+.012*nz(p*[1,.2,1],45,seed))*step(-.30*k,-.02,p[:,1]-mo[1])*step(-.03,.0,p[:,2]-mo[2]+.10); r=mix(r,'#2c0c0a',dr*(.45+.5*step(-.1,.3,nz(p*[1,.15,1],60,seed)))*blood); g=np.maximum(g,dr*.8*blood)
        for hd in hw: d=np.linalg.norm(p-hd,axis=1); side=(p[:,0]>0)==(hd[0]>0); s=side*(np.linalg.norm(p-hd,axis=1)<.26)*np.clip(((p-hd)@unit(c.t('hand_l' if hd[0]>0 else 'hand_r')-hd)+.09)/.16,0,1); r=mix(r,col(hands)*l[:,None],s*.72); r=mix(r,'#2a2420',step(.0,-.25,q.cav)*s*.6)
        ft=step(.16,.03,p[:,1]); r=mix(r,col(hands)*l[:,None]*.9,ft*.6)
        for w in W: rr,ww=w.rr(p); ok=np.abs(ww)<.06; r=mix(r,'#35141a',step(1.75,1.05,rr+.35*nz(p,22,seed))*ok*.80); r=mix(r,'#120708',step(1.22,1.02,rr)*ok*.7); u,v,_=w.uvw(p); run=step(.9,.2,np.abs(u)/w.a+.5*nz(p*[1,.12,1],50,seed))*(v<0)*step(-w.b*4.5,-w.b*.6,v)*ok; r=mix(r,'#2e0d0b',run*.62*blood); g=np.maximum(g,run*.7*blood)
        if gash:
            d=gd(p); r=mix(r,'#45202a',step(.022,.0,d+.008*nz(p,30,seed))*.7); fl=photo(p,n,'flesh_raw',.12); r=np.where((d<.0)[:,None],mix(tint(fl,'#8a2a22',.5),'#160606',np.clip(-d/.007,0,1)*.7),r); g=np.where(d<0,.85,g)
        r=mix(r,mud,step(mudy*H,.0,p[:,1]+.10*nz(p,7,seed+5))*.62*step(-.5,.3,nz(p,11,seed+12))); r=mix(r,tint(photo(p,n,'mud_floor',.4),mud,.6),step(.30,.62,nz(p,8,seed+13)-.5*n[:,2]*0-.5*q.cav)*.55)
        dw=step(.30,.68,noise3(p*[60,3.2,60]+seed)); r=r*(1-.22*dw)[:,None]; g=np.clip(g+.35*dw+.18*nz(p,34,seed),.12,.95)
        if scalp is not None: r=scalp(p,n,q,r)
        if extra: r,g=extra(p,n,q,r,g)
        return (r,np.clip(g*.52,.05,.42)) if glow is None else (mix(r,glow,step(.032*k,.012*k,e)*.55),np.clip(g*.52,.05,.42),.30*step(.026*k,.012*k,e))
    def bp(p):
        h=.0026*ribs*ribs_h(c,p)+.0004*nz(p,150,seed)+.0012*nz(p,42,seed); vn=np.abs(nz(p*[1,.75,1],8.5,seed+3)+.42*nz(p,21,seed+4)); h=h+.0011*step(.07,.0,vn)*step(-.15,.25,nz(p,3.3,seed+6))
        for s in 'lr': hd=c.h('hand_'+s); d=unit(c.t('hand_'+s)-hd); a=(p-hd)@d; on=((p[:,0]>0)==(hd[0]>0))*(np.linalg.norm(p-hd,axis=1)<.24)*step(.02,.09,a); h=h+.0007*on*np.sin((a+.012*nz(p,30,seed))*2*np.pi/.0075)*step(-.2,.4,nz(p,26,seed))                     # washerwoman's skin
        if gash: h=h-.006*step(.002,-.006,gd(p))+.002*step(.010,.002,np.abs(gd(p)-.004))
        return h
    return f,bp
def crooked(c,pt,n=15,L=.016,seed=0,skew=.35,cols=('#c4b47e','#4e3816'),low=1.,span=82):
    """too many teeth: a second, longer, crooked row in front of the human one"""
    b=c._hum['b']; X=c._hum['X']; g=np.random.default_rng(seed); 
    for gn,bn,sg in (('helper-upper-teeth','head',-1),('helper-lower-teeth','jaw',1)):
        V=X[np.unique(b['f_'+gn])]; z0=V[:,2].min()+.35*(V[:,2].max()-V[:,2].min()); a=np.degrees(np.arctan2(V[:,0],V[:,2]-z0)); rr=np.hypot(V[:,0],V[:,2]-z0); P,D,Ls=[],[],[]
        for t in np.linspace(-span,span,n):
            q=np.abs(a-t)<11; 
            if not q.any(): continue
            R=rr[q].max(); y=V[q][rr[q]>R-.004][:,1]; yb=y.max() if sg<0 else y.min(); r_=math.radians(t+g.normal()*2.5); P.append([R*1.03*math.sin(r_),yb*.7+y.mean()*.3,z0+R*1.03*math.cos(r_)]); D.append([.35*skew*g.normal()+.25*math.sin(r_),sg,.35*skew*g.normal()+.20*math.cos(r_)]); Ls.append(L*(.6+.9*g.random())*(1.45 if 14<abs(t)<34 else 1)*(1 if sg<0 else low)+.006)
        c.mesh('fang_'+bn,spikes(A(P),A([unit(d) for d in D]),A(Ls),L*.24,seed=seed+1),lambda p,n_,k:(mix(cols[0],cols[1],np.clip(.4+.8*nz(p,80,seed)-k.cav,0,1)),.5),rigid=bn,dens=.9)
def drool(c,pt,n=3,seed=0,L=.07,color='#b9b6a0'):
    g=np.random.default_rng(seed); m=Mesh(); a=pt['mouth']+A([0,-.012,.004]); c.bone('drool','jaw',a,a-[0,L,0],.01,spring=(.10,.2,1.),skin=False)
    for i in range(n): x=(g.random()-.5)*.034; l=L*(.4+.8*g.random()); q=a+A([x,0,-abs(x)*.5]); m+=tube('x',[q,q-[0,l*.4,0],q-[0,l*.85,0],q-[0,l,0]],[.0022,.0009,.0011,.0024],5)
    c.mesh('drool',m,lambda p,n_,k:(mix(color,'#5a2018',step(.0,.5,nz(p,60,seed))*.6),.7),rigid='drool',dens=.6)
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
    pa=lambda p,n_,k_:(mix(cols[0],cols[1],np.clip(.4+.9*nz(p*[1,.15,1],95,seed),0,1)),.24)
    for sd,m in G.items():
        if m.parts: c.mesh('hair_'+sd,m,pa,bones=['head','hair_'+sd],p=4,dens=.8)
    def scalp(p,n_,q,r):
        v=(p-C)/k; hy=np.where(v[:,2]>.045,.050+.15*np.clip(v[:,2]-.045,0,1),np.where(v[:,2]>-.02,.005,-.055)); m=step(-.012,.016,v[:,1]-hy+.010*nz(p,40,seed))*(np.linalg.norm(v,axis=1)<.22); 
        if top<.12: e=np.degrees(np.arccos(np.clip(v[:,1]/(np.linalg.norm(v,axis=1)+1e-9),-1,1))); e1=math.degrees(math.acos(top/.12)); m=m*step(e1*.80,e1*.98,e+5*nz(p,40,seed))
        return mix(r,mix(cols[0],cols[1],.5+.8*nz(p*[1,.25,1],70,seed)),m*step(-.25,.25,nz(p*[1,.3,1],45,seed+2)+.15)*.72)
    return scalp
def wpath(c,bone,f0,f1,turns,ph=0.,n=26,R=.12,off=.005,seed=0):
    """a line wound round a limb or the trunk, lying on the skin: points, normals"""
    a,b=c.h(bone),c.t(bone); d=unit(b-a); x=unit(np.cross(d,[.13,.2,1.])); y=np.cross(d,x); L=np.linalg.norm(b-a); Q,N=[],[]
    for i in range(n): u=i/(n-1); t=ph+u*2*np.pi*turns; dv=x*math.cos(t)+y*math.sin(t); q,nn=ray(c,a+d*L*(f0+(f1-f0)*u),dv,R,.035,off+.003*math.sin(i*1.9+seed)); Q.append(q); N.append(unit(nn+dv))
    Q=A(Q); Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4+A(N)[1:-1]*.002; return Q,A(N)
def weed_wrap(c,bone,f0,f1,turns,ph=0.,w=.016,seed=0,**k): Q,N=wpath(c,bone,f0,f1,turns,ph,seed=seed,**k); return strip(Q,N,[w*.3,w,w*.8,w*1.1,w*.9,w*.2],ph=seed)
def weed_hang(c,name,parent,a,L,w=.012,n=3,seed=0,out=(0,0,1),P=None,spring=(.14,.14,1.)):
    g=np.random.default_rng(seed+77); a=A(a,float); out=unit(out); c.bone(name,parent,a,a-[0,L,0],.02,spring=spring,skin=False); m=Mesh(); s=unit(np.cross([0,1,0],out))
    for i in range(n): x=s*(i-(n-1)/2)*w*1.5; l=L*g.uniform(.55,1.05); q=[a+x+A([0,.01,0]),a+x*1.1+out*.008-[0,l*.3,0],a+x*1.3+out*.004+s*g.normal()*.01-[0,l*.65,0],a+x*1.2+s*g.normal()*.02-[0,l,0]]; m+=strip(spline(q,9),[unit(out+s*.5*g.normal())]*9,[w*.7,w,w*1.1,w*.7,w*.1],ph=i*2.1+seed)
    c.mesh(name,m,P or P_weed(seed),bones=[parent,name],p=4,dens=.8)
def weed_cloth(c,y0,y1,P,name='weedcloth',bl=('hips','thigh_l','thigh_r','spine'),off=.010,seed=0,frag=.05,skirt=False):
    """the matted weed that covers what has to be covered: strands, holes, torn hem. skirt = hangs free of the legs"""
    st=lambda p:nz(p*[1,.10,1],62,seed)+.6*nz(p*[1,.16,1],130,seed+2); fr=lambda p:y0+frag*1.6*nz(p*[1,.02,1],26,seed+3)+frag*.8*nz(p*[1,.02,1],70,seed+4)
    rg=lambda p,n,w:np.minimum(np.minimum(y1+.022*rag(p,16,seed)-p[:,1],p[:,1]-fr(p)),(w(list(bl))-.5)*.12 if not skirt else .05+.05*rag(p*A([1,.25,1]),20,seed+6))
    dress(c,name,rg,off=off,push=lambda p,n:.007*nz(p*[1,.12,1],34,seed)-(.020*step(y1-.05,y0,p[:,1]) if skirt else 0),paint=P,bump=lambda p:.0065*st(p),sub=0,smooth=1,group='f_helper-skirt' if skirt else 'f_body')
def eyes(c,pt,look=(0,0,1),**kw):
    d=dict(iris='#aeb6ae',white='#b4b09a',pupil='round',psize=.16,veins=1.3); d.update(kw)
    for s in 'lr': c.eye(s,pt['eye_r_']*1.0,pos=pt['eye_'+s],look=look,**d)
def exprs(**k): return {('expression/units/caucasian/'+a.replace('_','-')):v for a,v in k.items()}
def flesh_part(c,P,B,k=.4): c.parts[0].update(paint=P,bump=B,photok=k,shade=1.)
# ============================================================ a32: Jorg the Defiler
def mail(p,n,s=.0125,seed=0,rust=.55):
    """riveted rings, projected on the dominant plane"""
    m=np.abs(n); ax=np.argmax(m*A([1,.8,1]),axis=1); x=np.where(ax==0,p[:,2],p[:,0]); y=np.where(ax==1,p[:,2],p[:,1]); best=np.full(len(p),9.)
    for ox,oy in ((0,0),(.5,.5)): a=(x/s+ox)%1-.5; b=(y/s+oy)%1-.5; best=np.minimum(best,np.abs(np.hypot(a,b*1.12)-.36))
    w=step(.17,.05,best); q=mix('#0b0807',c_metal(p,n,'#8b8d8c','#7a3c1a',rust,seed)*nrmz(lum(photo(p,n,'iron_rust',.3)))[:,None],w); q=mix(q,'#6a3414',step(.05,.45,nz(p,8,seed+4)+.4*nz(p,30,seed))*w*.6); return q,.10+.34*w
def jorg():
    """BOOK: wight, head smashed, brainless skull cavity exposed; glowing blue eyes, evil gaze; rusted chainmail nearly disintegrated; pale blue sword (serpents along the blade); necklace of gold and ruby shaped as a snake. In life he defied Kezek, in death he serves.
    OURS: champion of the White League. A big lean swordsman gone dry and blue; a mace opened his head, the skull rim still stands; long white hair below it; the mail hangs from one shoulder and in a fringe round his hips"""
    kw=dict(H=2.0,gender=1,age=.72,muscle=.82,weight=.22,hunch=6,neckf=5,armdown=60,elbow=16,stance=4,toeout=14,curl_l=.42,curl_r=1.,mouth=.12,prop={'hand':1.08,'finger':(1.10,.92),'torso':(1,1.02),'neck':(1.08,1.),'thigh':(1.02,.94),'shin':(1.04,.95)},
        face={'head/head-invertedtriangular':.6,'head/head-fat-decr':1.,'cheek/*-cheek-volume-decr':1.5,'cheek/*-cheek-bones-incr':1.2,'cheek/*-cheek-inner-decr':1.,'nose/nose-hump-incr':1.2,'nose/nose-scale-vert-incr':.5,'nose/nose-volume-decr':.7,'chin/chin-prominent-incr':.8,'chin/chin-width-incr':.6,'mouth/mouth-upperlip-volume-decr':1.,'mouth/mouth-lowerlip-volume-decr':1.,'mouth/mouth-angles-down':.7,'eyes/*-eye-push1-in':.6,**exprs(eyebrows_left_down=1.,eyebrows_right_down=1.,mouth_retraction=.5,mouth_depression_retraction=.4)},skin='old_lightskinned_male_diffuse')
    pr=Creature('jorg_','j','undead','a',5,tex=2048); p0=human(pr,**kw); ey=(p0['eye_l']+p0['eye_r'])/2; k=(2.0-ey[1])/.119; C=A([0,ey[1]+.030*k,ey[2]-.083*k])
    def hole(p): u=(p-C)/k; a=np.arctan2(u[:,0],u[:,2]); return u@unit(A([-.34,1.,.16]))-.036-.012*np.sin(a*4+.6)-.007*np.sin(a*9+2)+.040*np.exp(-((a+.42)/.20)**2)-.030*np.exp(-((a-1.7)/.35)**2)-.008*nz(u,40,3)          # >0 is gone: a notch over the right eye, a horn of bone left on the left temple
    W=[Hole(pr,'chest',.36,(.42,-.05,.9),.056,.088,-24,'ribs',.040,3,off=(.030,0,0)),Hole(pr,'uparm_l',.42,(.8,.2,.5),.022,.050,14,'bone',.022,5),Hole(pr,'thigh_l',.45,(.5,0,1),.026,.060,-20,'meat',.018,7)]
    c=Creature('jorg','Jorg the Defiler','undead','a32',13,gore='ghoul',mass=95,tex=2048,weapon='azure serpent sword',note='Champion of the White League in life; in death he serves. Somebody emptied his skull. What moved in kept his manners and his sword.')
    pt=human(c,hide=lambda p:(p[:,1]<.24)|((p[:,1]<1.0)&(p[:,1]>.86)&(np.abs(p[:,0])<.24))|((hole(p)>-.004*k)&(p[:,1]>ey[1]+.012*k)&(np.linalg.norm(p-C,axis=1)<.2))|np.any([w.hide(p) for w in W],axis=0),**kw); at=lambda x,y,z:C+A([x,y,z])*k
    skh=wethair(c,pt,.36,46,('#a9aaa0','#4e504a'),4,48,312,top=.045,w=.0042,k=k,fall=1.)
    bn=lambda p,n,q:c_bone(p,n,7,'#b3a684','#4a3a28')
    def ex(p,n,q,r,g):
        h=hole(p)/k; near=(np.linalg.norm(p-C,axis=1)<.17*k)&(p[:,1]>ey[1]); m=step(-.030,-.006,h+.010*nz(p,45,2))*near; r=mix(r,'#5a2620',m*.8); r=mix(r,'#1c0a0a',step(-.010,.0,h)*near*.85); dr=near*step(.35,.7,noise3(p*[70,6,70]+3))*step(-.075,-.01,h); r=mix(r,'#2a0f0c',dr*.7)
        d=chain(p+.0025*np.stack([nz(p,60,1),nz(p,60,2),p[:,0]*0],1),[at(-.034,.05,.09),at(-.022,.022,.105),at(-.030,.004,.10),at(-.040,-.022,.085),at(-.046,-.050,.07)],[.0042,.0034,.0024,.0018,.0006],.002); r=mix(r,'#5a2a2a',step(.008,.001,d)*.45); r=mix(r,'#1a0708',step(.0022,-.0004,d)*.95); return r,g      # the split runs down through the brow
    P,B=dead(c,pt,'#76838e',.82,'#3e4256','#2b2a26','#2c2824','#26405e',W=W,gash=[(c.at('forearm_l',.2)+A([.03,0,.04]),c.at('forearm_l',.7)+A([.02,-.01,.04]),.006)],blood=.35,wet=.22,ribs=1.2,hands='#474a50',seed=11,scalp=skh,extra=ex,mudy=.12,k=k,lids='#121622',rotk=.55,glow='#2f7fe0'); flesh_part(c,P,B)
    for i,w in enumerate(W): w.build(c,f'wound{i}')
    RO=A([.0815,.095,.1125])                                                                    # the empty skull
    def sk(p):
        u=(p-C)/k; n=.0020*nz(u,45,2); o=ell(u,(0,.0,.0),RO*.985)+n; i=smax(ell(u,(0,.002,0),RO-.0125),(-.004+.004*nz(u,30,6))-u[:,1],.012); d=smax(o,-i,.002); h=hole(p)/k; jag=.005*nz(u,70,5)+.004; d=smax(d,(h-jag)*.7,.0012); fl=-.030+.034*step(.045,.075,u[:,2]); d=smax(d,fl-u[:,1],.002)
        rid=np.minimum(chain(u,[(0,.006,-.085),(0,.004,0),(0,.010,.080)],[.006,.004,.006],.004),chain(np.abs(u)*[1,0,0]+u*[0,1,1],[(.06,.006,-.01),(.03,.003,.02),(.006,.004,.03)],[.007,.005,.003],.004)); return smin(d,rid,.006)*k
    def skp(p,n,q):
        u=(p-C)/k; h=hole(p)/k; ins=ell(u,(0,.002,0),RO-.010)<0; r=mix(bn(p,n,q),'#6a3a2a',step(-.004,-.030,h)*.5); r=mix(r,'#2a1410',step(-.1,.5,nz(p,26,4))*.55); deep=step(.0,-.055,h)*ins; r=np.where(ins[:,None],mix(mix('#6a4438','#241012',np.clip(.4+nz(p,22,3)-q.cav,0,1)),'#0a0508',deep*.55),r); b=ins*step(.0,.06,u[:,2])*step(.030,-.004,u[:,1]); r=mix(r,'#2a62b0',b*.55); return r,np.where(ins,.35,.15),b*.30
    c.part('skull',sk,at(-.10,-.045,-.13),at(.10,.12,.13),.0040,3800,skp,rigid='head',flesh=False,dens=1.8,bump=lambda p:.0012*nz(p,90,2))
    for s,m in (('l',1),('r',-1)):                                                              # burning eyes: an ember in each socket, a lick of fire over the brow
        c.eye(s,pt['eye_r_'],pos=pt['eye_'+s],iris='#3aa0ff',white='#123a74',pupil='round',psize=.17,isize=.80,glow=1.,veins=0)
    crooked(c,pt,11,.007,3,.2,('#b8ab84','#4a3a20'),.8,70)
    hy=c.h('hips')[1]; ny=c.t('chest')[1]; ua=c.at('uparm_r',.78)                               # mail: from the right shoulder, falls to a fringe on the hips
    def reg(p,n,w): x=p[:,0]; y=p[:,1]; hem=y-(hy+.02+.05*rag(p,13,2)); diag=-.125+.42*np.clip(ny-.02-y,0,.5)-x*np.where(n[:,2]>-.2,1,.75)+.040*rag(p,15,8); low=step(hy+.13,hy+.06,y)*.2; arm=(w(['chest','spine','hips','uparm_r','neck'])-.5)*.12; sl=(p-ua)@unit(c.h('uparm_r')-ua)+.02*rag(p,18,1); return np.minimum.reduce([ny-.035-y,hem,np.maximum(diag,low),arm,np.where(w(['uparm_r'])>.4,sl,9.),.020+.085*rag(p,8.,21)+.06*step(.05,.12,-x-.02)*step(hy+.35,ny-.1,y)])
    mp=lambda p,n,q:mail(p,n,.0135,3,.5); mb=lambda p:.0032*(np.sin(p[:,0]*2*np.pi/.0135)*np.sin(p[:,1]*2*np.pi/.0135))+b_folds(p,.010,7)
    dress(c,'mail',reg,off=.013,paint=mp,bump=mb,thick=.006,smooth=2)
    dress(c,'mailskirt',lambda p,n,w:np.minimum.reduce([hy+.075-p[:,1],p[:,1]-(hy-.28+.16*rag(p,9,4)+.05*np.sin(p[:,0]*50)),.014+.11*rag(p,9,31)]),off=.004,push=lambda p,n:-.030*step(hy-.05,hy-.35,p[:,1]),paint=mp,bump=mb,group='f_helper-skirt',thick=.006)
    for i,(x,z,l) in enumerate(((-.19,.07,.10),(.10,.14,.13),(.17,-.02,.09))): q,nn=ray(c,A([0,hy+.05,c.h('hips')[2]]),A([x,0,z]),.3,.05,.03); weed_hang(c,f'ringstrip{i}','hips',q,l+.14,.010,3,i,nn,mp,spring=(.3,.3,1.))
    dress(c,'breeches',lambda p,n,w:np.minimum.reduce([hy+.06-p[:,1],p[:,1]-(.46+.12*rag(p,12,3)+.05*np.sin(p[:,0]*40)*step(0,.1,-p[:,0])),(w(['hips','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.12,.075+.09*rag(p,10,44)]),off=.012,smooth=8,push=lambda p,n:.012*step(.50,.62,p[:,1])*step(.95,.75,p[:,1])+.010*nz(p*[1,.3,1],14,3),bump=lambda p:b_folds(p,.016,7,(1,.55,1)),paint=lambda p,n,q:(mix(mix(tint(photo(p,n,'cloth_sack',.30),'#4a4d56',.8),'#1c1714',step(-.1,.5,nz(p,7,2)-q.cav)*.7),'#3a2c1c',step(.80,.50,p[:,1]+.1*nz(p,9))*.6),.07))
    dress(c,'belt',lambda p,n,w:np.minimum.reduce([hy+.088-p[:,1],p[:,1]-(hy+.045),(w(['hips','spine','thigh_l','thigh_r'])-.5)*.12]),off=.024,smooth=4,bump=None,paint=lambda p,n,q:(c_leather(p,n,'#5a3e28','#120b07',3),.2))
    dress(c,'boots',lambda p,n,w:np.minimum((w(['shin_l','shin_r','foot_l','foot_r'])-.5)*.12,.31+.05*rag(p,14,9)-p[:,1]),off=.010,push=lambda p,n:.006*step(.16,.30,p[:,1]),smooth=5,paint=lambda p,n,q:(mix(c_leather(p,n,'#54402c','#140d08',5),'#5c4a34',step(.2,.5,nz(p,14,3))*.5),.14),bump=lambda p:b_folds(p,.008,14,(1,1.5,1)))
    pl=lambda p,n,q:(mix(c_metal(p,n,'#7d8488','#6e3418',.44,9),'#c9a860',step(.55,.8,np.sin(p[:,1]*210))*step(.1,.4,nz(p,9,7))*.5),.42)
    dress(c,'greave',lambda p,n,w:np.minimum.reduce([.455+.02*rag(p,20,1)-p[:,1],p[:,1]-.11,(w('shin_r')-.5)*.12,n[:,2]+.25]),off=.020,smooth=4,paint=pl,bump=lambda p:.004*step(.012,.0,np.abs(p[:,0]-c.h('shin_r')[0])),thick=.004)
    a_,b_=c.h('forearm_r'),c.h('hand_r'); dress(c,'vambrace',lambda p,n,w:np.minimum.reduce([((p-a_)@unit(b_-a_))-.06,np.linalg.norm(b_-a_)*.93-((p-a_)@unit(b_-a_)),(w('forearm_r')-.4)*.12]),off=.012,smooth=4,paint=pl,bump=lambda p:.003*np.sin(((p-a_)@unit(b_-a_))*150),thick=.004)
    nb=c.t('chest')+A([0,-.012,.012]); W_=[];Nn=[]                                               # the snake: gold, rubies down its back, bites its own tail over his breastbone
    for t in np.linspace(0,2*np.pi,25)[:-1]: dv=A([math.sin(t),0,math.cos(t)]); f_=max(0,math.cos(t)); q,nn=ray(c,nb-A([0,.075*f_**1.3-.004,-.03*f_]),dv,.24,.040,.012); W_.append(q); Nn.append(unit(nn+dv*.5+A([0,.3,0])))
    W_=A(W_); W_=(np.roll(W_,1,0)+2*W_+np.roll(W_,-1,0))/4+A(Nn)*.004; Q=spline(list(W_)+[W_[0]+A([-.030,-.012,.012])],90); Q=Q+A([0,1,0])*(.0065*np.sin(np.linspace(0,44,len(Q))))[:,None]; u=np.linspace(0,1,len(Q)); rad=np.interp(u,[0,.03,.12,.5,.88,.93,.965,1],[.004,.008,.0125,.0160,.0130,.0135,.0220,.0100])
    sb=lambda p:np.sin(p[:,0]*620+p[:,1]*500)*np.sin(p[:,1]*620-p[:,2]*500); gold=lambda p,n,q:(mix(tint(photo(p,n,'gold',.16),'#d2a848',.85)*1.15,'#3a2208',np.clip(.05+.55*nz(p,50,2)-1.3*q.cav+.45*(sb(p)>.35),0,.85)),.5)
    c.mesh('snake',tube('x',Q,rad,8),gold,bones=['chest','neck'],p=4,dens=2.2,bump=lambda p:.0016*sb(p)); J=Mesh(); ruby=lambda p,n,q:(mix('#c8102a','#4a0410',np.clip(.4-n[:,1]*.6,0,1)),.7,np.full(len(p),.22))
    for j in range(6,82,6): nn=A(Nn)[int(round(u[j]*23))%24]; J+=sphere('x',.0062,7,5).move(0,-.0062,0).move(*(Q[j]+nn*rad[j]*.9))
    hd=Q[-4]; d_=unit(Q[-1]-Q[-6]); up=unit(A([0,.25,1])-d_*(A([0,.25,1])@d_)); sd_=np.cross(d_,up)
    for m in (1,-1): J+=sphere('x',.0042,6,4).move(0,-.0042,0).move(*(hd+up*.010+sd_*m*.0105))
    c.mesh('rubies',J,ruby,bones=['chest','neck'],p=4,dens=1.5); big=W_[0]+A([0,-.036,.012]); c.mesh('bigruby',sphere('x',.017,10,7).move(0,-.017,0).scale(1,1.25,.6).move(*big),ruby,bones=['chest'],dens=2); c.mesh('setting',ring(big,(0,0,1),.0165,.0038,14,5,sx=1.,front=(0,1,0)),gold,bones=['chest'],dens=1.5)
    o,ax,f=c.grip('r'); N=np.cross(ax,f); b0=o+ax*.075; L=1.04; X_=lambda p:((p-b0)@ax,(p-b0)@f,(p-b0)@N)                          # the azure sword: slender, two serpents twist along the blade
    def bl(p,n,q): x,y,z=X_(p); h=nrmz(lum(photo(p,n,'steel',.3))); e=step(.010,.018,np.abs(y)+.006*x); return mix('#7fa6c8','#e2f1fa',np.clip(e*.8+.25*nz(p,30)+.1,0,1))*h[:,None]**.5,np.full(len(p),.6),.12+.14*e
    c.mesh('blade',blade(b0,ax,f,[(0,.021,.021),(.05,.0225,.0225),(.35,.020,.020),(.75,.0165,.0165),(.93,.012,.012),(L,.0004,.0004)],.0060),bl,rigid='hand_r',dens=2.4,shade=.5); G=Mesh(); E_=Mesh(); xs=np.linspace(.0,.90,64)
    for m in (1,-1):
        ph=xs*2*np.pi/.150+(0 if m>0 else np.pi); A_=np.interp(xs,[0,.75,.90],[.0185,.0135,.004]); Qs=b0+xs[:,None]*ax+(A_*np.sin(ph))[:,None]*f+((.0078+.0035*np.interp(xs,[0,.9],[1,.2]))*np.cos(ph))[:,None]*N; G+=tube('x',Qs,np.interp(xs,[0,.7,.90],[.0046,.0034,.0006]),6)
        gd=[b0+f*m*.012,b0+f*m*.045-ax*.006,b0+f*m*.075+ax*.004,b0+f*m*.092+ax*.028,b0+f*m*.082+ax*.052,b0+f*m*.066+ax*.062]; G+=tube('x',spline(gd,20),np.interp(np.linspace(0,1,20),[0,.75,.88,1],[.0085,.0068,.0105,.0030]),7)
        for z in (1,-1): E_+=sphere('x',.0030,6,4).move(0,-.003,0).move(*(b0+f*m*.080+ax*.056+N*z*.0085))
    G+=tube('x',[b0-ax*.012,b0+ax*.004,b0+ax*.016],[.013,.017,.010],10)+sphere('x',.0175,9,7).move(0,-.0175,0).move(*(o-ax*.108)); an=lambda p:np.arctan2(X_(p)[2],X_(p)[1]); scl=lambda p:np.sin(X_(p)[0]*560+an(p)*3)*np.sin(X_(p)[0]*560-an(p)*3)
    c.mesh('serpents',G,lambda p,n,q:(mix(mix('#9fc6e4','#f0faff',.5+.6*nz(p,60)),'#24507e',np.clip(.3+.5*(scl(p)>.2)-q.cav,0,1)*.75),.5,np.full(len(p),.16)),rigid='hand_r',dens=2.,bump=lambda p:.0012*scl(p),shade=.6); c.mesh('serpent_eyes',E_,lambda p,n,q:(np.tile(col('#1f6cff'),(len(p),1)),.6,np.full(len(p),.9)),rigid='hand_r',shade=0)
    wr=lambda p:np.sin(X_(p)[0]*330+an(p)); c.mesh('grip',tube('x',[o-ax*.100,o-ax*.03,o+ax*.03,o+ax*.066],[.0125,.0150,.0145,.0125],10),lambda p,n,q:(mix(c_leather(p,n,'#2c3c54','#0a0e16',2),'#aab4bc',step(.80,.95,wr(p))),.25),rigid='hand_r',dens=1.5,bump=lambda p:.0015*wr(p))
    q,nn=ray(c,A([0,hy+.06,c.h('hips')[2]]),(1,0,.15),.3,.05,.035); d=unit(A([.10,-1,-.38])); c.bone('scabbard','hips',q,q+d*.8,.03,spring=(.35,.3,.6),skin=False); c.mesh('scabbard',tube('x',[q-d*.10,q,q+d*.5,q+d*.74,q+d*.80],[.024,.0235,.019,.015,.004],10,flat=.42),lambda p,n,w_:(mix(c_leather(p,n,'#3a4658','#10141c',5),photo(p,n,'silver',.2)*.7,((np.abs((p-q)@d+.05)<.045)|((p-q)@d>.68)|(np.abs((p-q)@d-.3)<.012)).astype(float)),.3),rigid='scabbard')
    c.std_cuts(waist=True,hands=True)
    st=dict(pose={'head':(8,0,0),'spine':(-2,8,0),'hips@':(0,-.02,0)},arm_l=(-4,12,22),arm_r=(10,16,30),sway=1.4,breath=.4,twitch=0,stride=.74,step=1.55,waddle=1.5,swing=5,bob=.012,lift=.055,lean=1,look=1.2,runstep=.80,runlean=9); biped_clips(c,**st); gp=o; REST=((-.06,-.52,.14),(.10,-.62,.78))
    for cl in c.clips:
        if cl['name'] in('idle','walk','run','hit_l','hit_r','stagger'):
            for P in cl['fr']: S=P.world('uparm_r')[1]; Rc=P.world('chest')[0]; sword(P,S+Rc@A(REST[0]),unit(Rc@A(REST[1])*[1,0,1]+A([0,REST[1][1],0])))
    def play(name,T,body,K,ev): K=[(a[0],REST[0],REST[1])+tuple(a[3:]) if a[1] is None else a for a in K]; clip(c,name,T,lambda P,t,u:(stand(P,st),seq(P,t,body),swordplay(P,t,K,gp,ax)),events=ev)
    play('atk1',1.75,[(0,F0),(.60,{'hips@':(-.03,.0,-.06),'spine':(-6,-30,-4),'head':(4,30,0),'uparm_l':(-26,0,26),'leg_l>':(0,.02,.06,-6),'leg_r>':(0,0,-.10)}),(.78,{'hips@':(.02,-.08,.20),'spine':(14,18,2),'head':(-8,-14,0),'uparm_l':(28,0,30),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,22)},'snap'),(.92,{'hips@':(.03,-.09,.21),'spine':(16,34,4),'head':(-10,-28,0),'uparm_l':(34,0,34),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,24)}),(1.18,{'hips@':(.03,-.09,.20),'spine':(14,34,4),'head':(-8,-28,0),'uparm_l':(34,0,34),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,24)}),(1.75,F0)],[(0,None,None),(.60,(-.08,.26,.02),(-.10,1,-.55)),(.76,(.20,-.02,.50),(.30,.35,.90),'snap'),(.92,(.40,-.36,.30),(.80,-.50,.42),'ease'),(1.18,(.40,-.36,.30),(.80,-.50,.42)),(1.75,None,None)],{'hit':.74})
    play('atk2',1.6,[(0,F0),(.55,{'hips@':(0,-.05,-.12),'spine':(2,-38,0),'head':(0,36,0),'uparm_l':(-62,0,-6),'forearm_l':(-10,0,0),'leg_l>':(0,.0,.04),'leg_r>':(0,0,-.12)}),(.70,{'hips@':(0,-.15,.36),'spine':(16,26,0),'head':(-12,-24,0),'uparm_l':(56,0,20),'leg_l>':(0,0,.62),'leg_r>':(0,0,-.12,30)},'snap'),(.98,{'hips@':(0,-.15,.36),'spine':(17,28,0),'head':(-12,-26,0),'uparm_l':(56,0,20),'leg_l>':(0,0,.62),'leg_r>':(0,0,-.12,30)}),(1.6,F0)],[(0,None,None),(.55,(-.06,-.14,.10),(.06,.03,1)),(.70,(.18,-.03,.54),(.02,.0,1),'snap'),(.98,(.18,-.03,.54),(.02,.0,1)),(1.6,None,None)],{'hit':.67})
    U=dict(F0,**{'spine':(-2,-10,0),'uparm_l':(24,0,-4),'forearm_l':(-40,0,0)}); B1=dict(F0,**{'hips@':(0,-.05,-.03),'spine':(0,-12,0),'head':(0,10,0)})
    play('sig_salute',3.4,[(0,F0),(.75,U),(1.25,dict(U,**{'spine':(10,-10,0),'head':(16,0,0)})),(1.75,dict(U,**{'spine':(-4,-10,0),'head':(-8,0,0)})),(2.05,dict(U,**{'spine':(-2,-24,0),'head':(-6,14,0)}),'snap'),(2.7,dict(F0,**{'spine':(-2,-24,0),'head':(-6,14,0)})),(3.4,F0)],[(0,None,None),(.75,(.17,-.06,.34),(0,1,.0)),(1.75,(.17,-.05,.34),(0,1,.0)),(2.05,(-.24,-.34,.30),(-.62,-.62,.48),'snap'),(2.7,(-.24,-.34,.30),(-.62,-.62,.48)),(3.4,None,None)],{'voice':1.7})
    play('block',.4,[(0,F0),(.25,B1),(.4,B1)],[(0,None,None),(.25,(.06,-.02,.40),(.80,.60,.10)),(.4,(.06,-.02,.40),(.80,.60,.10))],{})
    clip(c,'sig_listen',3.,lambda P,t,u:(lambda k_:(stand(P,st),P.rot('spine',0,-8*k_,0),P.rot('head',(-4+3*wave(t*1.3))*k_,-30*k_,-26*k_),P.rot('jaw',7*max(0,wave(t*2.4))*k_),P.ik('arm_l',lerp(P.world('hand_l')[1],P.point('head',at(.13,.02,.06)),k_),pole=(1,-.4,.2),end=(-30*k_,0,60*k_)),sword(P,P.world('uparm_r')[1]+A(REST[0]),REST[1]),P.foot('leg_l'),P.foot('leg_r')))(ease(t/.6)*(1-ease((t-2.4)/.6))),events={'voice':.9}); return c
# ============================================================ a18: the seven sodden corpses
GF={'cheek/*-cheek-volume-decr':1.2,'cheek/*-cheek-bones-incr':.8,'nose/nose-volume-decr':.8,'nose/nose-scale-vert-decr':.5,'nose/nose-base-up':.7,'mouth/mouth-scale-horiz-incr':1.0,'mouth/mouth-upperlip-volume-decr':1.,'mouth/mouth-lowerlip-volume-decr':1.,'eyes/*-eye-bag-incr':1.,'eyes/*-eye-push1-in':.8,**exprs(mouth_retraction=.8,mouth_upward_retraction=.9,mouth_depression_retraction=.8,eyebrows_left_inner_up=.6,eyebrows_right_inner_up=.6,nose_compression=.6)}
def beard(c,pt,L=.2,n=16,cols=('#5c5a4e','#1c1a14'),seed=0,w=.005,a=70,lip=True):
    g=np.random.default_rng(seed); m=Mesh(); C=pt['mouth']+A([0,-.035,-.055]); b0=pt['chin']; c.bone('beard','jaw',b0,b0-[0,L,-.01],.02,spring=(.16,.2,1.),skin=False)
    for i in range(n):
        t=math.radians(-a+2*a*(i+.6*g.random())/n); P=[];N=[]
        for e in (.25,-.25,-.8): d=unit(A([math.sin(t),e,math.cos(t)])); q,nn=ray(c,C,d,.12,.022,.003); P.append(q); N.append(unit(nn+d))
        l=L*g.uniform(.5,1.1)*(1-.35*abs(t)); q=P[-1]+A([.022*t,0,.006]); P+=[q-[-.012*t,l*.5,-.004],q+A([g.normal()*.014+.01*t,-l,.004])]; N+=[N[-1]]*2; m+=strip(spline(P,10),A(spline(N,10)),[w*.4,w,w,w*.7,w*.1],ph=i)
    c.mesh('beard',m,lambda p,n_,k:(mix(cols[0],cols[1],np.clip(.4+.9*nz(p*[1,.15,1],95,seed),0,1)),.2),bones=['jaw','beard'],p=4,dens=.8)
def ghoul(id,name,area,hp,note,hum,wounds=(),gash=(),pal={},hair=None,eye={},teeth={},loin=(-.17,.07,.05),wraps=(),hangs=9,hangL=.30,claw=.034,seed=0,chest=False,wcol={},disp=None,hide=None,pre=None,mass=70,ex=None,bdy=None,**ck):
    """a river corpse on the anatomical body: wounds, too many teeth, claws, wet hair, matted weed"""
    k=dict(gender=1,age=.6,muscle=.45,weight=.35,hunch=22,neckf=16,armdown=58,elbow=26,stance=5,toeout=12,mouth=.42,curl=.30,skin='middleage_lightskinned_male_diffuse',disp=disp); k.update(hum); k['prop']={**{'finger':(1.32,.92),'hand':1.10,'forearm':(1.10,.98)},**hum.get('prop',{})}; k['face']={**GF,**hum.get('face',{})}; pr=Creature(id+'_',name,'undead',area,5,tex=2048); human(pr,**k); pr.pts=pr.pts; ray(pr,pr.at('chest',.5),(0,0,1))
    W=[Hole(pr,*a[:6],**{**dict(seed=seed+i*3),**a[6]}) for i,a in enumerate(wounds)]; hs=[w.hide for w in W]+([hide] if hide else [])
    c=Creature(id,name,'undead',area,hp,gore='ghoul',mass=mass,tex=2048,weapon='claws and teeth',note=note); pt=human(c,hide=(lambda p:np.any([h(p) for h in hs],axis=0)) if hs else None,**k); c.W=W; ey=(pt['eye_l']+pt['eye_r'])/2; hk=(pt['crown'][1]-ey[1])/.119; c.hk=hk
    sc=wethair(c,pt,seed=seed,k=hk,**hair) if hair else None; G=[([ray(c,lerp(c.at(b,t),c.at(b,t2),x)+lerp(o,o2,x)*[1 if b in('spine','chest') else 0,0,0]*.6,lerp(o,o2,x),.32,.04)[0] for x in np.linspace(0,1,7)],w*1.25) for b,t,o,t2,o2,w in gash]
    pl=dict(seed=seed,W=W,gash=G,scalp=sc,k=hk,wet=.5); pl.update(pal); P,B=dead(c,pt,extra=ex(c,pt) if ex else None,**pl); flesh_part(c,P,B); c.P_=P
    for i,w in enumerate(W): w.build(c,f'wound{i}')
    if eye is not None: eyes(c,pt,**eye)
    crooked(c,pt,**{**dict(n=19,L=.017,seed=seed),**teeth}); drool(c,pt,4,seed,.075); claws(c,claw,.0052,col=('#1c1814','#5c4c34'),hook=.55); hy,hz=c.h('hips')[1:]; Pw=P_weed(seed,**wcol)
    if loin: weed_cloth(c,hy-.115,hy+.035,Pw,'weedpad',seed=seed+9,frag=.02,off=.008); weed_cloth(c,hy+loin[0],hy+loin[1],Pw,seed=seed,frag=loin[2],off=.006,skirt=True)
    if chest: weed_cloth(c,c.at('chest',.02)[1]-.02,c.at('chest',.66)[1],Pw,'weedchest',('chest','spine'),.012,seed+4,.05)
    M={}
    for i,(b,f0,f1,tn,ph,w) in enumerate(wraps): M.setdefault(b,Mesh()); M[b]+=weed_wrap(c,b,f0,f1,tn,ph,w,seed+i,R=.24 if b in('chest','spine','hips') else .13)
    ch={'chest':['chest','spine','neck'],'spine':['spine','hips','chest'],'hips':['hips','thigh_l','thigh_r'],'neck':['neck','head','chest']}
    for b,m in M.items(): q=b[-2:]; c.mesh('wrap_'+b,m,Pw,bones=ch.get(b) or [b]+[x+q for x in(('hand','uparm') if 'forearm' in b else ('forearm','chest') if 'uparm' in b else ('shin','hips') if 'thigh' in b else ('thigh','foot')) if x+q in c.bi],p=4,dens=.8)
    g=np.random.default_rng(seed)
    for i in range(hangs): t=2*np.pi*(i+.5*g.random())/hangs; d=A([math.sin(t),0,math.cos(t)]); q,nn=ray(c,A([0,hy+loin[1]-.045,hz]),d,.32,.05,.012); weed_hang(c,f'weed{i}','hips',q,hangL*g.uniform(.55,1.25),.0125,3,seed+i,nn,Pw)
    c.std_cuts(waist=True,hands=True); st=dict(pose={'hips@':(0,-.10,-.02),'spine':(12,0,0),'head':(-16,0,0)},arm=(26,12,30),breath=.3,sway=3,twitch=.7,stride=.62,step=1.15,waddle=6,bob=.03,swing=14,lean=8); st.update(ck.pop('st',{})); c.Pw=Pw
    if pre: pre(c,pt,st)
    ghoul_clips(c,st,**ck); return c,pt,st
def lily(c,pts,nrm,rigid,r=.022,seed=0,cols=('#cfcbb4','#6a5a38')):
    m=Mesh(); g=np.random.default_rng(seed)
    for q,n in zip(pts,nrm):
        n=unit(n); x=unit(np.cross(n,[.3,1,.2])); y=np.cross(n,x)
        for ring_,l in ((7,1.),(5,.62)):
            for i in range(ring_): t=2*np.pi*(i+.3*g.random())/ring_; d=x*math.cos(t)+y*math.sin(t); s=np.cross(n,d); m+=strip([q,q+d*r*l*.5+n*r*.30,q+d*r*l+n*r*(.25+.5*(1-l))],[unit(n-d*.4)]*3,[r*.12,r*.30,r*.04],ripple=0)
    c.mesh('lily',m,lambda p,n_,k:(mix(cols[0],cols[1],step(-.1,.5,nz(p,40,seed)-k.cav)*.8),.12),rigid=rigid,dens=1.)
def ghoul_bride():
    """OURS: went into the river in her wedding week. Small and light, throat torn, hair to the waist, weed for a gown and a wreath of dead water lilies; still dances"""
    def pre(c,pt,st):
        Q,N=[],[]; C=A([0,pt['eye_l'][1]+.030,-.026+pt['eye_l'][2]-.056])
        for i in range(17): t=2*np.pi*i/16; d=A([math.sin(t),.62+.12*math.cos(t),math.cos(t)]); q,n=ray(c,C,d,.2,.03,.010); Q.append(q); N.append(unit(n+unit(d)))
        m=strip(spline(Q,48),A(spline(N,48)),[.013]*9,ripple=.6)+tube('x',spline(A(Q)+[0,.004,0],40),[.0055]*40,5); c.mesh('wreath',m,c.Pw,rigid='head',dens=1.); lily(c,[Q[i]+N[i]*.004 for i in (1,2,5,9,12,15)],[N[i] for i in (1,2,5,9,12,15)],'head',.026,2)
    c,pt,st=ghoul('ghoul_bride','The Drowned Bride','a18',4,'Went into the river in her wedding week. Still practises the first dance.',dict(H=1.62,gender=0,age=.42,muscle=.30,weight=.12,hunch=12,neckf=12,skin='young_lightskinned_female_diffuse',mouth=.36,face={'breast/breast-volume-vert-down':.2,'head/head-oval':.6},prop={'neck':(1.12,.90)}),
        wounds=[('neck',.35,(.35,0,1),.026,.034,12,dict(kind='meat',depth=.016)),('spine',.5,(-.75,0,.6),.034,.060,-24,dict(kind='ribs',depth=.028)),('thigh_r',.45,(-.4,0,1),.022,.060,16,dict(kind='meat',depth=.016))],
        gash=[('uparm_l',.25,(.02,0,.045),.75,(.04,0,.035),.005),('uparm_l',.32,(.0,0,.05),.80,(.02,0,.045),.004)],pal=dict(drain='#aab5a4',livid='#5a4c66',rot='#39402a',veins='#28444a',k1=.62,hands='#8c8f80',mudy=.2,lids='#1c1218'),
        hair=dict(L=.62,n=92,cols=('#2c221a','#080605'),w=.0040,fall=.85,top=.12,skip=lambda d:np.abs(d)<24),eye=dict(iris='#cdd6cc',white='#b9bba8',psize=.10,isize=.55),teeth=dict(L=.014),chest=True,loin=(-.46,.10,.16),hangs=15,hangL=.62,
        wraps=[('chest',.0,.9,1.4,.3,.016),('forearm_r',.1,.95,2.2,0,.010),('uparm_l',.1,.7,1.2,1,.010),('thigh_l',.2,.9,1.6,2,.014),('shin_r',.1,.8,1.6,0,.012)],seed=21,mass=45,pre=pre,
        st=dict(pose={'hips@':(0,-.04,0),'spine':(4,0,5),'head':(4,0,-16)},arm_l=(30,20,34),arm_r=(18,8,44),stride=.46,step=1.2,sway=5,waddle=5,twitch=.5),run='trail')
    F1={'uparm_l':(-34,0,44),'uparm_r':(-66,0,-8),'forearm_r':(-46,0,0)}
    def waltz(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.5,dict(F0,**F1,**{'head':(-4,0,-14)})),(3.5,dict(F0,**F1,**{'head':(-4,0,-14)})),(4.,F0)]); k=ease(t/.5)*(1-ease((t-3.5)/.5)); w=wave(t*.75); P.move('hips',.10*w*k,.02*wave(t*2.25)*k,.06*wave(t*.75,.25)*k); P.rot('hips',0,26*w*k,4*w*k); P.rot('spine',0,8*w*k,7*w*k); P.foot('leg_l',.06*w*k,.03*max(0,w)*k,.05*k*w); P.foot('leg_r',.06*w*k,.03*max(0,-w)*k,-.05*k*w)
    clip(c,'sig_waltz',4.,waltz,events={'voice':.6}); return c
def eel(c,parent,a,d,L=.42,seed=0):
    b=A(a,float); dirs=[unit(d),unit(unit(d)*.5+A([.1,-1,0])),A([.05,-1,.0]),unit(A([-.25,-1,.2]))]; P=[b-unit(d)*.05,b]; par=parent
    for i,q in enumerate(dirs): e=P[-1]+q*L/4*(.7 if i==0 else 1.1); c.bone(f'eel{i}',par,P[-1],e,.02,spring=(.35,.10,.5),skin=False); par=f'eel{i}'; P.append(e)
    c.mesh('eel',tube('x',spline(P,26),np.interp(np.linspace(0,1,26),[0,.2,.75,.88,.95,1],[.010,.0135,.0135,.0150,.0110,.0035]),9),lambda p,n,k:(mix(mix('#3a4030','#12140f',np.clip(.5+nz(p,16)+.5*n[:,1],0,1)),'#a59a68',step(.2,.8,-n[:,1]+.2*n[:,2])*.6),.5),bones=['eel0','eel1','eel2','eel3'],p=5,dens=1.2); e=P[-1]; m=Mesh(); [m.__iadd__(sphere('x',.0030,6,4).move(0,-.003,0).move(*(e-dirs[-1]*.022+A([s*.0095,.002,.006])))) for s in(1,-1)]; c.mesh('eel_eyes',m,lambda p,n,k:(np.tile(col('#d8c060'),(len(p),1)),.6),rigid='eel3')
def ghoul_ferryman():
    """OURS: rowed the river for forty years, then drank it. Tall, bent, rower's arms gnawed to the bone, beard full of weed; an eel lives in his side"""
    c,pt,st=ghoul('ghoul_ferryman','The Ferryman','a18',7,'Rowed this river for forty years. He still rows. An eel has moved into his side.',dict(H=1.86,age=.93,muscle=.62,weight=.22,hunch=34,neckf=30,skin='old_lightskinned_male_diffuse2',prop={'uparm':(1.12,1.10),'forearm':(1.24,1.12),'hand':1.22,'thigh':(1.,.86),'shin':(1.04,.88),'neck':(1.15,.95)},face={'nose/nose-hump-incr':1.6,'nose/nose-scale-vert-decr':-.6,'ears/*-ear-scale-incr':1.,'chin/chin-prominent-incr':1.}),
        wounds=[('forearm_l',.5,(.6,.3,.7),.026,.082,0,dict(kind='bone',depth=.024)),('spine',.65,(.9,0,.45),.045,.062,20,dict(kind='ribs',depth=.036)),('thigh_r',.4,(-.6,0,1),.030,.075,10,dict(kind='meat',depth=.020))],
        gash=[('chest',.7,(-.05,0,.16),.15,(-.12,0,.15),.007),('chest',.72,(-.09,0,.15),.2,(-.155,0,.13),.006)],pal=dict(drain='#83886e',livid='#5a4058',rot='#26240f',k1=.74,hands='#6c5c44',mudy=.32),
        hair=dict(L=.24,n=30,cols=('#8a8672','#3a3626'),a0=60,a1=300,top=.03,w=.0045),eye=dict(iris='#c2c6b0',white='#a69c74',psize=.12),loin=(-.20,.06,.08),hangs=9,hangL=.36,wraps=[('chest',.05,.95,1.2,2.2,.020),('uparm_r',.1,.95,1.5,.4,.013),('thigh_l',.1,.9,1.3,1,.018),('shin_l',.1,.8,1.8,0,.013),('neck',.1,.7,1.2,0,.013)],seed=33,mass=74,
        pre=lambda c,pt,st:(beard(c,pt,.30,40,('#8f8b74','#3a3626'),5),eel(c,'spine',c.W[1].o-c.W[1].N*.02,c.W[1].N,.46)),
        st=dict(pose={'hips@':(0,-.10,-.03),'spine':(12,0,-3),'head':(-22,8,0)},arm=(34,10,24),stride=.72,step=1.5,waddle=8,swing=20,lean=10),rk=dict(up=150,tw=38),lk=dict(far=.55))
    def row(P,t,u):
        k=ease(t/.5)*(1-ease((t-3.5)/.5)); w=wave(t*.7,-.25); stand(P,st); P.move('hips',0,-.16*k,-.05*w*k); P.rot('spine',(6+20*w)*k,0,0); P.rot('head',(-6-12*w)*k,0,0); P.rot('uparm_l',(-52-26*w)*k,0,10*k); P.rot('uparm_r',(-52-26*w)*k,0,-10*k); P.rot('forearm_l',(-36+34*w)*k); P.rot('forearm_r',(-36+34*w)*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_row',4.,row,events={'voice':1.}); return c
P_rope=lambda p,n,k:(mix(tint(photo(p,n,'rope',.10),'#6a5636',.6),'#1c160c',step(-.1,.5,nz(p,30)-k.cav)*.7),.12)
def rope(c,name,bone,f0,f1,turns,ph,r,bones,tail=None,seed=0):
    Q,N=wpath(c,bone,f0,f1,turns,ph,40,.26,r*.7,seed); m=tube('x',Q,[r]*len(Q),7)
    if tail: a=Q[-1]; c.bone(name+'_t',tail[0],a,a-[0,tail[1],0],.02,spring=(.2,.12,1.),skin=False); L=tail[1]; T=[a+N[-1]*.004,a+N[-1]*.012-[0,L*.35,0],a-[0,L*.75,-.01],a-[.01,L,0]]; m+=tube('x',spline(T,12),[r]*11+[r*1.5],7); [m.__iadd__(strip([T[-1],T[-1]+A([x*.5,-.03,.004]),T[-1]+A([x,-.06,0])],[[0,0,1]]*3,[.003,.003,.0008],ripple=0)) for x in(-.02,-.006,.008,.02)]; bones=bones+[name+'_t']
    c.mesh(name,m,P_rope,bones=bones,p=5,dens=1.,bump=lambda p:.0018*np.sin((p[:,0]+p[:,1]*1.4+p[:,2])*620)); return Q,N
TWF={'nose/nose-hump-incr':1.1,'chin/chin-width-decr':.8,'ears/*-ear-scale-incr':.8,'head/head-scale-vert-incr':.5}; TWH=('#472818','#150a06')
def ghoul_twins_a():
    """OURS: two brothers who robbed the river nets were tied together and thrown in; they gnawed the rope through. This one is all bone and reach, his LEFT cheek is gone"""
    c,pt,st=ghoul('ghoul_twins_a','Twin, the Long One','a18',8,'Tied to his brother and thrown in. They gnawed through the rope; he still tugs his end.',dict(H=1.80,age=.52,muscle=.34,weight=.03,hunch=30,neckf=26,face=TWF,skin='young_lightskinned_male_diffuse2',prop={'uparm':(1.20,.86),'forearm':(1.32,.88),'finger':(1.55,.9),'thigh':(1.10,.82),'shin':(1.14,.84),'torso':(1.,.90)},mouth=.5),
        wounds=[('head',0,(.95,0,.26),.046,.032,-14,dict(kind='teeth',depth=.013,off=(0,-.048,.034))),('uparm_l',.55,(.7,.2,.6),.024,.066,0,dict(kind='bone',depth=.020)),('chest',.18,(-.55,0,.85),.044,.066,28,dict(kind='ribs',depth=.032)),('shin_r',.35,(-.3,0,1),.024,.070,0,dict(kind='bone',depth=.018))],
        gash=[('thigh_l',.2,(.03,0,.09),.55,(.06,0,.08),.007),('thigh_l',.25,(0,0,.095),.62,(.03,0,.085),.006)],pal=dict(drain='#8f988c',livid='#4e4a68',rot='#2a2c18',veins='#254048',k1=.70),hair=dict(L=.17,n=40,cols=TWH,w=.0045,top=.12,fall=.4),eye=dict(iris='#b9c0a4',psize=.13),teeth=dict(L=.020),
        loin=(-.18,.06,.07),hangs=8,wraps=[('chest',.1,.9,1.3,1.2,.015),('forearm_r',.05,.9,2.,1,.012),('thigh_r',.1,.95,1.4,2.5,.016),('neck',.2,.8,1.1,2,.010)],seed=45,mass=58,pre=lambda c,pt,st:rope(c,'rope','hips',.55,.75,1.35,1.2,.0085,['hips','spine'],('hips',.42),1),
        st=dict(pose={'hips@':(0,-.14,-.04),'spine':(16,0,4),'head':(-22,0,-12)},arm_l=(30,14,26),arm_r=(12,10,20),stride=.80,step=1.05,swing=26,twitch=1.),run='quad',lk=dict(far=.70))
    def tug(P,t,u): k=ease(t/.4)*(1-ease((t-2.5)/.5)); w=max(0,wave(t*1.1))**3*k; stand(P,st); P.move('hips',0,-.05*k,-.05*w); P.rot('spine',(4-14*w)*k,-20*k,0); P.rot('head',(-6+8*w)*k,-26*k+12*wave(t*.6)*k,0); P.rot('uparm_r',(-34+50*w)*k,0,-14*k); P.rot('forearm_r',(-30-40*w)*k); P.rot('uparm_l',(-30+44*w)*k,0,-24*k); P.rot('forearm_l',(-46-30*w)*k); P.foot('leg_l',0,0,.10*k); P.foot('leg_r',0,0,-.10*k)
    clip(c,'sig_tug',3.,tug,events={'voice':.8}); return c
def ghoul_twins_b():
    """OURS: the other brother: same face, RIGHT cheek gone, but he drank the river: tight round belly, thin legs, squat, always about to bring it up"""
    c,pt,st=ghoul('ghoul_twins_b','Twin, the Full One','a18',9,'The other end of the rope. Drank half the river and cannot keep it down.',dict(H=1.68,age=.52,muscle=.30,weight=.62,hunch=26,neckf=20,face={**TWF,'stomach/stomach-pregnant-incr':1.35,'neck/neck-double-incr':1.,'head/head-fat-incr':.5},skin='young_lightskinned_male_diffuse2',prop={'uparm':(1.0,.88),'forearm':(1.12,.92),'finger':(1.35,1.05),'thigh':(.90,.80),'shin':(.92,.82),'torso':(1.02,1.06)},mouth=.62),
        wounds=[('head',0,(-.95,0,.26),.046,.032,14,dict(kind='teeth',depth=.013,off=(0,-.048,.034))),('uparm_r',.4,(-.8,.2,.5),.028,.052,0,dict(kind='meat',depth=.018)),('thigh_l',.5,(.6,0,.9),.030,.070,-10,dict(kind='bone',depth=.022))],
        gash=[('spine',.9,(-.08,0,.20),-.2,(.02,0,.23),.008),('spine',1.0,(-.04,0,.21),-.1,(.06,0,.23),.008),('spine',1.1,(.0,0,.21),0,(.10,0,.21),.007)],pal=dict(drain='#84907a',livid='#5a4064',rot='#30341a',veins='#2a4a54',k1=.66,ribs=.2),hair=dict(L=.12,n=34,cols=TWH,w=.0045,top=.12,fall=.5),eye=dict(iris='#b9c0a4',psize=.13,look=(.1,.15,1)),teeth=dict(L=.016),
        loin=(-.16,.02,.06),hangs=8,hangL=.24,wraps=[('spine',.2,1.2,1.2,.4,.018),('forearm_l',.1,.9,2.2,0,.012),('shin_l',.05,.8,1.8,1,.014),('uparm_l',.1,.8,1.2,0,.013)],seed=57,mass=80,pre=lambda c,pt,st:rope(c,'rope','hips',.25,.45,1.30,4.2,.0085,['hips','spine'],('hips',.30),2),
        st=dict(pose={'hips@':(0,-.09,0),'spine':(2,0,-5),'head':(-8,0,14)},arm=(20,26,40),stride=.42,step=.95,waddle=13,swing=12,lean=2),run='low')
    def retch(P,t,u): k=ease(t/.4)*(1-ease((t-2.4)/.5)); w=max(0,wave(t*1.6))**2*k; stand(P,st); P.move('hips',0,-.06*k,-.05*k); P.rot('spine',(18+16*w)*k); P.rot('head',(-10+22*w)*k); P.rot('jaw',(10+24*w)*k); P.rot('uparm_l',-26*k,0,-16*k); P.rot('uparm_r',-26*k,0,16*k); P.rot('forearm_l',-56*k); P.rot('forearm_r',-56*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_retch',3.,retch,events={'voice':.45,'voice2':1.1}); return c
def guts(c,parent,a,n,L,seed=0,r=.015,name='gut',spring=(.25,.15,.9)):
    g=np.random.default_rng(seed); m=Mesh(); a=A(a,float); c.bone(name,parent,a,a-[0,L,0],.03,spring=spring,skin=False)
    for i in range(n): x=(i-(n-1)/2)*r*1.9; l=L*g.uniform(.5,1.); P=[a+A([x*.7,.012,-.02]),a+A([x,.0,.02]),a+A([x*1.2+g.normal()*.01,-l*.5,.035]),a+A([x*1.1,-l,.025]),a+A([x*.6+.02,-l*.92,.040]),a+A([x*.4+.03,-l*.4,.045]),a+A([x*.2+.02,.0,.018]),a+A([x*.2,.01,-.02])]; m+=tube('x',spline(P,28),r*(1+.18*np.sin(np.linspace(0,26,28)+i)),8)
    c.mesh(name,m,lambda p,n_,k:(mix(mix('#8a5a50','#4a1e20',np.clip(.4+nz(p,26,seed)-k.cav,0,1)),'#8f8460',step(.2,.6,nz(p,14,seed+2))*.5),.5),bones=[parent,name],p=5,dens=1.,bump=lambda p:.0015*nz(p,60,seed))
def ghoul_butcher():
    """OURS: the village butcher. Vast, bloated with river gas, opened like one of his own pigs; sunburnt face and forearms on a white body; his meat hook is still in his back"""
    def ex(c,pt):
        ha,hb=c.h('forearm_l'),c.h('forearm_r'); nk=c.at('neck',.2)[1]
        def f(p,n,q,r,g): t=np.maximum(step(-.02,.03,p[:,1]-nk+.02*n[:,2]*0)*step(.2,.1,np.abs(p[:,0])),np.maximum(step(-.02,.03,(p-ha)@unit(c.t('forearm_l')-ha))*(p[:,0]>0),step(-.02,.03,(p-hb)@unit(c.t('forearm_r')-hb))*(p[:,0]<0))*(np.abs(p[:,0])>.24)); return mix(r,r*A([1.05,.70,.55]),t*.62),g
        return f
    def pre(c,pt,st):
        w=c.W[0]; guts(c,'spine',w.o-w.N*.012+A([0,-.02,0]),5,.21,3,.0165); beard(c,pt,.07,34,('#4a3a26','#14100a'),4,.0055,88)
        q,nn=ray(c,c.at('chest',.72)+A([-.11,0,0]),(0,.15,-1),.3,.05); X=A([1,0,0.]); Y=unit(np.cross(nn,X)); m=tube('x',spline([q-nn*.05-Y*.02,q-nn*.03+Y*.045,q+nn*.05+Y*.05,q+nn*.075-Y*.0,q+nn*.050-Y*.05,q+nn*.045-Y*.12],26),[.0075]*24+[.007,.006],8)+ring(q+nn*.045-Y*.142,X,.022,.0055,14,6); c.mesh('meathook',m,lambda p,n,k:(c_metal(p,n,'#6c6a66','#6e3416',.6,3),.42),rigid='chest')
    c,pt,st=ghoul('ghoul_butcher','The Butcher','a18',12,'He opened pigs. Something in the river opened him the same way, and found less inside.',dict(H=1.80,age=.66,muscle=.62,weight=1.28,hunch=16,neckf=16,skin='middleage_lightskinned_male_diffuse',face={'stomach/stomach-pregnant-incr':1.2,'cheek/*-cheek-volume-decr':-.6,'cheek/*-cheek-bones-incr':0,'neck/neck-double-incr':1.4,'head/head-fat-incr':1.,'nose/nose-volume-decr':-.8,'nose/nose-width3-incr':1.},prop={'forearm':(1.02,1.10),'hand':1.22,'finger':(1.10,1.15),'neck':(.85,1.15),'thigh':(.92,1.),'shin':(.92,1.02)},armdown=48,stance=8),
        wounds=[('spine',.05,(-.10,-.1,1),.085,.056,12,dict(kind='meat',depth=.055)),('uparm_r',.45,(-.9,.1,.4),.034,.060,0,dict(kind='meat',depth=.022)),('thigh_r',.5,(-.4,0,1),.036,.064,-20,dict(kind='meat',depth=.022))],
        gash=[('chest',.55,(.02,0,.22),.1,(.15,0,.22),.009),('chest',.65,(.07,0,.21),.2,(.19,0,.19),.008)],pal=dict(drain='#a3a48e',livid='#66506a',rot='#363a1e',veins='#3a4a6a',k1=.58,ribs=0,hands='#6a5048'),hair=dict(L=.09,n=30,cols=('#4a3a26','#14100a'),a0=55,a1=305,top=.05,w=.005),eye=dict(iris='#a8b0a0',white='#b89a80',psize=.14,veins=2.),teeth=dict(L=.017,n=21),
        loin=(-.20,-.02,.06),hangs=11,wraps=[('chest',.0,.8,1.1,.6,.024),('forearm_l',.1,.9,1.6,0,.017),('thigh_l',.15,.9,1.3,1,.024),('shin_r',.1,.8,1.6,2,.018),('uparm_l',.1,.8,1.2,0,.018)],seed=63,mass=150,ex=ex,pre=pre,
        st=dict(pose={'hips@':(0,-.05,0),'spine':(0,0,0),'head':(-2,0,0)},arm=(14,30,34),stride=.50,step=1.35,waddle=14,bob=.045,swing=10,sway=5,lean=4,twitch=.3),run='low',rk=dict(T=1.25,w=.55,tw=26),lk=dict(far=.42,shake=30),ck=dict(low=.17))
    def tug(P,t,u): k=ease(t/.5)*(1-ease((t-2.6)/.5)); w=wave(t*1.3)*k; stand(P,st); P.rot('spine',-8*k,14*w,4*w); P.rot('head',10*k,-30*k+10*w,0); P.rot('uparm_r',50*k,0,-10*k); P.rot('forearm_r',(-96+10*w)*k); P.rot('uparm_l',-30*k,0,-10*k); P.rot('forearm_l',-60*k); P.rot('jaw',10*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_hook',3.1,tug,events={'voice':.9}); return c
def ghoul_monk():
    """OURS: a begging friar who took the river for a penance. Skin over bones, tonsure, whip scars, eyes eaten by crayfish; hears you, turns his empty face, and folds his hands"""
    def pre(c,pt,st):
        Q,N=wpath(c,'neck',-.25,-.05,1.0,.3,30,.22,.007,3); m=Mesh(); f=int(np.argmax(Q[:,2])); [m.__iadd__(sphere('x',.0062,6,5).move(0,-.0062,0).move(*(q-[0,.05*max(0,(q[2]-Q[:,2].mean())/.1),0]+n*.002))) for q,n in zip(Q,N)]; a=Q[f]+N[f]*.012-[0,.055,0]; c.bone('cross','chest',a,a-[0,.10,0],.02,spring=(.2,.15,1.),skin=False); c.mesh('beads',m,lambda p,n,k:(c_wood(p,n,'#5a3a20','#1a0e06'),.2),bones=['chest','neck'],p=5)
        c.mesh('cross',tube('x',[a,a-[0,.085,0]],[.0065,.0065],4)+tube('x',[a+A([-.026,-.028,0]),a+A([.026,-.028,0])],[.006,.006],4),lambda p,n,k:(c_wood(p,n,'#6a4a2a','#1a0e06',(0,1,0)),.15),rigid='cross')
    c,pt,st=ghoul('ghoul_monk','Brother Eel','a18',12,'Took the river as a penance. The crayfish took his eyes. He prays before he eats.',dict(H=1.76,age=1.0,muscle=.22,weight=-.05,hunch=40,neckf=34,skin='old_lightskinned_male_diffuse',face={'ears/*-ear-scale-incr':1.6,'nose/nose-scale-vert-decr':-1.,'nose/nose-point-down':1.,'chin/chin-prognathism-incr':1.,'head/head-scale-vert-incr':.6},prop={'uparm':(1.06,.84),'forearm':(1.16,.86),'finger':(1.75,.86),'neck':(1.35,.80),'thigh':(1.0,.80),'shin':(1.0,.80),'torso':(1.,.88)},mouth=.34),
        wounds=[('chest',.10,(.75,0,.6),.050,.075,-26,dict(kind='ribs',depth=.034)),('forearm_r',.5,(-.5,.3,.8),.022,.075,0,dict(kind='bone',depth=.018)),('thigh_l',.35,(.3,0,1),.026,.080,10,dict(kind='bone',depth=.020))],
        gash=[('chest',.95-.17*i,(-.13+.03*(i%2),0,-.11),.62-.17*i,(.12,0,-.12),.006) for i in range(5)]+[('chest',.75-.2*i,(.13,0,-.11),.35-.2*i,(-.10,0,-.12),.005) for i in range(3)],pal=dict(drain='#86907e',livid='#46485e',rot='#24281a',veins='#1e3a44',k1=.80,ribs=1.3,hands='#70685a',lids='#0a0608'),hair=dict(L=.075,n=60,cols=('#77756a','#2a2a24'),a0=-180,a1=180,top=.072,w=.0045,fall=.6),eye=dict(iris='#0c0607',white='#170c0c',pupil='none',veins=.6),teeth=dict(L=.022,n=17),
        loin=(-.34,.07,.09),hangs=12,hangL=.44,wraps=[('spine',.0,1.2,1.4,.4,.016),('uparm_l',.1,.9,1.6,0,.011),('shin_l',.05,.9,2.,1,.012),('forearm_l',.1,.9,2.2,1,.010)],seed=71,mass=50,pre=pre,
        st=dict(pose={'hips@':(0,-.10,-.04),'spine':(12,0,0),'head':(-26,0,10)},arm=(58,2,56),stride=.40,step=1.3,waddle=3,swing=5,sway=3,lean=8,twitch=.8),run='trail',rk=dict(up=160),lk=dict(jaw=52))
    def pray(P,t,u):
        k=ease(t/.7)*(1-ease((t-3.2)/.6)); w=wave(t*.9)*k; stand(P,st); P.move('hips',0,-.24*k,-.02*k); P.rot('spine',(10+7*w)*k); P.rot('head',(16+6*w)*k,0,-10*k); P.rot('jaw',7*max(0,wave(t*2.5))*k); S=P.point('chest',c.at('chest',.35)+A([0,0,.33]))
        for q,m in (('l',1),('r',-1)): P.ik('arm_'+q,lerp(P.world('hand_'+q)[1],S+A([m*.040,-.06,0]),k),pole=(m,-.7,-.3),end=(-70*k,0,0))
        P.foot('leg_l',0,0,.06*k); P.foot('leg_r',0,0,-.10*k,16*k)
    clip(c,'sig_pray',3.8,pray,events={'voice':1.}); return c
def mussels(c,name,bone,pts,seed=0):
    g=np.random.default_rng(seed); m=Mesh()
    for q,n in pts:
        for i in range(7): o=q+A([g.normal(),g.normal(),g.normal()])*.013; o=o-n*((o-q)@n)+n*.004; l=g.uniform(.009,.016); m+=sphere('x',1.,7,5).move(0,-1,0).scale(l*.42,l,l*.72).rot(g.uniform(-70,70),g.uniform(0,360),g.uniform(-60,60)).move(*o)
    c.mesh(name,m,lambda p,n_,k:(mix(mix('#20263a','#0a0b12',np.clip(.4+nz(p,60,seed),0,1)),'#8a8672',step(.25,.55,nz(p,80,seed+3))*.7),.4),rigid=bone,dens=1.1)
def ghoul_drowned_knight():
    """OURS: rode into the ford in full plate; the river took the plate, piece by piece. Big, straight-backed, half a lance through the shoulder, mussels grow on him; his hand still looks for the sword"""
    def pre(c,pt,st):
        beard(c,pt,.10,40,('#3a3024','#0e0b08'),6,.005,86); q,n=ray(c,c.at('chest',.62)+A([-.135,0,0]),(-.15,.1,1),.3,.05); d=unit(A([-.22,.30,1.])); a,b=q-d*.33,q+d*.30; c.mesh('lance',tube('x',[a,q,b,b+d*.02],[.0165,.0165,.0165,.012],9)+spikes([b+A([x,y,0])*.009 for x,y in((1,0),(-1,.3),(.2,1),(0,-1),(-.5,-.6))],[d+A([x,y,0])*.12 for x,y in((1,0),(-1,.3),(.2,1),(0,-1),(-.5,-.6))],[.07,.05,.09,.04,.06],.006),lambda p,n_,k:(mix(c_wood(p,n_,'#6a5436','#1e140a',d),'#7a2c1c',step(.02,-.03,np.abs((p-q)@d)-.05)*.5),.14),rigid='chest'); c.mesh('lancehead',blade(a+d*.02,-d,(0,1,0),[(0,.018,.018),(.05,.036,.036),(.22,0,0)],.010),lambda p,n_,k:(c_metal(p,n_,'#7c8084','#6e3416',.5),.42),rigid='chest')
        R_=lambda b,t,dr:ray(c,c.at(b,t),dr,.3,.05); mussels(c,'mussel_s','chest',[R_('chest',.62,(1,.9,.1)),R_('chest',.75,(.8,1,-.4)),R_('chest',.45,(.3,0,-1)),R_('chest',.6,(.45,.1,-1))],1); mussels(c,'mussel_a','uparm_l',[R_('uparm_l',.2,(1,.6,0)),R_('uparm_l',.42,(1,.3,.3))],2); mussels(c,'mussel_h','head',[ray(c,pt['eye_l']*[0,1,0]+A([0,.03,-.05]),(.9,.5,-.5),.2,.04)],3); mussels(c,'mussel_t','thigh_r',[R_('thigh_r',.3,(-1,0,.3))],4)
    c,pt,st=ghoul('ghoul_drowned_knight','The Drowned Knight','a18',13,'Rode into the ford in full plate. The river kept the plate. His hand still looks for the sword.',dict(H=1.93,age=.60,muscle=1.0,weight=.42,hunch=13,neckf=12,skin='middleage_lightskinned_male_diffuse',face={'chin/chin-width-incr':1.,'chin/chin-prominent-incr':.8,'forehead/forehead-scale-vert-decr':.6,'torso/torso-vshape-incr':.6},prop={'finger':(1.22,1.),'hand':1.14,'neck':(1.,1.12)},armdown=54),
        wounds=[('chest',.62,(-.32,.05,1),.030,.030,0,dict(kind='meat',depth=.018)),('spine',.55,(.62,0,.8),.052,.060,18,dict(kind='ribs',depth=.038)),('forearm_l',.45,(.5,.3,.8),.026,.060,0,dict(kind='meat',depth=.016)),('thigh_l',.4,(.2,0,1),.030,.085,14,dict(kind='meat',depth=.022))],
        gash=[('head',.55,(.045,0,.085),-.05,(.028,0,.10),.004),('uparm_r',.2,(-.03,0,.05),.8,(-.03,0,.045),.007)],pal=dict(drain='#7e8c90',livid='#44465e',rot='#262a20',veins='#20384c',k1=.72,ribs=.4,hands='#686a62'),hair=dict(L=.20,n=54,cols=('#34291e','#0c0906'),top=.12,w=.0048,fall=.35),eye=dict(iris='#a8bcc4',white='#a8a694',psize=.14),teeth=dict(L=.016),
        loin=(-.24,.06,.09),hangs=11,hangL=.34,wraps=[('chest',.1,.95,1.2,2.6,.022),('thigh_r',.1,.9,1.3,0,.020),('shin_l',.1,.8,1.6,1,.016),('forearm_r',.1,.95,1.8,0,.014)],seed=83,mass=98,pre=pre,
        st=dict(pose={'hips@':(0,-.05,0),'spine':(4,10,0),'head':(-6,-8,0)},arm_l=(14,16,40),arm_r=(22,10,46),stride=.74,step=1.2,waddle=4,swing=14,lean=5,twitch=.2),run='reach',rk=dict(tw=40,up=155),lk=dict(far=.62))
    def seek(P,t,u): a=ease(t/.5)*(1-ease((t-1.2)/.35)); b=ease((t-1.25)/.4)*(1-ease((t-2.9)/.5)); stand(P,st); P.rot('spine',2*a,18*a-4*b,0); P.rot('head',14*a+20*b,24*a-14*b,8*b); P.rot('uparm_r',-20*a-40*b,0,42*a+6*b); P.rot('forearm_r',-30*a-52*b); P.rot('hand_r',0,-60*b,0); P.rot('uparm_l',10*a,0,0); P.rot('jaw',8*b); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_noblade',3.4,seek,events={'voice':1.8}); return c
ALL=[jorg,ghoul_bride,ghoul_ferryman,ghoul_twins_a,ghoul_twins_b,ghoul_butcher,ghoul_monk,ghoul_drowned_knight]
