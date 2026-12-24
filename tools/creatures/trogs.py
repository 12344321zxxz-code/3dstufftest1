"""Troglodytes of areas 16-17 and the pink ones who look for Old Gregg."""
from creatures.anim import *
def trog_body(c,w=1.,belly=.0,ribs=0.,arm=1.,leg=1.,hump=0.,nk=.085,foot=1.05):
    """long-armed river ape-fish: slab chest, short bowed legs, webbed claws"""
    J=c.h; B=c.frame
    def f(p):
        q=sym(p); oc,Rc=B('chest'); oh,Rh=B('hips'); a=to_local(q,oc,Rc); b=to_local(q,oh,Rh); os_,Rs=B('spine'); m=to_local(q,os_,Rs)
        d=ell(a,(0,.07,-.005),(.205*w,.17,.135*w)); d=smin(d,ell(a,(.085*w,.085,.075*w),(.092*w,.075,.055)),.03); d=smin(d,ell(m,(0,.06,.03+.5*belly),(.165*w+.25*belly,.16+.3*belly,.115*w+.62*belly)),.05); d=smin(d,ell(b,(0,.02,.0),(.150*w,.105,.115*w)),.05)
        d=smin(d,ell(a,(0,.17,-.075),(.16*w,.10+hump,.09+hump)),.05); d=smin(d,cap(q,J('neck')-A([0,.03,0]),c.t('neck')+A([0,.02,.02]),min(.095*w,nk*1.3),nk),.05)              # neck is a slab
        sh,el,wr=J('uparm_l'),J('forearm_l'),J('hand_l'); u=el-sh; v=wr-el
        d=smin(d,ell(q,sh+A([.0,.012,0]),A([.088,.080,.078])*arm),.04); d=smin(d,chain(q,[sh,sh+u*.45+[0,.012,.0],el],A([.066,.066,.044])*arm,.02),.03); d=smin(d,chain(q,[el,el+v*.32,wr],A([.047,.058,.031])*arm,.02),.02)
        hi,kn,an=J('thigh_l'),J('shin_l'),J('foot_l'); g=kn-hi; s=an-kn; d=smin(d,chain(q,[hi+[.01,0,0],hi+g*.4+[.012,0,.012],kn],A([.098,.092,.058])*leg,.02),.04); d=smin(d,chain(q,[kn,kn+s*.35-[0,0,.022],an],A([.058,.062,.036])*leg,.02),.02)
        if ribs: r=a[:,1]*95-a[:,0]*22; d=d+ribs*.0075*(np.sin(r)*.5)*step(.03,.08,a[:,0])*step(.19,.12,np.abs(a[:,1]))
        x=q[:,0]; d=d-.012*np.exp(-(x/.016)**2)*step(.0,.05,-a[:,2])*(.55+.45*np.sin(a[:,1]*105))                                                                                    # knobs of the spine
        return d
    def full(p):
        d=trog_mem(p,f); 
        for sd,m in (('l',1),('r',-1)):
            if c.hands: d=smin(d,c.hands[sd](p),.02)
            d=smin(d,foot_sdf(p,J('foot_'+sd),(c.t('foot_'+sd)-J('foot_'+sd))[[0,2]],'claw',foot*leg,.045),.02)
        return d
    return full
def trog_mem(p,f): return f(p)
def slime(p,n,c,base,dark,belly,seed=0,scale=.017):
    """wet hide: scales on the back, smooth pale belly, algae in the folds, drips"""
    fr=step(-.1,.55,n[:,2])*step(.35,.8,p[:,1]); k=c_scales(p,n,base,dark,scale,seed,alt=mix(base,dark,A([.45]))[0]); s=c_skin(p,n,belly,mix(belly,dark,A([.55]))[0],seed=seed,vein=mix(belly,'#3c5a5a',A([.6]))[0]); r=mix(k,s,fr*.92); r=mix(r,'#3f4a1c',step(.05,.5,nz(p,8,seed+4)-c.cav*.5-.1)*.55); dr=step(.35,.75,noise3(p*[46,3.2,46]+seed)); return r*(1-.25*dr)[:,None],.45+.4*dr
def old_gregg():
    c=Creature('old_gregg','Old Gregg','trogs','a16',12,note='The bully. One eye. A landing hook on a chain.',weapon='hook and chain',mass=130)
    c.biped(H=1.98,head=.20,neck=.10,torso=.72,sh=.270,hip=.130,arm=(.40,.36,.22),hunch=40,neckf=30,stance=9,toeout=24,ankle=.095,armdown=50,elbow=22,r=1.25,ra=1.35,rl=1.1)
    hd=c.h('head'); c.face(eye=(.082,.135,.105),jaw=((0,.045,-.02),(0,-.045,.17)),mouth=(0,.030,.165),soft=.010)
    for i,(z,y,L) in enumerate(((.03,.205,.13),(-.045,.19,.15),(-.115,.13,.13))): c.bone(f'crest{i}','head',hd+[0,y,z],hd+[0,y+L*.8,z-L*.6],.03,spring=(.55,.3,.3),skin=False)
    for sd,m in (('l',1),('r',-1)): c.bone('barb_'+sd,'jaw',hd+[m*.075,-.035,.150],hd+[m*.115,-.19,.165],.012,spring=(.12,.12,1.),skin=False)
    # head: a catfish toad. Wide lipless mouth with an underbite
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.085,.0),(.140,.112,.150)); d=smin(d,ell(a,(0,.070,.105),(.125,.066,.090)),.04); d=smin(d,ell(q,(.082,.140,.088),(.052,.047,.050)),.02)
            j=smin(ell(a,(0,-.012,.075),(.136,.052,.128)),ell(q,(.085,.015,-.01),(.055,.06,.075)),.03); d=smin(d,j,.012)
            mo=chain(q,[(0,.026,.215),(.075,.030,.185),(.132,.040,.105)],[.016,.015,.010]); mo=np.minimum(mo,ell(a,(0,.022,.10),(.102,.017,.105))); d=smax(d,-mo,.010)
            d=smin(d,chain(q,[(0,.005,.206),(.072,.010,.178),(.124,.022,.105)],[.014,.014,.010],.01),.008); d=smin(d,chain(q,[(0,.053,.200),(.070,.056,.174),(.118,.060,.105)],[.013,.012,.009],.01),.008)      # lips
            d=smax(d,-sd_sphere(q,(.024,.098,.190),.0085),.006)                                                                                                             # nostrils
            e=A([.082,.135,.112]); L=a[:,0]>0; d=np.where(L,smax(d,-sd_sphere(a,e,.036),.008),smax(d,-ell(a,e*[-1,1,1]+[0,0,.022],(.030,.010,.026)),.010))
            lid=np.linalg.norm(a-e,axis=1); d=np.where(L,smin(d,smax(np.abs(lid-.039)-.0045,-(a[:,1]-e[1]-.010-.25*(a[:,0]-e[0])),.004),.006),d)                                 # heavy lid over the good eye
            for k,(x0,s_) in enumerate(((-.105,.0),(-.080,.012),(-.058,.0))): d=smax(d,-cap(a,(x0,.205+s_,.085),(x0+.018,.060-s_,.175),.0055),.006)                              # three old claw scars over the dead one
            for i in range(3): d=smin(d,chain(q,[(.118,.085-.030*i,-.035+.012*i),(.150,.070-.034*i,-.058)],[.013,.004]),.012)                                                        # gill flaps
            wt=worley(a*34)[0]; return d-.004*np.clip(.55-wt,0,1)*step(.02,.09,a[:,1])
        return local(p,hd+[0,.06,.03],.36,fn)
    c.hands={sd:(lambda p,sd=sd,m=m:hand_sdf(p,c.h('hand_'+sd),c.t('hand_'+sd)-c.h('hand_'+sd),(-m*.75,-.4,.5),m,1.55,curl=.75 if sd=='r' else .35,r=1.25,claw=.042,web=True,fingers=3,long=1.1)) for sd,m in (('l',1),('r',-1))}
    body=trog_body(c,w=1.36,belly=.12,arm=1.45,leg=1.34,hump=.06); sk=lambda p:smin(body(p),head(p),.035)
    def pt(p,n,k):
        rgb,g=slime(p,n,k,'#5c6b3c','#232c1a','#a39c72',1); a=p-hd; i=np.linalg.norm(a-[0,.06,.03],axis=1)<.34; inm=i&(np.abs(a[:,1]-.024)<.026)&(np.hypot(a[:,0]/.112,(a[:,2]-.09)/.115)<1); rgb=np.where(inm[:,None],mix('#6a2a2c','#2a0c10',.5+nz(p,30)),rgb)
        lip=i&(np.abs(a[:,1]-.03)<.035)&(a[:,2]>.10)&~inm; rgb=mix(rgb,'#8a6a5c',lip*.5); rgb=mix(rgb,'#b07a6a',step(.030,.0,np.min([np.abs(a[:,0]+x) for x in (.096,.070,.049)],0)*3)*(i&(a[:,1]>.05)&(a[:,1]<.21)&(a[:,2]>.08))*.7); return rgb,g
    c.part('body',sk,(-1.05,0,-.45),(1.05,2.02,.75),.0105,3600,pt,focus=[(hd+[0,.06,.1],.20,9),(c.h('hand_l')+[.06,-.1,.05],.13,3),(c.h('hand_r')+[-.06,-.1,.05],.13,3)],dens=1.,bump=lambda p:b_scales(p,.017)*1.0)
    c.eye('l',.034,iris='#c8a020',white='#c8b878',pupil='goat',psize=.30,isize=.72,glow=.10,look=(.25,.05,1),pos=hd+[.082,.135,.112])
    # teeth: needle rows, two tusks
    T=Mesh(); r=np.random.default_rng(3)
    for i in range(11): u=(i-5)/5; x=.108*u; z=.198-.092*u*u-.012; T+=tube('x',[(x,.012,z),(x*1.01,.034+.008*r.random(),z+.003),(x*1.0,.052+.016*r.random(),z-.004)],[.0065,.0048,.0008],5)
    for m in (-1,1): T+=tube('x',[(m*.082,.006,.150),(m*.094,.045,.168),(m*.090,.088,.170)],[.0125,.010,.0015],6)
    c.mesh('teeth_low',T.move(*hd),lambda p,n,k:(mix('#c9b67c','#5a4420',step(.05,-.0,p[:,1]-hd[1]-.0)+.3*nz(p,60)),.6),rigid='jaw')
    T=Mesh()
    for i in range(12): u=(i-5.5)/5.5; x=.104*u; z=.194-.088*u*u-.010; T+=tube('x',[(x,.060,z),(x,.040,z+.002),(x,.024-.010*r.random(),z-.002)],[.006,.0045,.0008],5)
    c.mesh('teeth_up',T.move(*hd),lambda p,n,k:(mix('#c9b67c','#5a4420',.3+.5*nz(p,60)),.6),rigid='head')
    # torn crest: spines + ragged web
    V=Mesh(); S=[(hd+[0,.17,.085],hd+[0,.215,.095])]+[(c.h(f'crest{i}'),c.t(f'crest{i}')) for i in range(3)]+[(hd+[0,.06,-.15],hd+[0,.09,-.235])]
    for i,(a,b) in enumerate(S): V+=tube('x',[a-(b-a)*.2,(a+b)/2+[.004*(-1)**i,0,0],b],[.0095,.0065,.0015],5)
    for i in range(4):
        (a,b),(e,f)=S[i],S[i+1]; g=(b+f)/2*.55+(a+e)/2*.45
        for x in (-.0015,.0015):
            q=[A(v)+[x,0,0] for v in (a,e,f*.92+e*.08,g,b*.92+a*.08)]; T_=[[0,1,2],[0,2,3],[0,3,4]]; V.add('x',q,T_ if x>0 else [t[::-1] for t in T_],np.zeros((5,2)))
    c.mesh('crest',V,lambda p,n,k:(mix('#7a4a30','#2e3a22',step(.0,.14,p[:,1]-hd[1]-.16)+.5*nz(p,40)),.6),bones=['head','crest0','crest1','crest2'],p=4)
    for sd in 'lr': a,b=c.h('barb_'+sd),c.t('barb_'+sd); c.mesh('barb_'+sd,tube('x',spline([a-[0,0,.02],a+(b-a)*.4+[.01*(1 if sd=='l' else -1),0,.02],b],6),[.010,.0095,.008,.0065,.005,.002],5),lambda p,n,k:(mix('#6a6a42','#8a5a48',.5+nz(p,30)),.6),bones=['jaw','barb_'+sd],p=3)
    # a fish hook through the lip, a leather strap, the landing hook with its chain round the forearm
    met=lambda p,n,k:(c_metal(p,n,'#6d6a62','#6e3a18',.55,2),.4)
    c.mesh('liphook',tube('x',[hd+v for v in ([-.055,.075,.196],[-.058,.050,.214],[-.056,.018,.208],[-.050,.004,.192],[-.043,.014,.182])],[.0035,.0035,.0035,.003,.0008],5),met,rigid='head')
    o,R=c.frame('hand_r'); f=unit(c.t('hand_r')-c.h('hand_r')); pm=A([.75,-.4,.5]); pm=unit(pm-f*(pm@f)); g=c.h('hand_r')+f*.150+pm*.046; ax=unit(np.cross(f,pm)); ax=ax if ax[2]>0 else -ax; q=lambda a,b:g+ax*a+f*b
    c.mesh('hook_wood',tube('x',[q(-.13,0),q(-.05,0),q(.10,0)],[.018,.0205,.019],8),lambda p,n,k:(c_wood(p,n,'#6a4c2c','#2c1c10',ax),.25),rigid='hand_r')
    c.mesh('hook',tube('x',[q(*v) for v in spline([(.09,0),(.17,.0),(.26,.03),(.335,.105),(.325,.205),(.245,.235),(.190,.185)],15)],np.interp(np.linspace(0,1,15),[0,.8,1],[.0135,.0105,.0015]),7),met,rigid='hand_r')
    M=Mesh(); a,b=c.h('forearm_r'),c.h('hand_r'); d=unit(b-a); x=unit(np.cross(d,[0,1,0])); y=np.cross(d,x); L=np.linalg.norm(b-a); N=26; pts=[]
    for i in range(N+1): u=i/N; ang=u*2*np.pi*3.4; rad=(.082-.030*u)*1.06; pts.append(a+d*L*(.30+.62*u)+(x*math.cos(ang)+y*math.sin(ang))*rad)
    pts=A(pts)
    for i in range(N): m=(pts[i]+pts[i+1])/2; dr=unit(pts[i+1]-pts[i]); o2=unit(m-(a+d*((m-a)@d))); s=np.cross(dr,o2) if i%2 else o2; h=np.linalg.norm(pts[i+1]-pts[i])*.72; w=.015; M+=tube('x',[m-dr*h,m-dr*h*.4+s*w,m+dr*h*.4+s*w,m+dr*h,m+dr*h*.4-s*w,m-dr*h*.4-s*w,m-dr*h],(.0056),3,cap=False)
    c.mesh('chain',M,met,rigid='forearm_r',dens=.7)
    def loin(p):
        q=c.loc(p,'hips'); r=np.sqrt((q[:,0]/.200)**2+((q[:,2]-.022)/.175)**2); belt=np.maximum(np.abs(r-1)*.17-.014,np.abs(q[:,1]-.035+.05*q[:,2]+.010*np.sin(q[:,0]*18))-.030)
        fl=np.maximum(np.abs(r-1.02-.10*(.04-q[:,1]))*.17-.007+.004*np.sin(q[:,0]*70),np.maximum(q[:,1]-.03,-(q[:,1]+.27+.05*noise3(np.stack([q[:,0]*38,q[:,0]*0,np.sign(q[:,2])*3],1))))); fl=np.maximum(fl,np.abs(q[:,0])-.105+.10*(q[:,1]+.1)); return smin(belt,fl,.01)
    c.part('loin',loin,(-.30,.52,-.32),(.30,1.05,.40),.0085,620,lambda p,n,k:(mix(c_leather(p,n,'#5a4028','#1e140c',3),'#7c7454',step(.1,.5,nz(p,30,8))*.35),.3),bones=['hips','thigh_l','thigh_r'],flesh=False,p=2.5,dens=.8)
    c.std_cuts(waist=True,hands=True)
    st=dict(pose={'hips@':(0,-.10,-.03),'head':(-24,0,0),'neck':(-12,0,0)},arm=(14,20,30),breath=2.2,sway=4,twitch=.25,stride=.62,step=1.25,waddle=9,bob=.045,swing=20,lean=8,runlean=16,runstep=.70,limp=.25); biped_clips(c,**st)
    base=lambda P,t: (stand(P,st),)
    def atk(P,t,u): stand(P,st); seq(P,t,[(0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.45,{'hips@':(-.03,-.06,-.06),'spine':(-12,-34,6),'head':(0,24,0),'uparm_r':(-150,0,-28),'forearm_r':(-52,0,0),'jaw':(26,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.10)}),(.62,{'hips@':(.03,-.12,.16),'spine':(30,30,-4),'head':(-16,-20,0),'uparm_r':(-34,0,22),'forearm_r':(-8,0,0),'jaw':(34,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,14)},'snap'),(.85,{'hips@':(.03,-.12,.14),'spine':(32,34,-4),'head':(-16,-20,0),'uparm_r':(-22,0,26),'forearm_r':(-6,0,0),'jaw':(10,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,14)}),(1.25,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)})])
    clip(c,'atk1',1.25,atk,events={'hit':.58})
    def drag(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-1.5)/.5)); s=wave(t*3.2); P.move('hips',0,-.10*k,-.05*k); P.rot('spine',-14*k,14*s*k,0); P.rot('head',-26*k,8*s*k,10*s*k); P.rot('jaw',(30+8*wave(t*7))*k); P.rot('uparm_l',-60*k,0,64*k+6*s); P.rot('uparm_r',-60*k,0,-64*k+6*s); P.rot('forearm_l',-60*k); P.rot('forearm_r',-60*k); P.foot('leg_l',.04*k); P.foot('leg_r',-.04*k)
    clip(c,'sig_bellow',2.,drag,events={'voice':.35}); return c
