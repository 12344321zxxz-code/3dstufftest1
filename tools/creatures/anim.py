"""Poses and clips. Bones have NO rest rotation: rot(x,y,z) turns around the creature's own axes as they are in the rest pose (carried along by the parent).
x+ = nod forward/down for a spine, swing BACK for a hanging arm or leg (so -x swings a limb forward/up); y+ = turn to its left; z+ = tilt to its right (top goes to -x)."""
from creatures.kit import *
from creatures.human import *
from creatures import human as _H
class Pose:
    def __init__(s,c): s.c=c; s.R={}; s.T={}; s.base={b['n']:(b['h']-(c.B(b['p'])['h'] if b['p'] else 0)) for b in c.bones}
    def rot(s,b,x=0,y=0,z=0):
        """adds to what is already there"""
        if b in s.base: s.R[b]=s.R.get(b,I3)@R3(x,y,z)
        return s
    def move(s,b,x=0,y=0,z=0):
        if b in s.base: s.T[b]=s.T.get(b,np.zeros(3))+A([x,y,z],float)
        return s
    def world(s,b):
        """(R, position of the bone's head) in creature space"""
        q=s.c.B(b); 
        if q['p'] is None: Rp,Pp=I3,np.zeros(3)
        else: Rp,Pp=s.world(q['p'])
        return Rp@s.R.get(b,I3),Pp+Rp@(s.base[b]+s.T.get(b,0))
    def point(s,b,rest):
        """where a rest-pose point stuck to bone b is now"""
        R,P=s.world(b); return P+R@(A(rest,float)-s.c.h(b))
    def ik(s,limb,target,pole=None,end=None,keep=True):
        """two-bone reach: the limb's end joint goes to target (absolute, creature space). pole = direction the knee/elbow points (default: as in rest). keep: hand/foot keeps its world direction, turned by end=(x,y,z)"""
        up,lo,en=s.c.limbs[limb]; c=s.c; Rp,_=s.world(c.B(up)['p']); S=s.world(up)[1]; a=c.h(lo)-c.h(up); e0=c.h(en) if en else c.t(lo); b=e0-c.h(lo); l1,l2=np.linalg.norm(a),np.linalg.norm(b); 
        pr=c.h(lo)-(c.h(up)+(e0-c.h(up))*.5); pr=pr if np.linalg.norm(pr)>.004 else A([0,0,1.]); pol=Rp@pr if pole is None else A(pole,float); E,W=ik(S,A(target,float),l1,l2,pol); 
        def fr(u,n): u=unit(u); n=unit(n-u*(n@u)); return np.stack([np.cross(u,n),u,n],1)
        n0=pr; n1=E-(S+(W-S)*.5); n1=n1 if np.linalg.norm(n1)>1e-4 else pol
        Ru=fr(E-S,n1)@fr(a,n0).T; Rl=fr(W-E,n1)@fr(b,n0).T; s.R[up]=Rp.T@Ru; s.R[lo]=Ru.T@Rl
        if en and keep: s.R[en]=Rl.T@(R3(*end) if end else I3)
        return s
    def foot(s,limb,dx=0,dy=0,dz=0,pitch=0,yaw=0,pole=None):
        """move a planted foot from its rest place; pitch>0 lifts the heel (rolls over the toe), <0 lifts the toe"""
        up,lo,en=s.c.limbs[limb]; an=s.c.h(en) if en else s.c.t(lo); toe=s.c.t(en) if en else an; R=R3(pitch,yaw,0); pv=toe*[1,0,1] if pitch>0 else an*[1,0,1]; return s.ik(limb,pv+R@(an-pv)+A([dx,dy,dz],float),pole=pole,end=(pitch,yaw,0))
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def snap(t): t=min(1,max(0,t)); return 1-(1-t)**3
def lin(t): return min(1,max(0,t))
def wave(t,ph=0.): return math.sin(2*math.pi*(t+ph))
def seq(P,t,keys):
    """key poses: [(time,{'spine':(x,y,z), 'hips@':(dx,dy,dz) shift, 'arm_r>':(x,y,z) hand target relative to its rest place, 'leg_l>':(dx,dy,dz[,pitch]) foot}, 'snap'|'ease'|'lin'), ...]. The easing word belongs to the move INTO that key. Missing entries = 0"""
    i=0
    while i<len(keys)-2 and t>keys[i+1][0]: i+=1
    a,b=keys[i],keys[i+1]; f={'snap':snap,'ease':ease,'lin':lin}[b[2] if len(b)>2 else 'ease']((t-a[0])/max(1e-6,b[0]-a[0])); late=[]
    for k in sorted(set(a[1])|set(b[1]),key=lambda k:('@' not in k,'>' in k)):
        z=(0,)*max(len(a[1].get(k,())),len(b[1].get(k,()))); u=A(tuple(a[1].get(k,z))+(0,)*(len(z)-len(a[1].get(k,z))),float); v=A(tuple(b[1].get(k,z))+(0,)*(len(z)-len(b[1].get(k,z))),float); q=u+(v-u)*f
        if k[-1]=='@': P.move(k[:-1],*q)
        elif k[-1]=='>': late.append((k[:-1],q))
        else: P.rot(k,*q)
    for l,q in late:
        if l.startswith('leg'): P.foot(l,*q)
        else: up,lo,en=P.c.limbs[l]; P.ik(l,(P.c.h(en) if en else P.c.t(lo))+q[:3],keep=False)
    return P
