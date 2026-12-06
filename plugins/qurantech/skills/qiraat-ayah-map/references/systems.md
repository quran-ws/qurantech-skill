# Counting systems, qurra, rawis and printed editions

Checked 2026-12-06 against qiraat-ayah-map `main` @ `a9b4d34` and `quran-ws/docs` `main` @ `83f9692`.

## The six systems (`data/counting-systems.json`)

| id | name_en | name_ar | total_ayahs | is_reference | used_by_qiraat |
|---|---|---|---|---|---|
| `kufi` | Kufan | الكوفي | 6236 | true | asim, hamza, kisai, khalaf |
| `madani-last` | Last Madinan | المدني الأخير | 6214 | false | nafi |
| `madani-first` | First Madinan | المدني الأول | 6214 | false | abu-jafar |
| `makki` | Makkan | المكي | 6219 | false | ibn-kathir |
| `basri` | Basran | البصري | 6204 | false | abu-amr, yaqub |
| `dimashqi` | Damascene | الدمشقي | 6226 | false | ibn-amir |

Merges and splits against Kufi (`dist/differences-reconciliation.json`):

| System | Merges | Splits |
|---|---|---|
| basri | 80 | 48 |
| dimashqi | 75 | 65 |
| madani-first | 79 | 57 |
| madani-last | 81 | 59 |
| makki | 83 | 66 |

The two Madinan totals are equal (6214) only in the current data. `dist/classical-count-attestations.json` gives `madani-first` the status `follows_alternative_attested_riwaya`, with the primary classical total 6217 (delta −3). Open PR #7 proposes 6217.

## Qurra, rawis and attributed system (`data/qiraat.json`)

| Qari slug | Rawi slugs | `counting_system_associated_with_qari` |
|---|---|---|
| `nafi` | `qalun`, `warsh` | madani-last |
| `ibn-kathir` | `bazzi`, `qunbul` | makki |
| `abu-amr` | `duri`, `susi` | basri |
| `ibn-amir` | `hisham`, `ibn-dhakwan` | dimashqi |
| `asim` | `shuba`, `hafs` | kufi |
| `hamza` | `khalaf`, `khallad` | kufi |
| `kisai` | `abu-al-harith`, `duri-kisai` | kufi |
| `abu-jafar` | `ibn-wardan`, `ibn-jammaz` | madani-first |
| `yaqub` | `ruways`, `rawh` | basri |
| `khalaf` (Khalaf al-Ashir) | `ishaq`, `idris` | kufi |

Slug collisions: rawi `khalaf` (of Hamza) vs qari `khalaf`; rawi `duri` (of Abu Amr) vs `duri-kisai`.

## Printed editions (`data/printed-editions.json`)

Measured against boundaries through `quran-ws/quran-text` commit `d0987a6…` (`_measured_by`). Fields per edition: `id, rawi, qiraa, counting_system_printed, distance_to_printed_system, distance_to_system_associated_with_qari, differs_from_association, ayah_count, source_package, release_year`.

| id | rawi | Printed system | Distance printed / attributed | Differs | Ayahs | Source package | Year |
|---|---|---|---|---|---|---|---|
| `kfgqpc-hafs-v3.0` | hafs | kufi | 0 / 0 | no | 6236 | UthmanicHafs-v-3.0.zip | 2026 |
| `kfgqpc-shuba-v3.0` | shuba | kufi | 0 / 0 | no | 6236 | UthmanicShubah-v-3.0.zip | 2026 |
| `kfgqpc-warsh-v3.0` | warsh | madani-last | 0 / 0 | no | 6214 | UthmanicWarsh-v-3.0.zip | 2026 |
| `kfgqpc-qalun-v3.0` | qalun | madani-last | 0 / 0 | no | 6214 | UthmanicQaloun-v-3.0.zip | 2026 |
| `kfgqpc-duri-v2.0` | duri | madani-first | 0 / 97 (from basri) | yes | 6217 | UthmanicDouri_V20.zip | 2022 |
| `kfgqpc-susi-v3.0` | susi | madani-first | 1 / 98 | yes | 6218 | UthmanicSousi-v-3.0.zip | 2026 |
| `kfgqpc-bazzi-v3.0` | bazzi | makki | 1 / 1 | no | 6220 | UthmanicBazzi-v-3.0.zip | 2026 |

All other rawis have no printed measurement: `_counting_system_printed: null`. Rules (`CONTRIBUTING.md`): the attributed field changes only with a source; the printed field changes only by re-measuring; a new printing is a new measurement. The split between the two fields came from issue #12 (closed) and PR #19.

## Which file to use

| You have | Use |
|---|---|
| A reference in a riwayah, following the qari's attributed count | `dist/mappings/by-rawi/<rawi>-to-hafs.json` or `hafs-to-<rawi>.json` |
| A reference taken from a KFGQPC Duri or Susi printing | `dist/mappings/by-counting-system/kufi-to-madani-first.json` / `madani-first-to-kufi.json` |
| Any other case | Read `dist/rawis/<rawi>.json` → `_mapping_file_printed` when the printed system is known, else `_mapping_file_associated_with_qari` |

## Conflicts with quran-ws/docs

The `quran-ws/docs` terminology registries (status: proposed, nothing adopted) and this dataset disagree. These are stated as found; neither side is marked correct here.

1. **Code spelling.** docs `ayah_numbering.tsv` uses snake_case codes (`madani_first`, `madani_last`, `makki`, `kufi`, `basri`, `dimashqi`). This dataset uses kebab-case (`madani-first`, `madani-last`). A comment in the registry says the qiraat-ayah-map keys "are these codes". The docs audit script flags `madani-first` as a non-registry spelling; `lookup.py madani-first` resolves it to `madani_first`.
2. **First Madinan total.** docs registry: `madani_first` 6217. This dataset: 6214 (PR #7 open to change it to 6217).
3. **Other totals.** docs registry also lists alternative totals: `madani_last` 6214 (also 6210), `makki` 6219 (6210), `basri` 6204 (6210, 6216), `dimashqi` 6226 (6225), `kufi` 6236. Source: al-Dani, al-Bayan 1/79–82.
4. **Per-surah counts.** docs `ayah_counts.tsv` (from al-Bayan) and this dataset's `dist/surah-counts` differ in 11 cells:

   | Surah | docs | qiraat-ayah-map | Systems |
   |---|---|---|---|
   | 17 | 111 | 110 | madani-first, madani-last, makki, basri, dimashqi |
   | 37 | 182 | 181 | madani-first |
   | 37 | 180 | 181 | basri |
   | 73 | 19 | 20 | makki |
   | 80 | 42 | 41 | madani-first |
   | 81 | 29 | 28 | madani-first |
   | 91 | 16 | 15 | makki |

   The docs file states that four of its columns sum to one more than the canonical total (madani_first 6218, madani_last 6215, makki 6220, dimashqi 6227).
5. **Qari and rawi slugs.** docs `qiraat.tsv` uses `shubah`, `hamzah`, `khalaf_al_ashir`; this dataset uses `shuba`, `hamza`, `khalaf`. docs names riwayat as `<rawi>_an_<qari>` (for example `hafs_an_asim`, `duri_an_kisai`).
