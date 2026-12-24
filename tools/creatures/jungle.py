"""The black jungle (area 29): 24 evil tree babies.
Facts of the book: cute, chubby, happy; glowing yellow eyes; vicious needle fangs; 4 hp, bite; they climb, peek down from the tree tops, leap, and guard a chalice.
Ours: wooden dolls that the black trees grow like fruit: pale young wood on face and belly, the old black bark still on the back and the limbs, moss, black leaves, twig fingers, a stalk or a cap where hair would be. Plants, never infants.
One body in one skin for each (one field, one part), one table row each."""
from creatures.roots import *
S_=lambda *a:step(*a)
def baby(num,name,note,**o):
    g=lambda k,d:o.get(k,d); id=f'baby_{num:02d}'; Hh=g('H',.56); hw,hh,hd=g('head',(.138,.126,.124)); r=np.random.default_rng(num*7); sd0=num*1.7
    c=Creature(id,name,'babies','a29',4,gore='root',tex=512,note=note,weapon='needle fangs',mass=9); T=g('torso',.165); ar=g('arm',1.); th_=g('limb',1.); be=g('belly',1.)
    doll_bones(c,Hh,hh*1.92,T,.004,.066*g('wide',1.),.050*g('wide',1.),(.088*ar,.080*ar,.046),.030,.070,lean=g('lean',4),down=g('down',42),fwd=14,elbow=26,stance=g('stance',9),toeout=20,r=1.1,ra=1.2*th_,rl=1.1*th_)
    hc=c.h('head')+A([0,hh*.92,.012]); ex,ey,er=g('eye',(.056,.006,.029)); my,mw,mc,mo=g('mouth',(-.058,.066,5.,.020)); ez=hd*math.sqrt(max(.1,1-(ex/hw)**2-(ey/hh)**2))-er*g('sunk',.45); E=A([ex,ey,ez]); er2=g('eye_r',er); mz=hd*math.sqrt(max(.1,1-(my/hh)**2))+.004
    c.face(eye=tuple(hc+E-c.h('head')),jaw=((0,hh*.92+my+.03,-.02),(0,hh*.92+my-.03,.10)),mouth=(0,hh*.92+my+.002,mz),soft=.012)
    B={n:(c.h(n),c.t(n)) for n in [b['n'] for b in c.bones]}; hy=c.h('hips')[1]; ch=c.at('chest',.5); bell=A([0,hy+T*.36,.012+.010*be]); wd=g('wide',1.)
    LU=lambda x:my+mc*x*x+g('skew',0.)*x; cro=g('crease',1.)
    def cave(a): x=a[:,0]; u=np.clip(1-(x/mw)**2,0,1)**.55; yc=LU(x); return np.maximum(np.maximum(np.maximum(a[:,1]-yc-mo*u,yc-mo*1.05*u-a[:,1]),np.abs(x)-mw)*.8,(mz-.052-1.5*x*x)-a[:,2])
    def headf(p):
        a=p-hc; q=sym(a); d=ell(a,(0,0,0),(hw,hh,hd)); d=smin(d,ell(q,(.072*hw/.138,my+.018,.062*hd/.124),(.056*g('cheek',1.),.046*g('cheek',1.),.052)),.026); d=smin(d,ell(a,(0,my-.042,.070),(.040*g('chin',1.),.026,.034)),.022)      # skull, balled cheeks, chin
        bt=g('brow',.0); d=smin(d,chain(q,[(.018,ey+er*1.25+bt*.010,hd*.93),(ex,ey+er*1.55,ez+er*.80),(ex+er*1.35,ey+er*1.05-bt*.014,ez+er*.15)],[.007,.0125,.007],.01),.014)
        no=g('nose','knot')
        if no=='knot': d=smin(d,ell(a,(0,ey-.022,hd*.99),(.013,.012,.014)),.012)
        elif no=='twig': d=smin(d,chain(a,[(0,ey-.016,hd*.95),(.002,ey-.022,hd+.035),(.006,ey-.014,hd+.075)],[.012,.0085,.005],.006),.010)
        elif no=='hook': d=smin(d,chain(a,[(0,ey-.004,hd*.97),(0,ey-.016,hd+.022),(0,ey-.036,hd+.020)],[.010,.013,.006],.006),.012)
        elif no=='hole': d=smax(d,-ell(q,(.008,ey-.024,hd*1.0),(.005,.007,.010)),.004)
        rl=q-E; e=np.linalg.norm(rl,axis=1); d=smax(d,-ell(q,E+[0,0,er*.5],(er*1.30,er*1.24,er*1.25)),.010)                                                              # sockets, lids: the lower ones pushed up by the grin
        lu=np.where(a[:,0]>0,g('lid_l',g('lid',.45)),g('lid_r',g('lid',.45))); sl=g('slant',.25); d=smin(d,smax(np.abs(e-er*1.15)-er*.14,lu*er+sl*rl[:,0]-rl[:,1],.003),.006); d=smin(d,smax(np.abs(e-er*1.15)-er*.14,rl[:,1]+er*(g('low',.42)+8*(rl[:,0])**2/er),.003),.006)
        for x in g('blind',()): d=smin(d,smax(ell(a,E*[x,1,1],(er*1.2,er*1.1,er*.9)),np.abs(a[:,1]-ey)*0-.5,.001),.008); d=smax(d,-cap(a,E*[x,1,1]+[-er*.8,0,er],E*[x,1,1]+[er*.8,-.004,er],.0035),.004)
        cv=cave(a); x=a[:,0]; lip=np.exp(-((cv-.007)/.006)**2)*(a[:,2]>.03); d=d-.0050*lip; d=smax(d,-cv,.005); return d
    def limbs(p):
        q=sym(p); d=1e9; f=lambda a_,b_,r1,r2:cap(q,a_,b_,r1*th_,r2*th_); (S,E_),(_,W),(_,HT)=B['uparm_l'],B['forearm_l'],B['hand_l']; (Hq,K),(_,An),(_,To)=B['thigh_l'],B['shin_l'],B['foot_l']; m=E_*.5+W*.5
        d=smin(f(S,S*.45+E_*.55,.026,.029),f(E_*.75+S*.25,W,.025,.017),.010*cro); d=smin(d,ell(q,W*.55+HT*.45,(.019*th_,.017*th_,.021*th_)),.010)
        l=smin(f(Hq,Hq*.4+K*.6,.040,.035),f(K*.9+Hq*.1,An,.032,.024),.012*cro); l=smin(l,cap(q,An+[0,-.004,-.012],To+[0,-.004,0],.024*th_,.018*th_),.012); return smin(d,l,.02)
    def barkm(p):
        """where the old bark still sits: back, crown of the head, outside of the limbs"""
        a=p-hc; n=noise3(p*17+sd0)*.030+noise3(p*46+sd0)*.012; hd_=step(.0,.012,-a[:,2]-.020+n*1.5+g('bark',0.)*.05+.35*np.maximum(a[:,1]-hh*.45,0)); bo=step(.0,.012,-(p[:,2]-.012)+n*1.4+.55*np.maximum(np.abs(p[:,0])-.070*wd,0)+g('bark',0.)*.04); return np.where(p[:,1]>c.h('head')[1]+.012,hd_,bo)
    def grain(p):
        a=p-hc; q=sym(a); w1=np.hypot(q[:,0]-ex,(a[:,1]-ey)*1.1); w2=np.hypot(a[:,0]*.7,a[:,1]-my); t=step(-.015,.015,w1-w2); an=np.where(t<.5,np.arctan2(a[:,1]-ey,q[:,0]-ex)*.045,np.arctan2(a[:,1]-my,a[:,0])*.05); h=p[:,1]>c.h('head')[1]; b=p-bell; rb=np.hypot(b[:,0],b[:,1]+.02)
        return np.where(h,w1*(1-t)+w2*t,rb)/.105+.16*noise3(p*16+sd0),np.where(h,an,np.arctan2(b[:,1]+.02,b[:,0])*.05)/.10
    def sdf(p):
        d=smin(ell(p,bell,(.074*be*wd,.080*be,.066*be)),ell(p,ch+[0,-.006,.0],(.066*wd,.056,.054)),.03); d=smin(d,limbs(p),.016); d=smax(d,-ell(p,bell+[0,-.012,.066*be+.002],(.007,.008,.009)),.006); h=headf(p); d=smin(d,h,.016*cro)
        for f_,bb in EX: d=smin(d,f_(p),bb)
        j=np.abs(d)<.02
        if j.any(): q=p[j]; m=barkm(q); bk=rel('bark_oak',np.arctan2(q[:,0],q[:,2]-.0)*.45+sd0,q[:,1]/.26+sd0,2.6); gr=rel('root_bark',*grain(q),2.8); keep=step(er*1.05,er*1.6,np.linalg.norm(sym(q-hc)-E,axis=1))*step(.002,.012,cave(q-hc)); d[j]-=(m*(.0042+.0060*(bk-1))+(1-m)*.0022*(gr-1))*keep
        a=p-hc
        for x in EYS: d=np.maximum(d,-(np.linalg.norm(a-E*[x,1,1],axis=1)-(er if x>0 else er2)*.985))
        return np.maximum(d,-p[:,1]+.001)
    EYS=[x for x in (1,-1) if x not in g('blind',())]; EX=[]
    pale,mid,dark=g('pale','#b8a184'),g('mid','#7c6248'),g('dark','#4a4038'); blush=g('blush','#8a3c28'); moss=g('moss',0.); mc_=A(g('mosscol',(.55,.66,.32)))
    def skin_(p,n,k):
        a=p-hc; q=sym(a); hq=p[:,1]>c.h('head')[1]; m=barkm(p); u,v=grain(p); fb=ph2('root_bark',u,v); fl=lum(fb)/_m('root_bark'); bp=lum(photo(p,n,'bark_pale',.24)); bp=bp/bp.mean()
        w=mix(pale,mid,np.clip(.36+1.2*nz(p,13,num)+.35*step(.2,-.6,k.cav),0,1))*(np.clip(.46+.30*fl+.26*bp,.25,1.4))[:,None]; w=mix(w,'#d8c8a8',np.clip(k.cav,0,1)*.35); bk=mix(ph2('bark_oak',np.arctan2(p[:,0],p[:,2])*.45+sd0,p[:,1]/.26+sd0),photo(p,n,'bark_black',.22),g('black',.35)); bk=bk/lum(bk).mean()*lum(col(dark)[None])*np.array(1.); bk=mix(bk,tint(bk,dark,1.),.6); bk=mix(bk,'#8c8a84',np.clip(k.cav,0,1)*.35)
        c_=mix(w,bk,m); c_=mix(c_,'#0c0705',step(-.05,-.75,k.cav)*.8); e=np.linalg.norm(q-E,axis=1)/er; c_=mix(c_,'#2c120c',step(1.75,1.05,e)*hq*.78); ck=np.linalg.norm((q-[.074*hw/.138,my+.026,.100])/[1.2,1,1.4],axis=1); c_=mix(c_,blush,np.exp(-(ck/.030)**2)*.62*hq*(1-m)); c_=mix(c_,blush,np.exp(-(np.linalg.norm(a-[0,ey-.022,hd],axis=1)/.018)**2)*.5)
        kn=step(.010,.004,np.linalg.norm(p-bell-[0,-.012,.066*be],axis=1)); c_=mix(c_,'#1a0c08',kn*.8)
        mp=photo(p,n,'moss',.10); ml=lum(mp)/_m('moss'); ms=step(.06,.40,nz(p,14,num+3)+.40*n[:,1]+moss-.18-.35*(1-m)+.25*step(-.2,-.7,k.cav))*step(1.2,1.7,np.where(hq,e,9.)); cv=cave(a); ins=step(.004,.0005,cv)*step(mz+.004,mz-.010,a[:,2]+1.5*a[:,0]**2)*hq; ms=ms*(1-ins)*step(.004,.014,np.where(hq,cv,9)); c_=mix(c_,mp*mc_,ms*np.clip(.35+.65*ml,0,1))
        dp=np.clip((mz-.008-a[:,2])/.045,0,1); c_=mix(c_,ramp(dp,'#6a1c18','#3a0c12','#120406')*(.7+.3*np.sin(a[:,2]*500))[:,None],ins); lp=step(.009,.001,np.abs(cv))*(1-ins)*hq*(a[:,2]>.03); c_=mix(c_,'#4a1410',lp*.65); dt=step(.055,.0,p[:,1])*.6; c_=mix(c_,photo(p,n,'soil_black',.2),dt)
        for f_ in PX: c_=f_(p,n,k,c_)
        return c_,.10+.45*ins+.22*lp+.10*step(1.5,1.1,e)*hq
    PX=[]; _m=lambda nm:_mean_(nm); HAIR[g('hair','leaves')](c,g,hc,(hw,hh,hd),r,EX,PX); 
    for f_ in g('more',()): MORE[f_](c,g,hc,(hw,hh,hd),r,EX,PX,E,er,my,mw,mz,bell,be)
    lo=A([-.30,-.005,-.24]); hi=A([.30,c.H+.10,.26]); c.part('body',sdf,lo,hi,.0052,g('tris',2500),skin_,focus=[(hc+E,er*1.7,7),(hc+E*[-1,1,1],er*1.7,7),(hc+[0,my,mz],mw*1.25,7),(hc+[0,0,hd*.6],.10,3)],dens=1.,p=4,bump=lambda p:.0005*nz(p,140))
    for x in EYS:
        s='l' if x>0 else 'r'; R_=er if x>0 else er2; c.eye(s,R_,iris=g('iris','#ffd21c'),white=g('iris','#ffd21c'),pupil=g('pupil','round'),psize=g('psize',.26),isize=1.25,glow=.95,look=(g('lookx',0.),.04,1),veins=0,pos=hc+E*[x,1,1],tris=70); P0_=c.parts[-1]['paint']; e0=hc+E*[x,1,1]
        def ep(p,n,k,P0_=P0_,e0=e0,R_=R_): rgb,g_,em=P0_(p,n,k); q=(p-e0)/R_; rm_=np.hypot(q[:,0],q[:,1]); rgb=mix(rgb,'#c04a08',step(.45,.95,rm_)*.75); sh=step(.35,.80,q[:,1]); return rgb*(1-.55*sh)[:,None],g_,em*(1-.6*sh)*(1-.3*step(.5,1.,rm_))
        c.parts[-1]['paint']=ep
    # needle fangs along both lips
    N={'u':Mesh(),'l':Mesh()}; nt=g('teeth',9)
    for w,sg in (('u',1),('l',-1)):
        for i in range(nt if w=='u' else nt-1):
            x=((i+.5)/(nt if w=='u' else nt-1)*2-1)*mw*.88; u=max(0,1-(x/mw)**2)**.55; y=LU(A([x]))[0]+sg*mo*u; L=g('fang',.021)*r.uniform(.65,1.15)*(1.45 if w=='u' and i in (nt//2-2,nt//2+2) else 1)*(.55+.45*u); z=mz-1.7*x*x-.003; N[w]+=tube('x',[hc+[x,y+sg*.007,z-.006],hc+[x,y,z],hc+[x*.98+r.normal(0,.001),y-sg*L,z-.002]],[.0036,.0034,.0003],4,cap=False)
    tp=lambda p,n,k:(mix('#d8cc9c','#5a3a18',np.clip(.25+.8*nz(p,110,num),0,1)),.55)
    for w in 'ul': c.mesh('fangs_'+w,N[w],tp,rigid='head' if w=='u' else 'jaw',dens=1.)
    # twig fingers and rootlet toes, the same bark as the limbs
    tw=lambda p,n,k:(photo(p,n,'bark_oak',.12)*mix(dark,mid,.35)*2.1,.10)
    for s,m in (('l',1),('r',-1)):
        a,b=c.h('hand_'+s),c.t('hand_'+s); d=unit(b-a); x=unit(np.cross(d,[0,0,1])); y=np.cross(x,d); M=Mesh(); cu=g('curl',.35)*(1.6 if s=='r' and g('hold',None) else 1); o_=a*.45+b*.55
        for j,(t,L) in enumerate(((-.9,.036),(-.30,.047),(.30,.046),(.85,.036))): e=unit(d*1.+x*t*.62); q1=o_+x*t*.012*th_; M+=tube('x',[q1-e*.010,q1+e*L*.42+y*0,q1+e*L*.80-y*L*cu*.45*(-1),q1+e*L*1.12-y*L*cu*(-1.1)],[.0072,.0058,.0050,.0008],5,cap=False)
        c.mesh('fingers_'+s,M,tw,rigid='hand_'+s,dens=.9); F=Mesh(); a,b=c.h('foot_'+s),c.t('foot_'+s); d=unit((b-a)*[1,0,1]); x=A([d[2],0,-d[0]])
        for t,L in ((-.8,.024),(0,.030),(.8,.024)): q1=A([b[0],.012,b[2]])+x*t*.013*th_; e=unit(d+x*t*.5); F+=tube('x',[q1-e*.010,q1+e*L*.55+[0,.004,0],q1+e*L*1.1-[0,.008,0]],[.0090,.0070,.0010],5,cap=False)
        c.mesh('toes_'+s,F,tw,rigid='foot_'+s,dens=.8)
    if g('hold',None): HOLD[g('hold',None)](c,r)
    c.std_cuts(waist=True,hands=False); mood(c,num,g); return c
def _mean_(n): from creatures.roots import _mean; return _mean(n)
# ------------------------------------------------------------- what grows on the head
def leafp(a='#26343a',b='#5a3a62',sz=.10):
    def f(p,n,k): t=ph2('leaf_black',p[:,0]/sz+p[:,2]/sz,p[:,1]/sz); l=lum(t)/_mean_('leaf_black'); return mix(a,b,np.clip(.45+1.3*nz(p,18),0,1))*np.clip(.35+.75*l,.2,1.8)[:,None],.20
    return f
def twig(o,d,L,r0,seed,kids=2,seg=5):
    r=np.random.default_rng(seed); d=unit(d); s=unit(np.cross(d,[.3,.2,1])); q=[A(o)-d*.012,A(o)+d*L*.35+s*L*.06,A(o)+d*L*.7-s*L*.05,A(o)+d*L]; m=tube('x',q,[r0,r0*.85,r0*.6,r0*.12],seg,cap=False); E=[(q[3],d)]
    for i in range(kids): f=.35+.35*i; e=unit(d+s*(1 if i%2 else -1)*r.uniform(.7,1.1)+r.normal(0,.2,3)); b=A(o)+d*L*f; m+=tube('x',[b,b+e*L*.22,b+unit(e+d)*L*.42],[r0*.6,r0*.45,r0*.08],4,cap=False); E.append((b+unit(e+d)*L*.42,e))
    return m,E
barkp=lambda t='#5a4a3c':lambda p,n,k:(tint(photo(p,n,'bark_oak',.13),t,.6)*np.clip(1+.5*k.cav,.3,1.2)[:,None],.08)
def shell(hc,h,az,el): a,e=math.radians(az),math.radians(el); u=A([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]); q=u*A(h); return hc+q,unit(u/A(h))
def H_leaves(c,g,hc,h,r,EX,PX,rows=((78,5,.075),(52,9,.085),(28,8,.075)),lay=.35):
    M=Mesh(); cen=hc
    for el,n,L in rows:
        for i in range(n):
            az=(i+r.random()*.5)*360/n+el; 
            if el<40 and abs((az+180)%360-180)<62: continue
            o,nn=shell(hc,h,az,el); out=unit(nn*lay+unit(A([nn[0],-.25 if el<60 else .3,nn[2]+1e-3]))); leaf(M,o-nn*.004,out,nn,L*r.uniform(.85,1.2),L*.62,.28)
    b=c.bone('hair','head',hc+[0,h[1]*.8,0],hc+[0,h[1]*1.5,0],.04,spring=(.7,.4,.1),skin=False); c.mesh('hair',M,leafp(*g('leafcol',('#26343a','#5a3a62'))),bones=['head','hair'],p=2.5,crease=20,dens=.8)
def H_moss(c,g,hc,h,r,EX,PX):
    EX.append((lambda p:np.maximum(ell(p,hc+[0,.012,-.010],(h[0]+.012,h[1]+.012,h[2]+.008))-.010*(1-worley(p*46)[0])-.004*noise3(p*90),-(p[:,1]-hc[1]-h[1]*(.42+.30*np.cos((p[:,0]-hc[0])*26)*(p[:,2]>0)-.8*(p[:,2]<-.02)))),.006)); q_=lambda p:(ell(p,hc+[0,.012,-.010],(h[0]+.010,h[1]+.010,h[2]+.006))>-.012)&(p[:,1]>hc[1]+h[1]*(.40+.30*np.cos((p[:,0]-hc[0])*26)*(p[:,2]>0)-.8*(p[:,2]<-.02)))
    PX.append(lambda p,n,k,c_:np.where(q_(p)[:,None],photo(p,n,'moss',.11)*A(g('mosscol',(.55,.66,.32)))*np.clip(1.15+.7*k.cav,.25,1.4)[:,None],c_)); M=Mesh()
    for i in range(5): o,nn=shell(hc,h,r.uniform(-60,60),r.uniform(58,85)); M+=tube('x',[o,o+nn*.022,o+nn*.034+[r.normal(0,.006),0,0]],[.0012,.0010,.0030],4)
    c.mesh('spores',M,lambda p,n,k:(mix('#5c7a2c','#c8a040',step(.02,.03,p[:,1]-hc[1]-h[1])),.2),rigid='head',dens=.7)
def H_twigs(c,g,hc,h,r,EX,PX,ps=((38,62,.115),(-34,58,.135),(170,66,.09))):
    M,L=Mesh(),Mesh()
    for i,(az,el,Ln) in enumerate(ps):
        o,nn=shell(hc,h,az,el); m,E=twig(o,nn+A([0,.5,0]),Ln,.0095,int(r.integers(999))); M+=m
        for q,d in E: leaf(L,q,d+r.normal(0,.3,3),[0,1,.4],r.uniform(.035,.055),.026,.3)
    c.mesh('twigs',M,barkp(g('dark','#4a4038')),rigid='head',dens=.8); c.mesh('twigleaves',L,leafp(*g('leafcol',('#26343a','#5a3a62'))),rigid='head',crease=20,dens=.8)
def H_cap(c,g,hc,h,r,EX,PX):
    a,b,sp=g('capcol',('#6a1c18','#3a1010','#c8b890')); o=hc+[.006,h[1]*.62,-.012]; R=h[0]*g('capr',1.28); P=[(0,.012),(R*.55,.004),(R*.96,-.022),(R,-.012),(R*.90,.026),(R*.62,.062),(R*.28,.084),(0,.088)]; m=lathe('x',P,16,cap=False).map(lambda v:(v*(1+.05*noise3(v*30+3))[:,None])@R3(-9,0,7).T+o); 
    def pc(p,n,k):
        q=p-o; rr=np.hypot(q[:,0],q[:,2])/R; g_=photo(p,n,'mushroom_stem',.1)*A([.62,.5,.42])*(.6+.4*np.sin(np.arctan2(q[:,0],q[:,2])*50))[:,None]; t=mix(a,b,np.clip(.4+1.4*nz(p,20)+3*(rr-.75),0,1))*(.55+.5*lum(photo(p,n,'mushroom_cap',.13))/_mean_('mushroom_cap'))[:,None]; t=mix(t,sp,step(.34,.28,worley(p*34)[0]+.08*nz(p,60))*.85); return np.where((n[:,1]<-.05)[:,None],g_,t),.24
    c.mesh('cap',m,pc,rigid='head',dens=1.,crease=60)
def H_acorn(c,g,hc,h,r,EX,PX):
    o=hc+[0,h[1]*.36,-.010]; R=h[0]*1.10; P=[(R*.99,-.012),(R*1.10,.006),(R*1.02,.045),(R*.70,.082),(R*.25,.100),(.014,.104),(.011,.135),(.0,.140)]; ro=R3(-6,0,-5); m=lathe('x',P,16,cap=False).map(lambda v:v@ro.T+o); c.mesh('cup',m,lambda p,n,k:(lambda q:(photo(p,n,'root_bark',.14)*A([.95,.72,.50])*np.clip(.45+1.0*worley(np.stack([np.arctan2(q[:,0],q[:,2])*4.5,q[:,1]*46,q[:,1]*0],1))[0],.3,1.25)[:,None],.10))(p-o),rigid='head',crease=60)
def H_dreads(c,g,hc,h,r,EX,PX):
    M=Mesh(); b=[c.bone('dr_'+s,'head',hc+A([m*h[0]*.8,h[1]*.3,-.02]),hc+A([m*h[0]*1.25,-h[1]*.9,-.02]),.04,spring=(.35,.3,.9),skin=False) and 'dr_'+s for s,m in (('l',1),('r',-1))]
    for i in range(22):
        az=r.uniform(60,300) if i>4 else r.uniform(-50,50); el=r.uniform(38,80); o,nn=shell(hc,h,az,el); L=r.uniform(.11,.19) if i>4 else .06; s=unit(A([nn[0],0,nn[2]])); M+=tube('x',[o-nn*.008,o+nn*.018+s*.012,o+s*.040-[0,L*.45,0],o+s*r.uniform(.028,.050)-[0,L,0]],[.0085,.0080,.0062,.001],5,cap=False)
    c.mesh('dreads',M,barkp(g('dreadcol','#4c3a2c')),bones=['head','dr_l','dr_r'],p=3,dens=.8)
def H_thorns(c,g,hc,h,r,EX,PX):
    M=Mesh()
    for j,az0 in enumerate((0,34,-34)):
        for i,el in enumerate((48,68,90,112,134,152)): o,nn=shell(hc,h,az0*(1 if el<90 else 1)+0,el) if el<=90 else shell(hc,h,180-az0,180-el); L=(.030,.050,.060,.055,.045,.03)[i]*(1 if j==0 else .7); M+=tube('x',[o-nn*.008,o+nn*L*.5,o+nn*L+[0,.0,-L*.4]],[.0115,.0070,.0006],5,cap=False)
    c.mesh('thorns',M,lambda p,n,k:(mix(photo(p,n,'bark_black',.1)*1.4,'#8a5a3a',step(.02,.05,np.linalg.norm((p-hc)/A(h),axis=1)-1.18)*.6),.16),rigid='head',dens=.8)
def H_bud(c,g,hc,h,r,EX,PX):
    a,b=g('budcol',('#6a2448','#1c0c1e')); M=Mesh(); o=hc+[0,h[1]*.93,-.01]; up=unit((.15,1,-.05)); c.bone('bud','head',o,o+up*.10,.03,spring=(.6,.35,.2),skin=False)
    for k_,(n,L,sp) in enumerate(((5,.105,.28),(5,.085,.75))):
        for i in range(n): t=i*2*np.pi/n+k_*.6; d=A([math.cos(t),0,math.sin(t)]); leaf(M,o+d*.010,up+d*sp,-d+up*.3,L,.060,-.35)
    c.mesh('bud',M,lambda p,n,k:((lambda u:mix(b,a,np.clip(u,0,1))*(.75+.35*np.sin(np.arctan2(p[:,0]-o[0],p[:,2]-o[2])*30))[:,None])(((p-o)@up)/.09+.3*nz(p,30)),.22),bones=['bud'],crease=25); H_leaves(c,g,hc,h,r,EX,PX,((62,8,.065),(36,8,.055)),.5)
def H_sprout(c,g,hc,h,r,EX,PX):
    o=hc+[0,h[1]*.95,0]; t=o+[.012,.085,-.010]; c.bone('sprout','head',o,t,.02,spring=(.4,.25,.2),skin=False); L=Mesh(); leaf(L,t,(1,.35,.2),(-.3,1,.1),.085,.050,.3); leaf(L,t,(-1,.5,.1),(.3,1,.1),.070,.042,.3); leaf(L,o+[.004,.045,0],(-.6,.4,.8),(0,1,-.2),.04,.026,.3); c.mesh('stalk',tube('x',[o-[0,.01,0],o+[-.006,.04,0],t],[.0095,.0055,.0038],6),barkp('#4c4a2c'),bones=['head','sprout'],p=2); c.mesh('sproutleaves',L,leafp(*g('leafcol',('#2c4420','#5c6a2c'))),bones=['sprout'],crease=20)
def H_bald(c,g,hc,h,r,EX,PX):
    EX.append((lambda p:np.maximum(ell(p,hc,A(h)+.004),.5),.01)); M=Mesh()
    for az,el,R in ((62,30,.040),(66,6,.030),(-70,48,.034)): o,nn=shell(hc,h,az,el); M+=lathe('x',[(0,-.006),(R*.8,-.004),(R,.002),(R*.7,.008),(0,.011)],10,cap=False).move(*(o+nn*R*.35))
    c.mesh('shelf',M,lambda p,n,k:(ramp(np.clip(np.linalg.norm((p-hc)/A(h),axis=1)*2.2-2.1+.3*nz(p,40),0,1),'#4a2c18','#9a6a34','#d8c898')*(.7+.3*np.sin(np.linalg.norm(p-hc,axis=1)*900))[:,None],.12),rigid='head')
def H_fern(c,g,hc,h,r,EX,PX):
    M=Mesh(); S=Mesh(); c.bone('fern','head',hc+[0,h[1]*.8,-.02],hc+[0,h[1]*1.6,-.06],.05,spring=(.5,.35,.2),skin=False)
    for i in range(8):
        az=i*45+r.uniform(-9,9); d=A([math.sin(math.radians(az)),0,math.cos(math.radians(az))]); L=.15 if abs((az+180)%360-180)>50 else .09; o=hc+[0,h[1]*.93,-.008]; q=[o+d*L*t+A([0,1.25*L*t*(1-t*.95),0]) for t in np.linspace(0,1,7)]; S+=tube('x',[q[0],q[3],q[6]],[.004,.003,.001],3,cap=False); x=unit(np.cross(d,[0,1,0]))
        for j in range(1,7):
            for m in (1,-1): leaf(M,q[j],x*m+d*.55,(0,1,0),.040*(1.05-j*.12),.016,.3,two=False)
        leaf(M,q[6],q[6]-q[5],(0,1,0),.03,.014,.3,two=False)
    M2=Mesh(); [M2.add('x',v,np.vstack([f,f[:,::-1]]),u) for v,f,u in M.parts.values()]; c.mesh('fern',M2,leafp(*g('leafcol',('#1c2a2c','#3a4a3a'))),bones=['head','fern'],p=2.5,crease=20,dens=.7); c.mesh('fernstalks',S,barkp('#3a3024'),bones=['head','fern'],p=2.5,dens=.6)
HAIR=dict(leaves=H_leaves,moss=H_moss,twigs=H_twigs,cap=H_cap,acorn=H_acorn,dreads=H_dreads,thorns=H_thorns,bud=H_bud,sprout=H_sprout,bald=H_bald,fern=H_fern)
# ------------------------------------------------------------- scars, ears, necklaces
def M_ears(c,g,hc,h,r,EX,PX,*a):
    M=Mesh()
    for m in (1,-1): o=hc+A([m*h[0]*.95,.012,-.005]); leaf(M,o-[m*.006,0,0],(m*1.,.45,-.25),(0,.35,1),.080,.050,.15); 
    c.mesh('ears',M,leafp(*g('leafcol',('#26343a','#5a3a62'))),rigid='head',crease=20)
def M_shoulders(c,g,hc,h,r,EX,PX,*a):
    M=Mesh()
    for s,m in (('l',1),('r',-1)):
        o=c.h('uparm_'+s)
        for i in range(4): t=-60+i*40; leaf(M,o+[m*.004,.020,0],(m*.9,.10,math.sin(math.radians(t))),(m*.3,1,0),.062,.036,.35)
    c.mesh('ruff',M,leafp(*g('leafcol',('#26343a','#5a3a62'))),bones=['chest','uparm_l','uparm_r'],p=3,crease=20,dens=.8)
def M_skirt(c,g,hc,h,r,EX,PX,E,er,my,mw,mz,bell,be):
    M=Mesh(); y=c.h('hips')[1]+.006
    for i in range(11): t=i*2*np.pi/11; d=A([math.sin(t),0,math.cos(t)]); leaf(M,A([d[0]*.066*be,y+.008,d[2]*.060*be+.008]),d*.55+A([0,-1,0]),d,.078,.046,.1)
    c.mesh('skirt',M,leafp(*g('leafcol',('#26343a','#5a3a62'))),bones=['hips','thigh_l','thigh_r'],p=2.5,crease=20,dens=.8)
def M_crack(c,g,hc,h,r,EX,PX,*a):
    q=[(.012,h[1]*.99,h[2]*.35),(.030,h[1]*.78,h[2]*.72),(.018,h[1]*.55,h[2]*.86),(.034,h[1]*.34,h[2]*.92)]; f=lambda p:chain(p-hc,q,[.006,.0075,.006,.002],.004); EX.append((lambda p:p[:,0]*0+9.,.001)); PX.append(lambda p,n,k,c_:mix(mix(c_,'#c89a5a',step(.014,.004,f(p))*.7),'#7a1c08',step(.003,-.002,f(p))))
def M_third(c,g,hc,h,r,EX,PX,E,er,*a):
    o=hc+A([0,h[1]*.62,h[2]*.74]); c.eye('l',er*.62,iris='#ffd21c',white='#ffd21c',pupil='slit',psize=.3,isize=1.2,glow=.95,pos=o,name='eye_3',bone='head',tris=50,veins=0); EX.append((lambda p:np.maximum(np.abs(np.linalg.norm(p-o,axis=1)-er*.74)-er*.12,-(np.abs(p[:,0]-o[0])-er*.10-2.0*np.maximum(0,er*.55-np.abs(p[:,1]-o[1]))*.35)),.005))
def M_wax(c,g,hc,h,r,EX,PX,*a): PX.append(lambda p,n,k,c_:mix(c_,photo(p,n,'wax_red',.09)*A([.72,.5,.5]),step(.02,.06,noise3(np.stack([(p[:,0]-hc[0])*60,p[:,1]*7,p[:,2]*9],1))+.9*(p[:,1]-hc[1]-h[1]*.60)/h[1])*(p[:,1]>hc[1])*.9))
def M_neck(c,g,hc,h,r,EX,PX,*a):
    y=c.h('neck')[1]-.012; Q=[A([math.sin(t)*.070,y-.030*max(0,math.cos(t)),math.cos(t)*.060+.012]) for t in np.linspace(-2.6,2.6,17)]; c.mesh('string',tube('x',Q,.0028,3),lambda p,n,k:(photo(p,n,'rope',.05)*.7,.08),rigid='chest',dens=.6); M=Mesh(); kd=g('neck','teeth')
    for i in range(3,14):
        q=Q[i]; f=unit(A([q[0],0,q[2]])); 
        if kd=='teeth' and i%2: M+=tube('x',[q+f*.004,q+f*.007-[0,.012,0],q+f*.004-[0,.027,0]],[.0060,.0055,.0008],4,cap=False)
        if kd=='coins' and i in(5,8,11): M+=lathe('x',[(0,-.0015),(.016,-.0015),(.016,.0015),(0,.0015)],10,cap=False).rot(90).move(*(q+f*.008-[0,.014,0]))
        if kd=='bell' and i==8: M+=lathe('x',[(.020,0),(.018,.004),(.013,.016),(.009,.026),(0,.030)],10,cap=False).move(*(q+f*.012-[0,.034,0]))
    c.mesh('charms',M,(lambda p,n,k:(c_bone(p,n,3),.35)) if kd=='teeth' else (lambda p,n,k:(photo(p,n,'gold' if kd=='coins' else 'brass',.08)*mix('#ffffff','#7a6a50',.5+nz(p,60)),.42)),rigid='chest')
MORE=dict(ears=M_ears,shoulders=M_shoulders,skirt=M_skirt,crack=M_crack,third=M_third,wax=M_wax,neck=M_neck)
# ------------------------------------------------------------- treasures in the right fist
def _at(c): a,b=c.h('hand_r'),c.t('hand_r'); d=unit(b-a); return a*.25+b*.75+A([0,0,.012]),d
def hold(mk,mat):
    def f(c,r): o,d=_at(c); m=mk(); c.mesh('treasure',m.move(*o),mat,rigid='hand_r',dens=1.1)
    return f
met=lambda n,g_=.45,s=.09,t=(1,1,1):lambda p,nn,k:(photo(p,nn,n,s)*A(t)*np.clip(1+.6*k.cav,.3,1.2)[:,None],g_)
key=lambda:tube('x',[(0,0,-.02),(0,0,.095)],.0050,6)+tube('x',[(0,.018*math.cos(t),-.034+.018*math.sin(t)) for t in np.linspace(0,6.28,11)],.0042,5)+tube('x',[(0,-.002,.088),(0,-.026,.088)],.0045,4)+tube('x',[(0,-.002,.072),(0,-.020,.072)],.0045,4)
spoon=lambda:tube('x',[(0,0,-.03),(0,.004,.05),(0,0,.09)],[.0055,.0038,.0050],6)+sphere('x',.021,9,6,sy=.35).move(0,-.004,.112)
candle_=lambda:candle((0,.0,.01),.09,.013,3)[0]
bone_=lambda:tube('x',[(0,0,-.055),(0,.003,-.045),(0,0,0),(0,.003,.075),(0,0,.088)],[.012,.008,.0065,.008,.013],7)
cup_=lambda:lathe('x',[(.018,-.03),(.004,-.026),(.004,-.004),(.020,.008),(.027,.034),(.024,.034),(.0,.010)],12,cap=False)
knight=lambda:lathe('x',[(0,-.045),(.021,-.045),(.021,-.034),(.011,-.024),(.012,.004)],10,cap=False)+tube('x',[(0,.0,0),(0,.028,-.004),(0,.046,.010),(0,.034,.034)],[.012,.013,.012,.007],7)
rat_=lambda:sphere('x',.020,8,6,sy=.9).move(0,-.018,.018)+sphere('x',.011,7,5).move(0,-.010,.044)+tube('x',[(0,0,.0),(0,.03,-.02),(.01,.052,-.05)],[.003,.0025,.001],4)
HOLD=dict(key=hold(key,met('iron_rust',.35)),spoon=hold(spoon,met('silver',.45)),candle=hold(candle_,met('wax_red',.4,.08,(.8,.6,.6))),bone=hold(bone_,lambda p,n,k:(c_bone(p,n,5),.25)),cup=hold(cup_,met('gold',.5)),knight=hold(knight,met('bone',.3)),rat=hold(rat_,met('fur_wool',.05,.08,(.42,.34,.28))),mirror=hold(lambda:tube('x',[(0,0,-.03),(0,0,.03)],.0055,6)+lathe('x',[(0,-.003),(.030,-.003),(.032,0),(.030,.003),(0,.003)],14,cap=False).rot(90).move(0,0,0).rot(0).move(0,.012,.052),met('silver',.6,.07)))
# ------------------------------------------------------------- how they move
MOOD=dict(glee=dict(arm=(-20,34,40),sway=9,twitch=.4,bob=.020,waddle=13,swing=40,rate=.6),sly=dict(pose={'spine':(14,0,0),'head':(-10,0,9)},arm=(30,6,74),sway=4,twitch=.15,waddle=6),shy=dict(pose={'head':(12,-10,-9),'spine':(6,0,0)},arm=(44,-6,88),sway=3,waddle=7),bully=dict(pose={'spine':(-6,0,0),'head':(8,0,0)},arm=(-6,40,22),sway=5,waddle=15,bob=.014),greedy=dict(pose={'spine':(16,8,0),'head':(-12,-8,0)},arm_r=(50,-4,90),arm_l=(14,22,30),sway=5,twitch=.5,waddle=8),dreamy=dict(pose={'head':(-8,6,14)},arm=(6,14,16),sway=11,rate=.25,waddle=11),mad=dict(pose={'head':(4,0,-20),'spine':(4,0,6)},arm_l=(-60,30,60),arm_r=(10,26,30),sway=12,twitch=1.,waddle=10,limp=.4))
def mood(c,num,g):
    st=dict(breath=1.6,stride=.26,step=.62,lift=.05,bob=.012,swing=26,lean=6,runlean=16,runstep=.34); st.update(MOOD[g('mood','glee')]); sp=1+.05*(num%5); biped_clips(c,**st); H=c.H; pl=lambda **k:{**{'leg_l>':(0,0,0),'leg_r>':(0,0,0)},**k}
    def leap(P,t,u): stand(P,st); seq(P,t,[(0,pl()),(.38,{'hips@':(0,-.055,-.03),'spine':(26,0,0),'head':(-26,0,0),'uparm_l':(40,0,40),'uparm_r':(40,0,-40),'jaw':(6,0,0),'leg_l>':(0,0,0),'leg_r>':(0,0,0)}),(.56,{'hips@':(0,.20,.26),'spine':(18,0,0),'head':(-24,0,0),'jaw':(34,0,0),'uparm_l':(-120,0,50),'uparm_r':(-120,0,-50),'leg_l>':(0,.20,.14,40),'leg_r>':(0,.20,.10,40)},'snap'),(.72,{'hips@':(0,.06,.38),'spine':(34,0,0),'head':(-4,0,0),'jaw':(0,0,0),'uparm_l':(-70,0,10),'uparm_r':(-70,0,-10),'leg_l>':(0,.02,.36),'leg_r>':(0,.02,.32)}),(1.15,pl())])
    clip(c,'atk1',1.15,leap,events={'hit':.58})
    def scratch(P,t,u): stand(P,st); seq(P,t,[(0,pl()),(.36,pl(**{'spine':(-8,30,0),'uparm_l':(-130,0,50),'uparm_r':(-150,0,-40),'jaw':(24,0,0),'head':(-10,-20,0)})),(.48,pl(**{'hips@':(0,-.02,.06),'spine':(26,-24,0),'uparm_l':(-60,0,-20),'uparm_r':(-20,0,20),'jaw':(30,0,0)}),'snap'),(.62,pl(**{'hips@':(0,-.02,.08),'spine':(30,20,0),'uparm_l':(-10,0,-10),'uparm_r':(-70,0,30),'jaw':(4,0,0),'head':(10,0,0)}),'snap'),(1.,pl())])
    clip(c,'atk2',1.,scratch,events={'hit':.47})
    def giggle(P,t,u): stand(P,st); k=ease(t/.3)*(1-ease((t-1.5)/.4)); s=wave(t*5.5*sp); P.move('hips',0,-.020*k+.010*k*abs(s),0); P.rot('spine',(-8+5*s)*k,6*wave(t*1.3)*k,0); P.rot('head',(-14+6*s)*k,0,(12 if num%2 else -12)*k*wave(t*1.1)); P.rot('jaw',(20+9*s)*k); P.rot('uparm_l',-70*k,0,-16*k); P.rot('uparm_r',-70*k,0,16*k); P.rot('forearm_l',-60*k-10*s*k); P.rot('forearm_r',-60*k+10*s*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_giggle',1.9,giggle,events={'voice':.2})
    def climb(P,t,u):
        P.rot('spine',-6); P.rot('head',-22,8*wave(u),0); P.rot('jaw',4)
        for s,m,ph in (('l',1,0.),('r',-1,.5)): w=wave(u,ph); P.rot('uparm_'+s,-150+24*w,0,m*(26+4*w)); P.rot('forearm_'+s,-22-26*w); P.rot('thigh_'+s,-52-24*w,0,m*26); P.rot('shin_'+s,74+22*w)
        P.move('hips',0,.012*wave(u*2),.0); P.rot('hips',0,0,6*wave(u))
    clip(c,'climb',.7,climb,True,speed=.75)
    def peek(P,t,u):                                                                       # hangs from a branch by its hands, legs dangling, looks down
        k=wave(u); P.rot('hips',0,0,5*k); P.rot('spine',10,0,0); P.rot('head',24+6*wave(u*2),20*wave(u,.2),10*k); P.rot('jaw',5+4*max(0,wave(u*3)))
        for s,m in (('l',1),('r',-1)): P.rot('uparm_'+s,-168,0,m*22-5*k); P.rot('forearm_'+s,-10); P.rot('thigh_'+s,-20+12*wave(u,.25*m),0,m*6); P.rot('shin_'+s,32+12*wave(u,.1+.25*m))
    clip(c,'peek',3.2,peek,True)
# ------------------------------------------------------------- the 24. each row is somebody
ROWS=[
 ('Gnaw','The first fruit of the oldest tree, and it knows. Sits on the lid of the chalice and hums.',dict(hair='leaves',mood='glee',more=('neck',),neck='teeth',belly=1.12)),
 ('Dumpling','So round that it rolls. Swallows acorns whole and rattles.',dict(H=.52,head=(.152,.120,.128),torso=.170,belly=1.30,limb=1.18,wide=1.15,cheek=1.25,hair='acorn',mood='bully',eye=(.060,.004,.024),mouth=(-.052,.080,4.2,.018),pale='#c0a078',mid='#8a6440',dark='#3c2c22',blush='#9a4428')),
 ('Spindle','Grew in the dark behind the others. Longest arms in the jungle; it reaches down before you see it.',dict(H=.66,head=(.112,.132,.112),torso=.180,arm=1.55,limb=.74,belly=.82,wide=.9,down=52,hair='dreads',mood='sly',nose='twig',eye=(.046,.014,.031),mouth=(-.070,.050,7.,.020),pale='#9c988c',mid='#5c5a54',dark='#2e2c30',slant=-.2,fang=.027)),
 ('Mosspot','Asleep for a hundred years on the wet side. Everything grew over it but the grin.',dict(hair='moss',mood='dreamy',moss=.30,lid=.12,low=.50,belly=1.15,nose='knot',mouth=(-.056,.074,4.5,.016),pale='#988c6c',mid='#64603c',psize=.40)),
 ('Toadhat','Its cap is poisonous. It offers you a piece.',dict(hair='cap',mood='sly',H=.53,cheek=1.12,eye=(.052,-.004,.027),nose='hole',pale='#c4b496',mid='#94785a',more=('neck',),neck='coins',mouth=(-.062,.060,6.,.022))),
 ('Pricks','Hugs everybody. Nobody was ever hugged twice.',dict(hair='thorns',mood='glee',brow=.8,slant=.55,black=.8,dark='#2c2a30',pale='#94785e',mid='#5c4434',nose='hook',eye=(.054,.008,.028),pupil='slit',psize=.42,mouth=(-.060,.070,5.,.024),teeth=11,fang=.026)),
 ('Wink','Lost an eye to a magpie and has worn the hole proudly ever since. Keeps the key to a door nobody has found.',dict(hair='twigs',mood='greedy',hold='key',blind=(-1,),eye=(.056,.008,.034),lid=.6,mouth=(-.058,.064,5.,.019),skew=.18)),
 ('Lullaby','Rocks itself and sings the last song the ghoul under the roots remembers.',dict(hair='bud',mood='dreamy',lid=.15,pale='#a88c84',mid='#6c4c48',blush='#8a2c48',mouth=(-.064,.044,7.,.024),eye=(.058,.0,.030),budcol=('#7a2c50','#1c0c1e'),more=('skirt',))),
 ('Nip','The smallest and the quickest. Bites ankles, counts them.',dict(H=.44,head=(.124,.114,.112),torso=.115,arm=.8,limb=.85,belly=.9,hair='sprout',mood='mad',eye=(.050,.004,.033),psize=.16,mouth=(-.052,.060,5.5,.020),pale='#c8ac80',mid='#94703c',nose='hole')),
 ('Grumble','Smiles because its bark cracked that way. Is in fact furious.',dict(hair='bald',mood='bully',brow=1.4,slant=.75,lid=.20,more=('crack',),pale='#8c7a68',mid='#584838',dark='#3a3028',bark=.35,mouth=(-.060,.076,3.2,.018),nose='knot',chin=1.4)),
 ('Fernando','Believes that he is a peacock.',dict(hair='fern',mood='glee',H=.58,pale='#b09c80',more=('shoulders',),leafcol=('#1c302c','#3c5a40'),eye=(.055,.010,.028),nose='twig',mouth=(-.058,.062,6.,.020))),
 ('Snuffles','Has a nose for blood. Follows the drops and tidies them away.',dict(hair='leaves',mood='shy',nose='twig',leafcol=('#1c2030','#40304a'),head=(.128,.118,.138),eye=(.050,.016,.024),mouth=(-.060,.054,5.,.018),pale='#a4947c',psize=.45)),
 ('Teaspoon','Eats with a spoon, because the jungle was once visited by a lady. What it eats is another matter.',dict(hair='acorn',mood='greedy',hold='spoon',pale='#b8a890',mid='#78684c',eye=(.054,.002,.030),mouth=(-.056,.058,6.,.022),more=('ears',),leafcol=('#2c3c2c','#5a5a30'))),
 ('Old Tot','Never ripened, never fell. Two hundred winters of wrinkles round a milk grin.',dict(hair='dreads',dreadcol='#8a8274',mood='sly',lid=.10,low=.30,bark=.25,brow=.5,pale='#8e8878',mid='#565248',dark='#444048',nose='hook',mouth=(-.062,.068,5.,.016),teeth=6,fang=.030,lean=16)),
 ('Peekaboo','Three eyes, and shuts one so that you will not feel stared at.',dict(hair='leaves',mood='glee',more=('third',),leafcol=('#2a1c34','#5c3058'),eye=(.058,-.006,.026),mouth=(-.062,.062,5.,.019),pale='#a8947c',lid_r=.1)),
 ('Candlewick','Stole a red candle from the gnomes, and wears the wax like a crown.',dict(hair='bald',mood='greedy',hold='candle',more=('wax',),pale='#bca27c',mid='#80603c',eye=(.055,.006,.031),psize=.18,mouth=(-.058,.070,5.,.021))),
 ('Rattle','Shakes a finger bone at strangers. It is not its own finger.',dict(hair='twigs',mood='mad',hold='bone',more=('neck',),neck='teeth',black=.7,dark='#302c2c',pale='#a08a70',mid='#64503c',eye=(.052,.010,.030),eye_r=.022,mouth=(-.058,.072,4.6,.024),skew=-.15)),
 ('Puddle','Hung over the pool too long and swelled. Squelches when happy.',dict(H=.50,head=(.148,.118,.130),belly=1.24,limb=1.25,hair='moss',mosscol=(.40,.62,.42),moss=.12,mood='dreamy',pale='#88907c',mid='#4c5a4c',dark='#2c3834',blush='#5a4a3c',eye=(.062,.012,.026),mouth=(-.050,.084,3.4,.015),nose='hole',lid=.3)),
 ('Goblet','Guards the chalice from the front row, with a cup of its own to practise.',dict(hair='bud',budcol=('#a8762c','#3c1c10'),mood='bully',hold='cup',pale='#b49468',mid='#7c5830',eye=(.055,.006,.029),mouth=(-.058,.066,5.4,.020),more=('shoulders',))),
 ('Thimble','Shy. Bites only from behind, and says sorry with leaves.',dict(H=.48,head=(.130,.124,.118),torso=.130,hair='cap',capcol=('#3c3448','#1c1826','#8a86a0'),capr=1.42,mood='shy',pale='#a8a090',mid='#6c645c',eye=(.050,-.014,.027),mouth=(-.068,.040,8.,.017),limb=.9)),
 ('Checkmate','Found a white knight in the soil and has been winning against itself for years.',dict(hair='fern',leafcol=('#20242c','#4a4858'),mood='sly',hold='knight',pale='#98887c',mid='#54443c',black=.75,brow=.9,slant=.5,eye=(.054,.008,.027),mouth=(-.060,.060,6.,.019),nose='hook')),
 ('Bellamy','The bell was on a cat. The cat is in Bellamy.',dict(hair='leaves',leafcol=('#30201c','#6a3428'),mood='glee',more=('neck','ears'),neck='bell',belly=1.2,wide=1.08,pale='#b88e68',mid='#7a4c30',blush='#a03c20',eye=(.058,.004,.030),mouth=(-.056,.076,4.4,.021),pupil='slit',psize=.5)),
 ('Vesper','Comes out when the torches go down. Nearly all bark, nearly all eyes.',dict(hair='thorns',mood='shy',bark=.75,black=1.,dark='#24222a',pale='#6c6058',mid='#3c3430',eye=(.058,.004,.038),psize=.20,lid=.7,low=.62,mouth=(-.066,.048,7.,.014),nose='hole',arm=1.2)),
 ('Mirabelle','Carries a hand mirror to admire her fangs, one by one.',dict(hair='sprout',mood='glee',hold='mirror',more=('skirt','shoulders'),leafcol=('#3a2030','#7a3c4c'),pale='#c0a488',mid='#8c644c',blush='#a83c34',eye=(.057,.006,.032),psize=.22,mouth=(-.060,.060,6.,.021),teeth=13,fang=.018)),
]
def _mk(i,r):
    def f(): return baby(i,r[0],r[1],**r[2])
    f.__name__=f'baby_{i:02d}'; return f
ALL=[_mk(i+1,r) for i,r in enumerate(ROWS)]
