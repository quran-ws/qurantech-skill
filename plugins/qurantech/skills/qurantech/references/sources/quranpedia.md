# QuranPedia (الموسوعة القرآنية)

Use QuranPedia for Arabic scholarly content about an ayah: tafsir, i'rab, morphology and syntax, word meanings (gharib), asbab al-nuzul, naskh, fatwas, topics, tafsir bil-ma'thur, tadabbur notes, ayah counting ('add al-ay), qiraat differences, similar ayahs, search, and embeddable widgets. It is run by OsoulCenter (مركز أصول), started in 2019, at quranpedia.net since 2020. Free, read-only, no key. Checked 2026-12-06.

Not for:
- **Translations.** Use [quranenc.md](quranenc.md). QuranPedia serves translations, but gives no licence per translation and says translations stay the property of their publishers.
- **Audio.** Use the `mp3quran` skill. Most QuranPedia recitation audio and timings are MP3Quran files re-served.

Follow the `qurantech` skill's adab rules.

## Access
- REST base `https://api.quranpedia.net/v1` (also `https://quranpedia.net/api/v1`). JSON, no auth. No OpenAPI file. `GET /v1` alone is 404.
- Docs: https://quranpedia.net/api-docs, https://quranpedia.net/ai, https://quranpedia.net/llms.txt.
- Markdown copies for LLMs: append `.md` (or `/llm`) to a content URL. Examples: `/quran/{mushaf}.md`, `/surah-tafsir/{surah}.md`, `/book/{id}/full.md`.
- Content is Arabic, except translations and the English word glosses from the Quranic Arabic Corpus. Text fields often contain HTML (`<br />`, `<span class="book-ayah">`, `<div style='direction: ltr'>`).
- Ayah references use Hafs (Kufan) numbering unless a route says otherwise. Convert non-Hafs references first with `qiraat-ayah-map`.

## Limits and no scraping
- 120 requests/minute and 10,000/day per IP. A 429 body is `{error, message, usage_policy, contact}`. High-volume clients should put a contact in `User-Agent`.
- Do not scrape or mirror the API. For bulk use, take the dumps and the change feed (below).

## Official MCP server
- `https://quranpedia.net/mcp` (also `https://mcp.quranpedia.net`, `https://api.quranpedia.net/mcp`). Streamable HTTP, read-only, no auth, same rate limits. Version 1.2.0, 43 tools.
- Install: `claude mcp add --transport http quranpedia https://quranpedia.net/mcp`
- Tools: get_ayah, search_quran, get_ayah_services, list_surahs, get_surah_text, get_surah_info, list_mushafs; list_tafsir_books, get_tafsir, get_all_tafsirs_for_ayah, get_surah_tafsir, get_surah_tafsirs_index, compare_ayah_books, get_tafsir_bil_mathur; get_word_meanings, get_morphology, get_syntax; get_qiraat, get_ayah_counting; get_translations, get_surah_translations, list_translation_books; get_similar_ayahs, get_ayah_topics, get_topic, list_topics, get_tadabbur_notes, get_note; get_ayah_fatwas, get_fatwa, get_surah_fatwas, search_content; list_reciters, get_recitation_audio; get_surah_books, get_book, get_book_toc, read_book, get_person, get_category, list_categories, get_related_books, get_changes.
- Results carry a canonical `url` and an `md_url`. Long texts are windowed: call again with `next_offset`.
- Start with `get_ayah_services` to see what exists for an ayah.

## Per-ayah services (REST)
1. `GET /v1/ayah/{s}/{a}/options` → `options[]`, the services that exist for this ayah.
2. `GET /v1/ayah/{s}/{a}/{service}` → for book-backed services, the list of books.
3. `GET /v1/ayah/{s}/{a}/book/{book_id}` → the text: `{book{..., author, mohaqeq, language}, content[{text, part, page, ayahs}]}`.

Service names: `tafsir, e3rab, asbab, mutshabeh, nasekh, waqf, meanings, topics, fatwa, notes, similar, qiraat, translations, sayings, attachments, morphology, syntax`. An unknown name gives 400 with the list in `available`.

A content block can cover a range that starts before the requested ayah (book 309 for 2:255 starts at 2:253). Show the range.

## Content areas

**Tafsir (Arabic only).** 129 tafsir books for 2:255, 9 flagged `fundamental` (e.g. al-Sa'di 3, al-Tabari 4, Ibn Kathir 136, al-Jaza'iri 201). Every tafsir book checked has `language.code: "ar"`. QuranPedia is not a source of English tafsir. MCP: `get_all_tafsirs_for_ayah`, `get_surah_tafsir`, `get_book_toc` + `read_book`.

**I'rab (book).** Service `e3rab`: 5 books for 2:255 (e.g. al-Kharrat 180, al-'Ukbari 309).

