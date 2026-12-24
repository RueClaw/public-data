# Omadive (ribeck18/omadive)

**Repo:** https://github.com/ribeck18/omadive

**Owner:** ribeck18; package maintainer Riley Beck

**License:** Apache-2.0; reuse is permitted subject to its notice, attribution and other terms.

**Reviewed:** 2026-12-24 (UTC)

**Revision:** fea781329c960173593aad9a7aecc000b5fbb4f3 — tag **v0.3.1** resolves to this commit.

**Verification:** Static source/history/metadata review only; no upstream builds, tests, installation, model/provider calls, microphone, screen or device access. Original review-guide rendering was tested separately.

**Stack:** Go, QML/Omarchy shell plugin, Hyprland/Wayland, PipeWire, uinput/wtype, Chromium DevTools, OpenAI/OpenRouter; optional sherpa-onnx Parakeet or Deepgram speech.

**Scope:** README/docs, manifests/license, CLI/setup/config, IPC, daemon/provider dispatch, agent action/risk/cancellation paths, stream/memory, browser/input boundaries, test inventory and published benchmark data.

## Verdict

⚠️ **Interesting experimental desktop agent, not an unattended sensitive-work deploy candidate.** The fast loop is unusually developed: live-caption corrections, ordered execution, stale-screen checks, pointer takeover, bounded recovery and detailed regression fixtures. But its purpose is to act before speech is finished, without asking first. A visual check of a Send button is not consent to send. Default continuous cloud transcription and verbatim local transcript logging also make this a poor fit for private background conversation or a real inbox without careful supervision. [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

## What it is

A voice-driven desktop companion for Omarchy Linux, with a typed command bar and direct desktop/browser control. It can launch applications, type, click, scroll, hold keys, draw overlays and execute shell commands. The present revision recommends OpenAI and enables listening by default; OpenRouter is an alternative path with local Parakeet or cloud Deepgram speech. “Local speech” describes one configuration, not an offline desktop agent. Model identifiers in this review are repository claims, not independent confirmation of model availability. [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md), [config](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/config/config.go)

### Identity and lineage: not the other Omadive

GitHub's public metadata reported this repository as **not a fork**, with 6 stars, 0 forks and 1 open issue on the review date. Its reachable history contains 32 commits, beginning with the JAC scaffold on December 17, 2026. The current release is v0.3.1, published December 24, 2026 at 05:16:32 UTC; the latest source commit is dated December 23 in its author timezone. These are activity facts, not quality scores. [Repository metadata](https://api.github.com/repos/ribeck18/omadive), [releases](https://github.com/ribeck18/omadive/releases), [root commit](https://github.com/ribeck18/omadive/commit/e0e00b0942145e9e998fcc40d54b720ef280301d)

The independently fetched public histories of this revision and **webmatze/omadive** at **57f6b9e4bd447b3b34d2359eac3e3510c6f2d328** have **no Git merge base**. The latter begins at **bb06667638cf2c3c9d4b8e189c4af1efc85a181a** on December 15. Both metadata records say non-fork. That establishes no shared ancestry in those reachable histories, not proof that no ideas or files were ever copied. Do not treat them as upstream/downstream merely because their names match. This repository credits Benson as inspiration. [webmatze history](https://github.com/webmatze/omadive/commits/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/), [attribution](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

## Architecture

| Layer | Mechanism | Consequence |
|---|---|---|
| Companion/CLI | QML plugin and newline-delimited JSON Unix socket | Typed asks and state subscriptions share daemon authority. |
| Speech | OpenAI continuous transcription by default; optional Parakeet/Deepgram for OpenRouter | Speech backend and decision backend are distinct privacy choices. |
| Planning | Live captions plus selected screenshots; overlapping fast-loop looks | A canceled look may already have left the machine and incurred usage. |
| Targeting | Fresh point comparison and selected close-up verification | Reduces stale-coordinate mistakes, not intent or approval mistakes. |
| Execution | Ordered input, uinput/wtype, Omarchy commands, bash and CDP | Acts with the user's desktop/browser capabilities. |
| Feedback | Actions/results, recent-request memory, local logs and UI usage estimate | Useful diagnostics also retain potentially sensitive text. |

Sources: [architecture](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/docs/ARCHITECTURE.md), [daemon direct controller](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/daemon/direct.go), [fast loop](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/fast_loop.go), [execution](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/exec.go).

## Findings

### 1. Target verification is not human approval

The README explicitly warns that starting Omadive starts listening and that it can type, submit forms, send messages and run commands without asking. It can finish from a live caption before the final transcript. There is no basis for describing the current default as “all irreversible actions wait for utterance completion,” much less as a confirmation dialog. [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

The point-first click path decides whether to request a close-up using label/instruction words and icon descriptions. Its risk vocabulary is intentionally narrow and English-oriented; ordinary dialog labels and non-English text do not automatically trigger the slow close-up on this path. Recognized navigation icons and a scoped canvas-erasure case can skip it. The legacy OCR fallback has different, broader classification. These are targeting heuristics, not a single safety policy applied equally to every action. [risk classification](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/risk.go#L9-L144), [point-first dispatch](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/target.go#L292-L365)

The executor's key action can press Return; browser typing accepts a submit flag, browser clicks use CDP, and browser evaluation executes JavaScript in the controlled page. Shell actions follow their own filter. The point-click close-up is not an approval gate around these entry points. OpenRouter is documented as using screenshot coordinates without the OpenAI click checks. [executor](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/exec.go#L303-L389), [browser actions](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/exec.go#L743-L780), [fast command parser](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/fast_commands.go), [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

**Operational consequence:** keep real send, purchase, destructive file and authenticated administrative workflows outside an initial trial. Study stale-target rejection plus explicit execution ordering, not unattended authorization.

### 2. Cancellation controls future work, not completed effects

Speech revisions can invalidate pending actions, a live stop caption holds execution, and completed effects are tracked to suppress accidental replay. Cancellation-aware input and foreground process-group cleanup are meaningful engineering work. They do not retract a click, submitted form, already-written file or remote request. [speech revision/replay tracking](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/speech.go), [stop hold](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/spoken_stop.go), [command cancellation](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/command.go#L41-L71)

Physical pointer takeover pauses the OpenAI task, drops queued input, and resumes after two seconds of quiet with a fresh view. A keyboard key alone does not pause it. Spoken “stop” interrupts work but keeps listening; the stop shortcut pauses listening; quitting releases the microphone. Merely moving the mouse is therefore not a persistent privacy switch. [stream pause handling](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/stream_session.go), [README controls](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

**Worked failure:** the live caption implies “send this”; a checked click reaches Send; the speaker adds “actually, don't.” Pending follow-up work may be canceled, but the delivered message remains delivered. Even a cancellation before dispatch does not recall transcript/images already sent to a provider. This is an illustrative state trace, not a reproduced incident.

### 3. Cloud egress and local retention are separate boundaries

With the default OpenAI route, audio is sent continuously while listening. Desktop inference carries transcript, selected focused-monitor screenshots, focused-window context, shortcuts/catalog/preferences and action results. Some selected clicks cause additional close-ups. The code separates audio transcription from desktop inference; screenshots are encoded into request images. Continuous local capture up to 30 fps is **not** a promise that 30 images per second leave the machine. The README says changing screens can send several per second. [transcription](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/openai.go#L17-L20), [audio send](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/openai.go#L290-L307), [image request](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/responses.go#L84-L103), [README data disclosure](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

Recent-request memory survives pauses/stops/reconnects. It has a 30-minute age, 24-request limit and approximate 256 KiB budget; the newest single request may exceed that budget. It is memory-only and feeds later requests. Separately, verbatim heard and typed text is logged; checkout logs are owner-only and not automatically trimmed, while the packaged service uses journal retention. Do not confuse bounded conversational memory with bounded transcript retention. [memory](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/memory.go#L12-L69), [transcript logging](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/daemon/direct.go), [log creation](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/cmd/omadive/main.go#L343-L365), [README retention](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

OpenRouter plus Parakeet keeps speech recognition local, **not** transcripts/screenshots/decisions. Deepgram additionally moves audio to a provider. Typed asks still send text and screenshots when listening is paused. Responses requests serialize a false store flag by default; that is not evidence that every provider has no retention or that canceled requests were never received. Provider-side retention terms were not audited. [request structure](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/stream/responses.go#L54-L82), [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

### 4. Owner-only files help; same-user desktop authority remains broad

Credentials resolve from environment, Secret Service keyring, then config. Keyring storage passes secrets on stdin. Config and backups use temporary files and atomic rename; new files are owner-only, with newly created config directories mode 0700. Existing parent permissions are not repaired by MkdirAll. The normal checkout log path explicitly tightens directory/file permissions. [key handling](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/config/config.go#L289-L368), [atomic writes](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/config/template.go#L369-L400), [logs](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/cmd/omadive/main.go#L343-L365)

The control socket is local Unix IPC: new parent directory 0700 and socket chmod 0600. The chmod error is ignored. Its trust boundary is OS file access, not per-command confirmation or separation between same-user programs. Watch subscriptions can expose transcript/status data. CDP connects to loopback, normally port 9222; a dedicated browser profile reduces accidental mixing but does not turn DevTools into a limited-permission browser API. Do not expose that endpoint or point the agent at a valuable authenticated profile for a first trial. [socket](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/ipc/ipc.go#L179-L200), [protocol](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/docs/PROTOCOL.md), [CDP client](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/cdp/client.go#L54-L76)

Shell execution uses bash -c with a short substring denylist and a timeout, not a sandbox or an allowlist of permitted effects. The subprocess environment strips the named provider API variables and BASH_ENV, and cancellation terminates most foreground process groups. That is good hygiene but does not remove ordinary user filesystem access, other environment values or desktop capabilities. Omarchy catalog commands are resolved separately to argv. [shell path](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/exec.go#L357-L378), [filter](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/exec.go#L777-L795), [environment](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/agent/command.go#L28-L39)

### 5. Packaging and compatibility need an intentional trial

The package targets x86_64/aarch64 Omarchy with Hyprland 0.57+, not generic macOS/Windows or every Wayland desktop. The module declares Go 1.27.4 and includes the Linux sherpa-onnx dependency; packaging enables cgo and installs shared libraries. No buildability or architecture coverage was independently verified. [module](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/go.mod), [package](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/packaging/PKGBUILD), [README](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/README.md)

The udev rules grant the logged-in seat user uinput access and access to mouse/touchpad/tablet event devices. These are user-level device permissions, not access granted only to this process. The rules themselves note that a combined mouse/keyboard receiver can qualify as a pointer. Install hooks reload/trigger rules; startup at login remains opt-in. Uninstall keeps models and settings. [pointer rule](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/packaging/70-omadive-pointers.rules), [uinput rule](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/packaging/70-omadive-uinput.rules), [install hooks](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/packaging/omadive.install)

Config sync is not byte-preserving: generated settings are refreshed, retired keys removed, active settings retained and previous content backed up to the next available .bak name. Custom comments may survive only in that backup. PKGBUILD consumes a locally generated source tarball and marks package-source checksums SKIP; this is a local build workflow, not a verified prebuilt release channel. [config migration](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/internal/config/template.go#L303-L400), [packaging](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/packaging/PKGBUILD)

## Maturity and performance evidence

There are **157 Go test files** across action parsing, cancellation/retraction, provider flows, screen/input, IPC and isolated desktop/benchmark harnesses. This is considerably more evidence than a demo-only repository, but file count is not a passing run. No .github workflow directory exists at the pinned revision; the public Actions API reported zero workflow runs on the review date. No CI pass is claimed here. [source tree](https://github.com/ribeck18/omadive/tree/fea781329c960173593aad9a7aecc000b5fbb4f3), [Actions metadata](https://api.github.com/repos/ribeck18/omadive/actions/runs)

The project's December 23 report is explicit about misses and sample size. In twelve synthetic moving-screen trials, it reports standard-tier ready-to-click median **1,303 ms**, Fast-tier **789 ms**, with only **2/6** Fast trials meeting 650 ms and no standard trials doing so. The separate 200-response image benchmark uses simple generated images; the local 30-fps detector bypasses the model. Neither proves general desktop reliability, live-microphone performance or safety in a real inbox. Small-sample p95 is effectively the worst observation. These are **upstream results, not reproduced measurements**; their provider/model availability and billing were not independently checked. [report and linked CSV data](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/docs/FAST-LOOP-RESULTS.md)

## Comparison and operational fit

| Option | Use when | Tradeoff |
|---|---|---|
| This OpenAI-first Omadive | Studying low-latency voice/vision scheduling on a disposable Omarchy session | Stronger checked-click loop; continuous cloud audio and broad unattended actions. |
| This Omadive with OpenRouter/Parakeet | Local speech recognition is important but cloud decisions are acceptable | Transcripts/screenshots still leave; lacks the same checked-click path. |
| Explicit native shortcuts/manual control | The task is predictable or carries expensive irreversible effects | Less flexible, but avoids model interpretation and background-speech activation. |
| webmatze/omadive | Evaluating the separately maintained same-name project | Review its own revision and architecture; no ancestry relationship was established. |

## Bounded first experiment

After separately accepting the install/device/provider boundaries, use a disposable Omarchy user and an unprivileged browser profile containing only a local dummy form. Start with listening disabled, use a typed navigation request, and inspect the screen before any submission. Test a correction before and after dummy dispatch and physical takeover. **Expected observation:** queued work may stop, but a completed dummy submission remains; mouse pause is temporary. Do not use a real inbox, financial account or private conversation as the fixture. No such live test was performed for this review.

## Verification and limitations

- Confirmed anonymous public metadata/source access, exact source/tag identity, license, reachable history, no merge base with the pinned webmatze history, test-file inventory and absent GitHub Actions runs.
- Statically traced representative execution, targeting, cancellation, data/retention, config, IPC, CDP and packaging paths. This is not an exhaustive security audit or a guarantee that every backend behaves identically.
- Did not execute upstream code/tests/installers; download models/release binaries; invoke paid providers; access devices, microphone or screen; or validate real desktop latency and recovery.
- Rendered and interacted with the original standalone and sanitized guide at desktop/phone widths. This validates presentation only, not Omadive.

**Attribution:** ribeck18/omadive, Apache-2.0. This review and its conceptual interaction are original analysis, not bundled upstream software. [License](https://github.com/ribeck18/omadive/blob/fea781329c960173593aad9a7aecc000b5fbb4f3/LICENSE)
