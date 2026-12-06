# text.quran.ws download service

https://text.quran.ws is live (checked 2026-12-06). It serves `main`: `/version` `file_sha256` for hafs matches main's `data/manifest.json`, so it is ahead of the 0.1.0 packages. FastAPI behind Cloudflare. Source: `service/app.py`, `service/download.py`, `service/README.md`. `deploy.yml` redeploys it on every push to main.

## Endpoints

| path | returns |
|---|---|
| `/` | the web page |
| `/download?...` | a custom export (parameters below) |
| `/editions` | per-riwayah counts, `has{}`, `absent{}`, mark counts, `surah_ayah_counts` |
| `/compare?ayah=2:255` | one Kufi ayah across all seven; each word has `differs`, `kind` (`letters`, `notation`, `vowels`) and `status` |
| `/map?from=warsh&to=hafs,duri&ayah=2:253&by=ayah\|word&format=...` | ayah or word mapping; omit `to` for all six others |
| `/files` | 50 entries with `bytes`, `sha256`, `url` |
| `/files/{path}` | a raw data file, e.g. `https://text.quran.ws/files/mushaf/hafs.json` |
| `/version` | format `quran-version`; `Cache-Control: max-age=3600`; CORS `*` |
| `/docs` | OpenAPI |

## `/download` parameters

This list comes from the live service's own error message. `service/README.md` omits `sajdah_line`, `sah`, `raised_dot` and `signs`.

| param | values | default | notes |
|---|---|---|---|
| `edition` | `hafs shubah warsh qalun duri susi bazzi` | `hafs` | |
| `text` | comma list of `rasm_uthmani`, `rasm_imlai` (Hafs only), `plain` | `rasm_uthmani` | |
| `markers` | `none`, `sign` (U+06DD + Arabic-Indic number), `brackets` (ornate parentheses), `latin` (`(255)`) | `none` | |
| `waqf`, `sajdah`, `sajdah_line`, `division`, `sah`, `raised_dot` | `1` / `0` | `1` | |
| `lines` | `1` / `0` | `0` | |
| `pages` | `1` / `0` | `0` | `# page N` lines in txt and md |
| `fields` | comma list of `surah ayah position number page line juz hizb hafs` | | no rub or thumn field |
| `surah` | `2` or `2-3` | | scope |
| `juz` | 1-30 | | scope; rejected for Bazzi |
| `hizb` | 1-60 | | scope; rejected for Bazzi |
| `page` | `3` or `1-10` | | scope |
| `ayah` | `2:255` or `2:255-2:286`, in the edition's own count | | scope |
| `by` | `ayah`, `word` | `ayah` | |
| `signs` | `columns` (per-word sign columns), `attached` | `columns` | |
| `format` | `txt json csv xml sql md` | `txt` | `xml` layout: `<quran><surah index name><ayah index text/>` |
| `prefix` | `1` / `0` | `1` | txt `surah\|ayah\|` prefix |
| `nested` | `1` / `0` | `0` | json |
| `header` | `1` / `0` | `1` | provenance header |
| `limit` | N | | |
| `inline` | `1` / `0` | `0` | |

Behaviour:
- Unknown parameters return 400 `{"error": ...}`. Example: `marks=0` returns "unknown parameter 'marks'" (the parameter is per kind, e.g. `waqf=0`).
- Responses carry `Content-Disposition`, `X-Checksum-SHA256` and CORS `*`.
- The unnumbered basmalah of al-Fatihah (warsh, qalun, duri, susi) is output as ayah 0.
- `ayah` uses the edition's own numbering. Hafs 2:255 is `edition=warsh&ayah=2:253-2:254`.

## Examples

```sh
# Hafs 1:1-1:3, txt, with ayah-end signs: header comment lines, then "1|1|<text> ۝١" per ayah
curl 'https://text.quran.ws/download?edition=hafs&ayah=1:1-1:3&markers=sign'

# Juz 30 as CSV, one row per word, with page and line
curl 'https://text.quran.ws/download?edition=hafs&juz=30&by=word&fields=surah,ayah,position,page,line&format=csv'

# Warsh surah 2 as JSON without sah signs
curl 'https://text.quran.ws/download?edition=warsh&surah=2&sah=0&format=json'

# Compare one ayah across the seven
curl 'https://text.quran.ws/compare?ayah=2:255'

# Map a Warsh ayah to Hafs and Duri
curl 'https://text.quran.ws/map?from=warsh&to=hafs,duri&ayah=2:253'

# Check the dataset version
curl 'https://text.quran.ws/version'
```

## Self-hosting

Python 3.11+: `uvicorn app:app` in `service/`. Or `docker build -f service/Dockerfile .` from the repo root. Set `QURAN_DATA` to the data directory.

## Documentation pages

quran.ws/blocks/quran-text, quran.ws/docs/reference/quran-text, quran.ws/docs/build/display-text, /docs/build/search, /docs/build/multiple-riwayat and /docs/reference/licensing all return HTTP 200. Their contents were not reviewed (unverified).
