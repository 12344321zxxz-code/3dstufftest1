"""The Mutagenic Ogre of area 25 and the four captives he breathes on."""
from creatures.anim import *
from creatures.trogs import onto,hold,skirt,vein,axrot,hand_,c_frame,ring,place,acts,drip,finger_pts
IRON=lambda p,n,k:(c_metal(p,n,'#6a6660','#6e3a1a',.5,3),.5)
def links(P,R=.030,r=.0075,seg=3):
    """an iron chain along a polyline"""
    P=A(P,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(2,int(s[-1]/(R*1.45))); g=lambda q:A([np.interp(q,s,P[:,i]) for i in range(3)]); M=Mesh()
    for i in range(n):
        a,b=g(s[-1]*i/n),g(s[-1]*(i+1)/n); m=(a+b)/2; d=unit(b-a); x=unit(np.cross(d,[.12,1,.25] if abs(d[1])<.8 else [1,.1,.2])); x=x if i%2 else np.cross(d,x); h=R*1.05; w=R*.55; M+=tube('x',[m-d*h,m+x*w,m+d*h,m-x*w,m-d*h],r,seg,cap=False)
    return M
def near(p,d,lim,fn):
    """blend in fine things only where the skin is close"""
    i=np.where(np.abs(d)<lim)[0]; d=d.copy()
    if len(i): d[i]=fn(p[i],d[i])
    return d
def pust(p,d,PU):
    def f(q,e):
        g=np.min([np.linalg.norm(q-o,axis=1)-r for o,r in PU],0); return smin(e,g,.012)
    return near(p,d,.11,f)
def pust_paint(p,r,PU,glow=.10,head='#e2d684'):
    """red halo, tight orange skin, a ripe pale top (away from the body) that shines a little"""
    O=A([v for v,_ in PU]); S=A([v for _,v in PU]); G=A([g for g in PUST_N[id(PU)]]) if id(PU) in PUST_N else None; D=np.linalg.norm(p[None]-O[:,None],axis=2)/S[:,None]; I=D.argmin(0); d=D.min(0); r=mix(r,'#8e2434',step(2.1,1.1,d)*.8); w=(d<1.25)
    v=unit_(p-O[I]); t=np.einsum('ij,ij->i',v,G[I])+.12*nz(p,34); c=ramp_(t); return np.where(w[:,None],c,r),w,np.where(w,glow*step(.45,.95,t),0.)
def ramp_(t): c=mix('#8e3038','#b8683c',step(-.2,.35,t)); c=mix(c,'#c89a50',step(.25,.6,t)); return mix(c,'#ece4a4',step(.62,.95,t))
PUST_N={}
def normals(f,PU): P=A([o for o,_ in PU]); g=np.stack([f(P+A(e)*2e-3)-f(P-A(e)*2e-3) for e in np.eye(3)],1); PUST_N[id(PU)]=unit_(g); return PU
def unit_(v): return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
def ogre():
    """two metres eighty of regret. Sleeps, sings, whittles birds, breathes change on whatever he is given to keep"""
    c=Creature('ogre','the Mutagenic Ogre','trogs','a25',32,note='Gaoler of the troglodytes. His breath changes what it touches. Whittles birds and cannot say why.',weapon='tree trunk with gnome boots',mass=520)
    c.biped(H=2.80,head=.36,neck=.15,torso=1.24,sh=.49,hip=.275,arm=(.64,.60,.36),hunch=40,neckf=26,stance=10,toeout=24,ankle=.14,armdown=50,elbow=20,r=1.9,ra=2.1,rl=1.8); hd=c.h('head'); J=c.h; B=c.frame
    c.face(eye=None,jaw=((0,.070,-.03),(0,-.04,.21)),mouth=(0,.030,.17),soft=.012); EL,ER=A([.095,.190,.108]),A([-.086,.178,.150]); c.bone('eye_l','head',hd+EL,hd+EL+[0,0,.03],.02,skin=False); c.bone('eye_r','head',hd+ER,hd+ER+[0,0,.03],.02,skin=False)
    for n,a,b in (('horn_r',(-.13,.29,-.04),(-.44,.58,.03)),('horn_l',(.13,.29,-.04),(.41,.10,.02))): c.bone(n,'head',hd+a,hd+b,.06,skin=False)
    nk=J('neck'); 
    SAC=dict(sac_l=(.205,-.085,.045,.115),sac_r=(-.195,-.095,.060,.105),sac_c=(.02,-.185,.150,.120))
    for n,(x,y,z,r) in SAC.items(): c.bone(n,'neck',hd+[x*.7,y,z*.7],hd+[x*1.4,y,z*1.4],r,skin=False)
    f0=c.pt('chest',(.375,.03,.10)); f1=f0+[.15,-.045,.10]; f2=f1+[.015,.115,.12]; f3=f2+[-.05,.075,.045]; c.bone('runt1','chest',f0,f1,.045,skin=False); c.bone('runt2','runt1',f1,f2,.04,skin=False); c.bone('runt3','runt2',f2,f3,.03,skin=False)
    HS=dict(l=dict(s=1.80,curl=(.30,.36,.42,.5,.6),r=1.45,claw=.024,spread=.15,fingers=5,long=.95),r=dict(s=2.0,curl=.86,r=1.42,claw=.024,spread=.12,fingers=4,long=1.02)); H_={s:hand_(c,s,**HS[s]) for s in 'lr'}
    def bare(p):
        q=sym(p); a,b,m=to_local(p,*B('chest')),to_local(p,*B('hips')),to_local(p,*B('spine')); sa=sym(a)
        d=ell(a,(0,.20,-.01),(.45,.34,.27)); d=smin(d,ell(sa,(.185,.115,.18),(.185,.150,.115)),.05); d=smin(d,ell(m,(0,.10,.23),(.47,.44,.42)),.09); d=smin(d,ell(b,(0,.10,.27),(.42,.25,.33)),.07); d=smin(d,ell(b,(0,.03,-.01),(.34,.21,.24)),.08); d=smin(d,ell(sym(b),(.125,-.07,-.13),(.15,.16,.14)),.05)
        d=smin(d,ell(a,(-.07,.36,-.19),(.34,.21,.20)),.09); d=smin(d,cap(p,nk-A([0,.07,.02]),c.t('neck')+A([0,.02,.02]),.20,.165),.09); d=smin(d,ell(m,(0,.02,.64),(.055,.06,.045)),.03)
        for sd,g in (('l',1.),('r',1.17)):
            sh,el,wr=J('uparm_'+sd),J('forearm_'+sd),J('hand_'+sd); u=el-sh; v=wr-el; d=smin(d,ell(p,sh+A([.0,.02,0]),A([.170,.160,.158])*g),.07); d=smin(d,chain(p,[sh,sh+u*.45+A([0,.02,.01]),el],A([.132,.138,.092])*g,.03),.05); d=smin(d,chain(p,[el,el+v*.33,wr],A([.096,.124,.068])*g,.03),.03)
        hi,kn,an=J('thigh_l'),J('shin_l'),J('foot_l'); g=kn-hi; s=an-kn; d=smin(d,chain(q,[hi+[.02,0,0],hi+g*.4+[.02,0,.03],kn],[.215,.205,.135],.03),.06); d=smin(d,chain(q,[kn,kn+s*.35-[0,0,.04],an],[.135,.150,.095],.03),.04); d=smin(d,ell(q,kn+[0,.01,.05],(.075,.085,.07)),.03)
        return d-.010*np.sin(m[:,1]*30+1.5*np.abs(m[:,0])*6)*step(.18,.34,m[:,2])*step(.30,.0,np.abs(m[:,1]-.12))
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.030,.262),(.075,.028,.222),(.150,.012,.110)],[.015,.015,.008]),ell(a,(0,.020,.12),(.112,.024,.115)),.012)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.185,-.035),(.165,.160,.185)); d=smin(d,ell(a,(0,.105,.070),(.150,.105,.135)),.06); d=smin(d,ell(q,(.135,.030,.030),(.062,.095,.095)),.05); d=smin(d,ell(a,(0,-.032,.085),(.168,.080,.172)),.022); d=smin(d,ell(a,(0,-.082,.185),(.080,.052,.062)),.03)
            d=smin(d,chain(a,[(.165,.240,.060),(.105,.292,.120),(.020,.236,.170),(-.090,.222,.178),(-.160,.200,.085)],[.022,.030,.036,.040,.024],.02),.028); d=smin(d,ell(a,EL-[0,.0,.010],(.093,.092,.080)),.030)
            d=smin(d,chain(a,[(0,.205,.165),(.012,.152,.215),(-.010,.108,.250)],[.028,.042,.056],.02),.022); d=smin(d,ell(q,(.050,.092,.212),(.036,.034,.040)),.014); d=smax(d,-chain(q,[(.027,.074,.285),(.024,.105,.235)],[.0175,.010]),.008)
            d=smin(d,chain(q,[(0,.056,.215),(.075,.054,.185),(.148,.034,.090)],[.024,.023,.014],.02),.012); d=smin(d,chain(q,[(0,.004,.255),(.078,.004,.218),(.150,-.004,.108)],[.030,.028,.018],.02),.014); d=smax(d,-mouth(a),.010)
            d=smax(d,-sd_sphere(a,EL+[.002,0,.012],.080),.012); l=np.linalg.norm(a-EL,axis=1); d=smin(d,smax(np.abs(l-.0845)-.0085,-(a[:,1]-EL[1]-.030-.35*(a[:,0]-EL[0])),.006),.010); d=smin(d,smax(np.abs(l-.0845)-.0080,(a[:,1]-EL[1]+.050),.006),.010)
            d=smax(d,-sd_sphere(a,ER+[0,-.002,.012],.030),.012); l=np.linalg.norm(a-ER,axis=1); d=smin(d,smax(np.abs(l-.0330)-.006,-(a[:,1]-ER[1]-.006+.2*a[:,0]+.02),.005),.008)
            for m,t in ((1,0),(-1,1)):
                e=np.stack([a[:,0]*m,a[:,1],a[:,2]],1); er=smax(ell(e,(.225,.170,-.060),(.085,.060,.030)),-ell(e,(.225,.170,-.030),(.060,.040,.024)),.008); er=smax(er,.026-np.linalg.norm((e-[.275,.215 if t else .130,-.05])*[1,1,.3],axis=1),.004); d=smin(d,er,.018)
            for y,z in ((.0,0),(.022,.02)): d=smax(d,-chain(a,[(-.155,.150-y,.10),(-.105,.120-y*.8,.165),(-.060,.105-y,.200)],[.004,.006,.004]),.007)
            return d
        return local(p,hd+[0,.09,.06],.46,fn)
    ft=lambda p:np.min([foot_sdf(p,J('foot_'+s),(c.t('foot_'+s)-J('foot_'+s))[[0,2]],'human',2.55,.030) for s in 'lr'],0); core=lambda p:smin(smin(bare(p),head(p),.07),ft(p),.03)
    G=np.random.default_rng(12); PU=[]
    def crop(o,rad,n,lo,hi):
        P=onto(core,A(o)+G.normal(size=(n,3))*rad,-.004); PU.extend([(q,lo+(hi-lo)*G.random()**1.6) for q in P])
    crop(c.pt('uparm_l',(.05,.06,.12)),.13,9,.018,.058); crop(c.pt('chest',(.25,.30,.10)),.10,6,.016,.045); crop(c.pt('spine',(.22,.02,.42)),.10,6,.014,.042); crop(hd+[.09,.33,.02],.055,6,.012,.032); crop(hd+[-.10,.06,.18],.045,4,.009,.017); crop(c.at('forearm_l',.4)+[.08,.05,.08],.08,6,.014,.036); crop(c.pt('chest',(.18,.25,-.30)),.12,6,.02,.055); crop(c.at('thigh_r',.5)+[-.1,0,.16],.08,5,.014,.038)
    normals(core,PU); sk=lambda p:pust(p,core(p),PU); jt=[J(b+s) for s in 'lr' for b in ('forearm_','shin_','foot_','hand_')]
    def skin_(p,n,k):
        a=p-hd; hz=np.linalg.norm(a-[0,.09,.06],axis=1)<.42; r=c_skin(p*.62,n,'#a08664','#5c4538','#7a4a58',seed=3); r=mix(r,'#c8ac84',step(.1,.75,n[:,2])*step(.9,1.3,p[:,1])*step(-.5,.2,n[:,1]*-1)*.45); r=mix(r,'#4a4a52',step(.0,.7,-n[:,2]+.5*n[:,1])*step(.0,.35,nz(p,3.2,5)+.25)*.75)
        w=worley(p*15)[0]; f1,f2,_=worley(p*26+.5*noise3(p*6)[:,None]); hd_=step(.05,.45,nz(p,2.6,8)+.55*step(.1,.6,-n[:,2]))*(1-hz*step(.0,.1,a[:,2])); r=mix(r,mix('#3e3232','#8a7660',np.clip((f2-f1)*2.6,0,1)),hd_*.70)
        L=step(-.02,.10,p[:,0]-J('uparm_l')[0]*.80)*step(.7,1.,p[:,1]); r=mix(r,mix('#7c3f5e','#3f3560',.5+nz(p,5,4)),L*(.45+.35*nz(p,4,2))); r=mix(r,'#54305c',vein(p,5.2,.040,3)*.55); r=mix(r,'#8c3a3a',np.clip(sum(step(.20,.05,np.linalg.norm(p-o,axis=1)) for o in jt),0,1)*.35)
        m=np.abs(nz(p*[2.6,.6,1],7,5)); q=c.loc(p,'spine'); r=mix(r,'#d8a898',step(.035,.0,m)*step(.22,.36,q[:,2])*step(.30,.05,np.abs(q[:,1]-.10))*.6)
        lip=hz*step(.040,.016,mouth(a))*(a[:,2]>.06); r=mix(r,'#7a3a3e',lip*.75); r=mix(r,'#3a0a12',hz*step(.006,-.002,mouth(a))); ns=hz*step(.075,.030,np.linalg.norm(a-[-.006,.104,.258],axis=1)); r=mix(r,'#b0504a',ns*.75); r=mix(r,'#1c0808',hz*step(.024,.016,np.linalg.norm(sym(a)-[.027,.078,.280],axis=1)))
        eL=np.linalg.norm(a-EL,axis=1); eR=np.linalg.norm(a-ER,axis=1); r=mix(r,'#9a2c40',hz*np.maximum(step(.135,.086,eL),step(.062,.034,eR))*.78); r=mix(r,'#c08070',hz*step(.012,.004,np.abs(np.linalg.norm(a-[-.105,.118,.160],axis=1)*0+(a[:,1]-.125-.6*(a[:,0]+.105))))*(a[:,0]<-.05)*(a[:,0]>-.16)*(a[:,2]>.08)*(a[:,1]<.16)*(a[:,1]>.085)*.7)
        r,w,em=pust_paint(p,r,PU); r=mix(r,'#d8cf7a',step(.35,.75,noise3(p*[22,1.6,22]+3))*step(.13,.0,np.min([np.hypot(p[:,0]-o[0],p[:,2]-o[2])+3*np.clip(p[:,1]-o[1],0,9)+.25*np.clip(o[1]-p[:,1],0,9) for o,s in PU],0))*.55); r=mix(r,'#3c3222',step(.50,.04,p[:,1]+.12*nz(p,6))*.8)
        nl=(p[:,1]<.09)&(p[:,2]>J('foot_l')[2]+.30); return r,np.clip(.28+.25*nz(p,5)+.7*w+.3*lip+.3*ns,0,1),em
    c.part('body',sk,(-1.55,0,-.75),(1.60,2.95,1.30),.0185,3100,skin_,focus=[(hd+[0,.09,.12],.27,11)],bump=lambda p:.006*np.clip((lambda f:(f[1]-f[0])*2)(worley(p*26+.5*noise3(p*6)[:,None])),0,1)+.003*vein(p,5.2,.07,3))
    for s in 'lr':
        wr=J('hand_'+s); el=J('forearm_'+s); F,_=finger_pts(c,s,s=HS[s]['s'],curl=HS[s]['curl'],long=HS[s]['long'],spread=HS[s]['spread'],n=HS[s]['fingers']); F=A(F).reshape(-1,3); g=1.17 if s=='r' else 1.
        c.part('hand_'+s,lambda p,s=s,wr=wr,el=el,g=g:near(p,smin(H_[s](p),chain(p,[wr+(el-wr)*.22,wr],[.080*g,.066*g]),.03),.05,lambda q,d:d-.003*noise3(q*40)),np.minimum(wr,F.min(0))-.15,np.maximum(wr,F.max(0))+.15,.0110,460,lambda p,n,k,F=F,s=s:(lambda t:(mix(mix(skin_(p,n,k)[0],'#9a4a46',np.clip(sum(step(.050,.012,np.linalg.norm(p-f,axis=1)) for f in F.reshape(-1,4,3)[:,1]),0,1)*.5),'#c8b67a',step(.036,.046,t)*0+np.clip(sum((np.einsum('ij,j->i',p-f[3],unit(f[3]-f[2]))>.012)*(np.linalg.norm(p-f[3],axis=1)<.07) for f in F.reshape(-1,4,3)),0,1)*.9),.3))(np.zeros(len(p))),bones=['forearm_'+s,'hand_'+s],dens=.9)
    # breath sacs
    def sacs(p): d=np.min([ell(p,hd+[x,y,z],(r,r*.95,r)) for x,y,z,r in SAC.values()],0); return smin(d,ell(p,hd+[0,-.09,.02],(.175,.10,.12)),.05)-.006*np.sin(p[:,1]*70+4*noise3(p*8))
    c.part('sacs',sacs,hd+[-.36,-.36,-.16],hd+[.38,.08,.33],.0150,400,lambda p,n,k:((lambda v,m:(mix(mix(mix('#c87a5a','#d8a85a',m),'#7a1c38',v),'#5c4538',step(.0,.35,n[:,1])*.6),.85,.10*m*(1-v)))(np.clip(vein(p,9,.07,2)+.6*vein(p,20,.06,4),0,1),step(.2,.8,np.max([1-np.linalg.norm(p-hd-[x*1.25,y,z*1.25],axis=1)/(r*1.2) for x,y,z,r in SAC.values()],0)*1.5+.3*nz(p,8)))),bones=['neck','sac_l','sac_r','sac_c'],p=3.5,dens=1.2)
    c.eye('l',.0790,iris='#c8c22a',white='#e0cda0',pupil='round',psize=.17,isize=.52,glow=.10,look=(.05,-.02,1),pos=hd+EL,tris=200,veins=.95); c.eye('r',.0290,iris='#5a3a1c',white='#d8b890',psize=.36,isize=.62,look=(.12,-.05,1),pos=hd+ER)
    c.mesh('mole2',sphere('x',.021,8,6).move(0,-.021,0).move(*(hd+[.012,.300,.128])),lambda p,n,k:((lambda v:(np.where((np.hypot(v[:,0],v[:,1])<.010)[:,None],np.where((np.hypot(v[:,0],v[:,1])<.004)[:,None],.03,col('#c8c22a')),mix('#e0cda0','#a03030',.4+nz(p,120)))))(p-hd-[.012,.300,.128]),.95),rigid='head',dens=1.5)
    T=Mesh()
    for x,h,w,l in ((-.112,.125,.024,.02),(-.062,.030,.016,0),(-.022,.038,.017,0),(.026,.026,.016,0),(.068,.036,.017,0),(.114,.070,.026,.012)): z=.235-4.6*x*x; T+=tube('x',[(x,-.012,z-.014),(x*1.08+np.sign(x)*l*.6,h*.5,z+.002+l*.5),(x*1.05+np.sign(x)*l,h*.96,z-.004+l*.3)],[w,w*.86,w*(.12 if h>.1 else .55)],6)
    TP=lambda p,n,k:(mix(mix('#d0bc7e','#6a4a20',step(-.1,.5,nz(p,22))),'#3a2410',step(.02,-.01,p[:,1]-hd[1])*.7),.6); c.mesh('teeth_low',T.move(*hd),TP,rigid='jaw'); T=Mesh()
    for x,h,w in ((-.085,.030,.015),(-.036,.040,.017),(.012,.024,.016),(.090,.036,.015)): z=.212-4.2*x*x; T+=tube('x',[(x,.058,z-.012),(x*1.02,.052-h,z-.006)],[w,w*.5],5)
    c.mesh('teeth_up',T.move(*hd),TP,rigid='head')
    # horns: one a tower, one that grew the wrong way until he broke it off
    hp_=lambda n0:(lambda p,n,k:((lambda t:(mix(mix('#4a3c30','#b8a272',step(.05,.75,t+.12*nz(p,14))),'#241a14',(np.abs(np.sin(t*62+2*nz(p,7)))>.90)*.75),.45))(np.clip(np.linalg.norm(p-n0,axis=1)/.62,0,1))))
    PR=spline([hd+v for v in ([-.095,.255,-.04],[-.20,.335,-.075],[-.36,.40,-.075],[-.455,.545,-.01],[-.425,.70,.095],[-.355,.775,.165])],17); PL=spline([hd+v for v in ([.095,.255,-.04],[.20,.330,-.085],[.345,.300,-.10],[.425,.170,-.045],[.410,.035,.065],[.350,-.015,.160])],15)
    for n,P,r0,r1 in (('horn_r',PR,.070,.007),('horn_l',PL,.068,.036)): u=np.linspace(0,1,len(P)); rr=(r0+(r1-r0)*u**1.25)*(1+.07*np.where(np.arange(len(P))%2,1,-1)*(u<.85)); c.mesh(n,tube('x',P,rr,9),hp_(P[0]),bones=['head',n] if 0 else None,rigid=n,dens=1.1)
    c.mesh('horncap',tube('x',[PL[-3],PL[-2],PL[-1],PL[-1]+(PL[-1]-PL[-2])*.35],[.047,.045,.043,.018],8),IRON,rigid='horn_l'); c.mesh('hornring',Mesh()+ring(PR[7],PR[8]-PR[6],.062,.009,11,4)+links([PR[7]-[0,.060,0],PR[7]-[.01,.20,-.01]],.026,.006),IRON,rigid='horn_r')
    # keys on their chain
    U=lambda p:np.minimum(bare(p),sacs(p)); cs=onto(bare,[c.pt('chest',(.30*math.sin(q),.36-.26*max(0,math.cos(q))**1.2,.0+.33*math.cos(q))) for q in np.linspace(-np.pi,np.pi,33)],.034); c.mesh('neckchain',links(cs,.064,.0125),IRON,bones=['chest','neck'],p=6,dens=.7)
    lo=cs[16]; kb=onto(bare,[lo+A([0,-.13,.05])],.060)[0]; c.bone('keys','chest',lo,lo-[0,.30,-.02],.05,spring=(.25,.2,1.),skin=False); K=Mesh()+ring(kb,[.15,.35,1],.088,.0125,12,4); Kc=[]
    for i,(an,L,bw) in enumerate(((-38,.27,.045),(-15,.36,.056),(8,.25,.040),(28,.33,.050),(50,.22,.038))):
        d=A([math.sin(math.radians(an)),-math.cos(math.radians(an)),.10-.04*(i%2)]); d=unit(d); x=unit(np.cross(d,[0,0,1.])); o=kb+unit([math.sin(math.radians(an*1.2)),-1,.3])*.088+A([0,0,.014*(i%2)]); tp=onto(bare,[o+d*L],.030+.016*(i%2))[0]; d=unit(tp-o); x=unit(np.cross(d,[0,0,1.])); K+=ring(o+d*bw*.8,np.cross(d,x),bw,.0100,8,4)+tube('x',[o+d*bw*1.8,o+d*L],[.0125,.0115],5)
        for j in range(2+i%2): b=o+d*(L-.016-.036*j); K+=tube('x',[b,b+x*(.060-.012*j)],[.0125,.0125],4)
    c.mesh('keys',K,lambda p,n,k:(np.where((np.sin(p[:,0]*46+1.2)>.55)[:,None],c_metal(p,n,'#d0a044','#5a3c16',.2,5),c_metal(p,n,'#98948c','#8a4a1c',.35,2)),.6),rigid='keys',dens=1.3)
    # fleece: a whole skin, legs tied across the chest, the face still on it
    shR,elR=J('uparm_r'),J('forearm_r')
    def fleece(p):
        a=c.loc(p,'chest'); d=bare(p); N=noise3(p*9); clump=worley(p*13+.6*N[:,None])[0]; g=smax(d-.066+.030*clump,-(d-.012),.006); keep=np.maximum(a[:,0]*.80+a[:,2]*.62-.02+.05*N,-(a[:,1]+.17+.09*N+.3*np.clip(-a[:,0],0,1))); keep=np.maximum(keep,.255+.03*N-np.linalg.norm((p-nk-[0,.10,.05])*[1,.8,1],axis=1)); keep=np.maximum(keep,(p-shR)@unit(elR-shR)-.30-.07*N); return smax(g,keep,.03)
    WO=lambda p,n,k:(lambda w:(mix(mix(w,'#6a5a3a',step(.0,.5,nz(p,5,3))*.55),'#7a2420',step(.32,.55,nz(p,6,9))*.8),.08))(c_wool(p,n,'#cfc3a2','#6e6048',1.5,2))
    c.part('fleece',fleece,(-1.05,1.15,-.80),(.60,2.70,.66),.0185,700,WO,bones=['chest','spine','neck','uparm_r'],p=4,flesh=False,bump=lambda p:b_wool(p,1.5)*1.3,dens=.8)
    LG=[onto(bare,[c.pt('chest',v) for v in V],.030) for V in (((-.30,.36,.10),(-.20,.26,.28),(-.08,.10,.33),(.06,-.02,.36),(.17,-.08,.36)),((-.36,-.12,.12),(-.24,-.10,.36),(-.08,-.06,.40),(.08,.0,.38),(.20,.07,.32)))]
    for i,q in enumerate(LG):
        P=spline(q,11); e=P[-1]; dn=e+unit([(.35,.10)[i],-1,.25])*.13; c.mesh(f'fleeceleg{i}',tube('x',np.vstack([P,[(e+dn)/2+[.02,.02,.02],dn]]),[.062,.056,.052,.048,.044,.042,.044,.040,.036,.034,.040,.036,.026],7,flat=.7),WO,bones=['chest','spine'],p=4,bump=lambda p:b_wool(p,1.2),dens=.9)
        d=unit(dn-e); c.mesh(f'hoof{i}',tube('x',[dn-d*.01,dn+d*.03,dn+d*.075],[.024,.026,.032],6),lambda p,n,k:(mix('#2a221c','#6a5a48',.4+nz(p,40)),.5),rigid='chest')
    fo=onto(fleece,[c.pt('chest',(-.30,.16,.40))],.018)[0]; FR=c_frame(A([.30,1.,-.25]),A([-.30,.15,1.]))
    def sheep(p):
        a=to_local(p,fo,FR)/1.55; q=sym(a); d=smin(ell(a,(0,.045,0),(.078,.080,.036)),ell(a,(0,-.060,.010),(.050,.085,.034)),.04); d=smax(d,-ell(q,(.043,.030,.034),(.017,.012,.022)),.005); d=smax(d,-chain(q,[(.012,-.120,.046),(.024,-.108,.036)],[.006,.004]),.004); d=smin(d,chain(q,[(.066,.055,-.005),(.125,.040,.0),(.165,.005,.005)],[.018,.024,.008]),.012); w=ell(a,(0,.105,-.008),(.072,.045,.038))-.012*(1-worley(p*26)[0]); return smin(d,w,.008)*1.55
    c.part('sheepface',sheep,fo-.34,fo+.34,.0130,380,lambda p,n,k:((lambda a:(mix(mix(mix('#4a4038','#8a7a66',.5+nz(p,20)),WO(p,n,k)[0],step(.055,.075,a[:,1]+.02*nz(p,30))*(np.abs(a[:,0])<.085)),'#0c0606',step(.021,.014,np.hypot(np.abs(a[:,0])-.043,(a[:,1]-.030)*1.3))*(a[:,2]>0)),.2))(to_local(p,fo,FR)/1.55)),rigid='chest',flesh=False,dens=1.4)
    # sackcloth kilt, rope belt, the bird
    h=J('hips'); kz=h[2]+.105; c.part('kilt',lambda p:skirt(p,kz,h[1]+.10,h[1]-.50,.505,.440,.08,13,.055,.0115,.16,4),h+[-.72,-.74,-.55],h+[.72,.16,.80],.0185,620,lambda p,n,k:kilt(p,n,k,h,kz),bones=['hips','thigh_l','thigh_r'],p=2.5,flesh=False)
    be=onto(lambda p:np.minimum(bare(p),9),[h+[.46*math.sin(q),.06-.13*math.cos(q),.12+.44*math.cos(q)] for q in np.linspace(-np.pi,np.pi,29)],.030); rope=lambda p,n,k:(mix('#8c7244','#33240f',.5+.5*np.sin(np.arctan2(p[:,0]-h[0],p[:,2]-kz)*70+p[:,1]*170)),.12); c.mesh('belt',Mesh()+tube('x',be,.027,6,cap=False)+tube('x',[be[14]+[-.05,.0,.02],be[14]+[-.09,-.16,.05],be[14]+[-.07,-.29,.03]],[.022,.020,.026],5)+tube('x',[be[14]+[-.04,.03,.035],be[14]+[-.06,-.03,.045]],.042,6),rope,bones=['hips','spine'],p=5)
    bo=be[19]; c.bone('bird','hips',bo+[0,0,.03],bo+[0,-.24,.03],.04,spring=(.2,.15,1.),skin=False); bc=bo+A([.03,-.215,.075]); BR=c_frame([.55,.10,.83],[0,1,0])
    def bird(p): a=to_local(p,bc,BR)/1.45; q=sym(a); d=smin(ell(a,(0,0,0),(.050,.085,.052)),ell(a,(0,.072,.042),(.034,.038,.036)),.022); d=smin(d,cap(a,(0,.105,.040),(0,.145,.030),.013,.003),.008); d=smin(d,smax(ell(a,(0,-.120,.016),(.034,.070,.012)),-9,.01),.015); d=smax(d,-(np.abs(np.hypot(q[:,1]+.005,(q[:,2]-.004)*1.4)-.048)-.0035+(q[:,0]<.02)*1.),.003); d=smax(d,-sd_sphere(q,(.030,.080,.054),.007),.003); return (d-.0022*noise3(a*[90,30,90]))*1.45
    c.part('bird',bird,bc-.27,bc+.27,.0110,320,lambda p,n,k:(mix(c_wood(p,n,'#d8b070','#8a6034',BR[:,1],3,50),'#3a2414',step(.003,-.004,k.cav)*.7),.25),rigid='bird',flesh=False,dens=1.6); c.mesh('birdcord',tube('x',[bo+[0,.02,.025],bo+[.012,-.06,.055],bc+[0,.060,.0]],.0085,4),rope,rigid='bird')
    # the runt arm: it came in by itself last winter and has its own opinions
    rh=lambda p:hand_sdf(p,f2,f3-f2,(-.4,-.2,.9),1,.66,curl=.5,r=1.15,claw=.008)
    c.part('runt',lambda p:smin(chain(p,[f0-(f1-f0)*.45,f0,f1,f1+(f2-f1)*.35,f2],[.060,.040,.029,.031,.020],.01),rh(p),.01),np.minimum.reduce([f0,f1,f2,f3])-.12,np.maximum.reduce([f0,f1,f2,f3])+.12,.0085,280,lambda p,n,k:(mix(c_skin(p,n,'#d89a8a','#a05a5c','#c06a70',seed=5),'#6a3a6a',vein(p,14,.05,2)*.5),.5),bones=['chest','runt1','runt2','runt3'],dens=1.2)
    # chin hair, ear tag
    c.bone('beard','jaw',hd+[0,-.115,.185],hd+[0,-.34,.20],.02,spring=(.2,.2,.8),skin=False); V=Mesh()
    for i in range(9): x=(i-4)*.0135+.008*G.random(); L=.05+.17*G.random(); w=.03*G.normal(); V+=tube('x',[hd+[x,-.105,.205],hd+[x*1.5+w*.4,-.135-L*.3,.238],hd+[x*1.2+w,-.13-L,.215]],[.0075,.0060,.0010],3,cap=False)
    c.mesh('beard',V,lambda p,n,k:(c_hair(p,n,'#6a5236','#2c2018'),.3),bones=['jaw','beard'],p=3)
    # snore bubble, lives inside the skull until he sleeps
    c.bone('bubble','head',hd+[.0,.14,.10],hd+[.0,.14,.13],.02,skin=False); c.mesh('bubble',sphere('x',.048,9,6).move(0,-.048,0).move(*(hd+[.0,.14,.10])),lambda p,n,k:(mix('#a8b04a','#e8ecb0',step(.2,.9,n[:,1]+.4*n[:,0])),1.,.05),rigid='bubble',dens=.6)
    # the club
    o,ax,f_=c.grip('r',s_=HS['r']['s']); R=c_frame(ax,f_); CL=1.62; q0=o-ax*.30; loc=lambda p:to_local(p,q0,R)
    def club(p):
        a=loc(p); y=a[:,1]; an=np.arctan2(a[:,0],a[:,2]); r=np.interp(y,[0,.10,.30,.55,.9,1.3,CL],[.062,.052,.050,.072,.125,.158,.140]); w=.030*np.sin(y*3.4+.6)*step(.45,.9,y); b=a-np.stack([w,y*0,w*.4],1); an=np.arctan2(b[:,0],b[:,2]); d=smax(np.hypot(b[:,0],b[:,2])-r-(.008*np.abs(np.sin(an*5+2.5*noise3(a*[4,3,4])))+.012*noise3(a*[14,4,14]))*step(.45,.7,y),np.maximum(-y,y-CL+.05*b[:,0]*0+.02*noise3(a*30)),.012)
        for yy,g,L in ((.74,2.2,.14),(1.02,-1.9,.17),(1.40,.4,.13)): v=A([math.sin(g),.45,math.cos(g)]); rr=np.interp(yy,[.55,.9,1.3],[.07,.125,.155]); d=smin(d,smax(cap(a,A([0,yy,0]),A([0,yy,0])+v*(rr+L),.050,.032),(a-A([0,yy,0]))@unit(v)-(rr+L)*.98,.006),.025)
        return d
    BX=A([q0+R@A(v) for v in np.array(np.meshgrid([-.36,.36],[-.05,CL+.08],[-.36,.36])).reshape(3,-1).T])
    c.part('club',club,BX.min(0),BX.max(0),.0165,480,lambda p,n,k:((lambda a:(mix(mix(mix(c_wood(p,n,'#a07c4e','#5a3c20',ax,2,24),mix('#3a2c22','#6e5a44',np.clip((worley(a*[26,8,26])[1]-worley(a*[26,8,26])[0])*2.4,0,1)),step(.46,.62,a[:,1]+.10*nz(p,8))),'#46100f',step(1.15,1.6,a[:,1]+.38*nz(p,6,3))*.75),'#4c5a24',step(.15,.5,nz(p,7,8))*step(.6,.8,a[:,1])*.6),.15+.45*step(1.15,1.6,a[:,1]+.38*nz(p,6,3))))(loc(p))),rigid='hand_r',flesh=False)
    BT=[(1.44,-.4,.9,0),(1.22,1.15,.95,1),(1.30,3.0,1.0,2),(.98,.25,.85,3),(1.10,-2.35,.95,4),(1.50,1.9,.8,1)]; bf=[]; NL=Mesh(); SO=Mesh()
    for y,g,s,ci in BT: v=A([math.sin(g),0,math.cos(g)]); rr=np.interp(y,[.55,.9,1.3,1.62],[.075,.13,.165,.150]); w=.030*math.sin(y*3.4+.6); bo_=q0+R@(A([w,y,w*.4])+v*(rr+.070*s)); bf.append((bo_,c_frame(R@v,R@A([v[2]*(-1)**ci,.55-1.0*(ci%3==0),-v[0]*(-1)**ci])),s*1.62,ci)); NL+=tube('x',[bo_-R@v*.12,bo_+R@v*.100*s+ax*.04],.0105,5)+tube('x',[bo_+R@v*.098*s+ax*.04,bo_+R@v*.118*s+ax*.04],.030,6)
    def boot(p,o,F,s): q=to_local(p,o,F)/s; d=smin(ell(q,(0,-.022,.055),(.036,.030,.072)),ell(q,(0,.010,-.005),(.033,.060,.037)),.022); d=smin(d,cap(q,(0,.02,.105),(0,.030,.142),.018,.010),.012); d=smax(d,-(q[:,1]+.040),.004); d=np.minimum(d,smax(ell(q,(0,-.022,.050),(.041,.05,.080)),np.abs(q[:,1]+.040)-.007,.003)); d=smin(d,np.maximum(np.abs(np.hypot(q[:,0],q[:,2]+.006)-.036)-.008,np.abs(q[:,1]-.062)-.014),.004); return smax(d,-smax(np.hypot(q[:,0],q[:,2]+.006)-.026,.035-q[:,1]),.004)*s
    BC=['#9a6030','#5c742e','#b0322a','#4a4048','#34608c']
    def pbt(p,n,k):
        D=np.stack([boot(p,*b[:3]) for b in bf]).argmin(0); r=np.zeros((len(p),3))
        for i,b in enumerate(bf): q=to_local(p,b[0],b[1])/b[2]; t=c_leather(p,n,BC[b[3]],'#1a100a',i); t=np.where((q[:,1]<-.030)[:,None],col('#2a1c12'),t); t=np.where(((np.abs(q[:,1]-.062)<.017))[:,None],mix(BC[b[3]],'#d8c8a0',A([.45]))*(1+.0*q[:,:1]),t); r=np.where((D==i)[:,None],t,r)
        return mix(r,'#5a1014',step(.0,.45,nz(p,14,2))*.6),.35
    lo_=A([b[0] for b in bf]); c.part('boots',lambda p:np.min([boot(p,*b[:3]) for b in bf],0),lo_.min(0)-.30,lo_.max(0)+.30,.0125,700,pbt,rigid='hand_r',flesh=False,dens=1.3); c.mesh('nails',NL,IRON,rigid='hand_r')
    for i in (1,4): b=bf[i]; SO+=tube('x',[b[0]+b[1]@A([0,.05,-.006]),b[0]+b[1]@A([.006,.185,-.006])],[.020,.024],5)
    c.mesh('shinbones',SO,lambda p,n,k:(mix(c_bone(p,n,2,'#d8cba4'),'#8c1a1c',step(-.1,.3,nz(p,30))),.4),rigid='hand_r')
    c.std_cuts(); c.cut('hand_l','hand_l',.22); c.cut('horn_l','horn_l',.10,kind='bone'); c.cut('horn_r','horn_r',.12,kind='bone'); c.cut('runt','runt1',.15)
    st=dict(pose={'hips@':(0,-.12,-.04),'neck':(-8,0,0),'head':(-24,0,5)},arm_r=(2,24,104),arm_l=(12,22,34),breath=2.6,breaths=2,rate=.2,sway=3.5,twitch=.12,stride=.92,step=1.65,lift=.15,waddle=8,bob=.055,swing=13,lean=5,runlean=15,runstep=.95,idle=5.,look=1.3,limp=.12); biped_clips(c,**st); X=acts(c,st)
    def swell(P,k,j=0.):
        for n,(x,y,z,r) in SAC.items(): v=unit([x,y*.6,z+.03]); P.move(n,*(v*(.115 if n!='sac_c' else .130)*k*(1+.10*j)))
    def runt(P,t): P.rot('runt1',12*wave(t*.7),14*wave(t*.45),8*wave(t*.9)); P.rot('runt2',-16+18*wave(t*1.1,.2),0,10*wave(t*.6)); P.rot('runt3',20*wave(t*1.9),0,0)
    def life(P,t,u,f): swell(P,.10+.10*wave(u*f)); P.rot('jaw',2.5+2.5*wave(u*f,.25))
    X('atk1',1.75,.86,[(.62,{'hips@':(-.02,.04,-.16),'spine':(-20,-24,0),'head':(0,20,0),'jaw':(22,0,0),'uparm_r':(-128,0,-14),'forearm_r':(36,0,0),'uparm_l':(-60,0,44),'leg_l>':(0,.10,.06,-8)}),(.88,{'hips@':(.02,-.26,.30),'spine':(34,20,0),'neck':(-8,0,0),'head':(-22,-14,0),'jaw':(34,0,0),'uparm_r':(-36,0,20),'forearm_r':(84,0,0),'hand_r':(6,0,0),'uparm_l':(24,0,30),'leg_l>':(0,0,.50),'leg_r>':(0,0,-.12,14)},'snap'),(1.20,{'hips@':(.02,-.27,.27),'spine':(38,22,0),'neck':(-8,0,0),'head':(-22,-14,0),'jaw':(12,0,0),'uparm_r':(-30,0,22),'forearm_r':(86,0,0),'hand_r':(10,0,0),'uparm_l':(16,0,20),'leg_l>':(0,0,.50),'leg_r>':(0,0,-.12,14)})],ev={'step':.86})
    X('atk2',1.70,.80,[(.58,{'hips@':(-.08,-.04,-.08),'hips':(0,-14,0),'spine':(4,-44,0),'head':(0,44,0),'jaw':(16,0,0),'uparm_r':(-20,0,-66),'forearm_r':(52,0,0),'uparm_l':(-50,0,10)}),(.84,{'hips@':(.10,-.16,.18),'hips':(0,12,0),'spine':(18,54,0),'head':(-14,-40,0),'jaw':(30,0,0),'uparm_r':(-72,0,26),'forearm_r':(88,0,0),'uparm_l':(34,0,40),'leg_r>':(0,0,.36),'leg_l>':(0,0,-.05,8)},'snap'),(1.12,{'hips@':(.10,-.16,.15),'hips':(0,16,0),'spine':(20,64,0),'head':(-14,-46,0),'jaw':(12,0,0),'uparm_r':(-60,0,44),'forearm_r':(80,0,0),'uparm_l':(30,0,36),'leg_r>':(0,0,.36),'leg_l>':(0,0,-.05,8)})])
    X('atk_kick',1.35,.62,[(.42,{'hips@':(-.10,-.02,-.08),'spine':(-10,0,-8),'head':(6,0,0),'uparm_l':(-20,0,40),'leg_l>':(0,.34,-.34,30)}),(.64,{'hips@':(-.10,.0,.10),'spine':(-20,0,-8),'head':(-2,0,0),'jaw':(20,0,0),'uparm_l':(30,0,44),'leg_l>':(0,.46,.80,-34)},'snap'),(.92,{'hips@':(0,-.10,.10),'spine':(12,0,0),'leg_l>':(0,0,.40)})])
    inh={'hips@':(0,.03,-.12),'spine':(-18,0,0),'chest':(-12,0,0),'neck':(-8,0,0),'head':(-14,0,0),'jaw':(14,0,0),'uparm_l':(-10,0,52),'uparm_r':(-6,0,-30)}; blo={'hips@':(0,-.20,.24),'spine':(24,0,0),'chest':(10,0,0),'neck':(6,0,0),'head':(-22,0,0),'jaw':(46,0,0),'uparm_l':(44,0,46),'uparm_r':(20,0,-34),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.10,12)}
    def br(P,t,u): k=ease((t-.15)/1.35) if t<1.62 else 1-snap((t-1.62)/1.1)*1.12 if t<2.72 else -.12*(1-ease((t-2.72)/.5)); swell(P,k,wave(t*9) if .8<t<1.6 else 0); P.rot('chest',(1.4*wave(t*11) if 1.62<t<2.7 else 0),0,0); P.rot('eye_l',0,18*wave(t*1.6),0)
    X('sig_breath',3.4,None,[(.25,{'spine':(8,0,0),'head':(8,0,0)}),(1.45,inh),(1.60,{**inh,'head':(-18,0,0),'jaw':(2,0,0)}),(1.78,blo,'snap'),(2.2,{**blo,'spine':(25,14,0)}),(2.65,{**blo,'spine':(26,-16,0),'jaw':(38,0,0)}),(3.4,{})],ev={'inhale':.25,'breath':1.72,'breath_end':2.65,'hit':1.9},after=br)
    def floor_club(P,k=1.):
        if k>0: S=P.world('uparm_r')[1]; hold(P,'r',[S[0]-.72,.17,S[2]+.42],c_frame([-.40,.005,1.],[-.9,-.25,-.35])@c_frame(ax,f_).T,k)
    for P,u in ((P,i/24) for i,P in enumerate(next(k for k in c.clips if k['name']=='die_back')['fr'])): floor_club(P,ease((u-.30)/.42))
    D_=next(k for k in c.clips if k['name']=='die_back')['fr'][-1]
    def lie(P,k=1.):
        P.R={b:v.copy() for b,v in D_.R.items()}; P.T={b:v.copy() for b,v in D_.T.items()}
    def slp(P,t,u):
        lie(P); w=wave(u-.25)*.5+.5; P.rot('chest',-5*w); P.rot('spine',-3*w); P.rot('jaw',8+22*w); P.rot('head',-6+3*w,0,0); swell(P,.15+.75*w); b=step(.52,.78,A([u]))[0]*(1-step(.93,.96,A([u]))[0]); P.move('bubble',-.010*b,-.055*b,.205*b); P.rot('uparm_l',0,0,4*w); P.rot('runt1',14*wave(u*2),10*wave(u),0); P.rot('runt2',-30+20*wave(u*3),0,0)
    clip(c,'sig_sleep',4.2,slp,True,events={'snore':.4,'pop':3.95})
    def wake(P,t,u):
        a=type(P)(c); lie(a); b=type(P)(c); stand(b,st); [b.foot(l) for l in ('leg_l','leg_r')]; k=ease((t-.35)/1.75)
        def nl(R): U_,_,V=np.linalg.svd(R); return U_@V
        for n in set(a.R)|set(b.R): P.R[n]=nl(a.R.get(n,np.eye(3))*(1-k)+b.R.get(n,np.eye(3))*k+1e-6*np.eye(3))
        for n in set(a.T)|set(b.T): P.T[n]=a.T.get(n,np.zeros(3))*(1-k)+b.T.get(n,np.zeros(3))*k
        P.rot('spine',26*math.sin(math.pi*k)); P.rot('head',-16*math.sin(math.pi*k),0,0); P.rot('jaw',26*max(0,math.sin(math.pi*min(1,t/.7))))
        if k>.45: [P.foot(l) for l in ('leg_l','leg_r')]
    clip(c,'sig_wake',2.4,wake,events={'voice':.2})
    def song(P,t,u):
        stand(P,st); w=wave(u*2); v=wave(u*4,.1); P.move('hips',.13*w,-.05-.05*abs(w),0); P.rot('hips',0,6*w,4*w); P.rot('spine',-8,8*w,-9*w); P.rot('head',-14+5*v,10*w,12*w); P.rot('jaw',12+15*max(0,wave(u*8))+6*max(0,wave(u*3,.2))*1.); swell(P,.35+.35*wave(u*4)); P.rot('uparm_l',-58+10*w,0,30+16*w); P.rot('forearm_l',-20+14*v); P.rot('hand_l',0,0,20*v); P.rot('uparm_r',6*v,0,-5*w); P.rot('eye_l',-10,16*wave(u*2,.3),0); P.foot('leg_l',0,.10*max(0,w),0,-14*max(0,w)); P.foot('leg_r',0,.10*max(0,-w),0,-14*max(0,-w))
    clip(c,'sig_song',6.0,song,True,events={'voice':.1})
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            u=i/(k['n']-1)
            if k['name'] in ('idle','walk','run'): life(P,u*k['dur'],u,2 if k['name']=='idle' else 1)
            if k['name'] not in ('sig_sleep',): runt(P,u*(round(k['dur']*.5) or 1)*2/1.)if 0 else (P.rot('runt1',12*wave(u*2),14*wave(u),8*wave(u*2,.3)),P.rot('runt2',-16+18*wave(u*3,.2),0,10*wave(u*2)),P.rot('runt3',20*wave(u*4),0,0))
    return c
