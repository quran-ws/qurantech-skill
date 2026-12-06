---
name: quran-tajweed
description: Use when colouring tajwid (tajweed) rules on Quran text, explaining which ruling applies at a letter, building a tajwid legend or learning tool, or reading tajweed spans from Quran.ws quran-tajweed. Triggers - @quran.ws/tajwid, @quran.ws/tajwid-rules, @quran.ws/tajwid-annotations, @quran.ws/tajwid-react, @quran.ws/tajwid-cli, the `tajweed` CLI, TajweedText, TajweedLegend, Tajweed.analyze, unpack, toHtml, TOPIC_COLORS, rules.json, uthmani-hafs.json, CASE notation, hukum, rule ids like madd-muttasil.2, code-point offsets, edition digest, focus spans, tafkheem schools (Ibn al-Jazari, Ibn al-Tahhan), tajweed playground, conformance, the Python tajweed reader, github.com/quran-ws/quran-tajweed.
---

# quran-tajweed

A corpus of tajwid rules for Hafs an Asim only, written by scholars in an Arabic pattern notation (CASE), plus precomputed spans for the whole mushaf. The repo also has a TypeScript engine that compiles the rules to regexes and returns code-point offsets (never markup), React components, a CLI, a Python reader and an offline playground. It is a port of the system behind tajweed.quranpedia.net. Latest release v0.4.3 (2026-09-12); npm 0.1.0; `main` is 20 commits ahead of v0.4.3. No CI ran at release time. 18 rules on main need scholarly review; 2 are disputed. Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Pick this or a sibling

