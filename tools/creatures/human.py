"""KIT 2: real anatomy. A sculpted human (MakeHuman base mesh, face/body morphs, photo skins, painted joint weights: all CC0) as the body of any creature on two legs."""
from creatures.kit import *
import glob,re
PK=os.path.join(ROOT,'tools','creatures','mh')+'/'          # packed MakeHuman data (CC0): base mesh with weights, all morphs, skins. Nothing outside the repository is needed
MH=os.environ.get('MH_DATA',''); SK=PK; CA=os.path.join(ROOT,'build','mh')     # MH_DATA = data folder of a MakeHuman checkout, only to rebuild the pack
@lru_cache(1)
def base():
    f=PK+'base.npz' if not MH else CA+'/base.npz'; os.makedirs(CA,exist_ok=True)
    if not os.path.exists(f):
        V,UV,G,g=[],[],{},None
        for l in open(MH+'3dobjs/base.obj'):
            t=l.split()
            if not t: continue
            if t[0]=='v': V.append([float(x) for x in t[1:4]])
            elif t[0]=='vt': UV.append([float(x) for x in t[1:3]])
            elif t[0]=='g': g=t[1]
            elif t[0]=='f': G.setdefault(g,[]).append([[int(x) for x in q.split('/')[:2]] for q in t[1:]])
        o=dict(V=A(V),UV=A(UV))
        for g,q in G.items():
            T=[]
            for p in q:
                for k in range(1,len(p)-1): T.append([p[0],p[k],p[k+1]])
            T=A(T,int)-1; o['f_'+g]=T[:,:,0]; o['t_'+g]=T[:,:,1]
        s=json.load(open(MH+'rigs/default.mhskel')); w=json.load(open(MH+'rigs/default_weights.mhw'))['weights']; names=list(s['bones']); W=np.zeros((len(V),len(names)),np.float32)
        for b,l in w.items():
            if b in names: a=A(l); W[a[:,0].astype(int),names.index(b)]=a[:,1]
        o['W']=W; o['names']=A(names); o['par']=A([names.index(s['bones'][b]['parent']) if s['bones'][b]['parent'] else -1 for b in names]); J=s['joints']; n=max(len(J[s['bones'][b][k]]) for b in names for k in('head','tail')); 
        for k in('head','tail'): o[k]=A([(J[s['bones'][b][k]]*n)[:n] for b in names])
        np.savez(f,**o)
    z=np.load(f); return {k:z[k].astype(float) if z[k].dtype==np.float32 and k!='W' else z[k] for k in z.files}
@lru_cache(1)
def _pack():
    import lzma,io; z=np.load(io.BytesIO(lzma.open(PK+'targets.npz.xz').read())); n=len(z['i']); d=z['d'].reshape(2,-1).T.copy().view(np.int16).reshape(3,n).T
    return {str(q):j for j,q in enumerate(z['names'])},z['off'],z['i'],d                  # indices are stored as steps, offsets in 1/1000 of a base unit
@lru_cache(None)
def target(name):
    """sparse morph: indices, offsets"""
    if not MH:
        N,o,i,d=_pack()
        if name not in N: raise KeyError('no morph '+name+'; see morphs()')
        j=N[name]; return np.cumsum(i[o[j]:o[j+1]].astype(int)),d[o[j]:o[j+1]].astype(np.float32)/1000
    f=CA+'/t_'+name.replace('/','__')+'.npz'
    if not os.path.exists(f):
        p=MH+'targets/'+name+'.target'
        if not os.path.exists(p): raise KeyError('no morph '+name+'; see morphs()')
        a=A([[float(x) for x in l.split()] for l in open(p) if l[0]!='#' and l.strip()]); a=a if len(a) else np.zeros((0,4)); np.savez(f,i=a[:,0].astype(int),d=a[:,1:].astype(np.float32))
    z=np.load(f); return z['i'],z['d']
def morphs(pat=''):
    """names of all face/body morphs that match a regular expression"""
    if not MH: return sorted(n for n in _pack()[0] if re.search(pat,n))
    return sorted(p[len(MH+'targets/'):-7] for p in glob.glob(MH+'targets/**/*.target',recursive=True) if re.search(pat,p))
