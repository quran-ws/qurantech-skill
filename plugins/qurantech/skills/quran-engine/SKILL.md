---
name: quran-engine
description: Use when building an interactive mushaf page with the Quran.ws engine (quran-ws/quran-engine, engine.quran.ws) - tappable words and letters, ayah highlight, audio-synced word follow, tajwid (tajweed) letter colouring, memorisation masks and reveal, reflow zoom, passages for cards, crop to SVG, other mushafs' ornaments (dress). Triggers on @quran.ws/engine, @quran.ws/engine/lite, QvpKit, ws.quran:qvp-android, qvp_flutter, @quran.ws/qvp-react-native, qvp-core, qvp-ffi, qvp-format, qvp-convert, qvp.h, QVP/QVA/QVO/QVL files, .qvp, .qvl, ornaments.qvo, atlas.qva, cdn.quran.ws/qvp, hafs-kfgqpc.tar.br, QvpPage, QvpPageView, CanvasRenderer, hitTestView, highlight, moveHighlight, reciteMap, styleLetters, wordChars, loadTajweed, styleTajweed, .qtd, cropSvg, dress, layoutInkBand, data-v0.8.0.
---

# quran-engine

Quran.ws rendering engine for interactive mushaf pages. One Rust core (`crates/qvp-core`)
behind a C ABI (`qvp.h`, 198 symbols) computes layout, hit tests, styles and draw lists;
thin wrappers for web, iOS/macOS, Android, Flutter and React Native draw the result with
the platform's own graphics. Pages are lossless vectors, so the app can act on every word,
letter and mark. Pre-1.0: code `v0.12.0` (2026-12-21), page data `data-v0.8.0`
(2026-12-16), checked 2026-12-21 against the tag `v0.12.0`. Pre-1.0 renames bump the
minor version with no alias, so pin exact versions. Demo: https://engine.quran.ws/
(`?lang=en` for English).

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

- Interactive page (tap, highlight, styles, masks, zoom): this skill.
- The source SVG pages the QVP data is built from: `quran-svg-elements` (bundle
  `hafs-kfgqpc` v2.0.0) and `quran-svg`. Static images: `quran-png`. Other assets: `quran-assets`.
- Plain Quran text and word identity: `quran-text`.
- Tajwid rules as data or on plain text: `quran-tajweed`. The engine colours a page itself. Recitation audio and word or letter
  timings: `mp3quran`. Ayah-count mapping across riwayat: `qiraat-ayah-map`.

Only one mushaf has page data: the KFGQPC Madani mushaf (v4, 1441 AH), Hafs, 604 pages,
77,432 words, 6,236 ayahs. Eight other KFGQPC mushafs (Warsh, Qalon, Douri, Sousi, Shubah and
three Hafs prints) ship only as ornaments: medallion, surah band, page border. Dressing a
page in Warsh ornaments still shows the Hafs text.

## Get it

| route | name and version | notes |
|---|---|---|
| npm (web, Node >= 18) | `@quran.ws/engine` 0.12.0 | entries `.`, `./lite`, `./lite/passage`, `./qvp.js`, `./qvp_ffi.wasm` |
| SwiftPM (iOS 15+, macOS 12+) | `https://github.com/quran-ws/quran-engine.git` from `0.12.0`, product `QvpKit` | downloads the release XCFramework, checks its checksum |
| Maven Central (Android) | `ws.quran:qvp-android:0.12.0` | minSdk 24; arm64-v8a, armeabi-v7a, x86_64 |
| pub.dev (Flutter) | `qvp_flutter: ^0.12.0` | Android, iOS, macOS, Windows x64, Linux, Web |
| npm (React Native >= 0.76) | `@quran.ws/qvp-react-native` 0.12.0 | iOS (CocoaPods) and Android |
| crates.io | `qvp-core`, `qvp-ffi`, `qvp-format`, `qvp-convert` 0.12.0 | Rust engine, C ABI and wasm, codecs, CLI |
| CDN engine builds | `cdn.quran.ws/engine/{wasm,apple,android}/v0.12.0/...` | `qvp_ffi.wasm`, `QvpEngine.xcframework.zip`, `qvp-android-0.12.0.aar` |
| CDN page data | `https://cdn.quran.ws/qvp/v0.8.0/NNN.qvp` (3-digit page) | also `.words.json`, `.qvl`, `atlas.qva`, `ornaments.qvo` |
| GitHub releases | tags `vX.Y.Z` (code), `data-vX.Y.Z` (pages) | page tarball `quran-engine-pages-hafs-kfgqpc.tar.gz` + `.sha256` |

