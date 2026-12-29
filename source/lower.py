"""Optical masters in cap units, measured down from the x-height."""
from math import hypot, sqrt
from diagonals import Edge, offset

def counter(draw,x,y,X,Y,ratio):
    """A closed white shape with independent horizontal and vertical radii.
    Ratio = fraction of each inside semi-axis used for the corner."""
    a=(X-x)*ratio/2;b=(Y-y)*ratio/2;k=.552285
    draw((x,y+b),(x,Y-b),(x,Y-b+k*b,x+a-k*a,Y,x+a,Y),
         (X-a,Y),(X-a+k*a,Y,X,Y-b+k*b,X,Y-b),(X,y+b),
         (X,y+b-k*b,X-a+k*a,y,X-a,y),(x+a,y),
         (x+a-k*a,y,x,y+b-k*b,x,y+b),shape=False)

def lowercase(start,finish,path,poly,choose,t,h,soft,scale,text,opening,ink,block,round_opening):
    X=71.2+1.4*text
    top=100-X
    asc=-top
    desc=X+26.5
    mid=X*.50
    u=(.976-.016*ink)*t
    v=(1.025-.025*ink)*t
    b=h*(.99-.055*ink)
    cap=.45*u*soft
    z=choose(1.15,1.42,1.57)+.15*text
    def span(*seq):return choose(*seq)*scale
    def make(letter,width):
        start(letter,width)
    def draw(*seq,shape=True):
        path(*(tuple(value+top if i%2 else value for i,value in enumerate(item)) for item in seq),shape=shape)
    def polygon(points,rad=None):
        if rad is None:rad=cap
        poly(*[(a[0],a[1]+top,*(a[2:] or (rad,1))) for a in points])
    def reflect(seq,w,horizontal=False,vertical=False):
        out=[tuple((X-v if vertical else v) if i%2 else (w-v if horizontal else v) for i,v in enumerate(item)) for item in seq]
        if horizontal!=vertical:
            return [out[-1][-2:]]+[(q[2:4]+q[:2] if len(q)==6 else q[:-2])+p[-2:] for p,q in reversed(list(zip(out,out[1:])))]
        return out
    def terminal(x,y,width,up=False,rad=None,side=None):
        radius=cap if rad is None else rad
        # At a bowl, shorten only the corner facing the join. The free
        # side of the same stem can still reach the full terminal radius.
        a,b=side if side else (radius,radius)
        if up:return [(x,y+a),(x,y,x+a,y),(x+width-b,y),(x+width,y,x+width,y+b)]
        return [(x+width,y-b),(x+width,y,x+width-b,y),(x+a,y),(x,y,x,y-a)]
    def tip_end(x,y,height,sign=1):
        # Curved free ends on a horizontal stroke. sign selects direction.
        q=height*.41*soft
        return [(x-sign*q,y),(x,y,x,y+sign*q),(x,y+sign*(height-q)),(x,y+sign*height,x-sign*q,y+sign*height)]
    def oval(w):
        m=w/2;k=.562
        s=mid+z
        return [(0,mid),(0,mid-s*k,m*(1-k),-z,m,-z),
                (m*(1+k),-z,w,mid-k*s,w,mid),(w,mid+k*s,m*(1+k),X+z,m,X+z),
                (m*(1-k),X+z,0,mid+k*s,0,mid)]
    ow=span(70,74,80)
    inset=ink*(1.04-.58*soft)
    side=v+inset;bar=b+inset
    make('o',ow);draw(*oval(ow))
    counter(draw,side,bar-z,ow-side,X+z-bar,opening)
    finish('o')

    # n controls the arch family. Start the join below the overshoot and
    # narrow its tangent region so two intersecting strokes do not clot.
    nw=span(58,64,73)
    def arch(w,left):
        m=w*.565
        y=mid*(.88-.10*block*min(1,scale))
        join=choose(13,9,7.5)+text
        return [(left,join),(left+(m-left)*.38,join*.17,m-(m-left)*.45,-z,m,-z),
                (m+.66*(w-m),-z,w,y-.64*(y+z),w,y)]
    def inside(w,left,right):
        center=(w+left-right)*.5+.025*w
        crown=b-z
        return [(w-right,mid*.94),(w-right,crown+.35*(mid*.94-crown),center+.69*(w-right-center),crown,center,crown),
                (center-.62*(center-left),crown,left,crown+.42*(mid-crown),left,mid)]
    for letter in 'nhu':
        w=nw;make(letter,w)
        high=asc if letter=='h' else 0
        seq=terminal(0,high,u,True)+arch(w,u)+terminal(w-u,X,u)+inside(w,u,u)+terminal(0,X,u)
        draw(*(reflect(seq,w,True,True) if letter=='u' else seq));finish(letter)
    w=span(98,109,125);a=.965*u;half=(w+a)/2;step=half-a
    def shift(seq,x):return [tuple(value+(x if i%2==0 else 0) for i,value in enumerate(p)) for p in seq]
    make('m',w)
    first=arch(half,a);peak=first[1][-2:]
    # Central join has a separate crown. Two abutting copies of n would
    # leave a full extra upright and two dark corners.
    joinx=half-a*.21
    draw(*terminal(0,0,a,True),*first[:2],
         (peak[0]+.48*(half-peak[0]),-z,joinx-.13*(half-peak[0]),4,joinx,choose(15,12,10)),
         (joinx+.28*(w-joinx),2,step+peak[0]-.39*(step+peak[0]-joinx),-z,step+peak[0],-z),
         *shift(first[2:],step),*terminal(w-a,X,a),
         *shift(inside(half,a,a),step),*terminal(step,X,a),*inside(half,a,a),*terminal(0,X,a))
    finish('m')

    # Related bowls use a plumb stem and a continuous outside arc. The
    # near side only reaches the stem once, with no added spur.
    w=span(67,73,80);m=w*.54
    # Reduce the notch where a round bowl meets a straight stem.
    # Reserve enough room for the stem cap to turn before that notch.
    join=choose(13,5,4)*min(1,scale)
    turn=min(cap,join*.89)
    stem_opening=round_opening+.34*(1-round_opening)-(round_opening-opening)*(.32+.29*ink)
    k=.575;reach=X/2+z
    for letter in 'bpdq':
        reverse=letter in 'dq'
        upper=asc if letter in 'bd' else 0
        bottom=X if letter in 'bd' else desc
        seq=terminal(0,upper,u,True,side=(cap,turn) if upper==0 else None)+[(u,join),(u+.31*(m-u),.27*join,m-.49*(m-u),-z,m,-z),
             (m+k*(w-m),-z,w,mid-reach*k,w,mid),(w,mid+reach*k,m+k*(w-m),X+z,m,X+z),
             (m-.49*(m-u),X+z,u+.31*(m-u),X-.27*join,u,X-join)]+terminal(0,bottom,u,side=(cap,turn) if bottom==X else None)
        make(letter,w);draw(*reflect(seq,w,reverse))
        lo=u*1.01
        counter(draw,side if reverse else lo,bar-z,w-lo if reverse else w-side,X+z-bar,stem_opening)
        finish(letter)
    # Reserve depth for the open tail of the single-storey g.
    make('g',w);cut=X-5-ink*1.7;cy=cut/2;lower=desc+1
    thick=min(.87*b,15.2);tip=choose(2,3,4);lip=min(.7*cap,.6*(21-thick))
    draw(*terminal(w-u,0,u,True,side=(turn,cap)),(w,X-2),(w,X+17,w*.81,lower,w*.48,lower),
         (w*.21,lower,tip,lower-.34*(21-lip),tip,X+7+lip),*terminal(tip,X+7,u,True,lip)[1:],
         (tip+u,X+7+lip+.66*(21-thick-lip),tip+u+.42*(w*.48-tip-u),lower-thick,w*.48,lower-thick),
         (w*.48+.6*(w-u-w*.48),lower-thick,w-u,X+6,w-u,X-3),
         (w-u,cut-join),(w-u-.33*(m-u),cut-.23*join,w-m+.5*(m-u),cut+z,w-m,cut+z),
         ((w-m)*(1-k),cut+z,0,cy+k*(cy+z),0,cy),(0,cy-k*(cy+z),(w-m)*(1-k),-z,w-m,-z),
         (w-m+.5*(m-u),-z,w-u-.33*(m-u),join*.23,w-u,join))
    counter(draw,side,bar-z,w-u*1.01,cut+z-bar,stem_opening);finish('g')

    # Open forms. At text sizes both terminals retract to open the aperture.
    w=ow*.953;m=w*.522
    low=X*(.308-.028*text)+.28*bar;high=X-low
    f=min(cap*.76,.67*(low-bar+z));end=w-v
    make('c',w)
    draw((w,low-f),(w,low,w-f,low),(end+f,low),(end,low,end,low-f),
         (end,bar-z+.35*(low-f-bar+z),m+.54*(end-m),bar-z,m,bar-z),
         (m-.64*(m-side),bar-z,side,mid-.62*(mid+z-bar),side,mid),
         (side,mid+.62*(mid+z-bar),m-.64*(m-side),X+z-bar,m,X+z-bar),
         (m+.54*(end-m),X+z-bar,end,X+z-bar-.35*(low-f-bar+z),end,high+f),
         (end,high,end+f,high),(w-f,high),(w,high,w,high+f),
         (w,X+z-.4*(low-f+z),w*.77,X+z,m,X+z),(m*.4,X+z,0,mid+reach*.58,0,mid),
         (0,mid-reach*.58,m*.4,-z,m,-z),(w*.77,-z,w,-z+.4*(low-f+z),w,low-f))
    finish('c')
    w=ow*.982;m=w*.505;cross=X*(.523-.051*ink);beam=b*(.974-.14*ink)
    y=cross+beam/2
    topbar=min(b*(.985-.105*ink),.275*X+z)
    make('e',w)
    ev=v-min(2,.20*v)
    lip=max(0,min(.73*cap,.46*ev,.55*(X*.286+z-topbar)))
    ex=w-v+(v-ev)/2;er=ex+ev
    draw((side,y),(side+.66, y+.62*(X+z-topbar-y),m-.65*(m-side),X+z-topbar,m,X+z-topbar),
         (m+.49*(w-v-m),X+z-topbar,ex,X+z-topbar-.38*(X*.286+z-topbar-lip),ex,X*.714+lip),
         *terminal(ex,X*.714,ev,True,lip)[1:],(er,X+z-.38*(X*.286+z-lip),w*.76,X+z,m,X+z),
         (m*.398,X+z,0,mid+reach*.575,0,mid),
         (0,mid-reach*.58,.411*m,-z,m,-z),(m+(w-m)*.63,-z,w,mid-.54*reach,w,mid+1),(w,y))
    y=cross-beam/2
    draw((side,y),(w-side,y),(w-side-.6,y-.64*(y+z-topbar),m+(w-side-m)*.57,topbar-z,m,topbar-z),
         (m-.60*(m-side),topbar-z,side+1,y-.68*(y+z-topbar),side,y))
    finish('e')

    # The a's upper arc sits over the shelf of a separate lower bowl.
    w=span(58,64,73);m=w*.505
    a=(.967-.17*ink**2+.16*max(1-scale,0)*ink)*b;outer=w-u
    a_top=min(a,X*.278+z)
    shelf=X*(.426-.048*ink)
    y=shelf+a;foot=X+z-a;lo=(y+foot)/2
    join_a=join*(1-ink**3)+min(join,max(0,a-.57*t-z))*(ink**3)
    make('a',w)
    lip=max(0,min(cap*.7,(X*.282-a_top+z)*.76))
    draw(*terminal(3,X*.282,u,False,lip),(5,5,w*.25,-z,m,-z),(w*.84,-z,w,9,w,X*.37),
         *terminal(w-u,X,u,side=(min(turn,join_a*.89),cap)),(outer,X-join_a),
         (outer-5,X-2,w*.55,X+z,w*.4,X+z),
         (w*.14,X+z,0,X*.9,0,X*.72),
         (0,X*.535,w*.153,shelf,w*.486,shelf),(outer,shelf),(outer,X*.365),
         (outer,X*.365-(X*.365-a_top+z)*.65,m+(outer-m)*.65,a_top-z,m,a_top-z),
         (m-.59*(m-u),a_top-z,3+u,X*.282-lip-(X*.282-a_top+z-lip)*.59,3+u,X*.282-lip))
    draw((outer,y),(w*.48,y),(u+.39*(w*.48-u),y,u,y+.38*(lo-y),u,lo),
         (u,lo+.68*(foot-lo),w*.314,foot,w*.431,foot),
         (w*.431+.45*(outer-w*.431),foot,outer,foot-.68*(foot-y),outer,y))
    finish('a')
    # Right shoulder, ascenders and descenders. Dot and foot distinguish
    # lowercase i and l from lining I and the numeral one.
    w=span(37,42,49)
    make('r',w)
    draw(*terminal(0,0,u,True),(u,choose(17,13,11)),(u+5,3,w*.71,-z,w-b*.41*soft,-z),*tip_end(w,-z,b)[1:],
         (u+.38*(w-u),b-z,u,mid-.33*(mid-b),u,mid+2),*terminal(0,X,u))
    finish('r')
    dot=min(choose(9,18.2,22.5),top-7.75)
    for letter in 'ij':
        a=0 if letter=='i' else max(12,.58*u)
        cell_w=max(dot,u)
        x=a+(cell_w-u)/2
        dx_dot=a+(cell_w-dot)/2
        make(letter,a+cell_w)
        polygon([(dx_dot,asc+.5),(dx_dot+dot,asc+.5),(dx_dot+dot,asc+.5+dot),(dx_dot,asc+.5+dot)],dot*(.16+soft*.33)*(1-.72*block))
        if letter=='i':polygon([(x,0),(x+u,0),(x+u,X),(x,X)])
        else:
            draw(*terminal(x,0,u,True),(x+u,X+4),(x+u,X+22,x+u-6,desc,b*.41*soft,desc),
                 *tip_end(0,desc,b,-1)[1:],(x,desc-b,x,min(desc-b,X+9),x,min(desc-b,X+2)))
        finish(letter)
    # Straight geometric lowercase l matching Google Sans Flex silhouette.
    make('l',u);polygon([(0,asc),(u,asc),(u,X),(0,X)]);finish('l')
    x=span(10,11,12);w=x+u+span(11,13,15);high=-19
    make('t',w)
    arm=[(x+u,0),*tip_end(w,0,b),(x+u,b)]
    other=[(x,b),*tip_end(0,b,b,-1),(x,0)]
    yy=X-b-10
    draw(*terminal(x,high,u,True),*arm,(x+u,yy),(x+u,X-b-2,x+u+2,X-b,w-b*.41*soft,X-b),
         *tip_end(w,X-b,b)[1:],(x+.3*(w-x),X,x,X-6,x,yy),*other)
    finish('t')
    x=span(10,11,11);w=x+u+span(16,17,19)
    make('f',w)
    draw((x,0),(x,-3),(x,-top+4,x+.4*(w-x),asc,w-b*.41*soft,asc),
         *tip_end(w,asc,b)[1:],(x+u+3,asc+b,x+u,asc+b+2,x+u,-3),
         (x+u,0),*tip_end(w,0,b),(x+u,b),*terminal(x,X,u),(x,b),*tip_end(0,b,b,-1))
    finish('f')
    # The diagonal family uses true parallel Edge offsets and optical diagonal thinning.
    uv=u*(.985-.055*ink)
    width=max(span(64,71,80), 2.30*uv+10)
    land=min((1.02-.04*ink+.20*block)*uv, width-1.85*uv)
    sl=(width-land)/(2*X)
    l_e=Edge(0,sl);r_e=Edge(width,-sl)
    li_e,ri_e=l_e.offset(uv),r_e.offset(-uv)
    make('v',width)
    polygon([l_e.at(0),li_e.at(0),(*li_e.cross(ri_e),0),ri_e.at(0),r_e.at(0),r_e.at(X),l_e.at(X)])
    finish('v')
    # Lowercase w: true Edge offsets on all four strokes with optically thinned inner legs
    # and a narrower central peak so bold weights keep four open strokes instead of clogging.
    uw_out=u*(.97-.045*ink)
    uw_in=u*(.91-.16*ink)
    width=max(span(98,109,121), 2.15*uw_out+2.15*uw_in+14)
    m=width/2
    foot=min((1.00-.04*ink+.16*block)*uw_out, (width-2.15*uw_out-1.75*uw_in)/3)
    peak=min((.88-.14*ink+.12*block)*uw_in, foot)
    sl=(m-peak/2-foot+uw_in)/(2*X)
    for _ in range(9):
        sl=(m-peak/2-foot+uw_in*hypot(1,sl))/(2*X)
    wl=Edge(0,sl);wli=wl.offset(uw_out)
    wml=Edge(m-peak/2,-sl);wmr=wml.offset(uw_in)
    wmr2=Edge(m+peak/2,sl);wml2=wmr2.offset(-uw_in)
    wr=Edge(width,-sl);wri=wr.offset(-uw_out)
    make('w',width)
    polygon([wl.at(0),wli.at(0),(*wli.cross(wml),0),wml.at(0),wmr2.at(0),
             (*wmr2.cross(wri),0),wri.at(0),wr.at(0),wr.at(X),wml2.at(X),
             (*wmr.cross(wml2),0),wmr.at(X),wl.at(X)])
    finish('w')
    # Lowercase x: true centered Edge offsets (matching uppercase X).
    ux=u*(.96-.055*ink)
    w=max(span(60,68,79), 2.30*ux+10)
    def xslash(span_w,sign):
        s=(span_w*X-ux*sqrt(X*X+span_w*span_w-ux*ux))/(X*X-ux*ux)
        return Edge((span_w-sign*s*X)/2,sign*s)
    xf=xslash(w,1);xb=xslash(w,-1)
    xfl,xfr=xf.offset(-ux/2),xf.offset(ux/2)
    xbl,xbr=xb.offset(-ux/2),xb.offset(ux/2)
    make('x',w)
    polygon([xfl.at(0),xfr.at(0),(*xfr.cross(xbl),0),xbl.at(0),xbr.at(0),(*xfr.cross(xbr),0),
             xfr.at(X),xfl.at(X),(*xfl.cross(xbr),0),xbr.at(X),xbl.at(X),(*xfl.cross(xbl),0)])
    finish('x')
    w=span(54,60,69);bar=.96*b;d=offset(w,X-2*bar,.97*u)
    make('z',w)
    polygon([(0,0),(w,0),(w,bar),(d,X-bar,0),(w,X-bar),(w,X),(0,X),(0,X-bar),(w-d,bar,0),(0,bar)])
    finish('z')
    w=max(span(58,65,74),2.42*u)
    make('k',w)
    # Intersect both pairs of parallel beams. Keep the lower fork
    # above the foot even in the heaviest condensed drawing.
    d=1.14*u
    for _ in range(8):
        up=max((w-u-d)/(.54*X),(w-u)/(.81*X))
        d=.94*u*hypot(1,up)
    down=.89*up
    d2=.98*u*hypot(1,down)
    fork=down*X/(up+down)
    elbow=(down*X+d2)/(up+down)
    polygon([(0,asc),(u,asc),(u,(w-u-d)/up,0),(w-d,0),(w,0),(w-up*fork,fork,0),
             (w,X),(w-d2,X),(w-up*elbow,elbow,0),(u,(w-u)/up,0),(u,X),(0,X)])
    finish('k')
    # Lowercase y: true Edge offsets on the upper arms with optical diagonal thinning.
    uy=u*(.98-.045*ink)
    w=max(span(63,71,80), 2.30*uy+10)
    s=.4
    for _ in range(8):
        a=uy*hypot(1,s)
        s=(w-a)/(2*X)
    yl=Edge(0,s);yr=Edge(w,-s)
    yli,yri=yl.offset(uy),yr.offset(-uy)
    left=s*X;right=left+a
    _,fork=yli.cross(yri)
    make('y',w)
    sharp=cap*.85
    def arm(x,direction):
        advance=s*sharp*direction
        length=sharp*hypot(1,s)
        return [(x+advance,sharp),(x,0,x+length+direction*s*sharp,0),
                (x+a-length+direction*s*sharp,0),(x+a,0,x+a+advance,sharp)]
    draw(*arm(0,1),(w/2,fork),*arm(w-a,-1),(right,X),
         (right-s*18,desc-9,right*.58,desc,4+b*.41*soft,desc),*tip_end(4,desc,b,-1)[1:],
         (left*.76,desc-b,left-s*(27-b)*.56,X+(27-b)*.56,left,X))
    finish('y')
    w=span(54,60,69);m=w/2;d=min(b*(1.02-.055*ink),.295*X+z);delta=.555*d
    a=.975*u
    lip=max(0,min(cap*.72,(.31*X+z-d)*.61))
    upper=[(0,.69*X+lip),(0,.69*X,lip,.69*X),(a-lip,.69*X),(a,.69*X,a,.69*X+lip),
         (a,.69*X+lip+.65*(.31*X+z-d-lip),m-.62*(m-a),X+z-d,m,X+z-d),
         (m+.67*(m-a),X+z-d,w-a,X*.78,w-a,X*.722),
         (w-a,X*.59,m+.56*(m-a),mid+delta+.11*(m-a),m,mid+delta),
         (m*.45,mid+delta-.13*m,.8,X*.45,.8,X*.27),
         (.8,X*.1,m*.49,-z,m,-z),(m*1.55,-z,w-1,.1*X,w,.31*X-lip)]
    make('s',w)
    draw(*upper,*(tuple((w if i%2==0 else X)-x for i,x in enumerate(pt)) for pt in upper[1:]))
    finish('s')
