"""The fauns (area 8) and the uncanny things of the western burrow: Ramius and his two ladies, the skulls of the closet, the parlour chairs, Hazrad, Bozurah, Huugal and the silver gnome."""
from creatures.anim import *
from creatures.heads import *
TAU=2*math.pi; F0={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}; TI='f_helper-tights'; LR=lambda n,v:{n.replace('#',q):v for q in 'lr'}; OPEN={k:v for i in (1,2,3) for k,v in LR(f'eyes/#-eye-height{i}-incr',1.15).items()}; ARMS=['uparm_l','uparm_r','forearm_l','forearm_r','hand_l','hand_r']
# ------------------------------------------------------------------ tools
def posed(c,st,bone):
    """(back,fwd,R): a prop can be modelled where it IS in the resting stance. back: stance -> rest pose, fwd: rest pose -> stance"""
    P=Pose(c); stand(P,st); R,o=P.world(bone); h=c.h(bone); return (lambda v:(A(v,float)-o)@R+h),(lambda v:(A(v,float)-h)@R.T+o),R
def blade(o,ax,ed,prof,th=.0016):
    ax,ed=unit(ax),unit(ed); s=np.cross(ax,ed); V=[]; F=[]
    for a,b,e in prof: V+=[o+ax*a+ed*b+s*th,o+ax*a+ed*b-s*th,o+ax*a+ed*e]
    for i in range(len(prof)-1):
        for j in range(3): a,b=i*3+j,i*3+(j+1)%3; F+=[[a,b,b+3],[a,b+3,a+3]]
    F.append([0,2,1]); return Mesh().add('x',V,F,np.zeros((len(V),2)))
def rel(ph,lo=.4,hi=1.7): l=lum(ph); return np.clip(l/(l.mean()+1e-6),lo,hi)[:,None]
def horn(path,r0,ridges=20,seg=8,tip=.10,depth=.13,pw=.75,flat=.80,seed=0):
    """ringed horn along a dense path -> (Mesh, samples x,y,z,along,groove); the rings are uneven like grown keratin"""
    g=np.random.default_rng(seed); P=A(path,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); L/=L[-1]; e=np.concatenate([[0],np.cumsum(g.uniform(.72,1.28,ridges))]); e=(e/e[-1])**.90; t=[]; gr=[]
    for i in range(ridges): a,b=e[i],e[i+1]; t+=[a,a+(b-a)*.30,a+(b-a)*.72]; gr+=[1.,.15,0.]
    t=A(t+[1.]); gr=A(gr+[.2]); Q=np.stack([np.interp(t,L,P[:,k]) for k in range(3)],1); r=r0*np.maximum((1-t)**pw,tip*(1-t)+.02)*(1-gr*depth*(1-.6*t))*(1+.03*g.normal(size=len(t))); S=np.hstack([Q,t[:,None],gr[:,None]])
    s=np.linspace(0,len(t)-1,len(t)*4); S=np.stack([np.interp(s,np.arange(len(t)),S[:,k]) for k in range(5)],1); return tube('x',Q,r,seg,flat=flat),S
def along(p,S):
    o=np.zeros((len(p),S.shape[1]-3))
    for a in range(0,len(p),20000): q=p[a:a+20000]; o[a:a+20000]=S[np.argmin(((q[:,None]-S[None,:,:3])**2).sum(2),1),3:]
    return o
def horn_paint(S,base='#a8906a',dark='#33241a',tip='#17110d',seed=0,moss=0.):
    """photo horn, grooves full of dirt, pale worn ridges, dark tips"""
    def f(p,nn,k):
        t,g=along(p,S).T; c=mix(base,dark,np.clip(.18+.8*nz(p,20,seed)+.35*t,0,1))*rel(photo(p,nn,'horn',.11),.45,1.6); c=mix(c,'#1c130c',step(.35,1.,g)*.8); c=mix(c,'#d6c39a',step(.25,.0,g)*step(.1,.6,nz(p,45,seed+4))*.45*(1-t)); c=mix(c,tip,step(.70,.98,t)*.9); c=mix(c,'#4c5426',step(.2,.55,nz(p,14,seed+3))*moss); return c,.12+.14*t
    return f
def cast(f,o,d,far=.4,it=34):
    """points on the surface f=0 seen from outside along rays o+d*t, and their normals"""
    d=d/np.linalg.norm(d,axis=1)[:,None]; o=np.broadcast_to(A(o,float),d.shape); t=np.full(len(d),float(far))
    for _ in range(it): t=np.maximum(t-f(o+d*t[:,None])*.85,.0)
    P=o+d*t[:,None]; e=.0025; N=np.stack([f(P+A(v)*e)-f(P-A(v)*e) for v in np.eye(3)],1); return P,N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
def locks(P,N,L=.03,r=.007,curl=1.3,down=.5,jit=.35,seed=1,n=4,rings=4):
    """tufts of wool: every one a tapering corkscrew that hangs a little -> Mesh with .base (root points) for the paint"""
    g=np.random.default_rng(seed); M=Mesh(); L=np.broadcast_to(L,(len(P),)); r=np.broadcast_to(r,(len(P),))
    for p,nn,l,q in zip(P,N,L,r):
        l=l*g.uniform(.6,1.4); q=q*g.uniform(.7,1.3); d=unit(nn+g.normal(0,jit,3)); x=unit(np.cross(d,g.normal(size=3))); y=np.cross(d,x); a0=g.uniform(0,TAU); w=l*.20*curl; pts=[]; t=np.linspace(0,1,rings)
        for u in t: a=a0+u*TAU*.8*curl; pts.append(p-d*q*.6+d*l*u*(1-.25*u)+(x*(math.cos(a)-math.cos(a0))+y*(math.sin(a)-math.sin(a0)))*w*(.3+u)+A([0,-down*l*u*u,0]))
        M+=tube('x',pts,np.interp(t,[0,.3,.75,1],[q,q*1.15,q*.90,q*.34]),n,cap=False)
    M.base=A(P); return M
def wool_paint(wool,base=None,L=.03,seed=0,blood=None,size=.16,dirt='#6b5a2e'):
    """the fleece photo in the creature's own colour: every lock its own tone, lanolin yellow and dirt in the depth, tufts dark at the root"""
    def f(p,n,k):
        f1,f2,i=worley(p*52+.3*np.stack([noise3(p*30+o) for o in (0,9,20)],1)); 
        if base is not None and len(base): from scipy.spatial import cKDTree; d,j=cKDTree(base).query(p); i=np.random.default_rng(seed).random(len(base))[j]
        r=mix(wool[1],wool[0],np.clip(.45+.8*nz(p,11,seed)+.50*(i-.4)+.25*(1-f1*1.6),0,1))*rel(photo(p,n,'fur_wool',size),.45,1.55)
        if base is not None and len(base): r=r*np.interp(d/L,[0,.35,1],[.50,.95,1.22])[:,None]
        r=mix(r,dirt,step(.1,.5,nz(p,9,seed+2))*.45); r=r*np.clip(1+1.0*np.minimum(k.cav,0),.45,1)[:,None]
        if blood is not None: r=mix(r,'#4e0e0a',blood(p))
        return r,.05
    return f
def cloth(name,size,colr,k=.8,seed=0,dirt='#2a1f12',worn=None,dk=.55,blood=None,lowdirt=None):
    """photo weave tinted; dark, middle and light tone, darker in the folds, thread-bare on the edges, dirty low down"""
    def f(p,n,kk):
        r=photo(p,n,name,size); r=tint(r,colr,k) if colr else r; r=r*np.clip(1+.34*nz(p,5,seed)+.12*nz(p,28,seed+1),.55,1.4)[:,None]; cv=np.clip(kk.cav,-1,1); r=r*np.clip(1+dk*np.minimum(cv,0),.4,1)[:,None]
        if worn: r=mix(r,worn,np.clip(np.maximum(cv,0)*.16+step(.30,.6,nz(p,12,seed+6))*.28,0,.5))
        r=mix(r,dirt,step(.12,.55,nz(p,6,seed+2))*.42)
        if lowdirt: r=mix(r,dirt,step(lowdirt[1],lowdirt[0],p[:,1]+.02*nz(p,25,seed))*.75)
        g=np.full(len(p),.05)
        if blood is not None: b=np.clip(blood(p),0,1); r=mix(r,'#480c09',b*.88); g=g+.22*b
        return r,g
    return f
def tweed(c,size,colr,line='#7a3520',seed=0,s=.020,win=.088,k=.45,**kw):
    """tweed you can read from three metres: photo cloth, chunky herringbone, rust window-pane, coloured flecks; runs along the sleeve on the arms"""
    b=cloth('cloth_tweed',size,colr,k,seed,**kw); S,E=c.h('uparm_l'),c.h('forearm_l'); d=unit(E-S)
    def f(p,n,kk):
        r,g=b(p,n,kk); q=sym(p); l=q-S; t=l@d; arm=(np.linalg.norm(l-t[:,None]*d,axis=1)<.115)&(t>.03); u=np.where(arm,np.arctan2(l[:,2],l@np.cross(d,[0,0,1.]))*.060,np.where(np.abs(n[:,0])>.72,p[:,2],p[:,0])); v=np.where(arm,t,p[:,1]); z=np.abs((u/s)%1-.5)*2; w_=np.sin(TAU*(v/(s*.55)+z*.9)); r=r*(1+.24*w_)[:,None]; a=np.abs((u/win)%1-.5)*win; e=np.abs((v/win)%1-.5)*win; r=mix(r,line,np.maximum(step(.0036,.0016,a),step(.0036,.0016,e))*.62); return mix(r,'#b08a4c',step(.45,.65,noise3(p*240+seed))*.5),g
    return f
def btn(c,name,pts,r=.009,colr='#6a4a2c',rigid='spine',metal=None):
    """four-hole buttons: pts=[(point near the skin, lift)...]"""
    M=Mesh(); H=[]
    for q,lift in pts: s=c.pts['surf'](A([q]))[0]; n=unit(c.pts['N'](A([q]))[0]*[1,.4,1]); o=s+n*lift; X=unit(np.cross([0,1,0],n)); Y=np.cross(n,X); H.append((o,A([X,Y,n]))); M+=lathe('x',[(r*.80,-.003),(r,-.001),(r,.0014),(r*.80,.0030),(r*.62,.0018),(.0004,.0018)],9).map(lambda v:o+v[:,[0]]*X+v[:,[2]]*Y+v[:,[1]]*n)
    def f(p,n,k): i=np.argmin(A([np.linalg.norm(p-o,axis=1) for o,_ in H]),0); q=A([(a-H[j][0])@H[j][1].T for a,j in zip(p,i)]); h=np.hypot(np.abs(q[:,0])-r*.22,np.abs(q[:,1])-r*.22)<r*.13; b=tint(photo(p,n,metal or 'horn',.05),colr,.6); return mix(b,'#120b06',h*.9),(.45 if metal else .2)
    c.mesh(name,M,f,rigid=rigid,dens=1.5); return M
