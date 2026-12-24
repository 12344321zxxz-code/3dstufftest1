"""paints assets/creatures/gore.webp : one row per wound kind (see kit.GORE), 4 tiles per row: cut face (round), broken bone, hanging strand, flesh inside"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from creatures.kit import *
S=256; y,x=np.mgrid[0:S,0:S]; u=(x.ravel()+.5)/S; v=(y.ravel()+.5)/S; r=np.hypot(u-.5,v-.5)*2; th=np.arctan2(v-.5,u-.5)
K=dict( # rim skin, fat, muscle light, muscle dark, wet black, bone, marrow
 flesh=('#a8785c','#d8b56a','#a01c12','#4c0605','#1c0202','#dccaa0','#8c2418'), ghoul=('#6d7560','#8f8c58','#5c2a26','#251013','#0a0608','#b9ad86','#3c2320'), bone=('#cbbd96','#a8946a','#6e5638','#3a2a1a','#120c08','#d8caa0','#4c3824'),
 root=('#4a3524','#7a5a34','#c08a48','#7a4a20','#3a200c','#d8a860','#f0a030'), stuffing=('#6a2424','#8a7850','#c8b078','#8a6c3c','#30200e','#8a5a30','#5a3818'), ichor=('#3a3420','#b8b040','#9aa82c','#4c5c14','#141c06','#4a3c20','#c8d048'),
 ecto=('#a8d8e8','#d8f8ff','#58b8e0','#1c5880','#0a2038','#e0ffff','#80f0ff'), shadow=('#181420','#2c2440','#120c1c','#08060e','#000000','#3a2c58','#6a40a8'), slime=('#6a7a50','#a8a858','#a83828','#50100c','#180404','#d0c498','#702018'), stone=('#8a8a84','#74746c','#9a9a90','#5c5c56','#2a2a28','#a8a8a0','#6a6a64'))
rows=[]
for i,k in enumerate(GORE):
    sk,fat,m1,m2,bl,bo,ma=[col(c) for c in K[k]]; p=np.stack([u*6,v*6,np.full(len(u),i*9.)],1); w=.035*nz(p,1.,i); R=r+w*1.6
    grain=np.sin(th*46+9*noise3(p*.8)+R*6)*.5+.5; f1,f2,_=worley(np.stack([u*13,v*13,np.full(len(u),i*3.)],1)); mus=mix(m2,m1,np.clip(.15+.55*grain*step(.15,.6,R)+.5*np.clip((f2-f1)*2,0,1)*step(.9,.2,R)+.3*nz(p,2.2,i),0,1))
    for a,q,s in ((.8,.52,.17),(2.7,.50,.16),(4.4,.46,.19),(5.6,.58,.12)): d=np.hypot((u-.5)*2-q*math.cos(a),(v-.5)*2-q*math.sin(a))+w; mus=mix(mus,mix(m2,bl,.4),step(.03,0,np.abs(d-s))*.8)       # muscle bundles
    c=mix(mus,fat,step(.80,.85,R)*(.75+.5*nz(p,5,i))); c=mix(c,sk,step(.93,.965,R)); c=mix(c,bl,step(.035,.0,np.abs(R-.80))*.55)
    for a,q,s in ((1.7,.33,.045),(3.6,.36,.055),(5.0,.31,.035)): d=np.hypot((u-.5)*2-q*math.cos(a),(v-.5)*2-q*math.sin(a)); c=mix(c,mix('#d86050' if k=='flesh' else m1,bl,step(s*.6,s*.4,d)),step(s,s*.8,d))    # vessels
    c=mix(c,bl,step(.1,.6,nz(p,3.1,i+20))*.45); c=mix(c,mix(bl,m2,.3),step(.27,.22,R)*.8); c=c*(1+.25*nz(p,14,i))[:,None]
    if k=='root': c=mix(c,mix(m2,m1,.5+.5*np.sin(R*60+3*noise3(p))),.75*step(.95,.9,R)); c=mix(c,ma,step(.25,.55,nz(p,4,3))*.6)
    if k=='stuffing': h=noise3(np.stack([u*70+8*noise3(p*2),v*9,p[:,2]],1)); h2=noise3(np.stack([u*9,v*70+8*noise3(p*2+5),p[:,2]],1)); c=mix(m2,m1,.5+.6*np.maximum(h,h2)); c=mix(c,sk,step(.9,.94,R))
    if k=='stone': c=mix(m2,m1,.5+.6*nz(p,5,i)+.4*nz(p,20,i))
    if k=='bone': f1,f2,_=worley(np.stack([u*26,v*26,p[:,2]],1)); c=mix(mix(bl,m2,.6),bo,step(.05,.35,f2-f1)); c=mix(c,sk,step(.72,.8,R))
    b=mix(bo,mix(bo,m2,.6),step(.1,.6,nz(np.stack([u*3,v*8,p[:,2]],1),2.,i))*.8); b=mix(b,mix(ma,bl,step(.93,.99,v)*.6),step(.88,.93,v)); b=mix(b,m1 if k not in('stone','bone') else m2,step(.45,.05,v)*.85); b=b*(1+.15*nz(np.stack([u*40,v*3,p[:,2]],1),1.,i))[:,None]
    s=mix(m2,m1,.5+.7*noise3(np.stack([u*16,v*2.5,p[:,2]],1))); s=mix(s,fat,step(.2,.6,nz(p,2.4,i+7))*.6)
    n=mix(mix(m2,m1,.45+.7*nz(p,1.8,i+4)),bl,step(.1,.55,nz(p,3.3,i+5))*.8); f1,f2,_=worley(np.stack([u*9,v*9,p[:,2]+4],1)); n=mix(n,fat,step(.12,.02,f2-f1)*.35)
    rows.append(np.hstack([np.clip(q,0,1).reshape(S,S,3) for q in (c,b,s,n)]))
im=(np.vstack(rows)*255).astype(np.uint8)[...,::-1]; d=os.path.join(ROOT,'assets/creatures'); os.makedirs(d,exist_ok=True); cv2.imwrite(d+'/gore.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/gore.jpg',cv2.resize(im,(512,1280),interpolation=cv2.INTER_AREA)); print(im.shape)
