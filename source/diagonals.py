"""Construct A V W X Y by intersecting parallel stroke edges in cap units."""
from math import hypot, sqrt
from typing import NamedTuple

H=100.0

class Edge(NamedTuple):
    # x = x0 + slope*y, so offset(dx) is measured normal to the line.
    x0: float
    slope: float
    def at(self,y):
        return self.x0+self.slope*y,y
    def offset(self,dx):
        return Edge(self.x0+dx*hypot(1,self.slope),self.slope)
    def cross(self,other):
        return self.at((other.x0-self.x0)/(self.slope-other.slope))

def offset(span,rise,stroke):
    """Horizontal width of a beam joining opposite corners of a box.
    Between the two flat landings the visible run is span minus this offset.
    Solve d² = stroke² (1 + ((span-d)/rise)²) without iterative drift.
    """
    a=rise*rise-stroke*stroke
    return stroke*(span*span+rise*rise)/(rise*sqrt(span*span+a)+span*stroke)

def sharp(p):
    return (*p,0)

def dup(p):
    return (*p, -1)

def diagonals(t,h,choose,scale,block=0,ink=0):
    """Construct A (normal symmetric + horizontal bar), A.norm, A.mark (slanted logo A), and V W X Y."""
    # Intersect an edge with the line of slope m through (x,y).
    def meet(edge,x,y,m):
        return edge.at((y+m*(edge.x0-x))/(1-m*edge.slope))

    # --- Normal symmetric A with level horizontal crossbar (ASLT = 0) ---
    width_n=max(choose(82,91,99)*scale, 2.35*t+14)
    roof_n=min(choose(5.5,18.5,25.0)+block*.38*t*scale, 1.78*t, width_n-2.05*t-6)
    sl_n=(width_n-roof_n)/(2*H)
    l_n=Edge(H*sl_n,-sl_n);r_n=Edge(width_n-H*sl_n,sl_n)
    li_n,ri_n=l_n.offset(t),r_n.offset(-t)
    apex_n=li_n.cross(ri_n)
    bar_h=h*.94
    y_bot=max(choose(71.5,77.0,81.5), apex_n[1]+bar_h+5.5)
    y_bot=min(y_bot, H-4.5)
    y_top=y_bot-bar_h
    outer_n=[l_n.at(H),l_n.at(0),r_n.at(0),r_n.at(H),ri_n.at(H),
             sharp(ri_n.at(y_bot)),sharp(li_n.at(y_bot)),li_n.at(H)]
    hole_n=[apex_n,li_n.at(y_top),ri_n.at(y_top)]

    # --- Matari signature slanted A with diagonal crossbar to foot (ASLT = 100) ---
    slope=5/8*scale
    peak=choose(5,23.2,30.5)
    width_m=slope*(H-peak)+t*(1+hypot(1,slope))
    l_m=Edge(H*slope,-slope);r_m=Edge(width_m,0)
    li_m,ri_m=l_m.offset(t),r_m.offset(-t)
    apex_m=li_m.cross(ri_m)
    m=slope
    pen=.94*t*hypot(1,m)
    lf_m,rf_m=li_m.at(H),ri_m.at(H)
    join_m=meet(li_m,rf_m[0],H,m)
    inner_m=meet(li_m,rf_m[0],H-pen,m)
    right_m=meet(ri_m,rf_m[0],H-pen,m)
    # Use dup(rf_m) right after rf_m so contour point count and flags match
    # normal A identically for clean gvar interpolation across ASLT 0..100.
    outer_m=[l_m.at(H),l_m.at(0),r_m.at(0),r_m.at(H),rf_m,dup(rf_m),sharp(join_m),lf_m]
    hole_m=[apex_m,inner_m,right_m]

    yield 'A',width_n,outer_n,hole_n
    yield 'A.norm',width_n,outer_n,hole_n
    yield 'A.mark',width_m,outer_m,hole_m
    for letter,width,points in anchored(t,choose,scale,block,ink):
        yield letter,width,points,None

def anchored(t,choose,scale,block=0,ink=0):
    # Solve the two sides of a V with true Edge offsets and optical diagonal compensation.
    tv=t*(.99-.05*ink)
    width=max(choose(79,87,98)*scale, 2.30*tv+12)
    land=min((1.02-.04*ink+.22*block)*tv, width-1.85*tv)
    mean=(width-land)/(2*H)
    left=Edge(0,mean)
    right=Edge(width,-mean)
    i,j=left.offset(tv),right.offset(-tv)
    yield 'V',width,[left.at(0),i.at(0),sharp(i.cross(j)),j.at(0),
                     right.at(0),right.at(H),left.at(H)]

    # W uses true parallel Edge offsets with optically thinned inner strokes and
    # a slightly narrower central peak so bold counters stay open like GSF.
    tw_out=t*(.99-.04*ink)
    tw_in=t*(.95-.13*ink)
    width=max(choose(121,130,143)*scale, 2.15*tw_out+2.15*tw_in+16)
    m=width/2
    land=min((1.00-.04*ink+.18*block)*tw_out, (width-2.15*tw_out-1.75*tw_in)/3)
    peak=min((.92-.12*ink+.14*block)*tw_in, land)
    s=(m-peak/2-land+tw_in)/(2*H)
    for _ in range(9):
        s=(m-peak/2-land+tw_in*hypot(1,s))/(2*H)
    left=Edge(0,s);li=left.offset(tw_out)
    mid_l=Edge(m-peak/2,-s);mid_r=mid_l.offset(tw_in)
    mid_r2=Edge(m+peak/2,s);mid_l2=mid_r2.offset(-tw_in)
    right=Edge(width,-s);ri=right.offset(-tw_out)
    yield 'W',width,[left.at(0),li.at(0),sharp(li.cross(mid_l)),mid_l.at(0),
        mid_r2.at(0),sharp(mid_r2.cross(ri)),ri.at(0),right.at(0),
        right.at(H),mid_l2.at(H),sharp(mid_r.cross(mid_l2)),mid_r.at(H),left.at(H)]

    # Center both diagonals on a single crossing with optical diagonal weight.
    tx=t*(.98-.055*ink)
    width=max(choose(76,85,96)*scale, 2.30*tx+12)
    def slash(span,sign):
        # span = H*s + tx*hypot(1,s). Positive root after squaring.
        s=(span*H-tx*sqrt(H*H+span*span-tx*tx))/(H*H-tx*tx)
        return Edge((span-sign*s*H)/2,sign*s)
    f=slash(width,1)
    b=slash(width,-1)
    fl,fr=f.offset(-tx/2),f.offset(tx/2)
    bl,br=b.offset(-tx/2),b.offset(tx/2)
    yield 'X',width,[fl.at(0),fr.at(0),sharp(fr.cross(bl)),bl.at(0),br.at(0),
        sharp(fr.cross(br)),fr.at(H),fl.at(H),sharp(fl.cross(br)),br.at(H),
        bl.at(H),sharp(fl.cross(bl))]

    # Narrower fork, drawn about the stem axis with optical diagonal arms.
    ty=t*(.97-.045*ink)
    width=max(choose(73,82,93)*scale, 2.25*ty+12)
    axis=width/2
    fork=choose(52,57,60)
    pitch=(axis-t/2)/fork
    left=Edge(0,pitch)
    right=Edge(width,-pitch)
    i,j=left.offset(ty),right.offset(-ty)
    yield 'Y',width,[left.at(0),i.at(0),sharp(i.cross(j)),j.at(0),right.at(0),
        sharp(right.at(fork)),(axis+t/2,H),(axis-t/2,H),sharp(left.at(fork))]