def gait(P,t,legs,stride=.6,lift=.12,duty=.6,roll=22):
    """feet for one walk cycle, t 0..1. legs={'leg_l':phase,...}. Feet stay planted: the body does not travel, the ground does"""
    for l,ph in legs.items():
        q=(t+ph)%1.
        if q<duty: u=q/duty; P.foot(l,0,0,stride*(.5-u),pitch=(-roll*.5*max(0,1-u*6)+roll*max(0,(u-.72)/.28)))
        else: u=(q-duty)/(1-duty); P.foot(l,0,lift*math.sin(math.pi*u)**.8,stride*(-.5+ease(u)),pitch=roll*(1-u)*(1-u)-roll*.5*max(0,u*2-1))
    return P
def clip(c,name,dur,fn,loop=False,speed=0.,fps=20,events=None):
    """fn(P,t,u): t seconds, u 0..1. speed = metres/s the ground moves (walk/run). events={'hit':.42,'step':.1,...} seconds, used for damage and sound"""
    n=max(2,int(round(dur*fps))+1); fr=[]
    for i in range(n): P=Pose(c); u=i/(n-1); fn(P,u*dur,u); fr.append(P)
    c.clips[:]=[k for k in c.clips if k['name']!=name]; c.clips.append(dict(name=name,dur=dur,loop=loop,speed=speed,n=n,fr=fr,ev=events or {})); return c
def rest_arms(P,style):
    """arms hanging naturally: drop them from the A pose. style: arm=(forward,out,bend) degrees"""
    c=P.c
    for sd,m in (('l',1),('r',-1)):
        if 'uparm_'+sd not in P.base: continue
        f,o,b=style.get('arm_'+sd,style.get('arm',(0,12,18))); S=c.h('uparm_'+sd); v=unit(c.h('forearm_'+sd)-S); d=math.degrees(math.atan2(-v[1],abs(v[0]))); P.rot('uparm_'+sd,-f,0,-m*(90-o-d)); P.rot('forearm_'+sd,-b,0,0); h=style.get('hand_'+sd,(0,0,0)); P.rot('hand_'+sd,*h)
def stand(P,st): 
    """base stance all standard clips start from"""
    for b,v in st.get('pose',{}).items():
        if b[-1]=='@': P.move(b[:-1],*v)
        else: P.rot(b,*v)
    rest_arms(P,st)
