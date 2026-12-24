"""Kitchen: static pieces (functions) + movable crockery, jars, bottles (@prop). base y=0, front +z"""
from functools import lru_cache
from holelib import *
from props._home import *

def pot(mat,prof,th=.004,seg=12,inner=None,squash=1.,wob=0.,seed=0):
    """hollow vessel from an outside profile (bottom centre -> rim); inside is made automatically, own material allowed"""
    P=[(float(a),float(b)) for a,b in prof]; ins=[(max(0,a-th),max(b,P[0][1]+th)) for a,b in reversed(P)]
    k=[ins[0]]
    for q in ins[1:]:
        if abs(q[0]-k[-1][0])+abs(q[1]-k[-1][1])>.0015: k.append(q)
    if k[-1][0]>0: k.append((0,k[-1][1]))
    if inner: m=lathe(mat,P,seg)+lathe(inner,[P[-1],*k],seg)
    else: m=lathe(mat,[*P,*k],seg)
    if wob: a=R(seed).uniform(0,6.28,3); m=m.map(lambda v:v*np.stack([1+wob*np.sin(np.arctan2(v[:,0],v[:,2])*2+a[0]),1+0*v[:,0],1+wob*np.sin(np.arctan2(v[:,0],v[:,2])*2+a[1])],1))
    return m if squash==1 else m.scale(1,1,squash)
def handle(mat,pts,r,seg=6,n=6,flat=1.): return tube(mat,spline(pts,n),r,seg,cap=False,flat=flat)

# ------------------------------------------------------------------ crockery
@prop('mug',col='cyl',mass=.35,sound='ceramic',brk='ceramic_white')
def mug(): return pot('clay_pot',[(0,.002),(.030,.0),(.037,.006),(.041,.030),(.039,.062),(.041,.090),(.040,.093)],.005,16,wob=.012)+lathe('ceramic_white',[(.0402,.050),(.0412,.060),(.0415,.075),(.0422,.090),(.0405,.0945),(.036,.093),(.0345,.080)],16).map(lambda v:v+np.stack([v[:,0]*0,(v[:,1]<.056)*.006*np.sin(np.arctan2(v[:,0],v[:,2])*3+1)+(v[:,1]<.056)*.003*np.sin(np.arctan2(v[:,0],v[:,2])*7),v[:,0]*0],1))+disc('soil_black',.0352,.070,16)+handle('clay_pot',[(.038,.078,0),(.066,.080,0),(.074,.052,0),(.060,.026,0),(.039,.022,0)],[.0055,.0068,.007,.0065,.006,.006,.006,.0065],7,8)
@prop('teacup',col='cyl',mass=.15,sound='ceramic',brk='ceramic_white')
def teacup(): return pot('ceramic_white',[(0,.004),(.019,.004),(.021,0),(.022,.006),(.036,.022),(.043,.042),(.047,.058)],.0028,18)+lathe('ceramic_blue',[(.0436,.042),(.0470,.0545)],18)+handle('ceramic_white',[(.043,.048,0),(.064,.056,0),(.068,.038,0),(.052,.024,0),(.039,.026,0)],.0032,6,8)+disc('fruit_black',.0400,.042,18)
@prop('saucer',col='cyl',mass=.15,sound='ceramic',brk='ceramic_white')
def saucer(): return lathe('ceramic_white',[(0,.003),(.030,.003),(.031,0),(.036,.002),(.062,.013),(.073,.017),(.072,.0195),(.060,.016),(.026,.007),(0,.007)],20)+lathe('ceramic_blue',[(.0728,.0186),(.0715,.0200),(.0665,.0190)],20)
@prop('plate',col='cyl',mass=.4,sound='ceramic',brk='ceramic_white')
def plate(): return lathe('ceramic_white',[(0,.004),(.062,.004),(.064,0),(.070,.002),(.092,.013),(.123,.020),(.124,.023),(.092,.0185),(.078,.0105),(0,.0095)],22)+lathe('ceramic_blue',[(.1242,.0222),(.1225,.0246),(.1060,.0222)],22)
def _smear(seed=0):
    r=R(seed); m=lump('jerky',.040,.004,.030,14,4,seed,.30,4.).move(.015,.009,-.01)
    for i in range(5): a,d=r.uniform(0,6.28),r.uniform(.03,.075); m+=lump('bread',.006*r.uniform(.5,1.4),.003,.005,4,3,i,.4).move(d*math.cos(a),.0098,d*math.sin(a))
    return m
@prop('plate_dirty',col='cyl',mass=.45,sound='ceramic',brk='ceramic_white')
def plate_dirty():
    c=sweep('bread',spline([(-.045,.018,.045),(-.01,.020,.060),(.035,.017,.050)],5),rrect(.024,.016,.005),[.7,1,1.05,1,.5],(0,1,0)); b=tube('bone',spline([(-.055,.0135,-.030),(-.01,.0145,-.045),(.04,.0135,-.040)],5),[.004,.0022,.002,.0022,.0045],5)
    return plate()+_smear(3)+c+b
@prop('bowl',col='cyl',mass=.4,sound='ceramic',brk='ceramic_blue')
def bowl(): return pot('ceramic_blue',[(0,.005),(.032,.005),(.034,0),(.038,.004),(.060,.022),(.075,.048),(.081,.070)],.0045,18,'ceramic_white')
@prop('bowl_wood',col='cyl',mass=.3,sound='wood')
def bowl_wood(): return grain(pot('wood_dark',[(0,.004),(.040,0),(.052,.006),(.078,.030),(.090,.056),(.089,.063)],.008,18,wob=.02,seed=2))
@prop('spoon',col='box',mass=.05,sound='metal')
def spoon():
    P=np.array([(0,.010,.085),(0,.007,.05),(0,.005,.0),(0,.009,-.035),(0,.005,-.045),(0,.0025,-.056),(0,.0018,-.068),(0,.0032,-.080),(0,.0065,-.089),(0,.0085,-.0925)]); return sweep('tin',P,rrect(.010,.0025,.0005),[(1.1,1),(.8,1),(.5,1.3),(.55,1.3),(1.2,1),(2.2,.8),(2.65,.7),(2.35,.7),(1.5,.7),(.5,.6)],(0,1,0))
@prop('fork',col='box',mass=.05,sound='metal')
def fork():
    m=sweep('tin',np.array([(0,.009,.09),(0,.006,.05),(0,.005,0),(0,.010,-.03),(0,.008,-.045)]),rrect(.010,.0025,.0008),[(1.1,1),(.8,1),(.5,1.3),(.6,1.2),(2.2,.8)],(0,1,0))
    for x in(-.0085,-.0028,.0028,.0085): m+=sweep('tin',[(x,.008,-.044),(x,.005,-.066),(x*1.02,.010,-.092)],rrect(.0032,.0022,.0006),[1,1,.35],(0,1,0))
    return m
def _grip(mat,l,r,z0): return grain(sweep(mat,[(0,0,z0),(0,.001,z0+l*.2),(0,0,z0+l*.55),(0,-.001,z0+l*.85),(0,-.004,z0+l)],ngon(r,8,.72),[.85,1.05,.95,1.12,.8],(1,0,0)))
@prop('knife_kitchen',col='box',mass=.15,sound='metal')
def knife_kitchen():
    b=cut('steel',[(0,.006),(-.012,-.018),(-.150,-.017),(-.178,.002),(-.185,.008),(-.10,.0105)],.0022,.0009).rot(0,-90,0).rot(0,0,86); lo,_=b.bounds()
    m=b+sweep('wood_dark',[(0,0,.0),(0,0,.04),(0,0,.08),(0,0,.112)],rrect(.024,.016,.005),[.85,1.0,.92,1.12],(1,0,0)).rot(0,0,0); m+=join([nail('brass',.0032,.0015).move(0,.0115,z) for z in(.022,.058,.092)]); lo,_=m.bounds(); return m.move(0,-lo[1],0).move(0,0,.03)
@prop('cleaver',col='box',mass=.7,sound='metal')
def cleaver():
    a=np.linspace(0,2*math.pi,8,endpoint=False); hole=[(-.145+.007*math.cos(t),.020+.007*math.sin(t)) for t in a]; b=cut('steel',[(0,.030),(0,-.010),(-.012,-.058),(-.160,-.052),(-.168,.030),(-.10,.033)],.004,.0014,[hole]); b+=cut('iron_rust',[(-.004,.0305),(-.004,.014),(-.09,.018),(-.166,.013),(-.1675,.030),(-.10,.0328)],.0046,.0005,[hole])
    m=b.rot(0,-90,0).rot(0,0,88)+sweep('wood_dark',[(-.02,.0,.0),(-.02,0,.05),(-.021,0,.10),(-.024,0,.135)],rrect(.030,.022,.007),[.85,1.02,.95,1.15],(1,0,0)); m+=join([nail('iron_rust',.004,.0018).move(-.02,.0148,z) for z in(.03,.08)]); lo,hi=m.bounds(); return m.move(-(lo[0]+hi[0])/2,-lo[1],.02)
