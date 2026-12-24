"""KIT doors. Movable leaves .87 x 1.95, base y=0, width along x, hinge side = -x, front = +z. Both faces are finished."""
from props._kit import *
import importlib
W,H=.87,1.95
def _planks(mat,n=5,t=.05,seed=0,w=W,h=H,b=.007,top=None):
    """vertical planks of slightly different width, depth and length. top(x)->height"""
    R=rng(seed); e=np.linspace(-w/2,w/2,n+1); e[1:-1]+=R.uniform(-.014,.014,n-1); m=Mesh()
    for i in range(n):
        x=(e[i]+e[i+1])/2; q=uvshift(box(mat,e[i+1]-e[i]-.003,h-R.uniform(.004,.016),t*R.uniform(.9,1.05),bevel=b,seg=1),seed*9+i); q=q.move(x,R.uniform(.003,.012),R.uniform(-.003,.003))
        if top: q=q.map(lambda v:np.stack([v[:,0],np.where(v[:,1]>h*.6,v[:,1]-h+top(v[:,0]),v[:,1]),v[:,2]],1))
        m+=q
    return m
def _strap(y,z,s=1,L=.66,seed=0,mat='iron_rust',x0=-W/2+.005,w=.062):
    """hinge strap with a spear end, on face z (s=+1 front)"""
    P=[(0,-w/2),(L*.78,-w*.36),(L*.80,-w*.62),(L*.88,-w*.60),(L,0),(L*.88,w*.60),(L*.80,w*.62),(L*.78,w*.36),(0,w/2)]; m=prism(mat,P,.007).rot(90,0,0).map(lambda v:v*[1,1,1]); lo,hi=m.bounds(); m=m.move(x0,y,z-lo[2]*1 if s>0 else z-hi[2]); R=rng(seed)
    for u in (.06,.24,.42,.60,.74,.88): m+=studz('iron_cast',x0+L*u,y+R.uniform(-.003,.003),z+s*.007,.0125,.010,s)
    return uvshift(m,seed)
def _ring(x,y,z,s=1,mat='iron_cast',r=.052):
    m=lathe(mat,[(.044,0),(.043,.006),(.030,.010),(.016,.014),(0,.016)],8).rot(90*s,0,0).move(x,y,z); m+=torus(mat,r,.0075,12,5).rot(7*s,0,0).move(x,y-r*.92,z+s*.022); return m+tube(mat,[(x-.014,y,z+s*.004),(x-.010,y+.004,z+s*.028),(x+.010,y+.004,z+s*.028),(x+.014,y,z+s*.004)],.006,5)
def _lock(x,y,z,s=1,mat='iron_rust'):
    m=warp(box(mat,.095,.15,.012,bevel=.004),.0015,3).move(x,y,z+s*.006); m+=cyl('coal',.009,.0015,8).rot(90*s,0,0).move(x,y+.082,z+s*.0125)+box('coal',.007,.028,.0015).move(x,y+.052,z+s*.0130)
    for a in (-1,1):
        for b in (.014,.136): m+=studz('iron_cast',x+a*.037,y+b,z+s*.012,.007,.006,s)
    return m
def _hinges(mat='iron_cast',ys=(.32,1.62),r=.014):
    m=Mesh()
    for y in ys: m+=cyl(mat,r,.11,8,bevel=.003).move(-W/2+.006,y-.055,0)
    return m
