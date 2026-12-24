"""KIT treasure. STATIC: coin_pile, chest, gem(). PROPS below. base y=0, front +z."""
from props._kit import *
from props.dungeon import _hoop,moss_lump
GEMS=dict(ruby='enamel_red',sapphire='crystal_blue',emerald='glass_green',amethyst='glass_purple')
def _g(k):
    """nicest available gem material"""
    from holelib.mesh import _matcache
    M=_matcache(); n={'ruby':['gem_ruby','glass_ruby'],'sapphire':['gem_sapphire'],'emerald':['gem_emerald'],'amethyst':['gem_amethyst']}.get(k,[])
    for q in n:
        if q in M: return q
    return GEMS[k]
def gem(kind='ruby',r=.012,cut='brilliant',seed=0):
    """faceted stone resting on its side facet. cut: brilliant | step | drop"""
    mat=_g(kind); n={'brilliant':8,'step':4,'drop':6}[cut]; a=lambda o:np.arange(n)*2*pi/n+o
    ring=lambda q,y,o:np.stack([np.cos(a(o))*q*(1.35 if cut=='step' else 1),a(0)*0+y,np.sin(a(o))*q],1)
    if cut=='drop': R=[ring(r*.05,-r*1.0,0),ring(r*.75,-r*.55,0),ring(r*.95,0,.5),ring(r*.6,r*.9,0),ring(r*.05,r*1.7,.5)]
    else: R=[ring(r*.03,-r*.85,0),ring(r*.97,-r*.06,pi/4),ring(r,r*.06,pi/4),ring(r*.60,r*.42,pi/4)]
    m=loft(mat,np.array(R)); v,f,u=m.parts[mat]; m=Mesh().add(mat,v[f].reshape(-1,3),np.arange(len(f)*3).reshape(-1,3),u[f].reshape(-1,2))      # flat facets
    return ground(uvshift(m,seed).rot(38 if cut!='drop' else 80,20*seed,0))
def _heap(k):
    """coin-heap texture for a metal if the material table has it"""
    from holelib.mesh import _matcache
    return 'coins_'+k if 'coins_'+k in _matcache() else k
def _planar(m): return Mesh().add(*[(k,v,f,v[:,[0,2]]/tile(k)+[.5,.5]) for k,(v,f,u) in m.parts.items()][0])
def _coin(mat,r=.014,t=.0022,n=10,simple=False):
    if simple: return _planar(lathe(mat,[(r,0),(r,t),(0,t)],n,uv_rep=1))
    return _planar(lathe(mat,[(0,.0),(r*.8,0),(r*.84,-.0002),(r,.0002),(r,t),(r*.84,t+.0003),(r*.78,t-.0004),(r*.40,t-.0003),(r*.30,t+.0002),(0,t+.0002)],n,uv_rep=1).move(0,.0003,0))
def _stack(mat,n,seed,r=.014):
    R=rng(seed); m=Mesh(); y=0
    for i in range(n): m+=_coin(mat,r,.0024,9,i<n-1).move(R.uniform(-.0012,.0012),y,R.uniform(-.0012,.0012)); y+=.0025
    return m
