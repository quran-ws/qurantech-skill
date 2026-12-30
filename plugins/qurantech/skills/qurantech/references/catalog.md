# Quran.ws catalog

Every public project in `github.com/quran-ws`, with what is actually published. Checked 2026-12-06.
Registries move faster than READMEs: before you write an install line, confirm with `npm view`, the
release list or the registry page.

The documentation of each block is its repository: its `README.md` and `docs/`.

## Blocks

| Project | What it gives you | State | Skill |
|---|---|---|---|
| `quran-text` | Verified text of 7 riwayat, nine printed mushafs by id, one word number shared by all, pages, lines, juz, hizb, marks, fonts, search keys, ayah map | Beta; data `v1.0.0` on GitHub and the CDN; npm `0.1.1`, the other registries `0.1.0`, `main` ahead | `quran-text` |
| `qiraat-ayah-map` | Mappings between the 6 counting systems; splits and merges; evidence | Stable; npm `0.1.0` is JSON files only, no JS API | `qiraat-ayah-map` |
| `quran-svg` | Printed pages as SVG, 5 riwayat, one polygon per ayah | Stable; release `v1.1.1`; CDN | `quran-svg` |
| `quran-svg-elements` | Hafs pages split into words, marks and letters | Beta; release `v2.0.0`; CDN | `quran-svg-elements` |
| `quran-engine` | Native renderer for the split Hafs pages: Web, iOS, macOS, Android, Flutter, React Native | Pre-1.0; `v0.12.0` on npm, Maven, pub.dev, crates.io, SwiftPM; data `data-v0.8.0` | `quran-engine` |
| `quran-tajweed` | Tajweed rule corpus and precomputed spans, Hafs only | Release `v0.4.3`; npm `0.1.0`: data packages work, code packages do not import | `quran-tajweed` |
| `quran-assets` | 71 SVG surah headers, page frames, ayah markers | Beta; not on a registry; read from the repo | `quran-assets` |
| `quran-png` | PNG, SVG or PDF of an ayah range from the printed Hafs page | Beta; service `png.quran.ws`; no package | `quran-png` |

Mirrors: `quran-text-php` (Packagist) and `quran-text-swift` (SwiftPM) are read-only subtree splits of
`quran-text`. File issues and pull requests on `quran-text`.

## Other public projects

- **`docs`**: the Quran.ws guidelines, the terminology dictionary and the `quranic-terminology` skill.
  All `proposed` or `draft`. See [guidelines.md](guidelines.md).
- **`kfgqpc-resources`**: an unofficial byte-for-byte archive of files published by the King Fahd Glorious
  Qur'an Printing Complex (KFGQPC). See below.
- **`qurantech-skill`**: this plugin. It ships no code into an app.
- **`.github`**: the organisation profile. It lists no packages.

## Published packages

| Registry | Package | Version |
|---|---|---|
| npm | `@quran.ws/text` | 0.1.1 |
| npm | `@quran.ws/qiraat-ayah-map` | 0.1.0 (data only) |
| npm | `@quran.ws/engine` | 0.12.0 |
| npm | `@quran.ws/qvp-react-native` | 0.12.0 |
| npm | `@quran.ws/tajwid-rules`, `@quran.ws/tajwid-annotations` | 0.1.0 (data, work) |
| npm | `@quran.ws/tajwid`, `@quran.ws/tajwid-react`, `@quran.ws/tajwid-cli` | 0.1.0 (no built code; do not use) |
| PyPI | `quran-text` | 0.1.0 |
| Packagist | `quran-ws/quran-text` | 0.1.0 |
| pub.dev | `quran_text` | 0.1.0 |
| pub.dev | `qvp_flutter` | 0.12.0 |
| Maven Central | `ws.quran:quran-text` | 0.1.0 |
| Maven Central | `ws.quran:qvp-android` | 0.12.0 |
| SwiftPM | `quran-ws/quran-text-swift` | 0.1.0 |
| SwiftPM | `QvpKit` (from the `quran-engine` repository) | 0.12.0 |
| crates.io | `qvp-core`, `qvp-ffi`, `qvp-format`, `qvp-convert` | 0.12.0 |

