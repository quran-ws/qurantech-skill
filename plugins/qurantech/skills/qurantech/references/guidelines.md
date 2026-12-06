# Quran.ws guidelines (`quran-ws/docs`)

`github.com/quran-ws/docs` holds the guidelines for software that handles the Quran: five pages (naming,
Quranic text, versioning and corrections, engineering, repositories), each in Arabic and English, with one
sentence, an example and a check per rule. It also holds the terminology dictionary and the
`quranic-terminology` skill. The old name `quran-ws/guidelines` redirects here.

**Status (checked 2026-12-06):** every guideline page is `proposed`, and all 180 dictionary entries are
`draft`. The README says: build against a page only once it is marked `adopted`. Present these rules as
strong defaults, not as a standard. Links of the form `quran.ws/docs/guidelines/...` redirect to the
repository; read `content/en/<page>.md` there.

## Rules an app builder uses most

Rule ids are as in `content/pages/<page>.yml`.

**Naming**
- One canonical name per concept, the same in the model, the table, the foreign key and the API path
  (`four-layers`).
- Keep the Arabic term for Quranic concepts (`surah`, `ayah`, `mushaf`, `juz`, `qiraah`, `riwayah`,
  `tajwid`, `tafsir`); use plain English for general ones (`word`, `page`, `line`, `translation`).
- Plural is the code plus `s`: `ayahs`, `surahs`. Never `ayat`.
- Suffixes: `id` internal key, `number` the number a reader cites, `position` place in a sequence, `order`
  an ordering by meaning. No `index`, `idx`, `type`.
- Glosses are not names: not `verse`, not `chapter`.

**Quranic text**
- Identify before import: edition, riwayah, numbering system, version, file hash (`identify-before-import`).
- One encoding, no Unicode normalisation, no generic clean-up, an allow-list of characters.
- Length is not letters; cut on grapheme clusters (`Intl.Segmenter`), never with `slice`.
- Offsets name their text, their encoding and their unit (`offsets-name-their-text`).
- Search keys are derived copies; the source is never searched in place (`search-key-is-derived`).
- Review by code point; fail loudly; never fix by hand; never update silently.

**Versioning and corrections**
- A dataset is the unit. Put a manifest beside every file (`dataset.json`: edition, riwayah, numbering
  system, version, source hash).
- Major version on any change to a transmitted character, boundary or identifier; minor for an added layer;
  patch for metadata.
- Errata are append-only (`errata.json`), with `before` and `after` as code point sequences and a `kind`
  (`source_error`, `transmission_error`, `display_error`).
- Pin a tag, a release-asset digest or a content digest. Until a dataset is tagged, pin the commit.

**Engineering**
- Core chain: `mushaf_edition → surah → ayah → word → token`. `riwayah`, `ayah_numbering_system`, `page`
  and `line` are tables, not text columns.
- `2:255` is an ayah key only beside a declared numbering system; `2:255:3` is a word key under a declared
  tokenisation.
- API paths: `/surahs/{surah_number}/ayahs/{ayah_number}`, with explicit `riwayah` and numbering-system
  parameters that the response echoes.
- Return text with its identity: `text`, `source_hash`, dataset `version`. Paginate on ayah boundaries.
- Binary collation; no normalisation anywhere in the stack; no full-text index on the source text.
- No fallback fonts. No autoplay. Timing files name their sources. A reciter is not a rawi.
- Cache keys name the version, source hash, edition, riwayah and numbering system. A major version
  invalidates caches; put the version in the CDN path.

**Repositories and licensing**
- Default licences: MIT for code, CC BY 4.0 for data, attribution waived inside a product and required when
  the data is republished as data. Third-party material (text editions, fonts, artwork, audio) keeps its own
  terms.

## Worked examples in the repository

`examples/` holds files that follow the rules, checked by `tools/check_example_files.py`:

- `schema/quran_text.sql` and `.prisma`: tables `mushaf_editions`, `surahs`, `ayahs`, `words`, with
  `ayah_key`, `word_key`, numbering system and riwayah columns.
- `api/ayah.openapi.yml`: an ayah endpoint.
- `data/mushaf_edition.json`: a dataset manifest. `data/errata.json`: an errata file.
- `migrations/0001_rawi_to_riwayah.sql`.
- `tests/test_text_invariants.py` and `tests/truncation.js` (grapheme-safe cut).

Copy these instead of designing a schema from nothing.

## The `quranic-terminology` skill

Use it for any naming question (spellings such as `aya`, `sura`, `tajweed`, `verse`).

- Install in Claude Code: `/plugin marketplace add quran-ws/docs`, then
  `/plugin install quranic-terminology@quran-ws`. Or copy `skills/quranic-terminology/` to
  `~/.claude/skills/`. Python 3 standard library only.
- Scripts: `lookup.py` (any spelling, Arabic word or gloss to its entry), `audit_terminology.py` (report
  non-canonical names in a codebase), `spell.py` (derive a code from vocalised Arabic), `propose.py` (draft a
  new entry), `update_check.py`.
- Audit a codebase: `python3 skills/quranic-terminology/scripts/audit_terminology.py src --strict`.
  It reports and renames nothing. Configure it with `.terminology.json`; excuse one line with a
  `terminology: ignore` comment.
- Note: the audit flags the kebab-case counting-system ids that `qiraat-ayah-map` and `quran-text` use
  (`madani-first`). Add them to `external_names` in `.terminology.json` when you read those datasets.
