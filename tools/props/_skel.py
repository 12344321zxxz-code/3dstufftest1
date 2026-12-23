"""Bones and skeletons as reusable parts (used by bones.py and statues.black_skeleton)."""
from holelib import *
from props._carve import *

# ------------------------------------------------------------------ skulls (head space: y=0 eye line, +z face, natural size)
def skull_sdf(p,gape=0.,jaw=True,teeth=True,tusk=0.,brow=1.,long=0.,nose=1.,seed=0,crack=True):
    p=p+.0014*np.stack([noise3(p*24+seed*9.1+o) for o in (0,31,67)],1); q=sym(p); x,y,z=q.T
    d=smin(ell(p,(0,.040,-.016),(.071,.077,.090)),ell(p,(0,.012,-.058),(.056,.056,.052)),.03)
    d=smax(d,-ell(q,(.083,.000,.018),(.017,.036,.028)),.014); d=smin(d,ell(q,(.036,.010,.050),(.026,.030,.028)),.012)                                                    # temples
    d=smin(d,ell(p,(0,-.040,.040),(.036,.034,.040)),.02); d=smin(d,cap(q,(.022,-.055,.052),(.028,-.030,.050),.014,.014),.012)
    d=smin(d,chain(q,[(.004,.020,.0815),(.030,.0265,.0765),(.056,.014,.050)],[.0085*brow,.0098*brow,.007]),.010)
    ck=chain(q,[(.027,-.030,.066),(.050,-.024,.052),(.0655,-.014,.020),(.0675,-.006,-.012)],[.0125,.0105,.0066,.0066],.006); d=smin(d,ck,.006)
    d=smin(d,cap(q,(.0545,.014,.050),(.053,-.020,.050),.0075,.009),.008)
    o=q-A([.0305,.001,.074]); o=np.stack([o[:,0]/.0200,(o[:,1]+.18*o[:,0])/.0175,o[:,2]/.040],1); d=smax(d,-(np.linalg.norm(o,axis=1)-1)*.0175,.004)
    d=smin(d,cap(p,(0,.012,.079),(0,-.010,.0915+.004*nose),.0072,.0055),.006)
    n=chain(q*[1,1,.35],[(.0015,-.012,.030),(.0085,-.034,.030)],[.0052,.0088]); d=smax(d,-n,.003)
    th=np.arctan2(x,z-.032); rr=np.sqrt((x/.0285)**2+((z-.036)/.0385)**2); band=(np.abs(rr-1)-.16)*.03
    if teeth: d=smin(d,smax(band-.001,np.abs(y+.066)-.009,.003),.0045)
    if crack: d=d+.004*np.exp(-((p[:,0]+.03+.012*np.sin(p[:,1]*90+seed))/.0022)**2)*step(.06,.09,p[:,1])
    if jaw:
        h=A([0,-.022,-.006]); an=gape; c,s=math.cos(an),math.sin(an); v=p-h; pj=np.stack([v[:,0],c*v[:,1]+s*v[:,2],-s*v[:,1]+c*v[:,2]],1)+h; w=sym(pj)
        m=chain(w,[(.0535,-.030,-.004),(.0515,-.076,.004),(.032,-.103,.046),(.0,-.110,.0665)],[.0075,.0115,.0115,.0125],.012); m=smin(m,ell(w,(.009,-.111,.071),(.012,.010,.009)),.008); m=smax(m,-ell(pj,(0,-.09,.02),(.030,.05,.034)),.006)
        t2=np.arctan2(w[:,0],w[:,2]-.030); r2=np.sqrt((w[:,0]/.0265)**2+((w[:,2]-.034)/.0375)**2); b2=(np.abs(r2-1)-.15)*.03
        if teeth: m=smin(m,smax(b2-.001,np.abs(w[:,1]+.0965)-.008,.003),.004)
        if tusk: m=np.minimum(m,chain(w,[(.024,-.085,.066),(.031,-.060,.082),(.033,-.030-.02*tusk,.080)],[.0085,.0075,.0015],.003))
        d=np.minimum(d,m)
    return d
