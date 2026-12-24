"""Statues, carved faces, idols. Everything is sculpted in code from signed distance fields.
Free-standing figures: base on y=0, centred, facing +z.  WALL RELIEFS (root_face, gawping_face, face_*, lizard_god_altar): base on y=0,
centred on x, flat back on the plane z=0, growing towards +z -> put them on the wall surface and yaw them to the wall normal."""
from holelib import *
from props._carve import *
from props._carve import _big_parts

# ===================================================================== the humanoid rig (natural size, metres: eyes 1.66, crown of head 1.78)
def head_sdf(p,w=1.,gaunt=.2,nose=1.,hook=0.,brow=1.,sad=0.,smile=0.,lids=.35,age=.3,jaw=1.,mouth=0.,wink=None,ear=1.,fem=False,neck=True,noseoff=False,seed=0):
    """p in head space: y=0 is the eye line, +z the face"""
    p=p/[w,1,1]; p=p+.0016*np.stack([noise3(p*22+seed*9.1+o) for o in (0,31,67)],1)
    q=sym(p); x,y,z=q.T
    d=smin(ell(p,(0,.034,-.012),(.076,.088,.099)),ell(p,(0,-.034,.024),(.059,.08,.061)),.035)
    j=.046 if fem else .05
    d=smin(d,cap(q,(j*jaw,-.052,-.002),(.008,-.097,.05),.019*jaw,.02),.03)
    d=smin(d,ell(q,(.044,-.021,.052),(.021,.015,.021)),.018)                                # cheekbones
    d=smin(d,ell(p,(0,-.103,.066),(.017*jaw+.003,.016,.015)),.022)                           # chin
    if gaunt>.2: d=smax(d,-ell(q,(.068-.010*gaunt,-.056,.064),(.017,.029,.022)),.022)
    b=.0085 if fem else .0125
    d=smin(d,chain(q,[(.006,.021+sad*.012,.084),(.03,.029+sad*.003,.0775),(.056,.017-sad*.008,.052)],[b*brow,b*brow*.95,b*.6]),.013)
    d=smax(d,-ell(q,(.0315,.001,.0945),(.0235,.0155,.0245)),.012)                             # sockets
    ey=(.0305,-.001,.0625); R=.0172
    d=smin(d,sd_sphere(q,ey,R),.004)
    if wink is not None: lids=np.where(p[:,0]<0,wink,lids)
    yu=.0078-.0125*lids-sad*.10*(x-.03)-11*(x-.03)**2; yl=-.0078+6*(x-.03)**2
    lid=sd_sphere(q,ey,R+.0036); d=smin(d,np.minimum(smax(lid,-(y-yu),.0015),smax(lid,y-yl,.0015)),.002)
    # nose
    h=.007*hook
    nb=chain(p,[(0,.018,.0815),(0,-.008,.094+h),(0,-.037,.1035+.006*nose-(.004 if fem else 0))],[.0078,.0085,.0122 if not fem else .0095])
    na=smin(nb,sd_sphere(q,(.0128,-.0415,.0895),.0088 if not fem else .0072),.008)
    if noseoff: na=smax(na,z-.0935+.004*noise3(p*90),.002)
    d=smin(d,na,.009); d=cut(d,sd_sphere(q,(.0078,-.0515,.0965),.0042),k=.004)
    # mouth
    d=smin(d,ell(p,(0,-.066,.0655),(.033,.024,.0245)),.02)
    s=.010*smile; lp=1.15 if fem else 1.
    up=chain(q,[(0,-.0632,.0905),(.009,-.0612,.0893),(.026,-.0672+s,.0765)],[.0052*lp,.0054*lp,.003]); lo_=chain(q,[(0,-.0755-mouth*.012,.0880),(.012,-.0745-mouth*.010,.0855),(.024,-.0695+s,.0765)],[.0068*lp,.0062*lp,.003])
    d=smin(d,np.minimum(up,lo_),.004)
    d=cut(d,chain(q,[(0,-.0684,.0960),(.014,-.0680+s*.3,.0905),(.031,-.0690+s*1.25,.0765)],[.0024,.0024,.002]),k=.0035)
    if mouth: d=cut(d,ell(p,(0,-.0705-mouth*.003,.088),(.017,.0095*mouth,.03)),k=.005)
    if age:
        d=cut(d,chain(q,[(.0185,-.040,.0935),(.031,-.062,.0815),(.034,-.082,.070)],[.003,.0035,.002]),k=.012*age+.001)          # naso-labial
        d=d+.0016*age*np.sin(y*430+6*noise3(p*18))*step(.034,.045,y)*step(.085,.07,y)*step(.05,.075,z)                              # forehead lines
        d=cut(d,cap(q,(.017,-.0165,.0835),(.037,-.0225,.0755),.0022),k=.006*age+.001)                                               # eye bags
    e=ell(q,(.0775,-.012,-.012),(.0085*ear,.031*ear,.0175*ear)); e=cut(e,ell(q,(.0865,-.008,-.007),(.0065,.019,.0095)),k=.004); d=smin(d,e,.006)
    if neck:
        n=cap(p,(0,-.07,-.022),(0,-.24,-.04),.047 if not fem else .041,.056 if not fem else .046); n=smin(n,cap(q,(.055,-.055,-.02),(.012,-.20,.004),.011,.012),.014); d=smin(d,n,.02)
    return d
def beard_sdf(p,L=.2,w=.056,fork=0.,curl=0.,part=0.,stache=1.,seed=0,rake=230.):
    x,y,z=p.T; q=sym(p); t=np.clip((-.078-y)/L,0,1); wx=w*(1+.22*np.sin(t*3.1))*(1-t**2.6)+.006; wz=.034*(1-.55*t)+.004; cz=.058+.012*t
    xx=np.abs(x)-fork*w*.62*step(.35,.95,t); xx=np.where(fork*t>.2,xx,x)
    d=(np.sqrt((xx/wx)**2+((z-cz)/wz)**2)-1)*np.minimum(wx,wz)*.85; d=smax(d,y+.070,.012); d=smax(d,-(y+.078+L),.02)
    d=smin(d,chain(q,[(.066,-.012,.008),(.061,-.05,.026),(.036,-.092,.052)],[.013,.022,.026]),.018)
    ph=x*rake/(1-.45*t)+1.6*np.sin(y*15+seed)*(1+t)+1.6*noise3(p*[13,7,13]+seed*3.3)
    g=fold(ph)
    if curl: g=(1-curl)*g+curl*fold(ph)*fold(y*210+2.*np.floor(ph/(2*np.pi)))
    d=d-.0085*(g-.55)
    d=smax(d,-ell(p,(0,-.0685,.105),(.021,.0125,.034)),.004)
    if stache:
        m=chain(q,[(.003,-.0545,.098),(.024,-.059,.0915),(.043,-.077,.074),(.047,-.077-.055*stache,.066)],[.0068,.0092,.0085,.003],.006)
        d=np.minimum(d,m-.0028*(fold(p[:,0]*300+p[:,1]*260*np.sign(p[:,0]))-.5))
    return d
def hair_sdf(p,L=.2,vol=1.,rake=22,seed=0,part=True,back=True,line=.0):
    """long hair with a middle parting"""
    x,y,z=p.T; q=sym(p)
    d=ell(p,(0,.036,-.02),(.086*vol,.095,.108)); d=smax(d,-ell(p,(0,-.045+line,.115),(.069,.105,.082)),.012)
    f=chain(q,[(.074,.03,-.005),(.086*vol,-.05,-.018),(.094*vol,-.06-L*.6,-.012),(.082,-.06-L,.012)],[.022,.028,.027,.010],.02); d=smin(d,f,.03)
    if back: d=smin(d,chain(p,[(0,.0,-.06),(0,-.12,-.085),(0,-.08-L*1.1,-.095)],[.07,.062,.035],.03),.04)
    th=np.arctan2(x,z+.02); ph=th*rake+1.5*np.sin(y*13+seed+np.sign(x))+1.2*noise3(p*9+seed)
    d=d-.0075*(fold(ph)-.55)
    if part: d=d+.006*np.exp(-(x/.006)**2)*step(.05,.09,y)
    return d
def veil_sdf(p,L=.3,spread=.10,open_=.064,seed=0,n=17,amp=.012,peak=0.):
    """hood or veil over head and shoulders, open in front"""
    x,y,z=p.T; t=np.clip((.02-y)/(L+.02),0,1)
    d=ell(p,(0,.030,-.018),(.096,.104+peak*.02,.118)); a=.094+spread*t**1.25; b=.108+spread*.55*t; cz=-.02-.015*t
    d2=(np.sqrt((x/a)**2+((z-cz)/b)**2)-1)*np.minimum(a,b); d2=smax(d2,y-.03,.04); d2=smax(d2,-(y+L)+.012*np.sin(np.arctan2(x,z)*7+seed),.012); d=smin(d,d2,.03)
    if peak: d=smin(d,cap(p,(0,.09,-.05),(0,.13,-.11),.045,.012),.05)
    th=np.arctan2(x,z-cz); d=d-(amp*step(0,.7,t)+.003)*(fold(n*th+1.6*noise3(np.stack([np.sin(th)*1.5,y*6,np.cos(th)*1.5],1)+seed*4.4)*2)-.55)
    face=np.maximum(chain(p,[(0,.012,.12),(0,-.05,.115),(0,-L*1.1-.02,.17)],[open_,open_*.98,open_*(.55+.5*spread/.1)],.03),-(z-.028))
    return smax(d,-face,.010)
def hand(mat,W,f,n,side,curl=.3,spread=.12,s=1.12,tris=260,thumb=.5,web=False,claw=False,fat=1.):
    """side: +1 = the figure's left (+x) hand, -1 = right. f = finger direction, n = where the palm looks. curl 0..1 (or 4 values)"""
    c=np.broadcast_to(curl,(4,)).astype(float); segs=[]
    for i in range(4):
        b=A([.0305-.0205*i,.088-[.002,0,.004,.013][i],0]); L=[.074,.083,.077,.06][i]; r=[.0098,.01,.0096,.0084][i]*fat; a=0; sp=(1.5-i)*spread; pts=[b]
        for k,fr in enumerate((.45,.31,.24)):
            a+=c[i]*math.radians([68,86,58][k])+.05; v=A([math.sin(sp)*math.cos(a),math.cos(sp)*math.cos(a),math.sin(a)]); pts.append(pts[-1]+v*L*fr)
        segs.append((pts,[r,r*.96,r*.88,r*(.72 if not claw else .25)]))
    T0=A([.026,.018,.006]);T1=A([.05+.008*(1-thumb),.052,.012+.016*thumb]);T2=A([.052-.012*thumb,.083,.018+.028*thumb]);T3=A([.050-.026*thumb,.105,.022+.036*thumb])
    def sdf(q):
        d=smin(sd_box(q,(.002,.047,-.001),(.0385,.043,.0125),.012),ell(q,(.022,.03,.008),(.02,.03,.013)),.012); d=smin(d,cap(q,(0,-.06,0),(0,.012,0),.026,.024),.016); g=None
        for pts,rs in segs:
            e=chain(q,pts,rs,.004); g=e if g is None else smin(g,e,.004)
            d=smin(d,sd_sphere(q,pts[0]+[0,.001,-.004],.0095),.006)
            if web and pts is not segs[0][0]: g=np.minimum(g,sd_tri(q,last[0],last[2]*.6+last[3]*.4,pts[0])-.003); g=np.minimum(g,sd_tri(q,pts[0],pts[2]*.6+pts[3]*.4,last[2]*.6+last[3]*.4)-.003)
            last=pts
        return smin(smin(d,g,.007),chain(q,[T0,T1,T2,T3],[.017,.0135,.0115,.009 if not claw else .003],.006),.010)
    allp=np.vstack([np.vstack([a for a,_ in segs]),[T1,T2,T3],[[-.045,-.06,-.03],[.045,0,.03]]]); m=carve(mat,sdf,allp.min(0)-.015,allp.max(0)+.015,.0052,tris,uv=False)
    R=frame(f,n)
    if side>0: m=m.scale(-1,1,1)
    return m.scale(s).map(lambda v:v@R.T+A(W,float))

# robes: half width / half depth / centre z by height
ROBE={'king':([0,.04,.3,.6,.95,1.08,1.24,1.38,1.455,1.50,1.56],[.335,.325,.275,.245,.215,.182,.202,.215,.185,.10,.062],[.265,.258,.215,.19,.165,.140,.150,.142,.112,.082,.062],[.03,.03,.02,.01,0,.0,.0,-.005,-.015,-.02,-.02]),
      'queen':([0,.04,.3,.6,.93,1.10,1.18,1.32,1.43,1.485,1.56],[.285,.27,.215,.195,.192,.137,.145,.172,.152,.072,.046],[.25,.24,.19,.165,.158,.112,.118,.122,.098,.066,.05],[.02,.02,.01,.0,-.01,.0,.0,-.0,-.015,-.025,-.025]),
      'tunic':([.50,.54,.7,.95,1.08,1.24,1.38,1.455,1.50,1.56],[.262,.255,.225,.200,.172,.200,.215,.185,.098,.060],[.21,.205,.185,.155,.135,.150,.142,.112,.080,.06],[.01,.01,.005,0,0,0,-.005,-.015,-.02,-.02])}
def ring(p,Y,a,b,cz,inf=0.):
    """signed distance-ish to an elliptical column whose radii change with height"""
    x,y,z=p.T; a=np.interp(y,Y,a)+inf; b=np.interp(y,Y,b)+inf; z=z-np.interp(y,Y,cz); r=np.sqrt((x/a)**2+(z/b)**2)+1e-6; return (r-1)*r/(np.sqrt((x/a/a)**2+(z/b/b)**2)+1e-6),np.arctan2(x/a,z/b)
def body_sdf(p0,F):
    """F: dict(kind,n folds,amp,knee,sway,belt,cloak,cape,panel,arms,...)"""
    g=F.get; sw=g('sway',.0); y=p0[:,1]
    p=p0.copy(); p[:,0]-=sway(y,sw); x,z=p[:,0],p[:,2]; q=sym(p); s=g('seed',0)
    K=ROBE[g('kind','king')]; Y,a,b,cz=[A(t,float) for t in K]; bw=g('bulk',1.); a=a*bw; b=b*bw; bot=g('hem',Y[0]); yb=g('belt',1.08)
    base,th=ring(p,Y,a,b,cz); n=g('n',12)
    wob=noise3(np.stack([np.sin(th)*1.3,y*1.5,np.cos(th)*1.3],1)+s*5.3); wob2=noise3(np.stack([np.sin(th)*2.1,y*2.6,np.cos(th)*2.1],1)+s*2.9+40)
    ph=n*th+2.4*wob+s; drop=np.clip((yb-y)/(yb-bot),0,1)
    am=1.55*g('amp',.034)*(.18+.82*drop**.8)*(y<yb+.03)*step(yb+.01,yb-.05,y)
    kn=g('knee',0); kd=None
    if kn:
        kc=A([.095*kn,.56,.135]); kd=np.exp(-((x-kc[0])/.095)**2-((y-kc[1]-.05)/.21)**2)*(z>0); am=am*(1-.85*kd); ph=ph+1.4*kd*np.sign(x-kc[0])
    f1=fold(ph); f2=fold(ph*.5+1.3+wob2*2)
    d=base-am*(f1-.6)-am*.55*(f2-.5)
    if kn: d=smin(d,cap(p,(.10*kn,.93,.02),(.10*kn,.56,.125*bw+.02),.082,.06),.09); d=smin(d,cap(p,(.10*kn,.56,.125*bw+.02),(.11*kn,.06,.09),.055,.05),.10)
    # chest: U shaped folds slung between the shoulders + pulls above the belt
    up=step(yb+.03,yb+.12,y)
    if g('uf',.010):
        r=np.sqrt((x*.9)**2+(y-1.66)**2); d=d-1.6*g('uf',.010)*(fold(r*50+1.2*wob2)-.55)*up*step(1.47,1.40,y)*step(-.02,.05,z)
        d=d-.008*(fold(n*1.3*th+wob*2)-.5)*step(yb+.16,yb+.03,y)*(y>yb)
    if g('fem'): d=smin(d,ell(q,(.068,1.285,.085),(.058,.064,.062)),.045)
    if g('chest'): d=smin(d,ell(q,(.085,1.33,.075),(.09,.075,.06)),.05)
    d=smax(smax(d,bot-y+.006*np.sin(th*9+s)*(bot>.1),.012),y-g('top',1.57),.01)
    if g('panel'):
        w=g('panel'); ed=np.abs(np.abs(x)-w+.012)-.006
        pl=np.maximum(np.maximum(np.abs(x)-w-.012*step(yb,.3,y),base-.030-.018*drop),np.maximum(g('panely',.34)-y+np.abs(x)*.5*g('point',0),y-yb)); pl=np.where(z>0,pl,1.); pl=pl-.004*(np.sin(y*46)*np.sin(x*np.pi/w*1.5)>.2); d=np.minimum(d,pl-.004); d=np.where(z>0,np.minimum(d,smax(np.maximum(ed,base-.040-.018*drop),np.maximum(g('panely',.34)-y,y-yb),.004)),d)
    if g('belt',1): d=smin(d,smax(base-.016,np.abs(y-yb)-.021,.010),.004)
    if g('cape'):                                                                  # short shoulder mantle
        yc=g('cape'); cy=[yc-.02,yc+.05,1.42,1.475,1.53]; cd,ct=ring(p,cy,[.262*bw,.262*bw,.226*bw,.135,.066],[.176*bw,.176*bw,.142*bw,.10,.066],[.0,.0,-.01,-.02,-.02])
        cd=cd-.013*(fold(15*ct+wob*2)-.5)*step(1.5,1.38,y); cd=smax(cd,yc+.014*np.cos(ct*8)-y,.008); cd=smax(cd,y-1.53,.02); d=smin(d,cd,.006)
    if g('cloak'):
        oy=g('open',.17); cy=[0,.05,.5,1.0,1.3,1.42,1.475,1.54]; k=g('cloak',1.); cd,ct=ring(p,cy,A([.40,.385,.335,.285,.262,.232,.15,.085])*k*bw,A([.335,.325,.265,.215,.178,.15,.11,.082])*k*bw,[-.02,-.02,-.02,-.02,-.01,-.015,-.02,-.02])
        ca=.062*np.clip(1.40-y,0,1)**.7; cph=11*ct+2.6*wob+1.7*s; cd=cd-ca*(fold(cph)-.6)-ca*.5*(fold(cph*.5+wob2*2)-.5)
        gap=np.maximum(np.abs(x+.0*z)-(oy*np.clip(1.50-y,0,1)**.45+.02*wob),-z+.01); cd=smax(cd,-gap,.018); cd=smax(cd,np.maximum(y-1.53,g('cloaky',0.)+.012*np.sin(ct*6)-y),.012)
        d=smin(d,cd,.008)
    if g('kind')!='tunic' and bot<.1:
        for sg in (-1,1): d=smin(d,smax(ell(p,(sg*.095,.028,.235*bw+(.035 if sg==kn else 0)),(.045,.048,.10)),-y,.005),.012)
    for i,l in enumerate(g('legs',())): d=smin(d,leg_sdf(p,*l),.03)
    for sg,arm in ((1,g('L')),(-1,g('R'))):
        if arm is None: continue
        d=smin(d,arm_sdf(p,sg,arm,F,s),arm.get('k',.028))
    d=d-worn(p0,g('wear',.004),11,s)
    for i,(c,r) in enumerate(g('chips',())): d=chip(d,p0,c,r,s+i)
    if g('cutfn'): d=g('cutfn')(p0,d)
    return d
