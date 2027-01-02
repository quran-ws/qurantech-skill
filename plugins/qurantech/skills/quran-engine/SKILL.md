---
name: quran-engine
description: Use when building an interactive mushaf page with the Quran.ws engine (quran-ws/quran-engine, engine.quran.ws) - tappable words and letters, ayah highlight, audio-synced word follow, tajwid (tajweed) letter colouring, memorisation masks and reveal, reflow zoom, passages for cards, crop to SVG, mushaf ornaments (dress). Triggers on @quran.ws/engine, @quran.ws/engine/lite, QvpKit, ws.quran:qvp-android, qvp_flutter, @quran.ws/qvp-react-native, qvp-core, qvp-ffi, qvp-format, qvp-convert, qvp.h, QVP/QVA/QVO/QVL files, .qvp, .qvl, ornaments.qvo, atlas.qva, cdn.quran.ws/qvp, hafs-kfgqpc-1441, hafs-kfgqpc-1405, QvpPage, QvpPageView, CanvasRenderer, hitTestView, highlight, moveHighlight, reciteMap, styleLetters, wordChars, loadTajweed, styleTajweed, .qtd, cropSvg, dress, layoutInkBand, data-v1.2.0.
---

# quran-engine

Quran.ws rendering engine for interactive mushaf pages. One Rust core (`crates/qvp-core`)
behind a C ABI (`qvp.h`, 220 symbols) computes layout, hit tests, styles and draw lists;
thin wrappers for web, iOS/macOS, Android, Flutter and React Native draw the result with
the platform's own graphics. Pages are lossless vectors, so the app can act on every word,
letter and mark. Code `v1.1.0`, page data `data-v1.2.0`, checked 2027-01-02. The public API
has no breaking change within 1.x (the C header and the five wrappers); the Rust API of the
`qvp-*` crates is outside that promise. Demo: https://engine.quran.ws/ (`?lang=en` for
English).

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

- Interactive page (tap, highlight, styles, masks, zoom): this skill.
- The source SVG pages the QVP data is built from: `quran-svg-elements` and `quran-svg`.
  Static images: `quran-png`. Other assets: `quran-assets`.
- Plain Quran text and word identity: `quran-text` (npm `@quran.ws/text` 1.0.0).
- Tajwid rules as data or on plain text: `quran-tajweed`. The engine colours a page itself.
- Recitation audio and word or letter timings: `mp3quran`. Ayah-count mapping across
  riwayat: `qiraat-ayah-map`.

Two mushafs have page data, both Hafs, 604 pages, 77,432 words, 6,236 ayahs:
`hafs-kfgqpc-1441` (the Madinah mushaf of 1441 AH) and `hafs-kfgqpc-1405` (that of 1405 AH).
Ornaments of other mushafs (Warsh, Qalun and more) can dress a page; the text stays Hafs.

## Get it

| route | name and version | notes |
|---|---|---|
| npm (web, Node >= 18) | `@quran.ws/engine` 1.1.0 | entries `.`, `./lite`, `./lite/passage`, `./qvp.js`, `./qvp_ffi.wasm` |
| SwiftPM (iOS 15+, macOS 12+) | `https://github.com/quran-ws/quran-engine.git` from `1.1.0`, product `QvpKit` | downloads the release XCFramework, checks its checksum |
| Maven Central (Android) | `ws.quran:qvp-android:1.1.0` | minSdk 24; arm64-v8a, armeabi-v7a, x86_64 |
| pub.dev (Flutter) | `qvp_flutter: ^1.1.0` | Android, iOS, macOS, Windows, Linux, Web |
| npm (React Native >= 0.76) | `@quran.ws/qvp-react-native` 1.1.0 | iOS (CocoaPods) and Android |
| crates.io | `qvp-core`, `qvp-ffi`, `qvp-format`, `qvp-convert` 1.1.0 | Rust engine, C ABI and wasm, codecs, CLI |
| CDN engine builds | `cdn.quran.ws/engine/{wasm,apple,android}/v1.1.0/...` | `qvp_ffi.wasm`, `QvpEngine.xcframework.zip`, `qvp-android-1.1.0.aar` |
| CDN page data | `https://cdn.quran.ws/qvp/v1.2.0/<mushaf>/NNN.qvp` (3-digit page) | also `.qvl`, `atlas.qva`, `ornaments.qvo` |
| GitHub releases | tags `vX.Y.Z` (code), `data-vX.Y.Z` (pages) | `quran-engine-pages-<mushaf>.tar.gz` + `.sha256` |

