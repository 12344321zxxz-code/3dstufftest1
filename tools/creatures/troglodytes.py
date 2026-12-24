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
    fangs(c,w,30,(.010,.016),seed=5); c.mesh('tongue',tube('x',[at(0,.028,.040),at(.004,.036,.100),at(-.004,.034,.150),at(.006,.030,.176)],[.020*k,.021*k,.016*k,.005*k],8),lambda p,n,k_:(mix('#7a3a48','#2a1018',.5+nz(p,50)),.25),rigid='jaw',dens=.8)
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
def rept(up,lo,line,ex=2.3,taper=.22,lips=.0055,brow=(.012,.017,.0),cheek=.0,dew=0.,nose=.006,neck=(.055,.064),neckto=(0,-.075,-.075),form=None,land={},**kw):
    """another skull for lizard(form=.., land=..): lofted from three tables, landmarks worked out from them. Head units (z forward, y up), the eye sits at (.062,.118,.070).
    up=[(z,top y,half width)..] back of the skull to snout tip; lo=[(z,bottom y,half width)..] lower jaw; line=[(z,y)..] mouth from corner to tip. form(a,q,d)->d own sculpting (q mirrored). kw goes to lizard()"""
    from creatures.heads import lizard
    up,lo,line=A(up,float),A(lo,float),A(line,float); T_,W_=_pc(up[:,0],up[:,1]),_pc(up[:,0],up[:,2]); B_,V_=_pc(lo[:,0],lo[:,1]),_pc(lo[:,0],lo[:,2]); M_=_pc(line[:,0],line[:,1]); u0,u1,l0,l1=up[0,0],up[-1,0],lo[0,0],lo[-1,0]; zc,z1=line[0,0],u1; cl=lambda f,a,b:(lambda z:f(np.clip(z,a,b))); T,Wd,B,V,M=cl(T_,u0,u1),cl(W_,u0,u1),cl(B_,l0,l1),cl(V_,l0,l1),cl(M_,zc,line[-1,0]); F=float; e=(.062,.118,.070); er=.0262
    mid=(F(T(-.03))+F(B(-.03)))/2; zb=e[2]+(z1-e[2])*.63; ld={'nose':(0,F(T(z1))-.004,z1),'nose_l':(F(Wd(z1-.018))*.62,F(T(z1-.018))-.007,z1-.015),'bridge':(.005,F(T(zb)),zb),'glabella':(0,F(T(.090)),.090),'brow_l':(.052,e[1]+.034,.082),'brow_out_l':(.080,e[1]+.025,.050),'lip_up':(0,F(M(z1))+.006,z1),'lip_low':(0,F(M(l1))-.007,l1),'lipup_l':(F(Wd(z1-.044))*.92,F(M(z1-.044))+.007,z1-.044),'corner_l':(F(Wd(zc))*.97,F(M(zc)),zc),'liplow_l':(F(V(l1-.036))*.92,F(M(l1-.036))-.010,l1-.036),
        'chin':(0,F(B(l1))+.008,l1-.002),'jawtip':(0,F(B(l1-.036)),l1-.036),'throat':(0,F(B(.045))-.004-.03*dew,.045),'jaw_l':(F(V(-.004)),F(B(-.004))+.018,-.004),'cheekbone_l':(F(Wd(.060)),.090,.060),'cheek_l':(F(Wd(zc-.018)),F(M(zc))+.020,zc-.018),'temple_l':(F(Wd(.030)),.116,.030),'forehead_l':(.024,F(T(.040))-.004,.040),'crown':(0,F(T(-.012)),-.012),'side_l':(F(Wd(-.016))*.80,F(T(-.016))-.028,-.016),'occiput':(0,mid+.03,u0),'ear_top_l':(F(Wd(-.03)),mid+.020,-.030),'ear_out_l':(F(Wd(-.036)),mid,-.036),'earlobe_l':(F(Wd(-.026)),mid-.024,-.026),**land}
    def se(x,y,yt,yb,w,tp):
        yc,h=(yt+yb)/2,np.maximum(.004,(yt-yb)/2); v=(y-yc)/h; w=w*(1-tp*np.clip(v,-1,1)); X=np.abs(x/w)+1e-6; Y=np.abs(v)+1e-6; r=(X**ex+Y**ex)**(1/ex); return (r-1)/(r**(1-ex)*np.hypot(X**(ex-1)/w,Y**(ex-1)/h)+1e-6)
    lz=np.linspace(zc-.004,z1-.010,7)
    def f(a,_):
        q=sym(a); x,y,z=a.T; ml=M(z); bk=step(zc+.006,zc-.030,z)
        d=se(x,y,T(z),ml-bk*.030,Wd(z),taper); d=smax(d,z-u1,.018); d=smax(d,u0-z,.035); j=se(x,y,ml-.002+bk*.030,B(z),V(z),-taper); j=smax(j,z-l1,.016); j=smax(j,l0-z,.03)
        if lips: d=smin(d,chain(q,[(max(.004,F(Wd(v))*(1+taper*.8)*.90),F(M(v))+.0062,v) for v in lz],[lips]*7,.004),.007); j=smin(j,chain(q,[(max(.004,F(V(v))*(1+taper*.8)*.90),F(M(v))-.0066,min(v,l1-.006)) for v in lz],[lips*.95]*7,.004),.007)
        if cheek: d=smin(d,ell(q,(F(Wd(zc-.02))*.86,F(M(zc))+.004,zc-.026),(.024*cheek,.030*cheek,.036*cheek)),.02)
        d=smin(d,j,.006); d=smin(d,cap(a,(0,(F(T(0.))+F(B(0.)))/2-.02,-.03),neckto,*neck),.045)
        if dew: d=smin(d,chain(a,[(0,F(B(.12))+.004,.12),(0,F(B(.06))-.018*dew,.055),(0,-.075,.010)],[.010,.022*dew,.030*dew],.02),.02)
        d=smin(d,chain(q,[(e[0]-.012,e[1]+er*1.10-brow[2],e[2]+er*1.0),(e[0]-.002,e[1]+er*1.25,e[2]),(e[0]-.008,e[1]+er*1.0,e[2]-er*1.25)],[brow[0],(brow[0]+brow[1])/2,brow[1]],.01),.012)
        if form: d=form(a,q,d)
        if nose: d=smax(d,-sd_sphere(q,(F(Wd(z1-.016))*.66,F(T(z1-.016))-.004,z1-.012),nose),.004)
        d=smax(d,-ell(q,(F(Wd(-.034))*1.03,mid,-.032),(.009,.016,.014)),.006); return d
    w=lizard(form=f,land=ld,ridge=0,dewlap=0,nostril=0,**kw)
    po=np.vstack([np.stack([Wd(v)*(1+taper*.6)*.82,v],1) for v in [np.linspace(zc+.010,z1-.016,40)]]+[np.stack([np.linspace(F(Wd(z1-.016))*.84,0,9)[1:],np.linspace(z1-.015,z1-.008,9)[1:]],1)]); ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(po,axis=0),axis=1))]
    def lip(u,low=False): s=(1-abs(u))*ln[-1]; X,Z=np.interp(s,ln,po[:,0]),np.interp(s,ln,po[:,1]); Z=min(Z,l1-.010) if low else Z; return w.at(np.sign(u)*X*(.93 if low else 1),F(M(Z))+(-.004 if low else .004),Z)
    w.lip=lip; w.z=(zc,z1,l1); w.M=lambda z:F(M(z)); w.Wd=lambda z:F(Wd(z)); return w
