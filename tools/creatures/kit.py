"""CREATURE KIT. Read docs/CREATURES.md first. A creature = skeleton + sculpted parts + paint + cuts + clips.
Space: metres, y up, faces +z, feet on y=0, the creature's own LEFT is +x."""
import sys,os; sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
from holelib import *
from holelib.mesh import split_normals,ROOT
from props._carve import *
from props._carve import _njit
import numpy as np, math, ctypes, json, zlib, base64, subprocess, time, cv2
A=np.array; I3=np.eye(3)
def rx(a): c,s=math.cos(a),math.sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
def R3(x=0,y=0,z=0): x,y,z=[math.radians(v) for v in (x,y,z)]; return ry(y)@rx(x)@rz(z)
def unit(v): v=A(v,float); return v/(np.linalg.norm(v)+1e-12)
# ===================================================================== sdf helpers on top of props._carve
def local(p,c,R,fn,k=.85):
    """evaluate the costly fn(p) only within R of point c (elsewhere: a safe distance). Use it for heads, hands, feet"""
    d=np.linalg.norm(p-A(c,float),axis=1); o=d-R*k; i=d<R
    if i.any(): o=np.where(i,1e9,o); o[i]=fn(p[i])
    return o
def to_local(p,o,R): return (p-A(o,float))@R      # world -> frame with origin o and column axes R
def _wor_py(p,out,ids):
    for n in range(len(p)):
        a,b,c=math.floor(p[n,0]),math.floor(p[n,1]),math.floor(p[n,2]); f1=9.;f2=9.;h1=0
        for i in range(-1,2):
            for j in range(-1,2):
                for k in range(-1,2):
                    h=(int(a+i)*73856093)^(int(b+j)*19349663)^(int(c+k)*83492791); h=(h^(h>>13))*1274126177&0x7fffffff
                    x=a+i+(h&1023)/1023.-p[n,0]; y=b+j+((h>>10)&1023)/1023.-p[n,1]; z=c+k+((h>>20)&1023)/1023.-p[n,2]; d=x*x+y*y+z*z
                    if d<f1: f2=f1;f1=d;h1=h
                    elif d<f2: f2=d
        out[n,0]=math.sqrt(f1);out[n,1]=math.sqrt(f2);ids[n]=(h1%1000)/1000.
    return out,ids
@lru_cache(1)
def _wor(): return _njit(_wor_py) or _wor_py
def worley(p):
    """cells: returns F1 distance, F2 distance, random id 0..1. p in cell units"""
    o,i=_wor()(np.ascontiguousarray(p,float),np.empty((len(p),2)),np.empty(len(p))); return o[:,0],o[:,1],i
def hand_sdf(p,W,f,n,side,s=1.,curl=.3,spread=.13,r=1.,claw=0.,web=False,fingers=4,long=1.,thumb=1.):
    """W wrist, f finger direction, n palm normal (out of the palm), side +1 left / -1 right. s=1 is a 0.18 m human hand. claw = claw length in m"""
    R=frame(f,n)
    def fn(q):
        q=to_local(q,W,R)/s; q=q*[-side,1,1]; X=q.copy()          # x + = thumb side
        d=smin(ell(q,(0,.045,0),(.040,.050,.017)),ell(q,(.020,.030,.010),(.020,.030,.017)),.02); d=smin(d,cap(q,(0,-.01,0),(0,.03,0),.027,.028),.02); tips=[]
        cu=np.broadcast_to(curl,(fingers,)).astype(float)
        for i in range(fingers):
            u=(fingers-1)/2-i; w=.0205*4/max(fingers,3.4); sp=u*spread; b=A([u*w,.082-.004*abs(u-.3),0]); L=long*[.092,.102,.095,.075,.06][min(i+(1 if fingers==3 else 0),4)]; P=[b]; a=0.
            for j,l in enumerate((.45,.31,.24)): a+=cu[i]*[.9,1.35,1.0][j]; P.append(P[-1]+l*L*A([math.sin(sp)*math.cos(a),math.cos(sp)*math.cos(a),math.sin(a)]))
            d=smin(d,chain(q,P,A([.0115,.0105,.0092,.0075])*r,.004),.007); tips.append((P[-1],unit(P[-1]-P[-2]),A([0,math.sin(a)*0,1.])))
        if thumb:
            T=[A([.026,.018,.008]),A([.050,.045,.020+.012*cu[0]]),A([.058,.072,.030+.03*cu[0]])]; d=smin(d,chain(q,T,A([.0145,.0125,.009])*r,.006),.012); tips.append((T[-1],unit(T[-1]-T[-2]),0))
        if web:
            for i in range(fingers-1): 
                u=(fingers-1)/2-i-.5; b=A([u*.0205,.085,0]); e=b+A([math.sin(u*spread)*.045*long,.055*long,.02*cu[i]]); d=smin(d,sd_tri(q,b+A([.012,0,0]),b-A([.012,0,0]),e)-.0028,.008)
        for t,v,_ in tips:
            if claw: d=np.minimum(d,chain(q,[t-v*.004,t+v*claw*.55/s+A([0,0,.10*claw/s]),t+v*claw*.95/s+A([0,0,.42*claw/s])],[.0068*r,.0048*r,.0012],.002))
        return d*s
    c=A(W,float)+unit(f)*.085*s; return local(p,c,(.17*long+claw*1.2)*max(1,s),fn)
def foot_sdf(p,An,t,kind='human',s=1.,claw=0.,ground=0.):
    """An ankle joint, t toe direction (x,z). kinds: human, claw (3-4 splayed toes), hoof, paw, boot"""
    t=unit([t[0],0,t[1]]); X=A([t[2],0,-t[0]]); An=A(An,float); h=An[1]-ground
    def fn(q):
        q=np.stack([(q-An)@X,q[:,1]-An[1],(q-An)@t],1)
        if kind=='hoof':
            d=cap(q,(0,0,0),(0,-h*.55,.012*s),.030*s,.027*s); y=np.clip((q[:,1]+h)/(.075*s),0,1); rr=np.sqrt((q[:,0]/1.)**2+((q[:,2]-.020*s-.018*s*(1-y))/1.18)**2); hf=smax(smax(rr-(.046-.012*y)*s,q[:,1]+h-.075*s,.006),-(q[:,1]+h),.004); hf=smax(hf,-smax(np.abs(q[:,0])-.0035*s,-(q[:,2]-.02*s),.003),.003); d=np.where(1,smin(d,hf,.008*s),d)
            d=smin(d,ell(q,(0,-h+.085*s,.0),(.040*s,.016*s,.042*s)),.012)
        elif kind=='claw':
            d=chain(q,[(0,0,0),(0,-h*.55,.03*s),(0,-h+.024*s,.075*s)],[.034*s,.034*s,.030*s],.02)
            for a,l in ((-.55,.115),(-.05,.145),(.42,.125),(2.7,.075)):
                b=A([0,-h+.024*s,.070*s if abs(a)<2 else -.0]); v=A([math.sin(a),0,math.cos(a)]); P=[b,b+v*l*.5*s+[0,.008*s,0],b+v*l*s-[0,.004*s,0]]; d=smin(d,chain(q,P,[.024*s,.0195*s,.0135*s],.01),.014)
                if claw: e=P[-1]; d=np.minimum(d,chain(q,[e-v*.004,e+v*claw*.5+[0,.006*s,0],e+v*claw+[0,-.016*s,0]],[.0105*s,.0072*s,.0015],.003))
        elif kind=='paw':
            d=smin(cap(q,(0,0,0),(0,-h+.03*s,.035*s),.026*s,.03*s),ell(q,(0,-h+.024*s,.05*s),(.042*s,.026*s,.055*s)),.02)
            for i in range(4):
                u=(i-1.5)*.019*s; d=smin(d,ell(q,(u,-h+.018*s,.093*s-.35*abs(u)),(.0115*s,.0165*s,.022*s)),.006)
                if claw: d=np.minimum(d,cap(q,(u,-h+.016*s,.108*s-.35*abs(u)),(u*1.1,-h+.006*s,.108*s+claw-.35*abs(u)),.0045*s,.0012))
        else:
            d=chain(q,[(0,-.0,-.0),(0,-h*.45,-.030*s),(0,-h+.032*s,-.038*s)],[.038*s,.036*s,.031*s],.02); d=smin(d,chain(q,[(0,-h*.35,.01*s),(.004*s,-h+.045*s,.075*s),(.004*s,-h+.024*s,.130*s)],[.036*s,.034*s,.024*s],.02),.02); d=smin(d,ell(q,(0,-h+.022*s,.125*s),(.043*s,.020*s,.034*s)),.02)
            if kind=='human':
                for i in range(5):
                    u=(-.030+.0155*i)*s; r=(.0125 if i==0 else .0092-.0006*i)*s; z=(.165 if i<2 else .162-.008*(i-1))*s; d=smin(d,cap(q,(u*.9,-h+r*1.15,.125*s),(u*1.1,-h+r*1.05,z),r*1.05,r),.005)
                    if claw: d=np.minimum(d,cap(q,(u*1.1,-h+r*1.4,z+r*.6),(u*1.15,-h+r*.6,z+claw),r*.6,.0012))
        return smax(d,-(q[:,1]+h),.003)
    return local(p,An+t*.05*s-A([0,h*.5,0]),(.26+claw)*max(s,.75)+h*.3,fn)
