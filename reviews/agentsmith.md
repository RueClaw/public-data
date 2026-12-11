# Agent Smith (agent-grid/agentsmith)

**Repo:** https://github.com/agent-grid/agentsmith
**License:** MIT; preserve copyright and permission notices when reusing substantial code, plus applicable third-party notices.
**Reviewed:** 2026-12-11 (UTC)
**Revision:** `83f8495198400aa52ebabd173be3592b5d2750de`, main snapshot, committed 2026-12-11 04:59:47 UTC. Scope: README, documentation, manifests, CLI, server/agent/runner/provisioning/MCP/storage/upgrade implementations, representative tests, UI structure and CI configuration.
**Release:** Latest public release observed: v0.1.0, published 2026-12-09; annotated tag resolves to `762aaea0ef9f376ca57463beeecd0fe2a314bec2`. This review assesses the newer main snapshot, not that release binary.
**Verification:** Static source review only; no installation, source execution, tests, accounts, paid calls or deployment probes. Anonymous public GitHub metadata/source retrieval succeeded. Review artifact checks are separate from product tests.
**Stack:** Go (module language 1.26.0; toolchain 1.27.4), net/http, embedded HTML/CSS/JavaScript, modernc SQLite, gopsutil, x/crypto.
**What it is:** AgentGrid's self-hosted GitHub Actions runner fleet manager and dashboard—not a general autonomous-agent framework, agent marketplace or a similarly named AgentSmith product.

---

## Verdict

⚠️ **Interesting: a credible small-fleet control plane, not a hostile-code sandbox.** The implementation has unusually explicit trust boundaries, useful observability and real provisioning/recovery machinery. Consider a limited pilot for trusted private-repository CI on dedicated machines; do not treat its warm persistent runners, role labels, read-only MCP or machine revocation as workload isolation or a kill switch. Early release maturity and unverified live upgrade/drain behavior prevent an unconditional deployment recommendation.

## What It Is

One binary supplies a central server, outbound machine agents and runner-management commands. GitHub's own Actions runner still accepts and executes jobs; Agent Smith does not replace GitHub's scheduler. It adds machine health, job attribution, queue/capacity analytics, provisioning and a read-only MCP view for AI assistants. This distinction matters: “agent” usually means a host monitoring/supervision daemon here, not an LLM executing arbitrary tools. [E1–E3]

The intended operator has a small heterogeneous fleet, trusted workloads and a reason to retain warm toolchains/caches. The README explicitly calls the product v0/early. Its “$0 CI” story includes existing hardware and cloud credits; it is not a claim of zero total operating cost. [E1, E15]

## Stack

| Layer | Technology / responsibility |
|---|---|
| CLI and control plane | Go; server, agent, runner, service, upgrade and MCP commands |
| HTTP and UI | net/http JSON API; embedded local web assets |
| State | pure-Go SQLite, WAL, transactional migrations; files for agent config/order records |
| Host telemetry | gopsutil plus platform-specific process/service discovery |
| Identity | bcrypt admin password, hashed session/join/machine/MCP credentials; GitHub App or PAT connection |
| Execution | GitHub Actions runner processes on the host, launchd/systemd integration; Windows watch-only preview |

Manifest versions and dependency notices are inspectable; their existence does not establish dependency safety. [E2, E16]

## Key Features

### Fleet visibility without entering the job path

The agent samples roughly every ten seconds; the server polls GitHub, ordinarily with a sixty-second interval, then attributes jobs by runner identity/scope. Observed runners are distinguished from managed runners. Existing external runners should remain observe-only; managed ones are supervised and can be drained. Queue, capacity and routing explanations are useful operational views, not GitHub scheduling guarantees. Attribution can remain unknown and polling can lag. [E3, E4]

### Real provisioning, constrained authority

“Run this repo on my fleet” is implemented, not just a UI mock: server-side eligibility and minting produce bounded orders delivered in heartbeat replies; the agent executes them serially. A root-owned local repo/owner-and-role allowlist gates remote provisioning, checked again at execution. Orders cap runner counts (8 per order; 16 managed), with server request limits of 10 per repo/hour and 30 dashboard-wide/hour, and a one-hour order TTL. These are provisioning limits, not a runtime CPU, memory, disk or financial budget. [E5]

Public repositories and private repositories allowing fork-PR workflows are refused by the fleet provisioning mint path. Subsequent exposure checks are hourly and report unsafe/unknown state; they **do not automatically stop existing runners**. Labels select compatible runners, not permission boundaries. An operator still needs GitHub repository/workflow controls and independent host isolation. [E1, E6]

