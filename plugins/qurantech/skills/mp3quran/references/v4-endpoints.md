# MP3Quran API v4: routes, parameters, fields

Base `https://api.mp3quran.net/v4`. OpenAPI 3.1: `https://api.mp3quran.net/v4/openapi.json`. All routes are `GET`. No key. Checked 2026-12-06.

## Conventions
- Envelope: `{ data, meta }`. Lists add `links` (`self`, `next`). Example `meta`: `{"count":1,"catalogue_version":16,"locale":"ar"}`.
- Paging: cursor. `limit` 1–200 (default 50; default 200 on surahs, juzs, hizbs, qiraahs, riwayahs, languages). `cursor` is opaque: take it from `links.next`. `all=true` returns everything.
- `include=` embeds related data. `sort=` takes a field; prefix `-` for descending.
- `locale` is accepted on almost every route. Enum: `ar en fr ru de es tr zh th ur bn bs ug fa tg ml tl id pt ha sw`. Order of precedence: `locale` param, `Accept-Language`, then `ar`. Missing names fall back to `en`, then `ar`. v3 three-letter codes such as `eng` also resolve.
- `null` means unknown. `[]` means known to be empty. Fields are never omitted.
- Unknown query params are rejected (400 `unknown_parameter`).
- Errors: real HTTP status plus `{ "error": { code, message, field } }`.

| code | status |
|---|---|
| `invalid_parameter` | 400 |
| `unknown_parameter` | 400 |
| `not_found` | 404 |
| `audio_missing` | 404 |
| `validation_failed` | 422 |
| `rate_limited` | 429 (with `Retry-After`) |
| `internal` | 500 |
| `queue_full` | 503 |

- Rate limit: 600 requests per minute per client IP. Headers `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.
- Caching: `ETag` with `If-None-Match` gives 304. Catalogue `public, max-age=300, stale-while-revalidate=86400`. Timings `max-age=86400, stale-while-revalidate=604800`.
- CORS: `access-control-allow-origin: *`. Responses carry `x-robots-tag: noindex`.
- Store a reciter or recitation `code`, not its numeric `id`. A numeric id 301-redirects to the code, and ids can change.

## Index and health
| Route | Returns |
|---|---|
| `/v4` | Index of links. `/v4/` (trailing slash) is 404. |
| `/v4/health` | `{"data":{"status":"ok"}}` |

## Reciters
| Route | Params |
|---|---|
| `/v4/reciters` | `q` (fuzzy, Arabic or Latin), `country` (ISO 3166-1), `riwayah`, `has=ayah_timings`, `updated_since`, `include=recitations,recitations.surahs`, `sort` = `name`, `recitation_count`, `updated_at`, `id` |
| `/v4/reciters/{idOrSlug}` | `include` |

Fields: `id, code, name, name_latin, bio, birth_year, death_year, city, country, photo_url, profile_links, recitation_count, recitations, updated_at, links`.

## Recitations
| Route | Params |
|---|---|
| `/v4/recitations` | `reciter`, `riwayah`, `qiraah`, `tariq`, `style`, `occasion` (`studio`, `taraweeh`, `live`, `radio`, `unknown`), `has=ayah_timings`, `surah`, `updated_since`, `sort` = `id`, `surahs`, `updated`, `recorded_year` |
| `/v4/recitations/{id}` | `include=surahs` |
| `/v4/recitations/{id}/surahs` | `sort` = `surah`, `duration_ms` |
| `/v4/recitations/{id}/surahs/{n}` | none. The only route that returns complete file URLs. |
| `/v4/recitations/{id}/surahs/{n}/ayah-timings` | `ayah` (number or range), `include=text` |
| `/v4/recitations/{id}/surahs/{n}/word-timings` | `ayah`, `from_ms`, `to_ms`, `at_ms`, `view=playback\|positions`, `estimate`, `include=alignment,audio,summary,segments,held_too_long,prologue,pieces,text` |
| `/v4/recitations/{id}/surahs/{n}/letter-timings` | as word-timings without `estimate`; `include=alignment,audio,summary,segments` |
| `/v4/recitations/{id}/surahs/{n}/phoneme-timings` | as letter-timings. Beta. |
| `/v4/recitations/{id}/surahs/{n}/clip` | `ayah` (required; number or range), `exact`. 302 to a clip MP3; 202 with `Retry-After` while cutting; 503 `queue_full`; 404 `audio_missing`. |

Recitation fields: `id, code, reciter, riwayahs[{code, qiraah, name}], qiraahs, tariq, wajh, style, has_ayah_timings, coverage{complete, surahs[]}, total_duration_ms, audio{base, files}, torrents[{name, url, info_hash, bytes, added_on}], itunes_url, title, notes, event, occasion, place_city, place_country, recorded_year, recorded_hijri_year, surahs, updated_at, links`.

Surah item fields: `surah, duration_ms, timings[], files`. `files.original` is `{url, bytes, sha256, bitrate_kbps}`.

Live values on 2026-12-06:
- Styles: `murattal` 276, `mujawwad` 12, `muallim` 7, `featured` 3, `archival` 1.
- `occasion` was null on all 299 rows. 4 recitations carry a `tariq`.
- 214 of 299 recitations have `coverage.complete: true`.
- `total_duration_ms` can be null.

### Audio URLs
- One file: `GET /v4/recitations/{code}/surahs/{n}` → `data.files.original.url`.
- Many files: `audio.base` + `audio.files.original` with `{surah:03d}` replaced by the three-digit surah number, for each number in `coverage.surahs`.
- Tiers in the docs: `original` (source MP3), `mp3_64` (64 kbit/s mono), `opus_48` (mono Opus). Live recitations list only `original`.
- Docs example base: `https://cdn.mp3quran.net/audio/mahmoud-husary/r1/`. Live base for the same recitation: `https://server13.mp3quran.net/husr/`. Both paths answered on 2026-12-06. Use whatever the API returns.
- Files accept `Range`. The file at a URL never changes.

