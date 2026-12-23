from holelib import *
@prop('ex_mug',col='cyl',mass=.3,sound='ceramic',brk='ceramic_white')
def ex_mug(): return lathe('ceramic_white',[(0,0),(.036,0),(.042,.09),(.037,.09),(.032,.012),(0,.012)],12)+tube('ceramic_white',spline([(.04,.075,0),(.075,.07,0),(.072,.03,0),(.038,.02,0)],8),.006,6)
