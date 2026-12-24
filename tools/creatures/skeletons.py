"""The seven black skeletons (a34 a36 a38 a46), inert till the lever, and Jorg the Defiler (a32). One bone builder, everybody with his own bones, arms and habits."""
from creatures.undead import *
from props._skel import skull_raw,skull_sdf,longbone,boney_hand,boney_foot,pelvis_raw,_teeth
def obsidian(tint='#23263c',edge='#7d84a4',grime=None,seed=0,also=None):
    """black volcanic glass: shell-shaped chips, cold edges, a coat of whatever they stood in"""
    def f(p,n,k):
        f1,f2,_=worley(p*46+seed); e=np.clip(1-(f2-f1)*7,0,1); r=mix(mix('#0e0e14',tint,np.clip(.35+1.1*nz(p,11,seed),0,1)),edge,e*.40*step(-.2,.3,nz(p,8,seed+2))); r=mix(r,'#30243c',step(.15,.45,nz(p,5,seed+7))*.5); g=np.clip(.85-.3*e,0,1)
        if grime: c_,a,sc=grime; m=np.clip(step(-.15,.45,nz(p,sc,seed+4)+.45*(n[:,1]))*a+.25*a*(k.ao<.55),0,1); r=mix(r,mix(c_,col(c_)*.45,.4+nz(p,60)),m); g=g*(1-.75*m)
        return also(p,n,k,r,g) if also else (r,g)
    return f
