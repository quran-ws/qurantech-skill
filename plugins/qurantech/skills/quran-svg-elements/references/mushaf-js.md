# mushaf.js (working name), v0.3.0

Checked 2026-12-06 against `docs/shipping/lib/` on `origin/main` @ `2e9e8c6` (`version = '0.3.0'` in `core.mjs`). The full upstream reference is `docs/shipping/lib/API.md`.

## Status

- The library is only in the repo. It is not in the release tarballs, not on the CDN and not on npm. The npm package `mushaf.js` is an unrelated third-party package.
- Licence: **not decided.** The lib README and API.md say "to be decided", and no terms are given in the directory. By the repo licence map, `docs/` is CC BY 4.0. Treat the licence as unresolved before you ship the library.
- It is a set of browser ES modules with no dependencies and no build step. For a `<script>` tag, use `mushaf.global.js` (built by `node build-global.js`, global `Mushaf`).
- Tests: 357 Playwright assertions on pages 1, 42, 48, 176, 582 and 604, and 140 more on the letter layer. The OS clipboard is not covered.
- "mushaf.js", `MushafPage` and `Mushaf` are placeholder names.

Copy the files:

```sh
git clone --depth 1 https://github.com/quran-ws/quran-svg-elements.git
cp -r quran-svg-elements/docs/shipping/lib ./lib
```

## Modules

| File | Exports |
|---|---|
| `core.mjs` | `MushafPage`, `Word`, `Letter`, `Ayah`, `Line`, `createLoader`, `resolveRelease`, `MARK_REGISTRY`, `markNames`, `familyOf`, `categoryOf`, `stripArabicMarks`, `foldArabic`, `normalizeQuery`, `loosenQuery`, `boxInView`, `whileRendered`, `letterResult`, `datasetKey`, `TEXT_FORMS`, `SVGNS`, `XHTMLNS`, `version`. Imports nothing. |
| `layout.mjs` | `setLineGap`, `gapToFill`, `wastedFraction`, `fitToViewport` |
| `overlay.mjs` | `acquireHitLayer`, `hasHitLayer`, `onWordHover`, `onWordClick`, `wordTooltip`, `wordAt` |
| `selection.mjs` | `attachSelection` |
| `memorize.mjs` | `mask`, `maskFrom`, `reveal` |
| `a11y.mjs` | `annotate` |
| `view.mjs` | `scrollIntoView` |
| `raster.mjs` | `toCanvas`, `toPngDataUrl`, `toPngBlob`, `toSvgDataUrl` |
| `atlas.mjs` | `MushafAtlas`, `loadAtlas`, `atlasFrom` |
| `markers.mjs` | `loadMarkSet`, `readOutline`, `numberCentre`, `setAyahMark`, `resetAyahMarks`, `hasSwappedMarks`, `colourAyahMarks`, `fitTransform` |
| `ornaments.mjs` | `ORNAMENT_TYPES`, `loadOrnamentSet`, `readOrnament`, `dressPage`, `resetOrnaments`, `hasOrnaments`, `colourOrnaments` |
| `recite.mjs` | `followRecitation` |
| `mushaf.mjs` | barrel: re-exports everything |

## Conventions

- **`target`**: anything that `page.resolve()` accepts. This can be `'page'`, an ayah key `'2:255'`, a word key `'2:255:3'`, `{line: 7}`, `{ayah, wordKeys, surah}`, a `Word`, `Ayah`, `Line` or `Letter`, an element, `{wordKey, letter: i}`, `{wordKey, at: n}`, or an array of these.
- **`form`**: `'rasm_uthmani' | 'rasm_imlai' | 'qpc' | 'rasm' | 'search'` (`TEXT_FORMS`). A production page has only `rasm_uthmani` inline. The other four forms come from the sidecar, and they are `null` until the sidecar is attached.
- **Handles**: every call that changes the page returns an object with `.remove()`, which undoes only that call. There is no global reset.
- **Ownership**: `MushafPage.load()` and `page.clone()` return a page that you own. `new MushafPage(el)` wraps your element without cloning it.

## Loading

`createLoader(options)` returns `async load(n)`. Pages are cached, and each call returns a clone.

| Option | Default | Notes |
|---|---|---|
| `baseUrl` | `'pages/'` | prefixed to the file name |
| `pad`, `ext` | `3`, `'.svg'` | `42` becomes `pages/042.svg` |
| `name` | | `n => fileName` |
| `fetch` | `globalThis.fetch` | |
| `cache` | `true` | |
| `stripPolygons` | `true` | removes the dev-only `path.ayahPolygon` layer |
| `words` | `null` | attaches `index/by-page/NNN.json`. `true` means `baseUrl + '../index/by-page/'` (or the release index). It can also be a string base or `n => url`. If the fetch fails, it throws. |
| `root` + `version` | | `root: 'https://cdn.quran.ws/svg/elements/'`, `version: 'v2.0.0'` or `'latest'`. The page base is read from the manifests, and `baseUrl` is ignored. |
| `level` | `'words'` | `'words'` or `'letters'`, used with `version` |