# ============================================================= helpers for his neighbours
def onto(f,P,off=0.):
    """slide points along the gradient of an sdf until they lie off metres above its skin: straps, strings, belts"""
    P=A(P,float).reshape(-1,3).copy()
    for _ in range(9): d=f(P); g=np.stack([(f(P+A(e)*1e-3)-d)/1e-3 for e in np.eye(3)],1); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; P-=g*np.clip(d-off,-.05,.05)[:,None]*.85
    return P
def trunk(c,w=1.,belly=0.,leg=1.):
    """only the torso of trog_body, to fit clothes on"""
    B=c.frame
    def f(p):
        a,b,m=to_local(p,*B('chest')),to_local(p,*B('hips')),to_local(p,*B('spine')); d=ell(a,(0,.07,-.005),(.205*w,.17,.135*w)); d=smin(d,ell(sym(a),(.085*w,.085,.075*w),(.092*w,.075,.055)),.03)
        d=smin(d,ell(m,(0,.06,.03+.5*belly),(.165*w+.25*belly,.16+.3*belly,.115*w+.62*belly)),.05); d=smin(d,ell(b,(0,.02,.0),(.150*w,.105,.115*w)),.05); return smin(d,ell(a,(0,.17,-.075),(.16*w,.10,.09)),.05)
    return f
def skirt(p,z0,top,bot,rx,rz,flare=.3,folds=9,amp=.08,t=.006,rag=.05,seed=0,x0=0.,gap=None):
    """hanging cloth ring with pleats and a torn hem. gap=(angle,halfwidth) leaves it open there (0 = front)"""
    y=p[:,1]; x=p[:,0]-x0; z=p[:,2]-z0; u=np.clip((top-y)/(top-bot),0,1.2); g=np.arctan2(x,z); N=noise3(np.stack([np.sin(g)*2.2,np.cos(g)*2.2,g*0+seed],1)); k=1+flare*u+amp*u*np.sin(g*folds+seed+2.5*N); d=np.abs(np.hypot(x/rx,z/rz)-k)*min(rx,rz)-t
    hem=bot+rag*noise3(np.stack([np.sin(g)*6,np.cos(g)*6,g*0+seed+7],1)); d=smax(d,np.maximum(y-top,hem-y),.004)
    if gap is not None: d=np.maximum(d,(gap[1]+.25*u*0-np.abs((g-gap[0]+np.pi)%(2*np.pi)-np.pi))*rx)
    return d
def vein(p,f,w=.06,seed=0): return step(w,0.,np.abs(fbm(p*f+.5*np.stack([noise3(p*f*.7+o+seed) for o in (3,17,41)],1)+seed*5.3,3)))
def axrot(ax,deg): x,y,z=unit(ax); a=math.radians(deg); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def finger_pts(c,sd,s,curl,long=1.,spread=.13,n=4):
    """joints of every finger of c.hand(sd,...) in creature space, and the bending axis"""
    m=1 if sd=='l' else -1; W=c.h('hand_'+sd); f=c.t('hand_'+sd)-W; R=c_frame(f,A([-m*.8,-.35,.45])); cu=np.broadcast_to(curl,(n,)).astype(float); out=[]
    for i in range(n):
        u=(n-1)/2-i; w=.0205*4/max(n,3.4); sp=u*spread; P=[A([u*w,.082-.004*abs(u-.3),0])]; L=long*[.092,.102,.095,.075,.06][min(i+(1 if n==3 else 0),4)]; a=0.
        for j,l in enumerate((.45,.31,.24)): a+=cu[i]*[.9,1.35,1.0][j]; P.append(P[-1]+l*L*A([math.sin(sp)*math.cos(a),math.cos(sp)*math.cos(a),math.sin(a)]))
        out.append(A([W+R@(q*[-m,1,1]*s) for q in P]))
    return out,R[:,0]
def c_frame(f,n): y=unit(f); n=A(n,float); z=unit(n-y*(n@y)); return np.stack([np.cross(y,z),y,z],1)
def hand_(c,sd,**k):
    """c.hand with a free scale s"""
    m=1 if sd=='l' else -1; W=c.h('hand_'+sd); f=c.t('hand_'+sd)-W; return lambda p:hand_sdf(p,W,f,(-m*.8,-.35,.45),m,**k)
def ring(o,ax,r,t,seg=9,s=4): F=c_frame(ax,[.13,.21,.97] if abs(unit(ax)[2])<.9 else [1,.1,0]); return tube('x',[A(o)+F@A([math.cos(q)*r,0,math.sin(q)*r]) for q in np.linspace(0,2*np.pi,seg+1)],t,s,cap=False)
def place(P,b,pos,R=None):
    """put bone b at an absolute place (creature space)"""
    q=P.c.B(b)['p']; Rp,Pp=P.world(q); P.T[b]=Rp.T@(A(pos,float)-Pp)-P.base[b]; P.R[b]=Rp.T@(np.eye(3) if R is None else R)
def fish(p,o,d,up,L,gape=1.):
    q=to_local(p,A(o,float),c_frame(A(d,float),up))/L; f=smin(ell(q,(0,.10,0),(.080,.34,.125)),cap(q,(0,-.18,0),(0,-.40,0),.055,.022),.06); s=q*[1,1,np.sign(q[:,2].mean()) or 1]; s=np.stack([q[:,0],q[:,1],np.abs(q[:,2])],1)
    f=np.minimum(f,sd_tri(s,(0,-.36,0),(0,-.58,.14),(0,-.49,.0))-.010); f=np.minimum(f,sd_tri(q,(0,.14,.10),(0,-.14,.08),(0,-.08,.20))-.009); f=np.minimum(f,sd_tri(q,(0,.12,-.10),(0,-.02,-.09),(0,-.02,-.17))-.009)
    return smax(f,-ell(q,(0,.455,-.03),(.12,.085,.026*gape)),.01)*L
def c_fish(p,o,d,up,L,back,side,belly,seed=0):
    q=to_local(p,A(o,float),c_frame(A(d,float),up))/L; z=q[:,2]; r=c_scales(q,p,side,mix(side,back,A([.6]))[0],.035,seed); r=mix(r,back,step(.0,.07,z+.03*np.sin(q[:,1]*34)+.02*nz(q,9,seed))); r=mix(r,belly,step(-.03,-.09,z)); fin=(q[:,1]<-.36)|(np.abs(z)>.13); r=np.where(fin[:,None],mix(back,side,.5+.5*np.sin(np.arctan2(z,-.3-q[:,1])*30)),r)
    e=np.hypot(q[:,1]-.315,z-.035); r=np.where((e<.042)[:,None],np.where((e<.02)[:,None],.02,col('#d8cf9a')),r); r=mix(r,'#7a2020',step(.02,.0,np.abs(q[:,1]-.225+.25*z*z*8))*(np.abs(z)<.10)*.8); r=np.where(((q[:,1]>.36)&(np.abs(z+.03)<.024))[:,None],col('#4a1418'),r); return mix(r,'#5c5a2a',step(.1,.5,nz(q,5,seed+2))*.5)
def keep_feet(d): return {'leg_l>':(0,0,0),'leg_r>':(0,0,0),**d}
def eul(M): x=math.asin(max(-1,min(1,-M[1,2]))); return tuple(math.degrees(v) for v in (x,math.atan2(M[0,2],M[2,2]),math.atan2(M[1,0],M[1,1])))
def aim(c,st,sd,ax,to):
    """turn the resting hand so that what it holds (axis ax) points towards to in the standing pose"""
    P=Pose(c); q=dict(st); q['hand_'+sd]=(0,0,0); stand(P,q); Rw,_=P.world('hand_'+sd); b=unit(Rw.T@unit(to)); a=unit(ax); k=np.cross(a,b); st['hand_'+sd]=eul(axrot(k,math.degrees(math.atan2(np.linalg.norm(k),a@b)))); return st
def hold(P,sd,pos,Rw,k):
    """hand to pos with world rotation Rw, k 0..1 of the way"""
    if k<=0: return
    h='hand_'+sd; R0,p0=P.world(h); P.ik('arm_'+sd,p0*(1-k)+A(pos,float)*k,keep=False); up=P.world(P.c.B(h)['p'])[0]; U_,_,V=np.linalg.svd(R0*(1-k)+Rw*k); P.R[h]=up.T@(U_@V)
def acts(c,st):
    """make a clip of key poses in one line: A_(name,dur,hit,[(t,{..},ease),...]); feet stay planted unless a key says otherwise"""
    def A_(name,dur,hit,keys,loop=False,ev=None,after=None):
        K=[(k[0],keep_feet(k[1]),*k[2:]) for k in keys]; K=([(0,keep_feet({}))] if K[0][0]>0 else [])+K+([(dur,keep_feet({}))] if K[-1][0]<dur else [])
        def f(P,t,u):
            stand(P,st); seq(P,t,K)
            if after: after(P,t,u)
        clip(c,name,dur,f,loop,events={**({'hit':hit} if hit else {}),**(ev or {})})
    return A_

