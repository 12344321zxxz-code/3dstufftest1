"""Little things only the heretic gnomes own (zone gnomes). Props start with gn_. Base y=0, front +z"""
from functools import lru_cache
from holelib import *
from props._home import *
from props import _kit as KT
# ------------------------------------------------------------------ stump idols: whittled copies of the thing in room 60
@lru_cache(None)
def _idol(mat='wood_dark',tris=520,wip=False,seed=0):
    g=R(seed+3); an=[.5+i*1.257+g.uniform(-.2,.2) for i in range(5)]; w=g.uniform(.92,1.1)
    def f(p):
        x,y,q=p.T; x=x/w; th=np.arctan2(x,q); rr=np.hypot(x,q); fl=sum(np.exp(-((((th-a+np.pi)%(2*np.pi))-np.pi)/.27)**2) for a in an); yy=np.maximum(y,0)
        d=(rr-(.038+.016*np.exp(-yy*40)+.024*fl*np.exp(-yy*46)+.003*np.sin(3*th+seed)))*.8-.0014*np.abs(np.sin(th*10+y*30))*(q<.02)
        d=smax(d,y-.112-.16*x,.004); d=smax(d,-np.maximum(rr-.026,.102+.16*x-y),.003); s=np.stack([np.abs(x),y,q],1)
        d=smin(d,sd_capsule(s,(.006,.090,.040),(.026,.096,.032),.006,.004),.005); d=smin(d,sd_capsule(p,(0,.076,.036),(0,.062,.052),.005,.008),.005)
        d=smax(d,-sd_ellipsoid(s,(.0155,.079,.045),(.0085,.0095,.012)),.003); m=y-(.034+7.*x*x); d=smax(d,-(np.hypot(np.maximum(np.abs(x)-.020,0),m)-.0065+np.maximum(.018-q,0)),.003)
        if wip: d=np.minimum(d,sd_box(p,(0,.029,-.004),(.050,.029,.048),.002)); d=np.minimum(d,np.maximum(sd_box(p,(0,.06,-.03),(.046,.06,.018),.002),y-.10))
        return np.maximum(d,-y)
    from props._carve import carve
    k=10.; m=carve(mat,lambda p:f(p/k)*k,(-.9,-.02,-.9),(.9,1.35,.9),.042,tris,uv=False).scale(1/k); lo,_=m.bounds(); return m.move(0,-lo[1],0).boxuv()
ID=dict(col='hull',mass=.4,sound='wood',float=True)
@prop('gn_idol',**ID)
def gn_idol(): return _idol('wood_dark',520,False,1)
@prop('gn_idol_pale',**ID)
def gn_idol_pale(): return _idol('wood_rough',520,False,4)
@prop('gn_idol_black',**ID)
def gn_idol_black(): return _idol('bark_black',520,False,7)
@prop('gn_idol_wip',**ID)
def gn_idol_wip(): return _idol('wood_rough',520,True,2)
# ------------------------------------------------------------------ twig crown, slippers, tin plate, paint, crossbow, peg figures
@prop('gn_crown',col='cyl',mass=.15,sound='foliage')
def gn_crown():
    g=R(5); m=Mesh(); a=np.linspace(0,2*math.pi,21)
    for k in range(3): r=.082+.006*np.sin(a*3+k*2.1); m+=tube('bark_oak',np.stack([r*np.cos(a),.020+.010*np.sin(a*2+k*2.1),r*np.sin(a)],1),.0050-.0006*k,5,cap=False)
    for i in range(11):
        b=i/11*6.283+g.uniform(-.15,.15); c,s=math.cos(b),math.sin(b); L=g.uniform(.05,.11); o=g.uniform(.0,.03); m+=tube('bark_oak' if i%3 else 'bark_black',[(c*.082,.012,s*.082),(c*(.086+o*.4),.02+L*.5,s*(.086+o*.4)),(c*(.084+o),.02+L,s*(.084+o))],[.0042,.0032,.0012],4)
        if i%4==1: m+=sphere('wax_red',.0075,7,5).move(c*.092,.026,s*.092)
        if i%3==0: m+=card('leaf_branch_autumn',.055,.055).rot(-30,math.degrees(math.atan2(c,s)),g.uniform(-40,40)).move(c*.088,.018,s*.088)
    return m