B_ob=lambda p:.0016*np.clip(worley(p*46)[0],0,1)
def bones(c,P,seed=0,ss=1.,rw=1.,rd=1.,ribs=10,gone=(),snapped={},gape=.10,curl=(.5,.95),skull=True,jaw=True,spark='#9ad8ff',sq=(1,1,1),thick=1.,skullkw={},scap=True,tj=9,miss=(),eyeglow=1.,bump=B_ob):
    """bone by bone, every bone rigid on its own joint"""
    r=np.random.default_rng(seed+5); hd=c.h('head'); so=hd+A([0,.100*ss*sq[1],.018]); at=lambda v:so+A(v,float)*ss*A(sq,float); M=lambda n,m,b,**k:c.mesh(n,m,P,rigid=b,bump=bump,**k); c.at_=at
    f=lambda v:(at(v)-hd); c.face(eye=tuple(f((.0305,.000,.058))),jaw=(tuple(f((0,-.022,-.006))),tuple(f((0,-.105,.062)))),mouth=tuple(f((0,-.07,.078))))
    if skull:
        m=skull_raw(520,0.,False,seed%3,**skullkw); M('skull',m.map(lambda v:v*ss*A(sq)+so),'head',dens=1.5)
    if jaw:
        J=Mesh(); Q=[(.0545,-.020,-.006),(.0530,-.060,-.002),(.046,-.090,.016),(.026,-.106,.052),(0,-.112,.068)]; a=gape; h=A([0,-.022,-.006]); R=rx(a); J+=tube('x',[at((A(v)-h)@R.T+h) for v in Q+[tuple(A(v)*[-1,1,1]) for v in Q[::-1][1:]]],[.0065*ss,.0105*ss,.012*ss,.0125*ss,.0135*ss,.0125*ss,.012*ss,.0105*ss,.0065*ss],6,flat=.75)
        for i in range(tj):
            if r.random()<.14: continue
            t=(i-(tj-1)/2)*.32; b=A([.0275*math.sin(t),-.100,.036+.0385*math.cos(t)]); J+=tube('x',[at((v-h)@R.T+h) for v in (b,b+[0,.010,.001],b+[0,.0165+.003*r.normal(),0])],[.0045*ss,.0046*ss,.002*ss],4)
        M('jawbone',J,'jaw',dens=1.3)
    if spark:
        for s,m in (('l',1),('r',-1)): e=at((m*.0305,-.0005,.058)); c.mesh('spark_'+s,sphere('x',.0072*ss,7,5).move(*(e-[0,.0072*ss,0])),lambda p,n,k:(np.tile(col(spark),(len(p),1)),.9,np.full(len(p),eyeglow)),rigid='eye_'+s,shade=0)
    th=c.h('thigh_l'); hz=c.h('hips'); W=abs(th[0])/.098; Pp=A([0,th[1]+.006,hz[2]]); M('pelvis',pelvis_raw(250).map(lambda v:v*A([W,1,1])*thick**.3+Pp),'hips')
    o,R=c.frame('chest'); L=np.linalg.norm(c.t('chest')-c.h('chest')); sh=np.linalg.norm(c.h('uparm_l')-c.h('uparm_r'))/2; C=o+R@A([0,.80*L-.128,.018]); CB=lambda x,y,z:C+R@A([x,y,z]); c.C_=CB; ts=sh/.172
    S0=Pp+A([0,.09,-.055]); sp=spline([S0,S0*.55+CB(0,-.02,-.08)*.45+A([0,.01,.030]),CB(0,-.02,-.080),CB(0,.155,-.055),lerp(CB(0,.155,-.055),at((0,-.055,-.028)),.5)+R@A([0,0,.006]),at((0,-.052,-.030))],22); T=np.gradient(sp,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; G={}
    yn=c.h('neck')[1]-.004; yc=c.h('chest')[1]-.03
    for i in range(21):
        q=(sp[i]+sp[i+1])/2; h=np.linalg.norm(sp[i+1]-sp[i])*.43; k=np.interp(i,[0,6,15,20],[.0245,.0215,.0155,.0125])*thick; F_=R[:,2]; X=unit(np.cross(T[i],F_)); Z=np.cross(X,T[i]); B=np.stack([X,T[i],Z],1); b='spine' if q[1]<yc else 'chest' if q[1]<yn else 'neck'
        G[b]=G.get(b,Mesh())+lathe('x',[(k,-h),(k*.74,0),(k,h)],6,cap=True).map(lambda v:v@B.T+q)+tube('x',[q-Z*k*.7,q-Z*(k+.017)-T[i]*.006,q-Z*(k+.031)-T[i]*.021],[.0070,.0055,.002],3,cap=False)+(tube('x',[q-X*(k+.017)-Z*.012,q-Z*.008,q+X*(k+.017)-Z*.012],[.003,.006,.003],3,cap=False) if i<17 else Mesh())
    for b,m in G.items(): M('vert_'+b,m,b)
    N=ribs; u=np.arange(N)/(N-1); wd=np.interp(u,[0,.15,.35,.6,.8,1],[.070,.105,.128,.138,.134,.114])*rw*ts**.6; dp=np.interp(u,[0,.2,.5,.8,1],[.058,.081,.098,.101,.092])*rd; yo=np.linspace(.140,-.135,N); m=Mesh()
    for i in range(N):
        for sd in (1,-1):
            if (i,sd) in gone: continue
            fe=snapped.get((i,sd),.95 if i<N-3 else [.80,.62,.46][i-(N-3)]); ph=np.linspace(math.radians(172),math.radians(172-154*fe),8); t=(ph[0]-ph)/math.radians(154); dr=np.interp(i/(N-1),[0,.3,1],[.035,.075,.085]); y=yo[i]-dr*np.sin(np.clip(t*1.25,0,1)*math.pi/2)+(.045*np.clip((t-.78)/.22,0,1) if i>2 else 0); w=1+.03*r.normal()
            V=np.stack([sd*wd[i]*np.sin(ph)*w,y+.004*r.normal(),-dp[i]*np.cos(ph)],1)@R.T+C; m+=tube('x',V,np.interp(t,[0,.15,1],[.0068,.0074,.0060])*thick*(1 if (i,sd) not in snapped else np.linspace(1,.55,8)),4,cap=True,flat=.8)
    m+=tube('x',[CB(0,.115,.066*rd),CB(0,.085,.082*rd),CB(0,.03,.097*rd),CB(0,-.035,.102*rd),CB(0,-.065,.094*rd)],A([.012,.018,.013,.014,.004])*thick,5,flat=.6); M('ribcage',m,'chest')
    for sd,b in ((1,'l'),(-1,'r')):
        if b+'arm' in miss: continue
        S=c.h('uparm_'+b); E=c.h('forearm_'+b); W_=c.h('hand_'+b); m=tube('x',[CB(sd*.014,.118,.070*rd),CB(sd*.07*ts,.138,.064),CB(sd*.12*ts,.145,.014),S+R@A([0,.018,0])],A([.009,.0068,.0068,.009])*thick,5)
        if scap: a_,b_,c_=CB(sd*.070,.118,-.088),CB(sd*.085,-.045,-.112),S-[sd*.012,0,0]; m+=plate(a_,b_-a_,c_-a_,[(0,0),(np.linalg.norm(b_-a_),0),((c_-a_)@unit(b_-a_)+.012,np.linalg.norm(c_-a_)*.98),((c_-a_)@unit(b_-a_)-.012,np.linalg.norm(c_-a_)*.96)],.009*thick)+tube('x',[a_*.8+b_*.2,(a_+c_)/2+R@A([0,.012,-.018]),c_+R@A([0,.02,-.005])],[.005,.008,.011],4)
        M('shoulder_'+b,m,'chest'); limbbones(c,M,'arm_'+b,sd,thick,curl[0] if sd>0 else curl[1])
        Hh=c.h('thigh_'+b); K=c.h('shin_'+b); An=c.h('foot_'+b); M('femur_'+b,sphere('x',.023*thick,7,5).move(*(Hh-[0,.023*thick,0]))+longbone('x',Hh+[sd*.030,-.024,0],K+[0,.012,0],.0160*thick,6,.010,1.5,2.0),'thigh_'+b); v=unit(An-K)
        M('shinbones_'+b,longbone('x',K+v*.012,An,.0140*thick,6,0,2.0,1.5)+longbone('x',K+v*.045+[sd*.030,0,-.008],An+[sd*.022,-.006,-.004],.0068*thick,4,.004,1.6,1.8,thin=True)+lathe('x',[(0,0),(.019,.004),(.013,.015),(0,.018)],6).rot(90).move(*(K+[0,.006,.026*thick])),'shin_'+b)
        fd=(c.t('foot_'+b)-An)*[1,0,1]; M('footbones_'+b,boney_foot('x',An*[1,0,1]+[0,.066,0],fd,(0,1,0),4),'foot_'+b)
    c.cut('waist','spine',-.45); c.cut('head','head',-.55); c.cut('jaw','jaw',-1.2)
    for d in 'lr':
        if d+'arm' in miss: continue
        c.cut('arm_'+d,'uparm_'+d,-.16); c.cut('forearm_'+d,'forearm_'+d,-.14); c.cut('hand_'+d,'hand_'+d,-.30); c.cut('leg_'+d,'thigh_'+d,-.14); c.cut('shin_'+d,'shin_'+d,-.10)
    return at
def limbbones(c,M,limb,sd,thick,curl,s=1.08,sfx=''):
    up,lo,en=c.limbs[limb]; S,E,W=c.h(up),c.h(lo),c.h(en); u=unit(W-E); x=unit(np.cross(u,[0,0,1])); M('hum_'+limb,longbone('x',S,E,.0132*thick,6,.006,1.75,1.7),up); M('rad_'+limb,longbone('x',E+x*.010-u*.018,W+x*.012,.0088*thick,5,.006,1.7,1.2)+longbone('x',E-x*.012,W-x*.012,.0084*thick,5,-.008,1.35,1.8),lo)
    f=unit(c.t(en)-W); M('hand_'+limb,boney_hand('x',W+f*.006,f,(-sd*.8,-.35,.45),sd,curl,4,s*thick**.5),en)
def bgrip(c,sd='r',b=None,s=1.08):
    """handle centre, axis, forward for a closed bony hand"""
    m=1 if sd=='l' else -1; b=b or 'hand_'+sd; f=unit(c.t(b)-c.h(b)); n=A((-m*.8,-.35,.45)); n=unit(n-f*(n@f)); return c.h(b)+f*(.094*s)+n*.026*s,unit(np.cross(f,n))*m*-1,f
def hold2(P,gp,ax,ang=0.,s=1.08):
    """left hand closes on the weapon of the right one: gp, ax in rest space"""
    c=P.c; Rr=P.world('hand_r')[0]; G=P.point('hand_r',gp); a1=unit(Rr@ax); S=P.world('uparm_l')[1]; f1=unit(G-S+A([0,0,.05])); f1=unit(f1-a1*(f1@a1)); f0=unit(c.t('hand_l')-c.h('hand_l')); n0=A((-.8,-.35,.45)); n0=unit(n0-f0*(n0@f0)); a0=unit(np.cross(f0,n0))*-1; Rw=np.stack([f1,a1,np.cross(f1,a1)],1)@np.stack([f0,a0,np.cross(f0,a0)],1).T
    W=G-f1*.094*s-(Rw@n0)*.026*s; P.ik('arm_l',W,pole=(1,-.6,-.35),keep=False); P.R['hand_l']=P.world('forearm_l')[0].T@Rw
def both(c,gp,ax,skip=('die_back','die_fwd')):
    for k in c.clips:
        if k['name'] in skip: continue
        for P in k['fr']: hold2(P,gp,ax)
def thrust(c,st,T=1.1,w=.45,name='atk2',far=.50,low=.10,hand=78,extra={}):
    ex=lambda i:extra.get(i,{}); K=[(0,F0),(w,dict({'hips@':(0,-low,-.10),'spine':(4,-34,0),'head':(0,28,0),'uparm_r':(38,0,-10),'forearm_r':(-70,0,0),'hand_r':(hand,0,0),'uparm_l':(-34,0,10),'leg_l>':(0,.02,.04,-8),'leg_r>':(0,0,-.12)},**ex(0))),(w+.15,dict({'hips@':(0,-low*1.7,far*.62),'spine':(18,30,0),'head':(-14,-26,0),'uparm_r':(-72,0,16),'forearm_r':(24,0,0),'hand_r':(hand*.55,0,0),'uparm_l':(48,0,30),'leg_l>':(0,0,far),'leg_r>':(0,0,-.12,26)},**ex(1)),'snap'),(w+.36,dict({'hips@':(0,-low*1.7,far*.62),'spine':(20,32,0),'head':(-14,-26,0),'uparm_r':(-74,0,16),'forearm_r':(24,0,0),'hand_r':(hand*.55,0,0),'uparm_l':(48,0,30),'leg_l>':(0,0,far),'leg_r>':(0,0,-.12,26)},**ex(1))),(T,F0)]
    clip(c,name,T,lambda P,t,u:(stand(P,st),seq(P,t,K)),events={'hit':w+.12})
def skel_clips(c,st,inert,T=1.5,order=(.15,.35,.55)):
    """the usual clips, then: idle_inert (a statue) and sig_wake (head, arms, spine wake one after the other, with a rattle)"""
    biped_clips(c,**st); f1=lambda P,k:(stand(P,{**st,'pose':{b:tuple(A(v,float)*(1-k)) for b,v in st.get('pose',{}).items()},**{'arm_'+s:tuple(lerp(st.get('arm_'+s,st.get('arm',(0,12,18))),inert.get('arm_'+s,(0,8,4)),k)) for s in 'lr'}}))
    def pose(P,k,kh): f1(P,k); [P.rot(b,*(A(v,float)*(kh if b in('head','jaw','neck') else k))) if b[-1]!='@' else P.move(b[:-1],*(A(v,float)*k)) for b,v in inert.get('pose',{}).items()]; P.foot('leg_l'); P.foot('leg_r')
    clip(c,'idle_inert',1.,lambda P,t,u:pose(P,1.,1.),True,fps=4)
    def wake(P,t,u): kh=1-snap((u-order[0])/.10); k=1-ease((u-order[1])/.4); s=(ease((u-.05)/.1)*(1-ease((u-.75)/.2))); pose(P,k,kh); q=wave(t*13)*s; P.rot('spine',1.6*q,0,1.2*wave(t*11)*s); P.rot('head',0,5*wave(t*9)*s-30*s*ease((u-.3)/.1)*(1-ease((u-.5)/.12)),4*q); P.rot('jaw',16*max(0,wave(t*8))*s); P.rot('uparm_l',0,0,3*wave(t*12)*s); P.rot('uparm_r',0,0,3*wave(t*12,.3)*s)
    clip(c,'sig_wake',T,wake,events={'voice':T*order[0]})
def sand_on(c,at,rw,head=False,seed=0):
    """what they stood in: a ribcage half full of white sand that never stops running"""
    CB=c.C_; o=CB(0,0,0); R=c.frame('chest')[1]; sp=lambda p,n,k:(mix(mix('#efe8d6','#b9ab8a',.35+.9*nz(p,20,seed)),'#8d7c60',step(.62,.25,k.ao)*.6)*(1+.25*nz(p,240,seed,2))[:,None],.12)
    def sd(p): a=to_local(p,o,R); d=ell(a,(0,-.085,.004),(.116*rw,.10,.084)); return smax(d,a[:,1]+.055-.35*np.abs(a[:,0]-.02)+.10*a[:,2]+.010*noise3(p*22),.012)+.003*noise3(p*50)
    c.part('sand',sd,CB(-.2,-.3,-.2)-.03,CB(.2,.15,.2)+.03,.009,420,sp,rigid='chest',flesh=False); r=np.random.default_rng(seed)
    pb=c.h('hips'); c.mesh('sandlap',lathe('x',[(.085,0),(.070,.022),(.035,.040),(0,.046)],9,cap=False).scale(1.1,1,.8).jitter(.008,20,seed).move(0,pb[1]+.0,pb[2]-.010),sp,rigid='hips')
    for i,(x,z,y,L) in enumerate(((.082*rw,.070,-.135,.50),(-.050,.088,-.150,.34),(-.108*rw,-.03,-.15,.62),(.02,-.09,-.16,.40))):
        a=CB(x,y,z); c.bone(f'run{i}','chest',a,a-[0,L,0],.01,spring=(.03,.35,1.),skin=False); c.mesh(f'run{i}',tube('x',spline([a+[0,.02,-.2*z],a-[0,.03,0],a-[.004,L*.5,0],a-[0,L,0]],7),[.010,.0085,.0065,.006,.0055,.0045,.002],4),sp,rigid=f'run{i}',shade=.5)
    if head:
        for m,L in ((1,.34),(-1,.22)): a=at((m*.031,-.008,.072)); n=f'tear{(m+1)//2}'; c.bone(n,'head',a,a-[0,L,0],.01,spring=(.03,.35,1.),skin=False); c.mesh(n,tube('x',[a+[0,.004,-.022],a,a-[0,.03,-.014],a-[0,L*.5,-.016],a-[0,L,-.014]],[.0145,.0115,.0062,.005,.0018],5),sp,rigid=n,shade=.5)
    return sp
def web(p,n,k): return mix('#c9c5b6','#5d594f',.3+1.0*nz(p,16)+.35*np.sin((p[:,0]*1.3+p[:,1])*330)),.1
def bronze(s=0): return lambda p,n,k:(mix(c_metal(p,n,'#a87a3a','#4a2c12',.3,s),'#3f8a74',step(.08,.35,nz(p,12,s+3)-.2*(k.ao>.8))*.8),.55)
SILV=P_met('#dfe6ee','#4a5a68',.10,2)
def skel_pillar():
    """walled up alone, standing, inside a pillar with a leak in it"""
    c=Creature('skel_pillar','The Man in the Pillar','undead','a34',9,gore='bone',tex=1024,mass=38,weapon='silver sword',note='Walled up standing in a leaking pillar. Part of the pillar came out with him.'); c.blood=False
    c.biped(H=1.90,sh=.150,hip=.088,neck=.115,torso=.54,arm=(.33,.29,.18),ankle=.072,hunch=5,neckf=8,armdown=64,elbow=12,stance=1,toeout=6); ob=obsidian('#1e3038','#7f9aa0',('#4f7a2c',.72,7),1)
    at=bones(c,ob,1,.98,rw=.90,rd=.92,thick=.88,sq=(.93,1.06,1),spark='#b8ff9a',gone={(7,-1)},snapped={(8,-1):.35},gape=.06); hd=c.h('head'); ch=c.h('chest'); s=c.h('uparm_l')
    def drum(p): q=p-A([0,0,ch[2]-.01]); r=np.hypot(q[:,0],q[:,2]); th=np.arctan2(q[:,0],q[:,2]); d=np.maximum(np.abs(r-.262)-.036-.010*np.cos(th*16),np.abs(p[:,1]-s[1]+.05)-.215-.05*noise3(p*9)); a=th-2.05; return smax(smax(d,(np.abs(a)-1.02-.22*noise3(p*[5,7,5]+4))*.24,.01),-(ell(p,s+A([.10,-.17,.0]),(.13,.17,.15))),.01)+.004*noise3(p*40)
    stone=lambda p,n,k:(mix(mix('#8f897a','#54503f',.4+.9*nz(p,9)),'#3f6a26',step(-.05,.35,nz(p,6,2)-.3*k.cav)*.85),.25); c.part('pillar',drum,(-.12,ch[1]-.20,-.36),(.36,s[1]+.24,.28),.012,560,stone,rigid='chest',flesh=False,bump=lambda p:.002*nz(p,80))
    for i,(a,L,w,b) in enumerate(((c.C_(-.10,-.16,.05),.30,.020,'chest'),(c.C_(.03,-.13,.09),.24,.014,'chest'),(at((.02,-.11,.07)),.22,.012,'jaw'),(c.h('forearm_r')+[0,-.02,-.02],.24,.016,'forearm_r'),(c.h('hips')+[-.09,.03,.06],.42,.020,'hips'),(at((-.06,.06,-.07)),.46,.020,'head'),(c.h('hips')+[.06,-.0,-.08],.36,.022,'hips'))): hang(c,f'alga{i}',b,a,L,w,6,k=2+i%2,col_=P_weed(i,'#5f8a2a','#1c3a16'),nrm=(0,.1,1))
    o,ax,f=bgrip(c); N=ax; c.mesh('grip',tube('x',[o-ax*.085,o-ax*.02,o+ax*.055],[.0115,.013,.0115],7),lambda p,n,k:(mix('#2c3a4a','#10141c',.5+.5*np.sin((p@ax)*700)),.4),rigid='hand_r'); c.mesh('sword',lathe('x',[(0,-.018),(.017,-.008),(.017,.008),(0,.018)],8).map(lambda v:v@np.stack([f,ax,np.cross(f,ax)],1).T+o-ax*.10)+tube('x',[o+ax*.055-f*.105+ax*.02,o+ax*.062-f*.05,o+ax*.062+f*.05,o+ax*.055+f*.105+ax*.02],[.010,.0075,.0075,.010],6)+blade(o+ax*.065,ax,f,[(0,.021,.021),(.10,.019,.019),(.60,.0155,.0155),(.80,.012,.012),(.88,.0,.0)],.0045),SILV,rigid='hand_r')
    st=dict(pose={'head':(-2,0,0)},arm_l=(4,8,10),arm_r=(8,8,46),sway=1.6,breath=0,twitch=.15,stride=.70,step=1.35,waddle=2,swing=9,bob=.012,lean=1,look=.6,runlean=8)
    skel_clips(c,st,dict(arm_l=(38,-14,112),arm_r=(30,-12,122),pose={'head':(14,0,0),'uparm_l':(0,0,0)}),1.9); rake(c,st,'r',1.15,.46,'atk1',.40,130,36,.05,8); thrust(c,st,1.05,.42,far=.58)
    def list_(P,t,u): k=ease(t/.4)*(1-ease((t-2.3)/.4)); j=wave(t*1.6)*ease((t-.6)/.3)*k; stand(P,st); P.move('hips',.05*k,-.03*k,0); P.rot('spine',6*k,0,24*k); P.rot('head',0,16*k,34*k+10*j); P.rot('jaw',10*k); hd_=P.point('head',at((-.09,.03,.02))); P.ik('arm_r',lerp(P.world('hand_r')[1],P.world('hand_r')[1]+A([-.05,.0,.05]),k)); P.ik('arm_l',lerp(P.world('hand_l')[1],P.point('head',at((.115,.07,.0)))+A([.03,.03,0])+A([.025*max(0,-j),0,0]),k),pole=(1,.2,-.3),end=(0,0,60*k)); P.foot('leg_l',.05*k); P.foot('leg_r',-.05*k)
    clip(c,'sig_water_in_ear',2.7,list_,events={'voice':.9}); return c
def skel_sand_a():
    """the bull's man: his face is on the shield"""
    c=Creature('skel_sand_a','Bull','undead','a36',9,gore='bone',mass=52,weapon='short bronze sword, bull shield',note='Buried to the ribs in white sand. The bull on his shield is the angrier of the two.'); c.blood=False
    c.biped(H=1.74,sh=.190,hip=.102,neck=.075,torso=.50,arm=(.29,.25,.18),ankle=.072,hunch=14,neckf=16,armdown=54,elbow=26,stance=8,toeout=16); at=bones(c,obsidian('#33261f','#a3917a',('#d8cdb2',.62,6),4),4,1.04,rw=1.08,rd=1.05,thick=1.12,spark='#ffd890',curl=(.9,.95),sq=(1.05,.98,1.02),gone={(2,-1)}); sp=sand_on(c,at,1.08,seed=3)
    o,ax,f=bgrip(c); br=bronze(1); c.mesh('sword',tube('x',[o-ax*.075,o,o+ax*.055],[.012,.0135,.012],7)+sphere('x',.021,7,5).move(*(o-ax*.09-[0,.021,0]))+tube('x',[o+ax*.060-f*.05,o+ax*.058,o+ax*.060+f*.05],[.013,.011,.013],6)+blade(o+ax*.06,ax,f,[(0,.020,.020),(.10,.026,.026),(.24,.034,.034),(.36,.030,.030),(.47,0,0)],.006),br,rigid='hand_r')
    # shield: a round of hide and bronze with a real bull's brow
    q,al,fl=bgrip(c,'l'); w=c.at('forearm_l',.62); D=unit(A([.72,.10,.70])); Y=unit(A([0,1,0])-D*D[1]); X=np.cross(Y,D); SO=w+D*.055; G=lambda v:A(v,float)@np.stack([X,Y,D],1).T+SO; inv=lambda p:(p-SO)@np.stack([X,Y,D],1); R_=.300
    c.mesh('shield',lathe('x',[(R_,0),(R_+.006,.012),(R_-.02,.020),(.17,.050),(0,.062),(0,.046),(.17,.034),(R_-.03,.002),(R_,0)],22,cap=False).map(lambda v:G(v[:,[0,2,1]]*[1,-1,1])),lambda p,n,k:(np.where((np.hypot(*inv(p).T[:2])>.262)[:,None],br(p,n,k)[0],mix(mix('#5a2c1a','#1e0e08',.4+.9*nz(p,9)),'#c8bfa4',step(.1,.4,nz(p,14,3))*.45)),.4),rigid='forearm_l')
    def bull(p): a=inv(p); s=sym(a); d=smin(ell(a,(0,.055,.045),(.092,.085,.055)),ell(a,(0,-.085,.060),(.060,.075,.050)),.05); d=smin(d,ell(s,(.055,.035,.080),(.036,.024,.026)),.02); d=smax(d,-ell(s,(.058,.012,.100),(.022,.016,.022)),.006); d=smax(d,-ell(s,(.026,-.120,.104),(.013,.012,.016)),.005); d=smin(d,cap(s,(.085,.050,.040),(.150,.030,.035),.022,.010),.02); return smin(d,ell(a,(0,.115,.055),(.045,.035,.030)),.02)+.003*noise3(p*60)*(a[:,1]>.07)
    c.part('bull',bull,SO-.30,SO+.30,.0085,520,lambda p,n,k:((lambda a,s:(np.where((np.linalg.norm((s-[.058,.012,.088])/[.020,.015,.03],axis=1)<1)[:,None],mix('#c23a18','#3a0a06',nz(p,40)+.4),mix(mix(br(p,n,k)[0],'#2c1a10',step(.05,-.4,k.cav)*.8),'#6b2016',step(.5,.7,np.sin(a[:,1]*110+np.abs(a[:,0])*60))*.5*(a[:,1]>.0))),.55))(inv(p),sym(inv(p)))),rigid='forearm_l',flesh=False)
    H=Mesh(); 
    for m in (1,-1): H+=tube('x',[G(v) for v in spline([(m*.075,.095,.045),(m*.16,.125,.06),(m*.245,.19,.11),(m*.245,.29,.17)],8)],[.029,.028,.026,.023,.019,.014,.008,.0015],7)
    c.mesh('horns',H,lambda p,n,k:(mix(mix('#d6c79c','#6a5434',.3+.8*nz(p,20)),'#1c1410',step(.20,.29,(p-SO)@Y)),.55),rigid='forearm_l'); c.mesh('nosering',ring(G((0,-.155,.105)),X,.030,.0050,10,4,front=Y),P_gold,rigid='forearm_l')
    c.mesh('strap',ribbon([c.C_(-.13,.14,.03),c.C_(-.04,.03,.112),c.C_(.07,-.10,.112),c.C_(.13,-.19,.03),c.C_(.05,-.13,-.135),c.C_(-.09,.05,-.135),c.C_(-.13,.14,.03)],.018,(0,.3,1),18,wav=0) if 0 else tube_on(c,'forearm_r',.35,.92,.046,.038,9,3,2,.0,.006),br,rigid='forearm_r'); c.mesh('kilt',skirt(c,.150,.115,.185,.150,c.h('hips')[1]+.045,.60,20,5,4,.45,.025),lambda p,n,k:(mix(mix(c_cloth(p,n,'#7a2c22','#30100e',3),'#cfc2a2',step(.3,.6,np.sin(p[:,1]*90))*.6),'#b9ab8a',step(.05,.35,nz(p,8))*.5),.2),bones=['hips','thigh_l','thigh_r'],p=2.5)
    st=dict(pose={'hips@':(0,-.05,0),'head':(4,0,0)},arm_l=(44,-6,74),arm_r=(4,16,52),sway=2,breath=0,twitch=.1,stride=.52,step=1.05,waddle=7,swing=5,bob=.03,lean=6)
    skel_clips(c,st,dict(arm_l=(30,4,84),arm_r=(0,6,86),pose={'head':(20,0,0)}),1.6); thrust(c,st,1.0,.40,'atk1',.40,.08,60)
    def rush(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.55,{'hips@':(0,-.14,-.16),'spine':(24,26,0),'head':(10,-20,0),'uparm_l':(-14,0,-10),'forearm_l':(-14,0,0),'leg_l>':(0,.05,.06,-10),'leg_r>':(0,0,-.16)}),(.75,{'hips@':(0,-.10,.46),'spine':(14,-34,0),'head':(-10,26,0),'uparm_l':(-52,0,-18),'forearm_l':(26,0,0),'uparm_r':(40,0,-20),'leg_l>':(0,0,.52),'leg_r>':(0,0,-.06,26)},'snap'),(.95,{'hips@':(0,-.02,.48),'spine':(-10,-30,0),'head':(-14,26,0),'uparm_l':(-86,0,-18),'forearm_l':(30,0,0),'uparm_r':(40,0,-20),'leg_l>':(0,0,.52),'leg_r>':(0,0,.05,26)}),(1.4,F0)])
    clip(c,'atk2',1.4,rush,events={'hit':.70})
    def beat(P,t,u):
        k=ease(t/.35)*(1-ease((t-2.2)/.4)); b=max(0,wave(t*1.9))**2*k; stand(P,st); P.move('hips',0,-.05*k-.02*b,0); P.rot('spine',10*k,10*k,0); P.rot('head',-14*k+10*b,-10*k,0); P.rot('jaw',26*k*b); g=P.point('forearm_l',G((-.02,-.02,.17))); P.ik('arm_r',lerp(P.world('hand_r')[1],g+A([-.16,-.06,.10])+A([-.10,.08,.05])*(1-b),k),pole=(-1,-.4,-.3),end=(-20*k,0,50*k)); P.foot('leg_l',.06*k,0,.08*k,8*b); P.foot('leg_r',-.06*k,0,-.08*k)
    clip(c,'sig_beat_shield',2.6,beat,events={'voice':.5}); return c
