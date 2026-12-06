# quran-tajweed rule corpus

Checked 2026-12-06 against `origin/main` @ `b8e45f4` and npm 0.1.0 / release v0.4.3.

## File

- `packages/rules/rules.json` is the source of truth. Published as `@quran.ws/tajwid-rules`.
- Schema: `packages/rules/schema/rules.schema.json`. Its `$id` `https://quran.ws/schema/tajweed-rules-0.4.json` returns 404.
- Top-level keys: `$schema, version, riwayah ("hafs-an-asim"), provenance ({"source":"tajweed.quranpedia.net"}), topics, categories, hukums, rules`. Required: `version, riwayah, topics, categories, hukums, rules`.

## Counts

| | main | npm 0.1.0 / v0.4.3 |
|---|---|---|
| corpus `version` | 0.4.2 (not bumped) | 0.4.2 |
| topics → categories → hukums → rules | 7 → 28 → 59 → 186 | 7 → 27 → 58 → 182 |
| stable / disabled / disputed | 166 / 18 / 2 | 162 / 18 / 2 |
| `needsReview` | 18 | 12 |
| `corrections` | 9 | not counted |

## Hierarchy

topic → category → hukum → rule.

- A **rule** is one matchable pattern. A **hukum** is the ruling those patterns teach.
- Rule ids are stable slugs `<hukum>.<n>`, for example `madd-muttasil.2`. The rules README calls them "the contract": store them and join on them.
- Legacy integer ids are not published.

## Rule fields

Required: `id, hukum, case, scope, status, label`.

| Field | Meaning |
|---|---|
| `id`, `hukum` | Rule id and its hukum. |
| `case` | The CASE pattern. |
| `scope` | `within-word`, `across-words` or `either`. |
| `status` | `stable`, `disputed` or `disabled`. |
| `label.ar` | Arabic description. Labels are Arabic only. |
| `notes` | Label. |
| `gap` | Disabled rules only. |
| `statusReason` | Free text. |
| `needsReview` | Boolean. |
| `corrections` | `[{field, was, reason}]`. |
| `disputed` | `{finding, raised_by, occurrences[], resolved_by?}`. |
| `matchAgainst` | `"normalized"` (default) or `"original"`. |
| `focus` | `[from, to]`, inclusive CASE group indices. |
| `focusStartsAt` | `"tanween"`. |
| `startFrom` | Legacy. The engine ignores it; only `conformance/legacy` scripts read it. |

Hukum: `{id, category, label, school?: {id, scholar}}`. Schools `ibn-al-jazari` and `ibn-al-tahhan` appear on 8 tafkheem-rank hukums. Rules carry no school.

Category: `{id, topic, label, empty?}`. Empty: `letter-relations-misc`, `izhar-mutlaq-annexed`.

## Topics and palette (`TOPIC_COLORS`)

| Topic id | Arabic label | Colour |
|---|---|---|
| `tafkheem-tarqeeq` | التفخيم والترقيق | `#c2410c` |
| `letter-relations` | علاقات الحروف | `#7e22ce` |
| `noon-tanween` | النون والتنوين | `#0369a1` |
| `meem-sakinah` | الميم الساكنة | `#0f766e` |
| `mushaddadatan` | المشددتان | `#a16207` |
| `madd` | المد | `#be123c` |
| `qalqalah` | القلقلة | `#15803d` |

One colour per topic, because readers cannot tell apart more than about 12 colours. A test (`packages/react/test/palette.test.ts`) keeps the palette equal to the topic list.

## Categories and hukums (main)

- **tafkheem-tarqeeq**
  - `tafkheem-ranks`: `tafkheem-rank-{1,2,3,4,5-relative}-jazari`, `tafkheem-rank-{1,2,3-relative}-tahhan`
  - `always-tarqeeq-letters`: `always-tarqeeq` (disabled)
  - `ikhfa-ghunnah-quality`: `ikhfa-ghunnah-{tarqeeq,tafkheem}`
  - `lam-jalalah`: `lam-jalalah-{tafkheem,tarqeeq}` (both disabled)
  - `raa-rules`: `raa-tafkheem`, `raa-tarqeeq`, `raa-either-permissible`
  - `alef-quality`: `alef-{tafkheem,tarqeeq}` (both disabled)
- **letter-relations**
  - `mutamathilain-sagheer`: `mutamathilain-idgham-kamil` (.1–.37), `mutamathilain-izhar` (.1–.30)
  - `mutajanisain-sagheer`: `mutajanisain-idgham-naqis`, `mutajanisain-ikhfa-shafawi`
