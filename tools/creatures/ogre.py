"""The Mutagenic Ogre of area 25 and the four captives he breathes on. Everything grown on them came out of his own chest."""
from creatures.anim import *
IRON=lambda p,n,k:(c_metal(p,n,'#5c5852','#6e3a1a',.6,3),.42)
# ------------------------------------------------------------- small tools (old_war.py borrows them)
def c_frame(f,n): y=unit(f); n=A(n,float); z=unit(n-y*(n@y)); return np.stack([np.cross(y,z),y,z],1)
def vein(p,f,w=.06,seed=0): return step(w,0.,np.abs(fbm(p*f+.5*np.stack([noise3(p*f*.7+o+seed) for o in (3,17,41)],1)+seed*5.3,3)))
def ring(o,ax,r,t,seg=12,s=5,k=1.): F=c_frame(ax,[.13,.21,.97] if abs(unit(ax)[2])<.9 else [1,.1,0]); return tube('x',[A(o)+F@A([math.cos(q)*r,0,math.sin(q)*r*k]) for q in np.linspace(0,2*np.pi,seg+1)],t,s,cap=False)
def links(P,R=.030,r=.0075,seg=4):
    P=A(P,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(2,int(s[-1]/(R*1.45))); g=lambda q:A([np.interp(q,s,P[:,i]) for i in range(3)]); M=Mesh()
    for i in range(n):
        a,b=g(s[-1]*i/n),g(s[-1]*(i+1)/n); m=(a+b)/2; d=unit(b-a); x=unit(np.cross(d,[.12,1,.25] if abs(d[1])<.8 else [1,.1,.2])); x=x if i%2 else np.cross(d,x); h=R*1.05; w=R*.55; M+=tube('x',[m-d*h,m-d*h*.45+x*w,m+d*h*.45+x*w,m+d*h,m+d*h*.45-x*w,m-d*h*.45-x*w,m-d*h],r,seg,cap=False)
    return M
def keep_feet(d): return {'leg_l>':(0,0,0),'leg_r>':(0,0,0),**d}
def acts(c,st):
    def A_(name,dur,hit,keys,loop=False,ev=None,after=None):
        K=[(k[0],keep_feet(k[1]),*k[2:]) for k in keys]; K=([(0,keep_feet({}))] if K[0][0]>0 else [])+K+([(dur,keep_feet({}))] if K[-1][0]<dur else [])
        def f(P,t,u):
            stand(P,st); seq(P,t,K)
            if after: after(P,t,u)
        clip(c,name,dur,f,loop,events={**({'hit':hit} if hit else {}),**(ev or {})})
    return A_
def hold(P,sd,pos,Rw,k):
    if k<=0: return
    h='hand_'+sd; R0,p0=P.world(h); P.ik('arm_'+sd,p0*(1-k)+A(pos,float)*k,keep=False); up=P.world(P.c.B(h)['p'])[0]; U_,_,V=np.linalg.svd(R0*(1-k)+Rw*k); P.R[h]=up.T@(U_@V)
def stick(c,name,M,paint,at=None,dens=1.,crease=70,bump=None):
    """a mesh that rides on the skin: every point takes the joint weights of the skin nearest to it (or to its own at-point)"""
    from scipy.spatial import cKDTree; V=np.vstack([v for v,_,_ in M.parts.values()]); F=[]; o=0
    for v,f,_ in M.parts.values(): F.append(f+o); o+=len(v)
    h=c._hum; b=np.unique(h['F']); q=V if at is None else A(at); W=h['W'][b[cKDTree(h['X'][b]).query(q)[1]]]; W=W/(W.sum(1)[:,None]+1e-9)
    c.parts.append(dict(name=name,V=V,F=np.vstack(F),WW=W,paint=paint,bones=None,focus=(),dens=dens,bump=bump,crease=crease,flesh=False,p=6,rigid=None,jaw=False,shade=1.)); return c
def lay(c,P,off=.0): s=c.pts['surf'](P); return s+c.pts['N'](P)*off          # pull points on to the skin, then lift them
def face_skin(c,p,k,r,g,s=1.,seed=0,stubble=.7,lines=1.):
    """what makes a cheek a cheek: pores, liver spots, broken veins, forehead lines, crow's feet, stubble, grime in the folds. s = head size against a man's"""
    pt=c.pts; eL,eR=pt['eye_l'],pt['eye_r']; ey=(eL+eR)/2; h=c.h('head'); a=(p-ey)/s; R=pt['eye_r_']/s; f=step(.21,.13,np.linalg.norm((p-(ey-[0,.02*s,.08*s]))/s,axis=1))*(p[:,1]>pt['chin'][1]-.05*s)
    m=f>0; 
    if not m.any(): return r,g
    q=(p[m]-ey)/s; F=f[m]; x=r[m].copy(); G=g[m].copy(); cv=k.cav[m]; ax=np.abs(q[:,0])
    b=nz(q,30,seed); b2=nz(q,17,seed+3); x=mix(x,'#7c3c34',step(.08,.34,b2)*.42*F); x=mix(x,'#5f6a48',step(.10,.36,-b2+.1*b)*.34*F); x=mix(x,'#6b4a2c',step(.24,.34,nz(q,58,seed+5))*.45*F); x=mix(x,'#d0b894',step(.16,.4,nz(q,44,seed+8))*.22*F)
    w1=worley(q*360)[0]; x=x*(1-.34*step(.42,.12,w1)*F)[:,None]; x=x*(1+.20*noise3(q*230+seed)*F)[:,None]                                                                            # pores, grain
    chk=np.exp(-((ax-.036)/.024)**2-((q[:,1]+.040)/.026)**2)+np.exp(-(ax/.020)**2-((q[:,1]+.035)/.022)**2); x=mix(x,'#8c2f34',np.clip(chk,0,1)*F*(.30+.55*vein(q,46,.10,seed+2)))              # broken veins on cheeks and nose
    y=q[:,1]-R*1.9; wv=np.abs(np.sin(np.pi*(y/.0125+.9*noise3(q*[30,14,30]+seed)+.35*np.cos(q[:,0]*46)))); fh=step(0,.008,y)*step(.078,.050,y)*step(.070,.045,ax)*(q[:,2]>-.06); x=mix(x,x*.42,step(.30,.04,wv)*fh*F*.75*lines); x=mix(x,'#c8ae88',step(.62,.95,wv)*fh*F*.14*lines)
    cf=np.hypot(ax-abs(eL[0]-ey[0])/s,q[:,1]); an=np.arctan2(q[:,1],ax-abs(eL[0]-ey[0])/s); x=mix(x,x*.45,step(.35,.05,np.abs(np.sin(an*7.5+2*noise3(q*40))))*step(R*1.35,R*1.7,cf)*step(R*3.6,R*2.2,cf)*F*.62*lines)     # crow's feet and bags
    st=step(pt['mouth'][1]+.028*s,pt['mouth'][1]-.004*s,p[m][:,1])*step(.03,.08,np.linalg.norm((p[m]-pt['mouth'])/s*[.62,1.6,1],axis=1)+.03); x=mix(x,'#1e1814',np.clip(st*stubble*(.25+.75*step(.30,.62,noise3(q*[420,300,420]+seed+4))),0,1)*F*.62)
    x=mix(x,'#2a2016',np.clip(-cv*1.7,0,.65)*F); x=mix(x,'#33291a',step(.05,.42,nz(q*[1,.45,1],21,seed+9)-.4*cv)*.42*F); r=r.copy(); g=g.copy(); r[m]=x; g[m]=np.where(F>.3,np.minimum(G,.17),G); return r,g
def relax(c,centres,rad,it=8):
    """smooths the body mesh round some points (hard edges that strong morphs leave)"""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from creatures.human import _vnorm
    h=c._hum; X=h['X']; F=h['F']; V=c.parts[0]['V']; ix=cKDTree(X).query(V)[1]; e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); L=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(X),)*2).tocsr(); L.data[:]=1; d=np.asarray(L.sum(1)).ravel()[:,None]+1e-9; w=np.max([step(r,r*.45,np.linalg.norm(X-A(o),axis=1)) for o,r in zip(centres,rad)],0)[:,None]*(np.asarray(L.sum(1))>0)
    for _ in range(it): X+=w*.6*((L@X)/d-X)
    c.parts[0]['V']=X[ix]; c.parts[0]['N']=_vnorm(X,F)[ix]
# ------------------------------------------------------------- disease
def pusts(c,groups,skincol,seed=1,avoid=(),burst=.18):
    """weeping pustules that rise out of the skin with a wide foot in the colour of the skin. groups=[(point,spread,count,rmin,rmax)] -> list (centre,normal,r,burst) for the skin paint"""
    g=np.random.default_rng(seed); L=[]
    for o,sp,n,a,b in groups:
        k=tr=0
        while k<n and tr<n*12:
            tr+=1; q=A(o)+g.normal(size=3)*sp; s=c.pts['surf'](q[None])[0]; N=c.pts['N'](q[None])[0]; r=a+(b-a)*g.random()**1.8
            if any(np.linalg.norm(s-x[0])<(r+x[2])*.9 for x in L) or any(np.linalg.norm(s-A(x))<e+r for x,e in avoid): continue
            L.append((s,N,r,g.random()<burst)); k+=1
    M=Mesh(); at=[]
    for s,N,r,bu in L:
        F=c_frame(N,[.1,.2,1]) if abs(N[2])<.9 else c_frame(N,[1,.1,0]); m=10 if r>.02*c.H/1.75 else 8; pr=[(1.36,-.30),(1.10,.06),(.92,.30),(.62,.52),(.30,.64)]+([(0,.67)] if not bu else [(0,.34)]); V=[]; w=1+.12*g.normal(size=m)
        for q,y in pr[:-1]: V+=[s+F@A([math.sin(t)*q*r*w[i],y*r,math.cos(t)*q*r*w[i]]) for i,t in enumerate(np.linspace(0,2*np.pi,m,endpoint=False))]
        V.append(s+F@A([0,pr[-1][1]*r,0])); K=len(pr)-1; f=[]
        for j in range(K-1):
            for i in range(m): a,b_=j*m+i,j*m+(i+1)%m; f+=[[a,b_,a+m],[b_,b_+m,a+m]]
        f+=[[(K-1)*m+i,(K-1)*m+(i+1)%m,K*m] for i in range(m)]; M.add('x',A(V),f,np.zeros((len(V),2))); at+=[s]*len(V)
    C=A([x[0] for x in L]); NN=A([x[1] for x in L]); R=A([x[2] for x in L]); B=A([x[3] for x in L]); f_=1.75/c.H
    def paint(p,n,k):
        i=np.argmin(np.linalg.norm(p[:,None]-C[None],axis=2)-R*.5,1); q=p-C[i]; t=(q*NN[i]).sum(1)/R[i]; rad=np.linalg.norm(q-NN[i]*(t*R[i])[:,None],axis=1)/R[i]; x=step(.98,.30,rad+.12*nz(p*f_,40)); r=mix(mix(skincol,'#8e2f33',.72),'#a8583c',step(0,.45,x)); r=mix(r,mix('#d2c27c','#a89242',.5+nz(p,18,3)),step(.45,.9,x)); r=mix(r,'#6e2030',vein(p*f_,34,.05,4)*step(1.3,.5,rad)*.6)
        r=np.where((B[i]&(rad<.48))[:,None],mix('#480c12','#8a6a30',step(-.1,.3,nz(p*f_,50))),r); return r*(1+.18*nz(p*f_,60))[:,None],.12+.40*step(.8,1.,x)
    stick(c,'pustules',M,paint,at,dens=1.2,crease=180); return L
