---
name: qiraat-ayah-map
description: Use when converting ayah numbers between the six ayah-counting systems (Kufan, First and Last Madinan, Makkan, Basran, Damascene), linking a non-Hafs riwayah (Warsh, Qalun, Duri, Susi, Bazzi, Qunbul, Hisham, Ibn Dhakwan and others) to resources keyed by Hafs numbering, handling split or merged ayahs, per-surah ayah counts per system, or attributed vs printed counting. Triggers - @quran.ws/qiraat-ayah-map, kufi-to-madani-last.json, hafs-to-warsh.json, by-counting-system, by-rawi, merges_with_next, splits_into, covers_multiple, counting_system_printed, counting_system_associated_with_qari, book-boundary-primitives, surah-counts, عد الآي, madani-first 6214 vs 6217, quran-ws.github.io/qiraat-ayah-map, github.com/quran-ws/qiraat-ayah-map.
---

# qiraat-ayah-map

A dataset of mappings between the six ayah-counting systems used with the ten qiraat. Kufi (6,236 ayahs, the Hafs count) is the hub: every mapping goes Kufi to a target system or back. It also holds the scholarly boundary layer, per-surah counts, and measured counts of seven printed KFGQPC mushafs. It is data only: JSON files, no JavaScript API. Banner "Data, Stable". npm `@quran.ws/qiraat-ayah-map` 0.1.0 (published 2026-09-12, the only version); no GitHub releases or tags; repo `main` @ `a9b4d34` (2026-09-14). Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

- Use this skill to turn a reference in one counting system into another, or to get per-surah counts per system.
- For the text of each riwayah and its own numbering, use `quran-text`. It uses the same field names (`counting.system_associated_with_qari`, `counting.system_printed`).
- For per-riwayah mushaf pages, use `quran-svg`. For tajwid (Hafs only), `quran-tajweed`. For audio, `mp3quran`.
- For naming of systems and riwayat across Quran.ws, see `qurantech`; the conflicts are listed below.

## Get it

| Route | What you get |
|---|---|
| npm `@quran.ws/qiraat-ayah-map@0.1.0` | `data/`, all of `dist/` except `dist/review/`, `LICENSES/`, README, LICENSE. 190 files, 27.2 MB unpacked, no dependencies. |
| git clone `github.com/quran-ws/qiraat-ayah-map` | `data/` plus the committed `dist/site-data.json` and `dist/mushaf/` (114 files). The mapping tables are gitignored; run `npm run generate` to build them. |
| Explorer `https://quran-ws.github.io/qiraat-ayah-map/` | Arabic interactive site. Its source `site/` was deleted from main on 2026-09-12, so it is a frozen 2026-09-11 build. |

The README still says "not published yet"; that is stale, the npm package exists. The npm tarball's README is an older copy with a different licence row.

There is no `main`, `exports`, `types` or `bin` in package.json. The quran.ws landing page shows `import { map } from "@quran.ws/qiraat-ayah-map"; map({from, to, ref})`. No such function exists in the repo or the tarball. Read the JSON files by path:

```js
// npm i @quran.ws/qiraat-ayah-map@0.1.0
import fwd from "@quran.ws/qiraat-ayah-map/dist/mappings/by-counting-system/kufi-to-madani-last.json" with { type: "json" };
const e = fwd.surahs["2"].ayahs["255"];
const targets = e.status === "split" ? e.splits_into : [e.target_ayah]; // [253, 254]
```

The deep JSON import works in Node because there is no `exports` map. It is not checked across bundlers. In a browser, fetch the same paths.

The README's quran.ws documentation links redirect to GitHub. Read `docs/consuming-the-mappings.md` in the repo.

## Features

**Counting systems.** `data/counting-systems.json`. Kebab-case ids:

| id | Name | Total | Used by qurra |
|---|---|---|---|
| `kufi` | Kufan (reference) | 6236 | asim, hamza, kisai, khalaf |
| `madani-last` | Last Madinan | 6214 | nafi |
| `madani-first` | First Madinan | 6214 | abu-jafar |
| `makki` | Makkan | 6219 | ibn-kathir |
| `basri` | Basran | 6204 | abu-amr, yaqub |
| `dimashqi` | Damascene | 6226 | ibn-amir |

There is no direct file between two non-Kufi systems. Go through Kufi.

**Kufi to target, by system.** `dist/mappings/by-counting-system/kufi-to-<system>.json`. Kufi 7:206 maps to 205 in `basri` and `dimashqi`, and to 206 in `madani-last`, `makki` and `madani-first`.

**Target to Kufi.** `dist/mappings/by-counting-system/<system>-to-kufi.json`.

```js
const r = rev.surahs["1"].ayahs["1"];            // madani-last-to-kufi
const kufi = r.status === "covers_multiple" ? r.hafs_ayahs : [r.hafs_ayah]; // [1, 2]
```