@lru_cache(None)
def _slipper(mat,pom):
    def f(p):
        d=smin(sd_ellipsoid(p,(0,.020,.030),(.033,.024,.054)),sd_capsule(p,(0,.020,-.008),(0,.021,-.052),.026,.022),.012); d=smin(d,sd_capsule(p,(0,.026,.070),(0,.050,.094),.013,.006),.012)
        d=smax(d,-sd_ellipsoid(p,(0,.052,-.030),(.019,.036,.036)),.004); return np.maximum(d,.002-p[:,1])
    return KT.sculpt(mat,f,(-.04,0,-.085),(.04,.065,.105),.0045,190)+lump(pom,.012,.012,.012,7,5,2,.2).move(0,.050,.092)+lathe('leather_old',[(0,.0),(1,.0),(1,.004),(0,.004)],12).scale(.032,1,.070).move(0,.0,.0)
SL=dict(col='box',mass=.12,sound='cloth')
@prop('gn_slipper_red',**SL)
def gn_slipper_red(): return _slipper('cloth_red_felt','fur_wool')
@prop('gn_slipper_green',**SL)
def gn_slipper_green(): return _slipper('cloth_green','cloth_mustard')
@prop('gn_slipper_blue',**SL)
def gn_slipper_blue(): return _slipper('cloth_blue','cloth_red_felt')
@prop('gn_plate',col='cyl',mass=.3,sound='metal')
def gn_plate(): return lathe('tin',[(0,.004),(.058,.003),(.062,0),(.068,.002),(.082,.012),(.102,.016),(.104,.019),(.100,.0195),(.081,.0155),(.066,.0060),(0,.0065)],18).map(lambda v:v+np.stack([v[:,0]*0,.0022*np.sin(np.arctan2(v[:,0],v[:,2])*3)*(np.hypot(v[:,0],v[:,2])>.07),v[:,0]*0],1))
def _paint(fill,seed):
    g=R(seed); m=lathe('clay_pot',[(0,.004),(.030,.0),(.046,.010),(.060,.032),(.061,.036),(.055,.036),(.042,.014),(0,.010)],14).jitter(.0025,25,seed)+lathe(fill,[(.0525,.0275),(.034,.0255),(.016,.0285),(0,.026)],12)+lump(fill,.014,.006,.010,7,5,seed).move(.058,.030,.004)
    for i in range(6): a=g.uniform(-.0045,.0045,2); m+=tube('straw',[(-.030+.0,.030,.0+a[0]),(-.055,.043+a[1],a[0]*1.2)],[.0014,.0018],3)
    return m+tube('bark_oak',[(-.050,.040,0),(-.10,.066,.004),(-.150,.090,.0)],[.005,.0045,.0035],5)+tube('rope',[(-.050,.040,0),(-.062,.046,0)],.0062,5)
PB=dict(col='cyl',mass=.3,sound='ceramic',brk='clay_pot')
@prop('gn_paint_green',**PB)
def gn_paint_green(): return _paint('moss',1)
@prop('gn_paint_red',**PB)
def gn_paint_red(): return _paint('wax_red',2)
@prop('gn_paint_white',**PB)
def gn_paint_white(): return _paint('sand_white',3)
@prop('gn_paint_mud',**PB)
def gn_paint_mud(): return _paint('mud_floor',4)
@prop('gn_crossbow',col='box',mass=1.4,sound='wood')
def gn_crossbow():
    """gnome crossbow lying flat, bow towards -z, .42 long"""
    m=beam('wood_fancy',(0,.026,.10),(0,.026,-.20),.036,.030,.008)+rs(cut('wood_fancy',[(0,-.012),(.10,-.014),(.125,-.030),(.135,.020),(.11,.026),(0,.018)],.026,.006),R(3)).rot(0,-90,0).move(0,.026,.095)
    m+=sweep('steel',spline([(-.195,.034,-.105),(-.12,.036,-.150),(0,.038,-.182),(.12,.036,-.150),(.195,.034,-.105)],13),rrect(.022,.007,.002),np.interp(np.abs(np.linspace(-1,1,13)),[0,1],[1.15,.6]),(0,1,0))
    m+=tube('rope',[(-.192,.036,-.106),(0,.046,-.012),(.192,.036,-.106)],.0022,4,cap=False)+lathe('brass',[(0,0),(.012,0),(.012,.014),(0,.014)],8).rot(0,0,90).move(.007,.045,-.010)+tube('iron_cast',spline([(0,.014,.0),(0,-.012,.012),(0,-.016,.05)],5),.0035,5)
    for q in(-.165,-.195): m+=ring('rope',.026,.0035,8,4,axis='z').move(0,.030,q)
    m+=ring('iron_cast',.028,.004,10,5,axis='y').scale(1,1,.8).move(0,.030,-.225)+tube('wood_plank',[(0,.0445,-.02),(0,.0445,-.19)],.0035,5)+lathe('steel',[(.006,0),(0,.026)],5).rot(-90,0,0).move(0,.0445,-.19); lo,_=m.bounds(); return m.move(0,-lo[1],0)
