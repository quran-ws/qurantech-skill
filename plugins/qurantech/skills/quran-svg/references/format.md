# quran-svg file formats (v1.1.1)

Checked 2026-12-06 against `origin/main` @ `ed31f95b7`. The repo spec is `docs/FORMAT.md`.

## Directory layout (per mushaf)

```
mushafs/<riwayah>/kfqc/svg/NNN.svg          604 pages, 3-digit zero-padded
mushafs/<riwayah>/kfqc/svg/NNN-surahS.svg   118 per-surah variants (pages that hold more than one surah)
mushafs/<riwayah>/kfqc/svg-br/NNN.svg.br    Brotli copies of svg/ (same 722 names + .br)
mushafs/<riwayah>/kfqc/json/NNN.json        per-page polygons (+ NNN-surahS.json)
mushafs/<riwayah>/kfqc/json/surah.json      114 surah records
mushafs/<riwayah>/kfqc/json/markers.json    flat list, one entry per ayah
```

`<riwayah>` is one of `hafs warsh qalon douri shubah`. Each mushaf has 722 `svg`, 722 `svg-br` and 724 `json` files. The per-surah variants have the same names in all five mushafs (for example `106-surah4`, `106-surah5`, `604-surah112` … `604-surah114`).

## SVG structure

Example from `mushafs/hafs/kfqc/svg/003.svg` (paths shortened):

```xml
<svg xmlns="http://www.w3.org/2000/svg" xmlns:ayah="https://quranpedia.net"
     version="1.1" viewBox="0 0 345 550" xml:space="preserve">
 <g transform="matrix(1.3333 0 0 -1.3333 -55 640)">     <!-- page frame, y flipped; -115 on even pages -->
  <g id="ayah_markers" class="ayah_markers">
   <g class="ayah-mark">
     <g class="ayah-mark-ornament" transform="…"><path d="…"/></g>
     <g transform="translate(…)" ayah:x="14.53" ayah:y="530.03"><path …/></g>  <!-- numeral -->
   </g>
  </g>
  <g id="content"> … glyph paths, no class or id … </g>
 </g>
 <path class="ayahPolygon" fill-opacity="0" id="verse-13" number="002006"
       ayah="6" surah="2" d="M … Z M … Z"/>
</svg>
```

- The only classes are `ayah_markers`, `ayah-mark`, `ayah-mark-ornament` and `ayahPolygon`. The only ids are `ayah_markers`, `content` and `verse-N`. There are no `data-*` attributes. Glyph paths have no class.
- `ayah-mark` and `ayah-mark-ornament` are from v1.1.1. In v1.1.0 they were `ayah_marker` and `ayah_marker_mark`. `id="ayah_markers"` did not change.
- A `g.ayah-mark` group has no id and no ayah key. The numeral group's `ayah:x`/`ayah:y` is the marker centre, and it is the same as the `x`/`y` in the polygon JSON and in `markers.json`. The tools use this match as audit ground truth. The repo does not document it as a contract (unverified as a contract).
- Polygons are root-level siblings of the page frame, in unflipped viewBox units.

### `path.ayahPolygon` attributes

| Attribute | Value |
|---|---|
| `surah` | surah number |
| `ayah` | ayah number in the mushaf's own counting |
| `number` | `%03d%03d` of surah and ayah, for example `002006` |
| `fill-opacity` | `0` |
| `d` | always path data |
| `id` | `verse-N`. N is an opaque global integer: Hafs 1..6236 (the same as the running index); Warsh 18709..24922; al-Duri 31144..37361; Qalun 37362..43575; Shu'bah 49797..56032. Do not parse it. |

### Stacking order (docs/FORMAT.md §1)

| Edition | `ayahPolygon` paths | Painted | A click lands on |
|---|---|---|---|
| `hafs/kfqc` | after the glyph frame | on top | the polygon |
| `warsh/kfqc` | before the glyph frame | beneath | the glyph |
| `qalon/kfqc` | before | beneath | the glyph |
| `douri/kfqc` | before | beneath | the glyph |
| `shubah/kfqc` | before | beneath | the glyph |

The order is the same on all 722 pages of each mushaf. Fix:

```css
.ayahPolygon { fill-opacity: 0; cursor: pointer; }
svg path:not(.ayahPolygon) { pointer-events: none; }
```

### viewBox

| Pages | viewBox |
|---|---|
| 3–604, Hafs, al-Duri, Shu'bah | `0 0 345 550` |
| 3–604, Warsh, Qalun | `-6 0 345 550` |
| 1–2 | negative origin, different in each mushaf: Hafs `-53.31 -198.48 345 550`, Warsh p1 `-53.8766 -213.6427 345 550` |
| per-surah files | cropped: `106-surah4.svg` = `0 0 345 188.58`, `106-surah5.svg` = `0 188.83 345 360.05` |