def sway(y,sw): return sw*(np.interp(y,[0,.5,.95,1.3,1.5,1.8],[0,.5,1,.35,-.15,-.3]))
def arm_pts(sg,arm,F):
    S=A([sg*F.get('sh',.195)*F.get('bulk',1.),1.415,-.012]); W=A(arm['w'],float); pole=A(arm.get('pole',(sg*.5,-1,-.45)),float); return (S,)+ik(S,W,.295,.265,pole)
def arm_sdf(p,sg,arm,F,s=0):
    S,E,W=arm_pts(sg,arm,F); st=arm.get('sleeve',F.get('sleeve','wide')); x,y,z=p.T; u=(W-E)/np.linalg.norm(W-E); v=(E-S)/np.linalg.norm(E-S); t=np.clip((p-E)@u/.265,0,1)
    if st=='bare':
        d=U(.03,ell(p,S+A([sg*.005,-.01,0]),(.066,.075,.066)),cap(p,S,E,.050,.041)); d=smin(d,ell(p,S*.45+E*.55+A([0,0,.014]),(.045,.075,.045)),.03); d=smin(d,chain(p,[E,E+u*.08,W],[.041,.044,.028],.02),.02); return d
    if st=='mail':
        d=smin(cap(p,S,E,.066,.052),cap(p,E,W-u*.02,.05,.038),.02); return d-.003*np.sin(((p-S)@v)*330)*(np.abs(((p-E)@u))<9)
    d=smin(cap(p,S,E,.072,.060),cap(p,E,W-u*.015,.058,.046 if st=='tight' else .062),.03); al=(p-S)@v; d=d-.007*(fold(al*95+2*noise3(p*9+s))-.5)*step(.05,.12,al)*step(.36,.25,al)
    if st=='wide':
        D=A([0,-1.,0]); hang=arm.get('hang',.27); h=sd_tri(p,E+D*.02,W-u*.03,(W*.72+E*.28)+D*hang)-.020; d=smin(d,h-.011*(fold(((p-W)@u)*70+y*18+2*noise3(p*7+s))-.5),.045)
        d=smax(d,-cap(p,W-u*.02,W+u*.05,.036,.045),.008)
    else: d=smin(d,smax(cap(p,E,W-u*.012,.055,.052)-.006,-((p-W)@u+.045),.006),.004)
    return d

# ------------------------------------------------------------------ hard-edged regalia (real polygons stay crisp)
def crown(mat,kind=0,r=.088,rz=1.17,h=.07,y=.055,tilt=-6,seed=0):
    """head space. 0 tall points, 1 closed arches with orb, 2 fillet with stones, 3 fleurons, 4 tiered tiara, 5 rays, 6 leaf wreath"""
    m=Mesh(); band=lambda r,y0,y1,t=.007:lathe(mat,[(r,y0),(r+t,y0+.003),(r+t,y1-.003),(r,y1),(r-t*.6,y1),(r-t*.6,y0)],16)
    st=lambda a,rr,yy,s=.010:lathe(mat,[(s,0),(s*.7,s*.7),(0,s)],5).rot(90).move(0,yy,rr).rot(0,a)
    def spike(a,rr,y0,w,hh,t=.006,lean=0,b=.0):
        P=[(-w/2,y0,0),(w/2,y0,0),(w/2*(.35+b),y0+hh*.55,0),(0,y0+hh,0),(-w/2*(.35+b),y0+hh*.55,0)]; q=Mesh()
        V=[(x_,y_,t) for x_,y_,_ in P]+[(x_,y_,-t) for x_,y_,_ in P]; q.add(mat,V,[[0,1,2],[0,2,4],[4,2,3],[5,7,6],[5,9,7],[9,8,7],[1,6,7],[1,7,2],[2,7,8],[2,8,3],[3,8,9],[3,9,4],[4,9,5],[4,5,0]],[(x_/2,y_/2) for x_,y_,_ in V]); return q.rot(lean).move(0,0,rr).rot(0,a)
    if kind==0:
        m+=band(r,0,.034); N=8
        for i in range(N): m+=spike(i*360/N,r+.002,.03,.05,h*(1.25 if i%2==0 else .8),lean=6); m+=st(i*360/N,r+.008,.017,.008)
    elif kind==1:
        m+=band(r,0,.036)
        for i in range(4): a=i*90; m+=tube(mat,[(math.sin(t)*(r+.004)*1.0 if 0 else 0,.03+math.sin(t)*.085,math.cos(t)*(r+.004)) for t in np.linspace(0,math.pi/2,6)],[.012,.013,.013,.012,.011,.01],5,flat=.6).rot(0,a); m+=spike(a+45,r+.002,.03,.045,.045,b=.5); m+=st(a+45,r+.009,.018,.009)
        m+=sphere(mat,.021,8,6).move(0,.105,0); m+=spike(0,0,.14,.03,.035,.005,b=.4)
    elif kind==2:
        m+=band(r,0,.022,.006)
        for i in range(9): m+=st(i*40,r+.006,.011,.0095 if i else .015)
    elif kind==3:
        m+=band(r,0,.03)
        for i in range(6): a=i*60; m+=spike(a,r+.002,.026,.022,.07,b=1.2,lean=5); m+=st(a,r+.012,.062,.013); m+=st(a-9,r+.008,.052,.009); m+=st(a+9,r+.008,.052,.009); m+=spike(a+30,r+.002,.026,.03,.03,lean=5)
    elif kind==4:
        for i,(rr,y0,hh) in enumerate([(r,0,.05),(r*.93,.045,.05),(r*.82,.09,.055)]):
            m+=lathe(mat,[(rr,y0),(rr+.007,y0+.004),(rr+.002,y0+hh-.012),(rr+.008,y0+hh-.004),(rr*.8,y0+hh)],18)
            for j in range(10): m+=st(j*36+i*18,rr+.005,y0+hh*.45,.007)
        m+=lathe(mat,[(r*.62,.14),(r*.5,.165),(.02,.185),(.024,.2),(0,.212)],12)
    elif kind==5:
        m+=band(r,0,.022,.006)
        for i in range(13): a=-108+i*18; m+=spike(a,r+.002,.018,.02,h*(1.5-abs(i-6)*.07)*(1 if i%2==0 else .7),.004,lean=14,b=.2)
    elif kind==6:
        m+=band(r,.004,.018,.004)
        for i in range(20): a=i*18+(5 if i%2 else 0); m+=spike(0,0,0,.026,.055,.004,b=1.).rot(18 if i%2 else -8,0,(-38 if i%2 else -62)*(1 if (i*18)%360<180 else -1)).move(0,.012,r+.007).rot(0,a)
    return m.scale(1,1,rz).rot(tilt).move(0,y,-.014).boxuv()
def blade(mat,L=.9,w=.055,t=.011,tip=.12,fuller=True):
    """blade along +y from y=0, flat side to +z"""
    Y=[0,L*.5,L-tip,L]; W=[w/2,w*.44,w*.38,.001]; T=[t/2,t/2,t*.42,.001]; V=[];F=[]
    for y,a,b in zip(Y,W,T): V+=[(-a,y,0),(-a*.45,y,b),(0,y,b*(.45 if fuller and y<L*.75 else 1.05)),(a*.45,y,b),(a,y,0),(a*.45,y,-b),(0,y,-b*(.45 if fuller and y<L*.75 else 1.05)),(-a*.45,y,-b)]
    for i in range(3):
        for j in range(8): a_,b_=i*8+j,i*8+(j+1)%8; F+=[[a_,b_,b_+8],[a_,b_+8,a_+8]]
    return Mesh().add(mat,V,F,[(v[0]*2,v[1]*2) for v in V]).boxuv()
def sword(bl='steel',hi='brass',gr='leather_old',L=.88,w=.055,guard=.2,down=True):
    """sword with the GUARD at the origin. down=True: point down, pommel up"""
    m=blade(bl,L,w)+box(hi,guard,.024,.03,.007).move(0,-.02,0)+sphere(hi,.017,6,4).move(-guard/2,-.027,0)+sphere(hi,.017,6,4).move(guard/2,-.027,0)
    m+=lathe(gr,[(.0135,-.16),(.017,-.12),(.0145,-.09),(.017,-.06),(.0145,-.018)],8,cap=False)+lathe(hi,[(0,-.205),(.02,-.2),(.029,-.182),(.02,-.163),(.0,-.158)],8)
    return m.rot(0,0,180) if down else m
def plinth(mat,w=.66,h=.4,d=None,seed=0,tris=300,chips=4,round_=False,panel=True):
    d=w if d is None else d; r=np.random.default_rng(seed+77); C=[(r.choice([-1,1])*w/2*r.uniform(.75,1),r.choice([0,h*.25,h,h]),r.choice([-1,1])*d/2*r.uniform(.6,1),r.uniform(.04,.10)*w) for _ in range(chips)]
    def sdf(p):
        x,y,z=p.T
        if round_: R=lambda c0,c1,k:smax(np.hypot(x,z)-w/2*k,np.abs(y-(c0+c1)/2)-(c1-c0)/2,.01)
        else: R=lambda c0,c1,k:sd_box(p,(0,(c0+c1)/2,0),(w/2*k,(c1-c0)/2,d/2*k),.006)
        o=np.minimum(np.minimum(R(-.03,h*.2,1.),R(h*.15,h*.3,.93)),np.minimum(R(0,h,.84),R(h*.82,h,.97)))
        if panel and not round_: o=np.maximum(o,-(sd_box(p,(0,h*.56,d*.42),(w*.31,h*.17,.014),.004)));
        o=o-worn(p,.006,8,seed)
        for i,(a,b,c,k) in enumerate(C): o=chip(o,p,(a,b,c),k,seed+i,.01)
        return np.maximum(o,-y)
    return carve(mat,sdf,(-w/2,0,-d/2),(w/2,h,d/2),max(.013,w/50),tris)

# ------------------------------------------------------------------ assemble a figure from a spec
def figure(mat,F,H=2.6,base=.4,plw=.68,res=.0165,tris=1250,extra=None,top=1.80):
    """F = spec dict. Returns the finished statue, H metres to the top of the headgear, standing on its plinth"""
    g=F.get; s0=g('seed',0); k=(H-base)/top; m=Mesh(); L=lambda m_:m_.scale(k).move(0,base,0)
    bw=.46*g('bulk',1.)*max(1.,g('cloak',0) or 0)
    lo=[-bw,g('hem',0) if g('kind')=='tunic' and not g('cloak') else 0,-.40]; hi=[bw,g('ytop',1.58),.44]
    for sg,k_ in ((1,'L'),(-1,'R')):
        if g(k_): pts=np.stack(arm_pts(sg,g(k_),F)); lo=np.minimum(lo,pts.min(0)-.09); hi=np.maximum(hi,pts.max(0)+.09)
    lo[1]=max(lo[1],0) if g('kind')!='x' else lo[1]
    m+=carve(mat,lambda p:body_sdf(p,F),lo,hi,res,tris,uv=False,weight=lambda V:np.where(V[:,2]>-.03,1.,.3)*np.where(V[:,1]>1.0,2.4,1.))
    hd=g('head')
    if hd is not None:
        hm=head_mesh(mat,hd,seed=s0); yaw,pit,til=hd.get('rot',(0,0,0)); off=float(sway(A([1.62]),g('sway',0.))[0]); m+=hm.scale(hd.get('s',1.06)).move(0,.10,0).rot(pit,yaw,til).move(off,1.655-.10+hd.get('dy',0),.0+hd.get('dz',0))
    for sg,k_ in ((1,'L'),(-1,'R')):
        h=g(k_)
        if h and not h.get('nohand'):
            S,E,W=arm_pts(sg,h,F); u=W-E; m+=hand(mat,W+[float(sway(A([W[1]]),g('sway',0.))[0]),0,0],h.get('f',u),h.get('n',(-sg,0,.2)),sg,h.get('curl',.3),h.get('spread',.1),h.get('hs',1.12),g('htris',230),h.get('thumb',.5))
    if extra is not None: m+=extra
    m=tidy(L(m)).boxuv()
    if base>0: m+=plinth(mat,plw,base,seed=s0,tris=g('ptris',280))
    return m
def face_weight(V):
    """spend the triangles where people look"""
    c=(V-[0,-.022,.085])/[.052,.062,.045]; e=(np.abs(V[:,0])-.031)/.022; e=np.exp(-e*e-((V[:,1])/.016)**2)*(V[:,2]>.04); m=np.exp(-(V[:,0]/.03)**2-((V[:,1]+.067)/.014)**2)*(V[:,2]>.05)
    return np.where((V[:,2]<-.03)|(V[:,1]<-.2),.1,.35)+22*np.exp(-(c*c).sum(1))+40*e+35*m
def head_mesh(mat,hd,seed=0,tris=None):
    f=hd.get('face',{}); parts=[]; be=hd.get('beard'); ha=hd.get('hair'); ve=hd.get('veil'); lo=A([-.10,-.17,-.125]); hi=A([.10,.13,.125])
    def sdf(p):
        d=head_sdf(p,seed=seed,**f)
        if ha is not None: d=smin(d,hair_sdf(p,seed=seed,**ha),.003)
        if be is not None: d=smin(d,beard_sdf(p,seed=seed,**be),.004)
        if ve is not None: d=np.minimum(d,veil_sdf(p,seed=seed,**ve))
        d=d-worn(p,.0012,40,seed)
        for i,(c,r) in enumerate(hd.get('chips',())): d=chip(d,p,c,r,seed+i,.004)
        return d
    if be is not None: lo[1]=min(lo[1],-.10-be.get('L',.2)); hi[2]=.14
    if ha is not None: lo=np.minimum(lo,[-.14,-.10-ha.get('L',.2)*1.15,-.16]); hi[0]=.14
    if ve is not None: r=.11+ve.get('spread',.1); lo=np.minimum(lo,[-r,-.02-ve.get('L',.3),-.19-ve.get('spread',.1)*.5]); hi=np.maximum(hi,[r,.17,.17])
    m=carve(mat,sdf,lo,hi,.0045 if ve is None else .005,tris or hd.get('tris',900),uv=False,weight=face_weight)
    c=hd.get('crown')
    if c is not None: m+=crown(mat,**(c if isinstance(c,dict) else dict(kind=c)))
    return m

# ===================================================================== KINGS
def _king_spec(seed):
    s=int(seed)%6
    P=[ # 0 the founder: both hands on the pommel of a grounded sword, long beard, tall spiked crown
     dict(kind='king',n=11,cloak=1.,open=.15,belt=1.07,panel=.0,L=dict(w=(.045,1.10,.265),pole=(1,-.75,.1),f=(-.75,-.55,.05),n=(0,-1,-.3),curl=.75,thumb=.6),R=dict(w=(-.05,1.135,.25),pole=(-1,-.75,.1),f=(.75,-.5,.12),n=(0,-1,-.3),curl=.75,thumb=.6),
          head=dict(face=dict(gaunt=.6,nose=1.3,hook=1.,brow=1.35,age=1.,lids=.5),beard=dict(L=.27,w=.062),hair=dict(L=.16),crown=dict(kind=0),rot=(0,7,0))),
     # 1 orb and sceptre, forked beard, closed crown, frontal and heavy
     dict(kind='king',n=9,amp=.03,bulk=1.08,cape=1.24,cloak=1.02,open=.19,panel=.062,panely=.30,L=dict(w=(.20,1.13,.255),pole=(.6,-1,-.3),f=(-.25,.1,1),n=(0,1,.1),curl=.38,thumb=.3),R=dict(w=(-.245,1.12,.20),pole=(-.6,-1,-.3),f=(.35,.1,1),n=(1,.1,-.1),curl=.85,thumb=.9),
          head=dict(face=dict(w=1.08,jaw=1.15,nose=1.1,brow=1.2,age=.7,lids=.3),beard=dict(L=.17,w=.066,fork=1.,curl=.35),hair=dict(L=.10),crown=dict(kind=1),rot=(2,-4,0))),
     # 2 arms folded, shaven, stern, plain fillet, hooded mantle
     dict(kind='king',n=13,cape=1.25,belt=1.02,cloak=0,knee=1,sway=.03,sleeve='wide',L=dict(w=(-.115,1.215,.20),pole=(.9,-.7,.35),f=(-.92,.38,-.35),n=(.25,.1,-1),curl=.30,hang=.15,spread=.05),R=dict(w=(.105,1.165,.245),pole=(-.9,-.7,.35),f=(1,.12,-.62),n=(-.35,.1,-1),curl=.42,hang=.17,spread=.05),
          head=dict(face=dict(gaunt=.5,nose=1.4,hook=1.4,brow=1.6,sad=-.5,smile=-.6,age=.8,lids=.4),veil=dict(L=.17,spread=.10,open_=.074,n=13),crown=dict(kind=2,r=.101,y=.05),rot=(6,0,0))),
     # 3 the broken king: head gone, one arm gone
     dict(kind='king',n=10,cloak=1.,open=.17,knee=-1,sway=-.03,belt=1.07,chest=True,L=dict(w=(.17,.93,.25),pole=(1,-.5,-.3),f=(-.1,-.9,.3),n=(-1,0,.0),curl=.7),R=dict(w=(-.36,1.18,.1),pole=(-.6,-1,-.3),nohand=True,sleeve='tight'),
          chips=[((-.335,1.20,.05),.125),((.02,1.62,.0),.13),((-.10,1.52,.05),.07),((.36,.03,.20),.12),((-.30,.55,.24),.055),((.25,1.44,.02),.045)],head=None),
     # 4 the old one: bowed, hand on heart, long staff, tiered tiara and a beard to the belt
     dict(kind='king',n=14,amp=.036,cloak=.98,open=.21,belt=1.03,panel=.05,L=dict(w=(.075,1.255,.215),pole=(1,-.8,.2),f=(-1,.35,-.05),n=(0,0,-1),curl=.12,hang=.3),R=dict(w=(-.27,1.21,.20),pole=(-.5,-1,-.2),f=(.35,.15,1),n=(1,0,0),curl=.9,thumb=.9),
          head=dict(face=dict(gaunt=1.,nose=1.5,hook=.6,brow=1.3,sad=.8,smile=-.4,age=1.2,lids=.75),beard=dict(L=.38,w=.06),hair=dict(L=.2),crown=dict(kind=4,y=.045),rot=(14,5,3),dz=.03,dy=-.01)),
     # 5 the warrior: mail, short beard, hand on hip, other on a shield, crown of rays
     dict(kind='tunic',n=11,amp=.03,chest=True,cloak=1.,open=.24,uf=0,belt=1.05,knee=0,sway=.035,legs=[((.085,.93,0),(.115,.50,.055),(.13,.095,-.01),(.35,1)),((-.09,.95,0),(-.10,.51,.01),(-.10,.095,-.03),(-.25,1))],sleeve='mail',L=dict(w=(.31,.985,.19),pole=(.8,-.6,-.6),f=(.05,-1,.25),n=(0,-.3,-1),curl=.35),R=dict(w=(-.235,1.02,.10),pole=(-1,-.1,-.6),f=(.8,-.3,.45),n=(.4,-.3,-.7),curl=.4),
          head=dict(face=dict(w=1.03,jaw=1.2,nose=1.2,brow=1.6,sad=-.7,age=.5,lids=.25),beard=dict(L=.075,w=.058,rake=280),hair=dict(L=.12),crown=dict(kind=5),rot=(-3,-16,0)))]
    return dict(P[s],seed=s)
