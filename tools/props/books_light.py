"""Books, lights, toys, small curios. Mostly @prop (movable). FLAME[name] = list of flame points (prop space) for candles/lamps"""
from functools import lru_cache
from holelib import *
from props._home import *
from holelib.mesh import _matcache
FLAME={'candle_stub':[(0,.052,0)],'candle_tall':[(0,.218,0)],'candle_red':[(.001,.142,0)],'candlestick_brass':[(0,.305,0)],'candelabra':[(0,.468,0),(-.135,.420,0),(.135,.420,0)],'lantern_iron':[(0,.135,0)],'lantern_brass':[(0,.120,0)],'oil_lamp':[(0,.190,0)]}
def flame(x,y,z,h=.05): return join([card('flame_%d'%(i+1),h*.5,h).rot(0,90*i+20,0).move(x,y-h*.12,z) for i in range(2)])

# ------------------------------------------------------------------ books
def _crop(m,a=.12,b=.88): o=m.copy(); o.parts={k:(v,f,a+(b-a)*np.clip(u,0,1)) for k,(v,f,u) in o.parts.items()}; return o
def book(t=.05,h=.24,d=.17,cover=0,spine=0,edge='leather',clasp=False,seed=0,ribbon=None,lite=False):
    """book lying flat: spine at -x, thickness t up, height h along z (top edge at -z). cover = cell of book_covers, spine = slice of book_spines"""
    r=R(seed); m=Mesh(); c=.0038; o=.004; X0,X1=-d/2,d/2; Z=h/2; bow=r.uniform(-.0015,.0015); u0,u1=SPINES[spine%len(SPINES)]
    pages=box('book_edges',d-.012,t-2*c,h-2*o-.002,0).move(.002,c,0); m+=shift(pages,r.uniform(),r.uniform())
    for top in(1,0):
        y=t-c if top else 0; b=box(edge,d-.008,c,h,0 if lite else .0012); warp=lambda v:v+np.stack([v[:,0]*0,(bow+.003*(v[:,0]/d+.5)**3*(1 if top else 0))*np.ones(len(v)),v[:,0]*0],1); b=b.move(.004,y,0); m+=b.map(warp) if top else b
        q=cell(quad('book_covers',(X0+.009,0,Z-.001),(X1-.0012,0,Z-.001),(X1-.0012,0,-Z+.001),(X0+.009,0,-Z+.001),uv='fit') if top else quad('book_covers',(X1-.0012,0,Z-.001),(X0+.009,0,Z-.001),(X0+.009,0,-Z+.001),(X1-.0012,0,-Z+.001),uv='fit'),cover%16,pad=.02).move(0,t+.0003 if top else -.0002,0); m+=q.map(warp) if top else q
    a=np.linspace(0,math.pi,6); px=X0+.0085-np.sin(a)*min(.013,t*.30); py=t/2-np.cos(a)*t/2; V=[(x,y,z) for z in(Z,-Z) for x,y in zip(px,py)]; us=np.linspace(u0,u1,6); m.add('book_spines',V,[f for i in range(5) for f in([i,i+1,i+7],[i,i+7,i+6])],[(u,v) for v in(.01,.99) for u in us])
    for y0 in(() if lite else (.18,.40,.62,.84)):   # raised bands
        z=Z-h*y0; m+=sweep(edge,np.stack([px-.0006,py,py*0+z],1)[::1],rrect(.007,.0026,.0008),1,(0,0,1) if 0 else (1,.01,0),cap=False)
    if clasp:
        for z in(-h*.27,h*.27): m+=sweep('brass',[(X1-.028,t+.0012,z),(X1+.001,t+.0015,z),(X1+.0032,t*.6,z),(X1+.0030,t*.25,z)],rrect(.014,.002,.0005),1,(0,0,1) if 0 else (.01,1,0))+nail('brass',.004,.002).move(X1-.022,t+.002,z)
        for x,z in((X0+.022,Z-.012),(X0+.022,-Z+.012),(X1-.014,Z-.012),(X1-.014,-Z+.012)): m+=nail('brass',.005,.003).move(x,t+.001,z)
    if ribbon: m+=sweep(ribbon,spline([(.01,t*.5,-h*.30),(.012,t*.5,Z-.002),(.016,t*.42,Z+.014),(.030,.004,Z+.028),(.040,.002,Z+.045)],6),rrect(.007,.0009,.0),1,(0,1,0))
    return m
