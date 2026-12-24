"""Troglodytes (areas 16, 17 and the pink strangers). Book: reptilian humanoids, agile hands, long legs, short tail, spiky combs on head and arms, stinking oily skin that takes the colour of the wall behind it."""
from creatures.anim import *
from creatures.heads import *
def unit_(v): return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
def trog_head(c,L=1.,W=1.,jaw=1.,eyes='both',teeth=26,comb=11,combL=.11,dewlap=1.,seed=1,gape=.3):
    """long lizard skull on the head bone. returns sdf + dict of points; adds jaw/eye bones, teeth, comb"""
    hd=c.h('head'); k=c.H/1.85; at=lambda x,y,z:hd+A([x*W,y,z*L])*k; E=A([.062*W,.118,.070*L])*k
    c.bone('jaw','head',at(0,.028,-.012),at(0,-.022,.190),.05,skin=False); c.jawdef=(at(0,.034,-.012),at(0,.040,.150),.007*k,'head')
    for sd,m in (('l',1),('r',-1)): e=hd+E*[m,1,1]; c.bone('eye_'+sd,'head',e,e+[0,0,.03],.02,skin=False)
    def f(p):
        a=(p-hd)/k/[W,1,L]; q=sym(a); x=a[:,0]
        d=ell(a,(0,.092,-.020),(.076,.078,.094)); d=smin(d,chain(a,[(0,.092,.050),(0,.078,.130),(0,.068,.196)],[.064,.047,.030],.02),.03); d=smin(d,chain(q,[(.030,.150,.005),(.058,.146,.052),(.044,.112,.112),(.018,.086,.192)],[.018,.021,.015,.012],.012),.012)      # skull, snout, brow ridge
        d=smin(d,ell(q,(.066,.080,.012),(.026,.034,.042)),.025); d=smin(d,chain(q,[(.040,.058,.180),(.056,.056,.110),(.074,.056,.040)],[.011,.013,.016],.01),.010)                                          # cheek, upper lip
        j=chain(a,[(0,.030,.010),(0,.014,.100),(0,.012,.176)],[.050,.041,.026],.02)*1.; j=smin(j,chain(q,[(.066,.040,.000),(.056,.018,.080),(.030,.012,.168)],[.026*jaw,.019*jaw,.014],.015),.014); j=smin(j,chain(q,[(.030,.030,.180),(.054,.032,.106),(.074,.040,.036)],[.008,.009,.011],.008),.006)
        d=np.minimum(d,j); mo=smax(ell(a,(0,.040,.110),(.066,.0125+.010*gape,.110)),-(a[:,2]-.018),.01); d=smax(d,-mo,.004); d=smin(d,ell(a,(0,.036,-.01),(.060,.040,.055)),.02)
        d=smin(d,cap(a,(0,.040,-.030),(0,-.075,-.075),.058,.066),.04)                                                                                                                                   # neck root
        dl=chain(a,[(0,.004,.110),(0,-.040,.060),(0,-.100,.010)],[.010,.030*dewlap,.034*dewlap],.02); dl=smax(dl,np.abs(x)-.013-.010*noise3(a*30),.01); d=smin(d,dl,.018)                                    # throat fold
        for i in range(4): u=.030+.026*i; d=smax(d,-cap(q,(.050-.002*i,-.014-u*.8,.030-u*.6),(.012,-.030-u*.9,.055-u*.6),.0035),.006)                                                                     # wrinkles
        d=smax(d,-sd_sphere(q,(.017,.090,.216),.0075),.005); er=.0265
        for m,on in ((1,eyes in('both','l')),(-1,eyes in('both','r'))):
            e=A([m*.062,.118,.070])
            if on: d=smax(d,-sd_sphere(a,e,er+.001),.004); r=np.linalg.norm(a-e,axis=1); d=smin(d,smax(np.abs(r-er-.0045)-.0040,-np.abs(a[:,1]-e[1]-.004)+.0125+.25*np.abs(a[:,2]-e[2]-.0),.004),.004)
            else: d=smax(d,-ell(a,e+[m*.010,0,.004],(.020,.011,.022)),.012); d=smin(d,chain(a,[e+[m*.012,.040,.02],e+[m*.004,.0,.012],e+[-m*.004,-.050,.030]],[.004,.0045,.003],.004),.006)
        d=smin(d,smax(ell(q,(.082,.076,-.030),(.010,.030,.034)),-ell(q,(.094,.076,-.022),(.012,.020,.022)),.004),.008)                                                                                     # ear frill root
        return d*k*min(W,1.,L)
    head=lambda p:local(p,at(0,.03,.05),.30*k*max(1,L),f); g=np.random.default_rng(seed); T=Mesh(); T2=Mesh()
    for i in range(teeth):
        u=(i+.5)/teeth*2-1; y=abs(u); z=np.interp(y,[0,.25,.6,1],[.196,.186,.120,.044]); x=np.sign(u)*np.interp(y,[0,.25,.6,1],[.004,.028,.048,.062]); l=(.010+.014*g.random()**2)*(1.5 if .16<y<.3 else 1)
        if g.random()<.12: continue
        T+=tube('x',[at(x,.052,z),at(x*1.03,.044,z+.002),at(x*1.02,.052-l*1.25,z-.001)],[.0042*k,.0036*k,.0005],5)
        if i%4!=1: T2+=tube('x',[at(x*.95,.020,z-.008),at(x*.97,.030,z-.006),at(x*.96,.028+l*1.1,z-.007)],[.0042*k,.0034*k,.0005],5)
    tp=lambda p,n,k_:(mix('#cdb87c','#4a3416',np.clip(.35+.7*nz(p,90,seed),0,1)),.6); c.mesh('teeth_up',T,tp,rigid='head',dens=.7); c.mesh('teeth_low',T2,tp,rigid='jaw',dens=.7)
    c.mesh('tongue',tube('x',[at(0,.028,.040),at(.004,.036,.100),at(-.004,.034,.150),at(.006,.026,.176)],[.020*k,.021*k,.016*k,.005*k],8),lambda p,n,k_:(mix('#6a3040','#2a1018',.5+nz(p,50)),.85),rigid='jaw',dens=.8)
    return head,at,E
