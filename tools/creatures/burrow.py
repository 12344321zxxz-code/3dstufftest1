"""The fauns and the uncanny things of the western burrow: Ramius and his two ladies, the skulls, the armchairs, Huugal, two wizards and a silver gnome."""
from creatures.anim import *
TAU=2*math.pi
# ------------------------------------------------------------------ small tools
def posed(c,st,bone):
    """(back,fwd,R): a prop can be modelled where it IS in the resting stance. back: stance -> rest pose, fwd: rest pose -> stance"""
    P=Pose(c); stand(P,st); R,o=P.world(bone); h=c.h(bone); return (lambda v:(A(v,float)-o)@R+h),(lambda v:(A(v,float)-h)@R.T+o),R
def blade(o,ax,ed,prof,th=.0016):
    """knife blade: prof=[(along,spine,edge),...] measured along ax and towards the cutting side ed"""
    ax,ed=unit(ax),unit(ed); s=np.cross(ax,ed); V=[]; F=[]
    for a,b,e in prof: V+=[o+ax*a+ed*b+s*th,o+ax*a+ed*b-s*th,o+ax*a+ed*e]
    for i in range(len(prof)-1):
        for j in range(3): a,b=i*3+j,i*3+(j+1)%3; F+=[[a,b,b+3],[a,b+3,a+3]]
    F.append([0,2,1]); return Mesh().add('x',V,F,np.zeros((len(V),2)))
def tooth(p,out,up,w,h,d=.006,round_=.62):
    """one human tooth: p = middle of the gum line, out = where it looks, up = direction of growth"""
    out,up=unit(out),unit(up); x=np.cross(up,out); pr=[(-.38,-.25),(.38,-.25),(.5,round_),(.33,1.),(-.33,1.),(-.5,round_)]; V=[p+x*a*w+up*b*h+out*d*(.5 if -.2<b<.9 else .25) for a,b in pr]+[p+x*a*w*.8+up*b*h-out*d*.5 for a,b in pr]
    F=[[0,1,2],[0,2,5],[5,2,3],[5,3,4]]+[f for i in range(6) for f in ([i,i+6,(i+1)%6+6],[i,(i+1)%6+6,(i+1)%6])]
    n=np.cross(V[1]-V[0],V[2]-V[0]); F=F if n@out>0 else [f[::-1] for f in F]; return Mesh().add('x',V,F,np.zeros((12,2)))
def horn(path,r0,ridges=20,seg=8,tip=.10,depth=.26,pw=.75,flat=.82):
    """ringed ram horn along a dense path -> (Mesh, sample points) ; the points are for painting (how far along am I)"""
    P=A(path,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); L/=L[-1]; n=ridges*2+1; t=np.linspace(0,1,n)**.88; Q=np.stack([np.interp(t,L,P[:,k]) for k in range(3)],1); r=r0*np.maximum((1-t)**pw,tip*(1-t)+.02); r=r*np.where(np.arange(n)%2,1.,1-depth*(1-t*.6)); s=np.linspace(0,n-1,n*4-3); S=np.stack([np.interp(s,np.arange(n),Q[:,k]) for k in range(3)]+[np.interp(s,np.arange(n),t),np.abs((s%2)-1)],1); return tube('x',Q,r,seg,flat=flat),S
def along(p,S):
    """columns 3.. of the nearest sample of the line S (n,3+k): fraction along, depth in the groove"""
    o=np.zeros((len(p),S.shape[1]-3)); 
    for a in range(0,len(p),20000): q=p[a:a+20000]; o[a:a+20000]=S[np.argmin(((q[:,None]-S[None,:,:3])**2).sum(2),1),3:]
    return o
def horn_paint(S,n,base='#c2a878',dark='#3d2a18',tip='#1d1510',seed=0):
    def f(p,nn,k):
        t,g=along(p,S).T; c=mix(base,dark,.10+.7*nz(p,22,seed)); c=mix(c,dark,step(.45,1.,g)*.85); c=mix(c,tip,step(.72,1.,t)); c=mix(c,'#5d6a35',step(.25,.6,nz(p,16,seed+3))*step(.4,.0,t)*.5); return c*(1+.16*nz(p,120,seed))[:,None],.35+.2*t
    return f
def tweed(u,v,p,base,dark,fleck,line,s=.024,win=.095,seed=0):
    """chunky herringbone with a window-pane line and coloured flecks; u,v = metres along the cloth"""
    z=np.abs((u/s)%1-.5)*2; w=np.sin(TAU*(v/(s*.62)+z*.85)); c=mix(dark,base,step(-.55,.55,w)*.75+.25*nz(p,7,seed)+.12); a=np.minimum(np.abs((u/win)%1-.5),np.abs((v/win)%1-.5))*win; c=mix(c,line,step(.0042,.0022,a)*.75); c=mix(c,fleck,step(.42,.62,noise3(p*230+seed))*.8); return c*(1+.10*nz(p,60,seed))[:,None]
def nr_(V,F):
    """vertex normals, for giving cloth a second side"""
    V=A(V); F=A(F); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V)
    for k in range(3): np.add.at(o,F[:,k],n)
    return o/(np.linalg.norm(o,axis=1)[:,None]+1e-9)