Not published: `@quran.ws/assets` (build it from `quran-assets`), the `quran-svg-elements` JS library
(`docs/shipping/lib/mushaf.js`), any Python package for `quran-tajweed`.

## Hosted services

| Host | What |
|---|---|
| `text.quran.ws` | Download `quran-text` data by riwayah, scope and format; ayah map; compare |
| `cdn.quran.ws/svg/pages/<version>/...` | `quran-svg` pages and polygon JSON |
| `cdn.quran.ws/svg/elements/<version>/...` | `quran-svg-elements` pages and indexes |
| `cdn.quran.ws/qvp/<version>/...` | `quran-engine` page data |
| `png.quran.ws` | `quran-png` image API |
| `cdn.quran.ws/KFGQPC/resources/...` | `kfgqpc-resources` archive files |

Pin a version folder. Version folders are immutable. Do not read `latest.json` at run time.

## How the blocks fit together

- **SVG pages, elements, engine:** coverage narrows as addressing gets finer. `quran-svg` covers every
  vectorised mushaf, by ayah. `quran-svg-elements` covers only the mushafs that have been split (Hafs today),
  by word, mark and letter. `quran-engine` draws those split pages natively, because SVG is too heavy on
  phones. Not every mushaf will be split.
- **Text and pages:** pages carry no text. Join a tapped ayah or word to `quran-text` by key.
- **Tajweed and text:** the published tajweed spans are measured against `editions/uthmani-hafs.json` in
  `quran-tajweed`, a Hafs text of unverified origin. That text is **not** the `quran-text` text. No published
  spans exist yet for the `quran-text` Hafs edition. To colour `quran-text`, run the tajweed engine on it
  yourself (build from the repository) and record the edition digest. See the `quran-tajweed` skill.
- **Other riwayat:** `quran-text` (7 riwayat) and `quran-svg` (5) cover them. `quran-svg-elements`,
  `quran-engine` and `quran-tajweed` are Hafs only.

## Licences

Default Quran.ws terms: MIT for code, CC BY 4.0 for data, with attribution waived for use inside a
product and required when the data is republished as data. Exceptions you must check:

- `quran-text` libraries are CC BY 4.0, not MIT, because each one bundles the data.
- Text, fonts and page artwork are KFGQPC material under KFGQPC's terms: free use, except printing
  mushafs inside Saudi Arabia and importing them there for sale.
- `quran-assets` licences differ per asset. Read `license` in `catalog.json` for each one.
- `quran-tajweed`: `editions/uthmani-hafs.json` has unknown provenance.
- `quran-svg-elements` letter division and `quran-engine` letter data derive from DigitalKhatt (MIT); keep
  the attribution line.

Each skill states the exact per-directory licence.

## `kfgqpc-resources`

An unofficial archive of KFGQPC downloads, captured 2026-09-07: 18 groups, 192 resources, 68,526 files,
55.3 GB. Fonts, Hafs and other-riwayah mushaf PDFs, Digital Mushaf master files, translations, tafsir books,
audio recitations. Use it when the Complex's site is unreachable, and cite the official URL as the
authority. All rights stay with the Complex; the repository has no licence file.

- Browse: `https://quran-ws.github.io/kfgqpc-resources/`.
- Files: `https://cdn.quran.ws/KFGQPC/resources/<group>/<resource>/<file>`.
- Metadata: `metadata/<group>.json` and `resources/<group>/<slug>/metadata.json` carry `download.url`
  (official), `download.url_cdn` (mirror), and `checksums.published` / `checksums.computed`.
- Verify: `sha256sum -c SHA256SUMS --ignore-missing`. `SHA256SUMS` covers the original downloads only, not
  files extracted from archives.
- It holds the v2.x Uthmanic font packages, not the 2026 v3.0 packages that `quran-text` is built from.

```bash
curl -s https://raw.githubusercontent.com/quran-ws/kfgqpc-resources/main/metadata/fonts.json \
  | jq -r '.resources[].download.url_cdn // empty'
```