def comb(c,name,a_pts,dirs,lens,bones,r=.011,web=True,cols=('#8a5a48','#2a2028'),spring=None,seed=2,lean=(0,0,0)):
    """spiky comb: spikes joined by a torn membrane"""
    a_pts=A(a_pts); dirs=A([unit(d) for d in dirs]); lens=np.broadcast_to(lens,(len(a_pts),)); M=spikes(a_pts,dirs,lens,r,bend=lean,jit=.06,seed=seed); g=np.random.default_rng(seed)
    if web:
        for i in range(len(a_pts)-1):
            t=lambda j,u:a_pts[j]+dirs[j]*lens[j]*u+A(lean)*lens[j]*u*u; s_=unit(np.cross(a_pts[i+1]-a_pts[i],dirs[i])); mid=(t(i,.0)+t(i+1,.0))/2+(dirs[i]+dirs[i+1])/2*min(lens[i],lens[i+1])*(.12+.42*g.random())
            for m in (1,-1): q=[t(i,-.05),t(i+1,-.05),t(i+1,.74),mid,t(i,.74)]; F=[[0,1,3],[1,2,3],[0,3,4]]; M.add('x',A(q)+s_*.0011*m,F if m>0 else [f[::-1] for f in F],np.zeros((5,2)))
    base=a_pts; c.mesh(name,M,lambda p,n,k:(mix(cols[0],cols[1],np.clip(np.min(np.linalg.norm(p[:,None]-base[None],axis=2),1)/max(lens)*1.1+.35*nz(p,60),0,1))*(.75+.5*lum(photo(p,n,'horn',.12)))[:,None],.45),bones=bones,p=4,dens=1.1); return M
def hide_paint(c,back='#4a4152',belly='#8a8474',dark='#1d1a22',stone=None,seed=0,sc=.020,wet=.35,extra=None):
    """oily reptile hide: photo scales on back and limbs, creased pale belly, slime, half-finished stone camouflage where stone(p) says so"""
    oh=c.h('hips')
    def f(p,n,k):
        ph=getattr(k,'skin',None); base=lum(ph) if ph is not None else np.full(len(p),.55); base=np.clip(base/(base.mean()+1e-6),.6,1.35)
        s1=lum(photo(p,n,'stone_scales',sc*9)); s2=lum(photo(p,n,'fish_scale',sc*5.5)); s=np.clip(.55*s1/(s1.mean()+1e-6)+.45*s2/(s2.mean()+1e-6),.35,1.7); le=lum(photo(p,n,'leather',.20)); le=np.clip(le/(le.mean()+1e-6),.55,1.5)
        fr=step(.05,.75,n[:,2]-.35*np.abs(n[:,0]))*step(.25*c.H,.42*c.H,p[:,1]); m=np.clip(.5+.9*nz(p,4.5,seed)+.5*nz(p,16,seed+1),0,1); a=mix(back,dark,m*.8)*s[:,None]; b=mix(belly,back,.25+.6*np.clip(nz(p,9,seed+2)+.2,0,1))*le[:,None]
        r=mix(a,b,fr*.9)*base[:,None]; r=mix(r,mix('#8a5a5e','#5a3038',.5+nz(p,40,seed)),np.clip(-k.cav*1.2,0,.5)); g=np.full(len(p),wet)
        if stone is not None: w=np.clip(stone(p,n),0,1)*step(-.15,.25,nz(p,7,seed+5)+.3); st=photo(p,n,'stone_wall',1.1); r=mix(r,st*.9,w*.85)
        dr=step(.30,.70,noise3(p*[55,3.0,55]+seed)); r=r*(1-.30*dr)[:,None]; r=mix(r,'#3c4420',step(.25,.7,nz(p,10,seed+8)-.4*k.cav)*.45); g=np.clip(g+.45*dr+.15*nz(p,30,seed),.1,.95)
        if extra: r,g=extra(p,n,k,r,g)
        return r,g
    return f
