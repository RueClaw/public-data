# Orca (stablyai/orca)

**Repo:** https://github.com/stablyai/orca
**License:** MIT; retain notices; dependencies and external services have separate terms.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** 480409e5a8e24fee30dedb6ceacf846728cbb1ad; sampled docs, manifests, bot permissions, orchestration authority/recovery, pairing, environment recipes, plugin consent, cleanup and tests.
**Verification:** Static source review only. No upstream installation, builds, tests, accounts, devices, cloud provisioning or paid calls. The companion visual is an illustrative model, not a runtime recording.
**Stack:** Electron, TypeScript, React, SQLite-backed orchestration, native helpers/Rust, pnpm.
**What it is:** An agent IDE and bot control plane spanning worktrees, structured chats, terminals, external requests and local or remote execution.

## Verdict

⚠️ **Interesting — a substantial control plane, not an isolation boundary.** Orca now presents bots and external requests as a first-class entry point, with real dispatch ownership and recovery machinery behind the UI. It fits developers who need parallel-agent review and multiple execution hosts. Pilot it on a disposable repository before trusting unattended work: default permissions, connector reach, live-process uncertainty and provider billing remain operator responsibilities.

## Update Notes — 2026-12-23

The prior review was dated 2026-10-25 at **c6ce72d0c2efe5a6e7f44092e9a5011c4dd41fa7**. Its README led with side-by-side agents and parallel worktrees; the current README leads with bots requested from Slack, Linear and GitHub, structured orchestration, and multiple runtime placements. This is a verified positioning/documentation delta, not a claim that every feature first appeared after October. The current implementation sample below materially expands the earlier review's evidence. [Baseline README][old] · [Current README][readme]

GitHub's comparison reports the current revision ahead of the baseline, but its response supplied only 300 changed-file entries and a capped commit listing. That is **not** a complete architectural diff. Root LICENSE bytes are unchanged (MIT, copyright Lovecast Inc.). Root package.json still says **1.4.214**; it is not the release version. The latest public release retrieved on December 23 is **v1.4.321**, published 2026-12-23T11:59:45Z, whose annotated tag resolves to **c1a350d99a4b432f682ab13b661423512e06d585**, not the reviewed branch SHA. The previous review recorded v1.4.240. No binary was assessed. [Comparison][compare] · [Manifest][package] · [License][license] · [Release][release]

## Key Findings

1. **Worktrees separate changes, not authority.** Bots and workers use the host's accounts and agent permissions. Default native-chat and global agent permissions are Full access in this snapshot. Set approval behavior deliberately before admitting outside requests; a branch is not a filesystem, network or credential sandbox. [Defaults][defaults] · [Bot security][security]
2. **A durable Task is not a live-process guarantee.** Dispatch records attach to a particular session/process identity and distinguish created from externally reused terminals. Lost connectivity, settled work and confirmed process exit are different states. Inspect the current Dispatch before retrying or destroying resources. [Authority][authority] · [Recovery][recovery] · [Orchestration][orchestration]
3. **Remote placement moves ownership, not just the window.** A Remote Orca Server owns repositories, credentials and running agents; the client supplies UI. Cloud VM recipes invoke operator-supplied lifecycle steps with operator-owned provider billing. Neither topology supplies a universal model-and-host spending ceiling. [Run modes][modes] · [Recipe driver][recipe]
4. **The external-request surface is consequential.** Bot docs distinguish allowed askers from event automations and webhooks. Cloud handles Slack/GitHub/Linear delivery and some retained context; the model provider receives what its agent reads. Mobile pairing and plugin APIs have explicit gates, but these are not an end-to-end security certification. [Bot security][security] · [Pairing][pairing] · [Plugin API][plugins]

## What It Is

Orca combines an editor-like review experience with agent launch, worktree management, terminals, structured chat, browser/desktop tooling, bots and schedules. A concrete use is an issue asking for a checkout fix: admit the request, select the runtime and repository, start a worker in a new worktree, collect its report and diff, then let a person decide what to merge. A bot's assertion that tests passed is evidence to inspect, not proof supplied by this review. [README][readme] · [Orchestration][orchestration]

Bot automation launch code separates starting a conversation, sending to an existing chat/session, recording on whose behalf it acts, watching a turn and delivering its result. That is more substantive than a timer that types into a terminal, but a recorded run does not prove successful external delivery. [Automation launch][automation]

## Architecture

