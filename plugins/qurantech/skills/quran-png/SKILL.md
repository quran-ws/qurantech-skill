---
name: quran-png
description: Use when you need an image of an ayah or an ayah range cut from the printed Hafs mushaf - a transparent PNG, a vector SVG or a print PDF - for a website, social post, slide, Canva design or print, with no code or a single URL. Triggers - png.quran.ws, quran-ws/quran-png, /api/v1/image/{surah}/{range}.png, /api/v1/surahs, /api/v1/options, /healthz, layout=mushaf or fit, aspect square/post/story/wide/banner, basmalah, width, color, background, padding, lineSpacing, wordSpacing, v= cache pinning, ayah image API, Quran image for Instagram story, Quran Canva app, self-hosting the image service, packages/composer compose(). Not for full interactive pages (use quran-svg or quran-svg-elements).
---

# quran-png

quran-png is a hosted image service from Quran.ws at `https://png.quran.ws`, with a web picker and a Canva app. It cuts an ayah or ayah range from the KFGQPC Madani mushaf artwork (Hafs, "V4 1441H") and returns a transparent PNG, an SVG or a PDF. Each word and mark is the printed snippet, placed by a translate and never scaled or stretched. There is one edition, `hafs-kfgqpc`. The service renders from the `quran-svg-elements` **v1.0.0** bundle, not from v2.0.0. Maturity: "Tool, Beta". `package.json` is version `0.1.0` (private), and the renderer version is `3`. Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

| Need | Use |
|---|---|
| A finished image of an ayah range from a URL, with no code | `quran-png` |
| Whole interactive pages in five riwayat | `quran-svg` |
| Cropping, theming or exporting in the browser with word-level control, or v2.0.0 data | `quran-svg-elements` (`page.crop()` + `toPngDataUrl()`) |
| The text of the ayah, for `alt` text or a caption | `quran-text` |

## Get it

- **Hosted API**: `https://png.quran.ws/api/v1/…`. You do not need a key or a signup. CORS is `*` on `/api/*`. API page: https://png.quran.ws/api/. Docs: https://quran.ws/tools/quran-png, https://quran.ws/docs/reference/quran-png.
- **Web picker**: `https://png.quran.ws/` (Arabic UI at `/ar/`). Pick a surah and a range, preview, download PNG, SVG or PDF, or copy the PNG link.
- **Canva app**: `apps/quran-canva`. The app is built and waiting for review for Canva's marketplace (from `/canva/`). Unverified beyond that page.
- **Self-host**: clone the repo, run `npm ci && npm run data && npm start`. See [references/self-hosting.md](references/self-hosting.md).
- There is no npm or pip package (`@quran.ws/png` and `@quran.ws/quran-png` return 404) and no CLI.

## Features

There are six endpoints. All parameters, ranges, defaults, headers and errors: [references/api.md](references/api.md).

| Endpoint | Returns |
|---|---|
| `GET /api/v1/image/{surah}/{range}.{format}` | the image |
| `GET /api/v1/image?surah=&from=&to=&format=` | the image (query form) |
| `GET /api/v1/surahs` | 114 surah records, plus the edition and the renderer version |
| `GET /api/v1/surahs/{n}` | one surah record |
| `GET /api/v1/options` | layouts, aspects, formats and parameters, as JSON |
| `GET /healthz` | `{ok, render_version, cache, rss}` |

**One ayah, a range, or to the end of the surah.** `range` is `255`, `255-257` or `1-`:
```sh
curl -O 'https://png.quran.ws/api/v1/image/1/1-7.png'
curl -O 'https://png.quran.ws/api/v1/image/112/1-.pdf'
```

**Choose the format.** Use the extension `.png` (the default), `.svg` or `.pdf`, or `?format=`. The SVG keeps `g.word[data-word-key][data-rasm-uthmani]` from `quran-svg-elements`.

**Printed layout or repacked layout.** `layout=mushaf` (the default) keeps the printed x positions and baselines. `layout=fit` repacks the words into justified lines for an aspect: `square` (1:1, the default), `post` (4:5), `story` (9:16), `wide` (16:9), `banner` (3:1), or a custom `W:H`.
```sh
curl -O 'https://png.quran.ws/api/v1/image/2/255.png?layout=fit&aspect=post&width=3000'
```

