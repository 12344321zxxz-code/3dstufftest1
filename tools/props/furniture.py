"""Static furniture. Every function returns a Mesh: base y=0, centred, front +z (wall things: back at z=0, facing +z, y=0 = lowest point unless said)"""
from functools import lru_cache
from holelib import *
from props._home import *
from holelib.mesh import _matcache

# ------------------------------------------------------------------ joinery parts
def _leg_prof(h,r,style=0):
    if style==0: p=[(0,0),(.62,0),(.84,.035),(.55,.075),(.74,.115),(.52,.15),(.66,.27),(1,.55),(.58,.76),(.90,.80),(.90,.83),(.55,.86),(.7,1)]
    elif style==1: p=[(0,0),(.55,0),(.66,.30),(.98,.48),(.98,.52),(.80,.57),(.78,1)]
    else: p=[(0,0),(.45,0),(.72,.05),(.42,.10),(.95,.31),(.95,.36),(.45,.46),(.66,.49),(.45,.52),(.95,.67),(.95,.72),(.5,.86),(.66,.89),(.5,1)]
    return [(a*r,b*h) for a,b in p]
def _splay_leg(mat,x,z,h,r,sx,sz,style=1,seg=8,seed=0):
    """turned leg whose top is at (x,h,z) and whose foot is pushed out by (sx,sz)"""
    L=math.sqrt(h*h+sx*sx+sz*sz); m=rs(turned(mat,_leg_prof(L,r,style),seg),R(seed+int(abs(x*991+z*379))))
    return m.map(lambda v:np.stack([v[:,0]+x+sx*(1-v[:,1]/L),v[:,1]*h/L,v[:,2]+z+sz*(1-v[:,1]/L)],1))
def _boards_top(mat,w,d,t,r,n=None,gap=.004,sag=.004,over=.0):
    n=n or max(2,round(d/.17)); cu=np.cumsum(np.concatenate([[0],r.uniform(.8,1.2,n)])); cu=cu/cu[-1]*d-d/2
    return join([board(mat,w+r.uniform(-.025,.01)+over,cu[i+1]-cu[i]-gap,t*r.uniform(.92,1.05),r,.008,5,.007,sag).move(r.normal(0,.006),0,(cu[i]+cu[i+1])/2) for i in range(n)])
def _claw_foot(wood,claw,s,seed=0,toes=3):
    """wooden animal foot, ankle at (0,.30s,-.05s), toes gripping the floor towards +z"""
    r=R(seed); m=Mesh(); spread=np.linspace(-34,34,toes)+r.normal(0,6,toes)
    for i,a in enumerate(spread):
        k=r.uniform(.9,1.15); lift=r.uniform(0,.06)
        P=spline([(0,.26,-.06),(0,.25,.10),(0,.20+lift,.24*k),(0,.07,.36*k)],5)*s; m+=limb(wood,P,np.array([.10,.105,.085,.078,.045])*s,5,cap=False).rot(0,a,0)
        C=spline([(0,.10,.33*k),(0,.085,.42*k),(0,.0,.475*k)],3)*s; m+=tube(claw,C,np.array([.042,.034,.002])*s,4,cap=False).rot(0,a,0)
    B=np.array([(0,.24,-.05),(0,.16,-.16),(0,.05,-.21)])*s; m+=limb(wood,B,np.array([.085,.06,.04])*s,5,cap=False); m+=tube(claw,np.array([(0,.07,-.20),(0,0,-.27)])*s,np.array([.035,.002])*s,4,cap=False)
    return m

# ------------------------------------------------------------------ tables
def table(w=1.4,d=.8,h=.75,style='rough',seed=0,mat=None):
    """style: rough (nailed boards) | fancy (carved, varnished) | round (pedestal, w = diameter) | gnome (tree slab on root legs)"""
    r=R(seed); m=Mesh()
    if style=='round' and h<.68: return table(w,d,.72,style,seed,mat).scale(1,h/.72,1)
    if style=='rough':
        W=mat or 'wood_rough'; t=.038; m+=_boards_top(W,w,d,t,r).move(0,h-t,0)
        for s in (-1,1):
            x=s*(w/2-min(.18,w*.16)); m+=beam(W,(x,h-t-.035,-d/2+.05),(x,h-t-.035,d/2-.05),.06,.07,.008,(0,1,0),seed=seed+s)
            for q in (-1,1):
                fx,fz=x+s*.05+r.normal(0,.008),q*(d/2-.07)+r.normal(0,.008); m+=beam(W,(fx,0,fz+q*.02),(x+s*.0,h-t-.01,q*(d/2-.12)),.07*r.uniform(.92,1.08),.065,.012,(0,0,1),1.08,seed=seed+s*3+q)
                m+=nail('iron_rust',.008,.005).move(x+r.normal(0,.01),h-.001,q*d*.22)+nail('iron_rust',.008,.005).move(x+r.normal(0,.01),h-.001,q*d*.40)
            m+=beam(W,(x+s*.03,h*.26,-d/2+.09),(x+s*.03,h*.26,d/2-.09),.05,.03,.006,(0,1,0),seed=seed+s+9)
            m+=beam(W,(x-s*.02,h-t-.04,0),(x-s*w*.20,h-t-.02,0),.045,.035,.006,(0,0,1),seed=seed+s+19) if w>1 else Mesh()
        m+=beam(W,(-w/2+.17,h*.26+.03,0),(w/2-.17,h*.26+.03,0),.055,.032,.007,(0,1,0),n=4,bow=-.008,seed=seed+31)
    elif style=='fancy':
        W=mat or 'wood_fancy'; t=.034; top=box(W,w-.05,t,d-.05,.002).move(0,h-t,0)+moulding(W,w-.05,d-.05,[(0,.0),(.004,.002),(.018,-.004),(.025,-.014),(.020,-.022),(.008,-.030),(-.02,-.034)]).rot(-90,0,0).move(0,h,0); m+=rs(top,r)
        aw,ad=w-.16,d-.16; ah=.11
        def apron(L):
            hh=ah; p=[(0,-.0-hh*.62),(L*.05,-hh*.95),(L*.09,-hh*.72),*[(L*(.12+.27*q),-hh*(.72-.30*math.sin(q*math.pi/2))) for q in np.linspace(.2,1,4)],(L*.43,-hh*.75),(L*.47,-hh),(L*.5,-hh),(L*.5,0)]; return cut(W,mirrorpts(p),.022,.004)
        for q in (-1,1): m+=rs(apron(aw-.06),r).rot(0,0 if q>0 else 180,0).move(0,h-t,q*ad/2)+rs(apron(ad-.06),r).rot(0,q*90,0).move(q*aw/2,h-t,0)
        for x in (-1,1):
            for z in (-1,1): m+=(rs(turned(W,_leg_prof(h-t-ah,.036,0),10),r)+box(W,.062,ah+.004,.062,.006).move(0,h-t-ah-.004,0)+lathe('brass',[(.018,0),(.014,.006),(0,.009)],6).rot(90,0,0).move(0,h-t-ah/2,.031*1)).move(x*aw/2,0,z*ad/2)
    elif style=='round':
        W=mat or 'wood_dark'; a=w/2; t=.036; top=turned(W,[(0,h-t),(a*.86,h-t),(a*.97,h-t+.008),(a,h-t*.55),(a,h-t*.35),(a*.985,h-.003),(a*.97,h),(0,h)],24)
        m+=top.map(lambda q:q*[1.0,1,.985])
        m+=turned(W,[(0,.16),(.05,.16),(.075,.19),(.085,.24),(.060,.29),(.045,.31),(.065,.335),(.065,.35),(.045,.37),(.05,.42),(.062,.52),(.05,.60),(.045,h-t-.07),(.085,h-t-.045),(.12,h-t-.02),(.12,h-t),(0,h-t)],12)+turned(W,[(0,.10),(.02,.115),(.04,.145),(.05,.16)],10)
        n=3 if w<.95 else 4
        for i in range(n):
            P=spline([(.045,.255,0),(.12,.27,0),(a*.42,.16,0),(a*.62,.045,0),(a*.76,.028,0)],7); m+=(rs(sweep(W,P,rrect(.05,.075,.012),np.array([1,1.05,.95,.8,.7,.68,.78]),(0,1,0)),r)+lathe(W,[(0,0),(.022,0),(.026,.012),(.018,.024),(0,.028)],8).move(a*.76,0,0)).rot(0,360/n*i+20+r.normal(0,1.5),0)
        m+=box(W,a*1.3,.028,.07,.006).move(0,h-t-.028,0)
    else:   # gnome: slab of a felled tree on root legs
        n=22; q=np.linspace(0,2*math.pi,n,endpoint=False); wob=1+.07*np.sin(2*q+seed)+.05*np.sin(3*q+1.3*seed)+r.normal(0,.018,n); t=.07; X,Z=np.cos(q)*w/2*wob,np.sin(q)*d/2*wob
        V=[];F=[];U=[]; B=mat or 'bark_oak'; per=np.linspace(0,round(math.pi*(w+d)/2/tile(B)*2)/2 or 1,n+1); rings=[(.93,0),(1.02,.018),(1.0,.05),(.985,.062)]
        for k,(s,y) in enumerate(rings):
            for i in range(n+1): j=i%n; V.append((X[j]*s*(1+.015*math.sin(i*2.7+k)),h-t+y,Z[j]*s*(1+.015*math.sin(i*2.7+k)))); U.append((per[i],y/tile(B)))
        for k in range(3):
            for i in range(n): a=k*(n+1)+i; F+=[[a,a+n+1,a+n+2],[a,a+n+2,a+1]]
        m.add(B,V,F,U)
        def disc(s,y,up,mt): vv=np.vstack([[0,y,0],np.stack([X*s,np.full(n,y),Z*s],1)]); ff=np.array([[0,1+(i+1)%n,1+i] for i in range(n)]); return Mesh().add(mt,vv,ff if up else ff[:,::-1],vv[:,[0,2]]/max(w,d)*.96+.5)
        m+=disc(.985,h-t+.062,True,'end_grain')+disc(.93,h-t,False,'wood_dark')
        k=4 if w>.8 else 3
        for i in range(k):
            a=2*math.pi*(i+.5)/k+r.normal(0,.08); c,s=math.cos(a),math.sin(a); f=r.uniform(.72,.86); P=spline([(c*w*.26,h-t+.01,s*d*.26),(c*w*.30+r.normal(0,.012),h*.62,s*d*.30+r.normal(0,.012)),(c*w*.29,h*.32,s*d*.29),(c*w*.5*f,.035,s*d*.5*f),(c*w*.5*(f+.12),.012,s*d*.5*(f+.12))],8)
            m+=limb('root_bark',P,np.array([.055,.042,.036,.034,.034,.034,.026,.010])*(.8+.25*w),7)
            sd=spline([(P[4]+[0,.02,0]),(P[5]+[-s*.05,-.005,c*.05]),(P[6][0]-s*.12,.010,P[6][2]+c*.12)],4); m+=limb('root_bark',sd,[.022,.018,.012,.004],5,cap=False)
    return m
