"""Shared joinery / cloth / glass helpers for furniture.py, kitchen.py, books_light.py (not a prop file)"""
from holelib import *
from holelib.mesh import _matcache
GRAIN={'wood_plank','wood_dark','wood_rough','wood_fancy','wood_door','wood_grey','wood_painted_floral'}   # box() runs grain along u
def R(seed): return np.random.default_rng(abs(int(seed)*7919+17))
def shift(m,du=0.,dv=0.): o=m.copy(); o.parts={k:(v,f,u+np.array([du,dv])) for k,(v,f,u) in o.parts.items()}; return o
def rs(m,r): return shift(m,r.uniform(0,1),r.uniform(0,1))
def grain(m): o=m.copy(); o.parts={k:(v,f,(u[:,::-1].copy() if k in GRAIN else u)) for k,(v,f,u) in o.parts.items()}; return o
_lathe,_tube=lathe,tube
def _trueu(m,mat,C,arc=360):
    """small round things: the kit wraps a whole tile round them, which squashes the texture. Use true scale, mirrored at the back so there is no seam"""
    t=tile(mat)
    if arc<360: k=C*arc/360/t; f=lambda u:u*k
    elif C/t<.8: f=lambda u:(1-np.abs(2*u-1))*C/2/t
    else: return m
    v,F,u=m.parts[mat]; u=u.copy(); u[:,0]=f(u[:,0]); m.parts[mat]=(v,F,u); return m
def lathe(mat,profile,seg=12,cap=True,arc=360,uv_rep=None):
    m=_lathe(mat,profile,seg,cap,arc,1 if uv_rep is None and (arc<360 or 2*math.pi*max(p[0] for p in profile)/tile(mat)<.8) else uv_rep); return m if uv_rep is not None or mat not in m.parts else _trueu(m,mat,2*math.pi*max(p[0] for p in profile),arc)
def tube(mat,path,r,seg=8,cap=True,uv_rep=None,flat=1.0):
    if uv_rep is not None or isfit(mat): return _tube(mat,path,r,seg,cap,uv_rep,flat)
    C=2*math.pi*float(np.max(r)); m=_tube(mat,path,r,seg,False,1 if C/tile(mat)<.8 else None,flat); m=_trueu(m,mat,C)
    if cap:
        c=_tube(mat,path,r,seg,True,1,flat); n=len(path)*(seg+1); v,F,u=c.parts[mat]; k=(F>=n).all(1); q=F[k]-n
        if len(q): m.add(mat,v[n:],q,u[n:])
    return m
