# quran-engine platform packages

Checked 2027-01-02 against v1.1.0. Every package shares one version, stamped from the
workspace `Cargo.toml`. Code tags are `vX.Y.Z`; page data has its own `data-vX.Y.Z` tags. No
package bundles page data, and no wrapper takes a base URL: pass bytes or file paths. Data
URLs are in [data.md](data.md).

## Registry state

| platform | package | published | how verified |
|---|---|---|---|
| Web | `@quran.ws/engine` | 1.1.0 | `npm view` |
| iOS / macOS | SwiftPM product `QvpKit` from the repo URL | 1.1.0 | root `Package.swift` points at the v1.1.0 release XCFramework (checksum `d63947be…`); no separate registry |
| Android | `ws.quran:qvp-android` | 1.1.0 | `repo1.maven.org/maven2/ws/quran/qvp-android/maven-metadata.xml` |
| Flutter | `qvp_flutter` | 1.1.0 | pub.dev API |
| React Native | `@quran.ws/qvp-react-native` | 1.1.0 | `npm view` |
| Rust | `qvp-core`, `qvp-ffi`, `qvp-format`, `qvp-convert` | 1.1.0 | crates.io API |

Engine builds on the CDN, each family with a `latest.json`:

```
https://cdn.quran.ws/engine/wasm/v1.1.0/qvp_ffi.wasm                          983,575 B
https://cdn.quran.ws/engine/apple/v1.1.0/QvpEngine.xcframework.zip         46,430,555 B
https://cdn.quran.ws/engine/android/v1.1.0/qvp-android-1.1.0.aar            3,604,372 B
```

## Binding parity

The C header has 220 symbols. Bound: web 214, Android 212, iOS 208, Flutter 206, React
Native 114. `scripts/check-parity.py` fails CI on an undeclared gap; the gaps are listed in
`docs/internals/api-parity.md`. Most are calls that a native view makes itself. Every wrapper
replays `conformance/scenarios/*.json` in its tests.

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
| `./qvp_ffi.wasm` | the engine |

ESM exports: `QvpEngine`, `QvpPage`, `QvpAtlas`, `QvpOrnaments`, `QvpPassage`, `QvpTajweed`,
`CanvasRenderer`, `Sel`, `T`, `KIND`, `LETTER_PART`, `FAMILY`, `CATEGORY`, `DECORATION`,
`LAYER`, `LABELS`, `NAMES_TABLE`, `DEFAULTS`, `NONE`, `css`, `rgba`, `parseTarget`,
`wasmUrl`, and a default `QVP`. `rgba` and `parseTarget` need `QvpEngine.init` first.

### `QvpEngine`