# ============================================================= Nancy Fingers
def nancy_fingers():
    """a blind-cave thing, all wrists. Collects rings, thimbles, and what is left of faces"""
    c=Creature('nancy_fingers','Nancy Fingers','trogs','a16',7,note='Albino. Fingers as long as her forearm, other people\'s rings on them. Picks at faces and keeps the best bits.',weapon='fingers',mass=52)
    c.biped(H=1.80,head=.20,neck=.155,torso=.56,sh=.165,hip=.090,arm=(.37,.38,.19),hunch=36,neckf=18,stance=5,toeout=20,ankle=.09,armdown=50,elbow=24,r=.8,ra=.75,rl=.8); hd=c.h('head'); W=.80
    c.face(eye=(.054,.104,.066),jaw=((0,.050,-.01),(0,.008,.145)),mouth=(0,.046,.12),soft=.006); HS=dict(s=1.16,long=1.95,spread=.17); CU=dict(l=(.16,.22,.30,.40),r=(.34,.24,.18,.30))
    for sd,m in (('l',1),('r',-1)):
        c.bone('gill_'+sd,'head',hd+[m*.066,.095,-.035],hd+[m*.19,.13,-.11],.02,spring=(.35,.25,.4),skin=False); F,ax=finger_pts(c,sd,curl=CU[sd],**HS)
        for n,(i,j) in (('fa_',(0,1)),('fb_',(2,3))): c.bone(n+sd,'hand_'+sd,(F[i][0]+F[j][0])/2,(F[i][3]+F[j][3])/2,.022)
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.043,.196),(.024,.046,.176),(.050,.060,.118)],[.007,.006,.003]),ell(a,(0,.043,.13),(.034,.007,.055)),.006)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=smin(ell(a,(0,.105,-.022),(.080,.078,.098)),ell(a,(0,.080,.085),(.056,.036,.092)),.045); d=smin(d,ell(a,(0,.032,.060),(.047,.024,.105)),.012); d=smin(d,ell(q,(.050,.100,.055),(.036,.036,.038)),.022)
            d=smin(d,chain(q,[(0,.058,.186),(.026,.060,.168),(.052,.070,.110)],[.0095,.0085,.005],.01),.006); d=smin(d,chain(q,[(0,.031,.178),(.024,.034,.160),(.046,.048,.105)],[.0105,.009,.005],.01),.006); d=smax(d,-mouth(a),.004)
            d=smax(d,-sd_sphere(q,(.013,.085,.172),.0055),.004); e=A([.054,.104,.066]); d=smax(d,-sd_sphere(q,e+[.004,0,.004],.0245),.006); l=np.linalg.norm(q-e,axis=1); d=smin(d,smax(np.abs(l-.0268)-.0030,-(q[:,1]-e[1]-.009+.35*(q[:,0]-e[0])),.003),.004)
            d=smin(d,chain(q,[(.018,.145,.062),(.050,.142,.070),(.078,.118,.040)],[.006,.008,.005]),.012); return d+.0025*np.exp(-(a[:,0]/.006)**2)*step(.1,.15,a[:,1])
        return local(p,hd+[0,.06,.05],.26,fn)
    c.hands=None; tb=trog_body(c,w=W,ribs=1.25,arm=.62,leg=.76,nk=.043,foot=1.25); sk=lambda p:smin(tb(p),head(p),.03); jt=[(c.h(b+s_),r) for s_ in 'lr' for b,r in (('forearm_',.07),('shin_',.085),('foot_',.09),('uparm_',.08))]
    def pt(p,n,k):
        a=p-hd; r=c_skin(p,n,'#ecd2c8','#cf9f9c',seed=4); r=mix(r,'#d2777c',np.clip(sum(step(R,.0,np.linalg.norm(p-o,axis=1)) for o,R in jt),0,1)*.75); r=mix(r,'#56699c',np.clip(vein(p*[1,.7,1],5.5,.05,1)*.75+vein(p,12,.05,2)*.45,0,1)); r=mix(r,'#8c3c50',vein(p,20,.04,5)*.35)
        b=c.loc(p,'spine'); gut=(b[:,2]>0)&(np.abs(b[:,1]-.05)<.13); r=mix(r,mix('#a4506a','#6a4a86',.5+.5*np.sin(nz(p,7,8)*16)),gut*step(.13,.02,np.abs(b[:,0]))*.65); q=c.loc(p,'chest')-[.04,.06,.10]; r=mix(r,'#a02c44',step(.085,.03,np.linalg.norm(q,axis=1))*.8)
        r=mix(r,'#5c5c36',step(.42,.04,p[:,1]+.10*nz(p,9))*.75); hz=np.linalg.norm(a-[0,.06,.05],axis=1)<.27; m=mouth(a); r=mix(r,'#8c0f1c',hz*step(.022,.006,m+.012*nz(p,24,3))*(a[:,2]>.05)*.92); r=mix(r,'#2c0508',hz*step(.003,-.001,m)); e=np.linalg.norm(sym(a)-[.054,.104,.066],axis=1)
        r=mix(r,'#b8485a',hz*step(.050,.028,e)*.75); return r,.5+.25*nz(p,6)
    c.part('body',sk,(-.62,0,-.45),(.62,1.86,.62),.0095,2450,pt,focus=[(hd+[0,.07,.07],.16,12)],bump=lambda p:.0016*vein(p*[1,.7,1],5.5,.08,1)+.0008*nz(p,60))
    gold=lambda p,n,k:(c_metal(p,n,'#d8a83c','#5a3a18',.12,4),.85); R=Mesh(); T=Mesh(); J=Mesh(); jc=['#b01830','#1f8a5a','#3a5ac0','#c87820']
    for sd,m in (('l',1),('r',-1)):
        F,ax=finger_pts(c,sd,curl=CU[sd],**HS); H_=hand_(c,sd,curl=CU[sd],r=.72,claw=.020,**HS); wr=c.h('hand_'+sd); fo=wr-(wr-c.h('forearm_'+sd))*.22
        c.part('hand_'+sd,lambda p,H_=H_,wr=wr,fo=fo:smin(H_(p),cap(p,fo,wr,.0235,.021),.012),np.minimum(wr,A(F).reshape(-1,3).min(0))-.07,np.maximum(wr,A(F).reshape(-1,3).max(0))+.07,.0042,640,lambda p,n,k,F=F:(mix(mix(mix(c_skin(p,n,'#ecd2c8','#d8a09c',seed=4),'#56699c',vein(p,16,.06,3)*.55),'#d2606c',np.clip(sum(step(.022,.004,np.linalg.norm(p-f[j],axis=1)) for f in F for j in (0,1,2)),0,1)*.7),'#3a2430',np.clip(sum(step(.020,.012,np.linalg.norm(p-f[3]-unit(f[3]-f[2])*.016,axis=1)) for f in F),0,1)*.9),.55),bones=['forearm_'+sd,'hand_'+sd,'fa_'+sd,'fb_'+sd],dens=1.3)
        g=np.random.default_rng(3 if sd=='l' else 8)
        for i,f in enumerate(F):
            for (j,u,rr) in ((0,.35,.0112),(0,.72,.0105),(1,.45,.0094)) if i in ((0,2) if sd=='l' else (1,3)) else ((0,.5,.0112),):
                o=f[j]+(f[j+1]-f[j])*u; ax_=f[j+1]-f[j]; R+=ring(o,ax_,rr*1.16,.0027,7,3); F_=c_frame(ax_,A([m*.8,.35,-.45])); J.add('x',A([o+F_@A(v) for v in ([0,0,.0205],[.0065,0,.011],[0,.0075,.011],[-.0065,0,.011],[0,-.0075,.011])]),[[0,1,2],[0,2,3],[0,3,4],[0,4,1]],np.zeros((5,2)))
            if i in ((1,3) if sd=='l' else (0,2)):
                d=unit(f[3]-f[2]); Q=c_frame(d,[.3,.2,.9]); T+=lathe('x',[(.0128,-.014),(.0102,.010),(.0072,.0165),(0,.0185)],6).map(lambda v,Q=Q,o=f[3]:o+v@Q.T)
        b_=[('hand_'+sd),'fa_'+sd,'fb_'+sd]
        c.mesh('rings_'+sd,R,gold,bones=b_,dens=1.4); c.mesh('thimbles_'+sd,T,lambda p,n,k:(c_metal(p,n,'#a8a498','#4a3a2a',.2,1)*(1-.45*(worley(p*230)[0]<.28))[:,None],.8),bones=b_,dens=1.6); c.mesh('gems_'+sd,J,lambda p,n,k:(np.stack([hexc(jc[int(v)%4]) for v in np.floor(p[:,1]*61+p[:,2]*37)]),1.,.12),bones=b_); R=Mesh(); T=Mesh(); J=Mesh()
    for s_ in 'lr': c.eye(s_,.0250,iris='#d8141c',white='#eeb4ac',pupil='round',psize=.24,isize=.70,glow=.22,look=((.30 if s_=='l' else -.30),.05,1),pos=hd+[.054*(1 if s_=='l' else -1),.104,.066])
    M=Mesh(); r=np.random.default_rng(2)
    for u in np.linspace(-.9,.9,9): x=.040*u; z=.186-.045*u*u; M+=tube('x',[(x,.054,z-.010),(x*1.02,.040-.004*r.random(),z-.006)],[.0030,.0005],3)
    c.mesh('teeth',M.move(*hd),lambda p,n,k:(mix('#e8dcb8','#a88a5a',.5+nz(p,80)),.6),rigid='head')
    # feathery outside gills instead of hair
    for sd,m in (('l',1),('r',-1)):
        V=Mesh()
        for (y,z,dy,dz,L) in ((.128,-.022,.17,-.03,.20),(.100,-.040,.045,-.09,.215),(.068,-.040,-.07,-.085,.16)):
            a=hd+[m*.062,y,z]; e=a+unit([m*.17,dy,dz])*L; P=spline([a,a+(e-a)*.5+[0,.018,-.012],e+[0,-.02,-.02]],7); V+=tube('x',P,np.linspace(.0115,.003,7),4)
            for i in range(1,7):
                d=unit(P[i]-P[i-1]); s1=unit(np.cross(d,[m*.2,.1,1.]))
                for q in (-1,1): w=(.062-.006*i)*(1+.25*r.random()); V+=tube('x',[P[i],P[i]+s1*q*w+d*w*.85-[0,.006,0]],[.0062,.0010],3,cap=False)
        c.mesh('gill_'+sd,V,lambda p,n,k,m=m:(mix('#e88a8a','#a8102c',step(.0,.055,np.min([np.linalg.norm(p-hd-[m*.062,y,-.03],axis=1)*.0+np.abs(nz(p,26)) for y in (0,)],0)+.10*(np.abs(p[:,0]-hd[0])-.06)*4)),.65),bones=['head','gill_'+sd],p=2.5,dens=1.2)
    # the shift, one strap left, pawed open over the ribs
    tr=trunk(c,W); hip=c.h('hips'); sh=[c.h('uparm_l'),c.h('uparm_r')]
    def dress(p):
        a=c.loc(p,'chest'); d=np.abs(tr(p)-.017)-.006; d=smax(d,a[:,1]-(.105+.55*a[:,0]+.012*noise3(p*40)),.006)
        for s_ in sh: d=smax(d,.088-np.linalg.norm(p-s_,axis=1),.008)
        d=np.maximum(d,hip[1]-.02-p[:,1]); d=smin(d,skirt(p,hip[2]+.004,hip[1]+.03,hip[1]-.40,.176,.150,.34,8,.085,.0055,.13,3),.012); q=p-c.pt('spine',(-.10,.07,.10)); d=smax(d,.080-np.linalg.norm(q*[1,.62,1],axis=1)+.02*noise3(p*30),.004); q=p-(hip+[.12,-.20,.12]); return smax(d,.05-np.linalg.norm(q*[1,.5,1],axis=1)+.018*noise3(p*34),.004)
    def pd(p,n,k):
        r=c_cloth(p,n,'#c8bfa4','#8f8468',3,dirt='#6a5c3c'); y=p[:,1]-hip[1]; r=mix(r,'#54628c',step(.012,.006,np.abs(y+.24+.01*np.sin(p[:,0]*60+p[:,2]*60)))*.8); r=mix(r,'#8c5468',step(.012,.007,np.linalg.norm((np.stack([np.arctan2(p[:,0],p[:,2]-hip[2])*.18,y+.285],1)+.03)%.06-.03,axis=1))*(y<-.255)*.9)
        r=mix(r,'#6a1a16',step(-.05,.45,nz(p*[1,.45,1],8,5)+.8*step(.22,.0,np.linalg.norm(p-c.pt('chest',(.02,.06,.15)),axis=1))-.35)*.85); r=mix(r,'#4a4a28',step(-.18,-.42,y+.08*nz(p,12))*.8); return r,.12+.2*(y<-.3)
    c.part('shift',dress,(-.32,hip[1]-.60,-.36),(.32,1.62,.40),.0085,880,pd,bones=['hips','spine','chest','thigh_l','thigh_r'],flesh=False,p=2.5,dens=.95)
    # a string of noses, and a whole face at the hip
    ns=[onto(lambda p:np.minimum(tr(p),tb(p)),c.pt('chest',(.115*math.sin(q),.165-.10*math.cos(q),.05+.10*math.cos(q))),.022)[0] for q in np.linspace(-2.5,2.5,25)]; nk=c.at('neck',.25); ns=[ns[0]*.4+(nk+[0,.0,-.05])*.6]+ns+[ns[-1]*.4+(nk+[0,.0,-.05])*.6]
    c.mesh('string',tube('x',ns,.0032,3,cap=False),lambda p,n,k:(mix('#5a4a2c','#2a2014',.5+nz(p,80)),.2),rigid='chest')
    NO=[(ns[i]+[0,-.034,.016],(1.5,1.85,1.3,1.7,1.45)[j]) for j,i in enumerate((6,9,13,17,20))]
    def noses(p):
        d=np.full(len(p),9.)
        for o,s_ in NO: q=sym((p-o)/s_); e=smin(cap(q,(0,.026,-.006),(0,-.006,.012),.0075,.0125),ell(q,(.0115,-.010,.002),(.0085,.0075,.011)),.007); e=smax(e,-sd_sphere(q,(.0075,-.019,.006),.0042),.003); d=np.minimum(d,e*s_)
        return d
    c.part('noses',noses,ns[13]+[-.19,-.10,-.14],ns[13]+[.19,.14,.09],.0055,430,lambda p,n,k:(mix(mix('#c08a68','#7a6a54',step(-.1,.1,noise3(np.round(p[:,:1]*18)*[[1,0,0]]*7.7+.3))),'#7a1c1a',step(.012,.030,p[:,1]-np.interp(p[:,0],sorted(o[0] for o,_ in NO),[o[1] for o,_ in sorted(NO,key=lambda v:v[0][0])]))*.9),.35),rigid='chest',flesh=False,dens=1.5)
    fo=hip+A([.222,-.120,.085]); FR=R3(4,52,-7)
    def mask(p):
        q=to_local(p,fo,FR); s_=sym(q); r=np.hypot(q[:,0]/.066,(q[:,1]+.0)/.098); d=np.maximum(np.abs(q[:,2]+5.*q[:,0]**2+1.2*q[:,1]**2)-.0045,(r-1-.10*noise3(p*42))*.06); d=smin(d,cap(q,(0,.018,.004),(0,-.018,.017),.007,.011),.008)
        d=smax(d,-ell(s_,(.026,.022,0),(.015,.0075,.03)),.003); return smax(d,-ell(q,(.004,-.052,0),(.024,.011,.03)),.003)
    c.part('stolen_face',mask,fo-.13,fo+.13,.0052,420,lambda p,n,k:((lambda q:(mix(mix(mix(c_skin(q,n,'#c79a72','#8c6644',seed=9),'#3a2414',step(.0075,.004,np.abs(q[:,1]-.038+4*(np.abs(q[:,0])-.026)**2))*(np.abs(np.abs(q[:,0])-.027)<.019)),'#7a1a18',step(.80,1.02,np.hypot(q[:,0]/.066,q[:,1]/.098))),'#a04038',step(.022,.010,np.hypot(q[:,0]*.6,q[:,1]+.052))*.8),.3))(to_local(p,fo,FR))),bones=['hips','thigh_l'],p=2.5,flesh=False,dens=1.4)
    c.mesh('facecord',tube('x',[fo+FR@A([0,.092,0]),fo+[-.01,.13,-.01],hip+[.165,.03,.05]],.0030,3),lambda p,n,k:(p*0+hexc('#3a2c1c'),.2),bones=['hips','thigh_l'],p=2.5)
    be=onto(lambda p:tr(p)-.024,[hip+[.2*math.sin(q),.035+.012*math.sin(3*q),.17*math.cos(q)] for q in np.linspace(0,2*np.pi,17)]); c.mesh('girdle',tube('x',be,.0085,4,cap=False),lambda p,n,k:(mix('#7a5a34','#2c1e10',.5+.5*np.sin(p[:,0]*260+p[:,1]*300+p[:,2]*200)),.2),bones=['hips'])
    c.std_cuts(hands=True)
    st=dict(pose={'hips@':(0,-.05,0),'spine':(4,0,0),'neck':(-10,0,0),'head':(-14,0,8)},arm_l=(30,6,62),arm_r=(40,8,78),hand_l=(88,0,0),hand_r=(96,0,0),breath=1.6,sway=3,twitch=.7,stride=.40,step=.82,lift=.16,waddle=2,bob=.02,swing=7,lean=7,runlean=20,runstep=.42,look=2.2); biped_clips(c,**st); X=acts(c,st)
    axs={s_:finger_pts(c,s_,curl=CU[s_],**HS)[1] for s_ in 'lr'}
    X('atk1',1.05,.46,[(.36,{'hips@':(0,-.03,-.10),'spine':(-10,-26,0),'head':(4,16,-8),'uparm_r':(-96,0,-26),'forearm_r':(-20,0,0),'hand_r':(-60,0,0),'uparm_l':(-10,0,10)}),(.50,{'hips@':(0,-.07,.17),'spine':(20,30,0),'head':(-14,-22,0),'jaw':(16,0,0),'uparm_r':(-30,0,22),'forearm_r':(34,0,0),'hand_r':(-10,0,0),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.06,12)},'snap'),(.68,{'hips@':(0,-.07,.15),'spine':(24,36,0),'head':(-14,-22,0),'uparm_r':(4,0,34),'forearm_r':(24,0,0),'leg_l>':(0,0,.26),'leg_r>':(0,0,-.06,12)})])
    X('atk2',1.25,.60,[(.42,{'hips@':(0,-.10,-.10),'spine':(-6,0,0),'head':(10,0,14),'uparm_l':(-34,0,34),'uparm_r':(-24,0,-34),'forearm_l':(-20,0,0),'forearm_r':(-16,0,0),'hand_l':(-50,0,0),'hand_r':(-60,0,0)}),(.60,{'hips@':(0,-.04,.22),'spine':(22,0,0),'head':(-22,0,0),'jaw':(20,0,0),'uparm_l':(-62,0,-12),'uparm_r':(-54,0,12),'forearm_l':(52,0,0),'forearm_r':(60,0,0),'hand_l':(-24,0,0),'hand_r':(-34,0,0),'leg_r>':(0,0,.30),'leg_l>':(0,0,-.04,14)},'snap'),(.86,{'hips@':(0,-.04,.16),'spine':(16,0,0),'head':(-22,0,-14),'uparm_l':(-60,0,-14),'uparm_r':(-50,0,14),'forearm_l':(14,0,0),'forearm_r':(20,0,0),'leg_r>':(0,0,.30),'leg_l>':(0,0,-.04,14)})])
    L_={'spine':(8,8,0),'head':(16,18,16),'uparm_l':(-30,0,-20),'forearm_l':(-22,0,0),'hand_l':(-70,0,0),'uparm_r':(-22,0,24),'forearm_r':(-26,0,0)}
    X('sig_rings',3.4,None,[(.5,L_),(1.1,{**L_,'hand_l':(-84,30,0),'head':(12,24,-10)}),(1.7,{**L_,'hand_l':(-60,-30,0),'uparm_r':(-30,0,30)}),(2.3,{**L_,'uparm_l':(-46,0,-26),'forearm_l':(-46,0,0),'head':(4,6,4),'jaw':(14,0,0)}),(2.8,{**L_,'hand_l':(-84,20,0)})],ev={'voice':.6})
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            t=i*k['dur']/(k['n']-1); f=round(k['dur']*(1.5 if k['name'] in('idle','walk','sig_rings') else 1.))/k['dur']
            for s_ in 'lr':
                P.R['fa_'+s_]=axrot(axs[s_],-(14 if s_=='l' else -14)*(wave(t*f)*.9)); P.R['fb_'+s_]=axrot(axs[s_],-(18 if s_=='l' else -18)*wave(t*f,.28))
    return c