def turned(mat,prof,seg=10,**k):
    """lathe in wood: grain runs along the axis, flat discs (seats, table tops, end faces) get straight planar grain"""
    m=grain(lathe(mat,prof,seg,**k)); t=tile(mat); v,F,u=m.parts[mat]; T=v[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fl=np.abs(n[:,1])>.93*np.linalg.norm(n,axis=1)
    if not fl.any(): return m
    o=Mesh(); o.add(mat,v,F[~fl],u); P=T[fl].reshape(-1,3); return o.add(mat,P,np.arange(len(P)).reshape(-1,3),P[:,[0,2]]/t+.31)
def limb(mat,path,r,seg=8,**k): return grain(tube(mat,path,r,seg,**k))
def cell(m,c,n=4,rows=None,pad=.0):
    """squeeze 0..1 uvs into atlas cell c (0 = top-left) of an n x rows sheet"""
    rows=rows or n; x=c%n; y=rows-1-c//n; s=1-2*pad
    o=m.copy(); o.parts={k:(v,f,np.stack([(x+pad+np.clip(u[:,0],0,1)*s)/n,(y+pad+np.clip(u[:,1],0,1)*s)/rows],1)) for k,(v,f,u) in o.parts.items()}; return o
def isfit(mat): d=_matcache().get(mat,{}); return 'aspect' in d and d.get('tile',1)==1
def orient(m):
    """make a closed mesh face outwards"""
    v=0
    for V,F,_ in m.parts.values(): a=V[F]; v+=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
    return m.flip() if v<0 else m
def rrect(w,d,b):
    x,z=w/2,d/2; b=min(b,x*.98,z*.98)
    if b<=.0013: return [(-x,-z),(x,-z),(x,z),(-x,z)]
    return [(-x+b,-z),(x-b,-z),(x,-z+b),(x,z-b),(x-b,z),(-x+b,z),(-x,z-b),(-x,-z+b)]
def ngon(r,n,sy=1.,ph=0): return [(r*math.cos(2*math.pi*i/n+ph),r*sy*math.sin(2*math.pi*i/n+ph)) for i in range(n)]
def sweep(mat,path,sec,scale=1.,up=(0,0,1),cap=True,twist=None):
    """sweep a closed 2D section along a path. sec (a,b): b follows `up`, a is sideways. scale: number | per point | per point (sa,sb)"""
    P=np.asarray(path,float); n=len(P); S=np.asarray(sec,float); k=len(S); t=tile(mat)
    sc=np.asarray(scale,float); sc=np.full((n,2),float(sc)) if sc.ndim==0 else np.stack([sc,sc],1) if sc.ndim==1 else sc
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; U=np.asarray(up,float); B=U-T*(T@U)[:,None]
    bad=np.linalg.norm(B,axis=1)<.05
    if bad.any(): B[bad]=np.cross(T[bad],[1,0,0.01])
    B/=np.linalg.norm(B,axis=1)[:,None]; A=np.cross(T,B)
    if twist is not None: q=np.radians(np.asarray(twist,float))[:,None]; A,B=A*np.cos(q)+B*np.sin(q),B*np.cos(q)-A*np.sin(q)
    S2=np.vstack([S,S[:1]]); V=P[:,None]+A[:,None]*(S2[None,:,0:1]*sc[:,None,0:1])+B[:,None]*(S2[None,:,1:2]*sc[:,None,1:2])
    per=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(S2,axis=0),axis=1))]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    UV=np.stack([np.repeat(per[None]/t,n,0),np.repeat(L[:,None]/t,k+1,1)],-1).reshape(-1,2); F=[];w=k+1
    for i in range(n-1):
        for j in range(k): a,b,c,d=i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j; F+=[[a,b,c],[a,c,d]]
    m=Mesh().add(mat,V.reshape(-1,3),F,UV)
    if cap:
        for e,sg in ((0,-1),(n-1,1)):
            if sc[e].min()<1e-4: continue
            f=[[0,j,j+1] for j in range(1,k-1)]; f=[x[::-1] for x in f] if sg<0 else f
            m.add(mat,V[e,:k],f,S*sc[e]/t)
    return grain(orient(m))
def beam(mat,a,b,w,d,bev=.006,up=(0,0,1),taper=1.,bow=0.,n=2,seed=None):
    """rounded-edge wooden bar from a to b, optional taper and bow (m, along `up`)"""
    a=np.asarray(a,float);b=np.asarray(b,float); q=np.linspace(0,1,n)[:,None]; P=a+(b-a)*q; P=P+np.asarray(up,float)*bow*4*(q*(1-q))
    m=sweep(mat,P,rrect(w,d,bev),1+(taper-1)*q[:,0],up); return rs(m,R(seed)) if seed is not None else m
def plank(mat,w,h,d,r,bev=.006,rough=.004):
    """hand-cut board: box with bevel, small out-of-square, own piece of the texture"""
    m=box(mat,w,h,d,bev if bev>.0021 else 0); a=r.normal(0,rough,(3,3))
    def f(v): q=v/np.array([max(w,.1)/2,max(h,.1),max(d,.1)/2]); return v+np.stack([q[:,1]*a[0,0]+q[:,2]*a[0,1],q[:,0]*a[1,0]*.6+q[:,2]*a[1,1]*.6,q[:,0]*a[2,0]+q[:,1]*a[2,1]],1)
    return rs(m.map(f),r)
