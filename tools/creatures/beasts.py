"""Beasts: the crab spider (a14), fire beetles (a39), giant tuataras (a46), bats, and the small animals. No bipeds: every family builds its own skeleton."""
from creatures.anim import *
# ------------------------------------------------------------------ shared tools
def axr(ax,deg):
    """rotation matrix around any axis"""
    x,y,z=unit(ax); a=math.radians(deg); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return I3+math.sin(a)*K+(1-math.cos(a))*K@K
def spin(P,b,ax,deg): P.R[b]=P.R.get(b,I3)@axr(ax,deg); return P
def plant(P,ov={},skip=()):
    """all feet stay where they stand, but for the offsets in ov"""
    for l in P.c.limbs:
        if l not in skip: P.foot(l,*ov.get(l,(0,0,0)))
def tuck(P,k,reach=.35,down=.12,only=None,inn=0.,curl=0.):
    """k 0..1: legs let go of the ground and fold against the belly (death, falling)"""
    for l,(u,lo,e) in P.c.limbs.items():
        if only and l not in only: continue
        a=P.c.h(u); f=P.c.h(e); g=P.world(P.c.B(u)['p']); q=A([a[0]+(f[0]-a[0])*reach,a[1]-down,a[2]+(f[2]-a[2])*reach+inn]); T=g[1]+g[0]@(q-P.c.h(P.c.B(u)['p'])); o=(f-a)*[1,0,1]; pr=unit(P.c.h(lo)-(a+f)/2)*(1-k)+unit(unit(o)*[1,0,1]-[0,.15,0])*k; P.ik(l,f+(T-f)*k,pole=g[0]@pr,keep=k<.05)
        if k>=.05: v=P.c.t(e)-f; w=P.c.h(lo)-a; P.R[e]=axr(np.cross(w,f-P.c.h(lo)),curl)
def spike(a,b,r,seg=4,bow=(0,0,0)):
    a,b=A(a,float),A(b,float)
    if seg==3: return tube('x',[a,b],[r,r*.08],3,cap=False)
    return tube('x',[a,(a+b)/2+A(bow),b],[r,r*.62,r*.08],seg,cap=False)
def spikes(L,seg=4):
    M=Mesh()
    for q in L: M+=spike(*q[:3],seg,*q[3:])
    return M
def chalkline(d,w,p,seed=0): return step(w,w*.35,np.abs(d)+w*.9*np.clip(nz(p,45,seed),-.6,.6))
def react(c,hip,feet=plant,spn=None,amp=1.,fall=None,dur=.42):
    """hit_l, hit_r, stagger for anything that does not stand on two legs"""
    H=c.H
    for n,m in (('hit_l',1),('hit_r',-1)):
        def f(P,t,u,m=m): k=snap(u/.18)*(1-ease((u-.18)/.82))*amp; hip(P,0); P.move('hips',-m*.09*H*k,-.06*H*k,-.08*H*k); P.rot('hips',-3*k,m*9*k,m*13*k); P.rot('head',12*k,m*26*k,m*8*k); feet(P)
        clip(c,n,dur,f)
    def s(P,t,u): k=ease(u/.2)*(1-ease((u-.72)/.28)); w=wave(t*2.1); hip(P,0); P.move('hips',.07*H*w*k,-.14*H*k,-.16*H*k); P.rot('hips',-9*k,9*w*k,10*w*k); P.rot('head',18*k*wave(t*1.6),24*w*k,0); feet(P)
    clip(c,'stagger',1.2,s)
