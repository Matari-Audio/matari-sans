"""All measurements in 100-unit cap coordinates, with y increasing downwards."""
from math import sqrt, hypot
from diagonals import diagonals, Edge, offset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

# Apply the same turn to every cubic. Tight junctions need less travel.
shoulders={**dict.fromkeys('OoQ',.75),'O.afterK':.75,'zero':.74,
           'D':.72,'U':.72,'C':.70,'G':.66,'P':.66,'J':.66,'S':.66,'R':.62,'R.join':.62,'B':.58,
           **dict.fromkeys('bdpq',.60),'g':.52,**dict.fromkeys('nhu',.64),
           'm':.30,'c':.62,'e':.52,'a':.44,'s':.60,'dollar':.62,
           'two':.50,'three':.52,'five':.54,'eight':.48,'question':.52,
           **dict.fromkeys('frtljy',.58)}

def square_turn(p,a,b,q,mix):
    # Move handles along the existing tangents. Keep inflections and
    # near-parallel strokes (e.g. the spine of S) out of this operation.
    u,v=a-p,b-q
    cross=(u.conjugate()*v).imag
    if abs(cross)<1e-7:return a,b
    d=q-p
    m=(d.conjugate()*v).imag/cross
    n=(d.conjugate()*u).imag/cross
    if min(m,n)<1 or max(m,n)>5:return a,b
    sin=abs(cross)/(abs(u)*abs(v))
    # Acute sweeps get less extension. Never pass the tangent intersection.
    factor=mix*sin**3
    return a+factor*(m-1)*u,b+factor*(n-1)*v

weights=(100,400,650,1000)
def metric(w,a,b,c):
    if w<=650:return a+(b-a)*(w-100)/550
    return b+(c-b)*(w-650)/350
def pick4(w,a,b,c,d):
    if w<=400:return a+(b-a)*(w-100)/300
    if w<=650:return b+(c-b)*(w-400)/250
    return c+(d-c)*(w-650)/350