- **noon-tanween**: `izhar-halqi`, `idgham-bi-ghunnah`, `idgham-bila-ghunnah`, `idgham-kamil`, `idgham-naqis`, `iqlab`, `ikhfa-haqiqi` (each as `-noon` and `-tanween` hukums), and `izhar-mutlaq`
- **meem-sakinah**: `idgham-shafawi-meem`, `ikhfa-shafawi-meem`, `izhar-shafawi-meem`
- **mushaddadatan**: `noon-mushaddadah`, `meem-mushaddadah`
- **madd**
  - `madd-tabee`: `madd-tabee-kalimi`, `madd-iwad`, `madd-silah-sughra`, `seven-alefs`, `seven-alefs-khulf`
  - `leen-letters`: `leen-waw`, `leen-yaa`
  - `madd-far-hamz`: `madd-badal`, `madd-muttasil`, `madd-munfasil`
  - `madd-lazim`: `madd-lazim-kalimi-muthaqqal`, `madd-lazim-kalimi-mukhaffaf`, `madd-lazim-harfi`
  - main only: `madd-arid` → `madd-arid-lissukoon` (.1–.4, all `needsReview`)
- **qalqalah**: `qalqalah-sughra`, `qalqalah-mutatarrifa`, `qalqalah-kubra` (ayah ends only, 422 ayahs)

## CASE notation

Source: `docs/case-notation.md`, `packages/core/src/compile.ts`.

| Notation | Meaning |
|---|---|
| `[ا ب ت]` | One of these. A space separates alternatives, so a group cannot hold a sequence. |
| `+` | Followed by. |
| a run of tatweel `ــــ` | Wildcard for one character (compiles to `.`). |
| `نهاية الكلمة` | Anchor: end of word. |
| `بداية الكلمة` | Anchor: start of word. |
| `نهاية الآية` | Anchor: end of the analysed passage (the ayah end when you pass one ayah). |
| `غير مدغم` | Anchor: not assimilated into the next letter (negative lookahead). |
| `الألف الخنجرية` | U+0670 |
| `واو صغيرة` | U+06E5 |
| `ياء صغيرة` | U+06E6 |
| `علامة المد` | U+0653 |

How a pattern compiles:

- Brackets are decoration; whitespace inside a group collapses.
- Diacritics and Quranic marks are always allowed between groups.
- `within-word`: no space allowed. `either`: optional space. `across-words`: exactly one word break, before the last group.
- A group that lists both a bare waw (or yaa) and the sukun form makes the bare form match sakin only.
- A shadda pattern tolerates a vowel written between the letter and the shadda.
- `focus` becomes the named capture `focus`, compiled with the regex `d` flag.

`matchAgainst: "original"` matches the raw text. It is used for marks that the normaliser strips. On main 11 rules use it: `madd-silah-sughra.1–2`, `seven-alefs.1–6`, `madd-lazim-kalimi-mukhaffaf.1`, `madd-lazim-harfi.1`, `madd-arid-lissukoon.4`. The rules README and case-notation.md still say "Only two rules do".

## Disabled rules (18, same on npm and main)

Disabled rules stay in the file and are never deleted. `includeDisabled` turns them on.

| `gap` | Rules |
|---|---|
| `ambiguous-wildcard` | 6 |
| `unsupported-optional-group` | 3 |
| `unsupported-exception` | 2 |
| `unsupported-negation` | 2 |
| `needs-rule-composition` | 2 |
| `not-a-pattern` | 2 |
| `unsupported-token` | 1 |

## Disputed rules (2; spans still published)

- `qalqalah-kubra.1` at 42:2: the letter stopped on is the fa of the letter name qaf.
- `madd-lazim-harfi.1` on the ayn of the disjoined letters (19:1, 42:2): madd leen with two wujuh.

Each carries `finding`, `raised_by` and `occurrences`.

## Coverage limits (`docs/coverage.md`)

Not covered: madd tabii harfi (so 20:1 has no spans), qalqalah at mid-ayah stops, madd al-farq, madd al-silah al-kubra, sakt, waqf and ibtida, isti'adha and basmalah rulings, mutabaidain, and the kabir forms of mutamathilain and mutajanisain. Izhar shafawi at 7:1 and 13:1 is not marked. Madd lazim harfi is not split into muthaqqal and mukhaffaf. coverage.md does not yet mention main's madd arid lissukoon.

## Review process (`CONTRIBUTING.md`)

A matching change needs a scholarly source; fixtures (one must-match, one must-not) in `conformance/` and `scripts/verify-rules.ts`; a `corrections` entry plus `needsReview: true` when a rule changes; and before/after match counts over the mushaf. A reviewer qualified in tajwid approves rules, not whoever has merge rights. Disable a rule with a `gap`; never delete it. Contributors must not type, copy or log Quranic text, apply NFC, or strip unknown U+06D6–U+06ED marks.
