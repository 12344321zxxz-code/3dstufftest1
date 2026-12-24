"""Plants that act: the Evil Stump (final boss), the talking root faces, the grabbing root, the black ivy, the rock pixie."""
from creatures.anim import *
from functools import lru_cache
# ===================================================================== tools shared by everything that grows (jungle.py uses them too)
def aa(axis,deg):
    x,y,z=unit(axis); a=math.radians(deg); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return I3+math.sin(a)*K+(1-math.cos(a))*(K@K)
def minrot(u,v):
    """smallest turn that brings direction u to v"""
    c=float(u@v); w=np.cross(u,v)
    if c<-.9995: return aa(np.cross(u,[.31,.8,.52]),180)
    K=A([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return I3+K+K@K/(1+c)
from creatures.kit import _photo,_njit
def ph2(name,u,v): return samp(_photo(name),np.asarray(u,float),np.asarray(v,float))
def pl(name,u,v): """light and dark of a photo round 1"""; q=lum(ph2(name,u,v)); return q/_mean(name)
@lru_cache(None)
def _mean(name): return float(lum(_photo(name).reshape(-1,3)[::7].astype(float)).mean())
@lru_cache(None)
def _soft(name,sg): im=lum(_photo(name).astype(float)).astype(np.float32); m=im.mean(); b=int(4*sg)+1; im=cv2.GaussianBlur(np.pad(im,b,mode='wrap'),(0,0),sg)[b:-b,b:-b]; return np.ascontiguousarray(np.dstack([im/m]*3).astype(np.float32))
def rel(name,u,v,sg=2.2): """a photo as relief: soft light and dark round 1, for sdfs"""; return samp(_soft(name,sg),np.asarray(u,float),np.asarray(v,float))[:,0]
class Head:
    """a real human head (base mesh + morphs) as a distance field to sculpt with. Units: 1 = height of the eyes over the chin; origin between the eyes; +z = nose.
    h(q)->distance; h.eye (left eye centre) h.er (eyeball radius) h.mouth h.nose h.chin"""
    def __init__(s,age=.5,gender=1.,weight=.5,muscle=.5,mouth=0.,face={},g=.016,lo=(-1.25,-1.55,-1.3),hi=(1.25,1.75,1.05)):
        import hashlib; from scipy.spatial import cKDTree
        key=hashlib.md5(repr((age,gender,weight,muscle,mouth,sorted(face.items()),g,lo,hi,3)).encode()).hexdigest()[:18]; f=os.path.join(ROOT,'build','crt','head_'+key+'.npz'); os.makedirs(os.path.dirname(f),exist_ok=True)
        if not os.path.exists(f):
            t=Creature('t','t','t'); pt=human(t,H=1.75,age=age,gender=gender,weight=weight,muscle=muscle,mouth=mouth,face=dict(face)); X=t._hum['X']; b=t._hum['b']; o=(pt['eye_l']+pt['eye_r'])/2; k=o[1]-pt['chin'][1]; X=(X-o)/k
            T=np.vstack([b['f_body'],b['f_helper-l-eye'],b['f_helper-r-eye']]); T=T[(X[T][:,:,1]>-1.9).all(1)]; P=X[T]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); vn=np.zeros_like(X); [np.add.at(vn,T[:,i],n) for i in range(3)]; vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12; Q,N=[],[]; e=np.max(np.linalg.norm(P-np.roll(P,1,1),axis=2),1)
            for m in range(1,14):
                j=np.clip(np.ceil(e/.011),1,13)==m
                if not j.any(): continue
                w=A([(a,b_,m-a-b_) for a in range(m+1) for b_ in range(m+1-a)],float)/m; Q.append(np.einsum('wk,tkc->twc',w,P[j]).reshape(-1,3)); N.append(np.einsum('wk,tkc->twc',w,vn[T[j]]).reshape(-1,3))
            Q,N=np.vstack(Q),np.vstack(N); K=cKDTree(Q); from scipy.ndimage import zoom as zm; c4=4; n4=[int(math.ceil((hi[i]-lo[i])/(g*c4)))+1 for i in range(3)]; GX=A(lo)+np.stack(np.meshgrid(*[np.arange(n)*g*c4 for n in n4],indexing='ij'),-1).reshape(-1,3); sg=lambda G,d,i:d*np.sign(((G-Q[i])*N[i]).sum(1)+1e-9); d,i=K.query(GX,workers=2); C0=sg(GX,d,i).reshape(n4); sh=[(n-1)*c4+1 for n in n4]; from scipy.ndimage import map_coordinates as mc; I=np.stack(np.meshgrid(*[np.arange(n) for n in sh],indexing='ij'),0).reshape(3,-1); D=mc(C0,I/c4,order=1); j=np.where(np.abs(D)<g*c4*1.1)[0]; G=A(lo)+I[:,j].T*g; d,i=K.query(G,workers=2); D[j]=sg(G,d,i); D=D.reshape(sh).astype(np.float32)
            from scipy.ndimage import gaussian_filter; D=gaussian_filter(D,.7); np.savez_compressed(f,D=D,lo=A(lo,float),g=g,eye=(pt['eye_l']-o)/k,er=pt['eye_r_']/k,mouth=(pt['mouth']-o)/k,nose=(pt['nose']-o)/k,chin=(pt['chin']-o)/k,crown=(pt['crown']-o)/k,ear=(pt['ear_l']-o)/k)
        z=np.load(f); s.D,s.lo,s.g=z['D'],z['lo'],float(z['g']); s.er=float(z['er']); s.eye,s.mouth,s.nose,s.chin,s.crown,s.ear=[z[k] for k in('eye','mouth','nose','chin','crown','ear')]
    def __call__(s,q):
        from scipy.ndimage import map_coordinates; u=(q-s.lo)/s.g; m=A(s.D.shape)-1; v=np.clip(u,0,m); return map_coordinates(s.D,v.T,order=1,mode='nearest').astype(float)+np.linalg.norm(u-v,axis=1)*s.g
def rm(sdf,o,h,yaw=0,pitch=0,S=300,far=1.):
    """quick clay picture of a distance function (for looking only)"""
    y,p=math.radians(yaw),math.radians(pitch); f=A([math.sin(y)*math.cos(p),math.sin(p),math.cos(y)*math.cos(p)]); r=A([math.cos(y),0,-math.sin(y)]); u=np.cross(f,r); g=(np.arange(S)+.5)/S*2-1; X,Y=np.meshgrid(g,-g); P=A(o,float)+(X.ravel()[:,None]*r+Y.ravel()[:,None]*u)*h+f*far; t=np.zeros(S*S); on=np.arange(S*S)
    for _ in range(60): d=sdf(P[on]-f*t[on][:,None]); t[on]+=d*.8; on=on[(d>h*.002)&(t[on]<2.2*far)]
    Q=P-f*t[:,None]; e=h/S*1.2; n=np.zeros((S*S,3)); hit=t<2.1*far
    for v in A([[1,-1,-1],[-1,-1,1],[-1,1,-1],[1,1,1]],float): n[hit]+=v*sdf(Q[hit]+v*e)[:,None]
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; l=np.clip(n@unit(r*-.55+u*.75+f*.6),0,1)*.8+.2*np.clip(n@f,0,1); return (np.where(hit,.12+.85*l,.2).reshape(S,S)*255).astype(np.uint8)
def _near_py(p,Q,R):
    n=p.shape[0]; S=np.zeros(n); D=np.zeros(n)
    for j in range(n):
        best=1e18
        for i in range(Q.shape[0]-1):
            ax,ay,az=Q[i,0],Q[i,1],Q[i,2]; bx,by,bz=Q[i+1,0]-ax,Q[i+1,1]-ay,Q[i+1,2]-az; qx,qy,qz=p[j,0]-ax,p[j,1]-ay,p[j,2]-az; h=(qx*bx+qy*by+qz*bz)/(bx*bx+by*by+bz*bz); h=min(1.,max(0.,h)); d=math.sqrt((qx-h*bx)**2+(qy-h*by)**2+(qz-h*bz)**2); k=d-(R[i]+(R[i+1]-R[i])*h)
            if k<best: best=k; D[j]=d; S[j]=i+h
    return S,D
@lru_cache(1)
def _near(): return _njit(_near_py) or _near_py
class Vine:
    """a root along a spline: twisted strands, knots. sdf(p) for sculpting, coord(p)-> s 0..1 along it, angle round it, distance/radius for painting"""
    def __init__(v,ctrl,rad,M=34,n=4,tw=9.,ridge=.22,knob=.22,seed=0,flat=1.,bark=.005):
        v.Q=A(spline([A(x,float) for x in ctrl],M)); v.M=M; t=np.linspace(0,1,M); r=np.interp(t,np.linspace(0,1,len(rad)),rad); v.R=r*(1+knob*noise3(np.stack([t*len(ctrl)*2.4+seed*3.1,t*0+seed,t*0],1))); v.n,v.tw,v.ridge,v.seed,v.bark=n,tw,ridge,seed,bark
        T=np.gradient(v.Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; v.T=T; N=[unit(np.cross(T[0],[.3,.1,.9]))]
        for i in range(1,M): x=N[-1]-T[i]*(N[-1]@T[i]); N.append(unit(x))
        v.N=A(N); v.B=np.cross(T,v.N)
    def near(v,p):
        S,D=_near()(np.ascontiguousarray(p,float),v.Q,v.R)
        i=np.minimum(S.astype(int),v.M-2); h=(S-i)[:,None]; q=p-(v.Q[i]*(1-h)+v.Q[i+1]*h); N=v.N[i]*(1-h)+v.N[i+1]*h; B=v.B[i]*(1-h)+v.B[i+1]*h; return S/(v.M-1),np.arctan2((q*B).sum(1),(q*N).sum(1)),D,np.interp(S,np.arange(v.M),v.R)
    def uv(v,s,a,size=.5): L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v.Q,axis=0),axis=1))]; return a/(2*np.pi)+v.seed*.37,np.interp(s*(v.M-1),np.arange(v.M),L)/size
    def sdf(v,p):
        s,a,D,R=v.near(p); f=fold(a*v.n+s*v.tw*2+1.3*np.sin(s*17+v.seed),.8); d=(D-R*(1+v.ridge*(f-.62)*1.15))*.86
        if v.bark: j=d<R*.6; d[j]-=v.bark*np.minimum(R[j]/.06,1.3)*(rel('bark_oak',*v.uv(s[j],a[j]))-1)*1.3
        return d
    def coord(v,p): s,a,D,R=v.near(p); return s,a,D/R