def kilt(p,n,k,h,kz):
    an=np.arctan2(p[:,0],p[:,2]-kz); u=an*.40; y=p[:,1]-h[1]; r=c_cloth(p,n,'#a88f62','#66502f',3,3.5,dirt='#4a3820'); r=mix(r,'#3a4a6a',((np.abs(u-.52)<.012)|(np.abs(u-.56)<.012)|(np.abs(u+.62)<.016))*.75)
    for (a,b,s,cl,q) in ((-.24,-.20,.085,'#6a5a5e',1),(.30,-.33,.075,'#7a3c2a',2),(1.02,-.18,.09,'#5a6242',3),(-1.0,-.30,.08,'#8a7a58',4)):
        x,z=u-a+.12*(y-b),y-b; i=np.maximum(np.abs(x),np.abs(z))<s; r=np.where(i[:,None],c_cloth(p,n,cl,'#2a2018',q),r); e=np.abs(np.maximum(np.abs(x),np.abs(z))-s)<.009; r=np.where((e&(np.sin((x+z)*210)>0))[:,None],col('#d8c48c'),r)
    st_=(np.abs(np.hypot(u-.02,y+.24)-.085)<.010)|((np.abs(u-.02)<.009)&(np.abs(y+.24)<.055))|((np.abs(y+.225)<.009)&(np.abs(u-.02)<.040)); r=mix(r,'#7a2420',st_*step(-.35,.0,nz(p,26))*.8); r=mix(r,'#5a4a18',step(-.10,.45,nz(p*[1,.4,1],6,2)+.2*(y<-.35))*.55); return r,.1+.3*step(.1,.5,nz(p*[1,.4,1],6,2))

