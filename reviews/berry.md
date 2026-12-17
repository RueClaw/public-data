# Berry Runtime (turing-machines/berry)

**Repo:** https://github.com/turing-machines/berry
**License:** Apache-2.0; preserve license/notices and mark modifications; dependencies, assets and provider terms remain separate.
**Reviewed:** 2026-12-17 (UTC)
**Revision:** `c9974f03d39d9adde0819ce3f70e76b6480d5735` (main; commit dated 2026-12-17T16:34:52Z). Scope: runtime, host, server, runners, storage/secrets, evaluation accounting, manifests, tests and documentation; selected static inspection, not an exhaustive audit.
**Release:** Root package version `1.0.0`, marked `private: true`; anonymous GitHub releases and tags endpoints returned empty lists. This is a commit review, not verification of an installer release.
**Verification:** Static only. No installation, source execution, tests, builds, model calls, accounts, device access or service probes. Public GitHub metadata and source files retrieved anonymously.
**Stack:** TypeScript/Node 26, Python runner, SQLite, provider SDKs, MCP/ACP, separate Berry UI submodule.
**What it is:** An execution runtime for agents, with Berry Shell as its bundled coding-agent application—not a Raspberry Pi tool or just a prompt library.

---

## Verdict

⚠️ **Interesting — strong execution semantics, conditional isolation and recovery.** Berry implements meaningful call admission, bounded delegation, durable receipts and uncertain-effect handling rather than merely documenting them. Evaluate it for controlled single-owner agent workloads, but do not equate Python isolated mode with an OS sandbox, immutable history with tamper-proof storage, or runtime call limits with a universal dollar ceiling. Independent crash/security qualification remains necessary before valuable external effects.

## Update Notes — 2026-12-17 (UTC)

Targeted check-in from the earlier 2026-12-17 review at `292a08a9cee7db7b0d4c31deb700296a6a074c1c` to `c9974f03d39d9adde0819ce3f70e76b6480d5735`: **3 intervening commits, 29 changed files**. All intervening diffs were inspected statically. The verdict remains **⚠️ Interesting**; the recovery qualification is now more precise.