# ------------------------------------------------------------------ crab spider
def crab_spider():
    c=Creature('crab_spider','Old Mother Chalk','beasts','a14',8,gore='ichor',note='Giant crab spider the colour of the cave wall. Talks with her mandibles, politely, about eating you. Hangs a purse of silk under her tail.',mass=24)
    c.H=.66; c.bone('hips',None,(0,.345,-.03),(0,.355,.09),.10); c.bone('head','hips',(0,.352,.10),(0,.350,.255),.075); c.bone('abdomen','hips',(0,.365,-.075),(0,.425,-.40),.13); c.bone('purse','abdomen',(0,.375,-.415),(0,.215,-.455),.05,spring=(.10,.10,1.),skin=False)
    for s,m in (('l',1),('r',-1)): c.bone('mand_'+s,'head',(m*.027,.338,.232),(m*.036,.245,.288),.03,skin=False); c.bone('palp_'+s,'head',(m*.066,.330,.205),(m*.118,.300,.300),.02,skin=False)
    # legs: root angle, knee (angle, reach, height), ankle, tip. The two front pairs are long and curl forward like a crab's
    G={1:((34,.095),(50,.36,.640),(30,.66,.300),(26,.830,0)),2:((64,.110),(68,.37,.610),(53,.66,.270),(50,.790,0)),3:((101,.110),(101,.27,.540),(98,.47,.210),(97,.570,0)),4:((138,.105),(141,.31,.570),(144,.55,.230),(145,.670,0))}; legs=[]
    for s,m in (('l',1),('r',-1)):
        for i,(r,k,a,t) in G.items():
            X=lambda g,d,y: A([m*d*math.sin(math.radians(g)),y,.045+d*math.cos(math.radians(g))]); n=f'leg_{s}{i}'; R,K,An,T=X(r[0],r[1],.335),X(*k),X(*a),X(*t); legs.append((n,m,i,R,K,An,T))
            c.bone(n+'a','hips',R,K,.022,skin=False); c.bone(n+'b',n+'a',K,An,.02,skin=False); c.bone(n+'c',n+'b',An,T,.014,skin=False); c.limb(n,n+'a',n+'b',n+'c')
    ab=A([0,.405,-.255])
    def sk(p):
        q=sym(p); d=ell(q,(0,.352,.035),(.118,.066,.118)); d=smin(d,ell(q,(0,.360,.150),(.080,.062,.085)),.045)
        for n,m,i,R,K,An,T in legs[:4]: d=smin(d,cap(q,A([.05,.335,R[2]*.75+.01]),R+(K-R)*.10,.030,.024),.014)
        d=smax(d,-cap(q,(0,.425,.03),(0,.418,-.02),.008),.012)
        a=ell(q,(0,.395,-.160),(.108,.082,.105)); a=smin(a,ell(q,(0,.415,-.285),(.196,.108,.128)),.05); a=smin(a,ell(q,(.150,.450,-.305),(.058,.046,.060)),.03); a=smin(a,ell(q,(.108,.488,-.215),(.030,.030,.032)),.02); a=smin(a,ell(q,(.056,.512,-.300),(.024,.024,.028)),.02)
        a=smin(a,cap(q,(0,.392,-.385),(0,.385,-.432),.030,.014),.02); a=smin(a,cap(q,(.018,.385,-.40),(.026,.372,-.438),.012,.006),.006); z=p[:,2]; a=a+.006*np.exp(-((((-z-.12)%.062)-.031)/.007)**2)*step(.33,.43,p[:,1])*step(-.10,-.16,z)
        d=smin(d,a,.012); d=smin(d,cap(q,(0,.36,-.05),(0,.372,-.10),.030,.034),.015)
        for e,r in (((.030,.386,.222),.022),((.066,.392,.186),.024),((.024,.422,.186),.012),((.056,.424,.146),.013)): d=smin(d,sd_sphere(q,e,r),.010)
        return d-.0035*noise3(p*42)*step(.30,.42,p[:,1])
    def stone(p,n,k,s=0):
        """cave-wall camouflage: grey patches, pale limestone, lichen"""
        r=ramp(np.clip(.5+1.15*nz(p,9,s+3),0,1),'#3d3c3a','#6d6b64','#8f8b7e','#b4ad99'); r=mix(r,'#c9c2ab',step(.28,.5,nz(p,24,s+8))*.7); r=mix(r,'#2a2a2b',step(.24,.5,nz(p,30,s+1))*.75); r=mix(r,'#74803f',step(.26,.55,nz(p,13,s+5))*step(-.2,.5,n[:,1])*.65); return r
    def pt(p,n,k):
        r=stone(p,n,k); x=np.abs(p[:,0]); z=-p[:,2]; y=p[:,1]; top=step(-.15,.25,n[:,1]); r=mix(r,'#8b7461',step(.1,-.7,n[:,1])*.75)
        t=(z-.11)/.27; on=step(-.02,.05,t)*step(1.06,.95,t)*top; w=.034+.068*np.clip(t,0,1)+.017*np.abs(np.sin(t*math.pi*3.5))
        r=mix(r,'#262426',(step(.010,-.012,x-w)*on*.80)); r=mix(r,'#ece6d2',chalkline(x-w,.0085,p)*on)                                      # scalloped chalk leaf
        for tt,xx,rr in ((.18,.021,.0100),(.42,.031,.0125),(.68,.040,.014),(.90,.030,.009)): r=mix(r,'#ece6d2',step(rr,rr*.7,np.hypot(x-xx,(t-tt)*.27)+.004*nz(p,60))*on)    # paired eyespots: a false face
        r=mix(r,'#ece6d2',chalkline(x-.120-.05*t,.006,p,4)*step(.35,.1,np.abs(np.sin(t*14)))*on*.9)
        cf=step(-.10,-.05,p[:,2])*top; an=np.arctan2(x,p[:,2]-.02); rr=np.hypot(x,p[:,2]-.02); r=mix(r,'#2b2829',step(.75,.95,np.cos(an*7))*step(.02,.05,rr)*step(.125,.09,rr)*cf*.8); r=mix(r,'#ece6d2',chalkline(rr-.098,.0065,p,2)*cf*step(.16,.12,p[:,2])*.95); r=mix(r,'#ece6d2',chalkline(x-.012-.06*np.clip(p[:,2]-.05,0,1),.005,p,7)*cf*step(.03,.06,p[:,2])*step(.19,.17,p[:,2]))
        e=np.min([np.linalg.norm(np.stack([x,y,p[:,2]],1)-A(v),axis=1)/q for v,q in (((.030,.386,.222),.030),((.066,.392,.186),.034))],0); r=mix(r,'#3a1512',step(1.25,.8,e)*.85); return r,.22+.15*step(.2,.6,n[:,1])
    c.part('body',sk,(-.24,.24,-.47),(.24,.54,.27),.0055,1500,pt,focus=[(A([0,.38,.19]),.09,5)],bones=['hips','head','abdomen'],dens=1.45,p=8,bump=lambda p:.0022*fbm(p*70,2)+.0014*(1-worley(p*90)[0]))
    # eyes: two rows, wet red. The front pair looks at you
    red=lambda p,n,k:(mix('#ff3418','#5c0604',step(.2,-.7,n[:,1]+.35*n[:,2])),.95,np.full(len(p),.75))
    for s,m in (('l',1),('r',-1)): c.eye(s,.0195,iris='#ff2a10',white='#7a0a06',pupil='round',psize=.20,isize=.86,glow=.75,veins=0,look=(m*.22,.12,1),bone='head',pos=(m*.030,.388,.231))
    E=Mesh()
    for m in (1,-1):
        for v,r in (((.074,.398,.196),.0155),((.025,.430,.193),.0085),((.060,.434,.150),.0090)): E+=sphere('x',r,8,6).move(m*v[0],v[1]-r,v[2])
    c.mesh('eyes_small',E,red,rigid='head',dens=1.6,shade=.4)
    # chelicerae with fangs, talking palps
    for s,m in (('l',1),('r',-1)):
        a,b=c.h('mand_'+s),c.t('mand_'+s); d=b-a; M=tube('x',spline([a-d*.35-[0,0,.03],a+[0,.006,.012],a+d*.55+[m*.006,0,.012],b],8),[.018,.026,.031,.0325,.031,.029,.025,.016],8)
        c.mesh('mand_'+s,M,lambda p,n,k:(mix(mix('#4a4743','#8d8778',.5+1.2*nz(p,40)),'#e6dfc8',step(.35,.75,np.sin((p[:,1]-.25)*190)+.4*nz(p,40))*.85),.45),rigid='mand_'+s,flesh=True,dens=1.8,bump=lambda p:.0015*fbm(p*130,2))
        F=tube('x',spline([b+[m*.006,.012,0],b+[m*.012,-.030,.010],b+[-m*.004,-.066,.004],b+[-m*.024,-.086,-.016]],7),[.0125,.0115,.0098,.0078,.0055,.0032,.0008],6); F+=spikes([(b+[-m*(.008-.004*i),.020-.013*i,.004],b+[-m*(.030-.003*i),.006-.013*i,.012],.0055) for i in range(3)])
        c.mesh('fang_'+s,F,lambda p,n,k:(mix('#7c1c10','#0c0708',step(.0,-.055,p[:,1]-.245)),.95),rigid='mand_'+s,dens=1.8)
        a,b=c.h('palp_'+s),c.t('palp_'+s); c.mesh('palp_'+s,tube('x',spline([a-[m*.02,0,.02],a+[m*.035,.050,.040],b+[m*.004,.030,-.01],b+[-m*.018,-.030,.022]],9),[.012,.0125,.011,.0095,.0105,.009,.013,.014,.003],6),lambda p,n,k:(mix(stone(p,n,k,2),'#ece6d2',step(.4,.8,np.sin(p[:,2]*170))*.8),.3),rigid='palp_'+s,flesh=True)
    # legs
    for n,m,i,R,K,An,T in legs:
        f=1.22 if i<3 else 1.; sd=unit(np.cross(K-R,An-K)); up=unit(np.cross(sd,K-R)); up=up if up[1]>0 else -up; o2=unit(np.cross(sd,An-K)); o2=o2 if o2@(K-R)>0 else -o2; L=lambda a,b,u,o=0.,v=up: a+(b-a)*u+v*o
        pth=[R-(K-R)*.05,L(R,K,.10),L(R,K,.35,.014),L(R,K,.65,.014),L(R,K,.88,.004),K+up*.004,L(K,An,.09,.010,o2),L(K,An,.17,.004,o2),L(K,An,.42,.012,o2),L(K,An,.72,.010,o2),L(K,An,.93,.002,o2),An,L(An,T,.12),L(An,T,.5,.004,o2),L(An,T,.92),T]
        rad=A([.018,.0195,.0205,.0175,.0125,.0145,.0175,.0120,.0150,.0125,.0085,.0110,.0088,.0078,.0052,.0022])*f; L1,L2,L3=np.linalg.norm(K-R),np.linalg.norm(An-K),np.linalg.norm(T-An)
        def lp(p,n_,k,R=R,K=K,An=An,T=T,i=i):
            b=unit(An-K); e=unit(T-An); a=unit(K-R); in1=(p-R)@a; in2=(p-K)@b; in3=(p-An)@e; s2=step(-.0,.03,in2); s=in1*(1-s2)+(L1+in2)*s2; r=stone(p,n_,k,i); r=mix(r,'#33312f',step(.05,.75,np.sin(s*40+i)+1.1*nz(p,26,i))*.74); r=mix(r,'#e2dbc6',step(.90,.985,np.sin(s*40+i+2.3)+.28*nz(p,48))*.9); j=np.minimum(np.linalg.norm(p-K,axis=1),np.linalg.norm(p-An,axis=1)); r=mix(r,'#7c4a36',step(.030,.012,j)*.8); r=mix(r,'#17120f',step(L3*.55,L3*1.,in3)); return r,.35
        c.mesh(n,tube('x',pth,rad,7),lp,bones=[n+'a',n+'b',n+'c'],flesh=True,p=8,dens=1.05,bump=lambda p:.0012*fbm(p*110,2))
        S=[]; inn=unit(A([-m,0,.0])+A([0,0,.6])) if i<3 else unit(A([-m,0,0])); inn=inn-unit(An-K)*(inn@unit(An-K)); q=np.random.default_rng(i)
        if i<3:
            for u in np.linspace(.22,.90,6): w=L(K,An,u,.004,o2); S.append((w,w+unit(inn*.9-o2*.5+unit(An-K)*.5)*(.040+.012*q.random()),.0052))
            for u in (.15,.45,.75): w=L(An,T,u); S.append((w,w+unit(inn-o2*.3+unit(T-An)*.6)*.030,.0040))
        for u in (.25,.5,.75): w=L(R,K,u,.026); S.append((w,w+unit(up+unit(K-R)*.7)*.030,.0035))
        for h_ in (-1,1): S.append((L(An,T,.93),T+sd*h_*.012+unit(T-R)*[1,0,1]*.014,.0042))
        B=lambda p,n_,k:(mix('#17110f','#5c4a3a',.4+nz(p,50)),.6); c.mesh(n+'_spines',spikes(S,3),B,bones=[n+'a',n+'b',n+'c'],p=8,dens=.5)
    # bristles of the abdomen, and the purse: a silk bag with somebody small in it
    q=np.random.default_rng(4); S=[]
    for j in range(26):
        g=q.uniform(-2.6,2.6); v=A([.190*math.sin(g),.435+q.uniform(-.02,.05),-.285-.125*math.cos(g)]); o=unit(v-A([0,.36,-.25])); S.append((v-o*.02,v+o*.030+[0,.008,0],.0032))
    c.mesh('bristles',spikes(S,3),lambda p,n,k:(mix('#2a2422','#9a917c',.4+nz(p,50)),.3),rigid='abdomen',dens=.5)
    a=c.h('purse'); b=c.t('purse'); c.mesh('purse',tube('x',[a+[0,.01,.01],a+(b-a)*.22,a+(b-a)*.40,a+(b-a)*.62,a+(b-a)*.85,b],[.005,.007,.030,.049,.043,.010],8),lambda p,n,k:(mix(mix('#cfc9b6','#8f897a',step(-.1,.5,nz(p*[1,3,1],50))),'#7a2018',step(.18,.42,nz(p,22,6))*.75),.35),rigid='purse',flesh=False,bump=lambda p:.003*noise3(p*[60,170,60]))
    g=a+(b-a)*.75; M=Mesh()
    for j,(x,y) in enumerate(((-.016,0),(-.003,.006),(.010,.002))): M+=tube('x',[g+[x,.0,-.035],g+[x*1.3,.004+y,-.062],g+[x*1.5,-.016+y,-.078]],[.0062,.0058,.0035],5)
    c.mesh('fingers',M,lambda p,n,k:(mix('#b98a6c','#4a3428',step(-.515,-.53,p[:,2])+.5*nz(p,60)),.3),rigid='purse')
    for n,m,i,*_ in legs: c.cut(n,n+'a',.20,r=.8)
    for s in 'lr':
        for i in (1,2): c.cut(f'shin_{s}{i}',f'leg_{s}{i}b',.22,r=.8)
    c.cut('abdomen','abdomen',.06); c.cut('head','head',.06)
    # ---- clips
    TET={n:(.0 if (i+(m<0))%2 else .5) for n,m,i,*_ in legs}
    def base(P,t):
        P.rot('abdomen',4+3*wave(t*.45),0,0); 
        for s,m in (('l',1),('r',-1)): P.rot('mand_'+s,4*wave(t*.9,.2*m),0,m*(4+4*wave(t*.7))); P.rot('palp_'+s,10*wave(t*1.3,.25*m),6*m*wave(t*.8),0)
    crab=lambda k,t,h=.24: {'leg_l1':(.03*k,(h+.02*wave(t*.5))*k,.02*k),'leg_r1':(-.03*k,(h+.02*wave(t*.5,.3))*k,.02*k)}
    def idle(P,t,u): base(P,t/4*4); P.move('hips',.006*wave(t*.25),.010*wave(t*.5),0); P.rot('hips',-5,3*wave(t*.25),0); plant(P,crab(1.,t))
    clip(c,'idle',4.,idle,loop=True)
    def go(st,li,b):
        def f(P,t,u): base(P,u*2); P.move('hips',0,.012*wave(u*2)*b,0); P.rot('hips',-2,3*wave(u),2.5*wave(u,.25)); gait(P,u,TET,st,li,duty=.58,roll=0)
        return f
    clip(c,'walk',.9,go(.30,.10,1.),loop=True,speed=.30/(.58*.9),events={'step':.1}); clip(c,'run',.46,go(.42,.13,1.6),loop=True,speed=.42/(.58*.46),events={'step':.05})
    F0={n:(0,0,0) for n,*_ in legs if n[-1]!='1'}; K=lambda l1,r1,hp=(0,0,0),ro=(0,0,0),l2=(0,0,0),r2=(0,0,0),mand=0,hd=(0,0,0):{**{n+'>':v for n,v in F0.items()},'leg_l1>':l1,'leg_r1>':r1,'leg_l2>':l2,'leg_r2>':r2,'hips@':hp,'hips':ro,'mand_l':(-mand,0,mand*.9),'mand_r':(-mand,0,-mand*.9),'head':hd}
    c1=(.03,.24,.02),(-.03,.24,.02)
    def a1(P,t,u): seq(P,t,[(0,K(*c1,ro=(-5,0,0))),(.42,K((.16,.62,-.12),(-.16,.62,-.12),(0,.07,-.12),(-24,0,0),mand=22,hd=(12,0,0))),(.56,K((-.20,.16,.24),(.20,.16,.24),(0,-.02,.20),(8,0,0),(-.10,.03,.10),(.10,.03,.10),30),'snap'),(.80,K((-.26,.12,.10),(.26,.12,.10),(0,-.04,.18),(10,0,0),(-.10,0,.10),(.10,0,.10),6)),(1.20,K(*c1,ro=(-5,0,0)))])
    clip(c,'atk1',1.2,a1,events={'hit':.54})
    def a2(P,t,u): seq(P,t,[(0,K(*c1,ro=(-5,0,0))),(.38,K((.05,.10,-.10),(-.05,.10,-.10),(0,-.15,-.20),(-14,0,0),mand=6,hd=(-8,0,0))),(.52,K((.10,.42,.14),(-.10,.42,.14),(0,.09,.34),(-6,0,0),(0,.1,.2),(0,.1,.2),mand=40,hd=(-8,0,0)),'snap'),(.62,K((.02,.22,.12),(-.02,.22,.12),(0,.02,.32),(12,0,0),(0,0,.2),(0,0,.2),mand=-6,hd=(14,0,0)),'snap'),(1.1,K(*c1,ro=(-5,0,0)))])
    clip(c,'atk2',1.1,a2,events={'hit':.56})
    def talk(P,t,u):
        base(P,t); k=ease(t/.4)*(1-ease((t-3.5)/.5)); P.rot('head',-8*k+5*k*wave(t*.8),16*k*wave(t*.31),13*k*wave(t*.37,.2)); P.move('hips',.02*k*wave(t*.25),.03*k,.03*k); P.rot('hips',-10*k-5,0,0); w=abs(wave(t*2.3))*(.55+.45*wave(t*.7))
        for s,m in (('l',1),('r',-1)): P.rot('mand_'+s,-26*k*w,0,m*(24*k*w)); P.rot('palp_'+s,(-24+16*wave(t*1.7,.3*m))*k,m*18*k*wave(t*1.1),0)
        o=crab(1.,t); o['leg_r1']=(-.03+.22*k,.24+.08*k+.06*k*wave(t*1.15),.02+.10*k); plant(P,o)                              # taps the air: listen, little one
    clip(c,'sig_talk',4.,talk,loop=True,events={'voice':.3})
    def cling(P,t,u): base(P,t); P.move('hips',0,-.215+.005*wave(t*.25),0); P.rot('hips',0,0,2*wave(t*.25)); P.rot('head',-14+4*wave(t*.5),8*wave(t*.25),0); plant(P,{n:(m*(.05 if i<3 else .10),0,.10 if i<3 else (-.05 if i==4 else 0)) for n,m,i,*_ in legs})
    clip(c,'cling',4.,cling,loop=True)
    def drop(P,t,u):
        k=1-snap((t-.55)/.12); q=ease(t/.18)*k; b=ease((t-.60)/.10)*(1-ease((t-.75)/.35)); P.move('hips',0,(1-min(1,t/.6)**2)*1.9-.20*b,0); P.rot('hips',-10*q,0,0); P.rot('abdomen',-14*q+16*b,0,0); y=(1-min(1,t/.6)**2)*1.9
        plant(P,{n:(m*(.10*q+.06*b),y+.24*q+(.24*ease((t-.8)/.3) if i==1 else 0),(.12 if i<3 else -.10)*q) for n,m,i,*_ in legs}); [P.rot('mand_'+s,-30*q,0,m*26*q) for s,m in (('l',1),('r',-1))]
    clip(c,'drop',1.15,drop,events={'land':.6,'hit':.6})
    react(c,lambda P,t:base(P,t),feet=lambda P:plant(P,crab(.55,0)))
    def die(P,t,u):
        k=ease(t/.5); r=ease((t-.25)/.40); f=ease((t-.55)/.9); tw=wave(t*5)*.10*step(.6,.8,t)*step(1.9,1.3,t); P.move('hips',.10*r,.27*math.sin(math.pi*min(1,t/.62))-(.345-.190)*r,-.05*r); P.rot('hips',-8*k*(1-r),12*r,176*r); P.rot('abdomen',-9*r); base(P,0)
        plant(P,{n:(0,0,0) for n,*_ in legs}) if r<=.02 else tuck(P,min(1,ease(t/.55)*.55+.45*f+tw),reach=1.3-1.22*f+tw*.5,down=.26+.05*f,curl=50*f)
    clip(c,'die',2.2,die); return c