### Read-only MCP is an actual API boundary

The MCP handler accepts only separate hashed, expiring, revocable read-scope tokens; admin cookies and machine credentials do not substitute. Browser-origin requests and query-string tokens are refused. There is no available operate scope. Tool-call limits include 60/minute per token, burst 20, four in flight per token and sixteen globally. Read-only means no fleet mutation, not no disclosure: repo/workflow/job names, machine display names and operational history can reach the AI client and its model provider. Cleaned text is still untrusted data, not instructions. [E7]

## Architecture

The server owns the database, GitHub polling, admin UI and control decisions. Agents open outbound connections only; GitHub runners separately poll GitHub for work. The agent observes processes, keeps managed listeners running and relays samples/status. Current heartbeat responses also carry drain/provisioning instructions—older simplified “heartbeats only” descriptions should not be mistaken for an entirely passive control plane. [E3–E5]

Code is organized into small Go packages for API types, runner lifecycle, storage, analytics, GitHub access, MCP and upgrades. Dedicated admission/routing helpers and tests are positive maintainability signals. Documentation openly records gaps between the specification and code, but parts of the architecture guide lag newer GitHub App and provisioning behavior; implementation wins when they differ. [E3, E5, E9]

## Permissions, Isolation and External Effects

- **No job sandbox.** A workflow runs as the runner OS user. Managed runners and the machine agent share that account: a malicious job can rewrite agent config/order records, steal the machine credential and tamper with sibling runners/caches or later jobs. File mode 0600 does not protect against another process under the same user. Separate OS accounts per repository reduce cross-repo exposure; separate disposable VMs provide a stronger boundary. [E3, E5, E8]
- **Control plane separation is essential.** Never run CI as the dashboard account, nor let jobs write its binary, service definitions or database. The local root-owned provisioning allowlist is stronger than agent-reported capability data, which can be forged by a compromised job account. [E5, E8]
- **Side effects are substantial.** Installation can create accounts and persistent services; provisioning downloads/extracts runner binaries, invokes runner configuration, registers runners with GitHub and starts processes. Drain/removal can stop idle managed listeners/remove registrations; upgrades replace binaries and restart the agent service. Read-only MCP does not make those admin/CLI operations read-only. [E4, E5, E12]
- **Revocation is not shutdown.** A revoked agent stops sending heartbeats after rejection but continues sampling and supervising runners. GitHub runner credentials/job execution are separate; revoke or stop runners explicitly when containment is required. [E4]

## Secrets, Privacy, Network and Authentication

Loopback is the default server bind. Non-loopback plain HTTP requires an explicit opt-in intended for an encrypted overlay; otherwise use TLS. Agents verify HTTPS certificates. This is an operator-approved transport exception, not automatic proof that an arbitrary network is encrypted. The service is intended for a private network, not unrestricted Internet exposure. [E8]

The UI has one admin account, bcrypt password hashing, session cookies, write-origin and JSON content-type checks, host validation, login throttling and security headers. This is not a multi-tenant RBAC system. Middleware deliberately excludes request bodies, query strings and headers from ordinary request logs. Public installer/download endpoints are unauthenticated. [E8]

Long-lived GitHub PATs and App access/refresh credentials are stored in the server database, **not encrypted by an application-level vault**. Filesystem permissions protect them at rest; backups inherit their sensitivity. Join/machine/session/MCP tokens are hashed server-side, but the usable machine token resides on its host. Registration tokens are held in memory and passed to runner configuration through an environment variable; that avoids argv/log exposure, not same-account compromise. [E3, E5, E9]

The default GitHub connection uses AgentGrid's shared GitHub App; bring-your-own app/PAT paths exist. The shared app's owner can act within installation permissions, so select only required repositories or own the app registration. Read polling and administration-write runner provisioning should remain distinct least-privilege credentials. Network dependencies include GitHub APIs, runner/releases distribution and optionally an overlay service; the browser CSP also permits GitHub avatar images. No claim of fully offline operation is appropriate. [E8, E9]

The telemetry model excludes job logs, raw process arguments and raw runner paths from heartbeat payloads; it still exposes host facts and operational metadata to the dashboard. MCP responses intentionally reduce sensitive fields, but display names and repository/workflow names can themselves be confidential. Inspect naming conventions and model-provider data handling before connecting an assistant. [E3, E7]

## Budgets, Persistence and Recovery

