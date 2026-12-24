"""control room and garden things for the zones halls and ogre"""
from props._kit import *
from props._kit import rng as _rng
@prop('boulder_big',col='ball',mass=900,sound='stone')
def boulder_big():
    """the giant ball of the control room, r 1.38. rolls by itself when lever 1 tips the floor"""
    from props.dungeon import boulder_giant
    m=boulder_giant(1.38).uvscale(.7); m.parts.pop('decal_moss',None); return m
def gauge(r=.13,a=40,face='ceramic_white',seed=0):
    """round dial, back z=0, centre at the origin"""
    m=lathe('brass',[(r*1.0,0),(r*1.06,.012),(r*1.06,.04),(r*.96,.055),(r*.90,.048),(r*.88,.030)],18).rot(90); m+=lathe(face,[(r*.90,.030),(0,.031)],18).rot(90)
    for i in range(9): t=math.radians(225-i*270/8); m+=box('coal',.006 if i%2 else .010,r*(.10 if i%2 else .17),.002).rot(0,0,math.degrees(t)-90).move(math.cos(t)*r*.70,math.sin(t)*r*.70,.0335)
    t=math.radians(90+a); m+=quad('enamel_red',(-.007,-r*.18,.037),(.007,-r*.18,.037),(.002,r*.66,.037),(-.002,r*.66,.037)).rot(0,0,a)+lathe('brass',[(r*.10,0),(r*.08,.012),(0,.014)],8).rot(90).move(0,0,.034)
    for i in range(4): u=math.radians(45+90*i); m+=studz('iron_cast',math.cos(u)*r*1.0,math.sin(u)*r*1.0,.05,.009,.008)
    return m
def pipe(pts,r=.045,mat='copper',flange=.7,n=None):
    """pipe run through points with rounded corners and bolted flanges"""
    P=[np.array(p,float) for p in pts]; Q=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);k=min(r*2.6,np.linalg.norm(a-b)*.45,np.linalg.norm(c-b)*.45)
        for t in (0,.25,.5,.75,1): Q.append(b+u*k*(1-t)**2+v*k*t**2)
    Q.append(P[-1]); m=tube(mat,Q,r,10,cap=False)
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); d=(b-a)/L; k=int(L/flange)
        for i in range(1,k+1):
            c=a+d*L*i/(k+1); m+=tube('brass' if mat!='brass' else 'iron_cast',[c-d*.014,c+d*.014],r*1.42,10)
    return m
def wheel(r=.14,mat='enamel_red'):
    """valve wheel facing +z on a short spindle"""
    m=torus(mat,r,r*.11,18,6,'z').move(0,0,.10)+tube('steel',[(0,0,0),(0,0,.12)],.014,8)+tube(mat,[(0,0,.08),(0,0,.125)],.026,8)
    for i in range(3): a=i*math.pi*2/3+.3; m+=tube(mat,[(0,0,.10),(math.cos(a)*r,math.sin(a)*r,.10)],.010,5)
    return m
def boiler(r=.34,h=1.5,seed=0,mat='copper'):
    """riveted upright tank with domed lid, bands, sight glass and feet"""
    m=lathe(mat,[(0,.14),(r*.7,.16),(r*.96,.22),(r,.30),(r,h-.22),(r*.95,h-.12),(r*.7,h-.02),(r*.3,h+.035),(0,h+.04)],22)
    for y in (.34,h*.5,h-.26): m+=lathe('brass',[(r*.99,y-.028),(r*1.035,y-.024),(r*1.035,y+.024),(r*.99,y+.028)],22)
    for y in (.34,h-.26):
        for i in range(16): a=i*math.pi/8; m+=stud('iron_cast',.012,.010,5).rot(90).rot(0,math.degrees(a),0).move(math.sin(a)*r*1.035,y,math.cos(a)*r*1.035)
    for i in range(4): a=math.pi/4+i*math.pi/2; m+=tube('iron_cast',[(math.sin(a)*r*.75,.24,math.cos(a)*r*.75),(math.sin(a)*r*.95,.0,math.cos(a)*r*.95)],[.03,.04],6)
    m+=tube('glass_purple',[(0,.55,r+.05),(0,h-.45,r+.05)],.024,8)+tube('crystal_blue',[(0,.55,r+.05),(0,h*.62,r+.05)],.012,6)
    for y in (.53,h-.44): m+=tube('brass',[(0,y,r*.98),(0,y,r+.075)],.030,8)
    return m