# ============================================================= the captives: ape-men, stunted, breathed upon
def mutant(id,name,hp,note,weapon,mass,pal,H=1.18,hunch=38,neckf=30,arms=(.31,.29,.16),hk={},bk={},hs={},foot=1.,PU=None,extra=None,patch=None,tris=2300,sock=(.036,.0)):
    """one ape-man with collar, chain and rag. hk: head options w(width) mz(muzzle) br(brow) er(eye) ; hs: hand options per side; patch(p,n,r,hz) recolours; extra(c,hd) adds bones; returns c,hd,st-free sdf tools"""
    c=Creature(id,name,'trogs','a25',hp,note=note,weapon=weapon,mass=mass); c.biped(H=H,head=.185,neck=.055,torso=.47,sh=.150,hip=.085,arm=arms,hunch=hunch,neckf=neckf,stance=12,toeout=22,ankle=.075,armdown=52,elbow=18,r=.95,ra=.85,rl=.85); hd=c.h('head'); g=dict(w=1.,mz=1.,br=1.,er=.0225,esp=.043,ear=1.,nose=1.,iris='#7a5228',jaw=1.); g.update(hk); w,mz,bw,er,ep=g['w'],g['mz'],g['br'],g['er'],g['esp']; E_=A([ep,.098,.075])
    c.face(eye=E_,jaw=((0,.045,-.015),(0,-.01,.10)),mouth=(0,.030,.09),soft=.005)
    if extra: extra(c,hd)
    PL=PU(c,hd) if PU else None
    def mouth(a): q=sym(a); return smin(chain(q,[(0,.027,.142*mz),(.028,.023,.128*mz),(.056*w,.012,.082)],[.0075,.007,.003]),ell(a,(0,.022,.08),(.038*w,.010,.052)),.006)
    def head(p):
        def fn(p):
            a=p-hd; q=sym(a); d=ell(a,(0,.105,-.012),(.076*w,.080,.092)); d=smin(d,ell(a,(0,.040,.072*mz),(.056*w,.040,.062)),.03); d=smin(d,ell(a,(0,.004,.052),(.052*w*g['jaw'],.026,.070*mz)),.014); d=smin(d,ell(q,(.048*w,.062,.052),(.026,.024,.028)),.016)
            d=smin(d,chain(q,[(0,.120,.084),(.040*w,.128,.080),(.070*w,.108,.048)],A([.016,.017,.010])*bw,.01),.014); d=smin(d,ell(a,(0,.066,.108*mz**.5),(.024*g['nose'],.018,.022)),.012); d=smax(d,-sd_sphere(q,(.0105,.060,.128*mz**.5),.0062),.004)
            d=smin(d,chain(q,[(0,.041,.136*mz),(.030,.037,.122*mz),(.054*w,.022,.078)],[.0095,.009,.005]),.006); d=smin(d,chain(q,[(0,.012,.132*mz),(.030,.008,.118*mz),(.052*w,.000,.074)],[.011,.010,.006]),.007); d=smax(d,-mouth(a),.004)
            d=smax(d,-sd_sphere(q,E_+[.002,-.001,.007],er),.005); l=np.linalg.norm(q-E_,axis=1); d=smin(d,smax(np.abs(l-er*1.12)-.0052,-(q[:,1]-E_[1]-er*.30+.35*(q[:,0]-ep)),.004),.006); d=smin(d,smax(np.abs(l-er*1.10)-.0045,(q[:,1]-E_[1]+er*.60),.004),.006)
            if g['ear']: e=smax(ell(q,(.090*w,.090,-.012),(.028,.034*g['ear'],.014)),-ell(q,(.094*w,.090,.002),(.017,.022*g['ear'],.010)),.004); d=smin(d,e,.008)
            return d
        return local(p,hd+[0,.06,.03],.21,fn)
    c.hands={s:hand_(c,s,**{**dict(s=.86,r=1.12,claw=.010,long=1.05,curl=.38),**hs.get(s,{})}) for s in 'lr'}; b=body(c,**{**dict(w=1.22,d=1.15,arm=1.18,leg=1.1,neck=1.2,ribs=.8,spine=1.,shoulders=1.1),**bk},hands=c.hands,feet=dict(kind='human',s=.98*foot,claw=.008)); core=lambda p:smin(b(p),head(p),.022)
    if PL: PL=normals(core,[(onto(core,[o],-r*.15)[0],r) for o,r in PL]); 
    sk=(lambda p:pust(p,core(p),PL)) if PL else core; jt=[c.h(q+s) for s in 'lr' for q in ('forearm_','shin_','foot_','hand_')]
    def pt(p,n,k):
        a=p-hd; hz=np.linalg.norm(a-[0,.05,.03],axis=1)<.19; r=c_skin(p,n,pal[0],pal[1],pal[2],seed=hp); r=mix(r,pal[3],step(0,.7,n[:,2])*step(.25,.5,p[:,1])*.5); e=np.linalg.norm(sym(a)-E_,axis=1); em=np.zeros(len(p))
        if patch: r=patch(p,n,r,hz)
        r=mix(r,pal[4],np.clip(sum(step(.07,.015,np.linalg.norm(p-o,axis=1)) for o in jt),0,1)*.5); r=mix(r,'#7a2434',hz*step(er*1.7,er*1.05,e)*.6); m=mouth(a); r=mix(r,'#7a3a3c',hz*step(.016,.006,m)*.7); r=mix(r,'#30080e',hz*step(.003,-.001,m)); r=mix(r,'#1a0a0a',hz*step(.0095,.006,np.linalg.norm(sym(a)-[.0105,.060,.130*mz**.5],axis=1)))
        nk=np.linalg.norm(p-c.at('neck',.3),axis=1); r=mix(r,'#8c2a26',step(.120,.075,nk)*(~hz|(a[:,1]<.0))*.7*step(-.3,.3,nz(p,20))); r=mix(r,'#352c1e',step(.30,.02,p[:,1]+.10*nz(p,9))*.7); r=mix(r,'#8a1c1c',(np.abs(np.abs(nz(p*[3,1,1],5,31))-.02)<.012)*(n[:,2]<-.1)*(p[:,1]>.5)*.6); w_=np.zeros(len(p),bool)
        if PL: r,w_,em=pust_paint(p,r,PL)
        return r,np.clip(.25+.2*nz(p,6)+.6*w_,0,1),em
    c.part('body',sk,(-.80,0,-.42),(.80,H+.12,.62),.0080,tris,pt,focus=[(hd+[0,.05,.05],.14,11),(c.at('hand_l',.6),.09,2.5),(c.at('hand_r',.6),.09,2.5)],bump=lambda p:.0010*nz(p,70)+.0014*vein(p,10,.08,2))
    if er: [c.eye(s,er,iris=g['iris'],white='#dccfb4',psize=.42,isize=.70,look=((-.10 if s=='l' else .10),.22,1),pos=hd+E_*[1 if s=='l' else -1,1,1],veins=.7) for s in 'lr' if s not in g.get('noeye','')]
    T=Mesh(); r_=np.random.default_rng(hp)
    for u in (-.8,-.45,-.1,.2,.55,.85): x=.044*w*u; z=(.132-.045*u*u)*mz; T+=tube('x',[(x,.012,z-.008),(x*1.04,.026+.012*r_.random()+(.012 if abs(u)>.75 else 0),z-.004)],[.0050,.0016],4)
    c.mesh('teeth',T.move(*hd),lambda p,n,k:(mix('#cdb98a','#5a3e1c',.35+.7*nz(p,60)),.5),rigid='jaw')
    n0=c.at('neck',.12); ax=unit(c.t('neck')-c.h('neck')+[0,.05,0]); F=c_frame(ax,[0,0,1.]); rr=max(np.linalg.norm(onto(b,[n0+F@A([math.sin(q)*.1,0,math.cos(q)*.1])],0.)[0]-n0) for q in np.linspace(0,6.2,9))+.012; c.mesh('collar',lathe('x',[(rr,-.022),(rr+.012,-.020),(rr+.012,.020),(rr,.022)],14,cap=False).map(lambda v:n0+v@F.T)+tube('x',[n0+F@A([.02*q,0,rr+.014]) for q in (-1,1)],.016,5),IRON,rigid='chest')
    c.n0,c.F,c.rr=n0,F,rr; return c,hd,b,core,E_
