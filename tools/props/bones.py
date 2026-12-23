"""Bones, skulls and skeletons. STATIC: skeleton_sprawled, skeleton_sitting, giant_lizard_skeleton, fish_skeleton_big, ribcage_big, bone_pile,
skull_wall_cluster (relief: back on z=0, growing to +z), dwarf_remains. The rest are movable @prop things."""
from holelib import *
from holelib.world import prop
from props._carve import *
from props._skel import *
from props._skel import _basis,_teeth
OLD='bone_old'
def _ground(m,y=0): lo,_=m.bounds(); return m.move(0,y-lo[1],0)
def _centre(m): lo,hi=m.bounds(); return m.move(-(lo[0]+hi[0])/2,-lo[1],-(lo[2]+hi[2])/2)

# ------------------------------------------------------------------ dead people
def _dress(m,J,o,clothes,seed,floor=0.):
    if clothes=='mail': m+=torso_cloth('iron_rust',J,o,seed,.42,-.24,.15,0,1.14,floor)
    elif clothes=='leather': m+=torso_cloth('leather_old',J,o,seed,.30,-.20,.14,.09,1.14,floor)
    if clothes in('mail','leather'):
        PB,P=o['PB'],o['P']; pts=[P+PB@A([.165*math.sin(t),.085+.006*math.sin(3*t),.125*math.cos(t)]) for t in np.linspace(0,2*math.pi,13)]
        if floor is not None: pts=[A([p[0],max(p[1],floor+.012),p[2]]) for p in pts]
        m+=tube('leather_old',pts,.017,4,cap=False,flat=.45)+box('brass',.05,.05,.012,.004).map(lambda v:v@PB.T+P+PB@A([0,.06,.135]))
    return m
_SPR=[ # on the back, arm flung out, one knee up
 dict(P=(0,.095,.05),Pu=(.05,0,-1),Pf=(0,1,0),C=(.03,.115,-.27),Cu=(.08,.02,-1),Cf=(.08,1,0),H=(.075,.095,-.63),Hu=(.25,.12,-1),Hf=(.75,.65,.1),LW=(.58,.035,-.52),LEp=(.3,-.2,1),LHn=(0,1,0),LHd=(.6,0,-.7),RW=(-.30,.03,.10),REp=(-1,-.2,0),RHn=(0,-1,0),RHd=(-.25,0,1),LA=(.33,.06,.60),LKp=(.5,1,-.2),LT=(.6,.6,.4),RA=(-.22,.055,.86),RKp=(-.6,.5,0),RT=(-.7,.6,.3)),
 # face down, reaching forward
 dict(P=(0,.10,.10),Pu=(0,0,-1),Pf=(0,-1,0),C=(-.02,.115,-.22),Cu=(-.05,-.02,-1),Cf=(0,-1,0),H=(-.03,.10,-.58),Hu=(.2,.2,-1),Hf=(-.8,-.45,-.2),LW=(-.22,.03,-.78),LEp=(-1,0,.2),LHn=(0,-1,0),LHd=(-.1,0,-1),RW=(.38,.03,.02),REp=(1,.1,-.2),RHn=(0,-1,0),RHd=(.1,0,1),LA=(-.42,.055,.55),LKp=(-1,.0,-.4),LT=(-.4,-.2,1),RA=(.12,.055,.93),RKp=(.2,-.1,0),RT=(.2,-.1,1)),
 # curled on the side
 dict(P=(0,.12,.12),Pu=(.25,.05,-1),Pf=(-1,.1,-.2),C=(-.02,.15,-.20),Cu=(-.35,.0,-1),Cf=(-1,.15,.3),H=(-.22,.09,-.50),Hu=(-.7,.15,-.9),Hf=(-.8,-.1,.75),LW=(-.42,.03,-.38),LEp=(-.4,-1,.6),LHn=(0,-1,0),LHd=(-1,0,-.3),RW=(-.38,.05,-.12),REp=(-.3,.5,1),RHn=(0,-1,0),RHd=(-.9,0,-.2),LA=(-.20,.05,.48),LKp=(-1,-.2,-.3),LT=(-.7,-.1,.6),RA=(-.10,.10,.60),RKp=(-1,.3,-.3),RT=(-.5,-.2,.8)),
 # flat out, limbs wide, half scattered
 dict(P=(0,.095,.05),Pu=(-.1,0,-1),Pf=(.1,1,0),C=(-.05,.11,-.28),Cu=(-.05,0,-1),Cf=(-.1,1,0),H=(.12,.085,-.70),Hu=(.8,.1,-.7),Hf=(-.5,.55,-.6),LW=(.62,.03,-.12),LEp=(.2,.1,1),LHn=(0,1,0),LHd=(1,0,.3),RW=(-.55,.03,-.62),REp=(-.4,0,1),RHn=(0,1,0),RHd=(-.6,0,-.8),LA=(.36,.055,.80),LKp=(1,.4,0),LT=(.8,.5,.3),RA=(-.30,.055,.80),RKp=(-1,.3,0),RT=(-.8,.5,.3))]
