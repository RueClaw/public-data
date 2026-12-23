# SkySilent (HS1CMU/SkySilent)

**Repo:** https://github.com/HS1CMU/SkySilent
**Author:** Heath Sun; independent project, not an OpenAI endorsement.
**License:** MIT application code; downloaded models have separate, noncommercial/research restrictions as documented in the third-party notices.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** `2b55ba3c261ec624f3dbfff2799171aaa7546465` (2026-12-20 initial commit); scope: launch/setup, capture, calibration, inference orchestration, text delivery, notices and published results. No GitHub releases listed when checked.
**Verification:** Static source review plus independent arithmetic over six public JSON result files. No project code, tests, installer, model downloads, inference, camera, microphone, account or computer-control calls were run.
**Stack:** Python 3.12, PyTorch/MPS, Lipflow, MediaPipe, OpenCV/PyAV, PyObjC/AppKit/Accessibility; optional HTTPS text reconstruction. [1–9]

## Verdict

⚠️ **Interesting research prototype; not a safe default for unattended computer control.** SkySilent makes a useful experiment out of complementary lip readers and speaker calibration. Its public text runs support the reported transcription arithmetic, not broad accuracy or the claimed real-world task success independently. Default automatic submission, dynamic destination selection and a non-abstaining fallback are more consequential than a few percentage points of word accuracy. Start with low-stakes preview/confirmation, not actions that send, buy, delete or change permissions. [1–6]

## What it does

Hold Right Option, mouth a command, and release. Fast mode combines Auto-AVSR and FLARE; Heavy adds BRAVEn. The camera remains active while the bar runs. Frames are tracked and resampled into mouth crops; FLARE also uses face crops. Local LoRA tuning adapts readers using 40 calibration prompts, optionally 80 more. The app either sends ranked guesses directly into its target assistant's text field or asks a cloud text combiner for one reconstructed sentence. Hidden target UI changes the automatic route into dictation at the current cursor. [1–5]

The integration identifies a bundle and Accessibility control names, not a documented stable application API. OpenAI's official Skydive introduction independently describes a desktop computer-control interface and its own stop controls; that does not certify this third-party adapter, its benchmark, or compatibility on a particular machine. The repository's configured model identifier is `gpt-6.3-astra`; this review did not validate that identifier, entitlement, billing tier or API availability. [2][10]

## Architecture and findings

### 1. Local video does not mean no sensitive retention or egress

The inspected capture paths open video, not an audio stream. Live bar capture has no video-file writer. Calibration deliberately saves silent MP4s, JSON metadata, mouth/face NPZ caches and personalized adapters under the data directory. Normal operation appends recognized text, first guesses, timings and delivery status to a plaintext log; no rotation or expiry is implemented. Terminal output contains guesses too. Git-ignore is not a privacy boundary against backups or other local software. [3][4][7]

Live frames are ordinary in-memory objects, not explicitly erased; the reader's local variables can retain the last take while waiting for the next queue item. “Discarded after each take” should not be read as immediate zeroization. This is a lifetime observation, not a recovered-data experiment. [3]

The combiner posts text hypotheses and fixed instructions to `api.openai.com/v1/responses`, using a bearer key. It sends no image in that request, but preview/dry-run mode can still invoke it. Direct mode avoids this separate call when routing to the target assistant, not the receiving assistant's own network processing. Cursor output is subject to the receiving app. No telemetry path was identified in the inspected first-party modules; transitive dependencies, binaries and network traffic were not audited. [2–5]

Key setup masks input and writes/chmods `.env` to 0600; environment keys are also accepted. This is a local file, not Keychain storage. Calibration/log files do not receive the same explicit restrictive permission handling. Establish a retention policy for recordings, adapters and text logs before recording sensitive speech. [7]

### 2. Confirmation exists, but the default crosses the action boundary automatically

The default launcher uses Fast + Direct + send. Direct passes alternative guesses to the target with an instruction to infer the request and carry it out; it cannot show a final interpreted sentence for confirmation. Astra-style reconstruction supports `--confirm`: Option accepts and Command discards. A new take/cancel increments a generation counter so many stale queued/display results are dropped. These are useful controls, not an undo mechanism. [1–5]

There is no calibrated confidence threshold or action-risk policy in the delivery path. If cloud reconstruction raises an error, `decide()` returns the first available local guess with an explanatory status; automatic-send mode still sends it. The safer response for consequential work would be to stop and require review on fallback, not merely label reduced quality. Empty/no-face takes have guards, but nonempty text is not evidence of correct intent. [3][5]

Generation checks occur before dispatch, but `_send()` itself does not recheck generation before typing or Return. Cancellation during adapter activity cannot retract a sent command. The cursor adapter chooses the front app at delivery time and emits global keyboard events without a captured-target/focus invariant or readback; switching windows while inference runs can therefore redirect text. Confirmation reviews the words, not a pinned destination. This is a static race/focus concern, not a reproduced exploit. [2][3]