def trestle_table(w=2.4,d=.8,h=.76,seed=0,mat='wood_plank',base='wood_dark'):
    r=R(seed); t=.05; m=_boards_top(mat,w,d,t,r,sag=.006).move(0,h-t,0); y=h-t
    for s in (-1,1): m+=beam(base,(s*(w/2-.03),y+t/2,-d/2+.012),(s*(w/2-.03),y+t/2,d/2-.012),.055,t*.9,.006,(0,1,0),seed=seed+s+40).move(0,.0,0)
    for s in (-1,1):
        x=s*(w/2-.34); p=[(0,.10),(.05,.10),(.055,.18),(.04,.24),(.07,.31),(.11,.36),(.10,.42),(.065,.46),(.075,y-.09),(.17,y-.06),(d*.40,y-.055),(d*.44,y-.02),(d*.44,y),(0,y)]
        q=[(0,.09),(.09,.12),(.13,.10),(d*.36,.07),(d*.43,.05),(d*.45,0),(d*.35,0),(d*.31,.022),(.05,.03),(0,.03)]
        m+=rs(cut(base,mirrorpts(p),.055,.007),r).rot(0,90,0).move(x,0,0)+rs(cut(base,mirrorpts(q[::-1]),.075,.008),r).rot(0,90,0).move(x,0,0)
        m+=beam(base,(x+s*.09,h*.44-.05,0),(x+s*.075,h*.44+.10,0),.028,.022,.004,(1,0,0),.7,seed=seed+3)
    m+=beam(base,(-w/2+.20,h*.44+.0,0),(w/2-.20,h*.44+.0,0),.034,.095,.008,(0,1,0),n=5,bow=-.006,seed=seed+77)
    return m
# ------------------------------------------------------------------ seats
@lru_cache(None)
def _beast(kind):
    if kind=='tortoise':
        def f(p):
            sh=sd_ellipsoid(p,(0,.20,0),(.19,.11,.165)); y=p[:,1]; rib=.012*np.maximum(np.abs(np.cos(p[:,0]*25))**10,np.abs(np.cos(p[:,2]*22+.0+(np.abs(p[:,0])<.063)*0))**10)*np.clip((p[:,1]-.17)*25,0,1); sh=np.maximum(sh+rib,y-.285); rim=np.maximum(sd_ellipsoid(p,(0,.165,0),(.215,.045,.19)),-(y-.13))
            d=smin(sh,rim,.02); d=smin(d,smin(sd_ellipsoid(p,(.265,.20,.02),(.065,.048,.045)),sd_capsule(p,(.18,.17,0),(.25,.19,.015),.035),.03),.02); d=smin(d,sd_capsule(p,(-.18,.15,0),(-.26,.11,-.02),.022,.006),.02)
            for x in(-1,1):
                for z in(-1,1): d=smin(d,sd_capsule(p,(x*.13,.15,z*.12),(x*.17,.03,z*.155),.045,.040),.025); d=smin(d,sd_ellipsoid(p,(x*.185,.018,z*.16),(.055,.02,.045)),.015)
            for z in(-1,1): d=smax(d,-sd_sphere(p,(.295,.215,.02+z*.034),.010),.006)
            return d
        return sculpt('wood_dark',f,(-.28,0,-.22),(.34,.30,.22),.010,900)
    if kind=='toad':
        def f(p):
            b=sd_ellipsoid(p,(-.02,.17,0),(.19,.125,.17)); b=np.maximum(b,p[:,1]-.275); b=b+.006*fbm(p*32,2)*(p[:,1]>.08); h=sd_ellipsoid(p,(.16,.21,0),(.11,.075,.125)); d=smin(b,h,.05)
            for z in(-1,1):
                d=smin(d,sd_sphere(p,(.165,.272,z*.075),.036),.012); d=smax(d,-sd_ellipsoid(p,(.20,.278,z*.088),(.014,.012,.012)),.004)
                d=smin(d,sd_ellipsoid(p,(-.10,.10,z*.17),(.115,.075,.05)),.03); d=smin(d,sd_capsule(p,(-.12,.06,z*.18),(.0,.022,z*.205),.030,.022),.02); d=smin(d,sd_ellipsoid(p,(.035,.018,z*.21),(.075,.02,.036)),.02)
                d=smin(d,sd_capsule(p,(.12,.13,z*.12),(.16,.03,z*.17),.034,.03),.03); d=smin(d,sd_ellipsoid(p,(.20,.016,z*.175),(.05,.018,.045)),.015)
            m_=np.abs(p[:,1]-(.195-.2*(p[:,0]-.27)**2-.6*p[:,2]**2)); return np.maximum(d,-(np.maximum(m_-.004,np.maximum(.17-p[:,0],np.abs(p[:,2])-.10))*1+0*d-.0+(d<-.014)*.02))
        return sculpt('wood_dark',f,(-.24,0,-.27),(.30,.32,.27),.010,860)
    def f(p):   # hare lying flat, ears back
        d=sd_ellipsoid(p,(-.04,.17,0),(.22,.12,.13)); d=np.maximum(d,p[:,1]-.27); d=smin(d,sd_ellipsoid(p,(.20,.21,0),(.09,.07,.062)),.04); d=smin(d,sd_ellipsoid(p,(.27,.195,0),(.05,.04,.036)),.03)
        for z in(-1,1):
            d=smin(d,smax(sd_ellipsoid(p,(.07,.285,z*.045),(.125,.022,.036)),-sd_ellipsoid(p,(.06,.308,z*.05),(.09,.016,.02)),.01),.012); d=smin(d,sd_ellipsoid(p,(-.13,.11,z*.12),(.11,.10,.05)),.02); d=smin(d,sd_ellipsoid(p,(-.04,.022,z*.15),(.12,.024,.036)),.02)
            d=smin(d,sd_capsule(p,(.13,.12,z*.07),(.20,.03,z*.085),.036,.030),.025); d=smin(d,sd_ellipsoid(p,(.24,.018,z*.085),(.055,.02,.03)),.015); d=smax(d,-sd_sphere(p,(.235,.232,z*.062),.011),.005)
        return smin(d,sd_sphere(p,(-.265,.17,0),.045),.02)
    return sculpt('wood_dark',f,(-.32,0,-.20),(.34,.33,.20),.010,820)
def stool(style='3-leg',seed=0,h=.45,mat='wood_dark',animal=None):
    """style: 3-leg (turned, dished seat) | plank (sawn ends) | animal (seat carved as toad / tortoise / hare; height .28 natural)"""
    r=R(seed); m=Mesh()
    if style=='animal':
        k=animal or ['tortoise','toad','hare'][seed%3]; b=_beast(k); s=h/.45; return b.remat(mat).scale(1.15*s).rot(0,-90,0)
    if style=='plank':
        w=.42;d=.26; m+=board(mat,w,d,.034,r,.007,4,.008).move(0,h-.034,0)
        for s in(-1,1):
            p=[(d*.15,0),(d*.46,0),(d*.40,h*.5),(d*.42,h-.036),(0,h-.036)]; o=[(0,h*.30),(d*.06,h*.28),(d*.13,h*.12)]+p; m+=rs(cut(mat,mirrorpts(o),.028,.005,vert=True),r).rot(0,90,0).rot(0,0,s*4).move(s*(w/2-.07),0,0)
        m+=beam(mat,(-w/2+.05,h*.55,0),(w/2-.05,h*.55,0),.022,.06,.004,(0,1,0),seed=seed); m+=join([nail('iron_rust',.006,.004).move(s*(w/2-.07),h-.001,q*.07) for s in(-1,1) for q in(-1,1)]); return m
    a=.165; m+=rs(turned(mat,[(0,h-.045),(a*.72,h-.045),(a*.95,h-.034),(a,h-.018),(a*.97,h-.004),(a*.88,h),(a*.5,h-.010),(0,h-.013)],16).map(lambda v:v*[1,1,.95]),r)
    for i in range(3): t=math.radians(120*i+30+r.normal(0,4)); c,s=math.cos(t),math.sin(t); m+=_splay_leg(mat,c*.085,s*.085,h-.04,.021,c*.075+r.normal(0,.006),s*.075+r.normal(0,.006),2,8,seed+i)
    for i in range(3): 
        t0,t1=[math.radians(120*j+30) for j in(i,i+1)]; q=h*.30; e=.085+.075*.70; m+=limb(mat,[(math.cos(t0)*e,q,math.sin(t0)*e),((math.cos(t0)+math.cos(t1))*e/2,q,(math.sin(t0)+math.sin(t1))*e/2),(math.cos(t1)*e,q,math.sin(t1)*e)],[.007,.011,.007],6,cap=False)
    return m
def bench(w=1.5,d=.30,h=.45,seed=0,mat='wood_rough'):
    r=R(seed); t=.05; m=board(mat,w,d,t,r,.010,8,.012,.012).move(0,h-t,0)
    for s in(-1,1):
        x=s*(w/2-.20)
        for q in(-1,1): m+=beam(mat,(x+s*.09,0,q*(d/2+.01)),(x,h-t*.6,q*(d/2-.085)),.05,.045,.011,(0,0,1),1.05,seed=seed+s+q*5)
        m+=beam(mat,(x+s*.045,h*.42,-d/2+.03),(x+s*.045,h*.42,d/2-.03),.03,.035,.006,(0,1,0),seed=seed+s)
        for q in(-1,1): m+=lathe('end_grain',[(.016,0),(.015,.004),(0,.005)],7).move(x,h-.004,q*(d/2-.085))
    return m+beam(mat,(-w/2+.17,h*.42,0),(w/2-.17,h*.42,0),.03,.045,.006,(0,1,0),n=4,seed=seed+8) if w>1 else m
