"""KIT dungeon hardware. STATIC functions first, PROPS after.
Long tools and weapons (sword, spear, axe, shovel, oar, plank ...) LIE FLAT on y=0 along x, business end at +x: lean one on a wall with rz=70..80.
hang props have their hook at the top. WALL things: back plane z=0."""
from props._kit import *
from props.arch import moss_lump,broken_block,skullless_boss
# =============================================================================== STATIC
def cage(w=1.4,h=1.9,d=1.3,open=True,seed=0):
    """HERO. broken iron cage, door on +z ajar, straw and gnawed bones inside"""
    R=rng(seed); m=Mesh(); I='iron_rust'
    m+=uvshift(box('wood_rough',w+.06,.07,d+.06,.012,seg=3),1).move(0,.03,0)
    for x in (-1,1): m+=block('wood_dark',.12,.05,d+.2,.012,x+4).move(x*w*.36,-.01,0)
    for x in (-1,1):
        for z in (-1,1): m+=warp(box(I,.055,h-.1,.055,.008),.003,int(x+z*2+9)).move(x*w/2,.1,z*d/2)+lathe(I,[(.045,0),(.04,.02),(.02,.03),(.028,.055),(0,.09)],8).move(x*w/2,h,z*d/2)
    for y in (.1,h*.52,h-.05):
        for z in (-1,1):
            if z>0 and y==h*.52: continue
            m+=box(I,w,.045,.018,.004).move(0,y,z*d/2)
        for x in (-1,1): m+=box(I,.018,.045,d,.004).move(x*w/2,y,0)
    def bar(a,b,bend=0,dr=(0,0,1),cut=None):
        a,b=np.array(a,float),np.array(b,float); mid=(a+b)/2+np.array(dr)*bend
        if cut: return tube(I,[a,a+(b-a)*.3+np.array(dr)*bend*.4,a+(b-a)*cut+np.array(dr)*bend],[.0115,.0115,.007],5)
        return tube(I,[a,mid,b] if bend else [a,b],.0115,5)
    def wall(a,b,n,dr,skip=()):
        q=Mesh(); a,b=np.array(a,float),np.array(b,float)
        for i in range(1,n):
            p=a+(b-a)*i/n; r=R.random(); top=p+[0,h-.13,0]
            if i in skip: q+=bar(p,top,.09*(1 if i%2 else -1),dr,.42+.2*R.random()); q+=bar(top,p,-.05,dr,.22)
            else: q+=bar(p,top,R.uniform(-.012,.012) if r<.8 else R.uniform(-.07,.07),dr)
        return q
    m+=wall((-w/2,.12,-d/2),(w/2,.12,-d/2),11,(1,0,0))+wall((-w/2,.12,-d/2),(-w/2,.12,d/2),10,(0,0,1),(6,7))+wall((w/2,.12,-d/2),(w/2,.12,d/2),10,(0,0,1))
    dw=w*.52; x0=-w/2+.02; x1=x0+dw                                       # front: door left, fixed bars right
    m+=wall((x1,.12,d/2),(w/2,.12,d/2),5,(1,0,0)); m+=box(I,.04,h-.12,.03,.005).move(x1+.02,.1,d/2)+box(I,w/2-x1,.045,.018,.004).move((x1+w/2)/2,h*.52,d/2)
    g=Mesh()
    for x in (.02,dw-.03): g+=box(I,.032,h-.24,.026,.005).move(x,0,0)
    for y in (0,h*.42,h-.28): g+=box(I,dw-.02,.04,.018,.004).move(dw/2,y,0)
    for i in range(1,5): x=dw*i/5; b=i==3; g+=tube(I,[(x,.02,0),(x+(.05 if b else 0),h*.4,.03 if b else 0),(x,h-.26,0)],.0115,5)
    g+=warp(box(I,.10,.13,.05,.008),.004,3).move(dw-.05,h*.40,0)+cyl('coal',.011,.002,6).rot(90,0,0).move(dw-.05,h*.40+.075,.026)
    m+=g.rot(2 if open else 0,-72 if open else 0,0).move(x0,.13,d/2+.01)
    for y in (.3,h-.35): m+=cyl(I,.018,.09,6).move(x0,y,d/2+.018)
    for i in range(1,9): z=-d/2+d*i/9; m+=bar((-w/2,h-.03,z),(w/2,h-.03,z),R.uniform(-.05,.01),(0,1,0))
    m+=box(I,.05,.02,d,.004).move(0,h-.02,0)+torus(I,.06,.011,12,5).move(0,h+.055,0)
    m+=chain('iron_chain',[(w*.32,h-.03,-d*.3),(w*.33,h*.55,-d*.28),(w*.28,.13,-d*.22)],.085,.05,.0085,2)+torus(I,.055,.010,10,5,'y').scale(1,1,.8).move(w*.26,.125,-d*.18)
    k=min(w,d); m+=straw_heap(k*.44,.12,seed,40).scale(w/k*.95,1,d/k*.95).move(0,.098,0)
    m+=scatter_bones(k*.36,5,seed+3,.14,.3).move(0,.14,0)+skull_lo(2,240,False).rot(-20,40,70).move(w*.24,.24,d*.12)
    return m+uvshift(lathe('wood_rough',[(0,0),(.09,0),(.115,.075),(.10,.075),(.08,.02),(0,.02)],10),3).move(-w*.24,.11,-d*.24)
def _hook(s=.12,mat='iron_rust'):
    P=[(0,1.05,0),(0,.75,0),(.05,.55,0),(.26,.38,0),(.27,.12,0),(.05,.0,0),(-.18,.10,0),(-.24,.32,0),(-.20,.46,0)]
    return tube(mat,spline(np.array(P)*s+[0,.012,0],13),np.array([.075]*9+[.07,.055,.035,.004])*s*1.1,5)+torus(mat,.126*s,.045*s,8,4).move(0,1.12*s,0)
def chain_run(h=2.0,seed=0,end='ring',L=.10):
    """hanging chain from y=h down to y=0. end: ring|hook|shackle|none"""
    m=chain('iron_chain',[(0,h,0),(0,.12,0)],L,L*.6,L*.095,seed)
    if end=='hook': m+=_hook(.12)
    elif end=='shackle': m+=torus('iron_rust',.055,.011,10,5).scale(1,1.1,1).move(0,.055,0)+box('iron_rust',.035,.035,.035,.006).move(0,.10,0)
    elif end=='ring': m+=torus('iron_rust',.052,.010,12,5).move(0,.062,0)
    return m
def lever_stand(n=1):
    """WALL base for a lever. prop lever_arm goes with its axle at (0,.22,.075); the plate shows number n (1-6)"""
    m=warp(box('iron_cast',.26,.44,.022,.007),.002,n).move(0,0,.011)+uvshift(box('wood_dark',.33,.52,.03,.010),n).move(0,-.04,0)
    for x in (-1,1):
        q=loft('iron_cast',[[(o,-.075,0),(o,.075,0),(o,.075,.03),(o,.03,.075),(o,-.03,.075),(o,-.075,.03)] for o in (-.007,.007)]); m+=q.move(x*.040,.22,.020)
        m+=stud('brass',.017,.012,8).rot(0,0,-90*x).move(x*.047,.22,.075)
        for y in (.035,.405): m+=studz('iron_rust',x*.105,y,.022,.013,.010)
    m+=box('coal',.05,.27,.002,.0005).move(0,.085,.0225); a,b=(n-1)/6.,n/6.; q=quad('sign_levers',(-.05,.372,.031),(.05,.372,.031),(.05,.432,.031),(-.05,.432,.031),uv='fit'); v,f,u=q.parts['sign_levers']; q.parts['sign_levers']=(v,f,np.stack([a+(b-a)*u[:,0],u[:,1]],1))
    return m+box('brass',.112,.072,.008,.002).move(0,.366,.026)+q
def boulder_giant(r=1.45,seed=0,mat='statue_dark',moss=True):
    """HERO. perfectly carved stone sphere built of ring courses, hairline joints, a few chips. base y=0"""
    m=Mesh(); R=rng(seed); lat=np.radians([-90,-58,-31,-6,20,46,68,90]); cnt=[3,5,7,8,7,5,3]; g=.010/r
    for j,(a0,a1) in enumerate(zip(lat,lat[1:])):
        n=cnt[j]; e=np.arange(n)/n*2*pi+R.uniform(0,2*pi)+0*R.uniform(-.08,.08,n); e=np.append(e,e[0]+2*pi); e[1:-1]+=R.uniform(-.09,.09,n-1); nv=max(3,int((a1-a0)/.15))
        for i in range(n):
            nu=max(4,int((e[i+1]-e[i])/.20)); U=np.linspace(0,1,nu+1); W=np.linspace(0,1,nv+1); cl=max(.12,math.cos((a0+a1)/2)); gu=g/cl/(e[i+1]-e[i]); gw=g/(a1-a0); U=np.concatenate([[0,gu],U[1:-1],[1-gu,1]]); W=np.concatenate([[0,gw],W[1:-1],[1-gw,1]]); K=len(U); u,w=np.meshgrid(U,W); du=(np.minimum(u,1-u)<gu*.5)|(np.minimum(w,1-w)<gw*.5)
            lo=e[i]+(e[i+1]-e[i])*u; la=a0+(a1-a0)*w; P=np.stack([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],-1).reshape(-1,3); cor=(np.minimum(u,1-u)<.16)&(np.minimum(w,1-w)<.2); rr=r*np.ones(len(P))-np.where(du.ravel(),.016,0)-.05*np.clip(noise3(P*5+seed*3+j)-.42,0,1)-np.where(cor.ravel(),.05*np.clip(noise3(P*3+seed+20)-.25,0,1),0)
            V=P*rr[:,None]; F=[]
            for y in range(len(W)-1):
                for x in range(K-1): q=y*K+x; F+=[[q,q+1,q+K+1],[q,q+K+1,q+K]]
            o=R.uniform(0,1,2); m.add(mat,V,F,np.stack([(lo*cl).ravel()*r/tile(mat)+o[0],la.ravel()*r/tile(mat)+o[1]],1))
    m=m.rot(17,9,24).move(0,r,0)
    if moss:
        for i,(a,t,sz) in enumerate(((20,18,.9),(150,30,.6),(265,24,.75))): c=rotmat(t,a,0); m+=patch('decal_moss',1,1,lambda U,V,c=c,sz=sz:(lambda q:q/np.linalg.norm(q,axis=1)[:,None]*(r+.006))(np.stack([(U-.5)*sz,U*0+r,(.5-V)*sz],1))@c.T+[0,r,0],7,7)
    return m
def cauldron(r=.36,full=True,seed=0):
    """cast-iron belly pot on three feet, lugs and bail"""
    I='iron_cast'; m=lathe(I,[(0,.07),(r*.5,.085),(r*.86,.17),(r,r*.78),(r*.98,r*1.05),(r*.80,r*1.36),(r*.80,r*1.44),(r*.90,r*1.50),(r*.90,r*1.55),(r*.76,r*1.53),(r*.74,r*1.38),(r*.88,r*1.1)]+([] if full else [(r*.9,r*.7),(r*.5,.13),(0,.12)]),18)
    m+=lathe(I,[(r*1.005,r*.88),(r*1.035,r*.90),(r*1.035,r*.93),(r*1.0,r*.95)],18)
    for i in range(3): a=i*2*pi/3+.5; c,s=math.cos(a),math.sin(a); m+=tube(I,[(c*r*.62,.13,s*r*.62),(c*r*.74,.05,s*r*.74),(c*r*.80,0,s*r*.80)],[.045,.032,.038],6)
    for s in (-1,1): m+=torus(I,.045,.011,10,5).move(s*(r*.93+.035),r*1.42,0)
    a=np.linspace(pi,0,13); m+=tube('iron_rust',np.stack([np.cos(a)*(r*.93+.045),r*1.42+np.sin(a)*r*1.05,a*0],1),.011,5)
    if full:
        def disc(v): k=np.minimum(1,(r*.86)/np.maximum(np.hypot(v[:,0],v[:,2]),1e-6)); return np.stack([v[:,0]*k,v[:,1]+r*1.14,v[:,2]*k],1)
        m+=grid('fish_rot',r*1.7,r*1.7,8,8,lambda x,z:.012*noise3(np.stack([x*16,z*16,x*0+seed],1))).map(disc)+bone_long(.34,.016,2).rot(0,30,48).move(.10,r*1.32,.02)
    return m
