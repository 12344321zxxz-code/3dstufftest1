"""The old war, still going on for those who fell in it: the demented hunter, his two hounds, and the figment of the White League's warrior."""
from creatures.anim import *
from creatures.ogre import c_frame,vein,ring,links,acts,hold,stick,lay,locks,sick,FUR,IRON,keep_feet
GHOST=lambda a=.62,col_=(.66,.82,1.):{'kind':'ghost','color':list(col_),'a':a}
def garb(ph,size,c1,k1=.6,dark='#17130e',hem=None,blood=0.,seed=0,worn='#a89a7a',g=.07,stitch=None):
    """cloth or leather from a photo: three tones, grime in the folds, pale worn edges, a dirty hem below y=hem"""
    def f(p,n,k):
        r=tint(photo(p,n,ph,size),c1,k1)*(1+.35*nz(p,6,seed))[:,None]; r=mix(r,dark,np.clip(step(-.05,.5,nz(p*[1,.5,1],7,seed+1)-.6*k.cav)*.7,0,1)); r=mix(r,worn,np.clip(k.cav-.12,0,.5)*.7)
        if hem is not None: r=mix(r,'#2a2216',step(hem+.20,hem,p[:,1]+.05*nz(p,14,seed))*.75)
        if blood: r=mix(r,'#4e100e',step(.28-blood*.3,.42-blood*.3,nz(p*[1,.55,1],6,seed+9))*.85)
        return r,g
    return f
def place(P,b,pos,R): q=P.c.B(b)['p']; Rp,Pp=P.world(q); P.T[b]=Rp.T@(A(pos,float)-Pp)-P.base[b]; P.R[b]=Rp.T@R
def orth(R): U_,_,V=np.linalg.svd(R); return U_@V
def carry(P,b,sd,go,oax,of,k,slide=0.):
    """bone b leaves its place on the body and goes into the fist (k 0..1). go,oax,of = grip point, axis and forward of the thing at rest"""
    if k<=0: return
    c=P.c; o,ax,f=c.grip(sd); Rw,pw=P.world('hand_'+sd); R1=Rw@c_frame(ax,f)@c_frame(oax,of).T; p1=pw+Rw@(o-c.h('hand_'+sd))+R1@(c.h(b)-A(go)); R0,p0=P.world(b); R=orth(R0*(1-k)+R1*k+1e-6*np.eye(3)); place(P,b,p0*(1-k)+p1*k,R)
def leaves(pts,nr,s,g):
    M=Mesh()
    for p,n in zip(pts,nr):
        n=unit(A(n)+g.normal(0,.3,3)); d=unit(np.cross(n,g.normal(size=3))); w=np.cross(n,d); L=s*(.7+.6*g.random()); V=A([p,p+d*L*.35+w*L*.45,p+d*L*.55+w*L*.2,p+d*L+n*L*.15,p+d*L*.55-w*L*.2,p+d*L*.35-w*L*.45,p+d*L*.5+n*L*.10]); F=[[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6]]; M.add('x',V+n*.001,F,np.zeros((7,2))); M.add('x',V-n*.001,[t[::-1] for t in F],np.zeros((7,2)))
    return M