# ------------------------------------------------------------------ the sheep
class Sheep:
    """head of a sheep that learned to smile. Everything in head space (origin = top of the neck, y up, z front), scale s. L = muzzle length, grin = half opening of the lips, curl = corners up"""
    def __init__(s,c,sc=1.,L=1.,roman=.010,cheek=1.,wide=1.,eye=(.061,.124,.062),er=.021,look=(.55,.0,.83),up=.012,low=.011,slant=0.,grin=.009,curl=.004,poll=1.,chops=1.,ruff=1.,lump=.012,age=0.,jowl=0.,cell=40,extra=None):
        s.__dict__.update({k:v for k,v in locals().items() if k!='s'}); c.B('neck')['r']=.10; s.hd=c.h('head'); s.S=A([wide,1,1])*sc; s.E=A(eye,float); s.lk=unit(look); s.ux=unit(np.cross([0,1,0],s.lk)); s.uy=np.cross(s.lk,s.ux)
        z=s.Z; s.mp=[z(0,.013,.228),z(.024,.014,.214),z(.040,.019+curl*.5,.170),z(.050,.027+curl*1.5,.128)]; f=lambda v:tuple(A(v,float)*s.S); c.face(eye=f(s.E),jaw=(f((0,.045,.0)),f(z(0,-.030,.19))),mouth=f(z(0,.014,.215)),soft=.004*sc)
    def Z(s,x,y,z): return A([x,y,.06+(z-.06)*s.L if z>.06 else z],float)
    def at(s,v): return s.hd+A(v,float)*s.S
    def a(s,p): return (p-s.hd)/s.S
    def mouth(s,q): z=s.Z; return np.minimum(chain(q,s.mp,[s.grin,s.grin*1.05,s.grin*.80,.0048]),ell(q,z(0,.013,.150),A([.034,.010+s.grin*.4,.080])))
    def fur(s,q):
        """wool: crown, nape, mutton chops, ruff"""
        e=ell; w=e(q,(0,.182,-.022),A([.056,.036+.012*s.poll,.060])*(.8+.2*s.poll)); w=smin(w,e(q,(0,.085,-.078),(.074,.105,.050)),.03)
        if s.chops: w=smin(w,e(q,(.064,.040,.012),A([.022,.054,.036])*(.6+.4*s.chops)),.012)
        if s.ruff: w=smin(w,e(q,(0,-.050,-.012),A([.080,.050,.078])*(.7+.3*s.ruff)),.03)
        f1,_,_=worley(q*s.cell+.25*np.stack([noise3(q*30+o) for o in (0,9,20)],1)); return w-s.lump*(.9-f1*1.25)
    def skull(s,q):
        z=s.Z; e=ell; d=e(q,(0,.112,-.012),(.076,.086,.096)); d=smin(d,e(q,(.044,.143,.046),(.040,.022,.044)),.02); d=smin(d,chain(q,[z(0,.132,.052),z(0,.104+s.roman,.125),z(0,.066,.196)],[.054,.042,.033]),.025); d=smin(d,e(q,z(0,.048,.203),(.040,.034,.037)),.018); d=smin(d,chain(q,[z(.024,.050,.080),z(.016,.045,.140),z(.006,.046,.190)],[.034,.031,.033]),.02)
        d=smin(d,e(q,(.048,.056,.045),A([.032,.048,.064])*s.cheek),.022); d=smin(d,chain(q,[(.034,.028,.01),z(.022,-.004,.11),z(0,-.012,.180)],[.034+s.jowl,.025+s.jowl*.6,.021]),.014); d=smin(d,e(q,z(0,-.013,.198),(.028,.018,.029)),.010)
        d=smin(d,cap(q,(0,-.07,-.02),(0,.07,-.020),.056,.060),.04); d=smin(d,e(q,z(.021,.055,.226),(.0165,.0135,.0125)),.007)                                       # neck, nostril wings
        for o in (1,-1): d=smin(d,chain(q,[v+A([0,o*(s.grin+.0055),.001]) for v in s.mp],[.0075,.0078,.0075,.0065]),.008)                                                 # lips
        d=smax(d,-s.mouth(q),.004); d=smax(d,-chain(q,[z(.009,.046,.242),z(.020,.053,.241),z(.031,.064,.226)],[.0035,.0062,.0035]),.004); d=smax(d,-cap(q,z(0,.047,.243),z(0,.026,.239),.0022,.0030),.004)
        v=q-s.E; r=np.linalg.norm(v,axis=1); x,y=v@s.ux,v@s.uy; sl=s.slant*x; ov=np.sqrt(np.clip(1-(x/(s.er*1.02))**2,0,1)); d=smax(d,-(r-s.er*1.03),.003); sh=np.abs(r-s.er*1.22)-s.er*.20; lid=np.minimum(smax(sh,-(y-s.up*ov+sl),.002),smax(sh,(y+s.low*ov+sl),.002)); d=smin(d,smax(lid,-(v@s.lk)-.006,.004),.009)
        d=smax(d,-chain(q,[s.E+[-.012,-.014,.016],s.E+[-.020,-.040,.040],z(.030,.062,.14)],[.0035,.005,.002]),.010)                                                      # tear duct
        if s.age: d=d-s.age*.0022*np.sin(230*(q[:,1]+.35*q[:,2]))*step(.03,.0,np.abs(q[:,2]-.10))*step(.02,.035,q[:,0])
        if s.extra: d=s.extra(q,d)
        return d
    def __call__(s,p): return local(p,s.at((0,.06,.06)),.27*s.sc*max(1,s.L),lambda p:(lambda q:smin(s.skull(q),s.fur(q),.005)*s.sc)(sym(s.a(p))))
    def ear(s,side,pts,w=.030,spring=(.35,.22,.5)):
        """leaf ear hanging from a spring bone; pts = root, middle, tip in head space of the left ear"""
        m=1 if side=='l' else -1; P=[s.at(A(v)*[m,1,1]) for v in pts]; c=s.c; c.bone('ear_'+side,'head',P[0],P[2],.02*s.sc,spring=spring,skin=False); ax=unit(P[2]-P[0]); L=np.linalg.norm(P[2]-P[0]); fr=unit(A([m*.25,.1,1.])-ax*(A([m*.25,.1,1.])@ax)); sd=np.cross(ax,fr); w=w*s.sc
        rows=[(-.12,.35,.5),(.08,.62,.55),(.32,1.,.45),(.58,.92,.35),(.82,.55,.2),(1.,.06,0.)]; V=[]; F=[]
        for t,wd,cup in rows:
            o=(1-t)**2*P[0]+2*t*(1-t)*(2*P[1]-.5*P[0]-.5*P[2])+t*t*P[2] if t>0 else P[0]+(P[1]-P[0])*t*2
            V+=[o+sd*w*wd*.98,o+fr*w*wd*.10-sd*0-fr*w*cup*.7,o-sd*w*wd*.98,o-fr*w*(cup*.7+.30*wd)]
        for i in range(len(rows)-1):
            for j in range(4): a,b=i*4+j,i*4+(j+1)%4; F+=[[a,b,b+4],[a,b+4,a+4]]
        V=A(V); n=np.cross(V[1]-V[0],V[5]-V[0]); ce=V[:8].mean(0); 
        if n@(V[[0,1,5]].mean(0)-ce)<0: F=[f[::-1] for f in F]
        s.earf=getattr(s,'earf',{}); s.earf[side]=(P[0],ax,sd,fr,L,w); return Mesh().add('x',V,F,np.zeros((len(V),2)))
    def ear_paint(s,side,out,rim,inn):
        o,ax,sd,fr,L,w=s.earf[side]
        def f(p,n,k): q=p-o; t=q@ax/L; x=(q@sd)/w; i=step(.15,.5,n@fr)*step(.75,.45,np.abs(x))*step(1.,.8,t); c=c_hair(p,n,out,rim,ax,seed=3); c=mix(c,inn,i*.85); c=mix(c,col(inn)*.5,i*step(.35,.0,np.abs(x))*.6); return c,.15+.15*i
        return f
    def teeth(s,n=8,w=.0082,h=.0145,gap=0.,z0=.2265,low=True,seed=1,miss=()):
        """human teeth, upper row on the head, lower row on the jaw -> (upper, lower) meshes"""
        r=np.random.default_rng(seed); o=[]
        for up in (1,-1):
            M=Mesh()
            for i in range(n):
                if (up,i) in miss: continue
                x=(i-(n-1)/2)*w*(1+gap); zz=z0-(0 if up>0 else .003)-17*x*x; ww=w*(1.12 if abs(i-(n-1)/2)<1 and up>0 else .92); p=s.at(s.Z(x,.013+up*(s.grin+.0045)+abs(x)*.05,zz)); M+=tooth(p,A([34*x*s.S[0],r.uniform(-.1,.1),1.]),A([r.uniform(-.06,.06),-up,0]),ww*s.S[0],(h if up>0 else h*.80)*s.sc*r.uniform(.92,1.06),.007*s.sc)
            o.append(M)
        return o
    def paint(s,face='#d8cbb0',dark='#8d7a5e',wool=('#d6c7a4','#6e5a3e'),nose='#b9807a',eyes='#5a4436',lip='#8f5852',blood=.6,seed=0,mask=None):
        def f(p,n,k):
            a=s.a(p); q=sym(a); w=step(.003,-.002,s.fur(q)-s.skull(q)); z=.06+(q[:,2]-.06)/s.L; h=c_hair(p,n,face,dark,(0,-.4,1),260,seed); h=mix(h,mix(face,dark,A([.6]))[0],step(.1,.6,nz(p,14,seed))*.6)
            h=mix(h,eyes,step(s.er*2.1,s.er*1.05,np.linalg.norm(q-s.E,axis=1))*.75); no=step(.180,.215,z)*step(.030,.040,q[:,1]); h=mix(h,mix(nose,col(nose)*.6,.4+nz(p,50,seed)),no*.9); m=s.mouth(q); h=mix(h,lip,step(.0145,.006,m)*step(.10,.14,z)*.85); h=mix(h,mix('#6d1f1e','#1c0506',.4+nz(p,40)),step(.0022,.0005,m)*(z<.236))
            if mask: h=mask(q,h,p)
            wl=c_wool(p,n,wool[0],wool[1],1.15,seed); wl=mix(wl,'#6b5a2e',step(.1,.5,nz(p,9,seed+2))*.45); r=mix(h,wl,w); r=mix(r,'#5c0d0a',blood*step(.10,.42,nz(p*[1,.45,1],26,seed+7)+.25*step(.05,.0,np.abs(q[:,1]+.012))-.15)*step(.028,.010,np.abs(m-.012))*step(.12,.17,z)*(1-w)); return r,.12+.35*no*(1-w)+.3*step(.010,.0,m)*(1-w)
        return f
    def bump(s,p): q=sym(s.a(p)); w=step(.004,-.002,s.fur(q)-s.skull(q)); return w*b_wool(p,1.15)*.9+(1-w)*b_hair(p,(0,-.4,1),260,.0009)
    def eyes(s,**k):
        tw=k.pop('twinkle',True)
        for sd,m in (('l',1),('r',-1)): s.c.eye(sd,s.er*s.sc,**{**dict(iris='#0a0706',white='#120c0a',pupil='none',veins=0,look=s.lk*[m,1,1]),**k})
        if tw:
            M=Mesh()
            for d,r in ((A([-.22,.42,0]),.0044),(A([.30,-.28,0]),.0020)):
                L=s.lk*[m,1,1]; X=unit(np.cross([0,1,0],L)); Y=np.cross(L,X); v=unit(L+X*d[0]+Y*d[1]); o=s.at(s.E*[m,1,1])+v*(s.er*s.sc+.0004); X=unit(np.cross([0,1,0],v)); Y=np.cross(v,X); r=r*s.sc; M.add('x',[o+(X*math.cos(b)+Y*math.sin(b))*r for b in np.linspace(0,TAU,6,endpoint=False)],[[0,i,i+1] for i in range(1,5)],np.zeros((6,2)))
            s.c.mesh('twinkle_'+sd,M,lambda p,n,k:(np.ones((len(p),3)),1.,.9),rigid='eye_'+sd,shade=0)
def ram_horn(H,side,base=(.036,.186,.006),turns=1.22,R=(.090,.050),cx=.150,cy=.112,cz=-.044,a0=-38,r0=.035,ridges=19,seed=0,**k):
    """spiral of a ram: up, back, down behind the ear, forward past the cheek and out"""
    m=1 if side=='l' else -1; t=np.linspace(0,1,90); th=np.radians(a0)+t*turns*TAU; r=R[0]+(R[1]-R[0])*t; x=base[0]+cx*(1-(1-t)**1.35); y=cy+r*np.cos(th); z=cz-r*np.sin(th); P=np.stack([x,y,z],1); P=np.vstack([P[0]+(P[0]-P[4])*.9,P]); P=A([H.at(v*[m,1,1]) for v in P]); H.c.bone('horn_'+side,'head',H.at((m*.030,.165,-.01)),H.at((m*.19,.165,-.02)),.03,skin=False); return horn(P,r0*H.sc,ridges,**k)
def shanks(c,wool=1.,top=.70,low=.45,r=1.,hoof=1.,lump=.014,cell=36):
    """goat legs below a trouser leg or skirt: woolly knee, bare shank, cloven hoof -> (sdf, wool mask)"""
    hi,kn,an=c.h('thigh_l'),c.h('shin_l'),c.h('foot_l'); to=(c.t('foot_l')-an)[[0,2]]
    def W(q): d=chain(q,[hi+(kn-hi)*top,kn,kn+(an-kn)*low*.6,kn+(an-kn)*low],A([.074,.066,.054,.040])*wool,.02); f1,_,_=worley(q*cell); return d-lump*(.85-f1*1.2)
    def S(q): d=chain(q,[hi+(kn-hi)*top,kn,kn+(an-kn)*.3-A([0,0,.010]),kn+(an-kn)*.75,an],A([.058,.046,.040,.026,.028])*r,.015); return smin(d,foot_sdf(q,an,to,'hoof',hoof),.015)
    return (lambda p:(lambda q:smin(S(q),W(q),.005))(sym(p))),(lambda p:(lambda q:step(.003,-.002,W(q)-S(q)))(sym(p)))
def shank_paint(c,mask,wool,hair,hoof=('#2a211b','#0f0b09'),seed=0,mud='#4a3a22'):
    an=c.h('foot_l')[1]
    def f(p,n,k): w=mask(p); h=c_hair(p,n,hair[0],hair[1],(0,1,.1),260,seed); y=p[:,1]; hf=step(.078,.070,y+.004*nz(p,60)); h=mix(h,mix(hoof[0],hoof[1],.5+.5*np.sin(y*420+3*nz(p,30))),hf); r=mix(h,c_wool(p,n,wool[0],wool[1],1.15,seed),w); return mix(r,mud,step(.30,.02,y)*step(-.15,.5,nz(p,14,seed+1))*.8),.1+.5*hf
    return f
