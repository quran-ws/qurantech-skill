---
name: quran-svg-elements
description: Use when you need Hafs mushaf pages as SVG with the ink split into lines, ayah fragments, words, letters and named marks - clickable words, letter highlighting, word search on the page, cropping an ayah or word to an image, hiding or colouring harakat, dots or waqf signs, memorisation masks, follow-along highlighting, theming the page. Triggers - quran-ws/quran-svg-elements, cdn.quran.ws/svg/elements, hafs-kfgqpc, words bundle, letters bundle, g.word, g.letter, data-word-key, data-w, data-ayah-key, data-ayah-mark, data-mark, data-mark-family, mark-taxonomy.json, index/by-page sidecar, words.json, pages.json, divisions.json, mushaf.js, MushafPage, createLoader, attachSelection, 77,432 words. Not for other riwayat (use quran-svg) or a hosted ayah image (use quran-png).
---

# quran-svg-elements

quran-svg-elements is a set of Hafs mushaf pages from Quran.ws in which the printed ink is split into groups: line, ayah fragment, word, letter (letters bundle only), and one path for each letter body or named mark. The pipeline regroups the ink and never redraws it, so the page is pixel-identical to the print artwork. There is one edition, `hafs-kfgqpc`: the KFGQPC Madani mushaf, "V4 1441H print", 604 pages, 77,432 words, 6,236 ayahs and 114 surahs. The artwork input is the `quran-svg` v1.1.1 Hafs pages. The word segmentation and the text forms come from the `quran-text` release. The files contain no `<text>`, audio, translation, tafsir or timings. Maturity: "Pages & Assets, Beta". Latest release: v2.0.0 (2026-11-22). Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

| Need | Use |
|---|---|
| Word-level or letter-level interaction, marks, crop and search on Hafs pages | `quran-svg-elements` |
| Ayah-level tap and highlight in any of five riwayat | `quran-svg` |
| A ready PNG, SVG or PDF of an ayah range over HTTP | `quran-png` (it renders from the v1.0.0 bundle of this project) |
| The text by itself, and word numbering across riwayat | `quran-text` |
| Ornaments from other printed mushafs | `quran-assets` |

## Get it

There is no npm or pip package (`@quran.ws/quran-svg-elements`, `@quran.ws/elements` and `@quran.ws/mushaf` return 404). The npm package `mushaf.js` is an unrelated third-party package.

1. **Release v2.0.0**: two bundles, and each one unpacks to `quran-svg-elements-hafs-kfgqpc/`.
   ```sh
   gh release download v2.0.0 -R quran-ws/quran-svg-elements -p '*-words.tar.gz*'    # 109,298,819 B
   gh release download v2.0.0 -R quran-ws/quran-svg-elements -p '*-letters.tar.gz*'  # 184,429,988 B
   shasum -a 256 -c quran-svg-elements-hafs-kfgqpc-words.tar.gz.sha256
   ```
2. **CDN** (immutable; the edge negotiates zstd, br or gzip):
   `https://cdn.quran.ws/svg/elements/v2.0.0/{words|letters}/pages/NNN.svg` and `…/{words|letters}/index/by-page/NNN.json`. `https://cdn.quran.ws/svg/elements/latest.json` names the current version. v1.1.1 and v1.1.2 use a flat layout (`…/v1.1.2/pages/NNN.svg`). v1.0.x and v1.1.0 are not on the CDN.
3. **The mushaf.js library** is only in the repo: copy `docs/shipping/lib/` (v0.3.0).

The two bundles, the CDN manifests, the version history and the checksums: [references/distribution.md](references/distribution.md).

## Features

The examples use mushaf.js. For each feature, the plain-DOM equivalent is in [references/format.md](references/format.md). The full library API is in [references/mushaf-js.md](references/mushaf-js.md).

```js
import { createLoader } from './lib/mushaf.mjs';          // copied from docs/shipping/lib
const load = createLoader({ root: 'https://cdn.quran.ws/svg/elements/', version: 'v2.0.0',
                            level: 'words', words: true });  // words: true attaches the sidecar
const page = await load(42);
stage.append(page.el);
```

