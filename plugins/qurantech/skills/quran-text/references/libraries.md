# quran-text libraries

Six libraries in `lib/`, one model (`lib/README.md`). Python uses snake_case; the others use camelCase. Checked 2026-12-31 on `main`.

## Registry state

npm has `0.1.1`, with the hizb, rub al-hizb and thumn API and layers and the `sah` mark. It does not have the printed mushafs or the corrected juz starts. The other five registries have only `0.1.0`, published 2026-09-12, before the hizb, rub al-hizb and thumn layers, the `sah` mark, font-glyphs, the kashida/no-NFC change and the Duri fold fix. The README and lib READMEs document main, so main-only calls such as `hizb(60)` fail on 0.1.0 packages.

| lang | install | registry contents |
|---|---|---|
| JS/TS | `npm i @quran.ws/text` (ESM, Node 18+, ships `.d.ts`) | 0.1.1. Has `hizb()` and `rubuAlHizb()`, and `checkForUpdate()` answers from text.quran.ws. In 0.1.0 neither works. |
| Python 3.9+ | `pip install quran-text`, `import quran_text` | 0.1.0 wheel and sdist. Has `search_key` and the new fold, no `hizb`. |
| PHP 8.1+ | `composer require quran-ws/quran-text` (namespace `QuranText\`, ext-json, ext-mbstring) | Packagist v0.1.0 from mirror `quran-ws/quran-text-php`, last pushed 2026-09-12. No Hizb, RubuAlHizb or Thumn. |
| Swift | `.package(url: "https://github.com/quran-ws/quran-text-swift.git", from: "0.1.0")` (iOS 13, macOS 10.15, watchOS 6, tvOS 13) | Mirror tag v0.1.0, last commit 2026-09-12, no hizb. |
| Dart/Flutter | `quran_text` on pub.dev (SDK ^3.0.0) | 0.1.0, 2026-09-12. |
| Kotlin/JVM/Android | Maven Central `ws.quran:quran-text:0.1.0` (JVM 17, depends on `org.json:json:20240303`) | 0.1.0. Contents unverified; likely predates the hizb work. |

All six bundle `hafs.json` and `UthmanicHafs-v-3.0.ttf`. Load other riwayat from `data/mushaf/<key>.json` or `https://text.quran.ws/files/mushaf/<key>.json`, and take the font from `data/fonts/`.

To use main today, copy `lib/<lang>/` and the `data/` files you need from the `main` branch. The PHP and Swift mirrors are subtree splits (`scripts/mirror-php.sh`, `scripts/mirror-swift.sh`) and are also at 0.1.0.

## Shared API

```
Mushaf
  .hafs() / .load(path) / .fromJson(doc)
  .surah(n)  .ayah(s,n)  .page(n)  .line(page,n)  .juz(n)  .hizb(n)  .rubuAlHizb(n)  .thumn(n)
  .word(s,a,i)  .span(start,end)  .all
  .ayahs  .pages  .ajza  .hizbs  .rubuAlHizbs  .thumns
  .wordAt / ayahAt / surahAt / pageAt / lineAt / juzAt / hizbAt / rubuAlHizbAt / thumnAt (position)
  .numberAt(pos)  .wordByNumber(n)  .numberingTotal  .missingNumbers
  .sajdat()  .divisionMarks()  .search(text)
  .has(layer)  .layers  .counting  .provenance  .font
  .countingSystem  .countingSystemAssociatedWithQari  .basmalahCounted
  .wordCount .ayahCount .pageCount .lineCount .juzCount .hizbCount .rubuAlHizbCount .thumnCount
  .key .nameEn .nameAr .qiraahEn .qiraahAr .surahs .words

Span (Surah, Ayah, Page, Line, Juz, Hizb, RubuAlHizb, Thumn all extend it)
  start, end, words, wordList, text (joined, no signs)
  render(marks, ayahMarks, lines)
  ayahs, firstAyah, lastAyah, surahs, pages, page, juz, hizb, rubuAlHizb, thumn
  marks, word(i) (1-based), iterable

Ayah
  key "2:255", number (edition's own count), index (0-based ordinal), surah, line, lines,
  rasm_imlai, hasSajdah, marker (ayah-end sign + Arabic-Indic number), numbers (Set),
  to(otherMushaf) -> AyahMatch{ayahs, relation, first, last, key "2:253-254"},
  next(), previous()
  relation: same | merged | split | shifted | unnumbered | missing

Surah
  number, nameAr, nameEn, revelation makki|madani, hasBasmalah, ayahCount, ayah(n), ayahs,
  basmalah (Span | null; non-null only for al-Fatihah in warsh, qalun, duri, susi),
  firstPage, lastPage

Page        number, lines, line(n), next(), previous()
Line        page, number (within page, 1-based), index (mushaf-wide, 0-based)
Juz         number
Hizb        number (1-60)
RubuAlHizb / Thumn   number, hizb, numberInHizb

Word
  position, text, rasm_imlai, surah, ayah (null for the unnumbered basmalah), index,
  page, line, juz, hizb, rubuAlHizb, thumn, number, numberLast, marks[Mark{kind,side,sign}],
  hasMark(kind), to(other) -> Word | null, render(marks = all)

AyahMap      load / fromJson, editions, convert(s, a, "warsh") -> MappedAyah{surah, ayah, relation, ayahLast, key},
             all(s, a) -> {edition: MappedAyah}
WordIndex    load / fromJson, mushafs, total, word(n), find(s, a, i) (Hafs coords), search(text), differing(), iterable
IndexedWord  number, surah, index, key, rasm_uthmani, plain, rasm, pointed, status, hafs, ayah, forms,
             groups, missing, writtenJoined, form(key), raw
```

### Render options

- `marks`: `true` means all kinds. Otherwise a set or list of kinds from `waqf, division, sajdah, sajdah_line, sah, raised_dot`.
- `Span.render` defaults to no marks. `Word.render` defaults to all marks.
- `ayahMarks` appends a space, U+06DD and the ayah number in Arabic-Indic digits after each ayah that ends inside the span.
- `lines` inserts `\n` at the line breaks.

### Errors

| lang | bad number | missing layer |
|---|---|---|
| Python | `IndexError` | `KeyError` with the file's reason |
| JS | `RangeError` | throws with the reason |
| PHP | `OutOfRangeException` | `LogicException` |
| Dart | `RangeError` | `StateError` |
| Kotlin | `IllegalArgumentException` | `IllegalStateException` |
| Swift | `precondition` | juz, hizb, rubuAlHizb and thumn return `nil`; `whyAbsent(layer)` gives the reason |

## Python

`lib/python/quran_text.py`: one file, no dependencies.

```python
from quran_text import Mushaf, AyahMap, WordIndex, search_key, match_fold, loose_key, search_variants
m = Mushaf.hafs()
a = m.ayah(2, 255); a.key, a.page, a.juz, a.line       # '2:255', Page(42), Juz(3), Line(page 42, line 8)
a.render(marks=True, ayah_marks=True, lines=False)
m.juz(30).first_ayah.key, m.hizb(60).first_ayah.key    # '78:1', '87:1'   (main only)
m.word(1, 4, 1).number                                 # 11
m.font.family, m.font.path                             # 'KFGQPC HAFS Uthmanic Script', Path to bundled ttf
w = Mushaf.load("data/mushaf/warsh.json")              # font.path resolved in ../fonts/
a.to(w)                                                # AyahMatch(2:253-254, split)
m.word(2, 255, 3).to(w)                                # Word in Warsh, or None
w.surah(1).basmalah, w.word_at(0).ayah                 # Span(0, 4), None
w.rubu_al_hizb(1)                                      # KeyError: 'Warsh has no rubu_al_hizb layer: ...'
AyahMap.load("data/ayah-map.json").convert(2, 255, "warsh").key   # '2:253-254'
len(m.sajdat()), len(m.division_marks())               # 15, 199
```

Python-only: `Mushaf.search(text, loose=True)`, `Span.loose`, `ayah_mark(n)`, `fold` (deprecated alias of `match_fold`), `Font` dataclass `(family, file, sha256, publisher, path)`. No `check_for_update`.

## JavaScript / TypeScript

`lib/js/quran-text.js` with `quran-text.d.ts`.

```js
import { Mushaf, AyahMap, WordIndex, searchKey, matchFold, looseKey, searchVariants } from "@quran.ws/text";
const m = await Mushaf.hafs();   // Node reads the bundled file; the browser fetches data/hafs.json relative to import.meta.url
m.ayah(2, 255).render({ marks: true, ayahMarks: true, lines: false });
m.fontFace();                    // '@font-face { font-family: "KFGQPC HAFS Uthmanic Script"; src: url("...ttf") format("truetype"); }'
m.search(query).map(s => s.firstAyah.key);
const w = await Mushaf.load("data/mushaf/warsh.json");                       // Node only
const w2 = Mushaf.fromJson(await (await fetch(warshUrl)).json());            // browser
m.ayah(2, 255).to(w).key;        // '2:253-254'
await m.checkForUpdate();        // {edition, upToDate, localSource, latestSource, dataset, downloadUrl} or null
```

JS-only:
- `Mushaf.VERSION_URL` (`https://text.quran.ws/version` on main).
- `checkForUpdate(url = Mushaf.VERSION_URL, timeoutMs = 5000)`: never rejects; returns null when it could not tell. It compares the build date of the copy (`generated`) with `dataset`; on the same date, the source package decides. Adds `localDataset`.
- `fontFace(url = this.font.url)`: throws if the mushaf has no font URL; pass the URL of `data/fonts/<file>` for non-bundled riwayat.
- `search(text, { loose = true })`.

The `.d.ts` does not declare `searchKey`, `matchFold`, `looseKey`, `searchVariants`, the `{loose}` option or `Span.loose`, and it documents `fold` with the old semantics.

## PHP

`lib/php/src/*.php`, namespace `QuranText\`. Accessors are methods, not properties.

```php
use QuranText\Mushaf; use QuranText\AyahMap;
$m = Mushaf::hafs();
$m->ayah(2, 255)->render(marks: true, ayahMarks: true);
$m->hizb(60)->firstAyah()->key();                   // "87:1"  (main only; not in Packagist 0.1.0)
$w = Mushaf::load('data/mushaf/warsh.json');
$m->ayah(2, 255)->to($w)->key();                    // "2:253-254"
$m->font()->family; $m->font()->path;
AyahMap::load('data/ayah-map.json')->convert(2, 255, 'warsh');
```

One mushaf uses about 20 MB of memory. `WordIndex` needs a few hundred MB: use it in a CLI or worker. The tests run with `memory_limit=1G`. PHP search still uses the old fold (see `search.md`).

## Swift

`lib/swift/Sources/QuranText/QuranText.swift`. Read, not run.

```swift
import QuranText
let m = try Mushaf.hafs()
m.ayah(2, 255).render(marks: .all, ayahMarks: true)     // marks: Set<MarkKind>; default []
m.juz(30)?.firstAyah?.key                                // juz/hizb/rubuAlHizb/thumn return optionals
let w = try Mushaf.load(url)                             // also Mushaf(json:) and Mushaf(data:)
try AyahMap.load(url).convert(2, 255, to: "warsh")
// Font: register m.font.url with CTFontManagerRegisterFontsForURL, then Font.custom(m.font.family, size: 28)
```

`MarkKind` cases: `waqf, division, sajdah, sah, sajdahLine, raisedDot`. Errors: `Mushaf.Error.notAMushafFile`, `.badField`. Search uses the old fold.

## Dart / Flutter

`lib/dart/lib/quran_text.dart`. Read, not run.

```dart
final m = await Mushaf.hafs(read: rootBundle.loadString);    // Flutter; `await Mushaf.hafs()` on the Dart VM
m.ayah(2, 255).render(marks: true, ayahMarks: true);          // marks: true or a Set<MarkKind>
TextStyle(fontFamily: m.font.family, package: 'quran_text');  // font declared in the package's pubspec
Mushaf.fromJson(jsonString);
AyahMap.fromJson(json).convert(2, 255, 'warsh');
```

Search uses the old fold.

## Kotlin / JVM / Android

`lib/kotlin/src/main/kotlin/ws/quran/qurantext/QuranText.kt`, package `ws.quran.qurantext`. Read, not run.

```kotlin
val m = Mushaf.hafs()
m.ayah(2, 255).render(marks = MarkKind.all, ayahMarks = true)
Mushaf.load(File("data/mushaf/warsh.json")); Mushaf.fromJson(text)
AyahMap.load(File("data/ayah-map.json")).convert(2, 255, "warsh")
m.font.open()   // InputStream of the bundled ttf; copy it to a file for Typeface.createFromFile
```

Search uses the old fold.

## Tests and CI

`.github/workflows/ci.yml` runs the build, the pipeline tests, the library tests (Python, node, PHP, gradle, swift; Dart unverified), the conformance display test and the service tests. `deploy.yml` deploys `service/` to text.quran.ws on every push to main.