BK=dict(col='box',mass=.9,sound='wood')
@prop('book_a',**BK)
def book_a(): return book(.052,.245,.172,0,2,'leather',True,1,'cloth_red_felt')
@prop('book_b',**BK)
def book_b(): return book(.034,.200,.140,5,7,'leather_old',False,2)
@prop('book_c',**BK)
def book_c(): return book(.070,.290,.210,10,11,'leather_old',True,3,'cloth_purple_felt')
@prop('book_d',**BK)
def book_d(): return book(.024,.170,.118,3,15,'cloth_green',False,4)
@prop('book_e',**BK)
def book_e(): return book(.044,.220,.160,14,19,'cloth_red_felt',False,5,'cloth_mustard')
@prop('book_f',**BK)
def book_f(): return book(.030,.260,.195,7,22,'cloth_blue',False,6)
@prop('book_open',col='box',mass=1.0,sound='wood')
def book_open():
    m=Mesh(); h=.25; w=.175
    for s in(-1,1):
        q=np.linspace(0,1,8); x=s*(.002+w*q); y=.030*(1-.55*q)*np.sin(np.minimum(1,q*3.2)*math.pi/2)**.7+.004; P=np.stack([np.stack([x,y+.0015*np.sin(q*9+k),np.full(8,z)],1) for k,z in enumerate((h/2,0,-h/2))]) 
        if s<0: P=P[:,::-1]
        m+=_crop(sheet('parchment_2' if s<0 else 'parchment_3',P,.001,'fit',back=False))
        o=np.stack([x,y],1); o=o if s>0 else o; bottom=[(s*(w+.002),.0045),(s*.004,.0045)]; poly=[*o,*bottom]
        for z,f in((h/2-.0003,1),(-h/2+.0003,-1)): 
            c=np.array([(x_,y_,z) for x_,y_ in poly]); ce=np.array([[s*w*.5,.012,z]]); n=len(c); ff=[[0,1+i,1+(i+1)%n] for i in range(n)]; t=Mesh().add('book_edges',np.vstack([ce,c]),ff,np.vstack([ce,c])[:,:2]/.3); v,F_,u=t.parts['book_edges']; nn=np.cross(v[F_[0][1]]-v[F_[0][0]],v[F_[0][2]]-v[F_[0][0]])[2]; m+=t if nn*f>0 else t.flip()
        e=quad('book_edges',(s*(w+.002),.0045,h/2),(s*(w+.002),.0045,-h/2),(s*(w+.002),y[-1],-h/2),(s*(w+.002),y[-1],h/2)); m+=e if s>0 else e.flip()
        m+=box('leather',w+.006,.0045,h+.012,.0015).move(s*(w/2+.006),0,0)
    lf=np.stack([np.stack([x_*np.array([.004,.05,.10,.145]),np.array([.030,.058,.060,.048])+k*.004,np.full(4,z)],1) for k,(x_,z) in enumerate(((1,.12),(1.02,0),(.98,-.12)))]); m+=_crop(sheet('parchment_1',lf,.0006,'fit',rim=False)); return m+sweep('cloth_red_felt',spline([(0,.031,-.12),(.003,.034,0),(.004,.033,.12),(.012,.012,.142),(.030,.002,.165)],7),rrect(.008,.001,0),1,(0,1,0))
def book_pile(n=6,seed=0,twist=14):
    """tottering stack, largest near the bottom (static, or merge into furniture)"""
    r=R(seed); m=Mesh(); y=0; s=1.0; x=z=0
    for i in range(n):
        t=r.uniform(.022,.066); h=r.uniform(.19,.27)*s; d=h*r.uniform(.68,.78); x+=r.normal(0,.010);z+=r.normal(0,.010); b=book(t,h,d,int(r.integers(16)),int(r.integers(24)),['leather','leather_old'][int(r.integers(2))],False,int(r.integers(999)),lite=True); m+=b.rot(r.normal(0,.6),r.normal(0,twist)+(180 if r.random()<.35 else 0)+(90 if r.random()<.15 else 0),r.normal(0,.6)).move(x,y,z); y+=t+.0012; s*=.975
    return m
@prop('scroll',col='box',mass=.15,sound='cloth')
def scroll():
    t=np.linspace(0,1,22); a=t*5.2*math.pi; q=.010+.012*t; X=q*np.cos(a); Y=q*np.sin(a)+.0225; k=np.argmax(t>.93); X=np.concatenate([X[:-1],[.030,.055,.082,.100]]); Y=np.concatenate([Y[:-1],[.0016,.0012,.0025,.011]]); P=np.stack([np.stack([X,Y+0*X,np.full(len(X),z)],1) for z in(.115,0,-.115)]); m=sheet('paper_old',P,.0007,rim=False); lo,_=m.bounds(); m=m.move(0,-lo[1],0); m+=ring('cloth_red_felt',.0245,.0032,10,4,axis='z').move(0,.0235,.02)+tube('cloth_red_felt',spline([(.004,.047,.02),(.022,.052,.028),(.030,.040,.040),(.034,.026,.046)],5),[.003,.0035,.003,.002,.001],4)+lump('wax_red',.011,.004,.011,7,3,1,.15).move(-.002,.045,.022)
    for z in(-1,1): m+=turned('wood_dark',[(.005,0),(.0055,.010),(.011,.014),(.011,.020),(.005,.026),(0,.030)],7).rot(z*90,0,0).move(0,.0235,z*.112)
    return m
# ------------------------------------------------------------------ candles
def _candle(mat,r,h,seed=0,pool=1.6,drips=5,seg=14):
    """melted candle: lip, crater, runs down the side, pool at the foot"""
    q=R(seed); m=lathe(mat,[(0,0),(r*.97,0),(r*1.0,h*.3),(r*.98,h*.86),(r*1.06,h*.955),(r*.98,h),(r*.78,h*.992),(r*.45,h-r*.45),(0,h-r*.50)],seg); t=q.uniform(0,6.28); m=m.map(lambda v:v+np.stack([v[:,0]*0,(v[:,1]>h*.8)*r*.30*np.sin(np.arctan2(v[:,0],v[:,2])*2+t)*np.clip(np.hypot(v[:,0],v[:,2])/r-.6,0,1)*2,v[:,0]*0],1))
    for i in range(drips): a=2*math.pi*(i+q.uniform(-.3,.3))/drips; l=max(h*q.uniform(.25,.95),r*1.1); R0=r*1.0; W=lambda b,k,y:(math.sin(b)*R0*k,y,math.cos(b)*R0*k); e=q.uniform(-.1,.1); g=r*q.uniform(.9,1.35); P=[W(a,.90,h*.99),W(a,1.0,h-.30*r),W(a+e,.98,h-l*.5),W(a+e*1.5,.985,max(h-l+.35*r,.40*r)),W(a+e*1.6,1.0,max(h-l,.10*r))]; m+=tube(mat,P,np.array([.14,.19,.13,.21,.05])*g,6,cap=False)
    if pool: p=lathe(mat,[(r*pool,0),(r*pool*.97,r*.10),(r*(pool*.5+.55),r*.20),(r*.98,r*.42)],16); w=lambda v:(1+(.11*np.sin(np.arctan2(v[:,0],v[:,2])*3+t)+.07*np.sin(np.arctan2(v[:,0],v[:,2])*5+t*2))*np.clip((np.hypot(v[:,0],v[:,2])/r-1)*2,0,1)); p=p.map(lambda v:v*np.stack([w(v),1+0*v[:,0],w(v)],1)); m+=p
    return m+tube('coal',[(0,h-r*.55,0),(.0008,h+.002,0),(.003,h+.010,.001)],[.0016,.0016,.0010],4)
