"""The undead of the river (a18), the crawling man (a19), the buried one (a29) and the shadow gardener (a28). Skeletons and Jorg: skeletons.py"""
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
def shell(mat,fn,nu,nv,keep=None,thick=.006):
    """two-sided cloth fn(u,v)->points. The grid is shaken and torn triangle by triangle, so that holes and hems look ripped and not cut out in squares"""
    r=np.random.default_rng(nu*31+nv); u,v=np.meshgrid(np.arange(nu+1.)/nu,np.arange(nv+1.)/nv); w=nu+1
    if keep is not None: a=r.uniform(-.34,.34,u.shape)/nu; a[:,[0,-1]]=0; b=r.uniform(-.34,.34,u.shape)/nv; b[-1]=0; b[:,-1]=b[:,0]; b[0]=np.abs(b[0]); u=u+a; v=v+b
    u,v=u.ravel(),v.ravel(); P=fn(u,v); T=[]
    for j in range(nv):
        for i in range(nu): a,b,c,d=j*w+i,j*w+i+1,j*w+i+w+1,j*w+i+w; T+=[[a,b,c],[a,c,d]] if (i+j)%2 else [[a,b,d],[b,c,d]]
    T=A(T)
    if keep is not None: T=T[keep(u[T].mean(1),v[T].mean(1),P[T].mean(1))]
    n=np.zeros_like(P); q=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3): np.add.at(n,T[:,k],q)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; z=np.zeros((len(P),2)); return Mesh().add(mat,P,T,z).add(mat,P-n*thick,T[:,::-1],z)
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
def snug(sdf,P,D,off=.010,n=26,zmin=None):
    P=A(P,float).copy(); D=np.broadcast_to(A(D,float),P.shape)
    for _ in range(n): P+=D*(np.clip(sdf(P)-off,-.02,.2)*.85)[:,None]
    if zmin is not None: P[:,2]=np.maximum(P[:,2],zmin if np.ndim(zmin) else float(zmin))
    return P
def panel(sdf,x0,x1,y0,y1,nu,nv,off=.012,zmin=.05,keep=None,back=False,taper=0.,thick=.005):
    """cloth that hangs on the front (back) of a body"""
    s=-1 if back else 1
    def fn(u,v): w=1-taper*(1-v); return snug(sdf,np.stack([((x0+x1)/2+(x1-x0)*(u-.5)*w)*s,y0+(y1-y0)*v,np.full_like(u,.7*s)],1),(0,0,-s),off,zmin=None if zmin is None else zmin) if s>0 else snug(sdf,np.stack([-((x0+x1)/2+(x1-x0)*(u-.5)*w),y0+(y1-y0)*v,np.full_like(u,-.7)],1),(0,0,1),off)*[1,1,1]
    return shell('x',fn,nu,nv,keep,thick)
def wrap(c,sdf,th0,th1,y0,y1,nu,nv,off=.012,keep=None,r0=.25,thick=.005,flare=0.):
    J=A([c.h('hips')-[0,.3,0],c.h('hips'),c.h('spine'),c.h('chest'),c.t('chest')])
    def fn(u,v):
        th=np.radians(th0+(th1-th0)*u); y=y0+(y1-y0)*v; C=np.stack([y*0,y,np.interp(y,J[:,1],J[:,2])],1); D=np.stack([np.sin(th),y*0,np.cos(th)],1); return snug(sdf,C+D*r0,-D,off)+D*(flare*(1-v))[:,None]
    return shell('x',fn,nu,nv,keep,thick)
def skirt(c,a0,b0,a1,b1,top,bot,nu,nv,seed=0,torn=.3,wav=.02,thick=.005,z0=0.):
    H=c.h('hips')
    def fn(u,v): th=u*2*np.pi; k=1-v; w=1+wav/a1*4*k*np.sin(th*7+seed)+.05*k*np.sin(th*3+seed*2); return np.stack([(a0+(a1-a0)*k)*w*np.sin(th),bot+(top-bot)*v,H[2]+z0+(b0+(b1-b0)*k)*w*np.cos(th)],1)
    return shell('x',fn,nu,nv,lambda u,v,q:(v>torn*(.75+.9*noise3(np.stack([np.sin(u*6.28)*3.1,np.cos(u*6.28)*3.1,u*0+seed],1))))&(noise3(q*15+seed)>-.62+.3*(1-v)),thick)
def tube_on(c,bone,f0,f1,r0,r1,nu=9,nv=4,seed=0,torn=.4,thick=.005):
    """sleeve, bandage, trouser leg round a bone"""
    o,R=c.frame(bone); L=np.linalg.norm(c.t(bone)-c.h(bone)); fn=lambda u,v:o+np.stack([(r1+(r0-r1)*v)*(1+.08*np.sin(u*25+v*5+seed))*np.sin(u*6.2832),L*(f1+(f0-f1)*v),(r1+(r0-r1)*v)*(1+.08*np.sin(u*19+seed))*np.cos(u*6.2832)],1)@R.T
    def keep(u,v,q): return v>torn*(.6+noise3(np.stack([np.sin(u*6.28)*2.5,np.cos(u*6.28)*2.5,u*0+seed*3.3],1)))
    return shell('x',fn,nu,nv,keep,thick)
P_weed=lambda seed=0,a='#54641f',b='#18260f':(lambda p,n,k:(mix(mix(a,b,.45+1.1*nz(p,14,seed)),'#8a7a2c',step(.25,.5,nz(p,30,seed+3))*.6),.75))
P_hair=lambda a='#24241e',b='#080908':(lambda p,n,k:(c_hair(p,n,a,b)*(1+.5*nz(p,40))[:,None],.7))
P_rope=lambda a='#8a7448',b='#33240f':(lambda p,n,k:(mix(a,b,.4+.5*np.sin((p[:,0]+p[:,1]*1.3+p[:,2])*420)+.6*nz(p,16)),.2))
P_met=lambda a='#74756f',r='#6e3a18',amt=.5,s=1:(lambda p,n,k:(mix(c_metal(p,n,a,r,amt,s),'#3f4a1c',step(.2,.5,nz(p,11,s+5))*.5),.45))
def P_gold(p,n,k): return mix('#e0b040','#6a4410',.35+.9*nz(p,60)),.8
def hang(c,name,parent,a,L,w,n=6,spring=(.12,.12,1.),d=(0,-1,0),nrm=(0,0,1),col_=None,tw=1.2,k=2):
    """a dangling strip of weed on its own spring bone"""
    a=A(a,float); b=a+unit(d)*L; c.bone(name,parent,a,b,.02,spring=spring,skin=False); m=Mesh(); s=np.cross(unit(d),A(nrm,float))
    for i in range(k): x=s*w*1.3*(i-(k-1)/2); f=1-.25*i; m+=ribbon([a+x*.5+A([0,.012,0]),lerp(a,b,.35*f)+x+A(nrm)*.01,lerp(a,b,.7*f)-x*.3,lerp(a,b,f)+x*.6],[w*.8,w,w*.8,w*.25],nrm,n,tw,i*1.7)
    c.mesh(name,m,col_ or P_weed(len(name)+len(c.parts)),rigid=name,dens=.8)
def hair(c,at,L,n=14,a0=-130,a1=130,w=.011,seed=0,part=.0,col_=None,name='hair',low=False):
    """wet strands from the crown on three spring bones"""
    r=np.random.default_rng(seed); G={'l':Mesh(),'r':Mesh(),'b':Mesh()}
    for sd,x,z in (('l',.080,.0),('r',-.080,.0),('b',0,-.105)): q=at((x,-.05,z)); c.bone(name+'_'+sd,'head',q,q-[0,L*.9,0],.022,spring=(.12,.15,1.),skin=False)
    for i in range(n):
        t=math.radians(a0+(a1-a0)*(i+.3*r.random())/(n-1)); s,k=math.sin(t),-math.cos(t); l=L*(.65+.45*r.random()); g=lambda f,y:at((f*.079*s,y,-.010+f*.103*k)); e=g(1.10+.1*r.random(),-.03); x=A([.02*r.normal(),0,.02*r.normal()]); sd='l' if s>.55 else 'r' if s<-.55 else 'b'
        G[sd]+=ribbon(([] if low else [at((part+.02*s,.127,-.01+.02*k)),g(.80,.100)])+[g(1.0 if low else 1.03,.036),e,e+x-[0,l*.5,0],e+x*1.6-[0,l,0]],[w*.8,w*1.4,w*1.3,w*1.1,w*.8,w*.2],A([s,.25,k]),9,.5*r.normal(),.0,.15)
    for sd,m in G.items():
        if m.parts: c.mesh(name+'_'+sd,m,col_ or P_hair(),bones=['head',name+'_'+sd],p=4,dens=.8)
