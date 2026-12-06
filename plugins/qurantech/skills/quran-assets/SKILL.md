---
name: quran-assets
description: Use when adding decorative Quran ornaments to an app or site - surah header frames, mushaf page frames (borders) or ayah-end markers as recolourable SVG, picking a marker style, placing the surah name or ayah number inside an ornament, tiling a page border with 9-slice pieces, building the Ayah Markers PUA font, or checking whether an ornament may be printed. Triggers - quran-assets, catalog.json, quran-assets/catalog@1, assets/surah-headers, assets/page-frames, assets/ayah-markers, mushaf-qalon, mushaf-warsh, font-003-regular, data-slot, color.svg, mono.svg, line.svg, slices, AyahMarkers.otf, font-map.json, LicenseRef-KFGQPC, OFL-1.1, @quran.ws/assets, cdn.jsdelivr.net/gh/quran-ws/quran-assets, github.com/quran-ws/quran-assets.
---

# quran-assets

A library of 71 decorative SVG assets for Quran apps: surah headers, page frames and ayah markers. 24 are traced from scans of eight printed mushafs; 47 ayah markers are taken from the end-of-ayah glyph (U+06DD) of fonts. Every asset is normalised to a 100-unit-high viewBox, split into recolourable colour groups, and has a transparent slot where the surah name, page text or ayah number goes. `catalog.json` describes them all. Banner "Pages & Assets, Beta". Not published: no npm package, no release, no tag. Read it from the repo, `main` @ `e7e1528` (2026-11-23). Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

- Use this skill for ornaments around text you render yourself.
- For the text to put in the slots, use `quran-text`. For ayah numbers in other counting systems, `qiraat-ayah-map`.
- For whole printed mushaf pages as SVG, use `quran-svg` or `quran-svg-elements`. For ayah images, `quran-png`. For an interactive page renderer, `quran-engine`.
- For an overview of all blocks, see `qurantech`.

## Get it

| Route | State |
|---|---|
| Repo `github.com/quran-ws/quran-assets` | Works. Read `catalog.json` and `assets/`. |
| jsDelivr from GitHub | Works: `https://cdn.jsdelivr.net/gh/quran-ws/quran-assets@<commit-sha>/catalog.json` and `…@<sha>/assets/<type>/<style>/color.svg`. Pin a commit, not `@main`. |
| `https://cdn.quran.ws/quran-assets/catalog.json` | 404. |
| npm `@quran.ws/assets` | Not published (E404). The README says "not published yet". |
| Local build `python -m qa dist` | Produces the JS module, sprites and the PUA font in `dist/` (gitignored). Needs Python 3.13, cairo, poppler and svgo. |
| GitHub Pages, `assets.quran.ws` | Not configured. |

The README's quran.ws documentation links redirect to GitHub. The working consumer guide is `docs/USAGE.md` in the repo (it has two errors; see Gotchas).

## Features

**Catalog.** `catalog.json` (`schema: "quran-assets/catalog@1"`, `count: 71`) lists every asset with its variants, palette, slots, sources and licence. Schema in `tests/catalog.schema.json`. Full fields: [references/catalog.md](references/catalog.md).

```js
const cat = await (await fetch(`${BASE}/catalog.json`)).json()   // BASE = jsDelivr URL pinned to a sha
const usable = cat.assets.filter(a => a.type === "ayah-markers" && a.license.status === "confirmed")
```

**Three categories only.** `type` is `surah-headers`, `page-frames` or `ayah-markers`. There are no juz, hizb or sajdah marks, no basmalah and no surah-name font. Opening-spread frames exist only on the unmerged `opening-pages` branch.

| type | scan | font | Total |
|---|---|---|---|
| `surah-headers` | 8 | 0 | 8 |
| `page-frames` | 8 | 0 | 8 |
| `ayah-markers` | 8 | 47 | 55 |

Scan styles, one header, frame and marker each: `mushaf-douri`, `mushaf-hafs-adi`, `mushaf-hafs-madinah-kabir`, `mushaf-hafs-madinah-mumtaza`, `mushaf-qalon`, `mushaf-shubah`, `mushaf-sousi`, `mushaf-warsh`. Font marker styles: `font-001-regular` … `font-020-*`, with weights.

**Variants.** `color.svg` (all), `mono.svg` (all, `currentColor`), `line.svg` (scan only, constant-width strokes, `currentColor`). Read `variants` in the catalog; do not assume three files.

**Recolouring.** Inline the SVG; CSS cannot reach into an `<img>`. Colours are presentation attributes on groups, so a class rule wins.

```css
.c2 { fill: var(--brand); }      /* colour groups c1..cN, light to dark */
.line { stroke: #222; }          /* outline group */
.slot { fill: #fff8e7; }         /* scan assets: fill the transparent slot */
.marker { color: teal; }         /* mono and line variants follow currentColor */
```

**Slots.** Each asset has one slot: `surah-name` (headers), `text-area` (frames) or `ayah-number` (markers). Read it from `slots[0]` or the root `data-slot="x y w h"`. Convert to percent of the box: x/W, y/100, w/W, h/100. For an ayah number, centre at `cx, cy` and size by `h`, never `w`.

