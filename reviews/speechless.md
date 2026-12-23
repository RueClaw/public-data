# Speechless (andytyler/speechless)

**Repo:** https://github.com/andytyler/speechless
**License:** MIT for the application; bundled components and model notices have separate terms.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** `4daee8985574f964437d9e2fedc8a8fbed4e52a6`, also tag `v0.13.2-research-preview`; scope: Swift application/services/stores, Python inference, packaging, notices, and test sources.
**Verification:** Static review only. No installation, upstream tests, model downloads, inference, camera, microphone, upload/delete requests, or binary inspection.
**Stack:** Swift 5.10 / SwiftUI / AppKit / AVFoundation / Vision; Python 3.12, PyTorch, MediaPipe, OpenCV, ONNX Runtime.
**What it is:** English camera-only dictation for Apple-silicon Macs running macOS 14 or later, with live captions, optional punctuation, and paste-on-release. [1], [2]

## Verdict

⚠️ **Interesting research preview, not a demonstrated reliable dictation replacement.** The local inference design and unusually careful cancellation/paste boundaries are worth studying. Optional training contribution is a genuinely separate network path, but completing Practice automatically uploads clips; deletion depends on locally retained receipts and cannot reverse completed training. Accuracy across unseen speakers and spontaneous silent speech remains unestablished by the reviewed evidence. [3], [4], [5], [6], [7], [8], [9]

## What It Is

Hold Right Option, wait for readiness, speak quietly, and release to finish; double-tap enables hands-free capture. Swift coordinates camera frames, a persistent Python reader, an overlay, and Accessibility-assisted paste. FLARE Large supplies both draft and final recognition; the older two-reader architecture described in the author's blog is not the current implementation. Playground gives local feedback without clip recording or paste. [1], [3], [5], [9]

## Stack and architecture

| Layer | Implementation and boundary |
|---|---|
| Capture | AVFoundation video input only; late frames discarded; timestamps aligned to host clock |
| Tracking / inference | MediaPipe tracking, mouth alignment, FLARE encoder/decoder, bounded preview/final queues |
| App–engine protocol | Length-framed JPEGs and commands over subprocess pipes; JSON events back |
| Formatting | Bundled punctuation worker; Swift rejects outputs that change token content/order |
| Delivery | Clipboard write followed by guarded Command-V to captured application |
| Contribution | Vision-cropped H.264 clips, six-prompt batch, HTTPS ticket/upload and receipt-based removal |

These boundaries are visible in Camera, Reader, Studio, the engine and Practice services—not independently observed at runtime. [3], [4], [5], [6], [7]

## Key findings

### 1. Local dictation is credible in source, not a blanket “never networks” promise

The inspected ordinary capture/recognition/punctuation path uses bundled assets and a local process; it does not invoke the Practice uploader. Camera configuration adds video, not audio. Dictation text is cleared after handoff/cancellation rather than written as normal history. The clipboard, receiving application, OS artifacts and diagnostic modes are separate retention boundaries; this is not proof that no trace can exist. Packaged Python uses isolated mode and a reduced environment, and a damaged distribution refuses a writable-support-directory runtime fallback. Source builds do have a separate local-runtime fallback. [3], [5], [6]

Build/setup downloads Python packages and model assets. Optional Practice uses a configured external HTTPS intake service. The distribution bundles inference assets, so the README's no-separate-download claim is about the installed package, not the build process. No packet capture or binary verification was performed. [1], [4], [10]

### 2. Practice is consented collection, not just a local accuracy exercise

The UI describes training sharing before starting and labels holds as recording/sharing. Six prompts are drawn from a 66-phrase corpus; the previous set is excluded. A confirmed hold records a silent 256×160 mouth crop. Each recognition result must match normalized prompt words; rejected takes are discarded. After the sixth successful take and key release, upload begins automatically—there is no separate final review-and-send confirmation. Skip discards an unfinished set and is disabled while sending. [4], [7], [8]

Submission contains sentence IDs, frame counts, video bytes, corpus/consent versions and a persistent pseudonymous speaker ID. Cropping out eyes and omitting audio reduce exposure, but do not make a person's mouth video anonymous. Local clips are temporary; disposal/success removes them and startup attempts stale-file cleanup. Cleanup is best-effort file deletion, not guaranteed erasure. [4], [7]

