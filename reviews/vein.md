# Vein (AidenGeunGeun/Vein)

**Repo:** https://github.com/AidenGeunGeun/Vein

**License:** MIT for Vein; Apache-2.0 for model, separate bundled notices.

**Reviewed:** 2026-12-27 UTC

**Revision:** [v0.1.2](https://github.com/AidenGeunGeun/Vein/releases/tag/v0.1.2), `d1266a626fa3879c56c73dcfeb9b379786b5c2b6`, released 2026-12-26. Scope: root build files, app, record, engine, docs, bench and selected packaging tools.

**Verification:** Static review and timing-row cross-check only. No app build, tests, inference, media, model or release downloads, recording, traffic capture or updater trials.

**Stack:** Blood, AppKit, Core Audio, AVFoundation, Metal, Core ML, Sparkle.

**What it is:** A Mac recorder and batch transcriber that turns lectures, calls or imported media into searchable, timestamped Markdown.

## Verdict

⚠️ **Interesting for personal archives on Apple Silicon.** The strongest feature is a transcript you can inspect, correct and keep without a service. The most useful speed result is a reversal: on the same class, Vein beats its closest rival with the Neural Engine and loses without it. For sensitive meetings, settle recording consent, local file access and retention before giving an agent the controls.

## What it is and when to use it

The [README](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/README.md) targets Apple Silicon, macOS 26+, 7 GB free and a first download of 3.8–4.2 GB. It advertises 14 languages, automatic detection, click-to-play paragraphs and library search. It does not offer live captions, named speakers or summaries. For existing files, start with import rather than recording. For minutes that must identify individuals, use separate participant tracks or a diarization workflow with human correction.

## Key features and failure cases

**Two switches, not two speakers.** The window initially expects both permissions and remembers [source choices](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/switches.blood). Its permission page can meter allowed sources without saving them; system audio uses [private TCC calls](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/record/permission.blood), a compatibility concern. The [audio notes](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/macos-audio.md) distinguish measured behavior from reports: a silent tap can trigger replacement, but two silent taps may still hide loss. Permission is not participant consent. Zoom mute leaves Vein’s microphone live. Switch it off in Vein or stop recording; the [recorder](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/record/recorder.blood) won't turn off the last source.

With headphones, a paragraph such as `[0:02:10] Mic: Thursday` means the first word was timed there on the microphone side. Two remote people still share the Mac side. When [sampled speech repeats across sides](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/sides.blood), the [worker](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/worker.blood#L219-L234) can switch from `apart` to `together` and process a mix. The [format](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/agent-interface.md) distinguishes intentional source-off time from missing audio, interrupted endings and gaps. Check original sound before attributing a decision.

**Cancel is not delete.** The [file reader](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/engine/audio/file.blood) uses AVFoundation; enabled tracks can be mixed. An initial read can reject trackless or unreadable inputs before queueing, but a later cut may yield partial text. Path and date identify ordinary imports; replacing content without changing either may require forced transcription. The [queue contract](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/agent-interface.md) preserves pending paths or sound in Application Support. A window recording made before model readiness can sit saved until requested. Jobs run serially; cancellation returns to saved, and two crashes on a job require explicit retry. Engine failure marks the job failed and allows a fresh engine for the next one. Disk-full handling and download space checks are not a duration guarantee: [sample vectors](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/sides.blood) grow with retained audio. No universal safe size established.

Plain Markdown in `~/Vein` and owned audio in its Audio directory outlive the session. Search needs no separate persistent index according to the [measurements](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/evidence.md). [Delete](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/library.blood#L135-L143) moves the transcript and managed audio to Trash, leaving ordinary Finder originals. No automatic expiry or per-transcript encryption was evident. Include pending recordings, backups, synced copies and Trash in retention decisions.

**The CLI has real authority.** A [thin client](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/command.blood) talks over a per-user Unix socket, not a web endpoint. The app owns writes and the queue; concurrent starts coordinate and the recording survives client exit. The [command guide](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/guide.blood) defaults recording to system sound, allows source changes by ID, search, deletion, configuration and updates. Unlike the window, commands can proceed with allowed sources. IDs reduce accidental stops, not same-user access: the documented boundary is directory permissions, not individual agent approval. Don't mistake a socket restriction for protection of readable files.

## Architecture and network boundaries

- [Blood 0.0.24](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/workspace.blood) links [app and engine through native interfaces](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/package.blood). Xcode 26+ with Metal tools is the documented build route; Python prepares weights and benchmarks outside the app. [Encoder tiles](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/engine/encoder/multiply.metal) reuse packed weights and fuse activation or residual work. [Decoder attention](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/engine/decoder/attention.metal) stores scaled byte keys and values to reduce reads. Core ML can take part of the encoder while Metal handles remaining work. [Tuning](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/macs.md) checks sample text and can reject acceleration; a GPU mismatch can still leave warning-marked output. M1–M3 use a different FP16 encoder path. Similar error rates do not imply identical words across conversions or versions.
- Local inference is credible from this path, not a promise of zero traffic. The [downloader](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/download.blood) requests Hugging Face metadata and files for AidenGG/vein revision `119f34306ed770bd95402cb10d7dd70036ac74bf`, checks space, resumes partial transfers by offset and renames staged directories. Completion checks byte length; a tuning clip tests behavior, not every byte. No audio upload or dedicated analytics client was apparent in reviewed paths. Hosts still see ordinary requests; third-party runtime behavior was not observed.
- The release uses Sparkle 2.11.1. [Defaults](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/Updates.plist) enable automatic checks and updates, require a signed feed and bundle identifier, and request verification before extraction. The README describes daily GitHub checks and installation with the window closed or by button, with a settings opt-out. [Update logic](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/update.blood) guards recording and pending work, reports failure with retry and can need human approval. [Release tooling](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/tools/release.sh) includes notarization, stapling and feed checks. This is process evidence, not independent verification of shipped binaries, installation recovery or rollback.

## Comparison: what the stopwatch measures

I matched the [raw results](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/bench/results.jsonl) for `12-24 12:56:34 ko-hour` to the [author’s account](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/docs/evidence.md). These are reported times, not a rerun.

| Engine / encoder and decoder bits | Turn 1 | Turn 2 |
|---|---:|---:|
| Vein 53bdf9c, 8/4, 36 of 48 encoder layers on Neural Engine | 10.3274 s | 10.2991 s |
| transcribe2kr.cpp, 8/8, Neural Engine + GPU | 26.0124 s | 25.9408 s |
| Vein 53bdf9c, 8/4, GPU only | 31.0871 s | 31.1559 s |
| cohere-metal tuned, 8/4, GPU | 46.4702 s | 46.5185 s |

The [inputs](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/bench/clips.py) are prepared 16 kHz mono WAV. The 3,299.47-second Korean lecture starts in memory with models loaded on a 48 GB M4 Pro, macOS 27.4. The [plan](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/bench/run.py) warms short clips and alternates engines; long clips get two turns, not ten timed samples or a cold launch. Language supplied, verbatim mode; the authors separately report 10.6 s for auto/clean. Same model family, different precision, hardware use, batching and thread choices. Other chart entries include single runs. The fast build predates public history, not a reproducible timing of this release from file drop to saved text.

[Cohere’s model card](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) confirms the 2B model, 14 languages and 4.97% word error across nine English sets. Vein cites a December 23 [Open ASR snapshot](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard); rank depends on the subset and date. I did not reconstruct that snapshot. The project's own paired results give 5.84% English word error and 12.88% Korean character error with both units. Different metrics and samples, neither an estimate for your noisy meetings. Quantization, segmentation and microphone bleed can change actual text.

## Maturity and first trial

[Public metadata](https://api.github.com/repos/AidenGeunGeun/Vein) at review: last push December 26, 11 stars, zero forks, eight open issue/PR entries. [Reports](https://github.com/AidenGeunGeun/Vein/issues) include invented words and boundary repetition. The [Makefile](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/Makefile) separates quick and full checks; [recorder](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/record/recorder_tests.blood) and [download](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/app/download_tests.blood) tests exist. No GitHub Actions workflow found at the pin. The hardware table has one measured Mac; 8 GB is explicitly untested.

For a pilot, time one non-sensitive file you own from import to saved text twice, separating setup from repeat time. Compare names, numbers and quiet boundaries with a reference. If you need reliable speaker identity, a faster second pass won't solve that.

**Attribution:** Aiden Kim, [Vein](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/LICENSE) — retain MIT copyright and permission notices. Consult [third-party notices](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/NOTICES.md) and the [converted model terms](https://github.com/AidenGeunGeun/Vein/blob/d1266a626fa3879c56c73dcfeb9b379786b5c2b6/tools/pack/model-page.md); retain applicable Apache-2.0 license, notices and modification statements when redistributing weights.