def old_gregg():
    """book: the bully, the largest, one eye. Ours: fishing hook on a chain, camouflage stuck half way on one shoulder, a girdle of fish on a line"""
    c=Creature('old_gregg','Old Gregg','trogs','a16',12,note='The bully. Largest of the three, one eye. Fishes with a hook and chain.',weapon='hook and chain',mass=120,tex=2048)
    c.H=2.02; hw_=w=lizard(L=1.13,W=1.26,jaw=1.45,size=1.10,brow=1.15,snout=1.10,dewlap=1.5)
    LR=lambda n,v:{n.replace('#',q):v for q in 'lr'}
    human(c,H=2.02,gender=1,age=.62,muscle=.95,weight=.86,hunch=32,neckf=28,armdown=50,elbow=24,stance=8,toeout=18,curl_l=.35,curl_r=1.,skin='old_lightskinned_male_diffuse',warp=w,prop={'thigh':(1.06,1.02),'shin':(1.18,1.04),'uparm':(1.12,1.12),'forearm':(1.18,1.20),'hand':1.26,'finger':(1.34,1.05),'foot':1.40,'torso':(.98,1.12),'neck':(1.10,1.38)},
        face={'stomach/stomach-pregnant-incr':.75,'torso/torso-scale-horiz-incr':1.1,'torso/torso-muscle-pectoral-incr':.5,'neck/neck-scale-horiz-incr':1.,'torso/torso-muscle-dorsi-incr':1.,**LR('armslegs/#-upperarm-muscle-incr',1.),**LR('armslegs/#-upperarm-shoulder-muscle-incr',1.),**LR('eyes/#-eye-height1-incr',1.),**LR('eyes/#-eye-height2-incr',1.),**LR('eyes/#-eye-height3-incr',1.)},
        disp=lambda p,n:.016*np.exp(-(p[:,0]/.022)**2)*step(-.2,-.75,n[:,2])*(1-.55*np.cos(p[:,1]*2*np.pi/.052))*step(.75,.95,p[:,1]))
    at=lambda x,y,z:w.at(x,y,z); k=w.k*w.S; hd=w.hd; E=w.eye(1)-hd
    P,Bm=reptile_skin(c,'#5d5248','#a08c68','#1d1a1c','#7d5236',lip='#8a4644',size=.0105,seed=3,wet=.42,stone=lambda p,n:step(.04,.16,-p[:,0]-.02)*step(1.14,1.30,p[:,1])*step(1.95,1.72,p[:,1])*.95,
        extra=lambda p,n,q,r,g:(mix(mix(r,'#6a2c30',step(.055,.015,np.linalg.norm(p-hw_.eye(-1),axis=1))*.85),'#1a1416',step(1.55,1.10,np.linalg.norm(p-hw_.eye(1),axis=1)/(hw_.er*hw_.k))*.8),g))
    c.parts[0].update(paint=P,bump=Bm,photok=.25,shade=1.)
    fangs(c,w,30,(.010,.016),seed=5); c.mesh('tongue',tube('x',[at(0,.028,.040),at(.004,.036,.100),at(-.004,.034,.150),at(.006,.030,.176)],[.020*k,.021*k,.016*k,.005*k],8),lambda p,n,k_:(mix('#7a3a48','#2a1018',.5+nz(p,50)),.7),rigid='jaw',dens=.8)
    c.eye('l',w.er*w.k*.965,iris='#d0a018',white='#a8964c',pupil='slit',psize=.42,isize=.95,glow=.25,look=(.72,.05,.7),pos=w.eye(1),veins=.8)
    # combs: skull to nape, and along both forearms
    dr=[unit(v) for v in [(0,1,.35),(0,1,.12),(0,1,-.1),(0,1,-.4),(0,.8,-.7),(0,.6,-.9),(0,.5,-1),(0,.5,-1),(0,.5,-1),(0,.5,-1)]]; q0=[(0,.150,.055),(0,.150,.022),(0,.150,-.015),(0,.14,-.050),(0,.12,-.075),(0,.09,-.09),(0,.05,-.10),(0,.01,-.11),(0,-.03,-.12),(0,-.07,-.13)]
    pt=[c.pts['surf'](at(*q)+d*.06*k)*[0,1,1]-d*.010 for q,d in zip(q0,dr)]; comb(c,'comb',pt,dr,A([.06,.10,.14,.155,.15,.135,.115,.09,.07,.045])*k,['head','neck','chest'],r=.0125,cols=('#8a4a44','#2a1c24'),lean=(0,0,-.35),seed=4)
    for s,m in (('l',1),('r',-1)):
        a,b=c.h('forearm_'+s),c.h('hand_'+s); d=unit(b-a); o=unit(np.cross(d,[0,0,1])*m*1.+A([m*.5,-.1,-1.0])); o=unit(o-d*(o@d)); u=np.linspace(.02,.86,7); sf=A([c.pts['surf'](a+(b-a)*t+o*.05) for t in u]); comb(c,'armcomb_'+s,sf-o*.004,[o-d*.45]*7,A([.05,.075,.085,.08,.065,.05,.035])*k,['forearm_'+s],r=.008,cols=('#7a4a4e','#241a26'),seed=6+m)
    # short tail
    b0=c.h('hips')+A([0,.01,-.115]); T=[b0,b0+[0,-.11,-.10],b0+[0,-.235,-.15],b0+[0,-.36,-.155]]
    for i in range(3): c.bone(f'tail{i+1}','hips' if i==0 else f'tail{i}',T[i],T[i+1],[.075,.055,.032][i],spring=(.62,.35,.25))
    c.part('tail',lambda p:chain(p,[b0+[0,.03,.05]]+T,[.085,.074,.054,.034,.009],.03),b0+[-.14,-.42,-.30],b0+[.14,.16,.16],.008,900,P,bones=['hips','tail1','tail2','tail3'],bump=lambda p:b_scales(p,.014))
    # claws on hands and feet
    claws(c,.036,.0062)
    hy=c.h('hips')[1]; fl=lambda p:np.abs(unit_(p[:,[0,2]]-c.h('hips')[[0,2]])[:,1])
    dress(c,'loin',lambda p,n,w:np.minimum(np.minimum(hy+.050+.02*np.sin(p[:,0]*22)-p[:,1],p[:,1]-(hy-.10-.30*step(.45,.8,fl(p))+.07*noise3(p*[26,3,26]))),(w(['hips','thigh_l','thigh_r','spine'])-.5)*.1),off=.016,push=lambda p,n:.012*np.clip(hy-p[:,1],0,1)*4,paint=lambda p,n,k_:(mix(tint(photo(p,n,'leather_old',.34),'#5a4430',.55),photo(p,n,'fish_scale',.16)*A([.60,.58,.5]),step(-.05,.15,nz(p,6,3)))*(1-.45*step(hy-.18,hy-.42,p[:,1]))[:,None],.30))
    met=lambda p,n,k_:(c_metal(p,n,'#5c5a54','#6e3a18',.62,2),.45); o,ax,f=c.grip('r'); ax=ax if ax[2]>0 else -ax; q=lambda a,b_:o+ax*a+f*b_
    c.mesh('hook_wood',tube('x',[q(-.15,0),q(-.05,0),q(.11,0)],[.0165,.019,.0175],10),lambda p,n,k_:(c_wood(p,n,'#7a5c3c','#2c1c10',ax),.25),rigid='hand_r')
    c.mesh('hook',tube('x',[q(*v) for v in spline([(.09,0),(.19,.0),(.30,.03),(.385,.115),(.375,.225),(.285,.262),(.215,.205)],22)],np.interp(np.linspace(0,1,22),[0,.8,1],[.0125,.0095,.0012]),8),met,rigid='hand_r')
    c.mesh('binding',tube('x',[q(.085,0),q(.125,0)],[.0205,.0195],10),lambda p,n,k_:(c_leather(p,n,'#3a2a1c','#120c08'),.3),rigid='hand_r')
    M=Mesh(); a,b_=c.h('forearm_r'),c.h('hand_r'); d=unit(b_-a); x=unit(np.cross(d,[0,1,0])); y=np.cross(d,x); L=np.linalg.norm(b_-a); NN=30; pts=[]
    for i in range(NN+1): u=i/NN; ang=u*2*np.pi*3.2; dirv=x*math.cos(ang)+y*math.sin(ang); c0=a+d*L*(.36+.58*u); sp=c.pts['surf'](c0+dirv*.06); pts.append(c0+dirv*(abs((sp-c0)@dirv)+.010))
    pts=A(pts)
    for i in range(NN): m_=(pts[i]+pts[i+1])/2; dv=unit(pts[i+1]-pts[i]); o2=unit(m_-(a+d*((m_-a)@d))); s=np.cross(dv,o2) if i%2 else o2; h=np.linalg.norm(pts[i+1]-pts[i])*.74; w=.0125; M+=tube('x',[m_-dv*h,m_-dv*h*.4+s*w,m_+dv*h*.4+s*w,m_+dv*h,m_+dv*h*.4-s*w,m_-dv*h*.4-s*w,m_-dv*h],.0048,5,cap=False)
    c.mesh('chain',M,met,rigid='forearm_r',dens=.7)
    c.std_cuts(waist=True,hands=True); c.cut('tail','tail1',.5)
    st=dict(pose={'hips@':(0,-.09,-.02),'head':(4,0,0),'jaw':(6,0,0),'tail1':(-14,0,0)},arm=(8,17,24),breath=2.,sway=4,twitch=.2,stride=.80,step=1.2,waddle=7,bob=.04,swing=20,lean=8,runlean=14,runstep=.68); biped_clips(c,**st)
    def atk(P,t,u): stand(P,st); seq(P,t,[(0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.45,{'hips@':(-.03,-.06,-.06),'spine':(-12,-34,6),'head':(0,24,0),'uparm_r':(-150,0,-28),'forearm_r':(-52,0,0),'jaw':(26,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,-.10)}),(.62,{'hips@':(.03,-.12,.16),'spine':(30,30,-4),'head':(-16,-20,0),'uparm_r':(-34,0,22),'forearm_r':(-8,0,0),'jaw':(34,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,14)},'snap'),(.85,{'hips@':(.03,-.12,.14),'spine':(32,34,-4),'head':(-16,-20,0),'uparm_r':(-22,0,26),'forearm_r':(-6,0,0),'jaw':(10,0,0),'leg_l>':(0,0,.30),'leg_r>':(0,0,-.10,14)}),(1.25,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)})])
    clip(c,'atk1',1.25,atk,events={'hit':.58})
    def claw(P,t,u): stand(P,st); seq(P,t,[(0,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.35,{'spine':(-6,38,0),'uparm_l':(-60,0,70),'forearm_l':(-60,0,0),'head':(0,-26,0),'jaw':(20,0,0),'leg_l>':(0,0,-.08),'leg_r>':(0,0,0)}),(.5,{'hips@':(0,-.06,.10),'spine':(18,-36,0),'uparm_l':(-74,0,-34),'forearm_l':(-16,0,0),'jaw':(34,0,0),'head':(-10,22,0),'leg_l>':(0,0,.24),'leg_r>':(0,0,0)},'snap'),(.95,{'leg_l>':(0,0,0),'leg_r>':(0,0,0)})])
    clip(c,'atk2',.95,claw,events={'hit':.47})
    def drag(P,t,u): stand(P,st); k=ease(t/.5)*(1-ease((t-1.5)/.5)); s=wave(t*3.2); P.move('hips',0,-.10*k,-.05*k); P.rot('spine',-14*k,14*s*k,0); P.rot('head',-26*k,8*s*k,10*s*k); P.rot('jaw',(24+8*wave(t*7))*k); P.rot('uparm_l',-60*k,0,64*k+6*s); P.rot('uparm_r',-60*k,0,-64*k+6*s); P.rot('forearm_l',-60*k); P.rot('forearm_r',-60*k); P.foot('leg_l',.04*k); P.foot('leg_r',-.04*k)
    clip(c,'sig_bellow',2.,drag,events={'voice':.35}); return c
