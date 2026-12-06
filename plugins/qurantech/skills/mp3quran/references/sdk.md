# @mp3quran/sdk

The official TypeScript client for the MP3Quran API v4, generated from `/v4/openapi.json`. Published on npm
as `@mp3quran/sdk` 0.1.0 (2026-12-06), MIT. The package README lists every operation with its parameters.

```sh
npm install @mp3quran/sdk
```

```ts
import { createClient, ApiError } from '@mp3quran/sdk';
const client = createClient({ baseUrl: 'https://api.mp3quran.net', locale: 'en' });
```

## Rules of the client

- `createClient({ baseUrl, locale?, fetch? })`. `locale` is sent on every operation that takes it; the API
  default is `ar`. `fetch` replaces the global one (tests, proxies).
- One method per `operationId`: `client.listReciters()`, `client.getWordTimings()`, and so on (38).
  Each takes `{ path?, query? }` and resolves to the JSON body: `{ data }` or `{ data, meta, links }`.
- Path values are strings: `{ path: { id: 'mahmoud-husary/r1', n: '4' } }`. `getReciter` takes `idOrSlug`.
- List parameters take arrays: `include: ['text', 'alignment']`.
- `client.paginate(operationId, params)` walks cursor pages (`links.next`). Items are `unknown`; cast them to
  `components['schemas']['Radio']` and so on.
- Errors: a non-2xx answer throws `ApiError` with `status`, `code`, `message`, `field`.
- The client caches `ETag`s in memory and sends `If-None-Match`; `client.clearCache()` clears them.
- The types need the `DOM` lib or `@types/node` 18+ (they refer to the global `fetch`).

## The calls an app makes

```ts
// Recitations of one riwayah that have timings
const { data: recs } = await client.listRecitations({ query: { riwayah: 'warsh_an_nafi', has: 'ayah_timings' } });

// Audio of a surah: read the URL, never build it
const { data: surah } = await client.getRecitationSurah({ path: { id: 'mahmoud-husary/r1', n: '1' } });
const url = surah.files.original?.url;

// Ayah and word timings (ms)
const { data: ayahs } = await client.getAyahTimings({ path: { id: 'mahmoud-husary/r1', n: '1' } });
const { data: words } = await client.getWordTimings({ path: { id: 'mahmoud-husary/r1', n: '4' }, query: { ayah: '1' } });

// A clip of some ayahs: queued first, then a URL
const clip = await client.getSurahClip({ path: { id: 'mahmoud-husary/r1', n: '2' }, query: { ayah: '255' } });
if ('url' in clip) { /* clip.url is ready */ } else { /* clip.data.status === 'queued': ask again later */ }

// Text with Hafs coordinates, to join a Warsh recitation to Hafs-indexed data
const { data: text } = await client.getSurahText({ path: { number: '2' }, query: { riwayah: 'warsh_an_nafi', coordinates: 'hafs' } });
```

Other languages: call the REST routes in [v4-endpoints.md](v4-endpoints.md), or generate a client from
`https://api.mp3quran.net/v4/openapi.json`.
