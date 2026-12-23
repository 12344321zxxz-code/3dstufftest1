"""Statues, carved faces, idols. Everything is sculpted in code from signed distance fields.
Free-standing figures: base on y=0, centred, facing +z.  WALL RELIEFS (root_face, gawping_face, face_*, lizard_god_altar): base on y=0,
centred on x, flat back on the plane z=0, growing towards +z -> put them on the wall surface and yaw them to the wall normal."""
from holelib import *
from props._carve import *
from props._carve import _big_parts

# ===================================================================== the humanoid rig (natural size, metres: eyes 1.66, crown of head 1.78)
def head_sdf(p,w=1.,gaunt=.2,nose=1.,hook=0.,brow=1.,sad=0.,smile=0.,lids=.35,age=.3,jaw=1.,mouth=0.,ear=1.,fem=False,neck=True,noseoff=False,seed=0):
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
def hand(mat,W,f,n,side,curl=.3,spread=.12,s=1.12,tris=260,thumb=.5,point=False,web=False,claw=False):
    """side: +1 = the figure's left (+x) hand, -1 = right. f = finger direction, n = where the palm looks. curl 0..1 (or 4 values)"""
    c=np.broadcast_to(curl,(4,)).astype(float); segs=[]
    for i in range(4):
        b=A([.0305-.0205*i,.088-[.002,0,.004,.013][i],0]); L=[.074,.083,.077,.06][i]; r=[.0098,.01,.0096,.0084][i]; a=0; sp=(1.5-i)*spread; pts=[b]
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
        r=np.sqrt((x*.9)**2+(y-1.66)**2); d=d-g('uf',.010)*(fold(r*62+1.2*wob2)-.55)*up*step(1.47,1.40,y)*step(-.02,.05,z)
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
def figure(mat,F,H=2.6,base=.4,plw=.68,res=.0165,tris=1150,extra=None,top=1.80):
    """F = spec dict. Returns the finished statue, H metres to the top of the headgear, standing on its plinth"""
    g=F.get; s0=g('seed',0); k=(H-base)/top; m=Mesh(); L=lambda m_:m_.scale(k).move(0,base,0)
    bw=.46*g('bulk',1.)*max(1.,g('cloak',0) or 0)
    lo=[-bw,g('hem',0) if g('kind')=='tunic' and not g('cloak') else 0,-.40]; hi=[bw,g('ytop',1.58),.44]
    for sg,k_ in ((1,'L'),(-1,'R')):
        if g(k_): pts=np.stack(arm_pts(sg,g(k_),F)); lo=np.minimum(lo,pts.min(0)-.09); hi=np.maximum(hi,pts.max(0)+.09)
    lo[1]=max(lo[1],0) if g('kind')!='x' else lo[1]
    m+=carve(mat,lambda p:body_sdf(p,F),lo,hi,res,tris,uv=False,weight=lambda V:np.where(V[:,2]>-.03,1.,.3)*np.where(V[:,1]>1.0,1.5,1.))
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
@lru_cache(None)
def king_statue(seed=0,mat='statue_stone',plinth=True):
    """ancient king, 2.6 m with its plinth. seed 0..5: 0 grounded sword, 1 orb+sceptre, 2 arms folded, 3 broken, headless, 4 old with staff, 5 warrior with shield"""
    s=int(seed)%6; F=_king_spec(s); e=Mesh(); top=1.87
    if s==0: e=sword(mat,mat,mat,L=.98,w=.085,guard=.27).move(0,1.0,.33)
    if s==1:
        e=sphere(mat,.055,12,8).move(.165,1.165,.375)+box(mat,.016,.05,.016,.003).move(.165,1.27,.375)+box(mat,.045,.014,.016,.003).move(.165,1.288,.375)
        e+=lathe(mat,[(.0,-.42),(.02,-.41),(.013,-.38),(.013,.12),(.026,.14),(.014,.16),(.03,.2),(.036,.235),(.02,.27),(0,.30)],8).rot(6,0,3).move(-.212,1.15,.30)
    if s==4: e=lathe(mat,[(.018,0),(.019,1.72),(.03,1.735),(.02,1.76),(.045,1.80),(.03,1.86),(0,1.9)],8).rot(-1,0,1.5).move(-.235,0,.31)
    if s==5: e=_shield(mat).move(.36,.0,.235)
    m=figure(mat,F,2.6 if s!=3 else 2.28,.40 if plinth else 0,.70,tris=1250,extra=e,top=top if s!=4 else 1.93)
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
@lru_cache(None)
def queen_statue(seed=0,mat='statue_stone',plinth=True):
    """slender queen, 2.6 m with plinth. seed 0..10 all differ (prayer, chalice, lifted gown, lilies, lamp, crossed wrists x veils, crowns, hair, cloaks)"""
    F,po=_queen_spec(seed); e=None
    if po==1: e=lathe(mat,[(0,0),(.045,.0),(.046,.012),(.014,.03),(.013,.075),(.024,.085),(.05,.115),(.058,.165),(.05,.168),(.042,.12),(0,.105)],12).move(0,1.10,.335)
    if po==3: e=_lily(mat).rot(0,0,-32).move(-.02,1.17,.275)
    if po==4: e=lathe(mat,[(0,0),(.03,.0),(.034,.012),(.013,.03),(.03,.045),(.034,.06),(.03,.115),(.04,.125),(.014,.15),(0,.155)],10).move(-.262,1.42,.345)+tube(mat,[(-.262+.03*math.sin(t),1.575+.03*math.cos(t),.345) for t in np.linspace(0,2*math.pi,9)],.005,5)
    return figure(mat,F,2.6,.42 if plinth else 0,.60,tris=1050,extra=e,top=1.86 if F['head'].get('crown') else 1.79)