def pust_skin(L,p,r,g,drip=7.,seed=0):
    """inflamed skin round each pustule, and the pus that runs down from the big ones"""
    red=np.zeros(len(p)); wet=np.zeros(len(p))
    for s,N,R,b in L:
        q=p-s; d=np.linalg.norm(q,axis=1); red=np.maximum(red,step(R*3.,R*1.3,d)); m=(q[:,1]<0)&(q[:,1]>-R*drip)
        if R>.012: w=np.abs(q@unit(np.cross(N,[0,1,.01]))+.25*R*np.sin(q[:,1]/R*1.7+s[0]*90)); dn=np.abs(q@unit(N*[1,0,1]+1e-6)); wet=np.maximum(wet,m*step(R*.38,R*.10,w)*step(R*2.8,R*1.2,dn)*step(-R*drip,-R*drip*.6,q[:,1]))
    r=mix(r,'#8e2f33',red*.72*np.clip(.85+.6*nz(p,14,seed),0,1)); r=mix(r,'#b8a452',wet*.7); return r,np.clip(g+.03*red+.32*wet,0,.55)
def sick(c,base,second,dark,L=(),k0=.62,seed=0,extra=None,hair=None,dirt=1.,fs=1.,stub=.7,lines=1.):
    """diseased living skin over the photo skin: sallow base, second tone in patches, livid marbling, blood in hands, feet, knees and elbows, dirt low down, coarse hair where hair(p,n) says"""
    f=1.75/c.H; ex=[c.t('hand_l'),c.t('hand_r'),c.t('foot_l'),c.t('foot_r')]; jt=[c.h(b+s) for b in ('forearm_','shin_','hand_') for s in 'lr']
    def fn(p,n,k):
        q=p*f; ph=getattr(k,'skin',None); ph=np.tile(col('#b98a6c'),(len(p),1))*(.95+.25*nz(q,50,2))[:,None] if ph is None else ph; r=tint(ph,base,k0); r=mix(r,tint(ph,second,.85),step(-.25,.35,nz(q,3.,seed)+.4*nz(q,11,seed+1))*.75)
        d=np.min([np.linalg.norm(p-e,axis=1) for e in ex],0)*f; j=np.min([np.linalg.norm(p-e,axis=1) for e in jt],0)*f; r=mix(r,tint(ph,dark,.8),step(.30,.05,d+.06*nz(q,9,seed+2))*.7); r=mix(r,'#8a4a42',step(.12,.04,j+.03*nz(q,12,seed))*.45); r=mix(r,'#8a4a42',step(.40,.9,nz(q,5.2,seed+5)+.45)*.40)
        r=mix(r,'#5c3f58',vein(q,3.4,.045,seed+3)*.30); r=mix(r,'#46585a',vein(q,8.,.05,seed+4)*.28*step(-.1,.3,nz(q,4,seed+9))); r=mix(r,dark,np.clip(-k.cav*1.2,0,.55)); r=r*(1+.14*nz(q,34,seed+4))[:,None]
        r=mix(r,'#2e2618',step(.0,.5,nz(q*[1,.5,1],7,seed+6)+.45*step(.55,.05,q[:,1])-.35*k.cav)*.55*dirt); g=.13+.12*step(.1,.5,nz(q,6,seed+7))
        if hair is not None: r=mix(r,'#1c140e',np.clip(hair(p,n),0,1)*step(.12,.42,noise3(q*[260,34,150]+seed))*.75)
        if ph is not None and getattr(k,'skin',None) is not None: r,g=face_skin(c,p,k,r,g,fs,seed,stub,lines)
        if len(L): r,g=pust_skin(L,p,r,g,seed=seed)
        if extra: r,g=extra(p,n,k,r,g)
        return r,g
    return fn