def sheet_mesh(V,n1,n2,th=.003):
    """a hanging cloth given as a grid of points, with two sides"""
    V=A(V); F=A([f for i in range(n1-1) for j in range(n2-1) for a in [i*n2+j] for f in ([a,a+1,a+n2+1],[a,a+n2+1,a+n2])]); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V)
    for k in range(3): np.add.at(o,F[:,k],n)
    o/=np.linalg.norm(o,axis=1)[:,None]+1e-9; z=np.zeros((len(V),2)); return Mesh().add('x',V+o*th/2,F,z).add('x',V-o*th/2,F[:,::-1],z)
# ------------------------------------------------------------------ the sheep: head grown from the body mesh, fleece around it
class Fleece:
    """wool, ears, horns and paint for a human(warp=sheep(..)) head. head units as in heads.py. poll, chops, ruff = size of the wool cushions"""
    def __init__(s,c,w,wool,poll=1.,chops=1.,ruff=1.,seed=0,blood=None,cell=30,fringe=1.,tris=2800,lk=1.):
        s.c,s.w,s.wool,s.seed=c,w,wool,seed; K=s.K=w.k*w.S; o0=w.at(0,0,0); s.D=A([(w.at(1,0,0)-o0)[0],K,(w.at(0,0,1)-o0)[2]]); s.o=o0; s.u=lambda p:(p-o0)/s.D
        def fur(p):
            q=sym(s.u(p)); e=ell; d=e(q,(0,.176,-.022),A([.060,.036,.060])*(.75+.25*poll)); d=smin(d,e(q,(0,.180,.026),A([.034,.018,.026])*fringe),.02); d=smin(d,e(q,(0,.095,-.080),(.076,.100,.046)),.03)
            if chops: d=smin(d,e(q,(.056,.030,-.012),A([.024,.056,.036])*(.6+.4*chops)),.015)
            d=smin(d,e(q,(0,-.060,-.050),A([.088,.060,.088])*(.7+.3*ruff)),.035); f1,_,_=worley(q*cell+.25*np.stack([noise3(q*30+i) for i in (0,9,20)],1)); return (d-.017*(.9-f1*1.25))*K
        s.fur=lambda p:local(p,w.at(0,.06,-.03),.30*K,fur); c.part('fleece',s.fur,w.at(-.17,-.20,-.22),w.at(.17,.27,.16),.0055,tris,wool_paint(wool,None,1,seed,blood),bones=['head','neck','chest'],p=4,flesh=False)
        s.tufts('poll',[((0,.14,-.01),(0,1,.6),.40),((0,.15,-.02),(0,.9,-.5),.5)],.036*lk,.0078,64,3,.75,keep=lambda q:q[:,1]>.12); s.tufts('nape',[((0,.10,-.05),(0,.15,-1),.55)],.036*lk,.0090,50,9,1.); s.tufts('ruffs',[((0,-.05,-.04),(0,-.25,1),.6),((0,-.02,-.04),(0,.1,-1),.7),((.02,.01,-.02),(1,-.2,.1),.4),((-.02,.01,-.02),(-1,-.2,.1),.4)],.040*lk,.0088,104,7,.95,('head','neck','chest'),blood)
    def tufts(s,name,where,L,r,n,seed,down=.5,bones=('head',),blood=None,keep=None):
        """locks on the fleece: where=[(centre,direction,spread)...] in head units"""
        g=np.random.default_rng(seed+s.seed); m=n//len(where); O=np.vstack([np.broadcast_to(s.w.at(*ce),(m,3)) for ce,_,_ in where]); D=np.vstack([unit(A(d,float))+g.normal(0,sp,(m,3)) for _,d,sp in where]); P,N=cast(s.fur,O,D,.24*s.K); ok=np.abs(s.fur(P))<.006
        if keep: ok&=keep(s.u(P))
        M=locks(P[ok],N[ok],L*s.K,r*s.K,1.3,down,.35,seed); s.c.mesh(name,M,wool_paint(s.wool,M.base,L*s.K,seed,blood),bones=list(bones) if len(bones)>1 else None,rigid=bones[0] if len(bones)==1 else None,p=6,crease=180)
    def ear(s,side,pts,w,out,rim,inn,spring=(.35,.22,.5)):
        """cupped leaf ear on a spring bone, rooted 2-3 cm inside the skull; pts = root, middle, tip in head units of the left ear"""
        m=1 if side=='l' else -1; P=[s.w.at(v[0]*m,v[1],v[2]) for v in pts]; c=s.c; c.bone('ear_'+side,'head',P[0],P[2],.02,spring=spring,skin=False); ax=unit(P[2]-P[0]); L=np.linalg.norm(P[2]-P[0]); fr=unit(A([m*.25,.1,1.])-ax*(A([m*.25,.1,1.])@ax)); sd=np.cross(ax,fr); w=w*s.K; o0=P[0]
        rows=[(-.20,.46,.45),(.05,.60,.60),(.20,.90,.55),(.38,1.,.45),(.56,.95,.36),(.74,.74,.26),(.90,.42,.14),(1.,.05,0.)]; V=[]; K=8
        for t,wd,cup in rows:
            o=(1-t)**2*P[0]+2*t*(1-t)*(2*P[1]-.5*P[0]-.5*P[2])+t*t*P[2] if t>0 else P[0]+(P[1]-P[0])*t*2
            for a,b in ((1,0),(.55,-.62),(0,-1.),(-.55,-.62),(-1,0),(-.62,-.80),(0,-1.45),(.62,-.80)): V.append(o+sd*w*wd*a+fr*w*(cup*b*.85+.10*(abs(a)>.9)))
        F=[f for i in range(len(rows)-1) for j in range(K) for a,b in [(i*K+j,i*K+(j+1)%K)] for f in ([a,b,b+K],[a,b+K,a+K])]; V=A(V); n=np.cross(V[1]-V[0],V[K+1]-V[0]); F=F if n@fr>0 else [f[::-1] for f in F]
        def f(p,n,k): q=p-o0; t=q@ax/L; x=(q@sd)/w; i=step(.05,.45,n@fr)*step(1.0,.55,np.abs(x))*step(1.,.8,t); b=mix(rim,out,np.clip(.55+nz(p,40,3),0,1))*rel(photo(p,n,'hair_ginger',.09),.5,1.5); h=mix(inn,col(inn)*.45,np.clip(step(.45,.0,np.abs(x))*.6+.5*nz(p,60),0,1)); return mix(b,h,i*.85),.08
        c.mesh('earm_'+side,Mesh().add('x',V,F,np.zeros((len(V),2))),f,bones=['head','ear_'+side],p=3,dens=1.6,flesh=True)
    def ram(s,side,base=(.036,.186,.006),turns=1.22,R=(.090,.050),cx=.150,cy=.112,cz=-.044,a0=-38,r0=.035,ridges=25,seed=0,pc={},**k):
        """spiral of a ram: up, back, down behind the ear, forward past the cheek and out"""
        m=1 if side=='l' else -1; t=np.linspace(0,1,90); th=np.radians(a0)+t*turns*TAU; r=R[0]+(R[1]-R[0])*t; P=np.stack([base[0]+cx*(1-(1-t)**1.35),cy+r*np.cos(th),cz-r*np.sin(th)],1); P=np.vstack([[base[0]*.55,base[1]-.062,base[2]-.006],[base[0]*.86,base[1]-.026,base[2]-.001],P[3:]]); s.put_horn(side,A([s.o+v*A([m,1,1])*s.K for v in P]),r0,ridges,seed,pc,**k)
    def put_horn(s,side,P,r0,ridges,seed=0,pc={},**k):
        s.c.bone('horn_'+side,'head',P[0],P[min(len(P)-1,20)],.03,skin=False); M,S=horn(P,r0*s.K,ridges,seed=seed,**k); s.c.mesh('hornm_'+side,M,horn_paint(S,seed=seed,**pc),rigid='horn_'+side,dens=1.5,crease=60)
    def eyes(s,**k):
        w=s.w
        for sd,m in (('l',1),('r',-1)):
            L=unit(A([m*.80,.02,.62])); r=w.er*w.k*.97; o=w.eye(m); s.c.eye(sd,r,**{**dict(iris='#1a1210',white='#0c0807',pupil='goat',psize=.5,isize=.8,veins=0,look=L,pos=o),**k}); M=Mesh(); X=unit(np.cross([0,1,0],L)); Y=np.cross(L,X)
            for d,q in ((A([-.26*m,.40]),.17),(A([.30*m,-.30]),.08)): v=unit(L+X*d[0]+Y*d[1]); e=o+v*(r+.0004); x=unit(np.cross([0,1,0],v)); y=np.cross(v,x); M.add('x',[e+(x*math.cos(b)+y*math.sin(b))*r*q for b in np.linspace(0,TAU,7,endpoint=False)],[[0,i,i+1] for i in range(1,6)],np.zeros((7,2)))
            s.c.mesh('twinkle_'+sd,M,lambda p,n,k:(np.ones((len(p),3)),.95,.85),rigid='eye_'+sd,shade=0)
    def teeth(s,n=8,h=.0125,gold=None,miss=(),cols=('#cbbb92','#7d5f30')):
        """a neat, slightly human row in the front of the mouth"""
        w=s.w; g=np.random.default_rng(4+s.seed); K=s.K
        for low in (False,True):
            M=Mesh()
            for i in range(n):
                if (low,i) in miss: continue
                u=(i-(n-1)/2)/((n-1)/2)*.62; p=w.lip(u if abs(u)>.02 else .02,low)-A([0,0,.0015*K])+A([0,(-.002 if low else .003)*K,0]); t=unit(w.lip(u+.05,low)-w.lip(u-.05,low)) if abs(u)>.1 else A([1.,0,0]); o=unit(np.cross(t,[0,1,0])); o=o if o[2]>0 else -o; y=A([0,1. if low else -1.,0]); wd=.0042*K*(1.25 if abs(u)<.12 and not low else 1.); hh=h*K*(.75 if low else 1.)*g.uniform(.9,1.1)
                V=[p-y*.006*K+o*z+t*x*.8 for x,z in ((-wd,.001),(wd,.001),(wd,-.004),(-wd,-.004))]+[p+y*hh*.75+o*z+t*x for x,z in ((-wd,.0026),(wd,.0026),(wd,-.003),(-wd,-.003))]+[p+y*hh+o*z+t*x*.8 for x,z in ((-wd,.0012),(wd,.0012),(wd,-.0016),(-wd,-.0016))]; F=[f for r in (0,4) for a in range(4) for b in [(a+1)%4] for f in ([r+a,r+b,r+b+4],[r+a,r+b+4,r+a+4])]+[[8,9,10],[8,10,11]]; nn=np.cross(A(V[1])-V[0],A(V[5])-V[0]); F=F if nn@o>0 else [f[::-1] for f in F]; M.add('x',V,F,np.zeros((12,2)))
            au=None if gold is None or low else w.lip(gold)
            s.c.mesh('teeth_'+('low' if low else 'up'),M,lambda p,n,k,au=au:((lambda t:t if au is None else mix(t,'#c08a24',(np.abs(p[:,0]-au[0])<.0040*K)*1.))(mix(cols[0],cols[1],np.clip(.35+.9*nz(p,70),0,1))),.45),rigid='jaw' if low else 'head',dens=2.2,shade=.6)
    def face_paint(s,face,dark,muzzle,nose='#7a514a',lip='#5e3a34',tear='#3a2016',blood=.6,seed=0,mask=None):
        """short hair of the face, tone per lock; brown muzzle, dark rims, tear stains, naked nose; old blood round the mouth"""
        w=s.w; K=s.K; LP=[w.lip(u) for u in (0.,.3,.6,1.)]
        def f(p,n,k):
            q=sym(s.u(p)); ps=sym(p); m=chain(ps,LP,[.0005]*4,.0005)/K; ph=rel(photo(p,n,'hair_ginger',.05),.72,1.3); st=q*A([520,110,190]); lk=noise3(st+seed)*.6+noise3(st*.4+5)*.6; bl=nz(p,13,seed); fm=k.form if hasattr(k,'form') else np.zeros((len(p),3))
            r=mix(dark,face,np.clip(.66+.60*bl+.30*lk+.40*fm[:,1]+.4*np.clip(k.cav,-1,1),0,1))*ph; r=mix(r,'#a87a5a',step(.0,.5,nz(p,8,seed+3))*.22); z=q[:,2]; zz=step(.10,.185,z+.018*nz(p,20,seed)); r=mix(r,mix(muzzle,col(muzzle)*.5,np.clip(.45+.4*lk+.5*bl,0,1))*ph,zz*.85); r=r*(1-.42*step(.03,-.04,q[:,1]))[:,None]
            e=np.linalg.norm(ps-w.eye(1),axis=1)/(w.er*w.k); r=mix(r,'#1c1210',step(1.62,1.12,e+.12*nz(p,60))*.9); du=chain(q,[(.052,.110,.072),(.044,.086,.100),(.034,.058,.140)],[.001,.003,.001]); r=mix(r,tear,step(.010,.0,du+.003*nz(p,60))*.7)
            no=step(.026,.014,np.linalg.norm((q-A([0,.048,.216]))*A([.80,1.,.8]),axis=1)+.004*nz(p,40)); f1,_,_=worley(p*430); r=mix(r,mix(nose,col(nose)*.4,np.clip(.30+nz(p,40,seed)+.6*step(.2,.5,f1),0,1)),no*.92); r=mix(r,'#120706',step(.0062,.0022,chain(q,[(.008,.050,.218),(.016,.056,.212),(.024,.064,.198)],[.0008,.0022,.0008]))*.95); r=mix(r,'#1c0b0a',step(.0026,.0008,cap(q,(0,.050,.224),(0,.022,.220),.0004,.0006))*.85); r=mix(r,lip,step(.0085,.003,m)*.8); r=mix(r,'#160606',step(.0032,.0010,m)*.9); r=mix(r,'#c9b48a',step(.35,.6,nz(p*[1,.3,1],70,seed+9))*.25*(1-zz))
            if mask: r=mask(q,r,p,lk)
            b=np.clip(blood*step(-.02,.30,nz(p*[1,.35,1],30,seed+7)+.25*step(.0,-.04,q[:,1]-.02)-.10)*step(.040,.006,m)*step(.09,.14,z),0,1); r=mix(r,mix('#5c100c','#220504',np.clip(.4+lk,0,1)),b*.9); return r,np.clip(.07+.22*no+.25*b,0,.6)
        return f
    def bump(s,p): q=s.u(p); return .0007*noise3(q*A([520,110,190]))+.0008*noise3(p*90)