@prop('door_wood',col='box',mass=24,sound='wood')
def door_wood():
    t=.05; m=_planks('wood_door',5,t,2); f=t/2
    for y,L in ((.32,.70),(1.62,.70)): m+=_strap(y,f,1,L,int(y*10))+_strap(y,-f-.028,-1,L,int(y*10)+3)
    m+=_strap(.98,f,1,.46,7)
    for y in (.32,.98,1.62): m+=uvshift(box('wood_dark',W-.05,.13,.028,bevel=.007),int(y*50)).move(0,y-.065,-f-.013)
    m+=beam('wood_dark',(-.36,.39,-f-.013),(.34,.91,-f-.013),.10,.024,.006,5)+beam('wood_dark',(-.36,1.05,-f-.013),(.34,1.55,-f-.013),.10,.024,.006,6)
    for y in (.98,): 
        for x in (-.32,-.16,0,.16,.32): m+=studz('iron_cast',x,y,-f-.027,.010,.008,-1)
    m+=warp(box('iron_rust',W-.02,.10,.007,bevel=.003),.002,1).move(0,.02,f+.003)+warp(box('iron_rust',W-.02,.10,.007,bevel=.003),.002,4).move(0,.02,-f-.003)
    for x in np.linspace(-.38,.38,7): m+=studz('iron_cast',x,.07,f+.006,.010,.008)+studz('iron_cast',x,.07,-f-.006,.010,.008,-1)
    return m+_ring(.31,1.10,f,1)+_ring(.31,1.13,-f,-1)+_lock(.325,.80,f,1)+_hinges()
@prop('door_wood_gnome',col='box',mass=18,sound='wood')
def door_wood_gnome():
    """round-topped painted leaf set in a varnished surround with little corner shingles"""
    t=.05; f=t/2; m=_planks('wood_fancy',5,t*.7,4); O=outline(.70,1.80,14)+[0,.05]; Z=np.zeros(len(O)); path=np.stack([O[:,0],O[:,1],Z],1)
    for s in (1,-1):
        z=s*(f*.7); V=np.vstack([[0,.95,z+s*.012],np.stack([O[:,0],O[:,1],Z+z+s*.012],1)]); g=np.array([[0,i+2,i+1] for i in range(len(O)-1)]+[[0,1,len(O)]]); m.add('wood_painted_floral',V,g if s>0 else g[:,::-1],V[:,:2]/tile('wood_painted_floral'))
        bd=tube('wood_fancy',np.vstack([path,path[:1]])+[0,0,z+s*.012],.022,6,False); m+=bd
        for x in (-.175,0,.175): m+=box('wood_fancy',.007,1.36+(.36 if x==0 else .18),.006,.002).move(x,.06,z+s*.014)
        m+=swapuv(box('cloth_red_felt',.0,.0,.0)) if False else Mesh()
        # round window
        wy=1.38; m+=torus('brass',.105,.015,14,6).move(0,wy,z+s*.018); q=cyl('glass_amber',.10,.004,14).rot(90*s,0,0).move(0,wy,z+s*.013); m+=cyl('ember',.095,.002,12).rot(90*s,0,0).move(0,wy,z+s*.0125) if False else Mesh(); m+=cyl('coal',.10,.002,14).rot(90*s,0,0).move(0,wy,z+s*.0125)+q.move(0,0,s*.003)
        m+=box('brass',.012,.20,.008,.002).move(0,wy-.10,z+s*.020)+box('brass',.20,.012,.008,.002).move(0,wy-.006,z+s*.020)
        # brass curl hinges + knob + knocker + letter slot
        for y in (.36,1.18):
            a=np.linspace(0,1.6*pi,9); m+=box('brass',.30,.028,.006,.002).move(-.26,y-.014,z+s*.017)
            for k in (-1,1): m+=tube('brass',np.stack([-.11+np.sin(a)*.035*np.linspace(1,.4,9),y+k*(.036-np.cos(a)*.036*np.linspace(1,.4,9)),a*0+z+s*.018],1),np.linspace(.008,.004,9),5)
            for x in (-.38,-.28,-.18): m+=studz('brass',x,y,z+s*.020,.009,.007,s)
        m+=lathe('brass',[(.036,0),(.034,.006),(.013,.012),(.012,.028),(.028,.040),(.031,.052),(.022,.066),(0,.071)],10).rot(90*s,0,0).move(.245,.88,z+s*.012)
        m+=torus('brass',.034,.006,10,5).rot(8*s,0,0).move(0,1.10,z+s*.030)+stud('brass',.018,.024,8).rot(90*s,0,0).move(0,1.137,z+s*.012)+box('brass',.17,.045,.006,.003).move(0,.76,z+s*.016)+box('coal',.13,.014,.002).move(0,.776,z+s*.0205)
        for x in (-1,1): 
            for k in range(3): m+=uvshift(box('cloth_red_velvet' if 0 else 'wood_dark',.11-.03*k,.05,.010,.003),k).move(x*(.36-.015*k),1.86-.055*k,z+s*(.006))
    return m+_hinges('brass',(.36,1.18))