- `await QvpEngine.init(wasmBytes)` takes bytes, not a URL.
- Loaders: `loadPage(bytes)`, `loadAtlas(bytes)`, `loadOrnaments(bytes)`,
  `loadTajweed(bytes)`, `loadPassage(pages, surah, from, to = from)`, `loadBasmalah(pages, surah)`,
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
| records | `findWord(s, a, w)`, `targetWords(t)`, `wordKey(i)`, `wordText(i)`, `wordTextStandard(i)`, `wordSigns(i)`, `pathSign(p)`, `pathKind/Mark/Family/Category/EvenOdd/Word/Line/NthMark/NthInWord(p)`, `buildPaths()` (browser only) |
| metadata | `surahs()`, `divisions()`, `surahHeaders()`, `surahHeadersView()`, `ayahMarks()`, `ayahMarksView()`, `rosettes()`, `sajdahs()`, `ayahKeys()` (`[[s, a], …]`), `ayahWordCount(s, a)` (`{count, isComplete}`), `reciteMap(s, a, nSegments)`, `wordLabel(i)`, `ayahLabel(i)`, `pageLabel(language, atlas)` |
| text | `text(target, {standard, signs, wordSep, lineSep})`, `search(q, {mode = 'includes', normalize, looseMatch, limit})`, `citation(words)` |
| hit test | `hitTest(x, y, opt)`, `hitTestView`, `hitTestExact`, `hitTestExactView`, `hitAreas(gapBias)`, `hitAreasView`, `lineBands()`; options `{maxDistance, gapBias, preferExact}` |
| letters | `attachLetters(bytes)`, `hasLetters()`, `letterCount(w)`, `letters(w)`, `letter(w, i)`, `letterMembers(w, i)`, `pathLetter(p)`, `letterAtOffset(w, at)`, `findLetters(q)`, `styleLetters(q, color, {transitionMs, layer})`, `hitTestLetter`, `hitTestLetterView` |
| tajweed | `styleTajweed(tajweed, {classIndex, color, transitionMs, layer})`, `tajweedClassAt(tajweed, w, at)` |
| layout | `layout(spec)`, `layoutCurrent()`, `layoutDrawList(top, bottom)`, `layoutDrawRevision()`, `layoutPlacements()`, `layoutInkBand(view, vw, vh, {maxHeight, maxPixels})`, `layoutLineSpacingToFill`, `layoutWastedFraction`, `layoutPrintedHeight`, `reflowMaxZoom`, `rowWords`, `wordRow`, `wordBoundsView`, `decorationPlacement`, `viewAnchor`, `viewToLayout(view, vx, vy)` |
| zoom | `zoomPinch`, `zoomToStep`, `zoomMode`, `zoomSpec`, `zoomCarried`, `zoomAtStep`, `zoomIsZoomed`, `sidewaysDrag`, `zoomSteps`, `zoomLevels`, `zoomLevelCandidates` |
| styles | `style(sel, color, {transitionMs, layer})`, `styleTarget`, `removeStyle`, `recolorStyle(h, c, transitionMs)`, `hide(sel)`, `clearStyles`, `clearLayer`, `setDefaultColor`, `theme({...})`, `styleHandles()` |
| clock | `tick(nowMs)` (true while animating), `colors()`, `styledPaths()`, `colorOf(p)` |
| highlight | `highlight(target, style)`, `moveHighlight(h, target)`, `restyleHighlight`, `removeHighlight`, `clearHighlights`, `highlightHandles`, `highlightWords`, `highlightBoxesView`, `wordBands(words, {height, padX, padY})`, `wordBandsView` |
| selection | `select(anchor, focus)`, `clearSelection`, `selection()`, `selectionBand(style)`, `selectionText({standard, signs, citation})` |
| masks | `mask(target, mode)`, `removeMask()`, `maskFrom(i, mode)`, `maskOptions({blockColor, padX, padY, radius, reverse})`, `maskTransition(ms)`, `unmaskNext(n)`, `maskBack(n)`, `unmaskWord`, `maskWord`, `unmaskAll`, `maskAll`, `maskHidden`, `maskWords`, `maskBoxesView` |
| reveal | `revealStart({lit, byAyah, grey, ink, ayahMarks, transitionMs})`, `revealGoto(at)`, `revealPosition()` (null when none), `revealStepCount`, `revealStepOf(i)`, `revealStop` |
| crop | `cropBounds(target, {pad = 2, keepAyahMarks = true})`, `cropSvg(target, {pad, keepAyahMarks, background})` |
| dress | `dress(set, spec)`, `undress()`, `dressInfo()`, `dressRevision()`, `dressDrawList()`, `dressLabels()` |
| lifetime | `free()` |

### `QvpAtlas`, `QvpOrnaments`, `QvpPassage`

- `QvpAtlas`: `pageOf(s, a)`, `pageRange(page)` (`{first: [s, a], last: [s, a]}`),
  `surah(n)`, `surahs()`, `pageOfSurah(n)`, `pageCount()`, `json()`, `division(kind, n)`,
  `juz(n)`, `hizb(n)`, `rubuAlHizb(n)` (`{rubuAlHizb, surah, ayah, page, ayahKey}`),
  `divisionOf(kind, s, a)`, `juzOf(s, a)`, `pagesOfJuz(n)` (`[first, last]`),
  `searchSurahs(text)` (Arabic, Latin, English or number), `free()`.
- `QvpOrnaments`: `count`, `list` (`{index, kind, lineage, style, riwayah, hasPlaques,
  licence, parts}`), `add(bytes)`, `find(kind, style)`, `ofKind(kind)`, `styles()`, `free()`.