def faun_skin(c,face,hands):
    """one paint for the body mesh: sheep face above the collar, human hands at the ends"""
    def f(p,n,k): h=p[:,1]>c.h('neck')[1]-.02; r1,g1=face(p,n,k); r2,g2=hands(p,n,k); return np.where(h[:,None],r1,r2),np.where(h,g1,g2)
    return f
def dirty_hands(c,tone='#b58468',nails='#1c0605',seed=0,blood=.8,hair='#7a6448'):
    """photo skin; red knuckles, coarse hair on the back, dried blood between the fingers and black-red under the nails"""
    def f(p,n,k):
        fm=k.form if hasattr(k,'form') else np.zeros((len(p),3)); r=tint(k.skin,tone,.45)*np.clip(1+.30*nz(p,30,seed),.65,1.25)[:,None]; r=mix(r,'#93443a',np.clip(step(.1,.6,fm[:,0])*.35+step(.0,.5,nz(p,45,seed+1))*.35,0,.6)); r=mix(r,'#6a6a70',step(.1,.5,nz(p,17,seed+2))*.22); r=mix(r,'#3a100c',np.clip(-k.cav*1.5,0,.8)*.75); g=np.full(len(p),.14)
        for sd in 'lr':
            T=A([t[0] for t in c.pts['tips_'+sd]]); d=np.min(np.linalg.norm(p[:,None]-T[None],axis=2),1); b=step(.036,.004,d+.014*nz(p,60,seed))*blood; r=mix(r,'#5a120d',b*.75); r=mix(r,nails,step(.0085,.004,d)*.85); g=g+.15*b; W=c.h('hand_'+sd); E=c.h('forearm_'+sd); t=(p-W)@unit(W-E); r=mix(r,hair,(noise3(p*[330,70,330])>.25)*(np.linalg.norm(p-W,axis=1)<.2)*step(.09,.02,t)*.55)
        return mix(r,'#4c0d0a',step(.10,.40,nz(p,28,seed+5))*blood*.75),g
    return f
def under_wool(w):
    """skull skin that the fleece swallows; the neck stays, it is needed for the cut"""
    def f(p): K=w.k*w.S; q=sym((p-w.at(0,0,0))/K); return (q[:,1]>.03)&(q[:,1]<.4)&(np.linalg.norm(p-w.at(0,.1,0),axis=1)<.3)&(np.minimum(ell(q,(0,.176,-.022),(.050,.030,.050)),ell(q,(0,.095,-.080),(.064,.088,.036)))<-.004)
    return f
def hands_only(c,w=None,cut=.10): return lambda p:(under_wool(w)(p) if w else False)|~((p[:,1]>c.h('neck')[1]-.03)|(np.linalg.norm(sym(p)-c.h('hand_l'),axis=1)<cut*2.2)&(c.loc(sym(p),'forearm_l')[:,1]>np.linalg.norm(c.h('hand_l')-c.h('forearm_l'))-cut))
def goat_legs(c,wool,hair,hoof=('#2b221b','#0d0a08'),sock=None,s=1.,seed=0,knee=1.,name='shanks',tris=5200,top=.62):
    """from the knee down, root hidden high under trousers or skirt: woolly knee, (knitted sock,) hock, thin cannon bone, cloven hoof. sock=(colour, second colour)"""
    kn,an,hi=c.h('shin_l'),c.h('foot_l'),c.h('thigh_l'); to=unit((c.t('foot_l')-an)*[1,0,1]); X=A([to[2],0,-to[0]]); L=kn[1]-an[1]; g0=an*[1,0,1]
    hock=an+A([0,L*.40,0])-to*.036*s; cf=an+A([0,L*.72,0])-to*.020*s; fet=an+A([0,.030,0])+to*.004; pas=g0+A([0,.055*s,0])+to*.020*s
    def leg(q): d=chain(q,[hi+(kn-hi)*top,kn+to*.008,cf,hock],[.062*s,.050*s,.046*s,.029*s],.03); d=smin(d,chain(q,[hock-to*.004,hock+(fet-hock)*.5+to*.004,fet,pas],[.025*s,.0195*s,.0245*s,.022*s],.012),.014); return smin(d,ell(q,hock-to*.016*s+A([0,.012,0]),(.013*s,.026*s,.016*s)),.012)
    def hf(q):
        a=q-g0; x,y,z=a@X,a[:,1],a@to; h=.066*s; u=np.clip(y/h,0,1); zz=z-(.032-.026*u)*s; ax=np.abs(x)-(.0205-.002*u)*s; d=(np.hypot(ax/(.0200*s*(1.12-.22*u)),zz/(.050*s*(1.10-.26*u)))-1)*.020*s; return smax(smax(d,y-h-.10*zz,.004),-y,.002)+np.sin(y*560)*.0006
    def wo(q): f1,_,_=worley(q*34); return chain(q,[hi+(kn-hi)*top,kn+[0,.02,0],kn-[0,.035,0]],A([.060,.074,.058])*s*knee,.02)-.012*(.85-f1*1.2)
    yk=kn[1]-.055; ys=hock[1]+.010
    def sk(q): y=q[:,1]; a=np.arctan2((q-cf)@X,(q-cf)@to); d=leg(q)-.0065-.0010*np.sin(a*26); d=d-.0060*np.clip(np.sin(y*150+2*noise3(q*22)),0,1)*step(ys+.07,ys,y); d=np.minimum(smax(d,y-yk+.012,.003),smax(d-.0065,np.abs(y-yk+.020)-.019,.004)); return smax(d,ys-.006*np.sin(a*5)-y,.004)
    def f(p): q=sym(p); d=smin(leg(q),hf(q),.006); d=smin(d,wo(q),.005); d=smin(d,smax(leg(q)-.006*(.6+.5*noise3(q*70)),np.abs(q[:,1]-.070*s)-.016,.006),.004); return smin(d,sk(q),.002) if sock else d
    def paint(p,n,k):
        q=sym(p); y=p[:,1]; w=step(.003,-.002,wo(q)-leg(q)); h=mix(hair[1],hair[0],np.clip(.55+nz(p,22,seed)+.3*noise3(p*[300,60,300]),0,1))*rel(photo(p,n,'hair_ginger',.11),.45,1.5); hh=step(.002,-.001,hf(q)-leg(q)); h=mix(h,mix(hoof[0],hoof[1],np.clip(.5+.5*np.sin(y*420+3*nz(p,30)),0,1))*rel(photo(p,n,'horn',.07),.6,1.4),hh); wl,_=wool_paint(wool,None,1,seed)(p,n,k); r=mix(h,wl,w)
        if sock: S=step(.002,-.001,sk(q)-np.minimum(leg(q),wo(q))); a=np.arctan2((q-cf)@X,(q-cf)@to); s_=tint(photo(p,n,'fur_wool',.05),sock[0],.95)*(.74+.34*np.clip(np.sin(a*26),-1,1))[:,None]*(1+.18*np.sin(y*900))[:,None]; s_=mix(s_,tint(photo(p,n,'fur_wool',.05),sock[1],.95),((np.abs(y-yk+.052)<.006)|(np.abs(y-yk+.070)<.003))*.85); s_=mix(s_,'#24140d',step(.1,.5,nz(p,12,seed+4))*.5); r=mix(r,s_,S)
        r=mix(r,'#2b2016',step(.26,.02,y+.05*nz(p,14,seed+1))*.75); return r,.06+.16*hh
    c.part(name,f,(-abs(kn[0])-.22,0,-.24),(abs(kn[0])+.22,hi[1]+(kn[1]-hi[1])*top+.09,.28),.0055,tris,paint,bones=['thigh_l','shin_l','foot_l','thigh_r','shin_r','foot_r'],p=7,focus=[(g0+[0,.03,.02],.09,3),(g0*[-1,1,1]+[0,.03,.02],.09,3)]); return f