# ------------------------------------------------------------- shared by the other reptiles (old_war_lizards.py uses these too)
from scipy.interpolate import PchipInterpolator as _pc
class Skull: pass
def skull(c,up,lo,line,eye,er=.026,k=None,gap=.010,ex=2.3,taper=.22,lips=.0055,lid=(.010,0.,0.),brow=(.012,.016,.0),nose=None,nr=.007,teeth=(26,.012,.45,1.),tcol=('#cdb87c','#4a3416'),tongue=((0,.7),.019),neck=(.055,.062),neckt=.35,extra=None,seed=1,join=.045,jawopen=.0,eyes='lr',ear=.012,extrabound=.32):
    """any reptile skull, lofted. In head units (metres at 1.85 m), z forward, y up from the head joint.
    up=[(z,top y,half width)..] back to snout tip; lo=[(z,bottom y,half width)..]; line=[(z,y)..] the mouth line from its corner to the tip. eye=(x,y,z) of the left eye, lid=(half opening, shift up, slope), brow=(radius front, radius back, drop of the front end).
    teeth=(number, length, randomness, lower length factor). extra(a,q,d)->d adds own sculpting (a head units, q mirrored). Returns S with sdf, at(x,y,z), k, W(z), Y(z), inside(p) mask of the mouth, m(p) head units."""
    S=Skull(); hd=c.h('head'); k=S.k=k or c.H/1.85; at=S.at=lambda x,y,z:hd+A([x,y,z])*k; up,lo,line=A(up,float),A(lo,float),A(line,float); T_,W_=_pc(up[:,0],up[:,1]),_pc(up[:,0],up[:,2]); B_,V_=_pc(lo[:,0],lo[:,1]),_pc(lo[:,0],lo[:,2]); M_=_pc(line[:,0],line[:,1]); zc,z1=line[0,0],line[-1,0]; u0,u1,l0,l1=up[0,0],up[-1,0],lo[0,0],lo[-1,0]
    Y=S.Y=lambda z:M_(np.clip(z,zc,z1))+np.minimum(0,np.asarray(z)-zc)*.0; W=S.W=lambda z:W_(np.clip(z,u0,u1)); S.zc,S.z1=zc,min(u1,z1); S.E=A(eye,float); S.er=er*k
    c.bone('jaw','head',at(0,line[0,1],zc-.03),at(0,line[-1,1]-.03,l1),.05,skin=False); c.jawdef=(at(0,line[0,1]-gap*.5,zc-.02),at(0,line[-1,1]-gap*.55,z1),.006*k,'head')
    for sd,m in (('l',1),('r',-1)): e=hd+A(eye)*[m,1,1]*k; c.bone('eye_'+sd,'head',e,e+[0,0,.03],.02,skin=False)
    na=(c.at('neck',neckt)-hd)/k; lz=np.linspace(zc-.004,S.z1-.012,6)
    def se(x,y,yt,yb,w,tp): yc,h=(yt+yb)/2,np.maximum(.004,(yt-yb)/2); v=(y-yc)/h; w=w*(1-tp*np.clip(v,-1,1)); return ((np.abs(x/w)**ex+np.abs(v)**ex)**(1/ex)-1)*np.minimum(w,h)*.8
    def f(p):
        a=(p-hd)/k; q=sym(a); x,y,z=a.T; ml=Y(z); bk=step(zc+.006,zc-.028,z); g_=gap*(1+jawopen*np.clip((z-zc)/(z1-zc),0,1)); zu=np.clip(z,u0,u1); zl=np.clip(z,l0,l1)
        d=se(x,y,T_(zu),ml-bk*.030,W_(zu),taper); d=smax(d,z-u1,.016); d=smax(d,u0-z,.03)
        j=se(x,y,ml-g_+bk*.030,B_(zl),V_(zl),-taper); j=smax(j,z-l1,.014); j=smax(j,l0-z,.03)
        if lips: d=smin(d,chain(q,[(max(.004,float(W(v))*(1-taper*-.75)*.93),float(Y(v))+.0050,v) for v in lz],[lips]*6,.004),.006); j=smin(j,chain(q,[(max(.004,float(V_(min(v,l1)))*(1+taper*.75)*.93),float(Y(v))-gap*(1+jawopen*(v-zc)/(z1-zc))-.0045,min(v,l1-.006)) for v in lz],[lips*.95]*6,.004),.006)
        cav=np.maximum(np.maximum(np.abs(x)-.72*W_(zu),np.abs(y-ml+g_*.5)-g_*.5-.008),np.maximum(zc+.004-z,z-S.z1+.016)); d=smax(d,-cav,.004); j=smax(j,-cav,.004); d=np.where(z<zc+.012,smin(d,j,.001+join*bk),np.minimum(d,j))
        d=smin(d,cap(a,(0,(T_(-.0)+B_(0.))/2,-.02),na,*neck),.045)
        if extra: d=extra(a,q,d)
        if nose is not None: d=smin(d,smax(sd_sphere(q,nose,nr*1.75),-(q[:,2]-nose[2]+nr*2),.004),.006); d=smax(d,-cap(q,A(nose)+[nr*.5,0,nr*.9],A(nose)+[nr*1.6,0,nr*2.2],nr*.72,nr*.9),.003)
        if ear: e_=(float(W(-.01))*.98,(float(T_(-.03))+float(B_(-.03)))/2,-.035); d=smax(d,-ell(q,e_,(ear*.8,ear*1.25,ear)),.006)
        for m,sd in ((1,'l'),(-1,'r')):
            e=A(eye)*[m,1,1]; o_=er
            if sd in eyes:
                d=smin(d,chain(a,[e+[-m*.006,er*1.05-brow[2],er*.95],e+[m*.004,er*1.18,0],e+[-m*.006,er*.95,-er*1.15]],[brow[0],(brow[0]+brow[1])/2,brow[1]],.01),.012); d=smin(d,sd_sphere(a,e,er+.0035),.010); d=smax(d,-sd_sphere(a,e,er+.0034),.002); r=np.linalg.norm(a-e,axis=1); op=np.abs(y-e[1]-lid[1]-lid[2]*(z-e[2]))-lid[0]; d=smin(d,smax(np.abs(r-er-.0050)-.0030,-op,.002),.002)
            else: d=smax(d,-ell(a,e+[m*.012,0,.004],(.018,.012,.022)),.012)
        return d*k
    S.sdf=lambda p:local(p,at(0,.03,.05),extrabound*k,f)
    def ins(p): a=(p-hd)/k; z=a[:,2]; g_=gap*(1+jawopen*np.clip((z-zc)/(z1-zc),0,1)); return step(.80,.70,np.abs(a[:,0])/W(z))*step(.013,.008,np.abs(a[:,1]-Y(z)+g_*.5)-g_*.5)*step(zc-.004,zc+.006,z)*step(S.z1-.010,S.z1-.018,z)
    S.inside=ins; S.m=lambda p:(p-hd)/k; S.lipd=lambda p:np.abs((p[:,1]-hd[1])/k-Y((p[:,2]-hd[2])/k)+gap*.5)
    n,tl,rnd,lf=teeth; g=np.random.default_rng(seed); po=np.vstack([np.stack([W(q_)*(1+taper*.6)*.84,q_],1) for q_ in [np.linspace(zc+.012,S.z1-.014,30)]]+[np.stack([np.linspace(float(W(S.z1-.014))*.84,0,8)[1:],np.linspace(S.z1-.012,S.z1-.008,8)[1:]],1)]); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(po,axis=0),axis=1))]; T1,T2=Mesh(),Mesh()
    for i in range(n):
        for lowr in (0,1):
            if g.random()<.10: continue
            u=(i+.5+.5*lowr)/n*2-1; s_=1-abs(u); x=np.interp(s_*L_[-1],L_,po[:,0])*np.sign(u)*(1-.07*lowr); z=np.interp(s_*L_[-1],L_,po[:,1])-.004*lowr; l=tl*(1-rnd+2*rnd*g.random()**2)*(lf if lowr else 1)*(.55+.45*min(1,s_*3)); y=float(Y(z)); l_=(z-zc)/(z1-zc)
            if lowr: y=y-gap*(1+jawopen*l_)-.004; T2+=tube('x',[at(x*.97,y-.004,z),at(x*1.02,y+l*.45,z+.001),at(x*1.0,y+l,z-l*.15)],[.0040*k,.0032*k,.0004],5)
            else: T1+=tube('x',[at(x,y+.007,z),at(x*1.04,y-l*.45,z+.002),at(x*1.02,y-l,z-l*.15)],[.0042*k,.0034*k,.0004],5)
    tp=lambda p,n,k_:(mix(tcol[0],tcol[1],np.clip(.30+.7*nz(p,90,seed),0,1)),.6); c.mesh('teeth_up',T1,tp,rigid='head',dens=.7); c.mesh('teeth_low',T2,tp,rigid='jaw',dens=.7)
    if tongue:
        pts=[(0,float(Y(zc))-gap*.5-.004,zc+.004)]+[(x_ if len(t_)>2 else 0,float(Y(zc+(S.z1-zc)*min(1,t_[-1])))-gap*(.55+.5*jawopen*min(1,t_[-1]))+(t_[1] if len(t_)>2 else 0),zc+(S.z1-zc)*t_[-1]) for t_ in tongue[0] if not np.isscalar(t_) for x_ in [t_[0]]] if not np.isscalar(tongue[0][0]) else [(0,float(Y(zc))-gap*.5-.006,zc+.004),(0,float(Y(zc+(S.z1-zc)*.45))-gap*.6,zc+(S.z1-zc)*.45),(0,float(Y(zc+(S.z1-zc)*tongue[0][1]))-gap*.7,zc+(S.z1-zc)*tongue[0][1])]
        r=tongue[1]; pts=spline(pts,10); c.mesh('tongue',tube('x',[at(*v) for v in pts],[r*k*min(1.,float(W(v[2]))*1.5/r/1.6)*w for v,w in zip(pts,np.interp(np.linspace(0,1,len(pts)),[0,.5,.85,1],[.9,1,.75,.2]))],8),lambda p,n,k_:(mix('#8a3a48','#3a1420',.45+nz(p,50,seed)),.9),rigid='jaw',dens=.8)
    return S