def skel_sand_b():
    """the headsman; his own head is full of sand"""
    c=Creature('skel_sand_b','Hourglass','undead','a36',9,gore='bone',mass=58,weapon='two-handed cleaver',note='An executioner. The sand runs out of his eyes; when it is out he will stop.'); c.blood=False
    c.biped(H=1.86,sh=.205,hip=.100,neck=.085,torso=.54,arm=(.33,.29,.19),ankle=.072,hunch=22,neckf=24,armdown=60,elbow=26,stance=7,toeout=18); at=bones(c,obsidian('#3a3430','#b0a48e',('#e2d8c0',.75,5),9),9,1.02,rw=1.02,rd=1.05,thick=1.08,spark=None,curl=(.95,.95),gape=.42,snapped={(5,1):.45,(6,1):.38,(7,1):.5},sq=(1,1.03,1)); sp=sand_on(c,at,1.02,True,seed=7)
    o,ax,f=bgrip(c); br=P_met('#8a8a88','#6a4a2c',.45,3); L0,L1=-.30,.34; c.mesh('haft',tube('x',[o+ax*L0,o+ax*(L0+.02),o,o+ax*L1,o+ax*(L1+.34)],[.019,.0165,.0155,.0165,.014],7),lambda p,n,k:(mix(c_wood(p,n,'#6a4a2c','#22140a',ax),'#cfc2a2',step(.15,.4,nz(p,12))*.5),.25),rigid='hand_r'); e=o+ax*L1
    c.mesh('blade',plate(e,ax,f,[(.0,-.03),(.0,.05),(.02,.13),(.06,.205),(.16,.235),(.27,.225),(.36,.175),(.40,.10),(.36,.085),(.35,-.03),(.18,-.045)],.012)+ring(e+ax*.03,ax,.021,.006,8,4)+ring(e+ax*.31,ax,.020,.006,8,4),lambda p,n,k:(mix(mix(br(p,n,k)[0],'#dcdcd2',step(.145,.20,(p-e)@f)*.75),'#2a0e0a',step(.12,.4,nz(p,9,3))*.7),.55),rigid='hand_r')
    CB=c.C_; hd=c.h('head'); bz=bronze(5); th=np.linspace(0,2*np.pi,19); K=Mesh()                                         # broad collar of bronze plaques and a headsman's hood that rotted to a rag
    for i,t in enumerate(th[:-1]):
        if i in(4,11,12): continue
        a=CB(.095*math.sin(t),.135+.012*math.cos(t),-.018+.085*math.cos(t)); b=CB(.175*math.sin(t),.105-.045*math.cos(t)*(math.cos(t)>0),-.014+.150*math.cos(t)); d=unit(b-a); s=unit(np.cross(d,[0,1,0])); K+=blade(a,d,s,[(0,.013,.013),(.05,.021,.021),(np.linalg.norm(b-a),.026,.026)],.005)
    c.mesh('collar',K,bz,rigid='chest'); hf=lambda u,v:np.stack([at((0,0,0))[0]+(.086+.045*(1-v)**2)*np.sin((u-.5)*4.4)*np.sin(np.clip(v*-2.2+3.14,0,1.57))**.5,at((0,-.17,0))[1]+.325*v**.8,at((0,0,0))[2]-.012-(.106+.05*(1-v)**2)*np.cos((u-.5)*4.4)*np.sin(np.clip(v*-2.2+3.14,0,1.57))**.5],1); c.mesh('hood',shell('x',hf,14,8,lambda u,v,q:(noise3(q*14+3)>-.45+.3*(1-v))&(v>.3*np.abs(np.sin(u*8))),.005),lambda p,n,k:(mix(c_cloth(p,n,'#3a2a34','#140c12',2),'#d8cdb2',step(.05,.4,nz(p,9)+.3*n[:,1])*.7),.2),bones=['head','neck','chest'],p=5)
    c.mesh('kilt',skirt(c,.150,.115,.20,.165,c.h('hips')[1]+.045,.50,20,6,9,.5,.028),lambda p,n,k:(mix(mix(c_cloth(p,n,'#c9bd9c','#7a6c50',3),'#25323f',step(.75,.9,np.sin(np.arctan2(p[:,0],p[:,2])*12))*.8),'#efe8d6',step(.0,.4,nz(p,8))*.4),.15),bones=['hips','thigh_l','thigh_r'],p=2.5)
    st=dict(pose={'hips@':(0,-.05,0),'spine':(0,10,0)},arm_l=(20,0,60),arm_r=(24,4,62),hand_r=(0,0,0),sway=2.5,breath=0,twitch=.1,stride=.60,step=1.5,waddle=6,swing=4,bob=.03,lean=6)
    skel_clips(c,st,dict(arm_l=(20,0,50),arm_r=(20,-4,40),pose={'head':(26,0,0)}),2.)
    def chop(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.62,{'hips@':(0,.02,-.10),'spine':(-20,-16,-8),'head':(-4,12,0),'uparm_r':(-122,0,-6),'forearm_r':(-30,0,0),'leg_l>':(0,.06,.10,-10),'leg_r>':(0,0,-.08)}),(.80,{'hips@':(0,-.20,.24),'spine':(46,10,0),'head':(-34,-6,0),'uparm_r':(-16,0,14),'forearm_r':(40,0,0),'jaw':(16,0,0),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.08,24)},'snap'),(1.10,{'hips@':(0,-.21,.23),'spine':(50,10,0),'head':(-34,-6,0),'uparm_r':(-10,0,14),'forearm_r':(42,0,0),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.08,24)}),(1.7,F0)])
    clip(c,'atk1',1.7,chop,events={'hit':.76})
    def mow(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.55,{'hips@':(-.05,-.08,-.04),'spine':(4,-58,0),'chest':(0,-14,0),'head':(0,52,0),'uparm_r':(-20,0,-44),'forearm_r':(-6,0,0),'hand_r':(30,0,0),'leg_l>':(0,0,.06),'leg_r>':(0,0,-.12)}),(.78,{'hips@':(.05,-.12,.14),'spine':(16,60,0),'chest':(0,16,0),'head':(-6,-50,0),'uparm_r':(-52,0,42),'forearm_r':(14,0,0),'hand_r':(40,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.12,20)},'snap'),(1.0,{'hips@':(.05,-.12,.14),'spine':(18,70,0),'chest':(0,20,0),'head':(-6,-56,0),'uparm_r':(-52,0,52),'forearm_r':(14,0,0),'hand_r':(40,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.12,20)}),(1.6,F0)])
    clip(c,'atk2',1.6,mow,events={'hit':.70})
    def sift(P,t,u): k=ease(t/.6)*(1-ease((t-2.8)/.5)); stand(P,st); P.rot('spine',-6*k,0,8*k); P.rot('head',(34-54*ease((t-1.8)/.15)*(1-ease((t-2.6)/.3)))*k,-10*k,-30*k); P.rot('jaw',24*k); P.rot('uparm_r',10*k,0,-10*k); P.foot('leg_l',.04*k); P.foot('leg_r',-.04*k)
    clip(c,'sig_run_out',3.3,sift,events={'voice':1.9}); both(c,o+ax*-.23,ax); return c
