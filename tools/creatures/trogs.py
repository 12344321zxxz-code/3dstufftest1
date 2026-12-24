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
    c.biped(H=1.60,head=.21,neck=.05,torso=.60,sh=.205,hip=.120,arm=(.33,.31,.18),hunch=26,neckf=16,stance=16,toeout=38,ankle=.09,armdown=46,elbow=20,r=1.1,ra=.95,rl=1.); hd=c.h('head'); W=1.10; B_=.20
    c.face(eye=(.085,.150,.052),jaw=((0,.050,-.03),(0,-.030,.155)),mouth=(0,.040,.12),soft=.008); HS=dict(s=1.12,long=.95,spread=.17,fingers=4)
    CP={'cap_l':([.055,.215,-.035],[.27,.215,-.05]),'cap_r':([-.055,.215,-.035],[-.255,.245,-.02]),'cap_c':([0,.225,-.060],[.04,.37,-.24])}
    for n,(a,b) in CP.items(): c.bone(n,'head',hd+a,hd+b,.045,spring=(.30,.22,.55),skin=False)
    c.bone('tongue','jaw',hd+[.030,.030,.14],hd+[.066,-.10,.190],.02,spring=(.25,.2,.8),skin=False)
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.012,.200),(.060,.022,.180),(.115,.048,.118),(.142,.082,.045)],[.017,.016,.012,.006]),ell(a,(0,.020,.09),(.110,.016,.110)),.012)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.085,-.01),(.140,.095,.130)); d=smin(d,ell(a,(0,.062,.085),(.128,.052,.098)),.04); d=smin(d,ell(a,(0,-.008,.055),(.132,.044,.132)),.012); d=smin(d,ell(q,(.085,.140,.036),(.054,.052,.050)),.022); d=smin(d,ell(q,(.128,.070,.050),(.030,.034,.036)),.02)
            d=smin(d,chain(q,[(0,.036,.196),(.062,.045,.176),(.120,.070,.112),(.146,.098,.040)],[.0125,.012,.010,.006],.01),.008); d=smin(d,chain(q,[(0,-.012,.192),(.062,-.004,.172),(.116,.026,.110)],[.0150,.014,.010],.01),.008); d=smax(d,-mouth(a),.007)
            d=smax(d,-sd_sphere(q,(.020,.082,.176),.0075),.006); e=A([.085,.150,.052]); d=smax(d,-sd_sphere(q,e+[.002,.006,.010],.040),.008); l=np.linalg.norm(q-e,axis=1); lh=np.where(a[:,0]>0,.024,.002); d=smin(d,smax(np.abs(l-.0425)-.0042,-(q[:,1]-e[1]-lh+.22*(q[:,0]-e[0])),.004),.006)
            d=smin(d,smax(np.abs(l-.0425)-.0038,(q[:,1]-e[1]+.026),.004),.006); w=worley(a*30)[0]; return d-.0055*np.clip(.5-w,0,1)*step(-.02,.10,a[:,1])
        return local(p,hd+[0,.06,.03],.32,fn)
    S_=HS['s']; c.hands={'l':hand_(c,'l',curl=.45,r=1.1,claw=.026,web=True,**HS),'r':hand_(c,'r',curl=.92,r=1.1,claw=.022,**HS)}
    tb=trog_body(c,w=W,belly=B_,arm=.86,leg=.98,nk=.10,foot=1.25); tr=trunk(c,W,B_); sk=lambda p:smin(tb(p),head(p),.035)
    def pt(p,n,k):
        a=p-hd; hz=np.linalg.norm(a-[0,.06,.03],axis=1)<.30; wt=worley(p*24+.4*noise3(p*9)[:,None]); r=mix(c_skin(p,n,'#9a8f36','#565a22',seed=2),'#cdb552',step(.32,.10,wt[0])*.75); r=mix(r,'#1f2114',step(.14,.24,nz(p,8,6))*.85)
        bl=step(.05,.55,n[:,2]+.25*(tr(p)<.03)-.35*hz)*step(.30,.42,p[:,1])*(np.minimum(tr(p),head(p))<.05); bl=np.maximum(bl,hz*step(.012,-.02,a[:,1])*step(-.3,.1,n[:,2]-n[:,1])); o=mix('#e0641c','#b8300f',.5+nz(p,7,3)); o=mix(o,'#17140f',step(.02,.10,nz(p,9.5,11))); r=mix(r,o,bl)
        m=mouth(a); r=mix(r,'#7a4a34',hz*step(.020,.008,m)*.7); r=mix(r,'#5a0e18',hz*step(.004,-.001,m)*(a[:,2]>-.02)); e=np.linalg.norm(sym(a)-[.085,.150,.052],axis=1); r=mix(r,'#c08a30',hz*step(.054,.044,e)*.6); r=mix(r,'#4c5226',step(.30,.03,p[:,1])*.5); d_=step(.35,.8,noise3(p*[50,3.4,50]+4)); return r*(1-.25*d_)[:,None],.45+.4*d_
    c.part('body',sk,(-.85,0,-.45),(.85,1.66,.70),.0105,3000,pt,focus=[(hd+[0,.06,.07],.21,9),(c.at('hand_l',.6),.12,3),(c.at('hand_r',.6),.12,3)],bump=lambda p:.0035*np.clip(.55-worley(p*24+.4*noise3(p*9)[:,None])[0],0,1)*1.6)
    c.eye('l',.0405,iris='#e8a018',white='#d6c492',pupil='goat',psize=.22,isize=.60,glow=.06,look=(.62,.28,1),pos=hd+[.085,.150,.052]); c.eye('r',.0405,iris='#e8a018',white='#d6c492',pupil='goat',psize=.44,isize=.72,glow=.06,look=(.28,-.30,1),pos=hd+[-.085,.150,.052])
    T=Mesh()
    for x,h,w in ((-.090,.030,.012),(-.045,.026,.013),(.012,.034,.014),(.078,.022,.011)): z=.186-7.*x*x; T+=tube('x',[(x,.042+2.2*x*x,z-.010),(x*1.02,.042+2.2*x*x-h*.6,z-.004),(x*1.03,.042+2.2*x*x-h,z-.008)],[w*.62,w*.72,w*.45],5)
    c.mesh('teeth_up',T.move(*hd),lambda p,n,k:(mix('#c8a850','#4a3010',step(.0,.4,nz(p,50))),.6),rigid='head'); T=Mesh()
    for x,h,w in ((-.066,.030,.012),(-.020,.020,.012),(.098,.026,.010)): z=.180-6.*x*x; T+=tube('x',[(x,-.006+2.4*x*x,z-.012),(x*1.03,-.006+2.4*x*x+h,z-.008)],[w*.7,w*.42],5)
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
    c.part('cap',cap_,hd+[-.32,.06,-.32],hd+[.34,.45,.12],.0078,1050,pc,bones=['head','cap_l','cap_r','cap_c'],p=5,flesh=False,dens=1.35,focus=[(cc+[0,.09,.05],.1,2)])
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
    for j,i in enumerate((8,11,14,17,20,23)): g=unit(cs[i]-c.pt('chest',(0,.05,-.06))); HD.append((cs[i]+g*.014-[0,.040,0],unit([.35*(-1)**j*.6,-1,.42*g[2]+.15]),unit(np.cross([0,1,0.],g)+g*.25*(-1)**j),(.25,.29,.24,.31,.26,.24)[j],j))
    def heads(p):
        d=np.full(len(p),9.)
        for o,dr,up,L,j in HD: f=fish(p,o-dr*L*.18,dr,up,L,1.8); d=np.minimum(d,smax(f,-((p-o)@dr)-.004+.008*noise3(p*70),.003))
        return d
    FC=[('#2c4a5a','#b4bcb0','#e0dcc8'),('#4a4a1c','#b09a44','#d8cc98'),('#5a2c34','#c49088','#e6d2c0')]
    def phd(p,n,k):
        D=np.stack([fish(p,o-dr*L*.18,dr,up,L,1.8) for o,dr,up,L,j in HD],1).argmin(1); r=np.zeros((len(p),3)); 
        for i,(o,dr,up,L,j) in enumerate(HD): q=c_fish(p,o-dr*L*.18,dr,up,L,*FC[j%3],j); q=mix(q,'#8c1a1a',step(.016,.004,(p-o)@dr)); r=np.where((D==i)[:,None],q,r)
        return r,.7
    lo=A([o for o,*_ in HD]); c.part('fishheads',heads,lo.min(0)-.12,lo.max(0)+.12,.0062,760,phd,rigid='chest',flesh=False,dens=1.5)
    # creel on the back
    co=c.pt('chest',(0,.0,-.245)); CR=c.frame('chest')[1]@R3(-22,0,8); 
    def creel(p):
        q=to_local(p,co,CR); a=np.arctan2(q[:,0],q[:,2]); r=np.hypot(q[:,0]/1.15,q[:,2]/.82); R_=.115+.10*np.clip(q[:,1]+.17,0,.4)-.05*np.clip(q[:,1]-.08,0,1); w=.004*np.sin(a*14)*np.sign(np.sin(q[:,1]*150)); d=smax(smax(r-R_-w,np.abs(q[:,1])-.18,.008),-smax(r-R_+.014,-(q[:,1]+.11),.004),.004); return smin(d,np.maximum(np.abs(r-R_-.002)-.010,np.abs(q[:,1]-.178)-.010),.004)
    c.part('creel',creel,co-.30,co+.30,.0088,560,lambda p,n,k:((lambda q:(mix(mix('#a07a40','#3a2612',step(-.3,.6,np.sin(np.arctan2(q[:,0],q[:,2])*28)*np.sign(np.sin(q[:,1]*150))*.6+.5*np.cos(q[:,1]*300))),'#3c4420',step(-.02,-.16,q[:,1]+.06*nz(p,14))*.6),.2))(to_local(p,co,CR))),rigid='chest',flesh=False,dens=.9)
    FB=[(co+CR@A(o),CR@unit(A(d)),CR@unit(A(u)),L,j) for o,d,u,L,j in (([.05,.13,.01],[.22,-1,.1],[1,0,.5],.42,0),([-.055,.15,.02],[-.34,-1,-.1],[.3,0,1],.46,2),([.0,.16,-.045],[.05,-1,-.25],[1,.1,-.6],.40,1),([-.02,.20,.03],[.5,.9,.3],[-.6,1,.2],.34,1))]
    def fb(p): return np.min([fish(p,*q[:4]) for q in FB],0)
    def pfb(p,n,k):
        D=np.stack([fish(p,*q[:4]) for q in FB],1).argmin(1); r=np.zeros((len(p),3))
        for i,q in enumerate(FB): r=np.where((D==i)[:,None],c_fish(p,*q[:4],*FC[q[4]],i+20),r)
        return r,.7
    c.part('fish_in_creel',lambda p:smax(fb(p),-(to_local(p,co,CR)[:,1]+.02),.003),co-.32,co+[.36,.52,.36],.0078,520,pfb,rigid='chest',flesh=False,dens=1.2)
    st_=[onto(U,[c.pt('chest',v) for v in ((m*.12,-.10,-.16),(m*.15,.05,-.15),(m*.150,.19,-.06),(m*.135,.17,.08),(m*.150,.02,.12),(m*.215,-.09,.03),(m*.15,-.14,-.12))],.007) for m in (1,-1)]
    for i,q in enumerate(st_): c.mesh(f'strap{i}',tube('x',spline(q,14),.017,4,cap=False,flat=.35),lambda p,n,k:(c_leather(p,n,'#5a3a22','#1e120a',4),.35),bones=['chest','spine'],p=4)
    # the fish he fights with, held by the tail
    o,ax,f_=c.grip('r',s_=S_); L=.56; dF=unit(ax+f_*.10); fo=o+dF*L*.44; c.bone('fish','hand_r',o,o+dF*L*.8,.03,skin=False); up=unit(np.cross(dF,[1,0,.2]))
    c.part('fish',lambda p:fish(p,fo,dF,up,L,1.5),fo-.36,fo+.36,.0085,460,lambda p,n,k:(mix(c_fish(p,fo,dF,up,L,'#3a5a3a','#9fae98','#d8d6b0',33),'#4a5a1c',step(.05,.35,nz(p,10,2))*.65),.75),rigid='fish',flesh=False,dens=1.5)
    c.mesh('fishribs',sum((tube('x',[fo+dF*z+up*-.012,fo+dF*z-up*.034+np.cross(dF,up)*.040,fo+dF*z-up*.056+np.cross(dF,up)*.022],[.0035,.003,.001],3) for z in (.0,.024,.048,.072)),Mesh()),bc,rigid='fish')
    # one stolen striped stocking, short breeches of net
    kn,an=c.h('shin_l'),c.h('foot_l'); u=unit(an-kn)
    def stock(p): t=(p-kn)@u; Ln=np.linalg.norm(an-kn); d=chain(p,[kn+u*.05,kn+(an-kn)*.35-[0,0,.022],an+[0,.012,0]],[.066,.071,.048],.02)-.003*np.sin(t*70+3*noise3(p*14)); return smax(d,np.maximum(.05+.02*noise3(p*18)-t,t-Ln+.015),.006)
    c.part('stocking',stock,np.minimum(kn,an)-.11,np.maximum(kn,an)+.11,.0085,300,lambda p,n,k:(mix(mix(np.where((np.sin(((p-kn)@u)*115+.6*nz(p,8))>0)[:,None],col('#a82a26'),col('#d8c89c')),'#4a4426',step(.0,.5,nz(p,8,2)+.35*step(.25,.40,(p-kn)@u))*.8),'#2a1a14',k.cav*0+.15*(nz(p,120)>.2)),.12),bones=['shin_l','thigh_l','foot_l'],flesh=False)
    hip=c.h('hips'); U2=lambda p:smin(tr(p),np.minimum(*[chain(p,[c.h('thigh_'+s_),c.at('thigh_'+s_,.45),c.h('shin_'+s_)],[.108,.100,.066],.02) for s_ in 'lr']),.05)
    def br(p): y=p[:,1]-hip[1]; h=.035-.55*np.clip(p[:,2]-hip[2],0,.2); d=np.abs(U2(p)-.012)-.007-.004*np.sin(np.arctan2(p[:,0],p[:,2])*16+4*noise3(p*8)); th=(p-c.h('thigh_l'))@unit(c.h('shin_l')-c.h('thigh_l')); return smax(d,np.maximum(y-h,-(y+.21+.045*noise3(np.stack([p[:,0]*26,p[:,1]*0,p[:,2]*26],1)))),.006)
    c.part('breeches',br,hip+[-.34,-.36,-.30],hip+[.34,.10,.36],.009,640,lambda p,n,k:(mix(mix(np.where((p[:,0]>.0)[:,None],col('#5a3c6a'),col('#a88a2c')),'#1e1810',.6*np.clip(nz(p,9,3)+.35,0,1)),'#d8c48a',(np.abs(p[:,0])<.004)*(np.sin(p[:,1]*400)>0)*.9)*(1+.12*nz(p,120))[:,None],.12),bones=['hips','spine','thigh_l','thigh_r'],flesh=False,p=4)
    c.std_cuts(); st=dict(pose={'hips@':(0,-.07,-.01),'neck':(-6,0,0),'head':(-20,0,-10)},arm_l=(12,26,54),arm_r=(22,16,58),breath=.6,sway=6,twitch=.6,stride=.46,step=.80,lift=.17,waddle=13,bob=.05,swing=30,lean=-2,runlean=8,runstep=.46,look=1.5,limp=.1); biped_clips(c,**st); X=acts(c,st)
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
ALL=[old_gregg,nancy_fingers,tomfool]