def hearth_ogre(r=.85,seed=0):
    """HERO. round boulder hearth, ember bed, tripod with a big pot, bones around. Add fire fx at y .35, light at y .6"""
    R=rng(seed); m=Mesh(); n=11
    for i in range(n):
        a=i*2*pi/n; q=block('cave_wall',r*.60*R.uniform(.92,1.06),R.uniform(.26,.40),R.uniform(.26,.36),.06,i+3,.022,seg=3,chip=.05).jitter(.03,4,i).rot(R.uniform(-5,5),0,R.uniform(-5,5)); m+=q.uvscale(2).rot(0,math.degrees(a),0).move(math.sin(a)*r,-.04,math.cos(a)*r)
        if i%2: m+=rock('cave_wall',.10*R.uniform(.7,1.2),i,40).uvscale(2.2).move(math.sin(a+.25)*(r+.02),.26,math.cos(a+.25)*(r+.02))
    bed=lambda x,z,k,o:k*np.clip(1-(np.hypot(x,z)/(r*.88))**2,-.3,1)+o
    m+=grid('coal',r*1.9,r*1.9,10,10,lambda x,z:bed(x,z,.17,.03*noise3(np.stack([x*9,z*9,x*0+4],1)))); m+=grid('ember',r*1.5,r*1.5,14,14,lambda x,z:bed(x,z,.17,-.01+.05*noise3(np.stack([x*15,z*15,x*0+4],1))))
    for i in range(16): a=R.uniform(0,2*pi); q=r*.6*math.sqrt(R.random()); m+=uvshift(rock('coal' if i%3 else 'ember',R.uniform(.04,.075),i%6,24),i).move(q*math.cos(a),.13*(1-(q/r)**2),q*math.sin(a))
    for i in range(6): a=i*1.05+.4; L=.62; m+=root('bark_black' if i%2 else 'coal',[(math.cos(a)*L,.14,math.sin(a)*L),(math.cos(a)*L*.5,.22,math.sin(a)*L*.5),(math.cos(a)*.05,.27,math.sin(a)*.05)],.06,.045,i,7,7,.12)
    top=np.array([0,1.95,0])
    for i in range(3): a=i*2*pi/3+.35; f=np.array([math.cos(a)*(r+.28),0,math.sin(a)*(r+.28)]); d=(top-f)/np.linalg.norm(top-f); m+=root('wood_dark',[f,f+(top-f)*.5+[.02,0,.03],top+d*.32],.045,.032,i+7,9,7,.10)
    for y in (1.88,1.93,1.98): m+=torus('rope',.075,.013,10,5,'y').rot(0,0,R.uniform(-10,10)).move(0,y,0)
    m+=chain('iron_chain',[(0,1.86,0),(0,1.30,0)],.09,.055,.009,1)+cauldron(.36,True).rot(0,25,0).move(0,.36,0)+tube('wood_rough',[(.10,.80,.06),(.24,1.12,.14),(.36,1.42,.22)],[.012,.014,.016],6)
    for i in range(12): a=R.uniform(0,2*pi); q=r+R.uniform(.35,.85); L=R.uniform(.16,.5); m+=bone_long(L,L*.035+.004,i,'bone_old' if i%2 else 'bone').rot(0,R.uniform(0,360),R.uniform(-5,5)).move(q*math.cos(a),L*.055,q*math.sin(a))
    m+=ribcage(.34,2).rot(0,40,0).move(r+.42,0,.55)+skull_lo(1,240,False).scale(1.15).rot(-15,-50,20).move(-r-.38,.10,.42)
    return m+decal('decal_soot',r*4.2,r*4.2,.012)
def nest_giant(r=1.5,seed=0):
    """3 m nest of river weed, driftwood and bones, bowl in the middle"""
    R=rng(seed); s=seed*3.1; ring=lambda q:.55*np.exp(-((q-r*.72)/(r*.22))**2)
    def hf(x,z): q=np.hypot(x,z); n=noise3(np.stack([x*4+s,z*4,x*0],1)); return np.where(q<r*1.04,ring(q)*(1+.35*n)+.05*noise3(np.stack([x*11,z*11,x*0+s],1))+.03,-.03)
    g=grid('leaf_litter',2.15*r,2.15*r,20,20,hf); v,f,u=g.parts['leaf_litter']; m=Mesh().add('leaf_litter',v,f[(v[f][:,:,1]>0).any(1)],u); al=grid('algae',2.0*r,2.0*r,16,16,lambda x,z:hf(x,z)-.035+.09*noise3(np.stack([x*5+7,z*5,x*0],1))); v,f,u=al.parts['algae']; m.add('algae',v,f[(v[f][:,:,1]>.02).any(1)],u)
    for i in range(58):
        a=R.uniform(0,2*pi); q=r*R.uniform(.55,.98); t=a+pi/2+R.uniform(-.6,.6); L=R.uniform(.35,.95); y=float(ring(q))+R.uniform(0,.08); c=np.array([q*math.cos(a),y,q*math.sin(a)]); d=np.array([math.cos(t),R.uniform(-.12,.12),math.sin(t)])*L/2
        m+=root(['wood_grey','bark_black','root_bark','wood_grey'][R.integers(4)],[c-d,c+np.array([math.cos(a),0,math.sin(a)])*L*L*.12+[0,R.uniform(-.02,.05),0],c+d],R.uniform(.016,.034),.008,i,6,5,.1)
    for i in range(26): a=R.uniform(0,2*pi); q=r*R.uniform(.35,.95); L=R.uniform(.2,.55); m+=bone_long(L,L*.034+.004,i,'bone' if i%2 else 'bone_old').rot(0,math.degrees(-a)+90+R.uniform(-45,45),R.uniform(-22,22)).move(q*math.cos(a),float(ring(q))+.06,q*math.sin(a))
    for i in range(4): a=R.uniform(0,2*pi); m+=skull_lo(i,240,False).scale(R.uniform(.9,1.2)).rot(R.uniform(-40,20),R.uniform(0,360),R.uniform(-60,60)).move(r*.62*math.cos(a),float(ring(r*.62))+.09,r*.62*math.sin(a))
    m+=ribcage(.5,3).rot(8,60,10).move(-.25,.10,.15)
    for i in range(16): a=i*pi/8+R.uniform(-.15,.15); h=R.uniform(.4,.7); m+=card('riverweed',.42,h).move(0,-h*.85,0).rot(-52,0,0).rot(0,90-math.degrees(a),0).move(r*.76*math.cos(a),.55,r*.76*math.sin(a))
    return m
def rubble_ring(r=.2,seed=0,n=7,mat='cave_wall'):
    """small stones packed round the foot of a pole"""
    R=rng(seed); m=Mesh()
    for i in range(n): a=i*2*pi/n; m+=uvshift(rock(mat,r*.42*R.uniform(.7,1.2),i%5,34),i).rot(0,R.uniform(0,360),0).move(math.cos(a)*r*.8,-.01,math.sin(a)*r*.8)
    return m
def net_fishing_stretched(w=2.4,h=1.5,seed=0):
    """net between two poles, sagging, with floats, lead weights and things caught in it"""
    R=rng(seed); m=Mesh()
    for s in (-1,1): m+=root('wood_rough',[(s*w/2,-.05,0),(s*(w/2+.02),h*.5,.02),(s*(w/2-.03),h+.22,-.02)],.034,.024,s+3,8,7,.12); m+=rubble_ring(.16,s+2).move(s*w/2,0,0)
    top=lambda u:h-.16*np.sin(np.clip(u,0,1)*pi)-.02; bot=lambda u:.10-.06*np.sin(u*pi)
    def fn(U,V): x=(U-.5)*w*.985; y=bot(U)+(top(U)-bot(U))*V; return np.stack([x,y,.16*np.sin(U*pi)*np.sin(V*pi*.9)+.03*noise3(np.stack([U*5+seed,V*4,U*0],1))],1)
    for i in range(2): m+=patch('net_fishing',1,1,lambda U,V,i=i:fn((U+i)/2,V),6,6)
    u=np.linspace(0,1,14); m+=tube('rope',fn(u,u*0+1),.009,5)+tube('rope',fn(u,u*0),.008,5)
    for i in range(1,10): p=fn(np.array([i/10]),np.array([1.]))[0]; m+=lathe('end_grain',[(0,-.03),(.03,-.022),(.036,0),(.03,.022),(0,.03)],8).rot(0,0,90).move(*p)
    for i in range(1,12): p=fn(np.array([i/12]),np.array([0.]))[0]; m+=sphere('iron_cast',.017,6,4).move(p[0],p[1]-.02,p[2])
    for i in range(4): U,V=R.uniform(.15,.85),R.uniform(.25,.8); p=fn(np.array([U]),np.array([V]))[0]; m+=[fishy(.24,'skin_fish',i).rot(0,R.uniform(-20,20),R.uniform(40,120)),card('riverweed',.22,.4).move(0,-.36,0),card('fishbones_card',.26,.16).rot(0,0,70),card('algae_hang',.24,.45).move(0,-.42,0)][i].move(p[0],p[1],p[2]+.025)
    return m
def guano_mound(r=.5,seed=0,h=None):
    """soft pale droppings heap with streaks"""
    h=h or r*.55; s=seed*4.7+2; R=rng(seed)
    def hf(x,z): q=np.hypot(x,z)/r; n=noise3(np.stack([x*1.8/r+s,z*1.8/r,x*0],1)); n2=noise3(np.stack([x*17,z*17,x*0+s],1)); q=q*(1+.25*n); return np.where(q<1.05,h*np.clip(1-q,0,1)**1.35*(1+.12*n2)+.012*n2*(q<1),-.03)+.002
    g=grid('eggshell',2.3*r,2.3*r,18,18,hf); v,f,u=g.parts['eggshell']; m=Mesh().add('eggshell',v,f[(v[f][:,:,1]>0).any(1)],u)
    for i in range(12): a=R.uniform(0,2*pi); q=r*R.uniform(.5,1.35); x,z=q*math.cos(a),q*math.sin(a); m+=rock('eggshell',R.uniform(.015,.045),i%4,22,.5).move(x,max(0,float(hf(np.array([x]),np.array([z]))[0]))-.008,z)
    return m+decal('decal_guano',r*3.4,r*3.4,.008)
def plinth_chalice(h=1.2,seed=0,mat='statue_stone'):
    """stepped octagonal plinth, top at y=h, .6 across"""
    T='statue_dark'; o=lambda q:q.rot(0,22.5,0)
    m=block(T,.74,.12,.74,.022,seed,.004,seg=2,chip=.03)+block(mat,.60,.09,.60,.02,seed+1,.004,chip=.015).move(0,.118,0)
    m+=o(lathe(mat,[(.29,.205),(.29,.235),(.235,.28),(.215,.31),(.205,h*.55),(.200,h-.27),(.215,h-.255),(.215,h-.235),(.200,h-.22),(.235,h-.15),(.285,h-.11),(.285,h-.085)],8))+o(lathe(T,[(.255,h-.09),(.31,h-.075),(.31,h-.012),(.298,h),(0,h)],8))
    for i in range(8): m+=((box(T,.105,h*.42,.012,.005).move(0,.34,.187)+skullless_boss(.042).move(0,.34+h*.21,.199)) if i%2==0 else box(T,.012,h*.42,.014,.004).move(0,.34,.187)).rot(0,i*45,0)
    return m+moss_lump(.4,.26,.04,seed+1).move(.24,0,.30)+moss_lump(.22,.14,.02,seed+2).move(-.14,.205,.20)
def stone_seat(seed=0,mat='cave_wall'):
    """rough-hewn seat, front +z, seat height ~.45; odd seeds have a back"""
    R=rng(seed); w,d=R.uniform(.55,.72),R.uniform(.45,.55); b=seed%2; s=seed*2.9
    def f(p):
        q=sd_box(p,(0,.22,0),(w/2,.23,d/2),.05); q=smax(q,-sd_ellipsoid(p,(0,.60,.05),(w*.42,.20,d*.48)),.05)
        if b: q=smin(q,sd_box(p,(0,.48,-d/2+.06),(w*.44,.42,.075),.05),.05)
        return q+.030*fbm(p*4+s,3)+.008*fbm(p*15+s,2)
    return sculpt(mat,f,(-w/2-.05,-.05,-d/2-.08),(w/2+.05,1.0 if b else .52,d/2+.05),.03,320).uvscale(2.4)
def blade_pendulum(L=1.7,seed=0):
    """crescent blade on an iron arm, hangs in the xy plane: pivot at (0,L,0), cutting edge at y=0"""
    a=np.radians(np.linspace(-62,62,13)); R0=.62; g=np.radians(np.linspace(-88,88,13)); ou=np.stack([np.sin(a)*R0,R0-np.cos(a)*R0],1); inn=np.stack([np.sin(a*.93)*R0*.98,R0-np.cos(a*.93)*R0*.98+.235*np.cos(g)**.7],1); rg=[]
    for o,i in zip(ou,inn): k=o+(i-o)*.28; rg.append([(o[0],o[1],0),(k[0],k[1],.0075),(i[0],i[1],.009),(i[0],i[1],-.009),(k[0],k[1],-.0075)])
    m=loft('steel',rg)+quad('decal_blood_old',(-.3,.02,.0095),(.3,.02,.0095),(.3,.25,.0095),(-.3,.25,.0095),uv='fit')
    m+=box('iron_rust',.12,.16,.04,.008).move(0,.19,0)+box('iron_rust',.05,L-.36,.024,.005,seg=2).move(0,.33,0)+torus('iron_rust',.045,.017,12,6).move(0,L,0)+lathe('iron_cast',[(.055,0),(.075,.03),(.075,.09),(.055,.12)],10).move(0,.42,0)
    for y in (.23,.31):
        for x in (-.03,.03): m+=studz('iron_cast',x,y,.02,.010,.008)+studz('iron_cast',x,y,-.02,.010,.008,-1)
    return m
