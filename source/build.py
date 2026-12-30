from pathlib import Path
from itertools import product
from copy import deepcopy
from fontTools.fontBuilder import FontBuilder
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from draw import letters,weights
from fit import fit_pairs
from symbols import cmap_extra,name
import string

OUT=Path(__file__).resolve().parent.parent
axes=[('Weight','wght',100,400,1000),('Width','wdth',35,100,200),
      ('Roundness','ROND',0,0,100),('Optical size','opsz',16,16,72),
      ('Spacing','SPAC',-12,0,80),('Squareness','SQRE',0,0,100),
      ('A slant','ASLT',0,0,100)]
cuts={'Thin':(100,100,0,55,0,0,0),'Light':(240,100,0,55,0,0,0),
      'Regular':(400,100,0,16,0,0,0),'Medium':(500,100,0,36,0,0,0),
      'SemiBold':(600,100,0,24,0,0,0),'Bold':(700,100,0,24,0,0,0),
      'Heavy':(850,100,0,72,0,0,0),'UltraBlack':(1000,100,0,72,0,0,0),
      'Display':(740,100,0,72,0,0,0),'Compressed':(520,35,0,55,0,65,0),
      'Narrow':(540,65,0,32,2,0,0),'Wide':(510,150,0,64,0,0,0),
      'Extended':(600,200,0,72,0,75,0),'Soft':(530,100,100,48,0,0,0),
      'Signature':(600,100,20,64,0,65,100),'Square':(540,100,14,72,0,100,0),
      'Condensed':(520,65,12,55,0,75,0),'Chonk':(820,150,18,72,0,85,0),
      'Fine':(210,86,0,55,0,40,0),'Text':(400,100,0,16,8,0,0),
      'Round':(540,104,100,48,0,0,0)}

def sidebearing_adjust(n):
    """Optical sidebearing trim in cap units, calibrated to Google Sans Flex."""
    if n in ('A','A.norm'):return -4.2,-4.2
    if n=='A.mark':return -4.2,1.6
    if n=='A.end':return 1.6,-4.2
    if n in ('V','W','Y'):return -4.4,-4.4
    if n=='X':return -4.0,-4.0
    if n in ('T','T.afterA'):return -3.2,-3.2
    if n=='S':return -2.2,-2.2
    if n=='J':return -3.2,1.4
    if n in ('K','K.beforeO'):return 2.0,-4.2
    if n in ('R','R.join'):return 2.0,-3.4
    if n in ('P','B'):return 2.0,-2.0
    if n in ('L','L.join'):return 2.0,-2.8
    if n in ('E','F','F.join'):return 2.0,-0.4
    if n in ('H','I','N'):return 2.2,2.2
    if n in ('M','M.join','M.end'):return 1.2,1.2
    if n=='D':return 2.0,-1.2
    if n in ('O','Q','O.afterK'):return -0.8,-0.8
    if n=='C':return -0.8,-2.0
    if n=='G':return -0.8,-2.0
    if n=='U':return 0.8,0.8
    if n=='Z':return -1.4,-1.4
    if len(n)==1 and n.islower():
        if n in 'vwxy':return -4.6,-4.6
        if n=='l':return 0.0,0.0
        if n=='i':return -0.6,-0.6
        if n=='j':return -2.8,0.6
        if n=='k':return 0.8,-2.0
        if n=='r':return 1.0,-3.0
        if n=='f':return -2.0,-2.4
        if n=='t':return -2.0,-1.6
        if n=='s':return -2.4,-2.2
        if n=='z':return -1.8,-1.8
        if n=='c':return -1.6,-2.4
        if n=='e':return -1.6,-1.6
        if n=='o':return -1.6,-1.6
        if n=='a':return -1.8,0.6
        if n in 'bp':return 1.0,-1.6
        if n in 'dqg':return -1.6,1.0
        if n in 'nh':return 0.0,-0.3
        if n=='u':return -0.3,0.0
        if n=='m':return 0.0,-0.3
    if n=='seven':return 1.5,-2.0
    if n in ('two','three','five','six','nine','eight','four'):return -1.2,-1.2
    if n=='zero':return -0.6,-0.6
    if n=='one':return -2.0,2.0
    return 0,0