DUST=('#8f8a7c',.80,6)
def webs(c,name,pairs,bones_,w=.010,seed=0):
    """sagging threads between points"""
    r=np.random.default_rng(seed); m=Mesh()
    for a,b,sag,k in pairs:
        a,b=A(a,float),A(b,float)
        for i in range(k): j=.035*r.normal(size=3); m+=ribbon([a+j,(a+b)/2+j*.5-[0,sag*(.6+.8*r.random()),0],b+.035*r.normal(size=3)],[w,w*.45,w],(.3,.2,1),6,1.*r.normal(),.0,.4)
    c.mesh(name,m,web,bones=bones_,p=4,dens=.7)
def skel_dust_a():
    """the king nobody dusted"""
    c=Creature('skel_dust_a','The Undusted King','undead','a38',9,gore='bone',mass=46,weapon='iron sceptre-mace',note='Somebody set a crown on a guard for a joke, four hundred years ago. He took it seriously.'); c.blood=False
    c.biped(H=1.84,sh=.172,hip=.096,neck=.10,torso=.52,arm=(.31,.27,.18),ankle=.072,hunch=2,neckf=4,armdown=60,elbow=20,stance=3,toeout=14); at=bones(c,obsidian('#261f36','#8a7f9c',DUST,13),13,1.0,rw=1.0,thick=1.,spark='#c89aff',sq=(.96,1.05,1),snapped={(3,1):.55}); hd=c.h('head'); o0=at((0,.062,-.010)); K=Mesh(); r=np.random.default_rng(2)
    K+=ring(o0,(0,1,.08),.094,.0085,20,4)+ring(o0+A([0,.018,0]),(0,1,.08),.094,.0045,20,3)
    for i in range(9):
        t=i*2*np.pi/9; N=A([math.sin(t),0,math.cos(t)]); h=(.135 if i%2==0 else .085)*(1+.12*r.normal()); 
        if i==4: h=.03
        if i==1: N=N+A([.0,-.0,.35])
        K+=tube('x',[o0+N*.094+[0,-.005,0],o0+N*.100+[0,h*.5,0],o0+N*(.118 if i!=1 else .15)+[0,h,0]],[.0105,.0085,.0012],4)
    c.mesh('crown',K,lambda p,n,k:(mix(c_metal(p,n,'#9a8448','#3a2410',.3,3),'#c9c5b6',step(.1,.5,nz(p,20)+.4*n[:,1])*.55),.55),rigid='head'); c.mesh('ruby',sphere('x',.014,7,5).scale(1,1.3,.6).move(*(o0+[0,-.008,.098])),lambda p,n,k:(mix('#a01024','#2a0208',.5+nz(p,40)),.95,np.full(len(p),.15)),rigid='head')
    # veils of cobweb: from the crown to the floor, open in front
    zc=o0[2]; vf=lambda u,v:(lambda a,q,R:np.stack([o0[0]+R*np.sin(a),o0[1]+.02-(o0[1]-.10)*q+.02*np.sin(a*9)*q,zc-.02+R*np.cos(a)*(1+.25*q)],1))(np.pi+(u-.5)*4.6,1-v,np.interp(1-v,[0,.06,.16,.30,.6,1],[.100,.118,.150,.245,.27,.36])*(1+.06*np.sin(u*31)))
    c.bone('veil','chest',c.h('hips')+[0,.1,-.26],c.h('hips')+[0,-.75,-.36],.10,spring=(.25,.3,.6),skin=False); c.mesh('veil',shell('x',vf,18,13,lambda u,v,q:(v>.16+.42*(noise3(np.stack([u*13,u*0,u*0+3],1))+.2))&(noise3(q*[17,6,17]+2)>-.36-.2*(v>.8)),.003),web,bones=['head','chest','uparm_l','uparm_r','veil'],p=3)
    webs(c,'threads',[(c.C_(.10,-.05,.08),c.h('forearm_l'),.05,3),(c.C_(-.10,-.02,.09),c.h('forearm_r'),.06,3),(at((.02,-.10,.06)),c.C_(.05,.0,.10),.02,2),(c.C_(-.08,-.12,.08),c.C_(.09,.05,.09),.03,2),(c.C_(0,-.16,.07),c.h('hips')+[.05,.08,.08],.02,2)],['chest','head','forearm_l','forearm_r','hips'],seed=4)
    # a fat spider lives in his ribs
    s=c.C_(-.02,-.035,.02); S=sphere('x',.030,8,6).scale(1,.9,1.25).move(*(s-[0,.03,0]))+sphere('x',.016,6,4).move(*(s+[0,-.022,.042]))
    for i in range(8): m=1 if i%2 else -1; a=(i//2-1.5)*.5; S+=tube('x',[s+[m*.01,-.01,.036],s+[m*(.050),.022,.036+.05*a],s+[m*.082,-.030,.036+.095*a]],[.0036,.0034,.0012],3)
    c.mesh('spider',S,lambda p,n,k:(mix(mix('#4a2a1c','#120a08',.4+nz(p,50)),'#d8b060',step(.004,.002,np.abs(np.abs(p[:,0]-s[0])-.010))*(p[:,2]<s[2]+.02)),.6),rigid='chest')
    o,ax,f=bgrip(c); br=bronze(8); N=np.cross(ax,f); M=tube('x',[o-ax*.26,o-ax*.24,o,o+ax*.30],[.018,.011,.0125,.0125],7)
    for i in range(6): t=i*np.pi/3; d=f*math.cos(t)+N*math.sin(t); M+=plate(o+ax*.27+d*.012,ax,d,[(0,0),(.02,.045),(.07,.060),(.12,.040),(.14,0)],.007)
    M+=tube('x',[o+ax*.40,o+ax*.43,o+ax*.47],[.016,.013,.001],6); c.mesh('sceptre',M,lambda p,n,k:(mix(P_met('#6c6a70','#5a3018',.4,3)(p,n,k)[0],'#c0a050',step(.012,.006,np.abs(np.abs((p-o)@ax)-.06))),.5),rigid='hand_r')
    st=dict(pose={'head':(-8,0,0)},arm_l=(6,16,34),arm_r=(14,14,58),sway=1.4,breath=0,twitch=0,stride=.58,step=1.5,waddle=2,swing=7,bob=.012,lean=-3,runlean=6)
    skel_clips(c,st,dict(arm_l=(14,2,36),arm_r=(26,2,70),pose={'head':(16,0,0)}),2.2); rake(c,st,'r',1.35,.58,'atk1',.36,160,30,.06,10)
    def back(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.45,{'spine':(0,44,0),'head':(-8,-40,0),'uparm_r':(-66,0,50),'forearm_r':(-50,0,0),'leg_l>':(0,0,-.06),'leg_r>':(0,.03,.05)}),(.62,{'hips@':(0,-.08,.14),'spine':(6,-46,0),'head':(-8,40,0),'uparm_r':(-70,0,-52),'forearm_r':(14,0,0),'leg_l>':(0,0,-.10,20),'leg_r>':(0,0,.32)},'snap'),(.8,{'hips@':(0,-.08,.14),'spine':(6,-54,0),'head':(-8,46,0),'uparm_r':(-64,0,-64),'forearm_r':(14,0,0),'leg_l>':(0,0,-.10,20),'leg_r>':(0,0,.32)}),(1.25,F0)])
    clip(c,'atk2',1.25,back,events={'hit':.57})
    def judge(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.7,dict(F0,**{'spine':(-10,0,0),'head':(-16,0,0),'uparm_r':(-150,0,-14),'forearm_r':(36,0,0),'uparm_l':(-30,0,30),'forearm_l':(-40,0,0)})),(1.3,dict(F0,**{'spine':(-12,0,0),'head':(-18,0,0),'uparm_r':(-154,0,-14),'forearm_r':(36,0,0),'uparm_l':(-34,0,34),'forearm_l':(-40,0,0),'jaw':(18,0,0)})),(1.48,dict(F0,**{'spine':(10,-8,0),'head':(4,6,0),'uparm_r':(-72,0,6),'forearm_r':(50,0,0),'hand_r':(66,0,0),'jaw':(22,0,0)}),'snap'),(2.1,dict(F0,**{'spine':(10,-8,0),'head':(4,6,0),'uparm_r':(-72,0,6),'forearm_r':(50,0,0),'hand_r':(66,0,0)})),(2.6,F0)])
    clip(c,'sig_judge',2.6,judge,events={'voice':1.4}); return c