def board(mat,w,d,h,r,wob=.006,seg=5,bev=.006,sag=0.):
    """horizontal board running along x with wavy long edges and a sagging middle, base y=0"""
    x=np.linspace(-w/2,w/2,seg+1); P=np.stack([x,h/2-sag*(1-(2*x/w)**2)+r.normal(0,wob*.25,seg+1),r.normal(0,wob*.4,seg+1)],1)
    s=np.stack([1+r.normal(0,wob/d*1.2,seg+1),1+r.normal(0,.06,seg+1)],1); return rs(sweep(mat,P,rrect(d,h,bev),s,up=(0,1,0)),r)
def sheet(mat,P,thick=.01,uv=None,rim=True,back=True,backmat=None):
    """cloth from a grid of points P[j,i,3] (i along u, j along v; front = u x v). Closed two-sided slab when back=True"""
    P=np.asarray(P,float); nj,ni=P.shape[:2]; t=tile(mat)
    if uv is None:
        du=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0))])/t; dv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))])/t
    elif uv=='fit': du=np.linspace(0,1,ni); dv=np.linspace(0,1,nj)
    else: du,dv=uv
    UV=np.stack(np.meshgrid(du,dv),-1).reshape(-1,2); F=[]
    for j in range(nj-1):
        for i in range(ni-1):
            k=j*ni+i
            F+=[[k,k+1,k+ni+1],[k,k+ni+1,k+ni]] if (i+j)%2 else [[k,k+1,k+ni],[k+1,k+ni+1,k+ni]]
    F=np.array(F); V=P.reshape(-1,3); m=Mesh().add(mat,V,F,UV)
    if back:
        gu=np.gradient(P,axis=1); gv=np.gradient(P,axis=0); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9
        B=(P-N*thick).reshape(-1,3); bm=backmat or mat; m.add(bm,B,F[:,::-1],UV*t/tile(bm))
    elif rim=='hem':
        gu=np.gradient(P,axis=1); gv=np.gradient(P,axis=0); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; B=(P-N*thick).reshape(-1,3)
    if back or rim=='hem':
        if rim:
            loop=[*range(ni),*[j*ni+ni-1 for j in range(1,nj)],*[(nj-1)*ni+i for i in range(ni-2,-1,-1)],*[j*ni for j in range(nj-2,-1,-1)]]
            L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(V[loop],axis=0),axis=1))])/t; n=len(loop); VV=np.vstack([V[loop],B[loop]]); FF=[]
            for i in range(n-1): FF+=[[i,i+n,i+1],[i+1,i+n,i+n+1]]
            m.add(mat,VV,FF,np.vstack([np.stack([L,L*0],1),np.stack([L,L*0+thick/t],1)]))
    return m
