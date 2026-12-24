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
def react(c,hip,feet=plant,amp=1.,dur=.42,tail=None):
    """hit_l, hit_r, stagger for anything that does not stand on two legs"""
    H=c.H
    for n,m in (('hit_l',1),('hit_r',-1)):
        def f(P,t,u,m=m): k=snap(u/.18)*(1-ease((u-.18)/.82))*amp; hip(P,0); P.move('hips',-m*.09*H*k,-.06*H*k,-.08*H*k); P.rot('hips',-3*k,m*9*k,m*13*k); P.rot('head',12*k,m*26*k,m*8*k); tail and P.rot(tail,5*k,-m*16*k,-m*8*k); feet(P)
        clip(c,n,dur,f)
    def s(P,t,u): k=ease(u/.2)*(1-ease((u-.72)/.28)); w=wave(t*2.1); hip(P,0); P.move('hips',.07*H*w*k,-.14*H*k,-.16*H*k); P.rot('hips',-9*k,9*w*k,10*w*k); P.rot('head',18*k*wave(t*1.6),24*w*k,0); tail and P.rot(tail,12*k,-16*w*k,-9*w*k); feet(P)
    clip(c,'stagger',1.2,s)
def T_(p,n,name,size,lo=.35,hi=1.8):
    """grain of a photo as a factor round 1"""
    l=lum(photo(p,n,name,size)); return np.clip(l/(l.mean()+1e-6),lo,hi)[:,None]
def rows(v): v=A(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def on_skin(f,c0,D,R=.4,N=100):
    """shoot from outside at an sdf: surface points and normals"""
    D=rows(A(D,float)); c0=np.broadcast_to(A(c0,float),D.shape); ts=np.linspace(R,0,N); d=f((c0[:,None]+D[:,None]*ts[None,:,None]).reshape(-1,3)).reshape(len(D),N); i=np.maximum(1,np.argmax(d<0,axis=1)); j=np.arange(len(D)); a,b=d[j,i-1],d[j,i]; t=ts[i-1]+(ts[i]-ts[i-1])*np.clip(a/(a-b+1e-9),0,1); P=c0+D*t[:,None]; h=.003
    return P,rows(np.stack([f(P+h*e)-f(P-h*e) for e in np.eye(3)],1)+1e-9)
def hairs(P,N,L,r=.0012,lean=(0,0,0),jit=.25,seed=0):
    """many thin bristles as one mesh, three triangles each"""
    g=np.random.default_rng(seed); P,N=np.atleast_2d(P),np.atleast_2d(N); m=len(P); L=np.broadcast_to(L,(m,)); D=rows(N+A(lean,float)+g.normal(0,jit,(m,3))); X=rows(np.cross(D,A([.31,.77,.55]))); Y=np.cross(D,X); r=np.broadcast_to(r,(m,))[:,None]; B=P-D*r*1.5
    V=np.stack([B+X*r,B+(-.5*X+.87*Y)*r,B+(-.5*X-.87*Y)*r,P+D*L[:,None]],1).reshape(-1,3); F=(np.arange(m)[:,None,None]*4+A([[0,1,3],[1,2,3],[2,0,3]])).reshape(-1,3); return Mesh().add('x',V,F,np.zeros((len(V),2)))
def glasseye(M,pos,r,seg=12): M+=sphere('x',r,seg,max(6,seg*2//3)).move(pos[0],pos[1]-r,pos[2]); return M
def beads(core,deep,rim='#050102',glow=.8,look=(0,.1,1),up=(-.35,.62,.70)):
    """paint for small wet animal eyes: black glass, light burning deep inside and low, hard highlight"""
    L=unit(look); lo=unit(A(look,float)+[0,-.55,.0])
    def f(p,n,k): v=n@L; c=step(.62,1.,n@lo)*step(.1,.5,v); r=mix(mix(rim,deep,step(.05,.85,v)*(.55+.45*step(.2,-.5,n[:,1]))),core,c**1.5); h=np.maximum(step(.962,.985,n@unit(up)),.35*step(.975,.99,n@unit([.5,-.1,.8]))); return mix(r,'#fff2e4',h),.97,np.clip(glow*(c+.22*step(.3,.8,v))+.5*h,0,1)
    return f
# ------------------------------------------------------------------ crab spider
# book: giant crab spider, SPINDLY, 5 ft long, colour of the cave stone, red eyes glinting in the dark, waits above an arch and drops, speaks Common without understanding it, shrieks about sucking out innards, poison bite
# ours: a very old female: flat stony body with lichen on it, bristles, a silk purse under the tail with somebody small in it
def crab_spider():
    c=Creature('crab_spider','Old Mother Chalk','beasts','a14',8,gore='ichor',note='Giant crab spider the colour of the cave wall. Talks with her mandibles, politely, about eating you. Hangs a purse of silk under her tail.',mass=24,tex=2048)
    c.H=.66; c.bone('hips',None,(0,.345,-.03),(0,.355,.09),.10); c.bone('head','hips',(0,.352,.10),(0,.350,.255),.075); c.bone('abdomen','hips',(0,.365,-.075),(0,.425,-.40),.13); c.bone('purse','abdomen',(0,.375,-.415),(0,.215,-.455),.05,spring=(.10,.10,1.),skin=False)
    for s,m in (('l',1),('r',-1)): c.bone('mand_'+s,'head',(m*.027,.338,.232),(m*.036,.245,.288),.03,skin=False); c.bone('palp_'+s,'head',(m*.066,.330,.205),(m*.118,.300,.300),.02,skin=False)
    # legs: root angle, knee (angle, reach, height), ankle, tip. The two front pairs are long and curl forward like a crab's
    G={1:((34,.095),(50,.36,.640),(30,.66,.300),(26,.830,0)),2:((64,.110),(68,.37,.610),(53,.66,.270),(50,.790,0)),3:((101,.110),(101,.27,.540),(98,.47,.210),(97,.570,0)),4:((138,.105),(141,.31,.570),(144,.55,.230),(145,.670,0))}; legs=[]
    for s,m in (('l',1),('r',-1)):
        for i,(r,k,a,t) in G.items():
            X=lambda g,d,y: A([m*d*math.sin(math.radians(g)),y,.045+d*math.cos(math.radians(g))]); n=f'leg_{s}{i}'; R,K,An,T=X(r[0],r[1],.335),X(*k),X(*a),X(*t); legs.append((n,m,i,R,K,An,T))
            c.bone(n+'a','hips',R,K,.022,skin=False); c.bone(n+'b',n+'a',K,An,.02,skin=False); c.bone(n+'c',n+'b',An,T,.014,skin=False); c.limb(n,n+'a',n+'b',n+'c')
    EY=(((.029,.384,.236),.0195),((.066,.394,.202),.0165),((.022,.424,.196),.0100),((.062,.430,.158),.0115))
    def sk(p):
        q=sym(p); z=p[:,2]; d=ell(q,(0,.352,.035),(.116,.058,.118)); d=smin(d,ell(q,(0,.366,.045),(.082,.064,.090)),.03); d=smin(d,ell(q,(0,.366,.155),(.078,.056,.082)),.035)             # flat thorax, raised head
        for a in (25,62,98,135): u=A([math.sin(math.radians(a)),0,math.cos(math.radians(a))]); d=smax(d,-cap(q,A([0,.436,.03])+u*.022,A([0,.392,.03])+u*.108,.0065),.012)                       # grooves run from the middle to each leg
        d=smax(d,-cap(q,(0,.436,.045),(0,.428,.005),.007),.012); d=smax(d,-cap(q,(.086,.400,.128),(.030,.432,.078),.0055),.012)
        for n,m,i,R,K,An,T in legs[:4]:                                                                                                                                                     # hip joints, each a separate knuckle
            v=unit(K-R); o=A([R[0]*.55,.326,.045+(R[2]-.045)*.62]); d=smin(d,cap(q,o,R-v*.004,.027,.025),.006); d=smin(d,sd_sphere(q,R+v*.012,.0245),.004)
        d=smin(d,ell(q,(0,.312,.03),(.062,.030,.085)),.012)
        for e,r in EY: d=smin(d,sd_sphere(q,A(e)-[0,.0,.010],r*1.28),.012)
        for e,r in EY: d=smax(d,-sd_sphere(q,A(e)+[0,0,.004],r*1.02),.003)
        a=ell(q,(0,.392,-.165),(.112,.074,.105)); a=smin(a,ell(q,(0,.408,-.290),(.200,.092,.135)),.05); a=smin(a,ell(q,(.148,.440,-.312),(.060,.046,.066)),.03)                                 # wide flat abdomen with bark-like humps
        for v,r in (((.108,.484,-.215),.030),((.050,.500,-.262),.026),((.128,.470,-.375),.032),((.050,.482,-.385),.028),((.190,.424,-.268),.026)): a=smin(a,cap(q,A(v)-[0,.02,0],A(v)+[r*.25,r*.35,-r*.3],r,r*.35),.018)
        a=a+.0075*np.exp(-((((-z-.12)%.047)-.0235)/.0062)**2)*step(.31,.40,p[:,1])*step(-.10,-.16,z)*(1+.6*noise3(p*20)); a=a+.005*np.exp(-((((q[:,0]+.35*(p[:,1]-.40))%.034)-.017)/.0045)**2)*step(.43,.36,p[:,1])*step(-.12,-.2,z)
        a=smin(a,cap(q,(0,.386,-.395),(0,.372,-.442),.034,.017),.02); a=smin(a,cap(q,(.020,.378,-.41),(.031,.358,-.462),.0125,.0055),.005); a=smin(a,cap(q,(.010,.398,-.42),(.016,.392,-.462),.009,.004),.005)     # spinnerets
        d=smin(d,a,.010); d=smin(d,cap(q,(0,.36,-.05),(0,.372,-.10),.028,.032),.012); g=step(.30,.41,p[:,1])
        return d-(.0050*np.abs(noise3(p*[34,34,26]))+.0032*noise3(p*85))*g-.0012*noise3(p*150)
    def stone(p,n,k,s=0):
        """the cave wall worn as a skin: big soft patches of cool grey, warm ochre and wet black, lichen rings, moss; the photo gives only the grain"""
        a=.55*T_(p,n,'cave_wall',.42,.55,1.5)+.45*T_(p,n,'leather',.16,.7,1.3); w=nz(p,5,s+3)*1.1+nz(p,15,s+4)*.5; r=mix('#6f6d66','#8d7f66',np.clip(.45+1.3*w,0,1)); r=mix(r,'#33322f',step(.10,.50,nz(p,6.5,s+8)+.3*nz(p,24,s))*.75); l=nz(p,9,s+5); r=mix(r,'#b3ab92',step(.17,.27,l)*step(.55,.40,l)*.75); r=mix(r,'#8d8c78',step(.40,.55,l)*.6); r=mix(r,'#525c2c',step(.12,.42,nz(p,8,s+11))*step(-.1,.6,n[:,1])*.75)
        return r*a*(.80+.32*n[:,1])[:,None]
    EP=A([v for v,_ in EY])
    def pt(p,n,k):
        r=stone(p,n,k); q=sym(p); x=q[:,0]; z=-p[:,2]; y=p[:,1]; top=step(-.15,.35,n[:,1]); un=step(.15,-.55,n[:,1]); r=mix(r,tint(photo(p,n,'leather',.13),'#6e5344',.95),un*.85)
        t=(z-.11)/.27; on=step(0,.12,t)*step(1.1,.9,t)*top; w=.026+.075*np.clip(t,0,1)+.022*np.abs(np.sin(t*math.pi*4))+.02*nz(p,18); r=r*(1-.55*step(.020,-.010,x-w)*on)[:,None]; r=mix(r,tint(photo(p,n,'bone_old',.12),'#b9ad90',.8),step(.020,.004,np.abs(x-w-.006))*on*.55)        # dark leaf with a pale worn edge
        an=np.arctan2(x,p[:,2]-.03); rr=np.hypot(x,p[:,2]-.03); r=r*(1-.45*step(.2,.9,np.cos(an*9+.6))*step(.03,.06,rr)*step(-.09,-.04,p[:,2])*top)[:,None]
        e=np.min([np.linalg.norm(q-v,axis=1)/s for (v,s) in EY],0); r=mix(r,'#1d0c0a',step(2.0,1.2,e)*.9); wet=.16+.5*un*step(0,.4,nz(p,14,6))+.5*step(1.9,1.3,e); return r,np.clip(wet+.25*step(.1,.4,nz(p,9,3)),0,.9)
    c.part('body',sk,(-.25,.24,-.49),(.25,.56,.28),.0046,4000,pt,focus=[(A([0,.38,.19]),.09,5)],bones=['hips','head','abdomen'],dens=1.35,p=8,bump=lambda p:.0012*fbm(p*60,2)+.0010*(1-worley(p*80)[0]))
    E=Mesh(); E2=Mesh()
    for m in (1,-1):
        for j,(v,r) in enumerate(EY): glasseye(E,(m*v[0],v[1],v[2]),r,14 if j<2 else 10)
    c.mesh('eyes',E,beads('#ff2a0c','#7a0803',glow=.85,look=(0,.06,1)),rigid='head',dens=2.2,shade=.3)
    # jaws: two furry bolts of muscle, each with a black folding fang
    hair=lambda p,n,k:(mix('#1c1714','#8d816a',np.clip(.35+.9*nz(p,14)+.3*nz(p,60),0,1)),.25); g=np.random.default_rng(7)
    for s,m in (('l',1),('r',-1)):
        a,b=c.h('mand_'+s),c.t('mand_'+s); d=b-a; X=A([m,0,0]); ax=[a-d*.30-[0,0,.03],a+d*.12+[m*.002,.006,.020],a+d*.55+[m*.005,0,.018],b+[0,.006,.002]]
        f=lambda p,ax=ax,b=b,m=m: smax(smin(chain(p,ax,[.022,.030,.0305,.019],.02),chain(p,[b+[-m*.016,.022,.004],b+[-m*.012,.004,.008]],[.010,.007],.01),.008),-cap(p,b+[-m*.022,.010,.012],b+[m*.010,-.014,.008],.0065),.004)-.0014*noise3(p*120)
        def mp(p,n,k): u=(p[:,1]-.245)/.09; r=stone(p,n,k,2)*[.92,.84,.76]; r=mix(r,'#231a15',step(.75,.05,u)*.85); return r*(.85+.3*nz(p*[1,.2,1],110))[:,None],.12+.25*step(.3,0,u)
        c.part('mand_'+s,f,np.minimum(a,b)-.055,np.maximum(a,b)+.05,.0035,650,mp,rigid='mand_'+s,dens=1.8,bump=lambda p:.0007*fbm(p*[120,40,120],2)); D=g.normal(0,1,(70,3)); D[:,2]+=.6; P,N=on_skin(f,a+d*.45,D,.12); c.mesh('mandhair_'+s,hairs(P,N,g.uniform(.012,.030,len(P)),.0011,lean=(0,-.9,.1),seed=3),hair,rigid='mand_'+s,dens=.6)
        F=tube('x',spline([b+[m*.006,.014,0],b+[m*.013,-.026,.012],b+[-m*.002,-.062,.006],b+[-m*.024,-.090,-.018]],9),[.0125,.0122,.0108,.0092,.0074,.0056,.0038,.0022,.0005],8); F+=spikes([(b+[-m*(.012-.004*i),.022-.012*i,.008],b+[-m*(.029-.004*i),.008-.012*i,.014],.0042) for i in range(3)])
        c.mesh('fang_'+s,F,lambda p,n,k:(mix('#3e0c07','#080505',np.clip(step(.0,-.045,p[:,1]-.245)+.25*nz(p,60),0,1))*T_(p,n,'horn',.05,.6,1.4),.96),rigid='mand_'+s,dens=2.)
        a,b=c.h('palp_'+s),c.t('palp_'+s); path=spline([a-[m*.02,0,.02],a+[m*.035,.050,.040],b+[m*.004,.030,-.01],b+[-m*.018,-.030,.022]],13)
        c.mesh('palp_'+s,tube('x',path,[.012,.0125,.0125,.0095,.0112,.0100,.0080,.0105,.0100,.0085,.0125,.0125,.003],8),lambda p,n,k:(stone(p,n,k,2)*[.85,.8,.75],.3),rigid='palp_'+s,flesh=True,dens=1.4,bump=lambda p:.0006*fbm(p*100,2)); i=g.integers(2,13,46); th=g.normal(0,1,(46,3)); c.mesh('palphair_'+s,hairs(path[i]+rows(th)*.008,rows(th),g.uniform(.010,.022,46),.0009,lean=(0,-.3,.6),seed=5),hair,rigid='palp_'+s,dens=.5)
    # legs: thigh, short knee-piece, shin, long foot, padded toe with two claws; bare dark skin in every joint
    for n,m,i,R,K,An,T in legs:
        f=1.18 if i<3 else 1.; sd=unit(np.cross(K-R,An-K)); up=unit(np.cross(sd,K-R)); up=up if up[1]>0 else -up; o2=unit(np.cross(sd,An-K)); o2=o2 if o2@(K-R)>0 else -o2; L=lambda a,b,u,o=0.,v=up: a+(b-a)*u+v*o
        S1=[(-.02,.0195,0),(.05,.0225,.002),(.16,.0205,.006),(.36,.0225,.012),(.60,.0205,.013),(.80,.0165,.009),(.90,.0160,.006),(.955,.0125,.003)]; S2=[(.0,.0128,.004),(.035,.0165,.009),(.085,.0170,.010),(.13,.0120,.004),(.17,.0150,.006),(.34,.0168,.010),(.60,.0140,.010),(.84,.0112,.006),(.93,.0120,.003),(.97,.0086,.0)]; S3=[(.0,.0090,0),(.05,.0112,.002),(.30,.0092,.004),(.62,.0078,.004),(.76,.0086,.002),(.79,.0060,0),(.83,.0080,0),(.95,.0074,0),(1.,.0030,0)]
        pth=[L(R,K,u,o) for u,_,o in S1]+[L(K,An,u,o,o2) for u,_,o in S2]+[L(An,T,u,o,o2) for u,_,o in S3]; rad=A([r for S_ in (S1,S2,S3) for _,r,_ in S_])*f; JT=[R,L(R,K,.965),L(K,An,.0),L(K,An,.13,.004,o2),L(K,An,.98),An,L(An,T,.79)]; L1,L2,L3=np.linalg.norm(K-R),np.linalg.norm(An-K),np.linalg.norm(T-An)
        def lp(p,n_,k,R=R,K=K,An=An,T=T,i=i,JT=JT,L1=L1,L2=L2,L3=L3,o2=o2):
            b=unit(An-K); e=unit(T-An); a=unit(K-R); s2=step(0,.03,(p-K)@b); s=((p-R)@a)*(1-s2)+(L1+(p-K)@b)*s2; r=stone(p,n_,k,i); r=r*(1-.62*step(-.1,.6,np.sin(s*33+i)+1.0*nz(p,22,i)))[:,None]; j=np.min([np.linalg.norm(p-v,axis=1) for v in JT],0); r=mix(r,tint(photo(p,n_,'leather',.06),'#7d5140',.9),step(.019,.009,j)*.85); r=mix(r,tint(photo(p,n_,'bone_old',.10),'#b3a88c',.8),step(.036,.026,j)*step(.018,.024,j)*.45); r=mix(r,'#15100d',step(L3*.45,L3*.95,(p-An)@e)*.85); return r*(.85+.25*np.clip(n_@o2,-1,1))[:,None],np.clip(.22+.5*step(.02,.01,j)+.3*step(.1,.4,nz(p,12,i)),0,.8)
        c.mesh(n,tube('x',pth,rad,8),lp,bones=[n+'a',n+'b',n+'c'],flesh=True,p=8,dens=1.05,bump=lambda p:.0006*fbm(p*90,2))
        S=[]; inn=unit(A([-m,0,.0])+A([0,0,.6])) if i<3 else unit(A([-m,0,0])); inn=inn-unit(An-K)*(inn@unit(An-K)); q=np.random.default_rng(i)
        if i<3:
            for u in np.linspace(.24,.92,8): w=L(K,An,u,.004,o2); S.append((w,w+unit(inn*.9-o2*.5+unit(An-K)*.5)*(.036+.014*q.random()),.0042))
            for u in (.12,.28,.44,.60): w=L(An,T,u); S.append((w,w+unit(inn-o2*.3+unit(T-An)*.6)*.028,.0032))
        for h_ in (-1,1): S.append((L(An,T,.95),T+sd*h_*.011+unit(T-R)*[1,0,1]*.016,.0040,(0,.006,0)))
        B=lambda p,n_,k:(mix('#0f0b0a','#4c3c30',.35+nz(p,50)),.7); c.mesh(n+'_spines',spikes(S,4),B,bones=[n+'a',n+'b',n+'c'],p=8,dens=.5)
        Q=[];V=[];cu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A(pth),axis=0),axis=1))]; sp=A(pth)
        for u in q.uniform(.03,.97,42)*cu[-1]: j=min(len(cu)-2,np.searchsorted(cu,u)-1); w=(u-cu[j])/(cu[j+1]-cu[j]); x=sp[j]*(1-w)+sp[j+1]*w; dv=unit(sp[j+1]-sp[j]); o=q.normal(0,1,3); o=unit(o-dv*(o@dv)); Q.append(x+o*(rad[j]*(1-w)+rad[j+1]*w)*.9); V.append(unit(o+dv*.75))
        c.mesh(n+'_hair',hairs(Q,V,q.uniform(.014,.032,len(Q)),.0013,jit=.12,seed=i),hair,bones=[n+'a',n+'b',n+'c'],p=8,dens=.45)
    # bristles of the body, and the purse: a silk bag with somebody small in it
    D=g.normal(0,1,(230,3)); D[:,1]=np.abs(D[:,1])*.8-.15; P,N=on_skin(sk,(0,.40,-.27),D,.30); D2=g.normal(0,1,(100,3)); D2[:,1]=np.abs(D2[:,1])+.1; P2,N2=on_skin(sk,(0,.36,.09),D2,.22); ok=np.min([np.linalg.norm(sym(P2)-v,axis=1)/s for v,s in EY],0)>1.5; P2,N2=P2[ok],N2[ok]
    c.mesh('bristles',hairs(np.r_[P,P2],np.r_[N,N2],np.r_[g.uniform(.010,.034,len(P)),g.uniform(.008,.020,len(P2))],.0011,lean=(0,.1,-.5),seed=9),hair,bones=['abdomen','hips','head'],p=8,dens=.45)
    a=c.h('purse'); b=c.t('purse'); v=unit(b-a); pu=lambda p:smin(chain(p,[a+[0,.01,.01],a+(b-a)*.25,a+(b-a)*.52,a+(b-a)*.76,b-[0,.004,0]],[.004,.009,.036,.044,.016],.02),ell(p,a+(b-a)*.72+[.018,0,.012],(.032,.036,.034)),.02)-.0026*np.abs(np.sin((p@A([.8,2.2,.5]))*85+7*noise3(p*18)))-.0026*np.abs(np.sin((p@A([-1.4,1.3,.9]))*85+7*noise3(p*15+4)))
    def pp(p,n,k): w=T_(p,n,'cloth_linen',.07); th=np.abs(np.sin((p@A([.9,2.0,.6]))*210+7*nz(p,14)))**4+np.abs(np.sin((p@A([-1.3,1.2,.9]))*190+7*nz(p,12,4)))**4+np.abs(np.sin((p@A([1.5,.9,-1.]))*170+7*nz(p,13,8)))**4; r=mix('#6f6857','#b9b29c',np.clip(.1+.45*th,0,1))*w; r=mix(r,'#3a3428',step(-.05,.4,nz(p,9,2))*.6); r=mix(r,'#4c1812',step(.10,.40,nz(p,17,6)-.2*k.up)*.85); return mix(r,'#2b2620',np.clip(-k.cav*1.4,0,.7)),.35
    c.part('purse',pu,np.minimum(a,b)-.07,np.maximum(a,b)+.07,.004,700,pp,rigid='purse',flesh=False,dens=1.2,bump=lambda p:.0010*np.abs(np.sin((p@A([.9,2.0,.6]))*210+7*nz(p,14)))+.0010*np.abs(np.sin((p@A([-1.3,1.2,.9]))*190+7*nz(p,12,4))))
    h=a+(b-a)*.80; M=Mesh()
    for j,(x,y) in enumerate(((-.018,-.002),(-.006,.005),(.006,.004),(.017,-.004))): M+=tube('x',[h+[x*.8,.0,-.025],h+[x*1.1,.004+y,-.052],h+[x*1.25,-.002+y,-.066],h+[x*1.3,-.020+y,-.074],h+[x*1.25,-.028+y,-.072]],[.0062,.0060,.0062,.0048,.0020],7)
    c.mesh('fingers',M,lambda p,n,k:(mix(tint(photo(p,n,'leather',.05),'#a98468',.9),'#2c2018',step(h[1]-.022,h[1]-.030,p[:,1])*.7+.4*np.clip(nz(p,60),0,1)),.35),rigid='purse',dens=1.6)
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
    def __init__(s,c,S): s.c,s.S=c,S; c.S_=S
    def bone(s,n,p,a,b,r,**k): s.c.bone(n,p,A(a,float)*s.S,A(b,float)*s.S,r*s.S,**k)
    def part(s,n,f,lo,hi,res,tris,paint,focus=(),bump=None,**k): S=s.S; s.c.part(n,lambda p:S*f(p/S),A(lo)*S,A(hi)*S,res*S,tris,lambda p,n_,q:paint(p/S,n_,q),focus=[(A(a)*S,b*S,w) for a,b,w in focus],bump=None if bump is None else (lambda p:S*bump(p/S)),**k)
    def mesh(s,n,m,paint,bump=None,**k): S=s.S; s.c.mesh(n,m.scale(S),lambda p,n_,q:paint(p/S,n_,q),bump=None if bump is None else (lambda p:S*bump(p/S)),**k)