def chair_plain(seed=0,s=1.0,mat='wood_dark',seat='straw'):
    """ladder-back chair with a rush seat, a little out of true"""
    r=R(seed); W,D,H=.42,.38,.44; m=Mesh(); j=lambda:r.normal(0,.006)
    for x in(-1,1):
        P=spline([(x*(W/2-.015)+j(),0,-D/2-.03),(x*(W/2-.02),H,-D/2),(x*(W/2-.03)+j(),.75,-D/2-.035),(x*(W/2-.035)+j(),1.02,-D/2-.10)],8); m+=rs(limb(mat,P,[.017,.021,.019,.022,.020,.019,.018,.015],8),r); m+=turned(mat,[(.010,0),(.021,.012),(.023,.024),(.016,.040),(.006,.052),(0,.056)],8).move(*(P[-1]-[0,.006,0]))
        m+=_splay_leg(mat,x*(W/2),D/2,H+.02,.021,x*.012,.012,1,8,seed+x)
    for i,y in enumerate((.60,.76,.92)):
        z=-D/2-(.012,.036,.066)[i]; w=W/2-.03; p=[(0,-.022),(w*.6,-.018),(w,-.020),(w,.020),(w*.6,.028),(0,.040+.012*(i==2))]; m+=rs(cut(mat,mirrorpts(p),.012,.003),r).map(lambda v:v+np.stack([v[:,0]*0,v[:,0]*0,-.035*(1-(v[:,0]/w)**2)],1)).move(0,y,z)
    for y in(.14,.27): 
        for x in(-1,1): m+=limb(mat,[(x*(W/2+.004),y+j(),D/2),(x*W/2,y,0),(x*(W/2-.012),y+j(),-D/2-.01)],[.009,.013,.009],6,cap=False)
    m+=limb(mat,[(-W/2,.20,D/2+.006),(0,.20,D/2+.006),(W/2,.20,D/2+.006)],[.009,.015,.009],6,cap=False)
    # rush seat: four triangles sinking to the middle, rolled edge
    c=np.array([(-W/2-.012,H,D/2+.012),(W/2+.012,H,D/2+.012),(W/2-.004,H,-D/2-.01),(-W/2+.004,H,-D/2-.01)]); t=tile(seat)
    for i in range(4):
        a,b=c[i],c[(i+1)%4]; e=(b-a)/np.linalg.norm(b-a); inw=np.cross([0,1,0],e); L=np.linalg.norm(b-a); mid=np.array([0,H-.016,0]); k=4; V=[];U=[]
        for q in np.linspace(0,1,k+1):
            pt=a+(b-a)*q; V+=[pt-[0,.030,0],pt-inw*.010-[0,.012,0],pt+[0,.004,0],(pt*.45+mid*.55)+[0,.002,0],mid]; U+=[(q*L/t,-.03/t),(q*L/t,-.012/t),(q*L/t,.0),(q*L/t,.10/t),(q*L/t,.2/t)]
        F=[]
        for z in range(k):
            for y in range(4): o=z*5+y; F+=[[o,o+5,o+6],[o,o+6,o+1]]
        m.add(seat,V,F,np.array(U)[:,::-1])
    return m if s==1 else m.scale(s)
def chair_fancy(scale=1.0,seed=0,mat='wood_fancy',cloth='cloth_red_velvet',arms=True):
    """carved high-backed armchair. scale=1.7 for an ogre"""
    r=R(seed); W,D,H=.56,.50,.46; m=Mesh(); zb=-D/2
    lean=lambda y:zb-.02-max(0,y-H)*.16
    for x in(-1,1):
        ys=[0,.10,H-.06,H+.12,.80,1.12,1.26]; P=np.array([(x*(W/2-.02+(.02 if y<.05 else 0)),y,lean(y)-(.05*(1-y/.2)**2 if y<.2 else 0)) for y in ys]); m+=rs(sweep(mat,P,rrect(.050,.050,.008),[.95,.9,1.1,1.0,.95,.9,.82],(0,0,1)),r)
        m+=turned(mat,[(0,-.004),(.020,0),(.034,.014),(.034,.022),(.016,.036),(.026,.055),(.030,.075),(.020,.10),(0,.13)],8).move(*P[-1])
        m+=rs(turned(mat,_leg_prof(H-.10,.040,0),10),r).move(x*(W/2-.01),0,D/2-.02)+box(mat,.062,.13,.062,.007).move(x*(W/2-.01),H-.11,D/2-.02)+lathe('gold',[(.016,0),(.018,.005),(.008,.010),(0,.013)],8).rot(90,0,0).move(x*(W/2-.01),H-.045,D/2+.011)
        m+=box(mat,.028,.09,D-.05,.005).move(x*(W/2-.015),H-.10,0)+limb(mat,[(x*(W/2-.015),.14,D/2-.02),(x*(W/2-.015),.14,0),(x*(W/2-.015),.14,zb-.02)],[.012,.020,.012],8,cap=False)
        if arms:
            m+=rs(turned(mat,_leg_prof(.22,.026,2),8),r).move(x*(W/2+.0),H,D/2-.07); A=spline([(x*(W/2-.02),.76,lean(.76)),(x*(W/2+.02),.72,-.08),(x*(W/2+.03),.70,.12),(x*(W/2+.035),.715,.23),(x*(W/2+.03),.70,.285),(x*(W/2+.03),.665,.275)],10); m+=rs(sweep(mat,A,rrect(.060,.034,.010),[.7,.75,.8,.9,1,1.1,1.15,1.1,.95,.7],(0,1,0)),r)
            m+=ring(mat,.012,.012,8,5,axis='x').scale(2.4,1,1).move(x*(W/2+.03),.685,.272)
    ap=[(0,-.075),(.05,-.10),(.09,-.075),(.13,-.055),(.20,-.055),(W/2-.055,-.085),(W/2-.04,-.09),(W/2-.04,0),(0,0)]; m+=rs(cut(mat,mirrorpts(ap),.026,.005),r).move(0,H-.01,D/2-.015)
    m+=limb(mat,[(-W/2+.01,.17,0),(0,.17,0),(W/2-.01,.17,0)],[.012,.024,.012],8,cap=False)
    cr=[(W/2-.05,1.06),(W/2-.055,1.14),(W/2-.09,1.20),(W/2-.13,1.19),(.12,1.235),(.085,1.30),(.045,1.325),(.030,1.375),(0,1.40)]; lo=[(0,1.06),(.06,1.085),(.13,1.065)]
    def lb(m_): return m_.map(lambda v:np.stack([v[:,0],v[:,1],v[:,2]+zb-.02-np.maximum(0,v[:,1]-H)*.16-.02*(1-(v[:,0]/(W/2))**2)],1))
    m+=lb(rs(cut(mat,mirrorpts(lo+cr),.034,.007),r)); m+=lb(sphere(mat,.030,10,6,1).scale(1,1,.5).move(0,1.285,.016)+ring(mat,.040,.007,14,5).move(0,1.315,.020)); m+=lb(lathe('gold',[(.02,0),(.014,.008),(0,.012)],8).rot(90,0,0).move(0,1.315,.030))
    for x in(-1,1): m+=lb(tube(mat,[(x*(.06+.10*q+.02*math.sin(q*6)),1.215+.028*math.sin(q*7+1),.018) for q in np.linspace(0,1,7)],[.013,.013,.012,.011,.010,.009,.004],4,cap=False))
    m+=lb(rs(cut(mat,[(-W/2+.05,.60),(W/2-.05,.60),(W/2-.05,.655),(0,.67),(-W/2+.05,.655)],.026,.005),r))
    m+=lb(pad(cloth,W-.13,.42,.050,.030,5,5,.10).move(0,.655,.012)); m+=lb(cut(mat,[(-W/2+.05,.65),(W/2-.05,.65),(W/2-.05,1.07),(-W/2+.05,1.07)],.018,.0)).move(0,0,-.012)
    m+=lb(join([nail('brass',.007,.005).rot(90,0,0).move(x*(W/2-.066),y,.028) for x in(-1,1) for y in np.linspace(.68,1.04,6)]))
    m+=cushion(cloth,W-.03,.11,D-.02,seed,6).move(0,H-.045,0)
    return m if scale==1 else m.scale(scale)
def chair_wing(cloth='cloth_red_velvet',seed=0,s=1.0,wood='wood_dark'):
    """HERO: old wingback armchair, deep-buttoned, on clawed wooden feet that seem to have just stopped walking"""
    r=R(seed); m=Mesh(); W=.70; zb=-.27
    tilt=lambda M:M.rot(-11,0,0)
    def btn(U,V):
        z=0
        for y,xs in ((.55,(-.42,0,.42)),(.18,(-.62,-.21,.21,.62)),(-.2,(-.42,0,.42))):
            for x in xs: z=z-.030*np.exp(-(((U-x)/.13)**2+((V-y)/.12)**2))
        return z
    def bsh(U,V,x,y,z): t=(V+1)/2; w=1-.04*(1-t)+.02*np.sin(t*3.1); top=.075*(1-np.abs(U)**2.2)*t**3-.03*np.abs(U)**6*t**4; return x*w,y+top,z+.05*(np.abs(U)**2.6)*np.clip(t*1.4,0,1)
    back=pad(cloth,.66,.86,.15,.045,9,9,.09,bsh,btn); V_=[]
    m+=tilt(back).move(0,.34,zb)
    B=Mesh()
    for y,xs in ((.55,(-.42,0,.42)),(.18,(-.62,-.21,.21,.62)),(-.2,(-.42,0,.42))):
        for x in xs: B+=lathe(cloth,[(.012,0),(0,.008)],5).rot(90,0,0).move(x*.33*.97,(y+1)*.43+.02,.092+.02*abs(x)**2)
    m+=tilt(B).move(0,.34,zb)
    for x in(-1,1):
        def wsh(U,V,a,y,z,x=x):
            t=(V+1)/2; f=(U+1)/2; prof=.70+.52*np.sin(np.clip(t*1.25+.12,0,1)*math.pi)**1.0-.10*t; dep=f*.27*prof; yy=y*(1-.13*f*f*t)-.050*(1-f)*t**4+.02*f*(1-t)-.045*np.abs(U)**6*t**5; return z+x*(.335+.055*f**2*(.4+t)-.035*(1-t)*(1-f)),yy,dep-.035
        wing=pad(cloth,.27,.50,.085,.012,6,6,.14,wsh); wing=orient(wing); m+=wing.map(lambda v:v+np.stack([v[:,0]*0,v[:,0]*0,-(v[:,1])*.19],1)).move(0,.655,zb-.035)
        # rolled arm: panel + roll + scroll face
        m+=pad(cloth,.56,.26,.085,.010,4,3,.12).rot(0,90,0).move(x*(W/2-.02),.36,.01)
        A=spline([(x*(W/2+.0),.635,zb-.01),(x*(W/2+.015),.645,-.08),(x*(W/2+.035),.625,.14),(x*(W/2+.045),.600,.285)],7); m+=sweep(cloth,A,ngon(.068,10,.86),[.80,.95,1.02,1.05,1.08,1.10,1.06],(0,1,0))
        fc=lathe(wood,[(.064,0),(.066,.008),(.054,.016),(.046,.012),(.034,.020),(.018,.026),(0,.028)],12).rot(90,0,0).move(A[-1][0],A[-1][1],A[-1][2]-.004); m+=fc
        m+=rs(sweep(wood,spline([(A[-1][0],.545,.288),(x*(W/2+.018),.47,.283),(x*(W/2+.004),.40,.283),(x*(W/2+.012),.30,.288)],6),rrect(.046,.024,.007),[.8,1.05,.95,.9,1.0,1.1],(0,0,1)),r)
    m+=pad(cloth,.665,.58,.17,.006,6,5,.07,pw=12).rot(-90,0,0).move(0,.335,.27)       # seat box
    m+=pad(cloth,.565,.60,.135,.030,7,6,.08,pw=11,shape=lambda U,V,x,y,z:(x,y,z-.024*np.exp(-((U-.1)**2+(V+.05)**2)*3)*(z>0)+.008*np.sin(x*17+y*9)*(1-U**2)*(1-V**2))).rot(-90,0,0).move(0,.462,.325)     # sat-in cushion
    m+=join([nail('brass',.0075,.005).rot(90,0,0).move(x,.292+.004*math.sin(i*2.1),.297) for i,x in enumerate(np.linspace(-.30,.30,13))])
    rail=[(0,.215),(.04,.200),(.08,.222),(.14,.238),(.24,.236),(.335,.215),(.335,.285),(0,.285)]; m+=rs(cut(wood,mirrorpts(rail),.030,.006),r).move(0,0,.285)
    m+=box(wood,.67,.05,.030,.006).move(0,.235,zb-.02)+box(wood,.028,.05,.54,.006).move(-.325,.235,0)+box(wood,.028,.05,.54,.006).move(.325,.235,0)
    # four legs, each caught in a different moment
    pose=[(1,1,.03,.055,28),(-1,1,-.015,.105,-12),(1,-1,.03,-.03,12),(-1,-1,.035,-.075,-24)]
    for i,(x,z,dx,dz,yaw) in enumerate(pose):
        a=np.array([x*.305,.27,.255 if z>0 else zb]); f=np.array([x*(.305+dx),.078,a[2]+dz]); k=(a+f)/2+np.array([x*.035,.035,.045*z]); P=spline([a,k,f*.75+k*.25+[0,-.02,-.01*z],f+[0,-.002,0]],6)
        m+=rs(limb(wood,P,[.050,.054,.044,.030,.024,.028],7,cap=False),r); m+=_claw_foot(wood,'horn',.30,seed+i*3,3 if z>0 else 3).rot(0,yaw+(0 if z>0 else (180-2*yaw if False else 0)),0).move(f[0],0,f[2]+.012)
    return m if s==1 else m.scale(s)
