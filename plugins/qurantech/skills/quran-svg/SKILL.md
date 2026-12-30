---
name: quran-svg
description: Use when showing printed mushaf pages as SVG and making ayahs on them tappable or highlighted, in any of five riwayat (Hafs, Warsh, Qalun, al-Duri, Shu'bah). Triggers - quran-ws/quran-svg, cdn.quran.ws/svg/pages, hafs-kfqc / warsh-kfqc / qalon-kfqc / douri-kfqc / shubah-kfqc, ayahPolygon, verse-N ids, per-page polygon JSON, surah.json, markers.json, per-surah page files (106-surah4.svg), svg-br Brotli pages, release zips, sparse checkout of one mushaf, KFGQPC page artwork, ayah hit-testing, highlight an ayah on a page, find the page of an ayah, Warsh or Qalun page display. Not for word-level or letter-level work on Hafs (use quran-svg-elements) or a ready PNG of an ayah range (use quran-png).
---

# quran-svg

quran-svg is a set of vector mushaf pages from Quran.ws. There is one SVG file per printed page, with one invisible, clickable polygon per ayah. Each mushaf also has per-page polygon JSON and two indexes, `surah.json` and `markers.json`. It covers five KFGQPC mushafs with 604 pages each, and 31,118 ayah polygons in total. All ink is paths, and the files contain no `<text>`. Get the text from `quran-text`. Maturity: "Pages & Assets, Stable". Latest release: v1.1.1 (2026-09-14). Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

| Need | Use |
|---|---|
| Whole pages, ayah-level tap and highlight, any of the five riwayat | `quran-svg` |
| Word-level or letter-level tap, search, crop or theming on Hafs only | `quran-svg-elements` |
| A PNG, SVG or PDF image of an ayah or ayah range, with no code | `quran-png` |
| The Quranic text itself | `quran-text` |
| Ayah counts and mapping across the qiraat | `qiraat-ayah-map` |

## Editions and ayah counts

Each mushaf uses its own ayah counting. Page numbers and ayah numbers do not carry over from one mushaf to another.

| Edition (CDN folder) | Repo path | Source archive | Ayah polygons |
|---|---|---|---|
| `hafs-kfqc` | `mushafs/hafs/kfqc` | `1441-AI-hafs.zip` (1441H) | 6236 |
| `shubah-kfqc` | `mushafs/shubah/kfqc` | `1443-shubah.zip` (1443H) | 6236 |
| `warsh-kfqc` | `mushafs/warsh/kfqc` | `1442-ai-warsh.zip` (1442H) | 6214 |
| `qalon-kfqc` | `mushafs/qalon/kfqc` | `1443-qalon.zip` (1443H) | 6214 |
| `douri-kfqc` | `mushafs/douri/kfqc` | `Douri-1443.zip` (1443H) | 6218 |

## Get it

There is no npm or pip package and no JS library. Use one of these routes.

1. **CDN** (a mirror of the release, CORS `*`, immutable cache):
   `https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/NNN.svg`, `…/NNN.json`, `…/106-surah4.svg`, `…/surah.json`, `…/markers.json`. Page numbers have three digits with zero padding. The CDN has only the raw `svg/` files, not `svg-br/`. The edge compresses them.
2. **GitHub release v1.1.1**: for each edition there is `<r>-kfqc-svg.zip` (114–132 MB), `<r>-kfqc-svg-br.zip` (75–93 MB), `<r>-kfqc-json.zip` (about 0.49 MB) and `<r>-kfqc-json.zip.sha256`. Only the JSON zip has a `.sha256` file.
   `gh release download v1.1.1 -R quran-ws/quran-svg -p 'warsh-kfqc-*'`
3. **Sparse clone of one mushaf.** A full clone is a 5.29 GiB pack.
   ```sh
   git clone --depth 1 --filter=blob:none --sparse https://github.com/quran-ws/quran-svg.git
   cd quran-svg && git sparse-checkout set mushafs/hafs/kfqc
   ```
4. **Raw GitHub, one file**: `https://raw.githubusercontent.com/quran-ws/quran-svg/main/mushafs/hafs/kfqc/svg/001.svg`. To get stable bytes, use a tag or commit instead of `main`.

Details, sizes and the CDN headers: [references/distribution.md](references/distribution.md).

## Features

**Show a page.** Fetch the page and put it inline. An `<img>` cannot receive clicks on the polygons.
```js
const base = 'https://cdn.quran.ws/svg/pages/v1.1.1/warsh-kfqc/';
host.innerHTML = await (await fetch(base + '050.svg')).text();
const svg = host.querySelector('svg');
```

**Tap an ayah.** Each ayah is a root-level `path.ayahPolygon` with `surah`, `ayah` and `number` (`%03d%03d`) attributes. The numbers use the mushaf's own counting. The polygon is above the glyphs in Hafs and below them in the other four mushafs, so always turn off pointer events on the glyphs:
```css
.ayahPolygon { fill-opacity: 0; cursor: pointer; }
svg path:not(.ayahPolygon) { pointer-events: none; }
```
```js
svg.addEventListener('click', e => {
  const p = e.target.closest('path.ayahPolygon'); if (!p) return;
  console.log(p.getAttribute('surah'), p.getAttribute('ayah'));
});
```

**Highlight an ayah.** The polygon already has `fill-opacity="0"`. Set a fill and an opacity:
```js
const p = svg.querySelector('path.ayahPolygon[surah="2"][ayah="6"]');
p.setAttribute('fill', '#15705d'); p.setAttribute('fill-opacity', '0.3');
```

**Draw ayah regions without the SVG.** `json/NNN.json` lists `{surahNumber, ayahNumber, x, y, polygon}` for each ayah on the page. `polygon` has two shapes. On pages 3+ it is SVG path data, and on pages 1–2 it is an `x,y x,y` point list. Convert it with `polygonToPath()` from [references/format.md](references/format.md).

**Show one surah of a shared page.** If a page holds more than one surah, there is also a file such as `106-surah4.svg` for each surah part (118 files in each mushaf). These files have only a cropped `viewBox`. They keep the ink of the whole page and all of the page's polygons. The JSON file with the same name has the same records as the page JSON.

**Find the first page of a surah.** `surah.json` has 114 records: `number, nameArabic, nameEnglish, nameTranslation, ayahCount, pageNumber, juzNumber, headerPosition`.

**Find the page of an ayah.** `markers.json` has one `{page, ayah, x, y}` entry for each ayah. Its `ayah` field is the global running index (1..N) in that mushaf, not the ayah number in the surah. There is no surah field. Convert with `ayahCount` from the same mushaf's `surah.json`:
```js
const [surahs, markers] = await Promise.all(
  ['surah.json', 'markers.json'].map(f => fetch(base + f).then(r => r.json())));
const pageOf = (s, a) => {
  const n = surahs.filter(x => x.number < s).reduce((t, x) => t + x.ayahCount, 0) + a;
  return markers.find(m => m.ayah === n).page;
};
```

**Style the ayah markers.** The markers are in `g#ayah_markers > g.ayah-mark`. Each one holds a `g.ayah-mark-ornament` and a numeral group with `ayah:x`/`ayah:y` (the centre of the marker). Marker groups have no ayah key.

**Work offline.** Ship `svg-br/NNN.svg.br` (Hafs: 72 MB, against 414 MB of `svg/`) and serve the files with `Content-Encoding: br`, or unpack the release zips.

**Rebuild or audit.** The `tools/` folder (MIT, Python) contains `build_ayah_polygons.py`, `audit_ayah_polygons.py`, `draw_missing_rosettes.py` and the marker tools. See [references/distribution.md](references/distribution.md).

## Data formats

The SVG tree, polygon attributes, `verse-N` ids, viewBox rules, both polygon shapes, `surah.json`, `markers.json` and the stacking order of each edition: [references/format.md](references/format.md).

## Licence

| Path | Licence |
|---|---|
| `mushafs/` | CC BY 4.0 for the metadata, polygon layer, indexes and structure |
| page artwork in `mushafs/` | KFGQPC's. The repo does not license it. KFGQPC allows personal, commercial, governmental, digital, media, web and software use. The only restriction is on printing physical mushafs in Saudi Arabia by anyone other than the Complex, and importing them for commercial sale (Royal Decrees 136/8 and 9/B/46356). |
| `tools/`, `.github/` | MIT |

You do not have to give CC BY attribution when you use the material in an application, website, service, API, bot, tool, research work or product. You must give attribution if you republish the data as data. The licence treats ML training and indexing as use.

Provenance: the five sources are KFGQPC "Digital Mushaf master files" (Adobe Illustrator, 604 `.ai` pages each). The original host answers only from inside Saudi Arabia. There is a byte-identical mirror at `https://cdn.quran.ws/KFGQPC/resources/dm/douri-1443/Douri-1443.zip` (see `docs/PROVENANCE.md` and quran-ws/kfgqpc-resources). The shipped SVG is not a pixel copy of the `.ai` file: the frame, the running header and the page number are removed, the page is cropped to the text block, and the ayah markers are redrawn.

## Gotchas

- The stacking order is different in each edition: Hafs polygons are on top, and the other four are beneath the glyphs. Test hit-testing on Warsh (closed #14).
- `markers.json` `ayah` is a global index with no surah field (open #11).
- In Warsh and Qalun, the `markers.json` x/y values (and `ayah:x`/`ayah:y`) are not in page space. They are moved by a translation that changes from page to page (about dx +225…+288, dy −365). Hafs, al-Duri and Shu'bah use page space (open #13).
- The viewBox changes. Pages 3–604 use `0 0 345 550`, but Warsh and Qalun use `-6 0 345 550`. Pages 1–2 have a negative origin that is different in each mushaf, and the per-surah files are cropped. Always read the viewBox from the file.
- Pages 1–2 fill only about 20–23% of the 345×550 box. To fit them, use `getBBox()` or the union of the polygons.
- The `id="verse-N"` value is an opaque global integer, and the ranges are different in each mushaf (Hafs 1..6236, Warsh 18709..24922). Do not parse it.
- Polygons are rectangular line bands. Where two ayahs share a line, a polygon can include a small part of the ink of the next ayah.
- If an ayah continues onto the next page, it gets a polygon on both pages.
- `id="verse-13"` contains the string `d="`. A regex that reads a polygon's `d` must require whitespace before it.
- The README documents `https://cdn.quran.ws/svg/pages/latest.json` and `…/v1.1.1/manifest.json`, but both return 404. Hard-code `v1.1.1`.
- al-Duri `markers.json` has 6218 entries: the count of the 1443H print, which `quran-text` publishes as `duri-kfgqpc-1443`. Its riwayah file `duri` follows the 1436H print and has 6217. They differ only at 67:9.
- Tags `v1.0.0` and `v1.1.0` exist, but v1.1.1 is the only release object, and the v1.1.0 assets were withdrawn. v1.1.0 used the class names `ayah_marker` and `ayah_marker_mark`.
