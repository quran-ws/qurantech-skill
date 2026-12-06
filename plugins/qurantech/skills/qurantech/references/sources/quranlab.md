# QuranLab (quranlab.ai)

Use QuranLab for hifz and recitation checking: on-device speech models that report what sounds a reciter made, with tajwid outputs, so an app can compare them with the expected ayah. It is also the only route here toward verse recognition from audio, and that route is indirect. Hafs 'an 'Asim only. Checked 2026-12-06.

Follow the `qurantech` skill's adab rules.

## Who runs it
- "A non-profit research lab, run as a waqf. Our mission is to build the best tajweed AI and give it away free, forever." (https://quranlab.ai/llms.txt)
- Founder Mostafa Mahdi; partner Tarek Mansour (https://quranlab.ai/about#team). Waqf constitution dated 30 October 2026. Contact contact@quranlab.ai.
- Scope: one riwayah, Hafs 'an 'Asim. Models write phonemes, not words, and use no language model, so a reciter's mistake stays visible.
- Training corpus: "59,000+ hours" of recitation.

## TajweedFormer V4 (main product)
- 65M-parameter streaming model that runs on the device and works offline after the first download (about 57 MB).
- Every 320 ms (also 160 or 480 ms) it returns tokens (38, one per sound) with start, peak and end time and a confidence. It also returns 12 tajwid outputs every 20–40 ms (madd, gemination, ghunna, qalqalah and others).
- QuranLab ships no scorer. You get the raw outputs, measured thresholds, and the expected units of every ayah (`model.reference`). The app builds its own feedback.
- Reported accuracy: 1.23% phoneme error rate on correct recitation by 16 unseen reciters (1,780 clips). The benchmark page says its test set is not fully held out; on 452 clean held-out recordings V4 scores 1.9%.
- Latest SDK: 4.1.0, released 2026-12-05 (`https://api.quranlab.ai/v1/sdk/latest`).

### SDKs (same four calls: client, model, listen, read)
| Platform | Package |
|---|---|
| Android | `ai.quranlab:tajweedformer` (Maven Central) |
| Apple | Swift package `github.com/Quran-Lab/tajweedformer-apple` |
| Web and Node | npm `@quran-lab/tajweedformer` (WASM) |
| Windows, Linux | C library `Quran-Lab/tajweedformer-c` |
| Flutter | plugin (listed in https://sdk.quranlab.ai/llms.txt) |

### Key
1. Sign in at https://sdk.quranlab.ai with a Hugging Face account.
2. Accept the licence and say what you are building. Most requests are accepted at once.
3. You get a key of type `apps`, `web` or `desktop`, for production or development. A web key is public but locked to exact https origins. Apps registered from 23 Nov 2026 need Android signing certificates or Apple App Attest.

- The model is encrypted and opens only inside the closed "Quran Lab Core". There is no weight download. Raw weights are by request only ("Advanced access").
- The server can pause or block an app; installs then delete the model.
- SDK 4.0+ always sends anonymous daily counters (no audio, text or ids). Sharing recordings needs the learner's consent and goes to EU storage.
- Coding-assistant setup: a skill at https://sdk.quranlab.ai/skills/quranlab-sdk/SKILL.md and a "Copy prompt" on the docs.

## Open models and datasets (Hugging Face `Quran-Lab`, GitHub `Quran-Lab`)
| Asset | What | Licence |
|---|---|---|
| `Quran-Lab/mfa-quran-hafs` | Montreal Forced Aligner model: phone timings for one ayah per 16 kHz WAV plus its Uthmani text. 67 phones, 20,967 dictionary entries, median boundary error 10–20 ms. | Apache-2.0, no request |
| `quran-g2p` (GitHub) | Text to tajwid-attributed phones (Hafs, Shatibiyyah) | custom (GitHub shows NOASSERTION) |
| `quran-p2g` (GitHub) | Phones back to Quranic text, with a status per word | custom |
| dataset `quran-tajweed-phonetics` | All 6,236 ayat as 522,475 phones, each tied to its tajwid rule and classical source; 208 rulings reviewed by experts | NPL-1.2, open download |
| `Quran-Lab/zipformer_p-arabic-v3` | Older streaming phoneme model (sherpa-onnx INT8 ONNX, Core ML). No longer served by the SDK | NPL-1.3, request on HF |
| `Quran-Lab/tajweedformer-v4` | Model page for V4; weights not public | NPL-1.3 |
| `sawt-v4`, `sawt-v5`, `sawt-v6-flash`, `sawt-v6-pro` | Restore archive recitation audio to 48 kHz | SAWT licence family, per model |
| dataset `quranic-asr-benchmark` | 600 test clips | NPL-1.2, gated (auto) |
| dataset `QuranTTS` | 301.4 h, 16 reciters, 48 kHz | Non-commercial 2.0, gated (manual) |

The MFA aligner is the one asset you can use without the NPL limits: it can time your own Hafs recitation audio offline, ayah by ayah.

## Hifz and recitation checking
1. Know which ayah the learner is reciting (the app chooses it, or the learner picks it).
2. Stream microphone audio to the SDK with `listen`; `read` the tokens and tajwid outputs.
3. Compare the tokens with `model.reference` for that ayah. Mark missing, extra or changed sounds per word.
4. Use the measured thresholds to judge tajwid outputs (madd length, ghunna, qalqalah). Show them as hints.
5. Show the result on the page with `quran-engine` or `quran-svg-elements` highlights. Hide or reveal words for memorisation with the `quran-engine` mask calls.

Build the scoring yourself; QuranLab provides none. Present it as a practice aid, not as a teacher's ruling.

## Verse recognition (indirect)
There is no "identify this ayah" API. The model outputs phonemes only. To find where a reciter is, the app must match the phoneme stream against the expected units of every ayah (`model.reference`), or turn phones back into text with `quran-p2g`, then search. Apps in https://apps.quranlab.ai do this with their own logic. Hafs only: a Warsh recitation will not match.

## Licence: NPL-1.3 (https://sdk.quranlab.ai/licence)
- Free. No attribution required.
- Revocable, and QuranLab can change it at any time.
- Never sell the model, access to it, or a feature it powers.
- No server-side or batch inference, and no hosted service, without written approval. Bulk extraction is forbidden.
- No training, fine-tuning or distilling other models on the model or its outputs without written permission. Models evaluated with it become Derivatives that must be released free.
- Protected Models (V4 and later) may be used only through the SDK.
- Outputs (transcriptions, timings, alignments) may be used chiefly for the feature the model runs in.
- When your rights end, delete the work and its outputs.

In practice: it fits a free, on-device app. It does not fit a paid product, a paid feature, or a server-side recognition API unless QuranLab approves in writing.

## Not offered
- Riwayat other than Hafs.
- Semantic search over meaning.
- An MCP server or hosted API for agents. The only public API is the version feed `api.quranlab.ai/v1/sdk/latest` and the directory feed `sdk.quranlab.ai/feed/directory.json`.
