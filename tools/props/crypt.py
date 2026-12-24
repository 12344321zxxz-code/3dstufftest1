"""Crypt goods for a32: burial urns with snake handles, rusty snake candlesticks."""
from holelib import *
from holelib.world import prop
def _urn(mat,trim,h,r,seed=0):
    p=[(0,0),(r*.52,0),(r*.56,h*.03),(r*.46,h*.07),(r*.62,h*.18),(r*.93,h*.40),(r,h*.55),(r*.92,h*.68),(r*.62,h*.80),(r*.44,h*.86),(r*.46,h*.90),(r*.60,h*.93),(r*.58,h*.95),(0,h*.95)]
    m=lathe(mat,p,14)+lathe(trim,[(r*.60,h*.935),(r*.62,h*.955),(r*.40,h*.99),(r*.13,h*1.01),(r*.10,h*1.04),(r*.15,h*1.075),(0,h*1.10)],12)
    for y,w in ((.44,1.0),(.66,.965)): m+=lathe(trim,[(r*w*.97,h*y-.006),(r*w*1.045,h*y),(r*w*.97,h*y+.008)],14)
    for s in (-1,1):                    # a small snake for a handle, head resting on the shoulder
        q=spline([(s*r*.86,h*.36,.02),(s*r*1.28,h*.50,-.01),(s*r*1.30,h*.70,.02),(s*r*.86,h*.86,0),(s*r*.60,h*.80,.03),(s*r*.72,h*.74,.05)],15); m+=tube(trim,q,np.r_[np.linspace(.004,.0125,6),[.0125]*5,.011,.016,.014,.005],6)
    return m.jitter(.004,9,seed)
@prop('urn_burial',col='cyl',mass=4,sound='ceramic',brk='clay_pot')
def urn_burial(): return _urn('clay_pot','statue_dark',.46,.155,1)
@prop('urn_burial_small',col='cyl',mass=2.2,sound='ceramic',brk='clay_pot')
def urn_burial_small(): return _urn('statue_dark','bronze',.30,.105,2)
@prop('candlestick_snake',col='cyl',mass=6,sound='metal')
def candlestick_snake(): return snake_stick(0)
SNAKE_TOP=(0,1.268,.075)                # wick of the candle
def snake_stick(seed=0,h=1.05):
    """rearing iron snake, coiled foot, a candle in its open jaws. wick at SNAKE_TOP"""
    P=[];R=[]
    for i in range(34): a=i*.42; q=1-i/33; P.append((math.cos(a)*(.085+.085*q),.022+.075*(1-q),math.sin(a)*(.085+.085*q))); R.append(.010+.016*min(1,i/9))
    for i in range(1,21): s=i/20; a=34*.42+s*5.2; r=.085*(1-s)**1.3+.028*math.sin(s*3.1); P.append((math.cos(a)*r,.097+h*.98*s,math.sin(a)*r+.03*s*s)); R.append(.026-.004*s)
    m=tube('iron_rust',P,R,7)
    e=np.array(P[-1]); H=[e+[0,.005,0],e+[0,.035,.010],e+[0,.070,.025],e+[0,.095,.038]]; m+=tube('iron_rust',H,[.024,.046,.050,.030],8,flat=.62)     # hooded neck and skull
    c=np.array([0,1.165,.075])
    m+=tube('iron_rust',spline([H[-1]+[0,-.01,0],c+[0,-.004,-.052],c+[0,.045,-.062]],5),[.030,.031,.027,.018,.007],6,flat=.8)+tube('iron_rust',spline([H[-1]+[0,-.02,.01],c+[0,-.036,.035],c+[0,.002,.072]],5),[.028,.027,.023,.015,.006],6,flat=.7)
    for s in (-1,1): m+=tube('bone_old',[c+[s*.018,.030,-.055],c+[s*.018,.010,-.046],c+[s*.017,-.008,-.040]],[.005,.0035,.0008],4)+sphere('brass',.007,6,4).move(*(H[-2]+np.array([s*.036,.012,.018])))
    m+=lathe('iron_rust',[(0,-.022),(.022,-.018),(.034,0),(.032,.006),(.014,.003),(0,.003)],10).move(*c)+lathe('wax_white',[(.017,0),(.016,.05),(.0185,.062),(.015,.092),(.010,.090),(0,.086)],8).move(c[0],c[1]+.003,c[2])+tube('coal',[c+[0,.088,0],c+[.002,.103,0]],.0022,4)
    return m
from props._carve import kept, decimate, paint
def weld(v,f):
    k=np.round(v*4000).astype(np.int64); _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); f=inv.ravel()[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; return v[i],f
@kept
def queen_lite(seed=0,tris=2450):
    """queen_statue with fewer triangles, the head keeps its share"""
    from props.statues import queen_statue
    v,f,_=queen_statue(seed).parts['statue_stone']; v,f=weld(np.asarray(v),np.asarray(f)); v,f=decimate(v,f,tris,lambda V:1+2.2*(V[:,1]>2.02)); return Mesh().add('statue_stone',v,f,np.zeros((len(v),2))).boxuv()
def slime_cards(m,n=11,seed=0,mats=('algae_hang','algae_hang','moss_hang'),y0=.55,y1=2.02):
    """algae hanging off a statue: cutout cards that start on its real surface"""
    from props.roots import hang_card
    g=np.random.default_rng(seed+5); v=np.vstack([v[f].reshape(-1,3) for v,f,_ in m.parts.values()]).reshape(-1,3,3); N=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); ar=np.linalg.norm(N,axis=1); c=v.mean(1); N=N/(ar[:,None]+1e-12); ok=(c[:,1]>y0)&(c[:,1]<y1)&(N[:,1]>-.15)&(np.hypot(N[:,0],N[:,2])>.35); p=ar*ok; o=Mesh()
    for i,k in enumerate(g.choice(len(c),n,p=p/p.sum(),replace=False)): h=min(g.uniform(.28,.62),c[k][1]-.03); o+=hang_card(mats[i%len(mats)],c[k]+N[k]*.008+[0,.05,0],h*g.uniform(.32,.48),h,math.degrees(math.atan2(N[k][0],N[k][2])),.05,seed*31+i,3,.22)
    return o
def thin(m,mat='bark_black',keep=.5):
    """fewer triangles for one material of a mesh (bark, rock: things whose uv may be re-projected)"""
    import fast_simplification as fs
    if mat not in m.parts: return m
    v,f,_=m.parts[mat]; v,f=weld(np.asarray(v),np.asarray(f)); V,F=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=1-keep,agg=4); o=Mesh(); o.parts={k:q for k,q in m.parts.items() if k!=mat}; b=Mesh().add(mat,V.astype(float),F,np.zeros((len(V),2))).boxuv(); return o+b