CD=dict(col='cyl',mass=.2,sound='cloth')
@prop('candle_stub',**CD)
def candle_stub(): return _candle('wax_white',.021,.042,1,2.0,5)
@prop('candle_tall',**CD)
def candle_tall(): return _candle('wax_white',.0165,.208,2,1.9,7)
@prop('candle_red',**CD)
def candle_red(): return _candle('wax_red',.024,.132,3,1.7,6)
@prop('candle_stub_lit',**CD)
def candle_stub_lit(): return candle_stub()+flame(0,.050,0)
@prop('candle_tall_lit',**CD)
def candle_tall_lit(): return candle_tall()+flame(0,.216,0)
@prop('candle_red_lit',**CD)
def candle_red_lit(): return candle_red()+flame(0,.140,0)
def _stick(mat='brass',h=.18,r=.052): return lathe(mat,[(0,.006),(r*.80,.004),(r*.86,0),(r,.0),(r*1.02,.007),(r*.92,.012),(r*.60,.016),(r*.26,.028),(r*.20,.042),(r*.36,.054),(r*.36,.062),(r*.17,.074),(r*.20,h*.62),(r*.32,h*.74),(r*.17,h*.82),(r*.24,h*.86),(r*.60,h*.895),(r*.64,h*.92),(r*.40,h*.925),(r*.36,h),(r*.30,h),(r*.29,h*.94),(0,h*.94)],14)
@prop('candlestick_brass',col='cyl',mass=.7,sound='metal')
def candlestick_brass(): return _stick()+_candle('wax_white',.0135,.122,5,0,5,10).move(0,.172,0)
@prop('candelabra',col='cyl',mass=1.8,sound='metal')
def candelabra():
    B='brass'; m=lathe(B,[(0,.006),(.060,.004),(.068,0),(.074,.004),(.070,.014),(.036,.022),(.016,.040),(.013,.060),(.024,.076),(.024,.086),(.011,.10),(.012,.20),(.022,.215),(.022,.228),(.011,.24),(.010,.30),(.020,.315),(.032,.322),(.033,.330),(.019,.333),(.017,.352),(.014,.352),(.013,.335),(0,.335)],14)
    for s in(-1,1): m+=tube(B,spline([(s*.008,.215,0),(s*.045,.185,0),(s*.105,.205,0),(s*.135,.262,0),(s*.135,.290,0)],9),[.008,.0085,.008,.0075,.007,.007,.007,.0065,.0065],7)+tube(B,spline([(s*.050,.188,0),(s*.070,.225,0),(s*.050,.245,0),(s*.040,.226,0)],6),[.005,.005,.0045,.004,.0035,.003],5)+lathe(B,[(.007,.282),(.012,.288),(.030,.296),(.031,.303),(.019,.305),(.017,.324),(.014,.324),(.013,.308),(0,.308)],12).move(s*.135,0,0)+_candle('wax_red',.0125,.100,7+s,0,4,9).move(s*.135,.312,0)
    return m+_candle('wax_red',.0125,.118,9,0,4,9).move(0,.340,0)
# ------------------------------------------------------------------ lanterns
def _lantern(M,G,n=6,r=.075,h=.17,lit=True,seed=0):
    """n-sided glazed lantern. base y=0, ring at the top centre"""
    a0=math.pi/n; P=lambda rr,y,i:np.array([rr*math.sin(2*math.pi*i/n+a0),y,rr*math.cos(2*math.pi*i/n+a0)]); m=Mesh(); y0=.030; y1=y0+h
    def poly(prof): return lathe(M,prof,n).rot(0,math.degrees(a0),0)
    m+=poly([(0,.004),(r*.80,.004),(r*.86,0),(r*1.10,.004),(r*1.14,.016),(r*1.02,y0-.004),(r*.98,y0),(0,y0)]); m+=poly([(r*.95,y1),(r*1.05,y1+.002),(r*1.24,y1-.006),(r*1.26,y1+.002),(r*.72,y1+.042),(r*.62,y1+.046),(r*.62,y1+.058),(r*.74,y1+.062),(r*.30,y1+.088),(r*.20,y1+.092),(0,y1+.094)])
    for i in range(n):
        m+=tube(M,[P(r*1.0,y0-.002,i),P(r*1.02,(y0+y1)/2,i),P(r*1.0,y1+.004,i)],.0052,5,cap=False); a,b=P(r*.95,y0,i),P(r*.95,y0,i+1); m+=quad(G,a,b,b+[0,h,0],a+[0,h,0]); m+=tube(M,[P(r*.985,y0+h*.33,i),P(r*.985,y0+h*.33,i+1)],.0028,4,cap=False)
    m+=_candle('wax_white',.018,.075,seed+4,1.8,4,10).move(0,y0,0); m+=flame(0,y0+.088,0,.062) if lit else Mesh()
    yt=y1+.094; m+=ring(M,.030,.0042,12,5).move(0,yt+.022,0)+lathe(M,[(.008,yt-.004),(.010,yt+.002),(.004,yt+.008)],6); return m