def beetle(id,name,hp,note,S=.85,W=1.,hd=1.,el=1.,pr=1.,c1='#4a1410',c2='#120608',sheen='#c2562a',belly='#8a5a30',leg='#2a1410',glow=('#ff8a1e','#ffe9a0','#b52a06'),dead=(),horn=None,jawL=1.,jawT=1.,ant='club',antlost=(),stri=17,over=None,shell_cut=None,extra=None,sty={},tex=1024,relief=None,tris=1700):
    """book: giant fire beetle, 2.5 ft long, EXACTLY three glowing glands (two above the eyes, one on the abdomen), crushing jaws, clicking. Ours: real ground-beetle plates, pitted grooves in the wing cases, saw-edged shins, horn worn pale at the edges; never glossy"""
    c=Creature(id,name,'beasts','a39',hp,gore='ichor',tex=tex,note=note,mass=45*S**3/.6); q=Scaled(c,S); c.H=.42*S; st=dict(low=0.,step=1.,bob=1.,limp=0.,shake=1.,die='flip',droop=0.); st.update(sty)
    q.bone('hips',None,(0,.19,-.04),(0,.20,.04),.15); q.bone('chest','hips',(0,.215,.05),(0,.215,.19),.15); q.bone('head','chest',(0,.19,.20),(0,.185,.37),.135); q.bone('abdomen','hips',(0,.18,-.10),(0,.165,-.50),.15)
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
        d=d+.0045*np.exp(-((np.abs(a[:,0])-.150*W*(1-((z-.10)/.16)**2))/.006)**2)*step(.0,.03,z)*step(.24,.21,z)*step(.25,.28,p[:,1]) if horn!='rhino' else d                                                 # groove along the edge of the neck plate
        for z0 in (-.02,-.14): d=d+.006*np.exp(-((z-z0)/.007)**2)*step(.20,.14,p[:,1])                                                                                                                      # plates of the breast
        d=smin(d,chain(a,[(.030*hd,.262,.345),(.052*hd,.258,.318),(.102*hd,.248,.268)],[.010,.0125,.014],.006),.008)                                                                                       # brow plate under the lamps
        for n,m,i,R,K,An,T in legs[:3]: u=unit(K-R); d=smin(d,cap(a,R*A([.55,.90,1]),R+u*.012,.044,.036),.012); d=smin(d,sd_sphere(a,R+u*.026,.0335),.004)                                                    # hip and collar of every leg
        w1,w2,_=worley(p*46); d=d+.0022*np.clip(.42-w1,0,1)*step(.20,.26,p[:,1])*step(-.02,.03,z)*4*.6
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
        d=glands(p); j=step(1.22,1.02,d); w=worley(p*52); v=step(.02,.14,w[1]-w[0]); L=mix(glow[2],glow[0],step(-.35,.35,n[:,1]*.6+n[:,2]*.5*np.sign(p[:,2])+.5*nz(p,20))); L=mix(L,glow[1],step(.45,1.,n[:,1]*.7+n[:,2]*.6*np.sign(p[:,2]))*.7); L=mix(glow[2],L,.35+.65*v); h=np.exp(-np.maximum(d-1.1,0)*1.25)*(1-j); r=mix(r,glow[0],h*.55); r=mix(r,L,j)
        for i in dead: r=mix(r,'#1c1613',step(1.25,1.0,np.linalg.norm(p-(gl+[gt])[i],axis=1)/rg)*(.65+.35*nz(p,60)))
        return r,np.where(j>.5,.7,g),np.clip(j*.50+h*.20,0,1)
    def skin_(p,n,k):
        x=np.abs(p[:,0]); up=step(-.1,.35,n[:,1]); r=mix(c2,c1,np.clip(.45+.55*n[:,1]+.8*nz(p,11,3),0,1)); r=mix(r,sheen,step(.30,.95,n[:,1]*.85+.25*n[:,2]+.3*nz(p,6,9))*.60); r=mix(r,c2,step(.1,.6,nz(p,14,5))*.55); r=r*(.55*T_(p,n,'leather_old',.16,.6,1.45)+.45*T_(p,n,'horn',.14,.6,1.4)); r=mix(r,sheen,step(.05,.35,k.cav)*.45); r=mix(r,'#0b0705',np.clip(-k.cav*1.3,0,.75))
        rim=step(.018,.004,np.abs(ell(sym(p),(0,.19,.105),(.232*W*pr,.050,.128))))*step(.17,.20,p[:,1])*step(-.03,.02,p[:,2]); r=mix(r,sheen,rim*step(.72,.95,x/(.232*W*pr)*1.02)*.8)
        ab=step(-.045,-.075,p[:,2]); wing=ab*step(.0,.4,n[:,1]); bl=mix(belly,mix(belly,c2,A([.8]))[0],step(.45,1.,np.cos(-p[:,2]*2*math.pi/.068+.0))*.75+.35*nz(p,16)); u=np.maximum(ab*(1-wing),step(-.25,-.65,n[:,1])); r=mix(r,bl,u)
        w=worley(p*A([26,26,11])); r=mix(r,mix('#c98a3c','#4a2410',step(.10,.02,w[1]-w[0])),wing*.95); g=.20*(1-.5*u)
        r=mix(r,'#5d6b2a',step(.25,.5,nz(p,22,8))*step(.24,.14,p[:,1])*.5); sl=step(.10,.02,np.linalg.norm(p-A([0,.145,.37]),axis=1)-.03); r=mix(r,'#7f8f3a',sl*step(-.1,.3,nz(p,30,2))*.75); r=mix(r,'#6a1714',sl*step(.1,.4,nz(p,26,7))*.8)
        if over: r,g,e=over(p,n,k,r,g,'body'); o=lit(p,n,k,r,g); return o[0],o[1],np.maximum(o[2],e*.10)
        return lit(p,n,k,r,g)
    q.part('body',bd,(-.30*W,.02,-.60),(.30*W,.58,.52),.0056,tris,skin_,focus=[((0,.21,.30),.13,4)],bones=['hips','chest','head','abdomen'],p=8,dens=1.15,bump=lambda p:.0008*fbm(p*50,2)+(.0022*np.clip(.5-worley(p*62)[0],0,1)))
    def stria(p):                                                                                                                                                              # rows of punched pits, as on a real ground beetle
        th=np.arctan2(np.abs(p[:,0])/W,(p[:,1]-.13)/el)*stri; gv=1-np.abs(np.sin(th))**.5; return .0006*fbm(p*55,2)-.0042*gv-.0030*step(.35,.9,gv)*np.clip(np.sin(p[:,2]*230+2.1*np.floor(th/np.pi+.5)),0,1)
    for s,m in (('l',1),('r',-1)):
        def sh(p,m=m):
            a=p*[m,1,1]; o=ell(a,(0,.170,-.195),(.232*W,.200*el,.318)); th=np.arctan2(a[:,0]/W,(a[:,1]-.13)/el)*stri; gv=1-np.abs(np.sin(th))**.55; ri=.0062*gv+.0050*step(.55,.95,gv)*np.clip(np.sin(a[:,2]*230+2.1*np.floor(th/np.pi+.5)),0,1); o=o+ri*step(.0,.05,a[:,0]-.012); d=smax(o,-ell(a,(0,.166,-.195),(.214*W,.184*el,.300)),.004); d=smax(d,.0025-a[:,0],.004); d=smax(d,.168-.03*step(-.1,-.4,a[:,2])-a[:,1],.006); d=smax(d,a[:,2]-.030+.9*np.maximum(0,.05-a[:,0])*0,.006); d=smax(d,-(a[:,2]+.485),.01)
            d=smin(d,smax(cap(a,(.232*W,.180,-.05),(.200*W,.165,-.36),.010),-(a[:,1]-.150),.004),.010)
            if shell_cut: d=shell_cut(p,d,m)
            if relief is not None: d=d-relief(p)
            return d
        def sp(p,n,k,m=m):
            a=p*[m,1,1]; t=np.arctan2(a[:,0]/W,(a[:,1]-.13)/el); gr=step(.35,.05,np.abs(np.sin(t*stri))); inn=((n*(p-A([0,.17,-.195]))).sum(1)<0); r=mix(c2,c1,np.clip(.55+.5*n[:,1]+.7*nz(p,9,1),0,1)); r=mix(r,sheen,step(.35,1.0,.75*n[:,1]+.45*n[:,2]+.35*nz(p,5,4))*.72); r=mix(r,c2,gr*.75); r=mix(r,sheen,step(.016,.006,a[:,0])*.35); r=mix(r,'#8c7a5e',step(.30,.55,nz(p,17,6))*step(.27,.18,p[:,1])*.45); r=r*(.55*T_(p,n,'leather_old',.16,.6,1.45)+.45*T_(p,n,'horn',.14,.6,1.4)); r=mix(r,mix(sheen,'#b59a72',A([.45]))[0],step(.08,.4,k.cav)*.55); r=mix(r,'#0b0705',np.clip(-k.cav*1.4,0,.8)); r=r*(.72+.42*np.clip(n[:,1],0,1))[:,None]; g=np.where(inn,.1,.24-.1*gr); r=np.where(inn[:,None],mix(c2,belly,.35+.4*nz(p,20)),r); e=0*t
            if over: r,g,e=over(p,n,k,r,g,'shell_'+('l' if m>0 else 'r')); 
            o=lit(p,n,k,r,g); return o[0],o[1],np.maximum(o[2]*.9,e*.10)
        q.part('shell_'+s,sh,(-.02 if m>0 else -.30*W,.10,-.54),(.30*W if m>0 else .02,.42*el,.06),.0048,950,sp,rigid='shell_'+s,flesh=False,dens=1.2,bump=stria)
    # eyes: black beads that mirror the lamp above them
    for m,s in ((1,'l'),(-1,'r')):
        e=A([m*.104*hd,.198,.318]); L=unit(A([m*.75,.35,.75]))
        q.mesh('eye_'+s,sphere('x',.031*hd,8,6).move(e[0],e[1]-.031*hd,e[2]),lambda p,n,k,i=(0 if m>0 else 1): (mix(mix('#0a0606','#2c1512',step(.08,.35,worley(p*170)[0])*.8),mix(glow[2],'#8a7a68',A([.5]))[0],step(.84,.97,n@unit([0,.80,.60]))*.8),.6),rigid='head',dens=2.,shade=.4)
    # mandibles
    for s,m in (('l',1),('r',-1)):
        o=A([m*.052*hd,.160,.335]); P_=[o-[0,-.004,.03],o+[m*.022*jawL,0,.035*jawL],o+[m*.034*jawL,-.004,.085*jawL],o+[m*.014*jawL,-.010,.135*jawL],o+[-m*.030*min(jawL,1.3),-.008,.162*jawL]]
        M=tube('x',spline(P_,9),A([.030,.029,.027,.0245,.0215,.018,.0135,.0085,.0012])*jawT,9); M+=spikes([(o+[m*.030*jawL,-.004,.070*jawL],o+[-m*.012,-.006,.085*jawL],.014*jawT),(o+[m*.022*jawL,-.008,.112*jawL],o+[-m*.016,-.010,.122*jawL],.010*jawT)])
        q.mesh('mand_'+s,M,lambda p,n,k:(mix(mix('#1b0c0a',c1,.35+nz(p,20)),mix('#c08a4a','#e8d6a0',.5+nz(p,50)),step(.335+.105*jawL,.335+.165*jawL,p[:,2]+.02*nz(p,40))*.8)*(1-.5*step(.2,.5,nz(p,28,3)))[:,None]*T_(p,n,'horn',.09,.5,1.5),.35),rigid='mand_'+s,dens=1.4)
        if s in antlost: continue
        a,b=A([m*.088*hd,.215,.335]),A([m*.215,.335,.435]); pa=spline([a-(b-a)*.12,a+[m*.05,.03,.02],a+(b-a)*.55+[0,.05,.0],b],12); M=tube('x',pa,[.012,.0095,.0070,.0088,.0066,.0084,.0062,.0078,.0058,.0072,.0055,.0065],7)
        if ant=='club': M+=sum([tube('x',[pa[-1]+[0,0,.0],pa[-1]+A([m*.030,.004+.018*j,.022-.012*j]),pa[-1]+A([m*.058,.0+.030*j,.030-.022*j])],[.006,.012,.004],4) for j in (-1,0,1)],Mesh())
        if ant=='feather':
            for j in range(4,12):
                for k_ in (-1,1): M+=spike(pa[j],pa[j]+A([m*.018,.052*k_*(1.15-.06*j),.022]),.0050,4)
        q.mesh('ant_'+s,M,lambda p,n,k:(mix('#2a120c',sheen,.3+nz(p,30)),.5),bones=['head','ant_'+s],p=4,dens=.8)
    # legs with spurs and hooks
    for n,m,i,R,K,An,T in legs:
        L=lambda a,b,u:a+(b-a)*u; sd=unit(np.cross(K-R,An-K)); o2=unit(np.cross(sd,An-K)); o2=o2 if o2@(K-R)>0 else -o2
        up=unit(np.cross(sd,K-R)); up=up if up[1]>0 else -up; f=1.18 if i==1 else 1.; pth=[L(R,K,-.06),L(R,K,.06),L(R,K,.12),L(R,K,.30)+up*.004,L(R,K,.55)+up*.006,L(R,K,.80)+up*.002,L(R,K,.93),K+o2*.002,L(K,An,.06),L(K,An,.12),L(K,An,.35),L(K,An,.65),L(K,An,.92),L(K,An,.985),An]; rad=[.024,.026,.020,.031,.034,.026,.017,.0165,.014,.018,.0175,.0205,.0245,.021,.011]
        for u in (.0,.24,.48,.72): pth+=[L(An,T,u+.05),L(An,T,u+.17),L(An,T,u+.235)]; rad+=[.0105,.0135-.004*u,.0075]
        def lp(p,n_,k,K=K,An=An,T=T,o2=o2): j=np.minimum(np.linalg.norm(p-K,axis=1),np.linalg.norm(p-An,axis=1)); r=mix(leg,c2,np.clip(.35+1.1*nz(p,9)+.3*nz(p,30),0,1)); r=mix(r,sheen,step(.2,.9,n_@o2)*.35); r=r*(.5*T_(p,n_,'horn',.10,.5,1.5)+.5*T_(p,n_,'leather_old',.12,.6,1.4)); r=mix(r,'#6b3420',step(.026,.012,j)*.6); r=mix(r,'#4a4022',step(.10,.02,p[:,1])*.55); return r*(.80+.30*n_@o2)[:,None],.16
        q.mesh(n,tube('x',pth,A(rad)*f,8),lp,bones=[n+'a',n+'b',n+'c'],flesh=True,p=8,dens=.95,bump=lambda p:.0007*fbm(p*70,2))
        sp_=[(L(K,An,u),L(K,An,u)+unit(o2*.9+unit(An-K)*.7)*(.020+.022*u),.0085) for u in (.22,.36,.50,.64,.78,.92)]+[(L(K,An,.93)+sd*h*.012,L(K,An,.93)+sd*h*.022+unit(An-K)*.050,.0075) for h in (-1,1)]+[(L(An,T,.95),T+sd*h*.024+unit((T-R)*[1,0,1])*.030+[0,.004,0],.0062,(0,.008,0)) for h in (-1,1)]
        q.mesh(n+'_spurs',spikes(sp_,5),lambda p,n_,k:(mix('#0e0708','#6d4a2c',.35+nz(p,40)),.25),bones=[n+'a',n+'b',n+'c'],p=8,dens=.5); hr=np.random.default_rng(i); HP=A([L(K,An,u) for u in hr.uniform(.1,.95,26)]+[L(R,K,u) for u in hr.uniform(.2,.9,14)]); HN=rows(hr.normal(0,1,(40,3))-o2*.8); q.mesh(n+'_hair',hairs(HP+HN*.014,HN+unit(An-K)*.5,hr.uniform(.016,.034,40),.0013,seed=i),lambda p,n_,k:(mix('#1a0f0a','#8a6238',.4+nz(p,30)),.1),bones=[n+'a',n+'b',n+'c'],p=8,dens=.4)
    a,b=A([.022,.140,.372]),A([.024,.045,.385]); M=tube('x',[a+[0,.012,-.008],a+(b-a)*.12,a+(b-a)*.4,a+(b-a)*.78,a+(b-a)*.90,b],[.012,.0052,.0020,.0018,.0044,.0008],7)+tube('x',[a+[-.050,.012,-.018],a+[-.051,-.006,-.008],a+[-.052,-.030,-.005],a+[-.050,-.052,0],a+[-.050,-.060,0]],[.010,.0042,.0016,.0034,.0006],7); q.mesh('drool',M,lambda p,n,k:(mix('#a9b04a','#7a2a1c',.35+nz(p,30)),1.),bones=['head','drool'],p=4,dens=.6)
    hr=np.random.default_rng(5); D=hr.normal(0,1,(260,3)); D[:,1]=-np.abs(D[:,1])*.6+.25; HP,HN=on_skin(bd,(0,.20,-.10),D*[1,1,1.6],.62); ok=(glands(HP)>1.3)&(HP[:,1]<.23); q.mesh('fringe',hairs(HP[ok],HN[ok],hr.uniform(.012,.030,ok.sum()),.0014,lean=(0,-.4,0),seed=8),lambda p,n,k:(mix('#24140c','#a8783f',.4+nz(p,30)),.1),bones=['hips','chest','head','abdomen'],p=8,dens=.4)                 # rust-coloured hair under the plates
    if extra: extra(c,q,legs)
    for n,m,i,*_ in legs: c.cut(n,n+'a',.16,r=.8)
    c.cut('head','head',.38); c.cut('abdomen','abdomen',.18); c.cut('shell_l','shell_l',.05,kind=c.gore,r=.5); c.cut('shell_r','shell_r',.05,r=.5)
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
    clip(c,'atk2',1.2,lambda P,t,u:seq(P,t,[(0,K()),(.45,K((0,.15,-.06),(-30,0,0),(6,0,0),26,42,(.10,.34,.02))),(.60,K((0,-.02,.14),(12,0,0),(10,0,0),8,8,(.03,0,.16)),'snap'),(.80,K((0,-.02,.13),(10,0,0),(-26,0,0),20,4,(.03,0,.16))),(1.2,K())]),events={'hit':.58})
    def dance(P,t,u):
        k=ease(t/.5)*(1-ease((t-5.3)/.7)); b=t*1.5; sw=wave(b/2); P.move('hips',.075*S*sw*k,(.095+.02*abs(wave(b)))*S*k,0); P.rot('hips',-15*k,14*sw*k,-7*sw*k); P.rot('abdomen',-16*k+9*k*wave(b*2),20*k*wave(b,.25)); P.rot('head',10*k,-22*sw*k,14*sw*k); mand(P,18*k*(1+wave(b*2))); shells(P,(26+22*wave(b))*k)
        o={n:(0,.05*S*k*max(0,wave(b/2,.0 if m>0 else .5)),0) for n,m,i,*_ in legs}; o['leg_l1']=(.05*S*k,(.24+.10*wave(b))*S*k,.06*S*k); o['leg_r1']=(-.05*S*k,(.24+.10*wave(b,.5))*S*k,.06*S*k); plant(P,o)
    clip(c,'sig_dance',6.,dance,loop=True)
    react(c,lambda P,t:base(P,t))
    def die(P,t,u):
        if st['die']=='flat': k=ease(t/.35); f=ease((t-.3)/.5); P.move('hips',.02*S*f,-.055*S*f+.03*S*k*(1-f),0); P.rot('hips',0,8*f,5*f); P.rot('head',14*f,14*f,10*f); mand(P,30*f); shells(P,18*f+26*k*(1-f)); plant(P,{n:(m*.13*S*f,0,(.10 if i==1 else -.10 if i==3 else 0)*S*f) for n,m,i,*_ in legs}); return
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
        q.mesh('supper',tube('x',spline([(-.030,.150,.440),(.02,.150,.462),(.075,.120,.470),(.112,.080,.455),(.108,.050,.475),(.138,.040,.500)],9),[.020,.021,.020,.0175,.015,.012,.009,.006,.002],6),lambda p,n,k:(mix(c_scales(p,n,'#5f7d58','#26331f',.012),'#8a1f1a',step(.0,-.02,p[:,0]+.01)),.5),rigid='head',dens=1.1)
    def own(c,S,K,base,shells,mand,legs): clip(c,'sig_flare',2.,lambda P,t,u:seq(P,t,[(0,K()),(.5,{**K((0,.04,.02),(22,0,0),(-34,0,0),20,30),'abdomen':(-26,0,0)}),(1.4,{**K((0,.05,.03),(24,0,0),(-36,0,0),34,46),'abdomen':(-34,8,0)}),(2.,K())]))
    return beetle('beetle_ember','Ember Bill',6,'Fire beetle, the handsome one. The fire on his shell is only paint, the lamps are not. He was in the middle of a lizard.',S=.86,c1='#4d100c',c2='#0f0506',sheen='#a33a1c',jawL=1.75,jawT=1.15,over=ov,extra=tail,sty=dict(own=own))