def biped_clips(c,**st):
    """idle walk run hit_l hit_r stagger block die_back die_fwd from a style. Give each creature its own style, then replace or add the clips that make it THAT creature.
    style: pose={bone:(x,y,z)} permanent posture; arm/arm_l/arm_r=(forward,out,bend); breath=1 (depth) rate=.3 (Hz); sway deg; twitch 0..1; stride, step=1.1 (s per cycle), lift, limp 0..1 (left leg), waddle deg, bob m, swing deg (arms), lean deg, runlean, runstep"""
    g=st.get; ph=g('phase',{'leg_l':0.,'leg_r':.5}); H=c.H; legs=[l for l in ph if l in c.limbs]
    def feet(P):
        for l in legs: P.foot(l)
    def idle(P,t,u):
        stand(P,st); w=wave(u); w2=wave(u*2,.2); b=g('breath',1.); P.rot('chest',-1.6*b*wave(u*g('breaths',2))); P.rot('spine',0,g('sway',2)*w,g('sway',2)*.6*wave(u,.3)); P.rot('head',1.5*w2,3*g('look',1.)*wave(u,.4),1.5*w); P.move('hips',.006*H*w*g('sway',2)/2,-.004*H*(1+wave(u*2)),0); tw=g('twitch',0)
        for s in 'lr': P.rot('uparm_'+s,1.5*wave(u*2,.1),0,0)
        if tw: k=max(0,wave(u*3,.17))**12; P.rot('head',0,22*tw*k,-14*tw*k); P.rot('uparm_r',-14*tw*k); 
        feet(P)
    clip(c,'idle',g('idle',4.),idle,True)
    def walk(run):
        str_=g('stride',.36*H)*(1.75 if run else 1); lift=g('lift',.06*H)*(1.7 if run else 1); duty=.44 if run else g('duty',.6); lim=g('limp',0); wd=g('waddle',3.); bob=g('bob',.018*H)*(1.9 if run else 1); sw=g('swing',24)*(1.5 if run else 1); lean=g('runlean',14) if run else g('lean',3)
        def f(P,t,u):
            stand(P,st); P.move('hips',.012*H*wave(u,.25)*(wd/3),-bob*(1+wave(u*2,.10))-.02*H*(1.8 if run else 1)-lim*.03*H*max(0,wave(u,.05)),0); P.rot('hips',lean*.4,5*wave(u,.25),wd*wave(u,.25)); P.rot('spine',lean*.6+lim*6*max(0,wave(u,.05)),-7*wave(u,.25),-wd*.8*wave(u,.25)); P.rot('chest',0,-5*wave(u,.25),0); P.rot('head',-lean*.8+2*wave(u*2,.3),5*wave(u,.25),0)
            P.rot('uparm_l',sw*wave(u,.25)); P.rot('uparm_r',-sw*wave(u,.25)); P.rot('forearm_l',-(34 if run else 6)-(8*max(0,-wave(u,.25)))); P.rot('forearm_r',-(34 if run else 6)-(8*max(0,wave(u,.25)))); gait(P,u,ph,str_,lift,duty,g('roll',24))
        return f,str_,duty
    f,s_,d=walk(False); T=g('step',1.1); clip(c,'walk',T,f,True,speed=s_/(d*T),events={'step':0.,'step2':T/2}); f,s_,d=walk(True); T=g('runstep',.62); clip(c,'run',T,f,True,speed=s_/(d*T),events={'step':0.,'step2':T/2})
    def hit(m):
        def f(P,t,u): k=snap(u/.16)*(1-ease((u-.16)/.84)); stand(P,st); P.move('hips',-m*.03*H*k,-.03*H*k,-.03*H*k); P.rot('spine',-10*k,m*26*k,m*10*k); P.rot('chest',4*k,m*12*k,0); P.rot('head',10*k,m*24*k,m*18*k); P.rot('uparm_l',-22*k,0,20*k); P.rot('uparm_r',-22*k,0,-20*k); feet(P)
        return f
    clip(c,'hit_l',.5,hit(-1)); clip(c,'hit_r',.5,hit(1))
    def stag(P,t,u):
        k=snap(u/.14)*(1-ease((u-.62)/.38)); stand(P,st); P.move('hips',.03*H*wave(u*1.5)*k,-.07*H*k,-.10*H*k); P.rot('hips',-10*k,0,0); P.rot('spine',-16*k+8*wave(u*2.5)*k,10*wave(u*1.5)*k,8*wave(u*2)*k); P.rot('head',-14*k,14*wave(u*2)*k,0); P.rot('uparm_l',-50*k,0,52*k+14*wave(u*3)*k); P.rot('uparm_r',-50*k,0,-52*k+14*wave(u*3,.3)*k); P.rot('forearm_l',-30*k); P.rot('forearm_r',-30*k)
        for i,l in enumerate(legs): z=-.16*H*k*(1 if i else -.2); P.foot(l,0,.05*H*max(0,math.sin(math.pi*min(1,u/.22)))*(i==1),z)
    clip(c,'stagger',1.3,stag)
    def block(P,t,u): k=ease(u/.25); stand(P,st); P.move('hips',0,-.05*H*k,0); P.rot('spine',10*k,-14*k,0); P.rot('head',-6*k,10*k,0); P.rot('uparm_r',-78*k,0,30*k); P.rot('forearm_r',-88*k,0,0); P.rot('uparm_l',-52*k,0,-16*k); P.rot('forearm_l',-80*k); feet(P)
    clip(c,'block',.4,block)
    def die(m):
        def f(P,t,u):
            a=ease(u/.45); b=snap((u-.30)/.42) if u>.30 else 0; z2=dict(st); ar=[A(st.get('arm_'+q,st.get('arm',(0,12,18))),float) for q in 'lr']; z2['arm_l'],z2['arm_r']=[tuple(v*(1-b)+A([0,55,6])*b) for v in ar]; stand(P,z2); hy=c.h('hips')[1]; P.move('hips',0,-(hy-.11*H)*(a*.42+b*.58),m*.16*H*a+m*.10*H*b); P.rot('hips',m*(18*a+70*b),6*b,0); P.rot('spine',m*6*a-m*4*b,0,8*b); P.rot('head',m*20*a-m*24*b,24*b,0)
            for s,z in (('l',1),('r',-1)): P.rot('uparm_'+s,-m*30*a*(1-b),0,z*18*a); P.rot('forearm_'+s,-20*a*(1-b)); P.rot('thigh_'+s,-m*(52*a-30*b)-(z>0)*10*b,0,z*8*b); P.rot('shin_'+s,(74 if m>0 else 62)*a-(40+20*(z>0))*b); P.rot('foot_'+s,20*b)
        return f
    clip(c,'die_back',1.2,die(-1)); clip(c,'die_fwd',1.2,die(1)); return c