# ------------------------------------------------------------------ RAMIUS
def ramius():
    c=Creature('ramius','Ramius','burrow','a8',13,note='Host. Sheep head, tweed, teapot in the left hand, carving knife in the right.',weapon='carving knife',mass=92)
    c.biped(H=1.80,head=.24,neck=.085,torso=.56,sh=.190,hip=.088,arm=(.29,.255,.17),digi=.185,hunch=9,neckf=10,armdown=50,elbow=16,stance=4,toeout=12,ra=1.15)
    st=dict(pose={'spine':(2,0,0),'head':(-3,0,5),'uparm_l':(0,-8,0)},arm_l=(16,8,72),hand_l=(0,0,0),arm_r=(-6,13,30),breath=1.1,sway=1.6,look=1.4,stride=.56,step=1.12,waddle=2,bob=.016,swing=8,lean=3,runlean=16,runstep=.60,lift=.09)
    H=Sheep(c,1.17,L=1.02,roman=.012,er=.0215,up=.0085,low=.0105,slant=.16,grin=.0095,curl=.009,poll=1.,chops=1.25,ruff=1.1,age=.35); hd=H.hd
    J=c.h; ch=J('chest'); hy=J('hips')[1]; zc=ch[2]; ybt=hy+.17; ytop=J('neck')[1]+.02; hem=hy-.13; B=body(c,w=1.06,d=1.10,belly=.045,arm=1.22,leg=1.12,neck=.9,musc=.2,shoulders=1.12)
    wid=lambda y:np.where(y>ybt,.007+.090*np.clip((y-ybt)/(ytop-ybt),0,1)**1.15,.007+.115*np.clip((ybt-y)/(ybt-hem),0,1)**1.7)
    def lap(ax,y): w=wid(y); u=np.clip((y-ybt)/(ytop-ybt),0,1); ww=.012+.050*np.sin(np.clip(u*1.25,0,1)*np.pi*.62); on=(y>ybt+.01)&(y<ytop-.01)&(ax>w)&(ax<w+ww); return on&~((np.abs(u-.80-(ax-w)*1.2)<.028)&(ax>w+ww*.35))
    def suit(p):
        q=sym(p); y=p[:,1]; ax=q[:,0]; d=B(p)-.009; t=np.clip((hy+.13-y)/.26,0,1); cone=(np.hypot(ax/(.148+.048*t),(p[:,2]+.004)/(.122+.036*t))-1)*.12; cone=smax(cone,y-hy-.17,.05); d=smin(d,cone,.035)
        E,W=J('forearm_l'),J('hand_l'); d=smin(d,chain(q,[J('uparm_l')+[0,.004,0],E,E+(W-E)*.95],[.060,.051,.047],.01),.02); l=c.loc(q,'forearm_l'); arm=(ax>.24); d=np.where(arm,smax(d,l[:,1]-.212,.003),d); d=smax(d,hem-.012*np.cos(p[:,0]*9)+.01-y,.004)
        nk=J('neck'); col_=smax(np.abs(np.hypot(ax/.100,(p[:,2]-nk[2]-.004)/.098)-1)*.098-.010,np.abs(y-nk[1]-.012+.40*(p[:,2]-nk[2]))-.030,.006); d=smin(d,col_,.012)
        fr=step(.0,.05,p[:,2]-zc)*(~arm); w=wid(y); ins=step(.004,-.004,ax-w)*fr*(y<ytop+.02); d=d+.013*ins; d=d-.0065*lap(ax,y)*fr
        pk=fr*(np.abs(ax-.108)<.050)*(np.abs(y-hy-.035-.10*(ax-.108))<.017); d=d-.006*pk; bp=fr*(np.abs(p[:,0]-.105)<.034)*(np.abs(y-ch[1]-.070)<.007); d=d-.005*bp
        v=np.linalg.norm(q-E,axis=1); u=np.linalg.norm(q-J('uparm_l'),axis=1); d=d+.0045*np.sin(l[:,1]*150+4*noise3(q*18))*np.exp(-(v/.085)**2)+.003*np.sin((ax+y)*105+3*noise3(p*14))*step(.17,.05,np.abs(y-hy-.13))*(~arm)*(1-ins); d=d+.003*np.sin((ax-y)*95)*np.exp(-(u/.10)**2)
        return d
    def psuit(p,n,k):
        q=sym(p); ax=q[:,0]; y=p[:,1]; arm=(ax>.215)&(y<ch[1]+.22); l=c.loc(q,'uparm_l'); lf=c.loc(q,'forearm_l'); fo=lf[:,1]>0; u=np.where(arm,np.arctan2(l[:,0],l[:,2])*.055,np.where(np.abs(n[:,0])>.75,p[:,2],p[:,0])); v=np.where(arm,l[:,1],y)
        t=tweed(u,v,p,'#8a7a4e','#4a3c26','#c4702c','#7c3626'); fr=(p[:,2]>zc+.02)&~arm; w=wid(y); ins=fr&(ax<w-.001)&(y<ytop+.02); la=lap(ax,y)&fr&~ins; t=np.where(la[:,None],tweed(p[:,0]+.4*y,y-.4*p[:,0],p,'#7a6a42','#40341f','#c4702c','#7c3626',seed=3),t); edge=fr&(np.abs(ax-w)<.0045); t=mix(t,'#2a1e12',edge*.7)
        # waistcoat, shirt, trousers showing in the opening
        wy=ybt-.075+.35*ax; vw=np.clip((y-ybt-.13)*.42,0,1); wc=c_cloth(p,n,'#7d8a3c','#39431c',4); ck=(np.sin(p[:,0]*330)>.75)|(np.sin(y*330)>.75); wc=mix(wc,'#b9a24e',ck*.45); bt=np.zeros(len(p))
        for i in range(5): bt=np.maximum(bt,step(.0095,.0080,np.hypot(p[:,0],y-(ybt-.045+.047*i))))
        wc=mix(wc,'#c9a24a',bt); sh=c_cloth(p,n,'#ddd2b6','#a8987a',7,dirt='#8c7a58'); sh=mix(sh,'#6e1410',step(.18,.5,nz(p,24,5)+.02)*.75); tr=c_cloth(p,n,'#5d5248','#352c26',5); ii=np.where((y<wy)[:,None],tr,np.where((ax<vw)[:,None],sh,wc)); t=np.where(ins[:,None],ii,t)
        el=np.linalg.norm(q-(J('forearm_l')-[0,0,.050]),axis=1); pt=step(.062,.058,el)*arm; t=mix(t,c_leather(p,n,'#6b4326','#2f1b0e'),pt); t=mix(t,'#c9a877',step(.0025,.0010,np.abs(el-.054))*arm*(np.sin(p[:,1]*900)>-.2)*.8)
        pk=fr&(np.abs(ax-.108)<.052)&(np.abs(y-hy-.018-.10*(ax-.108))<.003); t=mix(t,'#1c130a',pk*.8); hk=fr&(np.abs(p[:,0]-.105)<.030)&(np.abs(y-ch[1]-.082-.010*np.sin(p[:,0]*160))<.012); t=np.where(hk[:,None],mix('#e6dcc4','#7a1712',step(.0,.4,nz(p,40,9))),t)
        fx=step(.06,.45,nz(p*[1,.5,1],10,11)+.12*step(hy+.1,ybt+.1,y)-.12)*fr*step(.0,.1,y-hem); t=mix(t,'#4c0d0a',fx*.72); t=mix(t,'#c9b893',step(.35,.6,nz(p,24,13))*step(hy+.2,hy-.12,y)*.45); b2=lf[:,1]>.17; t=mix(t,'#5a0f0b',(b2&arm)*step(-.05,.4,nz(p,22,15))*(p[:,0]<0)*.85); t=mix(t,'#171009',(n[:,1]<-.8)&(y<hem+.03)); return t,.08+.5*bt*ins+.35*fx
    c.part('suit',suit,(-.62,hem-.03,-.30),(.62,ytop+.10,.34),.0105,1850,psuit,focus=[(A([0,ybt+.14,.13]),.16,2.6)],p=5)
    # short trousers with turn-ups
    def shorts(p):
        q=sym(p); hi,kn=J('thigh_l'),J('shin_l'); g=kn-hi; ax=unit(g); L=np.linalg.norm(g); u=(q-hi)@ax; d=chain(q,[hi-[0,.02,0],hi+g*.45,hi+g*.80],[.094,.090,.090],.02); d=smax(d,u-L*.80,.004); cu=np.linalg.norm(q-hi-ax*u[:,None],axis=1); d=smin(d,smax(np.abs(u-L*.755)-.022,cu-.098,.004),.004); d=smin(d,ell(p,J('hips')+[0,-.01,0],(.15,.09,.115)),.02); return d+.004*np.sin(u*85+5*noise3(q*12))*step(.0,.1,u)*step(L*.7,L*.6,u)
    def pshorts(p,n,k): q=sym(p); hi,kn=J('thigh_l'),J('shin_l'); u=(q-hi)@unit(kn-hi); r=c_cloth(p,n,'#6a5c4c','#3a3028',5,dirt='#42351f',worn='#85745c'); kx=c.loc(q,'thigh_l'); s=np.sin(np.arctan2(kx[:,0],kx[:,2])*34); r=mix(r,'#2c2119',step(.1,-.8,s)*.55); return mix(r,'#3d0c08',step(.2,.5,nz(p,13,22))*.6),.1
    y0=J('shin_l')[1]; c.part('shorts',shorts,(-.30,y0+.02,-.20),(.30,hy+.09,.30),.0105,620,pshorts,p=4)
    S,Sm=shanks(c,1.06,.72,.50,1.,1.18); c.part('shanks',S,(-.36,0,-.28),(.36,y0+.16,.34),.0095,950,shank_paint(c,Sm,('#d9caa6','#76613f'),('#b8a684','#6e5c42')),bump=lambda p:Sm(p)*b_wool(p,1.15)*.8)
    # hands: pink, human, wool bursting from the cuffs
    PO=Pose(c); stand(PO,st); RL=PO.world('hand_l')[0]; RR=PO.world('hand_r')[0]; nl=RL.T@unit(A([-1,-.05,.0])); nr=RR.T@unit(A([1,0,.12])); HS={'l':c.hand('l',nl,curl=.97,r=1.05),'r':c.hand('r',nr,curl=.97,r=1.05)}
    for sd in 'lr':
        W=J('hand_'+sd); E=J('forearm_'+sd); f=unit(c.t('hand_'+sd)-W); a=unit(W-E); hs=HS[sd]
        def hw(p,W=W,a=a,Rf=c.frame('forearm_'+sd)[1]): w=ell(to_local(p,W-a*.022,Rf),(0,0,0),(.047,.026,.047)); f1,_,_=worley(p*40); return w-.011*(.85-f1*1.2)
        def hf(p,hs=hs,W=W,E=E,hw=hw): return smin(smin(hs(p),cap(p,E+(W-E)*.80,W,.028,.026),.012),hw(p),.004)
        def hp(p,n,k,W=W,f=f,hw=hw): t=(p-W)@f; s=c_skin(p,n,'#d59a80','#a4614e','#c4796a','#8d5f68',3); s=mix(s,'#b08c62',(noise3(p*[300,60,300])>.35)*step(.10,.05,t)*.4); s=mix(s,'#560a08',np.clip(step(.075,.115,t)*.35+step(.0,-.5,k.cav)*step(.05,.09,t)+step(.12,.5,nz(p,45,4)),0,1)*.9); w=step(.003,-.002,hw(p)-.0005); return mix(s,mix(c_wool(p,n,'#ddcfae','#7c6644'),'#6e1812',step(.2,.5,nz(p,30))*.5),w*(t<.04)),.3
        c.part('hand_'+sd+'m',hf,W-.17,W+.17,.0065,400,hp,bones=['forearm_'+sd,'hand_'+sd],dens=1.6,focus=[(W+f*.09,.06,2)])
    # head, ears, teeth, horns
    c.part('head',H,H.at((-.13,-.12,-.17)),H.at((.13,.26,.28)),.0064,2250,H.paint(face='#dccfb4',dark='#a8947a',seed=2),bones=['neck','head'],focus=[(H.at((0,.05,.17)),.11,8),(H.at((.06,.12,.06)),.045,14),(H.at((-.06,.12,.06)),.045,14)],dens=2.5,bump=H.bump,p=4); H.eyes()
    for sd in 'lr':
        up=[(.078,.128,-.020),(.140,.128,-.012),(.212,.072,.008)] if sd=='l' else [(.078,.128,-.020),(.142,.136,-.010),(.216,.096,.010)]; m=H.ear(sd,up,.034); c.mesh('earm_'+sd,m,H.ear_paint(sd,'#d2c2a2','#8a765a','#b9746a'),bones=['head','ear_'+sd],p=3,dens=2,flesh=True)
    U,D=H.teeth(8,.0086,.0150); gold=H.at((-.022,.02,.215))
    def tp(p,n,k): t=mix('#e9dfc3','#b79a5c',.25+.6*nz(p,60)); t=mix(t,'#6b4a26',step(.3,-.6,k.cav)*.6); return mix(t,'#d9a02c',step(.0062,.0055,np.abs(p[:,0]-gold[0]))*(np.abs(p[:,1]-gold[1])<.02)),.75
    c.mesh('teeth_up',U,tp,rigid='head',dens=2.5,shade=.5); c.mesh('teeth_low',D,lambda p,n,k:(mix('#dccda6','#8d6c3a',.4+.7*nz(p,60)),.7),rigid='jaw',dens=2.5,shade=.5)
    for sd in 'lr': m,Sx=ram_horn(H,sd,r0=.0365,seed=1 if sd=='l' else 5); c.mesh('hornm_'+sd,m,horn_paint(Sx,0,seed=2),rigid='horn_'+sd,dens=1.5,crease=66)
    # bow tie, watch chain, sprig of mint
    nk=J('neck'); o=A([0,nk[1]-.020,zc+.128]); T=Mesh()
    for m in (-1,1): T+=box('x',.050,.036,.016,center=True).map(lambda v:v*np.stack([np.ones(len(v)),.55+.75*np.abs(v[:,0]*m+.025)/.05,np.ones(len(v))],1)).move(*(o+[m*.031,0,0]))
    T+=box('x',.016,.022,.022,center=True).move(*o); c.mesh('bowtie',T,lambda p,n,k:(mix(c_cloth(p,n,'#8e2a22','#4a100e',3),'#d9c9a0',step(.0052,.0042,np.hypot((p[:,0]+.5)%.016-.008,(p[:,1])%.016-.008))*.9),.25),rigid='chest',dens=1.6)
    zf=lambda x,y:max([z for z in np.arange(.05,.30,.003) if suit(A([[x,y,z]]))[0]<0]+[.05])
    pts=[A([x,y,zf(x,y)+.004]) for x,y in ((.0,ybt+.002),(.022,ybt-.020),(.045,ybt-.022),(.066,ybt+.000),(.080,ybt+.022))]; c.mesh('watch',tube('x',spline(pts,9),.0034,4),lambda p,n,k:(c_metal(p,n,'#d8ab48','#5a3a12',.1),.8),bones=['spine','hips','chest'],dens=.8)
    M=Mesh(); b=A([.098,ch[1]+.118,zf(.098,ch[1]+.118)]); r=np.random.default_rng(4)
    for i in range(7): v=unit(A([r.uniform(-.8,.8),r.uniform(.1,1.),.9])); s=unit(np.cross(v,[0,1,.2]))*.010; e=b+v*.040; M.add('x',[b,b+v*.020+s,e,b+v*.020-s],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.zeros((4,2)))
    c.mesh('mint',M,lambda p,n,k:(mix('#5f9a3a','#234a1c',.5+nz(p,60)),.3),rigid='chest')
    # carving knife
    o,ax,f=c.grip('r',nr); ax=ax if (RR@ax)[2]>0 else -ax; c.mesh('knife_h',tube('x',[o-ax*.070,o-ax*.055,o,o+ax*.050,o+ax*.062],[.012,.0155,.0125,.0140,.012],7,flat=1.25),lambda p,n,k:(mix(c_bone(p,n,3,'#d8c79a','#6a4a28'),'#b98a36',step(.002,.0,-((p-o)@ax)+.048)),.5),rigid='hand_r')
    c.mesh('knife',blade(o,ax,f,[(.058,-.013,.013),(.075,-.014,.026),(.16,-.013,.027),(.25,-.010,.022),(.31,-.004,.012),(.345,.004,.005)],.0022),lambda p,n,k:(lambda a:(mix(mix(c_metal(p,n,'#c3c6c4','#6e4a2a',.12,3),'#eef2f0',step(.016,.022,(p-o)@f)*.6),'#6a0a08',step(.10,.35,nz(p*[1,1,1],22,3)+.5*(a-.24))*.9),.8))((p-o)@ax),rigid='hand_r',dens=1.4)
    # teapot: modelled upright in the resting pose
    back,fwd,R=posed(c,st,'hand_l'); g,gx,gf=c.grip('l',nl); G=fwd(g); F=unit((R@gf)*[1,0,1]); X=A([F[2],0,-F[0]]); fr=lambda x,y,z:G+X*x+A([0,1,0])*y+F*z; ctr=(0,-.012,.142); pro=[(.034,-.074),(.046,-.070),(.050,-.062),(.076,-.040),(.088,-.008),(.082,.026),(.058,.050),(.052,.054),(.050,.062),(.030,.074),(.010,.080),(.008,.086),(.015,.094),(.010,.103),(.001,.106)]
    tm=lathe('x',pro,12).map(lambda v:fr(0,0,0)+X*v[:,:1]+A([0,1,0])*(v[:,1:2]+ctr[1])+F*(v[:,2:3]+ctr[2])); tm+=tube('x',[fr(*v) for v in ((0,-.040,.205),(0,-.018,.238),(0,.022,.258),(0,.050,.285))],[.024,.019,.0135,.0115],7); tm+=tube('x',[fr(*v) for v in spline([(0,.040,.095),(0,.066,.040),(0,.052,-.004),(0,.0,-.010),(0,-.040,.012),(0,-.040,.070)],10)],[.009]*10,6); tm=tm.map(back)
    def pp(p,n,k):
        w=fwd(p); y=w[:,1]-G[1]; r=mix('#e4dcc6','#b9ab8c',.35+.6*nz(p,18)); th=np.arctan2((w-G)@X,(w-G)@F-ctr[2]); z=np.stack([th*1.9,y*26,th*0],1); f1,f2,i=worley(z*[1.6,1.5,1]); fl=step(.34,.28,f1)*(np.abs(y+.01)<.045); r=mix(r,'#4a6d3a',step(.10,.05,np.abs(np.sin(th*6+y*50)*.25))*(np.abs(y+.01)<.04)*.7); r=mix(r,np.where((i>.5)[:,None],col('#a8322c'),col('#3b5a92')),fl); r=mix(r,'#d2a23e',(np.abs(y-.046)<.005)|(y>.086)|(np.abs(y+.072)<.006)); r=mix(r,'#3b1a10',step(.255,.275,(w-G)@F)*.9+step(.35,.6,nz(p,30,2))*.4*step(.02,-.08,y)); return r,.8
    c.mesh('teapot',tm,pp,rigid='hand_l',dens=1.5,crease=60)
    # tea towel over the forearm, hangs straight down in the resting pose
    bk,fw,_=posed(c,st,'forearm_l'); Ea=PO.world('forearm_l')[1]; Wa=PO.world('hand_l')[1]; md=Ea+(Wa-Ea)*.50; al=unit((Wa-Ea)*[1,0,1]); sx=A([al[2],0,-al[0]]); prof=[(.050,-.30),(.058,-.20),(.060,-.10),(.060,-.02),(.040,.046),(0,.062),(-.040,.046),(-.060,-.02),(-.058,-.10),(-.050,-.20),(-.046,-.25)]
    n1,n2=len(prof),7; V=[]; 
    for i,(x,y) in enumerate(prof):
        for j in range(n2): u=(j/(n2-1)-.5); dr=max(0,-y); sl=(Wa-Ea)[1]/np.linalg.norm(((Wa-Ea)*[1,0,1])); V.append(md+al*u*(.165-.10*min(dr,.2))+sx*(x+np.sign(x)*.014*math.sin(j*2.3+i*.3)*min(1,dr*7))+A([0,y+u*.165*sl-.012*math.sin(j*2.1)*(dr>.15),0]))
    Fq=[]; 
    for i in range(n1-1):
        for j in range(n2-1): a=i*n2+j; Fq+=[[a,a+1,a+n2+1],[a,a+n2+1,a+n2]]
    V=A(V); nn=np.cross(V[Fq[0][1]]-V[Fq[0][0]],V[Fq[0][2]]-V[Fq[0][0]]); Fq=Fq if nn@sx>0 else [t[::-1] for t in Fq]; c.bone('towel','forearm_l',bk(md-[0,.04,0]),bk(md-[0,.28,0]),.05,spring=(.10,.16,1.),skin=False)
    def tow(p,n,k): w=fw(p)-md; u=w@al; y=w[:,1]; r=c_cloth(p,n,'#e2d9c2','#b3a58a',8,dirt='#a08c66'); r=mix(r,'#3f5f8c',((np.abs(np.abs(u)-.052)<.006)|(np.abs(y+.215)<.008)|(np.abs(y+.190)<.004))*.85); return mix(r,'#6a100c',step(.08,.35,nz(p,15,31)+.15*step(-.12,-.28,y))*.85),.1
    c.mesh('towelm',Mesh().add('x',bk(V),Fq,np.zeros((len(V),2))).add('x',bk(V-nr_(V,Fq)*.004),[t[::-1] for t in Fq],np.zeros((len(V),2))),tow,bones=['forearm_l','towel'],p=3)
    # cuts and clips
    c.std_cuts(waist=True,hands=True); c.cut('horn_l','horn_l',.25,kind='bone'); c.cut('horn_r','horn_r',.25,kind='bone'); biped_clips(c,**st); F0={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.44,{'hips@':(-.02,-.03,-.05),'spine':(-10,-32,3),'head':(4,28,4),'jaw':(10,0,0),'uparm_r':(-138,0,-30),'forearm_r':(-52,0,0),'hand_r':(-15,0,0),'uparm_l':(8,0,8),'leg_l>':(0,0,.02),'leg_r>':(0,0,-.12)}),(.58,{'hips@':(.02,-.07,.17),'spine':(24,30,-4),'head':(-14,-24,-4),'jaw':(22,0,0),'uparm_r':(-46,0,20),'forearm_r':(-4,0,0),'hand_r':(10,0,0),'uparm_l':(24,0,20),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,16)},'snap'),(.76,{'hips@':(.02,-.07,.16),'spine':(27,33,-4),'head':(-16,-26,-4),'jaw':(8,0,0),'uparm_r':(-36,0,26),'forearm_r':(-4,0,0),'uparm_l':(24,0,20),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,16)}),(1.15,F0)])
    clip(c,'atk1',1.15,a1,events={'hit':.55})
    def a2(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.40,{'hips@':(.02,-.03,-.03),'spine':(4,42,0),'head':(0,-34,6),'uparm_r':(-62,0,52),'forearm_r':(-62,0,0),'uparm_l':(14,0,26),**F0}),(.55,{'hips@':(-.03,-.06,.14),'spine':(10,-44,0),'head':(-6,34,-4),'jaw':(18,0,0),'uparm_r':(-66,0,-46),'forearm_r':(4,0,0),'uparm_l':(20,0,30),'leg_l>':(0,0,-.06,10),'leg_r>':(0,0,.24)},'snap'),(.72,{'hips@':(-.03,-.06,.14),'spine':(10,-52,0),'head':(-6,42,-4),'uparm_r':(-54,0,-58),'uparm_l':(20,0,30),'leg_l>':(0,0,-.06,10),'leg_r>':(0,0,.24)}),(1.1,F0)])
    clip(c,'atk2',1.1,a2,events={'hit':.50})
    def a3(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.42,{'spine':(-8,30,0),'head':(0,-26,0),'uparm_l':(-6,30,34),'forearm_l':(-40,0,0),'hand_l':(-18,0,0),**F0}),(.56,{'hips@':(0,-.03,.10),'spine':(16,-20,0),'head':(-10,16,0),'jaw':(24,0,0),'uparm_l':(-64,0,6),'forearm_l':(46,0,0),'hand_l':(66,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,0)},'snap'),(.8,{'hips@':(0,-.03,.10),'spine':(18,-22,0),'head':(-10,16,0),'jaw':(14,0,0),'uparm_l':(-60,0,2),'forearm_l':(44,0,0),'hand_l':(74,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,0)}),(1.2,F0)])
    clip(c,'atk_tea',1.2,a3,events={'hit':.55})
    def tea(P,t,u): stand(P,st); k={'hips@':(0,-.02,.02),'spine':(17,4,0),'head':(-4,-4,11),'uparm_l':(-34,0,4),'forearm_l':(12,0,0),'hand_l':(52,0,0),'uparm_r':(38,0,14),'forearm_r':(-34,0,0),**F0}; k2={**k,'head':(-14,-4,16),'jaw':(9,0,0),'hand_l':(58,0,0)}; seq(P,t,[(0,F0),(.8,k),(1.6,{**k,'uparm_l':(-48,0,4)}),(2.3,k2),(2.7,{**k2,'hand_l':(4,0,0),'uparm_l':(-30,0,4)}),(3.4,F0)])
    clip(c,'sig_tea',3.4,tea,events={'pour':.8,'voice':2.2})
    def bow(P,t,u): stand(P,st); b={'hips@':(0,-.04,-.06),'spine':(46,0,0),'head':(-10,0,0),'uparm_r':(-10,0,34),'forearm_r':(-86,0,0),'uparm_l':(-34,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.14,8)}; seq(P,t,[(0,F0),(.7,b),(1.15,{**b,'head':(-34,0,8),'jaw':(6,0,0)}),(1.9,F0)])
    clip(c,'sig_bow',1.9,bow)
    def talk(P,t,u): w=wave; stand(P,st); P.rot('jaw',max(0,9*abs(w(u*7))*(.6+.4*w(u*2,.1)))); P.rot('head',3*w(u*3),7*w(u,.1),5*w(u*2,.3)); P.rot('spine',1.5*w(u*2),3*w(u),0); P.rot('uparm_r',-16-10*w(u*2),0,-8*w(u,.2)); P.rot('forearm_r',-26-12*w(u*2,.15)); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'talk',3.6,talk,True); return c