def shell_y(x,z,W=1.,el=1.): return .170+.200*el*math.sqrt(max(.02,1-(x/(.232*W))**2-((z+.195)/.318)**2))
def beetle_split():
    """half her shell is gone and the broken spear is still in her"""
    wd=A([-.085,.335,.12])
    def cutr(p,d,m):
        if m<0: d=smax(d,-(p[:,2]+.155+.10*noise3(p*A([24,9,0]))+.25*(p[:,0]+.10)),.004)
        return smax(d,-cap(p,(.13,.36,.02),(.07,.38,-.17),.010,.002),.003) if m>0 else d
    def ov(p,n,k,r,g,w):
        d=np.linalg.norm((p-wd)*[1,.7,1],axis=1); r=mix(r,'#0d0a06',step(.085,.045,d)*.8); r=mix(r,'#b3b83a',step(.075,.03,d+.03*nz(p,40))*.9); dr=step(.012,.004,np.abs(p[:,0]-wd[0]-.012*np.sin(p[:,1]*40)))*step(.34,.30,p[:,1])*step(.05,.12,p[:,2]); r=mix(r,'#a8ad38',dr*.8)
        if w=='shell_r': r=mix(r,'#d8c48a',step(-.115,-.150,p[:,2]+.10*noise3(p*A([24,9,0]))+.25*(p[:,0]+.10))*.0+step(.35,.6,nz(p,40))*.25)
        if w=='shell_l': r=mix(r,'#c9b98a',step(.030,.012,sd_capsule(p,A([.13,.36,.02]),A([.07,.38,-.17]),0))*.8)
        return r,g,0*p[:,0]
    def ex(c,q,legs):
        dr=unit(A([-.35,.85,-.45])); q.mesh('spear',tube('x',[wd-dr*.06,wd+dr*.08,wd+dr*.17,wd+dr*.21],[.015,.0145,.0135,.004],6)+tube('x',[wd+dr*.17+[.006,0,0],wd+dr*.245+[.012,0,0]],[.007,.001],4),lambda p,n,k:(mix(c_wood(p,n,'#7a5a36','#33200f',dr),'#a8ad38',step(.05,.0,(p-wd)@dr)*.7),.25),rigid='chest')
        M=Mesh(); a=wd+dr*.045
        for j in range(5): g=j*1.26; o=unit(np.cross(dr,[math.cos(g),.2,math.sin(g)])); M+=tube('x',[a+o*.010,a+o*.026+dr*.01,a+o*.036-dr*.035],[.012,.010,.003],4,flat=.35)
        q.mesh('rag',M,lambda p,n,k:(c_cloth(p,n,'#8a2f28','#3a1210'),.1),rigid='chest'); V=Mesh()                      # a crumpled wing nobody can fold any more
        pts=[A(v) for v in ((-.05,.285,-.12),(-.17,.300,-.18),(-.235,.262,-.27),(-.255,.215,-.40),(-.215,.175,-.52),(-.150,.225,-.47),(-.095,.215,-.55),(-.060,.250,-.40))]
        for o in (.002,-.002):
            v=[a+[0,o,0] for a in pts]; T=[[0,1,2],[0,2,3],[0,3,5],[3,4,5],[0,5,7],[5,6,7]]; V.add('x',v,T if o<0 else [t[::-1] for t in T],np.zeros((8,2)))
        q.mesh('wing',V,lambda p,n,k:((lambda w:(mix('#d9a24a','#4a2410',step(.10,.02,w[1]-w[0])),.9,.18*step(.02,.2,w[1]-w[0])))(worley(p*A([34,34,16])))),rigid='abdomen',dens=1.2)
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u): base(P,t); k=ease(t/.3)*(1-ease((t-1.8)/.4)); w=wave(t*9); P.move('hips',.006*w*k,-.05*S*k,0); P.rot('hips',3*k,0,4*k+1.5*w*k); P.rot('head',18*k,-20*k,0); P.rot('shell_l',-22*k-10*k*abs(w),-14*k,-10*k); P.rot('shell_r',-30*k-14*k*abs(w),20*k,16*k); plant(P)
        clip(c,'sig_shiver',2.2,f)
    return beetle('beetle_split','Split Annie',4,'Half of her shell is gone, a wing hangs out crumpled, and the spear that did it is still in her neck.',S=.80,W=.96,c1='#7a3f18',c2='#1c0e07',sheen='#d09a48',belly='#c98a4a',leg='#40210f',glow=('#ffb02a','#fff0a8','#a84a08'),antlost=('r',),jawL=1.05,shell_cut=cutr,over=ov,extra=ex,sty=dict(limp=1.,shake=1.6,own=own))