# ===================================================================== export + contact sheet
def quat(R):
    t=np.trace(R)
    if t>0: s=math.sqrt(t+1)*2; return A([(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,.25*s])
    i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k]))*2; q=np.zeros(4); q[i]=.25*s; q[3]=(R[k,j]-R[j,k])/s; q[j]=(R[j,i]+R[i,j])/s; q[k]=(R[k,i]+R[i,k])/s; return q
def skin(c,pose,which='body'):
    """posed vertices + normals"""
    W=[pose.world(b['n']) for b in c.bones]; Rm=A([w[0] for w in W]); Tm=A([w[1]-w[0]@b['h'] for w,b in zip(W,c.bones)])
    if which=='gore': R,T=Rm[c.GB],Tm[c.GB]; return np.einsum('nij,nj->ni',R,c.GP)+T,np.einsum('nij,nj->ni',R,c.GN)
    R=np.einsum('nk,nkij->nij',c.W,Rm[c.IX]); T=np.einsum('nk,nkj->nj',c.W,Tm[c.IX]); n=np.einsum('nij,nj->ni',R,c.N); return np.einsum('nij,nj->ni',R,c.P)+T,n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
@lru_cache(1)
def goretex():
    im=cv2.imread(os.path.join(ROOT,'assets/creatures/gore.webp')); im=cv2.resize(im,(2048,2048),interpolation=cv2.INTER_AREA); return np.ascontiguousarray(np.dstack([im[...,::-1],np.zeros(im.shape[:2],np.uint8)]))