def pad(mat,W,H,T,bulge=.03,nu=6,nv=6,edge=.10,shape=None,buttons=None,backflat=False,pw=5):
    """upholstered/inflated closed panel in the xy plane, thickness along z. base at y=0. shape(u,v,x,y,z)->xyz warps it"""
    def samp(n):
        q=np.linspace(-1,1,n-1) if n>3 else np.linspace(-1,1,n+1)
        if n>3: q=np.concatenate([[-1],q[:1]+edge,q[1:-1],q[-1:]-edge,[1]])
        return q
    u=samp(nu);v=samp(nv);U,Vv=np.meshgrid(u,v); rd=lambda q:np.sqrt(np.clip(1-np.abs(q)**pw,0,1)); z=T/2*rd(U)*rd(Vv); bz=bulge*(1-U**2)*(1-Vv**2)
    m=Mesh(); t=tile(mat); x=U*W/2; y=(Vv+1)*H/2
    for s in (1,-1):
        zz=s*(z+(0 if (s<0 and backflat) else bz))
        if buttons is not None and s>0: zz=zz+buttons(U,Vv)
        X,Y,Z=(x,y,zz) if shape is None else shape(U,Vv,x,y,zz)
        G=np.stack([X,Y,Z],-1).reshape(-1,3); F=[];n=len(u)
        for j in range(len(v)-1):
            for i in range(n-1):
                k=j*n+i; F+=[[k,k+1,k+n+1],[k,k+n+1,k+n]] if (i<n//2)==(j<(len(v)-1)//2+.1) else [[k,k+1,k+n],[k+1,k+n+1,k+n]]
        F=np.array(F); m.add(mat,G,F if s>0 else F[:,::-1],np.stack([x.ravel()/t,y.ravel()/t],1))
    return orient(m)
def cushion(mat,w,h,d,seed=0,n=5,puff=1.0):
    """pillow lying on y=0: pinched corners, dents"""
    r=R(seed); a=r.uniform(-1,1,4)
    def sh(U,V,x,y,z): 
        pinch=1-.10*(U**2)*(V**2)*1.6-.05*((1-U**2)*np.abs(V)**3+(1-V**2)*np.abs(U)**3); q=(1+.18*a[0]*U+.18*a[1]*V-.25*np.exp(-((U-a[2]*.4)**2+(V-a[3]*.4)**2)*4)); return x*pinch,(y-d/2)*pinch,z*q
    m=pad(mat,w,d,h*.35,h*.42*puff,n,n,.12,sh).rot(-90,0,0); lo,hi=m.bounds(); return m.move(0,-lo[1],0)
def nail(mat,r=.006,h=.003): return lathe(mat,[(r,0),(r*.7,h*.8),(0,h)],5)
def bolt(mat,x,y,z,r=.007,face='z',h=None):
    m=nail(mat,r,h or r*.55); m={'z':m.rot(90),'x':m.rot(0,0,-90),'-x':m.rot(0,0,90),'-z':m.rot(-90),'y':m}[face]; return m.move(x,y,z)
def ring(mat,R_,r,n=12,m=5,arc=360,start=0,axis='z'):
    a=np.radians(np.linspace(start,start+arc,n+1)); c,s=np.cos(a)*R_,np.sin(a)*R_; o=a*0
    P={'z':(c,s,o),'y':(c,o,s),'x':(o,c,s)}[axis]; return tube(mat,np.stack(P,1),r,m,cap=arc<360)
def strap(mat,w,h,t=.004,r=.0,holes=2):
    """forged iron strap in the xy plane (w along x) ending in a leaf point, nails included"""
    b=h/2; p=[(0,-b),(w*.72,-b*.8),(w*.80,-b*1.5),(w*.90,-b*1.1),(w,0),(w*.90,b*1.1),(w*.80,b*1.5),(w*.72,b*.8),(0,b)]
    m=prism(mat,p,t).rot(90,0,0).move(0,0,0); lo,hi=m.bounds(); m=m.move(0,0,-lo[2]); return m+join([bolt(mat,w*q,0,t,h*.17) for q in np.linspace(.12,.84,holes)])
def moulding(mat,w,h,prof,seg=1):
    """mitred frame around a w x h opening in the xy plane, centred. prof=[(outward,z)...] from the inner lip to the wall side"""
    m=Mesh(); t=tile(mat); pr=np.asarray(prof,float); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pr,axis=0).T))])
    C=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for s in range(4):
        a,b=C[s],C[(s+1)%4]; V=[];U=[];F=[]
        for (o,z),l in zip(pr,L):
            for c in (a,b): x,y=c[0]*(w/2+o),c[1]*(h/2+o); V.append((x,y,z)); U.append(((x if s%2==0 else y)/t+s*.37,l/t+s*.21))
        for i in range(len(pr)-1): k=2*i; F+=[[k,k+2,k+3],[k,k+3,k+1]]
        m.add(mat,V,F,U)
    return m
def star_folds(th,n,ph,sharp=.6):
    """fold wave -1..1 with soft crests and tight valleys"""
    s=np.sin(n*th+ph); return np.sign(s)*np.abs(s)**(1-.35*sharp)*(1-.25*sharp)+.25*sharp*np.sin(2*n*th+ph*1.7)