def beetle_moss():
    """a garden that walks"""
    def green(p,n): return step(-.12,.22,nz(p,8,5)+.55*n[:,1]-.30)*step(.17,.24,p[:,1])
    def rel(p): return .013*np.clip(noise3(p*17)+.25,0,1)*step(.24,.32,p[:,1])*step(.24,.10,p[:,2])+.004*noise3(p*60)*step(.24,.32,p[:,1])
    def ov(p,n,k,r,g,w):
        a=green(p,n)*step(.27,.20,p[:,2]); m=ramp(np.clip(.5+1.2*nz(p,26,2)+.3*k.cav,0,1),'#26330f','#4d6a1c','#7f9a30','#b3bd55'); r=mix(r,m,a); r=mix(r,'#c9c7a0',step(.38,.55,nz(p,19,9))*step(.2,.6,n[:,1])*(1-a)*.8); return r,g*(1-.85*a),0*a
    def ex(c,q,legs):
        rn=np.random.default_rng(8); caps=lambda p,n,k:(mix(mix('#c65a2a','#7a2412',.4+nz(p,30)),'#f0e2c0',np.maximum(step(.35,.0,n[:,1]),step(.50,.35,worley(p*75)[0])*step(.2,.5,n[:,1]))),.5)
        for s,m in (('l',1),('r',-1)):
            M=Mesh()
            for x,z,h,r in (((.060,-.10,.060,.030),(.100,-.145,.040,.022),(.045,-.170,.030,.016)) if m>0 else ((.085,-.300,.075,.034),(.045,-.335,.045,.021))):
                a=A([m*x,shell_y(x,z)-.005,z]); d=unit(A([m*x*2.2,1,-.15])); b=a+d*h; M+=tube('x',[a,a+d*h*.6+[0,0,.004],b],[r*.30,r*.22,r*.24],5); fr=np.stack([unit(np.cross(d,[0,0,1])),d,np.cross(unit(np.cross(d,[0,0,1])),d)],1); M+=lathe('x',[(r*.2,-.004),(r,-.002),(r*.86,r*.42),(r*.45,r*.72),(.001,r*.80)],8).map(lambda v,b=b,fr=fr:v@fr.T+b)
            q.mesh('shrooms_'+s,M,caps,rigid='shell_'+s,dens=1.2); L=[]
            for x,z in ((.10,-.22),(.03,-.24),(.13,-.32)) if m<0 else ((.12,-.24),(.05,-.36),(.02,-.05),(.09,-.42)):
                a=A([m*x,shell_y(x,z)-.004,z])
                for j in range(3): g=rn.uniform(0,6.28); d=A([math.cos(g)*.035,.055+.03*rn.random(),math.sin(g)*.035]); L.append((a,a+d*1.2,.010,(-d[0]*.3,.012,-d[2]*.3)))
            q.mesh('sprouts_'+s,spikes(L,4),lambda p,n,k:(mix('#3c5a18','#a8c04a',step(.33,.44,p[:,1])),.35),rigid='shell_'+s,dens=.7)
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u): k=ease(t/.6)*(1-ease((t-2.9)/1.1)); w=max(0,wave((t-1.4)*.8))*step(1.3,1.5,t)*step(2.7,2.5,t); P.move('hips',0,-.085*S*k,0); P.rot('head',22*k-20*w*k,16*w,0); mand(P,-6*k); plant(P,{n:(-m*.10*S*k,.0,(-.05 if i==1 else .06 if i==3 else 0)*S*k) for n,m,i,*_ in legs})
        clip(c,'sig_stone',4.,f)
    return beetle('beetle_moss','The Garden',6,'Has stood still so long that a garden grew on him. Pretends to be a stone, badly.',S=.90,W=1.06,c1='#46402a',c2='#15140c',sheen='#7c7a3a',belly='#8a7440',leg='#2c2a16',glow=('#ffc83a','#fff6b8','#8a5a08'),jawL=.95,over=ov,extra=ex,relief=rel,horn='nubs',sty=dict(step=.75,shake=.5,own=own))
def beetle_bride():
    """pearl and rose, a crown of dead flowers, a train of cobweb"""
    def ov(p,n,k,r,g,w):
        x=np.abs(p[:,0]); ir=step(-.6,.9,np.sin(9*p[:,2]+7*n[:,1]+2.5*n[:,0]*np.sign(p[:,0]))); up=step(-.05,.4,n[:,1]) if w=='body' else step(-.1,.2,(n*(p-A([0,.17,-.195]))).sum(1)); r=mix(r,mix('#7a4d86','#6fa3a6',ir),up*.42)
        z=-p[:,2]; an=np.arctan2(x,np.maximum(p[:,1]-.13,.01)); 
        if w!='body':
            u=(z+.02)/.062; f=np.abs((u%1)-.5+.22*np.abs(np.sin(an*8))); la=step(.075,.030,f)*up; do=step(.30,.20,np.hypot(((an*8/math.pi)%1)-.5,(((u+.30)%1)-.5)*1.3))*up; r=mix(r,'#efe6dc',np.maximum(la,do)*(.62+.38*step(-.3,.2,nz(p,14))))
        else:
            rr=np.hypot(p[:,0],p[:,2]-.10); la=step(.007,.003,np.abs(rr-.13-.012*np.abs(np.sin(np.arctan2(p[:,0],p[:,2]-.1)*8))))*up*step(-.03,.0,p[:,2])*step(.215,.19,p[:,2]); r=mix(r,'#efe6dc',la)
        return r,g+.1,0*x
    def ex(c,q,legs):
        rn=np.random.default_rng(5); M=Mesh()
        for j in range(9):
            g=-1.25+2.5*j/8; a=A([.165*math.sin(g),.262+.085*math.cos(g),.155-.03*abs(g)]); d=unit(A([math.sin(g),.9*math.cos(g)+.2,.5])); X=unit(np.cross(d,[.3,.1,1])); Y=np.cross(d,X); L=5; r0=.026+.008*rn.random()
            for h in range(L): t=h*6.283/L+j; o=X*math.cos(t)+Y*math.sin(t); M+=tube('x',[a,a+o*r0*.65+d*.016,a+o*r0*1.15+d*.008],[.006,.0120,.002],3,cap=False,flat=.5)
            M+=sphere('x',.008,4,3).move(*(a+d*.012-[0,.008,0]))
        q.mesh('flowers',M,lambda p,n,k:(ramp(np.clip(.5+1.3*nz(p,30,2),0,1),'#5a2a30','#a8505a','#d8a08a','#cfc09a'),.15),rigid='chest',dens=.8)
        q.bone('veil','chest',(0,.36,.02),(0,.30,-.62),.05,spring=(.10,.10,.5),skin=False); q.bone('veil2','veil',(0,.30,-.62),(0,.10,-.80),.05,spring=(.06,.08,.9),skin=False); N=[]
        for g in (-.24,-.13,0.,.13,.24): N.append(spline([(g*.55,.345-.35*abs(g),.05),(g*.95,.385-.55*abs(g),-.12),(g*1.05,.390-.55*abs(g),-.30),(g*1.1,.300-.4*abs(g),-.50),(g*1.0,.17-.2*abs(g),-.60),(g*.8,.05,-.70-.05*math.cos(g*9))],9))
        V=sum([tube('x',v,[.004]*8+[.0015],3,cap=False) for v in N],Mesh())
        for i in range(1,9):
            for a,b in zip(N[:-1],N[1:]): V+=tube('x',[a[i],(a[i]+b[i])/2-[0,.012,.012],b[i]],.0026,3,cap=False)
        q.mesh('train',V,lambda p,n,k:(mix('#d8d3c4','#8e8a86',.4+nz(p,20)),.5),bones=['chest','veil','veil2'],p=3,dens=.5)
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u): k=ease(t/.7)*(1-ease((t-2.6)/.6)); base(P,t); shells(P,52*k+6*k*wave(t*3)); P.move('hips',0,.05*S*k,0); P.rot('hips',10*k,16*k*wave(t*.31),0); P.rot('head',-20*k,18*k*wave(t*.31,.4),12*k*wave(t*.31)); P.rot('abdomen',-12*k); plant(P)
        clip(c,'sig_fan',3.2,f)
    return beetle('beetle_bride','The Bride',5,'Pearl and rose. Wears a wreath of dead flowers and a train of cobweb and is waiting for somebody.',S=.82,W=.90,el=1.06,c1='#5a3560',c2='#1a1022',sheen='#c9b4cf',belly='#c79a8e',leg='#33203a',glow=('#ff4a4a','#ffd9c0','#7a0a24'),jawL=.8,jawT=.85,ant='feather',horn='crown',over=ov,extra=ex,sty=dict(step=.9,shake=.7,own=own))
def beetle_bully():
    """black tank with a forked horn and one lamp kicked in"""
    rn=np.random.default_rng(12); SC=[]
    for j in range(15): a=A([rn.uniform(-.2,.2),0,rn.uniform(-.45,.18)]); g=rn.uniform(-.7,.7); SC.append((a,a+A([math.sin(g),0,math.cos(g)])*rn.uniform(.06,.17)))
    def ov(p,n,k,r,g,w):
        f=p*[1,0,1]; d=np.min([sd_capsule(f,a,b,0) for a,b in SC],0); up=step(.0,.3,n[:,1]); r=mix(r,'#a08e78',step(.0055,.002,d+.002*nz(p,60))*up*.95); r=mix(r,'#050404',step(.013,.006,d)*step(.002,.0055,d)*up*.6)
        r=mix(r,'#9c2a14',step(.14,.02,np.abs(np.abs(p[:,0])-.13))*step(.15,.55,np.sin(p[:,2]*30+8*np.abs(p[:,0]))+.6*nz(p,12))*up*(w!='body')*.85); hn=step(.38,.52,p[:,1])*(w=='body')*step(.2,.3,p[:,2]); r=mix(r,'#b89a6a',hn*.8); r=mix(r,'#6a1512',step(.47,.52,p[:,1]+.02*nz(p,40))*hn*.8); return r,g,0*d
    def ex(c,q,legs):
        a=A([.15,.33,-.20]); d=unit(A([.55,.75,-.35])); q.mesh('arrow',tube('x',[a-d*.03,a+d*.10,a+d*.23],[.0085,.0080,.0080],5)+sum([Mesh()]+[tube('x',[a+d*.15+o*.004,a+d*.19+o*.030,a+d*.235+o*.026],[.004,.012,.004],4,flat=.25) for o in (unit(np.cross(d,[1,0,0])),-unit(np.cross(d,[1,0,0])),unit(np.cross(d,[0,0,1])))],Mesh()),lambda p,n,k:(mix(c_wood(p,n,'#8a6a40','#3a2614',d),'#cfc7b4',step(.14,.16,(p-a)@d)*.9),.2),rigid='shell_l')
        a=A([-.10,.345,-.10]); d=unit(A([-.4,.8,.3])); q.mesh('arrow2',tube('x',[a-d*.03,a+d*.07],[.0085,.0078],5),lambda p,n,k:(c_wood(p,n,'#8a6a40','#3a2614',d),.2),rigid='shell_r')
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u): k=ease(t/.35)*(1-ease((t-2.)/.4)); base(P,t); w=(t*1.8)%1; P.move('hips',0,-.02*S*k,-.05*S*k); P.rot('hips',9*k,0,0); P.rot('head',18*k,5*k*wave(t*2),0); shells(P,16*k+8*k*wave(t*7)); plant(P,{'leg_r1':(0,.09*S*k*math.sin(math.pi*min(1,w/.4))*(w<.4),(.06-.20*step(.4,.95,w)+.0)*S*k)})
        clip(c,'sig_scrape',2.4,f,events={'step':.4})
    return beetle('beetle_bully','Mad Bastard',8,'The big male. Somebody tried to put out one of his lamps once. Only once.',S=1.04,W=1.14,pr=1.18,hd=1.12,c1='#2b2322',c2='#080607',sheen='#6d4a40',belly='#6a4028',leg='#1c1413',glow=('#ff3212','#ffb070','#6a0804'),horn='rhino',jawL=.9,jawT=1.45,stri=11,over=ov,extra=ex,sty=dict(step=.85,bob=1.5,own=own),tris=950)