**Page frames at any aspect.** `color.svg` keeps the scanned page aspect. For other sizes, tile the `slices/` pieces (`corner.svg`, `edge-h.svg`, `edge-v.svg`) per the catalog `slices` record. Seven frames have slices; `mushaf-hafs-madinah-kabir` has none.

**Ayah Markers font (local build only).** `python -m qa dist` writes `dist/fonts/AyahMarkers.otf` and `.ttf` plus `font-map.json`. Family "Ayah Markers", 47 glyphs at U+E000–U+E02E, outline only, one colour, no numbers.

```css
@font-face { font-family: "Ayah Markers"; src: url("./fonts/AyahMarkers.otf") format("opentype"); }
.ayah-mark { font-family: "Ayah Markers"; }   /* <span class="ayah-mark">&#xE006;</span> = font-003-regular */
```

**JS module (local build only).** `dist/` also holds an unpublished ESM package `@quran.ws/assets` 0.1.0 with `get`, `ofType`, `url`, `slot`, `frame` (9-slice assembly in the browser) and SVG sprites. See [references/svg-and-module.md](references/svg-and-module.md).

```js
import { get, url, slot, frame } from "./dist/index.js"
url("page-frames/mushaf-warsh", "line")
await frame(get("page-frames", "mushaf-qalon"), { width: 210, height: 297 })
```

## Data formats

- `catalog.json`: asset records with `id`, `type`, `style`, `lineage`, `viewBox`, `variants`, `palette`, `slots`, `sources`, `license`, plus `font` and `slices` where they apply. See [references/catalog.md](references/catalog.md).
- SVG files: root `viewBox="0 0 W 100"` with `data-*` attributes, colour groups `.c1`…`.cN`, `.line`, `.slot`, JSON provenance in `<metadata>`. See [references/svg-and-module.md](references/svg-and-module.md).

## Licence

Per asset, from `catalog.json` `license` and `LICENSE.md`:

| Assets | `license.id` | `status` | Terms |
|---|---|---|---|
| 24 scan assets (all headers, frames, scan markers) | `LicenseRef-KFGQPC` | confirmed (2026-11-23, PR #13) | KFGQPC permits reuse and republication for any purpose other than printing. Printing is not permitted: ask the Complex. Name the Complex and the mushaf. |
| 40 font markers | `OFL-1.1` | confirmed | Derivatives stay OFL. The licence and the family's copyright notice must travel with them. No Reserved Font Name on modified versions. |
| 7 font markers `font-014`…`font-020` | `unverified` | pending | No licence asserted. Leave them out. |

The scan ornaments were earlier marked CC BY-NC-SA 4.0 provisional; that is superseded.

Repo directories (`LICENSE`): `.github/`, `qa/`, `sources/`, `tests/` MIT; `docs/` and `catalog.json` CC BY 4.0; `assets/` and `demo/` per `LICENSE.md`. `demo/page/604.svg` comes from the `quran-svg` pipeline under separate terms. `LICENSE.md` still says a code licence "will be chosen" for the toolchain, which disagrees with `LICENSE`. GitHub reports NOASSERTION.

## Gotchas

1. Nothing is published. Pin a commit on jsDelivr or vendor the files. The JS module, sprites and font exist only after a local `python -m qa dist`.
2. `docs/USAGE.md` gives `font-003-regular` codepoint `U+E00A`. `catalog.json` and the asset's own metadata give `U+E006`. Trust the catalog.
3. `docs/USAGE.md` shows `<use href="#surah-headers-qalon">`. The sprite symbol id is the asset id with `/` replaced by `-`: `#surah-headers-mushaf-qalon`.
4. Filter on `license.status === "confirmed"`. The 7 pending markers ship in the repo and in `dist/`; `python -m qa dist --exclude-unconfirmed` leaves them out.
5. Scan assets must not go to print. If your product prints pages, use font markers or ask KFGQPC.
6. Ship the OFL notices with font markers: `dist/LICENSES.md` from a build, or `sources/licenses/<family>.txt` plus `sources[].license.copyright`.
7. Size an ayah number by slot `h`. The slot `w` fits three digits and is about 2.7 times too wide for one.
8. Font markers have a solid interior; the number box exists only in `data-slot` and `slots[]`.
9. Slices are colour only. There are no mono or line slices. Give the page a margin of at least `slices.corner.h` or `slots[0].y`.
10. Style spellings (`qalon`, `douri`, `sousi`, `shubah`) differ from the `quran-text` riwayah codes (`qalun`, `duri`, `susi`). The `quran-ws/docs` naming guideline cites this as a violation. Map them yourself.
11. Scan sources differ: douri, sousi and warsh come from qurancomplex.gov.sa; qalon and shubah are KFGQPC prints taken from archive.org (different bytes from what the Complex publishes); hafs-adi, kabir and mumtaza are from archive.org. See `sources/mushafs.json`.
12. No issues have been filed and no PRs are open. Unmerged branches: `opening-pages`, `merge-ayah-markers`.