@kept
def king_statue(seed=0,mat='statue_stone',plinth=True):
    """ancient king, 2.6 m with its plinth. seed 0..5: 0 grounded sword, 1 orb+sceptre, 2 arms folded, 3 broken, headless, 4 old with staff, 5 warrior with shield"""
    s=int(seed)%6; F=_king_spec(s); e=Mesh(); top=1.87
    if s==0: e=sword(mat,mat,mat,L=.98,w=.085,guard=.27).move(0,1.0,.33)
    if s==1:
        e=sphere(mat,.055,12,8).move(.165,1.165,.375)+box(mat,.016,.05,.016,.003).move(.165,1.27,.375)+box(mat,.045,.014,.016,.003).move(.165,1.288,.375)
        e+=lathe(mat,[(.0,-.42),(.02,-.41),(.013,-.38),(.013,.12),(.026,.14),(.014,.16),(.03,.2),(.036,.235),(.02,.27),(0,.30)],8).rot(6,0,3).move(-.212,1.15,.30)
    if s==4: e=lathe(mat,[(.018,0),(.019,1.72),(.03,1.735),(.02,1.76),(.045,1.80),(.03,1.86),(0,1.9)],8).rot(-1,0,1.5).move(-.235,0,.31)
    if s==5: e=_shield(mat).move(.36,.0,.235)
    m=figure(mat,F,2.6 if s!=3 else 2.28,.40 if plinth else 0,.70,tris=1420,extra=e,top=top if s!=4 else 1.93)
    return m
def _shield(mat):
    """kite shield standing on its point, boss and rim, facing +z"""
    P=lambda u,v:A([u*(.21*math.sin(min(1,(v+.02)*1.25)*math.pi/2)**.8 if v<.8 else .21*math.sqrt(max(0,1-((v-.8)/.2)**2*.55))),v*.94,.055*(1-u*u)]); nu,nv=6,9; V=[];F=[]
    for z0 in (0,-.02):
        for j in range(nv+1):
            for i in range(nu+1): V.append(P(i/nu*2-1,j/nv)+[0,0,z0+(.012 if z0==0 and (i in(0,nu) or j==nv) else 0)])
    n=(nu+1)*(nv+1)
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; F+=[[a,a+1,a+nu+2],[a,a+nu+2,a+nu+1],[n+a,n+a+nu+2,n+a+1],[n+a,n+a+nu+1,n+a+nu+2]]
    bd=[i for i in range(nu+1)]+[(nu+1)*j+nu for j in range(1,nv+1)]+[(nu+1)*nv+i for i in range(nu-1,-1,-1)]+[(nu+1)*j for j in range(nv-1,0,-1)]
    for i in range(len(bd)): a,b=bd[i],bd[(i+1)%len(bd)]; F+=[[a,n+a,n+b],[a,n+b,b]]
    m=Mesh().add(mat,V,F,[(v[0],v[1]) for v in V]); m+=sphere(mat,.055,10,6,sy=.7).rot(90).move(0,.60,.03); m+=box(mat,.03,.62,.012,.004).move(0,.18,.058)+box(mat,.33,.03,.012,.004).move(0,.585,.045); return m.rot(-7)

# ===================================================================== QUEENS
_QH=[ # headgear
 dict(veil=dict(L=.33,spread=.09,n=19),crown=dict(kind=3,r=.098,y=.055,h=.06)), dict(hair=dict(L=.26,rake=20),crown=dict(kind=5,r=.088)), dict(veil=dict(L=.22,spread=.11,open_=.060,n=15)),
 dict(hair=dict(L=.34,rake=16,vol=1.05),crown=dict(kind=6)), dict(veil=dict(L=.42,spread=.10,open_=.058,n=21),crown=dict(kind=2,r=.099,y=.045)), dict(hair=dict(L=.12,rake=24),crown=dict(kind=4,r=.084,y=.05))]
_FEM=dict(fem=True,gaunt=.15,age=0.,brow=.8,nose=.7)
def _queen_spec(seed):
    s=int(seed)%11
    pose=[ # 0 hands folded in prayer
     dict(L=dict(w=(.035,1.24,.215),pole=(1,-.9,-.1),f=(-.25,.95,.18),n=(-1,-.1,0),curl=.04,hang=.36),R=dict(w=(-.035,1.24,.215),pole=(-1,-.9,-.1),f=(.25,.95,.18),n=(1,-.1,0),curl=.04,hang=.36)),
     # 1 chalice held out
     dict(L=dict(w=(.075,1.15,.25),pole=(1,-1,-.2),f=(-.55,.05,.8),n=(-.6,.75,0),curl=.45,hang=.26),R=dict(w=(-.075,1.16,.25),pole=(-1,-1,-.2),f=(.55,.05,.8),n=(.6,.75,0),curl=.45,hang=.26)),
     # 2 one hand lifting the gown, one on the breast
     dict(L=dict(w=(.235,.90,.12),pole=(1,-.2,-.6),f=(-.15,-.8,.5),n=(-.7,0,-.6),curl=.7,sleeve='tight'),R=dict(w=(-.055,1.29,.165),pole=(-1,-.8,.1),f=(.9,.4,-.05),n=(0,0,-1),curl=.12,sleeve='tight')),
     # 3 sheaf of lilies in the crook of the arm
     dict(L=dict(w=(-.03,1.14,.235),pole=(1,-.8,.1),f=(-.9,.25,-.1),n=(0,.4,-.9),curl=.4,hang=.24),R=dict(w=(-.10,1.05,.235),pole=(-1,-.7,-.2),f=(.75,-.1,.2),n=(.1,.7,-.7),curl=.5,hang=.24)),
     # 4 lamp raised in the right hand, left arm at rest
     dict(L=dict(w=(.245,.875,.075),pole=(1,-.2,-.8),f=(.1,-1,.25),n=(-1,0,0),curl=.22,sleeve='tight'),R=dict(w=(-.30,1.36,.235),pole=(-.7,-1,-.2),f=(.2,.65,.7),n=(1,.1,-.2),curl=.8,hang=.34)),
     # 5 wrists crossed low, resigned
     dict(L=dict(w=(-.045,.965,.215),pole=(1,-.4,.0),f=(-.55,-.8,.05),n=(0,.1,-1),curl=.18,sleeve='tight'),R=dict(w=(.045,.99,.235),pole=(-1,-.4,.0),f=(.55,-.8,.0),n=(0,.1,-1),curl=.18,sleeve='tight'))]
    ord_=[0,1,2,3,4,5,1,0,3,2,5]; hg=[0,1,2,3,4,5,4,2,1,3,0]; po=ord_[s]; r=np.random.default_rng(s+5)
    rot=[(12,0,0),(0,-10,0),(4,18,4),(8,14,-3),(-2,-22,0),(18,8,4),(3,12,0),(16,-6,-3),(2,-8,2),(-4,-16,2),(10,-14,-3)][s]
    fc=dict(_FEM,sad=[.6,.0,.3,.1,.0,1.,.2,.8,.1,-.2,.6][s],smile=[0,.4,.2,.5,.1,-.5,.3,-.2,.6,-.3,0][s],lids=[.9,.4,.5,.6,.3,.9,.45,1.,.5,.3,.7][s],w=[1,.97,1.03,1,.95,.96,1.04,1,1.,.94,1.][s])
    if s in (5,9): fc.update(age=.5,gaunt=.6,nose=1.)
    F=dict(kind='queen',fem=True,seed=s,sh=.168,n=[13,11,14,12,10,15,12,9,14,11,13][s],amp=[.028,.03,.026,.03,.032,.024,.03,.034,.026,.03,.028][s],knee=[0,1,-1,1,-1,0,-1,1,0,1,-1][s],sway=[0,.03,-.04,.035,-.03,.01,-.03,.02,0,.045,-.035][s],
           belt=1.115 if s not in (2,8) else 1.17,cloak=[0,0,0,.86,0,.84,.88,0,0,0,0][s],open=.15,panel=[0,.045,0,0,0,.05,0,0,.05,0,.045][s],panely=[0,.42,0,0,0,.15,0,0,.3,0,.6][s],point=1,uf=.006,wear=.003,**pose[po])
    F['head']=dict(_QH[hg[s]],face=fc,rot=rot,s=1.0,dy=.005,tris=850)
    return F,po
def _lily(mat):
    m=Mesh(); r=np.random.default_rng(4)
    for i in range(6):
        a=r.uniform(-.09,.09); b=r.uniform(-.05,.05); h=r.uniform(.30,.45); m+=tube(mat,spline([(0,-.28,0),(a*.2,0,b*.3),(a,h,b)],6),.007,5)
        m+=lathe(mat,[(.006,0),(.012,.02),(.017,.05),(.034,.075),(.028,.072),(.004,.04)],6).rot(r.uniform(-30,30),0,-a*300).move(a,h-.01,b)
        m+=tube(mat,spline([(0,-.1,0),(a*1.6,.1,b+.02),(a*2.4,.12+h*.3,b+.05)],5),[.004,.018,.016,.010,.002],4,flat=.25)
    return m
@kept
def queen_statue(seed=0,mat='statue_stone',plinth=True):
    """slender queen, 2.6 m with plinth. seed 0..10 all differ (prayer, chalice, lifted gown, lilies, lamp, crossed wrists x veils, crowns, hair, cloaks)"""
    F,po=_queen_spec(seed); e=None
    if po==1: e=lathe(mat,[(0,0),(.045,.0),(.046,.012),(.014,.03),(.013,.075),(.024,.085),(.05,.115),(.058,.165),(.05,.168),(.042,.12),(0,.105)],12).move(0,1.10,.335)
    if po==3: e=_lily(mat).rot(0,0,-32).move(-.02,1.17,.275)
    if po==4: e=lathe(mat,[(0,0),(.03,.0),(.034,.012),(.013,.03),(.03,.045),(.034,.06),(.03,.115),(.04,.125),(.014,.15),(0,.155)],10).move(-.262,1.42,.345)+tube(mat,[(-.262+.03*math.sin(t),1.575+.03*math.cos(t),.345) for t in np.linspace(0,2*math.pi,9)],.005,5)
    return figure(mat,F,2.6,.42 if plinth else 0,.60,tris=1050,extra=e,top=1.86 if F['head'].get('crown') else 1.79)

# ===================================================================== HUNTER AND HOUND
def slab(mat,w,d,h=.12,seed=0,tris=110):
    """rough natural base stone"""
    return carve(mat,lambda p:np.maximum(sd_box(p,(0,0,0),(w/2,h,d/2),.05)-.05*fbm(p*3.1+seed,3)-worn(p,.012,9,seed),-p[:,1]),(-w/2-.05,0,-d/2-.05),(w/2+.05,h+.05,d/2+.05),max(w,d)/42,tris)
@kept
def hunter_statue(mat='statue_stone',base=.10):
    """hooded hunter, bow in the left hand, sword at the belt, cloak and quiver. 1.95 m"""
    F=dict(kind='tunic',seed=3,n=10,amp=.026,belt=1.05,cloak=.86,open=.26,cloaky=.22,uf=.007,sway=.03,sleeve='tight',legs=[((.085,.93,0),(.13,.51,.075),(.155,.095,.02),(.45,1)),((-.09,.95,0),(-.105,.51,.0),(-.11,.095,-.06),(-.3,1))],
      L=dict(w=(.35,1.02,.235),pole=(.6,-1,-.5),f=(-.35,-.15,1),n=(-1,0,-.3),curl=.85,thumb=.95),R=dict(w=(-.235,1.00,.12),pole=(-1,-.2,-.5),f=(.75,-.45,.4),n=(.3,-.2,-.9),curl=.5),
      head=dict(face=dict(gaunt=.7,nose=1.15,brow=1.3,sad=-.3,age=.3,lids=.45),beard=dict(L=.05,w=.052,rake=300),veil=dict(L=.20,spread=.12,open_=.066,n=11,peak=1.),rot=(3,26,0),tris=850))
    e=tube(mat,spline([(.42,.30,.20),(.375,.42,.27),(.33,.72,.32),(.365,1.0,.30),(.33,1.28,.32),(.375,1.58,.27),(.42,1.70,.20)],19),np.interp(np.arange(19),[0,2,8,9,10,16,18],[.007,.012,.016,.020,.016,.012,.007]),6)+tube(mat,[(.418,.32,.20),(.418,1.68,.20)],.0035,4,cap=False)
    e+=sword(mat,mat,mat,L=.80,w=.05,guard=.17).rot(-24,0,9).move(.205,1.0,.02)                                              # at the left hip
    Q=lathe(mat,[(.0,0),(.04,.01),(.046,.05),(.052,.42),(.058,.43),(.058,.46),(.048,.46),(.044,.36),(0,.36)],10)
    for i in range(6): Q+=tube(mat,[(.025*math.sin(i*1.1),.34,.025*math.cos(i*1.1)),(.03*math.sin(i*1.1),.56+.02*(i%3),.03*math.cos(i*1.1))],.005,4)+box(mat,.026,.07,.004).rot(0,i*50).move(.03*math.sin(i*1.1),.50+.02*(i%3),.03*math.cos(i*1.1))
    e+=Q.rot(8,0,-24).move(-.03,1.03,-.225)
    m=figure(mat,F,1.95-base,0,tris=1250,extra=e,top=1.80).move(0,base*.92,0); return m+slab(mat,.62,.56,base,3)
@kept
def hound_statue(seed=0,mat='statue_stone',base=.10):
    """great hunting dog, 0.75 m at the shoulder. seed 0 alert, 1 sitting, 2 pointing with a paw lifted"""
    s=int(seed)%3; sit=s==1; pit={0:0,1:-28,2:0}[s]; pt=s==2
    def leg(p,pts,rs): return chain(p,pts,rs,.018)
    def paw(p,x,y,z): return smax(smin(ell(p,(x,y+.028,z+.02),(.034,.032,.050)),ell(p,(x,y+.02,z+.055),(.030,.022,.024)),.012)+.0035*(1-fold((p[:,0]-x)*190+3.14))*(p[:,2]>z+.03),y-p[:,1],.004)
    def sdf(p):
        x,y,z=p.T
        if sit: g=A([0,.13,-.20]); a=math.radians(55); c_,s_=math.cos(a),math.sin(a); v=p-g; b=np.stack([v[:,0],c_*v[:,1]-s_*v[:,2],s_*v[:,1]+c_*v[:,2]],1)+[0,.55,-.24]
        else: b=p
        q=sym(b)
        d=smin(ell(b,(0,.505,.17),(.108,.165,.19)),cap(b,(0,.545,.05),(0,.585,-.22),.105,.082),.07); d=smin(d,ell(q,(.045,.565,-.27),(.062,.095,.105)),.05); d=d-.0045*np.exp(-((b[:,1]-.50)/.09)**2)*np.sin(b[:,2]*95)*(np.abs(b[:,2]-.06)<.13)*(np.abs(b[:,0])>.04)   # ribs show
        d=smin(d,ell(q,(.070,.56,.21),(.045,.12,.075)),.04)
        if sit:
            for sg in (1,-1): d=smin(d,leg(p,[(sg*.082,.44,.08),(sg*.088,.29,.095),(sg*.080,.14,.150),(sg*.080,.05,.17)],[.060,.040,.029,.027]),.03); d=np.minimum(d,paw(p,sg*.080,0,.17)); d=smin(d,ell(p,(sg*.105,.185,-.13),(.058,.135,.155)),.04); d=smin(d,leg(p,[(sg*.125,.10,.02),(sg*.125,.055,-.10),(sg*.125,.035,.0)],[.045,.030,.028]),.03); d=np.minimum(d,paw(p,sg*.125,0,.02))
            d=smin(d,chain(p,[(0,.10,-.33),(.05,.035,-.45),(.20,.028,-.50),(.30,.025,-.40)],[.032,.026,.020,.010],.02),.03); N=(0,.57,.075); H=A([0,.875,.205])
        else:
            for sg in (1,-1):
                if pt and sg<0: d=smin(d,leg(p,[(sg*.080,.50,.24),(sg*.088,.375,.215),(sg*.080,.345,.37),(sg*.078,.245,.36)],[.058,.040,.028,.024]),.03); d=np.minimum(d,ell(p,(sg*.078,.215,.35),(.028,.040,.028)))
                else: d=smin(d,leg(p,[(sg*.080,.50,.23),(sg*.088,.36,.155),(sg*.082,.16,.185),(sg*.082,.05,.185)],[.060,.040,.029,.026]),.03); d=np.minimum(d,paw(p,sg*.082,0,.185))
                dz=-.05*sg if not pt else -.09*(sg<0); d=smin(d,leg(p,[(sg*.080,.53,-.29),(sg*.100,.345,-.215+dz*.6),(sg*.090,.20,-.40+dz),(sg*.090,.05,-.375+dz)],[.082,.050,.026,.025]),.04); d=np.minimum(d,paw(p,sg*.090,0,-.375+dz))
            t=[(0,.60,-.34),(0,.60,-.46),(0,.66,-.62),(0,.72,-.72)] if pt else [(0,.60,-.34),(0,.53,-.45),(.02,.38,-.52),(.03,.26,-.60)]; d=smin(d,chain(p,t,[.036,.026,.018,.008],.02),.04); N=(0,.60,.28); H=A([0,.86,.44]) if not pt else A([0,.77,.55])
        d=smin(d,cap(p,N,H+[0,-.035,-.045],.090,.062),.06)
        h=p-H; a=math.radians(10 if not pt else 4); h=np.stack([h[:,0],math.cos(a)*h[:,1]+math.sin(a)*h[:,2],-math.sin(a)*h[:,1]+math.cos(a)*h[:,2]],1); w=sym(h)
        k=smin(ell(h,(0,.012,-.01),(.060,.056,.078)),chain(h,[(0,-.008,.05),(0,-.020,.115),(0,-.026,.180)],[.043,.034,.026],.02),.02); k=smin(k,cap(w,(.012,.040,.045),(.036,.034,.030),.014,.014),.012); k=smax(k,-ell(w,(.041,.020,.063),(.016,.012,.020)),.008); k=smin(k,sd_sphere(w,(.034,.018,.055),.0125),.003)
        k=smin(k,ell(h,(0,-.012,.200),(.017,.013,.013)),.006); k=smin(k,chain(w,[(.034,-.034,.03),(.012,-.052,.155)],[.024,.014],.02),.012); k=cut(k,chain(w,[(.0,-.043,.205),(.026,-.039,.150),(.044,-.034,.07)],[.0035]*3),k=.005)
        ear=(sd_tri(w,(.022,.050,-.010),(.066,.030,-.030),(.056,.135,-.035))-.010) if s!=1 else (sd_tri(w,(.040,.052,.0),(.060,.030,-.050),(.092,-.055,.015))-.010); k=smin(k,ear,.010); d=smin(d,k,.022)
        u=H-A(N); u/=np.linalg.norm(u); al=(p-A(N))@u; L_=np.linalg.norm(H-A(N)); d=smin(d,smax(cap(p,N,H+[0,-.035,-.045],.090,.062)-.012,np.abs(al-L_*.42)-.020,.006),.003); return d-worn(p,.003,12,s)
    hz=.3 if sit else .55; m=carve(mat,sdf,(-.20,0,-.80 if pt else -.70),(.32 if sit else .2,1.13,.80),.0105,1150,uv=False,weight=lambda V:1+3.*((V[:,1]>.74)&(V[:,2]>.1))+1.5*(V[:,1]<.1))
    return tidy(m.move(0,base*.93,0)).boxuv()+slab(mat,.52,1.0 if not pt else 1.05,base,7+s).move(0,0,-.03)

