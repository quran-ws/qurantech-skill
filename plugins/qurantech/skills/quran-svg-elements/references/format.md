# quran-svg-elements format (v2.0.0)

Checked 2026-12-06 against `origin/main` @ `2e9e8c6`, the v2.0.0 words tarball and the live CDN. The full spec is in the bundle at `schema/FORMAT.md` (about 77 KB). When FORMAT.md and the files disagree, this page documents the files.

## Bundles and profiles

| Bundle | Page schema | Difference |
|---|---|---|
| words | 1.0.0 | the v1.1.2 page shape, plus `data-w` |
| letters | 2.0.0 | each `g.word` holds one `g.letter` for each letter, so the ink is one level deeper. 333,220 letter groups; 89,844 contours cut into 261,953 pieces. Pages: 588.4 MiB raw, against 421.0 MiB for the words bundle. |

There are two build profiles (FORMAT §2):

- `production` is what the releases and the CDN ship (`VERSION.json` `profile`).
- `dev` is the default build. It adds `g.ligature`, `path.ayahPolygon` (FORMAT gives `id="ayah-N"`, unverified on a dev build), inline `data-rasm`, `data-rasm-imlai`, `data-search`, `data-qpc`, `data-element-id` and `data-sig`.

To detect the profile: `doc.querySelector('g.ligature') !== null` means dev. A letter page has no ligature layer in either profile, so mushaf.js uses `data-element-id` there.

## Root `<svg>`

```
data-mushaf="hafs-kfqc" data-qiraah="asim" data-riwayah="hafs" data-edition="kfgqpc-1441"
data-riwayah-name-ar="…" data-riwayah-name-en="Hafs 'an Asim" data-ayah-numbering="kufi"
data-ayah-total="6236" data-decomposition="word|letter" data-page="3"
viewBox="0 0 345 550"  xmlns:ayah="https://quranpedia.net"
```

