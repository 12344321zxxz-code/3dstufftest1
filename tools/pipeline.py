"""python3 tools/pipeline.py build <zone|all> | bake <zone|all> [spp] [texels/m] | world | props | probes
build: runs tools/zones/<zone>.py -> build/zone_<zone>.pkl     bake: Cycles light bake -> assets/zones/*"""
import sys,os,pickle,gzip,json,time,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from holelib import *; from holelib.world import *
ZONES=['forest','roots','burrow','wizard','trogs','halls','ogre','jungle','cavern','lizards','gnomes']
LS=16.0        # watts in zone files -> Blender watts
OUT=os.path.join(ROOT,'assets','zones')
def mesh_groups(z):
    """-> shell {(area,mat):(V,F,UV)} , static {(area,mat):(V,F,UV)}"""
    sh={};st={}
    def add(d,k,v,f,u):
        if k in d: a,b,c=d[k]; d[k]=(np.vstack([a,v]),np.vstack([b,f+len(a)]),np.vstack([c,u]))
        else: d[k]=(v,f,u)
    S=shell()
    for a in z['ids']:
        if a in z['hide']: continue
        for m,v,f,u in S[a]:
            m2=z['matswap'].get((a,m),m)
            if m2!=m: u=u*tile(m)/tile(m2)
            add(sh,(a,m2),v,f,u)
    for a,me in z['shells']:
        for m,(v,f,u) in me.parts.items(): add(sh,(a,m),v,f,u)
    for s in z['statics']:
        for m,(v,f,u) in s['mesh'].parts.items(): add(st,(s['area'],m),v,f,u)
    return sh,st
def build(name):
    t=time.time(); z=build_zone(name); d=dict(name=name,ids=z.ids or [name],statics=z.statics,props=z.props,lights=z.lights,fx=z.fx_,sounds=z.sounds,triggers=z.triggers,boxes=z.boxes,cyls=z.cyls,shells=z.shells,matswap=z.matswap,hide=z.hide,moods=z.moods)
    pickle.dump(d,open(f'{BUILD}/zone_{name}.pkl','wb')); n=sum(s['mesh'].tris() for s in d['statics']); print(f"{name}: static tris {n}, statics {len(d['statics'])}, props {len(d['props'])}, lights {len(d['lights'])}, fx {len(d['fx'])}  {time.time()-t:.1f}s"); return d
def load(name):
    p=f'{BUILD}/zone_{name}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    ids=[a for a in AREAS if AREAS[a]['zone']==name]; return dict(name=name,ids=ids,statics=[],props=[],lights=[],fx=[],sounds=[],triggers=[],boxes=[],cyls=[],shells=[],matswap={},hide=[],moods={}) if ids else None
def zbounds(z):
    if z['name']=='forest': return np.array([-90,5.5,-30]),np.array([10,40,70])
    p=np.vstack([np.array(AREAS[a]['W'].exterior.coords) for a in z['ids'] if a in AREAS]); return np.array([p[:,0].min(),-4,p[:,1].min()]),np.array([p[:,0].max(),13,p[:,1].max()])
def door_mesh(d,closed=True):
    x0,z0,x1,z1=d['W'].bounds; m=box('wood_door',max(.05,x1-x0 if d['axis']=='z' else .06),d['h'],max(.05,z1-z0 if d['axis']=='x' else .06)); y=0
    return m.move((x0+x1)/2,y,(z0+z1)/2)
def near(z,m=10):
    lo,hi=zbounds(z); r=[]
    for n in ZONES:
        if n==z['name']: continue
        o=load(n)
        if o is None: continue
        l2,h2=zbounds(o)
        if n=='forest' and z['name']!='roots' or z['name']=='forest' and n!='roots': continue
        if (l2[[0,2]]-m<hi[[0,2]]).all() and (h2[[0,2]]+m>lo[[0,2]]).all(): r.append(o)
    return r
