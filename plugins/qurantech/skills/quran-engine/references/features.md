# quran-engine features

Checked 2026-12-06 against v0.11.0. Calls use the web names (`@quran.ws/engine`); other
wrappers use the same names in their own casing ([platforms.md](platforms.md)). Examples
assume `page`, `engine`, `frame` and `view` from the SKILL.md example.

## Targets and selectors

A target names words. A selector names paths, for styles.

- String targets: `'page'`, `'2:255'` (ayah), `'2:255:3'` (word), `'2:255-257'` (range),
  `'line:7'`, `'surah:2'`. Use ASCII digits (#184).
- `T`: `page()`, `word(i)`, `words([i, …])`, `ayah(s, a)`, `ayahRange(s, a, b)`, `line(n)`,
  `surah(s)`. `i` is a word index on the page.
- `Sel`: `page`, `path`, `wordPath(w, n)`, `wordMark(w, n)`, `wordMarkNamed(w, mark, n)`,
  `wordBody(w)`, `wordMarks(w)`, `word(w)`, `ayah(s, a)`, `line(n)`, `mark(m)`, `category`,
  `family`, `kind`, `decoration`, `decorationIndex`, and the letter selectors `letter(w, l,
  part)`, `letterMark(w, l, n)`, `letterMarkNamed(w, l, mark)`, `wordChars(w, from, to)`.
- Word keys are `surah:ayah:word` and follow the Quran.ws shared word identity (77,432
  words). If your own table splits words differently, skip the mismatched words; do not guess.
- `page.findWord(s, a, w)` and `page.targetWords(target)` turn keys into indices.

## Layout

```js
const L = page.layout({ viewportW, viewportH, padTop, padBottom, padLeft, padRight,
  lineSpacing: 1, fillHeight: true, gridLines: 0, cropLeft, cropRight,
  maxAspectSlack: 1.15, bannerZoom: 0, surahFrames: true, reflow })
// → {scale, offsetX, offsetY, contentW, contentH, lineSpacing, lineDy[], slots[],
//    fitScale, fitX, fitY, reflowed, rows, groups, pathGroup, omitted, repeats}
```

- Draw a point at `fitX + fitScale·x`, `fitY + fitScale·y`; add host pan and zoom on top. A
  printed page shrinks to fit (`fitScale <= 1`); a reflowed page scrolls (`fitScale` 1).
- Spacing only opens up. `lineSpacing < 1` clamps to the printed spacing. The text width is
  always the padded viewport width. Lines are never re-gridded.
- Pages 1 and 2 are short. Under the default `gridLines` they centre in a 15-line box. Pass
  `gridLines: page.nLines` to fill.
- `bannerZoom`: 0 is uncapped, 1 keeps surah titles at printed size.
- Per frame: `tick(now)` → `colors()` / `styledPaths()` → `layoutDrawRevision()` →
  `layoutDrawList(top, bottom)` only when the revision changed.

## Reflow and zoom

Reflow makes the ink bigger at the same width:

```js
page.layout({ viewportW, viewportH, reflow: { zoom: 1.6, fill: 'justified',
  breaks: 'fitted', gaps: 'uniform', wordGap, maxStretch, relax } })
```

- `fill`: `'centred'`, `'ragged'`, `'justified'`. `breaks`: `'fitted'` (default in the
  views), `'even'`, `'greedy'`, `'printed'`. `gaps`: `'uniform'`, `'printed'`.
- Words are never reshaped. An ayah medallion stays with its last word. A sajdah line
  stretches along x only. Surah headers keep their own row. The running head and page
  number are left out and listed in `L.omitted`.
- `reflowMaxZoom(spec)` gives the clamp. `zoomSteps(spec)` reads the per-page step table
  that ships with the data (0.02 ms lookup instead of about 40 ms of search).
- Zoom modes: `stepped` (default), `continuous`, `magnify`. `zoomPinch` commits mid-gesture
  with 3% hysteresis and keeps the word under the fingers in place. `zoomToStep(n)`,
  `zoomAtStep`, `zoomCarried` (keep the zoom across page turns), `zoomSpec`, `zoomMode`.
- `sidewaysDrag` returns `'pan'` or `'turnPage'`. `swipePages` returns +1 for the next page
  (flick right, since pages turn right to left).
- Ink band: `layoutInkBand(view, vw, vh, {maxHeight, maxPixels})` gives the band to rasterise
  for a tall reflowed page (default up to 4,096 px, two screens, stepped top).

## Hit testing

```js
const { x, y } = page.viewToLayout(view, cssX, cssY)
const hit = page.hitTestView(x, y, { maxDistance: 6, gapBias: 0.6, preferExact: true })
// hit → {word, path, decoration, line, distance, isExact, wordKey, ayahKey} or null
```

- Gap-aware: the exact outline first, then the line band and the nearest word. A gap
  between words splits 60/40 toward the preceding word, so there are no dead zones.
- `maxDistance <= 0` means unlimited. The view wrappers use 6.
- `hitTestExact` / `hitTestExactView`: outline only. `hitTest` works in page units.
- `hitAreas(gapBias)` / `hitAreasView` return the partition boxes. `lineBands()` returns the
  line bands.

## Styles

```js
const h1 = page.style(Sel.ayah(2, 255), '#1a73e8', { ms: 200, layer: LAYER.THEME })
const h2 = page.theme({ ink: '#e8e2d0', diacritics: '#9aa', waqf: '#c33', ms: 300 })
page.hide(Sel.family(FAMILY.WAQF))
page.removeStyle(h1)
```

- Layers: `BASE 0`, `THEME 10`, `HIGHLIGHT 50`, `SELECTION 60`, `TOP 100`, or any integer.
  The highest layer wins, then the most specific selector, then the newest rule.
- Every call returns a handle. `removeStyle(h)` undoes exactly that rule.
  `recolorStyle(h, color, ms)` changes its colour.
- `theme({ink, diacritics, dots, waqf, sifr, ayahMark, numeral, headers, marks: {name:
  color}, ms})` is one handle. A colour with alpha 0 in a theme leaves that part alone.
- `hide(sel)` is alpha 0 on `TOP`. `styleTarget(target, …)` styles by target.
  `clearStyles`, `clearLayer`, `setDefaultColor`, `styleHandles()`.
- `ms` animates on the engine clock. Masks sit above every layer; the reveal grey sits below
  the rules.

## Highlight

```js
const h = page.highlight('2:255', { mode: 'both', height: 'lineSpacing', ms: 200,
  layer: LAYER.HIGHLIGHT, padX, padY, radius, seam })
page.moveHighlight(h, T.word(i))
page.removeHighlight(h)
```

- `mode`: `'band'` (default), `'ink'`, `'both'`. `height`: `'lineSpacing'` or `'ink'`.
- One band path per highlight across all its lines, with a seam overlap.
- `moveHighlight` slides the band and cross-fades the ink. Use it to follow a reciter word
  by word.
- Also `restyleHighlight`, `clearHighlights`, `highlightHandles`, `highlightWords`,
  `highlightBoxesView`, `wordBands(words, {height, padX, padY})`, `wordBandsView`.

## Audio sync

The engine plays no audio. It maps timings onto words:

- `page.reciteMap(s, a, nSegments)` returns the page word indices of the ayah when the ayah
  is complete on the page and its word count equals `nSegments`. Otherwise it returns
  `null` (the C call returns -1): highlight the whole ayah instead of drifting.
- Move one highlight with `moveHighlight(h, T.word(i))` as each timing starts.
- For letter-level follow, use the letter layer and the letter selectors, or
  `hitTestLetter`.
- Word and letter timings come from MP3Quran. The demo calls the MP3Quran API v4
  `/v4/recitations/{id}/surahs/{n}/word-timings` and `/letter-timings`. See the `mp3quran`
  skill for hosts, IDs and the timing format.

## Selection

`select(anchor, focus)` selects whole words. `selectionText(form, true)` appends a citation
such as `2:255-257`. Also `clearSelection()`, `selection()`. The native views implement
long-press and drag.

## Letter layer

Optional `NNN.qvl` files, data-v0.6.0 and later.

```js
const ok = page.attachLetters(await bytes(base + '042.qvl'))
const hit = page.hitTestLetterView(x, y, { maxDistance: 6 })
// → {word, letter, path, at, line, distance, mark, markName, isExact, isBody, wordKey}
page.styleLetters({ scope: 'page', text: ch, mark: markName, part: 'marks' }, '#c33')
```

- `attachLetters` refuses a file over 1 MiB, a layer for another page, or a digest mismatch.
  There is no detach; a second attach replaces the first.
- After it returns true, `nPaths` grows and earlier geometry and colour arrays are stale.
  Re-read `paths`, `colors()` and `buildPaths()`.
- Records: `letterCount(w)`, `letters(w)`, `letter(w, i)`, `letterMembers(w, i)`,
  `pathLetter(p)`, `letterAtOffset(w, at)`, `hasLetters()`.
- `findLetters({scope, text, mark, part})` returns `[{word, letter}]`. `text` is one
  character or code point; `mark` is a mark id or name; `part` is `'all'`, `'bodyAndDots'`
  or `'marks'`. `styleLetters(query, color, {ms, layer})` returns one handle, 0 for a bad
  query. A rule added before the layer takes effect when the layer arrives.
- A joined outline is drawn as pieces only while its letters differ in colour. Key cached
  draw lists on `layoutDrawRevision()`.
- Off-ink, `hitTestLetter` returns the nearest letter of the chosen word, which may be far.
  Check `isExact` and `distance`.

## Tajwid colouring

There is no tajwid API. Colour tajwid with the letter layer and
`Sel.wordChars(word, from, to)` (code-point offsets into the word's `qpc` form, both ends
included) or with `styleLetters`.

The demo takes spans from the `quran-ws/quran-tajweed` annotations (see the `quran-tajweed`
skill). Each ayah's spans are code-point offsets over its words joined by one space, with
an optional focus: `[start, end, rule, focusStart, focusEnd]`. To map a span to words, each
word starts at the previous start plus `[...w.qpc].length + 1`. Map only ayahs that are
complete on the page (`ayahWordCount(s, a).isComplete`).

```js
// ids: the ayah's word indices on the page; spans: annotations for key 's:a'
const forms = ids.map(i => page.wordForm(i, 'qpc'))
let at = 0
const starts = forms.map(f => { const s = at; at += [...f].length + 1; return s })
for (const [start, end, rule, fs = start, fe = end] of spans) {     // end is exclusive
  ids.forEach((w, k) => {
    const from = Math.max(fs, starts[k]) - starts[k]
    const to = Math.min(fe, starts[k] + [...forms[k]].length) - 1 - starts[k]
    if (from <= to) page.style(Sel.wordChars(w, from, to), colours[rule], { ms: 260, layer: LAYER.THEME })
  })
}
```

The demo colours the focus letters and pins the annotations at commit `b8e45f4…` (file
`annotations/uthmani-hafs.json`). npm `@quran.ws/tajwid-annotations` 0.1.0 is older and has
no focus field. The demo's colour classes follow QuranPedia's `tajweed.css`.

`passage.styledDrawList(pages)` carries a page's tajwid colours into a passage cut from it.

## Memorisation: masks and reveal

```js
page.maskOptions({ blockColor: '#d9d4c8', padX, padY, radius, reverse: false })
page.mask('2:255', 'block')          // 'hide' | 'block' | 'blur'
page.unmaskNext(1); page.maskBack(1)
for (const b of page.maskBoxesView()) { /* host draws block or blur boxes */ }
```

- `hide` keeps the layout and sets alpha 0. `block` and `blur` return boxes from
  `maskBoxesView()` for the host to draw. Box heights are uniform per line, so they do not
  reveal word heights.
- Also `maskFrom(i, mode)`, `unmaskWord`, `maskWord`, `unmaskAll`, `maskAll`, `unmask`,
  `maskHidden`, `maskWords`. iOS alone has `maskTransition(ms)` to fade `hide` masks.
- Reveal greys the page and lights a moving window:
  `revealStart({lit, byAyah, grey, ink, ayahMarks, ms})`, `revealGoto(at)`,
  `revealPosition()` (null when none), `revealStepCount`, `revealStepOf(i)`, `revealStop`.
  An ayah medallion lights with the ayah it closes.
- The demo adds voice-driven memorisation with a model from QuranLab. That is demo code, not
  part of any engine package.

## Search and Arabic folding

```js
const matches = page.search(query, { form: 'search', mode: 'includes', limit: 20 })
```

- `mode`: `'includes'`, `'exact'`, `'prefix'`. `normalize` and `looseMatch` default to true.
- Both sides are normalised: marks stripped, then folded (أ إ آ ٱ → ا, ؤ → و, ئ → ي, ة → ه,
  ى → ي, U+0670 stripped). If the strict pass finds nothing, it retries with `looseKey`,
  which drops bare alif and hamzah.
- Without the words sidecar, derived forms fall back to `rasm_uthmani`. Search still works,
  less accurately; attach the sidecar.
- Spec: `docs/SEARCH-FOLD.md`; test cases `conformance/search-fold.json`.
- Search is per page. The engine has no whole-mushaf text search. `atlas.searchSurahs(text)`
  searches surah names (Arabic, Latin, English, number). For whole-mushaf text use
  `quran-text`.
- Engine helpers: `engine.strip`, `fold`, `normalize`, `looseKey`.

## Text and accessibility

- `text(target, {form = 'rasm_uthmani', wordSep = ' ', lineSep = '\n'})`.
- `wordForm(i, form)` with `rasm_uthmani`, `rasm_imlai`, `qpc`, `rasm`, `search`.
- `citation(words)`; `wordLabel(i)` and `ayahLabel(i)` for screen readers.

## Crop to SVG

```js
const svg = page.cropSvg('2:255', { pad: 2, keepAyahMarks: true, background: '#fff' })
const box = page.cropBounds('2:255', { pad: 2 })
```

Returns a standalone SVG string in page units with the current colours (masks, themes and
highlight ink applied). It uses the printed geometry, not the reflowed one. The medallion is
kept only when the whole ayah is inside the crop.

## Atlas

```js
const atlas = engine.loadAtlas(await bytes(base + 'atlas.qva'))
atlas.pageOf(2, 255); atlas.juzOf(2, 255); atlas.pagesOfJuz(30)
atlas.rubuAlHizb(1)   // {rubuAlHizb, surah, ayah, page, ayahKey}
atlas.division('nisf', 3)
```

Cross-page lookups with no database: pages, surahs (Arabic, Latin and English names), and
the 240 rubu al-hizb boundaries. Methods are listed in [platforms.md](platforms.md).

## Page metadata

`surahs()` (surahs on the page), `divisions()` (divisions that start on the page),
`rosettes()` (drawn hizb rosettes), `sajdahs()` (`{decoration, surah, ayah, signPath}`),
`ayahMarks()` / `ayahMarksView()` (medallions with centre and radius),
`surahHeaders()` / `surahHeadersView()` (boxes for host-drawn frames; use with
`surahFrames: false`, `bannerZoom: 1`), `ayahKeys()`, `ayahWordCount(s, a)`.

## Passages

Lay out complete ayahs to a width, for cards and tooltips. They may cross pages.

```js
const passage = engine.loadPassage([p42, p43], 2, 255, 257)
const L = passage.layout({ width: 360, align: 'right', maxRows: 3, keepAyahMark: true })
CanvasRenderer.drawPassage(ctx, L, [p42, p43], { x: 0, y: 0, dpr, ink: 'page' })
```

- Spec: `{width, scale, lineSpacing, padding = 2, align: 'right' | 'center' | 'justified',
  maxRows, keepAyahMark, omitAyahMarks, ellipsisWidth, maxStretch}`. Result: `{width,
  height, scale, lineSpacing, isTruncated, ellipsis, rows, words, ayahs, draws, placements}`
  (`ornaments` is on `main` only).
- Up to 4,096 words. Every ayah must be complete in the pages you pass.
- `engine.loadBasmalah(pages, surah)` (not for surahs 1 and 9) and
  `engine.loadAyahMark(pages, surah, ayah)` (a lone medallion).
- `passage.styledDrawList(pages)` keeps page colours, letter colours included.
- `passage.dress(set, spec)` / `undress()` are unreleased (on `main` after v0.11.0).

## Dress: other mushafs' ornaments

```js
const set = engine.loadOrnaments(await bytes(base + 'ornaments.qvo'))
const info = page.dress(set, { style: 'mushaf-qalon' })
const marker = set.find('ayah_mark', 'font-003-regular')
page.dress(set, { style: 'mushaf-qalon', ayahMark: marker, gap: 5 })
// → {ayahMark, surahHeader, pageFrame, ayahMarks, surahHeaders, frameRepeats,
//    frameStretched, draws, revision, viewBox, overflow} or null
page.undress()
```

- Styles: `mushaf-douri`, `mushaf-hafs-adi`, `mushaf-hafs-madinah-kabir`,
  `mushaf-hafs-madinah-mumtaza`, `mushaf-qalon`, `mushaf-shubah`, `mushaf-sousi`,
  `mushaf-warsh`, plus 40 font-derived ayah markers such as `font-003-regular`. The text
  stays the Hafs page.
- A `style` takes that mushaf's medallion, band and border. A kind key (`ayahMark`,
  `surahHeader`, `pageFrame`) overrides one kind; give an ornament, its index or a style name.