def lamp_cage(L=.9,seed=0):
    """cold tube lamp in a steel cage, hangs under the ceiling (top y=0), along x"""
    m=box('steel',L+.16,.07,.20,.012).move(0,-.09,0)+tube('crystal_blue',[(-L/2,-.17,0),(L/2,-.17,0)],.036,10)
    m.parts['crystal_blue']; m+=tube('glass_clear',[(-L/2,-.17,0),(L/2,-.17,0)],.05,10,cap=False)
    for i in range(6): x=-L/2+L*i/5; m+=tube('steel',[(x,-.09,.085),(x,-.18,.085),(x,-.245,.0),(x,-.18,-.085),(x,-.09,-.085)],.006,4,cap=False)
    for s in (-1,1): m+=lathe('brass',[(.055,0),(.06,.03),(.05,.06),(0,.062)],10).rot(0,0,s*90).move(s*(L/2+.03),-.17,0)+tube('iron_cast',[(s*L*.34,-.05,0),(s*L*.34,.02,0)],.02,6)
    return m
def trellis(w=1.2,h=2.1,seed=0,mat='wood_grey'):
    """leaning garden lattice, foot at y=0, back z=0"""
    R=_rng(seed); m=Mesh(); n=max(3,int(w/.28)); k=int(h/.30)
    for i in range(n): x=-w/2+w*i/(n-1); m+=warp(tube(mat,[(x+R.normal(0,.012),-.03,.02),(x+R.normal(0,.02),h*.5,.03),(x*1.05+R.normal(0,.02),h+R.uniform(-.12,.1),.02)],[.016,.014,.011],5),.003,seed+i)
    for j in range(k): y=.22+j*(h-.3)/max(1,k-1); m+=tube(mat,[(-w/2-.06,y+R.normal(0,.015),.045),(0,y+R.normal(0,.012),.05),(w/2+.06,y+R.normal(0,.015),.045)],.011,5)
    for i in range(0,n,2):
        for j in range(0,k,2): x=-w/2+w*i/(n-1);y=.22+j*(h-.3)/max(1,k-1); m+=tube('rope',[(x-.02,y-.018,.055),(x+.02,y+.018,.062)],.008,4)
    return m
def hoe(h=1.5):
    """gardening hoe standing by itself, blade on the soil"""
    m=tube('wood_grey',spline([(0,.0,0),(.012,h*.35,.01),(-.006,h*.7,.0),(.004,h,.006)],9),[.016,.017,.018,.017,.017,.017,.018,.018,.015],7)
    return m+tube('iron_cast',[(0,.10,0),(0,.03,.02),(0,.015,.07)],[.02,.014,.010],6)+box('steel',.17,.012,.10,.003).rot(24,0,0).move(0,.0,.10)
def moon_lamp(r=.17):
    """false moon: milk glass ball in a silver cage, hangs from y=0"""
    m=sphere('eggshell',r,18,12).move(0,-r*2-.30,0); c=-r-.30
    for i in range(4): m+=torus('silver',r*1.07,.007,24,5,'z').rot(0,45*i,0).move(0,c,0)
    m+=torus('silver',r*1.08,.010,24,5,'y').move(0,c,0)+lathe('silver',[(0,c-r*1.28),(.012,c-r*1.2),(.03,c-r*1.08),(0,c-r*1.02)],8)+lathe('silver',[(.05,c+r*1.0),(.04,c+r*1.12),(.012,c+r*1.22),(.012,c+r*1.3)],8)
    return m+chain('silver',[(0,.0,0),(0,c+r*1.28,0)],.05,.028,.0042,1)
def ogre_club(L=1.15,seed=0):
    """tree-branch club with iron spikes, lies along x"""
    R=_rng(seed); n=12; t=np.linspace(0,1,n); P=np.stack([(t-.5)*L,.10+.02*np.sin(t*5),.03*np.sin(t*4)],1); r=np.interp(t,[0,.05,.5,.8,.95,1],[.032,.04,.05,.095,.105,.05])*(1+.10*np.sin(np.arange(n)*2.3)); m=tube('bark_oak',P,r,9)+tube('leather_old',P[:4]+[0,.0,0],r[:4]*1.09,9)
    for i in range(9): a=R.uniform(0,6.28); k=R.integers(7,11); o=np.array([0,math.sin(a),math.cos(a)]); m+=tube('iron_rust',[P[k]+o*r[k]*.8,P[k]+o*(r[k]+.055)],[.012,.002],5)
    return ground(m)
def bathtub_mark(): return Mesh()