## Surahs, juzs, hizbs
| Route | Params | Fields |
|---|---|---|
| `/v4/surahs`, `/v4/surahs/{number}` | `sort` = `number`, `name`, `ayah_count`, `revelation` | `number, code, name, ayah_count, revelation, juzs{start,end}, hizbs{start,end}` |
| `/v4/surahs/{number}/text` | `ayah`, `riwayah`, `coordinates=own\|hafs` | `{surah, edition, counting, ayahs}`: the words of a surah in the riwayah's mushaf |
| `/v4/juzs`, `/v4/hizbs` | `sort` | `first_ayah`, `last_ayah` (e.g. juz 1: 1:1 to 2:141) |

## Qiraat and riwayat
| Route | Fields |
|---|---|
| `/v4/qiraahs`, `/v4/qiraahs/{code}` | `code, name, riwayahs, recitation_count` |
| `/v4/riwayahs`, `/v4/riwayahs/{code}` (`sort` = `qiraah`, `code`, `recitation_count`) | `code, name, qiraah, rawi, tariqs, recitation_count, counting, ayah_counts[114]` |

- 10 qiraah codes: `nafi, ibn_kathir, abu_amr, ibn_amir, asim, hamzah, kisai, abu_jafar, yaqub, khalaf_al_ashir`.
- 20 riwayah codes, pattern `{rawi}_an_{imam}`. Recitation counts (of 299): `hafs_an_asim` 236, `warsh_an_nafi` 17, `qalun_an_nafi` 15, `duri_an_abu_amr` 7, `duri_an_kisai` 6, `shubah_an_asim` 4, `khalaf_an_hamzah` 2, `susi_an_abu_amr` 2, `rawh_an_yaqub` 2, `ibn_dhakwan_an_ibn_amir` 2, `bazzi_an_ibn_kathir` 2, `ruways_an_yaqub` 1, `qunbul_an_ibn_kathir` 1, `hisham_an_ibn_amir` 1, `ibn_jammaz_an_abu_jafar` 1. No recitations for Ibn Wardan, Khallad, Abu al-Harith, Ishaq, Idris.
- `counting`: Hafs and Shubah `kufi` (6,236); Warsh and Qalun `madani_last` (6,214); al-Duri and al-Susi an Abi Amr `madani_first`; al-Bazzi `makki`; others `null`.
- Tariqs in use: `azraq`, `asbahani` (Warsh), `abu_nashit` (Qalun). The enum also lists `shatibiyyah`, `tayyibat_al_nashr`, `durrah`, `taysir`.

## Languages
`/v4/languages` (`sort`): `code, direction, name, name_en`. 21 locales.

## Radios and TV
| Route | Params | Fields |
|---|---|---|
| `/v4/radios`, `/v4/radios/{id}` | `category`, `reciter`, `include=tracks` | `id, name, stream_url, category{code,name}, is_playlist, reciter, recitation, riwayah, tracks` |
| `/v4/tv`, `/v4/tv/{id}` | | `id, name, stream_url` |

Radio categories (188 streams): `reciters` 109, `translations` 29, `ten_qiraahs` 20, `featured_recitations` 5, `seerah` 4, `duas_and_adhkar` 4, `sunnah` 4, `tafsir` 4, `seasons_of_goodness` 4, `ruqyah` 2, `fatwas` 2, `saudi_quran_radio` 1. TV: 2 HLS channels.

## Audio tafsir and podcasts
| Route | Params | Fields |
|---|---|---|
| `/v4/tafsirs`, `/v4/tafsirs/{id}` | `language` (ISO 639-1) | `id, name, kind (quran\|podcast), mufassir, language, item_count` |
| `/v4/tafsirs/{id}/items` | `surah`, `sort` = `position`, `surah`, `id` | `id, surah, position, title, url` |

One work today: an Arabic summary of al-Tabari's tafsir, `kind: quran`, 307 items. Audio only.

## Spoken translations
| Route | Params | Fields |
|---|---|---|
| `/v4/spoken-translations`, `/v4/spoken-translations/{code}` | `language`, `reciter` | `code, name, language, speaker, reciter, unit (surah\|ayah), coverage, audio` |

22 sets in: bn, bs, de, el, en (4), es, fr, ha, hu, ko, ku, ky, om, pt, ru, tr, ur (3). `bn` and `ha` are per ayah, the rest per surah. Per-ayah file name: `{surah:03d}{ayah:03d}.mp3`.

## Collections
`/v4/collections`, `/v4/collections/{code}`, `/v4/collections/{code}/items`: curated lists (the docs name `for-memorisation`). Returned 0 items on 2026-12-06.

## Search
`/v4/search`: `q` (required), `type` (`reciter,surah,riwayah,radio`), `country`, `riwayah`, `limit`. Diacritic-insensitive and typo-tolerant. Hits carry `score` (0–1) and `matched_on`.

## Timing releases
`/v4/timing-releases`, `/v4/timing-releases/{release}`: bulk, immutable timing sets. See [timings.md](timings.md).

## Not in v4
v3 `verses_timings/updated`, `videos`, `video_types`, `tadabor`; the v3 `polygon`, `x`, `y`, `page` page-highlight data; surah `start_page`/`end_page`. See [v3.md](v3.md).
