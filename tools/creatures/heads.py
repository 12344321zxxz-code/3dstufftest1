"""Heads that are not human, made by reshaping the human head mesh (human(..., warp=lizard(...))): one skin from snout to toes, no seam.
Every maker returns warp(head_origin, k) and leaves on it: .at(x,y,z) -> world point on the head after human() ran, .lip(u) -> points along the lip line for teeth.
Coordinates: metres at 1.75 m body height, origin = head bone, y up, z front."""
from creatures.anim import *
def _maker(land,form,eye,er,yaw,hinge,chin,W,L,off,S,**kw):
    T=lambda x,y,z:(A([x*W,y,z*L])+A(off))*S
    def warp(hd,k):
        warp.hd,warp.k=hd,k
        def sdf(p): return form(((p-hd)/(k*S)-A(off))/A([W,1,L]))*k*S*min(1,W,L)
        return dict(land={n:T(*v) for n,v in land.items()},sdf=sdf,eye=(T(*eye),er*S,yaw),hinge=T(*hinge),chin=T(*chin),**kw)
    warp.at=lambda x,y,z:warp.hd+T(x,y,z)*warp.k; warp.S=S; warp.eye=lambda s=1:warp.at(eye[0]*s,eye[1],eye[2]); warp.er=er*S; return warp
def lizard(L=1.,W=1.,jaw=1.,size=1.,off=(0,-.050,.018),brow=1.,snout=1.,dewlap=0.,ridge=1.,nostril=1.,form=None,land={}):
    """long lizard skull. L length, W width, jaw = depth of the jaw, brow = bony ridge over the eyes, snout = thickness of the muzzle, dewlap = throat fold, form(a,d) -> d = own changes in head units"""
    ld={'nose':(0,.092,.226),'nose_l':(.020,.086,.208),'bridge':(.005,.106,.168),'glabella':(0,.142,.090),'brow_l':(.052,.152,.082),'brow_out_l':(.080,.143,.050),'lip_up':(0,.054,.226),'lip_low':(0,.040,.208),'lipup_l':(.038,.056,.182),'corner_l':(.074,.048,.040),'liplow_l':(.034,.036,.172),
        'chin':(0,.004,.186),'jawtip':(0,-.006,.150),'throat':(0,-.014,.045),'jaw_l':(.074,.018,-.004),'cheekbone_l':(.074,.090,.060),'cheek_l':(.082,.068,.022),'temple_l':(.084,.116,.030),'forehead_l':(.024,.162,.040),'crown':(0,.170,-.012),'side_l':(.066,.140,-.016),'occiput':(0,.112,-.112),'ear_top_l':(.088,.100,-.030),'ear_out_l':(.090,.080,-.036),'earlobe_l':(.084,.056,-.026),**land}
    def f(a):
        q=sym(a); x=np.abs(a[:,0]); s_=snout
        d=ell(a,(0,.092,-.020),(.076,.078,.094)); d=smin(d,chain(a,[(0,.092,.050),(0,.080,.130),(0,.070,.196)],[.064*s_,.048*s_,.031*s_],.02),.03); d=smin(d,chain(q,[(.030,.150,.005),(.058,.146,.052),(.046,.114,.112),(.020,.092,.190)],[.018*brow,.0215*brow,.0135,.0115],.012),.010)
        d=smin(d,ell(q,(.066,.080,.012),(.028,.034,.042)),.022); d=smin(d,chain(q,[(.036,.058,.184),(.056,.056,.110),(.076,.057,.036)],[.0105,.0125,.015],.01),.008)
        j=chain(a,[(0,.030,.010),(0,.014,.100),(0,.012,.176)],[.050,.041,.026],.02); j=smin(j,chain(q,[(.066,.038,-.004),(.056,.018,.080),(.030,.012,.168)],[.026*jaw,.019*jaw,.014],.015),.014); d=smin(d,j,.007)
        d=smin(d,cap(a,(0,.040,-.030),(0,-.075,-.075),.058,.066),.04)
        if ridge: d=smin(d,chain(a,[(0,.168,.020),(0,.142,.088),(0,.112,.160),(0,.100,.205)],[.010*ridge,.0085*ridge,.007*ridge,.005],.01),.012)
        if dewlap: d=smin(d,chain(a,[(0,.004,.120),(0,-.030,.060),(0,-.075,.015)],[.012,.026*dewlap,.032*dewlap],.02),.02)
        if nostril: d=smax(d,-sd_sphere(q,(.020,.096,.212),.0075*nostril),.004)
        d=smin(d,smax(ell(q,(.086,.078,-.030),(.010,.026,.030)),-ell(q,(.097,.078,-.024),(.012,.018,.020)),.004),.006)       # rim and hollow of the ear drum
        return d if form is None else form(a,d)
    w=_maker(ld,f,(.062,.118,.070),.0262,24,(0,.028,-.012),(0,-.006,.150),W,L,off,.946*size)
    w.lip=lambda u,low=False:(w.at(np.sign(u)*np.interp(abs(u),[0,.25,.6,1],[.004,.030,.052,.070]),(.041 if low else .052)+.0,np.interp(abs(u),[0,.25,.6,1],[.219,.192,.120,.050])-(.006 if low else 0))); return w
