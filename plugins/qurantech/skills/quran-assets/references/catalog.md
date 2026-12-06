# quran-assets catalog.json

Checked 2026-12-06 against `quran-ws/quran-assets` `main` @ `e7e1528`. `catalog.json` is the contract (CC BY 4.0). JSON Schema: `tests/catalog.schema.json` (`$id https://assets.quran.ws/catalog.schema.json`, `additionalProperties: false`; the domain is not live).

## Top level

```json
{ "generated": "2026-09-11", "schema": "quran-assets/catalog@1", "count": 71, "assets": [ ... ] }
```

## Asset fields

Required: `id, type, style, lineage, units, viewBox, aspect, variants, palette, slots, sources, license`.

| Field | Values and meaning |
|---|---|
| `id` | `<type>/<style>`, for example `surah-headers/mushaf-qalon`. |
| `type` | `surah-headers`, `page-frames`, `ayah-markers`. |
| `style` | `<lineage>-<name>`: `mushaf-qalon`, `font-003-regular`. |
| `lineage` | `scan` or `font`, from the style prefix. |
| `units` | `normalized-100` or `font-upem`. All 71 are `normalized-100`. |
| `riwayah` | A string for scan assets (for example "Qalun 'an Nafi'"); `null` for font assets. |
| `viewBox` | `0 0 W 100`. |
| `aspect` | W / 100. |
| `variants` | Object of paths, a subset of `color`, `mono`, `line`. Scan assets have all three; font markers have `color` and `mono`. |
| `source_crop` | `source.png`/`.jpg` (scan) or `source.svg` (font glyph). |
| `palette[]` | `{name, hex, stroke?}`. Scan: `slot` (hex none), `c1`…`cN`, `line` (`stroke: true`). Font: `c1`…`cN`. |
| `stroke_widths_px` | Scan only; `null` for font. |
| `slots[]` | `{role, x, y, w, h, cx, cy, r?}`. Roles: `surah-name` (headers), `text-area` (frames), `ayah-number` (markers). `r` (largest inscribed circle) only on font markers. |
| `symmetry` | `1`, `2`, `4`, `"c2"` or `null`. In practice: font markers 1, scan markers 2, headers 4, frames 4 except one `c2`. |
| `font` | Font markers only (47): `{upem (1000, 2048 or 3000), advance, upem_scale, codepoint ("U+E000"…"U+E02E"), glyph ("U+06DD")}`. |
| `sources[]` | See below. |
| `slices` | Frames with slices only (7). See below. |
| `license` | `{id, status, attribution?, note?}`. `status`: `confirmed`, `provisional` or `pending`. |
| `pipeline_commit` | Commit of the extraction pipeline. |

Example, `ayah-markers/font-003-regular`:

```json
"font": { "upem": 1000, "advance": 1123, "upem_scale": 0.08051011, "codepoint": "U+E006", "glyph": "U+06DD" },
"slots": [{ "role": "ayah-number", "x": 16.2663, "y": 42.8749, "w": 61.5097, "h": 25.5217, "cx": 47.02, "cy": 55.64, "r": 35.4486 }]
```

### `sources[]`

- Scan: `{kind: "mushaf-scan", mushaf, riwayah, file, sha256, url, url_mirror?, archive_item, archive_url, pdf_page, crop_box_px, occurrence, occurrences_on_page, pipeline_sha256, extracted}`.
- Font: `{kind: "font", source ("Google Fonts" or "fonts.quran.ws"), family, variant, source_url, upem, advance, license: {id, name, copyright, reserved_font_names, url, note}}`.

### `slices`

```json
{ "files": { "corner": "assets/page-frames/mushaf-qalon/slices/corner.svg",
             "edge-h": "assets/page-frames/mushaf-qalon/slices/edge-h.svg",
             "edge-v": "assets/page-frames/mushaf-qalon/slices/edge-v.svg" },
  "corner": { "w": 9.4557, "h": 6.4871 }, "repeat": { "h": 6.1572, "v": 6.2122 },
  "corner_mode": "mirror", "reconstruction_iou": 0.8073 }
```

`corner_mode` is `mirror` or `rotate`. Frames with slices: douri, hafs-adi, hafs-madinah-mumtaza, qalon, shubah, sousi, warsh. `page-frames/mushaf-hafs-madinah-kabir` has none because its border does not tile.

## Counts and licences

| type | lineage | n | `license.id` | `status` |
|---|---|---|---|---|
| ayah-markers | font | 40 | `OFL-1.1` | confirmed |
| ayah-markers | font | 7 (`font-014`…`font-020`) | `unverified` | pending |
| ayah-markers | scan | 8 | `LicenseRef-KFGQPC` | confirmed |
| page-frames | scan | 8 | `LicenseRef-KFGQPC` | confirmed |
| surah-headers | scan | 8 | `LicenseRef-KFGQPC` | confirmed |

Total 71 = 47 font + 24 scan. Ayah markers: 55.

### `LicenseRef-KFGQPC` (24 scan assets)

Confirmed on 2026-11-23 (PR #13; `docs/PLAN.md` §6). The catalog note: "The Complex permits reuse and republication for any purpose other than printing." Printing is not permitted by this record; ask the Complex. Attribution: name the Complex and the mushaf (both in each asset's `sources`). Evidence: `sources/licenses/mushaf-*.txt`, one per mushaf. This replaces the earlier `CC-BY-NC-SA-4.0` provisional status.

### `OFL-1.1` (40 font markers)

Verified from `license: "OFL"` in each family's METADATA.pb in google/fonts. Evidence: `sources/licenses/<family>.txt`. Obligations: derivatives stay OFL; the licence and copyright notice travel with the material (collected in the built `dist/LICENSES.md`); no Reserved Font Name on modified versions (the names are in `sources[].license.reserved_font_names`). That is why marker ids are numeric and the built font is named "Ayah Markers".

Source: 13 font families from Google Fonts, all OFL. The family per asset is in `sources[].family`.

### Pending (7 font markers, `font-014`…`font-020`)

Source: 7 font families served from fonts.quran.ws (`sources[].family`). No licence is asserted, and at least one source font is explicitly not OFL. They ship flagged in the repo and in `dist/`. `python -m qa dist --exclude-unconfirmed` leaves them out.

### Enforcement

- `qa validate` refuses `confirmed` without an evidence file.
- The release workflow (`.github/workflows/release.yml`) refuses to publish while `dist/package.json` is `private`, which it is while any asset is not confirmed.

## Styles

Scan, one per printed mushaf (header, frame and marker each): `mushaf-douri`, `mushaf-hafs-adi`, `mushaf-hafs-madinah-kabir`, `mushaf-hafs-madinah-mumtaza`, `mushaf-qalon`, `mushaf-shubah`, `mushaf-sousi`, `mushaf-warsh`.

Font markers: `font-001-regular` … `font-020-regular`, with weight variants, for example `font-003-{thin,extralight,light,regular,medium,semibold,bold,extrabold,black}` and `font-010-regular-bold`.

## Scan provenance (`sources/mushafs.json`)

- douri, sousi, warsh: cited to qurancomplex.gov.sa, with `url_mirror` on `cdn.quran.ws/KFGQPC/resources/quran-qiraat/...`.
- qalon, shubah: KFGQPC prints taken from archive.org; the bytes differ from what the Complex publishes.
- hafs-adi, hafs-madinah-kabir, hafs-madinah-mumtaza: archive.org.
