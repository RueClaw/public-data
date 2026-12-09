# Multica (multica-ai/multica)

**Repo:** <https://github.com/multica-ai/multica>
**License:** Multica License (Apache-2.0 plus additional conditions); separate interim EE terms. Source-available, not standard Apache-2.0.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** `54624f53617811b09e160ef6bfff1c1c306da91e` (main; committed 2026-12-08 UTC). Latest stable release observed: v0.14.2, `f496e547c504969b17d565783910449a5c1535f5`, published 2026-12-08 10:30:34 UTC.
**Scope:** Targeted repository-wide static review: manifests, licenses, server authorization/secrets/realtime, daemon configuration/recovery/provider adapters, collaboration service, self-hosting docs, tests and workflows. Not an exhaustive audit of every changed file.
**Verification:** Anonymous public source/metadata retrieval, actual Git history/diffs, static implementation and test inspection; no source execution, dependency installation, fresh audit, account creation, provider calls or deployment probes.
**Stack:** Go 1.26.9, Chi, PostgreSQL/pgvector, Redis, Next.js 16/React 19, TypeScript/pnpm/Turbo, Electron, Expo/React Native, Yjs/Hocuspocus.

## Verdict

⚠️ **Interesting: a credible team control plane, but pilot only behind an external execution boundary.** Multica has substantially improved collaboration, authorization and recovery since May. The earlier “deploy candidate” label understated the default authority of its unattended agents: runs can use the daemon user’s files, credentials and network, and the default absolute runtime cap has been removed. This is a conditional pilot recommendation, not evidence that the product has become uniformly less secure. [3–8]

## Update Notes — 2026-12-09

Previous review: **2026-05-23**, `fd0fe1d08a18784462fc1ceb363adfbb31601878` (then compared with April `287a9eb`). Current main: **`54624f53617811b09e160ef6bfff1c1c306da91e`**. Git history contains **3,924 commits** after that May ref; current main is **15 commits ahead of v0.14.2**. Actual tree diff and targeted path histories were inspected, not inferred from release marketing. [1–2]

Material changes:

- Shared document/issue editing now has a separate Yjs/Hocuspocus collaboration service; channels, Git-host integration, runtime/provider handling and desktop UX have broadened. Main adds editor/undo/search/menu changes and Antigravity missing-session recovery beyond the stable tag. [1–3, 9]
- Authorization and recoverability have improved: human-only agent environment management, secret sealing support, membership revocation handling, durable terminal reports and provider-specific resume fixes. These are implementation findings, not a penetration-test result. [5–7, 9]
- Execution defaults deserve more caution: Linux Codex moved away from its former write sandbox to full access; default agent timeout moved from two hours to **no absolute cap**, while default general inactivity watchdog moved from 30 minutes to two hours. [4, 8]
- License wording now explicitly restricts even free third-party hosting; new EE directories have separate interim terms permitting free use under the incorporated restrictions. Self-host telemetry is default-on, separately controlled from PostHog. [10–11]
- The old **34 moderate / 16 high** dependency-audit counts and May test results are historical, not current verification. Dependency manifests/lockfile changed materially; no new advisory total was computed. [12]
- The canonical Markdown is updated in place. No HTML companion existed at the checked baseline; this refresh adds `multica.html` under the same slug and updates only its existing README row.

## What It Is

A shared work-management layer for teams using multiple coding agents. Issues, projects, chats, skills, squads and scheduled/webhook autopilots connect assignments to runtime execution and review. The Go control plane owns workspace state and authorization; a daemon launches provider tools on a machine the operator controls. Web, desktop and source-build iOS clients expose the shared state. Multica drives separately installed/authenticated agent tools rather than supplying their model entitlement. [3]

This distinction is its useful design: the agent is an assignable worker with a run history, not merely a chat model selector. It is not itself an OS security boundary or a substitute for repository branch protection.

## Architecture and Features