# ============================================================ the ghoul
MOUTH=[(0,-.071,.101),(.020,-.070,.094),(.038,-.066,.076),(.051,-.057,.052)]
def ghoul(id,name,area,hp,note,weapon='claws and teeth',bk={},hk={},hs=1.,hsq=(1,1,1),hz=.012,bd={},hand={},hl={},hr={},foot={},pal={},w=(),seed=0,tris=4300,extra=None,pex=None,algae=.5,blood=.6,teeth=(13,.015,.0030),tear=1.,eyes='lr',eye={},mass=60,res=.0095,gore='ghoul',tex=1024):
    c=Creature(id,name,'undead',area,hp,gore=gore,note=note,weapon=weapon,mass=mass,tex=tex); c.biped(**bk); hk=dict(dict(mouth=.7,gaunt=.8,lids=.12,age=.7,nose=.8,ear=1.),**hk); h,at=human_head(c,hs,z=hz,sq=hsq,**hk); o=at((0,0,0)); q=at((1,1,1))-o; mq=q.min(); c.at_=at; c.hs=(o,q)
    hd=dict(dict(curl=.38,claw=.030,long=1.22,r=.88,spread=.2),**hand); b=body(c,hands={'l':c.hand('l',**dict(hd,**hl)),'r':c.hand('r',**dict(hd,**hr))},feet=dict(dict(kind='human',claw=.014,s=1.02*c.H/1.75),**foot),**bd); w=[(A(x,float),A(y,float)) for x,y in w]
    def sk(p):
        d=smin(b(p),h(p),.022*hs); u=(p-o)/q; i=np.linalg.norm(u,axis=1)<.17
        if i.any(): 
            v=u[i]; s=sym(v); z=d[i]; m=chain(s,MOUTH,A([.0125,.0125,.0112,.0068])*tear,.004); m=smin(m,ell(v,(0,-.071,.058),(.029,.0135,.036)),.004); z=smax(z,-m*mq,.0035); z=smax(z,-ell(s,(.034,.0125,.088),(.016,.006,.014))*mq,.006); d[i]=z
        for x,r in w: d=smax(d,-(ell(p,x,r)+.005*noise3(p*70)),.006)
        return extra(p,d,u) if extra else d
    P=dict(dict(base='#7d8a6a',dark='#3a4636',blotch='#5a4a5c',vein='#2c3a44',pale='#a3a888',low='#43304a',ext='#1c1a20'),**pal); tips=[c.t('hand_l'),c.t('hand_r')]; fe=c.h('foot_l')[1]; H=c.H
    def pt(p,n,k):
        r=c_skin(p,n,P['base'],P['dark'],P['blotch'],P['vein'],seed); N=nz(p,5,seed+1); r=mix(r,P['pale'],step(.0,.8,n[:,2])*step(.35,.62,p[:,1]/H)*np.clip(.55+N,0,1)*.65); r=mix(r,P['low'],step(.0,.75,-n[:,2]+.7*N)*.75)
        e=np.min([np.linalg.norm(p-t,axis=1) for t in tips],0); r=mix(r,P['ext'],np.clip(step(.24,.03,e+.05*N)+step(.20,.0,p[:,1]+.06*N)*.8,0,.93)); r=mix(r,col(P['dark'])*.35,step(.0,-.45,k.cav)*.6); r=mix(r,'#3b471a',step(.10,.42,nz(p,7.5,seed+4)-k.cav*.35)*algae); dr=step(.28,.62,noise3(p*[50,3.1,50]+seed)); r=r*(1-.28*dr)[:,None]; g=.38+.42*dr
        u=(p-o)/q; f=(np.linalg.norm(u-[0,-.01,.0],axis=1)<.16); X=np.abs(u[:,0]); r=mix(r,'#1a0c16',f*(u[:,2]>.03)*np.exp(-((X-.032)/.022)**2-((u[:,1]-.001)/.0175)**2)*.9)
        m=chain(np.stack([X,u[:,1],u[:,2]],1),MOUTH,A([.0125,.0125,.0112,.0068])*tear,.004); inn=f&(m<.0022); r=np.where(inn[:,None],mix('#8a3038','#1d060a',step(.092,.058,u[:,2])+.5*nz(p,60)),r); r=mix(r,'#6a2a30',f*step(.0085,.002,m)*~inn*.8); g=np.where(inn,.85,g)
        c0=at((0,-.085,.08)); bl=step(.10,.0,np.abs(p[:,0]-c0[0])+.05*N)*step(.0,.35,n[:,2])*step(-.42,.0,p[:,1]-c0[1])*(p[:,1]<c0[1]+.01)*step(.0,.30,noise3(p*[60,4,60]+seed+7)+.35*step(-.18,.0,p[:,1]-c0[1])); r=mix(r,'#30090a',bl*blood); g=g+.2*bl*blood
        for x,s in w:
            d=np.linalg.norm((p-x)/s,axis=1)+.18*nz(p,40); below=step(1.,.2,np.abs(p[:,0]-x[0])/s[0]+.3*N)*step(-.28,.0,p[:,1]-x[1])*(p[:,1]<x[1])*(np.abs(p[:,2]-x[2])<.14)*step(-.1,.3,noise3(p*[70,5,70]+seed)); r=mix(r,'#2c0a0c',below*.75); r=mix(r,'#b5a878',step(1.45,1.2,d)*.6); r=mix(r,'#4a1a34',step(1.25,1.12,d)); r=np.where((d<1.10)[:,None],ramp(np.clip(nz(p,45,3)+.5+.4*k.cav,0,1),'#1a0508','#6a1418','#a4433a'),r); g=np.where(d<1.1,.9,g)
        if pex: r,g=pex(p,n,k,r,g,u)
        return r,np.clip(g,0,1)
    R=.9 if H<1.95 else 1.05; fc=[(at((0,-.02,.05)),.115*hs,10)]+[(c.at('hand_'+s,.8),.10,3.4) for s in 'lr']; c.sk=sk
    c.part('body',sk,(-R,0,-.50),(R,H+.12,.70),res,tris,pt,focus=fc,bump=lambda p:.0011*nz(p,70,seed,2)+.0016*nz(p,26,seed+2,2))
    n,L,rr=teeth; rg=np.random.default_rng(seed+2); T={'head':Mesh(),'jaw':Mesh()}
    for part,y,s in (('head',-.0600,-1),('jaw',-.0830,1)):
        for i in range(n):
            if rg.random()<.09: continue
            a=(i-(n-1)/2)/((n-1)/2)*1.30+.05*rg.normal(); x,z=.0345*math.sin(a),.040+.0445*math.cos(a); l=L*(.6+.7*rg.random())*(1.25 if abs(abs(a)-.5)<.12 else 1); lean=.004*rg.normal(); yy=y+(.006 if abs(a)>1 else 0); T[part]+=tube('x',[at((x*.96,yy-s*.004,z-.002)),at((x+lean*.4,yy+s*l*.5,z+.0015)),at((x+lean,yy+s*l,z-.001))],[rr*hs*1.25,rr*hs*.9,.0006],3)
    ty=o[1]-.071*q[1]
    for part,m in T.items(): c.mesh('teeth_'+part,m,lambda p,n,k:(mix('#cdbb82','#4a3010',step(.004,.016,np.abs(p[:,1]-ty))*.8+.5*nz(p,80)),.7),rigid=part,shade=.6)
    for s in eyes: c.eye(s,.0187*hs,**dict(dict(iris='#a9b8a4',white='#c4c6a6',pupil='round',psize=.15,isize=.55,glow=.13,veins=.8),**eye))
    c.std_cuts(waist=True,hands=True); return c,at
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
# ============================================================ the seven of the river
def ghoul_bride():
    """strangled on her wedding night and thrown in with the flowers"""
    c,at=ghoul('ghoul_bride','The Bride','a18',4,'Strangled on her wedding night. The broken neck lets the head loll; the bouquet is still in her fist.',bk=dict(H=1.66,sh=.150,hip=.090,neck=.125,torso=.47,arm=(.28,.26,.18),hunch=10,neckf=14,armdown=56,elbow=22,stance=2,ra=.9),hk=dict(fem=True,gaunt=.9,nose=.55,lids=-.15,age=.3,brow=.7,smile=-.3),hs=.97,hsq=(.95,1.05,1),bd=dict(w=.84,d=.88,ribs=.7,arm=.80,leg=.84,neck=.66,bust=.016,musc=.25,butt=.95,spine=.5),hand=dict(long=1.35,r=.72,claw=.036),hl=dict(curl=.95,long=1.05,claw=.01),
        pal=dict(base='#8f9a86',dark='#55624f',blotch='#6a5674',vein='#4a5a78',pale='#b9bfa6',low='#483c52',ext='#20162a'),seed=11,algae=.28,blood=.5,teeth=(15,.013,.0024),mass=44,tris=3500,eye=dict(iris='#c8d4d0',white='#d6d8c4',psize=.12,glow=.2),
        pex=lambda p,n,k,r,g,u:(mix(r,'#2c1230',.88*np.clip(np.max([np.exp(-((p[:,1]-ny-.016*i-.010*np.sin(np.arctan2(p[:,0],p[:,2]-nz_)*2+i))/.0062)**2) for i in range(-2,3)],0),0,1)*(np.linalg.norm(p-nk,axis=1)<.115)),g))
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); dr=lambda s:lambda p,n,k:(mix(mix(c_cloth(p,n,'#cbc4a4','#8d8a6c',s,1.),'#4c5a2c',step(.62,.30,p[:,1]/c.H+.10*nz(p,8))*.85),'#4a2018',step(.22,.42,nz(p,6,s+2))*.6),.35)
    c.mesh('skirt',skirt(c,.134,.124,.235,.215,hy+.10,.26,19,7,3,.42,.030,z0=-.012),dr(1),bones=['hips','thigh_l','thigh_r','shin_l','shin_r'],p=2.5); c.mesh('bodice',wrap(c,sk,-180,180,hy+.06,ch[1]+.135,18,6,.009,lambda u,v,q:(v<.70+.25*noise3(q*22)+.18*(q[:,0]>.02))&(noise3(q*17+4)>-.5),r0=.20),dr(2),bones=['hips','spine','chest'],p=3)
    c.mesh('strap',ribbon([ch+[.085,.10,.095],ch+[.105,.165,.05],ch+[.10,.17,-.035],ch+[.07,.09,-.10]],[.016,.013,.013,.016],(0,1,.1),8),dr(3),rigid='chest')
    hair(c,at,.44,17,-150,125,.0125,4,.012)
    V=Mesh(); F=Mesh(); r=np.random.default_rng(3); q=[at((.086*math.sin(a),.082+.012*math.sin(a*3),-.008+.108*math.cos(a))) for a in np.linspace(0,2*np.pi,15)]; V+=tube('x',q,.0062,3,cap=False)                                  # crown of drowned water lilies, veil of net weed behind
    for a in (-2.6,-1.5,-.62,.30,1.2,2.2):
        o=at((.088*math.sin(a),.090,-.008+.110*math.cos(a))); N=unit(A([math.sin(a),.7,math.cos(a)])); X=unit(np.cross(N,[0,1,.1])); Y=np.cross(N,X)
        for i in range(6): t=i*1.047+a; d=X*math.cos(t)+Y*math.sin(t); dro=.3+.9*r.random(); F+=ribbon([o,o+d*.014+N*.010,o+d*.030+N*.012*(1-dro)],[.004,.0085,.001],N,4,wav=0)
    c.mesh('crown',V,P_weed(2),rigid='head'); c.mesh('lilies',F,lambda p,n,k:(mix('#d8c9b4','#7a4a4c',.4+1.1*nz(p,60)),.4),rigid='head')
    c.bone('veil','head',at((0,.06,-.11)),at((0,-.48,-.22)),.03,spring=(.1,.2,.9),skin=False); vf=lambda u,v:np.stack([at((0,0,0))[0]+(.085+.10*(1-v))*np.sin((u-.5)*2.6),at((0,-.50,0))[1]+.60*v,at((0,0,0))[2]-.03-(.095+.075*(1-v)+.012*np.sin(u*20)*(1-v))*np.cos((u-.5)*2.6)],1); c.mesh('veil',shell('x',vf,10,7,lambda u,v,q:v>.30*np.abs(np.sin(u*9))+.14*noise3(q*30),.003),lambda p,n,k:(mix('#a9ad8a','#46532c',.45+.9*nz(p,12)),.3),bones=['head','veil'],p=3)
    o,ax,f=c.grip('l'); B=Mesh(); R=Mesh(); X=unit(np.cross(ax,f))
    for i in range(9): t=i*2.4; d=unit(ax+.32*(X*math.cos(t)+f*math.sin(t))*(i/9)**.5); L=.15+.05*r.random(); e=o+d*L; B+=tube('x',[o-ax*.09+f*.004*math.sin(t),o,e],[.0035,.0045,.003],3); R+=sphere('x',.017,6,4).scale(1,.8,1).move(*(e-[0,.013,0])) if i%3 else tube('x',[e-d*.005,e+d*.02,e+d*.06],[.004,.0085,.004],5)
    c.mesh('stems',B,P_weed(5),rigid='hand_l'); c.mesh('roses',R,lambda p,n,k:(mix('#6a2434','#1c0a10',.4+1.2*nz(p,50)),.4),rigid='hand_l'); c.mesh('ribbon',ribbon([o-ax*.05,o-ax*.07+f*.03,o-ax*.10-[0,.09,-.01],o-ax*.09-[0,.17,0]],[.008,.009,.008,.004],(1,0,0),7,1.),dr(4),rigid='hand_l'); w=c.h('hand_r')+c.frame('hand_r')[1]@A([-.012,.112,.004]); c.mesh('ring',ring(w,c.t('hand_r')-c.h('hand_r'),.0125,.0032,8,4),P_gold,rigid='hand_r')
    st=dict(pose={'head':(6,-8,24),'neck':(6,0,10),'hips@':(0,-.01,0)},arm_l=(30,6,62),arm_r=(4,10,14),sway=4,twitch=.7,stride=.42,step=1.3,waddle=2,swing=8,bob=.012,lift=.05,lean=2)
    ghoul_clips(c,st,0,'trail',dk=dict(arms=((-35,20,95),(0,75,12)),head=(-6,34,20),T=1.8),rk=dict(s='r',up=120,tw=40,w=.36,T=.85,jaw=34),lk=dict(far=.6,w=.4,shake=34),ck=dict(T=.9))
    def waltz(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.5,dict(F0,**{'uparm_l':(-34,0,44),'uparm_r':(-66,0,-8),'forearm_r':(-46,0,0),'head':(-4,0,-14),'spine':(0,10,8)})),(1.1,{'uparm_l':(-34,0,44),'uparm_r':(-66,0,-8),'forearm_r':(-46,0,0),'head':(-4,10,-8),'spine':(0,-14,-8),'hips@':(.05,0,0),'leg_l>':(.08,0,.03),'leg_r>':(0,.02,0,15)}),(1.5,dict(F0,**{'uparm_l':(-34,0,44),'uparm_r':(-66,0,-8),'forearm_r':(-46,0,0),'head':(-4,10,-8),'spine':(0,10,6)})),(1.62,dict(F0,**{'uparm_l':(20,0,40),'uparm_r':(20,0,-40),'head':(-26,10,-46),'jaw':(46,0,0),'spine':(-14,0,0)}),'snap'),(2.2,dict(F0,**{'uparm_l':(24,0,44),'uparm_r':(24,0,-44),'head':(-24,4,-44),'jaw':(50,0,0),'spine':(-16,0,0)})),(2.7,F0)])
    clip(c,'sig_waltz',2.7,waltz,events={'voice':1.6}); return c
nk=A([0,1.375,.02]); ny,nz_=1.372,.0      # the bride's neck, for the finger marks
def ghoul_ferryman():
    """run through with his own oar by a passenger who would not pay"""
    c,at=ghoul('ghoul_ferryman','The Ferryman','a18',7,'A passenger ran him through with his own oar and left one coin.',weapon='claws, his own oar',bk=dict(H=1.84,sh=.180,neck=.10,torso=.55,arm=(.37,.36,.21),hunch=38,neckf=34,armdown=60,elbow=20,stance=8,toeout=22),hk=dict(gaunt=1.1,nose=1.35,hook=1.3,age=1.,brow=1.3,sad=.6,ear=1.2),hs=1.03,hsq=(.94,1.08,1),bd=dict(w=.92,d=.92,ribs=1.,arm=.88,leg=.84,neck=.8,musc=.75,spine=1.,hump=.015),hand=dict(long=1.35,r=1.,claw=.034),
        pal=dict(base='#6f7a4e',dark='#2e3a22',blotch='#7a6a34',vein='#26342c',pale='#97996a',low='#38283a',ext='#141a12'),seed=23,algae=.75,blood=.35,eyes='l',mass=62,tris=3900,teeth=(10,.018,.0034))
    r=np.random.default_rng(5); O=c.pt('chest',(-.045,.055,.0)); D=unit(A([.10,.22,1.])); wd=lambda s=0:(lambda p,n,k:(mix(c_wood(p,n,'#7a6240','#33240f',D,s),'#2c0c0a',step(.16,.10,np.abs((p-O)@D))*.7+.0),.3))
    c.mesh('oar_shaft',tube('x',[O-D*.52,O-D*.2,O+D*.17,O+D*.31,O+D*.335],[.020,.020,.019,.018,.012],8)+sum((tube('x',[O+D*.30+v,O+D*(.36+.04*r.random())+v*1.7],[.007,.001],3) for v in A([(.011,0,0),(-.010,.006,0),(0,-.011,0),(.002,.011,0)])),Mesh()),wd(),rigid='chest'); X=unit(np.cross(D,[0,1,0])); X=unit(X+np.cross(D,X)*.5)
    c.mesh('oar_blade',blade(O-D*.44,-D,X,[(0,.018,.018),(.08,.055,.05),(.20,.085,.080),(.40,.088,.085),(.46,.080,.06),(.50,.050,.075),(.52,.02,.03)],.016),wd(3),rigid='chest')
    c.mesh('coin',lathe('x',[(0,0),(.0185,0),(.0205,.0015),(.0195,.0045),(.012,.004),(0,.0045)],12).rot(90).rot(-6,-12).move(*at((-.0315,.001,.0795))),lambda p,n,k:(P_gold(p,n,k)[0],.9,np.full(len(p),.06)),rigid='head')
    # rotten straw hat
    def hatf(u,v): t=u*2*np.pi; q=1-v; R=np.interp(q,[0,.18,.42,.46,.7,1],[.012,.070,.093,.105,.20,.285]); y=np.interp(q,[0,.18,.42,.46,.7,1],[.198,.196,.112,.095,.080,.030])-.05*step(.6,1.,q)*np.sin(t*2+.6)+.012*np.sin(t*5)*q; o=c.hs[0]; return np.stack([o[0]+R*np.sin(t),o[1]+y*1.0+.0,o[2]-.012+R*np.cos(t)-.0*y],1)
    c.mesh('hat',shell('x',hatf,20,9,lambda u,v,q:~((np.abs(u-.13)<.07)&(v<.33))&~((np.abs(u-.62)<.10)&(v<.22))&~((np.abs(u-.36)<.05)&(v>.55)&(v<.9)),.007),lambda p,n,k:(mix(mix('#8f7a40','#3a2c12',.4+.35*np.sin(np.hypot(p[:,0],p[:,2]-c.hs[0][2])*520)+.7*nz(p,12)),'#43501f',step(.1,.4,nz(p,8,3))*.8),.3),rigid='head')
    hang(c,'hatweed','head',at((.17,.055,-.10)),.30,.012); jb=at((0,-.105,.075)); c.bone('beard','jaw',jb,jb-[0,.34,-.02],.03,spring=(.15,.15,1.),skin=False); B=Mesh()
    for i in range(13): x=(i-6)/6; a=at((.046*x,-.092-.014*(1-x*x),.082-.045*x*x-.006*(i%2))); L=.20+.16*(1-abs(x))+.05*r.random(); B+=ribbon([a+[0,.006,-.004],a+[0,-.03,.016],a+[-.01*x,-L*.6,.012],a+[-.02*x,-L,.0]],[.004,.0065,.005,.001],(.5*x,0,1),6,1.6*r.normal(),.3*x)
    c.mesh('beard',B,P_weed(7,'#6a7434','#27301a'),bones=['jaw','beard'],p=4); hy=c.h('hips')[1]; hz=c.h('hips')[2]
    rag=lambda p,n,k:(c_cloth(p,n,'#8a4a30','#34160e',4,1.,'#3a3a1c'),.35); c.mesh('loin',skirt(c,.150,.118,.175,.150,hy+.055,hy-.30,16,5,8,.55,.02),rag,bones=['hips','thigh_l','thigh_r'],p=2.5); c.mesh('belt',ring((0,hy+.050,hz),(0,1,.05),.122,.0105,16,5,.004,1.28)+ring((0,hy+.030,hz),(0,1,-.05),.122,.0105,16,5,.004,1.28),P_rope(),bones=['hips'])
    a=A([.10,hy+.03,hz+.11]); c.bone('rope','hips',a,a-[0,.42,0],.02,spring=(.1,.1,1.),skin=False); c.mesh('rope',tube('x',spline([a+[-.02,.012,0],a+[.012,-.05,.02],a+[-.005,-.22,.01],a+[.01,-.40,0]],7),[.010]*6+[.014],5),P_rope(),rigid='rope')
    st=dict(pose={'head':(-14,0,-6),'hips@':(0,-.05,0)},arm=(12,14,24),sway=5,breath=1.4,twitch=.3,stride=.66,step=1.5,waddle=7,swing=30,lean=8,limp=.35)
    ghoul_clips(c,st,0,'low',dk=dict(arms=((0,88,12),(-20,70,50)),head=(0,-34,0),T=2.0),rk=dict(s='l',up=160,tw=44,w=.52,T=1.2,step_=.42),lk=dict(far=.45),ck=dict(T=1.3,reach=.20,low=.17)); c.cut('oar','chest',.0) if 0 else None
    g=O+D*.22
    def row(P,t,u):
        k=ease(t/.4)*(1-ease((t-2.6)/.4)); a=wave(t/1.1); stand(P,st); P.move('hips',0,-.06*k,.05*a*k); P.rot('spine',12*a*k,10*k,0); P.rot('head',-8*k-14*a*k,0,10*k); P.rot('jaw',14*k*max(0,a))
        for s,m,dz in (('l',1,.07),('r',-1,-.06)): q=P.point('chest',g+D*dz); h0=P.world('hand_'+s)[1]; W=lerp(h0,q+A([m*.05,.11,-.06]),k); P.ik('arm_'+s,W,pole=(m,-.3,-.5),end=(14*k,0,-m*30*k))
        P.foot('leg_l',0,0,.14*k); P.foot('leg_r',0,0,-.14*k)
    clip(c,'sig_row',3.,row,events={'voice':.6}); return c
