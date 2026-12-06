# Getting quran-svg files, and the repo tools

Checked 2026-12-06. Repo: https://github.com/quran-ws/quran-svg. The repo docs are `docs/GETTING-THE-FILES.md` and `docs/PROVENANCE.md`. The site docs are https://quran.ws/blocks/quran-svg and https://quran.ws/docs/reference/quran-svg. Guides: /docs/build/display-page, /docs/build/highlight-ayah, /docs/build/offline.

## Release v1.1.1 assets

v1.1.1 (2026-09-14) is the only release object. Tags `v1.0.0` and `v1.1.0` remain, but the v1.1.0 assets were withdrawn.

| Edition | `-svg.zip` | `-svg-br.zip` | `-json.zip` | `-json.zip.sha256` |
|---|---|---|---|---|
| `hafs-kfqc` | 121,647,518 B | 74,987,000 B | 492,327 B | yes |
| `warsh-kfqc` | 131,811,664 B | 86,120,902 B | 489,024 B | yes |
| `qalon-kfqc` | 123,712,073 B | 92,812,740 B | 489,272 B | yes |
| `douri-kfqc` | 113,847,685 B | 79,390,344 B | 484,501 B | yes |
| `shubah-kfqc` | 117,564,925 B | 81,971,060 B | 492,252 B | yes |

Each zip holds the directory itself (`svg/001.svg`, `svg-br/001.svg.br`, `json/…`). Only the JSON zip has a checksum file.

```sh
gh release download v1.1.1 -R quran-ws/quran-svg -p 'hafs-kfqc-json.zip*'
shasum -a 256 -c hafs-kfqc-json.zip.sha256
```

Unpacked sizes (Hafs): `svg/` 414 MB, `svg-br/` 72 MB, `json/` 3.7 MB.

## CDN

The `publish-cdn.yml` workflow copies the release to R2 behind Cloudflare when a release is published.

```
https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/NNN.svg
https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/NNN.json
https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/106-surah4.svg     (per-surah files too)
https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/surah.json
https://cdn.quran.ws/svg/pages/v1.1.1/<edition>/markers.json
```

`<edition>` is one of `hafs-kfqc warsh-kfqc qalon-kfqc douri-kfqc shubah-kfqc`.

Observed headers: `access-control-allow-origin: *`, `cache-control: public, max-age=31536000, immutable`, `content-type: image/svg+xml`. The edge compresses with br, zstd or gzip. Only raw `svg/` is uploaded, not `svg-br/`.

- The README documents `https://cdn.quran.ws/svg/pages/latest.json` and `…/v1.1.1/manifest.json`, but both return 404 (probed 2026-12-06). Hard-code the version.
- Versions are immutable (`cdn_guard` in `scripts/cdn-put.sh`). If a tag has a `data-` prefix, the CDN folder name drops it (`cdn_version`).

## Sparse checkout

A plain clone is a 5.29 GiB pack. A sparse clone of one mushaf took 7 s and 684 MB on disk:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/quran-ws/quran-svg.git
cd quran-svg && git sparse-checkout set mushafs/hafs/kfqc
# narrower: git sparse-checkout set mushafs/hafs/kfqc/svg-br mushafs/hafs/kfqc/json
```

## Raw GitHub

`https://raw.githubusercontent.com/quran-ws/quran-svg/main/mushafs/hafs/kfqc/svg/001.svg`. To get stable bytes, use a tag or commit instead of `main`.

## Packages

There is no npm or pip package (`@quran.ws/svg` and `@quran.ws/quran-svg` return 404), and the repo ships no JS library.

## Source artwork

| Path | Source archive | SHA-256 (shortened) |
|---|---|---|
| `mushafs/hafs/kfqc` | `1441-AI-hafs.zip` | `280c5d71…2d9eef` |
| `mushafs/warsh/kfqc` | `1442-ai-warsh.zip` | `2a0c6513…dd5d7` |
| `mushafs/qalon/kfqc` | `1443-qalon.zip` | `08ebd0b0…5f2da` |
| `mushafs/shubah/kfqc` | `1443-shubah.zip` | `a788777b…dd426` |
| `mushafs/douri/kfqc` | `Douri-1443.zip` | `f43a4955…c85` |

The original host, `dm.qurancomplex.gov.sa`, answers only from inside Saudi Arabia, and it no longer has 4 of the 5 bundles. There is a byte-identical mirror at `https://cdn.quran.ws/KFGQPC/resources/dm/douri-1443/Douri-1443.zip` (482,791,633 B). The mirror metadata is in quran-ws/kfgqpc-resources. Visual comparison with the `.ai` files was done only for al-Duri pp. 50 and 300. The other pages were checked only for structure.

`NOTICE.md` §2.2 records the terms of a Libyan Qalun edition (non-commercial). The repo does not contain that edition.

## Tools (`tools/`, MIT)

The tools need Python, `rsvg-convert`, numpy, Pillow and brotli.

| Script | Purpose |
|---|---|
| `qiraat_map.py` | counting system and per-surah ayah counts for each mushaf (vendored data in `tools/data/qiraat-ayah-map/`, MIT) |
| `build_ayah_polygons.py [--dry-run] [--mushaf warsh]` | regenerates `svg/`, `json/` and `svg-br/` in place. Idempotent. Pages 1–2 are out of scope. |
| `audit_ayah_polygons.py [--mushaf hafs --pages 294,545 --tier geometry]` | audit tiers IDENTITY, FILES, OVERLAP, STRAY, MARKERMETA, LINES, BREAK. BREAK checks self-consistency only. |
| `draw_missing_rosettes.py [--dry-run]` | draws the end-of-ayah ornament where the print has only a bare numeral |
| `polygon_lib.py` | shared geometry |
| `extract_ayah_markers.py`, `replace_hafs_ayah_markers.py` | extract and replace markers (`--marker-inner-transform` is used for Warsh) |
| `ayah-marker-u06dd.svg`, `ayah-marker-warsh.svg` | marker glyph sources |

`scripts/`: `publish-cdn.sh <tag> [--stage-only]`, `package-polygons.sh <ver> [--from-tag]`, `cdn-put.sh`.

## Open and closed issues

Open: #11 (`markers.json` `ayah` is a global index; no surah field), #12 (request for a per-page ink bbox), #13 (`markers.json` x/y not in page space for Qalun and Warsh). Closed: #14 (polygon stacking, now documented), #21 (al-Duri provenance), #2 (opaque fill on non-Hafs polygons), #1 (licence).