@prop('ladle',col='box',mass=.25,sound='metal')
def ladle(): return pot('tin',[(0,0),(.020,.002),(.036,.014),(.043,.034)],.002,12).move(0,0,.13)+sweep('tin',spline([(0,.030,.092),(0,.060,.070),(0,.052,-.04),(0,.036,-.13),(0,.030,-.165),(0,.018,-.172),(0,.012,-.158)],10),rrect(.011,.0035,.001),[1.3,1,.9,.9,.9,.95,1.1,1.2,1.0,.8],(0,1,0))
@prop('rolling_pin',col='box',mass=.6,sound='wood')
def rolling_pin(): return turned('wood_plank',[(0,-.215),(.008,-.213),(.014,-.205),(.013,-.180),(.010,-.150),(.010,-.142),(.026,-.138),(.030,-.130),(.030,.130),(.026,.138),(.010,.142),(.010,.150),(.013,.180),(.014,.205),(.008,.213),(0,.215)],14).rot(0,0,90).move(0,.030,0)
@prop('frying_pan',col='hull',mass=1.2,sound='metal')
def frying_pan(): return pot('iron_cast',[(0,0),(.095,0),(.102,.004),(.122,.036),(.125,.038)],.005,18)+sweep('iron_cast',spline([(.118,.030,0),(.16,.040,0),(.26,.052,0),(.315,.050,0)],6),rrect(.026,.008,.0025),[1.2,.9,.7,.8,1.0,.9],(0,1,0))+ring('iron_cast',.010,.004,8,4,axis='y').move(.324,.050,0)
@prop('pot_small',col='hull',mass=1.0,sound='metal')
def pot_small(): return pot('copper',[(0,0),(.066,0),(.073,.006),(.075,.075),(.079,.080)],.003,16,'tin')+sweep('iron_cast',spline([(.070,.062,0),(.11,.070,0),(.20,.082,0),(.245,.080,0)],6),rrect(.020,.007,.002),[1.4,.9,.75,.8,1.0,.9],(0,1,0))+join([nail('copper',.005,.004).rot(0,0,-90).move(.0752,.062+q,z) for q,z in((.008,.008),(-.006,0),(.008,-.008))])
@prop('pot_big',col='cyl',mass=3.0,sound='metal')
def pot_big():
    m=pot('iron_cast',[(0,.012),(.09,.010),(.135,.030),(.158,.080),(.155,.140),(.138,.185),(.140,.200),(.152,.208)],.007,18)
    for i in range(3): m+=tube('iron_cast',np.array([(.095,.030,0),(.112,.012,0),(.122,-.016,0)]),[.014,.012,.009],6).rot(0,120*i+30,0)
    for s in(-1,1): m+=ring('iron_cast',.020,.0055,8,5,axis='x').move(s*.150,.170,0)
    return (m+handle('iron_cast',[(-.150,.186,0),(-.145,.27,.02),(-.06,.335,.03),(.06,.335,.03),(.145,.27,.02),(.150,.186,0)],.005,5,10)).move(0,.016,0)
@prop('colander',col='cyl',mass=.5,sound='metal')
def colander():
    m=pot('enamel_red',[(0,.012),(.050,.012),(.085,.035),(.112,.075),(.118,.095),(.124,.097)],.0025,16,'tin')+lathe('enamel_red',[(.055,0),(.056,.0),(.050,.016)],12)
    for k,(rad,y,n) in enumerate(((.0965,.050,10),(.1085,.068,12))):
        for i in range(n): a=2*math.pi*(i+.5*k)/n; m+=lathe('coal',[(.0042,0),(0,.0008)],5).rot(63+k*4,0,0).move(0,y,rad+.0006).rot(0,math.degrees(a),0)
    for s in(-1,1): m+=handle('enamel_red',[(s*.118,.090,-.028),(s*.150,.098,-.020),(s*.150,.098,.020),(s*.118,.090,.028)],.0045,5,6)
    return m
@prop('teapot',col='cyl',mass=.8,sound='ceramic',brk='ceramic_blue')
def teapot():
    B='ceramic_blue'; m=lathe(B,[(0,.004),(.040,0),(.046,.004),(.074,.032),(.083,.062),(.076,.092),(.050,.112),(.042,.116),(.040,.114)],16)+lathe('ceramic_white',[(.0785,.040),(.0838,.055),(.0838,.068),(.0790,.083)],16)+lathe(B,[(.046,.113),(.046,.118),(.034,.128),(.012,.134),(.007,.138),(.012,.146),(.010,.154),(0,.157)],14)
    m+=tube(B,spline([(.068,.045,0),(.105,.055,0),(.118,.088,0),(.140,.116,0)],7),[.019,.017,.014,.0115,.010,.009,.0095],10)+handle(B,[(-.068,.092,0),(-.105,.112,0),(-.128,.082,0),(-.112,.045,0),(-.074,.038,0)],[.006,.0075,.0085,.0088,.0085,.008,.0075,.0072,.007,.0065],7,10); return m+disc('coal',.0068,0,8).rot(0,0,-40).move(.1408,.1168,0)
@prop('kettle',col='cyl',mass=1.4,sound='metal')
def kettle():
    C='copper'; m=lathe(C,[(0,0),(.086,0),(.098,.010),(.102,.030),(.094,.070),(.072,.102),(.046,.114),(.042,.114)],18)+lathe('iron_cast',[(.087,-.001),(.0995,.009),(.1005,.016)],18)+lathe(C,[(.048,.113),(.047,.119),(.030,.128),(.010,.132)],14)+lathe('wood_dark',[(.008,.131),(.007,.137),(.014,.146),(.012,.156),(0,.160)],8)
    m+=tube(C,spline([(.082,.040,0),(.125,.055,0),(.142,.095,0),(.170,.122,0)],7),[.023,.020,.016,.013,.011,.0098,.0105],8); m+=sweep('iron_cast',spline([(-.080,.092,0),(-.098,.170,0),(-.05,.222,0),(.05,.222,0),(.098,.170,0),(.080,.092,0)],11),rrect(.012,.005,.001),1,(0,0,1)); m+=turned('wood_dark',[(.007,-.045),(.011,-.040),(.0125,0),(.011,.040),(.007,.045)],8).rot(0,0,90).move(0,.2245,0); return m
@prop('butter_dish',col='box',mass=.5,sound='ceramic',brk='ceramic_white')
def butter_dish():
    m=sweep('ceramic_white',[(0,0,0),(0,.006,0),(0,.016,0),(0,.0165,0),(0,.010,0)],rrect(.20,.13,.03),[.72,.80,1.0,.97,.86],(0,0,1)); b=box('cheese',.095,.042,.058,.004).map(lambda v:v+np.stack([v[:,1]*.10,-.012*np.clip(v[:,0]/.05,0,1)**2*(v[:,1]>.02),v[:,0]*0],1)); return m+b.move(-.012,.012,0)+box('cheese',.010,.034,.050,.003).rot(0,14,62).move(.066,.013,.004)
@prop('egg_cup',col='cyl',mass=.15,sound='ceramic',brk='eggshell')
def egg_cup(): return pot('ceramic_blue',[(0,.002),(.020,0),(.022,.004),(.010,.014),(.009,.022),(.020,.034),(.025,.050)],.003,14)+lathe('eggshell',[(.0,.022),(.014,.026),(.0205,.040),(.021,.050),(.0190,.062),(.0130,.074),(.006,.080),(0,.0815)],14)
@prop('salt_cellar',col='cyl',mass=.3,sound='wood')
def salt_cellar(): return grain(pot('wood_dark',[(0,.0),(.028,0),(.031,.006),(.022,.016),(.023,.022),(.034,.036),(.036,.052)],.005,12))+lump('sand_white',.029,.008,.028,8,4,2,.12).move(0,.036,0)+tube('bone',[(.0,.048,0),(.022,.064,.004),(.044,.080,.008)],[.005,.0022,.0026],5)

# ------------------------------------------------------------------ food
@prop('crumpet',col='cyl',mass=.08,sound='cloth')
def crumpet(): m=lathe('bread',[(0,0),(.036,0),(.0420,.004),(.0440,.010),(.0430,.016),(.0395,.0205)],18)+lathe('crumpet',[(.0395,.0205),(.034,.0226),(.018,.0215),(0,.0220)],18); v,f,u=m.parts['crumpet']; m.parts['crumpet']=(v,f,np.stack([v[:,0],v[:,2]],1)/.12+.5); return m.jitter(.0018,34,3)
def _loaf(w,h,d,seed,mat='bread',cuts=3,tris=460):
    """hand-shaped loaf on a skewed grid, so the baker's slashes run along the mesh lines: burst lip on one side, soft valley on the other"""
    X=[-1,-.96,-.86]; D=[0,0,0]; c=np.linspace(-.80,.80,cuts+1)
    for a,b in zip(c,c[1:]): X+=[a+.05,a+(b-a)*.35,b-.12,b-.055]; D+=[-.13,.05,.07,-.06]
    X+=[.86,.96,1]; D+=[0,0,0]; X=np.array(X); D=np.array(D); n=12 if tris>300 else 9; th=np.linspace(-.12*math.pi,1.12*math.pi,n+1); r=R(seed); ph=r.uniform(0,6.28,3); P=[]
    for x,dd in zip(X,D):
        k=max(1e-4,(1-abs(x)**2.8))**.5; s_=np.sin(th); y=h*(.93*k**.8*np.maximum(s_,-.02)*(1+dd*np.clip(s_*1.5-.45,0,1))); z=-np.cos(th)*d/2*k*(1+.05*np.sin(x*3+ph[0])); y=np.where(s_<0,0,y); z=np.where(s_<-.05,z*.86,z); P.append(np.stack([x*w/2+z*.42*(1-x*x)+.004*np.sin(x*5+ph[1]),y+.004*np.sin(x*4+ph[2])*np.clip(s_,0,1),z],1))
    P=np.array(P); m=sheet(mat,P,back=False,rim=False); m=m if m.parts[mat][0][m.parts[mat][1]].shape[0] and _up(m,mat) else m.flip(); return m
def _up(m,mat):
    V,F,_=m.parts[mat]; T=V[F]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); return (N[:,1]*T[:,:,1].mean(1)).sum()>0