# ------------------------------------------------------------------ cupboards
def _knob(mat='brass',r=.014): return lathe(mat,[(r*.8,0),(r*.45,r*.4),(r*.45,r*.7),(r,r*1.2),(r*.9,r*1.75),(0,r*2.0)],8).rot(90,0,0)
def _door(w,h,mat,panel,r,t=.022,rows=1,knob=True,side=1,arch=False,hinge='iron_cast'):
    """frame-and-panel door, hinge edge at x=0, opens +z; spans x 0..w (side=1) or 0..-w (side=-1)"""
    m=Mesh(); s=min(.065,w*.2); m+=plank(mat,s,h,t,r,.004,.001).move(s/2,0,0)+plank(mat,s,h,t,r,.004,.001).move(w-s/2,0,0); ys=np.linspace(0,h-s,rows+1)
    for i,y in enumerate(ys): m+=plank(mat,w-2*s,s*(1.15 if i==0 else 1),t*.92,r,.003,.001).move(w/2,y,0)
    for a,b in zip(ys,ys[1:]):
        y0,y1=a+s,b+(0 if b<ys[-1] else 0); pw,ph=w-2*s,y1-y0; m+=shift(quad(panel,(s,y0,t*.05),(w-s,y0,t*.05),(w-s,y1,t*.05),(s,y1,t*.05)),r.uniform(),r.uniform()) if False else Mesh()
        q=box(panel,pw+.004,ph+.004,t*.35,.001).move(w/2,y0-.002,-t*.1); m+=rs(q,r) if panel!='wood_painted_floral' else shift(q,r.uniform(),r.uniform()); m+=moulding(mat,pw-.018,ph-.018,[(-.002,t*.12),(.002,t*.30),(.009,t*.44),(.010,t*.1)]).move(w/2,(y0+y1)/2,0)
    if knob: m+=_knob('brass',.013).move(w-s/2,h*.47,t/2)+cut('brass',[(-.008,-.018),(.008,-.018),(.010,.004),(0,.018),(-.010,.004)],.003,.0).move(w-s/2,h*.47-.05,t/2)
    if hinge: 
        for y in(h*.14,h*.86): m+=limb(hinge,[(0,y-.028,t/2),(0,y+.028,t/2)],.006,5)+cut(hinge,[(0,-.016),(.05,-.009),(.066,-.014),(.078,0),(.066,.014),(.05,.009),(0,.016)],.003,.0).move(0,y,t/2+.0015)
    return m if side>0 else m.scale(-1,1,1)
def _cornice(mat,w,d,r,s=1.):
    """front + side crown moulding, back flat at z=-d/2; base y=0"""
    pr=[(0,0),(.006,.0),(.010,.012),(.022,.020),(.026,.034),(.040,.044),(.046,.050),(.046,.064),(0,.066)]; m=Mesh(); t=tile(mat); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(np.array(pr),axis=0).T))])
    C=[lambda o:(-w/2-o,-d/2),lambda o:(-w/2-o,d/2+o),lambda o:(w/2+o,d/2+o),lambda o:(w/2+o,-d/2)]
    for k in range(3):
        V=[];U=[];F=[]
        for (o,y),l in zip(pr,L):
            for c in(C[k],C[k+1]): x,z=c(o*s); V.append((x,y*s,z)); U.append(((x if k==1 else z)/t+k*.3,l/t))
        for i in range(len(pr)-1): a=2*i; F+=[[a,a+1,a+3],[a,a+3,a+2]]
        m.add(mat,V,F,U)
    return m
def _plates(w,seed,h=.2):
    from props import kitchen as K
    return K.shelf_china(w,seed,h)
def cupboard(w=1.0,h=1.8,d=.45,seed=0,open=False,painted=True,fill=True):
    """quaint rustic painted two-storey cupboard. open=True: upper-right door ajar on shelves of crockery"""
    r=R(seed); m=Mesh(); W='wood_plank' if painted else 'wood_dark'; F='wood_painted_floral' if painted else 'wood_dark'; fr='wood_dark'; t=.026; y0=.11; yt=h-.09
    for x in(-1,1): m+=plank(W,t,yt-y0+.03,d-.02,r,.004,.002).move(x*(w/2-t/2),y0-.03,0)
    m+=plank(W,w-2*t,yt-y0,.014,r,.001,.0).move(0,y0,-d/2+.018)
    split=y0+(yt-y0)*.42; dz=d/2-.008
    for y in(y0,split,yt-t): m+=plank(fr,w,t*1.25,d-.004,r,.005,.001).move(0,y,0)
    m+=_cornice(fr,w,d,r).move(0,yt,0); m+=rs(box(fr,w,.012,d,.002),r).move(0,yt+.062,0)
    # scalloped crest and skirt
    cr=[(w*.5,0),(w*.5,.035),(w*.44,.055),(w*.36,.035),(w*.28,.045),(w*.20,.085),(w*.10,.080),(w*.05,.115),(0,.125)]; m+=rs(cut(F if painted else fr,mirrorpts(cr),.018,.004),r).move(0,yt+.060,d/2-.03)
    sk=[(0,.055),(w*.12,.050),(w*.2,.075),(w*.3,.080),(w*.38,.040),(w*.43,.0),(w*.5,0),(w*.5,y0),(0,y0)]; m+=rs(cut(fr,mirrorpts(sk),.022,.004),r).move(0,0,d/2-.014)
    for x in(-1,1): m+=rs(cut(fr,[(-d/2+.01,0),(-d/2+.09,0),(-d/2+.13,.05),(d/2-.13,.05),(d/2-.09,0),(d/2-.02,0),(d/2-.02,y0),(-d/2+.01,y0)],.022,.004),r).rot(0,90,0).move(x*(w/2-.012),0,0)
    st=.05
    for x in(-1,0,1): m+=plank(fr,st*(1 if x else .7),yt-y0-t,.022,r,.003,.001).move(x*(w/2-st/2),y0+t,dz-.012)
    iw=(w-2*st-.7*st)/2
    for lo,hi,top in((y0+t*1.25,split,0),(split+t*1.25,yt-t,1)):
        for x in(-1,1):
            op=0
            if open and top and x>0: op=108+r.uniform(-8,8)
            elif open and top: op=r.uniform(4,14)
            D=_door(iw-.006,hi-lo-.006,fr if painted else W,F,r,rows=1 if not top else 2).rot(0,0,0); D=D if x<0 else _door(iw-.006,hi-lo-.006,fr if painted else W,F,r,rows=1 if not top else 2,side=-1)
            hx=x*(w/2-st); m+=D.rot(0,-op if x<0 else op,0).move(hx,lo+.003,dz+.004)
    H=yt-t-split-t*1.25; ys=[split+t*1.25+H*q for q in(1/3,2/3)]
    for y in ys: m+=plank(W,w-2*t,.018,d-.07,r,.003,.001).move(0,y-.018,-.01)
    if fill and open:
        for y,hh in zip([split+t*1.25,*ys],[H/3-.03]*3): m+=_plates(w*.44,seed+int(y*50),hh).move(w*.23,y,-.02)
    return m