The uploader uses an ephemeral session without cookie/cache/credential storage, refuses redirects, bounds requests to 45 seconds and resources to 120 seconds, validates six distinct clips, and limits encoded upload bodies to 24 MiB. These are meaningful client safeguards. The server implementation is absent from this reviewed tree; server validation, access controls, logging, retention periods, backups and downstream sharing were not verified. [4]

### 3. Withdrawal has a precise, narrower meaning

A removal receipt is saved with restrictive permissions before video transmission; ambiguous upload confirmation retains it. Retries bind to the same submission rather than silently declaring it unshared. Removal sends DELETE for each saved receipt, checks confirmation, and only then removes the local entry. The last removal also forgets the speaker identifier. [4]

The app explicitly warns that removal affects original shared sets, **not training already performed**. Losing the receipt file or moving to a different Mac can prevent this client's removal flow from locating earlier submissions; no account-based recovery mechanism appears here. A successful server acknowledgement cannot prove backup deletion or model unlearning. No public retention schedule or auditable server deletion implementation was present in the reviewed repository. Do not contribute clips on the assumption that withdrawal restores a never-shared state. [4], [6]

### 4. Paste defenses are good; focus remains a live boundary

AutoPaste avoids reading field text, excludes secure input/secure text fields, checks Accessibility trust, records the target process/element/selection, waits for modifiers, and abandons auto-paste if clipboard or focus changes. Target capture occurs at release, not at the start of dictation. It checks the field again before posting Command-V and sends events to the target PID. [6]

**Worked failure:** release in field A, then move focus to field B while final recognition is pending. The intended result is “Copied · focus changed,” not insertion into B. However, clipboard writing precedes the final focus check, so the transcript can still remain on the clipboard. The check and actual event delivery are not atomic; same-application focus can change after validation. This is a residual race, not a reproduced exploit. An end-to-end claim across editors cannot be made from source alone. [6]

### 5. Strong bounded queues do not establish all recovery guarantees

Camera configuration is serialized, callbacks are generation-gated, and stop invalidates output before asynchronous session shutdown. Reader admission allows three ordinary queued frames plus a separate 12-frame onset allowance; Practice allows 30 in-flight JPEGs and roughly ten-second clips. Engine preview/final queues are bounded at one/three, with roughly 17.8-second phrase segmentation. Punctuation falls back to original words after 120 ms for previews or 600 ms for final formatting. [3], [5], [7]

Ordinary held capture has a 120-second timeout; hands-free capture intentionally has none. Finishing has a 15-second watchdog. Reset acknowledgements and generation checks suppress stale output. But Reader.stop sends termination without a forced-kill deadline, and its newline-delimited output accumulator has no explicit byte ceiling. Bounded frame queues therefore do not prove recovery from every hung worker or malformed subprocess output. Hands-free accumulated transcript and total session duration are not globally capped by those per-phrase limits. [3], [5], [6]

### 6. Demos and accepted training clips are not an accuracy benchmark

The public blog shows one four-second Photo Booth example and reports the author's subjective success with very quiet natural speech; it distinguishes the hands-free animation's sample caption. It does not supply a held-out multi-speaker test set, WER/CER, confidence intervals, rejection rate, hardware latency distribution or demographic/lighting breakdown. The repository tests contain synthetic events, mocks and state-machine checks; that is useful engineering evidence, not measured lip-reading accuracy. [8], [9]

Practice selection is prompt-conditioned and acceptance-filtered: only clips whose recognized words match a known displayed sentence proceed. A six-of-six accepted set omits retries, failures and excluded users, so it cannot estimate spontaneous dictation performance. The inspected Reader interface does **not** pass the displayed phrase into the decoder; selection bias should not be confused with an established prompt-leakage bug. A future evaluation should report all attempts on unseen speakers and unscripted phrases, including homophenes, names, negations and numbers. [3], [7], [8]

## Models, licensing and distribution

The application is MIT, copyright Andy Tyler. THIRD_PARTY identifies the Ghostwriter-derived tracking/FLARE port and ConvNeXt/FLARE material as MIT, adapted Transformers portions as Apache-2.0, a publisher-marked MIT FLARE checkpoint at a pinned Hugging Face revision, and Apache-2.0 punctuation assets. MediaPipe model/card references are provided separately. Preserve all applicable notices; application MIT is not a blanket license certification for every training dataset or model artifact. No model downloads or independent chain-of-title investigation were performed. [2], [10]