- **Completed tools need not block package-session recovery after placement changes** (`84848ed`). Checkpoints distinguish calls still requiring executable bindings from retained resource custody. A completed, released, non-fork native tool can remain as an unavailable descriptor in the original package graph: recorded results survive without silently granting the replacement workspace tool. Pending work, unreleased execution and fork reconstruction still require compatible bindings. Resource-owning descriptors also need the original owner's release hook, directly or via `restoreRelease`; deletion refuses when release cannot be confirmed. Reconciliation checks executable availability before attempting receipt lookup. This is a targeted recovery fix, not arbitrary migration or exactly-once external effects. The revised finite-command test specifies resumed input, hidden/unavailable old tools, retained completed outcomes, duplicate-input receipt identity and original-process cleanup; it was not run. [20](#evidence-20)
- **Opening Shell now joins pending update activation** (`c9974f0`). An interactive no-argument launch waits on the update lock (up to the ten-minute installation timeout), and finishes a queued update for the same profile before choosing the build. Opportunistic hourly checks on other commands retain the short two-second lock wait. Candidate store inspection still precedes selecting the build; non-resumable local work prompts before interruption, and declining keeps the old build running with the update queued. Restart waiting now separates the profile/inspection wait from the replacement's 60-second startup budget. Updated installer tests cover declining and accepting that Shell flow, but were not executed. [21](#evidence-21)
- **Documentation is easier to discover, not a new execution capability** (`cc87247`). Canonical HTML/Markdown links, per-page preview images, search tokenization, named pattern pages and explicit Skills/MCP examples were added. The optional documentation-workflow public revision is checked for SHA syntax, not independently proven to match the build; without it, source links point to the repository rather than an exact public revision. New verifier assertions cover canonical metadata, previews, index coverage and MCP search, not evidence that those checks passed. [22](#evidence-22)
- **Unchanged boundaries:** permissions, runner isolation, runtime/token budgets, evaluation reservations, Node requirements/manifests, license/notices, storage and secret custody are unchanged in this range. There are still 143 tracked `*.test.ts` files. Anonymous current-commit metadata returned zero GitHub check runs and no releases/tags; external Gitea results remain unverified. No project code, tests, installers or model calls were executed.

## What It Is

Berry separates agents that propose work from a runtime that authorizes and records execution. Sessions own threads and calls; ports carry ordered interaction; immutable values and history retain accepted transitions. Markdown generation/classification routines coexist with JS/TS and Python code. Provider adapters, MCP tools, ACP coding agents and optional computer/audio capabilities substantially expand the host trust surface. Berry Shell is one consumer of that runtime. [1](#evidence-1)[2](#evidence-2)

The README advertises restart-safe sessions, package-digest pinning, private sub-agent execution and budgeted evaluations. These have concrete supporting modules, but the recovery documentation supplies essential conditions: persistence must be selected, required executable bindings, resource-release owners and captured packages must remain available, replay must be deterministic, and an uncertain external action needs reconciliation. Berry Cloud and its managed services are explicitly unavailable in this release. “Offline” local hosting does not make remote model requests offline. [1](#evidence-1)[3](#evidence-3)[4](#evidence-4)

## Stack

| Layer | Technology / boundary |
|---|---|
| Engine | TypeScript, Node `>=26 <27`; README requests Node 26.13.0 |
| Invocation | Runtime control/linking, explicit binding grants and contracts |
| Code runners | Child-process JS/TS with Node permissions; Python `-I`; NDJSON bridge |
| Persistence | History/content/state abstractions; SQLite worker with bounded pending work |
| Integrations | OpenAI, Anthropic, Google SDKs; MCP/ACP; Playwright and native helpers |
| Interface | Berry Shell; separate `berry-ui` Git submodule |
| Dependency surface | Exact direct versions plus lockfiles; native node-pty/sharp and an alpha Playwright build |

The manifest is not evidence that these dependencies install or interoperate on every target. The UI gitlink is `4c628b770e3bdc6e64043c7e24ef34893a26a0de`; its public repository and Apache-2.0 license at that revision were accessible, but its implementation was not audited or recursively fetched. [5](#evidence-5)[6](#evidence-6)

## Key Features: Claims Versus Implementation

### 1. Authority is enforced at calls, not in the prompt

`Permissions` checks binding membership, validates that a delegated set is a subset, and supports subtractive revocation. Call target resolution checks imports and permissions; dispatch rechecks cancellation/deadline and resource authorization. Effectful execution records a running transition before dispatch so interruption is distinguishable from a pre-execution refusal. This is credible machinery behind “Berry decides what runs.” Its guarantee depends on trusted hosts/adapters correctly implementing contracts and on effects actually passing through the runtime. A broad command or computer grant still grants broad real-world power. [7](#evidence-7)[8](#evidence-8)

### 2. Uncertainty is a retained result, not a retry instruction

The call state machine preserves `unknown` when execution may have happened. SQLite requests have receipts, and worker failure explicitly requires receipt lookup for unacknowledged commits. This avoids the naive “restart the payment” failure mode; it does not prove exactly-once behavior in an external payment system. Applications must keep request IDs and reconcile provider records. A cancelled observer is not proof that the external effect stopped. [3](#evidence-3)[8](#evidence-8)[9](#evidence-9)

### 3. The isolation claim needs a language-specific qualifier

The JS runner launches a separate process with `--permission`, read allowances for package/bridge/extra roots, and a default 256 MiB V8 old-space setting. The common launcher strips environment variables down to an OS allowlist. The Python runner, however, uses `python -I` with the same ordinary process launcher unless another launcher is supplied. Python isolated mode changes import/environment behavior; it does not prevent ordinary filesystem, socket or subprocess access by that OS user. Do not load hostile Python packages into a sensitive account on the strength of the README isolation headline. The Node permission model also is not a substitute for an OS/container boundary for adversarial code. [10](#evidence-10)[11](#evidence-11)

### 4. Evaluation money accounting is stronger than a token counter

`ModelAllowance` persists pre-dispatch reservations against dated, finite model tariffs, accounts per subject and payer, and retains holds for unknown/unpriced outcomes. It refuses requests without a finite reservation or enough available funds and detects reported charges above the reserved estimate. That is substantial support for budgeted evaluations, not a guarantee about provider billing or arbitrary external tool spending. [12](#evidence-12)

## Architecture

The flow is **CLI/SDK/HTTP → host assembly → control and linking → granted executor/adapter → history/state receipts**. The engine owns admission, scheduling and recovery. The host chooses resources and their lifecycle; adapters implement models, processes, databases and devices; packages name routines/assets. JS/Python code communicates with the host through the runner protocol rather than inheriting provider SDK credentials by default. [2](#evidence-2)[10](#evidence-10)[11](#evidence-11)

SQLite synchronous work is placed on an owned worker, with a semaphore bounding pending submissions. Database durability requests `synchronous=EXTRA` and macOS fullfsync; runtime identity checks refuse a foreign storage scope. These are useful durability choices, not proof against disk loss or replicated split-brain. History is an application-level immutable record, not a remotely attested or administrator-proof ledger. [9](#evidence-9)

## Security, Privacy and Authority

- **HTTP admission is deliberately narrow.** A single syntactically valid bearer is required; Host is allowlisted against loopback or configured authority, Origin must match the configured client origin, and preflight headers are restricted. This is not wildcard CORS. Recommended hosting uses loopback and SSH forwarding, with separate session and management credentials. Do not expose the listener as an unaudited public multi-tenant service. [4](#evidence-4)[13](#evidence-13)
- **Vault encryption has a custody boundary.** The vault uses AES-256-GCM, private-directory/file checks, versioned updates and optional platform key protection. Without that protection it stores a raw key file in the custody directory. Copying both key and ciphertext defeats theft-of-ciphertext-only protection; a compromised owning process/account remains powerful. Back up the correct key and vault together. [14](#evidence-14)
- **Redaction is not exfiltration prevention.** `SecretGuard` filters exact known secret values across chunks before recording, but explicitly cannot defend against authorized programs encoding or transmitting secrets. Secret-bearing commands must be trusted. Avoid placing sensitive literals in agent input/history in the first place. [11](#evidence-11)
- **Local hosting is not local-only data processing.** Selected model providers receive model requests; enabled MCP/ACP/process/device adapters introduce their own destinations and permissions. Private sub-agent publication filtering does not remove sensitive data from underlying retained histories or administrator access. Review retention, logs, backups and provider terms separately. [1](#evidence-1)[2](#evidence-2)[3](#evidence-3)

No exploit was attempted, and these are source-level boundary assessments, not a vulnerability scan or certification.

## Resource Budgets and Costs

Runtime defaults include **64 dispatches**, **32,768 calls per input**, **64 port messages**, and compaction enabled with `maxTokens: null`. Call budgeting is hierarchical and prevents a child allowance exceeding its parent; a new external input gets a new root meter. TokenBudget rolls up observed usage but is not itself a hard money limit. These are configurable execution defaults, not a small out-of-the-box spending cap. [15](#evidence-15)

The JS runner’s 256 MiB old-space value is not a total RSS, process-tree, browser, disk or machine memory limit. SQLite pending queues and value/port limits bound particular surfaces; they do not price every enabled adapter. Provider charges, paid APIs, browser/native dependencies, retained content, backup storage and server resources remain operator costs. No throughput, latency, memory or dollar benchmark was run; no credible all-in cost estimate follows from the repository alone. Use provider-side ceilings plus explicit host quotas and limited grants. [9](#evidence-9)[10](#evidence-10)[12](#evidence-12)[15](#evidence-15)

## Persistence and Recovery

Use persistent sessions when later observation matters: ordinary volatile sessions and standalone file execution do not acquire durable recovery merely by using Berry. Store original runtime/session/request identities and command options. Captured package digests pin identity, but compatible code, required executable bindings, resource-release owners and keys must remain available; pinning is not an automatic migration strategy. Completed/released native tools may now be retained as unavailable descriptors after package placement changes, without authorizing replacement tools. [20](#evidence-20) [3](#evidence-3)

Replay re-enters the function and returns recorded results for journaled context operations. A direct external effect in the function body can run again: deterministic ordering and effects behind granted calls are requirements. Unknown calls need supplier reconciliation; deleting history also expires deduplication guarantees. [3](#evidence-3)

The documented self-hosting baseline is a single writer and cold backup of the complete private profile, SQLite sidecars, retained files and vault custody, plus separately located workspaces/configuration/stores. An exported history is not a restorable runtime backup. Multi-host failover requires replication, fencing and restore qualification outside this simple deployment. The documentation is unusually explicit about these limits. [4](#evidence-4)

## Maturity, Tests and CI Evidence

At the initial review earlier on 2026-12-17, anonymous GitHub metadata reported **38 stars, 2 forks, 0 open issues**, and last push `2026-12-17T14:45:27Z`. These are volatile repository metadata, not quality evidence. Releases and tags were empty; both the initial and refreshed commits had **0 GitHub check runs** in the anonymous API response. That does not establish that external Gitea CI never ran. [16](#evidence-16)

The checkout contains **143 tracked `*.test.ts` files**. Selected recovery tests assert durable admission identity, call allowances across reopening, and unknown outcomes after interruption; vault tests exercise killed writers and retained custody. Runner, HTTP, secrets and permission-inspection tests add meaningful specification evidence. We inspected selected test code but executed none: test names and assertions are not passing results. [17](#evidence-17)

Checked-in CI is under `.gitea/workflows`, with manually dispatched CLI qualification for Linux x64, Windows x64 and macOS arm64, and a documentation workflow. It invokes install/build/qualification and retains evidence artifacts; external runners, registry credentials and a UI component token are involved. We did not obtain those run results or artifacts. The public UI being accessible should not be confused with reproducing that release pipeline. [18](#evidence-18)

## Comparison

These are conceptual alternatives, not comparative benchmarks:

| Alternative | Prefer it when | Berry tradeoff |
|---|---|---|
| [Temporal](https://github.com/temporalio/temporal) | Durable general-purpose business workflows and a dedicated workflow service are the main requirement | Berry directly models agent calls, grants, models and ports; its documented local baseline is simpler but not equivalent to qualified distributed operations |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Explicit agent graph composition/checkpointing is the primary application abstraction | Berry puts execution authority and uncertain-effect receipts closer to the kernel; integrating its host/resources is a larger commitment than adding a graph library |
| [nanocode](https://github.com/nanocodexyz/nanocode) / [existing review](nanocode.md) | A Rust-native coding harness and embeddable durable runtime is preferred | Both deserve scrutiny at effect, host isolation, privacy and spending boundaries; Berry spans more provider/process/device interfaces |

## Self-Hosting Notes

Start with a dedicated OS account, restricted grants, an isolated workspace and the documented loopback transport. Source use requires the specified Node 26 toolchain, native build prerequisites and dependency installation; browser/device capabilities add separate engines and platform helpers. No installer or dependency script was executed for this review. Treat the README curl-to-shell/PowerShell download path as a distribution trust decision, and verify release provenance before use. [1](#evidence-1)[5](#evidence-5)

Before production, qualify Python/JS confinement under the actual host launcher, restore a cold backup on an isolated host, simulate interruption before/after a valuable external dispatch, check original receipts rather than retrying, validate deployment-digest availability, and test spending and retention ceilings with provider-side controls. These are recommended follow-up tests, not completed verification.

## Evidence and Verification Limits

All source citations below are pinned to the reviewed commit unless explicitly identified as live metadata. No private sources, account data or operational credentials were used. The submodule license check is not a UI audit; no dependency advisory scan, installer authenticity test, runtime benchmark, browser rendering test or live security probe was performed. Public artifact markup and links were checked separately from project functionality.

<a id="evidence-1"></a>
1. [README.md](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/README.md)
<a id="evidence-2"></a>
2. [runtime/README.md](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/README.md)
<a id="evidence-3"></a>
3. [docs/content/recovery.md](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/docs/content/recovery.md)
<a id="evidence-4"></a>
4. [docs/content/hosting.md](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/docs/content/hosting.md)
<a id="evidence-5"></a>
5. [package.json](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/package.json); [package-lock.json](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/package-lock.json)
<a id="evidence-6"></a>
6. [.gitmodules](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/.gitmodules); [UI license at gitlink](https://github.com/turing-machines/berry-ui/blob/4c628b770e3bdc6e64043c7e24ef34893a26a0de/LICENSE).
<a id="evidence-7"></a>
7. [runtime/permissions/permissions.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/permissions/permissions.ts)
<a id="evidence-8"></a>
8. [runtime/control/call/call.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/control/call/call.ts)
<a id="evidence-9"></a>
9. [adapters/storage/sqlite.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/storage/sqlite.ts); [adapters/storage/sqlite-database.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/storage/sqlite-database.ts); [adapters/storage/sqlite-runtime.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/storage/sqlite-runtime.ts); [runtime/history/history.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/history/history.ts)
<a id="evidence-10"></a>
10. [adapters/runners/js.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/runners/js.ts); [adapters/runners/python.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/runners/python.ts); [adapters/runners/protocol.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/runners/protocol.ts)
<a id="evidence-11"></a>
11. [adapters/secrets/environment.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/secrets/environment.ts)
<a id="evidence-12"></a>
12. [evals/model-allowance.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/evals/model-allowance.ts)
<a id="evidence-13"></a>
13. [server/admission.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/server/admission.ts); [server/http.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/server/http.ts)
<a id="evidence-14"></a>
14. [adapters/secrets/vault.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/secrets/vault.ts)
<a id="evidence-15"></a>
15. [runtime/config.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/config.ts); [runtime/budgets/budget.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/budgets/budget.ts); [runtime/budgets/token-budget.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/budgets/token-budget.ts)
<a id="evidence-16"></a>
16. Live metadata: [repository](https://api.github.com/repos/turing-machines/berry); [releases](https://api.github.com/repos/turing-machines/berry/releases); [tags](https://api.github.com/repos/turing-machines/berry/tags); [commit check runs](https://api.github.com/repos/turing-machines/berry/commits/c9974f03d39d9adde0819ce3f70e76b6480d5735/check-runs)
<a id="evidence-17"></a>
17. [runtime/recovery.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/recovery.test.ts); [tests/secret-vault.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/tests/secret-vault.test.ts); [adapters/runners/runners.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/adapters/runners/runners.test.ts); [tests/permission-inspection.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/tests/permission-inspection.test.ts)
<a id="evidence-18"></a>
18. [.gitea/workflows/cli.yml](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/.gitea/workflows/cli.yml); [.gitea/workflows/documentation.yml](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/.gitea/workflows/documentation.yml)
19. [LICENSE](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/LICENSE); [THIRD_PARTY_NOTICES.md](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/THIRD_PARTY_NOTICES.md).

<a id="evidence-20"></a>
20. [runtime/linking/linker.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/linking/linker.ts); [runtime/linking/binding.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/linking/binding.ts); [runtime/control/session/checkpoint.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/control/session/checkpoint.ts); [runtime/control/session/session.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/control/session/session.ts); [runtime/control/call/call.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/runtime/control/call/call.ts); [tests/finite-command.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/tests/finite-command.test.ts).
<a id="evidence-21"></a>
21. [cli/installation.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/cli/installation.ts); [cli/local-endpoint.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/cli/local-endpoint.ts); [tests/cli-installation.test.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/tests/cli-installation.test.ts).
<a id="evidence-22"></a>
22. [docs/generate.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/docs/generate.ts); [docs/lib/source.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/docs/lib/source.ts); [docs/verify.ts](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/docs/verify.ts); [.gitea/workflows/documentation.yml](https://github.com/turing-machines/berry/blob/c9974f03d39d9adde0819ce3f70e76b6480d5735/.gitea/workflows/documentation.yml).
[Complete three-commit comparison](https://github.com/turing-machines/berry/compare/292a08a9cee7db7b0d4c31deb700296a6a074c1c...c9974f03d39d9adde0819ce3f70e76b6480d5735).

**Attribution:** turing-machines/berry contributors; Apache-2.0 original code, separately licensed third-party material. Independent analysis, not an endorsement or security certification.
