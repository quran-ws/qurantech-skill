# quran-tajweed annotations, editions and digests

Checked 2026-12-06 against `origin/main` @ `b8e45f4` and npm 0.1.0 / release v0.4.3.

## Annotations file

Path: `packages/annotations/uthmani-hafs.json`. Published as `@quran.ws/tajwid-annotations`. Type `Annotations` in `packages/core/src/annotations.ts`.

```json
{ "corpusVersion": "0.4.2", "riwayah": "hafs-an-asim",
  "edition": { "id": "uthmani-hafs", "sha256": "b5d29736bb3ef49d9d331c4e60a59d83fe899b921e9e8dc35911bd4a18ce55f3", "ayahCount": 6236 },
  "ruleIds": ["tafkheem-rank-1-jazari.1", "..."],
  "spans": { "1:1": [[8,10,52],[17,18,22],[22,25,129,24,25]] } }
```

- A packed span is `[start, end, ruleIndex]` or `[start, end, ruleIndex, focusStart, focusEnd]`. `ruleIndex` indexes `ruleIds`.
- The 5-element form exists on `main` only. npm and the releases have 3-element spans only.
- `start`/`end` are half-open Unicode code-point offsets (not UTF-16 units, not bytes) into the edition's ayah string. In JS, slice `[...text]`. All Quranic text is in the BMP, so JS string indices give the same numbers. In Python, index the `str` directly.
- **Focus** marks the letters the ruling is about. Colour the focus, not the whole match.
  - idgham and izhar: both letters.
  - ikhfa and iqlab: only the noon, tanween or meem.
  - tanween rulings start at the tanween mark (`focusStartsAt: "tanween"`).
- Ayahs with no spans are omitted. Only `20:1` is missing. Treat a missing key as "no spans".
- The file contains no Quranic text.
- Real values: npm `spans['1:1']` = `[[8,10,52],[17,18,22],[22,25,129],[30,31,22],[33,36,131]]`, where `ruleIds[52]` = `mutamathilain-idgham-kamil.23`. main `spans['1:1']` = `[[8,10,52],[17,18,22],[22,25,129,24,25],[30,31,22],[33,38,166,35,36],[33,36,131,35,36]]`. Indices differ between versions; always resolve through the file's own `ruleIds`.

## Counts

| | main | npm 0.1.0 / v0.4.3 |
|---|---|---|
| spans | 153,809 (90,377 with focus) | 147,255 (no focus) |
| `ruleIds` (enabled rules) | 168 | 164 |
| rules that produce at least one span | 132 | 127 |
| ayahs with spans | 6,235 of 6,236 | same |

Older releases: v0.4.0 145,105 spans; v0.3.0 144,683; v0.2.0 149,223. v0.4.3 data is byte-identical to v0.4.2; only the playground changed. v0.2.0–v0.4.0 have no `SHA256SUMS.txt`.

## Release assets (v0.4.3)

| Asset | Content |
|---|---|
| `tajweed-annotations-uthmani-hafs-v0.4.3.json` | 147,255 spans, 164 rule ids |
| `tajweed-rules-v0.4.3.json` | corpus 0.4.2 |
| `tajweed-rules.schema.json` | schema |
| `tajweed-playground.html` | offline single file |
| `SHA256SUMS.txt` | `shasum -a 256 -c SHA256SUMS.txt` |

## Editions (`editions/`)

Format: `{id, riwayah, script, source, ayahs: {"s:a": text}}`. Editions are in no npm package and no release asset. Take them from the repo.

| | `uthmani-hafs.json` | `hafs-quran-text.json` |
|---|---|---|
| digest | `b5d29736bb3ef49d9d331c4e60a59d83fe899b921e9e8dc35911bd4a18ce55f3` | `9e8f389fd43a2b5d159d080c2153cc1b67373663a560bc4fc294267b852d4d88` |
| role | All published annotations are measured against this one. | No published annotations yet. |
| provenance | Exported from tajweed.quranpedia.net, `"verified": false`, "not the KFGQPC text". LICENSE does not assert its source. | `quran-text` `data/mushaf/hafs.json` (dataset 2026-09-08), from KFGQPC `UthmanicHafs-v-3.0.zip`. Built by `pnpm import:quran-text` (from `https://text.quran.ws`, or `--from ../quran-text`). |
| licence | CC BY 4.0 (directory rule) | KFGQPC usage terms, reproduced in LICENSE |

Stale figures in the repo: `docs/text-source.md` gives the hafs-quran-text digest as `a347fc57…`; the file on main gives the value above. The uthmani-hafs `source.not` string and LICENSE say 345 of 6,236 ayahs are byte-identical to KFGQPC Hafs; the committed report says 2,715. `docs/editions.md` says `compare-editions.ts` and `docs/text-source.md` do not exist; both now exist.

Distance between the two (`reports/hafs-quran-text-vs-uthmani-hafs.json`, from `pnpm edition:diff`):

- 2,715 ayahs byte-identical; 6,232 reconciled by encoding classes (mainly positional tanween U+0657/065E/0656 against open tanween U+08F0–08F2).
- 4 ayahs differ: 11:41 (U+06EA vs U+065C), 27:20 and 36:22 (word division), 52:37 (small seen above vs below, unresolved).
- Normalised forms agree on 6,233 ayahs; the exceptions are 27:20, 35:43 and 36:22.
- Span totals: 153,809 vs 153,811. Only `madd-muttasil.3` differs (+1).

## Digest algorithm

Source: `packages/core/src/edition.ts`, `python/tajweed/__init__.py`.

- SHA-256 over UTF-8 of `ref + "\u0000" + text` per ayah, records joined by `"\u0001"`.
- Refs sorted in mushaf order (numeric surah, then numeric ayah).
- It hashes content, not the file bytes, so JSON formatting does not matter.
- TS: `await editionDigest(edition)`; `await assertEdition(edition, sha)` throws `EditionMismatchError {expected, actual, editionId}`.
- Python: `edition_digest(ayahs)`; `Annotations.verify(ayahs)` raises `EditionMismatch`.
- Python's digest of `editions/uthmani-hafs.json` equals the annotations' `edition.sha256` (verified).

## Using your own text

If the digests differ, do not use the precomputed offsets. Either:

- `pnpm edition:check <file>`: reports the characters the normaliser depends on and compares per-rule counts with the frozen baseline. It checks shape, not rulings.
- `pnpm annotate <edition.json> [out.json]`: writes a new annotation set that carries your digest.

`pnpm make-edition <in.json> <out.json> [--id] [--riwayah]` converts these shapes into an edition: a flat `{"1:1": …}` map; `[{surah, ayah, text}]`; `[{chapter, verse, text}]`; nested `{"1": {"1": …}}`. Other riwayat are refused (issue #5).

Never NFC-normalise the text. Precomposed U+0622 and the sequence U+0627 U+0653 give different offsets.