def coin_pile(r=.45,seed=0,mats=('gold','gold','silver','copper'),h=None,extras=True,n=None):
    """hoard mound: coin-studded heap with cups, plates, gems and loose coins round it"""
    R=rng(seed); h=h or r*.42; s=seed*3.3; g0=mats[0]
    def hf(x,z): q=np.hypot(x,z)/r; q=q*(1+.18*noise3(np.stack([x*2.2/r+s,z*2.2/r,x*0],1))); return np.where(q<1,h*np.clip(1-q**1.5,0,1),-.02)+.012*noise3(np.stack([x*34,z*34,x*0+s],1))*(q<1)
    k=max(10,int(r*34)); k=min(k,22); gm=_heap(g0); g=grid(gm,2.2*r,2.2*r,k,k,hf); v,f,u=g.parts[gm]; m=Mesh().add(gm,v,f[(v[f][:,:,1]>-.008).any(1)],u); H=lambda x,z:max(0.,float(hf(np.array([x]),np.array([z]))[0]))
    def tilt(x,z): e=.02; return math.degrees(math.atan((H(x,z-e)-H(x,z+e))/(2*e))),math.degrees(math.atan((H(x+e,z)-H(x-e,z))/(2*e)))
    n=n or int(min(260,70+r*r*620))
    for i in range(n):
        a=R.uniform(0,2*pi); q=r*(math.sqrt(R.random())*.98 if i<n*.75 else R.uniform(.95,1.45)); x,z=q*math.cos(a),q*math.sin(a); tx,tz=tilt(x,z) if q<r else (0,0); mt=mats[R.integers(len(mats))]; j=16 if q<r else 3
        m+=_coin(mt,R.uniform(.0125,.0165),.0024,7,True).rot(np.clip(tx,-50,50)+R.normal(0,j),R.uniform(0,360),np.clip(tz,-50,50)+R.normal(0,j)).move(x,H(x,z)+(.002 if q<r else 0),z)
    if extras:
        for i in range(int(5+r*8)): a=R.uniform(0,2*pi); q=r*R.uniform(.1,1.05); x,z=q*math.cos(a),q*math.sin(a); m+=gem(['ruby','sapphire','emerald','amethyst'][i%4],R.uniform(.010,.018),['brilliant','step','drop'][i%3],i).move(x,H(x,z)+.003,z)
        for i in range(max(1,int(r*5))): a=R.uniform(0,2*pi); q=r*R.uniform(.5,1.12); x,z=q*math.cos(a),q*math.sin(a); m+=_stack(mats[i%len(mats)],int(R.integers(4,10)),i).rot(R.uniform(-4,4),0,R.uniform(-4,4)).move(x,H(x,z)-.004,z)
        A=[(chalice_silver,-62,.25,.62),(bowl_gecko_gold,28,.2,2.4),(crown_small,20,.15,4.3),(necklace_serpent,14,.55,5.3),(statuette_unicorn,34,.45,3.4)]
        for i,(fn,t,q,a) in enumerate(A[:max(1,min(5,int(r*8)))]): x,z=q*r*math.cos(a+s),q*r*math.sin(a+s); tx,tz=tilt(x,z); m+=fn().rot(tx*.6+t*.5,R.uniform(0,360),tz*.6+t*.5).move(x,H(x,z)-.006,z)
    return m
