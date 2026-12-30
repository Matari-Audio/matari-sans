"""Measure against the exported outline, including the round terminals."""
from fontTools.pens.basePen import BasePen

class Outline(BasePen):
    def __init__(self):
        super().__init__(None)
        self.rings=[]
    def _moveTo(self,p):
        self.rings.append([tuple(round(x,7) for x in p)])
    def _lineTo(self,p):
        self.rings[-1].append(tuple(round(x,7) for x in p))
    def _qCurveToOne(self,c,p):
        a=self.rings[-1][-1]
        for i in range(1,9):
            t=i/8
            self._lineTo(tuple((1-t)**2*a[n]+2*t*(1-t)*c[n]+t*t*p[n] for n in (0,1)))
    def _closePath(self):pass

def fit_pairs(font,pad):
    """Space the actual facing contours. Compare a broad pair of walls with
    a brief contact at a pointed tip using a log average over the cap height.
    A second, hard limit keeps even the closest approach open.
    """
    import numpy as np
    figures=set("zero one two three four five six seven eight nine".split())
    names=[g for g in font.getGlyphOrder() if len(g)==1 or g in ("M.join","M.end","A.norm","A.mark","A.end","T.afterA","L.join","R.join","F.join","K.beforeO","O.afterK") or g in figures]
    # Include every segment endpoint within its half-unit band, plus the
    # intersections of straight and flattened quadratic edges with band edges.
    bands=280
    sides=np.full((len(names),2,bands),-1000.)
    for j,name in enumerate(names):
        p=Outline();font['glyf'][name].draw(p,font['glyf'])
        for ring in p.rings:
            xy=np.array(ring)/16
            x,y=xy.T
            u,v=np.roll(xy,1,axis=0).T
            y=y*2+64;v=v*2+64
            lo=np.floor(np.minimum(y,v)).astype(int)+1
            steps=np.maximum(0,np.ceil(np.maximum(y,v)).astype(int)-lo)
            edge=np.repeat(np.arange(len(lo)),steps)
            yy=lo[edge]+np.arange(len(edge))-(np.cumsum(steps)-steps)[edge]
            xx=x[edge]+(u[edge]-x[edge])*(yy-y[edge])/(v[edge]-y[edge])
            bins=np.clip(np.r_[y.astype(int),yy,yy-1],0,bands-1)
            xx=np.r_[x,xx,xx]
            np.maximum.at(sides[j,0],bins,xx)
            np.maximum.at(sides[j,1],bins,-xx)
    # Expand each facing edge by a disc. This measures sloped and curved
    # gaps normal to the stroke and protects the ends of horizontal bars.
    radius=pad-.15+max(0,5-pad)*.30
    enlarged=sides.copy()
    for k in range(int(radius*2)+1):
        dx=(radius**2-(k/2)**2)**.5
        enlarged[:,:,k:]=np.maximum(enlarged[:,:,k:],sides[:,:,:bands-k]+dx)
        enlarged[:,:,:bands-k]=np.maximum(enlarged[:,:,:bands-k],sides[:,:,k:]+dx)
    separation=enlarged[:,None,0]+enlarged[None,:,1]
    peak=separation.max(axis=2)
    opt=1.45*np.log(np.exp((separation-peak[:,:,None])/1.45).mean(axis=2))
    shift=peak+np.maximum(opt,-1.55)
    for i,a in enumerate(names):
        advance=font['hmtx'][a][0]/16
        for j,b in enumerate(names):
            # The n/o reference rhythm lives in the sidebearings. Only
            # fit diagonals, projections and exceptional mixed pairs.
            # Variable kerning applies to the proportional figures, with
            # separate tabular glyphs retaining their exact cell widths.
            if a in figures and b in figures:
                yield a,b,max(-9,shift[i,j]-advance)*.73
            elif a[0].isupper() and b[0].isupper() or a[0] in "TVWYFP" or a in "rvwxyf" or b in "VWY":
                yield a,b,shift[i,j]-advance
