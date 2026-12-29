"""Compare near-parallel walls of the exported fonts in the proof."""
from check import desktop, font, loc, Outline, g_diagonals, contours
from fontTools.ttLib import TTFont
from build import OUT, cuts
import io
import numpy as np
import uharfbuzz as hb

def thickness(face,tt,glyph):
    pen=Outline()
    face.draw_glyph_with_pen(tt.getGlyphID(glyph),pen)
    rings=[np.array(r)/16 for r in pen.rings]
    # Sample at regular distances along the perimeter, including the
    # implicit closing segment. Correct winding makes the right normal inward.
    start=np.concatenate(rings)
    delta=np.concatenate([np.roll(r,-1,axis=0)-r for r in rings])
    length=np.linalg.norm(delta,axis=1)
    tangent=delta/np.maximum(.0001,length[:,None])
    normals=np.column_stack((tangent[:,1],-tangent[:,0]))
    samples=np.arange(.5,length.sum(),.9)
    indices=length.cumsum().searchsorted(samples,side='right')
    p=start[indices]+tangent[indices]*(samples-(length.cumsum()-length)[indices])[:,None]
    direction=normals[indices]
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    vector=start-p[:,None,:]
    den=cross(direction[:,None,:],delta)
    den[np.abs(den)<1e-9]=np.nan
    dist=cross(vector,delta)/den
    fit=cross(vector,direction[:,None,:])/den
    dist[~((fit>=0)&(fit<=1)&(dist>.01))]=np.inf
    nearest=dist.argmin(axis=1)
    data=dist.min(axis=1)
    # Ignore ends and forks where the opposite edge is at a steep angle.
    valid=((normals[nearest]*direction).sum(axis=1)<-.92)&np.isfinite(data)
    return np.median(data[valid])

if __name__=='__main__':
    previous=TTFont(OUT/'source/previous.woff2')
    previous.flavor=None
    data=io.BytesIO()
    previous.save(data)
    old=hb.Font(hb.Face(data.getvalue()))
    samples={'Baseline':(400,100,0,35,0,0,0),'Signature':cuts['Signature'],
             'Light square':(160,120,0,72,0,100,0)}
    for label,pt in samples.items():
        for tt,face in [(previous,old),(font,desktop)]:
            vloc=loc(pt)
            face.set_variations(vloc)
            reference=thickness(face,tt,'I')
            ratios={n:round(float(100*thickness(face,tt,n)/reference),1) for n in 'saeobgGOTE'}
            print(label,tt['name'].getDebugName(5),ratios)
        if pt[0]<=245:
            print('G lower left and right at 45 degrees, font units',
                  tuple(round(v,1) for v in g_diagonals(contours('G')[0])))