def chest(open=False,slimy=False,w=.78,d=.46,h=.36,seed=0,fill=None,wood='wood_dark',iron='iron_rust'):
    """barrel-lid chest. open=True shows the inside; fill='coins' heaps gold in it"""
    R=rng(seed); m=Mesh(); t=.028; n=3; rz=d/2; ry=.17
    def side(W,D,ang):
        q=Mesh()
        for i in range(n): q+=uvshift(warp(box(wood,W-.004,h/n-.004,t,.005,seg=2),.0015,seed+i+int(ang)),seed+i*3+int(ang)).move(0,.03+(h-.03)*i/n,D-t/2)
        return q.rot(0,ang,0)
    m+=side(w,d/2,0)+side(w,d/2,180)+side(d-.01,w/2,90)+side(d-.01,w/2,270)+box(wood,w-.03,.02,d-.03).move(0,.03,0)
    for x in (-1,1):
        for z in (-1,1): m+=block('wood_dark',.07,.05,.07,.012,x+z*2+seed+5).move(x*(w/2-.05),-.005,z*(d/2-.05))
    lid=Mesh(); a=np.linspace(0,pi,9)                                     # lid: hinge line at y=0,z=-d/2; spans to z=+d/2
    for i in range(8):
        a0,a1=a[i]+.002,a[i+1]-.002; rg=[[(x,math.sin(b)*(ry-o),-math.cos(b)*(rz-o)) for b,o in ((a0,0),(a1,0),(a1,.022),(a0,.022))] for x in np.linspace(-w/2,w/2,3)]; lid+=uvshift(loft(wood,rg),seed+i+30)
    for x in (-1,1):
        P=[(0,0)]+[(math.sin(b)*(ry-.02),-math.cos(b)*(rz-.02)) for b in a]; q=loft(wood,[[(o,y,z) for y,z in P] for o in (-.012,.012)]); lid+=q.move(x*(w/2-.014),0,0)
    b=np.linspace(0,pi,11)
    for x in (-w*.44,-w*.17,w*.17,w*.44):
        W=.042; lid+=loft(iron,[[(x+o,math.sin(c)*(ry+.006),-math.cos(c)*(rz+.006)) for c in b]+[(x+o,math.sin(c)*(ry-.002),-math.cos(c)*(rz-.002)) for c in b[::-1]] for o in (-W/2,W/2)])
        for c in (.35,.9,1.57,2.2,2.8): lid+=stud('iron_cast',.009,.007).rot(90-math.degrees(0),0,0).rot(-0,0,0).map(lambda v,c=c:v@rotmat(-(90-math.degrees(pi-c)),0,0).T).move(x,math.sin(c)*(ry+.006),-math.cos(c)*(rz+.006))
        for z in (-1,1): m+=box(iron,W,h-.03,.008,.002).move(x,.03,z*(d/2+.003)); m+=sum((studz('iron_cast',x,y,z*(d/2+.007),.009,.007,z) for y in (.07,h*.55,h-.04)),Mesh())
    for z in (-1,1): lid+=box(iron,w+.006,.032,.010,.003).move(0,-.012,z*(d/2+.0))
    lid+=box('brass',.075,.09,.012,.004).move(0,-.045,d/2+.009)+torus('brass',.018,.005,8,4).move(0,-.045,d/2+.018)
    m+=box('brass',.12,.12,.012,.005).move(0,h-.135,d/2+.007)+cyl('coal',.011,.002,8).rot(90,0,0).move(0,h-.075,d/2+.0135)+box('coal',.008,.032,.002).move(0,h-.108,d/2+.0135)
    for x in (-1,1): m+=box(iron,.008,.05,.13,.003).move(x*(w/2+.004),h*.55,0)+tube(iron,spline([(x*(w/2+.01),h*.62,-.05),(x*(w/2+.035),h*.54,-.045),(x*(w/2+.040),h*.52,0),(x*(w/2+.035),h*.54,.045),(x*(w/2+.01),h*.62,.05)],9),.008,5)
    if open: q=lid.move(0,0,d/2).rot(-104,0,0).move(0,h+.004,-d/2-.004)
    else: q=lid.move(0,h+.004,0)
    m+=q
    if open and fill:
        W,D=w-2*t-.01,d-2*t-.01; g0=_heap('gold'); y0=h*.66; hf=lambda x,z:y0+.085*np.clip(1-(np.abs(x)/(W/2))**2.4,0,1)*np.clip(1-(np.abs(z)/(D/2))**2.4,0,1)+.010*noise3(np.stack([x*36+seed,z*36,x*0],1)); m+=grid(g0,W,D,12,8,hf)
        for i in range(70): x,z=R.uniform(-.47,.47)*W,R.uniform(-.46,.46)*D; m+=_coin(['gold','gold','silver'][i%3],.0145,.0024,7,True).rot(R.normal(0,18),R.uniform(0,360),R.normal(0,18)).move(x,float(hf(np.array([x]),np.array([z]))[0])+.001,z)
        for i in range(6): x,z=R.uniform(-.4,.4)*W,R.uniform(-.38,.38)*D; m+=gem(['ruby','sapphire','emerald'][i%3],.015,['step','brilliant','drop'][i%3],i).move(x,float(hf(np.array([x]),np.array([z]))[0])+.002,z)
        m+=pearls(.30,.0055,seed).move(-.12,y0+.075,.05)
    elif open: m+=grid('cloth_red_velvet',w-.06,d-.06,8,6,lambda x,z:.055+.012*noise3(np.stack([x*14,z*14,x*0+seed],1)))
    if slimy:
        T=h+ry if not open else h
        for i in range(9): x,z=R.uniform(-.42,.42)*w,R.uniform(-.40,.40)*d; y=h+.002+ry*math.sqrt(max(0,1-(z/rz)**2)) if not open else 0; m+=moss_lump(R.uniform(.14,.30),R.uniform(.12,.22),.022,i+seed,'algae').map(lambda v:np.stack([v[:,0],v[:,1]*1.0,v[:,2]],1)).move(x,y-.006,z) if not open else moss_lump(.25,.2,.02,i,'algae').move(x*1.5,0,z*2)
        for i in range(5): x=-.36*w+.18*w*i; m+=card('algae_hang',.17,.26).move(0,-.26,0).move(x,h+.03,d/2+.018+.004*(i%2))
        m+=quad('decal_slime',(-w*.4,.04,d/2+.013),(w*.4,.04,d/2+.013),(w*.4,h,d/2+.013),(-w*.4,h,d/2+.013),uv='fit')+decal('decal_slime',w*1.6,d*1.9,.006)
    return m