The dedicated adapter is more careful: it refuses an existing draft, targets the application PID, focuses/types/readbacks, and retries with a click when needed. Still, “sent” is inferred from an emptied field, not verified task completion. The retry path can clear partial field content and has no continuous ownership check against simultaneous human editing. UI labels can change, and the adapter does not invoke the target application's stop action. [2]

**Worked failure:** the README's “spring trip” becomes “spring ship.” In automatic mode a fluent but wrong sentence can be submitted. A network failure can instead select a weaker first guess and still submit. With confirmation enabled, the human can reject the words—but must also keep the intended destination stable. Once Return has acted, restarting a take is too late. [1–5]

### 3. Published arithmetic is reproducible; the end-to-end experiment is not

An independent implementation of word-level edit distance, using the published lowercase/alphanumeric/apostrophe normalization and ampersand expansion, produced the following counts from the six JSON files. This executed reviewer-written data analysis, not the repository's recount program or inference code. [6]

| Public run | Word edits / reference words | 1 − WER | Exact / 40 | Median saved latency |
|---|---:|---:|---:|---:|
| Fast, 120 calibration prompts | 19 / 282 | 93.26% | 29 | 1.936 s |
| FLARE alone, untuned | 92 / 282 | 67.38% | 17 | 1.873 s |
| Heavy, 40 prompts | 26 / 282 | 90.78% | 28 | 3.292 s |
| Heavy, 120 prompts | 21 / 282 | 92.55% | 29 | 3.275 s |
| Heavy, earlier search | 22 / 282 | 92.20% | 28 | 2.766 s |
| Heavy, untuned | 52 / 282 | 81.56% | 23 | 3.443 s |

These are repeated methods on the **same 40 sentences from one speaker**, not 240 independent utterances. Four Fast requests used local fallback after network failure and remain in the score. 93.3% word accuracy is compatible with 11 of 40 sentences not being exact. Stored timings can be recounted but were not measured again. [6]

The authors say the test recordings were separate from calibration; tuning code selects calibration sessions rather than test references. That is helpful separation, but recordings and full development history are absent, so independence, collection quality and wider recipe selection cannot be verified. A fresh frozen-configuration, unseen-session/multi-speaker evaluation is still needed. [4][6]

The reported **45/50 task successes (90%)**, **43/50 strict successes (86%)**, and **49/50 typed-reference successes (98%)** are different outcomes from WER. The report states one calibrated speaker, prerecorded takes, constrained stages, a 60-second task limit, 17 development-held-out commands, 12 free-form requests and 21 short commands. Task-success scoring was added after 18 judgments; strict scoring was fixed before the run. Identical inputs shared executions, four withheld harmful interpretations counted as misses, and earlier history-contaminated runs were discarded. These disclosures strengthen interpretability, but the published six transcription logs cannot independently reproduce 228 task executions or adjudication. The two-speaker 238-recording extension is also author-reported without its per-example outputs here. No claim of superiority over other projects follows. [1][6]

### 4. Pinning is good; recovery and cache validation remain partial

The project pins Lipflow to a full commit and supplies `uv.lock`. The installer's download helper verifies existing source files, downloads to `.part`, checks the declared SHA-256 and renames only after success. This is a useful fail-closed byte-integrity mechanism. We inspected it but did not download models or verify those external bytes. Hashes do not establish model licensing or safety. [8]

Converted FLARE/BRAVEn/USR output files are skipped based on existence, not a post-conversion checksum; interrupted/invalid converted output can therefore survive reruns. The launcher readiness shortcut likewise checks existence, while the bootstrap uv installer is fetched from a moving URL. Rerunning setup reuses verified completed source downloads but is not a complete byte-range resume or installed-state health check. [7][8]

The bar caps each take at 30 seconds, but its work queue is unbounded and cancellation does not interrupt in-flight model/cloud work. Multiple pending takes may temporarily retain large grayscale frame arrays. Cloud connections have a 20-second timeout and a bounded retry, with fallback as described above. Recording uses a separate uncapped frame list until stopped; camera failures can loop rather than trigger a user-facing recovery. Calibration supports two named sessions and then requires manual archival/cache removal. The tuning cache key depends on session/clip identifiers and recipe, not recording contents, so replacement clips with unchanged identifiers can reuse stale adapters. [3][4][8]

### 5. MIT does not cover all deployment inputs

SkySilent's own code is MIT with attribution requirements. Notices identify FLARE weights as CC BY-NC 4.0 and Auto-AVSR/BRAVEn-family inputs as noncommercial research material, distinguish code from weights, and preserve adapted-code notices. Some restrictions are upstream dataset-derived and are documented conservatively by SkySilent; no independent commercial-rights clearance was performed. Do not treat an MIT repository badge or a mirror's license label as permission to commercialize the whole pipeline. [9]

