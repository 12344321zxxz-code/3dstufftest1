"""FAST PREVIEW (embree + numpy, no Blender): rt.py <zone> out.png WxH [-b] shot...   shot = area:yaw:pitch:x,z[:eye[:fov]]   -b = build zone first.  -g N bounce rays (default 3)
textured, direct light with shadows, one bounce, cutouts, water stand-in, flames. ~5-10 s CPU per picture"""
import sys,os,time,pickle; sys.path.insert(0,'/home/claude/3dstufftest1/tools')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np, cv2, math; cv2.setNumThreads(1)
import pipeline as PL; from pipeline import *; import holelib.mesh as HM
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
t0=time.time(); av=sys.argv[1:]; bld='-b' in av; av=[x for x in av if x!='-b']; NG=3
if '-g' in av: i=av.index('-g'); NG=int(av[i+1]); del av[i:i+2]
zone,out=av[0],av[1]; W,H=map(int,av[2].split('x')); shots=[]
if bld: PL.build(zone)
z=PL.load(zone); load_props(); MT=json.load(open(os.path.join(ROOT,'assets','materials.json')))
for q in av[3:]: k=q.split(':')+['']*5; x,q_=map(float,k[3].split(',')); shots.append((k[0],float(k[1]),float(k[2]),x,q_,float(k[4] or 1.6),float(k[5] or 75)))
C=np.array([[s[3],s[4]] for s in shots]); RAD=float(os.environ.get('RAD','17')); near_=lambda p,m=0:(np.hypot(C[:,0]-p[0],C[:,1]-p[1])<RAD+m).any()
groups={}   # mat -> list of (P,N,U,F)
def add(mat,V,F,UV):
    if len(F)==0: return
    groups.setdefault(mat,[]).append(split_normals(np.asarray(V,float),np.asarray(F),np.asarray(UV,float)))
sh,_=PL.mesh_groups(dict(z,statics=[])); ctx=[sh]
for o in PL.near(z): ctx.append(PL.mesh_groups(dict(o,statics=[]))[0])
for sh in ctx:
    for (a,mat),(v,f,u) in sh.items():
        c=v[f].mean(1); m=np.zeros(len(f),bool)
        for q in C: m|=np.hypot(c[:,0]-q[0],c[:,2]-q[1])<RAD+4
        if m.any(): i,inv=np.unique(f[m],return_inverse=True); add(mat,v[i],inv.reshape(-1,3),u[i])
for s in z['statics']:
    lo,hi=s['mesh'].bounds(); c=np.clip(C,lo[[0,2]],hi[[0,2]])
    if (np.hypot(*(c-C).T)<RAD).any():
        for m,(v,f,u) in s['mesh'].parts.items(): add(m,v,f,u)
pc={}
def addm(name,R_,p,sc=1):
    if name not in pc: pc[name]=[(m,*split_normals(v,f,u)) for m,(v,f,u) in prop_mesh(name).parts.items()]
    for m,P_,N,U,F in pc[name]: groups.setdefault(m,[]).append(((P_*sc)@R_.T+np.array(p),N@R_.T,U,F))
def q2R(q): x,y,w_,w=q; zc=w_; return np.array([[1-2*(y*y+zc*zc),2*(x*y-zc*w),2*(x*zc+y*w)],[2*(x*y+zc*w),1-2*(x*x+zc*zc),2*(y*zc-x*w)],[2*(x*zc-y*w),2*(y*zc+x*w),1-2*(x*x+y*y)]])
for p in z['props']:
    if p['n'] in PROPS and near_((p['p'][0],p['p'][2])): addm(p['n'],q2R(p['q']),p['p'],p['s'])
for d in DOORS.values():
    if near_(d['W'].centroid.coords[0]): x0,z0,x1,z1=d['W'].bounds; addm('door_'+d['kind'] if 'door_'+d['kind'] in PROPS else 'door_wood',HM.rotmat(0,90 if d['axis']=='x' else 0,0),((x0+x1)/2,0,(z0+z1)/2))
for t in z['triggers']:
    if t['t']=='boat' and 'rowing_boat' in PROPS and near_((t['p'][0],t['p'][2])): addm('rowing_boat',HM.rotmat(0,t.get('yaw',0)+90,0),(t['p'][0],t['p'][1]-.08,t['p'][2]))
for rv in ('riverW','riverE'):
    w=AREAS[rv]['W'].buffer(1.0)
    if any(w.distance(Point(*c))<RAD for c in C): x0,q0,x1,q1=w.bounds; x0,x1=max(x0,C[:,0].min()-26),min(x1,C[:,0].max()+26); m=quad('water_river',(x0,WD.WATER[rv],q1),(x1,WD.WATER[rv],q1),(x1,WD.WATER[rv],q0),(x0,WD.WATER[rv],q0)); add('water_river',*m.parts['water_river'])