def blade_scythe(h=1.3,reach=.42):
    """blade that swings sideways out of a wall slot: spine at x=0 (vertical), belly towards -x. for the skull arch slot"""
    y=np.linspace(0,1,14); x=reach*np.sin(y*pi*.92+.12)**.8; rg=[]
    for t,b in zip(y,x): Y=t*h; rg.append([(-b,Y,0),(-b*.72,Y,.006),(.04,Y,.008),(.04,Y,-.008),(-b*.72,Y,-.006)])
    return loft('steel',rg)+box('iron_rust',.05,h+.06,.026,.005).move(.03,-.03,0)+quad('decal_rust_streak',(-reach*.6,.3,.0088),(.02,.3,.0088),(.02,h*.8,.0088),(-reach*.6,h*.8,.0088),uv='fit')
def weapon_rack(w=1.5,seed=0,full=True):
    """floor rack against a wall (back at -z): spears, axe, swords, hammer"""
    W='wood_dark'; m=Mesh()
    for s in (-1,1): m+=block(W,.07,1.42,.08,.010,seed+s,.004).move(s*w/2,0,-.10)+block(W,.09,.07,.50,.014,seed+s+3,.004).move(s*w/2,0,.03)+beam(W,(s*w/2,.06,.20),(s*w/2,.62,-.09),.05,.04,.008,s+5)
    m+=block(W,w+.16,.07,.05,.010,seed+8,.004,seg=2).move(0,1.18,-.04)+block(W,w+.16,.09,.16,.012,seed+9,.004,seg=2).move(0,.16,.08)+block(W,w+.10,.05,.04,.008,seed+10).move(0,.62,-.09)
    n=7; T=['spear','sword_rusty','axe','sword_rusty','spear','hammer_gnome','sword_rusty']
    for i in range(n):
        x=-w/2+w*(i+.5)/n; m+=box(W,.03,.045,.11,.006).move(x-.045,1.185,.02)+box(W,.03,.045,.11,.006).move(x+.045,1.185,.02)
        if not full or (seed%3==2 and i==3): continue
        q=globals()[T[i]](); lo,hi=q.bounds(); q=q.move(-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,0).rot(90,0,0).rot(0,0,-90 if 'sword' in T[i] else 90); lo,hi=q.bounds(); m+=uvshift(q.move(0,-lo[1],0).rot(-7.5,0,0).move(x,.25,.14),i)
    return m
def notice_board(w=1.1,h=.8,seed=0):
    """WALL thing: framed plank board with pinned scraps and a little roof; base y=0"""
    m=Mesh(); n=4
    for i in range(n): m+=uvshift(box('wood_rough',w-.06,h/n-.004,.022,.004),i).move(0,h*i/n,.012)
    for s in (-1,1): m+=block('wood_dark',.06,h+.08,.045,.010,s+4,.003).move(s*(w/2),-.04,.022)
    for y in (-.05,h-.01): m+=block('wood_dark',w+.16,.06,.05,.010,int(y*9)+7,.003).move(0,y,.026)
    m+=beam('wood_dark',(-w*.56,h+.03,.09),(0,h+.24,.09),.02,.20,.006,3)+beam('wood_dark',(w*.56,h+.03,.09),(0,h+.24,.09),.02,.20,.006,4)
    m+=quad('notice_items',(-w/2+.04,.03,.0265),(w/2-.04,.03,.0265),(w/2-.04,h-.04,.0265),(-w/2+.04,h-.04,.0265),uv='fit')
    for i,(mt,x,y,ww,hh,a) in enumerate((('parchment_1',-.30,.40,.20,.27,6),('parchment_2',.24,.12,.19,.25,-9),('parchment_3',.30,.50,.17,.22,4))):
        q=patch(mt,1,1,lambda U,V,ww=ww,hh=hh:np.stack([(U-.5)*ww,V*hh,.004+.030*(1-V)**2*(.4+.6*U)],1),3,3); m+=q.rot(0,0,a).move(x*w/1.1,y*h/.8,.028)+stud(['brass','iron_rust','brass'][i],.009,.008).rot(90,0,0).move(x*w/1.1-hh*.92*math.sin(math.radians(a)),y*h/.8+hh*.92,.031)
    return m
def map_table(w=1.7,d=1.0,h=.74,seed=0):
    """tactics table: big forest map, pins with flags, candles, dividers, ink"""
    R=rng(seed); W='wood_dark'; m=Mesh(); e=np.linspace(-d/2,d/2,5)
    for i in range(4): m+=uvshift(box(W,w,.045,e[i+1]-e[i]-.004,.008,seg=4),i).move(0,h-.045+R.uniform(-.002,.002),(e[i]+e[i+1])/2)
    for x in (-1,1):
        for z in (-1,1): m+=lathe(W,[(.03,0),(.045,.015),(.045,.06),(.028,.09),(.034,.16),(.048,h*.42),(.034,h*.62),(.030,h*.66),(.045,h*.70),(.045,h-.05)],8).move(x*(w/2-.11),0,z*(d/2-.10))
        m+=box(W,.035,.09,d-.26,.006).move(x*(w/2-.11),h-.135,0)+box(W,.035,.05,d-.26,.006).move(x*(w/2-.11),.12,0)
    m+=box(W,w-.24,.045,.05,.006).move(0,.125,0)
    for z in (-1,1): m+=box(W,w-.26,.09,.03,.006).move(0,h-.135,z*(d/2-.10))
    md=min(w*.74*.72,d*.86); mw=md*4/3; y=lambda x,z:h+.004+.030*np.clip((x-mw*.36)/(mw*.14),0,1)**2+.018*np.clip((-x-mw*.4)/(mw*.1),0,1)**2+.004*noise3(np.stack([x*6,z*6,x*0],1)); m+=patch('map_forest',1,1,lambda U,V:np.stack([(U-.5)*mw,y((U-.5)*mw,(.5-V)*md),(.5-V)*md],1),10,6)
    for i in range(9):
        x,z=R.uniform(-.38,.38)*mw,R.uniform(-.38,.38)*md; t=float(y(np.array([x]),np.array([z]))[0]); hh=R.uniform(.05,.075); c=['cloth_red_felt','cloth_blue','cloth_mustard'][i%3]
        m+=rod('steel',(x,t,z),(x,t+hh,z),.0014,3)+two(Mesh().add(c,[(x,t+hh-.022,z),(x+.028,t+hh-.011,z+.004),(x,t+hh,z)],[[0,1,2]],[(0,0),(.05,.02),(0,.04)]))
    for i in range(5): x,z=R.uniform(-.3,.3)*mw,R.uniform(-.3,.3)*md; m+=lathe(['wood_fancy','bone'][i%2],[(.011,0),(.012,.004),(.005,.010),(.004,.022),(.008,.028),(.005,.036),(0,.038)],7).move(x,h+.006,z)
    m+=candle_cluster(3,seed+2,'wax_white',.7).move(-w*.42,h,-d*.32)+candle_cluster(2,seed+5,'wax_red',.7).move(w*.43,h,d*.30)
    m+=tube('brass',[(0,h+.10,.12),(-.04,h+.05,.13),(-.075,h+.008,.14)],[.004,.004,.001],4)+tube('brass',[(0,h+.10,.12),(.035,h+.05,.12),(.065,h+.008,.12)],[.004,.004,.001],4)+sphere('brass',.009,6,4).move(0,h+.095,.12)
    m+=lathe('ceramic_blue',[(0,0),(.03,0),(.034,.02),(.022,.042),(.018,.048),(.022,.055),(.016,.055),(.012,.04),(0,.04)],10).move(w*.40,h,-d*.30)+tube('eggshell',[(w*.40,h+.03,-d*.30),(w*.415,h+.12,-d*.31),(w*.45,h+.20,-d*.33)],[.0015,.004,.001],4)
    for i in range(3): m+=tube('paper_old',[(w*.30+.02*i,h+.020+.028*(i==2),-d*.44+.045*(i%2)),(w*.05+.03*i,h+.020+.028*(i==2),-d*.42+.045*(i%2))],.018,8)
    return m
def bird_log_statue(seed=0,h=None):
    """bird hacked out of a log with a hatchet: seed%3 = crow | owl | heron. facets, bark-covered stump base. looks to +z"""
    R=rng(seed); h=h or R.uniform(.75,1.2); r=h*.17; s=seed*3.7; kind=seed%3; Q=rotmat(-52 if kind==0 else -30,0,0); A=rotmat(-9,0,0)
    def f(p):
        q=p/h; g=q.copy(); g[:,0]=np.abs(g[:,0])
        if kind==2:                                                                     # heron: slim, long neck, long bill
            d=sd_ellipsoid(q,(0,.42,-.04),(.105,.20,.135)); d=smin(d,sd_capsule(q,(0,.54,.03),(0,.70,-.005),.060,.040),.05); d=smin(d,sd_capsule(q,(0,.70,-.005),(0,.86,.03),.040,.042),.03); d=smin(d,sd_ellipsoid(q,(0,.885,.055),(.048,.046,.070)),.02); d=np.minimum(d,sd_capsule(q,(0,.880,.10),(0,.855,.33),.026,.005)); d=np.minimum(d,sd_capsule(q,(0,.905,.01),(0,.93,-.13),.016,.004)); ey=(.043,.895,.085)
        elif kind==1:                                                                   # owl: broad, ear tufts, face disc
            d=smin(sd_ellipsoid(q,(0,.44,-.01),(.170,.27,.150)),sd_ellipsoid(q,(0,.76,.015),(.150,.120,.125)),.05); d=smin(d,sd_capsule(g,(.085,.84,.02),(.125,.955,.02),.035,.006),.02); d=smax(d,-sd_ellipsoid(g,(.062,.775,.175),(.060,.066,.055)),.008); d=np.minimum(d,sd_capsule(q,(0,.775,.125),(0,.700,.165),.030,.004)); ey=(.060,.775,.128)
        else:                                                                           # crow: hunched, thick beak
            d=smin(sd_ellipsoid(q@A,(0,.46,-.03),(.135,.25,.150)),sd_sphere(q,(0,.755,.065),.100),.07); d=np.minimum(d,sd_capsule(q,(0,.765,.13),(0,.715,.315),.046,.008)); d=smax(d,-sd_box(q,(0,.728,.27),(.06,.004,.09)),.004); ey=(.075,.785,.115)
        d=np.minimum(d,smax(sd_ellipsoid(g,((.125,.150,.095)[kind],.44,-.06),(.042,.215,.115)),.02-g[:,0],.01))                    # folded wings
        d=smin(d,sd_box((q-[0,(.20,.20,.25)[kind],(-.17,-.13,-.17)[kind]])@Q,(0,0,0),(.062,.17,.020),.01),.02); d=smin(d,sd_capsule(q,(0,.17,0),(0,.30,0),.12 if kind!=2 else .07,.09),.04)
        d=np.minimum(smax(d,-sd_sphere(g,ey,.026),.004),sd_sphere(g,(ey[0]-.004,ey[1],ey[2]-.004),.015))
        cell=np.floor((q+[0,.2*q[:,0].mean(),0])*np.array([12,8,12])+s); return (d+.011*noise3(cell*1.7+3)-.006*np.clip(np.cos(q[:,1]*46+q[:,0]*9)*(np.abs(q[:,0])>.09)*(q[:,1]<.62),0,1))*h
    m=swapuv(sculpt('wood_rough',f,(-.24*h,.10*h,-.42*h),(.24*h,1.0*h,.36*h),h*.0165,900)); ey=((.075,.785,.115),(.060,.775,.128),(.043,.895,.085))[kind]
    for x in (-1,1): m+=sphere('coal',.017*h,6,5).move(x*(ey[0]+.001)*h,(ey[1]-.017)*h,(ey[2]+.002)*h)
    m+=uvshift(lathe('bark_oak',[(r*1.25,-.02),(r*1.18,h*.05),(r*1.12,h*.17)],11).jitter(.02,5,seed),seed)+lathe('end_grain',[(r*1.12,h*.17),(0,h*.185)],11,uv_rep=1).jitter(.02,5,seed)
    for i in range(7): a=R.uniform(0,2*pi); q=r*R.uniform(1.4,2.3); m+=warp(box('wood_rough',R.uniform(.04,.09),.008,R.uniform(.02,.04),.002),.004,i).rot(0,R.uniform(0,360),R.uniform(-12,12)).move(q*math.cos(a),.004,q*math.sin(a))
    return m+decal('decal_sawdust',r*5,r*5,.008)