def letters(weight=400,wdth=100,rond=0,opsz=16,square=0):
    # All units are hundredths of a cap. Text masters have slightly taller
    # lowercase, gentler side space and reinforced light strokes at small sizes.
    text=(72-opsz)/56
    w=weight+text*max(0,480-weight)*.045
    soft=rond/100
    def choose(*seq):return metric(w,*seq)
    # Match Google Sans Flex's crisp Regular (0.085 em at 400), true Hairline at 100,
    # punchy Bold at 650, and poster Ultra-Black at 1000.
    t0=pick4(w,2.5,11.65,20.2,29.8)
    h0=pick4(w,2.4,11.0,19.0,26.6)
    v0=pick4(w,2.65,12.2,21.2,30.8)
    ink0=min(1,max(0,(t0-2.5)/21))
    # Extreme horizontal range (wdth 35..200) with optical vertical-stem compression
    # below 100 (keeping heavy condensed counters open) and slight reinforcement above 100.
    narrow=max(0,(100-wdth)/65)
    wide=max(0,(wdth-100)/100)
    t=t0*(1-narrow*(.18+.16*ink0)+wide*.08*ink0)
    v=v0*(1-narrow*(.18+.16*ink0)+wide*.08*ink0)
    h=h0*(1-narrow*(.10+.08*ink0)+wide*.04*ink0)
    if wdth<=100:
        scale=1-narrow*choose(.56,.43,.34)
    else:
        scale=1+wide*choose(.90,.80,.72)
    pitch=.625*scale
    # Keep the diagonal walls of small, light bowls substantial. The
    # opening takes its own corner radius rather than inheriting the outside.
    block=(square/100)*(1-.13*text)*(1-.18*soft)
    ink=min(1,max(0,(t-2.5)/21))
    d=t*hypot(1,pitch)
    def span(*seq):return choose(*seq)*scale
    r=t*.46*soft
    z=choose(.75,1.5,1.85)
    g={}; widths={}
    pad=(choose(6.1,4.6,4.1)+1.3*text)*(scale**.45)
    def start(name,width,x=0):
        nonlocal pen,raw,current
        current=name
        widths[name]=width
        raw=TTGlyphPen(None,outputImpliedClosingLine=True)
        pen=TransformPen(raw,(16,0,0,-16,16*(pad-x),1600))
    def finish(name):
        adv=widths[name]+2*pad
        g[name]=(raw.glyph(),round(adv*16))
    def path(*pts,shape=True):
        # Each segment is a point, a quadratic, or a cubic split into six fixed quadratics.
        pen.moveTo(pts[0]); p=complex(*pts[0])
        for item in pts[1:]:
            q=complex(*item[-2:])
            if len(item)==2:pen.lineTo(item)
            elif len(item)==5:pen.qCurveTo(item[1:3],item[3:])
            elif len(item)==4:
                # Quarter-turns use two circular quadratics with a common tangent.
                b=complex(*item[:2]);a=p-b;c=q-b
                mid=b+(a+c)/(2+sqrt(2))
                t1=b+a*(2-sqrt(2));t2=b+c*(2-sqrt(2))
                pen.qCurveTo((t1.real,t1.imag),(mid.real,mid.imag))
                pen.qCurveTo((t2.real,t2.imag),(q.real,q.imag))
            else:
                a,b=complex(*item[:2]),complex(*item[2:4])
                if shape and block:
                    relief=shoulders.get(current,.26)
                    if current in ('B','R') and raw.endPts:relief*=.20+.73*ink
                    if current in ('n','h','u','m','r','a'):relief*=min(1,t/4.2)
                    # The returns on angled joins and split tails are
                    # explicitly fitted. Keep their original tangents.
                    aligned=(a.real==p.real and b.imag==q.imag) or (a.imag==p.imag and b.real==q.real)
                    if aligned or current not in shoulders or current in ('S','s','dollar','f','r','t','l','j','y'):
                        a,b=square_turn(p,a,b,q,block*relief)
                def curve(s):return (1-s)**3*p+3*s*(1-s)**2*a+3*s*s*(1-s)*b+s**3*q
                for i in range(6):
                    hi=curve((i+1)/6)
                    ctrl=2*curve((i+.5)/6)-(curve(i/6)+hi)/2
                    # Preserve horizontal and vertical tangents at joins.
                    # Midpoint fitting alone displaces the first/last
                    # handle, especially in a short, wide inner curve.
                    if i in (0,5):
                        end,handle=(p,a) if i==0 else (q,b)
                        ctrl=complex(end.real if handle.real==end.real else ctrl.real,
                                     end.imag if handle.imag==end.imag else ctrl.imag)
                    pen.qCurveTo((ctrl.real,ctrl.imag),(hi.real,hi.imag))
            p=q
        pen.closePath()
    def poly(*pts,hole=False,precise=False):
        if hole:pts=tuple(reversed(pts))
        # Support sentinel radius -1 (dup): skipped for neighbor geometry,
        # emits an exact duplicate of the preceding arc's end point for gvar compatibility.
        active=[i for i,pt in enumerate(pts) if not (len(pt)==3 and pt[2]==-1)]
        pos_in_active={idx:k for k,idx in enumerate(active)}
        P=[complex(*pts[i][:2]) for i in active]
        contour=[]
        offsets=[]
        for k,b in enumerate(P):
            u=P[k-1]-b;v0=P[(k+1)%len(P)]-b
            u/=abs(u);v0/=abs(v0)
            pt=pts[active[k]]
            radius=pt[2] if len(pt)>=3 else r
            offsets.append(radius*abs(u+v0)/max(.0001,abs(u-v0)))
        for i,pt in enumerate(pts):
            if len(pt)==3 and pt[2]==-1:
                last=contour[-1]
                contour.append((last[-2],last[-1]))
                continue
            k=pos_in_active[i];b=P[k]
            if len(pt)==3 and pt[2]==0:contour.append((b.real,b.imag));continue
            u=P[k-1]-b;v0=P[(k+1)%len(P)]-b
            a,c=abs(u),abs(v0);u/=a;v0/=c
            off=offsets[k]*min(1,a/max(.01,offsets[k]+offsets[k-1]),c/max(.01,offsets[k]+offsets[(k+1)%len(P)]))
            A=b+u*off;C=b+v0*off
            # Rational circular arc split in two, matched on both end tangents.
            coshalf=abs(u-v0)/2
            mid=b+(A+C-2*b)/(2+2*coshalf)
            aa=A+(b-A)*coshalf/(1+coshalf);cc=C+(b-C)*coshalf/(1+coshalf)
            contour.append((A.real,A.imag))
            if precise:
                # Halve the sweep twice. The tangent intersections define
                # four TrueType quadratics, all on the same analytic circle.
                half_cos=sqrt((1+coshalf)/2)
                kk=half_cos/(1+half_cos)
                for x,control,y in ((A,aa,mid),(mid,cc,C)):
                    a1=x+kk*(control-x)
                    a2=y+kk*(control-y)
                    m1=(a1+a2)/2
                    contour.extend([(1,a1.real,a1.imag,m1.real,m1.imag),(1,a2.real,a2.imag,y.real,y.imag)])
            else:
                contour.extend([(1,aa.real,aa.imag,mid.real,mid.imag),(1,cc.real,cc.imag,C.real,C.imag)])
        path(*contour)
    def box(x,y,X,Y,hole=False):
        # Standalone dots soften with the ends and square with the bowls.
        radius=r*(1-.75*block) if abs(X-x-(Y-y))<.001 else r
        poly((x,y,radius,1),(X,y,radius,1),(X,Y,radius,1),(x,Y,radius,1),hole=hole)
    def oval(x,y,X,Y,hole=False):
        a=(X-x)/2;b=(Y-y)/2;cx=x+a;cy=y+b
        # True circle/record symbols retain a visible distinction from square/stop.
        k=.56+block*(.14 if current in ('circle','H18533','uni23FA') else .26) if current!='O' else .56
        if hole:x,X=X,x;a=-a
        path((x,cy),(x,cy-k*b,cx-k*a,y,cx,y),(cx+k*a,y,X,cy-k*b,X,cy),
             (X,cy+k*b,cx+k*a,Y,cx,Y),(cx-k*a,Y,x,cy+k*b,x,cy),shape=current=='O')
    pen=raw=current=None
    start('.notdef',64);box(0,0,64,100);box(9,9,55,91,True);finish('.notdef')
    start('space',choose(18.5,18.0,19.0));finish('space')
    # Keep small punctuation distinct when the stems get very light.
    dot=choose(8,19,23)
    for name in ('period','exclam','colon'):
        start(name,dot+3)
        box(1.5,100-dot,dot+1.5,100)
        if name=='exclam':box(1.5,0,dot+1.5,100-dot-choose(9,8,7))
        if name=='colon':box(1.5,27,dot+1.5,27+dot)
        finish(name)
    # Center a numeric separator on the figures, preserving prose punctuation.
    start('colon.time',dot+3)
    for center in (27,73):box(1.5+.04*dot,center-.46*dot,1.5+.96*dot,center+.46*dot)
    finish('colon.time')
    start('hyphen',44);box(0,50-h*.44,44,50+h*.44);finish('hyphen')
    for name,base in [('comma',100),('quotesingle',dot)]:
        start(name,dot+3)
        tail=choose(9,11,12)
        poly((1.5,base-dot),(1.5+dot,base-dot),(1.5+dot,base,0),
             (1.5+dot-.625*tail,base+tail,0),(1.5,base+tail,0),(1.5,base))
        finish(name)
    # Question mark with two matched half-bowls leading into a short stem.
    Q=choose(65,71,78);c=Q/2;u=.94*t;v0=u/2
    start('question',Q)
    path((0,31),(0,11,c*.4,-z,c,-z),(Q-c*.4,-z,Q,10,Q,27),
         (Q,50,c+v0,48,c+v0,64),(c+v0,100-dot-8),(c-v0,100-dot-8),(c-v0,63),
         (c-v0,43,Q-u,42,Q-u,27),(Q-u,27-(27+z-.9*h)*.63,c+(c-u)*.64,.9*h-z,c,.9*h-z),
         (c-(c-u)*.68,.9*h-z,u,31-(31+z-.9*h)*.65,u,31))
    box(c-dot/2,100-dot,c+dot/2,100)
    finish('question')
    for letter,width,outer,hole in diagonals(t,h,choose,scale,block,ink):
        start(letter,width);poly(*outer,precise=True)
        if hole:path(*hole)
        finish(letter)
    # The two ramps of the mark are retained. Only the adjacent MA pair
    # shortens a terminal. All other stem ends stay level.
    p=100*pitch+max(choose(3,15,21),1.08*d);q=p+max(choose(58,31.25,33)*scale,100*pitch-1.65*d)
    e=q+p-100*pitch; sx=p-d; ex=e-min(choose(3.8,20.75,28.5),(e-q)*.92)
    for name,join in [('M',False),('M.join',True)]:
        foot=28 if join else 100
        cap=0 if join else r
        start(name,e)
        poly((0,100),(100*pitch,0),(p,0),(p,(q-p)/pitch,0),(q,0),(e,0),
             (e,foot,cap,1),(ex,foot+((e-ex)/pitch if join else 0),cap,1),
             (ex,(q+d-ex)/pitch,0),(q+d-100*pitch,100),(sx,100),
             (sx,(100*pitch+d-sx)/pitch,0),(d,100))
        finish(name)
    # Mirrored word-end bookends (ss04): M.end (\) and A.end (\) with exact mirrored topology.
    import array
    from copy import deepcopy
    def mirror_glyph(src,dst):
        gl,adv=deepcopy(g[src])
        gl.coordinates.scale((-1,1))
        gl.coordinates.translate((adv,0))
        pts=list(gl.coordinates); flg=list(gl.flags)
        npts=[]; nflg=[]; s0=0
        for end_i in gl.endPtsOfContours:
            cp=pts[s0:end_i+1]; cf=flg[s0:end_i+1]
            npts.extend([cp[0]]+list(reversed(cp[1:])))
            nflg.extend([cf[0]]+list(reversed(cf[1:])))
            s0=end_i+1
        gl.coordinates=type(gl.coordinates)(npts)
        gl.flags=array.array('B',nflg)
        gl.recalcBounds(None)
        g[dst]=(gl,adv)
    mirror_glyph('M','M.end')
    mirror_glyph('A.mark','A.end')
    overshoot=.6*soft
    start('I',t);box(0,0,t,100);finish('I')
    T=span(63,70,76);k=T/2
    start('T',T)
    poly((0,0),(T,0),(T,h),(k+t/2,h,0),(k+t/2,100),(k-t/2,100),(k-t/2,h,0),(0,h))
    finish('T')
    # T.afterA (ss03/ss05/ss06): left crossbar overgrows into A.end's 5/8 sloped back,
    # mitered at the exact 5/8 pitch for a parallel seam while preserving T's right wing.
    t_gap=2*(pad-.15+max(0,5-pad)*.30)
    t_room=100*pitch-(T-t)/2-t_gap*(hypot(1,pitch)-1)
    t_over=max(0.0,min(t_room*.85,T*.44))
    k_a=k+t_over
    t_cut=min(pitch*h,max(1.0,k_a-t/2-2.0))
    start('T.afterA',T+t_over)
    poly((0,0),(T+t_over,0),(T+t_over,h),(k_a+t/2,h,0),(k_a+t/2,100),(k_a-t/2,100),(k_a-t/2,h,0),(t_cut,h))
    finish('T.afterA')
    from lower import counter,lowercase
    # Ease the corners toward round as the counter grows. On a wide,
    # light bowl the diagonal wall has much less ink to spare.
    opening=1-ink**1.4*(.605-.17*soft-.08*text-.34*max(scale-1,0))
    # Opening the inner corners adds black in the diagonals, so release
    # a little at the horizontal and vertical poles to balance the area.
    square_opening=opening*(1-block*(.395+.075*ink)*(1-.45*max(scale-1.2,0)*(1-ink)))
    dv=v+ink*(1.1-.66*soft)
    dh=h+ink*(1.1-.66*soft)
    U=span(71,76,84);k=U/2; y=choose(62,60,59)+block*10
    uy=y+(100+z-y)*(.64+.14*block)
    iy=y+(100+z-h-y)*(.66+.12*block)
    uk=.62+.16*block; ik=.62+.14*block
    start('U',U)
    path((0,r-overshoot),(0,-overshoot,r,-overshoot),(t-r,-overshoot),(t,-overshoot,t,r-overshoot),(t,y),
         (t,iy,k-(k-t)*ik,100+z-h,k,100+z-h),
         (k+(k-t)*ik,100+z-h,U-t,iy,U-t,y),
         (U-t,r-overshoot),(U-t,-overshoot,U-t+r,-overshoot),(U-r,-overshoot),(U,-overshoot,U,r-overshoot),(U,y),
         (U,uy,k*(1+uk),100+z,k,100+z),(k*(1-uk),100+z,0,uy,0,y))
    finish('U')
    D=span(78,83,91);j=min(span(31,33,37)+block*5.5*scale,D-v-14)
    start('D',D)
    path((0,r),(0,0,r,0),(j,0),(j+.62*(D-j),0,D,19,D,50),(D,81,j+.62*(D-j),100,j,100),(r,100),(0,100,0,100-r))
    path((t,h),(t,100-h),(j,100-h),(j+.63*(D-j-v),100-h,D-v,50+.63*(50-h),D-v,50),
         (D-v,50-.63*(50-h),j+.63*(D-j-v),h,j,h))
    finish('D')
    O=span(96,99,105)
    start('O',O);oval(0,-z,O,100+z)
    counter(path,dv,dh-z,O-dv,100+z-dh,square_opening)
    finish('O')
    R=span(65,71,81);j=span(31,37,42);floor=choose(59,64,66)
    # Leave a landing between the R leg and stem in heavy condensed cuts.
    R=max(R,t+pitch*(100-floor)+d+.16*t)
    hh=max(h*.96,choose(4.4,18.2,22.5));center=floor/2
    for letter in ('R','P'):
        start(letter,R)
        def bowl():path((t,hh),(t,floor-hh),(j,floor-hh),
             (j+.65*(R-v-j),floor-hh,R-v,center+.59*(center-hh),R-v,center),
             (R-v,center-.59*(center-hh),j+.65*(R-v-j),hh,j,hh))
        up=[(0,r),(0,0,r,0),(j,0),(j+.64*(R-j),0,R,center*.38,R,center)]
        if letter=='R':
            left=R-pitch*(100-floor)-d
            join=left+d-pitch*choose(1.9,2.4,3.1)
            # Tangent fillet on the diagonal terminal, both sides constrained by its thickness.
            def fillet(x,ux,uy,vx,vy):
                u=complex(ux,uy);v=complex(vx,vy)
                offset=r*abs(u+v)/abs(u-v)
                orig=complex(x,100)
                a=orig+offset*u;b=orig+offset*v
                co=abs(u-v)*.5
                m=orig+(a+b-2*orig)/(2+2*co)
                ac=(a+co*orig)/(1+co);bc=(b+co*orig)/(1+co)
                return [(a.real,a.imag),(1,ac.real,ac.imag,m.real,m.imag),(1,bc.real,bc.imag,b.real,b.imag)]
            tail=[(R,center*1.62+block*.26*(floor-center),j+.64*(R-j)+block*.24*(R-j),floor-choose(1.9,2.4,3.1),join,floor-choose(1.9,2.4,3.1)),
                  *fillet(R,-pitch/hypot(1,pitch),-1/hypot(1,pitch),-1,0),*fillet(R-d,1,0,-pitch/hypot(1,pitch),-1/hypot(1,pitch)),(left,floor)]
        else:tail=[(R,center*1.62,j+.64*(R-j),floor,j,floor)]
        path(*(up+tail+[(t,floor),(t,100-r),(t,100,t-r,100),(r,100),(0,100,0,100-r)]))
        bowl();finish(letter)
    # R.join (ss03/ss06): shortened 5/8 leg for tight RA interlock (DRAMA).
    r_cut=min(20,(100-floor)*.42)
    start('R.join',R)
    def fillet_y(x,y_end,ux,uy,vx,vy):
        u=complex(ux,uy);v0=complex(vx,vy)
        off=r*abs(u+v0)/abs(u-v0)
        orig=complex(x,y_end)
        a0=orig+off*u;b0=orig+off*v0
        co=abs(u-v0)*.5
        m0=orig+(a0+b0-2*orig)/(2+2*co)
        ac=(a0+co*orig)/(1+co);bc=(b0+co*orig)/(1+co)
        return [(a0.real,a0.imag),(1,ac.real,ac.imag,m0.real,m0.imag),(1,bc.real,bc.imag,b0.real,b0.imag)]
    rj_left=R-pitch*(100-floor)-d
    rj_join=rj_left+d-pitch*choose(1.9,2.4,3.1)
    rj_up=[(0,r),(0,0,r,0),(j,0),(j+.64*(R-j),0,R,center*.38,R,center)]
    rj_tail=[(R,center*1.62+block*.26*(floor-center),j+.64*(R-j)+block*.24*(R-j),floor-choose(1.9,2.4,3.1),rj_join,floor-choose(1.9,2.4,3.1)),
             *fillet_y(R-pitch*r_cut,100-r_cut,-pitch/hypot(1,pitch),-1/hypot(1,pitch),-1,0),
             *fillet_y(R-d-pitch*r_cut,100-r_cut,1,0,-pitch/hypot(1,pitch),-1/hypot(1,pitch)),(rj_left,floor)]
    path(*(rj_up+rj_tail+[(t,floor),(t,100-r),(t,100,t-r,100),(r,100),(0,100,0,100-r)]))
    bowl();finish('R.join')
    # Straight caps. Shared horizontal weight, unrounded internal joins.
    H=U+2
    start('H',H)
    y=49-h/2
    poly((0,100),(0,0),(t,0),(t,y,0),(H-t,y,0),(H-t,0),(H,0),(H,100),(H-t,100),(H-t,y+h,0),(t,y+h,0),(t,100))
    finish('H')
    for letter in ('E','F','L'):
        E=span(54,60,68) if letter!='L' else span(53,59,66)
        start(letter,E)
        pts=[(0,0)]
        pts+=([(E,0),(E,h),(t,h,0),(t,y,0),(E-5,y),(E-5,y+h),(t,y+h,0)]
              if letter!='L' else [(t,0)])
        pts+=[(t,100)] if letter=='F' else [(t,100-h,0),(E,100-h),(E,100)]
        poly(*pts,(0,100));finish(letter)
    # F.join (ss03/ss06): twin-rail bridge for FF (BUFFR), matching F's exact 8-vertex topology.
    EF=span(54,60,68); f_ext=EF+pad+t*.32
    start('F.join',EF)
    poly((0,0),(f_ext,0),(f_ext,h),(t,h,0),(t,y,0),(f_ext,y),(f_ext,y+h),(t,y+h,0),(t,100),(0,100))
    finish('F.join')
    # L.join (ss03/ss06): bottom foot mitered at Matari's 5/8 pitch for LA (RELAY, KORRELATE).
    EL=span(53,59,66); l_cut=min(pitch*h,max(1,EL-t-1))
    start('L.join',EL)
    poly((0,0),(t,0),(t,100-h,0),(EL,100-h),(EL-l_cut,100),(0,100))
    finish('L.join')
    J=span(56,64,72);k=J/2;jy=66+block*6.5
    start('J',J)
    path((J-t,r),(J-t,0,J-t+r,0),(J-r,0),(J,0,J,r),(J,jy),
         (J,jy+(100+z-jy)*(.67+.12*block),J*(.81+.07*block),100+z,k,100+z),(J*(.19-.07*block),100+z,0,jy+(100+z-jy)*(.67+.12*block),0,jy+r*.65),
         (0,jy-r*.35,r,jy-r*.35),(t-r,jy-r*.35),(t,jy-r*.35,t,jy+r*.65),(t,(78 if w!=100 else 87)+block*4,t+.26*(k-t),100+z-h,k,100+z-h),
         (J-t-.26*(k-t),100+z-h,J-t,100+z-h-(100+z-h-jy)*.36,J-t,jy))
    finish('J')
    # N. Balance a normal offset against the opening at each join.
    N=max(span(73,79,88),3.18*t)
    x=N-2*t;penwidth=t*.94
    a=(100*x+penwidth*sqrt(10000+x*x-penwidth**2))/(10000-penwidth**2)
    right=Edge(t,a)
    left=right.offset(-penwidth)
    start('N',N)
    poly((0,100),(0,0),(t,0),(*right.cross(Edge(N-t,0)),0),(N-t,0),
         (N,0),(N,100),(N-t,100),(*left.cross(Edge(t,0)),0),(t,100))
    finish('N')
    # K and k use the same two intersecting offsets, fitted at their
    # respective heights. Width changes pitch without narrowing the legs.
    K=span(72,79,88)
    arm=max((K-t)/79,(K-t-1.22*t)/55)
    thigh=.88*arm
    a=t*.96*hypot(1,arm);b=t*hypot(1,thigh)
    fork=100*thigh/(arm+thigh);elbow=fork+b/(arm+thigh)
    start('K',K)
    poly((0,0),(t,0),(t,(K-t-a)/arm,0),(K-a,0),(K,0),
         (K-arm*fork,fork,0),(K,100),(K-b,100),(K-arm*elbow,elbow,0),
         (t,(K-t)/arm,0),(t,100),(0,100))
    finish('K')
    # K.beforeO (ss06): Cradled K — exact parallel K geometry tucked 12% narrower to hug pure O cleanly.
    Ko=max(K*.88,2.55*t)
    arm_o=max((Ko-t)/79,(Ko-t-1.22*t)/55)
    thigh_o=.88*arm_o
    ao=t*.96*hypot(1,arm_o);bo=t*hypot(1,thigh_o)
    fork_o=100*thigh_o/(arm_o+thigh_o);elbow_o=fork_o+bo/(arm_o+thigh_o)
    start('K.beforeO',Ko)
    poly((0,0),(t,0),(t,(Ko-t-ao)/arm_o,0),(Ko-ao,0),(Ko,0),
         (Ko-arm_o*fork_o,fork_o,0),(Ko,100),(Ko-bo,100),(Ko-arm_o*elbow_o,elbow_o,0),
         (t,(Ko-t)/arm_o,0),(t,100),(0,100))
    finish('K.beforeO')
    # O.afterK (ss03): Machined chevron O with EXACT K arm/thigh slopes (100% parallel seam, zero wedge).
    ok_fork=fork
    xl_top=(ok_fork+z)*arm
    xl_bot=(100+z-ok_fork)*thigh
    top_e=Edge(xl_top-(-z)*(-arm),-arm)
    bot_e=Edge(xl_bot-(100+z)*thigh,thigh)
    top_i=top_e.offset(dv); bot_i=bot_e.offset(dv)
    ax,ay=top_i.cross(bot_i)
    # Keep exact K slopes at every corner; widen O.afterK only if extreme condensed UltraBlack needs room.
    Ok=max(O,2*max(xl_top,xl_bot)+4,ax+dv+max(6,dv*.55))
    ok_top_in=min(Ok/2,max(ax+1,top_i.at(dh-z)[0]))
    ok_bot_in=min(Ok/2,max(ax+1,bot_i.at(100+z-dh)[0]))
    ok_k=.56; ok_rx=Ok/2; ok_ry=50+z
    ok_ra=(Ok-dv-Ok/2)*square_opening; ok_rb=(50+z-dh)*square_opening; ok_ck=.552285
    start('O.afterK',Ok)
    path((0,ok_fork),(xl_top,-z),(Ok/2,-z),
         (Ok/2+ok_k*ok_rx,-z,Ok,50-ok_k*ok_ry,Ok,50),
         (Ok,50+ok_k*ok_ry,Ok/2+ok_k*ok_rx,100+z,Ok/2,100+z),
         (xl_bot,100+z))
    path((ax,ay),(ok_bot_in,100+z-dh),(Ok-dv-ok_ra,100+z-dh),
         (Ok-dv-ok_ra+ok_ck*ok_ra,100+z-dh,Ok-dv,100+z-dh-ok_rb+ok_ck*ok_rb,Ok-dv,100+z-dh-ok_rb),
         (Ok-dv,dh-z+ok_rb),
         (Ok-dv,dh-z+ok_rb-ok_ck*ok_rb,Ok-dv-ok_ra+ok_ck*ok_ra,dh-z,Ok-dv-ok_ra,dh-z),
         (ok_top_in,dh-z),shape=False)
    finish('O.afterK')
    Z=span(65,71,79);q=offset(Z,100-2*h,.975*t)
    start('Z',Z)
    poly((0,0),(Z,0),(Z,h),(q,100-h,0),(Z,100-h),(Z,100),(0,100),(0,100-h),(Z-q,h,0),(0,h))
    finish('Z')
    # Bowl family.
    B=span(66,73,82);j=span(35,40,44);mid=48;bs=min(1,scale)
    start('B',B)
    path((0,r),(0,0,r,0),(j,0),(B-13*bs,0,B-3*bs,9,B-3*bs,25),
         (B-3*bs,36,B-8*bs,43,B-16*bs,47),(B-6*bs,50,B,59,B,72),(B,90,B-12*bs,100,j+1*bs,100),
         (r,100),(0,100,0,100-r))
    hh=min(choose(3.45,17.25,21.4),h*.97)
    for i,(top,end) in enumerate([(hh,mid-.5*hh),(mid+.5*hh,100-hh)]):
        right=B-v-(3*bs if i==0 else 0);k=(end+top)/2
        path((t,top),(t,end),(j,end),(right-.39*(right-j),end,right,k+.62*(end-k),right,k),
             (right,k-.62*(end-k),right-.39*(right-j),top,j,top))
    finish('B')
    for c in ('C','G'):
        CO=span(90,94,100) if c=='C' else O
        start(c,CO)
        cx=CO/2; inside=CO-v-3;yt=choose(33,34,35)
        cap=min(r*.78,.58*(yt-h+z))
        # The arc enters vertically. Both handles track its remaining
        # rise, keeping the inner bowl monotone at the soft extreme.
        inner_y=h-z+.36*(yt-cap-h+z)
        outer_y=-z+.38*(yt-cap+z)
        path0=[(CO-2,yt-cap),(CO-2,outer_y,CO*.74,-z,cx,-z),(CO*.21,-z,0,20,0,50),
              (0,80,CO*.21,100+z,cx,100+z)]
        path1=[(cx,100+z-h),(v+.42*(cx-v),100+z-h,v,50+.6*(50+z-h),v,50),
               (v,50-.6*(50+z-h),v+.42*(cx-v),h-z,cx,h-z),
               (cx+.53*(inside-cx),h-z,inside,inner_y,inside,yt-cap),(inside,yt,inside+cap,yt),(CO-2-cap,yt),(CO-2,yt,CO-2,yt-cap)]
        if c=='C':
            middle=[(CO*.74,100+z,CO-2,100-outer_y,CO-2,100-yt+cap),(CO-2,100-yt,CO-2-cap,100-yt),(inside+cap,100-yt),(inside,100-yt,inside,100-yt+cap),
                    (inside,100-inner_y,cx+.53*(inside-cx),100+z-h,cx,100+z-h)]
        else:
            y=choose(50,46,43);j=CO-v-1
            rr=hh*rond/200
            # G returns from the crossbar at an oblique tangent. Advance
            # both handles toward the corner as the outer shoulder flattens.
            turn=block*(.704-.08*ink-.32*min(scale-1,.35)+.36*max(.84-scale,0))
            # A short crossbar leaves less distance to turn. Compensate
            # the light, round master too, including at intermediate SQRE.
            turn+=(1-ink)*((.39*max(1.16-scale,0)+.5*max(.84-scale,0))*(1-block)+.34*max(.84-scale,0)*block)
            turn=min(.94,turn)
            floor=100+z-h
            middle=[(CO*.83,100+z,CO,80,CO,50),(CO,y),(cx+rr,y),(cx,y,cx,y+rr),(cx,y+hh-rr),(cx,y+hh,cx+rr,y+hh),(j,y+hh),
                    (j-3*(1-turn),floor-.3*(floor-y-hh)*(1-turn),cx+(.55+.45*turn)*(j-cx),floor,cx,floor)]
        # reverse for clockwise winding
        pth=path0+middle+path1[1:]
        path(pth[-1][-2:],*(pt[2:4]+pt[:2]+prev[-2:] if len(pt)==6 else pt[:-2]+prev[-2:] for prev,pt in reversed(list(zip(pth,pth[1:])))))
        finish(c)
    start('Q',O)
    a=O/2;b=span(4.8,22,28)
    # The tail interrupts the lower right quarter of Q. Take its
    # landings and tangents from a split cubic on the squared master.
    k=.56+block*.44*shoulders['Q']
    def quarter(s):
        u=1-s
        x=a*(1+u**3+3*s*u*u+3*k*s*s*u)
        y=50+(50+z)*(3*k*s*u*u+3*s*s*u+s**3)
        dx=-3*a*(2*(1-k)*s*u+k*s*s)
        dy=3*(50+z)*(k*u*u+2*(1-k)*u*s)
        return x,y,dx,dy
    lo=.48-.12*ink;hi=.53+.17*ink
    x,y,dx,dy=quarter(lo)
    X,Y,DX,DY=quarter(hi)
    path((0,50),(0,20,a*.43,-z,a,-z),(O*.79,-z,O,20,O,50),
         (O,50+lo*k*(50+z),x-dx*lo/3,y-dy*lo/3,x,y),
         (O+4,105),(O+4-b,105),(X,Y),
         (X+DX*(1-hi)/3,Y+DY*(1-hi)/3,a+a*k*(1-hi),100+z,a,100+z),
         (a*.43,100+z,0,80,0,50))
    counter(path,dv,dh-z,O-dv,100+z-dh,square_opening);finish('Q')
    S=span(65,71,80);k=S/2;hh=choose(3.7,18.2,22.9)
    # A symmetric spine with matched tangent directions across its centre.
    delta=choose(1.94,9.45,12.2)
    half=[(0,70+.56*r),(0,70-.44*r,r,70-.44*r),(t-r,70-.44*r),(t,70-.44*r,t,70+.56*r),
          (t+1,70+(100+z-hh-70)*.68,k-(k-t)*.60,100+z-hh,k,100+z-hh),
          (k+.64*(k-t),100+z-hh,S-t,100+z-hh-choose(9,3,2),S-t,73),
          (S-t,choose(57,64,67),k+.53*(k-t),50+delta+.11*(k-t),k,50+delta),
          (k*.40,50+delta-.12*k,1,choose(43,43,41),1,27),
          (1,10,k*.46,-z,k,-z),(k*1.58,-z,S-2,10,S,30-.56*r)]
    post=t*.29
    dollar=half[:-2]+[(1,10,k*.46,-z,k-post,-z),(k-post,-10),(k+post,-10),
                      (k+post,-z),(k*1.58,-z,S-2,10,S,30-.56*r)]
    for glyph,side in [('S',half),('dollar',dollar)]:
        start(glyph,S)
        path(*side,*(tuple((S if i%2==0 else 100)-x for i,x in enumerate(pt)) for pt in side[1:]))
        finish(glyph)
    lowercase(start,finish,path,poly,choose,t,h,soft,scale,text,square_opening,ink,block,opening)
    from symbols import symbols
    from figures import figures
    # Generate fractions from standard-width figures before drawing the
    # lining figures at their target width. No deformation of finished ink.
    def numbers(ratio):
        figures(start,finish,poly,path,choose,t,h,r,z,ratio,opening,dv,dh,ink,g,square_opening,block)
    numbers(1)
    symbols(start,finish,poly,box,oval,path,choose,t,h,r,z,dot,rond,g,pad,scale)
    if wdth!=100:
        numbers(scale)
        g['space']=g['space'][0],round(g['space'][1]*(1+(scale-1)*.58))
    return g,pad