SHIRT=lambda s:lambda p,n,k:(mix(mix(mix('#a89a72','#3d5068',step(-.2,.2,np.sin(p[:,1]*150))),'#46502a',step(.0,.4,nz(p,7,s))*.75),'#321210',step(.22,.4,nz(p,9,s+4))*.7),.35)
def halfface(sd,seed):
    """one side of the face eaten away: extra sculpt and paint. The brothers miss opposite halves"""
    def ex(p,d,u): v=u*[sd,1,1]; m=step(.004,.014,v[:,0]+.006*noise3(u*60))*step(.085,.065,u[:,1]+.022*noise3(u*28))*step(.02,.045,u[:,2]); d=d+.0052*m*(1+.6*noise3(u*85)); return smax(d,-(ell(v,(.0325,.0,.084),(.0205,.0185,.022))+.0),.004)
    def pa(p,n,k,r,g,u): v=u*[sd,1,1]; m=step(.003,.010,v[:,0]+.006*noise3(u*60))*step(.09,.07,u[:,1]+.022*noise3(u*28))*step(.015,.035,u[:,2])*(np.linalg.norm(u,axis=1)<.16); b=ramp(np.clip(.5+nz(p,50,seed)+.8*k.cav,0,1),'#2a080c','#7c2320','#c2ab7c'); e=np.linalg.norm((v-[.0325,0,.078])/[.022,.020,.03],axis=1)<1; r=mix(r,b,m); r=np.where((e&(m>.5))[:,None],mix('#3a0c10','#120406',.5+nz(p,40)),r); return r,np.where(m>.5,.85,g)
    return ex,pa
def twin_rope(c,sd):
    hp=c.h('hips'); fz=snug(c.sk,[[.03,hp[1]+.04,.8]],(0,0,-1),.012)[0]
    for i,x in enumerate((-.05,.0,.05)): hang(c,f'kelp{i}','hips',fz*[0,1,1]+A([x,-.012*(i%2),0]),.20+.07*(i%2),.022,6,k=2)
    c.mesh('kelpbelt',wrap(c,c.sk,-180,180,hp[1]+.03,hp[1]+.062,18,1,.010,None,r0=.36 if sd=='r' else .2),P_weed(4),bones=['hips'])
    R=c.h('hand_'+sd); f=unit(c.t('forearm_'+sd)-c.h('forearm_'+sd)); m=Mesh()
    for i in range(3): m+=ring(R-f*(.012+.017*i),f+A([.06*(-1)**i,0,.05]),.036,.0085,9,4)
    c.mesh('wristrope',m,P_rope(),rigid='forearm_'+sd); a=R-f*.02+A([0,-.036,.0]); c.bone('stub','forearm_'+sd,a,a-[0,.26,0],.02,spring=(.1,.1,1.),skin=False); q=tube('x',[a+[0,.01,0],a-[.006,.10,0],a-[-.004,.20,0]],[.0095,.009,.010],5)
    for i in range(5): t=i*1.26; q+=tube('x',[a-[-.004,.195,0],a+A([.02*math.cos(t),-.23,.02*math.sin(t)]),a+A([.026*math.cos(t),-.265,.026*math.sin(t)])],[.0045,.003,.001],3)
    c.mesh('stub',q,P_rope(),rigid='stub')
def ghoul_twins_a():
    """the long brother. Tied to the other at the wrist, one sack, one shirt between them"""
    ex,pa=halfface(-1,3); c,at=ghoul('ghoul_twins_a','Long Hob','a18',8,'Two brothers tied wrist to wrist and drowned in one sack. He wears the left half of the shirt.',bk=dict(H=1.93,sh=.158,hip=.085,neck=.145,torso=.56,arm=(.36,.35,.22),hunch=26,neckf=28,armdown=62,elbow=18,stance=3),hk=dict(gaunt=1.2,nose=.9,noseoff=True,lids=-.3,ear=1.5,jaw=.85,seed=4),hs=1.,hsq=(.9,1.14,1),bd=dict(w=.80,d=.80,ribs=1.15,arm=.72,leg=.72,neck=.62,musc=.3,spine=1.1,butt=.7),hand=dict(long=1.5,r=.80,claw=.040,curl=.3),pal=dict(base='#8b8f7c',dark='#4a5046',blotch='#6d5a4c',vein='#37455a',pale='#b4b498',low='#3c3242',ext='#1a141e'),seed=31,algae=.3,blood=.9,extra=ex,pex=pa,teeth=(14,.017,.0028),mass=52,eye=dict(iris='#d8d0a0',psize=.16,look=(.1,.1,1),glow=.2))
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); c.mesh('shirt',wrap(c,sk,-14,176,hy-.05,ch[1]+.14,13,8,.011,lambda u,v,q:(u>.10+.09*noise3(q*24))&(u<.92+.08*noise3(q*20+3))&(v>.16+.2*noise3(q*18+7))&(noise3(q*13+2)>-.55),r0=.17),SHIRT(1),bones=['hips','spine','chest'],p=3); c.mesh('sleeve',tube_on(c,'uparm_l',-.10,.80,.066,.050,10,5,2,.35),SHIRT(2),bones=['chest','uparm_l'],p=5); twin_rope(c,'l'); hair(c,at,.17,11,20,150,.011,7,.0)
    T=Mesh(); a=at((0,-.080,.055)); c.bone('tongue','jaw',a,a+[0,-.10,.075],.012,spring=(.3,.2,.7),skin=False); c.mesh('tongue',tube('x',spline([a,at((.004,-.078,.092)),at((.008,-.115,.104)),at((.012,-.165,.098))],8),[.014,.015,.016,.015,.014,.012,.009,.003],6,flat=.45),lambda p,n,k:(mix('#6a2a3c','#240c18',.4+nz(p,40)),.9),bones=['jaw','tongue'],p=4)
    st=dict(pose={'head':(-10,14,10),'hips@':(0,-.05,0),'jaw':(13,0,0)},arm_l=(40,10,20),arm_r=(2,8,10),sway=5,twitch=1.,stride=.80,step=1.25,waddle=4,swing=18,bob=.03,lean=10)
    ghoul_clips(c,st,1,'quad',dk=dict(arms=((-60,40,30),(-20,60,10)),head=(0,38,0),T=1.4),rk=dict(s='r',up=150,tw=38,w=.38,T=.9,step_=.45,low=.12),lk=dict(far=.75,w=.42,hop=.10),ck=dict(T=.7,reach=.21),runst=dict(T=.5,stride=1.15))
    def tug(P,t,u):
        k=ease(t/.3)*(1-ease((t-2.0)/.4)); j=max(0,wave(t*1.45))**3; stand(P,st); P.move('hips',-.05*j*k,-.02*k,-.03*j*k); P.rot('spine',-4*k,34*k-16*j*k,-10*j*k); P.rot('head',6*k,38*k,26*k-40*j*k); P.rot('uparm_l',-44*k+30*j*k,0,34*k); P.rot('forearm_l',-20*k-54*j*k); P.rot('uparm_r',-52*k+26*j*k,34*k,16*k); P.rot('forearm_r',-50*k-30*j*k); P.rot('jaw',(8+20*j)*k); P.foot('leg_l',.06*k,0,.08*k); P.foot('leg_r',0,0,-.08*k)
    clip(c,'sig_tug',2.4,tug,events={'voice':.4}); return c
def ghoul_twins_b():
    """the fat brother: the river filled him, then the eels moved in"""
    ex,pa=halfface(1,5); bk=dict(H=1.60,sh=.205,hip=.115,neck=.045,torso=.52,arm=(.27,.24,.17),hunch=12,neckf=14,armdown=44,elbow=22,stance=9,toeout=26,r=1.25,ra=1.2,rl=1.2); t=Creature('t','t','t'); t.biped(**bk); B=t.pt('spine',(-.035,.035,.225))
    def ex2(p,d,u): d=ex(p,d,u); return d
    c,at=ghoul('ghoul_twins_b','Round Hob','a18',9,'The other brother and the right half of the shirt. The river filled him up, then the eels moved in.',bk=bk,hk=dict(gaunt=.0,nose=.9,noseoff=True,lids=.35,ear=1.3,jaw=1.25,seed=4,w=1.12),hs=1.06,hsq=(1.12,.98,1.02),bd=dict(w=1.28,d=1.35,belly=.135,arm=1.32,leg=1.30,neck=1.5,musc=.1,butt=1.3,bust=.02),hand=dict(r=1.25,claw=.022,long=.95,curl=.35),foot=dict(s=1.05),pal=dict(base='#93a08c',dark='#5d6d5c',blotch='#7d6a86',vein='#3f5a70',pale='#c0c8a8',low='#51465a',ext='#2c2030'),w=[(B,(.034,.085,.055)),(t.pt('chest',(.10,.03,.15)),(.020,.030,.03))],seed=47,algae=.35,blood=.5,extra=ex2,pex=pa,teeth=(13,.012,.0034),mass=104,eye=dict(iris='#b8c4a0',psize=.14))
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); c.mesh('shirt',wrap(c,sk,-176,2,hy+.10,ch[1]+.13,12,7,.013,lambda u,v,q:(u<.86+.12*noise3(q*24))&(u>.06+.08*noise3(q*20+3))&(v>.12+.25*noise3(q*16+7))&(noise3(q*13+2)>-.55),r0=.30),SHIRT(1),bones=['hips','spine','chest'],p=3); c.mesh('sleeve',tube_on(c,'uparm_r',-.05,.70,.085,.068,11,4,5,.35),SHIRT(2),bones=['chest','uparm_r'],p=5); twin_rope(c,'r'); hair(c,at,.10,10,-150,-20,.012,8)
    eel=lambda s:lambda p,n,k:(mix(mix('#2c3420','#0e120c',.5+nz(p,20,s)),'#a39a5c',step(.1,.8,-n[:,1])*.8),.95)
    for i,(d,L) in enumerate((((-.10,-.30,.22),.30),((.14,-.26,.16),.24),((-.02,-.14,.30),.17))):
        a=B+A([.010*(i-1),.030*(1-i),-.045]); d=unit(d); e=a+A([0,0,.06])+d*L; c.bone(f'eel{i}','spine',a+A([0,0,.05]),e,.02,spring=(.35,.1,.5),skin=False); s=unit(np.cross(d,[0,0,1])); Q=spline([a,a+A([0,0,.055]),a+[0,0,.06]+d*L*.35+s*.035,a+[0,0,.06]+d*L*.7-s*.030,e],11); m=tube('x',Q,[.013,.016,.018,.018,.0175,.017,.016,.0155,.017,.014,.006],6)
        for x in (1,-1): m+=sphere('x',.0042,5,3).move(*(Q[-3]+s*x*.013+A([0,.004,0])))
        c.mesh(f'eel{i}',m,eel(i),bones=['spine',f'eel{i}'],p=4)
    st=dict(pose={'head':(4,-12,-8),'hips@':(0,-.03,0)},arm=(8,26,18),sway=6,twitch=.3,breath=2.6,stride=.44,step=1.15,waddle=13,swing=14,bob=.02,lean=0,runstep=.6,runlean=8)
    ghoul_clips(c,st,0,'low',dk=dict(arms=((0,70,10),(0,80,20)),head=(0,-30,0),T=2.2),rk=dict(s='l',up=110,tw=46,w=.50,T=1.15,step_=.26,low=.05),lk=dict(far=.42,w=.5,T=1.4,jaw=52),ck=dict(T=1.3,reach=.13,low=.19,roll=14))
    def retch(P,t,u):
        k=ease(t/.35)*(1-ease((t-2.2)/.4)); j=max(0,wave((t-.3)*1.5))**2; g=ease((t-1.35)/.12)*(1-ease((t-2.1)/.3)); stand(P,st); P.move('hips',0,-.06*k,-.06*g); P.rot('spine',(10-26*j*(1-g)+34*g)*k,0,6*wave(t*2)*k); P.rot('head',(-6+24*j*(1-g)-30*g)*k); P.rot('jaw',(12*j+46*g)*k)
        for s,m in (('l',1),('r',-1)): P.rot('uparm_'+s,-38*k,0,-m*30*k); P.rot('forearm_'+s,-74*k)
        P.foot('leg_l',.05*k); P.foot('leg_r',-.05*k)
    clip(c,'sig_retch',2.6,retch,events={'voice':.3,'hit':1.45}); return c
