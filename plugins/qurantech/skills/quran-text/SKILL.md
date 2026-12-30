---
name: quran-text
description: Use when an app needs Quranic text as data - word arrays, ayah, surah, page, line, juz, hizb, rub al-hizb or thumn lookup - in Hafs or any of the seven riwayat (hafs, shubah, warsh, qalun, duri, susi, bazzi); maps words or ayahs across riwayat (word numbers, word-index, differences, ayah-map); re-attaches waqf, sajdah, division or Warsh sah marks; searches Arabic text (search fold, match_fold, loose_key); bundles KFGQPC Uthmanic fonts; asks for one printed mushaf by id (duri-kfgqpc-1443, hafs-kfgqpc-1405); or downloads text from text.quran.ws (/download, /compare, /map, /files, /version). Covers Quran.ws quran-text: packages @quran.ws/text (npm), quran-text (PyPI), quran-ws/quran-text (Composer), quran-text-swift (SwiftPM), quran_text (pub.dev), ws.quran:quran-text (Maven), the JSON, CSV and SQLite files, and the registry lag behind main.
---

# quran-text

quran-text (`quran-ws/quran-text`) is the Quran as word arrays in seven printed riwayat, built from KFGQPC packages. All seven share one word numbering (1 to 77,434), so a word in one riwayah links to the same word in the others. The repo has the dataset (`data/`), six client libraries (`lib/`: JS, Python, PHP, Swift, Dart, Kotlin), a download service at https://text.quran.ws, a build pipeline, JSON schemas, and its own agent skill at `skills/quran-text/SKILL.md`. That skill covers the core model only; this skill covers the full project. Maturity: the README says "Data, Beta". The registries hold `0.1.0` (npm `0.1.1`); `main` is far ahead. Data formats `quran-mushaf 1.0` (by riwayah) and `1.1` (by printed mushaf). Checked 2026-12-31 on `main`.

Follow the `qurantech` skill's adab rules.

Hafs is the default. Do not offer the other six riwayat unless the user asks for them.

## Pick this or a sibling

- Text, words, ayah/page/line/juz/hizb lookup, cross-riwayah word links: this skill.
- Page images or vector mushaf pages: `quran-svg`, `quran-png`, `quran-svg-elements`.
- A rendering and interaction engine: `quran-engine`.
- Tajwid colouring: `quran-tajweed` (quran-text has no tajwid layer).
- Ayah-number conversion for counting systems or qiraat that quran-text does not ship: `qiraat-ayah-map`. quran-text's own `data/ayah-map.json` covers only its seven editions.
- Fonts and other static files: `quran-assets`.
- Audio: `mp3quran`.

## Get it

