"""python3 tools/preview.py <zone> out.png --area a8 [--at x,z] [--eye 1.6] [--yaw 0] [--pitch 0] [--size 480x300] [--spp 20] [--lantern] [--fov 75] [--build]
   several shots: --shot "a8:45:-10" --shot "a9:180:0:x,z" (area:yaw:pitch[:x,z[:eye]]).  yaw 0=north(up on the map) 90=east 180=south 270=west.   --plan = top view with ceiling removed"""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pipeline as PL; from pipeline import *; import holelib.render as R, cv2
ap=argparse.ArgumentParser(); ap.add_argument('zone');ap.add_argument('out');ap.add_argument('--area');ap.add_argument('--at');ap.add_argument('--eye',type=float,default=1.6);ap.add_argument('--yaw',type=float,default=0);ap.add_argument('--pitch',type=float,default=0);ap.add_argument('--size',default='480x300');ap.add_argument('--spp',type=int,default=20);ap.add_argument('--lantern',action='store_true');ap.add_argument('--fov',type=float,default=75);ap.add_argument('--build',action='store_true');ap.add_argument('--shot',action='append');ap.add_argument('--plan',action='store_true'); o=ap.parse_args()
if o.build: PL.build(o.zone)
z=PL.load(o.zone); w,h=map(int,o.size.split('x')); s=R.reset(o.spp,1,w,h); R.ambient(*( ((.30,.42,.62),.16) if o.zone=='forest' else ((.25,.38,.5),.004)))
if o.plan: s.cycles.max_bounces=1
sh,st=PL.mesh_groups(z)
if o.plan: sh={k:v for k,v in sh.items() if k[1]!=AREAS.get(k[0],{}).get('ceil') or AREAS[k[0]]['ceil']==AREAS[k[0]]['walls']}
for nm,g in (('sh',sh),('st',st)):
    c=PL.cat(g)
    if c: R.raw_object(nm,c[0],c[3],c[1],c[2],c[4],c[5])
if not o.plan: PL.scene(z,R)
pm=Mesh(); load_props()
for p in z['props']:
    if p['n'] in PROPS: pm+=PL.xform(prop_mesh(p['n']),p['p'],p['q'],p['s'])
if pm.parts: R.make_object('pr',pm)
for l in PL.lights_of(z): R.add_light(l,LS)
shots=[(o.area,o.yaw,o.pitch,o.at,o.eye)] if not o.shot else []
for q in o.shot or []: b=q.split(':')+['']*5; shots.append((b[0],float(b[1] or 0),float(b[2] or 0),b[3] or None,float(b[4] or o.eye)))
ims=[]; s.view_settings.exposure=.2
for a,y,p,at,eye in shots:
    if o.plan:
        W=AREAS[a]['W'].bounds; cx,cz=(W[0]+W[2])/2,(W[1]+W[3])/2; d=max(W[2]-W[0],(W[3]-W[1])*w/h)*.62; c=R.camera([cx,AREAS[a]['y']+30,cz],0,-90,2*math.degrees(math.atan(d/30))); c.data.clip_start=30-AREAS[a]['h']+.35; li=dict(p=[cx,AREAS[a]['y']+AREAS[a]['h']+3,cz],i=90,c=(1,1,1),rad=1); L=R.add_light(li,LS)
    else:
        if at: x,zz=map(float,at.split(','))
        else: q=AREAS[a]['W'].centroid if a!='forest' else Point(P(*WD.SHAFT['px'])); q=q if a=='forest' or AREAS[a]['W'].contains(q) else AREAS[a]['W'].representative_point(); x,zz=q.x,q.y
        fy=floor_y(x,zz,area=a) if a!='forest' else WD.SHAFT['top']; R.camera([x,fy+eye,zz],y,p,o.fov); L=R.add_light(dict(p=[x+.2,fy+eye-.4,zz],i=9,c=(1,.7,.42),rad=.04),LS) if o.lantern else None
    im=R.render('/tmp/_pv%d.png'%os.getpid()); cv2.putText(im,f'{a} yaw{y:.0f}',(5,h-6),0,.4,(255,255,255),1,cv2.LINE_AA); ims.append(im)
    if L: L.hide_render=True
c=2 if len(ims)>1 else 1
while len(ims)%c: ims.append(ims[0]*0)
cv2.imwrite(o.out,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])); print('ok',o.out)