# ------------------------------------------------------------------ the ladies
def dress(c,hem,rx=.27,rz=.25,w=1.,bust=.02,belly=.0,waist=.0,arm=1.,sl=.10,sr=(.058,.050,.046),folds=9,fold=.012,grip=.0,back=.0,ntop=.02,flare=1.2,cut=None):
    """bodice, sleeves (sl = how far down: 0..1 upper arm, 1..2 forearm) and a bell skirt with folds down to hem (m above the ground). -> (sdf, skirt depth 0..1, arm mask)"""
    J=c.h; hy=J('hips')[1]; ch=J('chest'); zh=J('hips')[2]; wy=hy+.10; B=body(c,w=w,d=1.05,belly=belly,bust=bust,arm=arm,leg=.9,neck=.95,musc=.1,butt=1.25); E,W,S=J('forearm_l'),J('hand_l'),J('uparm_l')
    def f(p):
        q=sym(p); y=p[:,1]; ax=q[:,0]; d=B(p)-.007; l1=c.loc(q,'uparm_l'); l2=c.loc(q,'forearm_l'); L1,L2=np.linalg.norm(E-S),np.linalg.norm(W-E); armr=(ax>S[0]+.03)&(y>wy-.45)&(l1[:,1]>0)&((np.hypot(l1[:,0],l1[:,2])<.12)|(np.hypot(l2[:,0],l2[:,2])<.12))
        d=smin(d,chain(q,[S,E,E+(W-E)*max(.1,min(1,sl-1))],sr,.01) if sl>1 else chain(q,[S,S+(E-S)*sl],sr[:2],.01),.02); u=np.where(l2[:,1]>0,1+l2[:,1]/L2,l1[:,1]/L1); d=np.where(armr,smax(d,(u-sl)*L1,.003),d)
        t=np.clip((wy-y)/(wy-hem),0,1); th=np.arctan2(p[:,0],p[:,2]-zh); ff=1+t*(fold/.2)*(np.sin(th*folds+1.5*np.sin(th*2))+.5*np.sin(th*folds*2+2)); g=t**(1/flare); X=(.128*w+waist)+(rx-.128*w-waist)*g; Z=(.108+waist+belly*.8)+(rz-.108-waist-belly*.8)*g; sk=(np.hypot(p[:,0]/(X*ff),(p[:,2]-zh+back*g)/(Z*ff))-1)*np.minimum(X,Z)*.8; sk=smax(sk,y-wy-.02,.05); d=smin(np.where(y<hy-.02,9.,d),sk,.035); return smax(d,hem+.008*np.sin(th*folds)-y,.004)
    def armm(p): q=sym(p); l=c.loc(q,'uparm_l'); return (q[:,0]>S[0]+.045)&(l[:,1]>-.02)&(p[:,1]>wy-.4)&((l[:,1]>.03)|(q[:,0]>S[0]+.06))
    return f,(lambda p:np.clip((wy-p[:,1])/(wy-hem),0,1)),armm