Conversion pins the original checkpoint, derived asset digests, tracking bundle and punctuation revision. Runtime preparation includes a transitive hash lock. Packaging scripts perform signing, notarization submission, stapling and Gatekeeper checks. The latest listed release at inspection was **v0.13.2-research-preview**, published December 22, 2026, matching the reviewed SHA and fixing a reported camera-signing issue. Its 1,087,015,209-byte arm64 DMG and checksum asset are metadata evidence only: the binary was not downloaded, signatures were not inspected, and source-to-binary reproducibility was not established. [10], [11]

## Maturity, alternatives and operational fit

There are 20 Swift test files and three Python test files covering upload, matching, privacy, capture, recovery, punctuation and other behavior. No `.github` workflow was present in this revision. Tests were read, **not run**; no passing CI or real-device reliability claim follows. GitHub's anonymous API snapshot on December 23 showed 53 stars, zero forks and zero open issues; its last push was December 22. These are mutable activity signals, not quality scores. [8], [12]

| Need | Better fit / tradeoff |
|---|---|
| Quiet, experimental English dictation on supported Mac | Speechless is a plausible supervised trial; inspect every result |
| Deterministic private entry of names, numbers or consequential text | Keyboard input avoids recognition uncertainty and camera contribution entirely |
| Audio permitted and camera undesirable | Compare an established microphone-based dictation workflow on the same held-out phrases; no comparative accuracy test was run here |
| Cross-platform, unsupported hardware or guaranteed offline contribution | Not established by this Mac-specific preview; do not treat Practice as offline |

No paid service is needed to inspect the source. Building requires native arm64 Python, Swift/Xcode tools, large asset downloads and attention to separate model notices. Prefer a reversible, non-sensitive Playground trial before any auto-paste or training contribution; that is a proposed next experiment, not work performed in this review. [1], [10]

## Verification and limits

Verified: anonymous public source availability; canonical deduplication; exact checkout and release tag; static capture, inference, clipboard, consent, withdrawal, packaging and selected test paths. No source code was executed. No credentials, user recordings or private data were used. No server probing or training submissions occurred. Device permissions, cancellation timing, deletion fulfillment, accuracy, performance, installer identity and current dependency security were not empirically verified. The companion guide is an illustrative state model, not a camera or recognition demo.

## Evidence

All code links below are pinned to the reviewed revision.

- [1] README and platform/build requirements; [2] application license.
- [3] Reader subprocess and protocol; [4] Practice upload/removal client.
- [5] Python engine; [6] Swift application, camera, clipboard and stores.
- [7] Practice session state machine; [8] test source inventory.
- [9] public author blog (retrieved December 23, 2026; publication date not stated in retrieved text).
- [10] third-party/model notices; [11] release metadata; [12] repository metadata.

Additional exact-path anchors: [Camera](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Services/Camera.swift), [AutoPaste](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Services/AutoPaste.swift), [PracticeRecorder](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Services/PracticeRecorder.swift), [Studio](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Stores/Studio.swift), [PracticeMatch](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Models/PracticeMatch.swift), and [packaging/conversion scripts](https://github.com/andytyler/speechless/tree/4daee8985574f964437d9e2fedc8a8fbed4e52a6/script).

[1]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/README.md
[2]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/LICENSE
[3]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Services/Reader.swift
[4]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Services/PracticeUpload.swift
[5]: https://github.com/andytyler/speechless/tree/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Engine
[6]: https://github.com/andytyler/speechless/tree/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless
[7]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Sources/Speechless/Stores/PracticeSession.swift
[8]: https://github.com/andytyler/speechless/tree/4daee8985574f964437d9e2fedc8a8fbed4e52a6/Tests
[9]: https://speechless.ajt.dev/blog/
[10]: https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/THIRD_PARTY.md
[11]: https://github.com/andytyler/speechless/releases/tag/v0.13.2-research-preview
[12]: https://api.github.com/repos/andytyler/speechless

**Attribution:** Andy Tyler and Speechless contributors; application MIT. Original review and illustrative guide, not copied application code.
