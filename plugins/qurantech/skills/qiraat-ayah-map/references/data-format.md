# qiraat-ayah-map data format

Checked 2026-12-06 against repo `main` @ `a9b4d34` and the npm tarball `@quran.ws/qiraat-ayah-map@0.1.0`. All keys are strings (`"2"`, `"255"`). Every file mixes `_`-prefixed metadata with `surahs` at the same level: `Object.keys(file)` gives `["_version","_description","_source","_target","surahs"]`. No JSON Schema and no type definitions exist (issue #13).

## Forward: `kufi-to-<system>.json`

Path: `dist/mappings/by-counting-system/kufi-to-{madani-first,madani-last,makki,basri,dimashqi}.json`.

Per surah: `surahs[S] = { hafs_ayah_count, target_ayah_count, ayahs: { [kufiAyah]: entry } }`.

| Entry | Meaning |
|---|---|
| `{target_ayah: n, status: "mapped"}` | One to one. |
| `{target_ayah: n, status: "merged", merges_with_next: true}` | This Kufi ayah and the next form one target ayah. |
| `{target_ayah: n, status: "split", splits_into: [n, n+1]}` | One Kufi ayah becomes two target ayahs. |

`merges_with_next` is independent of `status`. 398 forward entries carry it; 16 are `split`, at 9 distinct Kufi refs: 2:219, 7:29, 10:22, 11:82, 20:88, 53:29, 65:2, 71:23, 72:22. Example: `kufi-to-madani-last` 11:82 = `{target_ayah: 81, status: "split", splits_into: [81, 82], merges_with_next: true}`.

Verified examples (`kufi-to-madani-last` unless noted):

| Kufi ref | Entry |
|---|---|
| 1:1 | `{target_ayah: 1, status: "merged", merges_with_next: true}` |
| 1:7 | `status: "split"`, `splits_into: [6, 7]` |
| 2:255 | `{target_ayah: 253, status: "split", splits_into: [253, 254]}` |
| 7:206 | 205 in `basri` and `dimashqi`; 206 in `madani-last`, `makki`, `madani-first` |

## Reverse: `<system>-to-kufi.json`

Per surah: `{ source_ayah_count, hafs_ayah_count, ayahs: { [targetAyah]: entry } }`.

| Entry | Meaning |
|---|---|
| `{hafs_ayah: n, status: "mapped"}` | Maps to one Kufi ayah. |
| `{hafs_ayah: n, hafs_ayahs: [n, n+1], status: "covers_multiple"}` | The target ayah covers merged Kufi ayahs. |

Splits are not flagged in reverse. madani-last 1:6 and 1:7 both give `{hafs_ayah: 7, status: "mapped"}`. madani-last-to-kufi 1:1 = `{hafs_ayah: 1, hafs_ayahs: [1, 2], status: "covers_multiple"}`.

## Helper you write yourself

The package has no functions. A minimal pair:

```js
const toTarget = e => e.status === "split" ? e.splits_into : [e.target_ayah];
const toKufi   = e => e.status === "covers_multiple" ? e.hafs_ayahs : [e.hafs_ayah];
// A merged forward entry: also check e.merges_with_next for the following Kufi ayah.
```

## By rawi: `dist/mappings/by-rawi/`

24 files: `hafs-to-<rawi>.json` and `<rawi>-to-hafs.json` for bazzi, qunbul (makki); duri, susi, rawh, ruways (basri); hisham, ibn-dhakwan (dimashqi); ibn-jammaz, ibn-wardan (madani-first); qalun, warsh (madani-last). Same shape as the by-system files, plus `_rawi` and `_qiraa`. They follow the attributed system; `hafs-to-duri.json` and `hafs-to-susi.json` are Kufi to Basri (`_source`/`_target` checked).

## Rawi metadata: `dist/rawis/<rawi>.json`

20 files, including the Kufi rawis. Fields:

- `_rawi`, `_qiraa`
- `_counting_system_associated_with_qari`, `_counting_system_printed`, `_printed_edition`, `_differs_from_association`
- `_mushaf_id`: a Quranpedia mushaf id (hafs 1, warsh 4, duri 6, susi 10). Its meaning beyond `test:api` is not verified.
- `_mapping_file_associated_with_qari`, `_mapping_file_printed`
- Deprecated aliases `_counting_system` and `_mapping_file`, explained under `_deprecated`.
- Kufi rawis have `null` mapping files and a `_note`.

## Per-surah counts: `dist/surah-counts/<system>.json`

Six files including `kufi.json`: `{_version, _description, _counting_system, _total_ayahs, surahs: {"1": 7, ...}}`.

## Other `dist/` files

| File | Content |
|---|---|
| `differences.json` | Word-level view from the primitives: `differences[] {counting_system, items[] {surah, hafs_ayah, word, type: "merge"\|"split"}}`. |
| `boundary-events.json` | Count-based, derived from the mappings: items `{surah, hafs_ayah, type, count}`. Marked authoritative. |
| `differences-reconciliation.json` | Merge and split counts per system against Kufi; all `is_exact_match: true`. |
| `classical-count-attestations.json` | Classical totals per system with roles primary, alternative, conflicting. |
| `site-data.json` | Explorer data: systems, surahs, distance matrix, review queue, drifts, rows, attestations, source frontiers, summary. Committed to git. |
| `mushaf/surah-NNN.json` | `{_version, surah, kufi_ayah_count, ayahs[] {ayah, plain_text, plain_tokens, uthmani_text, uthmani_tokens, uthmani_prefix}, boundary_positions}`. Holds Quranic text from `sources/mushaf-text/`. Committed to git. |
| `README.md` | Notes on dist. |

`dist/review/` is not in the npm package.

## Source data: `data/` (CC BY 4.0)

| File | Content |
|---|---|
| `counting-systems.json` | Per system: `id`, `name_en`, `name_ar`, `total_ayahs`, `is_reference`, `used_by_qiraat`. |
| `qiraat.json` | `{qari: {name_ar, name_en, counting_system_associated_with_qari, rawis: {slug: {name_ar, name_en}}}}`. |
| `printed-editions.json` | `_model`, `_worked_example`, `_fields`, `_measured_by`, `editions[]`. |
| `book-boundary-primitives.json` | `{_version, _description, _reference_system: "kufi", _counting_system_order, surahs: {S: {kufiAyah: {end?: {word, counted_by[]}, internal?: [{word, counted_by[]}]}}}}`. |
| `book-boundary-evidence.json` | Evidence and review state per point. |
| `classical-count-attestations.json` | Curated classical totals. |

Boundary primitives:

- `end`: a disputed boundary at the end of that Kufi ayah.
- `internal`: a disputed boundary inside it, after `word`.
- `counted_by`: the systems that count that point as an ayah end. Undisputed Kufi ends are implicit.
- Example: 1:1 `end` counted by `[makki, kufi]`; 1:7 `internal` counted by `[madani-first, madani-last, basri, dimashqi]`.
- `_counting_system_order` = `["madani-first","madani-last","makki","basri","dimashqi","kufi"]`.
- `word` is anchor text, not a join key.

Evidence statuses: `uncited` → `secondary_only` or `primary_cited` → `primary_cited_and_reviewed`, plus `disputed` and `unresolved`. Current summary of the 246 points (134 `end`, 112 `internal`): 131 uncited, 56 secondary_only, 57 primary_cited, 0 primary_cited_and_reviewed, 2 disputed, 0 unresolved.

## Build and contribute

- `npm run generate`: 15-step pipeline from `data/` to `dist/` (`prepack` runs it).
- `npm test`: `tests/validate.mjs` (structure, consistency, a public-terminology guardrail).
- `npm run test:api`: `tests/validate-against-api.mjs` against `https://api.quranpedia.net/v1`.
- Contribution types (`CONTRIBUTING.md`): scholarly boundary correction (edit primitives and evidence, regenerate, test, cite word, end or internal, systems, tier); mapping correction (generator logic); printed-edition measurement (report distances to all six systems); evidence or reviewer-state update.