@prop('lantern_iron',col='cyl',mass=1.6,sound='metal')
def lantern_iron(): m=_lantern('iron_rust','glass_amber',6,.075,.170,True); v,f,u=m.parts['iron_rust']; m.parts['iron_rust']=(v,f,u*.45); return m
@prop('lantern_brass',col='cyl',mass=1.3,sound='metal')
def lantern_brass():
    B='brass'; m=lathe(B,[(0,.004),(.048,.003),(.056,0),(.060,.004),(.060,.022),(.052,.030),(.040,.036),(.040,.044),(.044,.050)],14)+lathe('glass_amber',[(.042,.048),(.060,.085),(.063,.120),(.052,.165),(.038,.190)],14)+lathe(B,[(.036,.186),(.046,.188),(.060,.194),(.058,.200),(.034,.218),(.022,.222),(.022,.232),(.028,.236),(.012,.250),(0,.252)],12); m+=lathe(B,[(.012,.048),(.012,.060),(.006,.064),(0,.064)],8)+flame(0,.082,0,.070)
    for s in range(4): q=math.radians(90*s+45); c,d=math.cos(q),math.sin(q); m+=tube(B,spline([(c*.058,.018,d*.058),(c*.071,.075,d*.071),(c*.073,.125,d*.073),(c*.060,.196,d*.060)],6),.0025,4,cap=False)
    for y,k in((.090,.0705),(.140,.0725)): m+=ring(B,k,.0022,14,4,axis='y').move(0,y,0)
    return m+tube(B,spline([(-.058,.196,0),(-.074,.235,0),(-.045,.285,0),(0,.300,0),(.045,.285,0),(.074,.235,0),(.058,.196,0)],11),.0032,5)+ring(B,.011,.0028,8,4).move(0,.310,0)
@prop('oil_lamp',col='cyl',mass=1.1,sound='glass',brk='glass_amber')
def oil_lamp():
    m=lathe('brass',[(0,.004),(.044,.003),(.052,0),(.055,.006),(.040,.016),(.018,.026),(.014,.044),(.022,.054),(.030,.058)],14)+lathe('glass_green',[(.028,.058),(.050,.070),(.056,.090),(.046,.110),(.024,.120)],14)+lathe('fruit_black',[(0,.061),(.026,.061),(.046,.072),(.051,.084),(0,.084)],12)+lathe('brass',[(.024,.118),(.027,.122),(.027,.134),(.020,.138),(.034,.146),(.034,.152),(.030,.154),(.010,.152),(.008,.168),(0,.168)],12)+lathe('glass_clear',[(.030,.152),(.034,.170),(.040,.195),(.034,.225),(.024,.255),(.022,.290),(.024,.300)],14)
    return m+flame(0,.176,0,.060)+lathe('brass',[(.004,0),(.004,.012),(.010,.014),(.010,.018),(0,.019)],7).rot(0,0,-90).move(.026,.128,0)
# ------------------------------------------------------------------ desk things
@prop('bell_tin',col='cyl',mass=.2,sound='metal')
def bell_tin(): return pot('tin',[(0,.058),(.010,.057),(.018,.050),(.021,.036),(.024,.018),(.032,.004),(.035,0)][::1],.0018,14) if False else lathe('tin',[(.0335,.0012),(.030,.0045),(.0215,.018),(.0190,.035),(.0165,.047),(0,.053)][::-1],14)+lathe('tin',[(.0335,.0012),(.0350,.0),(.0325,.0050),(.0240,.019),(.0210,.036),(.0180,.050),(.010,.057),(0,.058)],14)+turned('wood_fancy',[(.004,.056),(.0065,.060),(.004,.066),(.0085,.080),(.0080,.094),(.005,.102),(.0075,.108),(.004,.114),(0,.115)],9)+lathe('brass',[(.0247,.0175),(.0256,.0192),(.0238,.0205)],14)+tube('iron_cast',[(0,.05,0),(.003,.026,0),(.006,.010,0)],.0014,3)+lump('iron_cast',.0052,.0052,.0052,6,4).move(.0065,.004,0)
@prop('inkpot',col='cyl',mass=.3,sound='glass',brk='glass_purple')
def inkpot(): return lathe('ceramic_blue',[(0,0),(.028,0),(.032,.004),(.031,.020),(.022,.032),(.013,.036),(.013,.043),(.0165,.045),(.0165,.049),(.0115,.050),(.0100,.038)],12)+disc('fruit_black',.0105,.038,8)+tube('fruit_black',[(.0155,.047,.004),(.022,.034,.006),(.0305,.020,.008),(.0318,.012,.0085)],[.0022,.0020,.0022,.0026],4)
@prop('quill',col='box',mass=.02,sound='cloth')
def quill():
    P=spline([(-.115,.0015,0),(-.06,.006,.002),(.02,.014,.004),(.10,.017,-.002),(.150,.012,-.010)],12); m=tube('bone',P,[.0008,.0016,.0019,.0019,.0018,.0017,.0015,.0013,.0011,.0009,.0006,.0003],5); n=12; V=[];U=[];F=[]
    w=[0,0,.004,.011,.015,.017,.0175,.017,.016,.013,.009,.001]
    for i in range(n): V+=[P[i]+[-.35*w[i],.004*(w[i]>0),w[i]*(1+.18*(-1)**i)],P[i],P[i]+[-.5*w[i],.004*(w[i]>0),-w[i]*.62*(1-.2*(-1)**i)]]; U+=[(i*.05,0),(i*.05,.05),(i*.05,.10)]
    for i in range(1,n-1): k=3*i; F+=[[k,k+3,k+4],[k,k+4,k+1],[k+1,k+4,k+5],[k+1,k+5,k+2]]
    f=Mesh().add('eggshell',V,F,U); return m+f+f.move(0,-.0009,0).flip()+cut('eggshell',[(0,0),(.012,.0016),(.030,.0018),(.030,-.0018),(.012,-.0016)],.0016,0).rot(90,0,0).move(-.118,.0015,0).remat('coal') if False else m+f+f.move(0,-.0009,0).flip()
@prop('parchment',col='box',mass=.02,sound='cloth')
def parchment():
    n=9; u=np.linspace(-1,1,n); X,Z=np.meshgrid(u,-np.linspace(-1,1,7)); y=.004+.030*np.clip(np.abs(X)-.55,0,1)**1.5*(1+.6*Z*np.sign(X))+.018*np.clip(X*.6-Z*.8-.75,0,1)+.002*np.sin(Z*4+X*3); return sheet('parchment_1',np.stack([X*.095,np.maximum(y,.001),Z*.13],-1),.0008,'fit',rim=False)