def pearls(L=.3,r=.005,seed=0,mat='eggshell'):
    """loose string of pearls lying in a curl"""
    R=rng(seed); n=int(L/(r*2)); a=np.linspace(0,4.6,n); q=.06*(1+.22*np.sin(a*2.3+seed)); m=Mesh()
    for i in range(n): m+=sphere(mat,r,5,4).move(q[i]*math.cos(a[i]),0,q[i]*math.sin(a[i])*.8)
    return m
# =============================================================================== PROPS
@prop('chest_small',col='box',mass=5,sound='wood')
def chest_small(): return chest(False,False,.40,.26,.19,3,None,'wood_fancy','brass').scale(1,.86,1)
@prop('coin_gold',col='cyl',mass=.02,sound='metal')
def coin_gold(): return _coin('gold',.016,.0026,12)
@prop('coin_silver',col='cyl',mass=.02,sound='metal')
def coin_silver(): return _coin('silver',.0145,.0024,12)
@prop('coin_copper',col='cyl',mass=.02,sound='metal')
def coin_copper(): return _coin('copper',.0135,.0024,10)
@prop('gem_ruby',col='ball',mass=.03,sound='glass')
def gem_ruby(): return gem('ruby',.017,'step',1)
@prop('gem_sapphire',col='ball',mass=.03,sound='glass')
def gem_sapphire(): return gem('sapphire',.016,'brilliant',2)
@prop('gem_emerald',col='ball',mass=.03,sound='glass')
def gem_emerald(): return gem('emerald',.016,'drop',3)
@prop('ring_silver',col='cyl',mass=.02,sound='metal')
def ring_silver():
    return ground(torus('silver',.0115,.0022,16,6,'y')+lathe('silver',[(.003,0),(.0055,.002),(.0062,.005),(.0050,.0055)],8).rot(0,0,-90).move(.0125,0,0)+gem('sapphire',.0048,'brilliant',0).move(0,-.004,0).rot(0,0,-90).move(.0175,0,0))
def _cup(mat,h,r,foot,stem,seg=18,knop=.4,lip=1.03):
    """turned goblet with a hollow bowl"""
    b=h*.46; return lathe(mat,[(0,.003),(foot*.9,0),(foot,.004),(foot*.97,.009),(foot*.6,.016),(stem*1.3,.030),(stem,h*knop*.55),(stem*1.25,h*knop*.72),(stem*2.1,h*knop*.86),(stem*1.2,h*knop),(stem*1.15,b-.012),(r*.52,b),(r*.86,b+h*.10),(r,b+h*.26),(r*.96,h*.94),(r*lip,h),(r*lip*.95,h),(r*.90,h*.93),(r*.92,b+h*.26),(r*.78,b+h*.11),(r*.4,b+.012),(0,b+.008)],seg)
@prop('chalice_silver',col='cyl',mass=.6,sound='metal')
def chalice_silver():
    m=_cup('silver',.17,.044,.040,.0075)
    for i in range(6): a=i*pi/3; m+=sphere('silver',.0045,6,4).move(math.cos(a)*.0445,.118,math.sin(a)*.0445)
    return m+torus('silver',.0440,.0016,18,4,'y').move(0,.128,0)+torus('silver',.0435,.0016,18,4,'y').move(0,.110,0)
@prop('chalice_platinum',col='cyl',mass=1.1,sound='metal')
def chalice_platinum():
    """HERO loot: tall platinum chalice, sapphires round the bowl, twin serpent-vine handles"""
    P='platinum'; h=.27; m=_cup(P,h,.066,.060,.010,24,.42)
    m+=lathe(P,[(.0605,.0),(.066,.003),(.0655,.010),(.060,.012)],24)+torus(P,.0665,.0024,24,5,'y').move(0,h-.026,0)+torus(P,.0665,.0024,24,5,'y').move(0,h*.60,0)
    for i in range(8):
        a=i*pi/4; c,s=math.cos(a),math.sin(a); m+=lathe('gold',[(.0098,0),(.0112,.003),(.0088,.0048)],10).rot(90,0,0).rot(0,90-math.degrees(a),0).move(c*.0655,h*.76,s*.0655)+sphere(_g('sapphire'),.0088,8,6).scale(1,1,.72).move(0,-.0088,0).rot(0,90-math.degrees(a),0).move(c*.0690,h*.76,s*.0690)
        b=a+pi/8; c,s=math.cos(b),math.sin(b); m+=tube(P,spline([(c*.030,h*.475,s*.030),(c*.056,h*.52,s*.056),(c*.069,h*.60,s*.069),(c*.0685,h*.69,s*.0685)],7),[.0030,.0042,.0046,.004,.0034,.0028,.0012],5)+sphere(P,.0040,6,4).move(c*.0695,h*.70,s*.0695)
        m+=sphere(_g('sapphire'),.0045,6,5).move(math.cos(b)*.050,.0085,math.sin(b)*.050)
    for s in (-1,1): m+=tube(P,spline([(s*.066,h*.88,0),(s*.098,h*.93,0),(s*.112,h*.78,0),(s*.092,h*.62,0),(s*.060,h*.535,0),(s*.050,h*.57,0)],15),np.interp(np.arange(15),[0,2,8,12,14],[.0070,.0052,.0048,.0040,.0014]),7)+sphere(_g('sapphire'),.0024,5,4).move(s*.074,h*.905,.0055)
    return m