def vein(p,f,w=.06,seed=0): return step(w,0.,np.abs(fbm(p*f+.5*np.stack([noise3(p*f*.7+o+seed) for o in (3,17,41)],1)+seed*5.3,3)))
def headpart(c,S,P,lo,hi,tris=9000,res=.0045,bump=.0085,amt=1.,focus=.15):
    f=lambda p,n,k:(lambda o,i:((mix(o[0],mix('#7a2c34','#2a0c12',.5+nz(p,40)),i),np.maximum(o[1],i*.8))+tuple(o[2:])))(P(p,n,k),S.inside(p)); c.part('head',S.sdf,S.at(*lo),S.at(*hi),res,tris,f,bones=['head','neck','chest'],focus=[(S.at(*(S.E*[0,1,1])),focus*S.k,5)],dens=1.6,bump=(lambda p:b_scales(p,bump)*amt) if bump else None)
def armcomb(c,lens,cols,r=.007,s='lr',u=(.04,.86),seed=6,bone='forearm_',to='hand_',web=True,back=.45):
    for sd,m in (('l',1),('r',-1)):
        if sd not in s: continue
        a,b=c.h(bone+sd),c.h(to+sd); d=unit(b-a); o=A([m*.5,-.1,-1.]); o=unit(o-d*(o@d)); sf=A([c.pts['surf'](a+(b-a)*t+o*.05) for t in np.linspace(*u,len(lens))]); comb(c,'armcomb_'+bone[:2]+sd,sf-o*.004,[o-d*back]*len(lens),A(lens),[bone+sd],r=r,cols=cols,seed=seed+m,web=web)