def _pcard(i,w=.062,h=.092): 
    n=4; X,Z=np.meshgrid(np.linspace(-1,1,n),-np.linspace(-1,1,n)); return cell(sheet('playing_cards',np.stack([X*w/2,.0012+.0035*(X*X)*.6+.001*Z,Z*h/2],-1),.0007,'fit',rim=False,back=False),i)+Mesh()
@prop('playing_card',col='box',mass=.005,sound='cloth')
def playing_card(): return _pcard(2)
@prop('playing_card_b',col='box',mass=.005,sound='cloth')
def playing_card_b(): return _pcard(7)
@prop('playing_card_c',col='box',mass=.005,sound='cloth')
def playing_card_c(): return _pcard(13)
def _die(s=.018,mat='bone',pip='coal'):
    m=box(mat,s,s,s,s*.10); q=s*.27; F={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}
    for n,(rx,rz) in {1:(0,0),6:(180,0),2:(90,0),5:(-90,0),3:(0,90),4:(0,-90)}.items(): m+=join([lathe(pip,[(s*.085,0),(0,s*.006)],8).move(a*q,s/2+.0001,b*q) for a,b in F[n]]).rot(rx,0,rz).move(0,s/2,0)
    return m
@prop('dice',col='box',mass=.02,sound='wood')
def dice(): return _die()
@prop('dice_big',col='box',mass=.4,sound='wood')
def dice_big(): return _die(.075,'bone_old','obsidian')
# ------------------------------------------------------------------ foot-high chessmen
EB='bark_black'; IV='bone'
def _turn(mat,p,seg=18): return lathe(mat,p,seg,uv_rep=1).uvscale(.22,.16)
def _chessfoot(mat,h): return _turn(mat,[(0,0),(.058,0),(.064,.006),(.064,.018),(.058,.024),(.061,.030),(.058,.038),(.044,.050),(.040,.056),(.030,.080)]+h)
@prop('chess_king_black',col='cyl',mass=1.4,sound='wood')
def chess_king_black():
    m=_chessfoot(EB,[(.023,.120),(.022,.170),(.026,.192),(.040,.200),(.041,.207),(.030,.212),(.036,.219),(.027,.226),(.030,.245),(.039,.268),(.037,.274),(.024,.284),(.010,.289),(0,.290)]); c=[(-.006,0),(.006,0),(.005,.012),(.016,.010),(.016,.022),(.005,.021),(.007,.034),(-.007,.034),(-.005,.021),(-.016,.022),(-.016,.010),(-.005,.012)]
    return m+cut(EB,c,.010,.002).move(0,.286,0)+lathe('cloth_red_felt',[(.0605,-.0005),(.0615,.004)],16)
@prop('chess_rook_white',col='cyl',mass=1.2,sound='wood')
def chess_rook_white():
    m=_chessfoot(IV,[(.026,.120),(.026,.165),(.030,.180),(.042,.188),(.042,.196),(.036,.200),(.038,.212),(.038,.226),(.027,.226),(.027,.214),(0,.214)])
    for i in range(6): a0=60*i; b=lathe(IV,[(.027,.225),(.038,.225),(.0385,.248),(.0275,.248),(.027,.225)],3,arc=38).rot(0,a0,0); m+=b; e=[(.027,.225),(.038,.225),(.0385,.248),(.0275,.248)]; m+=join([ (lambda q:(q if s else q.flip()))(Mesh().add(IV,[(r*math.sin(math.radians(a0+38*s)),y,r*math.cos(math.radians(a0+38*s))) for r,y in e],[[0,1,2],[0,2,3]],[(r,y) for r,y in e])) for s in(0,1)])
    return m+lathe('cloth_green',[(.0605,-.0005),(.0615,.004)],16)
@prop('chess_knight_white',col='cyl',mass=1.3,sound='wood')
@lru_cache(None)
def chess_knight_white():
    m=_chessfoot(IV,[(.036,.088),(.040,.094),(.040,.100),(.030,.106),(0,.106)])
    def f(p):
        q=p.copy(); d=sd_capsule(q,(0,.095,-.004),(0,.165,-.016),.034,.031); d=smin(d,sd_capsule(q,(0,.165,-.016),(0,.222,.000),.031,.025),.02); d=smin(d,sd_ellipsoid(q,(0,.222,.014),(.022,.027,.030)),.014); d=smin(d,sd_capsule(q,(0,.218,.030),(0,.186,.066),.0195,.0135),.012); d=smin(d,sd_ellipsoid(q,(0,.182,.068),(.0135,.012,.012)),.008); d=smax(d,-(np.abs(p[:,0])*0+sd_capsule(q,(0,.150,.052),(0,.120,.050),.018)),.012)
        mane=np.maximum(sd_ellipsoid(q,(0,.180,-.036),(.0095,.072,.022)),-(p[:,1]-.10))+.0035*np.sin(p[:,1]*170); d=smin(d,mane,.006)
        for s in(-1,1): d=smin(d,sd_capsule(q,(s*.011,.240,-.002),(s*.014,.268,.001),.0085,.002),.004); d=smax(d,-sd_sphere(q,(s*.0205,.216,.036),.0055),.003); d=smin(d,sd_sphere(q,(s*.0175,.216,.035),.0050),.001); d=smax(d,-sd_sphere(q,(s*.0125,.183,.076),.0030),.002)
        return smax(d,-sd_box(q,(0,.1765,.080),(.02,.0011,.016)),.002)
    return m+sculpt(IV,f,(-.045,.09,-.065),(.045,.275,.085),.0040,620)+lathe('cloth_green',[(.0605,-.0005),(.0615,.004)],16)