# ============================================================= Tomfool
def tomfool():
    """the clan's fool, a fire-bellied toad who has been laughing since something hit him on the head"""
    c=Creature('tomfool','Tomfool','trogs','a16',8,note='Never stops giggling. Cap of three fishes, bells of fish spine, a creel of ammunition that was fresh last month.',weapon='rotten fish',mass=84)
    c.biped(H=1.60,head=.21,neck=.09,torso=.565,sh=.205,hip=.120,arm=(.33,.31,.18),hunch=26,neckf=16,stance=16,toeout=38,ankle=.09,armdown=46,elbow=20,r=.95,ra=.95,rl=1.); hd=c.h('head'); W=1.10; B_=.20
    c.face(eye=(.085,.150,.052),jaw=((0,.050,-.03),(0,-.030,.155)),mouth=(0,.040,.12),soft=.008); HS=dict(s=1.12,long=.95,spread=.17,fingers=4)
    CP={'cap_l':([.055,.215,-.035],[.27,.215,-.05]),'cap_r':([-.055,.215,-.035],[-.255,.245,-.02]),'cap_c':([0,.225,-.060],[.04,.37,-.24])}
    for n,(a,b) in CP.items(): c.bone(n,'head',hd+a,hd+b,.045,spring=(.30,.22,.55),skin=False)
    c.bone('tongue','jaw',hd+[.030,.030,.14],hd+[.066,-.10,.190],.02,spring=(.25,.2,.8),skin=False)
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.008,.202),(.060,.020,.180),(.116,.060,.116),(.146,.112,.040)],[.024,.023,.016,.007]),ell(a,(0,.018,.09),(.112,.024,.112)),.012)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.085,-.01),(.140,.095,.130)); d=smin(d,ell(a,(0,.062,.085),(.128,.052,.098)),.04); d=smin(d,ell(a,(0,-.008,.055),(.132,.044,.132)),.012); d=smin(d,ell(q,(.085,.140,.036),(.054,.052,.050)),.022); d=smin(d,ell(q,(.128,.070,.050),(.030,.034,.036)),.02)
            d=smin(d,chain(q,[(0,.040,.196),(.062,.051,.176),(.122,.088,.110),(.150,.130,.036)],[.0125,.012,.010,.006],.01),.008); d=smin(d,chain(q,[(0,-.022,.192),(.062,-.012,.172),(.118,.030,.110)],[.0150,.014,.010],.01),.008); d=smax(d,-mouth(a),.007)
            d=smax(d,-sd_sphere(q,(.020,.082,.176),.0075),.006); e=A([.085,.150,.052]); d=smax(d,-sd_sphere(q,e+[.002,.006,.010],.040),.008); l=np.linalg.norm(q-e,axis=1); lh=np.where(a[:,0]>0,.024,.002); d=smin(d,smax(np.abs(l-.0425)-.0042,-(q[:,1]-e[1]-lh+.22*(q[:,0]-e[0])),.004),.006)
            d=smin(d,smax(np.abs(l-.0425)-.0038,(q[:,1]-e[1]+.026),.004),.006); w=worley(a*30)[0]; return d-.0055*np.clip(.5-w,0,1)*step(-.02,.10,a[:,1])
        return local(p,hd+[0,.06,.03],.32,fn)
    S_=HS['s']; c.hands={'l':hand_(c,'l',curl=.45,r=1.1,claw=.026,web=True,**HS),'r':hand_(c,'r',curl=.92,r=1.1,claw=.022,**HS)}
    tb=trog_body(c,w=W,belly=B_,arm=.86,leg=.98,nk=.10,foot=1.25); tr=trunk(c,W,B_); sk=lambda p:smin(tb(p),head(p),.035)
    def pt(p,n,k):
        a=p-hd; hz=np.linalg.norm(a-[0,.06,.03],axis=1)<.30; wt=worley(p*24+.4*noise3(p*9)[:,None]); r=mix(c_skin(p,n,'#9a8f36','#565a22',seed=2),'#cdb552',step(.32,.10,wt[0])*.75); r=mix(r,'#1f2114',step(.14,.24,nz(p,8,6))*.85)
        bl=step(.05,.55,n[:,2]+.25*(tr(p)<.03)-.35*hz)*step(.30,.42,p[:,1])*(np.minimum(tr(p),head(p))<.05); bl=np.maximum(bl,hz*step(.012,-.02,a[:,1])*step(-.3,.1,n[:,2]-n[:,1])); o=mix(mix('#c25a20','#8e2a12',.5+nz(p,7,3)),'#6a5a2a',step(.1,.5,nz(p,5,17))*.6); o=mix(o,'#17140f',step(.02,.10,nz(p,9.5,11))); r=mix(r,o,bl)
        m=mouth(a); r=mix(r,'#7a4a34',hz*step(.020,.008,m)*.7); r=mix(r,'#5a0e18',hz*step(.004,-.001,m)*(a[:,2]>-.02)); e=np.linalg.norm(sym(a)-[.085,.150,.052],axis=1); r=mix(r,'#c08a30',hz*step(.054,.044,e)*.6); r=mix(r,'#4c5226',step(.30,.03,p[:,1])*.5); d_=step(.35,.8,noise3(p*[50,3.4,50]+4)); return r*(1-.25*d_)[:,None],.45+.4*d_
    c.part('body',sk,(-.85,0,-.45),(.85,1.66,.70),.0105,2500,pt,focus=[(hd+[0,.06,.07],.21,9),(c.at('hand_l',.6),.12,3),(c.at('hand_r',.6),.12,3)],bump=lambda p:.0035*np.clip(.55-worley(p*24+.4*noise3(p*9)[:,None])[0],0,1)*1.6)
    c.eye('l',.0405,iris='#e8a018',white='#d6c492',pupil='goat',psize=.22,isize=.60,glow=.06,look=(.62,.28,1),pos=hd+[.085,.150,.052]); c.eye('r',.0405,iris='#e8a018',white='#d6c492',pupil='goat',psize=.44,isize=.72,glow=.06,look=(.28,-.30,1),pos=hd+[-.085,.150,.052])
    T=Mesh()
    for x,h,w in ((-.090,.030,.012),(-.045,.026,.013),(.012,.034,.014),(.078,.022,.011)): z=.186-7.*x*x; T+=tube('x',[(x,.040+2.6*x*x,z-.004),(x*1.02,.034+2.6*x*x-h*.6,z+.004),(x*1.03,.034+2.6*x*x-h,z+.002)],[w*.62,w*.74,w*.45],5)
    c.mesh('teeth_up',T.move(*hd),lambda p,n,k:(mix('#c8a850','#4a3010',step(.0,.4,nz(p,50))),.6),rigid='head'); T=Mesh()
    for x,h,w in ((-.066,.030,.012),(-.020,.020,.012),(.098,.026,.010)): z=.180-6.*x*x; T+=tube('x',[(x,-.016+2.8*x*x,z-.004),(x*1.03,-.012+2.8*x*x+h,z+.002)],[w*.75,w*.45],5)
    c.mesh('teeth_low',T.move(*hd),lambda p,n,k:(mix('#c8a850','#4a3010',step(.0,.4,nz(p,50,3))),.6),rigid='jaw')
    tg=spline([hd+[.006,.012,.08],hd+[.022,.018,.150],hd+[.036,.010,.202],hd+[.050,-.030,.218],hd+[.060,-.085,.206],hd+[.064,-.118,.196]],10)
    c.mesh('tongue',tube('x',tg,[.016,.022,.025,.026,.026,.026,.026,.024,.018,.006],7,flat=.45),lambda p,n,k:(mix(mix('#c8485a','#7a1a34',.5+nz(p,30)),'#e8a09a',step(.45,.2,worley(p*140)[0])*.6),.95),bones=['jaw','tongue'],p=3,dens=1.3)
    # the cap: three fish, sewn mouth to mouth, spine bells
    cc=hd+A([0,.135,-.052]); FI=[(n,hd+A(a),hd+A(b)) for n,(a,b) in CP.items()]; PT={}
    for n,a,b in FI: m=1 if n=='cap_l' else -1; PT[n]=spline([a-(b-a)*.25-[0,.03,0],a+[0,.02,0],a*.45+b*.55+[0,.075,0],b+[0,.01,0]] if n!='cap_c' else [a-[0,.05,-.02],a+[0,.05,.0],a*.4+b*.6+[0,.07,.02],b],9)
    def cap_(p):
        a=p-cc; d=smax(np.abs(ell(a,(0,0,0),(.118,.112,.108)))-.008,-(a[:,1]-.010-.30*a[:,2]+.006*np.sin(np.arctan2(a[:,0],a[:,2])*9)),.005); d=smin(d,smax(np.abs(ell(a,(0,0,0),(.128,.118,.118)))-.006,np.abs(a[:,1]-.022-.30*a[:,2])-.013,.004),.008)
        for n,x,y in FI: d=smin(d,chain(p,PT[n],[.050,.052,.050,.046,.040,.033,.026,.019,.012],.01),.014)
        for s_,m in (('cap_l',1),('cap_r',-1)): d=np.minimum(d,sd_tri(p,PT[s_][5]+[0,.02,0],PT[s_][3]+[0,.04,0],PT[s_][3]+[m*.015,.105,-.02])-.0035)
        return d
    COLS={'cap_l':('#24405a','#a8b4b0','#d8d4c0'),'cap_r':('#7a2c2c','#cf8a78','#e6cdb8'),'cap_c':('#3c4a18','#b89a34','#d8cc90')}
    def pc(p,n,k):
        D=np.stack([np.min([np.linalg.norm(p-q,axis=1) for q in PT[s_]],0) for s_ in COLS],1); i=D.argmin(1); r=np.zeros((len(p),3))
        for j,s_ in enumerate(COLS):
            b,s2,w=COLS[s_]; x=PT[s_]; al=(p-x[0])@unit(x[-1]-x[0]); q=c_scales(p,n,s2,mix(s2,b,A([.65]))[0],.013,j); q=mix(q,b,step(-.2,.5,n[:,1]+.5*np.sin(al*95+4*nz(p,16)))*.85); q=mix(q,w,step(-.2,-.7,n[:,1])); r=np.where((i==j)[:,None],q,r)
        g=np.sort(D,1); sm=np.abs(g[:,1]-g[:,0]); r=mix(r,'#1c140c',step(.0045,.002,sm)); r=mix(r,'#e0d2a0',(sm<.013)*(np.abs((p[:,0]+p[:,2]+p[:,1])%.022-.011)<.0028)*.9); a=p-cc; bd=np.abs(a[:,1]-.022-.30*a[:,2])<.017; r=np.where((bd&(D.min(1)>.050))[:,None],c_leather(p,n,'#7a3a26','#2a120c',2),r); return mix(r,'#55502a',step(.05,.5,nz(p,9,4))*.45),.62
    c.part('cap',cap_,hd+[-.32,.06,-.32],hd+[.34,.45,.12],.0078,820,pc,bones=['head','cap_l','cap_r','cap_c'],p=5,flesh=False,dens=1.35,focus=[(cc+[0,.09,.05],.1,2)])
    V=Mesh(); bc=lambda p,n,k:(c_bone(p,n,3,'#e0d6b4','#7a6238'),.35)
    for s_ in COLS:
        V=Mesh(); e=PT[s_][-1]; d=unit(PT[s_][-1]-PT[s_][-2]+[0,-.030,0]); d=unit(d*.4+[0,-1,.1]); L=.125; V+=tube('x',[e-d*.01,e+d*L*.55,e+d*L],[.0045,.0042,.003],4); sd=unit(np.cross(d,[.3,0,1]))
        for i in range(5):
            o=e+d*(.020+.019*i); w=.034-.0048*i
            for q in (-1,1): V+=tube('x',[o,o+sd*q*w+d*.012],[.0036,.0010],3,cap=False)
        V+=sphere('x',.0165,7,5).move(*(e+d*L-[0,.016,0])); c.mesh('bell_'+s_,V,bc,rigid=s_)
    # fish heads round the neck
    U=lambda p:np.minimum(tr(p),tb(p)); cs=onto(U,[c.pt('chest',(.175*math.sin(q),.185-.13*max(0,math.cos(q)),.03+.16*math.cos(q))) for q in np.linspace(-2.7,2.7,31)],.012); c.mesh('cord',tube('x',np.vstack([cs,cs[:1]]),.0050,4,cap=False),lambda p,n,k:(mix('#6a5430','#2c2010',.5+.5*np.sin(p[:,0]*300+p[:,1]*260)),.2),rigid='chest')
    HD=[]
    for j,i in enumerate((8,11,14,17,20,23)): g=unit(cs[i]-c.pt('chest',(0,.05,-.06))); HD.append((onto(U,[cs[i]-[0,.055,0]],.040)[0],unit([.35*(-1)**j*.6,-1,.42*g[2]+.15]),unit(np.cross([0,1,0.],g)+g*.25*(-1)**j),(.30,.34,.29,.36,.31,.28)[j],j))
    def heads(p):
        d=np.full(len(p),9.)
        for o,dr,up,L,j in HD: f=fish(p,o-dr*L*.18,dr,up,L,1.8); d=np.minimum(d,smax(f,-((p-o)@dr)-.004+.008*noise3(p*70),.003))
        return d
    FC=[('#2c4a5a','#b4bcb0','#e0dcc8'),('#4a4a1c','#b09a44','#d8cc98'),('#5a2c34','#c49088','#e6d2c0')]
    def phd(p,n,k):
        D=np.stack([fish(p,o-dr*L*.18,dr,up,L,1.8) for o,dr,up,L,j in HD],1).argmin(1); r=np.zeros((len(p),3)); 
        for i,(o,dr,up,L,j) in enumerate(HD): q=c_fish(p,o-dr*L*.18,dr,up,L,*FC[j%3],j); q=mix(q,'#8c1a1a',step(.016,.004,(p-o)@dr)); r=np.where((D==i)[:,None],q,r)
        return r,.7
    lo=A([o for o,*_ in HD]); c.part('fishheads',heads,lo.min(0)-.14,lo.max(0)+.14,.0070,620,phd,rigid='chest',flesh=False,dens=1.5)
    # creel on the back
    co=c.pt('chest',(0,.0,-.245)); CR=c.frame('chest')[1]@R3(-22,0,8); 
    def creel(p):
        q=to_local(p,co,CR); a=np.arctan2(q[:,0],q[:,2]); r=np.hypot(q[:,0]/1.15,q[:,2]/.82); R_=.115+.10*np.clip(q[:,1]+.17,0,.4)-.05*np.clip(q[:,1]-.08,0,1); w=.004*np.sin(a*14)*np.sign(np.sin(q[:,1]*150)); d=smax(smax(r-R_-w,np.abs(q[:,1])-.18,.008),-smax(r-R_+.014,-(q[:,1]+.11),.004),.004); return smin(d,np.maximum(np.abs(r-R_-.002)-.010,np.abs(q[:,1]-.178)-.010),.004)
    c.part('creel',creel,co-.30,co+.30,.0088,420,lambda p,n,k:((lambda q:(mix(mix('#a07a40','#3a2612',step(-.3,.6,np.sin(np.arctan2(q[:,0],q[:,2])*28)*np.sign(np.sin(q[:,1]*150))*.6+.5*np.cos(q[:,1]*300))),'#3c4420',step(-.02,-.16,q[:,1]+.06*nz(p,14))*.6),.2))(to_local(p,co,CR))),rigid='chest',flesh=False,dens=.9)
    FB=[(co+CR@A(o),CR@unit(A(d)),CR@unit(A(u)),L,j) for o,d,u,L,j in (([.05,.13,.01],[.22,-1,.1],[1,0,.5],.42,0),([-.055,.15,.02],[-.34,-1,-.1],[.3,0,1],.46,2),([.0,.16,-.045],[.05,-1,-.25],[1,.1,-.6],.40,1),([-.02,.20,.03],[.5,.9,.3],[-.6,1,.2],.34,1))]
    def fb(p): return np.min([fish(p,*q[:4]) for q in FB],0)
    def pfb(p,n,k):
        D=np.stack([fish(p,*q[:4]) for q in FB],1).argmin(1); r=np.zeros((len(p),3))
        for i,q in enumerate(FB): r=np.where((D==i)[:,None],c_fish(p,*q[:4],*FC[q[4]],i+20),r)
        return r,.7
    c.part('fish_in_creel',lambda p:smax(fb(p),-(to_local(p,co,CR)[:,1]+.02),.003),co-.32,co+[.36,.52,.36],.0078,420,pfb,rigid='chest',flesh=False,dens=1.2)
    st_=[onto(U,[c.pt('chest',v) for v in ((m*.12,-.10,-.16),(m*.15,.05,-.15),(m*.150,.19,-.06),(m*.135,.17,.08),(m*.150,.02,.12),(m*.215,-.09,.03),(m*.15,-.14,-.12))],.007) for m in (1,-1)]
    for i,q in enumerate(st_): c.mesh(f'strap{i}',tube('x',spline(q,14),.017,4,cap=False,flat=.35),lambda p,n,k:(c_leather(p,n,'#5a3a22','#1e120a',4),.35),bones=['chest','spine'],p=4)
    # the fish he fights with, held by the tail
    o,ax,f_=c.grip('r',s_=S_); L=.56; dF=unit(ax+f_*.10); fo=o+dF*L*.44; c.bone('fish','hand_r',o,o+dF*L*.8,.03,skin=False); up=unit(np.cross(dF,[1,0,.2]))
    c.part('fish',lambda p:fish(p,fo,dF,up,L,1.5),fo-.36,fo+.36,.0085,460,lambda p,n,k:(mix(c_fish(p,fo,dF,up,L,'#3a5a3a','#9fae98','#d8d6b0',33),'#4a5a1c',step(.05,.35,nz(p,10,2))*.65),.75),rigid='fish',flesh=False,dens=1.5)
    c.mesh('fishribs',sum((tube('x',[fo+dF*z+up*-.012,fo+dF*z-up*.034+np.cross(dF,up)*.040,fo+dF*z-up*.056+np.cross(dF,up)*.022],[.0035,.003,.001],3) for z in (.0,.024,.048,.072)),Mesh()),bc,rigid='fish')
    # one stolen striped stocking, short breeches of net
    kn,an=c.h('shin_l'),c.h('foot_l'); u=unit(an-kn)
    def stock(p): t=(p-kn)@u; Ln=np.linalg.norm(an-kn); d=chain(p,[kn+u*.05,kn+(an-kn)*.35-[0,0,.022],an+[0,.012,0]],[.066,.071,.048],.02)-.003*np.sin(t*70+3*noise3(p*14)); return smax(d,np.maximum(.05+.02*noise3(p*18)-t,t-Ln+.015),.006)
    c.part('stocking',stock,np.minimum(kn,an)-.11,np.maximum(kn,an)+.11,.0085,300,lambda p,n,k:(mix(mix(np.where((np.sin(((p-kn)@u)*115+.6*nz(p,8))>0)[:,None],col('#8c2a26'),col('#bcae86')),'#3c3620',step(-.15,.5,nz(p,8,2)+.35*step(.25,.40,(p-kn)@u))*.8),'#2a1a14',k.cav*0+.15*(nz(p,120)>.2)),.12),bones=['shin_l','thigh_l','foot_l'],flesh=False)
    hip=c.h('hips'); U2=lambda p:smin(tr(p),np.minimum(*[chain(p,[c.h('thigh_'+s_),c.at('thigh_'+s_,.45),c.h('shin_'+s_)],[.108,.100,.066],.02) for s_ in 'lr']),.05)
    def br(p): y=p[:,1]-hip[1]; h=.035-.55*np.clip(p[:,2]-hip[2],0,.2); d=np.abs(U2(p)-.012)-.007-.004*np.sin(np.arctan2(p[:,0],p[:,2])*16+4*noise3(p*8)); th=(p-c.h('thigh_l'))@unit(c.h('shin_l')-c.h('thigh_l')); return smax(d,np.maximum(y-h,-(y+.21+.045*noise3(np.stack([p[:,0]*26,p[:,1]*0,p[:,2]*26],1)))),.006)
    c.part('breeches',br,hip+[-.34,-.36,-.30],hip+[.34,.10,.36],.009,640,lambda p,n,k:(mix(mix(np.where((p[:,0]>.0)[:,None],col('#46324e'),col('#8a7430')),'#1e1810',.6*np.clip(nz(p,9,3)+.35,0,1)),'#d8c48a',(np.abs(p[:,0])<.004)*(np.sin(p[:,1]*400)>0)*.9)*(1+.12*nz(p,120))[:,None],.12),bones=['hips','spine','thigh_l','thigh_r'],flesh=False,p=4)
    c.std_cuts(); st=dict(pose={'hips@':(0,-.07,-.01),'neck':(-6,0,0),'head':(-20,0,-10),'jaw':(7,0,0)},arm_l=(12,26,54),arm_r=(22,16,58),breath=.6,sway=6,twitch=.6,stride=.46,step=.80,lift=.17,waddle=13,bob=.05,swing=30,lean=-2,runlean=8,runstep=.46,look=1.5,limp=.1); biped_clips(c,**st); X=acts(c,st)
    def giggle(P,t,a=1.,f=4.):  P.rot('chest',4*a*abs(wave(t*f*.5))); P.rot('head',-3*a*abs(wave(t*f*.5,.1)),0,5*a*wave(t*.7)); P.rot('jaw',(4+7*abs(wave(t*f*.5)))*a); P.rot('uparm_l',0,0,3*a*abs(wave(t*f*.5))); P.rot('uparm_r',0,0,-3*a*abs(wave(t*f*.5)))
    for k in c.clips:
        if k['name'] in ('idle','walk','run','block'):
            q=max(2,round(k['dur']*4))/k['dur']; [giggle(P,i*k['dur']/(k['n']-1),1.,q) for i,P in enumerate(k['fr'])]
    X('atk1',1.15,.56,[(.40,{'hips@':(-.02,.02,-.08),'spine':(-16,-30,0),'head':(6,20,14),'jaw':(16,0,0),'uparm_r':(-140,0,-24),'forearm_r':(-30,0,0),'hand_r':(-30,0,0),'uparm_l':(-20,0,40),'leg_r>':(0,0,-.08,10)}),(.58,{'hips@':(.02,-.10,.14),'spine':(30,26,0),'head':(-26,-16,-10),'jaw':(24,0,0),'uparm_r':(-24,0,20),'forearm_r':(20,0,0),'hand_r':(26,0,0),'uparm_l':(30,0,40),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)},'snap'),(.78,{'hips@':(.02,-.10,.12),'spine':(32,34,0),'head':(-26,-16,14),'jaw':(20,0,0),'uparm_r':(0,0,30),'forearm_r':(16,0,0),'leg_l>':(0,0,.24),'leg_r>':(0,0,-.08,14)})],after=lambda P,t,u:giggle(P,t,.6))
    Rf=R3(150,0,25); bk=c.pt('chest',(-.06,.02,-.24)); rel=.62
    def thrown(P,t,u):
        if rel<t<1.38: R,_=P.world('chest'); place(P,'fish',P.point('chest',bk),R@Rf)
        elif t>=1.38: k=ease((t-1.38)/.12); R,_=P.world('chest'); Rh,Ph=P.world('hand_r'); a=P.point('chest',bk); b=Ph+Rh@P.base['fish']; Q=R@Rf; place(P,'fish',a+(b-a)*k,Rh if k>.5 else Q)
        giggle(P,t,.8)
    BK={'spine':(-4,22,0),'head':(0,-20,-14),'uparm_r':(-176,0,14),'forearm_r':(-96,0,0),'hand_r':(-30,0,0)}
    X('atk2',2.1,rel,[(.44,{'hips@':(0,-.03,-.12),'spine':(-20,-34,0),'head':(10,30,0),'uparm_r':(-120,0,-46),'forearm_r':(-66,0,0),'hand_r':(-40,0,0),'uparm_l':(-60,0,20),'leg_l>':(0,.16,.10,-10)}),(.62,{'hips@':(0,-.05,.10),'spine':(24,26,0),'head':(-20,-20,0),'jaw':(26,0,0),'uparm_r':(-80,0,10),'forearm_r':(34,0,0),'hand_r':(20,0,0),'uparm_l':(30,0,30),'leg_l>':(0,0,.22),'leg_r>':(0,0,-.05,14)},'snap'),(.85,{'spine':(18,20,0),'head':(-14,-10,12),'jaw':(26,0,0),'uparm_r':(-50,0,10),'leg_l>':(0,0,.22),'leg_r>':(0,0,-.05,10)}),(1.32,BK),(1.46,BK),(1.75,{'uparm_r':(-90,0,-10)})],ev={'throw':rel},after=thrown)
    def lol(P,t,u): k=ease(t/.5)*(1-ease((t-2.3)/.5)); giggle(P,t,2.2*k,5.); P.rot('spine',22*k*max(0,wave(u*1.5+.1)),0,10*k*wave(u*2)); P.rot('chest',-10*k*max(0,-wave(u*1.5+.1))); P.rot('head',-18*k*max(0,-wave(u*1.5+.1)),0,12*k*wave(u*2,.2)); P.rot('uparm_l',-14*k,0,-46*k+10*k*abs(wave(t*2.5))); P.rot('forearm_l',-46*k); P.rot('uparm_r',-34*k,0,-20*k); P.rot('hand_r',30*k*wave(t*2.5)); P.move('hips',0,.02*k*abs(wave(t*2.5))-.04*k,0)
    X('sig_giggle',2.8,None,[(0,{}),(2.8,{})],ev={'voice':.3},after=lol); return c

