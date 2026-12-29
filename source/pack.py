"""Generate installable cuts and a reproducible archive."""
from build import OUT,cuts
from check import font,desktop,web,shape,strings,loc
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib import TTFont
from fontTools.misc.roundTools import otRound
from zipfile import ZipFile,ZIP_DEFLATED
import uharfbuzz as hb
import sys
def statics():
    output=OUT/'Static'
    output.mkdir(exist_ok=True)
    for name,pt in cuts.items():
        location=loc(pt)
        inst=instantiateVariableFont(font,location)
        assert 'fvar' not in inst and 'gvar' not in inst
        family='Matari Sans Static '+name
        postscript='MatariSansStatic-'+name
        for num,val in [(1,family),(2,'Regular'),(3,'1.000;'+postscript),(4,family),(6,postscript),(16,'Matari Sans Static'),(17,name)]:
            for pl,enc,language in [(3,1,1033),(1,0,0)]:inst['name'].setName(val,num,pl,enc,language)
        dest=output/(postscript+'.ttf')
        inst.save(dest)
        static=TTFont(dest);face=hb.Font(hb.Face(dest.read_bytes()))
        # Static TrueType points are integers. Compare to the original
        # interpolated points after the same TrueType rounding operation.
        for glyph in static.getGlyphOrder():
            expected=inst['glyf'][glyph].getCoordinates(inst['glyf'])[0]
            saved=static['glyf'][glyph].getCoordinates(static['glyf'])[0]
            assert [(otRound(x),otRound(y)) for x,y in expected]==list(saved),(name,glyph)
        assert static['head'].yMax<=static['OS/2'].usWinAscent and -static['head'].yMin<=static['OS/2'].usWinDescent
        desktop.set_variations(location);web.set_variations(location)
        for text in strings:
            for features in (None,{'tnum':True}):
                expected=shape(text,desktop,features)
                assert expected==shape(text,web,features)
                actual=shape(text,face,features)
                assert all(n==m and abs(a-b)<=1 for (n,a),(m,b) in zip(actual,expected,strict=True)),(name,text,actual,expected)
    print(len(cuts),'static cuts matched TTF and WOFF2 shaping.')
def archive():
    files=sorted(f for f in OUT.rglob('*') if f.is_file() and '.git' not in f.parts and f.suffix in {'.svg','.html','.ttf','.woff2','.txt','.py','.md'})
    path=OUT/'Matari-Sans.zip'
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(OUT))
    with ZipFile(path) as z:
        assert not z.testzip()
        for p in files:assert z.read(p.relative_to(OUT).as_posix())==p.read_bytes()
    print(len(files),'archive entries verified.')
if __name__=='__main__':
    if '--archive-only' not in sys.argv:statics()
    archive()