def leash(c,L,side=.02,sp=(.12,.15,1.)): a=c.n0+c.F@A([side,-.01,c.rr+.026]); c.bone('chain','chest',a,a-[0,L,-.02],.02,spring=sp,skin=False); c.mesh('leash',links([a,a-[0,L*.5,-.02],a-[-.012,L,-.02]],.023,.0055),IRON,rigid='chain')
def rags(c,top,bot,rx,rz,pfn,seed=1,rag=.07,flare=.12): h=c.h('hips'); c.part('rag',lambda p:skirt(p,h[2]+.006,h[1]+top,h[1]-bot,rx,rz,flare,8,.07,.0055,rag,seed),h+[-.26,-.36,-.24],h+[.26,.12,.26],.0080,380,pfn,bones=['hips','thigh_l','thigh_r'],p=2.5,flesh=False)
def ape_clips(c,st,wild=1.):
    """pitiful walk, and a knuckle gallop once the door is open"""
    biped_clips(c,**st); S=c.h('uparm_l'); hy=c.h('hips')[1]; q_=st.get('gal',(0.,.5))
    def run(P,t,u):
        stand(P,st); w=wave(u); P.move('hips',0,-.13*hy+.07*w*wild,-.02); P.rot('hips',34+7*wave(u,.25),0,0); P.rot('spine',6-8*wave(u,.25),0,3*w); P.rot('head',-44+6*w,0,0); P.rot('jaw',12+8*w,0,0); gait(P,u,{'leg_l':.05,'leg_r':.20},.52,.12,.45)
        for s,m,ph in (('l',1,q_[0]),('r',-1,q_[1])): v=(u+ph)%1.; on=v<.5; z=.26*(1-4*v) if on else .26*(-1+4*(v-.5)); P.ik('arm_'+s,[m*.21,.10+(0 if on else .13*math.sin((v-.5)*2*math.pi)),.42+z],keep=False)
    clip(c,'run',.52,run,True,speed=.52/.45/.52,events={'step':.05}); X=acts(c,st)
    X('sig_freed',2.0,None,[(.35,{'hips@':(0,-.10,0),'spine':(22,0,0),'head':(20,0,0),'uparm_l':(-40,0,-20),'uparm_r':(-40,0,20)}),(.60,{'hips@':(0,.03,.02),'spine':(-24,0,0),'head':(-34,0,0),'jaw':(34,0,0),'uparm_l':(-120,0,50),'uparm_r':(-120,0,-50),'forearm_l':(-20,0,0),'forearm_r':(-20,0,0)},'snap'),(1.0,{'hips@':(0,.01,.02),'spine':(-22,18,0),'head':(-34,10,12),'jaw':(38,0,0),'uparm_l':(-128,0,40),'uparm_r':(-110,0,-56)}),(1.4,{'hips@':(0,.02,.02),'spine':(-24,-18,0),'head':(-34,-10,-12),'jaw':(34,0,0),'uparm_l':(-110,0,56),'uparm_r':(-128,0,-40)})],ev={'voice':.55}); return X
