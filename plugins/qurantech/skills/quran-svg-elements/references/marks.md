# Mark registry (`schema/mark-taxonomy.json`, registry v2.0)

Checked 2026-12-06 against the v2.0.0 bundle. The registry has 36 names. 35 are active. `waqf_mamnu` is inactive. `waqf` is active, but it occurs 0 times in this print. Each name appears in the files as `path[data-mark="<name>"]`.

| Category | Names | Family (registry) | Emitted `data-mark-family` |
|---|---|---|---|
| harakah | `fathah` `kasrah` `dammah` `sukun` `shaddah` | `null` | `diacritic` |
| tanwin | `tanwin_al_fath` `tanwin_al_kasr` `tanwin_al_damm` | `tanwin` | `diacritic tanwin` |
| letter_dot | `dot` `two_dots` `three_dots` | `dots` | `dots` |
| orthographic | `hamzah` `hamzat_al_wasl` `omitted_alif` `maddah` `small_waw` `small_yaa` `small_noon` | `null` | `maddah` is emitted as `diacritic`. The others have no family. |
| dabt | `rounded_zero` `rectangular_zero` | `sifr` | `sifr` |
| dabt | `small_meem` (iqlab; high U+06E2, low U+06ED) | none | none |
| waqf | `waqf_jaiz_mustawi_al_tarafayn` (U+06DA), `waqf_jaiz_wasl_awla` (U+06D6), `waqf_jaiz_waqf_awla` (U+06D7), `waqf_lazim` (U+06D8), `waqf_al_muanaqah` (U+06DB), `waqf`, `waqf_mamnu` (U+06D9, inactive, not in this print) | `waqf` | `waqf` |
| reading_sign | `saktah` `seen_al_qiraah` `imalah` `ishmam` `tashil` | `reading_sign` | `reading_sign` |
| standalone | `sajdah_mark` `sajdah_line` | `sajdah` | `sajdah` |
| standalone | `hizb` | | |

Count: 5 + 3 + 3 + 7 + 3 + 7 + 5 + 3 = 36.

`sajdah` and `hizb` are also used as group-level `data-mark` values, on `g.sajdah-mark` and `g.division-mark`.

The reading signs are named by their site, not by their code point. U+06DC is `saktah` at 5 sites and `seen_al_qiraah` at 2. U+06EC is `ishmam` at 12:11 and `tashil` at 41:44.

## Registry and files disagree

For harakahs and `maddah`, the registry gives `family: null`, but the files write `data-mark-family="diacritic"`. The attribute is a list of tokens. Select with `~=`:

```js
svg.querySelectorAll('path[data-mark-family~="tanwin"]');   // works
svg.querySelectorAll('path[data-mark-family="tanwin"]');    // misses "diacritic tanwin"
```

A safer way is to select by name. mushaf.js does this: it maps a family to `data-mark` names through its own copy of the registry (`MARK_REGISTRY`, `markNames()`, `familyOf()`, `categoryOf()`). The mushaf.js families are `dots`, `waqf`, `tanwin`, `sifr`, `sajdah` and `reading_sign`. It adds three aliases: `diacritic` (harakahs, tanwin and `maddah`), `harakah` and `vowels`.

## Special sites (FORMAT §9)

- 15 sajdah groups. On p379 and p480, the sajdah is one group, keyed 27:26 and 41:38. mushaf.js counts sajdahs by `data-mark="sajdah_mark"`, not by group.
- 199 hizb rosettes for 240 rubʿ boundaries. The 41 boundaries with no rosette are all at ayah 1. To find every boundary, use the `data-*-start` attributes or `index/divisions.json`.
- 3 muʿanaqah pairs: `mnq-2-2-1`, `mnq-5-26-1`, `mnq-5-41-1`. The two partners are not next to each other.
- Iqlab meems with no `data-iqlab`: 2:265:12, 37:11:12, 38:42:4, 74:51:3.
- One mark on p1 (`1:2:1`) has no name.
- Issue #28: on p540, one kasratan is emitted as two kasrahs (2,533 against 2,534).

## Rules

- Do not assign marks to words by geometry. Tanwin and the small waw or yaa extend into the gap before the next word, and word boxes overlap. Trust the `g.word` parent.
- `data-element-id` (not stable across builds) and `data-sig` (a shape hash, and 98 signatures serve more than one name) are only in dev builds. Do not use them as keys.