def altar_slab(w=1.9,d=.85,h=.92,seed=0):
    """heavy stone altar, front +z: carved supports, dished top slab, old wax and stains"""
    T='statue_dark';P='statue_stone'; m=block(T,w+.24,.13,d+.26,.03,seed,.006,seg=3,chip=.04)
    for s in (-1,1): m+=block(P,.30,h-.31,d*.78,.03,seed+s+3,.005,seg=2,chip=.02).move(s*w*.33,.125,0)+block(T,.38,.08,d*.88,.02,seed+s+6,.004).move(s*w*.33,h-.20,0)+block(T,.38,.07,d*.88,.02,seed+s+9,.004).move(s*w*.33,.125,0)
    m+=block(T,w*.42,h-.33,d*.52,.015,seed+12,.004,seg=2).move(0,.125,-.02)
    for z in (1,-1): m+=(skull_lo(4,260).remat(P).scale(1.35).move(0,h*.48,d*.26-.02)).rot(0,0 if z>0 else 180,0)
    for s in (-1,1): m+=skullless_boss(.09,P).move(s*w*.33,h*.46,d*.39)+tube(P,spline([(s*w*.10,h*.36,d*.245),(s*w*.16,h*.50,d*.25),(s*w*.12,h*.62,d*.245)],7),[.012,.02,.024,.024,.02,.014,.006],6)
    top=block(P,w,.13,d,.022,seed+20,.006,seg=6,chip=.05).map(lambda v:v-np.stack([v[:,0]*0,.02*np.clip(1-((v[:,0]/(w*.40))**6+(v[:,2]/(d*.36))**6),0,1)*(v[:,1]>.1),v[:,0]*0],1)); m+=top.move(0,h-.13,0)
    return m+decal('decal_blood_old',w*.55,d*.6,h-.012)+candle_cluster(4,seed+1,'wax_white',.9).move(-w*.40,h,-d*.22)+candle_cluster(3,seed+2,'wax_red',.9).move(w*.41,h,-d*.18)
def rope_ladder(h=3.0,w=.36,seed=0):
    """hangs from y=h to the floor, front +z"""
    R=rng(seed); m=Mesh(); sw=lambda y:.03*math.sin(y*1.7+seed)*(1-y/h)
    for s in (-1,1): m+=tube('rope',[(s*w/2+.012*math.sin(y*5+s),y,sw(y)) for y in np.linspace(h,.05,int(h*4))],.011,5)+tube('rope',[(s*w/2,.06,sw(0)),(s*w/2+.02*s,.012,.03),(s*w/2+.06*s,.012,.07)],[.011,.012,.016],5)
    for i in range(int(h/.3)):
        y=.28+i*.3
        if y>h-.1: break
        t=R.uniform(-5,5) if i!=2 else 14; m+=uvshift(tube('wood_rough',[(-w/2-.05,-.004,0),(0,-.010,0),(w/2+.05,-.004,0)],[.015,.017,.015],6),i).rot(0,R.uniform(-6,6),t).move(0,y,sw(y))
        for s in (-1,1): m+=torus('rope',.021,.008,7,4,'x').move(s*w/2,y+s*w/2*math.sin(math.radians(t)),sw(y))
    return m
def scaffold_rough(w=2.0,h=2.1,d=.9,seed=0):
    """lashed poles with a plank deck at y=h+.065"""
    R=rng(seed); m=Mesh(); k=0
    for x in (-1,1):
        for z in (-1,1): m+=root('wood_rough',[(x*w/2+R.uniform(-.03,.03),-.02,z*d/2),(x*w/2,h*.5,z*d/2+.02),(x*w/2+R.uniform(-.04,.04),h+R.uniform(.15,.75),z*d/2)],.045,.034,k,8,7,.1); k+=1
    for y in (h*.36,h-.06):
        for z in (-1,1): m+=root('wood_rough',[(-w/2-.18,y,z*(d/2+.055)),(0,y-.015,z*(d/2+.055)),(w/2+.2,y+.01,z*(d/2+.055))],.036,.030,k,7,6,.1); k+=1
        for x in (-1,1):
            m+=root('wood_rough',[(x*(w/2+.055),y+.055,-d/2-.16),(x*(w/2+.055),y+.055,d/2+.18)],.033,.028,k,5,6,.1); k+=1
            for z in (-1,1):
                for j in range(3): m+=torus('rope',.062,.011,8,4,'y').rot(24*(j-1),R.uniform(0,90),20*(j%2)).move(x*w/2,y+.03+.012*j,z*d/2)
    m+=root('wood_rough',[(-w/2,.18,d/2+.07),(w/2,h-.25,d/2+.08)],.03,.026,k,6,6)+root('wood_rough',[(w/2,.18,-d/2-.07),(-w/2,h-.25,-d/2-.08)],.03,.026,k+1,6,6)
    e=np.linspace(-d/2-.02,d/2+.02,5)
    for i in range(4): L=w+R.uniform(.1,.5); m+=uvshift(warp(box('wood_grey',L,.035,e[i+1]-e[i]-.012,.006,seg=2),.006,i),i).rot(0,R.uniform(-1.5,1.5),0).move(R.uniform(-.08,.08),h+.03,(e[i]+e[i+1])/2)
    return m
def workbench(w=1.6,d=.65,h=.86,seed=0,full=True):
    """joiner's bench against a wall (back -z): vice, saw, chisels, shavings"""
    R=rng(seed); W='wood_rough'; m=Mesh(); e=np.linspace(-d/2,d/2,4)
    for i in range(3): m+=uvshift(warp(box(W,w,.075,e[i+1]-e[i]-.004,.010,seg=4),.003,i),i+seed).move(0,h-.075,(e[i]+e[i+1])/2)
    for x in (-1,1):
        for z in (-1,1): m+=block('wood_dark',.095,h-.07,.095,.012,int(x+3*z+9),.004).move(x*(w/2-.14),0,z*(d/2-.08))
        m+=box('wood_dark',.05,.09,d-.2,.008).move(x*(w/2-.14),.14,0)+box('wood_dark',.05,.09,d-.2,.008).move(x*(w/2-.14),h-.175,0)
    m+=box('wood_dark',w-.3,.09,.045,.008).move(0,h-.175,d/2-.08)
    for i in range(3): m+=uvshift(box(W,w-.34,.025,.16,.005,seg=2),i+9).move(0,.225,-.18+.175*i)
    m+=block(W,.16,.17,.07,.012,3,.003).move(-w*.30,h-.18,d/2+.045)+rod('steel',(-w*.30,h-.09,d/2-.02),(-w*.30,h-.09,d/2+.15),.016,8)+rod('wood_dark',(-w*.30-.11,h-.10,d/2+.14),(-w*.30+.11,h-.08,d/2+.14),.010,6)
    if full:
        y=h; m+=(prism('steel',[(0,0),(.40,.03),(.40,.055),(0,.13)],.0025).move(0,.002,0)+prism('wood_fancy',[(-.11,.015),(0,-.005),(.01,.135),(-.06,.145),(-.115,.10)],.02)).rot(0,14,0).move(-.10,y,-.08)+hammer_gnome().rot(0,35,0).move(.38,y,.08)
        for i in range(4): m+=(tube('wood_fancy',[(0,.014,0),(.05,.014,0),(.10,.014,0)],[.010,.014,.011],6)+box('steel',.09,.004,.014+.004*i,.001).move(.145,.011,0)).rot(0,-70+8*i,0).move(-.55+.05*i,y,.10)
        for i in range(16): x,z=R.uniform(-.3,.6),R.uniform(-.24,.24); a=np.linspace(0,R.uniform(3,7),7); r=np.linspace(.012,.022,7); q=np.stack([np.stack([np.cos(a)*r,np.sin(a)*r+.02,a*.002+o],1) for o in (-.012,.012)],1); m+=two(loft('wood_fancy' if i%3 else W,q,False)).rot(0,R.uniform(0,360),0).move(x,y,z)
        m+=box('wood_plank',.5,.05,.09,.004).rot(0,-6,0).move(.42,y,-.20)+box('wood_plank',.34,.035,.07,.004).rot(0,9,0).move(.45,y+.05,-.19)+candle_cluster(1,3,'wax_white',.8).move(.70,y,.22)+lathe('clay_pot',[(0,0),(.05,0),(.06,.05),(.05,.10),(.044,.10),(.05,.05),(.04,.01),(0,.01)],10).move(-.70,y,-.18)
        for i in range(4): a=i*1.6; m+=rod([W,'steel','iron_rust','wood_fancy'][i],(-.70,y+.02,-.18),(-.70+.06*math.cos(a),y+.21+.02*i,-.18+.05*math.sin(a)),.006,5)
        for i in range(3): m+=uvshift(box('wood_plank',.7-.1*i,.04,.12,.005),i+20).rot(0,4*i-3,0).move(-.1,.25+.042*i,-.05)
    return m+decal('decal_sawdust',w*1.1,d*1.7,.007).move(0,0,.2)
def gnome_shrine_small(seed=0):
    """knee-high house shrine: mossy roof, two posts, niche with a clay gnome, tiny offerings. front +z"""
    S='statue_stone';D='statue_dark'; m=block(D,.62,.12,.46,.022,seed,.005,seg=2,chip=.03)+block(S,.50,.07,.36,.016,seed+1,.004).move(0,.118,0)+block(D,.40,.36,.10,.012,seed+2,.004).move(0,.185,-.11)
    for s in (-1,1): m+=lathe(S,[(.040,0),(.040,.03),(.028,.045),(.031,.16),(.026,.29),(.040,.315),(.040,.35)],8).move(s*.17,.187,.09)+block(D,.05,.34,.12,.008,seed+s+4).move(s*.175,.187,-.03)
    m+=arch_ring(S,.26,.23,.05,.05,7,3,.006,rough=.001).move(0,.19,.10)
    for s in (-1,1): m+=beam('wood_dark',(s*.32,.485,0),(-s*.008,.735,0),.030,.44,.008,s+6)+uvshift(patch('bark_moss',1,1,lambda U,V,s=s:np.stack([s*(.315-.32*V),.535+.245*V+.012*noise3(np.stack([U*5,V*5,U*0+s],1)),(.5-U)*.47*s],1),5,5),s)
    m+=tube('wood_dark',[(0,.765,-.25),(0,.775,.25)],.020,6)+tube('wood_dark',[(0,.77,.24),(.02,.83,.27),(.06,.83,.28)],[.018,.012,.005],5)
    m+=lathe('clay_pot',[(.05,0),(.075,.06),(.05,.12),(.03,.135)],10).move(0,.188,-.02)+sphere('clay_pot',.036,8,6).move(0,.315,-.02)+lathe('cloth_red_felt',[(.043,0),(.030,.045),(.010,.10),(0,.115)],8).move(0,.350,-.02)+lathe('fur_wool',[(0,0),(.030,.035),(.034,.06),(.018,.075)],8).move(0,.262,.012)
    m+=candle(.07,.014,1).move(-.10,.188,.12)+candle(.045,.015,2).move(.11,.188,.11)+lathe('brass',[(0,0),(.03,0),(.036,.016),(.030,.016),(.025,.005),(0,.005)],9).move(.03,.188,.13)
    for i in range(5): m+=cyl(['gold','copper'][i%2],.009,.002,7).rot(4*i,0,5).move(.03+.012*math.cos(i*1.3),.194+.002*i,.13+.012*math.sin(i*1.3))
    return m+moss_lump(.30,.20,.03,seed).move(-.22,.115,.10)+moss_lump(.26,.2,.03,seed+3).move(.28,0,.2)+card('wildflowers',.16,.16).move(-.24,.10,.17)
def sand_pile(rx=1.0,rz=.8,h=.5,seed=0,mat='sand_white'):
    """smooth white dune, feathered to the floor"""
    s=seed*3.9; a=seed*1.3; n=22
    def hf(x,z):
        u,v=x/rx,z/rz; q=np.hypot(u,v)*(1+.07*noise3(np.stack([u*1.4+s,v*1.4,u*0],1))); c=np.clip(q,0,1); e=u*math.cos(a)+v*math.sin(a); y=h*(.5+.5*np.cos(pi*c))**1.12*(1+.10*e); return y+.005*np.sin(e*rx*26+3*noise3(np.stack([u*2,v*2,u*0+s],1)))*np.clip(1-c,0,.4)-.012
    m=grid(mat,2*rx*1.08,2*rz*1.08,n,n,hf); v,f,u=m.parts[mat]; return Mesh().add(mat,v,f[(v[f][:,:,1]>-.011).any(1)],u)
def candle_tops(n=5,seed=0,sc=1.0):
    """wick positions [(x,y,z)] of candle_cluster(n,seed,..,sc)"""
    R=rng(seed+71); out=[]
    for i in range(n): a=i*2.4+R.uniform(-.3,.3); q=.035*math.sqrt(i); out.append((q*math.cos(a)*sc,(R.uniform(.05,.17)*(1-.05*min(i,12))+.014)*sc,q*math.sin(a)*sc))
    return out