def wall_cupboard(w=.55,h=.62,d=.20,seed=0,open=False,painted=True,fill=True):
    """hangs on the wall: back at z=0, y=0 is the tip of its bottom bracket"""
    r=R(seed); m=Mesh(); F='wood_painted_floral' if painted else 'wood_dark'; fr='wood_dark'; t=.02; b=.09; z=d/2
    for x in(-1,1): m+=rs(cut(fr,[(0,b),(0,h-.05),(d,h-.05),(d,b),(d*.86,b*.86),(d*.80,b*.45),(d*.5,b*.42),(d*.24,0),(0,.0)],t,.003,vert=True),r).rot(0,-90,0).move(x*(w/2-t/2),0,0)
    m+=plank(fr,w-t,h-.05,.012,r,.001,0).move(0,b*.3,.007)+plank(fr,w-t,.018,d-.01,r,.003,.001).move(0,b,z)+plank(fr,w-t,.018,d-.01,r,.003,.001).move(0,h-.07,z)+plank(fr,w-2*t,.014,d-.05,r,.002,.001).move(0,b+(h-b)*.47,z-.01)
    m+=_cornice(fr,w,d,r,.8).move(0,h-.052,z)+rs(box(fr,w+.004,.010,d+.002),r).move(0,h-.010,z); H=h-.07-b-.018; iw=w/2-t-.003
    for x in(-1,1): op=(112 if x>0 else 9) if open else (r.uniform(0,3)); m+=_door(iw,H-.006,fr,F,r,.018,side=1 if x<0 else -1).rot(0,-op if x<0 else op,0).move(x*(w/2-t),b+.021,d-.004)
    for x in np.linspace(-w*.36,w*.36,5): m+=limb(fr,[(x,b*.62,.012),(x,b*.68,.05)],[.007,.009],6)
    if fill and open: m+=_plates(w*.42,seed+1,H*.42).move(w*.21,b+.018,z)+_plates(w*.42,seed+2,H*.36).move(w*.21,b+(h-b)*.47+.014,z)
    return m
def shelf_wall(w=1.0,n=2,seed=0,mat='wood_rough',gap=.34,d=.22,bracket='iron'):
    """n shelves on brackets. back z=0, lowest bracket tip y=0, first shelf top at y=.20 then every `gap`"""
    r=R(seed); m=Mesh(); t=.028
    for i in range(n):
        y=.20+i*gap; m+=board(mat,w,d,t,r,.007,5,.006,.005).rot(0,0,r.normal(0,.5)).move(0,y-t,d/2+.004)
        k=2 if w<1.3 else 3
        for x in np.linspace(-w/2+.12,w/2-.12,k):
            if bracket=='iron':
                m+=sweep('iron_cast',[(x,y-t-.003,.0),(x,y-t-.003,d*.86)],rrect(.022,.006,.001),1,(0,1,0))+sweep('iron_cast',[(x,y-t,.004),(x,y-.19,.004)],rrect(.022,.006,.001),1,(0,0,1)); P=spline([(x,y-.175,.006),(x,y-.13,.055),(x,y-.085,.045),(x,y-.075,.085),(x,y-t-.012,d*.80)],9); m+=sweep('iron_cast',P,rrect(.014,.006,.001),1,(1,0,0)).map(lambda v:v)
            else: m+=rs(cut(mat,[(0,0),(0,-.165),(.03,-.165),(.05,-.10),(d*.45,-.06),(d*.6,-.035),(d*.86,-.035),(d*.86,0)],.026,.004),r).rot(0,-90,0).move(x,y-t,0)
    return m
def bookshelf_plain(w=1.0,h=1.9,filled=True,seed=0,d=.28,mat='wood_dark',shelves=None):
    r=R(seed); m=Mesh(); t=.028; y0=.08; n=shelves or max(2,round((h-.2)/.31)); H=h-.075-y0; g=H/n
    for x in(-1,1): m+=plank(mat,t,h-.06,d,r,.005,.002).move(x*(w/2-t/2),0,0)
    m+=plank(mat,w-t,h-.1,.012,r,.001,0).move(0,.04,-d/2+.010); m+=rs(cut(mat,mirrorpts([(0,.035),(w*.25,.03),(w*.38,0),(w*.5-.01,0),(w*.5-.01,y0),(0,y0)]),.018,.004),r).move(0,0,d/2-.02)
    for i in range(n+1): m+=board(mat,w-2*t+.004,d-.02,.024,r,.003,4,.004,.006 if i<n else .0).move(0,y0+g*i-.024+.012,.004)
    m+=_cornice(mat,w,d,r,.8).move(0,h-.062,0)+rs(box(mat,w,.01,d,.002),r).move(0,h-.012,0)
    if filled:
        for i in range(n): 
            f=.94 if r.random()>.15 else .72; m+=book_row(w-2*t-.01,g-.05,d-.05,seed*31+i,f).move(0,y0+g*i+.009,.006)
    return m
def bookshelf_root(w=1.8,h=2.1,seed=0,d=.34,rows=6,filled=True):
    """HERO: shelves grown out of tangled roots, crammed with crooked books. back z=0 against the wall"""
    r=R(seed); m=Mesh(); B='root_bark'; zc=d*.46; ys=np.concatenate([[.10],np.linspace(.40,h-.32,rows-1)+r.normal(0,.02,rows-1)])
    def edge(s,y): return s*(w/2-.05+.05*math.sin(y*2.6+seed+s)+.035*math.sin(y*6.1+s*2))
    shelfline=[]
    for i,y in enumerate(ys):   # each shelf = a flat slab of heartwood with a gnarled root lip
        n=6; x=np.linspace(edge(-1,y)+.02,edge(1,y)-.02,n); yy=y+.022*np.sin(x*3.1+i*1.7+seed)+.012*np.sin(x*8+i); shelfline.append((x,yy)); s=1+r.normal(0,.04,n)
        m+=rs(sweep('wood_dark',np.stack([x,yy-.014,np.full(n,zc-.01)],1),rrect(d*.86,.030,0),np.stack([s,np.ones(n)],1),(0,1,0)),r)
        X=np.linspace(edge(-1,y)-.05,edge(1,y)+.05,10); Yl=np.interp(X,x,yy)-.022+r.normal(0,.008,10); m+=limb(B,np.stack([X,Yl,d*.86+r.normal(0,.012,10)],1),np.clip(.027+.013*np.sin(X*5+i)+r.normal(0,.005,10),.016,.05),6)
    for s in(-1,1):   # trunk-like sides: three twisted roots each
        for k in range(4):
            q=np.linspace(-.02,h+(.08 if k<2 else -.12),10); ph=k*2*math.pi/4+r.uniform(0,.5); tw=2.2+r.uniform(-.4,.4); x=np.array([edge(s,y) for y in q])+.050*np.cos(q*tw+ph)*s+.09*s*np.exp(-q/.16)*(1+.4*k%2); z=zc+.115*np.sin(q*tw+ph)+.02*r.normal(size=10)*0+.05*np.exp(-q/.14); rad=(.050-.017*q/h)*r.uniform(.75,1.1)*(1+.5*np.exp(-q/.10)); rad[-1]*=.35; m+=limb(B,np.stack([x,q,np.clip(z,.03,1)],1),rad,6,cap=False)
    for i in range(9):    # crown: roots knotting over the top and running up into the wall
        a=r.uniform(-1,1); b=np.clip(a+r.uniform(-.9,.9),-1.05,1.05); P=spline([(a*w*.45,h-.20+r.uniform(-.05,.05),zc+r.uniform(-.05,.12)),((a+b)/2*w*.45,h+r.uniform(-.03,.10),zc+r.uniform(-.02,.13)),(b*w*.47,h-.05+r.uniform(-.08,.22),r.uniform(.04,.16))],6); m+=limb(B,P,np.linspace(.040,.010,6)*r.uniform(.7,1.25),5,cap=False)
    for i in range(6):   # diagonal strands between shelves, in front of the books
        k=r.integers(0,rows-1); x0=r.uniform(-.42,.42)*w; x1=np.clip(x0+r.uniform(-.28,.28),-w*.44,w*.44); y0,y1=ys[k],ys[k+1]+.0; P=spline([(x0,y0-.01,d*.88),((x0+x1)/2+r.uniform(-.05,.05),(y0+y1)/2,d*.90+.035),(x1,y1-.02,d*.88)],6); m+=limb(B,P,np.array([.018,.013,.011,.010,.012,.017])*r.uniform(.8,1.4),5,cap=False)
    for i in range(9):   # fine tendrils: cut-out cards off the crown, the lips and the sides
        s=r.choice([-1,1]); cw=r.uniform(.22,.36); ch=r.uniform(.35,.62); k=int(r.integers(1,4))
        if i<5: x,y,zz=(i-2)*w*.20+r.uniform(-.05,.05),h-.02+r.uniform(-.04,.08)-ch,d*.80+r.uniform(0,.05); ch*=.8
        else: y=ys[int(r.integers(2,rows))]+.02-ch; x,zz=s*(w/2-.06)+r.uniform(-.04,.04),d*.93+r.uniform(0,.03)
        m+=card('roots_hang_%d'%k,cw,ch).rot(0,r.uniform(-25,25),0).move(x,y,zz)
    for s in(-1,1): m+=card('roots_flat',.75,.95).move(s*w*.36,h-.62,.03)
    for i in range(7):   # toes on the floor
        a=r.uniform(-1,1); s=np.sign(a); x=s*(w/2-.02)+r.uniform(-.05,.05) if abs(a)>.4 else a*w*.9; P=spline([(x,.09,d*.7),(x+s*.06+r.uniform(-.05,.05),.035,d+.07),(x+s*.14+r.uniform(-.08,.08),.005,d+r.uniform(.12,.24))],5); m+=limb(B,P,[.040,.034,.026,.017,.004],5,cap=False)
    if filled:
        for i in range(rows):
            x,yy=shelfline[i]; top=(ys[i+1] if i<rows-1 else h-.08)-ys[i]-.055; W=x[-1]-x[0]-.05
            bk=book_row(W,top,d*.72,seed*17+i,.95,hmin=.55); lo=np.array([x[0]+.025+W/2,0,d*.42]); bk=bk.map(lambda v:v+lo); m+=bk.map(lambda v:v+np.stack([v[:,0]*0,np.interp(v[:,0],x,yy)+.002,v[:,0]*0],1))
    return m
# ------------------------------------------------------------------ beds
def _bedding(w,l,h,blanket,seed,over=.18,pillow='cloth_linen',np_=1,turn=True,amp=.028,cover=.76,rumple=.014,cuddle=.05,mat='cloth_linen',th=.14):
    """mattress + blanket with folds + pillows. long axis z, head at -z. top of mattress at y=h"""
    r=R(seed); m=pad(mat,w,l,th,.012,5,6,.05).rot(-90,0,0).move(0,h-th/2,l/2)
    L=l*cover; ph=r.uniform(0,6,4)
    def top(x,z): return cuddle*np.exp(-((x-.12*w*math.sin(ph[0]))/(w*.30))**2)*(.6+.4*np.sin(z*3.1+ph[1]))+cuddle*.55*np.exp(-((x+.18*w)/(w*.12))**2-((z-L*.1)/(L*.3))**2)
    b=drape(blanket,w+.004,L-.07,h+.020,over,seed,10,11,.040,amp,top,overz=.12,rumple=rumple,sides=(1,1,1,0)); b=b.map(lambda v:np.stack([v[:,0],v[:,1],np.minimum(v[:,2],L/2-.045+.006*np.sin(v[:,0]*19))],1)); m+=b.move(0,0,l/2-L/2-.005)
    if turn:   # sheet folded back over the blanket: same cloth surface, lifted, wavy front edge
        f=drape(pillow,w+.004,L-.07,h+.020,over,seed,10,11,.040,amp,top,overz=.12,rumple=rumple,sides=(1,1,1,0),rows=(-3,None),lift=.013); z1=max(v[:,2].max() for v,_,_ in f.parts.values()); f=f.map(lambda v:v+np.stack([v[:,0]*0,.010*np.sin(v[:,0]*14+ph[2])*(v[:,2]>z1-.03)+.004,(v[:,2]>z1-.03)*(.020*np.sin(v[:,0]*8+ph[3])+.012*np.sin(v[:,0]*19+ph[1]))],1)); m+=f.move(0,0,l/2-L/2-.005)
    for i in range(np_):
        pw=min(.62,w/np_*.92); x=(i-(np_-1)/2)*w/np_*.98; m+=cushion(pillow,pw,.15,.36,seed+i*7,6).rot(r.uniform(8,16),r.normal(0,8),r.normal(0,3)).move(x,h+.0,-l/2+.22)
    return m