def ring_locks(c,name,f,ce,ax,n,colr,L=.028,r=.007,lift=(0,0),bones=None,seed=1,rad=.16,blood=None,down=.35,mid=0.,jit=.3,arc=(0,TAU)):
    """a frill of wool bursting out of an opening: rays round the axis ax at ce against the sdf f, leaning mid along the axis"""
    g=np.random.default_rng(seed); ax=unit(ax); x=unit(np.cross(ax,[.13,.2,1.])); y=np.cross(ax,x); a=g.uniform(*arc,n); D=np.outer(np.cos(a),x)+np.outer(np.sin(a),y); P,N=cast(f,A(ce)+ax*g.uniform(lift[0],lift[1],n)[:,None],D,rad); N=N+ax*mid; M=locks(P,N/np.linalg.norm(N,axis=1)[:,None],L,r,1.2,down,jit,seed); c.mesh(name,M,wool_paint(colr,M.base,L,seed,blood),bones=bones,crease=180)
def wool_cuff(c,sd,colr,L=.024,n=34,seed=1,s=1.,blood=None,back=.012,mid=.9):
    """wool under a sleeve end: a lumpy ring plus locks that spill over the wrist"""
    W,E=c.h('hand_'+sd),c.h('forearm_'+sd); a=unit(W-E); o=W-a*back; q0=c.pts['surf'](o+A(np.vstack([np.eye(3),-np.eye(3)]))*.05); q0=q0-np.outer((q0-o)@a,a); rr=np.linalg.norm(q0-o,axis=1).mean()
    def f(p): f1,_,_=worley(p*46); v=p-o; t=v@a; d=np.linalg.norm(v-t[:,None]*a,axis=1); return np.hypot(np.maximum(0,d-rr*.9),t)-.017*s-.008*(.8-f1)
    b=['forearm_'+sd,'hand_'+sd]; c.part('cuffwool_'+sd,lambda p:local(p,o,.09,f),o-.08,o+.08,.0060,380,wool_paint(colr,None,1,seed,blood),bones=b); ring_locks(c,'cufflocks_'+sd,f,o,a,n,colr,L,.0062,(-.004,.010),b,seed,.08,blood,.35,mid)