GitHub polling implements a persisted per-token request budget (1,200/hour with a 1,000-request quota reserve), pacing, conditional requests and retry/reset handling. MCP has separate in-memory concurrency/rate limits. Neither is an LLM token budget nor a limit on CI runtime/spend. Persistent warm jobs can consume disk, CPU and network; impose workflow timeouts and host quotas independently. [E7, E10]

SQLite uses WAL and transactional schema migrations; listing cursors and polling budgets survive restart. Samples queue only in agent memory (maximum 60, dropping oldest), so a restart or sufficiently long outage loses telemetry, not necessarily jobs. Managed-runner restarts are limited to five attempts/hour; a failing runner eventually needs intervention/restart. Runs/jobs/repos and machine history have no general cleanup in the documented model, and logs need operator rotation. [E3, E4, E10, E11]

Provisioning deliberately avoids claiming exactly-once external effects. An interrupted agent order becomes failed/unknown rather than blindly replaying registration; inspect partial runner state. Server restart expires unfinished orders whose in-memory registration tokens were lost. The durable local outcome journal is owned by the job account and is not an adversarial integrity boundary. [E5]

Upgrades use digest checks, journaled swaps and a previous binary for rollback. Binary rollback does not undo database migrations: keep a consistent SQLite backup and compatible binary together. Source tests explicitly cover WAL backup behavior; a naive copy of the main database while it is live can omit committed WAL data. Releases are not signed yet, and a checksum fetched from the same compromised dashboard is not an independent authenticity guarantee. Documentation says live upgrade/drain canaries remain unrun; fake-service tests are not equivalent. [E8, E11, E12]

## Claims Versus Evidence

| Claim | Assessment |
|---|---|
| One binary manages a fleet | Supported by CLI/server/agent/runner implementations; still requires GitHub runners, network access and OS services. |
| Warm caches lower cost | Plausible and implemented by persistent host execution, but also preserve contamination across jobs. |
| Free CI | Software is MIT; owned hardware, credits, energy, maintenance, capacity and cloud bills remain separate. |
| Faster builds | Maintainer benchmarks disclose small cells (3–5 successes), heterogeneous hardware/cache states, retries and excluded seeding time. Not an independent apples-to-apples performance guarantee. |
| Safe AI access | MCP read-only authority is enforced; data disclosure and client-side prompt-injection risks remain. |
| Cross-platform | macOS/Linux management exists; Windows is documented watch-only preview, not proven provisioning parity. |

The benchmark document is refreshingly candid: its warm Azure release median is 25s versus 27s hosted, but only three pre-seeded Azure successes; the Go-test warm Azure workload timer excludes seeding while the full-job median exceeds cold. Cost illustrations omit electricity/maintenance and use paid hosted rates even though standard public-repo hosted runs were free for the authors. Do not buy hardware solely from the headline. [E15]

## Maturity and Verification Evidence