# ------------------------------------------------------------------ fire beetles
class Scaled:
    """build in handy units, put into the creature S times as big"""
    def __init__(s,c,S): s.c,s.S=c,S
    def bone(s,n,p,a,b,r,**k): s.c.bone(n,p,A(a,float)*s.S,A(b,float)*s.S,r*s.S,**k)
    def part(s,n,f,lo,hi,res,tris,paint,focus=(),bump=None,**k): S=s.S; s.c.part(n,lambda p:S*f(p/S),A(lo)*S,A(hi)*S,res*S,tris,lambda p,n_,q:paint(p/S,n_,q),focus=[(A(a)*S,b*S,w) for a,b,w in focus],bump=None if bump is None else (lambda p:S*bump(p/S)),**k)
    def mesh(s,n,m,paint,bump=None,**k): S=s.S; s.c.mesh(n,m.scale(S),lambda p,n_,q:paint(p/S,n_,q),bump=None if bump is None else (lambda p:S*bump(p/S)),**k)
def beetle(id,name,hp,note,S=.85,W=1.,hd=1.,el=1.,pr=1.,c1='#4a1410',c2='#120608',sheen='#c2562a',belly='#8a5a30',leg='#2a1410',glow=('#ff8a1e','#ffe9a0','#b52a06'),dead=(),horn=None,jawL=1.,jawT=1.,ant='club',antlost=(),stri=17,over=None,shell_cut=None,extra=None,sty={},tex=1024,relief=None,tris=950):
    c=Creature(id,name,'beasts','a39',hp,gore='ichor',tex=tex,note=note,mass=45*S**3/.6); q=Scaled(c,S); c.H=.42*S; st=dict(low=0.,step=1.,bob=1.,limp=0.,shake=1.,die='flip',droop=0.); st.update(sty)
    q.bone('hips',None,(0,.19,-.04),(0,.20,.04),.15); q.bone('chest','hips',(0,.215,.05),(0,.215,.19),.15); q.bone('head','chest',(0,.19,.20),(0,.185,.37),.09); q.bone('abdomen','hips',(0,.18,-.10),(0,.165,-.50),.15)
    for s,m in (('l',1),('r',-1)):
        q.bone('shell_'+s,'hips',(m*.03,.30*el,-.005),(m*.09*W,.27,-.44),.1,skin=False); q.bone('mand_'+s,'head',(m*.052*hd,.160,.335),(m*.050*hd,.150,.335+.13*jawL),.03,skin=False); q.bone('ant_'+s,'head',(m*.088*hd,.215,.335),(m*.215,.335,.435),.02,spring=(.55,.35,.15),skin=False)
    q.bone('drool','head',(.022,.135,.375),(.024,.045,.385),.01,spring=(.15,.1,1.),skin=False)
    G={1:((.125,.150,.135),(.255,.275,.245),(.330,.085,.360),(.360,.0,.415)),2:((.150,.140,-.020),(.330,.280,-.020),(.435,.080,-.035),(.500,.0,-.045)),3:((.130,.145,-.165),(.285,.295,-.270),(.365,.090,-.400),(.400,.0,-.465))}; legs=[]
    for s,m in (('l',1),('r',-1)):
        for i,g in G.items():
            n=f'leg_{s}{i}'; R,K,An,T=[A(v)*[m*W,1,1] for v in g]; legs.append((n,m,i,R,K,An,T)); q.bone(n+'a','hips',R,K,.03,skin=False); q.bone(n+'b',n+'a',K,An,.025,skin=False); q.bone(n+'c',n+'b',An,T,.02,skin=False); c.limb(n,n+'a',n+'b',n+'c')
    gl=[A([m*.066*hd,.268,.285]) for m in (1,-1)]; gt=A([0,.160,-.485]); rg=.043*max(1,hd)
    def bd(p):
        a=sym(p); d=ell(a,(0,.170,-.19),(.190*W,.108,.285)); z=p[:,2]; d=d+.007*np.exp(-((((-z)%.068)-.034)/.009)**2)*step(-.05,-.12,z)*step(.24,.18,p[:,1])
        o=smin(ell(a,(0,.225,.110),(.200*W*pr,.128*pr,.118)),ell(a,(0,.190,.105),(.232*W*pr,.050,.128)),.03); o=smax(o,-cap(a,(.0,.355*pr,.12),(0,.33*pr,.02),.006),.012); d=smin(d,o,.010)
        h=ell(a,(0,.185,.270),(.112*hd,.080*hd,.092*hd)); h=smin(h,ell(a,(0,.168,.345),(.076*hd,.030,.046)),.02); h=smin(h,cap(a,(.075*hd,.235,.330),(.035*hd,.215,.365),.016,.010),.018); h=smin(h,sd_sphere(a,gl[0],rg),.014); d=smin(d,h,.012)
        d=smin(d,ell(a,gt,(.066,.058,.072)),.012); d=smin(d,cap(a,(0,.17,-.42),(0,.165,-.46),.07,.05),.02)
        for n,m,i,R,K,An,T in legs[:3]: d=smin(d,cap(a,R*A([.6,.95,1]),R+(K-R)*.12,.046,.030),.02)
        if horn=='rhino': d=smin(d,chain(a,spline([(0,.225,.340),(0,.290,.415),(0,.385,.450),(0,.445,.430)],7),[.040,.036,.031,.027,.024,.021,.018],.01),.02); d=smin(d,chain(a,[(0,.440,.432),(.030,.475,.425),(.062,.520,.400)],[.018,.014,.003],.01),.012); d=smin(d,chain(a,[(0,.330,.10),(0,.385,.185),(0,.390,.255)],[.05,.030,.005],.01),.03); d=smin(d,chain(a,[(.10*W,.315,.13),(.115*W,.36,.19)],[.030,.004]),.02)
        if horn=='broken': d=smin(d,chain(a,spline([(0,.225,.340),(0,.285,.405),(0,.355,.435)],5),[.040,.037,.033,.030,.028],.01),.02); d=smax(d,-sd_box(p,(0,.395,.44),(.06,.035,.06))+.018*noise3(p*50),.004)
        if horn=='nubs': d=smin(d,chain(a,[(.034,.245,.345),(.046,.285,.385),(.052,.330,.380)],[.018,.013,.003]),.012)
        if horn=='crown':
            for g in np.linspace(.15,1.25,5): d=smin(d,chain(a,[(.19*W*math.sin(g),.255+.055*math.cos(g),.165-.02*g),(.225*W*math.sin(g),.295+.085*math.cos(g),.215-.05*g)],[.014,.002]),.010)
        if relief is not None: d=d-relief(p)
        return d
    def glands(p):
        d=[np.linalg.norm(p-g,axis=1)/rg for g in gl]+[np.linalg.norm((p-gt)/A([.066,.058,.072]),axis=1)]
        for i in dead: d[i]=d[i]+9
        return np.min(d,0)
    def lit(p,n,k,r,g):
        """the lamps: white-hot heart, coloured rim, dark ribs, and their light on the shell round them"""
        d=glands(p); j=step(1.22,1.02,d); w=worley(p*52); v=step(.02,.14,w[1]-w[0]); L=mix(glow[2],glow[0],step(-.35,.35,n[:,1]*.6+n[:,2]*.5*np.sign(p[:,2])+.5*nz(p,20))); L=mix(L,glow[1],step(.30,.85,n[:,1]*.7+n[:,2]*.6*np.sign(p[:,2]))*.85); L=mix(glow[2],L,.35+.65*v); h=np.exp(-np.maximum(d-1.1,0)*1.25)*(1-j); r=mix(r,glow[0],h*.55); r=mix(r,L,j)
        for i in dead: r=mix(r,'#1c1613',step(1.25,1.0,np.linalg.norm(p-(gl+[gt])[i],axis=1)/rg)*(.65+.35*nz(p,60)))
        return r,np.where(j>.5,.8,g),np.clip(j*.95+h*.30,0,1)
    def skin_(p,n,k):
        x=np.abs(p[:,0]); up=step(-.1,.35,n[:,1]); r=mix(c2,c1,np.clip(.45+.55*n[:,1]+.8*nz(p,11,3),0,1)); r=mix(r,sheen,step(.30,.95,n[:,1]*.85+.25*n[:,2]+.3*nz(p,6,9))*.60); r=mix(r,c2,step(.2,.6,nz(p,34,5))*.55)
        rim=step(.018,.004,np.abs(ell(sym(p),(0,.19,.105),(.232*W*pr,.050,.128))))*step(.17,.20,p[:,1])*step(-.03,.02,p[:,2]); r=mix(r,sheen,rim*step(.72,.95,x/(.232*W*pr)*1.02)*.8)
        ab=step(-.045,-.075,p[:,2]); wing=ab*step(.0,.4,n[:,1]); bl=mix(belly,mix(belly,c2,A([.8]))[0],step(.45,1.,np.cos(-p[:,2]*2*math.pi/.068+.0))*.75+.35*nz(p,16)); u=np.maximum(ab*(1-wing),step(-.25,-.65,n[:,1])); r=mix(r,bl,u)
        w=worley(p*A([26,26,11])); r=mix(r,mix('#c98a3c','#4a2410',step(.10,.02,w[1]-w[0])),wing*.95); g=.62*(1-.5*u)
        r=mix(r,'#5d6b2a',step(.25,.5,nz(p,22,8))*step(.24,.14,p[:,1])*.5); sl=step(.10,.02,np.linalg.norm(p-A([0,.145,.37]),axis=1)-.03); r=mix(r,'#7f8f3a',sl*step(-.1,.3,nz(p,30,2))*.75); r=mix(r,'#6a1714',sl*step(.1,.4,nz(p,26,7))*.8)
        if over: r,g,e=over(p,n,k,r,g,'body'); o=lit(p,n,k,r,g); return o[0],o[1],np.maximum(o[2],e)
        return lit(p,n,k,r,g)
    q.part('body',bd,(-.30*W,.02,-.60),(.30*W,.58,.52),.0085,tris,skin_,focus=[((0,.21,.30),.12,4)],bones=['hips','chest','head','abdomen'],p=8,dens=1.15,bump=lambda p:.0022*fbm(p*44,2)+(.0035*np.clip(.5-worley(p*70)[0],0,1)))
    for s,m in (('l',1),('r',-1)):
        def sh(p,m=m):
            a=p*[m,1,1]; o=ell(a,(0,.170,-.195),(.232*W,.200*el,.318)); ri=.0055*np.abs(np.sin(np.arctan2(a[:,0]/W,(a[:,1]-.13)/el)*stri))**.6; o=o+ri*step(.0,.05,a[:,0]-.012); d=smax(o,-ell(a,(0,.166,-.195),(.214*W,.184*el,.300)),.004); d=smax(d,.0025-a[:,0],.004); d=smax(d,.168-.03*step(-.1,-.4,a[:,2])-a[:,1],.006); d=smax(d,a[:,2]-.030+.9*np.maximum(0,.05-a[:,0])*0,.006); d=smax(d,-(a[:,2]+.485),.01)
            d=smin(d,smax(cap(a,(.232*W,.180,-.05),(.200*W,.165,-.36),.010),-(a[:,1]-.150),.004),.010)
            if shell_cut: d=shell_cut(p,d,m)
            if relief is not None: d=d-relief(p)
            return d
        def sp(p,n,k,m=m):
            a=p*[m,1,1]; t=np.arctan2(a[:,0]/W,(a[:,1]-.13)/el); gr=step(.35,.05,np.abs(np.sin(t*stri))); inn=((n*(p-A([0,.17,-.195]))).sum(1)<0); r=mix(c2,c1,np.clip(.55+.5*n[:,1]+.7*nz(p,9,1),0,1)); r=mix(r,sheen,step(.35,1.0,.75*n[:,1]+.45*n[:,2]+.35*nz(p,5,4))*.72); r=mix(r,c2,gr*.75); r=mix(r,sheen,step(.016,.006,a[:,0])*.35); r=mix(r,'#8c7a5e',step(.30,.55,nz(p,17,6))*step(.27,.18,p[:,1])*.45); g=np.where(inn,.2,.80-.4*gr); r=np.where(inn[:,None],mix(c2,belly,.35+.4*nz(p,20)),r); e=0*t
            if over: r,g,e=over(p,n,k,r,g,'shell_'+('l' if m>0 else 'r')); 
            o=lit(p,n,k,r,g); return o[0],o[1],np.maximum(o[2]*.9,e)
        q.part('shell_'+s,sh,(-.02 if m>0 else -.30*W,.10,-.54),(.30*W if m>0 else .02,.42*el,.06),.0065,330,sp,rigid='shell_'+s,flesh=False,bump=lambda p:.0014*fbm(p*60,2))
    # eyes: black beads that mirror the lamp above them
    for m,s in ((1,'l'),(-1,'r')):
        e=A([m*.104*hd,.198,.318]); L=unit(A([m*.75,.35,.75]))
        q.mesh('eye_'+s,sphere('x',.031*hd,10,8).move(e[0],e[1]-.031*hd,e[2]),lambda p,n,k,i=(0 if m>0 else 1): (mix(mix('#16090a','#4a1712',step(.1,.4,worley(p*170)[0])*.8),glow[0] if i not in dead else '#6d675a',step(.62,.80,n@unit([0,.80,.60]))*step(.985,.93,n@unit([0,.80,.60]))),.97,step(.62,.80,n@unit([0,.80,.60]))*(.45 if i not in dead else 0)),rigid='head',dens=2.,shade=.4)
    # mandibles
    for s,m in (('l',1),('r',-1)):
        o=A([m*.052*hd,.160,.335]); P_=[o-[0,-.004,.03],o+[m*.022*jawL,0,.035*jawL],o+[m*.034*jawL,-.004,.085*jawL],o+[m*.014*jawL,-.010,.135*jawL],o+[-m*.030*min(jawL,1.3),-.008,.162*jawL]]
        M=tube('x',spline(P_,9),A([.026,.026,.025,.0235,.0215,.018,.0135,.0085,.0012])*jawT,6); M+=spikes([(o+[m*.030*jawL,-.004,.070*jawL],o+[-m*.012,-.006,.085*jawL],.014*jawT),(o+[m*.022*jawL,-.008,.112*jawL],o+[-m*.016,-.010,.122*jawL],.010*jawT)])
        q.mesh('mand_'+s,M,lambda p,n,k:(mix(mix('#1b0c0a',c1,.35+nz(p,20)),mix('#c08a4a','#e8d6a0',.5+nz(p,50)),step(.335+.105*jawL,.335+.165*jawL,p[:,2]+.02*nz(p,40))*.8)*(1-.5*step(.2,.5,nz(p,28,3)))[:,None]+A([.10,.02,.01])*step(.1,.4,nz(p,24,9))[:,None],.85),rigid='mand_'+s,dens=1.4)
        if s in antlost: continue
        a,b=A([m*.088*hd,.215,.335]),A([m*.215,.335,.435]); pa=spline([a-(b-a)*.12,a+[m*.05,.03,.02],a+(b-a)*.55+[0,.05,.0],b],8); M=tube('x',pa,[.011,.009,.0075,.008,.0065,.007,.006,.006],5)
        if ant=='club': M+=sum([tube('x',[pa[-1]+[0,0,.0],pa[-1]+A([m*.030,.004+.018*j,.022-.012*j]),pa[-1]+A([m*.058,.0+.030*j,.030-.022*j])],[.006,.012,.004],4) for j in (-1,0,1)],Mesh())
        if ant=='feather':
            for j in range(3,8):
                for k_ in (-1,1): M+=spike(pa[j],pa[j]+A([m*.018,.052*k_*(1.15-.09*j),.022]),.0058,3)
        q.mesh('ant_'+s,M,lambda p,n,k:(mix('#2a120c',sheen,.3+nz(p,30)),.5),bones=['head','ant_'+s],p=4,dens=.8)
    # legs with spurs and hooks
    for n,m,i,R,K,An,T in legs:
        L=lambda a,b,u:a+(b-a)*u; sd=unit(np.cross(K-R,An-K)); o2=unit(np.cross(sd,An-K)); o2=o2 if o2@(K-R)>0 else -o2
        q.mesh(n,tube('x',[L(R,K,-.05),L(R,K,.2),L(R,K,.55),L(R,K,.88),K+o2*.004,L(K,An,.12),L(K,An,.5),L(K,An,.88),An,L(An,T,.25),L(An,T,.45),L(An,T,.8),T],A([.028,.032,.036,.024,.026,.020,.021,.025,.016,.018,.011,.014,.006])*(1.15 if i==1 else 1.),6),lambda p,n_,k,K=K,An=An:(mix(mix(leg,c2,np.clip(.4+1.2*nz(p,14),0,1)),sheen,np.maximum(step(.035,.012,np.linalg.norm(p-K,axis=1)),step(.040,.014,np.linalg.norm(p-An,axis=1)))*.55+.25*step(.4,.9,n_[:,1])),.6),bones=[n+'a',n+'b',n+'c'],flesh=True,p=8,dens=.85)
        sp_=[(L(K,An,u),L(K,An,u)+unit(o2*.8+unit(An-K)*.8)*.040,.0105) for u in (.45,.72,.92)]+[(L(K,An,.92),L(K,An,.92)-o2*.030+unit(An-K)*.025,.009)]+[(L(An,T,.9),T+sd*h*.022+unit((T-R)*[1,0,1])*.020+[0,.004,0],.007) for h in (-1,1)]
        q.mesh(n+'_spurs',spikes(sp_,3),lambda p,n_,k:(mix('#0e0708','#6d4326',.4+nz(p,40)),.6),bones=[n+'a',n+'b',n+'c'],p=8,dens=.5)
    a,b=A([.022,.140,.372]),A([.024,.045,.385]); M=tube('x',[a,a+(b-a)*.35,a+(b-a)*.7,b],[.010,.0045,.0040,.0085],5)+tube('x',[a+[-.050,.0,-.01],a+[-.052,-.035,-.005],a+[-.050,-.060,0]],[.008,.003,.006],4); q.mesh('drool',M,lambda p,n,k:(mix('#a9b04a','#7a2a1c',.35+nz(p,30)),1.),bones=['head','drool'],p=4,dens=.6)
    if extra: extra(c,q,legs)
    for n,m,i,*_ in legs: c.cut(n,n+'a',.16,r=.8)
    c.cut('head','head',.02); c.cut('abdomen','abdomen',.18); c.cut('shell_l','shell_l',.05,kind=c.gore,r=.5); c.cut('shell_r','shell_r',.05,r=.5)
    # ---- clips
    TRI={n:(0. if (i+(m<0))%2 else .5) for n,m,i,*_ in legs}
    def mand(P,o):
        for s,m in (('l',1),('r',-1)): P.rot('mand_'+s,0,m*o,0)
    def shells(P,o):
        for s,m in (('l',1),('r',-1)): P.rot('shell_'+s,-.62*o,-m*.55*o,-m*.42*o)
    def base(P,t): P.move('hips',0,(-.02*st['low']+.006*wave(t*.6))*S,0); P.rot('head',5*wave(t*.3)+st['droop'],7*wave(t*.21),0); P.rot('abdomen',2.5*wave(t*.6,.2)); mand(P,4+4*wave(t*.8)*st['shake']); shells(P,2+2*wave(t*.6)); st['limp'] and P.rot('hips',0,0,st['limp']*5)
    def idle(P,t,u): base(P,t*5/3.333/1.5); a=max(0,wave(t/5*2))*st['shake']; plant(P,{'leg_l1':(0,.05*S*a,.03*S*a)})
    clip(c,'idle',5.,idle,loop=True)
    def go(sl,li,bo):
        def f(P,t,u): base(P,u); P.move('hips',0,.010*S*bo*st['bob']*wave(u*2),0); P.rot('hips',2*wave(u*2,.1),3.5*st['bob']*wave(u),3*st['bob']*wave(u,.25)); gait(P,u,TRI,sl*S,li*S,duty=.56,roll=0); st['limp'] and P.foot('leg_r3',-.02*S,.09*S+.02*S*wave(u),-.05*S)
        return f
    w_=.8/st['step']; clip(c,'walk',w_,go(.20,.07,1),loop=True,speed=.20*S/(.56*w_),events={'step':.1}); clip(c,'run',w_*.5,go(.27,.09,1.8),loop=True,speed=.27*S/(.28*w_),events={'step':.05})
    K=lambda hp=(0,0,0),ro=(0,0,0),hd=(0,0,0),mo=0,sh=0,f1=(0,0,0),f2=None:{'hips@':tuple(v*S for v in hp),'hips':ro,'head':hd,'mand_l':(0,mo,0),'mand_r':(0,-mo,0),'shell_l':(-.62*sh,-.55*sh,-.42*sh),'shell_r':(-.62*sh,.55*sh,.42*sh),**{n+'>':(0,0,0) for n,_,i,*_ in legs if i>1},'leg_l1>':tuple(v*S for v in f1),'leg_r1>':tuple(v*S*w for v,w in zip(f2 or f1,(1 if f2 else -1,1,1)))}
    clip(c,'atk1',1.,lambda P,t,u:seq(P,t,[(0,K()),(.38,K((0,-.03,-.13),(-7,0,0),(-14,0,0),34,16)),(.50,K((0,.01,.19),(3,0,0),(10,0,0),42,6,(0,.02,.14)),'snap'),(.58,K((0,-.01,.19),(5,0,0),(16,0,0),-14,6,(0,0,.14)),'snap'),(1.,K())]),events={'hit':.54})
    clip(c,'atk2',1.2,lambda P,t,u:seq(P,t,[(0,K()),(.45,K((0,.07,-.08),(-34,0,0),(6,0,0),26,42,(.10,.30,.02))),(.60,K((0,-.02,.14),(12,0,0),(10,0,0),8,8,(.03,0,.16)),'snap'),(.80,K((0,-.02,.13),(10,0,0),(-26,0,0),20,4,(.03,0,.16))),(1.2,K())]),events={'hit':.58})
    def dance(P,t,u):
        k=ease(t/.5)*(1-ease((t-5.3)/.7)); b=t*1.5; sw=wave(b/2); P.move('hips',.075*S*sw*k,(.055+.02*abs(wave(b)))*S*k,0); P.rot('hips',-15*k,14*sw*k,-7*sw*k); P.rot('abdomen',-16*k+9*k*wave(b*2),20*k*wave(b,.25)); P.rot('head',10*k,-22*sw*k,14*sw*k); mand(P,18*k*(1+wave(b*2))); shells(P,(26+22*wave(b))*k)
        o={n:(0,.05*S*k*max(0,wave(b/2,.0 if m>0 else .5)),0) for n,m,i,*_ in legs}; o['leg_l1']=(.05*S*k,(.24+.10*wave(b))*S*k,.06*S*k); o['leg_r1']=(-.05*S*k,(.24+.10*wave(b,.5))*S*k,.06*S*k); plant(P,o)
    clip(c,'sig_dance',6.,dance,loop=True)
    react(c,lambda P,t:base(P,t))
    def die(P,t,u):
        if st['die']=='flat': k=ease(t/.35); f=ease((t-.3)/.5); P.move('hips',.02*S*f,-.095*S*f+.03*S*k*(1-f),0); P.rot('hips',0,8*f,7*f); P.rot('head',26*f,14*f,10*f); mand(P,30*f); shells(P,18*f+26*k*(1-f)); plant(P,{n:(m*.13*S*f,0,(.10 if i==1 else -.10 if i==3 else 0)*S*f) for n,m,i,*_ in legs}); return
        r=ease((t-.12)/.42); f=ease((t-.5)/.8); tw=wave(t*6)*.12*step(.55,.75,t)*step(2.,1.2,t); P.move('hips',.08*S*r,.30*S*math.sin(math.pi*min(1,t/.56))-(.19-.215*el)*S*r*0+(.215*el-.19)*S*r*.6,0); P.rot('hips',-6*(1-r)*ease(t/.1),0,172*r); P.rot('head',20*r-30*f); mand(P,30*r-20*f); shells(P,10*r)
        plant(P) if r<=.02 else tuck(P,min(1,.35+.65*f+tw),reach=.9-.75*f+tw,down=(.05+.10*f)*S,curl=40*f)
    clip(c,'die',2.,die); own=st.get('own')
    if own: own(c,S,K,base,shells,mand,legs)
    return c