# ------------------------------------------------------------------ RAMIUS
def ramius():
    """book: sheep-headed faun, 5 ft, fluffy wool poking out of his clothes, twinkling jet black eyes, chunky spiralling horns, well-mannered tweed jacket and short trousers, calls the ladies his flock, drugged tea, eats his guests, washes goresoaked rags in the river; butts and stabs.
    ours: teapot in one hand, carving knife in the other, bloody tea towel over the arm, watch chain, key to the closet chest, mint in the buttonhole, one gold tooth"""
    c=Creature('ramius','Ramius','burrow','a8',13,note='Host of the fauns: tweed, teapot, carving knife.',weapon='carving knife',mass=74,tex=2048); WO=('#cbbb96','#4f3e2a'); c.H=1.60
    w=sheep(L=1.02,W=1.02,size=1.20,roman=1.5,land={'corner_l':(.046,.037,.124)})
    human(c,H=1.60,gender=1,age=.62,muscle=.42,weight=.98,hunch=8,neckf=8,armdown=52,elbow=16,stance=4,toeout=12,curl_l=1.,curl_r=1.,skin='old_lightskinned_male_diffuse',warp=w,prop={'hand':1.10,'finger':(1.0,1.12),'neck':(1.,1.20),'torso':(1.02,1.06),'forearm':(1.,1.06)},mouth=.42,face={'stomach/stomach-pregnant-incr':.8,**OPEN},hide=hands_only(c,w))
    J=c.h; hy=J('hips')[1]; nk=J('neck'); ch=J('chest'); hd=J('head'); fl=np.linalg.norm(J('hand_l')-J('forearm_l')); sf=c.pts['surf']; zc=ch[2]; ybt=hy+.115; ytop=nk[1]+.030; hem=hy-.078
    st=dict(pose={'spine':(2,0,0),'head':(-3,0,5),'uparm_l':(0,-8,0)},arm_l=(16,12,72),arm_r=(-4,16,28),breath=1.1,sway=1.6,look=1.4,stride=.50,step=1.12,waddle=2,bob=.016,swing=8,lean=3,runlean=16,runstep=.60,lift=.08)
    wb=lambda p:step(.12,.42,nz(p,18,31))*step(hd[1]+.03,hd[1]-.09,p[:,1])*step(.0,.07,p[:,2]-hd[2])*.8; S=Fleece(c,w,WO,1.05,1.25,1.25,2,wb)
    c.parts[0].update(dens=2.1,paint=faun_skin(c,S.face_paint('#cdbd9b','#7d684f','#6b523f',seed=2),dirty_hands(c,seed=4)),bump=S.bump); S.eyes(); S.teeth(8,gold=-.17)
    for sd in 'lr': S.ear(sd,[(.060,.122,-.024),(.126,.116,-.012),(.186,.058,.010)] if sd=='l' else [(.060,.122,-.024),(.130,.126,-.012),(.192,.084,.010)],.028,'#bcaa86','#5a4a38','#95584e'); S.ram(sd,r0=.040,seed=1 if sd=='l' else 5)
    # ---- clothes. ybt = the one closed button, ytop = collar line, hem = tails of the jacket
    lf=lambda p:c.loc(sym(p),'forearm_l')[:,1]; wid=lambda y:np.where(y>ybt,.004+.088*np.clip((y-ybt)/(ytop-ybt),0,1)**1.10,.004+.100*np.clip((ybt-y)/(ybt-hem),0,1)**1.8); fr=lambda p:p[:,2]>zc; stain=lambda p:step(.08,.42,nz(p*[1,.5,1],12,11)+.18*step(ybt+.02,ytop,p[:,1])-.12)*step(.01,.07,p[:,2]-zc)*step(.15,.07,np.abs(p[:,0]))
    dress(c,'shirt',lambda p,n,q:(lambda ax:np.where(q(ARMS)>.55,-.05,np.minimum(np.minimum(.105-ax,p[:,1]-hy-.12),np.minimum(nk[1]+.052-p[:,1]-.3*np.abs(p[:,2]-nk[2]-.03),p[:,2]-zc+.02+.1*(p[:,1]>nk[1]-.02)))))(np.abs(p[:,0])),off=.008,group=TI,paint=cloth('cloth_linen',.24,'#b3a686',.75,3,dirt='#4e3f26',blood=lambda p:np.maximum(stain(p)*.9,step(.05,.4,nz(p,24,5))*(np.abs(p[:,0])>.2))))
    def p_wc(p,n,k): r,g=cloth('cloth_mustard',.20,'#5f5a28',.72,5,dirt='#1e180b',worn='#8a7c4a',blood=stain)(p,n,k); a=np.minimum(np.abs((p[:,0]/.022)%1-.5),np.abs((p[:,1]/.022)%1-.5)); r=mix(r,'#6e2718',step(.10,.05,a)*.55); return mix(r,'#120d08',(np.abs(p[:,0])<.0016)*.8),g
    dress(c,'waistcoat',lambda p,n,q:(lambda ax,y:np.minimum(np.minimum(y-(ybt-.085+.42*np.abs(ax-.045)),.20-ax-q(ARMS)*.3),np.where(fr(p),np.minimum(ax-.62*(y-ybt-.105),nk[1]-.01-y),-.05)))(np.abs(p[:,0]),p[:,1]),off=.017,group=TI,push=lambda p,n:.004*np.sin(p[:,1]*150+p[:,0]*30)*step(.05,.12,np.abs(p[:,0])),paint=p_wc)
    btn(c,'wc_buttons',[(A([.0,ybt-.058+.046*i,zc+.2]),.0215) for i in range(5)],.0085,'#a07c34','spine',metal='brass')
    tw=tweed(c,.45,'#6b5736',seed=7,dirt='#1c140a',worn='#8f7a52',blood=lambda p:np.maximum(stain(p)*.8,step(-.02,.3,nz(p,20,15))*(lf(p)>fl-.10)*(p[:,0]<0)*(np.linalg.norm(p-J('hand_r'),axis=1)<.2)))
    def r_jk(p,n,q): ax=np.abs(p[:,0]); y=p[:,1]; b=np.minimum(y-(hem+.006*np.sin(p[:,0]*13)+.012*(p[:,2]<zc)),ytop+.018-y-.30*(p[:,2]-nk[2])); b=np.minimum(b,np.where(fr(p),ax-wid(y),1.)); return np.where(q(ARMS)>.55,fl-.022-lf(p),np.minimum(b,np.where((p[:,2]<zc)&(y<hy+.03),ax-.0025,1.)))
    def pj(p,n): y=p[:,1]; e=np.linalg.norm(sym(p)-J('forearm_l'),axis=1); s=np.linalg.norm(sym(p)-J('uparm_l'),axis=1); l=lf(p); far=np.abs(p[:,0])>.20; return (~far)*(.006+.016*step(ch[1]+.05,hy+.08,y)+.040*step(hy+.10,hem,y)*(1+.35*np.sin(np.arctan2(p[:,0],p[:,2]-zc)*11))+.022*np.exp(-(p[:,0]/.05)**2)*(p[:,2]<zc)*step(ch[1]+.05,hy+.05,y))+far*(.004)+far*(.0050*np.sin(l*150+4*noise3(p*18))*np.exp(-(e/.075)**2)+.010*step(fl-.12,fl-.02,l))+.0035*np.sin((np.abs(p[:,0])+y)*110+3*noise3(p*14))*step(.14,.03,np.abs(y-ybt))*(~far)+.006*np.exp(-(s/.05)**2)
    dress(c,'jacket',r_jk,off=.027,push=pj,paint=tw,smooth=9,group=TI,bump=lambda p:b_folds(p,.0038,5),thick=.008,flesh=True)
    def r_lap(p,n,q):
        ax=np.abs(p[:,0]); y=p[:,1]; u=np.clip((y-ybt)/(ytop-ybt),0,1); ww=.010+.052*np.sin(np.clip(u*1.18,0,1)*np.pi*.60); x=(ax-wid(y))/(ww+1e-6); g=np.minimum(np.minimum(ax-wid(y)+.004,wid(y)+ww-ax),np.minimum(y-ybt-.012,ytop-y)); g=np.minimum(g,np.maximum(np.abs(u-.74-.10*x)*.13-.0035,(.45-x)*.05)); g=np.where(fr(p),g,-.05)
        co=np.minimum(np.minimum(y-(nk[1]-.022-.10*(p[:,2]-nk[2])),ytop+.022-y-.30*(p[:,2]-nk[2])),np.where(p[:,2]>nk[2]+.02,ax-wid(y)+.002,1.)); return np.where(q(ARMS)>.4,-.05,np.maximum(g,co))
    twd=tweed(c,.45,'#4a3a25',seed=9,k=.6,dirt='#160f08',worn='#7a6644',blood=stain); T40=R3(0,0,40); dress(c,'lapels',r_lap,off=.0355,group=TI,push=lambda p,n:.004*step(ybt,ytop,p[:,1])+pj(p,n),paint=lambda p,n,k:twd(p@T40,n@T40,k),thick=.006)
    y0=hy-.005; dress(c,'pockets',lambda p,n,q:np.where(fr(p)&(q(ARMS)<.4),np.minimum(.046-np.abs(np.abs(p[:,0])-.118),.022-np.abs(p[:,1]-y0-.12*(np.abs(p[:,0])-.118))),-.05),off=.037,group=TI,push=lambda p,n:pj(p,n)+.006*step(y0+.02,y0-.02,p[:,1]),paint=twd,smooth=1)
    el=lambda p:sym(p)-(J('forearm_l')+A([.0,.012,-.05])); ed=lambda p:np.linalg.norm(el(p)*[1,.8,.5],axis=1); dress(c,'patches',lambda p,n,q:np.where(q(ARMS)>.5,.050-ed(p),-.05),off=.0345,push=pj,smooth=4,group=TI,paint=lambda p,n,k:(mix(tint(photo(p,n,'leather_old',.20),'#50311b',.6)*np.clip(1+.6*k.cav,.5,1.3)[:,None],'#b89a68',step(.0022,.0010,np.abs(ed(p)-.043))*(np.sin(np.arctan2(el(p)[:,1],el(p)[:,0])*44)>-.1)*.8),.14))
    btn(c,'jk_buttons',[(A([.004,ybt-.002,zc+.2]),.056)],.0125,'#4c2f18','spine')
    for sd,m in (('l',1),('r',-1)): a=unit(J('hand_'+sd)-J('forearm_'+sd)); btn(c,'cuffb_'+sd,[(J('forearm_'+sd)+a*(fl-.036-.018*i)+A([m*.05,.03,-.035]),.043) for i in range(3)],.0062,'#4c2f18','forearm_'+sd)
    # ---- short trousers with turn-ups, woolly knees, socks, hooves
    kn=J('shin_l'); yh=kn[1]+.055; ptr=tweed(c,.40,'#4a4036','#39424a',13,s=.016,win=.055,k=.75,dirt='#17100a',worn='#6d5f4c',lowdirt=(yh-.03,yh+.12),blood=lambda p:step(.15,.45,nz(p,13,22))*.8); fl_=lambda p,n:.024*step(hy-.05,yh,p[:,1])+.004*np.sin(p[:,1]*90+5*noise3(p*12)); T90=R3(0,0,90)
    dress(c,'shorts',lambda p,n,q:np.where(q(ARMS)>.4,-.05,np.minimum(hy+.13-p[:,1],p[:,1]-yh)),off=.014,push=fl_,paint=ptr,smooth=8,flesh=True,group=TI,bump=lambda p:b_folds(p,.0040,6)); dress(c,'turnups',lambda p,n,q:np.where(q(ARMS)>.4,-.05,np.minimum(yh+.036-p[:,1],p[:,1]-yh+.004)),off=.021,push=fl_,paint=lambda p,n,k:ptr(p@T90,n@T90,k),smooth=6,group=TI)
    G=goat_legs(c,WO,('#9c8662','#4c3c2a'),sock=('#5e3122','#8a8250'),s=1.10,seed=3,tris=3400)
    for sd,m in (('l',1),('r',-1)): ring_locks(c,'kneelocks_'+sd,G,kn*[m,1,1]+[0,.012,0],(0,-1,0),36,WO,.034,.0100,(-.030,.034),['thigh_'+sd,'shin_'+sd],11+m,.17,None,.9,.35); wool_cuff(c,sd,WO,.026,26,21+m,1.1,(lambda p:step(-.05,.35,nz(p,30,8))*.8) if sd=='r' else None)
    # ---- bow tie, watch chain, key, mint
    zs=lambda x,y,o:sf(A([[x,y,zc+.3]]))[0]+[0,0,o]; yb=nk[1]-.012; ob=cast(S.fur,A([0,yb,nk[2]]),A([[0,0,1.]]),.2)[0][0]*[0,1,1]+[0,0,.004]
    def bow(p): a=p-ob; x=np.abs(a[:,0]); u=np.clip(x/.052,0,1); h=.009+.017*u**.8; d=np.maximum(np.abs(a[:,1]+.004*np.sin(a[:,0]*40))-h,np.maximum(x-.052,np.abs(a[:,2]-.004*np.sin(a[:,1]*260+x*60)*u+.012*u)-.0085+.003*u)); return smin(d,(np.linalg.norm(a/A([.0125,.0135,.013]),axis=1)-1)*.012,.003)
    c.part('bowtie',bow,ob-.07,ob+.07,.004,420,lambda p,n,k:(mix(tint(photo(p,n,'cloth_red_velvet',.16),'#6e1814',.5),'#c9b78e',step(.0046,.0038,np.hypot((p[:,0]+.5)%.015-.0075,(p[:,1]+.0075*(np.floor((p[:,0]+.5)/.015)%2))%.015-.0075))*.75),.06),rigid='chest',dens=1.6,flesh=False)
    sp=spline([zs(x,y,.026) for x,y in ((.0,ybt+.040),(.020,ybt+.012),(.044,ybt+.004),(.064,ybt+.018),(.080,ybt+.040))],34); CH=Mesh()
    for i in range(len(sp)-1): d=sp[i+1]-sp[i]; s_=unit(np.cross(d,[0,0,1.] if i%2 else [0,1.,.0])); m_=(sp[i]+sp[i+1])/2; h=np.linalg.norm(d)*.72; dv=unit(d); CH+=tube('x',[m_-dv*h,m_+s_*.0034,m_+dv*h,m_-s_*.0034,m_-dv*h],.0012,4,cap=False)
    c.mesh('watch',CH,lambda p,n,k:(tint(photo(p,n,'gold',.08),'#a87f28',.5),.5),bones=['spine','chest'],dens=.8)
    kb=zs(-.098,hy+.035,.074); K=tube('x',[kb+A(v) for v in ((0,0,0),(0,-.018,.002),(0,-.066,.006))],[.0032,.0036,.0034],6)+tube('x',[kb+A([math.cos(a)*.011,math.sin(a)*.013+.011,0]) for a in np.linspace(0,TAU,11)],.0030,5,cap=False)+box('x',.016,.006,.004,center=True).move(*(kb+A([.009,-.060,.006])))+box('x',.012,.006,.004,center=True).move(*(kb+A([.008,-.047,.0045])))
    c.bone('key','hips',kb+[0,.02,0],kb-[0,.06,0],.02,spring=(.2,.15,.9),skin=False); c.mesh('keym',K,lambda p,n,k:(tint(photo(p,n,'iron_rust',.08),'#6a5a48',.4),.35),rigid='key')
    b=zs(.098,ch[1]+.035,.046); g=np.random.default_rng(4); L_=Mesh()
    for i in range(9): v=unit(A([g.uniform(-.7,.8),g.uniform(.15,1.),.75])); s=unit(np.cross(v,[0,1,.2]))*.0095; e=b+v*.040; mi=b+v*.021+A([0,0,.003]); L_.add('x',[b,b+v*.018+s,e,b+v*.018-s,mi],[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,4],[2,1,4],[3,2,4],[0,3,4]],np.zeros((5,2)))
    c.mesh('mint',L_,lambda p,n,k:(tint(photo(p,n,'moss',.05),'#4a7430',.6),.1),rigid='chest')
    # ---- carving knife, teapot (modelled upright in the resting pose), tea towel over the forearm
    o,ax,f=c.grip('r'); PO=Pose(c); stand(PO,st); ax=ax if (PO.world('hand_r')[0]@ax)[2]>0 else -ax
    c.mesh('knife_h',tube('x',[o-ax*.066,o-ax*.056,o-ax*.03,o,o+ax*.036,o+ax*.052,o+ax*.060],[.010,.0150,.0125,.0118,.0130,.0118,.0125],9,flat=1.3),lambda p,n,k:(mix(tint(photo(p,n,'horn',.09),'#5c4026',.45),tint(photo(p,n,'brass',.05),'#a8823a',.3),step(.046,.048,(p-o)@ax)),.22),rigid='hand_r')
    c.mesh('knife',blade(o,ax,f,[(.058,-.013,.012),(.070,-.014,.024),(.15,-.0135,.026),(.22,-.011,.0235),(.27,-.006,.016),(.305,.000,.009),(.325,.004,.0045)],.0021),lambda p,n,k:(lambda a,h:(mix(mix(photo(p,n,'steel',.16)*A([.70,.70,.68]),'#d8dcda',step(.014,.021,h)*.55),'#4c0e0a',step(.05,.30,nz(p,20,3)+.55*(a-.20))*.92),.48))((p-o)@ax,(p-o)@f),rigid='hand_r',dens=1.4)
    back,fwd,R=posed(c,st,'hand_l'); g,gx,gf=c.grip('l'); G_=fwd(g); F=unit((R@gf)*[1,0,1]); X=A([F[2],0,-F[0]]); frm=lambda x,y,z:G_+X*x+A([0,1,0])*y+F*z; pro=[(.032,-.074),(.044,-.071),(.048,-.062),(.066,-.050),(.082,-.026),(.087,.000),(.081,.024),(.062,.044),(.054,.050),(.053,.056),(.047,.058),(.034,.068),(.012,.077),(.007,.082),(.011,.088),(.013,.095),(.009,.102),(.001,.105)]; cy,cz=-.010,.128
    tm=lathe('x',pro,20).map(lambda v:G_+X*v[:,:1]+A([0,1,0])*(v[:,1:2]+cy)+F*(v[:,2:3]+cz)); tm+=tube('x',[frm(*v) for v in spline([(0,-.040,cz+.066),(0,-.022,cz+.098),(0,.016,cz+.116),(0,.046,cz+.146)],8)],np.linspace(.023,.0105,8),9); tm+=tube('x',[frm(*v) for v in spline([(0,.034,cz-.066),(0,.060,cz-.100),(0,.044,.006),(0,.0,.0),(0,-.030,.010),(0,-.044,cz-.066)],14)],[.0085]*14,7); tm=tm.map(back)
    def pp(p,n,k):
        q=fwd(p)-G_; y=q[:,1]; z=q@F-cz; x=q@X; th=np.arctan2(x,z); r=mix('#c9bfa4','#8f8262',np.clip(.35+.6*nz(p,18),0,1))*rel(photo(p,n,'ceramic_white',.15),.7,1.2); g=np.random.default_rng(3)
        for i in range(11): a,h=g.uniform(-3.1,3.1),g.uniform(-.040,.026); da=(th-a+np.pi)%TAU-np.pi; u,v=da*.082,y-h-cy; rr=np.hypot(u,v); an=np.arctan2(v,u); s=.013*g.uniform(.8,1.3); r=mix(r,'#3f5a30',(np.abs(v+u*u*30-.004)<.0016)*(np.abs(u)<.026)*(rr>s*.5)*.85); r=mix(r,('#8f2c26','#34507c','#a8702c')[i%3],(rr<s*(.72+.28*np.cos(an*5+i)))*.92); r=mix(r,'#d8b04a',(rr<s*.28)*.95)
        r=mix(r,'#a07a2a',((np.abs(y-cy-.053)<.0035)|(y-cy>.084)|(np.abs(y-cy+.071)<.004)|(z>.137))*.9); f1,f2,_=worley(p*38); r=mix(r,'#5a4a34',step(.035,.01,f2-f1)*step(.0,.3,nz(p,9,6))*.6); return mix(r,'#3b1a10',step(.10,.42,nz(p*[1,.5,1],26,2)+.25*step(.05,.13,z))*.55),.5
    c.mesh('teapot',tm,pp,rigid='hand_l',dens=1.5,crease=60)
    bk,fw,_=posed(c,st,'forearm_l'); Ea=PO.world('forearm_l')[1]; Wa=PO.world('hand_l')[1]; md=Ea+(Wa-Ea)*.42; al=unit((Wa-Ea)*[1,0,1]); sx=A([al[2],0,-al[0]]); prof=[(.060,-.25),(.064,-.18),(.066,-.11),(.066,-.05),(.064,-.005),(.050,.040),(.026,.060),(0,.066),(-.026,.060),(-.050,.040),(-.064,-.005),(-.066,-.05),(-.066,-.11),(-.062,-.17),(-.060,-.21)]; n2=13; V=[]; sl=(Wa-Ea)[1]/np.linalg.norm((Wa-Ea)*[1,0,1])
    for i,(x,y) in enumerate(prof):
        for j in range(n2): u=j/(n2-1)-.5; dr=max(0,-y); V.append(md+al*u*(.150-.12*min(dr,.2))+sx*(x+np.sign(x)*.012*math.sin(j*1.55+i*.25)*min(1,dr*9))+A([0,y+u*.150*sl-.010*math.sin(j*1.1)*(dr>.15),0]))
    c.bone('towel','forearm_l',bk(md-[0,.03,0]),bk(md-[0,.24,0]),.05,spring=(.10,.16,1.),skin=False)
    def tow(p,n,k): q=fw(p)-md; u=q@al; y=q[:,1]; r,_=cloth('cloth_linen',.18,'#b8ab88',.7,8,dirt='#5a4a30')(p,n,k); r=mix(r,'#2f4a74',((np.abs(np.abs(u)-.044)<.005)|(np.abs(y+.180)<.007)|(np.abs(y+.160)<.003))*.75); b=step(.02,.30,nz(p,13,31)+.22*step(-.06,-.24,y)); return mix(r,mix('#5e100b','#260504',np.clip(.4+nz(p,30),0,1)),b*.92),.06+.2*b
    c.mesh('towelm',sheet_mesh(V,len(prof),n2,.0035).map(bk),tow,bones=['forearm_l','towel'],p=3)
    # ---- cuts and clips
    c.std_cuts(waist=True,hands=True); c.cut('horn_l','horn_l',.25,kind='bone'); c.cut('horn_r','horn_r',.25,kind='bone'); biped_clips(c,**st)
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.44,{'hips@':(-.02,-.03,-.05),'spine':(-10,-32,3),'head':(4,28,4),'jaw':(10,0,0),'uparm_r':(-138,0,-30),'forearm_r':(-52,0,0),'hand_r':(-15,0,0),'uparm_l':(8,0,8),'leg_l>':(0,0,.02),'leg_r>':(0,0,-.10)}),(.58,{'hips@':(.02,-.06,.15),'spine':(24,30,-4),'head':(-14,-24,-4),'jaw':(22,0,0),'uparm_r':(-46,0,20),'forearm_r':(-4,0,0),'hand_r':(10,0,0),'uparm_l':(24,0,20),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.08,16)},'snap'),(.76,{'hips@':(.02,-.06,.14),'spine':(27,33,-4),'head':(-16,-26,-4),'jaw':(8,0,0),'uparm_r':(-36,0,26),'forearm_r':(-4,0,0),'uparm_l':(24,0,20),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.08,16)}),(1.15,F0)])
    clip(c,'atk1',1.15,a1,events={'hit':.55}); clip(c,'atk2',1.25,butt(st),events={'hit':.60})
    def a3(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.42,{'spine':(-8,30,0),'head':(0,-26,0),'uparm_l':(-6,30,34),'forearm_l':(-40,0,0),'hand_l':(-18,0,0),**F0}),(.56,{'hips@':(0,-.03,.10),'spine':(16,-20,0),'head':(-10,16,0),'jaw':(24,0,0),'uparm_l':(-64,0,6),'forearm_l':(46,0,0),'hand_l':(66,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,0)},'snap'),(.8,{'hips@':(0,-.03,.10),'spine':(18,-22,0),'head':(-10,16,0),'jaw':(14,0,0),'uparm_l':(-60,0,2),'forearm_l':(44,0,0),'hand_l':(74,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,0)}),(1.2,F0)])
    clip(c,'atk_tea',1.2,a3,events={'hit':.55})
    def tea(P,t,u): stand(P,st); k={'hips@':(0,-.02,.02),'spine':(17,4,0),'head':(-4,-4,11),'uparm_l':(-34,0,4),'forearm_l':(12,0,0),'hand_l':(52,0,0),'uparm_r':(38,0,14),'forearm_r':(-34,0,0),**F0}; k2={**k,'head':(-14,-4,16),'jaw':(9,0,0),'hand_l':(58,0,0)}; seq(P,t,[(0,F0),(.8,k),(1.6,{**k,'uparm_l':(-48,0,4)}),(2.3,k2),(2.7,{**k2,'hand_l':(4,0,0),'uparm_l':(-30,0,4)}),(3.4,F0)])
    clip(c,'sig_tea',3.4,tea,events={'pour':.8,'voice':2.2})
    def bow_(P,t,u): stand(P,st); b={'hips@':(0,-.04,-.06),'spine':(46,0,0),'head':(-10,0,0),'uparm_r':(-10,0,34),'forearm_r':(-86,0,0),'uparm_l':(-34,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.12,8)}; seq(P,t,[(0,F0),(.7,b),(1.15,{**b,'head':(-34,0,8),'jaw':(6,0,0)}),(1.9,F0)])
    clip(c,'sig_bow',1.9,bow_); clip(c,'talk',3.6,chat(st),True); return c
