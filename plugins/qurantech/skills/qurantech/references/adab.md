# Adab: handling the Quranic text in software

These rules apply to every block and every source in this plugin. The rules in the first section come from the
Quran.ws guidelines (`quran-ws/docs`). There they are `proposed`, not `adopted`: treat them as the house rules
of this skill, not as a published standard. Each line names its rule.

## Text integrity and display

These rules are the Quran.ws guidelines, stated once there and copied here by
`tools/generate_adab.py` in quran-ws/docs. Each line names its rule; the page
carries the example and the check that catches a violation.

- **Never edit the source in place; any processing produces a new copy or a new layer, and the source stays reproducible from the published original.** (Quranic text 1.2, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Never type Quranic text by hand, in code, prose, tests or documentation; quote it by reference, or copy it from a released dataset and name the release.** (Quranic text 1.4, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Never run `normalize` on the source, to `NFC`, `NFD`, `NFKC` or `NFKD`.** (Quranic text 2.2, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Don't trim, strip "weird characters", collapse whitespace, swap look-alike characters or remove marks from the source; generate a separate copy when search needs one.** (Quranic text 2.3, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Edition marks are not part of an ayah: end of ayah ۝ (`U+06DD`), rubu al-hizb ۞ (`U+06DE`), sajdah ۩ (`U+06E9`).** (Quranic text 3.4, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Check your character set against the font's `cmap` before adopting it, because a character with no glyph disappears or renders as a box and the reader won't notice.** (Quranic text 3.3, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Fallback fonts are forbidden for Quranic text; a missing glyph fails the build and is never drawn by another font, because a substituted shape can read as a different mark.** (Engineering 5.3, https://github.com/quran-ws/docs/blob/main/content/en/engineering.md)
- **Numbering systems are not interchangeable, and ayah boundaries do not line up across them.** (Quranic text 5.2, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **The basmalah is its own field, because whether it counts as an ayah depends on the numbering system, and surah al-Tawbah has none.** (Quranic text 5.3, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **An ayah number alone is not a location; bind it to its surah and its numbering system.** (Quranic text 4.2, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Never trim the text to fit the layout, and never let an ellipsis stand in Quranic text.** (Quranic text 7.1, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **A fragment is presented as a fragment, with its reference and a link, and never reads as the complete ayah.** (Quranic text 7.2, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Never render an ayah that hasn't finished loading; show a loading state or an error.** (Quranic text 7.4, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **Keep the text out of placeholders, fixtures, error logs, filenames and URLs; a reference like `114:1` is enough.** (Quranic text 7.5, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **When the text is not what you expected, fail loudly; never auto-repair and never guess at missing text or metadata.** (Quranic text 8.4, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **A mushaf data update is never silent; a new version is a new dataset with a known origin and a known diff, announced to the reader.** (Quranic text 8.5, https://github.com/quran-ws/docs/blob/main/content/en/quranic-text.md)
- **A recitation never plays without the reader's action; autoplay is off by default, and a notification or an advertisement never carries it.** (Engineering 6.5, https://github.com/quran-ws/docs/blob/main/content/en/engineering.md)

The full rule list, with the example and the check for each rule, is in `content/en/quranic-text.md` and
`content/en/engineering.md` of `quran-ws/docs`, the files linked above.
[guidelines.md](guidelines.md) summarises the rest.

## Applying the rules with the blocks

- **Text** comes from `quran-text` (a named release with SHA-256 digests). SVG pages, QVP pages and PNG images
  carry no text. Add a `quran-text` layer for search, copy and screen readers.
- **Annotations stay layers.** `quran-tajweed` spans, highlights and selections point into unchanged text.
  Apply spans only to the edition they were measured against.
- **Ayah keys carry their numbering system.** A Warsh `2:254` and a Hafs `2:254` are different places.
  Convert with `qiraat-ayah-map` or the `quran-text` ayah map before you join to a source indexed in Hafs
  numbering (QuranEnc, QuranPedia, most audio timings). See [qiraat.md](qiraat.md).
- **Fonts:** use the font that `quran-text` ships for each riwayah. Never fall back to another font.

## Audio (MP3Quran)

- A recitation plays only after a user action. No autoplay.
- Start playback at an ayah boundary. Seek by ayah with the timing data, not by arbitrary time.
- Name the reciter and the riwayah of every recording.

## Translations (QuranEnc) and tafsir (QuranPedia)

- Label a translation as a translation of the meanings, never as the Quran. Name the translation by its
  `title` and keep its text unaltered.
- Show tafsir apart from the Quranic text. Name the book and the author. Show QuranPedia data as imported;
  do not edit it.

## AI features

- Never let a model write tafsir or translation on its own. Retrieve from a named source (QuranPedia,
  QuranEnc) and show which source the answer uses.
- A model must not quote an ayah from memory. Load the text from `quran-text` by reference.
- Have a qualified person review AI-generated Islamic content before users see it.