IVY=lambda p,n,k:(mix(mix('#38522c','#6d8450',.5+nz(p,40)),'#1c2414',step(.0,.4,nz(p,18,3))*.7),.10)
ANT=lambda p,n,k:(mix(tint(photo(p,n,'bone_old',.12),'#8a7656',.5),'#2c2016',np.clip(step(-.1,.4,nz(p*[1,1,1],24))*.6-k.cav,0,1)),.10)
def antlers(c,base,s=1.,seed=2,rigid='head',broken=False):
    M=Mesh(); L=Mesh(); g=np.random.default_rng(seed)
    for m,o in zip((1,-1),base):
        B=spline([o+A(v)*[m*s,s,s] for v in ([-.02,-.05,.01],[.0,.0,.0],[.07,.09,-.05],[.17,.20,-.08],[.215,.34,-.03],[.19,.46,.05])],22); cut=15 if (broken and m<0) else 22; B=B[:cut]; u=np.linspace(0,1,22)[:cut]; M+=tube('x',B,(.0205-.0165*u**1.3)*s*(1+.10*np.where(np.arange(cut)%2,1,-1)),8)
        for i,v,l in ((5,(.02,.35,.95),.15),(9,(-.15,.9,.55),.13),(13,(.9,.65,.1),.15),(16,(.75,.8,-.35),.12),(18,(-.6,.9,.2),.10)):
            if i<cut: q=B[i]; d=unit(A(v)*[m,1,1]); M+=tube('x',[q-d*.004,q+d*l*.35*s,q+d*l*.75*s+[0,.02*s,0],q+d*l*s+[0,.045*s,0]],[.0125*s,.010*s,.0065*s,.0015],6)
        w=spline([B[min(cut-1,int(i))]+A([math.cos(i*1.5),.2*math.sin(i*2),math.sin(i*1.5)])*.021*s for i in np.linspace(1,cut-2,16)],40); L+=tube('x',w,.0036*s,4); j=g.choice(40,20); L+=leaves(w[j],[unit(w[i]-B[min(cut-1,int(i/40*cut))]+g.normal(0,.02,3)) for i in j],.046*s,g)
    c.mesh('antlers',M,ANT,rigid=rigid,dens=1.1,crease=180); c.mesh('ivy',L,IVY,rigid=rigid,dens=.9)
def stag2d(u,v):
    """emblem: a stag's head with ivy woven into the antlers; u,v in -1..1 -> (stag, ivy) signed distances"""
    q=np.stack([np.abs(u),v,u*0],1); d=np.minimum(chain(q,[(0,-.62,0),(0,-.30,0),(0,.02,0)],[.10,.13,.17],.05),chain(q,[(.10,.05,0),(.26,.12,0),(.36,.06,0)],[.05,.06,.01],.03)); a=[(.07,.14,0),(.22,.34,0),(.46,.46,0),(.58,.72,0),(.50,.88,0)]; an=chain(q,a,[.045,.04,.036,.028,.012],.01)
    for x,y in (((.22,.34,0),(.14,.62,0)),((.36,.42,0),(.34,.74,0)),((.50,.55,0),(.74,.56,0))): an=np.minimum(an,cap(q,x,y,.032,.010))
    iv=np.min([np.abs((q[:,0]-x)*c_+(q[:,1]-y)*s_)*1.+np.abs(-(q[:,0]-x)*s_+(q[:,1]-y)*c_)*1.7-.075 for x,y,c_,s_ in ((.16,.24,.7,.7),(.30,.44,.9,-.4),(.44,.50,.3,.9),(.56,.66,.8,.5),(.60,.84,.2,-1),(.20,.52,1,.2),(.36,.64,.5,-.8),(.70,.52,.6,.8))],0); return np.minimum(d,an),iv