| Layer | Responsibility and boundary |
|---|---|
| Renderer / clients | React desktop UI, review and input; remote clients do not become the process owner. |
| Electron main / runtime RPC | Privileged workspace, agent, browser, plugin and integration services. |
| Orchestration store | Run namespace, Task, attempt-specific Dispatch, inbox messages and decision gates. A Run is not itself a scheduler. |
| Execution host | Local desktop, SSH target, paired Orca server, or recipe-backed environment; actual files, tools and agent accounts live here. |
| External services | Model providers; optional Orca Cloud connectors/relay; operator-selected cloud provider and networking services. |

The authority attachment code uses a write transaction, checks active dispatch state and process incarnation, records host scope, and differentiates owned from external terminal resources. Legacy missing-terminal recovery reconciles task/dispatch state and revokes the old capability; that is durable bookkeeping, not a promise that all old processes were killed. Remote stop settlement separately interprets stop receipts and helper outcomes. [Authority][authority] · [Recovery][recovery] · [Stop settlement][stop]

### Worked failure: the worker vanishes from view

A worker is editing a checkout branch when the connection drops. Its task history and files may persist while its process is live, stopped, or unverifiable. The documented recovery path is to inspect worker state and re-establish host inventory before another attempt. A lost stop response is not permission to infer termination. Abandoning an assignment fences ownership without proving a kill; retrying too early can duplicate work or spending. Likewise, session reconstruction is not a VM memory snapshot or backup. [Orchestration lifecycle][orchestration]

The orchestration guide marks the feature experimental and requires a running Orca runtime; it says the experimental panel/switch is temporarily unavailable. Legacy run/run-stop commands return recovery guidance without effects. Use the version-matched CLI contract rather than assuming every README workflow is available as a stable UI. [Orchestration][orchestration]

## Authority, Privacy and Operations

**Bots:** The docs say allowed askers can start, steer, approve and stop work using the owner's access. Event rules and webhooks have separate admission semantics; removing an asker does not disable them. The docs explicitly label some protections as runtime enforcement and others as instructions to a model. Full access removes normal approval pauses. Current permission-sync code can propagate an owner's bot/default choice to eligible existing Home chats and group seats, so the docs' broad statement that existing conversations keep their permission is not the whole story: inspect each active session after changing settings. [Security][security] · [Permission sync][permission]

**Data flow:** The documented connector route goes through Orca Cloud, with undelivered requests held up to a day and webhook bodies up to seven days; those are author-stated policies, not independently observed retention. Agent-read content can reach its model provider. Google integrations follow a different direct-host route. Do not assume local worktrees make external requests, telemetry, captures or relay traffic local-only. [Security][security]

**Remote/mobile:** Remote-server docs label the feature beta and recommend a private network path, per-client revocation, and treating access links as sensitive. Sampled RPC methods reserve offer/list/revoke administration to pairing-admin; relay installation authorization derives from connection metadata and rejects a stale relay-host context. This verifies an intended authorization boundary, not deployed service behavior or all transport paths. [Remote servers][remote] · [Pairing][pairing] · [Relay authorization][relay]

**Plugins and desktop/browser control:** Treat optional plugins and agent-driven computer/browser commands as additional authority, not cosmetic extensions. The plugin host API declares surface/capability metadata and strict schemas; the sampled native consent UI defaults to Cancel and returns unavailable if no visible window can ask. These specific gates do not imply that every installed plugin is sandboxed or every action always prompts. [Plugin API][plugins] · [Consent][consent] · [README][readme]

**Cloud and spending:** The shell recipe driver exposes create/suspend/resume/destroy, reports no memory pause, and declares null maximum-session and idle-stop capabilities. It attempts cleanup when creation returns a rejected result but a VM exists; cleanup itself can fail or be disabled. Recipe timeouts are not provider billing caps. Independently bound model usage, host lifetime and cloud resources; verify provider inventory after failure. [Recipe driver][recipe]

**Deletion and backup:** Worktree-removal preflight checks dirty state, submodule work and at-risk files, and includes explicit force/discard paths. Such guards are useful, not a backup guarantee. Keep committed/pushed work and independent backups of untracked files and session data before destructive cleanup. A disposable VM's destroy action may remove the only copy. [Removal preflight][removal] · [Recipe driver][recipe]

## Local vs Remote vs Cloud

| Choice | What stays alive / where authority lives | Decision consequence |
|---|---|---|
| Local desktop | Agents and worktrees on the desktop; independent agent accounts still required. | Smallest placement complexity; laptop availability matters. |
| SSH target | Files and processes on the target; laptop Orca manages the connection. | Reconnect to inspect remote state; don't equate network loss with exit. |
| Remote Orca Server | Server-owned state and processes; desktop/browser/mobile clients reconnect. | Useful for an always-on host; provision accounts there and restrict pairing/network access. |
| Recipe-backed VM | Provider environment created by repository lifecycle scripts. | Isolation depends on the actual VM/container recipe; persistence and destruction must be tested separately. |