def leather(s=0,a='#6b4a2e',b='#20120a',bl=.8): return lambda p,n,k:(mix(mix(c_leather(p,n,a,b,s),'#3a0a08',step(.0,.25,nz(p,6,s+1))*bl),'#4a5426',step(.18,.4,nz(p,9,s+5))*.5),.45+.3*step(.0,.25,nz(p,6,s+1)))
def ghoul_butcher():
    """his apprentice put the cleaver there. It will not come out"""
    c,at=ghoul('ghoul_butcher','The Butcher','a18',12,'His apprentice put the cleaver in his skull. He tugs at it all day; it will not come out.',weapon='meat hook',bk=dict(H=1.88,head=.21,sh=.265,hip=.120,neck=.035,torso=.62,arm=(.34,.29,.20),hunch=22,neckf=24,armdown=46,elbow=26,stance=8,toeout=20,r=1.3,ra=1.35,rl=1.25),hk=dict(gaunt=.0,noseoff=True,lids=.45,jaw=1.45,brow=1.5,ear=.9,age=1.,w=1.15,seed=2),hs=1.10,hsq=(1.08,.95,1.05),hz=.03,bd=dict(w=1.34,d=1.55,belly=.12,arm=1.62,leg=1.38,neck=1.9,musc=.7,hump=.03,butt=1.2,bust=.03,shoulders=1.1),hand=dict(r=1.45,claw=.020,long=1.,curl=.45),hr=dict(curl=.97),foot=dict(s=1.12),
        pal=dict(base='#97905e',dark='#565a36',blotch='#8a5a50',vein='#5c3a4a',pale='#bdb27e',low='#54324a',ext='#2c1a1a'),w=[((.012,1.835,.10),(.014,.085,.12))],seed=61,algae=.22,blood=1.,teeth=(11,.013,.0040),mass=150,tris=4600,eye=dict(iris='#c8b060',psize=.18,look=(-.12,.05,1)),res=.0105)
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); ap=leather(2); c.mesh('apron',panel(sk,-.235,.235,.50,ch[1]+.12,13,13,.014,.125,lambda u,v,q:(v>.10+.14*noise3(q*[26,0,0]+5))&(noise3(q*11+9)>-.52)&~((v>.72)&(np.abs(u-.5)>.32+.4*(1-v))),taper=-.05),ap,bones=['chest','spine','hips','thigh_l','thigh_r'],p=3); y=hy+.10
    c.mesh('strings',wrap(c,sk,92,268,y,y+.035,14,1,.012,None,r0=.36,thick=.006)+ribbon([ch+[.12,.13,.21],ch+[.105,.25,.10],ch+[.03,.27,-.06],ch+[-.03,.27,-.06],ch+[-.105,.25,.10],ch+[-.12,.13,.21]],.013,(0,1,.3),12,wav=0),ap,bones=['chest','spine','hips'],p=5)
    o=at((.010,.125,.055)); Y=unit(A([.10,1.,.10])); X=unit(A([0,-.12,1.])); C=plate(o,X,Y,[(-.13,-.062),(.055,-.070),(.062,.045),(-.13,.040)],.007); c.mesh('cleaver',C,P_met('#8d9190','#5a2a14',.45,4),rigid='head'); H_=o+X*-.13+Y*.018; c.mesh('cleaver_grip',tube('x',[H_+X*.01,H_-X*.04+Y*.006,H_-X*.13+Y*.002,H_-X*.155],[.012,.0165,.0175,.013],7),lambda p,n,k:(c_wood(p,n,'#7a4c2a','#2a140a',X),.35),rigid='head')
    o,ax,f=c.grip('r'); B=c.frame('hand_r')[1]; c.mesh('hook_grip',tube('x',[o-ax*.075,o,o+ax*.075],[.019,.0215,.019],8),lambda p,n,k:(c_wood(p,n,'#6a4426','#23120a',ax),.35),rigid='hand_r'); q=lambda a,b,d=0:o+f*a+ax*b; c.mesh('hook',tube('x',[q(*v) for v in spline([(.0,0),(.07,0),(.16,.01),(.26,.045),(.285,.12),(.225,.165),(.165,.135)],16)],np.interp(np.linspace(0,1,16),[0,.75,1],[.0105,.0085,.0012]),7),P_met('#8a8a84','#6a3014',.4,2),rigid='hand_r')
    M=Mesh(); L=c.h('uparm_l')+A([.02,.075,.03]); M+=tube('x',[L+v for v in ([.0,.05,-.075],[0,.085,-.03],[0,.055,.035],[0,.005,.075],[0,-.05,.085],[0,-.075,.055],[0,-.05,.03])],[.0075]*5+[.005,.001],6); c.mesh('shoulderhook',M,P_met('#7a7a72','#6a3014',.5,3),rigid='chest')
    E=[hy+.02]; s=Mesh(); a0=A([-.14,hy+.105,.20]); 
    for i in range(4): a=snug(sk,[[-.17+.05*i,hy+.075,.8]],(0,0,-1),.035)[0]; s+=tube('x',[a+[0,.03,-.01],a,a-[.004,.055,-.008],a-[-.004,.10,.0]],[.007,.017,.019,.006],6)        # a string of sausages, they are fingers
    c.mesh('fingers',s,lambda p,n,k:(mix('#a88470','#4a2a34',.4+nz(p,22)),.6),bones=['hips','spine'],p=3)
    st=dict(pose={'head':(-4,0,-5),'hips@':(0,-.04,0)},arm_l=(6,26,24),arm_r=(12,24,30),sway=4,breath=2.4,twitch=.2,stride=.60,step=1.3,waddle=11,swing=16,bob=.035,lean=5,runlean=16)
    ghoul_clips(c,st,0,'low',dk=dict(arms=((0,72,10),(0,60,16)),head=(0,-22,0),T=2.2),rk=dict(s='r',up=165,tw=36,w=.56,T=1.35,step_=.38,low=.07),lk=dict(far=.45,w=.5,T=1.45,hop=0),ck=dict(T=1.5,reach=.14,low=.20,roll=12))
    g=H_-X*.10
    def tugc(P,t,u):
        k=ease(t/.5)*(1-ease((t-2.5)/.4)); j=max(0,wave(t*1.6))**2*k; stand(P,st); P.move('hips',0,-.05*k-.02*j,0); P.rot('spine',(10-6*j)*k,-10*k,10*j); P.rot('head',(10-22*j)*k,14*k,(8+10*j)*k); P.rot('jaw',(10+22*j)*k); W=P.point('head',g); h0=P.world('hand_l')[1]; P.ik('arm_l',lerp(h0,W+A([.07,-.055,.0]),k),pole=(1,.35,-.25),end=(0,0,96*k)); P.rot('uparm_r',-12*k,0,-22*k); P.foot('leg_l',.05*k); P.foot('leg_r',-.05*k)
    clip(c,'sig_cleaver',2.9,tugc,events={'voice':.7}); return c
def ghoul_monk():
    """vow of silence, sewn shut. A millstone for a rosary"""
    c,at=ghoul('ghoul_monk','Brother Hush','a18',12,'He broke his vow. They sewed his lips, hung a millstone on him and gave him to the river.',weapon='millstone, fists',bk=dict(H=1.76,sh=.182,hip=.095,neck=.08,torso=.53,arm=(.30,.28,.19),hunch=30,neckf=30,armdown=58,elbow=30,stance=5),hk=dict(gaunt=1.05,nose=1.1,lids=.0,ear=1.25,sad=1.2,age=1.,brow=1.2,mouth=.5),hs=1.06,hsq=(.98,1.05,1.),bd=dict(w=1.,d=.95,belly=.03,ribs=.9,arm=.95,leg=.95,neck=.9,musc=.5,spine=.9),hand=dict(claw=.022,long=1.15,r=.95),pal=dict(base='#c3b896',dark='#8b8468',blotch='#6e6e48',vein='#7a5a5c',pale='#ddd4b2',low='#6a4a56',ext='#2a2018'),w=[],seed=73,algae=.30,blood=.45,teeth=(12,.013,.0030),tear=.85,eyes='',mass=95,
        extra=lambda p,d,u:smax(d,-(ell(sym(u),(.0315,.001,.080),(.0185,.0165,.030))*1.0),.005),pex=lambda p,n,k,r,g,u:(mix(mix(r,'#0c0508',step(1.15,.95,np.linalg.norm((sym(u)-[.0315,.001,.072])/[.0195,.0175,.034],axis=1))),'#5a1a10',step(.004,.0015,np.minimum(np.abs(np.hypot(u[:,0],u[:,1]-.072)-.014),np.where(np.hypot(u[:,0],u[:,1]-.072)<.024,np.minimum(np.abs(u[:,0]),np.abs(u[:,1]-.072)),1)))*(u[:,2]>.03)*.9),g))
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); hz=c.h('hips')[2]
    for s,m in (('l',1),('r',-1)): c.mesh('spark_'+s,sphere('x',.0058,6,4).move(*(at((m*.0315,-.004,.056))-[0,.0058,0])),lambda p,n,k:(np.tile(col('#d8ffb0'),(len(p),1)),.9,np.ones(len(p))),rigid='eye_'+s,shade=0)
    S=Mesh(); r=np.random.default_rng(1)
    for i in range(8): x=-.036+.0103*i; z=.0965-13*x*x; q=.004*r.normal(); S+=tube('x',[at((x,-.0555,z)),at((x+q*.5,-.070,z+.0045)),at((x+q,-.0865,z-.001))],.0022,4) if i not in(3,6) else tube('x',[at((x,-.0555,z)),at((x+q,-.066,z+.006)),at((x+q*2,-.094,z+.007))],[.0022,.002,.001],4)
    c.mesh('stitches',S,lambda p,n,k:(mix('#241a10','#5a4526',.4+nz(p,50)),.3),bones=['head','jaw'],p=2,jaw=False)
    hb=lambda s:lambda p,n,k:(c_cloth(p,n,'#5e4a34','#2a2016',s,1.2,'#39411c','#8a7452'),.3); hair(c,at,.05,16,-150,150,.010,3)
    # what is left of the habit: cowl, scapular, skirt
    kb=c.t('chest'); cf=lambda u,v:np.stack([(.105+.125*(1-v))*np.sin(u*6.2832),kb[1]-.115+.17*v+.035*np.cos(u*6.2832)*(v-.6)-.03*(1-v)*np.cos(u*6.2832),kb[2]+.012+(.105+.085*(1-v))*np.cos(u*6.2832)-.055*(np.cos(u*6.2832)<0)*v],1); c.mesh('cowl',shell('x',cf,20,5,lambda u,v,q:(v>.28*(noise3(np.stack([np.sin(u*6.28)*3,np.cos(u*6.28)*3,u*0],1))+.75))|(v>.6),.009),hb(1),bones=['chest','neck','uparm_l','uparm_r'],p=3)
    c.mesh('scapular',panel(sk,-.105,.105,.42,ch[1]+.10,8,10,.012,.075,lambda u,v,q:(v>.10+.18*noise3(q*[30,0,0]))&(noise3(q*14)>-.5))+panel(sk,-.10,.10,.46,ch[1]+.14,7,9,.012,None,lambda u,v,q:(v>.14+.22*noise3(q*[26,0,0]+3))&(noise3(q*13+4)>-.5),back=True),hb(2),bones=['chest','spine','hips','thigh_l','thigh_r'],p=3); c.mesh('skirt',skirt(c,.142,.112,.19,.165,hy+.055,.52,18,5,5,.5,.022),hb(3),bones=['hips','thigh_l','thigh_r'],p=2.5); c.mesh('belt',ring((0,hy+.055,hz),(0,1,0),.124,.0105,16,5,.004,1.24),P_rope('#b09a68'),bones=['hips'])
    a=A([-.07,hy+.05,hz+.115]); c.bone('cord','hips',a,a-[0,.36,0],.02,spring=(.1,.1,1.),skin=False); m=tube('x',[a,a-[0,.16,-.01],a-[.005,.36,0]],.0085,5)
    for y in (.12,.21,.30): m+=sphere('x',.015,6,4).move(*(a-[.002,y+.015,-.008]))
    c.mesh('cord',m,P_rope('#b09a68'),rigid='cord')
    q=ch+A([0,-.055,.245]); T=ch+A([0,.21,.045]); c.bone('stone','chest',T,q,.03,spring=(.75,.25,.8),skin=False); R=lathe('x',[(.040,-.036),(.150,-.036),(.162,-.026),(.162,.026),(.150,.036),(.040,.036),(.040,-.036)],18,cap=False).jitter(.008,9,2).rot(90).rot(-14).move(*q); c.mesh('millstone',R,lambda p,n,k:(mix(mix('#8d8a80','#4a4a44',.4+.8*nz(p,14)+.35*step(.7,1.,np.sin(np.arctan2(p[:,0],p[:,1]-q[1])*14))),'#46541f',step(.0,.35,nz(p,7,2))*.85),.3),rigid='stone',bump=lambda p:.003*nz(p,60))
    top=q+A([0,.055,.0]); c.mesh('stonerope',sum((tube('x',spline([top+[0,-.02,-.045],top+[m*.02,.03,-.02],ch+[m*.085,.165,.13],ch+[m*.105,.24,.02],ch+[m*.05,.235,-.085],ch+[0,.225,-.10]],12),.0125,5) for m in (1,-1)),Mesh())+tube('x',[q+[0,.03,.05],top+[0,.0,.045],top+[0,.02,0],top+[0,0,-.045],q+[0,.03,-.05]],.0125,5),P_rope(),bones=['chest','stone'],p=4)
    st=dict(pose={'head':(10,0,0),'hips@':(0,-.03,0),'jaw':(0,0,0)},arm=(26,2,96),sway=3,breath=1.2,twitch=.25,stride=.44,step=1.35,waddle=4,swing=4,lean=6,lift=.04)
    ghoul_clips(c,st,1,'reach',dk=dict(arms=((-10,86,4),(-10,86,4)),head=(-10,0,0),T=2.),rk=dict(s='r'),lk=dict(far=.42,w=.46,jaw=30),ck=dict(T=1.4,low=.20))
    def ham(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.55,{'hips@':(0,.0,-.07),'spine':(-22,0,0),'head':(-18,0,0),'uparm_l':(-150,0,-10),'uparm_r':(-150,0,10),'forearm_l':(34,0,0),'forearm_r':(34,0,0),'leg_l>':(0,.05,.05),'leg_r>':(0,0,-.05)}),(.72,{'hips@':(0,-.16,.20),'spine':(44,0,0),'head':(-28,0,0),'uparm_l':(-30,0,-12),'uparm_r':(-30,0,12),'forearm_l':(70,0,0),'forearm_r':(70,0,0),'jaw':(26,0,0),'leg_l>':(0,0,.36),'leg_r>':(0,0,-.05,20)},'snap'),(.95,{'hips@':(0,-.18,.19),'spine':(48,0,0),'head':(-26,0,0),'uparm_l':(-24,0,-12),'uparm_r':(-24,0,12),'forearm_l':(74,0,0),'forearm_r':(74,0,0),'jaw':(12,0,0),'leg_l>':(0,0,.36),'leg_r>':(0,0,-.05,20)}),(1.4,F0)])
    clip(c,'atk1',1.4,ham,events={'hit':.68})
    def pray(P,t,u):
        k=ease(t/.7)*(1-ease((t-3.)/.5)); b=max(0,wave((t-.7)*1.25))**3*k; z=dict(st); stand(P,z); hy=c.h('hips')[1]; P.move('hips',0,-(hy-.33)*k,-.05*k); P.rot('spine',(16+10*b)*k); P.rot('head',(16+8*wave(t*2.5)-46*ease((t-2.5)/.12))*k,0,0); P.rot('jaw',26*k*ease((t-2.5)/.12)); P.rot('uparm_l',-14*k,0,-14*k); P.rot('uparm_r',(-14-20*b)*k,0,14*k); P.rot('forearm_l',-20*k); P.rot('forearm_r',-20*k+22*b)
        for s,m in (('l',1),('r',-1)): an=c.h('foot_'+s); P.ik('leg_'+s,lerp(an,(m*.13,.06,-.36),k),pole=(m*.15,-.6*k,1),end=(72*k,0,0))
    clip(c,'sig_pray',3.5,pray,events={'voice':2.5}); return c