@prop('door_wood_tree',col='box',mass=24,sound='wood')
def door_wood_tree():
    t=.055; f=t/2; m=_planks('wood_door',4,t,11)
    for s in (1,-1):
        z=s*f
        for x in (-1,1): m+=uvshift(box('wood_dark',.075,H-.02,.022,.007),x+5).move(x*(W/2-.04),.01,z+s*.009)
        for y in (.01,1.855): m+=uvshift(box('wood_dark',W-.01,.085,.022,.007),int(y*9)).move(0,y,z+s*.010)
        def fl(q): return q.map(lambda v:np.stack([v[:,0],v[:,1],z+s*.004+(v[:,2]-z)*.55],1))
        T='wood_fancy'; R=rng(5+s); g=tube(T,spline([(-.01,.10,z),(.012,.45,z),(-.014,.80,z),(.006,1.06,z)],10),[.07,.05,.043,.040,.038,.036,.035,.034,.034,.036],8,False)
        for k in range(7): x=(k-3)*.095; g+=tube(T,spline([(x*.10,.20,z),(x*.45,.135,z),(x*.8,.12-.012*abs(k-3),z),(x*1.05,.105,z)],6),np.linspace(.028,.008,6),5,False)
        E=[]
        for i,(x,y) in enumerate([(-.30,1.18),(-.24,1.45),(-.12,1.66),(.03,1.74),(.16,1.64),(.27,1.42),(.31,1.14),(-.16,1.22),(.17,1.24),(.02,1.42)]):
            P=spline([(0,.92+.015*i,z),(x*.35,1.04+.03*(i%3),z),(x*.8,y-.10,z),(x,y,z)],8); g+=tube(T,P,np.linspace(.028,.008,8),5,False); E.append((x,y))
        m+=fl(g); 
        for i,(x,y) in enumerate(E):
            for k in range(6): a=k*60+R.uniform(-20,20)+i*17; q=_leaf(T if (i+k)%3 else 'moss',.082,.046,k).rot(-6,0,0).rot(90*s,0,0) ; q=q.rot(0,0,a).move(x+.012*math.cos(a),y+.012*math.sin(a),z+s*.012); m+=q
        for x,y in ((-.22,.42),(.23,.40)):   # carved hare-sized knot spirals low on the leaf
            a=np.linspace(0,3.2*pi,18); m+=fl(tube(T,np.stack([x+np.cos(a)*np.linspace(.075,.012,18)*np.sign(x),y+np.sin(a)*np.linspace(.075,.012,18),a*0+z],1),np.linspace(.013,.007,18),5,False))
        m+=_ring(.335,.98,z+s*.018,s,'bronze',.046)
    return m+_hinges('bronze')
def _leaf(mat,L,w,seed=0):
    V=np.array([(0,0,0),(w/2,.010,L*.42),(0,.020,L*.45),(-w/2,.010,L*.42),(0,-.004,L)]); return Mesh().add(mat,V,[(0,2,1),(0,3,2),(2,4,1),(3,4,2)],V[:,[0,2]]/tile(mat)+seed*.13)