def lady_hand(c,sd,palm,curl,skin,wool,lo=.55,r=.92,claw=0.,long=1.05,wl=(.040,.020),dirt='#560a08',amt=.8,woolr=1.):
    """forearm + hand with a woolly wrist"""
    J=c.h; W=J('hand_'+sd); E=J('forearm_'+sd); f=unit(c.t('hand_'+sd)-W); a=unit(W-E); hs=c.hand(sd,palm,curl=curl,r=r,claw=claw,long=long); Rf=c.frame('forearm_'+sd)[1]
    def hw(p): f1,_,_=worley(p*44); return ell(to_local(p,W-a*.018,Rf),(0,0,0),(wl[0],wl[1],wl[0]))-.009*(.85-f1*1.2)*woolr
    def hf(p): return smin(smin(hs(p),cap(p,E+(W-E)*lo,W,.030*r,.023*r),.012),hw(p),.004)
    def hp(p,n,k): t=(p-W)@f; s_=c_skin(p,n,skin[0],skin[1],skin[2],skin[3],5); s_=mix(s_,dirt,np.clip(step(.085,.125,t)*.35+step(.0,-.5,k.cav)*step(.05,.09,t)+step(.15,.5,nz(p,40,4)),0,1)*amt); w=step(.003,-.002,hw(p)); return mix(s_,c_wool(p,n,wool[0],wool[1]),w*(t<.03)),.3
    c.part('hand_'+sd+'m',hf,np.minimum(E,W+f*.17)-.07,np.maximum(E,W+f*.17)+.07,.0065,400,hp,bones=['forearm_'+sd,'hand_'+sd],dens=1.5,focus=[(W+f*.09,.06,2)])
def nubs(H,sd,b=(.034,.186,.012),d=(.020,.040,-.010),r=.016,base='#8f7a58',dark='#3a2a1c',n=3,seed=0,broken=False):
    m=1 if sd=='l' else -1; o=A(b)*[m,1,1]; e=o+A(d)*[m,1,1]; P=[o-(e-o)*.5]+[o+(e-o)*i/(n+1) for i in range(n+2)]; R=[r*1.1]+[r*(1.12 if i%2==0 else .92)*(1-i/(n+1)*(.55 if not broken else .15)) for i in range(n+1)]+[r*(.12 if not broken else .7)]
    H.c.mesh('nub_'+sd,tube('x',[H.at(v) for v in P],A(R)*H.sc,7),lambda p,n_,k:(mix(base,dark,.35+.8*nz(p,60,seed)+step(.2,-.3,k.cav)*.5),.35),rigid='head',dens=1.6)