def wjson(path,buf,blocks=()):
    """buffer -> JSON. blocks [offset, count, comps, bytes per value]: values are stored as differences to the previous row, split into byte planes, then deflated (documented in docs/CONTRACT.md)"""
    import base64,zlib
    o=bytearray(buf); bl=[]
    for off,n,c,w in blocks:
        if n<2: continue
        a=np.frombuffer(bytes(buf[off:off+n*c*w]),{1:np.uint8,2:np.uint16,4:np.uint32}[w]).reshape(n,c); d=a.copy(); d[1:]=a[1:]-a[:-1]; o[off:off+n*c*w]=np.frombuffer(d.T.tobytes(),np.uint8).reshape(c,n,w).transpose(0,2,1).tobytes(); bl.append([int(off),int(n),int(c),int(w)])
    z=zlib.compress(bytes(o),9)
    with open(path,'w') as f: json.dump(dict(enc='delta-planes-deflate',size=len(buf),blocks=bl,b64=base64.b64encode(z).decode()),f,separators=(',',':'))
def cat(groups,skip=()):
    """merge {(area,mat)} into arrays with normals. returns V,N,U,F,MI,mats,ranges"""
    Vs=[];Ns=[];Us=[];Fs=[];MI=[];ml=[];rg=[];o=0;fo=0
    for (a,m),(v,f,u) in groups.items():
        if m in skip: continue
        P_,N,U,F=split_normals(np.asarray(v,float),np.asarray(f),np.asarray(u,float))
        if len(F)==0: continue
        if m not in ml: ml.append(m)
        Vs.append(P_);Ns.append(N);Us.append(U);Fs.append(F+o);MI.append(np.full(len(F),ml.index(m)));rg.append((a,m,o,len(P_),fo,len(F)));o+=len(P_);fo+=len(F)
    if not Vs: return None
    return np.vstack(Vs),np.vstack(Ns),np.vstack(Us),np.vstack(Fs),np.concatenate(MI),ml,rg
def scene(z,R,neigh=True,props=True):
    """context objects (neighbours, doors, resting props) that cast shadows/bounce but aren't baked"""
    lo,hi=zbounds(z)
    if neigh:
        for o in near(z):
            sh,st=mesh_groups(o); c=cat({**{(a,m):v for (a,m),v in sh.items()},**{(a+'_s',m):v for (a,m),v in st.items()}})
            if c: R.raw_object('n_'+o['name'],c[0],c[3],c[1],c[2],c[4],c[5])
    dm=Mesh()
    for d in DOORS.values():
        if d['kind']!='none': dm+=door_mesh(d)
    R.make_object('doors',dm)
def lights_of(z): 
    L=list(z['lights']); lo,hi=zbounds(z)
    for o in near(z): L+=[l for l in o['lights'] if (np.array(l['p'])>lo-9).all() and (np.array(l['p'])<hi+9).all()]
    return L