def vein(p,f,w=.06,seed=0): return step(w,0.,np.abs(fbm(p*f+.5*np.stack([noise3(p*f*.7+o+seed) for o in (3,17,41)],1)+seed*5.3,3)))
def armcomb(c,lens,cols,r=.007,s='lr',u=(.04,.86),seed=6,bone='forearm_',to='hand_',web=True,back=.45):
    for sd,m in (('l',1),('r',-1)):
        if sd not in s: continue
        a,b=c.h(bone+sd),c.h(to+sd); d=unit(b-a); o=A([m*.5,-.1,-1.]); o=unit(o-d*(o@d)); sf=A([c.pts['surf'](a+(b-a)*t+o*.05) for t in np.linspace(*u,len(lens))]); comb(c,'armcomb_'+bone[:2]+sd,sf-o*.004,[o-d*back]*len(lens),A(lens),[bone+sd],r=r,cols=cols,seed=seed+m,web=web)
def crest(c,w,zs,lens,cols,r=.010,lean=(0,0,-.35),seed=4,web=True,nape=(),name='comb',y=.12,x=0.):
    """crest along the middle of the skull (zs in head units) and on down the neck and back (nape: 0..1 neck bone, -1..0 chest from the top down). Rooted in the skin"""
    pt,dr=[],[]; na,nb=c.h('neck'),c.t('neck'); ca,cb=c.h('chest'),c.t('chest')
    for z in zs: d=unit(A([0,1,(z-.04)*7 if z<.04 else .15])); pt.append(c.pts['surf'](w.at(x,y,z)+d*.09)*[1 if x else 0,1,1]-d*.009); dr.append(d)
    for t in nape: a,b=(na,nb) if t>=0 else (ca,cb); u=unit(b-a); o=a+(b-a)*(t if t>=0 else 1+t); bk=unit(A([0,0,-1])+u*u[2]); bk=unit(bk+[0,.35,0]); pt.append(c.pts['surf'](o+bk*.16)*[0,1,1]-bk*.009); dr.append(bk)
    comb(c,name,pt,dr,A(lens)*w.k,['head','neck','chest','spine'],r=r,cols=cols,lean=lean,seed=seed,web=web)