@prop('door_stone_secret',col='box',mass=120,sound='stone')
def door_stone_secret():
    """slab dressed as wall blocks, .2 thick; the back (-z) shows iron bracing, rollers and a pull"""
    q=box('stone_wall',W-.006,H-.006,.15,.014,seg=1); f=quad('stone_wall',(-W/2+.017,.014,.078),(W/2-.017,.014,.078),(W/2-.017,H-.020,.078),(-W/2+.017,H-.020,.078),6,13)
    v,fc,u=f.parts['stone_wall']; v=v+np.stack([v[:,0]*0,v[:,0]*0,.007*noise3(v*7)+.004*noise3(v*17)],1)*(np.minimum(np.minimum(v[:,0]+W/2-.017,W/2-.017-v[:,0]),np.minimum(v[:,1]-.014,H-.020-v[:,1]))>.01)[:,None]; m=Mesh().add('stone_wall',v,fc,v[:,:2]/3.0+[.31,.07])
    v,fc,u=q.parts['stone_wall']; m.add('stone_wall',v+[0,0,.0215-.0215+.002],fc,np.stack([v[:,0]+v[:,2],v[:,1]],1)/3.0+[.31,.07]); m=warp(m,.002,5)
    for i,(x,y) in enumerate(((-.36,.03),(.38,.9),(-.40,1.5),(.20,.02))): m+=uvshift(rock('statue_dark',.045,i,26,.6),i).move(x,y,.055)
    z=-.055
    for x in (-1,1): m+=box('iron_rust',.06,H-.06,.03,.005).move(x*.36,.03,z-.012)
    for q in (.22,.97,1.70): m+=box('iron_rust',W-.04,.07,.022,.005).move(0,q,z-.022)
    m+=beam('iron_rust',(-.34,.27,z-.02),(.34,.98,z-.02),.05,.018,.004,1)+beam('iron_rust',(.34,1.03,z-.02),(-.34,1.72,z-.02),.05,.018,.004,2)
    for x in (-.36,.36):
        for q in (.255,1.005,1.735): m+=studz('iron_cast',x,q,z-.034,.017,.014,-1)
    for x in (-.28,.28): m+=cyl('iron_cast',.045,.035,10,bevel=.006).rot(90,0,0).move(x,.045,z-.03)
    return m+_ring(.20,1.18,z-.004,-1)
@prop('door_metal_slide',col='box',mass=70,sound='metal')
def door_metal_slide():
    """riveted clean steel sliding panel with a gear lock"""
    m=Mesh(); f=.028; m+=box('steel',W,H,.05,.006,seg=3)
    for s in (1,-1):
        z=s*(.025)
        for x in (-1,1): m+=box('iron_cast',.07,H,.014,.004).move(x*(W/2-.035),0,z+s*.005)
        for y in (0,.62,1.25,1.88): m+=box('iron_cast',W-.13,.07,.014,.004).move(0,y,z+s*.005)
        for x in (-1,1):
            for y in np.linspace(.035,1.915,10): m+=studz('steel',x*(W/2-.035),y,z+s*.012,.011,.009,s)
        for y in (.035,.655,1.285,1.915):
            for x in (-.26,-.09,.09,.26): m+=studz('steel',x,y,z+s*.012,.011,.009,s)
        # gear lock
        n=12; P=[]
        for i in range(n):
            for o,r in ((-.30,.115),(-.18,.142),(.18,.142),(.30,.115)): a=(i+o)*2*pi/n; P.append((r*math.cos(a),r*math.sin(a)))
        g=prism('brass',P,.016).rot(90,0,0); lo,_=g.bounds(); m+=g.move(0,.97,z+(-lo[2]+.0 if s>0 else -.0)+s*.0); m+=lathe('steel',[(.05,0),(.048,.012),(.02,.018),(.018,.034),(0,.038)],12).rot(90*s,0,0).move(0,.97,z+s*.016)
        for a in (0,120,240): m+=box('brass',.018,.075,.006,.002).move(0,.035,0).rot(0,0,a).move(0,.97,z+s*.018)
        m+=box('coal',.05,.22,.003,.001).move(-.31,.86,z+s*.0015)+tube('steel',[(-.325,.90,z+s*.004),(-.31,.92,z+s*.034),(-.31,1.03,z+s*.034),(-.325,1.05,z+s*.004)],.010,6)
    for x in (-.28,.28): m+=cyl('steel',.035,.03,12,bevel=.004).rot(90,0,0).move(x,.03,.015)
    return m