@kept
def skeleton_sprawled(seed=0,clothes='mail',mat=OLD):
    """dead adventurer lying on the floor, head to -z. seed picks pose and mirroring; clothes mail|leather|none"""
    s=int(seed); J=_SPR[s%4]; miss={3:('RArm','Lfoot','Rhand')}.get(s%4,()) if clothes=='none' or s%4==3 else (); m,o=skeleton(dict(J,ribloss=.12),mat,0,s,missing=[x[0]+x[1:] for x in miss]); m=_dress(m,J,o,clothes,s)
    if s%4==3: m+=longbone(mat,(-.62,.015,.15),(-.42,.015,.40),.012,5)
    m=m.map(lambda v:np.stack([v[:,0],np.maximum(v[:,1],.002),v[:,2]],1)); m=m.scale(-1,1,1) if (s//4)%2 else m
    return _centre(tidy(m).boxuv())
_SIT=[ # slumped against a wall behind (-z), legs out
 dict(P=(0,.115,.02),Pu=(0,1,-.30),Pf=(0,.3,1),C=(.02,.415,-.055),Cu=(.06,1,.05),Cf=(.05,-.05,1),H=(.06,.735,.045),Hu=(.22,1,.35),Hf=(.25,-.55,1),LW=(.34,.045,.22),LEp=(1,-.1,-.6),LHn=(0,1,0),LHd=(.3,0,1),RW=(-.10,.225,.30),REp=(-1,-.5,0),RHn=(0,-1,.2),RHd=(.5,-.35,.8),LA=(.24,.06,.86),LKp=(.3,1,0),LT=(.5,1,.4),RA=(-.13,.06,.84),RKp=(-.4,1,0),RT=(-.5,1,.4)),
 dict(P=(0,.115,.02),Pu=(0,1,-.3),Pf=(0,.3,1),C=(-.02,.41,-.05),Cu=(-.12,1,.08),Cf=(-.1,-.1,1),H=(-.10,.725,.06),Hu=(-.35,1,.45),Hf=(-.3,-.65,1),LW=(.16,.50,.42),LEp=(1,-.4,-.2),LHn=(0,-1,.2),LHd=(-.1,-.7,.7),RW=(-.36,.04,.12),REp=(-1,0,-.4),RHn=(0,1,0),RHd=(-.4,0,1),LA=(.17,.07,.42),LKp=(.1,1,.3),LT=(.2,0,1),RA=(-.26,.06,.84),RKp=(-.6,1,0),RT=(-.6,1,.4)),
 dict(P=(0,.115,.02),Pu=(.15,1,-.25),Pf=(0,.3,1),C=(.10,.39,-.05),Cu=(.45,1,.0),Cf=(.2,-.05,1),H=(.30,.64,.03),Hu=(1,.75,.2),Hf=(.1,-.45,1),LW=(.47,.04,.18),LEp=(1,.3,-.4),LHn=(0,-1,0),LHd=(.6,0,.8),RW=(.02,.17,.33),REp=(-1,-.2,.3),RHn=(0,-1,.2),RHd=(.8,-.1,.5),LA=(.36,.06,.72),LKp=(1,.5,0),LT=(.9,.6,.4),RA=(-.05,.06,.86),RKp=(.2,1,0),RT=(-.2,1,.4))]
@kept
def skeleton_sitting(seed=0,clothes='leather',mat=OLD):
    """slumped sitting skeleton, back against a wall at about z=-0.2, legs towards +z (origin under the pelvis)"""
    s=int(seed); J=_SIT[s%3]; m,o=skeleton(dict(J,ribloss=.08),mat,0,s); m=_dress(m,J,o,clothes,s); m=m.scale(-1,1,1) if (s//3)%2 else m; return _ground(tidy(m).boxuv())
@kept
def dwarf_remains():
    """a dwarf laid out in peace: great ginger beard, leather armour, boots, hands folded. Head to -z, 1.35 m"""
    J=dict(P=(0,.10,.05),Pu=(0,0,-1),Pf=(0,1,0),C=(0,.125,-.27),Cu=(0,.03,-1),Cf=(0,1,0),H=(0,.115,-.60),Hu=(0,.25,-1),Hf=(0,1,.22),LW=(.045,.285,-.12),LEp=(1,-.1,.3),LHn=(0,-1,0),LHd=(-1,-.1,.1),RW=(-.045,.305,-.09),REp=(-1,-.1,.3),RHn=(0,-1,0),RHd=(1,-.12,.15),LA=(.15,.09,.74),LKp=(.2,1,0),LT=(.35,1,.2),RA=(-.15,.09,.74),RKp=(-.2,1,0),RT=(-.35,1,.2),gape=.10)
    m,o=skeleton(J,OLD,0,5,missing=('Lfoot','Rfoot')); m+=torso_cloth('leather_old',J,o,2,.10,-.24,.15,.0,1.22,0.,16,9)
    m+=tube('leather',[o['P']+o['PB']@A([.20*math.sin(t),.10,.155*math.cos(t)]) for t in np.linspace(0,2*math.pi,15)],.022,4,cap=False,flat=.4)+box('brass',.075,.075,.016,.005).rot(-90).move(0,.275,-.05)
    from props.statues import beard_sdf
    HB=o['HB']; be=carve('hair_ginger',lambda p:beard_sdf(p,L=.30,w=.088,fork=.7,stache=1.6,seed=2,rake=150),(-.12,-.40,-.05),(.12,.0,.15),.006,420,uv=False); m+=be.map(lambda v:v*[1,1,1]+[0,0,-.012+0]).map(lambda v:np.stack([v[:,0],v[:,1],v[:,2]+.05*np.clip(-.10-v[:,1],0,1)/.3],1)).map(lambda v:v@HB.T+o['H'])
    for sd in (1,-1):
        An=o['LA' if sd>0 else 'RA']; t=A([sd*.3,1,.12]); t/=np.linalg.norm(t); d=A([0,.0,1.]); B=_basis(-d,t)
        bt=carve('leather_old',lambda p:np.maximum(U(.03,chain(p,[(0,.26,-.01),(0,.12,-.012),(0,0,-.01)],[.068,.056,.054],.02),chain(p,[(0,-.035,-.02),(0,-.045,.07),(0,-.05,.15)],[.050,.050,.040],.03))-.005*fold(p[:,1]*90+2*noise3(p*8)),-p[:,1]-.082),(-.09,-.09,-.09),(.09,.28,.21),.0095,170,uv=False); m+=bt.scale(1.08).map(lambda v:v@B.T+An+[0,.0,-.0])
    m=m.map(lambda v:np.stack([v[:,0]*1.12,np.maximum(v[:,1],.002),v[:,2]],1)).scale(.80)
    m+=lathe('iron_rust',[(.118,0),(.122,.012),(.116,.03),(.104,.075),(.07,.115),(.0,.135)],14).rot(-28,40,12).move(.33,.03,-.42)+lathe('brass',[(.119,.010),(.128,.018),(.128,.032),(.117,.038)],14,cap=False).rot(-28,40,12).move(.33,.03,-.42)
    return _centre(tidy(m).boxuv())

# ------------------------------------------------------------------ beasts
def lizard_skull_sdf(p,seed=0,gape=.22,horn=False):
    """unit skull: length 1 along +z from -.35 to .65"""
    q=sym(p); c,s=math.cos(gape),math.sin(gape); h=A([0,-.03,-.20]); v=p-h; pj=np.stack([v[:,0],c*v[:,1]+s*v[:,2],-s*v[:,1]+c*v[:,2]],1)+h; w=sym(pj); x,y,z=q.T
    d=chain(q,[(.04,.03,-.18),(.07,.05,.02),(.045,.02,.34),(.018,-.01,.58)],[.09,.075,.050,.036],.05); d=smin(d,chain(q,[(.13,.05,.0),(.155,.0,-.16),(.12,-.02,-.30)],[.028,.030,.022],.02),.025); d=smin(d,chain(q,[(.03,.10,.12),(.10,.115,.02),(.12,.07,-.08)],[.022,.030,.020],.02),.02)
    d=smax(d,-ell(q,(.125,.045,.045),(.060,.048,.065)),.012); d=smax(d,-ell(q,(.10,.055,-.13),(.040,.040,.060)),.012); d=smax(d,-ell(q,(.030,.035,.555),(.020,.022,.035)),.006); d=smax(d,-ell(p,(0,-.06,.15),(.06,.05,.45)),.02)
    if horn: d=smin(d,chain(q,[(.06,.11,-.10),(.10,.20,-.24),(.11,.24,-.40)],[.030,.020,.003],.01),.02)
    j=chain(w,[(.125,-.055,-.22),(.115,-.10,-.02),(.055,-.095,.36),(.012,-.085,.58)],[.030,.036,.026,.024],.03); return np.minimum(d,j)
def _lizteeth(mat,gape,n=9,L=.05):
    m=Mesh(); c,s=math.cos(gape),math.sin(gape); h=A([0,-.03,-.20]); V=[];F=[]
    for sd in (1,-1):
        for i in range(n):
            t=i/(n-1); 
            for up in (1,0):
                z=.10+.46*t; x=sd*(np.interp(z,[.02,.34,.58],[.098,.066,.030]) if up else np.interp(z,[-.02,.36,.58],[.112,.055,.028])); y=np.interp(z,[.02,.34,.58],[-.005,-.022,-.038]) if up else -.072; l=L*(1.2-.5*t)*(1.35 if i in(5,7) else 1); d=-1 if up else 1
                Q=[A([x,y,z-.013]),A([x+sd*.012,y,z]),A([x,y,z+.013]),A([x*.97,y+d*l,z-.012])]
                if not up: Q=[A([v[0],c*v[1]-s*v[2],s*v[1]+c*v[2]])+h for v in [a-h for a in Q]]
                o=len(V); V+=Q; f=[[0,1,3],[1,2,3],[2,0,3]]; f=f if (sd*d)<0 else [a[::-1] for a in f]; F+=[[o+a for a in b] for b in f]
    return Mesh().add(mat,V,F,np.zeros((len(V),2)))
@lru_cache(None)
def _lizskull(tris=420,gape=.22,horn=False,mat=OLD): return carve(mat,lambda p:lizard_skull_sdf(p,0,gape,horn),(-.2,-.42,-.45),(.2,.28,.68),.019,tris,uv=False,weight=lambda V:np.where(V[:,2]>-.15,1.4,.7))+_lizteeth(mat,gape)
@kept
def giant_lizard_skeleton(L=3.0,seed=0,hide=True):
    """half-eaten carcass of a giant lizard on its belly: bones and scraps of dry hide. Head to +z, tail curling, L metres"""
    r=np.random.default_rng(seed+2); m=Mesh(); sp=spline([(.10,.30,1.02),(.04,.36,.80),(-.02,.36,.45),(.0,.40,.05),(.05,.34,-.35),(.08,.18,-.75),(-.06,.075,-1.15),(-.34,.04,-1.48),(-.66,.03,-1.52)],46); T=np.gradient(sp,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    for i in range(45):
        c=(sp[i]+sp[i+1])/2; h=np.linalg.norm(sp[i+1]-sp[i])*.45; k=np.interp(i,[0,8,22,32,44],[.026,.034,.036,.022,.006]); B=_basis(T[i],(0,1,.0) if abs(T[i][1])<.9 else (0,0,1))
        m+=lathe(OLD,[(k*.95,-h),(k*.62,0),(k*.95,h)],6,cap=False).map(lambda v:v@B.T+c); sph=np.interp(i,[0,10,24,34,44],[.05,.11,.09,.03,.0]); 
        if sph>.012: m+=tube(OLD,[c+B[:,2]*k*.6,c+B[:,2]*(k+sph*.6)-T[i]*-.0,c+B[:,2]*(k+sph)+T[i]*-.03*0+T[i]*(-.02)],[.013,.011,.005],4,cap=False)
        if 7<=i<=23:
            t=(i-7)/16; W=np.interp(t,[0,.25,.6,1],[.17,.29,.31,.15]); 
            for sd in (1,-1):
                if r.random()<.12: continue
                o=B[:,0]*-sd; br=r.uniform(.45,.75) if (sd>0 and 11<i<18 and r.random()<.6) else 1.; q=[c+o*W*math.sin(a)*1.0+A([0,1.,0])*(-c[1]*.0+(.03*math.sin(a*2)-(c[1]*.80)*(1-math.cos(a))/1.75))+T[i]*(-.10*math.sin(a*.6)) for a in np.linspace(.12,.12+2.15*br,6)]; m+=tube(OLD,q,np.interp(np.arange(6),[0,5],[.0135,.0075]),4,cap=br<1)
    m+=_lizskull(520,.30,False).scale(.56).rot(18,14,6).move(.12,.215,1.20)
    pv=lambda x,y,z:A([x,y,z])
    for sd in (1,-1):
        S=sp[9]+A([sd*.20,-.10,.0]); m+=tube(OLD,[sp[8]+[sd*.05,.05,0],sp[9]+[sd*.15,-.02,-.02],S,S+[-sd*.10,-.10,.05]],[.02,.035,.03,.018],5,flat=.45); W=S+A([sd*.30,-S[1]+.06,.22*(1 if sd>0 else -.2)]); E,W=ik(S,W,.27,.24,(sd*.6,.9,-.5)); m+=longbone(OLD,S,E,.022,6,.01,1.6,1.6)+longbone(OLD,E+[.014,0,0],W+[.014,0,0],.013,5,thin=True)+longbone(OLD,E-[.014,0,0],W-[.014,0,0],.013,5,thin=True); m+=boney_hand(OLD,W,(sd*.4,-.05,1),(0,-1,0),sd,.25,4,1.75,.28)
        Hh=sp[25]+A([sd*.10,-.03,0]); m+=tube(OLD,[Hh+[-sd*.02,.06,.14],Hh,Hh+[-sd*.02,-.06,-.14]],[.018,.034,.014],5,flat=.5); An=Hh+A([sd*.34,-Hh[1]+.06,-.10]); K,An=ik(Hh,An,.33,.29,(sd*.7,.8,.8)); m+=longbone(OLD,Hh,K,.026,6,.012,1.6,1.7)+longbone(OLD,K+[.016,0,0],An+[.016,0,0],.016,5,thin=True)+longbone(OLD,K-[.016,0,0],An-[.016,0,0],.014,5,thin=True); m+=boney_hand(OLD,An,(sd*.5,-.05,1),(0,-1,0),-sd,.22,4,2.0,.28)
    if hide:
        def skin(u,v):
            i=22+u*19; k=np.floor(i).astype(int); f=(i-k)[:,None]; c=sp[k]*(1-f)+sp[np.minimum(k+1,45)]*f; t=T[k]; sd=np.stack([-t[:,2],np.zeros(len(u)),t[:,0]],1); sd/=np.linalg.norm(sd,axis=1)[:,None]; a=(v-.5)*math.radians(250); R=np.interp(u,[0,.25,.6,1],[.25,.21,.10,.045]); hgt=np.interp(u,[0,.4,1],[.10,.07,.03]); q=c+sd*(R*np.sin(a))[:,None]; q[:,1]=np.maximum(c[:,1]+hgt-(c[:,1]+hgt)*(1-np.cos(a*.86))*.62+.018*noise3(q*11),.006); return q
        m+=shell('leather_old',skin,18,12,lambda u,v,c:noise3(c*5.5+3.3)+.9*u-.25>-.42,.012)
        def skin2(u,v): q=np.stack([-.34-.30*v+.05*np.sin(u*5),.012+.035*(noise3(np.stack([u*4,v*4,u*0],1))+1)*np.sin(np.pi*np.clip(v,0,1)),.45-.75*u],1); return q
        m+=shell('leather_old',skin2,8,5,lambda u,v,c:noise3(c*6+1.7)>-.38,.01)
    return tidy(m.scale(L/3.0)).boxuv()
@kept
def fish_skeleton_big(L=1.4,seed=0):
    """picked-clean monster fish lying on its side on the floor, head to -x"""
    m=Mesh(); r=np.random.default_rng(seed); X=np.linspace(-.24,.40,20); y=lambda x:.035+.02*np.cos(x*4)
    m+=tube(OLD,np.stack([X,y(X),.012*np.sin(X*7)],1),np.interp(np.arange(20)%2,[0,1],[.010,.017])*np.interp(X,[-.24,.4],[1.1,.55]),6)
    for i,x in enumerate(X[1:-2]):
        h=np.interp(x,[-.24,-.05,.2,.4],[.13,.17,.10,.03]); 
        for sd in (1,-1): 
            if r.random()<.08: continue
            m+=tube(OLD,[(x,y(x),0),(x+.03,.055+.02*(sd>0),sd*h*.55),(x+.075,.012,sd*h)],[.0062,.005,.0018],3,cap=False)
    def head(p):
        z=p[:,2]; d=ell(p,(-.36,.05,0),(.155,.052,.125)); d=smax(d,-ell(p,(-.47,.055,.035),(.075,.08,.030)),.01); d=smax(d,-ell(p,(-.335,.085,-.030),(.033,.05,.030)),.008); d=smax(d,-chain(p,[(-.27,.09,.08),(-.245,.10,0),(-.27,.09,-.08)],.010),.008); d=smax(d,-(p[:,0]*-1-.245)-.0+.02*np.cos(z*22)*0,.012) if 0 else d; return smax(d,-p[:,1]+.004,.004)
    m+=carve(OLD,head,(-.53,0,-.14),(-.19,.12,.14),.0085,420,uv=False)
    for k in range(9):
        for sd in (1,-1): x=-.49+k*.013; m+=tube(OLD,[(x,.05,.035+sd*.030-.004),(x+.004,.05,.035+sd*.012)],[.006,.001],4,cap=False)
    for i in range(9): a=(i-4)*.19; m+=tube(OLD,[(.39,.03,0),(.47,.02,.055*a*2.4),(.40+.20*math.cos(a),.008,.21*math.sin(a)*1.25)],[.007,.006,.0025],3,cap=False)
    for i in range(8): x=-.12+i*.045; m+=tube(OLD,[(x,.03,-np.interp(x,[-.24,-.05,.2],[.13,.17,.10])*.95),(x+.055,.01,-np.interp(x,[-.24,-.05,.2],[.13,.17,.10])-.075+.007*i)],[.005,.002],3,cap=False)
    return tidy(m.scale(L)).boxuv()
@kept
def ribcage_big(L=1.6,seed=0):
    """ribs of something huge, standing like a broken boat, spine down the middle (z)"""
    m=Mesh(); r=np.random.default_rng(seed); n=9; Z=np.linspace(-.5,.5,n)
    m+=tube(OLD,[(.02*math.sin(z*6),.055+.02*math.cos(z*5),z*1.12) for z in np.linspace(-.5,.5,24)],[.034 if i%2 else .052 for i in range(24)],7)
    for i,z in enumerate(Z):
        s_=math.sin((i+1.2)/(n+1)*math.pi)**.6; m+=tube(OLD,[(0,.05,z*1.05),(0,-.0,z*1.05),(0,.012,z*1.05-.05)],[.03,.02,.01],4)
        for sd in (1,-1):
            br=1. if r.random()>.28 else r.uniform(.35,.7); a=np.linspace(.05,2.35*br,8); m+=tube(OLD,[(sd*.40*s_*math.sin(t)*(1.02+.04*r.normal()),.05+.33*s_*(1-math.cos(t)),z*1.05+.10*math.sin(t*.8)) for t in a],np.interp(a/2.35,[0,.2,.7,1],[.028,.030,.024,.008 if br==1 else .02]),6)
    return tidy(m.scale(L)).boxuv()

# ------------------------------------------------------------------ heaps
def _femur(r=.0135,L=.42,mat=OLD,lod=False): return longbone(mat,(-L/2,0,0),(L/2,0,0),r,5 if lod else 6,.01,1.5,1.9,lod=lod)
@kept
def bone_pile(r=.5,seed=0,skulls=None):
    """heap of mixed bones, radius r"""
    R=np.random.default_rng(seed+5); m=Mesh(); H=r*.42; h=lambda d:H*np.clip(1-(d/r)**1.6,0,1); ns=max(1,int(r*7)) if skulls is None else skulls
    def mound(p):
        d=np.hypot(p[:,0],p[:,2]); n=noise3(p*5+seed); return smax((p[:,1]-h(d)*.72-.030*fbm(p*9+seed,3)-.014*np.abs(np.sin(p[:,0]*40+6*n)))*.7,d-r*(.86+.10*n),.03)
    m+=carve(OLD,mound,(-r,-.02,-r),(r,H*1.2,r),r/22,240,uv=False)
    for i in range(int(16+r*44)):
        a=R.uniform(0,6.28); d=r*math.sqrt(R.random())*1.02; y=h(d)*R.uniform(.62,.95)+.012; k=R.integers(0,5); b=(_femur(.0135,R.uniform(.3,.42),lod=True) if k<2 else _femur(.0085,.25,lod=True) if k==2 else tube(OLD,[(.13*math.cos(t),0,.10*math.sin(t)) for t in np.linspace(.3,2.7,6)],.0062,3,cap=False) if k==3 else _vert())
        if R.random()<.25: b=paintless(b,'bone')
        m+=b.rot(R.uniform(-14,14),0,R.uniform(-22,22)*(1 if d<r*.8 else .15)).rot(0,R.uniform(0,360)).move(d*math.cos(a),max(y,.012),d*math.sin(a))
    for i in range(ns):
        a=R.uniform(0,6.28) if i else 1.3; d=r*R.uniform(.1,.72); m+=skull_raw(280,.0,i%3==0,i%3).rot(R.uniform(-25,20),0,R.uniform(-30,30)).rot(0,math.degrees(math.atan2(math.cos(a),math.sin(a)))+R.uniform(-40,40)).move(d*math.cos(a),h(d)*.88+.10,d*math.sin(a))
    return tidy(m.map(lambda v:np.stack([v[:,0],np.maximum(v[:,1],0),v[:,2]],1))).boxuv()
def paintless(m,mat): return m.remat(OLD,mat)
@kept
def skull_wall_cluster(n=12,seed=0,w=None):
    """n skulls packed in a wall niche or ossuary row with bones between. Back on z=0, base y=0, looks to +z"""
    R=np.random.default_rng(seed+9); m=Mesh(); cols=max(2,int(round(math.sqrt(n*1.7)))); i=0; row=0
    while i<n:
        k=cols-(row%2); 
        for c in range(k):
            if i>=n: break
            x=(c-(k-1)/2)*.172+R.normal()*.008; m+=skull_raw(250,.0,False,i%3).scale(R.uniform(.94,1.06)).rot(R.uniform(-8,16),R.uniform(-22,22),R.uniform(-9,9)).move(x,.085+row*.178,.115+R.uniform(-.015,.02)); i+=1
        if row and k<cols:
            for c in range(2): m+=longbone(OLD,((c*2-1)*(k*.086+.045),.03+row*.178,.03),((c*2-1)*(k*.086+.045)+.01,.09+row*.178,.17),.015,5,0,1.6,1.8,lod=True)
        row+=1
    return tidy(m.map(lambda v:np.stack([v[:,0],np.maximum(v[:,1],0),np.maximum(v[:,2],0)],1))).boxuv()
def _vert():
    m=lathe(OLD,[(0,-.012),(.022,-.012),(.017,0),(.022,.012),(0,.012)],7); m+=tube(OLD,[(0,0,-.012),(0,-.004,-.04),(0,-.014,-.062)],[.010,.007,.003],4); 
    for s in (1,-1): m+=tube(OLD,[(s*.010,0,-.018),(s*.032,.002,-.030),(s*.042,.004,-.034)],[.007,.006,.004],4)
    return m

# ================================================================== MOVABLE
def _skp(m): return _centre(tidy(m).boxuv())
@prop('skull_human',col='hull',mass=.9,sound='ceramic',brk='bone_old')
@kept
def skull_human(): return _skp(skull_raw(400,0.,False,1))
@prop('skull_human_jaw',col='hull',mass=1.0,sound='ceramic',brk='bone_old')
@kept
def skull_human_jaw(): return _skp(skull_raw(430,.12,True,2))
@prop('skull_ogre',col='hull',mass=3.0,sound='ceramic',brk='bone_old')
@kept
def skull_ogre():
    """twice human size, heavy brow, underbite with tusks"""
    m=carve(OLD,lambda p:skull_sdf(p*[1,1.12,1]*[1,1,1],0.05,True,seed=4,brow=1.7,tusk=1.,nose=.3),(-.095,-.16,-.12),(.095,.12,.125),.0045,520,uv=False,weight=skull_w); return _skp(m.scale(2.05,1.9,2.0))
@prop('skull_gnome',col='hull',mass=.5,sound='ceramic',brk='bone_old')
@kept
def skull_gnome():
    """small, domed, with a long sharp nose bone"""
    def f(p): d=skull_sdf(p,0,False,seed=6,brow=.8,nose=1.5); d=smin(d,ell(p,(0,.075,-.02),(.066,.07,.075)),.03); return smin(d,chain(p,[(0,.008,.085),(0,-.012,.112),(0,-.032,.128)],[.0085,.0065,.002]),.008)
    m=carve(OLD,f,(-.09,-.09,-.12),(.09,.16,.135),.0045,360,uv=False,weight=skull_w)+_teeth(OLD,0,False,6)
    for sd in (-1,1): m+=lathe('coal',[(.0155,0),(0,.0005)],7,cap=False).rot(90,sd*14).move(sd*.0305,.0015,.0545)
    return _skp(m.scale(.72))
def _spiral(sd,turns=1.35,R0=.085,n=20,r0=.026,grow=1.0):
    P=[];r=[]
    for t in np.linspace(0,1,n): a=t*turns*2*math.pi; R=R0*(1-.42*t); P.append((sd*(.035+.17*t*grow+.02*math.sin(a)),.055+R*math.sin(a+.9)*1.0-R0*math.sin(.9)*1.0+.02,-.07-R*math.cos(a+.9)+R0*math.cos(.9))); r.append(r0*(1-t)**.8+.003)
    return P,r
@prop('skull_sheep',col='hull',mass=1.6,sound='ceramic',brk='bone_old')
@kept
def skull_sheep():
    """great ram skull: barbed spiral horns, runes cut in the brow"""
    def f(p):
        q=sym(p); x,y,z=q.T; d=smin(ell(p,(0,.060,-.055),(.047,.042,.060)),chain(p,[(0,.052,.0),(0,.030,.075),(0,.010,.165)],[.046,.034,.020],.03),.02)
        d=smin(d,chain(q,[(.044,.055,.028),(.056,.052,-.004),(.046,.045,-.040)],[.012,.014,.010],.01),.008); d=smax(d,-ell(q,(.056,.050,.002),(.024,.021,.024)),.004); d=smax(d,-ell(p,(0,.030,.165),(.012,.015,.050)),.005); d=smax(d,-ell(p,(0,-.012,.10),(.012,.022,.10)),.008)
        d=smin(d,chain(q,[(.024,.012,.030),(.020,.0,.09)],[.014,.010]),.012); return smin(d,cap(q,(.022,.090,-.055),(.045,.108,-.075),.022,.022),.02)
    m=carve(OLD,f,(-.09,-.03,-.13),(.09,.15,.20),.0052,340,uv=False,weight=lambda V:np.where(V[:,2]>-.04,1.5,.6))
    for i in range(6):
        for sd in (1,-1): z=.035+i*.012; m+=tube(OLD,[(sd*.0215,.002,z),(sd*.0205,-.012,z)],[.0062,.004],4,cap=True)
    for sd in (1,-1):
        P,r=_spiral(sd); P=A(P)+[0,.035,0]; m+=tube('horn',P,A(r)*(1+.10*(np.arange(20)%2)),6,cap=False); T=np.gradient(P,axis=0); c=P.mean(0)
        for i in range(2,20,2): o=P[i]-[P[i][0],c[1],c[2]]; o/=np.linalg.norm(o)+1e-9; T_=T[i]/np.linalg.norm(T[i]); m+=tube('horn',[P[i]+o*r[i]*.6,P[i]+o*(r[i]+.016)-T_*.006,P[i]+o*(r[i]+.026)-T_*.018],[.0095,.006,.0012],4,cap=False)
        m+=lathe('coal',[(.015,0),(0,.0005)],6,cap=False).rot(0,0,-90*sd).move(sd*.046,.050,.002)
    st=[((0,0),(0,1)),((0,1),(.5,.65)),((0,.5),(.5,.15)),((1,0),(1,1)),((1,1),(1.5,.5)),((1.5,.5),(1,.35)),((2,0),(2.4,1)),((2.4,1),(2.8,0)),((2.15,.4),(2.65,.4))]
    for (a,b),(c,d) in st:
        g=lambda u,v:A([(u-1.4)*.015,.0885-.032*(1-v)*.55+.001,.004+.032*(1-v)]); m+=tube('coal',[g(a,b),g(c,d)],.0016,3)
    return _skp(m)
@prop('skull_rat',col='hull',mass=.08,sound='ceramic',brk='bone')
@kept
def skull_rat():
    def f(p): q=sym(p); d=smin(ell(p,(0,.012,-.012),(.0105,.010,.016)),chain(p,[(0,.012,0),(0,.008,.024)],[.0085,.0045]),.006); d=smin(d,chain(q,[(.006,.008,.010),(.0125,.008,.0),(.010,.008,-.014)],.0018),.002); d=smax(d,-ell(q,(.0095,.014,.004),(.0045,.0045,.006)),.001); return d
    m=carve('bone',f,(-.016,-.002,-.032),(.016,.026,.032),.00125,150,uv=False)
    for s in (1,-1): m+=tube('bone',[(s*.0016,.006,.027),(s*.0016,.0,.030),(s*.0014,-.007,.026)],[.0016,.0015,.0004],4); m+=tube('bone',[(s*.010,.004,-.012),(s*.007,-.004,.004),(s*.002,-.003,.022)],[.0022,.0026,.0012],4)
    return _skp(m.scale(1.5))
@prop('skull_lizard',col='hull',mass=1.2,sound='ceramic',brk='bone_old')
@kept
def skull_lizard(): return _skp(_lizskull(330,.16,True).scale(.34))
@prop('bone_long',col='cyl',mass=.4,sound='ceramic',brk='bone_old')
def bone_long(): return _skp(_femur(.0145,.44)+sphere(OLD,.021,6,4).move(-.215,-.012,.022))
@prop('bone_rib',col='box',mass=.1,sound='ceramic')
def bone_rib(): return _skp(tube(OLD,[(.13*math.cos(t),.012*math.sin(t*2),.105*math.sin(t)) for t in np.linspace(.15,2.7,10)],[.010,.0085,.0075,.007,.007,.007,.007,.0065,.006,.005],5,flat=1.4))
@prop('bone_jaw',col='box',mass=.25,sound='ceramic')
@kept
def bone_jaw():
    f=lambda p:smax(smin(chain(sym(p),[(.0535,-.030,-.004),(.0515,-.076,.004),(.032,-.103,.046),(.0,-.110,.0665)],[.0075,.0115,.0115,.0125],.012),smax((np.abs(np.sqrt((p[:,0]/.0265)**2+((p[:,2]-.034)/.0375)**2)-1)-.15)*.03,np.abs(p[:,1]+.0965)-.008,.003),.004),-ell(p,(0,-.09,.02),(.030,.05,.034)),.006)
    m=carve(OLD,f,(-.075,-.13,-.03),(.075,-.01,.09),.004,170,uv=False); t=_teeth(OLD,0,True,1); v,F_,u=t.parts[OLD]; k=v[F_][:,:,1].max(1)<-.079; m.add(OLD,v,F_[k],u); return _skp(m)
@prop('bone_vertebra',col='box',mass=.12,sound='ceramic')
def bone_vertebra(): return _skp(_vert().rot(90).scale(1.5))
@prop('bone_hand',col='box',mass=.15,sound='ceramic')
def bone_hand(): return _skp(boney_hand(OLD,(0,0,0),(0,0,1),(0,-1,0),1,.35,4,1.05,.2)+longbone(OLD,(.012,0,-.02),(.016,.0,-.14),.008,5,0,1.2,.9,True)+longbone(OLD,(-.012,0,-.02),(-.012,.004,-.10),.008,5,0,1.2,.9,True))
@prop('horn_ram',col='hull',mass=.7,sound='ceramic')
def horn_ram(): P,r=_spiral(1,1.15,.095,20,.036,.55); return _skp(tube('horn',P,A(r)*(1+.09*(np.arange(20)%2)),8))
@prop('horn_antler',col='hull',mass=.9,sound='ceramic')
def horn_antler(): return _skp(antler('horn',1.).rot(0,0,-70))
def antler(mat,sd=1.,s=1.):
    """one stag antler growing up from the origin"""
    B=spline([(0,0,0),(.05,.10,-.05),(.14,.24,-.09),(.19,.40,-.05),(.17,.55,.04)],12); m=tube(mat,B,np.interp(np.arange(12),[0,1,8,11],[.024,.018,.013,.003]),6)
    for i,(d,L) in enumerate([((.02,.05,.16),1.),((.03,.09,.14),.8),((.10,.10,.10),.9),((-.06,.10,.06),.7)]): p=B[[1,4,7,9][i]]; d=A(d)*L; m+=tube(mat,[p,p+d*.5+[.012,-.004,0],p+d+[0,.035,0]],[.012,.0095,.0015],5,cap=False)
    m+=lathe(mat,[(.018,-.008),(.030,0),(.030,.008),(.018,.016)],7); return m.scale(sd*s,s,s)
@prop('tooth_big',col='cyl',mass=.2,sound='ceramic')
def tooth_big(): return _skp(tube('bone',spline([(0,0,0),(.004,.05,.006),(.02,.10,.02),(.05,.145,.035)],7),[.021,.024,.021,.017,.012,.007,.001],7)+tube(OLD,[(0,-.03,-.004),(0,0,0),(.003,.02,.002)],[.012,.0225,.0235],7))
@prop('egg_lizard',col='ball',mass=1.2,sound='cloth',brk='eggshell')
@kept
def egg_lizard(): return _skp(carve('eggshell',lambda p:ell(p,(0,.13,0),(.098-.10*(np.clip(p[:,1],0,.3)-.13)[:,None]*0,.130,.098) if 0 else (.098,.130,.098))-.007*fbm(p*16,3)+.012*np.exp(-((p[:,0]-.05)**2+(p[:,1]-.17)**2+(p[:,2]-.07)**2)/.0009)+.05*(p[:,1]-.13)*.35,(-.12,-.01,-.12),(.12,.29,.12),.011,230,uv=False).rot(0,0,64))
@prop('eggshell_half',col='hull',mass=.1,sound='ceramic')
def eggshell_half():
    r=np.random.default_rng(3); n=13; J=r.uniform(-.022,.030,n); J[-1]=J[0]; a=np.linspace(-math.pi/2,.18,6); V=[]
    for i,q in enumerate(a):
        for j in range(n): t=j/(n-1)*2*math.pi; y=.115*(1+math.sin(q))+(J[j] if i==5 else J[j]*.3 if i==4 else 0); V.append((.098*math.cos(q)*math.cos(t),y,.098*math.cos(q)*math.sin(t)))
    F=[[i*n+j,(i+1)*n+j,(i+1)*n+j+1] for i in range(5) for j in range(n-1)]+[[i*n+j,(i+1)*n+j+1,i*n+j+1] for i in range(1,5) for j in range(n-1)]; V=A(V); m=Mesh().add('eggshell',V,F,np.zeros((len(V),2))); c=A([0,.115,0]); m.add('eggshell',c+(V-c)*.95,[f[::-1] for f in F],np.zeros((len(V),2)))
    lip=[]; o=5*n
    for j in range(n-1): lip+=[[o+j,o+n*6+j,o+n*6+j+1],[o+j,o+n*6+j+1,o+j+1]]
    W=np.vstack([V,c+(V-c)*.95]); m.add('eggshell',W,A(lip)*[1,1,1]-0 if 0 else [[o+j,6*n+o+j,6*n+o+j+1] for j in range(n-1)]+[[o+j,6*n+o+j+1,o+j+1] for j in range(n-1)],np.zeros((len(W),2))); return _skp(m.rot(0,0,14))
@prop('mummified_rat',col='box',mass=.2,sound='cloth')
@kept
def mummified_rat():
    """dry flat rat, ribs through the hide, tail like a wire"""
    def f(p):
        x,y,z=p.T; q=sym(p); d=chain(p,[(0,.020,-.055),(.004,.024,-.015),(0,.022,.035),(.004,.024,.062)],[.019,.017,.019,.011],.012); d=d-.0022*np.sin(z*330)*(np.abs(z-.012)<.03)*(y>.012); d=smin(d,chain(p,[(.004,.026,.070),(.012,.022,.094),(.016,.016,.112)],[.0125,.0095,.0035],.006),.008)
        d=smax(d,-chain(p,[(.012,.010,.096),(.020,.010,.112)],.0035),.002); return smin(d,chain(q,[(.012,.016,.074),(.018,.032,.066)],[.003,.0065]),.003)
    m=carve('leather_old',f,(-.03,0,-.08),(.035,.045,.12),.0028,300,uv=False)
    for x,z,t in ((.016,.045,.03),(-.016,.040,.025),(.018,-.045,-.03),(-.018,-.05,-.02)): s=1 if x>0 else -1; m+=tube('leather_old',[(x*.7,.018,z),(x*1.9,.016,z+t*.3),(x*2.3,.006,z+t)],[.006,.0035,.0025],4); m+=tube(OLD,[(x*2.3,.006,z+t),(x*2.5,.003,z+t+.012*(1 if t>0 else -1))],[.003,.001],3)
    m+=tube('leather_old',spline([(0,.018,-.070),(.01,.010,-.10),(-.03,.006,-.135),(-.085,.006,-.13),(-.11,.010,-.09)],10),np.linspace(.0055,.0012,10),4); return _skp(m)