# ------------------------------------------------------------------ curios
@prop('hourglass',col='cyl',mass=.5,sound='glass',brk='glass_clear')
def hourglass():
    g=[(.004,.100),(.012,.108),(.030,.128),(.034,.150),(.030,.170),(.018,.180)]; m=lathe('glass_clear',[(r,.2-y) for r,y in reversed(g)]+g[1:],14); m+=lathe('sand_floor',[(0,.022),(.024,.022),(.029,.032),(.0295,.040),(.016,.052),(0,.061)],12)+lathe('sand_floor',[(.0025,.103),(.012,.112),(.024,.124),(.012,.121),(0,.118)],10)+tube('sand_floor',[(0,.105,0),(0,.06,0)],.0009,3,cap=False)
    for y in(0,.180): m+=turned('wood_dark',[(0,y),(.040,y),(.044,y+.004),(.044,y+.012),(.041,y+.014),(.041,y+.016),(.036,y+.020),(0,y+.020)] ,16)
    return m+join([turned('wood_dark',[(.0035,.018),(.006,.030),(.0035,.045),(.0055,.10),(.0035,.155),(.006,.170),(.0035,.182)],6).move(.036*math.cos(a),0,.036*math.sin(a)) for a in(.5,2.6,4.7)])
@prop('globe_small',col='cyl',mass=1.0,sound='wood')
def globe_small():
    a=np.linspace(-math.pi/2,math.pi/2,10); s=lathe('map_forest',[(max(0,.072*math.cos(q)),.072*math.sin(q)) for q in a],18,uv_rep=1); v,f,u=s.parts['map_forest']; u=u.copy(); u[:,0]=.12+.76*np.abs((u[:,0]*2)%2.0001-1) ; u[:,1]=.14+.72*(np.arcsin(np.clip(v[:,1]/.072,-1,1))/math.pi+.5); s.parts['map_forest']=(v,f,u)
    g=s+lathe('brass',[(.006,.070),(.007,.078),(0,.082)],7)+lathe('brass',[(0,-.082),(.007,-.078),(.006,-.070)],7)+ring('brass',.0725,.0011,18,3,axis='y'); g+=sweep('brass',[(.082*math.sin(q),.082*math.cos(q),0) for q in np.linspace(0,math.pi,14)],rrect(.008,.0035,.001),1,(0,0,1) if 0 else (1,0,.01)); g=g.rot(0,0,-23)
    return g.move(0,.165,0)+turned('wood_dark',[(0,0),(.058,0),(.064,.006),(.062,.014),(.040,.022),(.016,.030),(.011,.044),(.018,.056),(.012,.066),(.008,.082),(0,.084)],14)
@prop('music_box',col='box',mass=.7,sound='wood')
def music_box():
    W='wood_fancy'; w,h,d=.16,.062,.11; m=box(W,w+.012,.008,d+.012,.003); t=.007
    for s in(-1,1): m+=box(W,w,h,t,.002).move(0,.006,s*(d/2-t/2))+box(W,t,h,d-2*t,.001).move(s*(w/2-t/2),.006,0)
    m+=box('cloth_purple_felt',w-2*t,.003,d-2*t).move(0,.030,0); lid=(box(W,w+.006,.010,d+.006,.003)+moulding('brass',w-.05,d-.04,[(-.001,0),(.001,.0016),(.004,.0016),(.005,0)]).rot(-90,0,0).move(0,.010,0)+lathe('ceramic_blue',[(.020,0),(.018,.002),(0,.004)],12).move(0,.010,0)+quad('mirror_haunted',(w/2-.012,-.0004,d/2-.010),(-w/2+.012,-.0004,d/2-.010),(-w/2+.012,-.0004,-d/2+.010),(w/2-.012,-.0004,-d/2+.010),uv='fit').flip().flip()).move(0,0,d/2+.003).rot(-104,0,0).move(0,h+.006,-d/2+.0); m+=lid
    c=lathe('brass',[(0,0),(.012,0),(.0125,.004),(.0125,.066),(.012,.070),(0,.070)],12).rot(0,0,90).move(.035,.046,-.014); r=R(4); c+=join([lathe('steel',[(.0009,0),(0,.0016)],3).rot(q,0,0).move(x,.046+.0125*math.cos(math.radians(q)),-.014+.0125*math.sin(math.radians(q))) for q,x in zip(r.uniform(-80,110,26),r.uniform(-.031,.031,26))]); m+=c+box('steel',.066,.0014,.020).move(0,.0445,.010)+box('brass',.07,.012,.010,.002).move(0,.033,.024)+join([box('coal',.0010,.0017,.017).move(x,.0445,.0085) for x in np.linspace(-.029,.029,10)])
    # tiny dancer post + crank
    m+=tube('brass',spline([(w/2,.030,0),(w/2+.016,.030,0),(w/2+.018,.046,0),(w/2+.018,.058,0)],5),.0024,5)+sphere('wood_dark',.0065,7,5).move(w/2+.026,.052,0); return m
@prop('toy_blocks',col='box',mass=.5,sound='wood')
def toy_blocks():
    r=R(8); s=.040; m=Mesh(); C=['enamel_red','ceramic_blue','cheese','cloth_green','wood_plank']
    G={'star':[(math.sin(i*math.pi/5)*(.36 if i%2==0 else .15)*s,math.cos(i*math.pi/5)*(.36 if i%2==0 else .15)*s) for i in range(10)],'moon':[(.30*s*math.cos(a),.30*s*math.sin(a)) for a in np.linspace(.9,5.4,9)]+[(.12*s+.22*s*math.cos(a),.22*s*math.sin(a)) for a in np.linspace(4.9,1.4,6)],'tree':[(-.05*s,-.32*s),(.05*s,-.32*s),(.05*s,-.16*s),(.28*s,-.16*s),(.0,.36*s),(-.28*s,-.16*s),(-.05*s,-.16*s)]}; K=list(G)
    for i,(x,y,z,a) in enumerate(((-.030,0,.010,8),(.022,0,-.006,-17),(.005,0,.055,38),(-.006,s,.004,-9),(.068,0,.036,63))):
        c=C[i]; b=box('wood_plank',s,s,s,.003); 
        for q,(rx,ry) in enumerate(((0,0),(0,90),(0,180),(0,-90),(-90,0))): b+=(moulding(c,s*.70,s*.70,[(-.0002,.0003),(.0004,.0014),(.0026,.0)])+cut(c,G[K[(q+i)%3]],.0012,0).move(0,0,.0004)).move(0,0,s/2).rot(rx,ry,0).move(0,s/2,0)
        m+=b.rot(0,a,0).move(x,y,z)
    return m