- Options: `gap` (text to border), `bandGap` (band to border), both in page units;
  `ayahMarkScale` (0 = the design's own); `pageFrameScale`; `lineArt` (`true` or a list
  such as `['surah_header']`); `colors: [[ornament, part, colour]]` to repaint a printed
  palette part. A scanned design leaves its white `c1` open; repaint `c1` for a paper colour.
- Each ornament is placed from a measurement: the medallion on the printed ring, the band on
  the title box, the border on the laid-out page box.
- `dress` returns null and leaves the page undressed when an index is out of range, an
  ornament has the wrong kind, a band or border has no slot, or every kind is left out.
- Paint `dressGeometry()` (`{path, color, kind, evenOdd, stroke, strokeWidth, part,
  placement}`) behind the ink. `CanvasRenderer` does this.
- A dressed page is bigger than its text: read `viewBox` and `overflow`, and use
  `dressClamp` and `dressView(scale, vw)`. The layout fit includes the dress.
- Check `set.list[i].licence` before you publish. The ornaments are not licensed for
  printing.

## Animation clock

`tick(nowMs)` advances every transition and returns true while something animates. An idle
tick costs a few nanoseconds. Call it after any style, highlight or mask change before you
read colours or the draw list, and redraw only while it returns true.

## Rendering