def sheep(L=1.,W=1.,size=1.,off=(0,-.035,.015),roman=1.,muzzle=1.,form=None,land={}):
    """sheep or goat skull: deep narrow face, roman nose, eyes on the sides, slit nostrils, split lip. ears and horns are parts of their own (roots: warp.ear(s), warp.horn(s))"""
    ld={'nose':(0,.060,.216),'nose_l':(.020,.056,.202),'bridge':(.005,.112,.150),'glabella':(0,.150,.092),'brow_l':(.048,.150,.074),'brow_out_l':(.070,.140,.040),'lip_up':(0,.028,.208),'lip_low':(0,.016,.196),'lipup_l':(.026,.028,.186),'corner_l':(.042,.030,.128),'liplow_l':(.024,.014,.178),
        'chin':(0,-.010,.186),'jawtip':(0,-.018,.160),'throat':(0,-.030,.050),'jaw_l':(.052,-.002,.024),'cheekbone_l':(.062,.090,.060),'cheek_l':(.056,.050,.060),'temple_l':(.074,.120,.022),'forehead_l':(.026,.178,.040),'crown':(0,.186,-.014),'side_l':(.064,.150,-.020),'occiput':(0,.120,-.100),'ear_top_l':(.078,.128,-.026),'ear_out_l':(.080,.108,-.032),'earlobe_l':(.074,.086,-.026),**land}
    def f(a):
        q=sym(a); d=ell(a,(0,.110,-.010),(.072,.080,.092)); d=smin(d,chain(a,[(0,.106,.050),(0,.078+.010*roman,.120),(0,.044,.184)],[.056,.042,.034*muzzle],.02),.03); d=smin(d,chain(a,[(0,.150,.062),(0,.118+.008*roman,.118),(0,.078+.004*roman,.176)],[.022,.020,.017],.015),.018)
        d=smin(d,chain(q,[(.036,.164,.020),(.058,.146,.052),(.044,.118,.086)],[.018,.020,.012],.012),.012); d=smin(d,chain(q,[(.054,.060,.012),(.046,.030,.070),(.028,.022,.150)],[.030,.026,.020],.02),.02)
        d=smin(d,chain(a,[(0,.010,.080),(0,.000,.150),(0,.004,.184)],[.030,.022,.017],.015),.010); d=smin(d,ell(q,(.016,.042,.190),(.018*muzzle,.018,.020)),.010); d=smax(d,-chain(q,[(.012,.056,.214),(.022,.062,.200)],[.0045,.0035],.003),.004); d=smax(d,-cap(a,(0,.046,.222),(0,.026,.218),.0030),.004)
        d=smin(d,cap(a,(0,.050,-.020),(0,-.080,-.070),.054,.064),.04); return d if form is None else form(a,d)
    w=_maker(ld,f,(.060,.124,.056),.0225,52,(0,.034,-.004),(0,-.018,.160),W,L,off,.946*size)
    w.ear=lambda s=1:w.at(s*.072,.122,-.024); w.horn=lambda s=1:w.at(s*.040,.182,.004)
    w.lip=lambda u,low=False:w.at(np.sign(u)*np.interp(abs(u),[0,.4,1],[.003,.022,.040]),.018 if low else .026,np.interp(abs(u),[0,.4,1],[.198,.184,.128])); return w
def fangs(c,w,n=26,l=(.010,.014),r=.0042,col_=('#cdb87c','#4a3416'),gap=.12,big=(.16,.30,1.5),low=.75,seed=1,lean=.0):
    """crooked teeth along the lips of a warped head; upper ones hang over the lower lip"""
    g=np.random.default_rng(seed); T,T2=Mesh(),Mesh(); k=w.k*w.S; y=A([0,1.,0])
    for i in range(n):
        u=(i+.5)/n*2-1; b=l[0]+l[1]*g.random()**2; b*=big[2] if big[0]<abs(u)<big[1] else 1; b*=k; o=unit(A([np.sign(u)*.4,0,.5]))*.002*k; j=A([g.normal(0,.0012),0,g.normal(0,.0012)])*k
        if g.random()>gap: p=w.lip(u); T+=tube('x',[p+y*.008*k-o,p-y*.002*k+o*.4+j,p-y*b+o*1.2+j*2-A([0,0,lean*b])],[r*k,r*.88*k,.0004],5)
        if g.random()<low: p=w.lip(u*.97,True); T2+=tube('x',[p-y*.008*k-o*2.5,p+y*.001*k-o*1.5+j,p+y*b*.9-o+j*2],[r*k,r*.8*k,.0004],5)
    tp=lambda p,n_,q:(mix(col_[0],col_[1],np.clip(.35+.7*nz(p,90,seed),0,1)),.6); c.mesh('teeth_up',T,tp,rigid='head',dens=.7); c.mesh('teeth_low',T2,tp,rigid='jaw',dens=.7)