def master(w,d,r,o,square):
    g,pad=letters(w,d,r,o,square)
    fb=FontBuilder(2200,isTTF=True)
    fb.font['head'].fontRevision=1.0
    fb.setupGlyphOrder(list(g))
    cmap={ord(ch):name(ch) for ch in string.ascii_letters+string.digits+string.punctuation+' '}
    cmap.update(cmap_extra());cmap.update({160:'space',8217:'quotesingle'})
    assert not set(cmap.values())-g.keys()
    fb.setupCharacterMap(cmap)
    # Modulate the side space of each edge, before computing exceptions.
    # Keep the underlying rhythm if a layout engine disables kerning.
    metrics={}
    sb_scale=min(1.0,max(0.55,(pad-1.2)/5.2))*((d/100)**.25)
    for n,(glyph,adv) in g.items():
        lft,rgt=sidebearing_adjust(n)
        lft*=sb_scale;rgt*=sb_scale
        dx=round(lft*16)
        if dx:glyph.coordinates.translate((dx,0))
        glyph.recalcBounds(None)
        metrics[n]=(adv+dx+round(rgt*16),glyph.xMin)
    fb.setupGlyf({n:obj for n,(obj,adv) in g.items()})
    fb.setupHorizontalMetrics(metrics)
    # Match Google Sans Flex's vertical line metrics (asc 0.966, desc -0.286 em)
    # so line heights and UI box layouts match 1:1 in both browsers and plugins.
    fb.setupHorizontalHeader(ascent=2125,descent=-629)
    fb.setupNameTable(dict(familyName='Matari Sans',styleName='Regular',fullName='Matari Sans Regular',psName='MatariSans-Regular',
                           version='Version 1.000',uniqueFontIdentifier='MatariSans;1.000',
                           licenseDescription='SIL Open Font License, Version 1.1',
                           licenseInfoURL='https://openfontlicense.org',
                           copyright='Copyright (c) 2026 Dolmen Gate Media LLC (Matari Audio)',
                           description='Matari Sans — open-source 7-axis parametric variable grotesque with optical diagonals and modular interlocks.'))
    fb.setupOS2(version=4,sTypoAscender=2125,sTypoDescender=-629,usWinAscent=2125,usWinDescent=629,
                sCapHeight=1600,sxHeight=round(16*(71.2+1.4*(72-o)/56)),usWeightClass=w,fsSelection=0xc0)
    fb.setupPost();fb.setupMaxp()
    raw_pairs={}
    for a,b,v in fit_pairs(fb.font,pad):
        # Prevent a pair of opposing overhangs from swallowing a stem.
        if a[0].islower() or b[0].islower():
            v=max(v,-14*d/100)
        raw_pairs[(a,b)]=round(16*v)
    # Optical balance for the signature logo A (A.mark) in MATARI AUDIO at display scale.
    ws=.7+.3*d/100
    raw_pairs[('A.mark','T')]=raw_pairs.get(('A.mark','T'),0)+round(14*ws)
    raw_pairs[('A.mark','R')]=raw_pairs.get(('A.mark','R'),0)-round(10*ws)
    # Twin-rail FF lock (ss03/ss06): pull F directly onto F.join's extended top & middle bars.
    raw_pairs[('F.join','F')]=-round((pad*1.12)*16)
    fea_head="""languagesystem DFLT dflt; languagesystem latn dflt;
        @upper=[A A.norm A.mark A.end B C D E F F.join G H I J K K.beforeO L L.join M M.join M.end N O O.afterK P Q R R.join S T T.afterA U V W X Y Z];
        @lower=[a b c d e f g h i j k l m n o p q r s t u v w x y z];
        @letters=[@upper @lower];
        lookup ma_join {
            ignore sub M' A @lower;
            sub M' A by M.join;
            sub M.join A' by A.mark;
        } ma_join;
        lookup caps_a {
            ignore sub A' @upper @lower;
            ignore sub @upper A' @lower;
            sub @upper A' by A.mark;
            sub A' @upper by A.mark;
        } caps_a;
        lookup at_interlock {
            ignore sub M.join A.mark' T;
            ignore sub A.mark' T @lower;
            sub A.mark' T by A.end;
            sub A.end T' by T.afterA;
        } at_interlock;
        lookup interlocks_chevron {
            ignore sub K O' @lower;
            ignore sub L' A.mark @lower;
            ignore sub R' A.mark @lower;
            ignore sub F' F @lower;
            sub K O' by O.afterK;
            sub L' A.mark by L.join;
            sub R' A.mark by R.join;
            sub F' F by F.join;
        } interlocks_chevron;
        lookup interlocks_cradled {
            ignore sub K' O @lower;
            ignore sub L' A.mark @lower;
            ignore sub R' A.mark @lower;
            ignore sub F' F @lower;
            sub K' O by K.beforeO;
            sub L' A.mark by L.join;
            sub R' A.mark by R.join;
            sub F' F by F.join;
        } interlocks_cradled;
        lookup bookend_end {
            ignore sub M' @letters;
            ignore sub A.mark' @letters;
            ignore sub M.join A.mark';
            sub @upper M' by M.end;
            sub @upper A.mark' by A.end;
        } bookend_end;
        @sentence_end=[period exclam question];
        @open_quote=[quotedbl quotedblleft quoteleft];
        lookup sentence_a {
            sub @sentence_end space A' by A.mark;
            sub @sentence_end space @open_quote A' by A.mark;
        } sentence_a;
        feature calt {
            lookup ma_join;
            lookup caps_a;
        } calt;
        feature ss01 { sub A by A.mark; } ss01;
        feature ss02 { sub M.join by M; sub M.end by M; sub A by A.norm; sub A.mark by A.norm; sub A.end by A.norm; sub T.afterA by T; } ss02;
        feature ss03 { lookup at_interlock; lookup interlocks_chevron; } ss03;
        feature ss04 { lookup bookend_end; } ss04;
        feature ss05 { lookup at_interlock; lookup interlocks_chevron; lookup bookend_end; } ss05;
        feature ss06 { lookup at_interlock; lookup interlocks_cradled; } ss06;
        feature ss07 { lookup sentence_a; } ss07;
        feature dlig { lookup at_interlock; lookup interlocks_chevron; } dlig;
        @proportional=[zero one two three four five six seven eight nine];
        @tabular=[zero.tab one.tab two.tab three.tab four.tab five.tab six.tab seven.tab eight.tab nine.tab];
        @digits=[@proportional @tabular];
        feature rclt { sub @digits colon' @digits by colon.time; } rclt;
        feature tnum { sub @proportional by @tabular; } tnum;
        feature kern { """
    def attach_features(font,pair_map):
        lines=[f'pos {a} {b} {val};' for (a,b),val in pair_map.items()]
        addOpenTypeFeaturesFromString(font,fea_head+' '.join(lines)+' } kern;')
    attach_features(fb.font,raw_pairs)
    return fb.font,raw_pairs,attach_features