**Style.** `color` (hex, default `#231f20`), `background` (hex; without it the image is transparent), `padding` (0..400 artwork units, default 24), `lineSpacing` (0.6..3), `wordSpacing` (0.3..4, fit only), `align` (`center`, `right`, `left`; fit only), `justify=0` (fit only).
```sh
curl -O 'https://png.quran.ws/api/v1/image/18/1-10.svg?color=1e3a34'
```

**Basmalah.** A range that starts at ayah 1 begins with the basmalah. Use `basmalah=0` to leave it out. Surah 9 has no basmalah. In surah 1, the basmalah is ayah 1.

**Size.** `width` is the PNG width in pixels, from 64 to 8000 (default 2000).

**Embed in a page.** Write your own `alt` text:
```html
<img src="https://png.quran.ws/api/v1/image/2/255.png?width=1200&v=3" alt="Al-Baqarah 2:255">
```

**Long cache.** Add `v` to get `Cache-Control: public, max-age=31536000, immutable`. See the gotcha about `v` below.

**Surah metadata.** `/api/v1/surahs` returns `{edition, print, render_version, count: 114, surahs: [{number, ayahs, name_ar, name_en, name_latin, place, pages: [first, last], has_basmalah}]}`.

**Canva.** The app calls `/api/v1/surahs`, builds an image URL with a width of 3000 px, then calls `upload()` and `addElementAtPoint`. If that fails, it calls `addElementAtCursor`. The options are: layout mushaf or fit; the five aspects; the colours `#231f20`, `#57534e`, `#c4956a`, `#1e3a34` and `#ffffff`; and a basmalah toggle. The only scope is `canva:asset:private:write`. Build steps: [references/self-hosting.md](references/self-hosting.md).

## Data formats

- PNG: RGBA, rendered with `@resvg/resvg-js` at `width` (for example, `1/1-7.png` is 2000×1849).
- SVG: a standalone `<svg viewBox="0 0 W H" … data-mushaf="hafs-kfgqpc" data-riwayah="hafs" data-ayah-range="2:255-255">` with a `<title>` of the surah name and the ayah number. It is cropped to the measured ink plus `padding`. With `background`, it gets a `<rect>`.
- PDF: vector (`pdfkit` + `svg-to-pdfkit`).
- Response headers `x-quran-lines` and `x-quran-words`, and `content-disposition: inline; filename="quran-{surah}-{from}[-{to}].{ext}"`.

## Licence

| Path | Licence |
|---|---|
| `apps/`, `packages/`, `scripts/`, `deploy/`, `test/`, `.github/` | MIT |
| `data/` (rendered from artwork derived from KFGQPC) | CC BY 4.0 |
| `design/` | CC BY 4.0 |
| The Quranic text and the artwork in the images | KFGQPC terms (`NOTICE.md`) |

You do not have to give CC BY attribution when you use the images inside a product, the same as for the other Quran.ws repos.

## Gotchas

- **Only the presence of `v` is checked (open issue #2).** Any value, such as `v=1` or `v=anything`, gives a response that is cached as immutable for a year, but the image is always the current render. When you pin, use the current `render_version` (3). The API page still says "Add v=2". `/api/v1/options` says `v=3`.
- If `v` is not set, the origin sends `max-age=300, stale-while-revalidate=604800`. Through Cloudflare, path-form URLs showed `max-age=14400`.
- **Old data**: `scripts/fetch-data.mjs` pins the `artwork-v1.0.0` release asset, a mirror of `quran-svg-elements` v1.0.0. That bundle had a placeholder LICENSE and a dirty build. The `artwork-v1.0.1` mirror exists, but `main` does not use it. The fixes in elements v1.0.1–v2.0.0 (for example, corrected words on p232, p540, p470, p567, p437 and p526) are not in the service. It is unverified whether those defects show in the output. `data/index.json` `source` still names the pre-transfer repo.
- Hafs only. There are no other riwayat.
- Rate limit: 120 requests per minute per IP, on the image endpoints only. Over the limit, the response is 429 `{"error":"too many requests, slow down"}`.
- `align`, `justify` and `wordSpacing` have no effect with `layout=mushaf`.
- A range that crosses a page boundary is drawn as one image.
- In `layout=fit`, a line that needs more than 3× its natural spacing is left ragged.
- The output is an image of the print, not editable text. Write `alt` text yourself.
