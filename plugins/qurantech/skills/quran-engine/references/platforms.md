# quran-engine platform packages

Checked 2026-12-06. Every package shares one version, stamped from the workspace
`Cargo.toml`. Code tags are `vX.Y.Z`; page data has its own `data-vX.Y.Z` tags. No package
bundles page data, and no wrapper takes a base URL: pass bytes or file paths. Data URLs are
in [data.md](data.md).

## Registry state

| platform | package | published | how verified |
|---|---|---|---|
| Web | `@quran.ws/engine` | 0.11.0 (versions 0.1.0 to 0.11.0, 13 releases since 2026-09-09) | `npm view` |
| iOS / macOS | SwiftPM product `QvpKit` from the repo URL | 0.11.0 | root `Package.swift` binary target points at the v0.11.0 release XCFramework (checksum `58a0201d…`); no separate registry |
| Android | `ws.quran:qvp-android` | 0.11.0 (0.2.1 to 0.11.0) | `repo1.maven.org/maven2/ws/quran/qvp-android/maven-metadata.xml` |
| Flutter | `qvp_flutter` | 0.11.0 | pub.dev API; platforms android, ios, macos, linux, windows, web |
| React Native | `@quran.ws/qvp-react-native` | 0.11.0 | `npm view`; tarball holds `android/`, `ios/` and a vendored QvpKit |
| Rust | `qvp-core`, `qvp-ffi`, `qvp-format`, `qvp-convert` | 0.11.0 | crates.io API |

Maven Central's search page (`search.maven.org`) returns no hits for the artifact. The direct
`repo1` path works, and Gradle resolves it.

Other `@quran.ws/*` npm packages (`@quran.ws/text`, `@quran.ws/tajwid-annotations`) are not
engine packages.

Engine builds on the CDN, each with a `latest.json` that names v0.11.0:

```
https://cdn.quran.ws/engine/wasm/v0.11.0/qvp_ffi.wasm                       642,914 B
https://cdn.quran.ws/engine/apple/v0.11.0/QvpEngine.xcframework.zip       39,318,210 B
https://cdn.quran.ws/engine/android/v0.11.0/qvp-android-0.11.0.aar          2,841,086 B
```

## Binding parity

The C header has 191 symbols. Bound: web 190, Android 188, iOS 185, Flutter 182, React
Native 104. `scripts/check-parity.py` fails CI on an undeclared gap.

- `qvp_mask_transition` (fade of `hide` masks) is bound only on iOS, as `maskTransition(ms)`.
- iOS omits `zoomLevels` and `zoomLevelCandidates` (generator-only) and `layoutWordRow` and
  `viewSwipe` (the view does them).
- Flutter omits `layoutGroups`, `omittedPaths`, `pathGroups` and `repeats`; the draw list
  covers them.
- React Native binds the rest declaratively or draws it natively.
- Every wrapper replays `conformance/scenarios/*.json` (layout, hit, zoom, ink band,
  letters, passage, dress) in its tests.

## Web: `@quran.ws/engine`

```
npm install @quran.ws/engine
```

Node >= 18. Package exports:

| entry | content |
|---|---|
| `.` | ESM `web/index.mjs`, CJS `web/index.cjs` (CJS adds `QVP.wasmPath`) |
| `./lite` | no-wasm QVP1 decoder and Canvas drawer |
| `./lite/passage` | JS port of passage layout for the lite decoder |
| `./qvp.js` | IIFE that sets `globalThis.QVP`; works from a plain `<script>` tag |
| `./qvp_ffi.wasm` | the engine, 642,914 B |

ESM exports: `QvpEngine`, `QvpPage`, `QvpAtlas`, `QvpOrnaments`, `QvpPassage`,
`CanvasRenderer`, `Sel`, `T`, `KIND`, `LETTER_PART`, `FAMILY`, `CATEGORY`, `DECORATION`,
`FORM`, `LAYER`, `NAMES_TABLE`, `DEFAULTS`, `NONE`, `css`, `rgba`, `parseTarget`, `wasmUrl`,
and a default `QVP`.

### `QvpEngine`