def ghoul_drowned_knight():
    """fell off the ferry in full plate. The river people opened him like a tin"""
    bk=dict(H=1.90,sh=.215,hip=.100,neck=.085,torso=.56,arm=(.33,.29,.19),hunch=14,neckf=16,armdown=52,elbow=20,stance=6,r=1.1); t=Creature('t','t','t'); t.biped(**bk); W=t.pt('chest',(.055,-.01,.13))
    def sw(p,d,u): return d
    c,at=ghoul('ghoul_drowned_knight','Sir Ossian Sunk','a18',13,'Went overboard in full plate. Mussels in the helm, a crayfish in the spear hole.',weapon='broken sword',bk=bk,hk=dict(gaunt=.3,nose=.9,lids=.1,jaw=1.1,ear=0.,brow=1.),hs=1.06,bd=dict(w=1.14,d=1.12,belly=.02,ribs=.3,arm=1.12,leg=1.08,neck=1.1,musc=.8),hand=dict(r=1.05,claw=.028),hr=dict(curl=.97),pal=dict(base='#8fa3a6',dark='#4c6066',blotch='#6a6484',vein='#1c2434',pale='#c3d0c8',low='#3c3a5c',ext='#161a28'),w=[(W-A([0,0,.03]),(.034,.030,.07))],seed=83,algae=.35,blood=.4,teeth=(13,.014,.0032),mass=115,tris=4000,eye=dict(iris='#e0e8e0',psize=.12,glow=.25))
    sk=c.sk; O,q=c.hs; hy=c.h('hips')[1]; ch=c.h('chest'); st_=P_met('#7f8a8c','#7a3c16',.62,3); hd=lambda v:O+A(v,float)*q
    def helm(p):                                                       # a sallet bashed in on its right side, face hole torn open
        def f(p):
            u=(p-O)/q; d=ell(u,(0,.030,-.012),(.104,.116,.130)); d=smin(d,ell(u,(0,-.045,-.055),(.092,.085,.095)),.03); d=smin(d,np.maximum(np.abs(u[:,0])-.003,ell(u,(0,.03,-.012),(.10,.130,.142))),.006); d=smax(d,-sd_sphere(u,(-.135,.125,.045),.072),.012); d=np.abs(d+.004)-.004
            hole=smax(np.abs(u[:,0]-.006)-(.066+.016*noise3(u*30)),np.maximum(-(u[:,2]-.028),u[:,1]-.026-.012*noise3(u*45)),.012); d=smax(d,-hole,.003); d=smax(d,-(u[:,1]+.098-.25*np.minimum(0,u[:,2]+.05)+.012*noise3(u*30)),.003); vs=np.maximum(np.abs(u[:,1]-.036-.0*u[:,0])-.0065,np.maximum(np.abs(np.abs(u[:,0])-.045)-.032,-u[:,2]+.04)); return d*1.0
        return local(p,O,.26,f)
    c.part('helm',helm,hd((-.15,-.17,-.20)),hd((.15,.20,.20)),.0058,760,st_,rigid='head',flesh=False,dens=1.2)
    def cuir(p):
        def f(p):
            a=c.loc(p,'chest'); d=ell(a,(0,.045,.004),(.226,.235,.172)); d=smin(d,np.maximum(np.abs(a[:,0])-.012,ell(a,(0,.03,.012),(.20,.22,.186))),.03); d=np.abs(d+.005)-.0055; d=smax(d,-(np.abs(a[:,1]-.035)-.148-.012*noise3(p*18)),-0+.004) if 0 else smax(d,np.abs(a[:,1]-.030)-.160-.010*noise3(p*16),.004); q=sym(a); d=smax(d,-ell(q,(.235,.12,0),(.085,.12,.12)),.004); d=smax(d,-ell(a,(0,.225,.03),(.10,.07,.16)),.004)
            d=smax(d,-(np.linalg.norm((p-W)*[1,1,.35],axis=1)-.030-.012*noise3(p*50)),.003); return smax(d,-ell(a,(-.17,-.10,.09),(.09,.075,.13)),.004)
        return local(p,c.at('chest',.4),.40,f)
    c.part('cuirass',cuir,(-.30,ch[1]-.18,-.26),(.30,ch[1]+.28,.32),.0078,1000,lambda p,n,k:(mix(mix(st_(p,n,k)[0],'#161210',step(.050,.030,np.linalg.norm((p-W)*[1,1,.3],axis=1))*.8),'#3a1410',step(.03,.0,np.abs(p[:,0]-W[0]))*(p[:,1]<W[1])*step(.0,.3,n[:,2])*.7),.5),bones=['chest'],flesh=False)
    s=c.h('uparm_l'); pl=lambda p:local(p,s,.2,lambda p:np.min([np.maximum(np.abs(ell(p,s+A([.012+.030*i,.008-.045*i,0]),(.098-.007*i,.092,.100-.006*i)))-.005,-(p[:,1]-s[1]+.030+.050*i+.0*p[:,0])) for i in range(3)],0)); c.part('pauldron',pl,s-.16,s+.18,.0075,420,st_,bones=['uparm_l','chest'],p=5,flesh=False)
    ml=lambda p,n,k:(mix(c_metal(p,n,'#5c5e5c','#6a3214',.55,6)*(1+.45*np.sin(p[:,0]*420)*np.sin(p[:,1]*420))[:,None],'#3a461c',step(.1,.4,nz(p,7))*.7),.4); c.mesh('mail',skirt(c,.160,.130,.195,.170,hy+.13,.62,20,7,12,.5,.016),ml,bones=['hips','spine','thigh_l','thigh_r'],p=2.5); c.mesh('greave',tube_on(c,'shin_r',.05,.88,.068,.050,9,4,1,.0,.007),st_,rigid='shin_r')
    B=Mesh(); r=np.random.default_rng(9)
    for i in range(20):                                                 # mussels and barnacles
        t=1.9+2.6*r.random(); y=.0+.11*r.random(); v=A([math.sin(t),.0,math.cos(t)]) if i<8 else None
        if i<8: o=hd((.104*v[0],y,-.012+.128*v[2])); N=v
        else: w0=A([-.13+.30*r.random(),ch[1]-.10+.17*r.random(),.6]); o=snug(cuir,[w0],(0,0,-1),.0)[0]; N=A([0,0,1.])
        if np.linalg.norm(o-W)<.06: continue
        X=unit(np.cross(N,[r.normal(),1,r.normal()])); B+=(lathe('x',[(.013,0),(.009,.011),(.004,.012),(.003,.004)],6,cap=False) if i%3 else sphere('x',.012,6,4).scale(.75,1.7,.6)).map(lambda v,X=X,N=N,o=o:v@np.stack([X,N,np.cross(X,N)],1).T+o)
        c.B('head' if i<8 else 'chest'); c.mesh(f'shell{i}',B,(lambda p,n,k:(mix('#c9c4ac','#5e5a48',.4+nz(p,50)),.4)) if i%3 else (lambda p,n,k:(mix('#1c2436','#4a5878',.4+nz(p,60)),.85)),rigid='head' if i<8 else 'chest'); B=Mesh()
    K=Mesh(); o=W+A([0,-.004,.0])                                     # the crayfish that lives in the hole
    K+=tube('x',[o-[0,0,.04],o,o+[0,.004,.03],o+[0,.0,.05]],[.014,.019,.016,.005],7)
    for m in (1,-1): K+=tube('x',[o+[m*.012,0,.02],o+[m*.040,.012,.035],o+[m*.042,-.012,.062]],[.0045,.006,.007],5)+tube('x',[o+[m*.042,-.010,.058],o+[m*.050,-.030,.078],o+[m*.043,-.050,.082]],[.010,.0085,.001],5)+tube('x',[o+[m*.040,-.010,.060],o+[m*.032,-.030,.075],o+[m*.037,-.046,.080]],[.006,.005,.001],4)+tube('x',[o+[m*.006,.008,.045],o+[m*.045,.05,.07],o+[m*.07,.03,.10]],[.0018,.0013,.0008],3)
    c.mesh('crayfish',K,lambda p,n,k:(mix('#9a3c1c','#3a1a14',.4+nz(p,50)),.8),rigid='chest'); hang(c,'plume','head',hd((0,.135,-.09)),.52,.020,8,k=3,nrm=(0,.3,-1),d=(0,-1,-.25)); hang(c,'weedarm','chest',s+[-.04,.07,.10],.40,.014)
    o,ax,f=c.grip('r'); N=unit(np.cross(ax,f)); c.mesh('swordgrip',tube('x',[o-ax*.10,o-ax*.03,o+ax*.07],[.014,.0165,.0145],7),lambda p,n,k:(c_leather(p,n,'#3c2a1c','#120a06'),.3),rigid='hand_r'); c.mesh('sword',sphere('x',.024,8,5).move(*(o-ax*.125-[0,.024,0]))+tube('x',[o+ax*.075-f*.115,o+ax*.080,o+ax*.075+f*.115],[.012,.010,.012],6)+blade(o+ax*.08,ax,f,[(0,.030,.030),(.12,.029,.029),(.30,.027,.027),(.385,.026,.020),(.41,.022,.002),(.47,.016,-.008)],.006),st_,rigid='hand_r')
    st=dict(pose={'head':(-4,0,6),'hips@':(0,-.03,0)},arm_l=(10,20,26),arm_r=(16,14,34),sway=3,twitch=.2,breath=1.,stride=.66,step=1.4,waddle=6,swing=14,bob=.03,lean=3,limp=.3)
    ghoul_clips(c,st,0,'low',dk=dict(arms=((0,60,8),(0,34,30)),head=(0,28,0),T=2.),rk=dict(s='r',up=155,tw=42,w=.55,T=1.3,step_=.44),lk=dict(far=.5),ck=dict(T=1.5,low=.18))
    def drain(P,t,u):
        k=ease(t/.5)*(1-ease((t-2.4)/.5)); g=ease((t-1.5)/.12); j=wave(t*4)*k*(1-g); stand(P,st); P.move('hips',0,-.08*k*(1-g),-.05*k*(1-g)); P.rot('spine',(44*(1-g)-10*g)*k); P.rot('head',(36*(1-g)-10*g)*k,16*j,26*(1-g)*k+10*j); P.rot('jaw',(30*(1-g)+16*g)*k); W_=P.point('head',hd((.11,.03,0))); P.ik('arm_l',lerp(P.world('hand_l')[1],W_+A([.09,-.06,.0]),k*(1-g)),pole=(1,.2,-.2),end=(0,0,70*k*(1-g))); b=g*max(0,wave((t-1.5)*2.2))*k; P.rot('uparm_r',-34*g*k-10*b,0,30*g*k); P.rot('forearm_r',-60*g*k-18*b); P.foot('leg_l',.05*k,0,.05*k); P.foot('leg_r',-.03*k,0,-.06*k)
    clip(c,'sig_drain',2.9,drain,events={'voice':1.7}); return c
# ============================================================ a19: the crawling man
def nolegs(c):
    for b in ('thigh_l','thigh_r','shin_l','shin_r','foot_l','foot_r'): c.B(b)['skin']=False
