# quran-tajweed API reference

Checked 2026-12-06 against `origin/main` @ `b8e45f4`. The engine, React and CLI packages on npm 0.1.0 have no `dist/`, so every API below except the two data packages needs a build from the repo (`pnpm install && pnpm build`).

## Data packages (work from npm)

### `@quran.ws/tajwid-rules` (CC BY 4.0)

- Exports `.` → `rules.json`, `./schema` → `schema/rules.schema.json`.
- Under Node ESM, import JSON with `with { type: 'json' }`.

```js
import corpus from '@quran.ws/tajwid-rules' with { type: 'json' }
corpus.rules.filter(r => r.status === 'stable').length // npm: 162; main: 166
```

`topics`, `categories`, `hukums` and `rules` are arrays of objects with `id`.

### `@quran.ws/tajwid-annotations` (CC BY 4.0)

- Exports `.` and `./uthmani-hafs` → `uthmani-hafs.json`.
- Plain JSON. Slice the ayah text by code points (`[...text]`).

```js
import ann from '@quran.ws/tajwid-annotations' with { type: 'json' }
const [start, end, ri] = ann.spans['112:1'].at(-1)
ann.ruleIds[ri]                         // 'qalqalah-kubra.1'
;[...ayahText].slice(start, end).join('')
```

## Engine: `@quran.ws/tajwid` (MIT)

Source: `packages/core/src/index.ts`.

### `class Tajweed(corpus, options?)`

| Member | Returns | Notes |
|---|---|---|
| `.analyze(text)` | `Span[]` | Sorted by start ascending, then end descending, then ruleId. |
| `.matches(text, ruleId)` | `boolean` | One rule against one text. |
| `.rules` | getter | The compiled rule set. |
| `.riwayah` | getter | From the corpus. |

`TajweedOptions`:

| Option | Type | Effect |
|---|---|---|
| `only` | `string[]` | Ids at any level: rule, hukum, category or topic. |
| `school` | `string` | `ibn-al-jazari` or `ibn-al-tahhan`. Hukums with no school are always kept. |
| `includeDisabled` | `boolean` | Turns on the 18 disabled rules. |

- Disputed rules are included by default. Only disabled rules are excluded.
- The engine never changes the caller's string. It matches on an internal normalised copy and maps offsets back.
- `across-words` matches whose focus letter carries a silent-alef mark (or a round sukun on an alef) are suppressed.
- Spans overlap on purpose.

### `Span`

`{ start, end, focusStart, focusEnd, ruleId, hukumId, categoryId, topicId }`

- `start`/`end`: half-open Unicode code-point offsets. All Quranic text is in the BMP, so JS string indices give the same numbers.
- `focusStart`/`focusEnd`: the letters the ruling is about. On `main` only. The npm README's `Span` omits them.

### Span helpers

| Function | What it does |
|---|---|
| `resolveOverlaps(spans)` | Removes overlaps. The earliest span wins; on a tie the longer wins. |
| `toFocus(spans)` | Narrows each span to its focus. |
| `sliceSpan(text, {start, end})` | Code-point-safe slice. |

### Precomputed data

| Function | What it does |
|---|---|
| `unpack(annotations, corpus, ref)` | Returns `Span[]` for one ayah. Returns `[]` when the ayah has no entry. Throws if a rule index is out of range or a rule id is not in the corpus; the message names both corpus versions. |
| `packSpan(span, ruleIndex)` | Inverse of unpack for one span. |

Types: `Annotations`, `PackedSpan`.

### Rendering

| Function | What it does |
|---|---|
| `toHtml(text, spans, corpus, opts?)` | Options `{ flatten = true, colors = TOPIC_COLORS, describe }`. Emits `<span class="tajweed" data-rule data-topic style="color:…" title aria-label>`. Colours the focus only, leaves waqf marks uncoloured, inserts ZWJ at cuts. |
| `toAnsi(text, spans)` | Terminal colours (256-colour codes 166, 98, 32, 30, 136, 161, 28). No ZWJ. |
| `TOPIC_COLORS` | Topic id → hex. Values in [corpus.md](corpus.md). |

### Shaping

| Export | What it does |
|---|---|
| `clusterEnd(text, idx)` | Moves an offset past the stacked marks on its letter. |
| `bridgeJoins(chunks)` | Adds ZWJ at each cut where the letters join. No ZWJ after ء آ أ ؤ إ ا ة د ذ ر ز و ٱ, and none before ء. |
| `ZWJ` | U+200D. |

`toHtml` moves a start that lands on a mark backward to its base letter. React moves it forward with `clusterEnd(text, span.start)`. A focus that starts on a tanween mark may draw differently in the two (not checked visually).

### Editions

| Export | What it does |
|---|---|
| `editionDigest(edition)` | `async`, WebCrypto. Content digest; see [annotations.md](annotations.md). |
| `orderedReferences(edition)` | Refs in mushaf order. |
| `assertEdition(edition, sha)` | `async`. Throws `EditionMismatchError { expected, actual, editionId }`. |
| type `Edition` | `{ id, riwayah, script, source, ayahs }` |