- `await QvpEngine.init(wasmBytes)` takes bytes, not a URL.
- Loaders: `loadPage(bytes)`, `loadAtlas(bytes)`, `loadOrnaments(bytes)`,
  `loadPassage(pages, surah, from, to = from)`, `loadBasmalah(pages, surah)`,
  `loadAyahMark(pages, surah, ayah)`, `free()` (frees every child).
- View helpers: `viewZoomAbout(view, fx, fy, factor, {min, max})`, `viewPan`, `viewClamp`,
  `viewSwipe`, `swipePages`, `zoomIsZoomed`.
- Names: `names(table)`, `nameCount`, `name`, `nameId`, `markName`, `familyName`,
  `kindName`, `categoryName`, `markCategory`, `markFromName`. Tables: `'mark'`, `'kind'`,
  `'family'`, `'category'`, `'decoration'`, `'division'`, `'place'`. An unknown name gives 255.
- Versions: `version()`, `formatVersion()`, `engineName()`.
- Arabic helpers: `strip`, `fold`, `normalize`, `looseKey`.

### `QvpPage`

Properties: `width`, `height`, `page`, `nLines`, `nAyahs`, `nWords`, `nPaths`,
`nDecorations`, `lineSpacing`, `grid`, `words`, `ayahs`, `lines`, `decorations`,
`currentLayout`, `defaultInk`.

| area | methods |
|---|---|
| records | `findWord(s, a, w)`, `targetWords(t)`, `wordForm(i, form)`, `wordKey(i)`, `attachWords(json or string or Uint8Array)`, `hasForm`, `pathKind/Mark/Family/Category/EvenOdd/Word/Line/NthMark/NthInWord(p)`, `buildPaths()` (Path2D, browser only) |
| metadata | `surahs()`, `divisions()`, `surahHeaders()`, `surahHeadersView()`, `ayahMarks()`, `ayahMarksView()`, `rosettes()`, `sajdahs()`, `ayahKeys()` (`[[s, a], …]`), `ayahWordCount(s, a)` (`{count, isComplete}`), `reciteMap(s, a, nSegments)`, `wordLabel(i)`, `ayahLabel(i)` |
| text | `text(target, {form, wordSep, lineSep})`, `search(q, {form = 'search', mode = 'includes', normalize, looseMatch, limit})`, `citation(words)` |
| hit test | `hitTest(x, y, opt)`, `hitTestView`, `hitTestExact`, `hitTestExactView`, `hitAreas(gapBias)`, `hitAreasView`, `lineBands()`; options `{maxDistance, gapBias, preferExact}` |
| letters | `attachLetters(bytes)`, `hasLetters()`, `letterCount(w)`, `letters(w)`, `letter(w, i)`, `letterMembers(w, i)`, `pathLetter(p)`, `letterAtOffset(w, at)`, `findLetters(q)`, `styleLetters(q, color, {ms, layer})`, `hitTestLetter`, `hitTestLetterView` |
| layout | `layout(spec)`, `layoutCurrent()`, `layoutDrawList(top, bottom)`, `layoutDrawRevision()`, `layoutPlacements()`, `layoutInkBand(view, vw, vh, {maxHeight, maxPixels})`, `layoutLineSpacingToFill`, `layoutWastedFraction`, `layoutPrintedHeight`, `reflowMaxZoom`, `rowWords`, `wordRow`, `wordBoundsView`, `viewAnchor`, `viewToLayout(view, vx, vy)` |
| zoom | `zoomPinch`, `zoomToStep`, `zoomMode`, `zoomSpec`, `zoomCarried`, `zoomAtStep`, `zoomIsZoomed`, `sidewaysDrag`, `zoomSteps`, `zoomLevels`, `zoomLevelCandidates` |
| styles | `style(sel, color, {ms, layer})`, `styleTarget`, `removeStyle`, `recolorStyle(h, c, ms)`, `hide(sel)`, `clearStyles`, `clearLayer`, `setDefaultColor`, `theme({ink, diacritics, dots, waqf, sifr, ayahMark, numeral, headers, marks: {name: color}, ms})`, `styleHandles()` |
| clock | `tick(nowMs)` (true while animating), `colors()`, `styledPaths()`, `colorOf(p)` |
| highlight | `highlight(target, style)`, `moveHighlight(h, target)`, `restyleHighlight`, `removeHighlight`, `clearHighlights`, `highlightHandles`, `highlightWords`, `highlightBoxesView`, `wordBands(words, {height, padX, padY})`, `wordBandsView` |
| selection | `select(anchor, focus)`, `clearSelection`, `selection()`, `selectionText(form, includeCitation)` |
| masks | `mask(target, mode)`, `maskFrom(i, mode)`, `maskOptions({blockColor, padX, padY, radius, reverse})`, `unmaskNext(n)`, `maskBack(n)`, `unmaskWord`, `maskWord`, `unmaskAll`, `maskAll`, `unmask`, `maskHidden`, `maskWords`, `maskBoxesView` |
| reveal | `revealStart({lit, byAyah, grey, ink, ayahMarks, ms})`, `revealGoto(at)`, `revealPosition()` (null when none), `revealStepCount`, `revealStepOf(i)`, `revealStop` |
| crop | `cropBounds(target, {pad = 2, keepAyahMarks = true})`, `cropSvg(target, {pad, keepAyahMarks, background})` |
| dress | `dress(set, spec)`, `undress()`, `dressClamp`, `dressView(scale, vw)`, `dressInfo()`, `dressRevision()`, `dressGeometry()` |
| lifetime | `free()` |