def demi_ghoul():
    """yesterday he had a name, a horse and legs"""
    ch0=Creature('t','t','t'); bk=dict(H=1.78,sh=.190,hip=.09,torso=.54,arm=(.30,.27,.18),hunch=8,neckf=10,armdown=36,elbow=16); ch0.biped(**bk); hy=ch0.h('hips')[1]; W=ch0.pt('chest',(.05,.0,.10))
    human=lambda p,s=1.: step(.02,-.03,p[:,0]+.035*noise3(p*9)+.02*noise3(p*31))
    def pex(p,n,k,r,g,u):
        h=human(p); w=c_skin(p,n,'#c08f76','#8a5a48','#9a5a50','#8a7a7a',5); stub=(np.linalg.norm(u,axis=1)<.16)*step(-.045,-.065,u[:,1])*step(-.01,.03,u[:,2]); w=mix(w,'#4a3426',stub*.55*(.7+.6*nz(p,200))); hand=step(.62,.70,np.abs(p[:,0])); r=mix(r,w,h*(1-.35*hand)); m=step(hy+.045,hy+.0,p[:,1]+.02*noise3(p*40))*(np.abs(p[:,0])<.24); r=mix(r,ramp(np.clip(nz(p,40)+.5,0,1),'#2a060a','#8a1a1c','#c25a4a'),m); return r,np.maximum(np.where(h>.5,.3,g),.9*m)
    def ex(p,d,u): i=np.abs(p[:,0])<.27; e=hy-.015+.030*noise3(p*17)+.018*noise3(p*43); return np.where(i,smax(d,(e-p[:,1]),.012),d)
    _nl=Creature.biped
    def bp(self,**k): _nl(self,**k); nolegs(self)
    Creature.biped=bp
    try: c,at=ghoul('demi_ghoul','Half of Wendell','a19',5,'An adventurer, fresh. The ghouls ate his legs; the rest of him is turning. The right half still wants help.',bk=bk,hk=dict(gaunt=.55,nose=1.05,lids=.15,age=.35,mouth=.6,ear=.8),hs=1.0,bd=dict(w=1.02,ribs=.3,arm=.98,musc=.7),hand=dict(claw=.0,long=1.,r=1.),hl=dict(claw=.038,long=1.40,r=.86,curl=.3),hr=dict(curl=.30),pal=dict(base='#8a9a78',dark='#48583e',blotch='#6a4a5a',vein='#39405a',pale='#aab38e',low='#43384a',ext='#1a1a20'),seed=91,algae=.0,blood=.8,teeth=(13,.012,.0030),tear=.9,mass=42,tris=3300,extra=ex,pex=pex,eye=dict(psize=.14))
    finally: Creature.biped=_nl
    c.parts=[q for q in c.parts if q['name']!='eye_r']; c.eye('r',.0185,iris='#3f78a8',white='#dcd2c0',psize=.36,isize=.60,veins=1.2,glow=.05); c.cuts=[q for q in c.cuts if q['name'][:3] not in('leg','shi')]; c.limbs.pop('leg_l'); c.limbs.pop('leg_r'); sk=c.sk; ch=c.h('chest')
    hair(c,at,.10,17,-170,170,.013,3,.018,P_hair('#6a4426','#2a180c')); st_=P_met('#a4aab0','#7a3c1a',.22,4); cl=lambda s:lambda p,n,k:(mix(c_cloth(p,n,'#a83a24','#4a120c',s),'#1c0808',step(.05,.35,nz(p,8,s))*.7),.25)
    def cuir(p):
        def f(p):
            a=c.loc(p,'chest'); d=ell(a,(0,.045,.002),(.196,.225,.150)); d=smin(d,np.maximum(np.abs(a[:,0])-.010,ell(a,(0,.03,.010),(.18,.21,.164))),.03); d=np.abs(d+.005)-.0052; q=sym(a); d=smax(d,-ell(q,(.215,.12,0),(.080,.12,.11)),.004); d=smax(d,-ell(a,(0,.215,.03),(.095,.07,.15)),.004); d=smax(d,a[:,1]-.21,.004); d=smax(d,-(a[:,1]+.135+.03*noise3(p*20)),.004)
            for i in range(4): x=-.075+.042*i; d=smax(d,-(cap(a,A([x+.035,.135-.01*i,.16]),A([x-.045,-.125-.01*i,.13]),.0065,.0085)+.003*noise3(p*60)),.005)      # four claws went through it like through butter
            return d
        return local(p,c.at('chest',.4),.36,f)
    gash=lambda p:np.min([cap(c.loc(p,'chest'),A([-.040+.042*i,.135-.01*i,.16]),A([-.120+.042*i,-.125-.01*i,.13]),.010,.013) for i in range(4)],0)
    c.part('cuirass',cuir,(-.26,ch[1]-.18,-.24),(.26,ch[1]+.28,.28),.0068,1150,lambda p,n,k:(mix(mix(st_(p,n,k)[0],'#c8a040',step(.012,.006,np.abs(c.loc(p,'chest')[:,1]-.185))),'#4a0a0a',step(.022,.0,gash(p)+.012*nz(p,30))*.85),.7),bones=['chest'],flesh=False)
    s=c.h('uparm_r'); pl=lambda p:local(p,s,.2,lambda p:np.min([np.maximum(np.abs(ell(p,s+A([-.010-.028*i,.010-.040*i,0]),(.088-.006*i,.084,.092-.006*i)))-.0048,-(p[:,1]-s[1]+.020+.044*i)) for i in range(3)],0)); c.part('pauldron',pl,s-.18,s+.15,.007,380,st_,bones=['uparm_r','chest'],p=5,flesh=False); c.mesh('vambrace',tube_on(c,'forearm_r',.15,.98,.054,.046,10,3,1,.0,.006),st_,rigid='forearm_r')
    c.mesh('sleeve',tube_on(c,'uparm_l',-.05,.85,.066,.056,10,5,4,.45),cl(3),bones=['chest','uparm_l'],p=5); kb=c.t('chest'); c.mesh('scarf',ring(kb+[0,.0,.012],(0,1,.25),.082,.026,12,6,.008,1.1),cl(5),bones=['chest','neck'],p=4); a=kb+[.055,-.01,.095]; c.mesh('scarftail',ribbon([a,a+[.02,-.07,.05],a+[.03,-.16,.055],a+[.035,-.24,.05]],[.026,.034,.032,.022],(0,0,1),7,.3),cl(5),rigid='chest')
    # what follows him
    hz=c.h('hips')[2]; g0=A([0,hy+.03,hz]); par='hips'; P0=[g0+A(v) for v in ((0,0,0),(.0,-.17,0),(0,-.36,0),(0,-.55,0),(0,-.76,0))]
    for i in range(4): c.bone(f'gut{i}',par,P0[i],P0[i+1],.03,skin=False); par=f'gut{i}'
    G=lambda s:lambda p,n,k:(mix(mix('#b8706a','#5a2430',.35+1.0*nz(p,15,s)),'#7a8a5a',step(.15,.45,nz(p,9,s+3))*.7),.92); r=np.random.default_rng(6)
    for j,(x,L,w,R_) in enumerate(((.03,.76,.052,.019),(-.045,.50,.045,.017),(.07,.33,.035,.015))):
        n=int(26*L/.76)+4; Q=[g0+A([x+w*math.sin(i*1.15+j)*min(1,i/3),.02-L*i/(n-1),.035*math.cos(i*1.15*.5+j*2)]) for i in range(n)]; c.mesh(f'guts{j}',tube('x',Q,[R_*(1+.22*math.sin(i*2.3)) for i in range(n-1)]+[R_*.4],6),G(j),bones=['hips']+[f'gut{i}' for i in range(4)],p=5)
    V=Mesh()
    for i in range(5): q=g0+A([0,.01-.040*i,-.035-.008*i]); V+=lathe('x',[(.021-.0015*i,-.015),(.016,0),(.021-.0015*i,.015)],7).move(*q)+tube('x',[q+[.035,.0,-.01],q+[0,0,-.012],q+[-.035,0,-.01]],[.003,.008,.003],3)+tube('x',[q,q+[0,-.008,-.045]],[.009,.002],3)
    c.mesh('spine_stump',V,lambda p,n,k:(mix(c_bone(p,n,2),'#7a1a18',step(-.1,.3,nz(p,22))*.75),.6),rigid='hips'); c.mesh('strapbag',ribbon([c.pt('hips',(-.13,.07,.02)),c.pt('hips',(0,.03,.125)),c.pt('hips',(.13,.05,.02)),c.pt('hips',(0,.06,-.115)),c.pt('hips',(-.13,.07,.02))],.017,(0,0,1),14,wav=0) if 0 else ring((0,hy+.075,hz),(0,1,0),.118,.014,14,4,.004,1.22),leather(4,'#5a3a20'),bones=['hips'])
    H=c.H
    def prop(P,up=0.,yaw=0.,roll=0.,hl=(.17,.03,.20),hr=(.17,.03,.20),head=(0,0,0),z=0.,x=0.,gw=0.,free=()):
        P.move('hips',x,-(hy-.085*H)+.02*up,-.30*H+z); P.rot('hips',80-10*up,yaw*.4,roll*.4); P.rot('spine',-20-14*up,0,yaw*.3); P.rot('chest',-20-10*up,0,yaw*.3); P.rot('neck',-14); P.rot('head',-22+18*up+head[0],head[1],head[2]); P.rot('jaw',5)
        P.rot('gut0',14-(10-10*up)*0,0,8*wave(gw)); P.rot('gut1',-4,0,16*wave(gw,-.2)); P.rot('gut2',-2,0,20*wave(gw,-.4)); P.rot('gut3',0,0,24*wave(gw,-.6))
        for s,o in (('l',hl),('r',hr)):
            if s not in free: hands_at(P,s,o,end=(-52,0,0))
        return P
    clip(c,'idle',3.6,lambda P,t,u:(prop(P,.35+.12*wave(u),6*wave(u),5*wave(u,.2),head=(4*wave(u*2),20*wave(u,.1),12*wave(u,.3)),gw=0.),P.rot('jaw',6*max(0,wave(u*2)))),True)
    for nm,T,R_,ex_ in (('walk',1.3,.15,0),('run',.62,.21,.1)):
        crawl(c,{},T,R_,.095,nm,head=(-34,0,8),roll=11,legs=False); q=c.clips[-1]
        for i,P in enumerate(q['fr']): u=i/(q['n']-1); P.rot('jaw',8+14*(nm=='run')); [P.rot(f'gut{j}',(4 if j==0 else -1),0,(9+5*j)*wave(u,-.17*j)) for j in range(4)]
    mixk=lambda a,b,k:tuple(lerp(a,b,k))
    def swipe(P,t,u):
        a=ease(t/.42)*(1-snap((t-.42)/.15)); b=snap((t-.42)/.15)*(1-ease((t-.72)/.38)); prop(P,.4+.7*a+.2*b,-24*a+30*b,14*a-10*b,hr=(.15,.03,.18),head=(-6,14*a-10*b,0),z=.10*b,free=('l',)); S=P.world('uparm_l')[1]; r0=A([S[0]*.6+.17,.03,S[2]+.20]); P.ik('arm_l',lerp(lerp(r0,S+A([.26,.34,-.10]),a),A([-.22,.20,S[2]+.50]),b),pole=(1,.5,-.3),end=(-52-60*a+30*b,0,0)); P.rot('jaw',30*max(a,b))
    clip(c,'atk1',1.1,swipe,events={'hit':.52})
    def vault(P,t,u):
        a=ease(t/.45)*(1-snap((t-.45)/.16)); b=snap((t-.45)/.16)*(1-ease((t-.90)/.4)); prop(P,-.25*a+1.5*b,0,0,hl=mixk((.17,.03,.20),(.24,.03,.10),a),hr=mixk((.17,.03,.20),(.24,.03,.10),a),head=(-14*a-16*b,0,12*a),z=-.10*a+.46*b,free='lr' if b>.02 else ()); P.move('hips',0,.16*b*(1 if t<.75 else 1-ease((t-.75)/.2))); P.rot('jaw',46*b*(1-ease((t-.62)/.08)))
        if b>.02:
            for s,m in (('l',1),('r',-1)): S=P.world('uparm_'+s)[1]; P.ik('arm_'+s,lerp(A([S[0]*.6+m*.17,.03,S[2]+.20-.40*b]),S+A([m*.02,.02,.44]),b),pole=(m,.4,-.3),end=(-70,0,0))
    clip(c,'atk2',1.35,vault,events={'hit':.62})
    def plead(P,t,u):
        k=ease(t/.6)*(1-ease((t-2.0)/.18)); b=snap((t-2.0)/.15)*(1-ease((t-2.5)/.5)); w=wave(t*2)*k; prop(P,.5+.5*k+.3*b,14*k-18*b,0,hl=(.15,.03,.18),head=(-4*k-8*b,-10*k,-18*k+14*b),z=.08*b,free=('r',)); S=P.world('uparm_r')[1]; r0=A([S[0]*.6-.17,.03,S[2]+.20]); P.ik('arm_r',lerp(r0,S+A([-.02,.16+.02*w,.44]),max(k,b)),pole=(-1,-.3,-.2),end=(-58,0,-70*k)); P.rot('jaw',(8+7*wave(t*3))*k+44*b)
    clip(c,'sig_plead',3.,plead,events={'voice':.5,'voice2':2.05})
    def hit(m):
        def f(P,t,u): k=snap(u/.16)*(1-ease((u-.16)/.84)); prop(P,.3-.5*k,m*34*k,m*20*k,head=(16*k,m*30*k,m*22*k),z=-.08*k)
        return f
    clip(c,'hit_l',.5,hit(-1)); clip(c,'hit_r',.5,hit(1)); clip(c,'stagger',1.2,lambda P,t,u:(lambda k:prop(P,.3-.75*k,20*wave(u*2)*k,26*wave(u*1.5)*k,hl=(.17+.12*k,.03,.20),hr=(.17+.12*k,.03,.20),head=(26*k,20*wave(u*2)*k,0),z=-.12*k))(snap(u/.14)*(1-ease((u-.6)/.4))))
    def df(P,t,u): k=snap((u-.15)/.4)*(u>.15); prop(P,.3*(1-k)-.75*k,10*k,14*k,hl=(.17+.16*k,.03,.20+.10*k),hr=(.17+.10*k,.03,.20-.14*k),head=(34*k,46*k,0)); P.rot('jaw',10*k)
    def db(P,t,u):
        k=ease(u/.6); prop(P,.3*(1-k),0,0,free='lr' if k>.02 else ()); P.move('hips',.04*k,.12*math.sin(math.pi*k)+.0*k,0); P.R['hips']=R3(0,0,0)@rz(math.radians(-176*k))@P.R['hips']; P.rot('spine',26*k); P.rot('chest',24*k); P.rot('head',-14*k,40*k,0)
        for s,m in (('l',1),('r',-1)): S=P.world('uparm_'+s)[1]; P.ik('arm_'+s,lerp(A([S[0]*.6+m*.17,.03,S[2]+.20]),S*[1,0,1]+A([-m*.42,.05,.16*m+.05]),k),pole=(-m*.6 if k>.5 else m,.6,-.2),end=(-52*(1-k),0,0))
    clip(c,'die_fwd',1.,df); clip(c,'die_back',1.1,db); return c
# ============================================================ a29: the buried robber
def helix(c,sk,bone,f0,f1,turns,ph,n=14,off=.004,r0=.17):
    o,R=c.frame(bone); L=np.linalg.norm(c.t(bone)-c.h(bone)); u=np.linspace(0,1,n); a=ph+turns*2*np.pi*u; D=np.stack([np.sin(a),a*0,np.cos(a)],1)@R.T; C=o+(f0+(f1-f0)*u)[:,None]*L*R[:,1]; return snug(sk,C+D*r0,-D,off)
