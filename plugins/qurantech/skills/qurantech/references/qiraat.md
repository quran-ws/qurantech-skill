# Riwayat, counting systems and cross-riwayah references

Read this before you store an ayah key, support a riwayah other than Hafs, or join a non-Hafs ayah to data
indexed in Hafs numbering (QuranEnc translations, QuranPedia tafsir, most MP3Quran timings).

## What the blocks cover

| Need | Use |
|---|---|
| Text of a riwayah: Hafs, Shuʿbah, Warsh, Qalun, Duri, Susi, Bazzi | `quran-text` |
| Same word across those seven riwayat | `quran-text` word number (one number for the same word in every riwayah) |
| Hafs ayah ↔ ayah of one of those seven editions | `quran-text` ayah map (`relation`: same, merged, split, shifted, unnumbered) |
| Any of the six counting systems, all ten qiraat, the evidence for each boundary | `qiraat-ayah-map` |
| Printed pages: Hafs, Warsh, Qalun, Duri, Shuʿbah | `quran-svg` |
| Word-, mark- and letter-level pages | `quran-svg-elements` and `quran-engine`: Hafs only |
| Recordings in other riwayat | `mp3quran` (filter recitations by riwayah) |

## The six counting systems

Ids as `qiraat-ayah-map` writes them (kebab-case). Totals are that dataset's values. Never identify a system
by its total.

| id | name | total | qiraat attributed to it |
|---|---|---|---|
| `kufi` | Kufan (hub; every mapping goes through it) | 6,236 | Asim, Hamzah, al-Kisai, Khalaf al-Ashir |
| `madani-last` | Last Madinan | 6,214 | Nafi |
| `madani-first` | First Madinan | 6,214 (disputed, see below) | Abu Jafar |
| `makki` | Makkan | 6,219 | Ibn Kathir |
| `basri` | Basran | 6,204 | Abu Amr, Yaqub |
| `dimashqi` | Damascene | 6,226 | Ibn Amir |

Points of disagreement that the data records openly:

- **First Madinan total.** `qiraat-ayah-map` gives 6,214. Its own classical attestation and open PR #7 give
  al-Dani's 6,217, and the `quran-ws/docs` registry also says 6,217. Read the data at the version you pin.
  Do not copy a total from a table, this one included.
- **Spelling of ids.** `quran-ws/docs` registries use snake_case (`madani_first`) and other slugs for ruwat
  (`shubah`, `hamzah`, `khalaf_al_ashir`). `qiraat-ayah-map` uses kebab-case (`madani-first`, `shuba`,
  `hamza`, `khalaf`). Keep each dataset's ids at its boundary. Map them in one place in your code.
- **Per-surah counts.** The two repositories disagree in 11 cells (surahs 17, 37, 73, 80, 81, 91). This needs
  a scholar. Do not resolve it in code.

## Two count fields: attributed and printed

- `counting_system_associated_with_qari`: the system the scholarship attributes to a qari.
- `counting_system_printed`: the system a measured printed mushaf actually follows. `null` means "not
  measured", not "agrees".

They differ for Abu Amr. He is attributed `basri`. The King Fahd Complex mushafs of his two ruwat follow
`madani-first`: Duri (2022 package) with 6,217 ayahs and Susi (2026 v3.0) with 6,218 ayahs. Bazzi (6,220)
is one boundary away from `makki`. `quran-text` reports the same pair per edition
(`system_printed`, `system_associated_with_qari`, `differs_from_association`).

**Rule:** for text from a printed edition, join on the printed system. Use the attributed system only when
no measurement exists, and flag the result as unverified.

This matters in code. The `qiraat-ayah-map` files under `mappings/by-rawi/` follow the **attributed** system:
`hafs-to-duri.json` maps Kufan to Basran. For the King Fahd Duri or Susi printings, use
`mappings/by-counting-system/kufi-to-madani-first.json` (each `rawis/<rawi>.json` names it in
`_mapping_file_printed`).

## Converting a reference

1. Know the source system of the key (store it with the key).
2. If source and target systems are the same, keep the key.
3. Otherwise convert through `kufi`. One ayah can become two (split) or two can become one (merged).
   Your code must handle a one-to-many result.
4. Join to the Hafs-indexed resource with the Kufi key.

Examples and the file schemas are in the `qiraat-ayah-map` skill. For the seven `quran-text` editions the
`quran-text` ayah map gives the same answer without a second dataset.

## Data model rules

- An ayah key is `(numbering system, surah, ayah)`, never `(surah, ayah)` alone.
- A word key is the `quran-text` word number, or `surah:ayah:word` under a declared numbering system and
  tokenisation.
- Store the riwayah on the mushaf edition, the recording and the dataset, not on the reader's profile only.
- Derive ayah counts from the dataset of the edition in use. Never hard-code 6,236.
- The basmalah is its own field. Whether it counts as an ayah depends on the numbering system. Surah 9 has
  none.
