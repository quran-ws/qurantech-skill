---
name: mp3quran
description: Use when an app plays Quran recitation audio, lists reciters, recitations or riwayat, follows a recitation ayah by ayah or word by word, highlights the current word from timings, or needs Quran radios, live TV, spoken translations or audio tafsir. Covers the MP3Quran API v4 (api.mp3quran.net/v4, no key, 600 requests/minute per IP) and legacy v3 (www.mp3quran.net/api/v3), ayah-timings, word-timings, letter-timings and phoneme-timings in milliseconds, clip, timing-releases, has=ayah_timings, audio.base, coverage.surahs, ayat_timing, moshaf, rewaya, and wiring timings into quran-engine (reciteMap, moveHighlight) or quran-svg highlights.
---

# mp3quran

MP3Quran is a free recitation audio library with a public JSON API. v4 (`https://api.mp3quran.net/v4`) is current: OpenAPI 3.1 at `/v4/openapi.json` (`info.version` `0.0.0`), catalogue version 16, timing release `2026.10.8`. It holds 244 reciters and 299 recitations in 15 riwayat, and timings for 266 recitations. v3 is legacy and still works. Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling
- Audio files, reciter catalogue, timings, radios, TV, spoken translations, audio tafsir: this skill.
- Mushaf page display and word highlights: `quran-engine` (canvas/native), `quran-svg` (ayah polygons), `quran-svg-elements` (word and letter SVG).
- Quranic text by riwayah: `quran-text`. Ayah number conversion between counting systems: `qiraat-ayah-map`.
- On-device recitation checking: the QuranLab notes in the `qurantech` skill. Translation text: QuranEnc notes in `qurantech`.

## Get it
- REST v4: `https://api.mp3quran.net/v4/...`. No key. CORS `*`. All routes are `GET`.
- REST v3: `https://www.mp3quran.net/api/v3/...` (the bare domain answers 301 to `www.`). See [references/v3.md](references/v3.md).
- Docs: https://docs.mp3quran.net/ (v4 only). Markdown copies: https://docs.mp3quran.net/llms-full.txt.
- TypeScript SDK `@mp3quran/sdk`, generated from the OpenAPI file: `createClient({ baseUrl: 'https://api.mp3quran.net', locale: 'en' })`. It is not on npm (checked 2026-12-06); generate a client from `/v4/openapi.json` or call the REST routes directly.
- MCP server (stdio or Streamable HTTP; env `MP3QURAN_API_URL`, `MP3QURAN_LOCALE`). The documented start line `node apps/mcp/dist/stdio.js` needs a checkout of the API repository. No npm package for it is named.
- Bulk timings: `GET /v4/timing-releases` gives a `manifest_url` and a `recitation_url_template` on `cdn.mp3quran.net`. See [references/timings.md](references/timings.md).

## Model
Reciter (`code`, e.g. `mahmoud-husary`) → Recitation (`mahmoud-husary/r1`: one riwayah, one style) → Surah (one audio file) → timings. Store `code`, not numeric `id`: ids can change, and v4 ids are not v3 ids. Responses are `{ data, meta }`; lists add `links.next` for cursor paging (`limit` 1–200, `cursor`, `all=true`). Full route and field list: [references/v4-endpoints.md](references/v4-endpoints.md).

## Features

**List recitations for a riwayah.** Riwayah codes are `{rawi}_an_{imam}` (`hafs_an_asim`, `warsh_an_nafi`, `qalun_an_nafi`, ...). Get them from `GET /v4/riwayahs`.
```js
const API = 'https://api.mp3quran.net/v4';
const r = await fetch(`${API}/recitations?riwayah=warsh_an_nafi&has=ayah_timings&locale=en&all=true`);
const { data } = await r.json();
const list = data.map(x => ({ code: x.code, reciter: x.reciter.name, style: x.style, complete: x.coverage.complete }));
```
Other filters: `reciter`, `qiraah`, `tariq`, `style`, `occasion`, `surah`, `updated_since`, `sort`.

