"""The old war: lizard men who chewed too much of the blue flower, the figments of area 38, the Spectral Hunter and his hounds."""
from creatures.anim import *
from types import SimpleNamespace as NS
# ============================================================ shared tools
def turn_to(a,b,lim=180):
    """smallest rotation that takes direction a to b, at most lim degrees"""
    a,b=unit(a),unit(b); v=np.cross(a,b); s=np.linalg.norm(v)
    if s<1e-6: return np.eye(3)
    w=min(math.atan2(s,a@b),math.radians(lim)); k=v/s; K_=A([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(w)*K_+(1-math.cos(w))*K_@K_
def aim(P,sd,d,lim=95):
    """turns the wrist so that the held shaft points along d"""
    c=P.c; ax=c.grip(sd)[1]; h='hand_'+sd; Rp=P.world('forearm_'+sd)[0]; R=P.world(h)[0]; f=unit(R@(c.t(h)-c.h(h))); d=unit(d); a=R@ax; pj=lambda v:v-f*(v@f); q=pj(d)
    if np.linalg.norm(q)>.12: R=turn_to(pj(a),q,110)@R      # the forearm rolls first, the rest is wrist
    P.R[h]=Rp.T@turn_to(R@ax,d,lim)@R; return P
def wield(P,pos,d,sd='r',pole=None,lim=95):
    """the closed hand goes to pos (creature space) and the shaft points along d"""
    g=P.c.grip(sd)[0]; m=1 if sd=='l' else -1; w=A(pos,float); pole=(m*.7,-.7,-.35) if pole is None else pole
    for _ in range(4): P.R.pop('hand_'+sd,None); P.ik('arm_'+sd,w,pole,keep=False); aim(P,sd,d,lim); w=w+(A(pos)-P.point('hand_'+sd,g))*.9
    return P
def second(P,along,sd='l',main='r',flip=1,pole=None):
    g,ax,_=P.c.grip(main); return wield(P,P.point('hand_'+main,g+ax*along),P.world('hand_'+main)[0]@ax*flip,sd,pole)
def K(t,*ks):
    """value at time t of keys (time, vector[, 'snap'|'ease'|'lin'])"""
    if t<=ks[0][0]: return A(ks[0][1],float)
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]: f={'snap':snap,'ease':ease,'lin':lin}[b[2] if len(b)>2 else 'ease']((t-a[0])/(b[0]-a[0])); return A(a[1],float)*(1-f)+A(b[1],float)*f
    return A(ks[-1][1],float)
def post(c,names,fn):
    """fn(P,t,u) again over finished clips"""
    for k in c.clips:
        if k['name'] in names:
            for i,P in enumerate(k['fr']): u=i/(k['n']-1); fn(P,u*k['dur'],u)
def spear_at(P,h,d,along=None,**k):
    """h relative to the chest joint, scaled with the creature"""
    s=P.c.H/1.85; wield(P,P.world('chest')[1]+A(h)*s,d,**k)
    if along is not None: second(P,along*s)
FEET={'leg_l>':(0,0,0),'leg_r>':(0,0,0)}
def blade(o,ax,side,prof,th=.012):
    """double-edged blade: prof=[(along, half width on the -side, half width on the +side, thickness 0..1)]"""
    ax,side=unit(ax),unit(side); side=unit(side-ax*(side@ax)); nr=np.cross(side,ax); o=A(o,float); V=[]; F=[]
    for t,l,r,k in prof: q=o+ax*t+side*(r-l)*.25; V+=[o+ax*t-side*l,q+nr*th*k,o+ax*t+side*r,q-nr*th*k]
    for i in range(len(prof)-1):
        for j in range(4): a,b=i*4+j,i*4+(j+1)%4; F+=[[a,b,b+4],[a,b+4,a+4]]
    V=A(V); F=A(F); vol=np.einsum('ij,ij->i',V[F[:,0]]-V.mean(0),np.cross(V[F[:,1]]-V.mean(0),V[F[:,2]]-V.mean(0))).sum(); F=F if vol>0 else F[:,::-1]; return Mesh().add('x',V,F,np.zeros((len(V),2)))
def ring(o,ax,r,w,n=10,sx=None,k=5):
    """closed loop of cord round an axis"""
    ax=unit(ax); x=unit(np.cross(ax,[.31,.2,.93] if sx is None else sx)); y=np.cross(ax,x); return tube('x',[A(o)+(x*math.cos(a)+y*math.sin(a))*r for a in np.linspace(0,2*np.pi,n+1)],w,k,cap=False)
def binding(o,ax,a,b,r,w=.004): n=min(7,max(2,int((b-a)/(w*1.7)))); m=Mesh(); [m.__iadd__(ring(A(o)+unit(ax)*(a+(b-a)*(i+.5)/n),ax,r,w if (b-a)/n<w*2.2 else (b-a)/n/2.,7,k=3)) for i in range(n)]; return m
def links(pts,r=.004,w=.011):
    """a chain along points"""
    M=Mesh(); pts=A(pts)
    for i in range(len(pts)-1): a,b=pts[i],pts[i+1]; d=unit(b-a); s=unit(np.cross(d,[.3,.5,.8])); s=np.cross(d,s) if i%2 else s; m=(a+b)/2; h=np.linalg.norm(b-a)*.72; M+=tube('x',[m-d*h,m+s*w,m+d*h,m-s*w,m-d*h],r,3,cap=False)
    return M
def shell(b,n,o,hw,t=.007,off=.003,within=None):
    """strap or belt lying on the body sdf b: a slab with normal n through o, half width hw"""
    n=unit(n); o=A(o,float)
    def f(p): d=smax(np.abs(b(p)-off)-t,np.abs((p-o)@n)-hw,.003); return d if within is None else np.maximum(d,within(p))
    return f
# ------------------------------------------------------------ painted patterns: masks 0..1
def plane(p,c,d,up): d=unit(d); u=unit(np.cross(up,d)); v=np.cross(d,u); q=p-A(c); return q@u,q@v,q@d
def hprint(p,n,c,d,up,s=.1,m=1):
    """a hand dipped in paint and slapped on"""
    u,v,w=plane(p,c,d,up); u=u*m/s; v=v/s; e=np.hypot(u/.42,(v+.15)/.45)-1
    for i,a in enumerate((-.42,.0,.42)): L=(.98,1.16,1.0)[i]; t=np.clip((u*math.sin(a)+v*math.cos(a))/L,.2,1); e=np.minimum(e,(np.hypot(u-math.sin(a)*L*t,v-math.cos(a)*L*t)-.150+.03*t)*3)
    t=np.clip((u*math.sin(-1.15)+v*math.cos(-1.15))/.8,.2,1); e=np.minimum(e,(np.hypot(u+math.sin(1.15)*.8*t,v-math.cos(1.15)*.8*t+.1)-.14)*3)
    return step(.12,-.12,e)*step(.0,.35,n@unit(d))*(np.abs(w)<s*1.6)*step(-.6,-.25,nz(p,50,3)+.05)
def spiral(p,n,c,d,up,R=.13,pitch=.036,w=.46,sgn=1):
    u,v,z=plane(p,c,d,up); r=np.hypot(u,v)+.004*nz(p,30); f=(r/pitch-sgn*np.arctan2(v,u)/(2*np.pi))%1; return step(w+.06,w-.06,np.abs(f-.5)*2)*step(R,R-.006,r)*step(-.1,.25,n@unit(d))*(np.abs(z)<R*1.3)
def hash2(a,b,s=0): return np.abs(np.sin(a*127.1+b*311.7+s*74.7)*43758.5453)%1
def script(u,v,h=.030,w=.024,seed=0):
    """rows of brushed signs. u along the row, v up, metres"""
    v=v/h; j=np.floor(v); t=v-j; u=u/w+hash2(j,j*0,seed)*3; i=np.floor(u); s=u-i; b=[hash2(i,j,seed+k)>x for k,x in enumerate((.45,.55,.6,.62,.5,.6))]; W=.085
    q=b[0]&(np.abs(s-.28)<W)&(t>.12)&(t<.9); q|=b[1]&(np.abs(t-.72)<W)&(s>.12)&(s<.85); q|=b[2]&(np.abs(s-t)<W*1.2)&(t>.15)&(t<.85); q|=b[3]&(np.abs(np.hypot(s-.55,t-.42)-.22)<W*.8); q|=b[4]&(np.hypot(s-.72,t-.2)<.11); q|=b[5]&(np.abs(t-.2)<W)&(s>.1)&(s<.6); return (q&(hash2(i,j,seed+9)>.08)).astype(float)
def leaves(u,v,w,h,seed=0):
    """overlapping rows of pointed leaves: (random id 0..1, shade 0 dark under the next one .. 1, rib 0..1)"""
    v=v+h*.18*np.sin(u*37+seed); best=np.full(len(u),9.); I=np.zeros(len(u)); S_=np.zeros(len(u)); Rb=np.zeros(len(u)); j0=np.floor(v/h)
    for k in (1,0):         # upper rows lie on the lower ones
        j=j0+k; uu=u/w+.5*(j%2)+.25*hash2(j,j*0,seed); i=np.floor(uu); x=(uu-i-.5)*2; y=(j+1)*h-v+0*u; y=y/(1.75*h)+.12*(hash2(i,j,seed)-.5); wd=np.clip(1.15*(1-np.clip((y-.35)/.62,0,1)**1.7),0,2); in_=(np.abs(x)<wd)&(y<.98)&(best>1); best=np.where(in_,0,best); I=np.where(in_,hash2(i,j,seed+5),I); S_=np.where(in_,step(.0,.35,wd-np.abs(x))*(.55+.45*step(.1,.7,y)),S_); Rb=np.where(in_,step(.12,.03,np.abs(x))+.5*step(.75,.95,np.abs(np.sin((y*9-np.abs(x)*2.2)))),Rb)
    return I,S_,Rb
STEEL=lambda p,n,k:(c_metal(p,n,'#8a8d90','#6e3a18',.35,2),.6)
CORD=lambda p,n,k:(c_cloth(p,n,'#8a7448','#3c2e1a',4),.1)
GOLD=lambda p,n,k:(c_metal(p,n,'#c79a3a','#5a3c14',.3,1),.7)
BONE=lambda p,n,k:(mix(c_bone(p,n),'#3a2a1c',step(0,-.5,k.cav)*.7),.35)
FLINT=lambda p,n,k:(mix('#1c2226','#5c6a70',step(.1,.6,nz(p,55,2))),.85)
# ============================================================ lizard men
def lizard(id,name,hp,H=1.85,hunch=20,neckf=32,mz=.09,hw=1.,hs=1.,w=.92,belly=.0,ribs=.3,arm=.95,leg=.95,musc=.5,neck=1.25,pouch=1.,brow=1.,jowl=1.,taill=1.,tailr=1.,stub=False,sag=0.,lidcut=.35,base='#5c7a3a',dark='#26361c',belc='#cfc08a',band='#2c3a1a',pc='#b8583a',lip='#8c7a58',iris='#e8b030',blue=None,blood=None,crest='knobs',crestc=('#7c8a4a','#3a4424'),teeth=.8,area='wandering',weapon='',note='',seed=0,eyes=('#e8b030','#e8b030'),handsl=.35,fx=None,gore='flesh',claw=.02,mass=85,tris=(2100,1080),glow=.22,ps=.62,fade=None,mouthopen=.0085,flank='#a8903c',elbow=18,ra=1.,scale=.015):
    c=Creature(id,name,'reptile_spectral',area,hp,gore=gore,note=note,weapon=weapon,mass=mass,fx=fx); z=H/1.85
    c.biped(H=H,head=.17*hs*z,neck=.15*z,torso=.54*z,sh=.195*z*w/.92,hip=.10*z,arm=(.29*z,.27*z,.17*z),hunch=hunch,neckf=neckf,digi=.21*z,stance=5,toeout=14,armdown=52,elbow=elbow,r=1.05,ra=ra); s=hs*z; hd=c.h('head'); J=c.h; nd=unit(c.t('neck')-J('neck'))
    c.face(eye=(.050*s*hw,.094*s,.052*s),jaw=((0,.034*s,-.012*s),(0,.0*s,.13*s)),mouth=(0,.036*s,(.13+mz)*s),soft=.006*s)
    c.bone('pouch','jaw',hd+[0,-.012*s,.045*s],hd+A([0,-.12*pouch,.055])*s,.03,spring=(.35,.3,.6),skin=False)
    o=J('hips')+A([0,.01,-.05])*z; tp=[o]; 
    for v in ((0,-.12,-.15),(0,-.17,-.16),(0,-.15,-.20),(0,-.06,-.23),(0,.05,-.21)): tp.append(tp[-1]+A(v)*z*taill)
    NT=4 if stub else 5
    for i in range(NT): c.bone(f'tail{i}','hips' if i==0 else f'tail{i-1}',tp[i],tp[i+1],(.075,.06,.045,.032,.02)[i]*z,**(dict(spring=(.5,.22,.35)) if i>=3 else {}))
    tr=A([.098,.078,.060,.043,.026,.007])*z*tailr; tr=tr[:NT+1]; 
    if stub: tr[-1]=.024*z
    e0=A([.050*hw,.094,.052]); tip=.135+mz
    def head(p):
        def fn(p):
            a=(p-hd)/s; a=a/[hw,1,1]; q=sym(a); d=ell(a,(0,.076,-.008),(.066,.066,.090)); d=smin(d,chain(q,[(.018,.072,.05),(.016,.060,.10+mz*.5),(.010,.053,tip-.018)],[.044,.033,.022],.02),.022); d=smin(d,ell(q,(.010,.066,tip-.014),(.014,.014,.016)),.010)                                   # skull, long flat muzzle, nose
            d=smin(d,chain(q,[(.022,.108,.098),(.052,.121*brow**.15,.066),(.060,.112,.010),(.050,.095,-.05)],A([.007,.0135,.0125,.012])*brow**.5,.01),.010); d=smin(d,ell(q,(.046,.036,-.018),A([.030,.044,.046])*jowl),.022)       # brow ridge, jaw muscle
            j=chain(q,[(.036,.012,-.012),(.026,.004,.06),(.008,.008,tip-.028)],[.026,.024,.017],.015); d=smin(d,j,.010); ym=.032+.010*np.sin(np.clip((a[:,2]-.01)/(tip-.01),0,1)*7.5)*(1-.3*np.clip(a[:,2]/tip,0,1)); ml=np.maximum(np.abs(a[:,1]-ym)-mouthopen*step(-.02,.05,a[:,2])*(.55+.45*step(.0,tip,a[:,2])),-(a[:,2]-.004)); d=smax(d,-np.maximum(ml,.018-a[:,2]*.5-q[:,0]),.004)
            d=smin(d,smax(chain(q,[(.053,ym.mean()+.012,.0),(.040,.046,.07),(.026,.046,tip-.05),(.004,.046,tip+.003)],[.007,.0068,.0062,.006],.006),-(a[:,1]-ym-mouthopen*.7),.003),.006)      # lip scales
            d=smax(d,-ell(q,e0/[hw,1,1]+[.012,0,.006],(.021,.0185,.0205)),.006); L=np.linalg.norm(q-e0/[hw,1,1],axis=1); d=smin(d,smax(np.abs(L-.0235)-.0032,-(q[:,1]-e0[1]-.0165+lidcut*.018),.003),.004)                                               # socket and lid
            d=smax(d,-sd_sphere(q,(.017,.066,tip+.001),.0052),.004); d=smax(d,-ell(q,(.071,.062,-.038),(.012,.014,.010)),.006)                                                               # nostril, ear drum
            if sag: d=d-sag*.006*np.sin(a[:,1]*170+6*a[:,2]*20)*step(.05,-.02,a[:,1])
            return d*s*min(hw,1)
        return local(p,hd+A([0,.05,.05])*s,(.20+mz)*s,fn)
    hands={'l':c.hand('l',curl=handsl,claw=claw,fingers=3,long=1.12,r=1.1),'r':c.hand('r',curl=.95,claw=claw,fingers=3,long=1.1,r=1.1)}
    B=body(c,w=w,d=1.05,belly=belly,ribs=ribs,arm=arm,leg=leg,neck=neck,musc=musc,spine=.7,hands=hands,feet=dict(kind='claw',s=1.05*z,claw=.026*z))
    def sk(p):
        d=smin(B(p),head(p),.03*s); t=chain(p,[J('spine')*.35+o*.65]+tp[:NT+1],list(tr[:1]*1.05)+list(tr),.03*z); d=smin(d,t,.05*z)
        if sag: q=sym(p); d=d-sag*.010*step(.3,.8,nz(p*[.6,2.2,.6],10,seed))*step(.5*z,.8*z,p[:,1])
        return d
    cut0=hd+A([0,-.012,-.030])*s; cn=unit(nd+[0,.6,0]); hp_=lambda p:(p-cut0)@cn
    tl=lambda p:np.clip(np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A(tp),axis=0),axis=1))])[np.argmin([np.linalg.norm(p-q,axis=1) for q in tp],0)],0,9)
    def pt(p,n,k):
        a=(p-hd)/s; inh=(a[:,2]>-.13)&(np.abs(a[:,0])<.12)&(a[:,1]>-.05)&(hp_(p)>-.01); tail=(p[:,2]<o[2]-.05*z)&(p[:,1]<o[1]+.06*z); under=step(.05,-.55,n[:,1]); fr=np.where(tail,under,np.where(inh,step(.055,.0,a[:,1]),step(.0,.6,n[:,2]+.25*under)*step(.22*z,.12*z,np.abs(p[:,0]))*step(.55*z,.75*z,p[:,1]))); y=np.where(tail,-p[:,2]*1.3,p[:,1])/z
        bd=step(.15,.55,np.sin(y*44+3.5*nz(p,6,seed)+np.abs(p[:,0])*16)+.5*nz(p,14,seed+3)-.1); rgb=c_scales(p,n,base,dark,scale,seed,alt=mix(base,dark,A([.4]))[0]); fl=step(.35,.9,np.abs(n[:,0]))*step(-.25,.35,nz(p,11,seed+6)+.1)*step(.5*z,.8*z,p[:,1]+.6*tail); rgb=mix(rgb,flank,fl*.55*(1-fr)); rgb=mix(rgb,band,bd*.85*(1-fr)); rgb=mix(rgb,mix(base,'#ffffff',A([.35]))[0],step(.35,.6,nz(p,40,seed+8))*.35*(1-bd)*(1-fr))
        sc=step(.75,1.,np.abs(np.sin(y*62))); bl=mix(belc,mix(belc,dark,A([.55]))[0],.25+.6*nz(p,9,seed+2)); bl=mix(bl,mix(belc,dark,A([.75]))[0],(1-step(.0,.32,np.abs(np.sin(y*62))))*.8); rgb=mix(rgb,bl,fr*.9)
        lim=step(.30*z,.05*z,p[:,1]); rgb=mix(rgb,'#2c2418',lim*(.35+.5*step(-.2,.4,nz(p,16,4)))); rgb=mix(rgb,dark,step(0,-.7,k.cav)*.4)
        ym=.034; mo=inh&(np.abs(a[:,1]-ym)<.022)&(np.abs(a[:,0])<.026+.0*a[:,2])&(a[:,2]<tip-.012)&(np.abs(n[:,1])>.45)&(a[:,2]>.0); rgb=np.where(mo[:,None],mix('#8a2f3a','#3a0c14',.5+nz(p,40)),rgb)
        li=inh&~mo&(np.abs(a[:,1]-ym-.002)<.018)&(a[:,2]>.0); rgb=mix(rgb,lip,li*(.45+.4*step(-.2,.3,np.sin(a[:,2]*300)))); ey=np.linalg.norm(np.stack([np.abs(a[:,0])-e0[0],a[:,1]-e0[1],a[:,2]-e0[2]],1),axis=1); rgb=mix(rgb,'#12100c',step(.033,.024,ey)*.8); rgb=mix(rgb,pc,step(.046,.036,ey)*step(.028,.036,ey)*.55); rgb=mix(rgb,'#241a16',inh*step(.011,.006,np.linalg.norm(np.stack([np.abs(a[:,0])-.017,a[:,1]-.066,a[:,2]-tip],1),axis=1)))
        g=np.full(len(p),.42)
        if blue is not None: m=np.clip(blue(p,n,NS(a=a,inh=inh,z=z,s=s,c=c)),0,1)*step(-.62,-.25,nz(p,34,seed+5)-.15*step(.2,.6,nz(p,8,seed))); m=m*np.where(mo,0,1); rgb=mix(rgb,mix('#2455c4','#5b9cf0',step(-.3,.5,nz(p,22,2))),m*.93); g=np.where(m>.4,.12,g)
        if blood is not None: m=blood(p,n); rgb=mix(rgb,mix('#8e1712','#3c0806',.5+nz(p,40)),np.clip(m,0,1)); g=np.maximum(g,m*.9)
        return (fade(p,n,k,rgb),g*.4) if fade else (rgb,g)
    bump=lambda p:b_scales(p,scale)*.9; lo=lambda *v:tuple(A(v,float)); x=.80*z
    # body and head are the same skin, cut in two at the jaw so that the face gets the finer grid
    c.part('body',lambda p:smax(sk(p),hp_(p)-.004,.002),(-x,0,tp[NT][2]-.05),(x,hd[1]+.07*s,.55*z),.0098*z,tris[0],pt,focus=[(J('hand_l')+(c.t('hand_l')-J('hand_l'))*.6,.10*z,2.5),(J('hand_r')+(c.t('hand_r')-J('hand_r'))*.6,.10*z,2.5)],bump=bump)
    c.part('head',lambda p:smax(sk(p),-hp_(p)-.004,.002),hd+A([-.14*hw,-.12,-.16])*s,hd+A([.14*hw,.20,tip+.04])*s,.0056*s,tris[1],pt,focus=[(hd+A([m*.05,.09,.06])*s,.05*s,5) for m in (-1,1)]+[(hd+A([0,.04,tip-.04])*s,.06*s,3)],dens=1.75,bump=lambda p:b_scales(p,scale*.62)*.8)
    for sd,m,ir in (('l',1,eyes[0]),('r',-1,eyes[1])):
        if ir: c.eye(sd,.0222*s,iris=ir,white='#c8b070',pupil='round',psize=ps if ir!='#b8c4c0' else .001,isize=.98,glow=glow if ir!='#b8c4c0' else .0,look=(m*.72,.10,.70),veins=.7)
    T=Mesh(); r=np.random.default_rng(seed)      # teeth: small pegs, some gone
    for m in (-1,1):
        for i in range(9):
            zz=.045+(tip-.055)*i/8.5; xx=(.0385-.022*(i/8.5)**1.4)*hw; ym=.032+.010*math.sin(min(1,max(0,(zz-.01)/(tip-.01)))*7.5)*(1-.3*zz/tip); L=(.013+.007*(i in(2,6)))*(.8+.4*r.random())
            if r.random()<teeth: T+=tube('x',[(m*xx,ym+.010,zz),(m*xx,ym+.010-L*1.15,zz-.002)],[.0046,.0008],4)
    tp_=lambda p,n,k:(mix('#d8c894','#6e5228',.35+.6*nz(p,60)),.6)
    if T.parts: c.mesh('teeth_up',T.scale(s).move(*hd),tp_,rigid='head',dens=.7)
    T=Mesh()
    for m in (-1,1):
        for i in range(7):
            zz=.050+(tip-.062)*i/6.5; xx=(.033-.021*(i/6.5)**1.4)*hw; ym=.032+.010*math.sin(min(1,max(0,(zz-.01)/(tip-.01)))*7.5)*(1-.3*zz/tip)
            if r.random()<teeth: T+=tube('x',[(m*xx,ym-.010,zz),(m*xx,ym+.004+.004*r.random(),zz)],[.004,.0006],4)
    T_=chain; tg=spline([(0,.012,.02),(0,.022,.08),(0,.020,tip-.03)],6); c.mesh('tongue',tube('x',tg,[.012,.015,.013,.010,.007,.003],6,flat=.5).scale(s).move(*hd),lambda p,n,k:(mix('#b0505e','#5a1c2c',.5+nz(p,50)),.8),rigid='jaw',dens=.6)
    if T.parts: c.mesh('teeth_low',T.scale(s).move(*hd),tp_,rigid='jaw',dens=.7)
    if pouch:
        po=lambda p:(lambda a:smin(ell(a,(0,-.030*pouch,.040),(.020+.020*pouch,.050*pouch,.060)),ell(a,(0,-.075*pouch,.030),(.010+.014*pouch,.045*pouch,.034)),.02)*s+.0016*s*np.sin(a[:,1]*230))((p-hd)/s)
        c.part('pouch',po,hd+A([-.08,-.16*pouch,-.06])*s,hd+A([.08,.04,.13])*s,.0065*s,260,lambda p,n,k:(mix(c_scales(p,n,pc,mix(pc,dark,A([.6]))[0],.011,seed),'#f0c070',step(.2,.6,nz(p,26,seed))*.45) if not fade else fade(p,n,k,c_scales(p,n,pc,mix(pc,dark,A([.6]))[0],.011,seed)),.5),bones=['jaw','pouch','neck'],p=3,flesh=True,dens=1.2,bump=lambda p:b_scales(p,.009)*.7)
    S=Mesh(); bk=[(hd+A([0,.135,.03])*s,A([0,.8,.1])),(hd+A([0,.135,-.03])*s,A([0,.9,-.3])),(hd+A([0,.105,-.085])*s,A([0,.7,-.7]))]                                                         # crest along the skull, neck and spine
    def surf(p0,d):      # push out from inside until the skin is met
        d=unit(d); t=np.linspace(0,.30*z,60); v=sk(p0+d[None]*t[:,None]); i=int(np.argmax(v>0)); return p0+d*t[i]
    back=[]
    for b,fs in (('neck',(.15,.7)),('chest',(.1,.45,.8)),('spine',(.1,.55))):
        for f in fs[::-1]: q=c.at(b,f); ax=unit(c.t(b)-J(b)); dd=unit(A([0,0,-1])-ax*(-ax[2])); back.append((surf(q,dd),unit(dd+ax*.5)))
    tb=[(surf(tp[i]*(1-f)+tp[i+1]*f,unit(np.cross(tp[i+1]-tp[i],[1,0,0]))),unit(unit(np.cross(tp[i+1]-tp[i],[1,0,0]))+unit(tp[i+1]-tp[i])*.6)) for i in range(NT-1) for f in (.1,.6)]
    hb=[(surf(q-A([0,.03,0])*s,d),unit(d)) for q,d in bk]; rows=hb+back+tb; c.rows=rows
    size={'knobs':(.030,.013),'quills':(.13,.0075),'sail':(.10,.007),'broken':(.045,.013),'mane':(.075,.014)}[crest]
    for i,(q,d) in enumerate(rows):
        L=size[0]*z*(1 if i<len(hb)+len(back) else max(.25,1-.13*(i-len(hb)-len(back)))*(.6 if crest=='quills' else .8)); 
        if crest=='broken': L*=.35+r.random()
        if crest in('quills',) and i<len(hb)+3:
            for k_ in range(3): dd=unit(d+A([(k_-1)*.22,.1*r.random(),0])); S+=tube('x',[q-dd*.01,q+dd*L*.55,q+dd*L*(1+.4*r.random())+[0,-.02,-.02]],[size[1],size[1]*.7,.0008],4)
        else: S+=tube('x',[q-d*.012,q+d*L*.5,q+d*L+A([0,-.15,-.15])*L],[size[1]*z,size[1]*z*.65,.001],4)
    if crest=='sail':
        for (a,b),(e,f) in zip(rows[:len(hb)+len(back)],rows[1:len(hb)+len(back)]):
            L=size[0]*z*.92; v=[a-b*.01,e-f*.01,e+f*L,((a+b*L)+(e+f*L))/2-(b+f)*L*.13,a+b*L]
            for x_ in (-.0018,.0018): S.add('x',A(v)+[x_,0,0],[[0,1,2],[0,2,3],[0,3,4]] if x_<0 else [[2,1,0],[3,2,0],[4,3,0]],np.zeros((5,2)))
    hp0=A([q for q,_ in rows]); pcr=lambda p,n,k:(lambda h:(mix(crestc[1],crestc[0],h) if not fade else fade(p,n,k,mix(crestc[1],crestc[0],h)),.35))(step(.004,size[0]*z*.8,np.min([np.linalg.norm(p-q,axis=1) for q in hp0],0))); c.mesh('crest',S,pcr,flesh=False,dens=.8)
    c.sk,c.body_,c.hd,c.s_,c.z,c.tp,c.NT,c.tip,c.pt_=sk,B,hd,s,z,tp,NT,tip,pt; return c