**By rawi.** `dist/mappings/by-rawi/hafs-to-<rawi>.json` and `<rawi>-to-hafs.json` for 12 non-Kufi rawis: bazzi, qunbul, duri, susi, rawh, ruways, hisham, ibn-dhakwan, ibn-jammaz, ibn-wardan, qalun, warsh. They add `_rawi` and `_qiraa`. These files follow the system attributed to the qari, not the printed mushaf (see Gotchas).

**Rawi metadata.** `dist/rawis/<rawi>.json` (20 rawis). Gives the attributed and printed systems, `_differs_from_association`, and `_mapping_file_associated_with_qari` / `_mapping_file_printed`, the file to use for each.

**Per-surah counts.** `dist/surah-counts/<system>.json` (all six, including `kufi.json`): `{_total_ayahs, surahs: {"1": 7, ...}}`.

**Boundary layer.** `data/book-boundary-primitives.json`: 246 disputed boundary points, per Kufi ayah, with `end` or `internal` and `counted_by` (the systems that count it). Evidence in `data/book-boundary-evidence.json`.

**Two count fields.** `counting_system_associated_with_qari` (`data/qiraat.json`) is the scholarly attribution. `counting_system_printed` (`data/printed-editions.json`) is measured from a printed mushaf. Never derive one from the other. `null` means not measured, not "agrees".

**Differences and checks.** `dist/differences.json` (word-level merges and splits), `dist/boundary-events.json` (count-based, marked authoritative), `dist/differences-reconciliation.json` (all exact matches), `dist/classical-count-attestations.json`.

**Explorer data.** `dist/site-data.json` and `dist/mushaf/surah-NNN.json`. The mushaf files carry Quranic text (plain and Uthmani tokens). Quote from them only as received.

**Tests.** `npm test` runs `tests/validate.mjs`. `npm run test:api` checks against `https://api.quranpedia.net/v1`.

## Consuming the mappings

From `docs/consuming-the-mappings.md`:

1. `merges_with_next` is independent of `status`. Test the field; never test `status === "merged"`. 398 forward entries carry it; 16 of those are `split`.
2. The reverse direction loses splits: madani-last 1:6 and 1:7 both map to Kufi 7 as `mapped`. Only merges show, as `covers_multiple`. Do not use the reverse files to normalise stored references; a round trip is not the identity.
3. Forward and reverse differ: statuses `mapped|merged|split` vs `mapped|covers_multiple`; field `target_ayah` vs `hafs_ayah`; extras `splits_into`, `merges_with_next` vs `hafs_ayahs`.
4. There is no JSON Schema and no `.d.ts` (issue #13). `_`-prefixed metadata sits beside `surahs` at the same level. Write your own types and skip `_` keys.

## Data formats

Entry shapes, every file and every field: [references/data-format.md](references/data-format.md). Systems, qurra, rawis, printed editions and naming conflicts: [references/systems.md](references/systems.md).

## Licence

| Path | Licence |
|---|---|
| `data/` | CC BY 4.0 |
| `.github/`, `scripts/`, `tests/` | MIT |
| `sources/` | third-party scholarly works, under their own terms |
| `site/` | MIT (the folder no longer exists) |
| `dist/` | not listed in LICENSE |

Attribution is waived for use inside a product and required when you republish the data. The package.json `license` field and the npm README say MIT; GitHub reports NOASSERTION. Follow the repo LICENSE.

## Gotchas

1. by-rawi files use the attributed system. `hafs-to-duri.json` and `hafs-to-susi.json` map Kufi to `basri`. The KFGQPC Duri and Susi mushafs print `madani-first` counts (6,217 and 6,218 ayahs). For those printings use `dist/mappings/by-counting-system/kufi-to-madani-first.json` (the rawi file's `_mapping_file_printed`).
2. No JS API. The `map()` quickstart on quran.ws does not exist.
3. Git has no mapping tables. Use the npm tarball or run `npm run generate`.
4. The `madani-first` total is disputed. The data says 6214. `dist/classical-count-attestations.json` records the primary classical total 6217 (status `follows_alternative_attested_riwaya`). Open PR #7 changes it to 6217.
5. Slugs collide: rawi `khalaf` (of Hamza) vs qari `khalaf` (Khalaf al-Ashir); rawi `duri` (Abu Amr) vs `duri-kisai`.
6. Boundary `word` values are anchor text, not join keys (issue #11 proposes word-position anchors).
7. Naming and totals differ from the `quran-ws/docs` registries. See [references/systems.md](references/systems.md#conflicts-with-quran-wsdocs). This skill states the conflicts and does not resolve them.
8. Open issues: #11 (khilaf per authority, word-position anchors), #13 (publish derived numbering; npm now ships the mappings, still no release, tag or schema), #15 (consumer friction; both items fixed in npm 0.1.0 but the issue is open). Open PRs: #6 (classical attestation layer from al-Bayan), #7 (First Madinan to 6217), #8 (adds a 247th boundary point at 73:15).