def grow_bones(c,pre,parent,curve,n,r0,r1,end=None,skin=False):
    """n bones along a curve; returns names"""
    Q=A(spline([A(x,float) for x in curve],80)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; J=np.stack([np.interp(np.linspace(0,L[-1],n+1),L,Q[:,k]) for k in range(3)],1); out=[]
    for i in range(n): c.bone(f'{pre}_{i}',parent if i==0 else out[-1],J[i],J[i+1],r0+(r1-r0)*i/max(1,n-1),skin=skin); out.append(f'{pre}_{i}')
    return out
def follow(P,names,curve,floor=None,k=1.):
    """lay a chain of bones along a curve (absolute points, first point = where the chain starts; the curve is moved to where the parent has carried the start)"""
    c=P.c; pr=c.B(names[0])['p']; Rp,Pp=P.world(pr) if pr else (I3,np.zeros(3)); b0=c.h(names[0]); pos=Pp+Rp@(b0-(c.h(pr) if pr else 0)); Q=A(spline([A(x,float) for x in curve],60)); Q=Q+(pos-Q[0])*(1-np.linspace(0,1,60)[:,None]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; acc=0
    e=unit(Q[-1]-Q[-4])
    for nm in names:
        b=c.B(nm); u=b['t']-b['h']; l=np.linalg.norm(u); acc+=l; tg=A([np.interp(acc,L,Q[:,i]) for i in range(3)])+e*max(0,acc-L[-1]); d=unit(tg-pos); q=pos+d*l
        if floor is not None:
            f=max(floor,b['r']*.75)
            if q[1]<f: h=np.clip(f-pos[1],-l*.98,l*.98); g=unit(A([d[0],1e-6,d[2]+1e-6])*[1,0,1]); d=unit(g*math.sqrt(l*l-h*h)+A([0,h,0])); q=pos+d*l
        cur=Rp@(u/l); R=minrot(cur,d)@Rp; P.R[nm]=Rp.T@R; Rp=R; pos=q
    return pos
def kcurve(t,keys,lag=.03):
    """keyed curves [(time,points,'snap'),..]; every point further out arrives a little later: the whip"""
    n=len(keys[0][1]); out=[]
    for k in range(n):
        tt=t-lag*k; i=0
        while i<len(keys)-2 and tt>keys[i+1][0]: i+=1
        a,b=keys[i],keys[i+1]; f={'snap':snap,'ease':ease,'lin':lin}[b[2] if len(b)>2 else 'ease']((tt-a[0])/max(1e-6,b[0]-a[0])); out.append(A(a[1][k],float)*(1-f)+A(b[1][k],float)*f)
    return out
def felt_hat(o,up,h=.24,r=.075,droop=(0,0,1),k=.5,seed=0,seg=8,flat=1.):
    """pointy gnome hat: open brim at o, axis up, the tip falls over towards droop"""
    r_=np.random.default_rng(seed); up=unit(up); C=[A(o,float)]; d=up.copy(); n=5
    for i in range(n): d=unit(d+A(droop,float)*k*(i/n)**1.2+r_.normal(0,.07,3)); C.append(C[-1]+d*h/n)
    R=r*A([1.12,.95,.74,.50,.26,.03])*(1+r_.normal(0,.04,6)); return tube('x',[C[0]-up*.012]+C,np.r_[r*.98,R],seg,cap=False)
def p_felt(base='#a81c14',dark='#3c0806',o=(0,0,0),up=(0,1,0),band=None,patch=None,seed=0):
    def f(p,n,k):
        c=c_cloth(p,n,base,dark,seed,worn='#d06a4a'); h=(p-A(o,float))@unit(up); c=mix(c,dark,step(.1,.55,nz(p,16,seed))*.55); c=mix(c,'#241a10',step(.25,.6,nz(p,9,seed+4))*.6)
        if band: c=np.where((np.abs(h-.020)<.011)[:,None],mix(band,dark,.35+.4*nz(p,60)),c)
        if patch: q=np.linalg.norm(p-A(patch[0],float),axis=1); c=mix(c,patch[1],step(patch[2],patch[2]*.86,q)); c=mix(c,'#d8c890',(np.abs(q-patch[2]*.93)<.003)*(np.sin(np.arctan2(*(p-A(patch[0],float))[:,[0,1]].T)*18)>0)*.9)
        return c,.08
    return f
def p_bark(p,n,k,seed=0,base='#33271f',dark='#0f0b09',hi='#7b6958',moss=.5,size=.42):
    """photo bark in the colours given, with moss and lichen"""
    q=p*[1,.75,1]; bk=mix(photo(q,n,'bark_oak',size),photo(q,n,'root_bark',size*.8),step(-.2,.3,nz(p,6,seed+1))); l=lum(bk)/lum(bk).mean(); c=mix(base,hi,np.clip(.25+.9*nz(p,5,seed)+.5*np.clip(k.cav,0,1),0,1))*np.clip(.25+.80*l,.2,1.7)[:,None]; c=mix(c,dark,step(-.03,-.6,k.cav)*.85)
    mp=photo(p,n,'moss',.16); m=step(.05,.55,nz(p,6,seed+3)+.55*k.up-.35)*moss; c=mix(c,mp*A([.50,.62,.34]),m*np.clip(.35+mp[:,1]*1.6,0,1)); f1=worley(p*11+seed*2)[0]; return mix(c,mix('#7f8c74','#b0b096',.5+nz(p,90)),step(.24,.17,f1+.10*nz(p,50))*step(0,.4,nz(p,3,seed+5))*.6)
def candle(o,h=.10,r=.017,seed=0):
    r_=np.random.default_rng(seed); o=A(o,float); a=r_.normal(0,.004,2); m=tube('x',[o-[0,.02,0],o+[0,.004,0],o+[a[0],h*.55,a[1]],o+[a[0],h,a[1]],o+[a[0],h-.004,a[1]]],[r*1.7,r*1.35,r*1.02,r*.95,r*.3],5,cap=False)
    for i in range(1): t=r_.uniform(-.9,.9); q=A([math.sin(t),0,math.cos(t)])*r*.95; m+=tube('x',[o+[a[0],h,a[1]]+q*.9,o+[a[0],h*.72,a[1]]+q*1.15,o+[a[0],h*r_.uniform(.2,.5),a[1]]+q*1.12],[r*.25,r*.36,r*.1],3,cap=False)
    return m,tube('x',[o+[a[0],h-.002,a[1]],o+[a[0],h+.012,a[1]],o+[a[0]*1.4,h+.026,a[1]],o+[a[0]*1.8,h+.052,a[1]]],[.003,.0095,.0085,.0008],4,cap=False)
def p_wax(p,n,k): return mix('#d8c08a','#8a5a2c',step(-.2,.6,nz(p,30))*.8+.3*(k.ao<.6)),.55,.05
def p_flame(o): return lambda p,n,k:(ramp(np.clip((p[:,1]-o)/.05,0,1),'#3a5adc','#ffd060','#ffe9a0','#ff8a20'),.1,np.ones(len(p)))
def splinter(a,b,r,seg=4): a,b=A(a,float),A(b,float); return tube('x',[a,a+(b-a)*.45,b],[r,r*.72,r*.06],seg)

# ===================================================================== THE EVIL STUMP
def stump():
    c=Creature('stump','The Evil Stump','roots','a60',32,gore='root',note='A child cried here so long that the tree learned it. It feeds on tears, hats and gnomes. Ten roots; it laughs when you cut one.',weapon='roots',mass=900); c.H=1.45
    c.bone('hips',None,(0,0,0),(0,.13,0),.44); c.bone('head','hips',(0,.13,0),(0,1.05,0),.40)
    # ---- roots: azimuth, radii, bones, points (out, sideways, up)
    RT=[('r0',57,(.115,.082,.066,.056,.050,.034),6,[(.30,0,.13),(.56,.02,.14),(.86,.08,.42),(.90,.05,.95),(1.06,-.05,1.30),(1.42,-.05,1.20)]),     # the stabber
        ('r1',-53,(.110,.085,.068,.055,.044,.036),6,[(.30,0,.13),(.58,-.05,.10),(.95,-.12,.20),(1.15,-.08,.60),(1.28,.05,.86),(1.55,.12,.76)]),      # the hand
        ('r2',84,(.115,.085,.066,.048,.032,.013),6,[(.30,0,.13),(.60,0,.085),(.98,.22,.07),(1.38,-.06,.07),(1.72,-.16,.16),(1.72,.08,.46)]),
        ('r3',-86,(.120,.090,.070,.050,.034,.012),6,[(.30,0,.13),(.60,.05,.085),(1.0,-.22,.07),(1.36,.10,.06),(1.74,.14,.08),(1.98,-.06,.26)]),
        ('r4',126,(.105,.078,.060,.048,.036,.020),6,[(.28,0,.13),(.56,0,.22),(.78,0,.72),(.70,-.06,1.28),(.86,-.12,1.62),(1.20,-.16,1.50)]),          # the puppeteer
        ('r5',-124,(.105,.080,.062,.048,.036,.020),6,[(.28,0,.13),(.56,0,.20),(.86,.05,.58),(.92,.10,1.08),(.72,.16,1.42),(.82,.22,1.74)]),          # the candle bearer
        ('r6',158,(.105,.080,.060,.045,.030,.010),6,[(.28,0,.13),(.62,0,.08),(1.02,.18,.07),(1.36,-.12,.06),(1.66,-.10,.10),(1.86,.12,.30)]),
        ('r7',-162,(.110,.088,.070,.054,.036,.014),6,[(.28,0,.13),(.54,0,.26),(.60,.02,.82),(.42,.08,1.30),(.40,.16,1.66),(.70,.26,1.86)]),
        ('r8',14,(.060,.046,.036,.028,.021,.011),5,[(.33,.04,.10),(.56,.10,.06),(.80,.14,.16),(.82,.12,.42),(.66,.08,.55),(.475,.04,.535)]),         # wipes its tears
        ('r9',-13,(.065,.050,.040,.031,.024,.012),5,[(.33,-.03,.10),(.60,-.10,.06),(.90,-.12,.05),(1.10,.06,.055),(1.00,.24,.075),(.80,.20,.10)])]    # rocks its doll
    def W(az,v): a=math.radians(az); return A([math.sin(a)*v[0]+math.cos(a)*v[1],v[2],math.cos(a)*v[0]-math.sin(a)*v[1]])
    RC={n:[W(az,v) for v in pts] for n,az,_,_,pts in RT}; NB={n:nb for n,_,_,nb,_ in RT}; CH={}; VN={}
    for i,(n,az,rad,nb,_) in enumerate(RT): CH[n]=grow_bones(c,n,'hips',RC[n],nb,rad[0]*.9,rad[-1]*1.3); VN[n]=Vine(RC[n],[q*1.12 for q in rad],40,4 if rad[0]>.07 else 3,8+i%3*3,.30,.34,i,bark=.0075)
    # ---- one body: bark, and the face of a wailing child that the bark has grown over (sculpted from a real child's head)
    X_='expression/units/caucasian/'; HD=Head(age=.12,gender=.5,weight=.75,mouth=.72,face={X_+'eyebrows-left-inner-up':1.9,X_+'eyebrows-right-inner-up':1.9,X_+'mouth-depression':1.3,X_+'mouth-open':.5,X_+'nose-compression':.8,X_+'eye-left-opened-up':.15,X_+'eye-right-opened-up':.15})
    SC,O=.385,A([0,.725,.405]); SX=1.22; RH=R3(-9); EH=HD.eye; MH_=HD.mouth
    def toH(p):
        """from the stump into the child's head: wide, with bigger eyes and a wider mouth"""
        q=((p-O)@RH)/SC; q[:,0]/=SX; q=q+.045*np.stack([noise3(q*1.7),noise3(q*1.7+7),0*q[:,0]],1); sg=np.sign(q[:,0]); x=np.abs(q[:,0]); q=np.stack([x,q[:,1],q[:,2]],1)
        r=np.linalg.norm(q-EH,axis=1); q=EH+(q-EH)*(1-.30*np.exp(-(r/.40)**2))[:,None]; m=np.exp(-(((q[:,1]-MH_[1])/.38)**2+(q[:,0]/.55)**2)); q[:,0]*=1-.34*m; q[:,1]+=.15*m*np.minimum(q[:,0]/.25,1.5)**2; q[:,0]*=sg; return q
    def childf(q):
        """the real child's face, pushed: swollen lids, balled cheeks, the knot between the brows, folds round the wail"""
        a=sym(q); d=HD(q); d=smin(d,ell(a,(.40,-.40,.06),(.17,.14,.15)),.10); d=smin(d,chain(a,[(.08,.27,.27),(.20,.33,.25),(.36,.22,.16),(.52,.04,-.02)],[.040,.062,.056,.03],.04),.07); d=smin(d,chain(a,[(.09,-.16,.22),(.22,-.235,.205),(.38,-.17,.10)],[.022,.036,.022],.03),.05)
        d=smax(d,-chain(a,[(.035,.18,.36),(.050,.40,.34)],[.020,.008],.02),.045); d=smax(d,-chain(a,[(.15,-.27,.27),(.26,-.44,.24),(.31,-.66,.13),(.24,-.90,.04)],[.022,.030,.030,.015],.02),.06)
        d=smin(d,ell(a,(0,-.255,.385),(.105,.090,.10)),.05); d=smin(d,ell(a,(.085,-.275,.32),(.055,.050,.065)),.03); d=smax(d,-ell(a,(.050,-.315,.42),(.030,.024,.05)),.02); d=smin(d,ell(a,(0,.62,-.02),(.46,.40,.36)),.15)
        for h_ in (.50,.62,.75): d=smax(d,-chain(a,[(0,h_+.05,.31-.1*(h_-.5)),(.16,h_,.26-.1*(h_-.5)),(.34,h_-.10,.10)],[.012,.016,.006],.02),.05)
        return d
    ER=HD.er*SC/.70*1.02; EY=O+RH@(EH*[SX,1,1]*SC); MO=O+RH@(A([0,MH_[1]+.02,.10])*SC); eyl=[EY*[m,1,1] for m in (1,-1)]
    c.face(eye=(EY[0],EY[1]-.13,EY[2]),jaw=((0,MO[1]+.10-.13,.02),(0,MO[1]-.30,.36)),mouth=(0,MO[1]-.13,MO[2]),soft=.03)
    ang=[az for _,az,_,_,_ in RT[:8]]; top=lambda x,z:1.02-.10*z+.03*np.sin(np.arctan2(x,z)*5+1)
    fe=lambda p:np.sqrt((p[:,0]/.325)**2+((p[:,1]-.69)/.43)**2)
    HOOD=[Vine([(a_*1.10,b_,c_-.01) for a_,b_,c_ in q],r,22,3,5,.30,.30,40+i,bark=.007) for i,(q,r) in enumerate([
        ([(.05,1.10,.30),(.15,1.10,.42),(.275,.98,.405),(.335,.78,.36),(.325,.55,.38),(.265,.36,.46),(.30,.16,.50),(.42,.02,.60)],[.030,.060,.066,.060,.056,.062,.058,.040]),
        ([(-.02,1.12,.28),(-.12,1.12,.41),(-.255,1.03,.41),(-.345,.84,.35),(-.330,.60,.37),(-.285,.38,.45),(-.27,.20,.52),(-.40,.02,.62)],[.034,.070,.058,.064,.052,.064,.060,.040]),
        ([(.20,1.08,.28),(.36,.94,.25),(.405,.70,.24),(.36,.46,.34),(.37,.22,.44),(.55,.04,.46)],[.040,.052,.058,.050,.062,.040]),
        ([(-.24,1.06,.24),(-.38,.90,.24),(-.42,.62,.24),(-.37,.36,.36),(-.42,.14,.42),(-.60,.03,.42)],[.036,.056,.052,.060,.058,.040]),
        ([(-.24,.30,.44),(-.12,.245,.50),(.03,.235,.52),(.17,.27,.49),(.28,.36,.42)],[.030,.040,.036,.042,.026]),
        ([(.10,.24,.48),(.05,.14,.53),(.09,.06,.60),(.05,.02,.72)],[.034,.046,.044,.024])])]
    tearx=lambda y:EY[0]+.012+.020*np.sin((EY[1]-y)*13)+.10*np.clip(EY[1]-y,0,.4)**1.0*.55
    def tearw(p): return np.abs(np.abs(p[:,0])-tearx(p[:,1])+.004*noise3(p*30))+ .5*np.maximum(p[:,1]-(EY[1]-ER*.8),0)+.5*np.maximum(.24-p[:,1],0)+9*(p[:,2]<.25)
    CAV=[(MO+[0,.004,.02],(.104,.070,.06)),(MO+[0,-.01,-.09],(.120,.105,.10)),(MO+[0,-.03,-.22],(.085,.075,.13))]
    cave=lambda p:(lambda p:smin(smin(ell(p,*CAV[0]),ell(p,*CAV[1]),.03),ell(p,*CAV[2]),.03))(p+np.stack([0*p[:,0],np.minimum(4.6*p[:,0]**2,.07),0*p[:,0]],1))
    def tuv(p,th): return (th*3/(2*np.pi)+.03*np.sin(p[:,1]*5),p[:,1]/.92+.04*np.sin(th*3))
    def trunk(p):
        x,y,z=p.T; th=np.arctan2(x,z); rr=np.hypot(x,z); n=noise3(np.stack([np.sin(th)*2.,y*1.7,np.cos(th)*2.],1)+3); R=.405+.10*np.exp(-np.maximum(y,0)*5.)+.05*step(.6,1.05,y)+.04*np.sin(2*th+.6+y*1.5)*(z<.1)+.03*np.sin(3*th+1)+.02*n
        fl=sum(np.exp(-((((th-math.radians(a)+np.pi)%(2*np.pi))-np.pi)/.20)**2) for a in ang); R=R+.13*fl*np.exp(-np.maximum(y,0)*6.); g=fe(p); fr=z>0; R=R-fr*.10*step(1.12,.80,g)
        d=(rr-R)*.82-.030*np.where(fr,step(.95,1.25,g),1.)*(fold(th*9+3.*n+1.3*np.sin(y*6),.75)-.5)
        sq=lambda f_,o_:(lambda t_:(1-2*np.abs(t_-np.floor(t_)-.5))*np.abs(np.sin(np.floor(t_)*12.9+o_))**1.5)(th*f_/(2*np.pi)+o_+.25*np.sin(y*7)); sp=np.maximum(sq(11,.3),.55*sq(27,1.7))*(.10+.52*step(.15,-.35,z+.25*x)); d=smax(d,(y-top(x,z)-sp*step(.27,.36,rr))*.6,.012); d=smax(d,-np.maximum(rr-.33-.03*n,-(y-(top(x,z)-.05))),.016)      # the torn crown
        kn=ell(p,(-.40,.80,.10),(.085,.095,.10)); d=smin(d,kn,.04); d=smax(d,-ell(p,(-.475,.805,.12),(.036,.048,.05)),.012)
        for v in HOOD: d=smin(d,v.sdf(p),.022)
        ty=top(x,z); w=step(.55,.9,np.where(fr,g,2.))*step(ty+.01,ty-.07,y); jt=y>ty-.03; q=p[jt]; tq=np.arctan2(q[:,0],q[:,2]); d[jt]-=.005*(rel('wood_rough',q[:,1]/.8,tq*.44/.5,1.5)-1)*step(0,.08,(y-ty+.03)[jt]); j=(np.abs(d)<.06)&(w>0); d[j]-=.017*w[j]*(rel('bark_oak',*tuv(p[j],th[j]))-1)*1.4
        j=np.where((z>-.05)&(g<1.5)&(y>.28))[0]; q=p[j]; f=childf(toH(q))*SC*.82; gj=g[j]; l=np.abs(f)<.03; qq=q[l]; f[l]-=.0058*(rel('root_bark',*fuv(qq)[:2],2.6)-1)*step(1.0,.5,ew(qq))*step(1.0,.6,mw_(qq)); d[j]=smin(d[j],f,.035)
        tw=tearw(q); d[j]=d[j]+.011*np.exp(-(tw/.011)**2)-.005*np.exp(-((tw-.022)/.008)**2); d[j]=smax(d[j],-cave(q)*.9,.010)
        for e in eyl: d=np.maximum(d,-(np.linalg.norm(p-e,axis=1)-ER*.985))
        return np.maximum(d,-y-.01)
    ew=lambda p:np.exp(-(np.linalg.norm(sym(p)-EY,axis=1)/(ER*1.45))**4); mw_=lambda p:np.exp(-(np.linalg.norm((p-MO)/[1,1,2.5],axis=1)/.105)**4)
    def fuv(p):
        """the grain runs in rings round eyes and mouth, as round knots"""
        q=sym(p); a=q-EY; b=p-MO; w1=np.hypot(a[:,0],a[:,1]*1.15); w2=np.hypot(b[:,0]*.8,b[:,1])*.95; t=step(-.03,.03,w1-w2); w=w1*(1-t)+w2*t+.018*noise3(p*9); an=np.where(t<.5,np.arctan2(a[:,1],a[:,0])*.11,np.arctan2(b[:,1],b[:,0])*.13); return w/.24,an/.30,w
    def ptrunk(p,n,k):
        x,y,z=p.T; th=np.arctan2(x,z); rr=np.hypot(x,z); g=fe(p); bk=ph2('bark_oak',*tuv(p,th)); bk=bk.mean(0)*(.45*bk/bk.mean(0)+.55*rel('bark_oak',*tuv(p,th),4.)[:,None]**1.3); rgb=bk*mix(A([.80,.72,.66]),A([.62,.60,.62]),np.clip(.5+1.3*nz(p,2.6,2),0,1)); rgb=rgb*(.62+.5*np.clip(fold(th*9+3.*noise3(np.stack([np.sin(th)*2.,y*1.7,np.cos(th)*2.],1)+3)+1.3*np.sin(y*6),.75),0,1))[:,None]; rgb=mix(rgb,tint(bk,'#6e7074',1.),step(.0,.7,k.cav)*.45); rgb=mix(rgb,'#0d0806',step(-.05,-.8,k.cav)*.75)
        ms=step(.05,.50,nz(p,5,3)+.45*n[:,1]+.35*step(.35,.0,y)+.25*(z<0)-.30); mp=photo(p,n,'moss',.22); rgb=mix(rgb,mp*A([.46,.62,.34]),ms*np.clip(.35+mp[:,1]*1.6,0,1)); li=worley(p*13+5)[0]+.12*nz(p,60); rgb=mix(rgb,mix('#8c9684','#b8b8a0',.5+nz(p,90)),step(.25,.18,li)*step(.1,.4,nz(p,3,5))*.55*(g>1.05))
        dl=(rr-.41)/.07; ts=top(x,z); wd=(y>ts-.035+.02*nz(p,30))&((n[:,1]>.30)|(rr<.36)|(y>ts+.03)); wp=photo(p,n,'wood_rough',.45,turn=(0,0,90)); eg=ph2('end_grain',x/.9+.5,z/.9+.5); wc=np.where((n[:,1]>.6)[:,None],eg*A([.40,.34,.28]),mix(tint(wp,'#7a7064',.8)*.42,wp*A([.62,.50,.38]),step(.0,.4,nz(p,5,21)))*(.55+.75*step(ts-.05,ts+.28,y))[:,None]); wc=mix(wc,'#1c100a',step(-.0,-.6,k.cav)*.7); wc=mix(wc,mp*.6,step(.2,.5,nz(p,7,8))*(n[:,1]>.6)*.8); rgb=np.where(wd[:,None],wc,rgb); gl=np.full(len(p),.10)
        # the face: young wood, thin skinned, wept raw
        fr=(z>.12)*step(1.02,.80,g+.10*nz(p,8)); u,v,w=fuv(p); fb=ph2('root_bark',u,v); fl=lum(fb)/_mean('root_bark'); sk=mix('#94806a','#62584c',np.clip(.45+1.0*nz(p,6,4),0,1))*np.clip(.62+.22*fl+.16*rel('root_bark',u,v,3.),.2,1.5)[:,None]; sk=mix(sk,'#b9a488',np.clip(k.cav,0,1)*.60); q=sym(p); ed=np.linalg.norm(q-EY,axis=1)/ER; sk=mix(sk,'#6e2f22',step(1.75,1.02,ed)*.72); sk=mix(sk,'#7c3a2a',np.exp(-(np.linalg.norm((p-O-RH@(HD.nose*SC))/[1.3,.9,1.],axis=1)/.045)**2)*.6); sk=mix(sk,'#6a3a2c',np.exp(-(np.linalg.norm((q-EY-[.045,-.13,.0])/[1.3,1,1.6],axis=1)/.055)**2)*.45)
        sk=mix(sk,mp*.55,step(.25,.6,nz(p,6,11)+.25*(y>.88)-.2*(g<.6))*.7); sk=mix(sk,'#120a07',step(-.10,-.75,k.cav)*.85); rgb=mix(rgb,sk,fr); gl=np.where(fr>.5,.16+.12*step(1.6,1.1,ed),gl)
        tw=tearw(p); tr=step(.0135,.007,tw)*(y<EY[1]-ER*.55); rgb=mix(rgb,mix('#2a0b04','#a04a0c',step(.2,.9,noise3(p*[50,9,50])*.5+.5+.5*k.up)),tr*.92); rgb=mix(rgb,'#24110a',step(.036,.012,tw)*(y<EY[1])*(1-tr)*.65); gl=np.maximum(gl,tr*.85)
        # the mouth: wet red wood, amber fire far down
        cv=cave(p); lz=MO[2]+.035-1.6*(x/1.)**2; ins=step(.012,.002,np.abs(cv))*step(lz+.012,lz-.018,z)*(g<1); dp=np.clip((MO[2]-.01-z)/.24,0,1); rib=.5+.5*np.sin(z*150+5*nz(p,14)); dp=dp*np.exp(-(((x/.075)**2+((y-MO[1]+.03)/.070)**2))**1.5); am=ramp(np.clip(dp*1.35-.06+.10*rib,0,1),'#1c0604','#4a1006','#a03a08','#e88a18','#ffc850')*(.45+.55*rib)[:,None]/np.clip(.30+.70*k.ao**1.15,.35,1)[:,None]*.8; rgb=mix(rgb,am,ins); lip=step(.035,.004,np.abs(cv))*(z>lz-.03)*(z>.3)*(1-ins)*(np.abs(x)<.14); rgb=mix(rgb,'#5a1c12',lip*.70); gl=np.maximum(gl,np.maximum(ins*.75,lip*.5)); em=ins*np.clip(dp*1.3-.12,0,1)*.8
        wx=step(.42,.50,noise3(np.stack([th*9,y*.9,y*0],1)+2)+.32*step(.85,1.02,y))*step(.80,.95,y)*(z>.1)*(~wd); rgb=mix(rgb,ph2('wax_red',th*2,y*3)*A([.62,.5,.5]),wx*.9); gl=np.maximum(gl,wx*.42); return rgb,gl,em
    FC=O+A([0,-.06,.06]); c.part('trunk',trunk,(-.80,-.01,-.80),(.80,1.62,.84),.0085,7300,ptrunk,bones=['hips','head'],dens=1.3,bump=lambda p:.0016*nz(p,55),p=3,focus=[(FC,.30,3.5),(MO,.13,8),(EY+[0,0,.03],.10,10),(EY*[-1,1,1]+[0,0,.03],.10,10)])
    for s,m in (('l',1),('r',-1)):
        c.eye(s,ER,iris='#c87410',white='#a89468',pupil='round',psize=.30,isize=.64,glow=.40,look=(-.06*m,.10,1),veins=1.); e=EY*[m,1,1]; P0_=c.parts[-1]['paint']
        def wet(p,n,k,P0_=P0_,e=e):
            r,g_,em=P0_(p,n,k); q=(p-e)/ER; sh=step(.10,.52,q[:,1]+.10*q[:,0]*np.sign(e[0])*-1); r=mix(r,'#5a120a',step(.45,.85,np.hypot(q[:,0],q[:,1]*1.2))*.65); return r*(1-.72*sh)[:,None],g_,em*(1-sh)
        c.parts[-1]['paint']=wet
    # teeth: splinters round the lips, two rows; strings of sap
    r=np.random.default_rng(4); TU,TL,SP=Mesh(),Mesh(),Mesh(); onto=lambda a:MO+[.079*math.sin(a),.071*math.cos(a),.012-.030*abs(math.sin(a))]
    lipy=lambda x,u_:MO[1]-min(4.6*x*x,.07)+u_*.070*math.sqrt(max(.08,1-(x/.108)**2))
    for i,x in enumerate((-.088,-.068,-.049,-.030,-.012,.008,.030,.052,.072,.090)): h=(.028,.042,.026,.036,.022,.040,.028,.050,.030,.024)[i]; y=lipy(x,1); z=MO[2]+.018-2.6*x*x; TU+=tube('x',[(x,y+.020,z-.010),(x*.98,y-.002,z),(x*.94+r.normal(0,.004),y-h*.55,z+.004),(x*.88+r.normal(0,.006),y-h,z-.006)],[.0125,.0120,.0085,.001],6)
    for i,x in enumerate((-.076,-.054,-.033,-.010,.014,.036,.058,.080)): h=(.022,.036,.024,.030,.020,.034,.040,.022)[i]; y=lipy(x,-1); z=MO[2]+.012-2.6*x*x; TL+=tube('x',[(x,y-.018,z-.010),(x*.98,y+.002,z),(x*.95+r.normal(0,.004),y+h*.55,z+.004),(x*.90+r.normal(0,.006),y+h,z-.004)],[.0120,.0115,.0080,.001],6)
    pt=lambda p,n,k:(mix(photo(p,n,'bone_old',.10)*A([.80,.66,.42]),'#2a1408',step(-.2,.6,nz(p*[1,.2,1],60))*.75),.45); c.mesh('teeth_u',TU,pt,rigid='head'); c.mesh('teeth_l',TL,pt,rigid='jaw')
    for x in (-.034,.022): SP+=tube('x',[MO+[x,.066,-.004],MO+[x*1.1,.01,-.010],MO+[x*1.3,-.062,-.004]],[.0045,.0016,.0042],4)
    c.mesh('sapstrings',SP,lambda p,n,k:(mix('#8a3208','#e08a20',.5+.5*nz(p,30)),.9,.15),rigid='head')
    tg=[MO+A(v) for v in ((0,-.060,-.12),(.006,-.052,-.055),(-.006,-.046,-.005),(.012,-.052,.028),(.022,-.074,.044))]; c.bone('tongue0','jaw',tg[0],tg[2],.02,skin=False); c.bone('tongue1','tongue0',tg[2],tg[4],.015,skin=False); c.mesh('tongue',tube('x',spline(tg,9),np.interp(np.linspace(0,1,9),[0,.6,1],[.034,.028,.010]),8),lambda p,n,k:(mix(tint(photo(p,n,'flesh_raw',.12),'#6a2418',.7),'#a8583a',.35*np.abs(np.sin(p[:,2]*170+p[:,1]*90))),.7),bones=['tongue0','tongue1'],p=3)
    # the ten roots
    def proot(n):
        v=VN[n]; i=int(n[1]); stab=n=='r0'
        def f(p,nn,k):
            s,a,q=v.coord(p); bk=ph2('bark_oak',*v.uv(s,a)); rgb=bk*A([.80,.70,.63]); rgb=mix(rgb,tint(bk,'#6e7074',1.),step(0,.7,k.cav)*.4); rgb=mix(rgb,'#0d0806',step(-.05,-.8,k.cav)*.7); tip=step(.62,.97,s+.10*nz(p,8,i)); rgb=mix(rgb,mix('#6e4a34','#3a1c14',.5+.9*nz(p,14,i))*np.clip(.5+.6*lum(bk)/_mean('bark_oak'),.3,1.5)[:,None],tip*.85); rgb=mix(rgb,'#1c0f0a',np.exp(-((s*(11+i%3)%1)-.5)**2/.004)*.45)
            mp=photo(p,nn,'moss',.20); ms=step(.10,.55,nz(p,6,i+3)+.55*k.up-.42)*step(.9,.5,s); rgb=mix(rgb,mp*A([.46,.62,.34]),ms*np.clip(.35+mp[:,1]*1.6,0,1)); dirt=step(.10,.0,p[:,1])*.45; rgb=mix(rgb,photo(p,nn,'soil_black',.4),dirt); gl=.10+.16*tip
            if stab: bl=step(.10,.30,noise3(p*[34,9,34]+3)+.5*step(.80,1.,s)-.15)*step(.66,.84,s); rgb=mix(rgb,mix('#4a0a06','#1c0403',.5+nz(p,40)),bl*.88); gl=gl+.40*bl
            return rgb,gl
        return f
    for n,az,rad,nb,_ in RT:
        v=VN[n]; lo,hi=v.Q.min(0)-.19,v.Q.max(0)+.19; sd=v.sdf; r=np.random.default_rng(int(n[1])+70); o,d=v.Q[-1],unit(v.Q[-1]-v.Q[-4]); x=unit(np.cross([0,1,0],d)); y=np.cross(d,x); fg=[]; big=rad[0]>.07
        if n=='r0':                                                                    # the stabber: a hard point with thorns
            sd=lambda p,sd=sd,o=o,d=d:smin(sd(p),np.minimum(cap(p,o-d*.05,o+d*.26,.044,.002),np.minimum(cap(p,o-d*.12+[0,.02,0],o-d*.20+[0,.11,.0],.020,.002),cap(p,o-d*.18-[0,.02,0],o-d*.27-[0,.105,.0],.020,.002))),.014); hi=np.maximum(hi,o+.30)
        else:                                                                          # rootlets like fingers
            fs=((-.9,.3),(-.35,.75),(.3,.8),(.85,.35),(.2,-.95)) if n=='r1' else [(math.cos(a),math.sin(a)) for a in r.uniform(0,6.28,1)[0]+A([0,2.2,4.1])[:3 if big else 2]]; k_=1. if n=='r1' else .8 if big else .5; r0=v.R[-1]*.80
            for j,(sx,sy) in enumerate(fs): e=(x*sx+y*sy)*k_*(1+r.normal(0,.12)); g_=k_*r.uniform(.8,1.25); fg.append(Vine([o-d*.05,o+d*.04*g_+e*.042,o+d*.11*g_+e*.078,o+d*.18*g_+e*.055-y*.02,o+d*.235*g_+e*.014-y*.05],[r0,r0*.85,r0*.65,r0*.45,.003],16,3,6,.2,.45,j+20))
            sd=lambda p,sd=sd,fg=fg,o=o:smin(sd(p),local(p,o,.42,lambda q:np.minimum.reduce([f.sdf(q) for f in fg])),.012); hi=np.maximum(hi,o+.28); lo=np.minimum(lo,o-.28)
        c.part(n,sd,np.maximum(lo,[-9,-.02,-9]),hi,.0085 if big else .0065,{'r0':480,'r1':700,'r8':280,'r9':260}.get(n,440),proot(n),bones=CH[n],dens=.80 if big else 1.,p=5,bump=lambda p:.0012*nz(p,60))
        r=np.random.default_rng(int(n[1])+50); H=Mesh()                                        # hair roots
        for j in range(5 if big else 3): i=int(v.M*r.uniform(.25,.92)); o=v.Q[i]; e=unit(v.N[i]*r.normal()+v.B[i]*r.normal()); L=r.uniform(.12,.30); dn=A([0,-.12 if o[1]>.3 else .02,0]); H+=tube('x',[o+e*v.R[i]*.5,o+e*(v.R[i]+L*.30)+v.T[i]*L*.25+dn*.3,o+e*(v.R[i]+L*.50)+v.T[i]*L*.7+dn,o+e*(v.R[i]+L*.4)+v.T[i]*L*1.05+dn*1.9],[v.R[i]*.36,.012,.007,.001],3,cap=False)
        H.map(lambda q:np.maximum(q,[-9,.006,-9])); c.mesh(n+'_hair',H,lambda p,nn,k:(photo(p,nn,'root_bark',.25)*A([.62,.50,.42]),.08),bones=CH[n],dens=.6)
    # red candles that the gnomes keep burning on its crown, their wax runs over its brow; the axe of the one who tried
    CW,FL=Mesh(),[]
    for i,(x,z,h,rr) in enumerate(((.15,.33,.11,.024),(-.04,.33,.06,.021),(-.22,.33,.13,.025),(.31,.22,.075,.022))): ys=np.linspace(1.35,.85,120); o=A([x,ys[np.argmax(trunk(np.stack([ys*0+x,ys,ys*0+z],1))<0)]-.012,z]); a,b=candle(o,h,rr,i); CW+=a; FL.append((o[1]+h,b))
    c.mesh('candles',CW,lambda p,n,k:(ph2('wax_red',np.arctan2(p[:,0],p[:,2])*2,p[:,1]*5)*A([.80,.62,.60]),.42,.04),rigid='head',dens=.9)
    for i,(y,b) in enumerate(FL): c.mesh(f'flame{i}',b,p_flame(y),rigid='head',shade=0)
    ax=[A(v) for v in ((.05,.93,-.235),(.17,1.20,-.38),(.31,1.47,-.55))]; c.mesh('axe_haft',tube('x',spline(ax,6),[.017,.018,.018,.017,.019,.022],7),lambda p,n,k:c_wood(p,n,'#6a4a2c','#20140c',ax[2]-ax[0]),rigid='head')
    u=unit(ax[2]-ax[0]); w=unit(np.cross(u,[0,.2,1])); fr=unit(np.cross(w,u)); o=ax[0]+u*.055; HB=Mesh(); prof=[(-.050,.045,.020),(-.040,-.045,.020),(.030,-.030,.013),(.115,-.085,.002),(.130,-.005,.001),(.115,.090,.002),(.030,.034,.013)]; V=A([o-fr*a*1.0+u*b+w*s_*t for s_ in (1,-1) for a,b,t in prof]); T_=[[0,i,i+1] for i in range(1,6)]; T_=T_+[[a+7,c_+7,b+7] for a,b,c_ in T_]+[t for i in range(7) for t in ([i,i+7,(i+1)%7],[(i+1)%7,i+7,(i+1)%7+7])]; HB.add('x',V,T_,np.zeros((14,2))); c.mesh('axe_head',HB,lambda p,n,k:(photo(p,n,'iron_rust',.25)*.9,.35),rigid='head')
    # ---- cuts
    c.cut('head','head',.10,r=1.)
    for n,*_ in RT: c.cut(n,CH[n][1],.25)
    for n in ('r0','r1','r2','r3'): c.cut(n+'_tip',CH[n][3],.45)
    # ---- moving
    NM=[n for n,*_ in RT]; AZ={n:az for n,az,*_ in RT}
    def sway(n,u,amp=1.,f=1,ph=0.):
        """the idle curve of a root, breathing and searching"""
        i=int(n[1]); d=W(AZ[n],(1,0,0)); t=W(AZ[n],(0,1,0)); o=[]; low=n in('r2','r3','r6','r9'); g=.35 if n in('r8','r9') else 1.
        for k,p in enumerate(RC[n]): a=amp*g*max(0,k-1)/4; w=2*math.pi*(u*f-.17*k)+i*1.7+ph; o.append(p+t*a*.15*math.sin(w)+d*a*.05*math.sin(w*1+1)+A([0,a*(.03 if low and k<4 else .11)*math.sin(w+1.9)*(.6+.4*math.cos(i)),0]))
        return o
    def lay(P,cur): 
        for n in NM: follow(P,CH[n],cur[n],floor=.03)
    def hd(P,x=0,y=0,z=0,jaw=0,ey=(0,0)): P.rot('head',x,y,z); P.rot('jaw',jaw); [P.rot(e,-ey[1],ey[0]) for e in('eye_l','eye_r')]; P.rot('tongue1',0,0,0)
    def idle(P,t,u):
        cur={n:sway(n,u) for n in NM}; k=ease((u-.15)/.2)*(1-ease((u-.55)/.15)); cur['r8']=[p+A([0,.05*k*math.sin(u*2*math.pi*6),0])*(j>3)+A([.10,-.10,.16])*(1-k)*(j/5)**2 for j,p in enumerate(RC['r8'])]
        b=wave(u*2); P.move('head',0,.006*b,0); hd(P,1.5*b,3*wave(u),2.2*wave(u,.3),3+2.5*wave(u*2,.2)+1.6*wave(u*9)*max(0,wave(u,.6)),(10*wave(u,.35),4*wave(u*2,.1))); P.rot('tongue0',4*wave(u*3),7*wave(u*2)); lay(P,cur)
    clip(c,'idle',5.,idle,True)
    B={n:RC[n][0] for n in NM}; g=lambda n,*v:[B[n]]+[A(x,float) for x in v]
    def act(name,dur,keys,face,ev,lag=.03,amp=1.,loop=False,wob=None):
        """keys: {root:[(time,curve or None = idle place,ease)..]}; face(P,t,u)"""
        def f(P,t,u):
            cur={}
            for n in NM: s=sway(n,u,amp,max(1,round(dur/4))); cur[n]=kcurve(t,[(x[0],s if x[1] is None else x[1],*x[2:]) for x in keys[n]],lag) if n in keys else s
            if wob: wob(cur,t,u)
            face(P,t,u); lay(P,cur)
        clip(c,name,dur,f,loop,events=ev)
    up=lambda n,h=1.75,o=.55,s=0.:[B[n]]+[W(AZ[n],(r_,s*q,y)) for r_,y,q in ((.45,.35,.2),(o*.95,h*.5,.6),(o*.8,h*.78,.8),(o*1.05,h,1.),(o*1.6,h*.98,1.1))]
    P_=lambda t,a,b:ease((t-a)/(b-a))
    act('atk1',1.5,{'r0':[(0,None),(.50,g('r0',(.42,.35,.20),(.62,.95,-.05),(.50,1.55,-.15),(.38,1.85,.25),(.22,1.72,.72)),'ease'),(.66,g('r0',(.36,.42,.62),(.27,.72,1.05),(.16,.95,1.50),(.06,1.08,1.95),(0,1.12,2.45)),'snap'),(.88,g('r0',(.36,.40,.62),(.29,.68,1.02),(.16,.92,1.46),(.06,1.04,1.90),(0,1.06,2.36)),'lin'),(1.5,None)],'r4':[(0,None),(.5,up('r4',1.9,.5)),(.9,None),(1.5,None)]},
        lambda P,t,u:hd(P,-9*P_(t,0,.5)*(1-P_(t,.5,.62))+12*P_(t,.5,.64)*(1-P_(t,.9,1.4)),8*P_(t,0,.5)*(1-P_(t,.5,.64)),0,4+18*P_(t,.45,.62)*(1-P_(t,.9,1.4)),(0,-4)),{'hit':.66},.012)
    act('atk2',1.7,{'r3':[(0,None),(.55,g('r3',(-.62,.35,-.12),(-1.02,.72,-.50),(-1.28,1.05,-.85),(-1.30,1.40,-1.15),(-1.05,1.62,-1.40)),'ease'),(.78,g('r3',(-.50,.38,.35),(-.58,.62,.85),(-.38,.80,1.35),(.02,.92,1.72),(.42,.96,1.90)),'lin'),(.95,g('r3',(-.32,.35,.45),(-.02,.52,.82),(.50,.68,1.05),(1.02,.80,1.05),(1.50,.95,.85)),'snap'),(1.7,None)],'r2':[(0,None),(.55,up('r2',1.2,.9)),(1.1,None),(1.7,None)]},
        lambda P,t,u:hd(P,0,-18*P_(t,0,.5)*(1-P_(t,.55,.9))+16*P_(t,.55,.92)*(1-P_(t,1.0,1.6)),-5*P_(t,0,.5)*(1-P_(t,.55,.9))+7*P_(t,.55,.92)*(1-P_(t,1.0,1.6)),5+12*P_(t,.4,.7)*(1-P_(t,1.,1.5)),(-12*(1-P_(t,.5,.9)),0)),{'hit':.80},.018)
    act('atk_grab',2.4,{'r1':[(0,None),(.45,g('r1',(-.60,.25,.45),(-.95,.70,.40),(-1.0,1.20,.55),(-.80,1.45,.90),(-.55,1.40,1.25))),(.64,g('r1',(-.42,.38,.65),(-.32,.68,1.08),(-.20,.95,1.45),(-.08,1.12,1.85),(0,1.15,2.25)),'snap'),(.95,g('r1',(-.45,.38,.62),(-.42,.72,1.02),(-.12,1.02,1.32),(.22,1.15,1.45),(.25,1.08,1.05)),'ease'),(1.45,g('r1',(-.55,.25,.55),(-.62,.62,.85),(-.34,.92,.98),(.05,.80,.92),(.05,.55,.72)),'ease'),(1.85,g('r1',(-.55,.25,.55),(-.62,.62,.85),(-.34,.92,.98),(.05,.78,.88),(.04,.52,.68)),'lin'),(2.4,None)],'r0':[(0,None),(.6,up('r0',1.7,.7,-.2)),(1.3,g('r0',(.50,.30,.55),(.66,.70,.88),(.42,.98,1.05),(.05,.95,1.08),(-.18,.75,.95))),(1.85,g('r0',(.50,.30,.55),(.66,.70,.88),(.42,.98,1.05),(.05,.95,1.08),(-.18,.72,.92))),(2.4,None)]},
        lambda P,t,u:(hd(P,-6*P_(t,.7,1.3)*(1-P_(t,1.9,2.3)),0,3*wave(t*4)*P_(t,1.3,1.5)*(1-P_(t,1.8,2.1)),4+30*P_(t,.9,1.4)*(1-P_(t,1.45,1.55))+26*P_(t,1.58,1.68)*(1-P_(t,1.72,1.80))+16*P_(t,1.82,1.9)*(1-P_(t,1.95,2.2)),(0,-6*P_(t,.9,1.3)*(1-P_(t,1.8,2.2)))),P.rot('tongue0',-25*P_(t,1.,1.4)*(1-P_(t,1.6,1.9)),0)),{'hit':.64,'bite':1.5},.012)
    def giggle(cur,t,u):
        k=ease(u/.12)*(1-ease((u-.85)/.15)); s=math.sin(t*2*math.pi*5)
        for j,n in enumerate(NM[:8]): cur[n]=[p+A([0,.045*s*(-1)**j,0])*k*(q/5)*(q>1) for q,p in enumerate(cur[n])]
        cur['r8']=[p*(1-k)+A(q)*k for p,q in zip(cur['r8'],g('r8',(.20,.09,.62),(.24,.20,.78),(.20,.36,.76),(.10,.44,.64),(-.06,.44+.012*s,.52)))]
    act('sig_laugh',2.4,{},lambda P,t,u:(lambda k,s:(P.move('head',0,.012*s*k,0),hd(P,(-9+4*s)*k,5*wave(u*2)*k,7*wave(u*1.5)*k,4+(13+8*s)*k,(0,7*k))))(ease(u/.12)*(1-ease((u-.85)/.15)),math.sin(t*2*math.pi*5)),{'voice':.1},amp=1.3,wob=giggle)
    def sing(cur,t,u):
        for n in NM[:8]:
            i=int(n[1]); d,t_=W(AZ[n],(1,0,0)),W(AZ[n],(0,1,0)); h=1.45+.22*(i%3); cur[n]=[B[n]]+[d*r_+t_*.20*math.sin(2*math.pi*(u-.10*q))*q/5*(1 if d[0]>0 else -1)+A([0,y*h/1.7,0]) for q,(r_,y) in enumerate(((.50,.20),(.85,.62),(.92,1.10),(.98,1.50),(1.25,1.72)),1)]
        b=.5+.5*math.sin(2*math.pi*(u*2-.2)); cur['r1']=g('r1',(-.50,.18,.60),(-.52,.50,1.00),(-.40,.82,1.32),(-.26,1.02+.05*b,1.52-.10*b),(-.18,1.10+.16*b,1.72-.42*b))
    act('sig_charm',4.,{},lambda P,t,u:hd(P,-5+2*wave(u*2),7*wave(u),9*wave(u,.25),9+6*wave(u*2,.1)+2*wave(u*6),(0,8)),{'voice':.1},loop=True,wob=sing)
    slam=lambda n,k=1.:[B[n]]+[W(az_,(r_,0,y)) for az_ in [AZ[n]*k] for r_,y in ((.60,.24),(1.0,.16),(1.4,.07),(1.8,.05),(2.15,.05))]
    rg={n:[(0,None),(.60,up(n,1.95,.55)),(.85,up(n,2.05,.42)),(1.02,slam(n,.62),'snap'),(1.35,slam(n,.62)),(2.2,None)] for n in ('r0','r1','r2','r3')}; rg.update({n:[(0,None),(.6,up(n,1.9,.5)),(.9,up(n,2.0,.4)),(1.08,slam(n,.95),'snap'),(1.4,slam(n,.95)),(2.2,None)] for n in('r4','r5','r6','r7')})
    def shake(cur,t,u):
        k=P_(t,.3,.6)*(1-P_(t,.85,.95))
        for j,n in enumerate(NM[:8]): cur[n]=[p+A([.035*math.sin(t*70+j+q),.02*math.sin(t*83+j),0])*k*q/5 for q,p in enumerate(cur[n])]
    act('sig_rage',2.2,rg,lambda P,t,u:(P.move('head',0,.03*P_(t,.2,.8)*(1-P_(t,.9,1.0)),0),hd(P,-14*P_(t,.1,.6)*(1-P_(t,.88,1.0))+13*P_(t,.9,1.02)*(1-P_(t,1.3,1.9)),2*math.sin(t*60)*P_(t,.3,.6)*(1-P_(t,.9,1.)),0,5+26*P_(t,.2,.55)*(1-P_(t,1.2,1.8)),(0,6*P_(t,.1,.6)))),{'hit':1.02,'voice':.3},.012)
    def hit(m):
        k=lambda t:snap(t/.10)*(1-ease((t-.10)/.50)); act('hit_l' if m<0 else 'hit_r',.6,{},lambda P,t,u:hd(P,-7*k(t),m*13*k(t),m*8*k(t),4+20*k(t),(m*10*k(t),5*k(t))),{},wob=lambda cur,t,u:[cur.__setitem__(n,[p+(W(AZ[n],(-.10,0,.12))+A([-m*.06,0,0]))*k(t)*(q/5)*(1 if n<'r8' else .4) for q,p in enumerate(cur[n])]) for n in NM])
    hit(-1); hit(1)
    act('stagger',1.8,{n:[(0,None),(.25,up(n,1.5,.8,.25)),(1.1,slam(n,1.)),(1.8,None)] for n in NM[:8]},lambda P,t,u:(lambda k:hd(P,10*k+3*wave(t*3)*k,9*wave(t*2)*k,9*wave(t*1.5)*k,5+17*k,(12*wave(t*3)*k,-10*k)))(snap(t/.2)*(1-ease((t-1.2)/.6))),{},.03)
    limp={n:[B[n]]+[W(AZ[n]+j*(-1)**int(n[1]),(r_*s_,0,y)) for j,r_,y in ((3,.62,.16),(12,.95,.06),(26,1.25,.05),(30,1.60,.04),(16,1.90,.04))] for n in NM for s_ in [1. if n<'r8' else .62]}
    act('die',3.2,{n:[(0,None),(.45,up(n,2.0 if n<'r8' else .9,.55),'snap'),(1.25,up(n,2.05 if n<'r8' else .9,.62)),(1.75+.07*(int(n[1])%4),limp[n],'lin'),(3.2,limp[n])] for n in NM},lambda P,t,u:(P.move('head',0,.03*P_(t,.1,.5)*(1-P_(t,1.2,1.6))-.035*P_(t,1.5,2.2),0),hd(P,-13*P_(t,0,.4)*(1-P_(t,1.2,1.8))+13*P_(t,1.5,2.3),3*math.sin(t*50)*(t<1.3)*P_(t,.2,.5),-9*P_(t,1.4,2.4),5+30*P_(t,.05,.4)-7*P_(t,1.5,2.4),(8*P_(t,1.4,2.2),16*P_(t,.3,1.8)))),{'voice':.1,'fall':1.7},.02,amp=0)
    def walk(P,t,u):                                                                        # drags itself: front roots reach, dig in and pull; the rest push
        P.move('hips',0,.045*(.5+.5*wave(u*2,-.15)),.05*wave(u*2)); P.rot('hips',4*wave(u*2,.1),4*wave(u),4*wave(u,.25)); hd(P,-3,-5*wave(u),-5*wave(u,.2),6+6*max(0,wave(u*2)),(0,3)); cur={n:sway(n,u,.8) for n in NM}
        for n,ph in (('r1',0.),('r0',.5),('r2',.25),('r3',.75),('r6',.12),('r9',.6)):
            q=(u+ph)%1.; f=n in('r0','r1','r9'); e=RC[n][-1] if n!='r0' else W(AZ[n],(1.6,0,0)); z=.42*(.5-q/.6) if q<.6 else .42*(-.5+ease((q-.6)/.4)); y=0 if q<.6 else .35*math.sin(math.pi*(q-.6)/.4); tip=A([e[0]*.9,.05+y,e[2]+z]); b=B[n]; cur[n]=[b]+[b+(tip-b)*s_+A([0,h*(1.+.5*(y>0)),0]) for s_,h in ((.18,.10),(.40,.22),(.62,.20),(.82,.06),(1.,0))]
        lay(P,cur)
    clip(c,'walk',2.4,walk,True,speed=.42/(.6*2.4),events={'step':0.,'step2':1.2}); return c

# ===================================================================== small tools for the rest
def doll_bones(c,H,head,torso,neck,sh,hip,arm,ankle,foot,lean=0.,down=55.,fwd=10.,elbow=18.,stance=6.,toeout=14.,r=1.,ra=1.,rl=1.):
    """a biped of any (small) size: same bone names as kit.biped, all lengths in metres; radii follow from the sizes"""
    c.H=H; hy=H-head-neck-torso; y=lambda a,L:A([0,math.cos(math.radians(a))*L,math.sin(math.radians(a))*L]); P=A([0,hy,0]); a=P+[0,torso*.25,0]; b=a+y(lean,torso*.35); k=b+y(lean,torso*.40); n=k+y(lean,neck); w=(sh+hip)*.62*r
    for q in (('hips',None,P,a,w),('spine','hips',a,b,w),('chest','spine',b,k,w),('neck','chest',k,n,w*.4),('head','neck',n,n+A([0,head,0]),head*.42)): c.bone(*q)
    for sd,m in (('l',1),('r',-1)):
        S=k+A([m*sh,-torso*.08,0]); d=unit([m*math.cos(math.radians(down)),-math.sin(math.radians(down)),math.sin(math.radians(fwd))]); E=S+d*arm[0]; u=unit(d+A([0,0,math.tan(math.radians(elbow))])); W=E+u*arm[1]; T=W+u*arm[2]; g=arm[0]*.26*ra
        c.bone('uparm_'+sd,'chest',S,E,g); c.bone('forearm_'+sd,'uparm_'+sd,E,W,g*.85); c.bone('hand_'+sd,'forearm_'+sd,W,T,g*.8); c.limb('arm_'+sd,'uparm_'+sd,'forearm_'+sd,'hand_'+sd)
        h=P+A([m*hip,0,0]); L=hy-ankle; An=A([m*(hip+math.sin(math.radians(stance))*L),ankle,-foot*.15]); D=np.linalg.norm(An-h)*.52; K,An=ik(h,An,D,D,(m*.15,0,1)); t=math.radians(toeout); T=An*[1,0,1]+A([m*math.sin(t),0,math.cos(t)])*foot+[0,ankle*.4,0]; g=D*.30*rl
        c.bone('thigh_'+sd,'hips',h,K,g); c.bone('shin_'+sd,'thigh_'+sd,K,An,g*.8); c.bone('foot_'+sd,'shin_'+sd,An,T,g*.7); c.limb('leg_'+sd,'thigh_'+sd,'shin_'+sd,'foot_'+sd)
    c.phase={'leg_l':0.,'leg_r':.5}; return c
def leaf(m,o,d,n,L,w,curl=.2,two=True,lobes=0):
    """leaf at o growing along d, upper side n; folded along the middle. 4 tris (8 two-sided), lobes=1: ivy with five points"""
    d=unit(d); n=unit(A(n,float)-d*(A(n,float)@d)); x=np.cross(d,n); o=A(o,float); q=lambda a,b,c_:o+d*a*L+x*b*w+n*c_*L; tip=q(1.,0,-curl)
    if lobes: V=[o,q(.34,.62,-curl*.3),q(.42,.20,.06),q(.60,.34,-curl*.5),tip,q(.60,-.34,-curl*.5),q(.42,-.20,.06),q(.34,-.62,-curl*.3)]; T=[[0,1,2],[2,3,4],[0,2,6],[2,4,6],[6,4,5],[0,6,7]]
    else: V=[o,q(.42,.5,.10),q(.5,0,.0),tip,q(.42,-.5,.10)]; T=[[0,1,2],[1,3,2],[2,3,4],[0,2,4]]
    V=A(V); m.add('x',V,T,np.zeros((len(V),2)))
    if two: m.add('x',V-n*.0012*max(1,L/.05),[t[::-1] for t in T],np.zeros((len(V),2)))
    return m
def rock(o,r,seed=0,sub=(7,5),j=.16,ax=None):
    r_=np.random.default_rng(seed); m=sphere('x',1.,*sub); K=r_.normal(size=(5,3)); K/=np.linalg.norm(K,axis=1)[:,None]; c0=np.vstack([v for v,_,_ in m.parts.values()]).mean(0)
    def f(v):
        v=v-c0; 
        for k in K: h=v@k; v=v-k*np.maximum(0,h-.70)[:,None]                    # flat broken faces
        v=v*(1+j*noise3(v*1.7+seed*3.3))[:,None]*A(r,float); return (v@R3(*ax).T if ax else v)+A(o,float)
    return m.map(f)

# ===================================================================== FACES OF ROOTS (area 4). The wall is z=0, the middle of the face at y=.45
def root_face(id,name,note,hp,Z,seed):
    c=Creature(id,name,'roots','a4',hp,gore='root',note=note+' (wall relief: back at z=0, hang it so that y=.45 is eye height)',mass=80); c.H=.95; g=Z.get
    HD=Head(**Z['head']); SC,SX,mag,mwd=Z['fit']; O=A([0,Z['eye'][1],g('z0',.135)]); EH,MH_=HD.eye,HD.mouth; RH=R3(g('pitch',4),0,g('roll',0))
    def toH(p):
        q=((p-O)@RH)/SC; q[:,0]/=SX; q=q+g('wob',.05)*np.stack([noise3(q*1.7+seed),noise3(q*1.7+7+seed),0*q[:,0]],1); sg=np.sign(q[:,0]); q[:,0]=np.abs(q[:,0]); r=np.linalg.norm(q-EH,axis=1); q=EH+(q-EH)*(1-mag*np.exp(-(r/.40)**2))[:,None]; m=np.exp(-(((q[:,1]-MH_[1])/.36)**2+(q[:,0]/.55)**2)); q[:,0]*=1-mwd*m; q[:,0]*=sg; return q
    er=HD.er*SC/(1-mag)*1.02; E=O+RH@(EH*[SX,1,1]*SC); MO=O+RH@(MH_*SC); ex,ey_,ez=E; my=MO[1]; mz=MO[2]; mw,mo,mc=Z['mw'],Z['mo'],Z.get('mc',0.); Z['eye']=(ex,ey_,ez,er)
    c.bone('hips',None,(0,.18,.02),(0,.30,.02),.10); hy=.30; c.bone('head','hips',(0,hy,.03),(0,.62,.03),.30)
    c.face(eye=(ex,ey_-hy,ez-.03),jaw=((0,my+.05-hy,-.02),(0,my-.10-hy,.14)),mouth=(0,my-hy,MO[2]-.03),soft=.014)
    for s,m in (('l',1),('r',-1)): b=Z['brow_'+s] if 'brow_'+s in Z else Z['brow']; c.bone('brow_'+s,'head',A(b[0])*[m,1,1],A(b[-1])*[m,1,1],.032)
    TN=Z['tend']; VT={}
    for i,t in enumerate(TN): grow_bones(c,f't{i}','hips',t[0],3,t[1],t[2]*1.2); VT[i]=Vine(t[0],[t[1],t[1]*.8,t[1]*.55,t[2]],22,3,7,.2,.35,seed+i)
    w,h=Z['size']; S1=[Vine(v[0],v[1:],18,3,6,.2,.35,seed*3+i) for i,v in enumerate(Z['sym'])]; S2=[Vine(v[0],v[1:],20,3,6,.2,.35,seed*5+i) for i,v in enumerate(Z['one'])]
    BR={}; pf=lambda x,y:O[2]+.10
    ys=np.linspace(.42,-.1,140)
    def front(x,y): return ys[np.argmax(HD(toH(np.stack([ys*0+x,ys*0+y,ys],1)))<0)]
    for s,m in(('l',1),('r',-1)):
        pts=[A([q[0]*m,q[1]+ey_-g('ey0',ey_),0]) for q in (Z['brow_'+s] if 'brow_'+s in Z else Z['brow'])]; BR[s]=Vine([[q[0],q[1],front(q[0],q[1])+.006] for q in pts],Z['browr'],14,3,5,.25,.4,seed+m)
    MW,MOo=Z['mw'],Z['mo']; LU=lambda x:my+g('mc',0.)*x*x*18; UV=lambda p:(p[:,0]/.55+seed*.31,p[:,1]/.55)
    def grain(p):
        q=sym(p); a=q-E; b=p-MO; w1=np.hypot(a[:,0],a[:,1]*1.15); w2=np.hypot(b[:,0]*.7,b[:,1]); t=step(-.03,.03,w1-w2); an=np.where(t<.5,np.arctan2(a[:,1],a[:,0])*.07,np.arctan2(b[:,1],b[:,0])*.08); return (w1*(1-t)+w2*t+.030*noise3(p*7+3)+.012*noise3(p*23))/.30,an/.26
    def sdf(p):
        q=sym(p); x,y,z=p.T; edge=noise3(p*[9,9,0]+seed); d=ell(p,(0,.47,-.02),(w+.05,h+.05,.125))-.026*edge*step(.10,.03,z); d=d-.030*(rel('root_wall',*UV(p),3.)-1); d=d-.012*edge
        f=HD(toH(p))*SC*.82; f=smax(f,O[1]-1.13*SC-y,.05); j=np.abs(f)<.025; e=np.linalg.norm(q-E,axis=1); f[j]-=g('grain',.0042)*(rel('root_bark',*grain(p[j]),2.6)-1)*step(er*.95,er*1.5,e[j]); d=smin(d,f,.035)
        for v in S1: d=smin(d,v.sdf(q),.012)
        for v in S2: d=smin(d,v.sdf(p),.012)
        for v in BR.values(): d=smin(d,v.sdf(p),.010)
        d=np.maximum(d,-(e-er*.985)); d=smax(d,-cave(p),.006); return np.maximum(d,-z-.004)
    def cave(p): x=p[:,0]; return ell(p-np.stack([0*x,LU(x)-my,0*x],1),MO+[0,0,-.030],(MW,MOo,.075))
    C=Z['col']
    def pt(p,n,k):
        q=sym(p); x,y,z=p.T; tw=ph2('root_wall',*UV(p)); rgb=tw*A([.80,.72,.66]); rgb=mix(rgb,'#0b0806',step(-.0,-.7,k.cav)*.7)
        f=HD(toH(p))*SC; u,v=grain(p); fb=ph2('root_bark',u,v); fl=lum(fb)/_mean('root_bark'); sk=mix(C[2],C[0],np.clip(.35+1.1*nz(p,9,seed),0,1))*np.clip(.50+.28*fl+.22*rel('root_bark',u,v,3.),.2,1.5)[:,None]; sk=mix(sk,C[3],np.clip(k.cav,0,1)*.55); sk=mix(sk,photo(p,n,'bark_oak',.4)*A([.75,.68,.6]),step(.0,.35,nz(p,5,seed+9))*.7)
        e=np.linalg.norm(q-E,axis=1)/er; sk=mix(sk,C[4],step(1.8,1.05,e)*.75); no=O+RH@(HD.nose*[1,1,1]*SC); sk=mix(sk,C[5],np.exp(-(np.linalg.norm((p-no)/[1.2,.9,1],axis=1)/(.15*SC))**2)*.55+np.exp(-(np.linalg.norm(q-E-[.12*SC,-.40*SC,0],axis=1)/(.20*SC))**2)*.45); sk=mix(sk,'#0c0705',step(-.05,-.7,k.cav)*.85); fm=step(.030,.008,f)*(z>.05); rgb=mix(rgb,sk,fm)
        if g('hair'): rgb=mix(rgb,mix(g('hair')[0],g('hair')[1],.5+.5*np.sin(fl*3+x*160))*np.clip(.4+.6*lum(tw)/_mean('root_wall'),.3,1.5)[:,None],g('hairm')(p,q)*.85)
        cv=cave(p); ins=step(.010,.002,np.abs(cv))*step(MO[2]+.02,MO[2]-.01,z); lp=step(.022,.004,np.abs(cv))*(1-ins)*fm; rgb=mix(rgb,C[5],lp*.5); rgb=mix(rgb,mix('#0c0a06','#2f5a14',step(.10,.03,z)),ins)
        mg=photo(p,n,'moss_glow',.17); ml=lum(mg)/_mean('moss_glow'); ms=step(.04,.34,nz(p,8,seed+3)*1.1+.30*n[:,1]+g('moss',0.)+.18*step(.95,1.25,np.hypot(x/w,(y-.47)/h))-.55*fm*step(.05,.0,np.abs(x))*(y<ey_+.1)-.12*fm)*(1-ins)*step(1.1,1.5,e); ms=ms*np.clip(.25+.75*ml,0,1); rgb=mix(rgb,mg*A([.60,.64,.34]),ms*.88)
        return rgb,.10+.35*lp+.12*step(1.5,1.1,e),np.where(ins>.5,.40*step(.12,.03,z),ms*.22)
    c.part('face',sdf,(-w-.16,.02,-.004),(w+.16,.98,g('zmax',.44)),.0055,g('tris',3600),pt,bones=['head','brow_l','brow_r'],focus=[(E,er*1.7,8),(E*[-1,1,1],er*1.7,8),(MO,MW*1.15,7),(O+HD.nose*SC,.05,5),(O+[0,-.3*SC,0],SC*.95,2.5)],dens=1.7,bump=lambda p:.0010*nz(p,70),p=5)
    for s,m in (('l',1),('r',-1)):
        c.eye(s,er*(g('er_l',1) if m>0 else g('er_r',1)),iris=C[6],white=g('white','#a89a6a'),pupil=g('pupil','round'),psize=g('psize',.30),isize=.62,glow=.75,look=(0,.05,1),veins=.8); e0=E*[m,1,1]; P0_=c.parts[-1]['paint']
        def wet(p,n,k,P0_=P0_,e0=e0): r,g_,em=P0_(p,n,k); q=(p-e0)/er; sh=step(.15,.60,q[:,1]); r=mix(r,'#4a120a',step(.50,.9,np.hypot(q[:,0],q[:,1]*1.2))*.6); return r*(1-.65*sh)[:,None],g_,em*(1-sh)
        c.parts[-1]['paint']=wet
    for i,t in enumerate(TN):
        v=VT[i]; c.part(f't{i}',v.sdf,np.maximum(v.Q.min(0)-.05,[-9,-9,-.03]),v.Q.max(0)+.05,.0055,190,lambda p,n,k,v=v:(mix(ph2('root_bark',*v.uv(*v.coord(p)[:2],.3))*A([.80,.66,.55]),C[3],step(.5,1.,v.coord(p)[0])*.35)*np.clip(1+.6*k.cav,.2,1.2)[:,None],.12),bones=[f't{i}_{j}' for j in range(3)],dens=1.1,p=5); c.cut(f't{i}',f't{i}_1',.3)
    c.HF=dict(mm=(MW,MOo),O=O,E=E,er=er,MO=MO,front=front,HD=HD,SC=SC)
    BT={i:t[0] for i,t in enumerate(TN)}
    def tn(P,t,u,amp=1.,f=1,tgt=None,k=0.,kk=()):
        for i,b in BT.items(): cv=[A(q)+A([.018*math.sin(2*math.pi*(u*f-.2*j)+i*2.1),.012*math.sin(2*math.pi*(u*f-.2*j)+i),.018*math.sin(2*math.pi*(u*f-.17*j)+i*1.3)])*amp*j/2 for j,q in enumerate(b)]; cv=[a*(1-k)+A(b_)*k for a,b_ in zip(cv,tgt[i])] if tgt and i in kk else cv; follow(P,[f't{i}_{j}' for j in range(3)],cv)
    def look(P,x=0,y=0,j=0,bl=0,br=0,hx=0,hy_=0,hz=0,z=0): P.rot('head',hx,hy_,hz); P.move('head',0,0,z); P.rot('jaw',j); P.rot('eye_l',-y,x); P.rot('eye_r',-y,x); P.move('brow_l',0,bl,0); P.move('brow_r',0,br,0); P.rot('brow_l',0,0,bl*400); P.rot('brow_r',0,0,-br*400)
    q_=g('quirk',1.); bk=lambda u:max(0,wave(u*3,.1))**14
    clip(c,'idle',5.,lambda P,t,u:(look(P,14*wave(u),6*wave(u*2,.3),1.5+1.5*wave(u*2),.006*wave(u,.2),.010*q_*max(0,wave(u,.6)),1.5*wave(u*2),4*wave(u,.1),2*wave(u,.4)),tn(P,t,u)),True)
    syl=lambda t:max(0,math.sin(t*2*math.pi*g('rate',3.4))*.6+.5*math.sin(t*2*math.pi*g('rate',3.4)*.62+1))
    clip(c,'talk',3.,lambda P,t,u:(look(P,8*wave(u*2),4*wave(u*3),2+20*syl(t)*(.6+.4*wave(u*2,.2)),.010*wave(u*2),.013*q_*wave(u*3,.3),4*wave(u*3),6*wave(u,.2),g('tiltw',5)*wave(u*2,.15),.008*wave(u*3)),tn(P,t,u,1.6,2)),True,events={'voice':0.})
    clip(c,'laugh',2.2,lambda P,t,u:(lambda k,s:(look(P,0,8*k,(16+9*s)*k,.012*k,.014*k,(-9+3*s)*k,4*wave(u*2)*k,g('tiltw',5)*wave(u*2)*k,.012*s*k),tn(P,t,u,1+2*k,4)))(ease(u/.12)*(1-ease((u-.82)/.18)),math.sin(t*2*math.pi*g('lrate',4.6))),events={'voice':.1})
    A_=[i for i,t in enumerate(TN) if t[3:]]; rea={i:[BT[i][0],A(BT[i][0])*.55+A([0,-.02,.30]),A([.02*(1 if BT[i][0][0]>0 else -1),my-.07,.52]),A([.0,my-.03,.56])][:len(BT[i])] for i in A_}; eat={i:[BT[i][0],A(BT[i][0])*.8+A([.03*np.sign(BT[i][0][0]),0,.20]),A([.05*np.sign(BT[i][0][0]),my-.03,mz+.10]),A([.0,my,mz-.01])][:len(BT[i])] for i in A_}
    def take(P,t,u): 
        k1=ease(t/.5)*(1-ease((t-.8)/.45)); k2=ease((t-.8)/.45)*(1-ease((t-1.55)/.5)); T={i:[(A(a)*k1+A(b)*k2)/(k1+k2+1e-6) for a,b in zip(rea[i],eat[i])] for i in A_}; op=ease((t-.7)/.3)*(1-snap((t-1.45)/.12)); ch=max(0,wave(t*3))*(1.6<t<2.5); look(P,0,-14*k1-6*k2,2+30*op+9*ch,.012*k1,.014*k2,-4*op+6*(1.45<t<1.6),0,0,.02*k2); tn(P,t,u,1,1,T,min(1,k1+k2),A_)
    clip(c,'take',2.8,take,events={'take':.6,'gulp':1.5}); clip(c,'sig_take',2.8,take,events={'take':.6,'gulp':1.5})
    flat={i:[A(q)*[1,1,0]+A([0,0,-.10-.05*j]) for j,q in enumerate(b)] for i,b in BT.items()}
    clip(c,'fade',1.8,lambda P,t,u:(look(P,0,-10*ease(u*2),14*ease(u*2)*(1-ease(u*2-1)),-.012*u,-.012*u,0,0,4*u,-.42*ease((u-.15)/.85)),P.move('hips',0,0,-.1*ease((u-.3)/.7)),tn(P,t,u,1,1,flat,ease(u/.7),list(BT))),events={'voice':0.})
    for nm,m in (('hit_l',-1),('hit_r',1)): clip(c,nm,.5,lambda P,t,u,m=m:(lambda k:(look(P,m*20*k,0,22*k,-.014*k,-.014*k,-5*k,m*16*k,m*8*k,-.05*k),tn(P,t,u,1+3*k,2)))(snap(u/.16)*(1-ease((u-.16)/.84))))
    lim={i:[A(b[0])]+[A([b[0][0]*(1+.12*j),b[0][1]-.11*j,.10+.02*j]) for j in range(1,len(b))] for i,b in BT.items()}
    clip(c,'atk1',1.,lambda P,t,u:(lambda a,b:(look(P,0,0,28*a*(1-b)+4,-.015,-.015,-10*a+16*b,0,0,-.03*a+.10*b),tn(P,t,u,1+2*b,2)))(ease(t/.4)*(1-ease((t-.65)/.35)),snap((t-.42)/.1)*(1-ease((t-.62)/.35))),events={'hit':.5})
    clip(c,'die',2.,lambda P,t,u:(look(P,4*wave(t*6)*(1-u),20*ease(u*1.5),30*snap(u*4)-10*ease(u*2-1),-.02*ease(u),-.02*ease(u),10*ease(u*1.4),0,-10*ease(u*1.4),-.05*ease(u)),tn(P,t,u,1-u,2,lim,ease(u*1.8),list(BT))),events={'voice':.05}); return c
def lip_teeth(c,L,seed,special=None,mc=0.):
    """L=[(x -1..1, length, r,'u'|'l')] set in the edge of the mouth"""
    H=c.HF; MO,(mw,mo)=H['MO'],H['mm']
    for w,sg in (('u',1),('l',-1)):
        M=Mesh()
        for x,l,r,t in L:
            if t!=w: continue
            b=MO+[x*mw*.86,mc*(x*mw*.86)**2*18+sg*mo*math.sqrt(1-x*x*.8)*.92,.016-1.8*(x*mw)**2]; M+=tube('x',[b+[0,sg*.010,-.008],b,b+[0,-sg*l*.6,.002],b+[r*.1,-sg*l,-.001]],[r*.8,r,r*.95,r*.45],7)
        if M.parts: c.mesh('teeth_'+w,M,lambda p,n,k:(np.where((np.abs(p[:,0]-(special if special is not None else 9))<.010)[:,None],photo(p,n,'gold',.1),photo(p,n,'bone_old',.08)*mix('#cdbb8c','#5c4a2c',step(-.1,.5,nz(p,40)))),.5),rigid='head' if w=='u' else 'jaw',crease=60)
def caps(c,L,rigid,cl=('#8a3a1c','#d8b070')):
    """little mushrooms [(base, up, height, cap radius)]"""
    for i,(o,u,h,r) in enumerate(L): o,u=A(o,float),unit(u); m=tube('x',[o-u*h*.3,o+u*h*.5,o+u*h*.8,o+u*h*.72,o+u*h,o+u*h*1.12],[r*.28,r*.22,r*.24,r,r*.72,r*.1],7,cap=False); c.mesh(f'{rigid}_cap{i}_{int(o[0]*1000)}',m,lambda p,n,k,o=o,u=u,h=h:(np.where((((p-o)@u)>h*.70)[:,None],mix(cl[0],cl[1],step(.25,.4,worley(p*70)[0])*0+(worley(p*(.9/r))[0]<.33)*.9),col('#cbb998')),.45),rigid=rigid,dens=1.2)
def face_codger():
    Z=dict(head=dict(age=1.,gender=1,weight=.15,muscle=.2,mouth=.30,face={'nose/nose-hump-incr':1.6,'nose/nose-scale-depth-incr':2.,'nose/nose-scale-vert-incr':1.5,'nose/nose-point-down':1.2,'nose/nose-volume-incr':1.,'chin/chin-prominent-incr':1.8,'chin/chin-height-incr':.8,'cheek/*-cheek-bones-incr':1.5,'cheek/*-cheek-inner-decr':1.2,'eyes/*-eye-bag-incr':1.5,'head/head-age-incr':1.,'expression/units/caucasian/eyebrows-left-up':1.5,'expression/units/caucasian/eyebrows-right-down':1.4,'expression/units/caucasian/eye-right-slit':.8}),fit=(.375,1.18,.26,.18),mw=.082,mo=.034,mc=.10,pitch=6,z0=.125,ey0=.565,size=(.235,.285),eye=(.098,.545,.150,.040),mouth=(.300,.095,-.35,.016),mz=.20,cheek=((.125,.42,.13),(.070,.055,.060)),chin=((0,.225,.15),(.075,.06,.07)),lid_l=.05,lid_r=-.45,tilt=-.25,er_r=.92,thick=1,lip=.012,moss=-.02,quirk=1.6,rate=2.4,tiltw=3,lrate=3.2,nosef=(0,.38,.33),tris=3800,
        brow=[(.022,.590,.190),(.085,.612,.222),(.165,.585,.205),(.215,.520,.170)],browr=[.020,.031,.028,.008],
        sym=[([(.05,.68,.13),(.13,.72,.09),(.23,.67,.03),(.29,.60,-.01)],.022,.026,.02,.010),([(.19,.50,.10),(.25,.47,.06),(.30,.52,.02),(.33,.60,-.01)],.02,.022,.018,.008),([(.18,.33,.08),(.26,.30,.04),(.33,.24,-.01)],.024,.02,.010)],
        one=[([(-.12,.64,.15),(-.02,.665,.17),(.10,.638,.155)],.010,.014,.008),([(-.10,.685,.13),(.02,.705,.145),(.12,.675,.12)],.010,.013,.008),([(-.02,.73,.09),(-.06,.82,.05),(-.02,.90,-.01)],.026,.022,.012)],
        tend=[([(.150,.30,.10),(.175,.18,.15),(.150,.06,.17),(.175,-.04,.15)],.026,.006,1),([(-.150,.30,.10),(-.170,.17,.15),(-.150,.05,.17),(-.120,-.06,.16)],.026,.006,1),([(.055,.225,.16),(.060,.10,.21),(.035,-.02,.20),(.055,-.11,.21)],.024,.005),([(-.045,.225,.165),(-.055,.09,.21),(-.030,-.05,.21),(-.050,-.15,.20)],.024,.005),([(.24,.62,.03),(.36,.70,.07),(.40,.60,.12),(.34,.55,.14)],.026,.006),([(-.24,.62,.03),(-.35,.74,.06),(-.44,.70,.10),(-.42,.60,.12)],.026,.006)],
        col=('#5c4c3c','#17110c','#8a7860','#a89070','#4a2418','#8a4630','#f0501c'))
    c=root_face('face_codger','the Old Codger','Has seen every adventurer since the well was dug and remembers the price of each. Deaf on the squinting side.',12,Z,3); lip_teeth(c,[(-.60,.030,.0115,'u'),(.28,.040,.0135,'u'),(-.05,.026,.0125,'l'),(.62,.020,.010,'l')],5,mc=.10)
    fz=c.HF['front']; yb=c.HF['E'][1]+.075; caps(c,[((.105,yb+.012,fz(.105,yb)+.012),(.3,1,.5),.050,.030),((.140,yb+.002,fz(.14,yb)+.012),(.7,.8,.4),.036,.021),((.070,yb+.012,fz(.07,yb)+.012),(-.1,1,.6),.030,.017)],'brow_l',('#a86a2c','#e0c890')); H=Mesh(); r=np.random.default_rng(2)
    cy=c.HF['MO'][1]-.095
    for i in range(23): x=(i-11)*.0135; y_=cy+abs(x)*.55; o=A([x,y_,fz(x,y_)-.012]); L=.20-.5*abs(x)+r.uniform(-.03,.05); H+=tube('x',[o,o+[x*.15,-L*.4,.045],o+[x*.3+r.normal(0,.012),-L*.75,.050],o+[x*.35+r.normal(0,.02),-L*1.1,.025]],[.0125,.0095,.006,.001],4,cap=False)
    c.mesh('beard',H,lambda p,n,k:(photo(p,n,'root_bark',.22)*mix('#e8dcc0','#a08c6c',step(-.2,.4,nz(p*[3,.4,3],20))),.08),rigid='jaw'); c.cut('nose','head',2.) if 0 else None; return c
def face_pipsqueak():
    Z=dict(head=dict(age=.16,gender=.6,weight=1.,muscle=.3,mouth=.25,face={'nose/nose-point-up':1.5,'nose/nose-volume-incr':.8,'cheek/*-cheek-volume-incr':1.6,'head/head-round':1.,'ears/*-ear-shape-pointed':1.,'expression/units/caucasian/eyebrows-left-up':1.5,'expression/units/caucasian/eyebrows-right-up':1.5,'expression/units/caucasian/eye-left-opened-up':1.2,'expression/units/caucasian/eye-right-opened-up':1.2,'expression/units/caucasian/mouth-corner-puller':1.6}),fit=(.285,1.22,.32,.30),mw=.074,mo=.034,mc=.55,pitch=0,z0=.125,ey0=.525,size=(.200,.205),dep=.16,eye=(.080,.500,.128,.050),mouth=(.360,.075,.55,.022),mz=.165,cheek=((.115,.405,.125),(.062,.050,.055)),chin=((0,.300,.125),(.055,.040,.055)),lid=.55,lidlow=.75,lip=.011,psize=.42,rate=5.2,tiltw=11,lrate=7.,quirk=-1.,nosef=(0,.43,.20),tris=3400,zmax=.36,
        brow=[(.035,.590,.150),(.080,.618,.158),(.135,.600,.130)],browr=[.009,.014,.006],
        sym=[([(.185,.47,.06),(.27,.55,.075),(.335,.50,.075),(.30,.40,.07),(.20,.415,.05)],.018,.022,.024,.02,.014),([(.225,.475,.07),(.275,.50,.085),(.285,.455,.085)],.010,.012,.006),([(.05,.66,.08),(.13,.70,.05),(.20,.66,-.01)],.018,.018,.008),([(.12,.30,.07),(.20,.25,.03),(.26,.19,-.01)],.020,.016,.008)],
        one=[([(0,.64,.09),(.02,.74,.08),(-.03,.82,.06),(.01,.90,.07)],.022,.017,.012,.006)],
        tend=[([(.16,.32,.07),(.27,.24,.13),(.31,.13,.20),(.26,.06,.24)],.019,.005,1),([(-.16,.32,.07),(-.26,.22,.13),(-.30,.12,.20),(-.24,.05,.24)],.019,.005,1),([(.17,.60,.04),(.28,.68,.08),(.36,.66,.12)],.018,.005),([(-.17,.60,.04),(-.27,.70,.08),(-.36,.70,.12)],.018,.005),([(-.05,.27,.09),(-.08,.18,.13),(-.03,.10,.14)],.015,.004)],
        col=('#7a5a3c','#2c1a0e','#a8865c','#c09a68','#6a2c18','#a8482c','#ff7a18'))
    c=root_face('face_pipsqueak','the Pipsqueak','Barely two hundred years old. Repeats what the Codger says, a little too late and a little too loud.',6,Z,8); lip_teeth(c,[(-.15,.034,.0125,'u'),(.18,.031,.0125,'u'),(.55,.016,.008,'l'),(-.45,.014,.007,'l')],9,mc=.55); fz=c.HF['front']
    L=Mesh(); o=(.01,.90,.07); leaf(L,o,(.9,.7,.5),(-.4,1,.3),.14,.085,.3); leaf(L,o,(-.8,.9,.4),(.4,1,.3),.11,.07,.3); leaf(L,(-.03,.82,.06),(-.9,.2,.5),(0,1,.3),.07,.045,.3); c.mesh('sprout',L,lambda p,n,k:(mix('#2c4a18','#6c7c30',step(.012,.0,np.abs(((p-A(o))*A([1,-1.1,0])).sum(1)))*.6+.5*nz(p,25)),.4,.10),rigid='head'); r=np.random.default_rng(1); F=Mesh()
    for i in range(12): a=r.uniform(.07,.17)*(-1)**i; y=r.uniform(.385,.45); F+=sphere('x',.0058*r.uniform(.7,1.3),5,3).move(a,y,fz(a,y)-.004)
    c.mesh('freckles',F,lambda p,n,k:(mix('#a8481c','#d89040',.5+nz(p,99)),.3,.12),rigid='head'); return c
def face_dandy():
    Z=dict(head=dict(age=.45,gender=1,weight=.4,muscle=.7,mouth=.12,face={'chin/chin-cleft-incr':1.8,'chin/chin-jaw-drop-incr':1.2,'chin/chin-width-incr':.9,'cheek/*-cheek-bones-incr':1.8,'cheek/*-cheek-inner-decr':1.,'nose/nose-greek-incr':1.,'nose/nose-point-up':.8,'expression/units/caucasian/eyebrows-left-up':2.,'expression/units/caucasian/mouth-corner-puller':1.8,'expression/units/caucasian/eye-right-slit':.5}),fit=(.325,1.10,.24,.22),mw=.076,mo=.021,mc=.42,pitch=3,roll=-5,z0=.125,ey0=.535,grain=.0042,size=(.200,.270),dep=.165,eye=(.082,.520,.140,.036),mouth=(.325,.082,.42,.013),mz=.19,cheek=((.120,.435,.125),(.050,.040,.055)),chin=((0,.215,.155),(.078,.062,.065)),lid=.02,tilt=.15,lip=.014,moss=-.14,psize=.34,rate=3.,tiltw=8,quirk=2.2,nosef=(0,.42,.23),tris=3800,
        brow_l=[(.028,.578,.182),(.085,.632,.192),(.155,.610,.150)],brow_r=[(.028,.566,.186),(.085,.584,.196),(.155,.560,.152)],browr=[.014,.019,.005],
        sym=[([(.006,.330,.222),(.050,.318,.232),(.105,.318,.205),(.150,.360,.180),(.130,.385,.180)],.007,.012,.010,.007,.003),([(.185,.36,.07),(.215,.45,.055),(.21,.56,.03)],.016,.020,.012),([(.07,.185,.14),(.15,.24,.10),(.195,.33,.06)],.016,.016,.010),([(.17,.23,.05),(.26,.17,.01),(.32,.10,-.01)],.018,.014,.006)],
        one=[([(.16,.66,.08),(.08,.76,.17),(-.06,.80,.21),(-.17,.74,.19),(-.18,.67,.17),(-.12,.655,.18)],.026,.038,.040,.030,.018,.006),([(.17,.63,.05),(.14,.78,.10),(.00,.875,.13),(-.15,.86,.11),(-.25,.77,.08),(-.235,.70,.09)],.024,.034,.036,.028,.018,.006),([(.19,.60,.02),(.24,.76,.04),(.13,.90,.05),(-.04,.95,.04),(-.20,.92,.02)],.022,.030,.028,.022,.008),([(0,.185,.185),(.006,.12,.215),(-.010,.065,.200),(.012,.04,.215)],.020,.016,.009,.003)],
        tend=[([(.17,.28,.06),(.28,.22,.12),(.35,.12,.18),(.30,.03,.23)],.022,.005,1),([(-.17,.28,.06),(-.28,.20,.12),(-.34,.10,.18),(-.29,.02,.24)],.022,.005,1),([(-.21,.62,.03),(-.31,.60,.09),(-.33,.48,.13),(-.28,.44,.15)],.020,.005),([(.21,.44,.03),(.30,.42,.09),(.35,.50,.12)],.020,.005)],
        col=('#6e4e3a','#2c1410','#a07c5e','#b89070','#4a1a20','#9a4030','#ff8a10'),hair=('#1c0e14','#6a3c3a'),hairm=lambda p,q:step(.655,.69,p[:,1])*step(-.03,.03,np.hypot(p[:,0]/.215,(p[:,1]-.45)/.24)-1))
    c=root_face('face_dandy','the Dandy','Was planted by a duchess, he says. Winks at everybody, pays nobody, sings when he thinks he is alone.',9,Z,13); lip_teeth(c,[(x*.27,.024,.0098,'u') for x in range(-3,4)],3,special=c.HF['MO'][0]+.54*.076*.86,mc=.42)
    F=Mesh(); o=A([.205,.625,.105]); f=unit((.5,.2,1)); x=unit(np.cross([0,1,0],f)); y=np.cross(f,x)
    for i in range(6): a=i*math.pi/3; leaf(F,o,x*math.cos(a)+y*math.sin(a)+f*.35,f,.078,.050,.12)
    for a in (3.6,4.6): leaf(F,o-f*.01,x*math.cos(a)+y*math.sin(a),f,.12,.05,.2)
    q=lambda p:np.linalg.norm(p-o,axis=1); c.mesh('flower',F,lambda p,n,k:(np.where((q(p)>.083)[:,None]|(((p-o)@f)<.004)[:,None],mix('#2c5a28','#6a9a3c',.5+nz(p,30)),ramp(np.clip(q(p)/.08,0,1),'#c8b070','#8a4a5c','#3a1c30')),.4,.12),rigid='head'); c.mesh('stamen',sphere('x',.014,7,5).move(*(o+f*.014-[0,.014,0])),lambda p,n,k:(col('#f0c030')*np.ones((len(p),1)),.3,.2),rigid='head'); T=Mesh()
    for m in (1,-1):
        for j in range(4): E_=c.HF['E']; er_=c.HF['er']; e=A([m*(E_[0]+er_*(-.75+.5*j)),E_[1]+er_*(.52+.12*math.sin(j*1.05)),E_[2]+er_*(.86-.10*j)]); T+=tube('x',[e,e+[m*(.004+.006*j),.012,.018],e+[m*(.010+.009*j),.026,.016]],[.0034,.0026,.0005],3,cap=False)
    c.mesh('lashes',T,lambda p,n,k:(col('#1c0c0c')*np.ones((len(p),1)),.3),rigid='head'); return c

# ===================================================================== THE THIEVING ROOT (area 3). Wall = z 0, the hole at y 1.1
def grab_root():
    c=Creature('grab_root','the Thieving Root','roots','a3',5,gore='root',note='Bursts from the wall, steals the shiniest thing in reach, points the wrong way when asked. Hole in the wall: z=0, y=1.1.',mass=40); c.H=1.5; O=A([0,1.1,0])
    c.bone('hips',None,O-[0,0,.10],O-[0,0,.02],.12); CV=[(0,1.1,-.62),(0,1.09,-.25),(.02,1.10,.02),(.10,1.02,.26),(.04,1.10,.50),(-.05,1.30,.66),(0,1.42,.88)]; rd=[.085,.088,.078,.062,.050,.040,.036]; AR=grow_bones(c,'a','hips',CV,7,.08,.036); V=Vine(CV,rd,44,4,12,.28,.34,5); ND=c.t(AR[-1]); dh=unit(c.t(AR[-1])-c.h(AR[-1])); sx=unit(np.cross([0,1,0],dh)); uy=np.cross(dh,sx)
    c.bone('head',AR[-1],ND,ND+dh*.09,.045); FG={}; FV={}                                         # palm; the fingers have too many knuckles
    for j,(a,l,off) in enumerate(((-1.,.20,-.4),(-.55,.27,.35),(-.1,.31,.55),(.40,.29,.45),(.85,.22,.15))):
        b=ND+dh*(.075 if j else .02)+sx*a*.040+uy*off*.02; d=unit(dh+sx*a*(.55 if j else 1.1)+uy*.25*off); pts=[b-dh*.03]
        for q in range(5): pts.append(pts[-1]+d*l/4.2); d=unit(d-uy*(.30+.08*q)+dh*.05*q)
        FG[j]=grow_bones(c,f'f{j}','head',pts,4,.016,.009); FV[j]=Vine(pts,[.018,.015,.0125,.0105,.008,.003],26,3,9,.12,0.,j); t=np.linspace(0,1,26); FV[j].R=FV[j].R*(1+.55*np.exp(-((t*4.2)%1-.5)**2/.012))
    def sk(p):
        d=smin(V.sdf(p),ell(to_local(p,ND+dh*.045,np.stack([sx,uy,dh],1)),(0,0,0),(.052,.026,.058)),.02); return smin(d,local(p,ND+dh*.17,.42,lambda q:np.minimum.reduce([v.sdf(q) for v in FV.values()])),.012)
    def pt(p,n,k):
        s,a,q=V.coord(p); h=step(.02,.10,(p-ND)@dh); rgb=p_bark(p,n,k,6,'#54402e','#16100b','#9a8060',.45); raw=mix('#b8906a','#6a3c2c',.45+.7*nz(p,16)); raw=mix(raw,'#e0c8a0',step(0,.8,k.cav)*.5); rgb=mix(rgb,raw,np.clip(step(.72,.98,s)*.7+h,0,.95)); e=np.min([np.linalg.norm(p-v.Q[-1],axis=1) for v in FV.values()],0); rgb=mix(rgb,'#1c120e',step(.050,.028,e)); rgb=mix(rgb,'#3a2a1c',step(.05,.0,p[:,2])*.6); return rgb,.15+.35*h
    c.part('arm',sk,(-.32,.85,-.70),(.34,1.75,1.35),.0072,2300,pt,bones=AR+['head']+sum(FG.values(),[]),focus=[(ND+dh*.17,.22,4)],dens=1.,bump=lambda p:.0022*nz(p,50)+.0016*nz(p*[1,1,1],110),p=6)
    r=np.random.default_rng(3); H=Mesh()
    for j in range(10): i=int(r.uniform(16,38)); o=V.Q[i]; e=unit(V.N[i]*r.normal()+V.B[i]*r.normal()); L=r.uniform(.06,.17); H+=tube('x',[o+e*V.R[i]*.7,o+e*(V.R[i]+L*.4)+V.T[i]*L*.2,o+e*(V.R[i]+L*.6)+V.T[i]*L*.5-[0,L*.3,0],o+e*(V.R[i]+L*.6)+V.T[i]*L*.6-[0,L*.8,0]],[.012,.008,.005,.001],3,cap=False)
    c.mesh('hair',H,lambda p,n,k:(mix('#5c402c','#a88460',.5+nz(p,20)),.2),bones=AR,dens=.8); C=Mesh(); D=Mesh()                      # the burst wall round the hole
    for j in range(15): a=j*2*math.pi/15+r.uniform(-.15,.15); R_=r.uniform(.105,.17); z=.045*r.uniform(.4,1.2); (C if j%3 else D).__iadd__(rock((math.cos(a)*R_,1.1+math.sin(a)*R_,z*.3),(r.uniform(.026,.050),r.uniform(.022,.042),z),j,(6,4),.2,(r.uniform(0,90),r.uniform(0,90),0)))
    c.mesh('mortar',C,lambda p,n,k:(mix('#6e6a62','#3a342c',.5+.8*nz(p,18)),.1),rigid='hips',crease=25); c.mesh('clods',D,lambda p,n,k:(mix('#4a3422','#1c120a',.5+.8*nz(p,30)),.05),rigid='hips',crease=40); RT=Mesh()
    for j in range(7): a=j*.9+.3; o=O+A([math.cos(a),math.sin(a),0])*.08; e=A([math.cos(a),math.sin(a),0]); w=A([-e[1],e[0],0])*(-1)**j; RT+=tube('x',spline([o-[0,0,.02],o+e*.06+[0,0,.045],o+e*.14+w*.04+[0,0,.018],o+e*.22+w*.02+[0,0,.030],o+e*.29+w*.07+[0,0,.004]],7),np.linspace(.022,.002,7),4,cap=False)
    c.mesh('creepers',RT,lambda p,n,k:(p_bark(p,n,k,6,'#4c3a2a','#16100b','#8a7054',.8),.12),rigid='hips')
    # loot: rings, a bracelet of somebody's pocket watch, a garter
    met=lambda col_,ru:(lambda p,n,k:(c_metal(p,n,col_,ru,.35,2),.85)); f=lambda j,i:(FV[j].Q[i],unit(FV[j].T[i]),FV[j].R[i])
    for nm,j,i,cl,b in (('ring_gold',2,10,'#d8a830',1),('ring_silver',3,16,'#b8bcc4',2),('thimble',4,24,'#c8c0a8',3)):
        o,d,R_=f(j,i); m=tube('x',[o-d*.006,o+d*.006],[R_*1.28]*2,8,cap=False) if nm!='thimble' else tube('x',[o-d*.022,o+d*.002,o+d*.010],[.0125,.0105,.004],7); 
        if nm=='ring_gold': m+=sphere('x',.0095,5,3).move(*(o+uy*(R_*1.25)-[0,.006,0]))
        c.mesh(nm,m,met(cl,'#6a4a1c') if nm!='ring_gold' else (lambda p,n,k:(np.where((((p-FV[2].Q[10])@uy)>FV[2].R[10]*1.32)[:,None],col('#3c50d8'),c_metal(p,n,'#d8a830','#6a4a1c',.3,2)),.9)),rigid=FG[j][b],dens=1.5)
    i=38; o,d=V.Q[i],V.T[i]; x,y=V.N[i],V.B[i]; w=[o+(x*math.cos(a)+y*math.sin(a))*V.R[i]*1.22+d*.012*math.sin(a*2) for a in np.linspace(0,2*math.pi,13)]; b=AR[-1]; c.mesh('watch_chain',tube('x',w,.0055,3,cap=False),met('#c89a38','#5a3a14'),rigid=b); lo=min(w,key=lambda q:q[1]); c.bone('watch',b,lo,lo-[0,.10,0],.02,spring=(.1,.12,1.),skin=False)
    W=tube('x',[lo,lo-[0,.05,0]],.004,3)+tube('x',[lo-[0,.080,0]-[0,0,.007],lo-[0,.080,0]+[0,0,.007]],[.030,.030],10); wc=lo-[0,.080,0]; c.mesh('watch',W,lambda p,n,k:(lambda q,fr:np.where(fr[:,None],np.where(((np.abs(q[:,0])<.003)&(q[:,1]>0)&(q[:,1]<.02))[:,None]|((np.abs(q[:,1])<.003)&(q[:,0]>0)&(q[:,0]<.014))[:,None],col('#14100c'),mix('#e8dcb8','#b8a070',nz(p,40))),c_metal(p,n,'#c89a38','#5a3a14',.4,2)))(p-wc,(np.abs(n[:,2])>.8)&(np.hypot(p[:,0]-wc[0],p[:,1]-wc[1])<.024)),rigid='watch',dens=1.6)
    c.cut('head','head',.05); [c.cut(n,AR[i],.4) for n,i in (('mid1',3),('mid2',4),('mid3',5))]; [c.cut(f'finger{j}',FG[j][1],.3) for j in range(5)]
    def go(P,cv,cu=(0,0,0,0,0),sp=0.,hx=0,hy_=0,hz=0,u=0.,rp=1.):
        """cv arm curve; cu curl of each finger (deg per knuckle, + closes); ripple rp"""
        follow(P,AR,cv); P.rot('head',hx,hy_,hz)
        for j,F_ in FG.items():
            for i,b in enumerate(F_): q=cu[j]+rp*7*wave(u,-.10*j-.08*i); P.R[b]=aa(sx,q)@(aa(uy,sp*(j-2)*8) if i==0 else I3)
    sway=lambda u,a=1.:[A(q)+A([.05*wave(u,-.09*i),.05*wave(u*2,-.11*i+.2),.03*wave(u,-.1*i+.4)])*a*max(0,i-2)/3 for i,q in enumerate(CV)]
    IN=[A([.0,1.1,-1.55+i*.24]) for i in range(7)]; full=[A(q) for q in ((0,1.1,-.35),(0,1.1,.0),(.02,1.13,.25),(.04,1.20,.50),(.02,1.24,.78),(0,1.24,1.05),(0,1.20,1.35))]; back=[A(q) for q in ((0,1.09,-.70),(0,1.09,-.40),(0,1.09,-.10),(.10,1.02,.10),(.16,1.16,.22),(.08,1.36,.22),(0,1.45,.36))]
    lerp=lambda a,b,k:[A(x)*(1-k)+A(y)*k for x,y in zip(a,b)]
    def base(P,cv,sh=0.): P.move(AR[0],0,0,sh); return cv
    clip(c,'idle',4.,lambda P,t,u:go(P,sway(u),(4,)*5,0,6*wave(u*2),14*wave(u),10*wave(u,.3),u*2),True)
    def lunge(P,t,u,kill=1):
        a=ease(t/.42)*(1-snap((t-.46)/.12)); b=snap((t-.46)/.12)*(1-ease((t-.85)/.45)); s=sway(u,1-u); cv=lerp(lerp(s,back,a),full,b); P.move(AR[0],0,0,-.18*a+.34*b); cl=snap((t-.56)/.10)*(1-ease((t-1.1)/.35)); go(P,cv,tuple([-14*a-12*b*(1-cl)+(34 if j else 40)*cl for j in range(5)]),1.2*a+1.1*b*(1-cl),-35*a+22*b,0,0,u,.6)
    clip(c,'atk1',1.45,lunge,events={'hit':.58}); clip(c,'grab',1.45,lunge,events={'hit':.58})
    def slap(P,t,u):
        a=ease(t/.4)*(1-snap((t-.45)/.16)); b=snap((t-.45)/.16)*(1-ease((t-.80)/.4)); L_=[A(q) for q in ((0,1.1,-.5),(0,1.1,-.1),(.10,1.12,.12),(.32,1.22,.25),(.52,1.40,.30),(.62,1.62,.36),(.60,1.75,.52))]; R_=[A(q) for q in ((0,1.1,-.4),(0,1.1,.0),(.0,1.10,.26),(-.08,1.12,.52),(-.24,1.14,.76),(-.46,1.15,.90),(-.68,1.14,.92))]; go(P,lerp(lerp(sway(u,1-u),L_,a),R_,b),(-8*a-6*b,)*5,.6*(a+b),0,30*a-40*b,0,u,.4)
    clip(c,'atk2',1.3,slap,events={'hit':.55})
    def burst(P,t,u):
        k=snap((t-.25)/.22); s=1-ease((t-.5)/.6); P.move(AR[0],0,0,-.95*(1-k)+.10*s*k); go(P,lerp(lerp(IN,full,k),sway(u,u),ease((t-.55)/.6)),tuple(34*(1-snap((t-.42)/.15))-16*snap((t-.42)/.15)*s for _ in FG),1.4*s*k,0,0,14*math.sin(t*40)*s*(t>.25),u,.3)
    clip(c,'burst',1.4,burst,events={'burst':.27}); clip(c,'sig_burst',1.4,burst,events={'burst':.27})
    clip(c,'retract',1.1,lambda P,t,u:(P.move(AR[0],0,0,-1.0*ease(u)**1.5),go(P,lerp(sway(0),IN,ease(u*1.15)),(42*ease(u*3),)*5,0,0,0,0,u,.2)),events={'gone':.8})
    pc=[A(q) for q in ((0,1.1,-.55),(0,1.1,-.18),(.05,1.10,.10),(.02,1.16,.34),(-.14,1.26,.50),(-.36,1.30,.56),(-.62,1.30,.55))]
    clip(c,'point',2.6,lambda P,t,u:(lambda k:go(P,lerp(sway(u),pc,k),(40*k,-12*k+3*wave(t*2.2)*k,46*k,46*k,46*k),0,0,(10*wave(t*1.6))*k,5*wave(t*2.2)*k,u,1-k))(ease(u/.22)*(1-ease((u-.8)/.2))),events={'point':.6})
    for nm,m in (('hit_l',-1),('hit_r',1)): clip(c,nm,.5,lambda P,t,u,m=m:(lambda k:go(P,[q+A([m*.16,.05,-.05])*k*max(0,i-2)/3 for i,q in enumerate(sway(0))],(-18*k,)*5,1.2*k,-20*k,m*30*k,m*20*k,u,1-k))(snap(u/.18)*(1-ease((u-.18)/.82))))
    clip(c,'stagger',1.2,lambda P,t,u:(lambda k:go(P,[q+A([.14*wave(t*2.5,-.1*i),-.10,0])*k*max(0,i-2)/3 for i,q in enumerate(sway(0))],(-14*k+10*wave(t*4)*k,)*5,k,20*k,20*wave(t*3)*k,0,u,1-k))(snap(u/.15)*(1-ease((u-.6)/.4))))
    dead=[A(q) for q in ((0,1.1,-.62),(0,1.09,-.25),(.02,1.08,.02),(.05,.96,.17),(.06,.74,.19),(.03,.52,.17),(.0,.32,.20))]
    clip(c,'die',1.6,lambda P,t,u:(lambda a,b:go(P,lerp(lerp(sway(0),back,a),dead,b),(-16*a*(1-b)+22*b,)*5,1.3*a*(1-b),0,12*math.sin(t*45)*a*(1-b),0,u,.2*(1-b)))(snap(u/.2),ease((u-.3)/.4)**1.4),events={'voice':.05}); return c

# ===================================================================== BLACK IVY (area 26): a patch of wall 2.4 x 2 m. Wall = z 0
def black_ivy():
    c=Creature('black_ivy','Black Ivy','roots','a26',9,gore='root',note='Grew over a gnome who stopped to smell the flower. Wall patch 2.4 x 2 m, wall z=0.',weapon='thorned vines',mass=60); c.H=2.1; O=A([0,1.12,0]); r=np.random.default_rng(11)
    c.bone('hips',None,O-[0,.2,-.03],O+[0,.02,.0],.10); c.bone('head','hips',O+[0,.10,.05],O+[.0,.20,.20],.09)
    RUN=[]; 
    for i,(a,L) in enumerate(((8,1.25),(33,1.1),(62,.95),(93,.95),(120,1.05),(150,1.15),(176,1.3),(206,1.2),(236,1.05),(262,1.0),(292,1.05),(328,1.25))):
        p=O+A([math.cos(math.radians(a)),math.sin(math.radians(a)),0])*.06; h=a; P=[p]
        for j in range(8): h+=r.uniform(-26,26)+(a-h)*.35; p=p+A([math.cos(math.radians(h)),math.sin(math.radians(h)),0])*L/8; p=A([np.clip(p[0],-1.2,1.2),np.clip(p[1],.12,2.12),.018+.022*r.random()]); P.append(p)
        RUN.append(A(spline(P,13)))
        q=RUN[-1][r.integers(4,8)]; h+=r.choice([-1,1])*55; RUN.append(A(spline([q]+[q+A([math.cos(math.radians(h+9*k)),math.sin(math.radians(h+9*k)),0])*.13*k+[0,0,.01*(k%2)] for k in (1,2,3)],6)))
    RM,LV,TH,BR=Mesh(),Mesh(),Mesh(),Mesh()
    for i,Q in enumerate(RUN):
        n=len(Q); m=n>8; Q[:,0]=np.clip(Q[:,0],-1.2,1.2); Q[:,1]=np.clip(Q[:,1],.06,2.14); RM+=tube('x',Q,np.linspace(.030 if m else .013,.004,n),4 if m else 3,cap=False)
        for j in range(1,n):
            for s_ in ((-1,1) if m else ((-1)**j,)):
                if r.random()<.34: continue
                d=unit(Q[j]-Q[j-1]); w=np.cross([0,0,1.],d)*s_; e=unit(w+d*r.uniform(-.2,.8)+[0,-.45,r.uniform(.25,.9)]); L=r.uniform(.10,.17)*(1.1-.35*j/n); leaf(LV,Q[j]+[0,0,.012],e,(r.normal(0,.3),.25,1),L,L*.95,.25,False,1)
            if m and j%3==0: o=Q[j]; TH+=tube('x',[o,o+unit(A([r.normal(),r.normal(),.9]))*.055],[.0085,.0006],3,cap=False)
        if i%5==1:
            for k in range(6): BR+=sphere('x',.0105,5,3).move(*(Q[-2]+A([r.normal(0,.016),-.015*k-.02,.03+r.normal(0,.008)])))
    PB=lambda p,n,k:(mix(mix('#3a2a26','#0e0a0c',.5+.8*nz(p,22)),'#7a5a4a',step(.2,.7,nz(p*[1,1,1],70))*.5),.3)
    c.mesh('runners',RM,PB,rigid='hips',dens=.7); 
    def pl(p,n,k): a=nz(p,5,2); v=np.abs(noise3(p*[30,30,8]+4)); rgb=mix('#16201a','#241630',step(-.2,.4,a)); rgb=mix(rgb,'#50604a',step(.10,.0,v)*.75); rgb=mix(rgb,'#7a2438',step(.30,.6,nz(p,3.5,7))*.55); rgb=mix(rgb,'#0a0c0a',step(.1,.6,nz(p,15,5))*.5); return rgb*1.25,.62
    c.mesh('leaves',LV,pl,rigid='hips',dens=.85,crease=20); c.mesh('thorns',TH,lambda p,n,k:(mix('#c8b088','#3a1a1c',.4+nz(p,40)),.4),rigid='hips',dens=.6); c.mesh('berries',BR,lambda p,n,k:(mix('#a01020','#e84048',step(.3,.9,n[:,1])),.95),rigid='hips',dens=.8)
    # the flower: a bud that opens when it smells you
    fo=c.t('head'); fd=unit(c.t('head')-c.h('head')); fx=unit(np.cross([0,1,0],fd)); fy=np.cross(fd,fx); PT=[]
    kn=Vine([O+[0,-.02,-.02],O+[0,.06,.07],c.h('head')+fd*.04,fo],[.085,.075,.05,.062],16,5,6,.3,.25,2); c.part('knot',lambda p:np.maximum(smin(kn.sdf(p),ell(p,fo,(.066,.066,.050)),.03),-p[:,2]-.01),(-.2,.92,-.03),(.2,1.50,.36),.008,420,lambda p,n,k:(mix(PB(p,n,k)[0],'#54304c',step(.10,.22,p[:,2])*.8),.35),bones=['hips','head'],p=3); c.cut('head','head',.35)
    for i in range(6):
        a=i*math.pi/3+.2; e=fx*math.cos(a)+fy*math.sin(a); w=np.cross(fd,e); b0=fo+e*.045+fd*.005; c.bone(f'petal{i}','head',b0,b0+e*.12+fd*.14,.03,skin=False); PT.append((f'petal{i}',w)); m=Mesh(); L=[(0,.022,0,0),(.06,.062,.055,.0),(.13,.066,.115,.0),(.19,.040,.150,0),(.245,.004,.160,0)]; V=[]; T=[]
        for (u_,wd,z,_) in L: V+=[b0+e*u_*.9+fd*z+w*wd-fd*0,b0+e*(u_*.9+.012)+fd*(z-.016),b0+e*u_*.9+fd*z-w*wd]
        for q in range(4): o=q*3; T+=[[o,o+1,o+4],[o,o+4,o+3],[o+1,o+2,o+5],[o+1,o+5,o+4]]
        V=A(V); m.add('x',V,T,np.zeros((len(V),2))); m.add('x',V-(fd-e)*.003,[t[::-1] for t in T],np.zeros((len(V),2)))
        def pp(p,n,k,b0=b0,e=e,w=w): u_=np.clip(((p-b0)@e)/.22,0,1); ins=((n@(fd-e*.8))>0)[:,None]; sp=worley(p*62)[0]<.30; vn=np.abs(np.sin(((p-b0)@w)*230/(1.2-u_))); inn=ramp(u_,'#e8a0c0','#a01850','#4c0c3c','#1a0820'); inn=mix(inn,'#f0d0c0',sp*step(.75,.3,u_)*.85); out=mix(ramp(u_,'#30402c','#241830','#120a18'),'#6a4a70',step(.25,.05,vn)*.5); return np.where(ins,inn,out),.5,np.where(ins[:,0],.18*(1-u_),0)
        c.mesh(f'petal{i}',m,pp,rigid=f'petal{i}',dens=1.3)
    S_=Mesh(); 
    for i in range(7): a=i*.9; e=fx*math.cos(a)+fy*math.sin(a); S_+=tube('x',[fo+e*.024+fd*.03,fo+e*.040+fd*.10,fo+e*.022+fd*.165],[.009,.0065,.001],4,cap=False)
    c.mesh('fangs',S_,lambda p,n,k:(ramp(np.clip(((p-fo)@fd)/.16,0,1),'#70204c','#e8c8a8','#fff0d0'),.7,.12),rigid='head')
    # the gnome who stopped to smell it
    g=A([-.62,.62,.075]); sk=lambda p:(lambda q,s:np.maximum(smax(smax(smin(ell(q,(0,.03,0),(.066,.062,.070)),ell(q,(0,-.035,.025),(.040,.034,.036)),.02),-ell(s,(.026,.012,.062),(.018,.019,.024)),.006),-ell(q,(0,-.015,.075),(.009,.014,.02)),.004),-p[:,2]))(to_local(p,g,R3(18,24,-22)),sym(to_local(p,g,R3(18,24,-22))))
    c.part('skull',sk,g-[.12,.12,.09],g+[.12,.12,.12],.005,300,lambda p,n,k:(mix(c_bone(p,n,4),'#1c1410',step(.0,-.35,k.cav)*.9),.3),rigid='hips',flesh=False,dens=1.2); c.mesh('gnome_hat',felt_hat(g+[-.020,.045,.0],(-.45,1,.12),.24,.074,(-.7,-.8,.3),.7,4),p_felt('#8a1c16','#2c080a',g,(-.4,1,0),'#c8a040',None,2),rigid='hips',dens=.9); BO=Mesh(); T=[]
    for a,b,q,w in (((-.47,.50,.05),(-.30,.42,.13),None,.013),((-.30,.42,.13),(-.17,.50,.17),None,.010),((-.70,.42,.04),(-.75,.22,.07),None,.014),((-.55,.40,.05),(-.52,.20,.09),None,.014)): a,b=A(a),A(b); BO+=tube('x',[a,a*.85+b*.15,a*.15+b*.85,b],[w*1.5,w*.85,w*.8,w*1.4],5)
    for j in range(4): h=A([-.165,.505,.172]); BO+=tube('x',[h,h+[.022+.004*j,.030-.012*j,.012],h+[.050-.004*abs(j-1),.030-.020*j,.002]],[.0055,.005,.0025],3,cap=False)
    for j in range(5): y=.555-.034*j; BO+=tube('x',spline([(-.69+.005*j,y+.02,.02),(-.665,y,.085),(-.61,y-.012,.105),(-.555,y,.085),(-.53,y+.02,.02)],6),.0075,3,cap=False)
    c.mesh('bones',BO,lambda p,n,k:(mix(c_bone(p,n,6),'#4c5a34',step(.1,.5,nz(p,12))*.5),.25),rigid='hips'); VR=[A([(-.66+.10*math.sin(a*2.1)),.70-.045*a,.10+.03*math.cos(a*2.1)]) for a in np.linspace(0,10,15)]; c.mesh('noose',tube('x',VR,np.linspace(.016,.007,15),4,cap=False),PB,rigid='hips')
    # six whipping vines
    WB=[('w0',(.30,1.62,.03),(.55,.30)),('w1',(-.34,1.66,.03),(-.50,.34)),('w2',(.62,1.10,.03),(.62,-.05)),('w3',(-.60,1.20,.03),(-.62,.02)),('w4',(.36,.58,.03),(.45,-.24)),('w5',(-.22,.40,.03),(-.10,-.22))]; CH={}; REST={}; VV={}
    for i,(n,b,(dx,dy)) in enumerate(WB):
        b=A(b); q=lambda x,y,z:b+A([dx*x,dy*y,z]); CV=[b-[0,0,.03],q(.25,.5,.12),q(.70,1.3,.24),q(1.0,1.2,.42),q(.95,.5,.60),q(.62,.2,.66)]; REST[n]=CV; CH[n]=grow_bones(c,n,'hips',CV,5,.034,.010); v=VV[n]=Vine(CV,[.036,.032,.027,.021,.014,.004],30,3,10,.24,.2,i); c.part(n,v.sdf,np.maximum(v.Q.min(0)-.06,[-9,-9,-.05]),v.Q.max(0)+.06,.0062,200,lambda p,nn,k,v=v:(lambda s:(mix(PB(p,nn,k)[0]*1.15,mix('#6a2c40','#a8685c',.5+nz(p,30)),step(.45,1.,s)*.8),.35))(v.coord(p)[0]),bones=CH[n],dens=.9,p=5); T,Lw=Mesh(),Mesh()
        for j in range(3,29,2): o=v.Q[j]; a=j*2.4; e=v.N[j]*math.cos(a)+v.B[j]*math.sin(a); T+=tube('x',[o+e*v.R[j]*.6,o+e*(v.R[j]+.018)+v.T[j]*.004,o+e*(v.R[j]+.042)-v.T[j]*.018],[.0095,.006,.0005],3,cap=False)
        for j in (4,9,14,19,24): o=v.Q[j]; a=j*1.7+i; e=v.N[j]*math.cos(a)+v.B[j]*math.sin(a); L=.105-.0015*j; leaf(Lw,o+e*v.R[j],unit(e+v.T[j]*.5),v.T[j],L,L*.9,.3,True,1)
        c.mesh(n+'_thorns',T,lambda p,nn,k:(mix('#d8c090','#6a2024',.35+nz(p,40)),.5),bones=CH[n],dens=.8); c.mesh(n+'_leaves',Lw,pl,bones=CH[n],dens=.9,crease=20); c.cut(n,CH[n][1],.35)
    for n in ('w0','w1','w2','w3'): c.cut(n+'_tip',CH[n][3],.4)
    def fl(P,op,x=0,y=0,z=0): P.rot('head',x,y,z); [P.R.__setitem__(b,aa(w,-op)) for b,w in PT]                              # op>0 opens
    def wv(n,u,a=1.,f=1): i=int(n[1]); return [A(q)+A([.07*math.sin(2*math.pi*(u*f-.16*k)+i*1.9),.06*math.sin(2*math.pi*(u*f-.16*k)+i*1.1+1),.05*math.sin(2*math.pi*(u*f-.2*k)+i)])*a*max(0,k-1)/2.5 for k,q in enumerate(REST[n])]
    def act(name,dur,keys,face,ev=None,loop=False,amp=1.,lag=.02,wob=None):
        def f(P,t,u):
            face(P,t,u)
            for n in CH: w=wv(n,u,amp,max(1,round(dur/3))); cv=kcurve(t,[(q[0],w if q[1] is None else [REST[n][0]]+[A(x) for x in q[1]],*q[2:]) for q in keys[n]],lag) if n in keys else w; follow(P,CH[n],wob(n,cv,t,u) if wob else cv)
        clip(c,name,dur,f,loop,events=ev)
    e_=ease; act('idle',4.,{},lambda P,t,u:fl(P,-34+7*wave(u*2),4*wave(u),9*wave(u,.2),5*wave(u,.4)),None,True)
    act('walk',3.,{},lambda P,t,u:(P.move('hips',.02*wave(u),.02*wave(u*2),0),fl(P,-20+9*wave(u*2),6*wave(u*2),12*wave(u),0)),None,True,1.7)
    act('atk1',1.5,{'w0':[(0,None),(.5,[(.35,1.85,.18),(.42,2.10,.28),(.45,2.30,.30),(.38,2.44,.18),(.30,2.52,.04)]),(.66,[(.26,1.70,.30),(.18,1.68,.62),(.10,1.55,.92),(.04,1.32,1.18),(0,1.10,1.36)],'snap'),(.85,[(.26,1.62,.30),(.18,1.48,.60),(.10,1.22,.85),(.04,.95,1.0),(0,.70,1.05)]),(1.5,None)],'w1':[(0,None),(.6,[(-.38,1.88,.18),(-.45,2.14,.26),(-.46,2.34,.26),(-.40,2.46,.14),(-.32,2.52,.02)]),(.78,[(-.28,1.72,.30),(-.18,1.68,.62),(-.10,1.52,.92),(-.04,1.28,1.16),(0,1.05,1.32)],'snap'),(.95,[(-.28,1.62,.30),(-.18,1.46,.58),(-.10,1.20,.83),(-.04,.92,.98),(0,.68,1.02)]),(1.5,None)]},lambda P,t,u:(lambda k:fl(P,-34+62*k,-14*k,0,0))(e_(t/.45)*(1-e_((t-1.)/.4))),{'hit':.66,'hit2':.78},lag=.012)
    act('atk2',1.5,{'w2':[(0,None),(.5,[(.80,1.10,.14),(1.02,1.14,.22),(1.22,1.24,.24),(1.38,1.36,.20),(1.48,1.46,.10)]),(.68,[(.62,1.05,.32),(.46,1.02,.62),(.14,1.00,.86),(-.24,.98,.96),(-.62,.96,.92)],'snap'),(.86,[(.60,1.02,.30),(.38,.98,.56),(.02,.95,.72),(-.36,.93,.72),(-.70,.92,.60)]),(1.5,None)],'w4':[(0,None),(.55,[(.55,.52,.14),(.80,.45,.20),(1.02,.42,.22),(1.2,.46,.18),(1.32,.52,.10)]),(.74,[(.40,.50,.32),(.26,.42,.60),(-.04,.36,.82),(-.38,.34,.88),(-.70,.34,.80)],'snap'),(.92,[(.38,.48,.30),(.20,.40,.55),(-.12,.34,.70),(-.46,.32,.68),(-.74,.32,.55)]),(1.5,None)]},lambda P,t,u:(lambda k,b:fl(P,-34+48*k,0,(26-46*b)*k,0))(e_(t/.45)*(1-e_((t-1.)/.4)),e_((t-.5)/.2)),{'hit':.68},lag=.012)
    rng_={n:[(0,None),(.55,[A(REST[n][0])+[0,0,.22]]+[A([math.cos(a+i*1.047)*.46,1.22+math.sin(a+i*1.047)*.46,.42+.17*j]) for j,a in enumerate((0,.1,.25,.45))]),(.80,[A(REST[n][0])+[0,0,.22]]+[A([math.cos(i*1.047+j*.9)*(.42-.09*j),1.22+math.sin(i*1.047+j*.9)*(.42-.09*j),.45+.15*j]) for j in range(4)],'snap'),(1.9,[A(REST[n][0])+[0,0,.18]]+[A([math.cos(i*1.047+.5+j*1.1)*(.36-.085*j),1.22+math.sin(i*1.047+.5+j*1.1)*(.36-.085*j),.36+.12*j]) for j in range(4)]),(2.6,None)] for i,n in enumerate(('w2','w0','w1','w3','w5','w4'))}
    act('sig_choke',2.6,rng_,lambda P,t,u:(lambda k:fl(P,-34+(74+8*wave(t*2.2))*k,-6*k,0,14*wave(t*.8)*k))(e_(t/.6)*(1-e_((t-2.)/.5))),{'hit':.8},lag=.015)
    for nm,m in (('hit_l',-1),('hit_r',1)): act(nm,.55,{},lambda P,t,u,m=m:(lambda k:fl(P,-34-22*k,10*k,m*24*k,m*14*k))(snap(u/.16)*(1-e_((u-.16)/.84))),wob=lambda n,cv,t,u,m=m:[q+A([m*.12,.05,-.10])*max(0,k-1)/4*snap(u/.16)*(1-e_((u-.16)/.84)) for k,q in enumerate(cv)])
    act('stagger',1.4,{},lambda P,t,u:(lambda k:fl(P,-34+30*k,18*k,16*wave(t*2.5)*k,0))(snap(u/.14)*(1-e_((u-.6)/.4))),wob=lambda n,cv,t,u:[q+A([.10*wave(t*2.6,-.12*k),-.16,-.05])*max(0,k-1)/3*snap(u/.14)*(1-e_((u-.6)/.4)) for k,q in enumerate(cv)],amp=2.)
    lim={n:[(0,None),(.30,[A(REST[n][0])+A([WB[i][2][0]*.2*j,.10*j,.16*j]) for j in range(1,6)],'snap'),(.75,[A(REST[n][0])+A([WB[i][2][0]*.2*j,.12*j,.15*j]) for j in range(1,6)]),(1.45,[A(REST[n][0])+A([.03*math.sin(j*2+i),-.16*j+.10,.09+.015*j]) for j in range(1,6)]),(2.2,[A(REST[n][0])+A([.03*math.sin(j*2+i),-.17*j+.10,.075+.012*j]) for j in range(1,6)])] for i,n in enumerate(CH)}
    act('die',2.2,lim,lambda P,t,u:fl(P,-34+80*snap(t/.3)-22*e_((t-.8)/.9),-16*snap(t/.3)+62*e_((t-.8)/.9),7*math.sin(t*45)*(t<.8),18*e_((t-.8)/.9)),{'voice':.05},amp=.4,lag=.03); return c

# ===================================================================== ROCK PIXIE (area 43): as long as a hand
def rock_pixie():
    c=Creature('rock_pixie','Rock Pixie','roots','a43',2,gore='stone',tex=512,note='A palm of bad temper. Somebody sat on its house four hundred years ago. Fights with a stolen coffin nail.',weapon='coffin nail',mass=.8); doll_bones(c,.185,.060,.052,.005,.030,.014,(.030,.028,.016),.011,.021,lean=8,down=50,elbow=28,stance=9,toeout=20); hd=c.h('head'); z=lambda v:hd+A(v,float)
    c.face(eye=(.0145,.030,.0225),jaw=((0,.016,-.004),(0,.002,.022)),mouth=(0,.0125,.028),soft=.0015)
    GR=lambda p,n,k:(lambda v,g:(mix(mix(mix('#8c8a84','#4a4850',.5+.9*nz(p,55,1)),'#c8c2b4',step(.25,.6,noise3(p*420))*.6),'#b8863a',step(.12,.45,nz(p,38,5)+.3*k.up)*.75)*(1+.25*g)[:,None],.2))(0,np.clip(k.cav,-1,.5))
    def head(p):
        a=p-hd; q=sym(a); d=ell(a,(0,.032,.0),(.030,.028,.027)); d=smin(d,ell(a,(0,.010,.008),(.022,.013,.020)),.006)
        for v,o in (((.75,.5,.45),.0265),((.5,-.55,.7),.0275),((0,.6,.8),.0335),((.95,0,-.1),.0275)): d=smax(d,q@unit(v)-o-.032*unit(v)[1],.0015)                    # split along flat faces
        d=smin(d,chain(q,[(.002,.0335,.0285),(.015,.0400,.0260),(.0275,.0470,.0120)],[.0042,.0048,.0020],.002),.002); d=smin(d,chain(a,[(0,.036,.026),(0,.0265,.033),(0,.0225,.030)],[.0022,.0042,.0028],.002),.002)
        d=smax(d,-ell(q,(.0145,.0300,.0265),(.0078,.0062,.0085)),.0015); m=np.maximum(np.abs(a[:,1]-.0125+7.*np.minimum(q[:,0],.02)**2)-.0042,q[:,0]-.0175); d=smax(d,-np.maximum(m,.012-a[:,2]),.0012); d=smin(d,ell(a,(0,.0005,.020),(.010,.005,.006)),.003)
        return smin(d,chain(q,[(.026,.030,-.002),(.040,.040,-.008),(.052,.056,-.014)],[.0065,.0045,.0006],.002),.002)
    def ph(p,n,k): a=p-hd; r,g=GR(p,n,k); ins=(np.abs(a[:,1]-.0118)<.0065)&(np.abs(a[:,0])<.0165)&(a[:,2]<.0215)&(a[:,2]>.005); r=mix(r,'#5c4a6c',step(.012,.006,np.linalg.norm(sym(a)-A([.0145,.030,.024]),axis=1))*.7); cr=np.abs(noise3(p*[95,60,95]+2)); r=mix(r,'#e8e4da',step(.05,.0,cr)*step(.0,.3,nz(p,20,8))*.9); return np.where(ins[:,None],mix('#180c14','#d84c18',step(.016,.012,a[:,2])),r),g,np.where(ins,.7*step(.018,.012,a[:,2]),0.)
    c.part('head',head,z((-.060,-.012,-.034)),z((.060,.070,.042)),.0012,760,ph,bones=['head'],focus=[(z((0,.022,.028)),.018,4)],dens=1.6,crease=38,bump=lambda p:.0005*nz(p,260))
    E=Mesh()
    for s,m in (('l',1),('r',-1)): c.mesh('gem_'+s,rock((0,0,0),(.0078,.0070,.0062),3,(6,4),0).move(*z((m*.0145,.0297,.0215))),lambda p,n,k,m=m:(mix('#c0103c','#ff9a6a',step(.1,.95,n[:,1]*.6+n[:,2]*.5-m*n[:,0]*.3)),1.,.65),rigid='eye_'+s,crease=10,dens=2.)
    TU,TL,HR=Mesh(),Mesh(),Mesh(); r=np.random.default_rng(6)
    for i in range(7): x=(i-3)*.0046; y=.0125-7*x*x; (TU if i%2==0 else TL).__iadd__(tube('x',[z((x,y+(.0050 if i%2==0 else -.0050),.0262-14*x*x)),z((x,y+(-.0022 if i%2==0 else .0022),.0275-14*x*x))],[.0027,.0009],4))
    q_=lambda p,n,k:(mix('#e8e6f0','#a8a0b8',.5+nz(p,200)),.9); c.mesh('teeth_u',TU,q_,rigid='head'); c.mesh('teeth_l',TL,q_,rigid='jaw')
    for i,(x,zz,l,lx) in enumerate(((0,.004,.034,.0),(.011,-.002,.026,.35),(-.011,-.001,.029,-.3),(.004,-.013,.028,.15),(-.008,-.014,.022,-.35),(.018,-.010,.017,.7),(-.018,-.009,.016,-.75))): o=z((x,.050,zz)); u=unit((lx,1,-.25)); HR+=tube('x',[o,o+u*l*.72,o+u*l],[.0062-.0002*i,.0052,.0004],6)
    c.mesh('crystals',HR,lambda p,n,k:(ramp(np.clip((p[:,1]-hd[1]-.05)/.035,0,1),'#3c2458','#8a50c8','#e0b8ff'),1.,.22),rigid='head',crease=20)
    def limb(n,r1,sd,cl=None,ex=1.12):
        o,F=c.frame(n); L=np.linalg.norm(c.t(n)-c.h(n)); m=rock((0,0,0),(r1,L*.5*ex,r1*.9),sd,(6,5),.22).map(lambda v:(v+[0,L*.5,0])@F.T+o); c.mesh(n,m,cl or GR,rigid=n,crease=25,flesh=True); return o
    GL=Mesh(); 
    for i,(n,w,x) in enumerate((('neck',.012,2.6),('chest',.030,1.5),('spine',.022,1.3),('hips',.021,1.9))): limb(n,w,i+1,ex=x)
    for s in 'lr':
        for i,(n,w) in enumerate((('uparm',.0088),('forearm',.0098),('thigh',.0105),('shin',.0092),('foot',.0085))): limb(n+'_'+s,w,i*3+(s=='l')+20,ex=1.05); c.mesh(f'glow_{n}_{s}',rock(c.h(n+'_'+s),(.0052,)*3,i,(5,3),0),lambda p,n,k:(col('#ff8a28')*np.ones((len(p),1)),.4,.9),rigid=n+'_'+s)
        o,F=c.frame('hand_'+s); H=rock((0,0,0),(.0085,.0070,.0075),40+(s=='l'),(6,4)); H=H.map(lambda v:(v+[0,.007,0])@F.T+o)
        for j in range(3): H+=rock((0,0,0),(.0030,.0052,.0032),60+j,(5,3)).map(lambda v,j=j:(v+[(j-1)*.0055,.0145,.004])@F.T+o)
        c.mesh('hand_'+s,H,GR,rigid='hand_'+s,crease=25,flesh=True); [c.mesh(f'claw_{s}{j}',tube('x',[(lambda v:F@A(v)+o)(q) for q in (((j-1)*.0055,.017,.004),((j-1)*.0065,.024,.005))],[.0024,.0002],3,cap=False),q_,rigid='hand_'+s) for j in range(3)] if s=='l' else 0
    o,F=c.frame('hand_r'); g=o+F@A([0,.011,.0065]); ax=unit(np.cross(F[:,1],[-.6,-.3,.6])); ax=ax if ax[2]>0 else -ax; c.mesh('nail',tube('x',[g-ax*.030,g-ax*.026,g-ax*.0255,g+ax*.050,g+ax*.074],[.0085,.0085,.0034,.0030,.0003],5),lambda p,n,k:(c_metal(p,n,'#6a625a','#8a4014',.7,2),.45),rigid='hand_r',crease=25)
    MO=Mesh(); hp=c.at('hips',.3)
    for i in range(16): a=i*2*math.pi/16; leaf(MO,hp+A([math.sin(a)*.0195,.004,math.cos(a)*.0190]),(math.sin(a)*.35,-1,math.cos(a)*.35),(math.sin(a),.2,math.cos(a)),.022+.006*(i%3),.012,.05)
    c.mesh('moss_skirt',MO,lambda p,n,k:(mix('#3c5418','#a0b848',.45+.9*nz(p,200)),.1),rigid='hips')
    WG=[]
    for s,m in (('l',1),('r',-1)):
        for j,(a,L) in enumerate(((38,.092),(-8,.066))):
            b=c.at('chest',.75-.35*j)+A([m*.008,0,-.020]); e=unit((m*math.cos(math.radians(a)),math.sin(math.radians(a)),-.42)); n=f'wing{j}_{s}'; c.bone(n,'chest',b,b+e*L,.01,skin=False); WG.append((n,m,j)); w=unit(np.cross(e,[0,0,1]))*m; M=Mesh(); P=[(0,0),(.30,.20),(.72,.24),(1.,.05),(.80,-.16),(.52,-.13),(.42,-.25),(.12,-.09)]; V=A([b+e*x*L+w*y*L*-m*(1 if m<0 else -1) for x,y in P]); T=[[0,i,i+1] for i in range(1,7)]; nn=np.cross(V[1]-V[0],V[2]-V[0]); T=T if nn[2]>0 else [t[::-1] for t in T]; bk=A([0,0,-.0012]); M.add('x',V,T,np.zeros((8,2))); M.add('x',V+bk,[t[::-1] for t in T],np.zeros((8,2)))
            c.mesh(n,M,lambda p,nn,k,b=b:(mix(mix('#4a5870','#a89ac0',.5+.9*nz(p*[1,3,1],45)),'#1c1a2c',step(.05,.0,np.abs(noise3(p*[130,130,40])))*.8),1.,.05),rigid=n,crease=15); c.cut(n,n,.12)
    c.std_cuts(waist=False); st=dict(pose={'spine':(8,0,0),'head':(-6,0,0)},arm_l=(8,34,40),arm_r=(24,30,50),breath=2.2,sway=3,twitch=1.,idle=2.6,look=2.,stride=.055,step=.42,lift=.016,waddle=11,bob=.006,swing=38,lean=8,runlean=22,runstep=.26); biped_clips(c,**st)
    def wing(P,t,a=26.,b=0.): f=a*(1 if int(round(t*20))%2 else -1); [P.rot(n,0,m*(b-f*(1 if j==0 else -.8)),0) for n,m,j in WG]
    def redo(n,a,b):
        for k in c.clips:
            if k['name']==n: [wing(P,i/20,a,b) for i,P in enumerate(k['fr'])]
    redo('idle',5,14); redo('walk',8,20); redo('run',24,0); redo('stagger',30,0); redo('hit_l',20,0); redo('hit_r',20,0)
    def tuck(P,k): [P.rot(b+s,x*k) for s in 'lr' for b,x in (('thigh_',-28),('shin_',62),('foot_',30))]
    def fly(P,t,u): stand(P,st); P.move('hips',.006*wave(u),.055+.007*wave(u*2),0); P.rot('hips',24,0,6*wave(u)); P.rot('head',-26); tuck(P,.7+.15*wave(u*2)); wing(P,t,38)
    clip(c,'fly',1.,fly,True,speed=1.6)
    def a1(P,t,u): stand(P,st); a=ease(t/.4)*(1-snap((t-.42)/.12)); b=snap((t-.42)/.12)*(1-ease((t-.75)/.4)); h=ease(t/.25)*(1-ease((t-.9)/.25)); P.move('hips',0,.05*h+.02*a,-.035*a+.115*b); P.rot('hips',-18*a+46*b); P.rot('spine',0,-34*a+28*b); P.rot('head',10*a-34*b,14*a-12*b); P.rot('uparm_r',20*a-92*b,0,-26*a+16*b); P.rot('forearm_r',-60*a+46*b); P.rot('uparm_l',-30*a+40*b,0,30*b); P.rot('jaw',26*max(a,b)); tuck(P,h); wing(P,t,38*h)
    clip(c,'atk1',1.15,a1,events={'hit':.52})
    def a2(P,t,u): stand(P,st); a=ease(t/.35)*(1-snap((t-.38)/.1)); b=snap((t-.38)/.1)*(1-ease((t-.8)/.3)); h=ease(t/.2)*(1-ease((t-.85)/.3)); P.move('hips',0,.035*h,-.02*a+.10*b); P.rot('hips',26*b-14*a); P.rot('head',-24*a+14*b,0,18*wave(t*9)*b); P.rot('jaw',(34*a+30*b*(.5+.5*wave(t*9)))); [P.rot('uparm_'+s,-88*b-20*a,0,m*(24*a)) for s,m in(('l',1),('r',-1))]; tuck(P,h); wing(P,t,38*h)
    clip(c,'atk2',1.15,a2,events={'hit':.48})
    def tan_(P,t,u):
        k=ease(u/.1)*(1-ease((u-.88)/.12)); stand(P,st); s=wave(t*3.4); P.rot('spine',10*k,8*s*k); P.rot('head',-14*k,16*s*k,8*s*k); P.rot('jaw',(16+14*wave(t*6.8))*k); P.rot('uparm_l',(-60+50*s)*k,0,22*k); P.rot('uparm_r',(-60-50*s)*k,0,-22*k); P.move('hips',0,-.003*k); P.foot('leg_l',0,.020*max(0,s)*k,.004*k); P.foot('leg_r',0,.020*max(0,-s)*k,.004*k); wing(P,t,16*k,10)
    clip(c,'sig_tantrum',2.35,tan_,events={'voice':.1}); return c
ALL=[stump,face_codger,face_pipsqueak,face_dandy,grab_root,black_ivy,rock_pixie]
