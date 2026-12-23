from holelib import *; from holelib.world import *
def build(z):
    from zones._rw import K,model,helper,heap,wallcard
    k=K(z); COOL=(.42,.60,1.0); GREEN=(.38,1.0,.28); WARM=(1,.58,.26)
    sx,sz=P(*WD.SHAFT['px'])
    z.light(sx,5.9,sz,COOL,55,r=.25,group='A',halo=0,reach=9,name='dusk')
    z.light(sx,3.2,sz,COOL,5,r=.2,group='A',halo=0,reach=6,name='dusk2')
    k.light(552,1275,1.6,GREEN,8,group='A')
    k.light(290,1205,1.5,GREEN,2,group='A')
    k.light(245,900,1.5,(.6,.4,1),4,group='A')
    k.put(model('root_ladder',6.2,3,.62,'root_bark',270),*WD.SHAFT['px'],y=0)