**Tap a word or ayah.** The tap test is gap-aware. A tap between two words goes to the preceding word.
`page.onTap(({ wordKey, ayahKey, exact }) => show(wordKey, ayahKey));`
Without the library: `e.target.closest('g.word').dataset.wordKey`.

**Highlight.** `page.highlightAyah('2:255')` draws a band and colours the ink. `page.band(target, {fill, opacity})` draws a single `<path>` behind the ink. `page.highlight(target, {fill})` recolours the ink. Each call returns a handle with `.remove()`.

**Letters** (letters bundle only, `level: 'letters'`). `page.hasLetters`, `page.word('2:6:2').letter(1)`, `page.letterAt(wordKey, offset)`, `page.highlight({ wordKey: '2:6:2', letter: 1 })`, `page.onTap(r => r.letter, { level: 'letter' })`.

**Text of anything.** `page.text('2:255')`, `page.text({ line: 7 })` and `page.text('page', { form: 'search' })` keep the printed line breaks. There are five forms: `rasm_uthmani`, `rasm`, `rasm_imlai`, `search`, `qpc`.

**Search on the page.** `page.search(query, { mode: 'exact' })` returns `[{word, wordKey, value, index}]`. The modes are `includes`, `exact`, `prefix` and `regex`. If a strict search finds nothing, a second, looser pass runs. On production pages, search needs the sidecar.

**Marks.** `page.hideMarks({ family: 'diacritic' })`, `page.styleMarks({ family: 'dots' }, { fill: '#b03030' })`, `page.marks({ name: 'small_meem' })`. There are 36 mark names in the registry: [references/marks.md](references/marks.md).

**Theme.** `page.theme({ paper, ink, diacritics, dots, waqf, sifr, marker, numeral })`. `paper` becomes a `<rect>`, so the theme stays when you crop or export.

**Ayah markers.** `page.styleAyahMarks({ ring, numeral, scale, hide, replaceRing })`. `setAyahMark()` loads replacement rings from QuranPedia's `ayah-marks` set at runtime. `dressPage()` loads ornaments from `quran-assets` at runtime.

**Crop and export.** `page.crop('2:255')` returns a standalone SVG. You can also crop a word (`'2:255:1'`) or a line (`{ line: 4 }`). Then:
`img.src = await toPngDataUrl(page.crop('2:255'), { scale: 4, background: '#fbf9f4' });`

**Copy real text.** `attachSelection(page, { citation: true })`: the user drags, and Ctrl+C copies `rasm_uthmani` followed by `(2:255)`. The selection always covers whole words.

**Memorisation.** `const m = mask(page, '2:255'); m.revealNext();` The `reveal(page, { lit: 3 })` mode greys the page and inks the current position.

**Follow a recitation.** `const f = await followRecitation(page, { timings, onWord }); await f.play();`. If the word counts do not match, the ayah is followed as a whole and the mismatch is reported in `f.mismatches`. Without `timings`, the library fetches word timings from the quran.com API (recitation id 9), a default this plugin does not use. Always pass `timings` built from MP3Quran word timings (see the `mp3quran` skill):
```js
// rows from GET /v4/recitations/{id}/surahs/{s}/word-timings: [ayah, position, startMs, endMs, occurrence]
const timings = {};
for (const [a, pos, start, end, occ] of rows) {
  if (occ !== 1) continue;                       // first recital of each word only
  (timings[`${s}:${a}`] ??= [audioUrl, []])[1][pos - 1] = [start, end];
}
const f = await followRecitation(page, { timings, onWord });
```

**Fill a phone screen.** `fitToViewport(page, { element: stage, observe: true })` adds leading between the lines. It does not scale the glyphs.

**Accessibility.** `annotate(page, { level: 'both' })` adds `role`, `aria-label` and `<title>` to the page.

**Metadata without a database.** `page.surahs()`, `page.divisions()`, `page.sajdahs()`, `page.ayahKeys()`. For lookups across pages, use `index/pages.json`, `index/surahs.json`, `index/divisions.json` and `index/words.json`.

## Data formats

Summary: the root `<svg>` has `data-mushaf`, `data-riwayah`, `data-decomposition` and `data-page`. The tree is `g.line > g.ayah-fragment[data-ayah-key][data-ayah-mark] > g.word[data-word-key][data-w][data-rasm-uthmani] > (g.letter >) path[data-kind][data-mark]`. The medallions are in `g#ayah_markers > g.ayah-mark#mk-S-A`. The per-page sidecar holds the box and all five text forms for each word. `index/words.json` is columnar.

