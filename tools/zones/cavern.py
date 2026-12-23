"""cavern: test lights"""
from holelib import *
from holelib.world import *
def build(z):
    for i,px in enumerate((620,700,800,900,1000,1130,1300,1480,1600,1700)):
        x,w=P(px,1290 if px>800 else 1270); z.light(x,1.7 if px<720 else 3,w,(1,.75,.5) if i%2 else (.6,.8,1),60 if px>720 else 15,name='t')
    for a in ('a34','c36','a36','a37','a38','a40'): x,w=z.c(a); z.light(x,1.7 if a!='a37' else .6,w,(1,.8,.6),16 if a!='a37' else 1,name='t')