WOOD=lambda c1,ax=(0,1,0):(lambda p,n,k:(mix(tint(photo(p,n,'bark_pale',.18),c1,.7),'#1a120a',np.clip(step(0,.5,nz(p,14))*.5-k.cav,0,.8)),.10))
def bow(c,L=.74):
    """bow in the left fist, string on its own bone"""
    o,ax,f=c.grip('l'); ax=ax if ax[2]>0 else -ax; y=np.linspace(-1,1,33); P=A([o+ax*q*L-f*(.215*abs(q)**2.0-.05*max(0,abs(q)-.86)*7) for q in y]); c.mesh('bow',tube('x',P,.0165-.0100*np.abs(y)**1.4,7),WOOD('#5a4026'),rigid='hand_l',dens=1.2,crease=180); c.mesh('bowgrip',tube('x',[o-ax*.065,o-ax*.06,o+ax*.06,o+ax*.065],[.016,.0205,.0205,.016],9),garb('leather_old',.12,'#3a2618'),rigid='hand_l'); a,b=P[1],P[-2]; m=(a+b)/2; c.bone('string','hand_l',m,m-f*.03,.01,skin=False); M=tube('x',[a,a*.5+m*.5,m,b*.5+m*.5,b],.0022,4,cap=False); V=np.vstack([v for v,_,_ in M.parts.values()]); W=np.zeros((len(V),len(c.bones)),np.float32); t=np.clip(np.abs((V-m)@ax)/(np.linalg.norm(a-m)),0,1); W[:,c.bi['hand_l']]=t; W[:,c.bi['string']]=1-t; c.parts.append(dict(name='string',V=V,F=list(M.parts.values())[0][1],WW=W,paint=lambda p,n,k:(mix('#c8c0a8','#8a806a',.5+nz(p,40)),.1),bones=None,focus=(),dens=.5,bump=None,crease=180,flesh=False,p=6,rigid=None,jaw=False,shade=.6)); return ax,f