PRIM={'root':'hips','spine05':'hips','spine04':'spine','spine03':'spine','spine02':'chest','spine01':'chest','neck01':'neck','neck02':'neck','neck03':'neck','head':'head','jaw':'jaw','special04':'jaw','breast':'chest','pelvis':'hips','clavicle':'chest','shoulder01':'chest','upperarm01':'uparm','upperarm02':'uparm','lowerarm01':'forearm','lowerarm02':'forearm','wrist':'hand','upperleg01':'thigh','upperleg02':'thigh','lowerleg01':'shin','lowerleg02':'shin','foot':'foot','eye':'eye'}
def human(c,H=1.75,gender=1.,age=.5,muscle=.55,weight=.5,race=(1,0,0),face={},hunch=0.,neckf=0.,armdown=52,elbow=14,stance=3.,toeout=8,prop={},curl=.22,curl_l=None,curl_r=None,spread=0.,skin='middleage_lightskinned_male_diffuse',head=True,hide=None,disp=None,digi=0.,paint=None,bump=None,name='body',skindetail=1.,mouth=0.,warp=None):
    """builds skeleton AND body. Bone names and limbs are the same as c.biped(); call this INSTEAD of biped()/body()/human_head().
    gender 0 woman..1 man; age 0 baby .19 child .5 young .75 middle 1 old; muscle, weight 0..1; race (european, african, asian) mix.
    face={'nose/nose-hump-incr':1.4,...}: any morph from morphs('nose|ear|chin|...'), values may go past 1 (caricature!) or below 0; 'l-'/'r-' morphs: write '*-ear-shape-pointed' for both sides.
    prop={'head':1.3,'hand':1.4,'forearm':(1.2,.9),'shin':(length,girth),'neck':..,'torso':..,'uparm':..,'thigh':..,'foot':..,'finger':(1.5,.8)} re-proportions single body parts, also '_l'/'_r' for one side.
    curl/curl_l/curl_r 0 open .. 1 fist (1 to hold a weapon). mouth 0..1 opens the jaw at rest.
    head=False: no head from the mid neck up (put your own sculpted animal head there). hide(p)->mask of vertices to leave out (under clothes). disp(p,n)->metres pushed out along the normal (boils, hollows).
    paint(p,n,k): k.skin = photo skin colour at that point. Default: the plain skin.
    Returns at(): dict of useful points: eye_l eye_r eye_r_ (radius) nose chin mouth crown ear_l ear_r and N(point) nearest surface normal."""
    b=base(); V=b['V'].copy(); 
    def add(nm,w):
        for s in (('l','r') if '*-' in nm else ('',)):
            q=nm.replace('*',s) if s else nm; i,d=target(q); V[i]+=d*w
    ag=np.interp(age,[0,.1875,.5,1],[0,1,2,3]); aw={'baby':max(0,1-ag),'child':max(0,1-abs(ag-1)),'young':max(0,1-abs(ag-2)),'old':max(0,ag-2)}; mw={'minmuscle':max(0,1-2*muscle),'averagemuscle':1-abs(2*muscle-1),'maxmuscle':max(0,2*muscle-1)}; ww={'minweight':max(0,1-2*weight),'averageweight':1-abs(2*weight-1),'maxweight':max(0,2*weight-1)}; rs=sum(race)
    for g,gw in (('male',gender),('female',1-gender)):
        for a,x in aw.items():
            if gw*x<=0: continue
            for r,rw in zip(('caucasian','african','asian'),race):
                if rw: add(f'macrodetails/{r}-{g}-{a}',gw*x*rw/rs)
            for m,y in mw.items():
                for w,z in ww.items():
                    if y*z>0: add(f'macrodetails/universal-{g}-{a}-{m}-{w}',gw*x*y*z)
    for k,w in face.items(): add(k,w)
    V*=.1; nm=[str(x) for x in b['names']]; ni={n:i for i,n in enumerate(nm)}; par=b['par']; hd=V[b['head']].mean(1); tl=V[b['tail']].mean(1); W=b['W']/(b['W'].sum(1)[:,None]+1e-9)
    # ---- pose and proportions on the full rig
    R={n:I3 for n in nm}; S={n:(1.,1.) for n in nm}
    for n,f in (('spine04',.2),('spine03',.25),('spine02',.3),('spine01',.25)): R[n]=R3(hunch*f)
    for n in('neck01','neck02','neck03'): R[n]=R3((neckf-hunch*0.)/3)
    R['head']=R3(-(hunch+neckf)*.94); mo=R3(mouth*24); R['jaw']=mo
    for sd,m in (('L',1),('R',-1)):
        a=hd[ni['lowerarm01.'+sd]]-hd[ni['upperarm01.'+sd]]; now=math.degrees(math.atan2(-a[1],abs(a[0]))); R['upperarm01.'+sd]=R3(0,0,-m*(armdown-now)); R['lowerarm01.'+sd]=R3(-elbow,0,0)
        lg=hd[ni['foot.'+sd]]-hd[ni['upperleg01.'+sd]]; now=math.degrees(math.atan2(abs(lg[0]),-lg[1])); R['upperleg01.'+sd]=R3(0,0,m*(stance-now)); R['foot.'+sd]=R3(0,m*(toeout-6),-m*(stance-now))
        k1,k5,wr=hd[ni['finger2-1.'+sd]],hd[ni['finger5-1.'+sd]],hd[ni['wrist.'+sd]]; ax=unit(k5-k1); cu=curl if (curl_l if m>0 else curl_r) is None else (curl_l if m>0 else curl_r); f=unit((k1+k5)/2-wr); pn=np.cross(ax,f)*1.; pn=pn if pn[1]<0 else -pn; ax=np.cross(f,pn)
        for i in range(2,6):
            for j,d in ((1,68),(2,92),(3,58)): R[f'finger{i}-{j}.{sd}']=_axrot(ax,d*cu*(1+.07*(i-3)))@(_axrot(pn,spread*(3.4-i)*(1 if np.dot(np.cross(pn,f),k1-k5)>0 else -1)) if j==1 else I3)
        t0=unit(tl[ni['finger1-3.'+sd]]-hd[ni['finger1-1.'+sd]]); tx=unit(np.cross(t0,unit(pn*.55+unit(k5-k1)*.85)))
        for j,d in ((1,34),(2,34),(3,48)): R[f'finger1-{j}.{sd}']=_axrot(tx,d*cu)@(_axrot(f,40*cu*(1 if (_axrot(f,40)@t0)@pn>(_axrot(f,-40)@t0)@pn else -1)) if j==1 else I3)
    GR={'head':['head'],'neck':['neck01','neck02','neck03'],'torso':['spine05','spine04','spine03','spine02','spine01'],'uparm':['upperarm01','upperarm02'],'forearm':['lowerarm01','lowerarm02'],'hand':['wrist'],'finger':[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)],'thigh':['upperleg01','upperleg02'],'shin':['lowerleg01','lowerleg02'],'foot':['foot']}
    inh={'head','hand','foot'}; US={}                          # these pass a uniform scale on to everything below them
    for k,v in prop.items():
        L,Gt=(v,v) if np.isscalar(v) else v; m=re.match(r'(.*)_([lr])$',k); k,sds=(m[1],[m[2].upper()]) if m else (k,['L','R'])
        for n in GR[k]:
            for q in ([n] if n in ni else [n+'.'+s for s in sds]):
                if k in inh: US[q]=(L,Gt)
                else: a,g=S[q]; S[q]=(a*L,g*Gt)
    wR,wP,wS=[None]*len(nm),[None]*len(nm),[None]*len(nm); Rr=R3(0)
    def fk(i):
        if wR[i] is not None: return
        p=par[i]; un=US.get(nm[i])
        if p<0: wR[i]=R[nm[i]]; wP[i]=hd[i].copy(); wS[i]=(1.,1.)
        else:
            fk(p); ax=unit(tl[p]-hd[p]); d=hd[i]-hd[p]; ls,gs=S[nm[p]]; us=wS[p][0]; al=ax*(d@ax); d2=(al*ls+(d-al)*(gs if nm[p][:5] in('spine',) else 1.))*us; wP[i]=wP[p]+wR[p]@d2; wR[i]=wR[p]@R[nm[i]]; wS[i]=(us*(un[0] if un else 1),0)
    M=np.zeros((len(nm),3,4))
    for i in range(len(nm)):
        fk(i); ax=unit(tl[i]-hd[i]); ls,gs=S[nm[i]]; un=wS[i][0]; Sm=(gs*(I3-np.outer(ax,ax))+ls*np.outer(ax,ax))*un; B=wR[i]@Sm; M[i,:,:3]=B; M[i,:,3]=wP[i]-B@hd[i]
    def pose(X,Wx): B=np.einsum('nb,bij->nij',Wx,M); return np.einsum('nij,nj->ni',B[:,:,:3],X)+B[:,:,3]
    body_v=np.unique(b['f_body']); X=pose(V,W)
    if prop:                                             # girth steps between neighbouring bones are blurred over ~5 cm of skin, so limbs grow out of the trunk
        Mg=np.zeros_like(M)
        for i in range(len(nm)): ax=unit(tl[i]-hd[i]); ls,gs=S[nm[i]]; un=wS[i][0]; B=wR[i]@((I3-np.outer(ax,ax))+ls*np.outer(ax,ax))*un; Mg[i,:,:3]=B; Mg[i,:,3]=wP[i]-B@hd[i]
        B=np.einsum('nb,bij->nij',W,Mg); X1=np.einsum('nij,nj->ni',B[:,:,:3],V)+B[:,:,3]; L,dg=_lap(b['f_body'],len(V)); d=X-X1; hand=W[:,[i for i,n in enumerate(nm) if n.startswith(('finger','toe','metacarpal','wrist'))]].sum(1)[:,None]; d0=d.copy()
        for _ in range(14): d=.4*d+.6*(L@d)/dg
        X=np.where(dg>1,X1+d*(1-hand)+d0*hand,X)
    JH=np.einsum('bij,bj->bi',M[:,:,:3],hd)+M[:,:,3]; JT=np.einsum('bij,bj->bi',M[:,:,:3],tl)+M[:,:,3]; lo=X[body_v,1].min(); top=X[body_v,1].max(); k=H/(top-lo); o=A([0,lo,X[body_v][X[body_v,1]<lo+.1,2].mean()]); f=lambda q:(q-o)*k; X,JH,JT=f(X),f(JH),f(JT); c.H=H
    j=lambda n:JH[ni[n]]; t=lambda n:JT[ni[n]]; rr=lambda n:k
    P=(j('upperleg01.L')+j('upperleg01.R'))/2+A([0,.025*H/1.75,0]); hz=H/1.75; g=lambda key,d:prop.get(key,1) if np.isscalar(prop.get(key,1)) else prop[key][1]
    c.bone('hips',None,P,j('spine04'),.13*hz); c.bone('spine','hips',j('spine04'),j('spine02'),.13*hz); c.bone('chest','spine',j('spine02'),j('neck01'),.15*hz); c.bone('neck','chest',j('neck01'),j('head'),.055*hz); cr=X[body_v][np.argmax(X[body_v,1])]; c.bone('head','neck',j('head'),A([j('head')[0],top*0+H,j('head')[2]+.01]),.10*hz)
    for sd,m in (('l','L'),('r','R')):
        c.bone('uparm_'+sd,'chest',j('upperarm01.'+m),j('lowerarm01.'+m),.052*hz); c.bone('forearm_'+sd,'uparm_'+sd,j('lowerarm01.'+m),j('wrist.'+m),.043*hz); c.bone('hand_'+sd,'forearm_'+sd,j('wrist.'+m),(j('finger3-2.'+m)+j('finger4-2.'+m))/2,.036*hz); c.limb('arm_'+sd,'uparm_'+sd,'forearm_'+sd,'hand_'+sd)
        c.bone('thigh_'+sd,'hips',j('upperleg01.'+m),j('lowerleg01.'+m),.082*hz); c.bone('shin_'+sd,'thigh_'+sd,j('lowerleg01.'+m),j('foot.'+m),.055*hz); c.bone('foot_'+sd,'shin_'+sd,j('foot.'+m),j('toe2-1.'+m),.045*hz); c.limb('leg_'+sd,'thigh_'+sd,'shin_'+sd,'foot_'+sd)
        ps=[j(f'finger{i}-{q}.{m}') for i in(2,3,4,5) for q in(1,2,3)]; ce=np.mean(ps,0); hw=j('wrist.'+m); kn=(j('finger2-1.'+m)+j('finger5-1.'+m))/2; ax=unit(j('finger2-1.'+m)-j('finger5-1.'+m)); fw=unit(kn-hw); pm=np.cross(ax,fw); pm=pm if (ce-kn)@pm>0 else -pm; q_=np.mean([j(f'finger{i}-1.{m}') for i in(3,4)],0); w_=np.linalg.norm(kn-hw); c._grips=getattr(c,'_grips',{}); c._grips[sd]=(q_-fw*w_*.10+pm*w_*.27,ax,fw)
    pts={}
    if head and warp is not None:                        # warp(head_origin, k) -> dict(land=.., sdf=.., eye=(centre,r,yaw), hinge=.., chin=..)
        w_=warp(j('head').copy(),hz); E=X[np.unique(b['f_helper-l-eye'])]; X=warp_head(X,W,nm,JH,JT,j('head'),hz,w_['land'],w_.get('sdf'),w_.get('eye'),fit=w_.get('fit',.95),eye_src=((E.min(0)+E.max(0))/2,float(np.ptp(E,axis=0).max()/2)),relax=w_.get('relax',3),fill=w_.get('fill',('ears','nose')))
        for q_,n_ in (('hinge','jaw'),): 
            if q_ in w_: JH[ni[n_]]=j('head')+A(w_[q_],float)*hz
        if 'chin' in w_['land']: JT[ni['jaw']]=j('head')+A(w_['land']['chin'],float)*hz
    if head:
        c.bone('jaw','head',j('jaw'),t('jaw'),.05,skin=False)
        for sd,m,gn in (('l','L','helper-l-eye'),('r','R','helper-r-eye')):
            E=X[np.unique(b['f_'+gn])]; ce=(E.min(0)+E.max(0))/2; er_=float(np.ptp(E,axis=0).max()/2)
            if head and warp is not None and w_.get('eye'): ce=j('head')+A(w_['eye'][0],float)*hz*[1 if sd=='l' else -1,1,1]; er_=w_['eye'][1]*hz
            pts['eye_'+sd]=ce; pts['eye_r_']=er_; c.bone('eye_'+sd,'head',ce,ce+[0,0,.03],.02,skin=False)
    for sd,m in (('l','L'),('r','R')):
        pts['tips_'+sd]=[(t(f'finger{i}-3.{m}'),unit(t(f'finger{i}-3.{m}')-j(f'finger{i}-3.{m}')),c._grips[sd][2]) for i in range(1,6)]; pts['toes_'+sd]=[(t(f'toe{i}-{2 if i==1 else 3}.{m}'),unit(t(f'toe{i}-{2 if i==1 else 3}.{m}')-j(f'toe{i}-1.{m}'))) for i in range(1,6)]; pts['knuckles_'+sd]=[j(f'finger{i}-1.{m}') for i in range(2,6)]
    # ---- weights on our bones
    WW=np.zeros((len(X),len(c.bones)),np.float32)
    for i,n in enumerate(nm):
        q=i
        while True:
            s_=nm[q]; r_,sfx=(s_.rsplit('.',1)+[''])[:2] if '.' in s_ else (s_,''); mp=PRIM.get(r_)
            if mp or par[q]<0: break
            q=par[q]
        mp=mp or 'hips'; mp=mp+('_'+sfx.lower() if mp in('uparm','forearm','hand','thigh','shin','foot','eye') else ''); mp=mp if mp in c.bi else 'head' if head else 'neck'; WW[:,c.bi[mp]]+=W[:,i]
    F,Tq=b['f_body'],b['t_body']; keep=np.ones(len(F),bool)
    if not head:
        a_,b_=c.h('neck'),c.t('neck'); keep&=((X[F].mean(1)-(a_+(b_-a_)*.62))@unit(b_-a_)<0)|(WW[F].sum(1)[:,[c.bi['neck'],c.bi['head']]].sum(1)<1.2)
    nv=_vnorm(X,F); 
    if hide is not None: keep&=~hide(X)[F].all(1)
    if disp is not None: d=np.zeros(len(X)); d[body_v]=disp(X[body_v],nv[body_v]); X=X+nv*d[:,None]
    L_,dg_=_lap(b['f_body'],len(X)); Z=X.copy(); vc=np.zeros((len(X),3)); el=np.linalg.norm(X[b['f_body'][:,0]]-X[b['f_body'][:,1]],axis=1); ev=np.full(len(X),.01); np.maximum.at(ev,b['f_body'][:,0],el)
    for it in range(1,41):                               # ridges +, creases -, at three sizes: wrinkle, muscle, body mass
        Z=np.where(dg_>1,.35*Z+.65*(L_@Z)/dg_,Z)
        if it in (2,10,40): i_={2:0,10:1,40:2}[it]; vc[:,i_]=((X-Z)*nv).sum(1)/(hz*[.0011,.0050,.0150][i_])
    F,Tq=F[keep],Tq[keep]; c._hum=dict(X=X,W=WW,N=nv,F=b['f_body'],b=b,keep=keep)
    def exp(F,Tq):
        q=np.stack([F.ravel(),Tq.ravel()],1); u,inv=np.unique(q,axis=0,return_inverse=True); return u[:,0],u[:,1],inv.ravel().reshape(-1,3)
    vi,ti,FF=exp(F,Tq); uv=b['UV'][ti].copy(); uv[:,1]=1-uv[:,1]
    c.parts.append(dict(name=name,V=X[vi],F=FF,N=_vnorm(X,b['f_body'])[vi],WW=WW[vi],uv0=uv,vcav=np.clip(vc[vi],-1.5,1.5),photo=SK+skin+'.webp',paint=paint or (lambda p,n,k:(k.skin,.22)),bones=None,focus=(),dens=1.,bump=bump,crease=180,flesh=True,p=6,rigid=None,jaw=False,shade=.55,photok=skindetail))
    if head:
        for gn,bn in () if warp is not None and not w_.get('teeth') else (('helper-upper-teeth','head'),('helper-lower-teeth','jaw'),('helper-tongue','jaw')):
            v=np.unique(b['f_'+gn]); mp=np.full(len(X),-1); mp[v]=np.arange(len(v)); m=Mesh().add('x',X[v],mp[b['f_'+gn]],np.zeros((len(v),2))); tg=gn=='helper-tongue'
            c.mesh(gn[7:],m,(lambda p,n,k:(mix('#8a3a38','#4a1618',.4+nz(p,60)),.6)) if tg else (lambda p,n,k:(mix('#cdbf98','#6a5228',np.clip(.25+.6*nz(p,70)-k.cav,0,1)),.55)),rigid=bn,crease=180,dens=.8)
        zf=X[body_v][:,2]; hb=X[body_v]; hm=hb[hb[:,1]>c.h('head')[1]]; pts['nose']=hm[np.argmax(hm[:,2])]; ey=(pts['eye_l']+pts['eye_r'])/2; pts['chin']=t('jaw'); pts['mouth']=j('oris05')*.5+j('oris01')*.5 if 'oris01' in ni else None; pts['crown']=A([0,H,ey[2]-.09*hz]); 
        for sd,s in (('l',1),('r',-1)): q=hm[np.abs(hm[:,1]-ey[1])<.05*hz]; e=q[np.argmax(q[:,0]*s)]; pts['ear_'+sd]=e
    from scipy.spatial import cKDTree; tr=cKDTree(X[body_v]); pts['N']=lambda p:nv[body_v[tr.query(A(p,float))[1]]]; pts['surf']=lambda p:X[body_v[tr.query(A(p,float))[1]]]; c.pts=pts; return pts
