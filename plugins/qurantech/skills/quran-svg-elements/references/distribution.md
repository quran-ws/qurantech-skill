# Getting quran-svg-elements

Checked 2026-12-06. Repo: https://github.com/quran-ws/quran-svg-elements (it was `AbdullahObaid/quran-svg-pipeline` before the transfer in Sept 2026). Site docs: https://quran.ws/blocks/quran-svg-elements, /docs/reference/quran-svg-elements. Guides: /docs/build/clickable-words, /docs/build/crop-ayah-image, /docs/build/highlight-ayah.

## Release v2.0.0 (2026-11-22, latest)

| Asset | Bytes |
|---|---|
| `quran-svg-elements-hafs-kfgqpc-words.tar.gz` (+ `.sha256`) | 109,298,819 |
| `quran-svg-elements-hafs-kfgqpc-letters.tar.gz` (+ `.sha256`) | 184,429,988 |

SHA-256 of the words tarball: `afb6429981e41d843b4c3ab24f2074e95f9b658135e931488872ef6613c3c655`.

Both bundles unpack to `quran-svg-elements-hafs-kfgqpc/`:

```
pages/NNN.svg                 001–604
index/pages.json  index/surahs.json  index/divisions.json  index/words.json
index/by-page/NNN.json        per-page word sidecar
schema/FORMAT.md              full spec
schema/mark-taxonomy.json     mark registry
schema/{page-words,pages,surahs,divisions,words,version}.schema.json
VERSION.json  CHECKSUMS.txt  LICENSE  NOTICE.md  README.md
```

### Verifying

The tarball has 1,225 entries. `CHECKSUMS.txt` has 3,648 lines, and 2,424 of them are for `pages/*.svg.br` and `.svg.gz` files that are not in the tarball. Without `--ignore-missing`, the check fails:

```sh
cd quran-svg-elements-hafs-kfgqpc
shasum -a 256 --ignore-missing -c CHECKSUMS.txt      # or: sha256sum -c --ignore-missing CHECKSUMS.txt
```

The bundle README describes `.br`/`.gz` sibling files for static hosting (nginx `brotli_static`/`gzip_static`, Caddy `precompressed br gzip`). If you want them, make them yourself.

### `VERSION.json` (words bundle)

`build_date 2026-11-22`, `profile "production"`, `pipeline_commit 631cdcf…`, `artwork_commit b4155f0…`, `artwork_dirty true` (by design, see `artwork_note`). Counts: pages 604, words 77,432, ayahs 6,236, surahs 114, marks 436,398, division_marks 199, rubu_al_hizb_boundaries 240. Compression: brotli q11, gzip -9 with mtime 0.

### Older releases

v1.1.2, v1.1.1, v1.1.0, v1.0.2 and v1.0.1 each have a single `quran-svg-elements-hafs-kfgqpc.tar.gz`. v1.0.0 has the title "quran-svg hafs-kfgqpc v1.0.0" and the asset `quran-svg-hafs-kfgqpc.tar.gz`. Its `LICENSE` was a placeholder. `quran-png` still renders from a mirror of v1.0.0.

## CDN

`https://cdn.quran.ws/svg/elements/`. The files are stored raw, and the edge negotiates zstd, br or gzip. Versions are immutable.

| URL | Content |
|---|---|
| `latest.json` | `{"version": "v2.0.0", "manifest": "https://cdn.quran.ws/svg/elements/v2.0.0/manifest.json", "updated": "2026-11-22T13:06:57Z"}` |
| `v2.0.0/manifest.json` | `{version, release, edition: "hafs-kfgqpc", base, levels: {words: {base, manifest}, letters: {base, manifest}}}`. There is no `files` key. |
| `v2.0.0/{words,letters}/manifest.json` | `{version, release, edition, level, base, encoding: "identity", files: [{name, bytes, sha256}]}`, 1,212 files |
| `v2.0.0/{words,letters}/pages/NNN.svg` | pages |
| `v2.0.0/{words,letters}/index/by-page/NNN.json` | sidecars |
| `v2.0.0/{words,letters}/index/{divisions,pages,surahs,words}.json` | indexes |

- The CDN does not have `schema/`, `VERSION.json` or `FORMAT.md` (they return 404). Get them from the tarball.
- The old path `v2.0.0/pages/003.svg` returns a 301 redirect to `v2.0.0/words/pages/003.svg`. This applies only to v2 and later.
- v1.1.1 and v1.1.2 use the flat layout, with word pages directly under the version (`v1.1.2/pages/NNN.svg`, `v1.1.2/index/by-page/NNN.json`, `v1.1.2/manifest.json`). The v1.1.2 `index/words.json` has no `w` column.
- v1.0.x and v1.1.0 are not on the CDN (404).

```js
const { manifest } = await (await fetch('https://cdn.quran.ws/svg/elements/latest.json')).json();
const { levels } = await (await fetch(manifest)).json();
const svgText = await (await fetch(levels.words.base + 'pages/042.svg')).text();
```

## Rebuilding

From the bundle README: `python3 tools/build_bundle.py --out dist` and `python3 tools/verify_bundle.py <dir>`. Issue #9: third parties cannot get the artwork input. The v2.0.0 letters bundle cannot be reproduced from the public repo, because `tools/build_release.sh`, `tools/join_dk_letters.py`, `tools/bundle_letters.py`, `tools/audit_letter_ink.py` and `tools/audit_letter_raster.py` are not in `origin/main`.

Other repo content: about 120 Python pipeline and audit scripts in `tools/`, a review platform (`tools/review-platform/index.html`, `tools/review_server.py`), `conformance/search-fold.json` with `test_search_fold.py` (a proposed search fold across blocks, not merged anywhere), `docs/shipping/poc/ayah_crop_poc.py`, and `docs/reference/mushaf-signs.{html,json}`.

## Open issues

| # | Subject |
|---|---|
| 28 | p540: one kasratan emitted as two kasrahs (2,533 against 2,534) |
| 25 | the v1.0.0 `pipeline_commit` cannot be reached |
| 23 | `verify_bundle` has no surah-banner check |
| 22 | a missing third-party cache directory under `.cache/` silently ships zero surah headers |
| 19 | consumer problems: placeholder LICENSE in v1.0.0, the lib was cited but missing (it is now in `docs/shipping/lib`), dirty build |
| 18 | 49.93% of words are not byte-identical to `quran-text`. Join on keys, not strings. |
| 17 | FORMAT said 77,433 words |
| 16 | `verify_bundle` never validates the schemas |
| 14 | the file count in the bundle README is off by two |
| 12 | `data-mushaf="hafs-kfqc"` against `hafs-kfgqpc` |
| 9 | third parties cannot get the artwork input for a rebuild |