def ghoul_earth():
    """shot in the back over 229 pieces of gold and buried with them. The jungle has been using him since"""
    bk=dict(H=1.82,sh=.196,hip=.098,torso=.55,arm=(.32,.29,.20),hunch=24,neckf=22,armdown=56,elbow=22,stance=7,toeout=16); t0=Creature('t','t','t'); t0.biped(**bk); W=t0.pt('chest',(.085,-.045,.115))
    def pex(p,n,k,r,g,u):
        so=step(-.05,.35,nz(p,6,21)+.55*np.maximum(n[:,1],0)-.4*k.cav); r=mix(r,mix('#3a2614','#140c06',.45+.9*nz(p,40)),so*.80); r=mix(r,'#5f7a24',step(.22,.45,nz(p,9,33)+.25*n[:,1])*.85); g=g*(1-.75*so); f=np.linalg.norm(u,axis=1)<.16; s=np.stack([np.abs(u[:,0]),u[:,1],u[:,2]],1); m=f&(chain(s,MOUTH,A([.0125,.0125,.0112,.0068]),.004)<.001)&(u[:,2]<.082); r=np.where(m[:,None],mix('#2e1d0f','#0e0804',.5+nz(p,70)),r); return r,np.where(m,.1,g)
    c,at=ghoul('ghoul_earth','The Two-Twenty-Nine','a29',9,'Shot in the back over 229 gold and buried with it. He is still counting.',weapon='claws, soil',bk=bk,hk=dict(gaunt=.95,nose=1.1,hook=.8,noseoff=False,lids=.05,age=1.,brow=1.3,ear=1.1,seed=6),hs=1.04,hsq=(1.0,1.02,1.02),bd=dict(w=1.05,d=1.05,ribs=.85,arm=1.05,leg=1.,neck=.95,musc=.7,spine=.7,hump=.02),hand=dict(r=1.1,claw=.036,long=1.15),pal=dict(base='#8a6c48',dark='#453320',blotch='#6a5a2e',vein='#2e2a1c',pale='#a88a5c',low='#3a2a26',ext='#140f0a'),w=[(W,(.052,.075,.060))],seed=101,algae=.15,blood=.15,teeth=(12,.015,.0035),eyes='l',mass=86,tris=3700,pex=pex,eye=dict(iris='#d8a830',white='#c0b080',psize=.20,glow=.22))
    sk=c.sk; hy=c.h('hips')[1]; ch=c.h('chest'); r=np.random.default_rng(29); Rt=lambda s=0:lambda p,n,k:(mix(mix('#6a5236','#241810',.35+.9*nz(p*[1,.5,1],26,s)),'#4f6a22',step(.15,.4,nz(p,9,s+2)+.3*n[:,1])*.7),.25)
    M=Mesh()                                                               # the gold in his ribs, and wherever it was pressed into him
    for i in range(30): o=W+A([.034*r.normal(),-.040+.055*r.random(),-.022+.010*r.normal()]); N=unit(A([r.normal()*.7,r.normal()*.8,1.2])); X=unit(np.cross(N,[.2,1,0])); M+=lathe('x',[(0,-.0014),(.0125,-.0014),(.0125,.0014),(0,.0014)],7,cap=False).map(lambda v,X=X,N=N,o=o:v@np.stack([X,N,np.cross(X,N)],1).T+o)
    for i in range(16): y=ch[1]-.28+.45*r.random(); x=.13*r.normal(); q=snug(sk,[[x,y,.7]],(0,0,-1),.0005)[0]; e=1e-3; N=unit(A([(sk(q[None]+v)-sk(q[None]-v))[0] for v in np.eye(3)*e])); X=unit(np.cross(N,[.2,1,.1])); M+=lathe('x',[(0,-.002),(.0128,-.002),(.0128,.0022),(0,.0022)],8,cap=False).map(lambda v,X=X,N=N,q=q:v@np.stack([X,N,np.cross(X,N)],1).T+q)
    c.mesh('gold',M,lambda p,n,k:(P_gold(p,n,k)[0],.95,np.full(len(p),.10)),bones=['chest','spine','hips'],p=6); c.mesh('ribs',sum((tube('x',[W+A([.062,.040-.036*i,-.045]),W+A([.030,.028-.036*i,.002]),W+A([-.020,.020-.036*i,.012]),W+A([-.058,.030-.036*i,-.010])],[.0075,.0085,.008,.007],5) for i in range(3)),Mesh()),lambda p,n,k:(c_bone(p,n,3,'#b8a070','#3a2814'),.3),rigid='chest')
    # roots through him
    e_=at((-.0315,.002,.060)); T=[tube('x',spline([at((-.02,.02,-.02)),e_,e_+[-.004,.004,.045],e_+[-.030,-.035,.055],at((-.075,-.075,.045)),at((-.085,-.125,-.01)),c.t('chest')+[-.09,.02,-.02]],15),np.linspace(.0125,.0075,15),5),tube('x',[e_,e_+[.006,.012,.04],e_+[.012,.040,.055],e_+[.030,.062,.05]],[.008,.006,.004,.001],4)]; c.mesh('eyeroot',T[0]+T[1],Rt(1),bones=['head','chest'],p=8)
    for i,(b,f0,f1,tn,ph,ra) in enumerate((('uparm_r',-.05,1.,1.1,2.,.017),('forearm_r',.0,1.05,1.3,1.4,.013),('thigh_l',.05,1.,.9,.5,.019),('shin_l',.0,.95,1.2,2.2,.015),('chest',-.7,.8,.55,2.4,.018),('chest',-1.1,.7,-.6,4.6,.015),('uparm_l',.2,1.,-.8,.3,.011))):
        Q=helix(c,sk,b,f0,f1,tn,ph,14,ra*.35,.30 if b=='chest' else .17); m=tube('x',Q,ra*np.linspace(1,.65,14)*(1+.18*np.sin(np.arange(14)*2.1)),5)
        for j in (4,8,11): d=unit(Q[j]-c.at(b,.5)+.05*r.normal(size=3)); m+=tube('x',[Q[j],Q[j]+d*.04+[0,-.01,0],Q[j]+d*.075+A([0,-.05,0])+.02*r.normal(size=3)],[ra*.5,ra*.35,.0012],3)
        c.mesh(f'root{i}',m,Rt(i),bones=[b] if b!='chest' else ['hips','spine','chest'],p=5)
    # a sapling of the black jungle on his shoulder
    s=c.h('uparm_l')+A([-.045,.055,-.03]); c.bone('tree','chest',s,s+[.05,.36,-.05],.03,spring=(.5,.25,.1),skin=False); B=tube('x',[s-[0,.06,0],s+[.01,.10,0],s+[.05,.22,-.04],s+[.04,.36,-.05]],[.020,.014,.010,.003],6); Lf=Mesh()
    for i in range(13): q=lerp(s+[.02,.10,0],s+[.045,.36,-.05],i/12); a=i*2.4; d=unit(A([math.cos(a),.35,math.sin(a)])); L=.10+.05*r.random(); B+=tube('x',[q,q+d*.05],[.005,.002],3); Lf+=ribbon([q+d*.04,q+d*(.04+L*.5)+[0,.015,0],q+d*(.04+L)-[0,.02,0]],[.006,.028,.002],(0,1,0),5,0,0,0)
    c.mesh('tree',B,Rt(9),rigid='tree'); c.mesh('leaves',Lf,lambda p,n,k:(mix('#1c2430','#0a0a12',.4+nz(p,20)),.8),rigid='tree')
    A_=Mesh(); Fv=Mesh()                                                   # five arrows
    for x,y,b in ((-.07,ch[1]+.13,0),(.05,ch[1]+.07,0),(-.02,ch[1]-.03,0),(.09,ch[1]-.10,0),(-.09,ch[1]-.16,0)):
        q=snug(sk,[[x,y,-.8]],(0,0,1),-.02)[0]; d=unit(A([.25*r.normal(),.35+.2*r.normal(),-1])); L=.30+.10*r.random(); A_+=tube('x',[q,q+d*L],[.0055,.0050],5)
        for j in range(3): X=unit(np.cross(d,[math.cos(j*2.1),math.sin(j*2.1),0])); Fv+=ribbon([q+d*(L-.085)+X*.004,q+d*(L-.05)+X*.013,q+d*(L-.005)+X*.013],[.004,.011,.010],np.cross(d,X),4,0,0,0)
    c.mesh('arrows',A_,lambda p,n,k:(c_wood(p,n,'#7a5a34','#2c1c0e',(0,0,1)),.3),bones=['chest'],p=6); c.mesh('fletch',Fv,lambda p,n,k:(mix('#b8b4a4','#8a2418',step(-.1,.1,nz(p,30))),.2),rigid='chest')
    rg=lambda p,n,k:(mix(c_cloth(p,n,'#4a4a5a','#1c1a20',7,1.,'#2e2012'),'#120c08',step(.55,.2,k.ao)*.5),.1); c.mesh('breeches',skirt(c,.150,.120,.165,.14,hy+.06,hy-.16,16,4,4,.45,.015),rg,bones=['hips','thigh_l','thigh_r'],p=3); [c.mesh('leg'+s,tube_on(c,'thigh_'+s,-.02,f,.105,.078,11,5,2,.35),rg,bones=['thigh_'+s,'hips'],p=5) for s,f in (('l',.65),('r',1.0))]; c.mesh('belt',ring((0,hy+.06,c.h('hips')[2]),(0,1,0),.126,.012,16,5,0,1.25),leather(6,bl=0),bones=['hips'])
    c.mesh('soil',sphere('x',.021,7,5).scale(1.25,.6,1).move(*(at((0,-.092,.052)))),lambda p,n,k:(mix('#3a2614','#120a05',.5+nz(p,90)),.05),rigid='jaw')
    for i,(q,d) in enumerate(((at((.050,-.045,.062)),(.8,-.1,.7)),(at((.012,-.074,.092)),(.2,-.5,1.)))): d=unit(d); c.bone(f'worm{i}','head' if i==0 else 'jaw',q,q+d*.07-[0,.04,0],.01,spring=(.3,.1,.8),skin=False); c.mesh(f'worm{i}',tube('x',spline([q-d*.012,q+d*.02,q+d*.045+[.008,-.012,0],q+d*.05-[0,.05,0]],7),[.0045,.0050,.0052,.005,.0048,.004,.0015],5),lambda p,n,k:(mix('#c08478','#7a4038',.4+.5*np.sin((p[:,1]+p[:,0])*700)),.8),rigid=f'worm{i}')
    st=dict(pose={'head':(-6,0,-10),'hips@':(0,-.04,0),'jaw':(12,0,0)},arm_l=(12,20,24),arm_r=(20,10,34),sway=4,twitch=.3,breath=1.4,stride=.54,step=1.5,waddle=6,swing=12,bob=.02,lean=9,limp=.6)
    ghoul_clips(c,st,1,'reach',dk=dict(arms=((0,50,10),(-30,60,24)),head=(0,44,0),T=2.2),rk=dict(s='r',up=150,tw=40,w=.52,T=1.25,step_=.34),lk=dict(far=.42,w=.5),ck=dict(T=1.25,low=.16))
    def count(P,t,u):                                                      # picks a coin out of his ribs, bites it, puts it back
        k=ease(t/.5)*(1-ease((t-3.0)/.5)); m=ease((t-1.)/.5)*(1-ease((t-2.2)/.5)); stand(P,st); P.rot('spine',14*k,8*k,0); P.rot('head',(14-10*m)*k,(16-10*m)*k,-6*k); P.rot('jaw',(16*ease((t-1.2)/.3)*(1-snap((t-1.75)/.1)))*k-6*k); a=P.point('chest',W+A([-.03,.01,.05])); b=P.point('head',at((-.01,-.075,.115))); P.ik('arm_r',lerp(P.world('hand_r')[1],lerp(a,b,m)+A([-.10,-.05,.13]),k),pole=(-1,-.5,-.2),end=(-30*k,0,74*k)); P.ik('arm_l',lerp(P.world('hand_l')[1],P.point('chest',W+A([.02,-.13,.10]))+A([.10,-.02,.03]),k),pole=(1,-.4,-.4),end=(-10*k,0,-60*k)); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_count',3.6,count,events={'voice':1.75}); return c