def liz_done(c,st,rate=1.,amp=12,spear=True,two=None,hold=(-.33,-.04,.24),up=(-.10,1,.06),cuts=True):
    """standard clips, tail life, the shaft kept upright, cuts"""
    if cuts: c.std_cuts(); c.cut('tail','tail1',.15); c.cut('tail_tip','tail3',.1)
    biped_clips(c,**st)
    if spear:
        def f(P,t,u): w=wave(u); spear_at(P,A(hold)+[0,.012*w,0],A(up)+[.05*w,0,.05*wave(u,.25)],two)
        post(c,('idle','walk','hit_l','hit_r','stagger'),f); post(c,('run',),lambda P,t,u:spear_at(P,(-.27,-.18,.16+.03*wave(u)),(.10,.18+.05*wave(u*2),1.),.40)); post(c,('block',),lambda P,t,u:spear_at(P,K(u,(0,hold),(.25,(-.26,.0,.36))),K(u,(0,up),(.25,(.80,.60,.15))),.42))
def liz_tails(c,amp=12,rate=1.):
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            u=i/(k['n']-1); die=k['name'].startswith('die'); n=max(1,round(k['dur']*rate*.5)) if k['loop'] else k['dur']*rate*.6; a=amp*(1.3 if k['name'] in('walk','run') else 1)
            for j in range(min(4,c.NT)): P.rot(f'tail{j}',((-62 if k['name']=='die_back' else -100) if j==0 else 14 if k['name']=='die_back' else 4)*ease(u/.55) if die else 2.5*wave(u*n*2,-.1*j),a*(.6+.25*j)*wave(u*n,-.16*j)*(1-ease(u/.5) if die else 1),0)
