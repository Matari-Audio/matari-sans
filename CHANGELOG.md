# Changelog

All notable font iterations from the original Matari Display experiments through Matari Sans Form studies, unified into open-source **Matari Sans**.

## 1.0.0 — Unified Open-Source Release
- **Open-source licensing:** SIL Open Font License 1.1 (`OFL.txt`) for font binaries and designs; MIT (`LICENSE`) for parametric Python sources.
- **Extreme 7-axis range:** Expanded `wght` to `100–1000` (Hairline → UltraBlack) and `wdth` to `35–200` (Compressed → Extended, `>4×` horizontal dynamic range) with optical vertical-stem compression below `wdth 100` and reinforcement above `wdth 100`.
- **Unified optical spacing:** Scaled base sidebearings (`pad`) smoothly with `wdth` (`scale**0.45`), tightened `fit.py` log-separation floor (`-1.55`) to eliminate flat-wall vs overhang gap jumps (`±5%` optical consistency across `35%`, `100%`, and `200%`), and balanced lowercase `i/l/n/h/m/u/k` rhythm.
- **True parallel diagonal geometry (`0.600` → `1.0.0`):** Converted `w, v, x, y` to true `Edge.offset` geometry with optical diagonal thinning across `w, W, v, V, x, X, y, Y` so bold/black weights keep open counters instead of clogging.
- **Modular OpenType rules (`ss03`–`ss06`, `dlig`):**
  - `ss03` / `dlig`: Machined Chevron `KO` (`O.afterK` using true `Edge.offset` parallel walls), `AT` (`A.end` left-panned + `T.afterA` left-overgrown with parallel `5/8` miter; skips `MA`), `LA` (`5/8` mitered foot), `FF` (continuous twin-rail), `RA` (`5/8` shortened leg).
  - `ss06`: Cradled `KO` (`K.beforeO` hugging pure `O`) + `AT` + `LA` + `FF` + `RA`.
  - `ss04`: Word-end auto-skew bookends (`M.end` `\`, `A.end` `\` with full `fit.py` kerning; preserves `MA` joins and leaves `E`/`F`/`T` square).
  - `ss05`: Full Hardware Mode (`ss03` + `ss04`).
  - `ss07`: Sentence-start `A` after `. ! ?` (and optional opening quote) for prose (`calt 0, ss07 1`).
- **Automated Studio cuts & cross-repo sync:** Added `source/studio.py` (`Studio/{Body,Head,Brand}.ttf`) and `source/sync.py` (`make sync`) so site, monorepo, and local system fonts always pull from one canonical build.

## 0.600 — Squarism, Footer Spacing & Optical Diagonals
- Expanded `SQRE` response across the full alphabet and flattened `U` bottom curves.
- Refined `A.mark + T` (`+18u`) and `A.mark + R` (`-13u`) display kerning while preserving `MA` join and `R` leg.
- Rewrote `w, v, x, y, W, V, X, Y` with true parallel `Edge.offset` geometry and optical inner-stroke thinning.

## 0.500 — Google Sans Flex Metric Alignment & ASLT Axis
- Matched Google Sans Flex width, stem weights, and `2125 / -629` vertical metrics on `2200` UPM.
- Set default `ROND = 0` (sharp machine aesthetic).
- Added continuous `ASLT` (`0–100`) variable axis morphing normal horizontal-bar `A` into Matari's `5/8` slanted logo `A`, plus automatic ALL-CAPS `calt` and `ss01`/`ss02`.

## 0.200 – 0.400 — Mixed-Case Parametric Grotesque Foundation
- Built complete mixed-case Latin, lining & tabular figures (`tnum`), `colon.time` (`rclt`), punctuation, audio/UI symbols, `SQRE` axis, and contour-based pairwise kerning (`fit.py`).

## Matari Display 1.000 – 1.200 (Predecessor)
- Established the `5/8` rising ramp DNA (`M`, `A`, `MA` join), mirrored left/right skew concepts, and contextual display interlocks that now live unified inside Matari Sans `1.0.0`.