# ============================================================ a28: the shadow gardener
def axrot(a,d): x,y,z=unit(a); d=math.radians(d); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return I3+math.sin(d)*K+(1-math.cos(d))*K@K
def shadow_gardener():
    """he died; the garden did not let him stop"""
    c=Creature('shadow_gardener','The Gardener','undead','a28',11,gore='shadow',fx={'kind':'shadow'},mass=20,weapon='shears of shadow',note='He looked after the black garden until it looked after him. Waters it every night with something.'); c.blood=False
    c.biped(H=1.94,sh=.165,hip=.085,neck=.11,torso=.56,arm=(.36,.34,.21),hunch=26,neckf=26,armdown=66,elbow=16); nolegs(c); c.limbs.pop('leg_l'); c.limbs.pop('leg_r'); hd=c.h('head'); hy,hz=c.h('hips')[1:]; ch=c.h('chest'); o0=hd+A([0,.095,.02]); r=np.random.default_rng(28)
    c.face(eye=(.034,.098,.095),jaw=((0,.06,.0),(0,-.04,.09)),mouth=(0,.02,.09)); b=body(c,w=.86,d=.86,arm=.86,neck=.8,musc=.2,ribs=.0,hands={'l':c.hand('l',curl=.92,long=1.3,r=.85),'r':c.hand('r',curl=.95,long=1.3,r=.85)})
    def sk(p):
        x=p[:,1]; d=b(p); d=np.where((x<hy-.02)&(np.abs(p[:,0])<.26),np.maximum(d,hy-.02-x),d); a=np.arctan2(p[:,0],p[:,2]-hz); R=np.interp(x,[.18,.45,hy,hy+.22,ch[1]+.1,ch[1]+.26],[.250,.215,.150,.135,.165,.07]); w=1+.10*np.sin(a*6+x*5)*step(hy+.3,.4,x)+.05*noise3(p*[9,3,9]); q=np.hypot(p[:,0]/1.12,p[:,2]-np.interp(x,[.2,hy,ch[1],ch[1]+.2],[hz-.05,hz,ch[2],c.t('chest')[2]]))-R*w; q=smax(q,.20+.14*noise3(np.stack([np.sin(a)*2.5,np.cos(a)*2.5,x*0+3],1))-x,.03); q=smax(q,x-ch[1]-.24,.02); d=smin(d,q*.8,.05)
        u=p-o0; h=ell(u,(0,.02,-.005),(.078,.105,.096)); h=smin(h,ell(u,(0,-.055,.030),(.050,.075,.060)),.04); h=smin(h,cap(u,A([0,.0,.075]),A([0,-.045,.125]),.012,.010),.02); h=smax(h,-ell(sym(u),(.036,.004,.098),(.026,.010,.022)),.010); d=smin(d,h,.04)
        cl=ell(p,c.t('chest')+A([0,.0,-.01]),(.135,.060,.125)); return smin(d,cl,.03)-.004*np.abs(noise3(p*[26,7,26]))
    def dark(p,n,k): v=step(.10,.50,nz(p*[1,.35,1],10,2)); e=step(.0,.5,k.cav); q=mix(mix('#0b0a12','#1d1830',v),'#3a3058',e*.7); q=mix(q,'#1a3024',step(.10,.4,nz(p,6,8))*step(1.0,.3,p[:,1])*.8); return q,.25+.5*v
    c.part('body',sk,(-.80,.05,-.50),(.80,2.0,.65),.0105,3000,dark,focus=[(o0+[0,0,.06],.12,5),(c.at('hand_l',.6),.1,3),(c.at('hand_r',.6),.1,3)],bump=lambda p:.004*nz(p*[1,.3,1],24))
    for s,m in (('l',1),('r',-1)):
        a=o0+A([m*.018,-.003,.089]); e=o0+A([m*.056,.008,.074]); c.mesh('slit_'+s,tube('x',[a,(a+e)/2+[0,-.001,.006],e],[.0012,.0052,.0010],5,flat=.6),lambda p,n,k:(np.tile(col('#e6f2dc'),(len(p),1)),.9,np.ones(len(p))),rigid='eye_'+s,shade=0)
    c.bone('hat','head',o0+[0,.05,0],o0+[0,.26,-.02],.05,spring=None,skin=False)
    def hatf(u,v): t=u*2*np.pi; q=1-v; R=np.interp(q,[0,.14,.36,.42,.7,1],[.012,.072,.092,.104,.23,.375]); y=np.interp(q,[0,.14,.36,.42,.7,1],[.225,.220,.090,.072,.058,.0])-.085*step(.5,1.,q)*np.cos(t*2)-.03*step(.6,1,q)*np.sin(t*3+1); return np.stack([o0[0]+R*np.sin(t),o0[1]+y+.012,o0[2]-.012+R*np.cos(t)],1)
    c.mesh('hat',shell('x',hatf,22,9,lambda u,v,q:~((v<.22)&(noise3(np.stack([u*20,u*0,u*0],1))>.15)),.010),lambda p,n,k:(mix(mix('#100e18','#2a2440',.35+nz(p,9)),'#4a3f66',step(.02,.0,np.abs(np.hypot(p[:,0],p[:,2]-o0[2])-.102))*.7),.3),rigid='hat')
    # below the coat he is roots
    Rb=lambda p,n,k:(mix(mix('#15121c','#2c2436',.4+nz(p,20)),'#1f3a28',step(.1,.4,nz(p,9,3))),.45)
    for i in range(9):
        a=i*2*np.pi/9+.2; q=A([.17*math.sin(a),.34,hz-.04+.15*math.cos(a)]); e=A([.34*math.sin(a+.3),.03,hz-.10+.34*math.cos(a+.3)]); c.bone(f'tend{i}','hips',q,e,.03,skin=False); m=tube('x',spline([q+[0,.12,0],q,lerp(q,e,.5)+A([.04*math.cos(a),.0,-.04*math.sin(a)]),e,e+A([.09*math.sin(a+1),.02,.09*math.cos(a+1)])],9),[.034,.030,.026,.022,.018,.014,.011,.007,.002],5); m+=tube('x',[lerp(q,e,.5),lerp(q,e,.7)+[.05*math.cos(a),-.05,0],lerp(q,e,.9)+[.10*math.cos(a),-.02,0]],[.012,.008,.0015],3); c.mesh(f'tend{i}',m,Rb,bones=['hips',f'tend{i}'],p=5)
    # black fruit
    Fp=lambda p,n,k:(mix(mix('#120a18','#4a1c4a',step(-.1,.5,n[:,1])),'#b8a8d8',step(.93,.99,n@unit([.4,.8,.5]))),.98)
    def twig(b,q,d,L,nf,seed):
        rr=np.random.default_rng(seed); q=A(q); d=unit(d); e=q+d*L; m=tube('x',spline([q-d*.05,q+d*L*.4+[0,.03,0],e],7),np.linspace(.015,.003,7),5); F=Mesh(); Lf=Mesh()
        for i in range(nf): s=lerp(q,e,.35+.6*i/max(1,nf-1))+[0,.012,0]; dr=.03+.03*rr.random(); R_=.020+.010*rr.random(); m+=tube('x',[s,s-[0,dr,0]],[.0025,.002],3); F+=sphere('x',R_,7,5).scale(1,1.12,1).move(*(s-[0,dr+2.2*R_,0]))
        for i in range(nf+2): s=lerp(q,e,.3+.7*i/(nf+1)); v=unit(rr.normal(size=3)+A([0,.8,0])); Lf+=ribbon([s,s+v*.045,s+v*.085-[0,.015,0]],[.004,.019,.001],np.cross(v,[0,1,.1]),4,.4,0,0)
        c.mesh(f'twig{seed}',m+Lf,Rb,rigid=b); c.mesh(f'fruit{seed}',F,Fp,rigid=b)
    s=c.h('uparm_l'); twig('chest',s+[-.04,.06,-.03],(.55,.8,-.25),.30,4,1); twig('chest',c.h('uparm_r')+[.02,.05,-.05],(-.5,.7,-.6),.24,3,2); twig('chest',ch+[.03,.02,-.12],(.2,.5,-1),.26,3,3); twig('hat',o0+[.06,.13,-.02],(.7,.6,.1),.16,2,4); twig('forearm_r',c.at('forearm_r',.4)+[-.02,.02,0],(-.7,.2,-.4),.13,2,5); twig('hips',[-.15,.75,hz+.06],(-.9,.2,.5),.17,3,6)
    # shears
    o,ax,f=c.grip('r'); X=np.cross(ax,f); pv=o+ax*.24+f*.012; ST=lambda p,n,k:(mix(mix('#1a1826','#5a5678',step(.012,.03,np.abs((p-pv)@f))*.6+.4*nz(p,20)),'#8f8ab8',step(.25,.6,k.up)*.3),.8); hb=lambda s:tube('x',[pv+f*s*.004,pv-ax*.10+f*s*.030*0-f*(0 if s>0 else .0),o+ax*.05,o-ax*.10],[.010,.011,.013,.012],6)
    M=hb(1)+blade(pv-ax*.03,ax,f,[(0,.014,.014),(.06,.034,.010),(.22,.030,.008),(.40,.016,.005),(.46,0,0)],.006)+lathe('x',[(0,-.012),(.016,-.012),(.016,.012),(0,.012)],8).map(lambda v:v@np.stack([f,X,np.cross(f,X)],1).T+pv); c.mesh('shear_a',M,ST,rigid='hand_r'); c.bone('shear','hand_r',pv,pv+ax*.4,.02,skin=False); Rq=axrot(X,26); g=lambda V:(V-pv)@Rq.T+pv; m=(hb(-1)+blade(pv-ax*.03,ax,f,[(0,.014,.014),(.06,.010,.034),(.22,.008,.030),(.40,.005,.016),(.46,0,0)],.006)).map(g); c.mesh('shear_b',m,ST,rigid='shear')
    # the can
    o2,a2,f2=c.grip('l'); c.bone('can','hand_l',o2,o2-[0,.35,0],.05,spring=(.25,.3,1.),skin=False); t=o2-A([0,.115,0]); K=lathe('x',[(0,-.20),(.098,-.20),(.104,-.19),(.088,-.02),(.092,0),(.080,.0),(.06,-.012),(0,-.012)],12).move(*t)+tube('x',spline([t+[0,-.02,-.075],o2+[0,-.015,-.075],o2+[0,.0,-.04],o2+[0,.0,.045],o2+[0,-.03,.085],t+[0,-.01,.080]],11),.0095,5)+tube('x',[t+[0,-.17,.09],t+[0,-.12,.22],t+[0,.01,.40],t+[0,.06,.52]],[.020,.016,.012,.012],7); D=unit(A([0,.4,1.])); K+=lathe('x',[(.012,-.03),(.045,.012),(.040,.018),(0,.022)],10).map(lambda v:v@np.stack([[1,0,0],D,np.cross([1,0,0],D)],1).T+t+[0,.075,.555])+tube('x',[t+[0,-.01,.082],t+[0,.02,.25],t+[0,.005,.39]],.005,4)
    c.mesh('can',K,lambda p,n,k:(mix(mix('#16141f','#3a3650',.35+.9*nz(p,12)),'#6a5a8a',step(.006,.002,np.abs(np.mod(p[:,1]-t[1]+.2,.09)-.045))*.6),.7),rigid='can')
    c.std_cuts(waist=True,hands=True); c.cuts=[q for q in c.cuts if q['name'][:3] not in('leg','shi')]
    st=dict(pose={'head':(8,0,0)},arm_l=(16,10,14),arm_r=(26,14,44),sway=7,breath=1.6,look=2.,rate=.2,idle=5.); biped_clips(c,**st); jaw=0
    def tend(P,ph,a=1.,back=0.):
        for i in range(9): w=i*2*np.pi/9+.2; P.rot(f'tend{i}',(10*a*wave(ph,i*.31)+back*(1.)),0,9*a*wave(ph,i*.31+.25))
    def snip(P,k): P.R['shear']=axrot(X,-26*k)
    for q in c.clips:
        for i,P in enumerate(q['fr']): u=i/(q['n']-1); tend(P,u*max(1,round(q['dur']/2)),1.,); 
        if q['name']=='idle':
            for i,P in enumerate(q['fr']): u=i/(q['n']-1); snip(P,max(0,wave(u*4))**4*(u>.5)); P.move('hips',0,.03*wave(u*2),0)
    def glide(sp,T,ln,name):
        def f(P,t,u): stand(P,st); P.move('hips',.03*wave(u),.04+.035*wave(u*2),0); P.rot('hips',ln*.5,6*wave(u),4*wave(u)); P.rot('spine',ln*.5,-6*wave(u),-5*wave(u)); P.rot('head',-ln*.7,4*wave(u,.2),5*wave(u,.4)); P.rot('uparm_l',ln*.8+5*wave(u)); P.rot('uparm_r',ln*.5-5*wave(u)); tend(P,u*2,1.3,ln*1.5); snip(P,.5+.5*wave(u*2) if ln>15 else 0)
        clip(c,name,T,f,True,speed=sp)
    glide(.95,2.4,10,'walk'); glide(3.4,1.1,30,'run')
    def a1(P,t,u):
        stand(P,st); seq(P,t,[(0,{}),(.55,{'hips@':(0,-.04,-.14),'spine':(-6,-30,0),'head':(0,24,0),'uparm_r':(20,0,-26),'forearm_r':(-50,0,0),'hand_r':(30,0,0)}),(.72,{'hips@':(0,-.02,.46),'spine':(26,26,0),'head':(-22,-18,0),'uparm_r':(-62,0,20),'forearm_r':(20,0,0),'hand_r':(46,0,0)},'snap'),(.98,{'hips@':(0,-.02,.44),'spine':(28,28,0),'head':(-22,-18,0),'uparm_r':(-62,0,20),'forearm_r':(20,0,0),'hand_r':(46,0,0)}),(1.5,{})]); snip(P,-1.1*ease(t/.5)*(1-snap((t-.72)/.07))+1.*snap((t-.72)/.07)*(1-ease((t-1.)/.4))); tend(P,t,1.3,22*ease((t-.5)/.2)*(1-ease((t-1.)/.4)))
    clip(c,'atk1',1.5,a1,events={'hit':.76})
    def a2(P,t,u): stand(P,st); seq(P,t,[(0,{}),(.55,{'hips@':(.04,.02,-.06),'spine':(-8,48,8),'head':(0,-34,0),'uparm_l':(-30,0,62),'forearm_l':(-10,0,0)}),(.76,{'hips@':(-.04,-.03,.20),'spine':(20,-54,-8),'head':(-10,40,0),'uparm_l':(-74,0,-46),'forearm_l':(6,0,0),'can':(-64,0,0)},'snap'),(1.0,{'hips@':(-.04,-.03,.20),'spine':(20,-62,-8),'head':(-10,46,0),'uparm_l':(-70,0,-58),'can':(-30,0,0)}),(1.5,{})]); tend(P,t,1.4)
    clip(c,'atk2',1.5,a2,events={'hit':.70})
    def water(P,t,u):
        k=ease(t/.8)*(1-ease((t-3.2)/.8)); stand(P,st); P.move('hips',.05*wave(t*.5)*k,.02*wave(t),0); P.rot('spine',22*k,(16*wave(t*.5))*k,0); P.rot('head',14*k,10*wave(t*.5)*k,12*k); P.rot('uparm_l',-44*k,0,10*k); P.rot('forearm_l',-12*k); P.rot('hand_l',10*k); P.rot('can',46*k); P.rot('uparm_r',24*k); tend(P,t*.5)
    clip(c,'sig_water',4.,water,events={'voice':1.})
    def die(P,t,u):
        k=ease(u/.9); s=1-k; stand(P,st); P.move('hips',0,-1.62*k*k-.05*k,0); P.rot('spine',18*k,30*wave(u*1.2)*k,14*wave(u*1.6)*k); P.rot('uparm_l',-150*k,0,20*k); P.rot('uparm_r',-150*k,0,-20*k); P.rot('head',-20*k); tend(P,t,1.+2*k); Rh,p0=P.world('head'); Rt_,ph=P.world('hat'); y=max(.03,p0[1]*0+(o0[1]+.05)*(1-ease((u-.15)/.85))+.03); P.R['hat']=Rh.T@R3(10*wave(u*1.5)*s,60*u,12*wave(u*2)*s); P.T['hat']=P.T.get('hat',Z3)+Rh.T@(A([ph[0]*s,y,ph[2]*s+hd[2]*k])-ph)
    clip(c,'die_back',1.8,die); clip(c,'die_fwd',1.8,die); return c
ALL=[ghoul_bride,ghoul_ferryman,ghoul_twins_a,ghoul_twins_b,ghoul_butcher,ghoul_monk,ghoul_drowned_knight,demi_ghoul,ghoul_earth,shadow_gardener]