- Canvas backing pixels per CSS px: `Math.max(2, devicePixelRatio)`, no further
  supersampling. The example caps at 3. Set `canvas.width/height` to the rect times the
  ratio; keep the CSS size at the rect.
- `CanvasRenderer.draw(page, view, dpr)`: layout in CSS px, the renderer multiplies by
  `dpr`. Base ink is cached as a bitmap band within `inkBudget` (64 MiB, about 17 MB per
  page at the first zoom step).
- `buildPaths()` and `drawBoxes()` need Path2D (browser only). Load, hit test, layout,
  styles and colours run in Node and workers.
- Threads: one thread per page at a time (even read calls update caches). Different pages
  can run on different threads.
- Freed objects throw (`QvpPage was freed`). A double free does nothing.

## Measured speed

From `docs/MEASURED.md`, Apple silicon, page 042. Two runs in the file differ by up to 18%.

| operation | time |
|---|---|
| page load and geometry | 1.18 to 2.4 ms |
| exact hit test | 0.65 to 1.4 µs |
| gap-aware hit test | 0.15 to 0.44 µs |
| six-line ayah highlight | 65 µs |
| printed layout / reflow at zoom 1.6 / pinch frame | 0.60 µs / 35 µs / 58 µs |
| letter layer decode | 0.484 ms median per page |
| wasm in Node 20: page load / 10k hit tests | 4.6 ms / 25 ms |
| Android emulator API 35: load / first 1080×1920 draw / cached draw | 1.36–1.90 ms / 14–17 ms / 0.57–0.59 ms |
