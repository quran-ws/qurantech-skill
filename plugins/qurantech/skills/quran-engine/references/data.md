# quran-engine data: formats, CDN, bundles, versions

Checked 2027-01-02. Current data release `data-v1.2.0`, served at
`https://cdn.quran.ws/qvp/v1.2.0/<mushaf>/`. The byte-level spec is
`docs/internals/format.md` in the repo, enough to write a decoder.

## What the data covers

| mushaf | print of the King Fahd Complex | outlines |
|---|---|---|
| `hafs-kfgqpc-1441` | the Madinah mushaf of 1441 AH | the Complex's vector files |
| `hafs-kfgqpc-1405` | the Madinah mushaf of 1405 AH | traced by Quran.ws; not made or reviewed by the Complex |

Both are Hafs: 604 pages, 77,432 words, 6,236 ayahs, 114 surahs. Page units are 345 × 550
on a 15-line grid. The pages are built from `quran-svg-elements` v5.0.2
(`release.source_version` in the manifest). Do not mix files of two mushafs.

`ornaments.qvo` adds the ornaments of other Complex mushafs (Warsh, Qalun, Duri, Susi,
Shu'bah and more Hafs prints) and font-derived ayah markers. These are ornaments, not text.

## Binary formats

All little-endian, with LEB128 varints and zigzag deltas.

| magic | file | content |
|---|---|---|
| QVP1 | `NNN.qvp` | one page, format version 2. 64-byte header, then six sections: tables, opcodes, close indices, x deltas, y deltas, strings |
| QVA1 | `atlas.qva` | cross-page index: pages, surahs, the 240 rubu al-hizb boundaries |
| QVO2 | `ornaments.qvo`, `opening/*.qvo` | ornament sets |
| QVL1 | `NNN.qvl` | letter layer for one page; 72-byte header with page-dependency and self digests |
| QTD1 | `<scheme>.qtd` | tajweed scheme (from `quran-tajweed`) |

A page holds path outlines with per-path kind, mark, family and category; words (key
`surah:ayah:word`, both texts, signs, searched form, path range); ayah fragments (one per
printed line); lines; decorations (ayah mark, surah name, basmalah, division mark, sajdah,
page number, running head); and glyph instances.

An engine of 1.x refuses the format-1 pages of data releases before 1.0, and an older engine
refuses format 2. `engine.formatVersion()` gives the version the engine reads (2).

## CDN

Base: `https://cdn.quran.ws/qvp/<version>/<mushaf>/`

| path | content |
|---|---|
| `NNN.qvp` | page, 3-digit number (`001` to `604`) |
| `NNN.qvl` | letter layer |
| `atlas.qva`, `atlas.json` | atlas, binary and JSON |
| `ornaments.qvo` | the whole ornament set |
| `opening/opening-<style>.qvo` | decorated frames of pages 1 and 2 |
| `manifest.json`, `VERSION.json`, `NOTICE.txt` | release metadata and notices |
| `surah-names/qvp/NNN.qvp`, `surah-names/qvp/all.qvp` | surah-name ink as QVP |
| `surah-names/svg/NNN.svg`, `surah-names/svg/all.svg` | surah-name ink as SVG |
| `surah-names/surah-names.woff2`, `.css`, `map.json` | surah-name font |
| `<mushaf>.tar.br` | mushaf bundle |

- Small ornament files, one a style and kind, are beside the mushaf folders:
  `qvp/<version>/ornaments/<style>/{surah-headers,page-frames,margin-frames,ayah-markers,labels,all}.qvo`
  (`opening-frames.qvo` for the styles that have one), with `ornaments/manifest.json`.
- `https://cdn.quran.ws/qvp/<mushaf>/latest.json` names the newest data release of a mushaf.
  Use it only to learn that one exists: write the version into the app. A newer file can need
  a newer engine.
- Do not read `qvp/latest.json`. It stays at `v0.9.0` for clients before 1.0.
- A version is never rewritten. Pages have `access-control-allow-origin: *` and
  `cache-control: public, max-age=31536000, immutable`; the edge compresses them.
  `manifest.json` is cached for 5 minutes.
- Manifest shape: `{version, mushaf, base, encoding, release: {…VERSION.json…}, bundle: {name,
  bytes, sha256, compression, contains, decoded: {bytes, sha256}}, files: [{name, bytes,
  sha256}]}`. Use the `sha256` values to verify downloads.

## Bundle and offline

- `<mushaf>.tar.br` is plain brotli with no `Content-Encoding`; it decodes to a ustar archive.
- It holds the pages, atlas, `ornaments.qvo`, surah names and notices. It has no letter
  layers and no `opening/` files: fetch those one by one.
- A web app fetches pages one by one. Native apps decode the bundle (iOS:
  `COMPRESSION_BROTLI`).
- GitHub release `data-v1.2.0` carries `quran-engine-pages-<mushaf>.tar.gz` and its `.sha256`.

## Sizes at v1.2.0

| item | `hafs-kfgqpc-1441` bytes | `hafs-kfgqpc-1405` bytes |
|---|---|---|
| 604 `NNN.qvp` | 82,551,932 (largest 173,278) | 96,781,478 (largest 192,713) |
| 604 `NNN.qvl` | 8,262,505 | 10,655,977 |
| `ornaments.qvo` | 7,546,736 | 7,546,736 |
| `atlas.qva` / `atlas.json` | 10,169 / 33,742 | 10,190 / 33,758 |
| `surah-names.woff2` | 129,116 | 338,276 |
| `<mushaf>.tar.br` (decoded) | 30,525,115 (95,324,160) | 71,214,991 (111,319,040) |

The wasm engine is 983,575 B.

## Surah-name assets

Title-only calligraphic ink with no frame. The font maps the titles to U+E001…U+E072. Use it
from CSS with no JS:

```html
<link rel="stylesheet" href="https://cdn.quran.ws/qvp/v1.2.0/hafs-kfgqpc-1441/surah-names/surah-names.css">
<span class="qvp-surah-name" data-surah="1" role="img" aria-label="…surah name…"></span>
```

Set `aria-label` to the surah's name so screen readers read it.

## Versions

- Code tags `vX.Y.Z` cover every package; page data has `data-vX.Y.Z` on its own cadence.
- Within 1.x the public API does not break, and a 1.x engine reads the files that a 1.0
  engine reads. A newer data release can need a newer engine; its release notes say so.
- Engine 1.0 opens `data-v1.2.0` but does not show its new records. Use 1.1.0.
- The Rust API of the `qvp-*` crates is outside the promise: pin their minor version.

## Licence of the data

- Quran.ws page data: CC BY 4.0, with a permanent attribution waiver for use inside a
  product. Attribution is required when you republish it as data.
- The text and artwork are the King Fahd Complex's, under its terms: free use, with one
  restriction. Printing mushafs in KSA other than by the Complex, and importing them into KSA
  for commercial sale, are prohibited. Name the Complex; for 1405, the Complex and Quran.ws.
- Ornaments: `*kfgqpc*` styles are `LicenseRef-KFGQPC` (all use except printing inside Saudi
  Arabia); `font-*` styles are OFL-1.1. Each ornament reports its `licence`.
- `NNN.qvl` letter division: derived from DigitalKhatt `medinamushafanalyzer` (MIT). Keep the
  notice of `NOTICE.txt` when you republish the layers.
- The app must check the text against an authorised printed mushaf. Send corrections to
  corrections@quran.ws.