def skel_dust_b():
    """four arms, and in four hundred years a great deal of web between them"""
    c=Creature('skel_dust_b','Weaver','undead','a38',9,gore='bone',mass=48,weapon='two hooked knives and two hands',note='Two men were buried in one niche and got up as one.'); c.blood=False
    c.biped(H=1.72,sh=.178,hip=.098,neck=.085,torso=.56,arm=(.32,.30,.18),ankle=.072,hunch=26,neckf=30,armdown=22,elbow=30,stance=12,toeout=26); ob=obsidian('#1c2c34','#7f98a0',DUST,17); at=bones(c,ob,17,.98,rw=1.0,rd=1.1,thick=.94,spark='#ff9a5a',sq=(.92,1.0,1.1),ribs=11,curl=(.95,.95),gape=.22,gone={(4,1)}); M=lambda n,m,b,**k:c.mesh(n,m,ob,rigid=b,bump=B_ob,**k); o,R=c.frame('chest')
    for s,m in (('l',1),('r',-1)):
        S=c.C_(m*.140,-.045,.010); E=S+unit(A([m*.80,-.62,.10]))*.27; W=E+unit(A([m*.10,-.40,.92]))*.25; T=W+unit(A([-m*.1,-.25,1]))*.17
        c.bone('uparm2_'+s,'chest',S,E,.04); c.bone('forearm2_'+s,'uparm2_'+s,E,W,.035); c.bone('hand2_'+s,'forearm2_'+s,W,T,.03); c.limb('arm2_'+s,'uparm2_'+s,'forearm2_'+s,'hand2_'+s); M('clav2_'+s,tube('x',[c.C_(m*.012,-.02,.105),c.C_(m*.09,-.03,.085),S+R@A([0,.012,0])],[.008,.007,.010],5)+plate(c.C_(m*.06,-.02,-.115),c.C_(m*.07,-.15,-.12)-c.C_(m*.06,-.02,-.115),S-c.C_(m*.06,-.02,-.115),[(0,0),(.13,0),(.05,.10),(.01,.10)],.009),'chest'); limbbones(c,M,'arm2_'+s,m,.92,.35)
        c.cut('arm2_'+s,'uparm2_'+s,-.14); c.cut('forearm2_'+s,'forearm2_'+s,-.12)
        o_,ax,f=bgrip(c,s); X=np.cross(ax,f); q=lambda a,b:o_+ax*a+f*b; Q=[q(*v) for v in spline([(.06,0),(.12,.010),(.20,.045),(.275,.115),(.29,.20)],8)]; c.mesh('knife_'+s,ribbon(Q,[.014,.020,.024,.018,.002],X,8,0,0,0,.0035)+tube('x',[q(-.07,-.004),q(-.02,0),q(.06,0)],[.014,.012,.0135],6)+ring(q(-.085,-.006),f,.016,.0045,8,4),lambda p,n,k:(mix(c_metal(p,n,'#a4a8a0','#6a3a1a',.42,5),'#241812',step(.045,.035,np.abs((p-o_)@ax+.01))),.55),rigid='hand_'+s)
    U=lambda s:(c.h('uparm_'+s),c.h('forearm_'+s),c.h('hand_'+s),c.h('forearm2_'+s),c.h('hand2_'+s))
    for s,m in (('l',1),('r',-1)):
        S,E,W,E2,W2=U(s); C1=c.C_(m*.12,-.10,-.02)
        def fan(u,v,S=S,E=E,W=W,E2=E2,C1=C1): a=lerp(S,E,1)*0+S[None]*(1-u[:,None])+(E*.55+W*.45)[None]*u[:,None]; b=C1[None]*(1-u[:,None])+E2[None]*u[:,None]; q=a*v[:,None]+b*(1-v[:,None]); q=q-A([0,1,0])*(.05*np.sin(np.pi*u)*(.4+v))[:,None]; return q if m>0 else q
        c.mesh('membrane_'+s,shell('x',fan if m>0 else (lambda u,v,f=fan:f(1-u,v)),9,6,lambda u,v,q:noise3(q*26+3)>-.12-.5*np.abs(v-.5),.003),web,bones=['chest','uparm_'+s,'forearm_'+s,'uparm2_'+s,'forearm2_'+s],p=4)
    webs(c,'threads',[(c.C_(-.09,.0,.09),c.C_(.08,-.13,.09),.03,3),(at((-.05,-.03,.05)),c.h('uparm_r'),.03,2),(at((.05,-.06,.03)),c.h('uparm_l'),.03,2),(c.h('hips')+[.1,.06,.05],c.h('shin_r'),.08,2),(c.h('hips')+[-.1,.02,.05],c.h('shin_l'),.06,2)],['chest','head','hips','thigh_l','thigh_r'],seed=9)
    for i,(p0,L,b) in enumerate(((c.h('forearm_l')+[0,-.01,0],.30,'forearm_l'),(c.h('forearm_r')+[0,-.01,0],.24,'forearm_r'),(at((0,.02,-.10)),.42,'head'),(c.C_(0,-.15,-.09),.36,'chest'))): hang(c,f'rag{i}',b,p0,L,.022,6,k=3,col_=web)
    c.mesh('cocoon',sphere('x',.040,8,6).scale(.8,1.7,.8).move(*(c.C_(.02,-.15,.0)))+tube('x',[c.C_(.02,.03,.0),c.C_(.02,-.03,0)],.004,3),lambda p,n,k:(mix('#d6d0bc','#7a705c',.4+.5*np.sin((p[:,1]+p[:,0]*.6)*520)+.5*nz(p,30)),.15),rigid='chest')
    st=dict(pose={'hips@':(0,-.17,0),'head':(-6,0,10)},arm=(56,34,66),sway=5,breath=0,twitch=.8,stride=.50,step=.80,waddle=9,swing=10,lift=.10,bob=.02,lean=10,look=2.5)
    skel_clips(c,st,dict(arm_l=(34,-6,118),arm_r=(34,-6,118),pose={'head':(24,0,0),'hips@':(0,0,0)}),1.4); rake(c,st,'r',.95,.38,'atk1',.36,110,40,.05,14)
    def scis(P,t,u): stand(P,st); seq(P,t,[(0,F0),(.45,{'hips@':(0,-.06,-.10),'spine':(-14,0,0),'uparm_l':(10,0,62),'uparm_r':(10,0,-62),'uparm2_l':(-10,0,40),'uparm2_r':(-10,0,-40),'jaw':(10,0,0),**F0}),(.60,{'hips@':(0,-.04,.34),'spine':(26,0,0),'head':(-24,0,0),'uparm_l':(-26,-46,-34),'uparm_r':(-26,46,34),'uparm2_l':(-40,-40,-20),'uparm2_r':(-40,40,20),'jaw':(38,0,0),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.04,24)},'snap'),(.85,{'hips@':(0,-.06,.32),'spine':(28,0,0),'head':(-20,0,0),'uparm_l':(-26,-60,-40),'uparm_r':(-26,60,40),'uparm2_l':(-40,-54,-26),'uparm2_r':(-40,54,26),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.04,24)}),(1.3,F0)])
    clip(c,'atk2',1.3,scis,events={'hit':.55})
    def weave(P,t,u):
        k=ease(t/.4)*(1-ease((t-2.6)/.4)); stand(P,st); P.rot('head',-6*k,24*wave(t*.9)*k,20*wave(t*.45)*k); P.rot('spine',0,10*wave(t*.9)*k,0); P.rot('jaw',8*k*max(0,wave(t*4)))
        for i,(b,m) in enumerate((('uparm_l',1),('uparm_r',-1),('uparm2_l',1),('uparm2_r',-1))): w=wave(t*1.35,i*.25); v=wave(t*1.35,i*.25+.25); P.rot(b,(-12+22*w)*k,0,m*20*v*k); P.rot(b.replace('uparm','forearm'),(-22+26*v)*k,0,0); P.rot(b.replace('uparm','hand'),18*w*k,24*v*k,0)
        P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_weave',3.,weave,events={'voice':.5})
    for q in c.clips:
        if q['name'] in('walk','run','idle'):
            for i,P in enumerate(q['fr']): w=wave(i/(q['n']-1)); P.rot('uparm2_l',14*w,0,6*w); P.rot('uparm2_r',-14*w,0,6*w); P.rot('forearm2_l',10*w); P.rot('forearm2_r',-10*w)
    return c
OCH=lambda test:lambda p,n,k,r,g:(mix(r,'#b8502a',np.clip(test(p),0,1)*step(-.35,.1,nz(p,30))*.92),g*(1-.5*np.clip(test(p),0,1)))
def lizskull(c,at,b='head',s=1.):
    """skull of a big tuatara worn as a helm: beak, long eye holes, a comb of spines"""
    def f(p):
        u=(p-at((0,.052,.012)))/s; q=sym(u); d=ell(u,(0,.020,-.010),(.092,.066,.115)); d=smin(d,ell(u,(0,.002,.105),(.058,.040,.085)),.04); d=smin(d,cap(u,(0,.0,.165),(0,-.045,.196),.024,.009),.016); d=smin(d,chain(q,[(.030,.036,.14),(.062,.050,.075),(.086,.040,.005),(.100,.0,-.08)],[.011,.016,.016,.012]),.014)
        d=smax(d,-ell(q,(.066,.016,.062),(.030,.021,.034)),.008); d=smax(d,-ell(q,(.018,.018,.172),(.009,.008,.013)),.004); d=smax(d,-ell(q,(.085,.030,-.055),(.020,.018,.032)),.006); d=smax(d,-ell(u,(0,-.045,-.01),(.080,.080,.115)),.006); return smax(d,-(u[:,1]+.030-.10*(u[:,2]>.10)*step(.10,.14,u[:,2])),.004)*s
    return f
def skel_shrine_a():
    """priest guard of the lizard shrine: he wanted a tail so much that they gave him one"""
    c=Creature('skel_shrine_a','Tail-Bearer','undead','a46',9,gore='bone',mass=48,weapon='spear with an obsidian leaf',note='Lizard-cult guard. The helm is a tuatara skull; the tail was wired on after death, with his consent.'); c.blood=False
    c.biped(H=1.80,sh=.168,hip=.096,neck=.10,torso=.52,arm=(.31,.28,.18),ankle=.072,hunch=20,neckf=30,armdown=56,elbow=24,stance=6,toeout=12); hz=c.h('hips'); ty=lambda p:step(.0055,.003,np.abs(np.mod(p[:,1]*1.,.075)-.037))*(np.abs(p[:,0])>.10)+step(.012,.006,np.abs(p[:,0]))*(p[:,2]>.05)*(p[:,1]>1.0)
    at=bones(c,obsidian('#1d3230','#7fa392',('#5a4a34',.45,7),21,OCH(ty)),21,.98,rw=.96,spark='#ffb030',eyeglow=1.,jaw=True,curl=(.5,.95)); bo=lambda p,n,k:(mix(mix(c_bone(p,n,3,'#d8c99c','#6a5434'),'#b8502a',step(.0045,.0025,np.abs(np.abs(p[:,0])-.030-.012*np.sin(p[:,2]*60)))*.9),'#3a2a18',step(.0,-.4,k.cav)*.7),.35); lo,hi=at((-.13,-.02,-.14)),at((.13,.15,.24)); c.part('helm',lizskull(c,at),lo,hi,.0062,720,bo,rigid='head',flesh=False)
    S=Mesh(); T=Mesh()
    for i in range(7): z=.085-.036*i; a=at((0,.118-abs(i-2.4)*.006,z)); S+=tube('x',[a-[0,.012,0],a+[0,.030,-.012],a+[0,.062-.004*abs(i-2),-.034]],[.0105,.007,.001],4)
    for m in (1,-1):
        for i in range(6): a=at((m*(.022+.0085*i),.030+.003*i,.176-.021*i)); T+=tube('x',[a,a+[m*.002,-.016,.002]],[.0048,.0008],3)
    c.mesh('crest',S,lambda p,n,k:(mix('#b8502a','#d8c99c',step(.0,.05,p[:,1]-at((0,.12,0))[1])),.4),rigid='head'); c.mesh('fangs',T,lambda p,n,k:(np.tile(col('#e0d2a8'),(len(p),1)),.6),rigid='head')
    # tail
    ob=obsidian('#1d3230','#7fa392',('#5a4a34',.45,7),22); Q=spline([hz+[0,.0,-.07],hz+[0,-.16,-.17],hz+[0,-.42,-.36],hz+[0,-.62,-.66],hz+[0,-.68,-.98]],17); par='hips'
    for j in range(4):
        a,b=Q[j*4],Q[j*4+4]; n=f'tail{j}'; c.bone(n,par,a,b,.03,spring=(.45,.2,.25) if j else None,skin=False); par=n; m=Mesh()
        for i in range(4):
            i_=j*4+i; q=(Q[i_]+Q[i_+1])/2; d=unit(Q[i_+1]-Q[i_]); h=np.linalg.norm(Q[i_+1]-Q[i_])*.42; k=.024*(1-i_/19); u=unit(np.cross(d,[1,0,0])); u=u if u[1]>0 else -u; m+=tube('x',[q-d*h,q,q+d*h],[k,k*.7,k],5)+tube('x',[q,q+u*(k+.030*(1-i_/22)),q+u*(k+.040*(1-i_/22))+d*.02],[k*.4,k*.3,.001],3)+tube('x',[q-u*k*.6,q-u*(k+.022*(1-i_/20))+d*.012],[k*.35,.002],3)
            if i_<9: m+=tube('x',[q+[-k-.028*(1-i_/10),0,0],q,q+[k+.028*(1-i_/10),0,0]],[.003,.007,.003],3)
        c.mesh(n,m,ob,rigid=n,bump=B_ob)
    c.cut('tail','tail0',-.3); c.cut('tail_tip','tail2',-.05); c.mesh('wire',sum((ring(Q[i],Q[i+1]-Q[i],.030-.001*i,.0032,7,3) for i in (0,1,2)),Mesh()),P_met('#b07a3a','#3f8a74',.4),bones=['hips','tail0'],p=5)
    cl=lambda p,n,k:(mix(mix(c_scales(p,n,'#5d6a34','#23280f',.014,3),'#b8502a',step(.6,.8,np.sin(p[:,1]*70))*.8),'#8a7a5a',step(.1,.4,nz(p,9))*.4),.35); c.mesh('loin',skirt(c,.140,.105,.150,.125,hz[1]+.045,.44,18,7,2,.62,.015),cl,bones=['hips','thigh_l','thigh_r'],p=2.5)
    m=Mesh()                                                              # necklace: claws and little skulls
    for i in range(11): t=(i-5)*.23; a=c.C_(.130*math.sin(t),.118-.075*math.cos(t*.9),.040+.082*math.cos(t)); m+=tube('x',[a+[0,.012,0],a+[0,-.012,.010],a+[0,-.040,.002]],[.006,.0075,.001],4)
    c.mesh('claws',m,lambda p,n,k:(mix('#d8c99c','#4a3420',.4+nz(p,50)),.5),rigid='chest')
    o,ax,f=bgrip(c); N=np.cross(ax,f); e=o+ax*.92; c.mesh('shaft',tube('x',[o-ax*.62,o-ax*.2,o+ax*.35,e],[.0115,.0135,.013,.011],6),lambda p,n,k:(mix(c_wood(p,n,'#5a3c22','#20120a',ax),'#b8502a',step(.02,.012,np.abs(np.mod((p-o)@ax,.24)-.12))),.3),rigid='hand_r'); c.mesh('spearhead',blade(e-ax*.03,ax,f,[(0,.010,.010),(.03,.030,.030),(.10,.048,.048),(.20,.034,.034),(.31,0,0)],.011),obsidian('#1a2438','#a8bccf',None,4),rigid='hand_r',bump=B_ob); c.mesh('binding',ring(e,ax,.016,.0055,8,4)+ring(e-ax*.012,ax,.016,.0055,8,4),P_rope(),rigid='hand_r')
    for i,x in enumerate((.02,-.02)): hang(c,f'feather{i}','hand_r',e-ax*.03+f*x,.20,.013,5,col_=lambda p,n,k:(mix('#2f8a7a','#c8502a',step(-.2,.2,nz(p,18,i))),.3),k=1)
    st=dict(pose={'hips@':(0,-.07,0),'head':(-4,0,0)},arm_l=(38,18,58),arm_r=(18,14,66),sway=5,breath=0,twitch=.35,stride=.62,step=1.15,waddle=5,swing=9,lift=.10,bob=.03,lean=8,look=2)
    skel_clips(c,st,dict(arm_l=(20,4,20),arm_r=(8,10,74),pose={'head':(8,0,0)}),1.6)
    ex={0:{'forearm_r':(-10,0,0),'hand_r':(34,0,0),'uparm_r':(44,0,-6)},1:{'hand_r':(8,0,0),'uparm_r':(-46,0,14),'forearm_r':(0,0,0)}}; thrust(c,st,1.05,.42,'atk1',.55,.07,30,ex)
    def tailspin(P,t,u):
        stand(P,st); a=360*ease((t-.35)/.55); w=ease(t/.35)*(1-ease((t-.95)/.4)); P.move('hips',0,(-.10+.12*math.sin(math.pi*lin((t-.35)/.55)))*w,0); P.R['hips']=ry(math.radians(-30*ease(t/.35)*(1-ease((t-.35)/.2))+a))@P.R.get('hips',I3); P.rot('spine',20*w); P.rot('uparm_l',-30*w,0,50*w); P.rot('uparm_r',-10*w,0,-40*w)
        for i in range(4): P.rot(f'tail{i}',(-16 if i else -34)*w,-18*w,0)
        if t<.33 or t>.95: P.foot('leg_l'); P.foot('leg_r')
        else: P.rot('thigh_l',-30,0,8); P.rot('shin_l',50); P.rot('thigh_r',-8,0,-8); P.rot('shin_r',44)
    clip(c,'atk2',1.4,tailspin,events={'hit':.68})
    def bask(P,t,u):
        k=ease(t/.5)*(1-ease((t-2.6)/.5)); b=wave(t*2.2)*k; stand(P,st); P.move('hips',0,-.24*k+.05*b,0); P.rot('spine',24*k); P.rot('head',(-46+14*b)*k,20*wave(t*.6)*k,0); P.rot('jaw',(18+14*b)*k)
        for s,m in (('l',1),('r',-1)): P.rot('uparm_'+s,0,0,m*34*k); P.foot('leg_'+s,m*.08*k,0,0)
        for i in range(4): P.rot(f'tail{i}',-10*k,24*wave(t*1.1,-.12*i)*k,0)
    clip(c,'sig_lizard',3.1,bask,events={'voice':.6}); return c