@prop('bread_loaf',col='box',mass=.5,sound='cloth')
def bread_loaf(): return _loaf(.27,.095,.125,1)
@prop('bread_mushroom',col='cyl',mass=.5,sound='cloth')
def bread_mushroom():
    m=lathe('bread',[(0,0),(.070,0),(.088,.010),(.0935,.028),(.086,.046),(.068,.063),(.040,.075),(0,.080)],20).jitter(.007,14,4); r=R(5)
    for i in range(9):   # sliced mushrooms baked into the crust
        a=i*2.4; d=.018+.055*math.sqrt(i/9); y=.079-.5*(d/.09)**2.2*.075; s=mushroom_slice(.024*r.uniform(.8,1.2)); nn=np.array([math.cos(a)*d*13,1,math.sin(a)*d*13]); m+=s.rot(0,r.uniform(0,360),0).map(lambda v,A=_align(nn/np.linalg.norm(nn)),d=d,a=a,y=y:v@A.T+[d*math.cos(a),y-.0005,d*math.sin(a)])
    lo,_=m.bounds(); return m.move(0,-lo[1],0)
def mushroom_slice(s):
    p=[(-.16,-.55),(.16,-.55),(.14,-.05),(.50,-.10),(.46,.22),(.22,.42),(-.22,.42),(-.46,.22),(-.50,-.10),(-.14,-.05)]; return prism('mushroom_stem',[(x*s,-y*s) for x,y in p],.0035)+tube('mushroom_cap',[(x*s,.0025,-y*s) for x,y in p[3:9]],.0022,4,cap=False)
def mushroom(s=.05,seed=0,cap='mushroom_cap',seg=9):
    r=R(seed); k=r.uniform(.8,1.2); t=r.uniform(-.2,.2)*s; m=lathe('mushroom_stem',[(.12*s*1.6,0),(.15*s,.15*s),(.11*s,.40*s),(.12*s,.62*s)],max(5,seg-2))+lathe(cap,[(.10*s,.58*s),(.40*s*k,.50*s),(.52*s*k,.56*s),(.48*s*k,.76*s),(.26*s*k,.95*s),(0,1.0*s)],seg); return m.map(lambda v:v+np.stack([t*(v[:,1]/s)**2,v[:,0]*0,v[:,0]*0],1))
def minifish(l=.09,seed=0,mat='skin_fish'):
    """little preserved fish, nose +x, lying in xy plane"""
    q=np.linspace(0,1,8); P=np.stack([l*(.5-q),.012*l*8*np.sin(q*3+seed)*.3,q*0],1); m=sweep(mat,P,ngon(1,7,.5),l*np.array([.03,.10,.145,.15,.12,.075,.04,.03]),(0,0,1)); e=P[-1]; t=l*.17; m+=prism(mat,[(0,0),(-t,-t*.75),(-t*.7,0),(-t,t*.75)],l*.012).rot(90,0,0).move(e[0]+l*.02,e[1],0); m+=join([sphere('obsidian',l*.018,5,4).move(l*.40,l*.012,s*l*.045) for s in(-1,1)]); return m

# ------------------------------------------------------------------ jars
def jar(contents=None,r=.05,h=.15,lid='cork',liquid=None,label=True,seg=16,seed=0,glass='glass_clear'):
    """glass jar with real wall thickness look: clear outer skin + rim, contents standing inside, stopper. liquid= tinted glass mat for the filled part"""
    f=h*.80; p=[(0,.002),(r*.86,0),(r*.97,.004),(r,.012)]
    if liquid: m=lathe(liquid,[*p,(r,f*.88)],seg)+lathe(liquid,[(r*.94,f*.88),(0,f*.885)],seg)+lathe(glass,[(r,f*.88),(r,f*.95),(r*.90,f*1.05),(r*.72,f*1.12),(r*.72,h*.96)],seg)
    else: m=lathe(glass,[*p,(r,f*.95),(r*.90,f*1.05),(r*.72,f*1.12),(r*.72,h*.96)],seg)
    m+=lathe(glass,[(r*.72,h*.93),(r*.80,h*.95),(r*.80,h*.985),(r*.70,h),(r*.64,h*.985),(r*.64,h*.93)],seg)
    if lid=='cork': m+=lathe('wood_rough',[(r*.62,h*.93),(r*.66,h*1.0),(r*.68,h*1.07),(r*.62,h*1.095),(0,h*1.09)],10).jitter(.0015,60,seed)
    elif lid=='cloth':
        n=16; a=np.linspace(0,2*math.pi,n+1); w=1+.10*np.sin(a*8+seed); V=[(0,h*1.015,0)];U=[(0,0)]; t=tile('cloth_polka')
        for q,y,k in((.82,1.012,0),(.90,.985,0),(.86,.945,.3),(1.12,.875,1)): V+=[(r*q*math.sin(b)*(1+(wv-1)*k),h*y,r*q*math.cos(b)*(1+(wv-1)*k)) for b,wv in zip(a,w)]; U+=[(r*(q+k*.3)*math.sin(b)/t,r*(q+k*.3)*math.cos(b)/t) for b in a]
        F=[[0,1+i,2+i] for i in range(n)]; 
        for j in range(3):
            for i in range(n): k=1+j*(n+1)+i; F+=[[k,k+n+1,k+n+2],[k,k+n+2,k+1]]
        m.add('cloth_polka',V,F,U); m+=ring('rope',r*.87,.0028,12,4,axis='y').move(0,h*.945,0)
    elif lid=='wax': m+=lathe('wax_red',[(r*.86,h*.90),(r*.84,h*.97),(r*.80,h*1.02),(r*.55,h*1.05),(0,h*1.055)],10).jitter(.004,40,seed)
    elif lid=='tin': m+=lathe('tin',[(r*.84,h*.94),(r*.86,h*.945),(r*.86,h*1.02),(r*.80,h*1.045),(0,h*1.05)],14)
    if label: m+=_label(r,f*.28,f*.64,seg,4)
    if contents is not None: m+=contents
    return m
def _fill(mat,r,h,seed=0,dome=.010,seg=10): 
    m=lathe(mat,[(0,.006),(r*.90,.006),(r*.93,.014),(r*.93,h),(r*.55,h+dome*.7),(0,h+dome)],seg); return m.map(lambda v:v+np.stack([v[:,0]*0,(v[:,1]>h*.9)*.006*noise3(v*60+seed),v[:,0]*0],1))
def _in(m,r,h,y0=.008): 
    """press contents into the jar cylinder"""
    def f(v): d=np.hypot(v[:,0],v[:,2]); k=np.minimum(1,r*.92/(d+1e-9)); return np.stack([v[:,0]*k,np.clip(v[:,1],y0,h),v[:,2]*k],1)
    return m.map(f)
J=dict(col='cyl',mass=.6,sound='glass',brk='glass_clear')
@prop('jar_fish',**J)
def jar_fish():
    m=Mesh(); 
    for i,(y,a,t) in enumerate(((.030,20,12),(.052,140,-10),(.074,250,8),(.098,60,-20),(.120,190,75))): m+=minifish(.078,i).rot(90*0,0,t).rot(0,a,0).map(lambda v:v*[1,1,1]).move(0,y,0)
    return jar(_in(m,.052,.14),.052,.175,'cork','glass_amber',seed=1)
@prop('jar_mushroom',**J)
def jar_mushroom():
    r=R(3); m=Mesh()
    for i in range(11): a=i*2.4; d=.026*math.sqrt((i%5)/4); m+=mushroom(.036*r.uniform(.8,1.2),i,seg=6).move(0,-.018,0).rot(r.uniform(-90,90),r.uniform(0,360),r.uniform(-60,60)).move(d*math.cos(a),.024+.0105*i,d*math.sin(a))
    return jar(_in(m,.055,.15),.055,.18,'cloth',seed=2)
@prop('jar_flour',**J)
def jar_flour(): return jar(_fill('sand_white',.06,.105,1,.016),.06,.19,'tin',seed=3)
@prop('jar_raisins',**J)
def jar_raisins():
    r=R(6); m=_fill('fruit_black',.05,.082,2,.004,12).map(lambda v:v*(1+.05*noise3(v*190)[:,None]*[1,0,1])); m+=join([lump('fruit_black',.0085,.006,.007,5,3,i,.3).move(*(np.array([math.cos(a),0,math.sin(a)])*d+[0,.083,0])) for i,(a,d) in enumerate(zip(r.uniform(0,6.28,12),r.uniform(0,.038,12)))]); return jar(m,.05,.15,'cork',seed=4)
@prop('jar_sweets',**J)
def jar_sweets():
    r=R(8); C=['wax_red','cheese','ceramic_blue','wax_white','enamel_red']; m=Mesh(); 
    for i in range(30): a=i*2.399; lay=i//6; d=.034 if i%6 else .004; m+=lump(C[i%5],.0125,.011,.0125,6,3,i,.03).move(d*math.cos(a*1.0+lay),.006+.0185*lay+r.uniform(0,.004),d*math.sin(a+lay))
    return jar(_in(m,.052,.13),.052,.15,'cloth',seed=5)
@prop('jar_herbs',**J)
def jar_herbs():
    r=R(9); m=_fill('moss',.044,.045,3,.012,9)
    for i in range(9): a=r.uniform(0,6.28); P=spline([(.012*math.cos(a),.02,.012*math.sin(a)),(.022*math.cos(a+.4),.07,.022*math.sin(a+.4)),(.030*math.cos(a+.8),.108+r.uniform(-.02,.012),.030*math.sin(a+.8))],4); m+=tube('straw' if i%3 else 'moss',P,[.0016,.0014,.0012,.0008],3,cap=False)+lump('moss',.009,.013,.009,5,4,i,.35).move(*(P[-1]-[0,.012,0]))
    return jar(_in(m,.044,.125),.044,.15,'cork',seed=6)