def maw(c,w,col_=('#7a3a48','#2a1018'),r=.018,u=.72,seed=0,tip=None):
    """tongue lying in a warped mouth; tip=[(x,y,z)..] lets it hang out"""
    zc,z1,l1=w.z; P=spline([(0,w.M(zc)-.006,zc-.01),(0,w.M(zc),zc+(z1-zc)*.4),(0,w.M(z1)-.001,zc+(z1-zc)*u)]+list(tip or []),12); f=np.interp(np.linspace(0,1,len(P)),[0,.4,.85,1],[.9,1,.8,.25]); c.mesh('tongue',tube('x',[w.at(*v) for v in P],[min(r,.62*w.Wd(v[2]))*w.k*g for v,g in zip(P,f)],8),lambda p,n,k:(mix(*col_,np.clip(.45+nz(p,50,seed)+.3*nz(p,170),0,1)),.6),rigid='jaw',dens=.9)
def eyes(c,w,sides='lr',scale=.965,look=(.66,.03,.75),**k):
    for s in sides: m=1 if s=='l' else -1; kw={a:(b[s] if isinstance(b,dict) else b) for a,b in k.items()}; lk=look[s] if isinstance(look,dict) else (look[0]*m,look[1],look[2]); c.eye(s,w.er*w.k*scale,pos=w.eye(m),look=lk,**kw)
def lids(p,w,r,a='#1a1416',amt=.8,sides='lr'):
    for s in sides: r=mix(r,a,step(1.55,1.08,np.linalg.norm(p-w.eye(1 if s=='l' else -1),axis=1)/(w.er*w.k))*amt)
    return r
WIDE={f'eyes/{q}-eye-height{i}-incr':1. for q in 'lr' for i in (1,2,3)}
def both(**k): return {'armslegs/'+q+'-'+n.replace('_','-'):v for n,v in k.items() for q in 'lr'}
def warm(p,c,r,colour,amt=1.,R=.075,at=('hand_','forearm_','shin_','foot_'),tips=True):
    """blood under the skin at knuckles, elbows, knees, finger tips"""
    t=np.zeros(len(p))
    for s in 'lr':
        for j in at: t=np.maximum(t,.65*step(R,.02,np.linalg.norm(p-c.h(j+s),axis=1)))
        if tips:
            for q in [a[0] for a in c.pts['tips_'+s]]+[a[0] for a in c.pts['toes_'+s]]: t=np.maximum(t,step(R,.005,np.linalg.norm(p-q,axis=1)))
    return mix(r,colour,t*amt)
def tail(c,P,L=.36,r=.085,n=3,curl=0.,out=.15,spring=(.62,.35,.25),side=0.,res=.008,tris=900,sc=.014,ridge=None,base=(0,.01,-.115),drop=None,oval=1.):
    b=c.h('hips')+A(base)*c.H/1.85; T=[b]; root=[b+A([0,.05,.075])*c.H/1.85]; an=math.radians(drop if drop is not None else 42)
    for i in range(n*2): an+=math.radians(-curl/(n*2)); an2=an; T.append(T[-1]+A([math.sin(side*(i+1))*.3,-math.sin(an2),-math.cos(an2)])*L/(n*2)); an+= math.radians(30/(n*2)) if curl==0 else 0
    c.tailpts=T; R=[r*(1-(i/(n*2)))**.8+.006 for i in range(n*2+1)]
    for i in range(n): c.bone(f'tail{i+1}','hips' if i==0 else f'tail{i}',T[2*i],T[2*i+2],max(.02,R[2*i]*.8),spring=spring)
    A_=A(T); c.part('tail',lambda p:chain(p*[1/oval,1,1],[A(q)*[1/oval,1,1] for q in root+T],[r*1.15]+R,.010)*min(1,oval),A_.min(0)-r-.03,A_.max(0)+r+.06,res,tris,P,bones=['hips']+[f'tail{i+1}' for i in range(n)],bump=lambda p:b_scales(p,sc))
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
def trunksurf(c,x=.26):
    """nearest skin point of the trunk only (no head, no arms): for straps, cords, necklaces"""
    from scipy.spatial import cKDTree; h=c._hum; v=np.unique(h['F']); v=v[(h['W'][v][:,[c.bi[b] for b in ('hips','spine','chest')]].sum(1)>.62)&(np.abs(h['X'][v,0])<x)]; t=cKDTree(h['X'][v]); return lambda p:h['X'][v[t.query(A(p,float))[1]]]
def necklace(c,off=.012,drop=.17,rad=.15,n=25):
    """points of a cord lying round the neck and down the chest; t=0 is the lowest point in front"""
    f=trunksurf(c); a,b=c.h('chest'),c.t('chest'); u=unit(b-a); fw=unit(A([0,0,1.])-u*u[2]); q=[]
    for t in np.linspace(0,2*np.pi,n): v=b-u*(.02+drop*(.5+.5*math.cos(t)))+A([1.,0,0])*math.sin(t)*rad*.62+fw*(rad*math.cos(t)+.02); s=f(v); d=v-(b-u*.10); d=unit(d-u*(d@u)); q.append(s+d*off)
    q=A(q); q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4; return q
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