@prop('bowl_gecko_gold',col='cyl',mass=.9,sound='metal')
def bowl_gecko_gold():
    """gold bowl with three geckos climbing over the rim"""
    m=lathe('gold',[(0,.003),(.040,0),(.043,.004),(.036,.010),(.062,.022),(.088,.048),(.098,.074),(.102,.078),(.095,.079),(.084,.052),(.058,.027),(0,.017)],22)
    def geck():
        q=tube('gold',spline([(0,-.052,.004),(.008,-.040,.004),(-.004,-.024,.0045),(0,-.008,.005),(0,.012,.005),(0,.026,.0055),(0,.034,.0045)],15),np.interp(np.arange(15),[0,4,7,10,12,13,14],[.0008,.0030,.0062,.0060,.0048,.0062,.0022]),6,flat=.75)
        for s in (-1,1):
            for y,d in ((.012,1),(-.010,-1)): q+=tube('gold',[(s*.004,y,.004),(s*.013,y+d*.004,.006),(s*.018,y+d*.012,.002)],[.0022,.0018,.0016],4); q+=sphere('gold',.0030,5,3).scale(1.2,1.2,.5).move(s*.018,y+d*.013,.0005)
            q+=sphere(_g('emerald'),.0014,4,3).move(s*.0036,.028,.0085)
        return q
    g=geck().rot(28,0,0).move(0,.054,.092)
    for i in range(3): m+=g.rot(0,i*120+15,0)
    return m
@prop('necklace_serpent',col='box',mass=.3,sound='metal')
def necklace_serpent():
    """gold snake biting its tail, ruby eyes, drop pendant, lying flat"""
    n=56; a=np.linspace(.18,2*pi-.10,n); x=np.sin(a)*.074; z=np.cos(a)*.086+.006*np.cos(a*7); y=.005+.0016*np.sin(a*9); r=np.interp(np.linspace(0,1,n),[0,.1,.5,.9,1],[.0016,.0034,.0050,.0044,.0040])*(1+.10*np.cos(np.arange(n)*pi)); m=tube('gold',np.stack([x,y,z],1),r,6)
    e=np.array([x[-1],.005,z[-1]]); m+=loft('gold',[[(o,math.sin(b)*h,math.cos(b)*w) for b in np.arange(6)*pi/3] for o,w,h in ((0,.004,.004),(.006,.0075,.0052),(.012,.0070,.0046),(.018,.0035,.0028))]).rot(0,8,0).move(*e)+gem('ruby',.010,'drop',1).scale(1,.8,1).move(.004,.001,.101)+torus('gold',.004,.0012,8,4,'y').move(.004,.004,.092)
    for s in (-1,1): m+=sphere(_g('ruby'),.0012,4,3).move(e[0]+.010,.0082,e[2]+s*.0042)
    return m
@prop('bracelet',col='cyl',mass=.15,sound='metal')
def bracelet():
    m=lathe('electrum',[(.0325,0),(.0345,.001),(.0350,.007),(.0345,.013),(.0325,.014),(.0318,.007),(.0325,0)],20)
    for i in range(6): a=i*pi/3; m+=sphere(_g(['amethyst','sapphire'][i%2]),.0042,6,5).move(math.cos(a)*.0345,.0028,math.sin(a)*.0345)
    return m