| Layer | Current evidence and operational implication |
|---|---|
| Management | Go/Chi API, PostgreSQL durable state, migrations, workspace/project authorization, task lifecycle and scheduler |
| Runtime | Daemon/provider adapters, isolated work directories, runtime profiles, task claiming, streaming and steering; isolation of working state is not filesystem confinement |
| Clients | Shared core/UI/views packages, Next.js web, Electron desktop, Expo mobile; the README says iOS is source-build, not App Store distribution |
| Collaboration | `apps/collab` uses Hocuspocus/Yjs plus the shared editor codec; graceful shutdown attempts to store open documents with a 15-second outer deadline |
| Operations | Redis realtime paths, Docker Compose/Helm documentation, migrations, optional read-replica paths and separate secret-key infrastructure |

The original strengths—agents as teammates, squads/autopilots, multiple clients and the management/runtime split—still hold. Live document editing is a meaningful additional shared-state service, not just a new button. Operational surface and integration burden have grown accordingly. [3, 9, 12]

## Security, Privacy and Tool Authority

### Stronger API controls do not sandbox a coding agent

Static inspection confirms agent environment endpoints reject agent actors, then require the human agent owner or workspace owner/admin; regression tests cover rejection and audit attribution. Auth middleware handles JWT/PAT and cookie-CSRF paths, and task-token workspace checks have dedicated tests. HTTP CORS and WebSocket origins share a configured allowlist; membership-revocation handling checks current authority and fails closed on lookup failure. This supports the prior tenant-hardening assessment, but does not establish that every endpoint is correct. [5–6]

The important counterweight is deliberate execution authority: Claude Code is launched with `--permission-mode bypassPermissions`; Codex defaults to `danger-full-access`. Windows native Codex sandboxing is a documented explicit opt-in exception. The security guide says to treat runs as unsandboxed and place the boundary around the daemon. Linux’s previous restricted-write setup was deliberately removed in commit `98766cc06`. Per-run directories, scoped API tokens and prompt warnings cannot stop a process using unrelated credentials readable by its OS user. [4]

The README’s “nothing ships without a human saying so” is a workflow claim, **not proof of a mandatory technical approval on every shell command, network request or Git push**. Use restricted service identities, an appropriately isolated container/VM and branch protections; do not give an unattended daemon an ordinary privileged developer home.

### Secrets: improved capability, conditional encryption

Agent environment/argument/MCP settings support sealed storage tied to workspace and field context, key rotation and rollback-safe placeholders. However, `MULTICA_DATA_KEY_KMS_KEY_ID` being unset leaves this encryption unconfigured; a nil codec writes plaintext, and a compatibility plaintext-write mode also exists. “Supports encrypted secrets” must not be read as “all self-hosted secrets are encrypted by default.” Backups, key recovery and exact configured write mode need operator validation. [7]

Webhook payloads now receive an explicit untrusted-data label with tests. This is worthwhile prompt hygiene, not an enforceable boundary against prompt injection when the agent already holds broad tool authority. [13]

### Privacy: local runtime is not zero egress

Local execution does not imply that code or output never leaves the machine: provider calls, enabled integrations, workspace logs and server storage remain separate data paths. The README’s “Code never leaves it” wording is too broad to adopt as a verified privacy guarantee. [3–4]

Self-host telemetry sends daily deployment aggregates by default. The inspected schema includes version, bucketed deployment/member activity, aggregate run counts, timestamp and a persistent **instance ID**; it does not contain prompt/output fields. Thus “anonymous” is the project’s characterization, not an absence of all identifiers. Set `DO_NOT_TRACK=1` or `true` to disable this subsystem; `ANALYTICS_DISABLED` governs a separate PostHog integration. Collector-side retention and provider data policies were not verified. [11]

## Resource Budgets, Persistence and Recovery