def bunk_bed(seed=0,l=1.35,w=.66,mats=('cloth_patch','cloth_red_felt'),mat='wood_dark'):
    """gnome bunk (long axis z, head at -z, ladder on +x side). blankets with folds, pillow each"""
    r=R(seed); m=Mesh(); H=1.62; hs=(.34,1.02); X,Z=w/2+.03,l/2+.03
    for x in(-1,1):
        for z in(-1,1):
            hh=H if z<0 else H-.10; m+=rs(turned(mat,[(.030,0),(.040,.02),(.040,.07),(.028,.11),(.030,hs[0]+.10),(.022,hs[0]+.14),(.034,hs[0]+.25),(.022,hs[0]+.36),(.030,hs[1]-.10),(.030,hs[1]+.10),(.022,hs[1]+.13),(.032,hs[1]+.24),(.020,hh-.09),(.034,hh-.065),(.018,hh-.045),(.036,hh-.005),(.024,hh+.035),(0,hh+.055)],7),r).move(x*X,0,z*Z)
    for k,h in enumerate(hs):
        for x in(-1,1): m+=beam(mat,(x*X,h,-Z),(x*X,h,Z),.030,.11,.007,(0,1,0),n=3,bow=-.006,seed=seed+k*2+x)
        for z in(-1,1): m+=beam(mat,(-X,h,z*Z),(X,h,z*Z),.11,.028,.006,(0,0,1),seed=seed+k*5+z)
        for i,zz in enumerate(np.linspace(-l/2+.1,l/2-.1,5)): m+=beam(mat,(-X,h-.03,zz),(X,h-.03,zz),.07,.014,.0,(0,1,0),seed=seed+i)
        # head and foot boards with a heart / clover hole
        for z in(-1,1):
            q=.30 if z<0 else .17; p=[(0,.04),(X-.02,.04),(X-.02,q*.72),(X*.72,q*.80),(X*.45,q*1.06),(0,q*1.12)]; a=np.linspace(0,2*math.pi,10,endpoint=False); hole=[(.030*(math.sin(t)**3)*1.15,.03*(.8125*math.cos(t)-.3125*math.cos(2*t)-.125*math.cos(3*t)-.0625*math.cos(4*t))+q*.62) for t in a]
            m+=rs(cut(mat,mirrorpts(p),.020,.004,holes=[hole] if z<0 else ()),r).move(0,h,z*Z)
        m+=_bedding(w,l,h+.12,mats[k%len(mats)],seed*3+k,.09 if k==0 else .07,np_=1,amp=.014,cover=.70,cuddle=.035,th=.12)
        m+=beam(mat,(X,h+.26,-Z),(X,h+.26,-l*.02),.018,.05,.005,(0,1,0),seed=seed+3)+beam(mat,(X,h+.05,-l*.02),(X,h+.29,-l*.02),.05,.02,.005,(1,0,0),seed=seed+4) if k else Mesh()
    lx=X+.055   # ladder
    for z in(.10,.40): m+=beam(mat,(lx+.13,0,z*l*1.0),(lx-.02,hs[1]+.12,z*l*1.0),.034,.026,.006,(0,0,1),seed=seed+int(z*50))
    for i,y in enumerate((.22,.46,.70,.93)): x=lx+.13-(y/(hs[1]+.12))*.15; m+=limb(mat,[(x,y,.075*l),(x+.004,y+r.normal(0,.004),.25*l),(x,y,.425*l)],[.011,.014,.011],7)
    return m
def bed_double(w=1.5,l=2.0,variant='fancy',seed=0,blanket=None):
    """variant fancy | faun (branches and wicker, three pillows, w>=1.9) | filthy (ogre: 3 m long log frame under sheepskins and sackcloth). head at -z"""
    r=R(seed); m=Mesh()
    if variant=='filthy':
        w,l=(max(w,2.0),max(l,3.0)); B='bark_oak'; h=.52
        for x in(-1,1): m+=limb(B,spline([(x*(w/2+.03),.30,-l/2-.16),(x*(w/2+.06),.33,-l*.2),(x*(w/2+.04),.29,l*.2),(x*(w/2+.05),.31,l/2+.17)],8),[.105,.11,.10,.115,.105,.10,.11,.10],9,cap=False); 
        for x in(-1,1):
            for z in(-1,1): m+=lathe('end_grain',[(.104,0),(.09,.012),(0,.014)],9,uv_rep=1).rot(z*90,0,0).move(x*(w/2+.035),.305,z*(l/2+.165))
        for z in(-1,1): 
            m+=limb(B,spline([(-w/2-.24,.42,z*(l/2+.02)),(0,.40+r.normal(0,.02),z*(l/2+.05)),(w/2+.22,.43,z*(l/2+.02))],7),[.09,.095,.10,.09,.10,.09,.085],9,cap=False)
            for x in(-1,1): m+=lathe('end_grain',[(.088,0),(.07,.012),(0,.014)],9).rot(0,0,-x*90).move(x*(w/2+.225),.425,z*(l/2+.02)); m+=limb(B,[(x*(w/2-.02)+r.normal(0,.02),0,z*(l/2-.03)),(x*(w/2-.0),.28,z*(l/2-.02)),(x*(w/2+.02),1.15 if z<0 else .62,z*(l/2+.02+(.10 if z<0 else 0)))],[.12,.105,.085],8); m+=join([ring('rope',.115,.012,8,3,axis='y').rot(0,0,q*14).move(x*(w/2+.02),.36+q*.022,z*(l/2+.01)) for q in(-1,0,1)])
        for y in(.68,.92): m+=limb(B,spline([(-w/2-.12,y,-l/2-.09),(0,y+.03,-l/2-.10),(w/2+.12,y-.02,-l/2-.09)],6),[.055,.06,.05,.055,.06,.05],8)
        m+=drape('straw',w-.04,l-.06,h-.05,.13,seed+1,7,9,.09,.03,rumple=.05,thick=.02)
        m+=drape('cloth_sack',w*.80,l*.55,h+.05,.26,seed+2,9,10,.08,.05,lambda x,z:.09*np.exp(-(x/.5)**2-(z/.6)**2),rumple=.045).rot(0,7,0).move(.12,0,l*.17)
        for i in range(5):
            a=r.uniform(-20,20)+90*(i%2); m+=_pelt(1.15*r.uniform(.85,1.15),.82,seed+i).rot(0,a,0).move((-.45+.9*(i%2))*w*.42+r.normal(0,.05),h+.03+.018*i,-l*.40+l*.19*i+r.normal(0,.04))
        m+=cloak_heap('cloth_sack',seed+5,.95,.24).rot(0,20,0).move(-w*.22,h+.06,-l*.36)+cushion('cloth_sack',.85,.26,.50,seed+6,6).rot(12,-6,4).move(w*.20,h+.05,-l*.37); return m
    if variant=='faun':
        w=max(w,1.9); B='bark_pale'; h=.44; wk='wicker'
        for x in(-1,1):
            for z in(-1,1): H=1.05 if z<0 else .70; P=spline([(x*(w/2+.02)+r.normal(0,.015),0,z*(l/2+.02)),(x*(w/2+.05),H*.35,z*(l/2+.03)),(x*(w/2+.02),H*.7,z*(l/2+.02)),(x*(w/2+.06)+r.normal(0,.03),H,z*(l/2+.05))],7); m+=limb(B,P,np.array([.052,.046,.044,.042,.040,.036,.026]),8); m+=limb(B,spline([P[4],P[5]+[x*.07,.03,0],P[6]+[x*.17,.10,z*.02]],4),[.022,.018,.013,.005],6,cap=False); m+=limb(B,spline([P[5],P[6]+[-x*.06,.06,0],P[6]+[-x*.07,.20,-z*.03]],4),[.020,.016,.011,.004],6,cap=False)
            m+=limb(B,spline([(x*(w/2+.04),.30,-l/2-.05),(x*(w/2+.055),.33,0),(x*(w/2+.04),.30,l/2+.05)],7),[.038,.042,.040,.044,.040,.042,.036],8)
        for z,H in((-1,.92),(1,.58)):
            for q in(.30,H): m+=limb(B,spline([(-w/2-.06,q,z*(l/2+.03)),(0,q+(.10 if q>.5 and z<0 else .015),z*(l/2+.035)),(w/2+.06,q,z*(l/2+.03))],7),[.030,.034,.032,.035,.032,.034,.028],7)
            n=11
            for i in range(n): x=(i-(n-1)/2)*w/(n+.2); m+=limb(B,spline([(x,.30,z*(l/2+.03)),(x+r.normal(0,.03),(.3+H)/2,z*(l/2+.03)+.025*(-1)**i),(x*1.02+r.normal(0,.02),H+(.08*(1-(2*x/w)**2) if z<0 else 0),z*(l/2+.03))],4),[.014,.011,.011,.013],5,cap=False)
        m+=_bedding(w-.04,l-.02,h+.10,blanket or 'cloth_green',seed,.20,np_=3,amp=.030,rumple=.018,cuddle=.06,th=.18); m+=drape('cloth_patch',w*.55,l*.26,h+.17,.16,seed+3,7,6,.05,.03,rumple=.03).rot(0,-14,0).move(.18,0,l*.30)
        return m
    W='wood_fancy'; h=.50; X,Z=w/2+.03,l/2+.03
    for x in(-1,1):
        for z in(-1,1): H=1.18 if z<0 else .72; m+=rs(turned(W,[(0,0),(.034,0),(.050,.02),(.050,.05),(.030,.08),(.040,.12),(.040,.20),(.040,.44),(.028,.47),(.046,.52),(.050,H*.72),(.030,H*.84),(.044,H*.87),(.026,H*.90),(.050,H*.965),(.030,H*1.02),(0,H*1.05)],9),r).move(x*X,0,z*Z)
        m+=beam(W,(x*X,.34,-Z),(x*X,.34,Z),.034,.17,.010,(0,1,0),seed=seed+x)
    for z,b,H in((-1,.30,.98),(1,.24,.58)):
        p=[(0,b),(X-.03,b),(X-.03,H*.86),(X*.80,H*.88),(X*.62,H*1.02),(X*.40,H*1.03),(X*.22,H*1.15),(0,H*1.19)]; m+=rs(cut(W,mirrorpts(p),.036,.008),r).move(0,0,z*Z)
        pw,ph=X*1.36,H*.80-b-.10; m+=moulding(W,pw,ph,[(-.004,.0),(.004,.012),(.016,.014),(.024,.0)]).rot(0,180 if z>0 else 0,0).move(0,b+.08+ph/2,z*Z+.018)+(moulding(W,pw,ph,[(-.004,.0),(.004,.012),(.016,.014),(.024,.0)]).move(0,b+.08+ph/2,z*Z+.018) if z>0 else Mesh()); s=.018*z+.012*z if z>0 else .018
        m+=lathe(W,[(.060,0),(.060,.010),(.044,.014),(.036,.008),(.018,.020),(0,.024)],12).rot(90,0,0).move(0,H*1.04,z*Z+.016)
    m+=_bedding(w,l,h+.10,blanket or 'cloth_blue',seed,.24,np_=2,amp=.028,cuddle=.05,th=.22); return m
