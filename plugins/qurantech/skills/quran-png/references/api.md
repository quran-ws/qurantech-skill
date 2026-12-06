# quran-png HTTP API

Checked 2026-12-06 against `apps/api/server.mjs` and `params.mjs` on `origin/main` @ `b81638d`, and the live `https://png.quran.ws`. The server is Hono on Node 20 or later.

Base URL: `https://png.quran.ws`. You do not need a key. CORS is `*` on `/api/*`.

## Endpoints

### `GET /api/v1/image/{surah}/{range}.{format}`

- `surah`: 1..114.
- `range`: `255` (one ayah), `255-257` (a range), or `1-` (from that ayah to the end of the surah).
- `format`: `png`, `svg` or `pdf`. If you leave out the extension, the format is `png`, unless you set `?format=`.
- All the image parameters below go in the query string.

### `GET /api/v1/image?surah=2&from=255&to=257&format=svg`

This is the query form, with the same output. `from` defaults to 1, and `to` defaults to `from`.

### `GET /api/v1/surahs`

```json
{"edition": "hafs-kfgqpc", "print": "…", "render_version": 3, "count": 114,
 "surahs": [{"number": 2, "ayahs": 286, "name_ar": "…", "name_en": "The Cow",
             "name_latin": "Al-Baqarah", "place": "madinah", "pages": [2, 49],
             "has_basmalah": true}, …]}
```

### `GET /api/v1/surahs/{n}`

This returns one record in the same shape. If `n` is not 1..114, the response is 400.

### `GET /api/v1/options`

This returns the layouts, aspects, formats and parameter notes as JSON:

```json
{"layouts": {"mushaf": "…", "fit": "…"},
 "aspects": {"square": [1,1], "post": [4,5], "story": [9,16], "wide": [16,9], "banner": [3,1]},
 "formats": {"png": "transparent raster", "svg": "vector", "pdf": "vector, print-ready"},
 "params": {"align": ["center","right","left"], "justify": "…", "basmalah": "…",
            "v": "pass v=3 to pin this renderer …", "width": "…", "color": "…", "background": "…",
            "padding": "…", "lineSpacing": "…", "wordSpacing": "…"}}
```

### `GET /healthz`

`{ok, render_version, cache: {entries, bytes, budget}, rss}`.

### Other paths

Any other path under `/api/` returns 404 `{"error": "no such endpoint: …"}`. Paths outside `/api/` serve the static web picker (`apps/web`) or redirect to `/`. The picker has these pages: `/`, `/ar/`, `/api/`, `/canva/`, `/about/`, `/privacy/`, `/terms/`, `/support/`.

## Image parameters

`parseOptions` in `params.mjs` validates every parameter. An invalid value returns 400 `{"error": "…"}`.

| Param | Values | Default | Applies to |
|---|---|---|---|
| `format` | `png`, `svg`, `pdf` | `png` | all |
| `layout` | `mushaf` (the printed plate: printed x and baseline), `fit` (words repacked into justified lines for an aspect) | `mushaf` | all |
| `aspect` | `square` 1:1, `post` 4:5, `story` 9:16, `wide` 16:9, `banner` 3:1, or `W:H` such as `4:5` | `square` | fit |
| `align` | `center`, `right`, `left` | `center` | fit |
| `justify` | on. `0`, `false`, `no` or `off` turns it off (ragged lines) | on | fit |
| `basmalah` | on. `0` leaves it out. It is used only for a range that starts at ayah 1. Surah 9 has none. In surah 1, it is ayah 1. | on | all |
| `width` | PNG pixel width, 64..8000 (`MAX_PIXELS`) | 2000 | png |
| `color` | hex `#rgb`, `#rrggbb` or `#rrggbbaa`. The `#` is optional. | `#231f20` | all |
| `background` | hex. Without it, the image is transparent. | none | all |
| `padding` | 0..400 artwork units | 24 | all |
| `lineSpacing` | multiplier, 0.6..3 | 1 | all |
| `wordSpacing` | multiplier, 0.3..4 | 1 | fit |
| `v` | any value. It makes the response cacheable as immutable. | not set | all |

In fit layout, the line width is found by bisection to match the aspect. Justification only changes the gaps between words. A line that needs more than 3× its natural spacing is left ragged.

## Response headers

| Header | Value |
|---|---|
| `content-type` | `image/png`, `image/svg+xml; charset=utf-8`, `application/pdf` |
| `etag` | an `If-None-Match` request that matches gets a 304 |
| `cache-control` | with `v`: `public, max-age=31536000, immutable`. Without `v`: `max-age=300, stale-while-revalidate=604800` from the origin. Path-form URLs through Cloudflare showed `max-age=14400, stale-while-revalidate=604800`. |
| `x-render-version` | `3` |
| `x-quran-lines`, `x-quran-words` | line and word counts of the image |
| `content-disposition` | `inline; filename="quran-{surah}-{from}[-{to}].{ext}"` |

### The `v` parameter (open issue #2)

`RENDER_VERSION` is 3 (`compose.mjs`). The server checks only that `v` is present. It does not compare the value with the renderer. So `v=1` returns today's render with a one-year immutable cache header. When the renderer changes, URLs that are already cached do not update. The API page says "Add v=2", which is out of date. Use `v=3`, and change your URLs when `render_version` from `/api/v1/surahs` or `/healthz` changes.

## Errors

| Status | Example body |
|---|---|
| 400 | `{"error": "surah must be 1..114"}` |
| 400 | `{"error": "surah 2 has 286 ayahs, got 300-300"}` |
| 400 | `{"error": "range is backwards: 5-3"}` |
| 400 | `{"error": "format must be one of png, svg, pdf, got \"gif\""}` |
| 400 | `{"error": "width must be between 64 and 8000, got 9000"}` |
| 404 | `{"error": "no artwork for S:from-to"}` (from compose) |
| 404 | `{"error": "no such endpoint: …"}` |
| 429 | `{"error": "too many requests, slow down"}` |

## Rate limit and cache

- 120 requests per minute per IP, as a token bucket (`RATE_PER_MIN`). It applies only to the image endpoints.
- The server has an LRU cache of 192 MiB (`CACHE_BYTES`).

## Examples

```sh
curl -O 'https://png.quran.ws/api/v1/image/1/1-7.png'
curl -O 'https://png.quran.ws/api/v1/image/2/255.png?layout=fit&aspect=post&width=3000'
curl -O 'https://png.quran.ws/api/v1/image/18/1-10.svg?color=1e3a34'
curl -O 'https://png.quran.ws/api/v1/image/112/1-.pdf'
curl -O 'https://png.quran.ws/api/v1/image/2/255.png?layout=fit&aspect=story&width=1080&background=fff&v=3'
curl -s 'https://png.quran.ws/api/v1/image?surah=2&from=255&to=257&format=svg' -o 2-255-257.svg
```

```js
const url = new URL('https://png.quran.ws/api/v1/image/2/255.png');
url.search = new URLSearchParams({ layout: 'fit', aspect: 'story', width: 1080, v: 3 });
const res = await fetch(url);
if (!res.ok) throw new Error((await res.json()).error);
const blob = await res.blob();
```
