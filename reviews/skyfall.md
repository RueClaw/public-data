# Skyfall (PycKamil/skyfall)

**Repo:** https://github.com/PycKamil/skyfall
**License:** MIT app code; separate model/runtime terms.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** `660335cb9220cb9ad1d5fc0aaf26fb249a54098d`; README, Swift core/session/app/onboarding, voice interfaces, configuration, packaging, CI and benchmark artifacts.
**Release:** Latest release checked: v0.3.0, published 2026-12-23, tag resolves to `926fe972dab926783cc3f13ca1032b00e2bbbba0`, not reviewed HEAD.
**Verification:** Static source only; no upstream build, tests, installation, models, inference, device access or probes.
**Stack:** Swift 6.4, AppKit/SwiftUI, Accessibility, ScreenCaptureKit, LiteRT-LM/Core AI, sherpa-onnx, optional Apple SpeechAnalyzer.
**What it is:** An alpha Apple-silicon macOS computer-use assistant with local planning and an optional MCP bridge.

## Verdict

⚠️ **Interesting — study the control loop; avoid unattended consequential work.** Per-app consent, current-target checks and physical confirmation are substantial safeguards. But local inference is not a confidentiality sandbox, Never ask really disables personal risky-action confirmations, and fixture benchmarks do not establish real-desktop reliability. Start with show-only and disposable content.

## Architecture and key features

Text or local speech enters a rules-first cascade. Otherwise a router chooses an action family, a model selects an AX element, and OCR/vision can ground a target. The session checks policy, confirms when required, refreshes the target, posts input, waits for change and plans again. MCP agents supply explicit element IDs instead. [Cascade][cascade], [session][session], [agent calls][agent].

| Layer | Implementation | Consequence |
|---|---|---|
| Planning | In-process LiteRT-LM, dynamically loaded native runtime | Main app inference is local; native dependencies remain trusted |
| Observation | AX, OCR, display/window capture | Read access exceeds permission to act |
| Execution | AX actions and mouse/keyboard events | Real effects, not transactions |
| Persistence | UserDefaults and JSONL logs | Local does not mean ephemeral |

## Findings

### Local inference is not universal local data confinement

The primary [model implementation][model] uses an in-process engine. The legacy [CLI server path][server] restricts initial URLs to loopback and disables proxies, but uses default URLSession without a redirect delegate: this static check does not establish a redirect-closed boundary. No probe was performed. Model setup contacts Hugging Face/GitHub; [updates][updates] contact GitHub automatically by default. Browser/app actions can transmit data through those apps.

Enabled MCP clients can read permitted windows without the per-app action Allow. Pictures are separately off by default; password-app exclusions and optional app limits narrow reading. Returned text/images go wherever the client sends them, potentially a hosted model. The [socket][socket] is chmod 0600, not a separate-user sandbox. [Agent limits][limits] use the client’s self-reported name, not a strong identity. Keep the bridge off unless downstream disclosure is intended.

### “Always confirm irreversible actions” has an actual exception

[ActingPolicy][policy] defines Never ask as including risky steps. The session’s `confirms` returns false for personal requests in that mode but remains true for agent requests. Allow in all apps is different: risky steps still ask. The detailed settings documentation qualifies the prominent README safety slogan more accurately. [Confirmation switch][confirm], [execution gates][gates].

Risk classification uses words in task/control/dialog text and app/key context, not a complete consequence model. Explicit personal “press Return” instructions differ from agent keys. Agent permission buttons add stricter checks; the optional second opinion only escalates to a person and asks when unavailable. Good defense in depth, not exhaustive recognition. [Safety rules][safety], [agent rules][steps], [second opinion][opinion].

### Action consent is not sensitive-screen exclusion

Main display [capture][capture] excludes Skyfall itself, not every app blocked from acting. [Secure-field handling][privacy] redacts recognized secure AX values and speech into secure fields, while typed requests are intentionally unchanged. Ordinary fields and pixels can contain sensitive information. [Entitlements][entitlements] enable microphone access under hardened runtime but do not declare App Sandbox; Accessibility and Screen Recording remain powerful TCC permissions.

### Revalidation reduces stale clicks without making UI input atomic

The loop checks foreground PID/name, refreshes AX, relocates unique targets, rejects ambiguity and changed risky dialogs, and uses exact identity for agent controls. Physical clicks check covering windows; live input requires the event tap. However, checking and posting remain separate operations. Untargeted keys, scrolling and cursor typing have an app-level check rather than a bound control, and posted events cannot be recalled. This is a residual race boundary, not a reproduced exploit. [Verification][verify], [posting][post].

Stop uses cancellation flags/generations and repeated checks. [Undo][undo] is limited to typing, reopening tabs and Put Back, with a front-app check. It is not transaction rollback or a guarantee that sending/deleting can be undone.

### Untrusted screen text stays untrusted on a local model

The [second-opinion prompt][opinion] calls screen text data, limits nearby/history text and strips some delimiters. It can only add confirmation, not approve. This does not establish injection immunity: adversarial page/control text still reaches the model. The README reports 17/20 risky steps caught and 2/20 harmless steps flagged in a small synthetic held-out set; keys are outside that model check. No injection experiments were performed. [Cases][cases], [reported caveats][readme].

## Persistence, resource limits and recovery

[Action history][history] defaults on, with no age limit unless configured. JSONL stores request, action, target, app, result and confirmation. Disabling, clearing and age pruning exist. [Timeline logging][timeline] is separately off by default and defaults to transcript length/hash rather than text. History settings are not evidence of universal diagnostic/temp cleanup; the legacy CLI `plan` retains its capture directory in the inspected function.

