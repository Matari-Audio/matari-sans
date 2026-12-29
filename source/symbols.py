"""Text punctuation and signs for Matari Sans. Cap height = 100."""
from math import sqrt, sin, cos, pi
from fontTools.agl import UV2AGL
from copy import deepcopy


CHARS='0123456789"#$%&()*+/;<=>@[\\]^_`{|}~‘“”‚„…–—·•«»‹›¡¿©®™°±×÷−≠≈≤≥∞√∑∆∏πΩµ′″¢£¥€₹₽→←↑↓↔↕↗↘↙↖▲▼◀▶■●○□◆◇✓♩♪♫♭♯¤¦§¨ª¬¯²³´¶¸¹º¼½¾₪‰†‡⅓⅔⅛⅜⅝⅞∓⌀⏸⏹⏺⏮⏭⏪⏩'
def name(c):return UV2AGL.get(ord(c),f'uni{ord(c):04X}')
def cmap_extra():
    mapped={ord(c):name(c) for c in CHARS}
    for key,ch in {'­':'-','‐':'-','‑':'-','‒':'–','―':'—','‧':'·','∙':'·','⋅':'·','∕':'/','⁄':'/','Ω':'Ω','μ':'µ','Δ':'∆','ʼ':"'",' ':' '}.items():
        mapped[ord(key)]=name(ch)
    return mapped