# ------------------------------------------------------------------ face doors
def _face_simple(kind):
    """fallback relief, about .62 wide .8 high, back at z=0"""
    def bull(p):
        q=p.copy();q[:,0]=np.abs(q[:,0]); d=sd_ellipsoid(p,(0,.13,.02),(.19,.17,.12)); d=smin(d,sd_ellipsoid(p,(0,-.17,.09),(.125,.12,.11)),.10); d=smin(d,sd_capsule(q,(.07,.12,.12),(.16,.09,.06),.032,.028),.03); d=smin(d,sd_capsule(q,(.19,.13,.03),(.29,.09,.02),.045,.012),.03)
        d=smax(d,-sd_ellipsoid(q,(.095,.055,.13),(.035,.028,.04)),.012); d=smax(d,-sd_ellipsoid(q,(.055,-.17,.20),(.027,.02,.04)),.01); d=smax(d,-sd_capsule(q,(0,-.245,.18),(.09,-.215,.15),.010,.008),.008); return smax(d,-p[:,2],.01)
    def jester(p):
        q=p.copy();q[:,0]=np.abs(q[:,0]); d=sd_ellipsoid(p,(0,0,.02),(.17,.23,.12)); d=smin(d,sd_capsule(p,(0,.05,.13),(0,-.05,.22),.026,.034),.03); d=smin(d,sd_ellipsoid(q,(.10,-.05,.10),(.05,.045,.05)),.03); d=smin(d,sd_ellipsoid(p,(0,-.21,.09),(.05,.05,.05)),.04); d=smin(d,sd_capsule(q,(.03,.095,.125),(.12,.115,.08),.018,.014),.02)
        d=smax(d,-sd_ellipsoid(q,(.075,.055,.13),(.036,.022,.04)),.01); a=np.abs(q[:,0]); arc=p[:,1]+.155-a*a*5.5; d=smax(d,-np.maximum(np.maximum(np.abs(arc)-.022,a-.125),.06-p[:,2]),.012)
        for x0,x1,x2,y1,y2 in ((.0,.0,.0,.33,.42),): d=smin(d,sd_capsule(p,(0,.20,.05),(0,.40,.06),.075,.035),.05)
        d=smin(d,sd_capsule(q,(.10,.17,.04),(.25,.30,.05),.075,.04),.04); d=smin(d,sd_capsule(q,(.25,.30,.05),(.31,.16,.06),.04,.02),.02); d=smin(d,sd_sphere(q,(.315,.12,.06),.034),.004); d=smin(d,sd_sphere(p,(0,.44,.06),.036),.004); return smax(d,-p[:,2],.01)
    def lion(p):
        q=p.copy();q[:,0]=np.abs(q[:,0]); a=np.arctan2(p[:,0],p[:,1]); r=np.hypot(p[:,0],p[:,1]); mane=sd_ellipsoid(p,(0,0,0),(.30,.36,.085))-.022*np.cos(a*13)*np.clip(r/.2,0,1)-.01*np.cos(a*13+r*40); d=smin(mane,sd_ellipsoid(p,(0,.05,.06),(.165,.18,.12)),.03); d=smin(d,sd_ellipsoid(q,(.045,-.095,.16),(.062,.052,.06)),.03); d=smin(d,sd_capsule(p,(0,.09,.15),(0,-.03,.21),.032,.042),.03); d=smin(d,sd_ellipsoid(p,(0,-.20,.10),(.075,.06,.06)),.03); d=smin(d,sd_capsule(q,(.04,.125,.15),(.12,.13,.11),.022,.016),.02)
        d=smax(d,-sd_ellipsoid(q,(.082,.072,.165),(.030,.022,.04)),.01); d=smax(d,-sd_ellipsoid(p,(0,-.150,.16),(.075,.018,.07)),.01); d=smax(d,-sd_ellipsoid(q,(.022,-.055,.245),(.011,.009,.02)),.006); return smax(d,-p[:,2],.01)
    f=dict(bull=bull,jester=jester,lion=lion)[kind]; m=sculpt('bronze',f,(-.36,-.42,0),(.36,.5,.30),.0165,1100)
    if kind=='bull':
        for s in (-1,1): m+=tube('horn',spline([(s*.15,.24,.06),(s*.27,.29,.08),(s*.34,.38,.11),(s*.31,.48,.15)],9),np.linspace(.045,.006,9),8)
        m+=torus('brass',.055,.010,14,6).rot(12,0,0).move(0,-.235,.205)
    if kind=='jester':
        for x,y in ((-.315,.12),(.315,.12),(0,.44)): m+=sphere('brass',.036,8,6).move(x,y-.036,.06)
    if kind=='lion':
        for s in (-1,1): m+=tube('bone',[(s*.035,-.135,.20),(s*.036,-.175,.205)],[.010,.002],5)
    for s in (-1,1): m+=sphere('crystal_blue' if kind=='jester' else 'enamel_red',.021,8,6).move(s*{'bull':.095,'jester':.075,'lion':.082}[kind],{'bull':.055,'jester':.055,'lion':.072}[kind]-.021,{'bull':.105,'jester':.10,'lion':.135}[kind])
    return m