# ============================================================= the pink mourners: another tribe, weepers all
def pink(id,name,hp,note,weapon,mass,bi,hk,bk,pal,hs,bones=None,tris=2900):
    """body and wet, long-nosed crying head of the pink tribe. hk = head: w h sn(snout length) sd(droop) nr(nose) er(eye) esp jowl mo; pal = base dark blotch belly nose spot"""
    c=Creature(id,name,'trogs','wandering',hp,note=note,weapon=weapon,mass=mass); c.biped(**bi); hd=c.h('head'); g=dict(w=1.,h=1.,sn=.12,sd=.04,nr=1.,er=.033,esp=.060,jowl=0.,mo=1.,lid=.010); g.update(hk); w,h,sn,dr,nr,er,esp,jo,mo=[g[k] for k in ('w','h','sn','sd','nr','er','esp','jowl','mo')]
    E_=A([esp,.122,.082]); c.face(eye=E_,jaw=((0,.050,-.02),(0,-.015,.115)),mouth=(0,.030,.10),soft=.007); S=[A([0,.090,.070]),A([0,.082-.35*dr,.10+.55*sn]),A([0,.072-dr,.10+sn])]; sdv=unit(S[2]-S[1])
    if g.get('trunk'): c.bone('snout','head',hd+S[0]*.4+S[1]*.6,hd+S[2]+sdv*.03,.045*nr)
    if bones: bones(c,hd)
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.034,.158),(.032*w,.028,.136),(.070*w,-.006,.080)],[.011*mo,.010*mo,.004]),ell(a,(0,.022,.08),(.046*w,.012*mo,.066)),.008)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.105,-.015),(.094*w,.092*h,.108)); d=smin(d,ell(q,(.056*w,.046-.030*jo,.052),(.046*w,.044+.028*jo,.056)),.03); d=smin(d,ell(a,(0,-.002,.052),(.062*w,.032,.090)),.016); d=smin(d,ell(a,(0,-.016,.112),(.030*w,.024,.026)),.014)
            d=smin(d,chain(a,S,[.050*nr,.041*nr,.035*nr],.02),.028); d=smin(d,ell(q,S[2]+[.017*nr,.004,.004],(.028*nr,.028*nr,.024*nr)),.012)
            d=smin(d,chain(q,[(0,.012,.150),(.032*w,.008,.130),(.066*w,-.022,.078)],[.0145,.0135,.008],.01),.007); d=smax(d,-mouth(a),.006); no=S[2]+sdv*.020*nr+[.016*nr,-.010*nr,0]; d=smax(d,-chain(q,[no+sdv*.012,no-sdv*.012],[.0100*nr,.006*nr]),.005)
            d=smin(d,chain(q,[(.014,.178*h**.5,.076),(.048*w,.170*h**.5,.076),(.082*w,.138,.050)],[.013,.012,.007]),.022); d=smax(d,-sd_sphere(q,E_+[.002,-.002,.010],er*.99),.007); l=np.linalg.norm(q-E_,axis=1); d=smin(d,smax(np.abs(l-er*1.10)-.0068,-(q[:,1]-E_[1]-g['lid']+.40*(q[:,0]-E_[0])),.006),.010)
            d=smin(d,smax(np.abs(l-er*1.08)-.0062,(q[:,1]-E_[1]+er*.62),.006),.010); d=smin(d,ell(q,E_+[.004,-er*1.35,-.002],(er*.95,.0125,.020)),.010)
            t=(a-S[0])@unit(S[2]-S[0]); return d+.0022*np.sin(t*250+2*noise3(a*30))*step(.03,.07,t)*step(.05,.10,a[:,2]-.02)*step(0,.03,a[:,1]-.045+dr*step(.05,.2,t)*1.2)
        return local(p,hd+[0,.06,.05+sn*.35],.27+sn*.55,fn)
    c.hands={sd:hand_(c,sd,**hs[sd]) for sd in 'lr'} if hs else None; tb=trog_body(c,**bk); tr=trunk(c,bk.get('w',1),bk.get('belly',0)); sk=lambda p:smin(tb(p),head(p),.03); jt=[c.h(b+s_) for s_ in 'lr' for b in ('forearm_','shin_','foot_','hand_')]
    def pt(p,n,k):
        a=p-hd; hz=np.linalg.norm(a-[0,.05,.08],axis=1)<.30+sn*.6; r=c_skin(p,n,pal[0],pal[1],pal[2],seed=len(id)); r=mix(r,pal[3],step(-.05,.6,n[:,2])*step(.35,.7,p[:,1])*(~hz)*.75); 
        if pal[5]: r=pal[5](p,n,r,hz)
        r=mix(r,pal[4],np.clip(sum(step(.10,.02,np.linalg.norm(p-o,axis=1)) for o in jt),0,1)*.45); r=mix(r,'#8a4a78',vein(p,9,.045,3)*.35); wb=worley(p*52)[0]; r=mix(r,pal[1],step(.30,.12,wb)*.35)
        e=np.linalg.norm(sym(a)-E_,axis=1); r=mix(r,'#b01c30',hz*step(er*1.6,er*1.02,e)*.62); q=sym(a); tear=hz*step(.013,.004,np.abs(q[:,0]-esp-.10*(E_[1]-q[:,1])*w+.005*np.sin(a[:,1]*90)))*(a[:,1]<E_[1]-er*.8)*(a[:,2]>.02)*(a[:,1]>-.05); r=mix(r,mix(pal[0],'#f4d0cc',A([.6]))[0],tear*.65)
        nt=hz*step(.055*nr,.020*nr,np.linalg.norm(a-S[2],axis=1)); r=mix(r,pal[4],nt*.85); no=np.linalg.norm(q-(S[2]+sdv*.020*nr+[.016*nr,-.010*nr,0]),axis=1); r=mix(r,'#3a0c14',hz*step(.0115*nr,.007*nr,no)); m=mouth(a); r=mix(r,'#a8344a',hz*step(.022,.008,m)*.7); r=mix(r,'#480a16',hz*step(.004,-.001,m))
        r=mix(r,'#5a5236',step(.30,.02,p[:,1]+.08*nz(p,9))*.7); return r,np.clip(.42+.3*nz(p,6)+.55*tear+.35*nt,0,1)
    F=[(hd+[0,.06,.09],.17+sn*.2,11)]+([(c.at('hand_l',.6),.11,3),(c.at('hand_r',.6),.11,3)] if hs else [])
    lk=unit(S[2]-S[1]); reg_=lambda p:(lambda a:np.maximum(chain(a,[S[0]*.35+S[1]*.65,S[1],S[2]+lk*.03],[.058*nr,.052*nr,.056*nr],.02),np.where(a[:,2]<.176,.033-a[:,1],-1.)))(p-hd); full=sk; sk=lambda p:np.maximum(full(p),-(reg_(p)+.004))
    c.part('nose',lambda p:np.maximum(head(p),reg_(p)-.004),hd+np.min(S,0)-.09,hd+np.max(S,0)+.09,.0078,460,lambda p,n,k:pt(p,n,k),bones=['head']+(['snout'] if g.get('trunk') else []),jaw=False,dens=1.3)
    c.part('body',sk,(-.95,0,-.50),(.95,bi['H']+.12,.85),.0100 if bi['H']<1.8 else .0108,tris,pt,focus=F,bump=lambda p:.0014*vein(p,9,.09,3)+.0016*np.clip(.5-worley(p*52)[0],0,1))
    look=g.get('look',(.10,.28,1)); ir=g.get('iris','#5c86a8')
    for s_,m in (('l',1),('r',-1)): c.eye(s_,er,iris=ir,white='#e8c0b4',psize=.36,isize=.66,look=(look[0]*m,look[1],look[2]),pos=hd+E_*[m,1,1],veins=.75)
    T=Mesh(); r=np.random.default_rng(int(hp)+len(id))
    for u in np.linspace(-.85,.85,8): x=.056*w*u; z=.148-.055*abs(u)**1.6; y=.012-.022*abs(u)**1.7; T+=tube('x',[(x,y-.002,z-.010),(x*1.03,y+.013+.010*r.random(),z-.008)],[.0050,.0018],4)
    c.mesh('teeth',T.move(*hd),lambda p,n,k:(mix('#d8c88c','#6a4a20',.3+.6*nz(p,60)),.6),rigid='jaw')
    return c,hd,tb,tr,head,mouth,S,E_