def rake(X,name='atk1',s='r'):
    m=1 if s=='l' else -1; o='l' if s=='r' else 'r'; X(name,.95,.44,[(.35,{'hips@':(0,-.02,-.07),'spine':(-14,m*22,0),'head':(4,-m*14,0),'jaw':(18,0,0),'uparm_'+s:(-140,0,m*26),'forearm_'+s:(-30,0,0)}),(.47,{'hips@':(0,-.08,.16),'spine':(26,-m*26,0),'head':(-26,m*16,0),'jaw':(28,0,0),'uparm_'+s:(-40,0,-m*18),'forearm_'+s:(10,0,0),'leg_'+o+'>':(0,0,.20)},'snap'),(.66,{'hips@':(0,-.08,.13),'spine':(28,-m*30,0),'head':(-26,m*16,0),'uparm_'+s:(-20,0,-m*28),'leg_'+o+'>':(0,0,.20)})])
def bite(X,name='atk2'): X(name,1.05,.50,[(.38,{'hips@':(0,-.12,-.08),'spine':(10,0,0),'head':(-10,0,0),'jaw':(12,0,0),'uparm_l':(-30,0,30),'uparm_r':(-30,0,-30)}),(.50,{'hips@':(0,.03,.24),'spine':(26,0,0),'head':(-44,0,0),'jaw':(44,0,0),'uparm_l':(-84,0,-6),'uparm_r':(-84,0,6),'leg_r>':(0,.05,.26),'leg_l>':(0,0,.04,18)},'snap'),(.62,{'hips@':(0,-.04,.24),'spine':(30,10,0),'head':(-34,10,22),'jaw':(0,0,0),'uparm_l':(-80,0,-16),'uparm_r':(-80,0,16),'leg_r>':(0,0,.26),'leg_l>':(0,0,.04,18)},'snap'),(.80,{'hips@':(0,-.04,.18),'spine':(26,-14,0),'head':(-34,-10,-22),'leg_r>':(0,0,.26),'leg_l>':(0,0,.02,10)})])
def mutant_boil():
    def PU(c,hd):
        G=np.random.default_rng(5); L=[]
        for o,rad,n,a,b in ((hd+[.05,.17,-.02],.045,7,.009,.026),(hd+[-.07,.10,.0],.030,3,.008,.014),(c.pt('chest',(0,.10,-.16)),.075,9,.011,.034),(c.pt('spine',(.05,.06,.14)),.05,5,.008,.022),(c.h('uparm_r')+[0,.05,.02],.04,5,.008,.022),(c.at('thigh_r',.5)+[0,0,.08],.04,3,.008,.016)): L+=[(o+G.normal(size=3)*rad,a+(b-a)*G.random()**1.5) for _ in range(n)]
        return L
    c,hd,b,core,E_=mutant('mutant_boil','Boil',1,'Too full of pus to live long. One hand withered to a twig. Will not hit first.','his one good hand',24,('#b8a878','#7a6248','#a86a5a','#cdbf92','#a04a44'),H=1.10,hunch=48,neckf=26,hk=dict(w=.92,mz=.85,br=.8,er=.0265,esp=.042,iris='#7a98a0',noeye=''),bk=dict(w=1.08,belly=.05,arm=.92,leg=.85,ribs=1.5),hs=dict(l=dict(s=.50,curl=1.15,r=.85,long=.9),r=dict(curl=.45)),PU=PU)
    leash(c,.12); rags(c,.05,.20,.150,.130,lambda p,n,k:(mix(c_cloth(p,n,'#8a8468','#4a4434',3,2.,dirt='#4a3a20'),'#b89a3c',step(.1,.4,nz(p,11,4))*.6),.2),3)
    U=lambda p:b(p); w0,w1=c.h('forearm_l'),c.h('hand_l'); d=unit(w1-w0); R=c_frame(d,[0,.3,1]); c.mesh('bandage',tube('x',[w0+(w1-w0)*(.25+.70*i/30)+R@A([math.sin(i*1.25),0,math.cos(i*1.25)])*(.040-.010*i/30) for i in range(31)]+[w1+[.02,-.05,.03],w1+[.03,-.12,.03]],.0125,4,flat=.4),lambda p,n,k:(mix(c_cloth(p,n,'#b8ac88','#6a5c40',5),'#8a5a1c',step(.0,.35,nz(p,16))*.7),.2),bones=['forearm_l','hand_l'])
    c.std_cuts(); st=dict(pose={'hips@':(0,-.05,0),'head':(-22,0,14)},arm_l=(38,2,112),arm_r=(16,6,46),breath=2.4,sway=3,twitch=.6,stride=.26,step=1.05,lift=.03,limp=.7,waddle=8,swing=6,lean=10); X=ape_clips(c,st,.6); rake(X); bite(X)
    cw={'hips@':(0,-.20,-.03),'spine':(26,-14,0),'head':(-8,22,10),'uparm_r':(-112,0,30),'forearm_r':(-86,0,0),'uparm_l':(-30,0,-10)}; X('sig_cower',3.,None,[(.35,cw,'snap'),(1.2,{**cw,'spine':(30,-14,4)}),(1.8,{**cw,'head':(-20,-6,-6),'uparm_r':(-96,0,24)}),(2.4,cw)],ev={'voice':.3}); return c