### `QvpAtlas`, `QvpOrnaments`, `QvpPassage`

- `QvpAtlas`: `pageOf(s, a)`, `pageRange(page)` (`{first: [s, a], last: [s, a]}`),
  `surah(n)`, `surahs()`, `pageOfSurah(n)`, `pageCount()`, `json()`, `division(kind, n)`,
  `juz(n)`, `hizb(n)`, `rubuAlHizb(n)` (`{rubuAlHizb, surah, ayah, page, ayahKey}`),
  `divisionOf(kind, s, a)`, `juzOf(s, a)`, `pagesOfJuz(n)` (`[first, last]`),
  `searchSurahs(text)` (Arabic, Latin, English or number), `free()`.
- `QvpOrnaments`: `count`, `list` (`{index, kind, lineage, style, riwayah, hasSlices, licence,
  parts}`), `find(kind, style)`, `ofKind(kind)`, `styles()`, `free()`.
- `QvpPassage`: `ayahs` (`{surah, ayah, text}`), `lineSpacing`, `currentLayout`,
  `layout(spec)`, `styledDrawList(pages)`, `free()`. `dress(set, spec)` and `undress()` are
  on `main` only, not in 0.11.0.

### `CanvasRenderer`

`new CanvasRenderer(canvas)`; `draw(page, view, dpr)` paints ornaments, highlight bands, the
cached base ink bitmap, styled ink, then mask boxes. Static
`drawPassage(ctx, layout, pages, {x, y, dpr, ink, draws})` (`ink: 'page'` uses the page
colours). Also `drawBoxes`, `setGroupTransform`, `pathGroup`, `inkBudget` (64 MiB), `stats`.
A browser canvas tops out at 16,384 device px.

### Constants and colours

- `LAYER`: `BASE 0`, `THEME 10`, `HIGHLIGHT 50`, `SELECTION 60`, `TOP 100` (any integer works).
- `FORM`: `rasm_uthmani 0`, `rasm_imlai 1`, `qpc 2`, `rasm 3`, `search 4`.
- `LETTER_PART`: `ALL`, `BODY_AND_DOTS`, `MARKS` (strings `'all'`, `'bodyAndDots'`, `'marks'`).
- `DEFAULTS`: `INK 0x231f20ff`, `HIGHLIGHT_INK 0x1a73e8ff`, `HIGHLIGHT_BAND 0xd6a3264d`,
  `GAP_BIAS 0.6`, `TAP_DISTANCE 6`, `GRID_LINES 15`, `ASPECT_SLACK 1.15`,
  `MASK_BLOCK 0xd9d4c8ff`, `REVEAL_GREY 0xc9c4b8ff`, `CROP_PAD 2`, `MIN_ZOOM 0.5`,
  `MAX_ZOOM 12`, `MAX_INK_HEIGHT 4096`.
