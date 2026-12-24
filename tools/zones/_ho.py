"""small helpers shared by the zones halls and ogre"""
from holelib import *
from holelib.world import *
FIRE=(1,.55,.22); HOT=(1,.44,.14); ICE=(.45,.70,1); MOON=(.62,.78,1); MILK=(.80,.93,1); VIO=(.62,.32,1); GREEN=(.45,1,.32); TEAL=(.28,.85,.80)
def rad(a): return math.radians(a)
class H:
    def __init__(s,z,seed=1): s.z=z; s.r=np.random.default_rng(seed); s.paths=[]; s.placed=[]; s.k=0
    def opt(s,fn,*a,**k):
        try: return fn(*a,**k)
        except Exception as e: print('  (skipped',getattr(fn,'__name__',fn),e,')'); return Mesh()
    def lift(s): s.k+=1; return .007+.0011*(s.k%7)
    def fd(s,mat,x,q,w,d=None,yaw=0,y=0,a=None,n=2):
        """floor decal, w along x, d along z"""
        d=d or w; s.z.put(quad(mat,(-w/2,s.lift(),d/2),(w/2,s.lift(),d/2),(w/2,s.lift(),-d/2),(-w/2,s.lift(),-d/2),n,n,uv='fit'),x,y,q,yaw,area=a)
    def wall(s,x,q,yf,h): return s.z.on_wall(x,q,yf,h,0)
    def wd(s,mat,x,q,yf,h,w,ht,rz=0,a=None,off=0):
        """wall decal: from a point in the room look towards yf (0 south, 90 east, 180 north, -90 west)"""
        X,Y,Z,yw=s.wall(x,q,yf,h); s.z.put(quad(mat,(-w/2,-ht/2,0),(w/2,-ht/2,0),(w/2,ht/2,0),(-w/2,ht/2,0),2,2,uv='fit').rot(0,0,rz).move(0,0,.006+off+s.lift()),X,Y,Z,yw,area=a or area_at(x,q))
    def onwall(s,mesh,x,q,yf,h,off=0,**k): X,Y,Z,yw=s.wall(x,q,yf,h); return s.z.put(mesh.move(0,0,off),X,Y,Z,yw,area=k.pop('area',area_at(x,q)),**k)
    def solid(s,x,q,rr,h,y=0,surf='stone'): s.z.cyls.append(dict(c=np.array([x,y+h/2,q]),r=float(rr),hh=h/2,q=[0,0,0,1],surface=surf))
    def candles(s,x,y,q,n=5,seed=0,sc=1.,color='wax_white',power=3.,a=None,reach=4.5,wax=True,name='candle',lit=1.):
        import props.dungeon as D
        s.z.put(D.candle_cluster(n,seed,color,sc),x,y,q,0,area=a); T=D.candle_tops(n,seed,sc); T=[np.asarray(t) for t in T]; k=max(1,int(round(len(T)*lit)))
        for t in T[:k]: s.z.fx('flame',x+t[0],y+t[1],q+t[2],(.028,.06,.028))
        c=np.mean(T[:k],0); s.z.light(x+c[0],y+max(t[1] for t in T[:k])+.10,q+c[2],FIRE,power,.035,'F',.30,reach,name)
        if wax: s.fd('decal_wax',x,q,.42*sc,.42*sc,seed*50,y,a)
    def stub(s,n,x,y,q,h,power,a=None,color=FIRE,reach=4,fixed=True):
        """one lit candle prop"""
        s.z.prop(n,x,y,q,s.r.uniform(0,360),area=a); s.z.light(x,y+h+.06,q,color,power,.03,'F',.24,reach,'candle')
    def cob(s,x,q,yf,H_,sz=1.,a=None,back=.2,mat='cobweb_corner'): s.z.put(card(mat,sz,sz),x+math.sin(rad(yf))*back,H_-sz,q+math.cos(rad(yf))*back,yf,area=a)
    def skirt(s,area,h=.2,d=.07,mat=None,seed=0,skip=.0,minlen=.35,y=0):
        import props.arch as A
        for i,w in enumerate(s.z.walls(area,minlen)):
            L=w['len']; k=max(1,int(round(L/2.2))); t=(w['p1']-w['p0'])/L
            for j in range(k):
                if s.r.random()<skip: continue
                c=w['p0']+t*L*(j+.5)/k; s.z.put(A.plinth_course(L/k-.01,h*(1+.12*((i+j)%2)),d,mat or A.TRIM,seed+i*7+j),c[0],y,c[1],w['yaw'],area=area)
    def clear(s,x,q,m=.42): return all(LineString(p).distance(Point(x,q))>m for p in s.paths)
    def heap(s,names,cx,cq,rr,n,seed=0,a=None,y=None,mind=.13,free=False,tilt=5,m=.40):
        R=np.random.default_rng(seed+77); a=a or area_at(cx,cq); W=AREAS[a]['W'].buffer(-.12)
        for i in range(n):
            for _ in range(24):
                an=R.uniform(0,6.283); d=rr*R.random()**.7; x,q=cx+d*math.cos(an),cq+d*math.sin(an)
                if W.contains(Point(x,q)) and (free or s.clear(x,q,m)) and all((x-u)**2+(q-v)**2>mind**2 for u,v in s.placed): break
            else: continue
            nm=names[i%len(names)]
            if nm not in PROPS: continue
            s.placed.append((x,q)); s.z.prop(nm,x,y,q,R.uniform(0,360),R.uniform(-tilt,tilt)*.4,R.uniform(-tilt,tilt)*.4,area=a)
    def p(s,n,x,q,yaw=None,y=None,a=None,**k): s.placed.append((x,q)); s.z.prop(n,x,y,q,s.r.uniform(0,360) if yaw is None else yaw,area=a,**k)
    def stains(s,area,n,H_,seed=0,kinds=('decal_water_stain','decal_crack_1','decal_moss','decal_water_stain','decal_scratches','decal_crack_2','decal_dust'),size=(.8,1.5),away=()):
        R=np.random.default_rng(seed); W=[w for w in s.z.walls(area,.8)]; L=np.array([w['len'] for w in W]); L=L/L.sum()
        for i in range(n):
            w=W[int(R.choice(len(W),p=L))]; p=w['p0']+(w['p1']-w['p0'])*R.uniform(.12,.88)+w['n']*.35
            if any((p[0]-u)**2+(p[1]-v)**2<c*c for u,v,c in away): continue
            k=kinds[i%len(kinds)]; z_=R.uniform(*size); st='stain' in k or 'streak' in k
            try: s.wd(k,p[0],p[1],w['yaw']+180,R.uniform(.7,H_-.5),z_*(.75 if st else 1),z_*(1.2 if st else 1),0 if st else R.uniform(-30,30),area)
            except Exception: pass
    def frame(s,did,style='stone',seed=0,d=None,mat=None):
        import props.arch as A
        D=DOORS[did]; x0,q0,x1,q1=D['W'].bounds; ax=D['axis']=='x'; w=(q1-q0) if ax else (x1-x0); t=(x1-x0) if ax else (q1-q0); s.z.put(A.door_frame(w,D['h'],d or t,style,seed,mat),(x0+x1)/2,0,(q0+q1)/2,90 if ax else 0,area=next(a for a in s.z.ids if AREAS[a]['W'].distance(D['W'])<.05))