def headcomb(c,S,zs,lens,cols,r=.010,lean=(0,0,-.35),seed=4,web=True,sink=.006,nape=(),name='comb'):
    """crest along the middle of the skull (zs = z in head units) and on down the neck (nape = parameters 0..1 on the neck bone)"""
    pts,dr=[],[]
    for z in zs: ys=np.linspace(.30,.0,121); a=np.stack([0*ys,ys,0*ys+z],1); d=S.sdf(a*S.k+c.h('head')); i=np.argmax(d<0); pts.append(S.at(0,ys[i]-sink,z)); dr.append((0,1,-2.2*(.04-z)*4 if z<.04 else .15))
    na,nb=c.h('neck'),c.t('neck'); up=unit(nb-na); bk=unit(A([0,0,-1])-up*up[2]*-1)
    for t in nape: o=na+(nb-na)*t; pts.append(c.pts['surf'](o+bk*.12)*[0,1,1]+[0,0,.004]); dr.append(bk*1.+[0,.3,0])
    return comb(c,name,pts,dr,A(lens)*S.k,['head','neck','chest'],r=r,cols=cols,lean=lean,seed=seed,web=web)
def tail(c,P,L=.36,r=.085,n=3,curl=0.,out=.15,spring=(.62,.35,.25),side=0.,res=.008,tris=900,sc=.014,ridge=None,base=(0,.01,-.115),drop=None,oval=1.):
    b=c.h('hips')+A(base)*c.H/1.85; T=[b]; an=math.radians(drop if drop is not None else 42)
    for i in range(n*2): an+=math.radians(-curl/(n*2)); an2=an; T.append(T[-1]+A([math.sin(side*(i+1))*.3,-math.sin(an2),-math.cos(an2)])*L/(n*2)); an+= math.radians(30/(n*2)) if curl==0 else 0
    c.tailpts=T; R=[r*(1-(i/(n*2)))**.8+.006 for i in range(n*2+1)]
    for i in range(n): c.bone(f'tail{i+1}','hips' if i==0 else f'tail{i}',T[2*i],T[2*i+2],max(.02,R[2*i]*.8),spring=spring)
    A_=A(T); c.part('tail',lambda p:chain(p*[1/oval,1,1],[A(q)*[1/oval,1,1] for q in [b+[0,.03,.05]]+T],[r]+R,.03)*min(1,oval),A_.min(0)-r-.03,A_.max(0)+r+.06,res,tris,P,bones=['hips']+[f'tail{i+1}' for i in range(n)],bump=lambda p:b_scales(p,sc))
    if ridge:
        m,l,cols=ridge; u=np.linspace(.3,n*2-.35,m); pt=A([[np.interp(v,range(n*2+1),A_[:,j]) for j in range(3)] for v in u]); rr=np.interp(u,range(n*2+1),R); d=np.gradient(pt,axis=0); up=A([unit(np.cross(q,[1,0,0])) for q in d]); up=np.where(up[:,1:2]+up[:,2:3]*-1<0,-up,up); comb(c,'tailcomb',pt+up*(rr*.86)[:,None],up,np.interp(u/(n*2),[0,.3,1],[l*.8,l,l*.35]),[f'tail{i+1}' for i in range(n)],r=l*.14,cols=cols,web=False,lean=(0,-.2,-.3))
    return T
def fing(c,s,i,u):
    """centre, axis, radius of finger i (0 thumb..4) of the posed hand; u from the knuckle 0 to the tip 1"""
    X=c._hum['X'][np.unique(c._hum['F'])]; t,d,_=c.pts['tips_'+s][i]; kn=c.pts['knuckles_'+s][max(0,i-1)]; o=kn+(t-kn)*u+c._grips[s][2]*.0
    if u>.75: o=t-d*np.linalg.norm(t-kn)*(1-u)
    q=o
    for _ in range(4): w=np.linalg.norm(X-q,axis=1); q=X[w<max(.013,np.sort(w)[8]*1.2)].mean(0)
    ax=d if u>.75 else unit(t-kn); w=np.linalg.norm(X-q,axis=1); return q,ax,float(np.median(np.sort(w)[:10]))
def frame(f,n=(.13,.21,.97)): y=unit(f); z=A(n,float); z=unit(z-y*(z@y)); return np.stack([np.cross(y,z),y,z],1)
def ring(o,ax,r,t,seg=12,s=5): F=frame(ax,[.13,.21,.97] if abs(unit(ax)[2])<.9 else [1,.1,0]); return tube('x',[A(o)+F@A([math.cos(q)*r,0,math.sin(q)*r]) for q in np.linspace(0,2*np.pi,seg+1)],t,s,cap=False)
def cord(c,name,b,off,rad,wob,bones,r=.007,cols=('#7a5a34','#2c1e10'),dy=0.,n=25):
    """a rope round the body at bone point b, laid on the skin"""
    q=[]
    for t in np.linspace(0,2*np.pi,n): v=A(b)+[math.sin(t)*rad*1.4,dy+wob*math.sin(3*t),math.cos(t)*rad*1.4]; s=c.pts['surf'](v); s=A([s[0],v[1],s[2]]); s=s*.0+c.pts['surf'](s); q.append(A([s[0],v[1],s[2]])+unit([math.sin(t),0,math.cos(t)])*off)
    c.mesh(name,tube('x',q,r,6,cap=False),lambda p,n_,k:(mix(cols[0],cols[1],.5+.5*np.sin(p@A([260,300,200.])))*(.6+.8*lum(photo(p,n_,'rope',.10)))[:,None],.2),bones=bones); return q
def feet0(d): return {'leg_l>':(0,0,0),'leg_r>':(0,0,0),**d}
def acts(c,st):
    """clip of key poses in one line: X(name,dur,hit,[(t,{..},ease),..]); feet stay planted unless a key moves them"""
    def X(name,dur,hit,keys,loop=False,ev=None,after=None):
        K=[(k[0],feet0(k[1]),*k[2:]) for k in keys]; K=([(0,feet0({}))] if K[0][0]>0 else [])+K+([(dur,feet0({}))] if K[-1][0]<dur else [])
        def f(P,t,u):
            stand(P,st); seq(P,t,K)
            if after: after(P,t,u)
        clip(c,name,dur,f,loop,events={**({'hit':hit} if hit else {}),**(ev or {})})
    return X