- Colours: a `0xRRGGBBAA` number or `'#rgb'`, `'#rgba'`, `'#rrggbb'`, `'#rrggbbaa'`. Alpha 0
  hides a path in `style` and leaves it alone in `theme`.

### Lite entry: `@quran.ws/engine/lite`

A dependency-free QVP1 decoder with no wasm. Use it for a static page with box tap targets.

- `await loadPage(url, fetchOptions)`, `decodePage(buffer)` → `QvpLitePage`,
  `decodeGeometry(buffer)` → plain records (`width, height, number, paths, words, lines,
  ayahs, decorations`).
- `QvpLitePage`: `width`, `height`, `number`, `words` (`{surah, ayah, word, box: [x0, y0,
  x1, y1], …}`), `fit(canvas, padding)` → `{scale, x, y}`,
  `draw(ctx, {scale, x, y, ink, highlight: [wordIdx], band})`, `drawWords(ctx, indices,
  opts)`, `drawDecorations(ctx, opts)`, `hitTest(x, y)` (first word whose box holds the
  point, page units).
- Limits: 2 MiB file, 20k paths, 500k ops. No styles, search, layout or exact hit test.

```js
import { loadPage } from '@quran.ws/engine/lite'
const page = await loadPage('https://cdn.quran.ws/qvp/v0.7.0/042.qvp')
const r = canvas.getBoundingClientRect(), k = Math.max(2, devicePixelRatio || 1)
canvas.width = Math.round(r.width * k); canvas.height = Math.round(r.height * k)
page.draw(canvas.getContext('2d'), page.fit(canvas, 24 * k))
```

### Lite passage: `@quran.ws/engine/lite/passage`

`new QvpPassage(geometryPages, {surah, from, to})` takes pages from `decodeGeometry`, not
`QvpLitePage`, in any order. `passage.layout({width, scale = 1, lineSpacing = 1, padding = 2,
align = 'right', maxStretch = 2})` → `{width, height, scale, rows, words, ayahs}`;
`passage.draw(ctx, layout, {pixelRatio, ink})`. It throws on a missing ayah, an incomplete
fragment, a duplicate page or more than 4,096 words. No basmalah, `maxRows`, ellipsis or
styles. Layout runs without a DOM; `draw` needs Path2D.

## iOS and macOS: QvpKit (Swift)

```swift
.package(url: "https://github.com/quran-ws/quran-engine.git", from: "0.11.0")   // product "QvpKit"
```

iOS 15+, macOS 12+, swift-tools 5.9. SwiftPM downloads the 39 MB release XCFramework zip and
checks its checksum. Do not add the React Native pod to the same app.

- `QvpEngine` (static): version, formatVersion, names, `strip`, `fold`, `normalize`, `looseKey`.
- `QvpPage(bytes:) throws`: `close()`, `isOpen`, `words`, `ayahs`, `lines`, `decorations`,
  `buildPaths() -> [CGPath]`, every page method in Swift casing, `target(_:)`,
  `search(_:form:mode:normalize:looseMatch:limit:)`, `maskTransition(ms)` (iOS only),
  `reciteMap(_:_:nSegments:) -> [Int]?`, `highlight(_:_:)` and `moveHighlight(_:_:)` taking a
  `Target` or a string.
- `QvpWord`: `index, surah, ayah, word, line, …, text`, and computed `wordKey`, `ayahKey`.
- `QvpHighlightStyle(mode: .band|.ink|.both, ink:, band:, height: .lineSpacing|.ink, padX:,
  padY:, radius:, seam:, transitionMs:, layer:)`.
- `QvpAtlas(bytes:)`; `QvpOrnaments(bytes:)` or `(path:)` with
  `DressSpec(style:ayahMark:surahHeader:pageFrame:gap:bandGap:ayahMarkScale:pageFrameScale:lineArt:colors:)`
  (`OrnamentChoice` from a string or int, or `.absent`).
- Passages: `QvpPassage(pages:surah:from:to:)`, `QvpPassage(basmalahOf:pages:)`,
  `QvpPassage(ayahMarkOf:surah:pages:)`,
  `QvpPassageSpec(width:scale:lineSpacing:padding:align:maxRows:keepAyahMark:ellipsisWidth:maxStretch:omitAyahMarks:)`,
  `QvpPassageLayout.draw(in:pages:draws:pageColors:)`.