@prop('jar_teeth',**J)
def jar_teeth():
    r=R(10); m=Mesh()
    for i in range(16):
        s=r.uniform(.8,1.5); t=lathe('bone' if i%3 else 'bone_old',[(.0042*s,.0),(.0050*s,.004*s),(.0042*s,.008*s),(0,.0085*s)],5)+join([tube('bone_old',[(q*.0022*s,.001,0),(q*.0032*s,-.007*s,0),(q*.0026*s,-.013*s,0)],[.0022*s,.0017*s,.0005],3,cap=False) for q in(-1,1)]); a=i*2.4; d=.030*math.sqrt(r.uniform(0,1)); m+=t.rot(r.uniform(0,360),r.uniform(0,360),r.uniform(0,360)).move(d*math.cos(a),.012+.0022*i,d*math.sin(a))
    return jar(_in(m,.040,.08),.040,.115,'cork',seed=7)
def beetle(s=.03,seed=0):
    m=lump('obsidian' if seed%2 else 'leaf_black',.30*s,.16*s,.42*s,7,4,seed,.05).move(0,.05*s,.10*s)+lump('obsidian',.22*s,.12*s,.14*s,6,4,seed,.05).move(0,.06*s,-.36*s)
    for x in(-1,1):
        for i in range(3): z=(-.25+.28*i)*s; m+=tube('obsidian',[(x*.18*s,.16*s,z),(x*.48*s,.30*s,z+(i-1)*.12*s),(x*.62*s,.0,z+(i-1)*.25*s)],[.030*s,.024*s,.010*s],3,cap=False)
        m+=tube('obsidian',[(x*.08*s,.14*s,-.48*s),(x*.24*s,.20*s,-.72*s)],[.020*s,.006*s],3,cap=False)
    return m
@prop('jar_insects',**J)
def jar_insects():
    r=R(12); m=Mesh()
    for i in range(6): a=i*2.4; d=.024*math.sqrt(i/6); m+=beetle(.038*r.uniform(.7,1.15),i).rot(r.uniform(-50,200) if i%3==0 else r.uniform(-30,30),r.uniform(0,360),r.uniform(-30,30)).move(d*math.cos(a),.012+.0105*i,d*math.sin(a))
    return jar(_in(m,.048,.11),.048,.14,'tin',seed=8)
@prop('jar_hair',**J)
def jar_hair():
    r=R(13); m=Mesh()
    for k in range(3):
        t=np.linspace(0,1,17); a=t*(8+k)+k*2.1; d=.030*(.55+.45*np.sin(t*9+k)); m+=tube('hair_ginger',np.stack([d*np.cos(a),.014+.075*t+.012*np.sin(a*1.7+k),d*np.sin(a)],1),.0075*np.clip(np.sin(t*2.9+.15)*1.4,.2,1),5,cap=False)
    return jar(_in(m,.044,.11),.044,.14,'wax',seed=9)
@prop('jar_empty',**J)
def jar_empty(): return jar(None,.050,.15,'none',label=False)
@prop('jar_tinyperson',**J)
def jar_tinyperson():
    """an inch-high figure adrift in cloudy liquid, knees drawn up, head bowed"""
    s=.0266; K='bone'; C='cloth_blue'
    m=tube(C,np.array([(0,.02,.0),(0,.20,-.05),(0,.42,-.07),(0,.60,-.02)])*s,np.array([.13,.125,.14,.10])*s,7)
    m+=lump(K,.105*s,.125*s,.115*s,8,6,1,.03).rot(38,0,0).move(0,.62*s,.03*s)+lump('hair_ginger',.112*s,.10*s,.112*s,8,5,2,.10).rot(20,0,0).move(0,.705*s,-.015*s)+lump(K,.018*s,.022*s,.028*s,4,3).move(0,.66*s,.165*s)
    for x in(-1,1):
        m+=tube('cloth_sack',np.array([(x*.07,.05,.02),(x*.10,.26,.27),(x*.085,.02,.31)])*s,np.array([.075,.062,.045])*s,6)+lump(K,.045*s,.03*s,.08*s,5,3).move(x*.085*s,-.035*s,.35*s)
        m+=tube(C,np.array([(x*.13,.50,-.03),(x*.20,.32,.10),(x*.10,.20,.29)])*s,np.array([.052,.045,.036])*s,5)+tube(K,np.array([(x*.10,.20,.29),(x*.02,.18,.335)])*s,np.array([.030,.024])*s,4)
    return jar(m.rot(-8,24,5).move(.002,.054,.002),.036,.125,'wax','glass_clear',label=False,seed=10)
# ------------------------------------------------------------------ bottles
def bottle(glass,prof,content=None,level=.6,cork=True,label=True,seg=16,seed=0):
    m=lathe(glass,prof,seg); H=prof[-1][1]; rr=prof[-1][0]
    if content:
        inn=[(0,.010)]; ys=[p for p in prof if p[1]<H*level]; inn+=[(p[0]*.88,max(p[1],.010)) for p in ys[1:]]; rl=np.interp(H*level,[p[1] for p in prof],[p[0] for p in prof])*.88; m+=lathe(content,[*inn,(rl,H*level),(0,H*level)],seg-2)
    if cork: m+=lathe('wood_rough',[(rr*.80,H-.012),(rr*.86,H),(rr*.92,H+.012),(rr*.7,H+.015),(0,H+.0145)],8)
    if label: R0=max(p[0] for p in prof); y=[p[1] for p in prof if p[0]>=R0*.98]; y0,y1=min(y),max(y); m+=_label(R0,y0+(y1-y0)*.25,y0+(y1-y0)*.80,seg,6)
    return m
B=dict(col='cyl',mass=.8,sound='glass',brk='glass_green')
@prop('bottle_green',**B)
def bottle_green(): return bottle('glass_green',[(0,.010),(.030,.002),(.040,0),(.0445,.006),(.046,.05),(.045,.115),(.036,.140),(.019,.165),(.0145,.190),(.0142,.222),(.0175,.224),(.0175,.234),(.0140,.236)],'fruit_black',.52,seed=1,cork=False)+lathe('wax_red',[(.0185,.219),(.0195,.232),(.0165,.247),(.008,.2525),(0,.2525)],9).jitter(.0025,70,2)+tube('wax_red',[(.0185,.224,.0),(.0165,.205,.002),(.0165,.190,.003)],[.005,.0035,.003],5)
@prop('bottle_wine',**B)
def bottle_wine(): return bottle('glass_green',[(0,.016),(.028,.003),(.034,0),(.0375,.006),(.038,.15),(.036,.178),(.022,.208),(.0145,.232),(.0140,.288),(.0165,.290),(.0165,.299),(.0135,.300)],'fruit_black',.62)
@prop('bottle_flask',col='cyl',mass=.5,sound='glass',brk='glass_purple')
def bottle_flask(): return bottle('glass_purple',[(0,.003),(.030,0),(.047,.010),(.056,.034),(.050,.062),(.028,.088),(.0125,.102),(.0115,.138),(.016,.141),(.015,.147),(.0115,.147)],'crystal_blue',.38,label=False)+ring('rope',.0135,.003,8,4,axis='y').move(0,.110,0)
@prop('spray_bottle_iron',col='cyl',mass=1.0,sound='metal')
def spray_bottle_iron():
    I='iron_cast'; m=lathe(I,[(0,0),(.046,0),(.050,.006),(.050,.012),(.046,.016),(.045,.100),(.050,.104),(.050,.111),(.042,.122),(.022,.140),(.016,.146),(.016,.160),(.021,.163),(.021,.174),(.014,.180),(0,.182)],14); m+=join([bolt(I,.0475*math.sin(a),.108,.0475*math.cos(a),.005,'z',.004) for a in(0,)])
    m+=tube('brass',[(0,.170,.010),(0,.172,.045),(0,.170,.062)],[.007,.0055,.0055],7)+lathe('brass',[(.0055,0),(.010,.004),(.011,.012),(.0085,.016),(0,.0165)],8).rot(90,0,0).move(0,.170,.060); m+=sweep(I,spline([(0,.176,-.012),(0,.196,-.004),(0,.200,.030),(0,.186,.056)],6),rrect(.011,.005,.0015),1,(0,1,0)); m+=sweep('iron_rust',spline([(0,.160,.018),(0,.140,.036),(0,.118,.040),(0,.106,.048)],5),rrect(.009,.004,.001),1,(0,0,1)); return m+handle(I,[(0,.150,-.016),(0,.150,-.066),(0,.10,-.082),(0,.05,-.062),(0,.045,-.043)],.0055,5,7)
# ------------------------------------------------------------------ sacks, baskets, pails, small stools
@prop('sack_flour',col='cyl',mass=5.0,sound='cloth')
def sack_flour():
    n=22; a=np.linspace(0,2*math.pi,n+1); r=R(3); rows=[(.05,0,0),(.125,.004,.4),(.150,.035,.6),(.160,.11,.6),(.154,.19,.7),(.130,.255,1.1),(.085,.300,1.7),(.045,.328,1.9),(.040,.336,1.6),(.056,.358,2.4),(.080,.388,3.0),(.070,.391,3.0),(.026,.352,1)]; V=[];U=[];t=tile('cloth_sack')
    for j,(q,y,k) in enumerate(rows): w=1+k*(.040*np.sin(a*3+1)+.035*np.sin(a*5+j*.25)+.045*np.sin(a*9+2)); sag=.018*np.sin(a+1)*(y>.05)*(y<.30); V+=[(q*w_*math.sin(b)*1.06+(.03*y),y+s_,q*w_*math.cos(b)*.88) for b,w_,s_ in zip(a,w,sag)]; U+=[(b/6.283*round(.95/t),y/t if j<10 else .7/t) for b in a]
    F=[]
    for j in range(len(rows)-1):
        for i in range(n): k=j*(n+1)+i; F+=[[k,k+1,k+n+2],[k,k+n+2,k+n+1]]
    m=Mesh().add('cloth_sack',V,F,U); return m+ring('rope',.043,.0055,10,5,axis='y').rot(6,0,3).move(.010,.331,0)+tube('rope',spline([(.03,.332,.035),(.06,.30,.075),(.07,.25,.12)],4),[.005,.005,.004,.003],4)