def beetle_ember():
    """the handsome one: stag jaws, a shell that cracks like cooling lava"""
    def ov(p,n,k,r,g,w):
        if w=='body': a=step(.0,.4,n[:,1])*step(-.02,.04,p[:,2])*step(.24,.20,p[:,2])
        else: a=step(-.1,.2,(n*(p-A([0,.17,-.195]))).sum(1))
        f1,f2,_=worley(p*A([15,15,9])+.35*noise3(p*20)[:,None]); cr=step(.075,.015,f2-f1)*a*step(-.35,.15,nz(p,5,2)); r=mix(r,'#160606',step(.17,.07,f2-f1)*a*.7); return mix(r,'#ff6a14',cr),g,cr*.85
    def tail(c,q,legs):
        q.mesh('supper',tube('x',spline([(-.030,.150,.440),(.02,.150,.462),(.075,.120,.470),(.115,.060,.455),(.105,.012,.475),(.135,.008,.505)],9),[.020,.021,.020,.0175,.015,.012,.009,.006,.002],6),lambda p,n,k:(mix(c_scales(p,n,'#5f7d58','#26331f',.012),'#8a1f1a',step(.0,-.02,p[:,0]+.01)),.5),rigid='head',dens=1.1)
    def own(c,S,K,base,shells,mand,legs): clip(c,'sig_flare',2.,lambda P,t,u:seq(P,t,[(0,K()),(.5,{**K((0,.04,.02),(22,0,0),(-34,0,0),20,30),'abdomen':(-26,0,0)}),(1.4,{**K((0,.05,.03),(24,0,0),(-36,0,0),34,46),'abdomen':(-34,8,0)}),(2.,K())]))
    return beetle('beetle_ember','Ember Bill',6,'Fire beetle, the handsome one. The lava lines on his shell are real. He was in the middle of a lizard.',S=.86,c1='#4d100c',c2='#0f0506',sheen='#a33a1c',jawL=1.75,jawT=1.15,over=ov,extra=tail,sty=dict(own=own))
ALL=[crab_spider,beetle_ember]