`load.release()` returns `{version, level, layout: 'levels'|'flat', base, pages, index, manifest, levels}`, or `null` for a plain `baseUrl` loader.

`resolveRelease({root, version, level, fetch})`: a manifest with `levels` (v2.0.0 and later) uses `{v}/words/pages/` and `{v}/letters/pages/`. A manifest without `levels` (up to v1.1.2) uses `{v}/pages/`. It throws for `letters` on a version that has only words.

Other ways to get a page: `MushafPage.load(n, options)`, `MushafPage.parse(svgText, options)`, `new MushafPage(svgEl, {number, stripPolygons})`, `page.clone()` (ids get a namespace). `page.attachWords(sidecar)` returns the record count. `page.hasForm(form)` returns a boolean.

## Identity

`page.el`, `page.number`, `page.profile` (`'dev'|'production'`), `page.decomposition` (`'word'|'letter'|'ayah'|null`), `page.hasLetters`, `page.letterCount`, `page.viewBox` `{x, y, w, h}` (read from the file), `page.summary()`, `page.stripPolygons()`, `page.refreshGeometry()`.

## Metadata

| Call | Returns |
|---|---|
| `page.surahs()` | `{number, arabic, latin, english, revelationPlace, ayahCount, hasBanner, hasBasmalah}[]`. A surah that does not start on the page has only `number` and `hasBanner: false`. |
| `page.divisions()` | `{juz, hizb, nisf, rubu_al_hizb}`, each `{n, ayahKey, line}[]` for divisions that start on this page |
| `page.divisionMarks()` | the drawn rosettes: `{el, ayahKey, rubu_al_hizb, rubuAlHizbInHizb, nisf, hizb, juz}[]` |
| `page.sajdahs()` | `{el, sign, ayahKey, line}[]` |
| `page.ayahMarks()` | `{el, ayahKey, id, ring, numeral}[]` |
| `page.ayahMarkGroups()` | every `.ayah-mark` element |
| `page.ayahKeys()` | ayah keys in reading order |

## Words, ayahs, lines

- `page.words({line, ayah, surah, wordKeys})` returns `Word[]`. `page.word(key)` returns a `Word` or `null`. `page.wordCount`. `page.resolve(target)` returns `Word[]`.
- `Word`: `el`, `wordKey`, `surah`, `ayah`, `number`, `ayahKey`, `line`, `text` (all five forms), `form(which)`, `paths()` (at any depth), `box()` (viewBox units, `{x, y, w, h, x0, y0, x1, y1}`), `letters()`, `letter(i)`, `letterAt(offset)`, `wordMarks()`.
- `page.ayah(key)` returns an `Ayah`: `ayahKey`, `surah`, `number`, `fragments`, `fragmentCount`, `isComplete`, `markId`, `mark`, `lines`, `words()`, `text(form)`. `page.ayahs()`.
- `page.lines()`, `page.line(n)`, `page.textLines()`, `page.lineNumbers()`. `Line`: `number`, `words()`, `text(form)`, `isHeader`, `box()`.

## Letters (letters bundle; on a word page they return `[]` or `null` and do not throw)

`page.letters(target)`, `page.letter(wordKey, i)`, `page.letterAt(wordKey, offset)`, `page.letterOf(node)`, `page.letterHitTest(x, y, {space, maxDistance, gapBias, word})`. The hit test returns `{letter, word, wordKey, index, at, ayahKey, line, distance, exact}`.

`Letter`: `el`, `word`, `wordKey`, `ayahKey`, `line`, `index`, `text`, `at`, `qpc` (needs the sidecar), `key` (`'wordKey/index'`, a label only), `paths()`, `body()`, `isCut`, `marks()` (in `data-at` order), `markNames()`, `box()`.

```js
const page = await createLoader({ root: 'https://cdn.quran.ws/svg/elements/', version: 'latest',
                                  level: 'letters', words: true })(3);
if (page.hasLetters) {
  const w = page.word('2:6:2');
  w.letters().map(l => [l.index, l.at, l.markNames()]);
  const h = page.highlight(w.letter(1), { fill: '#15705d' });
  page.onTap(r => console.log(r.letter?.key), { level: 'letter' });
}
```

## Text and search