def ribs(c,amt=.006,lo=.02,hi=.98,pitch=.030,spine=.006,belly=0.):
    """disp: starved chest, knobbed backbone, hollow belly"""
    def f(p,n):
        q=c.loc(p,'chest'); L=np.linalg.norm(c.t('chest')-c.h('chest')); y=q[:,1]/L; z=q[:,2]; x=np.abs(q[:,0]); w=step(lo-.55,lo-.15,y)*step(hi,hi-.25,y)*step(.016,.05,x)*step(.24,.17,x); d=-amt*w*(.5+.5*np.cos((q[:,1]+.42*z-.12*x)*2*np.pi/pitch))**1.0
        bk=step(-.2,-.6,n[:,2])*step(.016,.006,np.abs(p[:,0]))*step(c.h('hips')[1]-.02,c.h('hips')[1]+.06,p[:,1]); d=d+spine*bk*(.35+.65*np.cos(p[:,1]*2*np.pi/.042))
        if belly: h=c.h('spine'); d=d-belly*step(.5,.9,n[:,2])*np.exp(-((p-h-[0,.02,.1])**2/A([.09,.10,.2])**2).sum(1))
        return d
    return f

# ================================================================== Nancy Fingers
def nancy_fingers():
    """book: scrawny, albino; guzzles rotten fish, claims to be an innocent fisherman. Ours: a needle-snouted cave thing that is all wrists; fingers as long as its forearms, wearing the rings and thimbles of everyone it has 'helped' out of the river; a stolen black lace shawl for modesty"""
    c=Creature('nancy_fingers','Nancy Fingers','trogs','a16',7,note='Scrawny albino. Fingers as long as its forearms, other people\'s rings on them. Wears stolen lace.',weapon='fingers',mass=48,tex=2048); sh=ribs(c,.0085,spine=.010,belly=.030)
    human(c,H=1.84,gender=.8,age=.70,muscle=.22,weight=.04,hunch=40,neckf=24,armdown=50,elbow=34,stance=4,toeout=18,curl_l=.20,curl_r=.13,head=False,skin='old_lightskinned_male_diffuse',prop={'thigh':(1.20,.80),'shin':(1.30,.82),'uparm':(1.16,.80),'forearm':(1.32,.86),'hand':1.12,'finger':(2.05,.80),'foot':1.25,'torso':(.98,.92),'neck':(1.65,.95)},disp=sh,skindetail=1.9)
    S=skull(c,up=[(-.105,.105,.030),(-.070,.160,.056),(-.015,.186,.064),(.035,.166,.054),(.080,.112,.034),(.130,.084,.0235),(.200,.072,.0175),(.250,.070,.0185),(.270,.064,.013)],lo=[(-.09,.040,.030),(-.03,.010,.050),(.03,.014,.046),(.09,.030,.026),(.17,.034,.0165),(.256,.036,.013)],line=[(.030,.082),(.10,.062),(.18,.056),(.262,.056)],eye=(.045,.134,.050),er=.0275,gap=.007,jawopen=.9,lid=(.0165,.002,0),brow=(.0065,.008,.004),nose=(.0085,.076,.252),nr=.0036,teeth=(44,.015,.5,.95),tcol=('#e0d2a8','#6a4a28'),tongue=((0,1.18),.010),neck=(.042,.040),lips=.0035,ear=.013,seed=3,
        extra=lambda a,q,d:smin(smax(d,-ell(q,(.066,.106,.012),(.012,.016,.028)),.02),chain(q,[(.050,.080,.000),(.043,.090,.045),(.026,.082,.090)],[.010,.008,.005],.01),.012)); k=S.k; hd=c.h('head')
    pink='#d8737c'
    def ex(p,n,q,r,g):
        b=vein(p,5.0,.050,2)*.8+vein(p,12,.06,7)*.45; bk=step(.3,-.5,n[:,2]); r=mix(r,'#7a6078',bk*np.clip(.45+.9*nz(p,7,41),0,1)*.6); r=mix(r,'#3f5a96',np.clip(b,0,1)*.62); tip=np.zeros(len(p))
        for s in 'lr':
            for t,_,_ in c.pts['tips_'+s]: tip=np.maximum(tip,step(.085,.0,np.linalg.norm(p-t,axis=1)))
            for t,_ in c.pts['toes_'+s]: tip=np.maximum(tip,step(.07,.0,np.linalg.norm(p-t,axis=1)))
            for j in ('forearm_','shin_','hand_'): tip=np.maximum(tip,.55*step(.085,.02,np.linalg.norm(p-c.h(j+s),axis=1)))
            e=hd+S.E*[1 if s=='l' else -1,1,1]*k; tip=np.maximum(tip,.95*step(.046*k,.026*k,np.linalg.norm(p-e,axis=1)))
        r=mix(r,'#b8404e',tip*.72); a=S.m(p); r=mix(r,'#c25a64',step(.20,.27,a[:,2])*.7); blot=step(.18,.5,nz(p,8,31)); r=mix(r,'#c88a88',blot*.45); r=mix(r,'#6a5a30',step(.30,.62,nz(p,24,4)-.3*q.cav)*.55)
        w=step(.0,.09,.93-p[:,1]+.05*nz(p,14))*0+step(.34,.0,p[:,1])*.55; r=mix(r,'#5c4a30',w*np.clip(.6+nz(p,18,6),0,1)); return np.clip(r*A([.98,.90,.90]),0,1),np.clip(g+.12,.1,.95)
    P=hide_paint(c,'#d6c2b8','#ecdccb','#b9a09c',seed=11,sc=.013,wet=.42,extra=ex); c.parts[0]['paint']=P; headpart(c,S,P,(-.13,-.16,-.21),(.13,.225,.30),bump=.0055,amt=.8,tris=10000)
    for s,m in (('l',1),('r',-1)): c.eye(s,S.er,iris='#e2455e',white='#e8b8b0',pupil='round',psize=.24,isize=.80,glow=.35,look=(m*.62,.02,.78),pos=hd+S.E*[m,1,1]*k,veins=1.)
    cc=('#c4596a','#ead0c4'); headcomb(c,S,[.055,.020,-.020,-.058],[.05,.12,.19,.21,.19,.15,.11],cc,r=.0062,lean=(0,.05,-.55),nape=(.86,.62,.36),seed=8); armcomb(c,[.05,.09,.12,.13,.11,.08,.05],cc,r=.0046,seed=3); armcomb(c,[.03,.06,.07,.05],cc,r=.004,bone='uparm_',to='forearm_',seed=9,u=(.4,.92))
    tail(c,P,L=.50,r=.043,n=3,side=.10,res=.006,sc=.006); claws(c,.040,.0040,col=('#7a3a30','#d8c08c'),hook=.55)
    # rings, thimbles
    G,Sv,J,Th=Mesh(),Mesh(),[],Mesh(); g=np.random.default_rng(4); M={'l':[Mesh(),Mesh(),Mesh()],'r':[Mesh(),Mesh(),Mesh()]}
    for s,l in (('l',[(1,.16,0),(1,.30,1),(2,.18,1),(2,.55,0),(3,.17,0),(4,.20,0),(4,.36,1)]),('r',[(1,.18,1),(2,.20,0),(3,.16,1),(3,.32,0),(3,.58,1),(4,.22,1)])):
        for i,u,mt in l:
            o,ax,r=fing(c,s,i,u); M[s][mt]+=ring(o,ax,r*1.10+.001,.0026 if mt else .0033); 
            if (i+mt)%2: up_=unit(c.pts['N'](o+A([0,.05,0]))); up_=unit(up_-ax*(up_@ax)); M[s][2]+=sphere('x',.0072,8,5).move(0,-.0072,0).scale(1,.8,1).move(*(o+up_*(r+.004))) if hasattr(Mesh,'scale') else sphere('x',.0072,8,5)
        for i in ((1,3) if s=='l' else (2,)): t,d,_=c.pts['tips_'+s][i]; M[s][mt and 1]+=tube('x',[t-d*.026,t-d*.022,t+d*.004,t+d*.010],[.0125,.0118,.0098,.004],12)
        c.mesh('gold_'+s,M[s][0],lambda p,n,k_:(c_metal(p,n,'#c08a2c','#5a3410',.25,2),.75),rigid='hand_'+s,dens=1.1); c.mesh('silver_'+s,M[s][1],lambda p,n,k_:(c_metal(p,n,'#a8a69c','#4a4438',.35,3),.75),rigid='hand_'+s,dens=1.1)
        c.mesh('gems_'+s,M[s][2],(lambda p,n,k_:(mix('#b01828','#30a068',step(-.01,.01,np.sin(p[:,0]*170+p[:,2]*90))),.95,np.full(len(p),.10))),rigid='hand_'+s,dens=1.2)
    # lace shawl knotted on the hips, purse of thimbles
    hy=c.h('hips')[1]; lace=lambda p,n,k_:(mix(photo(p,n,'cloth_black_lace',.26)*A([1.25,1.12,1.3]),'#54452e',np.clip(step(.0,.5,nz(p,9,3))*.6+step(hy-.28,hy-.5,p[:,1])*.3,0,1)),.22)
    dress(c,'shawl',lambda p,n,w:np.minimum(hy+.055+.05*np.sin(p[:,0]*9)-p[:,1],p[:,1]-(hy-.30-.62*p[:,0]+.035*noise3(p*[40,4,40])+.02*np.sin(p[:,0]*70+p[:,2]*50))),off=.004,group='f_helper-skirt',push=lambda p,n:-.012+.010*np.sin(np.arctan2(p[:,0],p[:,2])*13)*np.clip((hy-p[:,1])*5,0,1),paint=lace,sub=1)
    q=cord(c,'girdle',c.h('hips')+[0,.045,0],.016,.16,.006,['hips','spine'],r=.0085,cols=('#6a4258','#24141e')); b=min(q,key=lambda v:np.linalg.norm(v-(c.h('hips')+[-.2,.04,.06]))); c.bone('purse','hips',b,b+[-.012,-.13,.01],.03,spring=(.45,.3,.7),skin=False)
    c.mesh('purse',lathe('x',[(.002,0),(.030,.004),(.046,.030),(.044,.062),(.022,.092),(.012,.100),(.024,.118)],14).move(*(b+[-.022,-.122,.012])),lambda p,n,k_:(mix(tint(photo(p,n,'cloth_red_velvet',.18),'#7a2438',.4),'#2a1c14',step(.1,.5,nz(p,30))*.6),.25),rigid='purse',dens=1.2)
    c.std_cuts(waist=True,hands=True); c.cut('tail','tail1',.5)
    st=dict(pose={'hips@':(0,-.07,-.03),'neck':(-6,0,0),'head':(4,0,7),'jaw':(4,0,0),'tail1':(-10,0,0),'thigh_l':(0,0,3)},arm_l=(34,8,52),arm_r=(44,10,58),hand_l=(30,0,0),hand_r=(40,0,0),breath=1.7,sway=3,twitch=.8,stride=.52,step=.92,lift=.17,waddle=2,bob=.02,swing=9,lean=8,runlean=20,runstep=.46,look=2.2); biped_clips(c,**st); X=acts(c,st)
    X('atk1',1.05,.47,[(.38,{'hips@':(0,-.03,-.10),'spine':(-12,-28,0),'head':(4,20,-10),'uparm_r':(-92,0,-30),'forearm_r':(-34,0,0),'hand_r':(-40,0,0),'uparm_l':(-14,0,14)}),(.50,{'hips@':(0,-.09,.18),'spine':(18,32,0),'head':(-14,-22,0),'jaw':(20,0,0),'uparm_r':(-34,0,24),'forearm_r':(32,0,0),'hand_r':(-14,0,0),'leg_l>':(0,0,.28),'leg_r>':(0,0,-.06,12)},'snap'),(.70,{'hips@':(0,-.09,.15),'spine':(22,38,0),'head':(-14,-22,0),'uparm_r':(0,0,34),'forearm_r':(24,0,0),'leg_l>':(0,0,.28),'leg_r>':(0,0,-.06,12)})])
    X('atk2',1.25,.60,[(.42,{'hips@':(0,-.12,-.10),'spine':(-8,0,0),'head':(10,0,16),'uparm_l':(-36,0,44),'uparm_r':(-28,0,-44),'forearm_l':(-20,0,0),'forearm_r':(-16,0,0),'hand_l':(-40,0,0),'hand_r':(-46,0,0)}),(.60,{'hips@':(0,-.05,.24),'spine':(20,0,0),'head':(-20,0,0),'jaw':(24,0,0),'uparm_l':(-62,0,-14),'uparm_r':(-56,0,14),'forearm_l':(46,0,0),'forearm_r':(52,0,0),'hand_l':(-20,0,0),'hand_r':(-26,0,0),'leg_r>':(0,0,.32),'leg_l>':(0,0,-.04,14)},'snap'),(.88,{'hips@':(0,-.05,.18),'spine':(14,0,0),'head':(-20,0,-16),'uparm_l':(-58,0,-22),'uparm_r':(-50,0,22),'forearm_l':(10,0,0),'forearm_r':(16,0,0),'leg_r>':(0,0,.32),'leg_l>':(0,0,-.04,14)})])
    L_={'spine':(6,8,0),'head':(10,16,16),'uparm_l':(-40,0,-22),'forearm_l':(-46,0,0),'hand_l':(-40,0,0),'uparm_r':(-26,0,26),'forearm_r':(-36,0,0)}
    X('sig_rings',3.4,None,[(.5,L_),(1.1,{**L_,'hand_l':(-50,34,0),'head':(8,22,-12)}),(1.7,{**L_,'hand_l':(-30,-34,0),'uparm_r':(-34,0,32)}),(2.3,{**L_,'uparm_l':(-56,0,-28),'forearm_l':(-60,0,0),'head':(4,6,4),'jaw':(16,0,0)}),(2.8,{**L_,'hand_l':(-50,24,0)})],ev={'voice':.6})
    return c
ALL=[old_gregg,nancy_fingers]
