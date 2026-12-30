# quran-text data formats

Checked 2026-12-31 on `main`. Normative spec: `docs/format.md`. File list: `docs/files.md`. Schemas: `schema/`, one per format, with `mushaf-1.1.json` for the printed mushafs.

## Files in `data/`

| file | size | format id | normative |
|---|---|---|---|
| `catalog.json` | 45 KB | quran-catalog | read this first |
| `mushaf/<key>.json` x7 | 2.0-3.1 MB | quran-mushaf 1.0 | yes |
| `mushaf/<key>.nested.json.gz` x7 | 1.3-1.75 MB | view | |
| `mushaf/<key>.csv.gz` x7 | about 1.0-1.3 MB | view | |
| `mushafs.json` | | list of the printed mushafs by id, with counts, fonts, `layer_status` and SHA-256 | read this for one print |
| `texts/<key>.json` x7 | | quran-text 1.0: the words of a riwayah and their numbers | yes |
| `layers/<id>.json` x9 | | quran-mushaf-layers 1.0: ayat, pages, lines, signs and divisions of one print, by shared number | yes |
| `mushafs/<id>.json` x9 | 1.7-2.5 MB | quran-mushaf 1.1: text and layers joined; a 1.0 reader that ignores unknown fields reads it | no: made from `texts/` and `layers/` |
| `print/hafs-1405.json`, `print/hafs-1441.json` | | quran-print-layers 1.0: pages, lines and waqf signs read from two Hafs prints | yes |
| `print-fonts/*.ttf` | | fonts that draw the signs of one print; now one, for Hafs 1405 | |
| `word-index.json` | 50.6 MB | quran-word-index | yes |
| `word-index.csv` | 18.7 MB | | yes |
| `differences.json` / `.csv` | 211 KB / 45 KB | quran-differences | |
| `ayah-map.json` / `.csv` | 2.3 MB / 516 KB | quran-ayah-map | |
| `counting.json` | 468 KB | quran-counting | |
| `quran.sqlite.gz` | 20.4 MB | sqlite | |
| `font-glyphs/<key>.json` x7 | 9-22 KB | quran-font-glyphs 1.0 | |
| `fonts/*.ttf` x7 | about 250-300 KB | KFGQPC TTFs, unmodified | |
| `manifest.json` | | SHA-256 of every source and data file; names the normative files | |
| `reports/` | | `COMPARISON.md`, `rasm-variants.md`, `compare.html` (self-contained side-by-side viewer), `agreement-matrix.csv`, `variants.csv` (11.8 MB), `resegmentation.csv` | |

Every file's `generated` date is the edition date of the dataset (`2026-12-31`), set by hand when changed data is published.

## Riwayat and counts

Keys: `hafs shubah warsh qalun duri susi bazzi`. Every riwayah has 604 pages and 8,820 lines, and `numbering.total = 77434`.

| key | qari | words (positions) | ayat | system printed | system associated with qari | basmalah 1:1 counted | juz | hizb | subdivision | rasm_imlai | lines from | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hafs | Asim | 77,432 | 6,236 | kufi | kufi | yes | 30 | 60 | rubu_al_hizb 240 | yes | Hafs 1441 | 4,517: waqf, division, sajdah, sajdah_line |
| shubah | Asim | 77,432 | 6,236 | kufi | kufi | yes | 30 | 60 | rubu_al_hizb 240 | no | Shubah 1443 | 4,512: same kinds |
| warsh | Nafi | 77,431 | 6,214 | madani-last | madani-last | no | 30 | 60 | thumn 480 | no | Warsh 1442 | 10,394: sah (9,946), division, sajdah. No waqf |
| qalun | Nafi | 77,431 | 6,214 | madani-last | madani-last | no | 30 | 60 | thumn 480 | no | Qalun 1443 | 10,396: waqf (9,947, all U+06D6), division, sajdah |
| duri | Abu Amr | 77,431 | 6,217 | madani-first | basri | no | 30 | 60 | thumn 480 | no | Duri 1436 | 4,789: waqf, division, sajdah, sajdah_line |
| susi | Abu Amr | 77,431 | 6,218 | madani-first | basri | no | 30 | 60 | thumn 480 | no | reconstructed | 4,829 |
| bazzi | Ibn Kathir | 77,432 | 6,220 | makki | makki | yes | none | none | none | no | reconstructed, not checked | 4,512 |