def candle_cluster(n=5,seed=0,color='wax_white',sc=1.0):
    """melted-together candles in a wax pool. flames/lights go to candle_tops(n,seed,sc)"""
    R=rng(seed+70); m=Mesh(); T=candle_tops(n,seed,1.0); ext=.05+.022*n**.6
    for i,(x,h,z) in enumerate(T): m+=candle(h-.014,R.uniform(.015,.025),seed+i,color,3).rot(0,R.uniform(0,360),0).move(x,0,z)+lathe(color,[(.045,0),(.036,.010),(.026,.028),(.018,.045)],8).jitter(.006,18,i+seed).move(x,0,z)
    a=np.linspace(0,2*pi,17)[:-1]; rr=ext*(1+.28*noise3(np.stack([np.cos(a)*1.6+seed,np.sin(a)*1.6,a*0],1))); V=np.vstack([[0,.010,0],np.stack([np.cos(a)*rr*.86,a*0+.0085,np.sin(a)*rr*.86],1),np.stack([np.cos(a)*rr,a*0+.0005,np.sin(a)*rr],1)]); F=[]
    for i in range(16): j=(i+1)%16; F+=[[0,j+1,i+1],[i+1,j+1,j+17],[i+1,j+17,i+17]]
    return m.add(color,V,F,V[:,[0,2]]/tile(color)).scale(sc)
def driftwood(seed=0,L=None):
    """bleached log or snag from the river, along x"""
    R=rng(seed+15); L=L or R.uniform(.9,1.9); r=L*R.uniform(.045,.075); P=[(-L/2,r*.9,0),(-L*.2,r*1.15,R.uniform(-.1,.1)*L),(L*.18,r*.95,R.uniform(-.1,.1)*L),(L/2,r*R.uniform(.7,2.2),R.uniform(-.12,.12)*L)]
    m=root('wood_grey',P,r,r*.45,seed,14,8,.25)
    for i in range(2+seed%3): c=spline(P,30)[int(R.uniform(.15,.8)*29)]; a=R.uniform(-1,1); m+=root('wood_grey',[c,c+[.12*L,.10*L*R.random()+.02,a*.14*L],c+[.22*L,.16*L*R.random()+.03,a*.24*L]],r*.45,r*.10,seed+i+4,7,6,.2)
    return m
# =============================================================================== PROPS
def _staves(mat,h,r0,r1,n=14,t=.018,skip=(),seed=0,bulge=lambda t:math.sin(t*pi),solid=True):
    """barrel staves; r0 end radius, r1 belly radius"""
    R=rng(seed); m=Mesh(); ys=np.linspace(0,1,6)
    for i in range(n):
        if i in skip: continue
        a0,a1=2*pi*(i+.02)/n,2*pi*(i+.98)/n; dr=R.uniform(-.0025,.0025); am=(a0+a1)/2; rg=[]
        for q in ys: r=r0+(r1-r0)*bulge(q)+dr; rg.append([(math.sin(a)*rr,q*h,math.cos(a)*rr) for a,rr in ((a0,r-.004),(am,r+.001),(a1,r-.004),(a1,r-t),(a0,r-t))])
        q=loft(mat,rg) if solid else loft(mat,[g[:3] for g in rg],False); v,f,_=q.parts[mat]; T=v[f]
        if not solid and (np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1)*[1,0,1])).sum()<0: q=q.flip()
        m+=uvshift(q,seed*20+i)
    return m
def _hoop(mat,y,r,w=.045,t=.005,n=16): return lathe(mat,[(r-.004,y),(r+t,y+.002),(r+t,y+w-.002),(r-.004,y+w)],n)
def _belly(t): return max(0,math.sin(t*pi))**.85
def _barrel_end(mat,r0,y,seed):
    m=Mesh()
    for i in range(4): x=(i-1.5)*.105; L=2*math.sqrt(max(.01,(r0-.005)**2-(abs(x)+.02)**2)); m+=uvshift(warp(box(mat,L+.02,.014,.101),.0012,i+seed),i+seed).move(0,y,x)
    return m
@prop('barrel',col='cyl',mass=22,sound='wood',brk='wood_plank',float=True)
def barrel():
    h,r0,r1=.82,.235,.305; m=_staves('wood_plank',h,r0,r1,14,.02,(),1,_belly,False); rr=lambda y:r0+(r1-r0)*_belly(y/h)
    for y in (.035,.21,.565,.74): m+=_hoop('iron_rust',y,rr(y+.022),.05)+studz('iron_cast',0,y+.025,rr(y+.022)+.005,.009,.006)
    return m+_barrel_end('wood_rough',r0,.023,1)+_barrel_end('wood_rough',r0,h-.037,8)+cyl('wood_dark',.024,.022,8,bevel=.004).rot(90,0,0).move(0,h*.5,r1-.006)
@prop('barrel_broken',col='cyl',mass=12,sound='wood',float=True)
def barrel_broken():
    h,r0,r1=.78,.235,.30; m=_staves('wood_grey',h,r0,r1,14,.02,(0,1,2,13),3,_belly); rr=lambda y:r0+(r1-r0)*_belly(y/h)
    m+=_hoop('iron_rust',.035,rr(.05),.05)+_hoop('iron_rust',.20,rr(.22),.05)+_hoop('iron_rust',0,.27,.045).rot(17,0,-9).move(.03,.52,-.01)+_barrel_end('wood_grey',r0,.03,3)
    return m+splint('wood_grey',.09,.30,.018,3,.14,3).rot(-90,18,0).move(.09,.17,.235)+splint('wood_grey',.09,.22,.018,5,.12,3).rot(-90,-22,0).move(-.09,.13,.235)
def _crate(w,h,d,seed,mat='wood_plank',frame='wood_rough'):
    m=Mesh(); R=rng(seed); t=.016; n=4
    for f in range(4):
        W=w if f%2==0 else d; D=(d if f%2==0 else w)/2
        for i in range(n): m+=uvshift(box(mat,W-.03,(h-.02)/n-.004,t),seed+f*7+i).rot(0,0,R.uniform(-.5,.5)).move(0,.01+(h-.02)*i/n,D-.022).rot(0,90*f,0)
        for y in (0,h-.062): m+=uvshift(box(frame,W-.075,.06,.020),seed+f+int(y*50)).move(0,y,D-.010).rot(0,90*f,0)
        if f%2==0: m+=beam(frame,(-W/2+.06,.075,D-.012),(W/2-.06,h-.075,D-.012),.050,.016,.003,seed+f).rot(0,90*f,0)
        for x in (-1,1):
            for y in (.03,h-.032): m+=studz('iron_rust',x*(W/2-.07),y,D,.007,.004,1,4).rot(0,90*f,0)
    for x in (-1,1):
        for z in (-1,1): m+=uvshift(box(frame,.052,h+.004,.052,.007),seed+x+z*3+9).move(x*(w/2-.026),0,z*(d/2-.026))
    for y in (.006,h-.020):
        for i in range(n): m+=uvshift(box(mat,(w-.02)/n-.004,.015,d-.03),seed+i+40).move(-w/2+.01+(w-.02)*(i+.5)/n,y,0)
    return m
@prop('crate',col='box',mass=14,sound='wood',brk='wood_plank',float=True)
def crate(): return _crate(.62,.55,.58,1)
@prop('crate_small',col='box',mass=5,sound='wood',brk='wood_plank',float=True)
def crate_small(): return _crate(.42,.28,.32,5,'wood_rough','wood_grey')
@prop('sack',col='hull',mass=11,sound='cloth')
def sack():
    def f(p):
        y=p[:,1]; d=smin(sd_ellipsoid(p,(0,.20,0),(.195,.23,.155)),sd_ellipsoid(p,(.02,.09,.01),(.20,.12,.17)),.05); d=smin(d,sd_capsule(p,(0,.38,0),(.015,.46,0),.045,.036),.05); d=smin(d,sd_capsule(p,(.018,.48,0),(.03,.55,.005),.036,.070),.02); a=np.arctan2(p[:,2],p[:,0]); fold=np.clip((y-.24)/.2,0,1); return smax(d+.012*np.cos(a*8+y*9)*fold+.014*noise3(p*9+3),-y,.02)
    return ground(sculpt('cloth_sack',f,(-.24,-.01,-.22),(.24,.62,.22),.021,330))+torus('rope',.047,.011,10,5,'y').move(.014,.462,0)+torus('rope',.046,.010,10,5,'y').rot(8,0,9).move(.014,.478,0)+tube('rope',[(.055,.468,.01),(.085,.44,.03),(.09,.36,.05),(.10,.33,.06)],[.009,.009,.009,.012],5)
def _basket(h=.24,r=.20,r0=.15,seed=0):
    m=lathe('wicker',[(0,.004),(r0,0),(r0*1.05,.02),((r+r0)/2*1.05,h*.5),(r,h),(r*.94,h),((r+r0)/2*.98,h*.5),(r0*.96,.02),(0,.02)],14)+torus('wicker',r*.985,.014,16,6,'y').move(0,h,0)+torus('wicker',r0*1.03,.010,14,5,'y').move(0,.012,0)+torus('wicker',(r+r0)/2*1.06,.007,14,4,'y').move(0,h*.52,0)
    a=np.linspace(pi,0,11); m+=tube('wicker',np.stack([np.cos(a)*r*.98,h+np.sin(a)*r*1.05,a*0],1),.013,6)+tube('wicker',np.stack([np.cos(a)*r*.98+.006*np.cos(a*12),h+np.sin(a)*r*1.05,.011*np.sin(a*12)],1),.007,4); return m.jitter(.006,6,seed)
@prop('basket_empty',col='cyl',mass=.8,sound='wood',float=True)
def basket_empty(): return _basket(seed=2)
@prop('basket_fish',col='cyl',mass=3,sound='wood',float=True)
def basket_fish():
    m=_basket(seed=1)
    for i,(a,x,z,y,L,t) in enumerate(((20,.02,.05,.215,.34,24),(160,-.03,-.04,.225,.32,-18),(80,.05,-.02,.25,.30,30),(230,-.05,.05,.25,.28,-30),(300,0,0,.285,.30,8))): m+=uvshift(fishy(L,'skin_fish' if i%2 else 'fish_scale',i,n=9,k=6).rot(80,0,t).rot(0,a,0),i).move(x,y,z)
    return m+card('riverweed',.2,.3).move(.06,0,.205)
@prop('fish_a',col='box',mass=.7,sound='wet',float=True)
def fish_a(): return ground(fishy(.36,'skin_fish',1).rot(84,0,0))
@prop('fish_b',col='box',mass=1.1,sound='wet',float=True)
def fish_b(): return ground(fishy(.46,'fish_scale',2,.20,.13).rot(-82,0,0))
@prop('fish_rotten',col='box',mass=.6,sound='wet')
def fish_rotten():
    m=ground(fishy(.40,'fish_rot',4,.22,.09,open_=.9,gut=True).rot(80,0,0))
    for i in range(5): m+=tube('bone',[(-.02+.03*i,.030,-.03),(-.025+.03*i,.050,.015),(-.03+.03*i,.022,.052)],[.0022,.0026,.001],3)
    return m
@prop('fish_big',col='box',mass=16,sound='wet',hang=True)
def fish_big():
    """1.2 m, gutted, hung by the tail: hook at the top"""
    m=ground(fishy(1.2,'skin_fish',3,.27,.17,15,11,True,.8,'fish_scale').rot(0,0,-90)); t=m.bounds()[1][1]; return m+torus('rope',.045,.012,9,5,'y').move(0,t-.10,0)+torus('rope',.043,.011,9,5,'y').move(0,t-.075,0)+tube('rope',[(.035,t-.09,0),(.02,t+.03,0),(0,t+.12,0)],.010,5)+torus('iron_rust',.032,.008,9,5).move(0,t+.15,0)
@prop('hook_chain',col='box',mass=5,sound='metal',hang=True)
def hook_chain(): return chain('iron_chain',[(0,.95,0),(0,.20,0)],.092,.056,.009,1)+_hook(.17)
@prop('chain_hang',col='box',mass=6,sound='metal',hang=True)
def chain_hang(): return chain('iron_chain',[(0,1.2,0),(0,.10,0)],.10,.06,.0098,2)+torus('iron_rust',.050,.010,11,5).move(0,.060,0)
@prop('rope_coil',col='cyl',mass=2.5,sound='cloth')
def rope_coil():
    a=np.linspace(0,2*pi*5.2,84); r=.165+.022*np.sin(a*.37)+.012*np.cos(a*1.3); y=.018+.021*a/(2*pi)+.004*np.sin(a*2.7); P=np.stack([np.cos(a)*r,y,np.sin(a)*r],1); e=P[-1]; P=np.vstack([P,[(e[0]*1.25,.09,e[2]*1.2+.06),(e[0]*1.5,.018,e[2]*1.5+.13),(e[0]*1.45,.015,e[2]*1.4+.22)]]); return tube('rope',P,.015,5)+torus('rope',.030,.010,7,4,'x').move(.165,.07,0)
