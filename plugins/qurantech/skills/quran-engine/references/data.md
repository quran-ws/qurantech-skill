# quran-engine data: formats, CDN, bundles, versions

Checked 2026-12-21. Current data release `data-v0.8.0` (2026-12-16), served at
`https://cdn.quran.ws/qvp/v0.8.0/`. The byte-level spec is `docs/FORMAT.md` in the repo,
enough to write a decoder.

## What the data covers

One mushaf only: the KFGQPC Madani mushaf, version 4, 1441 AH, Hafs. 604 pages, 77,432
words, 6,236 ayahs, 114 surahs. Page units are 345 × 550 on a 15-line grid. The pages are
built from the `quran-svg-elements` `hafs-kfgqpc` bundle (v2.0.0 for data-v0.6.0 and v0.7.0, v2.0.1 for v0.8.0;
`release.source_version` in the manifest).

`ornaments.qvo` adds the medallion, surah band and page border of eight more KFGQPC mushafs
(`mushaf-douri`, `mushaf-hafs-adi`, `mushaf-hafs-madinah-kabir`,
`mushaf-hafs-madinah-mumtaza`, `mushaf-qalon`, `mushaf-shubah`, `mushaf-sousi`,
`mushaf-warsh`) and 40 font-derived ayah markers. These are ornaments, not text. A page
dressed as Warsh still shows the Hafs text. A draft PR (#108) to add a 1405 AH corpus is
open and not merged.

## Binary formats

All little-endian, with LEB128 varints and zigzag deltas.

| magic | file | content |
|---|---|---|
| QVP1 | `NNN.qvp` | one page. 64-byte header (magic, version 1, `quant` default 100 = 0.01 page-unit precision, page number, width and height f32, counts of lines, ayah fragments, words, decorations, paths, strings, glyph outlines and instances, six section lengths), then sections: tables, opcodes, close indices, x deltas, y deltas, strings |
| QVA1 | `atlas.qva` | cross-page index: pages, surahs, the 240 rubu al-hizb boundaries |
| QVO1 | `ornaments.qvo` | ornament set; arcs converted to cubics (error at most 0.1 asset unit) |
| QVL1 | `NNN.qvl` | letter layer for one page. 72-byte header with a page-dependency digest and a self digest; pieces are coded against their source page path; integer-only decoder |

A QVP1 page holds path outlines (move, line, quad, cubic; no arcs) with per-path kind,
mark, family and category; words (key `surah:ayah:word`, line, ayah fragment, text, path
range); ayah fragments (one per printed line, with juz, hizb, rubu and nisf start flags);
lines (band, header flag); decorations (ayah mark, surah name, basmalah, division mark,
sajdah, page number, running head); and glyph instances. Boxes are recomputed at load, not
stored. The identity gate renders the source SVG and the QVP page at 4× and compares them;
all 604 pages pass.

`engine.formatVersion()` (`qvp_format_version()`) lets an app with older data keep working
after an engine update.

## Words sidecar

`NNN.words.json`:

```json
{ "2:255:1": { "rasm_uthmani": "…", "rasm_imlai": "…", "qpc": "…", "rasm": "…", "search": "…", "w": 1 } }
```

`w` is the word number in the `quran-text` release. It has gaps and is not a key. Attach the
sidecar with `page.attachWords(json)`. Without it, the derived forms fall back to
`rasm_uthmani`.

## CDN

Base: `https://cdn.quran.ws/qvp/<version>/`

| path | content |
|---|---|
| `NNN.qvp` | page, 3-digit number (`001` to `604`) |
| `NNN.words.json` | words sidecar |
| `NNN.qvl` | letter layer (data-v0.6.0 and later) |
| `atlas.qva`, `atlas.json` | atlas, binary and JSON |
| `ornaments.qvo` | ornament set |
| `manifest.json`, `VERSION.json`, `NOTICE.txt` | release metadata and notices |
| `surah-names/qvp/NNN.qvp`, `surah-names/qvp/all.qvp` | surah-name ink as QVP |
| `surah-names/svg/NNN.svg`, `surah-names/svg/all.svg` | surah-name ink as SVG |
| `surah-names/surah-names.woff2`, `.css`, `surah-names/map.json` | surah-name font |
| `hafs-kfgqpc.tar.br` | whole-mushaf bundle |

- `https://cdn.quran.ws/qvp/latest.json` returns
  `{"version": "v0.8.0", "manifest": ".../qvp/v0.8.0/manifest.json", "updated": "2026-12-16T21:05:26Z"}`.
- Versions v0.1.0 to v0.8.0 are all online. A version is never rewritten. The first data
  release used the tag `v0.1.0`; later ones use `data-vX.Y.Z`.
- Page headers: `access-control-allow-origin: *`,
  `cache-control: public, max-age=31536000, immutable`,
  `content-type: application/octet-stream`. The edge compresses with zstd, brotli or gzip,
  except `.tar.br`. `manifest.json` is cached for 5 minutes only.
- The old host `qvp.quran.ws/<version>/` redirects (301) to `cdn.quran.ws/qvp/<version>/`.
- Manifest shape: `{version, base, encoding, release: {…VERSION.json…}, bundle: {name, bytes,
  sha256, compression, contains, decoded: {bytes, sha256}}, files: [{name, bytes, sha256}]}`.
  Use the `sha256` values to verify downloads.
- Pin one version for `.qvp` and `.qvl`. A layer attaches only to pages built from the same
  source: v2.0.0 layers attach to 29 of 604 data-v0.5.0 pages.

## Bundle and offline

- `hafs-kfgqpc.tar.br` is 28,386,920 B of plain brotli with no `Content-Encoding`. It
  decodes to a 100,003,840 B ustar archive.
- Browsers cannot decode brotli in JS (`DecompressionStream` does gzip and deflate only).
  Web apps fetch pages one by one; the repo measured 20 pages in 36 ms.
- iOS decodes it with `COMPRESSION_BROTLI` (0.31 s for the whole mushaf). An iOS demo that
  bundles every page is about 91 MB.
- GitHub `data-v*` releases carry `quran-engine-pages-hafs-kfgqpc.tar.gz` and its `.sha256`.

## Sizes at v0.8.0

| item | count | bytes |
|---|---|---|
| `NNN.qvp` | 604 | 81,214,256 (about 134 KB each; page 001 is 37,486; page 552 is the largest at 170,465) |
| `NNN.words.json` | 604 | 11,803,504 |
| `NNN.qvl` | 604 | 8,262,505 (page 001 is 3,690; page 552 is 17,057) |
| `ornaments.qvo` | 1 | 1,242,834 |
| `atlas.qva` / `atlas.json` | 1 / 1 | 10,169 / 32,368 |
| surah names, QVP (114 + `all`) | 115 | 683,241 |
| surah names, SVG (114 + `all`) | 115 | 3,563,709 |
| `surah-names.woff2` / `.css` / `map.json` | | 129,284 / 6,824 / 18,302 |
| `VERSION.json` / `NOTICE.txt` | | 174,792 / 5,855 |
| `hafs-kfgqpc.tar.br` | 1 | 28,386,920 |

Brotli-11 per file, summed: pages 37.2 MB, letter layers 3.9 MB. The wasm engine is
668,615 B.

## Surah-name assets

Title-only calligraphic ink with no frame. The font maps the titles to U+E001…U+E072. Use it
from CSS with no JS:

```html
<link rel="stylesheet" href="https://cdn.quran.ws/qvp/v0.8.0/surah-names/surah-names.css">
<span class="qvp-surah-name" data-surah="1" role="img" aria-label="…surah name…"></span>
```

Set `aria-label` to the surah's name so screen readers read it.

## Versions

- Code tags `vX.Y.Z` cover every package; page data has `data-vX.Y.Z` on its own cadence.
  v0.12.0 code reads data-v0.8.0.
- Pre-1.0, a rename or removal bumps the minor version with no alias. Pin exact versions of
  both the package and the data.
- `scripts/set-version.sh` stamps the shared version; `scripts/check-versions.sh` checks it.

## Licence of the data

- Quran.ws page data: CC BY 4.0, with a permanent attribution waiver for use inside a
  product. Attribution is required when you republish it as data.
- The underlying artwork follows KFGQPC terms: free use, with one restriction. Printing
  mushafs in KSA other than by the Complex, and importing them into KSA for commercial sale,
  are prohibited.
- `ornaments.qvo`: KFGQPC designs under `LicenseRef-KFGQPC`, reusable for any purpose other
  than printing. Each ornament reports `licence {id, status, redistributable, attribution}`.
- `NNN.qvl` letter division: derived from DigitalKhatt `medinamushafanalyzer` (MIT). A republished
  letters archive must carry the attribution line given in `docs/DATA.md`.
- The app must check the text against an authorised printed mushaf. Send corrections to
  corrections@quran.ws.
