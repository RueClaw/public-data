# Freefall (walidboulanouar/freefall)

**Repo:** [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) · [Interactive guide source](freefall.html)\
**Reviewed:** 2026-12-27 UTC · **Revision:** [9c899c04a16f013cac4e5ec325580dcf4c4253e4](https://github.com/walidboulanouar/freefall/tree/9c899c04a16f013cac4e5ec325580dcf4c4253e4), main, committed December 27.\
**License:** [MIT](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/LICENSE) for the application. Keep the copyright and permission notices with substantial copies. Check optional speech and vision model terms separately.\
**Stack:** Python 3.11+, asyncio, WebSockets, MCP, SQLite; Swift/SwiftUI on Mac; Rust preview clients on Windows and Linux.\
**Verification:** Static comparison of the planner, server, Live, configuration, storage, selected native client paths, tests and CI. No installation, build, upstream tests, binaries, models, accounts, provider requests or desktop interaction.

## Verdict

⚠️ **Interesting for supervised use, not unattended control.** Freefall lets someone working hands-free ask about a window, point to a control or operate it. Its best design decision is treating a missing answer as uncertainty rather than permission to try again. The human still needs to know which services can observe the task and how to check its outcome.

## Update Notes

Checked **2026-12-27** against the **2026-12-16** review of [b015caacb838178b6cb7855e0b2e413e052725a5](https://github.com/walidboulanouar/freefall/tree/b015caacb838178b6cb7855e0b2e413e052725a5), then tracking v0.2.0 (tag target `e92774592e0f7502c630040acdf3fe2df6da1872`). [58 commits to 9c899c04a16f013cac4e5ec325580dcf4c4253e4](https://github.com/walidboulanouar/freefall/compare/b015caacb838178b6cb7855e0b2e413e052725a5...9c899c04a16f013cac4e5ec325580dcf4c4253e4) retain the desktop/client split and MIT license. Changes include app-owned brain sessions, recipient consent in the previews, a narrower working-directory configuration policy and explicit handling of lost replies. The [manifest](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/pyproject.toml) adds a Windows-specific pywin32 pin; [CI](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/.github/workflows/ci.yml) still spans Python, Swift and Rust.

**Do not equate this source with a download.** The [README banner](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/README.md#L44) says v0.3.0. Main declares **0.3.1**. The latest [release v0.3.2](https://github.com/walidboulanouar/freefall/releases/tag/v0.3.2), published December 26, resolves to [23c2f77a6c980ef8a0a006e224c8325723bce5bb](https://github.com/walidboulanouar/freefall/tree/23c2f77a6c980ef8a0a006e224c8325723bce5bb). Git history diverges: one commit unique to the tag, 28 unique to main. In particular, do not infer the latest main-branch access changes from the release number.

## What it is

The native client observes a desktop and sends frames and app context to a Python process called the brain. A planner proposes commands; the brain evaluates individual actions and the client executes or refuses them. That division lets the same planner work with several operating systems, but the clients do not have interchangeable capabilities. This review covers walidboulanouar’s project, not [colonelpanic8’s separate Freefall](freefall-colonelpanic8.md).

## Architecture and key features

### Observation, consent and action are separate decisions

[Mac modes](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/README.md#L353-L358) describe what happens to input. They do not specify the recipients of a frame.

| Mode | What the person should expect |
|---|---|
| Dry-run | Plans and previews without posting input. With real capture and a hosted planner the screen may already have left the machine. The scripted first-run demo is a different case. |
| Guide | Points or draws. The [executor](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/app/Sources/FreefallClient/Executor.swift) refuses acting commands; the person operates the control. |
| Background | Mac app default. Accessibility first, then app-directed events. An idle pointer does not mean nothing happened. |
| Drive | Separate opt-in for actual pointer and keyboard control. Physical takeover interrupts work; do not generalize that behavior to Background. |

The [gate](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/safety/gate.py#L1-L30) combines hard refusals, rules requiring confirmation and risk assessment, with a heuristic fallback when the decider is unavailable. A recognized Send can require approval even with a low risk score. Classification still depends on context; these rules are not proof that every consequential action is recognized.

**Local access changed.** The prior blanket warning about an unauthenticated brain is stale. The [Mac launcher](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/app/Sources/FreefallClient/BrainProcess.swift) tracks its own child. The [server](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/server/__init__.py) restricts an owner-configured brain to its app and requires a token on the control channel. A manually started brain without an owner has a different local-client policy: other local clients can connect but are limited to stricter settings. Keep the service local and distinguish how it was started. This is a source distinction, not a runtime assurance.

### Follow the recipients, not the planner label

[Mac disclosure](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/app/Sources/FreefallCore/Disclosure.swift) and the [provider-switch test](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/app/Tests/FreefallAppTests/ProviderSwitchConsentTests.swift) distinguish changing companies from merely changing a model. The [Rust consent flow](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/clients/core/src/consent.rs) remembers accepted recipients and asks about new ones before the first real frame. This is permission to share data, not approval to perform a particular command.

| Route | What to check before use |
|---|---|
| Planner | The [data-flow documentation](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/README.md#L560-L577) includes the task, image, accessibility text and relevant app notes. Private mode restricts the captured app, not the destination. |
| Speech recognition | Check the effective STT choice and available provider keys. Local transcription keeps that audio step local, but the transcript can still reach a hosted planner. |
| Safety decider | A separate service may see the proposed action and a frame. [Python defaults](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/config.py) include OpenAI speech and decision models; app choices and overrides matter. |
| Live | A [separate realtime session](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/server/session.py) can send audio and repeated frames to a Live provider, Gemini by default in configuration. Check any separate grounding service too. A local planner alone proves none of these routes local. |

### Worked failure: did the message send?

Suppose a person approves Send and immediately presses Stop. If Stop reaches the [dispatch check](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/server/dispatch.py) while approval is pending, the line can be skipped ([regression case](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/tests/test_stop_before_send.py)). Once dispatched, cancellation can stop subsequent work and [cancel Live tools](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/live/agent.py), not recall a message. If the connection drops, the [loop](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/brain/loop.py#L3238-L3246) counts the action as potentially sent. The [no-resend tests](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/tests/test_unacknowledged_never_resends.py) explicitly distinguish this from a refusal.

Even an OK reply has limits. The [Mac executor](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/app/Sources/FreefallClient/Executor.swift) can poll a text field to compare its resulting value after an Accessibility write. An accepted button press is weaker evidence: it says nothing about mail delivery. Inspect Sent or the destination’s history before considering another attempt.

## Operating limits and local state

- **Time is not money.** [Configuration](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/config.py) defaults to six turns (ten for Drive), 120 seconds and 600 planner output tokens per call. [Ordinary tasks](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/server/session.py) have a deadline. The continuous Live path has its own waits and [usage estimate](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/live/agent.py); I found no equivalent whole-session deadline there. [Request accounting](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/activity.py) distinguishes reported cost from unknown or plan billing. Neither an estimate nor a turn limit enforces a combined spend ceiling across speech, planning, checks and Live.
- **Session end is not deletion.** [Server tasks](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/server/session.py) use an in-memory [store](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/tasks/__init__.py); the [CLI](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/cli.py#L1095-L1104) opens SQLite on disk. Server session logging defaults off, but [JSONL logs](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/telemetry.py) when enabled can retain requests, model responses and target names despite typed-text scrubbing and omission of frame images. [Data-folder inspection](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/datadir.py) inventories stores; it does not clean them. I did not establish automatic expiry for disk history. Decide which logs and app notes to retain before real use.
- **Preserve configuration separately.** The [loader](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/src/freefall/config.py) layers defaults, user settings, permitted working-folder values, environment and command-line overrides. The [working-folder test](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/tests/test_cwd_config_limits_3204.py) covers keeping dry-run and limits under user control. Back up user settings and merge selected changes rather than replacing the file with an example or deleting the whole data directory to clear history. No upgrade or migration was tested.

## Comparison and deployment fit

Prefer a fixed shortcut or native dictation for repeatable text entry: neither needs a general planner to interpret every window. Freefall becomes more useful when a changing layout requires visual guidance. Start with a non-sensitive fixture and Guide; verify recipients before providing a real frame.

The documented Mac distribution targets Apple silicon and macOS 14+. Treat Windows and Linux as previews. The [shared headless runner](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/clients/core/src/runner.rs#L80-L89) refuses Drive without the app consent flow. [Linux notes](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/clients/README.md) distinguish X11 fixtures from contributor-reported Wayland capture; Private there depends on the user’s portal window selection, not proof of process ownership. Do not assume full desktop parity.

## Evidence and limits

[GitHub metadata](https://api.github.com/repos/walidboulanouar/freefall) on December 27 showed 45,280 stars, 7,464 forks, 2,549 open items including pull requests and a December 27 push. [CI run 52100379312](https://github.com/walidboulanouar/freefall/actions/runs/52100379312) reported success for the pinned SHA. The [workflow](https://github.com/walidboulanouar/freefall/blob/9c899c04a16f013cac4e5ec325580dcf4c4253e4/.github/workflows/ci.yml) includes pytest, Cargo and Swift testing. Neither those results nor popularity independently validate permissions, desktop behavior, billing, provider routing or packaged releases. This was a targeted source review, not a comprehensive audit.

**Attribution:** walidboulanouar/freefall · © 2026 Freefall contributors · MIT.
