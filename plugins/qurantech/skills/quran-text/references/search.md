# quran-text search and the search fold

Spec: `docs/SEARCH-FOLD.md`. Its header says "Status: proposed", but the fold is implemented in JS and Python. Conformance vectors: `conformance/search-fold.json`, shared with `quran-svg-elements` and `quran-engine`, tested by `conformance/search-fold.test.mjs` and `search_fold_test.py`. Checked 2026-12-06 at `origin/main`.

## Functions (JS and Python)

| Python | JS | what it does |
|---|---|---|
| `search_key(t)` | `searchKey(t)` | NFC, drop Unicode categories Mn, Me, Lm, Sk, So, Cf, collapse whitespace. Folds no letters. Feed it the imlai spelling, never the Uthmani. |
| `match_fold(t)` | `matchFold(t)` | Applied to both sides. NFKC, drop the same categories, then map: alif wasla and hamzated alifs (U+0671, U+0623, U+0625, U+0622) to U+0627; U+0649 and U+0626 to U+064A; U+0624 to U+0648; U+0629 to U+0647; Arabic-Indic and Extended Arabic-Indic digits to ASCII. Keeps U+0621. |
| `loose_key(t)` | `looseKey(t)` | `match_fold`, then drop U+0627 and U+0621. Used only when the strict pass finds nothing; results are flagged `loose = true`. |
| `search_variants(t)` | `searchVariants(t)` | Up to 6 keys: U+0670 kept or mapped to U+0627, times U+0621 kept, dropped or mapped to U+064A. `WordIndex.search` uses it because the word index has no imlai. Recall 97.83% against Hafs imlai. |

Python also keeps `fold` as a deprecated alias of `match_fold`.

## `Mushaf.search`

- Matches on `match_fold(rasm_imlai[i] or words[i])`, so the query must be whole words in sequence.
- Returns spans. JS: `m.search(text, { loose = true })`. Python: `m.search(text, loose=True)`. Loose hits carry `Span.loose`.
- Measured on Hafs (main): `search("الرحمن")` returns 45. The spelling with an explicit long alif also returns 45, all loose.

## `WordIndex.search`

Keys on `rasm_uthmani` variants, not on each riwayah's own form. Returns `IndexedWord` records.

## Gaps

**PHP, Dart, Swift and Kotlin still use the old `fold()`.** It maps U+0670 and the Extended-B alifs U+0870 to U+0882 to U+0627, maps U+06D2, U+06D1 and U+0649 to U+064A, and strips marks by codepoint range. Measured in PHP on main: `search("الرحمن")` returns 0 on Hafs, the long-alif spelling returns 45. Dart, Kotlin and Swift have the same regexes in source (`_foldAlef`, `FOLD_ALEF`, `foldAlef`); not run.

**Search outside Hafs is weak in every language.** Only Hafs has `rasm_imlai`, so other riwayat fold the Uthmani text. Warsh writes hamzat al-wasl as U+0874 plus U+06EC, which the fold does not map to U+0627. Measured in Python on main:

| query | Warsh | Hafs |
|---|---|---|
| `الرحمن` | 0 | 45 |
| `قال` | 414 | 416 |

Other measured queries show the same pattern: a two-word query starting with the definite article returns 0 in Warsh and 21 in Hafs.

Workarounds:
- Search Hafs, then map hits to the target riwayah with `Ayah.to()` or `AyahMap`.
- In PHP, Dart, Swift or Kotlin, fold the query and the text yourself with the rules in `docs/SEARCH-FOLD.md` and test against `conformance/search-fold.json`.
- Do not search the raw Uthmani text with plain string matching.

## Normalisation rules for comparison

Display text stays as stored (`normalization.applied = "none"`). To compare with another dataset, NFC-normalise copies of both sides. To record character offsets, compose without reordering (`docs/known-issues.md` §5c).
