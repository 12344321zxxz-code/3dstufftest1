"""The twenty heretic gnomes of areas 51-60. One parametric gnome (class G), twenty people made from it."""
from creatures.anim import *
from types import SimpleNamespace as NS
V3=lambda *v:A(v,float)
def ray(sdf,O,D,far=.42,n=110):
    """outermost surface point of sdf along rays O+D*t"""
    O=np.atleast_2d(A(O,float)); D=np.atleast_2d(A(D,float)); D=D/np.linalg.norm(D,axis=1)[:,None]; O=np.broadcast_to(O,D.shape); t=np.linspace(far,0,n); P=(O[:,None]+D[:,None]*t[None,:,None]); d=sdf(P.reshape(-1,3)).reshape(len(D),-1); i=np.clip(np.argmax(d<0,1),1,n-1); r=np.arange(len(D)); a,b=d[r,i-1],d[r,i]; u=np.clip(a/(a-b+1e-9),0,1); return O+D*(t[i-1]+(t[i]-t[i-1])*u)[:,None]
def loops(R):
    """closed rings of points (k,n,3) -> skin between them"""
    k,n,_=R.shape; F=[]
    for i in range(k-1):
        for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F+=[[a,b,b+n],[a,b+n,a+n]]
    return Mesh().add('x',R.reshape(-1,3),F,np.zeros((k*n,2)))