- `QvpPassage`: `ayahs` (`{surah, ayah, text}`), `currentLayout`, `layout(spec)`,
  `styledDrawList(pages)`, `dress(set, spec)`, `undress()`, `free()`.
- `QvpTajweed`: `scheme`, `name`, `shortName`, `classes`, `legend`, `classCount`,
  `classColor(i)`, `header`, `free()`.

### `CanvasRenderer`

`new CanvasRenderer(canvas)`; `draw(page, view, dpr)` (with no `view` it sizes the canvas and fits) paints ornaments, highlight bands, the
cached base ink bitmap, styled ink, then mask boxes. Static
`drawPassage(ctx, layout, pages, {x, y, dpr, ink, draws})` (`ink: 'page'` uses the page
colours). Also `drawBoxes`, `setGroupTransform`, `pathGroup`, `inkBudget` (64 MiB), `stats`.
A browser canvas tops out at 16,384 device px.

### Constants and colours

- `LAYER`: `BASE 0`, `THEME 10`, `HIGHLIGHT 50`, `SELECTION 60`, `TOP 100` (any integer works).
- `LETTER_PART`: `ALL`, `BODY_AND_DOTS`, `MARKS` (strings `'all'`, `'bodyAndDots'`, `'marks'`).
- `DEFAULTS` holds the values every wrapper shares, e.g. `INK 0x231f20ff`,
  `HIGHLIGHT_BAND 0xd6a3264d`, `GAP_BIAS 0.6`, `TAP_DISTANCE 6`, `GRID_LINES 15`,
  `MAX_INK_HEIGHT 4096`.
- Colours: a `0xRRGGBBAA` number or `'#rgb'`, `'#rgba'`, `'#rrggbb'`, `'#rrggbbaa'`. Alpha 0
  hides a path in `style` and leaves it alone in `theme`.

### Lite entry: `@quran.ws/engine/lite`

A dependency-free QVP1 decoder with no wasm. Use it for a static page with box tap targets.

- `await loadPage(url, fetchOptions)`, `decodePage(buffer)` → `QvpLitePage` (both need Path2D),
  `decodeGeometry(buffer)` → plain records (`width, height, number, paths, words, lines,
  ayahs, decorations`).
- `QvpLitePage`: `width`, `height`, `number`, `words` (`{surah, ayah, word, box: [x0, y0,
  x1, y1], …}`), `fit(canvas, padding)` → `{scale, x, y}`,
  `draw(ctx, {scale, x, y, ink, highlight: [wordIdx], band})`, `drawWords(ctx, indices,
  opts)`, `drawDecorations(ctx, opts)`, `hitTest(x, y)` (first word whose box holds the
  point, page units; there is no `hitTestExact`).
- Limits: 2 MiB file, 20k paths, 500k ops. No styles, search, layout or exact hit test.

```js
import { loadPage } from '@quran.ws/engine/lite'
const page = await loadPage('https://cdn.quran.ws/qvp/v1.2.0/hafs-kfgqpc-1441/042.qvp')
const r = canvas.getBoundingClientRect(), k = Math.max(2, devicePixelRatio || 1)
canvas.width = Math.round(r.width * k); canvas.height = Math.round(r.height * k)
page.draw(canvas.getContext('2d'), page.fit(canvas, 24 * k))
```

### Lite passage: `@quran.ws/engine/lite/passage`

`new QvpPassage(geometryPages, {surah, from, to})` takes pages from `decodeGeometry`, not
`QvpLitePage`, in any order (`import { decodeGeometry } from '@quran.ws/engine/lite'`). `passage.layout({width, scale = 1, lineSpacing = 1, padding = 2,
align = 'right', maxStretch = 2})` → `{width, height, scale, rows, words, ayahs}`;
`passage.draw(ctx, layout, {pixelRatio, ink})`. It throws on a missing ayah, an incomplete
fragment, a duplicate page or more than 4,096 words. No basmalah, `maxRows`, ellipsis or
styles. Layout runs without a DOM; `draw` needs Path2D.