def thrust(c,st,T=1.15,hit=.55,reach=.50,name='atk1',low=0.,along=.42,jaw=18,yell=True):
    """two-handed spear thrust with a step"""
    def f(P,t,u):
        stand(P,st); w=hit-.09; seq(P,t,[(0,FEET),(w,{'hips@':(0,-.07,-.09),'spine':(-6,-26,0),'head':(4,22,0),'jaw':(6,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.10)}),(hit,{'hips@':(0,-.13,.17),'spine':(15,22,0),'head':(-10,-14,0),'jaw':(jaw,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,18)},'snap'),(hit+.22,{'hips@':(0,-.12,.15),'spine':(15,22,0),'head':(-10,-14,0),'jaw':(jaw,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,18)}),(T,FEET)])
        spear_at(P,K(t,(0,(-.33,-.04,.24)),(w,(-.28,-.06,-.02)),(hit,(-.13,.02+low,reach),'snap'),(hit+.22,(-.13,.02+low,reach-.02)),(T,(-.33,-.04,.24))),K(t,(0,(-.10,1,.06)),(w*.6,(.10,.30,1)),(w,(.10,.05+low,1)),(hit,(.10,.0+low,1),'snap'),(hit+.22,(.10,.0+low,1)),(T,(-.10,1,.06))),along)
    clip(c,name,T,f,events={'hit':hit})
def sweep(c,st,T=1.3,hit=.62,name='atk2',along=-.32,high=.30):
    """a wide cut with the shaft from its right to its left"""
    def f(P,t,u):
        stand(P,st); w=hit-.13; e=hit+.10; seq(P,t,[(0,FEET),(w,{'hips@':(-.03,-.06,-.05),'spine':(-6,-46,4),'head':(0,38,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.08)}),(e,{'hips@':(.03,-.12,.12),'spine':(16,40,-4),'head':(-6,-26,0),'jaw':(20,0,0),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)},'lin'),(e+.2,{'hips@':(.03,-.12,.12),'spine':(18,46,-4),'head':(-6,-26,0),'jaw':(12,0,0),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)}),(T,FEET)])
        spear_at(P,K(t,(0,(-.33,-.04,.24)),(w,(-.34,.12,.02)),(hit,(-.12,.02,.40),'lin'),(e,(.10,-.04,.34),'lin'),(e+.2,(.12,-.05,.30)),(T,(-.33,-.04,.24))),K(t,(0,(-.10,1,.06)),(w,(-1,.62,-.35)),(hit,(-.15,high*.2,1),'lin'),(e,(1,-.12,.35),'lin'),(e+.2,(1,-.15,.1)),(T,(-.10,1,.06))),along)
    clip(c,name,T,f,events={'hit':hit})
def shaft_mesh(c,o,ax,a,b,r=.0135,wob=.006,seed=0,col_=('#7a5a34','#2e2010'),name='shaft'):
    """a crooked pole from a to b along the grip; it passes exactly through the fist"""
    x=unit(np.cross(ax,[.2,.3,.9])); y=np.cross(ax,x); t=np.linspace(a,b,9); g=np.random.default_rng(seed); k=np.clip(np.abs(t)/.35,0,1); pts=[o+ax*v+(x*g.uniform(-1,1)+y*g.uniform(-1,1))*wob*q for v,q in zip(t,k)]; c.mesh(name,tube('x',pts,[r*g.uniform(.9,1.1) for _ in t],6),lambda p,n,k:(mix(c_wood(p,n,col_[0],col_[1],ax,seed),'#1c140c',step(0,-.6,k.cav)*.5),.3),rigid='hand_r',dens=.8); return x,y,pts[-1]