def braid(p,P,r,turns=5,tuft=1.,taper=.35):
    """three strands plaited along the curve P"""
    n=turns*5; C=spline(P,n+1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X=np.cross(T,[0,0,1.])+1e-6; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(X,T); ph=np.linspace(0,turns*math.pi*1.0,n+1); tp=np.linspace(1,1-taper,n+1); d=None
    for k in range(3):
        a=ph+k*2*math.pi/3; Q=C+(X*np.sin(a)[:,None]*.62+Y*(np.sin(2*a)*.42)[:,None])*(r*tp)[:,None]; e=chain(p,Q,r*.62*tp); d=e if d is None else smin(d,e,.0025)
    e,t=C[-1],T[-1]; q=r*(1-taper); return np.minimum(d,chain(p,[e-t*q*.2,e+t*q*1.5*tuft,e+t*q*3.6*tuft],[q*.62,q*1.05,.0012]))
def braidm(P,r,turns=5,tuft=1.,taper=.35):
    C=spline(P,14); c=C.mean(0); R=np.linalg.norm(C-c,axis=1).max()+r*4.5; return (lambda p:local(p,c,R,lambda q:braid(q,P,r,turns,tuft,taper))),C.min(0)-r*4,C.max(0)+r*4
EYEZ=.066
FD=dict(w=1.,long=1.,jaw=1.,chin=0.,cheek=1.,gaunt=0.,jowl=0.,brow=1.,ang=0.,lids=.3,squint=.2,open=0.,er=.0195,esp=1.,nl=.05,bulb=.021,drop=.012,hump=0.,cx=0.,nw=1.,smile=0.,mw=1.,mo=.0025,skew=0.,lip=1.,age=.5,ear=1.,eart=(35,0),wart=(),neck=1.,fn=None)
def head_sdf_(F):
    ex=.036*F.esp; my=-.069*F.long; mw=.036*F.mw; b3=F.bulb; N=A([(0,.014,.086),(.3*F.cx,-.003+.012*F.hump,.088+.30*F.nl),(.75*F.cx,-.016-.45*F.drop+.004*F.hump,.090+.70*F.nl),(F.cx,-.024-F.drop,.090+F.nl)]); NR=A([.0105,.0130,.0150,b3])*A([F.nw,F.nw,F.nw,1]); F.N,F.my,F.mwx,F.ex=N,my,mw,ex
    BR=A([(.006,.027-F.ang*.013,.090),(.034,.036,.087),(.066*F.w,.024+F.ang*.012,.052)]); F.BR=BR; lu,lr_=F.lids if np.ndim(F.lids) else (F.lids,F.lids)
    ER=R3(x=-8,y=0,z=-(90-F.eart[0])); eb=V3(.074*F.w,-.014,-.012); L=.058*F.ear; F.earb,F.earR,F.earL=eb,ER,L
    def f(p):
        q=sym(p); x,y,z=p.T; X=q[:,0]; w,l,j=F.w,F.long,F.jaw
        d=smin(ell(p,(0,.045,-.012),(.083*w,.085,.097)),ell(p,(0,-.030*l,.022),(.068*w,.076*l,.064)),.035); d=smin(d,cap(q,(.046*j*w,-.055*l,-.002),(.014*j,-.098*l,.046+F.chin*.6),.022*j,.021),.028); d=smin(d,ell(p,(0,-.106*l,.062+F.chin),(.017*j+.006,.018,.017+.3*F.chin)),.018)
        d=smin(d,ell(q,(.046*w+.010*(F.cheek-1),-.026+.007*F.smile-.030*(F.cheek-1),.060),A([.024,.020,.022])*F.cheek),.013)
        if F.gaunt: d=smax(d,-ell(q,(.070*w,-.060,.058),A([.017,.034,.026])*(.55+.45*F.gaunt)),.022)
        if F.jowl: d=smin(d,ell(q,(.050*w,-.088*l,.026),A([.032,.032,.036])*F.jowl),.022); d=smin(d,ell(p,(0,-.128*l,.022),A([.050,.026,.040])*F.jowl),.02)
        b=.0118*F.brow; d=smin(d,chain(q,BR,[b,b*.95,b*.6]),.012); d=smax(d,-ell(q,(ex,.001,.101),(.0260,.0175+.004*F.open,.0265)),.010)
        E=V3(ex,0,EYEZ); d=smin(d,sd_sphere(q,E,F.er),.004); lids=np.where(x>0,lu,lr_); u=X-ex; yu=F.er*.72-.026*lids+F.ang*.28*u-8*u*u; yl=-F.er*.60+.012*F.squint+6*u*u; lid=sd_sphere(q,E,F.er+.0036); d=smin(d,np.minimum(smax(lid,-(y-yu),.0015),smax(lid,y-yl,.0015)),.002)
        d=smin(d,ell(p,(0,my-.001,.062),(.040*F.mw,.026,.028)),.018)
        nb=chain(p,N,NR,.006); a=np.stack([np.abs(x-F.cx),y,z],1); nb=smin(nb,sd_sphere(a,(.62*b3+.003,N[3,1]-.12*b3,N[3,2]-.85*b3),.52*b3),.006); nb=smax(nb,-ell(a,(.42*b3,N[3,1]-.98*b3,N[3,2]-.30*b3),A([.24,.30,.34])*b3),.003); d=smin(d,nb,.010)
        c=X/mw; yc=my+.014*F.smile*c*c+F.skew*x; h=F.mo*np.sqrt(np.clip(1-c*c,0,1)); m=np.abs(y-yc)-h; d=d-F.lip*.0042*np.exp(-((m-.0045)/.0042)**2)*step(1.2,.85,c)*step(.035,.06,z)
        d=smax(d,-np.maximum(np.maximum(m,(X-mw)*.8),.034-z),.003)
        if F.age:
            g=.011*F.age; d=smax(d,-chain(q,[(.021,-.034,.092),(.036,-.050*l,.084),(mw+.012,my-.014,.068)],[.002,.003,.0015]),g+.001); d=smax(d,-cap(q,(.018,-.0205,.088),(.050,-.0225,.076),.0018),g*.7+.001); d=smax(d,-chain(q,[(.062*w,-.030,.052),(.066*w,-.060*l,.040),(.056*w,-.092*l,.036)],[.001,.003,.001]),g*.8+.001)
        e=to_local(q,eb,ER); ea=ell(e,(0,L*.42,0),(L*.31,L*.55,.0095)); ea=smin(ea,cap(e,(0,L*.6,0),(-L*.08,L*1.18,-.004),.0105,.0025),.012); ea=smax(ea,-ell(e,(.002,L*.44,.0105),(L*.19,L*.42,.0085)),.004); d=smin(d,ea,.006)
        for wx,wy,wz,wr in F.wart: d=smin(d,sd_sphere(p,(wx,wy,wz),wr),.0025)
        d=smin(d,cap(p,(0,-.07,-.022),F.nk,.044*F.neck,.048*F.neck),.02); return F.fn(p,d) if F.fn else d
    return f
class G:
    D=dict(H=.95,hs=1.,neck=.04,torso=.315,sh=.128,hip=.066,arm=(.150,.135,.10),ank=.075,hunch=8,neckf=6,stance=6,toeout=20,elbow=18,W=1.,D=1.,belly=.0,bust=0.,hump=0.,butt=1.,ar=1.,lr=1.,hnd=.68,curl=(.35,.95),ft=.82,foot='boot',toe=0.,
        sleeve=1.,cuff=.004,trl=1.,bag=1.,shaft=.42,collar=.0,bare=False,fold=1.,claw=0.,longf=1.,handr=1.12,
        skin='#a9764e',skin2='#5e3a24',blotch='#b3563c',vein=None,nosec='#b5492f',hair='#6b4a2e',hair2='#2c1c12',iris='#7a5a1c',white='#ddd2b0',psize=.36,isize=.60,look=(0,0,1),stub=0.,lipc='#8a4436',
        tunic=('#5d6a34','#2c3318'),shirt=('#a89468','#5c4a30'),trous=('#54483c','#241d18'),boots=('#4e3420','#1a100a'),mud='#3a2a1a',mudy=.16,dirt='#3c2c1c',hat=None,skirt=None,seed=1,tris=(1000,930),face={},stain=None,hstain=None,teeth=None,scalp=1.,brows=(.02,.0055,.4),kid=False,tex=1024,mass=32,fx=None)
    def __init__(g,id,name,area,hp,note='',weapon='',**o):
        o={**G.D,**o}; g.o=o=NS(**o); g.c=c=Creature(id,name,'gnomes',area,hp,note=note,weapon=weapon,mass=o.mass,tex=o.tex); s=o.hs; g.s=s; g.F=F=NS(**{**FD,**o.face})
        c.biped(H=o.H,head=.225*s,neck=o.neck,torso=o.torso,sh=o.sh,hip=o.hip,arm=o.arm,ankle=o.ank,hunch=o.hunch,neckf=o.neckf,stance=o.stance,toeout=o.toeout,elbow=o.elbow,r=.62,ra=o.ar,rl=o.lr)
        g.hd=c.h('head'); g.o0=g.hd+V3(0,.105*s,.008); F.nk=tuple(g.loc(c.at('chest',.80))); f=g.hf=head_sdf_(F); hs3=lambda v:tuple((A(v,float)*s)+[0,.105*s,.008])
        c.face(eye=hs3((F.ex,0,EYEZ)),jaw=(hs3((0,-.034,-.004)),hs3((0,-.108*F.long,.060))),mouth=hs3((0,F.my+.010*F.smile,.074)),soft=.004*s)
        if F.nl>.045: c.bone('nose','head',g.at(F.N[0]+[0,0,.004]),g.at(F.N[3]+[0,0,F.bulb*.6]),.011*s,spring=(.8,.45,.15),skin=False)
        g.hands={sd:(lambda p,sd=sd,m=m,cu=o.curl[i]:hand_sdf(p,c.h('hand_'+sd),c.t('hand_'+sd)-c.h('hand_'+sd),(-m*.8,-.35,.45),m,s=o.hnd,curl=cu,claw=o.claw,long=o.longf,r=o.handr)) for i,(sd,m) in enumerate((('l',1),('r',-1)))}; g._body(); g._head()
        if o.hat: g._hat(**o.hat)
    def at(g,v): return g.o0+A(v,float)*g.s
    def loc(g,p): return (p-g.o0)/g.s
    # ----------------------------------------------------------------- body
    def comps(g,p):
        """distances: torso, sleeve, skin, trousers, boots"""
        c,o=g.c,g.o; J=c.h; q=sym(p); oc,Rc=c.frame('chest'); oh,Rh=c.frame('hips'); os_,Rs=c.frame('spine'); a,b,m=to_local(q,oc,Rc),to_local(q,oh,Rh),to_local(q,os_,Rs); W,D,B=o.W,o.D,o.belly; SW=o.sh/.128
        t=ell(a,(0,.042,-.004),(.106*W*SW**.6,.100,.080*D)); t=smin(t,ell(m,(0,.050-.12*B,.010+.50*B),(.098*W+.34*B,.098+.34*B,.080*D+.62*B)),.045); t=smin(t,ell(b,(0,.004,.0),(.100*W+.26*B,.080+.1*B,.086*D+.34*B)),.045); t=smin(t,ell(b,(.040*W,-.020,-.045*D),A([.055,.055,.048])*o.butt),.03)
        t=smin(t,chain(q,[oc+Rc@V3(0,.090,-.012),J('uparm_l')+[-.01,.010,0]],[.052,.046],.02),.035); t=smin(t,cap(p,J('neck')-[0,.02,0],c.t('neck')-[0,.006,.004],.052,.047+o.collar),.025)
        if o.hump: t=smin(t,ell(a,(0,.085,-.045),(.10*W,.05+o.hump,.045+o.hump)),.04)
        if o.bust: t=smin(t,ell(a,(.042*W,.022,.062*D+.3*o.bust),(.045+.2*o.bust,.042+.3*o.bust,.026+o.bust)),.018)
        S,E,H_=J('uparm_l'),J('forearm_l'),J('hand_l'); u,v=E-S,H_-E; ar=o.ar; arm=chain(q,[S,S+u*.5,E,E+v*.35,H_+v*.04],A([.040,.036,.030,.031,.022])*ar,.012)
        if o.sleeve>0:
            L=len_(u)+len_(v); s=o.sleeve*L; P=[S+[0,.004,0],S+u*.5,E,H_-v*.06]; ss=np.clip(((q-S)@unit(u)),-1,len_(u)); fo=o.fold*(.0022*np.sin(((q-S)@unit(u+v))*130+6*noise3(q*12))+.003*noise3(q*40)); sl=chain(q,P,A([.054,.050,.044,.040+o.cuff])*(.35+.65*ar),.02)+fo*.6
            e=S+u*min(1,s/len_(u)) if s<len_(u) else E+v*((s-len_(u))/len_(v))*.94; ax=unit(u if s<len_(u) else v); k=(q-e)@ax; sl=np.minimum(smax(sl,k,.004),np.maximum(np.abs(np.linalg.norm(np.cross(q-e,ax),axis=1)-(.036+o.cuff)*(.35+.65*ar))-.0075,np.abs(k+.004)-.010) if o.cuff>.002 else 9)
        else: sl=np.full(len(p),9.)
        hi,K,an=J('thigh_l'),J('shin_l'),J('foot_l'); L=o.lr; g_=K-hi; w=an-K; tr=chain(q,[hi+[.002,.0,0],hi+g_*.5+[.004,0,.004],K,K+w*.55,an],A([.066,.060*o.bag,.052*o.bag,.050*o.bag,.036])*L,.015); sk=arm
        if o.trl<1: n=an-hi; tr=smax(tr,(q-(hi+n*o.trl))@unit(n),.004); sk=np.minimum(sk,chain(q,[hi,K,K+w*.4-[0,0,.008],an],A([.052,.038,.038,.026])*L,.015))
        else: tr=tr+o.fold*(.0016*np.sin(q[:,1]*120+7*noise3(q*11))+.003*noise3(q*[30,55,30]))
        bo=np.full(len(p),9.); ft=[foot_sdf(p,J('foot_'+sd),(c.t('foot_'+sd)-J('foot_'+sd))[[0,2]],o.foot,o.ft,claw=.010 if o.foot=='human' else 0) for sd in 'lr']; ft=np.minimum(*ft)
        if o.toe:
            for sd in 'lr': d=unit((c.t('foot_'+sd)-J('foot_'+sd))*[1,0,1]); f0=J('foot_'+sd)*[1,0,1]; ft=smin(ft,chain(p,[f0+d*.115*o.ft+[0,.022,0],f0+d*.165*o.ft+[0,.022+.10*o.toe*.2,0],f0+d*(.175*o.ft+.02*o.toe)+[0,.030+.045*o.toe,0],f0+d*(.150*o.ft)+[0,.040+.055*o.toe,0]],[.022,.016,.010,.006],.008),.010)
        if o.foot=='human': sk=np.minimum(sk,ft)
        else: bo=smin(ft,cap(q,an,an-w*o.shaft,.036*L,.043*L),.02); k=(q-(an-w*o.shaft))@unit(-w); bo=np.minimum(smax(bo,k,.004),np.maximum(np.abs(np.linalg.norm(np.cross(q-an,unit(w)),axis=1)-.043*L)-.008,np.abs(k+.008)-.012))
        for sd in 'lr': sk=smin(sk,g.hands[sd](p),.006)
        return t,sl,sk,tr,bo
    def tor(g,p,skirt=True):
        t=g.comps(p)[0]; return np.minimum(t,g.skirt_sdf(p)) if skirt and g.o.skirt else t
    def body_sdf(g,p):
        t,sl,sk,tr,bo=g.comps(p); d=smin(t,sl,.022); d=smin(d,tr,.022); d=smin(d,sk,.012 if g.o.bare else .003); return smin(d,bo,.004)
    def skirt_sdf(g,p):
        o=g.o; k={**dict(L=.17,flare=.30,n=9,amp=.055,rag=.012,y0=.045,split=0.,back=0.),**o.skirt}; q=g.c.loc(p,'hips'); B=o.belly; rx,rz,zc=.104*o.W+.30*B,.090*o.D+.42*B,.10*B; t=np.clip((k['y0']-q[:,1])/k['L'],0,1.2); a=np.arctan2(q[:,0]/rx,(q[:,2]-zc)/rz); r=np.hypot(q[:,0]/rx,(q[:,2]-zc)/rz); w=1+k['flare']*t+k['amp']*t*np.sin(k['n']*a+1.7*np.sin(a*2+o.seed)); d=(r-w)*rx*.9
        hem=k['L']+k['rag']*np.sin(a*13+3*np.sin(a*5+o.seed))+k['back']*step(.3,-.5,np.cos(a)); d=smax(d,k['y0']-q[:,1]-hem,.005); d=smax(d,q[:,1]-k['y0']-.01,.01); d=smax(d,-np.maximum((r-w)*rx*.9+.013,q[:,1]-k['y0']+hem-.035),.004)
        if k['split']: d=smax(d,-(np.maximum(np.abs(a)-k['split']*t-.06,-q[:,2])*rx),.006)
        return d
    def skin(g,p,n,seed=0): o=g.o; return c_skin(p,n,o.skin,o.skin2,blotch=o.blotch,vein=o.vein,seed=o.seed+seed,s=.7)
    def cl(g,p,n,q,seed=0,**k): return c_cloth(p,n,q[0],q[1],g.o.seed+seed,dirt=g.o.dirt,worn=mix(q[0],'#d8c8a0',A([.35]))[0],**k)
    def _body(g):
        c,o=g.c,g.o; X=c.h('hand_l')+(c.t('hand_l')-c.h('hand_l'))*1.2; hx=X[0]+.05; lo=(-hx,-.004,-.21-o.hump*1.2); hi=(hx,g.hd[1]+.02,.20+1.3*o.belly)
        def pt(p,n,k):
            R=np.stack(g.comps(p)); i=np.argmin(R,0); cs=[g.cl(p,n,o.tunic,1) if not o.bare else g.skin(p,n,2),g.cl(p,n,o.shirt,2),g.skin(p,n,1),g.cl(p,n,o.trous,3),c_leather(p,n,*o.boots,o.seed)]; rgb=np.choose(i[:,None],cs); gl=np.choose(i,[.12,.10,.24,.08,.30])
            rgb=mix(rgb,o.mud,step(.16,-.05,k.cav+.05)*.35*(i==2)); rgb=mix(rgb,o.mud,step(o.mudy,.0,p[:,1]+.05*nz(p,14,5))*.75); rgb=rgb*(1-.30*step(-.05,-.45,k.cav))[:,None]
            r=(rgb,gl) if o.stain is None else o.stain(p,n,k,rgb,gl,i); return r
        sk=g.body_sdf; f=[(c.t('hand_'+sd)-(c.t('hand_'+sd)-c.h('hand_'+sd))*.4,.07,5) for sd in 'lr']+[(c.h('foot_'+sd)+[0,0,.05],.08,1.6) for sd in 'lr']
        c.part('body',sk,lo,hi,.0072,o.tris[0],pt,focus=f,bump=o.__dict__.get('bump'),dens=1.)
        if o.skirt: g._skirt()
    def _skirt(g):
        o=g.o; k=o.skirt; oh=g.c.h('hips'); L=k.get('L',.17)+k.get('back',0); R=(.104*o.W+.30*o.belly)*(1.12+k.get('flare',.3))+.03; col=k.get('col',o.tunic); pf=k.get('paint')
        def pt(p,n,kk): rgb=g.cl(p,n,col,1); rgb=mix(rgb,o.mud,step(.22,.02,p[:,1]+.05*nz(p,13,5))*.7); rgb=mix(rgb,'#140d08',step(-.3,-.8,n[:,1])*.6); r=(rgb,.10); return pf(p,n,kk,rgb) if pf else r
        g.c.part('skirt',g.skirt_sdf,oh+[-R,-L-.05,-R*1.1],oh+[R,.09,R*1.1+.3*o.belly],.0075,k.get('tris',250),pt,bones=['hips','thigh_l','thigh_r'],flesh=False,p=2.5,dens=.95,bump=k.get('bump'))
    # ----------------------------------------------------------------- head
    def _head(g):
        c,o,F,s=g.c,g.o,g.F,g.s; f=g.hf; ex=F.ex
        def pt(p,n,k):
            h=g.loc(p); q=sym(h); x,y,z=h.T; X=q[:,0]; rgb=g.skin(p,n); G_=lambda c,r:np.exp(-(np.linalg.norm(h-A(c,float),axis=1)/r)**2); Q=lambda c,r:np.exp(-(np.linalg.norm(q-A(c,float),axis=1)/r)**2)
            rgb=mix(rgb,o.nosec,np.clip(G_(F.N[3],F.bulb*1.5)+.6*G_(F.N[2],.022)+.75*Q((.050,-.030,.074),.022)+.55*step(.075*F.w,.115*F.w,X)*(y<.05)+.35*G_((0,-.108,.075),.02),0,1)*(.55+.5*nz(p,40,3)))
            rgb=mix(rgb,mix(o.skin2,'#3a1c20',A([.4]))[0],np.clip(Q((ex,-.004,.086),.030),0,1)*.62); u=X/F.mwx; yc=F.my+.014*F.smile*u*u+F.skew*x; hh=F.mo*np.sqrt(np.clip(1-u*u,0,1)); m=np.abs(y-yc)-hh; mk=step(1.25,.95,u)*(z>.04)*(z<F.N[3,2]-.012)
            rgb=mix(rgb,o.lipc,step(.0095,.004,m)*mk*.8); rgb=mix(rgb,'#2a090c',step(.0008,-.0012,m)*mk*(z<.105)); ed=np.linalg.norm(q-V3(ex,0,EYEZ),axis=1); rgb=mix(rgb,'#6e2a22',step(F.er+.0050,F.er+.0015,ed)*(z>.05)*.45)
            if o.stub: rgb=mix(rgb,o.hair2,step(-.035,-.055,y)*step(.0,.03,z+.02*(X>.03))*step(-.01,.02,m)*(noise3(h*430)>.05)*o.stub)
            bd=chain(q,F.BR+[0,.003,.002],[.009*F.brow]*2+[.004]); rgb=mix(rgb,c_hair(p,n,o.hair,o.hair2,(1,.3,0)),step(.004,-.001,bd)*.85); rgb=mix(rgb,o.dirt,step(.0,.55,nz(p,17,7))*.35+step(-.08,-.40,k.cav)*.55)
            sc=step(.012,-.012,z+.020*np.sin(y*190+x*60)*.5+.25*np.clip(y+.02,-.1,0)-.012)*step(-.078,-.062,y+.006*np.sin(x*260))*(ed>.03)*(np.abs(X)<.092*F.w)*o.scalp; rgb=mix(rgb,c_hair(p,n,o.hair,o.hair2,(.15,1,.2),330),sc)
            if len(F.wart): wd=np.min([np.linalg.norm(h-A(w[:3]),axis=1)-w[3] for w in F.wart],0); rgb=mix(rgb,'#5a2c22',step(.002,-.001,wd)*.7)
            gl=np.clip(.22+.35*G_(F.N[3],F.bulb*1.2),0,1); return (rgb,gl) if o.hstain is None else o.hstain(p,n,k,rgb,gl,h)
        bump=lambda p:.0011*s*F.age*np.sin(nz(p,16,3)*26)+.0007*nz(p,220,1); r=.13*F.ear+.07; zt=F.N[3,2]+F.bulb+.014; lo=np.minimum(g.at((-max(.11,.085*F.w+.075*F.ear),-.185,-.125)),g.at(F.nk)-.056*s); hi=g.at((max(.11,.085*F.w+.075*F.ear),.145,zt))
        bn=['neck','head']+(['nose'] if 'nose' in c.bi else [])
        c.part('head',lambda p:f(g.loc(p))*s,lo,hi,.0046*s,o.tris[1],pt,focus=[(g.at((0,-.02,.085)),.055*s,7),(g.at(F.N[3]),.03*s,4),(g.at((0,.12,-.03)),.05,.4)],dens=2.0,bump=bump,bones=bn)
        for sd in 'lr': m=1 if sd=='l' else -1; lk=o.look; ir=o.iris if isinstance(o.iris,str) else o.iris['lr'.index(sd)]; wh=o.white if isinstance(o.white,str) else o.white['lr'.index(sd)]; ps=o.psize if np.ndim(o.psize)==0 else o.psize['lr'.index(sd)]; c.eye(sd,F.er*1.075*s,iris=ir,white=wh,psize=ps,isize=o.isize,look=(lk[0]+m*(lk[3] if len(lk)>3 else 0),lk[1],lk[2]),tris=60)
        # eyebrows like root hairs
        if o.brows:
            L,r0,up=o.brows; M=Mesh(); rg=np.random.default_rng(o.seed)
            for m in (-1,1):
                for i in range(5):
                    t=i/4; P=(F.BR[0]*(1-t)+F.BR[1]*t if t<.5 else F.BR[1]*(1.6-t)/1.1+F.BR[2]*(t-.5)/1.1)+[.002,.004,.004]; d=unit((.30+1.0*t,up*(1.2-t)-.25*F.ang*(1-t)+rg.uniform(-.2,.2),1.0-.4*t)); P=P*[m,1,1]; d=d*[m,1,1]; l=L*rg.uniform(.7,1.2); M+=tube('x',[g.at(P-d*.006),g.at(P+d*l*.5+[0,.002,0]),g.at(P+d*l-[0,l*.25,0])],[r0*s,r0*.8*s,.0006],4,cap=False)
            hb_=mix(o.hair,'#e8d8b8',A([.18]))[0]; c.mesh('brows',M,lambda p,n,k:(c_hair(p,n,hb_,o.hair,(1,.3,.4)),.2),rigid='head',dens=1.4)
        if o.teeth: g._teeth(**o.teeth)
    def _teeth(g,up=6,low=5,h=.011,w=.0055,col='#c8b06a',gone=(),gold=(),fang=()):
        F,c=g.F,g.c; rg=np.random.default_rng(g.o.seed+9)
        for nm,n,sg,rb in (('teeth_up',up,-1,'head'),('teeth_low',low,1,'jaw')):
            M=Mesh(); GD=[]
            for i in range(n):
                key=(i if sg<0 else i+20)
                if key in gone: continue
                u=(i-(n-1)/2)/(n/2); x=u*F.mwx*.82; y0=F.my+.014*F.smile*u*u*.67+F.skew*x-sg*F.mo*math.sqrt(max(0,1-.67*u*u)); z=.0865-.020*u*u-(0 if sg<0 else .004); l=h*rg.uniform(.75,1.15)*(1.9 if key in fang else 1); a=rg.uniform(-.0022,.0022); W=w*rg.uniform(.85,1.12)*(F.mwx/.036)*6/max(5,n)
                P=[g.at((x,y0-sg*.004,z-.003)),g.at((x+a*.6,y0+sg*l*.55,z+.001)),g.at((x+a,y0+sg*l,z))]; M+=tube('x',P,[W*g.s,W*g.s*.95,W*g.s*(.25 if key in fang else .62)],4); 
                if key in gold: GD.append((g.at((x,y0,z)),W*1.6*g.s))
            if not M.parts: continue
            def pt(p,n,k,GD=GD):
                r=mix(col,'#4e3a1c',.35+.6*nz(p,70,3)); 
                for q,w_ in GD: r=np.where((np.abs(p[:,0]-q[0])<w_)[:,None],col_('#d8a020'),r)
                return r,.65
            c.mesh(nm,M,pt,rigid=rb,dens=1.6)
    # ----------------------------------------------------------------- hat
    def _hat(g,pts=None,L=.30,lean=(0,0),pw=.9,tip=.010,rx=.098,tilt=(-12,0),brim='roll',brr=.0125,bw=1.5,col=('#a32018','#4a0c0c'),band=None,patches=(),wr=1.,y=.048,k=(.55,.35,.45),tris=270,paint=None,n=3,bulbtip=0.,rag=0.,fn=None):
        c,o,s=g.c,g.o,g.s; rx=rx*g.F.w; ez=1.10/ (g.F.w**.7); H0=V3(0,y,-.013); R=R3(x=tilt[0],z=tilt[1]); g.hat_at=lambda v:g.at(H0+R@A(v,float)); g.hat_loc=lambda p:(g.loc(p)-H0)@R
        P=pts or [(0,0,0),(lean[0]*.15,.35,lean[1]*.12),(lean[0]*.5,.70,lean[1]*.5),(lean[0],1.0-.2*abs(lean[1])-.2*abs(lean[0]),lean[1])]; C=spline(A(P,float)*L,13); t=np.linspace(0,1,13); Rr=(rx-tip)*(1-t)**pw+tip; Rr[-1]+=bulbtip; Rr[0]=rx*.985; g.hatC,g.hatR=C,Rr
        def sdf(p):
            q=g.hat_loc(p); X,Y,Z=q.T; e=q/[1,1,ez]; d0=np.linalg.norm(q,axis=1); d=chain(e,C/[1,1,ez],Rr,.012)+wr*(.0030*np.sin(d0*115+2.5*noise3(q*22+o.seed))*step(.03,.09,d0)+.0035*noise3(q*30+o.seed)); d=smax(d,-Y-.006+rag*.02*np.sin(np.arctan2(X,Z)*7),.004); rr=np.hypot(X/rx,Z/(rx*ez)); a=np.arctan2(X,Z)
            if brim=='roll': d=smin(d,np.hypot((rr-1.0)*rx,Y-.003-.004*np.sin(a*3+o.seed))-brr*(1+.16*noise3(q*45)),.004)
            elif brim=='wide': yy=Y+.055*(np.clip(rr-1,0,2))**1.0-.012*np.sin(a*2+o.seed)*(rr-1)*2; d=smin(d,smax(np.abs(yy)-.0065,(rr-bw-.05*np.sin(a*5+o.seed))*rx,.004),.010)
            elif brim=='up': d=smin(d,smax(np.abs((rr-1.05-1.1*np.clip(Y,0,.1))*rx)-.0065,np.abs(Y-.020)-.026-.007*np.sin(a*6+o.seed),.004),.003)
            return (fn(q,d) if fn else d)*s
        def pt(p,nn,kk):
            q=g.hat_loc(p); d0=np.linalg.norm(q,axis=1); a=np.arctan2(q[:,0],q[:,2]); rgb=c_cloth(p,nn,col[0],col[1],o.seed+4,weave=.6,dirt=mix(col[0],mix(col[1],o.dirt,A([.5]))[0],A([.45]))[0],worn=mix(col[0],'#e88a60',A([.35]))[0]); rgb=rgb*(1-.35*step(.0,-.5,kk.cav)+.12*step(.1,.5,kk.cav))[:,None]
            rgb=mix(rgb,col[1],step(.030,.004,q[:,1])*.45*(.5+nz(p,25,2)))
            if band: rgb=np.where(((q[:,1]>band[1])&(q[:,1]<band[2]))[:,None],c_leather(p,nn,band[0],mix(band[0],'#000000',A([.6]))[0]),rgb)
            for (dd,aa,sz,cc) in patches:
                da=(a-aa+np.pi)%(2*np.pi)-np.pi; u=da*np.interp(dd,np.linalg.norm(C,axis=1),Rr); v=d0-dd; m=np.maximum(np.abs(u+.12*v),np.abs(v))+.003*nz(p,60); rgb=mix(rgb,c_cloth(p,nn,cc,mix(cc,'#000000',A([.5]))[0],3),step(sz+.001,sz-.001,m)); st=(np.abs(m-sz)<.0034)&(np.sin((u+v)*620)>.45); rgb=np.where(st[:,None],col_('#d9c79a'),rgb)
            ins=(q[:,1]<.004)&(nn@R[:,1]<-.6)&(np.hypot(q[:,0]/rx,q[:,2]/rx/ez)<.93); rgb=np.where(ins[:,None],col_('#120606'),rgb); return paint(p,nn,kk,rgb,q) if paint else (rgb,.10)
        W=lambda v:g.hat_at(v); c.bone('hat','head',W((0,0,0)),W(C[2]),.10*s,skin=False); idx=np.linspace(2,12,n+1).round().astype(int); pr='hat'
        for i in range(n): c.bone(f'hat{i}',pr,W(C[idx[i]]),W(C[idx[i+1]]),max(.018,Rr[idx[i]]*.8)*s,spring=tuple(A(k)*[1-.18*i,1,1]),skin=False); pr=f'hat{i}'
        X=A([W(C[i]+e*np.ones(3)*Rr[i]*1.15) for i in range(13) for e in (-1,1)]+[W((a*rx*(bw+.1 if brim=='wide' else 1.25),b,e*rx*ez*(bw+.1 if brim=='wide' else 1.25))) for a in (-1,1) for b in (-.05,.06) for e in (-1,1)]); g.hat_sdf=sdf
        c.part('hat',sdf,X.min(0)-.012,X.max(0)+.012,.0062*s,tris,pt,bones=['hat']+[f'hat{i}' for i in range(n)],flesh=False,p=4,dens=1.05,jaw=False)
    def hat_s(g,ang,y,out=.0):
        """point on the hat side at angle (deg, 0 = front), height y (hat space), + outward normal, in creature space"""
        a=math.radians(ang); C=g.hatC; t=np.interp(y,C[:,1],np.arange(13)) if C[-1,1]>C[6,1] else np.interp(y,C[:8,1],np.arange(8)); ce=A([np.interp(t,np.arange(13),C[:,i]) for i in range(3)]); d=V3(math.sin(a),0,math.cos(a)); O=g.hat_at(ce); D=unit(g.hat_at(d)-g.hat_at((0,0,0))); return ray(g.hat_sdf,O,D,.24)[0]+D*out,D
    # ----------------------------------------------------------------- hair, beard
    def roots(g,ang=(70,290),n=13,L=.12,r=.0075,out=.5,wig=.25,y=.040,name='hair',col=None,rad=.92,bone='head',sides=4,lift=0.,segs=4,seed=0):
        """rooty strands from under the hat rim, angles in degrees (0 = front)"""
        o,F=g.o,g.F; rg=np.random.default_rng(o.seed*7+seed); M=Mesh(); col=col or (o.hair,o.hair2)
        for i in range(n):
            a=math.radians(ang[0]+(ang[1]-ang[0])*(i+.5)/n+rg.uniform(-6,6)); D=V3(math.sin(a),0,math.cos(a)); p=V3(D[0]*.083*F.w,y+rg.uniform(-.006,.008)-.012*(D[2]<0),D[2]*.097-.012)*[rad/.92,1,rad/.92]; v=unit(D*out*rg.uniform(.7,1.4)+V3(0,lift-1,0)); l=L*rg.uniform(.65,1.25); P=[p]
            for j in range(segs): v=unit(v+rg.normal(0,wig,3)*[1,.6,1]+V3(0,-.10+.15*lift,0)); P.append(P[-1]+v*l/segs)
            M+=tube('x',[g.at(q) for q in P],np.linspace(r*rg.uniform(.8,1.25),r*.16,segs+1)*g.s,sides,cap=False)
        g.c.mesh(name,M,lambda p,n,k:(mix(c_hair(p,n,col[0],col[1],(.2,1,0),300),'#c0a070',step(.25,.6,nz(p,40,3))*.35),.15),rigid=bone,dens=.9); return g
    def beard(g,L=(.12,),r=.018,pts=None,base=1.,stache=1.,turns=5,tuft=1.,ties=('#8a8272',),col=None,tris=340,spread=.03,out=.05,jaw=True,rake=1.,taper=.35,smooth=False,sp=(.35,.3,.7),droop=.0,extra=None):
        """jaw beard + moustache + one or more braids. L lengths in head metres; pts = own list of curves in head space"""
        c,o,F,s=g.c,g.o,g.F,g.s; col=col or (o.hair,o.hair2); l=F.long; N=len(L); y0=-.112*l; z0=.066+F.chin; CV=pts or [[((i-(N-1)/2)*spread*.6,y0,z0),((i-(N-1)/2)*spread*1.3,y0-L[i]*.35,z0+out*.6),((i-(N-1)/2)*spread*1.9,y0-L[i],z0+out)] for i in range(N)]; CV=[[g.at(v) for v in q] for q in CV]; BB=[]; bn=['head']
        for i,q in enumerate(CV):
            S=spline(q,9); pr='jaw'
            for j,(a,b) in enumerate(((1,4),(4,8))): c.bone(f'beard{i}{j}',pr,S[a],S[b],.018*s,spring=(sp[0]*(1-.25*j),sp[1],sp[2]),skin=False); pr=f'beard{i}{j}'; bn.append(pr)
            BB.append(braidm(q,r*s*(1 if N<3 or i==(N-1)//2 else .85),max(2,int(turns)),tuft,taper) if not smooth else ((lambda p,q=q:chain(p,spline(q,8),np.linspace(r*1.3,r*.25,8)*s,.004)),A(q).min(0)-r*2,A(q).max(0)+r*2))
        def sdf(p):
            h=g.loc(p); q=sym(h); d=np.full(len(p),9.)
            if base: b=base; d=chain(q,[(.077*F.w,-.012,.006),(.066*F.w*max(.9,F.jaw),-.066*l,.030),(.030,-.106*l,.066+F.chin*.8),(0,-.112*l,.072+F.chin)],A([.007,.015,.021,.024])*b,.012); d=smin(d,ell(h,(0,-.122*l,.058+F.chin),A([.034,.026,.026])*b),.014)
            if stache: d=np.minimum(d,chain(q,[(.004,F.my+.020,.096),(.024,F.my+.017,.092),(.048,F.my+.002-.006*stache+.010*max(0,F.smile),.080),(.062+.014*stache,F.my-.018-.022*stache*(1-droop)-.03*droop,.072+.012*stache)],A([.0075,.0105,.0085,.0022])*(.6+.4*stache),.006))
            if extra: d=np.minimum(d,extra(h))
            d=(d+rake*.0016*np.sin(h[:,0]*330+h[:,1]*60+4*noise3(h*20)))*s
            for f,_,_ in BB: d=smin(d,f(p),.006)
            return d
        lo=np.min([b[1] for b in BB]+[g.at((-.11*F.w,-.16,-.03))],0); hi=np.max([b[2] for b in BB]+[g.at((.11*F.w,.02,.12+F.chin))],0)
        def pt(p,n,k): return mix(c_hair(p,n,col[0],col[1],(.1,1,0),330,o.seed),o.dirt,step(.1,.5,nz(p,15,4))*.4)*(1-.35*step(.0,-.4,k.cav))[:,None],.16
        c.part('beard',sdf,lo-.006,hi+.006,.0058*s,tris,pt,bones=['head','jaw']+bn[1:],flesh=False,p=4,dens=1.1,bump=lambda p:b_hair(p,(.1,1,0),330,.0014)); g.CV=CV
        if ties:
            M=Mesh()
            for i,q in enumerate(CV):
                S=spline(q,20); T=unit(S[19]-S[16]); M+=g.ring(S[18],T,r*s*(1-taper)*1.12,.0042*s,.011*s)
                c.mesh(f'tie{i}',M,lambda p,n,k,cc=ties[i%len(ties)]:(mix(cc,mix(cc,'#000000',A([.6]))[0],.4+.6*nz(p,60)),.5),rigid=f'beard{i}1'); M=Mesh()
        return g
    def ring(g,ce,ax,r,th,h,n=8):
        ax=unit(ax); X=unit(np.cross(ax,[.3,.2,1])); Y=np.cross(ax,X); a=np.linspace(0,2*np.pi,n,endpoint=False); D=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y; return loops(A([ce+D*r-ax*h/2,ce+D*(r+th)-ax*h/2,ce+D*(r+th)+ax*h/2,ce+D*r+ax*h/2]))
    def plait(g,name,P,r,turns=6,tie=None,parent='head',sp=(.3,.3,.8),tris=170,col=None,taper=.35,tuft=1.,n=2,p0=None):
        """a hair braid along head-space points with its own swinging bones"""
        c,o=g.c,g.o; W=[g.at(v) for v in P]; S=spline(W,3*n+1); pr=parent; bn=[parent]; col=col or (o.hair,o.hair2)
        for j in range(n): c.bone(f'{name}{j}',pr,S[3*j],S[3*j+3],r*1.4*g.s,spring=(sp[0]*(1-.2*j),sp[1],sp[2]),skin=False); pr=f'{name}{j}'; bn.append(pr)
        f,lo,hi=braidm(W,r*g.s,turns,tuft,taper); c.part(name,f,lo,hi,.0055*g.s,tris,lambda p,n,k:(c_hair(p,n,col[0],col[1],(.1,1,0),330,o.seed)*(1-.35*step(.0,-.4,k.cav))[:,None],.16),bones=bn[1:],flesh=False,p=4,bump=lambda p:b_hair(p,(.1,1,0),330,.0014),jaw=False)
        if tie: S=spline(W,20); c.mesh(name+'_tie',g.ring(S[18],S[19]-S[16],r*g.s*(1-taper)*1.12,.004*g.s,.012*g.s),lambda p,n,k:(mix(tie,mix(tie,'#000000',A([.6]))[0],.3+.5*nz(p,60)),.35),rigid=pr)
        return g
    # ----------------------------------------------------------------- belts, layers, tools
    def band(g,name,ce,ax,h,paint,off=.003,th=.006,n=22,bones=('hips','spine'),sdf=None,far=.42,p=4):
        """a strap that fits the body: ring round axis ax through ce"""
        sdf=sdf or g.tor; ax=unit(ax); X=unit(np.cross([0,0,1.],ax)) if abs(ax[2])<.9 else V3(1,0,0); Y=np.cross(ax,X); a=np.linspace(0,2*np.pi,n,endpoint=False); D=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y; ce=A(ce,float); T,B=[ray(sdf,ce+ax*e*h/2,D,far) for e in (1,-1)]; R=A([B+D*(off-.004),B+D*(off+th),T+D*(off+th),T+D*(off-.004)]); g.c.mesh(name,loops(R),paint,bones=list(bones),p=p); return g
    def on(g,ce,D,off=0.,sdf=None): D=unit(D); return ray(sdf or g.tor,ce,D)[0]+D*off
    def layer(g,name,region,paint,off=.007,th=.007,tris=260,bones=('hips','thigh_l','thigh_r','spine','chest'),lo=None,hi=None,p=2.5,res=.0072,sdf=None,bump=None,dens=1.):
        """cloth over the body: a shell round torso and skirt where region(p)<0"""
        base=sdf or g.tor; c=g.c; lo=c.h('hips')+[-.26,-.24,-.24] if lo is None else lo; hi=g.hd+[.26,.03,.24] if hi is None else hi; c.part(name,lambda p:smax(np.abs(base(p)-off)-th/2,region(p),.004),lo,hi,res,tris,paint,bones=list(bones),flesh=False,p=p,bump=bump,dens=dens); return g
    def hold(g,name,sd,m,paint,roll=0.,slide=0.,tilt=0.,dens=1.,shift=(0,0,0)):
        """put a tool (Mesh with its handle along +y, origin in the fist, edge/front +z) into hand sd"""
        o,ax,f=g.c.grip(sd,s_=g.o.hnd); X=unit(np.cross(ax,f)); Z=np.cross(X,ax); R=np.stack([X,ax,Z],1)@R3(y=roll)@R3(x=tilt); o=o+R@V3(*shift)+ax*slide; g.c.mesh(name,m.map(lambda v:v@R.T+o),lambda p,n,k:paint(to_local(p,o,R),n@R,k),rigid='hand_'+sd,dens=dens); g.T=getattr(g,'T',{}); g.T[sd]=(o,R); return g
    def rest(g,st,bone):
        "rotation of a bone when it just stands there: lets a tool be fitted to the pose instead of the A pose"
        P=Pose(g.c); stand(P,st); return P.world(bone)[0]
    def stick(g,name,m,paint,o,R,bone,dens=1.):
        """put a Mesh into frame (o,R) of creature space on one bone"""
        o=A(o,float); g.c.mesh(name,m.map(lambda v:v@R.T+o),lambda p,n,k:paint(to_local(p,o,R),n@R,k),rigid=bone,dens=dens); return g
    def dangle(g,name,parent,a,b,m,paint,sp=(.15,.25,1.),r=.02):
        """a thing that swings: bone from a to b, Mesh in local space with y along a->b"""
        a,b=A(a,float),A(b,float); g.c.bone(name,parent,a,b,r,spring=sp,skin=False); y=unit(b-a); f=V3(0,0,1.); z=unit(f-y*(f@y)); R=np.stack([np.cross(y,z),y,z],1); return g.stick(name,m,paint,a,R,name)
def len_(v): return float(np.linalg.norm(v))
col_=hexc
def FR(y,z=(0,0,1)): y=unit(y); z=A(z,float); z=unit(z-y*(z@y)); return np.stack([np.cross(y,z),y,z],1)      # columns: y along y, z as near z as possible
def slab(pts,th,z=0.):
    """flat plate cut to the outline pts (x,y) counter-clockwise, thickness th; fan from the first point"""
    n=len(pts); P=A(pts,float); V=np.vstack([np.c_[P,np.full(n,z+th/2)],np.c_[P,np.full(n,z-th/2)]]); F=[[0,i,i+1] for i in range(1,n-1)]+[[n,n+i+1,n+i] for i in range(1,n-1)]
    for i in range(n): j=(i+1)%n; F+=[[i,n+i,n+j],[i,n+j,j]]
    return Mesh().add('x',V,F,np.zeros((2*n,2)))
def yz(m): return m.map(lambda v:np.stack([v[:,2],v[:,1],v[:,0]],1)*[-1,1,1])              # blade drawn in x,y -> edge towards +z
WOOD=lambda b='#6e4e2c',d='#2c1c10':(lambda p,n,k:(c_wood(p,n,b,d),.22))
IRON=lambda b='#6d6a66',r='#6a3a1a',a=.45,g=.5:(lambda p,n,k:(c_metal(p,n,b,r,a,2),g))
def blood(rgb,p,t,seed=0): return mix(rgb,mix('#5a0c08','#240504',.5+nz(p,30,seed)),t)
def blob(p,c,r,seed=0): return step(1.15,.75,np.linalg.norm(p-A(c,float),axis=1)/r+.55*nz(p,28,seed))
# ===================================================================== moving
def K(t,d={},e='ease'): return (t,{'leg_l>':(0,0,0),'leg_r>':(0,0,0),**d},e)
def key(c,st,name,T,ks,ev=None,after=None,**k):
    def f(P,t,u):
        stand(P,st); seq(P,t,ks)
        if after: after(P,t,u)
    clip(c,name,T,f,events=ev or {},**k)
def chop(c,st,name='atk1',T=1.15,w=.45,s=.60,pw=1.,step_=.12,jaw=20,after=None): key(c,st,name,T,[K(0),K(w,{'hips@':(-.01,.0,-.04),'spine':(-14*pw,-26,0),'head':(4,18,0),'uparm_r':(-158,0,-18),'forearm_r':(-48,0,0),'uparm_l':(-30,0,25),'jaw':(jaw,0,0)}),K(s,{'hips@':(.01,-.055*pw,.09),'spine':(34*pw,20,0),'head':(-20,-14,0),'uparm_r':(-42,0,14),'forearm_r':(-6,0,0),'uparm_l':(24,0,20),'jaw':(jaw*1.2,0,0),'leg_l>':(0,0,step_)},'snap'),K(s+.18,{'hips@':(.01,-.06*pw,.085),'spine':(37*pw,22,0),'head':(-22,-14,0),'uparm_r':(-34,0,16),'forearm_r':(-4,0,0),'uparm_l':(20,0,20),'leg_l>':(0,0,step_)}),K(T)],{'hit':s-.03},after)
def swipe(c,st,name='atk2',T=1.05,w=.42,s=.58,m=1,step_=.10,after=None): key(c,st,name,T,[K(0),K(w,{'hips@':(-.02,-.03,-.03),'spine':(4,-52,0),'head':(0,40,0),'uparm_r':(-70,0,-62),'forearm_r':(-40,0,0),'jaw':(8,0,0)}),K(s,{'hips@':(.02,-.045,.06),'spine':(14,56,0),'head':(-6,-44,0),'uparm_r':(-78,0,44),'forearm_r':(-12,0,0),'uparm_l':(20,0,30),'jaw':(24,0,0),'leg_r>':(0,0,step_)},'snap'),K(s+.14,{'hips@':(.02,-.045,.06),'spine':(14,64,0),'head':(-6,-50,0),'uparm_r':(-72,0,54),'forearm_r':(-16,0,0),'uparm_l':(20,0,30),'leg_r>':(0,0,step_)}),K(T)],{'hit':s-.04},after)
def stab(c,st,name='atk1',T=.95,w=.38,s=.50,low=0.,step_=.16,after=None): key(c,st,name,T,[K(0),K(w,{'hips@':(0,-.03,-.05),'spine':(0,-34,0),'head':(0,28,0),'uparm_r':(38,0,-16),'forearm_r':(-86,0,0),'uparm_l':(-44,0,14)}),K(s,{'hips@':(.01,-.05-low,.13),'spine':(24,30,0),'head':(-18,-24,0),'uparm_r':(-76,0,12),'forearm_r':(-4,0,0),'uparm_l':(34,0,22),'jaw':(22,0,0),'leg_l>':(0,0,step_),'leg_r>':(0,0,-.03,12)},'snap'),K(s+.12,{'hips@':(.01,-.05-low,.13),'spine':(25,32,0),'head':(-18,-24,0),'uparm_r':(-74,0,12),'forearm_r':(-6,0,0),'uparm_l':(34,0,22),'leg_l>':(0,0,step_),'leg_r>':(0,0,-.03,12)}),K(T)],{'hit':s-.02},after)
def headbutt(c,st,name='atk2',T=1.0): key(c,st,name,T,[K(0),K(.40,{'hips@':(0,-.06,-.07),'spine':(-20,0,0),'head':(-22,0,0),'uparm_l':(40,0,20),'uparm_r':(40,0,-20)}),K(.54,{'hips@':(0,-.03,.16),'spine':(46,0,0),'head':(20,0,0),'uparm_l':(50,0,30),'uparm_r':(50,0,-30),'leg_l>':(0,0,.16),'leg_r>':(0,0,-.05,20)},'snap'),K(.66,{'hips@':(0,-.03,.14),'spine':(44,0,6),'head':(16,0,8),'uparm_l':(50,0,30),'uparm_r':(50,0,-30),'leg_l>':(0,0,.16),'leg_r>':(0,0,-.05,20)}),K(T)],{'hit':.51})
def hat_off(g,st,name='sig_hat',T=2.6,sd='l',after=None,lift=.17,look=(0,0,0)):
    """lifts the hat with one hand, shows what lives under it, puts it back"""
    c=g.c; m=1 if sd=='l' else -1; rim=g.hat_at((m*.098*g.F.w,.012,.02)); hb=c.h('hat')
    def f(P,t,u):
        a=ease(t/.5)*(1-ease((t-T+.45)/.45)); b=ease((t-.5)/.45)*(1-ease((t-T+.85)/.4)); stand(P,st); P.rot('spine',2*a,-6*m*a,0); P.rot('head',(10+look[0])*b,look[1]*b,look[2]*b+3*wave(t*1.6)*b); P.foot('leg_l'); P.foot('leg_r'); up=V3(m*.05,lift,-.03)*b; P.move('hat',*up); P.rot('hat',-24*b,0,-m*26*b)
        h=c.h('hand_'+sd); tgt=P.point('hat',rim+V3(m*.075,-.02,.02)*g.s); w=P.point('hand_'+sd,h); P.ik('arm_'+sd,w+(tgt-w)*a,keep=False)
        if after: after(P,t,u,b)
    clip(c,name,T,f,events={'voice':.9})

    # (end of the movement library)
def fin(g,cuts=True,nose=True):
    c=g.c
    if cuts: c.std_cuts()
    if cuts and nose and 'nose' in c.bi: c.cut('nose','nose',.42)
    return c
def ratskull(p,s=1.):
    """skull of a giant rat, snout +z, .2 m long at s=1"""
    p=p/s; q=sym(p); d=smin(ell(p,(0,0,-.045),(.046,.038,.060)),cap(p,(0,-.006,.0),(0,-.022,.085),.029,.014),.02); d=smin(d,chain(q,[(.030,-.012,.030),(.054,-.018,-.008),(.038,-.012,-.050)],[.008,.007,.008],.004),.008); d=smax(d,-ell(q,(.031,.006,.010),(.017,.017,.020)),.004); d=smax(d,-ell(p,(0,-.014,.100),(.009,.009,.014)),.003); d=smin(d,chain(q,[(.0065,-.026,.084),(.007,-.052,.090),(.007,-.074,.076)],[.0070,.0062,.0025]),.003); return d*s
def rs_paint(p,n,k): r=c_bone(p,n,3); r=np.where(((p[:,1]<-.030)&(p[:,2]>.05))[:,None],mix('#c87a20','#8a4a14',nz(p,60)),r); return mix(r,'#140c08',step(-.05,-.35,k.cav)*.9),.35
def rattooth(M,o,d,b,L,r,sides=5):
    """curved giant incisor from o along d bending towards b"""
    o,d,b=A(o,float),unit(d),A(b,float); M+=tube('x',[o-d*L*.12,o+d*L*.35+b*L*.05,o+d*L*.72+b*L*.20,o+d*L+b*L*.48],[r,r*.96,r*.72,r*.10],sides,cap=False); return M
def tooth_paint(p,n,k): return mix(mix('#dcc88c','#b8651c',step(-.1,.5,nz(p,24,3))),'#4a2a10',step(.0,-.35,k.cav)*.8+.25*step(.1,.6,nz(p,70))),.6
def mail(p,n,k,rust=0.): f1,f2,i=worley(p/.0105); r=mix('#030304','#0b0c11',step(.75,.55,f1)); r=mix(r,mix('#181b25','#454d62',i*i),step(.13,.05,np.abs(f1-.40))*.75*(.55+.6*nz(p,9,5))); r=mix(r,'#6c7690',step(.16,.55,k.cav)*.22); return mix(r,'#4a2412',step(.25,.6,nz(p,12,4))*(.35+rust)),.80
STUMP=lambda u,v:np.minimum(np.maximum(np.maximum(np.abs(u)-.55-.25*np.clip(-v,0,1)**2,np.abs(v)-.62),-np.minimum(np.hypot((np.abs(u)-.24)/.13,(v-.16)/.17)-1,np.hypot(u/.26,(v+.26)/.16)-1)*.15),np.maximum(np.abs(np.abs(u)-.42-.3*(v-.6))-.09,np.abs(v-.85)-.28))      # sign of the crying stump, |u|,|v|<1
# ===================================================================== the twenty
def grimm():
    g=G('grimm','Grimm','a58',11,'Leader. Mail blacker than night, and a shield he bit the teeth off nine giant rats for.','war hammer, shield',mass=48,H=1.0,W=1.26,D=1.22,torso=.335,sh=.152,hip=.080,ar=1.3,lr=1.22,hnd=.80,ft=.95,hunch=12,neckf=12,stance=9,cuff=.006,collar=.012,belly=.02,arm=(.152,.138,.105),curl=(.95,.95),trl=1.,bag=1.05,seed=3,
        skin='#8d6547',skin2='#432a1c',blotch='#8e4634',nosec='#93402c',hair='#77706a',hair2='#262220',iris=('#d0901c','#9aa0a0'),white=('#d8c8a0','#b9bcb4'),psize=(.30,.01),lipc='#6a3a30',tunic=('#1a1c26','#030305'),shirt=('#1a1c26','#030305'),trous=('#4a2a34','#1a0c12'),boots=('#201a18','#070504'),mudy=.10,
        bump=lambda p:.0022*step(.16,.04,np.abs(worley(p/.0105)[0]-.40))*step(.21,.24,p[:,1]),stain=lambda p,n,k,rgb,gl,i:(lambda r:(np.where((i<2)[:,None],r[0],rgb),np.where(i<2,r[1],gl)))(mail(p,n,k)),skirt=dict(L=.150,flare=.30,n=11,amp=.05,rag=.016,col=('#1a1c26','#030305'),paint=lambda p,n,k,r:mail(p,n,k,.2),bump=lambda p:.0022*step(.16,.04,np.abs(worley(p/.0105)[0]-.40))),
        face=dict(w=1.07,long=1.05,jaw=1.25,chin=.006,brow=1.75,ang=1.0,er=.0208,lids=(.10,.34),squint=.15,nl=.066,bulb=.0235,drop=.014,hump=1.6,cx=.009,nw=1.2,smile=-.75,mw=1.05,mo=.0045,age=1.1,cheek=1.1,ear=.95,eart=(20,0),fn=lambda p,d:smax(d,-chain(p,[(-.052,.050,.074),(-.040,.012,.094),(-.046,-.020,.078),(-.040,-.052,.075)],.0028),.004)),teeth=dict(up=0,low=6,h=.013,w=.0062,fang=(20,25)),brows=(.046,.0085,.45),tris=(1050,1000),
        hstain=lambda p,n,k,rgb,gl,h:(mix(rgb,'#c08a78',step(.007,.002,chain(h,[(-.052,.050,.074),(-.040,.012,.094),(-.046,-.020,.078),(-.040,-.052,.075)],.001))*.8),gl),
        hat=dict(L=.40,pts=[(0,0,0),(0,.35,-.02),(.02,.70,-.09),(.05,.98,-.24)],pw=.95,rx=.101,tilt=(-10,0),brim=None,wr=.8,col=('#94170f','#3a0605'),band=('#1b1b22',-.02,.040),k=(.85,.5,.25),tris=330,paint=lambda p,n,k,rgb,q:(lambda s:(mix(np.where(((q[:,1]<.040))[:,None],c_metal(p,n,'#2c2d36','#4a2412',.3),rgb),'#0c0506',step(.03,-.03,s)*(q[:,2]>0)*.92),np.where(q[:,1]<.04,.6,.1)))(STUMP(q[:,0]/.046,(q[:,1]-.108)/.046))))
    c=g.c; IR=lambda p,n,k:(mix(c_metal(p,n,'#30313a','#5a2a14',.5,2),'#8a92a4',step(.12,.5,k.cav)*.6),.65)
    M=Mesh()
    for i in range(9): S,D=g.hat_s(i*40,.022,-.004); u=unit(g.hat_at((0,1,0))-g.hat_at((0,0,0))); M+=tube('x',[S,S+D*.012+u*.022,S+D*.010+u*(.062 if i%3==0 else .044)],[.0085,.0065,.0006],4,cap=False)
    c.mesh('crown',M,IR,rigid='hat')
    R=FR((0,1,0),(0,-.1,1)); o,D=g.hat_s(0,.018,.004); c.part('hatskull',lambda p,o=o,R=R:ratskull(to_local(p,o,R),.42),o-[.03,.04,.035],o+[.03,.025,.05],.0034,120,lambda p,n,k,o=o,R=R:rs_paint(to_local(p,o,R)/.42,n,k),rigid='hat',flesh=False,dens=1.3)
    g.roots((75,285),12,.085,.0085,.55,.2); g.beard((.135,.135),.023,base=1.25,stache=1.5,turns=5,ties=('#d2be86','#c8b078'),tris=380,spread=.055,out=.035,sp=(.45,.35,.6))
    # the Stump has already put a root into him
    P=[g.at(v) for v in spline([(-.078,.050,.040),(-.092,.022,.032),(-.086,-.008,.040),(-.080,-.036,.034),(-.070,-.052,.046)],9)]; M=tube('x',P,[.0065,.006,.0058,.005,.0045,.004,.003,.002,.0008],5); M+=tube('x',[P[3],P[3]+[.004,-.012,.016],P[3]+[.012,-.018,.022]],[.004,.0025,.0006],4); c.mesh('root',M,lambda p,n,k:(mix('#b89a70','#5a3a22',.4+.7*nz(p,60)),.35),rigid='head')
    # rat skull on the right shoulder
    sh=c.h('uparm_r')+[-.012,.050,.004]; Rs=FR((-.35,1,-.1),(-.75,-.25,.6)); c.part('pauldron',lambda p:ratskull(to_local(p,sh,Rs),.98),sh-.13,sh+.13,.0062,250,lambda p,n,k:rs_paint(to_local(p,sh,Rs),n,k),bones=['uparm_r','chest'],p=2,flesh=False)
    sl=c.h('uparm_l')+[.006,.036,0]; c.mesh('plate_l',lathe('x',[(.074,-.030),(.072,-.006),(.052,.022),(.020,.034),(0,.036)],10).map(lambda v:v@FR((.55,1,0)).T+sl),IR,bones=['uparm_l','chest'],p=2)
    # tabard with the weeping stump, belt
    hy=c.h('hips'); g.layer('tabard',lambda p:np.maximum(np.maximum(np.abs(p[:,0])-.060-.05*np.clip(hy[1]-p[:,1],0,.2),.03-p[:,2]),np.maximum(p[:,1]-c.t('chest')[1]+.015,hy[1]-.128+.014*np.sin(p[:,0]*140)-p[:,1])),lambda p,n,k:(mix(g.cl(p,n,('#7a1812','#34080a'),5),'#0d0708',step(.04,-.04,STUMP(p[:,0]/.040,(p[:,1]-c.h('chest')[1]-.052)/.040))*.9),.1),off=.010,tris=230)
    o=c.at('spine',.10); g.band('belt',o,c.t('spine')-c.h('spine'),.036,lambda p,n,k:(c_leather(p,n,'#5c3218','#1c0e06',2),.35),off=.012,th=.007); b=g.on(o,(0,0,1),.018); c.mesh('buckle',box('x',.050,.044,.010,.003,center=True).move(*b),lambda p,n,k:(mix(c_metal(p,n,'#8c7a48','#4a2a12',.4),'#120c08',np.maximum(np.abs(p[:,0]-b[0])/.014,np.abs(p[:,1]-b[1])/.011)<1),.6),bones=['hips','spine'],p=4)
    # hammer
    H=tube('x',[(0,-.11,0),(0,.05,0),(0,.30,0)],[.0135,.0125,.0125],7); g.hold('haft','r',H,lambda p,n,k:(np.where((np.abs(p[:,1])<.07)[:,None],c_leather(p,n,'#4a2818','#150a06'),c_wood(p,n,'#3e2a1c','#140c08')),.3)); T=box('x',.080,.082,.130,.012,center=True).move(0,.300,.012)+tube('x',[(0,.300,-.050),(0,.302,-.092),(0,.290,-.135)],[.030,.018,.001],4); g.hold('hammer','r',T,lambda p,n,k:(blood(IR(p,n,k)[0],p,step(.045,.085,p[:,2]+.02*nz(p,40))*.75),.6)); g.hold('pommel','r',sphere('x',.020,7,5).move(0,-.135,0),IR)
    # shield on the forearm: black boards, iron rim, nine teeth of giant rats
    st=dict(pose={'hips@':(0,-.022,0),'uparm_l':(0,-16,0),'head':(-10,0,0),'neck':(-4,0,0)},arm_l=(22,24,74),arm_r=(6,24,30),breath=1.6,sway=2.5,stride=.30,step=.92,lift=.05,waddle=8,bob=.014,swing=12,lean=5,runlean=16,runstep=.52)
    N=g.rest(st,'hand_l').T@V3(.10,.06,.99); ax=g.rest(st,'hand_l').T@V3(0,1.,0); X=unit(np.cross(ax,N)); Rz=np.stack([X,np.cross(N,X),N],1); O=c.grip('l',s_=g.o.hnd)[0]+N*.052
    def spt(p,n,k): r=np.hypot(p[:,0],p[:,1]); w=c_wood(p,n,'#2c2220','#0c0808',(0,1,0)); w=mix(w,'#030202',step(.004,.001,np.abs((p[:,0]+.2)%.052-.026-.024))*.9); w=mix(w,'#7c1610',step(.05,-.05,STUMP(p[:,0]/.095,(p[:,1]-.01)/.095))*(p[:,2]>0)*(.6+.8*nz(p,30))); i=IR(p,n,k)[0]; e=r>.150; return np.where(e[:,None],i,w),np.where(e,.65,.2)
    g.stick('shield',lathe('x',[(.0,-.004),(.160,-.022),(.178,-.022),(.182,-.012),(.176,-.002),(.150,.002),(.075,.024),(0,.030)],18).map(lambda v:v[:,[0,2,1]]*[-1,1,1]),spt,O,Rz,'hand_l',1.05); M=Mesh()
    for i in range(9): t=2*np.pi*i/9+.17; d=V3(math.cos(t),math.sin(t),0); r_=1+.18*math.sin(i*2.4); rattooth(M,d*.160+[0,0,-.004],d+V3(0,0,.35),V3(0,0,1)-d*.2,.092*r_,.0150)
    for i in range(3): t=2*np.pi*i/3+.5; d=V3(math.cos(t),math.sin(t),0); rattooth(M,d*.020+[0,0,.024],d*.5+V3(0,0,1),d*-.4,.060,.0125)
    g.stick('teeth_shield',M,tooth_paint,O,Rz,'hand_l')
    fin(g); biped_clips(c,**st)
    chop(c,st,'atk1',1.25,.52,.66,1.1); swipe(c,st,'atk2',1.15,.46,.62)
    key(c,st,'atk3',1.05,[K(0),K(.36,{'hips@':(0,-.03,-.07),'spine':(-4,38,0),'head':(6,-30,0),'uparm_l':(20,20,10)}),K(.50,{'hips@':(0,-.03,.17),'spine':(20,-24,0),'head':(-14,18,0),'uparm_l':(-46,-10,0),'forearm_l':(26,0,0),'uparm_r':(40,0,-20),'jaw':(24,0,0),'leg_l>':(0,0,.17),'leg_r>':(0,0,-.05,16)},'snap'),K(.66,{'hips@':(0,-.03,.16),'spine':(20,-26,0),'head':(-14,18,0),'uparm_l':(-44,-10,0),'forearm_l':(24,0,0),'uparm_r':(40,0,-20),'leg_l>':(0,0,.17),'leg_r>':(0,0,-.05,16)}),K(1.05)],{'hit':.47})
    def rally(P,t,u):
        k=ease(t/.4)*(1-ease((t-2.2)/.4)); b=abs(math.sin(math.pi*min(3,max(0,(t-.4)/.6))))**.7 if t<2.2 else 0; stand(P,st); P.move('hips',0,-.03*k+.012*b*k,0); P.rot('spine',-10*k+8*(1-b)*k,-16*k*(1-b),0); P.rot('head',-22*k,8*k*wave(t*.8),0); P.rot('jaw',(16+16*b)*k); P.rot('uparm_l',-26*k,-14*k,0); P.rot('uparm_r',(-78-26*b)*k,0,(34-62*b)*k); P.rot('forearm_r',(-62)*k,0,0); P.foot('leg_l',.02*k); P.foot('leg_r',-.02*k)
    clip(c,'sig_rally',2.6,rally,events={'voice':.3,'hit1':.4,'hit2':1.,'hit3':1.6}); return c
def twigs(M,o,d,L,r,rg,n=3,sides=4,kink=.35,fork=2):
    """a crooked dead twig with side shoots"""
    P=[A(o,float)]; v=unit(d)
    for j in range(n): v=unit(v+rg.normal(0,kink,3)); P.append(P[-1]+v*L/n)
    M+=tube('x',P,np.linspace(r,r*.35,n+1),sides,cap=False)
    for f in range(fork): i=1+f%(n-1); w=unit(P[i+1]-P[i]+rg.normal(0,.75,3)); M+=tube('x',[P[i],P[i]+w*L*.16,P[i]+unit(w+rg.normal(0,.3,3))*L*.34],[r*.6,r*.45,r*.15],3,cap=False)
    return M
def leaf(M,o,d,n,L,w):
    """one two-sided leaf blade"""
    d=unit(d); s=unit(np.cross(d,n)); u=unit(np.cross(s,d)); P=[o,o+d*L*.45+s*w-u*w*.4,o+d*L,o+d*L*.45-s*w-u*w*.4,o+d*L*.5+u*w*.25]; T=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]]; return M.add('x',P,T+[t[::-1] for t in T],np.zeros((5,2)))
def TWIG(b='#5a4630',d='#1e140c',moss='#66762e'): return lambda p,n,k:(mix(mix(b,d,.35+.6*nz(p,34,2)),moss,step(.05,.4,nz(p,26,6)+.35*n[:,1])*.75),.2)
def gribbl():
    rg=np.random.default_rng(11); mudc=lambda p:mix('#9c8a70','#5c4a36',.4+.8*nz(p,12,8))
    def mudp(p,n,k,rgb,m):
        f1,f2,_=worley(p*78); cr=step(.10,.02,f2-f1); w=mix(mudc(p),'#4a3826',cr*.75); return mix(rgb,w,m)
    def st_(p,n,k,rgb,gl,i):
        m=step(-.02,.16,nz(p,7,3)+.10)*.92; m=np.where(p[:,1]<.13,1.,m); rgb=mudp(p,n,k,rgb,m); a=c.h('chest'); q=p-(a+[0,.055,0]); r=np.hypot(q[:,0],q[:,1]-.02); th=np.arctan2(q[:,1]-.02,q[:,0]); rgb=mix(rgb,'#6e1410',step(.30,.60,np.sin(r*230-th))*(r<.050)*(n[:,2]>.3)*0)
        for sd in 'lr': d=np.linalg.norm(p-c.h('hand_'+sd),axis=1); w=c.h('forearm_'+sd)-c.h('hand_'+sd); t=(p-c.h('hand_'+sd))@unit(w); rgb=mix(rgb,'#7a1610',((np.sin(t*190)>.25)&(t>.02)&(t<.115)&(d<.13))*.85); rgb=blood(rgb,p,step(.075,.02,d-.045*(sd=='l'))*(.45+.5*(sd=='l'))) if sd=='l' else rgb
        return rgb,np.where(m>.5,.08,gl)
    def hs_(p,n,k,rgb,gl,h):
        q=sym(h); band=step(.026,.018,np.abs(h[:,1]-.004+.003*np.sin(h[:,0]*90)))*(h[:,2]>.0); rgb=mudp(p,n,k,rgb,step(.0,.2,nz(p,9,2)+.05)*(1-band)*.85); rgb=mix(rgb,'#d8d0bc',band*(.45+.6*nz(p,30,5))); drip=step(.006,.003,np.abs(np.abs(h[:,0])-.036-.002*np.sin(h[:,1]*160)))*step(-.012,-.016,h[:,1])*step(-.088,-.070,h[:,1])*(h[:,2]>.045); rgb=mix(rgb,'#6a100c',drip*.9); return mix(rgb,'#7a1610',step(.0055,.003,np.abs(h[:,0]))*step(-.074,-.079,h[:,1])*(h[:,2]>.05)*.9),gl
    g=G('gribbl','Gribbl','a58',11,'Priestess of the Stump. Wears the garden she dug the first gnome out of.','obsidian knife, stump doll',mass=24,H=.90,W=.84,D=.86,torso=.30,sh=.112,hip=.062,arm=(.150,.145,.11),ar=.80,lr=.74,hnd=.74,longf=1.25,claw=.012,curl=(.80,.95),handr=.95,ft=.80,foot='human',hunch=24,neckf=20,stance=12,toeout=30,elbow=30,bust=.020,bare=True,sleeve=0.,trl=.30,seed=7,mudy=.10,mud='#6e5c46',dirt='#4a3a28',
        skin='#a87a50',skin2='#5a3c26',blotch='#8a4a34',nosec='#a8553a',hair='#5e3c22',hair2='#1c0f08',iris='#c6cc30',white='#efe8d2',psize=.15,isize=.52,look=(.0,.06,1,.10),lipc='#6a2c2c',trous=('#4e5228','#20240f'),stain=st_,hstain=hs_,
        skirt=dict(L=.115,flare=.34,n=13,amp=.10,rag=.040,y0=.030,col=('#5a6428','#1e2410'),tris=300),face=dict(w=.92,long=1.10,jaw=.78,chin=.016,gaunt=.9,cheek=.95,brow=.75,ang=-.35,er=.0232,esp=1.04,lids=-.12,squint=-.35,open=1.,nl=.080,bulb=.0165,drop=.030,hump=1.7,nw=.85,smile=1.0,mw=1.20,mo=.0105,age=.8,ear=1.35,eart=(20,0),wart=((.010,-.030,.150,.0055),)),teeth=dict(up=7,low=6,h=.013,w=.0050,col='#a89058',gone=(2,5,21,24),fang=(1,4)),brows=(.030,.0045,1.1),
        hat=dict(L=.34,pts=[(0,0,0),(-.02,.36,-.02),(-.10,.66,.10),(-.05,.80,.36)],pw=.85,rx=.092,tilt=(-16,4),brim='up',col=('#a02a1c','#45100c'),k=(.5,.3,.5),wr=1.4,rag=.3,patches=((.15,.7,.026,'#5a6428'),(.13,-1.9,.022,'#6a4a28')),paint=lambda p,n,k,rgb,q:(mix(rgb,'#5c6a28',step(.12,.45,nz(p,22,9)+.25*n[:,1])*.75),.08)))
    c=g.c; TW=TWIG()
    # sunburst of dead twigs tied to her back
    M=Mesh(); ch=c.h('chest'); b0=g.on(c.at('chest',.55),(0,.1,-1),-.012,sdf=lambda p:g.comps(p)[0])
    for i,a in enumerate(np.linspace(-78,78,9)): t=math.radians(a); twigs(M,b0+[.012*(i-4)*.5,.0,0],(math.sin(t),math.cos(t)*1.0,-.34+.05*(i%2)),.30+.13*math.cos(t)+.05*rg.random(),.0105,rg,4,4,.17,3)
    c.mesh('sunburst',M,TW,rigid='chest'); M=Mesh()
    # twig ribs of the skirt, dead leaves
    for i in range(15): a=2*np.pi*(i+.5)/15; D=V3(math.sin(a),0,math.cos(a)); S=g.on(c.h('hips')+[0,.020,0],D,.004); twigs(M,S,D*.42+V3(0,-1,0),.115+.055*rg.random(),.0062,rg,3,3,.20,1)
    c.mesh('twigskirt',M,TW,bones=['hips','thigh_l','thigh_r'],p=2.5); M=Mesh()
    for i in range(16): a=rg.uniform(0,6.28); D=V3(math.sin(a),0,math.cos(a)); S=g.on(c.h('hips')+[0,rg.uniform(-.05,.035),0],D,.006); leaf(M,S,D*.6+V3(rg.normal(0,.3),-1,0),D,.045,.016)
    c.mesh('leaves',M,lambda p,n,k:(mix(mix('#8a4a18','#5c6a22',step(-.1,.3,nz(p,9,2))),'#2c1a0c',.4*nz(p,60)+.2),.25),bones=['hips','thigh_l','thigh_r'],p=2.5)
    ro=c.at('hips',.42); g.band('rootbelt',ro,(0,1,.05),.020,lambda p,n,k:(c_hair(p,n,'#8a6a42','#33200f',(1,.4,0),200),.2),off=.006,th=.012); cc=c.at('chest',.42); sd0=lambda p:g.comps(p)[0]
    g.layer('wrap',lambda p:np.abs((p-c.h('chest'))@unit(c.t('chest')-c.h('chest'))-.052+.012*np.sin(p[:,0]*30))-.034-.006*np.sin(p[:,0]*90+p[:,2]*50),lambda p,n,k:(mix(c_wood(p,n,'#6c5232','#22150b',(1,.35,.2)),'#5e6e28',step(.0,.35,nz(p,20,4))*.8),.12),off=.008,th=.011,tris=250,bones=('chest','spine'),lo=c.h('chest')+[-.17,-.08,-.17],hi=c.h('chest')+[.17,.17,.17],sdf=sd0,p=4,bump=lambda p:.004*nz(p,70,2))
    # necklace of gnome teeth and buttons given to the Stump
    M=Mesh(); nk=c.at('neck',.0)+[0,-.012,.01]
    for i in range(9): a=(i-4)*.33; D=V3(math.sin(a),-.62,math.cos(a)*.9); S=g.on(nk,D,.006,sdf=sd0); M+=tube('x',[S+[0,.004,0],S+[0,-.012,.004],S+[0,-.026,.003]],[.0065,.0060,.0012],4,cap=False)
    c.mesh('necklace',M,tooth_paint,bones=['chest','neck'],p=3)
    # twigs grow through the hat; charms hang from them
    M=Mesh(); E=[]
    for a,y,L in ((62,.05,.17),(118,.09,.12),(-58,.06,.19),(-115,.10,.13),(20,.12,.09)): S,D=g.hat_s(a,y,-.02); twigs(M,S,D+V3(0,.75,0),L,.0085,rg,4,4,.22,3); E.append(list(M.parts.values())[0][0].copy())
    c.mesh('hattwigs',M,TW,rigid='hat')
    for i,(a,y,L,k_) in enumerate(((62,.05,.11,0),(-58,.06,.12,1))):
        S,D=g.hat_s(a,y,.0); u=unit(D+V3(0,.75,0)); T=S+u*.10; m=tube('x',[(0,0,0),(0,.055,0)],.0016,3)+(sphere('x',.013,6,4).move(0,.055,0) if k_ else tube('x',[(-.018,.060,0),(.018,.074,0)],[.0055,.0055],4)+tube('x',[(-.016,.076,0),(.018,.058,0)],[.0055,.0055],4)); g.dangle(f'charm{i}','hat',T,T-[0,.075,0],m,lambda p,n,k:(np.where((p[:,1]<.050)[:,None],col_('#8a1c14'),c_bone(p,n,4)),.3))
    g.roots((60,300),17,.24,.0100,.55,.34,seed=1,segs=4); g.roots((-48,48),6,.050,.0055,1.2,.4,name='fringe',seed=2,segs=2)
    # obsidian knife
    B=slab([(-.013,.045),(.016,.045),(.021,.085),(.015,.130),(.002,.195),(-.012,.150),(-.009,.120),(-.015,.095)],.010).map(lambda v:v*[1,1,1]); B=yz(B); g.hold('haft','r',tube('x',[(0,-.055,0),(0,.0,.002),(0,.050,0)],[.0135,.0105,.0125],6),lambda p,n,k:(np.where((np.abs(p[:,1]-.03)<.018)[:,None],col_('#7a1a14'),c_bone(p,n,2)),.35)); g.hold('blade','r',B,lambda p,n,k:(blood(mix('#0a0a10','#3a3c50',step(.0,.5,k.cav)+.3*nz(p,60)),p,step(.10,.17,p[:,1]+.02*nz(p,50))*.75),.9))
    # stump doll on a red thread
    o,ax,f=c.grip('l',s_=g.o.hnd); Z=V3(0,-1.,0); D=(lathe('x',[(0,0),(.022,.0),(.019,.012),(.017,.040),(.021,.050),(.0,.050)],8)).move(0,.075,0)+tube('x',[(0,0,0),(0,.078,0)],.0022,4)
    for i in range(5): a=i*1.256; D+=tube('x',[(.014*math.cos(a),.080,.014*math.sin(a)),(.026*math.cos(a),.070,.026*math.sin(a)),(.034*math.cos(a),.052,.032*math.sin(a))][::1],[.0055,.004,.001],4,cap=False)
    for i in range(4): a=i*1.57+.4; D+=tube('x',[(.014*math.cos(a),.122,.014*math.sin(a)),(.028*math.cos(a),.136,.028*math.sin(a)),(.026*math.cos(a),.156,.030*math.sin(a))],[.0055,.004,.001],4,cap=False)
    st=dict(pose={'hips@':(0,-.045,-.01),'head':(-26,0,0),'neck':(-8,0,0),'spine':(4,0,0)},arm_l=(48,34,66),arm_r=(14,34,62),breath=2.4,sway=5,twitch=.9,idle=3.2,stride=.23,step=.52,lift=.055,waddle=5,bob=.012,swing=10,lean=10,runlean=20,runstep=.34,look=1.8)
    dn=g.rest(st,'hand_l').T@Z; g.dangle('doll','hand_l',o,o+dn*.125,D,lambda p,n,k:(np.where((p[:,1]<.068)[:,None],col_('#9a1c14'),mix(c_wood(p,n,'#7a5a38','#2a1a0e'),'#120a06',step(.004,.001,np.minimum(np.hypot(np.abs(p[:,0])-.008,p[:,1]-.094),np.hypot(p[:,0]*.7,p[:,1]-.108)))*(p[:,2]>0))),.2),sp=(.08,.2,1.))
    fin(g); biped_clips(c,**st)
    stab(c,st,'atk1',.85,.34,.45,.03,.20)
    key(c,st,'atk2',1.2,[K(0),K(.38,{'hips@':(0,-.05,-.05),'spine':(-10,-40,0),'head':(0,30,10),'uparm_r':(-60,0,-60),'forearm_r':(-50,0,0),'jaw':(26,0,0)}),K(.50,{'hips@':(0,-.03,.08),'spine':(12,40,0),'head':(0,-34,0),'uparm_r':(-70,0,40),'jaw':(34,0,0),'leg_r>':(0,0,.10)},'snap'),K(.66,{'hips@':(0,-.03,.08),'spine':(6,52,0),'head':(0,-40,0),'uparm_r':(-96,0,60),'forearm_r':(-40,0,0),'jaw':(20,0,0),'leg_r>':(0,0,.10)}),K(.78,{'hips@':(0,-.05,.14),'spine':(22,-30,0),'head':(-8,20,0),'uparm_r':(-64,0,-50),'jaw':(34,0,0),'leg_r>':(0,0,.16)},'snap'),K(1.2)],{'hit':.47,'hit2':.75})
    def charm(P,t,u):
        k=ease(t/.5)*(1-ease((t-2.5)/.5)); s=wave(t*1.1); stand(P,st); P.move('hips',.03*s*k,.02*k,0); P.rot('spine',-10*k,8*s*k,-9*s*k); P.rot('head',12*k,-10*s*k,14*s*k); P.rot('jaw',(12+9*wave(t*3.3))*k); P.rot('uparm_l',-78*k,0,(20+10*s)*k); P.rot('forearm_l',-18*k); P.rot('uparm_r',-24*k,0,-58*k+12*s*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'sig_charm',3.,charm,events={'voice':.4})
    key(c,st,'sig_offer',2.4,[K(0),K(.5,{'spine':(10,10,0),'head':(14,0,0),'uparm_l':(-10,0,-30),'forearm_l':(-30,0,0),'uparm_r':(-40,0,34),'forearm_r':(-46,0,0)}),K(.8,{'spine':(16,18,0),'head':(16,0,0),'uparm_l':(-10,0,-30),'forearm_l':(-30,0,0),'uparm_r':(-34,0,10),'forearm_r':(-30,0,0),'jaw':(30,0,0)},'snap'),K(1.4,{'hips@':(0,.02,0),'spine':(-22,0,0),'head':(-24,0,0),'uparm_l':(-120,0,30),'uparm_r':(-120,0,-30),'jaw':(36,0,0)}),K(1.9,{'hips@':(0,.02,0),'spine':(-24,0,6),'head':(-26,0,8),'uparm_l':(-124,0,24),'uparm_r':(-124,0,-24),'jaw':(28,0,0)}),K(2.4)],{'cut':.78,'voice':1.3}); return c
def moblim():
    def st_(p,n,k,rgb,gl,i): return blood(rgb,p,step(.10,.02,np.linalg.norm(p-c.h('hand_l'),axis=1)-.02*nz(p,20))*.0),gl
    def apr(p,n,k):
        r=g.cl(p,n,('#b8a880','#7a6844'),7); h=c.h('hips'); r=mix(r,'#6a3a12',np.clip(blob(p,h+[.02,.10,.22],.060,2)+blob(p,h+[-.06,.01,.24],.045,3)+blob(p,h+[.09,-.06,.22],.05,4),0,1)*.85); r=mix(r,'#8a1c10',np.clip(blob(p,h+[-.10,.09,.18],.040,6)+blob(p,h+[-.02,-.10,.22],.036,7),0,1)*.8); hem=step(.012,.006,np.abs(np.abs(p[:,0])-.118)); return mix(r,'#5c4a2c',hem*.35),.12
    g=G('moblim','Moblim','a53',4,'Cooks for twenty, eats for eleven. Keeps a pie under the hat.','iron ladle',mass=74,H=.93,W=1.40,D=1.30,torso=.335,sh=.158,hip=.092,arm=(.142,.125,.10),ar=1.45,lr=1.45,hnd=.72,handr=1.35,ft=.84,hunch=0,neckf=4,stance=10,toeout=28,belly=.135,bust=.050,butt=1.8,sleeve=.60,cuff=.007,seed=5,
        skin='#c48a68',skin2='#8a4e3a',blotch='#c4604a',nosec='#c8503c',hair='#a8692c',hair2='#4a2810',iris='#4e6a3a',white='#e2d6bc',lipc='#a03c38',tunic=('#6e2f52','#30102a'),shirt=('#c09a48','#6e4e20'),trous=('#6a6a72','#34343c'),boots=('#6a4a2a','#2a180c'),foot='boot',shaft=.2,
        skirt=dict(L=.185,flare=.10,n=14,amp=.045,rag=.004,col=('#6e2f52','#30102a'),tris=380),face=dict(w=1.20,long=.98,jaw=1.25,jowl=1.35,cheek=1.65,brow=.8,ang=.15,er=.0185,esp=1.12,lids=.16,squint=.35,nl=.032,bulb=.0225,drop=.004,smile=.75,mw=.80,mo=.003,lip=1.5,age=.15,ear=.8,eart=(10,0),neck=1.35,wart=((.044,-.050,.086,.0045),)),brows=(.018,.0055,.5),
        hat=dict(L=.235,pts=[(0,0,0),(.03,.40,-.02),(.17,.74,-.04),(.44,.78,-.02)],pw=.72,rx=.080,tilt=(-10,-13),y=.066,brim='roll',brr=.015,col=('#c23a26','#5e120e'),k=(.5,.3,.5),patches=((.10,.5,.026,'#c09a48'),(.12,-1.6,.024,'#6e2f52'))))
    c=g.c; g.roots((-65,65),14,.050,.0080,.75,.35,y=.066,name='fringe',segs=3,rad=.95)
    for sd,m in (('l',1),('r',-1)): g.plait('plait_'+sd,[(m*.094,-.004,-.020),(m*.128,-.060,-.004),(m*.130,-.140,.050),(m*.122,-.215,.080)],.0185,6,'#4e6a7a')
    hy=c.h('hips'); g.layer('apron',lambda p:np.maximum(np.maximum(np.abs(p[:,0])-.122-.02*step(0,-.1,p[:,1]-hy[1]),.035-p[:,2]),np.maximum(p[:,1]-c.at('chest',.62)[1]-.10*np.clip(np.abs(p[:,0])-.05,-.01,.1)*-4,hy[1]-.118-.006*np.sin(p[:,0]*70)-p[:,1])),apr,off=.008,tris=360,lo=hy+[-.2,-.2,0],hi=hy+[.2,.32,.33])
    g.band('apronstring',hy+[0,.032,.05],(0,1,.0),.016,lambda p,n,k:(g.cl(p,n,('#a89870','#6a5a3a'),2),.1),off=.004,th=.005,n=24)
    b=g.on(hy+[0,.032,.05],(0,0,-1),.010); M=Mesh()
    for m in (-1,1): M+=slab([(0,-.004),(m*.050,-.022),(m*.056,.016),(0,.006)][::m],.008).rot(0,0,0).move(*b); M+=slab([(0,0),(m*.012,-.090),(m*.040,-.084)][::-m],.006).move(*b)
    c.mesh('bow',M,lambda p,n,k:(g.cl(p,n,('#a89870','#6a5a3a'),2),.1),bones=['hips','spine'])
    # a dead rat with its tail tied, for later, on the apron string; wooden spoon and key ring
    rt=g.on(hy+[0,.04,.05],(1,0,.35),.020); rat=(sphere('x',.022,7,5).scale(1,1.9,1).move(0,.055,0)+sphere('x',.015,6,4).scale(1,1.4,1).move(0,.125,.006)+tube('x',[(0,0,0),(.004,.03,0),(0,.062,0)],[.0022,.003,.005],4)+tube('x',[(.010,.150,.012),(0,.165,.012)],[.007,.002],4)+slab([(-.022,.120),(-.010,.112),(-.008,.128)],.004,.006)+slab([(.008,.128),(.010,.112),(.022,.120)],.004,.006))
    g.dangle('rat','hips',rt,rt-[0,.16,0],rat,lambda p,n,k:(np.where((p[:,1]<.045)[:,None],col_('#b07a6a'),mix(c_hair(p,n,'#7a6a58','#2e241c',(0,1,0)),'#7a1410',step(.135,.155,p[:,1])*.9)),.2),sp=(.12,.2,1.))
    H=tube('x',[(0,-.10,0),(0,.10,0),(0,.23,.0),(0,.262,.012)],[.0105,.0095,.0085,.0085],6); bowl=lathe('x',[(0,-.040),(.030,-.034),(.046,-.014),(.050,.004),(.045,.004),(.040,-.012),(.026,-.026),(0,-.030)],12).rot(0,0,0).move(0,.262,.062); g.hold('ladle','r',H+bowl,lambda p,n,k:(mix(c_metal(p,n,'#5c5e62','#5a3018',.35,2),'#5a3a14',np.maximum(step(.250,.232,p[:,1])*(p[:,2]>.02),((p[:,2]>.02)&(n[:,1]>.2)))*.6),.6))
    # the pie, steaming on her bun
    W=lambda y:g.hat_at((0,y,0)); R=FR(W(1)-W(0)); g.stick('pie',lathe('x',[(.0,0),(.036,.0),(.050,.018),(.053,.022),(.047,.028),(.022,.036),(0,.037)],14),lambda p,n,k:(mix(mix('#d09a48','#7a3e14',.35+.8*nz(p,30)),'#4a1010',np.maximum(step(.006,.003,np.abs(np.abs(p[:,0])-.012-.0*p[:,2])),step(.006,.003,np.abs(p[:,2])))*(np.hypot(p[:,0],p[:,2])<.030)*(n[:,1]>.5)),.3),W(.042),R,'head')
    fin(g); st=dict(pose={'hips@':(0,-.008,0),'spine':(-5,0,0)},arm_l=(16,44,46),arm_r=(26,40,52),breath=2.8,sway=5,idle=4.6,stride=.20,step=1.05,lift=.035,waddle=15,bob=.012,swing=10,lean=0,runlean=8,runstep=.60); biped_clips(c,**st)
    chop(c,st,'atk1',1.3,.55,.70,.8)
    key(c,st,'atk2',1.25,[K(0),K(.5,{'hips@':(0,-.04,-.08),'spine':(16,0,0),'head':(-10,0,0),'uparm_l':(20,0,30),'uparm_r':(20,0,-30),'jaw':(6,0,0)}),K(.66,{'hips@':(0,.02,.18),'spine':(-26,0,0),'head':(14,0,0),'uparm_l':(-30,0,60),'uparm_r':(-30,0,-60),'jaw':(26,0,0),'leg_l>':(0,0,.17),'leg_r>':(0,0,-.03,18)},'snap'),K(.82,{'hips@':(0,0,.15),'spine':(-18,0,0),'head':(10,0,0),'uparm_l':(-20,0,50),'uparm_r':(-20,0,-50),'leg_l>':(0,0,.17),'leg_r>':(0,0,-.03,18)}),K(1.25)],{'hit':.63})
    hat_off(g,st,'sig_hat',3.0,lift=.20,look=(-14,14,0)); return c
ALL=[grimm,gribbl,moblim]