- **Resource control:** daemon defaults remain 20 concurrent tasks, but `DefaultAgentTimeout` is now zero (no wall-clock ceiling). The general idle watchdog is two hours; provider-specific watchdogs exist. Ongoing activity can keep a run alive, so inactivity detection and usage reporting are not a hard spend budget. Set an explicit `MULTICA_AGENT_TIMEOUT`, lower concurrency for the host, and use provider/OS quotas; no universal monetary cap was established in the reviewed paths. [8]
- **Durable completion:** the file-backed terminal-report outbox persists callbacks without auth tokens, namespaces by server/profile/daemon, hashes task IDs, replays with four workers and 5-second-to-5-minute backoff, and quarantines repeated permanent rejections rather than silently discarding them. Payloads can contain sensitive agent output; Unix owner-only modes are not a Windows ACL guarantee. This is meaningful delivery recovery, not exactly-once execution or a full machine-backup solution. [9]
- **Session recovery:** current main specifically detects an Antigravity refusal for the exact resumed conversation, clears the rejected session and enables a fresh-session retry. Tests cover the provider and daemon path; cancellations/timeouts are not classified as a missing session. This fix is **after v0.14.2**, so do not attribute it to that release. [2, 9]
- **Retention:** configuration now includes 14-day completed-task and Codex-session retention defaults alongside other GC windows. Local workdirs, database state, attachments and encryption keys need an explicit retention/restore plan; no disaster-recovery exercise was performed. [8]

## License and Reuse

The root **Multica License** combines unmodified Apache-2.0 text with additional conditions; neither part grants rights alone. Internal use within one organization is allowed without a commercial license, but hosted service to outsiders—even free hosting—and commercial embedding require one. UI branding and redistribution/notice conditions apply. This is source-available, not an OSI-style permissive Apache distribution. [10]

`server/ee/` and `packages/ee/` use separate **EE interim terms**: current versions allow use/modification/distribution without a fee or license key, incorporate the root hosted/embedded restrictions, and reserve different terms for future versions without withdrawing the compliant grant for already-received versions. Review both licenses and notices before a fork or hosted offering. No source code is extracted in this refresh. [10]

## Tests, CI and Performance Evidence

**This refresh is static-only.** No Go/JS tests, audit command, build, runtime probe, paid call or model download was run. May’s claimed Go test pass, cached 43-file/387-test frontend result, lint warnings, interrupted broad test run and audit counts remain historical observations from the previous review—not reproduced results.