OGF={'forehead/forehead-nubian-incr':1.,'forehead/forehead-scale-vert-decr':1.3,'forehead/forehead-trans-backward':.35,'head/head-scale-vert-decr':1.,'head/head-square':.6,'eyebrows/eyebrows-trans-forward':1.7,'eyebrows/eyebrows-trans-down':.7,'nose/nose-scale-horiz-incr':1.7,'nose/nose-scale-depth-incr':1.2,'nose/nose-flaring-incr':1.8,'nose/nose-volume-incr':1.2,'nose/nose-width2-incr':1.3,'nose/nose-hump-incr':1.3,'nose/nose-point-down':.8,'asym/asym-nose-3-l':1.3,
 'mouth/mouth-scale-horiz-incr':1.7,'mouth/mouth-lowerlip-volume-incr':1.2,'mouth/mouth-angles-down':1.,'asym/asym-mouth-1-l':1.5,'chin/chin-prognathism-incr':2.4,'chin/chin-width-incr':1.8,'chin/chin-bones-incr':1.8,'chin/chin-prominent-incr':1.,'cheek/l-cheek-volume-incr':1.6,'cheek/r-cheek-volume-decr':1.2,'cheek/*-cheek-bones-incr':1.5,'asym/asym-jaw-1-l':1.5,'asym/asym-temple-1-l':1.5,'asym/asym-top-1-l':1.5,
 'eyes/l-eye-scale-incr':2.2,'eyes/r-eye-scale-decr':.3,'eyes/l-eye-trans-down':.6,'eyes/l-eye-trans-out':.9,'eyes/r-eye-bag-incr':1.5,'eyes/l-eye-bag-incr':1.2,'ears/l-ear-scale-incr':1.5,'ears/l-ear-wing-incr':1.5,'ears/r-ear-flap-incr':1.5,'ears/*-ear-shape-pointed':.6,'neck/neck-double-incr':1.5,'neck/neck-scale-horiz-incr':1.5,'head/head-fat-incr':.6,
 'stomach/stomach-pregnant-incr':1.3,'stomach/stomach-navel-in':1.4,'torso/torso-scale-horiz-incr':1.3,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':.5,'armslegs/*-upperarm-shoulder-muscle-incr':1.5,'armslegs/*-upperarm-muscle-incr':1.,'expression/units/caucasian/nose-left-elevation':1.,'expression/units/caucasian/mouth-upward-retraction':.7}
def ogre():
    """book: 9 ft, horned, animal hides (sheepskins and sackcloth are his bed), diseased flesh, weeping pustules, bulging eyes one larger than the other, keys on a chain round his neck, club, breath that changes you, snores like a bull, carves birds out of logs, eats gnomes. Ours: gnome boots nailed to the club, gnome hats and a carved bird at the belt, a goitre that swells before he breathes"""
    c=Creature('ogre','The Mutagenic Ogre','trogs','a25',32,note='Snores like a bull, sings about cracking bones, carves birds. Do not let him breathe on you.',weapon='tree trunk with gnome boots nailed on',mass=520,tex=2048); c.uvshare=.5; G=np.random.default_rng(7); SH={}
    BIG=lambda p,o,r,h:h*np.exp(-((p-A(o))**2).sum(1)/r**2)
    def disp(p,n):
        e=A([.110,2.48,.33]); d=BIG(p,e+[.02,.075,-.02],.055,.040)+BIG(p,e+[.080,.0,-.05],.060,.040)+BIG(p,e+[.02,-.085,-.02],.050,.030)+BIG(p,e+[.09,.20,-.20],.10,.055)+BIG(p,[-.150,2.70,.12],.060,.030)+BIG(p,[.160,2.70,.10],.060,.030)+BIG(p,[.36,2.06,-.10],.16,.045)
        return d+.030*step(.2,.6,nz(p,2.2,5))*(p[:,1]<2.2)*(p[:,1]>1.2)*(np.abs(p[:,0])<.5)+.008*nz(p,7,3)*(p[:,1]>.9)
    P_=lambda p,n,k:SH['paint'](p,n,k)
    pt=human(c,H=2.75,age=.72,muscle=.85,weight=1.15,hunch=27,neckf=20,armdown=54,elbow=20,stance=8,toeout=20,curl_l=.32,curl_r=1.,skin='middleage_lightskinned_male_diffuse',prop={'head':1.42,'hand':1.30,'finger':(.95,1.25),'forearm':(1.05,1.28),'uparm':(1.10,1.15),'thigh':(.76,1.22),'shin':(.76,1.25),'foot':1.25,'torso':(1.04,1.18),'neck':(.7,1.35)},face=OGF,disp=disp,hide=lambda X:(X[:,1]<1.30)&(X[:,1]>1.02)&(np.abs(X[:,0])<.62),paint=P_,skindetail=1.6,mouth=.35)
    hd=c.h('head'); eL,eR=pt['eye_l'],pt['eye_r']; hx=c._hum['X']; hb=c._hum['b']; print('eyes',eL.round(3),eR.round(3),pt['eye_r_'],'nose',A(pt['nose']).round(3),'chin',A(pt['chin']).round(3),'mouth',A(pt['mouth']).round(3),'ear',pt['ear_l'].round(3),'head',hd.round(3))
    relax(c,[pt['mouth']+A([m*x,y,z]) for m in (1,-1) for x,y,z in ((.135,-.03,-.07),(.115,-.085,-.05),(.15,.03,-.09))],[.075,.06,.07]*2,10)
    RL,RR=.080,pt['eye_r_']*1.06; eL=eL+[.022,-.010,-.004]; NS=A([.012,eR[1]-.095,eR[2]+.115])
    c.eye('l',RL,pos=eL,iris='#b8a02c',white='#c8b880',psize=.26,isize=.52,look=(-.05,.05,1),veins=1.1,tris=200); c.eye('r',RR,pos=eR+[0,0,.004],iris='#8a7a34',white='#bdac80',psize=.36,isize=.62,look=(.06,.02,1),veins=.8)
    ch,hp_=c.h('chest'),c.h('hips'); av=[(eL,.105),(eR,.055),(pt['mouth'],.12),(NS,.06)]
    PL=pusts(c,[(eL+[.07,.17,-.10],.055,9,.010,.034),(eL+[.09,-.12,-.05],.045,6,.007,.020),(eR+[-.05,.11,-.02],.035,3,.007,.014),(pt['chin']+[-.08,.02,.0],.05,4,.007,.016),(c.h('uparm_l')+[.02,.10,.06],.10,8,.014,.050),(c.at('uparm_l',.7),.08,5,.010,.028),(c.at('chest',.35)+[-.16,0,.45],.11,9,.012,.042),(c.at('spine',.4)+[.18,0,.5],.10,8,.012,.040),(c.at('forearm_l',.5)+[0,.05,.1],.07,6,.010,.026),(c.h('hand_r')+[-.03,.03,.02],.05,4,.008,.016),(c.at('shin_r',.35)+[-.05,0,.15],.07,6,.010,.030),(c.at('shin_l',.45)+[.05,0,.15],.07,5,.010,.028),(c.at('chest',.7)+[-.14,.05,-.35],.12,8,.014,.050)],'#948a68',3,avoid=av)
    ha=lambda p,n:np.maximum(step(.50,.28,np.linalg.norm(p-c.at('forearm_r',.5),axis=1)),np.maximum(step(.40,.2,np.linalg.norm(p-c.at('forearm_l',.6),axis=1)),np.maximum(step(.34,.10,np.linalg.norm(p-(c.at('chest',.55)+[0,0,.42]),axis=1)),step(.95,.6,p[:,1])*.8)))*step(-.3,.2,nz(p,3,8))
    def ex(p,n,k,r,g):
        q=p-hd; e1=np.linalg.norm(p-eL,axis=1); e2=np.linalg.norm(p-eR,axis=1); r=mix(r,'#8a3238',step(.150,.078,e1)*.72); r=mix(r,'#5e3440',step(.075,.036,e2)*.65); no=np.linalg.norm((p-NS)*[1,1,.7],axis=1); r=mix(r,'#8c4648',step(.085,.03,no+.02*nz(p,20))*.38); g=np.where(e1<.13,np.minimum(g,.18),g)
        mo=np.linalg.norm((p-pt['mouth'])*[.62,1.2,1],axis=1); r=mix(r,'#4e2028',step(.075,.045,mo)*.55); r=mix(r,'#6a1614',step(.10,.05,mo+.03*nz(p*[1,.4,1],22,2))*(p[:,1]<pt['mouth'][1]+.02)*.55); r=mix(r,'#7a7a34',step(-.02,.25,nz(p*[1,.35,1],12,6))*step(.18,.06,np.linalg.norm((p-pt['chin'])*[1,.6,1],axis=1))*.4)
        br=np.exp(-((p[:,1]-(eR[1]+.055))/.018)**2)*(p[:,2]>eR[2]-.03)*step(.0,.35,noise3(p*[210,30,60])); r=mix(r,'#241a12',br*.6); o=ch+[-.10,.10,0]; sc=step(.020,.008,np.abs((p-o)@unit([.8,.55,0])))*(p[:,2]>ch[2]+.2)*(np.abs((p-o)@unit([-.55,.8,0]))<.20); return mix(r,'#c09a86',sc*.8),g
    SH['paint']=sick(c,'#a0946c','#8a8a66','#5a4048',PL,.70,2,ex,ha,fs=2.05,stub=.8)
    # a hot swollen rim round the big eye
    a_=np.linspace(0,2*np.pi,25); rim=[]
    for t in a_: a=A([math.cos(t)*RL*1.04,math.sin(t)*RL*(.80 if math.sin(t)>0 else .86)-.002,0]); rim.append(eL+[a[0],a[1],math.sqrt(max(0,(RL*1.06)**2-a[0]**2-a[1]**2))+.002+.010*abs(math.sin(t))])
    c.mesh('lids_l',tube('x',rim,.0165+.006*np.abs(np.sin(a_)),8,cap=False),lambda p,n,k:(mix(mix(mix('#7a3a38','#7a6a50',.4+nz(p,24)),'#a89250',step(.15,.5,nz(p,34,2))*.6),'#4a1a20',vein(p,17,.07,3)*.6)*(1+.30*nz(p,75)-.25*step(.4,.1,worley(p*170)[0]))[:,None],.15),rigid='head',dens=1.4,crease=180)
    # teeth and tusks, drool
    lt=hx[np.unique(hb['f_helper-lower-teeth'])]; ut=hx[np.unique(hb['f_helper-upper-teeth'])]; T,T2=Mesh(),Mesh(); zf=lambda V,x:V[np.abs(V[:,0]-x)<.018][:,2].max() if (np.abs(V[:,0]-x)<.018).any() else V[:,2].max()-.03
    ly,uy=lt[:,1].max(),ut[:,1].min(); w=np.abs(lt[:,0]).max()
    for x,l,r_,o in ((-.80,.085,.016,-.012),(-.46,.040,.012,0),(-.12,.046,.013,0),(.22,.034,.012,0),(.50,.040,.012,.004),(.82,.115,.020,.022)): z=zf(lt,x*w*.92)+.010; T+=tube('x',[(x*w*.94,ly-.095,z-.020),(x*w,ly-.035,z-.004),(x*w+o*.4,ly+l*.30,z+.012),(x*w+o*1.2,ly+l*.72,z+.012),(x*w+o*1.5,ly+l,z+.002)],[r_,r_*1.05,r_*.95,r_*.6,r_*.10],9)
    for x,l,r_ in ((-.62,.040,.013),(-.25,.030,.013),(.10,.044,.014),(.62,.038,.012)): z=zf(ut,x*w*.92)+.006; T2+=tube('x',[(x*w,uy+.03,z-.008),(x*w,uy-l*.4,z),(x*w*1.05,uy-l,z-.004)],[r_,r_*.8,r_*.15],6)
    TP=lambda p,n,k:(mix(mix('#b8a46a','#6a4a20',step(-.15,.45,nz(p,24))),'#2c1a10',step(ly+.012,ly-.012,p[:,1]+.01*nz(p,40))*.7),.4); c.mesh('tusks',T,TP,rigid='jaw',dens=1.3,crease=180); c.mesh('fangs',T2,TP,rigid='head',dens=1.3,crease=180)
    lp=lay(c,(pt['mouth']+A([.050,-.035,.01]))[None],.004)[0]; c.bone('drool','jaw',lp,lp-[0,.20,0],.01,spring=(.25,.2,1.),skin=False); c.mesh('drool',tube('x',[lp+[0,.01,0],lp-[0,.05,-.004],lp-[0,.13,-.006],lp-[0,.165,-.005],lp-[0,.185,-.005]],[.007,.0028,.0022,.0065,.002],6)+tube('x',[lp+[-.09,.004,-.004],lp+[-.092,-.05,.0],lp+[-.092,-.085,.0]],[.005,.002,.0045],5),lambda p,n,k:(mix('#a8a462','#7c7c44',.5+nz(p,20)),.6),rigid='drool')
    # horns: a tower, and one that he broke off and capped
    bR,bL=lay(c,A([hd+[-.125,.27,.02],hd+[.135,.27,.0]]),-.03); PR=spline([bR+v for v in ([.05,-.10,.01],[0,0,0],[-.10,.075,-.03],[-.25,.13,-.03],[-.36,.27,.03],[-.34,.44,.13],[-.27,.52,.20])],34); PLh=spline([bL+v for v in ([-.05,-.10,.01],[0,0,0],[.11,.06,-.05],[.24,.02,-.07],[.32,-.10,-.02],[.30,-.21,.07])],24)
    HP=lambda o:(lambda p,n,k:((lambda t:(mix(mix(tint(photo(p,n,'horn',.35),'#5a4a38',.55),tint(photo(p,n,'horn',.35),'#a08c66',.6),step(.10,.8,t)),'#17100c',np.clip(-k.cav*1.5,0,.6)+.35*step(.2,.0,t)),.22))(np.linalg.norm(p-o,axis=1)/.62)))
    for n,P,r0,r1 in (('horn_r',PR,.076,.006),('horn_l',PLh,.074,.040)): c.bone(n,'head',P[0],P[-1],.05,skin=False); u=np.linspace(0,1,len(P)); c.mesh(n,tube('x',P,(r0+(r1-r0)*u**1.15)*(1+.055*np.where(np.arange(len(P))%2,1,-1)*(u<.88)),12),HP(P[0]),rigid=n,dens=1.1)
    e=PLh[-1]; d=unit(PLh[-1]-PLh[-2]); c.mesh('horncap',tube('x',[e-d*.05,e-d*.045,e+d*.01,e+d*.03],[.050,.052,.050,.030],10)+ring(PR[17],PR[18]-PR[16],.066,.010,12,5)+links([PR[17]-[0,.060,0],PR[17]-[.01,.24,-.01]],.028,.007),IRON,rigid='head')
    # goitre: sunk into the throat, same skin, the collar of fleece and the chain cover its foot
    go=pt['chin']+A([.055,-.125,-.045]); c.bone('sac','chest',go,go+[0,-.05,.05],.05,skin=False); SV=[(go,.105),(go+A([-.085,.02,-.01]),.070),(go+A([.05,-.075,.0]),.070),(go+A([.09,.045,-.03]),.060)]; sac=lambda p:smin(np.min([np.linalg.norm(p-o,axis=1)-r for o,r in SV],0),cap(p,go+[0,.05,-.16],go,.13,.09),.06)-.004*noise3(p*18)
    def gp(p,n,k): r,g=SH['paint'](p,n,k); f=step(-.02,.07,p[:,2]-go[2]+.03*nz(p,8)); r=mix(r,mix('#94563f','#a8864c',step(-.2,.3,nz(p,7,2))),f*.65); return mix(r,'#5e2844',vein(p,9,.06,3)*.7*f),.18+.2*f
    c.part('goitre',sac,go-.26,go+.26,.011,1300,gp,rigid='sac',dens=1.1,bump=lambda p:.004*vein(p,9,.09,3)+.0016*nz(p,60))
    # keys on their chain
    raw=A([ch+[0,.40,.22]+A([.36*math.sin(q),.10-.34*max(0,math.cos(q))**1.1+.10*max(0,-math.cos(q)),.40*math.cos(q)]) for q in np.linspace(-np.pi,np.pi,41)]); cs=lay(c,raw,.030); cs=np.vstack([cs[:1],(cs[:-2]+cs[1:-1]*2+cs[2:])/4,cs[-1:]]); stick(c,'neckchain',links(cs,.060,.0125),IRON,dens=.7)
    lo=lay(c,cs[20][None],.045)[0]; kb=lo-A([0,.11,-.035]); c.bone('keys','chest',lo,lo-[0,.30,-.02],.05,spring=(.25,.2,1.),skin=False); K=Mesh()+ring(kb,[.15,.30,1],.088,.0125,16,5)
    for i,(an,L,bw) in enumerate(((-40,.25,.045),(-15,.33,.054),(9,.24,.040),(30,.30,.048),(54,.21,.038))):
        t=math.radians(an); o=kb+A([math.sin(t),-math.cos(t),0])*.088+[0,0,.016*(i%2)+.006]; d=unit(A([math.sin(t)*.7,-math.cos(t),.03-.02*(i%2)])); x=unit(np.cross(d,[0,0,1.])); K+=ring(o+d*bw*.8,np.cross(d,x),bw,.0100,10,5)+tube('x',[o+d*bw*1.8,o+d*L],[.0125,.0115],6)+ring(o+d*bw*1.9,d,.013,.005,8,4)
        for j in range(2+i%2): b=o+d*(L-.016-.036*j); K+=tube('x',[b,b+x*(.060-.012*j)],[.0125,.0125],4)
    c.mesh('keys',K,lambda p,n,k:(np.where((np.sin(p[:,0]*46+1.2)>.55)[:,None],c_metal(p,n,'#b08438','#5a3c16',.3,5),c_metal(p,n,'#7a766e','#8a4a1c',.5,2)),.45),rigid='keys',dens=1.3)
    # clothes: sackcloth skirt, spotted cow hide over it, a sheepskin over the left shoulder
    hy=hp_[1]; kn=c.h('shin_l')[1]; an_=lambda p:np.arctan2(p[:,0],p[:,2]-hp_[2]-.05); fold=lambda p:np.sin(an_(p)*11+2*noise3(p*2))
    def cl_sack(p,n,k):
        r=tint(photo(p,n,'cloth_sack',.55),'#75623f',.55); a=an_(p)*.45; y=p[:,1]-hy
        for (u,v,s,cl) in ((-.26,-.22,.09,'#5e4a44'),(.42,-.30,.085,'#4f5838'),(1.0,-.12,.10,'#6a3a28')): x,z=a-u+.12*(y-v),y-v; m=np.maximum(np.abs(x),np.abs(z)); r=np.where((m<s)[:,None],tint(photo(p,n,'cloth_tweed',.3),cl,.75),r); r=mix(r,'#b8a878',(np.abs(m-s)<.008)*(np.sin((x+z)*150)>0)*.9)
        r=r*(1+.30*fold(p)*step(hy,hy-.3,p[:,1]))[:,None]; r=mix(r,'#3a2c16',step(-.05,.4,nz(p*[1,.45,1],5,2)+.6*step(kn+.35,kn,p[:,1])-.1)*.75); return mix(r,'#5a1812',step(.22,.40,nz(p,6,9))*.7),.07
    dress(c,'sackskirt',lambda p,n,w:np.minimum(hy+.10-p[:,1],p[:,1]-(kn+.10+.12*step(-.05,-.25,p[:,2]-hp_[2])+.07*noise3(p*[9,0,9])+.05*np.abs(noise3(p*[26,0,26])))),off=.030,group='f_helper-skirt',paint=cl_sack,push=lambda p,n:.030*fold(p)*step(hy,hy-.35,p[:,1])+.02,smooth=2,dens=.8,thick=.010)
    def cow(p,n,k): f=noise3(p*3.1+4); ph=photo(p,n,'fur_wool',.5); r=np.where((f>-.05+.05*nz(p,30))[:,None],tint(ph,'#4a2c1a',.85),tint(ph,'#a89878',.6))*(.8+.45*noise3(p*[170,24,170])+.25*fold(p))[:,None]; return mix(r,'#2a1c10',step(.0,.45,nz(p,5,5))*.6),.08
    dress(c,'cowhide',lambda p,n,w:np.minimum(np.minimum(hy+.13-p[:,1],p[:,1]-(kn+.22-.28*np.exp(-((an_(p)-.55)/.35)**2)+.05*noise3(p*[14,0,14]))),(1.25+.12*noise3(p*[0,9,0])-np.abs(an_(p)-.15))*.3),off=.062,group='f_helper-skirt',paint=cow,push=lambda p,n:.030*fold(p)*step(hy,hy-.35,p[:,1])+.03,bump=lambda p:.004*noise3(p*[170,24,170]),smooth=3,thick=.016)
    def wo(p,n,k): ph=photo(p,n,'fur_wool',.42); r=tint(ph,'#a09270',.55); r=mix(r,'#4a3a22',step(-.1,.45,nz(p,4,3)-.5*k.cav)*.75); r=r*(.72+.42*clump(p)+.38*noise3(p*[95,20,95]+3))[:,None]; return mix(r,'#541410',step(.18,.42,nz(p,5,9))*.75),.05
    ua=unit(c.t('uparm_l')-c.h('uparm_l')); clump=lambda p:1-worley(p*11+.7*np.stack([noise3(p*9+o) for o in (0,7,13)],1))[0]
    def wreg(p,n,w): d=np.minimum(p[:,0]*.86+(p[:,1]-ch[1])*.50-.02+.05*noise3(p*6),p[:,1]-(ch[1]-.12+.10*noise3(p*5))); d=np.minimum(d,(.5-w(['forearm_l','hand_l','head']))*.1); d=np.minimum(d,np.linalg.norm((p-c.at('neck',.7))*[1,1,.8],axis=1)-.27); d=np.minimum(d,np.maximum(2.02-p[:,1]+.25*np.abs(p[:,0]),-p[:,2]-.02)*.8); return np.minimum(d,np.where(w('uparm_l')>.5,.24-(p-c.h('uparm_l'))@ua+.05*noise3(p*8),9))
    dress(c,'fleece',wreg,off=.045,paint=wo,push=lambda p,n:.050*clump(p)-.012,sub=0,smooth=2,thick=.026,bump=lambda p:.010*clump(p)+.006*noise3(p*[70,22,70]),dens=.9)
    V=c.parts[-1]; vv,ff=V['V'],V['F']; nn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]); ar=np.linalg.norm(nn,axis=1); nn/=ar[:,None]+1e-9; ok=np.einsum('ij,ij->i',nn,c.pts['N'](vv[ff].mean(1)))>.35; LK=Mesh(); at=[]
    for i in G.choice(np.flatnonzero(ok),270,p=ar[ok]/ar[ok].sum()):
        o=vv[ff[i]].mean(0); d=unit(nn[i]*.55+A([.0,-1.,0])*.75+G.normal(0,.35,3)); l=.055+.055*G.random(); s=unit(np.cross(d,nn[i]))*G.choice([-1,1]); m0=tube('x',[o-nn[i]*.02,o+d*l*.4+nn[i]*.014+s*.012,o+d*l*.8+nn[i]*.010-s*.004,o+d*l+s*.012],[.024,.021,.013,.002],3,cap=False); LK+=m0; at+=[o]*sum(len(v) for v,_,_ in m0.parts.values())
    stick(c,'locks',LK,wo,at,dens=.6,crease=180)
    # rope belt with two gnome hats and one of his birds
    rope=lambda p,n,k:(mix(tint(photo(p,n,'cloth_sack',.12),'#80683e',.6),'#2c200e',.35+.4*np.sin(an_(p)*90+p[:,1]*150)),.07); sk=np.vstack([q['V'] for q in c.parts if q['name'] in ('cowhide','sackskirt')]); bl=[]
    for q in np.linspace(-np.pi,np.pi,37): o=A([0,hy+.085-.055*math.cos(q),hp_[2]+.08]); d=A([math.sin(q),0,math.cos(q)]); v=sk[np.abs(sk[:,1]-o[1])<.05]-o; m=v@d; s_=np.linalg.norm(v-m[:,None]*d,axis=1); m=np.where(s_<.12,m,0); bl.append(o+d*(m.max()+.012))
    bl=A(bl); bl=np.vstack([bl[:1],(bl[:-2]+bl[1:-1]*2+bl[2:])/4,bl[-1:]]); f0=bl[19]; stick(c,'belt',Mesh()+tube('x',bl,.027,7,cap=False)+tube('x',bl-[0,.045,0],.024,7,cap=False)+tube('x',[f0+[-.05,.0,.02],f0+[-.09,-.16,.03],f0+[-.07,-.33,.03]],[.022,.020,.028],6)+tube('x',[f0+[-.05,.03,.02],f0+[-.06,-.07,.03]],.046,7),rope,dens=.8)
    for j,(i,ti) in enumerate(((24,.10),(26,-.10))):
        o=bl[i]+A([.02,-.04,.045+.02*j]); c.bone(f'hat{j}','hips',o,o-[0,.3,0],.04,spring=(.2,.18,1.),skin=False)
        c.mesh(f'gnomehat{j}',tube('x',[o+[0,.03,0],o-[0,.05,0]],[.006,.006],5)+tube('x',[o-[0,.03,0],o-[ti*.2,.10,0],o-[ti*.6,.18,-.01],o-[ti,.27,-.02],o-[ti,.30,-.02],o-[ti,.29,-.02]],[.012,.040,.068,.100,.108,.085],11),lambda p,n,k:(mix(tint(photo(p,n,'cloth_red_felt',.25),'#661410',.6),'#1c0c06',step(-.05,.4,nz(p,9,4)-.4*k.cav)*.7),.06),rigid=f'hat{j}',dens=1.2,crease=60)
    bo=bl[12]; bc=bo+A([-.03,-.23,.085]); c.bone('bird','hips',bo+[0,0,.03],bo+[0,-.24,.03],.04,spring=(.2,.15,1.),skin=False); BR=c_frame([-.45,.10,.83],[0,1,0])
    def bird(p): a=to_local(p,bc,BR)/1.45; q=sym(a); d=smin(ell(a,(0,0,0),(.050,.085,.052)),ell(a,(0,.072,.042),(.034,.038,.036)),.022); d=smin(d,cap(a,(0,.105,.040),(0,.145,.030),.013,.003),.008); d=smin(d,ell(a,(0,-.120,.016),(.034,.070,.012)),.015); d=smax(d,-(np.abs(np.hypot(q[:,1]+.005,(q[:,2]-.004)*1.4)-.048)-.0035+(q[:,0]<.02)*1.),.003); d=smax(d,-sd_sphere(q,(.030,.080,.054),.007),.003); return (d-.0022*noise3(a*[90,30,90]))*1.45
    c.part('bird',bird,bc-.27,bc+.27,.0085,700,lambda p,n,k:(mix(tint(photo(p,n,'bark_pale',.3),'#b08c56',.7),'#2c1a0e',step(.003,-.004,k.cav)*.7),.10),rigid='bird',flesh=False,dens=1.5); c.mesh('birdcord',tube('x',[bo+[0,.02,.025],bo+[.0,-.06,.055],bc+[0,.060,.0]],.0085,5),rope,rigid='bird')
    # the club
    o,ax,f_=c.grip('r'); ax=-ax if ax[2]<0 else ax; R=c_frame(ax,f_); CL=1.70; q0=o-ax*.30; loc=lambda p:to_local(p,q0,R)
    def club(p):
        a=loc(p); y=a[:,1]; r=np.interp(y,[0,.10,.30,.55,.9,1.35,CL],[.056,.048,.044,.074,.130,.172,.150]); w=.034*np.sin(y*3.4+.6)*step(.45,.9,y); b=a-np.stack([w,y*0,w*.4],1); an=np.arctan2(b[:,0],b[:,2]); d=smax(np.hypot(b[:,0],b[:,2])-r-(.014*np.abs(np.sin(an*5+2.5*noise3(a*[4,3,4])))+.016*noise3(a*[14,4,14]))*step(.45,.7,y),np.maximum(-y,y-CL+.03*noise3(a*20)),.012)
        for yy,g,L in ((.74,2.2,.14),(1.02,-1.9,.17),(1.40,.4,.13)): v=A([math.sin(g),.45,math.cos(g)]); rr=np.interp(yy,[.55,.9,1.35],[.07,.13,.17]); d=smin(d,smax(cap(a,A([0,yy,0]),A([0,yy,0])+v*(rr+L),.050,.032),(a-A([0,yy,0]))@unit(v)-(rr+L)*.98,.006),.025)
        return d
    BX=A([q0+R@A(v) for v in np.array(np.meshgrid([-.38,.38],[-.05,CL+.08],[-.38,.38])).reshape(3,-1).T])
    def clp(p,n,k): a=loc(p); r=mix(tint(photo(p,n,'bark_pale',.4),'#6e5030',.6),photo(a,n@R,'bark_oak',.55),step(.44,.58,a[:,1]+.10*nz(p,8))); b=step(1.15,1.6,a[:,1]+.38*nz(p,6,3)); r=mix(r,'#4a120e',b*.72); r=mix(r,'#3f4a1c',step(.15,.5,nz(p,7,8))*step(.6,.8,a[:,1])*.5); return r,.06+.2*b
    c.part('club',club,BX.min(0),BX.max(0),.0120,2600,clp,rigid='hand_r',flesh=False,bump=lambda p:.004*nz(loc(p)*[40,9,40],1.))
    BT=[(1.46,-.4,1.,0),(1.22,1.15,1.05,1),(1.32,3.0,1.1,2),(.98,.25,.95,3),(1.10,-2.35,1.05,4),(1.54,1.9,.9,1)]; bf=[]; NL=Mesh(); SO=Mesh()
    for y,g,s,ci in BT: v=A([math.sin(g),0,math.cos(g)]); rr=np.interp(y,[.55,.9,1.35,1.70],[.075,.13,.175,.150]); w=.034*math.sin(y*3.4+.6); bo_=q0+R@(A([w,y,w*.4])+v*(rr+.070*s)); bf.append((bo_,c_frame(R@v,R@A([v[2]*(-1)**ci,.55-1.0*(ci%3==0),-v[0]*(-1)**ci])),s*1.62,ci)); NL+=tube('x',[bo_-R@v*.12,bo_+R@v*.100*s+ax*.04],.0105,6)+tube('x',[bo_+R@v*.098*s+ax*.04,bo_+R@v*.118*s+ax*.04],.030,8)
    def boot(p,o,F,s): q=to_local(p,o,F)/s; d=smin(ell(q,(0,-.022,.055),(.036,.030,.072)),ell(q,(0,.010,-.005),(.033,.060,.037)),.022); d=smin(d,cap(q,(0,.02,.105),(0,.030,.142),.018,.010),.012); d=smax(d,-(q[:,1]+.040),.004); d=np.minimum(d,smax(ell(q,(0,-.022,.050),(.041,.05,.080)),np.abs(q[:,1]+.040)-.007,.003)); d=smin(d,np.maximum(np.abs(np.hypot(q[:,0],q[:,2]+.006)-.036)-.008,np.abs(q[:,1]-.062)-.014),.004); return smax(d,-smax(np.hypot(q[:,0],q[:,2]+.006)-.026,.035-q[:,1]),.004)*s
    BC=['#5e3a1e','#36441e','#5e201a','#2e2830','#243a50']
    def pbt(p,n,k):
        D=np.stack([boot(p,*b[:3]) for b in bf]).argmin(0); r=np.zeros((len(p),3))
        for i,b in enumerate(bf): q=to_local(p,b[0],b[1])/b[2]; t=c_leather(p,n,BC[b[3]],'#1a100a',i); t=np.where((q[:,1]<-.030)[:,None],col('#1e140c'),t); t=np.where((np.abs(q[:,1]-.062)<.017)[:,None],mix(BC[b[3]],'#a89a78',A([.45])),t); r=np.where((D==i)[:,None],t,r)
        return mix(r,'#4a0e10',step(.0,.45,nz(p,14,2))*.6),.10
    lo_=A([b[0] for b in bf]); c.part('boots',lambda p:np.min([boot(p,*b[:3]) for b in bf],0),lo_.min(0)-.30,lo_.max(0)+.30,.0100,2600,pbt,rigid='hand_r',flesh=False,dens=1.2); c.mesh('nails',NL,IRON,rigid='hand_r')
    for i in (1,4): b=bf[i]; SO+=tube('x',[b[0]+b[1]@A([0,.05,-.006]),b[0]+b[1]@A([.006,.185,-.006])],[.020,.024],7)
    c.mesh('shinbones',SO,lambda p,n,k:(mix(c_bone(p,n,2,'#c8bb94'),'#7c1a1c',step(-.1,.3,nz(p,30))),.2),rigid='hand_r'); claws(c,.050,.013,col=('#3a2c20','#7a6640'),hook=.3)
    c.std_cuts(hands=True); c.cut('horn_l','horn_l',.10,kind='bone'); c.cut('horn_r','horn_r',.12,kind='bone'); ogre_clips(c,ax,f_); return c
def ogre_clips(c,ax,f_):
    st=dict(pose={'hips@':(0,-.12,-.04),'neck':(-4,0,0),'head':(-10,0,5)},arm_r=(4,20,70),arm_l=(10,20,30),breath=2.6,breaths=2,rate=.2,sway=3.5,twitch=.12,stride=.92,step=1.65,lift=.15,waddle=8,bob=.055,swing=13,lean=5,runlean=15,runstep=.95,idle=5.,look=1.3,limp=.12); biped_clips(c,**st); X=acts(c,st)
    def swell(P,k,j=0.): P.move('sac',.02*k*(1+.1*j),-.03*k,.085*k*(1+.10*j))
    X('atk1',1.75,.86,[(.62,{'hips@':(-.02,.04,-.16),'spine':(-20,-24,0),'head':(0,20,0),'jaw':(22,0,0),'uparm_r':(-128,0,-14),'forearm_r':(20,0,0),'uparm_l':(-60,0,44),'leg_l>':(0,.10,.06,-8)}),(.88,{'hips@':(.02,-.26,.30),'spine':(34,20,0),'neck':(-8,0,0),'head':(-22,-14,0),'jaw':(24,0,0),'uparm_r':(-36,0,20),'forearm_r':(56,0,0),'hand_r':(6,0,0),'uparm_l':(24,0,30),'leg_l>':(0,0,.50),'leg_r>':(0,0,-.12,14)},'snap'),(1.20,{'hips@':(.02,-.27,.27),'spine':(38,22,0),'neck':(-8,0,0),'head':(-22,-14,0),'jaw':(12,0,0),'uparm_r':(-30,0,22),'forearm_r':(58,0,0),'hand_r':(10,0,0),'uparm_l':(16,0,20),'leg_l>':(0,0,.50),'leg_r>':(0,0,-.12,14)})],ev={'step':.86})
    X('atk2',1.70,.80,[(.58,{'hips@':(-.08,-.04,-.08),'hips':(0,-14,0),'spine':(4,-44,0),'head':(0,44,0),'jaw':(16,0,0),'uparm_r':(-20,0,-66),'forearm_r':(36,0,0),'uparm_l':(-50,0,10)}),(.84,{'hips@':(.10,-.16,.18),'hips':(0,12,0),'spine':(18,54,0),'head':(-14,-40,0),'jaw':(24,0,0),'uparm_r':(-72,0,26),'forearm_r':(60,0,0),'uparm_l':(34,0,40),'leg_r>':(0,0,.36),'leg_l>':(0,0,-.05,8)},'snap'),(1.12,{'hips@':(.10,-.16,.15),'hips':(0,16,0),'spine':(20,64,0),'head':(-14,-46,0),'jaw':(12,0,0),'uparm_r':(-60,0,44),'forearm_r':(54,0,0),'uparm_l':(30,0,36),'leg_r>':(0,0,.36),'leg_l>':(0,0,-.05,8)})])
    X('atk_kick',1.35,.62,[(.42,{'hips@':(-.10,-.02,-.08),'spine':(-10,0,-8),'head':(6,0,0),'uparm_l':(-20,0,40),'leg_l>':(0,.34,-.34,30)}),(.64,{'hips@':(-.10,.0,.10),'spine':(-20,0,-8),'head':(-2,0,0),'jaw':(20,0,0),'uparm_l':(30,0,44),'leg_l>':(0,.46,.80,-34)},'snap'),(.92,{'hips@':(0,-.10,.10),'spine':(12,0,0),'leg_l>':(0,0,.40)})])
    inh={'hips@':(0,.03,-.12),'spine':(-18,0,0),'chest':(-12,0,0),'neck':(-8,0,0),'head':(-14,0,0),'jaw':(12,0,0),'uparm_l':(-10,0,52),'uparm_r':(-6,0,-30)}; blo={'hips@':(0,-.20,.24),'spine':(24,0,0),'chest':(10,0,0),'neck':(6,0,0),'head':(-26,0,0),'jaw':(32,0,0),'uparm_l':(44,0,46),'uparm_r':(20,0,-34),'leg_l>':(0,0,.34),'leg_r>':(0,0,-.10,12)}
    def br(P,t,u): k=ease((t-.15)/1.35) if t<1.62 else 1-snap((t-1.62)/1.1)*1.12 if t<2.72 else -.12*(1-ease((t-2.72)/.5)); swell(P,k,wave(t*9) if .8<t<1.6 else 0); P.rot('chest',(1.4*wave(t*11) if 1.62<t<2.7 else 0),0,0); P.rot('eye_l',0,18*wave(t*1.6),0)
    X('sig_breath',3.4,None,[(.25,{'spine':(8,0,0),'head':(8,0,0)}),(1.45,inh),(1.60,{**inh,'head':(-18,0,0),'jaw':(-6,0,0)}),(1.78,blo,'snap'),(2.2,{**blo,'spine':(25,14,0)}),(2.65,{**blo,'spine':(26,-16,0),'jaw':(26,0,0)}),(3.4,{})],ev={'inhale':.25,'breath':1.72,'breath_end':2.65,'hit':1.9},after=br)
    D=next(k for k in c.clips if k['name']=='die_back')['fr']
    for i,P in enumerate(D):
        k=ease((i/(len(D)-1)-.30)/.42)
        if k>0: S=P.world('uparm_r')[1]; hold(P,'r',[S[0]-.72,.17,S[2]+.42],c_frame([-.40,.005,1.],[-.9,-.25,-.35])@c_frame(ax,f_).T,k)
    def lie(P): P.R={b:v.copy() for b,v in D[-1].R.items()}; P.T={b:v.copy() for b,v in D[-1].T.items()}
    def slp(P,t,u): lie(P); w=wave(u-.25)*.5+.5; P.rot('chest',-5*w); P.rot('spine',-3*w); P.rot('jaw',4+16*w); P.rot('head',-6+3*w,0,0); swell(P,.10+.55*w); P.rot('uparm_l',0,0,4*w)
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
        stand(P,st); w=wave(u*2); v=wave(u*4,.1); P.move('hips',.13*w,-.05-.05*abs(w),0); P.rot('hips',0,6*w,4*w); P.rot('spine',-8,8*w,-9*w); P.rot('head',-14+5*v,10*w,12*w); P.rot('jaw',8+14*max(0,wave(u*8))+6*max(0,wave(u*3,.2))); swell(P,.35+.35*wave(u*4)); P.rot('uparm_l',-58+10*w,0,30+16*w); P.rot('forearm_l',-20+14*v); P.rot('hand_l',0,0,20*v); P.rot('uparm_r',6*v,0,-5*w); P.rot('eye_l',-10,16*wave(u*2,.3),0); P.foot('leg_l',0,.10*max(0,w),0,-14*max(0,w)); P.foot('leg_r',0,.10*max(0,-w),0,-14*max(0,-w))
    clip(c,'sig_song',6.0,song,True,events={'voice':.1})
    for k in c.clips:
        if k['name'] in ('idle','walk','run'):
            for i,P in enumerate(k['fr']): u=i/(k['n']-1); swell(P,.10+.10*wave(u*(2 if k['name']=='idle' else 1))); P.rot('jaw',2.5+2.5*wave(u*(2 if k['name']=='idle' else 1),.25))
# ============================================================= the captives: ape-men, stunted, breathed upon
def locks(c,name,V,F,ok,n,L,r,paint,seed=1,down=(0,-1,0),lift=.5,dens=.6):
    """n hair locks on the faces of a mesh for which ok(centres,normals) holds"""
    g=np.random.default_rng(seed); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ar=np.linalg.norm(nn,axis=1); nn/=ar[:,None]+1e-12; ce=V[F].mean(1); w=ar*np.clip(ok(ce,nn),0,None); M=Mesh(); at=[]
    for i in g.choice(len(F),n,p=w/w.sum()):
        o=(g.dirichlet([1,1,1])[:,None]*V[F[i]]).sum(0); N=nn[i]; d=unit(N*lift+A(down,float)*.8+g.normal(0,.28,3)); l=L*(.6+.8*g.random()); s=unit(np.cross(d,N))*g.choice([-1,1]); D=A(down); m=tube('x',[o-N*r,o+d*l*.35+N*l*.06,o+d*l*.62+D*l*.20+s*l*.05,o+d*l*.72+D*l*.55+s*l*.03],[r,r*.92,r*.62,r*.06],3,cap=False); M+=m; at+=[o]*sum(len(v) for v,_,_ in m.parts.values())
    stick(c,name,M,paint,at,dens=dens,crease=180)
FUR=lambda c1,c2,seed=0:(lambda p,n,k:(mix(tint(photo(p,n,'fur_wool',.25),c1,.8),c2,step(-.3,.5,nz(p,9,seed)-.5*k.cav))*(.85+.5*noise3(p*[190,40,190]+seed))[:,None],.06))
SACK=lambda p,n,k:(mix(mix(tint(photo(p,n,'cloth_sack',.30),'#75664a',.5),'#2e2414',step(-.1,.4,nz(p*[1,.5,1],8,2)-.3*k.cav)*.8),'#5a1a14',step(.2,.4,nz(p,11,5))*.6),.06)
def snags(c,low=(),up=(),z=.006):
    """crooked teeth set between the human ones: (x -1..1, length, radius)"""
    hx,hb=c._hum['X'],c._hum['b']; TP=lambda p,n,k:(mix('#b5a068','#5a3c1a',step(-.25,.4,nz(p,50))),.4)
    for nm,S,m,bn in (('lower',low,1,'jaw'),('upper',up,-1,'head')):
        t=hx[np.unique(hb[f'f_helper-{nm}-teeth'])]; w=np.abs(t[:,0]).max(); y=t[:,1].max() if m>0 else t[:,1].min(); T=Mesh()
        for x,l,r in S: q=np.abs(t[:,0]-x*w*.92)<w*.2; Z=t[q][:,2].max()+z; T+=tube('x',[(x*w*.95,y-m*l*.9,Z-r),(x*w,y,Z),(x*w*1.03,y+m*l*.55,Z+r*.4),(x*w*1.05,y+m*l,Z-r*.3)],[r,r,r*.7,r*.1],7)
        if S: c.mesh('snag_'+nm,T,TP,rigid=bn,dens=1.2,crease=180)
def collar(c,chain=.16):
    """the iron neck ring of the cage, with what is left of the chain"""
    o=c.at('neck',.30); ax=unit(c.t('neck')-c.h('neck')); F=c_frame(ax,[0,0,1]); a=np.linspace(0,2*np.pi,25); D=[F@A([math.sin(t),0,math.cos(t)]) for t in a]; r=A([(c.pts['surf']((o+d*.075)[None])[0]-o)@d for d in D]); r=np.maximum(r,np.median(r)*.9); r=(np.roll(r[:-1],1)+2*r[:-1]+np.roll(r[:-1],-1))/4; r=np.append(r,r[0])+.008; P=A([o+d*q for d,q in zip(D,r)]); M=Mesh()
    for h in (-.012,0,.012): M+=tube('x',P+ax*h,.0085,6,cap=False)
    e=P[1]+D[1]*.012; c.mesh('collar',M+tube('x',[P[1]-D[1]*.004,e],[.014,.014],6),IRON,rigid='neck'); c.bone('chain','neck',e,e-[0,chain,-.01],.02,spring=(.12,.15,1.),skin=False); c.mesh('leash',links([e,e-[0,chain,-.012]],.021,.0050),IRON,rigid='chain')
def mutant(id,name,hp,note,weapon,mass,H,skin,cols,face={},prop={},PL=(),extra=None,hair=None,disp=None,sores=(),av=(),k0=.62,eyes=dict(iris='#7a5a2c'),mouth=.32,cl=.4,cr=.4,rag=(.05,.16),share=.75,stub=.6,lines=1.,**kw):
    c=Creature(id,name,'trogs','a25',hp,note=note,weapon=weapon,mass=mass,tex=2048); c.uvshare=share; SH={}
    fc={'forehead/forehead-trans-backward':.6,'forehead/forehead-nubian-incr':.8,'eyebrows/eyebrows-trans-forward':1.6,'eyebrows/eyebrows-trans-down':.5,'mouth/mouth-trans-forward':1.6,'mouth/mouth-scale-horiz-incr':1.2,'mouth/mouth-philtrum-volume-incr':1.2,'chin/chin-prognathism-incr':1.,'chin/chin-height-decr':.6,'nose/nose-scale-vert-decr':.8,'nose/nose-flaring-incr':1.5,'nose/nose-width3-incr':1.2,'nose/nose-base-up':.8,'stomach/stomach-navel-in':.8,**face}
    pr={'head':1.28,'hand':1.30,'finger':(1.1,1.),'uparm':(1.25,1.1),'forearm':(1.28,1.12),'thigh':(.66,1.02),'shin':(.64,1.02),'foot':1.25,'neck':(.75,1.05),**prop}
    pt=human(c,H=H,skin=skin,prop=pr,face=fc,disp=disp,paint=lambda p,n,k:SH['p'](p,n,k),mouth=mouth,curl_l=cl,curl_r=cr,stance=11,toeout=22,armdown=56,elbow=20,skindetail=1.5,**kw); eL,eR=pt['eye_l'],pt['eye_r']; R=pt['eye_r_']; NS=A([0,eR[1]-R*2.2,(eL[2]+eR[2])/2+R*2.4]); c.NS=NS
    if eyes: [c.eye(s,R*1.07,pos=pt['eye_'+s]+[0,0,.0015],white='#bfae86',psize=.40,isize=.66,look=((-.10 if s=='l' else .10),.10,1),veins=.8,**eyes) for s in 'lr']
    if sores: PL=pusts(c,sores(c,pt),cols[0],hp,avoid=[(eL,R*1.8),(eR,R*1.8),(pt['mouth'],.035),(NS,.012)]+list(av))
    def ex(p,n,k,r,g):
        e=np.minimum(np.linalg.norm(p-eL,axis=1),np.linalg.norm(p-eR,axis=1)); r=mix(r,'#5a2430',step(R*2.3,R*1.05,e)*.70); r=mix(r,'#92443f',step(.032,.010,np.linalg.norm((p-NS)*[1,1,.6],axis=1)+.006*nz(p,60))*.6); m=np.linalg.norm((p-pt['mouth'])*[.6,1.3,1],axis=1); r=mix(r,'#5a1e24',step(.032,.018,m+.004*nz(p,60))*.55); r=mix(r,'#5a5a28',step(-.02,.3,nz(p*[1,.4,1],26,6))*step(.075,.03,np.linalg.norm((p-pt['chin'])*[1,.6,1],axis=1))*.45)
        br=np.exp(-((p[:,1]-(eR[1]+R*1.75))/(R*.5))**2)*(p[:,2]>eR[2]-R)*step(.0,.35,noise3(p*[330,60,90])); r=mix(r,'#221810',br*.6); r=mix(r,'#7a2c28',step(.075,.055,np.linalg.norm(p-c.at('neck',.3),axis=1))*step(-.3,.3,nz(p,24))*.6)
        return extra(c,pt,p,n,k,r,g) if extra else (r,g)
    SH['p']=sick(c,cols[0],cols[1],cols[2],PL,k0,hp,ex,hair,fs=np.linalg.norm(eL-eR)/.064,stub=stub,lines=lines); c.pf=SH['p']; claws(c,.014,.0040,col=('#2a2018','#6a5636'))
    if rag: hy=c.h('hips')[1]; dress(c,'rag',lambda p,n,w:np.minimum(np.minimum(hy+rag[0]+.012*np.sin(p[:,0]*31)-p[:,1],p[:,1]-(hy-rag[1]+.05*noise3(p*26))),(w(['hips','thigh_l','thigh_r','spine'])-.5)*.1),off=.014,push=lambda p,n:.010*np.clip(hy-p[:,1],0,1)*6,paint=SACK,smooth=3)
    collar(c); c.std_cuts(hands=True); return c,pt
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
    """book: 1 hp, weeping pustules, one hand shrivelled and dead. Ours: old, bandaged, will not hit first"""
    def so(c,pt): h=c.h('head'); return [(h+[.05,.15,-.02],.035,8,.006,.017),(h+[-.06,.06,.05],.02,4,.004,.010),(c.at('chest',.6)+[0,.05,-.14],.06,9,.007,.026),(c.at('spine',.6)+[.05,0,.14],.05,6,.006,.018),(c.h('uparm_r')+[-.03,.02,.02],.04,6,.006,.020),(c.at('forearm_r',.4),.05,5,.005,.012),(c.at('thigh_r',.5)+[0,0,.08],.04,4,.006,.013),(c.at('shin_l',.4)+[0,0,.05],.04,4,.005,.011)]
    def ex(c,pt,p,n,k,r,g): d=step(.20,.02,np.linalg.norm(p-c.at('hand_l',.6),axis=1)); return mix(r,mix('#1e1614','#5a4a34',.5+nz(p*[1,.3,1],40)),d*.92),g
    c,pt=mutant('mutant_boil','Boil',1,'Too full of pus to live long. One hand withered to a twig. Will not hit first.','his one good hand',24,1.12,'old_lightskinned_male_diffuse',('#aa9c68','#90805a','#6a3c3c'),face={'cheek/*-cheek-inner-decr':1.5,'eyes/*-eye-bag-incr':1.5,'eyes/*-eye-scale-incr':1.2,'mouth/mouth-angles-down':1.5,'chin/chin-prognathism-incr':0,'chin/chin-prominent-decr':1.,'ears/*-ear-scale-incr':.8},prop={'hand_l':.72,'finger_l':(1.1,.55),'forearm_l':(1.05,.55),'uparm_l':(1.05,.75)},sores=so,extra=ex,eyes=dict(iris='#6f8a92'),cl=1.05,cr=.45,age=.95,muscle=.28,weight=.30,hunch=48,neckf=26)
    a,b=c.h('forearm_l'),c.h('hand_l'); d=unit(b-a); F=c_frame(d,[0,.3,1]); P=lay(c,A([a+(b-a)*(.20+.72*i/44)+F@A([math.sin(i*1.05),0,math.cos(i*1.05)])*.04 for i in range(45)]),.004); stick(c,'bandage',Mesh()+tube('x',np.vstack([P,b+[.02,-.05,.03],b+[.03,-.12,.03]]),[.0085]*45+[.007,.002],5),lambda p,n,k:(mix(tint(photo(p,n,'cloth_linen',.12),'#9a8c68',.5),'#7a4a1a',step(-.05,.35,nz(p,16))*.75),.06))
    h=c.h('head'); B=c.parts[0]; locks(c,'hair',B['V'],B['F'],lambda q,n:((q[:,1]>h[1]+.10)&(q[:,2]<h[2]+.05))*step(-.1,.3,noise3(q*22)),230,.10,.0036,FUR('#8a8068','#3a3022'),3,lift=.12)
    st=dict(pose={'hips@':(0,-.05,0),'head':(-22,0,14)},arm_l=(38,2,112),arm_r=(16,6,46),breath=2.4,sway=3,twitch=.6,stride=.26,step=1.05,lift=.03,limp=.7,waddle=8,swing=6,lean=10); X=ape_clips(c,st,.6); rake(X); bite(X)
    cw={'hips@':(0,-.20,-.03),'spine':(26,-14,0),'head':(-8,22,10),'uparm_r':(-112,0,30),'forearm_r':(-86,0,0),'uparm_l':(-30,0,-10)}; X('sig_cower',3.,None,[(.35,cw,'snap'),(1.2,{**cw,'spine':(30,-14,4)}),(1.8,{**cw,'head':(-20,-6,-6),'uparm_r':(-96,0,24)}),(2.4,cw)],ev={'voice':.3}); return c
def mutant_paw():
    """book: 3 hp, dense fur sprouted, a random hand shrivelled. Ours: the breath went all into one arm; he pounds the floor with it"""
    fr=lambda c:(lambda p:np.maximum(step(.30,.16,np.min([np.linalg.norm(p-c.at(b,t),axis=1) for b,t in (('uparm_r',.1),('uparm_r',.6),('forearm_r',.2),('forearm_r',.8))],0)*1.35),step(.02,.16,-(p[:,2]-c.at('chest',.5)[2])-.25*np.abs(p[:,0]+.05))*(p[:,1]>c.h('hips')[1]+.05))*step(-.5,.0,noise3(p*9)))
    G={}
    def ex(c,pt,p,n,k,r,g): G.setdefault('f',fr(c)); f=G['f'](p); d=step(.15,.02,np.linalg.norm(p-c.at('hand_l',.6),axis=1)); r=mix(r,mix('#1e1614','#5a4a34',.5+nz(p*[1,.3,1],40)),d*.9); return mix(r,FUR('#3e2c20','#140e0a')(p,n,k)[0],f*.92),g*(1-.6*f)
    c,pt=mutant('mutant_paw','Paw',3,'All his growth went into one furry arm. The other hand died of envy.','one enormous arm',46,1.20,'middleage_lightskinned_male_diffuse',('#a08670','#7c6a5e','#5a3038'),face={'head/head-back-scale-depth-incr':1.,'eyebrows/eyebrows-trans-forward':2.4,'chin/chin-width-incr':1.6,'chin/chin-prognathism-incr':2.,'nose/nose-compression-compress':1.,'mouth/mouth-scale-horiz-incr':1.8,'cheek/*-cheek-bones-incr':1.5,'torso/torso-muscle-dorsi-incr':1.},prop={'head':1.15,'uparm_r':(1.42,1.75),'forearm_r':(1.45,1.95),'hand_r':1.95,'finger_r':(.9,1.3),'uparm_l':(1.0,.8),'forearm_l':(1.0,.65),'hand_l':.75,'finger_l':(1.,.6)},extra=ex,eyes=dict(iris='#8a4a1c'),cl=1.,cr=.5,age=.6,muscle=.95,weight=.65,hunch=44,neckf=24)
    f=fr(c); B=c.parts[0]; P=FUR('#46321f','#130d09'); locks(c,'fur',B['V'],B['F'],lambda q,n:f(q)**2,560,.075,.0085,P,5,lift=.38); h=c.h('head'); locks(c,'mane',B['V'],B['F'],lambda q,n:((q[:,1]>h[1]+.07)&(q[:,2]<h[2]+.045)).astype(float),300,.080,.0052,P,6,lift=.18); snags(c,((-.7,.020,.0055),(.65,.026,.006)),((.35,.014,.0045),))
    st=dict(pose={'hips@':(0,-.06,0),'spine':(4,0,-9),'head':(-22,0,8)},arm_l=(14,20,30),arm_r=(12,14,8),breath=1.8,sway=4,twitch=.3,stride=.34,step=1.10,lift=.05,limp=.35,waddle=14,swing=10,lean=8,gal=(0.,.12)); X=ape_clips(c,st); bite(X)
    sl=[(.45,{'hips@':(0,.03,-.08),'spine':(-22,-20,0),'head':(0,14,0),'jaw':(20,0,0),'uparm_r':(-152,0,-20),'forearm_r':(-34,0,0),'uparm_l':(-90,0,30)}),(.60,{'hips@':(0,-.14,.14),'spine':(38,12,0),'head':(-34,-8,0),'jaw':(30,0,0),'uparm_r':(-44,0,14),'forearm_r':(6,0,0),'uparm_l':(20,0,30),'leg_l>':(0,0,.22)},'snap'),(.82,{'hips@':(0,-.14,.12),'spine':(40,14,0),'head':(-34,-8,0),'uparm_r':(-40,0,16),'leg_l>':(0,0,.22)})]; X('atk1',1.2,.58,sl)
    X('sig_pound',2.2,None,sl[:2]+[(.95,{**sl[0][1],'leg_l>':(0,0,.22)}),(1.10,sl[1][1],'snap'),(1.45,{**sl[0][1],'leg_l>':(0,0,.22)}),(1.60,sl[1][1],'snap'),(1.85,sl[2][1])],ev={'thud':.58,'thud2':1.08,'thud3':1.58}); return c
EY=[('e1',(.012,.150,.118),.023),('e2',(-.062,.150,.085),.015),('e3',(.090,.045,.075),.017),('e4',(-.080,.02,.075),.012),('e5',(.075,.185,.04),.014)]
def mutant_eyes():
    """book: 5 hp, extra eyes emerged, all blind; red and pink blotches. Ours: a fat one in a sack smock, all eyes, none of which agree"""
    S={}
    def bl(c,pt,p,n,k,r,g):
        q=nz(p,7.5,3); r=mix(r,'#a83e44',step(.04,.16,q)*.62); r=mix(r,'#cf8480',step(.05,.0,np.abs(q-.05))*.4)
        for o,R in S.get('e',()): r=mix(r,'#6e2230',step(R*2.1,R*1.05,np.linalg.norm(p-o,axis=1))*.75)
        return r,g
    c,pt=mutant('mutant_eyes','Peeper',5,'Eleven eyes and he only sees with two. Stares back harder.','teeth and nails',58,1.20,'young_lightskinned_female_diffuse',('#b08e80','#a48a78','#7a3440'),face={'head/head-fat-incr':1.2,'head/head-round':1.,'eyes/*-eye-scale-incr':2.2,'neck/neck-double-incr':1.5,'mouth/mouth-lowerlip-volume-incr':1.5,'cheek/*-cheek-volume-incr':1.5,'stomach/stomach-pregnant-incr':.8,'forehead/forehead-trans-backward':.1,'chin/chin-prognathism-incr':0,'nose/nose-scale-horiz-incr':1.,'eyebrows/eyebrows-trans-forward':.4,'forehead/forehead-scale-vert-incr':1.},prop={'head':1.45,'uparm':(1.12,1.1),'forearm':(1.15,1.05)},extra=bl,stub=0.,lines=.4,eyes=dict(iris='#4c7a5a'),gender=.6,age=.5,muscle=.35,weight=1.25,hunch=30,neckf=18,rag=None)
    h=c.h('head'); E=[]; M=Mesh()
    pts_=[(n,pt['crown']*0+h+A(v)*1.0,r) for n,v,r in EY]+[('e6',c.h('uparm_l')+[.03,.07,.04],.022),('e7',c.at('chest',.75)+[-.10,.0,.14],.017),('e8',c.at('forearm_r',.45)+[-.04,.03,.04],.015),('e9',c.at('hand_l',.75)+[.03,.02,.03],.014)]
    for i,(nm,o,r) in enumerate(pts_):
        s=lay(c,o[None])[0]; N=c.pts['N'](o[None])[0]; e=s-N*r*.25; par='head' if i<5 else ['uparm_l','chest','forearm_r','hand_l'][i-5]; c.bone(nm,par,e,e+N*.03,.02,skin=False); mk=i%3
        c.eye(nm,r,bone=nm,pos=e,name='xeye'+nm,iris=['#b9c2c0','#9fb0b4','#c8c4b0'][mk],white='#c9bfa4',psize=.34 if mk else .2,isize=.62,look=N,veins=1.3); E.append((e,r)); F=c_frame(N,[0,1,.01] if abs(N[1])<.9 else [0,0,1]); t=np.linspace(0,2*np.pi,17)
        M+=tube('x',[e+F@A([math.cos(a)*r*1.10,r*(.42-.30*abs(math.sin(a))**2+.14),math.sin(a)*r*.86]) for a in t],r*.30,6,cap=False)
    S['e']=E; stick(c,'lids',M,lambda p,n,k:(mix(c.pf(p,n,k)[0],'#86404a',.45),.22),dens=1.2,crease=180)
    hy=c.h('hips')[1]; top=c.at('chest',.95)[1]; dress(c,'smock',lambda p,n,w:np.minimum(np.minimum(p[:,1]-(c.h('shin_l')[1]+.05+.05*noise3(p*22)),top-.02-p[:,1]-.55*np.clip(-p[:,0],-.12,9)-.02*noise3(p*18)),(.5-w(['uparm_l','uparm_r','neck','head','forearm_l','forearm_r','hand_l','hand_r']))*.12),off=.022,group='f_helper-tights',paint=SACK,push=lambda p,n:.012*np.sin(np.arctan2(p[:,0],p[:,2])*9+3*noise3(p*4))*step(top,hy,p[:,1]),smooth=4)
    B=c.parts[0]; locks(c,'hair',B['V'],B['F'],lambda q,n:((q[:,1]>h[1]+.15)&(q[:,2]<h[2]+.03)).astype(float),150,.11,.0040,FUR('#7a4a24','#2a160c'),8,lift=.10)
    st=dict(pose={'hips@':(0,-.04,0),'head':(-14,0,-8)},arm_l=(62,10,34),arm_r=(48,18,52),breath=1.4,sway=4,twitch=.9,stride=.30,step=.95,lift=.10,waddle=4,swing=8,lean=2,look=3.2); X=ape_clips(c,st); rake(X,'atk1','l'); bite(X)
    X('sig_stare',3.,None,[(.5,{'head':(6,-34,-14)}),(1.1,{'head':(-4,34,16),'spine':(0,14,0)}),(1.35,{'head':(-6,0,0),'spine':(12,0,0),'hips@':(0,-.03,.05),'uparm_l':(20,0,10),'uparm_r':(20,0,-10)},'snap'),(2.5,{'head':(-10,0,4),'spine':(14,0,0),'hips@':(0,-.03,.05),'jaw':(16,0,0),'uparm_l':(20,0,14),'uparm_r':(20,0,-14)})],ev={'voice':1.4})
    for k in c.clips:
        for i,P in enumerate(k['fr']):
            t=i/20.; lock=k['name'] in('atk1','atk2','run') or (k['name']=='sig_stare' and 1.3<t<2.7)
            if not lock: [P.rot(n,20*wave(i/(k['n']-1)*(1+j%3),j*.17),26*wave(i/(k['n']-1)*(1+(j+1)%3),j*.31),0) for j,n in enumerate(['e1','e2','e3','e4','e5','e6','e7','e8','e9','eye_l','eye_r'])]
    return c
def mutant_snout():
    """book: 6 hp, nose grown into a rubbery tentacle, skin flakes and stinks, blotches. Ours: lanky, big ears, trumpets; the nose slaps"""
    def fl(c,pt,p,n,k,r,g):
        q=nz(p,6.,3); r=mix(r,'#b0504e',step(.06,.2,q)*.55); f1,f2,id_=worley(p*46+.5*np.stack([noise3(p*30+o) for o in (0,5,9)],1)); m=step(-.15,.25,nz(p,5,9)+.1); r=mix(r,'#cdbfa2',step(.10,.24,f2-f1)*m*.60*(.4+.6*(id_%1.))); return mix(r,'#6a2a2c',step(.08,.02,f2-f1)*m*.55),g*.8
    c,pt=mutant('mutant_snout','Trumpet',6,'Smells you with a yard of nose, then slaps you with it.','his nose',40,1.30,'old_lightskinned_male_diffuse',('#a8988a','#8e7c76','#7a3a42'),face={'ears/*-ear-scale-incr':2.4,'ears/*-ear-wing-incr':2.,'nose/nose-scale-horiz-incr':1.5,'nose/nose-volume-incr':1.5,'nose/nose-base-up':0,'eyes/*-eye-trans-out':1.,'eyes/*-eye-scale-decr':.5,'mouth/mouth-scale-horiz-incr':.6,'chin/chin-prognathism-incr':0,'chin/chin-prominent-decr':1.2,'head/head-scale-vert-incr':.8,'cheek/*-cheek-inner-decr':1.2},prop={'head':1.22,'thigh':(.82,.85),'shin':(.84,.85),'uparm':(1.25,.85),'forearm':(1.35,.85),'finger':(1.3,.85)},extra=fl,eyes=dict(iris='#8a7a2a'),age=.8,muscle=.42,weight=.22,hunch=40,neckf=30,rag=(.05,.13),mouth=.2)
    n0=c.NS; T=[n0+A(v) for v in ([0,.012,-.045],[0,.004,.006],[.002,-.020,.050],[.004,-.075,.080],[.0,-.140,.082],[-.006,-.200,.066],[-.010,-.245,.074],[-.012,-.270,.100])]; RR=[.034,.027,.021,.0185,.0165,.0145,.0125,.0100]
    for i in range(6): c.bone(f'tr{i}','head' if i==0 else f'tr{i-1}',T[i+1],T[i+2],.026,skin=False)
    def tr(p): P=A(spline(T,29)); u=np.interp(np.linspace(0,1,29),np.linspace(0,1,8),RR)*(1+.07*np.where(np.arange(29)%2,1,-1)*(np.arange(29)>5)); d=chain(p,list(P),list(u),.006); e=T[-1]; dn=unit(T[-1]-T[-2]); d=smin(d,np.maximum(np.abs(np.linalg.norm((p-e)-((p-e)@dn)[:,None]*dn,axis=1)-.0105)-.004,np.abs((p-e)@dn-.004)-.007),.006); return smax(d,-cap(p,e+dn*.002,e+dn*.05,.0065,.0065),.004)
    def tp(p,n,k): r,g=c.pf(p,n,k); u=step(n0[1]-.02,n0[1]-.24,p[:,1]); r=mix(r,mix('#94504e','#7a3a48',.5+nz(p,14)),.30+.35*u); return mix(r,'#4a1c26',np.clip(-k.cav*1.4,0,.6)),.16+.1*u
    c.part('trunk',tr,n0+[-.09,-.34,-.09],n0+[.09,.07,.17],.0045,1500,tp,bones=['head']+[f'tr{i}' for i in range(6)],dens=1.3,p=3)
    dress(c,'poncho',lambda p,n,w:np.minimum(np.minimum(p[:,1]-(c.h('spine')[1]+.07+.06*noise3(p*17)+.25*np.clip(p[:,0],0,1)),(.55-w(['neck','head','forearm_l','forearm_r','hand_l','hand_r']))*.1),.045+.3*(c.at('neck',.0)[1]-p[:,1])),off=.020,paint=SACK,push=lambda p,n:.010*nz(p,12,4)+.004,smooth=4); B=c.parts[0]; h=c.h('head'); locks(c,'hair',B['V'],B['F'],lambda q,n:((q[:,1]>h[1]+.13)&(np.abs(q[:,0])<.03)&(q[:,2]<h[2]+.07)).astype(float),60,.055,.0045,FUR('#3a2a22','#120c0a'),4,down=(0,.2,-.6),lift=.9)
    c.cut('nose','tr1',.4,kind='flesh'); st=dict(pose={'hips@':(0,-.05,0),'head':(-10,0,4)},arm=(20,14,40),breath=2.,sway=4,twitch=.3,stride=.36,step=1.0,lift=.06,waddle=9,swing=16,lean=7); X=ape_clips(c,st); rake(X)
    X('atk2',1.25,.56,[(.42,{'hips@':(0,-.03,-.08),'spine':(-16,26,0),'head':(-14,38,0),'tr0':(-30,0,0),'tr1':(-30,20,0),'tr2':(-34,20,0),'tr3':(-20,0,0)}),(.60,{'hips@':(0,-.06,.16),'spine':(20,-26,0),'head':(-20,-34,0),'jaw':(20,0,0),'tr0':(-46,-10,0),'tr1':(-40,-14,0),'tr2':(-26,-10,0),'tr3':(10,0,0),'tr4':(16,0,0),'leg_l>':(0,0,.20)},'snap'),(.80,{'hips@':(0,-.06,.14),'spine':(20,-34,0),'head':(-20,-44,0),'tr0':(-20,-30,0),'tr1':(-10,-30,0),'tr2':(0,-20,0),'leg_l>':(0,0,.20)})])
    tp={'hips@':(0,.02,-.02),'spine':(-20,0,0),'head':(-26,0,0),'jaw':(26,0,0),'tr0':(-50,0,0),'tr1':(-44,0,0),'tr2':(-30,0,0),'tr3':(-10,0,0),'tr5':(24,0,0),'uparm_l':(-20,0,44),'uparm_r':(-20,0,-44)}; X('sig_trumpet',2.2,None,[(.35,{'spine':(16,0,0),'head':(14,0,0),'tr1':(30,0,0),'tr2':(40,0,0)}),(.62,tp,'snap'),(1.1,{**tp,'tr0':(-50,16,0),'tr2':(-34,14,0)}),(1.55,{**tp,'tr0':(-50,-16,0),'tr2':(-34,-14,0)})],ev={'voice':.6})
    for k in c.clips:
        for i,P_ in enumerate(k['fr']): w=1. if k['name'] in ('idle','walk','run') else .35; [P_.rot(f'tr{j}',7*w*wave(i/(k['n']-1)*2,-j*.13),9*w*wave(i/(k['n']-1),-j*.16),0) for j in range(1,6)]
    return c
ALL=[ogre,mutant_boil,mutant_paw,mutant_eyes,mutant_snout]
