"""The surface: the ancient hollow oak (hero of the game) and its woodland."""
from holelib import *
from props.roots import *
from props.roots import _unit,_tang,_smooth
from props.plants import _arc,_side,picture_leaf,fern,grass_patch,mushroom_shelf,mushroom_cluster,patch_free,bramble,dead_branch,log_mossy
from props.rocks import moss_layer,rock_big,_peb,facet
import holelib.world as _W

OAK_HOLE=(0.0,1.75)     # default centre (x,z) of the shaft mouth, relative to the oak's trunk centre. Front of the oak is +z
EYES=[((-.44,3.98,.92),.25,.17),((.52,4.30,.90),.20,.15)]      # knot holes in the trunk: centre, radius, depth
def _rs(s): return np.random.default_rng(int(s)*13+1)

# ------------------------------------------------------------------ SDF meshing (coarse -> fine, only near the surface)
def sdf_mesh(sdf,lo,hi,res,tris):
    from skimage.measure import marching_cubes; import fast_simplification as fs; from scipy import ndimage as nd
    lo=np.asarray(lo,float); k=4; n=(np.ceil((np.asarray(hi,float)-lo)/(res*k)).astype(int)+1); ax=[lo[i]+np.arange(n[i])*res*k for i in range(3)]; C=sdf(np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)).reshape(n); N=(n-1)*k+1
    ix=[np.arange(N[i])/k for i in range(3)]; D=C
    for a in range(3): i0=np.minimum(ix[a].astype(int),n[a]-2); f=(ix[a]-i0); sh=[1,1,1]; sh[a]=-1; D=np.take(D,i0,a)*(1-f.reshape(sh))+np.take(D,i0+1,a)*f.reshape(sh)
    I=np.where(np.abs(D)<res*k*1.25); p=np.stack([lo[a]+I[a]*res for a in range(3)],1); D=D.copy(); D[I]=np.concatenate([sdf(c) for c in np.array_split(p,max(1,len(p)//120000))]); V,F,_,_=marching_cubes(D,0,spacing=(res,)*3); V=V+lo
    import trimesh; t=trimesh.Trimesh(V,F,process=False); cc=trimesh.graph.connected_component_labels(t.face_adjacency,len(F)); F=F[cc==np.bincount(cc).argmax()]
    if len(F)>tris: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=1-tris/len(F),agg=6)
    V=V.astype(float); a=V[F]; vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum(); return V,(F[:,::-1] if vol<0 else F)
class Skel:
    """set of tapering polylines: fast distance field + bark UVs that follow every limb"""
    def __init__(s): s.L=[]
    def add(s,P,R): P=np.asarray(P,float);R=np.asarray(R,float); T,N,B=frames(P); s.L.append((P,R,np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]),T,N,B)); return s
    def one(s,l,p,gnarl=0.):
        P,R=l[0],l[1]; lo=P.min(0)-R.max()-.75; hi=P.max(0)+R.max()+.75; d=np.full(len(p),9.); k=((p>lo)&(p<hi)).all(1)
        if not k.any(): return d
        q=p[k]; A,B=P[:-1],P[1:]; ab=B-A; t=np.clip(((q[:,None]-A)*ab).sum(-1)/((ab*ab).sum(-1)+1e-12),0,1); D=np.linalg.norm(q[:,None]-(A+t[...,None]*ab),axis=-1)-(R[:-1]+(R[1:]-R[:-1])*t); i=D.argmin(1); r=np.arange(len(q)); D=D[r,i]
        if gnarl:            # flutes and knots that run along the limb
            ti=t[r,i][:,None]; o=q-(A[i]+ab[i]*ti); th=np.arctan2((o*l[5][i]).sum(1),(o*l[3][i]).sum(1)); L=l[2][i]+ti[:,0]*(l[2][i+1]-l[2][i]); Rl=R[i]+(R[i+1]-R[i])*ti[:,0]; w=np.clip(1-D/.5,0,1)*Rl; D=D-gnarl*w*(.11*np.cos(5*th+L*1.5+R[0]*40)+.08*np.cos(3*th-L*1.1)+.26*noise3(np.stack([np.cos(th)*1.1+R[0]*31,np.sin(th)*1.1,L/(R.max()*2.3)],1)))
        d[k]=D; return d
    def uv(s,V,F,t,rep=1.0):
        """per-triangle best limb; mirrored angle u, length v"""
        c=V[F].mean(1); D=np.stack([s.one(l,c) for l in s.L],1); D[D>8.9]=99+np.stack([np.linalg.norm(c[:,None]-l[0][None],axis=-1).min(1) for l in s.L],1)[D>8.9]; b=D.argmin(1); UV=np.zeros((len(F),3,2))
        for i,(P,R,L,T,N,B) in enumerate(s.L):
            k=np.where(b==i)[0]
            if len(k)==0: continue
            q=V[F[k]].reshape(-1,3); A,Bq=P[:-1],P[1:]; ab=Bq-A; l2=(ab*ab).sum(-1); cc=c[k]; tc=np.clip(((cc[:,None]-A)*ab).sum(-1)/l2,0,1); sg=np.linalg.norm(cc[:,None]-(A+tc[...,None]*ab),axis=-1).argmin(1); sg=np.repeat(sg,3); w=((q-A[sg])*ab[sg]).sum(-1)/l2[sg]; w=np.clip(w,-.6,1.6); o=q-(A[sg]+ab[sg]*w[:,None]); wc=np.clip(w,0,1)[:,None]; n_=N[sg]*(1-wc)+N[sg+1]*wc; b_=B[sg]*(1-wc)+B[sg+1]*wc; th=np.arctan2((o*b_).sum(1),(o*n_).sum(1)); r=np.average(R,weights=np.gradient(L)+1e-6); reps=max(.5,round(2*math.pi*r/t*rep)/2.); tt=th.reshape(-1,3); mx=(tt.min(1)<0)&(tt.max(1)>0); wr=mx&(np.ptp(tt,axis=1)>math.pi); a_=np.abs(tt); a_[mx]=tt[mx]; a_[wr]=np.where(tt[wr]<0,tt[wr]+2*math.pi,tt[wr]); th=a_.ravel(); UV[k]=np.stack([th/math.pi*reps+i*.31,(L[sg]+w*np.sqrt(l2[sg]))/t],1).reshape(-1,3,2)
        return UV

# ------------------------------------------------------------------ THE oak
def _oak_skeleton(seed,hole):
    g=_rs(seed); hx,hz=hole; sk=Skel(); roots_=[]; limbs=[]
    y=np.array([-.5,0,.6,1.3,2.1,3.1,4.3,5.3,6.0]); tx=np.array([0,0,.02,.06,.02,-.10,-.12,.02,.10]); tz=np.array([0,0,-.03,-.10,-.18,-.20,-.10,.0,.05]); R=np.array([1.70,1.62,1.44,1.24,1.08,.98,1.00,1.10,.70]); sk.add(spline(np.stack([tx,y,tz],1),15),np.interp(np.linspace(0,8,15),np.arange(9),R))
    # the two guardian roots: a gothic arch over the hole
    for sx in(-1,1):
        q=[[hx*.5+sx*.42,3.55,.52],[hx+sx*.60,2.62,1.22],[hx+sx*(1.02),1.72,hz-.02],[hx+sx*1.27,.95,hz+.55],[hx+sx*1.38,.42,hz+1.25],[hx+sx*1.72,.20,hz+2.25],[hx+sx*2.35,.06,hz+3.2],[hx+sx*2.7,-.22,hz+4.0]]; roots_.append((spline(q,17),np.interp(np.linspace(0,7,17),range(8),[.22,.36,.40,.41,.36,.28,.18,.08])))
    ang=[62,100,138,176,214,254,296]      # degrees from +x going to the back (-z)... front stays open
    for i,a in enumerate(ang):
        a=math.radians(a-90+0)*1.0; a=math.radians([-18,-52,-88,-122,-158,-196,-228][i]+g.uniform(-7,7)); c,s=math.cos(a),math.sin(a); L=g.uniform(4.0,5.4); h0=g.uniform(1.3,2.3); w=g.uniform(-.5,.5,3); f=lambda r,yy,t: [math.cos(a+t)*r,yy,math.sin(a+t)*r]
        P=spline([f(.75,h0,0),f(1.45,h0*.52,.03),f(2.1,.44,w[0]*.25),f(3.0,.22+.10*g.random(),w[0]*.5),f(L*.80,.05+.16*g.random(),w[1]*.55),f(L,-.25,w[2]*.6)],15); r0=g.uniform(.40,.56); RR=np.interp(np.linspace(0,1,15),[0,.2,.4,.6,.8,1],[r0*.8,r0,r0*.80,r0*.56,r0*.38,.10]); roots_.append((P,RR))
        if g.random()<.85: j=7; d=_unit(P[j+1]-P[j-1]); q=np.cross([0,1,0],d)*g.choice([-1,1]); Q=spline([P[j],P[j]+d*.8+q*.55-[0,.05,0],P[j]+d*1.5+q*1.35-[0,P[j][1]*.9,0],P[j]+d*1.9+q*2.0-[0,P[j][1]+.25,0]],9); roots_.append((Q,np.linspace(RR[j]*.72,.07,9)))
    for P,r in roots_: sk.add(P,r)
    # great limbs
    for i in range(7):
        a=i*2*math.pi/7+.35+g.uniform(-.22,.22); el=g.uniform(.30,.75); L=g.uniform(4.6,6.6)*(1.0 if i%2 else .85); o=np.array([math.cos(a)*.35,4.75+.42*(i%3),math.sin(a)*.35]); d=np.array([math.cos(a),el,math.sin(a)]); kink=g.uniform(-1,1,(4,3))*[.75,.55,.75]
        pts=[o,o+d*1.1+[0,-.05,0],o+d*2.2+kink[0]*.55,o+d*L*.55+kink[1]*.9+[0,.35,0],o+d*L*.78+kink[2]*1.0+[0,.2,0],o+d*L+kink[3]*1.1+[0,.9,0]]; P=spline(pts,17); r0=g.uniform(.40,.54); limbs.append((P,np.interp(np.linspace(0,1,17),[0,.18,.45,.75,1],[r0*1.15,r0*.86,r0*.58,r0*.34,.07]),a))
    P=spline([[.05,5.2,0],[.25,6.6,.15],[-.35,8.0,.25],[.15,9.5,-.2],[-.1,11.2,.1]],15); limbs.append((P,np.linspace(.62,.08,15),0.));
    return sk,roots_,limbs
def _strands(b,t,P,R,n,seed,r=(.05,.11),tw=.8,mat='bark_oak',lo=0.,hi=1.,seg=5,hole=None,avoid=()):
    """cords of bark that wind along a limb, half sunk into the sculpted surface (ray-fitted to trimesh t)"""
    g=_rs(seed); T,N,B=frames(P); m=len(P)
    for i in range(n):
        a=6.283*i/n+g.uniform(-.25,.25); w=g.normal(0,tw); s0=lo+(hi-lo)*g.uniform(0,.35); s1=lo+(hi-lo)*g.uniform(.6,1); k=max(6,int((s1-s0)*m*1.1)); u=np.linspace(s0,s1,k); q=u*(m-1); f=lambda A:np.stack([np.interp(q,np.arange(m),A[:,c]) for c in range(3)],1); th=a+w*(u-s0)+.22*np.sin(u*13+i); d=_unit(f(N)*np.cos(th)[:,None]+f(B)*np.sin(th)[:,None]); C=f(P); Rq=np.interp(q,np.arange(m),R); o=C+d*(Rq+.9)[:,None]
        loc,ir,it=t.ray.intersects_location(o,-d,multiple_hits=False)
        if len(loc)<4: continue
        H=np.full((k,3),np.nan); H[ir]=loc; e=np.linalg.norm(H-C,axis=1); ok=np.isfinite(e)&(e>Rq*.55)&(e<Rq*1.7); e=np.interp(np.arange(k),np.where(ok)[0],e[ok]) if ok.sum()>3 else e*np.nan; ok=np.isfinite(e); H=C+d*e[:,None]
        for c_,r_ in avoid: ok&=np.linalg.norm(H-np.asarray(c_),axis=1)>r_
        if hole is not None: ok&=~((np.abs(H[:,0]-hole[0])<.86)&(H[:,1]<2.5)&(H[:,2]>hole[1]-1.2))
        runs=np.split(np.arange(k),np.where(~ok)[0]); 
        for run in runs:
            run=run[ok[run]]
            if len(run)<4: continue
            z=np.linspace(0,1,len(run)); rr=g.uniform(*r)*np.sin(np.clip(z*.94+.05,0,1)*math.pi)**.55*np.clip(Rq[run]/.45,.35,1.25); off=rr*.25; off[[0,-1]]=-rr[[0,-1]]*1.2; Q=_smooth(H[run],1)+d[run]*off[:,None]; b.add(limb(mat,Q,rr,seg,seed+i,lobe=.12,knot=.25,twist=1.,cap=False))
@lru_cache(4)
def _oak(seed,hole,tris):
    g=_rs(seed+100); hx,hz=hole; sk,roots_,limbs=_oak_skeleton(seed,hole); cut=5          # limbs join the SDF for their first metres, then continue as lofts
    sk2=Skel(); sk2.L=list(sk.L)
    for P,R,a in limbs: sk2.add(P[:cut+1],R[:cut+1])
    burl=[((-1.0,2.45,.35),.38),((.85,3.2,-.55),.44),((.62,3.05,.70),.26),((-.7,4.2,-.7),.40),((1.25,1.2,-.6),.34),((-.55,1.9,-1.15),.4)]; eyes=EYES
    n=len(sk.L)
    def f(p):
        T=sk2.L[0]; d=np.full(len(p),9.); x,y,z=p.T
        th=np.arctan2(z,x); tr=sk2.one(T,p); fl=np.clip(1-y/9,.45,1); w=np.clip((6.0-y)/1.2,0,1)
        tr=tr-w*fl*(.115*np.cos(6*th+y*.55+seed)+.075*np.cos(11*th-y*.8+1.3)+.05*np.cos(17*th+y*.5))*np.clip(np.hypot(x,z)/.8,0,1); d=tr
        for i,l in enumerate(sk2.L[1:]): q=sk2.one(l,p,1.5); k=.28 if i<n-1 else .30; d=smin(d,q,k)
        for c,r in burl: d=smin(d,sd_sphere(p,c,r)+.05*np.cos(14*np.linalg.norm(p-c,axis=1)/r),.22)
        for c,r,h in eyes:
            c=np.array(c); o=_unit(np.array([c[0]*.5,.05,c[2]])); q=p-c; u=q@o; rr=np.linalg.norm(q-u[:,None]*o*1.0,axis=1); d=smin(d,np.hypot(rr-r*1.12,u*.8)-.085,.10); d=smax(d,-(sd_capsule(p,c-o*h*3,c+o*.8,r*.72,r*.9)),.06)
        # hollow: tall, pointed, opens to the front, room to stand over the hole
        ax=np.abs(x-hx); lim=.80-.02*np.clip(z-hz,0,3); top=2.42-.20*np.clip(z-hz,0,2)-.9*np.clip(hz-.62-z,0,2); yy=np.clip(y/top,0,2); half=lim*np.sqrt(np.clip(1-yy**2.6,0,1))+.0; hol=np.maximum(np.maximum(ax-half,y-top),(hz-1.12)-z+.35*np.maximum(y-1.0,0)); hol=np.maximum(hol,z-(hz+5)); hol=hol+.05*noise3(p*2.4+3)
        d=smax(d,-hol*.85,.12); rg=ridge(p*np.array([1.3,.42,1.3])+seed,3); d=d-.055*rg-.05*fbm(p*1.1+7,3); return d*.8
    V,F=sdf_mesh(f,[-5.6,-.45,-5.6],[5.6,7.7,max(5.6,hz+4.2)],.075,tris)
    c=V[F].mean(1); k=c[:,1]>-.36; F=F[k]; nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); nn=_unit(nn); UV=sk2.uv(V,F,tile('bark_oak'),1.0)
    m=Mesh(); T=V[F]; c=T.mean(1); idx=lambda q: np.arange(q.sum()*3).reshape(-1,3); ms=(nn[:,1]*.6+.55*noise3(c*1.1+20)+.35*noise3(c*2.7)-.10*c[:,1]*.5+.25*(c[:,2]<0))>.42
    for mat,q in(('bark_oak',~ms),('bark_moss',ms)): m.add(mat,T[q].reshape(-1,3),idx(q),UV[q].reshape(-1,2))
    wood=Bag().add(m); import trimesh; tm=trimesh.Trimesh(V,F,process=False)
    P0,R0=sk.L[0][:2]; _strands(wood,tm,P0,R0,17,seed+1,(.06,.14),1.3,lo=.10,hi=.98,seg=6,hole=hole,avoid=[(c_,r_*2.1) for c_,r_,_ in EYES])
    for i,(P,R) in enumerate(roots_): _strands(wood,tm,P,R,5 if i<2 else 3,seed+10+i,(.04,.085),1.4,'bark_oak' if i%3 else 'bark_moss',.08,.92,4,hole)
    for i,(P,R,a) in enumerate(limbs[:7]): _strands(wood,tm,P[:cut+1],R[:cut+1],4,seed+40+i,(.04,.08),.8,lo=.1,hi=.95,seg=4)
    # limbs beyond the SDF + secondary branches
    tips=[]
    for i,(P,R,a) in enumerate(limbs):
        wood.add(limb('bark_oak',P[cut-1:],R[cut-1:]*1.0,9,seed+i,lobe=.12,knot=.26,twist=1.5,cap=False));
        for j in range(6,17 if i<7 else 15,2):
            d=_unit(P[min(j+1,len(P)-1)]-P[j-1]); sd=np.cross(d,[0,1,0])*(1 if (j//2)%2 else -1); L=g.uniform(1.5,2.9); q=wander(P[j],d*.6+sd*g.uniform(.6,1.1)+[0,g.uniform(.0,.6),0],L,7,.34,seed*77+i*20+j,up=.25); r=max(.035,R[j]*.5); wood.add(limb('bark_oak',q,taper(r,.012,7),5 if r>.06 else 4,j+i,cap=False)); tips.append((q,1.0))
            for e in(3,5): q2=wander(q[e],_unit(q[e]-q[e-1])*.7+g.normal(0,.6,3)+[0,.15,0],L*.55,4,.35,seed*5+i*31+j*3+e); wood.add(limb('bark_oak',q2,taper(r*.42,.008,4),3,cap=False)); tips.append((q2,.8))
        tips.append((P[-7:],1.1))
    return m,wood.mesh(),tips,roots_,limbs,(V,F)
def _canopy(b,g,tips,mats,n,size,droop=(20,70)):
    """n bent leafy sprays on the twigs, facing out and up"""
    for i in range(n):
        q,s=tips[i%len(tips)]; k=len(q)-1-(i//len(tips))%max(1,len(q)-1); p=q[k]+(q[max(0,k-1)]-q[k])*g.random(); L=g.uniform(*size)*s; yaw=g.uniform(0,360) if i%3==0 else yaw_to(*(p[[0,2]]+g.normal(0,1.2,2))); up=i%5<3; e=g.uniform(38,96) if up else g.uniform(-15,45); b.add(picture_leaf(mats[int(g.integers(len(mats)))],p-np.array([0,L*.18*up,0]),yaw,L,e+10,e-g.uniform(*droop)*(.6 if up else 1),i,3,0,L*g.uniform(.95,1.2),g.uniform(-25,25)))
def oak_ancient_parts(seed=0,hole=OAK_HOLE,tris=7200,leaves=900,autumn=.18):
    """-> (wood, dressing). wood = trunk+roots+limbs (use col='mesh'); dressing = canopy, moss, ivy, fungi (no collision)"""
    g=_rs(seed+300); core,wood,tips,roots_,limbs,(V,F)=_oak(seed,tuple(hole),tris); b=Bag(); hx,hz=hole
    na=int(leaves*autumn); _canopy(b,g,tips,['leaf_branch_oak'],leaves-na,(1.25,2.15)); _canopy(b,g,tips[::-1],['leaf_branch_autumn'],na,(1.1,1.8))
    ms=moss_layer(core,amount=.42,thick=.085,seed=seed+3,up=.45,freq=1.0,subdiv=False); b.add(ms)
    for i,(P,R,a) in enumerate(limbs[:7]):     # beards of moss and ivy trailing from the great limbs
        for j in range(3,14):
            if g.random()<.62: l=g.uniform(.45,1.25); b.add(hang_card('moss_hang' if g.random()<.7 else 'ivy_green',P[j]-[0,R[j]*.75,0],l*(.5 if g.random()<.7 else .8),l,g.uniform(0,360),.12,seed*9+i*20+j))
        L=g.uniform(1.6,3.2); p=P[int(g.integers(7,13))]
        if i%2: q=np.array([p+[.12*math.sin(t*5+i),-L*t,.12*math.cos(t*4)] for t in np.linspace(0,1,8)]); b.add(limb('root_bark',q,.014,4,i,cap=False)); [b.add(ribbon('vine_strip',q[::-1],.3,_side(y),v=(0,round(L/1.2)),fold=.3)) for y in(20+i*30,110+i*30)]
    import trimesh; t=trimesh.Trimesh(V,F,process=False)
    def on(p0,d):
        loc,_,it=t.ray.intersects_location([p0],[d],multiple_hits=False)
        if len(loc)==0: return None
        n=t.face_normals[it[0]]; return loc[0],n if n@np.asarray(d)<0 else -n
    for i in range(34):          # ivy climbing the left flank, spreading to the back
        a=math.radians(g.uniform(150,268) if i%3 else g.uniform(-40,10)); y=g.uniform(.7,5.0)*(1 if i%3 else .6); h=on([math.cos(a)*4,y,math.sin(a)*4],[-math.cos(a),0,-math.sin(a)])
        if h: l=g.uniform(.6,1.05); yw=yaw_to(h[1][0],h[1][2]); [b.add(hang_card('ivy_green',h[0]+h[1]*(.03+.05*k),l,l*g.uniform(.9,1.1),yw+g.normal(0,14),.10,seed*3+i*2+k,4,.2)) for k in range(2)]
    for i,(a,y) in enumerate([(35,1.5),(47,2.35),(140,1.15),(128,1.9),(205,1.4),(320,1.7),(280,1.2),(66,3.6)]):       # shelf fungi
        a=math.radians(a); w=g.uniform(.20,.34)
        for k in range(int(g.integers(3,7))):
            a2=a+g.normal(0,.09); h=on([math.cos(a2)*4,y+k*w*.55,math.sin(a2)*4],[-math.cos(a2),0,-math.sin(a2)])
            if h and np.hypot(h[0][0],h[0][2])<2.0: b.add(mushroom_shelf(seed+i*7+k,1,w*g.uniform(.6,1.1)).rot(y=yaw_to(h[1][0],h[1][2])).move(*(h[0]-h[1]*[1,0,1]*.05)))
    for i in range(16):          # ferns and mushrooms between the roots, never on the path
        a=g.uniform(0,2*math.pi); r=g.uniform(1.9,4.3); x,z=math.cos(a)*r,math.sin(a)*r
        if z>.9 and abs(x-hx)<1.9: continue
        h=on([x,3,z],[0,-1,0]); y=h[0][1] if h and h[0][1]>0 else 0
        b.add((fern(seed+i,g.uniform(.35,.6)) if i%3 else mushroom_cluster(seed+i,('red','bell')[i%2],7,1.2)).move(x,y,z))
    for i in range(12):          # rootlets dangling in the mouth of the hollow
        x=hx+g.uniform(-.55,.55); z=hz+g.uniform(-.75,.5); h=on([x,1.6,z],[0,1,0])
        if h: l=g.uniform(.25,.6); b.add(hang_card(ROOT_CARDS[i%3],h[0]+[0,.04,0],l*.6,min(l,max(.2,h[0][1]-1.85)),g.uniform(-40,40),.1,seed+i))
    for i,(x,y,z) in enumerate([(-.62,.0,hz-.78),(.60,0,hz-.80),(-.80,.0,hz+.35),(.82,.0,hz+.30)]): b.add(mushroom_cluster(seed+i,'glow',5,.85,.13).move(hx+x,y,z))
    return wood.copy(),b.mesh()
def oak_ancient(seed=0,hole=OAK_HOLE,tris=7200,leaves=900):
    """THE hollow oak, one Mesh. Trunk centre at origin, front +z. A clear hole radius .62 fits at `hole`, inside a gothic hollow 2.3 m high with a 1.3+ m wide approach from +z"""
    w,d=oak_ancient_parts(seed,hole,tris,leaves); return w+d
def put_oak(z,sx,y,sz,area,seed=0,yaw=0,hole=OAK_HOLE):
    """place the oak so that its hole lands exactly on the shaft centre (sx,sz); wood collides, leaves do not"""
    a=math.radians(yaw); hx,hz=hole; ox=hx*math.cos(a)+hz*math.sin(a); oz=-hx*math.sin(a)+hz*math.cos(a); w,d=oak_ancient_parts(seed,hole); x0,z0=sx-ox,sz-oz; z.put(w,x0,y,z0,yaw,col='mesh',area=area); z.put(d,x0,y,z0,yaw,area=area); return x0,z0

# ------------------------------------------------------------------ other trees
def _tree(seed,h,r,mat,leafmats,cards,size,spread=.42,nl=6,seg=9,flare=.9,start=.42,el=(.35,1.0),rootn=5,crook=.12,moss=True,sub=2):
    g=_rs(seed); b=Bag(); n=12; s=np.linspace(0,1,n); a=g.uniform(0,6.28); P=np.stack([h*crook*(np.sin(s*3.2+a)-math.sin(a))*s**.7,s*h*.82-.12,h*crook*(np.cos(s*2.6+a)-math.cos(a))*s**.7],1); R=r*(1-.80*s**1.1)*(1+flare*np.exp(-s*17)); mm='bark_moss' if moss and mat=='bark_oak' else mat
    b.add(limb(mat,P[2:],R[2:],seg,seed,lobe=.12,knot=.22,twist=1.2,cap=False)); b.add(limb(mm,P[:3],R[:3],seg,seed,lobe=.12,knot=.22,twist=1.2,cap=False))
    for i in range(rootn): t=i*6.28/rootn+g.uniform(-.3,.3); c,q=math.cos(t),math.sin(t); L=r*g.uniform(3,5); b.add(limb(mm,spline([[c*r*.5,r*1.9,q*r*.5],[c*r*1.35,r*.55,q*r*1.35],[c*L*.6,.05,q*L*.6],[c*L,-.08,q*L]],7),[r*.34,r*.42,r*.40,r*.33,r*.25,r*.16,.02],5,seed+i,cap=False))
    tips=[(P[-4:],1.)]
    for i in range(nl):
        k=start+(1-start)*(i+g.uniform(0,.6))/nl; j=min(n-2,int(k*n)); t=i*2.4+a; L=h*spread*g.uniform(.75,1.1)*(1.15-.55*k); Q=wander(P[j],[math.cos(t),g.uniform(*el),math.sin(t)],L,8,.28,seed*9+i,up=.35); q=R[j]*g.uniform(.45,.62); b.add(limb(mat,Q,taper(q,q*.14,8),6 if seg>7 else 5,seed+i,cap=False)); tips.append((Q[3:],1.))
        for e in range(sub): w=wander(Q[3+e*2],[math.cos(t+(-1)**e*1.0),.45,math.sin(t+(-1)**e*1.0)],L*.5,5,.35,seed*5+i*7+e); b.add(limb(mat,w,taper(q*.36,.008,5),4,cap=False)); tips.append((w,.9))
    _canopy(b,g,tips,leafmats,cards,size); return b.mesh(),P,R
def tree_oak(seed=0,h=8.,cards=190,autumn=False,r=None):
    """woodland oak: crooked trunk with root flare, mossy foot. ~1200 tris + leaf cards"""
    m,P,R=_tree(seed,h,r or h*.040,'bark_oak',['leaf_branch_autumn'] if autumn else ['leaf_branch_oak']*4+['leaf_branch_autumn'],cards,(h*.14,h*.23)); g=_rs(seed+9)
    for i in range(5): a=g.uniform(0,6.28); y=g.uniform(.8,2.8); k=int(np.argmin(abs(P[:,1]-y))); d=np.array([math.cos(a),0,math.sin(a)]); m+=hang_card('ivy_green',P[k]+d*R[k]*1.05+[0,y-P[k][1],0],.75,.85,yaw_to(d[0],d[2]),.08,seed+i,3,.3)
    if seed%2: m+=mushroom_shelf(seed,4,.16).move(0,h*.13,R[1]*1.0)
    return m
def tree_birch(seed=0,h=8.,cards=120,stems=None):
    """slim pale birches, 1-3 stems from one root"""
    g=_rs(seed); n=stems or 1+seed%3; o=Bag()
    for i in range(n): m,P,R=_tree(seed*3+i,h*g.uniform(.8,1.05),h*.014,'bark_pale',['leaf_branch_autumn','leaf_branch_oak'] if seed%2 else ['leaf_branch_oak','leaf_branch_autumn','leaf_branch_oak'],cards//n+14,(h*.08,h*.15),.22,7,7,.7,.45,(.7,1.5),4,.09,False,1); a=i*2.1; o.add(m.rot(x=6*math.cos(a)*(n>1),z=-6*math.sin(a)*(n>1)).move(.22*math.sin(a)*(n>1),0,.22*math.cos(a)*(n>1)))
    return o.mesh()
def tree_dead(seed=0,h=6.5):
    """bare claw-like dead tree"""
    m,P,R=_tree(seed,h,h*.036,'bark_oak',['leaf_branch_autumn'],0,(1,1),.5,8,8,1.0,.35,(.2,1.0),6,.16,True,2); g=_rs(seed);
    for i in range(6): k=int(g.integers(6,11)); l=g.uniform(.4,.9); m+=hang_card('moss_hang',P[k]+[g.normal(0,.1),0,g.normal(0,.1)],l*.5,l,g.uniform(0,360),.1,seed+i)
    return m
def tree_background(seed=0,h=10.):
    """cheap mid-distance tree (~250 tris): crooked trunk and big leaf sprays"""
    g=_rs(seed); b=Bag(); r=h*.032; P=wander([0,-.1,0],[g.normal(0,.07),1,g.normal(0,.07)],h*.8,6,.07,seed); b.add(limb('bark_oak',P,taper(r*1.3,r*.3,6),5,seed,cap=False))
    tips=[(P[-3:],1.)]
    for i in range(4): t=i*1.7+g.uniform(0,.6); Q=wander(P[2+i%3],[math.cos(t),.6,math.sin(t)],h*.32,4,.2,seed*3+i); b.add(limb('bark_oak',Q,taper(r*.42,.02,4),3,cap=False)); tips.append((Q[1:],1.))
    _canopy(b,g,tips,['leaf_branch_autumn' if seed%4==3 else 'leaf_branch_oak'],38,(h*.20,h*.34)); return b.mesh()
def tree_line_ring(r=38.,h=13.,n=46,seed=0,rows=2,gap_yaw=None):
    """ring of dark silhouettes that closes the horizon (cards facing the centre). tree_far has 4 pictures side by side"""
    g=_rs(seed); b=Bag()
    for k in range(rows):
        R=r*(1+.16*k)
        for i in range(n): a=2*math.pi*(i+g.uniform(-.35,.35)+.5*k)/n; hh=h*g.uniform(.7,1.2)*(1+.12*k); c=int(g.choice([0,1,2,2,3])); p=np.array([math.sin(a)*R,-.6,math.cos(a)*R]); s=np.array([-math.cos(a),0,math.sin(a)]); w=hh*.52; u=(c*.25+.004,c*.25+.246); u=u[::-1] if g.random()<.5 else u; b.add(ribbon('tree_far',[p-s*0,p+[0,hh*.5,0],p+[0,hh,0]],w,s,u=u))
    return b.mesh()
def bush(seed=0,r=.7,h=.95,autumn=False):
    """dense shrub: bent leaf sprays all around a twig core (~120 tris)"""
    g=_rs(seed); b=Bag()
    for i in range(5): a=i*1.256; b.add(limb('bark_oak',wander([0,-.04,0],[math.cos(a)*.7,1,math.sin(a)*.7],h*.7,5,.3,seed*3+i),taper(.022,.005,5),4,cap=False))
    for i in range(20): s=(i+.5)/20; yaw=i*137.5+g.uniform(-15,15); e=8+75*s; L=(r*(1-s)+h*s)*g.uniform(.85,1.1); a=math.radians(yaw); m='bush_card' if i%2 else('leaf_branch_autumn' if autumn else 'leaf_branch_oak'); b.add(picture_leaf(m,[math.sin(a)*r*.10,h*.05*(1+3*s),math.cos(a)*r*.10],yaw,L,e+12,e-42,i,4,.14,L*1.02))
    return b.mesh()
def fallen_trunk(len=5.5,seed=0,r=.42):
    """a whole mossy trunk lying along x with a torn root plate at -x"""
    g=_rs(seed); m=log_mossy(len,seed,r); b=Bag().add(m); c=np.array([-len/2,r*.95,0])
    for i in range(18): a=i*.349+g.uniform(-.2,.2); d=np.array([-.25+g.normal(0,.25),math.sin(a),math.cos(a)]); L=r*g.uniform(2.2,4.6); Q=wander(c+[.12,0,0]+d*r*.3,d,L,8,.32,seed*7+i); Q[:,1]=np.maximum(Q[:,1],-.05); b.add(limb('root_bark',Q,taper(r*g.uniform(.20,.38),.014,8),5,seed+i,cap=False))
    b.add(rock_big(3,r*2.9,'soil_black',160,.95).scale(.45,1,1).move(-len/2-.02,r*.05,0)); return b.mesh()
def standing_stone(seed=0,h=1.9,w=.75,d=.36,moss=.5,mat='statue_stone'):
    """leaning weathered menhir, split top, moss cap"""
    s=seed*3.7; g=_rs(seed)
    def f(p):
        x,y,z=p.T; t=np.clip(y/h,0,1); wx=w/2*(1.02-.34*t**2.2+.05*np.sin(y*3+s)); wz=d/2*(1.05-.30*t**2); q=smax(np.abs(x+.04*np.sin(y*2+s))-wx,np.abs(z)-wz,.10); q=smax(q,y-h+.30*(x/w)*(1 if seed%2 else -1)+.5*(x/w)**2,.09); q=smax(q,-y-.25,.05); return (q-.045*fbm(p*2.6+s,4)-.018*ridge(p*6+s,2))*.75
    m=sculpt(mat,f,[-w*.75,-.25,-d],[w*.75,h+.15,d],res=.03,tris=1100); m=m.rot(x=g.uniform(-5,5),z=g.uniform(-7,7)); m+=moss_layer(m,amount=moss,thick=.045,seed=seed,up=.25)
    for i in range(5): a=g.uniform(0,6.28); m+=grass_patch(.16,4,seed+i,.24).move(math.cos(a)*w*.6,0,math.sin(a)*d*.9)
    return m
def leaf_pile(seed=0,r=.8,h=.22,cards=26):
    """heap of dry leaves: litter mound with loose curled leaves sticking out"""
    g=_rs(seed); b=Bag().add(patch_free('leaf_litter',r,h,seed,16,5))
    for i in range(cards*2): a=g.uniform(0,6.28); q=r*math.sqrt(g.random())*1.05; b.add(_leaf(g,.09).move(math.cos(a)*q,max(.012,h*(1-(q/r)**2)*.95+.01),math.sin(a)*q))
    return b.mesh()
def _leaf(g,s):
    c=int(g.integers(4)); u=(c%2)*.5; v=(c//2)*.5; s*=g.uniform(.75,1.3); m=quad('leaf_fall',(-s/2,0,s/2),(s/2,0,s/2),(s/2,0,-s/2),(-s/2,0,-s/2),2,1,uv='fit'); k='leaf_fall'; V,F,U=m.parts[k]; V=V.copy(); V[:,1]=np.abs(V[:,0])*g.uniform(.1,.7); m.parts[k]=(V,F,U*.5+[u,v]); return m.rot(x=g.uniform(-25,25),y=g.uniform(0,360),z=g.uniform(-25,25))
def leaves_scatter(z,area,n=60,seed=0,size=.09,hfun=None,box=None,away=()):
    """loose fallen leaves on the real floor of an area (or over hfun(x,z) with box=(x0,z0,x1,z1))"""
    g=_rs(seed+5); b=Bag()
    if hfun is None: P,_=sample_surface(area,n,'floor',seed+31,0,box=box,away=away)
    else: X=np.stack([g.uniform(box[0],box[2],n),g.uniform(box[1],box[3],n)],1); P=np.stack([X[:,0],hfun(X[:,0],X[:,1]),X[:,1]],1)
    for p in P: b.add(_leaf(g,size).move(p[0],p[1]+.014,p[2]))
    M=b.mesh()
    if z is not None and M.parts: z.put(M,0,0,0,area=area)
    return M

# ------------------------------------------------------------------ ground
def path_dist(x,z,hole=OAK_HOLE,r=18.):
    """distance to the footpath that winds from the hole out to +z (0 on the centre line)"""
    x=np.asarray(x,float);z=np.asarray(z,float); s=np.clip(z-hole[1],0,None); cx=hole[0]+np.clip(s-3.5,0,99)**1.25*.10*np.sin(s*.33+.6)*1.6; return np.where(z<hole[1],np.hypot(x-hole[0],z-hole[1]),np.abs(x-cx))
def forest_height(x,z,r=18.,hole=OAK_HOLE,seed=0):
    """ground height used by forest_ground: 0 around the hole, soft bumps, banks beside the path, rim rises"""
    x=np.asarray(x,float);z=np.asarray(z,float); q=np.stack([x.ravel(),0*x.ravel(),z.ravel()],1); n=(fbm(q*.23+seed*3+5,3)*.75+.10*fbm(q*1.1+seed,3)).reshape(x.shape); d=path_dist(x,z,hole); dh=np.hypot(x-hole[0],z-hole[1]); f=np.clip((d-.75)/2.4,0,1); f=f*f*(3-2*f); near=np.clip((np.hypot(x,z)-2.2)/4.,0,1); rim=np.clip((np.hypot(x,z)/r-.62)/.38,0,1); return (n+.18)*f*(.12+.88*near)*np.clip((dh-1.)/1.5,0,1)+rim**2*2.6*(.35+.65*f)+(-.06*(1-f)*np.clip((dh-.9),0,1))
def forest_ground(r=18.,hole=OAK_HOLE,seed=0,hr=.62,sec=72,layers=True,lip=.55):
    """displaced ground disc centred on the oak, with a round hole of radius hr at `hole`, a trodden path to +z, leaf litter and grass drifts that blend by dipping through each other.
    Use forest_height(x,z,r,hole,seed) to stand things on it."""
    rr=[hr];
    while rr[-1]<r: rr.append(rr[-1]+max(.16,min(.95,rr[-1]*.135)))
    rr=np.array(rr); rr[-1]=r; t=np.linspace(0,2*math.pi,sec,endpoint=False); k=np.clip((rr-hr)/(r-hr),0,1)**.8; cx=hole[0]*(1-k); cz=hole[1]*(1-k); X=cx[:,None]+rr[:,None]*np.cos(t); Z=cz[:,None]+rr[:,None]*np.sin(t); wob=.05*np.stack([noise3(np.stack([np.cos(t)*2,np.sin(t)*2,t*0+seed],1))]*len(rr))*np.exp(-(rr-hr)/.5)[:,None]*(rr>hr)[:,None]; X=X+np.cos(t)*wob; Z=Z+np.sin(t)*wob
    n,m=X.shape; I=np.arange(n*m).reshape(n,m); a=I[:-1];b=np.roll(I,-1,1)[:-1];c=np.roll(I,-1,1)[1:];d=I[1:]; F=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); Y=forest_height(X,Z,r,hole,seed); V=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); o=Mesh()
    nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if nn[:,1].sum()>0 else F[:,::-1]; uv=lambda V,mt,k=0: (V[:,[0,2]]*[1,-1]+k*3.3)/tile(mt)
    o.add('leaf_litter',V,F,uv(V,'leaf_litter'))
    if layers:
        q=V*[1,0,1]; D=path_dist(V[:,0],V[:,2],hole); dh=np.hypot(V[:,0]-hole[0],V[:,2]-hole[1])
        for mt,g_ in(('mud_floor',np.clip(1.15-D/1.0,-1,1)+.55*noise3(q*1.7+4)-.15+.35*np.clip(1.6-dh,0,1)),('grass_ground',1.1*fbm(q*.36+seed*2+31,3)*1.5+.35*noise3(q*1.9)-.05-np.clip(1.5-D,0,1.5)*1.1-np.clip(3.4-np.hypot(V[:,0],V[:,2]),0,2)*.4),('moss',1.5*fbm(q*.5+77,3)-.42+.35*noise3(q*2.3+9)-np.clip(1.3-D,0,1.3)+.30*np.exp(-np.maximum(np.hypot(V[:,0],V[:,2])-2,0)/2.5))):
            W=V+np.array([0,1,0])*np.clip(g_,-.5,.6)[:,None]*np.array({'mud_floor':.035,'grass_ground':.06,'moss':.10}[mt]); f=F[(g_[F]>-.02).any(1)]; W[dh<hr+.03,1]=np.minimum(W[dh<hr+.03,1],.004)
            if len(f): u,iv=np.unique(f,return_inverse=True); o.add(mt,W[u],iv.reshape(-1,3),uv(W[u],mt))
    # earthen lip going down into the shaft
    ys=np.array([0,-.10,-.28,-lip]); rs=np.array([hr,hr-.015,hr+.02,hr+.05]); LX=np.stack([hole[0]+np.cos(t)*q for q in rs]);LZ=np.stack([hole[1]+np.sin(t)*q for q in rs]); LV=np.stack([LX.ravel(),np.repeat(ys,m)+np.r_[Y[0],np.zeros(3*m)],LZ.ravel()],1); I=np.arange(4*m).reshape(4,m); a=I[:-1];b=np.roll(I,-1,1)[:-1];c=np.roll(I,-1,1)[1:];d=I[1:]; f=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); cn=LV[f].mean(1); nq=np.cross(LV[f[:,1]]-LV[f[:,0]],LV[f[:,2]]-LV[f[:,0]]); inw=np.array([hole[0],0,hole[1]])-cn; f=f if (nq*inw*[1,0,1]).sum()>0 else f[:,::-1]; ln=np.tile(t*hr,4); o.add('root_wall',LV,f,np.stack([ln,np.repeat(ys,m)],1)/tile('root_wall')); return o
def forest_dressing(r=18.,hole=OAK_HOLE,seed=0,density=1.0):
    """grass, ferns, flowers, bushes, brambles, stones, sticks all standing on forest_ground, path kept clear. One Mesh, no collision"""
    g=_rs(seed+50); b=Bag(); H=lambda x,z:float(forest_height(np.array([x]),np.array([z]),r,hole,seed)[0])
    def spots(n,rmin,rmax,clear):
        o=[]
        while len(o)<n: a=g.uniform(0,6.283); q=math.sqrt(g.uniform(rmin**2,rmax**2)); x,z=math.cos(a)*q,math.sin(a)*q; (o.append((x,H(x,z),z)) if float(path_dist(np.array([x]),np.array([z]),hole)[0])>clear and math.hypot(x-hole[0],z-hole[1])>1.7 else None)
        return o
    d=density
    for i,p in enumerate(spots(int(80*d),2.6,r*.85,1.0)): b.add(grass_patch(g.uniform(.3,.7),int(g.integers(5,11)),i%7,g.uniform(.18,.4)).move(*p))
    for i,p in enumerate(spots(int(38*d),2.8,r*.85,1.3)): b.add(fern(i%6,g.uniform(.4,.8),n=8).rot(y=i*47).move(*p))
    for i,p in enumerate(spots(int(12*d),4.,r*.6,1.2)): b.add(grass_patch(.5,5,i%5,.28,False,5).move(*p))
    for i,p in enumerate(spots(int(18*d),r*.42,r*.95,2.0)): b.add(bush(i%6,g.uniform(.6,1.1),g.uniform(.7,1.3),i%5==4).rot(y=i*71).move(*p))
    for i,p in enumerate(spots(int(6*d),r*.4,r*.8,2.2)): b.add(bramble(i%3).rot(y=i*50).move(*p))
    for i,p in enumerate(spots(int(9*d),3.5,r*.7,1.2)): b.add(dead_branch(i%5,g.uniform(.8,1.8)).rot(y=g.uniform(0,360)).move(*p))
    for i,p in enumerate(spots(int(10*d),3.2,r*.6,1.3)): b.add(mushroom_cluster(i,('red','flat','bell')[i%3],7,1.1).move(*p))
    return b.mesh()
