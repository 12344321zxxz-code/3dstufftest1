"""luminous moss that reads as a plant: dull leafy cushion, a few small glowing tufts and hanging strands instead of one big neon polygon"""
from holelib import *; from holelib.world import *
from props import roots as RT
def soft_moss(p,n,s,seed=0,hang=True):
    g=np.random.default_rng(seed*7+3); p=np.asarray(p,float); n=np.asarray(n,float); m=RT.patch_on_surface('moss',p,n,s,seed*9,.05,4,12)
    def off(k): a=g.uniform(0,6.283); t=RT._tang(n[None],np.array([math.cos(a),math.sin(a),math.sin(a)*.5]))[0]; return p+t*s*k
    for i in range(3): m+=RT.patch_on_surface('moss',off(g.uniform(.9,1.3)),n,s*g.uniform(.28,.45),seed*9+i+1,.035,3,9)
    for i in range(5): m+=RT.patch_on_surface('moss_glow',off(g.uniform(.05,.95))+n*.012,n,s*g.uniform(.09,.17),seed*9+i+20,.035,2,7)
    if hang and abs(n[1])<.6:
        for i in range(3): q=off(g.uniform(.1,.8)); h=s*g.uniform(.45,.85); m+=RT.hang_card('moss_hang_glow',q+n*.05,h*.75,h,yaw_to(n[0],n[2])+g.uniform(-18,18),.10,seed+i)
    return m
def MP(z,area,n,seed=0,glow=False,size=(.18,.6),where='wall|ceil|floor',mat=None,hang=True,away=(),box=None,lump=.045,ymax=None):
    if not glow: return RT.moss_patches(z,area,n,seed,False,size,where,mat,hang,away,box,lump,ymax)
    g=np.random.default_rng(seed*13+hash_(area)); P,N=RT.sample_surface(area,n,where,seed+11,.3,away=away,box=box,ymax=ymax); m=Mesh()
    for i,(p,nn) in enumerate(zip(P,N)): m+=soft_moss(p,nn,g.uniform(*size)*.85,seed*50+i,hang)
    if m.parts: z.put(m,0,0,0,area=area)
    return m