def skull_w(V):
    f=np.exp(-((V[:,0])/.05)**2-((V[:,1]+.02)/.06)**2)*(V[:,2]>.03); return np.where(V[:,2]<-.02,.25,.6)+9*f
def _teeth(mat,gape,jaw,seed,n=9,tri=False):
    """real little teeth: they are what makes a skull read as one"""
    r=np.random.default_rng(seed+3); V=[];F=[]; h=A([0,-.022,-.006]); c,s=math.cos(gape),math.sin(gape)
    for row in ((0,1) if jaw else (0,)):
        for i in range(n):
            if r.random()<.10: continue
            a=(i-(n-1)/2)*.33; rx,rz,cz,y0=((.0305,.0425,.036,-.069),(.0285,.0405,.034,-.0945))[row]; w=.0038 if abs(a)<.9 else .0046; L=(.0125 if row==0 else -.0105)*(1+.12*r.normal()+(.18 if row==0 and abs(abs(i-(n-1)/2)-2)<.6 else 0)); t=a+.03*r.normal(); C=A([rx*math.sin(t),y0,cz+rz*math.cos(t)]); X=A([math.cos(t),0,-math.sin(t)]); Z=A([math.sin(t),0,math.cos(t)])
            o=len(V); Q=[C-X*w,C+Z*.0032,C+X*w,C-X*w*.62-[0,L,0]+Z*.0006,C+X*w*.62-[0,L,0]+Z*.0006]
            if row: Q=[A([v[0],c*(v-h)[1]-s*(v-h)[2],s*(v-h)[1]+c*(v-h)[2]])+h*[0,1,1] for v in Q]
            V+=Q; f=[[0,3,1],[1,3,4],[1,4,2]]; F+=[[o+x for x in (t_ if row==0 else t_[::-1])] for t_ in f]
    return Mesh().add(mat,V,F,np.zeros((len(V),2)))
@lru_cache(None)
def skull_raw(tris=420,gape=0.,jaw=True,seed=0,mat='bone_old',teeth=True,**k):
    m=carve(mat,lambda p:skull_sdf(p,gape,jaw,seed=seed,teeth=teeth,**k),(-.085,-.17 if jaw else -.09,-.12),(.085,.125,.115),.0042,tris,uv=False,weight=skull_w)
    for sd in (-1,1): m+=lathe('coal',[(.0155,0),(0,.0005)],7,cap=False).scale(1.1,1,1).rot(90,sd*14).move(sd*.0305,.0015,.0545)   # black behind the sockets
    m+=lathe('coal',[(.0085,0),(0,.0005)],6,cap=False).rot(90).move(0,-.030,.062)
    return m+_teeth(mat,gape,jaw,seed) if teeth else m

# ------------------------------------------------------------------ single bones
def longbone(mat,a,b,r=.012,seg=6,bow=0.,hi=1.7,lo=1.7,thin=False,lod=False):
    """shaft with knobbly ends from a to b"""
    a,b=A(a,float),A(b,float); t=A([0,.035,.10,.22,.5,.78,.90,.965,1.]) if not thin else A([0,.08,.5,.92,1.]); R=A([.55*hi,hi,.95*hi,1.05,.86,1.05,.95*lo,lo,.6*lo]) if not thin else A([.7*hi,.9*hi,.8,.9*lo,.7*lo])
    if lod and not thin: t=A([0,.05,.18,.82,.95,1.]); R=A([.7*hi,hi,.95,.95,lo,.7*lo])
    u=b-a; s=np.cross(u,[.3,.1,1.]); s/=np.linalg.norm(s)+1e-9
    return tube(mat,a+t[:,None]*u+s*(bow*np.sin(t*np.pi))[:,None],R*r,seg)