def lashes(H,sd,n=6,L=.022,col_='#17100c'):
    """eyelashes on the upper lid"""
    m=1 if sd=='l' else -1; M=Mesh(); F2=[[0,1,2],[0,2,1]]; fl=A([m,1,1])
    for i in range(n):
        x=-.75+1.65*i/(n-1); y=.55*math.sqrt(max(0,1-(x*.8)**2)); v=unit(H.lk+H.ux*x*.8+H.uy*y); o=H.E+v*H.er*1.36; e=o+unit(v*.7+H.uy*.75+H.ux*x*.7)*L*(.8+.35*(i/n)); s=unit(np.cross(e-o,v))*.0022; M.add('x',[H.at((o-s)*fl),H.at((o+s)*fl),H.at(e*fl)],F2,np.zeros((3,2)))
    H.c.mesh('lash_'+sd,M,lambda p,n,k:(np.tile(col(col_),(len(p),1)),.3),rigid='head',shade=.3)
def ewely():
    c=Creature('ewely','Ewely','burrow','a8',8,note='Docile. Bakes. Never asks what is in the pie.',weapon='rolling pin',mass=84); c.biped(H=1.60,head=.225,neck=.055,torso=.50,sh=.172,hip=.095,arm=(.255,.225,.155),digi=.165,hunch=6,neckf=8,armdown=50,elbow=18,stance=3,toeout=10)
    st=dict(pose={'spine':(2,0,0),'head':(2,0,-9),'uparm_l':(0,-24,0),'uparm_r':(0,14,0)},arm_l=(24,2,72),hand_l=(0,0,0),arm_r=(12,6,62),breath=1.6,sway=3.2,look=.8,stride=.40,step=1.05,waddle=7,bob=.014,swing=6,lean=2,runlean=12,runstep=.52)
    H=Sheep(c,1.10,L=.80,roman=-.006,cheek=1.25,wide=1.07,eye=(.060,.114,.064),er=.0250,look=(.48,.04,.87),up=.0145,low=.0135,slant=.12,grin=.0055,curl=.010,poll=2.1,chops=1.5,ruff=1.0,lump=.017,cell=31)
    hem=.36; J=c.h; hy=J('hips')[1]; ch=J('chest'); F,dep,arm=dress(c,hem,rx=.300,rz=.275,w=1.20,bust=.050,belly=.060,waist=.004,arm=1.22,sl=.62,sr=(.080,.070,.05),folds=8,fold=.020,flare=1.3); zc=ch[2]
    apr=lambda p:(p[:,2]>zc+.02)&(np.abs(p[:,0])<np.where(p[:,1]>hy+.10,.078,.115+.12*dep(p)))&(p[:,1]>hem+.075)&(p[:,1]<ch[1]+.10)
    def dr(p): q=sym(p); d=F(p); d=d-.0055*apr(p); g=c.loc(q,'uparm_l')[:,1]; d=d-.010*np.exp(-((g-.10)/.035)**2)*arm(p); return d-.006*np.exp(-((p[:,1]-hy-.105)/.018)**2)
    def pd(p,n,k):
        t=dep(p); sk=t>.02; th=np.arctan2(p[:,0],p[:,2]); u=np.where(arm(p),c.loc(sym(p),'uparm_l')[:,2],np.where(sk,th*.21,np.where(np.abs(n[:,0])>.7,p[:,2],p[:,0]))); v=p[:,1]; g=.046; j=np.floor(v/g); du=np.abs((u/g+.5*(j%2))%1-.5); dv=np.abs((v/g)%1-.5); r=c_cloth(p,n,'#b3403c','#7a2222',2); r=mix(r,'#f0e4c8',step(.30,.26,np.hypot(du,dv))*.95); r=mix(r,'#efe2c6',step(hem+.024,hem+.020,v+.006*np.sin(th*24))*.9)
        a=apr(p); w=c_cloth(p,n,'#e6dcc4','#b7a888',5); q=np.abs(p[:,0])-np.where(v>hy+.10,.078,.115+.12*t); w=mix(w,'#c98a86',step(.004,.001,np.abs(q+.010))*.8); w=mix(w,'#f8f4ea',step(.05,.35,nz(p,9,8))*.8); st_=step(.02,.30,nz(p*[1,.7,1],10,14)+.30*step(.22,.02,np.linalg.norm(p-[-.05,hy-.10,p[:,2].max()],axis=1)*0+np.hypot(p[:,0]+.045,(v-hy+.06)*.8))-.18); w=mix(w,'#7d1b16',st_*.85); hp_=np.min([np.hypot(np.hypot((p[:,0]-x)/1.,(v-y)/1.25),0) for x,y in ((.075,hy-.02),(.095,hy-.13))],0); w=mix(w,'#8e211a',step(.024,.017,hp_)*.7); r=np.where(a[:,None],w,r); r=mix(r,'#efe2c6',(np.abs(v-hy-.105)<.016)*.95); nk=J('neck'); cr=np.hypot(p[:,0],p[:,2]-nk[2]-.01)+.010*np.abs(np.sin(th*7)); r=mix(r,'#efe2c6',step(.122,.118,cr)*(v>nk[1]-.09)); pw=step(.12,.45,nz(p,8,21))*.35*(~a); return mix(mix(r,'#efe8da',pw),'#4e3b22',step(.55,1.,t)*step(-.1,.4,nz(p,12,4))*.55),.08+.35*st_*a
    c.part('dress',dr,(-.42,hem-.02,-.36),(.42,J('neck')[1]+.06,.42),.0105,2000,pd,bones=['hips','spine','chest','uparm_l','uparm_r','thigh_l','thigh_r'],p=3.5)
    S,Sm=shanks(c,.98,.75,.55,1.06,1.05); c.part('shanks',S,(-.32,0,-.26),(.32,hem+.14,.34),.0095,850,shank_paint(c,Sm,('#e6dabd','#8d7854'),('#c9b596','#83705a'),hoof=('#6b5644','#33261c')),bump=lambda p:Sm(p)*b_wool(p,1.15)*.8)
    PO=Pose(c); stand(PO,st); RL,RR=PO.world('hand_l')[0],PO.world('hand_r')[0]; nl=RL.T@unit(A([-.45,1.,.1])); nr=RR.T@unit(A([.35,1.,.1])); sk=('#e0ad98','#b87a68','#d58f82','#a8707a')
    lady_hand(c,'l',nl,.92,sk,('#e6dabd','#8d7854'),lo=.0,r=1.12,dirt='#f0e8d8',amt=.75); lady_hand(c,'r',nr,.92,sk,('#e6dabd','#8d7854'),lo=.0,r=1.12,dirt='#f0e8d8',amt=.75)
    def frk(q,h,p): h=mix(h,'#e59c92',step(.045,.018,np.linalg.norm(q-H.at((.062,.066,.085))*0-A([.060,.066,.080]),axis=1))*.55); f1,_,_=worley(p*88); return mix(h,'#a8683f',step(.22,.12,f1)*step(.09,.05,np.abs(q[:,1]-.085))*step(.08,.12,q[:,2])*.75)
    c.part('head',H,H.at((-.14,-.12,-.18)),H.at((.14,.29,.26)),.0066,2100,H.paint(face='#efe0c6',dark='#c7ab8c',wool=('#efe4c9','#9a8460'),nose='#dc8f88',eyes='#c39a84',lip='#c9615c',blood=.25,seed=6,mask=frk),bones=['neck','head'],focus=[(H.at((0,.05,.15)),.10,8),(H.at((.06,.115,.06)),.045,14),(H.at((-.06,.115,.06)),.045,14)],dens=2.4,bump=H.bump,p=4); H.eyes()
    for sd in 'lr': c.mesh('earm_'+sd,H.ear(sd,[(.080,.110,-.018),(.125,.092,-.006),(.158,.000,.016)],.036,spring=(.22,.2,.8)),H.ear_paint(sd,'#ecdcc0','#b59a78','#e0958c'),bones=['head','ear_'+sd],p=3,dens=1.8,flesh=True); nubs(H,sd,(.050,.208,.024),(.020,.040,.008),.0140,'#b89c74','#5a4430'); lashes(H,sd,6,.024)
    U,D=H.teeth(6,.0086,.0120,z0=.2255); c.mesh('teeth_up',U,lambda p,n,k:(mix('#f2ead2','#c9b078',.2+.6*nz(p,60)),.75),rigid='head',dens=2.2,shade=.5); c.mesh('teeth_low',D,lambda p,n,k:(mix('#e8dcbc','#b0945c',.3+.6*nz(p,60)),.75),rigid='jaw',dens=2.2,shade=.5)
    # the bow on top
    o=H.at((-.012,.248,.022)); T=Mesh()
    for m in (-1,1):
        for z in (1,): T+=ellm(o+[m*.058,.012,0],(.056,.040,.020),7,5).map(lambda v,m=m:np.stack([v[:,0],o[1]+(v[:,1]-o[1])*(.35+.9*np.clip(np.abs(v[:,0]-o[0])/.09,0,1.05)),v[:,2]],1))
        T+=tube('x',[o,o+[m*.030,-.020,.028],o+[m*.050,-.062,.030]],[.008,.013,.016],5,flat=.35)
    T+=ellm(o,(.018,.020,.022),7,5); c.mesh('bow',T,lambda p,n,k:(mix(mix(c_cloth(p,n,'#5b8aa0','#2f5468',3),'#e8dcc0',(np.sin(p[:,0]*260+p[:,1]*120)>.80)*.6),'#24404f',step(.0,-.5,k.cav)*.6),.3),rigid='head',dens=1.5,crease=70)
    # rolling pin across the apron, held in both hands
    bk,fw,R=posed(c,st,'hand_r'); (gr,ax,_),(gl,_,_)=c.grip('r',nr),c.grip('l',nl); a=fw(gr); b=posed(c,st,'hand_l')[1](gl); d=unit(b-a); Lg=np.linalg.norm(b-a); m_=(a+b)/2; PF=[(-Lg/2-.050,.009),(-Lg/2-.045,.014),(-Lg/2,.0125),(-Lg/2+.055,.0125),(-Lg/2+.057,.034),(-Lg/2+.066,.038),(0,.040)]; PF=PF+[(-x,r_) for x,r_ in PF[-2::-1]]
    def pin(p,n,k): w=fw(p); s=(w-m_)@d; r=c_wood(w,n,'#b98a55','#6d4526',d,3,60); r=mix(r,'#f0e6d2',step(.0,.35,nz(p,14,3))*(np.abs(s)<.1)*.7); return mix(r,'#7a1712',step(.05,.3,nz(p,18,9)+.6*(np.abs(s)<.09)*step(-.02,.07,s)-.25)*.95),.25
    c.mesh('pin',tube('x',[m_+d*x for x,_ in PF],[r_ for _,r_ in PF],9).map(bk),pin,rigid='hand_r',dens=1.3)
    c.std_cuts(waist=True,hands=True); biped_clips(c,**st); F0={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.55,{'hips@':(0,-.02,-.05),'spine':(-13,-20,0),'head':(10,16,8),'jaw':(18,0,0),'uparm_r':(-118,0,-16),'forearm_r':(-10,0,0),'uparm_l':(-40,0,40),'forearm_l':(-20,0,0),'leg_l>':(0,0,.03),'leg_r>':(0,0,-.08)}),(.70,{'hips@':(0,-.06,.13),'spine':(32,18,0),'head':(-18,-12,0),'jaw':(26,0,0),'uparm_r':(-22,0,12),'forearm_r':(34,0,0),'uparm_l':(20,0,40),'leg_l>':(0,0,.22),'leg_r>':(0,0,-.06,14)},'snap'),(.9,{'hips@':(0,-.06,.13),'spine':(34,20,0),'head':(-14,-12,0),'jaw':(4,0,0),'uparm_r':(-14,0,14),'forearm_r':(38,0,0),'uparm_l':(16,0,36),'leg_l>':(0,0,.22),'leg_r>':(0,0,-.06,14)}),(1.35,F0)])
    clip(c,'atk1',1.35,a1,events={'hit':.67})
    def a2(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.45,{'hips@':(0,-.05,-.10),'spine':(14,0,0),'head':(26,0,0),'uparm_l':(20,0,20),'uparm_r':(20,0,-14),**F0}),(.62,{'hips@':(0,-.04,.24),'spine':(26,0,0),'head':(22,0,0),'uparm_l':(34,0,40),'uparm_r':(30,0,-30),'leg_l>':(0,0,.26),'leg_r>':(0,0,.02,16)},'snap'),(1.2,F0)])
    clip(c,'atk2',1.2,a2,events={'hit':.60})
    def roll(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-2.7)/.5)); w=wave(t*1.25); P.rot('spine',(20+5*w)*k); P.rot('head',(10-5*w)*k,0,8*wave(t*.6)*k); P.rot('uparm_l',(-14-16*w)*k); P.rot('uparm_r',(-14-16*w)*k); P.rot('forearm_l',(26+16*w)*k); P.rot('forearm_r',(26+16*w)*k); P.move('hips',0,-.02*k,.02*w*k); P.rot('jaw',3*k*max(0,wave(t*2.5))); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_roll',3.2,roll)
    def curt(P,t,u): stand(P,st); b={'hips@':(0,-.13,0),'spine':(12,0,0),'head':(14,0,-10),'uparm_l':(16,0,22),'forearm_l':(44,0,0),'uparm_r':(4,0,-8),'leg_l>':(0,0,.05),'leg_r>':(-.02,.0,-.16,18)}; seq(P,t,[(0,F0),(.55,b),(.95,b),(1.6,F0)])
    clip(c,'sig_curtsy',1.6,curt); return c
