"""Troglodyte halls, ghoul bay, west river: rotting fish on chains, bones, wreckage. Movable things are prefixed tr_ ; statics are functions."""
from holelib import *
from holelib.world import prop
from holelib.mesh import _matcache
from props._kit import *
def _shift(m,du,dv): o=m.copy(); o.parts={k:(v,f,u+np.array([du,dv])) for k,(v,f,u) in o.parts.items()}; return o
def compact(m):
    o=Mesh()
    for k,(v,f,u) in m.parts.items():
        q,i=np.unique(f,return_inverse=True); o.add(k,v[q],i.reshape(-1,3),u[q])
    return o
def carve(mat,sdf,lo,hi,res,tris,agg=3):
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    lo=np.asarray(lo,float)-res*2;hi=np.asarray(hi,float)+res*2; n=np.ceil((hi-lo)/res).astype(int)+1; ax=[lo[i]+np.arange(n[i])*res for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=np.concatenate([sdf(c) for c in np.array_split(G,max(1,len(G)//200000))]).reshape(n); V,F,_,_=marching_cubes(d,0,spacing=(res,)*3); V=V+lo; k=1/float((hi-lo).max())
    V,F=fs.simplify((V*k).astype(np.float32),F.astype(np.int32),target_count=int(tris),agg=agg); V=V.astype(float)/k; a=V[F]
    if np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()<0: F=F[:,::-1]
    keep=~((V[F][:,:,2]<.004).all(1)); return compact(Mesh().add(mat,V,F[keep],np.zeros((len(V),2)))).boxuv()       # nothing behind the wall plane
def disc(mat,r,hf,rings=4,seg=14):
    '''round lumpy filling: hf(x,z)->y; rim stays inside radius r'''
    V=[[0,0,0]]+[[math.sin(a)*r*j/rings,0,math.cos(a)*r*j/rings] for j in range(1,rings+1) for a in np.arange(seg)/seg*2*pi]; V=np.array(V,float); V[:,1]=hf(V[:,0],V[:,2]); F=[[0,1+i,1+(i+1)%seg] for i in range(seg)]
    for j in range(rings-1):
        for i in range(seg): a,b=1+j*seg+i,1+j*seg+(i+1)%seg; F+=[[a,a+seg,b+seg],[a,b+seg,b]]
    return Mesh().add(mat,V,F,V[:,[0,2]]/tile(mat))
def gnd(m): lo,_=m.bounds(); return m.move(0,-lo[1],0)
def ctr(m): m=compact(m); lo,hi=m.bounds(); c=(lo+hi)/2; return m.move(-c[0],-lo[1],-c[2])
# ------------------------------------------------------------------ chains, hooks, fish
def chain_v(y0,y1,seed=0,L=.105,W=.066,r=.0105,mat='iron_rust',sway=.012):
    """light vertical chain from y1 (top) down to y0, 36 tris a link"""
    R=rng(seed); p=L-2.5*r; n=max(1,int(round((y1-y0)/p))); p=(y1-y0)/n; l=link(mat,L,W,r,6,3); m=Mesh(); a=R.uniform(0,90)
    for i in range(n):
        t=(i+.5)/n; m+=uvshift(l,seed+i).rot(0,a+90*(i%2)+R.uniform(-12,12),R.uniform(-3,3)).move(sway*math.sin(t*5+seed)*t*(1-t)*4,y1-(i+.5)*p,sway*math.cos(t*4+seed)*t*(1-t)*4)
    return m
def hook(s=1.,seed=0,mat='iron_rust',barb=True):
    """meat hook, eye at the origin, hangs down about .19*s, tip points to +x"""
    P=spline([(0,-.012,0),(0,-.06,0),(.002,-.115,0),(.024,-.165,0),(.066,-.172,0),(.094,-.135,0),(.092,-.095,0)],11)*s; m=tube(mat,P,np.array([.0085,.0085,.0088,.0095,.0105,.0105,.010,.0092,.0078,.005,.0018])*s,5)
    m+=torus(mat,.017*s,.0055*s,7,4).move(0,.004*s,0)
    if barb: m+=tube(mat,[(.092*s,-.112*s,0),(.074*s,-.128*s,0)],[.004*s,.001*s],3,False)
    return m
def _fish(L,seed,mat='fish_rot',gut=False,ribs=False,deep=.25,wide=.13,fin='skin_fish'):
    m=fishy(L,mat,seed,deep=deep,wide=wide,n=10,k=8,gut=gut,open_=.45 if gut else .3,fin=fin)
    if ribs:            # flesh gone from the flank: bare ribs in a dark hole
        for z in (-1,1):
            for i in range(6): x=(-.20+.075*i)*L; m+=tube('bone',[(x,L*.055,z*wide*L*.36),(x-.02*L,-.01*L,z*wide*L*.475),(x-.035*L,-.07*L,z*wide*L*.36)],[.0085*L,.0075*L,.003*L],4,False)
    return m
def hung(T,fL,seed,mat='fish_rot',gut=False,ribs=False,tail=False,two_=False,deep=.25,wide=.13,hs=1.):
    """chain + hook + fish, total length T, top at y=T, lowest point at y=0"""
    fL_=fL*1.02; yh=fL_-.06*fL if not tail else fL_-.02*fL; hk=hook(hs,seed); m=chain_v(yh+.165*hs,T,seed)+hk.move(0,yh+.165*hs,0)
    f=_fish(fL,seed,mat,gut,ribs,deep,wide).rot(0,0,90 if not tail else -90); m+=f.rot(0,(seed*47)%360,0).rot(0,0,4*math.sin(seed*2.1)).move(.05*hs,fL*.5,0)
    if two_: q=_fish(fL*.72,seed+5,'skin_fish' if mat=='fish_rot' else 'fish_rot',True,False).rot(0,0,90).rot(0,seed*80+70,6); m+=q.move(-.055,yh-fL*.36-.03,.05)
    lo,hi=m.bounds(); return m.move(0,T-hi[1],0)
@prop('tr_hang_fish_a',col='box',mass=3.5,sound='metal')
def tr_hang_fish_a(): return hung(2.02,.46,1,'fish_rot',ribs=True)
@prop('tr_hang_fish_b',col='box',mass=3,sound='metal')
def tr_hang_fish_b(): return hung(1.86,.38,2,'skin_fish',gut=True)
@prop('tr_hang_fish_c',col='box',mass=4,sound='metal')
def tr_hang_fish_c(): return hung(2.12,.58,3,'fish_rot',tail=True,deep=.30)
@prop('tr_hang_fish_d',col='box',mass=4,sound='metal')
def tr_hang_fish_d(): return hung(1.95,.44,4,'fish_rot',two_=True)
@prop('tr_hang_fish_e',col='box',mass=3.5,sound='metal')
def tr_hang_fish_e(): return hung(2.08,.52,5,'skin_fish',gut=True,deep=.20,wide=.11)
@prop('tr_hang_bones',col='box',mass=2.5,sound='metal')
def tr_hang_bones(): T=1.98; f=fish_bones(.5,3).rot(90,0,0).rot(0,0,90).rot(0,40,0); m=chain_v(.62,T,6)+hook(1,6).move(0,.63,0)+f.move(.05,.25,0); return m.move(0,T-m.bounds()[1][1],0)
@prop('tr_hang_hook_a',col='box',mass=2,sound='metal')
def tr_hang_hook_a(): return chain_v(.18,1.62,7)+hook(1.05,7).move(0,.18,0)
@prop('tr_hang_hook_b',col='box',mass=2.4,sound='metal')
def tr_hang_hook_b(): 
    m=chain_v(.30,1.75,8)
    for i in range(3): m+=hook(1.0,i).rot(0,120*i+10,0).move(0,.20,0)
    return m+torus('iron_rust',.035,.008,10,4,'y').move(0,.24,0)+torus('iron_rust',.022,.007,8,4).move(0,.285,0)
@prop('tr_hang_short_fish',col='box',mass=3,sound='metal')
def tr_hang_short_fish(): return hung(.92,.42,9,'skin_fish',gut=True)
@prop('tr_hang_short_hook',col='box',mass=1.5,sound='metal')
def tr_hang_short_hook(): return chain_v(.18,.66,10)+hook(1,10).move(0,.18,0)
@prop('tr_hang_big_a',col='box',mass=16,sound='metal')
def tr_hang_big_a(): return hung(2.02,1.22,11,'skin_fish',gut=True,deep=.27,wide=.15,hs=1.7)
@prop('tr_hang_big_b',col='box',mass=16,sound='metal')
def tr_hang_big_b(): return hung(1.90,1.16,12,'fish_rot',gut=True,ribs=True,deep=.32,wide=.16,hs=1.7)
@prop('tr_hang_big_c',col='box',mass=15,sound='metal')
def tr_hang_big_c(): return hung(2.10,1.26,13,'skin_fish',gut=True,tail=True,deep=.22,wide=.14,hs=1.7)
def staple(seed=0): 
    """ceiling plate and ring. top at y=0"""
    m=box('iron_rust',.13,.014,.13,.004).move(0,-.014,0)+torus('iron_rust',.03,.009,8,4).move(0,-.035,0)
    for x in (-.045,.045):
        for z in (-.045,.045): m+=stud('iron_cast',.010,.007,5).rot(180,0,0).move(x,-.013,z)
    return m.rot(0,seed*37%90,0)
def chain_card(L=1.5,w=.10,seed=0,hk=True):
    """cheap background chain: two crossed strips, real hook. top at y=0"""
    m=Mesh(); rep=L/(w/.125)
    for a in (0,90): q=quad('chain_strip',(-w/2,-L,0),(w/2,-L,0),(w/2,0,0),(-w/2,0,0),uv='fit').uvscale(1,rep); m+=q.rot(0,a+seed*31,0)
    return m+(hook(1.05,seed,barb=False).rot(0,seed*71,0).move(0,-L+.01,0) if hk else Mesh())
@lru_cache(None)
def _fskull(L): 
    return sculpt('bone',lambda p:smax(smax(smin(sd_ellipsoid(p,(0,0,0),(.5,.26,.17)),sd_ellipsoid(p,(-.22,.02,0),(.30,.30,.15)),.1),-sd_ellipsoid(np.stack([p[:,0],p[:,1],np.abs(p[:,2])],1),(.06,.09,.19),(.12,.10,.10)),.03),-np.maximum(np.abs(p[:,1]+.07+.02*np.sin(p[:,0]*50))-.028,-(p[:,0]-.02)),.02),(-.6,-.35,-.25),(.6,.35,.25),.035,150).scale(L)
def fish_bones(L=.4,seed=0,ribs=9,flat=True):
    """picked-clean fish along x (head +x), its plane horizontal, base near y=0"""
    R=rng(seed); b=R.uniform(-.12,.12)*L; f=lambda t:np.array([(-.42+.62*t)*L,.0,b*math.sin(t*3)])
    m=tube('bone',[f(t) for t in np.linspace(0,1,6)],np.array([.006,.010,.013,.015,.017,.018])*L,5,False)
    for i in range(ribs):
        t=(i+.7)/ribs; c=f(t); h=(.04+.17*math.sin(min(1,t*1.05)*pi*.62))*L
        for s in (-1,1): e=c+[-.09*L-.03*L*t,.018*L*R.uniform(-1,1.4),s*h]; m+=tube('bone',[c,(c+e)/2+[.022*L,.02*L,0],e],[.0085*L,.0065*L,.002*L],3,False)
    for s in (-1,-.35,.35,1): e=f(0); m+=tube('bone',[e,e+[-.13*L,.004,s*.085*L]],[.0075*L,.002*L],3,False)
    k=_fskull(round(.27*L,4)).rot(90,0,0).rot(0,math.degrees(math.atan2(-b*3*math.cos(3),.62*L))*.6,0); e=f(1.0); m+=k.move(e[0]+.115*L,.01*L,e[2])
    return gnd(m)
@prop('tr_fishbone_a',col='box',mass=.12,sound='bone',brk='bone')
def tr_fishbone_a(): return ctr(fish_bones(.40,1))
@prop('tr_fishbone_b',col='box',mass=.1,sound='bone',brk='bone')
def tr_fishbone_b(): return ctr(fish_bones(.30,4,8))
@prop('tr_fishskull',col='hull',mass=.15,sound='bone',brk='bone')
def tr_fishskull(): return ctr(_fskull(.17).rot(14,20,0))
@prop('tr_fish_rot_a',col='box',mass=.9,sound='wet')
def tr_fish_rot_a(): return ctr(_fish(.42,21,'fish_rot',ribs=True).rot(84,0,0))
@prop('tr_fish_rot_b',col='box',mass=.7,sound='wet')
def tr_fish_rot_b(): return ctr(_fish(.34,22,'skin_fish',gut=True).rot(96,0,0))
@prop('tr_fish_head',col='hull',mass=.4,sound='wet')
def tr_fish_head():
    m=fishy(.62,'skin_fish',23,n=9); o=Mesh()
    for k,(v,f,u) in m.parts.items(): q=(v[f][:,:,0]>.10).all(1); o.add(k,v,f[q],u) if q.any() else None
    x=.112; a=np.linspace(0,2*pi,9)[:-1]; V=np.vstack([[x-.012,0,0],np.stack([a*0+x+.004,np.sin(a)*.066,np.cos(a)*.034],1)]); o.add('flesh_raw',V,[[0,(i+1)%8+1,i+1] for i in range(8)],V[:,[1,2]]/.5)
    return ctr(o.rot(78,0,0))
# ------------------------------------------------------------------ bones
@prop('tr_bone_a',col='box',mass=.35,sound='bone',brk='bone_old')
def tr_bone_a(): return ctr(bone_long(.40,.016,1,'bone_old',6))
@prop('tr_bone_b',col='box',mass=.2,sound='bone',brk='bone')
def tr_bone_b(): return ctr(bone_long(.26,.012,3,'bone',6))
@prop('tr_bone_c',col='box',mass=.25,sound='bone',brk='bone_old')
def tr_bone_c():
    m=bone_long(.30,.015,5,'bone_old',6); v,f,u=m.parts['bone_old']; k=(v[f][:,:,0]<.075).all(1); m=Mesh().add('bone_old',v,f[k],u); return ctr(m+tube('bone',[(.04,.0,0),(.085,.004,.004),(.10,.012,-.006)],[.011,.010,.001],5))
@prop('tr_skull',col='hull',mass=.8,sound='bone',brk='bone_old')
def tr_skull(): return ctr(skull_lo(3,420,front=False,jaw=False).rot(-16,0,6))
@prop('tr_skull_jaw',col='hull',mass=.9,sound='bone',brk='bone_old')
def tr_skull_jaw(): return ctr(skull_lo(7,420,front=False,jaw=True).rot(-8,0,-10))
@prop('tr_jawbone',col='box',mass=.15,sound='bone',brk='bone')
def tr_jawbone():
    P=spline([(-.048,.052,-.045),(-.046,.012,-.03),(-.036,.004,.012),(0,.003,.042),(.036,.004,.012),(.046,.012,-.03),(.048,.052,-.045)],13); m=tube('bone',P,[.007]*2+[.011]*9+[.007]*2,5)
    for i in range(11): a=-pi*.42+i*pi*.084; m+=box('bone',.006,.011,.005).rot(0,math.degrees(a),0).move(math.sin(a)*.040,.012,math.cos(a)*.045-.006)
    return ctr(m)
@prop('tr_club',col='box',mass=1.6,sound='wood',brk='bone_old')
def tr_club(): 
    m=tube('bone_old',[(-.36,.03,0),(-.33,.03,0),(-.1,.034,.01),(.18,.03,0),(.30,.032,0),(.36,.03,0)],[.024,.018,.016,.02,.042,.036],7)
    for i in range(6): a=i*pi/3; m+=tube('bone',[(.27+.02*(i%2),.03+math.cos(a)*.03,math.sin(a)*.03),(.285+.02*(i%2),.03+math.cos(a)*.078,math.sin(a)*.078)],[.011,.001],4,False)
    for x in (-.26,-.22,-.18): m+=torus('rope',.019,.006,8,4,'x').move(x,.031,.003)
    return ctr(m)
# ------------------------------------------------------------------ rubbish and tools
def _edge_rust(L,w,seed): return blade('iron_rust',L,w,.007,tip=.14,n=5)
@prop('tr_blade_a',col='box',mass=1.0,sound='metal')
def tr_blade_a():       # snapped sword
    m=blade('iron_rust',.46,.045,.008,tip=0,n=5).move(.07,.012,0); m+=Mesh().add('iron_rust',[(.53,.012,-.022),(.60,.012,.006),(.53,.012,.022),(.53,.016,0)],[[0,3,1],[3,2,1],[0,1,2]],[[0,0],[1,0],[1,1],[.5,.5]])
    return ctr(m+box('iron_cast',.022,.022,.17,.005).move(.06,0,0)+tube('leather_old',[(-.10,.012,0),(.05,.012,0)],[.013,.014],6)+sphere('iron_cast',.02,7,5).move(-.115,-.008,0))
@prop('tr_blade_b',col='box',mass=.4,sound='metal')
def tr_blade_b(): return ctr(blade('iron_rust',.24,.034,.005,tip=.3,n=4).move(.02,.010,0)+box('wood_dark',.11,.02,.024,.004).move(-.04,0,0)+stud('iron_cast',.005,.004).move(-.02,.02,0)+stud('iron_cast',.005,.004).move(-.06,.02,0))
@prop('tr_blade_c',col='box',mass=1.4,sound='metal')
def tr_blade_c():       # axe head on a broken haft
    O=[(-.045,-.022),(.045,-.03),(.075,-.075),(.085,-.16),(0,-.15),(-.085,-.165),(-.07,-.07)]; m=prism('iron_rust',O,.016).move(0,.004,0)+prism('iron_rust',[(-.03,-.03),(.03,-.03),(.03,.035),(-.03,.035)],.034)
    return ctr(m+tube('wood_dark',[(0,.017,-.03),(.004,.017,.14),(-.004,.016,.25)],[.013,.014,.010],6))
@prop('tr_spear',col='box',mass=1.1,sound='wood',brk='wood_rough')
def tr_spear():
    m=tube('wood_rough',spline([(-.80,.02,0),(-.3,.024,.012),(.25,.02,-.008),(.72,.02,0)],7),[.012,.014,.0145,.014,.0135,.013,.012],6)
    for s in (-1,0,1): m+=tube('iron_rust',[(.68,.02,0),(.745,.02,s*.035),(.90 if s else .94,.02,s*.04)],[.006,.006,.0015],4)+tube('iron_rust',[(.885,.02,s*.04),(.86,.02,s*.04+.014)],[.003,.0008],3,False)
    for x in (.62,.645,.67): m+=torus('rope',.016,.006,8,4,'x').move(x,.02,0)
    return ctr(m)
@prop('tr_hook_loose',col='box',mass=.5,sound='metal')
def tr_hook_loose(): return ctr(hook(1.15,4).rot(90,0,0))
@prop('tr_boot',col='box',mass=.6,sound='cloth')
def tr_boot():
    m=sculpt('leather_old',lambda p:smax(smin(sd_capsule(p,(0,.05,-.05),(.0,.30,-.07),.052,.062),sd_ellipsoid(p,(0,.035,.05),(.045,.046,.12)),.05),np.maximum(p[:,1]-.27-.03*np.sin(p[:,0]*40),-p[:,1]),.008),(-.09,0,-.15),(.09,.31,.2),.012,240)
    return ctr(m+prism('leather',[(math.cos(a)*(.044-.010*(math.sin(a)<0)),.03+math.sin(a)*.132) for a in np.arange(12)/12*2*pi],.014).move(0,-.008,0)+box('iron_rust',.03,.022,.006,.002).move(0,.16,.0-.006)).rot(0,0,0)
@prop('tr_boot_flat',col='box',mass=.6,sound='cloth')
def tr_boot_flat(): return ctr(tr_boot().rot(0,0,86))
def rag(mat,w=.4,d=.3,seed=0,h=.05):
    """crumpled torn cloth on the floor"""
    s=seed*3.7; m=grid(mat,w,d,8,6,lambda x,z:.012+h*np.clip(.5+noise3(np.stack([x*9+s,z*9,x*0],1)),0,1)*np.clip(1.25-(x/(w/2))**2-(z/(d/2))**2,.05,1)); v,f,u=m.parts[mat]; v=v+.05*w*np.stack([noise3(v*14+s),v[:,0]*0,noise3(v*14+s+9)],1); T=v[f].mean(1); e=np.maximum(np.abs(T[:,0])/(w/2),np.abs(T[:,2])/(d/2)); k=e+.45*noise3(T*13+s)<1.0; return two(compact(Mesh().add(mat,v,f[k],u)))
@prop('tr_rag_a',col='box',mass=.2,sound='cloth')
def tr_rag_a(): return ctr(rag('cloth_linen',.42,.30,1,.07))
@prop('tr_rag_b',col='box',mass=.2,sound='cloth')
def tr_rag_b(): return ctr(rag('cloth_blue',.36,.34,2,.08))
@prop('tr_leather',col='box',mass=.25,sound='cloth')
def tr_leather(): return ctr(rag('leather_old',.34,.26,3,.05)+tube('leather',[(-.1,.03,.05),(.02,.05,.10),(.15,.02,.14)],[.007,.007,.005],4))
@prop('tr_belt',col='box',mass=.2,sound='cloth')
def tr_belt():
    P=spline([(-.2,.0,.02),(-.08,.0,-.07),(.05,0,-.02),(.02,0,.08),(.13,0,.09),(.22,0,-.02)],16); from props.roots import ribbon; m=ribbon('leather_old',P+[0,.004,0],np.full(16,.036),np.array([0,1.,0]),metres=True,both=True); return ctr(m.move(0,.018,0)+torus('brass',.024,.004,8,4).move(.225,.02,-.02))
@prop('tr_helmet',col='hull',mass=1.8,sound='metal')
def tr_helmet():        # dented pot helmet
    m=lathe('steel',[(.128,0),(.122,.0),(.118,.05),(.108,.11),(.075,.165),(.03,.188),(0,.19)],14)+lathe('iron_rust',[(.110,.11),(.104,.05),(.115,.0),(.128,0)],14)+lathe('iron_rust',[(.155,-.006),(.158,0),(.128,.012),(.122,.0)],14)
    m=m.map(lambda v:v*[.93,1,1.08]+np.stack([v[:,0]*0,-.05*np.exp(-((v[:,0]-.06)**2+(v[:,2]-.03)**2)/.0035)*(v[:,1]>.1),v[:,0]*0],1)); m+=box('steel',.020,.10,.007,.002).move(0,-.07,.135)
    for i in range(8): a=i*pi/4+.2; m+=stud('iron_cast',.006,.005,5).rot(90,math.degrees(a),0).move(math.sin(a)*.114,.02,math.cos(a)*.133)
    return ctr(m)
@prop('tr_gauntlet',col='box',mass=.7,sound='metal')
def tr_gauntlet():
    m=lathe('steel',[(.036,0),(.040,.05),(.052,.13),(.060,.15),(.052,.148),(.034,.05),(.030,.0)],10).rot(90,0,0).move(0,.045,-.16)
    for i in range(4): m+=box('steel',.074-.004*i,.02,.024,.004).move(0,.04-.004*i,-.0+.022*i-.005)
    for i in range(4): m+=tube('steel',[(-.027+.018*i,.045,.07),(-.029+.019*i,.040,.11),(-.028+.018*i,.018,.135)],[.010,.0095,.007],5)
    return ctr(m+tube('steel',[(.036,.04,.0),(.058,.034,.04),(.054,.022,.075)],[.011,.010,.007],5))
@prop('tr_pauldron',col='hull',mass=.9,sound='metal')
def tr_pauldron():
    m=Mesh()
    for i in range(4): r=.105+.006*i; q=lathe('steel',[(r,0),(r*.98,.03),(r*.93,.052)],10,arc=170).rot(0,-85,0).rot(-20*i+18,0,0).move(0,.0,.012*i); m+=two(q)
    return ctr(m)
@prop('tr_bucket_guts',col='cyl',mass=4,sound='wood')
def tr_bucket_guts():
    from props.kitchen import _bucket
    m=_bucket()+disc('fish_rot',.128,lambda x,z:.215+.035*noise3(np.stack([x*22,z*22,x*0+2],1)),3,10); m+=tr_fish_head().scale(.72).rot(-62,30,0).move(.03,.20,.02)+tube('flesh_raw',spline([(-.09,.225,0),(-.05,.25,.05),(.0,.235,.09),(.07,.245,.115),(.135,.27,.09),(.158,.20,.09),(.155,.12,.10)],13),.009,5)
    return m+tube('rope',spline([(-.155,.235,0),(-.150,.26,-.05),(0,.26,-.135),(.150,.26,-.05),(.155,.235,0)],9),.007,5,False)
@prop('tr_float',col='ball',mass=.15,sound='wood',float=True)
def tr_float(): return sphere('wood_rough',.045,9,6).scale(1,.85,1)+torus('rope',.046,.006,10,4,'y').move(0,.038,0)
@prop('tr_wood_a',col='box',mass=2.2,sound='wood',float=True)
def tr_wood_a(): return ctr(root('wood_grey',[(-.42,0,0),(-.2,.03,.04),(.08,.0,-.03),(.36,.03,.05)],.038,.018,3,11,6,.3)+root('wood_grey',[(.02,.0,-.02),(.10,.03,-.10),(.13,.08,-.2)],.017,.005,4,6,5))
@prop('tr_wood_b',col='box',mass=1.2,sound='wood',float=True)
def tr_wood_b(): return ctr(root('wood_grey',[(-.26,0,0),(-.05,.03,-.03),(.24,.01,.02)],.026,.010,6,9,6,.3))
@prop('tr_plank',col='box',mass=2,sound='wood',brk='wood_grey',float=True)
def tr_plank(): return ctr(splint('wood_grey',.15,.72,.026,4,.2,5)+studz('iron_rust',0,0,0).rot(-90,0,0).move(.03,.026,-.30))
@prop('tr_cage',col='box',mass=2,sound='wood',brk='wicker')
def tr_cage():          # eel trap: long wicker basket, base y=0, along x
    m=Mesh(); n=9; X=np.linspace(-.30,.30,5); r=[.075,.115,.125,.11,.055]
    for i in range(n): a=i*2*pi/n; m+=tube('wicker',[(x,.13+q*math.sin(a),q*math.cos(a)) for x,q in zip(X,r)],.0065,4,False)
    for x,q in zip(X,r): m+=torus('wicker',q+.004,.008,12,4,'x').move(x,.13,0)
    return ctr(m)
# ---- treasure
@prop('tr_ruby',col='hull',mass=.1,sound='glass')
def tr_ruby():
    a=np.arange(8)/8*2*pi; T=np.stack([np.cos(a)*.016,a*0+.012,np.sin(a)*.016],1); G=np.stack([np.cos(a+.39)*.027,a*0+.002,np.sin(a+.39)*.027],1); V=np.vstack([T,G,[[0,.012,0],[0,-.026,0]]]); F=[]
    for i in range(8): j=(i+1)%8; F+=[[16,j,i],[i,j,8+i],[j,8+j,8+i],[17,8+i,8+j]]
    m=Mesh().add('glass_ruby' if 'glass_ruby' in _matcache() else 'wax_red',V,F,V[:,[0,2]]*8); from props.rocks import facet; return ctr(facet(m).rot(24,0,30))
@prop('tr_dagger_crystal',col='box',mass=.5,sound='glass',brk='crystal_blue')
def tr_dagger_crystal():
    from props.rocks import facet
    m=facet(blade('crystal_blue',.23,.036,.020,tip=.34,n=3)).move(.045,.016,0)+box('silver',.018,.026,.115,.006).move(.038,.004,0)+tube('leather',[(-.075,.016,0),(.03,.016,0)],[.0105,.012],7)+sphere('silver',.016,8,6).move(-.086,.0,0)
    for z in (-1,1): m+=sphere('silver',.011,6,5).move(.038,.006,z*.06)
    return ctr(m)
@prop('tr_coin',col='cyl',mass=.03,sound='metal')
def tr_coin(): return lathe('gold',[(0,0),(.0165,0),(.0175,.0012),(.0175,.0024),(.0150,.0036),(.0135,.0029),(0,.0029)],10)
@prop('tr_coin_silver',col='cyl',mass=.03,sound='metal')
def tr_coin_silver(): return tr_coin().remat('silver')
@prop('tr_bracelet',col='cyl',mass=.1,sound='metal')
def tr_bracelet():
    m=torus('silver',.034,.0055,14,5,'y').move(0,.006,0)
    for i in range(6): a=i*pi/3; m+=sphere('wax_red',.0052,5,4).move(math.cos(a)*.0395,.001,math.sin(a)*.0395)
    return m
@prop('tr_sack',col='cyl',mass=4,sound='cloth')
def tr_sack():
    m=sculpt('cloth_sack',lambda p:smin(sd_ellipsoid(p,(0,.12,0),(.17,.15,.145)),sd_capsule(p,(.02,.22,0),(.05,.33,.02),.045,.055),.06)+.010*noise3(p*17)+.006*np.sin(np.arctan2(p[:,2],p[:,0])*9)*np.clip((p[:,1]-.14)*7,0,1),(-.21,0,-.19),(.21,.40,.19),.018,380).map(lambda v:v*[1,1,1]*np.where(v[:,1:2]<.02,[1,0,1],1)); return m+torus('rope',.052,.010,10,5,'y').rot(0,0,-9).move(.027,.245,.006)
# ================================================================== STATICS
def coins(rx=.25,rz=.18,h=.10,n=60,seed=0):
    """hoard: gleaming mound with loose coins sticking out"""
    R=rng(seed); s=seed*2.3; m=Mesh()
    for k,mat in enumerate(('gold','silver')):
        g=grid(mat,2*rx,2*rz,9,8,lambda x,z:h*np.clip(1-(x/rx)**2-(z/rz)**2,-.2,1)**1.0*1.0+.012*noise3(np.stack([x*40+s+k*9,z*40,x*0],1))-(.0 if k==0 else .014)-.004)
        v,f,u=g.parts[mat]; m.add(mat,v,f[((v[f][:,:,0]/rx)**2+(v[f][:,:,2]/rz)**2<1.12).any(1)],u*3)
    c=lathe('gold',[(.0175,0),(.0175,.0026),(0,.0030)],7)
    for i in range(n): a=R.uniform(0,2*pi); q=R.random()**.5; x,z=q*rx*math.cos(a),q*rz*math.sin(a); m+=c.remat('gold' if R.random()<.6 else 'silver').rot(R.uniform(-55,55),R.uniform(0,360),R.uniform(-30,30)).move(x,h*max(0,1-q*q)+.004,z)
    return m
def chest_slimy(seed=0,fill=True):
    """3 ft wooden chest, lid thrown back, coated in dripping slime; hoard inside. front +z, ~.95 x .55"""
    W,D,H=.95,.54,.40; m=Mesh(); t=.03
    for j in range(3):
        y=j*H/3
        for z in (-1,1): m+=block('wood_dark',W,H/3-.004,t,.006,seed+j+z*5,.003).move(0,y,z*(D/2-t/2))
        for x in (-1,1): m+=block('wood_dark',t,H/3-.004,D-2*t,.006,seed+j+x*7+20,.003).move(x*(W/2-t/2),y,0)
    m+=box('wood_dark',W-.02,.03,D-.02).move(0,.01,0)
    for x in (-.33,.33):
        for z in (-1,1): m+=box('iron_rust',.06,H+.004,.010,.003).move(x,0,z*(D/2+.004))
        m+=box('iron_rust',.06,.012,D+.02,.003).move(x,-.004,0)
        for y in (.05,.2,.35): m+=studz('iron_cast',x,y,D/2+.008,.011,.009)
    for x in (-1,1):
        for z in (-1,1): m+=box('iron_rust',.05,H,.05,.006).move(x*(W/2-.015),0,z*(D/2-.015))
        m+=tube('iron_cast',spline([(x*(W/2+.005),.27,-.07),(x*(W/2+.05),.25,-.05),(x*(W/2+.055),.235,.05),(x*(W/2+.005),.27,.07)],7),.009,5)
    # barrel lid, hinged at the back edge, opened 112 degrees
    n=7; L=Mesh()
    for i in range(n):
        a0,a1=pi*i/n,pi*(i+1)/n; am=(a0+a1)/2; r=D/2; w=2*r*math.sin(pi/n/2)+.004; L+=block('wood_dark',W,.026,w,.006,seed+i+40,.002).rot(90-math.degrees(am),0,0).move(0,math.sin(am)*r*.62,-math.cos(am)*r+0)
    for x in (-.33,.33): 
        P=[(x,math.sin(a)*(D/2+.022)*.66,-math.cos(a)*(D/2+.018)) for a in np.linspace(0,pi,9)]; from props.roots import ribbon; L+=ribbon('iron_rust',np.array(P),np.full(9,.06),np.array([1.,0,0]),metres=True,both=True)
    for x in (-1,1): 
        a=np.linspace(0,pi,9); V=np.vstack([[x*(W/2-.03),0,0],np.stack([a*0+x*(W/2-.03),np.sin(a)*D/2*.62,-np.cos(a)*D/2],1)]); q=Mesh().add('wood_dark',V,[[0,i+1,i+2] for i in range(8)],V[:,[2,1]]); L+=two(q)
    L+=box('iron_cast',.10,.12,.014,.004).move(0,-.06,D/2+.01); L=L.move(0,0,D/2).rot(-112,0,0).move(0,H,-D/2); m+=L
    if fill: m+=coins(W/2-.05,D/2-.05,.10,70,seed+1).move(0,H-.10,0)
    # slime: lumpy skins over the rim and front, long drips
    R=rng(seed+9)
    for (cx,cw,L_) in ((-.30,.30,.30),(.06,.38,.36),(.36,.2,.22)):
        nx,ny=8,6; m+=patch('algae',1,1,lambda u,v,cx=cx,cw=cw,L_=L_:np.stack([cx+(u-.5)*cw*(1-.12*(1-v)),H+.012-np.maximum(0,(1-v)-.28)*L_/.72*(.62+.5*np.abs(np.sin(u*9+cx*7)))+.006*np.sin(u*13),(D/2+.012+.018*np.sin(u*pi)*np.sin(np.clip(v*1.3,0,1)*pi)+.008*np.sin(u*17))-np.maximum(0,v-.72)*.32],1),nx,ny).uvscale(.4,.4)
        for i in range(3): x=cx+R.uniform(-.4,.4)*cw; l=R.uniform(.08,.2); y=H-L_*.75; m+=tube('algae',[(x,y+.03,D/2+.016),(x+.004,y-l*.6,D/2+.014),(x,y-l,D/2+.013)],[.011,.005,.009],5)
    for s in (-1,1): m+=patch('algae',1,1,lambda u,v,s=s:np.stack([u*0+s*(W/2+.012+.012*np.sin(u*pi)),H+.01-(1-v)*.26*(.6+.4*np.sin(u*8+s)),s*(.5-u)*.34],1),5,4).uvscale(.3,.3)
    m+=patch('algae',1,1,lambda u,v:np.stack([(u-.5)*1.2+.04*np.sin(v*9),.008+.02*np.sin(u*pi)*np.sin(v*pi),D/2+.24-v*.30+.05*np.sin(u*7)],1),8,3)
    return m
def cauldron(seed=0,r=.40,slop='algae'):
    """dented iron cauldron on three fire-blackened stones"""
    m=lathe('iron_cast',[(0,.0),(r*.45,.02),(r*.82,.14),(r,.33),(r*.96,.50),(r*.88,.60),(r*.98,.655),(r*1.03,.665),(r*1.02,.69),(r*.95,.692),(r*.82,.62),(r*.86,.5)],20).move(0,.16,0)
    def dent(v):
        o=v.copy(); 
        for a,y,dp in ((.7,.42,.09),(2.9,.55,.07),(4.6,.35,.05)): c=np.array([math.sin(a)*r,y,math.cos(a)*r]); w=np.exp(-((v-c)**2).sum(1)/.028); o[:,0]-=math.sin(a)*dp*w; o[:,2]-=math.cos(a)*dp*w
        o[:,1]+=.03*o[:,0]*(v[:,1]>.7); return o
    m=m.map(dent); m+=disc(slop,r*.87,lambda x,z:.70+.016*noise3(np.stack([x*14,z*14,x*0],1)))
    for s in (-1,1): m+=torus('iron_rust',.062,.011,10,5,'x').rot(0,0,14*s).move(s*(r+.018),.70,0)+box('iron_cast',.05,.07,.06,.01).move(s*(r-.005),.70,0)
    for i in range(3): a=i*2.09+.5; m+=rock('statue_dark',.17,seed+i,60,.8,.3).move(math.sin(a)*r*.72,-.02,math.cos(a)*r*.72)
    m+=tr_fish_head().scale(1.1).rot(-70,40,0).move(.10,.66,.06)+tr_bone_a().rot(0,25,62).move(-.12,.60,-.05)+_fish(.34,31,'fish_rot').rot(40,120,28).move(-.08,.73,.13)
    return m
def embers(r=.35,seed=0):
    R=rng(seed); m=grid('coal',2*r,2*r,7,7,lambda x,z:np.maximum(-.01,.06*(1-(np.hypot(x,z)/r)**2)+.02*noise3(np.stack([x*16,z*16,x*0],1))))
    v,f,u=m.parts['coal']; m=Mesh().add('coal',v,f[(np.hypot(v[f][:,:,0],v[f][:,:,2])<r).any(1)],u)
    for i in range(16): a=R.uniform(0,6.28);q=r*.75*R.random()**.6; m+=rock('ember' if i%3 else 'coal',R.uniform(.022,.045),i%6,20).rot(0,R.uniform(0,360),0).move(q*math.cos(a),.035,q*math.sin(a))
    for i in range(6): a=i*1.05+R.uniform(-.2,.2); L=R.uniform(.22,.4); m+=tube('coal' if i%2 else 'bark_black',[(math.cos(a)*r*.25,.05,math.sin(a)*r*.25),(math.cos(a)*(r*.25+L),.028,math.sin(a)*(r*.25+L))],[.024,.03],5)
    return m
def barrel(h=.82,r=.27,seed=0,mat='wood_rough',lid=True,fill=None,broken=False):
    """staved barrel with rusty hoops; open = no lid"""
    R=rng(seed); n=14; m=Mesh(); ys=np.linspace(0,1,6); rr=lambda y:r*(.84+.16*math.sin(math.pi*(.08+.84*y)))
    for i in range(n):
        if broken and i in (0,1,2,12): continue
        a0,a1=(i+.03)*2*pi/n,(i+.97)*2*pi/n; o=R.uniform(-.004,.004); top=h+R.uniform(-.012,.012)-(R.uniform(.1,.4) if broken and i in (3,11,10) else 0); V=[];U=[]
        for y in ys:
            q=rr(y)+o
            for a,k in ((a0,1),((a0+a1)/2,1.012),(a1,1)): V.append((math.sin(a)*q*k,y*top,math.cos(a)*q*k)); U.append((i*.21+(a-a0)*r/tile(mat),y*h/tile(mat)))
            for a in (a1,a0): V.append((math.sin(a)*(q-.02),y*top,math.cos(a)*(q-.02))); U.append((i*.21+.1+(a-a0)*r/tile(mat),y*h/tile(mat)))
        F=[]
        for j in range(5):
            for k in range(5): a,b=j*5+k,j*5+(k+1)%5; F+=[[a,b,b+5],[a,b+5,a+5]]
        e=25; F+=[[e,e+1,e+4],[e+1,e+3,e+4],[e+1,e+2,e+3]]; m.add(mat,V,F,U)
    for y in (.06,.27,.74,.93): m+=lathe('iron_rust',[(rr(y-.022)+.002,(y-.022)*h),(rr(y-.022)+.009,(y-.022)*h),(rr(y+.022)+.009,(y+.022)*h),(rr(y+.022)+.002,(y+.022)*h)],14)
    if lid: 
        for i in range(4): x0,x1=-rr(1)*.96+i*rr(1)*.48,-rr(1)*.96+(i+1)*rr(1)*.48; O=[(x,math.copysign(math.sqrt(max(0,(rr(1)*.97)**2-x*x)),s)) for s,xs in ((1,np.linspace(x0,x1,4)),(-1,np.linspace(x1,x0,4))) for x in xs]; m+=uvshift(prism(mat,O,.02),seed+i).move(0,h-.045,0)
    m+=cyl(mat,rr(0)*.95,.03,14).move(0,.03,0)
    if fill: m+=disc(fill,rr(.85)*.94,lambda x,z:h*.82+.05*noise3(np.stack([x*13+seed,z*13,x*0],1)))
    return m
def torch_wall(seed=0,lit=True):
    """iron basket torch on a wall plate (wall z=0). flame seat at (0,.62,.17)"""
    m=box('iron_rust',.10,.30,.016,.005).move(0,.18,.008)+tube('iron_rust',spline([(0,.24,.01),(0,.20,.09),(0,.25,.16),(0,.32,.17)],8),.011,5)+torus('iron_rust',.036,.008,9,4,'y').move(0,.40,.17)+torus('iron_rust',.046,.008,9,4,'y').move(0,.52,.17)
    for y in (.22,.44): m+=studz('iron_cast',0,y,.014,.012,.009)
    for i in range(5): a=i*2*pi/5; m+=tube('iron_rust',[(math.cos(a)*.012,.32,.17+math.sin(a)*.012),(math.cos(a)*.036,.41,.17+math.sin(a)*.036),(math.cos(a)*.048,.56,.17+math.sin(a)*.048)],.0055,4)
    m+=tube('wood_dark',[(0,.16,.165),(.002,.40,.17),(0,.53,.17)],[.017,.022,.024],7)+lathe('cloth_sack',[(.022,.50),(.040,.525),(.044,.565),(.034,.60),(0,.61)],8).jitter(.006,30,seed).move(0,0,.17)
    return m+(sphere('ember',.032,7,5).scale(1,.7,1).move(0,.575,.17) if lit else sphere('coal',.034,7,5).scale(1,.7,1).move(0,.575,.17))
def weed_lump(seed=0,L=1.5,w=.55,h=.24):
    """drowned heap: river weed grown over old bones. long axis x. only relics, brown and dry-boned"""
    R=rng(seed+3); from props.roots import ribbon; s=seed*5.1
    m=grid('algae',L,w*1.15,13,7,lambda x,z:h*np.clip(1-(x/(L/2))**2-(z/(w*.575))**2,-.12,1)**.75*(.70+.42*noise3(np.stack([x*4.3+s,z*4.3,x*0],1)))+.014*noise3(np.stack([x*17+s,z*17,x*0],1))-.006 if False else np.maximum(-.015,h*np.sqrt(np.clip(1-(x/(L/2))**2-(z/(w*.575))**2,0,1))*(.72+.42*noise3(np.stack([x*4.3+s,z*4.3,x*0],1)))+.014*noise3(np.stack([x*17+s,z*17,x*0],1))-.012))
    v,f,u=m.parts['algae']; m=Mesh().add('algae',v,f[(v[f][:,:,1]>-.012).any(1)],u)
    hy=lambda x,z:float(h*math.sqrt(max(0,1-(x/(L/2))**2-(z/(w*.575))**2))*(.72+.42*noise3(np.array([[x*4.3+s,z*4.3,0]]))[0]))
    e=1 if seed%2 else -1
    m+=skull_lo(seed%4,300,front=False,jaw=seed%3>0).rot(-52+R.uniform(-10,10),e*70+R.uniform(-30,30),0).move(e*(L*.40),.10,R.uniform(-.05,.05))
    m+=ribcage(.36,seed,n=5).rot(R.uniform(-25,25),R.uniform(-15,15),0).move(e*L*.13,hy(e*L*.13,0)-.12,0)
    for i,(x,z,a) in enumerate(((-.18,.18,20),(-.30,-.16,-14),(.16,.27,75),(-.42,.05,8),(.02,-.27,50))): m+=bone_long(R.uniform(.26,.42),.014,seed+i,'bone_old').rot(0,a+R.uniform(-20,20),R.uniform(-6,14)).move(e*x*L/1.2,hy(e*x*L/1.2,z)*.75+.022,z)
    if seed%2==0:       # finger bones reaching out of the heap
        c=np.array([e*L*.10,.03,w*.52])
        for i in range(5): a=-.5+.25*i; d=np.array([math.sin(a),0,math.cos(a)]); m+=tube('bone_old',[c+d*.03,c+d*.075+[0,.018,0],c+d*.115+[0,.004,0]],[.0065,.0055,.003],4)
        m+=bone_long(.24,.010,seed,'bone_old').rot(0,-78,0).move(c[0],.03,c[2]-.14)
    for i in range(15):  # weed ropes hanging over and trailing on the floor
        a=R.uniform(0,2*pi); r0=R.uniform(.0,.55); x0,z0=math.cos(a)*r0*L/2,math.sin(a)*r0*w/2; k=R.uniform(1.05,1.5); P=[]
        for t in np.linspace(0,1,6): q=r0+(k-r0)*t; x,z=math.cos(a+.25*math.sin(t*4+i))*q*L/2,math.sin(a+.25*math.sin(t*4+i))*q*w/2; P.append((x,max(hy(x,z)+.022,.010+.004*(i%4)),z))
        P=np.array(P); T=P[-1]-P[0]; sd=np.array([-T[2],0,T[0]]); sd=sd/(np.linalg.norm(sd)+1e-6); m+=ribbon('riverweed' if i%3 else 'algae_hang',P,np.linspace(.17,.12,6)*R.uniform(.8,1.3),sd,v=(0,1),u=((i%2)*.5,(i%2)*.5+.5),both=False)
    return m
def plate_wreck(seed=0):
    """old skeleton in torn plate armour, lying on its back along x (head +x)"""
    R=rng(seed); m=Mesh()
    def shell_(u,v):    # u 0..1 around, v 0..1 along; breastplate
        a=(u-.5)*pi*1.0; w=.205-.05*np.abs(v-.62)*1.6; return np.stack([(v-.5)*.46,.05+.175*np.cos(a)*(1-.25*(2*v-1)**2)+.02*np.exp(-(u-.5)**2/.004),w*np.sin(a)*1.02],1)
    g=patch('steel',1,1,shell_,12,9); v,f,_=g.parts['steel']; uvs=np.stack([v[:,2],v[:,0]],1)/tile('steel'); c=v[f].mean(1)
    tear=(np.abs(c[:,2]-.05-.35*c[:,0]-.025*np.sin(c[:,0]*70))<.034)&(c[:,0]>-.20)&(c[:,1]>.06)|((c[:,0]<-.12)&(c[:,2]<-.05)&(noise3(c*20)>0)); m+=two(Mesh().add('steel',v,f[~tear],uvs))
    for s in (-.09,.10): m+=tube('brass',[(-.20,.13,s*1.6),(0,.225,s),(.21,.14,s*1.5)],.005,4)
    m+=ribcage(.34,seed,n=7).move(-.02,.01,0)
    m+=skull_lo(2,420,front=False,jaw=True).rot(-70,70,0).move(.42,.10,.05)
    m+=torus('steel',.085,.016,12,5,'x').scale(1,1,1.05).rot(0,0,16).move(.265,.10,.01)
    for s,a in ((-1,35),(1,-62)):      # arms: bone in split vambraces
        d=np.array([math.cos(math.radians(a+(90 if s>0 else -90))),0,0]); p0=np.array([.17,.09,s*.21]); p1=p0+[-.16,-.05,s*.17]; p2=p1+[.02+.2*(s>0),-.012,s*.19]
        m+=orient(bone_long(.26,.014,seed+3).rot(0,0,90).move(0,.13,0),p0,p1)+orient(bone_long(.25,.012,seed+4).rot(0,0,90).move(0,.12,0),p1,p2)
        q=lathe('steel',[(.040,.03),(.050,.12),(.046,.20)],8,arc=250); m+=orient(two(q),p1,p2)
        for i in range(4): e=p2+(p2-p1)*(.16+.02*i)+np.array([.05-.028*i,.0,.018*i*s]); m+=tube('bone_old',[p2+[0,.012,0],(p2+e)/2+[0,.02,0],e*[1,0,1]+[0,.008,0]],[.007,.006,.003],4)
    for s in (-1,1): m+=two(lathe('steel',[(.10,0),(.105,.04),(.085,.09),(.04,.115)],9,arc=230).rot(0,s*70,0).rot(s*50,0,0)).move(.17,.055,s*.23)
    # skirt plates, torn mail, no legs below
    for i in range(3): m+=block('steel',.05,.007,.34-.03*i,.002,i,.004,seg=3).map(lambda v:np.stack([v[:,0],v[:,1]-2.2*v[:,2]**2,v[:,2]],1)).rot(0,R.uniform(-8,8),R.uniform(-6,10)).move(-.27-.052*i,.15-.028*i,0)
    m+=rag('iron_chain',.42,.40,seed+4,.05).move(-.40,.0,.03)+rag('cloth_blue',.55,.36,seed+6,.05).move(-.30,.0,-.16)+bone_long(.34,.018,9,'bone_old').rot(0,28,0).move(-.62,.03,.16)
    return m
def nest(seed=0,r=.75,big=False):
    """sleeping nest: straw, weed, rags, sacking pressed into a ring"""
    R=rng(seed); s=seed*3.1; rr=r*1.18
    f=lambda x,z:np.maximum(-.02,.17*np.exp(-((np.hypot(x,z)/r-.80)/.26)**2)*(1+.5*noise3(np.stack([x*5+s,z*5,x*0],1)))+.035*np.clip(1.1-np.hypot(x,z)/r,0,1)+.022*noise3(np.stack([x*15+s,z*15,x*0],1))-.018*(np.hypot(x,z)>r))
    m=grid('straw',2*rr,2*rr,13,13,f); v,fc,u=m.parts['straw']; m=Mesh().add('straw',v,fc[(v[fc][:,:,1]>-.012).any(1)&(np.hypot(v[fc][:,:,0],v[fc][:,:,2]).min(1)<rr)],u)
    for i in range(46): a=R.uniform(0,2*pi); q=r*R.uniform(.55,1.2); x,z=q*math.cos(a),q*math.sin(a); L=R.uniform(.14,.34); b=a+pi/2+R.uniform(-.7,.7); y=float(f(np.array([x]),np.array([z]))[0]); y=max(y,0)+.01; m+=tube('straw' if i%4 else 'riverweed',[(x-math.cos(b)*L/2,y,z-math.sin(b)*L/2),(x,y+R.uniform(.01,.05),z),(x+math.cos(b)*L/2,max(.004,y+R.uniform(-.05,.05)),z+math.sin(b)*L/2)],[.004,.005,.002],3,False)
    for i,k in enumerate(('cloth_sack','leather_old','cloth_linen','cloth_green')[:4 if big else 3]): a=R.uniform(0,2*pi); q=r*R.uniform(.15,.5); m+=rag(k,.75 if i==0 else .5,.6 if i==0 else .4,seed+i,.05).rot(0,R.uniform(0,360),0).move(q*math.cos(a),.045+.012*i,q*math.sin(a))
    return m
def bone_heap(r=.6,h=.28,seed=0,fish=16,bones=8,cards=46):
    """knee-high midden of fish bones"""
    R=rng(seed); s=seed*2.9; H=lambda x,z:h*np.clip(1-(np.hypot(x,z)/r)**1.4,0,1)*(1+.3*noise3(np.stack([np.atleast_1d(x)*4+s,np.atleast_1d(z)*4,np.atleast_1d(x)*0],1)))
    m=grid('fish_rot',2*r,2*r,10,10,lambda x,z:H(x,z)*.86+.02*noise3(np.stack([x*18,z*18,x*0+s],1))-.012); v,f,u=m.parts['fish_rot']; m=Mesh().add('fish_rot',v,f[(np.hypot(v[f][:,:,0],v[f][:,:,2])<r).any(1)],u)
    for i in range(cards):
        a=R.uniform(0,2*pi); q=r*R.random()**.55*1.08; x,z=q*math.cos(a),q*math.sin(a); L=R.uniform(.28,.5); y=float(H(x,z)[0]); sl=math.degrees(math.atan(h*1.3/r))*min(1,q/r*1.4)
        c=quad('fishbones_card',(-L/2,0,L/4),(L/2,0,L/4),(L/2,0,-L/4),(-L/2,0,-L/4),3,1,uv='fit').bend(lambda v,L=L:v+np.stack([v[:,0]*0,-.25*v[:,0]**2/L,v[:,0]*0],1)); m+=c.rot(R.uniform(-14,14),R.uniform(0,360),0).rot(0,0,-sl*R.uniform(.6,1.1)).rot(0,-math.degrees(a),0).move(x,y+.028+R.uniform(0,.02),z)
    for i in range(fish): a=R.uniform(0,2*pi); q=r*R.random()**.5*1.02; x,z=q*math.cos(a),q*math.sin(a); m+=fish_bones(R.uniform(.26,.42),i%5,7).rot(R.uniform(-20,20),R.uniform(0,360),R.uniform(-22,22)).move(x,float(H(x,z)[0])+.012,z)
    for i in range(bones): a=R.uniform(0,2*pi); q=r*R.uniform(.3,1.05); x,z=q*math.cos(a),q*math.sin(a); m+=bone_long(R.uniform(.2,.36),.013,i,'bone_old').rot(0,R.uniform(0,360),R.uniform(-14,14)).move(x,float(H(x,z)[0])+.03,z)
    return m
def rod_stand(seed=0,n=3):
    """driftwood trestle with fishing rods, lines and hooks. front +z, ~1 m wide"""
    R=rng(seed); m=Mesh()
    for x in (-.42,.42):
        for s in (-1,1): m+=root('wood_grey',[(x+R.uniform(-.03,.03),0,s*.24),(x,.42,s*.05),(x,.80,-s*.07)],.024,.018,seed+int(x*10)+s,7,6)
        for y in (.60,.625,.65): m+=torus('rope',.048,.008,9,4,'y').rot(12,0,8).move(x,y,0)
    m+=root('wood_grey',[(-.58,.70,0),(0,.68,.01),(.58,.71,0)],.024,.020,seed+7,9,6)
    for i in range(n):
        x=-.32+.32*i; L=R.uniform(1.6,2.0); a=(x-.0,.0,-.34); b=(x+R.uniform(-.1,.1),L*.72,.62); P=spline([a,(x,.69,.02),b],9); m+=tube('wood_rough',P,np.linspace(.013,.004,9),5)
        e=np.array(b); m+=tube('rope',[e,e+[.0,-L*.35,.015],e+[.01,-L*.52,.0]],.0022,3,False)+hook(.34,i).move(e[0]+.01,e[1]-L*.52,e[2])
        for k in range(4): m+=torus('rope',.015,.004,7,3,'z').move(P[2][0],P[2][1]+.0,P[2][2]+.012*k)
    return m
def post_moor(h=1.0,seed=0):
    """leaning mooring post with rope turns. rope leaves at y=.62*h"""
    m=root('wood_grey',[(0,-.35,0),(.02,h*.4,.01),(.05,h,.02)],.085,.07,seed,9,9,.10)+cyl('end_grain',.066,.01,9).move(.05,h-.004,.02)
    for i in range(5): m+=torus('rope',.092,.014,12,5,'y').rot(5*math.sin(i*2),0,6*math.cos(i*3)).move(.03,h*.58+.026*i,.012)
    return m+algae_ring(.095,.35).move(.0,.02,0)
def algae_ring(r,h): 
    m=Mesh()
    for i in range(5): a=i*72; m+=card('algae_hang',r*1.5,h).move(0,-.02,r).rot(0,a,0)
    return m
def oar(L=1.7,seed=0): return tube('wood_grey',[(-L/2,.03,0),(0,.034,0),(L*.28,.03,0)],[.017,.021,.018],7)+block('wood_grey',L*.27,.018,.13,.006,seed,.002).map(lambda v:v*[1,1,1]+np.stack([v[:,0]*0,v[:,0]*0,v[:,2]*.25*np.clip(v[:,0]*3,-1,1)],1)).move(L*.38,.02,0)
# ------------------------------------------------------------------ the gawping faces
@lru_cache(None)
def gawping_face(seed=0,w=.90,h=1.97,H=3.52,tris=4200,mat='statue_stone'):
    """HERO. Giant face carved round a doorway: its gaping mouth IS the opening (w x h stays clear). Wall plane z=0, front +z. The face's own left eye (+x) is a polished stone. eye centre = GAWP_EYE"""
    R=rng(seed); s=seed*11.3; ex,ey=.47,2.66; tilt=[0,.05,-.05][seed%3]
    def d2(p,r=.10): q=np.stack([np.abs(p[:,0])-w/2+r-.012,p[:,1]-h+r-.012],1); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    def f(p):
        x,y,z=p.T; a=np.abs(x); q=np.stack([a,y,z],1); m=d2(p); E=np.stack([a,y-(tilt*.6)*np.sign(x),z],1)
        d=sd_ellipsoid(p,(0,1.62,-.10),(1.26,H-1.66,.40))
        d=smin(d,sd_ellipsoid(q,(.80,1.98,.12),(.30,.30,.25)),.10); d=smin(d,sd_ellipsoid(q,(.86,.75,.02),(.24,.75,.20)),.14)      # cheekbones, long jowls
        d=smin(d,np.sqrt((m-.085)**2+(z-.27)**2)-.092-.012*np.sin(y*9+s),.04)                              # lips
        gr=np.sqrt((m-.27-.05*np.sin(y*1.7+.6))**2+((z-.34)*.8)**2)-.055; d=smax(d,-gr,.05)                   # deep fold round the stretched mouth
        d=smin(d,sd_capsule(p,(tilt,3.00,.22),(tilt*.4,2.38,.47),.075,.135),.05); d=smin(d,sd_ellipsoid(q,(.165,2.34,.36),(.10,.095,.12)),.035)
        d=smax(d,-sd_ellipsoid(q,(.092,2.262,.45),(.052,.05,.085)),.015)
        d=smax(d,-sd_ellipsoid(E,(ex,ey,.40),(.275,.245,.22)),.04)                                          # sockets
        d=smin(d,sd_sphere(E,(ex,ey,.17),.185),.008)                                                        # bulging eyes
        rr=np.sqrt(((a-ex)/1.12)**2+(E[:,1]-ey)**2); lid=np.where(E[:,1]>ey,.0,.012); d=smin(d,np.sqrt((rr-.215)**2+(z-.27)**2)-.040+lid,.012)
        d=smax(d,-(np.sqrt((rr-.275)**2+(z-.34)**2)-.028),.02); d=smin(d,np.sqrt((rr-.335-.02*np.sin(E[:,1]*8))**2+(z-.20)**2)-.045,.05)  # bags
        d=smax(d,-sd_sphere(np.stack([x+ex,E[:,1],z],1),(0,ey-.01,.375),.075),.008); d=smax(d,-sd_sphere(np.stack([x-ex,E[:,1],z],1),(0,ey,.372),.085),.006)
        for k,(y0,am,r0) in enumerate(((3.06,.10,.080),(3.24,.07,.040),(3.36,.04,.034))): d=smin(d,np.sqrt((y-y0-am*np.exp(-((a-.50)/.26)**2)+.10*a*a)**2+(z-(.30,.20,.11)[k]+.22*a*a)**2)-r0,.03)
        d=smin(d,sd_ellipsoid(q,(1.17,2.45,.04),(.11,.36,.15)),.03); d=smax(d,-sd_ellipsoid(q,(1.19,2.45,.20),(.055,.24,.10)),.02)   # ears
        d=smax(d,-(m-.012),.02)
        d=d+.024*fbm(p*3.1+s,3)+.008*noise3(p*15+s)
        c=np.abs(x*.8+.35*np.sin(y*2.3+s)-.62*(1 if seed%2 else -1)+.10*noise3(p*4+s))-.022; d=smax(d,-np.maximum(c,.10-z),.01)
        return np.maximum(np.maximum(d,-z-.03),np.maximum(-y,y-H-.06))
    m=carve(mat,f,(-1.45,0,-.03),(1.45,H+.08,.64),.03,tris)
    return m
GAWP_EYE=lambda seed=0:(.47,2.66+[0,.05,-.05][seed%3]*.6,.335)
def gawp_eye(seed=0): 
    x,y,z=GAWP_EYE(seed); return sphere('crystal_blue',.068,12,8).move(x,y-.068,z-.0)+torus('iron_cast',.070,.008,14,5).move(x,y,z+.012)+sphere('obsidian',.024,8,6).scale(1,1.6,.7).move(x,y-.038,z+.050)
def tongue(seed=0,L=1.15,w=.62):
    """stone tongue lolling out over the floor in front of a gawping face. z from -.1 to L, 5 cm thick"""
    n=11; m=grid('statue_stone',w,L+.1,9,n,lambda x,z:np.zeros_like(x)); 
    def fn(v): t=np.clip((v[:,2]+(L+.1)/2)/(L+.1),0,1); k=np.sqrt(np.clip(1-np.maximum(0,(t-.72)/.28)**2,0,1)); x=v[:,0]*k*(1+.06*np.sin(t*7+seed)); e=np.abs(v[:,0])/(w/2); y=.052*np.sqrt(np.clip(1-e**4,0,1))*np.sqrt(np.clip((1-t)*9,0,1))-.016*np.exp(-(v[:,0]/.035)**2)*(t<.9)+.006*np.sin(t*24)*(1-e); return np.stack([x,y-.004,-.1+t*(L+.1)],1)
    return m.map(fn)
# ------------------------------------------------------------------ river pieces
def culvert(w=4.4,h=3.4,seed=0,mat='statue_dark',spring=.45):
    """masonry culvert mouth with a heavy rusted portcullis grate. clear w x h, base y=0, front +z, .5 deep, black inside"""
    ry=w/2*.62; hs=h-ry; m=Mesh(); R=rng(seed)
    for s in (-1,1):
        y=0;i=0
        while y<hs-.05: hh=min(R.uniform(.34,.5),hs-y); m+=block(mat,.46+.1*(i%2),hh-.006,.6,.03,seed+i+(s>0)*20,.012,seg=2,chip=.04).move(s*(w/2+.22),y,0); y+=hh; i+=1
    m+=arch_ring(mat,w,hs,.46,.6,17,seed+3,.07,ey=ry/(w/2),rough=.012)
    O=lambda x:hs+ry*math.sqrt(max(0,1-(x/(w/2))**2)); n=int(w/.26)
    for i in range(n+1):
        x=-w/2+.04+(w-.08)*i/n; t=O(x)+.04; b=R.uniform(-.03,.03); bent=(i in (n//2+1,n//2+2)); m+=tube('iron_rust',[(x,-.02,0),(x+b+(.10 if bent else 0)*(1 if i%2 else -1),t*.45,.05*bent),(x,t,0)],[.030,.026,.030],6)
    for y in (h*.22,h*.5,h*.74): 
        x=w/2*math.sqrt(max(0,1-max(0,(y-hs)/ry)**2)); m+=box('iron_rust',2*x+.06,.085,.032,.006).move(0,y,.0)
        for i in range(n+1): q=-w/2+.04+(w-.08)*i/n; m+=studz('iron_cast',q,y+.042,.018,.022,.016) if abs(q)<x and i%2 else Mesh()
    a=np.linspace(0,pi,13); V=np.vstack([[0,hs*.5,-.24],[[w/2,0,-.24]],np.stack([np.cos(a)*w/2,hs+np.sin(a)*ry,a*0-.24],1),[[-w/2,0,-.24]]]); k=len(V)-1; m.add('coal',V,[[0,i,i+1] for i in range(1,k)]+[[0,k,1]],V[:,:2])
    for i in range(7): x=R.uniform(-.45,.45)*w; y=(h*.22,h*.5,h*.74)[i%3]; L=R.uniform(.5,1.1); m+=card('algae_hang' if i%2 else 'riverweed',L*.6,L).rot(0,0,0 if i%2 else 180).move(0,0 if i%2 else L,0).move(x,y-L+.08,.05+.02*(i%3))
    return m
