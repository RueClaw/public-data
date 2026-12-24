# Freefall (colonelpanic8/freefall)

**Repo:** https://github.com/colonelpanic8/freefall

**Author / license:** Ivan Malison; MIT. Preserve copyright and permission notices when redistributing substantial source. Dependency and bundled-asset terms remain separate. [License](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/LICENSE)

**Reviewed:** 2026-12-24 (UTC)

**Revision:** main at **b563e18b30a199458174d0371915405364e265ef**; targeted operational static review.

**Latest release observed:** v0.18.1, published 2026-12-23; tag resolves to **9c2327087f7b55da6a03fce6e44b87fa8973bf35**, not the reviewed main SHA. [Release](https://github.com/colonelpanic8/freefall/releases/tag/v0.18.1) · [Tag](https://api.github.com/repos/colonelpanic8/freefall/git/ref/tags/v0.18.1)

**Stack:** Rust desktop, Kotlin/Compose Android, WebRTC; Rust manifest declares edition 2024. [Manifest](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/Cargo.toml) · [Android tree](https://github.com/colonelpanic8/freefall/tree/b563e18b30a199458174d0371915405364e265ef/android)

**Verification:** Public source and GitHub metadata only. No upstream builds/tests, installation, accounts, provider requests, device access, microphone/screen capture, downloads of binaries/models/media, or live probes.

## Verdict

⚠️ **Interesting for supervised experimentation, not an unattended deployment recommendation.** The implementation has useful local boundaries: exact named-action dispatch, process timeouts, confirmation handling, and explicit session teardown. These are not a universal approval policy, a sandbox around signed-in applications, a remote-data deletion guarantee, or rollback for completed effects. The fixed unofficial cloud dependency dominates operational reliability. [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md) · [Actions](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/actions.rs) · [Session](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/session.rs)

## What it is—and what remains a publisher claim

The README presents a native desktop and Android client for a service it calls “OpenAI Skydive,” using an undocumented cloud interface, live screen video, speech/text requests, click-through ink, and desktop/device control. It says a signed-in eligible account is required and standard API keys or alternative providers cannot replace that backend. **Those product/access statements are attributed to the publisher, not independently verified OpenAI availability or plan facts.** This review neither reconstructs that interface nor examines authentication or cryptographic protections. [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

The architectural separation is between the cloud session, local visual overlays, and local input/action execution. A click-through overlay is presentation, not isolation: real target applications can still receive input. Multiple desktop backends and a separate Android app do not establish equivalent consent or emergency controls across platforms. [Backend dispatch](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/mod.rs) · [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

## Permissions and action gates

- **Portal permissions are meaningful but route-specific.** The portal backend records granted input devices and supports view-only capture. The README says denied portal input must not fall back to other injection helpers. Backend tests cover view-only behavior; this was not exercised on a compositor. Do not extend that promise to X11, Windows, or compositor-specific routes. [Portal](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/portal.rs) · [Backend tests](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/mod.rs)
- **Confirmation is not approval before every action.** The session handles explicit confirmation requests, denies subsequent commands in a rejected batch, and includes timeout/disconnect tests. Noninteractive backend confirmation fails with “Human confirmation required.” Ordinary authorized commands have a separate execution path; this is not an independent local classifier of every risky operation. [Session](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/session.rs) · [Backend](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/mod.rs)
- **Named actions narrow syntax, not authority.** Desktop requests resolve exact configured names to fixed argument vectors. Unknown names fail; there are no model-supplied extra arguments in this path. Execution clears the environment then restores an allowlist, limits duration to three seconds, bounds displayed output to 512 bytes, and attempts child cleanup on drop. The selected program still has the user's ordinary privileges and can change files or contact services. A configured shell or powerful helper remains powerful. [Actions](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/actions.rs)
- **Action output can leave the machine.** Results are sanitized into a capture banner. Sanitizing display text is not secret detection; output placed in the streamed scene should be treated as cloud-visible. Keep actions minimal and avoid tools that print private data. [Result handling](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/actions.rs) · [Dispatch](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/mod.rs)

## Stop, pause, and already-completed effects

The Windows README distinguishes **Pause actions** from **Stop**. Pause denies pending approval and lets the current action finish; wait for “Actions paused.” Screen sharing and enabled audio remain live, and remote work/usage may continue. Resume accepts newly arriving work rather than replaying paused commands. The session implements pause epochs and rejects commands crossing that boundary. [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md) · [Session](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/session.rs)

Stop ends the session control loop. Named-action cleanup kills the child and, on Unix, its process group; Windows uses a kill-on-close job when attachment succeeds. Cleanup is best effort, not guaranteed recovery of every descendant or external side effect. A click already delivered, message already sent, or file already changed is not undone. The documented double-Escape emergency control requires the bar to have focus; Windows global stop shortcuts are optional and off by default. [Actions](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/actions.rs) · [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

**Worked failure:** an operator pauses before opening a private document, assuming “paused” means private. Input may be paused while screen/audio still stream. Disconnect before exposing sensitive content, then verify session state. Stopping afterward cannot retract data already sent or undo a submitted application action. This is a consequence of documented control semantics, not a measured incident.

## Screen/audio egress and retention

The README warns that live sessions stream screen video and can operate signed-in apps. Native desktop microphone capture is described as on by default where available; system-audio sharing is off by default. A synthetic sandbox target avoids sharing the real desktop but still starts a cloud session unless using the documented offline demo. Neither hidden ink nor paused input establishes privacy. [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

Task memory is opt-in for desktop/sandbox modes. The source has a 30-day retention constant and private Unix file/directory checks; the README describes expiry filtering on load, not a background erasure deadline. Requests/titles can be plain text and selected history is sent back on reconnect. Turning memory off does not remove existing archives; local deletion does not delete remote data. Local-history UI distinguishes linked and unlinked records and blocks editing active/queued archives. Optional traces can retain prompts, planner context and command results. No provider retention policy or remote deletion outcome was verified. [Task memory](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/task_memory.rs) · [History UI](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/bar/history.rs) · [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

## Android is not desktop parity

The manifest requests network, microphone, overlay, foreground-service and notification-related capabilities. Shizuku/Portal control authorization is separate from permission to draw over apps or use the microphone. Settings default live microphone on; locked-assistant mode, virtual display and notification-summary sharing default off. Enabling notification summaries or alternate device targets adds exposure, not merely UI preferences. [Manifest](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/android/app/src/main/AndroidManifest.xml) · [Settings](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/android/app/src/main/java/io/github/colonelpanic8/freefall/data/FreefallSettings.kt)

The controller checks microphone setup and manages helper recovery, session attempts and foreground-service teardown. The Android agent cancels work and closes the session with bounded cleanup. This is static evidence, not a verified stop-time guarantee. Desktop named-action dispatch is explicitly limited to Linux/Windows inputs; do not assume desktop actions, Windows pause controls or task memory exist identically on Android. The README also distinguishes standalone Android from PC-controlled ADB, experimental iPhone and TV routes. None was tested here. [Controller](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/android/app/src/main/java/io/github/colonelpanic8/freefall/FreefallController.kt) · [Agent lifecycle](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/android/app/src/main/java/io/github/colonelpanic8/freefall/skydive/SkydiveAgent.kt) · [Desktop dispatch](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/backend/mod.rs)

## Installation, update and recovery

The README offers packaged Linux/Windows builds and an Android APK/F-Droid repository. Windows installer and Linux AppImage paths support in-app update/restart; other formats have different update ownership. The updater checks release-manifest digests before applying downloaded assets. This verifies that defensive mechanism exists, not installed-binary provenance or mathematical cryptographic strength. No assets were downloaded. [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md) · [Updater](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/update.rs)

AppImage replacement copies to a sibling temporary file and renames it over the target; that function does not retain a previous-version backup. Preserve a known-good package and configuration before updating, avoid changes during an active session, and treat service-side changes as a separate failure domain that client rollback may not fix. Revoke unneeded OS/device permissions and inspect local history/traces when retiring a test setup. These are defensive recommendations, not performed recovery tests. [Replacement implementation](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/src/update.rs)

## Maturity and verification evidence

GitHub's CI run for the exact reviewed SHA reports successful fast checks plus Linux and Windows Rust jobs. **The Android job was skipped in that run.** The workflow uses path filtering; green does not mean every platform was tested at this revision. Tests exist for confirmation cancellation, pause boundaries and action handling, but none were run by this reviewer. CI checks do not demonstrate live cloud compatibility, hardware permissions, audio privacy or recovery under service failure. [Workflow](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/.github/workflows/ci.yml) · [Exact CI run](https://github.com/colonelpanic8/freefall/actions/runs/51496445983) · [Jobs](https://api.github.com/repos/colonelpanic8/freefall/actions/runs/51496445983/jobs)

The latest observed release is v0.18.1, while main has a different revision. Recent changelog entries add Windows pause/local-input controls, Android custom instructions and TV targeting, local history management, and expanded planner authority options. These are release-history context, **not changes since a prior review of this repository**. Optional planner “Full access” is another authority boundary; it was not evaluated as an isolated execution environment. [Changelog](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/CHANGELOG.md) · [README](https://github.com/colonelpanic8/freefall/blob/b563e18b30a199458174d0371915405364e265ef/README.md)

## Fit and bounded first experiment

| Need | Fit / tradeoff |
|---|---|
| Learn native overlay and local-control boundaries | Useful static study; the offline demo is the publisher's proposed first UI check. |
| Supervised, non-sensitive desktop assistance | Potentially interesting after checking permissions, stop behavior and eligibility on the exact platform. |
| Local-only inference or interchangeable providers | Not the architecture described by this README. |
| Sensitive signed-in apps or unattended consequential actions | Do not infer suitability from overlays, allowlists or CI success. |

Start with a source/configuration audit and no account: identify capture/audio routes, enumerate action programs and side effects, and locate the platform's actual stop control. If separately authorized later, the documented offline overlay demo should display ink without a service session; this review did not run it. Do not begin with a live sensitive desktop.

## Update Notes / identity check

Checked 2026-12-24. **Previous reviewed revision for this canonical repository: none found** in the public index/reviews or repository history search. Current revision: **b563e18b30a199458174d0371915405364e265ef**. The existing [Freefall review](https://github.com/RueClaw/public-data/blob/main/reviews/freefall.md) concerns **walidboulanouar/freefall**, a different repository and architecture; it is not a baseline and has not been overwritten or relabeled. This owner-qualified entry prevents a name collision rather than duplicating the same source.

## Scope limitations

Targeted files: README/license/manifests/changelog, desktop actions/session/backend/portal/update/history paths, Android manifest/settings/controller/service/agent lifecycle, and CI metadata/workflow. No exhaustive audit, runtime testing, protocol reverse engineering, authentication reconstruction, credential extraction, cryptographic analysis, device inspection, or service probing. Publisher demos and performance/platform claims were not reproduced. The illustration models documented control states; it is not connected to Freefall.

**Attribution:** colonelpanic8/freefall, copyright 2026 Ivan Malison, MIT. No upstream code, binaries, model weights or media redistributed.