- Zoom and colour: `QvpZoom(mode:step:zoom:)`, `QvpZoomMode`, `QvpInkBand`,
  `QvpColor.parse("#d6a326", alpha:)`, `cgColor`, `withAlpha`.

Views:

- `QvpPageView` (UIKit). Properties: `page`, `padTop`, `padBottom`, `padSide`,
  `lineSpacing`, `fillHeight`, `surahFrames`, `reflowBreaks` (`.fitted`), `paperColor`,
  `selectionBand`, `hitOptions`, `zoomEnabled`, `zoomSpringsBack`, `maxZoom`, `zoomMode`
  (`.stepped`), `zoomSteps`, `selectionEnabled`, `longPressDuration` (0.35), `inkBudget`.
  Callbacks: `onWordTap(word, hit)`, `onDecorationTap`, `onEmptyTap`, `onSelectionChanged`,
  `onSwipe(dir)`, `onZoomChanged`, `onDoubleTap`, `onLongPress`, `onLongPressAt(point, hit)`.
  Methods: `relayout()`, `resetView()`, `zoomToStep(n)`, `scroll(by:)`, `letterAt(point)`,
  `clearSelection()`, `lineTransform(line)`. Call `setNeedsDisplay()` after engine calls.
- `QvpPageCanvas` (SwiftUI Canvas, iOS 17+ / macOS 14+), driven by an `@Observable
  QvpCanvasController` with the same knobs plus `reflowFill`, `reflowMaxStretch`,
  `cropLeft`, `cropRight`, `invalidate()`. It splits pages taller than Core Animation's
  8,192 px layer limit.
- `QvpPageCache(capacity: 12, data:configure:)`: `controller(for:)`, `page(for:)`,
  `setCurrentPage(_:span:)`, `reconfigure()`. An LRU pager that keeps the current page ±1.

Layout units are points. macOS notes are in `docs/MACOS.md`.

```swift
import QvpKit
let page = try QvpPage(bytes: Data(contentsOf: url042))
_ = page.attachWords(try Data(contentsOf: words042))
let view = QvpPageView(); view.fillHeight = true
view.page = page
view.onWordTap = { word, _ in
  page.highlight(word.ayahKey, QvpHighlightStyle(mode: .both, transitionMs: 200))
  view.setNeedsDisplay()
}
```

## Android: `ws.quran:qvp-android` (Kotlin, JNI)

```kotlin
implementation("ws.quran:qvp-android:0.11.0")
```

Or use the release AAR and its `.sha256` as a file dependency. ABIs arm64-v8a, armeabi-v7a,
x86_64; ready for 16 KiB pages; minSdk 24, compileSdk 35, JDK 17. R8 consumer rules are
included.

- `QvpPage(bytes)`, `QvpAtlas(bytes)`, `QvpOrnaments(bytes)` are `AutoCloseable`. `close()`
  is idempotent; use after close throws `IllegalStateException`.
- `QvpPassage.load(pages, surah, from)`, `QvpPassage.basmalah`, `QvpPassage.ayahMark`,
  `QvpPassageSpec`, `QvpDressSpec`, `Selector.*`, `QvpLetterQuery.of(text =, mark =)`,
  `QvpColor.parse`. `page.highlight(target or string, QvpHighlightStyle())`.
- `QvpPageView(context)`: `page`, `padTop…`, `surahFrames`, `reflowBreaks`, `paperColor`,
  `selectionBand`, `onWordTap`, `onDecorationTap`, `onEmptyTap`, `onSelectionChanged`,
  `onSwipe`, `onZoomChanged`, `zoomEnabled`, `maxZoom`, `selectionEnabled`, `zoomMode`,
  `zoomSteps`, `zoomToStep()`, `inkBudget`, `hitOptions`, `scrollPage(by)`, `letterAt(x, y)`,
  `clearSelection()`.

```kotlin
val page = assets.open("pages/042.qvp").use { QvpPage(it.readBytes()) }
val view = QvpPageView(context).apply {
  this.page = page
  onWordTap = { word, _ -> Log.d("qvp", word.wordKey) }
}
// teardown: view.page = null; page.close()
```