def claws(c,L=.030,r=.0048,col=('#2a2420','#6a5a44'),hands='lr',feet='lr',hook=.45,toe=1.):
    """claws growing out of every finger and toe tip of a human() body. L length in m, hook = how much they curl"""
    p=lambda q,n,k:(c_bone(q,n,3,col[1],col[0]),.55)
    for sd in hands:
        M=Mesh(); ce=c._grips[sd][0]
        for q,d,_ in c.pts['tips_'+sd]: dn=unit(ce-q); dn=unit(dn-d*(dn@d)); M+=tube('x',[q-d*r*2.2,q+d*L*.25,q+d*L*.65+dn*L*hook*.35,q+d*L*.95+dn*L*hook],[r*.9,r,r*.62,r*.08],6)
        c.mesh('claws_'+sd,M,p,rigid='hand_'+sd,dens=1.2)
    for sd in feet:
        M=Mesh()
        for q,d in c.pts['toes_'+sd]: l=L*toe; q=q+A([0,r*.6,0]); M+=tube('x',[q-d*r*2.5,q+d*l*.3+A([0,r*.5,0]),q+d*l*.7,A([1,0,1])*(q+d*l)+A([0,.002,0])],[r*1.2,r*1.25,r*.8,r*.1],6)
        c.mesh('toeclaws_'+sd,M,p,rigid='foot_'+sd,dens=1.)