def fur_(rgn,c1,c2,seed=0):
    def f(p,n,r,hz): k=step(-.04,.05,rgn(p)+.09*nz(p,8,seed)+.03*nz(p,40,seed)); return mix(r,c_hair(p,n,c1,c2,(0,1,.25),300,seed),k)
    return f
def mutant_paw():
    G={}
    def rgn(p): c=G['c']; a=p-c.h('head'); d=np.minimum(np.linalg.norm(p-c.h('uparm_r'),axis=1)-.17,np.linalg.norm(p-c.at('forearm_r',.4),axis=1)-.15); d=np.minimum(d,np.linalg.norm(p-c.at('thigh_l',.6),axis=1)-.13); d=np.minimum(d,np.linalg.norm(p-c.pt('chest',(0,.1,-.14)),axis=1)-.12); d=np.minimum(d,np.linalg.norm(a-[-.02,.17,-.05],axis=1)-.085); return -d
    c,hd,b,core,E_=mutant('mutant_paw','Paw',3,'Fur in patches, and one hand that went on growing. Uses it for a door-knocker, a chair and a hammer.','his own right hand',46,('#8a6248','#50342a','#6a4a44','#b08a68','#7a3a34'),H=1.20,hunch=44,neckf=30,arms=(.33,.31,.17),hk=dict(w=1.10,mz=1.18,br=1.5,er=.0200,esp=.046,jaw=1.15,iris='#a8641c'),bk=dict(w=1.42,d=1.3,arm=1.35,leg=1.2,ribs=.3,hump=.05,musc=.9),hs=dict(r=dict(s=1.85,curl=.62,r=1.35,claw=.030,fingers=4,long=.95),l=dict(curl=.45)),extra=lambda c,hd:G.update(c=c),patch=lambda p,n,r,hz:fur_(rgn,'#5a4028','#1c120c',2)(p,n,r,hz))
    # tufts that stand off the skin
    q=np.random.default_rng(4); V=Mesh()
    for o,rad,n in ((c.h('uparm_r'),.10,22),(c.pt('chest',(0,.12,-.15)),.09,20),(c.at('forearm_r',.4),.07,14),(hd+[-.02,.185,-.05],.05,16),(c.at('thigh_l',.6)+[.06,0,0],.06,8)):
        for s in onto(core,o+q.normal(size=(n,3))*rad,-.004): e=onto(core,[s+q.normal(size=3)*.012+[0,-.045,-.012]],.020)[0]; x=unit(np.cross(e-s,[.3,.2,1.])); V.add('x',A([s+x*.011,s-x*.011,e,s+[0,.004,-.006]]),[[0,1,2],[1,3,2],[3,0,2]],np.zeros((4,2)))
    c.mesh('tufts',V,lambda p,n,k:(c_hair(p,n,'#6a4c30','#1c120c',(0,1,.2),300),.15),p=5)
    leash(c,.22,-.02); rags(c,.05,.17,.170,.150,lambda p,n,k:(mix(c_leather(p,n,'#5a4430','#221710',2),'#8a7a5a',(np.abs(np.sin((p[:,1]+p[:,0]*.3)*70))>.96)*.6),.25),5,.05)
    wr=c.h('hand_l'); f=unit(wr-c.h('forearm_l')); c.mesh('shackle',Mesh()+tube('x',[wr-f*.050,wr-f*.018],.041,9)+links([wr-f*.034-[0,.040,0],wr-f*.034-[.01,.16,0]],.020,.005),IRON,rigid='forearm_l')
    c.std_cuts(); st=dict(pose={'hips@':(0,-.06,0),'spine':(4,0,-9),'head':(-22,0,8)},arm_l=(14,20,30),arm_r=(12,14,8),breath=1.8,sway=4,twitch=.3,stride=.34,step=1.10,lift=.05,limp=.35,waddle=14,swing=10,lean=8,gal=(0.,.12)); X=ape_clips(c,st); bite(X)
    sl=[(.45,{'hips@':(0,.03,-.08),'spine':(-22,-20,0),'head':(0,14,0),'jaw':(20,0,0),'uparm_r':(-152,0,-20),'forearm_r':(-34,0,0),'uparm_l':(-90,0,30)}),(.60,{'hips@':(0,-.14,.14),'spine':(38,12,0),'head':(-34,-8,0),'jaw':(30,0,0),'uparm_r':(-44,0,14),'forearm_r':(6,0,0),'uparm_l':(20,0,30),'leg_l>':(0,0,.22)},'snap'),(.82,{'hips@':(0,-.14,.12),'spine':(40,14,0),'head':(-34,-8,0),'uparm_r':(-40,0,16),'leg_l>':(0,0,.22)})]; X('atk1',1.2,.58,sl)
    X('sig_pound',2.2,None,sl[:2]+[(.95,{**sl[0][1],'leg_l>':(0,0,.22)}),(1.10,sl[1][1],'snap'),(1.45,{**sl[0][1],'leg_l>':(0,0,.22)}),(1.60,sl[1][1],'snap'),(1.85,sl[2][1])],ev={'thud':.58,'thud2':1.08,'thud3':1.58}); return c
