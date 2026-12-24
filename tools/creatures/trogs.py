"""Troglodytes of areas 16-17 and the pink ones who look for Old Gregg."""
from creatures.anim import *
def trog_body(c,w=1.,belly=.0,ribs=0.,arm=1.,leg=1.,hump=0.):
    """long-armed river ape-fish: slab chest, short bowed legs, webbed claws"""
    J=c.h; B=c.frame
    def f(p):
        q=sym(p); oc,Rc=B('chest'); oh,Rh=B('hips'); a=to_local(q,oc,Rc); b=to_local(q,oh,Rh); os_,Rs=B('spine'); m=to_local(q,os_,Rs)
        d=ell(a,(0,.07,-.005),(.205*w,.17,.135*w)); d=smin(d,ell(a,(.085*w,.085,.075*w),(.092*w,.075,.055)),.03); d=smin(d,ell(m,(0,.06,.03+.5*belly),(.165*w+.25*belly,.16+.3*belly,.115*w+.62*belly)),.05); d=smin(d,ell(b,(0,.02,.0),(.150*w,.105,.115*w)),.05)
        d=smin(d,ell(a,(0,.17,-.075),(.16*w,.10+hump,.09+hump)),.05); d=smin(d,cap(q,J('neck')-A([0,.03,0]),c.t('neck')+A([0,.02,.02]),.095*w,.085),.05)                        # neck is a slab
        sh,el,wr=J('uparm_l'),J('forearm_l'),J('hand_l'); u=el-sh; v=wr-el
        d=smin(d,ell(q,sh+A([.0,.012,0]),A([.088,.080,.078])*arm),.04); d=smin(d,chain(q,[sh,sh+u*.45+[0,.012,.0],el],A([.066,.066,.044])*arm,.02),.03); d=smin(d,chain(q,[el,el+v*.32,wr],A([.047,.058,.031])*arm,.02),.02)
        hi,kn,an=J('thigh_l'),J('shin_l'),J('foot_l'); g=kn-hi; s=an-kn; d=smin(d,chain(q,[hi+[.01,0,0],hi+g*.4+[.012,0,.012],kn],A([.098,.092,.058])*leg,.02),.04); d=smin(d,chain(q,[kn,kn+s*.35-[0,0,.022],an],A([.058,.062,.036])*leg,.02),.02)
        if ribs: r=a[:,1]*95-a[:,0]*22; d=d+ribs*.0075*(np.sin(r)*.5)*step(.03,.08,a[:,0])*step(.19,.12,np.abs(a[:,1]))
        x=q[:,0]; d=d-.012*np.exp(-(x/.016)**2)*step(.0,.05,-a[:,2])*(.55+.45*np.sin(a[:,1]*105))                                                                                    # knobs of the spine
        return d
    def full(p):
        d=trog_mem(p,f); 
        for sd,m in (('l',1),('r',-1)): d=smin(d,c.hands[sd](p),.02); d=smin(d,foot_sdf(p,J('foot_'+sd),(c.t('foot_'+sd)-J('foot_'+sd))[[0,2]],'claw',1.05*leg,.045),.02)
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
ALL=[old_gregg]
