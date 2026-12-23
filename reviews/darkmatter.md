# Darkmatter (DecapodLabs/darkmatter)

**Repo:** https://github.com/DecapodLabs/darkmatter
**License:** MIT; preserve copyright and permission notices when redistributing substantial code. Bundled dependencies retain their notices.
**Reviewed:** 2026-12-23 (UTC); first reviewed 2026-12-20
**Revision:** `23057ce67729a26f6c725f4959376401c206f559`, one commit after release `v5.2.10` (published 2026-12-22).
**Verification:** Static review, plus upstream's own test suites and sample data adapter run in an offline sandbox. All 670 JavaScript tests passed. Every Go package passed once Git's default branch was set to `main`. The app, Mac package, hosted service, accounts and paid features were not run.
**Stack:** Go (manifest 1.27.3, toolchain 1.27.4), modernc SQLite, embedded JavaScript/WebGL2, Bubble Tea/Lip Gloss TUI, Git and optional Decapod/Pincher/Amnion components.

## Verdict

⚠️ **Interesting — evaluate read-only before adopting the agent-enabled workspace.** The strongest idea is separating structural observations from evidence that a particular revision was checked. Bounded extraction, explicit incomplete states and local authority controls are concrete positives. Broad scope, a very young public repository, CI that does not run the test suites and a gap in how the metrics view earns “verified” prevent a deployment recommendation.

## Update notes

**2026-12-23.** Previous review: `147ceba7be48` (v5.2.9). Current: `23057ce67729`, 14 commits later. The verdict is unchanged.

- **Added upstream:** first-party [docs][docs], clearer reports when a project folder is missing or unreadable ([discovery][discovery]), offline trajectory replay, fleet activity and knowledge inspection. Remote view accepts more read-only routes and still rejects mutations. [Remote view][remote]
- **Unchanged:** extraction limits, loopback guard, secret gate, action bridge, session store and `go.mod`.
- **New in this review:** upstream tests run, plus the two findings below. The [interactive page](darkmatter.html) is rebuilt around a working model of the evidence rule.

## Two findings from the source

### A committed record cannot vouch for its own commit

The governance overlay reads `.decapod/governance.json` from the selected commit. It reports `verified` only if that file's `candidate_sha` equals the selected commit's hash. Git derives the hash from the file's contents, so in practice a commit cannot contain its own hash. A passing record that names an earlier commit is reported as `stale`, and one that names no commit as `unverified`. [Overlay][overlay]

The metrics view builds its `verified_current` count from this overlay alone, so we expect that count to stay at zero in real repositories, with those modules listed as `observed_unproven`. [Metrics][metrics] The upstream test passes a literal hash directly to the helper instead of making a commit, so it does not cover this. [History tests][history-tests]

This does not affect receipts in the local SQLite database. They sit outside Git and are compared with the current HEAD, which can match. [Receipt rule][receipts] This finding comes from reading the code; we did not reproduce it in a live repository.

### The sample's cycle appears one commit before its flag

The walkthrough says no cycle exists between `domain/graph` and `domain/metrics` at `2000002`, and that it first appears at `3000003`. [Walkthrough][walkthrough] We ran the sample adapter offline. Both imports are present at `2000002`; only the `in_cycle` flag waits until `3000003`. [Sample data][sample]

| Commit | Modules | Links | Import each other? | Cycle flag |
|---|---|---|---|---|
| 1000001 | 5 | 5 | No | Off |
| 2000002 | 8 | 9 | **Yes** | **Off** |
| 3000003 | 10 | 15 | Yes | On |
| 4000004 | 12 | 18 | Yes | On |
| 5000005 | 12 | 18 | Yes | On |

This is a fault in demo data, not in repository analysis.

## What it is

A codebase observatory joining dependency structure and Git history to Decapod tasks, agent activity and revision-bound verification records. Its Mac/browser workspace combines a spatial map, dependency matrix, timeline, source/patch inspection and custody context. A terminal workspace offers record lists and evidence inspection. Git supplies code history; Decapod supplies intent and work records. A normal Git push does not transfer the local database. The advertised desktop route is Apple silicon/macOS 14+; the hosted browser experience uses GitHub login. Neither the Mac package nor hosted service was exercised. [README][readme]

## Architecture and implementation