def beetle_runt():
    """just out of the egg, all head and lamps, still wearing the eggshell"""
    def ov(p,n,k,r,g,w):
        r=mix(r,'#f0d2a0',step(.3,.6,nz(p,10,4))*.4); r=mix(r,'#7a3a18',step(.25,.55,np.sin(np.abs(p[:,0])*60)*np.sin(p[:,2]*48))*step(.1,.4,n[:,1])*.75) if w!='body' else mix(r,'#7a3a18',step(.03,.015,np.abs(np.abs(p[:,0])-.09-.1*(p[:,2]-.1)))*step(.2,.5,n[:,1])*step(-.02,.02,p[:,2])*step(.2,.17,p[:,2])*.7); return r,g,0*p[:,0]
    def ex(c,q,legs):
        o=A([.015,.225,.095]); R=R3(-14,0,-13)
        def egg(p):
            a=to_local(p,o,R); r=np.linalg.norm(a/A([.205,.185,.190]),axis=1); an=np.arctan2(a[:,0],a[:,2]); return smax(np.abs((r-1)*.185)-.0050,.050+.022*np.abs(((an*5/math.pi)%1)-.5)*2+.02*noise3(np.stack([an*2,an*0,an*0],1))-a[:,1],.002)
        q.part('eggshell',egg,(-.24,.18,-.14),(.26,.46,.33),.0060,300,lambda p,n,k:(mix(mix('#e6dcc2','#bfae8c',.4+nz(p,9)),'#6f8a78',step(.44,.34,worley(p*48)[0])*.8),.35),rigid='chest',flesh=False)
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u):                                                                  # falls on his back, paddles, gets up again
            r=ease((t-.15)/.35)*(1-ease((t-2.3)/.4)); h=math.sin(math.pi*min(1,t/.6))*(t<.6)+math.sin(math.pi*lin((t-2.2)/.55)); base(P,0); P.move('hips',0,(.12*h+.03*r)*S,0); P.rot('hips',0,18*r*wave(t*1.6),176*r+8*r*wave(t*2.4)); shells(P,12*r); P.rot('head',-14*r+14*r*wave(t*2.4),0,0)
            if r<.02: plant(P); return
            for n,m,i,*_ in legs: tuck(P,r,reach=.9+.25*wave(t*3,i*.3+(m>0)*.5),down=(.02+.06*wave(t*3,i*.3+.25))*S,only=(n,),curl=10)
        clip(c,'sig_flip',3.,f)
    return beetle('beetle_runt','Pip',3,'Hatched this week. All head and lamps, soft shell, and still wears a piece of the egg.',S=.58,W=.96,el=.86,pr=.86,hd=1.42,c1='#c07a3a',c2='#5e2f16',sheen='#edc07a',belly='#e0c094',leg='#8a5630',glow=('#ffc21e','#fffbd0','#e0600a'),jawL=.62,jawT=.8,over=ov,extra=ex,tex=512,sty=dict(step=1.5,bob=1.5,shake=1.8,own=own))
def beetle_old():
    """grey, pitted, ringed like a bull by lizard men who are dust now"""
    H_=[((.12,.335,-.12),.022),((.06,.37,-.26),.015),((.17,.27,-.25),.026),((-.09,.355,-.20),.024),((-.15,.29,-.33),.030),((-.05,.36,-.36),.013),((-.19,.24,-.12),.016)]
    def cuth(p,d,m):
        for v,r in H_:
            if v[0]*m>0: d=smax(d,-sd_sphere(p,v,r)+.006*noise3(p*50),.003)
        return smax(d,-(p[:,2]+.42+.05*noise3(p*30)),.004) if m>0 else d
    def ov(p,n,k,r,g,w):
        r=mix(r,'#0f0c0a',step(.38,.22,worley(p*46)[0])*step(-.1,.3,n[:,1])*.75); r=mix(r,'#a89e8a',step(.12,.5,nz(p,7,6))*step(.1,.6,n[:,1])*.55); up=step(.15,.4,n[:,1])
        if w!='body':
            for z0,s_ in ((-.075,1),(-.150,1),(-.225,-1),(-.300,-1)):                                      # chalk tallies: four strokes and a slash
                x=(p[:,0]*s_-.045); q=x/.021; i=np.floor(q); st=(np.abs(q-i-.5)<.16+.05*nz(p,50))*(i>=0)*(i<4)*(np.abs(p[:,2]-z0)<.026+.005*np.sin(i*7)); sl=(np.abs((p[:,2]-z0)-(x-.042)*.55)<.0042)*(x>-.008)*(x<.092); r=mix(r,'#e9e0c6',np.maximum(st,sl)*up*step(-.45,-.1,nz(p,60))*.92)
        else: hn=step(.355,.375,p[:,1])*step(.3,.36,p[:,2]); r=mix(r,'#cdbb92',hn*(.6+.4*nz(p,70)))
        return r,g*.45,0*p[:,0]
    def ex(c,q,legs):
        q.bone('ring','head',(0,.318,.425),(0,.245,.462),.02,spring=(.05,.08,1.),skin=False); an=np.linspace(0,2*math.pi,13); M=tube('x',[A([.0,.283,.443])+A([.052*math.cos(a),.047*math.sin(a),.020*math.sin(a+math.pi)]) for a in an],.0085,6,cap=False)
        q.mesh('ring',M,lambda p,n,k:(c_metal(p,n,'#a87a3a','#3f7a62',.75,3),.6),rigid='ring'); M=Mesh()
        for x,z,r in ((.15,-.06,.026),(.185,-.14,.020),(-.13,-.04,.024),(-.175,-.19,.030),(-.12,-.40,.022),(.03,-.10,.017),(-.03,-.14,.014)):
            a=A([x,shell_y(x,z,1.05,.95)-.004,z]); d=unit(A([x*2.4,1-.8*abs(x)/.2*.5,0])); fr=np.stack([unit(np.cross(d,[0,0,1])),d,np.cross(unit(np.cross(d,[0,0,1])),d)],1); M+=lathe('x',[(r,0),(r*.72,r*.45),(r*.34,r*.8),(r*.24,r*.55),(.001,r*.45)],7).map(lambda v,a=a,fr=fr:v@fr.T+a)
        for s,m in (('l',1),('r',-1)): N=Mesh(); [N.add('x',v[f_].reshape(-1,3),np.arange(len(f_)*3).reshape(-1,3),np.zeros((len(f_)*3,2))) for v,f_ in [(list(M.parts.values())[0][0],list(M.parts.values())[0][1][(list(M.parts.values())[0][0][list(M.parts.values())[0][1]].mean(1)[:,0]*m)>0])]]; q.mesh('limpets_'+s,N,lambda p,n,k:(mix('#c4b89c','#5c5346',.45+.5*np.sin(np.arctan2(n[:,0],n[:,2])*9)*.5+nz(p,40)),.2),rigid='shell_'+s,dens=.9)
    def own(c,S,K,base,shells,mand,legs):
        def f(P,t,u): k=ease(t/1.)*(1-snap((t-4.2)/.25)); b=wave(t*.4); P.move('hips',0,(-.075*k+.010*b*k)*S,0); P.rot('head',24*k+4*b*k,0,8*k); P.rot('abdomen',5*b*k); shells(P,3+4*k*(1+b)); mand(P,14*k*(1+b)); plant(P)
        clip(c,'sig_doze',5.,f)
    return beetle('beetle_old','Grandfather Tally',7,'Older than the temple. The lizard men ringed his horn and counted their festivals on his back in chalk. All three lamps still burn, just.',S=.94,W=1.05,el=.95,c1='#6d6354',c2='#26211c',sheen='#968b78',belly='#7a6650',leg='#352e27',glow=('#d9781e','#f0c880','#4a2008'),horn='broken',jawL=.95,jawT=1.1,antlost=('l',),stri=13,shell_cut=cuth,over=ov,extra=ex,sty=dict(step=.6,low=1.,droop=9,shake=.4,die='flat',own=own))
BEETLES=[beetle_ember,beetle_split,beetle_moss,beetle_bride,beetle_bully,beetle_runt,beetle_old]
# ------------------------------------------------------------------ tuataras
def surf_y(f,x,z,hi=1.,lo=0.):
    """height of the sculpture's skin above (x,z)"""
    y=np.linspace(hi,lo,240); d=f(np.stack([y*0+x,y,y*0+z],1)); i=int(np.argmax(d<0)); return float(y[i])
def fin(a,h,w,th,back=.5,lean=0.):
    """one soft triangular spine of a crest: diamond foot, bent back"""
    a=A(a,float); M=Mesh(); r=lambda y,z,k:[a+[lean*y,y,z+w*k],a+[lean*y+th*k,y,z],a+[lean*y,y,z-w*k],a+[lean*y-th*k,y,z]]
    V=r(-.02,0,1.)+r(h*.55,-h*back*.30,.62)+[a+[lean*h,h,-h*back]]; F=[]
    for i in range(4): j=(i+1)%4; F+=[[i,j,4+i],[j,4+j,4+i],[4+i,4+j,8]]
    M.add('x',V,F,np.zeros((9,2))); return M
def jawset(q,hd,eye,hinge,chin,mouth,soft):
    """jaw and eye bones for a head that points forward (c.face is meant for upright ones)"""
    q.bone('jaw','head',hd+A(hinge),hd+A(chin),.05,skin=False); q.c.jawdef=((hd+A(hinge))*q.S,(hd+A(mouth))*q.S,soft*q.S,'head')
    for s,m in (('l',1),('r',-1)): e=hd+A([m*eye[0],eye[1],eye[2]]); q.bone('eye_'+s,'head',e,e+[0,0,.03],.02,skin=False)