def _pelt(l,w,seed):
    """sheepskin: ragged woolly sheet with leg flaps"""
    r=R(seed); n,k=18,8; th=np.linspace(0,2*math.pi,n+1); o=1+.16*np.cos(4*th+.8)+.07*np.cos(9*th+seed)+r.normal(0,.035,n+1); o[-1]=o[0]; V=[(0,.055,0)];U=[(0,0)];F=[];t=tile('fur_wool')
    for j,q in enumerate((.45,.82,1.0,1.0)):
        for i in range(n): a=th[i]; x,z=math.cos(a)*l/2*o[i]*q,math.sin(a)*w/2*o[i]*q; y=(.058,.050,.024,-.03)[j]+r.normal(0,.012)*(j<2); V.append((x,y,z)); U.append((x/t,z/t+(j==3)*.05))
    for i in range(n): F.append([0,1+(i+1)%n,1+i])
    for j in range(3):
        for i in range(n): a=1+j*n+i;b=1+j*n+(i+1)%n; F+=[[a,b,b+n],[a,b+n,a+n]]
    return Mesh().add('fur_wool',V,F,U)
def pelt(l=1.1,w=.8,seed=0): return _pelt(l,w,seed).move(0,.02,0)
def wardrobe(w=1.1,h=2.0,d=.55,open=False,seed=0,mat='wood_fancy',clothes=('cloth_tweed','cloth_red_velvet','cloth_mustard','cloth_green','cloth_purple_felt')):
    r=R(seed); m=Mesh(); t=.026; y0=.12; dr=.20; yt=h-.12; W=mat
    for x in(-1,1): m+=plank(W,t,yt-y0,d-.02,r,.004,.001).move(x*(w/2-t/2),y0,0)+turned(W,[(0,0),(.030,0),(.045,.03),(.045,.06),(.026,.09),(.034,.10),(.034,y0),(0,y0)],10).move(x*(w/2-.05),0,d/2-.06)+turned(W,[(0,0),(.030,0),(.045,.03),(.045,.06),(.026,.09),(.034,.10),(.034,y0),(0,y0)],8).move(x*(w/2-.05),0,-d/2+.06)
    m+=plank('wood_dark',w-2*t,yt-y0,.014,r,.001,0).move(0,y0,-d/2+.02)
    for y in(y0,y0+dr,yt-t): m+=plank(W,w,t,d,r,.006,.001).move(0,y,0)
    m+=_cornice(W,w,d,r,1.2).move(0,yt,0)+rs(box(W,w,.012,d,.002),r).move(0,yt+.072,0); cr=[(w*.44,0),(w*.42,.045),(w*.34,.04),(w*.24,.07),(w*.12,.14),(.03,.15),(0,.17)]; m+=rs(cut(W,mirrorpts(cr),.022,.005),r).move(0,yt+.078,d/2-.03)+lathe(W,[(.036,0),(.034,.008),(.02,.012),(.014,.022),(0,.026)],10).rot(90,0,0).move(0,yt+.150,d/2-.02)
    m+=plank(W,w-2*t-.02,dr-t-.012,.022,r,.004,.001).move(0,y0+t+.006,d/2-.012)+moulding(W,w-2*t-.12,dr-t-.075,[(-.002,.0),(.003,.008),(.012,.009),(.016,0)]).move(0,y0+t+.006+(dr-t-.012)/2,d/2-.001)
    for x in(-1,1): m+=_knob('brass',.017).move(x*w*.25,y0+dr*.55,d/2)
    lo=y0+dr+t+.003; H=yt-t-lo-.004; iw=w/2-t-.004
    for x in(-1,1): op=(r.uniform(95,118) if x>0 else r.uniform(50,75)) if open else r.uniform(0,2); m+=_door(iw,H,W,W,r,.026,rows=2,side=1 if x<0 else -1,hinge='brass').rot(0,-op if x<0 else op,0).move(x*(w/2-t),lo,d/2-.006)
    if open:
        yr=yt-.12; m+=limb('brass',[(-w/2+t,yr,-.02),(w/2-t,yr,-.02)],.010,7); n=int((w-.2)/.12); x=-w/2+.13
        for i in range(n):
            if r.random()<.14: x+=.12; continue
            L=min(r.uniform(.72,1.05),max(.35,H-.22)); c=clothes[r.integers(len(clothes))]; g=garment(c,[(0,.022,0),(-.018,.10,.05),(-.05,.19,.14),(-.20,.205,.35),(-L*.6,.215,.6),(-L,.235,.8)],seed*5+i,5,15,.26,.30,slit=False); m+=g.move(0,0,-.04).rot(0,90+r.normal(0,9),0).move(x,yr-.045,-.02); m+=limb('iron_cast',spline([(0,-.05,0),(0,-.015,0),(.016,.004,0),(0,.020,0),(-.012,.010,0)],6),.0028,4,cap=False).rot(0,90,0).move(x,yr,-.02); x+=.115
        m+=cloak_heap(clothes[seed%len(clothes)],seed+3,.42,.10).move(.15,y0+dr+t,-.02)
    return m
# ------------------------------------------------------------------ cloaks, hats, hangings
def hat_stand(seed=0,h=1.75,mat='wood_dark'):
    """bentwood stand, 12 hooks in three tiers (hook tips: see hat_hooks())"""
    r=R(seed); m=rs(turned(mat,[(0,.12),(.020,.12),(.032,.15),(.030,.22),(.020,.26),(.030,.30),(.030,.32),(.019,.35),(.022,.6),(.024,.8),(.018,1.02),(.030,1.05),(.030,1.07),(.018,1.10),(.022,1.3),(.018,h-.16),(.030,h-.13),(.018,h-.10),(.026,h-.06),(.034,h-.035),(.026,h-.008),(.008,h+.012),(0,h+.02)],10),r)
    for i in range(4): P=spline([(.02,.26,0),(.11,.285,0),(.19,.17,0),(.25,.035,0),(.32,.020,0),(.335,.05,0)],9); m+=rs(limb(mat,P,[.015,.017,.018,.018,.017,.017,.017,.016,.010],7),r).rot(0,90*i+45+r.normal(0,2),0)
    for (x,y,z,a,t) in hat_hooks(h): 
        o=.17 if t else .12; k=math.radians(a); P=spline([(.012,-.13,0),(.05,-.12,0),(o*.72,-.06,0),(o,.0,0),(o+.012,.028,0)],6); m+=(limb(mat,P,[.010,.011,.011,.011,.010,.009],5,cap=False)+sphere(mat,.014,6,3).move(o+.013,.022,0)).rot(0,-a,0).move(0,y,0)
    return m
def hat_hooks(h=1.75):
    """[(x,y,z,angle,tier)] of the 12 hook tips"""
    o=[]
    for t,(y,R_,ph) in enumerate(((h-.02,.13,0),(h-.32,.18,45),(h-.62,.18,0))):
        for i in range(4): a=math.radians(90*i+ph); o.append((math.cos(a)*R_,y,math.sin(a)*R_,90*i+ph,t))
    return o
def coat_hanging(material='cloth_tweed',seed=0,l=1.1,hood=True,hook=False,w=.22):
    """cloak on a peg: back at z=0, y=0 is the HOOK point, hangs down to -l"""
    r=R(seed); q=r.uniform(.9,1.1); P=[(-.0,.016,0),(-.03,.045,.10),(-.09,w*.62,.30),(-.20,w*.86,.55),(-l*.45,w*.95*q,.85),(-l*.75,w*1.05*q,1.0),(-l*.92,w*1.12*q,1.05),(-l,w*1.16*q,1.05)]
    m=garment(material,P,seed,int(r.integers(7,10)),30,.42,.42)
    if hood:   # hood flopped forward + collar roll
        a=np.linspace(-1.9,1.9,11); G=np.array([np.stack([np.sin(a)*rx*(1+.06*np.sin(a*5+seed)),np.full(11,y)+dy*np.cos(a),np.cos(a)*rz+oz],1) for y,rx,rz,oz,dy in ((-.20,.115,.085,.055,-.05),(-.15,.118,.088,.058,-.03),(-.08,.090,.070,.045,0),(-.025,.040,.040,.022,.004))]); m+=sheet(material,G,.012)
    m+=ring('brass',.016,.004,8,4).scale(1.2,1,1).move(0,-.115,.135)
    if hook: m+=limb('iron_cast',spline([(0,.03,0),(0,.02,.05),(0,-.012,.065),(0,.015,.09)],6),.006,5)+lathe('iron_cast',[(.022,0),(.018,.006),(0,.007)],7).rot(90).move(0,.03,0)
    return m
