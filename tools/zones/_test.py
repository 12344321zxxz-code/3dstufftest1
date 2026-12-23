from holelib import *; from holelib.world import *
def build(z):
    x,q=z.c('a8'); z.light(x,1.7,q,power=14); x,q=z.c('a9'); z.light(x,1.6,q,power=8); x,q=z.c('a6'); z.light(x,1.6,q,power=8,color=(.5,1,.4),group='A'); x,q=z.c('a7'); z.light(x,1.6,q,power=10)
    x,q=z.c('a8'); z.put(box('wood_plank',1,.7,.6,.02),x,None,q,30,col='box')