def view(c,pose,yaw=0,pitch=8,cell=420,hide=(),explode=0.,zoom=None,label=''):
    """one picture. hide = cut names to sever (stump shown); explode>0 floats all pieces apart. zoom=(centre,half height m)"""
    lib=_L(); V,N=skin(c,pose); G,GN=skin(c,pose,'gore'); names=[x[0] for x in c.segs]; y,p=math.radians(yaw),math.radians(pitch); f=A([math.sin(y)*math.cos(p),math.sin(p),math.cos(y)*math.cos(p)]); rt=A([math.cos(y),0,-math.sin(y)]); up=np.cross(f,rt); k=unit(rt*-.55+up*.75+f*.62); g=unit(rt*.9+up*.1-f*.35); S=cell*2; parts=[]
    dead=set(); 
    for i,(nm,_,_) in enumerate(c.segs):
        par=next((q['parent'] for q in c.capinfo if q['seg']==i),None)
        if nm in hide or par in dead: dead.add(i)
    for i,(nm,a,n) in enumerate(c.segs):
        if i in dead or not n: continue
        off=np.zeros(3)
        if explode and i:
            j=i
            while j: q=next(q for q in c.capinfo if q['seg']==j); R,T=pose.world(q['bone']); off=off+R@q['n']*explode; j=q['parent']
        parts.append((V+off,N,c.U,c.F[a:a+n],c.C))
        for q in c.capinfo:
            for key,on in (('stump',q['parent']==i and (q['seg'] in dead or explode)),('limb',q['seg']==i and explode)):
                if on: s0,m=q[key]; parts.append((G+off,GN,c.GU,c.GF[s0:s0+m],goretex()))
    if zoom: ce=A(zoom[0],float); hh=zoom[1]; sc=S/2/hh; cx,cy=ce@rt,ce@up
    else: X=np.vstack([v[np.unique(F)] for v,_,_,F,_ in parts]); a,b=X@rt,X@up; sc=.92*S/max(np.ptp(a),np.ptp(b),1e-6); cx,cy=(a.max()+a.min())/2,(b.max()+b.min())/2
    zb=np.full(S*S,-1e9,np.float32); rgb=np.tile(_f32([.06,.07,.09]),S*S)
    for v,n,u,F,t in parts: q=_f32(np.stack([S/2+(v@rt-cx)*sc,S/2-(v@up-cy)*sc,v@f],1)); t=np.ascontiguousarray(t); lib.ras(S,S,_q(zb),_q(rgb),_q(q),_q(_f32(n)),_q(_f32(u)),_q(np.ascontiguousarray(F,np.int32)),len(F),_q(t),t.shape[0],_q(_f32(k)),_q(_f32(g)),_q(_f32(f)),ctypes.c_float(0))
    im=np.clip(rgb.reshape(S,S,3)*1.15,0,1)**(1/2.2); im=cv2.resize((im*255).astype(np.uint8),(cell,cell),interpolation=cv2.INTER_AREA)[...,::-1].copy()
    if label: cv2.putText(im,label,(6,16),0,.45,(255,255,255),1,cv2.LINE_AA)
    return im