def compile_family():
    ds=DesignSpaceDocument()
    for n,tag,lo,base,hi in axes:ds.addAxisDescriptor(name=n,tag=tag,minimum=lo,default=base,maximum=hi)
    def location(vals):return {axis[0]:v for axis,v in zip(axes,vals)}
    sig={}
    for j,pt in enumerate(product(weights,[35,65,100,150,200],[0,35,100],[16,72],[0,100])):
        font,raw_pairs,attach_features=master(*pt)
        if pt==(400,100,0,16,0):default=font
        for g in font.getGlyphOrder():
            shape=font['glyf'][g]
            info=getattr(shape,'endPtsOfContours',[]),getattr(shape,'flags',[])
            assert sig.setdefault(g,info)==info,(pt,g)
        ds.addSourceDescriptor(name=f'm{j}',font=font,location=location((*pt[:4],0,pt[4],0)))
        # Build ASLT=100 master for every SQRE level by swapping A with A.mark + its kerning.
        # Every other glyph stays identical so varLib only adds ASLT deltas to A & A pairs.
        am=deepcopy(font)
        am['glyf']['A']=deepcopy(am['glyf']['A.mark'])
        am['hmtx'].metrics['A']=am['hmtx'].metrics['A.mark']
        del am['GPOS'],am['GSUB']
        swapped={}
        for (a,b),val in raw_pairs.items():
            if a=='A' or b=='A':
                ka='A.mark' if a=='A' else a
                kb='A.mark' if b=='A' else b
                swapped[(a,b)]=raw_pairs.get((ka,kb),val)
            else:
                swapped[(a,b)]=val
        attach_features(am,swapped)
        ds.addSourceDescriptor(name=f'aslt{j}',font=am,location=location((*pt[:4],0,pt[4],100)))
    for sp in [-12,80]:
        font=deepcopy(default);metrics=font['hmtx'].metrics
        for glyph,(adv,lsb) in metrics.items():metrics[glyph]=(adv+round(sp*2.2),lsb)
        ds.addSourceDescriptor(name=f'space{sp}',font=font,location=location((400,100,0,16,sp,0,0)))
    for label,vals in cuts.items():
        ds.addInstanceDescriptor(name=label,styleName=label,location=location(vals))
    print('Built',len(ds.sources),'sources',flush=True)
    vf,_,_=build(ds,optimize=False)
    vf.save(OUT/'MatariSans-VF.ttf')
    vf.flavor='woff2';vf.save(OUT/'MatariSans-VF.woff2')
    print(len(vf.getGlyphOrder()),'glyphs,',len(vf.getBestCmap()),'characters')
if __name__=='__main__':compile_family()