def butt(st):
    def f(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.46,{'hips@':(0,-.05,-.12),'spine':(-6,0,0),'neck':(16,0,0),'head':(34,0,0),'uparm_l':(24,0,26),'uparm_r':(30,0,-26),'leg_l>':(0,0,.02),'leg_r>':(0,0,-.16)}),(.62,{'hips@':(0,-.10,.24),'spine':(42,0,0),'neck':(18,0,0),'head':(18,0,0),'uparm_l':(46,0,34),'uparm_r':(52,0,-34),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.10,20)},'snap'),(.80,{'hips@':(0,-.08,.22),'spine':(30,8,0),'head':(-16,0,10),'jaw':(14,0,0),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.10,20)}),(1.25,F0)])
    return f
def chat(st,arm='r',a=16):
    def f(P,t,u): w=wave; m=-1 if arm=='r' else 1; stand(P,st); P.rot('jaw',max(0,9*abs(w(u*7))*(.6+.4*w(u*2,.1)))); P.rot('head',3*w(u*3),7*w(u,.1),5*w(u*2,.3)); P.rot('spine',1.5*w(u*2),3*w(u),0); P.rot('uparm_'+arm,-a-10*w(u*2),0,m*8*w(u,.2)); P.rot('forearm_'+arm,-26-12*w(u*2,.15)); P.foot('leg_l'); P.foot('leg_r')
    return f

# ------------------------------------------------------------------ THE FLOCK
def bow3(c,name,o,R,w,h,paint,rigid,tails=0.):
    """a tied ribbon bow: two puffed loops, a knot, two tails. R = columns side, up, front"""
    def f(p):
        a=(p-o)@R; x=np.abs(a[:,0]); u=np.clip(x/w,0,1); H=h*(.30+.70*u**.7); th=.010*w/.05; loop=np.maximum(np.abs(a[:,1]-.10*h*np.sin(u*3))-H,np.maximum(x-w,np.abs(np.abs(a[:,2]+.02*u*0)-th*np.sin(np.clip(u*1.08,0,1)*np.pi)*.8)-.0035)); loop=loop+.0012*np.sin(np.arctan2(a[:,1],x+.01)*16); d=smin(loop,(np.linalg.norm(a/A([.22*w,.42*h,.30*w]),axis=1)-1)*.2*w,.004)
        if tails: q=np.stack([x,a[:,1],a[:,2]],1); v=q-A([.25*w,-.2*h,0]); y=-v[:,1]; d=np.minimum(d,np.maximum(np.maximum(np.abs(v[:,0]-y*.35)-.22*w-.06*y,np.abs(v[:,2]-.12*y+.004*np.sin(y*90))-.0028),np.maximum(-y,y-tails+.35*np.abs(v[:,0]-y*.35))))
        return d
    e=max(w,h)*1.5+tails; c.part(name,f,o-e,o+e,.0045,900,paint,rigid=rigid,dens=1.3,flesh=False)