# ===================================================================== THE WEEPING ONES
def _beast_body(p,s,lean=0):
    """bare standing torso with a loincloth: chest, belly, hips"""
    q=sym(p); d=smin(ell(p,(0,1.27,-.005),(.165,.20,.118)),cap(p,(0,1.16,.01),(0,.98,.0),.112,.122),.06); d=smin(d,ell(q,(.080,1.345,.062),(.085,.060,.040)),.05); d=smin(d,ell(q,(.10,.955,-.01),(.09,.085,.10)),.05); d=smin(d,cap(q,(.04,1.42,-.02),(.165,1.405,-.012),.070,.066),.05); d=smin(d,cap(p,(0,1.40,-.02),(0,1.56,.01),.070,.062),.04)
    d=d+.004*np.exp(-(p[:,0]/.008)**2)*(p[:,2]>0)*step(1.0,1.05,p[:,1])*step(1.36,1.30,p[:,1])-.004*np.sin(p[:,1]*52)*np.exp(-(p[:,0]/.05)**2)*(p[:,2]>.05)*step(1.0,1.05,p[:,1])*step(1.24,1.18,p[:,1]); return d
def _kilt(p,s,yb=.99,hem=.56,n=11,amp=.030,a=.20,b=.165,fl=.05):
    x,y,z=p.T; t=np.clip((yb-y)/(yb-hem),0,1); r=np.sqrt((x/(a+fl*t))**2+(z/(b+fl*t))**2); th=np.arctan2(x,z); d=(r-1)*(b+fl*t); w=noise3(np.stack([np.sin(th)*1.4,y*2,np.cos(th)*1.4],1)+s*3); d=d-amp*t*(fold(n*th+2.6*w+s)-.5)*1.5; d=smax(d,y-yb,.01); d=smax(d,hem+.05*np.sin(th*2+1+s)+.02*w-y,.01); return smin(d,smax((r-1)*(b+fl*t)-.020,np.abs(y-yb+.015)-.020,.006),.004)
def _streaks(sdf,hp,a,paths,r=.0062):
    """dark wet runs of tears: paths of (x,y) in head space, dropped onto the front of the sculpt"""
    m=Mesh(); B=A([[1,0,0],[0,math.cos(a),math.sin(a)],[0,-math.sin(a),math.cos(a)]])
    for sg in (1,-1):
        for pts in paths:
            q=spline(pts,9); P=[]
            for i,(x,y) in enumerate(q):
                z=np.linspace(.26,-.02,120); w=np.stack([np.full(120,sg*x+.002*math.sin(i*2.1)),np.full(120,y),z],1)@B+hp; d=sdf(w); k=np.where(d<.0015)[0]
                if len(k): P.append(w[k[0]])
                elif P: break
            if len(P)>2: n=len(P); m+=tube('statue_dark',P,[r*.5]+[r*(.8+.25*math.sin(i*1.7)) for i in range(1,n-1)]+[r*1.5],5,flat=.8)
    return m
@kept
def fishman_statue(mat='statue_stone',plinth_=True,seed=0):
    """weeping fish-man: head bowed, one webbed hand over half the face, the other limp. 2.25 m with plinth"""
    F=dict(sh=.188,bulk=1.); La=dict(w=(.32,.80,.07),pole=(.5,-.3,-1),sleeve='bare'); Ra=dict(w=(-.115,1.415,.255),pole=(-1,-1,.1),sleeve='bare'); a=math.radians(9); hp=A([0,1.545,0.02]); 
    def sdf(p):
        d=_beast_body(p,1); q=sym(p)
        for sg,ar in ((1,La),(-1,Ra)):
            d=smin(d,arm_sdf(p,sg,ar,F),.03); S,E,W=arm_pts(sg,ar,F); d=np.minimum(d,smax(sd_tri(p,E+[0,.0,-.01],W,E*.4+W*.6+A([sg*.09,-.02,-.075]))-.006-.004*fold((p@((W-E)/np.linalg.norm(W-E)))*130),-9*np.ones(len(p)),.001))
        for l in (((.095,.93,0),(.115,.50,.05),(.12,.09,-.01)),((-.09,.93,0),(-.105,.50,.03),(-.12,.09,-.03))):
            sg=np.sign(l[0][0]); d=smin(d,leg_sdf(p,*l,(sg*.4,1),boot=False),.03); d=np.minimum(d,smax(sd_tri(p,A(l[2])+[0,-.05,.03],A(l[2])+[sg*.02,-.075,.27],A(l[2])+[sg*.16,-.075,.20])-.016+.006*(1-fold(np.arctan2(p[:,0]-l[2][0],p[:,2]-l[2][2])*26)),-p[:,1],.004)); d=np.minimum(d,sd_tri(p,A(l[1])+[0,-.08,-.04],A(l[2])+[0,.06,-.03],(A(l[1])+A(l[2]))/2+[sg*.02,-.02,-.13])-.007)
        d=np.minimum(d,_kilt(p,2))
        v=p-hp; h=np.stack([v[:,0],math.cos(a)*v[:,1]+math.sin(a)*v[:,2],-math.sin(a)*v[:,1]+math.cos(a)*v[:,2]],1); w=sym(h); x,y,z=w.T
        k=smin(ell(h,(0,.115,.005),(.098,.120,.140)),ell(h,(0,.06,.095),(.080,.062,.085)),.05); k=smin(k,ell(w,(.030,.015,-.02),(.085,.09,.085)),.05)
        k=smin(k,sd_sphere(w,(.080,.148,.055),.044),.010); k=np.minimum(k,smax(sd_sphere(w,(.082,.149,.057),.048),-(y-(.158-.35*(x-.08))),.003)); k=np.minimum(k,smax(sd_sphere(w,(.082,.149,.057),.048),y-.128-.3*(x-.08),.003))
        lip=chain(w,[(0,.052,.180),(.045,.040,.163),(.085,.004,.110)],[.0145,.0135,.009],.01); lo_=chain(w,[(0,.020,.172),(.044,.010,.152),(.082,-.012,.104)],[.0135,.0125,.008],.01); k=smin(k,np.minimum(lip,lo_),.006); k=cut(k,chain(w,[(0,.036,.192),(.048,.025,.170),(.098,-.010,.105)],[.005,.005,.004]),k=.004)
        k=cut(k,*[chain(w,[(.098,.085-.0*i,-.012-i*.024),(.104,.035,-.028-i*.024),(.085,-.025,-.026-i*.022)],[.0055,.007,.005]) for i in range(3)],k=.006); k=cut(k,sd_sphere(w,(.018,.100,.158),.006),k=.004)
        fan=np.arctan2(y-.08,-(z+.02)); fin=sd_tri(w,(.095,.120,-.030),(.100,.040,-.045),(.165,.110,-.150))-.007-.005*fold(fan*34); k=np.minimum(k,fin)
        cr=sd_tri(h,(0,.215,.05),(0,.150,-.135),(0,.330,-.075))-.008-.006*fold(np.arctan2(h[:,1]-.12,-(h[:,2]-.12))*30); cr2=sd_tri(h,(0,.17,-.11),(0,-.12,-.14),(0,.10,-.215))-.007-.005*fold(h[:,1]*120); k=np.minimum(k,np.minimum(cr,cr2)); d=smin(d,k,.03)
        return d-worn(p,.003,12,3)
    lo,hi=(-.52,0,-.26),(.45,1.88,.40); m=carve(mat,sdf,lo,hi,.0125,2000,uv=False,weight=lambda V:np.where(V[:,1]>1.42,4.,1.)*np.where(V[:,2]>-.05,1,.5))
    S,E,W=arm_pts(1,La,F); m+=hand(mat,W,W-E,(-1,0,.2),1,.22,.26,1.25,240,web=True); S,E,W=arm_pts(-1,Ra,F); m+=hand(mat,W,(.28,.93,-.05),(.25,.1,-1),-1,[.10,.14,.18,.22],.24,1.30,280,web=True)
    m+=_streaks(sdf,hp,a,[[(.104,.118),(.100,.070),(.092,.02),(.080,-.045),(.075,-.12)],[(.078,.108),(.066,.060),(.060,.015),(.052,-.03)]])
    k=(2.25-(.36 if plinth_ else 0))/1.80; m=tidy(m.scale(k).move(0,.36 if plinth_ else 0,0)).boxuv(); return m+plinth(mat,.72,.36,seed=21) if plinth_ else m
@kept
def mantisman_statue(mat='statue_stone',plinth_=True,seed=0):
    """weeping mantis-man: folded raptor arms, one laid across the face, wing cases hanging like a mourning cloak. 2.35 m with plinth"""
    a=math.radians(8); hp=A([0,1.58,.03])
    fa=[[(-.10,1.40,.05),(-.30,1.14,.12),(-.045,1.545,.215),(.055,1.60,.215)],[(.10,1.40,.05),(.27,1.10,.17),(.17,1.47,.27),(.155,1.31,.315)]]
    def sdf(p):
        q=sym(p); d=U(.05,ell(p,(0,1.30,0),(.115,.185,.095)),cap(p,(0,1.15,0),(0,.98,0),.080,.098),ell(p,(0,.95,0),(.125,.10,.10))); d=smin(d,chain(p,[(0,1.40,-.01),(0,1.52,-.03),(0,1.60,.0)],[.080,.052,.045],.03),.04); d=d-.004*np.sin(p[:,1]*62)*(p[:,1]>1.0)*(p[:,1]<1.52)*(p[:,2]>0)
        d=np.minimum(d,smin(chain(q,[(.035,1.47,-.035),(.085,1.36,-.07)],[.028,.030]),d,.02))
        for i,pts in enumerate(fa):
            c0,e,w,t=[A(v) for v in pts]; d=smin(d,chain(p,[c0,e],[.046,.034],.02),.03); f=chain(p,[e,e*.5+w*.5+[0,.0,-.012],w],[.034,.042,.022],.02); u=(w-e)/np.linalg.norm(w-e); al=(p-e)@u; f=np.minimum(f,f-0); d=np.minimum(d,f)
            side=np.cross(u,[1,0,0]); side/=np.linalg.norm(side); L=np.linalg.norm(w-e)
            for k in range(5): b=e+u*L*(.28+.15*k); d=np.minimum(d,cap(p,b-side*.02,b-side*.078+u*.012,.0125,.002)) if i==1 else np.minimum(d,cap(p,b+A([.02,0,.01]),b+A([.070,.02,.03]),.0125,.002))
            d=np.minimum(d,chain(p,[w,(w+t)/2+[0,.012,.012],t],[.022,.018,.004],.01))
        for sg,wr in ((1,(.255,.80,.07)),(-1,(-.235,.86,.10))):                                 # small lower arms, hanging
            S=A([sg*.10,1.22,.0]); E,W=ik(S,A(wr),.25,.24,(sg,-.2,-.8)); d=smin(d,chain(p,[S,E,W],[.036,.025,.018],.01),.02); 
            for j in range(3): d=np.minimum(d,chain(p,[W,W+[sg*(.012*(j-1)+.004),-.055,.012*(j-1)],W+[sg*.02*(j-1),-.105,.03]],[.012,.010,.004],.006))
        for l in (((.085,.93,0),(.125,.55,.09),(.115,.09,-.03)),((-.085,.93,0),(-.120,.55,.07),(-.115,.09,-.05))): sg=np.sign(l[0][0]); d=smin(d,leg_sdf(p,*l,(sg*.35,1),boot=False,r=.72),.03); d=np.minimum(d,cap(p,A(l[1])+[0,.0,.02],A(l[1])+[0,.045,.075],.018,.002))
        d=np.minimum(d,_kilt(p,5,1.0,.60,9,.028,.165,.14,.06))
        for sg in (1,-1):                                                                        # wing cases
            w=p-A([sg*.105,.86,-.145]); r=np.stack([w[:,0]*math.cos(.10*sg)-w[:,1]*math.sin(.10*sg)*1.0,w[:,1],w[:,2]+w[:,0]*sg*.35],1); e=np.sqrt((r[:,0]/.150)**2+(r[:,1]/.62)**2); z0=-.055*(1-np.minimum(e,1.4)**2); sh=np.maximum(np.abs(r[:,2]-z0)-.014-.006*fold(r[:,0]*110+r[:,1]*9*sg),(e-1)*.13); d=np.minimum(d,sh*.8)
        v=p-hp; h=np.stack([v[:,0],math.cos(a)*v[:,1]+math.sin(a)*v[:,2],-math.sin(a)*v[:,1]+math.cos(a)*v[:,2]],1); w=sym(h)
        k=U(.03,ell(h,(0,.12,.01),(.085,.062,.055)),chain(h,[(0,.10,.03),(0,.03,.055),(0,-.025,.066)],[.056,.040,.021],.03)); k=smin(k,ell(np.stack([w[:,0]*.91-w[:,1]*.42*0,w[:,1],w[:,2]],1),(.086,.140,.022),(.042,.066,.050)),.010); k=cut(k,chain(w,[(.050,.17,.070),(.052,.115,.076),(.047,.075,.070)],.0045),k=.006)
        k=smin(k,chain(w,[(.020,-.005,.070),(.026,-.040,.072),(.008,-.062,.074)],[.013,.011,.004],.006),.005); k=cut(k,cap(h,(0,.01,.10),(0,-.05,.095),.0035),k=.004); k=smin(k,sd_sphere(w,(.018,.155,.062),.012),.006)
        k=np.minimum(k,chain(w,[(.018,.165,.062),(.045,.235,.075),(.075,.275,.050)],[.008,.007,.004],.005)); d=smin(d,k,.02)
        return d-worn(p,.003,12,6)
    m=carve(mat,sdf,(-.36,0,-.28),(.36,1.92,.40),.0125,2500,uv=False,weight=lambda V:np.where(V[:,1]>1.42,4.,1.)*np.where(V[:,2]>-.05,1,.45))+_streaks(sdf,hp,a,[[(.052,.098),(.044,.060),(.034,.020),(.026,-.02),(.024,-.055)],[(.040,.085),(.030,.045),(.020,.005)]]); k=(2.35-(.36 if plinth_ else 0))/1.88
    m=tidy(m.scale(k).move(0,.36 if plinth_ else 0,0)).boxuv(); return m+plinth(mat,.68,.36,seed=23) if plinth_ else m

