"""Instantiate calibrated static Studio faces (Body, Head, Brand) for Matari plugin builds."""
from hashlib import sha256
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from build import OUT, axes

STUDIO_CUTS = {
    'Body':  (540, 108, 0, 16, 0, 0, 0),
    'Head':  (745, 120, 0, 32, 0, 0, 0),
    'Brand': (900, 145, 0, 72, 0, 0, 100),
}

STUDIO_DIR = OUT / 'Studio'


def build_studio():
    vf_path = OUT / 'MatariSans-VF.ttf'
    STUDIO_DIR.mkdir(exist_ok=True)
    tags = [a[1] for a in axes]
    results = {}
    for role, values in STUDIO_CUTS.items():
        font = TTFont(vf_path)
        loc = dict(zip(tags, values, strict=True))
        static = instantiateVariableFont(font, loc, inplace=False)
        for rec in static['name'].names:
            if rec.nameID == 1:
                rec.string = 'Matari Sans'.encode(rec.getEncoding())
            elif rec.nameID == 2:
                rec.string = role.encode(rec.getEncoding())
            elif rec.nameID == 4:
                rec.string = f'Matari Sans {role}'.encode(rec.getEncoding())
            elif rec.nameID == 6:
                rec.string = f'MatariSans-{role}'.encode(rec.getEncoding())
        out_path = STUDIO_DIR / f'{role}.ttf'
        static.save(out_path)
        # Re-open to verify binary integrity
        check = TTFont(out_path)
        assert 'fvar' not in check and len(check.getGlyphOrder()) >= 220
        digest = sha256(out_path.read_bytes()).hexdigest()[:12]
        results[role] = (out_path, out_path.stat().st_size, digest)
        print(f'Studio/{role}.ttf: {out_path.stat().st_size} bytes (sha256:{digest})')
    return results


if __name__ == '__main__':
    build_studio()
