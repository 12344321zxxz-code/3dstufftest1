"""finishing passes used at the end of a zone's build(): sharper wall textures in narrow places, calmer glowing moss, no stretched stone"""
from holelib import *; from holelib.world import *
STONY={'statue_stone','statue_dark','sandstone','stone_wall','stone_floor','stone_ceil','brick_old','brick_black_glazed','cave_wall','cave_wet','stalactite'}
def _tunnel(v,path,R=.95,hy=.95):
    """unroll a tunnel along its centre line (map px): u around, v along. -> uv in metres, tangent per vertex"""
    Q=np.array([P(*p) for p in path]); Q=np.vstack([Q[0]+(Q[0]-Q[1])/np.linalg.norm(Q[0]-Q[1])*2,Q,Q[-1]+(Q[-1]-Q[-2])/np.linalg.norm(Q[-1]-Q[-2])*2]); Q=np.array(spline([(a,0,b) for a,b in Q],160))[:,[0,2]]
    d=np.diff(Q,axis=0); L=np.hypot(*d.T); T=d/L[:,None]; S0=np.concatenate([[0],np.cumsum(L)])[:-1]; p=v[:,[0,2]]; w=p[:,None]-Q[None,:-1]; t=np.clip((w*T).sum(2),0,L); e=w-t[...,None]*T; i=np.argmin((e**2).sum(2),1); j=np.arange(len(p)); lat=(e[j,i]*np.stack([-T[i,1],T[i,0]],1)).sum(1)
    return np.stack([np.arctan2(lat,v[:,1]-hy)*R,S0[i]+t[j,i]],1),T[i]
def retile(z,areas,k=1.6,path=None,floor=1.):
    """same shell, finer texture (a 3 m picture is a blur when the wall is half a metre away)"""
    for a in ([areas] if isinstance(areas,str) else areas):
        if a in z.hide: continue
        z.hide.append(a); m=Mesh()
        for mt,v,f,u in shell()[a]:
            m2=z.matswap.get((a,mt),mt); u=u*tile(mt)/tile(m2)
            if mt==AREAS[a]['floor']: m.add(m2,v,f,u*floor); continue
            v=v[f].reshape(-1,3); u=u[f].reshape(-1,2)*k; f=np.arange(len(v)).reshape(-1,3)
            if path is not None:
                q,T=_tunnel(v,path); n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; tf=T[f].mean(1); ok=np.abs((n[:,[0,2]]*tf).sum(1))<.72; w=q[f]; ok&=(np.ptp(w[:,:,0],1)<1.2); i=f[ok].ravel(); u[i]=q[i]*k/tile(m2)
            m.add(m2,v,f,u)
        z.shell(m,a)
def _comps(n,f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.vstack([f[:,[0,1]],f[:,[1,2]]]); return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def calm_moss(z,core=.40,hang=.35,power=.62,areas=None,color=(.62,.95,.58)):
    """glowing moss becomes ordinary moss with a small glowing heart; most glowing beards turn into plain ones; its light gets paler"""
    ok=lambda a:areas is None or a in areas
    for s in z.statics:
        q=s['mesh'].parts
        if not ok(s['area']) or not('moss_glow' in q or 'moss_hang_glow' in q): continue
        o=Mesh()
        for mt,(v,f,u) in q.items():
            if mt=='moss_glow':
                c=_comps(len(v),f); n=c.max()+1; cnt=np.bincount(c,minlength=n)[:,None]; ce=np.stack([np.bincount(c,v[:,i],n) for i in range(3)],1)/cnt; d=np.linalg.norm(v-ce[c],axis=1); mx=np.zeros(n); np.maximum.at(mx,c,d); fc=c[f[:,0]]; r=d[f].mean(1)/(mx[fc]+1e-9)+.30*noise3(v[f].mean(1)*11.)
                g=np.where(mx[fc]>.09,r<core,fc%5<2)
                for m2,k in (('moss_glow',g),('moss',~g)):
                    if k.any(): o.add(m2,v,f[k],u)
            elif mt=='moss_hang_glow':
                c=_comps(len(v),f); n=c.max()+1; top=np.full(n,-9e9); np.maximum.at(top,c,v[:,1]); cnt=np.bincount(c,minlength=n); ce=np.stack([np.bincount(c,v[:,i],n)/cnt for i in range(3)],1); ce[:,1]=top; keep=((np.arange(n)*7919)%100)<hang*100; k=np.where(keep,.72,.92)[c][:,None]; v=ce[c]+(v-ce[c])*k; g=keep[c[f[:,0]]]
                for m2,k in (('moss_hang_glow',g),('moss_hang',~g)):
                    if k.any(): o.add(m2,v,f[k],u)
            else: o.add(mt,v,f,u)
        s['mesh']=o
    for l in z.lights:
        c=l['c']
        if l['g']=='A' and c[1]>=.85 and c[1]>1.45*c[0] and c[1]>1.9*c[2] and ok(area_at(l['p'][0],l['p'][2])): l['c']=list(color); l['i']*=power
def unstretch(z,ratio=2.6,mats=STONY):
    """faces whose picture is pulled out like toffee get a plain box projection"""
    n=0
    for s in z.statics:
        for mt,(v,f,u) in list(s['mesh'].parts.items()):
            if mt not in mats or len(f)==0: continue
            p=v[f]; q=u[f]*tile(mt); e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]; N=np.cross(e1,e2); A=np.linalg.norm(N,axis=1); N=N/(A[:,None]+1e-12); x=e1/(np.linalg.norm(e1,axis=1,keepdims=True)+1e-12); y=np.cross(N,x); M=np.stack([np.stack([(e1*x).sum(1),(e2*x).sum(1)],1),np.stack([(e1*y).sum(1),(e2*y).sum(1)],1)],1); d=q[:,1:]-q[:,:1]; D=np.stack([d[:,0],d[:,1]],2); good=A>1e-7; J=np.zeros_like(M); J[good]=D[good]@np.linalg.inv(M[good]); sv=np.linalg.svd(J,compute_uv=False); bad=good&((sv[:,0]>ratio*sv[:,1])|(sv[:,1]<.12))
            if not bad.any(): continue
            n+=int(bad.sum()); w=p[bad].reshape(-1,3); nn=np.repeat(np.abs(N[bad]),3,0); ax=nn.argmax(1); a0,a1=np.array([2,0,0])[ax],np.array([1,2,1])[ax]; i=np.arange(len(w)); uv=np.stack([w[i,a0],w[i,a1]],1)/tile(mt)
            s['mesh'].parts[mt]=(np.vstack([v,w]),np.vstack([f[~bad],np.arange(len(w)).reshape(-1,3)+len(v)]),np.vstack([u,uv]))
    print('   unstretched faces',n)
