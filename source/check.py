"""Verify browser and desktop exports in HarfBuzz, including variable spacing."""
from itertools import product,chain
import string
import io
from math import hypot
from fontTools.ttLib import TTFont
from shapely import Polygon,LineString,remove_repeated_points,union_all
from shapely.affinity import translate
from shapely.validation import explain_validity
from fit import Outline
import uharfbuzz as hb
from build import OUT,axes,cuts
from symbols import name
font=TTFont(OUT/'MatariSans-VF.ttf')
desktop=hb.Font(hb.Face((OUT/'MatariSans-VF.ttf').read_bytes()))
webfile=TTFont(OUT/'MatariSans-VF.woff2');webfile.flavor=None;data=io.BytesIO();webfile.save(data)
web=hb.Font(hb.Face(data.getvalue()))
def shape(text,face=desktop,features=None):
    buf=hb.Buffer();buf.add_str(text);buf.guess_segment_properties()
    hb.shape(face,buf,features)
    return [(font.getGlyphName(i.codepoint),p.x_advance) for i,p in zip(buf.glyph_infos,buf.glyph_positions)]
def contours(g,face=desktop):
    p=Outline();face.draw_glyph_with_pen(font.getGlyphID(g),p)
    # Round-off residue on collapsed corner controls is below .005 font units.
    return [remove_repeated_points(Polygon(pts),tolerance=.005) for pts in p.rings if len(pts)>2]
def loc(vals):return {axis[1]:v for axis,v in zip(axes,vals)}
strings=['Matari Audio','MATARI AUDIO','Noon on the horizon.','NAN ANNA NA Nn','minimum rhythm','noononno HOHOOH','gjpqy fj fi ff fl ffi rn m Il1 O0','A quiet mix leaves space for every voice.','“Turn down the reverb.”','Tape 04 / 128 BPM / 02:48.31','Ag To Yo We Ty AV Ma','The quick brown fox jumps over the lazy dog.']
strings.extend(['O0Q Il1 B38 S5 Z2 6G9','GROOVE GOG 07', 'Mix 07 / −12.4 dB / 44.1 kHz', '$69.00   €39   £52', '00:00.00 11:11.11 88:88.88'])
def diagonal_metrics(ring,stem):
    # Each of 2, 6, 7, 9, Z and z has just two long diagonal segments.
    # Compare directions and measure the midpoint separation normal to them.
    edges=[]
    points=list(ring.exterior.coords)
    for (x,y),(u,v) in zip(points,points[1:]):
        if min(abs(x-u),abs(y-v))>70:
            length=hypot(x-u,y-v)
            edges.append((length,(x+u)/2,(y+v)/2,(x-u)/length,(y-v)/length))
    # Compare the two long straight segments of the beam.
    (_,x,y,a,b),(_,u,v,c,d)=sorted(edges,reverse=True)[:2]
    return abs(a*d-b*c),abs((x-u)*(b-d)-(y-v)*(a-c))/(2*stem)

def g_diagonals(g):
    """Thickness along the two lower 45° rays for light G.
    Start below the crossbar. The cap is 1600 units tall.
    """
    left,_,right,_=g.bounds
    x=(left+right)/2
    return tuple(g.intersection(LineString([(x+sign*220,580),(x+sign*1800,-1000)])).length
                 for sign in (-1,1))