- **Acquisition:** Git tree/blob/history operations feed bounded projections; a SQLite adapter reads Decapod records, checks canonical paths and sidecars, and exposes missing/inaccessible/disconnected states. Database/WAL/head watermarks support freshness tracking. [Adapter][adapter]
- **Projection:** Snapshot and scene modules connect observations to UI evidence. Structural metrics explicitly disclaim dynamic-dispatch inference and defect prediction. Missing governance can remain `observed_unproven` rather than inferred health. [Engine][engine] · [Metrics][metrics]
- **Delivery:** An embedded HTTP server supplies APIs and SSE to a custom WebGL2 browser renderer; the TUI is a separate Go interface. This is substantially more than a thin Git visualizer. [Server][server] · [Renderer][renderer] · [TUI][tui]
- **Optional authority:** The Amnion bridge starts verified components and scopes requests to selected repositories. Ordinary eligible launches may enable this bridge; read-only is explicit, not an assumption justified by the visualization branding. Fixtures, snapshot replay and remote-view mode disable it. Missing components degrade to observation without substituting arbitrary PATH binaries. [CLI][cli] · [Bridge][bridge]

## Concrete trace and failure case

The README’s synthetic Observatory Core example has reciprocal `domain/graph` and `domain/metrics` imports. Matrix reveals the pair; history/source inspection locates the introducing change; custody asks whether evidence actually applies to that revision. A passing check on a later commit does not prove the earlier change. This is a project-provided explanatory example, not a reproduced test. [README][readme]

Relationship extraction selects at most **320 eligible files** and excludes individual files above **256 KiB** in the inspected path. Manifests and specs are read first, then contracts, then other files by path, with tests last, so late-alphabet folders drop out first in a large repository. A missing reverse edge after truncation cannot establish independence. The dependency projection reports such a scan as `partial`, and the interface counts files beyond the limit. The metrics view's unknown bucket does not flag it once any link is recorded. [Engine][engine] · [Metrics][metrics] The default history window is **80 revisions**, capped at **150**, with a **256 KiB projection-unit ceiling** and **15-second Git command timeout**. These are specific limits, not an end-to-end RAM/latency guarantee. [Extraction][extraction] · [Constants][constants] · [Git operations][git]

## Authority, privacy and defensive engineering

The CLI defaults to loopback and rejects ordinary non-loopback binding. Local requests validate Host, same-origin scheme/port and Fetch Metadata. The action bridge uses a per-session token and bounded request/provider/frame sizes. Explicit remote view authenticates requests, checks hosts and rejects mutations. These are useful controls, not a security certification. [Local guard][guard] · [Remote view][remote] · [Bridge][bridge] · [Server][server]

The response secret gate rejects known credential patterns and sensitive JSON fields and caps its buffer at **8 MiB**. That is defense in depth, not assurance that arbitrary proprietary source or novel secrets cannot leave the process. Hardening caps concurrent SSE streams at **64**, scene cache entries at **16** and governance-trajectory cache entries at **32**. [Secret gate][gate] · [Hardening][hardening]

Local inspection, hosted collaboration, provider-backed actions, browser speech and automatic updates have different data flows. The README says browser speech may use the browser’s service with consent; native recognition requires on-device support. Mac update checks contact the tap and cache release archives. Do not describe the entire product as offline or zero-egress. Hosted/provider privacy policies and operational enforcement were not validated. [README][readme] · [Cloud account implementation][account]

## Persistence and recovery

Observation reads `.decapod/data/decapod.db`; a Git backup alone is insufficient. The action bridge persists prompts, summaries, results and task correlation there when configured, otherwise in a user-configuration `sessions.db`; persistence failure can yield `memory_only`. Plan backup and retention separately and do not assume restart durability after a storage error. Saved snapshot replay is explicitly historical, not live truth. [Session store][sessions] · [CLI][cli]

Cloud-account and program stores use temporary-file replacement and restricted permissions; investigation records also use private directories and rename-based writes. These are useful interruption precautions, but restore, abrupt termination, concurrent writers and disk-full behavior were not exercised. [Account][account] · [Programs][programs] · [Investigations][investigations]

## Platform, dependencies and costs

The source includes a Go server/TUI and browser UI, but that does not prove every release asset supports every OS. Git and the pinned Go toolchain are build inputs; browser graphics suitability and large-repository behavior need measurement. The client is MIT; bundled components and Go dependencies have notices. [Manifest][manifest] · [License][license] · [Notices][notices]

The README describes local Git/Decapod work as free and shared-repository Pro seats as paid, with observer/contributor roles. No price was independently verified. Provider-backed actions may introduce separate account, quota and spend obligations. No paid plan or external model use was tested; no machine-sizing or operating-cost estimate is established. [README][readme] · [Routing][routing]

## Tests, CI and maturity