**Morphology.** `GET /v1/ayah/{s}/{a}/morphology` → `words[{number, text, verified, translation, phonetic, segments[{form, role, pos, inflection, qualifiers, description, root, lemma, lemma_slug, pattern}]}]`. Source: Quranic Arabic Corpus v0.4, GNU GPL; attribution and a link to corpus.quran.com are required. `translation` is an English gloss per word; `phonetic` is a transliteration. No other language of word-by-word gloss exists here.

**Syntax.** `GET /v1/ayah/{s}/{a}/syntax` → `sentences[{words[{tokens[{pos, rel, rel_ar, head, constituent}]}]}]`. Source: The Quranic Treebank (NoorBayan), MIT; credit it.

**Word meanings (gharib).** Service `meanings` → books, each `{book_info{...}, words[{text, meaning}]}`. 4 books for 2:255.

**Asbab al-nuzul.** Service `asbab` → books (e.g. al-Wahidi 2919). Only ayahs with a sabab list it in `options`.

**Naskh, waqf, mutashabih explanation.** Services `nasekh`, `waqf`, `mutshabeh`. `nasekh` was empty for 2:255 and 2:106; coverage is unverified.

**Fatwas.** Service `fatwa` → `{id, fatwa{question, question_summary, answer, answer_summary}, people[], category}`. `GET /v1/fatwa/{id}` adds `ar_source_url` and `mufti`. Per surah: `GET /v1/surah/fatwas/{s}`. Name the mufti.

**Topics.** `GET /v1/topics`: 6,106 topics, tree by `parent_id`, `ayahs` as `"s:a,..."`. Per ayah: service `topics`.

**Tafsir bil-ma'thur.** Service `sayings` (from موسوعة التفسير بالمأثور): 96 reports for 2:255, each `{id, title, type, text, narrators[]}`. Name the narrators.

**Tadabbur notes.** Service `notes` → `{id, ar_note, author, category, ...}`. `GET /v1/note/{id}`.

**Ayah counting.** MCP `get_ayah_counting` gives the six counting madhhabs for an ayah with classical sources (e.g. 1:1). A REST route for it is unverified.

**Qiraat.** Service `qiraat` → per word `{ayah_word, qiraat[{qiraa_text, rewayat[{rawi{...}, audio}]}]}`, with per-rawi audio on `files.quranpedia.net`. Coverage has gaps: 1:4, a well-known difference, returns `[]` and is missing from `options`. An empty answer means "not curated", never "no difference".

**Similar ayahs.** Service `similar` → `{notes, images, youtube, ayahs[...]}`. Partial: 2:255 returns `[]` even though `options` lists `similar`. Treat empty as not curated.

**Surah information.** `GET /v1/surah/information/{s}` → `introduction, surah_number, surah_type, words_count, descent, grace, prophet, revelation, topics, purposes, asmaoha, ayahs_count` (Arabic HTML).