def kilt(c,rx,rz,y1,y0,flare=.10,fn=None,paint=None,name='kilt',tris=620,split=0.,jag=.05,freq=38,folds=.004,ff=60,t=.007,z0=.0,bones=('hips','thigh_l','thigh_r'),res=.0095,dens=.9):
    """a hanging skirt from hip height y1 (above the hip joint) down to y0"""
    H_=c.h('hips'); z=c.z
    def f(p):
        q=(p-H_-[0,0,z0])/z; dn=np.clip((y1-q[:,1]),0,1); an=np.arctan2(q[:,0]/rx,q[:,2]/rz); r=np.sqrt((q[:,0]/rx)**2+(q[:,2]/rz)**2); d=np.abs((r-1)*min(rx,rz)-flare*dn-folds*np.sin(an*ff/6)*step(0,.1,dn))-t; d=np.maximum(d,q[:,1]-y1); d=np.maximum(d,y0+jag*noise3(np.stack([an*freq/6,an*0,an*0+3],1))-q[:,1])
        if split: d=np.maximum(d,split*(dn+.03)-np.abs(np.abs(q[:,0])-.0))
        return (d if fn is None else fn(d,q,an,dn))*z*.8
    c.part(name,f,H_+A([-rx*2.2,y0-.09,-rz*2.6])*z,H_+A([rx*2.2,y1+.03,rz*2.6])*z,res*z,tris,paint,bones=list(bones),flesh=False,p=2.5,dens=dens)
# ------------------------------------------------------------ the four in blue
def lizardman_blue_a():
    """Thumb-Drum: short, fat, keeps the beat that keeps the others walking"""
    def blue(p,n,k):
        c=k.c; z=k.z; ch=lambda x,y,zz:c.pt('chest',(x*z,y*z,zz*z)); m=hprint(p,n,ch(.075,.05,.12),(.35,.1,1),(0.2,1,0),.150*z,1); m=np.maximum(m,hprint(p,n,c.pt('spine',(-.07*z,.03*z,.2*z)),(-.35,.0,1),(-.3,1,0),.150*z,-1)); m=np.maximum(m,hprint(p,n,c.pt('chest',(-.09*z,.06*z,-.12*z)),(-.2,.3,-1),(0,1,0),.165*z,1)); m=np.maximum(m,hprint(p,n,c.at('thigh_l',.45)+[.03,0,.07],(.6,0,1),(0,1,0),.135*z,-1)); m=np.maximum(m,hprint(p,n,c.at('thigh_r',.55)+[-.03,0,.07],(-.6,0,1),(0,-1,0),.135*z,1)); m=np.maximum(m,hprint(p,n,c.at('uparm_r',.4)+[-.02,.02,.05],(-.8,.4,.6),(.2,1,0),.115*z,1))
        a=k.a; f=hprint(p,n,c.hd+A([0,.10,.07])*k.s,(0,1,.25),(0,.2,-1),.105*k.s,1)*k.inh; m=np.maximum(m,f); return np.maximum(m,step(.75,.95,np.abs(np.sin(p[:,2]*30/z)))*(p[:,2]<c.tp[2][2])*.9)          # a hand laid over the brow, rings on the tail
    c=lizard('lizardman_blue_a','Thumb-Drum',10,H=1.68,hunch=22,mz=.055,hw=1.16,hs=1.08,w=1.12,belly=.085,ribs=0,arm=1.12,leg=1.12,pouch=1.35,jowl=1.25,brow=1.3,base='#6f8a3c',dark='#2a3c1c',belc='#dccb92',band='#22331a',flank='#c8a040',pc='#d07a34',blue=blue,crest='knobs',crestc=('#c8b070','#4c5a2a'),weapon='beater spear and drum',note='Drummer. Hand prints of the whole tribe.',seed=1,handsl=.18,mass=105,taill=.86,tailr=1.2)
    z=c.z; o,ax,f=c.grip('r'); x,y,e=shaft_mesh(c,o,ax,-.86*z,.80*z,.016,.005,1); wd=unit(np.cross(ax,[0,0,1])); c.mesh('point',blade(o+ax*.76*z,ax,x,[(0,.006,.006,.7),(.05,.034,.038,1),(.12,.045,.041,1),(.21,.028,.024,.8),(.29,.001,.001,.1)],.015),FLINT,rigid='hand_r',crease=20)
    c.mesh('lash',binding(o,ax,.70*z,.80*z,.018,.0045),CORD,rigid='hand_r',dens=.7); c.mesh('beater',sphere('x',.052,9,7).move(0,-.052,0).map(lambda v:v*1.0+(o-ax*.86*z)),lambda p,n,k:(mix(c_leather(p,n,'#a8804c','#4a3018',2),'#2c5cc0',step(.1,.5,nz(p,20,3))*.7),.2),rigid='hand_r',dens=.8,bump=lambda p:.004*np.abs(np.sin(p@ax*160)))
    # the drum, slung over the right shoulder, resting on the left hip
    dc=c.h('hips')+A([.235,.10,.17])*z; da=unit([.18,.86,.42]); c.bone('drum','hips',dc+da*.13*z,dc-da*.10*z,.05,spring=(.7,.4,.3),skin=False); fr=lambda m:m.map(lambda v:(lambda X,Z:dc+v[:,0:1]*X+v[:,1:2]*da+v[:,2:3]*Z)(unit(np.cross(da,[0,0,1])),unit(np.cross(unit(np.cross(da,[0,0,1])),da))))
    pr=[(0,-.150),(.085,-.150),(.100,-.142),(.104,-.125),(.120,-.05),(.123,.02),(.112,.095),(.108,.110),(.098,.118),(0,.112)]; D=lambda p,n,k:(lambda h:(np.where((h>.100*z)[:,None],mix('#d8c49a','#6e4a2c',step(.02,.10,np.linalg.norm(p-dc-da*.115*z,axis=1)/z-.035*nz(p,30))),np.where((np.abs(h+.01)<.045*z)[:,None],mix(c_wood(p,n,'#7a4426','#2c140c',da,3),'#2f66d0',(np.sin(np.arctan2((p-dc)[:,0],(p-dc)[:,2])*9+h*60/z)>.3)*.85),c_wood(p,n,'#7a4426','#2c140c',da,3))),.35))((p-dc)@da)
    DM=fr(lathe('x',A(pr)*z,14)); lac=Mesh()
    for i in range(14): a0,a1=(i*2*np.pi/14,(i+.5)*2*np.pi/14); lac+=tube('x',A([(math.cos(a0)*.110,.100,math.sin(a0)*.110),(math.cos((a0+a1)/2)*.127,.0,math.sin((a0+a1)/2)*.127),(math.cos(a1)*.104,-.135,math.sin(a1)*.104)])*z,.0034,3)
    c.mesh('drum',DM,D,rigid='drum',crease=35); c.mesh('laces',fr(lac)+fr(ring((0,.102*z,0),(0,1,0),.112*z,.006,14))+fr(ring((0,-.136*z,0),(0,1,0),.107*z,.006,14)),CORD,rigid='drum',dens=.6)
    sh=c.h('uparm_r')+A([.045,.03,0]); nn=unit(np.cross(unit(dc-sh),[0,0,1])); hy=c.h('hips')[1]; c.part('strap',shell(c.body_,nn,(sh+dc)/2,.020*z,.006,.004,lambda p:np.maximum(np.maximum(np.abs(p[:,0])-.24*z,hy+.05*z-p[:,1]),p[:,1]-c.h('neck')[1]-.02)),(-.30,hy-.05,-.34),(.32,hy+.62*z,.40),.0085,420,lambda p,n,k:(c_leather(p,n,'#7a5030','#2a1810',2),.3),bones=['hips','spine','chest'],flesh=False,dens=.8)
    kilt(c,.165,.150,.035,-.24,.13,paint=lambda p,n,k:(mix(c_hair(p,n,'#a8985a','#4c4422',(0,1,0),160,2),'#3b6cc8',(step(.5,.9,np.sin(p[:,1]*70)))*.75),.1),jag=.07,freq=120,folds=.006,ff=130,z0=.02,tris=700)
    st=dict(pose={'head':(4,0,0),'spine':(-8,0,0)},arm_l=(38,34,62),arm_r=(20,20,40),breath=2.4,sway=7,rate=.4,stride=.56,step=1.2,waddle=10,bob=.03,swing=12,lean=4,runstep=.66,lidcut=.2)
    liz_done(c,st); thrust(c,st,1.15,.55,.42); sweep(c,st,1.35,.66)
    top0=dc+da*.115*z
    def tap(P,t,u): b=abs(wave(u))**3; P.ik('arm_l',P.point('hips',top0+da*(.035+.09*b)*z)+A([.0,0,-.14])*z,(.9,-.3,-.4),keep=False); P.rot('hand_l',-14+20*(1-b))
    post(c,('idle','walk'),tap)
    def drum(P,t,u):
        stand(P,st); b=(t/.5)%1; i=int(t/.5+1e-6); hitl=max(0,1-abs(b-.0)*5)+max(0,1-abs(b-1)*5); w=wave(t/1.); P.move('hips',.03*w,-.035-.03*abs(wave(t)),0); P.rot('spine',4,8*w,6*w); P.rot('head',-8+10*wave(t*2,.25),10*w,-12*w); P.rot('jaw',10+8*max(0,w)); P.rot('pouch',0,0,0); P.foot('leg_l',0,.07*max(0,wave(t,.0)),0,-12*max(0,wave(t,.0))); P.foot('leg_r',0,.07*max(0,wave(t,.5)),0,-12*max(0,wave(t,.5)))
        top=P.point('hips',dc+da*.115*z); spear_at(P,(-.33,-.03+.10*max(0,wave(t,.25)),.24),(-.10,1,.06)); P.ik('arm_l',top+da*(.045+.15*(1-hitl))+A([-.02+.05*(i%2),0,-.15])*z,(.9,-.3,-.4),keep=False); P.rot('hand_l',-20+30*hitl)
    clip(c,'sig_drum',4.,drum,True,events={f'drum{i}':i*.5 for i in range(8)}); liz_tails(c,14,1.); return c
def hang(P,b):
    """a chain or a pouch keeps pointing down as it was built"""
    P.R.pop(b,None); P.R[b]=P.world(P.c.B(b)['p'])[0].T
def chop(c,st,T=1.4,hit=.68,name='atk1',along=-.30,two=True):
    """both hands over the head, then down"""
    def f(P,t,u):
        stand(P,st); w=hit-.13; seq(P,t,[(0,FEET),(w,{'hips@':(0,.0,-.06),'spine':(-20,-10,0),'head':(10,6,0),'jaw':(10,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.06)}),(hit,{'hips@':(0,-.13,.13),'spine':(30,8,0),'head':(-20,0,0),'jaw':(26,0,0),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.06,16)},'lin'),(hit+.3,{'hips@':(0,-.14,.12),'spine':(34,8,0),'head':(-22,0,0),'jaw':(8,0,0),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.06,16)}),(T,FEET)])
        spear_at(P,K(t,(0,(-.33,-.04,.24)),(w,(-.12,.46,.10)),(hit,(-.08,.0,.44),'lin'),(hit+.3,(-.08,-.10,.40)),(T,(-.33,-.04,.24))),K(t,(0,(-.10,1,.06)),(w,(.0,.75,-.7)),(hit-.05,(0,.9,.8),'lin'),(hit,(0,.0,1),'lin'),(hit+.3,(0,-.35,1)),(T,(-.10,1,.06))),along)
    clip(c,name,T,f,events={'hit':hit})