def arrow(o,d,L=.72): d=unit(d); x=unit(np.cross(d,[.2,1,.1])); y=np.cross(d,x); M=tube('x',[o,o+d*L],.0042,5)+tube('x',[o+d*L,o+d*(L+.012),o+d*(L+.055)],[.004,.0105,.0008],4); [M.add('x',A([o+d*.02,o+d*.05+v*.020,o+d*.12+v*.017,o+d*.14]),[[0,1,2],[0,2,3],[2,1,0],[3,2,0]],np.zeros((4,2))) for v in (x,y,-x,-y)]; return M
def hunter():
    """book: demented shade of the hunter, an insane look in his eyes, bow in hand, sword at the belt, hunting horn engraved with a stag's head and ivy, a pouch of old silver, AC of leather; hunts with two hounds. Ours: he wears the last stag he shot as a hood and laughs with its antlers"""
    c=Creature('hunter','The Hunter','oldwar','a13',10,gore='ecto',note='He is still hunting. He forgot what.',weapon='bow, sword and horn',mass=74,tex=2048,fx=GHOST(.66)); SH={}; c.uvshare=.5
    pt=human(c,H=1.86,age=.80,muscle=.55,weight=.30,hunch=12,neckf=10,armdown=56,elbow=16,stance=5,toeout=12,curl_l=1.,curl_r=1.,mouth=.30,skin='old_lightskinned_male_diffuse',skindetail=1.6,prop={'shin':(1.06,.95),'thigh':(1.04,.95),'hand':1.08},paint=lambda p,n,k:SH['p'](p,n,k),hide=lambda X:(X[:,1]<.92)&(X[:,1]>.12)&(np.abs(X[:,0])<.30),
        face={'eyes/*-eye-scale-incr':1.5,'eyes/*-eye-height2-incr':1.3,'expression/units/caucasian/eye-left-opened-up':1.4,'expression/units/caucasian/eye-right-opened-up':1.,'expression/units/caucasian/eyebrows-left-up':1.2,'expression/units/caucasian/eyebrows-right-down':.8,'expression/units/caucasian/mouth-corner-puller':1.3,'expression/units/caucasian/mouth-retraction':.8,'expression/units/caucasian/mouth-parling':.6,'nose/nose-hump-incr':1.3,'nose/nose-scale-vert-incr':.6,'nose/nose-point-down':.8,'cheek/*-cheek-inner-decr':1.6,'cheek/*-cheek-bones-incr':1.3,'chin/chin-prominent-incr':.8,'chin/chin-jaw-drop-incr':.5,'eyes/*-eye-bag-incr':1.2,'forehead/forehead-temple-decr':.8,'head/head-invertedtriangular':.6})
    h=c.h('head'); eL,eR=pt['eye_l'],pt['eye_r']; R=pt['eye_r_']; [c.eye(s,R*1.05,pos=pt['eye_'+s],iris='#9ec4d8',white='#d6d4c4',psize=.20,isize=.56,glow=.30,veins=1.1,look=((.16,.10,1) if s=='l' else (.02,-.05,1))) for s in 'lr']
    def ex(p,n,k,r,g):
        e=np.minimum(np.linalg.norm(p-eL,axis=1),np.linalg.norm(p-eR,axis=1)); r=mix(r,'#2e2a3a',step(R*2.7,R*1.1,e)*.78); br=np.exp(-((p[:,1]-(eL[1]+R*1.9+.10*np.abs(p[:,0])))/(R*.42))**2)*(p[:,2]>eR[2]-R)*step(-.05,.3,noise3(p*[330,70,90])); r=mix(r,'#3a3632',br*.85); m=np.linalg.norm((p-pt['mouth'])*[.55,1.3,1],axis=1); return mix(r,'#5a3036',step(.026,.012,m)*.5),g
    SH['p']=sick(c,'#a7a59c','#8c949a','#5a4a50',(),.62,3,ex,stub=1.,lines=1.2); hy=c.h('hips')[1]; kn=c.h('shin_l')[1]; an=c.h('foot_l')[1]; cz=c.h('hips')[2]
    dress(c,'boots',lambda p,n,w:np.minimum(kn-.02+.012*np.sin(p[:,0]*40)-p[:,1],(w(['shin_l','shin_r','foot_l','foot_r'])-.4)*.1+.02),off=.013,paint=garb('leather_old',.22,'#4a3420',hem=.02,seed=2),smooth=6); dress(c,'breeches',lambda p,n,w:np.minimum(np.minimum(hy+.06-p[:,1],p[:,1]-kn+.10),(w(['hips','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1),off=.010,paint=garb('cloth_linen',.3,'#5c5240',seed=3),smooth=3)
    ck=lambda p,n,w:np.minimum(np.minimum(p[:,1]-(hy-.01),c.at('neck',.35)[1]-p[:,1]),(.5-w(['hand_l','hand_r','head']))*.12); coat=garb('cloth_green',.45,'#46503a',.7,seed=4,hem=None)
    dress(c,'coat',ck,off=.020,paint=coat,smooth=5,push=lambda p,n:.004*nz(p,9,3)); sa=lambda p:np.arctan2(p[:,0],p[:,2]-cz)
    dress(c,'tails',lambda p,n,w:np.minimum(np.minimum(hy+.03-p[:,1],p[:,1]-(kn-.10+.11*noise3(p*[13,0,13])+.05*np.abs(noise3(p*[40,0,40])))),(np.abs(sa(p))-.30-.35*(hy-p[:,1]))*.25),off=.026,group='f_helper-skirt',paint=garb('cloth_green',.45,'#46503a',.7,seed=4,hem=kn),push=lambda p,n:.020*np.sin(sa(p)*10+2*noise3(p*3))*step(hy,hy-.3,p[:,1])+.008,smooth=3)
    fur=FUR('#6e5a42','#241a12',2); fc=(eL+eR)/2+A([0,-.035,.03]); face_=lambda p:np.linalg.norm((p-fc)*[1.10,.80,.62],axis=1)-.088
    dress(c,'hood',lambda p,n,w:np.minimum(np.minimum(face_(p),p[:,1]-(c.at('chest',.62)[1]+.035*noise3(p*16)+.10*np.abs(p[:,0]))),(.5-w(['forearm_l','forearm_r','hand_l','hand_r']))*.1),off=.030,paint=fur,smooth=8,push=lambda p,n:.010*np.clip(p[:,1]-h[1]-.12,0,1)*4*(p[:,2]<fc[2]+.03),bump=lambda p:.002*noise3(p*[260,60,260]))
    V=c.parts[-1]; locks(c,'pelt',V['V'],V['F'],lambda q,n:((face_(q)<.035)+.8*(q[:,1]<c.at('chest',.62)[1]+.09)+.12).astype(float),420,.055,.0048,fur,4,lift=.35)
    antlers(c,[A([.075,pt['crown'][1]-.005,h[2]+.035]),A([-.075,pt['crown'][1]-.005,h[2]+.035])],1.05,3,broken=True)
    for s,m in (('l',1),('r',-1)): o=A([m*.108,pt['crown'][1]-.055,h[2]-.005]); d=unit([m*1.,.12,-.25]); c.mesh('stagear_'+s,tube('x',[o-d*.03,o+d*.03,o+d*.08,o+d*.135],[.014,.026,.024,.002],8,flat=.45),fur,rigid='head',crease=180)
    # belt, scabbard, sword, horn, pouch, quiver
    bl=lay(c,A([[.3*math.sin(t),hy+.045,cz+.3*math.cos(t)] for t in np.linspace(-np.pi,np.pi,41)]),.036); LE=garb('leather_old',.16,'#5a3a22',seed=7); BM=Mesh()
    for d in (-.014,0,.014): BM+=tube('x',bl+[0,d,0],.0085,5,cap=False)
    stick(c,'belt',BM,LE,dens=.8); bf=bl[20]; stick(c,'buckle',ring(bf+[0,0,.010],[0,0,1],.026,.0055,10,5),lambda p,n,k:(c_metal(p,n,'#a8a294','#5a4a30',.3),.45))
    go=bl[28]+A([.028,.03,.0]); dn=unit([.10,-1.,-.42]); of=unit(np.cross(dn,[1,0,0])); c.bone('sword','hips',go,go+dn*.3,.02,skin=False); st_=lambda p,n,k:(c_metal(p,n,'#9aa4aa','#5a5248',.22,4)*(1+.35*nz(p,30))[:,None],.5); F=c_frame(dn,of); w_=lambda y,x,z:go+F@A([z,y,x])
    B=Mesh(); T=[(.055,.021),(.35,.019),(.62,.0155),(.74,.010),(.79,.0008)]; VV=[]; [VV.extend([w_(y,x,0),w_(y,0,.0038),w_(y,-x,0),w_(y,0,-.0038)]) for y,x in T]; FF=[]; [FF.extend([[4*i+j,4*i+(j+1)%4,4*i+4+j],[4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j]]) for i in range(4) for j in range(4)]; B.add('x',A(VV),FF,np.zeros((20,2)))
    c.mesh('blade',B,st_,rigid='sword',dens=1.2,crease=30); c.mesh('hilt',tube('x',[w_(.05,-.085,0),w_(.045,-.05,0),w_(.048,.05,0),w_(.06,.09,0)],[.0075,.007,.007,.0085],6)+tube('x',[w_(-.085,0,0),w_(-.10,0,0),w_(-.118,0,0)],[.010,.018,.008],8),lambda p,n,k:(c_metal(p,n,'#8a8270','#5a4424',.4,6),.42),rigid='sword'); c.mesh('swordgrip',tube('x',[w_(-.085,0,0),w_(.045,0,0)],[.0125,.0135],8),garb('leather_old',.1,'#2c1c14'),rigid='sword')
    c.mesh('scabbard',tube('x',[w_(.066,0,0),w_(.35,0,0),w_(.68,0,0),w_(.80,0,0)],[.029,.0265,.022,.006],8,flat=.42),LE,rigid='hips'); c.mesh('chape',tube('x',[w_(.72,0,0),w_(.80,0,0),w_(.825,0,0)],[.0225,.014,.004],8,flat=.5),IRON,rigid='hips')
    hg=bl[11]+A([-.055,-.10,.02]); c.bone('horn','hips',hg,hg+[0,-.08,0],.03,skin=False); HP=spline([hg+A(v) for v in ([.0,.125,.075],[-.005,.045,.055],[-.005,-.02,.0],[.0,-.03,-.085],[.0,.03,-.165])],22); mx=[.0085,.011]+list(np.linspace(.013,.047,20)); c.mesh('horn',tube('x',HP,mx,12),lambda p,n,k:(mix(tint(photo(p,n,'horn',.16),'#c0ac84',.55),'#2c1c10',np.clip(step(.35,.0,stag2d((p[:,2]-HP[12,2])/.040,(p[:,1]-HP[12,1])/.034)[0]*3)*.75*(np.abs(p[:,2]-HP[12,2])<.045)-.5*k.cav,0,1)),.22),rigid='horn',dens=2.,crease=180)
    c.mesh('hornbands',ring(HP[-1],HP[-1]-HP[-3],.047,.005,14,5)+ring(HP[7],HP[8]-HP[6],.026,.0045,12,5)+tube('x',[HP[0]+[0,.012,.004],HP[0]],[.0125,.009],8),lambda p,n,k:(c_metal(p,n,'#b8b4a8','#4a4030',.25),.5),rigid='horn'); c.mesh('hornstrap',tube('x',spline([bl[11],bl[11]+A([-.03,.0,.01]),HP[7]],8),.0045,4),LE,rigid='hips')
    po=bl[14]+A([.0,-.075,.035]); c.part('pouch',lambda p:smin(ell(p,po,(.045,.052,.030)),cap(p,po+[0,.05,-.005],po+[0,.075,-.012],.020,.028),.02)+.003*np.sin(p[:,0]*150),po-.1,po+.12,.006,420,LE,rigid='hips',flesh=False)
    qb=lay(c,c.at('chest',.35)[None]+[[-.10,0,-.3]],.075)[0]; qd=unit([-.42,1.,-.10]); Q0,Q1=qb-qd*.24,qb+qd*.26; c.mesh('quiver',tube('x',[Q0,Q0+qd*.02,Q1-qd*.01,Q1,Q1-qd*.04],[.030,.046,.054,.058,.046],10),LE,rigid='chest',crease=60); AR=Mesh(); g=np.random.default_rng(3)
    for i in range(6): j=g.normal(0,.016,3); AR+=arrow(Q1+j+qd*(.17+.03*g.random()),-qd+g.normal(0,.03,3),.36)
    WP=lambda p,n,k:(mix(tint(photo(p,n,'feathers',.1),'#b0a898',.5),'#4a3a28',.5+nz(p,30)),.08); c.mesh('arrows',AR,WP,rigid='chest'); qs=Q1+qd*.10; c.bone('arrow','chest',qs,qs-qd*.2,.01,skin=False); c.mesh('arrow',arrow(qs+qd*.10,-qd,.56),WP,rigid='arrow')
    stp=lay(c,A([c.pt('chest',v) for v in ((-.13,.30,-.2),(-.15,.36,.0),(-.05,.24,.3),(.08,.05,.3),(.2,-.12,.2),(.25,-.18,.0),(.12,-.05,-.2),(-.05,.10,-.25))]),.030); SM=Mesh(); sp_=np.vstack([spline(stp,30)]); sp_=lay(c,sp_,.032); [SM.__iadd__(tube('x',sp_+[0,d,0],.0085,5,cap=False)) for d in (-.010,.006)]; stick(c,'strap',SM,LE,dens=.8)
    bax,bf_=bow(c); c.std_cuts(hands=True); hunter_clips(c,bax,bf_,go,dn,of,hg,HP,qs,qd); return c
def hunter_clips(c,bax,bf_,go,dn,of,hg,HP,qs,qd):
    st=dict(pose={'hips@':(0,-.03,0),'spine':(6,10,0),'head':(4,-8,10)},arm_l=(12,20,30),arm_r=(6,16,34),breath=1.6,sway=4,twitch=.7,stride=.62,step=1.1,lift=.06,swing=18,lean=8,runlean=18,runstep=.62,look=1.8); biped_clips(c,**st); X=acts(c,st); K=lambda t,*q:float(np.interp(t,[a for a,_ in q],[b for _,b in q]))
    G1=(go-dn*.02,-dn,of)
    def tohilt(P,k,b,g): 
        if k>0: R0,p0=P.world(b); o=c.grip('r')[0]-c.h('hand_r'); H=P.world('hand_r')[0]@o; q=p0+R0@(A(g)-c.h(b)); P.ik('arm_r',P.world('hand_r')[1]*(1-k)+(q-H)*k,keep=False)
    def sw(t1,t2):
        def f(P,t,u): tohilt(P,ease(t/.22)*(1-ease((t-.24)/.12))+ease((t-t1)/.25)*(1-ease((t-t2)/.2)),'sword',G1[0]); carry(P,'sword','r',G1[0],G1[1],G1[2],snap((t-.20)/.08)*(1-ease((t-t2+.06)/.10)))
        return f
    X('atk1',1.75,.62,[(.24,{'spine':(12,26,0),'head':(0,-18,0),'hips@':(0,-.05,-.03)}),(.44,{'spine':(-4,48,0),'head':(0,-40,8),'jaw':(10,0,0),'uparm_r':(-70,0,55),'forearm_r':(-70,0,0),'hips@':(0,-.03,-.06)}),(.64,{'hips@':(0,-.09,.18),'spine':(14,-38,0),'head':(-6,30,0),'jaw':(18,0,0),'uparm_r':(-78,0,-30),'forearm_r':(-4,0,0),'leg_r>':(0,0,.38),'leg_l>':(0,0,-.05,10)},'snap'),(.90,{'hips@':(0,-.09,.16),'spine':(14,-46,0),'head':(-6,34,0),'uparm_r':(-60,0,-52),'leg_r>':(0,0,.38),'leg_l>':(0,0,-.05,10)}),(1.35,{'spine':(8,16,0)})],after=sw(1.12,1.42))
    X('atk2',1.85,.78,[(.24,{'spine':(12,26,0),'head':(0,-18,0)}),(.56,{'hips@':(0,.02,-.08),'spine':(-16,-14,0),'head':(4,10,0),'jaw':(18,0,0),'uparm_r':(-158,0,-12),'forearm_r':(-46,0,0),'uparm_l':(-30,0,30)}),(.80,{'hips@':(0,-.14,.22),'spine':(32,14,0),'head':(-24,-8,0),'jaw':(22,0,0),'uparm_r':(-52,0,14),'forearm_r':(-4,0,0),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.06,12)},'snap'),(1.05,{'hips@':(0,-.14,.20),'spine':(34,16,0),'head':(-24,-8,0),'uparm_r':(-36,0,18),'leg_l>':(0,0,.42),'leg_r>':(0,0,-.06,12)}),(1.45,{'spine':(8,16,0)})],after=sw(1.20,1.52))
    rl,rr=c.grip('l'),c.grip('r'); Fl=c_frame(bax,bf_).T; Fr=c_frame(rr[1] if rr[1][2]>0 else -rr[1],rr[2]).T; ol,or_=rl[0]-c.h('hand_l'),rr[0]-c.h('hand_r')
    def shot(P,t,u):
        k=ease(t/.55)*(1-ease((t-1.95)/.45)); S=P.world('uparm_l')[1]; d=unit([0,.03,1.]); Rl=c_frame([-.12,1,0],d)@Fl; gl=A([S[0]*.35,S[1]+.02,S[2]+.56]); hold(P,'l',gl-Rl@ol,Rl,k); dr=ease((t-.98)/.55) if t<1.62 else 0; m=P.world('string')[1]; Rr=c_frame([-.35,1,0],d)@Fr; pull=m-d*(.40*dr)+(A([0,wave(t*9)*.004,0]) if .98<t<1.62 else 0)
        kq=ease(t/.38)*(1-ease((t-.48)/.30)); q=P.world('arrow')[1]; tr=q*kq+(m if t<1.62 else m-d*.40+A([-.12,.03,-.10])*snap((t-1.62)/.12))*(1-kq) if t<.98 else (pull if t<1.62 else m-d*.40+A([-.16,.02,-.08])*snap((t-1.62)/.12)); hold(P,'r',tr-Rr@or_,Rr,k)
        if .98<=t<1.62: place(P,'string',pull,P.world('string')[0])
        if .44<t<1.62:
            g=P.world('hand_r')[1]+P.world('hand_r')[0]@or_; ka=ease((t-.44)/.40); R0=P.world('arrow')[0]; aim=c_frame(d,[0,1,0])@c_frame(-qd,[0,0,1]).T; R=orth(R0*(1-ka)+aim*ka+1e-6*np.eye(3)); place(P,'arrow',g+R@(c.h('arrow')-(qs+qd*.09)),R)
        elif 1.62<=t<1.9: place(P,'arrow',P.world('hand_l')[1]+d*(22*(t-1.62)+.3),c_frame(d,[0,1,0])@c_frame(-qd,[0,0,1]).T)
    bp={'hips':(0,-52,0),'spine':(-2,-14,0),'head':(0,58,-6),'hips@':(0,-.05,0),'leg_l>':(0,0,.22),'leg_r>':(0,0,-.16)}; X('atk_bow',2.4,None,[(.5,bp),(1.5,{**bp,'spine':(-6,-16,0),'jaw':(6,0,0)}),(1.66,{**bp,'spine':(-4,-20,0),'jaw':(24,0,0)},'snap'),(1.95,{**bp,'jaw':(14,0,0)})],ev={'draw':.98,'hit':1.62,'loose':1.62},after=shot)
    mo=HP[0]
    def horn(P,t,u):
        k=ease(t/.35)*(1-ease((t-2.45)/.35)); tohilt(P,ease(t/.3)*(1-ease((t-.32)/.2)),'horn',hg); kk=ease((t-.32)/.45)*(1-ease((t-2.25)/.4))
        if kk>0: Rh,ph=P.world('head'); m=ph+Rh@(c.pts['mouth']-c.h('head')+A([0,-.004,.018])); R=orth(Rh@R3(-28,0,0)); g=m+R@(hg-mo); Rr=c_frame([-.8,.3,.4],[.5,.2,1.])@Fr; hold(P,'r',g-Rr@or_+A([-.02,-.01,0]),Rr,kk); R0,p0=P.world('horn'); place(P,'horn',p0*(1-kk)+(m+R@(c.h('horn')-mo))*kk,orth(R0*(1-kk)+R*kk+1e-6*np.eye(3)))
    X('sig_horn',2.9,None,[(.35,{'spine':(8,-6,0)}),(.80,{'spine':(-10,0,0),'chest':(-6,0,0),'head':(-10,0,0)}),(1.0,{'spine':(-14,0,0),'head':(-16,0,0),'jaw':(-6,0,0),'uparm_l':(-20,0,34)},'snap'),(2.2,{'spine':(-10,6,0),'chest':(4,0,0),'head':(-16,8,0),'jaw':(-6,0,0),'uparm_l':(-30,0,40)})],ev={'horn':.95,'voice':.95},after=horn)
    def giggle(P,t,u): P.rot('head',3*wave(t*7),0,0); P.rot('chest',2*wave(t*7,.2),0,0); P.rot('jaw',5*max(0,wave(t*7)))
    X('sig_mad',2.4,None,[(.4,{'spine':(18,0,0),'head':(14,-20,18)}),(.9,{'spine':(20,-14,0),'head':(4,26,-16),'jaw':(8,0,0)}),(1.2,{'spine':(-14,0,0),'head':(-26,0,8),'jaw':(20,0,0),'uparm_r':(-30,0,-30),'uparm_l':(-20,0,30)},'snap'),(2.0,{'spine':(-12,8,0),'head':(-24,10,-10),'jaw':(16,0,0),'uparm_r':(-24,0,-26)})],ev={'voice':1.15},after=giggle)
ALL=[hunter]