**Find reciters.** `GET /v4/reciters?q=husari` (fuzzy, Arabic or Latin), `country`, `riwayah`, `has=ayah_timings`, `include=recitations`. Cross-type search: `GET /v4/search?q=...&type=reciter,surah,riwayah,radio`. Hits carry `score` (0–1) and `matched_on`.

**Play a surah.** Read the URL from the API. Do not build it from a host you saw in the docs.
```js
const s = await (await fetch(`${API}/recitations/mahmoud-husary/r1/surahs/1`)).json();
audio.src = s.data.files.original.url;   // user presses play; no autoplay
audio.preload = 'none';
```
For many files, use the recitation's `audio.base` plus `audio.files.original` (pattern `{surah:03d}.mp3`), only for numbers in `coverage.surahs`. Files accept `Range` requests.

**Play one ayah or a range.** `GET /v4/recitations/{code}/surahs/{n}/clip?ayah=255` (or `255-257`, optional `exact`). Answers 302 to an MP3; 202 with `Retry-After` while it cuts; 503 `queue_full`; 404 `audio_missing`. Or seek the surah file to the ayah's `start_ms`.

**Follow per ayah.**
```js
const t = await (await fetch(`${API}/recitations/mahmoud-husary/r1/surahs/1/ayah-timings`)).json();
const ayahs = t.data.ayahs;               // [[ayah, start_ms, end_ms], ...]; 0 = basmalah, -1 = isti'adhah
audio.ontimeupdate = () => {
  const ms = audio.currentTime * 1000;
  const cur = ayahs.find(([, a, b]) => ms >= a && ms <= b);
  if (cur && cur[0] > 0) showAyah(1, cur[0]);   // skip basmalah and isti'adhah
};
```

**Follow per word.** `GET .../surahs/{n}/word-timings?ayah=2` → `data.words` as `[ayah, word_position, start_ms, end_ms, occurrence]`. Add `include=text` to get each word's `word_id` and text forms. Letter timings (`letter-timings`) and phoneme timings (`phoneme-timings`, beta) add `letter_index`, `phoneme_index` and `conf`. Word timings are machine-made: show a notice beside them. Details: [references/timings.md](references/timings.md).

**Which recitations have timings.** `GET /v4/recitations?has=ayah_timings` (266 of 299). Per file, the surah item's `timings` array lists levels, e.g. `["ayah","word","letter","phoneme"]`.

**Highlight words on a `quran-engine` page.** `page.reciteMap(s, a, nSegments)` returns the page word indices of the ayah when the ayah is complete on the page and has `nSegments` words. Otherwise it returns `null`; then highlight the whole ayah. Move one highlight with `moveHighlight`.
```js
import { T } from '@quran.ws/engine';
const segs = words.filter(w => w[0] === a);              // rows [ayah, position, start, end, occurrence]
const nWords = new Set(segs.map(w => w[1])).size;         // a repeated word has two rows
const map = page.reciteMap(s, a, nWords);                 // null: follow the whole ayah
const h = page.highlight(`${s}:${a}`, { mode: 'both', ms: 120 });
audio.ontimeupdate = () => {
  const ms = audio.currentTime * 1000;
  const w = segs.find(w => ms >= w[2] && ms <= w[3]);
  if (map && w) page.moveHighlight(h, T.word(map[w[1] - 1]));
};
// Keep the engine's draw loop running (page.tick(now) each frame); see `quran-engine`.
```

**Highlight an ayah on a `quran-svg` page.** Polygons carry the mushaf's own `surah` and `ayah`, so pair a Warsh page with a Warsh-aligned recitation.
```js
const p = svg.querySelector(`path.ayahPolygon[surah="${s}"][ayah="${a}"]`);
p?.setAttribute('fill', '#15705d'); p?.setAttribute('fill-opacity', '0.25');
```
For word level on Hafs pages use `quran-svg-elements`: `page.highlight(target)` returns a handle with `.remove()`.