def lizardman_blue_b():
    """Brother Fume: tall, thin, breathes from the skull of his own teacher all day"""
    def blue(p,n,k):
        c=k.c; z=k.z; m=spiral(p,n,c.pt('spine',(0,.05*z,.1*z)),(0,.0,1),(0,1,0),.125*z,.040*z); m=np.maximum(m,spiral(p,n,c.pt('chest',(.115*z,.10*z,.1*z)),(.5,.1,1),(0,1,0),.070*z,.030*z,sgn=-1)); m=np.maximum(m,spiral(p,n,c.pt('chest',(-.115*z,.10*z,.1*z)),(-.5,.1,1),(0,1,0),.070*z,.030*z)); m=np.maximum(m,spiral(p,n,c.pt('chest',(0,.05*z,-.1*z)),(0,.1,-1),(0,1,0),.15*z,.045*z))
        for sd,q in (('l',1),('r',-1)): m=np.maximum(m,spiral(p,n,c.at('thigh_'+sd,.45),(q*.8,0,.6),(0,1,0),.085*z,.034*z,sgn=q)); m=np.maximum(m,spiral(p,n,c.at('uparm_'+sd,.35),(q,.4,.2),(0,1,0),.06*z,.026*z,sgn=q)); u=(p-c.h('forearm_'+sd))@unit(c.t('forearm_'+sd)-c.h('forearm_'+sd)); m=np.maximum(m,step(.4,.7,np.sin(u*105/z))*(u>.05*z)*(u<.20*z)*(q*p[:,0]>.2*z))
        a=k.a; m=np.maximum(m,k.inh*spiral(np.stack([np.abs(a[:,0]),a[:,1],a[:,2]],1),np.stack([np.abs(n[:,0]),n[:,1],n[:,2]],1),(.05,.040,-.022),(1,.1,0),(0,1,0),.045,.020)); m=np.maximum(m,k.inh*(np.abs(a[:,0])<.008)*(n[:,1]>.2)*(a[:,2]>.0)); t=p[:,2]<c.tp[1][2]; return np.maximum(m,t*step(.5,.8,np.sin(p[:,2]*46/z+p[:,1]*30/z)))
    c=lizard('lizardman_blue_b','Brother Fume',10,H=2.0,hunch=16,neckf=26,mz=.115,hw=.90,hs=1.0,w=.80,ribs=.9,arm=.80,leg=.82,musc=.2,neck=1.0,pouch=.55,jowl=.8,brow=.7,lidcut=.75,base='#b07c40',dark='#4c2c18',belc='#dcccA4',band='#54281a',flank='#c8a04a',pc='#8a4a68',lip='#5c4a40',eyes=('#e86a30','#e86a30'),blue=blue,crest='sail',crestc=('#b8402c','#5a2418'),weapon='bone trident, censer',note='Carries the smoke. The skull in the chain was his teacher.',seed=2,handsl=.95,mass=70,tailr=.85,scale=.0135)
    z=c.z; hd=c.hd; o,ax,f=c.grip('r'); x,y,e=shaft_mesh(c,o,ax,-.98*z,.70*z,.0125,.010,5,('#8a7a5c','#3a2c1c')); T=Mesh(); b0=o+ax*.68*z
    for q,L in ((-1,.26),(0,.36),(1,.26)): T+=tube('x',spline([b0-ax*.05+x*q*.010,b0+ax*.05*z+x*q*.062*z,b0+ax*L*.62*z+x*q*.072*z,b0+ax*L*z+x*q*.052*z],6),[.013,.0125,.011,.009,.006,.0008],5)
    for q in (-1,0,1): T+=tube('x',[b0+ax*(.24+.09*(q==0))*z*.8+x*q*.066*z,b0+ax*(.17+.09*(q==0))*z*.8+x*(q*.066+(.03 if q>=0 else -.03))*z],[.006,.0006],4)
    c.mesh('trident',T,BONE,rigid='hand_r',dens=.9); c.mesh('lash',binding(o,ax,.60*z,.72*z,.020,.007),CORD,rigid='hand_r',dens=.6)
    F=Mesh(); 
    for i in range(3): r0=o+ax*(.60-.02*i)*z; dn=unit(-ax+x*(.35*(i-1))+y*.2); F+=blade(r0+x*.012*(i-1),dn,x+y*.3*(i-1),[(0,.002,.002,1),(.05,.013,.013,.6),(.13,.016,.016,.4),(.19,.001,.001,.1)],.004)
    c.mesh('feathers',F,lambda p,n,k:(mix('#2c5cc0','#e0d8c0',step(.0,.3,np.sin((p@ax)*140))*.8),.1),rigid='hand_r',dens=.8)
    # censer: chain from the left fist, a lizard skull with embers in it
    g=c.grip('l')[0]; L=.40*z; c.bone('cens0','hand_l',g,g-[0,L*.5,0],.03,spring=(.12,.05,1.),skin=False); c.bone('cens1','cens0',g-[0,L*.5,0],g-[0,L+.16*z,0],.05,spring=(.10,.05,1.),skin=False)
    c.mesh('chain0',links([g-[0,v,0] for v in np.linspace(-.03,L*.5,7)],.0036,.010),STEEL,rigid='cens0',dens=.6); k0=g-[0,L+.075*z,0]; M=links([g-[0,v,0] for v in np.linspace(L*.5,L*.78,4)],.0036,.010)
    for a in (0,2.1,4.2): q=k0+A([math.sin(a)*.045,.035,math.cos(a)*.05])*z; M+=links([g-[0,L*.78,0],(g-[0,L*.78,0]+q)/2,q],.003,.008)
    c.mesh('chain1',M,STEEL,rigid='cens1',dens=.6)
    def sk_(p):
        a=(p-k0)/z; q=sym(a); d=smin(ell(a,(0,.0,-.02),(.052,.045,.062)),chain(q,[(.016,-.004,.03),(.010,-.012,.115)],[.030,.017]),.02); d=smin(d,chain(q,[(.030,.036,.045),(.046,.034,.01),(.046,.012,-.05)],[.007,.010,.009]),.008); d=smax(d,-ell(q,(.044,.010,.018),(.024,.021,.022)),.004); d=smax(d,-ell(q,(.050,-.006,-.035),(.018,.018,.018)),.004); d=smax(d,-ell(q,(.013,-.002,.112),(.007,.007,.010)),.003); d=smax(d,-ell(a,(0,.005,-.005),(.036,.030,.055)),.003); j=chain(q,[(.040,-.022,-.045),(.030,-.044,.02),(.008,-.040,.098)],[.010,.010,.008]); return np.minimum(d,j)*z
    c.part('censer',sk_,k0-A([.08,.08,.11])*z,k0+A([.08,.07,.16])*z,.0055*z,620,lambda p,n,k:(lambda i:(mix(mix(c_bone(p,n,3),'#1c1410',step(.0,.5,nz(p,22)+.9*step(.0,.05*z,p[:,1]-k0[1]))*.75),'#ff7a20',i),.25,i*.95))(step(-.1,-.5,k.cav)*.6+step(.050*z,.030*z,np.linalg.norm((p-k0)*[1,1.1,.8],axis=1))),rigid='cens1',flesh=False,dens=1.3)
    kilt(c,.135,.120,.030,-.36,.05,paint=lambda p,n,k:(mix(c_cloth(p,n,'#3a4c7c','#1c2238',5,dirt='#5a4630',worn='#8c94a8'),'#c8a04a',step(.7,.9,np.sin((p[:,1]+.02*nz(p,9))*120))*.7),.08),fn=lambda d,q,an,dn:np.maximum(d,.10*np.abs(np.sin(an*4))**.0*(dn>.05)*(.035-np.abs(np.sin(an*3.5))*.12)),jag=.09,freq=60,folds=.004,tris=620)
    N=Mesh(); nb=c.at('neck',.25); nx=unit(c.t('neck')-c.h('neck'))      # a collar of little beaks and one feather
    for i in range(13): a=2*np.pi*i/13; X=A([1,0,0]); Y=unit(np.cross(nx,X)); q=nb+(X*math.cos(a)+Y*math.sin(a))*.088*z; dd=unit((X*math.cos(a)+Y*math.sin(a))*.8-nx*.8); N+=tube('x',[q,q+dd*.030*z,q+dd*.075*z-nx*.01],[.011,.009,.0008],4)
    c.mesh('collar',N+ring(nb,nx,.086*z,.008*z,12,k=4),lambda p,n,k:(mix(c_bone(p,n,5),'#2c5cc0',step(.25,.6,nz(p,30,3))*.6),.3),rigid='neck',dens=.8)
    st=dict(pose={'head':(8,0,0),'neck':(4,0,0)},arm_l=(48,16,42),arm_r=(20,20,40),breath=1.6,sway=8,look=2.2,stride=.74,step=1.55,waddle=6,bob=.02,swing=6,lean=2,runstep=.72)
    liz_done(c,st); thrust(c,st,1.3,.62,.50,along=-.34)
    def lash(P,t,u):      # atk2: swings the burning skull like a flail
        stand(P,st); a=K(t,(0,(0,0,0)),(.55,(-12,40,-10)),(.75,(18,-46,6),'snap'),(1.,(18,-46,6)),(1.5,(0,0,0))); P.rot('spine',*a); P.rot('head',-a[0]*.5,-a[1]*.6,0); q=K(t,(0,(48,0,0)),(.55,(120,60,0)),(.75,(80,-30,0),'snap'),(1.,(60,-40,0)),(1.5,(48,0,0))); P.rot('uparm_l',-(q[0]-48),0,q[1]); P.rot('jaw',20*ease(t/.6)*(1-ease((t-.9)/.4))); P.foot('leg_l',0,0,.22*ease((t-.4)/.3)*(1-ease((t-1.05)/.4))); P.foot('leg_r'); spear_at(P,(-.36,-.04,.16),(-.25,1,-.1)); hang(P,'cens0'); w=K(t,(0,(0,0,0)),(.55,(40,0,70)),(.68,(-60,0,20),'lin'),(.80,(-85,0,-60),'lin'),(1.5,(0,0,0))); P.rot('cens0',*w); P.rot('cens1',*(w*.35))
    clip(c,'atk2',1.5,lash,events={'hit':.72})
    def smoke(P,t,u):     # lifts the skull to his nostrils and drinks the smoke, then the shiver comes
        stand(P,st); k=ease(t/.9)*(1-ease((t-2.9)/.7)); q=ease((t-1.7)/.5)*(1-ease((t-2.9)/.6)); P.rot('spine',8*k-22*q,0,3*wave(t*7)*q); P.rot('head',14*k*(1-q)-42*q,-10*k*(1-q),5*wave(t*6)*q); P.rot('jaw',26*q+3*k); P.foot('leg_l'); P.foot('leg_r'); wield(P,P.world('head')[1]*(1-0)+A([.03,.32-.05*q,.34+.05*q])*z*1. if k>.98 else (P.point('hand_l',c.grip('l')[0])*(1-k)+(P.world('head')[1]+A([.03,.32-.05*q,.34+.05*q])*z)*k),(0,.6,-1),'l'); spear_at(P,(-.36,-.04,.20),(-.12,1,.06)); hang(P,'cens0')
    clip(c,'sig_censer',3.6,smoke,events={'inhale':.9,'voice':1.8})
    def sw(P,t,u): hang(P,'cens0'); P.rot('cens0',14*wave(u,.1),0,12*wave(u,.35)); P.rot('cens1',8*wave(u,0),0,6*wave(u,.2))
    post(c,('idle','walk','run','hit_l','hit_r','stagger','block','atk1','die_fwd','die_back'),sw); liz_tails(c,10,.7); return c