def body(c,w=1.,d=1.,belly=0.,ribs=0.,arm=1.,leg=1.,neck=1.,hump=0.,musc=.5,bust=0.,butt=1.,spine=0.,shoulders=1.,hands=None,feet=None):
    """a flesh body around the biped() bones, everything but the head; blend your head sdf with it using smin. w,d = torso width/depth, belly = metres it sticks out (0..0.15), ribs/spine 0..1 = how much they show, musc 0..1, bust metres.
    hands = {'l':sdf,'r':sdf} from c.hand(..); feet = dict(kind=.., s=.., claw=..) for foot_sdf (or None). All thicknesses follow the creature's height"""
    J=c.h; k=c.H/1.75; oc,Rc=c.frame('chest'); oh,Rh=c.frame('hips'); os_,Rs=c.frame('spine'); TL=np.linalg.norm(c.t('chest')-c.h('chest'))/.20; SW=np.linalg.norm(J('uparm_l')-J('uparm_r'))/.37
    def f(p):
        q=sym(p); x=q[:,0]; a=to_local(q,oc,Rc); b=to_local(q,oh,Rh); m=to_local(q,os_,Rs); e=ell
        t=e(a,A([0,.055*TL,-.004]),A([.158*w*SW,.165*TL,.108*d*k])); t=smin(t,e(a,A([.062*w*SW,.075*TL,.062*d*k]),A([.075*w*SW,.055*TL,.040*k*(.6+.8*musc)])),.025*k)
        t=smin(t,e(m,A([0,.07*TL,.006+.45*belly]),A([.128*w*SW**.5+.25*belly,.15*TL+.3*belly,.092*d*k+.60*belly])),.045*k); t=smin(t,e(b,A([0,.015,-.004]),A([.140*w*SW**.5,.105*k,.100*d*k])),.045*k)
        t=smin(t,e(b,A([.060*k,-.03*k,-.062*k]),A([.075,.080,.070])*k*butt),.03*k)
        if hump: t=smin(t,e(a,A([0,.17*TL,-.06*k]),A([.13*w*SW,.09*k+hump,.07*k+hump])),.05*k)
        if bust: t=smin(t,e(a,A([.070*w*SW,.045*TL,.080*d*k+.3*bust]),A([.062*k+.2*bust,.062*k+.25*bust,.030*k+bust])),.02*k)
        sh,el,wr=J('uparm_l'),J('forearm_l'),J('hand_l'); u=el-sh; v=wr-el; g=arm*k
        t=smin(t,chain(q,[oc+Rc@A([0,.155*TL,-.02*k]),sh+A([-.02*k,.012*k,0])],A([.052,.050])*k*shoulders,.02),.05*k); t=smin(t,cap(q,J('neck')-A([0,.03*k,0]),c.t('neck')+A([0,.012*k,.01*k]),.060*k*neck,.052*k*neck),.045*k)
        t=smin(t,e(q,sh+A([.006*k,.006*k,0]),A([.056,.056,.056])*g*(.85+.3*musc)*shoulders),.03*k); t=smin(t,chain(q,[sh,sh+u*.45+A([0,.006*k,.010*k*musc]),el],A([.044,.040+.014*musc,.032])*g,.02),.025*k); t=smin(t,chain(q,[el,el+v*.30,wr],A([.034,.034+.012*musc,.024])*g,.02),.015*k)
        hi,kn,an=J('thigh_l'),J('shin_l'),J('foot_l'); g=kn-hi; s=an-kn; L=leg*k; t=smin(t,chain(q,[hi+[.004*k,0,0],hi+g*.4+A([.004*k,0,.010*k]),kn],A([.082,.072+.012*musc,.050])*L,.02),.035*k); t=smin(t,chain(q,[kn,kn+s*.32-A([0,0,.018*k]),an],A([.047,.045+.012*musc,.032])*L,.02),.02*k); t=smin(t,sd_sphere(q,kn+A([0,0,.016*k]),.036*L),.02*k)
        if ribs: r=a[:,1]*100/k-a[:,0]*24/k; t=t+ribs*.0065*k*np.sin(r)*step(.025*k,.07*k,a[:,0])*step(.185*w*SW,.15*w*SW,a[:,0])*step(.16*TL,.10*TL,np.abs(a[:,1]-.02))
        if spine: t=t-spine*.010*k*np.exp(-(x/(.014*k))**2)*step(.0,.05*k,-a[:,2])*(.55+.45*np.sin(a[:,1]*110/k))
        return t
    def full(p):
        t=f(p)
        for sd in 'lr':
            if hands: t=smin(t,hands[sd](p),.012*k)
            if feet: t=smin(t,foot_sdf(p,J('foot_'+sd),(c.t('foot_'+sd)-J('foot_'+sd))[[0,2]],**feet),.018*k)
        return t
    return full
def human_head(c,s=1.,y=.10,z=.0,sq=(1,1,1),**k):
    """a human-type head on the head bone, s = scale, sq = stretch (x,y,z). Options are those of props.statues.head_sdf (w gaunt nose hook brow sad smile lids age jaw mouth ear fem noseoff seed).
    returns (sdf, at): at((x,y,z)) turns head-space metres (eye line y=0, face +z, natural size) into creature space. Calls c.face for you: jaw and eye bones exist afterwards. Put c.eye(side, r=.0178*s) in"""
    from props.statues import head_sdf; hd=c.h('head'); q=A(sq,float)*s; o=hd+A([0,y*s*sq[1],z]); at=lambda v:o+A(v,float)*q; k.setdefault('neck',False); k.setdefault('mouth',.6)
    f=lambda v:v+A([0,y*s*sq[1],z]); c.face(eye=tuple(f(A([.0305,-.001,.0625])*q)),jaw=(tuple(f(A([0,-.030,-.004])*q)),tuple(f(A([0,-.105,.060])*q))),mouth=tuple(f(A([0,-.0690,.0765])*q)),soft=.005*s); m=min(q)
    return (lambda p:local(p,o+A([0,-.005,0])*q,.17*max(q),lambda u:head_sdf((u-o)/q,**k)*m)),at
# ===================================================================== colour
@lru_cache(None)
def _photo(name):
    im=cv2.imread(name if os.path.isabs(name) else os.path.join(ROOT,'assets/tex',name+'.webp'),cv2.IMREAD_UNCHANGED)
    if im is None: raise KeyError('no texture '+name)
    return np.ascontiguousarray(im[...,2::-1].astype(np.float32)/255)