def verify():
    assert len(font.getBestCmap())==218
    assert [a for a,b in shape(string.ascii_letters,features={'calt':False})]==list(string.ascii_letters)
    assert [g for g,_ in shape('MA')]==['M.join','A.mark']
    assert shape('Ma')[0][0]=='M'
    assert [g for g,_ in shape('MAtrix')[:2]]==['M','A']
    assert shape('Audio')[0][0]=='A'
    assert shape('AUv2')[0][0]=='A'
    assert shape('KORRELATE')[6][0]=='A.mark'
    assert shape('RELAY')[3][0]=='A.mark'
    assert shape('AUDIO')[0][0]=='A.mark'
    # Also test ss03 (Chevron KO + AT + LA + FF + RA), ss04 (M.end / A.end), ss05 (combined), ss06 (Cradled KO).
    assert [g for g,_ in shape('KORRELATE',features={'ss03':True})][:2]==['K','O.afterK']
    assert [g for g,_ in shape('KORRELATE',features={'ss03':True})][5:8]==['L','A.end','T.afterA']
    assert [g for g,_ in shape('RELAY',features={'ss03':True})][2:4]==['L.join','A.mark']
    assert [g for g,_ in shape('RATE',features={'ss03':True})][:3]==['R','A.end','T.afterA']
    assert [g for g,_ in shape('ATTACK',features={'ss03':True})][:3]==['A.end','T.afterA','T']
    assert [g for g,_ in shape('MATARI',features={'ss03':True})][:3]==['M.join','A.mark','T']
    assert [g for g,_ in shape('KORRELATE',features={'ss06':True})][:2]==['K.beforeO','O']
    assert [g for g,_ in shape('KORRELATE',features={'ss06':True})][5:8]==['L','A.end','T.afterA']
    assert [g for g,_ in shape('BUFFR',features={'ss03':True})][2:4]==['F.join','F']
    assert [g for g,_ in shape('DRAMA',features={'ss03':True})][1:3]==['R.join','A.mark']
    assert [g for g,_ in shape('MAXIMUM',features={'ss04':True})][-1]=='M.end'
    assert [g for g,_ in shape('ULTRA',features={'ss04':True})][-1]=='A.end'
    assert [g for g,_ in shape('DRAMA',features={'ss04':True})][-2:]==['M.join','A.mark']
    assert [g for g,_ in shape('EFFECT',features={'ss04':True})][0]=='E'
    assert [g for g,_ in shape('EFFECT',features={'ss04':True})][-1]=='T'
    assert [g for g,_ in shape('KORRELATE',features={'ss05':True})][:2]==['K','O.afterK']
    assert [g for g,_ in shape('KORRELATE',features={'ss05':True})][5:8]==['L','A.end','T.afterA']
    assert [g for g,_ in shape('MAXIMUM',features={'ss05':True})][-1]=='M.end'
    assert [g for g,_ in shape('RATE',features={'ss02':True})][1:3]==['A.norm','T']
    # Verify ss07 converts sentence-start A after . ! ? (and quotes) to A.mark while keeping DAW/AU normal.
    s7=[g for g,_ in shape('Hello. Audio! “All good?” DAW AU.',features={'calt':False,'ss07':True}) if g in ('A','A.mark')]
    assert s7==['A.mark','A.mark','A','A'],s7
    assert shape('MA',features={'calt':False})[0][0]=='M'
    assert shape('A',features={'ss01':True})[0][0]=='A.mark'
    assert shape('KORRELATE',features={'ss02':True})[6][0]=='A.norm'
    assert [g for g,_ in shape('MA',features={'ss02':True})]==['M','A.norm']
    # Verify ASLT=100 kerning stays exact even when SQRE=100 and calt is disabled.
    desktop.set_variations({'wght':1000,'wdth':200,'ROND':0,'opsz':72,'SQRE':100,'ASLT':100,'SPAC':0})
    for pair in ('AO','OA','AT','TA'):
        a_aslt=shape(pair,features={'calt':False})
        a_mark=shape(pair,features={'calt':True})
        assert sum(x for _,x in a_aslt)==sum(x for _,x in a_mark),(pair,a_aslt,a_mark)
    # Verify ASLT axis morphs A smoothly from normal horizontal bar (0) to logo slanted bar (100).
    desktop.set_variations({'wght':565,'opsz':64,'ROND':0,'ASLT':0})
    a0=contours('A')
    desktop.set_variations({'wght':565,'opsz':64,'ROND':0,'ASLT':50})
    a50=contours('A')
    desktop.set_variations({'wght':565,'opsz':64,'ROND':0,'ASLT':100})
    a100=contours('A')
    assert a0!=a50 and a50!=a100 and a0!=a100
    assert all(r.is_valid for rings in (a0,a50,a100) for r in rings)
    assert shape('a:1')[1][0]=='colon'
    for tab in (False,True):
        assert shape('1:2',features={'tnum':tab})[1][0]=='colon.time'
    assert [a.axisTag for a in font['fvar'].axes]==[a[1] for a in axes]
    changed='ABCD GJOPQRSUVW abcdefghijmnopqrstuvwy 0235689 %$&@?€£¢°∞Ω©®•.:'.replace(' ','')
    def xy(c,v):
        desktop.set_variations({'wght':565,'opsz':64,'ROND':26,'SQRE':v,'ASLT':0})
        return contours(name(c))
    for c in changed+'MINETFLlZz7':
        assert (xy(c,0)!=xy(c,100))==(c in changed),c
    widths=[]
    for width in (35,100,200):
        desktop.set_variations({'wght':510,'wdth':width,'SQRE':85,'ASLT':0})
        widths.append(sum(adv for g,adv in shape('Matari Audio 069')))
    assert widths[0]<.65*widths[1] and widths[2]>1.60*widths[1],widths
    print('Width advances',widths,'at 35/100/200, weight 510')
    # The G return used to gain too much weight between SQRE masters.
    # Sample diagonals independently of the more expensive pair matrix.
    ratios=[]
    for d,r,o,sq in product([65,84,100,120,150],[0,35,100],[16,72],[65,78,100]):
        pt=loc((160,d,r,o,0,sq,0))
        for face in (desktop,web):
            face.set_variations(pt)
            left,right=g_diagonals(contours('G',face)[0])
            ratios.append(right/left)
            assert abs(1-right/left)<.18,(pt,left,right)
    print('G lower right/left, light cuts',min(ratios),max(ratios))
    # Verify A across all weight/width/roundness/ASLT combinations.
    for w,d,r,o,aslt in product([100,400,650,1000],[35,100,200],[0,35,100],[16,72],[0,50,100]):
        pt=loc((w,d,r,o,0,0,aslt))
        desktop.set_variations(pt)
        rings=contours('A')
        assert len(rings)==2 and all(rg.is_valid for rg in rings),(pt,'A invalid')
        assert rings[0].contains(rings[1]),(pt,'A hole outside outer')
    # Pair both endpoints with interpolated weights and widths.
    settings=list(product([100,400,650,1000],[35,100,200],[0,35,100],[16,72],[0,100],[0]))
    settings.extend(product([245,525,825],[50,82,125,175],[18,67],[23,54],[58],[0,50,100]))
    settings.extend((*pt[:4],pt[5],pt[6]) for pt in cuts.values())
    errors={};lowest=(1e7,'');checked=0
    # Check the on-curve node where each terminal meets its adjoining
    # cubic. Indices refer to the compatible TrueType point sequence.
    joins={'C':(9,57,66),'G':(9,),'c':(9,57,66),'e':(24,33),'g':(34,43)}
    digits={name(c) for c in string.digits}
    tabs={g+'.tab' for g in digits}
    names=set(string.ascii_letters)|digits|tabs|{'M.join','M.end','A.norm','A.mark','A.end','T.afterA','L.join','R.join','F.join','K.beforeO','O.afterK','colon.time','dollar'}
    walls={}
    for i,combo in enumerate(settings):
        params=loc((*combo[:4],-12,combo[4],combo[5]))
        desktop.set_variations(params);web.set_variations(params)
        for sample in strings:
            seq=shape(sample)
            assert seq==shape(sample,web) and not any(g=='.notdef' for g,x in seq)
        tabular={'tnum':True}
        assert len({adv for g,adv in shape('0123456789',features=tabular)})==1
        assert len({adv for g,adv in shape('0123456789',features={'kern':False})})>1
        times=['00:00.00','11:11.11','88:88.88','02:48.31']
        assert len({sum(a for g,a in shape(text,face,tabular)) for face in (desktop,web) for text in times})==1
        ink={};bounds={}
        for g in font.getGlyphOrder():
            if g=='space':continue
            if g not in names and i%6:continue
            rings=contours(g)
            for index,r in enumerate(rings):
                if not r.is_valid:errors.setdefault(g,(params,explain_validity(r)));continue
                if r.bounds[1]<-629 or r.bounds[3]>2125:errors.setdefault(g,(params,'outside metrics'))
                parents=[q for q in rings if r is not q and q.is_valid and q.contains(r)]
                if r.exterior.is_ccw!=bool(len(parents)%2):errors.setdefault(g,(params,'winding'))
                if any(r.exterior.intersects(q.exterior) for q in rings[:index]):errors.setdefault(g,(params,'cross'))
            if g in names:
                # A glyph may have several disconnected exterior contours.
                # Measure the gap to every component, including both dot and stem.
                ink[g]=union_all([r for r in rings if not r.exterior.is_ccw])
                bounds[g]=ink[g].bounds
        stemwidth=bounds['I'][2]-bounds['I'][0]
        if params['wght']<=245 and params['wdth']>=65 and params['SQRE']>=65:
            left,right=g_diagonals(ink['G'])
            assert abs(right/left-1)<.16 or abs(right-left)<12,(params,'G diagonal imbalance',left,right)
        for g in ('O','Q','B','R','o','b','d','p','q','g','a','e','zero','four','six','eight','nine'):
            rings=contours(g)
            wall=min(a.exterior.distance(b.exterior) for j,a in enumerate(rings) for b in rings[:j])/stemwidth
            walls[g]=min(wall,walls.get(g,1))
            assert wall>.54,(params,g,wall)
        for g in ('two','six','seven','nine','Z','z'):
            error,weight=diagonal_metrics(ink[g],stemwidth)
            assert error<.012 and .91<weight<1.03,(g,params,error,weight)
        # Confirm that the straight sides of N have not acquired a shear.
        for x in (bounds['N'][0],bounds['N'][2]):
            ys=[b for a,b in ink['N'].exterior.coords if abs(x-a)<.01]
            assert max(ys)-min(ys)>1050,(combo,ys)
        # Check the two N diagonals directly where flat terminals expose
        # the analytic intersections. Curved corners have extra points.
        if params['ROND']==0:
            pts=list(ink['N'].exterior.coords)
            stem=pts[2][0]-pts[0][0]
            beam=LineString(pts[2:4]).distance(LineString(pts[7:9]))
            assert .91<=beam/stem<=.985,(params,'N beam',beam/stem)
        O,Q=contours('O'),contours('Q')
        crown=lambda rings:rings[0].bounds[3]-rings[1].bounds[3]
        assert max(abs(crown(O)-crown(rings)) for rings in (Q,contours('zero')))<.1,(params,'O/Q/0 crown')
        for char in 'ij':
            dot,stem=contours(char)
            assert ink[char].covers(dot) and ink[char].covers(stem),(params,char,'incomplete pair geometry')
            assert dot.distance(stem)>=110,(params,char,'dot clearance')
        if params['ROND']>0:
            gs=font.getGlyphSet(location=params)
            for glyph,nodes in joins.items():
                outline=gs[glyph]._getGlyphInstance()
                for index in nodes:
                    assert outline.flags[index]&1
                    (x,y),(a,b),(u,v)=outline.coordinates[index-1:index+2]
                    assert max(abs(x-a),abs(u-a))<.001 and (b-y)*(v-b)>0,(glyph,index,params)
        previous=shape('Matari Audio')
        cache={}
        normal=((a,b,False) for a,b in product(string.ascii_letters+string.digits,repeat=2))
        tab=((a,b,True) for a,b in product(string.digits,repeat=2))
        for a,b,tabular in chain(normal,tab):
            (l,adv),(r,_)=shape(a+b,features={'tnum':tabular})
            gap=adv+bounds[r][0]-bounds[l][2]
            if gap<125:
                if (r,adv) not in cache:cache[r,adv]=translate(ink[r],xoff=adv)
                gap=ink[l].distance(cache[r,adv])
            lowest=min(lowest,(gap,str((l,r,params))))
            if gap<=0:errors.setdefault((l,r),(params,'adjacent collision'))
            checked+=1
        desktop.set_variations({**params,'SPAC':80})
        assert all(a==b and abs(j-k-202)<=1 for (a,k),(b,j) in zip(previous,shape('Matari Audio'),strict=True))
    for n in ['three','five','six','nine']:
        a,b=[font.getGlyphSet(location={'ROND':r,'wght':650})[n]._getGlyphInstance() for r in (0,100)]
        assert a.coordinates!=b.coordinates,n
    print(len(settings),'axis settings,',checked,'pairs at minimum spacing. Minimum gap',lowest)
    print("Minimum wall/stem ratios",{n:round(v,3) for n,v in walls.items()})
    if errors:raise ValueError(errors)
if __name__=='__main__':verify()