mats=list(groups); Ps=[];Ns=[];Us=[];Fs=[];MI=[];o=0
for i,m in enumerate(mats):
    for P_,N,U,F in groups[m]: Ps.append(P_);Ns.append(N);Us.append(U);Fs.append(F+o);MI.append(np.full(len(F),i));o+=len(P_)
V=np.vstack(Ps).astype(np.float32);N=np.vstack(Ns).astype(np.float32);U=np.vstack(Us).astype(np.float32);F=np.vstack(Fs).astype(np.int32);MI=np.concatenate(MI)
TX=[];EM=[];MODE=[];TILE=[]
for m in mats:
    d=MT.get(m,{}); p=os.path.join(ROOT,'assets','tex',d.get('tex','x')); im=cv2.imread(p,cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
    if im is None: hsh=sum(map(ord,m)); im=np.full((4,4,4),255,np.uint8); im[...,:3]=[60+hsh*7%90,70+hsh*13%90,80+hsh*17%90]
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    s=256/max(im.shape[:2]); im=cv2.resize(im,(max(4,int(im.shape[1]*s)),max(4,int(im.shape[0]*s))),interpolation=cv2.INTER_AREA) if s<1 else im
    c=im[...,[2,1,0,3]].astype(np.float32)/255; c[...,:3]=c[...,:3]**2.2; lv=[c]
    while min(lv[-1].shape[:2])>8: q=lv[-1]; lv.append(cv2.resize(q,(q.shape[1]//2,q.shape[0]//2),interpolation=cv2.INTER_AREA))
    TX.append(lv); TILE.append(d.get('tile',1.0) if d.get('mode','opaque')=='opaque' or 'aspect' not in d else 1.0); EM.append(d.get('emissive',0)); MODE.append(d.get('mode','opaque'))
EM=np.array(EM,np.float32); isop=np.array([m=='opaque' for m in MODE]); isadd=np.array([m=='add' for m in MODE]); iscut=np.array([m=='cutout' for m in MODE]); iswat=np.array([m=='water_river' for m in mats])
SC=rtcs.EmbreeScene(); TriangleMesh(SC,V[F]); op=isop[MI]; SS=rtcs.EmbreeScene(); TriangleMesh(SS,V[F[op]])
def hit(S,O,D): 
    r=S.run(O.astype(np.float32),D.astype(np.float32),query='INTERSECT',output=True); return r['primID'],r['tfar'],r['u'],r['v']
def occ(O,D,dist): 
    r=SS.run(O.astype(np.float32),D.astype(np.float32),dists=dist.astype(np.float32),query='OCCLUDED'); return np.asarray(r)
_o=occ(np.array([[0,500.,0]]),np.array([[0,1.,0]]),np.array([1.]))[0]
def tex(pid,u,v,dist=None):
    f=F[pid]; w=(1-u-v)[:,None]; uv=U[f[:,0]]*w+U[f[:,1]]*u[:,None]+U[f[:,2]]*v[:,None]; n=N[f[:,0]]*w+N[f[:,1]]*u[:,None]+N[f[:,2]]*v[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; c=np.zeros((len(pid),4),np.float32); mi=MI[pid]
    for m in np.unique(mi):
        q=np.where(mi==m)[0]; L_=TX[m]; lod=np.zeros(len(q),int)+min(3,len(L_)-1) if dist is None else np.clip(np.floor(np.log2(np.maximum(dist[q]*PXA*max(L_[0].shape[:2])/TILE[m],1))+.2),0,len(L_)-1).astype(int)
        for l in np.unique(lod): qq=q[lod==l]; T=L_[l]; h,w_=T.shape[:2]; c[qq]=T[np.floor((1-uv[qq,1])%1*h).astype(int)%h,np.floor(uv[qq,0]%1*w_).astype(int)%w_]
    return c,n,mi
L=[l for l in PL.lights_of(z) if near_((l['p'][0],l['p'][2]),5)]; LP=np.array([l['p'] for l in L],np.float32); LC=np.array([np.array(l['c'])*l['i']*PL.LS/(4*np.pi**2) for l in L],np.float32)
rng=np.random.default_rng(0); AMB=np.array([.004,.0055,.0065],np.float32)
def direct(P_,n,cut=.0025):
    E=np.tile(AMB*1.0,(len(P_),1)); 
    for lp,lc,l in zip(LP,LC,L):
        d=lp-P_; r2=(d*d).sum(1); r=np.sqrt(r2); cs=(d*n).sum(1)/(r+1e-6); e=np.clip(cs,0,1)/(r2+.01); k=np.where(e*lc.max()>cut)[0]
        if len(k)==0: continue
        j=rng.normal(0,1,(len(k),3)).astype(np.float32); j*=l['rad']/(np.linalg.norm(j,axis=1)[:,None]+1e-6); dd=lp+j-P_[k]; rr=np.linalg.norm(dd,axis=1); vis=occ(P_[k]+n[k]*.006,dd/rr[:,None],rr-.02)==_o; E[k]+=(e[k]*vis)[:,None]*lc
    return E
def shade_opaque_hit(O,D):
    pid,t,u,v=hit(SS2,O,D); c=np.zeros((len(O),3),np.float32); k=np.where(pid>=0)[0]
    if len(k): q=opid[pid[k]]; a,n,mi=tex(q,u[k],v[k]); n=np.where((n*D[k]).sum(1)[:,None]>0,-n,n); c[k]=a[:,:3]*direct(O[k]+D[k]*t[k,None],n,.01)*1.25+a[:,:3]*EM[mi][:,None]
    return c
SS2=SS; opid=np.where(op)[0]
print(f'{zone}: {len(F)} tris, {len(L)} lights, ready {time.time()-t0:.1f}s',flush=True)
def look(cam,yaw,pitch,fov):
    y,p=math.radians(yaw),math.radians(pitch); f=np.array([math.sin(y)*math.cos(p),math.sin(p),-math.cos(y)*math.cos(p)]); r=np.array([math.cos(y),0,math.sin(y)]); up=np.cross(r,f); k=math.tan(math.radians(fov)/2); X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); X=X+rng.uniform(-.4,.4,X.shape)/W; D=f+X[...,None]*k*r+Y[...,None]*k*H/W*up; D/=np.linalg.norm(D,axis=2)[...,None]; return D.reshape(-1,3).astype(np.float32),f,r,up,k
def tone(c): c=c*1.15; x=np.log2(np.clip(c,1e-6,None)/.18); x=np.clip((x+9.5)/(9.5+5.5),0,1); y=1/(1+np.exp(-(x-.60)*9.2)); lo=1/(1+np.exp(.60*9.2)); hi=1/(1+np.exp(-.40*9.2)); return np.clip((y-lo)/(hi-lo),0,1)
PXA=.003; ims=[]
for a,yaw,pitch,x,q,eye,fov in shots:
    t1=time.time(); PXA=2*math.tan(math.radians(fov)/2)/W; fy=floor_y(x,q,area=a); fy=-1.55 if a.startswith('river') else max(fy,-1.55) if AREAS.get(a,{}).get('bay') else fy; cam=np.array([x,fy+eye,q],np.float32); D,f,r_,up,k=look(cam,yaw,pitch,fov); n=len(D); O=np.tile(cam,(n,1)); col=np.zeros((n,3),np.float32); thr=np.ones(n,np.float32); act=np.arange(n); alb=np.zeros((n,3),np.float32); PP=np.zeros((n,3),np.float32); NN=np.zeros((n,3),np.float32); ok=np.zeros(n,bool); depth=np.full(n,1e3,np.float32); tt=np.zeros(n,np.float32)
    for layer in range(7):
        pid,t,u,v=hit(SC,O[act],D[act]); g=pid>=0; act=act[g]
        if len(act)==0: break
        pid,t,u,v=pid[g],t[g],u[g],v[g]; c,nn,mi=tex(pid,u,v,tt[act]+t); al=c[:,3].copy(); al=np.where(iscut[mi],(al>.5)*1.,np.where(isop[mi],1.,al)); al=np.where(iswat[mi],np.maximum(al,.72),al); p=O[act]+D[act]*t[:,None]; tt[act]+=t; nn=np.where((nn*D[act]).sum(1)[:,None]>0,-nn,nn)
        ad=isadd[mi]; col[act]+=(thr[act]*ad*c[:,3])[:,None]*c[:,:3]*np.maximum(1,EM[mi])[:,None]; al=np.where(ad,0,al); s=np.where(al>.02)[0]
        if len(s): 
            E=direct(p[s],nn[s]); w=(thr[act[s]]*al[s])[:,None]; col[act[s]]+=w*(c[s,:3]*E+c[s,:3]*EM[mi[s]][:,None])
            wt=iswat[mi[s]]
            if wt.any(): kk=s[wt]; ps=p[kk]; nr=nn[kk]+.05*np.stack([noise3(ps*[2.2,1,2.2]),ps[:,0]*0,noise3(ps*[2.2,1,2.2]+7)],1); nr/=np.linalg.norm(nr,axis=1)[:,None]; dr=D[act[kk]]; rf=dr-2*(dr*nr).sum(1)[:,None]*nr; fr=.05+.6*(1-np.abs((dr*nr).sum(1)))**4; col[act[kk]]+=(thr[act[kk]]*fr)[:,None]*shade_opaque_hit(ps+[0,.01,0],rf)
            z_=thr[act[s]]*al[s]>.3; kk=act[s[z_]]; new=~ok[kk]; kk2=kk[new]; ss=s[z_][new]; ok[kk2]=True; PP[kk2]=p[ss]; NN[kk2]=nn[ss]; alb[kk2]=c[ss,:3]*(thr[kk2]*al[ss])[:,None]; depth[kk2]=tt[kk2]
        thr[act]*=1-al; g=thr[act]>.03; O[act]=p+D[act]*.004; tt[act]+=.004; act=act[g]
    if NG:      # one bounce at third resolution
        S=3; idx=np.arange(n).reshape(H,W)[S//2::S,S//2::S]; h2,w2=idx.shape; idx=idx.ravel(); g=np.zeros((len(idx),3),np.float32); m=ok[idx]; ii=idx[m]; acc=np.zeros((len(ii),3),np.float32)
        for _ in range(NG):
            d=rng.normal(0,1,(len(ii),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+NN[ii]*1.001; d/=np.linalg.norm(d,axis=1)[:,None]; acc+=np.minimum(shade_opaque_hit(PP[ii]+NN[ii]*.008,d.astype(np.float32)),3)
        g[m]=acc/NG*1.35; gi=g.reshape(h2,w2,3); dp=np.minimum(depth[idx].reshape(h2,w2),40)
        ns=NN[idx].reshape(h2,w2,3); num=np.zeros_like(gi);den=np.zeros((h2,w2,1),np.float32)
        for dy in range(-4,5,1):
            for dx in range(-4,5,1): q_=np.roll(gi,(dy,dx),(0,1)); w_=np.exp(-(dx*dx+dy*dy)/14-np.abs(np.roll(dp,(dy,dx),(0,1))-dp)/(dp*.06+.05))*np.clip((np.roll(ns,(dy,dx),(0,1))*ns).sum(2),0,1)**6; num+=q_*w_[...,None]; den+=w_[...,None]
        gi=cv2.resize(num/(den+1e-6),(W,H),interpolation=cv2.INTER_LINEAR); col+=gi.reshape(-1,3)*alb
    fgd=dict(near=3,far=22,fog=[.02,.035,.035]); mo=z['moods'].get(a,fgd); fog=np.clip((depth-mo['near'])/(mo['far']-mo['near']),0,1); fog=(1-(1-fog)**1.6)*.9; col=col*(1-fog[:,None])+np.array(mo['fog'],np.float32)*fog[:,None]
    im=col.reshape(H,W,3)
    for e in z['fx']:         # flames and glow, simple splats
        if e['t'] in('flame','fire'):
            d=np.array(e['p'])+[0,e['s'][1]*.4,0]-cam; zc=d@f
            if zc<.15 or zc>25: continue
            px=(d@r_/zc/k+1)*W/2; py=(1-d@up/zc/k*W/H)*H/2; rr=max(1.2,e['s'][1]*.5/zc/k*W/2); X,Y=np.meshgrid(np.arange(W),np.arange(H)); vis=depth.reshape(H,W)>np.linalg.norm(d)-.25; g=np.exp(-((X-px)/(rr*.42))**2-((Y-py)/rr)**2)*vis; im+=g[...,None]*np.array([3.2,1.5,.45],np.float32)
    for l in L:
        if l.get('halo',0)>0:
            d=np.array(l['p'])-cam; zc=d@f
            if zc<.3 or zc>25: continue
            px=(d@r_/zc/k+1)*W/2; py=(1-d@up/zc/k*W/H)*H/2; ix,iy=int(px),int(py)
            if not(0<=ix<W and 0<=iy<H) or depth.reshape(H,W)[iy,ix]<np.linalg.norm(d)-.35: continue
            rr=l['halo']*1.1/zc/k*W/2; X,Y=np.meshgrid(np.arange(W),np.arange(H)); im+=(np.exp(-((X-px)**2+(Y-py)**2)/(rr*rr))*.35)[...,None]*np.array(l['c'],np.float32)
    b=cv2.GaussianBlur(np.maximum(im-.8,0),(0,0),W/70); im=tone(im+b*.35); im=(im[...,::-1]*255).astype(np.uint8); im=cv2.copyMakeBorder(im,0,1,0,1,cv2.BORDER_CONSTANT); cv2.putText(im,f'{a} {x:.1f},{q:.1f} y{yaw:.0f}',(5,H-6),0,.4,(255,255,255),1,cv2.LINE_AA); ims.append(im)
    c=2 if len(shots)>1 else 1; I=ims+[im*0]*((-len(ims))%c); cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])); print('shot %.1fs'%(time.time()-t1),flush=True)
