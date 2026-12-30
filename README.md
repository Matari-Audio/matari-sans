# Matari Sans

Open-source, 7-axis parametric variable grotesque built for audio software, hardware-inspired UI, and display typography — created by [Matari Audio](https://matari-audio.com) (Dolmen Gate Media LLC).

Licensed under the **SIL Open Font License 1.1** ([OFL.txt](OFL.txt)). Parametric Python build scripts in `source/` are licensed under **MIT** ([LICENSE](LICENSE)).

---

## Variable Axes

| Tag | Name | Range | Default | Role |
|---|---|---|---|---|
| `wght` | Weight | `100` – `1000` | `400` | Hairline to poster UltraBlack |
| `wdth` | Width | `35` – `200` | `100` | Ultra-compressed to extended, with optical vertical-stem scaling |
| `ROND` | Roundness | `0` – `100` | `0` | Sharp machine terminals (`0`) to soft rounded (`100`) |
| `opsz` | Optical size | `16` – `72` | `16` | Text legibility (`16`) to tight display (`72`) |
| `SPAC` | Spacing | `-12` – `80` | `0` | Variable tracking in thousandths of an em |
| `SQRE` | Squareness | `0` – `100` | `0` | Circular bowls (`0`) to full squarism across alphabet & flatter `U` (`100`) |
| `ASLT` | A Slant | `0` – `100` | `0` | Normal symmetric horizontal-bar `A` (`0`) to Matari `5/8` slanted logo `A` (`100`) |

---

## OpenType Features (Modular Rules)

All rules are real OpenType `GSUB`/`GPOS` lookups — toggle them independently in CSS, Figma, or HarfBuzz/JUCE/Rust UI engines:

| Feature | Default | Behavior |
|---|---|---|
| `calt` | **On** | Core brand DNA: `MA` join (`M.join` + `A.mark`) and automatic ALL-CAPS slanted `A` (`A.mark`). Mixed-case prose stays neutral. |
| `ss01` | Off | Force Matari slanted `A` (`A.mark`) everywhere. |
| `ss02` | Off | Pure neutral geometric (`M` + horizontal-bar `A.norm`, disables ligatures). |
| `ss03` | Off | **Pair Interlocks (Chevron KO):** `KO` (`O.afterK` chevron mirroring `K`'s angle), `AT` (`A.end` pans left + `T.afterA` overgrows left with a parallel `5/8` miter, skipping `MA` so `MATARI` stays intact), `LA` (`5/8` mitered foot), `FF` (continuous twin-rail), `RA` (parallel `5/8` lock). Also exposed via `dlig`. |
| `ss04` | Off | **Word-End Bookends:** Word-final `M` mirrors to `M.end` (`\`) and word-final `A` mirrors to `A.end` (`\`) in ALL-CAPS (skipping `MA` so `DRAMA` stays joined). Keeps `E`/`F`/`T` strictly square. |
| `ss05` | Off | **Full Hardware Mode:** Enables both `ss03` + `ss04` with a single toggle. |
| `ss06` | Off | **Pair Interlocks (Cradled KO):** Same `AT` + `LA` + `FF` + `RA` interlocks, but keeps `O` pure and tucks `K.beforeO` cleanly into `O`. |
| `ss07` | Off | **Sentence-Start `A`:** Converts capital `A` immediately after `. ! ?` (and optional opening quote) to `A.mark` in prose while leaving mid-sentence acronyms (`DAW`, `AU`) horizontal. |
| `tnum` | Off | Tabular lining figures (`0`–`9`) with identical advance widths for meters and readouts. |
| `rclt` | **On** | Vertically centers colons between digits (`02:48.31`). |

---

## CSS Usage

```css
@font-face {
  font-family: "Matari Sans";
  src: url("/fonts/MatariSans-VF.woff2") format("woff2");
  font-weight: 100 1000;
  font-stretch: 35% 200%;
  font-style: normal;
  font-display: swap;
}

/* Body & UI (clean, neutral A, crisp sharp terminals) */
body {
  font-family: "Matari Sans", system-ui, sans-serif;
  font-variation-settings: "ROND" 0, "SQRE" 0, "ASLT" 0, "opsz" 16;
}

/* Hardware wordmark (Chevron KO + AT + LA + FF + RA + M/A bookends) */
.wordmark {
  font-weight: 680;
  font-stretch: 105%;
  font-variation-settings: "ROND" 0, "SQRE" 55, "ASLT" 100, "opsz" 64;
  font-feature-settings: "calt" 1, "ss05" 1;
}
```

---

## Building from Source

Everything in `Matari Sans` is generated parametrically from Python (`source/`) — zero proprietary binary sources.

```sh
python3 -m venv .venv
.venv/bin/pip install -r source/requirements.txt

# Build variable TTF/WOFF2, run HarfBuzz/Shapely verification, specimen, 21 static cuts, and Studio cuts:
make PYTHON=.venv/bin/python

# Sync latest builds into local matari-audio-site, matari monorepo, and ~/.local/share/fonts:
make PYTHON=.venv/bin/python sync
```

### Verification (`source/check.py`)
Every build verifies:
- Contour validity, winding, and non-crossing across `160+` extreme design-space corners (`wght 100–1000 × wdth 35–200 × ROND 0–100 × opsz 16–72 × SQRE 0–100 × ASLT 0–100`).
- Minimum wall-to-stem ratios, diagonal thickness accuracy, `tnum` tabular invariance, and `1.2M+` pairwise collision checks at minimum spacing (`SPAC = -12`).
- Exact HarfBuzz shaping parity between variable TTF, variable WOFF2, and all 21 static TTF cuts.

---

## Repository Layout

- `source/` — Parametric glyph geometry (`draw.py`, `diagonals.py`, `lower.py`, `figures.py`, `symbols.py`), contour-based optical kerning (`fit.py`), variable compilation (`build.py`), verification (`check.py`, `measure.py`), interactive specimen (`page.py`, `proof.html`), and static packaging (`pack.py`).
- `MatariSans-VF.ttf` / `MatariSans-VF.woff2` — Compiled 7-axis variable fonts.
- `Static/` — 21 static TTF cuts (`Thin`, `Light`, `Regular`, `Medium`, `SemiBold`, `Bold`, `Heavy`, `UltraBlack`, `Compressed`, `Narrow`, `Wide`, `Extended`, `Display`, `Signature`, `Square`, `Condensed`, `Chonk`, `Fine`, `Text`, `Soft`, `Round`).
- `Studio/` — 3 calibrated static TTF cuts (`Body`, `Head`, `Brand`) for Matari plugin builds.
- `Matari-Sans.html` — Self-contained interactive specimen.
- `PRINCIPLES.md` — Geometric design principles.
- `CHANGELOG.md` — Unified evolution from Matari Display `1.000–1.200` and Matari Sans `0.200–0.700` to `1.0.0`.