No package bundles page data, and no wrapper takes a base URL: fetch the bytes and pass
them in. Write the data version into the app. Do not read
`https://cdn.quran.ws/qvp/latest.json`: it is for clients before 1.0 and names `v0.9.0`.
Per-platform install, API and examples: [references/platforms.md](references/platforms.md).

```js
import { QvpEngine, CanvasRenderer, wasmUrl } from '@quran.ws/engine'
const bytes = async u => {                       // loaders need a Uint8Array
  const res = await fetch(u)
  if (!res.ok) throw new Error(`${u}: ${res.status}`)
  return new Uint8Array(await res.arrayBuffer())
}
const engine = await QvpEngine.init(await bytes(wasmUrl))          // bytes, not a URL
const page = engine.loadPage(await bytes('https://cdn.quran.ws/qvp/v1.2.0/hafs-kfgqpc-1441/042.qvp'))
const dpr = Math.min(Math.max(2, devicePixelRatio || 1), 3)
const renderer = new CanvasRenderer(canvas)                        // give the canvas a CSS size
renderer.draw(page, undefined, dpr)                                // sizes the canvas, lays out, fits
const { fitScale, fitX, fitY } = page.currentLayout
const view = { scale: fitScale, offsetX: fitX, offsetY: fitY }
const frame = now => { const moving = page.tick(now); renderer.draw(page, view, dpr); if (moving) requestAnimationFrame(frame) }
canvas.onclick = e => {
  const { x, y } = page.viewToLayout(view, e.offsetX, e.offsetY)
  const hit = page.hitTestView(x, y, { maxDistance: 6 })
  if (hit && hit.word >= 0) { page.highlight(hit.ayahKey, { mode: 'both', transitionMs: 200 }); requestAnimationFrame(frame) }
}
```

## Features

Web method names below; other wrappers use the same names in their own casing. Full
detail, options and return shapes: [references/features.md](references/features.md).

| feature | call |
|---|---|
| Layout to a viewport | `page.layout({viewportW, viewportH, fillHeight, lineSpacing, gridLines, surahHeaderFrames, keepSurround, reflow})` |
| Reflow zoom (bigger ink, same width) | `layout({..., reflow: {zoom, fill, breaks, gaps}})`, `reflowMaxZoom`, `zoomSteps` |
| Zoom and paging gestures | `zoomPinch`, `zoomToStep`, `zoomCarried`, `sidewaysDrag`, `swipePages` |
| Tall pages | `layoutInkBand(view, vw, vh, {maxHeight, maxPixels})` |
| Word hit test (gap-aware, no dead zones) | `hitTestView(x, y, {maxDistance})`, `hitTestExactView`, `hitAreasView` |
| Targets | strings `'page'`, `'2:255'`, `'2:255:3'`, `'2:255-257'`, `'line:7'`, `'surah:2'`, or `T.*` |
| Layered styles | `style(Sel.ayah(2,255), '#1a73e8', {ms, layer})`, `theme({...})`, `hide`, `removeStyle(h)` |
| Highlight band and ink | `h = highlight(target, {mode: 'both'})` (or `'band'`, `'ink'`), `moveHighlight(h, T.word(i))`; `transitionMs` animates |
| Selection | `select(anchor, focus)`, `selectionText({citation: true})` |
| Letter layer | `attachLetters(qvlBytes)`, `letters(w)`, `hitTestLetterView`, `styleLetters({text, mark, part}, color)` |
| Tajwid colouring | `engine.loadTajweed(qtdBytes)`, `page.styleTajweed(tajweed)`, `tajweedClassAt`; needs the letter layer; one scheme file per mushaf |
| Audio sync | `reciteMap(s, a, nSegments)` + `moveHighlight`; timings from `mp3quran` |
| Memorisation | `mask(target, 'block')` (or `'hide'`, `'blur'`), `unmaskNext(n)`, `revealStart({lit, byAyah})`, `revealGoto(at)` |
| Search on a page | `search(q, {mode: 'includes'})` (or `'exact'`, `'prefix'`), Arabic folding |
| Text and labels | `text(target)`, `wordText(i)`, `wordTextStandard(i)`, `wordSigns(i)`, `wordLabel(i)`, `ayahLabel(i)`, `pageLabel('en', atlas)` |
| Crop to SVG | `cropSvg(target, {pad, keepAyahMarks, background})`, `cropBounds` |
| Atlas (no database) | `atlas.pageOf(s, a)`, `juzOf(s, a)`, `pagesOfJuz`, `rubuAlHizb(n)`, `searchSurahs(text)` |
| Page metadata | `surahs()`, `divisions()`, `ayahMarks()`, `sajdahs()`, `ayahKeys()`, `ayahWordCount(s, a)` |
| Passages (cards, tooltips) | `engine.loadPassage(pages, s, from, to)`, `loadBasmalah`, `loadAyahMark`, `passage.layout({width})` |
| Dress (ornaments and labels) | `page.dress(set, {style: 'qalun-kfgqpc-1441', labels: true})`, `undress()`, `dressDrawList()` |
| No-wasm decoder | `@quran.ws/engine/lite`: `loadPage(url)`, `draw`, box `hitTest` |