def _lap(F,n):
    from scipy.sparse import coo_matrix; e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); L=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); L.data[:]=1; return L,np.asarray(L.sum(1)).ravel()[:,None]+1e-9
LMJ={'nose':('special03','t'),'nose_l':('levator06.L','t'),'bridge':('levator02.L','h'),'lip_up':('oris05','t'),'lip_low':('oris01','t'),'corner_l':('levator04.L','t'),'lipup_l':('oris03.L','t'),'liplow_l':('oris07.L','t'),'chin':('special04','t'),'jawtip':('jaw','t'),'cheekbone_l':('risorius02.L','h'),'cheek_l':('risorius03.L','t'),'brow_l':('oculi01.L','h'),'brow_out_l':('oculi02.L','h'),'forehead_l':('special06.L','t'),'crown':('special06.L','h'),'temple_l':('temporalis01.L','h')}
LMV={'ear_top_l':(.0800,.7577,.0350),'ear_out_l':(.0879,.7450,.0300),'earlobe_l':(.0700,.6823,.0560),'jaw_l':(.0550,.6550,.0700),'occiput':(0,.7600,-.0390),'nape':(0,.6900,-.0200),'throat':(0,.6320,.0900),'glabella':(0,.7382,.1509),'side_l':(.0750,.7900,.0300)}
def warp_head(X,W,nm,JH,JT,hd,k,tg,sdf=None,eye=None,F=None,fit=.95,eye_src=None,relax=3,fill=('ears','nose')):
    """reshapes the human head into any other head: tg = landmark name -> target in head space (metres at 1.75 m size, origin = head bone, y up, z front; left side only, the right is mirrored).
    eye=(centre, radius, outward yaw deg). sdf pulls the outer skin onto a sculpted form. The skin stays one piece with the neck, lids, lips and jaw keep working"""
    b=base(); V0=b['V']*.1; ni={n:i for i,n in enumerate(nm)}; hw=W[:,[i for i,n in enumerate(nm) if _under(b,i,ni['head'])]].sum(1); S,T=[],[]; m=A([-1,1,1.])
    def put(a,t): S.append(a); T.append(t)
    for n,t in tg.items():
        if n in LMJ: j,e=LMJ[n]; a=(JT if e=='t' else JH)[ni[j]]
        else: a=X[np.argmin(np.linalg.norm(V0-A(LMV[n]),axis=1)+(~np.isin(np.arange(len(V0)),b['f_body']))*9)]
        a=a.copy(); t=hd+A(t,float)*k
        if n.endswith('_l'): put(a,t); put(hd*[2,0,0]+a*m,hd*[2,0,0]+t*m)
        else: a[0]=hd[0]; put(a,t)
    if eye is not None:
        ce,er,yaw=eye; e0,r0=eye_src
        for s_ in (1,-1):
            R=R3(0,yaw*s_,0); c0=hd+(e0-hd)*[s_,1,1]; c1=hd+A(ce,float)*k*[s_,1,1]
            for d in ((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(.7,.0,.7),(-.7,0,.7),(0,.7,.7),(0,-.7,.7)): put(c0+A(d)*r0,c1+R@A(d)*er*k)
    bv=np.unique(b['f_body']); nk=bv[(hw[bv]<.10)&(np.linalg.norm(X[bv]-hd,axis=1)<.30*k)]; nk=nk[np.linspace(0,len(nk)-1,min(140,len(nk))).astype(int)]
    for i in nk: put(X[i],X[i])
    S,T=A(S),A(T); D=np.linalg.norm(S[:,None]-S[None],axis=2); n=len(S); K=np.zeros((n+4,n+4)); K[:n,:n]=D+np.eye(n)*1e-5; K[:n,n]=1; K[:n,n+1:]=S; K[n,:n]=1; K[n+1:,:n]=S.T; w=np.linalg.solve(K,np.vstack([T-S,np.zeros((4,3))])); near=hw>1e-4
    Y=X.copy(); P=X[near]; d=np.linalg.norm(P[:,None]-S[None],axis=2)@w[:n]+w[n]+P@w[n+1:]; Y[near]=P+d*np.clip(hw[near]/.35,0,1)[:,None]**1.0
    L,dg=_lap(b['f_body'],len(X)); inn=_inner().copy()
    for r in fill: rg=_region(r)&(dg[:,0]>1); Y=harmonic(Y,rg,L,dg); inn&=~rg
    if sdf is not None:
        q=np.where(near&(dg[:,0]>1)&(hw>.25)&~inn)[0]; ec=[hd+A(eye[0],float)*k*[s_,1,1] for s_ in (1,-1)] if eye is not None else []; Y0=Y.copy(); fixed=np.zeros(len(X),bool); fixed[q]=True
        for it in range(relax+1):
            N=_vnorm(Y,b['f_body']); p=Y[q]; v=sdf(p); e=.0012*k; g=np.stack([(sdf(p+a*e)-v)/e for a in np.eye(3)],1); gl=np.linalg.norm(g,axis=1)+1e-9; g/=gl[:,None]; ok=((g*N[q]).sum(1)>.05)&(np.abs(v)<.06*k); wt=fit*ok*step(.25,.7,hw[q])
            for c in ec: wt=wt*step(1.15*eye[1]*k,1.7*eye[1]*k,np.linalg.norm(p-c,axis=1))
            Y[q]-=g*(v*wt)[:,None]
            if it<relax: Z=(L@Y)/dg; Y[q]=np.where((wt>.3)[:,None],.55*Y[q]+.45*Z[q],Y[q])
        d=Y-Y0; r_=near&~fixed&(dg[:,0]>1)                 # the inside of mouth and nose follows the lips
        for _ in range(12): Z=(L@d)/dg; d[r_]=Z[r_]
        Y[r_]=Y0[r_]+d[r_]
        for c in ec: v=Y-c; r=np.linalg.norm(v,axis=1); m_=near&(dg[:,0]>1)&(r<1.05*eye[1]*k)&(v[:,2]>-.2*eye[1]*k); Y[m_]=c+v[m_]*(1.05*eye[1]*k/(r[m_]+1e-9))[:,None]
    bell=(near*step(.03,.25,hw)*step(.97,.70,hw)*(dg[:,0]>1)*.6)[:,None]   # no helmet rim where the new skull meets the neck
    for _ in range(16): Y=Y+bell*((L@Y)/np.maximum(dg,1)-Y)
    return Y
@lru_cache(1)
def _inner():
    """body vertices inside the closed mouth (and nostrils): something of the face lies right in front of them"""
    b=base(); V=b['V']*.1; F=b['f_body']; o=np.zeros(len(V),bool); v=np.unique(F); v=v[(np.abs(V[v,0])<.042)&(V[v,1]>.640)&(V[v,1]<.705)&(V[v,2]>.045)]; c=V[F]; T=c[(np.abs(c[:,:,0]).min(1)<.05)&(c[:,:,1].max(1)>.63)&(c[:,:,1].min(1)<.71)&(c[:,:,2].max(1)>.09)]; N=_vnorm(V,F)
    for i in v:
        if N[i,2]<-.55 and V[i,1]<.66: continue
        p=V[i]; a,e1,e2=T[:,0,:2]-p[:2],T[:,1,:2]-T[:,0,:2],T[:,2,:2]-T[:,0,:2]; d=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; d=np.where(np.abs(d)<1e-12,1e-12,d); u=(-a[:,0]*e2[:,1]+a[:,1]*e2[:,0])/d; w=(-e1[:,0]*a[:,1]+e1[:,1]*a[:,0])/d; z=T[:,0,2]+u*(T[:,1,2]-T[:,0,2])+w*(T[:,2,2]-T[:,0,2]); o[i]=((u>1e-3)&(w>1e-3)&(u+w<.999)&(z>p[2]+.0012)).any()
    return o
@lru_cache(8)
def _region(name):
    """named patches of the human head that a beast does not have: 'ears', 'nose' (tip, wings and holes)"""
    b=base(); V=b['V']*.1; o=np.zeros(len(V),bool); v=np.unique(b['f_body']); x,y,z=np.abs(V[v,0]),V[v,1],V[v,2]
    if name=='ears': k=(x>.0655)&(y>.678)&(y<.765)&(z>.004)&(z<.092)
    if name=='nose': k=(x<.0235)&(y>.6815)&(y<.728)&(z>.118)&~((z<.140)&(y<.6885))
    o[v[k]]=True; return o
def harmonic(Y,mask,L,dg,n=400):
    """replaces the masked vertices by the smoothest skin that joins their surroundings"""
    from scipy.sparse.linalg import spsolve; from scipy.sparse import diags; i=np.where(mask)[0]; o=np.where(~mask)[0]; M=(diags(dg[:,0])-L).tocsr(); Y=Y.copy(); A_=M[i][:,i]; B=-(M[i][:,o]@Y[o]); Y[i]=np.stack([spsolve(A_.tocsc(),B[:,q]) for q in range(3)],1); return Y
def _under(b,i,h):
    p=b['par']
    while i>=0:
        if i==h: return True
        i=p[i]
    return False
def _axrot(a,deg):
    a=unit(a); t=math.radians(deg); K=A([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return I3+math.sin(t)*K+(1-math.cos(t))*K@K
def _vnorm(X,F):
    n=np.zeros_like(X); T=X[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def dress(c,name,region,off=.012,paint=None,push=None,thick=.006,bump='folds',dens=1.,smooth=2,group='f_body',flesh=False,sub=0,tight=None):
    """clothing cut from the body itself, so that it fits and bends with it: takes the body faces where region(p,n,w)->a signed number in metres, >0 = covered (clean hems; e.g. np.minimum(1.02-p[:,1], p[:,1]-.3)) or a bool mask (p positions, n normals, w(bone)->weight of a bone or list of bones), lifts them by off metres
    + push(p,n)->metres (folds, puffs, flare), smooths `smooth` times (hides muscles/nipples/toes) and gives the border a hem. sub=1 splits every triangle in 4 for ragged edges and folds.
    group='f_helper-skirt' uses the built-in long skirt (robes, dresses, tunics) instead of the body, 'f_helper-tights' = a smooth full body suit. Skin underneath: hide it with human(hide=..) or leave it"""
    if isinstance(bump,str): bump=lambda p:b_folds(p,.011*c.H/1.75,9*1.75/c.H)
    h=c._hum; X,WW=h['X'],h['W']; F=h['b'][group]; N=_vnorm(X,F); vs=np.unique(F); wf=lambda b:WW[:,[c.bi[x] for x in ([b] if isinstance(b,str) else b) if x in c.bi]].sum(1); ok=np.zeros(len(X),bool); 
    class Wq: pass
    r=np.asarray(region(X[vs],N[vs],lambda b:wf(b)[vs]))
    if r.dtype==bool: ok[vs]=r; F=F[ok[F].all(1)]
    else:                                                   # signed region: clip the triangles for a clean hem
        g=np.full(len(X),-1.); g[vs]=r; g=np.where(np.abs(g)<1e-6,1e-6,g); I=g[F]>0; F0=F[I.all(1)]; mx=F[I.any(1)&~I.all(1)]; add,memo,nf=[],{},[]
        def cutp(a,b):
            t=(a,b) if a<b else (b,a)
            if t not in memo: memo[t]=len(X)+len(add); w=g[t[0]]/(g[t[0]]-g[t[1]]); add.append((t[0],t[1],w))
            return memo[t]
        for a,b,e in mx:
            q=[a,b,e]; s_=[g[x]>0 for x in q]; k=[i for i in range(3) if s_[i]!=s_[(i+1)%3] and s_[i]!=s_[(i+2)%3]][0]; a,b,e=q[k],q[(k+1)%3],q[(k+2)%3]; p1,p2=cutp(a,b),cutp(a,e)
            if g[a]>0: nf.append([a,p1,p2])
            else: nf+=[[p1,b,e],[p1,e,p2]]
        if add:
            i0,i1,w=[A(z) for z in zip(*add)]; w=w[:,None]; X=np.vstack([X,X[i0]*(1-w)+X[i1]*w]); N=np.vstack([N,N[i0]*(1-w)+N[i1]*w]); WW=np.vstack([WW,WW[i0]*(1-w)+WW[i1]*w])
        F=np.vstack([F0,A(nf,int).reshape(-1,3)])
    vs=np.unique(F); mp=np.full(len(X),-1); mp[vs]=np.arange(len(vs)); F=mp[F]; Y,Nn,Wx=X[vs].copy(),N[vs].copy(),WW[vs].copy()
    from scipy.sparse import coo_matrix; e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); 
    ed=np.sort(e,1); u,cn=np.unique(ed,axis=0,return_counts=True); bd=np.zeros(len(Y),bool); bd[u[cn==1].ravel()]=True
    for _ in range(sub):
        mid={}; Yl,Nl,Wl=[Y],[Nn],[Wx]; o=len(Y); u2,iv=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0,return_inverse=True); iv=iv.ravel().reshape(3,-1).T+o; Y=np.vstack([Y,Y[u2].mean(1)]); Nn=np.vstack([Nn,Nn[u2].mean(1)]); Wx=np.vstack([Wx,Wx[u2].mean(1)]); F=np.vstack([np.stack([F[:,0],iv[:,0],iv[:,2]],1),np.stack([iv[:,0],F[:,1],iv[:,1]],1),np.stack([iv[:,2],iv[:,1],F[:,2]],1),iv])
        u,cn=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0,return_counts=True); bd=np.zeros(len(Y),bool); bd[u[cn==1].ravel()]=True
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); L=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(Y),)*2).tocsr(); L.data[:]=1; dg=np.asarray(L.sum(1)).ravel()[:,None]+1e-9
    Z=Y+Nn*off
    for _ in range(smooth): Z=np.where(bd[:,None],Z,.5*Z+.5*(L@Z)/dg); d=((Z-Y)*Nn).sum(1); Z+=Nn*np.maximum(0,off*.55-d)[:,None]
    N2=_vnorm(Z,F); 
    if push is not None: Z=Z+N2*push(Z,N2)[:,None]; N2=_vnorm(Z,F)
    n=len(Z); T=np.vstack([Z,Z-N2*thick]); q=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); k=q[:,0]*(n+1.)+q[:,1]; kr=q[:,1]*(n+1.)+q[:,0]; q=q[~np.isin(k,kr)]; hem=np.vstack([np.stack([q[:,1],q[:,0],q[:,0]+n],1),np.stack([q[:,1],q[:,0]+n,q[:,1]+n],1)]); inner=bd; fi=F[bd[F].any(1)][:,::-1]+n; FF=np.vstack([F,hem,fi]); us=np.unique(FF); mp=np.full(2*n,-1); mp[us]=np.arange(len(us)); WW2=np.vstack([Wx,Wx])[us]; WW2/=WW2.sum(1)[:,None]+1e-9
    c.parts.append(dict(name=name,V=T[us],F=mp[FF],WW=WW2,paint=paint,bones=None,focus=(),dens=dens,bump=bump,crease=100,flesh=flesh,p=6,rigid=None,jaw=False,shade=1.)); return c