@prop('bucket_iron',col='cyl',mass=2.2,sound='metal')
def bucket_iron():
    m=lathe('iron_rust',[(0,.012),(.092,.012),(.095,0),(.103,.006),(.135,.255),(.142,.262),(.142,.275),(.132,.275),(.130,.255),(.098,.02),(0,.02)],14)+_hoop('iron_cast',.095,.1165,.018,.004,14)
    for s in (-1,1): m+=box('iron_cast',.012,.045,.03,.003).move(s*.140,.225,0)
    a=np.linspace(pi,0,11); return m+(tube('iron_cast',np.stack([np.cos(a)*.145,np.sin(a)*.15,a*0],1),.0055,5)+tube('wood_rough',[(-.04,.150,0),(.04,.150,0)],.012,6)).rot(62,0,0).move(0,.252,0)
def _shaft(L,r=.015,mat='wood_rough',seed=0,n=6): return uvshift(tube(mat,[(L*q,.004*math.sin(q*5+seed),.005*math.sin(q*4+seed)) for q in np.linspace(0,1,n)],[r*(1.12 if q==0 else 1)*(1+.05*math.sin(q*9)) for q in np.linspace(0,1,n)],7),seed)
@prop('shovel',col='box',mass=2.5,sound='metal')
def shovel():
    m=_shaft(1.0,.016,seed=1).move(-.62,0,0)+rod('wood_rough',(-.625,0,-.07),(-.625,0,.07),.014,6); K=(-1,-.5,0,.5,1)
    rg=[[(x,y+.024*(abs(k)>.6),k*w) for k in K]+[(x,y+.024*(abs(k)>.6)-.004,k*w) for k in K[::-1]] for x,w,y in ((0,.028,.010),(.05,.105,.012),(.12,.115,.006),(.22,.108,-.004),(.28,.080,-.012),(.325,.012,-.018))]; return ground(m+loft('iron_rust',rg).move(.38,0,0)+tube('iron_rust',[(.24,0,0),(.40,.008,0)],[.021,.024],7))
@prop('pickaxe',col='box',mass=3.2,sound='metal')
def pickaxe():
    P=spline([(.26,0,-.30),(.33,0,-.14),(.355,0,0),(.33,0,.14),(.25,0,.31)],11); return ground(_shaft(.86,.018,seed=2).move(-.5,0,0)+tube('iron_rust',P,[.003,.012,.017,.022,.027,.030,.027,.022,.018,.014,.010],5)+box('iron_rust',.075,.062,.062,.012,center=True).move(.352,0,0))
@prop('axe',col='box',mass=2,sound='metal')
def axe():
    m=_shaft(.74,.016,'wood_dark',3).move(-.42,0,0); rg=[]
    for z,w,t in ((-.035,.034,.020),(0,.038,.024),(.05,.036,.016),(.10,.058,.009),(.145,.082,.004),(.165,.088,.0006)): b=.06*max(0,z); rg.append([(.245-w-b,-t,z),(.245+w*.8,-t,z),(.245+w*.8,t,z),(.245-w-b,t,z)])
    return ground(m+loft('iron_rust',rg)+torus('leather_old',.018,.005,8,4,'x').move(-.36,0,0)+torus('leather_old',.018,.005,8,4,'x').move(-.33,0,0))
@prop('hammer_gnome',col='box',mass=1.3,sound='metal')
def hammer_gnome():
    m=_shaft(.32,.013,'wood_fancy',4).move(-.2,0,0)+lathe('steel',[(0,-.062),(.026,-.062),(.029,-.056),(.029,-.034),(.021,-.028),(.021,.020),(.024,.026),(.012,.068),(.002,.075)],8).rot(90,0,0).move(.105,0,0)+torus('brass',.0225,.004,8,4).move(.105,0,-.030)
    for i in range(4): m+=torus('leather',.0145,.004,7,4,'x').move(-.17+.02*i,0,0)
    return ground(m)
@prop('torch_dead',col='box',mass=.7,sound='wood',float=True)
def torch_dead():
    m=root('wood_rough',[(-.30,0,0),(-.05,.006,.004),(.18,0,0)],.015,.020,3,8,7,.1)+tube('cloth_sack',[(.10,0,0),(.15,0,0),(.21,.004,0),(.27,.002,0),(.30,0,0)],[.021,.031,.037,.030,.012],8).jitter(.008,22,1)+tube('coal',[(.17,.002,0),(.23,.004,0),(.285,.003,0),(.315,0,0)],[.036,.0405,.032,.010],8).jitter(.010,24,2)
    for i in range(3): m+=torus('iron_rust',.026+.004*i,.0035,8,4,'x').rot(0,8*i,0).move(.115+.028*i,0,0)
    return ground(m)
@prop('helmet_rusty',col='ball',mass=1.6,sound='metal')
def helmet_rusty():
    m=lathe('iron_rust',[(.118,0),(.124,.004),(.123,.05),(.116,.10),(.096,.145),(.058,.178),(.020,.192),(.010,.215),(0,.222)],14).scale(.92,1,1.08)+lathe('iron_rust',[(.112,0),(.110,.09),(.088,.135),(0,.170)],10).flip().scale(.92,1,1.08); m=m.jitter(.007,9,2)
    m+=lathe('iron_cast',[(.120,-.004),(.130,0),(.130,.024),(.121,.028)],14).scale(.92,1,1.08)+box('iron_cast',.024,.125,.007,.002).rot(6,0,0).move(0,-.075,.137); a=np.linspace(0,pi,10); m+=tube('iron_cast',np.stack([a*0,.012+np.sin(a)*.183,np.cos(a)*.134],1),.008,5)
    for i in range(8): a=i*pi/4+.4; m+=stud('iron_cast',.006,.005).rot(90,0,0).rot(0,math.degrees(a),0).move(math.sin(a)*.120,.012,math.cos(a)*.140)
    for s in (-1,1): m+=tube('leather_old',[(s*.108,0,.02),(s*.112,-.05,.03),(s*.095,-.072,.045)],[.008,.009,.006],4)
    return ground(m)
def _hand(s=1.0,mat='leather',seed=0,curl=.35,cuff=.055):
    """empty glove lying palm down, fingers +x"""
    def f(p):
        d=sd_box(p,(0,.022,0),(.050,.017,.046),.016); d=smin(d,sd_capsule(p,(-.05,.024,0),(-.14,.030,0),.034,cuff),.03)
        for i in range(4): z=(i-1.5)*.024; L=(.060,.076,.074,.056)[i]; c=.012+curl*.03; d=smin(d,sd_capsule(p,(.045,.022,z),(.05+L*.55,.024+c,z*1.18),.0125,.0125),.008); d=smin(d,sd_capsule(p,(.05+L*.55,.024+c,z*1.18),(.05+L,.016+c*.2,z*1.28),.0125,.0105),.006)
        d=smin(d,sd_capsule(p,(-.012,.022,.042),(.045,.020,.078),.0155,.012),.012); d=smax(d,-sd_capsule(p,(-.125,.030,0),(-.18,.032,0),cuff*.72,cuff*.95),.006); return d+.0025*noise3(p*40+seed)
    return ground(sculpt(mat,f,(-.16,-.03,-.09),(.16,.10,.11),.0085,340)).scale(s)
@prop('glove_leather',col='box',mass=.2,sound='cloth')
def glove_leather(): return _hand(1,'leather',1)+torus('leather_old',.044,.005,10,4,'x').scale(1,1,1.15).move(-.105,.044,0)
@prop('gauntlet',col='box',mass=1.1,sound='metal')
def gauntlet():
    """articulated steel hand over a leather glove, lying palm down"""
    m=_hand(1.12,'steel',2,.45,.040); S='steel'; Y=.024
    def arc(P,w=0): q=loft(S,P,False); v,f,_=q.parts[S]; T=v[f]; return two(q if np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1].sum()>0 else q.flip(),.001)
    def lame(w,h,L,n=7): return arc([[(o*L/2,h*math.cos(a)*(1+.10*(o<0)),w*math.sin(a)*(1+.06*(o<0))) for a in np.linspace(-1.25,1.25,n)] for o in (-1,1)])
    for i in range(4): m+=lame(.060-.001*i,.050-.002*i,.032).move(-.045+.027*i,Y,0)
    m+=arc([[(x,Y+k*.060*math.cos(a),k*.066*math.sin(a)) for a in np.linspace(-1.45,1.45,9)] for x,k in ((-.062,.86),(-.10,.92),(-.15,1.08),(-.185,1.26))])
    m+=tube('brass',[(-.185,Y+1.27*.060*math.cos(a),1.27*.066*math.sin(a)) for a in np.linspace(-1.45,1.45,9)],.0042,5)+tube('brass',[(-.064,Y+.002+.88*.060*math.cos(a),.88*.066*math.sin(a)) for a in np.linspace(-1.35,1.35,7)],.003,4)
    for i in range(4):
        z=(i-1.5)*.027; L=(.060,.076,.074,.056)[i]*1.12; ya=-math.degrees(math.atan2(z*.28,L))
        for k,(t,y,p) in enumerate(((.12,.026,10),(.48,.033,-6),(.86,.026,-26))): m+=lame(.0170-.0012*k,.0195-.001*k,L*.36,6).rot(0,0,p).rot(0,ya,0).move(.052+L*t,Y+y-.006,z*(1+.28*t))
        m+=stud('brass',.0045,.004).move(.044,Y+.047-.010*abs(i-1.5),z)
    return ground(m)
def _boot(mat,sole,s=1.0,seed=0,ogre=False):
    def f(p):
        d=sd_ellipsoid(p,(.105,.052,0),(.105,.052,.050)); d=smin(d,sd_box(p,(.02,.045,0),(.09,.032,.038),.02),.03); d=smin(d,sd_capsule(p,(-.035,.06,0),(-.040,.17,0),.050,.052),.035); d=smin(d,sd_capsule(p,(-.040,.17,0),(-.050+.03*ogre,.29,.008),.054,.066+.01*ogre),.03); d=d+.006*noise3(p*17+seed)+.005*np.cos(p[:,1]*95+p[:,0]*20)*np.clip(1-np.abs(p[:,1]-.13)/.05,0,1)
        d=smax(d,p[:,1]-.285-.02*np.sin(p[:,0]*30),.004); d=smax(d,-sd_capsule(p,(-.045,.20,0),(-.052,.34,.008),.043,.060),.004); return smax(d,-p[:,1]+.006,.004)
    m=sculpt(mat,f,(-.13,0,-.085),(.22,.32,.085),.0125,330); o=[(-.092,-.028),(-.06,-.043),(.02,-.036),(.10,-.050),(.17,-.044),(.205,-.018),(.205,.016),(.17,.042),(.10,.050),(.02,.036),(-.06,.043),(-.092,.028)]; return ground(m+prism(sole,o,.013)+prism(sole,[(-.092,-.028),(-.06,-.043),(-.012,-.038),(-.012,.038),(-.06,.043),(-.092,.028)],.018).move(0,-.012,0)).scale(s)
@prop('boot_leather',col='box',mass=.7,sound='cloth')
def boot_leather():
    m=_boot('leather','leather_old',1,1)
    for i in range(3): y=.112+.035*i; m+=tube('rope',[(.030-.02*i,y,-.040),(.045-.022*i,y+.008,0),(.030-.02*i,y,.040)],.003,3)
    return m+box('brass',.03,.026,.005,.002).move(-.045,.235,.064)
@prop('boot_ogre',col='box',mass=4,sound='cloth')
def boot_ogre():
    """huge patched boot, .55 long"""
    m=_boot('leather_old','wood_dark',1.75,5,True)+warp(box('leather',.11,.10,.010,.003),.006,1).rot(0,0,12).move(.02,.10,.084)+warp(box('cloth_sack',.10,.12,.010,.003),.006,2).rot(0,0,-8).move(-.07,.30,.098)
    for s in (-1,1):
        for x in (-.06,.05,.16,.26): m+=stud('iron_rust',.010,.008).rot(90*s,0,0).move(x,.035,s*(.070 if x<.2 else .076))
    for i in range(3): y=.215+.062*i; x=.028-.020*i; m+=tube('rope',[(x-.03,y,-.090),(x+.022,y+.006,-.045),(x+.034,y+.008,0),(x+.022,y+.006,.045),(x-.03,y,.090)],.0075,4)
    return ground(m)