def cloak_heap(material='cloth_tweed',seed=0,s=.75,h=.20):
    """dropped cloak / rag heap"""
    n=15; q=np.linspace(-1,1,n); X,Z=np.meshgrid(q,-q); a=np.arctan2(Z,X); rr=np.maximum(np.abs(X),np.abs(Z)); rn=np.hypot(X,Z)+1e-9; x,z=X/rn*rr,Z/rn*rr; o=1+.16*np.sin(3*a+seed)+.10*np.sin(5*a+seed*2.1)+.05*np.sin(9*a+seed)
    p=np.stack([x.ravel()*2.1+seed*3.7,x.ravel()*0,z.ravel()*2.1],1); f=(ridge(p,2)*.55+.35*ridge(p*[2.1,1,1.6]+5,2)).reshape(X.shape); dome=np.clip(1-rr**1.7,0,1)
    y=h*(dome*(.62+.5*f)+.10*(f+1)*(1-rr**6)*(rr>.5)); y=np.maximum(y,.004); y[rr>.999]=.002
    P=np.stack([x*o*s/2,y,z*o*s/2],-1); return sheet(material,P,back=False)
def picture_frame(material='portrait_1',w=.4,h=.5,style='gold',seed=0):
    """framed picture for ANY picture material. back at z=0, y=0 is the bottom edge. style gold | wood | bark | thin"""
    m=quad(material,(-w/2,0,.012),(w/2,0,.012),(w/2,h,.012),(-w/2,h,.012),uv='fit' if isfit(material) else None); r=R(seed)
    if _matcache().get(material,{}).get('mode')=='cutout': m+=quad('wood_dark',(-w/2,0,.008),(w/2,0,.008),(w/2,h,.008),(-w/2,h,.008))   # ragged parchment on a board
    if style=='bark':
        for s in(-1,1):
            m+=limb('bark_oak',spline([(-w/2-.08,h/2+s*(h/2+.012),.022),(0,h/2+s*(h/2+.014)+r.normal(0,.006),.026),(w/2+.08,h/2+s*(h/2+.012),.022)],6),[.017,.021,.018,.021,.019,.015],7); m+=limb('bark_oak',spline([(s*(w/2+.012),-.08,.03),(s*(w/2+.014)+r.normal(0,.006),h/2,.032),(s*(w/2+.012),h+.08,.03)],6),[.016,.020,.018,.02,.018,.014],7)
            for q in(0,h): m+=join([ring('rope',.024,.0045,8,4,axis='x').rot(0,45*z*1.0,45).move(s*(w/2+.012),q+(-.012 if q==0 else .012),.028) for z in(-1,1)])
        return m.move(0,.03,0)
    pr={'gold':[(-.004,.013),(.004,.018),(.008,.026),(.018,.022),(.026,.026),(.040,.044),(.048,.046),(.055,.038),(.062,.030),(.064,.0)],'wood':[(-.004,.013),(.006,.018),(.012,.026),(.034,.030),(.046,.022),(.050,.0)],'thin':[(-.003,.013),(.004,.020),(.016,.020),(.018,0)]}[style]; mt={'gold':'gold','wood':'wood_dark','thin':'wood_fancy'}[style]
    if style=='gold': m+=moulding('wood_dark',w,h,pr[:4]).move(0,h/2,0)+moulding(mt,w,h,pr[3:]).move(0,h/2,0)
    else: m+=grain(grain(moulding(mt,w,h,pr))).move(0,h/2,0)
    if style=='gold':
        for x in(-1,1):
            for y in(0,1):
                c=np.array([x*(w/2+.034),y*h+(.034 if y else -.034),.040]); m+=lump(mt,.028,.014,.028,8,4,seed+3,.05).rot(90,0,0).move(*(c-[0,0,.006])); 
                for q in(0,1): d=np.array([-x,0,0]) if q==0 else np.array([0,(-1 if y else 1),0]); m+=tube(mt,spline([c+[0,0,.004],c+d*.045+[0,0,.010]+np.array([0,.010*(1 if y else -1),0])*(1-q)+np.array([.010*x,0,0])*q,c+d*.085+[0,0,.004]],4),[.013,.011,.008,.002],5,cap=False)
        m+=lump(mt,.040,.012,.020,8,4,seed).rot(90,0,0).move(0,h+.045,.034)
    m+=limb('rope',[(-w*.3,h+(.04 if style!='thin' else .01),.006),(0,h+.16,.004),(w*.3,h+(.04 if style!='thin' else .01),.006)],.003,3,cap=False)+nail('iron_rust',.008,.012).rot(90,0,0).move(0,h+.158,0)
    return m.move(0,.066,0) if style=='gold' else m.move(0,.05,0) if style=='wood' else m.move(0,.02,0)
def mirror_frame(material='mirror_haunted',w=.5,h=.8,style='gold',seed=0):
    """tall mirror, arched carved crest. back z=0, base y=0"""
    m=picture_frame(material,w,h,style if style in('gold','wood') else 'gold',seed); mt='gold' if style=='gold' else 'wood_dark'; y=h+.125
    m+=cut(mt,mirrorpts([(w*.42,0),(w*.40,.035),(w*.28,.03),(w*.20,.07),(w*.10,.075),(w*.05,.12),(0,.135)]),.018,.004).move(0,y-.01,.018)+lump(mt,.03,.012,.036,8,4,seed+1).rot(90,0,0).move(0,y+.055,.026)
    for x in(-1,1): m+=tube(mt,[(x*(w*.12+w*.24*q+.012*math.sin(q*9)),y+.015+.03*(1-q)+.014*math.cos(q*8),.028) for q in np.linspace(0,1,8)],[.012,.012,.011,.010,.009,.008,.006,.002],5,cap=False)
    return m
def rug(material='rug_small',w=1.8,d=1.2,seed=0,curl=True,flat=False):
    """rug with ripples and one curled corner; fitted for picture materials. `flat=True` for almost none"""
    r=R(seed); a=.0 if flat else 1.; nx,nz=max(7,int(w*6)),max(7,int(d*6)); nx,nz=min(nx,16),min(nz,16); u,v=np.linspace(-1,1,nx+1),np.linspace(-1,1,nz+1); X,Z=np.meshgrid(u,-v); x,z=X*w/2,Z*d/2; p=r.uniform(0,9,4)
    pt=np.stack([x.ravel()*1.3+p[0],x.ravel()*0,z.ravel()*1.3+p[1]],1); y=.007+a*.016*np.clip(noise3(pt).reshape(X.shape),0,1)*np.clip(3*(1-np.maximum(abs(X),abs(Z))),0,1)+a*.022*np.exp(-((x*math.cos(p[2])+z*math.sin(p[2])-.1*w)/.05)**2)*np.exp(-((x*math.sin(p[2])-z*math.cos(p[2]))/(.35*min(w,d)))**2)
    m=Mesh()
    if curl and not flat:
        sx,sz=r.choice([-1,1],2); c=min(w,d)*.16; q=((x*sx-w/2)+(z*sz-d/2))/math.sqrt(2)+c; t=np.clip(q,0,None); Rr=c*.42; ang=np.minimum(t/Rr,2.6); y=y+Rr*(1-np.cos(ang)); back=(t-Rr*np.sin(ang)); x=x-sx*back/math.sqrt(2); z=z-sz*back/math.sqrt(2)
    P=np.stack([x,y,z],-1); return sheet(material,P,.006,'fit' if isfit(material) else None,rim=False,backmat='cloth_sack' if not isfit(material) else None)
def wall_hanging(material='hanging_forest',w=1.6,h=1.4,seed=0,folds=5,rod=True,amp=.028):
    """cloth hanging from a pole on the wall in soft folds; back at z=0, y=0 = hem"""
    r=R(seed); nx,ny=min(30,folds*5),6; u=np.linspace(-1,1,nx+1); v=np.linspace(0,1,ny+1); U,Vv=np.meshgrid(u,v); ph=r.uniform(0,6.28,3); sag=.0
    f=np.sin(U*folds*math.pi+ph[0]+.5*np.sin(U*3+ph[1]))+.35*np.sin(U*folds*1.9*math.pi+ph[2]+Vv*2); z=.050+amp*f*(1.05-.25*Vv); y=Vv*h-.014*np.cos(U*folds*math.pi*2+ph[0])*(1-Vv)-.010*(1-np.abs(np.cos(U*folds*math.pi/1.0)))*Vv; x=U*w/2*(1-.012*np.sin(Vv*3.14))
    m=sheet(material,np.stack([x,y,z],-1),.008,'fit' if isfit(material) else None,rim=not isfit(material))
    if rod:
        yr=h+.028; m+=limb('wood_dark',spline([(-w/2-.10,yr,.05),(0,yr-.008,.05),(w/2+.10,yr,.05)],5),.014,8)
        for s in(-1,1): m+=lathe('brass',[(.012,0),(.022,.012),(.026,.028),(.018,.044),(.006,.058),(0,.062)],8).rot(0,0,-s*90).move(s*(w/2+.095),yr,.05)+limb('iron_cast',spline([(s*(w/2+.05),yr+.02,0),(s*(w/2+.05),yr-.03,.02),(s*(w/2+.05),yr-.026,.06),(s*(w/2+.05),yr+.008,.072)],6),.006,5)
        n=folds+3; m+=join([ring('brass',.021,.0035,7,3,axis='x').move(x,yr-.006,.05) for x in np.linspace(-w/2+.03,w/2-.03,n)])
    return m
def curtain(material='cloth_red_velvet',w=.9,h=2.0,seed=0): return wall_hanging(material,w,h,seed,max(4,int(w*8)),True,.045)
def hooks_rail(w=1.0,n=6,seed=0,mat='wood_dark',hook='iron_cast'):
    """peg rail. back z=0, y=0 bottom of the board; hook tips at y=.045, z=.075"""
    r=R(seed); m=rs(cut(mat,mirrorpts([(w/2-.02,0),(w/2,.02),(w/2,.075),(w/2-.02,.095),(0,.095+.0)][::1]+[]) if False else [(-w/2+.02,0),(w/2-.02,0),(w/2,.022),(w/2,.073),(w/2-.02,.095),(-w/2+.02,.095),(-w/2,.073),(-w/2,.022)],.022,.005),r).move(0,0,.011)
    for i,x in enumerate(np.linspace(-w/2+.07,w/2-.07,n)):
        a=r.normal(0,5); m+=(lathe(hook,[(.018,0),(.015,.005),(0,.006)],7).rot(90,0,0).move(0,.052,.022)+limb(hook,spline([(0,.055,.024),(0,.050,.050),(0,.028,.058),(0,.026,.078),(0,.048,.088)],7),[.0055,.006,.006,.006,.0055,.005,.0045],4,cap=False)+sphere(hook,.0075,5,3).move(0,.044,.088)+limb(hook,spline([(0,.060,.024),(0,.078,.05),(0,.092,.075)],3),.0045,4,cap=False)+sphere(hook,.0065,5,3).move(0,.087,.076)).rot(0,0,a*.5).move(x,0,0)
    return m