- `page.text(target, {form, wordSep, lineSep})` returns a string that keeps the printed line breaks.
- `page.search(query, {form: 'search', mode: 'includes'|'exact'|'prefix'|'regex', normalize: true, loose: true, limit})` returns `{word, wordKey, value, index}[]`. On a production page without the sidecar, it throws. If the strict pass finds nothing, `loose` runs a second pass with `loosenQuery`. Do not search with the `'rasm'` form.
- Arabic helpers: `normalizeQuery(s)` (strip, fold and collapse whitespace), `stripArabicMarks(s)`, `foldArabic(s)` (أإآٱ→ا, ى→ي, ة→ه, ؤ→و, ئ→ي), `loosenQuery(s)` (also drops bare alef and hamzah).

```js
const hits = page.search(query, { mode: 'exact' });
page.highlight(hits.map(m => m.word), { fill: '#c0392b' });
```

## Highlighting

- `page.band(target, {padX: 1.2, fill: '#d6a326', opacity: 0.30, height: 'pitch'|'ink', padY: 0, seam: 0.25, className: 'mushaf-band'})` draws one `<path>` with one subpath for each line, and `fill-rule="nonzero"`. It is behind the ink and has no pointer events. The handle is `{el, path, d, bands, boxes, seam, remove()}`.
- `page.highlight(target, {className, fill, opacity})` recolours the ink. `remove()` restores the previous values.
- `page.highlightAyah(key, {band, ink})` returns `{band, ink, bands, remove()}`. Pass `{ink: false}` to draw only the band.
- `page.clearBands(className?)`. `page.lineBands()` returns a `Map<line, {y0, y1, mid, inkY0, inkY1}>`.

## Hit testing and pointer events

- `page.hitTest(x, y, {space: 'client'|'view', maxDistance, gapBias: 0.6})` is pure geometry. It returns `{word, wordKey, ayahKey, line, distance, exact}` or `null`.
- `page.enableHitTargets({halo: 1.6})` adds a transparent stroke so that tap targets are wider.
- `page.onTap(handler, {level: 'word'|'ayah'|'letter', event: 'click', halo, maxDistance, gapBias, root})`.
- Overlay (`overlay.mjs`): `acquireHitLayer(page, {mount, form, pad})` is reference-counted: call `release()` once for each acquire. Also `hasHitLayer(page)`, `onWordHover(page, fn, {level, maxDistance, gapBias, onLeave})`, `onWordClick(page, fn, opts)`, `wordAt(page, clientX, clientY, opts)`, and `wordTooltip(page, render, {className: 'mushaf-tip', visibleClass: 'on', gap: 8, pad: 4})`.

```js
const tip = wordTooltip(page, w => gloss[w.wordKey] || null, { className: 'q-tip' });
```

## Marks, theme, ayah markers

- `page.marks({name, family, category, wordKey, ayah, line})`, `page.styleMarks(selectorOrPaths, cssObject)`, `page.hideMarks(selector)`. The functions `markNames({family, category, name})`, `familyOf(name)`, `categoryOf(name)` and `MARK_REGISTRY` are also exported. See [marks.md](marks.md).
- `page.theme({paper, ink, diacritics, dots, waqf, sifr, marker, numeral, marks: {name: colour}})` adds a scoped `<style>`. `paper` becomes a `<rect>`.
- `page.styleAyahMarks({ring, numeral, scale, hide, replaceRing})`. `replaceRing` is `true` for a circle, or `fn(box, marker) => Element`. Also `page.hideAyahMarks()`.

```js
page.hideMarks({ family: 'diacritic' });
page.theme({ paper: '#0d1b2a', ink: '#cfe3ff', diacritics: '#7fb0e8' });
```

### Replacement ayah markers (`markers.mjs`)

The library ships no outlines. It fetches them at runtime. The reference set is QuranPedia's `ayah-marks` (47 markers, 20 designs). Each marker carries the licence of its source font family, and these licences differ. Check `collection.json` before you redistribute any marker.

`loadMarkSet(baseUrl, {fetch, cache})` returns a set with `list()`, `families()`, `record(id)` and `outline(id)`. `outline(id)` returns `{id, viewBox, box, groups, parts, number}`. `setAyahMark(page, outline, {target: 'page', size: 1, colours, anchorOnNumber: true, decorative: false})`, `resetAyahMarks(page)`, `hasSwappedMarks(page)` and `colourAyahMarks(page, {part: colour})` are also exported. The primitives are `readOutline`, `numberCentre` and `fitTransform`. The parts are `fill-base`, `fill-1`, `fill-2`, `fill-3`, `ink-base`, `ink-1` and `ink-2`, set through CSS custom properties (`--ink-base`). The printed numeral never changes.

```js
const set = await loadMarkSet('https://quranpedia.github.io/ayah-marks/');
const h = setAyahMark(page, await set.outline('017-regular'), { colours: { 'ink-base': '#b08d2e' } });
```

### Ornaments from another mushaf (`ornaments.mjs`)