def _weave(rx,rz,h,seed=0,flare=1.12,th=.010,mat='wicker'):
    m=pot(mat,[(0,.004),(.80,0),(.86,.01),(1.0,h*.55),(flare,h)],.05,18); m=m.map(lambda v:v*[rx,1,rz]+0); return m
@prop('basket_bread',col='box',mass=1.2,sound='wood')
def basket_bread():
    a=np.linspace(0,2*math.pi,19); m=_weave(.17,.125,.095)
    for q,k in((0,.0),(1,math.pi)): m+=tube('wicker',np.stack([.187*np.cos(a),.096+.005*np.sin(a*9+k),.137*np.sin(a)+.0],1),.0075,4,cap=False)
    m+=handle('wicker',[(0,.085,-.135),(0,.20,-.125),(0,.265,0),(0,.20,.125),(0,.085,.135)],.009,6,9); m+=_loaf(.22,.080,.085,3,tris=260).rot(6,24,4).move(-.02,.036,.035)+_loaf(.20,.075,.080,4,tris=260).rot(-10,-12,-5).move(.02,.046,-.045)+lathe('bread',[(0,0),(.034,.002),(.043,.018),(.032,.040),(0,.047)],9).jitter(.004,30,2).move(.095,.060,.035)
    n=11; g=np.linspace(-1,1,n); X,Z=np.meshgrid(g,-g[::2]); rn=np.maximum(np.abs(X),np.abs(Z)); cl=sheet('cloth_linen',np.stack([X*.155+.02,.036+.075*rn**3+.012*np.sin(X*7+Z*4),Z*.115],-1),.004,back=False); return m+cl