## Flutter: `qvp_flutter`

```yaml
dependencies:
  qvp_flutter: ^0.11.0
```

A dart:ffi plugin with no method channels. Dart SDK >= 3.6, Flutter >= 3.22. Platforms:
Android, iOS, macOS, Windows x64, Linux x64 and arm64, Web (wasm plus `qvp.js` assets). The
iOS and macOS XCFramework downloads from the GitHub release at first build (SPM or
CocoaPods). Native apps carry about 620 KB of unused web engine assets. Before 0.11.0 only
Android and web worked from pub.dev (#211). Git or path dependencies need
`scripts/sync-flutter-web-engine.sh` for web.

- Native: `QvpEngine.open({String? path})`. Web: `await QvpEngine.initWeb(wasmBytes: |
  wasmAssetPath: | wasmUrl:)`.
- `engine.loadPage(bytes)`, `loadAtlas`, `loadOrnaments`; `page.dispose()`. Method names
  match `web/qvp.js`.
- `QvpHighlightStyle({mode = 'band', height = 'lineSpacing', ink, band, padX, padY, radius,
  seam, ms = 0, layer})`.
- Widget `QvpPageView(page:, layout: QvpViewLayout(padTop, padBottom, padSide, lineSpacing,
  fillHeight, gridLines, surahFrames), paper:, defaultInk:, controller: QvpViewController(),
  onWordTap:, onDecorationTap:, onEmptyTap:, onSelectionChanged:, onSwipe: (pages),
  onZoomChanged:, hitMaxDistance, selectionEnabled, panZoomEnabled, paperShadow,
  selectionBand, maxZoom)`.
- Passages: `QvpPassage.load([page], 2, 255)`, `paintPassage(canvas, layout, {42: page},
  ink, draws:, pageColors:)`.

```dart
final engine = QvpEngine.open();
final page = engine.loadPage(bytes)..attachWords(wordsJson);
QvpPageView(page: page, layout: const QvpViewLayout(fillHeight: true),
  onWordTap: (word, hit) => page.highlight('${word.surah}:${word.ayah}',
      const QvpHighlightStyle(mode: 'both', ms: 200)));
```

## React Native: `@quran.ws/qvp-react-native`

```
npm install @quran.ws/qvp-react-native
cd ios && pod install
```

React Native >= 0.76 (interop layer; verified on 0.87 New Architecture), minSdk 24, iOS
15.1, Xcode 16. iOS and Android are both supported.

- iOS: the pod downloads the release XCFramework and checks its SHA-256, unless
  `QVP_ENGINE_XCFRAMEWORK` points at a local copy.
- Android: pulls `ws.quran:qvp-android` at the package version from Maven Central. Override
  with `qvpVersion`, a local `:qvp` Gradle project, or `qvpAndroidDir`.

`<QvpPageView>` props: `pageUri` or `pageBase64`, `wordsUri`, `lettersUri` (URIs:
`asset://…`, `file:///…`, `/abs`, `base64:…`), `padTop`, `padBottom`, `padSide`,
`lineSpacing`, `fillHeight`, `surahFrames`, `reflowBreaks`, `paperColor`, `defaultInk`,
`selectionBand`, `selectionEnabled`, `zoomEnabled`, `hitMaxDistance`, `zoomMode`, `zoomStep`,
declarative `theme`, `styles[]` (`{id, selector | letters | target, color, ms, layer,
hide}`), `highlights[]` (`{id, target, style}`, reconciled into highlight, move, restyle and
remove), `mask`, `reveal` (`at` drives `revealGoto`), `dress`. Events: `onWordTap`,
`onDecorationTap`, `onEmptyTap`, `onSelectionChanged({words, text, citation,
textWithCitation})`, `onPageLoad`, `onRevealChanged`, `onSwipe({pages})`, `onZoomChanged`,
`onDressChanged`, `onError`.

`<QvpPassageView>` props: `pageUris`, `surah`, `from`, `to`, `basmalah`, `ayahMark`, `scale`
or `lineHeight`, `lineSpacing`, `padding`, `align`, `maxRows`, `ellipsisWidth`,
`keepAyahMark`, `omitAyahMarks`, `maxStretch`, `ink`, `paperColor`, `onPassageLayout`. Its
`dress` prop is on `main` only; npm 0.11.0 has `dress` on `QvpPageView` alone.

Imperative API: `const qvp = useQvp()` gives a `ref` and promise methods (`info`, `words`,
`search`, `text`, `targetWords`, `hitTestView`, `hitTestExactView`, `hitTest`, `letters`,
`hitTestLetterView`, `attachLetters`, `cropSvg`, `select`, `selectionText`, `unmaskNext`,
`maskBack`, `revealStepCount`, `wordBoundsView`, `currentLayout`, `relayout`, `resetView`,
`stats`, `dress`, `undress`, …). Engine-wide `Qvp.*` has `strip`, `fold`, `normalize`,
`looseKey`, names and version. Also `QvpAtlas.load(uri)` and `QvpOrnaments.load(uri)`.
Coordinates are points on iOS and dp on Android. `hitTestLetter` defaults `maxDistance` to
6 here; other wrappers default to unlimited.

```tsx
const qvp = useQvp()
<QvpPageView ref={qvp.ref} style={{ flex: 1 }}
  pageUri="asset://pages/042.qvp" wordsUri="asset://pages/042.words.json" fillHeight
  highlights={sel ? [{ id: 'sel', target: sel, style: { mode: 'both', ms: 250, layer: LAYER.SELECTION } }] : []}
  onWordTap={({ word }) => setSel(`${word.surah}:${word.ayah}`)} />
```

## Rust, C and the CLI

- Rust: `qvp-format` (QVP1, QVA1, QVO1, QVL1 codecs), `qvp-core` (engine), `qvp-ffi` (C ABI
  and wasm), `qvp-convert` (CLI). All 0.11.0 on crates.io.
- C: `crates/qvp-ffi/include/qvp.h`. `docs/API.md` has a C example.
- Windows and Linux are reached through Flutter only.
- `qvp-convert` commands: `svg2qvp`, `qvp2svg [ornaments.qvo kinds]`, `info`,
  `batch <svg_dir> <out_dir>`, `letters`, `zoom-levels [--check]`,
  `ornaments <assets_dir> <out.qvo> [--redistributable] [--style]`, `ornaments-info`.

## Docs vs source

What works is in the right column.

| docs say | source does |
|---|---|
| `docs/API.md`: lite `page.hitTestExact(x, y)` | lite has only `hitTest(x, y)`, box-based (main and npm 0.11.0) |
| `docs/API.md`: `atlas.nisf(n)` | no such method in `qvp.js`; use `atlas.division('nisf', n)` |
| README: whole mushaf is a 26 MB bundle | the v0.7.0 bundle is 28,393,954 B (letter layers and ornaments added) |
| `docs/MEASURED.md`: wasm 527,468 B | 642,914 B in npm 0.11.0 and on the CDN (README "about 0.6 MB" is right) |
| `docs/API.md` and `docs/LITE-PASSAGES.md` examples use data v0.5.0 and v0.4.0 | still served, but pin v0.7.0 |
| RN README: `cropSvg(…, {keepMarkers: true})` | the `CropOptions` type has `keepAyahMarks` |
| RN README: `wordForm(i, 'rasm_imlai')` | the RN `Form` type is camelCase: `'rasmImlai'` |
| RN README: `Qvp.nameId('marks', …)` | correct for RN (plural tables); web uses singular `'mark'` |
| `docs/API-PARITY.md`: Flutter CI does not build iOS, macOS, Windows or web (#129) | #129 is closed; the table may be stale |
| `surahs()` record documented without it | it also returns `bannerDecoration` (an index into decorations) |
| older notes: search needs `attachWords` | search works without the sidecar (falls back to normalised `rasm_uthmani`); the sidecar improves results |

Renames from 0.2 with no alias: `hitBoxes` → `hitAreas`, `highlightBoxes` →
`highlightBoxesView`, `maskBoxes` → `maskBoxesView`, `bandBoxes` → `wordBands`; `_ex`
suffixes are gone. There is no `resolve()` method: use `targetWords('2:255')` or `findWord`.