def soft(p,c,size,r,amt=.6):
    """takes back part of the dark gaps between the scales of reptile_skin(size=..)"""
    sz=size*c.H/1.75; f1,f2,_=worley(p/sz+.18*np.stack([noise3(p/sz*.5+o) for o in(1,5,9)],1)); g1,g2,_=worley(p/(sz*.46)); f=(.62+.38*np.clip((f2-f1)*2.6,0,1))*(.90+.10*np.clip((g2-g1)*2.6,0,1)); return r*((1-amt+amt*f)/f*(1-.12*amt))[:,None]
def loft(secs,n=10):
    """closed skin over sections (centre, half axis u, half axis v)"""
    M=Mesh(); a=np.linspace(0,2*np.pi,n,endpoint=False); V=[A(o)+np.outer(np.cos(a),u)+np.outer(np.sin(a),v) for o,u,v in secs]; F=[]; m=len(V)
    for i in range(m-1):
        for j in range(n): k=(j+1)%n; F+=[[i*n+j,i*n+k,i*n+n+k],[i*n+j,i*n+n+k,i*n+n+j]]
    P_=np.vstack(V+[[secs[0][0]],[secs[-1][0]]]); F+=[[m*n,(j+1)%n,j] for j in range(n)]+[[m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n] for j in range(n)]; F=A(F)
    q=P_[F]; vol=np.einsum('ij,ij->i',q[:,0]-P_.mean(0),np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])).sum(); return M.add('x',P_,(F if vol>0 else F[:,::-1]).tolist(),np.zeros((len(P_),2)))
def flat(P_): M=Mesh(); P_=A(P_); n=unit(np.cross(P_[1]-P_[0],P_[2]-P_[0])); F=[[0,i,i+1] for i in range(1,len(P_)-1)]; M.add('x',P_+n*.0008,F,np.zeros((len(P_),2))); M.add('x',P_-n*.0008,[f[::-1] for f in F],np.zeros((len(P_),2))); return M
def fish(o,d,up,L,head=False,bend=0.):
    """dead fish from the nose at o along d (up = its back). head=True: only the hacked off head. returns body, eyes"""
    o=A(o,float); d=unit(d); up=unit(A(up,float)-d*(A(up,float)@d)); s=np.cross(d,up); T=[0,.05,.14,.24,.31] if head else [0,.05,.15,.30,.48,.66,.82,.90]; h=np.interp(T,[0,.05,.15,.3,.48,.66,.82,.9],[.012,.055,.100,.125,.110,.075,.038,.030])*L; at=lambda t,y=0.:o+d*t*L+up*(y*L+bend*L*t*t)
    M=loft([(at(t),s*q*.52,up*q) for t,q in zip(T,h)],10)
    if not head: M+=flat([at(.88,.02),at(1.06,.13),at(.99,.0),at(1.05,-.12),at(.88,-.02)]); M+=flat([at(.26,.11),at(.36,.20),at(.60,.12),at(.58,.08)]); M+=flat([at(.60,-.07),at(.66,-.13),at(.74,-.045)])
    M+=flat([at(.27,-.05)+s*.05*L,at(.40,-.12)+s*.12*L,at(.36,-.02)+s*.07*L]); E=Mesh()
    for m in (1,-1): E+=sphere('x',.020*L,7,5).move(0,-.020*L,0).move(*(at(.115,.035)+s*m*np.interp(.115,T,h)*.46))
    return M,E
def fishpaint(p,n,k): r=photo(p,n,'skin_fish',.22)*A([1.05,1.02,.92]); r=mix(r,'#6a6438',step(.0,.5,nz(p,13,5))*.55); r=mix(r,'#7a1e1c',step(.15,.5,nz(p,21,9)-.4*k.cav)*.7); return mix(r,'#2a3230',step(.2,.9,k.up)*.5),.42
def fisheye(p,n,k): return mix('#d8d0a8','#5a4a30',.5+nz(p,150)),.6
def place(P,b,pos,R=None):
    """bone b at an absolute place"""
    q=P.c.B(b)['p']; Rp,Pp=P.world(q); P.T[b]=Rp.T@(A(pos,float)-Pp)-P.base[b]; P.R[b]=Rp.T@(np.eye(3) if R is None else R)
def axrot(ax,deg): x,y,z=unit(ax); a=math.radians(deg); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def eul(M): x=math.asin(max(-1,min(1,-M[1,2]))); return tuple(math.degrees(v) for v in (x,math.atan2(M[0,2],M[2,2]),math.atan2(M[1,0],M[1,1])))
def aim(c,st,sd,ax,to):
    """turn the resting hand so that what it holds (axis ax) points towards `to` in the standing pose"""
    P=Pose(c); q=dict(st); q['hand_'+sd]=(0,0,0); stand(P,q); Rw,_=P.world('hand_'+sd); b=unit(Rw.T@unit(to)); a=unit(ax); k=np.cross(a,b); st['hand_'+sd]=eul(axrot(k,math.degrees(math.atan2(np.linalg.norm(k),a@b)))); return st
def post(c,fn,skip=()):
    for k in c.clips:
        if k['name'] in skip: continue
        for i,P in enumerate(k['fr']): fn(P,i*k['dur']/(k['n']-1),i/(k['n']-1),k)