The ink on pages 1–2 covers only about 20–23% of the box (measured as the union of the polygons):

| Mushaf | page 1 | page 2 | page 3 |
|---|---|---|---|
| hafs | 222×197, 23.0% | 217×170, 19.5% | 338×548, 97.5% |
| warsh | 222×192, 22.5% | 224×195, 23.0% | 331×537, 93.7% |
| qalon | 222×192, 22.5% | 224×195, 23.0% | 331×538, 93.8% |
| douri | 225×178, 21.0% | 223×177, 20.8% | 338×546, 97.3% |
| shubah | 222×197, 23.0% | 217×170, 19.5% | 338×548, 97.6% |

To fit pages 1–2, use the rendered `getBBox()` or the union of the polygon boxes.

## Per-surah files

A per-surah SVG has all of the page's ink and all of its polygons. Only the viewBox is different. For example, `106.svg`, `106-surah4.svg` and `106-surah5.svg` each contain the three polygons 4:176, 5:1 and 5:2. The per-surah JSON (`106-surah4.json`) has the same records as `106.json` and is not filtered to one surah. The only difference is that it is pretty-printed.

## Per-page JSON `json/NNN.json`

This is an array with one object for each ayah on the page:

```json
{"surahNumber": 2, "ayahNumber": 6, "x": 265.17, "y": 64.13,
 "polygon": "M 0.0 0.75 L 337.75 0.75 L 337.75 41.0 L 0.0 41.0 Z M 254.12 41.0 … Z"}
```

- `x`, `y`: the centre of the ayah marker. These are in page space for Hafs, al-Duri and Shu'bah. For Warsh and Qalun they are not (see `markers.json`).
- Pages 3+ are on a single line. Pages 1–2 are pretty-printed, with the keys in the order `ayahNumber, surahNumber, x, y, polygon`.
- If an ayah continues onto the next page, it has a record on both pages.

### The two `polygon` shapes

| Pages | Shape | Example |
|---|---|---|
| 3–604 | SVG path data, one rectangular subpath for each printed line of the ayah | `"M 0.0 0.75 L 337.75 0.75 … Z M …"` |
| 1–2 | bare point list, a hand-corrected staircase (11–12 polygons in each mushaf) | `"181.08,18.31 57.54,18.31 57.54,48.94 181.08,48.94"` |

These helpers are from `docs/FORMAT.md` §2:

```js
function polygonToPath(polygon) {
  if (polygon.trimStart().startsWith('M')) return polygon;   // already path data
  const n = polygon.match(/-?\d+(?:\.\d+)?/g).map(Number);   // "x,y x,y …"
  const pts = [];
  for (let i = 0; i < n.length; i += 2) pts.push(`${n[i]} ${n[i + 1]}`);
  return `M ${pts.join(' L ')} Z`;
}
function polygonBBox(polygon) {
  const n = polygon.match(/-?\d+(?:\.\d+)?/g).map(Number);
  const xs = n.filter((_, i) => i % 2 === 0), ys = n.filter((_, i) => i % 2 === 1);
  return { x: Math.min(...xs), y: Math.min(...ys),
           w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
}
```

Pairing all the numbers is safe for a bounding box. It is not safe for an outline, because it joins separate lines into one ring. To draw the shape, keep the path data as it is.

## `json/surah.json`

This is an array of 114 records:

```json
{"ayahCount": 285, "headerPosition": 183.625, "juzNumber": 1, "nameArabic": "…",
 "nameEnglish": "…", "nameTranslation": "…", "number": 2, "pageNumber": 2}
```

`ayahCount` uses the mushaf's own counting (Warsh surah 2 = 285). In each mushaf, the sum of `ayahCount` is the same as the polygon total.

## `json/markers.json`

This is a flat array with one entry for each ayah, N entries in total (6236, 6214 or 6218):

```json
{"page": 2, "ayah": 8, "x": 178.34, "y": 63.11}
```

- `ayah` is the global running index 1..N, not the ayah number in the surah. There is no surah field (open issue #11). In Hafs, entry 8 is page 2 = 2:1, and the last entry is `{"page": 604, "ayah": 6236}`. To convert, use the cumulative `ayahCount` from the same mushaf's `surah.json`.
- In Warsh and Qalun, `x`/`y` are not in page space. They are moved by a per-page translation (measured dx about +225…+288, dy about −365; open issue #13). Hafs, al-Duri and Shu'bah are in page space.

## Ayah counting

Each mushaf uses its own counting. al-Duri `markers.json` has 6218 entries: the count of the 1443H print, which `quran-text` publishes as `duri-kfgqpc-1443`. Its riwayah file `duri` follows the 1436H print and has 6217. They differ only at 67:9. For counts across qiraat, see `qiraat-ayah-map`.