def fin_ear(c,sd,hd,at,tip,wd,cols,notch=0.):
    m=1 if sd=='l' else -1; a,b=hd+A(at)*[m,1,1],hd+A(tip)*[m,1,1]; c.bone('ear_'+sd,'head',a,b,.03,spring=(.22,.2,.8),skin=False); L=np.linalg.norm(b-a); R=c_frame(b-a,[m*.25,.1,1.]); X=[m,1,1]
    def f(p):
        q=to_local(p,a,R); u=np.clip(q[:,1]/L,0,1.1); W=wd*np.sin(np.pi*np.clip(u*.78+.16,0,1))**.7*(1-.14*np.abs(np.sin(u*13))*(q[:,2]<0)); d=np.maximum(np.hypot(q[:,2]/np.maximum(W,.004),0)-1,0)*W; e=smax(np.maximum(np.abs(q[:,2])-W,np.abs(q[:,0]-.35*q[:,2]**2/wd*m)-.0065),np.maximum(-q[:,1]-.02,q[:,1]-L),.006)
        if notch: e=smax(e,notch-np.linalg.norm(q-[0,L*.62,-wd],axis=1),.004)
        return smin(e,cap(q,(0,-.03,0),(0,L*.55,0),.015,.006),.012)
    c.part('ear_'+sd,f,np.minimum(a,b)-wd-.03,np.maximum(a,b)+wd+.03,.0062,210,lambda p,n,k:((lambda q:(mix(mix(cols[0],cols[1],step(.2,.9,q[:,1]/L)),cols[2],step(.5,.95,np.abs(np.sin(np.arctan2(q[:,2],q[:,1]+.05)*13)))*.6),.5))(to_local(p,a,R))),bones=['head','ear_'+sd],p=3,flesh=False,dens=1.2)
def drip(c,name,parent,a,L,r0,colr,spring=(.12,.12,1.),z=0.):
    a=A(a,float); c.bone(name,parent,a,a-[0,L,-z],.008,spring=spring,skin=False); c.mesh(name,tube('x',[a+[0,.012,-.006],a-[0,L*.35,-z*.3],a-[0,L*.75,-z*.7],a-[0,L*.92,-z],a-[0,L*1.04,-z]],[r0*.9,r0*.55,r0*.42,r0,r0*.15],5),lambda p,n,k:(mix(colr,'#ffffff',step(.2,.9,n[:,1]+n[:,2]-.6)*.5),1.),bones=[parent,name],p=3)
def crepe(p,n,seed=0,base='#24202a',dust='#5a5460'): r=c_cloth(p,n,base,'#0e0c12',seed); r=mix(r,dust,step(.1,.55,nz(p*[1,.5,1],10,seed+3))*.55); return r*(1+.25*np.sin(p[:,1]*420+3*noise3(p*30)))[:,None]

def pink_snivel():
    """the smallest mourner. Carries the boss himself, carved and painted, on a pole, and hits people with him, and begs his pardon"""
    HS=dict(s=.98,long=1.05,spread=.15); al=.135
    c,hd,tb,tr,head,mouth,S,E_=pink('pink_snivel','Pink Snivel',7,'Smallest of the three weepers. Carries the carved likeness of their murdered boss on a pole.','processional icon',46,dict(H=1.40,head=.23,neck=.075,torso=.46,sh=.160,hip=.088,arm=(.29,.27,.165),hunch=40,neckf=20,stance=7,toeout=-6,ankle=.08,armdown=48,elbow=18,r=.85,ra=.8,rl=.8),
        dict(w=.98,h=1.04,sn=.150,sd=.050,nr=1.22,er=.0385,esp=.061,mo=1.,lid=.016,look=(-.05,.35,1),iris='#6a9ac0'),dict(w=.76,belly=.05,ribs=.7,arm=.66,leg=.72,nk=.055,foot=1.3),('#dc9490','#a85464','#c06a7a','#e6bcaa','#c42c44',None),dict(l=dict(curl=.35,r=.95,claw=.016,**HS),r=dict(curl=.95,r=.95,claw=.014,**HS)),tris=2600)
    fin_ear(c,'l',hd,(.090,.090,-.030),(.180,-.055,-.045),.044,('#e08a90','#b84a62','#8a2c4a')); fin_ear(c,'r',hd,(.090,.090,-.030),(.172,-.065,-.030),.044,('#e08a90','#b84a62','#8a2c4a'),.024)
    N_=hd+S[2]; drip(c,'snot_l','head',N_+[.019,-.030,.012],.150,.0085,'#b8c45a'); drip(c,'snot_r','head',N_+[-.019,-.030,.012],.070,.0075,'#b8c45a')
    # widow's kerchief knotted under the chin, shawl
    def ker(p):
        a=p-hd; q=sym(a); d=np.abs(ell(a,(0,.098,-.028),(.114,.114,.124)))-.0065-.003*np.sin(np.arctan2(a[:,1]-.06,a[:,2]+.03)*13+3*noise3(a*12)); d=smax(d,a[:,2]-.036-.25*(a[:,1]-.1),.005); d=np.maximum(d,.030-a[:,1]-1.2*np.clip(-a[:,2]-.02,0,.2)); d=smin(d,chain(q,[(.108,.060,.005),(.082,-.005,.030),(.018,-.050,.052)],[.0135,.0125,.012]),.012); d=smin(d,ell(a,(0,-.055,.058),(.022,.016,.016)),.01)
        d=smin(d,sd_tri(a,(-.004,-.055,.064),(.050,-.125,.075),(.022,-.150,.075))-.0045,.006); d=smin(d,sd_tri(a,(.004,-.055,.064),(-.022,-.140,.072),(-.050,-.115,.075))-.0045,.006); return smin(d,sd_tri(a,(.085,.060,-.10),(-.085,.060,-.10),(.01,-.135,-.175))-.0055,.02)
    c.part('kerchief',ker,hd+[-.16,-.17,-.22],hd+[.16,.24,.12],.0066,620,lambda p,n,k:((lambda a:(mix(crepe(p,n,1,'#2a2430'),'#a89aa8',(np.linalg.norm((np.stack([np.arctan2(a[:,0],a[:,2]+.03)*.11,a[:,1]],1)+.5)%.034-.017,axis=1)<.0052)*(a[:,1]>.03)*.75),.15))(p-hd)),bones=['head','neck','chest'],p=4,flesh=False,dens=1.2)
    nb=c.h('neck')
    def shawl(p): a=c.loc(p,'chest'); ang=np.arctan2(a[:,0],a[:,2]); d=np.abs(tb(p)-.018-.006*np.sin(ang*11+3*noise3(p*9)))-.006; rr=np.linalg.norm((p-nb)*[1,1,1.1],axis=1); return smax(d,np.maximum(rr-.235-.035*noise3(np.stack([ang*7,ang*0,ang*0],1))-.05*(a[:,2]<0),.050-np.linalg.norm(p-nb-[0,.03,.04],axis=1)),.006)
    c.part('shawl',shawl,nb+[-.32,-.34,-.30],nb+[.32,.14,.30],.0088,620,lambda p,n,k:(mix(crepe(p,n,6,'#3a2c3c','#7a6a74'),'#8a7a50',step(.012,.004,np.abs(np.linalg.norm(p-nb,axis=1)-.205))*.5),.12),bones=['chest','spine','neck','uparm_l','uparm_r'],flesh=False,p=3.5)
    hp=c.h('hips'); c.part('rag',lambda p:skirt(p,hp[2]+.005,hp[1]+.045,hp[1]-.235,.150,.135,.16,9,.07,.006,.07,2),hp+[-.26,-.36,-.26],hp+[.26,.08,.26],.0085,460,lambda p,n,k:(mix(c_cloth(p,n,'#5a4a58','#2c2230',4,dirt='#3a3420'),'#8a7c88',(np.abs(np.sin(p[:,1]*90))>.93)*.5),.12),bones=['hips','thigh_l','thigh_r'],p=2.5,flesh=False)
    # the icon
    o,ax,f_=c.grip('r',s_=HS['s']); q0=o+ax*.70; R=c_frame(ax,f_); wd_=lambda p,n,k:(c_wood(p,n,'#6a4a2c','#2a1a0e',ax,2),.2); c.mesh('pole',tube('x',[o-ax*.42,o-ax*.1,o+ax*.2,o+ax*.56],[.013,.0155,.0145,.014],6),wd_,rigid='hand_r')
    def ico(p):
        a=to_local(p,q0,R); q=sym(a); d=smax(sd_box(a,(0,0,0),(.128,.170,.012),.004),np.where(a[:,1]>.05,np.hypot(a[:,0],a[:,1]-.05)-.150,-9),.004)-.0022*noise3(a*[60,9,60]); fr=np.maximum(np.abs(d+.012)-.0095,np.abs(a[:,2]-.012)-.009); d=np.minimum(d,np.maximum(np.abs(np.maximum(np.abs(a[:,0])-.118,np.where(a[:,1]>.05,np.hypot(a[:,0],a[:,1]-.05)-.138,np.abs(a[:,1])-.160)))-.0095,np.abs(a[:,2]-.010)-.0135))
        d=np.minimum(d,smax(np.abs(np.hypot(a[:,0],a[:,1]-.030)-.092)-.004,np.abs(a[:,2]-.012)-.006,.002)); f=smin(ell(a,(0,.030,.008),(.062,.052,.026)),ell(a,(0,-.010,.010),(.074,.034,.030)),.015); f=smin(f,ell(q,(.036,.060,.018),(.019,.017,.019)),.008); f=smax(f,-chain(q,[(0,-.006,.044),(.040,-.004,.036),(.066,.010,.020)],[.0042,.0042,.0035]),.003); f=smin(f,ell(a,(0,-.090,.004),(.082,.052,.022)),.012)
        f=np.minimum(f,chain(q,[(.032,-.010,.036),(.034,.014,.045)],[.0065,.0015])); 
        for i in range(5): x=(i-2)*.019; f=np.minimum(f,cap(a,(x,.076,.010),(x*1.35,.118-.0012*abs(i-2)**2*4,.012),.0058,.0025))
        return np.minimum(d,f)
    def pi_(p,n,k):
        a=to_local(p,q0,R); q=sym(a); r=c_wood(p,n,'#8a5e34','#3c2412',ax,5,40); bg=(a[:,2]>.009)&(np.abs(a[:,0])<.108); r=np.where(bg[:,None],mix('#7a2a22','#3a120e',.5+nz(p,24)),r); g=np.abs(np.hypot(a[:,0],a[:,1]-.030)-.092)<.0075; r=np.where((g&(a[:,2]>.012))[:,None],col('#d8a840'),r)
        fc=(np.minimum(ell(a,(0,.022,.008),(.080,.068,.034)),ell(q,(.036,.060,.018),(.022,.020,.022)))<.004)&(a[:,2]>.0135); r=np.where(fc[:,None],mix('#c8707a','#8a3c50',.5+nz(p,40)),r); bo=(a[:,1]<-.044)&(np.abs(a[:,0])<.09)&(a[:,2]>.0135); r=np.where(bo[:,None],mix('#2c5a6a','#163440',.5+nz(p,40)),r); r=np.where(((np.abs(q[:,0]-.034)<.0062)&(a[:,1]>-.012)&(a[:,1]<.018)&(a[:,2]>.036))[:,None],col('#e8dcb0'),r); r=np.where(((a[:,1]>.080)&(a[:,2]>.0045)&(np.abs(a[:,0])<.06)&(a[:,1]<.122)&(n@R[:,2]<.95))[:,None],col('#d8a840'),r)
        e=np.linalg.norm(q-[.038,.062,.036],axis=1); r=np.where((e<.0125)[:,None],np.where((e<.0055)[:,None],.03,col('#f0d850')),r); r=mix(r,'#2c0a0a',step(.0055,.003,np.abs(a[:,1]+.006-.25*np.abs(q[:,0])**1.5))*(np.abs(a[:,0])<.066)*(a[:,2]>.02)); return mix(r,'#2a1a10',step(.2,.6,nz(p,30,9))*.35),.45
    B0=[q0+R@A(v) for v in ([-.2,-.21,-.05],[.2,.24,.07],[-.2,.24,-.05],[.2,-.21,.07],[.2,.24,-.05],[-.2,-.21,.07])]; c.part('icon',ico,np.min(B0,0),np.max(B0,0),.0056,860,pi_,rigid='hand_r',flesh=False,dens=1.6)
    G=lambda v:q0+R@A(v); Q=Mesh(); Q+=tube('x',[G([-.145,.075,.022]),G([-.09,.120,.030]),G([-.02,.182,.024]),G([.0,.215,.0])],.020,4,cap=False,flat=.25); Q+=tube('x',[G([-.140,.080,.022]),G([-.150,.0,.028]),G([-.135,-.075,.030])],[.018,.016,.010],4,flat=.25); Q+=tube('x',[G([-.140,.080,.022]),G([-.175,.02,.018]),G([-.185,-.045,.020])],[.018,.014,.010],4,flat=.25); c.mesh('ribbon',Q,lambda p,n,k:(crepe(p,n,2,'#1a161e'),.35),rigid='hand_r')
    K=Mesh()
    for x,hh in ((.070,.045),(.098,.026)): K+=tube('x',[G([x,-.172+.0,.030]),G([x,-.172+hh,.030]),G([x,-.168+hh,.030])],[.0125,.0110,.004],6); K+=tube('x',[G([x,-.170+hh,.030]),G([x+.002,-.158+hh,.031])],.0016,3)
    K+=tube('x',[G([-.10,-.176,.026]),G([.12,-.176,.026])],.010,5); c.mesh('stubs',K,lambda p,n,k:(mix('#d8cca0','#8a7448',step(.0,.4,nz(p,50))),.5),rigid='hand_r')
    c.std_cuts(); st=dict(pose={'hips@':(0,-.05,0),'neck':(-8,0,0),'head':(-16,0,6)},arm_r=(8,14,72),arm_l=(16,8,40),breath=1.8,sway=3,twitch=.8,stride=.30,step=.66,lift=.05,waddle=6,bob=.022,swing=12,lean=8,runlean=18,runstep=.42,look=1.7); aim(c,st,'r',ax,[.10,1,.16]); biped_clips(c,**st); X=acts(c,st)
    def sob(P,t,a=1.): q=abs(wave(t*2.5))**.6*(.55+.45*wave(t*.5)); P.rot('chest',-3*a*q); P.rot('head',-4*a*q,0,0); P.rot('jaw',(4+9*q)*a)
    for k in c.clips:
        if k['name'] in ('idle','walk','run'): [sob(P,i*k['dur']/(k['n']-1),.8 if k['name']=='idle' else .5) for i,P in enumerate(k['fr'])]
    X('atk1',1.2,.60,[(.44,{'hips@':(0,.02,-.07),'spine':(-14,-22,0),'head':(4,16,0),'jaw':(24,0,0),'uparm_r':(-104,0,-10),'forearm_r':(-34,0,0),'uparm_l':(-90,0,-24),'forearm_l':(-50,0,0)}),(.62,{'hips@':(0,-.09,.15),'spine':(30,16,0),'head':(-26,-10,0),'jaw':(30,0,0),'uparm_r':(-44,0,14),'forearm_r':(44,0,0),'hand_r':(24,0,0),'uparm_l':(-34,0,-30),'leg_l>':(0,0,.20),'leg_r>':(0,0,-.05,12)},'snap'),(.82,{'hips@':(0,-.09,.13),'spine':(34,18,0),'head':(-28,-10,10),'uparm_r':(-36,0,16),'forearm_r':(44,0,0),'hand_r':(26,0,0),'leg_l>':(0,0,.20),'leg_r>':(0,0,-.05,12)})])
    X('atk2',1.5,.92,[(.35,{'spine':(-10,0,0),'chest':(-8,0,0),'head':(-22,0,0),'jaw':(18,0,0),'uparm_l':(-16,0,24)}),(.55,{'spine':(-14,0,0),'chest':(-12,0,0),'head':(-30,0,8),'jaw':(26,0,0),'uparm_l':(-20,0,30)}),(.78,{'hips@':(0,0,-.05),'spine':(-18,0,0),'chest':(-16,0,0),'head':(-36,0,-6),'jaw':(30,0,0),'uparm_l':(-24,0,34)}),(.90,{'hips@':(0,-.09,.13),'spine':(34,0,0),'chest':(18,0,0),'head':(4,0,0),'jaw':(6,0,0),'uparm_l':(24,0,30),'uparm_r':(20,0,-20),'leg_r>':(0,0,.16)},'snap'),(1.15,{'hips@':(0,-.09,.10),'spine':(30,0,0),'chest':(14,0,0),'head':(8,10,0),'leg_r>':(0,0,.16)})],ev={'sneeze':.86})
    kiss={'spine':(6,-10,0),'head':(10,-22,-14),'uparm_r':(-28,0,34),'forearm_r':(-30,0,0),'hand_r':(-10,0,0),'uparm_l':(-46,0,-26),'forearm_l':(-40,0,0)}
    X('sig_kiss',3.0,None,[(.6,kiss),(1.0,{**kiss,'head':(22,-26,-14),'jaw':(6,0,0)}),(1.4,{**kiss,'uparm_l':(-66,0,-26),'hand_l':(-20,0,0)}),(1.8,{**kiss,'head':(24,-26,-18),'uparm_l':(-46,0,-30)}),(2.3,{**kiss,'head':(-40,0,0),'jaw':(28,0,0)}),(2.6,{**kiss,'head':(-36,0,10),'jaw':(24,0,0)})],ev={'voice':2.2},after=lambda P,t,u:(sob(P,t,.8),hold(P,'r',(-.045,.50+.03*wave(t*.8),.42),c_frame([0,1,-.12],[.12,0,-1.])@c_frame(ax,f_).T,ease(t/.6)*(1-ease((t-2.5)/.5))))); return c