### Normalisation and compilation

- `normalize(text)` → `Normalized { chars, srcStart, text, sourceLength }`.
- `toSourceRange(mapped, start, end, sourceLength)`.
- `compileRule`, `compileGroup`, `parseCase`, `parseGroup`; types `Scope`, `CompilableRule`, `Mapped`, `RenderOptions`.

Types: `Corpus`, `Rule`, `Hukum`, `Category`, `Topic`, `Span`, `Label`, `RuleStatus`.

## React: `@quran.ws/tajwid-react` (MIT)

Exports `TajweedText`, `TajweedLegend`, and re-exports `TOPIC_COLORS`, `bridgeJoins`, `clusterEnd`, types `Span`, `Corpus`. Peer dependency `react >=18`.

`TajweedText` props:

| Prop | Notes |
|---|---|
| `text`, `corpus` | Required. |
| `spans?` | Precomputed spans. If omitted, the text is analysed live. |
| `options?` | `TajweedOptions`; used only when `spans` is omitted. |
| `colors?` | Topic → colour map. |
| `overlapping?` | Default `false`, which runs `resolveOverlaps`. |
| `onSpanClick?` | `(span: Span) => void`. Makes each span a focusable `role="button"` that responds to Enter and Space. |
| `className?`, `style?` | On the root. |

Output: a root `<span lang="ar">` with `direction: rtl; unicode-bidi: isolate`. Each coloured run is `<span class="tajweed-span" data-rule data-hukum data-topic title aria-label>`; the label is the hukum label and the rule label, in Arabic. Waqf marks keep `color: initial`. Only the focus is coloured.

`TajweedLegend` props: `{ corpus, topics?, colors?, className? }`. Renders a `<ul>` of swatches with the Arabic topic labels.

## CLI: `@quran.ws/tajwid-cli` (MIT, bin `tajweed`)

From a built checkout: `node packages/cli/dist/index.js <command>` (not test-run for this skill).

| Command | What it does |
|---|---|
| `tajweed rules [query]` | Lists rules filtered by id, hukum or Arabic label. Marks: `✗` disabled, `!` disputed, `?` needsReview. |
| `tajweed explain <rule-id>` | Lineage, school, case, scope, status, dispute, gap, notes, corrections. |
| `tajweed gaps` | Disabled rules grouped by gap. |
| `tajweed annotate` | See flags below. |
| `tajweed verify --edition <file>` | Prints id, riwayah, ayah count and sha256; checks the riwayah. Does not compare against the annotations. |
| `help`, `-h`, `--help` | Usage. |

`annotate` flags:

- Input: `--text "…"`, or `--edition <file> [--ref s:a]…` (default every ayah), or stdin.
- `--only <id>` (repeatable), `--school <id>`.
- `--format ansi` (default; also lists the ahkam per ayah), `json` (`[{ref, spans}]`), `html` (`toHtml`), `text` (TSV `ref start end ruleId slice`, after `resolveOverlaps`).
- There is no `--include-disabled`.

## Python reader (`python/tajweed/__init__.py`, MIT)

Not on PyPI and no `pyproject.toml`. Run with `PYTHONPATH=python` or from `python/`. It reads data only.

| API | Notes |
|---|---|
| `Corpus(data)`, `Corpus.load(path)` | `.version`, `.riwayah`, `.topics`, `.categories`, `.hukums` (dicts), `.rules: dict[str, Rule]`. |
| `Corpus.lineage(rule_id)` | `(hukum, category, topic)`. |
| `Corpus.label(id)` | Any level. |
| `Corpus.stable()` | Only `status == "stable"`. Excludes disputed, unlike the TS engine. |
| `Rule` | dataclass `id, hukum, case, scope, status, label_ar, needs_review`. |
| `Annotations(data, corpus)`, `.load(path, corpus)` | Raises `ValueError` on a riwayah mismatch. `.corpus_version`, `.edition_id`, `.edition_sha256`, `.ayah_count`. |
| `Annotations.references()` | Mushaf order. |
| `Annotations.spans(ref)` | `list[Span]`; empty if absent. |
| `Annotations.verify(ayahs)` | Raises `EditionMismatch`. |
| `Span` | frozen: `start, end, rule_id, hukum_id, category_id, topic_id, focus_start, focus_end`. Offsets index a Python `str` directly. |
| `edition_digest(ayahs)` | Same digest as TS. |

Tests: `cd python && PYTHONPATH=. python -m unittest discover -s tests`.

## Repo scripts (`pnpm <script>`)

| Group | Scripts |
|---|---|
| Rule checks | `rules:validate` (schema and integrity), `rules:audit` (label vs pattern heuristic, not gating), `rules:verify` (pinned fixtures and exact totals) |
| Data | `annotate`, `conformance:freeze`, `differential` (legacy PHP oracle; needs `php`) |
| Editions | `edition:check <file>`, `edition:diff`, `make-edition <in> <out> [--id] [--riwayah]`, `import:quran-text` |
| Playground | `playground:build` |
| Debugging | `inspect <ref> [--normalized]` prints code points |
| General | `test` (vitest), `typecheck`, `build` |