@prop('jigsaw_box',col='box',mass=.4,sound='cloth')
def jigsaw_box():
    w,h,d=.26,.045,.19; m=box('paper_old',w,h,d,.002)+box('cloth_blue',w+.006,h*.80,d+.006,.0025).move(0,h*.24,0); m+=_crop(quad('map_forest',(-w/2+.006,h*1.043,d/2-.006),(w/2-.006,h*1.043,d/2-.006),(w/2-.006,h*1.043,-d/2+.006),(-w/2+.006,h*1.043,-d/2+.006),uv='fit'),.10,.90); r=R(2)
    for i in range(3): m+=_jig(r.integers(4)).rot(0,r.uniform(0,360),0).move((-.05,.03,.07)[i],h*1.045,(.03,-.04,.05)[i])
    return m
def _jig(k=0,s=.022,mat='map_forest'):
    p=[]; 
    for e in range(4):
        a=math.radians(90*e); sg=(1,-1,1,-1)[(e+int(k))%4]; L=[(-.5,-.5),(-.12,-.5),(-.16,-.5-.16*sg),(0,-.5-.27*sg),(.16,-.5-.16*sg),(.12,-.5)]; p+=[(s*(x*math.cos(a)-y*math.sin(a)),s*(x*math.sin(a)+y*math.cos(a))) for x,y in L]
    return prism('cloth_green' if k%2 else 'cloth_mustard',p,.0022)
@prop('jigsaw_piece',col='box',mass=.01,sound='wood')
def jigsaw_piece(): return _jig(0,.030)
def board_game_set(seed=0,s=.46):
    """board laid out mid-game with pieces, dice, cards. static, y=0 on the table"""
    r=R(seed); m=box('wood_dark',s,.016,s,.004)+moulding('wood_fancy',s-.05,s-.05,[(-.001,.0),(.002,.004),(.020,.005),(.024,.0)]).rot(-90,0,0).move(0,.0155,0)+quad('board_game',(-s/2+.024,.0172,s/2-.024),(s/2-.024,.0172,s/2-.024),(s/2-.024,.0172,-s/2+.024),(-s/2+.024,.0172,-s/2+.024),uv='fit'); C=['enamel_red','ceramic_blue','cheese','bone']
    for i in range(11):
        c=C[i%4]; x,z=(r.integers(0,8,2)-3.5)*(s-.07)/8; p=turned(c,[(0,0),(.011,0),(.012,.003),(.006,.010),(.0045,.020),(.008,.022),(.0045,.025),(.0075,.031),(.0060,.037),(0,.040)],8); m+=(p if r.random()>.15 else p.rot(90,0,0).move(0,.011,0)).rot(0,r.uniform(0,360),0).move(x,.0174,z)
    m+=_die(.016).rot(0,25,0).move(s*.30,.0174,s*.12)+_die(.016,'enamel_red','bone').rot(90,0,0).move(0,.008,0).rot(0,-40,0).move(s*.22,.0174,s*.20)
    for i in range(7): m+=_pcard(int(r.integers(16)),.05,.074).rot(0,r.uniform(-60,60),0).move(s*.62+r.normal(0,.03),.0005+.0016*i,-s*.15+r.normal(0,.04))
    for k in range(5): m+=_pcard(12,.05,.074).rot(0,r.normal(4,2),0).move(-s*.62,.0014*k,s*.10)
    return m
@prop('monkey_brass',col='hull',mass=1.2,sound='metal')
@lru_cache(None)
def monkey_brass():
    """squatting monkey, paws over its mouth, on a small stepped base"""
    def f(p):
        q=p.copy(); q[:,0]=np.abs(q[:,0]); d=sd_ellipsoid(p,(0,.052,-.004),(.026,.034,.023)); d=smin(d,sd_ellipsoid(p,(0,.036,.002),(.028,.022,.024)),.012); d=smin(d,sd_sphere(p,(0,.099,.004),.0215),.010); d=smin(d,sd_ellipsoid(p,(0,.092,.021),(.0125,.0095,.0095)),.005)
        d=smin(d,sd_ellipsoid(q,(.0235,.100,.001),(.0050,.0090,.0070)),.002); d=smax(d,-sd_ellipsoid(q,(.0255,.100,.005),(.0028,.0055,.0040)),.001); d=smax(d,-sd_ellipsoid(q,(.0080,.1035,.0235),(.0048,.0042,.0050)),.002); d=smin(d,sd_sphere(q,(.0078,.1033,.0205),.0036),.001); d=smin(d,sd_capsule(q,(.002,.1100,.0220),(.014,.1090,.0165),.0024,.0018),.002)
        d=smin(d,sd_capsule(q,(.024,.072,-.002),(.034,.052,.012),.0100,.0080),.006); d=smin(d,sd_capsule(q,(.034,.052,.012),(.006,.083,.031),.0075,.0056),.004); d=smin(d,sd_ellipsoid(q,(.0055,.086,.0315),(.0072,.0080,.0045)),.002); d=smin(d,sd_capsule(q,(.017,.030,.004),(.034,.050,.022),.0125,.0090),.006); d=smin(d,sd_capsule(q,(.034,.050,.022),(.021,.020,.024),.0085,.0060),.004); d=smin(d,sd_ellipsoid(q,(.021,.0165,.033),(.0080,.0045,.0130)),.003)
        t=np.linspace(0,1,9)
        for a,b in zip(t,t[1:]): 
            g=lambda s:(.040*math.sin(s*4.2)*(.4+.6*s)+.002,.016+.022*s*s+.018*max(0,s-.6),-.020-.018*math.cos(s*3.2)*(1-.3*s)); d=smin(d,sd_capsule(p,g(a),g(b),.0045,.0042),.003)
        return smin(d,np.maximum(sd_ellipsoid(p,(0,.012,0),(.046,.006,.044)),-(p[:,1]-.004)),.003)
    return sculpt('brass',f,(-.052,.004,-.052),(.052,.126,.050),.0022,1900)+lathe('wood_dark',[(0,0),(.052,0),(.054,.003),(.050,.008),(.046,.0095),(0,.0095)],16)