| route | how | version |
|---|---|---|
| JS/TS (ESM, Node 18+) | `npm i @quran.ws/text` | 0.1.1 |
| Python 3.9+ | `pip install quran-text`, then `import quran_text` | 0.1.0 |
| PHP 8.1+ | `composer require quran-ws/quran-text` (namespace `QuranText\`, needs ext-json, ext-mbstring) | 0.1.0, from mirror `quran-ws/quran-text-php` |
| Swift | `.package(url: "https://github.com/quran-ws/quran-text-swift.git", from: "0.1.0")` | 0.1.0 mirror tag |
| Dart/Flutter | `quran_text` on pub.dev (SDK ^3.0.0) | 0.1.0 |
| Kotlin/JVM/Android | Maven Central `ws.quran:quran-text:0.1.0` (JVM 17, depends on `org.json:json:20240303`) | 0.1.0 |
| CDN | `https://cdn.quran.ws/text/v1.0.0/mushafs/<id>.json`, with `texts/`, `layers/`, `fonts/` and `manifest.json` (every mushaf and file, with SHA-256). The folder never changes; `text/latest.json` names the current version | 1.0.0 |
| Raw files | `data/` in the repo (git tag `v1.0.0` or `main`) | 1.0.0, main |
| Service | `https://text.quran.ws/files/<path>`, e.g. `/files/mushaf/hafs.json`; `/download?...` for custom exports | main |

Every package bundles only `hafs.json` and `UthmanicHafs-v-3.0.ttf`. Load the other riwayat from `data/mushaf/<key>.json` (or the service) and take the font from `data/fonts/`.

**The packages lag main.** npm 0.1.1 has the hizb, rub al-hizb and thumn API and layers, the `sah` mark and a working `checkForUpdate()`, but not the printed mushafs or the corrected juz starts. The other five registries have 0.1.0, which predates the hizb, rub al-hizb and thumn layers, the `sah` mark, font-glyphs and the Duri search-fold fix. The README and lib READMEs document main, so `m.hizb(60)` fails on an installed 0.1.0 package. To get these features now, vendor `lib/<lang>/` plus `data/` from `main`. The PHP and Swift mirrors are also at 0.1.0. Install commands and API per language: [references/libraries.md](references/libraries.md).

## Features

All examples are Python on main. The other languages use the same model in camelCase. See [references/libraries.md](references/libraries.md).

**Seven riwayat.** Keys `hafs shubah warsh qalun duri susi bazzi`. Each has 604 pages and 8,820 lines. Ayah counts: hafs and shubah 6,236; warsh and qalun 6,214; duri 6,217; susi 6,218; bazzi 6,220. Not covered: Qunbul, Hisham, Ibn Dhakwan, Hamzah, al-Kisai and the three that complete the ten (draft PR #57 would add the other thirteen as a weaker tier). Counts and systems per riwayah: [references/data-format.md](references/data-format.md).

```python
from quran_text import Mushaf
m = Mushaf.hafs()
w = Mushaf.load("data/mushaf/warsh.json")   # finds its font in ../fonts/
```

**Printed mushafs by id.** The files above are by riwayah: one text each. Nine printed mushafs also have a ready file, `data/mushafs/<id>.json`, with the pages, lines and waqf signs of that print over the text of its riwayah. Ayah ends and divisions are read from the print or taken from the package, as `layer_status` says. Use the id when the app shows one print. The same ids name the mushaf in the other Quran.ws projects; a release made before 2026-12-31 can still have an older name, such as `hafs-kfqc-1441` or `douri-kfqc-1443`.

| id | ayat | pages |
|---|---|---|
| `hafs-kfgqpc-1405`, `hafs-kfgqpc-1441` | 6,236 | 604 |
| `shubah-kfgqpc-1443` | 6,236 | 604 |
| `warsh-kfgqpc-1442`, `qalun-kfgqpc-1443` | 6,214 | 604 |
| `duri-kfgqpc-1429` | 6,218 | 521 |
| `duri-kfgqpc-1436` | 6,217 | 604 |
| `duri-kfgqpc-1443` | 6,218 | 604 |
| `susi-kfgqpc-1437` | 6,217 | 604 |

They load like any other mushaf: `Mushaf.load("data/mushafs/duri-kfgqpc-1443.json")`. `data/mushafs.json` lists every id; `status: no_data` means the id is only named so far. `layer_status` says for each layer if it was read from the print (`print`) or taken from the package (`package`). `font` draws the text. `print_font`, where present, draws the signs as that print does (Hafs 1405 only: the KFGQPC Hafs font with five signs changed).

**Structural lookup.** `surah(n)`, `ayah(s, n)`, `page(n)`, `line(page, n)`, `juz(n)`, `hizb(n)`, `rubu_al_hizb(n)`, `thumn(n)`, `word(s, a, i)`, `span(start, end)`. Each returns a span with `words`, `text`, `ayahs`, `first_ayah`, `last_ayah`, `page`, `juz`. Position lookups: `word_at`, `ayah_at`, `page_at`, `line_at`, `juz_at`, `hizb_at`, `rubu_al_hizb_at`, `thumn_at`.

```python
a = m.ayah(2, 255); a.key, a.page, a.juz, a.line   # '2:255', Page(42), Juz(3), Line(page 42, line 8)
m.juz(30).first_ayah.key, m.hizb(60).first_ayah.key  # '78:1', '87:1'
```

**Layers present per riwayah.** Juz (30) and hizb (60) in all but Bazzi. Subdivision: hafs and shubah have `rubu_al_hizb` (240); warsh, qalun, duri and susi have `thumn` (480). Bazzi has no juz, hizb, rub or thumn. Check with `m.has(layer)`. A missing layer raises (`KeyError` in Python, with the reason from the file).

```python
w.rubu_al_hizb(1)    # KeyError: 'Warsh has no rubu_al_hizb layer: ...'
```

**Render with marks.** `words` carries no marks. `render()` re-attaches them. Kinds: `waqf`, `division` (U+06DE, written before the word), `sajdah`, `sajdah_line`, `sah` (Warsh only), `raised_dot` (reserved). `Span.render` defaults to no marks. `Word.render` defaults to all marks. `ayah_marks=True` adds the ayah-end sign and number. `lines=True` inserts `\n` at the line breaks.

```python
a.render(marks=True, ayah_marks=True)      # text, then ' ۝٢٥٥'
m.ayah(2, 255).render(marks=["waqf"])      # only stop signs
len(m.sajdat()), len(m.division_marks())  # 15, 199
```

**Cross-riwayah mapping.** Ayah numbers are per edition. `Ayah.to(other)` returns an `AyahMatch` with relation `same | merged | split | shifted | unnumbered | missing`. `Word.to(other)` follows the shared word number. `AyahMap` does the same from `data/ayah-map.json` without loading both mushafs.

```python
from quran_text import AyahMap
a.to(w)                                                   # AyahMatch(2:253-254, split)
m.word(2, 255, 3).to(w)                                   # the same word in Warsh
AyahMap.load("data/ayah-map.json").convert(2, 255, "warsh").key   # '2:253-254'
```

**Word identity.** Each word has a shared `number`. `m.number_at(pos)`, `m.word_by_number(n)`, `m.numbering_total`, `m.missing_numbers`. `WordIndex` (from the 50.6 MB `data/word-index.json`) gives every number its spelling in each riwayah (`forms`), Hafs coordinates, and a `status` (`identical`, `diacritic_variant`, `dotting_variant`, `alif_variant`, `rasm_variant`, `word_boundary`, `partial`). `WordIndex.find(s, a, i)` uses Hafs coordinates. `differing()` returns words with `groups`. `data/differences.json` lists the 277 non-notation differences.

```python
from quran_text import WordIndex
wi = WordIndex.load("data/word-index.json")
r = wi.find(2, 255, 3); r.status, r.form("warsh")
```

**Imlai spelling.** `rasm_imlai` runs parallel to `words` in Hafs only (76 null entries). `m.word(1, 4, 1).rasm_imlai`.

**Search.** `Mushaf.search(text)` matches whole words in sequence after the search fold, and falls back to a loose pass flagged `loose`. `WordIndex.search(text)` searches the word index. Helpers: `search_key`, `match_fold`, `loose_key`, `search_variants`. The current fold is in JS and Python only, and search outside Hafs is weak. Details and measured gaps: [references/search.md](references/search.md).

```python
len(m.search("الرحمن"))   # 45
```

**Fonts.** Each file names its KFGQPC font in `font` (`family`, `file`, `sha256`, `publisher`). The fonts are required: Warsh, Qalun and Susi use Arabic Extended-B (U+0870 to U+0882) and open tanwin (U+08F0 to U+08F2), which most fonts cannot draw. JS has `m.fontFace(url?)` for an `@font-face` rule. Python `m.font.path` is the bundled file. `data/font-glyphs/<key>.json` lists the glyphs each font substitutes.

**Update check (JS only).** `await m.checkForUpdate(url?, timeoutMs = 5000)` returns `{edition, upToDate, localSource, latestSource, dataset, downloadUrl}` or null. It never rejects. On main it compares build dates, adds `localDataset` and works for printed mushafs too. In the npm package it compares only the source package.

**Download service.** https://text.quran.ws serves main: custom exports in txt, json, csv, xml, sql and md, per-ayah comparison across the seven, ayah and word mapping, raw files with SHA-256, and `/version`. See [references/service.md](references/service.md).

```sh
curl 'https://text.quran.ws/download?edition=hafs&ayah=1:1-1:3&markers=sign'
```

There is no consumer CLI. `pipeline/build.py` (Python 3.11+) rebuilds `data/` for maintainers.

## Data formats

Read `data/catalog.json` first. The normative files are `data/mushaf/<key>.json` (format `quran-mushaf 1.0`), `data/mushafs.json`, `data/texts/` and `data/layers/` (format 1.0), and `data/word-index.json` / `.csv`. `data/mushafs/<id>.json` (format `quran-mushaf 1.1`) joins a text and its layers. Views: `<key>.nested.json.gz`, `<key>.csv.gz`, `quran.sqlite.gz`. The views have no hizb, rub or thumn column. Other files: `differences`, `ayah-map`, `counting`, `font-glyphs`, `fonts/*.ttf`, `print-fonts/*.ttf`, `print/`, `manifest.json` (SHA-256 of everything), `reports/`. Schemas in `schema/`; spec in `docs/format.md`.

The model: a mushaf is the array `words[]`. Every `*_starts` array holds 0-based positions into it. Unit k is `words[starts[k] : starts[k+1]]`. Positions (per file) and numbers (shared, 1-based) are never mixed.

Full layout, fields, mark rules, views and counts: [references/data-format.md](references/data-format.md).

## Licence

- CC BY 4.0 covers every directory: `.github/ conformance/ data/ docs/ lib/ pipeline/ schema/ service/ skills/ sources/`. The libraries are CC BY 4.0 too, not MIT, because they bundle the data. Manifests declare `CC-BY-4.0`. GitHub shows `NOASSERTION`.
- Attribution is waived for use inside a product (app, site, API, bot, tool, research, ML training or indexing). It is required when you republish the data as data (mirrors, dumps, export endpoints, vendored repos): `quran-text by quran-ws — https://github.com/quran-ws/quran-text — CC BY 4.0`, and mark any changes.
- Not licensed by Quran.ws: `sources/kfgqpc/*.zip` and `data/fonts/*.ttf` are KFGQPC material under KFGQPC's usage-rights statement (in `LICENSE`). It allows free personal, commercial, governmental, web and software use. Only the Complex may print mushafs inside Saudi Arabia, and mushafs may not be imported there for commercial sale.
- `sources/counting/book-boundary-primitives.json` and `counting-systems.json` are MIT, copied from `quranpedia/qiraat-ayah-map`.
- Contacts: `corrections@quran.ws`, `legal@quran.ws`.

## Gotchas

1. **The registry packages lag main** (see Get it). Only npm 0.1.1 has the hizb, rub and thumn API and data.
2. **`checkForUpdate` tells builds apart by date.** Two builds of one day look the same. For an exact check, compare the SHA-256 of the file with `file_sha256` in `/version`.
3. **Ayah numbers are per edition.** `warsh.ayah(2, 255)` is not the Hafs 2:255; that ayah is Warsh 2:253-254. Store `{surah, ayah, riwayah}` and convert with `Ayah.to()` or `AyahMap`.
4. **Joining `words` with spaces is not the printed text.** Marks are separate. The division sign goes before its word, followed by a space. Getting this wrong changes 199 ayat in Hafs. Use `render()`.
5. **Warsh has no `waqf` marks.** Its 9,946 word-final U+08CC signs are kind `sah`. Qalun's 9,947 are U+06D6 `waqf`. `render(marks=["waqf"])` shows no stop signs in Warsh.
6. **Display text only from `words[]` or `WordIndex` `forms[key]`.** `rasm_uthmani`, `rasm`, `pointed` and `plain` are matching keys. `rasm_uthmani` is Hafs's spelling where Hafs writes the word apart.
7. **Do not normalise display text.** `normalization.applied` is `"none"`: kashida and invisible controls are kept, and the text is not NFC. NFC produces U+0622, which the Hafs and Shubah fonts lack; Safari on iOS then breaks the joining. NFC-normalise copies only, for comparison.
8. **Search gaps.** PHP, Dart, Swift and Kotlin still use the old fold: `search("الرحمن")` returns 0 on Hafs (verified in PHP). Non-Hafs search misses many words even in JS and Python. See [references/search.md](references/search.md).
9. **Lines come from a print in five riwayat.** `line_starts` follows Hafs 1441, Shubah 1443, Warsh 1442, Qalun 1443 and Duri 1436 (`layers.derived.line.print`). In the Susi and Bazzi riwayah files the lines are reconstructed: Susi lists 24 disagreements, and Bazzi is not checked. For Susi lines as printed, use `susi-kfgqpc-1437`.
10. **Juz starts follow the print on `main`.** Older copies, and the registry packages, take them from the v2 CSV, which differs from the print for juz 4 and 11 in Hafs, 20 and 22 in Qalun, and 11 and 26 in Duri and Susi.
11. **Bazzi** has no juz, hizb, rub or thumn. The service rejects `juz` and `hizb` scopes for it.
12. **Swift returns `nil`** for juz, hizb, rubuAlHizb and thumn when the layer is absent; other languages throw.
13. **Word numbers are stable across rebuilds, not across KFGQPC releases.** For long-lived joins, use the word-index `key` or Hafs coordinates.
14. **Duri comes from the 2022 V20 package**, with older notation (U+0657/U+065E open tanwin). Its ayat are those of the 1436 print. The 1429 and 1443 prints also end an ayah after the word نذير in 67:9, so an ayah number after it in surah 67 is one higher there.
15. **Size.** `word-index.json` is 50.6 MB. Avoid it on phones. In PHP, one mushaf uses about 20 MB and `WordIndex` a few hundred MB: run it in a CLI or worker.
16. **JS `.d.ts` is incomplete.** It omits `searchKey`, `matchFold`, `looseKey`, `searchVariants`, the `{loose}` option and `Span.loose`.
17. **Stale docs.** `CHANGELOG.md` says no tagged release (v0.1.0 exists). `docs/launch.md` says the repo is private. `docs/files.md` status counts and the Hafs line score in `docs/format.md` are outdated.
18. **Verification is internal.** The project asks for review by someone qualified in qiraat against printed mushafs before any use where textual correctness matters.

Open issues and pull requests: https://github.com/quran-ws/quran-text/issues and `/pulls`. Draft PR #57 would add the other riwayat of the ten qiraat as a weaker tier.