def samp(im,u,v,wrap=True):
    n=len(u); h,w=im.shape[:2]
    if not n: return np.zeros((0,3))
    W=4096; m=-(-n//W)*W; x=np.zeros(m,np.float32); y=np.zeros(m,np.float32); x[:n]=(u%1. if wrap else np.clip(u,0,1))*w-.5; y[:n]=(v%1. if wrap else np.clip(v,0,1))*h-.5
    return cv2.remap(im,x.reshape(-1,W),y.reshape(-1,W),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE).reshape(m,-1)[:n].astype(float)
def photo(p,n,name,size=.4,turn=None):
    """real material photo from assets/tex projected on the model (3 directions blended). size = metres one picture covers. returns rgb"""
    q=p if turn is None else p@R3(*turn); m=n if turn is None else n@R3(*turn); w=np.abs(m)**5+1e-6; w/=w.sum(1)[:,None]; q=q/size; im=_photo(name); return samp(im,q[:,2],-q[:,1])*w[:,:1]+samp(im,q[:,0],-q[:,2])*w[:,1:2]+samp(im,q[:,0],-q[:,1])*w[:,2:]
def tint(rgb,c,k=1.):
    """recolour a photo: keeps its light and dark, takes the hue of c"""
    l=rgb@A([.3,.59,.11]); return mix(rgb,np.clip((l/(l.mean()+1e-6))[:,None]*col(c) if np.ndim(col(c))==1 else (l/(l.mean()+1e-6))[:,None]*c,0,1),k)
def lum(rgb): return rgb@A([.3,.59,.11])
def hexc(h): h=h.lstrip('#'); return A([int(h[i:i+2],16)/255 for i in (0,2,4)])
def col(c): return hexc(c) if isinstance(c,str) else A(c,float)
def mix(a,b,t):
    a,b=[col(x) if (isinstance(x,(str,tuple,list)) or np.ndim(x)==1) else x for x in (a,b)]; t=np.asarray(t,float); t=t[:,None] if t.ndim else t; return a+(b-a)*np.clip(t,0,1)
def ramp(x,*cs):
    """x 0..1 through colours"""
    cs=[col(c) for c in cs]; X=np.linspace(0,1,len(cs)); return np.stack([np.interp(x,X,[c[k] for c in cs]) for k in range(3)],1)
def nz(p,f,seed=0,oct=3): return fbm(p*f+seed*7.31,oct)
def c_skin(p,n,base,dark,blotch=None,vein=None,seed=0,s=1.):
    """living or dead skin: mottling, pores, optional blotch colour and veins"""
    c=mix(base,dark,.5+.9*nz(p,9/s,seed)); 
    if blotch is not None: c=mix(c,blotch,step(.12,.5,nz(p,14/s,seed+3))*.75)
    if vein is not None: v=1-np.abs(nz(p*[1,.55,1],11/s,seed+9,3))*9; c=mix(c,vein,np.clip(v,0,1)*step(-.1,.35,nz(p,5/s,seed+5))*.6)
    h=lum(photo(p,n,'leather',.22*s)); return c*(.55+.9*np.clip(h/(h.mean()+1e-6)*.5,.2,.9))[:,None]
def c_wool(p,n,base,dark,s=1.,seed=0):
    f1,f2,i=worley(p*62/s+.35*np.stack([noise3(p*40/s+o) for o in (0,9,20)],1)); return mix(dark,base,np.clip(1.15-f1*1.05+.25*(i-.5),0,1))*(1+.12*nz(p,8/s,seed))[:,None]
def b_wool(p,s=1.): f1,_,_=worley(p*62/s+.35*np.stack([noise3(p*40/s+o) for o in (0,9,20)],1)); return .006*s*(1-f1)
def c_scales(p,n,base,edge,size=.012,seed=0,alt=None):
    f1,f2,i=worley(p/size); e=np.clip((f2-f1)*3.2,0,1); c=mix(edge,mix(base,alt if alt is not None else col(base)*.72,i*(.5 if alt is None else 1)),e); return c*(1+.15*nz(p,7,seed))[:,None]
def b_scales(p,size=.012): f1,f2,_=worley(p/size); return .22*size*np.clip((f2-f1)*2.5,0,1)
def c_hair(p,n,base,dark,dir=(0,1,0),f=420,seed=0):
    d=unit(dir); q=p-(p@d)[:,None]*d*.94; g=noise3(q*f+seed)*.6+noise3(q*f*.37+seed+4)*.6; return mix(dark,base,.5+.75*g)
def b_hair(p,dir=(0,1,0),f=420,h=.0016): d=unit(dir); q=p-(p@d)[:,None]*d*.94; return h*(noise3(q*f)+noise3(q*f*.4))
def c_cloth(p,n,base,dark,seed=0,weave=1.,dirt=None,worn=None):
    """woven cloth; dirt colour gathers low down and in folds"""
    w=np.sin(p[:,0]*2100+p[:,2]*900)*np.sin(p[:,1]*2100)*.05*weave; c=mix(base,dark,.35+.8*nz(p,6,seed))*(1+w+.08*nz(p,90,seed))[:,None]
    if dirt is not None: c=mix(c,dirt,step(.0,.55,nz(p,5,seed+2)+.25))
    if worn is not None: c=mix(c,worn,step(.25,.5,nz(p,17,seed+6))*.6)
    return c
def c_metal(p,n,base,rust=None,amt=.4,seed=0):
    h=lum(photo(p,n,'steel',.35)); c=mix(col(base)*.62,base,.5+.8*nz(p*[1,6,1],30,seed))*np.clip(h/(h.mean()+1e-6),.5,1.5)[:,None]
    if rust is not None: k=step(.45-amt,.75-amt,nz(p,16,seed+1)+.35*nz(p,70,seed)); c=mix(c,tint(photo(p,n,'iron_rust',.22),rust,.65),k)
    return c
def b_folds(p,h=.011,f=9.,stretch=(1,.4,1),seed=0):
    """soft creases for cloth (goes into bump=). f = folds per metre, stretch = which way they run (default hanging)"""
    q=p*A(stretch)*f; q=q+.45*np.stack([noise3(p*f*.6+seed+o) for o in(3,17,31)],1); r=np.clip(1-np.abs(fbm(q+seed*3.1,2))*2.6,0,1)**1.7; r2=np.clip(1-np.abs(fbm(q*2.3+seed+9,2))*2.8,0,1)**2; return h*(r+.35*r2)
def c_leather(p,n,base,dark,seed=0): h=lum(photo(p,n,'leather_old',.30)); return mix(dark,base,.55+.6*nz(p,9,seed))*np.clip(h/(h.mean()+1e-6),.35,1.7)[:,None]
def c_wood(p,n,base,dark,axis=(0,1,0),seed=0,rings=70):
    d=unit(axis); u=unit(np.cross(d,[.3,.2,1.])); v=np.cross(d,u); R=np.stack([d,u,v],1); h=lum(photo(p@R,n@R,'wood_rough',.35)); return mix(dark,base,.55+.5*nz(p,7,seed))*np.clip(h/(h.mean()+1e-6),.35,1.8)[:,None]
def c_bone(p,n,seed=0,base='#cbbd96',dark='#5b4630'): h=lum(photo(p,n,'bone_old',.25)); return mix(base,dark,step(-.15,.6,nz(p,13,seed)+.35*nz(p,60,seed))*.75)*np.clip(h/(h.mean()+1e-6),.4,1.5)[:,None]
def spikes(pts,nrm,length,r=.012,bend=(0,0,0),n=5,rings=4,jit=.15,seed=1):
    """a row/field of horn spikes as one Mesh: base points, outward directions, lengths (array or number), bend = tip offset direction (metres per metre)"""
    M=Mesh(); g=np.random.default_rng(seed); pts=np.atleast_2d(pts); nrm=np.broadcast_to(np.atleast_2d(nrm),pts.shape); L=np.broadcast_to(length,(len(pts),)); R_=np.broadcast_to(r,(len(pts),)); b=A(bend,float)
    for p,d,l,q in zip(pts,nrm,L,R_): d=unit(d+g.normal(0,jit,3)); M+=tube('x',[p-d*q*.8]+[p+d*l*t+b*l*t*t for t in np.linspace(.02,1,rings)],[q*1.15]+list(np.interp(np.linspace(0,1,rings),[0,.35,1],[q,q*.62,q*.06])),n)
    return M
# ===================================================================== C ambient occlusion on the finished mesh
_AO=r'''
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct{float lo[3],hi[3];int a,n;}Nd; static Nd*N;static int nn;static float*T;static int*O;
static void bd(int k,int a,int b){Nd*n=N+k;for(int j=0;j<3;j++){n->lo[j]=1e9;n->hi[j]=-1e9;}for(int i=a;i<b;i++)for(int v=0;v<3;v++)for(int j=0;j<3;j++){float q=T[9*O[i]+3*v+j];if(q<n->lo[j])n->lo[j]=q;if(q>n->hi[j])n->hi[j]=q;}
 if(b-a<=4){n->a=a;n->n=b-a;return;}int ax=0;float L=0;for(int j=0;j<3;j++)if(n->hi[j]-n->lo[j]>L){L=n->hi[j]-n->lo[j];ax=j;}float m=(n->hi[ax]+n->lo[ax])*.5f;int i=a,e=b;while(i<e){float*t=T+9*O[i];if((t[ax]+t[ax+3]+t[ax+6])/3<m)i++;else{e--;int s=O[i];O[i]=O[e];O[e]=s;}}if(i==a||i==b)i=(a+b)/2;
 int l=nn;nn+=2;n->a=l;n->n=0;bd(l,a,i);bd(l+1,i,b);}
void ao(const float*tri,int nt,const float*P,const float*Nr,int np,int rays,float R,float bias,float*out){T=(float*)tri;O=malloc(4*nt);for(int i=0;i<nt;i++)O[i]=i;N=malloc(sizeof(Nd)*(2*nt+8));nn=1;bd(0,0,nt);
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<np;i++){uint32_t s=i*2654435761u+7;float n[3]={Nr[3*i],Nr[3*i+1],Nr[3*i+2]},o[3];for(int j=0;j<3;j++)o[j]=P[3*i+j]+n[j]*bias;float acc=0;for(int r=0;r<rays;r++){float d[3],l;do{for(int j=0;j<3;j++){s^=s<<13;s^=s>>17;s^=s<<5;d[j]=(s>>8)*(2.f/16777216.f)-1;}l=d[0]*d[0]+d[1]*d[1]+d[2]*d[2];}while(l>1||l<1e-4);l=1/sqrtf(l);float dn=0;for(int j=0;j<3;j++){d[j]=d[j]*l+n[j]*1.001f;dn+=d[j]*d[j];}dn=1/sqrtf(dn);float iv[3];for(int j=0;j<3;j++){d[j]*=dn;iv[j]=1/(fabsf(d[j])<1e-9f?1e-9f:d[j]);}
  int st[64],sp=0;st[sp++]=0;float best=R;while(sp){Nd*q=N+st[--sp];float a=0,b=best;for(int j=0;j<3;j++){float u=(q->lo[j]-o[j])*iv[j],v=(q->hi[j]-o[j])*iv[j];if(u>v){float t=u;u=v;v=t;}if(u>a)a=u;if(v<b)b=v;}if(a>b)continue;if(!q->n){st[sp++]=q->a;st[sp++]=q->a+1;continue;}
   for(int k=0;k<q->n;k++){float*t=T+9*O[q->a+k];float e1[3],e2[3],h[3],w[3];for(int j=0;j<3;j++){e1[j]=t[3+j]-t[j];e2[j]=t[6+j]-t[j];w[j]=o[j]-t[j];}h[0]=d[1]*e2[2]-d[2]*e2[1];h[1]=d[2]*e2[0]-d[0]*e2[2];h[2]=d[0]*e2[1]-d[1]*e2[0];float D=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2];if(fabsf(D)<1e-14f)continue;D=1/D;float u=(w[0]*h[0]+w[1]*h[1]+w[2]*h[2])*D;if(u<0||u>1)continue;float g[3]={w[1]*e1[2]-w[2]*e1[1],w[2]*e1[0]-w[0]*e1[2],w[0]*e1[1]-w[1]*e1[0]};float v=(d[0]*g[0]+d[1]*g[1]+d[2]*g[2])*D;if(v<0||u+v>1)continue;float z=(e2[0]*g[0]+e2[1]*g[1]+e2[2]*g[2])*D;if(z>1e-5f&&z<best)best=z;}}
  acc+=best/R;}out[i]=acc/rays;}free(O);free(N);}
void rst(const float*uv,const int*F,int nf,int S,int*tri,float*bc){for(int f=0;f<nf;f++){float x[3],y[3];for(int k=0;k<3;k++){x[k]=uv[2*F[3*f+k]]*S;y[k]=uv[2*F[3*f+k]+1]*S;}float ar=(x[1]-x[0])*(y[2]-y[0])-(y[1]-y[0])*(x[2]-x[0]);if(fabsf(ar)<1e-9f)continue;
 int a=(int)floorf(fminf(x[0],fminf(x[1],x[2]))-1),b=(int)ceilf(fmaxf(x[0],fmaxf(x[1],x[2]))+1),c=(int)floorf(fminf(y[0],fminf(y[1],y[2]))-1),d=(int)ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))+1);if(a<0)a=0;if(c<0)c=0;if(b>S-1)b=S-1;if(d>S-1)d=S-1;
 for(int j=c;j<=d;j++)for(int i=a;i<=b;i++){float px=i+.5f,py=j+.5f,w0=((x[1]-px)*(y[2]-py)-(y[1]-py)*(x[2]-px))/ar,w1=((x[2]-px)*(y[0]-py)-(y[2]-py)*(x[0]-px))/ar,w2=1-w0-w1,m=fminf(w0,fminf(w1,w2));int q=j*S+i;if(m>-.0001f||(tri[q]<0&&m>-.35f&&fabsf(ar)>.5f)){if(m<0){if(w0<0)w0=0;if(w1<0)w1=0;if(w2<0)w2=0;float s=w0+w1+w2;w0/=s;w1/=s;w2/=s;}tri[q]=f;bc[3*q]=w0;bc[3*q+1]=w1;bc[3*q+2]=w2;}}}}
void ras(int W,int H,float*zb,float*rgb,const float*V,const float*Nn,const float*U,const int*F,int nf,const unsigned char*tex,int S,const float*Lk,const float*Lf,const float*vw,float emis){
 for(int f=0;f<nf;f++){const float*a=V+3*F[3*f],*b=V+3*F[3*f+1],*c=V+3*F[3*f+2];float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(ar>-1e-7f)continue;int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,w[3];w[0]=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar;w[1]=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar;w[2]=1-w[0]-w[1];if(w[0]<-1e-5f||w[1]<-1e-5f||w[2]<-1e-5f)continue;float z=w[0]*a[2]+w[1]*b[2]+w[2]*c[2];int i=y*W+x;if(z<=zb[i])continue;zb[i]=z;float u=0,v=0,n[3]={0,0,0};for(int k=0;k<3;k++){int q=F[3*f+k];u+=w[k]*U[2*q];v+=w[k]*U[2*q+1];for(int j=0;j<3;j++)n[j]+=w[k]*Nn[3*q+j];}
 float l=1/(sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9f);for(int j=0;j<3;j++)n[j]*=l;float fx=u*S-.5f,fy=v*S-.5f;int tx=floorf(fx),ty=floorf(fy);fx-=tx;fy-=ty;float t[4]={0,0,0,0};for(int j=0;j<2;j++)for(int q=0;q<2;q++){int X=tx+q,Y=ty+j;if(X<0)X=0;if(Y<0)Y=0;if(X>=S)X=S-1;if(Y>=S)Y=S-1;const unsigned char*c4=tex+4*(Y*S+X);float ww=(q?fx:1-fx)*(j?fy:1-fy);for(int m=0;m<4;m++)t[m]+=ww*c4[m];}float k=n[0]*Lk[0]+n[1]*Lk[1]+n[2]*Lk[2],g=n[0]*Lf[0]+n[1]*Lf[1]+n[2]*Lf[2],r=1-(n[0]*vw[0]+n[1]*vw[1]+n[2]*vw[2]);if(k<0)k=0;if(g<0)g=0;if(r<0)r=0;float am=.34f+.16f*n[1];r=r*r*r*.35f;float L[3]={am*.9f+k*1.15f+g*.2f+r*.5f,am*.95f+k*1.0f+g*.3f+r*.6f,am*1.1f+k*.8f+g*.5f+r*.9f};float e=t[3]/255.f;for(int j=0;j<3;j++){float al=powf(t[j]/255.f,2.2f);rgb[3*i+j]=al*(L[j]+e*3.f);}}}}
'''
@lru_cache(1)
def _lib():
    d=os.path.join(ROOT,'build'); os.makedirs(d,exist_ok=True); import hashlib; so=os.path.join(d,'crt_'+hashlib.md5(_AO.encode()).hexdigest()[:8]+'.so')
    if not os.path.exists(so): c=so+'.%d.c'%os.getpid(); open(c,'w').write(_AO); subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',c+'.so',c,'-lm']); os.replace(c+'.so',so)
    return ctypes.CDLL(so)
def _vn(X,F):
    n=np.zeros_like(X,float); T=X[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
@lru_cache(None)
def _pores(f):
    im=lum(_photo(f)).astype(np.float32); h=cv2.GaussianBlur(im,(0,0),.7)-cv2.GaussianBlur(im,(0,0),5.); return np.dstack([cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)])
def _f(a): return np.ascontiguousarray(a,np.float32)
def _p(a): return a.ctypes.data_as(ctypes.c_void_p)
# ===================================================================== the creature
GORE=('flesh','ghoul','bone','root','stuffing','ichor','ecto','shadow','slime','stone')      # rows of assets/creatures/gore.webp, see gore.py
def _slot():
    import fcntl
    while True:
        for i in (0,1):
            f=open(f'/tmp/crt_slot{i}','w')
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.7)
class Creature:
    def __init__(s,id,name,group,area='',hp=5,gore='flesh',tex=1024,note='',weapon='',fx=None,mass=60):
        s.id,s.name,s.group,s.area,s.hp,s.gore,s.tex,s.note,s.fx=id,name,group,area,hp,gore,tex,note,fx; s.weapon=weapon; s.mass=mass
        s.bones=[]; s.bi={}; s.parts=[]; s.cuts=[]; s.clips=[]; s.limbs={}; s.sounds={}; s.jawdef=None; s.H=1.7; s.blood=True
    # ------------------------------------------------------------- skeleton
    def bone(s,name,parent,head,tail,r=.05,spring=None,skin=True):
        """r = flesh radius around the bone (drives the automatic skin weights). spring=(stiffness 0..1, damping 0..1, gravity) makes it dangle in the game: ears, tails, hats, beards.
        skin=False: never picked automatically, only by parts that name it"""
        assert parent is None or parent in s.bi,(name,parent); s.bi[name]=len(s.bones); s.bones.append(dict(n=name,p=parent,h=A(head,float),t=A(tail,float),r=r,sp=spring,skin=skin)); return s
    def B(s,n): return s.bones[s.bi[n]]
    def h(s,n): return s.B(n)['h'].copy()
    def t(s,n): return s.B(n)['t'].copy()
    def at(s,n,f): b=s.B(n); return b['h']+(b['t']-b['h'])*f
    def frame(s,n,front=(0,0,1)):
        """(origin, R) of a bone: columns x = creature left, y = along the bone, z = front"""
        b=s.B(n); y=unit(b['t']-b['h']); f=A(front,float); f=unit(f-y*(f@y)); return b['h'],np.stack([np.cross(y,f),y,f],1)
    def loc(s,p,n,front=(0,0,1)): o,R=s.frame(n,front); return to_local(p,o,R)
    def pt(s,n,xyz,front=(0,0,1)): o,R=s.frame(n,front); return o+R@A(xyz,float)
    def hand(s,sd,palm=None,**k):
        """sdf of the hand on bone hand_l / hand_r, for body(hands=..). palm = direction the palm faces (default: inwards). Other options: see hand_sdf"""
        m=1 if sd=='l' else -1; k.setdefault('s',s.H/1.75*1.1); W,f=s.h('hand_'+sd),s.t('hand_'+sd)-s.h('hand_'+sd); n=(-m*.8,-.35,.45) if palm is None else palm; return lambda p:hand_sdf(p,W,f,n,m,**k)
    def grip(s,sd,palm=None,s_=None):
        """(centre, axis, forward) of what a closed hand (curl about .85-1) holds; the axis runs out of the thumb side"""
        if sd in getattr(s,'_grips',{}) and palm is None: return s._grips[sd]
        m=1 if sd=='l' else -1; z=s_ or s.H/1.75*1.1; f=unit(s.t('hand_'+sd)-s.h('hand_'+sd)); n=A((-m*.8,-.35,.45) if palm is None else palm,float); n=unit(n-f*(n@f)); return s.h('hand_'+sd)+f*.098*z+n*.030*z,unit(np.cross(f,n))*m*-1,f
    def limb(s,name,upper,lower,end=None): s.limbs[name]=(upper,lower,end); return s
    def sub(s,n):
        """a bone and everything below it"""
        o={n}
        for b in s.bones:
            if b['p'] in o: o.add(b['n'])
        return o
    def biped(s,H=1.75,head=.225,neck=.085,torso=.50,sh=.185,hip=.092,arm=(.29,.25,.17),leg=None,ankle=.085,hunch=0.,neckf=0.,armdown=48,armfwd=6,elbow=16,stance=4.,toeout=10,digi=0.,r=1.,ra=1.,rl=1.):
        """standard bones: hips spine chest neck head jaw(skin off) eye_l eye_r | uparm forearm hand | thigh shin foot, each _l/_r. Lengths in metres; hunch, neckf, armdown (below horizontal), elbow, stance, toeout in degrees.
        digi>0: animal legs, the ankle sits that high (m). Returns nothing; use c.h('hand_l'), c.t(..), c.frame(..)"""
        s.H=H; d=lambda a,L:A([0,math.cos(math.radians(a))*L,math.sin(math.radians(a))*L]); hy=H-head-neck*math.cos(math.radians(hunch*.8+neckf))-torso*(.2+.4*math.cos(math.radians(hunch*.45))+.4*math.cos(math.radians(hunch))); P=A([0,hy,0.]); a=P+d(0,torso*.2); b=a+d(hunch*.45,torso*.4); k=b+d(hunch,torso*.4); n=k+d(hunch*.8+neckf,neck); off=-(n[2]*.45)
        for v in (P,a,b,k,n): v[2]+=off
        s.bone('hips',None,P,a,.13*r); s.bone('spine','hips',a,b,.13*r); s.bone('chest','spine',b,k,.15*r); s.bone('neck','chest',k,n,.055*r); s.bone('head','neck',n,n+[0,head,0],.10*r)
        o,R=s.frame('chest'); y=np.linalg.norm(k-b)
        for sd,m in (('l',1),('r',-1)):
            S=o+R@A([m*sh,y*.80,.0]); v=A([m*math.cos(math.radians(armdown)),-math.sin(math.radians(armdown)),math.sin(math.radians(armfwd))]); E=S+unit(v)*arm[0]; e=elbow; u=unit(v+A([0,0,math.tan(math.radians(e))])); W=E+u*arm[1]; T=W+unit(u+A([0,-.12,0]))*arm[2]
            s.bone('uparm_'+sd,'chest',S,E,.052*r*ra); s.bone('forearm_'+sd,'uparm_'+sd,E,W,.043*r*ra); s.bone('hand_'+sd,'forearm_'+sd,W,T,.036*r*ra); s.limb('arm_'+sd,'uparm_'+sd,'forearm_'+sd,'hand_'+sd)
        L=P[1]-.02; ank=digi or ankle; tl,sl=(leg if leg else (None,None)); to=math.radians(toeout); 
        for sd,m in (('l',1),('r',-1)):
            Hh=P+[m*hip,-.02,0]; An=A([m*(hip+math.sin(math.radians(stance))*L),ank,P[2]-(.10 if digi else .02)]); D=np.linalg.norm(An-Hh); q=tl or D*(.515 if not digi else .56); w=sl or D*(.515 if not digi else .60); K,An=ik(Hh,An,q,w,(m*.12,0,1)); fd=A([m*math.sin(to),0,math.cos(to)]); T=An*[1,0,1]+fd*(.15 if not digi else .17)+[0,.02,0]
            s.bone('thigh_'+sd,'hips',Hh,K,.082*r*rl); s.bone('shin_'+sd,'thigh_'+sd,K,An,.055*r*rl); s.bone('foot_'+sd,'shin_'+sd,An,T,.045*r*rl); s.limb('leg_'+sd,'thigh_'+sd,'shin_'+sd,'foot_'+sd)
        s.phase={'leg_l':0.,'leg_r':.5}; return s
    def face(s,eye=(.031,.085,.075),jaw=((0,.035,-.005),(0,-.045,.085)),mouth=(0,.012,.085),head='head',soft=.006):
        """adds jaw + eye bones. Points are in the head frame (origin = top of the neck, y up, z front, before any scaling you do yourself). mouth = the mouth corner height/depth: skin below the line hinge->mouth follows the jaw"""
        g=lambda v:s.pt(head,v); s.bone('jaw',head,g(jaw[0]),g(jaw[1]),.05,skin=False); s.jawdef=(g(jaw[0]),g(mouth),soft,head)
        if eye is not None:
            for sd,m in (('l',1),('r',-1)): e=g((m*eye[0],eye[1],eye[2])); s.bone('eye_'+sd,head,e,e+[0,0,.03],.02,skin=False)
        return s
    # ------------------------------------------------------------- parts
    def part(s,name,sdf,lo,hi,res=.009,tris=1500,paint=None,bones=None,focus=(),dens=1.,bump=None,crease=80,flesh=True,p=6,rigid=None,jaw=True,shade=1.):
        """sculpt a part. sdf(p)->distance. focus=[(centre,radius,importance)] keeps more triangles there (face 6-10, hands 3). dens = texels per metre relative to the rest (face parts 2-3).
        paint(p,n,c)->rgb | (rgb,gloss 0..1) | (rgb,gloss,emission 0..1); c.ao c.cav(crevice<0<edge) c.up. bump(p)->metres of fine relief that only goes into the texture.
        bones: list the part may bend with (default all). rigid='bone': follows one bone. flesh=False: cloth/armour, gets no meat of its own. p: 6 = crisp joints, 2-3 = loose cloth"""
        s.parts.append(dict(name=name,sdf=sdf,lo=A(lo,float),hi=A(hi,float),res=res,tris=tris,paint=paint,bones=bones,focus=focus,dens=dens,bump=bump,crease=crease,flesh=flesh,p=p,rigid=rigid,jaw=jaw,shade=shade)); return s
    def mesh(s,name,m,paint=None,rigid=None,bones=None,dens=1.,bump=None,crease=50,flesh=False,p=6,jaw=False,shade=1.):
        """add a holelib Mesh (tube, lathe, box, blade...) already placed in creature space"""
        s.parts.append(dict(name=name,mesh=m,paint=paint,bones=bones,focus=(),dens=dens,bump=bump,crease=crease,flesh=flesh,p=p,rigid=rigid,jaw=jaw,shade=shade)); return s
    def eye(s,side,r=.0165,iris='#6b4a1c',white='#d9d0b8',pupil='round',psize=.38,isize=.62,glow=0.,look=(0,0,1),bone=None,pos=None,name=None,tris=90,veins=.4):
        """an eyeball that turns. pupil: round slit(vertical) goat(horizontal) none. glow 0..1"""
        b=bone or 'eye_'+side; c0=s.h(b) if pos is None else A(pos,float); L=unit(look); X=unit(np.cross([0,1,0],L)); Y=np.cross(L,X)
        def pt(p,n,c):
            v=(p-c0); v/=np.linalg.norm(v,axis=1)[:,None]+1e-9; a=np.arccos(np.clip(v@L,-1,1))/.95; x,y=v@X,v@Y; ang=np.arctan2(y,x); k=mix(white,'#8a1f14',np.clip(veins*(1.3-np.abs(np.sin(ang*7+3*nz(p,90)))*3),0,1)*step(isize,1.5,a)); 
            ir=mix(iris,col(iris)*.35,np.abs(np.sin(ang*13))*.5+step(.55,1.,a/isize)*.7); k=np.where((a<isize)[:,None],ir,k)
            pu={'round':a/psize,'slit':np.hypot(x/.22,y/.95)/psize*.62,'goat':np.hypot(x/.95,y/.28)/psize*.62,'none':a*0+9}[pupil]; k=np.where((pu<1)[:,None],.015,k); cl=np.hypot(x+.28,y-.34)<.13; k=np.where(cl[:,None],1.,k); return k,np.full(len(p),.95),np.where((a<isize)&(pu>=1),glow,0.)
        return s.mesh(name or 'eye_'+side,sphere('x',r,10 if tris>60 else 7,7 if tris>60 else 5).move(0,-r,0).rot(90).move(*c0),pt,rigid=b,dens=2.2,shade=.4)
    # ------------------------------------------------------------- cutting
    def cut(s,name,bone,t=.45,tilt=(0,0,0),kind=None,r=1.,bits=()):
        """where this limb comes off: at fraction t of a bone, everything below goes with it. tilt = offset added to the plane normal for a slanted cut"""
        b=s.B(bone); n=unit(unit(b['t']-b['h'])+A(tilt,float)); s.cuts.append(dict(name=name,bone=bone,p=b['h']+(b['t']-b['h'])*t,n=n,kind=kind or s.gore,r=r)); return s
    def std_cuts(s,waist=True,hands=False):
        if waist: s.cut('waist','spine',.35)
        s.cut('head','neck',.45)
        for d in 'lr':
            s.cut('arm_'+d,'uparm_'+d,.42); s.cut('forearm_'+d,'forearm_'+d,.45)
            if hands: s.cut('hand_'+d,'hand_'+d,.22)
            s.cut('leg_'+d,'thigh_'+d,.55); s.cut('shin_'+d,'shin_'+d,.45)
        return s
    # ------------------------------------------------------------- weights
    def weights(s,P,pt):
        n=len(P); W=np.zeros((n,len(s.bones)))
        if pt['rigid']: W[:,s.bi[pt['rigid']]]=1
        else:
            names=pt['bones'] or [b['n'] for b in s.bones if b['skin']]
            for nm in names:
                b=s.B(nm); W[:,s.bi[nm]]=1/((np.maximum(sd_capsule(P,b['h'],b['t'],0),.15*b['r'])/b['r'])**pt['p']+1e-9)
            W/=W.sum(1)[:,None]
            if s.jawdef and pt['jaw']:
                h,m,so,hb=s.jawdef; d=m-h; nn=unit(np.cross(d,[1,0,0])); nn=nn if nn[1]<0 else -nn; k=step(-so,so,(P-h)@nn)*step(-.25*abs(d[2]),.15*abs(d[2]),(P-h)[:,2]); hi=s.bi[hb]; g=W[:,hi]*k; W[:,s.bi['jaw']]+=g; W[:,hi]-=g
        ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1) if W.shape[1]>=4 else W; 
        if ix.shape[1]<4: z=4-ix.shape[1]; ix=np.pad(ix,((0,0),(0,z))); w=np.pad(np.take_along_axis(W,ix[:,:W.shape[1]],1),((0,0),(0,z)))
        w=np.where(w<.03,0,w); w/=w.sum(1)[:,None]; return ix,w,W
    # ------------------------------------------------------------- build
    def _shape(s,q):
        if 'V' in q: return q['V'],q['F']
        if 'mesh' in q:
            V=np.vstack([v for v,_,_ in q['mesh'].parts.values()]); o=0; F=[]
            for v,f,_ in q['mesh'].parts.values(): F.append(f+o); o+=len(v)
            F=np.vstack(F); k,first,inv=np.unique(np.round(V*2e4).astype(np.int64),axis=0,return_index=True,return_inverse=True); V=V[first]; F=inv.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; return V,F
        import hashlib; r=np.random.default_rng(5); X=q['lo']+(q['hi']-q['lo'])*r.random((3000,3)); key=hashlib.md5(np.round(q['sdf'](X),6).tobytes()+repr((q['res'],q['tris'],q['lo'].tolist(),q['hi'].tolist(),[(list(map(float,c)),float(R),float(w)) for c,R,w in q['focus']])).encode()).hexdigest()[:20]
        d=os.path.join(ROOT,'build','crt'); os.makedirs(d,exist_ok=True); f=os.path.join(d,key+'.npz')
        if os.path.exists(f): z=np.load(f); return z['V'],z['F']
        def wt(V):
            w=np.ones(len(V))
            for c,R,k in q['focus']: w=np.maximum(w,1+(k-1)*np.exp(-(np.linalg.norm(V-A(c,float),axis=1)/R)**4))
            return w
        m=carve('x',q['sdf'],q['lo'],q['hi'],q['res'],q['tris'],uv=False,weight=wt); V,F,_=list(m.parts.values())[0]; t=f+'.%d.npz'%os.getpid(); np.savez(t,V=V,F=F); os.replace(t,f); return V,F
    def build(s,quick=False):
        lk=_slot()                                          # two builds at a time on this machine, the others wait (8 GB, 2 cores)
        try: return s._build(quick)
        finally: lk.close()
    def _build(s,quick=False):
        import xatlas; t0=time.time(); S=s.tex; hum=next((q for q in s.parts if 'uv0' in q),None); share=getattr(s,'uvshare',.75) if hum else 0; at=xatlas.Atlas(); G=[]
        for i,q in enumerate(s.parts):
            V,F=s._shape(q)
            if 'uv0' in q: G.append([i,V,q['N'],F,q['uv0'],None,q['WW']]); continue
            if 'WW' in q: P0,N0=V,_vn(V,F); F0=F; W0=q['WW']
            else: P0,N0,_,F0=split_normals(V,F,np.zeros((len(V),2)),q['crease']); W0=None
            c0=P0[F0].mean(1); hot=np.zeros(len(F0),bool)
            for c,R,k in q['focus']:
                if k>=5: hot|=np.linalg.norm(c0-A(c,float),axis=1)<R*1.05
            for d,m in ((1.,~hot),(2.1,hot)):
                if not m.any(): continue
                u,inv=np.unique(F0[m],return_inverse=True); f=inv.reshape(-1,3); at.add_mesh((P0[u]*q['dens']*d).astype(np.float32),f.astype(np.uint32),N0[u].astype(np.float32)); G.append([i,P0[u],N0[u],f,None,at.mesh_count-1 if hasattr(at,'mesh_count') else None,None if W0 is None else W0[u]]); G[-1].append(q['dens']*d)
        k_=[g for g in G if g[4] is None]; page=[(0,0,1.)] if not hum else {.75:[(.75,0,.25),(.75,.25,.25),(.75,.5,.25),(.75,.75,.25),(0,.75,.25),(.25,.75,.25),(.5,.75,.25)],.5:[(.5,0,.5),(.5,.5,.5),(0,.5,.5)]}[share]
        if k_:
            area=sum(np.linalg.norm(np.cross(g[1][g[3][:,1]]-g[1][g[3][:,0]],g[1][g[3][:,2]]-g[1][g[3][:,0]]),axis=1).sum()/2*g[7]**2 for g in k_); co=xatlas.ChartOptions(); co.max_cost=3.; co.max_iterations=1; sz=int(S*page[0][2]); tpu=min(S*2.,sz*math.sqrt(len(page))*.84/math.sqrt(area))
            for _ in range(14):
                po=xatlas.PackOptions(); po.padding=2 if S<1500 else 3; po.resolution=sz; po.texels_per_unit=tpu; po.bilinear=True; po.rotate_charts=True; at.generate(co,po)
                if at.atlas_count<=len(page): break
                tpu*=.93
        P,N,U,F,PI,WG=[],[],[],[],[],[]; o=0; n_=0
        for g in G:
            i=g[0]
            if g[4] is not None: p,n,u,f=g[1],g[2],g[4]*share,g[3]; w=g[6]
            else:
                vm,fi,uv=at[n_]; pg=at.get_mesh_vertex_assignment(n_)[0] if len(page)>1 else np.zeros(len(vm),int); n_+=1; B=A(page); pg=np.clip(np.asarray(pg,int),0,len(page)-1); p,n,f=g[1][vm],g[2][vm],fi.astype(int); u=np.asarray(uv,float)*B[pg][:,2:]+B[pg][:,:2]; w=None if g[6] is None else g[6][vm]
            P.append(p);N.append(n);U.append(u);F.append(f+o);PI.append(np.full(len(f),i)); WG.append((o,len(p),i,w)); o+=len(p)
        P,N,U,F,PI=np.vstack(P),np.vstack(N),np.vstack(U),np.vstack(F),np.concatenate(PI)
        IX=np.zeros((len(P),4),int); WT=np.zeros((len(P),4)); WF=np.zeros((len(P),len(s.bones)))
        for o,n,i,w in WG:
            if w is None: WF[o:o+n]=s.weights(P[o:o+n],s.parts[i])[2]
            else: WF[o:o+n,:w.shape[1]]=w/(w.sum(1)[:,None]+1e-9)
        s.share=share; s._vc=np.zeros((len(P),3))
        for o,n,i,w in WG:
            if 'vcav' in s.parts[i]: s._vc[o:o+n]=s.parts[i]['vcav']
        s._paint(P,N,U,F,PI,S); s._slice(P,N,U,F,PI,IX,WT,WF); s.secs=time.time()-t0; return s
    def _paint(s,P,N,U,F,PI,S):
        tri=np.full(S*S,-1,np.int32); bc=np.zeros((S*S,3),np.float32); L=_lib(); L.rst(_p(_f(U)),_p(np.ascontiguousarray(F,np.int32)),len(F),S,_p(tri),_p(bc)); k=np.where(tri>=0)[0]; f=F[tri[k]]; b=bc[k].astype(float); p=np.einsum('ij,ijk->ik',b,P[f]); n=np.einsum('ij,ijk->ik',b,N[f]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        T=P[F].reshape(-1,9); st=2 if S>=1500 else 1; sel=((k%S)%st==0)&((k//S)%st==0); ps,ns=p[sel],n[sel]; ao=np.empty(len(ps),np.float32); L.ao(_p(_f(T)),len(T),_p(_f(ps)),_p(_f(ns)),len(ps),28,ctypes.c_float(.16*s.H),ctypes.c_float(.0035*max(s.H,.5)),_p(ao)); im=np.zeros(S*S,np.float32); im[k[sel]]=ao; ms=np.zeros(S*S,np.float32); ms[k[sel]]=1; bl=lambda q:cv2.GaussianBlur(q.reshape(S,S),(0,0),1.1*st); w=bl(ms); g=np.where(w>1e-4,bl(im)/(w+1e-9),1.); ao=g.ravel()[k].astype(float)
        e1,e2=P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]; d1,d2=U[F[:,1]]-U[F[:,0]],U[F[:,2]]-U[F[:,0]]; det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; det=np.where(np.abs(det)<1e-14,1e-14,det)[:,None]; Tu=(e1*d2[:,1:]-e2*d1[:,1:])/det; Tv=(e2*d1[:,:1]-e1*d2[:,:1])/det
        px=PI[tri[k]]; rgb=np.zeros((len(k),3)); gl=np.full(len(k),.15); em=np.zeros(len(k)); nt=np.zeros((len(k),2)); up=unit((.15,.8,.55)); C=type('C',(),{})()
        for i,q in enumerate(s.parts):
            j=np.where(px==i)[0]; 
            if not len(j): continue
            C.skin=None; a,m=p[j].copy(),n[j].copy(); nh=m.copy(); cav=np.zeros(len(j)); e=max(.0016*max(s.H,.4)/1.7,.0005); D=A([[1,-1,-1],[-1,-1,1],[-1,1,-1],[1,1,1]],float)
            if 'sdf' in q:
                fn=q['sdf']; d=fn(a); a-=m*np.clip(d,-q['res'],q['res'])[:,None]; bp=q['bump']; g=0
                for v in D: g=g+v*(fn(a+v*e)-(bp(a+v*e) if bp else 0))[:,None]
                l=np.linalg.norm(g,axis=1); nh=np.where((l>1e-9)[:,None],g/(l[:,None]+1e-12),m); bad=(nh*m).sum(1)<.15; nh[bad]=m[bad]; h=.007*max(s.H,.4)/1.7; cav=np.clip((fn(a+m*h)+fn(a-m*h))/h,-1,1)
            elif q['bump']:
                bp=q['bump']; g=0
                for v in D: g=g+v*bp(a+v*e)[:,None]
                g=g/(4*e); g-=m*(g*m).sum(1)[:,None]; nh=m-g; nh/=np.linalg.norm(nh,axis=1)[:,None]
                h=.0042*max(s.H,.4)/1.7; h0=bp(a); cav=np.clip((h0-np.mean([bp(a+v*h) for v in D],0))/(.0011*max(s.H,.4)/1.7),-1,1)
            if 'uv0' in q:
                uv=np.einsum('ij,ijk->ik',b[j],U[f[j]])/s.share; ph=_photo(q['photo']); C.skin=samp(ph,uv[:,0],uv[:,1],False); g=samp(_pores(q['photo']),uv[:,0],uv[:,1],False)*(2.6*q['photok'])
                tu,tv=Tu[tri[k[j]]],Tv[tri[k[j]]]; tu=tu-m*(tu*m).sum(1)[:,None]; tv=tv-m*(tv*m).sum(1)[:,None]; nh=nh-(tu/(np.linalg.norm(tu,axis=1)[:,None]+1e-12))*g[:,:1]-(tv/(np.linalg.norm(tv,axis=1)[:,None]+1e-12))*g[:,1:]; nh/=np.linalg.norm(nh,axis=1)[:,None]
            vc=np.einsum('ij,ijk->ik',b[j],s._vc[f[j]]) if 'vcav' in q else np.zeros((len(j),3)); C.form=vc; C.ao,C.cav,C.up=ao[j],np.clip(cav+.6*vc[:,0]+.35*vc[:,1],-1,1),nh[:,1]; r=q['paint'](a,nh,C) if q['paint'] else np.full((len(j),3),.5)
            if isinstance(r,tuple):
                gl[j]=r[1]; 
                if len(r)>2: em[j]=r[2]
                r=r[0]
            L1,L2=unit((.30,.78,.55)),unit((-.55,.25,.80)); hv=unit(L1+A([0,.1,1.])); sk_=q['shade']; q0=np.clip(m@L1*.5+.5,0,1)**1.4*.80+np.clip(m@L2,0,1)*.22; q1=np.clip(nh@L1*.5+.5,0,1)**1.4*.80+np.clip(nh@L2,0,1)*.22   # a painter's light: soft top key, weak front fill
            Li=.80+sk_*(.46*(q0-.52)+1.05*(q1-q0)); o_=ao[j]; oc=np.stack([.20+.80*o_**.85,.16+.84*o_**1.10,.15+.85*o_**1.18],1); cv_=np.clip(cav,-1,.6)*sk_; r=r*np.clip(Li,.18,1.9)[:,None]*oc*(1+.55*np.clip(cv_,-1,0))[:,None]; ed=np.clip(cv_,0,.6)*1.1; r=r+ed[:,None]*(r*.38+.012); g_=gl[j]; sp_=np.clip((nh@hv-.80)/.20,0,1)**3*np.clip(g_-.22,0,1)*o_; r=r+(sp_*.62)[:,None]*A([.92,.97,1.])
            r=np.clip(r,0,1.3); lm_=r@A([.3,.59,.11]); r=r*(np.clip(lm_*1.02*(1+.30*(lm_-.35)),0,1)/(lm_+1e-6))[:,None]; rgb[j]=np.clip(r,0,1)
            tu,tv=Tu[tri[k[j]]],Tv[tri[k[j]]]; tu=tu-m*(tu*m).sum(1)[:,None]; tv=tv-m*(tv*m).sum(1)[:,None]; tu/=np.linalg.norm(tu,axis=1)[:,None]+1e-12; tv/=np.linalg.norm(tv,axis=1)[:,None]+1e-12; nt[j]=np.stack([(nh*tu).sum(1),(nh*tv).sum(1)],1)
        def img(v,c,bg): 
            o=np.tile(np.float32(bg),(S*S,1)); o[k]=v; o=o.reshape(S,S,c); return o
        from scipy.ndimage import distance_transform_edt as edt
        ix=edt(tri.reshape(S,S)<0,return_distances=False,return_indices=True); fill=lambda o:o[ix[0],ix[1]]
        s.C=(np.clip(fill(img(np.hstack([rgb,em[:,None]]),4,[0]*4)),0,1)*255+.5).astype(np.uint8); s.M=(np.clip(fill(img(np.hstack([nt*.5+.5,gl[:,None]]),3,[.5,.5,.1])),0,1)*255+.5).astype(np.uint8); s.emis=float(em.max())
    def _slice(s,P,N,U,F,PI,IX,WT,WF):
        flesh=A([q['flesh'] for q in s.parts]); seg=np.zeros(len(F),int); names=['body']; at=np.hstack([P,N,U,WF]); depth={b['n']:0 for b in s.bones}
        for b in s.bones: depth[b['n']]=0 if b['p'] is None else depth[b['p']]+1
        s.cuts.sort(key=lambda c:depth[c['bone']]); caps=[]
        for c in s.cuts:
            sub=s.sub(c['bone']); si=[s.bi[x] for x in sub]; c['parent']=0
            for j,c2 in enumerate(s.cuts):
                if c2 is c: break
                if c['bone'] in s.sub(c2['bone']): c['parent']=j+1
            W=at[:,8:]; ws=W[:,si].sum(1); d=(at[:,:3]-c['p'])@c['n']; dn=[s.bi[x] for x in sub-{c['bone']}]; far=(W[:,dn].sum(1)[F].mean(1)>.5) if dn else np.zeros(len(F),bool); ok=(seg==c['parent'])&(ws[F].mean(1)>.30); sd=d[F]>0
            if not (ok&~far&sd.any(1)&~sd.all(1)).any(): far=((W[:,dn].sum(1)[F].mean(1)>.97)&(d[F].min(1)>-.02*s.H)) if dn else far; ok=(seg==c['parent'])&(ws[F].mean(1)>.12)
            full=ok&(sd.all(1)|far); mixd=ok&~far&sd.any(1)&~sd.all(1); names.append(c['name']); si_=len(names)-1; seg[full]=si_; nf,ns,np_=[],[],[]; add=[]; o=len(at); segm=[]; memo={}
            for fi in np.where(mixd)[0]:
                f=F[fi]; g=d[f]>0; 
                k=[j for j in range(3) if g[j]!=g[(j+1)%3] and g[j]!=g[(j+2)%3]][0]; a,b,e=f[k],f[(k+1)%3],f[(k+2)%3]; q=[]
                for x,y in ((a,b),(a,e)):
                    t=(x,y) if x<y else (y,x)
                    if t not in memo: w=d[t[0]]/(d[t[0]]-d[t[1]]); memo[t]=o+len(add); add.append(at[t[0]]*(1-w)+at[t[1]]*w)
                    q.append(memo[t])
                one=si_ if g[k] else c['parent']; two=c['parent'] if g[k] else si_; nf+=[[a,q[0],q[1]],[q[0],b,e],[q[0],e,q[1]]]; ns+=[one,two,two]; np_+=[PI[fi]]*3
                segm.append((q[0]-o,q[1]-o,PI[fi]))
            if add: ad=A(add); at=np.vstack([at,ad])
            keep=~mixd; F=np.vstack([F[keep],A(nf,int).reshape(-1,3)]); seg=np.concatenate([seg[keep],A(ns,int)]); PI=np.concatenate([PI[keep],A(np_,int)])
            caps.append((c,len(names)-1,ad[:,:3] if segm else None,[(a,b) for a,b,i in segm if flesh[i]] or [(a,b) for a,b,i in segm]))
            if not segm: print(f'  !! {s.id}: cut {c["name"]} cuts nothing')
        P,N,U,WF=at[:,:3],at[:,3:6],at[:,6:8],at[:,8:]; N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9); ix=np.argsort(-WF,1)[:,:4]; w=np.take_along_axis(WF,ix,1); 
        if ix.shape[1]<4: z=4-ix.shape[1]; ix=np.pad(ix,((0,0),(0,z))); w=np.pad(w,((0,0),(0,z)))
        w=np.where(w<.03,0,w); w/=w.sum(1)[:,None]
        o=np.argsort(seg,kind='stable'); F=F[o]; seg=seg[o]; s.segs=[]; s.gsegs={}
        for i,nm in enumerate(names): k=np.where(seg==i)[0]; s.segs.append([nm,int(k[0]) if len(k) else 0,len(k)])
        GP,GN,GU,GF,GB=[],[],[],[],[]; go=0; s.capinfo=[]
        for c,si_,X,sg in caps:
            if X is None: s.capinfo.append(dict(name=c['name'],seg=si_,parent=c['parent'],bone=c['bone'],p=c['p'],n=c['n'],r=.01,kind=c['kind'],stump=[0,0],limb=[0,0])); continue
            a,b=cap_mesh(X,sg,c,seed=si_); rec=dict(name=c['name'],seg=si_,parent=c['parent'],bone=c['bone'],p=c['p'],n=c['n'],r=a['r'],kind=c['kind'])
            for key,m in (('stump',a),('limb',b)): rec[key]=[sum(len(x) for x in GF),len(m['F'])]; GP.append(m['P']);GN.append(m['N']);GU.append(m['U']);GF.append(m['F']+go);GB.append(np.full(len(m['P']),s.bi[c['bone']])); go+=len(m['P'])
            s.capinfo.append(rec)
        s.P,s.N,s.U,s.F,s.seg,s.IX,s.W=P,N,U,F,seg,ix,w; Z=lambda l,c:np.vstack(l) if l else np.zeros((0,c)); s.GP,s.GN,s.GU,s.GF=Z(GP,3),Z(GN,3),Z(GU,2),Z(GF,3).astype(int); s.GB=np.concatenate(GB) if GB else np.zeros(0,int); s.partrng=PI[o]
def cap_mesh(X,segs,c,M=16,seed=0):
    """raw meat for a cut: ring of skin, muscle bulge, broken bone, a few hanging strands. UV: one row of the gore sheet (0..1 wide = 4 tiles: cut face, bone, strand, inside)"""
    n=c['n']; t=unit(np.cross(n,[0,0,1]) if abs(n[2])<.9 else np.cross(n,[0,1,0])); b=np.cross(n,t); Q=np.stack([(X-c['p'])@t,(X-c['p'])@b],1); S=[(Q[i],Q[j]) for i,j in segs]; used=np.vstack([np.vstack(x) for x in S]); ctr=(used.min(0)+used.max(0))/2; r=np.random.default_rng(seed*7+3); th=np.arange(M)*2*np.pi/M; R=np.zeros(M)
    for k in range(M):
        d=A([math.cos(th[k]),math.sin(th[k])])
        for p,q in S:
            e=q-p; w=p-ctr; D=d[0]*e[1]-d[1]*e[0]
            if abs(D)<1e-12: continue
            z=(w[0]*e[1]-w[1]*e[0])/D; u=(w[0]*d[1]-w[1]*d[0])/D
            if z>0 and -.02<=u<=1.02: R[k]=max(R[k],z)
    g=R>0; R=np.interp(np.arange(M),np.where(g)[0],R[g],period=M) if g.any() else np.full(M,.03); rm=float(R.mean()); row=GORE.index(c['kind']); UV=lambda tile,u,v:A([(tile+.02+.96*u)/4,(row+.03+.94*v)/len(GORE)]); O=c['p']+t*ctr[0]+b*ctr[1]
    def side(sg):
        P,U,F=[],[],[]; rings=[(1.01,0.),(.90,-.10),(.66,.07),(.34,.03)] if sg>0 else [(1.01,0.),(.88,-.14),(.62,.02),(.32,-.06)]
        for q,(k,h) in enumerate(rings):
            for j in range(M): jit=1 if q==0 else 1+.10*r.normal(); hh=h*rm*(1+.0*jit)+(0 if q==0 else .05*rm*r.normal()); a=th[j]; P.append(O+(t*math.cos(a)+b*math.sin(a))*R[j]*k*jit+n*hh*sg); U.append(UV(0,.5+.5*k*math.cos(a),.5+.5*k*math.sin(a)))
        P.append(O+n*sg*rm*.02); U.append(UV(0,.5,.5)); ce=len(P)-1
        for q in range(3):
            for j in range(M): a0,a1,b0,b1=q*M+j,q*M+(j+1)%M,(q+1)*M+j,(q+1)*M+(j+1)%M; F+=[[a0,a1,b1],[a0,b1,b0]]
        F+=[[3*M+j,3*M+(j+1)%M,ce] for j in range(M)]
        if c['kind'] in('flesh','ghoul','bone','slime','ecto','shadow'):      # the bone, snapped
            L=(.55 if sg>0 else .22)*rm; k=.21*rm*c['r']; o=len(P); m=6
            for q,(z,w) in enumerate(((-.1,1.15),(L*.8/rm,1.),(L/rm,.92),(L/rm*.72,.5))):
                for j in range(m): a=j*2*np.pi/m; sp=(.32*r.random()*(q in(1,2)) if q<3 else 0); P.append(O+(t*math.cos(a)+b*math.sin(a))*k*w+n*sg*rm*(z+(sp if q>=2 else sp*.5))); U.append(UV(1,j/(m-1)*.9,[.02,.55,.9,.98][q]))
            for q in range(3):
                for j in range(m): a0,a1,b0,b1=o+q*m+j,o+q*m+(j+1)%m,o+(q+1)*m+j,o+(q+1)*m+(j+1)%m; F+=[[a0,a1,b1],[a0,b1,b0]]
            F+=[[o+3*m+j,o+3*m+(j+1)%m,o+3*m+(j+2)%m] for j in range(0,m-2)]
        if c['kind'] not in('bone','stone','shadow'):
            for z in range(4 if sg>0 else 2):                       # strands of sinew, straw or root
                a=r.random()*6.28; q0=O+(t*math.cos(a)+b*math.sin(a))*rm*.7; dr=unit((t*math.cos(a)+b*math.sin(a))*.6+n*sg+r.normal(size=3)*.3); L=rm*(.5+.7*r.random()); w=rm*.07; sv=unit(np.cross(dr,n)+1e-6); o=len(P)
                for q,(f_,k) in enumerate(((0,1.3),(.5,1.),(1,.3))):
                    e=q0+dr*L*f_+A([0,-1,0])*L*.45*f_*f_
                    for v in (-1,1): P.append(e+sv*w*k*v); U.append(UV(2,.5+.4*v,f_))
                    P.append(e+np.cross(sv,dr)*w*k); U.append(UV(2,.5,f_))
                for q in range(2):
                    for j in range(3): a0,a1,b0,b1=o+q*3+j,o+q*3+(j+1)%3,o+q*3+3+j,o+q*3+3+(j+1)%3; F+=[[a0,a1,b1],[a0,b1,b0]]
        P,U,F=A(P),A(U),A(F,int)
        if sg<0: F=F[:,::-1]
        T=P[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); Nn=np.zeros_like(P)
        for k in range(3): np.add.at(Nn,F[:,k],fn)
        Nn/=np.linalg.norm(Nn,axis=1)[:,None]+1e-12; return dict(P=P,N=Nn,U=U,F=F,r=rm)
    return side(1),side(-1)
