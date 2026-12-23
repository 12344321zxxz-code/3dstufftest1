"""Things only the sheep-fauns own: felt hats, wellies, umbrella, herb bundles, rune-carved ram skulls, long-case clock, hair knitting, toys, locked chest...
@props start with bu_ (movable); plain functions are static. Base y=0, front +z, unless stated"""
from functools import lru_cache
from holelib import *
from props._home import *
from props import roots as RT, _kit as KT
from props import kitchen as K
# ------------------------------------------------------------------ hats
def felt_hat(mat='cloth_red_felt',band='leather',h=.36,seed=0,bend=1.,feather=False,brim=.152):
    """pointed felt hat with a slouching tip, standing on its brim"""
    g=R(seed); m=lathe(mat,[(0,h*.30),(.066,.030),(.079,.004),(brim*.97,-.002),(brim,.004),(brim*.98,.010),(.100,.014),(.088,.024),(.0855,.050),(.078,.10),(.066,.16),(.050,.22),(.034,.28),(.019,h*.93),(.008,h),(0,h+.002)],16); a0=g.uniform(0,6.28); w=g.uniform(0,6.28,3); k=.30*bend
    def fn(v):
        a=np.arctan2(v[:,0],v[:,2]); q=np.hypot(v[:,0],v[:,2]); y=v[:,1]; o=v.copy(); b=np.clip((q-.085)/(brim-.085),0,1)*(y<.02); o[:,1]+=b**1.4*(.020*np.sin(2*a+w[0])+.012*np.sin(3*a+w[1])+.010); c=np.clip((y-.045)/(h-.045),0,1); cr=(1-.10*np.sin(y*85+w[2]+1.5*np.sin(a+w[0]))*c*(1-c)*2.2); o[:,0]*=cr; o[:,2]*=cr
        d=c**2.1*k; o[:,0]+=np.sin(a0)*d+.012*np.sin(y*24+w[1])*c; o[:,2]+=np.cos(a0)*d; o[:,1]-=c**2.6*h*.42*bend; return o
    m=m+lathe(band,[(.0885,.018),(.0905,.024),(.0880,.046),(.0850,.050)],16); m=m.map(fn)
    p=fn(np.array([[0,.034,.0905]]))[0]; m+=KT.torus('brass',.014,.0028,4,4).rot(0,0,45).scale(1.1,1,1).move(p[0],p[1],p[2]+.002) if band!='rope' else Mesh()
    if feather:
        P=spline([(.086,.035,.02),(.100,.09,.02),(.120,.15,.0),(.118,.20,-.03)],6); m+=tube('bone',P,[.002,.002,.0018,.0015,.001,.0006],4)+RT.ribbon('eggshell' if seed%2 else 'leaf_black',P[1:],[.012,.026,.030,.024,.004],(0,0,1),metres=True,both=True,fold=.15)
    return m