Current CI definitions are materially stronger: sharded frontend tests, build/typecheck/lint, Go race builds/tests, OSS-tag build, migration checks, vulnerability checking and OS/provider lifecycle tests. Mobile has a separate workflow rather than inclusion in the root Turbo test command. The anonymous Actions API reported **CI success for exactly `54624f53617811b09e160ef6bfff1c1c306da91e`**, run [48106666772](https://github.com/multica-ai/multica/actions/runs/48106666772). This is a third-party observed result, not an independently reproduced pass or assurance that all optional jobs ran. [14]

The new manual UI performance workflow compares two refs with Playwright and explicitly describes one sample per ref as a report, not a verdict. Read-replica and build-cache changes are plausible optimizations; no throughput, latency, resource-usage or long-running reliability numbers are independently established here. Skill reuse/“compounding” effectiveness still lacks longitudinal evidence in this review. [15]

### Prior findings re-evaluated

| Previous finding | Current assessment |
|---|---|
| Broad product/control-plane architecture | Still supported; shared editing and richer integrations add value and complexity |
| Tenant scoping, attachment hardening and env redaction | Positive direction retained; new env permissions, membership handling and secret sealing inspected, but not a comprehensive tenant/attachment security audit |
| 34 moderate / 16 high dependency advisories | **Stale counts withdrawn as a current claim.** Lockfile/overrides changed; individual advisory closure is unverified, not assumed fixed |
| License caveat | Still material and more explicit; separate EE terms now matter |
| CI maturation | Supported by stronger definitions and exact-main successful CI metadata; no local rerun |
| Operational complexity and skill-value uncertainty | Remain; concurrency/no-cap defaults and default-on telemetry require explicit decisions |

## Comparison and Self-Hosting Fit

Choose Multica when a team needs one assignment/review surface across several agent tools and controlled runtimes. A lightweight local worktree manager is simpler for a single developer. A direct provider CLI avoids the extra control-plane operations but leaves shared coordination to other tools. A policy/approval-focused system targets a different requirement; Multica’s task board is not equivalent to execution-policy enforcement. These are category comparisons, not fresh competitive benchmarks.

For a pilot: pin a reviewed release/ref and images, isolate the daemon from unrelated secrets, restrict tokens/egress and Git permissions, set concurrency and absolute runtime limits, decide telemetry policy, verify secret encryption and key custody, and test backup/restore plus the exact provider versions. v0.14.2 and the reviewed main differ: choose deliberately rather than assuming latest-tag behavior includes main’s recovery fix.

## Evidence

All source links below are pinned to the reviewed main unless stated otherwise.

1. **History:** [compare/fd0fe1d08a18784462fc1ceb363adfbb31601878...54624f53617811b09e160ef6bfff1c1c306da91e](https://github.com/multica-ai/multica/compare/fd0fe1d08a18784462fc1ceb363adfbb31601878...54624f53617811b09e160ef6bfff1c1c306da91e).
2. **Release and post-tag changes:** [releases/tag/v0.14.2](https://github.com/multica-ai/multica/releases/tag/v0.14.2); [compare/v0.14.2...54624f53617811b09e160ef6bfff1c1c306da91e](https://github.com/multica-ai/multica/compare/v0.14.2...54624f53617811b09e160ef6bfff1c1c306da91e).
3. **Product and collaboration:** [README.md](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/README.md); [apps/collab/package.json](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/apps/collab/package.json); [apps/collab/src/index.ts](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/apps/collab/src/index.ts).
4. **Execution authority:** [apps/docs/content/docs/security-model.mdx](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/apps/docs/content/docs/security-model.mdx); [server/internal/daemon/execenv/codex_sandbox.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/daemon/execenv/codex_sandbox.go); [server/pkg/agent/claude.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/pkg/agent/claude.go).
5. **API permissions:** [server/internal/handler/agent_env.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/handler/agent_env.go); [server/internal/handler/agent_env_permission_test.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/handler/agent_env_permission_test.go); [server/internal/middleware/auth.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/middleware/auth.go); [server/internal/middleware/task_token_workspace_test.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/middleware/task_token_workspace_test.go).
6. **Realtime and origins:** [server/internal/realtime/membership.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/realtime/membership.go); [server/cmd/server/router.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/cmd/server/router.go).
7. **Secret storage:** [server/internal/agentsecret/codec.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/agentsecret/codec.go); [server/internal/agentsecret/load.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/agentsecret/load.go); [server/internal/datakey/load.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/datakey/load.go).
8. **Budgets and retention:** [server/internal/daemon/config.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/daemon/config.go).
9. **Recovery:** [server/internal/daemon/terminal_report_queue.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/daemon/terminal_report_queue.go); [server/pkg/agent/antigravity.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/pkg/agent/antigravity.go); [server/internal/daemon/antigravity_resume_unix_test.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/daemon/antigravity_resume_unix_test.go).
10. **License:** [LICENSE](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/LICENSE); [server/ee/LICENSE](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/ee/LICENSE); [packages/ee/LICENSE](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/packages/ee/LICENSE); [NOTICE](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/NOTICE).
11. **Telemetry:** [SELF_HOSTING.md](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/SELF_HOSTING.md); [server/internal/selfhosttelemetry/config.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/selfhosttelemetry/config.go); [server/internal/selfhosttelemetry/event.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/selfhosttelemetry/event.go); [server/internal/selfhosttelemetry/client.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/selfhosttelemetry/client.go).
12. **Dependencies:** [package.json](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/package.json); [pnpm-workspace.yaml](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/pnpm-workspace.yaml); [pnpm-lock.yaml](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/pnpm-lock.yaml); [server/go.mod](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/go.mod).
13. **Webhook prompt hygiene:** [server/internal/service/autopilot.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/service/autopilot.go); [server/internal/service/autopilot_test.go](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/server/internal/service/autopilot_test.go).
14. **CI:** [.github/workflows/ci.yml](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/.github/workflows/ci.yml); [.github/workflows/mobile-verify.yml](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/.github/workflows/mobile-verify.yml).
15. **Performance methodology:** [.github/workflows/ui-performance.yml](https://github.com/multica-ai/multica/blob/54624f53617811b09e160ef6bfff1c1c306da91e/.github/workflows/ui-performance.yml).

**Attribution:** multica-ai/multica; producer identified in its license as Index Labs (Hong Kong) Limited. Analysis only; Multica License and separate EE interim terms apply to upstream code.