def _cone_hat(mat,band,h,r,brim,bend,seed,flop=0):
    m=lathe(mat,[(r*brim,0),(r*(brim+1)/2,.012),(r,.018),(r*.92,h*.18),(r*.72,h*.42),(r*.46,h*.66),(r*.22,h*.86),(r*.07,h*.98),(0,h)],14)+lathe(mat,[(r*brim*.99,-.001),(r*.95,.010),(r*.6,h*.40),(0,h*.7)],10).flip()+lathe(band,[(r*.995,.020),(r*1.03,.026),(r*.985,.052),(r*.95,.055)],14)
    def fn(v): t=np.clip(v[:,1]/h,0,1); w=.010*noise3(v*14+seed); rr=np.hypot(v[:,0],v[:,2])/(r*brim); return v+np.stack([bend*t**2.2*h,-flop*t**2.4*h,.10*h*np.sin(t*5+seed)*t],1)+np.stack([w,w*.6+.016*np.sin(np.arctan2(v[:,2],v[:,0])*3+seed)*(t<.02)*rr**2*(rr>.8),w],1)
    return ground(m.map(fn))
@prop('hat_felt_red',col='hull',mass=.2,sound='cloth')
def hat_felt_red(): return _cone_hat('cloth_red_felt','leather',.40,.105,1.18,.42,1,.10)
@prop('hat_felt_purple',col='hull',mass=.2,sound='cloth')
def hat_felt_purple(): return _cone_hat('cloth_purple_felt','cloth_mustard',.34,.115,1.62,.62,3,.30)+box('brass',.034,.030,.006,.002).move(0,.026,.121)
@prop('hat_bowler',col='cyl',mass=.2,sound='cloth')
def hat_bowler():
    return (lathe('cloth_tweed',[(.128,.012),(.146,.022),(.150,.030),(.146,.031),(.126,.019),(.100,.018),(.099,.06),(.095,.095),(.078,.122),(.045,.137),(0,.142)],18)+lathe('cloth_tweed',[(.128,.011),(.098,.010),(.094,.08),(0,.125)],12).flip()+lathe('cloth_purple_felt',[(.1005,.019),(.1030,.022),(.1018,.046),(.0995,.048)],18)+two(quad('cloth_purple_felt',(.098,.020,.02),(.106,.022,.055),(.104,.05,.06),(.096,.046,.02)))).scale(.9,1,1.08)
def _heater(w,h,n=9):
    """heater shield outline (x,y) from the tip round"""
    t=np.linspace(0,1,n); R=np.stack([w/2*np.sin(t*pi/2)**.75,h*.60*t**1.25],1); R=np.vstack([R,[(w/2,h*.93)]]); return np.vstack([R,[(w*.25,h*.985),(0,h),(-w*.25,h*.985)],R[1:][::-1]*[-1,1]])
def _shieldbody(O,mat,back,rim,dome=.05,rimr=.010,t=.012):
    O=np.asarray(O,float); c=O.mean(0); w=np.abs(O[:,0]).max(); m=Mesh(); n=len(O); z=lambda P:dome*(1-(P[:,0]/w)**2)
    for s,mt,off in ((1,mat,0),(-1,back,-t)):
        V=np.vstack([c+(O-c)*k for k in (.0001,.35,.7,1)]); V3=np.stack([V[:,0],V[:,1],z(V)+off],1); F=[]
        for j in range(3):
            for i in range(n): a,b=j*n+i,j*n+(i+1)%n; F+=[[a,a+n,b+n],[a,b+n,b]]
        F=np.array(F); T=V3[F]; F=F if np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2].sum()*s>0 else F[:,::-1]; m.add(mt,V3,F,V/tile(mt))
    return m+loop(rim,np.stack([O[:,0],O[:,1],z(O)-t/2],1),rimr,5)
def _lie(m): return ground(m.rot(-90,0,0))          # shields lie face up
@prop('shield_wood',col='box',mass=4,sound='wood',float=True)
def shield_wood():
    """round plank shield lying face up"""
    a=np.linspace(0,2*pi,21)[:-1]; O=np.stack([np.sin(a)*.30,.30-np.cos(a)*.30],1); z=lambda x:.0565-.055*(x/.3)**2; m=_shieldbody(O,'wood_plank','wood_rough','iron_rust',.055,.013,.014)+lathe('iron_rust',[(.085,0),(.080,.010),(.060,.014),(.052,.040),(.028,.062),(0,.068)],12).rot(90,0,0).move(0,.30,.050)
    for i in range(8): b=i*pi/4+.2; x,y=math.sin(b),math.cos(b); m+=stud('iron_cast',.009,.007).rot(90,0,0).move(x*.070,.30+y*.070,.058)+stud('iron_cast',.010,.008).rot(90,0,0).move(x*.262,.30+y*.262,z(x*.262))
    for x in (-.10,0,.11): m+=quad('coal',(x,.05,z(x)),(x+.004,.05,z(x)),(x+.004,.55,z(x)),(x,.55,z(x)))
    return _lie(m+tube('leather_old',[(-.10,.30,0),(-.06,.30,-.035),(.02,.30,-.04),(.08,.30,.02)],[.010]*4,5))
@prop('shield_white_league',col='box',mass=5,sound='metal')
def shield_white_league():
    """heater with the stag, lying face up"""
    O=_heater(.52,.64); w=.26; z=lambda x:.060*(1-(x/w)**2); m=_shieldbody(O,'steel','leather_old','silver',.060,.012,.010)+patch('white_league_shield',1,1,lambda U,V:np.stack([(U-.5)*.575,.325+(V-.5)*.70,z((U-.5)*.575)+.0035],1),8,8)
    return _lie(m+tube('leather',[(-.12,.38,0),(-.06,.38,-.04),(.06,.38,-.04),(.12,.38,0)],.011,5))
def _hilt(guard='iron_rust',grip='leather_old',pom='iron_rust',gw=.19,gl=.13,style=0):
    if style==0: m=tube(guard,[(0,0,-gw/2),(.004,0,-gw*.25),(0,0,0),(.004,0,gw*.25),(0,0,gw/2)],[.010,.008,.012,.008,.010],6)
    else: m=tube(guard,spline([(.045,0,-gw/2),(.012,0,-gw*.34),(0,0,0),(.012,0,gw*.34),(.045,0,gw/2)],11),[.004,.008,.009,.010,.013,.016,.013,.010,.009,.008,.004],6)
    return m+tube(grip,[(-.008-gl*i/8,0,0) for i in range(9)],[.0115+.0015*(i%2) for i in range(9)],7)+lathe(pom,[(0,-.020),(.015,-.012),(.021,0),(.015,.012),(0,.020)],8).rot(0,0,90).move(-gl-.020,0,0)
@prop('sword_rusty',col='box',mass=1.5,sound='metal')
def sword_rusty(): return ground(blade('iron_rust',.76,.048,.009,.14,n=10).jitter(.0035,28,1)+_hilt()+box('coal',.52,.0095,.008,.001,center=True).move(.29,0,0)).move(-.3,0,0)
@prop('sword_silver',col='box',mass=1.3,sound='metal')
def sword_silver():
    m=blade('silver',.78,.044,.009,.16,base=.72,n=8)+box('steel',.50,.0098,.008,.001,center=True).move(.27,0,0)+_hilt('silver','cloth_blue','silver',.20,.14,1)+sphere('crystal_blue',.010,8,6).move(0,.004,0)
    for i in range(5): m+=torus('silver',.0135,.0018,8,4,'x').move(-.02-.026*i,0,0)
    return ground(m).move(-.3,0,0)
@prop('sword_azure',col='box',mass=1.1,sound='metal')
def sword_azure():
    """slender rippling serpent blade of pale blue, scaled hilt, serpent guard"""
    m=blade('crystal_blue',.86,.034,.010,.10,wave=.0135,waves=3.2,n=30,base=.8)
    for s in (-1,1): m+=tube('silver',spline([(-.02,0,0),(.002,.006,s*.03),(.020,0,s*.065),(.004,0,s*.098),(-.022,0,s*.090),(-.018,.004,s*.068)],14),np.array([.013,.012,.011,.010,.010,.009,.009,.008,.008,.008,.0085,.010,.010,.004]),6)+sphere('enamel_red',.0028,5,4).move(-.018,.006,s*.074)
    n=17; m+=tube('silver',[(-.015-.0095*i,.002*math.sin(i),.004*math.sin(i*.8)) for i in range(n)],[.0105+.0022*(i%2) for i in range(n)],8)+lathe('silver',[(0,-.016),(.014,-.010),(.017,.002),(.010,.014),(0,.024)],8).rot(0,0,90).move(-.188,0,0)+sphere('crystal_blue',.0095,8,6).move(-.205,-.0095,0)
    return ground(m).move(-.32,0,0)
@prop('dagger_serrated',col='box',mass=.4,sound='metal')
def dagger_serrated():
    P=[(0,-.013)]
    for i in range(9): x=.022*i+.012; P+=[(x,-.015),(x+.013,-.021),(x+.015,-.013)]
    P+=[(.235,-.004),(.262,.008),(.20,.014),(0,.016)]; return ground(prism('steel',P,.005).move(0,-.0025,0)+_hilt('brass','leather','brass',.085,.095,1)).move(-.06,0,0)
@prop('dagger_crystal',col='box',mass=.4,sound='glass')
def dagger_crystal():
    rg=[[(x,math.sin(a)*r*.62,math.cos(a)*r) for a in np.arange(6)*pi/3] for x,r in ((0,.011),(.03,.019),(.09,.017),(.15,.0135),(.19,.008),(.215,.0006))]
    return ground(loft('crystal_blue',rg)+loft('crystal_blue',[[(x,.006+math.sin(a)*r*.7,.013+math.cos(a)*r) for a in np.arange(5)*2*pi/5] for x,r in ((-.004,.008),(.03,.009),(.062,.001))])+_hilt('silver','cloth_purple_felt','silver',.080,.092,1)).move(-.05,0,0)
@prop('spear',col='box',mass=2,sound='wood',float=True)
def spear():
    m=_shaft(1.62,.0135,'wood_dark',6,9).move(-.95,0,0)+loft('iron_rust',[[(x,0,-w),(x,t,0),(x,0,w),(x,-t,0)] for x,w,t in ((.68,.014,.014),(.72,.020,.010),(.76,.036,.009),(.86,.022,.007),(.95,.001,.001))])+tube('iron_rust',[(.58,0,0),(.70,0,0)],[.019,.014],7)
    for i in range(4): m+=torus('leather_old',.0155,.004,7,4,'x').move(.50+.018*i,0,0)
    return ground(m)
@prop('bow',col='box',mass=.8,sound='wood',float=True)
def bow():
    P=spline([(-.70,0,-.05),(-.60,0,.045),(-.32,0,.165),(-.08,0,.185),(.08,0,.185),(.32,0,.165),(.60,0,.045),(.70,0,-.05)],21); m=tube('wood_fancy',P,np.interp(np.abs(P[:,0]),[0,.08,.1,.65,.72],[.016,.016,.0145,.0085,.005]),6)+tube('rope',[(-.675,0,-.020),(0,0,-.016),(.675,0,-.020)],.0018,3)
    for i in range(5): m+=torus('leather',.0165,.004,7,4,'x').move(-.05+.025*i,0,.185)
    return ground(m)
@prop('arrow',col='box',mass=.05,sound='wood',float=True)
def arrow():
    m=rod('wood_rough',(-.36,0,0),(.34,0,0),.0042,5)+loft('iron_rust',[[(x,0,-w),(x,.003,0),(x,0,w),(x,-.003,0)] for x,w in ((.33,.004),(.345,.012),(.395,.0006))])
    for k in range(3): m+=two(quad('eggshell' if k else 'cloth_red_felt',(-.345,.003,0),(-.235,.003,0),(-.255,.021,0),(-.355,.021,0))).rot(k*120,0,0)
    return ground(m)
@prop('crossbow_broken',col='box',mass=2.5,sound='wood')
def crossbow_broken():
    m=loft('wood_dark',[[(x,-h*.5,-w),(x,h*.5,-w),(x,h*.5,w),(x,-h*.5,w)] for x,h,w in ((-.36,.085,.018),(-.30,.075,.020),(-.18,.045,.018),(0,.050,.022),(.26,.045,.022),(.30,.030,.018))])+tube('steel',spline([(.25,.012,0),(.24,.012,.11),(.17,.012,.25),(.13,.014,.30)],8),[.014,.013,.012,.011,.010,.008,.007,.005],5,flat=.6)+tube('steel',spline([(.25,.012,0),(.235,.012,-.09),(.215,0,-.14)],6),[.014,.013,.012,.011,.009,.003],5,flat=.6)
    return ground((m+torus('iron_rust',.040,.007,10,5,'x').scale(1,1,.7).move(.33,0,0)+box('iron_rust',.05,.03,.05,.005).move(.02,.018,0)+tube('iron_rust',[(.02,-.02,0),(-.05,-.055,0),(-.13,-.05,0)],.005,4)+tube('rope',[(.13,.014,.30),(.10,-.02,.16),(.14,-.025,.03),(.22,-.027,-.10)],.0025,3)).rot(78,0,0))