def enc(c): return np.clip(np.sqrt(np.clip(c,0,None)/4.0)*255+.5,0,255).astype(np.uint8)
def xunwrap(V,F,N,texel,size_max=2048):
    import xatlas
    for size in (512,1024,2048):
        at=xatlas.Atlas(); at.add_mesh(V.astype(np.float32),F.astype(np.uint32),N.astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=3.0; co.normal_seam_weight=1.0; co.max_iterations=1; po=xatlas.PackOptions(); po.padding=2; po.texels_per_unit=texel; po.resolution=0 if size==0 else size; po.bilinear=True; po.create_image=False; po.bruteForce=False if hasattr(po,'bruteForce') else None
        at.generate(co,po)
        if at.atlas_count<=1: break
        if size==size_max: 
            texel*=.8; at=None
            while True:
                at=xatlas.Atlas(); at.add_mesh(V.astype(np.float32),F.astype(np.uint32),N.astype(np.float32)); po.texels_per_unit=texel; at.generate(co,po)
                if at.atlas_count<=1: break
                texel*=.85
    vm,idx,uv=at[0]; return vm,idx.astype(int),uv,at.width,at.height,texel
def denoise(img,mask):
    import cv2
    from scipy import ndimage as nd
    idx=nd.distance_transform_edt(mask==0,return_distances=False,return_indices=True); g=img.astype(np.float32)[idx[0],idx[1]]
    try:
        import holelib.oidn_wrap as ow; g2=ow.run(np.sqrt(g)); g=g2*g2
    except Exception as e:
        s=np.sqrt(g); s=cv2.bilateralFilter(s,5,.12,1.6); s=cv2.bilateralFilter(s,5,.08,1.6); g=s*s
    return g[idx[0],idx[1]]
def tex_table(ml):
    """per material: mode (0 solid, 1 cutout, 2 ignored), 64x64 linear rgba, emissive (-1 = sky)"""
    import cv2; M=json.load(open(os.path.join(ROOT,'assets','materials.json'))); mo=[];tx=[];em=[]
    for m in ml:
        d=M.get(m,{}); im=cv2.imread(os.path.join(ROOT,'assets','tex',d.get('tex','?')),-1); im=np.full((4,4,3),110,np.uint8) if im is None else im
        im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR) if im.ndim==2 else im; im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]) if im.shape[2]==3 else im
        q=cv2.resize(im,(64,64),interpolation=cv2.INTER_AREA)[...,[2,1,0,3]].astype(np.float32)/255; q[...,:3]=q[...,:3]**2.2*.92; md=d.get('mode','opaque')
        mo.append({'opaque':0,'cutout':1}.get(md,2)); tx.append(q); em.append(-1. if m=='sky_dome' else float(d.get('emissive',0) or 0)); 
        if m=='sky_dome': mo[-1]=0
    return np.array(mo,np.int32),np.stack(tx).astype(np.float32),np.array(em,np.float32),[bool(M.get(m,{}).get('double')) for m in ml]
def clib():
    import ctypes,subprocess; so=f'{BUILD}/bake.so'; c=f'{ROOT}/tools/bake.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',c,'-o',so,'-lm'])
    return ctypes.CDLL(so)