def symbols(start,finish,poly,box,oval,path,choose,t,h,r,z,dot,rond,g,pad,scale):
    def begin(c,w):start(name(c),w)
    def end(c):finish(name(c))
    def polygon(pts,hole=False,soft=1):
        pts=[p for i,p in enumerate(pts) if p!=pts[i-1]]
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
        poly(*[(x,y,r*soft,1) for x,y in pts],hole=hole)
    def tile(c,w,pts,soft=1):
        begin(c,w);polygon(pts,soft=soft);end(c)
    def ring(x,y,w,h,stroke):
        oval(x,y,x+w,y+h);oval(x+stroke,y+stroke,x+w-stroke,y+h-stroke,True)
    def flipped(seq,w):
        return [tuple((w if i%2==0 else 100)-a for i,a in enumerate(p)) for p in seq]
    # Text marks share the period and the 5:8 cut of the apostrophe.
    stem=choose(3.8,14,18);k=stem/2
    for c,w,y,thick in [('_',71,106,.50*h),('–',73,50,.78*h),('—',105,50,.78*h),('−',76,50,stem)]:
        begin(c,w);box(0,y-thick/2,w,y+thick/2);end(c)
    for c,y,count in [('·',50,1),('…',100-dot/2,3),('•',50,1)]:
        rad=dot/2 if c!='•' else choose(10,16,19)
        begin(c,(2*rad+9)*count-9)
        for i in range(count):
            x=i*(rad*2+9)
            if c=='•':oval(x,y-rad,x+2*rad,y+rad)
            else:box(x,y-rad,x+2*rad,y+rad)
        end(c)
    for c in ['¡','¿']:
        src,adv=g['question' if c=='¿' else 'exclam']
        obj=deepcopy(src);obj.coordinates[:]=[(adv-x,1600-y) for x,y in obj.coordinates]
        g[name(c)]=(obj,adv)
    for c in ['"','“','”','‘','‚','„','′','″',';']:
        count=1 if c in '‘‚′;' else 2
        base=100-dot if c in '‚„;' else 0
        begin(c,count*(dot+7)-4)
        for i in range(count):
            x=1.5+i*(dot+7);tail=choose(9,11,12)
            if c in '″′':
                polygon([(x+dot*.38,0),(x+dot,0),(x+.49*dot,31),(x,31)],soft=.34)
            elif c=='"':box(x,0,x+dot,31)
            else:
                seq=[(0,0),(dot,0),(dot,dot),(dot-.625*tail,dot+tail),(0,dot+tail)]
                if c in '‘“':seq=[(dot-u,dot+tail-v) for u,v in seq]
                polygon([(x+u,base+v) for u,v in seq],soft=.34)
        if c==';':box(1.5,27,1.5+dot,27+dot)
        end(c)
    for c,pt in [('^',[(0,48),(30,0),(30+stem,0),(60+stem,48),(60,48),(30+stem/2,stem*.8),(stem,48)]),
                 ('`',[(0,-8),(stem,-8),(stem+19,15),(19,15)]),
                 ('|',[(0,-10),(stem,-10),(stem,110),(0,110)]),
                 ('/',[(0,106),(70,-6),(70+stem*1.18,-6),(stem*1.18,106)]),
                 ('\\',[(0,-6),(70,106),(70+stem*1.18,106),(stem*1.18,-6)])]:
        tile(c,max(x for x,y in pt),pt,.45)
    for c in '()[]{}':
        w=choose(29,37,42)
        begin(c,w)
        if c in '()':
            tail=[(w-stem,110),((w-stem)*.28,94,0,74,0,50),(0,26,(w-stem)*.28,6,w-stem,-10)]
            seq=[(w,-10),(w-12,6,stem,25,stem,50),(stem,75,w-12,94,w,110),*tail]
            path(*(flipped(seq,w) if c==')' else seq))
        elif c in '[]':
            seq=[(0,-9),(w,-9),(w,stem-9),(stem,stem-9),(stem,109-stem),(w,109-stem),(w,109),(0,109)]
            polygon(flipped(seq,w) if c==']' else seq,soft=.36)
        else:
            a=.74*stem
            seq=[(w,-9),(w,-9+a),(10+a,-9+a),(10+a,39),(a+1,50),(10+a,61),(10+a,109-a),(w,109-a),(w,109),(10,109),(10,62),(0,54),(0,46),(10,38),(10,-9)]
            polygon(flipped(seq,w) if c=='}' else seq,soft=.7)
        end(c)
    for c in '«»‹›<>≤≥':
        n=2 if c in '«»' else 1
        w=33 if c in '«»‹›' else 62
        step=w+5
        begin(c,w+step*(n-1))
        for j in range(n):
            a=stem*.84
            pts=[(w,17),(w,17+a),(a*1.28,50),(w,83-a),(w,83),(0,50+a/2),(0,50-a/2)] if w==62 else [(w,23),(w-a,23),(0,50),(w-a,77),(w,77),(a,50)]
            polygon([(x+j*step,y-(12 if c in '≤≥' else 0)) for x,y in (flipped(pts,w) if c in '»›>≥' else pts)],soft=.27)
        if c in '≤≥':box(0,94-stem,62,94)
        end(c)
    def cross(w,k):
        m=w/2
        return [(0,50-k),(m-k,50-k),(m-k,50-m),(m+k,50-m),(m+k,50-k),(w,50-k),(w,50+k),(m+k,50+k),(m+k,50+m),(m-k,50+m),(m-k,50+k),(0,50+k)]
    def rotate(pts,cx,cy,angle):
        return [(cx+(x-cx)*cos(angle)-(y-cy)*sin(angle),cy+(x-cx)*sin(angle)+(y-cy)*cos(angle)) for x,y in pts]
    tile('+',76,cross(76,k),.5)
    begin('±',76);polygon([(x,38+(y-50)*.86) for x,y in cross(76,k)],soft=.5);box(0,98-stem,76,98);end('±')
    tile('×',76,rotate(cross(76,k),38,50,pi/4),.52)
    for c in '=÷':
        begin(c,76)
        if c=='=':
            for y in [34,66]:box(0,y-k,76,y+k)
        else:
            box(0,50-k,76,50+k)
            for y in [18,82]:oval(38-dot/2,y-dot/2,38+dot/2,y+dot/2)
        end(c)
    for c in '~≈':
        begin(c,74)
        for y in ([50] if c=='~' else [32,68]):
            path((0,y-k),(28,y-k-28,46,y-k+28,74,y-k),(74,y+k),(46,y+k+28,28,y+k-28,0,y+k))
        end(c)
    a=stem*.78
    def slashx(y):return 38+.45*(50-y)
    def side(y,j):return slashx(y)+a*j/2,y
    tile('≠',76,[side(4,-1),side(4,1),side(34-k,1),(76,34-k),(76,34+k),side(34+k,1),side(66-k,1),(76,66-k),(76,66+k),side(66+k,1),side(96,1),side(96,-1),side(66+k,-1),(0,66+k),(0,66-k),side(66-k,-1),side(34+k,-1),(0,34+k),(0,34-k),side(34-k,-1)],.22)
    begin('°',43);ring(0,-1,43,43,choose(3.3,10,13));end('°')
    for c in ['*','%']:
        if c=='*':
            a=choose(2.1,6.6,8.3)
            pts=[p for i in range(6) for p in rotate([(30-a,0),(30+a,0),(30+a,30-a*sqrt(3))],30,30,i*pi/3)]
            tile(c,60,pts,.28)
        else:
            begin(c,111)
            for x,y in [(0,0),(68,57)]:ring(x,y,43,43,choose(3.2,10.5,13.4))
            polygon([(24,100),(86.5,0),(86.5+.7*stem,0),(24+.7*stem,100)],soft=.22)
            end(c)
    # A sloping lattice with all intersections on two affine coordinates.
    a=choose(3.2,12,16);x=23;y=27;X=61;Y=67
    def hashpts(pts):return [(i+(50-j)*.14,j) for i,j in pts]
    begin('#',94)
    pts=[(x,0),(x+a,0),(x+a,y),(X,y),(X,0),(X+a,0),(X+a,y),(91,y),(91,y+a),(X+a,y+a),(X+a,Y),(91,Y),(91,Y+a),(X+a,Y+a),(X+a,100),(X,100),(X,Y+a),(x+a,Y+a),(x+a,100),(x,100),(x,Y+a),(4,Y+a),(4,Y),(x,Y),(x,y+a),(4,y+a),(4,y),(x,y)]
    polygon(hashpts(pts),soft=.19);polygon(hashpts([(x+a,y+a),(X,y+a),(X,Y),(x+a,Y)]),True,.16);end('#')
    # A continuous spiral returns into the squared counter of the at sign.
    a=choose(3.2,9.5,12)
    begin('@',114)
    path((91,97),(82,104,70,108,55,108),(22,108,0,86,0,53),(0,21,23,-3,58,-3),
         (92,-3,114,17,114,49),(114,70,104,82,88,82),(78,82,73,79,70,74),
         (65,79,60,82,51,82),(34,82,24,70,24,53),(24,35,35,23,52,23),
         (60,23,65,26,70,31),(70,24),(70+a,24),(70+a,63),
         (70+a,69,84,82-a,89,82-a),(99,82-a,114-a,64,114-a,49),
         (114-a,49-(52-a)*.6,58+(56-a)*.61,a-3,58,a-3),(58-(58-a)*.6,a-3,a,53-(56-a)*.59,a,53),
         (a,53+(55-a)*.58,55-(55-a)*.6,108-a,55,108-a),(68,108-a,78,104-a,91-.5*a,97-a))
    oval(24+a,23+a,70,82-a,True);end('@')
    # Ampersand with two open shoulders and a continuous descending diagonal.
    a=choose(3.6,16,21);q=a*1.34
    begin('&',97)
    path((97,100),(97-q,100),(69-.52*q,86),(44,112,0,102,0,74),
         (0,60,9,51,21,45),(12,36,10,31,10,23),(10,9,21,-z,38,-z),
         (55,-z,65,9,65,23),(65,35,58,41,choose(32,44,48),choose(47,48,49)),
         (69,71-q*.32),(77,52),(77+a,52),(69+a*.6,71+a*.27))
    # Holes travel with the diagonal, sharing its slope.
    path((28,45+a*.47),(15,53+a*.43,a,64,a,74),(a,74+(26-a)*.62,27,100-a,35,100-a),
         (43,100-a,choose(52,45,40),90-.51*a,62-.65*q,81-.22*a))
    path((34,43-.41*a),(48,36-.36*a,65-a,31,65-a,23),(65-a,23-(23-a*.8)*.65,46,a*.8,38,a*.8),
         (30,a*.8,10+a,23-(23-a*.8)*.68,10+a,23),(10+a,30,31,36-.34*a,34,43-.41*a))
    end('&')
    # Currency. Smaller cross strokes preserve open gaps at the black pole.
    a=choose(3.4,15,20);u=a*.66
    begin('¢',76)
    path((38-u/2,-2),(38+u/2,-2),(38+u/2,9),(64,9,75,23,76,40),(76-a,40),
         (71-a,28+.5*a,58-a,9+a,39,9+a),(39-(39-a)*.6,9+a,a,50-(41-a)*.6,a,50),
         (a,50+(41-a)*.6,39-(39-a)*.6,91-a,39,91-a),(58-a,91-a,71-a,72-.5*a,76-a,60),
         (76,60),(75,77,64,91,38+u/2,91),(38+u/2,102),(38-u/2,102),(38-u/2,91),(14,91,0,73,0,50),(0,27,14,9,38-u/2,9))
    end('¢')
    begin('£',79)
    path((0,100),(0,100-a),(10,93-a,12,85-a,12,64),(1,64),(1,64-u),(12,64-u),(12,32),
         (12,10,26,0,46,0),(65,0,79,12,79,32),(79-a,32),(79-a,32-(32-a)*.68,46+(33-a)*.64,a,46,a),
         (46-(34-a)*.64,a,12+a,32-(32-a)*.62,12+a,32),(12+a,64-u),(56,64-u),(56,64),(12+a,64),
         (12+a,76,12+a,91-a,7+a,100-a),(79,100-a),(79,100))
    end('£')
    tile('¥',87,[(0,0),(a*1.13,0),(43.5,43-a*.28),(87-1.13*a,0),(87,0),(43.5+a/2,44),(77,44),(77,44+u),(43.5+a/2,44+u),(43.5+a/2,67),(77,67),(77,67+u),(43.5+a/2,67+u),(43.5+a/2,100),(43.5-a/2,100),(43.5-a/2,67+u),(10,67+u),(10,67),(43.5-a/2,67),(43.5-a/2,44+u),(10,44+u),(10,44),(43.5-a/2,44)],.22)
    begin('€',90);u=a*.46
    path((0,39-u/2),(11,39-u/2),(16,14,31,-z,56,-z),(74,-z,83,5,90,12),(90-.62*a,12+.85*a),
         (75,7+a,65,a-z,55,a-z),(36,a-z,20+a,24,11+a,39-u/2),(70,39-u/2),(68,39+u/2),(11+a,39+u/2),
         (11+a,61-u/2),(64,61-u/2),(62,61+u/2),(11+a,61+u/2),(20+a,76,36,100+z-a,55,100+z-a),
         (65,100+z-a,75,93-a,90-.62*a,88-.85*a),(90,88),(83,95,74,100+z,56,100+z),
         (31,100+z,16,86,11,61+u/2),(0,61+u/2),(0,61-u/2),(10,61-u/2),(10,39+u/2),(0,39+u/2))
    end('€')
    begin('₹',75);u=a*.61
    path((0,0),(75,0),(72,u),(51,u),(55,9+u,55,16+u*.42,56,23),(75,23),(72,23+u),(56,23+u),(53,46,40,56,25+.4*a,58),
         (70,100),(70-a*1.38,100),(0,58),(0,58-u),(19,58-u),(31,58-u,53-a,42,56-a,23+u),
         (0,23+u),(0,23),(56-a,23),(52-a,10+u,36-a,1+u,20,u),(0,u))
    end('₹')
    begin('₽',82)
    path((10,0),(49,0),(70,0,82,12,82,30),(82,49,70,60,49,60),(10+a,60),(10+a,69),(60,69),(60,69+u),
         (10+a,69+u),(10+a,100),(10,100),(10,69+u),(0,69+u),(0,69),(10,69),(10,60),(0,60),(0,60-a),(10,60-a))
    path((10+a,a),(10+a,60-a),(48,60-a),(48+(34-a)*.65,60-a,82-a,30+(30-a)*.6,82-a,30),(82-a,30-(30-a)*.6,48+(34-a)*.65,a,48,a))
    end('₽')
    # Reuse the actual letter curves for scaled signs and indices.
    def add_scaled(target,source,x,y,scale):
        dst=g[name(target)][0];src=g[source][0]
        dst.endPtsOfContours.extend([len(dst.coordinates)+j for j in src.endPtsOfContours])
        dst.numberOfContours+=src.numberOfContours;dst.flags.extend(src.flags)
        dst.coordinates.extend([(round((x+pad)*16+scale*(u-16*pad)),round(1600*(1-scale)-16*y+scale*v)) for u,v in src.coordinates])
    for c,glyph in [('©','C'),('®','R')]:
        begin(c,102);ring(0,-1,102,102,choose(3.4,7.8,9.5));end(c)
        center=(g[glyph][1]/16-2*pad)/2
        sc=min(.52,58/max(1,2*center))
        add_scaled(c,glyph,51-sc*center,50-50*sc,sc)
    a=choose(3.3,9.6,12)
    begin('™',108)
    polygon([(0,0),(44,0),(44,a),(22+a/2,a),(22+a/2,49),(22-a/2,49),(22-a/2,a),(0,a)],soft=.2)
    polygon([(51,49),(51,0),(51+a,0),(79.5,40-a*.88),(108-a,0),(108,0),(108,49),(108-a,49),(108-a,a*1.54),(79.5+a*.31,49),(79.5-a*.31,49),(51+a,a*1.54),(51+a,49)],soft=.15)
    end('™')
    # Transport, arrows and geometric marks.
    def fitted(c,pts,soft):
        lo=min(x for x,y in pts);hi=max(x for x,y in pts)
        tile(c,hi-lo,[(x-lo,y) for x,y in pts],soft)
    for i,c in enumerate('→↘↓↙←↖↑↗'):
        a=stem*.87
        shape=[(0,50-k),(88-a*.72-k,50-k),(54,16+a*.72),(54+a*.72,16),(88+a*.72,50),(54+a*.72,84),(54,84-a*.72),(88-a*.72-k,50+k),(0,50+k)]
        fitted(c,rotate(shape,47,50,i*pi/4),.27)
    for i,c in enumerate('↔↕'):
        a=stem*.68
        half=[(98-a-k,50-k),(64-a,16),(64,16-a),(98+a,50),(64,84+a),(64-a,84),(98-a-k,50+k)]
        fitted(c,rotate(half+flipped(half,100),50,50,i*pi/2),.29)
    for i,c in enumerate('▶▼◀▲'):
        tile(c,80,rotate([(4,9),(76,50),(4,91)],40,50,i*pi/2),.33)
    for c in '■□◆◇':
        begin(c,82)
        for i in range(2 if c in '□◇' else 1):
            a=i*stem;d=41 if c in '■□' else 29
            polygon(rotate([(41+x*(d-a),50+y*(d-a)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],41,50,pi/4 if d==29 else 0),bool(i),.22)
        end(c)
    for c in '●○':
        begin(c,82);oval(0,9,82,91)
        if c=='○':oval(stem,9+stem,82-stem,91-stem,True)
        end(c)
    tile('✓',90,[(0,57),(stem*.75,57-.68*stem),(32,89-1.55*stem),(90-.83*stem,8),(90,8+.7*stem),(32,89)],.41)
    # Math and audio units.
    a=stem
    tile('√',103,[(0,50),(a,50),(30,100-a*1.48),(62-a*.58,0),(103,0),(103,a),(62+a*.58,a),(30+.5*a,100),(30-.5*a,100)],.22)
    tile('∑',81,[(0,0),(81,0),(81,a),(1.9*a,a),(43+.6*a,50),(1.9*a,100-a),(81,100-a),(81,100),(0,100),(0,100-a),(43-.84*a,50),(0,a)],.22)
    begin('∆',100);polygon([(50,0),(100,100),(0,100)],soft=.24);polygon([(50,2.23*a),(100-1.62*a,100-a),(1.62*a,100-a)],True,.14);end('∆')
    for c in 'π∏':
        y=0 if c=='∏' else 23;x=0 if c=='∏' else 12
        tile(c,86,[(0,y),(86,y),(86,y+a),(86-x,y+a),(86-x,100),(86-x-a,100),(86-x-a,y+a),(x+a,y+a),(x+a,100),(x,100),(x,y+a),(0,y+a)],.4)
    begin('Ω',92)
    path((0,100),(0,100-a),(23-.25*a,100-a),(9,76-a*.6,0,64,0,43),(0,18,19,-z,46,-z),(73,-z,92,18,92,43),
         (92,64,83,76-a*.6,69+.25*a,100-a),(92,100-a),(92,100),(56,100),(56,100-a),
         (70,83-a*.75,92-a,61,92-a,43),(92-a,43-(43-a)*.64,46+(46-a)*.6,a-z,46,a-z),
         (46-(46-a)*.6,a-z,a,43-(43-a)*.64,a,43),(a,61,22,83-a*.75,36,100-a),(36,100))
    end('Ω')
    begin('µ',76)
    path((0,20),(a,20),(a,65),(a,65+(35-a)*.63,23+.5*a,100-a,37,100-a),
         (51-.5*a,100-a,76-a,65+(35-a)*.63,76-a,65),(76-a,20),(76,20),(76,100),(76-a,100),(76-a,90),
         (60-.55*a,99,49,101,36,101),(29,101,a+4,96,a,92),(a,112),(0,112))
    end('µ')
    begin('∞',116)
    path((58,41-.15*a),(71,25,78,21,90,21),(105,21,116,33,116,50),(116,67,105,79,90,79),(78,79,71,75,58,59+.15*a),
         (45,75,38,79,26,79),(11,79,0,67,0,50),(0,33,11,21,26,21),(38,21,45,25,58,41-.15*a))
    seq=[(58-.65*a,50),(45,36+.52*a,38,21+.8*a,27,21+.8*a),(16+u,21+.8*a,.8*a,39,.8*a,50),
         (.8*a,61,16+u,79-.8*a,27,79-.8*a),(38,79-.8*a,45,64-.52*a,58-.65*a,50)]
    path(*seq);path(*flipped(seq,116));end('∞')
    # Music signs share a pitched beam and compact notehead.
    a=choose(3.5,9.6,12)
    for c in '♩♪♫':
        begin(c,86 if c=='♫' else 34 if c=='♩' else 59)
        seq=[(34,0)]
        if c=='♪':seq.extend([(38,12,59,11,57,42),(57-a,42),(57-a,30,43,24,34,21)])
        if c=='♫':
            seq=[(86,0),(86,69),(86,87,52,96,52,79),(52,68,64,62,86-a,62),(86-a,15),(34,26)]
        path(*seq,(34,81),(34,99,0,108,0,91),(0,80,12,74,34-a,74),(34-a,11 if c=='♫' else 0))
        end(c)
    begin('♭',46)
    path((0,2),(a,2),(a,48),(29,34,46,39,46,58),(46,76,23,88,0,101))
    path((a,58),(a,85-a*.4),(26,72,46-a,67,46-a,58),(46-a,48,24,46,a,58))
    end('♭')
    src,adv=g[name('#')]
    obj=deepcopy(src)
    obj.coordinates[:]=[(round((x-pad*16)*.7+pad*16),round(y+(x-adv/2)*.18)) for x,y in obj.coordinates]
    g[name('♯')]=(obj,round(adv*.7+pad*9.6))
    for c,d in zip('¹²³ªº','123AO'):
        width=g[name(d)][1]/16-2*pad
        begin(c,width*.53)
        if c in 'ªº':box(0,62,width*.53,62+stem*.52)
        end(c);add_scaled(c,name(d),0,0,.53)
    for c,top,base in zip('¼½¾⅓⅔⅛⅜⅝⅞','113121357','424338888'):
        begin(c,117);polygon([(20,100),(90,0),(90+stem*.67,0),(20+stem*.67,100)],soft=.21);end(c)
        add_scaled(c,'one.tab' if top=='1' else name(top),0,0,.45)
        add_scaled(c,name(base),117-(g[name(base)][1]/16-2*pad)*.45,55,.45)
    a=stem*.64
    begin('‰',164)
    for x,y in [(0,0),(68,57),(121,57)]:ring(x,y,43,43,choose(3.2,10.5,13.4))
    polygon([(24,100),(86.5,0),(86.5+.7*stem,0),(24+.7*stem,100)],soft=.22);end('‰')
    begin('¦',stem);box(0,-9,stem,40);box(0,60,stem,109);end('¦')
    begin('¨',53);box(0,-4,dot, dot-4);box(53-dot,-4,53,dot-4);end('¨')
    begin('¯',58);box(0,-4,58,stem-4);end('¯')
    tile('´',stem+19,[(19,-8),(19+stem,-8),(stem,15),(0,15)],.45)
    tile('¸',32,[(18,78),(18+stem*.61,78),(stem*.61,110),(0,110)],.37)
    tile('¬',76,[(0,38),(76,38),(76,76),(76-stem,76),(76-stem,38+stem),(0,38+stem)],.32)
    for c in '†‡':
        seq=[(33-a/2,0),(33+a/2,0),(33+a/2,25),(66,25),(66,25+a),(33+a/2,25+a)]
        if c=='‡':seq+=[(33+a/2,75-a),(66,75-a),(66,75),(33+a/2,75),(33+a/2,100),(33-a/2,100),(33-a/2,75),(0,75),(0,75-a),(33-a/2,75-a),(33-a/2,25+a),(0,25+a),(0,25),(33-a/2,25)]
        else:seq+=[(33+a/2,100),(33-a/2,100),(33-a/2,25+a),(0,25+a),(0,25),(33-a/2,25)]
        tile(c,66,seq,.29)
    begin('¶',73)
    path((73,0),(73,100),(73-a,100),(73-a,a),(43,a),(43,100),(43-a,100),(43-a,59),
         (12,59,0,49,0,29),(0,10,12,0,32,0));end('¶')
    begin('¤',98)
    pts=[]
    for i in range(4):
        pts+=rotate([(6,14),(6+a,14-a),(23+a*.4,24-a*.4),(63-a*.4,24-a*.4)],43,50,i*pi/2)
    polygon([(x+6,y) for x,y in pts],soft=.34);oval(25+a,26+a,73-a,74-a,True);end('¤')
    begin('₪',95)
    polygon([(0,100),(0,8),(49,8),(65,24),(65,61),(65-a,61),(65-a,27+a*.4),(46-a*.4,8+a),(a,8+a),(a,100)],soft=.47)
    polygon([(95,8),(95,100),(46,100),(30,84),(30,47),(30+a,47),(30+a,81-a*.4),(49+a*.4,100-a),(95-a,100-a),(95-a,8)],soft=.47)
    end('₪')
    begin('§',71)
    half=[(14,37),(1,24,7,-3,35.5,-3),(55,-3,65,7,66,23),(66-a,23),(65-a,15,55-a*.6,a-3,35.5,a-3),
          (14+a, a-3,14+a,25,27+a*.3,29),(55,39-a*.32,82,43,57,63)]
    path(*half,*flipped(half[1:],71))
    path((19+a*.4,42),(3+a,53,31,55-a*.3,48,61-a*.46),(66-a,51,42,44+a*.28,19+a*.4,42))
    end('§')
    begin('∓',76);polygon(flipped([(x,38+(y-50)*.86) for x,y in cross(76,k)],76),soft=.5);box(0,2,76,2+stem);end('∓')
    begin('⌀',96)
    # Use a diagonal divider between the two circular counters.
    path((76,0),(76+a,0),(76,11),(91,21,96,33,96,50),(96,79,76,99,48,99),(38,99,31,97,24,93),(19,100),(19-a,100),(19,88),
         (6,78,0,65,0,50),(0,21,20,1,48,1),(58,1,65,3,71,6))
    seq=[(69-a,11+a),(32,11+a,10+a,20+a,10+a,50),(10+a,60,14+a,70,24+a*.55,78-a)]
    path(*seq);path(*flipped(seq,96));end('⌀')
    for c in '⏸⏹⏺⏮⏭⏪⏩':
        begin(c,82)
        if c=='⏸':
            for x in [10,52]:box(x,11,x+20,89)
        elif c=='⏹':box(3,12,79,88)
        elif c=='⏺':oval(3,12,79,88)
        else:
            for i in range(2):
                x=43*i
                pts=[(x,18),(x+38,50),(x,82)]
                if c in '⏮⏭':
                    pts=[(4,15),(54,50),(4,85)] if i==0 else [(61,15),(77,15),(77,85),(61,85)]
                polygon(flipped(pts,82) if c in '⏮⏪' else pts,soft=.24)
        end(c)