from creatures.kit import _lib as _L,_f as _f32,_p as _q
def clay(c,yaw=0,pitch=8,zoom=None,cell=520,skip=()):
    """quick look at the shape before build(): grey clay from the raw parts, no texture. a few seconds instead of a minute"""
    lib=_L(); y,p=math.radians(yaw),math.radians(pitch); f=A([math.sin(y)*math.cos(p),math.sin(p),math.cos(y)*math.cos(p)]); rt=A([math.cos(y),0,-math.sin(y)]); up=np.cross(f,rt); k=unit(rt*-.55+up*.75+f*.62); g=unit(rt*.9+up*.1-f*.35); S=cell*2; G=[]
    for q in c.parts:
        if q['name'] in skip: continue
        if '_clay' not in q: V,F=c._shape(q); q['_clay']=(V,F,q['N'] if 'N' in q and 'uv0' in q else split_normals(V,F,np.zeros((len(V),2)),q['crease'])) 
        V,F,n=q['_clay']; G.append((V,n,F) if isinstance(n,np.ndarray) else (n[0],n[1],n[3]))
    if zoom: ce=A(zoom[0],float); sc=S/2/zoom[1]; cx,cy=ce@rt,ce@up
    else: X=np.vstack([v for v,_,_ in G]); a,b=X@rt,X@up; sc=.92*S/max(np.ptp(a),np.ptp(b)); cx,cy=(a.max()+a.min())/2,(b.max()+b.min())/2
    zb=np.full(S*S,-1e9,np.float32); rgb=np.tile(_f32([.06,.07,.09]),S*S); t=np.ascontiguousarray(np.tile(np.uint8([150,142,132,0]),(4,4,1)))
    for v,n,F in G: q=_f32(np.stack([S/2+(v@rt-cx)*sc,S/2-(v@up-cy)*sc,v@f],1)); lib.ras(S,S,_q(zb),_q(rgb),_q(q),_q(_f32(n)),_q(np.zeros((len(v),2),np.float32)),_q(np.ascontiguousarray(F,np.int32)),len(F),_q(t),4,_q(_f32(k)),_q(_f32(g)),_q(_f32(f)),ctypes.c_float(0))
    im=np.clip(rgb.reshape(S,S,3)*1.15,0,1)**(1/2.2); return cv2.resize((im*255).astype(np.uint8),(cell,cell),interpolation=cv2.INTER_AREA)[...,::-1].copy()
def sheet(c,out,cell=420):
    """row 1: front, 3/4, side, back. row 2: face close-up, pieces, then clip moments"""
    P0=Pose(c); idle=next((k['fr'][0] for k in c.clips if k['name']=='idle'),P0); r=[view(c,idle,a,8,cell,label=l) for a,l in ((0,f'{c.name} {len(c.F)} tris {c.secs:.0f}s'),(35,''),(90,''),(180,''))]; hb='head' if 'head' in c.bi else c.bones[0]['n']; hc,_=idle.world(hb)[1],0; L=np.linalg.norm(c.t(hb)-c.h(hb)); up=idle.world(hb)[0]@(c.t(hb)-c.h(hb))
    r2=[view(c,idle,18,4,cell,zoom=(hc+up*.5,L*.95),label='face'),view(c,P0,25,8,cell,explode=.10*c.H,label='pieces')]; ks=[k for k in c.clips if k['name']!='idle']; ks.sort(key=lambda k:(not k['name'].startswith(('atk','sig','power')),k['name'].startswith(('hit','block','stag'))))
    sm=cell//2; t=[]
    for k in ks[:12]: f=k['ev'].get('hit',k['dur']*(.99 if k['name'].startswith('die') else .5)); i=min(k['n']-1,int(round(f/k['dur']*(k['n']-1)))); t.append(view(c,k['fr'][i],50,8,sm,label=k['name']))
    while len(t)<8 or len(t)%4: t.append(np.zeros((sm,sm,3),np.uint8))
    n=len(t)//2; grid=np.vstack([np.hstack(t[:n]),np.hstack(t[n:])]); W=cell*4; row2=np.hstack(r2+[grid]); 
    if row2.shape[1]<W: row2=np.hstack([row2,np.zeros((cell,W-row2.shape[1],3),np.uint8)])
    top=np.hstack(r); 
    if row2.shape[1]>W: top=np.hstack([top,np.zeros((cell,row2.shape[1]-W,3),np.uint8)])
    cv2.imwrite(out,np.vstack([top,row2]),[cv2.IMWRITE_JPEG_QUALITY,88])
def film(c,name,out,n=8,yaw=60,cell=260):
    """n frames of one clip in a strip"""
    k=next(k for k in c.clips if k['name']==name); b=c.H*.72; cv2.imwrite(out,np.hstack([view(c,k['fr'][int(round(i*(k['n']-1)/(n-1)))],yaw,6,cell,zoom=((0,c.H*.5,0),b),label=f'{name} {i*k["dur"]/(n-1):.2f}s') for i in range(n)]),[cv2.IMWRITE_JPEG_QUALITY,88])