@prop('pouch_coins',col='hull',mass=1.2,sound='metal')
def pouch_coins():
    from props.dungeon import pouch
    m=pouch().rot(0,0,68).map(lambda v:v*[1,1,1]); m=ground(m).move(.02,0,0); R=rng(2)
    for i in range(11): m+=_coin(['gold','silver','gold'][i%3],.014,.0024,8,True).rot(R.uniform(-9,9),0,R.uniform(-9,9)).move(-.115+R.uniform(-.05,.035),.002*(i%4),R.uniform(-.045,.045))
    return m+gem('ruby',.009,'step',2).move(-.10,.004,.03)
@lru_cache(None)
def _unicorn():
    """rearing unicorn, unit height 1, on nothing"""
    B=rotmat(0,0,34)
    def f(p):
        g=p.copy(); d=sd_ellipsoid((p-[0,.42,0])@B,(0,0,0),(.185,.095,.082)); d=smin(d,sd_ellipsoid(p,(-.105,.335,0),(.105,.105,.085)),.05)                        # barrel, haunch
        d=smin(d,sd_capsule(p,(.105,.50,0),(.175,.70,0),.070,.045),.05); d=smin(d,sd_capsule(p,(.175,.715,0),(.275,.655,0),.042,.024),.025)                       # neck, head
        q=p.copy(); q[:,2]=np.abs(q[:,2]); d=smin(d,sd_capsule(q,(.165,.75,.018),(.158,.785,.024),.012,.004),.008)
        for (a,b,c,e),z in (((-.12,.30),(-.055,.175),(-.115,.085),(-.095,.012)),.052),:
            P=[(*a,z),(*b,z),(*c,z),(*e,z)]; r=(.058,.032,.018,.021)
            for i in range(3): d=smin(d,sd_capsule(q,P[i],P[i+1],r[i],r[i+1]),.018)
        for z,P in ((1,((.12,.46),(.235,.42),(.265,.32),(.225,.29))),(-1,((.12,.47),(.245,.50),(.315,.42),(.285,.375)))):
            r=(.044,.024,.015,.017)
            for i in range(3): d=smin(d,sd_capsule(p,(*P[i],z*.045),(*P[i+1],z*.042),r[i],r[i+1]),.016)
        return d
    return sculpt('silver',f,(-.26,0,-.13),(.35,.82,.13),.0165,900)
@prop('statuette_unicorn',col='box',mass=1.4,sound='metal')
def statuette_unicorn():
    """rearing silver unicorn on a turned marble foot, .24 high"""
    s=.235; m=_unicorn(); m+=tube('gold',[(.205,.735,0),(.245,.835,0),(.285,.935,0)],[.013,.008,.001],6)
    for i in range(7): t=i/6; x,y=.128-.085*t+.01*math.sin(i*2),.775-.33*t; m+=tube('platinum',spline([(x+.045,y+.008,0),(x-.005,y+.012,.012*(-1)**i),(x-.045,y-.045,.022*(-1)**i),(x-.040,y-.09,.012*(-1)**i)],6),[.016,.018,.017,.013,.008,.002],5)
    for i in range(3): m+=tube('platinum',spline([(-.185,.375,0),(-.245,.40,.01*(i-1)),(-.285,.29,.03*(i-1)),(-.255,.14+.03*i,.04*(i-1)),(-.29,.07+.03*i,.03*(i-1))],9),[.014,.018,.021,.021,.019,.016,.012,.007,.001],5)
    m=m.scale(s).move(-.004,.028,0); return m+lathe('obsidian',[(0,0),(.052,0),(.054,.004),(.050,.010),(.046,.014),(.048,.020),(.046,.0275),(0,.0285)],18)+torus('silver',.0475,.0018,18,4,'y').move(0,.0145,0)
