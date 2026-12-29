"""Lining figures. Work at final width, in cap units (positive y down)."""
from math import hypot
from copy import deepcopy
from lower import counter
from symbols import name

def figures(start,finish,poly,path,choose,t,h,r,z,scale,opening,dv,dh,ink,g,square_opening,block):
    def span(*widths):return choose(*widths)*scale
    def begin(c,w):start(name(c),w)
    def end(c):finish(name(c))
    def rotate(points):
        return [tuple((w if i%2==0 else 100)-x for i,x in enumerate(point)) for point in points]
    soft=r/(.46*t)
    # Multiple-storey bowls need relief at the waist. Share the same
    # inner curvature response as o, but give the tighter corners more air.
    waist=h*(.987-.10*ink)
    bowl=(opening+.11*(1-opening))*(1-.22*block*(1-.45*max(scale-1.2,0)*(1-ink)))
    u=t*(1.045-.045*ink)
    def lip(x,y,dx,dy,rad):
        # horizontal free end of a curved stem, with tangent corners
        return [(x,y+dy*rad),(x,y,x+rad,y),(x+dx-rad,y),(x+dx,y,x+dx,y+dy*rad)]
    # 0 has O's crown and counter, with more vertical side to separate O0.
    w=span(73,78,86);m=w/2
    begin('0',w)
    k=.604;ry=50+z
    path((0,50),(0,50-ry*k,m*(1-k),-z,m,-z),(m*(1+k),-z,w,50-ry*k,w,50),
         (w,50+ry*k,m*(1+k),100+z,m,100+z),(m*(1-k),100+z,0,50+ry*k,0,50))
    counter(path,dv,dh-z,w-dv,100+z-dh,square_opening*.93)
    end('0')
    # 1 ends on the same upright as I. The flag has parallel edges,
    # so changing its reach cannot turn it into a hairline.
    flag=span(21,25,27);rise=choose(22,21,19)
    beam=.93*t*hypot(1,rise/flag)
    begin('1',flag+t)
    poly((0,rise),(flag,0),(flag+t,0),(flag+t,100),(flag,100),(flag,beam,0),(0,rise+beam))
    end('1')
    # 2. The arc hands off to parallel diagonals at two tangent points.
    w=span(59,65,74);m=w*.5
    begin('2',w)
    bar=h*.992
    slope=.765/scale
    x=t*.97*hypot(1,1/slope);y=100-bar
    turn=choose(29,28,27)
    outer=w-.17*w;inner=w-u-.13*w
    yo=y-slope*(outer-x);yi=y-slope*inner
    cap=min(.88*r,.56*(turn+z-bar));rad=.46*soft*bar
    path((0,turn-cap),(0,(turn-cap)*.32,m*.37,-z,m,-z),
         (m+.64*(w-m),-z,w,turn*.34,w,turn),
         (w,turn+.52*(yo-turn),outer+.09*w,yo-slope*.09*w,outer,yo),
         (x,y),(w-rad,y),(w,y,w,y+rad),(w,100-rad),(w,100,w-rad,100),
         (rad,100),(0,100,0,100-rad),(0,y),
         (inner,yi),(inner+.08*w,yi-slope*.08*w,w-u,turn+.38*(yi-turn),w-u,turn),
         (w-u,turn-(turn+z-bar)*.67,m+.64*(m-u),bar-z,m,bar-z),
         (m-.66*(m-u),bar-z,u,bar-z+.35*(turn-cap-bar+z),u,turn-cap),
         (u,turn,u-cap,turn),(cap,turn),(0,turn,0,turn-cap))
    end('2')
    # 3 and 8 share B's shoulder levels and an optically raised waist.
    w=span(61,67,76);m=w*.49
    band=waist;axis=48.5
    j=axis-band/2;k=axis+band/2
    top=band-z;bottom=100+z-band;inset=w*.032
    head=min(.43*band*soft,m*.28)
    y0=26;y1=73
    tip=min(r*.83,.54*(y0-top));toe=min(r*.83,.55*(bottom-y1))
    x=w-inset
    begin('3',w)
    path((inset,y0-tip),(inset,9,m*.4,-z,m,-z),
         (m+.66*(x-m),-z,x,8,x,25),(x,37,w*.9,43,w*.79,47),
         (w*.93,51,w,59,w,y1),(w,91,w*.81,100+z,m,100+z),
         (m*.36,100+z,0,91,0,y1+toe),*lip(0,y1,u,1,toe)[1:],
         (u,bottom-.34*(bottom-y1-toe),m-.63*(m-u),bottom,m,bottom),
         (m+.67*(w-u-m),bottom,w-u,y1+.61*(bottom-y1),w-u,y1),
         (w-u,k+.33*(y1-k),m+.6*(w-u-m),k,m,k),
         (m*.66+head,k),(m*.66,k,m*.66,k-head),(m*.66,j+head),(m*.66,j,m*.66+head,j),(m,j),
         (m+.66*(x-u-m),j,x-u,y0+.63*(j-y0),x-u,y0),
         (x-u,top+.32*(y0-top),m+.6*(x-u-m),top,m,top),
         (m-.65*(m-u-inset),top,inset+u,top+.37*(y0-tip-top),inset+u,y0-tip),
         (inset+u,y0,inset+u-tip,y0),(inset+tip,y0),(inset,y0,inset,y0-tip))
    end('3')
    # 4 reuses the sloping left wall and plumb right stem of A.
    w=max(span(68,75,84),2.90*t);ext=span(10,11,12);x=w-ext
    y=choose(69,60,56);b=h*.92
    roof=min(choose(5.2,21.5,27.5), 1.32*t)
    pitch=(x-roof)/y
    dx=.955*t*hypot(1,pitch);apex=(t+dx-roof)/pitch
    begin('4',w)
    poly((0,y),(x-roof,0),(x,0),(x,y,0),(w,y),(w,y+b),(x,y+b,0),
         (x,100),(x-t,100),(x-t,y+b,0),(0,y+b))
    path((x-t,apex),(dx,y),(x-t,y))
    end('4')
    # 5 has a straight E-like top over an open, rounded lower bowl.
    w=max(span(62,68,77),2.55*t);m=.50*w
    a=span(3,4,5);bar=waist
    shoulder=choose(33,32,31)
    join=shoulder+choose(9,5,4)
    bottom=100+z-bar
    toe=min(r*.84,.54*(bottom-72));rad=.455*bar*soft
    begin('5',w)
    path((a,rad),(a,0,a+rad,0),(w-2-rad,0),(w-2,0,w-2,rad),
         (w-2,bar-rad),(w-2,bar,w-2-rad,bar),(a+t,bar),(a+t,join),
         (a+t+.29*(m-a-t),shoulder+1,m-.45*(m-a-t),shoulder,m,shoulder),
         (w*.82,shoulder,w,45,w,66),(w,87,w*.82,100+z,m,100+z),
         (m*.35,100+z,0,90,0,72+toe),*lip(0,72,u,1,toe)[1:],
         (u,bottom-.36*(bottom-72-toe),m-.65*(m-u),bottom,m,bottom),
         (m+.63*(w-u-m),bottom,w-u,66+.62*(bottom-66),w-u,66),
         (w-u,66-.64*(66-shoulder-bar),m+.65*(w-u-m),shoulder+bar,m,shoulder+bar),
         (m-.43*(m-a-t),shoulder+bar,a+t+.28*(m-a-t),join+bar-2,a+t,join+bar),
         (a+rad,join+bar),(a,join+bar,a,join+bar-rad))
    end('5')
    # For 6, find the support line tangent to a rounded square. Its inner
    # parallel meets the upper arc exactly one normal stroke away. Rotate for 9.
    w=span(65,71,79);m=w/2
    axis=66;ry=100+z-axis;ratio=.52*scale
    k=.552285+.224*block
    def point(s):
        u=1-s
        return m*s*s*(s+3*u*(1-k)),axis-ry*s*(3*u*u*k+3*u*s+s*s)
    def tangent(s):
        u=1-s
        return (3*m*s*(2*u*(1-k)+s*k),-3*ry*u*(u*k+2*s*(1-k)))
    def root(f):
        a,b=0.,1.
        for _ in range(30):
            mid=(a+b)/2
            if f(mid)<0:a=mid
            else:b=mid
        return (a+b)/2
    def project(v):return v[0]+ratio*v[1]
    lo=root(lambda s:project(tangent(s)))
    p=project(point(lo));norm=hypot(1,ratio);edge=t*.985*norm
    def right_point(s):
        x,y=point(1-s)
        return w-x,y
    def top(s):return point(s) if s<=1 else right_point(s-1)
    # Keep identical point counts as the inner landing crosses the crown.
    hi=lo+(2-lo)*root(lambda s:project(top(lo+(2-lo)*s))-p-edge)
    x,y=top(hi)
    rad=r*.88;left=rad*(norm-ratio);right=rad*(norm+ratio)
    seq=[(p-ratio*left/norm,left/norm),(p,0,p+left,0),
         (p+edge-right,0),(p+edge,0,p+edge-ratio*right/norm,right/norm),(x,y)]
    # Subdivide the top at the change of quadrant. A zero-length first
    # segment is intentional for compatible interpolation.
    a=min(1,hi);x0,y0=point(a);dx,dy=tangent(a);f=(1-a)/3
    if hi<=1:seq.append((x0+f*dx,y0+f*dy,m-(1-a)*k*m,axis-ry,m,axis-ry))
    else:seq.append((x,y,x,y,x,y))
    a=min(1,2-hi);x0,y0=point(a);dx,dy=tangent(a)
    seq.extend([(w-x0+a*dx/3,y0-a*dy/3,w,axis-a*k*ry,w,axis),
                (w,axis+k*ry,m+k*m,axis+ry,m,axis+ry),
                (m-k*m,axis+ry,0,axis+k*ry,0,axis)])
    x0,y0=point(lo);dx,dy=tangent(lo)
    seq.append((0,axis-lo*k*ry,x0-lo*dx/3,y0-lo*dy/3,x0,y0))
    for c in '69':
        begin(c,w);path(*(seq if c=='6' else rotate(seq)),shape=False)
        center=axis if c=='6' else 100-axis
        height=ry-dh*.977
        counter(path,dv,center-height,w-dv,center+height,bowl)
        end(c)
    # 7 is a horizontal cap and a single beam, calibrated to match GSF width.
    w=span(60,67,77);s=.52*scale;land=.985*t*hypot(1,s)
    b=h*.975;foot=w-s*(100-b)
    begin('7',w)
    poly((0,0),(w,0),(w,b),(foot,100),(foot-land,100),(w-land,b,0),(0,b))
    end('7')
    w=span(63,70,79);m=w/2
    axis=48.75;inset=w*.036
    waist_x=m+(.46+.21*ink)*m
    seq=[(m,-z),(w*.815,-z,w-inset,8,w-inset,25),
         (w-inset,36,w*.89,44,waist_x,axis),
         (w*.916,53,w,61,w,73),(w,91,w*.816,100+z,m,100+z)]
    begin('8',w)
    path(*seq,*[(w-q[2],q[3],w-q[0],q[1],w-p[-2],p[-1]) for p,q in reversed(list(zip(seq,seq[1:])))])
    # Compensate the two smaller apertures separately from the single 0.
    counter(path,u+inset,band-z,w-u-inset,axis-.49*band,bowl)
    counter(path,u,axis+.49*band,w-u,100+z-band,bowl)
    end('8')
    # The default has proportional advances. Center the same outlines
    # in equal cells for tabular figures, including variable widths.
    cell=max(g[name(c)][1] for c in '0123456789')
    for c in '0123456789':
        key=name(c);orig,adv=g[key]
        # A one has most of its ink on the right. Center its stem optically.
        shift=round((cell-adv)/2-(5.7*scale*16 if c=='1' else 0))
        copy=deepcopy(orig);copy.coordinates.translate((shift,0))
        g[key+'.tab']=(copy,cell)
