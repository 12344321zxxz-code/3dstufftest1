"""gnomes: home of the heretic gnomes (51-60). A homely, candle-lit, cluttered craft cottage in old cold stone that gets
a little more wrong in every room, down to the weeping stump. Everything is made for people three feet tall."""
from holelib import *
from holelib.world import *
from zones._softmoss import soft_moss,MP
CANDLE=(1,.56,.24); WARM=(1,.60,.30); RED=(1,.22,.09); COLD=(.34,.60,1); MOSS=(.45,1,.26); ROSE=(1,.46,.30)
COLOURS=('cloth_red_felt','cloth_mustard','cloth_green','cloth_purple_felt','cloth_blue','cloth_polka','cloth_patch')
def build(z):
    from props import arch as A, furniture as F, kitchen as K, books_light as B, dungeon as D, burrow_bits as BB, roots as RT, bones as N, statues as ST, gnome_bits as G, _kit as KT, plants as PL
    import mapbox_earcut as EC
    g=np.random.default_rng(51); sin,cos,rad=math.sin,math.cos,math.radians
    pm=prop_mesh
    # ================================================================ helpers
    class Room:
        def __init__(s,a): s.a=a; s.x0,s.z0,x1,z1=AREAS[a]['W'].bounds; s.W,s.D,s.H=x1-s.x0,z1-s.z0,AREAS[a]['h']; s.nd=0
        def at(s,u,v): return s.x0+u,s.z0+v
        def put(s,m,u,v,y=0,yaw=0,q=.37,**k):
            if q and m.tris()>170: m=lite(m,q)
            return z.put(m,s.x0+u,y,s.z0+v,yaw,area=s.a,**k)
        def prop(s,n,u,v,y=0,yaw=None,**k): z.prop(n,s.x0+u,y,s.z0+v,g.uniform(0,360) if yaw is None else yaw,area=s.a,**k)
        vN=0
        def w(s,side,t,off=0): return {'N':(t,off+s.vN,0),'S':(t,s.D-off,180),'W':(off,t,90),'E':(s.W-off,t,-90)}[side]
        def wall(s,m,side,t,y=0,off=0,**k): u,v,yw=s.w(side,t,off); return s.put(m,u,v,y,yw,**k)
        def solid(s,u,v,w,h,d,y=0,yaw=0,surf='wood'): z.solid(s.x0+u,y,s.z0+v,w,h,d,yaw,surf)
        def fd(s,mat,u,v,w,d,yaw=0,y=0): s.nd+=1; s.put(decal(mat,w,d,.006+.0011*(s.nd%8)),u,v,y,yaw)
        def wd(s,mat,side,t,y,w,h,rz=0): s.nd+=1; s.wall(quad(mat,(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0),uv='fit').rot(0,0,rz),side,t,y,.008+.0012*(s.nd%6))
        def light(s,u,v,y,c,p,grp='F',halo=.22,reach=5,name='candle',glow=True): z.light(s.x0+u,y,s.z0+v,c,p,.045,grp,halo,reach,name,glow)
        def fx(s,t,u,v,y,size,c=(1,1,1),rate=1.): z.fx(t,s.x0+u,y,s.z0+v,size,c,rate)
        def snd(s,n,u,v,y=1.,vol=.5,ref=1.5): z.sound(n,s.x0+u,y,s.z0+v,vol,ref)
        def sign(s,text,u,v,y,r=.2): z.trigger('sign',p=[s.x0+u,y,s.z0+v],r=r,text=text)
    class Top:
        """things on a table: local frame of a piece of furniture whose top is at y"""
        def __init__(s,R,u,v,y,yaw=0): s.R,s.u,s.v,s.y,s.yaw=R,u,v,y,yaw; s.c,s.s=cos(rad(yaw)),sin(rad(yaw))
        def at(s,dx,dz): return s.u+dx*s.c+dz*s.s,s.v-dx*s.s+dz*s.c
        def put(s,m,dx,dz,dy=0,yaw=0,**k): u,v=s.at(dx,dz); s.R.put(m,u,v,s.y+dy,s.yaw+yaw,**k)
        def prop(s,n,dx,dz,yaw=None,dy=0,**k): u,v=s.at(dx,dz); s.R.prop(n,u,v,s.y+dy,None if yaw is None else s.yaw+yaw,**k)
    def flame(R,u,v,y,live=True,h=.052):
        if live: R.fx('flame',u,v,y-.004,(.026,h,.026))
        else: R.put(B.flame(0,0,0,h),u,v,y)
    def cands(R,u,v,y,n=3,seed=0,mat='wax_white',p=0,live=1,sc=.8,col=CANDLE,reach=4.5,halo=.13):
        """melted candle cluster with flames; p>0 adds the light"""
        R.put(D.candle_cluster(n,seed,mat,sc),u,v,y,q=.36); live=min(live,1); T=D.candle_tops(n,seed,sc)
        for i,(dx,dy,dq) in enumerate(T): flame(R,u+dx,v+dq,y+dy,i<live,.056 if i==0 else .046)
        if p: R.light(u,v,y+max(t[1] for t in T)+.075,col,p,reach=reach,halo=halo)
    def lantern(R,u,v,hb,p,kind='lantern_iron',col=WARM,reach=6,yaw=20,cord='rope',halo=.17):
        """lantern hanging from the ceiling, base at hb"""
        m=pm(kind); t=hb+m.bounds()[1][1]; R.put(m,u,v,hb,yaw); R.put(tube(cord,[(0,t-.02,0),(.004,(t+R.H)/2,.003),(0,R.H,0)],.006,5,cap=False)+ring_('iron_cast',.022,.004).move(0,t,0),u,v)
        flame(R,u,v,hb+B.FLAME[kind][0][1]-.03,True,.05); R.light(u,v,hb-.014,col,p,reach=reach,halo=halo,name='lantern')
    def ring_(mat,r_,r): return KT.torus(mat,r_,r,9,4)
    def sconce(R,side,t,y,p=1.6,seed=0,mat='wax_white',col=CANDLE,off=0,reach=2.8):
        """little wooden bracket with one candle"""
        m=KT.block('wood_dark',.13,.018,.14,.004,seed).move(0,-.018,.055)+KT.beam('wood_dark',(0,-.12,.008),(0,-.018,.085),.022,.02,.003,seed)+KT.block('wood_dark',.075,.16,.014,.003,seed+2).move(0,-.15,.007); u,v,yw=R.w(side,t,off); R.put(m,u,v,y,yw)
        d=(sin(rad(yw)),cos(rad(yw))); p=min(p*1.35,2.1) if p else 0; q=(u+d[0]*.085,v+d[1]*.085); h=.05+.035*(seed%3); R.put(KT.candle(h,.014,seed,mat,3),q[0],q[1],y); flame(R,q[0],q[1],y+h,seed%2==0,.046); p and R.light(q[0]+d[0]*.09,q[1]+d[1]*.09,y+h+.07,col,p,reach=reach,glow=False)
    def mid(R,side,t0,t1): return (t0+t1)/2
    def wains(R,side,t0,t1,h=.82,mat='wood_plank',seed=0,rail='wood_dark'):
        """gnome-high boarding with a cap rail and skirting"""
        r=np.random.default_rng(seed+9); L=t1-t0; m=Mesh(); x=-L/2
        while x<L/2-.03:
            w=min(r.uniform(.13,.21),L/2-x); b=box(mat,w-.005,h,.016+r.uniform(0,.007)); m+=KT.uvshift(b,int(r.integers(999))).move(x+w/2,0,.010); x+=w
        m+=box(rail,L,.045,.045,.008).move(0,h-.01,.022)+box(rail,L,.09,.034,.008).move(0,0,.017); u,v,yw=R.w(side,(t0+t1)/2); R.put(m,u,v,0,yw,q=0)
    def plaster(R,side,t0,t1,y0,y1,mat='paper_old',us=.33,seed=0,holes=2):
        """old uneven plaster with bitten edges; the stones show through the holes"""
        r=np.random.default_rng(seed+77); L=t1-t0; n=lambda a,k:noise3(np.array([[a*2.3+seed*5.1,k*9.7,seed*1.3]]))[0]; c=L/2; P_=[]
        for i in np.linspace(0,1,int(L/.14)+2)[:-1]: P_.append((-c+L*i,y0+.05*abs(n(i*L,1))))
        for i in np.linspace(0,1,int((y1-y0)/.14)+2)[:-1]: P_.append((c-.07*abs(n(i*3,2)),y0+(y1-y0)*i))
        for i in np.linspace(1,0,int(L/.14)+2)[:-1]: P_.append((-c+L*i,y1-.16*abs(n(i*L*1.7,3))))
        for i in np.linspace(1,0,int((y1-y0)/.14)+2)[:-1]: P_.append((-c+.07*abs(n(i*3,4)),y0+(y1-y0)*i))
        S=Polygon(P_).buffer(0)
        for k in range(holes):
            cx,cy=r.uniform(-c*.8,c*.8),r.uniform(y0+.15,y1-.1); a=np.arange(15)/15*2*math.pi; q=r.uniform(.12,.30); S=S.difference(Polygon([(cx+q*(1+.45*n(b*1.3,k+6))*cos(b)*1.25,cy+q*(1+.45*n(b*1.3,k+6))*sin(b)*.85) for b in a]).buffer(0))
        m=Mesh(); t=tile(mat)/us; ce=.30; off=lambda x,y:.014+.006*noise3(np.stack([x*2.1+seed,y*2.1,x*0],1))
        for i in range(int(-c/ce)-1,int(c/ce)+2):
            for j in range(int(y0/ce),int(y1/ce)+1):
                q=S.intersection(sbox(i*ce,j*ce,(i+1)*ce,(j+1)*ce))
                for h in getattr(q,'geoms',[q]):
                    if h.geom_type!='Polygon' or h.area<2e-5: continue
                    p=np.array(h.exterior.coords[:-1]); f=EC.triangulate_float64(p,np.array([len(p)],dtype=np.uint32)).reshape(-1,3); a=p[f]; s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); f=f.copy(); f[s<0]=f[s<0][:,::-1]; m.add(mat,np.column_stack([p,off(p[:,0],p[:,1])]),f,p/t)
        for h in getattr(S,'geoms',[S]):
            for rg in [h.exterior,*h.interiors]:
                p=np.array(rg.simplify(.004).coords); o=off(p[:,0],p[:,1]); k=len(p); V=np.vstack([np.column_stack([p,o]),np.column_stack([p,o*0])]); f=[]
                for i in range(k-1): f+=[[i,i+k,i+1],[i+1,i+k,i+k+1]]
                a=V[np.array(f)]; b=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); f=np.array(f); ccw=Polygon(p).exterior.is_ccw; m.add(mat,V,f if ccw==(rg is h.exterior) else f[:,::-1],V[:,:2]/t)
        u,v,yw=R.w(side,(t0+t1)/2); R.put(m,u,v,0,yw,q=0)
    def skirt(R,h=.2,d=.07,skip=(),seed=0,mat=None):
        for i,w in enumerate(z.walls(R.a,.3)):
            if i in skip: continue
            L=w['len']; k=max(1,round(L/2.2)); t=(w['p1']-w['p0'])/L
            for j in range(k): c=w['p0']+t*L*(j+.5)/k; z.put(lite(A.plinth_course(L/k-.02,h+.02*((i+j)%2),d,seed=seed+i*7+j,**({'mat':mat} if mat else {})),.62),c[0],0,c[1],w['yaw'],area=R.a)
    def beam(R,u0,v0,u1,v1,w=.16,h=.18,seed=0,mat='wood_dark'):
        L=math.hypot(u1-u0,v1-v0); R.put(A.ceiling_beam(L,w,h,mat,seed,straps=False),(u0+u1)/2,(v0+v1)/2,R.H+.005,math.degrees(math.atan2(-(v1-v0),u1-u0)),q=0)
    def bunt(R,p,q,n=9,sag=.2,seed=0,kind='flags',mats=None):
        a,b=[(R.x0+u,y,R.z0+v) for u,v,y in (p,q)]; z.put(BB.bunting(a,b,n,sag,seed,kind=kind,**({'mats':mats} if mats else {})),0,0,0,area=R.a)
    def herbs(R,pts,y=None,seed=0):
        for i,(u,v) in enumerate(pts): R.put(BB.herb_bundle(i+seed,.30+.07*(i%3),i+seed),u,v,(R.H-.19) if y is None else y,g.uniform(0,360))
    def shrooms(R,u,v,y,L=.6,seed=0):
        """dried mushrooms on a string"""
        r=np.random.default_rng(seed); m=tube('rope',[(0,.02,0),(.004,-L*.5,0),(0,-L,0)],.0025,4,cap=False)
        for i in range(int(L/.058)): m+=K.mushroom(.052*r.uniform(.8,1.15),seed+i,('mushroom_cap','crumpet')[i%2],6).rot(r.uniform(60,115),r.uniform(0,360),0).move(0,-.03-i*.058,0)
        R.put(m,u,v,y)
    def cob(R,u,v,y,s,yaw): R.put(card('cobweb_corner',s,s).move(s/2,-s,0),u,v,y,yaw)
    def webs(R,which='NW NE SW SE',s=.5):
        for k in which.split():
            e=.02; u,v,yw={'NW':(e,e,-45),'NE':(R.W-e,e,-135),'SE':(R.W-e,R.D-e,135),'SW':(e,R.D-e,45)}[k]; cob(R,u,v,R.H-.01,s*g.uniform(.8,1.2),yw)
    def rug(R,mat,u,v,w,d,yaw=0,seed=0,**k): R.put(F.rug(mat,w,d,seed,**k),u,v,.002,yaw,q=0)
    def stool(R,u,v,yaw=None,fallen=False): R.prop('stool_small',u,v,.0 if not fallen else .13,yaw,sc=.82,**(dict(rx=88) if fallen else {}))
    def portal(R,a,b,axis,w,h,style='stone',seed=0,fill=None,d=.34,su=0):
        """dress the open joint between areas a and b"""
        L=AREAS[a]['W'].exterior.intersection(AREAS[b]['W'].buffer(.012)); c=L.centroid; m=lite(A.arch_portal(w,h,d,style,seed,fill),.62); z.put(m,c.x,0,c.y,90 if axis=='x' else 0,area=R.a)
        if fill:
            for s in(-1,1): k=(fill[0]-w)/2; o=s*(w/2+k/2); z.solid(c.x+(0 if axis=='x' else o),0,c.y+(o if axis=='x' else 0),k,2.3,d,90 if axis=='x' else 0,'stone')
    def dframe(did,a,style='wood',seed=0,extra=.0):
        d=DOORS[did]; x0,q0,x1,q1=d['W'].bounds; ax=d['axis']=='x'; w,t=((q1-q0),(x1-x0)) if ax else ((x1-x0),(q1-q0)); z.put(lite(A.door_frame(w,d['h'],t+extra,style,seed),.52),(x0+x1)/2,0,(q0+q1)/2,90 if ax else 0,area=a)
    for i,(did,a,st) in enumerate((('d48_55','a55','stone'),('d52n','a52','stone'),('d51_52','a51','wood'),('d51s','a51','stone'),('d52e','a52','wood'),('d51e','a51','wood'),('d53n','a53','brick'),('d53e','c53e','wood'),('d57e','c57e','wood'),('d54n','a54','wood'),('d56s','a56','wood'),('s59_60','a59','stone'))): dframe(did,a,st,i+3)
    def wallroots(R):
        # the stump's roots have gone through the floor and come back up the walls
        def go(pts,r0,r1,sd,mt): R.put(RT.root([[a,b,c] for a,b,c in pts],r0,r1,sd,mat=mt,n=20),0,0,0,0,q=.7)
        W_,D_,H_=R.W,R.D,R.H
        go([(3.6,.0,.35),(3.2,.05,.06),(3.05,.6,.04),(3.3,1.2,.05),(3.0,1.7,.04),(3.15,2.2,.07),(2.9,2.27,.5),(2.6,2.26,1.1)],.075,.02,1,'bark_black'); go([(1.0,.0,.4),(1.15,.06,.07),(.95,.7,.04),(1.3,1.3,.05),(1.1,1.8,.04),(1.35,2.24,.10),(1.7,2.26,.7)],.06,.014,2,'root_bark')
        go([(W_-.4,0,1.6),(W_-.06,.08,1.55),(W_-.04,.7,1.75),(W_-.05,1.2,1.5),(W_-.04,1.8,1.7),(W_-.1,2.25,1.6),(W_-.8,2.27,1.9),(W_-1.5,2.25,2.0)],.085,.02,3,'bark_black'); go([(W_-.4,0,2.9),(W_-.06,.08,2.95),(W_-.04,.6,2.75),(W_-.05,1.3,3.05),(W_-.04,1.9,2.85),(W_-.3,2.25,2.9)],.065,.015,4,'root_bark')
        go([(2.9,0,D_-.35),(3.0,.06,D_-.06),(2.85,.7,D_-.04),(3.1,1.2,D_-.05),(2.9,1.7,D_-.04),(2.7,2.24,D_-.08),(2.5,2.26,D_-.8)],.07,.016,5,'bark_black'); go([(1.1,0,D_-.3),(1.05,.06,D_-.06),(1.3,.8,D_-.04),(1.1,1.4,D_-.05),(1.35,2.1,D_-.04)],.05,.012,6,'root_bark')
        go([(.3,0,1.35),(.06,.06,1.3),(.04,.8,1.45),(.05,1.4,1.25),(.04,2.05,1.55),(.05,2.16,2.3),(.05,2.12,2.9)],.055,.014,7,'bark_black'); go([(W_-.05,1.2,1.5),(W_-.04,1.35,1.1),(W_-.05,1.7,.75),(W_-.04,2.0,.4)],.035,.01,8,'bark_black'); go([(3.3,1.2,.05),(3.7,1.45,.04),(3.95,1.9,.05)],.032,.008,9,'bark_black')
        for u,v,a,sd in((2.1,0,0,1),(R.W,2.25,-90,2),(2.0,R.D,180,3)): R.put(card('roots_flat',1.7,1.7).move(0,-1.7,.03),u,v,2.3,a)
    # ================================================================ 51 guard post and cloak room
    R=Room('a51'); z.mood('a51',(.024,.020,.016),2,15,'amb_gnome',.22); skirt(R,.22,.08,seed=1)
    beam(R,0,1.05,R.W,1.05,seed=1); beam(R,0,3.25,R.W,3.25,seed=2)
    for v in(1.05,3.25):
        for s in 'WE':
            if (s,v)!=('E',1.05) or True: R.wall(A.corbel(.18,.22,.18,seed=int(v*3)),s,v,R.H-.40)
    # west wall: a long peg rail with everybody's cloaks, a hat shelf over it, boots below
    R.wall(F.hooks_rail(3.0,7,1),'W',1.95,1.10); R.wall(F.shelf_wall(3.0,1,3,'wood_rough',.3,.24),'W',1.95,1.32)
    for i,c in enumerate(COLOURS):
        if i==4: continue                                                           # one peg is empty: somebody went out
        R.wall(F.coat_hanging(c,i+2,.80+.05*(i%3),hood=i%2==0,w=.19),'W',.55+i*.467,1.14,.055)
    for i,(n,t) in enumerate((('bu_hat_red_a',.75),('bu_hat_purple_b',1.15),('hat_felt_purple',2.25),('bu_hat_red_b',2.75),('bu_hat_purple_c',3.2))): R.prop(n,.135,t,1.522,sc=.78)
    for i,(n,u,v) in enumerate((('bu_welly_small',.30,.55),('gn_slipper_green',.30,1.12),('gn_slipper_green',.36,1.22),('boot_leather',.33,1.75),('boot_leather',.31,1.95),('bu_welly_small',.36,2.35),('bu_welly_small',.27,3.0))): R.prop(n,u,v,.0,90+g.uniform(-25,25),sc=.62 if n=='boot_leather' else .95)
    # the card game, abandoned mid-hand
    cu,cv=1.28,2.72; rug(R,'rug_small',cu,cv,1.35,.92,8,3); 
    cands(R,cu+.02,cv-.03,.014,3,2,p=3.2,live=2,sc=.75,halo=.22)
    for i,(a,an) in enumerate(((205,'tortoise'),(300,'toad'),(28,'hare'),(115,'tortoise'))):
        u,v=cu+.72*sin(rad(a)),cv+.66*cos(rad(a)); R.put(F.stool('animal',i,.36,('wood_dark','wood_plank','wood_rough','wood_fancy')[i],an),u,v,0,a+180+(14 if i==2 else -8),col='box')
        c,s=cu+.36*sin(rad(a)),cv+.33*cos(rad(a))
        [R.prop(('playing_card','playing_card_b','playing_card_c')[(i+k)%3],c+(k-.5)*.045*cos(rad(a)),s-(k-.5)*.045*sin(rad(a)),.016+.0025*k,a+(k-.5)*22) for k in range(2)]
        R.put(coins(4+i),c+.10*sin(rad(a+80)),s+.10*cos(rad(a+80)),.017,q=0)
    for k in range(5): R.prop('coin_copper',cu+.16*cos(k*.75)*g.uniform(.5,1.1),cv+.14*sin(k*.75)*g.uniform(.5,1.1)+.06,.017)
    for k in range(3): R.prop(('playing_card','playing_card_b','playing_card_c')[k%3],cu+g.uniform(-.16,.16),cv+g.uniform(.04,.2),.017+.002*k)
    R.prop('tankard',cu-.52,cv+.16,.012,sc=.7); R.prop('tankard',cu+.44,cv+.30,.012,sc=.7); R.prop('dice',cu+.2,cv+.02,.016); R.prop('dice',cu+.24,cv+.06,.016); R.prop('bu_hat_red_b',cu+.92,cv+.62,.0,sc=.78); R.prop('jerky' if 'jerky' in PROPS else 'bread_loaf',cu-.30,cv-.36,.014,sc=.6)
    # east wall: arms for people with short arms
    R.wall(F.hooks_rail(1.3,5,4),'E',3.55,.98)
    for i in range(5): q=pm('hammer_gnome').rot(0,0,-90); hi=q.bounds()[1][1]; R.wall(q.move(0,-hi,0).scale(.92),'E',3.05+.26*i-.02,1.08,.075)
    for i,(t,y) in enumerate(((3.22,1.42),(3.90,1.36))):
        R.wall(pm('gn_crossbow').rot(90,0,0).move(0,0,.03),'E',t,y,.02); [R.wall(KT.rod('iron_cast',(s*.05,0,0),(s*.05,.02,.10),.006,5),'E',t,y+.09,0) for s in(-1,1)]
    R.put(pm('basket_empty').scale(.85),4.08,3.96,0,20,col='cyl'); 
    for i in range(7): R.put(pm('arrow').scale(.55).rot(0,0,78+3*(i%4)),4.06+.03*(i%3),3.94+.03*(i%2),.25,i*51)
    R.prop('hammer_gnome',3.72,3.72,0,70,sc=.9); R.prop('shield_wood',4.24,2.85,.02,-90,rx=-12,sc=.62)
    # south wall: the listening hole beside the door
    R.wall(cut_plate(),'S',3.02,.90); R.wd('decal_scratches','S',3.35,1.12,.5,.4); stool(R,3.02,3.98,10); R.prop('mug',2.80,4.12,0,sc=.8)
    R.sign('Ear here. No talking.',3.02,4.2,.97,.16)
    # north-east: notices, the key, stores
    R.wall(D.notice_board(.85,.60,2),'N',3.55,.92); R.wall(F.hooks_rail(.26,1,8),'N',2.93,1.16); u,v,_=R.w('N',2.93,.085); R.prop('key_iron',u,v,1.02,90,rz=90,hang=True)
    R.prop('crate_small',4.08,.32,0,8); R.prop('crate_small',4.06,.30,.285,-12,sc=.85); R.prop('sack',3.62,.36,0,sc=.7); R.prop('bedroll',4.05,.78,0,80,sc=.8); R.prop('lantern_brass',4.07,.31,.53,sc=.85); None
    R.put(D.gnome_shrine_small(1).scale(.9),.42,3.86,0,125,col='box',surface='stone'); q=(.42+.10,3.86-.10); R.light(.78,3.60,.42,CANDLE,.8,reach=2.,halo=.08); flame(R,.52,3.71,.235,False,.04)
    lantern(R,1.95,1.55,1.62,8.0); R.put(A.block_ if False else KT.block('wood_rough',.66,.42,.46,.012,6),3.22,3.22,0,14,q=0,col='box'); [R.put(KT.block('wood_dark',.70,.05,.50,.008,i),3.22,3.22,y,14,q=0) for i,y in enumerate((.03,.385))]; R.prop('gn_crossbow',3.20,3.18,.437,60); R.prop('mug',3.42,3.38,.437,sc=.72); R.prop('bu_yarn_wool',3.02,3.36,.437,sc=.8); cands(R,3.40,3.06,.437,3,15,p=2.6,sc=.7); R.light(3.75,.72,.95,WARM,2.2,reach=3.5,halo=.12,name='lantern'); R.put(F.bench(.95,.24,.29,3),3.85 if False else 1.0,.20,0,0,col='box'); R.put(F.cloak_heap('cloth_tweed',4,.42,.12),.85,.20,.29,20); R.prop('basket_bread',1.22,.20,.29,10,sc=.6); R.light(3.6,2.0,1.9,COLD,1.4,'A',0,5,'seep',False)
    bunt(R,(.1,3.3,2.2),(4.3,1.0,2.2),12,.22,3); herbs(R,((.9,1.05),(3.3,1.05),(3.75,3.25))); shrooms(R,2.9,3.25,R.H-.18,.55,2)
    webs(R,'NE SE SW'); R.fd('decal_gnome_footprints',2.2,3.1,.42,.9,4); R.fd('decal_gnome_footprints',3.4,2.1,.42,.9,92); R.fd('decal_mud',2.15,3.8,.9,.7,30); R.fd('decal_crack_1',3.3,1.4,1.,1.,50); R.fd('decal_wax',cu+.08,cv-.05,.3,.3); R.wd('decal_water_stain','N',1.0,1.75,1.2,.9); R.wd('decal_moss','S',.9,.45,.8,.6)
    R.fx('dust',2.2,2.1,1.2,(3.6,2,3.6),(1,.8,.5),.8); R.snd('candle_flutter',cu,cv,.3,.4,1.)
    # ================================================================ c51 cold passage to the cavern
    R=Room('c51'); z.mood('c51',(.012,.020,.028),1.5,13,'amb_gnome',.45); skirt(R,.2,.06,seed=5)
    for i,v in enumerate((.55,2.05,3.55)): R.put(A.rib(R.W,R.H,'wood',seed=i+2),R.W/2,v)
    sconce(R,'W',1.3,1.0,2.4,1); R.light(R.W/2,4.1,1.6,COLD,4,'A',0,6,'cavern',False)
    P_=[(.07,.95+.18*0,.75)]; R.put(tube('rope',spline([(.05,.62,.70),(.20,.50,1.3),(.05,.63,2.0),(.22,.50,2.8),(.05,.62,3.5)],16),.005,5,cap=False).move(0,0,0),R.W-.28,0)      # tins on a string: a poor man's alarm
    for v,y in((1.05,.525),(1.55,.51),(2.45,.52),(3.1,.52)): R.prop('bell_tin',R.W-.12,v,y-.115,hang=True); 
    for i in range(16): v=4.3-abs(g.normal(0,1.1)); s=g.choice([.12,R.W-.12])+g.uniform(-.05,.08); R.put(KT.rock('cave_wall',g.uniform(.02,.06),i,40,.7),s,max(.2,v),0,g.uniform(0,360))
    R.fd('decal_mud',.7,3.7,1.1,1.1,20); R.fd('decal_gnome_footprints',.65,2.4,.42,.9,3); R.fd('decal_gnome_footprints',.72,.9,.42,.9,-5); MP(z,'c51',6,3,True,(.10,.24),'wall|floor',lump=.03); R.light(.25,3.6,.6,MOSS,.8,'A',0,2.6,'moss',False)
    R.fx('dust',.7,2.4,1.2,(1.2,1.8,4),(.6,.8,1),.6); R.fx('drip',.9,2.9,R.H,(.1,0,.1),rate=.5); R.snd('wind_tunnel_far',.7,4.2,1.2,.4,2.); R.prop('bucket_wood',.24,3.05,0,sc=.75); R.prop('stick',1.15,.95,0,80)
    # ================================================================ 52 gnome home I
    R=Room('a52'); z.mood('a52',(.034,.024,.013),2,14,'amb_gnome',.16)
    beam(R,0,1.42,R.W,1.42,seed=4); beam(R,0,2.85,R.W,2.85,seed=5)
    for i,(s,a,b) in enumerate((('N',.02,1.60),('N',2.98,4.40),('W',.02,4.25),('S',.02,1.55),('S',2.92,4.40),('E',.02,1.36),('E',2.72,4.25))):
        wains(R,s,a,b,.80,'wood_painted_floral',i); plaster(R,s,a,b,.80,2.33,'paper_old',.30,i,2 if b-a>2 else 1)
    bk=lambda i,m:F.bunk_bed(i,mats=m); R.put(bk(1,('cloth_patch','cloth_red_felt')).scale(-1,1,1),.80,.46,0,90,col='box'); R.put(bk(2,('cloth_mustard','cloth_patch')),3.62,.46,0,-90,col='box'); R.put(bk(3,('cloth_green','cloth_polka')),.46,3.46,0,0,col='box')
    tu,tv=1.72,2.10; rug(R,'rug_circle',tu+.1,tv,2.0,2.0,20,2); R.put(F.table(1.15,.74,.5,'gnome',3),tu,tv,0,6,q=0,col='box'); T=Top(R,tu,tv,.495,6)
    T.put(B.board_game_set(2,.36),-.25,.02,0,12); T.put(quad('jigsaw',(-.16,.003,.12),(.16,.003,.12),(.16,.003,-.12),(-.16,.003,-.12),uv='fit'),.22,.06,0,-10)
    for i in range(4): T.prop('jigsaw_piece',.22+g.uniform(-.22,.2),.06+g.uniform(-.19,.19),None,.004)
    u,v=T.at(.08,-.22); cands(R,u,v,.495,3,5,p=3.6,live=2,sc=.75); T.prop('mug',.40,-.12,None,sc=.72); T.prop('mug',-.44,.20,None,sc=.72); T.prop('monkey_brass',.40,.20,20,sc=.9); T.prop('crumpet',-.06,.26,None,sc=.8); T.prop('jigsaw_box',.60 if False else .02,.02+.20,80,sc=.6)
    u,v=T.at(.40,-.12); R.fx('steam',u,v,.56,(.03,.22,.03),(1,1,1),.35)
    stool(R,1.55,1.38,20); stool(R,2.42,2.28,80); stool(R,1.35,2.86,0); stool(R,2.62,1.60,None,True)
    R.wall(F.cupboard(.95,1.25,.34,4,open=True),'E',3.62,0,.19,q=.6); R.solid(R.W-.19,3.62,.95,1.3,.36,0,-90); C=Top(R,R.W-.19,3.62,1.18,-90)
    for i,(n,d) in enumerate((('jar_fish',-.33),('jar_mushroom',-.10),('monkey_brass',.14),('jar_hair',.36))): R.prop(n,R.W-.17+.03*(i%2),3.62+d,1.262,-90,sc=.85)
    R.prop('jar_empty',3.62,3.28,.055,None,rz=90,sc=.9); R.prop('bu_yarn_wool',3.70,3.12,0)
    # twelve brass monkeys, and every one of them watches the door you came in by
    for u,v,y in ((.13,.86,1.0+.0,),(3.95,1.25,.0),(3.2,3.98,.0),(1.2,1.02,.0),(1.02,3.0,.0),(2.98,.95,.0),(1.10,4.05,.0),(4.22,2.60,.0),(1.05,1.30,.0)):
        if y>0: continue
        R.prop('monkey_brass',u,v,0,math.degrees(math.atan2(2.23-u,4.27-v)))
    R.wall(F.shelf_wall(.95,1,5,'wood_rough',.3,.17),'S',3.55,1.10)
    for t,n in((3.22,'monkey_brass'),(3.45,'book_d'),(3.62,'monkey_brass'),(3.85,'gn_idol_pale')): u,v,yw=R.w('S',t,.10); R.prop(n,u,v,1.303,yw)
    sconce(R,'W',2.05,1.12,1.6,2); sconce(R,'S',1.30,1.16,1.5,4)
    for n,u,v in (('toy_blocks',2.95,2.95),('bu_ball',3.3,2.45),('bu_toy_sheep',1.20,3.45),('violin_small',2.95,3.55),('music_box',3.45,1.12),('gn_slipper_red',1.05,2.62),('gn_slipper_red',1.12,2.50),('gn_peg_red',2.80,3.05),('gn_peg_black',2.86,3.16),('bu_hat_red_b',.75,.62)): R.prop(n,u,v,0 if n!='bu_hat_red_b' else 1.20,sc=.85 if 'gn_' not in n else 1)
    R.put(BB.knitting_basket(1).scale(.8),3.35,4.0,0,30); R.wall(F.picture_frame('portrait_3',.22,.275,'wood',2),'W',1.55,1.35,.02); R.wall(F.picture_frame('wildflowers',.18,.18,'thin',3),'N',4.05 if False else 1.62-.2,1.86,.02)
    R.put(K.washing_line(2.6,3,sag=.10),1.62,2.38,2.24,4); bunt(R,(2.6,.12,2.22),(4.3,2.75,2.2),9,.14,5); bunt(R,(.1,.9,2.2),(1.9,.1,2.2),6,.1,8); herbs(R,((3.4,1.42),(3.9,2.85),(3.05,2.85)),seed=2)
    R.light(2.9,3.4,2.0,(.40,.55,1),1.3,'A',0,5,'gloom',False); lantern(R,3.25,2.10,1.66,4.0,'lantern_brass'); webs(R,'NW SE',.4)
    R.fd('decal_straw',.95,2.7,.6,.5,40); R.fd('decal_gnome_footprints',2.25,3.4,.42,.9,2); R.fd('decal_dust',3.6,3.0,1,1,20); R.fx('dust',2.2,2.1,1.3,(3.8,1.8,3.8),(1,.8,.5),1.); R.snd('candle_flutter',tu,tv,.7,.35,1.)
    # ================================================================ c52 the locked back door
    R=Room('c52'); z.mood('c52',(.014,.018,.022),1.5,13,'amb_gnome',.4); skirt(R,.2,.06,seed=2); R.put(BB.doormat(.62,.38),R.W/2,1.20); R.prop('bu_welly_small',.22,1.15,0,10); R.prop('bu_welly_small',.36,1.18,0,-8); R.prop('bu_umbrella',1.2,.85,0,8,sc=.7); R.prop('sack',.26,.45,0,sc=.62); R.prop('pail_water',1.12,.36,0,sc=.8)
    sconce(R,'E',1.05,1.15,2.2,3); R.fd('decal_mud',.7,.8,.9,.8,10); R.fd('decal_gnome_footprints',.7,.7,.40,.86,4); webs(R,'NW',.4) if False else None; R.wd('chalk_arrow','W',.75,.95,.34,.17); MP(z,'c52',3,2,True,(.08,.18),'wall|floor',lump=.03)
    # ================================================================ 53 communal kitchen
    R=Room('a53'); z.mood('a53',(.040,.022,.011),2,14,'amb_gnome',.18); z.swap('a53','floor','cobble')
    beam(R,1.15,0,1.15,R.D,seed=6); beam(R,3.45,0,3.45,R.D,seed=7)
    for i,(s,a,b) in enumerate((('N',.02,1.60),('N',3.05,4.58),('W',.02,1.70),('W',3.2,4.68),('E',.02,1.70),('E',3.2,4.68),('S',.02,1.45),('S',3.3,4.58))): wains(R,s,a,b,.74,'wood_plank',i+20); plaster(R,s,a,b,.74,2.28,'ceramic_white',.32,i+30,1)
    # the stove and its glowing stones
    su,sv=2.38,4.22; R.put(KT.block('stone_floor',1.3,.07,.92,.014,3,.004,seg=6),su,R.D-.46,0,0,q=0,col='mesh',surface='stone')
    for i in range(9):
        for j in range(5): R.wall(KT.block('brick_old',.205,.066,.05,.007,i*7+j).move(0,0,.025),'S',su-.92+.21*i+(.105 if j%2 else 0),.08+.072*j if j<4 else .08+.072*j,0) if j<5 and i<9 and not(j%2 and i==8) else None
    R.wd('decal_soot','S',su,1.35,1.5,1.7); R.put(K.stove_glow(.95,2.37,1),su,sv,.07,180,q=0); z.cyls.append(dict(c=np.array([R.x0+su,.5,R.z0+sv]),r=.30,hh=.5,q=[0,0,0,1],surface='metal'))
    R.light(su,sv-.98,.60,(1,.40,.13),13,reach=6,glow=False,name='stove'); R.fx('embers',su,sv-.30,.42,(.25,.5,.1),rate=.5); R.fx('steam',su+.02,sv,1.12,(.10,.55,.10),(1,.95,.9),.7); R.prop('kettle',su-.02,sv-.01,.905,30,sc=.85); R.snd('stove_hum',su,sv,.6,.8,1.6); R.snd('kettle_simmer',su,sv,1.,.6,1.4)
    R.put(D.bucket_iron(),su+.62,sv-.02,.07,20); R.put(join([KT.rock('ember',.045+.01*(i%3),i,50,.8,.4).move(.06*cos(i*2.1)*(i>0),.02*(i%3),.06*sin(i*2.1)*(i>0)) for i in range(7)]),su+.62,sv-.02,.07+.19); R.light(su+.62,sv-.05,.50,(1,.30,.08),1.6,reach=2,halo=.12,name='embers'); R.prop('shovel',su-.60,R.D-.16,.10,0,rx=-82,sc=.6); R.prop('gn_ember_rock',su+.38,sv-.52,.0,sc=.8)
    # table: mushroom bread in the making
    tu,tv=2.32,2.42; R.put(F.table(1.55,.78,.5,'rough',5),tu,tv,0,-3,q=0,col='box'); T=Top(R,tu,tv,.503,-3); T.put(decal('decal_flour',.72,.62,.003),-.1,.02,0,30)
    T.put(lathe('crumpet',[(0,0),(.115,.002),(.128,.012),(.112,.030),(.05,.040),(0,.041)],16).jitter(.006,14,2),-.10,.05); T.prop('rolling_pin',-.02,.22,12,0,sc=.8)
    for i,(n,dx,dz,s) in enumerate((('bread_mushroom',.42,.12,.9),('bread_mushroom',.60,-.08,.85),('bread_loaf',.36,-.20,.8),('jar_flour',-.55,-.22,.9),('jar_raisins',-.38,-.27,.85),('bowl_wood',-.62,.12,.9),('salt_cellar',-.20,-.27,.9),('knife_kitchen',.20,.10,.75),('mug',.70,.22,.72),('mushroom_a',.10,-.10,.8),('mushroom_a',.03,-.24,.7),('parchment',.12,.30,.7))): T.prop(n,dx,dz,None if n!='parchment' else 5,0,sc=s)
    T.put(lump_('mushroom_stem',.05,.02,.05),.24,-.02); u,v=T.at(.02,-.30); cands(R,u,v,.503,2,7,p=1.6,sc=.75); R.fx('steam',*T.at(.42,.12),.60,(.08,.3,.08),(1,1,1),.35)
    stool(R,1.55,1.70,10); stool(R,2.75,3.10,40); stool(R,2.05,3.14,None); stool(R,3.42,2.62,None,True)
    R.put(K.pot_rack(1.05,2,.32).scale(1,.56,1),tu,tv-.02,R.H,-3)
    # stores
    R.wall(F.cupboard(1.0,1.25,.34,7,open=True),'W',.92,0,.19); R.solid(.19,.92,.98,1.3,.36,0,90); R.wall(F.cupboard(.95,1.2,.34,8,open=False),'E',.90,0,.19,col='box')
    for i,(n,s,t) in enumerate((('jar_flour','W',.62),('jar_mushroom','W',.90),('jar_herbs','W',1.18),('jar_fish','E',.62),('teapot','E',1.10))): u,v,yw=R.w(s,t,.17); R.prop(n,u,v,1.262 if s=='W' else 1.212,yw,sc=.85)
    R.put(K.sink_stone(.85,.42,.52,1),.62,R.D-.27,0,180,col='box',surface='stone'); R.put(K.dish_stack(6,2).scale(.8),.20,3.45,.0); R.prop('pail_water',.32,3.75,0,sc=.8); R.prop('watering_can' if False else 'bucket_wood',1.22,4.32,0,sc=.75); R.fx('drip',.62,R.D-.27,1.2,(.02,0,.02),rate=.5)
    R.wall(F.shelf_wall(1.15,2,6,'wood_rough',.30,.18),'S',3.98,.95); [R.wall(K.jar_shelf_fill(1.0,4+i,.22,.13),'S',3.98,1.152+.30*i,.10) for i in(0,)]
    for i,n in enumerate(('bowl','teacup','jar_sweets')): u,v,yw=R.w('S',3.55+.20*i,.11); R.prop(n,u,v,1.455,yw,sc=.8)
    R.prop('sack_flour',4.26,4.32,0,sc=.95); R.prop('sack_flour',3.86,4.42,0,sc=.8); R.prop('barrel',4.18,3.78,0,sc=.58); R.prop('basket_bread',4.17,3.76,.50,sc=.8); R.prop('sack',3.45,4.42,0,sc=.55); R.fd('decal_flour',3.95,4.0,1.,.9,120)
    R.wall(BB.knife_board(.52,5,2),'N',3.70,1.12); R.wall(K.spice_rack(.5,3),'N',.95,1.0); R.wall(F.hooks_rail(.8,4,5),'N',.98,1.62) ; R.prop('basket_empty',3.35,.35,0,sc=.8); [R.prop(n,3.35+.07*cos(i*2),.35+.07*sin(i*2),.09+.02*i,sc=.9) for i,n in enumerate(('mushroom_a','mushroom_b','mushroom_a','mushroom_b'))]
    R.put(BB.garlic_string(.46,1),1.15,.80,R.H-.18,q=.35)
    herbs(R,((1.15,3.2),(3.45,2.7),(3.45,3.25)),seed=1); shrooms(R,3.45,1.05,R.H-.18,.7,5); shrooms(R,1.15,2.05,R.H-.18,.5,14)
    sconce(R,'W',3.62,1.12,1.4,5); R.light(2.3,.35,2.1,COLD,.6,'A',0,5,'draught',False)
    R.fd('decal_flour',2.0,2.95,1.1,1.,60); R.fd('decal_gnome_footprints',3.5,2.2,.42,.9,88); R.fd('decal_gnome_footprints',2.35,1.2,.42,.9,2); R.fd('decal_soot',su,3.55,1.3,.9,10); R.fd('decal_water_stain',.8,3.9,.9,.7,0); R.fx('dust',2.3,2.4,1.3,(4,1.8,4),(1,.75,.5),1.)
    # ================================================================ little doorways
    for a,u,v,ax in (('c53w',1.33,.69,90),('c53w',.45,.69,90),('c53e',.02,.69,90),('c53n',.665,.69,0)): R=Room(a); R.put(A.rib(1.36,R.H,'wood',seed=int(u*9)+len(a)),u if ax==90 else R.W/2,v if ax==90 else .69,0,ax)
    for a in ('c53w','c53e','c53n','c57w','c57e','c58'): z.mood(a,(.026,.020,.014),2,13,'amb_gnome',.25); skirt(Room(a),.18,.05,seed=len(a))
    R=Room('c53w'); sconce(R,'N',.89,1.12,2.6,3); R.light(.89,.75,2.05,WARM,1.6,'F',0,3,'candle',False); R.prop('sack_flour',.88,1.18,0,sc=.62); R.prop('crate_small',.95,.20,0,4,sc=.75)
    R=Room('c53n'); R.fd('decal_flour',.7,.4,.6,.5,30)
    # ================================================================ 54 hall of portraits
    R=Room('a54'); R.D=1.38; z.mood('a54',(.028,.018,.012),2,17,'amb_gnome',.35); skirt(R,.24,.07,seed=8)
    for i,u in enumerate((.16,2.93,4.38,7.02,9.38)): R.put(A.rib(1.38,R.H,'wood',seed=i),u,.69,0,90)
    ST_=('gold','wood','bark','thin','gold','bark','wood','gold')
    for i,(s,t,p) in enumerate((('N',.92,1),('N',2.30,2),('N',3.655,8),('N',5.05,3),('N',6.37,4),('N',7.65,5),('S',2.30,6),('S',5.05,7))):
        big=p==8; w=.56 if big else (.40,.44,.38,.42)[i%4]; h=w*1.25; y=.98 if big else 1.02+.05*(i%3); R.wall(F.picture_frame(f'portrait_{p}',w,h,'gold' if big else ST_[i],i),s,t,y,.004,**({})); R.wd('decal_dust',s,t,y+h/2,w*1.5,h*1.4)
        if i in(3,6): pass
        sconce(R,s,t,y-.24,1.7 if big else 0 if i in(6,7) else 1.4,i,'wax_red' if big else 'wax_white',off=.0,reach=2.6)
    R.sign('Great-Aunt. The flies are only paint. Most of them.',3.655,.05,1.3,.35)
    for i in range(13): R.put(sphere('ceramic_blue',.006,6,4).scale(1.7,.8,1)+Mesh(),3.655+g.normal(0,.22),.10+abs(g.normal(0,.13)),.0,g.uniform(0,360))
    w,h=.42,.52; R.wd('decal_dust','S',7.62,1.35,w,h); R.wd('decal_dust','S',7.62,1.35,w,h,180); u,v,yw=R.w('S',7.62); R.wall(KT.stud('iron_cast',.007,.02).rot(90,0,0),'S',7.62,1.66)                         # one picture has been taken down
    R.put(F.bench(1.05,.24,.29,2),7.62,1.38-.17,0,180,col='box'); R.prop('bu_hat_purple_a',7.30,1.20,.29,sc=.72); R.prop('book_d',7.85,1.21,.29,30,sc=.8); R.prop('gn_paint_red',7.62,1.20,.29,40,sc=.9)
    R.put(F.picture_frame('portrait_nook',.38,.475,'wood',5).rot(-14,0,0),6.72,1.31,.0,180)                                                  # and here it is, face out, on the floor
    for u,yw,s in((1.55,90,1),(4.55,90,2),(7.35,90,3)): rug(R,'rug_runner',u,.69,.80,2.7,yw,s)
    R.put(A.wall_niche(.36,.50,.18,seed=2).scale(1),R.W,.70,.78,-90); R.put(pm('gn_idol_black').scale(1.5),R.W-.11,.70,.852,-90); cands(R,R.W-.10,.58,.852,1,3,'wax_red',p=5.0,sc=.55,col=RED,reach=3); flame(R,R.W-.10,.83,.852+.05,False,.04); R.put(KT.candle(.05,.013,3,'wax_red'),R.W-.10,.83,.852); R.put(pm('fruit_black_small'),R.W-.07,.76,.852)
    R.prop('crate_small',10.32,1.22,0,5,sc=.7) if False else None; R.put(KT.block('wood_dark',.5,.32,.30,.01,3),R.W-.17,.70,0,-90) if False else None
    bunt(R,(4.5,.10,2.16),(8.2,1.28,2.16),10,.12,4); webs(R,'NW',.5); R.fd('decal_gnome_footprints',9.9,1.0,.40,.86,5); R.fx('dust',2.8,.7,1.3,(5,1.6,1.2),(1,.75,.5),.8); R.fx('dust',7.6,.7,1.3,(5,1.6,1.2),(1,.75,.5),.8); R.snd('stone_murmur',10.4,.7,1.,.22,1.2); R.snd('candle_flutter',3.6,.1,1.,.3,1.)
    z.put(lite(A.arch_portal(1.0,2.05,.30,'wood',4,(1.47,2.44)),.62),*(lambda c:(c.x,0,c.y))(AREAS['a54']['W'].exterior.intersection(AREAS['a57']['W'].buffer(.012)).centroid),0,area='a57'); c=AREAS['a54']['W'].exterior.intersection(AREAS['a57']['W'].buffer(.012)).centroid
    for s in(-1,1): z.solid(c.x+s*.62,0,c.y,.24,2.3,.3)
    # ================================================================ 55 fishing store: wet, blue, smells of river
    R=Room('a55'); z.mood('a55',(.010,.024,.036),1.5,14,'amb_gnome',.4); z.swap('a55','floor','cobble'); skirt(R,.24,.09,seed=11)
    beam(R,0,1.45,R.W,1.45,.18,.2,8); beam(R,0,3.05,R.W,3.05,.18,.2,9); beam_=R.H-.2
    # barred vent to the river over the door side: the cold key light
    gu=2.45; R.wall(quad('coal',(-.42,0,0),(.42,0,0),(.42,.42,0),(-.42,.42,0)),'N',gu,1.62,.004); R.wall(A.iron_grate(.86,.44,3),'N',gu,1.62,.035); [R.wall(KT.block('stone_floor',.24,.13,.12,.02,i).move(0,0,.05),'N',gu-.42+.21*i,1.47) for i in range(5)]
    R.light(gu,.28,1.78,COLD,12,'A',.0,8,'river',False); R.fx('shaft',gu+.1,.45,2.05,(.9,2.0,.6),(.35,.6,1),1.); R.light(3.7,.35,.35,COLD,2.0,'A',0,3,'under the door',False); R.snd('river_rush_far',gu,.1,1.8,.9,2.4); R.snd('drip_cave',4.8,3.2,1.5,.6,2.)
    for i,(t,w,h) in enumerate(((gu-.2,.30,.7),(gu+.22,.24,.5))): R.wall(card('algae_hang',w,h).move(0,-h,.02),'N',t,1.56)
    for u,v,s in((1.62,1.0,1.1),(2.62,1.08,1.05),(5.12,1.0,1.1)): R.prop('basket_fish',u,v,0,sc=s)
    for u,v,n in((.55,2.55,'pail_water'),(4.35,2.28,'pail_water'),(4.05,3.62,'pail_water'),(5.05,3.95,'pail_water'),(4.70,3.98,'bucket_wood')): R.prop(n,u,v,0,sc=1.0)
    R.put(D.net_fishing_stretched(1.7,1.15,2),.42,1.55,0,86); R.solid(.42,1.55,.25,1.1,1.9,0,0,'cloth')
    # gutting table under the lantern
    tu,tv=5.18,2.60; R.put(F.table(1.15,.62,.5,'rough',9),tu,tv,0,90,q=0,col='box'); T=Top(R,tu,tv,.503,90); T.put(decal('decal_fishguts',.6,.5,.003),0,.02); T.prop('fish_b',-.12,.0,15,sc=.9); T.prop('fish_a',.24,.12,-20,sc=.9); T.prop('fish_a',.34,-.10,30,sc=.8); T.prop('cleaver',-.42,.08,60,sc=.75); T.prop('knife_kitchen',.10,.22,5,sc=.7); T.prop('tr_fishbone_a',-.36,-.16,None,sc=.45); T.prop('bowl_wood',.48,.16)
    cands(R,*T.at(-.50,-.18),.503,2,3,p=2.6,live=2,sc=.7); stool(R,4.62,2.86,70); R.fd('decal_fishguts',4.75,2.4,.9,.8,40); R.fd('decal_slime',4.6,3.2,.8,.7,140)
    # rods, oars, coils
    for i in range(5): R.put(G.rod_fishing(1.45+.09*i,i).rot(-7-i,0,-5+3*i),5.20+.07*i,.28,0,i*8)
    R.prop('barrel',5.35,.36,0,sc=.55) if False else R.put(pm('barrel').scale(.55),5.28,.34,0,10,col='cyl'); R.prop('oar',4.62,.16,.02,0,rx=-80,rz=0,sc=.8) if False else R.put(pm('oar').rot(0,0,0).scale(.85).rot(0,90,0).rot(-82,0,0),4.72,.20,.03); R.prop('rope_coil',.52,3.0,0,20,sc=.7); R.prop('crate',.42,.42,0,6,sc=.85); R.prop('crate_small',.42,.40,.47,-8); R.prop('bu_welly_small',2.9,4.12,0,170); R.prop('bu_welly_small',3.06,4.16,0,188); None
    R.wall(F.hooks_rail(.34,1,3),'N',4.52,1.08); u,v,_=R.w('N',4.52,.13); R.prop('spray_bottle_iron',u,v,.92,20,hang=True); R.sign('FOR LIZARDS. Not for soup.',4.52,.1,1.22,.18); R.wall(KT.warp(box('wood_rough',.36,.15,.018,.004),.004,2),'N',4.52,1.24)
    # drying line
    y=2.12; R.put(tube('rope',[(.05,y+.02,2.05),(1.6,y-.05,2.12),(3.4,y-.05,2.2),(5.6,y+.02,2.28)],.006,5,cap=False),0,0)
    for i in range(8): u=1.5+i*.40; f=KT.fishy(.30+.05*(i%3),('skin_fish','fish_scale','skin_fish')[i%3],i); f=f.rot(0,0,0); lo,hi=f.bounds(); f=f.move(-(hi[0]),0,0).rot(0,0,90); hi=f.bounds()[1]; R.put(f.move(0,-hi[1],0)+tube('rope',[(0,.06,0),(0,-.02,0)],.0025,3,cap=False),u,2.12+.03*i-.02,y-.10,g.uniform(-30,30))
    R.fx('drip',2.7,2.2,1.72,(1.4,0,.05),rate=1.2); R.fx('drip',4.6,3.4,R.H,(.4,0,.3),rate=.7); R.fx('mist',2.6,1.6,.15,(4.5,.4,3.2),(.45,.7,1),.6)
    lantern(R,2.20,3.05,1.60,7.0); 
    for u,v,w,a in((2.9,1.5,1.7,10),(1.6,2.5,1.3,70),(4.4,3.3,1.3,130),(.9,3.7,1.2,200),(3.6,2.7,1.1,40)): R.fd('decal_puddle',u,v,w,w*.8,a)
    R.fd('decal_gnome_footprints',2.15,3.9,.42,.9,8); R.fd('decal_gnome_footprints',2.4,2.6,.42,.9,24); R.wd('decal_water_stain','E',3.4,1.3,1.6,1.4); R.wd('decal_water_stain','N',1.1,1.5,1.4,1.2); R.wd('decal_moss','W',2.4,.5,1.1,.8); R.wd('decal_moss','S',4.6,.4,1.1,.7); MP(z,'a55',12,4,False,(.12,.34),'wall|floor',lump=.035); MP(z,'a55',4,9,True,(.10,.2),'wall',lump=.03); webs(R,'SE',.5)
    portal(R,'a55','c55','z',1.10,2.18,'brick',2,(1.47,2.44))
    # ================================================================ c55
    R=Room('c55'); R.vN=1.61; z.mood('c55',(.018,.020,.020),2,16,'amb_gnome',.4); skirt(R,.2,.06,seed=14)
    for i,(u,v,ax) in enumerate(((.735,1.15,0),(2.6,2.26,90),(4.6,2.26,90),(7.0,2.26,90),(8.5,2.26,90))): R.put(A.rib(1.47 if not ax else 1.26,R.H,'wood',seed=i+3),u,v,0,ax)
    lantern(R,.80,2.20,1.66,6.0); sconce(R,'N',3.6,1.14,1.6,2); sconce(R,'S',7.75,1.12,1.6,4)
    R.prop('barrel',.32,2.62,0,sc=.58); R.prop('basket_empty',.36,2.60,.51,sc=.72); R.prop('crate_small',.80,2.70,0,3,sc=.8); R.prop('pail_water',3.2,1.80,0,sc=.8); R.prop('fish_a',1.05,.8,0,30,sc=.8); R.wall(F.hooks_rail(.8,3,2),'N',5.0,1.10); [R.wall(F.coat_hanging(c,i+20,.75,w=.17),'N',4.77+.46*i,1.14,.055) for i,c in enumerate(('cloth_tweed','cloth_blue'))]; R.prop('bu_welly_small',4.7,1.80,0,5); R.prop('bu_hat_red_a',7.4,1.82,0,sc=.78)
    bunt(R,(2.7,1.7,2.15),(4.5,2.8,2.15),6,.10,6); R.wd('chalk_arrow','S',4.1,1.05,.42,.21); R.wd('decal_water_stain','W',1.0,1.4,1.1,1.0); R.fd('decal_puddle',.7,.5,1.,.8,20); R.fd('decal_gnome_footprints',.75,1.5,.42,.9,4); R.fd('decal_gnome_footprints',2.0,2.3,.42,.9,95); R.fd('decal_gnome_footprints',5.1,2.25,.42,.9,88); R.light(.75,.3,1.9,COLD,1.6,'A',0,4,'blue',False); R.fx('dust',4.8,2.25,1.2,(8,1.6,1.1),(1,.8,.6),.8)
    portal(R,'c55','a59','x',.95,2.1,'stone',5,(1.28,2.44))
    # ================================================================ 56 gnome home II: the whittlers
    R=Room('a56'); z.mood('a56',(.032,.021,.011),2,13,'amb_gnome',.16); beam(R,1.3,0,1.3,R.D,seed=11); beam(R,2.95,0,2.95,R.D,seed=12)
    for i,(s,a,b) in enumerate((('N',.02,4.20),('W',.02,4.20),('S',1.85,4.20),('E',.02,4.20))): wains(R,s,a,b,1.02,'wood_rough',i+40)
    R.wd('decal_water_stain','N',2.0,1.7,1.5,1.0); R.wd('decal_soot','W',2.2,1.75,.8,.9)
    R.put(F.bunk_bed(4,mats=('cloth_blue','cloth_patch')).scale(-1,1,1),.80,.46,0,90,col='box'); R.put(F.bunk_bed(5,mats=('cloth_patch','cloth_purple_felt')),3.42,.46,0,-90,col='box'); R.put(F.bunk_bed(6,mats=('cloth_tweed','cloth_green')),3.77,3.42,0,180,col='box')
    for i,(u,v,y,c,s) in enumerate(((.95,.42,.44,'cloth_mustard',.62),(.62,.44,1.14,'cloth_red_felt',.66),(3.25,.42,.45,'cloth_patch',.62),(3.60,.44,1.14,'cloth_tweed',.6),(3.75,3.15,.45,'fur_wool',.6),(3.76,3.45,1.14,'cloth_patch',.66))): R.put(F.cloak_heap(c,i,s,.20),u,v,y,i*77)
    plaster(R,'N',.05,4.18,1.02,2.30,'paper_old',.36,51,3); plaster(R,'E',.05,4.18,1.02,2.30,'paper_old',.36,52,3); lantern(R,2.02,1.98,1.62,9.0); R.light(.95,3.2,1.9,(1,.62,.32),3.0,'F',0,4,'bounce',False)
    tu,tv=2.02,2.22; R.put(F.table(1.2,.70,.5,'rough',12),tu,tv,0,4,q=0,col='box'); T=Top(R,tu,tv,.503,4); T.put(decal('decal_sawdust',.95,.62,.003),0,0); T.prop('gn_idol_wip',-.02,.05,12,sc=1.5); T.prop('gn_idol_pale',.30,-.12,-20,sc=1.1); T.prop('knife_kitchen',.18,.18,50,sc=.55); T.prop('hammer_gnome',-.34,.16,20,sc=.6); T.prop('mug',-.46,-.18,None,sc=.72); T.prop('bread_loaf',.46,.16,None,sc=.55)
    ch=lambda i:tube('wood_fancy',[(0,.010,0),(.035,.011,0),(.075,.010,0)],[.008,.011,.008],6)+box('steel',.065,.003,.008+.003*i,.001).move(.105,.009,0)
    for i in range(4): T.put(ch(i),-.20+.035*i,-.24,0,-80+7*i)
    def curl(i): a=np.linspace(0,g.uniform(3,7),7); r=np.linspace(.010,.021,7); q=np.stack([np.stack([np.cos(a)*r,np.sin(a)*r+.02,a*.002+o],1) for o in(-.009,.009)],1); return KT.two(KT.loft('wood_plank' if i%2 else 'wood_rough',q,closed=False,cap=False))
    for i in range(11): T.put(curl(i),g.uniform(-.4,.4),g.uniform(-.25,.25),0,g.uniform(0,360))
    for i in range(14): R.put(curl(i),tu+g.normal(0,.42),tv+.25+g.normal(0,.36),0,g.uniform(0,360))
    cands(R,*T.at(.02,-.22),.503,3,9,p=3.6,sc=.8); cands(R,.17,3.00,1.22,2,3,p=1.0,sc=.6,halo=.08); R.fd('decal_sawdust',tu,tv+.4,1.5,1.2,30); rug(R,'rug_animal',2.2,3.35,1.25,.98,24,4)
    stool(R,1.98,1.52,5); stool(R,1.10,2.15,80); stool(R,1.72,2.92,None); stool(R,2.52,2.90,None,True)
    # the shelf: all of them the same, all of them facing you
    R.wall(F.shelf_wall(1.55,2,8,'wood_dark',.32,.17),'W',2.30,1.02)
    for j in range(2):
        for i in range(6): u,v,_=R.w('W',1.68+.245*i,.10); R.prop(('gn_idol','gn_idol_pale','gn_idol_black')[(i*2+j)%3],u,v,1.222+.32*j,88+g.uniform(-9,9),sc=(.95,1.15,.8)[(i+j)%3]*(1.25 if j==0 else 1))
    R.wall(F.cupboard(.85,1.15,.32,11),'E',1.92,0,.18,col='box'); [R.prop(n,R.W-.17,1.62+.2*i,1.162,-90,sc=.82) for i,n in enumerate(('jar_fish','jar_teeth','monkey_brass'))]
    for i in range(5): R.put(KT.rod('bark_oak',(0,.05,-.28),(0,.05,.28),.045+.006*(i%3),8).move(.10*(i%3)+.05*(i//3),.088*(i//3),0),.18,3.62,0,4*i-6)
    R.put(KT.block('bark_oak',.30,.30,.30,.05,4,.01).map(lambda v:v),.36,2.98 if False else 4.02,0,20) if False else None; R.prop('axe',.45,3.15,0,40,sc=.6); R.prop('gn_slipper_blue',2.95,2.55,0); R.prop('gn_slipper_blue',2.88,2.70,0); R.prop('gn_slipper_red',1.35,.98,0); R.prop('bu_hat_purple_a',3.0,1.05,0,sc=.76); R.prop('gn_idol_pale',2.72,3.75,0,200,sc=1.6); R.prop('book_b',.40,3.98,0,sc=.8) if False else None
    R.put(box('wood_fancy',.26,.05,.18,.006)+quad('copper',(-.12,.0515,.08),(.12,.0515,.08),(.12,.0515,-.08),(-.12,.0515,-.08)),3.28,3.62,.285,82); R.put(coins(6,.09),3.10,3.62,0,q=0)     # a flat box under the mattress, not quite pushed back
    sconce(R,'S',2.30,1.24,2.4,2); R.light(3.2,1.0,2.0,(.42,.58,1),1.8,'A',0,4.5,'gloom',False); herbs(R,((1.3,2.7),(2.95,1.9)),seed=4); bunt(R,(.1,3.9,2.2),(4.1,2.75,2.2),10,.16,7,mats=('cloth_tweed','cloth_green','cloth_purple_felt','cloth_sack')); webs(R,'NW NE',.45); R.wall(F.picture_frame('parchment_3',.24,.21,'bark',4),'S',3.0,1.3,.02) ; R.fd('decal_gnome_footprints',1.2,3.5,.42,.9,4)
    R.fx('dust',2.1,2.1,1.2,(3.6,1.8,3.6),(1,.8,.5),1.1); R.snd('candle_flutter',tu,tv,.7,.3,1.); R.sign('They are all of the same face.',.1,2.3,1.35,.4)
    # ================================================================ 57 tactical room
    R=Room('a57'); z.mood('a57',(.022,.013,.009),2,15,'amb_gnome',.25); skirt(R,.26,.08,seed=17)
    for i,v in enumerate((.95,2.75,4.75)): beam(R,0,v,R.W,v,.20,.20,14+i); [R.wall(A.corbel(.2,.24,.2,seed=i),s,v,R.H-.43) for s in 'WE' if not(3.1<v<4.7)]
    for s,a,b in(('N',.05,1.55),('N',3.2,4.5),('S',.05,4.5),('E',4.7,6.05),('W',4.7,6.05)): plaster(R,s,a,b,.30,1.95,'paper_old',.26,int(a*7)+ord(s),2)
    tu,tv=2.28,2.72; rug(R,'rug_small',tu,tv,2.5,1.75,90,5); R.put(D.map_table(1.95,1.15,.52,3),tu,tv,0,90,q=0); R.solid(tu,tv,1.95,.52,1.15,0,90); T=Top(R,tu,tv,.525,90)
    for i in range(10):
        a=i/10*6.283+.3; dx,dz=.80*cos(a),.46*sin(a); n=2 if i%3==0 else 1
        T.put(D.candle_cluster(n,i+3,'wax_red' if i%4==1 else 'wax_white',.62),dx,dz,q=.42); tp=D.candle_tops(n,i+3,.62)
        for k,(x,y,q) in enumerate(tp): u,v=T.at(dx+x,dz+q); flame(R,u,v,.525+y,False,.046)
    for dx,dz in((-.55,.0),(.55,.05)): u,v=T.at(dx,dz); R.light(u,v,.525+.42,CANDLE,2.0,reach=4.5,halo=.0,glow=False)
    for i in range(7): T.prop(('gn_peg_black','gn_peg_red')[i%2 if i<6 else 0],-.35+.10*i+g.uniform(-.03,.03),g.uniform(-.25,.25),None,.012)
    T.prop('chess_king_black',.30,-.12,20,.012,sc=.55); T.prop('dagger_serrated',-.18,.18,35,.012,sc=.55); T.prop('gn_idol_black',.02,.03,-90,.012,sc=1.25); T.prop('mug',.86,.30,None,0,sc=.72); T.prop('quill',.62,.36,20,sc=.8)
    R.sign('The Magical Forest. Every red pin is a tree they want.',tu,tv,.55,.45)
    for u,v,a in((1.22,2.15,80),(1.25,3.05,100),(3.36,1.95,-85),(3.40,2.72,-95),(3.32,3.45,-70),(2.25,1.28,5)): R.prop('chair_small',u,v,0,a,sc=.86)
    # the lamp over the table: war-room light
    hb=1.42; R.put(lathe('iron_cast',[(.21,0),(.215,.006),(.13,.085),(.05,.13),(.03,.15),(0,.152)],16)+lathe('copper',[(0,.148),(.028,.146),(.048,.126),(.128,.081),(.208,.002)][::-1],16).flip()+chain_('iron_chain',.15,R.H-hb),tu,tv,hb); R.put(KT.candle(.05,.016,2),tu,tv,hb+.0); flame(R,tu,tv,hb+.05,True,.06); R.light(tu,tv,hb-.03,(1,.62,.32),6.5,reach=6,halo=.18,name='lantern')
    # books, some of them best left shut
    R.wall(F.bookshelf_plain(1.45,1.55,True,3,.26),'W',1.35,0,.15,col='box'); R.wall(F.bookshelf_root(1.35,1.85,4,.32,5),'E',1.45,0,0); R.solid(R.W-.2,1.45,1.5,1.9,.36,0,-90)
    R.prop('skull_sheep',.17,1.02,1.555,90,sc=.8); R.prop('jar_insects',.17,1.55,1.555,90,sc=.85); R.prop('hourglass',.17,1.82,1.555,90,sc=.8); cands(R,.17,.72,1.555,2,4,'wax_red',p=2.0,sc=.6,col=RED,reach=3)
    R.wall(F.cupboard(1.0,1.25,.34,14),'S',.85,0,.19); R.solid(.85,R.D-.19,.98,1.3,.36); [R.prop(n,.50+.17*i,R.D-.17,1.262,180,sc=.85) for i,n in enumerate(('jar_sweets','jar_fish','jar_hair'))]
    R.put(F.trestle_table(1.35,.42,.46,4),3.45,R.D-.28,0,0,col='box'); S_=Top(R,3.45,R.D-.28,.463); S_.prop('book_open',-.05,.02,180,sc=.95); S_.prop('book_a',-.42,.0,None,sc=.9); S_.prop('book_e',-.42,.0,20,.055,sc=.9); S_.prop('scroll',.30,.06,70); S_.prop('scroll',.36,-.06,50); S_.prop('inkpot',.17,-.08); S_.prop('jar_teeth',.55,.02); cands(R,3.25,R.D-.42,.463,3,6,p=3.0,live=2,sc=.7)
    R.wall(D.notice_board(1.05,.66,5),'S',3.45,1.0); 
    for i,(p,q) in enumerate((((3.1,1.45),(2.55,1.72)),((3.6,1.25),(2.4,1.3)),((3.8,1.5),(4.3,1.85)),((3.35,1.6),(3.2,1.98)))): R.put(tube('cloth_red_felt',[(p[0],p[1],0),((p[0]+q[0])/2,(p[1]+q[1])/2-.05,.01),(q[0],q[1],0)],.0028,3,cap=False),0,R.D-.055)
    R.wall(F.picture_frame('parchment_1',.24,.32,'thin',1),'S',2.32,1.15,.02); R.wall(F.picture_frame('scroll_text',.20,.38,'thin',2),'S',2.02 if False else 4.28,1.72-.2,.02)
    R.put(quad('runes_circle',(-.42,0,.42),(.42,0,.42),(.42,0,-.42),(-.42,0,-.42),uv='fit'),.62,.62-.0,.010) if False else None
    for i in range(3): R.put(BB.garlic_string(.4,i),3.5+.25*i,.95,R.H-.2) if False else None
    herbs(R,((.7,.95),(3.6,4.75)),seed=6); bunt(R,(.15,4.75,2.16),(4.4,2.80,2.16),8,.2,9,'bones'); RT.cards_on_surface(z,'a57',list(RT.ROOT_CARDS),9,(.25,.5),'ceil',4,clear=1.8,box=None); z.put(RT.root([[R.x0+4.45,2.38,R.z0+.2],[R.x0+3.7,2.36,R.z0+1.0],[R.x0+2.9,2.40,R.z0+1.6],[R.x0+2.4,2.36,R.z0+2.3],[R.x0+2.1,2.40,R.z0+2.9]],.06,.012,3,mat='bark_black'),0,0,0,area='a57')
    R.light(4.2,5.6,1.9,(.36,.55,1),1.6,'A',0,5,'gloom',False); webs(R,'NE SW SE',.5); R.prop('stool_small',1.75,5.60,0,sc=.82); R.prop('book_c',1.75,5.60,.285,30,sc=.8); R.prop('bu_hat_purple_c',2.05,5.35,0,sc=.78); R.prop('parchment',2.9,4.0,0); R.prop('book_f',1.35,5.0,0,sc=.8); R.put(B.book_pile(7,4).scale(.85),4.25,4.98,0,30,col='box'); R.put(B.book_pile(4,8).scale(.85),.30,2.42 if False else 4.95,0,10,col='box')
    R.fd('decal_gnome_footprints',2.4,4.2,.42,.9,92); R.fd('decal_wax',tu-.75,tv+.6,.3,.3); R.fd('decal_scratches',2.3,5.0,1.,1.,20); R.fx('dust',tu,tv,1.1,(3.4,1.2,3.4),(1,.75,.45),1.2); R.snd('stone_murmur',4.4,1.4,1.2,.35,1.2); R.snd('candle_flutter',tu,tv,.7,.4,1.)
    for a,u in(('c57w',.62),('c57e',.04),('c58',.60)): R=Room(a); R.put(A.rib(1.36,R.H,'wood',seed=int(u*9)+3),u,.69,0,90)
    R=Room('c57e'); sconce(R,'S',.38,1.10,1.8,2,'wax_red',ROSE)
    # ================================================================ 58 leaders' room: low, close, muddy
    R=Room('a58'); z.mood('a58',(.034,.017,.013),1.5,11,'amb_gnome',.1); z.swap('a58','walls','brick_old')
    for v in(.75,2.95,3.95): beam(R,0,v,R.W,v,.13,.085,int(v*9),'bark_oak')
    for i,(s,a,b) in enumerate((('E',.4,4.1),('S',.1,2.0))): wains(R,s,a,b,.70,'wood_painted_floral',i+60)
    bu,bv=3.62,2.30; rug(R,'rug_animal',2.55,2.35,1.3,1.02,85,6); R.put(F.bed_double(1.05,1.4,'fancy',2,'cloth_patch'),bu,bv,0,-90,col='box'); R.put(F.cloak_heap('cloth_red_velvet',3,.7,.14),3.35,2.52,.50,30)
    for i,(dv,m) in enumerate(((-.62,'cloth_red_velvet'),(.62,'cloth_red_velvet'))): R.wall(F.wall_hanging(m,.42,1.35,i,2,False,.05),'E',bv+dv*1.15,.36,.03)
    R.wall(F.picture_frame('portrait_4',.24,.30,'gold',1),'E',bv-.17,1.30,.03); R.wall(F.picture_frame('portrait_6',.24,.30,'gold',2),'E',bv+.17,1.30,.03)
    for v,sd in((1.42,1),(3.20,2)): R.put(F.stool('plank',sd,.34),4.20,v,0,90,col='box')
    cands(R,4.22,1.42,.345,3,3,p=5.0,live=2,sc=.7,col=ROSE); R.prop('mug',4.12,3.13,.345,sc=.72); R.prop('book_d',4.25,3.27,.345,sc=.7); R.fx('steam',4.12,3.13,.42,(.03,.2,.03),(1,1,1),.35); R.put(KT.candle(.07,.014,5),4.30,3.12,.345); flame(R,4.30,3.12,.415,True,.045); R.light(4.18,3.10,.52,ROSE,3.0,reach=4,halo=.1); R.light(2.2,2.3,1.35,ROSE,2.2,'A',0,4,'bounce',False)
    # wardrobe that will not shut
    wu=1.25; R.wall(F.wardrobe(.95,1.42,.45,True,3,clothes=('cloth_red_felt','cloth_mustard','fur_wool','cloth_green','cloth_purple_felt','cloth_tweed')),'N',wu,0,.24); R.solid(wu,.24,.98,1.5,.46)
    for i,(u,v,y,c,s) in enumerate(((1.05,.36,.34,'fur_wool',.42),(1.42,.38,.33,'cloth_red_felt',.40),(1.18,.80,.0,'cloth_mustard',.55),(1.60,.72,.0,'cloth_polka',.48),(1.30,.30,.50,'cloth_blue',.40),(.75,.95,.0,'cloth_green',.42))): R.put(F.cloak_heap(c,i+9,s,.17),u,v,y,i*63)
    R.prop('skull_gnome',.95,.20,.55,25,sc=.9); R.prop('bu_hat_red_c',.45,.45,0,sc=.8)
    # paint, mirror and crowns: they were in the middle of something
    mu,mv=1.35,3.62; rug(R,'rug_circle',mu,mv,1.25,1.25,0,8); R.wall(F.mirror_frame('mirror_haunted',.40,.60,'bark' if False else 'gold',3),'S',mu,.42,.035); [R.prop(n,mu+.42*sin(a),mv+.10-.30*cos(a),.014) for n,a in(('gn_paint_green',-.9),('gn_paint_red',-.3),('gn_paint_mud',.35),('gn_paint_white',.95))]
    R.prop('gn_crown',mu+.02,mv+.22,.014); R.prop('gn_crown',.52,3.95,.0,sc=.9); R.prop('gn_crown',4.32,1.52 if False else 3.95,.0); R.prop('stick',.62,3.35,.0,30,sc=.7); R.prop('stick',.70,3.40,.02,75,sc=.7); cands(R,.72,4.15,0,3,8,'wax_red',p=3.4,live=2,sc=.75,col=RED); cands(R,1.95,4.18,0,4,4,p=3.8,live=2,sc=.75,col=ROSE)
    [R.wd('decal_mud','S',t,y,.20,.22,rz) for t,y,rz in((.62,.95,10),(.86,1.10,-15),(1.98,.98,30),(2.25,1.12,-8))]; R.fd('decal_mud',1.6,3.2,.9,.8,40); R.fd('decal_gnome_footprints',2.3,3.2,.42,.9,60)
    # Grimm's mail and toothed shield on their stand
    au,av=2.75,.38; R.put(F.hooks_rail(.5,2,3),au,.0,1.18,0); R.put(F.coat_hanging('iron_chain',5,.72,hood=False,w=.2).remat('iron_chain'),au-.02,.055,1.22,0); sh=pm('shield_wood'); R.put(sh.scale(.62),3.42,.12,.03,0,rx=-8); [R.put(tube('bone',[(0,0,0),(.004,.02,.012),(.0,.045,.014)],[.010,.008,.001],5),3.42+.17*cos(a),.16,.24+.17*sin(a)*1.0,0,rz=math.degrees(a)-90) for a in np.arange(12)/12*6.283]; R.prop('hammer_gnome',3.05,.30,0,20)
    R.put(join([KT.rod('bark_oak',(-.22,0,0),(.22,.02,0),.007,5),KT.rod('bark_oak',(0,.01,-.18),(.02,0,.18),.006,5)]+[tube('rope',[(x,0,q),(x,-.12-.05*i%3,q)],.0018,3,cap=False)+card(('feathers','leaf_branch_autumn','fishbones_card')[i%3],.09,.09).rot(0,50*i,0).move(x,-.24-.05*i%3,q) for i,(x,q) in enumerate(((-.2,0),(.2,0),(0,-.16),(.02,.16),(0,0)))]),3.45,2.35,1.66)
    bunt(R,(.1,2.95,1.62),(2.6,4.3,1.62),8,.10,3,'bones'); RT.roots_on_walls(z,'a58',5,3,(.015,.04),'wall',(.8,2.0),'bark_black',ymin=.4); RT.cards_on_surface(z,'a58',list(RT.ROOT_CARDS),8,(.14,.24),'ceil',3,clear=1.5)
    R.light(1.6,1.9,1.40,MOSS,.8,'A',0,4,'sickly',False); sconce(R,'W',1.42,1.0,1.7,2,'wax_white',ROSE); sconce(R,'N',2.20,1.02,1.7,4,'wax_white',ROSE); lantern(R,2.05,1.45,1.12,3.6,'lantern_brass',ROSE,5) if False else None; webs(R,'SE NE',.35); R.prop('gn_slipper_red',2.95,2.98,0,90); R.prop('gn_slipper_green',2.92,1.70,0,80); R.prop('gn_slipper_green',2.98,1.82,0,95); R.prop('tankard',2.30,1.30,0,sc=.7); R.fx('dust',2.2,2.3,.9,(3.8,1.4,3.8),(1,.7,.45),.9); R.snd('root_creak',4.3,.6,1.,.5,1.4); R.snd('candle_flutter',4.2,1.4,.5,.3,1.)
    # ================================================================ 59 dining room
    R=Room('a59'); z.mood('a59',(.034,.021,.012),2,14,'amb_gnome',.2); beam(R,0,1.0,R.W,1.0,seed=21); beam(R,0,3.45,R.W,3.45,seed=22)
    for i,(s,a,b) in enumerate((('N',.02,4.24),('S',.02,4.24),('W',.02,1.36),('W',2.86,4.49),('E',.02,1.60),('E',3.15,4.49))): wains(R,s,a,b,.86,('wood_plank','wood_dark')[0],i+80)
    for s in 'NS': plaster(R,s,.05,4.2,.86,2.28,'paper_old',.42,ord(s)+4,3)
    rug(R,'rug_runner',2.05,2.13,.86,3.1,90,7)
    for k,(tv,sd) in enumerate(((1.08,1),(3.30,2))):
        tu=1.88; R.put(F.trestle_table(1.75,.64,.5,sd),tu,tv,0,(-2,3)[k],q=0,col='box'); T=Top(R,tu,tv,.503,(-2,3)[k]); T.put(BB.table_runner(1.5,.24,.0,'cloth_linen',k).move(0,-.0,0),0,0,.0) if False else None
        for i in range(3):
            for s in(-1,1):
                if (k,i,s)==(1,2,1): continue
                x=-.56+.56*i+g.uniform(-.03,.03); q=s*.20; T.prop('gn_plate',x,q,None); T.put(pm('fork').scale(.72),x-.13,q,0,0 if s>0 else 180,q=.5); T.put(pm(('knife_kitchen','spoon')[i%2]).scale((.5,.72)[i%2]),x+.13,q,0,0 if s<0 else 180,q=.5)
                if (i+k+s)%2==0: T.put(pm('tr_fishbone_a').scale(.32),x,q,.019,g.uniform(0,360),q=.5)
                elif (i+k)%3==0: T.prop('bread_loaf',x,q,None,.021,sc=.42)
                if (i+k+(s>0))%2: T.prop('tankard',x+.17,q-s*.10,None,sc=.62)
        u,v=T.at(.28*(-1)**k,0); cands(R,u,v,.503,4,11+k,p=4.0,live=2,sc=.8); T.prop(('pot_big','basket_bread')[k],-.24*(-1)**k,0,None,0,sc=(.62,.62)[k]); T.prop('salt_cellar',.03,.02,None,sc=.8)
        if k==0: a,b=T.at(-.24,0); R.fx('steam',a,b,.70,(.12,.4,.12),(1,.95,.85),.6); T.prop('ladle',-.02,.10,70,sc=.7)
    for u,v,a,f in((1.35,.48,0,0),(1.95,.46,10,0),(2.55,.50,0,0),(1.40,1.68,0,0),(2.45,1.70,0,1),(.72,1.10,90,0),(1.35,2.72,0,0),(1.30,3.92,0,0),(2.0,3.96,0,0),(2.75,3.98,0,1),(3.02,3.25,90,0)): stool(R,u,v,None,bool(f))
    # somebody's pet is not at home: chain, collar, dish, straw
    lu,lv=2.42,3.12; R.put(KT.chain('iron_chain',[(lu,.10,lv),(lu+.18,.012,lv-.15),(lu+.42,.012,lv-.10),(lu+.62,.012,lv+.14),(lu+.95,.012,lv+.12)],.050,.030,.0050,2),0,0); R.put(KT.torus('leather',.085,.012,16,6,'y').scale(1,1.6,1).move(0,.02,0)+KT.torus('iron_cast',.018,.004,8,4,'y').move(-.10,.02,0)+box('brass',.03,.022,.008,.002).move(.085,.009,0),lu+1.06,lv+.12); R.put(PL.nest_straw(.36,3,True),3.62,3.85,0,20); R.prop('bowl',3.30,3.98,0,sc=.8); [R.prop(n,3.55+g.normal(0,.18),3.70+g.normal(0,.16),.03,sc=.4) for n in('tr_fishbone_b','tr_fishskull','tr_fishbone_a')]; R.fd('decal_straw',3.5,3.8,1.1,1.,70); R.wd('decal_scratches','E',3.75,.45,.6,.5); R.sign('BISCUIT',3.30,3.98,.06,.12)
    # the embroidered forest does not quite cover what it should
    R.wall(F.wall_hanging('hanging_forest',2.05,2.02,2,6,True,.04),'E',1.50,.16,.165,q=0); [R.wall(KT.beam('wood_dark',(0,0,0),(0,0,.20),.05,.05,.008,3),'E',t,2.17) for t in(.58,2.44)]; R.sign('There is a draught behind this cloth.',R.W-.1,2.55,1.1,.3)
    R.light(R.W-.16,2.62,.35,RED,5.5,'F',0,4,'behind',False); R.light(R.W-.14,2.70,1.55,(1,.20,.08),2.4,'F',0,3,'behind',False); R.wall(quad('ember',(-.40,.004,0),(.40,.004,0),(.40,.026,0),(-.40,.026,0)),'E',2.37,0,.02,q=0); R.fx('embers',R.W-.25,2.5,.05,(.2,.8,.7),(1,.35,.2),.6); R.fx('mist',R.W-.5,2.5,.08,(3,.25,3),(1,.30,.18),.35); R.fd('decal_blood_old',3.85,2.72,.5,.5,40); R.fd('decal_blood_drag',3.75,2.45,.34,1.0,86); z.put(RT.root([[R.x0+R.W,.02,R.z0+3.02],[R.x0+3.95,.05,R.z0+3.10],[R.x0+3.65,.03,R.z0+2.98],[R.x0+3.35,.02,R.z0+3.08]],.035,.006,8,mat='bark_black'),0,0,0,area='a59')
    R.wall(F.shelf_wall(1.5,2,12,'wood_dark',.30,.20),'N',1.55,1.05)
    for i in (0,2,3,5): u,v,_=R.w('N',.95+.24*i,.12); R.prop(('tankard','gn_plate','mug','tankard','jar_sweets','bottle_wine')[i],u,v,1.253,sc=.72 if i!=5 else .8); R.prop(('bowl','monkey_brass','gn_idol','bowl','gn_idol_black','teapot')[i],u,v,1.553,sc=.8)
    R.put(pm('barrel').scale(.66).rot(90,0,0).move(0,.27,0)+KT.block('wood_dark',.5,.10,.12,.01,4).move(0,0,-.16)+KT.block('wood_dark',.5,.10,.12,.01,5).move(0,0,.16),.42,4.12,.0,90,col='box'); R.fd('decal_puddle',.85,4.05,.5,.45,0); R.put(K.dish_stack(7,5).scale(.8),.34,.34,.29); R.put(F.bench(.8,.26,.29,6),.45,.36,0,0,col='box')
    lantern(R,2.05,2.18,1.72,3.4); bunt(R,(.1,.6,2.2),(3.9,3.6,2.2),11,.18,11); shrooms(R,.5,3.45,R.H-.18,.6,21); herbs(R,((3.2,1.0),(3.3,3.45)),seed=8); webs(R,'NW SW NE',.4)
    R.wall(F.picture_frame('portrait_2',.30,.375,'gold',6),'S',3.0,1.2,.03); R.wall(F.picture_frame('rug_animal',.34,.26,'wood',7),'S',1.2,1.32,.03) if False else None; sconce(R,'S',1.45,1.2,2.2,7)
    R.fd('decal_gnome_footprints',3.3,2.2,.42,.9,90); R.fx('dust',2.1,2.2,1.3,(3.8,1.8,3.8),(1,.75,.5),1.); R.snd('candle_flutter',2.1,1.1,.7,.3,1.); R.snd('stump_laugh_far',4.4,2.4,1.,.35,1.); R.snd('rat_scratch_far',3.7,4.3,.2,.3,1.)
    # ================================================================ 60 altar of the evil stump
    R=Room('a60'); z.mood('a60',(.022,.010,.008),1.2,10,'amb_crypt',.5); su,sv=2.42,2.22
    R.put(stump_face(ST.evil_stump(1.34,0)).scale(1.44),su,sv,.33,-84,q=0); R.put(lathe('stone_floor',[(1.06,0),(1.06,.15),(1.02,.17),(.93,.17),(.93,.32),(.89,.34),(0,.34)],22).jitter(.012,3,5).boxuv(),su,sv,0,0,q=0); X,Q=R.at(su,sv); [z.cyls.append(dict(c=np.array([X,h/2,Q]),r=r_,hh=h/2,q=[0,0,0,1],surface='wood')) for r_,h in((.60,1.60),(.80,.68),(1.04,.17),(.92,.34))]
    skirt(R,.24,.08,seed=23); wallroots(R); RT.cards_on_surface(z,'a60',list(RT.ROOT_CARDS),14,(.22,.55),'ceil',6,clear=1.75)
    pile=[N.bone_pile(.52,1),N.bone_pile(.44,2),N.bone_pile(.52,4)]
    for i,(u,v,k,a) in enumerate(((.46,.44,0,20),(3.82,.44,1,100),(3.80,4.06,2,200),(.46,4.06,0,250))):
        R.put(pile[k],u,v,0,a,q=.42); c=(u-.05 if u<2 else u+.05,v-.05 if v<2 else v+.05); z.cyls.append(dict(c=np.array([R.x0+u,.13,R.z0+v]),r=.36,hh=.13,q=[0,0,0,1],surface='bone')); y=.225 if k!=1 else .19
        cands(R,c[0],c[1],y,5,31+i,'wax_red',p=2.3,live=2,sc=.95,col=RED,reach=4.5,halo=.20); q=(u+(.46 if u<2 else -.46),v+(.12 if v<2 else -.12)); cands(R,q[0],q[1],.0,2,41+i,'wax_red',sc=.7,live=0)
        for j in range(2): R.prop(('bone_long','skull_human','bone_rib','bone_vertebra','skull_gnome','bone_jaw')[(i*3+j)%6],u+(.55 if u<2 else -.55)*g.uniform(.6,1.2),v+(.30 if v<2 else -.30)*g.uniform(.2,1.6),0,sc=.85)
    # one more, under a sheet. somebody has put flowers on it
    hu,hv=2.35,4.02; R.put(G.shroud(1.30,.50,2).scale(.94),hu,hv,0,2,q=.7); R.solid(hu,hv,1.25,.2,.42,0,2,'cloth'); R.put(BB.herb_bundle(3,.30,2).rot(0,0,84).move(-.10,.02,0),hu+.06,hv-.02,.235,25); R.prop('jar_hair',1.42,4.18,0,sc=.9); R.put(lump_('hair_ginger',.10,.045,.08),1.30,3.88); R.prop('dagger_serrated',1.52,3.66,0,60,sc=.5); R.prop('gn_paint_white',3.12,3.70,0) 
    for u,v,a in((1.55,2.38,88),(.75,2.36,92)): R.fd('decal_blood_drag',u,v,.55,1.5,a)
    for u,v,s,a in((1.72,2.25,1.1,20),(2.35,3.05,1.2,140),(3.2,2.5,.9,250),(2.1,1.35,.9,60),(.55,2.7,.6,10)): R.fd('decal_blood_old',u,v,s,s,a)
    R.wd('decal_blood_old','N',2.3,.9,.8,.8,40); R.wd('decal_scratches','S',2.4,1.1,1.1,.8); R.wd('decal_scratches','W',3.6,1.0,.9,.8,20); R.put(RT.root_drape(1.2,1.6,3,'bark_black'),R.W/2,0,.35,0) if False else None
    for i,(t,mt) in enumerate(((1.2,'gn_idol'),(1.75,'gn_idol_pale'),(2.95,'gn_idol_black'),(3.4,'gn_idol'))): R.prop(mt,t,.22,0,math.degrees(math.atan2(su-t,sv-.22)),sc=1.3)
    R.prop('gn_crown',su+.03,sv-.02,1.45,sc=1.7); R.prop('hammer_gnome',3.35,3.2,0,sc=.9); R.prop('bowl',1.28,3.05,0,sc=.9); R.put(lathe('wax_red',[(.066,.050),(0,.050)],12),1.28,3.05)
    cands(R,su-1.20,sv-.44,0,3,61,'wax_red',p=5.5,sc=.8,col=(1,.40,.18),reach=3.5,halo=.12); cands(R,su-1.18,sv+.50,0,4,62,'wax_red',p=5.5,sc=.8,col=(1,.40,.18),reach=3.5,halo=.12); R.light(su-1.30,sv+.02,.62,(1,.42,.16),5.5,'F',0,4,'face light',False); R.light(su+1.15,sv-.75,.45,MOSS,3.2,'A',0,4,'sap glow',False); R.light(su+1.05,sv+.8,.9,(.35,.95,.40),2.4,'A',0,4,'sap glow',False); MP(z,'a60',9,6,True,(.08,.24),'wall|floor|ceil',lump=.03)
    R.fx('mist',su,sv,.12,(3.8,.35,3.8),(.55,.9,.45),.7); R.fx('embers',su,sv,.8,(.5,1.2,.5),(.5,1,.4),.8); R.fx('motes',su,sv,1.2,(3.4,1.6,3.4),(1,.4,.3),.8); R.fx('drip',su+.5,sv+.8,R.H,(.4,0,.4),rate=.4); webs(R,'NW NE SE SW',.5)
    R.snd('stone_murmur',su,sv,.6,.8,1.6); R.snd('stump_laugh_far',su,sv,.6,.9,1.8); R.snd('root_creak',3.4,1.0,1.4,.7,1.6)
def lite(m,q=.5,floor=60):
    """fewer triangles, same look: quadric simplification, then uvs fetched back from the original by short rays. Skips pictures and cards"""
    import fast_simplification as fs
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    from holelib.mesh import _matcache
    o=Mesh()
    for k,(V,F,U) in m.parts.items():
        V=np.asarray(V,float); F=np.asarray(F,int); U=np.asarray(U,float)
        if len(F)<floor or 'aspect' in _matcache().get(k,{}) or _matcache().get(k,{}).get('mode','opaque')!='opaque': o.add(k,V,F,U); continue
        T=V[F]; sc=1/float((V.max(0)-V.min(0)).max()); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ok=np.linalg.norm(fn,axis=1)>1e-12; T,F,fn=T[ok],F[ok],fn[ok]; fn/=np.linalg.norm(fn,axis=1)[:,None]
        _,i,inv=np.unique(np.round(V*4000).astype(np.int64),axis=0,return_index=True,return_inverse=True); W=V[i]; f=inv.ravel()[F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
        P,Q=fs.simplify((W*sc).astype(np.float32),f.astype(np.int32),target_count=max(12,int(len(F)*q)),agg=4); P=P.astype(float)/sc; Q=Q.astype(int); t=P[Q]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); l=np.linalg.norm(n,axis=1); g=l>1e-11; t,n=t[g],n[g]/l[g][:,None]
        if len(t)==0: o.add(k,V,F,U); continue
        c=t.mean(1,keepdims=True); pts=(t*.72+c*.28).reshape(-1,3); N=np.repeat(n,3,0); S=rtcs.EmbreeScene(); TriangleMesh(S,T.astype(np.float32)); best=np.full(len(pts),-1); bd=np.full(len(pts),1e9); e=.4/sc*.12+.004
        for sg in(1,-1):
            for off in(.0004,.004,.02):
                O=pts+N*sg*off; h=S.run(O.astype(np.float32),(-N*sg).astype(np.float32),query='INTERSECT',output=1); j=np.asarray(h['primID']).astype(int); d=np.abs(np.asarray(h['tfar'])-off)+.02*(np.einsum('ij,ij->i',fn[np.clip(j,0,None)],N)<.3); g=(j>=0)&(d<bd)&(d<e+.02); best[g]=j[g]; bd[g]=d[g]
        bad=best<0
        if bad.any(): from scipy.spatial import cKDTree; best[bad]=cKDTree(T.mean(1)).query(pts[bad])[1]
        A=T[best]; ua=U[F[best]]; e1,e2=A[:,1]-A[:,0],A[:,2]-A[:,0]; r=t.reshape(-1,3)-A[:,0]; a11,a12,a22=(e1*e1).sum(1),(e1*e2).sum(1),(e2*e2).sum(1); b1,b2=(r*e1).sum(1),(r*e2).sum(1); D=a11*a22-a12*a12+1e-18; x,y=(a22*b1-a12*b2)/D,(a11*b2-a12*b1)/D; x,y=np.clip(x,-3,4),np.clip(y,-3,4)
        uv=ua[:,0]+x[:,None]*(ua[:,1]-ua[:,0])+y[:,None]*(ua[:,2]-ua[:,0]); id_=Q[np.linalg.norm(np.cross(P[Q][:,1]-P[Q][:,0],P[Q][:,2]-P[Q][:,0]),axis=1)>1e-11].ravel(); left=np.ones(len(uv),bool)
        for _ in range(5):                                       # corners that nearly agree share one uv, so the exporter can weld them
            j=np.where(left)[0]
            if len(j)==0: break
            first=np.full(len(P),-1); first[id_[j[::-1]]]=j[::-1]; f0=first[id_[j]]; near=np.abs(uv[j]-uv[f0]).max(1)<.05; uv[j[near]]=uv[f0[near]]; left[j[near]]=False
        o.add(k,t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3),uv)
    return o
def stump_face(m):
    """the bark has come off around the face: pale bare wood, so that one can read it by candle light"""
    v,f,u=m.parts['bark_black']; c=v[f].mean(1); n=noise3(c*9); k=(c[:,2]>.22)&(((c[:,0])/.175)**2+((c[:,1]-.420)/.215)**2<1+.25*n)&(np.hypot(c[:,0],c[:,2])<.56); o=Mesh()
    for a,b in m.parts.items():
        if a!='bark_black': o.add(a,*b)
    o.add('bark_black',v,f[~k],u); w=Mesh().add('wood_grey',v[f[k]].reshape(-1,3),np.arange(k.sum()*3).reshape(-1,3),np.zeros((k.sum()*3,2))).boxuv(); a,b,c=w.parts['wood_grey']; o.add('wood_grey',a,b,c[:,::-1]*.55)
    sz=lambda x,y,r=.022:float(v[(np.abs(v[:,0]-x)<r)&(np.abs(v[:,1]-y)<r)&(v[:,2]>.2)][:,2].max(initial=.40))
    for sd in(-1,1): o+=sphere('ember',1,10,8).move(0,-1,0).scale(.040,.021,.016).rot(0,sd*16,-sd*20).move(sd*.074,.446,sz(sd*.074,.446)-.006)      # eyes: two wet black slants
    return o+sphere('coal',1,12,8).move(0,-1,0).scale(.036,.046,.014).rot(14,0,0).move(0,.318,sz(0,.318)-.006)                                       # and a mouth that never closes
def lump_(mat,x,y,q,seed=1):
    from props._home import lump
    return lump(mat,x,y,q,10,6,seed,.18)
def coins(n,sp=.018):
    r=np.random.default_rng(n); m=Mesh(); y=0
    for i in range(n): a=i*2.4; m+=lathe('copper',[(0,.0),(.0135,0),(.0135,.0024),(.0118,.0024),(.0112,.0018),(0,.0018)],8).rot(0,i*40,0).move(sp*cos_(a)*r.uniform(.3,1),y,sp*math.sin(a)*r.uniform(.3,1)); y+=.0024 if sp<.03 and i%2 else 0
    return m
cos_=math.cos
def chain_(mat,y0,y1):
    from props import _kit as KT
    return KT.chain(mat,[(0,y0,0),(0,y1,0)],.07,.042,.0065,1)
def cut_plate():
    """listening hole: iron plate with a sliding cover and a worn ear-high funnel"""
    from props import _kit as KT
    m=KT.block('iron_cast',.26,.22,.014,.004,1).move(0,0,.007)+lathe('brass',[(.034,0),(.040,.01),(.060,.055),(.064,.058),(.058,.058),(.036,.012)],14).rot(90,0,0).move(-.02,.11,.012)+lathe('coal',[(.035,0),(0,.0)],12).rot(90,0,0).move(-.02,.11,.0155)
    for y in(.025,.185): m+=box('iron_rust',.24,.012,.016,.003).move(0,y,.018)
    m+=box('iron_rust',.075,.145,.006,.002).move(.085,.037,.018)+sphere('brass',.010,7,5).move(.095,.11,.026)
    for x in(-.115,.115):
        for y in(.015,.205): m+=KT.studz('iron_rust',x,y,.014,.007,.006)
    return m