def boney_hand(mat,W,f,n,side,curl=.3,seg=4,s=1.,spread=.16):
    """skeletal hand at wrist W; f fingers, n palm; side +1 left"""
    R=frame(f,n); m=Mesh(); c=np.broadcast_to(curl,(4,)).astype(float); X=-side
    m+=tube(mat,[(0,-.008,0),(0,.012,0),(0,.03,.002)],[.014,.021,.017],5,flat=.55)
    for i in range(4):
        sp=(1.5-i)*spread; b=A([(.012-.008*i),.022,0]); L=[.070,.069,.064,.058][i]; k=b+A([math.sin(sp*.8)*L,math.cos(sp*.8)*L,0]); P=[b,k]; a=0
        for j,l in enumerate([[.040,.045,.041,.032][i],.024,.019]): a+=c[i]*math.radians([70,85,50][j])+.04; P.append(P[-1]+l*A([math.sin(sp)*math.cos(a),math.cos(sp)*math.cos(a),math.sin(a)]))
        m+=tube(mat,P,[.0052,.0062,.0050,.0042,.0014],seg,cap=False)
    m+=tube(mat,[(.014,.012,.002),(.036,.040,.014),(.046,.066,.026+.01*c[0]),(.040,.088,.034+.03*c[0])],[.0062,.0064,.0052,.002],seg)
    if side>0: m=m.scale(-1,1,1)
    return m.scale(s).map(lambda v:v@R.T+A(W,float))
def boney_foot(mat,An,t,up=(0,1,0),seg=4):
    """t = toe direction"""
    t=A(t,float); t/=np.linalg.norm(t); up=A(up,float); up-=t*(up@t); up/=np.linalg.norm(up); s=np.cross(up,t); An=A(An,float); g=lambda x,y,z:An+s*x+up*y+t*z
    m=tube(mat,[g(0,-.055,-.055),g(0,-.045,-.035),g(0,-.022,.0),g(0,-.02,.03),g(0,-.032,.06)],[.012,.021,.024,.022,.018],6)
    for i in range(5): x=(i-2)*.011; m+=tube(mat,[g(x*.8,-.034,.05),g(x*1.5,-.052,.12),g(x*1.75,-.058,.165-.006*abs(i-1.5)),g(x*1.85,-.066,.195-.008*abs(i-1.5))],[.0062,.0068,.0052,.0014],seg,cap=False)
    return m
@lru_cache(None)
def pelvis_raw(tris=230,mat='bone_old'):
    """centre at the hip joints' midpoint, +z front"""
    def sdf(p):
        q=sym(p); x,y,z=q.T; c=A([.0,.055,.075]); w=np.abs(np.linalg.norm((q-c)/[1.0,.92,.86],axis=1)-.135)-.0075
        rim=y-(.125-14*(x-.095)**2*.5); w=smax(smax(w,rim,.01),.02-x+(.02-y)*.3,.01); w=smax(w,-(y+.03),.02); w=smax(w,z-.062,.01)
        sac=chain(p,[(0,.10,-.052),(0,.03,-.078),(0,-.045,-.062)],[.036,.030,.010],.01); sac=smax(sac,-(np.abs(z+.02)-.0),.0) if 0 else sac; d=smin(w,sac+.004*fold(p[:,1]*160),.016)
        d=smin(d,sd_sphere(q,(.088,.0,.005),.030),.014); d=smax(d,-sd_sphere(q,(.112,-.004,.012),.022),.004)
        d=smin(d,chain(q,[(.085,.004,.02),(.045,-.012,.060),(.004,-.022,.068)],[.012,.0105,.013]),.01); d=smin(d,chain(q,[(.086,-.01,.0),(.064,-.075,-.012),(.044,-.068,.022),(.012,-.030,.062)],[.017,.017,.010,.010]),.01); return d
    return carve(mat,sdf,(-.17,-.10,-.12),(.17,.17,.09),.0065,tris,uv=False)