- Use this skill for tajwid colouring and tajwid rule data, Hafs only. Other riwayat are not supported (issue #5).
- Get the Quran text itself from `quran-text`. The spans here index a different text (see Gotchas).
- Draw mushaf pages with `quran-svg`, `quran-svg-elements` or `quran-engine`. This skill only gives offsets into a plain ayah string.
- Map ayah numbers between counting systems with `qiraat-ayah-map`.
- Play recitation with `mp3quran`. For an overview of all blocks, see `qurantech`.

## Get it

What actually works differs from the README. Only the two data packages work from npm.

| Route | Name and version | State |
|---|---|---|
| npm data | `@quran.ws/tajwid-rules@0.1.0` (CC BY 4.0) | Works. Exports `.` (rules.json) and `./schema`. |
| npm data | `@quran.ws/tajwid-annotations@0.1.0` (CC BY 4.0) | Works. Exports `.` and `./uthmani-hafs`. |
| npm engine | `@quran.ws/tajwid@0.1.0` (MIT) | Broken. Only package.json and README; import fails with `ERR_MODULE_NOT_FOUND .../dist/index.js`. |
| npm React | `@quran.ws/tajwid-react@0.1.0` (MIT) | Does not install: dependency `workspace:*` gives `EUNSUPPORTEDPROTOCOL`. |
| npm CLI | `@quran.ws/tajwid-cli@0.1.0` (MIT, bin `tajweed`) | Does not install, same cause. `npx @quran.ws/tajwid-cli` from the README cannot work. |
| GitHub release | v0.4.3: rules, annotations, schema, `tajweed-playground.html`, `SHA256SUMS.txt` | Works. `gh release download v0.4.3 -R quran-ws/quran-tajweed`, then `shasum -a 256 -c SHA256SUMS.txt`. |
| Repo | `github.com/quran-ws/quran-tajweed` | The only source for the engine, React, CLI, Python and the `editions/` text. |
| PyPI | none | Not published. Use `PYTHONPATH=python`. |

The npm data equals release v0.4.3 (182 rules, 147,255 spans, no focus fields). `main` has 186 rules, 153,809 spans and focus fields; it is not released.

To use the code, build from the repo (pnpm@9.15.0, Node 18 or later). The v0.4.3 notes say `pnpm build` built core, cli and react; a clean build was not re-run for this skill:

```sh
git clone https://github.com/quran-ws/quran-tajweed && cd quran-tajweed
pnpm install && pnpm build
```

The README's documentation links (quran.ws/blocks/quran-tajweed, quran.ws/docs/...) redirect to GitHub. The schema `$id` URL returns 404. Read the repo's `docs/` folder.

## Features

Full signatures: [references/api.md](references/api.md).

**Precomputed spans, no code (works from npm).** Spans are half-open code-point offsets into `editions/uthmani-hafs.json`, which you take from the repo.

```js
import corpus from '@quran.ws/tajwid-rules' with { type: 'json' }
import ann from '@quran.ws/tajwid-annotations' with { type: 'json' }
const text = edition.ayahs['112:1']           // edition = repo editions/uthmani-hafs.json
for (const [start, end, ri, fs, fe] of ann.spans['112:1'] ?? []) {
  const ruleId = ann.ruleIds[ri]              // e.g. 'qalqalah-kubra.1'
  const part = [...text].slice(fs ?? start, fe ?? end).join('')  // fs/fe exist on main only
}
```

**Engine (build from repo).** `new Tajweed(corpus, { only, school, includeDisabled })`, then `.analyze(text)` returns `Span[]` and `.matches(text, ruleId)` returns a boolean. Disputed rules are included by default; disabled rules are not.

```ts
import { Tajweed, unpack, toFocus, resolveOverlaps, sliceSpan } from '@quran.ws/tajwid'
const live = new Tajweed(corpus, { school: 'ibn-al-jazari' }).analyze(text)
const pre = unpack(ann, corpus, '2:255')      // [] for an ayah with no entry
for (const s of resolveOverlaps(toFocus(pre))) console.log(s.ruleId, s.topicId)
```

**HTML and terminal output.** `toHtml(text, spans, corpus, { flatten, colors, describe })` writes `<span class="tajweed" data-rule data-topic style title aria-label>`. It colours the focus only, leaves waqf marks uncoloured and inserts ZWJ at cuts. `toAnsi(text, spans)` prints for a terminal.

**React (build from repo).** `TajweedText` and `TajweedLegend`. Peer dependency `react >=18`.

```tsx
<TajweedText text={text} corpus={corpus} spans={unpack(ann, corpus, '2:255')} onSpanClick={s => show(s.ruleId)} />
<TajweedLegend corpus={corpus} />
```

**CLI (build from repo).** Run `node packages/cli/dist/index.js <command>` (path not test-run). Commands: `rules [query]`, `explain <rule-id>`, `gaps`, `annotate`, `verify --edition <file>`.

```sh
node packages/cli/dist/index.js annotate --edition editions/uthmani-hafs.json --ref 2:255 --format text
```

**Python reader (repo only).** It reads the data; it does not run the engine.

```sh
cd python && python3 -c 'import json; from tajweed import *
c=Corpus.load("../packages/rules/rules.json"); a=Annotations.load("../packages/annotations/uthmani-hafs.json", c)
ed=json.load(open("../editions/uthmani-hafs.json")); a.verify(ed["ayahs"])
print([s.rule_id for s in a.spans("112:1")])'
```

**Edition check.** Before you apply offsets to a text, compare digests. TS: `await assertEdition(edition, ann.edition.sha256)` throws `EditionMismatchError`. Python: `a.verify(ayahs)` raises `EditionMismatch`. For your own text, run `pnpm edition:check <file>` or `pnpm annotate <edition.json> [out.json]`; convert source shapes with `pnpm make-edition`.

**Palette.** `TOPIC_COLORS` gives one colour per topic (7), not per hukum. No CSS file and no dark palette ship. Show a legend, put the ruling in `aria-label`, colour the focus only and never colour waqf marks.

**Cluster-safe drawing.** `clusterEnd(text, i)` keeps a letter with its marks. `bridgeJoins(chunks)` adds ZWJ so a word stays joined across a colour change. These change only the drawing, never offsets or copied text (fixed in v0.4.3, issue #31).

**Playground.** `playground/index.html` (also a v0.4.3 release asset) is one 1.5 MB file with the engine, corpus and text inlined. It works offline: surah and ayah selects, topic chips, overlap toggle, per-rule isolate, custom text. The hosted copy named in the README redirects to GitHub.

**Conformance.** `pnpm test` runs the frozen digests (`conformance/frozen.json`, hashes only), fixtures and span tests. `pnpm differential` re-runs the legacy PHP oracle (needs `php`): 147 of 154 comparable rules agree; the 7 differences are in `docs/divergences.md`. `pnpm rules:verify` checks pinned fixtures and exact totals.

## Data formats

- Corpus `packages/rules/rules.json`: topic, category, hukum, rule (7, 28, 59, 186 on main). Rule ids are stable slugs `<hukum>.<n>`; store and join on them. Labels are Arabic only. See [references/corpus.md](references/corpus.md).
- Annotations: `{corpusVersion, riwayah, edition: {id, sha256, ayahCount}, ruleIds, spans: {"s:a": [[start, end, ruleIndex, focusStart?, focusEnd?]]}}`. See [references/annotations.md](references/annotations.md).
- Editions: `{id, riwayah, script, source, ayahs: {"s:a": text}}`. Two in the repo, in no package.

## Licence

| Path | Licence |
|---|---|
| `packages/` (code), `playground/`, `python/`, `scripts/`, `.github/` | MIT |
| `packages/rules/`, `packages/annotations/` (file-level LICENSE) | CC BY 4.0, "Copyright (c) 2026 Quranpedia" |
| `conformance/`, `docs/`, `editions/` | CC BY 4.0 |
| `editions/hafs-quran-text.json` | KFGQPC usage terms, reproduced in LICENSE |
| `editions/uthmani-hafs.json` | provenance unknown; LICENSE does not assert a source |

The data LICENSE files ask for the attribution "Tajweed Rule Corpus, Quranpedia — https://github.com/quranpedia/tajweed-engine" (that URL now redirects to quran-ws/quran-tajweed). Quran.ws waives CC BY attribution for use inside a product. Attribution is still required when you republish the data as data. ML training counts as use.

## Gotchas

1. The npm code packages are unusable. Use the data packages, or build from the repo.
2. Counts differ by source. Root README: 182 rules, 147,255 spans (release data). rules README: 186. annotations README: "153,809 spans from 168 rules" (168 is `ruleIds`; 132 rules produce spans). Read counts from the file you load.
3. `main` did not bump `corpus.version` (still 0.4.2) after adding `madd-arid-lissukoon.1`-`.4`. `unpack` with the npm corpus on main's annotations throws on those ids.
4. Both tafkheem schools are on by default. The annotations hold Ibn al-Jazari and Ibn al-Tahhan spans (6,057 exact duplicates, 4,342 ayahs with both; issue #8, open). Rules have no school; filter through `corpus.hukums[].school`.
5. No span does not mean no ruling. 20:1 has no spans. Not covered: madd tabii harfi, qalqalah at mid-ayah stops, madd al-farq, silah kubra, sakt, waqf and ibtida, isti'adha and basmalah rulings, and others in `docs/coverage.md`. Never present the output as complete tajwid.
6. Issue #25 (open): 37 stable rules produce zero matches and have no pinned fixture, so a correct zero looks the same as a broken rule.
7. The offsets fit only the exact `uthmani-hafs` string. It is not the KFGQPC text in `quran-text`. The KFGQPC-derived `hafs-quran-text.json` is in the repo but has no published annotations yet. The two differ in 4 ayahs (11:41, 27:20, 36:22, 52:37).
8. Never NFC-normalise. It rewrites Uthmani code points and every offset moves.
9. `tajweed verify` only prints the id, riwayah, ayah count and sha256 and checks the riwayah. It does not compare against the annotations, despite its usage text.
10. Python `Corpus.stable()` yields only `status == "stable"`, so it drops disputed rules. The TS engine includes them.
11. `startFrom` is a legacy field; the engine ignores it. There is no `--include-disabled` CLI flag.
12. Open PRs that may change rules: #46, #45 (mark `mutamathilain-idgham-kamil.32`-`.37` disputed), #44, #4, #3, #2, #1. Issue #35: the README lost caveats.