def _face(kind):
    try:
        S=importlib.import_module('props.statues'); return getattr(S,'face_'+kind)()
    except Exception: return _face_simple(kind)
def _face_door(kind,seed,metal='bronze'):
    t=.075; f=t/2; m=_planks('wood_dark' if kind!='jester' else 'wood_door',4,t,seed,b=.01)
    for s in (1,-1):
        z=s*f
        for x in (-1,1): m+=warp(box('iron_rust',.075,H-.012,.012,.004,seg=2),.0015,seed+x).move(x*(W/2-.04),.006,z+s*.005)
        for y in (.006,H-.084): m+=warp(box('iron_rust',W-.01,.078,.012,.004),.0015,seed+int(y)).move(0,y,z+s*.006)
        for x in (-1,1):
            for y in np.linspace(.045,1.905,9): m+=studz('iron_cast',x*(W/2-.04),y,z+s*.011,.015,.013,s)
        for x in (-.25,-.08,.08,.25):
            for y in (.045,1.905): m+=studz('iron_cast',x,y,z+s*.012,.015,.013,s)
        if s<0:
            for y in (.42,1.45): m+=_strap(y,z,-1,.74,seed+int(y*9))
            m+=_ring(.29,1.0,z,-1)
    q=_face(kind).remat('wood_fancy','bronze'); lo,hi=q.bounds(); k=min(.70/(hi[0]-lo[0]),1.12/(hi[1]-lo[1]),.30/max(hi[2]-lo[2],.01)); q=q.move(-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]).scale(k); hh=(hi[1]-lo[1])*k; cy=min(1.20,H-.13-hh/2); m+=q.move(0,cy,f-.004)
    # square lozenge studs beneath
    for i in range(5):
        for j in range(2): 
            y=.20+.17*j; x=(i-2)*.145+(.072 if j else 0)
            if abs(x)<.33 and y<cy-hh/2-.06: m+=lathe('iron_cast',[(.030,0),(.024,.008),(0,.024)],4).rot(0,0,0).rot(90,0,0).move(x,y,f)
    return m+_hinges('iron_cast',(.42,1.45),.018)
@prop('door_face_bull',col='box',mass=55,sound='wood')
def door_face_bull(): return _face_door('bull',21)
@prop('door_face_jester',col='box',mass=55,sound='wood')
def door_face_jester(): return _face_door('jester',22)
@prop('door_face_lion',col='box',mass=55,sound='wood')
def door_face_lion(): return _face_door('lion',23)
@prop('plank_splinter_a',col='box',mass=2,sound='wood')
def plank_splinter_a(): return splint('wood_door',.16,.78,.036,1,.24,5)+warp(box('iron_rust',.17,.006,.06,.002),.002,1).move(0,.036,-.22)+stud('iron_cast',.012,.01).move(-.04,.042,-.22)+stud('iron_cast',.012,.01).move(.045,.042,-.22)
@prop('plank_splinter_b',col='box',mass=1.4,sound='wood')
def plank_splinter_b(): a=splint('wood_door',.13,.5,.034,2,.22,4); return a+splint('wood_door',.13,.10,.034,6,.09,4).rot(0,180,0).move(0,0,-.28)
@prop('plank_splinter_c',col='box',mass=.8,sound='wood')
def plank_splinter_c(): return splint('wood_dark',.075,.42,.028,3,.26,3)