## iOS and macOS: QvpKit (Swift)

```swift
.package(url: "https://github.com/quran-ws/quran-engine.git", from: "1.1.0")   // product "QvpKit"
```

iOS 15+, macOS 12+, swift-tools 5.9. SwiftPM downloads the 46 MB release XCFramework zip and
checks its checksum. Do not add the React Native pod to the same app.

- `QvpEngine` (static): version, formatVersion, names, `strip`, `fold`, `normalize`, `looseKey`.
- `QvpPage(bytes:) throws`: `close()`, `isOpen`, `words`, `ayahs`, `lines`, `decorations`,
  `buildPaths() -> [CGPath]`, page methods in Swift casing, `target(_:)`,
  `search(_:mode:normalize:looseMatch:limit:)`, `maskTransition(_:)`,
  `reciteMap(_:_:nSegments:) -> [Int]?`, `highlight(_:_:)` taking a `Target` or a string.
- `QvpHighlightStyle(mode: .band|.ink|.both, ink:, band:, height: .lineSpacing|.ink, padX:,
  padY:, radius:, seam:, transitionMs:, layer:)`.
- `QvpAtlas(bytes:)`; `QvpTajweed(bytes:)`; `QvpOrnaments(bytes:)` or `(path:)` with
  `DressSpec(style:ayahMark:surahHeader:pageFrame:…)`.
- Passages: `QvpPassage(pages:surah:from:to:)`, `QvpPassage(basmalahOf:pages:)`,
  `QvpPassage(ayahMarkOf:surah:pages:)`, `QvpPassageSpec(...)`,
  `try QvpPassageLayout.draw(in:pages:...)` with `pages` as `[Int: QvpPage]`.

Views:

- `QvpPageView` (UIKit). Properties: `page`, `padTop`, `padBottom`, `padSide`,
  `lineSpacing`, `fillHeight`, `surahHeaderFrames`, `keepSurround`, `reflowBreaks`
  (`.fitted`), `paperColor`, `selectionBand`, `labelLanguage`, `labelAtlas`, `hitOptions`,
  `zoomEnabled`, `zoomSpringsBack`, `maxZoom`, `zoomMode` (`.stepped`), `zoomSteps`,
  `selectionEnabled`, `longPressDuration` (0.35), `inkBudget`. Callbacks:
  `onWordTap(word, hit)`, `onDecorationTap`, `onEmptyTap`, `onSelectionChanged`,
  `onSwipe(dir)`, `onZoomChanged`, `onDoubleTap`, `onLongPress`, `onLongPressAt`. Methods:
  `relayout()`, `resetView()`, `zoomToStep(n)`, `scroll(by:)`, `letterAt(point)`,
  `clearSelection()`, `lineTransform(line)` (nil on a reflowed page). Call
  `setNeedsDisplay()` after engine calls.
- `QvpPageCanvas` (SwiftUI, iOS 17+ / macOS 14+), driven by a `QvpCanvasController` with the
  same knobs plus `reflowFill`, `reflowMaxStretch`, `cropLeft`, `cropRight`, `invalidate()`.
- `QvpPageCache(capacity: 12, pageRange:, data:configure:)` (iOS 17+): `controller(for:)`,
  `page(for:)`, `setCurrentPage(_:span:)`, `retry(_:)`, `failures`.

Layout units are points. macOS notes are in `docs/internals/macos.md`.

```swift
import QvpKit
let page = try QvpPage(bytes: Data(contentsOf: url042))
let view = QvpPageView()
view.page = page
view.onWordTap = { word, _ in
  page.highlight(word.ayahKey, QvpHighlightStyle(mode: .both, transitionMs: 200))
  view.setNeedsDisplay()
}
```

## Android: `ws.quran:qvp-android` (Kotlin, JNI)

```kotlin
implementation("ws.quran:qvp-android:1.1.0")
```

Or use the release AAR and its `.sha256` as a file dependency. ABIs arm64-v8a, armeabi-v7a,
x86_64 (the 64-bit libraries are 16 KiB aligned); minSdk 24, compileSdk 35, JDK 17. R8
consumer rules are included.