def tuatara(id,name,note,S=1.,G=1.,B=0.,jowl=1.,snout=1.,wattle=1.,folds=1.,base='#5d6130',dark='#1f230f',alt='#8a6a38',belly='#b3a576',band='#14180d',crest=lambda u,i:(.09+.05*math.sin(math.pi*u),.5,0.),nc=20,crestc=('#8f8160','#f2eddd'),eye=dict(iris='#8a5cd8',white='#4a3568',glow=.6),stump=None,over=None,extra=None,sculpt=None,toes=None,sty={}):
    """book: iguana-like, 8 ft long, olive scales, ridge of WHITE spikes along the back, misty purple hypnotic eyes, lies in heaps of muck. One sculpture from snout to tail, two meshes of the same skin that meet under the neck folds"""
    hue=base; c=Creature(id,name,'beasts','a46',27,gore='flesh',tex=2048,note=note,mass=190*S**3*G); q=Scaled(c,S); c.H=.56*S; st=dict(step=1.,low=0.,sway=1.,limp=0.,droop=0.,own=None); st.update(sty)
    q.bone('hips',None,(0,.262,-.34),(0,.268,-.12),.19); q.bone('spine','hips',(0,.268,-.12),(0,.272,.12),.21); q.bone('chest','spine',(0,.272,.12),(0,.282,.34),.19); q.bone('neck','chest',(0,.282,.34),(0,.335,.52),.13); q.bone('head','neck',(0,.335,.52),(0,.330,.86),.12)
    Z=[(-.34,.262),(-.60,.205),(-.84,.137),(-1.08,.080),(-1.30,.046),(-1.52,.030)]; nt=5 if stump is None else stump
    for i in range(nt): (z0,y0),(z1,y1)=Z[i],Z[i+1]; q.bone(f'tail{i+1}',f'tail{i}' if i else 'hips',(0,y0,z0),(0,y1,z1),[.13,.10,.075,.055,.04][i])
    hd=A([0,.335,.52]); q.bone('dewlap','neck',(0,.215,.47),(0,.115-.05*wattle,.50),.05,spring=(.25,.15,.8)); jawset(q,hd,(.080,.058,.150),(0,-.015,.045),(0,-.050,.33),(0,-.026,.345),.010)
    q.bone('tongue','jaw',(0,.300,.62),(0,.298,.80),.02,skin=False); L={}
    for s,m in (('l',1),('r',-1)):
        for n,(R,K,An,T) in (('leg_f'+s,((.115*G,.295,.285),(.275,.225,.165),(.335,.055,.305),(.420,.0,.395))),('leg_b'+s,((.095*G,.285,-.335),(.305,.250,-.150),(.345,.070,-.345),(.455,.0,-.225)))):
            P_=[A(v)*[m,1,1] for v in (R,K,An,T)]; L[n]=(m,*P_); q.bone(n+'a','chest' if 'f' in n else 'hips',P_[0],P_[1],.075); q.bone(n+'b',n+'a',P_[1],P_[2],.05); q.bone(n+'c',n+'b',P_[2],P_[3],.05); c.limb(n,n+'a',n+'b',n+'c')
    TOE={}                                                                                              # hand: five fingers in a wide fan. foot: as long as the shin, the fourth toe by far the longest, the fifth stands off
    for n,(m,R,K,An,T) in L.items():
        ft='f' in n; f=unit((T-An)*[1,0,1]); s_=A([f[2],0,-f[0]])*m; w=A([An[0],.026,An[2]])+f*(.030 if ft else .085); TOE[n]=[]
        for j,(a,l) in enumerate(zip((-62,-30,0,30,66) if ft else (-46,-22,-5,12,58),(.052,.080,.092,.084,.055) if ft else (.050,.082,.115,.152,.080))):
            if toes and n in toes and j in toes[n]: l=.022
            d=f*math.cos(math.radians(a))+s_*math.sin(math.radians(a)); b_=w+d*(.026 if ft else .020)-(0 if ft or j<4 else f*.055); TOE[n].append((b_,b_+d*l*.45+[0,.010,0],b_+d*l-[0,.014,0],d,l))
    def trunk(p):
        a=sym(p); x,y,z=p.T; fw=1.24; q_=a/[fw,1,1]; d=chain(q_,[(0,.262,-.36),(0,.260,-.16),(0,.252,.06),(0,.262,.24),(0,.296,.40),(0,.335,.54)],[.112*G,.130*G,.146*G,.132*G,.098*(.5+.5*G),.086],.03)            # low, broader than high
        d=smin(d,ell(a,(0,.198-.012*B,-.03),(.222*G+.085*B,.122+.035*B,.265+.03*B)),.05); d=smin(d,ell(a,(.105*G,.308,.262),(.070,.092,.105)),.045); d=smin(d,ell(a,(.080*G,.268,-.345),(.092,.098,.135)),.05)          # belly sags between the legs; shoulder blade, haunch
        d=smin(d,chain(a,[(.040,.382,.29),(.054*G,.380,.05),(.050*G,.368,-.20),(.036,.330,-.42)],[.024,.032,.032,.024],.03),.030)                                                                                    # long muscles beside the backbone
        tl=[(0,yy,zz) for zz,yy in Z[:nt+1]]; tr=[.116,.093,.069,.046,.026,.0095][:nt+1]; d=smin(d,chain(a/[1.08,1,1],tl,tr,.03),.05); d=smin(d,chain(a,[(.062,.265,-.42),(.040,.200,-.68),(.018,.128,-.90)],[.062,.046,.028],.03),.04)
        rg=np.clip(1-np.abs(x)/.034,0,1); d=d-.014*rg*step(.28,.36,y+.33*np.maximum(0,-z-.4)); ax=np.abs(x); w=noise3(np.stack([x*0,y*6,z*5],1))
        rib=step(.09,.16,ax)*step(.385,.32,y)*step(.15,.21,y)*step(-.22,-.12,z)*step(.18,.08,z); d=d-.0032*rib*np.sin(z*92+y*22+2*w)                                                                                    # ribs under the hide
        fl=step(.08,.17,ax)*step(.27,.19,y); d=d+.013*folds*fl*fold(y*46-9*np.abs(z+.02)+5*w,.75)*step(-.38,-.2,z)*step(.34,.2,z)                                                                                       # belly skin hangs in long folds
        ar=step(.10,.16,ax)*(np.exp(-((z-.120)/.040)**2)*fold(z*66+18*y,.7)+np.exp(-((z+.085)/.045)**2)*fold(z*60-20*y,.7))*step(.10,.16,y)*step(.34,.26,y); d=d+.014*folds*ar                                                                                                              # armpit and groin creases
        nk=step(.33,.40,z)*step(.60,.50,z); d=d+.017*folds*nk*fold(z*70-30*y+4*w,.72)*step(.40,.32,y)-.005*folds*nk; d=d+.0045*step(-.42,-.52,z)*fold(z*56,.8)*step(.015,.05,ax)
        dw=smax(chain(a,[(0,.305,.70),(0,.232,.60),(0,.178-.05*wattle,.50),(0,.185,.40)],[.018,.034,.046,.040],.03),ax-.020-.010*np.sin(z*70+y*34)-.004*np.sin(y*130),.014); d=smin(d,dw,.030); return d                # throat fan
    def limbs(p):
        d=np.full(len(p),9.)
        for n,(m,R,K,An,T) in L.items():
            def g(p,n=n,m=m,R=R,K=K,An=An,T=T):
                f='f' in n; u=unit(K-R); v=unit(An-K); fd=unit((T-An)*[1,0,1]); mid=R+(K-R)*.5                                      # joints are the thin places, the muscle lies between them
                if f: e=chain(p,[R,mid,K],[.085,.060,.039],.03); e=smin(e,chain(p,[K,K+(An-K)*.24,K+(An-K)*.62,An],[.037,.050,.034,.0255],.02),.016); e=smin(e,cap(p,An,A([An[0],.026,An[2]])+fd*.032,.0245,.026),.018)
                else:
                    e=chain(p,[R,mid,K],[.112,.083,.045],.03); e=smin(e,chain(p,[R+[0,-.030,-.055],mid+[0,-.028,-.040],K+[0,-.012,-.018]],[.082,.058,.030],.03),.03)                                                                       # ham, flat and deep
                    e=smin(e,chain(p,[K,K+(An-K)*.24,K+(An-K)*.64,An],[.043,.056,.036,.0275],.02),.018); h=A([An[0],.024,An[2]]); e=smin(e,cap(p,An,h+fd*.030,.0265,.025),.018); e=smin(e,cap(p,h+fd*.02,h+fd*.105,.024,.0225),.016); e=smin(e,cap(p,An,An-fd*.022-[0,.018,0],.022,.016),.012)
                r=(p-R)@u; e=e+.0045*fold(r*58+3*noise3(p*9),.75)*step(.05,.10,r)*step(.24,.16,r); w=np.exp(-((((p-K)@v)-.012)/.026)**2); e=e+.0045*w*fold(((p-K)@v)*170,.7)
                for b,k_,t,dv,l in TOE[n]: tt=chain(p,[b-dv*.030,b,k_,t],[.018,.0150,.0130,.0100],.008); tt=np.minimum(tt,sd_sphere(p,k_+[0,.001,0],.0145)); e=smin(e,tt,.008)
                if toes and n in toes: e=e-.0*r
                return np.maximum(e,.004-p[:,1])
            d=np.minimum(d,local(p,(R+T)/2+[0,.0,0],.40,g))
        return d
    ER=.0395
    def head(p):
        def fn(p):
            a=p-hd; h=sym(a); x=h[:,0]; d=ell(a,(0,.022,.070),(.096,.084,.135)); d=smin(d,chain(a,[(0,.030,.150),(0,.012,.255),(0,-.002,.328)],[.070*snout,.053*snout,.036*snout],.03),.035)
            d=smin(d,ell(h,(.074,-.030,.050),(.050*jowl,.082*jowl,.092*jowl)),.030); d=smin(d,chain(h,[(.096,.070,.060),(.094,.102,.120),(.082,.106,.180),(.050,.062,.262),(.026,.040,.318)],[.014,.0205,.0190,.0125,.010],.01),.016)                       # jaw muscle; heavy brow running down to the nostril
            j=smin(chain(a,[(0,-.058,.080),(0,-.060,.200),(0,-.052,.312)],[.052*snout,.046*snout,.030*snout],.02),ell(h,(.060,-.052,.07),(.044,.042,.08)),.03); d=smin(d,j,.010); d=smax(d,-chain(h,[(0,-.034,.375),(.052*snout,-.028,.325),(.080*snout,-.022,.215),(.104,-.004,.095)],[.0080,.0080,.0075,.0055],.004),.006); d=smax(d,-ell(a,(0,-.028,.205),(.060*snout,.013,.145)),.008)
            for y0,y1,r in ((-.011,.006,.0125),(-.054,-.030,.0125)):                                                                                                                                                                         # lips: a row of separate plates
                pl=[(0,y0,.358),(.050*snout,y0+.003,.316),(.082*snout,y0+.008,.215),(.105,y1+.010,.095)]; li=chain(h,pl,[r,r,r*.95,r*.7],.006); li=li+.0022*fold(h[:,2]*190+x*60,.6); d=smin(d,li,.007)
            d=smin(d,ell(a,(0,-.008,.362),(.022,.030,.014)),.012); d=smin(d,sd_sphere(h,(.030,.030,.338),.0135),.008); d=smax(d,-cap(h,(.036,.034,.356),(.028,.030,.330),.0072,.005),.004)                                                    # beak, nostril rims
            e=A([.080,.058,.150]); d=smin(d,sd_sphere(h,e-[.006,0,0],ER+.010),.014); d=smax(d,-sd_sphere(h,e+[.004,0,.002],ER+.001),.005); q_=h-e; rr=np.linalg.norm(q_,axis=1); u=q_@unit(A([.80,.14,.62])); o=np.abs(q_[:,1]-.10*q_[:,2]-.002)
            lid=smax(np.abs(rr-ER-.0050)-.0046,-(o-.0185+.30*np.maximum(0,.030-u)),.004); lid=smax(lid,-(u+.004),.006); d=smin(d,lid,.006); d=d+.0030*np.exp(-((rr-ER-.018)/.0045)**2)+.0022*np.exp(-((rr-ER-.029)/.004)**2)                              # two lids, rings of loose skin round them
            d=smax(d,-ell(h,(.110*(.6+.4*jowl),.016,.004),(.012,.020,.016)),.006); d=smin(d,ell(h,(.101*(.5+.5*jowl)+.012,-.046,.022),(.016,.033,.031)),.006)                                                                                         # ear drum, the big round cheek plate
            f1,f2,_=worley(a*27); d=d-.0062*np.clip((f2-f1)*2.2,0,1)*step(.01,.05,a[:,1])*step(.42,.30,a[:,2])*step(.0,.02,rr-ER-.012); return d
        return local(p,hd+[0,0,.15],.34,fn)
    def full(p): d=smin(smin(trunk(p),head(p),.03),limbs(p),.050); return sculpt(p,d) if sculpt else d
    eyes=[hd+A([m*.080,.058,.150]) for m in (1,-1)]; sz=.0165
    warp_=lambda p,s:p/s+.18*np.stack([noise3(p/s*.5+o) for o in (1,5,9)],1)
    def bsize(p): return np.where(np.abs(p[:,0])>9,sz,sz)
    def bump(p):
        f1,f2,_=worley(warp_(p,sz)); g1,g2,_=worley(p/(sz*.45)); return sz*(.15*np.clip((f2-f1)*2.4,0,1)**.8+.04*np.clip((g2-g1)*2.4,0,1))
    def pt(p,n,k):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; f1,f2,i=worley(warp_(p,sz)); g1,g2,j=worley(p/(sz*.45)); e_=np.clip((f2-f1)*2.6,0,1); top=step(-.35,.45,n[:,1]+.30*nz(p,6,2)); w=nz(p,3.2,3)*1.1+nz(p,10,5)*.5; tl=np.maximum(0,-z-.4)
        r=mix(hue,mix(hue,alt,A([.75]))[0],np.clip(.35+1.0*w,0,1)); bd=step(.10,.70,np.sin(z*14.5+2.4*nz(p,3.6,7)-1.3*x)+.55*nz(p,9,3))*step(.07,.19,y+.33*tl); r=mix(r,dark,np.clip(bd*.80+.40*step(.15,.7,nz(p,20,4)),0,.9)); r=mix(r,mix(hue,belly,A([.6]))[0],step(.55,.85,-np.sin(z*14.5+2.4*nz(p,3.6,7)-1.3*x)+.5*nz(p,9,3))*top*.55)   # broad dark saddles, pale edges between them
        r=r*(.74+.46*i)[:,None]*(.92+.16*j)[:,None]; r=mix(r,mix(belly,hue,A([.3]))[0],(i>.90)*top*.55)
        yy=(z*30+.4*nz(p,8,7))%1; xx=(x*22+(np.floor(z*30)%2)*.5+.3*nz(p,9,6))%1; pl=step(0,.15,np.minimum(yy,1-yy))*step(0,.10,np.minimum(xx,1-xx)); b=mix(mix(belly,alt,A([.35]))[0],mix(belly,'#8a5a48',A([.45]))[0],np.clip(.4+nz(p,6,8),0,1))*(.60+.40*pl)[:,None]*(.90+.18*j)[:,None]
        r=r*(.60+.40*e_)[:,None]; un=(1-top)*step(-.75,-.45,z+0*x); r=mix(r,b,un*.92); fo=np.clip(-k.cav*1.0-(.45*k.form[:,1] if hasattr(k,'form') and k.form is not None else 0),0,1); r=mix(r,'#33201a',fo*.60)
        r=mix(r,'#3a3220',step(.13,.0,y+.03*nz(p,12))*.75); r=mix(r,'#37401c',step(.10,.40,nz(p,8,13))*step(.34,.20,y)*.65)                                                                                                    # muck from the floor
        a=p-hd; hm=np.linalg.norm(a-[0,0,.15],axis=1)<.33; ed=np.min([np.linalg.norm(p-e,axis=1) for e in eyes],0); r=mix(r,'#3d2a4e',step(.085,.045,ed)*.70); r=mix(r,'#120c14',step(.0455,.0415,ed)*.9); pt_=np.linalg.norm(np.stack([x,a[:,1],a[:,2]],1)-A([.101*(.5+.5*jowl)+.020,-.046,.022]),axis=1); r=mix(r,mix(belly,'#8d8aa0',A([.35]))[0],step(.036,.020,pt_)*hm*.38); r=r*(1-.5*np.exp(-((pt_-.034)/.005)**2)*hm)[:,None]
        ins=hm&(np.abs(a[:,1]+.026)<.019)&(np.hypot(a[:,0]/(.074*snout),(a[:,2]-.17)/.170)<1); r=np.where(ins[:,None],mix('#7a2c38','#2c0b14',.5+nz(p,30)),r); lip=hm&~ins&(np.abs(a[:,1]+.028)<.036)&(a[:,2]>.06); r=mix(r,mix(belly,'#6b4238',A([.35]))[0]*(.7+.3*j)[:,None],lip*.70*step(-.4,.3,nz(p,30))); dl=step(.26,.17,y)*step(.36,.42,z)*step(.72,.66,z)*step(.06,.04,x); r=mix(r,mix('#7a3f35','#5a3f6a',np.clip(.5+nz(p,14,5),0,1))*(.6+.5*e_)[:,None],dl*.62)
        dr=step(.42,.75,noise3(p*[42,2.4,42])); r=r*(1-.20*dr*top)[:,None]; g=np.where(ins,.75,np.clip(.13+.10*e_+.30*step(.15,.5,nz(p,8,9))*(1-top)+.12*dr,0,.6)); e=0*x
        if over: r,g,e=over(p,n,k,r,g)
        return r,g,e
    zc=.468; foc=[(v[3]*[1,0,1]+[0,.03,0],.13,2.2) for v in L.values()]
    q.part('body',lambda p:np.maximum(full(p),p[:,2]-zc-.012),(-.62,-.01,-1.56 if stump is None else Z[nt][0]-.08),(.62,.52,zc+.03),.0082,8000,pt,focus=foc,bump=bump,dens=1.)
    q.part('headskin',lambda p:np.maximum(full(p),zc-.012-p[:,2]),(-.20,.03,zc-.03),(.20,.54,.92),.0052,4600,pt,focus=[(e,.062,4) for e in eyes],bump=bump,dens=1.7)
    M=Mesh()
    for n in L:
        for b,k_,t,d,l in TOE[n]:
            if l>.03: M+=tube('x',spline([t-d*.020+[0,.004,0],t+d*.004+[0,.007,0],t+d*.022+[0,.001,0],t+d*.034-[0,.012,0]],6),[.0095,.0098,.0085,.0062,.0036,.0006],6)
    q.mesh('claws',M,lambda p,n,k:(mix('#1a130d','#6d5638',np.clip(.25+.6*nz(p,40)+.4*n[:,1],0,1))*T_(p,n,'horn',.10,.6,1.4),.40),bones=[n+'c' for n in L],dens=.8)
    if stump is None: q.mesh('tailtip',tube('x',[(0,.038,-1.40),(0,.0325,-1.48),(0,.028,-1.56),(0,.026,-1.66)],[.0170,.0125,.0080,.0010],8),pt,rigid='tail5',flesh=True)
    # eyes: violet fog
    for s,m in (('l',1),('r',-1)): E=dict(pupil='slit',psize=.34,isize=1.05,veins=0.,look=(m*.80,.14,.62)); E.update(eye); E.update(E.pop('one',{}).get(s,{})); c.eye(s,ER*S,**E)
    T=Mesh(); r=np.random.default_rng(6)
    for i in range(26):                                                                                     # saw-edge jaws and a beak of two chisels
        u=(i-12.5)/12.5; g=abs(u); x=math.copysign(min(.070,.018+.070*g**.62),u)*snout; z=.338-.20*g**1.7
        if r.random()<.88: T+=spike((x,-.012,z),(x*.99,-.034-.008*r.random(),z+.002),.0068,5)
    for m in (-1,1): T+=tube('x',[(m*.012,-.006,.350),(m*.012,-.035,.362),(m*.010,-.052,.358)],[.012,.010,.003],6)
    q.mesh('teeth_up',T.move(*hd),lambda p,n,k:(mix('#c9b88a','#4c3418',step(-.030,-.010,p[:,1]-hd[1])+.5*nz(p,60)),.5),rigid='head'); T=Mesh()
    for i in range(24): u=(i-11.5)/11.5; g=abs(u); x=math.copysign(min(.066,.015+.068*g**.62),u)*snout; z=.322-.19*g**1.7; T+=spike((x,-.046,z),(x*.98,-.024+.005*r.random(),z),.0062,5)
    q.mesh('teeth_low',T.move(*hd),lambda p,n,k:(mix('#bfae7c','#4c3418',step(-.032,-.048,p[:,1]-hd[1])+.5*nz(p,60)),.5),rigid='jaw')
    q.mesh('tongue',tube('x',[hd+v for v in ((0,-.040,.06),(0,-.034,.14),(0,-.032,.22),(0,-.036,.285))],[.024,.030,.026,.008],8,flat=.38),lambda p,n,k:(mix('#8a4656','#4a1a2c',.4+nz(p,30))*T_(p,n,'flesh_raw',.12,.7,1.3),.65),bones=['jaw','tongue'],p=3)
    # the white ridge from the nape to the tail: horn spikes, each out of its own fold of skin
    zz=np.linspace(.60,Z[nt][0]+.22,nc); M=Mesh(); W=Mesh(); rn=np.random.default_rng(12); by=[]
    for i,z in enumerate(zz):
        h,back,lean=crest(i/(nc-1),i)
        if h<=.012: continue
        y=surf_y(full,0.,z,.75); h*=1.12; r=.0085+.105*h; o=A([0,y-.014,z]); tip=A([lean*h,h,-h*back]); pa=spline([o,o+tip*[.35,.40,.22]+[0,.008,0],o+tip*[.70,.76,.62],o+tip+[0,.012,0]],7); M+=tube('x',pa,r*A([1.25,1.05,.86,.66,.45,.24,.03]),7,flat=1.); W+=tube('x',[o-[0,.012,.0],o+tip*.03+[0,.010,0],o+tip*.09+[0,.013,0],o+tip*.14+[0,.013,0]],r*A([3.6,2.5,1.6,1.10]),8); by.append((z,y,h))
        if i+1<nc and h>.05:                                                                                   # small spikes between and beside the big ones
            for m in (-1,1): z2=z+(zz[1]-zz[0])*rn.uniform(.25,.75); x2=m*rn.uniform(.016,.034); y2=surf_y(full,x2,z2,.75); M+=tube('x',[(x2,y2-.008,z2),(x2*1.25,y2+.014,z2-.004),(x2*1.5,y2+rn.uniform(.024,.040),z2-.016)],[.0085,.0065,.0006],5) if y2<.70 else Mesh()
    by=A(by) if by else np.zeros((0,3)); foot=lambda p:np.interp(p[:,2],by[::-1,0],by[::-1,1]); hh=lambda p:np.interp(p[:,2],by[::-1,0],by[::-1,2])
    def cp(p,n,k): u=np.clip((p[:,1]-foot(p))/(hh(p)*.95+.01),0,1); t=T_(p,n,'horn',.16,.55,1.35); r=mix(mix(crestc[0],crestc[1],step(.0,.60,u+.25*nz(p,20))),'#f4efe2',step(.6,1.,u)*.5)*(.30+.56*t); return mix(r,'#4a3a22',step(.22,.02,u)*.7+.35*step(.2,.5,nz(p,16,4))*(1-u)),.24
    if len(by): B_=['hips','spine','chest','neck','head']+[f'tail{i+1}' for i in range(nt)]; q.mesh('crest',M,cp,bones=B_,p=6,flesh=False); q.mesh('crestskin',W,lambda p,n,k:(pt(p,n,k)[0]*.85,.12),bones=B_,p=6)
    if extra: extra(c,q,full,L,hd)
    for n in L: c.cut(n,n+'a',.50)
    c.cut('head','neck',.55); c.cut('tail','tail1',.45); nt>3 and c.cut('tail_tip','tail3',.35)
    for n in ('leg_fl','leg_fr'): c.cut('paw_'+n[-1],n+'b',.55)
    # ---- clips
    TL=[f'tail{i+1}' for i in range(nt)]; DI={'leg_fl':0.,'leg_br':.06,'leg_fr':.5,'leg_bl':.56}
    def wag(P,t,a,lift=0.):
        for i,b in enumerate(TL): P.rot(b,lift,a*wave(t,-.11*i)*(1+.15*i),0)
    def base(P,t): b=wave(t/4); P.move('hips',0,(-.045*st['low']+.004*b)*S,0); P.rot('spine',-1.2*b,0,0); P.rot('neck',st['droop']*.5,5*wave(t/8),0); P.rot('head',st['droop']*.5+2*b,7*wave(t/8,.1),3*wave(t/8,.3)); P.rot('jaw',2+2*max(0,b))
    def turned(P,yaw,lift=0.):
        """whole animal turned on the spot, feet with it"""
        R=ry(math.radians(yaw)); o={}
        for l,(u,lo,e) in c.limbs.items(): f=c.h(e)-c.h('hips')*[1,0,1]; d=R@f-f; P.foot(l,d[0],lift*S*(1 if DI[l]<.3 else .3),d[2],yaw=yaw)
    def idle(P,t,u): base(P,t); wag(P,t/8,7*st['sway']); k=max(0,wave((t-5.2)*.55))*step(5.1,5.3,t)*step(7.2,7.,t); plant(P,{'leg_fl':(0,.035*S*k,.02*S*k)})
    clip(c,'idle',8.,idle,loop=True,events={'breath':1.})
    def go(sl,li,am):
        def f(P,t,u):
            P.move('hips',.018*S*wave(u,.25)*am,(-.02-.045*st['low']+.012*wave(u*2))*S,0); P.rot('hips',0,11*am*wave(u,.02),4*am*wave(u,.27)); P.rot('spine',0,-11*am*wave(u,.02),-2*wave(u,.27)); P.rot('chest',2,-11*am*wave(u,.02),-5*am*wave(u,.27)); P.rot('neck',st['droop']*.5-3,7*am*wave(u,.02),0); P.rot('head',st['droop']*.5+3+2*wave(u*2),5*am*wave(u,.02),0); P.rot('jaw',5 if am<1.1 else 16); wag(P,u+.52,13*am,1); gait(P,u,DI,sl*S,li*S*.8,duty=.62,roll=22)
            if st['limp']: P.move('hips',0,-.03*S*st['limp']*max(0,wave(u,.5)),0); P.rot('chest',0,0,5*st['limp']*max(0,wave(u,.5)))
        return f
    w_=1.25/st['step']; clip(c,'walk',w_,go(.34,.09,1.),loop=True,speed=.34*S/(.62*w_),events={'step':.1,'step2':w_*.5+.1}); clip(c,'run',w_*.46,go(.50,.13,1.35),loop=True,speed=.50*S/(.62*w_*.46),events={'step':.05})
    N4={l+'>':(0,0,0) for l in c.limbs}; K=lambda hp=(0,0,0),sp=(0,0,0),nk=(0,0,0),hh=(0,0,0),j=0,fl=(0,0,0),fr=(0,0,0),tl=0:{**N4,'hips@':tuple(S*v for v in hp),'spine':sp,'chest':sp,'neck':nk,'head':hh,'jaw':(j,0,0),'leg_fl>':tuple(S*v for v in fl[:3])+fl[3:],'leg_fr>':tuple(S*v for v in fr[:3])+fr[3:],**{b:(0,tl,0) for b in TL}}
    clip(c,'atk1',1.25,lambda P,t,u:seq(P,t,[(0,K(j=3)),(.45,K((0,-.03,-.14),(-3,-13,0),(-16,-26,0),(-8,-16,-10),20,tl=8)),(.58,K((0,-.01,.20),(3,10,0),(10,14,0),(-8,12,16),52,(0,.05,.16),(0,.0,.05),-6),'snap'),(.66,K((0,-.03,.21),(5,13,0),(14,20,0),(6,18,26),2,(0,0,.18),(0,0,.05),-8),'snap'),(.84,K((0,-.03,.16),(4,8,0),(4,-6,0),(4,-14,-22),2,(0,0,.18),(0,0,.05),4)),(1.25,K(j=3))]),events={'hit':.62})
    def whip(P,t,u):
        y=-26*ease(t/.45) if t<.45 else -26+98*snap((t-.45)/.24) if t<.8 else 72*(1-ease((t-.85)/.6)); tl=24*ease(t/.45) if t<.42 else 24-66*snap((t-.42)/.30) if t<.85 else -42*(1-ease((t-.85)/.5)); P.move('hips',0,-.03*S*ease(t/.4)*(1-ease((t-.9)/.5)),0); P.rot('hips',0,y,0); P.rot('spine',0,.10*y); P.rot('neck',0,-.45*y); P.rot('head',0,-.35*y); P.rot('jaw',16*step(.3,.5,t)*step(1.2,.9,t))
        for i,b in enumerate(TL): P.rot(b,-3 if i==0 else 1.5,tl*(1-.05*i))
        turned(P,y,.09*math.sin(math.pi*lin((t-.42)/.28))+.05*math.sin(math.pi*lin((t-.9)/.5)))
    clip(c,'atk2',1.5,whip,events={'hit':.60})
    def gaze(P,t,u): base(P,0); k=ease(t/.6)*(1-ease((t-5.4)/.6)); w=t/3; P.move('hips',0,0,-.02*S*k); P.rot('spine',-5*k); P.rot('chest',-9*k,5*k*wave(w)); P.rot('neck',-14*k+5*k*wave(w*2,.25),20*k*wave(w),8*k*wave(w)); P.rot('head',18*k+4*k*wave(w*2),-14*k*wave(w,-.05),-16*k*wave(w,.05)); P.rot('jaw',(9+4*wave(t*1.5))*k); P.rot('dewlap',-24*k*abs(wave(t*.9))); wag(P,w*1.,14*k); plant(P,{'leg_fl':(0,0,.02*S*k),'leg_fr':(0,0,.02*S*k)})
    clip(c,'sig_gaze',6.,gaze,loop=True,events={'charm':1.})
    react(c,lambda P,t:base(P,t),amp=.75,dur=.5,tail='tail1')
    def die(P,t,u):
        k=ease(t/.55); r=ease((t-.5)/.65); f=ease((t-1.1)/.5); b=.05*math.sin(math.pi*lin((t-1.15)/.3)); P.move('hips',-.16*S*r,(-.12*k*(1-r)-(.262-.205*G)*r+b*.4)*S,0); P.rot('hips',0,5*k,86*r); P.rot('spine',-7*r,0,3*r); P.rot('chest',-9*r); P.rot('neck',-22*k*(1-r)-16*r,12*wave(t*1.3)*(1-f),0); P.rot('head',14*r,10*wave(t*1.7)*(1-f),-10*r); P.rot('jaw',30*k-12*f)
        for i,b_ in enumerate(TL): P.rot(b_,0,(16*wave(t*1.2,-.1*i))*(1-f)*k,-14*r if i==0 else 0); P.rot(b_,-5*f)
        plant(P) if r<=.02 else [tuck(P,min(1,r),reach=.95-.15*f if l[-1]=='l' else .45,down=(.20 if l[-1]=='l' else .17)*S,only=(l,),curl=14 if l[-1]=='l' else 40) for l in c.limbs]
    clip(c,'die',2.6,die); st['own'] and st['own'](c,S,K,base,wag,plant); return c