@prop('violin_small',col='box',mass=.4,sound='wood')
def violin_small():
    """child-sized fiddle lying on its back, scroll towards -z"""
    q=np.array([(-.150,.004),(-.146,.040),(-.125,.066),(-.090,.076),(-.058,.071),(-.044,.058),(-.040,.050),(-.026,.043),(0,.041),(.020,.046),(.030,.054),(.040,.057),(.066,.062),(.092,.053),(.108,.030),(.112,.012)]); W='wood_fancy'; o=[(x,-z) for z,x in q]+[(-x,-z) for z,x in q[::-1]]   # (x,z) outline
    o=np.array(o); c=np.array([0,.01]); n=len(o); V=[];U=[];F=[]; lay=[(.0,.006,1.03),(.012,.0,0)]; m=Mesh()
    rings=[(.45,-.006),(.80,-.002),(1.03,.004),(1.03,.007),(.985,.007),(.985,.031),(1.03,.031),(1.03,.034),(.80,.041),(.45,.0465)]
    for j,(s,y) in enumerate(rings):
        for i in range(n+1): p=(o[i%n]-c)*np.array([s,1-(1-s)*(.72 if s<.9 else 1)])+c; V.append((p[0],y+.007,p[1])); U.append((p[1],p[0]) if j<4 or j>6 else (i*.02,y))
    for j in range(len(rings)-1):
        for i in range(n): k=j*(n+1)+i; F+=[[k,k+1,k+n+2],[k,k+n+2,k+n+1]]
    m.add(W,V,F,U)
    for j,y in((0,.0005),(len(rings)-1,.0545)): k=j*(n+1); P=np.array(V[k:k+n]); m.add(W,np.vstack([[P[:,0].mean(),P[0,1]+(.001 if j else -.0005),P[:,2].mean()],P]),[[0,1+i,1+(i+1)%n] if j==0 else [0,1+(i+1)%n,1+i] for i in range(n)],np.vstack([[c[1],0],P[:,[2,0]]]))
    m=orient(m); lo,_=m.bounds(); m=m.move(0,-lo[1],0); T=m.bounds()[1][1]
    m+=sweep('obsidian',[(0,T+.004,.055),(0,T+.008,-.05),(0,T+.012,-.215)],rrect(.024,.006,.002),[1.25,1.05,.82],(0,1,0))+sweep(W,[(0,T-.006,-.105),(0,T+.002,-.13),(0,T+.004,-.215),(0,T+.0,-.262)],ngon(.012,8,.8),[1.3,1,.95,.8],(0,1,0)); P=spline([(0,T+.0,-.255),(0,T-.006,-.285),(0,T-.022,-.292),(0,T-.030,-.278),(0,T-.020,-.270),(0,T-.016,-.277)],10); m+=tube(W,P,np.linspace(.0105,.0065,10),7).scale(1,1,1)
    for i,(s,z) in enumerate(((1,-.238),(-1,-.246),(1,-.254),(-1,-.262))): m+=tube('obsidian',[(0,T-.002,z),(s*.024,T-.002,z)],.0022,4)+lump('obsidian',.0025,.0050,.0055,5,3).move(s*.027,T-.007,z)
    m+=cut('wood_plank',[(-.018,0),(-.012,0),(-.008,.006),(.008,.006),(.012,0),(.018,0),(.016,.012),(.009,.019),(-.009,.019),(-.016,.012)],.003,.0006).move(0,T-.0015,.030)+cut('obsidian',[(-.006,-.040),(.006,-.040),(.013,.036),(-.013,.036)],.004,.001).rot(-90,0,0).move(0,T+.006,.105)
    for i in range(4): x=(i-1.5); m+=tube('steel',[(x*.0055,T+.010,.075),(x*.0055,T+.0195,.030),(x*.0032,T+.0165,-.215),(x*.002,T+.006,-.250)],.0006,3,cap=False)
    for s in(-1,1): m+=tube('coal',[(s*.028+.004*math.sin(t*6.3)*s,T-.0040+.0012*math.cos(t*3),.012+.044*t) for t in np.linspace(0,1,7)],[.0026,.0016,.0014,.0016,.0014,.0016,.0026],3)
    return m
def plaque_brass(sign='sign_auth',w=.46,h=None,seed=0,metal='brass',screws=True):
    """engraved plate for a sign material. back z=0, base y=0. h defaults to the sign's own aspect"""
    a=_matcache().get(sign,{}).get('aspect',2.6); h=h or w/a; r=R(seed); b=.022; m=cut(metal,[(-w/2-b,.012),(-w/2-b+.012,0),(w/2+b-.012,0),(w/2+b,.012),(w/2+b,h+2*b-.012),(w/2+b-.012,h+2*b),(-w/2-b+.012,h+2*b),(-w/2-b,h+2*b-.012)],.007,.002).move(0,0,.0035)+moulding(metal,w+.012,h+.012,[(-.002,.007),(.001,.0100),(.005,.0100),(.007,.007)]).move(0,h/2+b,0)
    m+=quad(sign,(-w/2,b,.0085),(w/2,b,.0085),(w/2,b+h,.0085),(-w/2,b+h,.0085),uv='fit')
    if screws:
        for x in(-1,1):
            for y in(0,1): c=(x*(w/2+b*.45),b*.55 if not y else h+b*1.45); m+=lathe('iron_rust',[(.0062,0),(.0050,.003),(0,.0036)],7).rot(90,0,0).move(*c,.007)+box('coal',.009,.0012,.0010).rot(0,0,r.uniform(0,90)).move(*c,.0104)
    return m