def pink_dribble():
    """fat, drooling, inconsolable. Drags all the blood of the boss after him in a bag, so that not a drop is lost, and it leaks"""
    HS=dict(s=1.10,long=.80,spread=.16)
    BP=A([.50,.205,-.52])
    c,hd,tb,tr,head,mouth,S,E_=pink('pink_dribble','Pink Dribble',8,'The fat one. Drags a leather bag with the murdered boss\'s blood. Drinks from it when he thinks nobody looks.','bag of blood',142,dict(H=1.62,head=.21,neck=.095,torso=.575,sh=.225,hip=.135,arm=(.31,.29,.17),hunch=18,neckf=10,stance=15,toeout=28,ankle=.09,armdown=46,elbow=16,r=1.0,ra=1.1,rl=1.1),
        dict(w=1.36,h=.92,sn=.070,sd=.006,nr=1.45,er=.0345,esp=.076,jowl=1.2,mo=1.75,lid=.006,look=(.12,.10,1),iris='#7a6a9a'),dict(w=1.22,belly=.33,arm=1.12,leg=1.16,nk=.115,foot=1.1),('#cf6f74','#8c3a50','#b04a68','#e8a898','#c42c48',
        lambda p,n,r,hz:mix(mix(r,'#6a2c54',step(.35,.55,nz(p,13,4)+.25*(n[:,1]>.2))*.75),'#a8a29a',(step(1.40,1.56,p[:,1]+.05*nz(p,16))*(n[:,1]>-.2)+.7*step(.35,.55,nz(p,7,9))*(p[:,1]>1.0))*.80)),dict(l=dict(curl=.95,r=1.35,claw=.014,**HS),r=dict(curl=.42,r=1.35,claw=.016,**HS)),bones=lambda c,hd:c.bone('bag','hips',BP+[0,.16,.02],BP-[0,.18,0],.16,skin=False),tris=3000)
    for s_ in 'lr': fin_ear(c,s_,hd,(.125,.090,-.030),(.225,.010,-.050),.030,('#cf6f74','#8c3a50','#6a1c44'),.014 if s_=='l' else 0)
    drip(c,'drool_l','jaw',hd+[.060,-.004,.128],.20,.0085,'#c8b8a8'); drip(c,'drool_r','jaw',hd+[-.036,.000,.142],.11,.0080,'#c8b8a8'); drip(c,'snot','head',hd+S[2]+[.022,-.034,.014],.05,.009,'#b8c45a')
    tg=[hd+v for v in ([0,.010,.07],[.010,.016,.130],[.018,.010,.168],[.022,-.022,.180],[.022,-.048,.174])]; c.mesh('tongue',tube('x',tg,[.030,.034,.032,.026,.012],7,flat=.45),lambda p,n,k:(mix('#b83a58','#6a1430',.5+nz(p,40)),1.),rigid='jaw')
    # sackcloth bib, black armband
    U=lambda p:np.minimum(tr(p),tb(p)); hp=c.h('hips'); ch=c.h('chest')
    def bib(p): d=np.abs(U(p)-.012-.004*np.sin(p[:,0]*46+3*noise3(p*7)))-.0065; y=p[:,1]; d=smax(d,np.maximum(.05-p[:,2],np.maximum(y-ch[1]-.17+.9*np.abs(p[:,0])**1.3*.6,np.abs(p[:,0])-.150-.25*np.clip(ch[1]+.12-y,0,.3)+.012*noise3(p*30))),.006); return np.maximum(d,hp[1]-.10+.05*noise3(np.stack([p[:,0]*32,p[:,0]*0,p[:,0]*0],1))-y)
    def pb(p,n,k):
        r=c_cloth(p,n,'#a08a5e','#5e4c30',2,3.,dirt='#4c3c24'); r=mix(r,'#560e10',step(-.02,.38,nz(p*[2.2,.5,1],8,3)+1.0*step(.26,.03,np.hypot(p[:,0]*1.2,(p[:,1]-ch[1]-.06)*.6))-.52)*.85); r=mix(r,'#2a2430',(np.abs(p[:,0]+.095)<.036)*(np.abs(p[:,1]-ch[1]+.07)<.040)*.9); return mix(r,'#d8c890',((np.abs(np.abs(p[:,0]+.095)-.036)<.005)|(np.abs(np.abs(p[:,1]-ch[1]+.07)-.040)<.005))*(np.sin(p[:,0]*500+p[:,1]*500)>0)*(np.abs(p[:,0]+.095)<.045)*(np.abs(p[:,1]-ch[1]+.07)<.048)*.8),.14
    c.part('bib',bib,(-.36,hp[1]-.18,.0),(.36,ch[1]+.24,.62),.0092,640,pb,bones=['hips','spine','chest'],p=3.5,flesh=False)
    for m in (1,-1): q=onto(U,[c.pt('chest',v) for v in ((m*.085,.13,.17),(m*.10,.20,.06),(m*.07,.20,-.06),(m*-.02,.14,-.17))],.006); c.mesh(f'bibcord{m}',tube('x',spline(q,9),.0075,4,cap=False),lambda p,n,k:(mix('#7a6238','#2c2010',.5+.5*np.sin(p[:,0]*300+p[:,1]*300)),.15),bones=['chest'])
    a,b=c.h('uparm_r'),c.h('forearm_r'); ua=unit(b-a); c.part('armband',lambda p:smax(np.abs(tb(p)-.010)-.007,np.abs((p-a)@ua-.165+.010*np.sin(p[:,1]*50))-.034,.006),a+ua*.165-.13,a+ua*.165+.13,.0078,200,lambda p,n,k:(crepe(p,n,3,'#1c1820'),.2),bones=['uparm_r'],flesh=False)
    B2=[a+ua*.165+A([-.085,.045,.03]),a+ua*.165+A([-.14,-.02,.05]),a+ua*.165+A([-.13,-.09,.06])]; c.mesh('bandtail',tube('x',B2,[.016,.014,.008],4,flat=.25),lambda p,n,k:(crepe(p,n,3,'#1c1820'),.2),rigid='uparm_r')
    c.part('loin',lambda p:skirt(p,hp[2]+.03,hp[1]-.02,hp[1]-.27,.205,.20,.06,7,.05,.0065,.06,5),hp+[-.32,-.38,-.28],hp+[.32,.06,.34],.0095,420,lambda p,n,k:(c_cloth(p,n,'#4a3e4c','#221a26',7,dirt='#33301c'),.12),bones=['hips','thigh_l','thigh_r'],p=2.5,flesh=False)
    # the bag
    def bag(p):
        q=p-BP; d=ell(q,(0,-.035,0),(.185,.160,.215)); d=smin(d,ell(q,(.02,.02,-.03),(.15,.16,.16)),.05); d=smin(d,chain(q,[(0,.11,.01),(0,.165,.025),(0,.185,.03)],[.085,.034,.036],.02),.035); d=smin(d,smax(np.abs(np.hypot(q[:,0],q[:,2]-.04)-.050-.35*np.clip(q[:,1]-.19,0,.1))-.007+.004*np.sin(np.arctan2(q[:,0],q[:,2]-.04)*9),np.abs(q[:,1]-.215)-.030,.005),.012)
        d=d-.008*np.sin(np.arctan2(q[:,0],q[:,2])*9+2*noise3(q*7))*step(.02,.16,q[:,1]); sm=np.abs(q[:,0]+.03*np.sin(q[:,1]*20)-.02); d=d+.006*step(.010,.0,sm)*(q[:,2]*0+1); return smax(d,-(p[:,1]-.008),.01)
    def pbag(p,n,k):
        q=p-BP; r=c_leather(p,n,'#7a4a34','#2e1610',5); r=mix(r,'#9a5a4a',step(.0,.4,nz(p,6,3))*.5); sm=q[:,0]+.03*np.sin(q[:,1]*20)-.02; st_=(np.abs(sm)<.024)*(np.abs((q[:,1]+q[:,2])%.030-.015)<.0045); r=mix(r,'#d0b880',st_*.9); r=mix(r,'#1a0a08',step(.007,.003,np.abs(sm))*.8); w=np.clip(step(.02,-.12,q[:,1]+.09*nz(p,8,2))+step(.035,.012,np.abs(sm)+.02*nz(p,25)+.04*step(-.05,.1,q[:,1])),0,1); r=mix(r,mix('#6a0a12','#2e0608',.5+nz(p,7,4)),w*.90); return r,.25+.65*w
    c.part('bag',bag,BP-[.25,.21,.28],BP+[.25,.28,.26],.0100,820,pbag,rigid='bag',flesh=False,dens=1.1)
    kn=BP+A([0,.178,.028]); c.mesh('bagtie',Mesh()+ring(kn,[0,1,.1],.044,.0085,9,4)+ring(kn+[0,.012,0],[.1,1,.1],.043,.008,9,4),lambda p,n,k:(mix('#7a6238','#2c2010',.5+.5*np.sin(p[:,0]*400+p[:,2]*400)),.15),rigid='bag')
    gl,gax,gf=c.grip('l',s_=HS['s']); M=Mesh(); M+=tube('x',[gl+gax*.075+[0,-.06,.01],gl+gax*.062,gl,gl-gax*.062],[.010,.0125,.0125,.0125],5); c.mesh('ropehold',M,lambda p,n,k:(mix('#8a7040','#3a2a14',.5+.5*np.sin(((p-gl)@gax)*420)),.15),rigid='hand_l')
    RP=spline([gl-gax*.05,(gl*.7+kn*.3)-[0,.05,0],(gl*.35+kn*.65)-[0,.07,0],kn+[0,.0,.040]],12); c.mesh('rope',tube('x',RP,.0118,5,cap=False),lambda p,n,k:(mix('#8a7040','#3a2a14',.5+.5*np.sin(p@A([200,260,260]))),.15),bones=['hand_l','bag'],p=1.6)
    c.std_cuts(); st=dict(pose={'hips@':(0,-.05,.02),'spine':(-3,0,0),'head':(-8,0,-8)},arm_l=(-14,26,12),arm_r=(10,24,40),breath=2.4,breaths=2,sway=5,twitch=.2,stride=.38,step=1.15,lift=.06,waddle=15,bob=.03,swing=12,lean=9,runlean=15,runstep=.62,limp=.2); biped_clips(c,**st); X=acts(c,st); R0=c.h('bag')
    def gr(P,t=0.,am=0.): place(P,'bag',R0+[0,am*.02*abs(wave(t)),am*.05*wave(t)],R3(-5*am*wave(t),10*am*wave(t*.5),4*am*wave(t,.3)))
    def sob(P,t,a): q=abs(wave(t*1.5)); P.rot('chest',-2.5*a*q); P.rot('jaw',(8+8*q)*a)
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            t=i*k['dur']/(k['n']-1); u=i/(k['n']-1); mv=k['name'] in ('walk','run'); gr(P,u*2,1. if mv else 0.)
            if k['name'] in ('idle','walk','run'): sob(P,u*4/1.5 if 0 else u*round(k['dur']*1.5)/1.5,.8)
    def sling(keys):
        """bag flies on its rope: (time, direction from the hand, rope length, 0=on the ground 1=in the air)"""
        def g(P,t,u):
            i=0
            while i<len(keys)-2 and t>keys[i+1][0]: i+=1
            a,b=keys[i],keys[i+1]; f=ease((t-a[0])/(b[0]-a[0])) if b[0]-a[0]>.2 else lin((t-a[0])/(b[0]-a[0])); d=unit(A(a[1],float)*(1-f)+A(b[1],float)*f); L=a[2]+(b[2]-a[2])*f; w=a[3]+(b[3]-a[3])*f; h=P.point('hand_l',gl); pos=(h+d*L)*w+R0*(1-w); pos[1]=max(pos[1],R0[1]); y=-d; R=c_frame(y,[.2,0,1.] if abs(y[2])<.9 else [0,1,0]); Q=R*w+np.eye(3)*(1-w); U_,_,V_=np.linalg.svd(Q); place(P,'bag',pos,U_@V_)
        return g
    X('atk1',1.7,.80,[(.40,{'hips@':(.03,-.06,-.05),'spine':(4,34,0),'head':(-4,-20,0),'jaw':(10,0,0),'uparm_l':(10,0,16),'uparm_r':(-40,0,-30)}),(.62,{'hips@':(0,.02,-.03),'spine':(-16,10,0),'head':(-6,0,0),'jaw':(28,0,0),'uparm_l':(-150,0,20),'forearm_l':(-20,0,0),'uparm_r':(-60,0,-40)}),(.82,{'hips@':(-.02,-.12,.14),'spine':(32,-14,0),'head':(-26,6,0),'jaw':(34,0,0),'uparm_l':(-44,0,-8),'forearm_l':(-6,0,0),'uparm_r':(20,0,-40),'leg_r>':(0,0,.22),'leg_l>':(0,0,-.08,12)},'lin'),(1.05,{'hips@':(-.02,-.13,.12),'spine':(36,-14,0),'head':(-26,6,0),'jaw':(20,0,0),'uparm_l':(-36,0,-8),'uparm_r':(10,0,-40),'leg_r>':(0,0,.22),'leg_l>':(0,0,-.08,12)})],after=sling([(0,(0,-.5,-1),.50,0),(.30,(.1,-.5,-1),.50,.25),(.50,(.2,-.1,-1),.52,1),(.64,(.05,1,-.35),.54,1),(.74,(0,.6,1),.56,1),(.82,(0,-.55,1),.56,1),(1.05,(0,-.9,.5),.45,1),(1.35,(.8,-.6,-.1),.45,.5),(1.7,(0,-.5,-1),.5,0)]))
    X('atk2',1.35,.66,[(.44,{'hips@':(0,-.02,-.12),'spine':(-20,0,0),'head':(-20,0,0),'jaw':(34,0,0),'uparm_r':(-50,0,-46),'forearm_r':(-20,0,0),'uparm_l':(-10,0,16)}),(.66,{'hips@':(0,-.10,.26),'spine':(22,0,0),'head':(-30,0,0),'jaw':(44,0,0),'uparm_r':(-70,0,14),'forearm_r':(-10,0,0),'leg_r>':(0,0,.34),'leg_l>':(0,0,.05,16)},'snap'),(.80,{'hips@':(0,-.10,.24),'spine':(26,0,0),'head':(-16,12,14),'jaw':(0,0,0),'uparm_r':(-60,0,30),'forearm_r':(-50,0,0),'leg_r>':(0,0,.34),'leg_l>':(0,0,.05,16)},'snap')],after=lambda P,t,u:gr(P))
    dk={'spine':(-14,0,0),'head':(-34,0,0),'jaw':(40,0,0),'uparm_l':(-128,0,-14),'forearm_l':(-56,0,0),'uparm_r':(-60,0,20),'forearm_r':(-96,0,0)}
    X('sig_drink',4.0,None,[(.5,{'spine':(8,40,0),'head':(0,30,0)}),(.9,{'spine':(8,-30,0),'head':(0,-46,0)}),(1.6,dk),(2.0,{**dk,'head':(-30,0,0)}),(2.4,{**dk,'head':(-36,0,4)}),(2.8,dk),(3.3,{'head':(14,-10,0),'uparm_r':(-70,0,34),'forearm_r':(-90,0,0),'jaw':(6,0,0)})],ev={'gulp':1.8},after=sling([(0,(0,-.5,-1),.5,0),(.9,(0,-.5,-1),.5,0),(1.6,(-.55,.22,-.10),.30,1),(2.8,(-.55,.22,-.10),.30,1),(3.4,(.4,-1,-.3),.4,.5),(4.,(0,-.5,-1),.5,0)])); return c