def lace(p,u,v,s=.030,seed=0):
    """0 = hole .. 1 = black thread: a net with flowers in it"""
    a=np.abs(np.sin((u+v)*TAU/s*.8)),np.abs(np.sin((u-v)*TAU/s*.8)); net=step(.42,.20,np.minimum(*a)); f1,f2,i=worley(np.stack([u/(s*1.9),v/(s*1.9),u*0+seed],1)); an=f1+.0; return np.maximum(net,np.maximum(step(.36,.30,an)*step(.10,.14,an),step(.07,.05,an)))
def shorny():
    c=Creature('shorny','Shorny','burrow','a8',12,note='Suspicious. Shorn, never forgave it. Sews roasts, and mouths.',weapon='meat needle',mass=62); c.biped(H=1.80,head=.235,neck=.125,torso=.53,sh=.160,hip=.078,arm=(.31,.275,.185),digi=.19,hunch=15,neckf=20,armdown=54,elbow=16,stance=2,toeout=8)
    st=dict(pose={'spine':(3,10,0),'head':(-10,-16,7),'neck':(-4,0,0),'uparm_l':(0,-34,0),'uparm_r':(0,10,0)},arm_l=(34,4,104),hand_l=(0,0,0),arm_r=(8,14,62),breath=.7,sway=1.4,look=4.2,rate=.2,stride=.50,step=1.25,waddle=1.5,bob=.008,swing=10,lean=5,runlean=24,runstep=.5,twitch=.35)
    H=Sheep(c,1.12,L=1.13,roman=.016,cheek=.80,wide=.88,eye=(.062,.122,.060),er=.0215,look=(.50,-.04,.86),up=.0045,low=.0070,slant=-.30,grin=.0035,curl=-.008,poll=.1,chops=0,ruff=.55,lump=.004,cell=70,age=1.)
    hem=.10; J=c.h; hy=J('hips')[1]; ch=J('chest'); nk=J('neck'); F,dep,arm=dress(c,hem,rx=.215,rz=.235,w=.86,bust=.022,arm=1.0,sl=1.86,sr=(.055,.043,.036),folds=7,fold=.022,back=.055,flare=.62); zc=ch[2]
    def dr(p): q=sym(p); d=F(p); u=np.linalg.norm(q-J('uparm_l')-[.01,.030,0],axis=1)-.058; d=np.where(q[:,0]<.30,smin(d,u,.02),d); d=smin(d,chain(p,[nk-[0,.02,0],nk+(c.t('neck')-nk)*.72],[.064,.060],.01),.02); return d-.006*np.exp(-((p[:,1]-hy-.105)/.016)**2)-.004*step(.06,.0,np.abs((p[:,1]-hem-.17+.02*np.sin(np.arctan2(p[:,0],p[:,2])*10))))
    def pd(p,n,k):
        q=sym(p); t=dep(p); th=np.arctan2(p[:,0],p[:,2]-.02); ar=arm(p); l=c.loc(q,'uparm_l'); u=np.where(ar,np.arctan2(l[:,0],l[:,2])*.045,np.where(t>.02,th*.16,p[:,0])); v=np.where(ar,l[:,1],p[:,1]); w=c_cloth(p,n,'#3a2c42','#17121c',2); f1,f2,_=worley(np.stack([u/.055,v/.075,u*0],1)); w=mix(w,'#57415f',step(.10,.04,np.abs(f1-.34))*.55+step(.10,.06,f1)*.6); w=mix(w,'#6d5a78',step(.05,.6,k.cav)*.35)
        L=lace(p,u,v); yo=(~ar)&(v>ch[1]+.045+.03*np.cos(p[:,0]*40))&(t<=0); sk_=c_skin(p,n,'#a28d8a','#6f5a5c',seed=3); lc=mix(sk_,'#120e14',L*.96); lw=(t>0)&(v<hem+.17+.02*np.sin(th*10)); un=mix(c_cloth(p,n,'#8e1f22','#46090e',6),'#120e14',L*.95); r=np.where((yo|ar)[:,None],lc,np.where(lw[:,None],un,w))
        r=mix(r,'#0f0b11',(np.abs(v-hy-.105)<.014)|(ar&(c.loc(q,'forearm_l')[:,1]>.215))); bt=(np.abs(p[:,0])<.0085)&(np.abs((v/.032)%1-.5)<.27)&(p[:,2]>zc)&(v>hy+.12); r=mix(r,'#c9c3d2',bt*.8); du=step(.05,.5,nz(p,12,4)+.35*step(hem+.16,hem,v)-.05)*(t>0); r=mix(r,'#8a7a68',du*.55); return r,.18+.5*bt+.15*step(.0,.5,k.cav)
    c.part('dress',dr,(-.52,hem-.02,-.40),(.52,nk[1]+.16,.40),.0105,2100,pd,bones=['hips','spine','chest','neck','uparm_l','uparm_r','forearm_l','forearm_r','thigh_l','thigh_r','shin_l','shin_r'],p=3.5)
    S,Sm=shanks(c,.6,.95,.02,.9,1.0); c.part('shanks',S,(-.30,0,-.26),(.30,hem+.22,.30),.0095,520,shank_paint(c,lambda p:np.zeros(len(p)),('#a99a90','#5c5049'),('#3c3330','#1a1514'),hoof=('#1c1718','#080607')))
    PO=Pose(c); stand(PO,st); RL,RR=PO.world('hand_l')[0],PO.world('hand_r')[0]; fl=PO.world('hand_l')[0]@unit(c.t('hand_l')-J('hand_l')); nl=RL.T@unit(A([-.6,-.1,-.7])); nr=RR.T@unit(A([1,-.1,.1])); sk=('#8c7470','#5a4446','#7a4c50','#4a3f58')
    lady_hand(c,'l',nl,(.15,.35,.6,.8),sk,('#a99a90','#5c5049'),lo=.70,r=.80,long=1.28,claw=.012,amt=.85,wl=(.031,.014),woolr=.6); lady_hand(c,'r',nr,.95,sk,('#a99a90','#5c5049'),lo=.70,r=.82,long=1.15,claw=.008,amt=.85,wl=(.031,.014),woolr=.6)
    def scar(q,h,p):
        a=H.a(p); h=mix(h,'#8f8884',step(.10,.40,nz(p,40,5)+.5*step(.12,.24,q[:,2])-.05)*.55); return mix(h,'#a4494a',step(.0045,.0020,np.abs(a[:,0]*.9+a[:,1]*.4-.062-.004*np.sin(a[:,1]*200)))*(a[:,1]>.02)*(a[:,1]<.10)*(a[:,0]>0)*(a[:,2]>.05)*.9)
    HP=H.paint(face='#4a3e3a',dark='#1e1817',wool=('#b9aaa0','#7d6c66'),nose='#4a3a3c',eyes='#120d0d',lip='#6b4645',blood=.3,seed=9,mask=scar)
    def hp(p,n,k): r,g=HP(p,n,k); a=H.a(p); q=sym(a); w=step(.003,-.002,H.fur(q)-H.skull(q)); r=mix(r,'#cfc0b2',w*(np.sin(a[:,1]*190+3*nz(p,9))>.35)*.45); return mix(r,'#8d2320',w*step(.30,.42,nz(p*[1,2.2,1],24,8))*.95),g
    c.part('head',H,H.at((-.13,-.13,-.17)),H.at((.13,.25,.30)),.0066,1950,hp,bones=['neck','head'],focus=[(H.at((0,.05,.17)),.11,7),(H.at((.06,.12,.06)),.045,14),(H.at((-.06,.12,.06)),.045,14)],dens=2.4,bump=lambda p:H.bump(p)*.5,p=4); H.eyes(iris='#d9a43a',white='#cbb98c',pupil='goat',psize=.42,isize=.80,glow=.12)
    c.mesh('earm_l',H.ear('l',[(.076,.128,-.020),(.140,.168,-.022),(.205,.190,-.016)],.026,spring=(.55,.3,.2)),H.ear_paint('l','#3f3431','#1c1615','#8a5a5c'),bones=['head','ear_l'],p=3,dens=1.8,flesh=True); c.mesh('earm_r',H.ear('r',[(.076,.128,-.020),(.135,.150,-.030),(.180,.120,-.050)],.026,spring=(.55,.3,.2)),H.ear_paint('r','#3f3431','#1c1615','#8a5a5c'),bones=['head','ear_r'],p=3,dens=1.8,flesh=True)
    nubs(H,'l',(.036,.176,.018),(.012,.070,-.010),.0155,'#4a4038','#171210',5); nubs(H,'r',(.036,.176,.018),(.010,.034,-.004),.0160,'#4a4038','#171210',2,broken=True)
    U,D=H.teeth(5,.0082,.0170,gap=.18,miss=((1,3),(-1,1),(-1,3))); 
    for m,b in ((U,'head'),(D,'jaw')): c.mesh('teeth_'+b,m,lambda p,n,k:(mix('#cdb67c','#5f4220',.3+.7*nz(p,60)),.6),rigid=b,dens=2.2,shade=.5)
    # mantilla on a comb, a scrap of net across the eyes, a dead rose
    rows=[(.30,.232,-.005),(.74,.212,-.010),(1.0,.150,-.016),(1.08,.060,-.022),(1.14,-.040,-.036),(1.30,-.15,-.055),(1.50,-.27,-.070),(1.62,-.36,-.075)]; nu=11; V=[]
    for i,(sc,y,z) in enumerate(rows):
        for j in range(nu): a=math.radians((-1+2*j/(nu-1))*(112-5*i)); w=1+.06*math.sin(j*2.4+i*.4)*(i>2); V.append(H.at((math.sin(a)*.104*sc*w,y-(.022*(j%2) if i==len(rows)-1 else 0),z-math.cos(a)*.108*sc*w)))
    Fq=[]
    for i in range(len(rows)-1):
        for j in range(nu-1): a=i*nu+j; Fq+=[[a,a+1,a+nu+1],[a,a+nu+1,a+nu]]
    V=A(V); m0=len(Fq)//2; nn=np.cross(V[Fq[m0][1]]-V[Fq[m0][0]],V[Fq[m0][2]]-V[Fq[m0][0]]); Fq=Fq if nn[2]<0 or nn@(V[Fq[m0][0]]-H.at((0,.08,0)))>0 else [t[::-1] for t in Fq]
    c.bone('veil','head',H.at((0,.06,-.13)),H.at((0,-.34,-.17)),.09,spring=(.10,.18,1.),skin=False)
    def vp(p,n,k): a=H.a(p); th=np.arctan2(a[:,0],-a[:,2]); L=lace(p,th*.12,a[:,1],.034,3); e=step(-.30,-.33,a[:,1])+step(1.72,1.80,np.abs(th)); r=mix('#5d4c66','#141016',np.clip(L+e,0,1)); return mix(r,'#93867c',step(.15,.6,nz(p,14,5))*.35),.15
    c.mesh('veilm',Mesh().add('x',V,Fq,np.zeros((len(V),2))).add('x',V-nr_(V,Fq)*.004,[t[::-1] for t in Fq],np.zeros((len(V),2))),vp,bones=['head','veil'],p=3)
    N=Mesh(); sf=lambda a,b:H.at((a*.098,.215-b*.155,.050+(.060+.075*b)*math.sqrt(max(0,1-(a*.92)**2))))
    for k in range(-3,5):
        for g in (1,-1):
            P=[sf(k*.30+g*(t-.5)*1.25,t) for t in np.linspace(0,.88,6) if abs(k*.30+g*(t-.5)*1.25)<=1.0]
            if len(P)>2: N+=tube('x',P,.0013,3,cap=False)
    c.mesh('net',N,lambda p,n,k:(np.tile(col('#0d0a0e'),(len(p),1)),.3),rigid='head',dens=.8,shade=.3)
    o=H.at((.070,.205,.030)); T=Mesh(); rr=np.random.default_rng(2)
    for i in range(9): a=i*2.4; q=.010+.0025*i; T+=ellm(o+A([math.cos(a)*q,.012-.0015*i,math.sin(a)*q]),(.014,.012,.014),5,4)
    c.mesh('rose',T,lambda p,n,k:(mix('#7c1f2a','#22080c',.4+.6*nz(p,90)-k.cav*.4),.2),rigid='head',dens=1.3)
    # needle, twine, and a heart for a pincushion
    o,ax,f=c.grip('r',nr); ax=ax if (RR@ax)[2]>0 else -ax; mt=lambda p,n,k:(mix(c_metal(p,n,'#c9ccd0','#6a4a2c',.2,2),'#6d0d0b',step(.24,.33,(p-o)@ax)*.75),.85); T=tube('x',[o-ax*.10,o-ax*.06,o+ax*.18,o+ax*.36,o+ax*.44],[.0062,.0058,.0056,.0045,.0006],6); e=o-ax*.112; T+=tube('x',[e+ax*math.cos(a)*.016+f*math.sin(a)*.008 for a in np.linspace(0,TAU,8)],.0030,4,cap=False); c.mesh('needle',T,mt,rigid='hand_r',dens=1.4)
    bk,fw,_=posed(c,st,'hand_r'); a=fw(e); c.bone('twine','hand_r',bk(a),bk(a-[0,.34,.02]),.02,spring=(.06,.14,1.),skin=False); c.mesh('twinem',tube('x',[bk(a+v) for v in spline([(0,0,0),(-.012,-.05,-.03),(.006,-.15,-.02),(-.010,-.25,-.03),(.008,-.36,-.02)],10)],.0032,4),lambda p,n,k:(mix('#b8312a','#4d0f0c',step(-.2,.5,nz(p,60))),.2),bones=['hand_r','twine'],p=3)
    W,E=J('forearm_l'),J('hand_l'); x=W+(E-W)*.80; u=unit(E-W); bkl,fwl,Rl=posed(c,st,'forearm_l'); d=unit(A([.55,.35,.75])@Rl); d=unit(d-u*(d@u)); h=x+d*.052; T=ellm(h,(.032,.032,.032),8,6)+tube('x',[h+d*.02,h+d*.040+u*.012],[.013,.009],6)+tube('x',[x+(d*math.cos(a)+np.cross(u,d)*math.sin(a))*.044 for a in np.linspace(0,TAU,9)],.006,4,cap=False)
    c.mesh('heart',T,lambda p,n,k:(mix('#8f2a26','#3c0a0c',.45+nz(p,50)),.75),rigid='forearm_l'); T=Mesh()
    for i in range(6): v=unit(d+u*rr.uniform(-1,1)*.8+np.cross(u,d)*rr.uniform(-1,1)*.8); T+=tube('x',[h+v*.028,h+v*.054],.0014,3)+ellm(h+v*.056,(.0042,)*3,4,3)
    c.mesh('pins',T,lambda p,n,k:(mix('#d8d8dc','#d9b030',step(.050,.054,np.linalg.norm(p-h,axis=1))),.8),rigid='forearm_l')
    c.std_cuts(waist=True,hands=True); biped_clips(c,**st); F0={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}
    def a1(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.38,{'hips@':(-.02,-.06,-.07),'spine':(6,-40,0),'head':(0,34,0),'uparm_r':(46,0,-14),'forearm_r':(-34,0,0),'uparm_l':(-6,30,20),'leg_l>':(0,0,.05),'leg_r>':(0,0,-.10)}),(.50,{'hips@':(.02,-.11,.26),'spine':(22,34,0),'head':(-14,-26,0),'jaw':(12,0,0),'uparm_r':(-68,0,10),'forearm_r':(58,0,0),'uparm_l':(50,30,34),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.12,24)},'snap'),(.66,{'hips@':(.02,-.11,.26),'spine':(22,36,0),'head':(-14,-28,0),'uparm_r':(-66,0,10),'forearm_r':(56,0,0),'hand_r':(0,0,30),'uparm_l':(50,30,34),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.12,24)}),(1.05,F0)])
    clip(c,'atk1',1.05,a1,events={'hit':.48})
    up={'spine':(-10,-14,0),'head':(4,10,0),'uparm_r':(-128,0,-18),'forearm_r':(-30,0,0),'hand_r':(70,0,0),**F0}; dn={'hips@':(0,-.05,.12),'spine':(26,16,0),'head':(-16,-10,0),'jaw':(20,0,0),'uparm_r':(-48,0,12),'forearm_r':(10,0,0),'hand_r':(70,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,-.04,10)}
    def a2(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.40,up),(.52,dn,'snap'),(.74,{**up,'hips@':(0,-.02,.10),'leg_l>':(0,0,.20),'leg_r>':(0,0,-.04)}),(.86,{**dn,'hips@':(0,-.08,.18)},'snap'),(1.3,F0)])
    clip(c,'atk2',1.3,a2,events={'hit':.50,'hit2':.84})
    def sniff(P,t,u): stand(P,st); k=ease(t/.6)*(1-ease((t-2.4)/.6)); w=wave(t*.55); P.rot('spine',16*k,26*w*k,0); P.rot('neck',14*k); P.rot('head',-22*k+4*wave(t*3.2)*k,26*w*k,8*w*k); P.move('hips',0,-.02*k,.05*k); P.rot('uparm_l',-14*k,0,0); P.rot('hand_l',-18*k*abs(wave(t*1.5))); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_sniff',3.,sniff)
    def sew(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-2.6)/.5)); w=wave(t*.95,-.25)*.5+.5; P.rot('head',14*k,16*k,-6*k); P.rot('uparm_r',(-28-40*w)*k,0,(20-46*w)*k); P.rot('forearm_r',(-50-10*w)*k); P.rot('uparm_l',4*k); P.rot('jaw',4*k*w); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_sew',3.1,sew); return c
def ellm(o,r,a=8,b=6): return sphere('x',1.,a,b).move(0,-1,0).scale(*r).move(*o)
ALL=[ramius,ewely,shorny]