# ===================================================================== THE BRONZE COLOSSUS
@kept
def bronze_colossus(H=7.6,mat='bronze'):
    """vast kindly fat man sitting cross-legged, laughing eyes, robe over the left shoulder, open right hand held out at y~2.6. H metres"""
    hc=A([0,1.545,.045]); hs=2.35; RW=A([-.40,.60,.50]); RE=A([-.56,.70,.10]); LW=A([.50,.42,.44]); LE=A([.575,.70,.06])
    def flesh(p):
        q=sym(p); d=smin(ell(p,(0,.50,.10),(.375,.37,.355)),ell(p,(0,.93,-.01),(.335,.27,.235)),.10); d=smin(d,ell(q,(.145,.93,.165),(.135,.095,.085)),.045); d=smin(d,ell(q,(.36,1.10,-.03),(.125,.125,.135)),.07); d=smin(d,ell(p,(0,1.205,-.005),(.17,.085,.155)),.05); d=smin(d,ell(p,(0,.21,-.02),(.46,.19,.30)),.09)
        d=d+.016*np.exp(-((p[:,1]-.735-.10*p[:,0]**2)/.014)**2)*(p[:,2]>.1)*step(.40,.30,np.abs(p[:,0])); d=smax(d,-ell(p,(0,.50,.475),(.022,.026,.05)),.02)
        for S,E,W in ((A([-.385,1.09,-.03]),RE,RW),(A([.385,1.09,-.03]),LE,LW)): d=smin(d,cap(p,S,E,.125,.100),.05); d=smin(d,chain(p,[E,E*.45+W*.55,W],[.098,.090,.060],.03),.03)
        return d
    def legs(p):
        d=None
        for sg,off in ((1,0.),(-1,.03)):
            H_,K,An=A([sg*.20,.19,.02]),A([sg*.60,.175,.33]),A([-sg*.16,.115+off,.545+off]); e=chain(p,[H_,(H_+K)/2+[0,.02,.02],K],[.185,.190,.140],.05); e=smin(e,chain(p,[K,(K+An)/2+[0,-.005,.03],An],[.140,.118,.070],.05),.05); d=e if d is None else smin(d,e,.03)
        return d
    n_=A([.78,.60,.10]); n_/=np.linalg.norm(n_)                                                    # the robe's edge: plane from the left neck to the right hip
    def sdf(p):
        x,y,z=p.T; f=flesh(p); l=legs(p); al=p@A([-.55,.83,0.]); pl=(p-A([.10,1.13,0]))@n_ +.05*np.sin(y*4.5)        # >0 : covered
        w=noise3(p*3.1+2.2); w2=noise3(p*6.3+9.1); diag=(p@A([.62,-.78,.0]))
        cloth=f-.030-.022*(fold(diag*0+pl*46+3.*w)-.4)*step(-.02,.25,pl); cloth=smax(cloth,-pl,.012); hem=smax(f-.052,np.abs(pl-.018)-.024,.012)
        lapf=np.arctan2(x,z-.10); lap=l-.030-.026*(fold(x*34*np.exp(-np.abs(x)*.6)+3.4*w+z*9*np.sign(x))-.4); belt=smax(f-.034-.018*(fold((y+.12*np.cos(x*3.0))*95+2*w2)-.4),np.abs(y-.375+.10*np.cos(x*2.6)-.10)-.075,.02)
        skirt=smax(smax(ell(p,(0,.03,.33),(.66,.12,.40))-.020*(fold(lapf*17+3*w)-.5),-y,.004),y-.13,.02)
        d=smin(f,np.minimum(cloth,hem),.004); d=np.minimum(d,lap); d=np.minimum(d,smin(belt,lap,.02)); d=smin(d,skirt,.02)
        d=np.minimum(d,smax(cloth-.018-.02*fold(x*60+2*w),np.maximum(np.maximum(np.abs(x-.30+.05*(1.1-y))-.105,y-1.20),.52-y),.02))         # the end thrown over the shoulder
        for sg,off in ((1,0.),(-1,.03)):                                                          # soles turned up
            An=A([-sg*.16,.115+off,.545+off]); T=An+A([-sg*.24,.035,.02]); d=smin(d,chain(p,[An,(An+T)/2+[0,.0,.02],T],[.062,.066,.062],.03),.02)
            for k in range(5): c=T+A([-sg*.055,.040-.020*k*1.0,.040-.012*k+.0]); d=smin(d,cap(p,c+[sg*.04,0,0],c+[-sg*(.018-.004*k),.004,0],.024-.0022*k),.006)
        return d
    m=carve(mat,sdf,(-.80,-.01,-.42),(.80,1.30,.82),.0155,2700,uv=False,weight=lambda V:np.where(V[:,2]>0,1.,.3)*np.where(V[:,1]>.95,1.5,1))
    def head(p):
        q=sym(p); d=head_sdf(p,w=1.20,gaunt=0,nose=.75,hook=-.6,brow=.9,sad=.15,smile=1.25,lids=1.35,age=.35,jaw=1.28,mouth=.0,ear=1.45,neck=False,seed=7)
        d=smin(d,ell(q,(.052,-.042,.056),(.030,.024,.027)),.018); d=smin(d,ell(p,(0,-.112,.030),(.074,.034,.062)),.022); d=smin(d,ell(p,(0,-.145,.005),(.082,.034,.072)),.022); d=smin(d,ell(p,(0,.045,-.012),(.086,.082,.098)),.03)
        d=cut(d,chain(q,[(.018,-.040,.092),(.042,-.058,.082),(.050,-.082,.066)],[.003,.004,.002]),k=.006); d=smin(d,chain(q,[(.012,.032,.092),(.036,.043,.085),(.066,.026,.052)],[.006,.0085,.003]),.004)
        d=cut(d,chain(q,[(.013,-.010,.084),(.024,-.0015,.0850),(.036,.0005,.0825),(.049,-.004,.0745),(.058,-.012,.064)],[.0026,.0036,.0040,.0034,.002]),k=.004)                              # happy crescent eyes
        d=smin(d,cap(q,(.094,-.030,-.012),(.095,-.062,-.008),.0095,.011),.008); return d
    h=carve(mat,head,(-.13,-.20,-.13),(.13,.14,.135),.0042,1350,uv=False,weight=face_weight); m+=h.scale(hs).rot(4).map(lambda v:v+hc)
    for sd in (-1,1): m+=tube(mat,[(sd*.232+.0*t,1.545-.205-.045*math.cos(t),.02+.045*math.sin(t)) for t in np.linspace(0,2*math.pi,11)],.011,6,cap=False)
    m+=hand(mat,RW,(-.12,.22,1),(.25,1,-.12),-1,[.18,.22,.26,.32],.16,2.05,330,.35,fat=1.3)+hand(mat,LW,(.25,-.55,.8),(0,-1,-.45),1,.22,.12,2.05,300,fat=1.3)
    m=tidy(m.scale((H-.42)/1.83).move(0,.42,0)).boxuv()
    s=H/7.6; b=lathe(mat,[(3.35*s,0),(3.42*s,.05),(3.42*s,.13),(3.22*s,.17),(3.18*s,.28),(3.32*s,.33),(3.32*s,.40),(3.2*s,.44),(0,.44)],36).scale(1,1,.92).move(0,0,.55*s)
    for i in range(18): a=(i-8.5)*11.5; b+=lathe(mat,[(.075*s,0),(.052*s,.045*s),(0,.06*s)],7).rot(90).move(0,.225,3.2*s).rot(0,a).scale(1,1,.92).move(0,0,.55*s)
    return m+b.boxuv()

# ===================================================================== FACES OF ROOT AND MOSS (wall relief)
_RF=[ # height, face, extras.  br = brow drop at the nose (+ cross, - sorrow)
 (.68,dict(nose=2.0,hook=2.6,brow=1.5,sad=-1.0,smile=-1.1,gaunt=.8,age=1.,lids=.5,jaw=1.1,w=1.05),dict(beard=9,L=.24,br=1.0,hair=9,st=1.,moss=.25)),            # 0 cross old codger
 (.62,dict(nose=1.6,hook=-1.2,brow=1.3,sad=.4,smile=1.5,gaunt=0,age=.8,lids=.62,jaw=1.2,w=1.14,mouth=1.5),dict(beard=8,L=.16,br=-.5,hair=8,st=.8,cheek=1.,moss=.4)),   # 1 laughing
 (.70,dict(nose=2.2,hook=.6,brow=1.4,sad=.9,smile=-.3,gaunt=.6,age=1.1,lids=1.35),dict(beard=11,L=.30,br=-.8,hair=7,st=1.7,moss=.5)),                                 # 2 asleep on his moustache
 (.44,dict(nose=.8,brow=.8,sad=.2,smile=1.0,gaunt=0,age=0,lids=.25,fem=True,w=.97),dict(beard=0,L=.05,br=-.3,hair=15,st=0,curl=1.,moss=.3)),                         # 3 bright youth
 (.42,dict(nose=.9,brow=.9,sad=.7,smile=-.2,gaunt=.0,age=0,lids=.0,mouth=2.4,w=.96),dict(beard=2,L=.05,br=-1.0,hair=12,st=0,curl=.6,moss=.2)),                       # 4 startled youth
 (.36,dict(nose=.55,hook=-1.,brow=.8,sad=.0,smile=1.7,gaunt=0,age=.0,lids=.3,ear=2.0,jaw=1.05,w=1.18),dict(beard=0,L=.03,br=.2,hair=9,st=0,cheek=1.2,curl=1.,moss=.35)),  # 5 pipsqueak, all ears
 (.35,dict(nose=.6,hook=-1.4,brow=1.2,sad=-.8,smile=-1.6,gaunt=0,age=.1,lids=.35,ear=1.5,w=1.16),dict(beard=0,L=.03,br=1.1,hair=11,st=0,cheek=1.3,curl=.3,moss=.2)),       # 6 pipsqueak in a sulk
 (.58,dict(nose=2.3,hook=3.6,brow=1.1,sad=.3,smile=.5,gaunt=1.1,age=1.4,lids=.6,jaw=.9,w=.94),dict(beard=3,L=.07,br=-.2,hair=13,st=0,chin=1.,moss=.3)),                 # 7 toothless granny
 (.66,dict(nose=1.5,hook=1.,brow=1.2,sad=1.8,smile=-1.5,gaunt=.8,age=1.,lids=.7),dict(beard=10,L=.24,br=-1.6,hair=8,st=1.2,tears=True,moss=.45)),                       # 8 the sorrowful one
 (.52,dict(nose=1.7,hook=1.6,brow=1.2,sad=-.2,smile=1.1,gaunt=.6,age=.5,lids=.2,wink=1.35,w=1.02),dict(beard=5,L=.12,br=.4,hair=9,st=.6,fork=1.,moss=.3)),              # 9 sly winker
 (.60,dict(nose=1.5,hook=.8,brow=1.7,sad=-1.6,smile=-.6,gaunt=.6,age=1.,lids=.15,mouth=2.8,jaw=1.2,w=1.06),dict(beard=9,L=.14,br=1.6,hair=12,st=.5,moss=.15)),          # 10 roaring
 (.70,dict(nose=1.6,hook=.3,brow=1.1,sad=.2,smile=.15,gaunt=.9,age=.9,lids=.72,w=.88),dict(beard=8,L=.34,br=.0,hair=8,st=1.1,twist=1.,moss=.5))]                         # 11 calm and very old
def _root(mat,pts,r0,r1,n=8,seg=5,seed=0,wob=.004):
    seg=4 if r0<.0105 else 5; n=max(5,n-1)
    P=spline(pts,n); t=np.linspace(0,1,n); P=P+wob*np.stack([noise3(np.stack([t*5+seed*3.1,t*0+o,t*0],1)) for o in (0,9,17)],1)*np.minimum(1,t*4)[:,None]; R=(r0+(r1-r0)*t**.8)*(1+.16*noise3(np.stack([t*9+seed,t*0,t*0],1))); return tube(mat,P,R,seg,cap=False)
@kept
def root_face(seed=0):
    """a face grown out of roots and moss, 0.35-0.70 m high. WALL RELIEF (back on z=0). seed 0..11, all different characters"""
    s=int(seed)%12; H,f,x=_RF[s]; g=x.get; r=np.random.default_rng(s+31); f=dict(f); hd=[]; br=g('br',0); b='root_bark'
    def sdf(p):
        d=head_sdf(p,neck=False,seed=s*3+1,**f); q=sym(p); X,Y,Z=q.T
        if g('cheek'): d=smin(d,ell(q,(.048,-.034,.058),(.026,.023,.025)),.016)
        if g('chin'): d=smin(d,chain(p,[(0,-.10,.066),(0,-.118,.092)],[.018,.011]),.015)
        e=np.hypot(X-.031,(Y-.002)*1.15); m=np.hypot(X*.8,Y+.068); c=np.minimum(e,m*.95+.008); n=noise3(p*[19,15,19]+s*2.7); ph=c*330+3.4*n+Y*40*(X>.055)
        d=d-.0042*(fold(ph)-.5)*step(.017,.034,c)*(1-.55*np.exp(-((X/.014)**2)-((Y+.03)/.03)**2)); d=d-.004*fbm(p*26+s,2)
        rim=ell(p,(0,-.004,.0),(.098*f.get('w',1),.128,.050))-.012*fold(np.arctan2(X,Y)*11+3*n); d=smin(d,rim,.018)       # the knot of wood it grows from
        return smax(d,-Z-.0,.002)
    m=carve(b,sdf,(-.14 if f.get('ear',1)<1.3 else -.17,-.15,-.001),(.14 if f.get('ear',1)<1.3 else .17,.145,.165),.0043,1050,uv=False,weight=face_weight)
    w=f.get('w',1.)
    for sd in (1,-1):                                                                              # eyes, brows, cheek roots
        lid=f.get('lids',.3) if sd>0 or f.get('wink') is None else f['wink']
        if lid<1: m+=lathe('moss_glow',[(.0178,0),(.0145,.0098),(.0080,.0158),(0,.0181)],8,cap=False).rot(90).scale(w,1,1).move(sd*.0305*w,-.001,.0625); m+=lathe('coal',[(.0056,0),(0,.0008)],6,cap=False).rot(90,sd*3).move(sd*.0290*w,-.0018,.0812)
        m+=_root(b,[(sd*.092*w,.008+.0*br,.030),(sd*.066*w,.034+.004*br,.066),(sd*.036*w,.0385-.003*br,.0885),(sd*.010*w,.026-.011*br,.0985),(sd*.004,.0-.010*br,.104)],.0072,.0050,9,5,s+sd,.003); m+=_root(b,[(sd*.080*w,.052,.030),(sd*.052*w,.049+.003*br,.078),(sd*.022*w,.041-.008*br,.0935),(sd*.007,.052,.090)],.0052,.0030,7,4,s*2+sd,.003)
        m+=_root(b,[(sd*.100*w,-.005,.012),(sd*.085*w,-.045,.045),(sd*.062*w,-.082,.062),(sd*.030*w,-.112,.066),(sd*.012,-.128-.2*g('L',.1),.052)],.0095,.0045,9,5,s*5+sd,.005)
        if g('st'): st=g('st'); m+=_root(b,[(sd*.004,-.052,.104),(sd*.026,-.058,.098),(sd*.050,-.074-.02*st,.080),(sd*.066,-.085-.075*st,.062),(sd*(.082 if st<1.5 else .070),-.080-.115*st,.050)],.0092,.0022,9,5,s*7+sd,.004); m+=_root(b,[(sd*.004,-.055,.100),(sd*.028,-.068,.092),(sd*.046,-.095-.03*st,.076),(sd*.050,-.12-.07*st,.062)],.0070,.0020,7,4,s*9+sd,.004)
        if g('tears'): m+=tube('moss_glow',[(sd*.036,-.018,.083),(sd*.040,-.035,.080),(sd*.039,-.056,.080),(sd*.043,-.080,.074)],[.0022,.0028,.0024,.0042],4)
    L=g('L',.1); nb=g('beard',0)
    for i in range(nb):                                                                            # hanging beard roots
        u=(i-(nb-1)/2)/max(1,(nb-1)/2); fk=g('fork',0)*.03*np.sign(u); l=L*(1-.55*abs(u)**1.6)*r.uniform(.8,1.12); x0=u*.058*w; z0=.070-.030*u*u; tw=g('twist',0)
        P=[(x0,-.088+.018*u*u,z0),(x0*1.12+r.normal()*.004,-.115-l*.25,z0+.010),(x0*(.85-.5*tw*.6)+fk+r.normal()*.010+tw*.018*math.sin(i*2.),-.12-l*.62,z0*.9),(x0*(.6-.5*tw*.6)+fk*1.8+r.normal()*.014,-.12-l,z0*.55+r.uniform(-.01,.02))]
        m+=_root(b,P,r.uniform(.0085,.0125),.0018,10,5,s*13+i,.007)
        if i%2==0: q=A(P[2]); m+=_root(b,[tuple(A(P[1])*.5+q*.5),tuple(q+[r.choice([-1,1])*.02,-.02,.006]),tuple(q+[r.normal()*.03,-.06,-.01])],.0045,.0012,6,4,i,.004)
    nh=g('hair',8); cu=g('curl',0)
    for i in range(nh):                                                                            # roots streaming away over the wall
        a=math.radians(-118+236*(i+.5*r.random())/(nh-.5)); sx,sy=math.sin(a),math.cos(a); R0=A([.078*w*sx,.02+.098*sy,.040]); l=r.uniform(.07,.15)*(1.1 if abs(a)<1.2 else .8)*(1-.35*cu); tn=A([sy,-sx,0])*r.choice([-1,1]); d=A([sx,sy,0])
        P=[R0*[.86,.86,1.25],R0+[0,0,.004],R0+d*l*.45+tn*l*.16+[0,0,-.018],R0+d*l*(.85-.2*cu)+tn*l*(.05+.35*cu)+[0,0,-.030],R0+d*l*(1-.55*cu)+tn*l*(-.15+.75*cu)+[0,0,-.034+.02*cu]]; m+=_root(b,P,r.uniform(.0085,.0135),.0016,9,5,s*17+i,.006)
        if i%3==0: m+=_root(b,[P[2],P[2]+d*l*.25-tn*l*.25,P[3]-tn*l*.45+[0,-.01,-.005]],.0055,.0014,6,4,s+i,.004)
    th=g('moss',.3); m=paint(m,b,'moss',lambda c,n:(n[:,1]+.25*n[:,2]+.9*noise3(c*21+s*4.1)>.98-.55*th)&(np.abs(c[:,0])+9*np.abs(c[:,1]+.067)*0>.0)&~((np.abs(np.abs(c[:,0])-.031)<.019)&(np.abs(c[:,1])<.016))&(np.exp(-(c[:,0]/.03)**2-((c[:,1]+.067)/.018)**2)<.5))
    for i in range(int(5+10*th)):                                                                  # cushions of moss
        a=r.uniform(-2.2,2.2); R=r.uniform(.080,.115); m+=sphere('moss' if i%4 else 'moss_glow',r.uniform(.007,.014) if i%4 else .0055,6,4,sy=.6).rot(60).move(R*w*math.sin(a),.015+R*1.05*math.cos(a),r.uniform(.022,.045))
    m=m.rot(0,0,r.uniform(-7,7)).map(lambda v:np.stack([v[:,0],v[:,1],np.maximum(v[:,2],0)*1.05],1)); lo,hi=m.bounds(); k=H/(hi[1]-lo[1]); return tidy(m.move(-(lo[0]+hi[0])/2,-lo[1],0).scale(k),.0008).boxuv()