Since 2026-09-04, every page has the viewBox `0 0 345 550`, including pages 1–2. `data-ayah-total` depends on the counting system (Kufi 6236), so do not treat it as a constant. `data-mushaf` is `hafs-kfqc`, but the indexes say `hafs-kfgqpc` (issue #12).

## Element tree (production)

```
svg
└ g[transform=matrix(1.3333 0 0 -1.3333 -55|-115 640)]      page frame, y flipped (pp.1–2: -82.6891 680.4777)
  ├ g#ayah_markers.ayah_markers                             all medallions, in DESCENDING ayah order
  │ └ g.ayah-mark#mk-S-A[data-ayah-key="S:A"]
  │   ├ g.ayah-mark-ornament[transform] > path[data-kind=ayah_mark_ornament]
  │   └ g[transform][ayah:x][ayah:y] > path[data-kind=ayah_number]
  └ g#content
    └ g.line[data-line=1..15]                               (1..8 on pages 1–2)
      └ g[transform=translate(x y)]                         line frame
        ├ g.ayah-fragment[data-ayah-key][data-ayah-mark="mk-S-A"][data-fragment][data-ayah-fragments]
        │   [data-juz-start|data-hizb-start|data-nisf-start|data-rubu-al-hizb-start]
        │ └ g.word[data-word-key="S:A:W"][data-w][data-rasm-uthmani]
        │   ├ path[data-kind=body|mark] …                   words bundle
        │   └ g.letter[data-index][data-text][data-at] > path …   letters bundle; word-level marks stay direct children
        ├ g.surah-name[data-sid][data-surah-name-ar][data-surah-name-latin][data-surah-name-en]
        │   [data-revelation-place][data-ayah-count] > path[data-kind=header_ink]
        ├ g.basmalah[same attributes] > path[data-kind=header_ink]       not for surahs 1 and 9
        ├ g.sajdah-mark[data-mark=sajdah][data-ayah-key] > path[data-mark=sajdah_mark|sajdah_line][data-standalone=1]
        └ g.division-mark[data-mark=hizb][data-ayah-key][data-rubu-al-hizb][data-rubu-al-hizb-in-hizb]
            [data-nisf][data-hizb][data-juz]
```

- The line frame is different for each line on pages 1, 2, 17 and 144. Pages 17 and 144 emit one fragment for each word.
- The surah-name and basmalah attributes appear only on a surah's first page.
- A medallion's `id` (`mk-S-A`) is unique across the mushaf, because no Hafs ayah spans two pages.

## Attributes

### Keys

| Attribute | On | Meaning |
|---|---|---|
| `data-word-key` | `g.word` | `surah:ayah:word`, 1-based, dense, unique. This is the key. Words have no `id`. Word N is word N of that ayah in the `quran-text` release. |
| `data-w` | `g.word` | the global word number from `quran-text`. It is the same in every riwayah and is not dense: 1–77,434 over 77,432 words. 25685 is not written in Hafs, and `72:16:1` carries two numbers. It was removed in 1.1.2 and came back in 2.0.0. |
| `data-rasm-uthmani` | `g.word` | the display text (the only inline text form in production) |
| `data-ayah-key` | fragment, `g.ayah-mark`, sajdah and division groups | `surah:ayah` |
| `data-ayah-mark` | `g.ayah-fragment` | the id of the ayah's medallion. FORMAT §6.2 and §7 call it `data-mark`, and its recipes use `dataset.marker`. Both are wrong for the shipped files. |
| `data-fragment`, `data-ayah-fragments` | `g.ayah-fragment` | this fragment's number, and the fragment count |
| `data-juz-start`, `data-hizb-start`, `data-nisf-start`, `data-rubu-al-hizb-start` | `g.ayah-fragment` | a division starts here. All 240 rubʿ boundaries are tagged, including the 41 that have no rosette. |

### Letter attributes (letters bundle)

| Attribute | Meaning |
|---|---|
| `data-index` | 0-based position in the word, in reading order |
| `data-text` | the letter as the word's text writes it |
| `data-at` | the code-point offset into the word's `qpc` text. Mark paths can carry their own `data-at`. |
| `data-cut="1"` | on a body path that is a piece cut from a contour |

Inside a letter group, the body comes first, then the marks in the order they were found. Sort by `data-at`. Some mark paths have no `data-at` (2:72:4, 17:7:12, 52:37:7, sajdah). 1,670 strokes are `data-kind="body"` with a `data-mark` (the dagger alif, and two fused hamzahs at 21:28:4 and 22:76:4). Count marks with `path[data-mark]` to get the same count in both bundles.

### Path attributes

| Attribute | Values |
|---|---|
| `data-kind` | `mark`, `body`, `ayah_mark_ornament`, `ayah_number`, `header_ink`, `page_number`, `running_head` (the last two only on p17, outside the viewBox) |
| `data-mark` | one of the 35 active mark names ([marks.md](marks.md)) |
| `data-mark-family` | a space-separated list of tokens, matched with `~=`. Emitted values: `diacritic` (harakahs, `maddah`), `diacritic tanwin`, `dots`, `sifr`, `waqf`, `sajdah`, `reading_sign`. Some marks have no family. |
| `data-form` | `staggered` or `stacked`, on tanwin only (missing on 48) |
| `data-iqlab` | `iq-S-A-W` (not complete) |
| `data-pair` | `mnq-S-A-n`, for waqf al-muʿanaqah pairs |
| `data-standalone="1"` | with `data-ayah-key`, on sajdah paths (and on hizb paths in the words bundle) |
| `fill="#231f20" fill-rule="evenodd"` | on all ink |

`data-element-id`, `data-sig` and `data-duplicate` are not in production v2.0.0. The mushaf.js docs describe a second ring path with `data-duplicate="1"` on pages 1–2. On the v2.0.0 CDN page 1 (checked 2026-12-06), each medallion has one ornament path and one numeral path, and there is no `data-duplicate`.

### Coordinates

Path coordinates are in the line frame, inside the y-flipped page frame. To get viewBox units, multiply the page matrix by the line translate. No `<path>` has a `transform`. Odd and even pages differ by 60 units in raw x. The word boxes in the sidecar are already in viewBox units.

## Text forms (FORMAT §6.1)

| Form | Where (production) | Use |
|---|---|---|
| `rasm_uthmani` | `data-rasm-uthmani` and the sidecar | display; the text of record |
| `rasm` | sidecar | the skeleton of the ink; not for search |
| `rasm_imlai` | sidecar | modern spelling with marks |
| `search` | sidecar and `index/words.json` | the search key. Nothing is folded (أ/إ/آ, ى/ي, ة/ه are kept). |
| `qpc` | sidecar | KFGQPC UthmanicHafs v3 code points, from `quran-text` |

The forms disagree on purpose at iqlab sites and at open tanwin (U+08F0–08F2 is in `rasm_uthmani`, not in `qpc`).

## Index files

### `index/by-page/NNN.json` (sidecar)

```
{schema: "quran-svg-elements/page-words", schema_version: "1.0.0" | "2.0.0", edition, page, count,
 view_box, box_space: "viewBox units of pages/NNN.svg", license, rights,
 words: [{word_key, w, ayah_key, line, box: [x0, y0, x1, y1],
          rasm_uthmani, rasm, rasm_imlai, search, qpc}]}
```

In the letters bundle there are also top-level `letters` and `letters_unsplit` fields, and a `letters` field on each word.

### `index/pages.json`

`pages: [{page, first_ayah, last_ayah, ayahs, words, marks, lines, surahs: […], banners: […], divisions: {"S:A": {juz, hizb, rubu_al_hizb}}, view_box}]`. The letters bundle adds `letters` and `letters_unsplit`.

### `index/surahs.json`

`surahs: [{number, name_arabic, name_english, name_latin, ayah_count, has_basmalah, pages: [first, last], revelation_order, revelation_place}]`

### `index/divisions.json`

`juz[30] {ayah_key, juz, page}`, `hizb[60]`, `nisf[60]`, `rubu_al_hizb[240] {ayah_key, half, hizb, juz, page, rubu_al_hizb, rubu_al_hizb_in_hizb}`, `division_marks[199]` (the drawn rosettes).

### `index/words.json`

This file is columnar. Read `fields`, and do not assume the order:

```json
{"fields": ["word_key", "w", "page", "line", "rasm_uthmani", "search"],
 "rows": [["1:1:1", 1, 1, 2, "…", "…"], …], "count": 77432}
```

```js
const { fields, rows } = await (await fetch(base + 'index/words.json')).json();
const col = Object.fromEntries(fields.map((f, i) => [f, i]));
const pageOfWord = new Map(rows.map(r => [r[col.word_key], r[col.page]]));
```

v1.1.x files did not have the `w` column.

### JSON Schemas

The bundle has `schema/{page-words,pages,surahs,divisions,words,version}.schema.json` (JSON Schema 2020-12) and `schema/mark-taxonomy.json`. They are not on the CDN.

## Without the library

```js
svg.addEventListener('click', e => {
  const w = e.target.closest('g.word'); if (!w) return;
  console.log(w.dataset.wordKey, w.closest('g.ayah-fragment').dataset.ayahKey);
});
doc.querySelectorAll('g.ayah-fragment[data-ayah-key="2:255"] g.word path')
   .forEach(p => p.setAttribute('fill', '#0a7'));
const frag = doc.querySelector('g.ayah-fragment[data-ayah-key="2:255"]');
const medallion = doc.getElementById(frag.dataset.ayahMark);
doc.querySelectorAll('path[data-mark-family~="tanwin"]');   // ~=, not =
```