@prop('bucket_wood',col='cyl',mass=1.8,sound='wood')
def bucket_wood(): return _bucket()+handle('rope',[(-.155,.235,0),(-.150,.30,.05),(0,.305,.115),(.150,.30,.05),(.155,.235,0)],.007,5,9)
def _bucket(h=.27,r0=.115,r1=.148,n=12,mat='wood_plank',seed=1):
    q=R(seed); m=Mesh()
    for i in range(n):   # staves, each its own board
        a0,a1=2*math.pi*(i+.03)/n,2*math.pi*(i+.97)/n; hh=h*(1+q.normal(0,.008)+(.12 if i in(0,n//2) else 0)); V=[];pt=lambda r,a,y:(r*math.sin(a),y,r*math.cos(a)); am=(a0+a1)/2
        o=[pt(r0,a0,0),pt(r0*1.01,am,0),pt(r0,a1,0),pt(r1,a0,hh),pt(r1*1.01,am,hh),pt(r1,a1,hh)]; t=.014; b=[pt(r0-t,a0,.022),pt(r0-t,a1,.022),pt(r1-t,a0,hh),pt(r1-t,a1,hh)]; tl=tile(mat); u0=q.uniform(); wv=.065/tl; hv=h/tl
        m.add(mat,o,[[0,1,4],[0,4,3],[1,2,5],[1,5,4]],[(u0,0),(u0,wv/2),(u0,wv),(u0+hv,0),(u0+hv,wv/2),(u0+hv,wv)]); m.add(mat,b,[[1,0,2],[1,2,3]],[(u0,0),(u0,wv),(u0+hv,0),(u0+hv,wv)]); m.add('end_grain',[o[3],o[4],o[5],b[3],b[2]],[[0,1,3],[0,3,4],[1,2,3]],[(0,0),(.06,0),(.12,0),(.12,.03),(0,.03)])
    m+=disc('wood_dark',r0-.010,.022,n); rr=lambda y:r0+(r1-r0)*y/h
    for y in(.035,h*.72): m+=lathe('iron_rust',[(rr(y)+.001,y),(rr(y)+.0045,y+.001),(rr(y+.022)+.0045,y+.021),(rr(y+.022)+.001,y+.022)],n*2)
    return m
@prop('pail_water',col='cyl',mass=4.0,sound='metal')
def pail_water():
    m=pot('tin',[(0,.006),(.098,.004),(.100,0),(.103,.0),(.104,.010),(.120,.120),(.122,.124),(.120,.130),(.134,.235),(.140,.240),(.139,.247)],.0035,16)+disc('water_still',.1275,.205,16)
    for s in(-1,1): m+=lathe('tin',[(.016,0),(.012,.005),(0,.006)],7).rot(0,0,-s*90).move(s*.132,.222,0)
    return m+handle('iron_rust',[(-.139,.222,0),(-.146,.25,-.045),(0,.255,-.150),(.146,.25,-.045),(.139,.222,0)],.0035,4,10)+turned('wood_dark',[(.004,-.045),(.011,-.04),(.012,.0),(.011,.04),(.004,.045)],7).rot(0,0,90).move(0,.2555,-.148)
@prop('watering_can',col='hull',mass=1.5,sound='metal')
def watering_can():
    T='copper'; m=lathe(T,[(0,.004),(.092,.002),(.094,0),(.097,.0),(.097,.012),(.092,.018),(.088,.150),(.092,.156),(.092,.162),(.070,.180),(.040,.186)],16)+lathe(T,[(.040,.186),(.0,.176)],10)
    m+=tube(T,spline([(.080,.040,0),(.13,.075,0),(.20,.170,0),(.255,.235,0)],6),[.021,.018,.014,.012,.011,.011],8)+lathe('brass',[(.011,0),(.034,.030),(.038,.036),(.030,.043),(0,.047)],12).rot(0,0,-48).move(.250,.230,0); m+=join([tube(T,[(.088,.158,0),(.215,.190,0)],.0035,4,cap=False)])
    m+=sweep(T,spline([(-.090,.040,0),(-.150,.075,0),(-.150,.170,0),(-.085,.240,0),(.010,.245,0),(.050,.186,0)],11),rrect(.018,.006,.002),1,(0,0,1)); return m
@prop('stool_small',col='cyl',mass=2.5,sound='wood')
def stool_small(): from props import furniture as F; return F.stool('3-leg',4,.34)
@prop('chair_small',col='box',mass=4.0,sound='wood')
def chair_small(): from props import furniture as F; return F.chair_plain(3,.72)

# ------------------------------------------------------------------ static kitchen pieces
def shelf_china(w,seed=0,h=.2):
    """a shelf-width of standing plates, stacks, cups and jars; light (used inside cupboards). base y=0, d ~ .22"""
    r=R(seed); m=Mesh(); x=-w/2
    while x<w/2-.07:
        k=r.integers(5); room=w/2-x
        if k in(0,1) and room<.17: k=2
        if k==0 and room<.20: k=1
        if room<.095: break
        if k==0 and h>.16: 
            for i in range(3): m+=_plate_lo(.095).rot(76+i*3,0,0).move(x+.10,.092,-.06+.022*i)
            x+=.21
        elif k==1: n=int(r.integers(2,5)); m+=join([_plate_lo(.075,'ceramic_blue' if (i+seed)%3==0 else 'ceramic_white').move(x+.08+r.normal(0,.003),.011*i,r.normal(0,.003)) for i in range(n)])+(_cup_lo(seed+k).move(x+.08,.011*n+.006,0) if h>.13 else Mesh()); x+=.165
        elif k in(0,2): m+=_cup_lo(seed+int(x*99)).rot(0,r.uniform(0,360),0).move(x+.05,0,r.uniform(-.03,.05)); x+=.105
        elif k==3: q=r.uniform(.8,1.1)*min(1,h/.17); m+=_jar_lo(r,.042*q,.14*q).move(x+.05,0,r.uniform(-.04,.03)); x+=.10
        else: m+=lathe('clay_pot',[(0,0),(.030,0),(.044,.03),(.046,.06),(.030,.085),(.034,.100),(.026,.100),(0,.06)],10).scale(1,min(1,h/.11),1).move(x+.055,0,r.uniform(-.03,.03)); x+=.115
        x+=r.uniform(0,.02)
    return m
def _plate_lo(r=.095,mat='ceramic_white',seg=12): return lathe(mat,[(r*.55,.0),(r*.98,.012),(r,.0145),(r*.62,.007),(0,.005)],seg)+lathe('ceramic_blue' if mat!='ceramic_blue' else 'ceramic_white',[(r*.995,.0152),(r*.86,.0131)],seg)
def _cup_lo(seed=0): M=['ceramic_white','ceramic_blue','clay_pot','enamel_red'][seed%4]; return lathe(M,[(.023,0),(.034,.020),(.037,.060),(.033,.059),(.028,.012),(0,.010)],10)+tube(M,spline([(.034,.048,0),(.058,.046,0),(.050,.018,0),(.032,.016,0)],5),.004,4,cap=False)
JF=['sand_white','fruit_black','moss','straw','bone','cheese','jerky','mushroom_cap','soil_black','wax_red','apple','coal']
def _jar_lo(r,q=.045,h=.14,seg=10):
    """cheap static jar ~90-120 tris"""
    f=JF[r.integers(len(JF))]; l=r.uniform(.35,.70)*h; g=['glass_clear','glass_clear','glass_clear','glass_green','glass_amber'][r.integers(5)]; m=lathe(g,[(q*.9,0),(q,.008),(q,h*.72),(q*.74,h*.88),(q*.77,h*.95)],seg)+lathe(f,[(q*.92,.006),(q*.92,l),(q*.5,l+.006),(0,l+.008)],seg).jitter(.0025,50,int(r.integers(99))).map(lambda v:v*np.stack([np.minimum(1,q*.95/(np.hypot(v[:,0],v[:,2])+1e-9)),1+0*v[:,0],np.minimum(1,q*.95/(np.hypot(v[:,0],v[:,2])+1e-9))],1))
    k=r.integers(4)
    if k==0: m+=lathe('wood_rough',[(q*.74,h*.92),(q*.72,h*1.04),(0,h*1.05)],seg)
    elif k==1: m+=lathe('tin',[(q*.84,h*.88),(q*.86,h*.99),(q*.6,h*1.02),(0,h*1.02)],seg)
    else: c=['cloth_red_felt','cloth_polka','cloth_mustard','cloth_green'][r.integers(4)]; m+=lathe(c,[(q*1.08,h*.80),(q*.84,h*.90),(q*.84,h*.97),(0,h*1.0)],seg).map(lambda v:v*(1+.06*np.sin(np.arctan2(v[:,0],v[:,2])*5)[:,None]*(v[:,1:2]<h*.85)*[1,0,1]))
    if r.random()<.6: m+=_label(q,h*.22,h*.52,seg,2)
    return m
def _label(r,y0,y1,seg,n,mat='paper_old',turn=0):
    """paper label whose facets match the glass lathe of `seg` sides, so it never sinks into it"""
    a=360/seg; return lathe(mat,[(r+.0010,y0),(r+.0010,y1)],n,arc=n*a).rot(0,-(n//2)*a+a*turn,0)
def jar_shelf_fill(w=1.0,seed=0,h=.26,d=.16):
    """row(s) of assorted jars and bottles from -w/2..w/2 to stand on a shelf"""
    r=R(seed); m=Mesh(); x=-w/2
    while x<w/2-.05:
        k=r.random(); q=r.uniform(.032,.058); hh=min(h,q*r.uniform(2.2,3.6)); z=r.uniform(-.02,.03)
        if k<.72: m+=_jar_lo(r,q,hh).rot(0,r.uniform(-25,25),0).move(x+q,0,z)
        elif k<.88 and h>.2: q=.036; g=r.choice(['glass_green','glass_amber','glass_purple']); s=r.uniform(.75,1); m+=lathe(g,[(.030,0),(.036,.006),(.036,.11),(.014,.16),(.013,.20),(.016,.203),(.012,.208)],10).scale(1,s,1).move(x+q,0,z)+lathe('fruit_black',[(0,.006),(.031,.008),(.031,.07*r.uniform(.6,1.4)),(0,.075)],8).scale(1,s,1).move(x+q,0,z)+lathe('wood_rough',[(.010,.196),(.011,.216),(0,.217)],7).scale(1,s,1).move(x+q,0,z)
        else: q=.05; m+=lathe(r.choice(['clay_pot','ceramic_blue','ceramic_white']),[(0,0),(.036,0),(.048,.035),(.044,.08),(.030,.10),(.036,.112),(.028,.114),(.024,.095),(0,.09)],10).move(x+q,0,z)
        if d>.13 and r.random()<.45 : m+=_jar_lo(r,.032,.09).move(x+q+r.uniform(-.02,.03),0,z-.075) if q<.045 else Mesh()
        x+=2*q+r.uniform(.004,.035)
    return m
def dish_stack(n=6,seed=0,dirty=True):
    """tottering pile of plates, bowls and cups"""
    r=R(seed); m=Mesh(); y=0; cx=cz=0
    for i in range(n):
        cx+=r.normal(0,.006);cz+=r.normal(0,.006); a,b=r.normal(0,2.2,2) if dirty else r.normal(0,.6,2); q=r.uniform(.088,.125)*(1-.25*i/n)
        if i>1 and r.random()<.28: m+=pot('ceramic_blue' if r.random()<.5 else 'clay_pot',[(0,0),(.034,0),(.060,.022),(.074,.052)],.004,12).rot(a,0,b).move(cx,y,cz); y+=.030
        else: m+=_plate_lo(q,'ceramic_white' if r.random()<.75 else 'ceramic_blue').rot(a,0,b).move(cx,y,cz); y+=.0135
        if dirty and r.random()<.55: m+=lump(r.choice(['jerky','bread','cheese','moss']),.030,.006,.022,6,3,i,.4).rot(0,r.uniform(0,360),0).move(cx+r.normal(0,.03),y-.004,cz+r.normal(0,.03)); y+=.004
    if n>2: m+=_cup_lo(seed).rot(r.uniform(-8,8),r.uniform(0,360),r.uniform(-8,8)).move(cx,y,cz)
    if dirty: m+=spoon().rot(-20,r.uniform(0,360),0).move(cx+.05,y*.5+.006,cz+.06)
    return m
def pot_rack(w=1.2,seed=0,drop=.5,fill=True):
    """iron ceiling rack. y=0 is the CEILING point; bar hangs `drop` below; pots hang lower still"""
    r=R(seed); m=Mesh(); d=.34; I='iron_cast'; y=-drop
    n=20; a=np.linspace(0,2*math.pi,n+1); ov=lambda s:np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.6*w/2*s,a*0+y,np.sign(np.sin(a))*np.abs(np.sin(a))**.6*d/2*s],1); m+=sweep(I,ov(1),rrect(.030,.008,.002),1,(0,1,0),cap=False)
    for x in np.linspace(-w*.32,w*.32,4): m+=limb(I,[(x,y,-d/2*.99),(x,y,d/2*.99)],.005,5)
    for x in(-w*.40,w*.40):
        for z in(-1,1):
            p0=np.array([x,y+.004,z*d*.44]);p1=np.array([x*.72,-.02,0]); m+=chain(p0,p1,.030)
        m+=lathe(I,[(.030,-.004),(.026,-.012),(.010,-.018),(.008,-.03),(0,-.03)],8).flip().move(x*.72,0,0) if False else lathe(I,[(0,-.030),(.008,-.030),(.010,-.018),(.030,-.008),(.032,0)],8).move(x*.72,0,0)
    if fill:
        xs=np.linspace(-w*.42,w*.42,max(4,int(w/.17))); G=[lambda:frying_pan().rot(0,0,90),lambda:pot_small().rot(0,0,90),lambda:ladle().rot(-90,0,0),lambda:pot('copper',[(0,0),(.05,0),(.055,.006),(.057,.060),(.060,.064)],.003,14,'tin').move(0,0,0).__add__(sweep(I,spline([(.054,.05,0),(.1,.058,0),(.19,.066,0)],5),rrect(.016,.006,.0015),1,(0,1,0))).rot(0,0,90),lambda:colander().rot(0,0,80)]
        for i,x in enumerate(xs):
            z=(d/2-.0)*(1 if i%2 else -1); g=G[int(r.integers(len(G))) if i>2 else i%3](); lo,hi=g.bounds(); c=g.move(-(lo[0]+hi[0])/2,-hi[1],-(lo[2]+hi[2])/2); hk=limb(I,spline([(0,-.105,0),(.012,-.090,0),(0,-.075,0),(0,-.03,0),(0,.010,0),(-.014,.016,0),(-.018,0,0)],8),.0035,4,cap=False); m+=(c.move(0,-.088,0)+hk).rot(r.normal(0,3),r.uniform(-30,30)+(0 if i%2 else 180),r.normal(0,3)).move(x,y,z)
    return m
def chain(p0,p1,w=.03):
    """two crossed chain cards from p0 to p1 (chain_strip tiles along v, 1:8)"""
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); L=np.linalg.norm(p1-p0); q=quad('chain_strip',(-w/2,0,0),(w/2,0,0),(w/2,L,0),(-w/2,L,0),uv='fit').uvscale(1,L/(w*8)); m=q+shift(q,0,.5/8).rot(0,90,0); A=_align((p1-p0)/L); return m.map(lambda v:v@A.T+p0)
def _align(d):
    """rotation taking +y to d"""
    d=np.asarray(d,float); y=np.array([0,1.,0]); v=np.cross(y,d); c=y@d
    if np.linalg.norm(v)<1e-6: return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def _iron_door(w,h,r,rad=.0,vent=False):
    """cast oven door: raised panel, border, strap hinges, latch. centre-bottom origin, front +z"""
    I='iron_cast'; m=box(I,w,h,.026,.006)+moulding(I,w-.075,h-.075,[(-.004,.013),(.003,.021),(.012,.022),(.018,.013)]).move(0,h/2,0)+box(I,w-.13,h-.13,.016,.007).move(0,.065,.012)
    c=lathe(I,[(min(w,h)*.19,0),(min(w,h)*.19,.004),(min(w,h)*.16,.007),(min(w,h)*.13,.003),(min(w,h)*.04,.010),(0,.011)],14).rot(90,0,0).move(0,h/2,.020); m+=c
    for i in range(8): a=i*math.pi/4; q=min(w,h)*.095; m+=lump(I,.010*w/.4,.004,.022*h/.4,4,2,0,0).rot(90,0,0).rot(0,0,math.degrees(a)-90).move(q*math.cos(a),h/2+q*math.sin(a),.022)
    for y in(h*.2,h*.8): m+=limb('steel',[(-w/2-.006,y-.026,.006),(-w/2-.006,y+.026,.006)],.0085,7)+box(I,.075,.020,.007,.002).move(-w/2+.036,y-.010,.0155)
    m+=lathe('brass',[(.007,0),(.006,.018),(.013,.026),(.014,.034),(0,.040)],8).rot(90,0,0).move(w/2-.032,h*.62,.012)+box('steel',.070,.014,.007,.002).move(w/2-.010,h*.62-.007,.022); return m
def range_iron(w=1.55,d=.72,h=.86,flue=2.6,seed=0,lit=True):
    """HERO: big black cast-iron cooking range, 4 hot plates, two oven doors, firebox, brass rail, warming shelf, flue pipe up to `flue`"""
    r=R(seed); I='iron_cast'; m=Mesh(); by=.15; top=h; bw=w-.06; bd=d-.08
    for x in(-1,1):
        for z in(-1,1): P=np.array([(x*(w/2-.10),.20,z*(d/2-.10)),(x*(w/2-.065),.165,z*(d/2-.065)),(x*(w/2-.075),.08,z*(d/2-.075)),(x*(w/2-.035),.018,z*(d/2-.035)),(x*(w/2-.02),.012,z*(d/2-.02))]); m+=tube(I,P,[.050,.052,.030,.030,.016],8)+lathe(I,[(0,0),(.036,0),(.030,.012),(0,.014)],8).move(x*(w/2-.04),0,z*(d/2-.04))
    m+=box(I,bw,h-by-.05,bd,.012).move(0,by,0); m+=moulding(I,bw-.02,bd-.02,[(.034,.0),(.034,.020),(.026,.034),(.012,.044),(.0,.05)]).rot(-90,0,0).move(0,by-.012,0)   # plinth
    # top plate with rolled edge
    m+=box(I,w-.04,.030,d-.04,.0).move(0,top-.034,0)+moulding(I,w-.05,d-.05,[(0,.0),(.012,.002),(.022,-.004),(.026,-.016),(.022,-.028),(.008,-.034),(-.004,-.034)]).rot(-90,0,0).move(0,top,0)
    for (x,z,q) in((-.47,.12,.135),(-.12,.14,.150),(.25,.12,.135),(.56,.13,.115)):
        x=x*w/1.55; z=z*d/.72-.02; prof=[(q,0),(q*.985,.010),(q*.94,.004),(q*.90,.010),(q*.64,.010),(q*.61,.004),(q*.58,.010),(q*.30,.011),(q*.27,.004),(q*.24,.011),(0,.012)]; m+=lathe(I,prof,16).move(x,top,z)+lathe('steel',[(q*1.09,.0),(q*1.045,.0045),(q*1.0,.001)],16).move(x,top,z)+lathe('coal',[(q*.09,.0),(0,.001)],6).scale(1.6,1,.7).move(x+q*.13,top+.0118,z)
    m+=lathe('steel',[(.140,0),(.140,.0008)],16).move(-.12*w/1.55,top+.0095,.12*d/.72) if False else Mesh()
    # front: firebox (left) with glowing grate, oven doors, ash drawer
    zf=bd/2; fw=bw*.24; ow=bw*.345; y0=by+.05; H=h-by-.05-.075-.02
    fx=-bw/2+.03+fw/2; m+=_iron_door(fw,H*.50,r).move(fx,y0+H*.50,zf+.012)
    gy=y0+H*.17; gh=H*.28; m+=box('coal',fw-.03,gh,.02,0).move(fx,gy,zf-.004)+moulding(I,fw-.05,gh-.03,[(-.006,.006),(.0,.026),(.012,.030),(.024,.022),(.028,0)]).move(fx,gy+gh/2,zf)
    if lit:
        for i in range(10): m+=lump('ember' if i%4 else 'coal',.026,.020,.016,6,4,i,.25).move(fx-fw/2+.05+(i%5)*(fw-.10)/4,gy+.014+(i//5)*.040,zf+.010)
    for i in range(6): x=fx-(fw-.06)/2+(i+.5)*(fw-.06)/6; m+=limb(I,[(x,gy+.008,zf+.022),(x,gy+gh*.5,zf+.034),(x,gy+gh-.008,zf+.022)],.0062,5,cap=False)
    m+=box(I,fw,H*.15,.024,.006).move(fx,y0,zf+.010)+_ringpull().move(fx,y0+H*.075,zf+.024)
    for i in range(2): m+=_iron_door(ow-.02,H*(.98),r).move(fx+fw/2+.022+ow*(i+.5),y0,zf+.012)
    m+=box(I,bw-.06,.045,.012,.004).move(0,h-.105,zf+.002); m+=join([lathe('brass',[(.017,0),(.015,.010),(.006,.013),(.006,.022),(.012,.028),(0,.036)],8).rot(90,0,0).move(fx-.09+.06*i,h-.082,zf+.008) for i in range(4)])
    # brass rail with brackets, cloth over it is placed by the room
    yr=h-.055; zr=d/2+.055; m+=limb('brass',[(-w/2+.03,yr,zr),(w/2-.03,yr,zr)],.011,8); 
    for x in(-w/2+.10,0,w/2-.10): m+=sweep(I,spline([(x,yr-.045,zf+.0),(x,yr-.040,zf+.05),(x,yr-.004,zr)],5),rrect(.016,.010,.003),1,(1,0,0))+ring('brass',.015,.006,8,5,axis='x').move(x,yr,zr)
    m+=join([lathe('brass',[(.011,0),(.020,.010),(.018,.024),(0,.034)],8).rot(0,0,-s*90).move(s*(w/2-.03),yr,zr) for s in(-1,1)])
    # splash back + warming shelf on curled brackets
    sb=[(0,0),(w/2-.02,0),(w/2-.02,.34),(w/2-.07,.40),(w/2-.20,.41),(w*.20,.44),(w*.10,.50),(0,.52)]; m+=cut(I,mirrorpts(sb),.022,.006).move(0,top-.005,-d/2+.035); m+=moulding(I,w-.30,.20,[(-.004,.0),(.0,.008),(.008,.010),(.014,0)]).move(0,top+.145,-d/2+.046)
    m+=box(I,w-.10,.020,.20,.006).move(0,top+.30,-d/2+.135)+limb('brass',[(-w/2+.06,top+.355,-d/2+.225),(w/2-.06,top+.355,-d/2+.225)],.006,6); m+=join([limb('brass',[(x,top+.315,-d/2+.225),(x,top+.355,-d/2+.225)],.005,5,cap=False) for x in np.linspace(-w/2+.07,w/2-.07,5)])
    for x in(-w/2+.16,w/2-.16): m+=sweep(I,spline([(x,top+.10,-d/2+.048),(x,top+.17,-d/2+.10),(x,top+.24,-d/2+.075),(x,top+.27,-d/2+.13),(x,top+.30,-d/2+.21)],9),rrect(.014,.012,.003),1,(1,0,0))
    # flue
    fx=w*.30; fz=-d/2+.135; q=.078; y=top+.32; m+=box(I,.24,.05,.22,.012).move(fx,y-.004,fz)
    if flue>y+.3: 
        ys=np.arange(y+.04,flue-.03,.62); pr=[]
        pr=[(q*1.25,y+.044),(q*1.28,y+.060),(q*1.02,y+.085)]
        for a in ys[1:]: pr+=[(q,a-.012),(q*1.13,a-.008),(q*1.13,a+.016),(q*1.0,a+.020)]
        pr+=[(q,flue)]; m+=lathe(I,pr,12).move(fx,0,fz)+(lathe('iron_rust',[(q*1.005,y+.5),(q*1.005,y+.56)],5,arc=150).move(fx,0,fz) if flue>y+.6 else Mesh())+tube('brass',[(fx,y+.26,fz+q*.9),(fx,y+.26,fz+q*1.5)],.005,5)+ring('brass',.020,.004,8,4,axis='z').move(fx,y+.26,fz+q*1.55)
    return m
def _ringpull(mat='brass',r=.020): return lathe(mat,[(.012,0),(.009,.004),(0,.005)],7).rot(90,0,0).move(0,.004,0)+ring(mat,r,.0032,10,4).rot(-14,0,0).move(0,-r+.004,.007)
def stove_glow(h=.72,flue=1.9,seed=0):
    """gnome pot-belly stove; arched grate shows red-hot rocks. grate centre about (0,.36h/.72,.20)"""
    I='iron_cast'; s=h/.72; r=R(seed); m=lathe(I,[(0,.13),(.17,.13),(.185,.145),(.175,.165),(.165,.18),(.200,.25),(.228,.34),(.232,.40),(.215,.47),(.180,.53),(.172,.545),(.190,.555),(.196,.575),(.185,.590),(.12,.600),(.115,.612),(.02,.625),(0,.625)],20)
    for i in range(4): a=math.radians(90*i+45); c,q=math.cos(a),math.sin(a); m+=tube(I,np.array([(c*.13,.16,q*.13),(c*.19,.13,q*.19),(c*.175,.06,q*.175),(c*.215,.010,q*.215),(c*.245,.012,q*.245)]),[.026,.030,.020,.019,.010],7)
    # door opening: dark box pushed through the belly, embers, bars, arch frame
    ar=[(-.095,0),(.095,0),(.095,.10),*arcpts(0,.10,.095,0,180,8)[1:-1],(-.095,.10)]; zf=.222
    m+=prism('coal',[(x,-y) for x,y in ar],.05).rot(90,0,0).move(0,.265,zf-.045); 
    for i in range(13): x=(-.066+.044*(i%4)+r.normal(0,.006)); y=.268+.040*(i//4); m+=lump('ember',.026*r.uniform(.8,1.2),.021,.020,6,4,i,.28).rot(0,r.uniform(0,360),0).move(x*(1 if y<.36 else .6),y,zf-.004)
    fr=np.array([(x*1.08,y*1.05+.265-.004,zf+.006) for x,y in ar]); fr=np.vstack([fr,fr[:1]]); m+=tube(I,fr,.012,6,cap=False)
    for i in range(5): x=-.064+.032*i; t=.10+math.sqrt(max(0,.095**2-x*x)); m+=limb(I,[(x,.267,zf+.014),(x,.267+t*.5,zf+.024),(x,.262+t,zf+.012)],.0055,5,cap=False)
    m+=tube(I,[(-.09,.335,zf+.020),(0,.335,zf+.032),(.09,.335,zf+.020)],.0055,5,cap=False); m+=sweep(I,[(-.12,.235,.205),(0,.235,.275),(.12,.235,.205)],rrect(.05,.012,.004),1,(0,1,0))
    m+=lathe('brass',[(.006,0),(.005,.018),(.013,.026),(.012,.036),(0,.040)],8).rot(90,0,0).move(.118,.345,.195)
    m+=lathe(I,[(.09,.612),(.092,.624),(.078,.628),(.074,.622),(.03,.624),(0,.626)],14).move(0,0,.05); q=.052; y=.60; z=-.09
    pr=[(q*1.35,y),(q*1.35,y+.02),(q*1.02,y+.035)]; 
    for a in np.arange(y+.45,flue/s-.1,.45): pr+=[(q,a-.01),(q*1.14,a-.006),(q*1.14,a+.014),(q,a+.018)]
    m+=lathe(I,pr+[(q,max(flue/s,y+.1))],10).move(0,0,z); return m if s==1 else m.scale(s)
def sink_stone(w=.95,d=.52,h=.82,seed=0,pump=True):
    """trough sink hewn from one block on brick-like stone legs; murky water, brass hand-pump"""
    S_='stone_floor'; r=R(seed); D=.20; o=lambda s,y:[(x*w/2*s,y,z*d/2*s) for x,z in((-.94,-1),(.94,-1),(1,-.9),(1,.9),(.94,1),(-.94,1),(-1,.9),(-1,-.9))]
    rings=[(.90,h-D-.06),(.96,h-D),(1.0,h-.03),(.985,h-.006),(.965,h),(.86,h),(.845,h-.012),(.80,h-D+.02),(.74,h-D)]; V=[];U=[];F=[]; per=np.concatenate([[0],np.cumsum([.1,.45,.05,.9,.05,.45,.05,.9])])/3; pv=0; lp=None; n=8
    for (s,y) in rings:
        p=o(s,y); pv+=0 if lp is None else math.dist(p[0],lp); lp=p[0]; V+=[*p,p[0]]; U+=[(a,pv/3) for a in per]
    for j in range(len(rings)-1):
        for i in range(n): k=j*(n+1)+i; F+=[[k,k+n+1,k+n+2],[k,k+n+2,k+1]]
    m=orient(Mesh().add(S_,V,F,U)); k=(len(rings)-1)*9; P=np.array(V[k:k+8]); m.add(S_,np.vstack([P.mean(0),P]),[[0,1+(i+1)%8,1+i] for i in range(8)],np.vstack([[0,0],P[:,[0,2]]/3])); P=np.array(V[:8]); m.add(S_,np.vstack([P.mean(0),P]),[[0,1+i,1+(i+1)%8] for i in range(8)],np.vstack([[0,0],P[:,[0,2]]/3])); m=m.boxuv().jitter(.012,7,seed+1)
    q=np.array(o(.815,h-.075)); m.add('water_still',np.vstack([q.mean(0),q]),[[0,1+(i+1)%8,1+i] for i in range(8)],np.vstack([[0,0],q[:,[0,2]]/2.5]))
    for x in(-1,1):
        y=0
        for i in range(3): hh=(h-D-.055)/3; m+=box(S_,.22*r.uniform(.94,1.06),hh-.004,(d-.10)*r.uniform(.95,1.02),.012).rot(0,r.normal(0,2),0).move(x*(w/2-.17)+r.normal(0,.006),y,0).jitter(.008,9,i+x); y+=hh
    if pump:
        z=-d/2+.02; m+=lathe('iron_cast',[(.050,h-.004),(.052,h+.012),(.030,h+.022),(.030,h+.20),(.036,h+.205),(.036,h+.225),(.026,h+.24),(.026,h+.30),(.034,h+.305),(.030,h+.325),(0,h+.335)],10).move(0,0,z); m+=tube('iron_cast',spline([(0,h+.20,z+.02),(0,h+.225,z+.10),(0,h+.20,z+.155),(0,h+.155,z+.165)],6),[.018,.017,.017,.016,.016,.018],8)
        m+=sweep('iron_cast',spline([(.0,h+.33,z),(.05,h+.36,z),(.16,h+.32,z+.01),(.22,h+.18,z+.02),(.215,h+.12,z+.02)],8),rrect(.014,.010,.003),[1,1.1,1,.95,.9,.9,1.2,1.3],(0,0,1)); m+=lump('brass',.017,.017,.017,8,5).move(.215,h+.095,z+.02)
    return m
def washing_line(w=2.2,seed=0,mats=('cloth_red_felt','cloth_polka','cloth_linen','cloth_green','cloth_mustard'),sag=.12):
    """sagging rope along x with little gnome washing and pegs. y=0 is the rope's END height; everything hangs below"""
    r=R(seed); ry=lambda x:-sag*(1-(2*x/w)**2); xs=np.linspace(-w/2,w/2,13); m=tube('rope',np.stack([xs,ry(xs),xs*0],1),.006,5,uv_rep=1); x=-w/2+.16; i=int(r.integers(9))
    peg=lambda x,z=0:box('wood_plank',.012,.050,.016,0).rot(0,0,r.normal(0,6)).move(x,ry(x)-.022,z)
    def cloth(outline,W,H,mat,x):
        """outline(v)->half width factor; two-sided with soft folds"""
        nx,ny=8,4; v=np.linspace(0,1,ny+1); u=np.linspace(-1,1,nx+1); U,Vv=np.meshgrid(u,v); ph=r.uniform(0,6.28); hw=np.array([outline(1-q) for q in v])[:,None]*W/2; X=U*hw+x; Y=(Vv-1)*H+ry(X)*1.0-.0; Z=(.020*np.sin(U*6+ph)+.012*np.sin(U*11+ph*2))*(1.2-Vv)+.012*np.sin(ph+Vv*4); Y=Y-.018*np.cos(U*math.pi)*Vv*.6-.0; return sheet(mat,np.stack([X,Y,Z],-1),.007)
    while x<w/2-.2:
        k=i%5; mat=mats[int(r.integers(len(mats)))]; i+=1
        if k==0: W=.20; c=x+W/2; m+=cloth(lambda q:1.0,W,.30*r.uniform(.9,1.2),mat,c)+peg(c-W*.42)+peg(c+W*.42)      # towel
        elif k==1:   # little shirt with sleeves
            W=.20; c=x+W/2+.05; m+=cloth(lambda q:1.0+.18*q,W,.28,mat,c)+peg(c-W*.38)+peg(c+W*.38); W+=.10
            for s in(-1,1): m+=sweep(mat,spline([(c+s*.085,ry(c)-.035,0),(c+s*.135,ry(c)-.10,.012),(c+s*.150,ry(c)-.19,.004)],4),ngon(.030,7,.45),[1.1,1,.95,1.05],(0,0,1))
        elif k==2:   # pair of long stockings
            W=.17; c=x+W/2
            for s in(-1,1): cx=c+s*.045; L=r.uniform(.24,.30); m+=sweep(mat,spline([(cx,ry(cx)-.004,0),(cx+.004*s,ry(cx)-L*.55,.010),(cx,ry(cx)-L*.86,.0),(cx+.012,ry(cx)-L,.020),(cx+.055,ry(cx)-L-.012,.030)],7),ngon(.026,7,.5),[1.05,1,.9,.8,.95,1.0,.6],(0,0,1))+peg(cx)
        elif k==3: W=.16; c=x+W/2; m+=cloth(lambda q:1-.96*q**1.1,W,.33,'cloth_red_felt' if r.random()<.7 else mat,c)+peg(c-W*.3)+peg(c+W*.3)   # pointy hat hung by the brim
        else: W=.24; c=x+W/2; m+=cloth(lambda q:1.0 if q<.35 else 1.04,W,.20,mat,c)+peg(c-W*.42)+peg(c+W*.42)
        x+=W+r.uniform(.03,.10)
    for s in(-1,1): m+=ring('iron_rust',.014,.004,7,4,axis='z').move(s*(w/2+.012),0,0)+tube('rope',[(s*w/2,0,0),(s*(w/2-.03),-.05,.008),(s*(w/2-.02),-.11,.012)],[.006,.005,.004],4)
    return m
def spice_rack(w=.5,seed=0,rows=2):
    """little wall rack of spice jars with drawers. back z=0, base y=0"""
    from props import furniture as F
    r=R(seed); W='wood_dark'; h=.10+rows*.15; d=.10; m=plank(W,w,h+.02,.012,r,.002,0).move(0,0,.006)+rs(cut(W,mirrorpts([(0,0),(w/2,0),(w/2,.02),(w*.36,.03),(w*.2,.06),(0,.075)]),.012,.003),r).move(0,h+.018,.006)
    for x in(-1,1): m+=rs(cut(W,[(0,0),(0,h+.03),(d*.45,h+.0),(d*.55,h*.6),(d,h*.45),(d,0)],.014,.003,vert=True),r).rot(0,-90,0).move(x*(w/2-.007),0,0)
    m+=plank(W,w,.012,d,r,.002,0).move(0,0,d/2)+plank(W,w-.02,.012,d-.008,r,.002,0).move(0,.085,d/2)
    for i in range(3): iw=(w-.03)/3; x=(i-1)*iw; m+=plank(W,iw-.006,.066,.014,r,.003,.001).move(x,.014,d-.008)+lump('ceramic_white',.009,.008,.009,6,4).move(x,.040,d+.004)
    for k in range(rows):
        y=.097+.15*k; dd=d-.02 if k==0 else d*.55
        if k: m+=plank(W,w-.02,.010,dd,r,.002,0).move(0,y-.010,dd/2)
        m+=limb('brass',[(-w/2+.01,y+.045,dd-.004),(w/2-.01,y+.045,dd-.004)],.003,4,cap=False); n=int((w-.04)/.058)
        for i in range(n):
            if r.random()<.1: continue
            m+=_jar_lo(r,.022,.085*r.uniform(.9,1.1),7).rot(0,r.uniform(-20,20),0).move((i-(n-1)/2)*.058+r.normal(0,.002),y,dd*.5-.002)
    return m