No package bundles page data, and no wrapper takes a base URL: fetch the bytes and pass
them in. `https://cdn.quran.ws/qvp/latest.json` names the current data version (v0.8.0).
Per-platform install, API and examples: [references/platforms.md](references/platforms.md).

```js
import { QvpEngine, CanvasRenderer, wasmUrl } from '@quran.ws/engine'
const bytes = async u => new Uint8Array(await (await fetch(u)).arrayBuffer())   // loadPage needs a Uint8Array
const engine = await QvpEngine.init(await bytes(wasmUrl))          // bytes, not a URL
const base = 'https://cdn.quran.ws/qvp/v0.8.0/'
const page = engine.loadPage(await bytes(base + '042.qvp'))
page.attachWords(await (await fetch(base + '042.words.json')).text())
const dpr = Math.min(Math.max(2, devicePixelRatio || 1), 3)
const r = canvas.getBoundingClientRect()
canvas.width = Math.round(r.width * dpr); canvas.height = Math.round(r.height * dpr)
const L = page.layout({ viewportW: r.width, viewportH: r.height, fillHeight: true, maxAspectSlack: 1.15 })
const view = { scale: L.fitScale, offsetX: L.fitX, offsetY: L.fitY }
const renderer = new CanvasRenderer(canvas)
const frame = now => { const moving = page.tick(now); renderer.draw(page, view, dpr); if (moving) requestAnimationFrame(frame) }
canvas.onclick = e => {
  const { x, y } = page.viewToLayout(view, e.offsetX, e.offsetY)
  const hit = page.hitTestView(x, y, { maxDistance: 6 })
  if (hit && hit.word >= 0) { page.highlight(hit.ayahKey, { mode: 'both', ms: 200 }); requestAnimationFrame(frame) }
}
requestAnimationFrame(frame)
```

## Features

Web method names below; other wrappers use the same names in their own casing. Full
detail, options and return shapes: [references/features.md](references/features.md).