def export(c,dir=None):
    d=dir or os.path.join(ROOT,'assets','creatures'); os.makedirs(d,exist_ok=True); raw=bytearray(); off={}
    def put(a,ty): 
        while len(raw)%4: raw.append(0)
        o=len(raw); raw.extend(np.ascontiguousarray(a,ty).tobytes()); return o
    P=np.vstack([c.P,c.GP]) if len(c.GP) else c.P; lo,hi=P.min(0),P.max(0); q=lambda p:np.hstack([np.round((p-lo)/(hi-lo+1e-9)*65535),np.zeros((len(p),1))]); oc=lambda n:np.hstack([np.round(np.clip(n,-1,1)*127),np.zeros((len(n),1))]); j=dict(v=1,id=c.id,name=c.name,group=c.group,area=c.area,hp=c.hp,note=c.note,weapon=c.weapon,gore=c.gore,H=round(c.H,3),mass=c.mass,fx=c.fx,lo=lo.round(5).tolist(),hi=hi.round(5).tolist(),sounds=c.sounds)
    w8=np.round(c.W*255).astype(int); w8[:,0]+=255-w8.sum(1); j['body']=dict(nv=len(c.P),pos=put(q(c.P),np.uint16),nrm=put(oc(c.N),np.int8),uv=put(np.round(np.clip(c.U,0,1)*65535),np.uint16),ix=put(c.IX,np.uint8),w=put(w8,np.uint8),idx=put(c.F,np.uint16 if len(c.P)<65536 else np.uint32),ni=c.F.size)
    if len(c.GP): j['caps']=dict(nv=len(c.GP),pos=put(q(c.GP),np.uint16),nrm=put(oc(c.GN),np.int8),uv=put(np.round(np.clip(c.GU,0,1)*65535),np.uint16),ix=put(c.GB,np.uint8),idx=put(c.GF,np.uint16),ni=c.GF.size)
    j['segs']=[[n,a*3,b*3] for n,a,b in c.segs]; j['cuts']=[dict(name=q_['name'],seg=q_['seg'],parent=q_['parent'],bone=c.bi[q_['bone']],p=q_['p'].round(4).tolist(),n=q_['n'].round(4).tolist(),r=round(q_['r'],4),kind=q_['kind'],stump=[x*3 for x in q_['stump']],limb=[x*3 for x in q_['limb']]) for q_ in c.capinfo]
    j['bones']=[dict(n=b['n'],p=-1 if b['p'] is None else c.bi[b['p']],h=b['h'].round(4).tolist(),t=b['t'].round(4).tolist(),r=round(b['r'],4),**({'sp':b['sp']} if b['sp'] else {})) for b in c.bones]; j['limbs']={k:[c.bi[x] if x else -1 for x in v] for k,v in c.limbs.items()}; j['clips']=[]
    for k in c.clips:
        tr=[]
        for b in c.bones:
            Q=A([quat(p.R.get(b['n'],I3)) for p in k['fr']]); 
            for i in range(1,len(Q)):
                if Q[i]@Q[i-1]<0: Q[i]*=-1
            if np.abs(Q-[0,0,0,1]).max()>2e-3: one=np.ptp(Q,axis=0).max()<1e-3; tr.append([c.bi[b['n']],'q',put(np.round((Q[:1] if one else Q)*32767),np.int16),1 if one else len(Q)])
            T=A([p.T.get(b['n'],np.zeros(3)) for p in k['fr']]); 
            if np.abs(T).max()>1e-4: tr.append([c.bi[b['n']],'t',put(T,np.float32),len(T)])
        j['clips'].append(dict(name=k['name'],dur=k['dur'],loop=k['loop'],speed=round(k['speed'],3),n=k['n'],ev=k['ev'],tr=tr))
    def url(im,q): ok,b=cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]); return base64.b64encode(b.tobytes()).decode()
    j['tex']=dict(c=url(c.C[...,[2,1,0]],80),m=url(c.M[...,[2,1,0]],55)); 
    if c.emis>.02: e=c.C[...,3]; j['tex']['e']=url(e,80)
    j['data']=base64.b64encode(zlib.compress(bytes(raw),9)).decode(); f=os.path.join(d,c.id+'.json'); json.dump(j,open(f+'.tmp','w'),separators=(',',':')); os.replace(f+'.tmp',f); return os.path.getsize(f)