@prop('nugget_gold',col='ball',mass=.4,sound='metal')
def nugget_gold(): return ground(rock('gold',.024,8,90,.75,.75))
@prop('crown_small',col='cyl',mass=.5,sound='metal')
def crown_small():
    """gnome-size crown with a velvet cap"""
    r=.058; n=40; a=np.arange(n+1)/n*2*pi; top=.030+.024*np.abs(np.cos(a*4))**1.5; o=.0028; fl=1+.16*top/.054
    rg=[np.stack([np.cos(a[:-1])*r*k,a[:-1]*0+y if np.isscalar(y) else y[:-1],np.sin(a[:-1])*r*k],1) for k,y in ((1.0,0),(1.06,.0),(1.075,.010))]; A=[np.stack([np.cos(a)*r*1.04,a*0,np.sin(a)*r*1.04],1),np.stack([np.cos(a)*r*1.075,a*0+.006,np.sin(a)*r*1.075],1),np.stack([np.cos(a)*r*1.05,a*0+.014,np.sin(a)*r*1.05],1),np.stack([np.cos(a)*r*fl*1.05,top,np.sin(a)*r*fl*1.05],1)]
    B=[np.stack([q[:,0]*.955,q[:,1],q[:,2]*.955],1) for q in A[::-1]]; m=loft('gold',np.array(A+B),False); v,f,u=m.parts['gold']; T=v[f]; m=m if np.einsum('ij,ij->i',T[:,0]*[1,0,1],np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))[:n*4].sum()>0 else m.flip()
    for i in range(8):
        b=i*pi/4; c,s=math.cos(b),math.sin(b); m+=sphere('gold',.0050,6,5).move(c*r*1.215,.0515,s*r*1.215); m+=sphere(_g(['ruby','sapphire'][i%2]),.0055,7,5).scale(1,1,1).move(c*r*1.075,.0165,s*r*1.075)
    return m+lathe('cloth_red_velvet',[(r*1.0,.012),(r*1.03,.032),(r*.86,.050),(r*.45,.058),(0,.054)],14).jitter(.003,40,2)+lathe('fur_wool',[(r*1.02,-.001),(r*1.12,.001),(r*1.13,.007),(r*1.05,.009)],18)
@prop('mirror_hand',col='box',mass=.5,sound='glass',brk='glass_clear')
def mirror_hand():
    """silver hand mirror lying face up, vine frame"""
    a=np.linspace(0,2*pi,21)[:-1]; m=loop('silver',np.stack([.060+np.cos(a)*.060,a*0+.007,np.sin(a)*.070],1),.0072,6,(0,1,0))
    V=np.vstack([[.060,.0095,0],np.stack([.060+np.cos(a)*.057,a*0+.0085,np.sin(a)*.067],1)]); m.add('mirror_haunted',V,[[0,(i+1)%20+1,i+1] for i in range(20)],np.stack([.5+(V[:,0]-.060)/.125,.5-V[:,2]/.145],1)); W=V*[1,0,1]+[0,.002,0]; m.add('silver',W,[[0,i+1,(i+1)%20+1] for i in range(20)],W[:,[0,2]]/.4)
    m+=tube('silver',spline([(-.002,.007,0),(-.020,.007,0),(-.060,.008,0),(-.100,.008,0),(-.118,.007,0)],10),[.013,.0085,.0062,.0070,.0080,.0082,.0078,.0066,.0085,.0040],7)+torus('silver',.0085,.0028,9,5,'y').move(-.125,.007,0)
    for i in range(10): b=i*2*pi/10+.3; m+=sphere('silver',.0050,5,4).scale(1,.7,1).move(.060+math.cos(b)*.0665,.008,math.sin(b)*.0765)
    return m+sphere(_g('amethyst'),.0052,6,5).move(-.006,.010,0)
@prop('horn_hunting',col='box',mass=.6,sound='wood',float=True)
def horn_hunting():
    P=spline([(-.17,0,.050),(-.10,0,-.005),(0,0,-.030),(.10,0,-.010),(.165,0,.045),(.185,0,.085)],18); r=np.interp(np.arange(18),[0,2,17],[.0055,.0070,.0360]); m=tube('horn',P,r,10,False); d=(P[-1]-P[-2]); d/=np.linalg.norm(d); m+=tube('coal',[P[-1]-d*.055,P[-1]-d*.001],[.017,.0335],10,False).flip()
    for i,w in ((2,.012),(9,.013),(16,.016)): q=(P[i]-P[i-1]); q/=np.linalg.norm(q); m+=tube('brass',[P[i]-q*w/2,P[i]-q*w*.2,P[i]+q*w*.2,P[i]+q*w/2],[r[i]*1.02,r[i]*1.09,r[i]*1.09,r[i]*1.04],10,False)
    m+=tube('brass',[P[0]-(P[1]-P[0])*.8,P[0]],[.0095,.0058],8)
    for i in (2,9): m+=torus('brass',.0065,.0014,7,4).move(P[i][0],r[i]+.006,P[i][2])
    return ground(m+tube('leather_old',spline([(P[2][0],r[2]+.004,P[2][2]),(-.10,.006,.07),(-.02,.004,.105),(.05,.005,.06),(P[9][0],r[9]+.004,P[9][2])],14),.0032,4))