Evidence: [Run modes][modes], [Remote servers][remote], [Recipe driver][recipe]. Plain Git worktrees plus agent CLIs and a terminal multiplexer remain a simpler alternative when bot ingress and multi-host coordination are unnecessary. That trades away the integrated review, state and routing surfaces rather than reproducing them for free.

## Evidence, Tests and Limits

Inspected the pinned public snapshot and baseline README/LICENSE, manifest, documented run modes and security model, selected implementations linked below, a worker-recovery regression test and dependency-security CI definition. Source tests cover concrete recovery cases; package scripts declare broader build, typecheck, native and reliability checks. **No upstream test was run and no CI green status is claimed.** No performance, OS parity, signing/update chain, live permission prompt, reconnect, cleanup, backup restore or third-party retention was validated. This is a bounded architecture review, not an exhaustive audit. [Recovery test][test] · [CI][ci] · [Manifest][package]

Public metadata retrieved December 23: 207,379 stars, 13,467 forks and 15,208 open issues/PRs. These are mutable discovery signals, not evidence of correctness. [Repository API][metadata]

**Companion visual:** native runtime-placement and lost-connection controls update an illustrative dispatch map, ownership readout and recovery path. It contains no measured timings or live Orca connection. Guide checks passed 16 combinations of standalone/sanitized, desktop/phone, scripts on/off and normal/reduced motion. Actual before/after screenshots were inspected; keyboard activation, focus, four visible findings, fragment targets and horizontal overflow were checked. Visible-text contrast passed across six standalone themes after a presentation fix. The library checks passed 19 web, 26 agent and 3 guide-audit tests; these test the publication tooling, not Orca. All 22 pinned source links resolved anonymously. Download the HTML for standalone use; a GitHub HTML blob is source, not a hosted application.

## First Experiment

On a disposable local repository, with an approval-capable agent and no external connectors, request one tiny change in a new worktree. Inspect the diff, task/dispatch identity, permission mode and process inventory. Then test an ordinary client reconnect and confirm whether it returned to the same host/session before retrying. Keep an independent terminal and backup. This is a suggested bounded operator test, **not an experiment performed for this review**.

## License and Reuse

Root MIT terms retain Lovecast Inc.'s copyright and permission notice. Third-party dependencies, media, model accounts, plugins and services retain separate terms. This review extracts no upstream code. [LICENSE][license]

## Source Evidence

All implementation links below are pinned to the reviewed commit; release/metadata links are separately identified.

[old]: https://github.com/stablyai/orca/blob/c6ce72d0c2efe5a6e7f44092e9a5011c4dd41fa7/README.md
[compare]: https://github.com/stablyai/orca/compare/c6ce72d0c2efe5a6e7f44092e9a5011c4dd41fa7...480409e5a8e24fee30dedb6ceacf846728cbb1ad
[release]: https://github.com/stablyai/orca/releases/tag/v1.4.321
[metadata]: https://api.github.com/repos/stablyai/orca
[readme]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/README.md
[package]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/package.json
[license]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/LICENSE
[security]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/docs/site/content/docs/bots/security.mdx
[defaults]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/shared/settings/default-native-chat-settings.ts
[permission]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/bots/bot-home-permission-sync.ts
[orchestration]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/docs/site/content/docs/cli/orchestration.mdx
[modes]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/docs/site/content/docs/ways-to-run.mdx
[remote]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/docs/site/content/docs/remote-servers.mdx
[authority]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-authority.ts
[recovery]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.ts
[stop]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/orchestration/federation/remote-owned/remote-stop-proof-settlement.ts
[recipe]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/environment-providers/shell-recipe-driver.ts
[removal]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/git/worktrees/removal/worktree-removal-preflight.ts
[pairing]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/rpc/methods/pairing/pairing.ts
[relay]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/mobile-cloud-relay/pairing/relay-pairing-authorization.ts
[plugins]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/shared/plugins/workers/plugin-host-api.ts
[consent]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/plugins/consent/plugin-action-confirmation.ts
[automation]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/automations/bot-automation-launch.ts
[test]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/orchestration/db/worker-dispatch/worker-terminal-recovery.test.ts
[ci]: https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/.github/workflows/dependency-security.yml

---

**Attribution:** stablyai/orca; root MIT © 2026 Lovecast Inc. Independent analysis of public source only.