def drape(mat,w,d,h,over=.3,seed=0,nx=9,nz=9,r=.05,amp=.03,top=None,overz=None,thick=.012,rumple=.012,sides=(1,1,1,1),back=False,rows=None,lift=0.):
    """blanket laid over a box w x d whose top is at y=h, hanging `over` down the sides (+x,-x,+z,-z flags), closed two-sided mesh"""
    q=R(seed); oz=over if overz is None else overz; ph=q.uniform(0,6.28,6)
    def axis(n,half,o,lo,hi):
        a=[]; 
        if lo: a+=list(np.linspace(-half-o,-half-r*.6,3)[:-1])
        a+=list(np.linspace(-half+(0 if lo else .0),half,n))
        if hi: a+=list(np.linspace(half+r*.6,half+o,3)[1:])
        return np.array(a)
    sx=axis(nx,w/2,over,sides[1],sides[0]); sz=axis(nz,d/2,oz,sides[3],sides[2])[::-1]
    if rows: sz=sz[rows[0]:rows[1]]
    h+=lift; w0=w; d0=d
    X,Z=np.meshgrid(sx,sz); cx=np.clip(X,-w/2,w/2); cz=np.clip(Z,-d/2,d/2); ex,ez=X-cx,Z-cz; D0=np.hypot(ex,ez); nxv,nzv=ex/(D0+1e-9),ez/(D0+1e-9); D=np.minimum(D0,np.maximum(np.abs(ex),np.abs(ez))*1.06)
    s=np.where(np.abs(ex)>np.abs(ez),Z,X); lim=r*math.pi/2; ang=np.minimum(D/r,math.pi/2); out=(r+lift)*np.sin(ang); dn=r*(1-np.cos(ang))+np.maximum(D-lim,0)
    fold=amp*(np.sin(s*17+ph[0])+.6*np.sin(s*29+ph[1]))*np.clip(D/max(over,.01),0,1)**.8+.012*(D>0); hem=.02*np.sin(s*6+ph[2])*(D>lim)
    y=h-dn+hem; pt=np.stack([X.ravel()*5,Z.ravel()*5,X.ravel()*0+seed],1)
    y=y+(rumple*fbm(pt,3)*2.2+rumple*.8*ridge(pt*[.8,2.2,1]+9,2)).reshape(X.shape)*(D<=lim)
    if top is not None: y=y+top(cx,cz)*np.clip(1-D/.12,0,1)
    return sheet(mat,np.stack([cx+nxv*(out+fold),np.maximum(y,.01),cz+nzv*(out+fold)],-1),thick,back=back,rim='hem')
def garment(mat,prof,seed=0,folds=8,seg=30,flat=.5,depth=.35,lining=None,slit=True,close=True):
    """hanging cloak body: prof=[(y,rx,foldamount)] top->bottom. Real pleats, open front slit, dark inside, wall side flattened (back at z=0)"""
    q=R(seed); th=np.linspace(-math.pi,math.pi,seg+1); ph=q.uniform(0,6.28); jit=q.normal(0,.06,(seg+1)); jit[-1]=jit[0]; Y=[];rows=[]
    for i,(y,rx,fa) in enumerate(prof):
        w=star_folds(th+.10*np.sin(2*th+i*.35),folds,ph)*fa*depth*.5; r=1+w+jit*fa
        if slit: r=r*(1-.45*fa*np.exp(-(th/.16)**2))
        x=rx*r*np.sin(th); z=rx*flat*r*np.cos(th)+rx*flat*.8; z=np.maximum(z,.004+.004*np.cos(th*5)); rows.append(np.stack([x+.012*np.sin(y*7+ph)*fa,np.full_like(x,y)+(.012*np.sin(3*th+ph)*fa if i==len(prof)-1 else 0),z],-1))
    P=np.array(rows)[::-1]; m=sheet(mat,P,back=False)
    if close:
        c=P[0]; ce=c.mean(0); inner=np.array([ce+(c-ce)*[.55,1,.55]+[0,.16,0],ce+(c-ce)*[.9,1,.9]+[0,.004,0],c]); m+=sheet(lining or mat,inner,back=False)
        e=ce+[0,.16,0]; rg=inner[0]; n=len(rg); m.add(lining or mat,np.vstack([e,rg]),[[0,i+2,i+1] for i in range(n-1)],np.zeros((n+1,2)))
    return m