@kept
def gawping_face(H=1.8,mat='statue_stone'):
    """giant stone face with its mouth wide open. WALL RELIEF (back on z=0, 0.35 deep). The face's own left eye (at +x, viewer's right) is a round push button:
    centre (0.33,1.235)*H/1.8, front at z~0.27"""
    ec=A([.33,1.235,.115])
    def sdf(p):
        q=sym(p); x,y,z=q.T; X=p[:,0]; n=noise3(p*3.1)
        d=ell(p,(0,.93,-.02),(.80,.89,.215)); d=smin(d,ell(q,(.43,.80,.10),(.21,.27,.145)),.08); d=smin(d,ell(p,(0,1.45,.06),(.52,.24,.145)),.10); d=smin(d,ell(p,(0,.135,.08),(.27,.14,.15)),.09)
        rr=np.sqrt((x/.315)**2+((y-.475)/.345)**2); ring_=np.sqrt(((rr-1)*.32)**2+(z-.205)**2)-.080-.008*np.cos(np.arctan2(X,y-.475)*3); d=smin(d,ring_,.035); d=smax(d,-np.maximum((rr-.86)*.30,-(z-.045)),.022)
        d=np.minimum(d,smax(np.maximum(sd_box(q,(.078,.735,.125),(.070,.085,.045),.022),-1*np.ones(len(p))),-(y-.60),.01)); d=np.minimum(d,sd_box(q,(.205,.70,.105),(.052,.066,.04),.02)); d=np.minimum(d,smin(ell(p,(0,.235,.115),(.17,.075,.10)),ell(p,(0,.215,.20),(.13,.045,.075)),.03)+.012*np.exp(-(x/.012)**2))
        d=smin(d,chain(p,[(0,1.36,.185),(0,1.14,.255),(0,1.00,.285)],[.055,.065,.090],.04),.05); d=smin(d,ell(q,(.095,.965,.225),(.078,.062,.080)),.03); d=smax(d,-ell(q,(.055,.905,.275),(.036,.030,.050)),.012)
        for sg in (1,-1):
            c=ec*[sg,1,1]; e=np.linalg.norm((p-c)/[1.12,1.,.80],axis=1); d=smax(d,-(np.linalg.norm((p-c-[0,0,.10])/[1.15,1.,1.],axis=1)-.185),.05)
            if sg<0: d=smin(d,(e-.150)*.85,.01); d=np.minimum(d,smax((e-.172)*.85,-(y-(1.262-.9*(x-.33)**2)),.008)); d=np.minimum(d,smax((e-.170)*.85,y-(1.175+.7*(x-.33)**2),.008)); d=smax(d,-ell(p,c+[.015,-.02,.150],(.036,.036,.045)),.008)
            else: tr=np.sqrt((np.hypot(X-c[0],y-c[1])-.158)**2+(z-.165)**2)-.034; d=smin(d,tr,.02); d=smax(d,-np.maximum(np.hypot(X-c[0],y-c[1])-.128,-(z-.10)),.008)
        d=smin(d,chain(q,[(.085,1.40,.215),(.30,1.525,.205),(.56,1.42,.10)],[.040,.052,.026],.02),.035)
        d=smax(d,-chain(q,[(.165,1.02,.245),(.41,.86,.23),(.47,.55,.18)],[.018,.022,.012],.02),.035); d=d+.010*np.sin(y*88+5*n)*step(1.55,1.60,y)*step(.42,.25,x)
        cl=np.arctan2(X,y-.93); fr=np.sqrt((x/.86)**2+((y-.92)/.90)**2); lock=np.maximum(np.abs(fr-.96)*.80-.075-.028*np.cos(cl*22+2.5*fr*6),z-.115-.035*np.cos(cl*22+2.5*fr*6)-.02); lock=np.where((y<.36),1.,lock); d=smin(d,lock,.02)          # wreath of stone curls
        d=smin(d,ell(q,(.80,.98,.04),(.06,.17,.085)),.03); d=d-worn(p,.010,5,4)
        d=chip(d,p,(-.62,.40,.16),.10,2); d=chip(d,p,(.20,1.66,.16),.09,5); d=chip(d,p,(.10,.99,.37),.045,7); return smax(d,-z,.003)
    m=carve(mat,sdf,(-.92,-.02,-.001),(.92,1.86,.40),.0165,2300,uv=False,weight=lambda V:np.where((np.abs(V[:,0])<.6),1.5,.6))
    m=m+lathe(mat,[(0,.0),(.118,.0),(.118,.075),(.104,.092),(.084,.092),(.078,.080),(.050,.082),(.040,.100),(0,.106)],18).rot(90).move(ec[0],ec[1],.105)+lathe('coal',[(.30,0),(0,.002)],14,cap=False).rot(90).scale(1,1.08,1).move(0,.475,.052)
    lo,hi=m.bounds(); m=m.move(0,-lo[1],0); m=tidy(m.scale(H/(hi[1]-lo[1]))).boxuv(); return m

@kept
def evil_stump(reach=2.5,seed=0):
    """old stump 0.9 m wide with a weeping child's face (towards +z), eight writhing roots (tips up to `reach` m from the centre), red sap"""
    b='bark_black'; r=np.random.default_rng(seed+4); fc=A([0,.455,.250]); fs_=2.05; top=lambda x,z:.80+.10*x-.06*z+.035*np.sin(np.arctan2(x,z)*5+1)
    ang=[24,66,112,155,200,246,292,336]
    def sdf(p):
        x,y,z=p.T; th=np.arctan2(x,z); rr=np.hypot(x,z); n=noise3(np.stack([np.sin(th)*2.,y*1.7,np.cos(th)*2.],1)+3); R=.355+.10*np.exp(-np.maximum(y,0)*5.5)+.03*np.sin(3*th+1)+.018*n
        fl=sum(np.exp(-((((th-math.radians(a)+np.pi)%(2*np.pi))-np.pi)/.20)**2) for a in ang); R=R+.13*fl*np.exp(-np.maximum(y,0)*6.5)
        face=np.exp(-((x/.21)**2)-(((y-.45)/.27)**2))*(z>0); bark=.034*(1-np.clip(face*1.7,0,1)); d=(rr-R)*.85-bark*(fold(th*19+4.2*n+1.2*np.sin(y*9))-.55)-.010*(1-face)*fbm(p*13,2)
        d=smax(d,y-top(x,z)-.05*np.maximum(0,noise3(np.stack([th*4,th*0,th*0],1)))*(rr>.24),.012); d=smax(d,-np.maximum(rr-.265-.02*n,-(y-(top(x,z)-.05))),.014)
        h=head_sdf((p-fc)/fs_,w=1.10,gaunt=0,nose=.45,hook=-.8,brow=1.0,sad=2.6,smile=-2.2,lids=.72,age=.2,mouth=2.8,jaw=1.0,ear=.2,neck=False,seed=5)*fs_; h=smin(h,ell(sym(p),(.098,.375,.362),(.056,.050,.046)),.03); q=(p-fc)/fs_; h=h+.0045*np.sin(np.hypot(q[:,0]*1.2,q[:,1]+.02)*210+5*n)*step(.030,.055,np.hypot(np.abs(q[:,0])-.03,q[:,1]))*step(.034,.055,np.hypot(q[:,0],q[:,1]+.07))
        d=smin(d,h,.022); kn=ell(p,(-.33,.60,.17),(.075,.085,.07)); d=smin(d,kn,.04); d=smax(d,-ell(p,(-.385,.605,.20),(.028,.036,.045)),.01); return np.maximum(d,-y)
    m=carve(b,sdf,(-.66,-.02,-.66),(.66,1.0,.66),.0115,1750,uv=False,weight=lambda V:np.where((V[:,2]>.24)&(np.abs(V[:,0])<.17)&(np.abs(V[:,1]-.44)<.24),14.,.7)*np.where((V[:,2]>.30)&(np.abs(V[:,0])<.11)&(np.abs(V[:,1]-.42)<.14),2.,1.))
    m+=lathe('end_grain',[(.285,0),(.15,.006),(0,-.006)],14,cap=False).rot(3.4,0,5.7).move(0,.748,0)
    for i,a in enumerate(ang):
        a=math.radians(a+r.uniform(-5,5)); d=A([math.sin(a),0,math.cos(a)]); t=A([d[2],0,-d[0]]); L=reach*r.uniform(.80,1.0); k=r.choice([-1,1]); P=[d*.26+[0,.16,0],d*.46+[0,.150,0],d*(.46+(L-.46)*.18)+t*k*.07+[0,r.uniform(.10,.24),0],d*(.46+(L-.46)*.40)+t*k*.20+[0,.035,0],d*(.46+(L-.46)*.60)-t*k*.10+[0,r.uniform(.05,.20),0],d*(.46+(L-.46)*.82)-t*k*.22+[0,.03,0],d*L*.97-t*k*.02+[0,.025,0],d*L+t*k*.10+[0,r.uniform(.06,.24),0]]
        n=17; q=spline(P,n); tt=np.linspace(0,1,n); q=q+.022*np.stack([noise3(np.stack([tt*9+i*7,tt*0+o,tt*0],1)) for o in (0,5,11)],1)*[1,.5,1]; R=np.interp(tt,[0,.12,.35,.7,.93,1],[.125,.100,.068,.040,.016,.004])*(1+.18*noise3(np.stack([tt*13+i,tt*0,tt*0],1))); q[:,1]=np.maximum(q[:,1],R*.35); m+=tube(b,q,R,7,cap=False)
        for j in (6,10,13): s_=r.choice([-1,1]); l=r.uniform(.22,.45)*reach/2.5; m+=tube(b,spline([q[j],q[j]+t*s_*l*.4+d*l*.25+[0,.05,0],q[j]+t*s_*l*.8+d*l*.4-[0,q[j][1]-.012,0],q[j]+t*s_*l+d*l*.75+[0,-q[j][1]+.03,0]],7),np.interp(np.linspace(0,1,7),[0,1],[R[j]*.55,.004]),4,cap=False)
    sap='wax_red'
    for sd,l in ((1,1.),(-1,.8)):                                                                   # tears of sap
        e=fc+fs_*A([sd*.034,-.014,.0815])+A([0,0,.004]); m+=tube(sap,[e,e+[sd*.006,-.032,-.006],e+[sd*.008,-.075,-.002],e+[sd*.004,-.125*l-.02,-.016],e+[sd*.006,-.20*l,-.045]],[.0045,.0072,.0062,.0066,.0115],5); m+=sphere(sap,.0125,6,4,sy=1.3).move(*(e+[sd*.006,-.215*l-.012,-.040])); m+=tube(sap,[e+[-sd*.012,-.002,.002],e+[-sd*.016,-.05,-.004],e+[-sd*.013,-.085,-.008]],[.003,.005,.007],4)
    for x,y,z,l in ((-.355,.565,.215,.20),(.30,.70,.20,.24),(-.17,.78,.30,.16)):
        P=A([(x,y,z),(x*1.03,y-l*.4,z*1.05+.02),(x*1.06,y-l,z*1.08+.03)]); m+=tube(sap,P,[.006,.009,.013],5)
    for i in range(7): a=r.uniform(-1.1,1.1); d=r.uniform(.52,.95); R=r.uniform(.03,.10); m+=lathe(sap,[(R,0),(R*.86,.007),(0,.010)],9,cap=False).scale(1,1,r.uniform(.6,1)).rot(0,r.uniform(0,180)).move(d*math.sin(a),.001,d*math.cos(a))
    return tidy(m).boxuv()

# ===================================================================== CARVED HEADS FOR DOORS (wall relief, 0.6 m)
def _relief(mat,sdf,H,tris,w=.36): m=carve(mat,lambda p:smax(sdf(p),-p[:,2],.003),(-w,-.02,-.001),(w,.68,.26),.0062,tris,uv=False); lo,hi=m.bounds(); return tidy(m.move(0,-lo[1],0).scale(H/(hi[1]-lo[1]))).boxuv()
@kept
def face_bull(mat='wood_fancy',H=.6):
    """snorting bull with ring (brass). Relief: back z=0, base y=0"""
    def sdf(p):
        q=sym(p); x,y,z=q.T; n=noise3(p*14); d=smin(ell(p,(0,.42,.02),(.150,.150,.105)),chain(p,[(0,.36,.065),(0,.22,.105),(0,.135,.120)],[.105,.080,.082],.05),.05)
        d=smin(d,ell(q,(.055,.115,.135),(.055,.050,.050)),.03); d=smax(d,-ell(q,(.062,.128,.185),(.022,.017,.030)),.010); d=smax(d,-chain(q,[(0,.075,.185),(.055,.070,.165),(.098,.105,.115)],.007),.010); d=smin(d,ell(p,(0,.048,.105),(.062,.030,.055)),.02)
        d=smax(d,-ell(q,(.098,.375,.115),(.036,.026,.030)),.012); d=smin(d,sd_sphere(q,(.095,.372,.085),.026),.005); d=smin(d,chain(q,[(.050,.385,.135),(.095,.415,.125),(.145,.385,.075)],[.014,.018,.012],.01),.012)
        d=smin(d,sd_tri(q,(.140,.400,.050),(.150,.340,.045),(.270,.350,.030))-.016,.02); d=smax(d,-(sd_tri(q,(.165,.385,.075),(.170,.355,.070),(.245,.355,.055))-.008),.008)
        d=np.minimum(d,chain(q,[(.085,.505,.060),(.190,.520,.075),(.268,.575,.080),(.262,.655,.060)],[.046,.040,.027,.004],.02)-.0035*np.sin(x*150)*(x<.23)); cr=ell(p,(0,.505,.085),(.088,.070,.065)); d=smin(d,cr-.013*fold(p[:,0]*110+7*n)*fold(p[:,1]*85+5*n),.012)
        d=d-.0035*(fold(y*95+x*60+6*n)-.5)*(y>.17)*(y<.44); neck=ell(p,(0,.30,-.02),(.205,.26,.085)); d=smin(d,neck-.010*fold(np.arctan2(x,y-.32)*16+2*n),.02); return d
    m=_relief(mat,sdf,H,1250); k=H/.64; return m+tube('brass',[(.046*k*math.sin(t),.085*k-.046*k*math.cos(t),.200*k+.012*k*math.cos(t)) for t in np.linspace(.55,5.73,12)],.0068*k,5)
@kept
def face_jester(mat='wood_fancy',H=.6):
    """leering jester, three-pointed cap with bells (brass), ruff. Relief: back z=0, base y=0"""
    c=A([0,.29,.045]); k=1.22
    def sdf(p):
        x,y,z=p.T; q=sym(p); h=head_sdf((p-c)/k,w=1.03,gaunt=.9,nose=1.9,hook=2.4,brow=1.4,sad=-1.1,smile=2.6,lids=.35,age=1.2,jaw=1.0,mouth=1.5,ear=1.1,neck=False,seed=8)*k; h=smin(h,chain(p,[c+A([0,-.105,.068])*k,c+A([0,-.125,.095])*k],[.022,.013]),.015); h=smin(h,ell(q,c+A([.050,-.030,.060])*k,A([.024,.018,.020])*k),.012)
        cap_=ell(p,(0,.405,.035),(.118,.075,.110)); cap_=smax(cap_,-(y-.372-.25*np.abs(x)),.01)
        lobes=np.minimum(chain(q,[(.055,.425,.055),(.150,.505,.075),(.235,.485,.070),(.262,.395,.055)],[.066,.052,.036,.014],.03),chain(p,[(0,.44,.05),(.012,.535,.075),(-.020,.605,.085),(-.07,.615,.075)],[.062,.050,.034,.014],.03)); g=smin(cap_,lobes,.03)-.004*(fold(x*75+y*55)-.5); band=smax(np.abs(np.linalg.norm((p-[0,.38,.03])/[.125,.6,.125],axis=1)-1)*.10-.010,np.abs(y-.376-.25*np.abs(x))-.016,.006); g=smin(g,band,.004)
        th=np.arctan2(x,y-.27); rr=np.sqrt((x/.205)**2+((y-.215)/.175)**2); ruff=np.maximum((rr-1)*.17,np.abs(z-.035-.022*np.sin(np.arctan2(x,-(y-.23))*15))-.020); ruff=np.maximum(ruff,y-.25-.0*x); return np.minimum(smin(h,g,.004),ruff-.004)
    m=carve(mat,lambda p:smax(sdf(p),-p[:,2],.003),(-.31,0,-.001),(.31,.67,.27),.0058,1650,uv=False,weight=lambda V:.35+20*np.exp(-(((V-(c+A([0,-.02,.09])*k))/[.075,.085,.07])**2).sum(1))); lo,hi=m.bounds()
    for p in ((.262,.372,.060),(-.262,.372,.060),(-.092,.604,.080)): m+=sphere('brass',.021,8,6).move(p[0],p[1]-.021,p[2])+box('brass',.030,.004,.030).move(p[0],p[1]-.012,p[2])
    return tidy(m.move(0,-lo[1],0).scale(H/(hi[1]-lo[1]))).boxuv()
@kept
def face_lion(mat='wood_fancy',H=.6,ring=True):
    """roaring lion with a full mane, knocker ring in the jaws (brass). Relief: back z=0, base y=0"""
    c=A([0,.315,.0])
    def sdf(p):
        q=sym(p); x,y,z=q.T; Y=y-.315; n=noise3(p*9+2); th=np.arctan2(p[:,0],Y); rr=np.hypot(x*1.02,Y*.95)
        d=smin(ell(p,(0,.345,.060),(.135,.145,.100)),ell(p,(0,.270,.120),(.082,.070,.075)),.04); d=smin(d,ell(q,(.040,.243,.170),(.045,.036,.036)),.02); d=smin(d,chain(p,[(0,.415,.140),(0,.340,.172),(0,.292,.196)],[.026,.028,.024],.02),.02); d=smin(d,ell(p,(0,.283,.203),(.034,.017,.016)),.008)
        d=smin(d,chain(q,[(.020,.395,.152),(.062,.418,.146),(.112,.388,.105)],[.017,.022,.014],.01),.015); d=smax(d,-ell(q,(.064,.362,.158),(.030,.019,.026)),.010); d=smin(d,sd_sphere(q,(.062,.360,.128),.0215),.004); d=smax(d,-chain(q,[(.030,.330,.182),(.075,.300,.150),(.100,.240,.115)],.007),.014)
        d=smax(d,-ell(p,(0,.178,.150),(.056,.042,.075)),.012); jaw=smin(chain(q,[(.0,.128,.150),(.045,.140,.135),(.090,.205,.085)],[.026,.024,.022],.01),ell(p,(0,.112,.135),(.045,.030,.040)),.02); d=smin(d,jaw,.012); d=np.minimum(d,ell(p,(0,.165,.120),(.030,.016,.055)))
        for a,b,r_ in (((.036,.222,.176),(.034,.172,.170),.0105),((.034,.142,.166),(.036,.182,.170),.0095)): d=np.minimum(d,cap(q,a,b,r_,.002))
        for i,(R0,R1,zz,N,o) in enumerate(((.125,.215,.085,15,0.),(.175,.285,.045,17,.5),(.215,.330,.018,19,.2))):
            w_=th*N/(2*np.pi)+o+.25*np.sin(rr*26+i*2)+.18*n; f=np.abs((w_%1)-.5)*2; tip=R1*(1.-.22*f**1.5)+.012*np.sin(np.floor(w_)*2.4); lay=np.maximum(np.maximum(np.abs(z-zz*.6-.02)-(.6*zz+.028-.024*f**2)*step(R1*1.02,R0,rr)-.004,rr-tip),R0*.6-rr)*.8; d=smin(d,lay,.010)
        d=smin(d,ell(q,(.122,.455,.070),(.036,.040,.030)),.012); d=smax(d,-ell(q,(.122,.452,.100),(.019,.022,.020)),.008); return d
    m=carve(mat,lambda p:smax(sdf(p),-p[:,2],.003),(-.33,-.04,-.001),(.33,.67,.25),.0062,1800,uv=False,weight=lambda V:.45+9*np.exp(-(((V-[0,.27,.15])/[.10,.14,.09])**2).sum(1))); lo,hi=m.bounds()
    if ring: m+=tube('brass',[(.078*math.sin(t),.100-.078*math.cos(t),.158+.020*math.cos(t)) for t in np.linspace(0,2*math.pi,19)],.0088,6,cap=False)
    return tidy(m.move(0,-lo[1],0).scale(H/(hi[1]-lo[1]))).boxuv()