def tuatara_king():
    """idol of the lizard men: gold through his crest, a collar of obsidian and bronze"""
    cr=lambda u,i:((.085+.105*math.sin(math.pi*min(1,u*1.7+.12)) if u<.52 else .10*(1-u)+.035)*(.45 if i in (7,) else 1),.55,.10*(-1)**i*.4)
    def ov(p,n,k,r,g):
        z,y=p[:,2],p[:,1]; mk=step(.35,.65,n[:,1]); f=worley(p*A([22,22,22])); r=mix(r,'#a88a3a',step(.30,.12,f[0])*step(.05,.40,nz(p,5,21))*step(.12,.24,y)*.85); r=mix(r,'#8a2f22',step(.012,.005,np.abs(np.abs(p[:,0])-.055-.012*np.sin(z*60)))*mk*step(-.45,-.38,z)*step(.36,.30,z)*step(-.2,.1,nz(p,26))*.8); return r,g,0*z   # ritual ochre lines along the back
    def ex(c,q,full,L,hd):
        G_=lambda p,n,k:(c_metal(p,n,'#d0a03c','#5a6a3a',.35,2),.75); M=Mesh(); zz=np.linspace(.60,-1.30,22)
        for i in (2,3,4,6,8,9):
            z=zz[i]; h=cr(i/21,i)[0]; y=surf_y(full,0.,z,.75)+h*.50; r=.026; M+=tube('x',[A([math.sin(a)*r*(1 if i%2 else -1)+(.004),y+math.cos(a)*r*.9-.012,z-h*.16+.004]) for a in np.linspace(0,2*math.pi,9)],.0048,4,cap=False)
        q.mesh('gold',M,G_,bones=['hips','spine','chest','neck','head'],p=6,dens=.8); PL=[]; o=A([0,.300,.405]); ax=unit(A([0,.22,1])); X=A([1,0,0]); Y=np.cross(ax,X); Y=Y if Y[1]>0 else -Y; col_=Mesh(); st_=Mesh(); N=16
        def ring(a,oz,off=0.):
            d=X*math.sin(a)+Y*math.cos(a); t=np.linspace(.05,.20,90); v=o+ax*oz+d*t[:,None]; k=int(np.argmax(trunk_(v)>0)); return o+ax*oz+d*(t[k]+off),d
        trunk_=lambda v:full(v)
        for j in range(N):
            if abs(j-N/2)<2: continue                                                       # open at the throat, like a torc
            a0,a1=2*math.pi*(j-.46)/N,2*math.pi*(j+.46)/N; P4=[]
            for off in (.020,-.012):
                for a,z in ((a0,.034),(a1,.034),(a1,-.034),(a0,-.034)): P4.append(ring(a,z,off)[0])
            F=[[0,1,2],[0,2,3],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]]; V=A(P4); c0=V.mean(0); F=[f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-c0)>0 else f[::-1] for f in F]; col_.add('x',V,F,np.zeros((8,2)))
            if j%2==0: b,d=ring(2*math.pi*j/N,0,.020); s_=sphere('x',.017,6,4).scale(1,1,1); st_+=s_.move(*(b-[0,.017,0]))
        q.mesh('collar',col_,lambda p,n,k:(mix(c_metal(p,n,'#a8742c','#3f6a50',.6,5),'#2a1a10',step(.02,.0,np.abs(worley(p*60)[0]-.35))*.6),.6),rigid='neck',crease=30); q.mesh('stones',st_,lambda p,n,k:(mix('#1a1022','#7a3fd0',step(.3,.95,n[:,1]+.4*n[:,2])*.8),.97,step(.4,1.,n[:,1])*.15),rigid='neck')
    def own(c,S,K,base,wag,plant):
        def f(P,t,u):                                                                   # lizard push-ups, then the roar
            base(P,0); k=ease(t/.3)*(1-ease((t-2.7)/.5)); b=abs(wave(t*.9))*step(1.75,1.6,t); r=ease((t-1.7)/.25)*(1-ease((t-2.6)/.4)); P.move('hips',0,.03*S*k,0); P.rot('spine',-9*k*b-8*r); P.rot('chest',-13*k*b-14*r); P.rot('neck',-10*k-14*r); P.rot('head',10*k-12*r,0,6*wave(t*8)*r); P.rot('jaw',46*r+4*k); P.rot('dewlap',-18*k*b); wag(P,t*.7,12*k,-3*k); plant(P)
        clip(c,'sig_bellow',3.2,f,events={'voice':1.8})
    return tuatara('tuatara_king','The King Under Violet Fog','Idol of the lizard men, fed on virgins and later on rats. Still wears the collar and the gold.',S=1.06,G=1.10,B=.25,jowl=1.22,wattle=1.2,base='#5b6030',dark='#1b200d',alt='#8d6f36',belly='#b8a672',crest=cr,nc=22,over=ov,extra=ex,sty=dict(own=own,step=.9))
