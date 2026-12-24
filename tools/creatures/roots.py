"""Plants that act: the Evil Stump (final boss), the talking root faces, the grabbing root, the black ivy, the rock pixie."""
from creatures.anim import *
# ===================================================================== tools shared by everything that grows (jungle.py uses them too)
def aa(axis,deg):
    x,y,z=unit(axis); a=math.radians(deg); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return I3+math.sin(a)*K+(1-math.cos(a))*(K@K)
def minrot(u,v):
    """smallest turn that brings direction u to v"""
    c=float(u@v); w=np.cross(u,v)
    if c<-.9995: return aa(np.cross(u,[.31,.8,.52]),180)
    K=A([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return I3+K+K@K/(1+c)
class Vine:
    """a root along a spline: twisted strands, knots. sdf(p) for sculpting, coord(p)-> s 0..1 along it, angle round it, distance/radius for painting"""
    def __init__(v,ctrl,rad,M=34,n=4,tw=9.,ridge=.22,knob=.22,seed=0,flat=1.):
        v.Q=A(spline([A(x,float) for x in ctrl],M)); v.M=M; t=np.linspace(0,1,M); r=np.interp(t,np.linspace(0,1,len(rad)),rad); v.R=r*(1+knob*noise3(np.stack([t*len(ctrl)*2.4+seed*3.1,t*0+seed,t*0],1))); v.n,v.tw,v.ridge,v.seed=n,tw,ridge,seed
        T=np.gradient(v.Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; v.T=T; N=[unit(np.cross(T[0],[.3,.1,.9]))]
        for i in range(1,M): x=N[-1]-T[i]*(N[-1]@T[i]); N.append(unit(x))
        v.N=A(N); v.B=np.cross(T,v.N)
    def near(v,p):
        best=np.full(len(p),1e9); D=best.copy(); S=np.zeros(len(p)); 
        for i in range(v.M-1):
            a=v.Q[i]; ab=v.Q[i+1]-a; q=p-a; h=np.clip(q@ab/(ab@ab),0,1); d=np.linalg.norm(q-h[:,None]*ab,axis=1); k=d-(v.R[i]+(v.R[i+1]-v.R[i])*h); j=k<best; best=np.where(j,k,best); D=np.where(j,d,D); S=np.where(j,i+h,S)
        i=np.minimum(S.astype(int),v.M-2); h=(S-i)[:,None]; q=p-(v.Q[i]*(1-h)+v.Q[i+1]*h); N=v.N[i]*(1-h)+v.N[i+1]*h; B=v.B[i]*(1-h)+v.B[i+1]*h; return S/(v.M-1),np.arctan2((q*B).sum(1),(q*N).sum(1)),D,np.interp(S,np.arange(v.M),v.R)
    def sdf(v,p):
        s,a,D,R=v.near(p); f=fold(a*v.n+s*v.tw*2+1.3*np.sin(s*17+v.seed),.8); return (D-R*(1+v.ridge*(f-.62)*1.15))*.86
    def coord(v,p): s,a,D,R=v.near(p); return s,a,D/R
def grow_bones(c,pre,parent,curve,n,r0,r1,end=None,skin=False):
    """n bones along a curve; returns names"""
    Q=A(spline([A(x,float) for x in curve],80)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; J=np.stack([np.interp(np.linspace(0,L[-1],n+1),L,Q[:,k]) for k in range(3)],1); out=[]
    for i in range(n): c.bone(f'{pre}_{i}',parent if i==0 else out[-1],J[i],J[i+1],r0+(r1-r0)*i/max(1,n-1),skin=skin); out.append(f'{pre}_{i}')
    return out
def follow(P,names,curve,floor=None,k=1.):
    """lay a chain of bones along a curve (absolute points, first point = where the chain starts; the curve is moved to where the parent has carried the start)"""
    c=P.c; pr=c.B(names[0])['p']; Rp,Pp=P.world(pr) if pr else (I3,np.zeros(3)); b0=c.h(names[0]); pos=Pp+Rp@(b0-(c.h(pr) if pr else 0)); Q=A(spline([A(x,float) for x in curve],60)); Q=Q+(pos-Q[0])*(1-np.linspace(0,1,60)[:,None]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; acc=0
    e=unit(Q[-1]-Q[-4])
    for nm in names:
        b=c.B(nm); u=b['t']-b['h']; l=np.linalg.norm(u); acc+=l; tg=A([np.interp(acc,L,Q[:,i]) for i in range(3)])+e*max(0,acc-L[-1]); d=unit(tg-pos); q=pos+d*l
        if floor is not None:
            f=max(floor,b['r']*.75)
            if q[1]<f: h=np.clip(f-pos[1],-l*.98,l*.98); g=unit(A([d[0],1e-6,d[2]+1e-6])*[1,0,1]); d=unit(g*math.sqrt(l*l-h*h)+A([0,h,0])); q=pos+d*l
        cur=Rp@(u/l); R=minrot(cur,d)@Rp; P.R[nm]=Rp.T@R; Rp=R; pos=q
    return pos
def kcurve(t,keys,lag=.03):
    """keyed curves [(time,points,'snap'),..]; every point further out arrives a little later: the whip"""
    n=len(keys[0][1]); out=[]
    for k in range(n):
        tt=t-lag*k; i=0
        while i<len(keys)-2 and tt>keys[i+1][0]: i+=1
        a,b=keys[i],keys[i+1]; f={'snap':snap,'ease':ease,'lin':lin}[b[2] if len(b)>2 else 'ease']((tt-a[0])/max(1e-6,b[0]-a[0])); out.append(A(a[1][k],float)*(1-f)+A(b[1][k],float)*f)
    return out
def felt_hat(o,up,h=.24,r=.075,droop=(0,0,1),k=.5,seed=0,seg=8,flat=1.):
    """pointy gnome hat: open brim at o, axis up, the tip falls over towards droop"""
    r_=np.random.default_rng(seed); up=unit(up); C=[A(o,float)]; d=up.copy(); n=5
    for i in range(n): d=unit(d+A(droop,float)*k*(i/n)**1.2+r_.normal(0,.07,3)); C.append(C[-1]+d*h/n)
    R=r*A([1.12,.95,.74,.50,.26,.03])*(1+r_.normal(0,.04,6)); return tube('x',[C[0]-up*.012]+C,np.r_[r*.98,R],seg,cap=False)
def p_felt(base='#a81c14',dark='#3c0806',o=(0,0,0),up=(0,1,0),band=None,patch=None,seed=0):
    def f(p,n,k):
        c=c_cloth(p,n,base,dark,seed,worn='#d06a4a'); h=(p-A(o,float))@unit(up); c=mix(c,dark,step(.1,.55,nz(p,16,seed))*.55); c=mix(c,'#241a10',step(.25,.6,nz(p,9,seed+4))*.6)
        if band: c=np.where((np.abs(h-.020)<.011)[:,None],mix(band,dark,.35+.4*nz(p,60)),c)
        if patch: q=np.linalg.norm(p-A(patch[0],float),axis=1); c=mix(c,patch[1],step(patch[2],patch[2]*.86,q)); c=mix(c,'#d8c890',(np.abs(q-patch[2]*.93)<.003)*(np.sin(np.arctan2(*(p-A(patch[0],float))[:,[0,1]].T)*18)>0)*.9)
        return c,.08
    return f
def p_bark(p,n,k,seed=0,base='#33271f',dark='#0f0b09',hi='#7b6958',moss=.5):
    g=nz(p,7,seed); f1,f2,w=worley(p*[26,9,26]+seed); c=ramp(np.clip(.42+.5*g+.55*k.cav+.12*np.sin(w*40),0,1),dark,base,mix(base,hi,A([.45]))[0],hi); c=mix(c,dark,step(.13,.0,f2-f1)*.55); c=mix(c,'#5a4a5c',step(.15,.6,nz(p,4,seed+9))*.35)
    m=step(.05,.55,nz(p,6,seed+3)+.55*k.up-.35)*moss; c=mix(c,mix('#2c3a10','#7c8a2c',.5+.8*nz(p,60,seed)),m); l=worley(p*11+seed*2)[0]; c=mix(c,mix('#8f9c84','#c4c6a4',.5+nz(p,90)),step(.24,.17,l+.10*nz(p,50))*step(0,.4,nz(p,3,seed+5))*.8); return c
def candle(o,h=.10,r=.017,seed=0):
    r_=np.random.default_rng(seed); o=A(o,float); a=r_.normal(0,.004,2); m=tube('x',[o-[0,.02,0],o+[0,.004,0],o+[a[0],h*.55,a[1]],o+[a[0],h,a[1]],o+[a[0],h-.004,a[1]]],[r*1.7,r*1.35,r*1.02,r*.95,r*.3],5,cap=False)
    for i in range(1): t=r_.uniform(-.9,.9); q=A([math.sin(t),0,math.cos(t)])*r*.95; m+=tube('x',[o+[a[0],h,a[1]]+q*.9,o+[a[0],h*.72,a[1]]+q*1.15,o+[a[0],h*r_.uniform(.2,.5),a[1]]+q*1.12],[r*.25,r*.36,r*.1],3,cap=False)
    return m,tube('x',[o+[a[0],h-.002,a[1]],o+[a[0],h+.012,a[1]],o+[a[0]*1.4,h+.026,a[1]],o+[a[0]*1.8,h+.052,a[1]]],[.003,.0095,.0085,.0008],4,cap=False)
def p_wax(p,n,k): return mix('#d8c08a','#8a5a2c',step(-.2,.6,nz(p,30))*.8+.3*(k.ao<.6)),.55,.05
def p_flame(o): return lambda p,n,k:(ramp(np.clip((p[:,1]-o)/.05,0,1),'#3a5adc','#ffd060','#ffe9a0','#ff8a20'),.1,np.ones(len(p)))
def splinter(a,b,r,seg=4): a,b=A(a,float),A(b,float); return tube('x',[a,a+(b-a)*.45,b],[r,r*.72,r*.06],seg)

# ===================================================================== THE EVIL STUMP
def stump():
    c=Creature('stump','The Evil Stump','roots','a60',32,gore='root',note='A child cried here so long that the tree learned it. It feeds on tears, hats and gnomes. Ten roots; it laughs when you cut one.',weapon='roots',mass=900); c.H=1.45
    c.bone('hips',None,(0,0,0),(0,.13,0),.40); c.bone('head','hips',(0,.13,0),(0,.93,0),.34); F=A([0,.53,0])
    c.face(eye=(.108,.485,.305),jaw=((0,.40,.06),(0,.13,.34)),mouth=(0,.285,.36),soft=.022)
    # ---- roots: azimuth, radii, bones, points (out, sideways, up)
    RT=[('r0',57,(.115,.082,.066,.056,.050,.034),6,[(.30,0,.13),(.56,.02,.14),(.86,.08,.42),(.90,.05,.95),(1.06,-.05,1.30),(1.42,-.05,1.20)]),     # the stabber
        ('r1',-53,(.110,.085,.068,.055,.044,.036),6,[(.30,0,.13),(.58,-.05,.10),(.95,-.12,.20),(1.15,-.08,.60),(1.28,.05,.86),(1.55,.12,.76)]),      # the hand
        ('r2',84,(.115,.085,.066,.048,.032,.013),6,[(.30,0,.13),(.60,0,.085),(.98,.22,.07),(1.38,-.06,.07),(1.72,-.16,.16),(1.72,.08,.46)]),
        ('r3',-86,(.120,.090,.070,.050,.034,.012),6,[(.30,0,.13),(.60,.05,.085),(1.0,-.22,.07),(1.36,.10,.06),(1.74,.14,.08),(1.98,-.06,.26)]),
        ('r4',126,(.105,.078,.060,.048,.036,.020),6,[(.28,0,.13),(.56,0,.22),(.78,0,.72),(.70,-.06,1.28),(.86,-.12,1.62),(1.20,-.16,1.50)]),          # the puppeteer
        ('r5',-124,(.105,.080,.062,.048,.036,.020),6,[(.28,0,.13),(.56,0,.20),(.86,.05,.58),(.92,.10,1.08),(.72,.16,1.42),(.82,.22,1.74)]),          # the candle bearer
        ('r6',158,(.105,.080,.060,.045,.030,.010),6,[(.28,0,.13),(.62,0,.08),(1.02,.18,.07),(1.36,-.12,.06),(1.66,-.10,.10),(1.86,.12,.30)]),
        ('r7',-162,(.110,.088,.070,.054,.036,.014),6,[(.28,0,.13),(.54,0,.26),(.60,.02,.82),(.42,.08,1.30),(.40,.16,1.66),(.70,.26,1.86)]),
        ('r8',14,(.060,.046,.036,.028,.021,.011),5,[(.33,.04,.10),(.56,.10,.06),(.80,.14,.16),(.82,.12,.42),(.66,.08,.55),(.475,.04,.535)]),         # wipes its tears
        ('r9',-13,(.065,.050,.040,.031,.024,.012),5,[(.33,-.03,.10),(.60,-.10,.06),(.90,-.12,.05),(1.10,.06,.055),(1.00,.24,.075),(.80,.20,.10)])]    # rocks its doll
    def W(az,v): a=math.radians(az); return A([math.sin(a)*v[0]+math.cos(a)*v[1],v[2],math.cos(a)*v[0]-math.sin(a)*v[1]])
    RC={n:[W(az,v) for v in pts] for n,az,_,_,pts in RT}; NB={n:nb for n,_,_,nb,_ in RT}; CH={}; VN={}
    for i,(n,az,rad,nb,_) in enumerate(RT): CH[n]=grow_bones(c,n,'hips',RC[n],nb,rad[0]*.9,rad[-1]*1.3); VN[n]=Vine(RC[n],rad,40,4 if rad[0]>.07 else 3,8+i%3*3,.26,.24,i)
    # ---- the trunk: black bark, torn open round the face, splintered at the back where the axe once won
    ang=[az for _,az,_,_,_ in RT[:8]]; top=lambda x,z:.86+.10*x-.20*z+.03*np.sin(np.arctan2(x,z)*5+1)
    fe=lambda p:np.sqrt((p[:,0]/.262)**2+((p[:,1]-.535)/.335)**2)
    def trunk(p):
        x,y,z=p.T; th=np.arctan2(x,z); rr=np.hypot(x,z); n=noise3(np.stack([np.sin(th)*2.,y*1.7,np.cos(th)*2.],1)+3); R=.370+.13*np.exp(-np.maximum(y,0)*4.5)+.07*step(.55,.95,y)+.045*np.sin(2*th+.6+y*1.5)*(z<.1)+.03*np.sin(3*th+1)+.02*n
        fl=sum(np.exp(-((((th-math.radians(a)+np.pi)%(2*np.pi))-np.pi)/.21)**2) for a in ang); R=R+.12*fl*np.exp(-np.maximum(y,0)*6.); g=fe(p); fr=z>0; R=R+fr*(.060*np.exp(-((g-1.13)/.13)**2)); bark=.042*np.where(fr,step(1.02,1.35,g),1.)
        d=(rr-R)*.82-bark*(fold(th*17+4.*n+1.3*np.sin(y*8),.75)-.5); d=smax(d,y-top(x,z)-.03*noise3(p*9),.014); d=smax(d,-np.maximum(rr-.275-.03*n,-(y-(top(x,z)-.045-.10*np.clip(-z,0,.3)))),.016)
        for a,h,w,l in ((172,1.42,.062,.10),(196,1.16,.060,.06),(146,1.14,.050,.03),(222,1.30,.050,.09),(104,1.06,.045,.05),(256,1.10,.045,.08)): t=math.radians(a); e=A([math.sin(t),0,math.cos(t)]); d=smin(d,cap(p,e*.335+[0,.72,0],e*(.355+l)+[0,h,0],w*1.35,.006),.02)       # splinters
        kn=ell(p,(-.375,.70,.13),(.075,.085,.09)); d=smin(d,kn,.04); d=smax(d,-ell(p,(-.445,.705,.15),(.034,.044,.05)),.012)                                                     # a knot-hole
        d=smax(d,-(np.maximum(ell(p,(0,.535,.34),(.250,.322,.21)),-z)),.02); return np.maximum(d,-y-.01)
    def ptrunk(p,n,k):
        x,y,z=p.T; rgb=p_bark(p,n,k,1,moss=.75); rr=np.hypot(x,z); tp=(y>top(x,z)-.075)&(rr<.33)&(n[:,1]>.35); ring=.5+.5*np.sin(rr*150+5*noise3(p*9)); wood=mix('#a8804a','#5a3818',ring*.7+.4*nz(p,14)); wood=mix(wood,'#1c100a',step(.10,.02,rr)*.8+.8*(np.abs(np.sin(np.arctan2(x,z)*2.5+.8+nz(p,5)))<.05)); rgb=np.where(tp[:,None],wood,rgb)
        sp=step(.93,1.06,y+.05*nz(p,30))*(rr>.3); rgb=mix(rgb,mix('#c09458','#6a4420',.5+.5*np.sin(np.arctan2(x,z)*90+3*nz(p,9))),sp*.85); g=fe(p); cal=np.exp(-((g-1.05)/.13)**2)*(z>.1); rgb=mix(rgb,mix('#8a6440','#3c2616',.5+.7*np.sin(g*70+4*nz(p,8))),cal*.75)
        sap=step(.50,.62,noise3(p*[24,2.2,24]+4)+.12*step(.8,.3,y))*(~tp); rgb=mix(rgb,mix('#4a1c06','#a85a14',step(.55,.75,noise3(p*[24,2.2,24]+4))),sap*.85); return rgb,.12+.75*sap
    c.part('trunk',trunk,(-.72,-.01,-.72),(.72,1.46,.72),.0125,1650,ptrunk,bones=['hips','head'],dens=.95,bump=lambda p:.004*fold(np.arctan2(p[:,0],p[:,2])*62+6*noise3(p*7)+3*np.sin(p[:,1]*21))+.003*nz(p,45),p=3,jaw=False)
    # ---- the face: pale wet heartwood, a child of four who has been crying for three hundred years
    EY=A([.108,.615,.305]); HW='#c29a6c'
    def mouthc(p): return .395-4.6*np.minimum(np.abs(p[:,0]),.105)**2
    def fac(p):
        a=p-F; q=sym(a); n=noise3(p*8)
        d=ell(a,(0,.110,.085),(.250,.225,.285)); d=smin(d,ell(a,(0,-.09,.09),(.215,.205,.245)),.06); d=smin(d,ell(q,(.132,-.062,.262),(.098,.086,.100)),.030); d=smin(d,ell(a,(0,-.222,.285),(.066,.050,.066)),.030)       # round skull, fat cheeks, small chin
        d=smin(d,chain(q,[(.030,.196,.350),(.092,.180,.352),(.180,.118,.300)],[.021,.026,.016],.02),.034)                                                            # brows: up in the middle
        d=smax(d,-chain(q,[(.012,.214,.392),(.020,.172,.392)],[.008,.002]),.012); d=smax(d,-chain(a,[(-.050,.250,.368),(0,.262,.374),(.050,.250,.368)],[.003,.007,.003],.01),.012)
        d=smax(d,-ell(q,(.110,.083,.380),(.080,.070,.078)),.020); e=np.linalg.norm(q-(EY-F),axis=1); ey=q-(EY-F); lidu=ey[:,1]-(.033-.42*ey[:,0]-2.*np.maximum(ey[:,0],0)**2)                                             # big sockets
        d=smin(d,smax(np.abs(e-.0735)-.0075,-lidu,.006),.010); d=smin(d,smax(np.abs(e-.0725)-.007,ey[:,1]+.046-.10*ey[:,0],.006),.008)                                 # lids, heavy outside
        d=smin(d,chain(q,[(.045,.012,.360),(.110,-.006,.362),(.176,.022,.305)],[.008,.015,.008],.01),.020)                                                            # swollen bags
        d=smin(d,ell(a,(0,.004,.378),(.030,.027,.036)),.018); d=smin(d,ell(q,(.026,-.006,.362),(.015,.014,.018)),.010); d=smax(d,-ell(q,(.013,-.014,.402),(.007,.006,.010)),.005)        # button nose, turned up
        yc=mouthc(p)-F[1]; hw=np.sqrt(np.clip(1-(a[:,0]/.112)**2,0,1)); up,lo=.050*hw**.6,.052*hw**.8; m=np.maximum(np.maximum(a[:,1]-yc-up,yc-lo-a[:,1]),np.abs(a[:,0])-.112); cave=np.maximum(m*.8,-(a[:,2]-.160)); 
        lip=np.exp(-((m-.016)/.016)**2)*(a[:,2]>.2); d=d-lip*np.where(a[:,1]<yc,.024,.013); d=smax(d,-cave,.012)
        d=smin(d,ell(q,(.030,-.224,.342),(.012,.010,.010)),.014)                                                                                                       # the chin puckers
        w=np.hypot(q[:,0]-.108,q[:,1]-.085); return d-.0013*np.sin(np.minimum(w,np.hypot(q[:,0]*.8,a[:,1]+.13)+.03)*230+5*n)*step(.085,.11,w)*step(.03,.06,m)
    def pfac(p,n,k):
        a=p-F; q=sym(a); w=np.hypot(q[:,0]-.108,q[:,1]-.085); m0=np.hypot(q[:,0]*.8,a[:,1]+.13); g=np.sin(np.minimum(w,m0+.03)*260+6*nz(p,6)); rgb=mix(HW,'#7a5232',.22+.20*g+.8*nz(p,5)); rgb=mix(rgb,'#d8b88a',step(.1,.8,k.cav)*.55); rgb=mix(rgb,'#7a2c1c',np.exp(-(np.linalg.norm(q-A([.135,-.03,.33]),axis=1)/.075)**2)*.55+np.exp(-(np.linalg.norm(a-A([0,.01,.41]),axis=1)/.035)**2)*.6); rgb=mix(rgb,'#6a2018',step(.100,.066,w)*(a[:,2]>.2)*.70)
        rgb=mix(rgb,'#1c0f0a',step(-.10,-.6,k.cav)*.8); f1,f2,_=worley(p*[20,6,20]); rgb=mix(rgb,'#24140c',step(.05,.0,f2-f1)*.5*step(.10,.16,np.hypot(a[:,0],a[:,1]))); rgb=mix(rgb,'#3c4a18',step(.1,.5,nz(p,7,5)+.4*step(.2,.33,np.hypot(a[:,0],a[:,1])))*.6)
        yc=mouthc(p)-F[1]; dp=step(.38,.19,a[:,2]); ins=(np.abs(a[:,0])<.118)&(np.abs(a[:,1]-yc)<.072)&(a[:,2]<.335-.6*np.abs(a[:,0])**1.2)&((np.abs(n[:,2])<.75)|(a[:,2]<.24)); lit=1/(.30+.70*k.ao**1.15); amb=ramp(np.clip(dp*1.05+.12*np.sin(a[:,2]*140+4*nz(p,20)),0,1),'#5a1c08','#d0600c','#ffa828','#ffe070'); rgb=np.where(ins[:,None],amb*lit[:,None]*.85,rgb); em=np.where(ins,np.clip(.15+dp*1.0,0,1),0.)
        near=np.exp(-np.abs(np.abs(a[:,1]-yc)-.06)/.02)*(np.abs(a[:,0])<.11)*(a[:,2]>.2)*~ins; rgb=mix(rgb,'#c0541c',near*.35)
        tear=np.maximum(step(.026,.012,np.abs(q[:,0]-.118-.05*np.clip(-a[:,1],0,.3)-.008*np.sin(a[:,1]*40)))*(a[:,1]<.045)*(a[:,2]>.12),0)*~ins; rgb=mix(rgb,'#5c1206',tear*.75); return rgb,np.where(ins,.5,.22+.7*tear),em
    c.part('face',fac,(-.30,.12,-.0),(.30,.90,.50),.0085,1850,pfac,bones=['hips','head'],focus=[(F+[0,-.13,.33],.13,4),(EY+[0,0,.03],.09,6),(EY*[-1,1,1]+[0,0,.03],.09,6),(F+[0,0,.37],.06,4)],dens=2.0,bump=lambda p:.0012*nz(p,70),p=5)
    for s,m in (('l',1),('r',-1)): c.eye(s,.063,iris='#d8820f',white='#d9c79c',pupil='round',psize=.44,isize=.74,glow=.45,look=(-.08*m,.12,1),veins=.6)
    # tears of sap, hanging and glossy
    T=Mesh(); 
    for m,L in ((1,1.),(-1,.78)):
        e=A([m*.116,.560,.385]); T+=tube('x',[e,e+[m*.008,-.035,.006],e+[m*.018,-.085,.000],e+[m*.030,-.15*L,-.020],e+[m*.034,-.21*L,-.045]],[.006,.011,.0085,.009,.015],4); T+=sphere('x',.0165,5,4,sy=1.35).move(*(e+[m*.034,-.21*L-.018,-.045])); T+=tube('x',[e+[-m*.045,.002,.000],e+[-m*.050,-.05,.004],e+[-m*.052,-.075,.006]],[.004,.007,.010],4)
    c.mesh('tears',T,lambda p,n,k:(mix('#7a1606','#e0701c',step(.2,.9,n[:,1]*.5+.5*nz(p,40)+.3)),.98,.18),rigid='head',shade=.6)
    # teeth: milk teeth made of splinters
    r=np.random.default_rng(4); hm=lambda x:math.sqrt(max(.05,1-(x/.112)**2)); TU,TL=Mesh(),Mesh()
    for i in range(8): x=(i-3.5)*.024+r.normal(0,.002); y=.395-4.6*x*x+.050*hm(x)**.6; z=.372-1.9*x*x; TU+=splinter((x,y+.010,z-.018),(x+r.normal(0,.003),y-r.uniform(.016,.034),z-.004),.0105)
    for i in range(7): x=(i-3)*.024+r.normal(0,.002); y=.395-4.6*x*x-.052*hm(x)**.8; z=.362-1.7*x*x; TL+=splinter((x,y-.008,z-.014),(x+r.normal(0,.003),y+r.uniform(.014,.030),z-.002),.0105)
    pt=lambda p,n,k:(mix('#d8c294','#5c3a1a',step(-.2,.6,nz(p*[1,.2,1],60))),.4); c.mesh('teeth_u',TU,pt,rigid='head'); c.mesh('teeth_l',TL,pt,rigid='jaw')
    tg=[(0,.330,.20),(.006,.338,.27),(-.008,.352,.32),(.010,.352,.352),(.024,.372,.366)]; c.bone('tongue0','jaw',tg[0],tg[2],.02,skin=False); c.bone('tongue1','tongue0',tg[2],tg[4],.015,skin=False); c.mesh('tongue',tube('x',spline(tg,8),np.interp(np.linspace(0,1,8),[0,.6,1],[.030,.023,.006]),6),lambda p,n,k:(mix('#8a3424','#c07c58',.5+.5*np.sin(p[:,2]*160+p[:,1]*90)),.7,.10),bones=['tongue0','tongue1'],p=3)
    # ---- the ten roots
    def proot(n):
        v=VN[n]; i=int(n[1]); stab,thin=n=='r0',n in('r8','r9')
        def f(p,nn,k):
            s,a,q=v.coord(p); b=p_bark(p,nn,k,i+2,base='#46301f',hi='#94765a',moss=.55*(1-s.mean()*0)); tip=mix('#b88a62','#7c3c2c',.5+.8*nz(p,14,i)); tip=mix(tip,'#e0c49a',step(.1,.8,k.cav)*.5); rgb=mix(b,tip,step(.45 if not thin else .1,.95,s+.12*nz(p,8,i))); rgb=mix(rgb,'#2a160e',np.exp(-((s*(11+i%3)%1)-.5)**2/.004)*.45); bl=0
            rgb=mix(rgb,'#5a2c1e',step(.4,1.,s)*.35*np.abs(np.sin(s*70))); 
            if stab: th=step(.90,1.,s); rgb=mix(rgb,mix('#d8c294','#3a2418',step(.2,.9,noise3(p*[60,60,14]))),th*.9); bl=step(.12,.30,noise3(p*[34,9,34]+3)+.45*step(.84,1.,s)-.15)*step(.72,.86,s); rgb=mix(rgb,'#5a0c06',bl*.85)
            return rgb,.12+.35*step(.5,1,s)+.4*bl
        return f
    for n,az,rad,nb,_ in RT:
        v=VN[n]; lo,hi=v.Q.min(0)-.17,v.Q.max(0)+.17; sd=v.sdf
        if n=='r1':                                                                    # a hand of five rootlets on the grabbing one
            o,d=v.Q[-1],unit(v.Q[-1]-v.Q[-4]); x=unit(np.cross([0,1,0],d)); y=np.cross(d,x); fg=[]
            for j,(sx,sy) in enumerate(((-.9,.3),(-.35,.75),(.3,.8),(.85,.35),(.2,-.95))): e=x*sx+y*sy; fg.append(Vine([o-d*.05,o+d*.04+e*.042,o+d*.11+e*.075,o+d*.18+e*.050-y*.02,o+d*.225+e*.012-y*.05],[.024,.021,.017,.013,.004],16,3,6,.15,.3,j+20))
            sd=lambda p,sd=sd,fg=fg,o=o:smin(sd(p),local(p,o,.42,lambda q:np.minimum.reduce([f.sdf(q) for f in fg])),.012); hi=np.maximum(hi,o+.27); lo=np.minimum(lo,o-.27)
        if n=='r0': o,d=v.Q[-1],unit(v.Q[-1]-v.Q[-3]); sd=lambda p,sd=sd,o=o,d=d:smin(sd(p),np.minimum(cap(p,o-d*.05,o+d*.24,.040,.003),np.minimum(cap(p,o-d*.12+[0,.02,0],o-d*.20+[0,.10,.0],.018,.002),cap(p,o-d*.18-[0,.02,0],o-d*.27-[0,.095,.0],.018,.002))),.012); hi=np.maximum(hi,o+.27)
        c.part(n,sd,np.maximum(lo,[-9,-.02,-9]),hi,.0105 if rad[0]>.07 else .0075,{'r0':340,'r1':520,'r8':190,'r9':170}.get(n,290),proot(n),bones=CH[n],dens=.62 if rad[0]>.07 else .8,bump=lambda p:.003*nz(p*[1,1,1],50),p=5)
        r=np.random.default_rng(int(n[1])+50); H=Mesh(); t_=np.linspace(0,1,v.M)                                        # hair roots
        for j in range(4 if rad[0]>.07 else 2): i=int(v.M*r.uniform(.30,.90)); o=v.Q[i]; e=unit(v.N[i]*r.normal()+v.B[i]*r.normal()); L=r.uniform(.10,.24); dn=A([0,-.10 if o[1]>.3 else .02,0]); H+=tube('x',[o+e*v.R[i]*.6,o+e*(v.R[i]+L*.35)+v.T[i]*L*.25+dn*.3,o+e*(v.R[i]+L*.55)+v.T[i]*L*.7+dn,o+e*(v.R[i]+L*.5)+v.T[i]*L*1.05+dn*1.9],[v.R[i]*.32,.011,.0075,.001],3,cap=False)
        H.map(lambda q:np.maximum(q,[-9,.006,-9])); c.mesh(n+'_hair',H,lambda p,nn,k:(mix('#5c3a26','#b48860',.5+nz(p,20)),.2),bones=CH[n],dens=.55)
    # ---- what the gnomes gave it
    hats=[((.285,.905,.150),(.75,.55,.55),.30,.085,(.7,-.9,.5),.75,'#861a12','#a8803a'),((-.250,.930,.185),(-.55,.75,.6),.27,.078,(-.8,-.6,.3),.6,'#5e1420',None),((.02,.915,.330),(.10,.75,.65),.34,.090,(.35,-.35,.9),.55,'#98240f','#34344e'),((-.415,.50,-.12),(-.95,.1,-.15),.25,.075,(-.1,-1.,0),.9,'#6a1812',None),((.40,.60,-.18),(.95,.25,-.2),.27,.078,(0,-1.,.2),.8,'#8a3a1c','#8a7a4c')]
    N=Mesh()
    for i,(o,u,h,rr,dr,k_,cl,bd) in enumerate(hats):
        o,u=A(o),unit(u); m=felt_hat(o,u,h,rr,dr,k_,i+1); b=f'hat{i}'; V=np.vstack([v for v,_,_ in m.parts.values()]); tip=V[np.argmax((V-o)@u+np.linalg.norm(V-o,axis=1))]; c.bone(b,'head',o+u*h*.25,tip,.03,spring=(.45,.25,.8),skin=False); c.bone(b+'r','head',o-u*.02,o+u*h*.2,.05,skin=False)
        c.mesh(b,m,p_felt(cl,'#38080a',o,u,bd,((o+u*h*.3+A([.04,0,.05])),'#4a5a6a',.03) if i in(0,2) else None,i),bones=[b+'r',b],p=3,dens=.95); sd=unit(np.cross(u,[.2,1,.1])); f=unit(A([o[0],.1,o[2]])); q=o+u*.045+f*rr*.86; N+=tube('x',[q-f*.03,q+f*.016,q+f*.018,q+f*.026],[.006,.006,.0155,.011],4,cap=False)
    c.mesh('nails',N,lambda p,n,k:(c_metal(p,n,'#5c564c','#7a3a14',.7,3),.45),rigid='head',dens=.8)
    CW,FL=Mesh(),[]
    for i,(x,z,h,rr) in enumerate(((.10,-.02,.13,.021),(-.06,.06,.09,.018),(-.15,-.08,.16,.022),(.20,.05,.06,.020),(.02,-.17,.11,.017))): o=A([x,top(A([x]),A([z]))[0]-.052,z]); a,b=candle(o,h,rr,i); CW+=a; FL.append((o[1]+h,b))
    c.mesh('candles',CW,p_wax,rigid='head',dens=.9)
    for i,(y,b) in enumerate(FL): c.mesh(f'flame{i}',b,p_flame(y),rigid='head',shade=0)
    ax=[A(v) for v in ((.02,.80,-.215),(.13,1.04,-.36),(.25,1.29,-.53))]; c.mesh('axe_haft',tube('x',spline(ax,6),[.017,.018,.018,.017,.019,.022],6),lambda p,n,k:c_wood(p,n,'#7a5a34','#2c1c10',ax[2]-ax[0]),rigid='head')      # somebody tried
    u=unit(ax[2]-ax[0]); w=unit(np.cross(u,[0,.2,1])); fr=unit(np.cross(w,u)); o=ax[0]+u*.045; HB=Mesh(); prof=[(-.050,.045,.020),(-.040,-.045,.020),(.030,-.030,.013),(.115,-.085,.002),(.130,-.005,.001),(.115,.090,.002),(.030,.034,.013)]; V=[o-fr*a*1.0+u*b+w*s*t for s in (1,-1) for a,b,t in prof]; V=A(V); n7=7; T_=[[0,i,i+1] for i in range(1,6)]; T_=T_+[[a+7,c_+7,b+7] for a,b,c_ in T_]+[t for i in range(7) for t in ([i,i+7,(i+1)%7],[(i+1)%7,i+7,(i+1)%7+7])]; HB.add('x',V,T_,np.zeros((14,2))); c.mesh('axe_head',HB,lambda p,n,k:(c_metal(p,n,'#5a5650','#7a3a16',.75,5),.4),rigid='head')
    # a garland under the chin: teeth, bells, a spoon, a key, a dried gnome hand
    G=[A([math.sin(a)*R_,y,math.cos(a)*R_]) for a,R_,y in ((-1.30,.475,.50),(-.95,.490,.36),(-.55,.485,.245),(-.15,.490,.200),(.25,.490,.205),(.65,.490,.270),(1.0,.485,.40),(1.35,.470,.53))]; Q=A(spline(G,22)); c.mesh('garland',tube('x',Q,.0075,3),lambda p,n,k:(mix('#7a6038','#2a1c10',.5+.5*np.sin(p[:,0]*300)),.1),rigid='head',dens=.6)
    BN,BR=Mesh(),Mesh()
    for i in range(1,21):
        o=Q[i]; f=unit(o*[1,0,1]); s=unit(np.cross([0,1,0],f)); e=o+f*.010
        if i in(4,11,17): BR+=sphere('x',.021,6,4).move(*(e-[0,.026,0]))
        elif i==8: BR+=tube('x',[e,e-[0,.05,0],e-[0,.095,0]+f*.004],[.0045,.0045,.0055],5)+sphere('x',.018,7,4,sy=1.4).scale(1,1,.5).move(*(e-[0,.112,0]))
        elif i==14:
            BN+=tube('x',[e+[0,.0,0],e-[0,.035,0],e-[0,.062,0]],[.010,.013,.018],6)
            for j in range(4): h=e-[0,.060,0]+s*(j-1.5)*.0095; BN+=tube('x',[h,h-[0,.022,0]+s*(j-1.5)*.003,h-[0,.034+.004*(j%3),0]+f*.012+s*(j-1.5)*.002],[.0065,.0055,.003],3)
        elif i%2: BN+=tube('x',[e,e-[0,.018,0],e-[0,.036+.01*(i%3),0]+f*.004],[.0085,.0095,.0015],4,cap=False)
    c.mesh('charms_bone',BN,lambda p,n,k:(mix(c_bone(p,n,3),'#4a2c20',step(.3,.6,nz(p,9))*.7),.35),rigid='head'); c.mesh('charms_brass',BR,lambda p,n,k:(c_metal(p,n,'#b08a34','#3a5a3c',.5,2),.7),rigid='head')
    # the puppet on r4, the candle on r5, the doll in r9
    v=VN['r4']; o,d=v.Q[-1],unit(v.Q[-1]-v.Q[-5]); L4,L5,L9=CH['r4'][-1],CH['r5'][-1],CH['r9'][-1]; u=unit(d+A([0,.5,0])); m=felt_hat(o+d*.02,u,.27,.066,(.3,-.9,-.2),.8,9); V=np.vstack([q for q,_,_ in m.parts.values()]); c.bone('hatp',L4,o+u*.09,V[np.argmax(np.linalg.norm(V-o,axis=1))],.03,spring=(.4,.25,.8),skin=False); c.mesh('puppet_hat',m,p_felt('#94201a','#38080a',o,u,'#c8a040',None,9),bones=[L4,'hatp'],p=3)
    x=unit(np.cross(u,[0,0,1])); fz=unit(np.cross(x,u)); fc=o+u*.0-d*.0; PP=sphere('x',.047,9,7,sy=1.15).move(*(fc-u*.035)); c.mesh('puppet_head',PP,lambda p,n,k:(mix(c_wood(p,n,'#a8784a','#5a3a20',u,rings=90),'#120806',np.clip(sum(step(.013,.009,np.linalg.norm(p-(fc-u*.030+fz*.044+x*q),axis=1)) for q in(-.018,.018))+step(.006,.003,np.abs((p-fc)@u+.062-6*((p-fc)@x)**2))*(((p-fc)@fz)>.02),0,1)),.3),rigid=L4); PB=Mesh()
    for j in range(6): t=(j-2.5)*.016; h=fc-u*.062+x*t+fz*(.040-4*t*t); PB+=tube('x',[h,h-u*.05+fz*.012,h-u*(.105-.7*abs(t))+fz*.002],[.012,.009,.001],3,cap=False)
    PB+=tube('x',[fc-u*.038+fz*.04,fc-u*.045+fz*.075,fc-u*.055+fz*.098],[.010,.011,.009],5); c.mesh('puppet_beard',PB,lambda p,n,k:(np.where((((p-fc)@u)>-.058)[:,None],col('#c04c30'),mix('#c8b48c','#7a5c34',.5+.5*np.sin((p@x)*600))),.15),rigid=L4)
    v=VN['r5']; o=v.Q[-1]; a,b=candle(o-[0,.01,0],.13,.024,7); c.mesh('r5_candle',a,p_wax,rigid=L5); c.mesh('r5_flame',b,p_flame(o[1]+.12),rigid=L5,shade=0)
    v=VN['r9']; o=v.Q[-6]+[.0,.055,.0]; DL=tube('x',[o+[-.09,.0,.02],o+[-.03,.012,.01],o+[.045,.02,0]],[.028,.036,.024],7)+sphere('x',.038,8,6).move(*(o+[.085,.035,-.005])); 
    for s in (-1,1): DL+=tube('x',[o+[.03,.02,s*.02],o+[.0,.03,s*.07],o+[-.02,.012,s*.10]],[.012,.010,.012],4)+tube('x',[o+[-.09,0,.02+s*.012],o+[-.15,-.01,.02+s*.035]],[.015,.012],4)
    fo=o+[.085,.035,-.005]; c.mesh('doll',DL,lambda p,n,k:(np.where((np.linalg.norm(p-fo,axis=1)<.041)[:,None],mix('#c8a878','#1c0c08',np.clip(sum(step(.012,.007,np.linalg.norm(p-fo-A(q),axis=1)) for q in ((.014,.030,.018),(.014,.030,-.018),(-.014,.034,.0))),0,1)),c_cloth(p,n,'#5a6a7c','#241c24',3)),.1),rigid=L9); m=felt_hat(fo+[.018,.012,0],(.9,.4,0),.12,.036,(0,-1,.4),.5,12,7); c.mesh('doll_hat',m,p_felt('#b0281c','#38080a',fo,(1,0,0),None,None,3),rigid=L9)
    # offerings on the floor: bowl, coins, a spilt puddle of sap
    OF=lathe('x',[(.018,0),(.060,.004),(.085,.040),(.080,.040),(.055,.012),(0,.010)],10,cap=False).move(-.16,.0,.66); c.mesh('bowl',OF,lambda p,n,k:(np.where((np.hypot(p[:,0]+.16,p[:,2]-.66)<.055)[:,None]&(p[:,1]>.008)[:,None],col('#7a1406'),c_wood(p,n,'#7a5630','#2a180c',(1,0,.3))),.35),rigid='hips',dens=.7)
    # ---- cuts
    c.cut('head','head',.10,r=1.)
    for n,*_ in RT: c.cut(n,CH[n][1],.25)
    for n in ('r0','r1','r2','r3'): c.cut(n+'_tip',CH[n][3],.45)
    # ---- moving
    NM=[n for n,*_ in RT]; AZ={n:az for n,az,*_ in RT}
    def sway(n,u,amp=1.,f=1,ph=0.):
        """the idle curve of a root, breathing and searching"""
        i=int(n[1]); d=W(AZ[n],(1,0,0)); t=W(AZ[n],(0,1,0)); o=[]; low=n in('r2','r3','r6','r9'); g=.35 if n in('r8','r9') else 1.
        for k,p in enumerate(RC[n]): a=amp*g*max(0,k-1)/4; w=2*math.pi*(u*f-.17*k)+i*1.7+ph; o.append(p+t*a*.15*math.sin(w)+d*a*.05*math.sin(w*1+1)+A([0,a*(.03 if low and k<4 else .11)*math.sin(w+1.9)*(.6+.4*math.cos(i)),0]))
        return o
    def lay(P,cur): 
        for n in NM: follow(P,CH[n],cur[n],floor=.03)
    def hd(P,x=0,y=0,z=0,jaw=0,ey=(0,0)): P.rot('head',x,y,z); P.rot('jaw',jaw); [P.rot(e,-ey[1],ey[0]) for e in('eye_l','eye_r')]; P.rot('tongue1',0,0,0)
    def idle(P,t,u):
        cur={n:sway(n,u) for n in NM}; k=ease((u-.15)/.2)*(1-ease((u-.55)/.15)); cur['r8']=[p+A([0,.05*k*math.sin(u*2*math.pi*6),0])*(j>3)+A([.10,-.10,.16])*(1-k)*(j/5)**2 for j,p in enumerate(RC['r8'])]
        b=wave(u*2); P.move('head',0,.006*b,0); hd(P,1.5*b,3*wave(u),2.2*wave(u,.3),3+2.5*wave(u*2,.2)+1.6*wave(u*9)*max(0,wave(u,.6)),(10*wave(u,.35),4*wave(u*2,.1))); P.rot('tongue0',4*wave(u*3),7*wave(u*2)); lay(P,cur)
    clip(c,'idle',5.,idle,True)
    B={n:RC[n][0] for n in NM}; g=lambda n,*v:[B[n]]+[A(x,float) for x in v]
    def act(name,dur,keys,face,ev,lag=.03,amp=1.,loop=False,wob=None):
        """keys: {root:[(time,curve or None = idle place,ease)..]}; face(P,t,u)"""
        def f(P,t,u):
            cur={}
            for n in NM: s=sway(n,u,amp,max(1,round(dur/4))); cur[n]=kcurve(t,[(x[0],s if x[1] is None else x[1],*x[2:]) for x in keys[n]],lag) if n in keys else s
            if wob: wob(cur,t,u)
            face(P,t,u); lay(P,cur)
        clip(c,name,dur,f,loop,events=ev)
    up=lambda n,h=1.75,o=.55,s=0.:[B[n]]+[W(AZ[n],(r_,s*q,y)) for r_,y,q in ((.45,.35,.2),(o*.95,h*.5,.6),(o*.8,h*.78,.8),(o*1.05,h,1.),(o*1.6,h*.98,1.1))]
    P_=lambda t,a,b:ease((t-a)/(b-a))
    act('atk1',1.5,{'r0':[(0,None),(.50,g('r0',(.42,.35,.20),(.62,.95,-.05),(.50,1.55,-.15),(.38,1.85,.25),(.22,1.72,.72)),'ease'),(.66,g('r0',(.36,.42,.62),(.27,.72,1.05),(.16,.95,1.50),(.06,1.08,1.95),(0,1.12,2.45)),'snap'),(.88,g('r0',(.36,.40,.62),(.29,.68,1.02),(.16,.92,1.46),(.06,1.04,1.90),(0,1.06,2.36)),'lin'),(1.5,None)],'r4':[(0,None),(.5,up('r4',1.9,.5)),(.9,None),(1.5,None)]},
        lambda P,t,u:hd(P,-9*P_(t,0,.5)*(1-P_(t,.5,.62))+12*P_(t,.5,.64)*(1-P_(t,.9,1.4)),8*P_(t,0,.5)*(1-P_(t,.5,.64)),0,4+18*P_(t,.45,.62)*(1-P_(t,.9,1.4)),(0,-4)),{'hit':.66},.012)
    act('atk2',1.7,{'r3':[(0,None),(.55,g('r3',(-.62,.35,-.12),(-1.02,.72,-.50),(-1.28,1.05,-.85),(-1.30,1.40,-1.15),(-1.05,1.62,-1.40)),'ease'),(.78,g('r3',(-.50,.38,.35),(-.58,.62,.85),(-.38,.80,1.35),(.02,.92,1.72),(.42,.96,1.90)),'lin'),(.95,g('r3',(-.32,.35,.45),(-.02,.52,.82),(.50,.68,1.05),(1.02,.80,1.05),(1.50,.95,.85)),'snap'),(1.7,None)],'r2':[(0,None),(.55,up('r2',1.2,.9)),(1.1,None),(1.7,None)]},
        lambda P,t,u:hd(P,0,-18*P_(t,0,.5)*(1-P_(t,.55,.9))+16*P_(t,.55,.92)*(1-P_(t,1.0,1.6)),-5*P_(t,0,.5)*(1-P_(t,.55,.9))+7*P_(t,.55,.92)*(1-P_(t,1.0,1.6)),5+12*P_(t,.4,.7)*(1-P_(t,1.,1.5)),(-12*(1-P_(t,.5,.9)),0)),{'hit':.80},.018)
    act('atk_grab',2.4,{'r1':[(0,None),(.45,g('r1',(-.60,.25,.45),(-.95,.70,.40),(-1.0,1.20,.55),(-.80,1.45,.90),(-.55,1.40,1.25))),(.64,g('r1',(-.42,.38,.65),(-.32,.68,1.08),(-.20,.95,1.45),(-.08,1.12,1.85),(0,1.15,2.25)),'snap'),(.95,g('r1',(-.45,.38,.62),(-.42,.72,1.02),(-.12,1.02,1.32),(.22,1.15,1.45),(.25,1.08,1.05)),'ease'),(1.45,g('r1',(-.55,.25,.55),(-.62,.62,.85),(-.34,.92,.98),(.05,.80,.92),(.05,.55,.72)),'ease'),(1.85,g('r1',(-.55,.25,.55),(-.62,.62,.85),(-.34,.92,.98),(.05,.78,.88),(.04,.52,.68)),'lin'),(2.4,None)],'r0':[(0,None),(.6,up('r0',1.7,.7,-.2)),(1.3,g('r0',(.50,.30,.55),(.66,.70,.88),(.42,.98,1.05),(.05,.95,1.08),(-.18,.75,.95))),(1.85,g('r0',(.50,.30,.55),(.66,.70,.88),(.42,.98,1.05),(.05,.95,1.08),(-.18,.72,.92))),(2.4,None)]},
        lambda P,t,u:(hd(P,-6*P_(t,.7,1.3)*(1-P_(t,1.9,2.3)),0,3*wave(t*4)*P_(t,1.3,1.5)*(1-P_(t,1.8,2.1)),4+30*P_(t,.9,1.4)*(1-P_(t,1.45,1.55))+26*P_(t,1.58,1.68)*(1-P_(t,1.72,1.80))+16*P_(t,1.82,1.9)*(1-P_(t,1.95,2.2)),(0,-6*P_(t,.9,1.3)*(1-P_(t,1.8,2.2)))),P.rot('tongue0',-25*P_(t,1.,1.4)*(1-P_(t,1.6,1.9)),0)),{'hit':.64,'bite':1.5},.012)
    def giggle(cur,t,u):
        k=ease(u/.12)*(1-ease((u-.85)/.15)); s=math.sin(t*2*math.pi*5)
        for j,n in enumerate(NM[:8]): cur[n]=[p+A([0,.045*s*(-1)**j,0])*k*(q/5)*(q>1) for q,p in enumerate(cur[n])]
        cur['r8']=[p*(1-k)+A(q)*k for p,q in zip(cur['r8'],g('r8',(.20,.09,.62),(.24,.20,.78),(.20,.36,.76),(.10,.44,.64),(-.06,.44+.012*s,.52)))]
    act('sig_laugh',2.4,{},lambda P,t,u:(lambda k,s:(P.move('head',0,.012*s*k,0),hd(P,(-9+4*s)*k,5*wave(u*2)*k,7*wave(u*1.5)*k,4+(13+8*s)*k,(0,7*k))))(ease(u/.12)*(1-ease((u-.85)/.15)),math.sin(t*2*math.pi*5)),{'voice':.1},amp=1.3,wob=giggle)
    def sing(cur,t,u):
        for n in NM[:8]:
            i=int(n[1]); d,t_=W(AZ[n],(1,0,0)),W(AZ[n],(0,1,0)); h=1.45+.22*(i%3); cur[n]=[B[n]]+[d*r_+t_*.20*math.sin(2*math.pi*(u-.10*q))*q/5*(1 if d[0]>0 else -1)+A([0,y*h/1.7,0]) for q,(r_,y) in enumerate(((.50,.20),(.85,.62),(.92,1.10),(.98,1.50),(1.25,1.72)),1)]
        b=.5+.5*math.sin(2*math.pi*(u*2-.2)); cur['r1']=g('r1',(-.50,.18,.60),(-.52,.50,1.00),(-.40,.82,1.32),(-.26,1.02+.05*b,1.52-.10*b),(-.18,1.10+.16*b,1.72-.42*b))
    act('sig_charm',4.,{},lambda P,t,u:hd(P,-5+2*wave(u*2),7*wave(u),9*wave(u,.25),9+6*wave(u*2,.1)+2*wave(u*6),(0,8)),{'voice':.1},loop=True,wob=sing)
    slam=lambda n,k=1.:[B[n]]+[W(az_,(r_,0,y)) for az_ in [AZ[n]*k] for r_,y in ((.60,.24),(1.0,.16),(1.4,.07),(1.8,.05),(2.15,.05))]
    rg={n:[(0,None),(.60,up(n,1.95,.55)),(.85,up(n,2.05,.42)),(1.02,slam(n,.62),'snap'),(1.35,slam(n,.62)),(2.2,None)] for n in ('r0','r1','r2','r3')}; rg.update({n:[(0,None),(.6,up(n,1.9,.5)),(.9,up(n,2.0,.4)),(1.08,slam(n,.95),'snap'),(1.4,slam(n,.95)),(2.2,None)] for n in('r4','r5','r6','r7')})
    def shake(cur,t,u):
        k=P_(t,.3,.6)*(1-P_(t,.85,.95))
        for j,n in enumerate(NM[:8]): cur[n]=[p+A([.035*math.sin(t*70+j+q),.02*math.sin(t*83+j),0])*k*q/5 for q,p in enumerate(cur[n])]
    act('sig_rage',2.2,rg,lambda P,t,u:(P.move('head',0,.03*P_(t,.2,.8)*(1-P_(t,.9,1.0)),0),hd(P,-14*P_(t,.1,.6)*(1-P_(t,.88,1.0))+13*P_(t,.9,1.02)*(1-P_(t,1.3,1.9)),2*math.sin(t*60)*P_(t,.3,.6)*(1-P_(t,.9,1.)),0,5+26*P_(t,.2,.55)*(1-P_(t,1.2,1.8)),(0,6*P_(t,.1,.6)))),{'hit':1.02,'voice':.3},.012)
    def hit(m):
        k=lambda t:snap(t/.10)*(1-ease((t-.10)/.50)); act('hit_l' if m<0 else 'hit_r',.6,{},lambda P,t,u:hd(P,-7*k(t),m*13*k(t),m*8*k(t),4+20*k(t),(m*10*k(t),5*k(t))),{},wob=lambda cur,t,u:[cur.__setitem__(n,[p+(W(AZ[n],(-.10,0,.12))+A([-m*.06,0,0]))*k(t)*(q/5)*(1 if n<'r8' else .4) for q,p in enumerate(cur[n])]) for n in NM])
    hit(-1); hit(1)
    act('stagger',1.8,{n:[(0,None),(.25,up(n,1.5,.8,.25)),(1.1,slam(n,1.)),(1.8,None)] for n in NM[:8]},lambda P,t,u:(lambda k:hd(P,10*k+3*wave(t*3)*k,9*wave(t*2)*k,9*wave(t*1.5)*k,5+17*k,(12*wave(t*3)*k,-10*k)))(snap(t/.2)*(1-ease((t-1.2)/.6))),{},.03)
    limp={n:[B[n]]+[W(AZ[n]+j*(-1)**int(n[1]),(r_*s_,0,y)) for j,r_,y in ((3,.62,.16),(12,.95,.06),(26,1.25,.05),(30,1.60,.04),(16,1.90,.04))] for n in NM for s_ in [1. if n<'r8' else .62]}
    act('die',3.2,{n:[(0,None),(.45,up(n,2.0 if n<'r8' else .9,.55),'snap'),(1.25,up(n,2.05 if n<'r8' else .9,.62)),(1.75+.07*(int(n[1])%4),limp[n],'lin'),(3.2,limp[n])] for n in NM},lambda P,t,u:(P.move('head',0,.03*P_(t,.1,.5)*(1-P_(t,1.2,1.6))-.035*P_(t,1.5,2.2),0),hd(P,-13*P_(t,0,.4)*(1-P_(t,1.2,1.8))+13*P_(t,1.5,2.3),3*math.sin(t*50)*(t<1.3)*P_(t,.2,.5),-9*P_(t,1.4,2.4),5+30*P_(t,.05,.4)-7*P_(t,1.5,2.4),(8*P_(t,1.4,2.2),16*P_(t,.3,1.8)))),{'voice':.1,'fall':1.7},.02,amp=0)
    def walk(P,t,u):                                                                        # drags itself: front roots reach, dig in and pull; the rest push
        P.move('hips',0,.045*(.5+.5*wave(u*2,-.15)),.05*wave(u*2)); P.rot('hips',4*wave(u*2,.1),4*wave(u),4*wave(u,.25)); hd(P,-3,-5*wave(u),-5*wave(u,.2),6+6*max(0,wave(u*2)),(0,3)); cur={n:sway(n,u,.8) for n in NM}
        for n,ph in (('r1',0.),('r0',.5),('r2',.25),('r3',.75),('r6',.12),('r9',.6)):
            q=(u+ph)%1.; f=n in('r0','r1','r9'); e=RC[n][-1] if n!='r0' else W(AZ[n],(1.6,0,0)); z=.42*(.5-q/.6) if q<.6 else .42*(-.5+ease((q-.6)/.4)); y=0 if q<.6 else .35*math.sin(math.pi*(q-.6)/.4); tip=A([e[0]*.9,.05+y,e[2]+z]); b=B[n]; cur[n]=[b]+[b+(tip-b)*s_+A([0,h*(1.+.5*(y>0)),0]) for s_,h in ((.18,.10),(.40,.22),(.62,.20),(.82,.06),(1.,0))]
        lay(P,cur)
    clip(c,'walk',2.4,walk,True,speed=.42/(.6*2.4),events={'step':0.,'step2':1.2}); return c
ALL=[stump]