def lady(id,nm,hp,note,weapon,wool,mask_args,skin,Hh=1.56,weight=.8,muscle=.35,age=.5,hunch=6,sheepk={},fl=(1.,1.,1.),hem=.30,waist=0.,sleeve=.5,cl=None,ears=None,hood=False,nub=(1.,1.),st={},look={},mouth=.3,mass=60,op=OPEN,prop={},legs=('#a8946e','#54432f'),sash=None):
    """a faun lady: woman's body, ewe's head, fitted bodice, full skirt, wool at every opening, goat legs"""
    c=Creature(id,nm,'burrow','a8',hp,note=note,weapon=weapon,mass=mass,tex=2048); c.H=Hh; w=sheep(**{**dict(size=1.16,roman=.6,W=.94,L=.95),**sheepk})
    human(c,H=Hh,gender=0,age=age,muscle=muscle,weight=weight,hunch=hunch,neckf=6,armdown=54,elbow=16,stance=2,toeout=9,curl_l=.35,curl_r=1.,skin='middleage_lightskinned_female_diffuse',warp=w,mouth=mouth,prop={'hand':1.05,**prop},face={**op,'torso/torso-scale-horiz-incr':-.9,**LR('armslegs/#-upperarm-shoulder-muscle-incr',-1.),**LR('armslegs/#-upperarm-muscle-incr',-.8)},hide=hands_only(c,w)); J=c.h; hy=J('hips')[1]; nk=J('neck'); S=Fleece(c,w,wool,*fl,seed=hp)
    c.parts[0].update(dens=2.1,paint=faun_skin(c,S.face_paint(**mask_args),dirty_hands(c,skin,seed=hp,blood=.55)),bump=S.bump); S.eyes(**look); S.teeth(8,h=.011,miss=((False,5),) if hp==12 else ())
    for sd,m in (('l',1),('r',-1)):
        S.ear(sd,ears,.028,mask_args['face'],mask_args['dark'],'#8a5650'); n=nub[0] if sd=='l' else nub[1]; P=A([[.030,.130,.012],[.036,.185,.018],[.044,.222,.018],[.056,.246,.010],[.070,.258,-.004]])*[m,1,1]; P=A([S.o+v*S.K for v in P[:3+int(2*n)]]); S.put_horn(sd,spline(P,24),.0200,7,3,depth=.12,tip=.30,pw=.5)
    fla=np.linalg.norm(J('hand_l')-J('forearm_l')); ul=np.linalg.norm(J('forearm_l')-J('uparm_l')); lf=lambda p:c.loc(sym(p),'forearm_l')[:,1]; lu=lambda p:c.loc(sym(p),'uparm_l')[:,1]; wy=hy+.105+waist; arms=ARMS
    def bod(p,n,q): a=np.where(sleeve<1,ul*2*sleeve-lu(p),fla*(sleeve-1)-lf(p)); return np.where(q(arms)>.55,a,np.minimum(p[:,1]-wy+.03,nk[1]+.012-p[:,1]-.45*(p[:,2]-nk[2])))
    puff=lambda p,n:(.030*np.sin(np.clip(lu(p)/(ul*2*sleeve),0,1)*np.pi)**.7*(np.abs(p[:,0])>.15)*(1+.25*np.sin(np.arctan2(p[:,1]-J('uparm_l')[1],p[:,2])*9)) if sleeve<.6 else .010*np.exp(-((np.abs(p[:,0])-J('uparm_l')[0]-.02)/.03)**2))+.003*np.sin(p[:,1]*120+3*noise3(p*14))*(np.abs(p[:,0])<.2)
    dress(c,'bodice',bod,off=.016,push=puff,paint=cl,smooth=5,group=TI,flesh=True,bump=lambda p:b_folds(p,.0035,7))
    fold=lambda p,n:(.012+.055*step(wy,hem,p[:,1]))*(1+.55*np.sin(np.arctan2(p[:,0],p[:,2])*13+2.2*nz(p,3,hp)))*step(wy+.03,wy-.06,p[:,1]); dress(c,'skirt',lambda p,n,q:np.minimum(wy+.02-p[:,1],p[:,1]-hem-.012*np.sin(np.arctan2(p[:,0],p[:,2])*13)),off=.026,push=fold,paint=cl,smooth=4,group='f_helper-skirt',flesh=True,bump=lambda p:b_folds(p,.0035,6))
    dress(c,'sash',lambda p,n,q:np.where(q(arms)<.4,.030-np.abs(p[:,1]-wy),-.05),off=.040,push=lambda p,n:.004*np.sin(p[:,1]*240+2*noise3(p*20)),paint=sash or cl,smooth=4,group=TI)
    if sleeve<1:                                                                                             # bare forearms are fleece down to the wrist
        def lump(p,n): f1,_,_=worley(p*40); return .012*(.9-f1*1.2)
        dress(c,'armwool',lambda p,n,q:np.where(q(arms)>.55,np.minimum(lu(p)-ul*2*sleeve+.03,fla-.004-lf(p)),-.05),off=.014,push=lump,paint=wool_paint(wool,None,1,3),smooth=2,flesh=True,bump=lambda p:b_wool(p,.7))
    G=goat_legs(c,wool,legs,s=1.0,seed=hp,tris=3000,knee=.95)
    for sd,m in (('l',1),('r',-1)): ring_locks(c,'kneelocks_'+sd,G,J('shin_l')*[m,1,1]-[0,.02,0],(0,-1,0),22,wool,.034,.0095,(-.03,.03),['thigh_'+sd,'shin_'+sd],11+m,.17,None,.9,.35); wool_cuff(c,sd,wool,.026,24,21+m,1.05)
    c.std_cuts(waist=True,hands=True); biped_clips(c,**st); clip(c,'talk',3.6,chat(st),True); return c,S,w,dict(hy=hy,nk=nk,wy=wy,fold=fold,lf=lf,fla=fla)