The element tree, every attribute, the index schemas and `words.json`: [references/format.md](references/format.md). The mark registry and special sites: [references/marks.md](references/marks.md).

### 77,432 words and `data-w` up to 77,434

`data-word-key` (`surah:ayah:word`) is dense and unique. `data-w` is the global word number from `quran-text`. It is the same in every riwayah, so it is not dense. In Hafs it runs from 1 to 77,434 over 77,432 words. Number 25685 is not written in Hafs, and `72:16:1` carries two numbers. To join with `quran-text`, use the keys, not the strings: 49.93% of words are not byte-identical between the two projects (issue #18).

## Licence

| Path | Licence |
|---|---|
| bundle `pages/` | CC BY 4.0 for the decomposition. The ink is KFGQPC's. |
| bundle `index/`, `schema/`, `README.md`, `NOTICE.md`, `VERSION.json`, `CHECKSUMS.txt` | CC BY 4.0 |
| repo `docs/` | CC BY 4.0 |
| repo `tools/`, `.github/` | MIT |
| repo `conformance/` | MIT for the tests, CC BY 4.0 for the specs |
| repo `.cache/`, `LICENSES/` | third-party |
| `docs/shipping/lib/` (mushaf.js) | **Not decided.** The lib README says "to be decided". By the repo map, `docs/` is CC BY 4.0. Treat the library licence as unresolved. |

Every JSON file carries `license: "CC-BY-4.0"` and a `rights` string. The `rights` string says that the artwork and the Quranic text are KFGQPC's and are not licensed. You do not have to give CC BY attribution when you use the material inside a product. Letter division in the letters bundle comes from DigitalKhatt `medinamushafanalyzer` (MIT, commit `056191f`, credit Dr. Amine Anane). Keep the credit in `NOTICE.md` when you republish the letters. The v1.0.0 bundle shipped a placeholder `LICENSE`. This was fixed in v1.0.1.

## Gotchas

- An ayah is N `g.ayah-fragment` siblings, one for each printed line. `querySelector` returns only the first one. Use `querySelectorAll`, and compare the count with `data-ayah-fragments`.
- The FORMAT spec does not match the files. The files link a fragment to its medallion with **`data-ayah-mark`** (`dataset.ayahMark`). FORMAT §6.2 and §7 call it `data-mark`, and its recipes use `dataset.marker`.
- `data-mark-family` in the files does not match `schema/mark-taxonomy.json`. Harakahs and `maddah` are emitted as `diacritic`, but the registry gives `null`. The attribute holds a list of tokens: select with `~=`, or by `data-mark` names.
- `CHECKSUMS.txt` lists `pages/*.svg.br` and `.svg.gz` files that the tarball does not contain. Verify with `shasum -a 256 --ignore-missing -c CHECKSUMS.txt`.
- The pages say `data-mushaf="hafs-kfqc"`, but every index and manifest says `hafs-kfgqpc` (issue #12).
- In the letters bundle, `g.word > path` no longer selects the ink. Use `g.word path`. 199 words after a hizb rosette start with `۞` and U+00A0 in `rasm_uthmani`, `qpc` and `rasm_imlai`. To compare across bundles, use `rasm` or `search`.
- You cannot rebuild the v2.0.0 letters bundle from the public repo. `tools/build_release.sh`, `join_dk_letters.py`, `bundle_letters.py`, `audit_letter_ink.py` and `audit_letter_raster.py` are cited but are not in `origin/main`.
- `getBBox()` ignores parent transforms. Use the sidecar `box` or `word.box()`. Do not assign marks to words by geometry, because tanwin and the small waw or yaa can extend into the next word's gap.
- Text values can contain spaces (`37:130:3`, 367 `search` values). Do not split them on whitespace to get words.
- Pages 1–2 have 8 lines and a different page matrix. Read the line count and the viewBox from the file. Do not assume 15 lines.
- Open issues: #28 (p540, one kasratan emitted as two kasrahs), #25, #23, #22, #19, #18, #17, #16, #14, #12, #9. See [references/distribution.md](references/distribution.md).