def lump(mat,rx,ry,rz,seg=8,rings=6,seed=0,rough=.08,freq=3.):
    """irregular ball standing on y=0"""
    a=np.linspace(-math.pi/2,math.pi/2,rings+1); m=lathe(mat,[(max(0,math.cos(q)),1+math.sin(q)) for q in a],seg)
    o=seed*5.17; m=m.move(0,-1,0).map(lambda v:v*(1+rough*noise3(v*freq*.5+o)[:,None])); return m.scale(rx,ry,rz).move(0,ry,0)
def heap(fn,n,rx,rz,h,seed,**k):
    """pile n copies of fn(i,r)->Mesh into a mound"""
    q=R(seed); o=Mesh()
    for i in range(n): a=q.uniform(0,6.28); d=math.sqrt(q.uniform(0,1)); o+=fn(i,q).move(rx*d*math.cos(a),h*(1-d*d)*q.uniform(.5,1),rz*d*math.sin(a))
    return o
def cut(mat,pts,t,bev=.004,holes=(),vert=False):
    """board sawn to an outline, upright in the xy plane, thickness t centred on z=0, eased edges. pts [(x,y)...]"""
    import mapbox_earcut as E
    tl=tile(mat); rings=[]
    for k,q in enumerate([pts,*holes]):
        q=np.asarray(q,float); a=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
        if (a<0)==(k==0): q=q[::-1]
        rings.append(q)
    ins=[]
    for q in rings:
        e0=q-np.roll(q,1,0); e1=np.roll(q,-1,0)-q; e0/=np.linalg.norm(e0,axis=1)[:,None]+1e-9; e1/=np.linalg.norm(e1,axis=1)[:,None]+1e-9
        n=np.stack([-(e0+e1)[:,1],(e0+e1)[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; ins.append(q+n*bev)
    A=np.vstack(ins); ends=np.cumsum([len(q) for q in rings]).astype(np.uint32); f=E.triangulate_float64(A,ends).reshape(-1,3).astype(int); T=A[f]; b=T[:,1]-T[:,0];c=T[:,2]-T[:,0]; neg=(b[:,0]*c[:,1]-b[:,1]*c[:,0])<0; f[neg]=f[neg][:,::-1]
    m=Mesh(); UV=A/tl; UV=UV[:,::-1] if vert else UV
    m.add(mat,np.column_stack([A,np.full(len(A),t/2)]),f,UV); m.add(mat,np.column_stack([A,np.full(len(A),-t/2)]),f[:,::-1],UV)
    for q,i in zip(rings,ins):
        n=len(q); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([q,q[:1]]),axis=0),axis=1))])/tl; lay=[(i,-t/2,0),(q,-t/2+bev,bev*1.4),(q,t/2-bev,t-bev),(i,t/2,t+bev*.8)] if bev>0 else [(q,-t/2,0),(q,t/2,t)]
        V=[];U=[];F=[];w=n+1
        for r_,z,vv in lay:
            V.append(np.column_stack([np.vstack([r_,r_[:1]]),np.full(w,z)])); U.append(np.stack([L,np.full(w,vv/tl)],1))
        for a in range(len(lay)-1):
            for j in range(n): k=a*w+j; F+=[[k,k+1,k+w+1],[k,k+w+1,k+w]]
        m.add(mat,np.vstack(V),F,np.vstack(U))
    return m
