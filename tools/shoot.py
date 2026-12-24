"""Real game screenshots: python3 tools/shoot.py out.jpg [-l] [-q 480|720] [-c cols] area:yaw:pitch[:x,y,z] ...
yaw is a compass (0 north, 90 east). x,y,z = feet position in world metres (without it: middle of the area). -l lantern on. ~3 s per shot + 25 s start. Uses assets/ as baked."""
import sys,os,subprocess,tempfile,cv2,numpy as np
a=sys.argv[1:]; out=a.pop(0); lan='0'; q='480'; c=3; s=[]
while a:
    x=a.pop(0)
    if x=='-l': lan='1'
    elif x=='-q': q=a.pop(0)
    elif x=='-c': c=int(a.pop(0))
    else: s.append(x)
d=tempfile.mkdtemp(); H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'shoot'); sh=' '.join(f'{i+1}:{x}' for i,x in enumerate(s))
r=subprocess.run(['node','shot.mjs','shots.mjs'],cwd=H,env=dict(os.environ,REAL='1',OUTDIR=d,SHOTS=sh,LAN=lan,Q=q),capture_output=True,text=True)
print('\n'.join(l[:150] for l in r.stdout.splitlines() if 'not available' not in l and 'GPU stall' not in l and '404' not in l)); ims=[]
for i,x in enumerate(s):
    m=cv2.imread(f'{d}/L_{i+1}.png')
    if m is None: m=np.zeros((480,854,3),np.uint8)
    m=cv2.resize(m,(640,360),interpolation=cv2.INTER_AREA) if len(s)>1 else m; cv2.putText(m,x[:60],(5,14),0,.42,(0,0,0),3); cv2.putText(m,x[:60],(5,14),0,.42,(255,255,255),1); ims.append(m)
c=min(c,len(ims))
while len(ims)%c: ims.append(ims[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)]),[cv2.IMWRITE_JPEG_QUALITY,88]); print('ok',out)