**Mushaf numbering for non-Hafs recitations.** Riwayah-aligned timings use the riwayah's own mushaf numbering and word positions (`alignment.text_source.edition`, e.g. `warsh`; Warsh has 6,214 ayahs). To join them to Hafs-indexed data, convert with `qiraat-ayah-map`, or call `GET /v4/surahs/{n}/text?riwayah=...&coordinates=hafs` and match on `word_id`.

**Surahs, juzs, hizbs.** `/v4/surahs[/{n}]` (`ayah_count`, `revelation`, `juzs`, `hizbs`), `/v4/surahs/{n}/text`, `/v4/juzs`, `/v4/hizbs`.

**Riwayat and qiraat.** `/v4/qiraahs` (10) and `/v4/riwayahs` (`counting`, `ayah_counts[114]`, `tariqs`, `recitation_count`). Recitations by riwayah: Hafs 236, Warsh 17, Qalun 15, al-Duri an Abi Amr 7, al-Duri an al-Kisai 6, Shubah 4, and 1–2 each for nine more.

**Radios.** `GET /v4/radios` (188 streams; `category`, `reciter`, `include=tracks`). Each has `stream_url`.

**Live TV.** `GET /v4/tv` → 2 HLS channels (`stream_url`, `.m3u8`).

**Spoken translations.** `GET /v4/spoken-translations?language=en` (22 sets). `unit` is `surah` or `ayah`; per-ayah files are named `{surah:03d}{ayah:03d}.mp3`. Label them as a translation of the meanings, not as Quran.

**Audio tafsir.** `GET /v4/tafsirs` (`kind` `quran` or `podcast`) and `/v4/tafsirs/{id}/items?surah=2`. One Arabic work today, 307 items. Audio only; no tafsir text.

**Languages.** `locale` param, then `Accept-Language`, then `ar`. 21 locales: `GET /v4/languages`. Missing names fall back to `en`, then `ar`.

**Caching.** `ETag` with `If-None-Match` → 304. Catalogue `max-age=300`; timings `max-age=86400`. Audio files at a URL never change.

## Adab for playback
- No autoplay. Start only on a user action, and set `preload="none"` on lists.
- Start and stop at ayah boundaries: seek to an ayah's `start_ms`, and stop at an `end_ms`, never mid-word.
- Name the reciter and riwayah next to the player.
- Show a notice beside word, letter and phoneme highlights: they are automatic and can be wrong.

## Data formats
Timing arrays, `view=positions`, `include=text`, bulk releases: [references/timings.md](references/timings.md). Every v4 route, parameter and field: [references/v4-endpoints.md](references/v4-endpoints.md). v3 routes and the v3 to v4 map: [references/v3.md](references/v3.md).

## Licence
None found. The OpenAPI `info` has no `license`, `termsOfService` or `contact`. The API page has no licence text, and `/eng/terms` returns 404. Rights to redistribute the audio and timings are unverified: stream from the API, and ask MP3Quran before you bundle files offline. Attribute each recitation to its reciter (and riwayah) in the UI.

## Gotchas
- Docs and live data disagree on audio hosts. Docs show `cdn.mp3quran.net/audio/<code>/<rN>/` with `original`, `mp3_64` and `opus_48` tiers. Live `audio.base` points to `server6`–`server16.mp3quran.net`, lists only `original`, and `bytes`/`sha256` are null. Always read `audio.base` or `files.original.url`.
- v4 rejects unknown query params with 400 `unknown_parameter`. `/v4/` with a trailing slash is 404.
- Do not mix v3 and v4 ids.
- Times are ms from file start and can be off by up to 50 ms. Pauses have no entry. Idgham can make words overlap.
- Keep repeated words: `occurrence` is 1 or 2 when the reciter repeats.
- Ayah `0` (basmalah) and `-1` (isti'adhah) are not ayahs of the surah. Skip them when you number ayahs.
- `collections` is documented but returned 0 items on 2026-12-06.
- 429 `rate_limited` carries `Retry-After`. Read `X-RateLimit-Remaining`.
