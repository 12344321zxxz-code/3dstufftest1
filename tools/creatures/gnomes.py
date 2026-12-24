"""The twenty heretic gnomes (areas 51-60). Book: three feet tall, long noses, braided beards on the men, earthy flesh, straggly rooty hair, pointy red felt hats with something kept underneath,
hammer or crossbow, robes woven from roots and woolly jumpers in the wardrobe. They kidnap people for their weeping stump. Ours: twenty nasty little old persons, each with a job that stained them."""
from creatures.anim import *
from scipy.ndimage import gaussian_filter1d as gf1
V3=lambda *v:A(v,float)
def ln(v): return float(np.linalg.norm(v))
def dist(p,c): return np.linalg.norm(p-A(c,float),axis=1)
def ortho(y,x): y=unit(y); x=A(x,float); x=unit(x-y*(x@y)); return np.stack([x,y,np.cross(x,y)],1)       # columns x,y,z
def tubes(P,R,sides=4):
    """many tapering tubes at once: P (strands,points,3), R (strands,points)"""
    P=A(P,float); R=np.broadcast_to(A(R,float),P.shape[:2]); T=np.gradient(P,axis=1); T=T/(np.linalg.norm(T,axis=2)[...,None]+1e-9); ref=np.where(np.abs(T.mean(1)[:,1:2])<.8,A([[0,1.,0]]),A([[.2,.1,1.]])); N=np.cross(T,ref[:,None]); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; B=np.cross(T,N)
    a=np.linspace(0,2*np.pi,sides,endpoint=False)[:,None]; V=P[:,:,None]+R[:,:,None,None]*(N[:,:,None]*np.cos(a)+B[:,:,None]*np.sin(a)); I=np.arange(V[...,0].size).reshape(V.shape[:3]); J=np.roll(I,-1,2); a_,b_,c_,d_=[q.ravel() for q in (I[:,:-1],J[:,:-1],J[:,1:],I[:,1:])]
    return Mesh().add('x',V.reshape(-1,3),np.vstack([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)]),np.zeros((I.size,2)))
def grid(V,close=True,flip=False):
    """surface through V (rings going up, points going from the front towards its left)"""
    V=A(V,float); m,n=V.shape[:2]; I=np.arange(m*n).reshape(m,n); J=np.roll(I,-1,1); e=n if close else n-1; a,b,c,d=[q[:,:e].ravel() for q in (I[:-1],J[:-1],J[1:],I[1:])]; F=np.vstack([np.stack([a,b,c],1),np.stack([a,c,d],1)]); F=F[:,::-1] if flip else F
    return Mesh().add('x',V.reshape(-1,3),F,np.zeros((m*n,2)))
def slab(pts,th):
    n=len(pts); P=A(pts,float); V=np.vstack([np.c_[P,np.full(n,th/2)],np.c_[P,np.full(n,-th/2)]]); F=[[0,i,i+1] for i in range(1,n-1)]+[[n,n+i+1,n+i] for i in range(1,n-1)]
    for i in range(n): j=(i+1)%n; F+=[[i,n+i,n+j],[i,n+j,j]]
    return Mesh().add('x',V,F,np.zeros((2*n,2)))
def M_(*ms):
    M=Mesh()
    for m in ms: M+=m
    return M
def T(path,r,s=8,cap=True): return tube('x',[V3(*v) for v in path],r,s,cap=cap)
def ringm(ce,ax,r,th,n=18,s=6):
    ax=unit(ax); X=unit(np.cross(ax,[.3,.2,1])); Y=np.cross(ax,X); a=np.linspace(0,2*np.pi,n,endpoint=False); D=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y; return grid([A(ce)+D*(r+th*np.cos(q))+ax*th*np.sin(q) for q in np.linspace(0,2*np.pi,s+1)])
def blob(p,c,r,seed=0): return step(1.15,.75,dist(p,c)/r+.55*nz(p,28,seed))
def blood(rgb,p,t,seed=0): return mix(rgb,mix('#5a0c08','#240504',.5+nz(p,30,seed)),t)
# ---------------------------------------------------------------- materials (matte: Kit 3)
def FO(h=.0045,f=15.,s=0.,v=.33):
    """soft hanging folds"""
    return lambda p:h*(1.3*fbm(p*A([f,f*v,f])+s*3.7,2)+.5*np.clip(1-np.abs(noise3(p*A([f*.8,f*.3,f*.8])+s*9.1))*3,0,1))
def CL(tex,colr,size=.16,dark=.55,dirt='#2a2014',dk=.55,seed=0,gl=.07,k_=.85,wear=.4,hem=.12,extra=None):
    """dyed cloth from a photo in three tones: worn light edges, own colour, soil in the folds and near the ground"""
    def f(p,n,k):
        t=np.clip(.5+1.1*nz(p,8,seed),0,1); r=tint(photo(p,n,tex,size),mix(col(colr)*A([.62,.60,.70]),col(colr)*1.12,t),k_)*(1-dark*.25); r=mix(r,mix(col(colr),col('#d8c8a4'),.40),step(.16,.60,k.cav+.2*nz(p,40,seed+1))*wear)
        r=mix(r,dirt,np.clip(step(.05,.55,nz(p,7,seed+3)+.15)*dk*.6+step(hem,.02,p[:,1])*dk+step(0,-.5,k.cav)*.45,0,.92)); g=np.full(len(p),gl); return extra(p,n,k,r,g) if extra else (r,g)
    return f
def ROOT(b='#6a5238',d='#2a1c10',tip='#a08a62',moss=.4,seed=0,gl=.10):
    """hair and beard: photo bark on every strand, mossy and soiled"""
    def f(p,n,k): h=lum(photo(p,n,'root_bark',.075)); h=np.clip(h/(h.mean()+1e-6),.70,1.35); r=ramp(np.clip(.48+.75*nz(p,15,seed)+.35*nz(p*[3,.25,3],60,seed),0,1),d,b,b,tip)*h[:,None]; r=mix(r,'#4e5a26',step(.12,.5,nz(p,13,seed+4))*moss); return mix(r,'#120c08',step(-.05,-.5,k.cav)*.7),gl
    return f
WOOD=lambda b='#6e4e2c',d='#2c1c10',ax=(0,1,0):(lambda p,n,k:(mix(c_wood(p,n,b,d,ax),'#1a120a',step(0,-.4,k.cav)*.7),.14))
IRON=lambda b='#6d6a66',r='#6a3a1a',a=.45,g=.42:(lambda p,n,k:(mix(c_metal(p,n,b,r,a,2),'#0c0a08',step(0,-.4,k.cav)*.7),g))
LEA=lambda b='#4a3020',d='#160e08',g=.16,s=0:(lambda p,n,k:(mix(c_leather(p,n,b,d,s),mix(b,'#b89868',.5),step(.15,.6,k.cav)*.4),g))
BONE=lambda p,n,k:(mix(c_bone(p,n,3),'#1c120a',step(-.02,-.4,k.cav)*.9),.18)
def FLAT(a,b,g=.2,f=40): return lambda p,n,k:(mix(a,b,np.clip(.5+1.2*nz(p,f),0,1)),g)
def MAIL(p,n,k):
    """rows of small black rings that catch a little cold light on their upper side"""
    q=np.where((np.abs(n[:,0])>np.abs(n[:,2]))[:,None],p[:,[2,1]],p[:,[0,1]])/.0088; q=q+.12*np.stack([noise3(p*40),noise3(p*40+7)],1); rw=np.floor(q[:,1]/.78); x=(q[:,0]+.5*(rw%2))%1.-.5; y=q[:,1]/.78-rw-.5; d=np.abs(np.hypot(x,y*.9)-.36); a=step(.17,.05,d); li=np.clip(.45+1.1*y+.35*nz(p,14),0,1); r=mix('#030305','#12141c',a); r=mix(r,'#586078',a*li**2.6*.75); r=mix(r,'#050508',step(.05,-.4,k.cav)*.6); return mix(r,'#3a1c0c',step(.25,.6,nz(p,12,4))*a*.5),.40