- `counting.system_printed` (what the measured mushaf carries) and `counting.system_associated_with_qari` (the madhhab attributed to the qari) are separate fields. Never derive one from the other. `counting.measured_from` names the source release.
- Duri and Susi differ at 67:9: Duri does not count it, Susi does.
- Bazzi's `layers.absent` lists juz, hizb, rubu_al_hizb, thumn and rasm_imlai, each with a reason.

### Counting systems (`data/counting.json`)

Six systems, 246 disputed points.

| system | reference total | editions |
|---|---|---|
| kufi | 6236 | hafs, shubah |
| madani-last | 6214 | warsh, qalun |
| madani-first | 6217 | duri (6217), susi (6218) |
| makki | 6219 | bazzi (6220) |
| basri | 6204 | none |
| dimashqi | 6226 | none |

## Mushaf file `data/mushaf/<key>.json`

Top-level keys:

```
format, format_version, generated,
mushaf{key, name_en, name_ar, qiraah_en, qiraah_ar, word_count},
counting{...}, normalization{applied: "none", note},
provenance{text, layout, divisions},
font{family, file, package, member, sha256, publisher, note},
layers{present, absent, text, derived, notes},
words[], rasm_imlai[] | null,
numbering{total, missing, written_joined},
surah_starts, ayah_starts, page_starts, line_starts, juz_starts, hizb_starts,
rubu_al_hizb_starts | thumn_starts,
surahs[{number, name_ar, name_en, revelation, has_basmalah, ayah_count, first_ayah}],
marks[[position, typeIdx]], mark_types[{kind, side, sign}], mark_signs{sign: {cp, unicode_name}},
resegmentation[], line_disagreements[]
```

### Model