def arcpts(cx,cy,r,a0,a1,n=6,ry=None): return [(cx+r*math.cos(math.radians(a)),cy+(ry or r)*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def mirrorpts(p): 
    """right half outline (x>=0, from bottom to top) -> full closed outline"""
    return list(p)+[(-x,y) for x,y in reversed(p) if abs(x)>1e-6]
SPINES=[(i/24+.002,(i+1)/24-.002) for i in range(24)]
def shelf_book(t,h,d,r,lod=0):
    """book standing on y=0, thickness t along x (centred), spine facing +z at z=0, body to -z. about 14-24 tris"""
    m=Mesh(); u0,u1=SPINES[r.integers(len(SPINES))]; c=int(r.integers(16)); b=min(.012,t*.22); x=t/2; k=.004
    xs=[-x,-x*.55,x*.55,x] if lod==0 else [-x,0,x]; zs=[-b,0,0,-b] if lod==0 else [-b,0,-b]; n=len(xs); us=np.linspace(u0,u1,n)
    m.add('book_spines',[(a,y,z) for y in (0,h) for a,z in zip(xs,zs)],[f for i in range(n-1) for f in ([i,i+1,i+n+1],[i,i+n+1,i+n])],[(a,v) for v in (.01,.99) for a in us])
    cx,cy=c%4,3-c//4; cu=lambda a,v:((cx+.04+.92*a)/4,(cy+.04+.92*v)/4)
    m.add('book_covers',[(x,0,-b),(x,0,-d),(x,h,-d),(x,h,-b)],[[0,1,2],[0,2,3]],[cu(0,0),cu(1,0),cu(1,1),cu(0,1)])
    m.add('book_covers',[(-x,0,-d),(-x,0,-b),(-x,h,-b),(-x,h,-d)],[[0,1,2],[0,2,3]],[cu(1,0),cu(0,0),cu(0,1),cu(1,1)])
    q=.3; yy=h-(k if lod==0 else .001); m.add('book_edges',[(-x,yy,-b),(x,yy,-b),(x,yy,-d+.004),(-x,yy,-d+.004)],[[0,1,2],[0,2,3]],[(0,0),(0,t/q),(d/q,t/q),(d/q,0)])
    return m
def book_row(w,h,d,seed=0,fill=.92,lean=True,lod=1,hmin=.6):
    """shelf-load of old books from x=-w/2 to w/2, tallest h, with leaners, gaps and lying stacks. spines at z=d/2-ish"""
    r=R(seed); m=Mesh(); x=-w/2+.004; end=w/2-.004
    while x<end-.02:
        k=r.random()
        if k>fill and x>-w/2+.03: x+=r.uniform(.03,.12); continue
        if k<.07 and end-x>.30 and h>.18:   # lying stack
            y=0; L=r.uniform(.2,.26); n=int(r.integers(2,5))
            for i in range(n):
                t=r.uniform(.022,.05); 
                if y+t>h*.85: break
                b=shelf_book(t,L*r.uniform(.85,1),d*r.uniform(.6,.8),r,lod).rot(0,0,90).move(L/2,t/2+0,0)
                m+=b.rot(0,r.normal(0,5),0).move(x+L/2,y,d/2-r.uniform(.01,.05)); y+=t
            x+=L+.02; continue
        t=min(r.choice([.018,.026,.034,.045,.06],p=[.2,.3,.25,.17,.08])*r.uniform(.9,1.15),end-x); hh=h*r.uniform(hmin,.97); dd=min(d*.96,d*r.uniform(.7,.95))
        if t<.012: break
        b=shelf_book(t,hh,dd,r,lod)
        if lean and r.random()<.10 and x+hh*.3+t<end: a=r.uniform(6,14); b=b.move(-t/2,0,0).rot(0,0,a).move(t+hh*math.sin(math.radians(a)),0,0).move(-t/2,0,0); adv=t+hh*math.sin(math.radians(a))*1.02
        else: b=b.rot(0,0,r.normal(0,.5)); adv=t+.001
        m+=b.move(x+t/2,0,d/2-r.uniform(0,.035)-(d-dd)*0); x+=adv
    return m
def disc(mat,r,y,seg=12,dome=0.): return lathe(mat,[(r,y),(r*.6,y+dome*.8),(0,y+dome)] if dome else [(r,y),(0,y)],seg)