def tuatara_scar():
    """lean, slate blue, bitten and shot at: no tail tip, one eye, two toes gone"""
    rn=np.random.default_rng(3); gone={4,5,9,13,14}; cr=lambda u,i:(0. if i in gone else (.075+.05*math.sin(math.pi*u*1.2))*(.45 if i in (3,10) else 1),.60,.25*((i*7)%5-2)/2)
    CL=[(A([.13,.42,.12-.045*j]),A([.235,.20,-.01-.055*j])) for j in range(4)]+[(A([-.02,.45,.80]),A([-.115,.33,.63]))]
    def sc(p,d):
        for a,b in CL: d=smax(d,-cap(p,a,b,.0095,.006),.010)
        return d+.010*step(.05,.0,np.abs(p[:,2]+1.12))*noise3(p*40)
    def ov(p,n,k,r,g):
        w=np.min([sd_capsule(p,a,b,0) for a,b in CL],0); r=mix(r,'#b57a72',step(.026,.010,w)*.9); r=mix(r,'#6a2a2a',step(.010,.004,w)*.8); st=step(-1.00,-1.07,p[:,2]+.03*noise3(p*20)); r=mix(r,photo(p,n,'flesh_raw',.22)*[.85,.62,.58],st*.9); r=mix(r,'#7a2f2c',st*step(.1,.4,nz(p,30))*.7); return r,g+.2*st,0*w
    def ex(c,q,full,L,hd):
        for j,(x,z,d) in enumerate(((.10,-.20,(.5,.9,-.5)),(.14,-.05,(.8,.7,-.2)),(-.08,.12,(-.3,1,-.6)))):
            a=A([x,surf_y(full,x,z,.8),z]); d=unit(d); X=unit(np.cross(d,[0,0,1])); Y=np.cross(d,X); M=tube('x',[a-d*.03,a+d*.09,a+d*.13],[.0085,.0080,.0080],5)
            for o in (X,-X,Y): M+=tube('x',[a+d*.075+o*.006,a+d*.105+o*.026,a+d*.150+o*.022],[.003,.011,.003],4,flat=.3,cap=False)
            q.mesh(f'bolt{j}',M,lambda p,n,k,a=a,d=d:(mix(c_wood(p,n,'#7a5a36','#33200f',d),'#a02c20',step(.004,.010,np.linalg.norm((p-a)-((p-a)@d)[:,None]*d,axis=1)-.006)*step(.07,.08,(p-a)@d)),.2),bones=['hips','spine'],p=6)
        a,b=c.h('leg_blb')/c.S_,c.h('leg_blc')/c.S_; o=a+(b-a)*.72; d=unit(b-a); X=unit(np.cross(d,[0,0,1])); Y=np.cross(d,X); M=tube('x',[o+X*math.cos(t)*.046+Y*math.sin(t)*.046 for t in np.linspace(0,2*math.pi,11)],.011,6,cap=False); e=o+Y*.054; q.bone('chain','leg_blb',e,e+[0,-.07,-.05],.02,spring=(.05,.08,1.),skin=False); C=Mesh()
        for i in range(4): y=e-[0,.036*i+.010,0]; w=A([.012,0,0]) if i%2 else A([0,0,.012]); C+=tube('x',[y+[0,.024,0],y+w+[0,.010,0],y+w-[0,.010,0],y-[0,.024,0],y-w-[0,.010,0],y-w+[0,.010,0],y+[0,.024,0]],.0052,4,cap=False)
        me=lambda p,n,k:(c_metal(p,n,'#6d6a62','#7a3a18',.65,2),.45); q.mesh('shackle',M,me,rigid='leg_blb'); q.mesh('chain',C,me,rigid='chain',dens=.8)
    def own(c,S,K,base,wag,plant):
        def f(P,t,u): base(P,0); k=ease(t/.3)*(1-ease((t-1.9)/.5)); w=wave(t*3.1); P.move('hips',.02*S*w*k,-.02*S*k,-.05*S*k); P.rot('spine',-4*k,8*w*k,0); P.rot('chest',4*k,9*w*k,4*w*k); P.rot('neck',10*k,22*w*k,14*w*k); P.rot('head',4*k,24*wave(t*3.1,-.08)*k,26*w*k); P.rot('jaw',12*k*abs(w)); wag(P,t*1.55,16*k); plant(P)
        clip(c,'sig_thrash',2.4,f,events={'voice':.3,'hit':.6})
    return tuatara('tuatara_scar','Half-Tail','The one who fights the others. No tail tip, one eye, gnome bolts in his back and a shackle he tore out of the wall.',S=1.0,G=.90,jowl=.85,wattle=.4,folds=1.2,base='#535a40',dark='#171b15',alt='#75624a',belly='#98907a',crest=cr,crestc=('#7d7060','#e6dfd0'),stump=3,sculpt=sc,toes={'leg_fr':(0,1)},eye=dict(iris='#a24cff',white='#4a3068',glow=.65,one={'r':dict(iris='#8d8f98',white='#a7a6a8',pupil='none',glow=0.)}),over=ov,extra=ex,sty=dict(step=1.2,limp=.9,sway=1.4,own=own))
def tuatara_gravid():
    """terracotta mother, belly full of eggs, first child already riding"""
    EG=[(.262,.160,-.10),(.292,.150,.0),(.270,.165,.09),(.250,.250,-.06),(.255,.250,.05)]
    def sc(p,d):
        a=sym(p)
        for v in EG: d=smin(d,ell(a,v,(.050,.058,.056)),.045)
        return d
    def ov(p,n,k,r,g):
        f1,f2,i=worley(p*A([10.5,10.5,10.5])+.25*noise3(p*14)[:,None]); up=step(-.25,.2,n[:,1])*step(.06,.16,p[:,1]); r=mix(r,r*1.25+A([.20,.17,.07]),step(.42,.30,f1)*up*(i>.25)*.60); r=mix(r,'#33240f',step(.24,.14,f1)*up*(i>.25)*.7); r=mix(r,'#d98f86',step(.05,.015,np.min([np.linalg.norm(np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1)-A(v),axis=1) for v in EG],0)-.045)*step(.25,-.3,n[:,1])*.45); return r,g,0*f1
    def ex(c,q,full,L,hd):
        z=.02; y=surf_y(full,.0,z,.8)+.030; x=.075; y=surf_y(full,x,z,.8); q.bone('baby','spine',(x,y,z),(x,y+.05,z+.14),.05,spring=(.7,.3,.1),skin=False); o=A([x,y+.022,z]); M=tube('x',[o+v for v in spline([(.02,.010,-.20),(-.02,.004,-.13),(.0,.012,-.06),(.0,.020,.0),(0,.030,.055),(0,.050,.095),(0,.056,.125),(0,.050,.160)],12)],[.003,.007,.011,.017,.022,.026,.026,.021,.020,.024,.021,.009],7)
        for m in (1,-1):
            for zz,f in ((.050,1),(-.035,-1)): M+=tube('x',[o+[m*.014,.024,zz],o+[m*.045,.024,zz+.010*f],o+[m*.052,-.012,zz+.028*f],o+[m*.066,-.020,zz+.045*f]],[.010,.0085,.007,.004],5)
            M+=sphere('x',.0105,6,5).move(*(o+[m*.017,.052,.130]))
        for i in range(7): M+=fin(o+[0,.034+.022*step(.0,.09,A([-.05+.022*i]))[0]+.006,-.05+.022*i],.020,.010,.004,.5)
        eye=[o+[m*.017,.0625,.130] for m in (1,-1)]
        def bp(p,n,k): r=c_scales(p,n,'#c98a4e','#6a3a20',.009,3); r=mix(r,'#f2dcae',step(.42,.36,worley(p*34)[0])*.9); e=np.min([np.linalg.norm(p-v,axis=1) for v in eye],0)<.0125; q_=np.min([np.linalg.norm(p-v-A([(.0085 if v[0]>x else -.0085),.002,.006]),axis=1) for v in eye],0); r=np.where(e[:,None],mix('#a86cff','#140820',step(.0055,.0040,q_)),r); return r,np.where(e,.95,.35),e*.4
        q.mesh('hatchling',M,bp,rigid='baby',dens=2.2); S_=[]; rn=np.random.default_rng(9)                          # nest straw on her back
        for j in range(16): x_,z_=rn.uniform(-.13,.10),rn.uniform(-.30,.25); a=A([x_,surf_y(full,x_,z_,.8),z_]); g=rn.uniform(0,6.28); S_.append((a+[0,.002,0],a+A([math.cos(g)*.08,.012+.02*rn.random(),math.sin(g)*.08]),.0048))
        q.mesh('straw',spikes(S_,3),lambda p,n,k:(mix('#d2b968','#6e5426',.4+nz(p,20)),.2),bones=['hips','spine','chest'],dens=.6)
    def own(c,S,K,base,wag,plant):
        def f(P,t,u): base(P,0); k=ease(t/.5)*(1-ease((t-3.4)/.6)); w=(t*1.3)%2; a=math.sin(math.pi*(w%1))*k; P.move('hips',.025*S*k*(1 if w<1 else -1)*abs(a),-.02*S*k,.02*S*k); P.rot('hips',4*k,0,5*a*(1 if w<1 else -1)); P.rot('chest',0,14*k,0); P.rot('neck',-6*k,34*k,0); P.rot('head',4*k,30*k,-8*k); P.rot('jaw',6*k); wag(P,t*.5,10*k,-2*k); plant(P,{'leg_bl':(0,.07*S*a*(w<1),(-.14*(w%1)+.05)*S*k*(w<1)),'leg_br':(0,.07*S*a*(w>=1),(-.14*(w%1)+.05)*S*k*(w>=1))})
        clip(c,'sig_nest',4.,f,events={'step':.4})
    return tuatara('tuatara_gravid','Mother Brood','Full of eggs, short of temper. One hatchling rides on her back and does everything she does.',S=1.02,G=1.10,B=1.0,jowl=1.0,snout=1.05,wattle=.9,folds=.7,base='#6e6434',dark='#2b2410',alt='#9a6c38',belly='#cdb684',crest=lambda u,i:(.040+.030*math.sin(math.pi*u),.15,0.),nc=26,sculpt=sc,over=ov,extra=ex,sty=dict(step=.75,low=.05,sway=.8,own=own))
def tuatara_blind():
    """ash white, oldest of them, milk in the eyes, skin two sizes too big, a bell so that nobody trips over her"""
    cr=lambda u,i:(.085+.075*math.sin(math.pi*min(1,u*1.5)),1.25,.85*(1 if (i*5)%3 else -.7))
    def ov(p,n,k,r,g):
        r=mix(r,'#7f8f5c',step(.12,.5,nz(p,7,31))*step(-.1,.5,n[:,1])*.55); r=mix(r,'#e9e2d0',step(.30,.55,nz(p,12,14))*.6); r=mix(r,'#8a6f86',step(.15,.5,nz(p,10,19))*step(.29,.17,p[:,1])*.45); a=np.abs(p[:,0]); t=step(.013,.005,np.abs(a-.082-.010*np.sin(p[:,1]*70)))*step(.38,.35,p[:,1])*step(.19,.23,p[:,1])*step(.045,.02,np.abs(p[:,2]-.685)); r=mix(r,'#f4eef4',t*.85); return r,g+.4*t,0*a
    def ex(c,q,full,L,hd):
        o=A([0,.300,.395]); M=[]; ax=unit(A([0,.25,1])); X=A([1.,0,0]); Y=-np.cross(ax,X); Y=Y if Y[1]>0 else -Y
        for a in np.linspace(0,2*math.pi,19): d=X*math.sin(a)+Y*math.cos(a); t=np.linspace(.05,.33,110); v=o+d*t[:,None]; k=np.argmax(full(v)>0); M.append(o+d*(t[k]+.006))
        q.mesh('rope',tube('x',M,.0125,5,cap=False),lambda p,n,k:(mix('#8a6f46','#3a2a18',.5+.5*np.sin((p[:,0]+p[:,1]*1.3+p[:,2])*260)),.15),bones=['chest','neck','dewlap'],p=6); b=M[9]; q.bone('bell','dewlap',b,b-[0,.075,0],.04,spring=(.06,.08,1.),skin=False)
        B=lathe('x',[(.050,-.120),(.046,-.112),(.034,-.085),(.030,-.055),(.022,-.036),(.008,-.030),(.008,-.012),(.001,-.008)],10)+lathe('x',[(.001,-.050),(.028,-.056),(.041,-.112),(.050,-.120)],10).flip()+sphere('x',.013,6,5).move(0,-.128,0)
        q.mesh('bell',B.scale(.62,.62,.62).move(*b),lambda p,n,k:(c_metal(p,n,'#a8803c','#3f7a62',.6,4),.6),rigid='bell',dens=1.2)
    def own(c,S,K,base,wag,plant):
        def f(P,t,u):
            base(P,0); k=ease(t/.6)*(1-ease((t-4.3)/.7)); w=wave(t*.42); fl=max(0,wave(t*1.25))*k; P.move('hips',0,-.02*S*k,.02*S*k); P.rot('chest',7*k,9*w*k,0); P.rot('neck',16*k,20*w*k,0); P.rot('head',-14*k+5*k*wave(t*2.5),20*wave(t*.42,-.06)*k,12*w*k); P.rot('jaw',9*k); P.move('tongue',0,-.003*S*fl,.15*S*fl); P.rot('tongue',14*fl*wave(t*5)); wag(P,t*.3,12*k); plant(P)
        clip(c,'sig_sniff',5.,f,events={'bell':.6})
    return tuatara('tuatara_blind','Old Milk','So old that the violet went out of her eyes. Smells you. The priests tied a bell to her.',S=.97,G=.86,jowl=1.05,snout=.95,wattle=1.35,folds=1.9,base='#8a8a6a',dark='#3f3f30',alt='#a3906c',belly='#c6bb9a',crest=cr,eye=dict(iris='#c3aeea',white='#8a78b0',pupil='none',glow=.32),over=ov,extra=ex,sty=dict(step=.7,droop=7,sway=1.7,low=.1,own=own))
TUATARAS=[tuatara_king,tuatara_scar,tuatara_gravid,tuatara_blind]
ALL=[crab_spider]+BEETLES+TUATARAS
