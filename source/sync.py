"""Sync built Matari Sans artifacts to local site, monorepo, and system font directories."""
import argparse
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path

from build import OUT
from studio import STUDIO_CUTS, STUDIO_DIR, build_studio

VERSION = '1.0.0'


def sha12(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()[:12]


def git_rev(repo: Path) -> str:
    r = subprocess.run(['git', '-C', str(repo), 'rev-parse', '--short', 'HEAD'], text=True, capture_output=True)
    return r.stdout.strip() or 'unknown'


def sync_site(site_dir: Path, woff2: Path):
    fonts_dir = site_dir / 'public' / 'fonts'
    if not fonts_dir.is_dir():
        print(f'[skip] site fonts dir not found: {fonts_dir}')
        return
    dst = fonts_dir / 'matari-sans.woff2'
    shutil.copy2(woff2, dst)
    print(f'[site] {dst} ({dst.stat().st_size} bytes, sha256:{sha12(dst)})')
    # Keep legacy RELAY URL alias updated so already-deployed web players get the latest font with zero 404s.
    legacy = fonts_dir / 'matari-sans-form-0400.woff2'
    if legacy.exists():
        shutil.copy2(woff2, legacy)
        print(f'[site] {legacy} (synced legacy alias)')


def sync_monorepo(mono_dir: Path):
    studio_dst = mono_dir / 'internal' / 'studio-fonts'
    if not studio_dst.is_dir():
        print(f'[skip] monorepo studio-fonts not found: {studio_dst}')
        return
    if not all((STUDIO_DIR / f'{r}.ttf').exists() for r in STUDIO_CUTS):
        build_studio()
    rows = []
    for role, (w, d, r, o, s, q, a) in STUDIO_CUTS.items():
        src = STUDIO_DIR / f'{role}.ttf'
        dst = studio_dst / f'{role}.ttf'
        shutil.copy2(src, dst)
        print(f'[mono] {dst} ({dst.stat().st_size} bytes, sha256:{sha12(dst)})')
        rows.append(f'| {role} | {w} | {d} | {q} | {o} | {r} | {s} | {a} | `{sha12(dst)}` |')
    rev = git_rev(OUT)
    readme = studio_dst / 'README.md'
    readme.write_text(
        f"# Matari Sans {VERSION} (Studio Instances)\n\n"
        f"Static TrueType instances generated from `Matari-Audio/matari-sans` (`v{VERSION}`, commit `{rev}`) for Matari plugin builds. "
        f"The public MORF kit uses its built-in Google Sans Flex fallback when `MORF_STUDIO_FONT_DIR` is not configured.\n\n"
        f"Refresh from the latest `matari-sans` build or GitHub release with:\n\n"
        f"```sh\npython3 tools/sync-fonts.py\n```\n\n"
        f"Each face matches Google Sans Flex's vertical line metrics (`1.252 em`) with sharp machined terminals (`ROND 0`, `SQRE 0`). "
        f"`Body` and `Head` bake `ASLT 0` (normal horizontal-bar `A`) for Title-case UI labels and prose; "
        f"`Brand` bakes `ASLT 100` (Matari logo slanted `A`) at Black Extended (`wght 900`, `wdth 145`) for ALL-CAPS plugin wordmarks.\n\n"
        f"| Face | wght | wdth | SQRE | opsz | ROND | SPAC | ASLT | SHA-256 |\n"
        f"| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
        + "\n".join(rows) + "\n"
    )
    print(f'[mono] updated {readme}')


def sync_system(vf_ttf: Path):
    font_dir = Path.home() / '.local' / 'share' / 'fonts'
    font_dir.mkdir(parents=True, exist_ok=True)
    dst = font_dir / 'MatariSans-VF.ttf'
    shutil.copy2(vf_ttf, dst)
    print(f'[sys]  {dst} ({dst.stat().st_size} bytes, sha256:{sha12(dst)})')
    if shutil.which('fc-cache'):
        subprocess.run(['fc-cache', '-f', str(font_dir)], check=False)


def main():
    p = argparse.ArgumentParser(description='Sync Matari Sans builds into site, monorepo, and system fonts.')
    p.add_argument('--site', type=Path, default=None, help='Path to matari-audio-site checkout')
    p.add_argument('--monorepo', type=Path, default=Path('/data/dev/projects/matari'), help='Path to matari monorepo')
    p.add_argument('--no-system', action='store_true', help='Skip ~/.local/share/fonts install')
    args = p.parse_args()

    woff2 = OUT / 'MatariSans-VF.woff2'
    vf_ttf = OUT / 'MatariSans-VF.ttf'
    assert woff2.exists() and vf_ttf.exists(), 'Run source/build.py first.'

    if args.site:
        sync_site(args.site, woff2)
    else:
        for candidate in [
            Path('/data/dev/projects/Web/matari-audio-site'),
            Path('/data/dev/projects/matari-audio-site'),
            Path('/data/dev/projects/derpcat-plugins-site'),
        ]:
            if (candidate / 'public' / 'fonts').is_dir():
                sync_site(candidate, woff2)
                break
    if args.monorepo and args.monorepo.exists():
        sync_monorepo(args.monorepo)
    if not args.no_system:
        sync_system(vf_ttf)


if __name__ == '__main__':
    main()