SK=['hips','thigh_l','thigh_r','spine']
def trunks(c,top,hem,rag=.05,w=SK):
    """region for dress(): short trousers with torn legs, hem(p)->y"""
    return lambda p,n,g:np.minimum(np.minimum(top(p)-p[:,1],p[:,1]-hem(p)-rag*noise3(p*[26,3,26])),(g(w+['shin_l','shin_r'])-.5)*.1)

# ================================================================== Nancy Fingers
def nancy_fingers():
    """book: scrawny, albino; guzzles rotten fish, claims to be an innocent fisherman. Ours: a needle-snouted cave thing that is all wrists; fingers as long as its forearms, wearing the rings and thimbles of everyone it has 'helped' out of the river; a stolen black lace shawl for modesty"""
    c=Creature('nancy_fingers','Nancy Fingers','trogs','a16',7,note='Scrawny albino. Fingers as long as its forearms, other people\'s rings on them. Wears stolen lace.',weapon='fingers',mass=48,tex=2048); sh=ribs(c,.0085,spine=.010,belly=.030)
    w=rept(up=[(-.100,.105,.034),(-.065,.156,.056),(-.012,.172,.066),(.040,.160,.066),(.085,.122,.044),(.130,.090,.029),(.190,.076,.0215),(.245,.076,.0215),(.272,.069,.016)],lo=[(-.09,.030,.034),(-.03,.004,.054),(.03,.012,.052),(.09,.028,.032),(.17,.032,.0195),(.256,.036,.015)],line=[(.040,.068),(.10,.058),(.18,.054),(.262,.056)],brow=(.007,.009,.004),nose=.0045,neck=(.040,.040),lips=.004,
        form=lambda a,q,d:smax(d,-ell(q,(.072,.092,.020),(.012,.018,.026)),.02),size=.98)
    human(c,H=1.84,gender=.8,age=.70,muscle=.22,weight=.04,hunch=40,neckf=24,armdown=50,elbow=34,stance=4,toeout=18,curl_l=.20,curl_r=.13,warp=w,skin='old_lightskinned_male_diffuse',prop={'thigh':(1.20,.84),'shin':(1.30,.86),'uparm':(1.16,.84),'forearm':(1.32,.88),'hand':1.12,'finger':(2.05,.80),'foot':1.25,'torso':(.98,.92),'neck':(1.65,1.0)},face=WIDE,disp=sh)
    from creatures.heads import reptile_skin,fangs
    def ex(p,n,q,r,g):
        bk=step(.35,-.5,n[:,2]); r=mix(r,'#6d5f80',bk*np.clip(.5+.9*nz(p,6,41),0,1)*.55); v=np.maximum(vein(p,4.2,.045,2),.6*vein(p,10,.06,7)); r=mix(r,'#3f5a96',np.clip(v,0,1)*.60*(1-.5*bk)); r=warm(p,c,r,'#a83a48',.70); a=(p-w.at(0,.118,.07))/w.k
        for m in (1,-1): r=mix(r,'#a03444',step(2.4,1.1,np.linalg.norm(p-w.eye(m),axis=1)/(w.er*w.k))*.8)
        r=soft(p,c,.0075,r,.35); r=mix(r,'#b85862',step(.10,.20,a[:,2])*.6); r=mix(r,'#5a4c2c',step(.28,.6,nz(p,20,4)-.5*q.cav)*.5); r=mix(r,'#4c3c26',step(.45,.0,p[:,1])*.55*np.clip(.6+nz(p,14,6),0,1)); return r,g
    P,Bm=reptile_skin(c,'#c9aeb0','#e2ccb6','#7a5f70','#c98a84',lip='#a03e4c',size=.0075,seed=11,wet=.40,bands=.35,extra=ex); c.parts[0].update(paint=P,bump=lambda p:Bm(p)*.55,photok=.45,shade=1.)
    fangs(c,w,44,(.008,.012),r=.0032,col_=('#e0d2a8','#6a4a28'),seed=3,big=(.02,.10,1.7)); maw(c,w,('#b84a5c','#4a1420'),r=.011,u=.9); eyes(c,w,iris='#e2455e',white='#d8a8a0',pupil='round',psize=.24,isize=.80,glow=.3,veins=1.)
    cc=('#b04a5a','#dcc0b4'); crest(c,w,[.055,.020,-.020,-.058],[.05,.12,.19,.21,.19,.15,.11,.07],cc,r=.0070,lean=(0,.05,-.55),nape=(1.0,.75,.45,.12),seed=8); armcomb(c,[.05,.09,.12,.13,.11,.08,.05],cc,r=.0046,seed=3); armcomb(c,[.03,.06,.07,.05],cc,r=.004,bone='uparm_',to='forearm_',seed=9,u=(.4,.92))
    tail(c,P,L=.50,r=.050,n=3,side=.10,res=.006,sc=.006); claws(c,.040,.0040,col=('#7a3a30','#d8c08c'),hook=.55)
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
# ================================================================== Tomfool
def tomfool():
    """book: never stops its gurgling giggle; guzzles rotten fish off the chains. Ours: a pot-bellied toad of a troglodyte, the fool of the bully: a mouth that goes round the whole head, eyes that look two ways, a tongue it has forgotten to put away, three floppy crests with fish skulls for bells, a necklace of fish heads and a creel of ammunition"""
    c=Creature('tomfool','Tomfool','trogs','a16',8,note='Constant gurgling giggles. Fish skulls on his crests for bells; throws rotten fish.',weapon='rotten fish',mass=92,tex=2048)
    w=rept(up=[(-.108,.105,.052),(-.060,.142,.080),(0,.152,.093),(.050,.140,.096),(.095,.116,.088),(.140,.096,.072),(.175,.084,.052),(.196,.074,.036)],lo=[(-.10,-.010,.056),(-.03,-.026,.086),(.03,-.024,.094),(.09,-.014,.084),(.14,.000,.066),(.186,.018,.042)],line=[(.012,.080),(.055,.052),(.11,.040),(.190,.046)],brow=(.012,.012,.002),nose=.0055,neck=(.070,.080),lips=.0085,cheek=.9,taper=.16,ex=2.6,dew=1.1,size=1.10)
    human(c,H=1.72,gender=1,age=.68,muscle=.35,weight=1.1,hunch=12,neckf=14,armdown=46,elbow=30,stance=11,toeout=34,curl_l=.40,curl_r=1.,warp=w,skin='old_lightskinned_male_diffuse',prop={'thigh':(1.16,.88),'shin':(1.28,.86),'uparm':(.92,.86),'forearm':(1.16,.96),'hand':1.22,'finger':(1.25,1.12),'foot':1.55,'torso':(.90,1.02),'neck':(.70,1.25)},
        face={**WIDE,'stomach/stomach-pregnant-incr':1.5,'torso/torso-scale-horiz-decr':.4},disp=lambda p,n:.0085*step(.42,.12,worley(p/.052+3)[0])*step(-.25,.25,nz(p,5,2)+.25-.6*n[:,2])*step(.12,.3,p[:,1])+.050*step(.2,.8,n[:,2])*np.exp(-((p-c.at('spine',.2)-[0,0,.12])**2/A([.10,.10,.2])**2).sum(1)))
    from creatures.heads import reptile_skin,fangs
    wart=lambda p:step(.42,.16,worley(p/.052+3)[0])
    def ex(p,n,q,r,g):
        b=step(.45,-.35,n[:,2]-.25*np.abs(n[:,0])); f1,f2,i=worley(p/.105+.25*np.stack([noise3(p*9+o) for o in(2,6,8)],1)); e=f1; ro=step(.52,.44,e)*(1-step(.30,.22,e)*.65); r=soft(p,c,.0125,r,.45); r=mix(r,'#26200f',ro*np.clip(b+.25,0,1)*.80); r=mix(r,'#a86a28',step(.24,.16,e)*b*.5)
        W_=wart(p)*step(-.25,.25,nz(p,5,2)+.25-.6*n[:,2]); r=mix(r,'#b8a050',W_*.55); r=mix(r,'#8a3a20',W_*step(.2,.05,worley(p/.052+3)[0])*.7); r=warm(p,c,r,'#8a4a28',.55); a=(p-w.at(0,.118,.07))/w.k; r=lids(p,w,r,'#1e180c'); L_=step(.016,.006,np.abs((p[:,1]-w.at(0,.044,0)[1])/w.k)+.4*np.clip(-(a[:,2]),0,1)); r=mix(r,'#7a2c30',L_*step(-.10,-.02,a[:,2])*.55)
        r=mix(r,'#3a2c18',step(.40,.0,p[:,1])*.6*np.clip(.6+nz(p,14,6),0,1)); return r,np.clip(g+.25*W_,0,.9)
    P,Bm=reptile_skin(c,'#6f7030','#c6b468','#22240f','#9a6a2a',lip='#7a3030',size=.0125,seed=21,wet=.45,bands=.25,extra=ex); c.parts[0].update(paint=P,bump=Bm,photok=.3,shade=1.)
    fangs(c,w,34,(.007,.010),r=.0052,col_=('#c8b060','#4a3a12'),seed=9,gap=.30,big=(.3,.42,1.5)); eyes(c,w,scale=1.0,look={'l':(.70,.42,.55),'r':(-.62,-.45,.62)},iris={'l':'#d88a18','r':'#c8b428'},white='#c8b878',pupil='goat',psize=.40,isize=.85,glow=.12,veins=1.)
    zc,z1,l1=w.z; maw(c,w,('#a03a5c','#4a1428'),r=.024,u=.80,tip=[(.018,.040,.212),(.034,-.010,.222),(.044,-.075,.205),(.040,-.125,.196)])
    # three jester crests, fish skulls as bells
    hd=c.h('head'); cc=('#a04a2c','#3a3014'); sk=Mesh()
    for nm,b0,m,z in (('l',(.050,.150,-.02),1,.0),('r',(-.050,.150,-.02),-1,.0),('b',(0,.150,-.05),0,-1.)):
        p0=c.pts['surf'](w.at(*b0)); d0=unit(A([m*.62,1.,-.30 if m else -.95])); pts=spline([p0-d0*.03,p0+d0*.10,p0+d0*.18+A([m*.09,.00,-.02 if m else -.09]),p0+d0*.17+A([m*.16,-.10,.01 if m else -.15])],10); pts=A(pts); c.bone('crest_'+nm,'head',pts[1],pts[4],.02,spring=(.40,.25,.35),skin=False); c.bone('crestt_'+nm,'crest_'+nm,pts[4],pts[-1],.02,spring=(.30,.2,.6),skin=False)
        M=tube('x',list(pts),list(np.interp(np.linspace(0,1,10),[0,.4,1],[.021,.012,.004])),8); sd_=unit(A([-d0[2]*(0 if m else 1)+(0 if m else 1),0,0])) if not m else A([0,0,1.])
        for i in range(1,8): dv=unit(pts[i+1]-pts[i]); ou=unit(np.cross(dv,[0,0,1.]) if m else np.cross(dv,[1.,0,0])); ou=ou if (ou[0]*m+ou[1]*(.3 if m else 1))>0 else -ou; M+=spikes([pts[i]],[ou+dv*.5],.050-.004*i,.0045,seed=i)
        bs=pts; c.mesh('crest_'+nm,M,lambda p,n,k,b=pts[1]:(mix(mix(cc[0],cc[1],np.clip(np.linalg.norm(p-b,axis=1)*4+.4*nz(p,40),0,1)),'#c8a838',step(.2,.5,nz(p,60,4))*.5)*(.7+.5*lum(photo(p,n,'horn',.12)))[:,None],.3),bones=['crest_'+nm,'crestt_'+nm],p=3,dens=1.3)
        e=pts[-1]; F_,E_=fish(e+A([0,.012,0]),(0,-1,.25),(0,.2,1),.20,head=True); c.mesh('bell_'+nm,F_,lambda p,n,k:(c_bone(p,n,3,'#c8bc90','#4a3a20'),.2),rigid='crestt_'+nm,dens=1.2); c.mesh('belleye_'+nm,E_,lambda p,n,k:(mix('#1a120a','#3a2a18',.5+nz(p,90)),.1),rigid='crestt_'+nm)
    armcomb(c,[.05,.08,.09,.085,.07,.05],cc,r=.0085,seed=5); tail(c,P,L=.34,r=.092,n=3,res=.007,sc=.012); claws(c,.026,.0062)
    # necklace of fish heads
    q=necklace(c,.012,.20,.17)
    c.mesh('neckcord',tube('x',q,.0055,6,cap=False),lambda p,n,k:(mix('#6a5230','#241a0e',.5+nz(p,90)),.15),bones=['chest'],p=4); FH,FE=Mesh(),Mesh()
    for i in (0,1,2,3,4,20,21,22,23): v=A(q[i]); o_=c.pts['N'](v); a_,b_=fish(v+o_*.030+A([0,-.080-.010*(i%2),.012]),(.10*(i%3-1),1.,-.25),o_+A([0,.0,.0]),.24+.05*(i%3==0),head=True); FH+=a_; FE+=b_
    c.mesh('fishheads',FH,fishpaint,rigid='chest',dens=1.); c.mesh('fisheyes',FE,fisheye,rigid='chest')
    # breeches of sacking, creel on a strap
    hy=c.h('hips')[1]; dress(c,'breeches',trunks(c,lambda p:hy+.01+.03*np.sin(p[:,0]*8),lambda p:np.where(p[:,0]>0,hy-.40,hy-.24)),off=.016,push=lambda p,n:.030*step(hy+.0,hy-.14,p[:,1])*step(hy-.42,hy-.2,p[:,1]),paint=lambda p,n,k:(mix(mix(photo(p,n,'cloth_sack',.30)*A([.92,.84,.66]),photo(p,n,'cloth_green',.25)*.9,step(.02,.04,noise3(np.round(p*[9,7,9])*3.3+7)-.15)),'#2c2412',np.clip(step(.05,.5,nz(p,8,4))*.55+.6*step(hy-.2,hy-.42,p[:,1]),0,.85)),.10),sub=0)
    cord(c,'belt',c.h('hips')+[0,.0,0],.022,.17,.006,['hips','spine'],r=.010)
    cr=c.at('spine',.75)+A([-.06,.02,-.235]); c.mesh('creel',lathe('x',[(.0,-.150),(.085,-.150),(.112,-.09),(.118,.0),(.100,.085),(.086,.120),(.096,.128),(.082,.126),(.070,.06),(.0,.05)],16).move(*cr),lambda p,n,k:(photo(p,n,'wicker',.16)*A([.85,.75,.6])*(.75+.25*np.sin(p[:,1]*330))[:,None],.12),rigid='spine',dens=1.1)
    FM,FY=Mesh(),Mesh()
    for i,(x,z,b,d) in enumerate([(-.03,.02,.3,(.2,-1,.1)),(.035,-.02,-.3,(-.35,-1,-.2)),(.0,-.04,.2,(.1,-1,-.45))]): a_,b_=fish(cr+A([x,.12,z])-unit(d)*.27,d,(i-1,.2,1),.36,bend=b); FM+=a_; FY+=b_
    c.mesh('creelfish',FM,fishpaint,rigid='spine'); c.mesh('creeleyes',FY,fisheye,rigid='spine'); st_=[]; tsf=trunksurf(c)
    for t in np.linspace(0,2*np.pi,28): v=cr*[1,1,0]+A([math.sin(t)*.22,.10+.23*math.sin(t)*1.0,.24*math.cos(t)-.02]); s_=tsf(v); st_.append(s_+c.pts['N'](s_)*.008 if math.cos(t)>-.62 else v*A([1,1,0])+A([0,0,cr[2]+.05]))
    c.mesh('strap',loft([(p_,unit(np.cross(st_[(i+1)%28]-st_[i-1],c.pts['N'](p_)))*.016,c.pts['N'](p_)*.004) for i,p_ in enumerate(st_)]+[(st_[0],unit(np.cross(st_[1]-st_[-2],c.pts['N'](st_[0])))*.016,c.pts['N'](st_[0])*.004)],6),lambda p,n,k:(c_leather(p,n,'#5a3e22','#1c120a'),.15),bones=['chest','spine'],p=4)
    # the slapping fish
    o,ax,f=c.grip('r'); ax=ax if ax[2]>0 else -ax; F_,E_=fish(o+ax*.42,-ax,f*-1.,.50,bend=.10); c.mesh('slapfish',F_,fishpaint,rigid='hand_r',dens=1.2); c.mesh('slapeye',E_,fisheye,rigid='hand_r')
    c.std_cuts(waist=True,hands=True); c.cut('tail','tail1',.5)
    st=dict(pose={'hips@':(0,-.10,.03),'spine':(-8,0,0),'neck':(-6,0,0),'head':(4,0,-9),'jaw':(9,0,0),'thigh_l':(0,14,0),'thigh_r':(0,-14,0)},arm_l=(6,34,40),arm_r=(26,20,48),breath=2.6,sway=8,twitch=1.,stride=.50,step=.86,lift=.13,waddle=13,bob=.05,swing=26,lean=-3,runlean=6,runstep=.5,look=1.8); biped_clips(c,**st); X=acts(c,st)
    X('atk1',1.15,.54,[(.40,{'hips@':(0,-.02,-.06),'spine':(-16,-34,0),'head':(0,26,14),'uparm_r':(-150,0,-30),'forearm_r':(-30,0,0),'jaw':(18,0,0)}),(.56,{'hips@':(0,-.12,.16),'spine':(26,34,0),'head':(-12,-20,-12),'uparm_r':(-40,0,26),'forearm_r':(10,0,0),'jaw':(26,0,0),'leg_l>':(0,0,.24)},'snap'),(.76,{'hips@':(0,-.12,.13),'spine':(28,46,0),'head':(-12,-20,12),'uparm_r':(-10,0,34),'jaw':(26,0,0),'leg_l>':(0,0,.24)})])
    X('atk2',1.30,.70,[(.25,{'hips@':(0,-.10,0),'spine':(4,24,0),'uparm_l':(30,0,30),'forearm_l':(-70,0,0),'head':(0,-10,0)}),(.52,{'spine':(-14,40,0),'uparm_l':(-140,0,40),'forearm_l':(-70,0,0),'head':(-4,-30,0),'jaw':(22,0,0)}),(.72,{'hips@':(0,-.06,.14),'spine':(22,-30,0),'uparm_l':(-80,0,-10),'forearm_l':(16,0,0),'head':(-12,20,0),'jaw':(28,0,0),'leg_r>':(0,0,.22)},'snap'),(.95,{'hips@':(0,-.06,.12),'spine':(24,-36,0),'uparm_l':(-30,0,-24),'head':(-12,20,16),'jaw':(28,0,0),'leg_r>':(0,0,.22)})],ev={'throw':.70})
    def gig(P,t,u): e=ease(t/.4)*(1-ease((t-2.8)/.5)); b=abs(wave(t*3.4)); P.move('hips',0,-.05*b*e,0); P.rot('chest',10*b*e); P.rot('head',-22*e+9*b*e,0,18*wave(t*.7)*e); P.rot('jaw',(16+12*b)*e); P.rot('uparm_l',10*b*e,0,0); P.rot('uparm_r',10*b*e,0,0)
    X('sig_giggle',3.3,None,[(.5,{'spine':(10,0,8),'uparm_l':(-36,0,-26),'forearm_l':(-46,0,0),'uparm_r':(-30,0,-30)}),(1.6,{'spine':(16,0,-8),'uparm_l':(-36,0,-26),'forearm_l':(-46,0,0),'uparm_r':(-70,0,-50)}),(2.6,{'spine':(-6,0,8),'uparm_l':(-30,0,-20),'forearm_l':(-40,0,0),'uparm_r':(-40,0,-30)})],ev={'voice':.3},after=gig); return c
ALL=[old_gregg,nancy_fingers,tomfool]