@prop('box_silver',col='box',mass=.9,sound='metal')
def box_silver():
    """engraved casket on ball feet"""
    m=box('silver',.150,.052,.100,.004).move(0,.012,0)+box('silver',.158,.007,.108,.003).move(0,.062,0); rg=[[(x*k,.069+y,z*k) for x,z in ((-.077,-.052),(.077,-.052),(.077,.052),(-.077,.052))] for k,y in ((1,0),(.94,.010),(.74,.019),(.70,.023))]; m+=loft('silver',rg)+sphere(_g('amethyst'),.0095,8,6).scale(1,.8,1).move(0,.091,0)+torus('silver',.0095,.0018,10,4,'y').move(0,.0935,0)
    for x in (-1,1):
        for z in (-1,1): m+=sphere('silver',.008,7,5).move(x*.066,-.001,z*.042)
        m+=skewer_ring(x)
    for z in (-1,1):
        for x in (-.048,0,.048): m+=torus('silver',.0145,.0013,12,4).move(x,.038,z*.0505)+stud('silver',.0050,.003,6).rot(90*z,0,0).move(x,.038,z*.0500)
    return m+box('gold',.016,.020,.004,.0015).move(0,.052,.0525)
def skewer_ring(x): return torus('silver',.013,.0020,10,4,'x').move(x*.0785,.036,0)+sphere('silver',.0035,5,4).move(x*.077,.046,0)
@prop('star_brass',col='cyl',mass=.3,sound='metal')
def star_brass():
    """eight-pointed brass star with a rivet and faded blue enamel"""
    V=[(0,.012,0)]; n=8
    for i in range(16): a=i*pi/8; r=.062 if i%4==0 else .050 if i%2==0 else .021; V.append((math.sin(a)*r,.003,math.cos(a)*r))
    V=np.array(V); F=[[0,i+1,(i+1)%16+1] for i in range(16)]; T=V[np.array(F)]; m=Mesh().add('brass',T.reshape(-1,3),np.arange(48).reshape(-1,3),T.reshape(-1,3)[:,[0,2]]*2/tile('brass')); W=V*[1,0,1]; W2=np.array([[a,b,c] for a,b,c in W]); m.add('brass',W2,[f[::-1] for f in F],W[:,[0,2]]*2/tile('brass')); E=[]
    for i in range(16): j=(i+1)%16; q=[W[i+1],W[j+1],V[j+1],V[i+1]]; m.add('brass',q,[[0,1,2],[0,2,3]],[(0,0),(.05,0),(.05,.01),(0,.01)])
    return ground(m+lathe('ceramic_blue',[(.0150,.0),(.0140,.0045),(.006,.0068),(0,.0072)],12).move(0,.0088,0)+torus('brass',.0148,.0018,14,4,'y').move(0,.0105,0))
def _key(L=.085,seed=0,mat='iron_rust'):
    m=torus(mat,.0135,.0030,12,5,'y').scale(1.15,1,1).move(-L*.5,.0035,0)+rod(mat,(-L*.5+.014,.0035,0),(L*.5,.0035,0),.0030,6)+torus(mat,.0040,.0018,8,4,'x').move(-L*.5+.020,.0035,0)+sphere(mat,.0036,6,4).move(L*.5,-.0001,0)
    for i,(x,d) in enumerate(((.42,.015),(.30,.011+.004*(seed%2)))): m+=box(mat,.0065,.0042,d,.0008).move(L*x,.0014,d/2+.001)
    return m+box(mat,.017,.0042,.0045,.0008).move(L*.36,.0014,.0055)
@prop('key_iron',col='box',mass=.12,sound='metal')
def key_iron(): return ground(_key(.105,1).scale(1.15))
@prop('key_ring',col='box',mass=.35,sound='metal')
def key_ring():
    m=torus('iron_cast',.038,.0030,18,5,'y').move(0,.0045,0); 
    for i,(a,L,mt) in enumerate(((10,.085,'iron_rust'),(48,.072,'brass'),(84,.095,'iron_rust'),(122,.066,'iron_cast'),(160,.078,'brass'))): m+=_key(L,i,mt).move(L*.5+.012,0,0).rot(0,a-85,3).move(math.cos(math.radians(a-85))*.030,.002+.0012*i,-math.sin(math.radians(a-85))*.030)
    return ground(m)
