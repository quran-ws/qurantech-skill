# QuranEnc (translations of the meanings)

Use QuranEnc for translations of the meanings of the Quran, and nothing else. QuranEnc.com, "Encyclopedia of the Noble Quran", publishes reviewed translations: 78 translations in 58 language codes on 2026-12-06. No key, CORS open. Checked 2026-12-06.

Not for tafsir, i'rab or other Arabic scholarly content (use [quranpedia.md](quranpedia.md)), and not for audio recitation (use the `mp3quran` skill).

Follow the `qurantech` skill's adab rules.

## Access
- Base `https://quranenc.com/api/v1`. All routes are `GET` except `POST /translations/note`.
- Docs: https://quranenc.com/en/home/api/, https://quranenc.com/llms.txt, OpenAPI at https://quranenc.com/openapi.json.

## Endpoints

### Catalogue
| Route | Returns |
|---|---|
| `GET /translations/list` | `{translations: [...]}`, all translations |
| `GET /translations/list/{iso}?localization={locale}` | translations for one language; titles in `locale` |
| `GET /translations/languages` | languages that have translations |
| `GET /translations/isocodes` | ISO codes |
| `GET /translations/locales` | UI locales |
| `GET /translations/sowar_locales` | locales that have surah names |
| `GET /translations/sowar_names?iso_code=xx` | object keyed `"1"` to `"114"`; bad locale → 400 `{"error":"Invalid locale"}` |

`/translations/list/ar` returns `[]`: there is no Arabic "translation".

List item fields: `key, direction, language_iso_code, version, last_update` (unix seconds), `title, description, file, database_url` (SQLite zip), `database_uncompressed_url` (`.sqlite`), `pdf_url`, `pdf_pure_url`, `pdf_mobile_url` (each with size and cover), `epub_url`, `csv_url`, `xml_url`, `excel_url` (with sizes), `audio_path`. A missing format is `null`.

English keys on 2026-12-06: `english_rwwad` 1.0.21, `english_saheeh` 1.1.2, `english_hilali_khan` 1.1.3.

### Text
| Route | Returns |
|---|---|
| `GET /translation/sura/{key}/{sura}` | `{"result":[{id, sura, aya, arabic_text, translation, footnotes}, ...]}` |
| `GET /translation/aya/{key}/{sura}/{aya}` | `{"result":{id, sura, aya, arabic_text, translation, footnotes}}` |

- Numbers come back as strings (`"sura":"2"`).
- `?without_footnotes_symbols=1` removes the `[n]` markers from `translation`.
- `footnotes` is one string: lines of `[n] text` separated by `\n`. Split on `\n` and match `[n]` to the markers.
- Some samples prefix the translation with the ayah number, e.g. `(1) `. The docs show it for `english_saheeh` on the sura route; a live aya call did not. Handle both.
- Unknown key or bad numbers → HTTP 404 with an empty body.
- `arabic_text` is Uthmani Hafs text matching the KFGQPC Uthmanic Hafs font v20. QuranEnc offers `Hafs_20.zip` (`Hafs_20.ttf`, `.woff2`, and `Quran_text.csv` with 6,236 rows `id,sura,aya,uthmani`). For the Quranic text itself, prefer `quran-text`.

```js
const r = await fetch('https://quranenc.com/api/v1/translation/aya/english_saheeh/2/255?without_footnotes_symbols=1');
if (!r.ok) throw new Error('not found');           // 404, empty body
const { result } = await r.json();
show({ ref: `${result.sura}:${result.aya}`, text: result.translation, source: meta.title, version: meta.version });
```

### Versions and update checks
| Route | Returns |
|---|---|
| `GET /translations/updates?key=K` | `{key, version, last_update, ...}` plus download URLs |
| `GET /translations/versions/{from_ts}` | `[{key, version, last_update}]` changed since `from_ts` (unix seconds; `0` = all) |

Store `key`, `version` and `last_update` with every cached translation. Poll `versions/{last_check}` and re-download what changed.

### Bulk download
For more than a few ayahs, download the file instead of calling the aya route thousands of times (QuranEnc's own guidance). Formats from the list item: SQLite (`database_url` zip, `database_uncompressed_url`), CSV, XML, Excel, EPUB, PDF (normal, pure, mobile). Check each URL for `null`.

### Audio translations
Static files: `https://d.quranenc.com/data/audio/{key}/{SSS}{AAA}.mp3` (three-digit surah and ayah). Only some translations have audio; a missing file is 404. The list item's `audio_path` shows where it exists.

### Notes (write)
`POST /translations/note`. Required: `translation_key`, `sura`, `aya`, `note`. Optional: `version`, `suggested_translation`, `name`, `email`, `source`. Returns 201 `{"status":1}`.

This sends feedback to human reviewers. Call it only when the user explicitly asks to submit a note, with text the user wrote. Never call it from tests, retries or automation.

## Numbering
QuranEnc uses Hafs (Kufan) `sura:aya`. If the app shows another riwayah, convert the reference to Hafs first with `qiraat-ayah-map` (or the `quran-text` ayah map), then look it up. One riwayah ayah can map to two Hafs ayahs: show both translations.

## Labelling and attribution
- Label the text as a translation of the meanings, not as the Quran.
- Show the translation `title` (and translator from `description`) beside the text.
- Keep the text unaltered. Removing `[n]` markers with the API flag and moving footnotes into a footnote UI is fine; rewording is not.
- Show the version when users may compare or report issues.

## Licence
No licence or terms found. `https://quranenc.com/en/home/terms` returns 404, and the API carries no licence field. Terms are unverified: say so to the user, attribute every translation, and ask QuranEnc before redistributing files.