def skel_shrine_b():
    """squat, wide and quick; reaps for the lizard god"""
    c=Creature('skel_shrine_b','Toad','undead','a46',9,gore='bone',mass=55,weapon='two sickles',note='The other shrine guard. Half the height of his colleague, twice the shoulders, and a sickle in each fist.'); c.blood=False
    c.biped(H=1.40,head=.21,sh=.245,hip=.125,neck=.045,torso=.45,arm=(.31,.29,.18),leg=None,ankle=.072,hunch=20,neckf=28,armdown=46,elbow=30,stance=16,toeout=30); hz=c.h('hips'); cy=c.h('chest')[1]
    hand=lambda p:np.exp(-((np.linalg.norm((p-c.h('head')-[.03,.14,.08])/[1,1,3],axis=1)-.0)/.022)**2)*1.6
    at=bones(c,obsidian('#2c2416','#a89a6a',('#6a5a34',.40,6),25,OCH(lambda p:step(.007,.004,np.abs(np.mod(p[:,1]*.8+np.abs(p[:,0]),.10)-.05))*(p[:,1]>.55)*(p[:,1]<1.12)+hand(p))),25,1.08,rw=1.12,rd=1.32,thick=1.32,spark='#ff6a2a',sq=(1.14,.90,1.05),curl=(.95,.95),gape=.16,ribs=9,tj=8,skullkw=dict(brow=1.5)); br=bronze(3); bo=lambda p,n,k:(c_bone(p,n,3,'#d8c99c','#6a5434'),.4)
    J=Mesh()                                                              # lizard jaw across the brow like a visor, quills behind
    for m in (1,-1): J+=tube('x',[at(v) for v in ((0,.062,.108),(m*.040,.060,.094),(m*.076,.050,.045),(m*.088,.035,-.02))],[.010,.012,.0125,.007],6)
    for i in range(12): t=(i-5.5)*.22; a=at((.085*math.sin(t),.062-.004*abs(i-5.5),.005+.100*math.cos(t))); J+=tube('x',[a,a+[.004*(i-5.5)*.5,-.020,.006]],[.006,.001],3)
    c.mesh('visor',J,bo,rigid='head'); Q=Mesh(); r=np.random.default_rng(3)
    for i in range(13): t=(i-6)*.24; a=at((.060*math.sin(t),.095,-.02-.045*math.cos(t))); d=unit(A([math.sin(t)*.9,.85+.2*r.random(),-.65*math.cos(t)])); Q+=tube('x',[a-d*.02,a+d*.09,a+d*(.17+.05*r.random())],[.0050,.0042,.0008],3)
    c.mesh('quills',Q,lambda p,n,k:(mix('#e0d4b0','#2a1a10',step(-.2,.2,np.sin(np.linalg.norm(p-at((0,.05,0)),axis=1)*130))),.4),rigid='head')
    def pad(p): s=c.h('uparm_l'); return np.minimum(*[local(p,c.h('uparm_'+x)+[m*.03,.02,0],.2,lambda p,m=m,x=x:(lambda u:smax(np.abs(ell(u,(0,-.01,0),(.115,.095,.115)))-.007,-(u[:,1]+.02+.02*noise3(u*30)),.005)-.004*np.clip(worley(u*36)[0],0,1))(p-c.h('uparm_'+x)-[m*.02,.0,0])) for x,m in (('l',1),('r',-1))])
    sc=lambda p,n,k:(mix(c_scales(p,n,'#6a7a34','#1e240e',.018,5),'#c0a050',step(.2,.45,nz(p,8))*.5),.5); c.part('pads',pad,c.h('uparm_r')-.17,c.h('uparm_l')+.17,.009,420,sc,bones=['uparm_l','uparm_r'],flesh=False)
    c.mesh('skirt',skirt(c,.185,.140,.235,.20,hz[1]+.055,.32,18,5,3,.35,.03),lambda p,n,k:(mix(sc(p,n,k)[0],'#b8502a',step(.5,.8,np.sin(np.arctan2(p[:,0],p[:,2])*10))*.7),.35),bones=['hips','thigh_l','thigh_r'],p=2.5); B=ring((0,hz[1]+.05,hz[2]),(0,1,0),.146,.014,16,5,0,1.3); c.mesh('belt',B,leather(3,bl=0),bones=['hips']); K=skull_raw(120,0.,False,1).scale(.42).move(0,hz[1]+.045,hz[2]+.160); c.mesh('buckle',K,bo,rigid='hips')
    for s in 'lr':
        o,ax,f=bgrip(c,s); X=np.cross(ax,f); q=lambda a,b:o+ax*a+f*b; Q=[q(*v) for v in spline([(.09,.0),(.14,.05),(.235,.085),(.325,.055),(.375,-.03),(.36,-.125)],12)]; m=Mesh(); W=np.interp(np.linspace(0,1,12),[0,.15,.5,.85,1],[.011,.018,.024,.015,.001]); P_=A(Q); T=np.gradient(P_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.cross(T,X); V=[];F=[]
        for i in range(12): t=.0065*min(1,W[i]/.012); V+=[P_[i]+S[i]*W[i],P_[i]+X*t,P_[i]-S[i]*W[i],P_[i]-X*t]
        for i in range(11):
            for j in range(4): a,b=i*4+j,i*4+(j+1)%4; F+=[[a,b,b+4],[a,b+4,a+4]]
        m.add('x',V,F,np.zeros((48,2))); v=A(V); e=np.cross(v[4]-v[0],v[1]-v[0]); m=m if e@(v[0]+v[1]-2*P_[0])<0 else m.flip(); c.mesh('sickle_'+s,m,lambda p,n,k:(mix(br(p,n,k)[0],'#4a0c08',step(.1,.4,nz(p,10,2))*.6),.6),rigid='hand_'+s); c.mesh('haft_'+s,tube('x',[q(-.09,0),q(-.02,0),q(.10,0)],[.017,.0145,.0155],7)+ring(q(.09,0),ax,.018,.006,8,4),lambda p,n,k:(c_wood(p,n,'#6a4426','#20120a',ax),.3),rigid='hand_'+s)
    st=dict(pose={'hips@':(0,-.10,0),'head':(-10,0,0)},arm=(26,34,62),sway=7,breath=0,twitch=.3,stride=.48,step=.72,waddle=12,swing=16,lift=.09,bob=.03,lean=8,runlean=18,runstep=.44,look=2)
    skel_clips(c,st,dict(arm_l=(30,-18,124),arm_r=(30,-18,124),pose={'head':(20,0,0)}),1.2); rake(c,st,'l',.85,.34,'atk1',.34,130,44,.05,12)
    def spin(P,t,u):
        stand(P,st); w=ease(t/.3)*(1-ease((t-1.15)/.35)); a=720*lin((t-.38)/.75) if t>.38 else -40*ease(t/.38); a=a-40*(1-ease((t-.38)/.2)) if t>.38 else a; P.move('hips',0,(-.06+.05*math.sin(math.pi*lin((t-.38)/.75)))*w,.30*ease((t-.4)/.6)*(1-ease((t-1.2)/.4))); P.R['hips']=ry(math.radians(a if t<1.13 else 0))@P.R.get('hips',I3)
        for s,m in (('l',1),('r',-1)): P.rot('uparm_'+s,10*w,0,m*52*w); P.rot('forearm_'+s,48*w)
        if t<.36 or t>1.14: P.foot('leg_l',0,0,0); P.foot('leg_r')
        else: P.rot('thigh_l',-26,0,4); P.rot('shin_l',38); P.rot('thigh_r',-14,0,-4); P.rot('shin_r',34)
    clip(c,'atk2',1.6,spin,events={'hit':.62,'hit2':.95})
    def whet(P,t,u): k=ease(t/.3)*(1-ease((t-1.9)/.3)); s=wave(t*2.4)*k; stand(P,st); P.rot('uparm_l',(-14+8*s)*k,-24*k,-16*k); P.rot('uparm_r',(-14-8*s)*k,24*k,16*k); P.rot('forearm_l',-16*s); P.rot('forearm_r',16*s); P.rot('head',-8*k,0,16*s); P.rot('jaw',14*k*max(0,s)); P.move('hips',0,-.03*abs(s),0); P.foot('leg_l',.04*k); P.foot('leg_r',-.04*k)
    clip(c,'sig_whet',2.2,whet,events={'voice':.4}); return c
# ============================================================ Jorg
def sword(P,G,d,s=1.08):
    """right hand carries the weapon so that its handle is at G and the blade points along d, exactly"""
    c=P.c; a1=unit(d); S=P.world('uparm_r')[1]; f1=G-S+A([0,-.02,.06]); f1=unit(f1-a1*(f1@a1)); f0=unit(c.t('hand_r')-c.h('hand_r')); n0=A((.8,-.35,.45)); n0=unit(n0-f0*(n0@f0)); a0=unit(np.cross(f0,n0)); Rw=np.stack([f1,a1,np.cross(f1,a1)],1)@np.stack([f0,a0,np.cross(f0,a0)],1).T
    P.ik('arm_r',G-f1*.094*s-(Rw@n0)*.026*s,pole=(-1,-.55,-.35),keep=False); P.R['hand_r']=P.world('forearm_r')[0].T@Rw
def swordplay(P,t,K,gp,ax):
    """K=[(time,(x,y,z) from the shoulder | None = where the arm is anyway, blade direction,easing)]"""
    S=P.world('uparm_r')[1]; g0,d0=P.point('hand_r',gp),P.world('hand_r')[0]@ax; i=0
    while i<len(K)-2 and t>K[i+1][0]: i+=1
    a,b=K[i],K[i+1]; f={'snap':snap,'ease':ease,'lin':lin}[b[3] if len(b)>3 else 'ease']((t-a[0])/(b[0]-a[0])); g=lambda q:(g0,d0) if q[1] is None else (S+A(q[1],float),unit(q[2]))
    if a[1] is None and b[1] is None: return
    (ga,da),(gb,db)=g(a),g(b); m=math.acos(max(-1,min(1,da@db))); d=da if m<1e-3 else (da*math.sin((1-f)*m)+db*math.sin(f*m))/math.sin(m) if m<3.1 else unit(lerp(da,db,f)+A([0,.2,0])); sword(P,lerp(ga,gb,f)+A([0,0,.04])*math.sin(math.pi*f),d)
def stag(x,y):
    """distance to the badge of the White League: a stag's head, ivy in the antlers"""
    q=np.stack([np.abs(x),y,x*0],1); d=chain(q,[(0,-.052,0),(0,-.030,0),(0,.0,0)],[.011,.015,.021]); d=np.minimum(d,cap(q,A([.018,.006,0]),A([.046,.016,0]),.007,.003)); d=np.minimum(d,chain(q,[(.010,.018,0),(.030,.045,0),(.052,.070,0),(.050,.110,0)],[.0055,.005,.0045,.002]))
    for a,b in (((.030,.045,0),(.022,.082,0)),((.047,.064,0),(.076,.078,0)),((.052,.088,0),(.074,.112,0)),((.051,.082,0),(.036,.112,0))): d=np.minimum(d,cap(q,A(a),A(b),.0042,.0015))
    for a in ((.036,.058),(.060,.070),(.044,.098),(.066,.096)): d=np.minimum(d,np.hypot(q[:,0]-a[0],q[:,1]-a[1])-.0068)
    return d
def jorg():
    """once the best sword of the White League. Somebody emptied his head; what moved in kept the manners"""
    c=Creature('jorg','Jorg the Defiler','undead','a32',13,gore='bone',mass=90,weapon='azure serpent sword',note='Champion of the White League who sold his oath for a gold and ruby snake. His skull was broken open and emptied; the snake is still alive.'); c.blood=False
    c.biped(H=2.04,head=.235,sh=.200,hip=.104,neck=.105,torso=.585,arm=(.36,.315,.20),ankle=.072,hunch=5,neckf=6,armdown=62,elbow=16,stance=4,toeout=14,r=1.05); r=np.random.default_rng(12); hy,hz=c.h('hips')[1:]; ch=c.h('chest')
    def bn(p,n,k): q=c_bone(p,n,7,'#c4bfa6','#4c4634'); q=mix(q,'#4a5a6c',step(.05,.45,nz(p,7,3))*.65); q=mix(q,'#3a2018',step(.2,.45,nz(p,16,5))*.6); return mix(q,'#2a2620',step(.7,.3,k.ao)*.6),.35
    ss=1.10; at=bones(c,bn,12,ss,rw=1.06,rd=1.08,thick=1.14,skull=False,spark=None,curl=(.42,.95),gape=.05,bump=lambda p:.0012*nz(p,60),gone={(2,1),(3,1)},snapped={(4,1):.42,(5,1):.5},tj=9,sq=(1,1.04,1)); so=at((0,0,0)); sq=A([1,1.04,1])*ss
    def hole(u): return u@unit(A([.50,1.,-.10]))-.066-.020*noise3(u*34)-.012*np.sin(np.arctan2(u[:,0],u[:,2])*5)
    def sk(p):
        def f(p): u=(p-so)/sq; d=skull_sdf(u,0.,jaw=False,teeth=False,brow=1.35,seed=2); d=smax(d,-ell(u,(0,.036,-.020),(.0625,.074,.079)),.003); d=smax(d,hole(u),.002); q=u; cr=np.minimum(chain(q,[(.030,.075,.066),(.022,.052,.082),(.034,.036,.080),(.026,.018,.085)],[.0032,.0026,.0024,.0015]),chain(q,[(-.030,.085,.055),(-.046,.060,.060),(-.040,.040,.072)],[.0026,.0022,.0012])); return smax(d,-cr,.0015)*ss
        return local(p,so,.24,f)
    def skp(p,n,k): u=(p-so)/sq; q,g=bn(p,n,k); ins=(ell(u,(0,.036,-.020),(.0655,.077,.082))<0); rim=step(.010,.0,np.abs(hole(u)))*~ins; q=mix(q,'#e2dcc4',rim*.7); q=mix(q,'#5a1a12',step(.10,.40,nz(p,14,8)+.4*(hole(u)>-.03))*.5*~ins); e=np.linalg.norm((sym(u)-[.0305,.0,.066])/[.020,.018,.03],axis=1); so_=(e<1.05)&~ins; q=np.where(so_[:,None],mix('#0a1626','#123a6a',.5+nz(p,40)),q); q=np.where(ins[:,None],mix('#0b1a30','#2a6ab8',step(-.2,.5,nz(p,22)+1.2*(u[:,2]-.01)*8)),q); em=np.where(ins,.30+.35*step(.0,.05,u[:,2]),0)+np.where(so_,.18,0); return q,g,em
    c.part('skull',sk,at((-.10,-.095,-.13)),at((.10,.14,.12)),.0050,950,skp,rigid='head',flesh=False,dens=1.7,focus=[(at((0,-.01,.07)),.06,4)]); c.mesh('teeth',_teeth('x',0.,False,4).map(lambda v:v*sq+so),lambda p,n,k:(mix('#c9bd94','#5a4428',.4+nz(p,60)),.5),rigid='head',shade=.6)
    fl=lambda p,n,k:(mix('#1a6cff','#d8f2ff',step(.016,.004,np.linalg.norm(np.abs(p-so)*[1,1,1]-A([.0305*ss,0,.056*ss]),axis=1))),.9,np.ones(len(p)))
    for s,m in (('l',1),('r',-1)):
        e=at((m*.0305,.0,.056)); c.mesh('fire_'+s,sphere('x',.0125,8,6).move(*(e-[0,.0125,0]))+tube('x',[e+[0,.004,0],e+[m*.004,.020,.010],e+[m*.012,.040,.006],e+[m*.010,.062,-.006]],[.0085,.0065,.0035,.0006],4),fl,rigid='eye_'+s,shade=0)
    hair(c,at,.40,15,-128,128,.010,5,col_=P_hair('#cfd2cc','#7d828a'),low=True)
    # mail: falls to nothing. Tabard of the League. Cloak.
    prof=lambda y:(np.interp(y,[.62,.80,hy-.02,hy+.14,ch[1]+.05,ch[1]+.16,ch[1]+.235,ch[1]+.27],[.265,.235,.185,.158,.180,.196,.150,.085]),np.interp(y,[.62,.80,hy-.02,hy+.14,ch[1]+.05,ch[1]+.16,ch[1]+.235,ch[1]+.27],[.225,.195,.145,.128,.150,.140,.100,.072]))
    zc=lambda y:np.interp(y,[hy,ch[1],ch[1]+.27],[hz,ch[2]+.008,c.t('chest')[2]+.004]); y0,y1=.64,ch[1]+.265
    def mf(u,v): th=u*2*np.pi; y=y0+(y1-y0)*v; a,b=prof(y); w=1+.05*np.sin(th*8)*(1-v)**1.5; return np.stack([a*w*np.sin(th),y,zc(y)+b*w*np.cos(th)],1)
    def mk(u,v,q): h=noise3(q*8.5+5)+.5*noise3(q*21); return (v>.05+.34*(noise3(np.stack([np.sin(u*6.28)*2.6,np.cos(u*6.28)*2.6,u*0+9],1))+.35))&(h>-.62+.18*(1-v))&~((np.linalg.norm((q-c.C_(.115,-.01,.09))/[1,1.25,1.6],axis=1)<.085+.03*noise3(q*40)))
    link=lambda p:np.sin(p[:,1]*520+np.pi*np.round(np.arctan2(p[:,0],p[:,2]-hz)*30))*np.sin(np.arctan2(p[:,0],p[:,2]-hz)*94)
    ml=lambda p,n,k:(mix(mix(c_metal(p,n,'#6e7478','#7a3a18',.50,4),'#2a1610',step(.95,.62,p[:,1])*.5)*(1+.42*link(p))[:,None],'#16120f',step(.05,-.6,link(p))*.4),.5); MB=['hips','spine','chest','thigh_l','thigh_r']; c.mesh('mail',shell('x',mf,30,16,mk,.006),ml,bones=MB,p=3,bump=lambda p:.0018*link(p))
    for s,b in (('l',.62),('r',.80)): c.mesh('msleeve_'+s,tube_on(c,'uparm_'+s,-.06,b,.078,.062,10,4,3,.5),ml,bones=['chest','uparm_'+s],p=5)
    ey=ch[1]+.055
    def tf(u,v): th=(u-.5)*1.9; y=.50+(ch[1]+.215-.50)*v; a,b=prof(np.maximum(y,.64)); w=1.075+.04*np.sin(th*7)*(1-v); return np.stack([a*w*np.sin(th),y,zc(y)+b*w*np.cos(th)+.010],1)
    def tp(p,n,k): d=stag(p[:,0]*.80,(p[:,1]-ey)*.80); q=mix(c_cloth(p,n,'#c6c5b6','#7c7a6c',2,1.),'#5a6e86',step(.135,.150,np.abs(p[:,0]))*.7); q=mix(q,'#33506a',step(.0025,-.0015,d)*step(-.55,-.1,nz(p,24,4))*.80); q=mix(q,'#3a1c12',step(.05,.35,nz(p,6,3)+.35*step(.95,.55,p[:,1]))*.75); return mix(q,'#241512',np.clip(step(.12,.0,np.hypot(p[:,0]+.06,p[:,1]-ey+.17)+.05*nz(p,20)),0,1)*.7),.15
    c.mesh('tabard',shell('x',tf,15,16,lambda u,v,q:(v>.10+.30*(noise3(np.stack([u*9,u*0,u*0+2],1))+.3))&(noise3(q*12+8)>-.50)&~((np.linalg.norm((q-c.C_(.125,-.02,.10))/[1,1.2,1.6],axis=1)<.070)),.005),tp,bones=MB,p=3,dens=1.3)
    for i,x in enumerate((-.20,0,.20)): c.bone(f'cloak{i}','chest',A([x,ch[1]-.02,ch[2]-.20]),A([x*1.7,.22,ch[2]-.36]),.13,spring=(.20,.30,.7),skin=False)
    def cf(u,v): t=np.pi+(u-.5)*(2.5+.5*(1-v)); q=1-v; y=c.t('chest')[1]+.035-(c.t('chest')[1]-.02)*q; a=np.interp(q,[0,.06,.18,.5,1],[.105,.215,.265,.30,.43]); b=np.interp(q,[0,.06,.18,.5,1],[.085,.130,.180,.235,.36]); w=1+.10*np.sin(u*25)*q; return np.stack([a*w*np.sin(t),y,ch[2]-.005+b*w*np.cos(t)],1)
    c.mesh('cloak',shell('x',cf,20,13,lambda u,v,q:(v>.05+.33*(noise3(np.stack([u*14,u*0,u*0+5],1))+.35))&(noise3(q*[13,7,13]+1)>-.52-.3*(v>.75)),.006),lambda p,n,k:(mix(mix(c_cloth(p,n,'#3d5876','#141e2c',6),'#a8a48e',step(.02,.012,np.abs(np.mod(p[:,1],.5)-.09))*0),'#4a3a28',step(.5,.05,p[:,1]+.25*nz(p,7))*.75),.2),bones=['chest','cloak0','cloak1','cloak2'],p=3)
    # plate that is left: two pauldrons (one is torn), gauntlet, greaves, a broken circlet
    pm=lambda p,n,k:(mix(c_metal(p,n,'#8a9298','#6e3216',.42,9),'#c9a24a',step(.35,.6,np.sin(p[:,1]*150+np.abs(p[:,0])*40))*step(-.1,.2,nz(p,14))*.55),.6)
    def paul(s,m,N,cut_):
        S=c.h('uparm_'+s)+A([m*.0,.012,0])
        def f(p):
            u=(p-S)*[m,1,1]; d=9.
            for i in range(N): q=u-A([.008+.034*i,.012-.050*i,0]); d=np.minimum(d,np.maximum(np.abs(ell(q,(0,0,0),(.108-.008*i,.100,.112-.007*i)))-.0052,-(q[:,1]+.012+.10*np.clip(q[:,0]*-1,0,1))))
            d=np.minimum(d,np.maximum(np.abs(u[:,0]+.050)-.006,np.maximum(np.abs(np.hypot(u[:,1]-.03,u[:,2])-.105)-.030,-(u[:,1]-.045)))) if N>2 else d
            return smax(d,-sd_sphere(u,(.10,.08,.05),.065)+.02*noise3(u*40),.003) if cut_ else d
        c.part('paul_'+s,lambda p:local(p,S,.24,f),S-.20,S+.22,.0075,480,pm,bones=['uparm_'+s,'chest'],p=4,flesh=False)
    paul('l',1,3,False); paul('r',-1,2,True); c.mesh('vambrace',tube_on(c,'forearm_r',.18,.96,.056,.047,9,4,1,.0,.007),pm,rigid='forearm_r'); c.mesh('cuff',tube_on(c,'forearm_l',.70,1.02,.048,.058,9,2,1,.3,.006),pm,rigid='forearm_l')
    for s,f0,tr in (('l',.02,.0),('r',.20,.5)): c.mesh('greave_'+s,tube_on(c,'shin_'+s,f0,.95,.070,.050,9,5,2,tr,.007),pm,rigid='shin_'+s)
    Q=[at((.0835*math.sin(a),.036,-.014+.100*math.cos(a))) for a in np.linspace(-2.75,.62,15)]; c.mesh('circlet',tube('x',Q,[.0065]*14+[.003],4,flat=1.6)+plate(at((-.004,.036,.0905)),(1,0,0),(0,1,.15),[(-.011,0),(0,-.013),(.011,0),(.008,.026),(0,.036),(-.008,.026)],.007),lambda p,n,k:(mix('#d9e0e6','#5a6066',.35+.9*nz(p,40)),.85),rigid='head')
    # belt and empty scabbard
    c.mesh('belt',ring((0,hy+.06,hz),(0.10,1,.0),.150,.013,18,4,0,1.22)+sphere('x',.026,8,5).scale(1,1,.5).move(-.02,hy+.036,hz+.158),leather(3,'#5a3a22','#1a0e08',0),bones=['hips','spine'],p=5); a=A([.215,hy+.06,hz+.02]); d=unit(A([.16,-1,-.42])); c.bone('scabbard','hips',a,a+d*.75,.03,spring=(.35,.3,.6),skin=False); c.mesh('scabbard',tube('x',[a,a+d*.05,a+d*.55,a+d*.72,a+d*.75],[.026,.024,.019,.013,.004],7,flat=.5),lambda p,n,k:(mix(leather(5,'#24364a','#0c121a',0)(p,n,k)[0],'#b8903a',step(.06,.045,np.abs((p-a)@d-.03))+step(.64,.66,(p-a)@d)),.5),rigid='scabbard')
    # the azure sword
    o,ax,f=bgrip(c); N=np.cross(ax,f); b0=o+ax*.085; L=1.02; xy=lambda p:((p-b0)@ax,(p-b0)@f)
    def bl(p,n,k): x,y=xy(p); s=.0125*np.sin(x*30)*np.clip(1-x/L,.15,1)*(x>.05); e=np.abs(y-s); on=(x>.03)&(x<.90); g=step(.0050,.0028,e)*on; hd_=np.hypot(x-.90,y*1.3)<.012; g=np.maximum(g,hd_); q=mix(mix('#8fb8dc','#dff0fb',step(.012,.022,np.abs(y))+.5*nz(p*[1,1,1],24)),'#4c86bd',step(.009,.004,np.abs(y))*.45); return mix(q,'#1448a8',g),np.full(len(p),.95),.10+.75*g
    c.mesh('azure',blade(b0,ax,f,[(0,.026,.026),(.06,.029,.029),(.30,.027,.027),(.62,.0245,.0245),(.86,.020,.020),(.95,.014,.014),(L,0,0)],.0062),bl,rigid='hand_r',dens=2.6,shade=.5); G=Mesh()
    for m in (1,-1): V=[b0-ax*.004,b0+f*m*.05-ax*.004,b0+f*m*.095+ax*.010,b0+f*m*.125+ax*.040,b0+f*m*.108+ax*.066]; G+=tube('x',spline(V,9),[.013,.0115,.0105,.0095,.009,.0095,.012,.0105,.004],6)
    G+=sphere('x',.021,8,6).move(*(o-ax*.135-[0,.021,0]))+tube('x',[o+ax*.074,o+ax*.092],[.018,.021],8); c.mesh('hilt',G,lambda p,n,k:(mix(c_scales(p,n,'#9fb8c8','#2c4458',.011,2),'#ffffff',.0),.8),rigid='hand_r'); c.mesh('grip',tube('x',[o-ax*.118,o-ax*.02,o+ax*.075],[.0125,.0145,.0135],7),lambda p,n,k:(mix('#1c2c48','#b8c4cc',step(.75,.95,np.sin((p-o)@ax*300))),.4),rigid='hand_r')
    # the living necklace: once and a half around his neck, the head up at his jaw
    nb=c.t('chest')+A([0,-.012,.006]); W=[]
    for i in range(19): t=-.9-i*.52; R_=1+.03*math.sin(i*1.7); W.append(nb+A([.118*R_*math.sin(t),-.030+.0042*i-.050*max(0,math.cos(t)),.108*R_*math.cos(t)]))
    W=[W[0]+A([.012,-.26,.030]),W[0]+A([-.018,-.17,.042]),W[0]+A([.016,-.085,.030])]+W; e=W[-1]; W+=[e+A(v) for v in ((-.040,.010,.060),(-.070,.055,.098),(-.052,.120,.108),(-.018,.165,.118),(.012,.170,.150))]; Q=spline(W,54); n=len(Q); ids=[int(n*x) for x in (.80,.87,.935,.999)]; par='chest'
    for i in range(3): c.bone(f'snake{i}',par,Q[ids[i]],Q[min(n-1,ids[i+1])],.022,skin=False); par=f'snake{i}'
    c.B('chest'); rad=np.interp(np.linspace(0,1,n),[0,.06,.2,.5,.8,.93,.955,.985,1],[.002,.007,.0115,.0145,.0135,.0115,.0175,.0155,.006]); hd_=Q[-3]; D=unit(Q[-1]-Q[-4]); X=unit(np.cross([0,1,0],D)); Y=np.cross(D,X)
    c.mesh('snake',tube('x',Q,rad,6,cap=True),lambda p,n,k:(mix(c_scales(p,n,'#e6b23a','#6a3c0c',.0095,1,alt='#f4d67c'),'#a01024',step(.45,.7,np.sin(np.arctan2(p[:,0]-nb[0],p[:,2]-nb[2])*9+p[:,1]*60))*.55),.9),bones=['chest','snake0','snake1','snake2'],p=5,dens=1.6)
    J=Mesh(); [J.__iadd__(sphere('x',.0062,6,4).move(*(hd_+X*m*.0125+Y*.008+D*.004-[0,.0062,0]))) for m in (1,-1)]; c.mesh('snake_eyes',J,lambda p,n,k:(np.tile(col('#ff1830'),(len(p),1)),.95,np.full(len(p),.7)),rigid='snake2',shade=0); T_=tube('x',[Q[-1],Q[-1]+D*.022,Q[-1]+D*.040+X*.008],[.0022,.0018,.0005],3)+tube('x',[Q[-1]+D*.022,Q[-1]+D*.040-X*.008],[.0016,.0005],3); c.mesh('snake_tongue',T_,lambda p,n,k:(np.tile(col('#7a0c1c'),(len(p),1)),.6),rigid='snake2'); c.cut('snake','snake0',.5)
    # ---- how he moves: upright, slow, exact
    st=dict(pose={'head':(4,0,0),'spine':(-2,10,0),'hips@':(0,-.02,0)},arm_l=(-6,14,26),arm_r=(12,14,34),hand_r=(58,0,0),sway=1.4,breath=.5,twitch=0,stride=.74,step=1.55,waddle=1.5,swing=6,bob=.012,lift=.055,lean=1,look=1.2,runstep=.80,runlean=9)
    biped_clips(c,**st); gp=o
    def play(name,T,body,K,ev,left=None): clip(c,name,T,lambda P,t,u:(stand(P,st),seq(P,t,body),swordplay(P,t,K,gp,ax)),events=ev)
    play('atk1',1.75,[(0,F0),(.60,{'hips@':(-.03,.0,-.06),'spine':(-6,-26,-4),'head':(4,26,0),'uparm_l':(-26,0,26),'leg_l>':(0,.02,.06,-6),'leg_r>':(0,0,-.10)}),(.78,{'hips@':(.02,-.08,.20),'spine':(14,18,2),'head':(-8,-14,0),'uparm_l':(28,0,30),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,22)},'snap'),(.92,{'hips@':(.03,-.09,.21),'spine':(16,32,4),'head':(-10,-26,0),'uparm_l':(34,0,34),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,24)}),(1.18,{'hips@':(.03,-.09,.20),'spine':(14,32,4),'head':(-8,-26,0),'uparm_l':(34,0,34),'leg_l>':(0,0,.44),'leg_r>':(0,0,-.10,24)}),(1.75,F0)],[(0,None,None),(.60,(-.06,.24,.02),(-.10,1,-.55)),(.76,(.20,-.02,.52),(.30,.35,.90),'snap'),(.92,(.42,-.36,.30),(.80,-.50,.42),'ease'),(1.18,(.42,-.36,.30),(.80,-.50,.42)),(1.75,None,None)],{'hit':.74})
    play('atk2',1.6,[(0,F0),(.55,{'hips@':(0,-.05,-.12),'spine':(2,-38,0),'head':(0,36,0),'uparm_l':(-62,0,-6),'forearm_l':(-10,0,0),'leg_l>':(0,.0,.04),'leg_r>':(0,0,-.12)}),(.70,{'hips@':(0,-.15,.36),'spine':(16,26,0),'head':(-12,-24,0),'uparm_l':(56,0,20),'leg_l>':(0,0,.62),'leg_r>':(0,0,-.12,30)},'snap'),(.98,{'hips@':(0,-.15,.36),'spine':(17,28,0),'head':(-12,-26,0),'uparm_l':(56,0,20),'leg_l>':(0,0,.62),'leg_r>':(0,0,-.12,30)}),(1.6,F0)],[(0,None,None),(.55,(-.04,-.12,-.02),(.06,.03,1)),(.70,(.22,-.03,.60),(.02,.0,1),'snap'),(.98,(.22,-.03,.60),(.02,.0,1)),(1.6,None,None)],{'hit':.67})
    play('sig_salute',3.4,[(0,F0),(.75,dict(F0,**{'spine':(-2,-10,0),'uparm_l':(24,0,-4),'forearm_l':(-40,0,0)})),(1.25,dict(F0,**{'spine':(10,-10,0),'head':(16,0,0),'uparm_l':(24,0,-4),'forearm_l':(-40,0,0)})),(1.75,dict(F0,**{'spine':(-4,-10,0),'head':(-8,0,0),'uparm_l':(24,0,-4),'forearm_l':(-40,0,0)})),(2.05,dict(F0,**{'spine':(-2,-24,0),'head':(-6,14,0),'uparm_l':(24,0,-4),'forearm_l':(-40,0,0)}),'snap'),(2.7,dict(F0,**{'spine':(-2,-24,0),'head':(-6,14,0)})),(3.4,F0)],[(0,None,None),(.75,(.19,-.03,.28),(0,1,.0)),(1.75,(.19,-.02,.28),(0,1,.0)),(2.05,(-.24,-.34,.30),(-.62,-.62,.48),'snap'),(2.7,(-.24,-.34,.30),(-.62,-.62,.48)),(3.4,None,None)],{'voice':1.7})
    play('block',.4,[(0,F0),(.25,dict(F0,**{'hips@':(0,-.05,-.03),'spine':(0,-12,0),'head':(0,10,0)})),(.4,dict(F0,**{'hips@':(0,-.05,-.03),'spine':(0,-12,0),'head':(0,10,0)}))],[(0,None,None),(.25,(.02,.02,.36),(.80,.60,.10)),(.4,(.02,.02,.36),(.80,.60,.10))],{})
    clip(c,'sig_whisper',3.,lambda P,t,u:(lambda k:(stand(P,st),P.rot('head',(10+4*wave(t*1.3))*k,-12*k,-16*k),P.rot('jaw',9*max(0,wave(t*2.4))*k),P.rot('uparm_l',-52*k,0,-20*k),P.rot('forearm_l',-92*k),P.rot('spine',0,-8*k,0),P.foot('leg_l'),P.foot('leg_r')))(ease(t/.6)*(1-ease((t-2.4)/.6))),events={'voice':.9})
    for q in c.clips:                                                        # the snake never rests
        w=max(1,round(q['dur']/1.8)) if q['loop'] else q['dur']/1.8; z=1.5 if q['name'] in('sig_whisper','stagger','atk1','atk2') else 1.
        for i,P in enumerate(q['fr']): a=w*i/(q['n']-1); P.rot('snake0',5*z*wave(a),14*z*wave(a,.2),8*z*wave(a,.5)); P.rot('snake1',7*z*wave(a,.25),18*z*wave(a,.45),0); P.rot('snake2',9*z*wave(a*2),22*z*wave(a,.7),6*wave(a,.3))
    return c
ALL=[skel_pillar,skel_sand_a,skel_sand_b,skel_dust_a,skel_dust_b,skel_shrine_a,skel_shrine_b,jorg]
