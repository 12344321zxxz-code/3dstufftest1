"""cavern: the 55 m roost cavern with its five pillars and face-door cliff, sentry pillar, sand hall, jar closet, long corridor, ghostly battlefield, cave of silence.
Emptiness and scale: cold shafts from the roof, a chain of small crystal / fungus / lantern lights that pulls the eye east to the fires."""
from holelib import *
from holelib.world import *
from zones._softmoss import soft_moss,MP
FIRE=(1,.55,.22); LAMP=(1,.66,.32); COLD=(.55,.78,1); GREEN=(.45,1,.30); CYAN=(.25,.85,1); TEAL=(.22,.75,.70); GHOST=(.40,.66,1); VIOLET=(.62,.35,1)
def build(z):
    import props.arch as A, props.rocks as K, props.roots as RT, props.plants as PL, props.statues as ST, props.dungeon as D, props.trogs as TR, props.bones as BN, props.glade as GL, props.kitchen as KI
    from props._kit import two, block, rod, torus, panel, outline, chain
    r=np.random.default_rng(33); Bag=RT.Bag
    def opt(fn,*a,**k):
        try: return fn(*a,**k)
        except Exception as e: print('  (skipped',getattr(fn,'__name__',fn),repr(e)[:120],')'); return Mesh()
    # ------------------------------------------------------------ helpers
    def pp(name,x,y,q,yaw=0,rx=0,rz=0,**k):
        z.prop(name,x,y,q,yaw,rx,rz,**k)
    def fd(mat,x,q,w,d,yaw=0,a=None): z.put(decal(mat,w,d,.007+.001*(len(z.statics)%7)),x,0,q,yaw,area=a)
    def fdrape(mat,x,q,w,d,yaw=0,a=None,n=5,off=.014,top=1.0):
        c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); X,Z_=U.ravel()*w,W.ravel()*d; px,pz=x+X*c+Z_*s,q-X*s+Z_*c
        h,p,nn,_=RT.rays(np.stack([px,np.full(len(px),top),pz],1),np.tile([0,-1.,0],(len(px),1))); p=p+nn*(off+.001*(len(z.statics)%6)); b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,(j+1)*b+i,(j+1)*b+i+1,j*b+i+1]; ys=p[k][:,1]
                if h[k].all() and ys.max()-ys.min()<1.1*max(w,d)/n+.12: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,.5-W.ravel()],1)),0,0,0,area=a or area_at(x,q))
    def wdrape(mat,x,y,q,yaw_from,w,h,n=5,off=.02,a=None,rz=0,maxd=6):
        t=math.radians(yaw_from); d=np.array([math.sin(t),0,math.cos(t)]); right=np.array([-d[2],0,d[0]]); U,W=np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1)); c,s=math.cos(math.radians(rz)),math.sin(math.radians(rz)); u,v=U.ravel()*w,W.ravel()*h
        O=np.array([x,y,q])+(u*c-v*s)[:,None]*right+(u*s+v*c)[:,None]*[0,1,0]; ht,p,nn,ds=RT.rays(O,np.tile(d,(len(O),1))); p=p-d*off+nn*off*.5; b=n+1; F=[]
        for j in range(n):
            for i in range(n):
                k=[j*b+i,j*b+i+1,(j+1)*b+i+1,(j+1)*b+i]
                if ht[k].all() and ds[k].max()<maxd and ds[k].max()-ds[k].min()<.5: F+=[[k[0],k[1],k[2]],[k[0],k[2],k[3]]]
        if F: z.put(Mesh().add(mat,p,F,np.stack([U.ravel()+.5,W.ravel()+.5],1)),0,0,0,area=a or area_at(x,q))
    def wall(x,q,yaw_from,h,off=0): return z.on_wall(x,q,yaw_from,h,off)
    def wd(mat,x,q,yaw_from,h,w,ht,rz=0,a=None):
        X,Y,Z,yw=wall(x,q,yaw_from,h); z.put(quad(mat,(-w/2,-ht/2,0),(w/2,-ht/2,0),(w/2,ht/2,0),(-w/2,ht/2,0),uv='fit').rot(0,0,rz).move(0,0,.010+.0012*(len(z.statics)%6)),X,Y,Z,yw,area=a or area_at(x,q))
    def solid(x,q,rad,h,y=0,surf='stone'): z.cyls.append(dict(c=np.array([x,y+h/2,q]),r=float(rad),hh=h/2,q=[0,0,0,1],surface=surf))
    def torch(x,q,yaw_from,h=1.75,power=9,a=None,col=FIRE):
        X,Y,Z,yw=wall(x,q,yaw_from,h); z.put(opt(TR.torch_wall,len(z.lights)),X,h-.62,Z,yw,area=a); t=math.radians(yw); fx,fz=X+math.sin(t)*.17,Z+math.cos(t)*.17
        z.light(X+math.sin(t)*.26,h+.10,Z+math.cos(t)*.26,col,power,.06,'F',.24,7,'torch'); z.fx('flame',fx,h-.02,fz,(.13,.24,.13)); z.sound('candle_flutter',fx,h,fz,.35,1.2); wd('decal_soot',x,q,yaw_from,h+.6,.6,.8,a=a)
    def lamp(name,x,y,q,power=7,yaw=0,col=LAMP,a=None,fly=.16,**k):
        """standing lit lantern (movable) with its light"""
        pp(name,x,y,q,yaw,area=a,**k); y0=y if y is not None else z.floor(x,q); z.light(x,y0+fly+.06,q,col,power,.05,'F',.20,6,'lantern'); z.fx('flame',x,y0+.10,q,(.03,.055,.03))
    def hanglamp(x,q,top,drop=.55,power=7,a=None,lit=True,name='lantern_iron',col=LAMP):
        hb=prop_mesh(name).bounds()[1][1]; y=top-drop; z.put(chain('iron_chain',[(0,0,0),(0,drop,0)],.09,.05,.008,len(z.props)),x,y,q,area=a); pp(name,x,y-hb+.02,q,r.uniform(0,90),area=a,hang=True)
        if lit: z.light(x,y-hb+.14,q,col,power,.05,'F',.20,6,'lantern'); z.fx('flame',x,y-hb+.08,q,(.03,.055,.03))
    def glow(x,y,q,col,p,halo=.35): z.light(x,y,q,col,p,.12,'A',halo*.42,4,'glow')
    def fungi(x,q,seed,size=1.,power=2.6,col=(.35,1,.62),a=None,y=None):
        yy=z.floor(x,q) if y is None else y; z.put(opt(PL.mushroom_cluster,seed,'glow',7,size,.2*size),x,yy,q,seed*50,area=a); glow(x,yy+.32*size,q,col,power,.30)
    def crystal(x,q,seed,size=.5,power=3.4,col=CYAN,a=None,n=7,yaw=None,y=None,base='cave_wall'):
        yy=z.floor(x,q)-.03 if y is None else y; z.put(opt(K.crystal_cluster,seed,size,n,'crystal_blue',base),x,yy,q,seed*77 if yaw is None else yaw,col='cyl' if size>.35 else None,area=a,surface='stone'); glow(x,yy+size*1.15,q,col,power,.45)
    def skylight(x,q,a,rad=.20,L=1.0,power=300,col=COLD,sx=1.8,seed=0,shaft=None,lvl=.5):
        """rocky chimney under the roof with a cold light in it: throws a real pool of light"""
        g=np.random.default_rng(seed+5); th=np.linspace(0,2*math.pi,15)[:-1]; top=min(z.ceil(x+dx,q+dz) for dx,dz in((0,0),(.4,0),(-.4,0),(0,.4),(0,-.4))) if L>.5 else z.ceil(x,q); rings=[]
        for (R,y,j) in ((rad*2.9,top+.45,.10),(rad*2.5,top-L*.45,.10),(rad*1.9,top-L,.14),(rad*1.05,top-L*.93,.05),(rad*.95,top-L*.4,.04),(rad*1.3,top-.02,.04)):
            n=1+j*2.2*np.array([noise3(np.array([[math.cos(t)*1.7+seed*3,math.sin(t)*1.7,y*.8]]))[0] for t in th]); rings.append(np.stack([x+np.cos(th)*R*sx**.5*n,y+j*1.2*np.sin(th*3+seed)*(L>.5),q+np.sin(th)*R/sx**.5*n],1))
        V=np.vstack(rings); k=len(th); F=[]
        for i in range(len(rings)-1):
            for j in range(k): a0,b0,c0,d0=i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j; F+=[[a0,b0,c0],[a0,c0,d0]]
        m=Mesh().add('cave_wet' if is_cave(a) else 'statue_dark',V,np.array(F),np.zeros((len(V),2))); T=V[np.array(F)][:k*2]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m=m if (nn*(T.mean(1)-[x,top,q])).sum()>0 else m.flip()
        z.put(m.boxuv(),0,0,0,area=a); y=top-max(.10,L*.22); z.light(x,y,q,col,power,.05,'A',.40 if L>.5 else 0,12,'sky',glow=L>.5)
        H=top-L; z.fx('shaft',x,H,q,(1.0+rad*2,H-.05,1.0+rad*2),tuple(c*lvl for c in col),1.2 if shaft is None else shaft); L>.5 and z.fx('motes',x,H*.45,q,(1.2,H*.8,1.2),col,1.0); return H
    def frame(did,style='stone',seed=0,d=None,h=None):
        Q=DOORS[did]; x0,q0,x1,q1=Q['W'].bounds; ax=Q['axis']=='x'; w=(q1-q0) if ax else (x1-x0); t=(x1-x0) if ax else (q1-q0); z.put(A.door_frame(w,h or Q['h'],d or t,style,seed),(x0+x1)/2,0,(q0+q1)/2,90 if ax else 0,area=next(a for a in z.ids if AREAS[a]['W'].distance(Q['W'])<.05))
    skel_=lru_cache(None)(lambda s: opt(lambda:GL.simp(ST.black_skeleton(s,'guard'),{'obsidian':.28})))
    def skeleton(x,q,yaw,s,a,y=0): z.put(skel_(s),x,y,q,yaw,area=a); solid(x,q,.24,1.8,y,'bone')
    def scat(names,cx,cq,rad,n,seed=0,a=None,tilt=5,y=None,mind=.17,path=None,pr=.45):
        """a little story: things dropped around a point, densest in the middle"""
        R=np.random.default_rng(seed+91); a=a or area_at(cx,cq); W=AREAS[a]['W'].buffer(-.16); got=[]
        for i in range(n):
            for _ in range(24):
                an=R.uniform(0,6.283); d=rad*R.random()**.75; x,q=cx+d*math.cos(an),cq+d*math.sin(an)
                if W.contains(Point(x,q)) and (path is None or path.distance(Point(x,q))>pr) and all((x-u)**2+(q-v)**2>mind**2 for u,v in got): break
            else: continue
            nm=names[i%len(names)]
            if nm in PROPS: got.append((x,q)); z.prop(nm,x,(y(x,q) if callable(y) else y),q,R.uniform(0,360),R.uniform(-tilt,tilt),R.uniform(-tilt,tilt),area=a)
    # ------------------------------------------------------------ rock strata that follow the real walls
    def strata(line,ys,dep,a='a33',seed=0,step=.5,xr=(-99,99),mat='cave_wall',thick=1.,col=False,vis=None):
        """irregular ledges along a wall line (shapely ring / line) at heights ys, sunk into the raycast wall; they swell and fade out"""
        L=line.length; n=max(4,int(L/step)); s=np.linspace(0,L,n); P0=np.array([line.interpolate(t).coords[0] for t in s]); T=np.gradient(P0,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.stack([-T[:,1],T[:,0]],1); W=AREAS[a]['W']; i=n//2
        flip=np.mean([W.contains(Point(p+m*.25)) for p,m in zip(P0,N)])<.5; N=-N if flip else N; b=Bag()
        for li,(y,dp) in enumerate(zip(ys,dep)):
            yy=y+.45*noise3(np.stack([s*.16+seed*3.3,s*0+li*7.1,s*0],1))+.10*noise3(np.stack([s*.9,s*0+li,s*0+seed],1)); O=np.stack([P0[:,0]+N[:,0]*.55,yy,P0[:,1]+N[:,1]*.55],1); D_=np.stack([-N[:,0],N[:,0]*0,-N[:,1]],1); h,p,_,ds=RT.rays(O,D_,1.9)
            hu,pu,_,du=RT.rays(O,np.tile([0,1.,0],(n,1)),12.); ok=h&(np.where(hu,du,0)>.35)&(P0[:,0]>xr[0])&(P0[:,0]<xr[1]); d=dp*np.clip(.30+1.25*noise3(np.stack([s*.42+seed*5+li*13,s*0,s*0+li],1)),-.35,1.15)
            sec=[(-.35,.30,0),(.42,.15,1),(.84,.09,1),(1.0,0,1),(.86,-.13,1),(.45,-.26,1),(-.35,-.55,0)]; k=len(sec); V=np.zeros((n,k,3))
            for j,(o,u,f) in enumerate(sec):
                nz=noise3(np.stack([s*2.3+j*4.4,s*0+li*3.1,s*0+seed],1)); oo=(o*d if f else np.full(n,o))+f*.07*nz*np.sign(d+.02)-(d<0)*.12; V[:,j]=np.stack([p[:,0]+N[:,0]*oo,p[:,1]+u*thick*(.7+.6*np.clip(d/dp,0,1))+.05*nz,p[:,2]+N[:,1]*oo],1)
            F=[]
            for i in range(n-1):
                if not(ok[i] and ok[i+1]) or np.linalg.norm(p[i]-p[i+1])>step*2.4 or max(d[i],d[i+1])<0: continue
                for j in range(k-1): q0,q1,q2,q3=i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1; F+=[[q0,q1,q2],[q0,q2,q3]]
            if not F: continue
            F=np.array(F); v=V.reshape(-1,3); t=v[F]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ref=np.stack([N[:,0],N[:,0]*0+.2,N[:,1]],1)[F[:,0]//k]; F=F if (nn*ref).sum()>0 else F[:,::-1]; b.add(Mesh().add(mat,v,F,np.zeros((len(v),2))))
        m=b.mesh()
        if m.parts: z.put(m.boxuv(),0,0,0,area=a,col='mesh' if col else None)
    def pool(x,q,rx,rz,seed,a='a33'):
        """shallow rimstone pool: dark bed, still water, dripstone lip you can step over"""
        g=np.random.default_rng(seed); th=np.linspace(0,2*math.pi,25)[:-1]; R=1+.24*noise3(np.stack([np.cos(th)*1.4+seed,np.sin(th)*1.4,th*0],1))+.08*np.sin(th*5+seed); ex,ez=np.cos(th)*R*rx,np.sin(th)*R*rz; y=max(z.floor(x+u,q+v) for u,v in((0,0),(rx*.5,0),(-rx*.5,0),(0,rz*.5),(0,-rz*.5)))
        poly=np.stack([ex,ez],1)
        for mat,yy in (('cave_wet',.012),('water_still',.045)):
            t=tile(mat); V=np.vstack([[0,yy,0],np.stack([poly[:,0]*.55,th*0+yy,poly[:,1]*.55],1),np.stack([poly[:,0],th*0+yy,poly[:,1]],1)]); k=len(th); F=[[0,1+(j+1)%k,1+j] for j in range(k)]+[f for j in range(k) for f in ([1+j,1+(j+1)%k,1+k+(j+1)%k],[1+j,1+k+(j+1)%k,1+k+j])]; F=np.array(F); T=V[F]; up=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]; F[up<0]=F[up<0][:,::-1]; z.put(Mesh().add(mat,V,F,V[:,[0,2]]/t),x,y,q,area=a)
        P=np.stack([np.append(ex,ex[0]),np.zeros(25)+.012,np.append(ez,ez[0])],1); rr=.05+.028*np.sin(np.linspace(0,1,25)*math.pi*6+seed); z.put(RT.limb('stalactite',P,rr,6,seed,cap=False,lobe=.05,knot=.35,flat=1.),x,y,q,area=a)
        for i in range(3): t=g.uniform(0,6.28); z.put(K._peb(int(g.integers(6)),'cave_wall').scale(g.uniform(.08,.17)),x+math.cos(t)*rx*g.uniform(1.0,1.15),y,q+math.sin(t)*rz*g.uniform(1.0,1.15),area=a)
        return y
    def boulder(x,q,size,seed,moss=0.,a='a33',tris=170,squash=.75,yaw=0,y=None,mat='cave_wall',col='mesh',rz=0): z.put(K.rock_big(seed,size,mat,tris,squash,1.,moss),x,y,q,yaw,rz=rz,col=col,area=a,surface='stone')
    def patchrope(p0,p1,sag,n=9,rad=.014,mat='rope'):
        t=np.linspace(0,1,n); P=np.outer(1-t,p0)+np.outer(t,p1); P[:,1]-=sag*4*t*(1-t); return tube(mat,P,rad,5,False)
    # ================================================================ doorways this zone owns
    for i,(k,st,d) in enumerate((('d22_38','stone',None),('d38_55','stone',None),('d36s','stone',None),('d36_38','stone',None))): frame(k,st,i+2,d)
    # ================================================================ a33  the roost
    a='a33'; W33=AREAS[a]['W']; ext=W33.exterior; pil=[LineString(g.coords) for g in W33.interiors]
    z.mood(a,(.010,.024,.029),5,52,'amb_cavern',.95)
    strata(ext,(2.7,3.9,5.2,6.6,7.8),(.34,.52,.62,.70,.60),seed=1,step=.72,xr=(-16,34.0)); strata(ext,(.55,1.35),(.24,.15),seed=9,step=.7,xr=(-13.8,33.6),thick=.8)
    for i,ring in enumerate(pil): strata(ring,(.5,2.5,4.1,5.7,7.2),(.24,.36,.46,.52,.55),seed=20+i,step=.7)
    cl=LineString([P(1748,1108),P(1748,1350)]); strata(cl,(5.5,6.6,7.7),(.5,.65,.6),seed=40,step=.45)
    K.stalactite_field(z,a,38,3,.4,2.7,mites=.12,thick=1.25)
    for i,(px,py,L,R) in enumerate(((985,1292,3.1,.30),(1130,1215,2.6,.27),(1305,1300,3.4,.33),(1490,1175,3.0,.30),(1700,1150,2.7,.28),(1680,1325,3.3,.34))): x,q=P(px,py); z.put(K.stalactite(L,R,i+4),x,z.ceil(x,q)+.05,q,i*70,area=a)
    K.pebble_scatter(z,a,90,5); MP(z,a,12,2,size=(.25,.7),where='wall|floor',ymax=2.6,hang=False)
    # --- west: the last breath of the root faces, green and warm
    x,q=P(594,1281); z.put(opt(RT.root_arch,1.35,2.0,.45,3,4,.075),x,0,q,90,area=a)
    RT.roots_on_walls(z,a,9,7,(.02,.06),box=(-20.6,25,-14.8,28.5),tendrils=False,length=(1.,2.6)); MP(z,a,9,5,True,(.16,.42),box=(-20.6,24.5,-13.4,28.5)); K.stalactite_field(z,a,9,8,.15,.5,mites=0,box=(-19.6,25,-15,28.5))
    glow(*(lambda p:(p[0],1.25,p[1]+.5))(P(612,1278)),GREEN,3.2,.5); glow(*(lambda p:(p[0],.5,p[1]))(P(655,1290)),GREEN,1.8,.35); None
    z.fx('mist',-18.3,.25,26.6,(4.5,.6,1.6),(.6,1,.5),.9); z.fx('fireflies',-18,1.1,26.7,(4,1.2,1.2),(.6,1,.35),.7); z.sound('moss_hum',-18.3,1.,26.7,.6,2); z.sound('root_creak',-20,1.8,26.6,.5,2)
    # --- mouths of the three stone passages
    X,Q=P(700,1236); z.put(A.arch_portal(1.12,2.42,.5,'stone',4,fill=(1.52,3.05)),X,0,Q-.2,0,area=a)
    X,Q=P(1281.5,1160); z.put(A.arch_portal(1.0,2.0,.45,'stone',6,fill=(1.38,2.44)),X,0,Q-.2,0,area=a)
    X,Q=P(1056,1192); z.put(A.arch_portal(1.12,2.42,.5,'pale',8,fill=(1.52,3.05)),X,0,Q-.2,0,area='c36')
    for px,py,s,sd in ((678,1244,.7,1),(724,1246,.6,2),(1034,1201,.75,3),(1080,1199,.7,4),(1261,1170,.65,5),(1302,1168,.7,6)): boulder(*P(px,py),s,sd,.45)
    # the shell is open above those three mouths (cave wall bulging over a stone passage gets cut): close it with real rock
    for (xa,xb,qw,y0_) in ((684,716,1236,3.0),(1267,1296,1160,2.40),(1040,1072,1192,3.0)):
        X0=P(xa,0)[0]-.32; X1=P(xb,0)[0]+.32; qq=P(0,qw)[1]; top=9.4; g=grid('cave_wall',X1-X0,top-y0_,7,16).rot(90,0,0)
        def fn(v,X0=X0,X1=X1,qq=qq,y0_=y0_,top=top): w=np.stack([v[:,0]+(X0+X1)/2,v[:,1]+(top+y0_)/2,v[:,2]*0+qq],1); e=np.clip((w[:,1]-y0_)/.5,0,1); w[:,2]+=.05+e*(.20*noise3(w*1.3+7)+.10*noise3(w*3.1)); return w
        m=g.map(fn).boxuv(); z.shell(m,a)
    # --- broken cart by the south wall, first beat
    def wheel(R=.34):
        m=torus('wood_dark',R,.032,16,6,'z')+torus('iron_rust',R+.028,.012,16,4,'z')+cyl('wood_dark',.06,.13,10,bevel=.012).rot(90,0,0).move(0,0,-.065)
        for i in range(8): t=i*math.pi/4; m+=rod('wood_grey',(math.cos(t)*.05,math.sin(t)*.05,0),(math.cos(t)*R,math.sin(t)*R,0),.017,5)
        return m
    c=Mesh()
    for i in range(5): c+=box('wood_grey',1.45,.032,.150,.006).jitter(.006,3,i).move(r.uniform(-.03,.03),.40,-.32+i*.16)
    for s in (-1,1):
        for k in range(2): c+=box('wood_rough',1.42-(k==1)*.25*(s>0),.15,.028,.006).jitter(.006,3,s+k).move(-.1*(k==1)*(s>0),.45+.17*k,s*.40)
        c+=rod('wood_dark',(-1.75,.34,s*.24),(.7,.40,s*.30),.032,7); c+=box('iron_rust',.04,.36,.012,.003).move(-.5,.42,s*.42)+box('iron_rust',.04,.36,.012,.003).move(.5,.42,s*.42)
    c+=box('wood_rough',.028,.30,.80,.006).move(.71,.44,0)+rod('iron_rust',(0,.34,-.56),(0,.34,.50),.022,7)+wheel().move(0,.34,-.52)
    cx,cq=P(822,1284); z.put(c.rot(0,0,0).move(0,.0,0),cx,.02,cq,8,rx=13,rz=-7,area=a); z.solid(cx,0,cq+.05,1.5,.72,.85,8,'wood'); z.put(wheel(),cx-1.15,.045,cq-.55,30,rx=-88,area=a)
    for i in range(7): z.put(K._xtal(r.uniform(.08,.2),.022,i,'crystal_blue').rot(z=r.uniform(60,100)),cx+r.uniform(-.5,.4),.47+.02*i,cq+r.uniform(-.2,.2),r.uniform(0,360),area=a)
    glow(cx,.86,cq,CYAN,2.0,.35); scat(['rock_small_a','crystal_shard','rock_small_b','pickaxe','stone_small','crystal_shard','bucket_iron','coin_silver'],cx-1.2,cq-.35,.8,12,3,a); fdrape('decal_bootprints',cx-1.6,cq-1.1,.6,1.2,80); lamp('lantern_iron',cx+1.05,None,cq-.05,5,a=a)
    # --- first pillar with the inscription, tended by somebody
    sx,sy,sq,syaw=wall(P(880,1263)[0],P(0,1263)[1],90,1.42,0); t=math.radians(syaw); n0,n1=math.sin(t),math.cos(t)
    z.put(block('statue_stone',1.24,.80,.34,.035,4,.012,chip=.03).move(0,-.40,-.02)+quad('sign_delve',(-.54,-.27,.158),(.54,-.27,.158),(.54,.27,.158),(-.54,.27,.158),uv='fit')+block('statue_dark',1.36,.10,.42,.02,5,.006).move(0,-.50,0),sx,1.42,sq,syaw,area=a); z.trigger('sign',p=[sx+n0*.2,1.42,sq+n1*.2],r=.6,text='Delve deep.')
    ax_,aq=sx+n0*.42,sq+n1*.42; z.put(block('cave_wall',.95,.34,.42,.05,9,.02,chip=.04),ax_,0,aq,syaw,col='box',area=a); cc=D.candle_tops(6,2,1.25); z.put(D.candle_cluster(6,2,'wax_white',1.25),ax_,.34,aq,area=a)
    for u,h,v in cc[:4]: z.fx('flame',ax_+u,.34+h,aq+v,(.03,.06,.03))
    z.light(ax_+n0*.12,.72,aq+n1*.12,LAMP,4.5,.06,'F',.22,5,'candles'); pp('coin_gold',ax_+n1*.3,.34,aq-n0*.3); pp('coin_silver',ax_+n1*.36,.34,aq-n0*.33); pp('statuette_unicorn',ax_-n1*.32,.34,aq+n0*.32,syaw); pp('bone_long',ax_+n0*.5,None,aq+n1*.5,40); fdrape('decal_wax',ax_+n0*.35,aq+n1*.3,.5,.4)
    # --- pool under the first shaft
    sxA,sqA=P(992,1250); skylight(sxA,sqA,a,.20,1.0,330,COLD,2.0,1); py_=pool(*P(990,1262),1.25,.95,3); z.fx('drip',*(lambda p:(p[0],z.ceil(*p)-.1,p[1]))(P(990,1262)),(.4,0,.4),rate=1.4); z.sound('drip_cave',sxA,.5,sqA,.9,3)
    z.fx('mist',sxA,.3,sqA+.4,(5,.8,4),COLD,.9); 
    for px,py,L,R,sd in ((968,1234,.95,.17,1),(977,1225,.55,.11,2),(1016,1290,1.2,.20,3),(1006,1299,.6,.12,4),(1024,1225,.7,.14,5)): x,q=P(px,py); z.put(K.stalagmite(L,R,sd),x,None,q,sd*60,area=a); solid(x,q,R*1.2,L*.8)
    fungi(*P(912,1233),3,1.1,2.4); boulder(*P(1010,1308),.95,7,.5); boulder(*P(935,1290),.6,8,0.); boulder(*P(948,1240),.55,3,.3)
    # --- explorers' camp, left in a hurry
    ex,eq=P(1108,1304); L=2.0; wd_=1.45; nu,nv=11,14; u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv)); u=u.ravel();v=v.ravel(); H=1.18-.42*np.clip(u-.35,0,1)**1.2-.09*np.sin(np.pi*np.clip(u/.9,0,1)); av=np.abs(v)
    y=H*(1-av**.92)-.10*np.sin(np.pi*av)*(.6+.5*u)+.022*np.sin(u*19+v*5)*av; V=np.stack([(u-.5)*L+.03*np.sin(v*9),np.maximum(y,.004),v*wd_/2*(1+.10*(av>.9)*np.sin(u*23))],1); F=[]
    for j in range(nv-1):
        for i in range(nu-1): k=j*nu+i; F+=[[k,k+nu,k+nu+1],[k,k+nu+1,k+1]]
    tc=tile('cloth_sack'); tent=two(Mesh().add('cloth_sack',V,F,np.stack([u*L/tc,v*wd_*.8/tc],1)))
    tent+=rod('wood_rough',(-L/2-.02,0,.02),(-L/2-.02,1.24,0),.022,6)+rod('wood_rough',(L/2-.35,0,.05),(L/2-.02,.74,0),.022,6)+tube('rope',[(-L/2-.02,1.2,0),(-L/2-.75,.02,.1)],.008,4)+tube('rope',[(L/2,.74,0),(L/2+.6,.02,-.1)],.008,4)
    for X_,Q_ in ((-L/2-.75,.1),(L/2+.6,-.1)): tent+=rod('wood_dark',(X_,-.05,Q_),(X_-.03,.14,Q_),.014,5)
    flap=grid('cloth_sack',.62,.95,4,6,lambda X,Z:.05*np.sin(X*9)+.03*np.sin(Z*7+X*4)).rot(78,0,0).move(0,.50,0); tent+=two(flap).rot(0,-62,0).move(-L/2-.10,.0,.42)
    z.put(tent,ex,0,eq-.12,-62,area=a); z.solid(ex+.08,0,eq+.05,1.4,.8,.85,-62,'cloth'); z.put(opt(GL.bedroll_open,1,1.6,.6),ex-.05,.012,eq-.22,28,area=a)
    lx,lq=ex-1.35,eq-.35; pp('crate',lx,None,lq+.25,12); lamp('lantern_brass',lx+.06,.555,lq+.22,8,20,a=a); pp('mug',lx-.16,.555,lq+.36); pp('parchment',lx-.10,.555,lq+.12,35); pp('crate_small',lx+.05,None,lq-.32,-20); pp('barrel',lx-.55,None,lq+.55,0); pp('backpack',ex+1.35,None,eq+.35,-60); pp('rope_coil',ex+1.0,None,eq-.55,30)
    fx_,fq=P(1160,1296); z.put(opt(GL.firepit,2,.36),fx_,0,fq,20,area=a); z.put(lathe('ember',[(0,.055),(.10,.05),(.16,.03)][::-1],9).jitter(.02,9,1),fx_,.02,fq,area=a); z.light(fx_,.24,fq,(1,.38,.12),2.6,.1,'F',.25,3,'embers'); z.fx('embers',fx_,.08,fq,(.25,.9,.25),rate=.5); z.fx('smoke',fx_,.12,fq,(.2,2.2,.2),(.7,.75,.8),.35); z.sound('fire_crackle',fx_,.2,fq,.25,1.2)
    for s in range(3): t=s*2.094+.4; z.put(rod('iron_rust',(math.cos(t)*.42,-.02,math.sin(t)*.42),(math.cos(t)*.02,1.02,math.sin(t)*.02),.011,5),fx_,0,fq,area=a)
    z.put(chain('iron_chain',[(0,0,0),(0,.36,0)],.07,.045,.006,1),fx_,.62,fq,area=a); pp('bucket_iron',fx_,.32,fq,0,hang=True)
    pp('stool_small',fx_+.75,None,fq+.2); pp('book_open',fx_+.55,None,fq-.45,70); pp('bowl_wood',fx_-.55,None,fq-.35); pp('spoon',fx_-.42,None,fq-.42,60); pp('boot_leather',ex-.95,None,eq-.75,50); pp('boot_leather',fx_+.9,None,fq-.55,170,0,86); pp('shovel',ex+.35,None,eq-.75,15); scat(['bone_rib','stone_small','bottle_wine','cork_x','glade_log','mushroom_a'],fx_,fq,.9,9,8,a,mind=.25)
    fdrape('decal_mud',ex+.8,eq-.6,2.0,1.5,30); fdrape('decal_bootprints',fx_-.3,fq-1.1,.6,1.2,-60); fdrape('decal_soot',fx_,fq,1.3,1.3)
    X,Y,Q,yw=wall(ex+1.9,eq-.4,0,3.0); z.put(tube('rope',spline([(0,5.2,.10),(.02,3.5,.16),(-.03,1.8,.12),(.02,.5,.18),(.10,.03,.25),(.32,.02,.35)],18),.016,6),X,0,Q,yw,area=a)
    # --- north wall opposite: crystals, then the passage light
    crystal(*P(1130,1194),3,.55,4.2); None
    # --- delvers' works: ladder scaffold on the third pillar, broken rope bridge to the sentry pillar
    bx,bq=11.35,24.9; S=Mesh(); H=4.55
    for u_,v_ in ((0,-.55),(1.05,-.55),(0,.55),(1.05,.55)): S+=RT.limb('wood_grey',[(u_+r.normal(0,.02),-.05,v_),(u_+r.normal(0,.03),H*.35,v_+r.normal(0,.03)),(u_,H*.7,v_),(u_+r.normal(0,.03),H+r.uniform(.25,.85),v_)],[.062,.055,.05,.042],7,int(u_*9+v_*5)+3,knot=.12); solid(bx+u_,bq+v_,.07,H,0,'wood')
    for yb in (1.6,3.1,H-.10):
        for v_ in (-.55,.55): S+=rod('wood_grey',(-.18,yb,v_+.05),(1.25,yb+r.uniform(-.04,.04),v_+.05),.036,6)
        for u_ in (0,1.05): S+=rod('wood_grey',(u_+.05,yb+.05,-.72),(u_+.05,yb+.05,.72),.034,6)
        for u_ in (0,1.05):
            for v_ in (-.55,.55): S+=torus('rope',.066,.013,8,4,'y').move(u_,yb,v_)
    S+=rod('wood_grey',(0,.3,-.6),(1.05,1.65,-.6),.026,5)+rod('wood_grey',(1.05,1.7,.6),(0,3.0,.6),.026,5)+rod('wood_grey',(1.10,1.75,-.5),(1.1,3.05,.5),.026,5)
    for i in range(6): S+=box('wood_grey',.165,.035,1.5-.3*(i==4),.006).jitter(.008,3,i).rot(0,r.uniform(-4,4),r.uniform(-2,2)).move(.02+i*.19,H,r.uniform(-.06,.06))
    for s in(-1,1): S+=RT.limb('wood_rough',[(1.30+.10,0,s*.2-.05),(1.12,H*.5,s*.2-.05),(.98+.12,H+.5,s*.2-.05)],[.030,.028,.026],6,s+2,knot=.1)
    for i in range(15):
        yb=.3+i*.29
        if i in(4,9,10): continue
        X_=np.interp(yb,[0,H*.5,H+.5],[1.40,1.12,1.10]); S+=rod('wood_rough',(X_,yb,-.28),(X_,yb+(.10 if i==7 else 0),.18),.017,5)
    z.put(S,bx,0,bq,0,area=a); hanglamp(bx+1.18,bq-.50,H-.14,.55,10,a)      # somebody still lights the lamp up here
    crystal(7.2,25.85,5,.62,4.6)
    e0=np.array([12.45,H+.08,24.9]); e1=np.array([wall(13.6,24.3,90,4.4)[0]+.15,4.4,24.3]); B=Mesh()
    for s in(-1,1):
        o=np.array([0,0,s*.30]); B+=patchrope(e0+o+[0,.80,0],e1+o+[0,.75,0],.42,12,.013) if s<0 else tube('rope',spline([e0+o+[0,.8,0],e0+o+[.45,.2,.02],e0+o+[.62,-.75,.05],e0+o+[.60,-1.5,.0]],12),.013,5)
        B+=tube('rope',spline([e0+o,e0+o+[.55,-.28,0],e0+o+[.95,-1.0,0],e0+o+[1.02,-2.0,s*.04]],14),.016,5); B+=tube('rope',spline([e1+o,e1+o+[-.14,-.7,0],e1+o+[-.18,-1.5,.03],e1+o+[-.15,-2.1,s*.06]],10),.016,5)
    for i,(d_,ang) in enumerate(((.12,-8),(.32,-22),(.52,-34),(.86,-62),(.98,-80))): B+=box('wood_grey',.15,.028,.70,.005).rot(r.uniform(-5,5),r.uniform(-7,7),ang).move(*(e0+[d_,-.04-1.1*d_**2.4,0]))
    B+=box('wood_grey',.15,.028,.68,.005).rot(20,5,-88).move(*(e0+[1.03,-1.75,-.05]))
    for i,d_ in enumerate((.18,.42,.95,1.25,1.95)): B+=box('wood_grey',.028,.15,.66,.005).rot(r.uniform(-14,14),r.uniform(-8,8),4).move(*(e1+[-.14-.03*d_,-d_,r.uniform(-.03,.03)]))
    z.put(B,0,0,0,area=a)
    for i in range(3): pp('plank',12.9+.5*i,None,25.8+.25*i,30+50*i)
    boulder(*P(1249,1294),.9,9,0.); boulder(*P(1262,1240),.5,2,.4); fungi(*P(1190,1292),9,1.3,2.8); scat(['bone_rib','pickaxe','rock_small_c','torch_dead','skull_rat'],12.9,26.9,.9,8,5,a)
    # --- under the roosts: guano, streaks, tiny bones
    sxB,sqB=P(1303,1262); skylight(sxB,sqB,a,.17,1.0,260,COLD,2.6,4)
    for px,py,R,sd in ((1303,1310,.85,1),(1218,1302,.55,2),(1480,1215,.62,4),(880,1298,.42,5)): x,q=P(px,py); z.put(D.guano_mound(R,sd,R*.42),x,0,q,sd*50,col='mesh',area=a,surface='dirt')
    for i,(px,py,w_) in enumerate(((1303,1300,2.6),(1230,1300,1.7),(1480,1220,2.2),(880,1290,1.6),(1290,1200,1.8),(1110,1240,1.7),(1600,1300,2.0),(1400,1310,1.5),(800,1255,1.6),(1690,1310,1.8))): fdrape('decal_guano' if i%3 else 'decal_ammonia',*P(px,py),w_,w_*.8,i*67,a)
    for i,(px,py,yf,h_) in enumerate(((1303,1320,0,2.2),(1220,1310,0,3.),(1500,1215,90,2.6),(1475,1230,270,2.4),(1290,1245,270,2.8),(880,1295,0,2.))): wdrape('decal_guano',*(lambda p:(p[0],h_,p[1]))(P(px,py)),yf,1.0,2.0,a=a,rz=180)
    scat(['bone_vertebra','bone_rib','skull_rat','bone_jaw','bone_long','mummified_rat'],*P(1318,1296),1.0,9,12,a); z.sound('bats_rustle_far',13,8,25.5,.7,5); z.sound('bats_rustle_far',22,8,24,.5,5)
    # --- sentry pillar seen from outside: algae, the eye slit, stepping stones
    wx,wy,wq,wyw=wall(P(1322,1220)[0],P(0,1219)[1],90,1.52,0); slit=block('statue_dark',.58,.30,.22,.03,3,.01).move(0,-.15,-.06)+box('coal',.36,.075,.02,.002).move(0,-.045,.048)+block('statue_dark',.66,.07,.30,.02,5,.006).move(0,.14,-.03)+quad('glow_soft',(-.2,-.05,.062),(.2,-.05,.062),(.2,.05,.062),(-.2,.05,.062),uv='fit'); z.put(slit,wx,1.52,wq,wyw,area=a); t=math.radians(wyw); z.light(wx+math.sin(t)*.20,1.52,wq+math.cos(t)*.20,(1,.80,.45),.55,.02,'F',.07,2,'eye slit')
    MP(z,a,9,14,False,(.22,.6),'wall','algae',True,box=(14.6,22.0,21.3,28.2),ymax=3.4); sd=DOORS['s34']['W'].centroid
    for dq,w_,h_,sd_ in ((-.66,.6,1.9,1),(.62,.5,1.7,2)): X,Y,Q,yw=wall(14.2,sd.y+dq,90,1.5); z.put(opt(PL.algae_drape,w_,h_,sd_),X-.03,.35,Q,yw,area=a)
    z.put(block('cave_wall',1.45,.34,.62,.06,4,.03,chip=.05).jitter(.03,3,2),15.18,1.97,sd.y,-90,area=a); X=14.95; z.put(opt(PL.algae_drape,1.2,.42,4),X-.12,1.70,sd.y,-90,area=a)
    for i in range(3): fdrape('decal_slime',14.4-i*.55,sd.y+(-1)**i*.12,.55,.45,i*80,a)
    # --- south of the sentry: bones of somebody who climbed down
    x,q=P(1408,1333); z.put(opt(BN.skeleton_sitting,1,'leather'),x,None,q+.12,176,area=a); solid(x,q+.12,.28,.8,0,'bone'); pp('sword_rusty',x+.62,None,q-.05,60); pp('helmet_rusty',x-.55,None,q-.1,130); pp('coin_gold',x+.3,None,q-.65); pp('coin_gold',x+.38,None,q-.72); pp('bottle_wine',x-.7,None,q+.12); lamp('lantern_iron',x+.55,None,q-.42,3.2,a=a,col=(1,.5,.2)); fdrape('decal_blood_old',x,q-.4,1.0,.9,40,a)
    crystal(*P(1448,1300),7,.62,4.6,(.30,.70,1)); fungi(*P(1368,1296),12,1.,2.,(.4,1,.5)); fungi(*P(1430,1146),14,1.4,3.,(.35,1,.6)); None
    # --- a giant dripstone that came down
    x,q=P(1500,1288); g1=K.stalactite(2.3,.40,31).rot(0,0,0); z.put(g1.rot(0,0,96),x+1.0,.42,q+.35,-24,col='mesh',area=a,surface='stone'); z.put(K.stalactite(1.0,.22,32).rot(0,0,83),x-1.55,.20,q-.62,-60,col='mesh',area=a,surface='stone'); K.pebble_scatter(z,a,26,41,size=(.03,.14),near_wall=False,away=[]) if 0 else None
    fdrape('decal_crack_1',x+.3,q,2.4,2.4,30,a); scat(['stalactite_shard','rock_small_a','rock_small_c','stalactite_shard','rock_small_b'],x-.5,q-.3,1.1,11,14,a)
    sxC,sqC=P(1494,1240); skylight(sxC,sqC,a,.20,1.0,320,(.62,.82,1),2.2,8); pool(*P(1492,1158),1.15,.7,8); crystal(*P(1513,1150),12,.5,3.8); z.fx('mist',sxC,.3,sqC,(4,.8,7),COLD,1.); z.fx('drip',*(lambda p:(p[0],z.ceil(*p)-.1,p[1]))(P(1492,1158)),(.3,0,.3)); z.sound('drip_cave',*(lambda p:(p[0],.4,p[1]))(P(1492,1158)),.8,3)
    # --- fifth pillar flanks
    boulder(*P(1560,1335),1.25,4,.55,yaw=40); boulder(*P(1592,1338),.75,6,0.); boulder(*P(1585,1130),.95,5,.5); boulder(*P(1520,1250),.7,1,0.); fungi(*P(1610,1284),21,1.4,3.,(.30,1,.7)); crystal(*P(1560,1172),15,.42,2.6,n=6); crystal(*P(1536,1338),16,.5,3.,(.55,.45,1))
    for px,py,L_,R_,sd_ in ((1622,1336,1.3,.21,11),(1634,1341,.7,.13,12),(1610,1340,.5,.11,13),(1470,1155,.8,.15,14),(1376,1330,.6,.12,15),(1640,1128,1.0,.17,16)): x,q=P(px,py); z.put(K.stalagmite(L_,R_,sd_),x,None,q,sd_*60,area=a); solid(x,q,R_*1.2,L_*.8)
    pp('umbrella_broken',*(lambda p:(p[0],None,p[1]))(P(1585,1282)),40); fdrape('decal_puddle',*P(1580,1300),1.5,1.2,20,a); fdrape('decal_puddle',*P(1160,1235),1.4,1.1,120,a); fdrape('decal_puddle',*P(780,1258),1.2,1.0,200,a); fdrape('decal_puddle',*P(1340,1180),1.1,.9,70,a)
    # --- the cliff: three carved portals, fires, banners, the landing stone
    fx0=P(1748,0)[0]
    def portal(kind,k):
        Q=DOORS[{'bull':'d35n','jester':'d35m','lion':'d35s'}[kind]]; qc=Q['W'].centroid.y; w=Q['W'].bounds[3]-Q['W'].bounds[1]; T_='statue_stone'; m=Mesh()
        for s in(-1,1):
            m+=block('statue_dark',.62,.26,.66,.03,k+s,.006,chip=.03).move(s*.90,0,.14)+block(T_,.52,.16,.56,.03,k+s+3,.006).move(s*.90,.26,.13); y=.42
            for i in range(4): hh=(.62,.56,.60,.50)[i]; m+=block(T_ if (i+k)%3 else 'statue_dark',.42*(1-.02*i),hh-.008,.44,.022,k*9+i+s*4,.007,chip=.03 if i==2 else 0).move(s*.90+r.uniform(-.008,.008),y,.12+r.uniform(-.01,.012)); y+=hh
            m+=block('statue_dark',.56,.14,.60,.03,k+s+20,.006).move(s*.90,y,.14)
        m+=block(T_,2.40,.36,.58,.03,k+40,.008,seg=3,chip=.03).move(0,2.84,.12)+block('statue_dark',2.56,.13,.72,.03,k+41,.006,seg=2).move(0,3.20,.14)+panel('stone_wall',1.5,2.9,outline(w+.10,2.12,6,.06),.40).move(0,0,-.16)
        for s in(-1,1): m+=block(T_,.44,.62,.46,.04,k+50+s,.012,chip=.05).move(s*1.06,3.33,.10)+lathe('iron_rust',[(.08,0),(.10,.02),(.05,.06),(.15,.16),(.16,.20),(.13,.18),(0,.13)],10).move(s*1.06,3.95,.12)
        f=GL.simp(opt(getattr(ST,'face_'+kind),'statue_stone',1.62),{'statue_stone':.55}); m+=f.uvscale(.6).move(0,3.33,.06); z.put(m,fx0,0,qc,-90,area=a); jm=Mesh()
        for s in(-1,1): jm+=block('statue_dark',.24,1.95,.50,.025,k+s+80,.006,seg=2).move(s*(w/2+.115),0,0)
        z.put(jm+block('statue_dark',w+.46,.24,.52,.025,k+90,.006,seg=2).move(0,1.95,0)+A.threshold(w,.6,'stone_floor',k),Q['W'].centroid.x-.05,0,qc,90,area=a)
        for s in(-1,1): z.solid(fx0-.13,0,qc+s*.90,.60,2.9,.62); z.fx('fire',fx0-.12,4.10,qc+s*1.06,(.16,.30,.16),(1,.9,.8),.3)
        z.light(fx0-.95,3.35,qc,FIRE,5.5,.10,'F',0,6,'lintel lamps',glow=False)
        for i,(d_,w_) in enumerate(((.62,2.5),(.95,2.9))): z.put(block('stone_floor',w_,.05-.022*i,d_*2,.02,k+60+i,.004,seg=3),fx0-.05,0,qc,-90,area=a)
        fdrape('decal_scratches',fx0-.9,qc,.9,.9,k*50,a) if k==0 else None
        return qc
    qs=[portal(k,i) for i,k in enumerate(('bull','jester','lion'))]; f_=None
    def brazier(x,q,h=.78,power=26,s=1.):
        m=block('statue_dark',.66,.22,.66,.04,int(q*3)%50,.008,chip=.03)+block('statue_stone',.48,h-.22,.48,.05,int(q*5)%50+3,.01,chip=.04).move(0,.22,0); b0=h
        m+=lathe('iron_rust',[(.10,b0),(.13,b0+.03),(.07,b0+.08),(.17,b0+.17),(.31,b0+.31),(.33,b0+.40),(.30,b0+.40),(.26,b0+.31),(0,b0+.27)],14)
        for i in range(6): t=i*1.047; m+=rod('iron_rust',(math.cos(t)*.31,b0+.38,math.sin(t)*.31),(math.cos(t)*.36,b0+.52,math.sin(t)*.36),.012,4,.005)
        for i in range(9): t=i*2.4; m+=rock('ember' if i%3 else 'coal',.075,i%5,34).move(math.cos(t)*.055*i**.55,b0+.30,math.sin(t)*.055*i**.55)
        z.put(m,x,0,q,area=a); solid(x,q,.33,b0+.45); z.light(x,b0+.80,q,FIRE,power,.12,'F',.42,9,'brazier'); z.fx('fire',x,b0+.38,q,(.42,.62,.42)); z.fx('smoke',x,b0+.95,q,(.3,3.2,.3),(.5,.5,.55),.4); z.sound('fire_crackle',x,b0+.4,q,.7,2)
    for q,h,pw in (((qs[0]+qs[1])/2,.80,19),((qs[1]+qs[2])/2,.80,19)): brazier(fx0-.42,q,h,pw)
    brazier(fx0-.50,qs[2]+1.95,.45,10); brazier(fx0-.45,P(0,1116)[1]+.1,.45,8)
    def banner(mat,w,h,seed):
        nu,nv=8,16; g=np.random.default_rng(seed); u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); u=u.ravel();v=v.ravel(); rag=1-.20*np.abs(noise3(np.stack([u*7+seed*3,u*0,u*0],1)))-.10*(np.abs(u-.5)*2); Y=-v*h*np.where(v>.8,rag,1); X=(u-.5)*w*(1-.06*v)+.03*np.sin(v*6+seed); Z=.05*np.sin(u*12+v*2+seed)*(.4+v)+.04*np.sin(v*5+seed); t=tile(mat); F=[]
        for j in range(nv):
            for i in range(nu): k=j*(nu+1)+i; F+=[[k,k+nu+1,k+nu+2],[k,k+nu+2,k+1]]
        m=Mesh().add(mat,np.stack([X,Y,Z],1),F,np.stack([u*w/t,v*h/t],1)); 
        for s in(-1,1): i0=[(j*(nu+1)+(0 if s<0 else nu)) for j in range(nv+1)]; m+=tube('cloth_mustard',np.stack([X[i0],Y[i0],Z[i0]],1)[:-2],.014,4,False)
        return two(m)+rod('wood_dark',(-w/2-.14,.02,0),(w/2+.14,.02,0),.026,7)+sphere('brass',.045,8,6).move(-w/2-.16,-.02,0)+sphere('brass',.045,8,6).move(w/2+.16,-.02,0)
    for i,q in enumerate(((qs[0]+qs[1])/2,(qs[1]+qs[2])/2)):
        X=min(wall(31.5,q,90,yy)[0] for yy in(4.6,5.6,6.6)); z.put(banner('cloth_red_velvet',.82,2.9,i+2),X-.22,7.4,q,-90,area=a)
        for s in(-1,1): z.put(rod('iron_rust',(0,0,0),(.12,.6,0),.012,5),X-.2,7.4,q+s*.36,area=a)
    x,q=P(1700,1225); m=lathe('statue_dark',[(0,0),(1.28,0),(1.30,.02),(1.24,.052),(1.12,.055),(1.10,.044),(0,.044)][1:],30).jitter(.008,4,2); z.put(m,x,0,q,area=a,col='mesh'); z.put(decal('runes_circle',2.05,2.05,.054),x,0,q,area=a); fd('decal_crack_2',x+.2,q-.1,1.5,1.5,40,a) if 0 else z.put(decal('decal_crack_2',1.7,1.7,.058),x+.1,0,q,50,area=a); z.light(x,.35,q,VIOLET,1.6,.3,'A',.0,3,'landing',glow=False); z.fx('motes',x,.9,q,(1.8,1.6,1.8),(.8,.5,1.4),.8); z.fx('embers',x,.06,q,(1.7,1.0,1.7),(.35,.4,2.4),.5)
    skylight(*P(1692,1246),a,.18,1.0,230,(.70,.82,1),1.8,12); boulder(*P(1690,1340),1.15,3,.4,yaw=20); boulder(*P(1722,1344),.7,2,.3); boulder(*P(1690,1115),1.0,8,0.); boulder(*P(1718,1112),.6,9,.3)
    crystal(*P(1665,1340),18,.55,3.4,(.35,.6,1)); scat(['bone_long','skull_human','bone_rib','helmet_rusty','arrow','shield_wood','torch_dead','rock_small_a'],*P(1705,1318),1.0,12,31,a); pp('skull_human_jaw',fx0-.62,None,qs[1]-.78,-60); K.pebble_scatter(z,a,40,17,size=(.02,.12),away=[(x-20,25,12)])
    for i,(px,py) in enumerate(((1730,1160),(1728,1300),(1715,1190))): fdrape('decal_dust',*P(px,py),1.6,1.4,i*80,a)
    z.sound('wind_tunnel_far',30,6,24,.5,6); z.sound('wind_tunnel_far',5,7,25,.45,6)
    # --- high cold fills so the roof and ledges read, mist in the depth
    for px,py,h_,c_,p_ in ((850,1262,4.6,TEAL,14),(1130,1255,6.0,COLD,20),(1395,1165,5.6,TEAL,15),(1303,1250,5.6,(.40,.62,1),17),(1395,1322,4.6,(.35,.55,1),9),(1590,1310,5.4,TEAL,15),(1700,1225,6.6,(.45,.6,1),14)): z.light(P(px,0)[0],h_,P(0,py)[1],c_,p_,.4,'A',0,10,'fill',glow=False)
    for px,py,sx_,sq_ in ((850,1262,6,3),(1130,1262,6,5.5),(1300,1250,4,7),(1400,1318,6,2),(1590,1312,6,3),(1590,1150,6,2.4)): z.fx('mist',P(px,0)[0],.35,P(0,py)[1],(sx_,1.0,sq_),(.75,.95,1.05),.8)
    # ================================================================ a34  inside the sentry pillar
    a='a34'; z.mood(a,(.012,.022,.014),2,10,'amb_cavern',.35); skeleton(*P(1428,1240),-90,0,a)
    X,Y,Q,yw=wall(P(1378,0)[0],P(0,1232)[1],180,1.52); SX,SQ=P(1366,1231); O=np.array([SX,1.58,SQ-.18]); E_=np.array([P(1432,0)[0],1.02,P(0,1238)[1]]); d=E_-O; d/=np.linalg.norm(d); up=np.array([0,1,0])
    for sg,up in enumerate((np.array([0,1.,0]),np.cross(d,[0,1.,0]))): w0,w1=.05,.24; z.put(quad('godray',O-up*w0,O+up*w0,E_+up*w1,E_-up*w1,uv='fit'),0,0,0,area=a)
    z.put(block('statue_dark',.52,.26,.10,.02,8,.006)+box('coal',.34,.07,.02,.002).move(0,.09,.045)+quad('glow_soft',(-.24,.04,.06),(.24,.04,.06),(.24,.21,.06),(-.24,.21,.06),uv='fit'),*(lambda w:(w[0],1.46,w[2],w[3]))(wall(P(1375,0)[0],P(0,1233)[1],200,1.58)),area=a)
    z.light(SX+.25,1.55,SQ,COLD,2.4,.04,'A',.10,4,'slit'); ccx,ccq=P(1412,1222); z.put(D.candle_cluster(3,5),ccx,None,ccq,area=a); ct=D.candle_tops(3,5); [z.fx('flame',ccx+u,z.floor(ccx,ccq)+h,ccq+v,(.026,.05,.026)) for u,h,v in ct]; z.light(ccx,.42,ccq+.06,LAMP,3.0,.05,'F',.3,4,'candle')
    K.stalactite_field(z,a,12,2,.12,.55,mites=.1); MP(z,a,8,3,False,(.18,.42),'wall','algae',True); K.pebble_scatter(z,a,18,3)
    for i in range(3): wdrape('decal_scratches',*(lambda p:(p[0],1.2+.25*i,p[1]))(P(1400+12*i,1240)),180 if i%2 else 0,.5,.45,a=a,rz=i*8)
    pp('stool_small',*(lambda p:(p[0],None,p[1]))(P(1398,1256)),30); pp('spear',*(lambda p:(p[0],.02,p[1]))(P(1408,1262)),4); pp('bone_long',*(lambda p:(p[0],None,p[1]))(P(1385,1246)),70); pp('mug',*(lambda p:(p[0],.345,p[1]))(P(1398,1256))); fdrape('decal_puddle',*P(1390,1236),.9,.7,10,a); z.fx('drip',*(lambda p:(p[0],2.6,p[1]))(P(1390,1236)),(.1,0,.1)); z.fx('motes',18,1.3,24.7,(2.4,.8,.8),COLD,.7); z.sound('drip_cave',18.,1,24.6,.4,1.5)
    # ================================================================ c36  sand under the door
    a='c36'; z.mood(a,(.030,.028,.022),2,16,'amb_halls',.55); cx=P(1056,0)[0]; q0=P(0,1136)[1]; q1=P(0,1192)[1]; H=3.05
    z.put(D.sand_pile(.62,.95,.13,2),cx+.12,0,q0+.45,area=a); z.put(D.sand_pile(.36,.5,.26,5),cx-.60,0,q0+.35,area=a); z.put(A.rib(1.52,H,'flat',.26,'statue_dark',3),cx,0,q0+1.35,area=a); torch(cx,q0+.62,90,1.72,5,a)
    for s,yy in((-1,90),(1,-90)): z.put(A.plinth_course(q1-q0-.45,.18,.07,seed=3+s),cx+s*.76,0,(q0+q1)/2-.1,yy,area=a)
    z.put(card('cobweb_corner',.8,.8),cx-.55,H-.8,q0+.10,0,area=a); fd('decal_bootprints',cx-.12,q0+1.7,.5,1.0,8,a); fd('decal_dust',cx,q0+.9,1.3,1.3,0,a); pp('jar_empty',cx-.55,None,q0+1.75); pp('shovel',cx+.45,None,q0+1.6,82); z.fx('motes',cx,1.4,q0+1.2,(1.2,1.8,2),(1,.9,.7),.8)
    # ================================================================ a36  piles of sand
    a='a36'; z.mood(a,(.034,.036,.040),3,20,'amb_crypt',.5); H=3.05; k_=WD.S; path=[LineString([P(*p) for p in L_]) for L_ in ([(1056,1135),(1048,1085),(1056,1040),(1066,1000),(1060,965),(1057,938)],[(1062,994),(1100,987),(1145,986)])]
    BL=[(998,985,64,62,1.28),(982,946,34,30,.55),(1106,964,42,35,.95),(1098,1031,46,44,1.32),(1074,1082,21,22,.42),(1014,1086,36,50,1.0),(1092,1105,20,30,.35)]
    def sand(x,q):
        x=np.asarray(x,float);q=np.asarray(q,float); px=x/k_+WD.CX; py=q/k_+WD.CY; y=np.zeros(x.shape)
        for i,(cx_,cy_,rx,ry,h) in enumerate(BL):
            n=noise3(np.stack([x*.9+i*9,q*.9,x*0],1)); e=np.clip(np.hypot((px-cx_)/rx,(py-cy_)/ry)*(1+.10*n),0,1); y=y+h*(.5+.5*np.cos(np.pi*e))
        import shapely; pt=shapely.points(x,q); d=np.minimum(shapely.distance(path[0],pt),shapely.distance(path[1],pt)); t=np.clip((d-.18)/1.25,0,1); m=t*t*(3-2*t); rip=.010*np.sin(x*21+3.0*noise3(np.stack([x*1.1,q*1.1,x*0+4],1))+q*6); base=.045+.03*noise3(np.stack([x*1.6,q*1.6,x*0+7],1)); dr=min_door(x,q); return (y*m+base+rip*np.clip(y*2,.2,1))*dr
    def min_door(x,q): 
        o=np.ones(np.shape(x))
        for k in('d36s','d36_38','s36_37'): c_=DOORS[k]['W'].centroid; o=np.minimum(o,np.clip((np.hypot(x-c_.x,q-c_.y)-.42)/.5,.04,1))
        return o
    sy=lambda x,q: float(sand(np.array([x]),np.array([q]))[0])
    W=AREAS[a]['W']; g=.155; x0,q0_,x1,q1_=W.bounds; ix=np.arange(math.floor(x0/g)-1,math.ceil(x1/g)+2); iq=np.arange(math.floor(q0_/g)-1,math.ceil(q1_/g)+2); GX,GQ=np.meshgrid(ix*g,iq*g); V=np.stack([GX.ravel(),sand(GX.ravel(),GQ.ravel()),GQ.ravel()],1); n_=len(ix); W2=W.buffer(.09,join_style=2); F=[]
    for j in range(len(iq)-1):
        for i in range(n_-1):
            if W2.contains(Point((ix[i]+.5)*g,(iq[j]+.5)*g)): k=j*n_+i; F+=[[k,k+n_,k+n_+1],[k,k+n_+1,k+1]]
    F=np.array(F); u_,iv=np.unique(F,return_inverse=True); V=V[u_]; z.shell(Mesh().add('sand_white',V,iv.reshape(-1,3),V[:,[0,2]]/tile('sand_white')),a,True)
    def sp(px,py): x,q=P(px,py); return x,sy(x,q),q
    x,y,q=sp(1027,1016); z.put(GL.simp(opt(ST.king_statue,4,'statue_stone',False),{'statue_stone':.5}).uvscale(.45),x-.1,y-1.02,q,52,rx=-13,rz=11,area=a); z.solid(x-.1,y-.1,q,.8,1.0,.8)
    x,y,q=sp(1036,975); z.put(opt(ST.hand,'statue_stone',(0,0,0),(0,1,.12),(0,0,1),1,.32,.2,4.2),x+.1,y-.22,q,150,rx=14,area=a)
    def vase(h=.62,mat='clay_pot',seed=0,band='ceramic_blue'): s=h/.62; return lathe(mat,[(.0,0),(.08,0),(.10,.03),(.17,.16),(.215,.30),(.20,.41),(.12,.50),(.075,.545),(.08,.585),(.105,.61),(.09,.615),(.055,.57),(.05,.5),(0,.42)],14).scale(s)+lathe(band,[(.205*1.012,.265),(.217*1.012,.30),(.212*1.012,.36)],14).scale(s)+sum((tube(mat,spline([(t_*.115,.49,0),(t_*.20,.53,0),(t_*.205,.42,0),(t_*.19,.36,0)],7),.016,5).scale(s) for t_ in(-1,1)),Mesh())
    for i,(px,py,h,rx,rz,sk,mt,bd) in enumerate(((1040,972,.72,28,-18,.22,'clay_pot','ceramic_blue'),(1086,1000,.60,-35,22,.18,'ceramic_blue','gold'),(1034,1064,.80,12,30,.30,'clay_pot','enamel_red'),(1083,1068,.55,64,10,.05,'ceramic_blue','ceramic_white'),(1112,1006,.7,-20,-38,.24,'clay_pot','gold'))): x,y,q=sp(px,py); z.put(vase(h,mt,i,bd),x,y-sk,q,i*70,rx=rx,rz=rz,area=a); solid(x,q,.16,h*.7,y-.1,'ceramic')
    # a man-high hourglass, cracked and bleeding sand
    hg=Mesh(); gl=[(.02,.0),(.24,.05),(.33,.22),(.30,.42),(.14,.60),(.045,.68),(.14,.76),(.30,.94),(.33,1.14),(.24,1.31),(.02,1.36)]; hg+=lathe('glass_clear',gl,16)+lathe('sand_white',[(.0,.03),(.22,.06),(.31,.20),(.29,.36),(.12,.50),(0,.54)],14)+lathe('sand_white',[(.0,.70),(.05,.71),(.135,.77),(.28,.93),(.30,1.0),(.0,1.04)],14)+torus('brass',.06,.018,14,5,'y').move(0,.68,0)
    for y_ in(-.10,1.36): hg+=lathe('wood_fancy',[(0,0),(.40,0),(.43,.025),(.43,.07),(.38,.10),(0,.10)],18).move(0,y_,0)+torus('brass',.40,.016,18,5,'y').move(0,y_+.05,0)
    for i in range(4): t=i*math.pi/2+.5; hg+=lathe('wood_fancy',[(.028,0),(.042,.10),(.022,.3),(.034,.68),(.022,1.06),(.042,1.26),(.028,1.37)],8).move(math.cos(t)*.36,0,math.sin(t)*.36)
    x,y,q=sp(1109,1024); z.put(hg,x-.42,y-.10,q-.1,40,rx=-15,rz=15,area=a); solid(x-.42,q-.1,.42,1.2,y-.2,'wood'); lx_,ly_,lq_=sp(1074,1030); lamp('lantern_brass',lx_,ly_-.05,lq_,11,a=a,col=(1,.60,.26))
    x,y,q=sp(1019,1104); LD=RT.limb('wood_grey',[(-.2,0,0),(-.2,1.1,.02),(-.19,2.2,0)],[.03,.028,.024],6,3)+RT.limb('wood_grey',[(.2,0,0),(.21,1.0,0),(.2,1.75,.02)],[.03,.028,.02],6,4)
    for i in range(7): LD+=rod('wood_grey',(-.22,.25+i*.27,.015),(.22 if i!=5 else -.02,.25+i*.27+(-.12 if i==3 else 0),.015),.016,5)
    z.put(LD,x-.15,y-.55,q,55,rx=-24,rz=9,area=a)
    for i,(px,py,pw) in enumerate(((1012,996,30),(1070,1026,24),(1064,966,15),(1052,1090,13))):
        x,q=P(px,py); skylight(x,q,a,.16,.24,pw,(1,.90,.74) if i%2 else (.80,.88,1),3.4,30+i,shaft=1.0,lvl=.45); z.put(decal('decal_crack_1',1.7,1.7,0).rot(180,0,0),x+.25,H-.012,q,i*50,area=a)
        if i in(0,1): x+=(-.75,1.35)[i]; q+=(-.55,.5)[i]; z.put(decal('decal_crack_2',.9,.9,0).rot(180,0,0),x,H-.010,q,i*70,area=a); y=sy(x,q); n=9; Yh=np.linspace(H-.24,y,n); z.put(RT.limb('sand_white',np.stack([x+.07+.012*np.sin(Yh*6),Yh,q+.04+.01*np.cos(Yh*5)],1),np.concatenate([np.linspace(.007,.013,n-1),[.10]]),6,i,cap=False),0,0,0,area=a); z.fx('dust',x+.07,(H+y)/2,q+.04,(.12,H-y,.12),(1,.95,.85),1.)
    z.sound('stone_murmur',*(lambda p:(p[0],1.5,p[1]))(P(1058,1000)),.25,2)
    for px,s in ((1036,1),(1077,2)): x,y,q=sp(px,957); skeleton(x,q-.12,0+(8 if s==1 else -8),0,a,y-.03)
    for i,(nm,px,py,rx,rz,dy) in enumerate((('hourglass',1050,1016,60,20,-.02),('hourglass',1078,985,20,-50,-.03),('hourglass',1033,1100,-30,30,-.03),('skull_human',1082,1048,-20,10,-.05),('bone_hand',1040,1040,-60,0,-.02),('helmet_rusty',1024,1034,30,20,-.08),('coin_gold',1070,1010,0,0,0),('coin_gold',1073,1013,0,0,0),('coin_silver',1068,1016,0,0,0),('book_a',1093,1078,20,30,-.03),('bone_rib',1036,1094,20,0,-.03),('gem_ruby',1046,992,0,0,0),('chalice_silver',1088,1012,50,30,-.04),('shovel',1040,1115,0,0,0),('scroll',1068,1100,0,0,0),('mirror_hand',1098,990,40,0,-.02),('star_brass',1062,1050,0,0,0),('jar_empty',1118,984,0,0,-.01),('jar_teeth',1124,992,0,70,.02))): x,y,q=sp(px,py); pp(nm,x,y+dy,q,i*67,rx,rz,area=a)
    for px,py,yw in ((1136,955,-90),(1011,1080,90),(1103,1080,-90)): x,q=P(px,py); z.put(A.pillar(H,'engaged',.19,'statue_dark',int(px)%9),x,0,q,yw,area=a)
    z.put(A.ceiling_beam(4.36,.26,.24,'statue_dark',3),P(1057,0)[0],H,P(0,1035)[1],0,area=a); fd('decal_bootprints',*P(1056,1115),.01,.01,0,a) if 0 else None
    for i,(px,py) in enumerate(((1125,948),(985,1030))): z.put(card('cobweb_corner',.9,.9),*(lambda p:(p[0],H-.9,p[1]))(P(px,py)),-45 if i==0 else 135,area=a)
    # ================================================================ a37  the jar closet
    a='a37'; z.mood(a,(.030,.018,.010),.8,5,'amb_crypt',.05); x0,q0=P(1144,970); x1,q1=P(1168,1002); H=1.05; J=['jar_teeth','jar_insects','jar_hair','jar_teeth','jar_insects','jar_empty']
    z.put(box('wood_grey',.20,.022,q1-q0-.04,.004),x1-.11,.44,(q0+q1)/2,area=a,col='box'); z.put(box('wood_grey',x1-x0-.30,.022,.17,.004),(x0+x1)/2+.02,.44,q0+.095,area=a,col='box'); z.put(opt(KI.jar_shelf_fill,1.0,3,.22,.13),x1-.10,.462,(q0+q1)/2,-90,area=a)
    for sx_ in (x1-.11,): 
        for qq in(q0+.03,q1-.03): z.put(box('wood_grey',.18,.44,.03,.004),sx_,0,qq,area=a)
    i=0
    for lay in range(2):
        for k in range(10-lay): x,q=x1-.075-.02*(i%2),q0+.10+k*.135+.06*lay; pp(J[i%6],x,lay*.158 if lay else None,q,i*40,area=a); i+=1
        for k in range(6-lay): x,q=x0+.18+k*.125+.05*lay,q0+.075; pp(J[(i+2)%6],x,lay*.158 if lay else None,q,i*40,area=a); i+=1
    for k in range(5): pp(J[(k*5+1)%6],x0+.40+k*.13,None,q1-.075,k*50,area=a); pp(J[(k*3)%6],x0+.40+k*.13,.158,q1-.075,k*50,area=a) if k<4 else None
    for k in range(5): pp(J[k],x0+.24+k*.13,.462,q0+.09,k*30,area=a)
    z.put(D.candle_cluster(3,8),x0+.62,None,q0+.52,area=a); [z.fx('flame',x0+.62+u,h,q0+.52+v,(.024,.045,.024)) for u,h,v in D.candle_tops(3,8)]; z.light(x0+.58,.30,q0+.60,LAMP,1.35,.04,'F',.22,2.5,'candle'); pp('parchment',x0+.55,None,q0+.86,-65,area=a); z.trigger('sign',p=[x0+.55,.05,q0+.86],r=.3,text="For Hazrad's collection"); pp('tooth_big',x0+.80,None,q0+.95,20,area=a); pp('bone_jaw',x0+.72,None,q0+1.12,100,area=a); z.put(card('cobweb_corner',.35,.35),x1-.25,H-.35,q0+.02,0,area=a); z.sound('jars_ring',x1-.2,.5,(q0+q1)/2,.5,.8)
    # ================================================================ c38  the long corridor
    a='c38'; z.mood(a,(.018,.022,.030),2.5,24,'amb_halls',.6); H=3.05; qn=P(0,810)[1]; qs_=P(0,838)[1]; qc=(qn+qs_)/2; Wc=qs_-qn
    for i,x in enumerate((-8.75,-3.4,5.75,8.9,13.55)): z.put(A.rib(Wc,H,'flat',.26,'statue_dark',i),x,0,qc,90,area=a)
    for (xa,xb) in ((-9.7,-2.3),(5.5,11.4),(13.2,15.6)):
        for s,yw in ((-1,0),(1,180)): z.put(A.plinth_course(xb-xa,.17,.055,seed=int(xa*3)+s),(xa+xb)/2,0,qn if s<0 else qs_,yw,area=a)
    z.put(A.plinth_course(7.2,.17,.055,seed=77),1.6,0,qn,0,area=a)
    # west third: niche with a skull, heaved floor, webs, culvert with green seep
    X,Y,Q,yw=wall(-7.45,qc,180,.9); z.put(A.wall_niche(.42,.62,.20,seed=2),X,.95,Q,yw,area=a); pp('skull_human',X,1.025,Q+.10,10,fixed=True,area=a); pp('candle_stub_lit',X+.13,1.025,Q+.13,area=a); z.light(X+.06,1.32,Q+.34,LAMP,2.0,.04,'F',.16,4,'candle'); wd('decal_wax',X,qc,180,.86,.3,.25,a=a)
    hanglamp(-8.75,qc,H-.28,.42,0,a,False)
    for i,(x,dq,yw,rx) in enumerate(((-5.2,-.28,20,5),(-4.75,.22,140,-6),(-5.55,.30,70,4),(8.95,-.25,30,6),(9.5,.18,100,-4),(-9.2,.3,10,3))): z.put(A.floor_slab_loose(i),x,0,qc+dq,yw,rx=rx,area=a,col='mesh')
    fd('decal_crack_1',-5.1,qc,1.25,1.25,20,a); fd('decal_puddle',-4.95,qc+.1,.9,.75,60,a); z.fx('drip',-4.95,H-.02,qc+.1,(.05,0,.05),rate=1.2); z.sound('drip_cave',-4.95,.3,qc,.6,2)
    X,Y,Q,yw=wall(-2.9,qc,180,.4); z.put(A.iron_grate(.72,.52,2),X,.10,Q+.03,yw,area=a); z.put(box('coal',.70,.50,.02,.002),X,.11,Q+.012,yw,area=a); z.light(X,.42,Q+.22,(.40,1,.35),1.7,.08,'A',.12,3,'seep'); wd('decal_slime',X,qc,180,.18,.8,.5,a=a); fd('decal_slime',X+.05,Q+.38,.8,.6,0,a); z.fx('mist',X,.15,Q+.5,(3,.3,1),(.5,1,.4),.4); MP(z,a,4,9,True,(.08,.2),'wall|floor',box=(X-.7,qn-.1,X+.7,qc),hang=True)
    for i,(x,w_,h_,yw,dq) in enumerate(((-6.0,1.2,1.0,90,-.05),(-3.45,1.25,.9,92,.0),(8.5,1.2,1.0,88,.0),(10.8,1.25,.85,90,0))): z.put(card('cobweb_sheet',w_,h_),x,H-.27-h_,qc+dq,yw,area=a)
    for x,s,yw in ((-9.72,-1,45),(-9.72,1,135),(5.95,-1,45),(15.6,1,-135),(13.75,-1,45)): z.put(card('cobweb_corner',.6,.6),x,H-.62,qc+s*(Wc/2-.12),yw,area=a)
    scat(['bone_long','stone_small','torch_dead','skull_rat','brick_loose','bone_rib'],-6.9,qc+.45,.6,6,4,a); scat(['brick_loose','stone_flat','rock_small_b','stone_small'],-4.2,qc-.42,.5,7,6,a)
    torch(-1.35,qc,180,1.75,5.5,a)
    # east half: fallen beam, bench with somebody's things, roots through a crack, broth
    m=A.ceiling_beam(1.9,.18,.20,'wood_dark',5); z.put(m,6.7,.62,qn+.32,3,rx=25,rz=-17,area=a); z.solid(6.7,0,qn+.26,1.8,.55,.30,3,'wood'); z.put(A.broken_block(3,.30),6.0,0,qn+.28,20,area=a,col='box'); z.put(A.broken_block(5,.24),7.45,0,qn+.24,50,area=a); wd('decal_crack_2',6.8,qc,180,2.2,1.4,1.4,a=a)
    z.put(block('statue_stone',.95,.36,.30,.03,5,.008,chip=.03),8.0,0,qs_-.17,area=a,col='box'); pp('helmet_rusty',7.75,.36,qs_-.17,200,area=a); pp('pouch',8.15,.36,qs_-.15,40,area=a); pp('glove_leather',8.33,.36,qs_-.18,10,area=a); pp('shield_wood',8.75,.06,qs_-.12,180,-14,area=a)
    hanglamp(9.4,qc,H-.03,.55,5,a); wd('decal_soot',9.4,qc,180,2.4,.7,.7,a=a)
    RT.roots_on_walls(z,a,5,4,(.015,.04),box=(9.9,qn-.2,11.6,qs_+.2),tendrils=False,length=(.8,2.)); MP(z,a,4,12,True,(.10,.24),'wall',box=(9.9,qn-.2,11.4,qc)); z.light(10.55,1.3,qn+.30,GREEN,1.3,.1,'A',.12,3,'moss')
    X,Y,Q,yw=wall(12.3,qc,180,1.5); z.put(GL.simp(opt(ST.face_jester,'statue_stone',.62),{'statue_stone':.5}).uvscale(.7)+block('statue_dark',.74,.10,.16,.02,3,.004).move(0,-.10,.05),X,1.28,Q,yw,area=a); wd('decal_water_stain',12.3,qc,180,.95,.5,.7,a=a)
    fd('decal_gnome_footprints',14.55,qc+.05,.42,.84,88,a); fd('decal_gnome_footprints',13.7,qc-.1,.42,.84,80,a); fd('decal_gnome_footprints',12.75,qc+.12,.42,.84,60,a); pp('bowl_wood',13.35,.035,qc+.30,0,150,8,area=a); fd('decal_puddle',13.45,qc+.34,.45,.36,30,a); pp('spoon',13.62,None,qc+.18,70,area=a); pp('mushroom_a',13.28,None,qc+.46,0,80,area=a); pp('mushroom_b',13.55,None,qc+.48,0,-70,area=a); pp('crumpet',14.05,None,qc-.42,area=a); z.fx('steam',13.42,.06,qc+.32,(.16,.5,.16),(1,.95,.8),.6)
    hanglamp(14.75,qc,H-.03,.75,5,a,True,'lantern_brass',(1,.70,.36)); pp('hat_felt_red',14.95,None,qn+.22,60,area=a); pp('basket_empty',15.35,None,qn+.25,20,area=a); pp('stool_small',15.3,None,qs_-.22,area=a); z.sound('kettle_simmer',15.9,1.2,qc,.25,1.5)
    for i,x in enumerate((-8.2,-1.0,2.0,4.6,7.6,11.6)): fd('decal_dust',x,qc+.1*(-1)**i,1.2,1.2,i*70,a)
    z.fx('motes',-6,1.5,qc,(7,2,1.1),(.8,.9,1),.8); z.fx('motes',10,1.5,qc,(9,2,1.1),(1,.9,.7),.8); z.light(3.6,2.3,qn+.3,(.35,.5,1),2.,.2,'A',0,5,'fill',glow=False)
    # ================================================================ a38  the battle that never ended
    a='a38'; z.mood(a,(.020,.030,.055),2,15,'amb_crypt',.7); H=3.05; x0,q0=P(980,838); x1,q1=P(1136,938); cx,cq=1.55,8.05
    for px in (1032,1084): x=P(px,0)[0]; z.put(A.pillar(H,'square',.19,'statue_dark',px%7),x,0,q0+.02,area=a); z.solid(x,0,q0+.02,.42,H,.42)
    z.put(A.ceiling_beam(7.36,.34,.30,'statue_dark',7),(x0+x1)/2,H,q0+.02,0,area=a)
    for px,yw,xx in ((980,90,x0),(1136,-90,x1)):
        for q in (6.45,8.6): z.put(A.pillar(H,'engaged',.18,'statue_dark',int(q)),xx,0,q,yw,area=a)
    for s,yw,xx in((-1,90,x0),(1,-90,x1)): z.put(A.plinth_course(4.4,.17,.055,seed=s+60),xx,0,(q0+q1)/2,yw,area=a)
    z.put(A.plinth_course(3.0,.17,.055,seed=64),-.55,0,q1,180,area=a); z.put(A.plinth_course(2.9,.17,.055,seed=65),3.75,0,q1,180,area=a)
    # scorched swirl of dust, frozen mid-turn
    fd('decal_soot',cx,cq,3.3,3.0,0,a); fd('decal_crack_1',cx+.1,cq,2.6,2.6,70,a); fd('decal_crack_3',cx-1.4,cq+.6,.7,1.6,60,a)
    for i in range(15): t=i*.62; R=.35+.105*i; fd('decal_dust',cx+R*math.cos(t),cq+R*.86*math.sin(t),.95,.55,-math.degrees(t)+90,a)
    m=prop_mesh('spear').rot(0,0,-90); lo,hi=m.bounds(); m=m.move(0,-lo[1]-.16,0); z.put(m,cx-.15,0,cq-.1,40,rx=11,rz=-9,area=a); solid(cx-.15,cq-.1,.07,1.6,0,'wood'); z.put(TR.rubble_ring(.13,3,7,'stone_floor') if hasattr(TR,'rubble_ring') else D.rubble_ring(.15,3,7,'stone_floor'),cx-.15,0,cq-.1,area=a)
    def half(m,side):
        o=Mesh()
        for k,(v,f,u) in m.parts.items():
            c_=v[f].mean(1); e=c_[:,0]+.05*np.sin(c_[:,1]*17)+.03*np.sin(c_[:,1]*41); keep=(e<0) if side<0 else (e>=0)
            if keep.any(): o.add(k,v,f[keep],u)
        return o
    sh=opt(ST.stag_shield)
    if sh.parts: z.put(half(sh,-1),cx+1.15,.02,cq+.55,25,rx=-80,area=a); z.put(half(sh,1),cx+1.62,.03,cq+.15,-38,rx=-72,rz=9,area=a)
    for i in range(6): z.put(splinter(i),cx+1.3+r.uniform(-.5,.6),.01,cq+.35+r.uniform(-.5,.5),r.uniform(0,360),area=a)
    for i,(x,q,yw,s) in enumerate(((cx+.4,cq-1.1,20,1.),(cx-1.2,cq-.5,-40,1.),(x0+1.0,7.2,80,.9),(x1-1.1,6.6,10,1.))): fd('decal_scratches',x,q,1.0*s,1.0*s,yw,a)
    for q,h,rz in ((7.5,1.5,15),(7.62,1.1,-10)): wd('decal_scratches',3.5,q,90,h,1.0,.95,rz,a); wd('decal_scratches',-.5,q,270,h+.2,.9,.9,rz,a)
    for i in range(6): t=i*1.05+.3; R=1.45+.35*(i%3); z.put(A.floor_slab_loose(i+20),cx+R*math.cos(t),.0,cq+R*.8*math.sin(t),math.degrees(-t)+r.uniform(-20,20),rx=r.uniform(4,13),area=a,col='mesh')
    fd('decal_blood_old',cx-.75,cq+.25,.95,.95,30,a); fd('decal_blood_drag',cx-1.35,cq+.95,.45,1.2,50,a); wd('decal_soot',0.2,8,0,1.3,1.6,1.8,a=a)
    for i,(x,q,w_,h_,yw) in enumerate(((x0+1.35,6.55,1.7,2.1,25),(x0+.75,8.4,1.4,1.7,70),(x1-1.2,6.7,1.7,2.0,-30),(x1-.8,8.7,1.5,1.9,-65),(cx-.6,q0+.45,1.9,1.35,4),(cx+1.2,q1-.6,1.6,1.4,-8),(cx-1.6,q1-.55,1.5,1.6,12),(x0+2.1,7.6,1.2,1.2,50),(x1-2.0,7.5,1.2,1.1,-45))):
        n=6; U_,V_=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,n+1)); U_=U_.ravel();V_=V_.ravel(); X=(U_-.5)*w_; Yy=-V_*h_-.10*np.sin(U_*np.pi)*(1-V_); Zz=.16*np.sin(U_*3.1+i)*V_+.05*np.sin(U_*9+i); F=[]
        for j in range(n):
            for k in range(n): b=j*(n+1)+k; F+=[[b,b+n+1,b+n+2],[b,b+n+2,b+1]]
        z.put(Mesh().add('cobweb_sheet',np.stack([X,Yy,Zz],1),F,np.stack([U_,1-V_],1)),x,H-.005,q,yw,area=a)
    for x,q,yw in ((x0+.3,q1-.3,135),(x1-.3,q1-.3,-135)): z.put(card('cobweb_corner',1.1,1.1),x,H-1.1,q,yw,area=a)
    z.light(cx+.1,1.25,cq-.15,GHOST,7.5,.25,'A',0,6,'spectre',glow=False); z.light(cx-1.9,.55,cq+1.0,VIOLET,2.2,.15,'A',.12,4,'spectre'); z.light(cx+.9,.30,cq+.6,(.55,.9,1),1.2,.08,'A',.12,2,'spectre')
    # blades still locked in mid-air, nobody holding them
    for sx_,sy_,sq_,yw_,c_,pw_ in ((.35,1.42,7.45,20,GHOST,6.5),(4.10,1.38,8.95,-55,GHOST,3.6)):
        for s in(-1,1): sw=ST.sword('crystal_blue','silver','leather_old',.92,.05,.2); lo,hi=sw.bounds(); z.put(sw.move(0,-(lo[1]*.55+hi[1]*.45),0).rot(0,0,180+s*52).move(0,0,s*.022),sx_,sy_,sq_,yw_,area=a)
        z.light(sx_,sy_+.10,sq_,c_,pw_,.06,'A',.42,6,'spectre'); z.fx('embers',sx_,sy_-.05,sq_,(.12,.5,.12),(.5,.9,2.4),.7); z.fx('motes',sx_,sy_,sq_,(.7,.6,.7),(.6,.85,1.6),1.)
    pp('dagger_crystal',cx-1.9,None,cq+1.0,50,area=a); z.fx('mist',cx,.25,cq,(5,.7,3.6),(.7,.9,1.5),1.2); z.fx('motes',cx,1.2,cq,(3.4,2.2,3),(.6,.85,1.6),1.2); z.fx('embers',cx,.1,cq,(2.6,2,2.4),(.18,.45,2.2),.8); z.sound('battle_far',cx,1.3,cq,1.,3); z.sound('stone_murmur',cx+2,1.3,cq+1,.35,2)
    for px in(1035,1078): x,q=P(px,930); skeleton(x,q-.05,180,0,a)
    scat(['arrow','tooth_big','dagger_serrated','bone_vertebra','arrow','boot_leather','gauntlet','arrow','bone_long','pouch','coin_silver','arrow'],cx,cq,2.6,15,44,a,mind=.4,path=LineString([(1.6,q1),(1.6,8.6),(2.9,7.2),(2.9,q0)]),pr=.3)
    # ================================================================ a40  cave of silence
    a='a40'; z.mood(a,(.012,.009,.008),2,11,'none',.0); cx,cq=P(1823,1198); W=AREAS[a]['W']
    strata(LineString(W.exterior.coords),(.5,2.6),(.24,.34),a,60,.5,xr=(36.9,99),thick=.8); K.stalactite_field(z,a,15,4,.2,1.0,mites=.18,away=[(cx,cq,1.75)]); K.pebble_scatter(z,a,34,2,away=[(cx,cq,1.6)])
    for i in range(9): t=math.radians(180+20+i*40); R=1.38; x,q=cx+R*math.cos(t),cq+R*.98*math.sin(t); z.put(D.stone_seat(2*(i%5)).scale(.92,1.22,.92).uvscale(2.2),x,None,q,yaw_to(cx-x,cq-q),col='box',area=a,surface='stone')
    cc=D.candle_tops(13,3,1.9); m=lathe('wax_red',[(0,.075),(.16,.07),(.26,.045),(.36,.015),(.40,.0)][::-1],18).jitter(.035,6,3); z.put(m,cx,z.floor(cx,cq)-.004,cq,area=a); z.put(D.candle_cluster(13,3,'wax_red',1.9),cx,z.floor(cx,cq)+.045,cq,area=a); fy=z.floor(cx,cq)+.045
    for i,(u,h,v) in enumerate(cc):
        if i%2==0: z.fx('flame',cx+u,fy+h,cq+v,(.032,.066,.032))
    for i in range(5): t=i*1.26+.5; z.put(D.candle_cluster(2,20+i,'wax_red',1.1),cx+.52*math.cos(t),None,cq+.52*math.sin(t),area=a)
    z.light(cx,fy+.52,cq,(1,.52,.24),6.2,.07,'F',.30,6,'candles'); fdrape('decal_wax',cx+.1,cq-.1,1.3,1.2,30,a); fdrape('decal_dust',cx,cq,3.4,3.,0,a); x,q=P(1868,1213); pp('hat_bowler',x,None,q,30,area=a); z.light(x-.3,1.5,q-.35,(.35,.45,.9),1.1,.2,'A',0,3,'fill',glow=False); None
    # the one who listens: a veiled queen at the back, lit from below, opposite the door
    z.put(ST.queen_statue(2,'statue_stone',True).uvscale(.45),39.98,None,21.95,-84,sc=.80,area=a); solid(39.98,21.95,.34,2.0); yq=z.floor(39.45,22.02)
    for i,(dx,dz,k) in enumerate(((0,0,5),(.10,-.42,3),(-.12,.38,3))): z.put(D.candle_cluster(k,40+i,'wax_red',1.2),39.42+dx,None,21.98+dz,area=a); [z.fx('flame',39.42+dx+u,z.floor(39.42+dx,21.98+dz)+h,21.98+dz+v,(.03,.06,.03)) for u,h,v in D.candle_tops(k,40+i,1.2)[:2]]
    z.light(39.22,yq+.46,21.98,(1,.50,.22),6.5,.06,'F',.26,5,'candles'); z.light(40.25,2.7,21.5,(.45,.60,1),2.4,.2,'A',0,4,'fill',glow=False)
    boulder(*P(1842,1230),.55,7,0,a); boulder(*P(1812,1172),.5,3,0,a)
    # thin the lumpy stuff: same silhouettes, a third fewer triangles
    keep=dict(stalactite=.46,moss=.42,moss_glow=.42,algae=.45,cave_wall=.50,wax_red=.6,wax_white=.6,eggshell=.5,bone_old=.55)
    for s_ in z.statics:
        m=s_['mesh']; k={a_:q_ for a_,q_ in keep.items() if a_ in m.parts and len(m.parts[a_][1])>260}
        if k: s_['mesh']=GL.simp(m,k)
def splinter(i):
    from props._kit import splint
    return splint('wood_grey' if i%2 else 'cloth_linen',.05+.02*(i%3),.18+.05*(i%4),.014,i,.3,3)