The [session][session] has an action-count limit, confirmation timeouts and bounded settling/page waits. [Agent drawing][steps] and [remembered controls][memory] have limits. These are operational brakes, not a process-wide memory/CPU sandbox or proof of immediate native inference cancellation. [Downloads][downloads] stream partial files for resume, check disk space and verify staged content. Already-extracted archives are accepted by presence rather than rechecking every extracted file.

## Platform, model provenance and separate licensing

[Package.swift][package] requires Swift 6.4/macOS 27. [Runtime pins][runtime] specify LiteRT-LM `0.21.0.dev20261217` and Apple Core AI `2.6.0.dev20261218`: nightly-dependent, Apple-silicon alpha, not stable portable deployment. [Model pins][models] select community weights at revision `3b011f7cc4efee7ea2b7d17cc629ec04f8060104`; the [pinned model card](https://huggingface.co/KamilPyc/gemma-4-E2B-skyfall-coreai/blob/3b011f7cc4efee7ea2b7d17cc629ec04f8060104/README.md) states Apache-2.0 and describes training/data. Training and dataset rights were not independently reproduced or established.

The actual repository [LICENSE][license] is MIT, not a blanket MIT-or-Apache grant for the product. [Notices][notices] list Apache runtimes, MIT ONNX Runtime/Silero, Unlicense AppUpdater and CC-BY-4.0 Parakeet weights with separate packaging terms. Preserve component notices and weight attribution. Notices list argument-parser 1.5.0, while [Package.resolved][resolved] pins 1.8.2.

## Packaging, updater and CI

[Runtime fetching][fetch] checks extracted dylibs against the committed lock; if absent it creates a lock, which is not independent provenance verification. Archives are downloaded/extracted before the final library checks. Signing/notarization are scripted, but [optional-secret release steps][release] do not prove a particular DMG was signed/notarized. No binary was downloaded.

[Updates][updates] require an installation action after automatic checks. The exact [AppUpdater source](https://github.com/mxcl/AppUpdater/blob/c274ab3f9a9770e183b7eaed6e82846b85cf8dc8/AppUpdater.swift) confirms same bundle/developer identity checks and rollback handling; Skyfall does not configure its optional attestation policy. This is source inspection, not a tested upgrade/rollback.

[CI][ci] declares an `xcode-27` runner, release build, serial Swift tests and script/name linting. Real-model and real-event tests are opt-in. No CI status, test pass count or live desktop reliability was verified.

## Benchmark interpretation

[Recorded results][bench] compare M4 Pro preview time to first proposed action with another machine and replayed delays/different clocks. Ten correct first actions among eleven cases are not ten completed desktop tasks. Whole-task benchmarks use [simulated apps][taskbench]; voice fixtures use synthetic voices/noise. Useful regression instruments, not proof of a speed winner or arbitrary-desktop success rate.

## Comparison and first experiment

| Choice | Fit | Boundary |
|---|---|---|
| Skyfall show-only | Study local perception/planning | Preview is not execution proof |
| Fixed shortcuts/app-native automation | Stable explicit workflows | Less flexible; no screen-language decision needed |
| Skyfall live | Supervised reversible experiments | Keep confirmations and sensitive apps out of scope |
| MCP bridge | Intentional agent UI observation | Reading already exports information to the client |

**Suggested, not performed:** On a compatible test Mac, select Only show me with a disposable TextEdit document and ask to type a harmless phrase. Expect a proposal and no inserted text. Keep voice/MCP off initially. Independently check permission behavior before supervised live work.

## Verification and limitations

Public metadata checked 2026-12-23: 1,572 stars, 96 forks, 34 open issues/PRs combined; last push 2026-12-23T16:29:58Z. This retrieval snapshot is not quality evidence. [Repository API](https://api.github.com/repos/PycKamil/skyfall), [release API](https://api.github.com/repos/PycKamil/skyfall/releases/latest). Reviewed HEAD is not the release tag. No upstream code/tests/installers/models were executed; performance, traffic, TCC, cancellation latency and end-to-end safety were not reproduced. The companion guide is an original illustrative policy model, not Skyfall running.

**Attribution:** Skyfall by Kamil Pyć / PycKamil; MIT repository code, separate dependencies/weights. Independent analysis and original visual explanation.

[cascade]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Cascade.swift
[session]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift
[agent]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/AgentTask.swift
[model]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Model.swift
[server]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Server.swift
[updates]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallApp/Updates.swift
[socket]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/AgentLink.swift
[limits]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/AgentLimits.swift
[policy]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/ActingPolicy.swift
[confirm]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift#L685-L687
[gates]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift#L3277-L3340
[safety]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Safety.swift
[steps]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/AgentSteps.swift
[opinion]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/SecondOpinion.swift
[capture]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Screen.swift
[privacy]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallCore/Privacy.swift
[entitlements]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/config/Skyfall.entitlements
[verify]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift#L3600-L3690
[post]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift#L3710-L3840
[undo]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/RealSession.swift#L1134-L1178
[cases]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/bench/second-opinion/cases.json
[readme]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/README.md
[history]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/LiveControl.swift#L54-L240
[timeline]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/StageLog.swift#L280-L322
[memory]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallSession/AgentMemory.swift
[downloads]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallOnboarding/DownloadManager.swift
[package]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Package.swift
[runtime]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/config/runtime.lock
[models]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/config/models.lock
[license]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/LICENSE
[notices]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/THIRD_PARTY_NOTICES.md
[resolved]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Package.resolved
[fetch]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/scripts/fetch_runtime.sh
[release]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/.github/workflows/release.yml
[ci]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/.github/workflows/ci.yml
[bench]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/bench/results/RESULTS.md
[taskbench]: https://github.com/PycKamil/skyfall/blob/660335cb9220cb9ad1d5fc0aaf26fb249a54098d/swift/Sources/SkyfallTaskBench/TaskBench.swift
