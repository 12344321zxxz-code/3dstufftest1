"""Troglodytes (areas 16, 17 and the pink strangers). Book: reptilian humanoids, agile hands, long legs, short tail, spiky combs on head and arms, stinking oily skin that takes the colour of the wall behind it."""
from creatures.anim import *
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
    human(c,H=2.02,gender=1,age=.62,muscle=.95,weight=.80,hunch=30,neckf=30,armdown=52,elbow=20,stance=7,toeout=16,curl_l=.35,curl_r=1.,head=False,skin='old_lightskinned_male_diffuse',prop={'thigh':(1.10,.98),'shin':(1.22,1.0),'uparm':(1.10,1.12),'forearm':(1.16,1.22),'hand':1.28,'finger':(1.32,1.),'foot':1.40,'torso':(.96,1.12),'neck':(1.15,1.25)},
        face={'stomach/stomach-pregnant-incr':.6,'torso/torso-scale-horiz-incr':1.1,'torso/torso-muscle-pectoral-incr':1.,'neck/neck-scale-horiz-incr':1.,'armslegs/l-upperarm-muscle-incr':1.,'armslegs/r-upperarm-muscle-incr':1.,'torso/torso-muscle-dorsi-incr':1.,'armslegs/l-upperarm-shoulder-muscle-incr':1.,'armslegs/r-upperarm-shoulder-muscle-incr':1.},paint=None,skindetail=1.5)
    head,at,E=trog_head(c,L=1.12,W=1.22,jaw=1.3,eyes='l',teeth=30,dewlap=1.5,gape=.7,seed=5); k=c.H/1.85; hd=c.h('head')
    P=hide_paint(c,'#51465c','#94897a','#1b1720',stone=lambda p,n:step(.02,.16,-p[:,0]-.02)*step(1.12,1.30,p[:,1])*step(1.95,1.72,p[:,1])*.95,seed=3,extra=lambda p,n,q,r,g:(mix(r,'#7a3a40',step(.05,.018,np.linalg.norm(p-(hd+E*[-1,1,1]+[-.008,0,.012]),axis=1))*.8),g))
    c.parts[0]['paint']=P; c.part('head',head,at(-.16,-.17,-.20),at(.16,.24,.27),.0045,9000,P,bones=['head','neck','chest'],focus=[(at(0,.08,.09),.17*k,5)],dens=1.6,bump=lambda p:b_scales(p,.0085)*1.1)
    c.eye('l',.0268*k,iris='#d0a818',white='#b8a468',pupil='slit',psize=.42,isize=.95,glow=.25,look=(.72,.05,.7),pos=hd+E,veins=.8)
    # combs: skull to nape, and along both forearms
    pt=[at(0,.172,.050),at(0,.181,.020),at(0,.180,-.015),at(0,.166,-.050),at(0,.138,-.082),at(0,.098,-.106),at(0,.052,-.122),at(0,.004,-.136)]; dr=[(0,1,.35),(0,1,.12),(0,1,-.1),(0,1,-.4),(0,.8,-.7),(0,.6,-.9),(0,.4,-1),(0,.3,-1)]; comb(c,'comb',pt,dr,A([.07,.11,.145,.16,.15,.13,.10,.07])*k,['head','neck'],r=.0105,cols=('#7a4a4e','#241a26'),lean=(0,0,-.35),seed=4)
    for s,m in (('l',1),('r',-1)):
        a,b=c.h('forearm_'+s),c.h('hand_'+s); d=unit(b-a); o=unit(np.cross(d,[0,0,1])*m*1.+A([m*.5,-.1,-1.0])); o=unit(o-d*(o@d)); u=np.linspace(.02,.86,7); sf=A([c.pts['surf'](a+(b-a)*t+o*.05) for t in u]); comb(c,'armcomb_'+s,sf-o*.004,[o-d*.45]*7,A([.05,.075,.085,.08,.065,.05,.035])*k,['forearm_'+s],r=.008,cols=('#7a4a4e','#241a26'),seed=6+m)
    # short tail
    b0=c.h('hips')+A([0,.01,-.115]); T=[b0,b0+[0,-.11,-.10],b0+[0,-.235,-.15],b0+[0,-.36,-.155]]
    for i in range(3): c.bone(f'tail{i+1}','hips' if i==0 else f'tail{i}',T[i],T[i+1],[.075,.055,.032][i],spring=(.62,.35,.25))
    c.part('tail',lambda p:chain(p,[b0+[0,.03,.05]]+T,[.085,.074,.054,.034,.009],.03),b0+[-.14,-.42,-.30],b0+[.14,.16,.16],.008,900,P,bones=['hips','tail1','tail2','tail3'],bump=lambda p:b_scales(p,.014))
    # claws on hands and feet
    claws(c,.036,.0062)
    dress(c,'loin',lambda p,n,w:np.minimum(np.minimum(c.h('hips')[1]+.055+.02*np.sin(p[:,0]*22)-p[:,1],p[:,1]-(c.h('hips')[1]-.20+.05*noise3(p*18))),(w(['hips','thigh_l','thigh_r','spine'])-.5)*.1),off=.020,push=lambda p,n:.012*np.clip(c.h('hips')[1]-p[:,1],0,1)*4,paint=lambda p,n,k_:(mix(tint(photo(p,n,'leather_old',.34),'#4a3626',.55),photo(p,n,'fish_scale',.16)*A([.55,.55,.5]),step(-.05,.15,nz(p,6,3))),.35))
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
ALL=[old_gregg]