def bed_roll(L=.55,r=.075,seed=0,mat='cloth_green'):
    """rolled blanket along x, base y=0, spiral ends, two straps"""
    a=np.linspace(0,2*pi*2.6,30); rr=r*(1-a/a.max()*.86); m=tube(mat,[(-L/2,r,0),(-L*.2,r,0),(L*.2,r,0),(L/2,r,0)],[r*.97,r,r,r*.97],14,False).jitter(.005,14,seed)
    for s in (-1,1):
        P=np.stack([a*0+s*(L/2+.001),r+np.sin(a)*rr,np.cos(a)*rr],1); P2=np.stack([P[:,0]-s*.006,r+(P[:,1]-r)*.86,P[:,2]*.86],1); m+=two(loft('cloth_linen',np.stack([P,P2],1),False))+two(lathe('cloth_tweed',[(0,0),(r*.95,0)],12)).rot(0,0,90).move(s*(L/2-.008),r,0)+torus('leather_old',r*1.015,.006,14,4,'x').move(s*L*.28,r,0)
    return m
@prop('backpack',col='box',mass=4,sound='cloth')
def backpack():
    def f(p): d=sd_box(p,(0,.20,0),(.155,.20,.085),.06); d=d+.010*noise3(p*10)+.006*np.cos(p[:,0]*42)*np.clip(p[:,1]*3-.6,0,1); return smin(d,sd_ellipsoid(p,(0,.12,.075),(.135,.10,.055)),.03)
    m=ground(sculpt('leather',f,(-.18,-.02,-.12),(.18,.43,.16),.017,360))+patch('leather_old',1,1,lambda U,V:np.stack([(U-.5)*(.30-.03*V),.425-.20*(1-V)**1.6+.012,-.06+.185*np.sin((1-V)*1.5)+.008],1),6,6)
    for s in (-1,1): m+=box('leather_old',.026,.16,.006,.002).move(s*.075,.13,.140)+box('brass',.036,.030,.008,.003).move(s*.075,.215,.139)+tube('leather_old',spline([(s*.08,.38,-.085),(s*.11,.30,-.16),(s*.11,.14,-.15),(s*.10,.05,-.085)],9),.013,5,flat=.4)
    return m+bed_roll(.40,.062).move(0,.425,-.01)+lathe('tin',[(0,0),(.034,0),(.036,.06),(.031,.06),(.030,.006),(0,.006)],9).rot(0,0,18).move(.195,.055,.03)
@prop('bedroll',col='box',mass=2.5,sound='cloth')
def bedroll(): return ground(bed_roll(.62,.095,2,'cloth_tweed'))
@prop('pouch',col='hull',mass=.4,sound='cloth')
def pouch():
    def f(p): a=np.arctan2(p[:,2],p[:,0]); d=smin(sd_ellipsoid(p,(0,.045,0),(.062,.048,.055)),sd_capsule(p,(0,.085,0),(.004,.105,0),.018,.017),.03); d=smin(d,sd_capsule(p,(.004,.112,0),(.006,.128,0),.016,.030),.008); return smax(d+.004*np.cos(a*9)*np.clip((p[:,1]-.055)*18,0,1)+.003*noise3(p*40),-p[:,1],.006)
    return ground(sculpt('leather',f,(-.07,-.01,-.07),(.07,.15,.07),.0068,230))+torus('rope',.0185,.0045,8,4,'y').move(.004,.106,0)+tube('rope',[(.02,.106,0),(.045,.09,.01),(.05,.06,.018)],.0035,4)
@prop('oar',col='box',mass=2.5,sound='wood',float=True)
def oar():
    return ground(uvshift(tube('wood_grey',[(-.95,0,0),(-.80,0,0),(-.76,0,0),(.35,0,0),(.55,0,0)],[.016,.017,.024,.022,.020],7)+loft('wood_grey',[[(x,-t,-w),(x,t,-w),(x,t,w),(x,-t,w)] for x,w,t in ((.48,.020,.016),(.58,.045,.012),(.72,.068,.009),(.92,.070,.007),(.965,.058,.005))])+tube('leather_old',[(-.20,0,0),(-.06,0,0)],.0265,8),2))
@prop('plank',col='box',mass=4,sound='wood',float=True)
def plank(): return uvshift(warp(box('wood_plank',1.3,.034,.17,.005,seg=3),.006,3),3).map(lambda v:v+np.stack([v[:,0]*0,.012*(v[:,0]/.65)**2,v[:,0]*0],1))+stud('iron_rust',.007,.006).move(.58,.044,.04)+stud('iron_rust',.007,.006).move(-.58,.044,-.04)
@prop('driftwood_small',col='box',mass=1.2,sound='wood',float=True)
def driftwood_small(): return ground(driftwood(4,.55))
@prop('stone_small',col='ball',mass=.8,sound='stone')
def stone_small(): return ground(rock('cave_wall',.055,3,60,.8,.4))
@prop('stone_flat',col='box',mass=1.2,sound='stone')
def stone_flat(): return ground(rock('river_bed',.09,6,64,.30,.25))
@prop('brick_loose',col='box',mass=2.2,sound='stone')
def brick_loose(): return ground(uvshift(warp(box('brick_old',.215,.066,.102,.007),.004,3,.016),4))
@prop('tankard',col='cyl',mass=.6,sound='metal',float=True)
def tankard():
    return _staves('wood_dark',.15,.060,.051,10,.007,(),2,lambda t:t)+lathe('wood_dark',[(0,.008),(.054,.008)],10)+_hoop('brass',.010,.0590,.014,.0025,12)+_hoop('brass',.124,.0525,.014,.0025,12)+tube('wood_dark',spline([(.048,.128,0),(.088,.125,0),(.092,.06,0),(.052,.030,0)],9),[.009,.009,.010,.010,.010,.010,.009,.009,.008],6)
@prop('umbrella_broken',col='box',mass=.6,sound='cloth',float=True)
def umbrella_broken():
    """half-folded, two ribs snapped, lying down"""
    m=rod('wood_dark',(-.42,0,0),(.40,0,0),.0065,6)+tube('wood_fancy',spline([(-.42,0,0),(-.47,0,0),(-.50,0,.03),(-.48,0,.065),(-.445,0,.062)],8),.010,6)+rod('brass',(.40,0,0),(.46,0,0),.005,5,.001); n=8; E=[]
    for i in range(n): a=i*2*pi/n; o=.13+.09*(i%3==0)+(.16 if i==2 else 0); E.append(np.array([-.10+.05*(i%2)+(.12 if i==2 else 0),math.sin(a)*o,math.cos(a)*o])); m+=tube('steel',[(.36,0,0),np.array([.13,math.sin(a)*o*.75,math.cos(a)*o*.75]),E[-1]],.0022,3)
    for i in range(n):
        if i==5: continue
        A=np.array([.37,0,0.]); B,C=E[i],E[(i+1)%n]; V=[]
        for u in np.linspace(0,1,5):
            for w in np.linspace(0,1,4): k=1-.34*u*math.sin(w*pi); V.append((A+(B+(C-B)*w-A)*u)*np.array([1,k,k]))
        V=np.array(V); F=[]
        for a in range(4):
            for b in range(3): q=a*4+b; F+=[[q,q+1,q+5],[q,q+5,q+4]]
        m+=two(Mesh().add('cloth_polka',V,F,V[:,[0,2]]/tile('cloth_polka')+i*.2))
    return ground(m)
@prop('lever_arm',col='box',mass=1.2,sound='metal')
def lever_arm():
    """axle at the origin (goes to lever_stand's (0,.22,.075)); handle points up; rotate about x"""
    return box('iron_cast',.026,.30,.020,.005)+cyl('iron_cast',.026,.044,10,bevel=.004).rot(0,0,90).move(.022,0,0)+lathe('wood_fancy',[(.012,.29),(.017,.30),(.020,.34),(.016,.375),(.021,.385)],8)+sphere('brass',.029,10,7).move(0,.375,0)+torus('brass',.0165,.004,8,4,'y').move(0,.292,0)
# ------------------------------------------------------------------ boat
@prop('lever_handle',col='box',mass=1.2,sound='metal')
def lever_handle(): return lever_arm()          # name the engine looks for
@prop('rowing_boat',col='hull',mass=70,sound='wood',float=True)
def rowing_boat():
    """HERO. battered clinker-built boat, bow at +x, 2.6 m"""
    L=2.6; n=17; T=np.linspace(0,1,n); x=(T-.5)*L
    hb=np.maximum(.56*np.clip(1-np.clip((T-.42)/.58,0,1)**2.5,0,1)*np.interp(T,[0,.12,.42],[.70,.86,1.0]),.018); sheer=.44+.19*np.clip((T-.45)/.55,0,1)**2+.06*np.clip((.25-T)/.25,0,1)**2; keel=.025+.17*np.clip((T-.80)/.20,0,1)**2.2+.03*np.clip((.1-T)/.1,0,1)
    def sec(i,q): a=q*pi/2; return hb[i]*math.sin(a)**.72,keel[i]+(sheer[i]-keel[i])*(1-max(math.cos(a),0)**.80)
    m=Mesh(); ns=6; e=np.linspace(0,1,ns+1)**.92
    for s in (-1,1):
        for k in range(ns):
            q0,q1=e[k]-(.035 if k else -.003),e[k+1]
            for i0,i1 in ([(0,8),(10,n-1)] if s>0 and k==3 else [(0,n-1)]):          # one sprung, missing strake piece
                rg=[]
                for i in range(i0,i1+1):
                    y0,h0=sec(i,q0);y1,h1=sec(i,q1); d=np.array([h1-h0,-(y1-y0)]); d/=np.linalg.norm(d)+1e-9; ny,nz=max(d[0],0),min(d[1],0); w=.0022*math.sin(i*1.9+k*2.3)
                    rg.append([(x[i],h0+nz*.021,s*(y0+ny*.021)),(x[i],h1+nz*.004+w,s*(y1+ny*.012)),(x[i],h1+w,s*(y1-ny*.004)),(x[i],h0,s*(y0-ny*.002))])
                m+=uvshift(loft('wood_grey' if (k+(s>0))%3 else 'wood_rough',rg),k*7+s+3)
    m+=loft('wood_dark',[[(x[i],keel[i]-.030,-.020),(x[i],keel[i]-.030,.020),(x[i],keel[i]+.03,.026),(x[i],keel[i]+.03,-.026)] for i in range(n)])
    m+=tube('wood_dark',spline([(x[-3],keel[-3]-.005,0),(x[-1]-.01,keel[-1]+.03,0),(x[-1]+.045,.40,0),(x[-1]+.055,sheer[-1]+.09,0)],10),[.024,.028,.032,.034,.034,.034,.034,.034,.036,.030],6)
    P=[(s*sec(0,q)[0],sec(0,q)[1]) for s,qs in ((-1,np.linspace(1,.02,7)),(1,np.linspace(.02,1,7))) for q in qs]; m+=loft('wood_rough',[[(x[0]+o,b,a) for a,b in P] for o in (-.014,.016)])
    for s in (-1,1): m+=tube('wood_dark',[(x[i],sheer[i]+.006,s*(hb[i]+.010)) for i in range(n)],.020,6)
    for i in (1,3,5,7,9,11,13): m+=tube('wood_dark',[(x[i],sec(i,abs(a))[1]+.012,math.copysign(max(sec(i,abs(a))[0]-.020,0),a)) for a in np.linspace(-1,1,13)],.0135,5)
    for k in (-1,0,1): m+=uvshift(warp(box('wood_grey',1.55 if k!=1 else 1.2,.016,.135,.004,seg=2),.004,k+2),k+3).rot(0,1.5*k,0).move(-.25+(.12 if k==1 else 0),.085,k*.145)
    for i,w in ((3,.21),(7,.23),(11,.20)): b=sec(i,.80); m+=uvshift(warp(box('wood_rough',w,.030,2*b[0]-.02,.007,seg=2),.004,i),i).move(x[i],b[1]-.015,0)
    for s in (-1,1):
        z=s*(hb[8]+.005); m+=box('wood_dark',.16,.035,.045,.008).move(x[8],sheer[8]+.018,z)
        for o in (-.035,.035): m+=rod('iron_rust',(x[8]+o,sheer[8]+.04,z),(x[8]+o,sheer[8]+.12,z),.008,5)
    X,S0=x[-1],sheer[-1]; m+=torus('iron_rust',.032,.007,10,5,'x').move(X+.09,S0-.03,0)+tube('rope',spline([(X+.09,S0-.06,0),(X-.02,S0+.05,.06),(X-.22,S0-.10,.10),(X-.45,.20,.05),(X-.55,.14,-.10),(X-.42,.14,-.16)],16),.011,5)
    m+=splint('wood_grey',.085,.36,.014,4,.16,4).rot(0,100,-6).move(.32,.115,.17)+moss_lump(.4,.16,.02,3,'algae').move(-.6,.10,-.1)
    return m