def mutant_eyes():
    X_=[('e1','head',(.012,.158,.070),.0215,(.05,.5,1)),('e2','head',(-.066,.150,.038),.0150,(-.7,.4,1)),('e3','head',(.068,.052,.070),.0125,(.8,-.2,1)),('e4','head',(.078,.140,-.030),.0170,(1,.5,-.1)),('e5','head',(-.030,.176,-.030),.0190,(-.2,1,.1))]
    def ex(c,hd):
        for n,b,o,r,l in X_: e=hd+A(o); c.bone(n,b,e,e+[0,0,.03],.02,skin=False)
        for n,b,o in (('e6','chest',(.085,.10,.115)),('e7','chest',(-.055,.02,.125)),('e8','uparm_l',None),('e9','hand_r',None)): e=c.pt(b,o) if o else c.at(b,.10 if b=='uparm_l' else .48)+([.030,.062,.030] if b=='uparm_l' else [-.034,.012,-.012]); c.bone(n,b,e,e+[0,0,.03],.02,skin=False)
    c,hd,b,core,E_=mutant('mutant_eyes','Lookaway',5,'Eleven eyes and none of them any use. Smells you, hears you, and turns all of them your way.','nails and teeth',38,('#8c94a0','#4c5262','#7a6a84','#b4b4b0','#6a4a64'),H=1.16,hunch=36,neckf=34,hk=dict(w=1.12,mz=.95,br=.7,er=.0270,esp=.050,ear=1.7,iris='#c8ccc0'),bk=dict(w=1.15,arm=1.0,leg=1.0,ribs=1.2),hs=dict(l=dict(long=1.35,curl=.25),r=dict(long=1.35,curl=.25)),extra=ex)
    for n,r in [(q[0],q[3]) for q in X_]+[('e6',.0230),('e7',.0165),('e8',.0200),('e9',.0125)]:
        o=c.h(n); q=onto(core,[o],r*.12)[0]; g=unit(onto(core,[q],r*1.5)[0]-q); c.B(n)['h'][:]=q; c.eye(None,r,iris='#c4ccc8',white='#dcd2be',pupil='round',psize=.22,isize=.60,look=g+A([0,0,.15]),bone=n,pos=q,name='x'+n,tris=60,veins=.95)
        F=c_frame(g,[.2,.3,.9] if abs(g[2])<.9 else [0,1,.1]); c.mesh('lid'+n,tube('x',[q+g*r*.30+F@A([math.sin(t),0,math.cos(t)])*r*1.02 for t in np.linspace(0,2*np.pi,9)],r*.30,4,cap=False),lambda p,n_,k:(mix('#8a4a5a','#4c4458',.5+nz(p,60)),.5),rigid=c.B(n)['p'])
    for s in 'lr': next(p for p in c.parts if p['name']=='eye_'+s)['paint']; 
    leash(c,.30); rags(c,.05,.25,.155,.135,lambda p,n,k:(mix(c_cloth(p,n,'#6a5a3c','#33291a',6,2.,dirt='#2a2418'),'#7a2c24',(np.abs(p[:,0])<.018)*.6),.12),8,.09)
    c.std_cuts(); st=dict(pose={'hips@':(0,-.04,0),'head':(-14,0,-8)},arm_l=(62,10,34),arm_r=(48,18,52),breath=1.4,sway=4,twitch=.9,stride=.30,step=.95,lift=.10,waddle=4,swing=8,lean=2,look=3.2); X=ape_clips(c,st); rake(X,'atk1','l'); bite(X)
    X('sig_stare',3.,None,[(.5,{'head':(6,-34,-14)}),(1.1,{'head':(-4,34,16),'spine':(0,14,0)}),(1.35,{'head':(-6,0,0),'spine':(12,0,0),'hips@':(0,-.03,.05),'uparm_l':(20,0,10),'uparm_r':(20,0,-10)},'snap'),(2.5,{'head':(-10,0,4),'spine':(14,0,0),'hips@':(0,-.03,.05),'jaw':(16,0,0),'uparm_l':(20,0,14),'uparm_r':(20,0,-14)})],ev={'voice':1.4})
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            t=i/20.; lock=k['name'] in('atk1','atk2','run') or (k['name']=='sig_stare' and 1.3<t<2.7)
            if not lock: [P.rot(n,20*wave(i/(k['n']-1)*(1+j%3),j*.17),26*wave(i/(k['n']-1)*(1+(j+1)%3),j*.31),0) for j,n in enumerate(['e1','e2','e3','e4','e5','e6','e7','e8','e9','eye_l','eye_r'])]
    return c
