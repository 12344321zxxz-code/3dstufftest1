"""Map polygons -> floors, walls, vaults, caves. Writes build/shell.npz. ~1-2 min."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from holelib import *
from holelib.world import *
from shapely.prepared import prep
from scipy import ndimage as nd
import time
T0=time.time()
STONE=[a for a in AREAS if not is_cave(a)]; CAVE=[a for a in AREAS if is_cave(a)]
SPR={'arch':.62,'dome':.6}
OPEN={}  # (a,b)->shared LineStrings
def shared(a,b):
    g=AREAS[a]['W'].exterior.intersection(AREAS[b]['W'].buffer(.012)); 
    if g.is_empty: return []
    from shapely.ops import linemerge
    gs=[x for x in getattr(g,'geoms',[g]) if x.geom_type=='LineString' and x.length>.02]
    if not gs: return []
    m=linemerge(gs) if len(gs)>1 else gs[0]
    return [x for x in getattr(m,'geoms',[m]) if x.length>.3]
def solid_ring(a):
    W=AREAS[a]['W']; op=[AREAS[b]['W'].buffer(.03) for b in AREAS if b!=a and AREAS[b]['W'].distance(W)<.02]
    return W.exterior.difference(unary_union(op)) if op else W.exterior
RING={a:solid_ring(a) for a in STONE}
def stone_floor(a,x,z):
    A=AREAS[a]; r=A.get('ramp')
    if r:
        px=(x if r['axis']=='x' else z)/S+(WD.CX if r['axis']=='x' else WD.CY); t=np.clip((px-r['from_px'])/(r['to_px']-r['from_px']),0,1)
        return r['y0']+(r['y1']-r['y0'])*t
    return np.full(np.shape(x),A['y'],float)
def stone_ceil(a,x,z):
    A=AREAS[a]; h=A['y']+A['h']; x=np.asarray(x,float);z=np.asarray(z,float)
    if A['shape']=='flat': return np.full(x.shape,h)
    ys=A['y']+A['h']*SPR[A['shape']]; W=A['W']; minr=W.minimum_rotated_rectangle.exterior.coords; e=sorted([math.dist(minr[0],minr[1]),math.dist(minr[1],minr[2])]); D=e[0]/2
    d=np.array([RING[a].distance(Point(p,q)) for p,q in zip(x.ravel(),z.ravel())]).reshape(x.shape)
    t=np.clip(d/D,0,1); return ys+(h-ys)*np.sqrt(np.clip(1-(1-t)**2,0,1))
out={a:[] for a in AREAS}
def emit(a,mat,V,F,want=None):
    """box-uv, orient: want = direction function or vector for facing"""
    V=np.asarray(V,float);F=np.asarray(F,int)
    if len(F)==0: return
    if want is not None:
        T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s=(n*want).sum(1)<0; F=F.copy(); F[s]=F[s][:,::-1]
    out[a].append((mat,V,F))
def sheet(a,mat,hf,up,cell):
    """triangulate polygon clipped by a grid with height function"""
    import mapbox_earcut as E
    W=AREAS[a]['W']; pits=[sbox(*P(*p['rect'][:2]),*P(*p['rect'][2:])) for p in AREAS[a].get('pits',[])]
    if up and pits: W=W.difference(unary_union(pits))
    x0,z0,x1,z1=W.bounds; pw=prep(W); V=[];F=[];o=0
    for i in range(math.floor(x0/cell),math.ceil(x1/cell)):
        for j in range(math.floor(z0/cell),math.ceil(z1/cell)):
            c=sbox(i*cell,j*cell,(i+1)*cell,(j+1)*cell)
            if pw.contains(c): gs=[c]
            elif pw.intersects(c): g=W.intersection(c); gs=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1e-5]
            else: continue
            for g in gs:
                p=np.array(g.exterior.coords[:-1]); f=E.triangulate_float64(p,np.array([len(p)],dtype=np.uint32)).reshape(-1,3); V.append(p);F.append(f+o);o+=len(p)
    p=np.vstack(V); F=np.vstack(F); y=hf(p[:,0],p[:,1]); emit(a,mat,np.stack([p[:,0],y,p[:,1]],1),F,np.array([0,1 if up else -1,0]))
def strip(a,mat,pts,lo,hi,n):
    """vertical wall strip through plan points with per-point lo/hi"""
    pts=np.asarray(pts,float); lo=np.asarray(lo,float); hi=np.asarray(hi,float); V=[];F=[]
    for i in range(len(pts)-1):
        if max(hi[i]-lo[i],hi[i+1]-lo[i+1])<.004: continue
        H=max(hi[i]-lo[i],hi[i+1]-lo[i+1]); k=max(1,int(round(H/1.2)))
        for q in range(k):
            y=[lo[i]+(hi[i]-lo[i])*q/k,lo[i+1]+(hi[i+1]-lo[i+1])*q/k,lo[i+1]+(hi[i+1]-lo[i+1])*(q+1)/k,lo[i]+(hi[i]-lo[i])*(q+1)/k]; b=len(V)
            V+=[[pts[i][0],y[0],pts[i][1]],[pts[i+1][0],y[1],pts[i+1][1]],[pts[i+1][0],y[2],pts[i+1][1]],[pts[i][0],y[3],pts[i][1]]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]
    if F: emit(a,mat,V,F,np.array([n[0],0,n[1]]))
def densify(p0,p1,step=.5):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); k=max(1,int(math.ceil(np.linalg.norm(p1-p0)/step))); return p0+(p1-p0)*np.linspace(0,1,k+1)[:,None]
EXT=[]  # volumes to union into caves: dict(kind, ...)
def arch_top(T,y0,s,w): return y0+(T-y0)*(.62+.38*np.sqrt(np.clip(1-(2*s/w-1)**2,0,1)))
for a in STONE:
    A=AREAS[a]; W=A['W']
    fcell=.25 if A.get('ramp') else 1.0
    sheet(a,A['floor'],lambda x,z:stone_floor(a,x,z),True,fcell)
    if A['shape']=='flat': sheet(a,A['ceil'],lambda x,z:stone_ceil(a,x,z),False,1.0)
    else: sheet(a,A['ceil'],lambda x,z:stone_ceil(a,x,z),False,.3)
    doors=[d for d in DOORS.values() if d['W'].distance(W)<.05]
    nb=[b for b in AREAS if b!=a and AREAS[b]['W'].distance(W)<.02]
    co=list(W.exterior.coords)
    for p0,p1 in zip(co,co[1:]):
        p0,p1=np.array(p0),np.array(p1); L=np.linalg.norm(p1-p0)
        if L<1e-6: continue
        t=(p1-p0)/L; n=np.array([-t[1],t[0]]); 
        if not W.contains(Point((p0+p1)/2+n*.01)): n=-n
        seg=LineString([p0,p1]); cuts={0.,L}; spans=[]
        for b in nb:
            g=seg.intersection(AREAS[b]['W'].buffer(.012))
            for q in getattr(g,'geoms',[g]):
                if q.geom_type=='LineString' and q.length>.05: s0,s1=sorted(((np.array(c)-p0)@t) for c in (q.coords[0],q.coords[-1])); s0=0 if s0<.02 else s0; s1=L if s1>L-.02 else s1; spans.append((s0,s1,'area',b))
        for d in doors:
            q=d['W'].exterior.coords; s=[(np.array(c)-p0)@t for c in q]; dist=min(abs((np.array(c)-p0)@n) for c in q); s0,s1=max(0,min(s)),min(L,max(s))
            if dist<.05 and s1-s0>.2 and s1-s0>.6*(max(s)-min(s)): spans.append((s0,s1,'door',d['id']))
        for x in spans: cuts|={x[0],x[1]}
        cuts=sorted(cuts)
        for s0,s1 in zip(cuts,cuts[1:]):
            if s1-s0<.004: continue
            m=(s0+s1)/2; sp=[x for x in spans if x[0]-1e-4<=m<=x[1]+1e-4]; q=densify(p0+t*s0,p0+t*s1,.18 if (sp or A['shape']!='flat') else .6); hi=stone_ceil(a,q[:,0]+n[0]*1e-4,q[:,1]+n[1]*1e-4); lo=stone_floor(a,q[:,0],q[:,1])
            if sp:
                x=sp[0]
                if x[2]=='door': top=np.full(len(q),A['y']+DOORS[x[3]]['h'])
                elif not is_cave(x[3]): 
                    b=x[3]; top=stone_ceil(b,q[:,0]-n[0]*.02,q[:,1]-n[1]*.02); f2=stone_floor(b,q[:,0],q[:,1]); strip(a,A['walls'],q,lo,np.maximum(lo,f2),n)
                else:
                    b=x[3]; w=x[1]-x[0]; Tt=min(hi.min(),AREAS[b]['y']+AREAS[b]['h']) if not AREAS[b].get('river') else hi.min(); 
                    if b=='a33': Tt=hi.min()
                    s=np.linalg.norm(q-(p0+t*x[0]),axis=1); top=arch_top(Tt,A['y'] if not A.get('ramp') else lo.min(),s,w) if Tt>1.2 else np.full(len(q),Tt)
                    if s0==x[0] or True: EXT.append(dict(c=(p0+t*(x[0]+x[1])/2),t=t,n=n.copy(),w=w,T=Tt,y0=float(lo.min()),arch=True,a=a,b=b))
                strip(a,A['walls'],q,np.minimum(top,hi),hi,n)
            else: strip(a,A['walls'],q,lo,hi,n)
    for p in A.get('pits',[]):
        r=sbox(*P(*p['rect'][:2]),*P(*p['rect'][2:])); q=np.array(r.exterior.coords); yb=A['y']-p['depth']
        for c0,c1 in zip(q,q[1:]):
            t=(c1-c0)/np.linalg.norm(c1-c0); n=np.array([-t[1],t[0]]); n=n if r.contains(Point((c0+c1)/2+n*.01)) else -n; d=densify(c0,c1,.5); strip(a,A['walls'],d,np.full(len(d),yb),np.full(len(d),A['y']),n)
        V=[[x,yb,z] for x,z in q[:4]]; emit(a,A['floor'],V,[[0,1,2],[0,2,3]],np.array([0,1,0]))
# jamb skirts seal the seam between a stone wall plane and the cave mesh behind it
_seen=set()
for e in EXT:
    k=(e['a'],e['b'],round(e['c'][0],2),round(e['c'][1],2))
    if k in _seen: continue
    _seen.add(k); s=np.linspace(0,e['w'],13); top=arch_top(e['T'],e['y0'],s,e['w']) if e['T']>1.2 else np.full(13,e['T']); prof=[(0,e['y0'])]+list(zip(s,top))+[(e['w'],e['y0'])]
    V=[];F=[]
    for (s0,y0_),(s1,y1_) in zip(prof,prof[1:]):
        b=len(V)
        for ss,yy,o_ in ((s0,y0_,.004),(s1,y1_,.004),(s1,y1_,-.22),(s0,y0_,-.22)):
            q=e['c']+e['t']*(ss-e['w']/2)+e['n']*o_; V.append([q[0],yy,q[1]])
        F+=[[b,b+1,b+2],[b,b+2,b+3]]
    V=np.array(V);F=np.array(F);cn=np.array([e['c'][0],e['y0']+e['T']*.3,e['c'][1]]); T=V[F]; want=cn-T.mean(1); emit(e['a'],AREAS[e['a']]['walls'],V,F,want)
# door reveals between stone rooms
for d in DOORS.values():
    x0,z0,x1,z1=d['W'].bounds; t=[a for a in AREAS if AREAS[a]['W'].distance(d['W'])<.05]
    if any(is_cave(a) for a in t):
        a=t[0]; ax=d['axis']; c=np.array([(x0+x1)/2,(z0+z1)/2]); EXT.append(dict(c=c,t=np.array([0,1.]) if ax=='x' else np.array([1.,0]),n=np.array([1.,0]) if ax=='x' else np.array([0,1.]),w=(z1-z0) if ax=='x' else (x1-x0),T=d['h'],y0=0.,arch=False,a=None,b=None,L=((x1-x0) if ax=='x' else (z1-z0))/2+.45)); d['areas']=t; continue
    a=t[0]; A=AREAS[a]; y=A['y']; h=y+d['h']; d['areas']=t; e=.012
    if d['axis']=='x': X0,X1=x0-e,x1+e; w=[([(X0,z0),(X1,z0)],(0,1)),([(X0,z1),(X1,z1)],(0,-1))]; fl=[[X0,y,z0],[X1,y,z0],[X1,y,z1],[X0,y,z1]]
    else: Z0,Z1=z0-e,z1+e; w=[([(x0,Z0),(x0,Z1)],(1,0)),([(x1,Z0),(x1,Z1)],(-1,0))]; fl=[[x0,y,Z0],[x1,y,Z0],[x1,y,Z1],[x0,y,Z1]]
    for p,n in w: strip(a,A['walls'],p,[y,y],[h,h],n)
    emit(a,A['floor'],fl,[[0,1,2],[0,2,3]],np.array([0,1,0])); emit(a,A['ceil'],(np.array(fl)+[0,d['h'],0]),[[0,1,2],[0,2,3]],np.array([0,-1,0]))
print('stone',round(time.time()-T0,1),flush=True)
# ------------------------------------------------------------------ caves by marching cubes over 2D fields
import cv2
G=.05; U=unary_union([AREAS[a]['W'].buffer(.002) for a in CAVE]); x0,z0,x1,z1=U.bounds; x0-=1.5;z0-=1.5;x1+=1.5;z1+=1.5; nx,nz=int((x1-x0)/G),int((z1-z0)/G)
def rast(poly,img,val):
    for g in getattr(poly,'geoms',[poly]):
        cv2.fillPoly(img,[np.round((np.array(r.coords)-[x0,z0])/G*16).astype(np.int32) for r in [g.exterior,*g.interiors]],val,shift=4)
mask=np.zeros((nz,nx),np.uint8); rast(U,mask,1)
Yf=np.zeros((nz,nx),np.float32); Hf=np.zeros((nz,nx),np.float32); AM=np.zeros((nz,nx),np.float32); VD=np.zeros((nz,nx),np.float32); lab=np.full((nz,nx),-1,np.int32)
gx=x0+(np.arange(nx)+.5)*G; gz=z0+(np.arange(nz)+.5)*G; XX,ZZ=np.meshgrid(gx,gz)
for i,a in enumerate(CAVE):
    A=AREAS[a]; m=np.zeros((nz,nx),np.uint8); rast(A['W'].buffer(.002),m,1); m=m>0; lab[m]=i
    y=np.full((nz,nx),A['y'],np.float32); top=np.full((nz,nx),A['h'] if A.get('h_abs') else A['y']+A['h'],np.float32)
    if A.get('h_ends'): e=A['h_ends']; xs=[P(q,0)[0] for q in e['x_px']]; t=np.clip((XX-xs[0])/(xs[1]-xs[0]),0,1); t=t*t*(3-2*t); top=(e['h'][0]+(e['h'][1]-e['h'][0])*t).astype(np.float32)
    if A.get('bay'):
        r=np.ones((nz,nx),np.uint8); rast(AREAS[A['bay']]['W'],r,0); d=cv2.distanceTransform(r,cv2.DIST_L2,5)*G; t=np.clip(d/2.3,0,1); y=(-2.0+2.0*(t*(2-t))).astype(np.float32)
    if a=='riverE': f=XX>P(A['fall_x'],0)[0]; y[f]=-12; 
    Yf[m]=y[m]; Hf[m]=top[m]; AM[m]={'root_wall':.075,'earth_wall':.06}.get(A['walls'],.16 if A['h']>2 or A.get('river') else .05)
    VD[m]=np.clip(A['h']*.55 if not A.get('river') else 2.2,.55,2.6)
idx=nd.distance_transform_edt(mask==0,return_distances=False,return_indices=True)
def spread(f): return f[idx[0],idx[1]]
lab=spread(lab); 
def blur(f,s): return cv2.GaussianBlur(spread(f),(0,0),s/G)
fallm=XX>P(WD.A[[a['id'] for a in WD.A].index('riverE')]['fall_x'],0)[0]
Y0=blur(Yf,.22); H0=blur(Hf,.4); AM=blur(AM,.3); VD=blur(VD,.4)
sd=(cv2.distanceTransform(mask,cv2.DIST_L2,5)-cv2.distanceTransform(1-mask,cv2.DIST_L2,5))*G; sd=cv2.GaussianBlur(sd,(0,0),.09/G)
def samp(f,x,z): return nd.map_coordinates(f,[(z-z0)/G-.5,(x-x0)/G-.5],order=1,mode='nearest')
shx,shz=P(*WD.SHAFT['px']); 
def phi(p):
    x,y,z=p.T; d=samp(sd,x,z); f=samp(Y0,x,z); h=samp(H0,x,z); am=samp(AM,x,z); vd=samp(VD,x,z)
    t=np.clip(d/vd,0,1); c=f+(h-f)*(.5+.5*np.sqrt(np.clip(1-(1-t)**2,0,1)))
    q=smax(smax(-d,y-c,.28),f-y,.16)
    n=fbm(p*np.array([1.25,1.25,1.25]),4); big=noise3(p*.45+9); w=np.clip((y-f-.1)/.5,.12,1); q=q+am*w*(n*1.5+big*1.1)
    r=np.hypot(x-shx,z-shz)-(WD.SHAFT['r']+.06*noise3(p*2.2)); q=smin(q,smax(r,1.5-y,.1),.35)
    for e in EXT:
        s=(x-e['c'][0])*e['t'][0]+(z-e['c'][1])*e['t'][1]; u=(x-e['c'][0])*e['n'][0]+(z-e['c'][1])*e['n'][1]; L=e.get('L',.5); near=(np.abs(s)<e['w'])&(np.abs(u)<L+.8)
        if not near.any(): continue
        s=s[near];uu=u[near];yy=y[near]; T=arch_top(e['T'],e['y0'],s+e['w']/2,e['w']) if e['arch'] else np.full(len(s),e['T'])
        b=np.maximum.reduce([np.abs(s)-e['w']/2-.03,yy-T-.04,e['y0']-.02-yy,np.abs(uu)-L]); q[near]=np.minimum(q[near],b)
    return q
from skimage.measure import marching_cubes
R=.15; Vs=[];Fs=[];o=0; TILE=6.0
nxT,nzT=int(math.ceil((x1-x0)/TILE)),int(math.ceil((z1-z0)/TILE)); n=int(round(TILE/R))
for i in range(nxT):
    for j in range(nzT):
        bx,bz=x0+i*TILE,z0+j*TILE; i0,i1=int((bx-x0-.8)/G),int((bx-x0+TILE+.8)/G); j0,j1=int((bz-z0-.8)/G),int((bz-z0+TILE+.8)/G); sl=(slice(max(0,j0),j1),slice(max(0,i0),i1))
        if mask[sl].size==0 or not mask[sl].any(): continue
        ylo=min(Y0[sl].min(),0)-.6; yhi=H0[sl].max()+.8
        if bx-1<shx<bx+TILE+1 and bz-1<shz<bz+TILE+1: yhi=7
        k0=math.floor(ylo/R);k1=math.ceil(yhi/R); X,Yy,Z=np.meshgrid(bx+np.arange(n+1)*R,np.arange(k0,k1+1)*R,bz+np.arange(n+1)*R,indexing='ij'); g=np.stack([X.ravel(),Yy.ravel(),Z.ravel()],1)
        f=np.concatenate([phi(c) for c in np.array_split(g,max(1,len(g)//300000))]).reshape(X.shape)
        if f.min()>0 or f.max()<0: continue
        V,F,_,_=marching_cubes(f,0,spacing=(R,)*3); V=V+[bx,k0*R,bz]; Vs.append(V);Fs.append(F+o);o+=len(V)
V=np.vstack(Vs);F=np.vstack(Fs); print('mc',len(F),round(time.time()-T0,1),flush=True)
key=np.round(V*2000).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); V=V[fi];F=inv.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
import fast_simplification as fs
V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=.62,agg=3); V=V.astype(float)
T=V[F]; c=T.mean(1); nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
g0=phi(c+nn*.04); g1=phi(c-nn*.04)
if np.mean(g0>g1)>.5: F=F[:,::-1]; nn=-nn       # normals must point into the open space (phi decreasing)
# remove caps inside stone rooms, shaft top
SU=unary_union([AREAS[a]['W'] for a in STONE]).buffer(-.02); import shapely
ins=shapely.contains_xy(SU,c[:,0],c[:,2]); keep=~ins&((c[:,1]<WD.SHAFT['top'])|(np.hypot(c[:,0]-shx,c[:,2]-shz)>3)); 
# but the river passes under nothing; keep only parts near caves
F=F[keep];c=c[keep];nn=nn[keep]
li=samp(lab.astype(np.float32),c[:,0],c[:,2]); li=lab[np.clip(((c[:,2]-z0)/G).astype(int),0,nz-1),np.clip(((c[:,0]-x0)/G).astype(int),0,nx-1)]
ff=samp(Y0,c[:,0],c[:,2])
for i,a in enumerate(CAVE):
    A=AREAS[a]; m=li==i; fl=(nn[:,1]>.55)&((c[:,1]<ff+.55)); ce=(nn[:,1]<-.45)&~fl
    for mm,mat in ((m&fl,A['floor']),(m&ce,A['ceil']),(m&~fl&~ce,A['walls'])):
        if mm.any(): f=F[mm]; u,inv=np.unique(f,return_inverse=True); out[a].append((mat,V[u],inv.reshape(-1,3)))
# ------------------------------------------------------------------ uv + merge per material
res={}
for a,ps in out.items():
    m=Mesh()
    for mat,v,f in ps: m.add(mat,v,f,np.zeros((len(v),2)))
    m=m.boxuv(); res[a]=[(k,*m.parts[k]) for k in m.parts]
os.makedirs(BUILD,exist_ok=True); np.savez(os.path.join(BUILD,'shell.npz'),shell=np.array(res,dtype=object))
print('tris',{z:sum(len(f) for a in res if AREAS[a]['zone']==z for _,_,f,_ in res[a]) for z in dict.fromkeys(A['zone'] for A in AREAS.values())},'time',round(time.time()-T0,1))