def ewely():
    """book: docile faun of the flock, nub horns, polka-dot dress, bow on top of the head, fluffy wool out of the clothes, jet black eyes. ours: plump, snow-white and a little cross-stitched, apron with yesterday's guest on it, rolling pin with hair stuck to it, flour on the nose"""
    dots=cloth('cloth_polka',.42,None,0,3,dirt='#2c1410',worn='#b9746a',blood=lambda p:step(.25,.5,nz(p,11,4))*.7,lowdirt=(.28,.46)); st=dict(pose={'spine':(3,0,0),'head':(6,0,-9)},arm_l=(18,20,50),arm_r=(6,18,34),breath=1.2,sway=2.6,look=1.,stride=.42,step=1.15,waddle=5,bob=.02,swing=10,lean=3,runlean=12,runstep=.6,lift=.07)
    c,S,w,q=lady('ewely','Ewely',8,'Docile faun: polka dots, apron, rolling pin.','rolling pin',('#dcd3bb','#75664c'),dict(face='#d9ceb4',dark='#9c8a6c',muzzle='#a88a74',nose='#9a6660',lip='#7a4a42',tear='#5a4030',blood=.35,seed=6),'#c4937c',weight=1.0,muscle=.1,sheepk=dict(size=1.18,muzzle=1.15,roman=.3,L=.88,W=1.02),fl=(1.35,1.3,1.35),hem=.34,sleeve=.42,cl=dots,ears=[(.060,.118,-.022),(.124,.096,-.010),(.172,.030,.012)],sash=cloth('cloth_linen',.22,'#bdb193',.7,9,dirt='#5a4630'),st=st,mass=72)
    hy,nk,wy,fold=q['hy'],q['nk'],q['wy'],q['fold']; gore=lambda p:np.maximum(step(.0,.30,nz(p*[1,.6,1],9,14)+.12*np.cos(p[:,0]*12)-.02),0)*step(wy+.24,wy+.02,p[:,1])
    def ap(p,n,k): r,g=cloth('cloth_linen',.22,'#c9bea2',.7,9,dirt='#7a6040',blood=gore)(p,n,k); ed=(np.abs(np.abs(p[:,0])-.118)<.004)|(np.abs(p[:,1]-.462)<.004); return mix(r,'#7a2420',ed*.7),g
    dress(c,'apron',lambda p,n,z:np.where(p[:,2]>.02,np.minimum(np.minimum(.135+.05*step(wy,.45,p[:,1])-np.abs(p[:,0]),wy+.012-p[:,1]),p[:,1]-.435-.010*np.abs(np.sin(p[:,0]*52))),-.05),off=.036,push=lambda p,n:fold(p-n*.008,n)+.006,paint=ap,smooth=3,group='f_helper-skirt',bump=lambda p:b_folds(p,.003,6))
    dress(c,'bib',lambda p,n,z:np.where((p[:,2]>.02)&(z(ARMS)<.4),np.minimum(.088-np.abs(p[:,0]),np.minimum(p[:,1]-wy+.02,nk[1]-.085-p[:,1])),-.05),off=.024,paint=ap,smooth=5,group=TI); 0
    rib=cloth('cloth_red_velvet',.20,'#7c1f22',.55,5,dirt='#2a0c0a'); b=w.at(.0,.212,.016); R=np.stack([unit(A([1,.10,0])),unit(A([-.10,1,-.15])),unit(A([0,.15,1]))],1); bow3(c,'bow',b+[0,.030,0],R,.098,.058,rib,'head',.0); back=c.pts['surf'](A([[0,wy+.01,-.4]]))[0]; bow3(c,'sashbow',back+[0,0,-.075],np.stack([A([1.,0,0]),A([0,1.,0]),A([0,0,1.])],1),.105,.050,ap,'spine',.20)
    o,ax,f=c.grip('r'); PO=Pose(c); stand(PO,st); ax=ax if (PO.world('hand_r')[0]@ax)[2]>0 else -ax; prof=[(-.060,.0),(-.058,.011),(-.045,.0145),(-.01,.012),(.030,.0125),(.050,.0145),(.056,.010),(.060,.010),(.062,.029),(.068,.032),(.285,.032),(.291,.029),(.293,.010),(.300,.010),(.306,.0145),(.36,.013),(.378,.011),(.381,.0)]
    c.mesh('pin',tube('x',[o+ax*a for a,_ in prof],[max(r,.0008) for _,r in prof],12),lambda p,n,k:(lambda a:(mix(mix(tint(photo(p,n,'wood_rough',.20),'#8a6238',.55),'#cdbf9e',step(.0,.4,nz(p,16,3))*(a<.2)*.5),mix('#560f0b','#200504',np.clip(.4+nz(p,40),0,1)),step(.02,.22,nz(p,17,9)+.9*(a-.22))*(a>.06)*.92),.12))((p-o)@ax),rigid='hand_r',dens=1.4)
    def pinhit(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.52,{'hips@':(0,-.02,-.05),'spine':(-13,-20,0),'head':(10,16,8),'jaw':(16,0,0),'uparm_r':(-150,0,-16),'forearm_r':(-40,0,0),'uparm_l':(-40,0,40),'forearm_l':(-40,0,0),'leg_l>':(0,0,.02),'leg_r>':(0,0,-.08)}),(.66,{'hips@':(0,-.07,.14),'spine':(32,16,0),'head':(-18,-10,0),'jaw':(24,0,0),'uparm_r':(-40,0,8),'forearm_r':(-4,0,0),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)},'snap'),(.84,{'hips@':(0,-.07,.13),'spine':(34,16,0),'head':(-18,-10,0),'uparm_r':(-28,0,8),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)}),(1.3,F0)])
    clip(c,'atk1',1.3,pinhit,events={'hit':.63}); clip(c,'atk2',1.25,butt(st),events={'hit':.60})
    def roll(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-2.7)/.5)); s=wave(t*1.25); P.rot('spine',(20+5*s)*k); P.rot('head',(10-5*s)*k,0,8*wave(t*.6)*k); P.rot('uparm_l',(-24-16*s)*k,0,-16*k); P.rot('uparm_r',(-30-16*s)*k,0,16*k); P.rot('forearm_l',(-20+14*s)*k); P.rot('forearm_r',(-24+14*s)*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_roll',3.2,roll,events={'voice':1.2})
    def curt(P,t,u): stand(P,st); b={'hips@':(0,-.11,0),'spine':(12,0,0),'head':(14,0,-10),'uparm_l':(16,0,22),'forearm_l':(24,0,0),'uparm_r':(4,0,-14),'leg_l>':(0,0,.05),'leg_r>':(-.02,0,-.14,18)}; seq(P,t,[(0,F0),(.7,b),(1.1,b),(1.8,F0)])
    clip(c,'sig_curtsy',1.8,curt); return c
def shorny():
    """book: suspicious faun of the flock, nub horns, black lace dress, wool out of the clothes, jet black eyes. ours: gaunt, soot-faced, one horn snapped off, high lace ruff and mourning shawl for a husband she ate, long larding needle with a gut thread"""
    Y0=[0.]; base=cloth('cloth_black_lace',.30,'#24202a',.55,4,dirt='#1a120e',worn='#4a4450',lowdirt=(.12,.34)); 
    def lace(p,n,k):                                                                                          # rosettes and net over a wine-coloured lining
        r,g=base(p,n,k); u=np.arctan2(p[:,0],p[:,2])*.19; q=np.stack([u,p[:,1],u*0],1); f1,f2,i=worley(q*16); net=np.minimum(np.abs(((u+p[:,1])/.016)%1-.5),np.abs(((u-p[:,1])/.016)%1-.5)); ro=(f1<.30)&(np.sin(f1*60)>-.2); lin=mix('#4a1822','#22101a',np.clip(.5+nz(p,7,2),0,1)); hole=step(.10,.20,net)*(f1>.33); return mix(mix(r,lin,hole*.75),'#5c5560',ro*.55),g
    st=dict(pose={'spine':(9,0,0),'neck':(8,0,0),'head':(-12,14,3)},arm_l=(30,10,74),arm_r=(10,12,58),breath=.9,sway=1.2,look=3.5,twitch=.5,stride=.50,step=1.0,waddle=1,bob=.012,swing=6,lean=8,runlean=20,runstep=.52,lift=.08)
    c,S,w,q=lady('shorny','Shorny',12,'Suspicious faun: black lace, larding needle.','larding needle',('#a39a88','#3d352c'),dict(face='#5d4c42',dark='#1f1815',muzzle='#2a201c',nose='#4a3532',lip='#3a2422',tear='#8a7a66',blood=.7,seed=9,mask=lambda q_,r,p,lk:mix(r,'#b8a88c',np.clip(step(.024,.010,chain(q_,[(.046,.150,.070),(.062,.152,.050),(.074,.142,.030)],[.001,.003,.001]))*.55+step(.020,.0,np.abs(q_[:,0]))*step(.10,.16,q_[:,1])*step(.03,.09,q_[:,2])*.30,0,.7)*np.clip(.7+lk,0,1))),'#8f7266',Hh=1.60,weight=.25,muscle=.20,age=.80,hunch=20,sheepk=dict(size=1.12,roman=1.7,W=.84,L=1.10,muzzle=.85),fl=(.75,.6,.8),hem=.13,sleeve=1.78,cl=lace,ears=[(.060,.122,-.024),(.118,.142,-.028),(.176,.150,-.044)],nub=(1.,0.),sash=lambda p,n,k:(mix(tint(photo(p,n,'leather_old',.2),'#1e1718',.7),'#6a5f58',step(.0022,.001,np.abs(np.abs(p[:,1]-A(Y0))-.022))*.6),.12),st=st,look={},mouth=.18,mass=48,op={k:.55 for k in OPEN},prop={'finger':(1.25,.92),'neck':(1.12,.95)},legs=('#4a3d34','#1c1613'))
    Y0[:]=[q['wy']]; hy,nk,wy,fold,lf,fla=[q[k] for k in('hy','nk','wy','fold','lf','fla')]; g=np.random.default_rng(2)
    # standing ruff of lace points, mourning shawl, jet brooch
    n=46; th=np.linspace(0,TAU,n,endpoint=False); ce=nk+A([0,.018,.004]); V=[]
    for r_,y in ((.052,-.030),(.074,.004),(.098,.022),(.118,.020)): V+=[ce+A([math.sin(a)*(r_+.007*(-1)**i*(r_>.06)+(.012*(i%2)*(r_>.11))),y+.012*(-1)**i*(r_>.06)-.35*math.cos(a)*(r_-.05)-.25*r_*math.cos(a),math.cos(a)*r_]) for i,a in enumerate(th)]
    V=A([V[k*n+(i%n)] for k in range(4) for i in range(n+1)]); c.mesh('ruff',sheet_mesh(V,4,n+1,.003),lambda p,nn,k:(mix(base(p,nn,k)[0],'#6a6070',step(.104,.112,np.linalg.norm((p-ce)*[1,.3,1],axis=1))*.6),.05),bones=['chest','neck'],dens=1.2,crease=180)
    dress(c,'shawl',lambda p,n_,z:np.where(z(['forearm_l','forearm_r','hand_l','hand_r'])>.3,-.05,np.minimum(np.minimum(p[:,1]-(nk[1]-.17-.10*step(.06,-.06,p[:,2])*np.clip(1-np.abs(p[:,0])/.2,0,1)-.012*np.abs(np.sin(p[:,0]*70))),nk[1]-.004-p[:,1]),np.where(p[:,2]>.02,np.abs(p[:,0])-.030-.5*np.clip(nk[1]-.10-p[:,1],0,1),1.))),off=.034,push=lambda p,n_:.006*np.sin(p[:,0]*46+p[:,1]*20),paint=cloth('cloth_black_lace',.22,'#3a3440',.6,8,dirt='#231712',worn='#6a626c'),smooth=6,group=TI,bump=lambda p:b_folds(p,.004,7))
    b=cast(S.fur,A([0,nk[1]-.02,nk[2]]),A([[0,0,1.]]),.2)[0][0]*[0,1,1]+[0,0,.012]; c.mesh('brooch',lathe('x',[(.004,-.006),(.017,-.004),(.019,0),(.015,.003),(.012,.006),(.0004,.009)],12).map(lambda v:b+np.stack([v[:,0],v[:,2]*1.25,v[:,1]],1)),lambda p,n_,k:(np.where((np.linalg.norm((p-b)*[1,.8,0],axis=1)<.0135)[:,None],col('#5a0d14')*.9,tint(photo(p,n_,'silver',.05),'#8a8378',.4)),.6),rigid='chest')
    o,ax,f=c.grip('r'); PO=Pose(c); stand(PO,st); ax=ax if (PO.world('hand_r')[0]@ax)[2]>0 else -ax; c.mesh('needle',tube('x',[o-ax*.10,o-ax*.085,o-ax*.060,o,o+ax*.22,o+ax*.31,o+ax*.36],[.004,.0085,.0060,.0052,.0050,.0038,.0004],8),lambda p,n_,k:(mix(photo(p,n_,'steel',.12)*.75,'#560f0b',step(.0,.25,nz(p,24,3)+1.6*((p-o)@ax-.20))*.9),.5),rigid='hand_r'); t0=o-ax*.092; c.bone('thread','hand_r',t0,t0-A([0,.26,0]),.01,spring=(.10,.12,1.),skin=False); c.mesh('gut',tube('x',spline([t0+ax*.004,t0-A([.012,.05,0]),t0-A([-.010,.13,.012]),t0-A([.012,.20,0]),t0-A([0,.27,.01])],14),.0019,4),lambda p,n_,k:(mix('#a8705c','#5a1a14',.5+nz(p,60)),.4),bones=['hand_r','thread'],p=3)
    up={'hips@':(-.02,-.05,-.06),'spine':(4,-38,0),'head':(0,32,0),'uparm_r':(40,0,-14),'forearm_r':(-50,0,0),'uparm_l':(-20,20,20),'leg_l>':(0,0,.04),'leg_r>':(0,0,-.10)}; dn={'hips@':(.01,-.08,.18),'spine':(20,34,0),'head':(-14,-28,0),'jaw':(16,0,0),'uparm_r':(-70,0,14),'forearm_r':(40,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.08,16)}
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.40,up),(.52,dn,'snap'),(.68,dn),(1.1,F0)])
    def a2(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.38,up),(.50,dn,'snap'),(.72,{**up,'hips@':(0,-.03,.08),'leg_l>':(0,0,.20),'leg_r>':(0,0,-.04)}),(.84,dn,'snap'),(1.35,F0)])
    clip(c,'atk1',1.1,a1,events={'hit':.50}); clip(c,'atk2',1.35,a2,events={'hit':.48,'hit2':.82})
    def sniff(P,t,u): stand(P,st); k=ease(t/.6)*(1-ease((t-2.4)/.6)); s=wave(t*.55); P.rot('spine',14*k,24*s*k,0); P.rot('neck',12*k); P.rot('head',-20*k+4*wave(t*3.2)*k,24*s*k,8*s*k); P.move('hips',0,-.04*k,.03*k); P.foot('leg_l'); P.foot('leg_r')
    def sew(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-2.6)/.5)); s=wave(t*.95,-.25)*.5+.5; P.rot('head',16*k,2*k,-6*k); P.rot('uparm_r',(-14-34*s)*k,0,(20-40*s)*k); P.rot('forearm_r',(-30-10*s)*k); P.rot('uparm_l',-14*k,0,-14*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_sniff',3.,sniff,events={'voice':.9}); clip(c,'sig_sew',3.1,sew); return c
ALL=[ramius,ewely,shorny]