- `QvpPage(bytes)`, `QvpAtlas(bytes)`, `QvpOrnaments(bytes)`, `QvpTajweed(bytes)` are
  `AutoCloseable`. `close()` is idempotent; use after close throws `IllegalStateException`.
- `QvpPassage.load(pages, surah, from)`, `QvpPassage.basmalah`, `QvpPassage.ayahMark`,
  `QvpPassageSpec`, `QvpDressSpec`, `Selector.*`, `QvpLetterQuery.of(text =, mark =)`,
  `QvpColor.parse`. `page.highlight(target or string, QvpHighlightStyle())`.
- `QvpPageView(context)`: `page`, `padTop…`, `surahHeaderFrames`, `keepSurround`,
  `reflowBreaks`, `paperColor`, `selectionBand`, `labelAtlas`, `onWordTap`,
  `onDecorationTap`, `onEmptyTap`, `onSelectionChanged`, `onSwipe`, `onZoomChanged`,
  `zoomEnabled`, `maxZoom`, `selectionEnabled`, `zoomMode`, `zoomSteps`, `zoomToStep()`,
  `inkBudget`, `hitOptions`, `scrollPage(by)`, `letterAt(x, y)`, `clearSelection()`.

```kotlin
val page = QvpPage(assets.open("042.qvp").use { it.readBytes() })
val view = QvpPageView(context).apply {
  this.page = page
  onWordTap = { word, _ -> Log.d("qvp", word.wordKey) }
}
// teardown: view.page = null; page.close()
```

## Flutter: `qvp_flutter`

```yaml
dependencies:
  qvp_flutter: ^1.1.0
```

A dart:ffi plugin with no method channels. Dart SDK >= 3.6, Flutter >= 3.22. Platforms:
Android, iOS, macOS, Windows, Linux, Web (wasm plus `qvp.js` assets). The iOS and macOS
XCFramework downloads from the GitHub release at first build (SPM or CocoaPods). Native apps
carry about 1.1 MB of unused web engine assets. Git or path dependencies need
`scripts/sync-flutter-web-engine.sh` for web.

- Native: `QvpEngine.open({String? path})`. Web: `await QvpEngine.initWeb()`, or with
  `wasmBytes`, `wasmAssetPath` or `wasmUrl`.
- `engine.loadPage(bytes)`, `loadAtlas`, `loadOrnaments`, `loadTajweed`; `page.dispose()`.
- `QvpHighlightStyle({mode = 'band', height = 'lineSpacing', ink, band, padX, padY, radius,
  seam, transitionMs = 0, layer})`.
- Widget `QvpPageView(page:, layout: QvpViewLayout(padTop, padBottom, padSide, lineSpacing,
  fillHeight, gridLines, surahHeaderFrames, keepSurround, maxAspectSlack), paper:,
  defaultInk:, controller: QvpViewController(), onWordTap:, onDecorationTap:, onEmptyTap:,
  onSelectionChanged:, onSwipe:, onZoomChanged:, hitMaxDistance, selectionEnabled,
  panZoomEnabled, paperShadow, selectionBand, maxZoom)`. By default it has no padding,
  shadow or paper.
- Passages: `QvpPassage.load([page], 2, 255)`, `paintPassage(...)`.

```dart
final engine = QvpEngine.open();
final page = engine.loadPage(bytes);
QvpPageView(page: page,
  onWordTap: (word, hit) => page.highlight('${word.surah}:${word.ayah}',
      const QvpHighlightStyle(mode: 'both', transitionMs: 200)));
```

## React Native: `@quran.ws/qvp-react-native`

```
npm install @quran.ws/qvp-react-native
cd ios && pod install
```

React Native >= 0.76 (interop layer; verified on 0.87 New Architecture), minSdk 24, iOS
15.1, Xcode 16.

- iOS: the pod downloads the release XCFramework and checks its SHA-256, unless
  `QVP_ENGINE_XCFRAMEWORK` points at a local copy.
- Android: pulls `ws.quran:qvp-android` at the package version from Maven Central. Override
  with `qvpVersion`, a local `:qvp` Gradle project, or `qvpAndroidDir`.