def FUR(c1='#4c4036',c2='#1c1612',s=0): return lambda p,n,k:(mix(c1,c2,np.clip(.5+1.2*nz(p*A([3,.7,3]),40,s)+.5*nz(p,9,s),0,1))*(.6+.8*lum(photo(p,n,'fur_wool',.07)))[:,None],.05)
# ================================================================ the generator
class G:
    def __init__(g,id,name,hp=4,area='a52',note='',weapon='',H=.92,sex=1.,age=.95,mus=.6,fat=.6,face={},hunch=14,neckf=16,armdown=52,elbow=20,stance=8,toeout=20,curl_l=.32,curl_r=1.,head=1.70,prop={},skin=None,earth='#a07b56',ek=.55,mouth=0.,warts=5,seed=1,iris='#a07a1c',white='#cdbf92',er=1.,red=.5,skinx=None,dispx=None,psize=.34,look=(0,0,1),mass=22,veins=.8):
        c=g.c=Creature(id,name,'gnomes',area,hp,note=note,weapon=weapon,mass=mass,tex=2048); g.seed=seed; rg=g.rg=np.random.default_rng(seed)
        F={'nose/nose-scale-depth-incr':2.2,'nose/nose-scale-vert-incr':1.3,'nose/nose-volume-incr':.5,'nose/nose-nostrils-width-incr':.6,'ears/*-ear-shape-pointed':1.3,'ears/*-ear-scale-incr':2.4,'ears/*-ear-scale-vert-incr':1.6,'ears/*-ear-wing-incr':1.8,'cheek/*-cheek-bones-incr':.8,'head/head-age-incr':.8,'eyes/*-eye-bag-incr':.8,'eyes/*-eye-bag-height-incr':.4,'eyes/*-eye-scale-incr':.7,'mouth/mouth-laugh-lines-in':.7,'chin/chin-prominent-incr':.5}; F.update({k:v for k,v in face.items()})
        P={'head':head,'hand':1.28,'finger':(1.15,1.12),'thigh':(.62,1.12),'shin':(.62,1.10),'foot':1.15,'uparm':(.90,1.08),'forearm':(.92,1.10),'neck':(.55,1.25),'torso':(.92,1.06)}; P.update(prop); ws=[]
        def disp(p,n):
            d=np.zeros(len(p))
            if warts and not ws: hb=c.h('head'); m=p[(p[:,1]>hb[1]+.01)&(p[:,2]>hb[2])]; r2=np.random.default_rng(seed+50); ws.extend([(m[r2.integers(len(m))],.0028+.0035*r2.random()) for _ in range(warts)])
            for w,r in ws: d+=r*.9*np.exp(-(dist(p,w)/r)**2*1.1)
            return d+(dispx(p,n) if dispx else 0)
        pt=g.pt=human(c,H=H,gender=sex,age=age,muscle=mus,weight=fat,face=F,hunch=hunch,neckf=neckf,armdown=armdown,elbow=elbow,stance=stance,toeout=toeout,prop=P,curl_l=curl_l,curl_r=curl_r,skin=skin or ('old_lightskinned_male_diffuse' if sex>.5 else 'old_lightskinned_female_diffuse'),mouth=mouth,disp=disp,skindetail=1.6)
        g.X,g.W=c._hum['X'],c._hum['W']; bv=np.unique(c._hum['F']); g.bv=bv; g.hv=g.X[bv][g.wt(['head','jaw','eye_l','eye_r'])[bv]>.6]; g.top_=g.hv[:,1].max(); g.bot=g.hv[g.hv[:,2]>pt['eye_l'][2]-.03][:,1].min(); g.ey=(pt['eye_l']+pt['eye_r'])/2; g.u=(g.top_-g.bot)/.235; g.ex=abs(pt['eye_l'][0]); g.ws=ws; g.earth,g.ek,g.red,g.skinx=earth,ek,red,skinx; c.parts[0]['paint']=g.skinpaint
        for i,s in enumerate('lr'): c.eye(s,pt['eye_r_']*er*1.01,iris=iris if isinstance(iris,str) else iris[i],white=white,pos=pt['eye_'+s],psize=psize,isize=.66,veins=veins,look=look)
        g.cy=lambda y:np.interp(y,[c.h('hips')[1],c.h('spine')[1],c.h('chest')[1],c.h('neck')[1]],[c.h(b)[2] for b in('hips','spine','chest','neck')]); g.tv=g.X[bv][(g.wt(['hips','spine','chest','thigh_l','thigh_r','shin_l','shin_r'])[bv]>.75)]; g.yw=c.h('spine')[1]; g.yh=c.h('hips')[1]; g.yk=c.h('shin_l')[1]; g.st={}; g.plaits={}
    def wt(g,bs): return g.W[:,[g.c.bi[b] for b in ([bs] if isinstance(bs,str) else bs) if b in g.c.bi]].sum(1)
    def surf(g,p): return g.pt['surf'](p)
    def out(g,o,d,off=0.):
        """point on the body seen from far in direction d"""
        o,d=A(o,float),unit(d); s=g.surf(o+d*.5); s=g.surf(o+d*(max(0,(s-o)@d)+.02)); return s+d*off
    # ------------------------------------------------------------- skin
    def skinpaint(g,p,n,k):
        c,u,pt=g.c,g.u,g.pt; s=k.skin; r=mix(s,tint(s,g.earth,1.),g.ek); hd=step(c.h('head')[1]-.02*u,c.h('head')[1]+.02*u,p[:,1]); gl=.12+.05*nz(p,30,3)
        r=mix(r,tint(s,'#7e8068',1.),step(.0,.8,n[:,1]+.35*nz(p,14,g.seed+9))*.45); r=mix(r,mix('#4c4a2a','#5a3a26',np.clip(.5+nz(p,20,5),0,1)),step(.02,.42,nz(p,9,g.seed)+.12)*.42); r=mix(r,'#7a4434',step(.1,.5,nz(p,17,g.seed+7))*.30)      # cool on top, green-brown and warm patches
        no=step(.050,.010,dist(p,pt['nose'])/u); r=mix(r,tint(s,mix('#b0523c','#7a3048',.3+nz(p,60)),1.),no*g.red); vn=step(.035,.0,np.abs(nz(p,34,8,2)))*np.clip(no*1.3+.25*hd,0,1); r=mix(r,'#7a2a30',vn*.45*g.red*1.4); gl=gl+.12*no
        for e in 'lr':
            r=mix(r,tint(s,'#a0553c',1.),step(.050,.015,dist(p,pt['ear_'+e])/u)*.5); d=dist(p,pt['eye_'+e])/pt['eye_r_']; r=mix(r,mix('#4a2a2c','#3c3424',.5+nz(p,50)),step(2.6,1.15,d)*.62); r=mix(r,'#8a2c22',step(1.35,1.02,d)*.6); gl=gl+.3*step(1.4,1.05,d)
            for q in pt['knuckles_'+e]: r=mix(r,'#4a4a22',step(.016,.004,dist(p,q)/u)*.65)
            for q,dd,_ in pt['tips_'+e]: r=mix(r,'#1a120a',step(.014,.004,dist(p,q)/u)*.8)
            hw=c.h('hand_'+e); r=mix(r,'#3a2c16',step(.10,.02,dist(p,hw+(c.t('hand_'+e)-hw)*.8)/u)*np.clip(.35+1.1*nz(p,40,3),0,1)*.75)
        m=pt['mouth']; r=mix(r,'#5c2a26',step(.020,.008,np.hypot((p[:,0]-m[0])*.6,p[:,1]-m[1])/u)*step(g.ey[2]-.02,g.ey[2],p[:,2])*.45)
        r=mix(r,'#24140c',np.clip(step(-.02,-.35,k.cav)*.8+step(.75,.25,k.ao)*.2,0,.9)); r=mix(r,mix(col(g.earth),col('#e0c294'),.5),step(.15,.6,k.cav)*.25)
        for w,q in g.ws: r=mix(r,'#5a2c22',step(q*1.5,q*.5,dist(p,w))*.7)
        if g.skinx: r,gl=g.skinx(p,n,k,r,gl)
        return r,np.clip(gl,.06,.8)
    def trim(g,fn):
        """leave out skin that clothes cover (fn(V,w)->mask), but keep a band round every cut"""
        q=g.c.parts[0]; V,WW=q['V'],q['WW']; m=fn(V,lambda b:WW[:,[g.c.bi[x] for x in([b] if isinstance(b,str) else b)]].sum(1))
        for k in g.c.cuts: m&=~((np.abs((V-k['p'])@k['n'])<.026)&(dist(V,k['p'])<.12))
        F=q['F'][~m[q['F']].all(1)]; us=np.unique(F); mp=np.full(len(V),-1); mp[us]=np.arange(len(us)); q['F']=mp[F]
        for a in q:
            if isinstance(q[a],np.ndarray) and len(q[a])==len(V) and a!='F': q[a]=q[a][us]
    def thin(g,name,keep=.36):
        """cloth cut from the body is far too dense: collapse it, carry the joint weights over"""
        import fast_simplification as fs; from scipy.spatial import cKDTree; q=next(x for x in g.c.parts if x['name']==name); V,F=fs.simplify(q['V'].astype(np.float32),q['F'].astype(np.int32),1-keep); d,i=cKDTree(q['V']).query(V,k=3); w=1/(d+1e-5); W=(q['WW'][i]*w[...,None]).sum(1); q['WW']=W/W.sum(1)[:,None]; q['V'],q['F']=V.astype(float),F
    def cull(g,name,fn):
        """drop cloth that another layer hides: fn(points)->mask"""
        q=next(x for x in g.c.parts if x['name']==name); F=q['F'][~fn(q['V'])[q['F']].all(1)]; us=np.unique(F); mp=np.full(len(q['V']),-1); mp[us]=np.arange(len(us)); q['F']=mp[F]; q['V'],q['WW']=q['V'][us],q['WW'][us]
    def covered(g,legs=True,arms=.0):
        """torso under a top (sleeves cover `arms` of upper arm..hand), legs under trousers, feet in shoes"""
        c=g.c; ny=c.h('neck')[1]-.030*g.u; tl=['thigh_l','thigh_r','shin_l','shin_r','foot_l','foot_r']
        def f(V,w):
            m=(w(['hips','spine','chest'])>.90)&(V[:,1]<ny)
            if legs: m|=w(tl+['hips'])>.93
            for s in 'lr' if arms else '': a,b=c.h('uparm_'+s),c.h('hand_'+s); m|=(w(['uparm_'+s,'forearm_'+s])>.75)&(((V-a)@unit(b-a))/ln(b-a)<arms-.08)
            return m
        g.trim(f)
    # ------------------------------------------------------------- hat
    def hat(g,P=((0,0,0),(0,.45,-.03),(.05,.85,-.16),(.12,1.05,-.42)),L=.30,brim='roll',br=.0125,cols=('#7e1f18','#380b0b'),pw=.80,tip=.006,seed=None,fr=.036,bk=.018,crease=1.,patches=(),dents=1.,spring=(.30,.30,.75),nb=3,size=.13,hem='#1c0d0a',holes=1,extra=None,wide=1.):
        c,u=g.c,g.u; seed=g.seed if seed is None else seed; h=g.hv; E=g.ey; zf=h[(np.abs(h[:,1]-E[1]-.035*u)<.012*u)&(np.abs(h[:,0])<.03*u)][:,2].max(); zb=h[np.abs(h[:,1]-E[1]-bk*u)<.015*u][:,2].min()
        N=unit([0,zf-zb,-(fr-bk)*u]); O=V3(0,E[1]+(fr+bk)/2*u,(zf+zb)/2); ez=unit(V3(0,(fr-bk)*u,zf-zb)); q=h-O; s=np.abs(q@N)<.016*u; rz=(q[s]@ez).max(); a=np.abs(q@ez)/rz; t=s&(a<.93)&(((q@ez)>.018*u)|((q@ez)<-.055*u)); rx=np.percentile(np.abs(q[t][:,0])/np.sqrt(1-a[t]**2),93); hc=(q@N).max()+.006*u; g.hO,g.hN,g.hc,g.hrx,g.hrz,g.hz=O,N,hc,rx,rz,ez; pt_N=g.pt['N']
        C=[O+(V3(p[0],0,p[2])+N*p[1])*L for p in P]; m=28; S=spline(C,m); Tn=np.gradient(S,axis=0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; Tn[0]=N; Tn=gf1(Tn,1.2,axis=0,mode='nearest'); Tn[0]=N; Tn/=np.linalg.norm(Tn,axis=1)[:,None]; uu=np.linspace(0,1,m); n=32; an=np.linspace(0,2*np.pi,n,endpoint=False)
        kap=np.gradient(Tn,axis=0); kn=np.linalg.norm(kap,axis=1); kn=gf1(kn/(kn.max()+1e-9),1.); hh=(S-O)@N; sk=np.sqrt(np.clip(1-(hh/hc)**2,0,1))*step(hc*1.05,hc*.9,hh); V=[]; off=.007*u; cs=np.c_[np.sin(an),np.cos(an)]
        for j in range(m):
            t_=Tn[j]; X=unit(V3(1,0,0)-t_*t_[0]); Z=np.cross(X,t_); f=1-uu[j]**pw; bx=max(rx*sk[j]+off,rx*f*wide+tip); bz=max(rz*sk[j]+off,rz*f*wide+tip); inn=unit(kap[j]) if kn[j]>.02 else X; side=np.clip((cs[:,:1]*X+cs[:,1:]*Z)@inn,-1,1)
            fold=1-crease*kn[j]*(.12+.42*np.clip(side,0,1))*abs(math.sin(uu[j]*21+seed))**.7; dn=1+dents*(.24*fbm(np.c_[cs*1.1,np.full(n,uu[j]*4.5)]+seed*3.3,2)-.17*np.clip(1-np.abs(fbm(np.c_[cs*1.3+uu[j]*1.5,np.full(n,uu[j]*3.4)]+seed*5.1,2))*5,0,1))*min(1,uu[j]*5+.15)*(1 if hh[j]>hc else .55)
            V.append(S[j]+(cs[:,:1]*X*bx+cs[:,1:]*Z*bz)*(fold*dn)[:,None])
        V=A(V)
        for _ in range(4): q=V.reshape(-1,3); sp=g.surf(q); Nn=pt_N(q); d=((q-sp)*Nn).sum(1); ax_=O+((q-O)@N)[:,None]*N; dr=q-ax_; dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-9; bad=(np.linalg.norm(q-sp,axis=1)<.05)&(d<.0055*u)&((q-O)@N<hc); V=(q+dr*(np.where(bad,.0065*u-d,0))[:,None]).reshape(V.shape)
        g.hV=V; base=V[0]; Bd=(base-O)/np.linalg.norm(base-O,axis=1)[:,None]; g.hBd=Bd
        c.bone('hat','head',O+N*hc*.2,O+N*hc*.95,.07*u,skin=False); prv='hat'; ix=np.linspace(int(np.argmax(hh>hc*.95)),m-1,nb+1).astype(int); bn=['hat']
        for j in range(nb): c.bone(f'hat{j+1}',prv,S[ix[j]],S[ix[j+1]],.05*u*(1-.25*j),spring=(spring[0]*(1-.18*j),spring[1],spring[2]),skin=False); prv=f'hat{j+1}'; bn.append(prv)
        g.hb=bn; g.htip=(S[-1],Tn[-1]); ca,cb=cols; gsd=seed; yb=lambda p:(p-O)@N
        uu_=lambda p:np.clip(yb(p)/(L*.8),0,1)
        def paint(p,n_,k):
            r=tint(photo(p,n_,'cloth_red_felt',size),ca,.92); r=mix(r,cb,np.clip(.42+1.1*nz(p,7,gsd),0,1)*.8); r=mix(r,'#c89078',step(.16,.65,k.cav+.2*nz(p,30,gsd))*.30); r=mix(r,hem,np.clip(step(.040*u,.0,yb(p)+.02*u*nz(p,18,gsd))*.65+step(-.02,-.45,k.cav)*.75,0,.9)); r=mix(r,'#6a5a44',step(.15,.5,nz(p,11,gsd+3)+.35*n_[:,1])*.34); r=mix(r,r*A([.52,.55,.60]),np.clip(.30+1.3*nz(p,4.5,gsd+8),0,1)); r=mix(r,tint(photo(p,n_,'mud_floor',.2),'#3a2a1c',.7),step(.12,.5,nz(p,9,gsd+12)-.8*(uu_(p)-.25))*.6); r=mix(r,'#0c0605',step(.55,.62,nz(p,26,gsd+6))*holes); gl_=np.full(len(p),.06)
            return extra(p,n_,k,r,gl_) if extra else (r,gl_)
        g.hpaint=paint; c.mesh('hat',grid(V),paint,bones=bn,p=5,bump=FO(.0040,20,gsd,.6),dens=1.1); ar=lambda x:np.broadcast_to(x,n)[:,None]; w=1+.35*fbm(np.c_[cs*2,an*0]+seed,2)
        if brim=='roll': b=[(np.cos(t_)*br*w+br*.15,np.sin(t_)*br*1.35*w) for t_ in np.linspace(-np.pi/2-.6,np.pi*1.2,9)]
        elif brim=='cuff': q_=br*3.1*w; b=[(-.002,-.004*w),(.003*w,-.008*w),(.008*w,-.002*w),(.009*w,q_*.5),(.007*w,q_),(.001*w,q_+.004),(-.004*w,q_*.9),(-.002*w,q_*.4)]
        else: f=br*2.6*w; wv=.010*np.sin(an*3+seed)+.006*np.sin(an*5+seed*2); b=[(-.003,.012*w),(0,-.003*w),(f*.5,-.006+wv*.5),(f,-.012+wv),(f*1.04,-.008+wv),(f*.55,.001+wv*.5),(.006*w,.012*w)]
        c.mesh('hatrim',grid([base+Bd*ar(x)+N*ar(y) for x,y in b]),paint,rigid='hat',dens=1.1,bump=FO(.0025,26,gsd,1.))
        for i,(a_,u_,sz,co) in enumerate(patches): g.patch(f'hp{i}',a_,u_,sz,co,i)
        g.rimpt=lambda ang:O+V3(math.sin(ang)*rx*1.05,0,0)+ez*math.cos(ang)*rz*1.05
    def hatp(g,a,uu):
        """points on the hat: a = angle in degrees from the front towards its left, uu 0 rim..1 tip -> P,N"""
        V=g.hV; m,n=V.shape[:2]; j=np.clip(np.asarray(uu,float)*(m-1),0,m-1.001); i=(np.asarray(a,float)/360*n)%n; j0,i0=j.astype(int),i.astype(int); f,h=(j-j0)[...,None],(i-i0)[...,None]; w=lambda J,I:V[np.clip(J,0,m-1),I%n]; P=(w(j0,i0)*(1-h)+w(j0,i0+1)*h)*(1-f)+(w(j0+1,i0)*(1-h)+w(j0+1,i0+1)*h)*f; N=np.cross(w(j0,i0+1)-w(j0,i0),w(j0+1,i0)-w(j0,i0)); return P,N/(np.linalg.norm(N,axis=-1)[...,None]+1e-9)
    def patch(g,name,a,uu,sz,co,seed=0,tex='cloth_tweed'):
        """a sewn-on patch with thread stitches, lying on the hat"""
        rg=np.random.default_rng(seed+g.seed); P0,_=g.hatp(a,uu); P1,_=g.hatp(a,uu+.03); ku=sz/ln(P1-P0)*.03; Pa,_=g.hatp(a+4,uu); ka=sz/ln(Pa-P0)*4; t=np.linspace(-1,1,6); jit=rg.normal(0,.12,(6,6,2)); U_,A_=np.meshgrid(t,t,indexing='ij'); Q,Nn=g.hatp(a+ka*(A_+jit[...,0]),uu+ku*(U_*.9+jit[...,1])); V=Q+Nn*.0030; V2=Q-Nn*.001
        M=grid(V,False); e=[(0,i) for i in range(6)]+[(i,5) for i in range(1,6)]+[(5,i) for i in range(4,-1,-1)]+[(i,0) for i in range(4,0,-1)]; Eo,Ei=A([V[i] for i in e]),A([V2[i] for i in e]); M+=grid([Ei,Eo]); g.c.mesh(name,M,CL(tex,co,.07,wear=.5,hem=-1,seed=seed),bones=g.hb,p=5,dens=1.2); S=[]; mid=V[2:4,2:4].mean((0,1)); nn=Nn[2,2]
        for q in Eo: d=unit(mid-q); S.append([q-d*.0042,q+nn*.0016,q+d*.0045])
        g.c.mesh(name+'_st',tubes(S,[.0009,.0011,.0009],3),FLAT('#1c140e','#3a2c1c',.05),bones=g.hb,p=5,dens=.6)
    def under(g,kind):
        """the secret under the hat, sitting on the bald crown"""
        o=g.hO+g.hN*(g.hc-.006); s=lambda r,sy=1.:sphere('x',r,9,7,sy).move(0,-r*(1-sy)*0,0); w=lambda cc:CL('fur_wool',cc,.03,hem=-1); M,pa={'coins':(s(.022,.8),LEA('#6a4a2c')),'gem':(lathe('x',[(.002,0),(.017,.014),(.012,.022),(.001,.023)],7),lambda p,n,k:(mix('#1c7a5a','#a0f0c0',np.clip(n[:,1]*.6+.3,0,1)),.7)),'wool':(s(.020),w('#a01c18')),'flask':(box('x',.030,.038,.014,.004),FLAT('#8a8f94','#4c4a48',.5)),'apple':(s(.020,.9),FLAT('#9c1c14','#8a8a24',.35,20)),'map':(T([(-.03,.008,0),(.03,.008,0)],.008,8),CL('cloth_linen','#c0a468',.05,hem=-1)),'pear':(lathe('x',[(.004,0),(.016,.008),(.014,.022),(.007,.034),(.002,.040)],9),FLAT('#0c0a0e','#2a2030',.5)),'bun':(s(.022,.6),FLAT('#a0662c','#5a2c10',.2,30)),'nugget':(s(.015,.8),FLAT('#d8a028','#6a3c08',.6,90)),'mouse':(M_(s(.017,.75),T([(0,.006,-.016),(.012,.003,-.028),(.022,.002,-.018)],[.0022,.0016,.0006],4)),w('#8a7a68'))}[kind]; R=ortho(g.hN,(1,0,0)); g.c.mesh('secret',M.map(lambda v:o+v@R.T),pa,rigid='head',dens=.8)
    # ------------------------------------------------------------- hair and beard of roots
    def push(g,P,m=.006,mb=.016):
        s=P.shape; q=P.reshape(-1,3); sp=g.surf(q); N=g.pt['N'](q); d=((q-sp)*N).sum(1); mg=np.where(q[:,1]<g.c.h('neck')[1]+.01,mb,m); near=np.linalg.norm(q-sp,axis=1)<.06; q=q+N*(np.where(near,np.clip(mg-d,0,.05),0))[:,None]; return q.reshape(s)
    def grow(g,P0,D0,L,n=8,grav=.35,kink=.25,m=.006,mb=.016):
        P0,V=A(P0,float),A(D0,float); L=np.broadcast_to(L,(len(P0),)); P=[P0]
        for j in range(n-1): V=V*.8+A([0,-1.,0])*grav+g.rg.normal(0,kink,V.shape); V/=np.linalg.norm(V,axis=1)[:,None]; P.append(g.push((P[-1]+V*(L/(n-1))[:,None])[None],m,mb)[0])
        return np.stack(P,1)
    def hair(g,n=36,L=.13,r=.0040,ang=(104,256),front=8,frontL=.7,kink=.28,paint=None,grav=.33,fork=.5,rise=0.,spring=(.25,.3,.8),low=.0):
        """straggly roots growing out from under the hat"""
        c,u,rg=g.c,g.u,g.rg; g.rootp=paint=paint or ROOT(seed=g.seed); a=np.radians(rg.uniform(ang[0],ang[1],n)); a=np.r_[a,np.radians(rg.uniform(62,80,front)*np.where(np.arange(front)%2,1,-1))]; ez=g.hz
        D=np.sin(a)[:,None]*V3(1,0,0)+np.cos(a)[:,None]*ez; Q=g.hO+np.sin(a)[:,None]*V3(g.hrx,0,0)+np.cos(a)[:,None]*ez*g.hrz-g.hN*(rg.uniform(-.004,.030,len(a))[:,None]+low)*u; Q=g.surf(Q)-D*.004; l=L*rg.uniform(.55,1.25,len(a)); l[n:]*=frontL
        P=g.grow(Q,D*.9+V3(0,rise-.2,0)+rg.normal(0,.2,Q.shape),l,8,grav,kink); R=r*u*rg.uniform(.55,1.35,len(a))[:,None]*A([1,1,.95,.85,.72,.55,.36,.10]); M=tubes(P,R,4); k=rg.random(len(a))<fork*.6; Pk=P[k]
        if len(Pk): Q2=Pk[:,3]; M+=tubes(g.grow(Q2,(Pk[:,4]-Q2)/(np.linalg.norm(Pk[:,4]-Q2,axis=1)[:,None]+1e-9)+rg.normal(0,.7,Q2.shape),l[k]*.45,5,grav,kink),R[k][:,3:]*.7,3)
        bs=['head']
        for nm,x,z in (('hair_l',.075,-.01),('hair_r',-.075,-.01),('hair_b',0,-.085)): o=V3(x*u,g.ey[1]-.01*u,g.hO[2]+z*u); c.bone(nm,'head',o,o+V3(x*.3,-max(L*.9,.05),z*.3),.05*u,spring=spring,skin=False); bs.append(nm)
        c.mesh('hair',M,paint,bones=bs,p=4,dens=.9)
    def brows(g,L=.030,n=11,r=.0021,up=.4,out=.8,paint=None,h=.020,droop=.1):
        u,rg=g.u,g.rg; P0,D=[],[]
        for s in (1,-1):
            for i in range(n): t=i/(n-1); q=g.surf(V3(s*(g.ex+(t-.45)*.040*u),g.ey[1]+(h+.004*rg.random())*u,g.ey[2]+.06*u)); P0.append(q-V3(0,0,.002)); D.append(V3(s*(out*(t+.15)),up+.3*rg.random(),.75))
        P=g.grow(P0,A(D),L*u*rg.uniform(.6,1.3,len(P0)),5,droop,.16,.003); g.c.mesh('brows',tubes(P,r*u*A([1,1,.8,.5,.1]),4),paint or g.rootp,rigid='head',dens=.8)
    def stache(g,L=.07,n=8,r=.0030,out=.8,down=.5,paint=None,kink=.14,sweep=.0):
        u,rg=g.u,g.rg; m=g.pt['mouth']; P0,D=[],[]
        for s in (1,-1):
            for i in range(n): t=i/(n-1); q=g.surf(V3(s*(.004+.024*t)*u,m[1]+(.016-.006*t)*u,m[2]+.05*u)); P0.append(q-V3(0,0,.002)); D.append(V3(s*(out*(.5+.6*t)),-down+sweep*t,.75))
        P=g.grow(P0,A(D),L*u*rg.uniform(.7,1.15,len(P0)),7,.22,kink,.007,.022); g.c.mesh('stache',tubes(P,r*u*A([1,1.1,1,.85,.65,.4,.1]),4),paint or g.rootp,bones=['head','jaw'],p=4,dens=.9)
    def plait(g,name,P,r,turns=5,taper=.35,tuft=1.,tie='#6a5a3a',parent='head',nb=3,spring=(.28,.3,.85),paint=None,sub=2,drape=.022,ring=False,wild=.12):
        """a braid of roots along world points P: 3 strands of `sub` tubes each, loose ends, a tie"""
        c,rg=g.c,g.rg; n=turns*5+1; C=spline(P,n)
        for _ in range(3 if drape else 0): C=g.push(C[None],drape*.6,drape)[0]; C[1:-1]=.25*C[:-2]+.5*C[1:-1]+.25*C[2:]
        Tn=np.gradient(C,axis=0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; X=np.cross(Tn,[0,0,1.])+1e-6; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(X,Tn); ph=np.linspace(0,turns*np.pi,n); tp=np.linspace(1,1-taper,n); S=[]
        for k in range(3):
            a=ph+k*2*np.pi/3; Q=C+(X*np.sin(a)[:,None]*.62+Y*(np.sin(2*a)*.40)[:,None])*(r*tp)[:,None]
            for j in range(sub): b=2*np.pi*j/sub+ph*.8; S.append(Q+(X*np.cos(b)[:,None]+Y*np.sin(b)[:,None])*(r*.24*tp)[:,None]*(1+.2*rg.normal()))
        M=tubes(S,r*.42*tp,4); e,t=C[-1],unit(C[-1]-C[-4]); m=10; M+=tubes(g.grow(np.repeat(e[None],m,0)-t*r*.4+rg.normal(0,r*.22,(m,3)),t*1.2+rg.normal(0,.35,(m,3)),r*3.6*tuft*rg.uniform(.6,1.25,m),5,.15,.2,.004,.014),r*.20*A([1,1.1,.9,.6,.08]),4)
        if wild: i=rg.integers(1,n-2,int(turns*3.5)); M+=tubes(g.grow(C[i],Tn[i]*.5+rg.normal(0,.8,(len(i),3)),r*2.2*rg.uniform(.5,1.4,len(i)),5,.12,.35,.004,.014),r*wild*A([1,1,.8,.5,.1]),3)
        pr=parent; bn=[parent]; ix=np.linspace(0,n-1,nb+1).astype(int)
        for j in range(nb): c.bone(f'{name}{j}',pr,C[ix[j]],C[ix[j+1]],r*1.3,spring=(spring[0]*(1-.2*j),spring[1],spring[2]),skin=False); pr=f'{name}{j}'; bn.append(pr)
        c.mesh(name,M,paint or g.rootp,bones=bn[1:],p=5,dens=.9); g.plaits[name]=(C,Tn,pr)
        if tie: w=r*tp[-1]*1.02; k_=ringm(e-t*r*.5,t,w*.86,w*.38,14,6) if ring else M_(*[ringm(e-t*(r*.35+j*w*.34),t+rg.normal(0,.08,3),w*.80,w*.24,12,5) for j in range(3)]); c.mesh(name+'_tie',k_,IRON(tie) if ring else CL('rope',tie,.02,hem=-1),rigid=pr,dens=.8)
    def chin(g): h=g.hv; m=g.pt['mouth']; q=h[(np.abs(h[:,0])<.02*g.u)&(h[:,1]<m[1]-.012*g.u)&(h[:,2]>g.ey[2]-.02*g.u)]; return q[np.argmax(q[:,2]-.35*q[:,1])]
    def beard(g,braids,n=21,rows=3,r=.0044,paint=None,cover=1.,wide=1.,low=0.,**k):
        """roots from cheeks and chin gather into the braids. braids=[dict(P=[(x,down,z)..] in head units from the chin, r=, ...)]"""
        c,u,rg=g.c,g.u,g.rg; ch=g.chin(); paint=paint or g.rootp; B=[]; nm=lambda i:f'beard{i}_' if len(braids)>1 else 'beard'
        for i,b in enumerate(braids): b=dict(b); P=[ch+V3(x,-d,z)*u for x,d,z in b.pop('P')]; b.setdefault('parent','jaw'); rr=b.pop('r',.020)*u; g.plait(nm(i),P,rr,paint=paint,**{**k,**b}); B.append((g.plaits[nm(i)][0],rr))
        S=[]; zc=g.hO[2]+.01*u; my=g.pt['mouth'][1]
        for row in range(rows):
            for s in np.linspace(-1,1,n):
                a=s*math.radians(88)*wide; w=abs(s); y=ch[1]-(.006+low)*u+w**1.6*(.050*u)+row*(.014+.012*w)*u*cover-(.012*u if row==0 else 0)+rg.normal(0,.0025)*u
                if abs(math.sin(a))*.09<.036 and y>my-.016*u: y=my-.016*u-rg.random()*.008*u
                q=g.surf(V3(0,y,zc)+V3(math.sin(a),-.25 if row==0 else 0,math.cos(a))*.13*u); nn=g.pt['N'](q); C,rr=min(B,key=lambda z:abs(z[0][0][0]-q[0])+.3*abs(z[0][0][2]-q[2])); e=C[1]+rg.normal(0,rr*.33,3); dn=ln(e-q); m1=q+nn*(.010+.004*rg.random())*u+V3(0,-dn*.18,0); m2=q*.40+e*.60+nn*.012*u+V3(0,-dn*.06,.008*u)+rg.normal(0,.003*u,3); S.append(spline([q-nn*.003*u,m1,m2,e,C[3]],7))
        S=A(S); S[:,1:6]=g.push(S[:,1:6],.005,.012); R=r*u*rg.uniform(.7,1.35,len(S))[:,None]*A([.8,1.05,1.05,1,.9,.75,.35]); c.mesh('beardroots',tubes(S,R,4),paint,bones=['jaw','head']+[nm(i)+'0' for i in range(len(braids))],p=5,dens=.9)
    # ------------------------------------------------------------- clothes
    def top(g,name,paint,sleeve=.95,hem=None,off=.008,neck=0.,push=None,front=None,**k):
        c=g.c; hem=g.yh if hem is None else hem; ny=c.h('neck'); nd=unit(c.t('neck')-ny); sl=sleeve if np.ndim(sleeve) else (sleeve,sleeve)
        def reg(p,n,w):
            r=np.minimum(p[:,1]-hem,(.022+neck)*g.u-(p-ny)@nd)
            for s,e in zip('lr',sl): a,b=c.h('uparm_'+s),c.h('hand_'+s); t=((p-a)@unit(b-a))/ln(b-a); r=np.where(w(['uparm_'+s,'forearm_'+s,'hand_'+s])>.35,np.minimum(r,(e-t)*ln(b-a)),r)
            r=np.minimum(r,(.45-w(['thigh_l','thigh_r','head','jaw']))*.1); return np.minimum(r,front(p)) if front else r
        k.setdefault('bump',FO(s=g.seed)); dress(c,name,reg,off=off,paint=paint,push=push,**k); g.thin(name)
    def trousers(g,paint,y0=None,off=.008,name='trousers',puff=.010,top_=None,**k):
        c=g.c; y0=c.h('foot_l')[1]+.015 if y0 is None else y0; yt=g.yw+.02 if top_ is None else top_; dress(c,name,lambda p,n,w:np.minimum(yt-p[:,1],np.minimum(p[:,1]-y0-.006*np.sin(p[:,0]*90),(w(['hips','thigh_l','thigh_r','shin_l','shin_r','spine','foot_l','foot_r'])-.5)*.1)),off=off,push=lambda p,n:puff*(np.exp(-((p[:,1]-(g.yk-.02))/.035)**2)+.5*np.clip(noise3(p*38),0,1)),paint=paint,**{'bump':FO(s=g.seed+1),**k}); g.thin(name)
    def hull(g,y,n=48,band=.018,mono=None):
        tv=g.tv; cz=float(g.cy(y)); q=tv[np.abs(tv[:,1]-y)<band]; a=np.arctan2(q[:,0],q[:,2]-cz); R=np.zeros(n); np.maximum.at(R,((a/(2*np.pi)*n).round().astype(int))%n,np.hypot(q[:,0],q[:,2]-cz)); w=np.where(R>0)[0]; R=np.interp(np.arange(n),np.r_[w-n,w,w+n],np.tile(R[w],3)); R=gf1(R,1.4,mode='wrap'); return cz,np.maximum(R,mono) if mono is not None else R
    def shell(g,name,ys,paint,off=.012,flare=0.,fold=.006,nf=7,ang=None,th=.005,bones=('hips','thigh_l','thigh_r','spine','chest'),seed=0,rag=0.,mono=True,p=2.5,bump=None,**k):
        """cloth ring round the body outline from ys[0] down to ys[1]; ang=(a0,a1) for an open one (apron, coat tails). front = 0, its left = 90"""
        n=48; m=max(3,int((ys[0]-ys[1])/.021)+1); a=np.arange(n)/n*2*np.pi; R=None; V=[]; rg=np.random.default_rng(seed+g.seed); f1=fbm(np.c_[np.sin(a)*1.7,np.cos(a)*1.7,a*0]+seed*2.3,2); jag=rg.uniform(0,1,n)*rag
        for j,y in enumerate(np.linspace(ys[0],ys[1],m)): cz,R=g.hull(y,n,mono=R if mono else None); t=j/(m-1); w=fold*(.25+.75*t)*(np.sin(a*nf+seed+1.2*np.sin(a*2+seed)+2*t)+1.6*f1); rr=R+off+flare*t**1.4+np.maximum(w,-off*.6); V.append(np.stack([np.sin(a)*rr,y-jag*(1 if j==m-1 else .4 if j==m-2 else 0),cz+np.cos(a)*rr],1))
        V=A(V)[::-1]; close=True
        if ang is not None: i0,i1=[int(round(x/360*n)) for x in ang]; V=V[:,[i%n for i in range(i0,i1+1)]]; close=False
        dN=V-np.stack([np.zeros(V.shape[:2]),V[...,1],g.cy(V[...,1])],-1); dN/=np.linalg.norm(dN,axis=2)[...,None]; I=V-dN*th; M=M_(grid(V,close),grid(I,close,True),grid([I[0],V[0]],close),grid([V[-1],I[-1]],close))
        if not close: M+=grid([V[:,0],I[:,0]],False); M+=grid([I[:,-1],V[:,-1]],False)
        g.c.mesh(name,M,paint,bones=list(bones),p=p,crease=70,bump=bump or FO(.004,16,seed),**k); return V
    def belt(g,y=None,h=.026,paint=None,off=.018,buckle='#8a7440',bs=.020,name='belt'):
        y=g.yw-.005 if y is None else y; V=g.shell(name,(y+h/2,y-h/2),paint or LEA('#3c2616'),off=off,fold=.0,th=.007,mono=False,bones=('hips','spine')); o=V[1,0]+V3(0,0,.003); w,b=bs,bs*.85; g.c.mesh(name+'_b',tubes([[o+V3(x0,y0,0),o+V3((x0+x1)/2,(y0+y1)/2,.001),o+V3(x1,y1,0)] for x0,y0,x1,y1 in ((-w,b,w,b),(w,b,w,-b),(w,-b,-w,-b),(-w,-b,-w,b),(0,b,0,-b))],bs*.18,5),IRON(buckle,'#3a2412',.3,.5),bones=['hips','spine'],p=2.5,dens=.7)
    def loop(g,pts,w,th,paint,name,off=.012,bones=('hips','spine','chest'),n=40):
        """strap lying on the body through the given points (closed ring)"""
        P=spline([V3(*q) for q in pts]+[V3(*pts[0])],n+1)[:-1]; ce=P.mean(0); P=gf1(A([g.out(ce+(q-ce)*.3,q-ce) for q in P]),1.1,axis=0,mode='wrap'); N=g.pt['N'](P); ce=P.mean(0); N=gf1(np.where(((P-ce)*N).sum(1)[:,None]<0,-N,N),1.5,axis=0,mode='wrap'); N/=np.linalg.norm(N,axis=1)[:,None]; Tn=np.roll(P,-1,0)-np.roll(P,1,0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; B=np.cross(N,Tn); q=P+N*off
        S=[q-B*w/2,q-B*w/2+N*th,q+B*w/2+N*th,q+B*w/2,q-B*w/2]; fl=np.cross(S[1][1]-S[1][0],S[2][0]-S[1][0])@N[0]<0; g.c.mesh(name,grid(S,flip=fl),paint,bones=list(bones),p=3,dens=.8); return q,N
    def baldric(g,paint,sd=1,w=.020,off=.016,name='baldric',y=None):
        """strap from the shoulder (sd=1 its right shoulder) to the opposite hip; returns the place at the hip"""
        c=g.c; sh=c.h('chest')*.35+c.h('neck')*.65; y=g.yw-.005 if y is None else y; hz=float(g.cy(y)); s=-sd*.045*g.u; return g.loop([(s,sh[1]+.05,sh[2]),(sd*.0,(sh[1]+y)/2,hz+.12),(sd*.12,y,hz),(sd*.0,(sh[1]+y)/2,hz-.12)],w,.004,paint,name,off,n=44)
    def shoes(g,paint,s=1.,point=.5,curl=.6,cuff=.022,wide=1.,name='shoe',tris=850,bump=None):
        c=g.c
        for sd in 'lr':
            fv=g.X[g.bv][g.wt('foot_'+sd)[g.bv]>.55]; a=c.h('foot_'+sd); f=unit((c.t('foot_'+sd)-a)*[1,0,1]); x=unit(np.cross([0,1,0],f)); o=a*[1,0,1]; q=(fv-o)@np.stack([x,V3(0,1,0),f],1); z0,z1=q[:,2].min(),q[:,2].max(); fr=q[q[:,2]>z1*.35][:,0]; cx=(fr.max()+fr.min())/2; w=np.ptp(fr)/2*wide*s; h=a[1]
            def sdf(p,o=o,x=x,f=f,z0=z0,z1=z1,w=w,cx=cx,h=h):
                l=np.stack([(p-o)@x,p[:,1],(p-o)@f],1); d=chain(l,[(0,h*.42,z0+w*.75),(cx*.5,h*.45,(z0+z1)*.4),(cx,w*.62,z1*.62),(cx*.9,w*.56,z1*.95)],[w*.80,w*.80,w*1.0,w*.82],.02); d=smin(d,chain(l,[(cx*.9,w*.50,z1*.98),(cx*.7,w*(.45+.5*curl),z1+w*(.5+1.*point)),(cx*.6,w*(.6+1.9*curl),z1+w*(.6+1.5*point))],[w*.62,w*.34,w*.14],.012),.018); d=smin(d,cap(l,(0,h*.5,0),(0,h+cuff,0),w*.72,w*.80),.016); d=smin(d,smax(np.abs(np.hypot(l[:,0],l[:,2])-w*.80)-.004,np.abs(l[:,1]-h-cuff)-.006,.005),.006); d=smax(d,-l[:,1]+.0005,.004); return np.minimum(d,smax(smax(d-.0035,l[:,1]-.0075,.002),-l[:,1]+.0003,.002))
            c.part(f'{name}_{sd}',sdf,o+V3(-.13,0,-.13),o+V3(.13,h+cuff+.03,.20),.0055,tris,paint,bones=['foot_'+sd,'shin_'+sd],flesh=False,p=6,bump=bump)
    def hipR(g,a,y=None,off=.02):
        """a place on the belt line: angle a (0 front, 90 its left) -> point, frame"""
        y=g.yw if y is None else y; cz,R=g.hull(y); t=math.radians(a); D=V3(math.sin(t),0,math.cos(t)); r=np.interp(a%360,np.arange(49)*7.5,np.r_[R,R[0]]); return V3(0,y,cz)+D*(r+off),ortho((0,1,0),np.cross([0,1,0],D))
    def sack(g,name,a,y=None,off=.026,size=(.055,.065,.026),paint=None,flap='#3a2616',place=None):
        """satchel hanging at the belt angle a"""
        c=g.c; w,h,d=size; o,R=place or g.hipR(a,y,off); e=max(w,h,d)*1.4+.02; ctr=o-R[:,1]*h*.58; c.bone(name,'hips',o,o-R[:,1]*h,.03,spring=(.30,.3,.9),skin=False)
        def sdf(p): q=to_local(p,o,R); return np.linalg.norm(np.maximum(np.abs(q-[0,-h*.58,d*.5])-A([w*.74,h*.46,d*.30]),0),axis=1)-.009+.004*noise3(q*45)
        c.part(name,sdf,ctr-e,ctr+e,.006,420,paint or CL('leather_old','#6a4a2c',.12,hem=-1),rigid=name,flesh=False,dens=.9); fl=[[o+R@V3(x*w*(.98-.35*max(0,t-.6)/.4),.012-h*.66*max(0,t-.18),d*.5+(d*.42+.012)*min(1,t*2.2+.12)*(1 if t>0 else -.8)+.003*math.sin(x*3)) for x in np.linspace(-1,1,7)] for t in np.linspace(1,0,7)]
        c.mesh(name+'_f',M_(grid(fl,False),grid(fl,False,True)),LEA(flap) if isinstance(flap,str) else flap,rigid=name,dens=.9); c.mesh(name+'_k',sphere('x',.006,7,5).map(lambda v:o+R@V3(0,-h*.60,d+.012)+v),IRON('#8a7440','#3a2412',.3),rigid=name,dens=.6)
    def hang(g,name,a,m,paint,y=None,off=.022,parent='hips',L=.08,sp=(.25,.25,1.),roll=0,place=None):
        """something hanging from the belt: mesh in local space, y up, z outwards, origin at the belt"""
        o,R=place or g.hipR(a,y,off); R=R@R3(0,0,roll); g.c.bone(name,parent,o,o-V3(0,L,0),.02,spring=sp,skin=False); g.c.mesh(name,m.map(lambda v:o+v@R.T),paint,rigid=name,dens=.85); return o,R
    def hold(g,name,m,paint,sd='r',slide=0.,roll=0.,dens=1.,flip=False):
        """mesh with y along the handle (thumb side up), x towards the knuckles = striking side"""
        o,ax,f=g.c.grip(sd); ax=-ax if flip else ax; R=ortho(ax,f)@R3(0,roll,0); g.c.mesh(name,m.map(lambda v:o+(v+V3(0,slide,0))@R.T),paint,rigid='hand_'+sd,dens=dens); return o,R
    def finish(g,cuts=True,**st):
        g.st=st
        if cuts: g.c.std_cuts()
        biped_clips(g.c,**st)
# ================================================================ tools
def hammer(g,L=.20,hw=.028,hl=.075,wood='#6e4e2c',iron='#5c5a58',sd='r',kind='sledge',r=.0088,slide=0.,roll=0.,hp=None,wraps=True,tail=.055):
    y=L; B=lambda *a,x=0:box('x',*a,center=True).move(x,y,0); g.hold('haft',T([(0,-tail,0),(0,0,0),(.002,L*.6,0),(0,L+hw*.7,0)],[r*1.12,r,r*.95,r*1.05],8),WOOD(wood,'#22150c',g.c.grip(sd)[1]),sd,slide,roll)
    if kind=='sledge': m=M_(B(hl,hw*1.35,hw*1.35,.005),B(.010,hw*1.6,hw*1.6,.004,x=hl/2-.004),B(.010,hw*1.6,hw*1.6,.004,x=-hl/2+.004))
    elif kind=='claw': m=M_(T([(-.012,y,0),(.040,y,0)],[hw*.42,hw*.5],8),T([(.036,y,0),(.050,y,0)],hw*.66,10),T([(-.010,y,.004),(-.040,y+.004,.007),(-.062,y-.014,.009)],[.010,.007,.002],6),T([(-.010,y,-.004),(-.040,y+.004,-.007),(-.062,y-.014,-.009)],[.010,.007,.002],6),T([(0,y-.014,0),(0,y+.012,0)],hw*.46,8))
    elif kind=='mallet': m=T([(-hl/2,y,0),(-hl/2+.004,y,0),(hl/2-.004,y,0),(hl/2,y,0)],[hw*.92,hw,hw,hw*.92],14)
    else: a=(np.arange(4)-1.5)*hw*.36; m=M_(B(hl*.9,hw*1.5,hw*1.5,.003),spikes([(hl*.45,y+i,j) for i in a for j in a],[(1,0,0)]*16,.007,.0045,n=4,jit=0))
    g.hold('hhead',m,hp or IRON(iron,'#5a3016',.40,.42),sd,slide,roll)
    if wraps: g.hold('hwrap',M_(*[ringm((0,.030+.006*i,0),(0.1*(-1)**i,1,0),r*.95,.0032,8,4) for i in range(4)],*[ringm((0,y-hw*.95-.005*i,0),(.12*(-1)**i,1,.05),r*.95,.003,8,4) for i in range(3)]),LEA('#3a2416'),sd,slide,roll,.7)
def blade(L,w,th=.0035,tip=.35,curve=0.,back=0.):
    """knife blade: y up, edge towards +x"""
    U=np.linspace(0,1,9); e=[(w*(.5 if u<1-tip else .5*(1-((u-1+tip)/tip)**1.8))+curve*u*u,u*L) for u in U]; return slab(e+[(-w*.5*(1-back*u)+curve*u*u if u<.98 else e[-1][0]-.0005,u*L) for u in U[::-1]],th)
def STEEL(b='#8a8c8c',bl=0.,rust=.25):
    def f(p,n,k): r=c_metal(p,n,b,'#6a3a1a',rust,3); r=mix(r,'#c8ccd0',step(.15,.6,k.cav)*.6); r=blood(r,p,step(.1,.4,nz(p,22,5)+bl-.35)*(bl>0)); return r,np.full(len(p),.5)
    return f
def knife(g,name='knife',L=.15,w=.024,sd='r',hand='#5a3a20',steel=None,tip=.4,curve=.0,roll=0.,flip=False,th=.0035,ext=None):
    g.hold(name+'_h',M_(T([(0,-.045,0),(0,-.040,0),(0,0,0),(0,.034,0)],[.006,.0098,.0082,.0090],8),box('x',.030,.006,.014,.002,center=True).move(0,.037,0)),WOOD(hand,'#1c100a',g.c.grip(sd)[1]),sd,0,roll,1.,flip); m=blade(L,w,th,tip,curve).move(0,.038,0); g.hold(name,M_(m,ext) if ext else m,steel or STEEL(),sd,0,roll,1.2,flip)
def crossbow(g,L=.24,span=.22,sd='r',wood='#5a3c22',iron='#56524e',bolt='wood',bow='iron'):
    """barrel along the forearm (x), up = thumb side (y)"""
    s=span/2; bx=lambda x,*a:box('x',*a,center=True).move(*x); g.hold('stock',M_(bx((L*.18,.030,0),L,.020,.022,.004),bx((-L*.30,.018,0),L*.42,.034,.018,.006),T([(0,-.045,0),(.004,-.010,0),(0,.025,0)],[.0085,.009,.010],8),bx((L*.30,.042,0),L*.5,.004,.007)),WOOD(wood,'#1e120a',g.c.grip(sd)[2]),sd)
    x=L*.62; B=[(x-.050,.034,-s),(x-.022,.036,-s*.72),(x,.034,-s*.3),(x+.004,.034,0),(x,.034,s*.3),(x-.022,.036,s*.72),(x-.050,.034,s)]; g.hold('prod',M_(tube('x',A(B),[.0035,.0055,.0072,.0085,.0072,.0055,.0035],7,flat=.7),ringm((x-.004,.032,0),(1,0,0),.016,.004,12,5),T([(x+.006,.016,-.014),(x+.034,.014,-.012),(x+.034,.014,.012),(x+.006,.016,.014)],.0035,5)),IRON(iron) if bow=='iron' else BONE if bow=='bone' else WOOD('#7a5a34'),sd)
    nx=-L*.06; g.hold('bstring',T([(x-.050,.034,-s),(nx,.043,0),(x-.050,.034,s)],.0014,4,False),FLAT('#c8b48a','#6a5434',.05),sd,dens=.6); g.hold('trig',M_(T([(nx-.006,.038,0),(nx-.002,.050,0)],.006,6),T([(-.004,.012,0),(-.030,.000,0),(-.052,-.022,0)],[.003,.003,.002],5)),IRON(iron),sd,dens=.6)
    g.hold('bolt',M_(T([(nx,.046,0),(x+.030,.046,0)],.0028,5),lathe('x',[(.0055,0),(.0058,.006),(.0003,.026)],5).map(lambda v:v[:,[1,0,2]]*[1,1,-1]+[x+.028,.046,0]),slab([(0,0),(.022,.010),(.026,0)][::-1],.0012).move(nx,.047,0)),FLAT('#5a4a34','#b0a48a',.1) if bolt=='wood' else BONE,sd,dens=.7)
# ================================================================ moving
def K(t,d={},e='ease'): return (t,{'leg_l>':(0,0,0),'leg_r>':(0,0,0),**d},e)
def key(g,name,T_,ks,ev=None,after=None,**k):
    st=g.st
    def f(P,t,u):
        stand(P,st); seq(P,t,ks)
        if after: after(P,t,u)
    clip(g.c,name,T_,f,events=ev or {},**k)
def chop(g,name='atk1',T=1.15,w=.45,s=.60,pw=1.,step_=.12,jaw=16,after=None): key(g,name,T,[K(0),K(w,{'hips@':(-.01,0,-.04),'spine':(-14*pw,-26,0),'head':(4,18,0),'uparm_r':(-150,0,-18),'forearm_r':(-48,0,0),'uparm_l':(-30,0,25),'jaw':(jaw,0,0)}),K(s,{'hips@':(.01,-.045*pw,.09),'spine':(32*pw,20,0),'head':(-20,-14,0),'uparm_r':(-42,0,14),'forearm_r':(-6,0,0),'uparm_l':(24,0,20),'jaw':(jaw*1.2,0,0),'leg_l>':(0,0,step_)},'snap'),K(s+.18,{'hips@':(.01,-.05*pw,.085),'spine':(35*pw,22,0),'head':(-22,-14,0),'uparm_r':(-34,0,16),'forearm_r':(-4,0,0),'uparm_l':(20,0,20),'leg_l>':(0,0,step_)}),K(T)],{'hit':s-.03},after)
def swipe(g,name='atk2',T=1.05,w=.42,s=.58,step_=.10,after=None): key(g,name,T,[K(0),K(w,{'hips@':(-.02,-.03,-.03),'spine':(4,-52,0),'head':(0,40,0),'uparm_r':(-70,0,-62),'forearm_r':(-40,0,0),'jaw':(8,0,0)}),K(s,{'hips@':(.02,-.045,.06),'spine':(14,56,0),'head':(-6,-44,0),'uparm_r':(-78,0,44),'forearm_r':(-12,0,0),'uparm_l':(20,0,30),'jaw':(24,0,0),'leg_r>':(0,0,step_)},'snap'),K(s+.14,{'hips@':(.02,-.045,.06),'spine':(14,64,0),'head':(-6,-50,0),'uparm_r':(-72,0,54),'forearm_r':(-16,0,0),'uparm_l':(20,0,30),'leg_r>':(0,0,step_)}),K(T)],{'hit':s-.04},after)
def stab(g,name='atk1',T=.95,w=.38,s=.50,low=0.,step_=.16,after=None): h={'hips@':(.01,-.05-low,.13),'spine':(24,30,0),'head':(-18,-24,0),'uparm_r':(-76,0,12),'forearm_r':(-4,0,0),'uparm_l':(34,0,22),'jaw':(22,0,0),'leg_l>':(0,0,step_),'leg_r>':(0,0,-.03,12)}; key(g,name,T,[K(0),K(w,{'hips@':(0,-.03,-.05),'spine':(0,-34,0),'head':(0,28,0),'uparm_r':(38,0,-16),'forearm_r':(-86,0,0),'uparm_l':(-44,0,14)}),K(s,h,'snap'),K(s+.12,{**h,'spine':(26,32,0)}),K(T)],{'hit':s-.02},after)
def headbutt(g,name='atk2',T=1.0): h={'hips@':(0,-.03,.15),'spine':(44,0,0),'head':(16,0,0),'uparm_l':(50,0,30),'uparm_r':(50,0,-30),'leg_l>':(0,0,.16),'leg_r>':(0,0,-.05,20)}; key(g,name,T,[K(0),K(.40,{'hips@':(0,-.05,-.07),'spine':(-20,0,0),'head':(-22,0,0),'uparm_l':(40,0,20),'uparm_r':(40,0,-20)}),K(.54,h,'snap'),K(.66,{**h,'spine':(42,0,6)}),K(T)],{'hit':.51})
def shoot(g,name='atk1',T=1.5,w=.55,s=.80): a={'hips@':(0,-.03,-.02),'spine':(6,-20,0),'head':(6,18,-8),'uparm_r':(-74,0,16),'forearm_r':(4,0,0),'hand_r':(-14,0,0),'uparm_l':(-62,0,-24),'forearm_l':(-34,0,0),'leg_l>':(0,0,.07),'leg_r>':(0,0,-.05)}; b={**a,'spine':(-6,-24,0),'uparm_r':(-92,0,14),'forearm_r':(-16,0,0),'hips@':(0,-.02,-.05),'head':(-4,18,0)}; key(g,name,T,[K(0),K(w,a),K(s-.06,a),K(s+.02,b,'snap'),K(s+.25,a),K(T)],{'hit':s-.05,'shoot':s-.05})
def hat_off(g,name='sig_hat',T=2.6,sd='l',after=None,lift=.13):
    """lifts the hat with one hand, shows what lives under it, puts it back"""
    c=g.c; st=g.st; m=1 if sd=='l' else -1; rim=g.rimpt(m*math.pi/2)
    def f(P,t,u):
        a=ease(t/.5)*(1-ease((t-T+.45)/.45)); b=ease((t-.5)/.45)*(1-ease((t-T+.85)/.4)); stand(P,st); P.rot('spine',2*a,-6*m*a,0); P.rot('head',10*b,0,3*wave(t*1.6)*b); P.foot('leg_l'); P.foot('leg_r'); P.move('hat',m*.05*b,lift*b,-.03*b); P.rot('hat',-20*b,0,-m*26*b); h=c.h('hand_'+sd); tgt=P.point('hat',rim+V3(m*.03,-.02,.02)); w=P.point('hand_'+sd,h); P.ik('arm_'+sd,w+(tgt-w)*a,keep=False)
        if after: after(P,t,u,b)
    clip(c,name,T,f,events={'voice':.9})
def rattooth(o,d,b,L,r): o,d,b=A(o,float),unit(d),A(b,float); return tubes([[o-d*L*.12,o+d*L*.35+b*L*.05,o+d*L*.72+b*L*.20,o+d*L+b*L*.48]],[r,r*.96,r*.72,r*.10],5)
def tooth_paint(p,n,k): return mix(mix('#dcc88c','#b8651c',step(-.1,.5,nz(p,24,3))),'#4a2a10',step(.0,-.35,k.cav)*.8+.25*step(.1,.6,nz(p,70))),.35
def ratskull(p,s=1.):
    p=p/s; q=sym(p); d=smin(ell(p,(0,0,-.045),(.046,.038,.060)),cap(p,(0,-.006,.0),(0,-.022,.085),.029,.014),.02); d=smin(d,chain(q,[(.030,-.012,.030),(.054,-.018,-.008),(.038,-.012,-.050)],[.008,.007,.008],.004),.008); d=smax(d,-ell(q,(.031,.006,.010),(.017,.017,.020)),.004); d=smax(d,-ell(p,(0,-.014,.100),(.009,.009,.014)),.003); return smin(d,chain(q,[(.0065,-.026,.084),(.007,-.052,.090),(.007,-.074,.076)],[.0070,.0062,.0025]),.003)*s
STUMP=lambda u,v:np.minimum(np.maximum(np.maximum(np.abs(u)-.55-.25*np.clip(-v,0,1)**2,np.abs(v)-.62),-np.minimum(np.hypot((np.abs(u)-.24)/.13,(v-.16)/.17)-1,np.hypot(u/.26,(v+.26)/.16)-1)*.15),np.maximum(np.abs(np.abs(u)-.42-.3*(v-.6))-.09,np.abs(v-.85)-.28))      # sign of the weeping stump, |u|,|v|<1
def twigs(o,d,L,r,rg,n=4,kink=.35,fork=2):
    P=[A(o,float)]; v=unit(d); M=Mesh()
    for j in range(n): v=unit(v+rg.normal(0,kink,3)); P.append(P[-1]+v*L/n)
    M+=tube('x',P,np.linspace(r,r*.35,n+1),5,cap=False)
    for f in range(fork): i=1+f%(n-1); w=unit(P[i+1]-P[i]+rg.normal(0,.75,3)); M+=tube('x',[P[i],P[i]+w*L*.16,P[i]+unit(w+rg.normal(0,.3,3))*L*.34],[r*.6,r*.45,r*.15],4,cap=False)
    return M
def leaf(o,d,n,L,w): d=unit(d); s=unit(np.cross(d,n)); u=unit(np.cross(s,d)); P=[o,o+d*L*.45+s*w-u*w*.4,o+d*L,o+d*L*.45-s*w-u*w*.4,o+d*L*.5+u*w*.25]; Q=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]]; return Mesh().add('x',P,Q+[t[::-1] for t in Q],np.zeros((5,2)))
EX='expression/units/caucasian/'
# ================================================================ the twenty
def grimm():
    """book: leader. Chainmail blacker than night, shield studded with giant rat teeth, hammer. Ours: iron-grey forked beard with a rat skull knotted in, broken nose, one dead eye, spiked iron band on the hat."""
    def scar(p,n,k,r,gl): e=g.pt['eye_r']; a=np.abs((p[:,0]-e[0])*.92+(p[:,1]-e[1])*.28)/g.u; t=step(.0045,.0012,a+.001*nz(p,80))*step(.050,.040,np.abs(p[:,1]-e[1]-.004)/g.u)*step(e[2]-.02,e[2],p[:,2]); return mix(r,'#b0685c',t*.8),gl
    g=G('grimm','Grimm',11,'a58','Leader of the heretic gnomes, husband of the priestess. Mail blacker than night.','hammer',H=.95,mus=1.05,fat=.72,age=.92,hunch=12,neckf=18,seed=3,iris=('#c8961c','#b8bcb4'),earth='#947252',warts=4,red=.4,mass=30,skinx=scar,prop={'torso':(.90,1.22),'uparm':(.9,1.25),'forearm':(.92,1.25),'neck':(.5,1.5)},
        face={'nose/nose-hump-incr':2.4,'nose/nose-point-down':1.0,'nose/nose-scale-vert-incr':1.6,'nose/nose-width2-incr':1.2,'chin/chin-width-incr':1.,'chin/chin-prognathism-incr':.8,'mouth/mouth-angles-down':1.4,EX+'eyebrows-left-down':1.4,EX+'eyebrows-right-down':1.4,EX+'nose-left-elevation':.8,'forehead/forehead-nubian-incr':.8,'torso/torso-scale-horiz-incr':.8,'eyes/*-eye-push1-in':.5}); c=g.c; iron=ROOT('#5c564c','#1e1a16','#9a9282',.25,3)
    g.hat(P=((0,0,0),(0,.40,-.02),(-.02,.72,-.12),(-.10,.88,-.34),(-.16,.72,-.55)),L=.30,brim='cuff',br=.013,cols=('#7c1812','#320808'),patches=((38,.30,.022,'#4a4238'),(300,.42,.017,'#6a2a18')),seed=5)
    b,d=g.hV[0],g.hBd; band=grid([b+d*x+g.hN*y for x,y in ((.008,.004),(.0135,.004),(.0125,.021),(.007,.021))]); band+=spikes([b[i]+d[i]*.012+g.hN*.0125 for i in range(0,32,4)],[d[i] for i in range(0,32,4)],.014,.0052,n=5,jit=0); c.mesh('hatband',band,IRON('#3c3a3c','#5a3016',.3,.45),rigid='hat',dens=.9)
    g.hair(44,.12,.0036,paint=iron); g.brows(.044,12,.0030,.15,.7,iron,h=.017); g.stache(.10,10,.0036,.9,.35,iron,.10)
    g.beard([dict(P=[(.012,.020,.012),(.030,.070,.030),(.046,.15,.034),(.050,.23,.03)],r=.0215,turns=5,tie='#4a4640',ring=True),dict(P=[(-.012,.020,.012),(-.032,.075,.030),(-.040,.16,.036),(-.034,.26,.03)],r=.0225,turns=6,tie='#4a4640',ring=True)],n=28,paint=iron)
    C,Tn,bn=g.plaits['beard1_']; o=C[-1]+V3(0,-.030,.016); c.part('ratskull',lambda p,o=o:ratskull(to_local(p,o,R3(62,0,8)),.40),o-.05,o+.05,.0032,900,BONE,rigid=bn,flesh=False,dens=1.2)
    mb=FO(.004,13,2); g.top('gambeson',CL('leather_old','#4a3826',.14,seed=2),sleeve=.93,off=.006); g.top('mail',MAIL,sleeve=.52,off=.013,neck=.004,bump=mb); sx=abs(c.h('uparm_l')[0])+.035; g.cull('gambeson',lambda p:np.abs(p[:,0])<sx); g.cull('mail',lambda p:(p[:,1]>c.h('chest')[1]+.075)); g.shell('mailskirt',(g.yw+.02,g.yk+.028),MAIL,off=.013,flare=.020,fold=.006,nf=5,bump=mb); g.belt(h=.034,off=.021,buckle='#4a4644',bs=.024)
    g.trousers(CL('cloth_tweed','#3a3226',.10),off=.007); g.shoes(LEA('#2e2018','#0c0806'),s=1.12,point=.25,curl=.3,cuff=.045)
    nk=c.h('neck'); ch=c.h('chest'); g.top('pelt',FUR(s=4),sleeve=.24,hem=ch[1]-.01,front=lambda p:p[:,1]-ch[1]-.03-.035*noise3(p*A([34,0,34])+3),off=.022,neck=.010,push=lambda p,n:.010*np.clip(noise3(p*70),-.3,1),bump=lambda p:.006*np.clip(1-np.abs(fbm(p*A([60,20,60]),2))*2,0,1))      # fur of a giant rat
    sf=A([g.out(V3(0,ch[1]+.05,nk[2]-.02),(math.sin(x),.35+.1*math.sin(5*x),math.cos(x)),.026) for x in np.linspace(.75,2*np.pi-.75,46)]); q=sf-V3(0,nk[1]-.03,nk[2]); q/=np.linalg.norm(q,axis=1)[:,None]; c.mesh('tufts',spikes(sf,q+V3(0,-.9,0),.030,.0075,bend=(0,-.4,0),n=4,jit=.4,seed=4),FUR(s=4),bones=['chest','spine','uparm_l','uparm_r'],p=4,dens=.7)
    a,b_=c.h('forearm_l'),c.h('hand_l'); d=unit(b_-a); nr=V3(.86,.12,.5); nr=unit(nr-d*(nr@d)); so=a+(b_-a)*.72+nr*.052; Rs=np.stack([np.cross(-d,nr),-d,nr],1); at=lambda M:M.map(lambda v:so+v@Rs.T); R=.150; an=np.linspace(0,2*np.pi,28,endpoint=False); wob=1+.03*np.sin(an*3+1)+.02*np.sin(an*7); sh=lambda z:[np.stack([np.cos(an)*R*r_*wob,np.sin(an)*R*r_*wob,np.zeros(28)+z+.030*(1-r_**2)],1) for r_ in np.linspace(1,0.01,8)]
    def sp(p,n,k): l=(p-so)@Rs; w=tint(photo(l,n@Rs,'wood_dark',.16),'#4a382a',.6); w=mix(w,'#050404',step(.0035,.001,np.abs((l[:,0]+.2)%.050-.025))*.9); s_=step(.03,-.03,STUMP(l[:,0]/.088,(l[:,1]-.004)/.088)+.10*nz(l,30)); w=mix(w,'#8a2018',s_*(.55+.45*step(-.2,.2,nz(l,24,3)))*(l[:,2]>.005)); return mix(w,'#120a06',step(0,-.4,k.cav)*.6),.14
    c.mesh('shield',at(M_(grid(sh(0)),grid(sh(-.009),flip=True))),sp,rigid='forearm_l',dens=1.2); c.mesh('sh_iron',at(M_(ringm((0,0,.002),(0,0,1),R,.0085,28,6),sphere('x',.030,12,7).scale(1,1,.6).move(0,0,.030))),IRON('#3c3a3e','#5a3016',.35,.45),rigid='forearm_l',dens=.8); rg=g.rg; TT=Mesh()
    for i in range(16): t=i/16*2*np.pi; o=V3(math.cos(t),math.sin(t),0)*R; TT+=rattooth(o+[0,0,.006],o+V3(0,0,.05),V3(0,0,.3),.050+.018*rg.random(),.0072)
    for i in range(9): t=(i+.5)/9*2*np.pi; o=V3(math.cos(t)*R*.62,math.sin(t)*R*.62,.018); TT+=rattooth(o,(o[0]*.5,o[1]*.5,.1),V3(0,-.4,0),.036,.0062)
    c.mesh('rat_teeth',at(TT),tooth_paint,rigid='forearm_l'); hammer(g,.215,.034,.092,iron='#46444a',r=.0095); g.under('gem')
    g.finish(pose={'hips@':(0,-.012,0),'head':(2,0,0)},arm_r=(14,20,34),arm_l=(26,22,58),breath=1.6,sway=3,stride=.20,step=.80,waddle=6,swing=16,lean=5,bob=.012); g.covered(arms=.9); chop(g,pw=1.1); h={'hips@':(0,-.03,.12),'spine':(16,-36,0),'head':(-6,30,0),'uparm_l':(-78,0,16),'forearm_l':(-10,0,0),'jaw':(24,0,0),'leg_l>':(0,0,.16)}
    key(g,'atk2',1.0,[K(0),K(.36,{'hips@':(0,-.03,-.05),'spine':(4,34,0),'head':(0,-26,0),'uparm_l':(-20,0,20),'forearm_l':(-40,0,0)}),K(.50,h,'snap'),K(.62,h),K(1.)],{'hit':.47})
    def rally(P,t,u): b=ease(t/.4)*(1-ease((t-1.7)/.4)); h=abs(wave(t*1.4)); P.rot('spine',-8*b,0,0); P.rot('head',-14*b,0,4*wave(t*2)*b); P.rot('jaw',26*b*(.5+.5*h)); P.rot('uparm_l',-58*b,0,-30*b); P.rot('forearm_l',-30*b); P.rot('uparm_r',(-60-34*h)*b,0,30*b); P.rot('forearm_r',-60*b)
    key(g,'sig_rally',2.1,[K(0),K(2.1)],{'voice':.4},rally); hat_off(g); return c
def ropes(g,name,ang,y0,L,r,paint,off=.016,n=None,kink=.1,bones=('hips','thigh_l','thigh_r'),sides=4,grav=.6,seg=7):
    """strands hanging round the waist (roots, twigs, rags): ang = list of angles"""
    P0=[g.hipR(a,y0,off) for a in ang]; P=g.grow([p for p,_ in P0],[R_[:,2]*.5+V3(0,-.7,0) for _,R_ in P0],L*g.rg.uniform(.65,1.15,len(P0)),seg,grav,kink,off*.6,off*.8); g.c.mesh(name,tubes(P,r*g.rg.uniform(.6,1.4,len(P))[:,None]*np.interp(np.linspace(0,1,seg),[0,.7,1],[1,.7,.12]),sides),paint,bones=list(bones),p=2.5,dens=.9); return P
def gribbl():
    """book: stump priestess, Grimm's wife, knife, charm; the two decorate each other with twigs and mud. Ours: antlers of dead twigs through the hat, robe woven from roots, clay signs on the face, a red wool thread for charming."""
    def mud(p,n,k,r,gl):
        e=g.ey; u=g.u; x=np.abs(p[:,0]); y=p[:,1]-e[1]; fr=step(e[2]-.03*u,e[2]-.01*u,p[:,2]); m=np.zeros(len(p))
        for i in range(3): m=np.maximum(m,step(.0036,.0016,np.abs(y+.018*u+i*.011*u+.35*(x-.03*u)))*step(.022*u,.026*u,x)*step(.062*u,.05*u,x))
        m=np.maximum(m,step(.0045,.002,np.abs(p[:,0]))*step(.0,.01*u,y)); arm=step(.45,.25,(p[:,1]-c.h('hand_l')[1])/.35)*step(.10,.14,x)*step(-.25,.15,nz(p,22,4)+.1); m=np.maximum(m*fr*np.clip(.75+nz(p,60),0,1),arm*(p[:,1]<c.h('chest')[1]+.03)*.85); mc=tint(photo(p,n,'mud_floor',.12),'#8c7a5a',.6); return mix(r,mc,m),gl
    g=G('gribbl','Gribbl',11,'a58','Priestess of the stump. Charms people, then feeds them to it.','ritual knife',sex=0.,H=.93,mus=.35,fat=.35,age=1.,hunch=24,neckf=22,seed=11,iris='#9db83a',earth='#8a7050',warts=8,red=.35,curl_l=.25,skinx=mud,prop={'neck':(.7,1.1),'hand':1.42,'finger':(1.35,.95)},
        face={'nose/nose-scale-depth-incr':2.8,'nose/nose-hump-incr':1.8,'nose/nose-point-down':2.0,'nose/nose-scale-vert-incr':1.8,'nose/nose-width1-incr':-.6,'chin/chin-prominent-incr':2.2,'chin/chin-triangle':1.2,'cheek/*-cheek-bones-incr':1.8,'cheek/*-cheek-inner-incr':-1.2,'mouth/mouth-scale-horiz-incr':.8,'expression/units/caucasian/mouth-corner-puller':.5,EX+'eyebrows-left-inner-up':-.6,EX+'eyebrows-left-extern-up':1.2,EX+'eyebrows-right-extern-up':1.2}); c=g.c; rg=g.rg
    rt=ROOT('#5e4a34','#241810','#8a7450',.7,11); g.hat(P=((0,0,0),(.02,.36,-.03),(.13,.66,-.10),(.30,.78,-.20),(.44,.62,-.28)),L=.29,cols=('#6e2018','#2a0a08'),patches=((20,.25,.018,'#4e4a2c'),(110,.35,.02,'#3a2e20')),br=.011,holes=1)
    g.hair(56,.22,.0040,paint=rt,front=14,frontL=.9,kink=.34); g.brows(.022,8,.0018,.6,.6,h=.022)
    for i,s in enumerate((1,-1)): e=V3(s*(.088),0,.02)*g.u; g.plait(f'braid{i}',[g.surf(V3(s*.11*g.u,g.ey[1]+.0*g.u,g.hO[2]+.012*g.u))*[1,1,1]+V3(s*.006,-.02,.010),g.chin()*[0,1,1]+V3(s*.075,.0,-.03),g.chin()*[0,1,1]+V3(s*.075,-.09,.03),g.chin()*[0,1,1]+V3(s*.062,-.21,.03)],.0155,turns=6,tie='#8a1c18',paint=rt,drape=.030)
    M=Mesh()
    for a_,L_,s in ((62,.24,1),(48,.15,1),(80,.13,1),(-62,.20,-1),(-46,.17,-1),(-84,.15,-1),(150,.09,1),(-150,.10,-1)): p,n_=g.hatp(a_,.05); M+=twigs(p-n_*.012,V3(s*.55,1.,.12)+n_*.35,L_,.0068,rg,5,.26,4)
    c.mesh('antlers',M,ROOT('#6a583e','#2a1e14','#9a8a66',.9,4),rigid='hat',dens=.9); M=Mesh()
    for i in range(16): p,n_=g.hatp(rg.uniform(70,290),.04); M+=leaf(p+n_*.004,n_+V3(0,rg.uniform(-.3,.6),0)+rg.normal(0,.4,3),n_,.040,.012)
    c.mesh('leaves',M,lambda p,n,k:(mix('#4a4c20','#3a2010',np.clip(.5+1.4*nz(p,26),0,1))*(.5+1.*lum(photo(p,n,'moss',.05)))[:,None],.06),rigid='hat',dens=1.)
    weave=lambda col_,s=0:(lambda p,n,k:(mix(mix(tint(photo(p,n,'wicker',.055),col_,.75),'#1e140c',np.clip(.35+1.1*nz(p,8,s),0,1)*.75),'#4e5a28',step(.1,.5,nz(p,11,s+2))*.45)*(.55+.55*step(.02,.42,p[:,1]+.10*nz(p,9,s+5)))[:,None],.06))
    wb=lambda p:.0016*np.sin(p[:,1]*430)*np.sin((p[:,0]+p[:,2])*330)+.004*fbm(p*[14,5,14],2)
    g.top('bodice',weave('#6e5838'),sleeve=(.42,.50),off=.010,bump=wb); g.shell('robe',(g.yw+.03,c.h('foot_l')[1]+.012),weave('#64502f',2),off=.014,flare=.050,fold=.012,nf=8,rag=.030,bump=wb); g.shell('overskirt',(g.yw+.02,g.yk+.02),weave('#7a6a44',3),off=.022,flare=.022,fold=.010,nf=6,rag=.05,ang=(35,325),bump=wb)
    ropes(g,'twigskirt',[a+rg.normal(0,4) for a in range(0,360,11)],g.yw-.004,.17,.0046,ROOT('#3e3022','#140e08','#8a7a58',.8,6),off=.046,kink=.26,grav=.3); g.belt(h=.020,off=.032,paint=CL('rope','#7a1a16',.05,hem=-1),buckle='#6a5a3a',bs=.012)
    nk=c.h('neck'); M=Mesh(); sf=[]
    for i in range(44): x=i/44*2*np.pi; d=V3(math.sin(x),.45,math.cos(x)); p=g.out(V3(0,c.h('chest')[1]+.05,nk[2]-.02),d,.010); M+=twigs(p,d*[1,-.2,1]+V3(0,-.55,0)+rg.normal(0,.25,3),rg.uniform(.05,.10),.0036,rg,3,.3,1)
    c.mesh('mantle',M,ROOT('#5c4a34','#20160e','#96865e',.9,8),bones=['chest','spine','uparm_l','uparm_r'],p=4,dens=.8); M=Mesh()
    for i in range(18): x=i/18*2*np.pi; d=V3(math.sin(x),.7,math.cos(x)); p=g.out(V3(0,c.h('chest')[1]+.05,nk[2]-.02),d,.012); M+=leaf(p,d*[1,-.3,1]+V3(0,-.5,0)+rg.normal(0,.3,3),d,.05,.016)
    c.mesh('mantle_l',M,lambda p,n,k:(mix('#48521f','#40240f',np.clip(.5+1.4*nz(p,26),0,1))*(.5+1.*lum(photo(p,n,'moss',.05)))[:,None],.06),bones=['chest','spine','uparm_l','uparm_r'],p=4)
    q,_=g.loop([(-.05,nk[1]-.01,nk[2]),(0,nk[1]-.10,nk[2]+.2),(.05,nk[1]-.01,nk[2]),(0,nk[1]+.03,nk[2]-.1)],.004,.003,FLAT('#8a1c18','#3a0a08',.05),'cord',off=.022,bones=['chest','neck'],n=28); M=Mesh(); fr=[p for p in q if p[2]>nk[2]+.02]
    for p in fr[::1]: M+=rattooth(p+V3(0,0,.004),(0,-1,.2),V3(0,0,-.5),.020,.0036)
    c.mesh('teethcord',M,tooth_paint,bones=['chest'],dens=.8); g.shoes(lambda p,n,k:(mix(tint(photo(p,n,'bark_oak',.09),'#5a4530',.6),'#4e5a28',step(.1,.4,nz(p,16)+.3*n[:,1])*.6),.07),s=1.05,point=.9,curl=.9,cuff=.01)
    knife(g,L=.17,w=.030,steel=STEEL('#4a4c50',.4,.35),curve=.018,tip=.6,hand='#cbbd96',th=.004); o,ax,f=c.grip('l'); g.hold('thread',M_(*[ringm((0,.004*i-.004,0),(.3*(-1)**i,1,.2*i),.030+.004*i,.0016,16,4) for i in range(3)],T([(.030,0,0),(.05,-.03,.01),(.045,-.10,.0),(.05,-.16,.01)],.0016,4)),FLAT('#a01c18','#4a0a08',.05),'l',dens=.6); g.under('pear')
    g.finish(pose={'head':(-4,0,4)},arm_r=(18,16,40),arm_l=(34,18,62),breath=1.4,sway=5,twitch=.25,stride=.17,step=.95,waddle=4,swing=12,lean=6,bob=.008); g.covered(arms=.44); stab(g); swipe(g)
    def charm(P,t,u): b=ease(t/.5)*(1-ease((t-2.0)/.5)); w=t*1.1; P.rot('spine',-6*b,10*wave(w)*b,0); P.rot('head',-6*b,0,14*wave(w)*b); P.rot('jaw',(8+7*wave(t*4))*b); P.rot('uparm_l',(-62+10*wave(w))*b,0,(-10+26*wave(w,.25))*b); P.rot('forearm_l',(-20+16*wave(w*2))*b); P.rot('hand_l',30*wave(w*2)*b,0,20*wave(w)*b); P.rot('uparm_r',-40*b,0,-30*b)
    key(g,'sig_charm',2.5,[K(0),K(2.5)],{'voice':.3,'cast':1.2},charm); hat_off(g); return c
def loaf(M=None): return sphere('x',.036,12,8).scale(1.25,.62,.9)
def moblim():
    """book: obese woman. Ours: the cook: flour to the elbows, three chins, wooden meat mallet, half a mushroom loaf, a squashed mushroom of a hat."""
    fl=lambda p,n,k,r,gl:(mix(r,'#d8cfba',np.clip(step(.45,.2,(p[:,1]-c.h('hand_l')[1])/.4)*step(.12,.15,np.abs(p[:,0]))*step(-.3,.25,nz(p,26,3))+blob(p,g.pt['nose']+V3(.02,-.01,-.01),.018)*.8,0,1)*.75),gl)
    g=G('moblim','Moblim',4,'a53','The cook. Three chins, one mallet, no mercy.','meat mallet',sex=0.,H=.90,mus=.5,fat=1.55,age=.86,hunch=4,neckf=8,seed=21,iris='#5a7a8a',earth='#b0846a',red=.6,warts=5,mass=36,curl_l=.75,stance=10,armdown=44,skinx=fl,prop={'uparm':(.82,1.35),'forearm':(.88,1.3),'torso':(.95,1.25),'thigh':(.55,1.3),'shin':(.60,1.3),'neck':(.4,1.5)},
        face={'nose/nose-scale-depth-incr':1.7,'nose/nose-volume-incr':1.6,'nose/nose-point-up':1.2,'nose/nose-width3-incr':1.2,'neck/neck-double-incr':2.2,'cheek/*-cheek-volume-incr':2.,'head/head-fat-incr':1.4,'stomach/stomach-pregnant-incr':1.0,'mouth/mouth-scale-horiz-incr':-.4,'mouth/mouth-lowerlip-volume-incr':1.,'eyes/*-eye-scale-incr':.2,'chin/chin-prominent-incr':.2}); c=g.c
    g.hat(P=((0,0,0),(0,.42,0),(-.10,.66,.06),(-.34,.70,.10)),L=.20,brim='flop',br=.017,wide=1.08,pw=1.15,cols=('#8a2a1e','#3a100c'),patches=((330,.3,.022,'#8a7a50'),),dents=1.4); rt=ROOT('#7a4a28','#2e180c','#a87a48',.2,21)
    g.hair(30,.10,.0040,paint=rt,front=8); [g.plait(f'braid{i}',[g.surf(V3(s*.11*g.u,g.ey[1]-.01,g.hO[2]))+V3(s*.004,-.01,.004),g.surf(V3(s*.2,g.ey[1]-.05,g.hO[2]))+V3(s*.030,-.01,.01),V3(s*.150,c.h('neck')[1]-.02,.03),V3(s*.150,c.h('neck')[1]-.12,.085)],.019,turns=4,tie='#c8b48a',paint=rt,drape=0) for i,s in enumerate((1,-1))]; g.brows(.018,8,.0018,.8,.5)
    dr=CL('cloth_mustard','#8a6a30',.14,seed=3); g.top('bodice',dr,sleeve=.46,off=.008,push=lambda p,n:.010*step(.13,.17,np.abs(p[:,0]))*np.clip(.5+noise3(p*40),0,1)); g.shell('skirt',(g.yw+.05,c.h('foot_l')[1]+.02),dr,off=.012,flare=.045,fold=.010,nf=9,rag=.006)
    ap=CL('cloth_linen','#b8ac90',.14,dark=.4,dirt='#5a3c22',dk=.6,seed=5,extra=lambda p,n,k,r,gl:(mix(blood(r,p,step(.25,.5,nz(p,12,8))*.55),'#e8e0cc',step(.1,.5,nz(p,15,2))*.5),gl)); g.shell('apron',(g.yw+.10,g.yk-.03),ap,off=.020,flare=.045,fold=.009,nf=7,ang=(-68,68),rag=.008); g.belt(y=g.yw+.095,h=.018,off=.024,paint=ap,bs=.0,name='aprontie')
    nk=c.h('neck'); g.top('kerchief',CL('cloth_polka','#7a2c2a',.10,hem=-1),sleeve=.12,hem=c.h('chest')[1]+.04,off=.018,neck=.012,front=lambda p:p[:,1]-c.h('chest')[1]-.05+.6*np.abs(p[:,0])*(p[:,2]>0)); g.shoes(WOOD('#8a6a44','#2e1e12'),s=1.12,point=.5,curl=.8,cuff=-.012)
    hammer(g,.16,.034,.085,kind='meat',hp=WOOD('#8a6640','#3a2414'),r=.0095,wraps=False); g.hold('loaf',loaf().move(.022,0,0),lambda p,n,k:(mix(tint(photo(p,n,'bread',.10),'#a06a34',.4),'#e0d4bc',step(.2,.7,nz(p,30))*.5),.06),'l'); g.hang('spoon',62,M_(T([(0,.03,.01),(0,-.10,.012)],.0045,6),sphere('x',.018,8,6).scale(1,1.3,.5).move(0,-.118,.012)),WOOD('#9a7a4c'),y=g.yw+.09,off=.034); g.hang('garlic',-66,M_(*[sphere('x',.013,8,6).move(.010*(-1)**i,-.022-.019*i,.012) for i in range(5)],T([(0,.01,.005),(0,-.11,.01)],.003,4)),FLAT('#d8ccb0','#9a7a80',.12,50),y=g.yw+.09,off=.034); g.under('bun')
    g.finish(pose={},arm_r=(12,30,40),arm_l=(30,28,72),breath=2.4,sway=5,stride=.15,step=1.0,waddle=12,swing=10,lean=-3,bob=.010); g.covered(arms=.40); chop(g); h={'hips@':(0,.0,.17),'spine':(-22,0,0),'head':(14,0,0),'uparm_l':(20,0,40),'uparm_r':(20,0,-40),'jaw':(20,0,0),'leg_l>':(0,0,.16),'leg_r>':(0,0,-.03,16)}
    key(g,'atk2',1.0,[K(0),K(.38,{'hips@':(0,-.03,-.08),'spine':(16,0,0),'head':(-12,0,0),'uparm_l':(20,0,30),'uparm_r':(20,0,-30)}),K(.52,h,'snap'),K(.64,h),K(1.)],{'hit':.49})
    def laugh(P,t,u): b=ease(t/.3)*(1-ease((t-1.9)/.4)); q=abs(wave(t*2.6)); P.rot('spine',-10*b,0,3*wave(t)*b); P.move('hips',0,.008*q*b,0); P.rot('chest',4*q*b); P.rot('head',-12*b+5*q*b,0,0); P.rot('jaw',(12+12*q)*b); P.rot('uparm_l',-14*b,0,-14*b); P.rot('forearm_l',-24*b)
    key(g,'sig_laugh',2.3,[K(0),K(2.3)],{'voice':.2},laugh); hat_off(g,sd='r' if 0 else 'l'); return c
def fimir():
    """book: butcher. Ours: huge forearms, blood to the elbows, cleaver and hook, sausages on the belt, meat hook through the tip of the hat, beard tucked into the apron."""
    def bl(p,n,k,r,gl): m=np.clip(step(.42,.18,(p[:,1]-c.h('hand_l')[1])/.42)*step(.11,.14,np.abs(p[:,0]))*step(-.35,.2,nz(p,20,3)),0,1)*.85; m=np.maximum(m,step(.32,.42,nz(p,34,9))*.6); return blood(r,p,m),gl+.12*m
    g=G('fimir','Fimir',4,'a53','The butcher. Do not ask what is in the pies.','cleaver',H=.93,mus=1.2,fat=1.0,age=.80,hunch=10,neckf=20,seed=31,iris='#7a8a8c',earth='#a8745a',red=.7,warts=3,mass=32,curl_l=1.,skinx=bl,prop={'uparm':(.88,1.35),'forearm':(.95,1.5),'hand':1.42,'neck':(.4,1.7),'torso':(.92,1.2)},
        face={'nose/nose-scale-depth-incr':1.5,'nose/nose-volume-incr':2.2,'nose/nose-width3-incr':1.6,'nose/nose-nostrils-width-incr':1.4,'head/head-square':1.2,'chin/chin-width-incr':1.6,'chin/chin-jaw-drop-incr':1.,'forehead/forehead-nubian-incr':1.2,'eyes/*-eye-trans-in':.6,'eyes/*-eye-scale-incr':-.2,EX+'nose-left-elevation':1.,EX+'nose-right-elevation':.6,EX+'mouth-upward-retraction':.6,EX+'eyebrows-left-down':1.,EX+'eyebrows-right-down':1.,'cheek/*-cheek-volume-incr':1.}); c=g.c
    g.hat(P=((0,0,0),(-.02,.38,-.06),(-.12,.62,-.02),(-.30,.56,.10),(-.40,.34,.16)),L=.25,brim='roll',br=.015,cols=('#6e1c16','#260806'),dents=1.3); tp,td=g.htip; c.mesh('hathook',tube('x',[tp+V3(*v) for v in ((-.012,.024,0),(.0,.006,.002),(.004,-.030,.0),(.000,-.055,.012),(-.014,-.062,.026),(-.026,-.050,.030))],[.003,.0032,.003,.003,.0024,.0006],6),IRON('#7a7a78'),rigid='hat3',dens=.8)
    rt=ROOT('#4a2c1c','#180c08','#7a5638',.2,31); g.hair(26,.085,.0042,paint=rt,front=10,frontL=1.); g.brows(.026,12,.0030,.2,.7); g.stache(.075,9,.0042,.9,.5); g.beard([dict(P=[(0,.018,.012),(.004,.065,.030),(.0,.13,.034),(-.004,.18,.022)],r=.030,turns=4,tie='#6a1410',tuft=.7)],r=.0052)
    g.top('shirt',CL('cloth_linen','#a89c84',.15,seed=2,extra=lambda p,n,k,r,gl:(blood(r,p,step(.12,.45,nz(p,9,5))*.7),gl)),sleeve=.46,off=.008,push=lambda p,n:.012*np.exp(-((np.abs(p[:,0])-(abs(c.h('forearm_l')[0])-.02))/.03)**2)); g.trousers(CL('cloth_tweed','#3e3a34',.10)); g.shoes(LEA('#3a2418','#120a06'),s=1.12,point=.2,curl=.2,cuff=.05)
    ap=lambda p,n,k:(lambda r,m:(blood(mix(r,'#8a6a48',step(.2,.6,k.cav)*.35),p,m,3),.10+.22*m))(c_leather(p,n,'#5e3e28','#24140c',3),np.clip(step(-.05,.35,nz(p*[1,.45,1],13,4)+.9*(g.yw+.05-p[:,1]))*.9+step(.36,.45,nz(p,30,6)),0,.92)); g.shell('apron',(c.h('chest')[1]+.035,g.yk-.045),ap,off=.020,flare=.020,fold=.005,nf=5,ang=(-52,52),th=.007,rag=.006); g.shell('apronw',(g.yw+.05,g.yk-.035),ap,off=.018,flare=.024,fold=.006,nf=5,ang=(-105,105),th=.006); g.belt(h=.024,off=.026); g.loop([(-.05,c.h('neck')[1]+.02,c.h('neck')[2]-.03),(-.058,c.h('chest')[1]+.05,.1),(.058,c.h('chest')[1]+.05,.1),(.05,c.h('neck')[1]+.02,c.h('neck')[2]-.03)],.014,.004,LEA('#4a3020'),'halter',off=.014,bones=['chest','neck','spine'])
    m=slab([(-.018,.0),(.052,.0),(.056,.050),(.052,.100),(-.014,.102)],.005).move(0,.036,0); knife(g,'cleaver',L=.02,w=.02,ext=m,steel=STEEL('#7c7e80',.55,.35)); g.hold('hook',M_(T([(0,0,-.034),(0,0,.034)],.0075,8),T([(0,0,0),(.045,0,0),(.082,.008,0),(.094,.032,0),(.080,.052,0),(.062,.046,0)],[.0042,.0042,.004,.0036,.0026,.0005],7)),IRON('#76746e'),'l')
    sm=Mesh(); P=spline([g.hipR(a,g.yw-d,.030)[0] for a,d in ((48,.0),(62,.055),(82,.075),(104,.05),(118,.0))],26)
    for i in range(4): q=P[i*6+1:i*6+7]; sm+=tube('x',q,[.004,.0115,.0125,.0125,.0115,.004],8)
    c.mesh('sausages',sm,FLAT('#7a3228','#3a1410',.28,45),bones=['hips','thigh_l'],p=3); g.hang('trotter',-70,M_(T([(0,.0,.0),(0,-.045,.004),(0,-.075,.008)],[.013,.0105,.013],8),T([(.006,-.075,.008),(.010,-.098,.016)],[.009,.004],6),T([(-.006,-.075,.008),(-.010,-.098,.016)],[.009,.004],6)),lambda p,n,k:(blood(mix('#c09080','#8a5a50',.5+nz(p,30)),p,step(.1,.4,nz(p,24)+.2)),.2),off=.032); g.hang('knife2',-100,M_(blade(.10,.020).map(lambda v:v*[1,-1,-1]),T([(0,0,0),(0,.05,0)],.008,7)),STEEL('#77797a',.3),off=.032); g.under('apple')
    g.finish(pose={'hips@':(0,-.01,0)},arm_r=(16,24,48),arm_l=(10,24,36),breath=1.6,sway=3,stride=.20,step=.86,waddle=8,swing=18,lean=4,bob=.012); g.covered(arms=.40); chop(g,pw=1.1); h={'hips@':(-.02,-.04,.08),'spine':(14,-50,0),'head':(-6,40,0),'uparm_l':(-80,0,-36),'forearm_l':(-20,0,0),'jaw':(22,0,0),'leg_l>':(0,0,.12)}
    key(g,'atk2',1.05,[K(0),K(.40,{'spine':(0,46,0),'head':(0,-34,0),'uparm_l':(-60,0,64),'forearm_l':(-40,0,0)}),K(.54,h,'snap'),K(.68,{**h,'spine':(12,-58,0)}),K(1.05)],{'hit':.51})
    def hone(P,t,u): b=ease(t/.35)*(1-ease((t-1.8)/.35)); q=wave(t*2.2); P.rot('spine',10*b,0,0); P.rot('head',12*b,-6*b,0); P.rot('uparm_l',-48*b,0,-34*b); P.rot('forearm_l',-58*b); P.rot('uparm_r',(-50-10*q)*b,0,(34+10*q)*b); P.rot('forearm_r',(-52+22*q)*b); P.rot('jaw',8*b)
    key(g,'sig_hone',2.15,[K(0),K(2.15)],{'scrape':.4,'scrape2':.85},hone); hat_off(g); return c
def loki():
    """book: old and hunched. Ours: bent double under his years, beard to the ground, hat hanging down his back, one white eye, walks on his hammer, moth-eaten nightgown and shawl."""
    g=G('loki','Loki',4,'a52','The oldest. Bent double, leans on his hammer until he does not.','hammer cane',H=.80,mus=.25,fat=.25,age=1.,hunch=52,neckf=20,seed=41,iris=('#cfd2cc','#8a7a2c'),earth='#a89478',ek=.45,red=.45,warts=7,mass=17,elbow=40,prop={'hand':1.40,'finger':(1.25,1.),'neck':(.9,1.),'uparm':(.98,.95),'forearm':(1.,.95)},skin='old_lightskinned_male_diffuse2',
        face={'nose/nose-scale-depth-incr':3.0,'nose/nose-scale-vert-incr':2.2,'nose/nose-point-down':2.4,'nose/nose-hump-incr':.8,'cheek/*-cheek-inner-incr':-1.6,'cheek/*-cheek-volume-incr':-1.6,'head/head-age-incr':1.6,'mouth/mouth-trans-in':0.,'mouth/mouth-scale-vert-incr':-.5,'eyes/*-eye-bag-incr':1.6,EX+'eyebrows-left-inner-up':1.2,EX+'eyebrows-right-inner-up':1.2,EX+'eye-left-closure':.35,'ears/*-ear-lobe-incr':1.6}); c=g.c
    g.hat(P=((0,0,0),(0,.30,-.05),(.01,.46,-.26),(.02,.30,-.50),(.02,.0,-.60),(.05,-.30,-.60)),L=.36,cols=('#6a2a24','#2a100e'),patches=((200,.62,.02,'#5a5a66'),(20,.18,.018,'#7a6a4a')),holes=1,spring=(.2,.3,.9),br=.011)
    wh=ROOT('#a09a88','#5a5244','#cfc8b4',.35,41); g.hair(40,.20,.0032,paint=wh,front=10,frontL=1.); g.brows(.050,12,.0024,.05,.5,wh,droop=.4); g.stache(.13,10,.0032,.55,.8,wh); y0=g.chin()[1]/g.u
    g.beard([dict(P=[(0,.02,.010),(.006,y0*.30,.035),(-.01,y0*.62,.045),(.012,y0*.90,.055)],r=.024,turns=9,taper=.55,tie='#5a6a7a',nb=4,drape=.03,tuft=1.3)],paint=wh,r=.0040)
    gn=CL('cloth_linen','#8a8478',.15,seed=6,dk=.7); g.top('gown',gn,sleeve=.93,off=.010,push=lambda p,n:.012*step(.15,.24,np.abs(p[:,0]))); g.shell('gownskirt',(g.yw+.03,c.h('foot_l')[1]+.030),gn,off=.014,flare=.035,fold=.012,nf=7,rag=.022); ch=c.h('chest')
    g.top('shawl',CL('cloth_purple_felt','#4c4454',.12,seed=7,hem=-1),sleeve=.34,hem=ch[1]-.02,off=.020,neck=.012,front=lambda p:p[:,1]-ch[1]+.03-.03*noise3(p*A([30,0,30])),bump=lambda p:.003*np.sin(p[:,1]*300+4*noise3(p*20))); sf=A([g.out(V3(0,ch[1],ch[2]),(math.sin(x),.12,math.cos(x)),.022) for x in np.linspace(.6,2*np.pi-.6,40)]); c.mesh('fringe',tubes(g.grow(sf,np.tile([0,-1.,0],(40,1)),.05,5,.5,.12,.018,.02),[.0022,.002,.002,.0018,.0008],3),CL('cloth_purple_felt','#5a5060',.05,hem=-1),bones=['chest','spine','uparm_l','uparm_r'],p=4,dens=.7)
    g.belt(h=.014,off=.022,paint=CL('rope','#7a6a48',.05,hem=-1),bs=.0); g.shoes(CL('fur_wool','#5a4a48',.07),s=1.05,point=.3,curl=.3,cuff=.0); L=.045; hammer(g,L,.026,.080,kind='claw',tail=max(.12,c.grip('r')[0][1]*.97),r=.0085,wraps=False,wood='#7a5c3c'); g.hang('keys',70,M_(ringm((0,-.02,.01),(0,0,1),.016,.0022,12,4),*[M_(T([(x,-.035,.01),(x*1.8,-.085,.012)],.003,5),box('x',.014,.010,.003,center=True).move(x*1.8+.006,-.082,.012)) for x in (-.010,.0,.010)]),IRON('#7a6a44'),off=.026); g.under('map')
    g.finish(pose={'head':(-6,0,3)},arm_r=(18,14,52),arm_l=(-26,10,60),breath=2.6,sway=3,twitch=.5,stride=.11,step=1.3,waddle=4,swing=5,lean=4,limp=.6,bob=.008); g.covered(arms=.88); chop(g,T=1.35,w=.55,s=.72); stab(g,'atk2',low=.0)
    def cough(P,t,u): b=ease(t/.3)*(1-ease((t-2.0)/.4)); q=max(0,wave(t*1.9))**3; P.rot('spine',(8+14*q)*b); P.rot('head',(4-14*q)*b,10*b,0); P.rot('jaw',26*q*b); P.rot('uparm_l',-70*b,0,-34*b); P.rot('forearm_l',-60*b); P.move('hips',0,-.012*q*b,0)
    key(g,'sig_cough',2.4,[K(0),K(2.4)],{'voice':.35},cough); hat_off(g); return c
ALL=[grimm,gribbl,moblim,fimir,loki]
