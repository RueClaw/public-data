# Opensky (saadkamal/opensky)

**Repo:** https://github.com/saadkamal/opensky

**License:** MIT; preserve copyright and permission notices when reusing code.

**Reviewed:** 2026-12-24 (UTC)

**Revision:** `1740d9ebdb0a1999cabd8ae53bee2277654dc150` (main snapshot). Latest release observed: **v0.9.14**, published 2026-12-24 18:34 UTC; tag commit `5c9b8a6d9c43641ea58cdd67f7d5daef7992301d`. The release and inspected main are different revisions.

**Verification:** Static source review only. No upstream installation, execution, tests, model downloads, desktop access or provider calls.

**Stack:** JavaScript, Electron, native desktop adapters, local speech/vision servers and cloud clients.

**What it is:** A voice/text desktop assistant combining exact local commands, screen-aware model requests and guarded desktop actions.

## Verdict

⚠️ **Interesting — supervised desktop assistant, not an unattended operator.** Separating model proposals from local approval, target identity and result observation is a strong design. Substantial defensive code and regression fixtures exist, but selective default approval, broad screenshot disclosure, uneven platform guarantees and acknowledged release failures rule out an unqualified deployment recommendation. Start with disposable data and every-action approval, not a terminal, payment or production account.

## Architecture and standout features