`<QvpPageView>` props: `pageUri` or `pageBase64`, `lettersUri` (URIs: `asset://…`,
`file:///…`, `/abs`, `base64:…`), `padTop`, `padBottom`, `padSide`, `lineSpacing`,
`fillHeight`, `surahHeaderFrames`, `keepSurround`, `reflowBreaks`, `paperColor`,
`defaultInk`, `selectionBand`, `labelLanguage`, `labelAtlas`, `selectionEnabled`,
`zoomEnabled`, `hitMaxDistance`, `zoomMode`, `zoomStep`, declarative `theme`, `styles[]`
(`{id, selector | letters | target | tajweed, classIndex, color, transitionMs, layer,
hide}`), `highlights[]` (`{id, target, style}`), `mask`, `reveal` (`at` drives
`revealGoto`), `dress`. Events: `onWordTap`, `onDecorationTap`, `onEmptyTap`,
`onSelectionChanged({words, text, citation, textWithCitation})`, `onPageLoad`,
`onRevealChanged`, `onSwipe({pages})`, `onZoomChanged`, `onDressChanged`, `onError`.

`<QvpPassageView>` props: `pageUris`, `surah`, `from`, `to`, `basmalah`, `ayahMark`, `scale`
or `lineHeight`, `lineSpacing`, `padding`, `align`, `maxRows`, `ellipsisWidth`,
`keepAyahMark`, `omitAyahMarks`, `maxStretch`, `dress`, `ink`, `paperColor`,
`onPassageLayout`, `onError`.

Imperative API: `const qvp = useQvp()` gives a `ref` and promise methods (`info`, `words`,
`search`, `text`, `targetWords`, `hitTestView`, `letters`, `hitTestLetterView`,
`attachLetters`, `cropSvg`, `select`, `selectionText`, `unmaskNext`, `wordBoundsView`,
`retryLoad`, `dress`, `undress`, …). Engine-wide `Qvp.*` has `strip`, `fold`, `normalize`,
`looseKey`, names and version. Also `QvpAtlas.load(uri)`, `QvpOrnaments.load(uri)` and
`QvpTajweed.load(uri)`. Coordinates are points on iOS and dp on Android. `hitTestLetter`
defaults `maxDistance` to 6 here; other wrappers default to unlimited.

```tsx
const qvp = useQvp()
<QvpPageView ref={qvp.ref} style={{ flex: 1 }}
  pageUri="asset://pages/042.qvp" fillHeight
  highlights={sel ? [{ id: 'sel', target: sel, style: { mode: 'both', transitionMs: 250, layer: LAYER.SELECTION } }] : []}
  onWordTap={({ word }) => setSel(`${word.surah}:${word.ayah}`)} />
```

## Rust, C and the CLI

- Rust: `qvp-format` (QVP1, QVA1, QVO2, QVL1 codecs), `qvp-core` (engine), `qvp-ffi` (C ABI
  and wasm), `qvp-convert` (CLI). All 1.1.0 on crates.io. Their Rust API is outside the 1.0
  promise.
- C: `crates/qvp-ffi/include/qvp.h`; notes in `docs/reference/c-abi.md`.
- Windows and Linux are reached through Flutter only.
- `qvp-convert` commands: `svg2qvp`, `qvp2svg`, `info`, `batch`, `letters`, `zoom-levels`,
  `ornaments`, `ornaments-info`.

## Docs vs source

What works is in the right column.

| docs say | source does |
|---|---|
| `docs/guides/web.md`, lite section: `page.hitTestExact(x, y)` | lite has only `hitTest(x, y)`, box-based |
| `docs/reference/symbols.md`: `atlas.nisf(n)` | no such method in `qvp.js`; use `atlas.division('nisf', n)` |
| `docs/internals/measured.md`: wasm 527,468 B | 983,575 B in npm 1.1.0 and on the CDN |
| `docs/guides/tajweed.md` web sample: `tajweed/v0.3.0/` | still served; the current schemes are `v0.6.0`, in a folder per mushaf |
| React Native `Qvp.nameId('marks', …)` | correct there (plural tables); web uses singular `'mark'` |