def bake(name,spp=48,texel=14):
    """own baker (tools/bake.c): soft direct light + 2 bounces, same units as Blender (checked: value = W/(4 pi^2 d^2))"""
    import cv2,ctypes; t0=time.time(); z=load(name); sh,st=mesh_groups(z); C=clib(); vp=ctypes.c_void_p; ptr=lambda a:a.ctypes.data_as(vp)
    f32=lambda a:np.ascontiguousarray(a,np.float32); i32=lambda a:np.ascontiguousarray(a,np.int32); sky=np.array((.30,.42,.62),np.float32)*.16 if name=='forest' else np.zeros(3,np.float32)
    PV=[];PF=[];PU=[];PM=[];ml=[];o=0; lo,hi=zbounds(z)
    def occ(groups,clip=None):
        nonlocal o
        for k,(v,f,u) in groups.items():
            m=k[1]; f=np.asarray(f)
            if clip: c=v[f].mean(1); f=f[((c>lo-clip)&(c<hi+clip)).all(1)]
            if len(f)==0: continue
            if m not in ml: ml.append(m)
            PV.append(v);PF.append(f+o);PU.append(u);PM.append(np.full(len(f),ml.index(m)));o+=len(v)
    occ(sh);occ(st); load_props(); pm=Mesh()
    for p in z['props']:
        if p['n'] in PROPS: pm+=xform(prop_mesh(p['n']),p['p'],p['q'],p['s'])
    for d in DOORS.values():
        if d['kind']!='none': pm+=door_mesh(d)
    occ({('_',m):v for m,v in pm.parts.items()})
    for q in near(z): s2,t2=mesh_groups(q); occ(s2,9);occ(t2,9)
    V0=f32(np.vstack(PV));F0=i32(np.vstack(PF));U0=f32(np.vstack(PU));M0=i32(np.concatenate(PM)); mo,tx,em,_=tex_table(ml)
    L=lights_of(z); lp=f32([[*l['p'],l.get('rad',.05),*(np.array(l['c'])*l['i']*LS/(4*np.pi**2)),1. if l['g']=='F' else 0.] for l in L] or np.zeros((1,8)))
    C.normals(ptr(V0),ptr(F0),len(F0)); C.setup(ptr(V0),len(V0),ptr(F0),len(F0),ptr(U0),ptr(M0),ptr(mo),ptr(tx),ptr(em),ptr(lp),len(lp),ptr(sky)); print('scene',len(F0),'tris',len(L),'lights',round(time.time()-t0,1),flush=True)
    def shade(P,N,two=None,k=1.):
        P,N=f32(P),f32(N); n=len(P); A=np.zeros((n,3),np.float32);F=A.copy();bad=np.zeros(n,np.float32); C.run(ptr(P),ptr(N),ptr(np.ascontiguousarray(two,np.uint8)) if two is not None else None,n,max(2,spp//8),max(8,int(spp*k)),ptr(A),ptr(F),ptr(bad)); return A,F,bad
    res={}; so=None; sto=None; shc=cat(sh); stc=cat(st); W=H=0
    if shc:
        so=True; V,N,U,F,MI,_,rg=shc; vm,F2,uv2,W,H,tx_=xunwrap(V,F,N,texel); V,N,U=V[vm],N[vm],U[vm]; OP=np.zeros((H*W,3),np.float32);ON=OP.copy(); C.raster(ptr(f32(V)),ptr(f32(N)),ptr(f32(uv2)),ptr(i32(F2)),len(F2),W,H,ptr(OP),ptr(ON)); use=np.where((ON**2).sum(1)>.1)[0]
        a,f,bad=shade(OP[use],ON[use]); mask=np.zeros(H*W,bool); mask[use]=bad<.45
        for g,v in (('A',a),('F',f)): q=np.zeros((H*W,4),np.float32); q[use,:3]=v; q[...,3]=mask; res['lm'+g]=q.reshape(H,W,4)
        print('shell',W,H,'texel %.1f'%tx_,len(use),'texels',round(time.time()-t0,1),flush=True)
    if stc:
        sto=True; Vs,Ns,Us,Fs,MIs,mls,rgs=stc; two=np.zeros(len(Vs),np.uint8); dbl=tex_table(mls)[3]
        for i,(aa,m,vo,vn,fo,fn) in enumerate(rgs): two[vo:vo+vn]=dbl[mls.index(m)]
        a,f,bad=shade(Vs,Ns,two); w=(bad<.5).astype(np.float32)[:,None]
        import scipy.sparse as sp                       # weld by position+normal, one smoothing step along edges, fill points buried in other things
        key=np.round(np.hstack([Vs*500,Ns*3])).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; e=inv[np.vstack([Fs[:,[0,1]],Fs[:,[1,2]],Fs[:,[2,0]]])]; Aj=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); Aj.data[:]=1; deg=np.asarray(Aj.sum(1)); Wd=sp.coo_matrix((np.ones(len(inv)),(inv,np.arange(len(inv)))),(n,len(inv))).tocsr()
        for g,v in (('A',a),('F',f)):
            ww=Wd@w; q=(Wd@(v*w))/np.maximum(ww,1e-6); ok=(ww>0).astype(float)
            q=(q*ok*2+Aj@(q*ok)/np.maximum(deg,1))/(ok*2+Aj@ok/np.maximum(deg,1)+1e-9)
            for _ in range(3): miss=(ok==0)[:,0]; nb=Aj@ok; q[miss]=((Aj@(q*ok))/np.maximum(nb,1e-6))[miss]; ok=np.maximum(ok,(nb>0))
            left=np.where(ok[:,0]==0)[0]
            if len(left) and (ok>0).any():               # still nothing (a rock wedged between rocks): take the light of the nearest lit point
                from scipy.spatial import cKDTree
                cp=np.zeros((n,3)); cp[inv]=Vs; good=np.where(ok[:,0]>0)[0]; q[left]=q[good[cKDTree(cp[good]).query(cp[left])[1]]]
            res['st'+g]=q[inv]
        print('static',len(Vs),'verts',round(time.time()-t0,1),flush=True)
    pr=probe_points(z)
    if len(pr): ox=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float); a,f,_=shade((pr[:,None]+ox[None]*.02).reshape(-1,3),np.tile(ox,(len(pr),1)),None,2); res['pbA'],res['pbF']=a,f
    # ------------- write
    os.makedirs(OUT,exist_ok=True); buf=bytearray(); meshes=[]
    blocks=[]
    def put(a):
        while len(buf)%4: buf.append(0)
        o=len(buf); a=np.ascontiguousarray(a); b=a.reshape(-1,3) if a.ndim==1 and a.size%3==0 else a.reshape(len(a),-1); buf.extend(a.tobytes()); blocks.append((o,b.shape[0],b.shape[1],a.itemsize)); return o
    def rec(area,mat,kind,V,N,U,F,uv2=None,cA=None,cF=None):
        lo_,hi_=V.min(0),V.max(0); e=np.maximum(hi_-lo_,1e-5); p=np.zeros((len(V),4),np.uint16); p[:,:3]=np.round((V-lo_)/e*65535); n=np.zeros((len(V),4),np.int8); n[:,:3]=np.round(N*127); ul,uh=U.min(0),U.max(0); ou=(ul+uh)/2; su=np.maximum((uh-ul)/2,1e-5); u=np.round((U-ou)/su*32767).astype(np.int16)
        r=dict(area=area,mat=mat,kind=kind,bmin=[round(float(x),5) for x in lo_],bmax=[round(float(x),5) for x in lo_+e],uvs=[float(su[0]),float(su[1]),float(ou[0]),float(ou[1])],nv=len(V),ni=int(F.size),idx32=len(V)>65535,pos=put(p),nrm=put(n),uv=put(u),uv2=None,colA=None,colF=None)
        if uv2 is not None: r['uv2']=put(np.round(np.clip(uv2,0,1)*65535).astype(np.uint16))
        for k,c in (('colA',cA),('colF',cF)):
            if c is not None: q=np.zeros((len(V),4),np.uint8); q[:,:3]=enc(c); q[:,3]=255; r[k]=put(q)
        r['idx']=put(F.astype(np.uint32 if r['idx32'] else np.uint16).ravel()); return r
    lm=None; colV=[];colF_=[];co=0
    if so:
        import cv2
        mask=res['lmA'][...,3]>.5
        for g in 'AF': im=enc(denoise(res['lm'+g][...,:3],mask)); cv2.imwrite(f'{OUT}/{name}_{g.lower()}.webp',im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,92])
        lm=dict(A=f'{name}_a.webp',F=f'{name}_f.webp',range=4.0)
        for a,m,vo,vn,fo,fn in rg:
            f=F2[fo:fo+fn]; u,inv=np.unique(f,return_inverse=True); meshes.append(rec(a,m,'shell',V[u],N[u],U[u],inv.reshape(-1,3),uv2=uv2[u]))
        colV.append(V);colF_.append(F2);co+=len(V)
    if sto:
        V,N,U,F,MI,ml,rg=stc
        for a,m,vo,vn,fo,fn in rg:
            u=slice(vo,vo+vn); meshes.append(rec(a,m,'static',V[u],N[u],U[u],F[fo:fo+fn]-vo,cA=res['stA'][u],cF=res['stF'][u]))
        for q in z['statics']:
            if q['col']:
                for v,f,_ in q['mesh'].parts.values(): colV.append(v);colF_.append(f+co);co+=len(v)
    js=dict(zone=name,lightmap=lm,meshes=meshes)
    if colV: cv=np.vstack(colV).astype(np.float32); cf=np.vstack(colF_).astype(np.uint32); js['col']=dict(nv=len(cv),ni=int(cf.size),v=put(cv),i=put(cf.ravel()))
    J=lambda o:json.loads(json.dumps(o,default=lambda x:[round(float(v),4) for v in x] if hasattr(x,'__len__') else float(x)))
    js['boxes']=J(z['boxes']);js['cyls']=J(z['cyls']);js['props']=J([{k:v for k,v in p.items()} for p in z['props']]); js['lights']=J([dict(p=l['p'],c=l['c'],i=l['i'],r=l['r'],g=l['g'],halo=l['halo'],name=l['name']) for l in z['lights']]); js['fx']=J(z['fx']);js['sounds']=J(z['sounds']);js['triggers']=J(z['triggers'])
    if len(pr): np.savez(f'{BUILD}/probes_{name}.npz',p=pr,a=enc(res['pbA']).reshape(-1,6,3),f=enc(res['pbF']).reshape(-1,6,3))
    json.dump(js,open(f'{OUT}/{name}.json','w'),separators=(',',':')); wjson(f'{OUT}/{name}.mesh.json',buf,blocks); print('DONE',name,'raw',len(buf)//1024,'KB file',os.path.getsize(f'{OUT}/{name}.mesh.json')//1024,'KB',round(time.time()-t0),'s',flush=True)
def xform(m,p,q,s):
    x,y,z,w=q; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); return m.map(lambda v:(v*s)@R.T+np.array(p))