The pinned tree contains **122 Go test files** and **49 JavaScript test files**. We ran both suites in a sandbox with no network, using Go 1.27.5 on Linux arm64. JavaScript: 670 of 670 passed. Go: three tests in two packages first failed because they push a `main` branch and the sandbox's Git defaulted to `master`. With `init.defaultBranch=main`, those packages passed, as had all the others. Security hardening, exact history overlays and action-boundary tests are present. This covers the source tree, not the released binaries. [Security tests][security-tests] · [History tests][history-tests] · [Bridge tests][bridge-tests] · [Browser tests][browser-tests]

The public [Actions run](https://github.com/DecapodLabs/darkmatter/actions/runs/51186792600) for the pinned SHA reports success. The sole inspected workflow invokes `decapod validate --refresh-specs`; it **does not explicitly enumerate Go or JavaScript test-suite commands**. It installs Decapod through cargo-binstall and references floating actions/tool versions. So the green run does not show that the Go or JavaScript suites passed. Our local run is separate evidence, and neither covers package verification or benchmarks. [Workflow][workflow]

[Public metadata](https://api.github.com/repos/DecapodLabs/darkmatter) at retrieval reported creation on 2026-12-18, last push on 2026-12-22, zero stars/forks and 33 open issues/PRs combined. Four days of public history is not necessarily four days of development; a v5.2.10 label does not establish long public operational history. [Release v5.2.10](https://github.com/DecapodLabs/darkmatter/releases/tag/v5.2.10) points to `f064b5966`, the parent of the reviewed commit. No independent throughput, frame-rate, usability or recovery benchmark was established. Comprehensive issue triage and binary/component reproducibility verification remain outside scope.

## Alternatives and decision

| Need | Lower-scope alternative | Tradeoff versus Darkmatter |
|---|---|---|
| Inspect exact commits and patches | [Git log](https://git-scm.com/docs/git-log) | Direct history evidence without spatial/dependency/custody synthesis. |
| Enforce JavaScript/TypeScript dependency rules | [dependency-cruiser](https://github.com/sverweij/dependency-cruiser) | Dependency validation/visualization rather than an agent-work observatory. |
| Present repository activity over time | [Gource](https://github.com/acaudwell/Gource) | Version-control visualization, not revision-bound verification custody. |

**Adopt selectively:** start with a non-sensitive checkout in explicit read-only mode. Check extraction coverage and exact revision bindings before trusting architectural conclusions. Agent actions, hosted sync and updates deserve separate acceptance checks. Prefer a focused alternative when the actual need is only diffs, dependency rules or a history animation.

## Review scope and limits

Inspected README, license/notices, CLI, modules, observation/analysis/server/action/storage paths, browser renderer, representative tests, workflow and release metadata. This is not an exhaustive audit of every module, bundled dependency or hosted backend. Upstream code ran only as described under Verification, in a sandbox without network access or host credentials. Dependencies were downloaded beforehand.

**Attribution:** DecapodLabs/darkmatter, MIT. Independent analysis of public source; no upstream code redistributed. The interactive page includes drawing code output from [Anatomy](https://github.com/wheresryan22/anatomy) by Ryan (MIT), with its notice.

[readme]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/README.md
[adapter]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/sqliteadapter/adapter.go
[engine]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/engine.go
[metrics]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/metrics.go
[server]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/server/server.go
[renderer]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/web/morphogenesis/webgl2_engine.js
[tui]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/tui/tui.go
[cli]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/cmd/darkmatter/main.go
[bridge]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/amnionbridge/bridge.go
[extraction]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/components.go
[constants]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/types.go
[git]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/git.go
[guard]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/loopback/request.go
[remote]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/server/remote_view.go
[gate]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/server/zero_secret_gate.go
[hardening]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/server/hardening.go
[account]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/cloudaccount/account.go
[sessions]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/amnionbridge/session_store.go
[programs]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/programs/store.go
[investigations]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/investigations/store.go
[manifest]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/go.mod
[license]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/LICENSE
[notices]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/THIRD_PARTY_NOTICES.md
[routing]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/amnionbridge/routing.go
[security-tests]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/server/security_hardening_test.go
[history-tests]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/history_overlay_exact_test.go
[bridge-tests]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/amnionbridge/bridge_test.go
[browser-tests]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/web/morphogenesis/design_space.test.mjs
[workflow]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/.github/workflows/decapod-validate.yml
[docs]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/docs/index.md
[discovery]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/snapshot/discovery.go
[overlay]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/manifold/history_anchor.go#L1683-L1765
[receipts]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/internal/sqliteadapter/capsule_adapter.go#L2308-L2333
[walkthrough]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/docs/first-investigation.md
[sample]: https://github.com/DecapodLabs/darkmatter/blob/23057ce67729a26f6c725f4959376401c206f559/web/morphogenesis/preview_adapter.js#L139-L187
