<!-- Generated from ../editorial/local-speech-recognition.json with scripts/knowledge.py topics --write -->
# Local speech recognition

## Do you need a paste shortcut or a stream of captions?

Start with the destination for the words. Check the language pack and try a disconnected restart on your own device. The two published tinyasr throughput figures disagree, and neither predicts how long a live correction takes.

**Dictate into an existing app** → [Handy](../../reviews/handy.md) (2026-06-20). The desktop app handles the shortcut and paste. With tinyasr you would have to build that part and decide which revisions are safe to send.

**Build live captions into an app** → [tinyasr](../../reviews/tinyasr.md) (2026-12-28). Your app can replace an earlier draft as speech continues. Handy’s paste workflow depends on desktop focus and can send the result to the wrong field.

## Comparison and evidence

Dates refer to the reviewed revisions. Unknown means the review did not establish an answer.

| Decision | [Handy](../../reviews/handy.md) | [tinyasr](../../reviews/tinyasr.md) |
|---|---|---|
| **Delivery** | A keyboard shortcut captures speech, runs local recognition and pastes the result into a focused field. Configure a local model and working input helpers for the desktop session. **Limit** Overlay focus and Wayland input behavior can interrupt insertion even after successful recognition. (source inspection) [§1](../../reviews/handy.md#what-it-is) [§2](../../reviews/handy.md#honest-platform-notes) | The session can replace a partial and later commit words. Finishing with tinypar can replace the whole document. Select the language pack and process the distinct event types in order. **Limit** Appending partials duplicates text. A pause alone does not guarantee final text. (source inspection) [§1](../../reviews/tinyasr.md#a-draft-is-not-a-transaction) [§2](../../reviews/tinyasr.md#count-routes-not-just-languages) [Original](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/include/tinyasr.h#L129-L163) |
| **Language choice** | The model manager tracks language and translation support per model, including Whisper and Parakeet options. Select a model that supports the target language. **Limit** A listed engine alone does not establish accuracy for a particular speaker. (source inspection) [§1](../../reviews/handy.md#local-model-selectable-transcription) | The caller selects a language pack and can specify a script variant such as uz-Cyrl. Start a new session to change languages. **Limit** The 81 output rows include variants. Some entries lack evaluation scores. (source inspection) [§1](../../reviews/tinyasr.md#count-routes-not-just-languages) |
| **Timing limits** | A single worker coordinates idle, recording and processing states. Shortcut and signal events must go through the transcription coordinator. **Limit** Coordination alone cannot guarantee that the intended desktop field still has focus. (source inspection) [§1](../../reviews/handy.md#architecture) [§2](../../reviews/handy.md#honest-platform-notes) | For a four-thread M5 Pro run, the README reports about 155 times real time and the benchmark table reports 120.3 times. Both reports describe full-context beam 4. **Limit** The review could not reconcile the runs. Neither number establishes live correction latency. (author claim) [§1](../../reviews/tinyasr.md#comparison) [Original](https://github.com/dkaraush/tinyasr/blob/39021c5372df3d311c9968583c60331e03ab097b/benchmark.html) |
| **Platforms** | Linux, macOS and Windows [§1](../../reviews/handy.md#stack) | Native applications and browsers [§1](../../reviews/tinyasr.md#stack) |
| **Interfaces** | Desktop shortcut, tray and CLI controls [§1](../../reviews/handy.md#system-wide-control-surface) | Rust, C ABI and WebAssembly [§1](../../reviews/tinyasr.md#stack) |
| **Hardware** | Microphone for live input [§1](../../reviews/handy.md#what-it-is) | Unknown in this review |
| **Dependencies** | Tauri and a local recognition model. Linux insertion can require platform helpers. [§1](../../reviews/handy.md#stack) [§2](../../reviews/handy.md#honest-platform-notes) | Recognizer and voice activity detection weights, 16 kHz mono audio [§1](../../reviews/tinyasr.md#what-it-is) |
| **Hosting** | Desktop application [§1](../../reviews/handy.md#what-it-is) | Embedded inference with locally supplied models [§1](../../reviews/tinyasr.md#stack) |
| **Network** | Models can be preinstalled. Optional post-processing can send text to a remote provider. [§1](../../reviews/handy.md#post-processing-without-making-cloud-mandatory) [§2](../../reviews/handy.md#self-hosting-notes) | A browser deployment still needs its assets on a disconnected reload. [§1](../../reviews/tinyasr.md#self-hosting-notes) |

## When is it safe to paste a transcript?

Keep mutable captions in a preview. For one-shot dictation, insert once after finalization and confirmation of the intended target.

Speech engines can revise earlier text. A desktop can change focus while recognition runs. Both the words and the destination must be settled.

**Where it applies** A transcription result can change another application or trigger an action.

**Failure** Appending two draft events duplicates words. A later correction in the preview cannot retract text sent to another field.

**Exception** A live caption overlay that owns its display can repaint a partial immediately.

**Proposed experiment** Use two scratch fields and simulated draft, revision and final events. Move focus before the final event. Expect neither field to change until the target is confirmed, followed by a single insertion.

[Lesson and supporting claims](../lessons/commit-dictation-once.json)

## Open questions

- For the same recording and model settings, how long until the first draft, last correction and final insertion?
- Which model fits in memory and recognizes the required script on the target hardware?
- After preloading the assets and disabling remote processing, does a cold start work without a connection?

## Reviewed sources

- [Handy](../projects/handy.json) · 2026-06-20 · [cjpais @ bc6a41e418](https://github.com/cjpais/Handy/tree/bc6a41e418dda66a1f8d0b123e6a83880a66b6a1) · cjpais · MIT - permissive license, fine to fork, adapt, and extract from with attribution

- [tinyasr](../projects/tinyasr.json) · 2026-12-28 · [dkaraush @ 39021c5372](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b) · dkaraush · GPL-3.0-or-later for library and models; separate Silero VAD notice (MIT).
