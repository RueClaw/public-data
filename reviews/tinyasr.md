# tinyasr (dkaraush/tinyasr)

**Repo:** [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)<br>
**License:** GPL-3.0-or-later for library and models; separate Silero VAD notice (MIT).<br>
**Reviewed:** 2026-12-28 UTC<br>
**Revision:** [39021c5372df3d311c9968583c60331e03ab097b](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b), 2026-12-23. README, manifest, license, model inventory, selected Rust modules, C header, web worker/loader and benchmark table.<br>
**Verification:** Static public text and metadata review. No build, upstream tests, binaries, weights, audio, demo or independent benchmarks.<br>
**Stack:** Rust 2024, C ABI, SIMD, WebAssembly, browser workers.<br>
**What it is:** Local speech recognition for developers who can select a language pack and handle revisions to live text.

## Verdict

⚠️ **Interesting for a GPL-compatible dictation prototype.** The best feature is the explicit distinction between a draft and a committed sentence. Before shipping, measure the last correction on your target device and peak memory across the whole application. The advertised throughput and audio window answer neither question.

## What It Is

A caller supplies recognizer and voice activity detection (VAD) weights, selects one language, then feeds 16 kHz mono audio. A live session revises text as context arrives. A finished recording can skip the provisional output altogether. [Interactive field guide](tinyasr.html) (download and open locally).

## Stack

| Layer | Evidence and consequence |
|---|---|
| Native | [Cargo.toml](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/Cargo.toml) declares no external Rust dependencies; the static library offers an optional C API. Model files are separate from the package include list. |
| Inference | [Library](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/lib.rs) and [Zapformer](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/zapformer.rs) describe the filterbank front end, transducer and shared SIMD kernels. The [loader](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/model.rs#L450-L459) can retain packed integers but also has a floating-point path. INT4 is not a description of every allocation. |
| Browser | The [WASM crate](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/wasm/Cargo.toml) wraps the C API. The [worker](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/index.html#L190-L219) feeds PCM to the recognizer; no hosted transcription account is part of that path. |

## Key Features

### Count routes, not just languages

I counted 38 ASR archives in the [models tree](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b/models), ranging from 28.7 to 37.9 MiB compressed by Git file size. The [README](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/README.md) advertises 75 languages and lists 81 output rows, including three Japanese and three Uzbek forms. Those rows are not distinct spoken languages or equally tested targets: Sinhala has no scores in either summary dataset. The web menu lists 37 pack entries, using fa rather than en-fa for Persian. English routes to en-ru-uk even though another pack also names English.

Optional [tinylid](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/lid/mod.rs) classifies speech into 78 languages plus an “other” class. It does not add recognition languages. The [browser](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/index.html#L827-L869) can fall back to a likely or remembered language. Verify the selected route; specify an exact variant such as uz-Cyrl when script matters. A language change requires a new session.

### A draft is not a transaction

[Session](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/session.rs#L1-L10) uses greedy streaming in 320 ms chunks and revisits the open region with full context at pauses and periodically as speech arrives. A slower device can reduce that cadence. Silence prompts an end-of-turn decision, not an immediate guaranteed commit.

Follow the [event contract](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/include/tinyasr.h#L129-L163): overwrite the previous partial, append committed words once and handle a possible whole-document replacement at finish with tinypar. If “two” becomes “to Reading”, appending both drafts corrupts the transcript. A downstream action cannot be undone by repainting a caption.

## Architecture

[File transcription](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/file.rs#L1-L12) uses full-context decoding over pieces of up to 20 seconds, not unrestricted context over the recording. Push small chunks, drain ready pieces, signal finish and drain again. The project's ~2–3 MiB estimate refers to retained audio, not the ~40–46 MB loaded model estimate, decoder scratch space or application buffers.

The [browser file path](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/index.html#L827-L835) reads and decodes the entire input before rendering and copying a mono channel. One hour at 16,000 float32 samples per second costs about **220 MiB for one copy alone** (16,000 × 4 × 3,600 bytes). The microphone handler also [keeps a copy](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/index.html#L685-L699). A bounded decoder cannot bound its caller.

## Comparison

The author's [benchmark](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/benchmark.html) describes 209 benchmarks across 73 languages, up to 400 clips each. These English cells use 400/400 each. Lower is better; WER and CER count edits against reference words and characters respectively.

| English corpus | tinyasr full-context beam 4, WER / CER | Apple Speech WER | Apple Dictation WER | ML Kit Basic WER |
|---|---|---|---|---|
| FLEURS | 7.77% / 3.40% | 7.43% | 12.12% | 11.62% |
| Common Voice 17 | 13.48% / 6.63% | 11.67% | 20.43% | 22.32% |

The conclusion flips between two Apple APIs. For an Apple-only app, compare the actual platform API you would ship; tinyasr offers a common engine across platforms. Do not mix CER-only scores such as Simplified Chinese FLEURS with English WER. I found no reproducible clip manifest, split selection, text normalization or matching live-mode settings in the reviewed material. These are not controlled tests of partial captions.

The [README](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/README.md) reports roughly 48× realtime on Galaxy Z Fold7, 155× on M5 Pro (four threads) and 65× on M5 Pro single-thread relaxed-SIMD WASM. The benchmark instead lists **38.7×** on Fold7 (6,233 clips) and **120.3×** on M5 Pro (four threads). Both describe full-context beam 4. I could not reconcile the runs. Audio duration divided by processing time does not measure cold load, first text or the wait for a pause.

## Self-Hosting Notes

- **Offline is a deployment test.** The [loader](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/index.html#L352-L365) requests gzip assets with a plain-file fallback. The [service worker](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/web/sw.js) forwards fetches and adds isolation headers for threaded WASM; it is not an explicit offline cache. Host compatible assets together, check cross-origin resource policies and test a cold and disconnected reload. Local inference does not verify network privacy or retention.
- **Distribution matters.** The [GPLv3 text](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/LICENSE) covers notices and corresponding source for covered distributions (§§4–6). Both README and [TelegramMessenger model card](https://huggingface.co/TelegramMessenger/TinyASR) expressly include models and say “or later”, although the card metadata says gpl-3.0. Review combined-app obligations before bundling, including WASM. Preserve the [Silero MIT notice](https://github.com/snakers4/silero-vad/blob/master/LICENSE).
- **Training credit is separate.** The authors cite ESPnet YODAS v3 and credit kotib.ai for Uzbek work. The linked dataset now resolves to [YODAS 3.1](https://huggingface.co/datasets/espnet/yodas3.1), whose metadata says CC BY 4.0 while the description identifies original audio as CC BY 3.0. Neither establishes per-item provenance here or replaces the model terms.
- **Maturity.** [Public metadata](https://api.github.com/repos/dkaraush/tinyasr) at review: 1,238 stars, 121 forks, 17 open items including possible PRs; last push December 23. Package version 0.1.0, no [published releases](https://github.com/dkaraush/tinyasr/releases) or tags observed. The pinned tree has no GitHub Actions workflow; a [sentence-closing unit test](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/src/session.rs#L694-L706) is not an accuracy regression suite. Pin a revision and compare draft churn, final errors, peak memory and end-of-speech delay on consented examples before adoption.

---

**Attribution:** dkaraush/tinyasr, GPL-3.0-or-later; Silero VAD, MIT. Benchmark figures are the project's, not reproduced measurements.