def lizardman_blue_c():
    """Half-Sky: the one who goes ahead. The left half of him is already on the other side"""
    def blue(p,n,k):
        c=k.c; z=k.z; a=k.a; tri=lambda x:np.abs((x%1)-.5)*2; ed=np.where(k.inh,a[:,0]-.013*(tri(a[:,2]*16+a[:,1]*8)-.5),p[:,0]/z-.045*(tri(p[:,1]/z*8.5)-.5)); m=(ed>0)*np.where(k.inh,1.,step(.52,.62,p[:,1]/z+.10*nz(p,14,3)+.06*np.sin(p[:,0]*90))); y=p[:,1]/z*17; dot=np.hypot((ed-.048)*17,(y%1)-.5)<.26; m=m*(1-dot*~k.inh); m=m*(1-(np.hypot((ed-.022)*34,((a[:,2]*30)%1)-.5)<.27)*k.inh)
        st_=k.inh*(a[:,0]<-.02)*(np.abs(((a[:,2]+.35*a[:,1])*26)%1-.5)<.20)*(a[:,2]>-.03)*(a[:,2]<.10); u=(p-c.h('forearm_r'))@unit(c.t('forearm_r')-c.h('forearm_r')); return np.maximum(np.maximum(m,st_),(p[:,0]<-.2*z)*(np.abs(u/z-.06)<.012)+(p[:,0]<-.2*z)*(np.abs(u/z-.10)<.012)+(p[:,0]<-.2*z)*(np.abs(u/z-.14)<.012))
    scar=lambda p,n:np.zeros(len(p))
    c=lizard('lizardman_blue_c','Half-Sky',10,H=1.84,hunch=26,neckf=30,mz=.085,hw=1.0,w=1.0,ribs=.35,arm=1.12,leg=1.05,musc=1.,neck=1.35,pouch=.75,jowl=1.05,brow=1.5,lidcut=.55,base='#46523a',dark='#141a14',belc='#d8b444',band='#10140f',flank='#8a4a2a',pc='#d8a020',lip='#c0a050',eyes=('#f4f0d8','#f0c020'),blue=blue,crest='quills',crestc=('#e8e4d4','#2a5cc4'),stub=True,weapon='harpoon',note='The scout. Lost the tail to a League trap and wears the cloth of the men who set it.',seed=3,handsl=.5,claw=.034,mass=90,ps=.42)
    z=c.z; o,ax,f=c.grip('r'); x,y,e=shaft_mesh(c,o,ax,-.90*z,.62*z,.0145,.004,7,('#4c3826','#1c120c')); b=[(0,.010,.010,1),(.10,.010,.010,1)]
    for i in range(3): t=.13+.085*i; b+=[(t,.012,.012,.9),(t+.002,.046-.008*i,.012,.5),(t+.055,.011,.012,.9),(t+.057,.011,.044-.008*i,.5),(t+.080,.011,.011,.9)]
    b=[(t,l,r_,k) for t,l,r_,k in b]+[(.44,.022,.022,.7),(.54,.0008,.0008,.1)]; c.mesh('harpoon',blade(o+ax*.56*z,ax,x,b,.011),lambda p,n,k:(c_metal(p,n,'#8c8a84','#7a3a1c',.6,2),.5),rigid='hand_r',crease=25)
    c.mesh('lash',binding(o,ax,.52*z,.64*z,.019,.008)+binding(o,ax,.16*z,.28*z,.020,.009),lambda p,n,k:(mix(c_cloth(p,n,'#9a8458','#3c2e1a',4),'#2c5cc0',step(.1,.4,nz(p,24,2))*.6),.1),rigid='hand_r',dens=.7)
    q0=o+ax*.52*z; c.bone('rope','hand_r',q0,q0-ax*.26*z,.03,spring=(.12,.12,1.),skin=False); c.mesh('rope',tube('x',spline([q0+x*.012,q0-ax*.12*z+x*.06*z,q0-ax*.22*z+x*.03*z,q0-ax*.15*z-x*.03*z,q0-ax*.30*z-x*.02*z],10),.0065,4),CORD,bones=['hand_r','rope'],p=3,dens=.6)
    # League cloth round the hips, a stag's antler still to be seen on it
    def cl(p,n,k):
        q=(p-c.h('hips'))/z; u,v=np.abs(q[:,0]),q[:,1]+.17; an=np.minimum(np.abs(np.hypot(u-.030,v-.02)-.042)+(v<-.01)*.1,np.minimum(np.abs(v-.035-.6*(u-.05))+(np.abs(u-.065)>.022)*.1,np.hypot(u*1.3,v+.035)-.022)); r=c_cloth(p,n,'#c8c0a8','#7c725c',6,dirt='#5a4028',worn='#e0dcd0'); r=mix(r,'#7a2420',step(.009,.004,an)*(q[:,2]>0)*.85); r=mix(r,'#5a1410',step(.12,.4,nz(p,9,8))*.75); return mix(r,'#2c5cc0',step(.012,.0,np.abs(q[:,1]+.045))*.9),.08
    kilt(c,.158,.140,.035,-.30,.06,paint=cl,fn=lambda d,q,an,dn:np.maximum(d,(dn>.09)*(.030-np.abs(np.abs(q[:,0])-.115))),jag=.08,freq=50,folds=.004,ff=50,tris=560)
    be=c.h('hips')+A([0,.035*z,0]); c.part('belt',shell(c.body_,(0,1,.1),be,.019*z,.007,.010,lambda p:np.abs(p[:,0])-.22*z),be-A([.24,.07,.26])*z,be+A([.24,.07,.26])*z,.0085*z,260,lambda p,n,k:(c_leather(p,n,'#5c3a22','#1c100a',3),.35),rigid='hips',flesh=False,dens=.8)
    # half a crocodile's jaw as a shoulder guard
    S=c.h('uparm_l'); u=unit(c.t('uparm_l')-S); X=unit(A([0,1.,0])-u*u[1]); Y=np.cross(u,X)
    c.part('guard',lambda p:(lambda a:np.maximum(np.maximum(np.abs(np.sqrt((a[:,0]/1.)**2+(a[:,1]/1.08)**2+((a[:,2]-.02*z)/1.35)**2)-.083*z)-.006,-.012*z-a[:,0]),a[:,2]-.095*z-.012*np.sin(np.arctan2(a[:,1],a[:,0])*9)))(np.stack([(p-S)@X,(p-S)@Y,(p-S)@u],1)),S-.17*z,S+.17*z,.008*z,360,lambda p,n,k:(mix(c_leather(p,n,'#7a4a2c','#2a160c',5),'#c8b070',step(.35,.6,nz(p,30,2))*.4),.35),rigid='uparm_l',flesh=False)
    G=Mesh()
    for i in range(9): a=-1.35+2.7*i/8; dr=X*math.cos(a)+Y*math.sin(a); q=S+u*.060*z+dr*.082*z; G+=tube('x',[q,q+dr*.016*z+u*.012*z,q+(dr*.045+u*(.045 if i%2 else .030))*z],[.0115*z,.010*z,.0008],4)
    c.mesh('fangs',G,BONE,rigid='uparm_l',dens=.8); N=Mesh(); nb=c.at('neck',.12); nx=unit(c.t('neck')-c.h('neck'))
    for i in range(11): a=math.pi*2*i/11; Xn=A([1,0,0]); Yn=unit(np.cross(nx,Xn)); w_=Xn*math.cos(a)+Yn*math.sin(a); q=nb+w_*.112*z; N+=tube('x',[q,q-nx*.05*z+w_*.012],[.010,.0008],4)
    c.mesh('necklace',N+ring(nb,nx,.110*z,.007*z,14,k=4),lambda p,n,k:(c_bone(p,n,5),.35),bones=['neck','chest'],dens=.7)
    st=dict(pose={'head':(4,0,0),'hips@':(0,-.05,0),'spine':(6,0,0)},arm_l=(14,28,46),arm_r=(20,20,40),breath=1.4,sway=5,twitch=.8,look=3,stride=.80,step=.98,waddle=4,bob=.02,swing=20,lean=9,runlean=22,runstep=.52)
    liz_done(c,st); thrust(c,st,.95,.44,.56,along=.36,jaw=30)
    def leap(P,t,u):
        j=lambda a,b:math.sin(math.pi*lin((t-a)/(b-a))) if a<t<b else 0; stand(P,st); h=.30*j(.40,.80); fz=.0; k=ease((t-.40)/.30)*(1-ease((t-1.05)/.35)); seq(P,t,[(0,FEET),(.38,{'hips@':(0,-.20,-.04),'spine':(24,-16,0),'head':(-16,10,0),'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.62,{'hips@':(0,.16,.16),'spine':(-20,-8,0),'head':(12,0,0),'jaw':(30,0,0),'leg_l>':(0,.34,.20,20),'leg_r>':(0,.24,-.14,40)}),(.80,{'hips@':(0,-.20,.24),'spine':(36,10,0),'head':(-24,0,0),'jaw':(34,0,0),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.16,24)},'lin'),(1.05,{'hips@':(0,-.22,.22),'spine':(38,10,0),'head':(-24,0,0),'jaw':(10,0,0),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.16,24)}),(1.5,FEET)]); spear_at(P,K(t,(0,(-.33,-.04,.24)),(.38,(-.30,.05,.05)),(.62,(-.20,.44,.14)),(.80,(-.08,.02,.46),'lin'),(1.05,(-.08,.0,.44)),(1.5,(-.33,-.04,.24))),K(t,(0,(-.10,1,.06)),(.38,(-.2,.5,1)),(.62,(0,.35,1)),(.80,(.05,-.45,1),'lin'),(1.05,(.05,-.5,1)),(1.5,(-.10,1,.06))),.34)
    clip(c,'atk2',1.5,leap,events={'hit':.78})
    def trance(P,t,u):   # one leg, arms wide, the blue half pulls him over; he snaps back with a scream
        stand(P,st); k=ease(t/.7)*(1-ease((t-3.)/.5)); y=wave(t*5)*k*step(1.6,2.4,t); P.move('hips',-.08*k,.02*k,0); P.rot('hips',0,0,6*k); P.rot('spine',-16*k,0,-10*k+7*wave(t*.7)*k+3*y); P.rot('head',-26*k,14*k*wave(t*.5),12*k+9*y); P.rot('jaw',30*step(1.5,1.9,t)*k); P.rot('uparm_l',-26*k,0,62*k+5*y); P.rot('forearm_l',18*k); P.rot('hand_l',-20*k,0,10*y); P.foot('leg_r'); P.foot('leg_l',-.06*k,.36*k,.10*k,34*k); spear_at(P,K(k,(0,(-.33,-.04,.24)),(1,(-.44,.22,.10))),K(k,(0,(-.10,1,.06)),(1,(-.55,.80,.0))))
    clip(c,'sig_trance',3.6,trance,events={'voice':1.7}); liz_tails(c,16,1.2); return c
def lizardman_blue_d():
    """Old Nine-Verses: remembers the war, or says so. Every verse is written on him"""
    def blue(p,n,k):
        c=k.c; z=k.z; a=k.a; an=np.arctan2(p[:,0],p[:,2]-c.h('chest')[2])*.17*z; arm=np.abs(p[:,0])>.235*z; u=np.zeros(len(p)); v=np.zeros(len(p))
        for sd in 'lr':
            for b in ('uparm_','forearm_'): o,Q=c.frame(b+sd); q=to_local(p,o,Q); i=arm&(np.linalg.norm(q[:,[0,2]],axis=1)<.09*z)&(q[:,1]>-.03)&(q[:,1]<.29*z)&(np.sign(p[:,0])==(1 if sd=='l' else -1)); u=np.where(i,q[:,1],u); v=np.where(i,np.arctan2(q[:,0],q[:,2])*.045*z,v)
        m=np.where(arm,script(u,v,.052*z,.046*z,3),script(an,p[:,1],.076*z,.066*z,1)); m=np.where(k.inh,script(a[:,2]*k.s,np.arctan2(a[:,1]-.06,np.abs(a[:,0]))*.055,.032,.030,5)*(np.abs(a[:,1]-.036)>.022)*(np.linalg.norm(np.stack([np.abs(a[:,0])-.05,a[:,1]-.094,a[:,2]-.052],1),axis=1)>.036),m); return m*step(.42,.50,p[:,1]/z+.03*nz(p,12))*.95
    c=lizard('lizardman_blue_d','Old Nine-Verses',10,H=1.70,hunch=44,neckf=8,mz=.085,hw=.98,hs=1.12,w=.88,belly=.035,ribs=.9,arm=.80,leg=.80,musc=.05,neck=1.0,pouch=1.9,jowl=1.15,brow=1.35,lidcut=.40,sag=1.,base='#a09a7c',dark='#4c4a40',belc='#c8b898',band='#5e5a4c',flank='#a8846c',pc='#b88478',lip='#7c7068',eyes=('#b8c4c0','#e8b030'),blue=blue,crest='broken',crestc=('#b8b49c','#5a5a4c'),teeth=.38,weapon='shark-tooth staff',note='Very old, one eye white. Sings the names of the dead lizard kings; some verses are made up.',seed=4,handsl=.95,mass=60,tailr=.85,scale=.018)
    z=c.z; hd=c.hd; o,ax,f=c.grip('r'); x,y,e=shaft_mesh(c,o,ax,-.80*z,.62*z,.016,.012,9,('#8a7658','#3a2a1a')); b0=o+ax*.50*z; W=.040*z; c.mesh('paddle',blade(b0,ax,x,[(0,.014,.014,1),(.06*z,W*.8,W*.8,1),(.12*z,W,W,.9),(.40*z,W*1.15,W*1.15,.9),(.46*z,W*.7,W*.7,.8),(.48*z,.004,.004,.5)],.020),lambda p,n,k:(mix(c_wood(p,n,'#6a4a30','#24140c',ax,2),'#3468c8',script((p-b0)@ax,(p-b0)@x,.04*z,.036*z,7)*.9),.4),rigid='hand_r',crease=30); T=Mesh(); g=np.random.default_rng(4)
    for q in (-1,1):
        for i in range(7):
            if g.random()<.82: r0=b0+ax*(.10+.052*i)*z+x*q*W*.95; T+=blade(r0,x*q+ax*.25,ax,[(0,.021*z,.021*z,1),(.020*z,.012*z,.014*z,.8),(.044*z,.0008,.0008,.1)],.005)
    c.mesh('teeth',T,lambda p,n,k:(mix('#e4dcc4','#8a7a5c',step(-.1,.4,nz(p,40))),.6),rigid='hand_r',dens=.9,crease=30); c.mesh('lash',binding(o,ax,.42*z,.52*z,.022,.008),CORD,rigid='hand_r',dens=.6)
    q0=o+ax*.44*z+x*.02; c.bone('charm','hand_r',q0,q0-[0,.22*z,0],.03,spring=(.12,.08,1.),skin=False); M=Mesh()
    for i in range(4): a=i*1.6; d=A([math.sin(a)*.022,0,math.cos(a)*.022]); L=(.10,.15,.08,.18)[i]*z; M+=tube('x',[q0,q0+d-[0,L,0]],.0025,3); M+=(blade(q0+d-[0,L,0],(0,-1,0),(1,0,.3*i),[(0,.003,.003,1),(.04,.014,.014,.6),(.10,.001,.001,.2)],.004) if i%2 else sphere('x',.018,6,5).move(*(q0+d-[0,L+.03,0])))
    c.mesh('charms',M,lambda p,n,k:(mix(mix('#d8ceb0','#8a3424',step(.0,.3,nz(p,18,3))),'#2c5cc0',step(.2,.45,nz(p,14,9))),.3),bones=['charm'],rigid='charm',dens=.8)
    # a mantle of dead leaves sewn on a hide
    ch,hp=c.h('chest'),c.h('hips'); nk=c.h('neck'); mass=lambda p:smin(smin(ell(p,(ch+nk)/2+[0,.0,.0],A([.215,.15,.155])*z),ell(p,(ch+hp)/2+[0,0,-.02],A([.20,.26,.17])*z),.08),cap(p,hp-[0,0,.02],hp-A([0,.38,.10])*z,.165*z,.205*z),.08); tail=lambda p:chain(p,c.tp,A([.115,.095,.08,.06,.05,.04])*z,.03)
    def cloak(p):
        an=np.arctan2(p[:,0],-(p[:,2]-hp[2])); q=p/z; d=np.abs(mass(p)-.012-.007*np.sin(an*13)*step(1.05,.6,q[:,1]))-.0085; d=np.maximum(d,(p[:,2]-hp[2])/z-.055-.35*np.maximum(0,q[:,1]-ch[1]/z)-.03*np.sin(q[:,1]*31)); d=np.maximum(d,(.50+.11*noise3(np.stack([an*5,an*0,an*0],1)))-q[:,1]); d=np.maximum(d,(p-nk)@unit(nk-ch)-.015*z); return smax(d,-tail(p),.01)*.85
    LV=lambda p:leaves(np.arctan2(p[:,0],-(p[:,2]-hp[2]))*.21*z,p[:,1],.062*z,.075*z,3)
    def lf(p,n,k): i,sh_,rb=LV(p); q=mix(mix('#8a6a34','#55602e',step(.35,.5,i)),mix('#9c4c24','#5a3c24',step(.88,.92,i)),step(.66,.7,i)); q=mix(q,'#c0a468',np.clip(rb,0,1)*.45); q=q*(.32+.78*sh_)[:,None]*(1+.3*nz(p,45))[:,None]; return mix(q,'#2a1c10',(n@unit([0,0,-1])<-.2)*.75),.12
    c.part('cloak',cloak,(-.36*z,.36*z,hp[2]-.46*z),(.36*z,nk[1]+.10*z,hp[2]+.42*z),.0105*z,900,lf,bones=['hips','spine','chest','thigh_l','thigh_r'],flesh=False,p=2.5,bump=lambda p:LV(p)[1]*.006)
    kilt(c,.135,.125,.025,-.34,.05,paint=lambda p,n,k:(mix(c_leather(p,n,'#6c5238','#241810',6),'#b0a488',step(.1,.5,nz(p,12,8))*.4),.15),fn=lambda d,q,an,dn:np.maximum(d,(dn>.05)*(np.abs(q[:,0])-.080+.05*dn)),jag=.05,freq=50,folds=.003,tris=300)
    B=Mesh()      # whiskers of dry skin and a bone through the nose
    for m in (-1,1):
        for i in range(3): q=hd+A([m*(.030-.004*i),-.018,.02+.035*i])*c.s_; B+=tube('x',[q,q+A([m*.014,-.03,.004]),q+A([m*.012,-.062-.02*(i==1),.018])],[.006,.0045,.0006],4)
    c.mesh('whiskers',B,lambda p,n,k:(mix('#a8a088','#5a5648',.5+nz(p,40)),.3),rigid='jaw',dens=.7); nq=hd+A([0,.062,c.tip-.004])*c.s_; c.mesh('nosebone',tube('x',[nq+[-.052,.004,-.006],nq+[-.02,0,.0],nq+[.02,0,.0],nq+[.056,.006,-.004]],[.0075,.0048,.0048,.0085],5),BONE,rigid='head',dens=.7)
    st=dict(pose={'head':(-2,0,0),'hips@':(0,-.03,0)},arm_l=(30,14,60),arm_r=(30,14,60),breath=2.2,breaths=3,sway=4,look=1.6,stride=.36,step=1.5,waddle=8,bob=.02,swing=5,lean=4,limp=.6,runstep=.85,runlean=8)
    liz_done(c,st,hold=(-.16,-.06,.36),up=(-.02,1,.10),two=-.22); chop(c,st,1.55,.74); thrust(c,st,1.3,.62,.40,'atk2',low=-.12,along=.30)
    def chant(P,t,u):
        stand(P,st); k=ease(t/.6)*(1-ease((t-3.4)/.6)); b=abs(wave(t*1.25)); r=wave(t*8)*k; P.move('hips',.02*wave(t*.6),.03*k-.03*b*k,0); P.rot('spine',-20*k,6*wave(t*.6)*k,5*wave(t*.6)*k); P.rot('chest',-10*k); P.rot('head',-16*k+4*b,10*wave(t*.6),0); P.rot('jaw',(8+22*abs(wave(t*2.5)))*k); P.foot('leg_l'); P.foot('leg_r',0,.08*max(0,wave(t*1.25))*k,0,-10*max(0,wave(t*1.25))*k); spear_at(P,K(k,(0,(-.16,-.06,.36)),(1,(-.30,.34+.03*b,.26))),(-.08+.02*r,1,.05+.02*r)); g=P.world('chest')[1]; P.ik('arm_l',g*0+P.world('chest')[1]+(A([.20,-.10,.30])*(1-k)+A([.34,.16+.03*r,.34])*k)*z,(.7,-.7,-.3),keep=False); P.rot('hand_l',-20*k,0,0)
    clip(c,'sig_chant',4.,chant,events={'voice':.5}); liz_tails(c,7,.6); post(c,[k['name'] for k in c.clips],lambda P,t,u:hang(P,'charm')); return c
def fresco(p,n,k,rgb,plaster='#c6c49a',seed=0,amt=.55):
    """faded like an old wall painting: chalky colour, a net of cracks, places where it has fallen off"""
    l=rgb.mean(1)[:,None]; c=mix(rgb*.72+l*.28,plaster,A([.20])); f1,f2,_=worley(p*15+.5*np.stack([noise3(p*22+o) for o in (0,7,13)],1)); c=mix(c,'#3a3a28',step(.035,.0,f2-f1)*.75); lost=step(amt,amt+.05,nz(p,7,seed+4)+.35*nz(p,30,seed)); ed=step(amt-.06,amt,nz(p,7,seed+4)+.35*nz(p,30,seed))*(1-lost); c=mix(c,mix(plaster,'#8e9068',.5+nz(p,60)),lost*.88); return mix(c,'#4a4a30',ed*.6)
def lizard_figment():
    """a lizard king as the painter remembered him: too big, bent under the ceiling, bitten by spears, foaming"""
    z=2.5/1.85
    def wounds(p,n): c=W['c']; m=np.zeros(len(p)); 
    W={}
    def blood(p,n):
        m=np.zeros(len(p))
        for q,d,L in W.get('cuts',()): a=np.clip((p-q)@d,-L,L); r=np.linalg.norm(p-q-a[:,None]*d,axis=1); m=np.maximum(m,step(.026,.010,r*(1+.4*nz(p,40)))); below=(p[:,1]<q[1])&(np.abs((p-q)@unit(np.cross(d,[0,0,1]) if abs(d[2])<.9 else [1,0,0]))<9); dr=np.hypot(p[:,0]-q[0],p[:,2]-q[2]); m=np.maximum(m,below*step(L*1.1,L*.3,dr)*step(.1,.5,noise3(p*[34,2.4,34]))*step(.55,.1,q[1]-p[:,1])*.85)
        return m
    c=lizard('lizard_figment','The Rabid King',15,H=2.42,hunch=52,neckf=14,mz=.105,hw=1.22,hs=1.12,w=1.12,belly=.02,ribs=.65,arm=1.22,leg=1.08,musc=1.,neck=1.55,pouch=1.25,jowl=1.35,brow=1.8,lidcut=.35,base='#7e8c44',dark='#34401e',belc='#d8cc90',band='#3c4420',flank='#b08a3c',pc='#c06a3c',lip='#8c7a50',eyes=('#f4ff9c','#f4ff9c'),blood=blood,crest='mane',crestc=('#d8cc8c','#5c6434'),teeth=.95,area='a38',weapon='claws and teeth',note='A figment: the enemy as a frightened painter saw him.',seed=6,handsl=.45,claw=.062,mass=260,fade=lambda p,n,k,c_:fresco(p,n,k,c_),fx={'kind':'ghost','color':[.74,.86,.46],'a':.58},gore='ecto',mouthopen=.011,glow=.75,ps=.24,elbow=24,ra=1.25,scale=.019,tris=(2900,1400))
    z=c.z; hd=c.hd; F=c.pt; S=lambda q,d:(lambda t:q+unit(d)*t[int(np.argmax(c.sk(q+unit(d)[None]*t[:,None])>0))])(np.linspace(0,.35*z,80)); ch=lambda x,y:S(c.pt('chest',(x*z,y*z,0)),c.frame('chest')[1]@A([x*1.5,0,1.])); fr_=lambda p,n,k,v:(fresco(p,n,k,v),.1)
    W['cuts']=[(ch(.07,.06),unit([.6,.9,.1]),.10*z),(ch(-.02,.02),unit([.6,.9,.1]),.11*z),(S(c.at('thigh_r',.4),(-.7,0,.7)),unit([.2,1,0]),.07*z),(S(c.at('uparm_l',.55),(1,.3,.4)),unit([.5,-.6,.4]),.06*z),(S(c.at('spine',.4),(-.9,0,.4)),unit([.3,.5,.6]),.07*z)]
    # what the League left in him: a broken spear with its pennant, two arrows
    M=Mesh(); a0=S(c.pt('chest',(-.10*z,.17*z,-.04*z)),(-.45,.9,-.5)); d=unit([-.50,.80,-.55]); M+=tube('x',[a0-d*.06,a0+d*.25*z,a0+d*.46*z],[.019,.018,.017],6)
    for i in range(3): M+=tube('x',[a0+d*.45*z,a0+d*(.50+.02*i)*z+A([.012*(i-1),0,.012*(i%2)])],[.009,.001],3)
    for q,dd in ((S(c.pt('spine',(.09*z,.10*z,0)),(.6,.3,-1)),(.45,.45,-1)),(S(c.at('uparm_r',.35),(-1,.5,0)),(-.9,.5,.3))): dd=unit(dd); M+=tube('x',[q-dd*.04,q+dd*.30*z],.0075,4); M+=blade(q+dd*.20*z,dd,(0,1,0),[(0,.002,.002,1),(.03,.026,.026,.5),(.10,.028,.028,.5),(.12,.012,.012,.5)],.003)
    c.mesh('shafts',M,lambda p,n,k:fr_(p,n,k,mix(c_wood(p,n,'#8a6a40','#3a2614',d),'#d8d0b8',step(.25,.5,nz(p,22,3))*.4)),bones=['chest','spine','uparm_r'],dens=.7)
    q0=a0+d*.30*z; c.bone('pennant','chest',q0,q0+A([0,-.26,-.10])*z,.04,spring=(.18,.10,.8),skin=False); P_=Mesh(); X=unit(d); Y=A([0,-1,-.35]); rows=[[q0+X*(.075*(1-.35*j/5)*u)*z+Y*(.062*j)*z+A([.020*math.sin(j*1.5+u),0,0])*z for u in (-1,0,1)] for j in range(6)]; V=A(rows).reshape(-1,3); Fc=[[i*3+j,i*3+j+1,i*3+j+4] for i in range(5) for j in range(2)]+[[i*3+j,i*3+j+4,i*3+j+3] for i in range(5) for j in range(2)]; Fc=[t for t in Fc if t!=[13,14,14]]; P_.add('x',V,Fc,np.zeros((18,2))); P_.add('x',V+[.004,0,0],[t[::-1] for t in Fc],np.zeros((18,2)))
    def pen(p,n,k): u=((p-q0)@X)/z; v=((p-q0)@unit(Y))/z; r=c_cloth(p,n,'#d8d4c4','#8c8878',3,dirt='#6a4a30'); an=np.minimum(np.abs(np.hypot(np.abs(u)-.022,v-.09)-.030)+(v>.10)*.05,np.hypot(u*1.4,v-.15)-.020); r=mix(r,'#8a2a20',step(.009,.004,an)*.9); return fr_(p,n,k,mix(r,'#6a1410',step(.15,.4,nz(p,12,5))*.7))
    c.mesh('pennant',P_,pen,bones=['chest','pennant'],p=3,dens=1.2,crease=70)
    # foam: froth along the lips and hanging strings
    g=np.random.default_rng(6); B=[]; ym=.030
    for m in (-1,1):
        for i in range(9): t=i/8; B.append((hd+A([m*(.046-.030*t)*1.2,ym-.012+.010*g.random(),.03+(c.tip-.035)*t])*c.s_,(.008+.008*g.random())*c.s_*1.3))
    dn=[(hd+A([m*.034*1.2,.012,z_])*c.s_,L*c.s_) for m,z_,L in ((-1,.10,.09),(1,.07,.13),(1,.15,.07),(-1,.17,.11))]
    def foam(p):
        d_=np.min([np.linalg.norm(p-q,axis=1)-r for q,r in B],0)
        for q,L in dn: d_=smin(d_,chain(p,[q,q-A([0,L*.6,0]),q-A([0,L,0])],[.009*z,.0045*z,.0085*z]),.012)
        return d_-.0025*(1-worley(p*85)[0])
    c.part('foam',foam,hd+A([-.09,-.15,-.0])*c.s_,hd+A([.09,.05,c.tip+.03])*c.s_,.0062*c.s_,520,lambda p,n,k:(mix(mix('#f4f4e0','#a8b088',step(0,-.5,k.cav)),'#c86a50',step(.2,.5,nz(p,24,2))*.45),.85,.12),rigid='jaw',flesh=False,dens=.9)
    kilt(c,.185,.165,.030,-.26,.05,paint=lambda p,n,k:fr_(p,n,k,mix(c_leather(p,n,'#8a5c34','#3a2010',6),'#d8b04c',step(.85,.95,np.sin(p[:,0]*70))*step(.6,.9,np.sin(p[:,1]*60)))),fn=lambda d_,q,an,dn:np.maximum(d_,(dn>.07)*(.025-.06*np.abs(np.sin(an*4)))),jag=.09,freq=60,folds=.004,ff=70,tris=560)
    R0=Mesh()
    for sd,b in (('l',.72),('r',.80)): R0+=lathe('x',[(.052*z,-.035*z),(.060*z,-.03*z),(.056*z,0),(.060*z,.03*z),(.050*z,.035*z)],10,cap=False).map(lambda v,Q=c.frame('forearm_'+sd)[1],q=c.at('forearm_'+sd,b):q+v@Q.T)
    c.mesh('rings',R0,lambda p,n,k:fr_(p,n,k,mix('#c89c3c','#5a4018',.3+.7*nz(p,40))),bones=['forearm_l','forearm_r'],dens=.8)
    st=dict(pose={'hips@':(0,-.10,0),'head':(4,0,0)},arm=(30,22,34),breath=4.,breaths=4,sway=4,twitch=1.,look=2.5,stride=1.0,step=1.25,waddle=7,bob=.03,swing=22,lean=6,runlean=16,runstep=.62,limp=.35); liz_done(c,st,spear=False)
    def slam(P,t,u): stand(P,st); seq(P,t,[(0,FEET),(.55,{'hips@':(0,.06,-.12),'spine':(-28,0,0),'head':(10,0,0),'jaw':(24,0,0),'uparm_l':(-120,0,14),'uparm_r':(-120,0,-14),'forearm_l':(-40,0,0),'forearm_r':(-40,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.12)}),(.72,{'hips@':(0,-.28,.30),'spine':(38,0,0),'head':(-34,0,0),'jaw':(30,0,0),'uparm_l':(-26,0,-16),'uparm_r':(-26,0,16),'forearm_l':(6,0,0),'forearm_r':(6,0,0),'hand_l':(20,0,0),'hand_r':(20,0,0),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.12,18)},'lin'),(1.05,{'hips@':(0,-.30,.28),'spine':(42,0,0),'head':(-34,0,0),'jaw':(10,0,0),'uparm_l':(-20,0,-18),'uparm_r':(-20,0,18),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.12,18)}),(1.6,FEET)])
    clip(c,'atk1',1.6,slam,events={'hit':.70})
    def bite(P,t,u): stand(P,st); seq(P,t,[(0,FEET),(.45,{'hips@':(0,-.10,-.20),'spine':(-10,-10,0),'neck':(-20,0,0),'head':(8,0,10),'jaw':(20,0,0),'uparm_l':(20,0,20),'uparm_r':(20,0,-20),'leg_l>':(0,0,0),'leg_r>':(0,0,-.1)}),(.60,{'hips@':(0,-.18,.38),'spine':(22,6,0),'neck':(22,0,0),'head':(-34,0,-8),'jaw':(44,0,0),'uparm_l':(30,0,30),'uparm_r':(30,0,-30),'leg_l>':(0,0,.48),'leg_r>':(0,0,-.1,20)},'lin'),(.70,{'hips@':(0,-.18,.40),'spine':(26,6,0),'neck':(24,0,0),'head':(-30,0,-20),'jaw':(-4,0,0),'uparm_l':(30,0,30),'uparm_r':(30,0,-30),'leg_l>':(0,0,.48),'leg_r>':(0,0,-.1,20)},'lin'),(.85,{'hips@':(0,-.18,.36),'spine':(24,-14,0),'neck':(20,-14,0),'head':(-26,-20,24),'jaw':(-4,0,0),'leg_l>':(0,0,.48),'leg_r>':(0,0,-.1,20)}),(1.0,{'hips@':(0,-.18,.32),'spine':(20,14,0),'neck':(16,14,0),'head':(-22,20,-24),'jaw':(0,0,0),'leg_l>':(0,0,.48),'leg_r>':(0,0,-.1,20)}),(1.5,FEET)])
    clip(c,'atk2',1.5,bite,events={'hit':.62})
    def rabid(P,t,u):   # shakes the froth off, claws at the spear in his own back, screams
        stand(P,st); k=ease(t/.4)*(1-ease((t-2.6)/.6)); q=ease((t-1.3)/.4)*(1-ease((t-2.5)/.5)); w=wave(t*4.5)*k*(1-q); P.rot('spine',10*k*(1-q)-32*q,8*w,0); P.rot('neck',0,14*w,10*w); P.rot('head',-20*q+8*k*(1-q),30*w,22*w); P.rot('jaw',14*k+30*q); P.rot('uparm_r',-40*k*(1-q)-10*q,0,-30*k-50*q); P.rot('uparm_l',-120*k*(1-q)-10*q,0,-30*k*(1-q)+80*q); P.rot('forearm_l',-90*k*(1-q)); P.move('hips',0,-.10*k*(1-q)+.05*q,0); P.foot('leg_l'); P.foot('leg_r',-.05*q,0,-.10*q)
    clip(c,'sig_rabid',3.2,rabid,events={'voice':1.6}); liz_tails(c,18,1.4); return c
ALL=[lizardman_blue_a,lizardman_blue_b,lizardman_blue_c,lizardman_blue_d,lizard_figment]