The command bar routes exact commands to native actions; other requests capture a view and use the chosen model. Validated model steps converge on main-process callbacks, an observation binding, a shared executor and Guard before platform dispatch. A new observation can invalidate a prior target even when the pixels match. Local inference changes the data recipient, not the desktop permission boundary. Evidence: [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [app/commands.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/commands.js), [app/controls/guard.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/guard.js), [app/screen-sample.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/screen-sample.js).

| Layer | Implementation and consequence |
|---|---|
| UI/broker | Electron main process owns credentials and native dispatch; preload exposes finite channels. |
| Models | Local and cloud adapters receive shared action/capture callbacks. |
| Input | macOS Accessibility, Windows helper/UI Automation, X11 and compositor-specific Linux paths. |
| Voice | Exact locally transcribed commands can avoid vision calls; live connections can send audio and screen updates. |
| Storage | Encrypted keys; plain-text preferences and workflow templates. |

Sources: [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [app/providers.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/providers.js), [app/preload.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/preload.js), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md).

## Approval: enforcement, defaults and local exceptions

The Guard implements `matters`, `all` and `never`, with selective approval the default. Local cost classification uses the step, app and control; declared model effects can add review, not waive it. Missing or unknown effects reject model batches. Numbered selection always asks; workflow review is explicitly requested. The approval window is separate from the command bar and is not a model-supplied confirmation flag. Sources: [app/providers.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/providers.js), [app/commands.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/commands.js), [app/controls/cost.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/cost.js), [app/controls/guard.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/guard.js), [app/controls/review-preload.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/review-preload.js).

The exact local fast path matters: `execute` skips `guard.before` for `localOnly` while retaining executor cancellation/takeover and target checks. The provider callback routes sensitive spoken local steps through normal Guard review; simpler local navigation can skip that review. Thus local commands are not equivalent to model proposals, and local does not mean every action asks. Selective classification can miss a misleading/unreadable control; the project documents that limit. Sources: [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md).

## Cancellation, takeover and stale focus

Request epochs, abort signals, selected display and keyboard target are checked around asynchronous waits and after approval. Guard rechecks pixels and control identity; another click needs a new observation. A changed target can invalidate an approved action. Stop cannot undo already-dispatched input, and OS focus can still change after the final check. Bounded re-observation is not permission to repeat an uncertain click. Sources: [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [app/input-guard.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/input-guard.js), [app/controls/guard.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/guard.js), [test/capture-binding.test.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/test/capture-binding.test.js), [test/input-guard.test.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/test/input-guard.test.js).

**Worked failure:** the model proposes typing into a draft; the user approves, but another window takes focus while the dialog closes. The saved target must still match before dispatch. Expected behavior is pause, not transfer of permission to the new document. This is a code/fixture-derived expectation, not a desktop experiment run here.

## Guidance is not a general dry-run contract

The README offers pointing and marking, and local pointing cannot itself click. This does not establish that arbitrary “show me” requests have no side effects; no universal dry-run execution contract was established in the inspected interface. The specific **Look again** follow-up is different: it sets `request.readOnly`, excludes local workflow/shortcut replay and makes `runBatch` reject actions. Prefer explicit boundaries over natural-language intent. Sources: [README.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/README.md), [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [app/pointing.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/pointing.js).

## Data egress, retention and offline scope

Local transcription does not make cloud vision private: screenshots, conversation and tool results can still leave the computer. Live sessions may continue sharing during silence. Control-name sharing is optional/off by default, but screenshots can reveal the same labels already. A selected display can contain unrelated windows; optional one-window mode has substantial restrictions. Sources: [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md), [app/window-only.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/window-only.js), [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js).

Private operation requires local speech and vision after initial downloads, trusted server configuration and any cloud/server-sharing features disabled. Automatic update checks independently contact GitHub. MiniCPM temporary media may remain after a crash; copied screenshots may survive in clipboard history; workflows and custom instructions are plain text. External connectors and providers have separate logs and retention policies. A client storage preference is not independently verified deletion. No provider plan, model availability, pricing or retention comparison is endorsed here. Sources: [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md), [app/minicpm.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/minicpm.js), [app/local-vision.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/local-vision.js), [app/updates.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/updates.js).

## Defensive credential storage and Electron trust boundary

Provider settings use Electron `safeStorage` and reject the Linux `basic_text` backend. Custom keys bind to their configured root; changing it clears the saved key. API-key environment variables are removed before children inherit the environment. Settings writes use a temporary file and replacement rather than truncating the old file. These are defensive implementation observations; no credentials were accessed or extracted. Sources: [app/providers.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/providers.js), [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js).

Windows use sandboxing/context isolation, local files, popup denial and navigation blocking. Preload channels are allowlisted; approval uses its own preload. Several handlers validate sender/frame or state, but this was not an exhaustive IPC authorization audit. A finite bridge alone does not prove every handler safe. Sources: [app/preload.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/preload.js), [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [app/controls/review-preload.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/review-preload.js), [test/preload.test.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/test/preload.test.js).

## Update consent, provenance and recovery

The update experience is notice plus opt-out, not affirmative permission for each background download. Scheduling starts once the saved choice is true; the bar defaults that choice on after showing the notice. Automatic downloads install on quit or explicit Restart; manual checks ask before download. Non-self-updating archive/ZIP installs may only offer a release link. Disabling checks after a Mac download may not cancel installation at quit. Errors offer GitHub releases, but no automatic rollback or transactional recovery guarantee was established. Sources: [app/updates.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/updates.js), [app/main.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/main.js), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md).

Package configuration identifies GitHub release delivery and platform signing configuration. No binaries were acquired, and installed provenance, signatures and update recovery were not independently tested. Cryptographic or attestation weakness analysis is outside this review. Sources: [package.json](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/package.json), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md).

## Platform and installation fit

| Platform | Boundary |
|---|---|
| macOS / Windows | Bundled speech/vision helpers and native accessibility/focus implementations; physical hardware coverage not established here. |
| X11 | Desktop tools and AT-SPI; one-window mode requires 100% scale; release notes acknowledge missing characters in some text. |
| Hyprland | One active display; native Wayland targets preferred for typing; manual stop binding recommended. |
| GNOME Wayland | Portal consent and PipeWire helper with different keyboard/focus constraints. |
| niri / Sway | Restricted local-command experiment, not general voice/model control. |

Sources: [docs/linux.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/docs/linux.md), [app/controls/platform.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/controls/platform.js), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md), [release notes](https://github.com/saadkamal/opensky/releases/tag/v0.9.14).

Linux installation needs explicit tools and manual Omarchy binding edits; preserve existing compositor configuration. Runtime Hyprland rules are temporary rather than configuration-file writes. Optional open-at-login registers the OS login entry. Mac permission repair resets this app's entry rather than granting permission. Sources: [docs/linux.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/docs/linux.md), [packaging/omarchy/opensky.lua](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/packaging/omarchy/opensky.lua), [app/login.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/login.js), [SECURITY.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/SECURITY.md).

## Maturity and evidence quality

Public metadata observed during review: 8,106 stars, 1,210 forks, 70 open issues; popularity is not safety evidence. The repository was publicly accessible without authenticated source access. [LICENSE](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/LICENSE) contains MIT terms and [package.json](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/package.json) version 0.9.14. Release-tag code must not be assumed identical to the newer reviewed main snapshot.

CI declares Linux/macOS/Windows jobs, dependency checks, unit tests, desktop fixtures and Electron smoke tests. Benchmark documents distinguish simulated controls/models from real-provider work and acknowledge small samples and corrected scoring. Hidden-window fixtures assert final state and wrong-click/stop cases, but do not exercise OS input. No passing CI status or benchmark result is independently certified here. Sources: [.github/workflows/ci.yml](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/.github/workflows/ci.yml), [docs/desktop-benchmarks.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/docs/desktop-benchmarks.md), [docs/latency.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/docs/latency.md), [test/desktop-benchmarks.test.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/test/desktop-benchmarks.test.js).

The v0.9.14 release reports improved spoken targeting while acknowledging adjacent-button errors for typed Gemini requests and 15/480 X11 texts with a missing character in its own test. It explicitly lacks a physical second-screen, real Windows ARM and Intel Mac trial for that release. These are upstream-reported findings, not reproduced measurements. [Release evidence](https://github.com/saadkamal/opensky/releases/tag/v0.9.14).

## Comparison and bounded first experiment

Prefer deterministic local navigation when sufficient: it avoids vision round trips. The isolated named-control browser interface is another option for limited web tasks: per-action manual approval, a fresh profile and single-origin restrictions rather than the regular browser session. Visual AI is useful when interpretation is necessary, at the cost of ambiguity and broader disclosure. A deterministic API integration does not need a desktop agent. Sources: [app/commands.js](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/app/commands.js), [docs/browser.md](https://github.com/saadkamal/opensky/blob/1740d9ebdb0a1999cabd8ae53bee2277654dc150/docs/browser.md).

For a later authorized trial, use a disposable document, typed input, every-action approval and an isolated screen. Change focus during review and verify the new target remains untouched; test Stop separately and inspect actual state. Pause is an acceptance criterion, not a result observed here. Do not begin with credentials, messages, purchasing or a terminal. Keep a manual fallback.

**Attribution:** Saad Kamal and Opensky contributors, MIT. Independent public-source review and original explanatory diagram; no upstream executable content embedded.