def pink_mope():
    """tall, sagging, slow; the boss's nephew. The club is the boss's own thigh"""
    HS=dict(s=1.22,long=1.05,spread=.14)
    c,hd,tb,tr,head,mouth,S,E_=pink('pink_mope','Pink Mope',8,'Tall and drooping, in an undertaker\'s hat. His club is the thighbone of the boss himself, and he talks to it.','thighbone club',96,dict(H=1.96,head=.23,neck=.13,torso=.66,sh=.205,hip=.105,arm=(.42,.40,.21),hunch=48,neckf=34,stance=6,toeout=12,ankle=.10,armdown=54,elbow=20,r=1.,ra=.95,rl=.95),
        dict(w=.96,h=1.10,sn=.195,sd=.135,nr=1.04,er=.0330,esp=.060,jowl=1.5,mo=.9,lid=-.004,look=(.0,-.05,1),iris='#8a8a5a',trunk=1),dict(w=.98,belly=.05,ribs=.5,arm=.88,leg=.92,nk=.070,foot=1.25,hump=.03),('#b8848c','#74485c','#8c5a78','#d0a8a4','#a02a4c',
        lambda p,n,r,hz:mix(r,'#4a2c48',step(.35,.8,np.sin(p[:,1]*42+p[:,2]*16+3.*noise3(p*7)))*step(.35,-.35,n[:,2])*.60)),dict(l=dict(curl=(.35,.42,.5,.58),r=1.05,claw=.018,**HS),r=dict(curl=.95,r=1.05,claw=.016,**HS)),bones=lambda c,hd:c.bone('crepe','head',hd+[0,.185,-.10],hd+[.03,-.16,-.21],.03,spring=(.15,.15,.8),skin=False),tris=3000)
    for s_ in 'lr': fin_ear(c,s_,hd,(.088,.085,-.025),(.135,-.155,-.010),.036,('#b8848c','#74485c','#4a2440'),.018 if s_=='r' else 0)
    drip(c,'snot','snout',hd+S[2]+[-.018,-.030,.012],.13,.0085,'#b0b460')
    # hat: tall, crushed, with a crepe band that hangs behind
    ho=hd+A([.008,.176,-.022]); HR=R3(-10,0,-9)
    def hat(p):
        a=to_local(p,ho,HR); y=a[:,1]; b=a-np.stack([.045*step(.05,.26,y)-.03*step(.18,.30,y),y*0,-.035*step(.04,.24,y)],1); r=np.hypot(b[:,0],b[:,2]*.94); R=.094+.020*step(.10,.28,y)-.012*np.sin(np.clip(y,0,.3)*36)*step(.05,.12,y); an=np.arctan2(a[:,0],a[:,2]); d=smax(r-R-.004*np.sin(an*5+y*30),np.maximum(-y,y-.265+.35*b[:,0]),.012); d=smax(d,-(r-R+.012)*1. if 0 else -(np.hypot(b[:,0]/.08,(y-.275)/.03)-1)*.03,.008)
        br=np.maximum(np.abs(y+.010-.55*(np.hypot(a[:,0],a[:,2])-.09)*np.cos(an*2)*.8+.006*np.sin(an*5))-.0065,np.hypot(a[:,0]*1.05,a[:,2]*.95)-.158-.008*noise3(np.stack([an*4,an*0,an*0],1))); br=smax(br,.030-np.linalg.norm(a-[.10,-.0,.125],axis=1),.003); d=smin(d,br,.010); return smax(d,-(ell(p-hd,(0,.105,-.015),(.088,.093,.100))),.004)
    c.part('hat',hat,ho+[-.24,-.10,-.24],ho+[.24,.34,.24],.0082,760,lambda p,n,k:((lambda a:(mix(mix(crepe(p,n,4,'#2c2a34','#6a6470'),'#0c0a0e',step(.004,.0,np.abs(a[:,1]-.042)-.026)*.85),'#8a8478',step(.25,.5,nz(p,14,8))*.5*(a[:,1]>.07)),.22))(to_local(p,ho,HR))),rigid='head',flesh=False,dens=1.2)
    a0,a1=c.h('crepe'),c.t('crepe'); c.mesh('crepe',tube('x',spline([ho+HR@A([.0,.05,-.112]),a0+[.0,.02,-.035],a0*.5+a1*.5+[0,.01,-.03],a1,a1+[.03,-.13,.0]],10),[.022,.028,.036,.042,.046,.046,.043,.038,.028,.008],4,flat=.14),lambda p,n,k:(crepe(p,n,7,'#1a161e'),.25),bones=['head','crepe'],p=2.5)
    c.mesh('flower',Mesh()+tube('x',[ho+HR@A([-.095,.0,.045]),ho+HR@A([-.112,.07,.055]),ho+HR@A([-.128,.115,.080]),ho+HR@A([-.120,.105,.108])],[.0035,.003,.003,.003],4)+tube('x',[ho+HR@A([-.120,.112,.102]),ho+HR@A([-.114,.088,.118]),ho+HR@A([-.110,.070,.124])],[.008,.021,.006],6),lambda p,n,k:(np.where((((p-ho)@HR)[:,2]>.098)[:,None],mix('#b8a87a','#6a4a30',.5+nz(p,60)),col('#4a5228')),.2),rigid='head')
    # cape of a mourner over the hump
    nb=c.h('neck'); hp=c.h('hips'); ch=c.pt('chest',(0,.10,0))
    def cape(p):
        a=c.loc(p,'chest'); an=np.arctan2(a[:,0],a[:,2]); d=np.abs(tb(p)-.020-.006*np.sin(an*12+3*noise3(p*8)))-.0065; d=smax(d,np.maximum(np.maximum(np.linalg.norm((p-nb)*[1,1,1],axis=1)-.34-.04*noise3(p*16),.070-np.linalg.norm(p-nb-[0,.05,.05],axis=1)),np.maximum(-.05+.0*an-a[:,1]+.10*noise3(p*18)-.25*(a[:,2]<0),(a[:,2]>0)*(.030-np.abs(a[:,0]))) ),.006)
        s=skirt(p,ch[2]-.09,ch[1]+.05,.48,.235,.165,.42,9,.09,.0065,.16,6,gap=(0,1.45)); return smin(d,s,.02)
    c.part('cape',cape,(-.48,.30,-.75),(.48,nb[1]+.12,.40),.0108,1050,lambda p,n,k:(mix(mix(crepe(p,n,5,'#221e2a','#5c5666'),'#6a3c4c',step(.45,.1,np.abs(np.sin(np.arctan2(p[:,0],p[:,2]-ch[2]+.09)*9)))*.18),'#5a5236',step(.95,.45,p[:,1]+.2*nz(p,7))*.75),.12),bones=['chest','spine','hips','neck','uparm_l','uparm_r'],flesh=False,p=2.5,dens=.9)
    nk_=onto(tb,[nb+[.05,-.02,.09],nb+[-.05,-.02,.09]],.02); c.mesh('clasp',Mesh()+tube('x',[nk_[0]+[.03,.01,-.01],nk_[0],nk_.mean(0)+[0,-.02,.02],nk_[1],nk_[1]+[-.03,.01,-.01]],.0095,5),lambda p,n,k:(c_metal(p,n,'#7a6a48','#3a2a18',.4,2),.5),rigid='chest')
    c.part('loin',lambda p:skirt(p,hp[2]+.01,hp[1]+.05,hp[1]-.36,.178,.155,.15,8,.07,.0065,.10,8),hp+[-.30,-.50,-.28],hp+[.30,.08,.30],.0098,520,lambda p,n,k:(mix(c_cloth(p,n,'#6a5c5a','#322a30',9,dirt='#3a3420'),'#1c1820',(np.abs((p[:,1]-hp[1]+.24)+.02*nz(p,8))<.022)*.9),.12),bones=['hips','thigh_l','thigh_r'],p=2.5,flesh=False)
    # uncle's femur
    o,ax,f_=c.grip('r',s_=HS['s']); q0=o-ax*.16; R=c_frame(ax,f_); L=.98
    def fem(p):
        a=to_local(p,q0,R); q=sym(a); bow=.030*np.sin(np.clip(a[:,1]/L,0,1)*np.pi); b=a-np.stack([bow*0,bow*0,bow],1); d=chain(b,[(0,.02,0),(0,.30,0),(0,.62,0),(0,.86,0)],[.026,.0215,.0255,.036],.02); d=smin(d,ell(sym(b),(.042,.915,-.012),(.046,.052,.056)),.03); d=smax(d,-cap(b,(0,.99,-.02),(0,.88,-.08),.016,.022),.012)
        d=smin(d,sd_sphere(b,(-.052,-.015,.010),.036),.020); d=smin(d,ell(b,(.028,-.012,0),(.026,.036,.028)),.02); 
        for y,z,r in ((.55,.034,.016),(.60,.030,.013),(.40,-.030,.012)): d=smax(d,-ell(b,(.006,y,z),(.020,.006,r)),.004)
        return d-.0012*noise3(b*[90,14,90])
    BX=[q0+R@A(v) for v in ([-.12,-.08,-.10],[.12,1.02,.12],[-.12,1.02,-.10],[.12,-.08,.12],[-.12,-.08,.12],[.12,1.02,-.10])]
    c.part('femur',fem,np.min(BX,0),np.max(BX,0),.0085,620,lambda p,n,k:((lambda a:(mix(mix(mix(c_bone(p,n,4,'#d8c69a','#8a6a40'),'#7a1c1a',step(.55,.95,a[:,1]+.16*nz(p,11))*.72),'#5a1418',step(.05,-.03,a[:,1])*.7),'#3a2418',step(.002,-.004,k.cav)*.5),.35+.4*step(.7,.95,a[:,1])))(to_local(p,q0,R))),rigid='hand_r',flesh=False,dens=1.2)
    Q=Mesh(); G=lambda v:q0+R@A(v)
    for i in range(4): Q+=ring(G([0,.275+.017*i,.018]),ax+A([.08*(-1)**i,0,0]),.0275,.0078,8,4)
    Q+=tube('x',[G([.02,.31,.04]),G([.05,.27,.075]),G([.06,.18,.085]),G([.055,.10,.080])],[.016,.017,.015,.006],4,flat=.25); Q+=tube('x',[G([-.02,.31,.04]),G([-.045,.25,.08]),G([-.05,.19,.09])],[.016,.016,.008],4,flat=.25); c.mesh('bow',Q,lambda p,n,k:(crepe(p,n,2,'#1a161e'),.3),rigid='hand_r')
    c.std_cuts(); st=dict(pose={'hips@':(0,-.06,-.02),'neck':(6,0,0),'head':(4,0,-6)},arm_r=(4,14,122),arm_l=(16,4,6),breath=2.6,breaths=1,sway=5,twitch=0,stride=.58,step=1.55,lift=.07,waddle=5,bob=.03,swing=9,lean=5,runlean=16,runstep=.80,look=.6); biped_clips(c,**st); X=acts(c,st)
    for k in c.clips:
        if k['name'] in ('idle','walk','run'): [P.rot('snout',5*wave(i/(k['n']-1)*2),7*wave(i/(k['n']-1),.2),0) for i,P in enumerate(k['fr'])]
    X('atk1',1.6,.74,[(.55,{'hips@':(0,.03,-.10),'spine':(-24,-18,0),'neck':(-14,0,0),'head':(-14,10,0),'jaw':(14,0,0),'snout':(-30,0,0),'uparm_r':(-138,0,-12),'forearm_r':(44,0,0),'uparm_l':(-120,0,-16),'forearm_l':(-46,0,0)}),(.76,{'hips@':(0,-.16,.20),'spine':(34,12,0),'neck':(-10,0,0),'head':(-26,-6,0),'jaw':(24,0,0),'snout':(20,0,0),'uparm_r':(-34,0,16),'forearm_r':(96,0,0),'hand_r':(10,0,0),'uparm_l':(-40,0,-26),'forearm_l':(-14,0,0),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.08,12)},'snap'),(1.05,{'hips@':(0,-.16,.18),'spine':(38,12,0),'neck':(-10,0,0),'head':(-24,-6,0),'snout':(-10,0,0),'uparm_r':(-28,0,16),'forearm_r':(98,0,0),'hand_r':(12,0,0),'uparm_l':(-34,0,-20),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.08,12)})])
    X('atk2',1.35,.62,[(.44,{'hips@':(-.04,-.04,-.05),'spine':(0,-46,0),'head':(0,34,0),'uparm_r':(-30,0,-62),'forearm_r':(60,0,0),'uparm_l':(-30,0,20)}),(.64,{'hips@':(.05,-.09,.12),'spine':(14,50,0),'head':(-10,-36,0),'jaw':(16,0,0),'snout':(0,-26,0),'uparm_r':(-66,0,34),'forearm_r':(92,0,0),'uparm_l':(20,0,30),'leg_r>':(0,0,.22),'leg_l>':(0,0,-.05,8)},'snap'),(.86,{'hips@':(.05,-.09,.10),'spine':(16,60,0),'head':(-10,-36,0),'snout':(0,20,0),'uparm_r':(-56,0,46),'forearm_r':(88,0,0),'uparm_l':(16,0,30),'leg_r>':(0,0,.22),'leg_l>':(0,0,-.05,8)})])
    mo_={'hips@':(0,-.06,0),'spine':(8,0,0),'neck':(6,0,0),'head':(14,-12,-10),'uparm_r':(-40,0,30),'forearm_r':(52,0,0),'uparm_l':(-66,0,-26),'forearm_l':(-40,0,0)}; hw={**mo_,'spine':(-14,0,0),'neck':(-24,0,0),'head':(-34,0,0),'jaw':(30,0,0),'snout':(-46,0,0)}
    X('sig_mourn',4.2,None,[(.7,mo_),(1.2,{**mo_,'uparm_l':(-50,0,-30),'head':(16,-16,-14)}),(1.7,{**mo_,'uparm_l':(-72,0,-24)}),(2.1,hw),(2.5,{**hw,'snout':(-60,14,0),'jaw':(36,0,0)}),(2.9,{**hw,'snout':(-50,-14,0)}),(3.4,{**mo_,'uparm_l':(-64,0,20),'forearm_l':(-100,0,0),'head':(22,0,0)})],ev={'voice':2.05},after=lambda P,t,u:P.rot('chest',-3*abs(wave(t*2.2)))); return c
ALL=[old_gregg,nancy_fingers,tomfool,pink_snivel,pink_dribble,pink_mope]