Anonymous metadata at review time reported 27 stars, 2 forks and 145 open items (GitHub's aggregate includes pull requests); latest push was 2026-12-11 04:59:47 UTC. These are volatile context, not quality scores. One release, v0.1.0, was listed. [E17]

The tree contains 225 Go test files. Representative suites cover auth, provisioning injection/admission, process isolation, MCP limits, Windows discovery, migration/backup, upgrades and retry budgets. CI declares module verification, formatting, vet, race tests, cross-builds, policy/gitleaks checks and release-snapshot installer checks. Workflow actions are commit-pinned, checkout avoids persisted credentials, and fork PRs are excluded from its own self-hosted jobs. This is meaningful source evidence, not proof that every test passes. [E13]

The public Actions run for the exact reviewed commit was **in progress** when checked: [CI run 48717344573](https://github.com/agent-grid/agentsmith/actions/runs/48717344573). No green result is asserted. No product tests, build, installer, benchmark, security exploit or live GitHub workflow was run for this review. This was a targeted static review, not an exhaustive audit or dependency-vulnerability scan.

## Comparison

| Option | Best fit | Main tradeoff |
|---|---|---|
| Agent Smith | Small trusted mixed macOS/Linux fleet needing warm caches, visibility and controlled provisioning | Host persistence and operator-owned isolation; early single-server product |
| [GitHub Actions runner](https://github.com/actions/runner) directly | A few static runners | Fewer components, but fleet analytics/lifecycle coordination are yours |
| [Actions Runner Controller](https://github.com/actions/actions-runner-controller) | Kubernetes-backed runner scale sets | More infrastructure/operations; ephemeral runner patterns rather than this bare-host dashboard model |
| [GitHub-hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) | Teams prioritizing managed fresh environments | Less host control; pricing/caching and platform constraints differ |

These are architectural alternatives, not comparative benchmarks. Prefer the simplest adequate existing runner setup before adding a control plane; select isolation based on who can submit executable code, not the dashboard's convenience.

## Self-Hosting Notes

Pilot on dedicated macOS/Linux hosts with a distinct dashboard account and per-trust-domain non-sudo runner accounts. Keep the dashboard private, use TLS or a verified encrypted overlay, restrict GitHub repo/app permissions and explicitly review fork-workflow policy before provisioning. Start observe-only where practical. Audit role labels across workflows; do not assume they isolate release secrets.

Set operational ownership for backups, log/history growth, runner cache cleanup, token rotation, host patching and revocation/containment. Exercise server restart, partial provision cleanup, drain races and rollback in an isolated pilot before production. Treat Windows management and live upgrade continuity as unverified for deployment planning. No installation is recommended on a personal daily-use machine carrying unrelated credentials.

## Evidence and Attribution

All source links below are pinned to the reviewed commit; metadata/release and external alternative links are explicitly mutable.

- **E1 — Product:** [README.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/README.md).
- **E2 — Stack:** [go.mod](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/go.mod); [cmd/agentsmith/main.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/cmd/agentsmith/main.go); [web/embed.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/web/embed.go).
- **E3 — Architecture and limits:** [docs/how-it-works.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/docs/how-it-works.md).
- **E4 — Machine lifecycle:** [internal/agent/loop.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/agent/loop.go); [internal/runner/keeper.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/runner/keeper.go); [internal/runner/drain.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/runner/drain.go).
- **E5 — Provisioning and recovery:** [internal/server/provision.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/provision.go); [internal/agent/provision/allow.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/agent/provision/allow.go); [internal/agent/provision/orders.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/agent/provision/orders.go); [internal/runner/add.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/runner/add.go).
- **E6 — Exposure monitoring:** [internal/server/provision_exposure.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/provision_exposure.go).
- **E7 — MCP authority and limits:** [internal/server/mcp.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/mcp.go); [internal/mcp/limits.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/mcp/limits.go); [internal/server/mcp_tools.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/mcp_tools.go); [docs/connect-an-agent.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/docs/connect-an-agent.md).
- **E8 — Security model and HTTP:** [docs/setup.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/docs/setup.md); [internal/server/auth.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/auth.go); [internal/server/middleware.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/middleware.go); [SECURITY.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/SECURITY.md).
- **E9 — GitHub identity and secret storage:** [internal/server/github_app.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/github_app.go); [internal/store/kv.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/store/kv.go).
- **E10 — Polling budgets:** [internal/server/poller_budget.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/poller_budget.go).
- **E11 — Persistence and backups:** [internal/store/store.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/store/store.go); [internal/store/backup_test.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/store/backup_test.go); [internal/store/migrate_drain_test.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/store/migrate_drain_test.go).
- **E12 — Upgrade implementation:** [internal/upgrade/upgrade.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/upgrade/upgrade.go); [internal/upgrade/swap.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/upgrade/swap.go); [internal/upgrade/manager.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/upgrade/manager.go).
- **E13 — CI and representative tests:** [.github/workflows/ci.yml](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/.github/workflows/ci.yml); [internal/server/provision_injection_test.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/provision_injection_test.go); [internal/server/mcp_test.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/mcp_test.go); [internal/server/auth_test.go](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/internal/server/auth_test.go).
- **E14 — Specification:** [SPEC.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/SPEC.md).
- **E15 — Benchmark evidence:** [docs/benchmarks.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/docs/benchmarks.md); [docs/benchmark-samples.json](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/docs/benchmark-samples.json).
- **E16 — Licensing:** [LICENSE](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/LICENSE); [THIRD_PARTY_NOTICES.md](https://github.com/agent-grid/agentsmith/blob/83f8495198400aa52ebabd173be3592b5d2750de/THIRD_PARTY_NOTICES.md).
- **E17 — Public metadata:** [repository API](https://api.github.com/repos/agent-grid/agentsmith), [releases](https://github.com/agent-grid/agentsmith/releases), [v0.1.0](https://github.com/agent-grid/agentsmith/releases/tag/v0.1.0). Retrieved 2026-12-11 UTC.

**Attribution:** AgentGrid and agent-grid/agentsmith contributors; source MIT, with bundled third-party terms. Review is independent analysis, not a security certification.