def _basis(up,f):
    up=A(up,float); up/=np.linalg.norm(up); f=A(f,float); f=f-up*(f@up); f/=np.linalg.norm(f); return np.stack([np.cross(up,f),up,f],1)
def skeleton(J,mat='bone_old',q=0,seed=0,skull=None,missing=()):
    """J: P,Pu,Pf pelvis | C,Cu,Cf chest | H,Hu,Hf head | L/R + W wrist, Ep elbow pole, Hd hand dir, Hn palm, A ankle, Kp knee pole, T toe dir, curl. q=1 hero detail.
    returns (mesh, dict of joint positions)"""
    r=np.random.default_rng(seed+11); g=J.get; m=Mesh(); PB=_basis(J['Pu'],J['Pf']); CB=_basis(J['Cu'],J['Cf']); HB=_basis(J['Hu'],J['Hf']); P,C,H=[A(J[k],float) for k in 'PCH']; out={}
    if 'skull' not in missing: m+=(skull if skull is not None else skull_raw(560 if q else 300,g('gape',.12),True,seed%3,mat=mat)).map(lambda v:v@HB.T+H)
    m+=pelvis_raw(300 if q else 190,mat=mat).map(lambda v:v@PB.T+P)
    # spine: sacrum -> C7 -> skull base
    sp=spline([P+PB@A([0,.09,-.055]),P*.55+C*.45+(PB[:,2]+CB[:,2])*.5*-.028,C+CB@A([0,-.02,-.080]),C+CB@A([0,.155,-.055]),H+HB@A([0,-.062,-.022])],25 if q else 15)
    if q:
        T=np.gradient(sp,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        for i in range(24):
            c=(sp[i]+sp[i+1])/2; h=np.linalg.norm(sp[i+1]-sp[i])*.44; k=np.interp(i,[0,6,17,23],[.024,.021,.015,.012]); f=np.interp(i,[0,8,17],[0,1,1]); F_=PB[:,2]*(1-f)+CB[:,2]*f; Bz=_basis(T[i],F_)
            m+=lathe(mat,[(0,-h),(k,-h),(k*.78,0),(k,h),(0,h)],6,cap=False).map(lambda v:v@Bz.T+c); m+=tube(mat,[c-Bz[:,2]*k*.7,c-Bz[:,2]*(k+.018)-Bz[:,1]*.006,c-Bz[:,2]*(k+.030)-Bz[:,1]*.020],[.0065,.005,.002],3,cap=False)
            if i<20: m+=tube(mat,[c-Bz[:,0]*(k+.017)-Bz[:,2]*.012,c-Bz[:,2]*.008,c+Bz[:,0]*(k+.017)-Bz[:,2]*.012],[.003,.006,.003],3,cap=False)
    else: m+=tube(mat,np.repeat(sp,2,0)[1:-1]*1.0+np.tile([[0,0,0]],(28,1)) if 0 else sp,[.021 if i%2 else .013 for i in range(15)],5)
    # ribs
    N=10 if q else 7; wd=np.interp(np.arange(N)/(N-1),[0,.15,.35,.6,.8,1],[.066,.100,.124,.136,.132,.112]); dp=np.interp(np.arange(N)/(N-1),[0,.2,.5,.8,1],[.055,.078,.095,.098,.09]); yo=np.linspace(.140,-.135,N)
    for i in range(N):
        for sd in (1,-1):
            if (i,sd) in missing or (not q and r.random()<g('ribloss',.0)): continue
            fe=.95 if i<N-3 else [.80,.62,.46][i-(N-3)]; ph=np.linspace(math.radians(172),math.radians(172-(172-18)*fe),8 if q else 6); t=(ph[0]-ph)/(ph[0]-math.radians(18)); dr=np.interp(i/(N-1),[0,.3,1],[.035,.075,.085]); y=yo[i]-dr*np.sin(np.clip(t*1.25,0,1)*math.pi/2)+(.045*np.clip((t-.78)/.22,0,1) if i>2 else 0)
            L=np.stack([sd*wd[i]*np.sin(ph)*(1+.05*r.normal()*(not q)),y,-dp[i]*np.cos(ph)*1.0+.0],1); L[:,2]=np.where(ph>math.pi/2,L[:,2]*.95,L[:,2]); L[:,1]+=r.normal()*.006*(not q)
            m+=tube(mat,L@CB.T+C,np.interp(t,[0,.15,1],[.0062,.0066,.0052]) if q else .0066,3,cap=False)
    m+=tube(mat,A([(0,.115,.066),(0,.085,.082),(0,.03,.095),(0,-.035,.098),(0,-.065,.092)])@CB.T+C,[.012,.017,.012,.013,.004],5,flat=.6) if q else tube(mat,A([(0,.115,.066),(0,.05,.092),(0,-.045,.098)])@CB.T+C,[.013,.012,.006],4)
    for sd,k in ((1,'L'),(-1,'R')):
        S=C+CB@A([sd*.172,.128,-.018])+A(g(k+'S',(0,0,0)),float); m+=tube(mat,[C+CB@A([sd*.014,.118,.070]),C+CB@A([sd*.07,.135,.062]),C+CB@A([sd*.12,.142,.012]),S+CB@A([0,.018,0])],[.0085,.0062,.0062,.0085],4 if not q else 5)
        a,b,c=C+CB@A([sd*.075,.118,-.088]),C+CB@A([sd*.085,-.040,-.112]),S; n=np.cross(b-a,c-a); n/=np.linalg.norm(n); V=np.vstack([a,b,c*.75+a*.25,a+n*.007,b+n*.007,(c*.75+a*.25)+n*.007]); F=[[0,1,2],[3,5,4],[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]]
        m.add(mat,V,F,np.zeros((6,2))); m+=tube(mat,[a*.8+b*.2,(a+c)/2+CB@A([0,.012,-.018]),c+CB@A([0,.02,-.005])],[.004,.007,.010],4)
        if k+'arm' not in missing:
            E,W=ik(S,g(k+'W'),.300,.255,g(k+'Ep',CB@A([sd*.6,-.5,-.7]))); sg=6 if q else 5; m+=longbone(mat,S,E,.0125,sg,.006,1.75,1.7,lod=not q); u=W-E; u/=np.linalg.norm(u); s=np.cross(u,CB[:,2]); s/=np.linalg.norm(s)+1e-9
            m+=longbone(mat,E+s*.010-u*.018,W+s*.012,.0082,5,.006,1.7,1.1,thin=not q)+longbone(mat,E-s*.012,W-s*.012,.0078,5,-.008,1.35,1.75,thin=not q); out[k+'W']=W; out[k+'E']=E
            if k+'hand' not in missing: m+=boney_hand(mat,W+u*.006,g(k+'Hd',u),g(k+'Hn',-CB[:,0]*sd),sd,g(k+'curl',.35),4 if q else 3)
        if k+'leg' not in missing:
            Hh=P+PB@A([sd*.098,-.006,.012]); K,An=ik(Hh,g(k+'A'),.435,.405,g(k+'Kp',PB[:,2])); u=An-K; u/=np.linalg.norm(u); s=np.cross(u,PB[:,2]); s/=np.linalg.norm(s)+1e-9; sg=6 if q else 5
            m+=sphere(mat,.022,6,4).move(*(Hh-[0,.022,0])); m+=longbone(mat,Hh+PB@A([sd*.028,-.022,0]),K,.0155,sg,.010,1.55,2.15,lod=not q)+longbone(mat,K+u*.020,An,.0135,sg,.0,2.1,1.55,lod=not q)+longbone(mat,K+u*.045+s*sd*.030,An+s*sd*.020,.0062,4,.004,1.6,1.7,thin=True); kd=np.cross(s,u); m+=lathe(mat,[(0,0),(.018,.004),(.012,.015),(0,.018)],6).rot(90).map(lambda v:v@np.stack([s,-u,kd*(1 if kd@A(g(k+'Kp',PB[:,2]),float)>0 else -1)],1).T+K+kd*.028*(1 if kd@A(g(k+'Kp',PB[:,2]),float)>0 else -1))
            if k+'foot' not in missing: m+=boney_foot(mat,An+u*.012,g(k+'T',PB[:,2]),g(k+'Tu',-u),4 if q else 3)
            out[k+'K']=K; out[k+'A']=An
    out.update(P=P,C=C,H=H,PB=PB,CB=CB,HB=HB); return m,out
def shell(mat,fn,nu,nv,keep=None,thick=.006,wrap=False):
    """thin two-sided skin. fn(u[n],v[n])->points[n,3] for u,v in 0..1; keep(u,v,points)->bool per face (torn holes)"""
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); P=fn(u.ravel(),v.ravel()); w=nu+1; F=A([[j*w+i,j*w+i+1,j*w+i+w+1,j*w+i+w] for j in range(nv) for i in range(nu)])
    c=P[F].mean(1); 
    if keep is not None: F=F[keep(u.ravel()[F].mean(1),v.ravel()[F].mean(1),c)]
    T=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); m=Mesh().add(mat,P,T,np.zeros((len(P),2))); n=np.zeros_like(P); fn_=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3): np.add.at(n,T[:,k],fn_)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; return m.add(mat,P-n*thick,T[:,::-1],np.zeros((len(P),2)))
