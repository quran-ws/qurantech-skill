# quran-assets SVG structure, the Ayah Markers font and the JS module

Checked 2026-12-06 against `quran-ws/quran-assets` `main` @ `e7e1528` (`docs/CONVENTIONS.md`, `docs/USAGE.md`, `qa/common/dist.py`, `qa/font/fontbuild.py`).

## Files per asset

`assets/<type>/<style>/`:

| File | Notes |
|---|---|
| `color.svg` | All assets. |
| `mono.svg` | All assets. One colour, `currentColor`. |
| `line.svg` | Scan only. Constant-width strokes, `currentColor`. |
| `meta.json` | Per-asset record. |
| `source.png` / `source.jpg` + `clean.png` / `clean.jpg` | Scan: raw crop and cleaned crop. |
| `source.svg` | Font: the source glyph. |
| `slices/` | Frames with slices: `corner.svg`, `edge-h.svg`, `edge-v.svg`. |

Read `variants` from the catalog instead of assuming three files.

## Root element

- `viewBox="0 0 W 100"`, no `width` or `height`. Size it with CSS.
- `data-style`, `data-lineage`, `data-asset` (`surah-header`, `page-frame`, `ayah-marker`), `data-variant`, `data-symmetry`, `data-slot="x y w h"`.
- Scan adds `data-mushaf`, `data-source-file`, `data-source-page`, `data-source-box`, `data-source-url`.
- Font adds `data-source-font`, `data-source-glyph`.
- `<metadata>` holds JSON provenance.

## Groups, in stacking order

```html
<g class="slot" data-part="slot" fill="none">…</g>      <!-- scan only -->
<g class="c1" data-part="c1" fill="#…">…</g>            <!-- c1..cN, light to dark -->
<g class="line" data-part="line" stroke="#…">…</g>      <!-- 1 or 2 stroke-width classes -->
```

Colours are presentation attributes, so any CSS rule overrides them:

```css
.c2   { fill: var(--brand); }
.line { stroke: #222; }
.slot { fill: #fff8e7; }
```

For `mono.svg` and `line.svg`, set `color` on the container. CSS applies only to inlined SVG, not to an `<img>`.

Files with mirrored halves use `<defs><g id="q-<style>-<asset>-<variant>">` plus `<use>`. Ids are unique per file, so you can inline many assets in one document.

## Placing content in the slot

1. Read `data-slot="x y w h"` or `slots[0]`.
2. Convert to percent of the box: left = x/W, top = y/100, width = w/W, height = h/100.
3. Ayah number: centre at `cx, cy`. Size the digits by `h`, never `w`. `w` is the three-digit case, about 2.7 times too wide for one digit.
4. Font markers have a solid interior. Their number box exists only as `data-slot` and `slots[]`.

## Page frames

- `color.svg` keeps the scanned page's aspect, with a transparent interior.
- For another aspect, assemble a 9-slice frame from `slices/`: four corners (mirrored or rotated per `corner_mode`) and repeating `edge-h` / `edge-v` pieces at the `repeat` step.
- Slices are colour only. There are no mono or line slices.
- Give the page a margin of at least `slices.corner.h` or `slots[0].y`.
- `page-frames/mushaf-hafs-madinah-kabir` has no slices.

## Build `dist/` locally

Nothing below is published. `dist/` is gitignored.

```sh
git clone https://github.com/quran-ws/quran-assets && cd quran-assets
pip install -r requirements.txt && npm i --no-save svgo@3
python -m qa dist                          # add --exclude-unconfirmed to drop the 7 pending markers
```

Requirements per `release.yml`: Python 3.13, cairo, poppler, svgo.

`dist/` contents: `package.json`, `index.js`, `index.d.ts`, `catalog.json` (paths rewritten), `assets/`, `sprites/<type>.svg`, `fonts/AyahMarkers.otf`, `fonts/AyahMarkers.ttf`, `fonts/font-map.json`, `LICENSES.md`.

## Ayah Markers PUA font

- Built by `qa/font/fontbuild.py`, called by `python -m qa dist`.
- Family "Ayah Markers" (PostScript name `AyahMarkers-Regular`). It carries no source family name. Glyph names `marker001`…
- 47 glyphs at U+E000–U+E02E, one per font marker (`font.codepoint` in the catalog). Codepoints are fixed per marker, so exclusions leave gaps.
- Outline only, one colour, no numbers. Draw the number yourself.
- `font-map.json`: `{glyphs: [{style, marker, codepoint, character}]}`.

```css
@font-face { font-family: "Ayah Markers"; src: url("./fonts/AyahMarkers.otf") format("opentype"); }
.ayah-mark { font-family: "Ayah Markers"; }
```

```html
<span class="ayah-mark">&#xE006;</span>   <!-- font-003-regular per catalog.json -->
```

`docs/USAGE.md` says `font-003-regular` is `U+E00A`. The catalog and the asset's SVG metadata say `U+E006`. Use the catalog.

## JS module `@quran.ws/assets` 0.1.0 (generated, unpublished)

ESM. `index.js` imports `catalog.json` with `with { type: "json" }`.

| Export | Signature | Notes |
|---|---|---|
| `version` | `string` | |
| `assets` | `Asset[]` | |
| `byId` | `Record<id, Asset>` | |
| `get` | `(type, style) → Asset \| undefined` | `get("surah-headers", "mushaf-qalon")` |
| `ofType` | `(type, lineage?) → Asset[]` | `ofType("ayah-markers")` → 55; `ofType("ayah-markers", "scan")` → 8 |
| `url` | `(asset \| id, variant = "color", base = module dir) → string` | Absolute URL. Throws on an unknown asset or variant. `url("page-frames/mushaf-warsh", "line")` |
| `slot` | `(asset \| id, role?) → Slot` | First slot when no role. `slot("ayah-markers/font-003-regular", "ayah-number")` |
| `frame` | `(asset \| id, {width, height, base?, fetchPiece?}) → Promise<SVGSVGElement>` | 9-slice assembly. Throws if the asset has no `slices`. Uses `DOMParser`, so it runs in a browser. |
| default | object | All of the above. |

```js
import { get, frame } from "./dist/index.js"
const svg = await frame(get("page-frames", "mushaf-qalon"), { width: 210, height: 297 })
document.body.append(svg)
```

### Sprites

Inline `dist/sprites/<type>.svg` in the DOM, then reference a symbol. The symbol id is the asset id with `/` replaced by `-`:

```html
<svg><use href="#surah-headers-mushaf-qalon"/></svg>
```

`docs/USAGE.md` shows `#surah-headers-qalon`. That predates the `mushaf-` style prefix and does not match the built sprite.

## Without a build

1. Fetch `catalog.json` and asset files at a pinned commit: `https://cdn.jsdelivr.net/gh/quran-ws/quran-assets@<sha>/assets/<type>/<style>/color.svg`.
2. Filter by `type`, then by `license.status === "confirmed"`. Keep scan assets out of print.
3. Inline the SVG, recolour by class, place content in the slot.
4. Ship OFL notices for font markers: copy `sources/licenses/<family>.txt` and `sources[].license.copyright`.
