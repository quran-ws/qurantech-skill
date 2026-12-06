# MP3Quran timings

Four levels in v4, all in milliseconds from the start of the surah file. Checked 2026-12-06.

## Routes
`/v4/recitations/{code}/surahs/{n}/` + `ayah-timings` | `word-timings` | `letter-timings` | `phoneme-timings` (beta).

## Entry shapes
Each level is an array of arrays in heard order.

| Level | Key | Entry |
|---|---|---|
| ayah | `data.ayahs` | `[ayah, start_ms, end_ms]` |
| word | `data.words` | `[ayah, word_position, start_ms, end_ms, occurrence]` |
| letter | | `[ayah, word_position, letter_index, start_ms, end_ms, occurrence, conf]` |
| phoneme (beta) | | `[ayah, word_position, letter_index, phoneme_index, start_ms, end_ms, occurrence, conf]` |

- Ayah `0` = basmalah. Ayah `-1` = isti'adhah.
- `occurrence` is 1 or 2 when the reciter repeats a word. Keep the repeats.
- `conf` is 0–1.
- `estimated` lists the indexes of entries that were computed, not observed.
- Pauses have no entry. Idgham can make two words overlap.
- Times can be off by up to 50 ms (decoder priming).
- The docs say: "The word timings are produced automatically and can be wrong. Show a notice next to them."

Live example, `mahmoud-husary/r1`, surah 1:
```json
{"surah":1,"complete":true,"ayahs":[[1,6409,12360],[2,12361,18030], ... ,[7,39750,53940]]}
```
Word timings for ayah 2:
```json
{"surah":1,"words":[[2,1,12361,13189,1],[2,2,13189,14069,1],[2,3,14069,14669,1],[2,4,14669,18030,1]],"estimated":[]}
```

## Parameters
- `ayah`: one number or a range.
- `from_ms`, `to_ms`: a time window. `at_ms`: what is heard at one instant.
- `view=playback` (default arrays) or `view=positions`, which groups by ayah and word position: `{ayahs: {"1": {"10": [[26225,27345],[33033,34425]]}}}`. A word recited twice has two spans.
- `estimate` (word level only).
- `include=text` adds `text{edition, ayahs[[ayah, [[word_position, rasm_uthmani, rasm_imlai, word_id], ...]]]}`. `word_id` is a word index shared across riwayat.
- Other `include` values: `alignment`, `audio`, `summary`, `segments`; word level also `held_too_long`, `prologue`, `pieces`.

## Which recitations have timings
- `GET /v4/recitations?has=ayah_timings`: 266 of 299. By riwayah: Hafs 227, Warsh 15, Qalun 12, al-Duri an Abi Amr 5, Shubah 3, al-Susi 2, al-Bazzi 2.
- Per surah file, `timings` on the surah item lists the levels, e.g. `["ayah","word","letter","phoneme"]`.
- Reciters with timings: `GET /v4/reciters?has=ayah_timings`.

## Numbering
- Element 0 of every entry is the ayah number.
- For riwayah-aligned recitations, ayah numbers and word positions follow that riwayah's mushaf (`alignment.text_source.edition`, e.g. `warsh`). Otherwise they follow Hafs.
- Example: Warsh counts 6,214 ayahs, and its Fatiha basmalah is not an ayah.
- To join to Hafs-indexed data (translations, tafsir), convert with `qiraat-ayah-map`, or fetch `/v4/surahs/{n}/text?riwayah=...&coordinates=hafs` and match on `word_id`.
- To draw on a mushaf page, use a page of the same riwayah (`quran-svg` polygons carry the mushaf's own `surah`/`ayah`).

## Follow-along pattern
```js
const API = 'https://api.mp3quran.net/v4';
const base = `${API}/recitations/${code}/surahs/${s}`;
const [{ data: A }, { data: W }] = await Promise.all([
  fetch(`${base}/ayah-timings`).then(r => r.json()),
  fetch(`${base}/word-timings`).then(r => r.json()),
]);
function at(ms) {
  const ayah = A.ayahs.find(([, a, b]) => ms >= a && ms <= b);
  const word = W.words.find(w => ms >= w[2] && ms <= w[3]);
  return { ayah: ayah?.[0], word: word && { ayah: word[0], pos: word[1] } };
}
// Play from the start of ayah 5: seek, then wait for the user to press play.
audio.currentTime = A.ayahs.find(x => x[0] === 5)[1] / 1000;
```
Stop at an ayah boundary: compare `currentTime * 1000` with the ayah's `end_ms`, then pause.

## quran-engine
`page.reciteMap(s, a, nSegments)` gives the page words for N timing segments. It returns `null` when the ayah is not complete on the page or its word count differs (the C call returns -1); then highlight the whole ayah. Move one highlight with `page.moveHighlight(h, T.word(i))`. Letter-level follow uses letter selectors or `hitTest`. The engine has no audio code of its own; its demo reads v4 `word-timings` and `letter-timings`.

## Bulk timing releases
`GET /v4/timing-releases` lists immutable sets. On 2026-12-06 there is one:
- `release`: `2026.10.8`
- `text_source`: `{edition: hafs, url: https://text.quran.ws/files/mushaf/hafs.json}`
- granularities: ayah, word, letter, phoneme
- `manifest_url`: `https://cdn.mp3quran.net/timings/2026.10.8/manifest.json`
- `recitation_url_template`: `.../recitations/{recitation_id}.json`, plus `.letters.json` and `.phonemes.json`

Pin the release id in your cache key. Redistribution rights for these files are not stated.

## v3 ayah timings
`/api/v3/ayat_timing?surah={n}&read={id}` returns `[{ayah, polygon, start_time, end_time, x, y, page}]`, times in ms, `ayah: 0` = basmalah. See [v3.md](v3.md). v4 maps a v3 `read` to `/v4/recitations/{code}/surahs/{n}/ayah-timings`; the ids differ.