def _peg(body,hat): return lathe(body,[(0,0),(.0135,0),(.0155,.004),(.0110,.020),(.0070,.031)],9)+sphere('wood_plank',.0085,8,5).move(0,.027,0)+lathe('fur_wool',[(0,.020),(.008,.028),(.0075,.036)],6).move(0,0,.0045)+lathe(hat,[(0,.038),(.0115,.037),(.0070,.050),(0,.070)],9)
PG=dict(col='cyl',mass=.05,sound='wood')
@prop('gn_peg_red',**PG)
def gn_peg_red(): return _peg('cloth_green','cloth_red_felt').scale(1.25)
@prop('gn_peg_black',**PG)
def gn_peg_black(): return _peg('coal','cloth_purple_felt').scale(1.25)
@prop('gn_ember_rock',col='ball',mass=.5,sound='stone')
def gn_ember_rock(): return KT.ground(KT.rock('ember',.045,3,60,.8,.4))
# ------------------------------------------------------------------ static
def shroud(L=1.32,W=.62,seed=0):
    """someone small under a linen sheet, tied three times. lies along x, head -x"""
    prof=lambda x:np.interp(x/L,[-.56,-.47,-.40,-.31,-.22,-.05,.10,.30,.42,.475,.53],[0,.13,.165,.115,.20,.225,.165,.12,.10,.155,0]); wid=lambda x:np.interp(x/L,[-.55,-.42,-.30,-.20,.05,.30,.5],[.07,.10,.11,.21,.20,.13,.10])
    tie=[-.29,.0,.30]
    def hf(x,q):
        h=prof(x)*(1-.16*sum(np.exp(-((x/L-t)/.030)**2) for t in tie)); w=wid(x); t=np.clip((np.abs(q)-w*.35)/(w*.95),0,1); y=h*(1-t*t*(3-2*t)); e=np.clip((np.abs(q)-w)/.12,0,1); n=noise3(np.stack([x*9+seed,q*3,x*0],1))
        return .010+y+.030*np.clip(n,0,1)*e*np.clip(1-np.abs(x)/(L*.62),0,1)+.007*np.sin(x*46+q*9+2*n)*np.clip(y/.05,0,1)
    m=grid('cloth_linen',L*1.22,W*1.35,40,22,hf).map(lambda v:v+np.stack([.03*noise3(v*5+3)*(np.abs(v[:,0])>L*.5),v[:,1]*0,.035*noise3(v*6+9)*(np.abs(v[:,2])>W*.5)],1))
    for t in tie: x=t*L; q=np.linspace(-wid(x)*1.25,wid(x)*1.25,11); m+=tube('rope',np.stack([x+q*0+.012*np.sin(q*20),hf(q*0+x,q)+.006,q],1),.008,5)
    return m
def rod_fishing(L=1.7,seed=0):
    """rod standing along +y, line wound round it, little float"""
    g=R(seed); q=np.linspace(0,1,9); P=np.stack([.05*L*q**3+.004*np.sin(q*9+seed),L*q,.02*np.sin(q*4+seed)],1); a=np.linspace(0,9*math.pi,46); k=np.linspace(.28,.93,46); r=np.interp(k,[0,1],[.013,.004])+.004
    m=limb('bark_pale',P,np.interp(q,[0,.12,1],[.014,.013,.003]),6)+tube('cloth_red_felt',[(0,.10*L,0),(0,.20*L,0)],.0165,7)+tube('rope',np.stack([np.interp(k,q,P[:,0])+r*np.cos(a),k*L,np.interp(k,q,P[:,2])+r*np.sin(a)],1),.0014,3,cap=False)
    e=P[-1]; return m+tube('rope',[e,e+[.03,-.18,.01],e+[.035,-.40,.0]],.0013,3,cap=False)+lathe('enamel_red',[(0,-.03),(.014,-.01),(.012,.006),(0,.022)],7).move(*(e+[.035,-.42,0]))