def torso_cloth(mat,J,o,seed=0,torn=.35,lo=-.20,hi=.15,open_=0.,fat=1.12,floor=None,nu=14,nv=8):
    """old hauberk or jerkin still hanging on the ribs of skeleton() result o"""
    CB,PB,C,P=o['CB'],o['PB'],o['C'],o['P']
    def fn(u,v):
        th=u*2*np.pi; y=lo-.10+(hi-lo+.10)*v; a=np.interp(v,[0,.2,.5,.85,1],[.175,.165,.155,.165,.085])*fat; b=np.interp(v,[0,.2,.5,.85,1],[.12,.115,.115,.10,.06])*fat; L=np.stack([a*np.sin(th),np.zeros_like(y),-b*np.cos(th)-.005],1); L*=(1+.10*noise3(np.stack([np.cos(th)*1.5,np.sin(th)*1.5,v*4],1)+seed*3.1))[:,None]
        k=np.clip((v-.15)/.35,0,1)[:,None]; q=(L@PB.T+P+PB[:,1]*(y-lo+.02)[:,None])*(1-k)+(L@CB.T+C+CB[:,1]*y[:,None])*k
        if floor is not None: q[:,1]=np.maximum(q[:,1],floor+.004+.012*(noise3(q*14)+1)*.5)
        return q
    return shell(mat,fn,nu,nv,lambda u,v,c:(noise3(c*11+seed*7.7)+.5*noise3(c*23+seed)>-.75+torn*1.5-.55*v-.25*(np.abs(v-.12)>.13))&(np.abs(u-.5)>open_*(.6+.6*(1-v))) if 1 else None)
STAND=dict(P=(0,.935,0),Pu=(0,1,.05),Pf=(0,0,1),C=(0,1.245,-.012),Cu=(0,1,.02),Cf=(0,0,1),H=(0,1.60,.03),Hu=(0,1,0),Hf=(0,0,1),LA=(.13,.085,-.02),RA=(-.13,.085,.03),LKp=(.25,0,1),RKp=(-.25,0,1),LT=(.3,0,1),RT=(-.3,0,1),LW=(.27,.86,.08),RW=(-.27,.86,.08))
