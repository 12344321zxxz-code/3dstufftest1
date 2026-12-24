"""The Mutagenic Ogre of area 25 and the four captives he breathes on. Everything grown on them came out of his own chest."""
from creatures.anim import *
OGF={'forehead/forehead-nubian-incr':2.2,'forehead/forehead-trans-backward':1.6,'forehead/forehead-scale-vert-decr':1.,'forehead/forehead-temple-decr':1.,'eyebrows/eyebrows-trans-forward':1.6,'eyebrows/eyebrows-trans-down':1.,'nose/nose-scale-horiz-incr':1.6,'nose/nose-flaring-incr':2.2,'nose/nose-width2-incr':2.,'nose/nose-width3-incr':1.5,'nose/nose-hump-incr':1.6,'nose/nose-base-up':1.,'nose/nose-nostrils-width-incr':1.5,'asym/asym-nose-3-l':1.5,
 'mouth/mouth-scale-horiz-incr':2.,'mouth/mouth-lowerlip-volume-incr':1.6,'mouth/mouth-lowerlip-height-incr':1.2,'mouth/mouth-angles-down':1.2,'asym/asym-mouth-1-l':1.5,'chin/chin-prognathism-incr':1.8,'chin/chin-width-incr':2.,'chin/chin-bones-incr':1.6,'chin/chin-height-decr':.4,'cheek/l-cheek-volume-incr':1.6,'cheek/r-cheek-volume-decr':1.2,'cheek/*-cheek-bones-incr':1.5,
 'eyes/l-eye-scale-incr':3.,'eyes/r-eye-scale-decr':.6,'eyes/l-eye-push1-out':1.5,'eyes/l-eye-trans-down':.6,'eyes/r-eye-bag-incr':1.5,'eyes/l-eye-bag-incr':1.5,'ears/l-ear-scale-incr':1.5,'ears/l-ear-wing-incr':2.,'ears/r-ear-flap-incr':1.5,'ears/*-ear-shape-pointed':.8,'neck/neck-double-incr':1.5,'neck/neck-scale-horiz-incr':1.5,'head/head-fat-incr':.5,'head/head-scale-vert-decr':.6,
 'stomach/stomach-pregnant-incr':1.2,'torso/torso-scale-horiz-incr':1.6,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':.8,'armslegs/*-upperarm-shoulder-muscle-incr':1.5,'armslegs/*-upperarm-muscle-incr':1.,'expression/units/caucasian/nose-left-elevation':1.,'expression/units/caucasian/nose-right-elevation':.7,'expression/units/caucasian/mouth-upward-retraction':.6}
def ogre():
    c=Creature('ogre','The Mutagenic Ogre','trogs','a25',32,note='',weapon='tree trunk',mass=520,tex=2048)
    pt=human(c,H=2.75,age=.72,muscle=.85,weight=1.12,hunch=26,neckf=20,armdown=54,elbow=20,stance=8,toeout=20,curl_l=.32,curl_r=1.,skin='middleage_lightskinned_male_diffuse',prop={'head':1.32,'hand':1.30,'finger':(.95,1.25),'forearm':(1.05,1.28),'uparm':(1.12,1.15),'thigh':(.78,1.22),'shin':(.78,1.25),'foot':1.25,'torso':(1.06,1.18),'neck':(.7,1.35)},face=OGF)
    h=c._hum; 
    for s in 'lr': E=h['X'][np.unique(h['b'][f'f_helper-{s}-eye'])]; print(s,pt['eye_'+s].round(3),np.ptp(E,axis=0)/2)
    for n in ('nose','chin','mouth','crown','ear_l','ear_r'): print(n,A(pt[n]).round(3))
    for b in ('hips','spine','chest','neck','head','uparm_l','forearm_l','hand_l','thigh_l','shin_l','foot_l'): print(b,c.h(b).round(3),c.t(b).round(3))
    c.eye('l',.05,pos=pt['eye_l']); c.eye('r',pt['eye_r_'],pos=pt['eye_r']); return c
ALL=[ogre]