@kept
def stag_shield(H=.95):
    """white shield with a carved stag's head, ivy in its antlers. Stands on its point, leaning back is up to you; back about z=0"""
    from props.bones import antler
    def P(u,v,z=0.): w=np.where(v>.55,.36,.36*np.sin(np.clip(v/.55,0,1)*np.pi/2)**.72); t=v*.95+.030*np.abs(u)**2*(v>.99)*0; return np.stack([u*w,t,.085*(1-u*u)*(1-.3*(1-v))+z],1)
    nu,nv=8,10; u,v=np.meshgrid(np.linspace(-1,1,nu+1),np.linspace(0,1,nv+1)); u=u.ravel();v=v.ravel(); F=[];w=nu+1
    for j in range(nv):
        for i in range(nu): a=j*w+i; F+=[[a,a+1,a+w+1],[a,a+w+1,a+w]]
    m=Mesh().add('wood_painted_floral' if 0 else 'ceramic_white',P(u,v),F,np.zeros((len(u),2))); m.add('wood_dark',P(u,v,-.022),[f[::-1] for f in F],np.zeros((len(u),2)))
    rim=np.vstack([P(np.full(9,1.),np.linspace(0,1,9)),P(np.linspace(1,-1,9),np.ones(9))[1:],P(np.full(9,-1.),np.linspace(1,0,9))[1:]]); m+=tube('silver',rim+[0,0,-.008],.0165,6)
    def sdf(p):
        q=sym(p); d=smin(ell(p,(0,.50,.10),(.070,.080,.065)),chain(p,[(0,.47,.125),(0,.375,.165),(0,.315,.175)],[.055,.038,.032],.03),.03); d=smin(d,chain(p,[(0,.48,.06),(0,.34,.07),(0,.20,.08)],[.085,.090,.055],.04)-.008*(fold(np.arctan2(p[:,0],p[:,1]-.62)*46+3*noise3(p*14))-.4),.03)
        d=smax(d,-ell(q,(.052,.480,.145),(.018,.013,.018)),.007); d=smin(d,sd_sphere(q,(.050,.479,.133),.0125),.003); d=smin(d,chain(q,[(.030,.500,.150),(.062,.496,.128)],.010),.008); d=smax(d,-ell(q,(.016,.318,.200),(.008,.010,.012)),.005); d=smax(d,-chain(q,[(0,.296,.200),(.026,.306,.172)],.0035),.005)
        d=smin(d,sd_tri(q,(.062,.530,.085),(.070,.500,.080),(.165,.545,.085))-.010,.012); d=smin(d,sd_sphere(q,(.030,.565,.10),.020),.012); return smax(d,-(p[:,2]-.045),.004)
    m+=carve('silver',sdf,(-.18,.14,.03),(.18,.61,.23),.0062,900,uv=False,weight=lambda V:np.where((V[:,1]>.28)&(V[:,2]>.10),3.,.7))
    r=np.random.default_rng(1)
    for sd in (1,-1):
        an=antler('silver',sd,.62).rot(24,0,0).move(sd*.032,.565,.105); m+=an; B=spline([(0,0,0),(.05,.10,-.05),(.14,.24,-.09),(.19,.40,-.05),(.17,.55,.04)],26)*.62*[sd,1,1]@rotmat(24,0,0).T+[sd*.032,.565,.105]; t=np.linspace(0,26*.9,26); m+=tube('leaf_black' if 0 else 'root_bark',B+.017*np.stack([np.cos(t),0*t,np.sin(t)],1),.0032,3,cap=False)
        for i in range(2,26,2):
            c=B[i]+.021*A([math.cos(t[i]),0,math.sin(t[i])]); lf=Mesh().add('moss',[(0,0,0),(.017,.012,.005),(.013,.030,.001),(0,.041,.007),(-.013,.030,.001),(-.017,.012,.005)],[[0,1,2],[0,2,3],[0,3,4],[0,4,5]],np.zeros((6,2))); lf=lf+lf.flip(); m+=lf.rot(r.uniform(-50,30),0,r.uniform(-90,90)).rot(0,r.uniform(-50,50)).move(*c)
    lo,hi=m.bounds(); return tidy(m.scale(H/1.12),.0004).boxuv()

# ===================================================================== THE LIZARD GOD
def _cham_hand(p,W,f,n,grip,s=1.):
    """chameleon mitten: three fused fingers against two, claws. f = reach, n = palm normal, grip 0 open .. 1 closed"""
    B=frame(f,n); q=(p-A(W))@B/s; d=ell(q,(0,.12,-.01),(.115,.15,.065)); a=.35+1.0*grip
    for sg,k in ((1,3),(-1,2)):
        for i in range(k):
            x=(i-(k-1)/2)*.070; b=A([x*.8,.17,.0]) if 0 else A([sg*.075,.10+.062*(i-(k-1)/2)+.03,0]); u=A([sg*math.cos(a*.55),.30*(i-(k-1)/2)+.25,math.sin(a*.55)]); u/=np.linalg.norm(u); v=A([sg*math.cos(a*1.5),.22*(i-(k-1)/2)+.10,math.sin(a*1.5)]); v/=np.linalg.norm(v); m1=b+u*.13; t=m1+v*.11; w_=A([sg*math.cos(a*2.2),0,math.sin(a*2.2)]); c=t+w_*.075
            d=smin(d,chain(q,[b,m1,t],[.050,.047,.040],.02),.022); d=smin(d,cap(q,t,c,.030,.004),.012)
    return d*s
@kept
def lizard_god_altar(w=6.0,h=3.3,mat='sandstone'):
    """giant chameleon god filling a wall, arms out, its right hand (viewer's left, about (-1.95,1.30,1.35)) cupped to hold a bowl.
    WALL RELIEF: back on z=0, reaches z~2.1 with the altar slab (top at y=0.92, z 1.15..2.05)"""
    hc=A([0,2.02,.86]); RH=A([-1.90,1.12,1.20]); LH=A([1.95,1.55,1.05])
    def head(p):
        v=p-hc; q=sym(v); x,y,z=q.T; n=noise3(p*4)
        d=smin(ell(v,(0,.0,.0),(.56,.42,.58)),ell(v,(0,-.11,.46),(.37,.235,.42)),.14); d=smin(d,ell(v,(0,-.30,.24),(.40,.17,.50)),.08)
        cas=np.maximum(ell(v,(0,.48,-.18),(.30,.70,.50)),0*x-9); d=smin(d,cas,.16)
        ridge_=chain(v,[(0,.06,.80),(0,.26,.46),(0,.62,.18),(0,1.02,-.12),(0,1.10,-.30)],[.006,.028,.055,.060,.045],.03)-.020*np.abs(np.sin(y*19+z*8))*(y>.2); d=smin(d,ridge_,.035)
        d=smin(d,chain(q,[(.17,.05,.72),(.33,.20,.40),(.43,.42,.10),(.30,.78,-.08),(.06,1.06,-.22)],[.018,.042,.062,.055,.040],.03)-.016*np.abs(np.sin(y*24+x*9))*(y>.2),.035)
        d=smin(d,chain(q,[(.16,-.02,.66),(.42,-.13,.38),(.56,-.12,.05)],[.03,.045,.04],.03),.04)
        for sg in (1,-1):                                                                          # turret eyes look different ways
            o=A([sg*.42,.08,.34]); ax=A([sg*.72,.10,.70]) if sg>0 else A([sg*.55,-.30,.78]); ax/=np.linalg.norm(ax); u=(v-o)@ax; cone=smin(sd_sphere(v,o,.262),cap(v,o,o+ax*.26,.20,.135),.08); cone=cone-.013*np.cos(u*62)*step(.0,.06,u); d=smin(d,cone,.035); tip=o+ax*.395; d=smax(d,-cap(v,tip-ax*.045,tip+ax*.2,.070,.110),.012); d=smin(d,sd_sphere(v,tip-ax*.060,.066),.006)
        lp=chain(q,[(0,-.150,.875),(.20,-.150,.800),(.36,-.185,.52),(.50,-.140,.22),(.58,-.03,.04)],[.030,.030,.028,.024,.012],.02); d=smin(d,lp,.03); mline=chain(q,[(0,-.200,.900),(.20,-.202,.825),(.375,-.235,.53),(.515,-.180,.22),(.61,-.05,.03)],[.030,.030,.030,.026,.012],.02); d=smax(d,-mline,.018); d=smin(d,chain(q,[(0,-.262,.850),(.19,-.262,.775),(.35,-.290,.48),(.47,-.24,.2)],[.036,.034,.030,.020],.02),.03); d=smax(d,-ell(q,(.10,.015,.80),(.030,.022,.04)),.012)
        pouch=ell(v,(0,-.60,.10),(.33,.42,.36))-.024*(fold(np.arctan2(x,z)*15+1.5*n)-.4)*step(-.35,-.6,y); d=smin(d,pouch,.09)
        cell=np.sin(x*38+3*n)*np.sin(y*34+2*n)*np.sin(z*30); d=d-.010*np.clip(cell-.25,0,1)*(y<.4); d=smin(d,U(.01,*[sd_sphere(q,c,r_) for c,r_ in (((.47,-.21,.18),.040),((.52,-.12,-.05),.036),((.36,-.33,.36),.034),((.25,-.38,.52),.030))]),.015); return d
    def body(p):
        x,y,z=p.T; q=sym(p); n=noise3(p*2.6+4); d=smin(ell(p,(0,1.15,.20),(.98,.98,.46)),ell(p,(0,.55,.25),(.80,.60,.48)),.2); d=d-.022*(fold(np.hypot(x*1.15,y-2.3)*30+1.5*n)-.45)*(np.abs(x)<.62)*(y>.15)
        for S,E,W in ((A([-.72,1.52,.40]),A([-1.42,1.00,.62]),RH),(A([.72,1.52,.40]),A([1.45,1.12,.55]),LH)): d=smin(d,chain(p,[S,(S+E)/2+[0,.03,0],E],[.235,.215,.165],.06),.12); d=smin(d,chain(p,[E,(E+W)/2+[0,-.03,.02],W],[.170,.165,.105],.05),.05)-.0
        fr=chain(p,[(-1.35,1.23,.50),(-1.62,1.22,.60)],[.0,.0])*0+9
        for sg in (1,-1): K=A([sg*1.18,.80,.62]); F_=A([sg*.98,.16,.92]); d=smin(d,chain(p,[(sg*.55,.45,.30),K],[.34,.215],.05),.10); d=smin(d,chain(p,[K,(K+F_)/2+[sg*.03,0,-.02],F_],[.200,.150,.110],.05),.05); d=smin(d,_cham_hand(p,F_+[0,.0,-.02],(0,-.10,1),(0,-1,0),.12,1.05),.03)
        d=smin(d,_cham_hand(p,RH+[-.03,.02,.05],(-.35,.25,1),(.1,1,-.18),.72,1.25),.05); d=smin(d,_cham_hand(p,LH+[.03,.04,.03],(.30,.85,.55),(-.15,-.45,1),.15,1.25),.05)
        t=np.linspace(0,1,34); a=t*2*math.pi*1.62-.35; Rr=.60*(1-t)**.85+.07; cx,cy=2.28,.72; tail=[(.55,.42,.22),(1.05,.22,.30),(1.62,.17,.30)]+[(cx-Rr[i]*math.cos(a[i]+math.pi/2-.0)*1.0,cy-Rr[i]*math.sin(a[i]+math.pi/2),.24+.12*t[i]) for i in range(0,34,2)]; rt=np.interp(np.linspace(0,1,len(tail)),[0,.2,1],[.25,.185,.055]); td=chain(p,tail,rt,.02); d=smin(d,td-.012*np.sin(np.arctan2(y-cy,x-cx)*22)*(x>1.5),.05)
        return d
    def panel(p):
        x,y,z=p.T; o=sd_box(p,(0,1.62,.0),(2.95,1.66,.10),.02); o=np.minimum(o,sd_box(p,(0,.10,.10),(3.0,.13,.22),.03)); q=sym(p); o=np.minimum(o,np.maximum(sd_box(p,(0,1.65,.10),(2.95,1.62,.075),.02),-sd_box(p,(0,1.68,.2),(2.70,1.40,.4),.02)))
        r=np.hypot(x,y-2.05); th=np.arctan2(x,y-2.05); ray_=np.maximum(np.maximum(np.abs(z-.09)-.055,.80-r),r-1.02-.10*(1-np.abs(((th*15/np.pi)%1)-.5)*2)); return np.minimum(o,np.where((y>1.25)&(y<3.2),ray_*.7,1.))
    def sdf(p):
        d=smin(body(p),panel(p),.035); return smax(d-worn(p,.018,3.4,2)-worn(p,.006,11,5),-p[:,2],.004)
    hw=lambda V:1+10*np.exp(-(((V-hc-[0,0,.35])/[.75,.45,.55])**2).sum(1))
    m=carve(mat,sdf,(-3.05,0,-.001),(3.05,3.34,1.75),.036,3000,uv=False,weight=lambda V:np.where(V[:,2]>.35,3.,.6)*np.where(np.abs(V[:,0])>1.6,1.8,1.)); hd=carve(mat,lambda p:smax(head(p)-worn(p,.006,6,3),-p[:,2]+.05,.01),(-1.1,.75,.02),(1.1,3.32,2.0),.0235,2500,uv=False,weight=hw); m+=hd
    def altar(p):
        x,y,z=p.T; b=lambda y0,y1,wx,z0,z1,r=.012:sd_box(p,(0,(y0+y1)/2,(z0+z1)/2),(wx/2,(y1-y0)/2,(z1-z0)/2),r); d=np.minimum(np.minimum(b(-.1,.13,2.35,1.18,2.0),b(.1,.76,2.0,1.28,1.92)),np.minimum(b(.74,.92,2.55,1.12,2.08),b(.66,.76,2.2,1.22,1.98)))
        zig=np.abs(((x*3.2)%1)-.5)*2; d=smax(d,-np.maximum(np.maximum(np.abs(y-.44-.10*(zig-.5)*2)-.028,1.86-z),np.abs(x)-.86),.006); d=smax(d,-np.maximum(np.maximum(np.abs(np.hypot(x,(z-1.6)*1.0)-.24)-.016,.905-y),-1),.004); d=smax(d,-np.maximum(np.maximum(np.abs(x)-.022,np.abs(z-1.97)-.14),.895-y),.004)
        d=d-worn(p,.010,6,9); d=chip(d,p,(1.24,.90,2.05),.11,3,.01); d=chip(d,p,(-1.1,.12,2.0),.09,5,.01); return np.maximum(d,-y)
    m+=carve(mat,altar,(-1.32,0,1.05),(1.32,.95,2.12),.021,560,uv=False); return tidy(m.scale(w/6.0,h/3.3,1)).boxuv()