def mutant_snout():
    PT=[(0,.070,.100),(0,.062,.165),(.012,.020,.215),(.022,-.045,.235),(.012,-.110,.232),(-.010,-.165,.240),(-.020,-.205,.268)]
    def ex(c,hd): [c.bone(f'tr{i}','head' if i==0 else f'tr{i-1}',hd+PT[i],hd+PT[i+1],.026,skin=False) for i in range(6)]
    def bl(p,n,r,hz): f=nz(p,7.5,3); r=mix(r,'#c0484e',step(.04,.14,f)*.85); return mix(r,'#e08a88',step(.05,.0,np.abs(f-.06))*.5)
    c,hd,b,core,E_=mutant('mutant_snout','Snout',6,'His nose became an arm. It is cleverer than he is, and steals for both.','rubber nose',48,('#a8a294','#6a6058','#8a7a72','#c4beb0','#b04248'),H=1.24,hunch=30,neckf=24,hk=dict(w=1.02,mz=.92,br=1.1,er=.0240,esp=.047,ear=2.1,nose=1.5,iris='#4a7a4a'),bk=dict(w=1.22,belly=.10,arm=1.12,leg=1.12,ribs=.2),hs={},extra=ex,patch=bl)
    P=spline([hd+[0,.070,.060]]+[hd+q for q in PT],25); u=np.linspace(0,1,25); rr=(.031-.017*u)*(1+.10*np.where(np.arange(25)%2,1,-1)); c.mesh('nose',tube('x',P,rr,8),lambda p,n,k:(mix(mix(mix('#c0585a','#a8a294',step(.0,.16,nz(p,11,2))),'#e8b0a4',step(.0,.7,-n[:,1]-n[:,2]*.3)*.5),'#6a2a34',(np.abs(np.sin(np.linalg.norm(p-hd,axis=1)*190))>.93)*.5),.75),bones=['head']+[f'tr{i}' for i in range(6)],p=3,flesh=True,dens=1.4)
    e=P[-1]; g=unit(P[-1]-P[-3]); F=c_frame(g,[0,1,0]); M=Mesh()
    for q in (0,2.1,4.2): v=F@A([math.sin(q),0,math.cos(q)]); M+=tube('x',[e-g*.012+v*.006,e+g*.018+v*.020,e+g*.040+v*.016,e+g*.050+v*.006],[.011,.0105,.008,.003],5)
    c.mesh('nosetips',M,lambda p,n,k:(mix('#d8686a','#8a2a3a',.5+nz(p,50)),.9),rigid='tr5')
    leash(c,.10); h=c.h('hips'); rags(c,.06,.30,.172,.160,lambda p,n,k:(mix(mix(c_cloth(p,n,'#7a7a86','#3c3c48',2,2.,dirt='#3a3222'),'#c0b48c',(np.abs(np.sin(np.arctan2(p[:,0],p[:,2]-h[2])*9))>.93)*.6),'#5a1818',step(.2,.45,nz(p,9,7))*.7),.12),9,.08)
    c.std_cuts(); c.cut('nose','tr1',.4,kind='flesh'); st=dict(pose={'hips@':(0,-.05,0),'head':(-10,0,4)},arm=(20,14,40),breath=2.,sway=4,twitch=.3,stride=.36,step=1.0,lift=.06,waddle=9,swing=16,lean=7); X=ape_clips(c,st); rake(X)
    X('atk2',1.25,.56,[(.42,{'hips@':(0,-.03,-.08),'spine':(-16,26,0),'head':(-14,38,0),'tr0':(-30,0,0),'tr1':(-30,20,0),'tr2':(-34,20,0),'tr3':(-20,0,0)}),(.60,{'hips@':(0,-.06,.16),'spine':(20,-26,0),'head':(-20,-34,0),'jaw':(20,0,0),'tr0':(-46,-10,0),'tr1':(-40,-14,0),'tr2':(-26,-10,0),'tr3':(10,0,0),'tr4':(16,0,0),'leg_l>':(0,0,.20)},'snap'),(.80,{'hips@':(0,-.06,.14),'spine':(20,-34,0),'head':(-20,-44,0),'tr0':(-20,-30,0),'tr1':(-10,-30,0),'tr2':(0,-20,0),'leg_l>':(0,0,.20)})])
    tp={'hips@':(0,.02,-.02),'spine':(-20,0,0),'head':(-26,0,0),'jaw':(26,0,0),'tr0':(-50,0,0),'tr1':(-44,0,0),'tr2':(-30,0,0),'tr3':(-10,0,0),'tr5':(24,0,0),'uparm_l':(-20,0,44),'uparm_r':(-20,0,-44)}; X('sig_trumpet',2.2,None,[(.35,{'spine':(16,0,0),'head':(14,0,0),'tr1':(30,0,0),'tr2':(40,0,0)}),(.62,tp,'snap'),(1.1,{**tp,'tr0':(-50,16,0),'tr2':(-34,14,0)}),(1.55,{**tp,'tr0':(-50,-16,0),'tr2':(-34,-14,0)})],ev={'voice':.6})
    for k in c.clips:
        for i,P_ in enumerate(k['fr']): w=1. if k['name'] in ('idle','walk','run') else .35; [P_.rot(f'tr{j}',7*w*wave(i/(k['n']-1)*2,-j*.13),9*w*wave(i/(k['n']-1),-j*.16),0) for j in range(1,6)]
    return c
ALL=[ogre,mutant_boil,mutant_paw,mutant_eyes,mutant_snout]