- A mushaf is the array `words[]`. Every `*_starts` array holds 0-based positions into it.
- Unit k = `words[starts[k] : starts[k+1] ?? len(words)]`.
- Ayah (s, n) starts at `ayah_starts[surahs[s-1].first_ayah + n - 1]`, using that edition's own count.
- Position (index into this file's `words`) and number (shared across riwayat, 1-based) are never mixed. Only the `numbering` block holds numbers.

```python
import json
d = json.load(open("data/mushaf/hafs.json", encoding="utf-8"))
def ayah_words(s, n):
    k = d["surahs"][s - 1]["first_ayah"] + n - 1
    st = d["ayah_starts"]
    end = st[k + 1] if k + 1 < len(st) else len(d["words"])
    return d["words"][st[k]:end]
```

### Basmalah

- In hafs, shubah and bazzi, the basmalah of al-Fatihah is ayah 1:1 and `ayah_starts[0] = 0`.
- In warsh, qalun, duri and susi it is printed unnumbered at positions 0-3, and `ayah_starts[0] = 4`. The libraries expose it as `Surah.basmalah`; the CSV view and the service give it ayah 0.
- The basmalah heading over surahs 2-114 is not in `words`. `has_basmalah` is false only for surah 9.

### Numbering

- `numbering.missing`: numbers a mushaf does not read. hafs and shubah [25685]; warsh and qalun [25685, 60522, 69720]; duri and susi [25685, 60522]; bazzi [60522].
- `numbering.written_joined`: one printed word that covers two numbers. hafs, shubah and bazzi: position 73948 -> [73950, 73951] (72:16). duri and susi: position 74223 -> [74226, 74227] (73:20).
- The ayat that make the numbering non-trivial: 9:101 (Bazzi only), 40:26 (Hafs and Shubah), 57:24 (all but Warsh and Qalun), 72:16, 73:20.

### Marks

`words[i]` carries no marks. To rebuild the printed text:

1. For each mark with `side: "after"`, append its sign to the word with no space, in the order `marks` lists them.
2. For a mark with `side: "before"` (only the division sign U+06DE), write the sign, then a space, then the word.

Getting rule 2 wrong silently changes 199 ayat in Hafs (`layers.text`).

| kind | signs | notes |
|---|---|---|
| `waqf` | U+06D6, U+06D7, U+06D8, U+06DA, U+06DB, U+06DC; also U+06D9 in Hafs 1405 | stop signs; Qalun's 9,947 general signs are all U+06D6 |
| `division` | U+06DE | side `before`: written before the word, then a space |
| `sajdah` | U+06E9 | |
| `sajdah_line` | U+06E4 | peeled off 26 words per file; none in Warsh or Qalun |
| `sah` | U+08CC | Warsh only; 9,946 word-final signs |
| `raised_dot` | U+0888 | reserved; currently stays inside `words` |

Waqf conventions are not comparable across mushafs.

### Other layers

- `page_starts`: read from the `.docx` page breaks. 604 pages. Treat as fact.
- `line_starts`: from the print the package follows, named in `layers.derived.line.print`. In Susi and Bazzi it is reconstructed; Susi lists its disagreements in `line_disagreements`.
- `juz_starts` and `hizb_starts` follow the print, so juz n opens at hizb 2n-1. The v2 CSV (`layout`) differs in these places, listed in `layers.derived.divisions.juz_differs_from_layout`: hafs juz 4 (print 3:93, layout 3:92) and 11 (9:93 vs 9:94); qalun juz 20 (27:61 vs 27:58) and 22 (33:35 vs 33:31); duri and susi juz 11 (9:95 vs 9:93) and 26 (46:1 vs 45:32).
- `rubu_al_hizb_starts` (hafs, shubah) or `thumn_starts` (warsh, qalun, duri, susi). Hizb and thumn margins were read by eye from six KFGQPC print PDFs; readings in `sources/divisions/*.json`. No Bazzi print was available.
- `rasm_imlai`: parallel to `words`, Hafs only, `null` where unresolved (76 words). Never derived for the other six.
- `resegmentation`: places where the build re-spaced a source (Duri 5, Bazzi 3, Qalun 1).
- No root, lemma, POS, morphology, translation or tajwid layer.

### Text normalisation

- `normalization.applied = "none"`.
- The kashida U+0640 is kept when it seats a mark.
- Invisible controls are kept: 14 in Warsh, 1 each in Duri and Susi.
- The text is not NFC: the shaddah comes before its vowel, and alif + U+0653 is not composed to U+0622.
- To compare with other datasets, NFC-normalise copies of both sides. To record character offsets, compose without reordering (`docs/known-issues.md` §5c).
- Display `words[i]` untouched.

## Views

**CSV** (`<key>.csv.gz`) columns: `position,surah,ayah,position_in_ayah,page,line,juz,number,number_last,text,rasm_imlai,marks,resegmented`. `ayah=0` is the unnumbered basmalah. No hizb, rub or thumn column.

**Nested JSON** (`<key>.nested.json.gz`): `surahs` is an object keyed `"1"` to `"114"`, each with `name_ar, name_en, revelation, has_basmalah, ayah_count, ayahs`. `ayahs` is keyed `"basmalah"` (where unnumbered), `"1"`, `"2"`, ... Each ayah is `{words: [{position, text, number, surah, ayah, position_in_ayah, page, line, juz}]}`. No hizb, rub or thumn.

**SQLite** (`quran.sqlite.gz`):

```
mushaf, surah,
word(mushaf, position, surah, ayah, position_in_ayah, number, number_last,
     rasm_uthmani, rasm_imlai, page, line, juz, resegmented),
word_index(number, surah, rasm, pointed, rasm_uthmani, plain, status,
           hafs_surah, hafs_ayah, hafs_position),
mark(mushaf, position, kind, side, sign, seq),
resegmentation, line_disagreement
indexes: word_by_number, word_by_ref, mark_by_word
```

No hizb, rub or thumn columns. Re-attach marks with `ORDER BY mushaf, position, seq`. Compare riwayat with a `LEFT JOIN` on `number`.

```sql
SELECT h.position, h.rasm_uthmani AS hafs, w.rasm_uthmani AS warsh
FROM word h LEFT JOIN word w ON w.number = h.number AND w.mushaf = 'warsh'
WHERE h.mushaf = 'hafs' AND h.surah = 2 AND h.ayah = 255;
```

## Word index `data/word-index.json`

One record per number 1 to 77,434.

- Fields: `number, surah, index, key, rasm, pointed, rasm_uthmani, plain, status, hafs{surah, ayah, position} | null, ayah{<key>: n (0 = unnumbered)}, forms{<key>: spelling}`.
- Optional fields: `groups, missing, written_joined, resegmented, waqf, division, sajdah, sajdah_line, editorial`.
- `key` is content-derived: `surah:pointed#occurrence`.
- A riwayah is absent from `forms` if and only if it does not read the word.
- Only `forms[key]` or the mushaf's `words[]` may be shown as that riwayah's text. `rasm_uthmani` is the canonical spelling (Hafs's where Hafs writes the word apart). `rasm`, `pointed` and `plain` are matching keys.
- `rasm` is reconstructed from the vowelled text, not from a manuscript; hamzah is dropped.
- Numbers are stable across rebuilds, not across KFGQPC releases. For long-lived joins, use `key` or the Hafs coordinates.

Status counts (from the SQLite `word_index`; `docs/files.md` has older numbers):

| status | words |
|---|---|
| identical | 44,878 |
| diacritic_variant | 31,941 |
| dotting_variant | 338 |
| alif_variant | 198 |
| rasm_variant | 60 |
| word_boundary | 16 |
| partial | 3 |

"Identical" means identical after notation folding. The 198 `alif_variant` words split Qalun and Warsh from the other five and are treated as publisher style.

## Differences `data/differences.json`

`count: 277`, `by_status {alif_variant 198, rasm_variant 60, word_boundary 16, partial 3}`. These are records filtered from the word index. In the CSV, one row groups riwayat with identical spellings, separated by `||`. `WordIndex.differing()` returns a different, larger set: every word with `groups`.

## Ayah map `data/ayah-map.json`

`reference: "hafs"`. 6,236 entries, one per Kufi ayah. Each entry maps `<key>: {surah, ayah, ayah_last?, relation}`, relation `same | merged | split | shifted | unnumbered`. Example: 2:255 -> warsh `{surah 2, ayah 253, ayah_last 254, relation split}`.

## Fonts

`data/fonts/`: UthmanicHafs-v-3.0, UthmanicShubah-v-3.0, UthmanicWarsh-v-3.0, UthmanicQaloun-v-3.0, UthmanicSousi-v-3.0, UthmanicBazzi-v-3.0, UthmanicDouri-V20. Family names come from each mushaf file's `font.family`, for example "KFGQPC HAFS Uthmanic Script" and "KFGQPC Warsh Uthmanic Script".

`font-glyphs/<key>.json` lists the glyphs each font substitutes for several letters plus marks (Hafs: 29 glyphs, 469 words). It records that HarfBuzz draws no word differently after NFC or NFD.

## Sources

One `.docx` per riwayah (KFGQPC `Uthmanic<Name>-v-3.0.zip`, 2026) is the primary text; Duri uses `UthmanicDouri_V20.zip` (2022). The v2 CSVs supply the imlai spelling and cross-checks; Bazzi has no v2 package. The primary packages have `provenance.text.origin.recorded: false`: they can be checked by hash but not re-fetched. The v2 packages are at `https://cdn.quran.ws/KFGQPC/resources/quran-dev/<slug>/<file>` (via `quran-ws/kfgqpc-resources`). None of the packages has word-level data; segmentation and alignment are derived by this project. Full digests: `data/manifest.json` and `docs/sources.md`.