The reference set is `quran-assets`: CC-BY-NC-SA-4.0, provisional, `redistributable: false`. `loadOrnamentSet(baseUrl)` returns a set with `styles()`, `record(type, style)`, `licence(style)` and `ornaments(style)`. `ornaments(style)` returns `{ayahMark, surahBanner, pageBorder, parts, palette, licence}`. `dressPage(page, ornaments, {ayahMark, surahBanner, pageBorder, gap: 5, size: 1, lineArt: false, colours})` returns a handle with `{ayahMarks, surahBanners, border, repeats, stretched, missing, remove()}`. Also `colourOrnaments`, `resetOrnaments`, `hasOrnaments` and `readOrnament`. `ORNAMENT_TYPES` maps `ayahMark` to `ayah-markers`, `surahBanner` to `surah-headers` and `pageBorder` to `page-frames`.

## Layout, crop, view, raster

- `setLineGap(page, gap, {pad, carryMarks})`, `gapToFill({pageW, pageH, lines, viewW, viewH, max})`, `wastedFraction({...})`, `fitToViewport(page, {element | width+height, maxGap, observe})`. `fit.state` holds `{gap, lines, viewport, wasted, viewBox}`.
- `page.crop(target, {pad, keepMarks, background})` returns `{el, page, viewBox, words, toString(), toDataUrl()}` or `null`. It does not change the original page. A medallion is kept only if the whole ayah is in the crop. `page.refit(pad)`.
- `scrollIntoView(page, target, {container, behavior, block, inline, margin})`.
- `toPngDataUrl(src, {scale: 4, background, width})`, `toPngBlob`, `toCanvas` and `toSvgDataUrl(src, {background})`. `src` is a page, a crop result or an `<svg>`. The canvas is never tainted.

## Selection, memorisation, accessibility, recitation

- `attachSelection(page, {mount, form: 'rasm_uthmani', citation: false, onSelect, copy: true, paintBand: true, bandFill: '#2d6fd6', bandOpacity: 0.25, bandPadX: 0.6})`. The handle has `text(form)`, `payload()`, `words()`, `selectWords(keys)`, `clear()`, `setForm`, `setCopyForm`, `repaint()` and `detach()`. A copy also emits a `mushaf:copy` event.
- `mask(page, target, {mode: 'hide'|'block'|'blur', color, blur, rx, padX, padY, order: 'reading'|'reverse'})`. The handle has `reveal(n)`, `revealNext()`, `hide(n)`, `revealWord(key)`, `revealAll()`, `hideAll()` and `remove()`. `maskFrom(page, wordKey, opts)`.
- `reveal(page, {lit: 1, byAyah: false, grey: '#c9c4b8', ink: '#231f20', markers: true, at: 0})`. The handle has `goto(i)`, `at`, `count` and `steps`.
- `annotate(page, {form, level: 'word'|'ayah'|'both', label, lang, deferToTextLayer})`.
- `followRecitation(page, {reciter: 9, timings, endpoint, cdn, timeout: 6000, paint: true, grey, ink, onWord, onEnd, onError})`. The handle has `play()`, `pause()`, `seek(i)`, `remove()` and `mismatches`. `timings` has the shape `{ayahKey: [url, [[startMs, endMs], …]]}`. If you pass it, nothing is fetched. Without it, the default endpoint is the quran.com API (recitation id 9); pass `timings` built from MP3Quran word timings instead. When the word counts disagree, the ayah is followed as a whole.

```js
const sel = attachSelection(page, { citation: true, onSelect: s => ui.show(s.text) });
const m = mask(page, '2:255'); m.revealNext();
const f = await followRecitation(page, { timings, onWord: w => bar.textContent = w.ayahKey });
await f.play();
```

## Atlas (lookups across pages)

This needs a generated file: `python3 build-atlas.py <pages-dir> -o atlas.json` (34 KB raw). The file is not shipped. `loadAtlas(url)` or `atlasFrom(data)` returns an atlas with `pageOf(ayahKey)`, `pageOfWord`, `pageRange`, `surah`, `pageOfSurah`, `surahs`, `findSurah(text)`, `juz`, `hizb`, `rubu_al_hizb`, `nisf`, `pagesOfJuz`, `juzAt`, `hizbAt`, `rubuAlHizbAt` and `divisionAt`. Instead of the atlas, you can use the bundle's `index/words.json` and `index/pages.json`.

## Teardown

Remove what you create: `attachSelection().detach()`, `onWordHover().remove()`, `onWordClick().remove()`, `acquireHitLayer().release()`, `page.onTap().remove()`, `fitToViewport({observe: true}).remove()`, `mask().remove()`, `annotate().remove()`.

## Docs and files that disagree

- API.md says that on pages 1–2 each ring is drawn twice, with `data-duplicate="1"`. The v2.0.0 production page 1 has no `data-duplicate`.
- The "Traps" section of API.md confirms the `data-mark-family` mismatch. `page.marks({family})` is not affected, because it selects by name.