def probe_points(z):
    pts=[]
    if z['name']=='forest':
        for x in np.arange(-18,19,3.): 
            for w in np.arange(-18,19,3.): pts+=[[x+P(*WD.SHAFT['px'])[0],6.9,w+P(*WD.SHAFT['px'])[1]]]
        return np.array(pts)
    for a in z['ids']:
        A=AREAS[a]; W=A['W'].buffer(-.18); W=W if not W.is_empty else A['W'].buffer(-.05); x0,z0,x1,z1=W.bounds; big=W.area>120; st=2.0 if big else .9
        nx=max(1,round((x1-x0)/st)); nz=max(1,round((z1-z0)/st))
        for x in np.linspace(x0,x1,nx+1):
            for w in np.linspace(z0,z1,nz+1):
                q=Point(x,w); 
                if not W.contains(q): 
                    if W.distance(q)>st*.5: continue
                    q=nearest_points(W,q)[0]
                for h in (.35,1.5): 
                    y=A['y']+(1.6 if A.get('river') else 0)+h
                    if h<A['h']-.15 or A.get('river'): pts.append([q.x,y,q.y])
    return np.array(pts)
def export_props():
    import holelib.world as Wd
    load_props(); buf=bytearray(); js={}
    blocks=[]
    def put(a):
        while len(buf)%4: buf.append(0)
        o=len(buf); a=np.ascontiguousarray(a); b=a.reshape(-1,3) if a.ndim==1 and a.size%3==0 else a.reshape(len(a),-1); buf.extend(a.tobytes()); blocks.append((o,b.shape[0],b.shape[1],a.itemsize)); return o
    used=set(PROPS)
    for n in sorted(used):
        try: m=prop_mesh(n)
        except Exception as e: print('!! prop',n,e); continue
        rs=[]
        for mat,(v,f,u) in m.parts.items():
            V,N,U,F=split_normals(v,f,u)
            if len(F)==0: continue
            lo,hi=V.min(0),V.max(0); e=np.maximum(hi-lo,1e-5); p=np.zeros((len(V),4),np.uint16); p[:,:3]=np.round((V-lo)/e*65535); nn=np.zeros((len(V),4),np.int8); nn[:,:3]=np.round(N*127); ul,uh=U.min(0),U.max(0); ou=(ul+uh)/2; su=np.maximum((uh-ul)/2,1e-5)
            rs.append(dict(mat=mat,bmin=lo.round(5).tolist(),bmax=(lo+e).round(5).tolist(),uvs=[*su.tolist(),*ou.tolist()],nv=len(V),ni=int(F.size),idx32=False,pos=put(p),nrm=put(nn),uv=put(np.round((U-ou)/su*32767).astype(np.int16)),idx=put(F.astype(np.uint16).ravel())))
        lo,hi=m.bounds(); h=np.maximum((hi-lo)/2,.004); c=(lo+hi)/2; k=PROPS[n]; col=k['col']; C=dict(t=col,c=c.round(4).tolist())
        if col=='box': C['h']=h.round(4).tolist()
        elif col=='cyl': C.update(r=round(float(max(h[0],h[2]) if k.get('fat') else (h[0]+h[2])/2),4),hh=round(float(h[1]),4))
        elif col in('ball','sphere'): C.update(t='sphere',r=round(float(h.max()),4))
        else:
            from scipy.spatial import ConvexHull
            A=np.vstack([v for v,_,_ in m.parts.values()])
            try: A=A[ConvexHull(A).vertices]
            except Exception: pass
            if len(A)>40: A=A[np.linspace(0,len(A)-1,40).astype(int)]
            C.update(t='hull',pts=A.round(4).tolist())
        js[n]={'meshes':rs,'col':C,'mass':k['mass'],'sound':k['sound'],'break':bool(k['brk']),'shards':k['brk'],**{q:v for q,v in k.items() if q not in('fn','col','mass','sound','brk')}}
    json.dump(js,open(os.path.join(ROOT,'assets','props.json'),'w'),separators=(',',':')); wjson(os.path.join(ROOT,'assets','props.mesh.json'),buf,blocks); print('props',len(js),len(buf)//1024,'KB')
def probes():
    P_=[];A=[];F=[]
    for n in ZONES:
        p=f'{BUILD}/probes_{n}.npz'
        if os.path.exists(p): d=np.load(p); L=((d['a'].astype(float)**2)+(d['f'].astype(float)**2)).mean((1,2)); q=d['p']; near=np.array([np.median(L[((q-c)**2).sum(1)<9]) for c in q]); ok=L>.1*near; P_.append(q[ok]);A.append(d['a'][ok]);F.append(d['f'][ok])   # samples buried inside things are black: drop them
    P_=np.vstack(P_).astype(np.float32); q=lambda c:np.concatenate([c,np.full((*c.shape[:-1],1),255,np.uint8)],-1); b=P_.tobytes()+q(np.vstack(A)).tobytes()+q(np.vstack(F)).tobytes(); json.dump(dict(n=len(P_)),open(f'{ROOT}/assets/probes.json','w')); wjson(f'{ROOT}/assets/probes.mesh.json',b); print('probes',len(P_))
def world():
    """world.json incl. 2D potentially-visible sets by ray fans through rooms and door holes"""
    ids=list(AREAS); parts={a:AREAS[a]['W'] for a in ids}; dn={d:'door' for d in DOORS}; space=unary_union([w.buffer(.02) for w in parts.values()]+[d['W'].buffer(.03) for d in DOORS.values()])
    import trimesh,shapely
    bd=shapely.get_parts(shapely.boundary(space)); seg=[]
    for g in bd: c=np.array(g.coords); seg.append(np.stack([c[:-1],c[1:]],1))
    seg=np.vstack(seg); q0,q1=seg[:,0],seg[:,1]; pv={}; rng=np.random.default_rng(1); from shapely.strtree import STRtree; tree=STRtree(list(parts.values())); th=np.linspace(0,2*np.pi,721)[:-1]; D=np.stack([np.cos(th),np.sin(th)],1)
    for a in ids:
        W=parts[a].buffer(-.12); W=W if not W.is_empty else parts[a]; x0,z0,x1,z1=W.bounds; pts=[np.array(p) for g in getattr(W,'geoms',[W]) for p in np.array(g.segmentize(1.5).exterior.coords)]
        n=int(min(60,8+W.area)); 
        while n>0:
            p=np.array([rng.uniform(x0,x1),rng.uniform(z0,z1)])
            n-=1
            if W.contains(Point(p)): pts.append(p)
        seen=set()
        for o in pts[::max(1,len(pts)//70)]:
            e=q1-q0; w=q0-o; den=D[:,None,0]*e[None,:,1]-D[:,None,1]*e[None,:,0]; den=np.where(np.abs(den)<1e-9,1e-9,den); t=(w[None,:,0]*e[None,:,1]-w[None,:,1]*e[None,:,0])/den; s=(w[None,:,0]*D[:,None,1]-w[None,:,1]*D[:,None,0])/den; t=np.where((t>1e-4)&(s>=0)&(s<=1),t,1e9).min(1); t=np.minimum(t,95)
            L=shapely.linestrings(np.stack([np.repeat(o[None],len(D),0),o+D*t[:,None]],1)); hit=tree.query(L,predicate='intersects')[1]; seen|=set(np.unique(hit).tolist())
        pv[a]=sorted(ids[i] for i in seen); 
    pv['a1']=pv['a1']+['forest']; pv['forest']=['forest','a1']
    for a in list(pv): 
        if 'a1' in pv[a] and a!='forest' and 'forest' not in pv[a] and AREAS[a]['W'].distance(AREAS['a1']['W'])<6: pv[a].append('forest')
    moods={}
    for n in ZONES:
        z=load(n)
        if z: moods.update(z['moods'])
    dfl=dict(fog=[.02,.028,.03],near=2,far=20,amb='',reverb=.3)
    A=[dict(id=a,num=AREAS[a]['num'],name=AREAS[a]['name'],zone=AREAS[a]['zone'],poly=np.array(AREAS[a]['W'].exterior.coords).round(3).tolist(),holes=[np.array(r.coords).round(3).tolist() for r in AREAS[a]['W'].interiors],y=AREAS[a]['y'],h=AREAS[a]['h'],mood=moods.get(a,dfl)) for a in ids]
    A.append(dict(id='forest',num=None,name='The Magical Forest',zone='forest',poly=[],y=WD.SHAFT['top'],h=40,mood=moods.get('forest',dfl)))
    dd=[]
    for k,d in DOORS.items(): x0,z0,x1,z1=d['W'].bounds; dd.append({**{q:v for q,v in d.items() if q not in('W','rect')},'rect':[round(v,3) for v in (x0,z0,x1,z1)],'y':AREAS[next((a for a in ids if parts[a].distance(d['W'])<.05),'a1')]['y'],'areas':[a for a in ids if parts[a].distance(d['W'])<.05]})
    sx,sz=P(*WD.SHAFT['px']); wat=[]
    for r in('riverW','riverE'):
        c=AREAS[r]['W']; pts=dict(riverW=[(100,135),(180,160),(300,200),(420,240),(520,265),(620,300),(720,355),(840,370),(940,378)],riverE=[(1175,440),(1250,462),(1320,465),(1420,455),(1500,440),(1560,410),(1590,360),(1620,300),(1660,245),(1720,195),(1800,170),(1866,165),(1900,140),(1960,110)])[r]; w=[P(*p) for p in pts]; wat.append(dict(id=r,y=WD.WATER[r],poly=np.array(c.exterior.coords).round(3).tolist(),speed=WD.WATER['flow'],flow=[dict(p=[round(a[0],2),round(a[1],2)],d=[round(v,3) for v in (np.array(b)-a)/np.linalg.norm(np.array(b)-a)]) for a,b in zip(w,w[1:])],fall_x=P(WD.A[[q['id'] for q in WD.A].index('riverE')]['fall_x'],0)[0] if r=='riverE' else None,fall_drop=9))
    json.dump(dict(areas=A,doors=dd,pvs=pv,spawn=dict(p=[sx+5.5,WD.SHAFT['top']+.1,sz+9.5],yaw=-30),shaft=dict(p=[sx,sz],r=WD.SHAFT['r'],top=WD.SHAFT['top']),water=wat,bridge=dict(px=[P(*p) for p in WD.BRIDGE['px']],w=WD.BRIDGE['w'],rise=WD.BRIDGE['rise']),arches=[dict(id=a['id'],p=P(*a['px']),axis=a['axis'],area=a['area']) for a in WD.ARCHES]),open(f'{ROOT}/assets/world.json','w'),separators=(',',':')); print('pvs avg',np.mean([len(v) for v in pv.values()]).round(1),'max',max((len(v),k) for k,v in pv.items()))
if __name__=='__main__':
    c=sys.argv[1]; a=sys.argv[2:] 
    if c=='build': [build(n) for n in (ZONES if a[0]=='all' else a) if os.path.exists(f'{ROOT}/tools/zones/{n}.py')]
    elif c=='bake':
        for n in (ZONES if a[0]=='all' else a[0].split(',')):
            if load(n): bake(n,int(a[1]) if len(a)>1 else 48,float(a[2]) if len(a)>2 else 14)
    elif c=='world': world()
    elif c=='props': export_props()
    elif c=='probes': probes()