Audio sync: `reciteMap` returns the page word indices for `n` timings, or `null` when the
ayah is incomplete on the page or the counts differ. Then follow the ayah whole.

```js
import { T } from '@quran.ws/engine'
const words = page.reciteMap(s, a, timings.length)            // one timing per word, no repeats
const h = page.highlight(words ? T.word(words[0]) : T.ayah(s, a), { mode: 'band', transitionMs: 120 })
function onSegment(i) { if (words) page.moveHighlight(h, T.word(words[i])); requestAnimationFrame(frame) }
```

## Data formats

Little-endian binary files: QVP1 page (`NNN.qvp`, format version 2), QVA1 atlas, QVO2
ornaments, QVL1 letter layer (`NNN.qvl`), QTD1 tajweed scheme. A page file holds each word's
two texts, its signs and the searched form. CDN layout, manifest, sizes and surah-name font:
[references/data.md](references/data.md).

## Moving from 0.x

Read https://github.com/quran-ws/quran-engine/blob/v1.1.0/docs/guides/moving-to-1.0.md.
Some changes give no error: `word.text` is now the KFGQPC-font text (use `textStandard`), and
old option names such as `ms`, `surahFrames` or `selectionText(form, true)` are ignored.
Take new page files: 1.x refuses 0.x pages. The words sidecar and `attachWords` are gone.

## Licence

| part | licence |
|---|---|
| `crates/`, `packages/`, `scripts/`, `web/` | MIT |
| `docs/` | CC BY 4.0 |
| page data (releases, CDN) | CC BY 4.0 with a permanent attribution waiver for use inside a product; attribution required when republished as data. The artwork and text are the King Fahd Complex's, under its terms: free use, but printing mushafs in KSA other than by the Complex, and importing them into KSA for sale, is prohibited. The 1405 pages are a tracing by Quran.ws: name the Complex and Quran.ws. |
| ornaments (`ornaments.qvo`, `opening/`) | `*kfgqpc*` styles: `LicenseRef-KFGQPC`, the Complex's designs, all use except printing inside Saudi Arabia; name the Complex. `font-*` styles: OFL-1.1. Each ornament reports `licence {id, status, redistributable, attribution}`. |
| letter division in `NNN.qvl` | derived from DigitalKhatt `medinamushafanalyzer` (MIT); keep that notice when you republish the layers (`NOTICE.txt` in the data) |

The app must check the text against an authorised printed mushaf. Send corrections to
corrections@quran.ws.

## Gotchas

- Web loaders (`loadPage`, `loadAtlas`, `loadOrnaments`, `attachLetters`) take a `Uint8Array`. An
  `ArrayBuffer` has no `length`, so `loadPage` fails with `not this kind of file`.
- A wrong colour, target or mode name is an error. An unknown option key is ignored.
- Target strings take ASCII digits only.
- A change with `transitionMs` advances only in `tick(now)`. Redraw while it returns true.
- `page.ayahs` and `nAyahs` count per-line fragments. Use `ayahKeys()` for distinct ayahs.
- Check `ayahWordCount(s, a).isComplete` before you use a whole ayah. A passage throws when an
  ayah is not complete in the pages you pass.
- Take `.qvp`, `.qvl` and tajweed files from one mushaf, and pages and layers from one data
  version. After `attachLetters` returns true, re-read `nPaths`, `colors()` and `buildPaths()`.
- The mushaf bundle `<mushaf>.tar.br` has no letter layers and no opening frames.
- On a dressed page enlarged by reflow, the border, labels and page number are left out.
  `keepSurround: true` in the layout keeps them.
- Search is per page only. The atlas searches surah names, not text.
- Use one thread per page at a time. Freed objects throw; `engine.free()` frees all children.
- Do not link QvpKit (SwiftPM) and the React Native pod in one app: duplicate C symbols.
- Docs that disagree with the source are listed in
  [references/platforms.md](references/platforms.md#docs-vs-source).