def reptile_skin(c,back='#5a5040',belly='#a39a7c',dark='#1c1a18',warm='#8a5a3c',lip='#7a4440',size=.0105,seed=0,wet=.35,bands=1.,stone=None,extra=None):
    """painted reptile hide. every scale has its own tone, dark gaps and a lit top; bands across back, limbs and tail; broad plates on the belly; warm folds. returns (paint, bump) for human(paint=..,bump=..) and parts"""
    H=c.H/1.75; sz=size*H; hy=c.h('hips')
    def big(p,n): return np.clip(.35+.9*step(-.1,.6,-n[:,2]+.35*np.abs(n[:,0])+.4*n[:,1])+.4*nz(p,7/H,seed+4),0,1)
    def belly_(p,n):
        q=(p-hy)/H; t=step(-.10,.02,q[:,1])*step(.62,.50,q[:,1]); return t*step(.18,.70,n[:,2]-.35*np.abs(n[:,0])+.10*nz(p,8/H,seed))*step(.175,.125,np.abs(q[:,0]))
    def bump(p):
        f1,f2,_=worley(p/sz+.18*np.stack([noise3(p/sz*.5+o) for o in(1,5,9)],1)); g1,g2,_=worley(p/(sz*.46)); return sz*(.17*np.clip((f2-f1)*2.4,0,1)**.8+.055*np.clip((g2-g1)*2.4,0,1))
    def paint(p,n,k):
        f1,f2,i=worley(p/sz+.18*np.stack([noise3(p/sz*.5+o) for o in(1,5,9)],1)); g1,g2,j=worley(p/(sz*.46)); e=np.clip((f2-f1)*2.6,0,1); e2=np.clip((g2-g1)*2.6,0,1); b=big(p,n); q=(p-hy)/H
        w=nz(p,3.2/H,seed)*1.1+nz(p,11/H,seed+1)*.5; along=q[:,1]*7.5+.9*w; bd=step(.15,.75,np.sin(along*np.pi)+.55*w)*bands; m=np.clip(.45+.9*w,0,1)
        r=mix(back,mix(back,warm,.55),m); r=mix(r,dark,np.clip(bd*.78*np.clip(b+.25,0,1)+.35*step(.2,.8,nz(p,24/H,seed+2)),0,.9)); r=r*(.84+.30*i)[:,None]*(.94+.12*j)[:,None]; r=mix(r,mix(belly,warm,.35),np.where(i>.93,.30,0)*b)
        bl=belly_(p,n); y=(p[:,1]/H*46+.35*nz(p,9/H,seed+7))%1; x=((p[:,0]/H*26+(np.floor(p[:,1]/H*46)%2)*.5)+.25*nz(p,12/H,seed+6))%1; pl=step(0,.16,np.minimum(y,1-y))*step(0,.09,np.minimum(x,1-x)); vb=belly*1 if not isinstance(belly,str) else belly
        s_=mix(mix(vb,warm,.30+.5*np.clip(nz(p,6/H,seed+8)+.2,0,1)),back,.25*m); s_=s_*(.55+.45*pl)[:,None]*(.90+.18*j)[:,None]; r=r*(.62+.38*e)[:,None]*(.90+.10*e2)[:,None]; r=mix(r,s_,bl*.92)
        fo=np.clip(-k.cav*.9-.45*k.form[:,1],0,1) if hasattr(k,'form') else np.clip(-k.cav,0,1); r=mix(r,mix(lip,dark,.35),fo*.55); rg=np.clip(.6*k.form[:,1]+.3*k.form[:,2],0,1) if hasattr(k,'form') else 0*fo; r=r*(1+.35*rg)[:,None]
        if getattr(k,'skin',None) is not None: l=lum(k.skin); r=r*np.clip(l/(l.mean()+1e-6),.75,1.2)[:,None]
        g=np.clip(wet*(.45+.55*e)+.25*nz(p,16/H,seed+3),.05,.9)
        if stone is not None: w=np.clip(stone(p,n),0,1)*step(-.15,.25,nz(p,7/H,seed+5)+.3); st=photo(p,n,'stone_wall',1.1); r=mix(r,st*1.05*(.6+.4*e)[:,None],w*.88)
        dr=step(.42,.75,noise3(p*[48,2.6,48]/H+seed)); r=r*(1-.22*dr*(1-bl*.5))[:,None]; g=np.clip(g+.35*dr*wet,.05,.95)
        if extra: r,g=extra(p,n,k,r,g)
        return r,g
    return paint,bump