@kept
def lizardman_dancer(seed=0,mat='sandstone',plinth_=True):
    """dancing lizard man on one leg, tail swinging, kilt flying. 1.9 m with its drum base. seed 0 arms flung up, 1 turned the other way, one hand to the ground"""
    s=int(seed)%2; a=math.radians([-16,14][s]); T=[(0,1.02,0),(.02,1.42,-.05)] if s==0 else [(0,.98,0),(-.10,1.36,.08)]; P,C=A(T[0]),A(T[1]); hp=C+A([0,.19,.03]) if s==0 else C+A([-.05,.18,.07]); yaw=math.radians([18,-38][s]); F=dict(sh=.2)
    arms=[[(C+[.16,.03,0]),(.46,1.60,.10),(.47,1.88,.16),(.15,.9,.3),(-.4,.1,1)],[(C+[-.16,.03,0]),(-.45,1.36,.10),(-.60,1.62,.20),(-.5,.9,.1),(.6,.2,1)]] if s==0 else [[(C+[.16,.05,0]),(.38,1.58,-.05),(.62,1.76,.08),(.7,.7,.2),(-.3,.2,1)],[(C+[-.17,.0,.02]),(-.43,1.10,.14),(-.52,.82,.32),(-.2,-1,.4),(.2,.3,-1)]]
    legs=[[(.085,.95,0),(.10,.56,.13),(.03,.10,-.01),(.2,1)],[(-.09,.97,0),(-.30,.86,.33),(-.20,.52,.20),(-.4,1)]] if s==0 else [[(.09,.94,0),(.36,.98,.24),(.34,.62,.12),(.6,1)],[(-.08,.92,0),(-.13,.54,.15),(-.03,.10,.0),(-.3,1)]]
    def sdf(p):
        x,y,z=p.T; d=U(.07,ell(p,C-[0,.04,0],(.155,.19,.120)),chain(p,[C-[0,.1,0],(P+C)/2+A([0,-.02,.02]),P],[.110,.098,.112],.03),ell(p,P-[0,.03,.01],(.135,.11,.12))); d=smin(d,cap(p,arms[0][0],arms[1][0],.062),.04); d=smin(d,cap(p,C+[0,.10,0],hp,.080,.062),.04); d=d-.0045*(fold((y-.02*np.abs(x))*92)-.5)*(z>.02)*(np.abs(x-C[0]*.5)<.085)*(y>1.0)*(y<1.45)
        for S,E,W,f,n in arms: d=smin(d,chain(p,[S,(S+A(E))/2+[0,-.012,0],E],[.062,.058,.040],.02),.03); d=smin(d,chain(p,[E,(A(E)*.65+A(W)*.35),W],[.042,.046,.027],.02),.02); u=(A(W)-A(E)); L=np.linalg.norm(u); u/=L; al=(p-A(E))@u; d=np.minimum(d,smax(cap(p,E,W,.050,.034),np.abs(al-L*.80)-.026,.005))
        for H_,K,An,to in legs:
            H_,K,An=A(H_,float),A(K,float),A(An,float); t=A([to[0],0,to[1]],float); t/=np.linalg.norm(t); d=smin(d,chain(p,[H_,(H_+K)/2,K],[.100,.090,.056],.03),.05); An2=An+A([0,.10,-.05]); d=smin(d,chain(p,[K,(K*.6+An2*.4)-t*.02,An2],[.056,.060,.033],.03),.025); d=smin(d,cap(p,An2,An,.034,.034),.02)
            for k,an in enumerate((-.42,0,.42)): c_,s_=math.cos(an),math.sin(an); u=A([t[0]*c_+t[2]*s_,-.10 if An[1]<.2 else -.55,-t[0]*s_+t[2]*c_]); d=smin(d,chain(p,[An+[0,-.035,0],An+u*.10+[0,-.030,0],An+u*.165+[0,-.05,0]],[.034,.026,.022],.02),.015); d=np.minimum(d,cap(p,An+u*.165+[0,-.045,0],An+u*.215+[0,-.052,0],.015,.002))
            d=np.minimum(d,smax(cap(p,K,An2,.066,.046),np.abs((p-K)@((An2-K)/np.linalg.norm(An2-K))-np.linalg.norm(An2-K)*.80)-.022,.005))
        tl=[(0,.98,-.08),(.03,.86,-.28),(.14,.72,-.46),(.36,.70,-.52),(.56,.86,-.44),(.60,1.06,-.36)] if s==0 else [(0,.96,-.08),(.0,.90,-.30),(-.16,.84,-.48),(-.40,.92,-.50),(-.58,1.10,-.40),(-.56,1.28,-.32)]; tp=spline(tl,14); tr=np.linspace(.105,.012,14); d=smin(d,chain(p,tp,tr,.02),.05)
        for i in range(1,12,1): b=tp[i]+A([0,tr[i]*.8,0]); d=np.minimum(d,cap(p,b,b+A([0,.045*(1-i/16),-.012]),.017*(1-i/18),.002))
        for i in range(6): f=i/5; b=P*(1-f)+C*f+A([0,.05,-.115-.008*math.sin(f*3)]); d=np.minimum(d,cap(p,b,b+A([0,.022,-.055]),.022,.003))
        yb=P[1]-.0; t=np.clip((yb-y)/.36,0,1); w=noise3(np.stack([x*4,y*3,z*4],1)+s); xx=x-P[0]-(.13 if s==0 else -.12)*t**1.5; zz=z-P[2]+.02*t; r=np.sqrt((xx/(.150+.17*t))**2+(zz/(.132+.15*t))**2); th=np.arctan2(xx,zz); k=np.abs((r-1)*(.13+.15*t)-.030*t*(fold(th*11+2.4*w)-.5)*2)-.010; k=smax(smax(k,y-yb,.006),yb-.34-.07*np.sin(th*2+1.2)-y,.006); gap=np.maximum(np.abs(((th+(2.3 if s==0 else -2.2)+np.pi)%(2*np.pi))-np.pi)-.55*t-.05,-9); k=smax(k,-gap*.15,.01); d=np.minimum(d,k*.8); d=np.minimum(d,smax((np.sqrt(((x-P[0])/.158)**2+((z-P[2])/.140)**2)-1)*.14-.006,np.abs(y-yb+.005)-.026,.006))
        # head: long jaws thrown open, frill of spines, crest
        v=p-hp-A([0,.075,.02]); c_,s_=math.cos(yaw),math.sin(yaw); v=np.stack([c_*v[:,0]-s_*v[:,2],v[:,1],s_*v[:,0]+c_*v[:,2]],1); ca,sa=math.cos(a),math.sin(a); h=np.stack([v[:,0],ca*v[:,1]-sa*v[:,2],sa*v[:,1]+ca*v[:,2]],1); q=sym(h)
        k=smin(ell(h,(0,.035,-.01),(.074,.068,.095)),chain(h,[(0,.035,.06),(0,.018,.14),(0,.010,.215)],[.058,.044,.030],.02),.02); k=smin(k,chain(q,[(.024,.062,.105),(.055,.080,.040),(.052,.075,-.030)],[.014,.020,.016],.01),.012); k=smax(k,-ell(q,(.062,.045,.055),(.022,.016,.026)),.007); k=smin(k,sd_sphere(q,(.052,.044,.053),.0165),.003); k=smax(k,-sd_sphere(q,(.017,.028,.236),.007),.004)
        jaw=chain(h,[(0,-.030,-.005),(0,-.075,.090),(0,-.095,.185)],[.050,.036,.022],.02); jaw=smin(jaw,chain(q,[(.045,-.010,-.01),(.034,-.065,.09)],[.026,.020]),.015); k=np.minimum(smin(k,jaw,.012),9); k=smax(k,-chain(h,[(0,-.014,.27),(0,-.022,.12),(0,-.02,.045)],[.026,.022,.012],.02),.008); k=np.minimum(k,chain(h,[(0,-.050,.06),(0,-.052,.13),(0,-.030,.20)],[.014,.013,.004],.01))
        for i in range(4): z0=.10+.033*i; k=np.minimum(k,cap(q,(.030-.004*i,.0,z0),(.029-.004*i,-.020,z0),.0075,.002))
        for i in range(6): f=i/5; b=A([0,.095-.03*f,.03-.13*f]); k=np.minimum(k,cap(h,b,b+A([0,.048,-.035]),.017,.002))
        for i,an in enumerate((.35,.0,-.4)): k=np.minimum(k,cap(q,(.066,.01+.02*an,-.03),(.13,.03+.10*an,-.095),.018,.003))
        d=smin(d,k,.02); d=np.minimum(d,smax(np.abs(np.linalg.norm((p-(C+[0,.115,.01]))/[1,.55,1],axis=1)-.098)-.012,np.abs(y-(C[1]+.115+.15*(z-C[2]-.02)*-1))-.022,.006))
        return d-worn(p,.0035,10,s)
    m=carve(mat,sdf,(-.85,0,-.70),(.85,2.05,.62),.0125,2500,uv=False,weight=lambda V:1+3*np.exp(-(((V-hp-[0,.08,.08])/.17)**2).sum(1)))
    for S,E,W,f,n in arms: m+=hand(mat,W,f,n,1 if W[0]>0 else -1,[.1,.2,.25,.3],.3,1.25,190,claw=True)
    b=.22 if plinth_ else 0; lo,hi=m.bounds(); m=tidy(m.scale((1.9-b)/(hi[1])).move(0,b,0)).boxuv(); return m+plinth(mat,.74,b,seed=31+s,tris=260,round_=True) if plinth_ else m

# ===================================================================== THE BLACK SKELETON, THE TOMB
@kept
def black_skeleton(seed=0,pose='guard',mat='obsidian'):
    """inert black skeleton. pose 'guard': sword held upright before the right shoulder, feet apart; 'rest': both hands on a grounded sword. 1.75 m"""
    from props._skel import skeleton,STAND
    s=int(seed); J=dict(STAND,LA=(.17,.085,.06),RA=(-.17,.085,-.12),LT=(.25,0,1),RT=(-.7,0,.8),H=(.0,1.605,.04),Hf=(.16+.1*(s%3-1),-.10,1),P=(0,.925,-.02),C=(0,1.235,-.02),Cf=(.12,0,1),gape=.10)
    if pose=='guard': J.update(RW=(-.20,1.10,.25),REp=(-1,-.7,-.4),RHd=(.62,-.15,.75),RHn=(.55,.05,-.6),Rcurl=.95,LW=(.31,.96,.20),LEp=(1,-.3,-.8),LHd=(.15,-.65,.7),LHn=(-.6,-.5,-.2),Lcurl=[.35,.45,.5,.6])
    else: J.update(RW=(-.055,1.085,.27),REp=(-1,-.6,-.2),RHd=(.7,-.45,.25),RHn=(.1,-1,-.2),Rcurl=.7,LW=(.055,1.055,.27),LEp=(1,-.6,-.2),LHd=(-.7,-.45,.25),LHn=(-.1,-1,-.2),Lcurl=.7)
    m,o=skeleton(J,mat,1,s); W=o['RW']
    if pose=='guard': sw=sword('steel','iron_cast','leather_old',L=.92,w=.052,guard=.21,down=False).move(0,.085,0).rot(9,20,7).move(*(W+A([.052,.0,.062])))
    else: sw=sword('steel','iron_cast','leather_old',L=.90,w=.055,guard=.21).move(0,.925,.325)
    lo,_=m.bounds(); m=tidy((m+sw).move(0,-lo[1],0)); return m.boxuv()
def _glyphs(p,x0,x1,y,h,seed=0):
    """a line of made-up serpent letters as a groove field in the x,y plane: distance to the strokes"""
    r=np.random.default_rng(seed+90); n=int((x1-x0)/(h*.92)); d=np.full(len(p),9.); P2=p*[1,1,0]
    for i in range(n):
        c=x0+(i+.5)*(x1-x0)/n; k=r.integers(0,5); w=h*.30; H=h*.42; g=lambda u,v:A([c+u*w,y+v*H,0.])
        L=[[(-1,-1),(-1,1),(1,.3)],[(-1,1),(1,.3),(-1,-.3),(1,-1)],[(0,1),(0,-1),(1,-.4)],[(-1,-1),(0,1),(1,-1)],[(-1,.8),(1,.8),(.2,0),(1,-1)]][k]; L=[(u*r.choice([1,1,-1]),v) for u,v in L]
        for a,b in zip(L[:-1],L[1:]): d=np.minimum(d,cap(P2,g(*a),g(*b),0.))
    return d
@kept
def _lid(mat='statue_stone',seed=0):
    """lid slab 2.34 x 0.98, base y=0, long side along x, the serpent's head towards -x, looking up"""
    def sdf(p):
        x,y,z=p.T; d=np.minimum(sd_box(p,(0,.045,0),(1.17,.075,.49),.012),sd_box(p,(0,.12,0),(1.08,.05,.41),.02)); u=np.stack([z,-(x+.44),y-.16],1); u[:,0]*=-1; q=sym(u); X,Y,Z=q.T                 # face space: X across, Y towards the crown, Z up
        hood=np.maximum(np.sqrt((X/.335)**2+((Y+.02)/.52)**2)-1,-9)*.33; hd=smax(hood,np.abs(Z-.0)-.055-.03*(X/.33)**2,.02)-.010*(fold(Y*62)-.4)*(X>.17)*(X<.31); d=smin(d,hd,.02)
        f=smin(ell(u,(0,.13,.03),(.205,.215,.125)),ell(u,(0,-.06,.05),(.150,.175,.105)),.06); f=smin(f,chain(q,[(.030,.05,.155),(.085,.105,.150),(.150,.135,.095)],[.022,.034,.022],.02),.02); f=smax(f,-ell(q,(.092,.062,.140),(.048,.030,.040)),.012); f=smin(f,sd_sphere(q,(.088,.064,.098),.036),.004); f=smax(f,-ell(q,(.088,.064,.140),(.007,.028,.020)),.004)
        f=smax(f,-ell(q,(.034,-.075,.158),(.014,.020,.02)),.008); f=smax(f,-ell(u,(0,-.185,.115),(.098,.066,.085)),.014); f=np.minimum(f,smin(chain(q,[(0,-.262,.070),(.070,-.235,.060),(.125,-.14,.03)],[.026,.028,.026],.01),f,.01)); 
        for a,b,r_ in (((.058,-.122,.130),(.052,-.222,.150),.0165),((.024,-.128,.135),(.023,-.165,.142),.010),((.046,-.246,.085),(.044,-.200,.115),.011)): f=np.minimum(f,cap(q,a,b,r_,.002))
        tg=chain(q,[(0,-.17,.085),(0,-.28,.115),(.0,-.36,.075),(.030,-.43,.055)],[.020,.017,.013,.004],.01); f=np.minimum(f,tg); f=f-.007*np.clip(np.sin(X*62)*np.sin(Y*54),0,1)*(Y>.10); f=smin(f,U(.01,*[sd_sphere(u,(0,.19+.055*i,.145-.02*i),.020) for i in range(4)]),.01); d=smin(d,f,.015)
        t=np.linspace(0,1,15); body=[( -.02+1.0*k,.145,.215*math.sin(k*9.2)*(1-.25*k)) for k in t]; rb=np.interp(t,[0,.7,1],[.082,.060,.012]); b_=chain(p,body,rb,.02); d=smin(d,b_-.006*(fold(x*70+z*20)-.4),.012)                 # body winding to the foot
        d=smax(d,-np.maximum(np.abs(_glyphs(np.stack([x,z,y],1),-1.02,1.02,.452,.05,3))-.0065,.045-y+.02),.004) if 0 else d
        d=d-worn(p,.0015,8,seed+2); d=chip(d,p,(1.15,.10,.46),.10,1); d=chip(d,p,(-1.16,.05,-.30),.07,2); return np.maximum(d,-y)
    return carve(mat,sdf,(-1.2,0,-.52),(1.2,.36,.52),.0135,1700,uv=False,weight=lambda V:np.where((np.abs(V[:,0]+.42)<.36)&(np.abs(V[:,2])<.26)&(V[:,1]>.13),5.,1.)).boxuv()
from holelib.world import prop
@prop('sarcophagus_lid',col='box',mass=160,sound='stone')
def sarcophagus_lid(): return _lid()
@kept
def sarcophagus(open=False,mat='statue_stone',seed=0):
    """stone coffin 2.3 x 0.95 m, 0.82 m high, long side along x, front +z. Hollow. open=False puts the lid on (top 1.13 m); open=True leaves it off:
    use the prop sarcophagus_lid. Inside floor y=0.20, clear space 1.98 x 0.62"""
    def sdf(p):
        x,y,z=p.T; b=lambda y0,y1,wx,wz,r=.010:sd_box(p,(0,(y0+y1)/2,0),(wx/2,(y1-y0)/2,wz/2),r); d=np.minimum(np.minimum(b(-.1,.11,2.36,1.0),b(.08,.17,2.26,.92)),np.minimum(b(.1,.82,2.16,.82),b(.72,.82,2.28,.94))); q=np.stack([np.abs(x),y,np.abs(z)],1)
        d=np.minimum(d,smax(np.hypot(q[:,0]-1.07,q[:,2]-.40)-.062+.008*fold(np.arctan2(q[:,2]-.40,q[:,0]-1.07)*10),np.abs(y-.44)-.29,.01))                                                   # fluted corner columns
        d=smax(d,-np.minimum(np.minimum(sd_box(q,(0,.40,.42),(.30,.17,.022),.004),sd_box(q,(.66,.40,.42),(.27,.17,.022),.004)),sd_box(q,(1.09,.40,0),(.022,.17,.27),.004)),.006)
        d=np.minimum(d,smax(sd_box(q,(0,.655,.41),(1.0,.062,.016),.004),-sd_box(q,(0,.655,.432),(.985,.050,.013),.002),.002))
        s_=np.abs(y-.40-.075*np.sin(x*10.5))-.030; d=np.minimum(d,smin(np.maximum(smax(s_,np.abs(np.abs(z)-.405)-.020,.012),np.abs(x)-.94),9*np.ones(len(p)),.01))                             # a snake weaving through the panels
        d=smax(d,-sd_box(p,(0,.80,0),(.99,.60,.31),.02),.008); d=d-worn(p,.0018,7,seed+4); d=chip(d,p,(1.12,.80,.44),.11,3); d=chip(d,p,(-1.15,.08,.47),.10,5); d=chip(d,p,(-.55,.83,.45),.055,6); return np.maximum(d,-y)
    m=carve(mat,sdf,(-1.2,0,-.52),(1.2,.84,.52),.0135,1500,uv=False,weight=lambda V:np.where(np.abs(V[:,2])>.30,1.6,.5)).boxuv()
    for f in (1,-1): m+=join(*[quad('sign_jorg',(f*(-.98+i*.6533),.604,f*.4205),(f*(-.98+(i+1)*.6533),.604,f*.4205),(f*(-.98+(i+1)*.6533),.706,f*.4205),(f*(-.98+i*.6533),.706,f*.4205),uv='fit') for i in range(3)])
    return m if open else m+_lid(mat).move(0,.82,0)
@kept
def wight_remains():
    """long-dead warrior to lay inside the sarcophagus: on his back along x, head to -x, rusted mail, helm, hands folded on a sword. 1.75 x 0.6 m, base y=0"""
    from props._skel import skeleton,torso_cloth
    J=dict(P=(0,.10,.05),Pu=(0,0,-1),Pf=(0,1,0),C=(0,.125,-.27),Cu=(0,.03,-1),Cf=(0,1,0),H=(.02,.125,-.62),Hu=(.05,.30,-1),Hf=(.12,1,.30),LS=(-.02,0,0),RS=(.02,0,0),LW=(.055,.285,-.16),LEp=(1,-.1,.3),LHn=(0,-1,0),LHd=(-1,-.12,.25),RW=(-.05,.305,-.10),REp=(-1,-.1,.3),RHn=(0,-1,0),RHd=(1,-.10,.05),LA=(.10,.065,.875),LKp=(.1,1,0),LT=(.5,1,.3),RA=(-.10,.065,.87),RKp=(-.1,1,0),RT=(-.5,1,.3),gape=.26,Lcurl=.5,Rcurl=.5)
    m,o=skeleton(J,'bone_old',0,8); m+=torso_cloth('iron_rust',J,o,4,.34,-.34,.15,0,1.16,0.,16,10)
    for sd in (1,-1):                                                                                # mail sleeves
        S=o['C']+A([sd*.16,.0,-.13]); E=o['LE' if sd>0 else 'RE']; m+=tube('iron_rust',[S,S*.6+E*.4+[0,.004,0],S*.3+E*.7],[.066,.060,.063],7,cap=False)
    HB=o['HB']; hm=lathe('iron_rust',[(.098,.018),(.103,.03),(.100,.075),(.080,.125),(.045,.155),(0,.17)],12,cap=False)+lathe('brass',[(.100,.012),(.109,.018),(.109,.036),(.102,.042)],12,cap=False)+box('iron_rust',.018,.080,.007,.002).move(0,-.055,.113); m+=hm.scale(.92,1,1.12).move(0,.0,-.012).rot(-6).map(lambda v:v@HB.T+o['H'])
    m+=tube('leather_old',[o['P']+A([.19*math.sin(t),.022+.125*max(-.8,math.cos(t)),-.04]) for t in np.linspace(0,2*math.pi,13)],.018,4,cap=False,flat=.4)
    m+=sword('iron_rust','brass','leather_old',L=.80,w=.05,guard=.19,down=False).rot(90).move(0,.262,-.02); m+=tube('cloth_red_velvet',[(-.24,.012,.15),(-.10,.03,.45),(.05,.018,.70),(.16,.012,.86)],[.10,.13,.11,.06],7,flat=.12)
    m=m.map(lambda v:np.stack([v[:,0],np.maximum(v[:,1],.003),v[:,2]],1)).rot(0,90); lo,hi=m.bounds(); return tidy(m.move(-(lo[0]+hi[0])/2,0,0)).boxuv()