**Search.** `GET /v1/search/{q}/{type?}`, types `books|fatwas|notes|topics`, 15 per page. Quran text search: MCP `search_quran` (ignores diacritics, folds hamza and alif maqsura). It matches surface forms with prefixes, not roots. No semantic search. No search-by-root route.

**Mushafs.** `GET /v1/mushafs`: 12 mushafs, `GET /v1/mushafs/{mushaf}/{surah}/{ayah?}` → `{id, number, surah, page_number, text, marker, options, number_in_hafs}`. For Quranic text prefer `quran-text`.

## Embed widget and oEmbed
- Iframe: `https://quranpedia.net/embed?surah=2&ayah=255` (ayah or range). Params: `type` (`tafsir, meanings, notes, e3rab, qiraat, similar, topics, fatwa, asbab, nasekh, translations, attachments`), `theme` (`light|dark|sepia`, plus `primary`, `bg`, `size`, `radius`), `lock=1`, `ayah_text=0`. Framing is allowed (`frame-ancestors *`).
- Script helper:
```html
<div data-quranpedia-embed data-surah="2" data-ayah="255" data-type="tafsir"></div>
<script src="https://quranpedia.net/embed.js" defer></script>
```
- oEmbed: `https://quranpedia.net/oembed?url=<quranpedia url>&maxwidth=&maxheight=` → `{"version":"1.0","type":"rich", ..., "html":"<iframe ...>"}`.
- HTML fragments: `/embed?...&fragment=1`, `/surah-modal/{s}/{type}`, `/book/content-search/{book}?query=` (search inside one book), `/search?query=&fragment=1`.
- Docs: https://quranpedia.net/embed-docs.

## Dumps and delta sync
- Dumps: https://quranpedia.net/dumps. Gzipped JSON with SHA-256 sums. Manifest `https://quranpedia.net/dumps/manifest.json`, version `2026-12-01`.
- Changes: `GET /v1/changes?since=YYYY-MM-DD` (within the last year; lists capped at 1,000 rows; ayah-text changes tracked from 2026-08-07). The response includes `removed`.
- You must delete removed books. On 2026-11-30, 34 books were removed for copyright reasons, and holders of dumps or stored responses must delete that content. Ids: 206, 284, 329, 347, 468, 521, 655, 1554, 1573, 1574, 2757, 2758, 14504, 14598, 14671, 14724, 14730, 14753, 14781, 14793, 15160, 15173, 15358, 15371, 15372, 15504, 15560, 15712, 16841, 18952, 27777, 27788, 27789, 27807.
- Sync loop: load the dump, store its version, call `/v1/changes?since=<last sync>` on a schedule, apply updates, and purge every id in `removed`.

## Licence and attribution (https://quranpedia.net/dumps/LICENSE.md)
- Classical texts (Quran, classical tafsir) are "shared heritage". The digitisation, dabt and metadata are QuranPedia's work.
- "Translations and contemporary works remain the intellectual property of their respective authors and publishers."
- Morphology: Quranic Arabic Corpus, GNU GPL, attribution and link required. The GPL can affect apps that bundle the data.
- Syntax: The Quranic Treebank, MIT; keep its notice.
- Attribution is optional for apps that query live, and required when you republish the data as a dataset (credit, link, dump version).

## Presentation
- Show QuranPedia data as imported. Never edit, reword or "correct" it: no changes to tafsir text, i'rab, dabt or fatwa wording. Strip HTML for display, but keep the words.
- Name the book and author for tafsir, the mufti for fatwas, the narrators for athar. Link the canonical `url`.
- If you translate or summarise Arabic content for a user, label it as your summary and keep the original beside it.

## Gotchas
- Mushaf 1 text changed in 2026-11 to KFGQPC Uthmani; render it with `UthmanicHafs-v-3.0.ttf`.
- Errors: 404 `{ "error": "Mushaf not found" }`, 400 `{ "error": "TYPE NOT FOUND" }`.
- Category counts in the library include books not linked to ayahs.
- Book search totals appear capped: a common word returned exactly 10,000.