HT=dict(col='cyl',mass=.15,sound='cloth')
@prop('bu_hat_red_a',**HT)
def bu_hat_red_a(): return felt_hat('cloth_red_felt','leather',.37,1,1.0,True)
@prop('bu_hat_red_b',**HT)
def bu_hat_red_b(): return felt_hat('cloth_red_felt','cloth_purple_felt',.30,2,.55)
@prop('bu_hat_red_c',**HT)
def bu_hat_red_c(): return felt_hat('cloth_red_felt','rope',.42,5,1.35,False,.135)
@prop('bu_hat_purple_a',**HT)
def bu_hat_purple_a(): return felt_hat('cloth_purple_felt','leather',.38,3,1.15)
@prop('bu_hat_purple_b',**HT)
def bu_hat_purple_b(): return felt_hat('cloth_purple_felt','cloth_mustard',.29,4,.6,True,.165)
@prop('bu_hat_purple_c',**HT)
def bu_hat_purple_c(): return felt_hat('cloth_purple_felt','rope',.43,8,1.3,False,.14)
HATS=['bu_hat_red_a','bu_hat_purple_a','bu_hat_red_b','bu_hat_purple_b','bu_hat_red_c','bu_hat_purple_c']
# ------------------------------------------------------------------ boots, umbrella
def welly(mat='leather_old',trim='cloth_mustard',s=1.,seed=0,flop=.0):
    """rubber boot, toe to +z"""
    g=R(seed); P=spline([(0,.034,.090),(0,.040,.045),(0,.050,-.005),(0,.085,-.045),(0,.15,-.052),(flop*.02,.23,-.050),(flop*.05,.31,-.046-flop*.03)],15); r=np.interp(np.linspace(0,1,15),[0,.05,.14,.30,.42,.55,.78,1],[.026,.036,.043,.043,.043,.043,.050,.055]); m=tube(mat,P,r,10,uv_rep=1); m=m.map(lambda v:np.stack([v[:,0]*(1-.10*(v[:,1]<.07)),np.maximum(v[:,1],.014)+.0025*np.sin(v[:,1]*95)*(v[:,1]>.10)*(v[:,1]<.2),v[:,2]],1))
    e=P[-1]; m+=ring(trim,.055,.0055,14,5,axis='y').move(*e)+disc('coal',.052,e[1]-.045,10).move(e[0],0,e[2]); n=14; so=[(.038*math.sin(a)*(1.10 if math.cos(a)>0 else .92),.036+.098*math.cos(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]; m+=prism('coal',[(x,z) for x,z in so],.016)+prism('coal',[(.033*math.sin(a),-.045+.036*math.cos(a)) for a in np.linspace(0,2*math.pi,10,endpoint=False)],.022); return m.scale(s)
BT=dict(col='box',mass=.6,sound='cloth')
@prop('bu_welly',**BT)
def bu_welly(): return welly('leather_old','cloth_mustard',1.0,1,.4)
@prop('bu_welly_small',**BT)
def bu_welly_small(): return welly('enamel_red','ceramic_white',.66,2,.2)
@prop('bu_welly_lying',**BT)
def bu_welly_lying(): m=welly('leather_old','cloth_mustard',1.0,3,-.8).rot(0,0,84); lo,hi=m.bounds(); return m.move(-(lo[0]+hi[0])/2,-lo[1],0)
def umbrella(mat='cloth_purple_felt',seed=0):
    """furled umbrella standing on its tip, crook at the top"""
    n=8; V=[];U=[];F=[]; rows=[(.010,.12),(.030,.20),(.036,.34),(.030,.52),(.016,.66),(.008,.70)]; k=n*2+1
    for j,(r,y) in enumerate(rows):
        for i in range(k): a=2*math.pi*i/(k-1); q=r*(1.12 if i%2 else .72); a+=.9*y; V.append((q*math.sin(a),y,q*math.cos(a))); U.append((i/(k-1)*.5,y/.6))
    for j in range(len(rows)-1):
        for i in range(k-1): a=j*k+i; F+=[[a,a+1,a+k+1],[a,a+k+1,a+k]]
    return Mesh().add(mat,V,F,U)+tube('wood_fancy',[(0,0,0),(0,.10,0),(0,.80,0),(0,.86,0),(.015,.905,0),(.045,.925,0),(.075,.905,0),(.082,.865,0)],[.004,.007,.0075,.010,.010,.010,.010,.011],7)+lathe('brass',[(.004,0),(.007,.03),(.009,.05),(.006,.052)],7)+lathe('brass',[(.0105,.80),(.0125,.805),(.0125,.83),(.0105,.835)],8)+ring('leather',.031,.003,8,4,axis='y').move(0,.52,0)
@prop('bu_umbrella',col='cyl',mass=.5,sound='cloth')
def bu_umbrella(): m=umbrella('cloth_purple_felt').rot(90,0,0); lo,hi=m.bounds(); return m.move(0,-lo[1],-(lo[2]+hi[2])/2)
def umbrella_stand(seed=0,n=3):
    """hollow log with umbrellas and a walking stick"""
    g=R(seed); r=.13; h=.46; m=RT.limb('bark_oak',[(0,-.01,0),(0,.02,0),(0,h*.5,0),(0,h,0)],[r*1.12,r*1.05,r*.96,r],13,seed,cap=False)+lathe('end_grain',[(r*1.0,h-.004),(r*.80,h+.004),(r*.78,h-.10)],13)+disc('coal',r*.8,h-.10,10)
    C=['cloth_purple_felt','cloth_green','cloth_polka']
    for i in range(n): a=i*2.2+seed; m+=umbrella(C[i%3],i).rot(g.uniform(6,10),0,0).move(0,.03,-.05).rot(0,math.degrees(a),0)
    return m+tube('bark_pale',spline([(.03,.05,.04),(.05,.5,.07),(.075,.95,.10),(.03,1.0,.11),(-.01,.96,.10)],10),[.011,.011,.012,.011,.011,.012,.012,.013,.013,.010],6)
# ------------------------------------------------------------------ plants for tea
HK=['wildflowers','fern','ivy_green','grass_tuft','leaf_branch_autumn']
def herb_bundle(kind=0,L=.42,seed=0):
    """dried bunch tied with string, hangs from the ORIGIN down to y=-L"""
    g=R(seed); b=RT.Bag(); mt=HK[kind%5]; b.add(tube('rope',[(0,.02,0),(.004,-.05,0),(0,-.09,0)],.003,4,cap=False),ring('rope',.016,.005,8,4,axis='y').move(0,-.095,0),ring('rope',.017,.005,8,4,axis='y').move(0,-.104,0))
    for i in range(9): a=g.uniform(0,6.28); b.add(tube('straw' if kind%2 else 'bark_moss',[(.022*math.cos(a),-.03,.022*math.sin(a)),(.006*math.cos(a),-.10,.006*math.sin(a)),(.05*math.cos(a+.3),-L*.62,.05*math.sin(a+.3))],[.0022,.0026,.0014],3,cap=False))
    for i in range(5): a=i*72+g.uniform(-15,15); w=L*g.uniform(.55,.8); q=math.radians(a); P=np.array([(0,-.10,0),(math.sin(q)*.03,-L*.45,math.cos(q)*.03),(math.sin(q)*.055,-L*g.uniform(.9,1.05),math.cos(q)*.055)]); b.add(RT.ribbon(mt,P,[w*.45,w*.95,w],(math.cos(q),0,-math.sin(q)),v=(0,1),fold=.18))
    return b.mesh()
def garlic_string(L=.55,seed=0,mat='ceramic_white'):
    """plaited string of bulbs. hangs from the origin"""
    g=R(seed); m=tube('straw',[(0,.02,0),(.006,-L*.5,0),(0,-L,0)],[.006,.009,.004],5)
    for i in range(int(L/.045)): a=i*2.4; y=-.06-i*.045; m+=lathe(mat,[(0,-.030),(.014,-.028),(.024,-.012),(.022,.004),(.008,.018),(.003,.034),(0,.035)],8).rot(g.uniform(20,50),0,0).move(0,0,.022).rot(0,math.degrees(a),0).move(0,y,0)
    return m
@prop('bu_vase_wilted',col='cyl',mass=.6,sound='ceramic',brk='ceramic_blue')
def bu_vase_wilted():
    g=R(4); m=K.pot('ceramic_blue',[(0,.003),(.030,0),(.036,.006),(.048,.045),(.046,.085),(.026,.125),(.021,.150),(.030,.168)],.004,14)+lathe('ceramic_white',[(.0478,.052),(.0484,.060),(.0476,.068)],14)
    for i in range(6): a=i*1.05+.3; c,s=math.cos(a),math.sin(a); k=g.uniform(.7,1.1); P=spline([(0,.10,0),(c*.02,.21,s*.02),(c*.075*k,.29*k,s*.075*k),(c*.135*k,.235*k,s*.135*k),(c*.150*k,.15*k,s*.150*k)],8); m+=tube('bark_moss',P,.0022,4,cap=False)+lump(['cloth_red_felt','cloth_purple_felt','cloth_mustard'][i%3],.017,.012,.017,7,4,i,.35,8).rot(g.uniform(130,200),0,g.uniform(-30,30)).move(P[-1][0],P[-1][1]+.004,P[-1][2]); m+=RT.ribbon('leaf_black' if i%2 else 'moss',P[2:6]-[0,.004,0],[.004,.022,.016,.002],(s,0,-c),metres=True,both=True,fold=.2)
    return m
def plant_pot(seed=0,h=.55,wilt=True):
    g=R(seed); m=K.pot('clay_pot',[(0,.003),(.082,0),(.088,.006),(.115,.15),(.128,.155),(.130,.19),(.122,.192)],.010,16)+disc('soil_black',.108,.165,12,.012); b=RT.Bag()
    for i in range(9): b.add(RT.grow_card('fern',[g.normal(0,.02),.17,g.normal(0,.02)],h*.55,h*g.uniform(.8,1.15),i*40+g.uniform(-15,15),.55 if wilt else .3,seed*9+i,5,.15,.9))
    return m+b.mesh()
# ------------------------------------------------------------------ skulls and bones
def _ram(p):
    q=p.copy(); q[:,0]=np.abs(q[:,0]); d=sd_ellipsoid(p,(0,.018,-.040),(.050,.048,.066)); d=smin(d,sd_capsule(p,(0,.012,.0),(0,-.020,.138),.041,.0215),.026); d=smin(d,sd_ellipsoid(p,(0,-.026,.150),(.021,.010,.026)),.010); d=smin(d,sd_ellipsoid(q,(.041,.016,.012),(.018,.026,.029)),.010); d=smin(d,sd_capsule(q,(.044,-.004,.025),(.030,-.030,.090),.010,.007),.012); d=smin(d,sd_capsule(q,(.030,.056,-.035),(.044,.066,-.045),.024,.022),.014)
    d=smin(d,sd_box(q,(.021,-.043,.055),(.007,.010,.044),.004),.006); d=d+np.where((p[:,1]<-.038)&(p[:,2]>.0),.0024*np.cos(p[:,2]*2*math.pi/.0145),0)
    d=smax(d,-sd_ellipsoid(q,(.057,.013,.015),(.020,.0185,.0205)),.004); d=smax(d,-sd_ellipsoid(p,(0,-.004,.148),(.0115,.017,.032)),.004); d=smin(d,sd_capsule(p,(0,-.008,.118),(0,-.022,.162),.0035,.0025),.003); d=smax(d,-sd_ellipsoid(p,(0,-.050,.040),(.013,.016,.075)),.004)
    return d+.0012*fbm(p*60,2)
def _march(sdf,o,d,n=40):
    o=np.asarray(o,float).copy(); d=np.asarray(d,float)
    for _ in range(n): o=o+d*np.clip(sdf(o),-.02,.02)[:,None]
    return o
@lru_cache(None)
def ram_skull(seed=0,runes=True,tris=820,barbs=True):
    """rune-carved sheep skull, wicked spiral horns with barbs. ORIGIN at the middle of the skull, muzzle to +z (about .22 long, .42 wide)"""
    g=R(seed); m=sculpt('bone_old',_ram,(-.075,-.075,-.12),(.075,.1,.19),.0042,tris); ts=g.uniform(.92,1.08)
    for s in(-1,1):
        n=26; t=np.linspace(0,1,n); th=math.radians(78)+t*math.radians(415)*ts; Rr=.088*(1-.55*t)+.012; P=np.stack([s*(.040+.150*t**1.15),.012+Rr*np.sin(th)-.02*t,-.052+Rr*np.cos(th)*1.0],1); P[0]=[s*.030,.052,-.040]; P[1]=[s*.040,.078,-.044]; P=spline(P,30); u=np.linspace(0,1,30); rr=(.0265*(1-u)**.75+.002)*(1+.10*np.sin(u*110)); m+=tube('horn',P,rr,7,uv_rep=1)
        if barbs:
            C=np.array([0,.012,-.052])
            for k in range(4,23,4): o=P[k]-np.array([P[k][0],C[1],C[2]]); o/=np.linalg.norm(o)+1e-9; m+=tube('horn',[P[k]+o*rr[k]*.6,P[k]+o*(rr[k]+.009),P[k]+o*(rr[k]+.024)+np.array([0,.004,-.006])],[rr[k]*.34,rr[k]*.22,.0006],4,cap=False)
    if runes:
        def lay(mat,c,w,h,dr,up,nx=5,ny=5,uv=(0,0,1,1),off=.0014):
            dr=np.asarray(dr,float);dr/=np.linalg.norm(dr); up=np.asarray(up,float); up=up-dr*(up@dr); up/=np.linalg.norm(up); r=np.cross(up,-dr); q=quad(mat,(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),nx,ny,uv='fit'); v,f,u_=q.parts[mat]; o=np.asarray(c,float)-dr*.10+np.outer(v[:,0]*w,r)+np.outer(v[:,1]*h,up); V=_march(_ram,o,dr)-dr*off; return Mesh().add(mat,V,f,np.stack([uv[0]+u_[:,0]*(uv[2]-uv[0]),uv[1]+u_[:,1]*(uv[3]-uv[1])],1))
        m+=lay('runes_circle',(0,.045,.0),.052,.052,(0,-.85,-.55),(0,.4,-1)); 
        for s in(-1,1): m+=lay('rune_strip',(s*.018,.012,.075),.070,.0115,(-s*.55,-.85,-.1),(0,.2,-1) if 0 else (s*1.,.3,0),6,2,(.12+.3*(s>0),0,.36+.3*(s>0),1))
    return m
@prop('bu_ram_skull',col='hull',mass=1.0,sound='ceramic')
def bu_ram_skull(): m=ram_skull(5,False,700,False).rot(4,0,0); lo,_=m.bounds(); return m.move(0,-lo[1],0)
def wreath_bones(r=.26,seed=0):
    """door-wreath of small bones, ribs and dried flowers; flat back z=0, centre at origin"""
    g=R(seed); m=Mesh(); b=RT.Bag()
    for i in range(3): a=np.linspace(0,2*math.pi,17); b.add(RT.limb('root_bark',np.stack([np.cos(a)*(r+.012*np.sin(a*5+i*2)),np.sin(a)*(r+.012*np.cos(a*4+i*2)),.02+.012*np.sin(a*6+i*2.1)],1),.012,5,i,cap=False))
    for i in range(13): a=i*2*math.pi/13+g.uniform(-.1,.1); L=g.uniform(.11,.18); b.add(KT.bone_long(L,L*.05+.002,i,'bone' if i%3 else 'bone_old').rot(0,0,math.degrees(a)+90+g.uniform(-35,35)).move(r*math.cos(a),r*math.sin(a),.040))
    for i in range(5): a=i*1.256+.6; b.add(lump(['cloth_red_felt','cloth_mustard'][i%2],.024,.018,.024,7,4,i,.35,9).rot(90,0,0).move(r*math.cos(a),r*math.sin(a),.052))
    return b.mesh()
def ossuary_strip(L=2.,seed=0,skulls=True):
    """list of pieces for a band pressed into an earth wall: returns [(mesh facing +z with back at z=0, x offset, y offset)] so a zone can bend it round corners"""
    g=R(seed); o=[]; x=.10; i=0
    while x<L-.08:
        if skulls: o.append((KT.skull_lo(int(g.integers(4)),190,True,bool(g.random()<.5)).rot(0,0,g.normal(0,7)).scale(g.uniform(.86,1.05)),x,g.normal(0,.012)))
        for s in(-1,1): o.append((KT.bone_long(.27,.0125,i*2+s,'bone_old' if (i+s)%3 else 'bone').rot(0,0,s*g.uniform(36,52)),x+.165,0))
        x+=.33+g.uniform(-.01,.02); i+=1
    return o
# ------------------------------------------------------------------ furniture of the burrow
def chest_locked(w=.82,d=.46,h=.36,seed=0,wood='wood_dark'):
    """iron-bound travelling chest, round lid shut, fat padlock"""
    r=R(seed); m=Mesh(); I='iron_rust'; n=3
    for i in range(n): hh=h/n; m+=plank(wood,w,hh-.004,d,r,.008,.003).move(0,.03+i*hh,0)
    k=7; a=np.linspace(0,math.pi,k+1); lh=.17
    for i in range(k): p=[(-math.cos(q)*d/2,math.sin(q)*lh) for q in a[i:i+2]]; (z0,y0),(z1,y1)=p; L=math.hypot(z1-z0,y1-y0); m+=plank(wood,w-.012,.022,L-.002,r,.005,.002).move(0,-.011,0).rot(math.degrees(math.atan2(y1-y0,z1-z0))*-1,0,0).move(0,.03+h+.012+(y0+y1)/2,(z0+z1)/2)
    for s in(-1,1): pl=[(-math.cos(q)*(d/2-.012),math.sin(q)*(lh-.012)) for q in np.linspace(0,math.pi,10)]; m+=rs(cut(wood,pl,.02,.002),r).rot(0,90,0).move(s*(w/2-.02),.03+h+.012,0)
    for x in(-w*.32,w*.32):
        P=[(x,.028,d/2+.004),(x,.03+h*.5,d/2+.005),(x,.03+h+.004,d/2+.005)]+[(x,.03+h+.014+math.sin(q)*(lh+.014),math.cos(q)*(d/2+.008)) for q in np.linspace(.12,math.pi-.1,9)]; m+=sweep(I,P,rrect(.055,.007,.002),1,(1,0,0))
        for y in(.09,.21,.33): m+=nail('iron_cast',.010,.007).rot(90,0,0).move(x,y,d/2+.008)
    for y in(.032,h-.016): m+=box(I,w+.012,.034,d+.012,.004).move(0,y,0)
    for sx in(-1,1):
        for sz in(-1,1): m+=box(I,.05,.05,.05,.010).move(sx*(w/2-.012),0,sz*(d/2-.012))
        m+=ring(I,.045,.007,10,5,arc=200,start=-190,axis='x').move(sx*(w/2+.014),.26,0)+box(I,.012,.035,.13,.003).move(sx*(w/2+.006),.255,0)
    m+=cut('iron_cast',[(-.055,-.06),(.055,-.06),(.060,.05),(.03,.075),(-.03,.075),(-.060,.05)],.010,.003).move(0,.33,d/2+.006); m+=box('brass',.070,.062,.030,.010).move(0,.235,d/2+.018)+tube('steel',spline([(-.022,.295,d/2+.032),(-.022,.325,d/2+.032),(0,.342,d/2+.032),(.022,.325,d/2+.032),(.022,.295,d/2+.032)],8),.006,6)+lathe('coal',[(.008,0),(0,.001)],8).rot(90,0,0).move(0,.268,d/2+.0482)+box('coal',.005,.016,.002).move(0,.248,d/2+.0475)
    return m
def clock_long(h=1.72,seed=0):
    """long-case clock that the roots have half swallowed. it has stopped"""
    r=R(seed); W='wood_fancy'; D='wood_dark'; m=Mesh(); w,d=.36,.22; y1=.36; y2=h-.46
    m+=plank(W,w+.05,.05,d+.03,r,.012,.0)+plank(W,w,y1-.05,d,r,.008,.001).move(0,.05,0)+moulding(W,w-.10,y1-.16,[(-.002,0),(.004,.010),(.016,.012),(.022,0)]).move(0,.05+(y1-.05)/2,d/2)+plank(W,w+.03,.03,d+.02,r,.010,0).move(0,y1,0)
    tw=.26; 
    for s in(-1,1): m+=plank(W,.045,y2-y1-.03,d-.05,r,.006,.001).move(s*(tw/2-.018),y1+.03,0)
    m+=plank(D,tw-.05,y2-y1-.03,.012,r,.001,0).move(0,y1+.03,-d/2+.04)+plank(W,tw,.05,d-.05,r,.005,0).move(0,y1+.03,0)+plank(W,tw,.05,d-.05,r,.005,0).move(0,y2-.05,0)
    m+=quad('glass_clear',(-tw/2+.03,y1+.07,d/2-.035),(tw/2-.03,y1+.07,d/2-.035),(tw/2-.03,y2-.045,d/2-.035),(-tw/2+.03,y2-.045,d/2-.035)); m+=tube('brass',[(0,y2-.02,.02),(.030,y1+.20,.02)],.004,5)+lathe('brass',[(0,-.008),(.040,-.006),(.050,0),(.040,.006),(0,.009)],14).rot(90,0,4).move(.033,y1+.17,.022)
    for s,q in((-1,.30),(1,.47)): m+=lathe('brass',[(0,0),(.016,.002),(.018,.01),(.018,.09),(.012,.10),(0,.10)],9).move(s*.055,y1+q,-.02)+tube('iron_chain',[(s*.055,y1+q+.1,-.02),(s*.055,y2,-.02)],.0025,3,cap=False)
    m+=plank(W,w+.03,.03,d+.02,r,.010,0).move(0,y2,0)+plank(W,w,.36,d,r,.008,0).move(0,y2+.03,0); yc=y2+.21; z=d/2
    for s in(-1,1): m+=turned(W,[(.016,0),(.020,.01),(.012,.03),(.017,.12),(.012,.27),(.020,.29),(.018,.31)],8).move(s*(w/2-.014),y2+.035,z+.012)
    m+=lathe('brass',[(.150,0),(.158,.006),(.152,.016),(.138,.014),(.136,.004)],22).rot(90,0,0).move(0,yc,z)+lathe('ceramic_white',[(.138,.004),(.05,.006),(0,.0065)],20).rot(90,0,0).move(0,yc,z)
    for i in range(12): a=i*math.pi/6; L=.026 if i%3 else .040; m+=box('coal',.0055 if i%3 else .009,L,.002).move(0,.090+(.026-L)*.5,0).rot(0,0,-math.degrees(a)).move(0,yc,z+.006)
    for a,L,q in((222,.058,.010),(-58,.092,.007)): m+=cut('coal',[(-q*.5,-.018),(q*.5,-.018),(q,L*.6),(0,L),(-q,L*.6)],.002,0).rot(0,0,-a).move(0,yc,z+.012)
    m+=lathe('brass',[(.007,0),(.004,.008),(0,.009)],8).rot(90,0,0).move(0,yc,z+.012); cr=[(w*.55,0),(w*.55,.03),(w*.42,.035),(w*.30,.09),(w*.16,.13),(.05,.09),(.03,.09),(.025,.12),(0,.135)]; m+=plank(W,w+.05,.028,d+.03,r,.010,0).move(0,y2+.39,0)+rs(cut(W,mirrorpts(cr),.024,.006),r).move(0,y2+.415,d/2-.02)
    b=RT.Bag(); H=y2+.45
    for i,(s,a0) in enumerate(((-1,0),(1,2.),(-1,3.6))): q=np.linspace(0,1,14); x=s*(w/2+.02)*(1-.25*(q>.3)*(q<.68)); b.add(RT.limb('root_bark',np.stack([x+.05*np.sin(q*7+a0),q*H*(.85+.1*i)-.05,-.02+.13*np.cos(q*5+a0)*(i!=1)+.02],1),np.linspace(.040,.010,14)*(1-.15*i),6,i+seed,cap=False))
    for i in range(6): s=(-1)**i; a=r.uniform(.1,.3); b.add(RT.limb('root_bark',spline([(s*w*.45,.10,.02),(s*(w*.5+a*.5),.03,.10+a*.3),(s*(w*.5+a),-.03,.16+a*.6)],6),[.034,.03,.024,.018,.012,.005],5,i,cap=False))
    return m+b.mesh()
def bunting(a,b,n=9,sag=.22,seed=0,mats=('cloth_polka','cloth_red_felt','cloth_mustard','cloth_green','cloth_patch','cloth_linen'),kind='flags'):
    """string of flags (or little bones and teeth) between two world points"""
    g=R(seed); a=np.asarray(a,float);b=np.asarray(b,float); t=np.linspace(0,1,n*2+1); P=a+(b-a)*t[:,None]; P[:,1]-=sag*4*t*(1-t); bag=RT.Bag().add(tube('rope',P,.0032,4,cap=False)); d=(b-a)*[1,0,1]; d/=np.linalg.norm(d); nn=np.array([-d[2],0,d[0]])
    for i in range(n):
        c=P[2*i+1]
        if kind=='flags':
            w,h=.11,.15*g.uniform(.9,1.1); tw=g.normal(0,.03); V=np.stack([np.stack([c-d*w/2,c,c+d*w/2]),np.stack([c-d*w*.27-[0,h*.5,0]+nn*tw,c-[0,h*.5,0]+nn*(tw+.012),c+d*w*.27-[0,h*.5,0]+nn*tw]),np.stack([c-d*.004-[0,h,0]+nn*tw*2,c-[0,h,0]+nn*tw*2,c+d*.004-[0,h,0]+nn*tw*2])]); m=sheet(mats[int(g.integers(len(mats)))],V,.004,rim=False); bag.add(m)
        else:
            L=g.uniform(.07,.14); bag.add(tube('rope',[c,c-[0,.03,0]],.002,3,cap=False),KT.bone_long(L,.0055,i,'bone' if i%2 else 'bone_old').rot(0,0,90+g.normal(0,10)).rot(0,g.uniform(0,180),0).move(*(c-[0,.03+L/2,0])))
    return bag.mesh()
def ladder(h=1.8,w=.36,seed=0,mat='bark_pale'):
    """stick ladder; stands along y, lean it with rx"""
    g=R(seed); m=Mesh()
    for s in(-1,1): m+=RT.limb(mat,[(s*w/2+g.normal(0,.008),h*q,g.normal(0,.008)) for q in np.linspace(0,1,7)],np.linspace(.024,.018,7),7,seed+s,knot=.15)
    for y in np.arange(.22,h-.1,.27): m+=RT.limb(mat,[(-w/2-.03,y,.012),(0,y-.006,.018),(w/2+.03,y+g.normal(0,.01),.012)],[.013,.015,.013],6,int(y*50),knot=.1)+ring('rope',.024,.004,8,4,axis='z').move(-w/2,y,.004)+ring('rope',.024,.004,8,4,axis='z').move(w/2,y,.004)
    return m
def knife_board(w=.62,n=8,seed=0):
    """rather more knives than a tea kitchen needs. back z=0, blades down, y=0 = bottom of the board"""
    r=R(seed); m=plank('wood_dark',w,.10,.022,r,.004,.001).move(0,.0,.011)
    for i in range(n):
        x=-w/2+.05+(w-.10)*i/(n-1); k=[K.knife_kitchen,K.cleaver,K.knife_kitchen,K.knife_kitchen][i%4](); lo,hi=k.bounds(); s=[1.,.85,.8,1.25][i%4]; k=k.move(0,-(lo[1]+hi[1])/2,0).rot(0,0,90).rot(-90 if hi[2]>-lo[2]-.02 else 90,0,0); lo,hi=k.bounds(); m+=k.scale(s).rot(0,0,r.normal(0,2)).move(x,.115-hi[1]*s+.035,.030)
        m+=limb('iron_cast',[(x-.012,.085,.022),(x-.012,.085,.045),(x-.012,.092,.050)],.003,4,cap=False)+limb('iron_cast',[(x+.012,.085,.022),(x+.012,.085,.045),(x+.012,.092,.050)],.003,4,cap=False)
    return m
def rope_coil(r=.16,n=5,seed=0,mat='rope'):
    g=R(seed); t=np.linspace(0,n*2*math.pi,n*14); q=r*(1+.08*np.sin(t*.37+seed)); P=np.stack([q*np.cos(t),.012+.019*(t/(2*math.pi))%.075+0*t+.006*np.sin(t*2.3),q*np.sin(t)*.92],1); return tube(mat,np.vstack([P,[[r*1.3,.012,.10],[r*1.9,.010,.22],[r*2.0,.010,.36]]]),.011,6,uv_rep=1)
@prop('bu_rope',col='cyl',mass=1.2,sound='cloth')
def bu_rope(): return rope_coil(.13,4,1)
@prop('bu_yarn_ginger',col='ball',mass=.15,sound='cloth')
def bu_yarn_ginger(): return yarn('hair_ginger',.055)
@prop('bu_yarn_red',col='ball',mass=.15,sound='cloth')
def bu_yarn_red(): return yarn('cloth_red_felt',.045)
@prop('bu_yarn_wool',col='ball',mass=.15,sound='cloth')
def bu_yarn_wool(): return yarn('fur_wool',.05)
def yarn(mat,r,seed=0):
    m=sphere(mat,r*.94,9,6); g=R(seed+3)
    for i in range(5): m+=KT.torus(mat,r*.96,r*.085,11,3,'y').rot(g.uniform(0,180),g.uniform(0,180),0).move(0,r*.94,0)
    return m
def knitting_basket(seed=0):
    """wicker basket with a half-finished scarf knitted out of ginger HAIR"""
    m=K._weave(.17,.13,.12); a=np.linspace(0,2*math.pi,19); m+=tube('wicker',np.stack([.19*np.cos(a),.122+.004*np.sin(a*9),.146*np.sin(a)],1),.009,5,cap=False); m+=yarn('hair_ginger',.058).move(-.06,.06,.02)+yarn('hair_ginger',.050,1).move(.05,.055,-.03)+yarn('fur_wool',.05,2).move(.05,.05,.06)
    P=[];
    for t in np.linspace(0,1,12): y=np.interp(t,[0,.25,.4,1],[.10,.165,.135,.004]); zz=np.interp(t,[0,.25,.4,1],[.0,.10,.165,.30]); P.append(np.stack([np.linspace(-.065,.065,6)+.03*math.sin(t*3),y+.006*np.sin(np.linspace(0,9,6)+t*9),np.full(6,zz)],1))
    m+=sheet('hair_ginger',np.stack(P)[::-1],.008)
    for s in(-1,1): m+=tube('bone',[(s*.10-.02,.10,-.03),(-s*.06,.27,.03)],[.004,.0035],5)+sphere('enamel_red',.008,6,4).move(-s*.06,.265,.03)
    return m
@prop('bu_toy_sheep',col='box',mass=.4,sound='wood')
def bu_toy_sheep():
    """pull-along sheep, one button eye missing"""
    m=box('wood_plank',.15,.014,.075,.004).move(0,.030,0)
    for x in(-.05,.05): m+=tube('iron_cast',[(x,.024,-.05),(x,.024,.05)],.003,4)+join([lathe('enamel_red',[(0,0),(.022,0),(.024,.003),(.024,.011),(.020,.014),(0,.014)],12).rot(s*90,0,0).move(x,.024,s*.042) for s in(-1,1)])
    m+=lump('fur_wool',.062,.046,.040,11,8,3,.16,9).move(-.005,.075,0).map(lambda v:v)
    for x in(-.035,.030):
        for z in(-.018,.018): m+=tube('wood_dark',[(x,.044,z),(x,.09,z)],.006,5)
    m+=lump('wood_dark',.026,.022,.019,9,6,1,.04).move(.072,.110,0)+join([lump('wood_dark',.005,.004,.013,5,3).move(.058,.133,s*.024) for s in(-1,1)])+lathe('ceramic_white',[(.005,0),(0,.0025)],7).rot(90,0,0).move(.080,.137,.0165)+lump('fur_wool',.018,.012,.016,7,5,2,.2,9).move(.058,.146,0)
    return m+tube('rope',spline([(.075,.036,0),(.12,.010,.02),(.17,.004,-.02),(.21,.004,.03)],8),.0025,4)
@prop('bu_ball',col='ball',mass=.2,sound='cloth')
def bu_ball(): m=sphere('cloth_patch',.06,12,8); return m
def teeth_jar(): return prop_mesh('jar_teeth')
def doormat(w=.72,d=.44,seed=0): return grid('straw',w,d,9,6,lambda x,z:.018+.006*np.sin(x*70+z*31)*np.cos(z*63)).jitter(.004,16,seed)+box('straw',w-.02,.016,d-.02,.0)
def footstool(cloth='cloth_red_velvet',seed=0):
    r=R(seed); m=lathe(cloth,[(.165,.20),(.185,.215),(.190,.25),(.170,.285),(.10,.30),(.02,.293),(0,.290)],16)+lathe('wood_fancy',[(0,.17),(.150,.17),(.178,.175),(.180,.20),(.165,.204)],16)
    for i in range(4): a=math.radians(45+90*i); c,s=math.cos(a),math.sin(a); m+=limb('wood_fancy',spline([(c*.13,.18,s*.13),(c*.155,.11,s*.155),(c*.140,.05,s*.140),(c*.165,.012,s*.165),(c*.185,.010,s*.185)],6),[.026,.022,.016,.015,.018,.010],7)
    return m+join([nail('brass',.006,.004).rot(90,0,0).move(0,0,.182).rot(0,q,0).move(0,.208,0) for q in range(0,360,20)])
def tray(w=.42,d=.28): return box('wood_fancy',w,.010,d,.003)+join([box('wood_fancy',w,.026,.010,.003).move(0,0,s*(d/2-.005))+box('wood_fancy',.010,.034,d,.003).move(s*(w/2-.005),0,0) for s in(-1,1)])
@prop('bu_stool',col='cyl',mass=3.0,sound='wood')
def bu_stool(): from props import furniture as F; return F.stool('3-leg',7,.46)
@prop('bu_chair',col='box',mass=5.0,sound='wood')
def bu_chair(): from props import furniture as F; return F.chair_plain(5,1.0)
@prop('bu_cushion',col='box',mass=.4,sound='cloth')
def bu_cushion(): m=cushion('cloth_patch',.40,.13,.38,3); lo,_=m.bounds(); return m.move(0,-lo[1],0)
def table_runner(L=1.35,w=.42,over=.22,mat='cloth_linen',seed=0,trim='cloth_red_felt'):
    """cloth strip along x lying on a table top (y=0), ends hang over the edges"""
    g=R(seed); h=L/2+.008; s=np.array([-h-.001,-h-.001,-h-.001,-h,-h+.02,-h*.5,0,h*.5,h-.02,h,h+.001,h+.001,h+.001]); y=np.array([-over,-over*.6,-over*.25,-.012,.004,.005,.005,.005,.004,-.012,-over*.25,-over*.6,-over]); q=np.linspace(-1,1,7); V=[]
    for i,(a,b) in enumerate(zip(s,y)): hang=max(0,-b/over); V.append(np.stack([a+np.sign(a)*(hang>0)*(.006+.014*np.sin(q*5+a*3)*hang),b+.0015*np.sin(q*9+i)*(b>0)-.012*np.cos(q*3)*hang,q*w/2*(1-.05*hang)],1))
    V=np.stack(V); m=sheet(mat,V.transpose(1,0,2)[::-1],.004,back=True); return m
def picture_group(): pass
def horn_basket(seed=0):
    g=R(seed); m=K._weave(.16,.13,.14); a=np.linspace(0,2*math.pi,19); m+=tube('wicker',np.stack([.18*np.cos(a),.142+.004*np.sin(a*9),.146*np.sin(a)],1),.009,5,cap=False)
    for i in range(7): b=g.uniform(0,6.28); c,s=math.cos(b),math.sin(b); L=g.uniform(.8,1.25); m+=tube('horn',spline([(-c*.05,.04,-s*.05),(c*.05,.16*L,s*.05),(c*.13,.25*L,s*.13),(c*.15*L,.33*L,s*.10)],8),[.026,.026,.024,.021,.017,.012,.007,.002],8)
    return m
def meat_hook(L=.35,seed=0): return KT.chain('iron_chain',[(0,.02,0),(0,-L,0)],.07,.045,.006,seed)+tube('steel',spline([(0,-L+.01,0),(0,-L-.07,.004),(.0,-L-.16,.02),(0,-L-.20,.055),(0,-L-.17,.09),(0,-L-.13,.095)],10),[.006,.007,.007,.007,.0065,.006,.0055,.005,.003,.0006],6)
def cloth_over(w=.36,h=.42,mat='cloth_polka',seed=0,d=.05):
    """tea towel hung over a rail: rail at the origin along x"""
    g=R(seed); q=np.linspace(0,1,7); P=[]
    for y,zz in ((-h*.55,-.016),(-h*.2,-.016),(0,-.014),(.013,0),(0,.014),(-h*.3,.018),(-h*.65,.022),(-h,.026)): P.append(np.stack([(q-.5)*w*(1+.06*(y<-.1)),y+.008*np.sin(q*7+seed),zz+.012*np.sin(q*8+seed)*min(1,-y*4 if y<0 else 0)*(1 if zz>0 else -.4)],1))
    return sheet(mat,np.stack(P),.004)