Python packaging targets Darwin arm64 and Python 3.12; the desktop integration uses macOS frameworks. The README reports an M4 MacBook Air/macOS 26 study, about 9 GB of downloads and 12 GB free for setup. These resource figures are author reports, not measurements here. No test suite or CI workflow was found in the pinned tree; a result recount script is not platform regression coverage. The metadata snapshot showed 11 stars, one fork and zero open issues—visibility, not evidence of reliability. [1][8][11]

## Comparison: three different output boundaries

This compares verified public README capabilities at pinned revisions, not reproduced accuracy. [12][13]

| Decision | SkySilent | Speechless | Read My Lips |
|---|---|---|---|
| Primary output | Automatic assistant command or cursor typing | Native Mac dictation/paste | Browser captions and SRT export |
| Reconstruction boundary | Local readers; optional cloud text; Direct delegates interpretation to receiving assistant | Advertises local recognition/punctuation; optional Practice uploads six mouth clips | Local models after setup; Quick/Deep need Apple silicon |
| Personalization | Local 40 + optional 80-prompt tuning | Practice is contribution, not a promise of immediate personal tuning | 20 practice + eight check recordings; explicit profile saving |
| Main decision | Does inferred text trigger an action? | Is paste destination right, and is sharing intended? | Is the reviewed caption accurate enough to export? |

The numbers are not comparable leaderboards: SkySilent reports one-speaker transcription and a separate action study; Read My Lips explicitly bounds its demo to one speaker/eight check sentences; Speechless's local dictation workflow alone establishes no cross-project accuracy ranking. For a silent-speech evaluation, freeze all settings and compare fresh utterances, per-speaker WER, exact sentences, latency and wrong-action rate separately. [1][6][12][13]

## First bounded experiment

After independently clearing model rights and platform requirements, use non-sensitive invented phrases in preview/confirmation and an inert scratch text field. Include a name, a number, an ambiguous word and a deliberate window switch. Expected observation: readers disagree, cloud fallback is distinguishable, and no consequential action is needed to evaluate the result. Verify destination and reject incorrect text. This experiment is proposed, **not performed**; dry-run can still send guesses to the cloud. Do not infer deployment readiness from a successful demonstration.

## Evidence

All SkySilent code links below pin the reviewed commit.

1. [README and launch modes](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/README.md), [default launcher](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/Bar.command).
2. [Target adapter](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/adapters/skydive.py), [cursor adapter](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/adapters/cursor.py).
3. [Bar capture, generations, delivery and logging](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/bar.py#L783-L1224).
4. [Recording](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/record.py), [crops/caches](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/takes.py), [reader and calibration selection](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/versions.py).
5. [Cloud request and local choice](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/combine.py), [fallback orchestration](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/go.py).
6. [Results provenance](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/results/README.md), [six JSON runs](https://github.com/HS1CMU/SkySilent/tree/2b55ba3c261ec624f3dbfff2799171aaa7546465/results/runs), [report](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/results/report.pdf), [normalization/recount definition](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/results/recount.py).
7. [Readiness and credential storage](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/ready.py), [data paths](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/skysilent/paths.py).
8. [Setup](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/setup.sh), [launcher bootstrap](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/launch.zsh), [package manifest](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/pyproject.toml), [lockfile](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/uv.lock).
9. [MIT license](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/LICENSE), [third-party notices](https://github.com/HS1CMU/SkySilent/blob/2b55ba3c261ec624f3dbfff2799171aaa7546465/THIRD_PARTY_NOTICES.md).
10. [Official OpenAI Skydive introduction](https://openai.com/index/meet-skydive/) (retrieved 2026-12-23; contextual product boundary only).
11. [Public repository metadata](https://api.github.com/repos/HS1CMU/SkySilent), [releases](https://api.github.com/repos/HS1CMU/SkySilent/releases) (snapshot 2026-12-23; last push 2026-12-20T18:58:19Z).
12. [Speechless README, 4daee8985574f964437d9e2fedc8a8fbed4e52a6](https://github.com/andytyler/speechless/blob/4daee8985574f964437d9e2fedc8a8fbed4e52a6/README.md).
13. [Read My Lips README, 7f7ffe880cbcde88e07c7b1fa3a095bd304f22a1](https://github.com/timkosters/read-my-lips/blob/7f7ffe880cbcde88e07c7b1fa3a095bd304f22a1/README.md).

**Attribution:** Heath Sun / HS1CMU/SkySilent, MIT application code; separate model and adapted-code terms. Analysis and guide are independent. No upstream code or media is embedded.