| feature | call |
|---|---|
| Layout to a viewport | `page.layout({viewportW, viewportH, fillHeight, lineSpacing, gridLines, surahFrames, reflow})` |
| Reflow zoom (bigger ink, same width) | `layout({..., reflow: {zoom, fill, breaks, gaps}})`, `reflowMaxZoom`, `zoomSteps` |
| Zoom and paging gestures | `zoomPinch`, `zoomToStep`, `zoomCarried`, `sidewaysDrag`, `swipePages` |
| Tall pages | `layoutInkBand(view, vw, vh, {maxHeight, maxPixels})` |
| Word hit test (gap-aware, no dead zones) | `hitTestView(x, y, {maxDistance})`, `hitTestExactView`, `hitAreasView` |
| Targets | strings `'page'`, `'2:255'`, `'2:255:3'`, `'2:255-257'`, `'line:7'`, `'surah:2'`, or `T.*` |
| Layered styles | `style(Sel.ayah(2,255), '#1a73e8', {ms, layer})`, `theme({...})`, `hide`, `removeStyle(h)` |
| Highlight band and ink | `h = highlight(target, {mode: 'both'})` (or `'band'`, `'ink'`), `moveHighlight(h, T.word(i))` |
| Selection | `select(anchor, focus)`, `selectionText(form, true)` adds a citation |
| Letter layer | `attachLetters(qvlBytes)`, `hitTestLetterView`, `styleLetters({text, mark, part}, color)` |
| Tajwid colouring | `engine.loadTajweed(qtdBytes)`, `page.styleTajweed(tajweed)`, `tajweedClassAt`; needs the letter layer |
| Audio sync | `reciteMap(s, a, nSegments)` + `moveHighlight`; timings from `mp3quran` |
| Memorisation | `mask(target, 'block')` (or `'hide'`, `'blur'`), `unmaskNext(n)`, `revealStart({lit, byAyah})`, `revealGoto(at)` |
| Search on a page | `search(q, {form:'search', mode: 'includes'})` (or `'exact'`, `'prefix'`), Arabic folding |
| Text and labels | `text(target, {form})`, `wordForm(i, form)`, `wordLabel(i)`, `ayahLabel(i)` |
| Crop to SVG | `cropSvg(target, {pad, keepAyahMarks, background})`, `cropBounds` |
| Atlas (no database) | `atlas.pageOf(s, a)`, `juzOf`, `pagesOfJuz`, `rubuAlHizb(n)`, `searchSurahs(text)` |
| Page metadata | `surahs()`, `divisions()`, `ayahMarks()`, `sajdahs()`, `ayahKeys()`, `ayahWordCount(s, a)` |
| Passages (cards, tooltips) | `engine.loadPassage(pages, s, from, to)`, `loadBasmalah`, `loadAyahMark`, `passage.layout({width})` |
| Dress (other mushafs' ornaments) | `page.dress(set, {style: 'mushaf-qalon'})`, `undress()`, `dressGeometry()` |
| No-wasm decoder | `@quran.ws/engine/lite`: `loadPage(url)`, `draw`, box `hitTest` |

Audio sync: `reciteMap` returns the page word indices for `n` timings, or `null` when the
ayah is incomplete on the page or the counts differ. Then follow the ayah whole.

```js
import { T } from '@quran.ws/engine'
const words = page.reciteMap(s, a, timings.length)            // timings: one per word, from mp3quran
const h = page.highlight(words ? T.word(words[0]) : T.ayah(s, a), { mode: 'band', ms: 120 })
function onSegment(i) { if (words) page.moveHighlight(h, T.word(words[i])); requestAnimationFrame(frame) }
```

## Data formats

Four little-endian binary formats: QVP1 page (`NNN.qvp`), QVA1 atlas, QVO1 ornaments, QVL1
letter layer (`NNN.qvl`, from data-v0.6.0). A words sidecar `NNN.words.json` adds text forms
`rasm_uthmani`, `rasm_imlai`, `qpc`, `rasm`, `search`. Data versions v0.1.0 to v0.8.0 stay
online and are never rewritten. The whole mushaf is one 28.4 MB brotli bundle or 604 page
files of about 134 KB each. CDN layout, manifest, sizes and surah-name font:
[references/data.md](references/data.md).

## Licence

| part | licence |
|---|---|
| `crates/`, `packages/`, `scripts/`, `web/` | MIT |
| `docs/` | CC BY 4.0 |
| page data (releases, CDN) | CC BY 4.0 with a permanent attribution waiver for use inside a product; attribution required when republished as data. The artwork follows KFGQPC terms: free use, but printing mushafs in KSA other than by the Complex, and importing them into KSA for sale, is prohibited. |
| `ornaments.qvo` | KFGQPC designs, `LicenseRef-KFGQPC`: reuse for any purpose other than printing. Each ornament reports `licence {id, status, redistributable, attribution}`. |
| letter division in `NNN.qvl` | derived from DigitalKhatt `medinamushafanalyzer` (MIT); a republished letters archive must carry the attribution line in `docs/DATA.md` |

GitHub shows the licence as "Other" because it is composite; npm says MIT. The app must
check the text against an authorised printed mushaf. Send corrections to corrections@quran.ws.

## Gotchas

- Web loaders (`loadPage`, `loadAtlas`, `loadOrnaments`, `attachLetters`) take a `Uint8Array`. An
  `ArrayBuffer` has no `length`, so it fails with `qvp_page_load failed`.
- Open issue #184: target strings with Arabic-Indic digits may resolve on Android but not
  on iOS or web. Use ASCII digits.
- New in 0.12.0: `loadTajweed`, `styleTajweed`, `tajweedClassAt`, `passage.dress` / `undress`,
  `layout.ornaments`, and the `dress` prop of RN `<QvpPassageView>`. 0.11.0 has none of them.
- Call `tick(now)` after any style, highlight or mask change before you read colours or the
  draw list. Draw only while `tick` returns true.
- `page.ayahs` and `nAyahs` count per-line fragments. Use `ayahKeys()` for distinct ayahs.
- An ayah can run onto the next page: check `ayahWordCount(s, a).isComplete`. A passage
  throws if an ayah is incomplete in the pages you pass, so load both pages.
- Pin one data version for `.qvp` and `.qvl`. A layer attaches only to its own page build.
  After `attachLetters` returns true, re-read `paths`, `colors()` and `buildPaths()`.
- Search is per page only. The atlas searches surah names, not text.
- Use one thread per page at a time. Freed objects throw; `engine.free()` frees all children.
- Do not link QvpKit (SwiftPM) and the React Native pod in one app: duplicate C symbols.
- Docs that disagree with the source are listed in
  [references/platforms.md](references/platforms.md#docs-vs-source). The main ones: lite
  has `hitTest`, not `hitTestExact`; there is no `atlas.nisf()`, use `division('nisf', n)`.
