# Kyber (reylosql/kyber)

**Repo:** https://github.com/reylosql/kyber
**Author:** Colin McDonnell / reylosql
**License:** MIT; retain copyright and permission notices in copies or substantial portions. Dependencies retain their own terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** 57afb854e19bf804e16a1bd00e59c75474cf68cb (main snapshot; committed 2026-12-16T04:18:02Z). Scope: extension, TypeScript driver, auxiliary Rust proxy, deployment/design documentation, benchmark methodology, tests and CI.
**Release:** Latest public release observed: v0.1.1, published 2026-12-15T04:33:27Z, tag commit 9d96e6d2ef909a47b82af513620fa5b323dd2905. The reviewed main snapshot is not that release; extension and driver manifests still say 0.1.1, and PGXN metadata says testing.
**Verification:** Static review only. No installation, builds, source execution, database connections, benchmark execution, accounts or paid services. Anonymous GitHub metadata and public source acquisition succeeded. Artifact checks are not product tests.
**Stack:** C/PGXS PostgreSQL extension; TypeScript/Node driver over postgres.js; optional Rust/Tokio coordinator.
**What it is:** Server-side live SQL queries for PostgreSQL, not the Kyber cryptographic KEM. It tracks reads, matches committed writes and sends result edits to applications.

---

## Verdict

⚠️ **Interesting — a substantive live-query engine, but keep it in a controlled pilot.** Executor-derived invalidation, ordinary SQL delivery and explicit backpressure are compelling. Native code inside the database, complex incremental correctness, non-durable subscriptions and an overbroad grant recipe make this a poor blind install on a shared production primary. Prefer the stock extension path on a disposable or isolated standby evaluation, with narrowly granted APIs and correctness checks against ordinary SQL.

## What It Is

Kyber turns a supported SELECT into an initial result followed by positional row edits. The application owns browser authentication and WebSocket/SSE delivery; the standard product is not an offline browser database or durable event log. Queries can include joins, aggregates, CTEs and windows without being rewritten into another query language, but “any SELECT” is qualified by refusals and known blind spots.

The README describes an in-database system with no required sidecar. That is accurate for the normal path, not a complete inventory of this revision: the repository also contains a Rust proxy and a patched PostgreSQL commit-ring path. They have separate deployment and security assumptions and should not inherit the extension's operational guarantees by implication. See [`README.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/README.md), [`proxy/Cargo.toml`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/Cargo.toml) and [`patches/postgres-18-kyber-core.patch`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/patches/postgres-18-kyber-core.patch).

## Stack

| Layer | Technology and role |
|---|---|
| Database | PostgreSQL 14–19 preview support; physical standby support from 16 |
| Native extension | C, PGXS; executor/planner observation, logical decoding, worker and shared-memory delivery |
| Driver | TypeScript, Node; postgres 4.1.1 pinned runtime dependency; optional Drizzle, Kysely and Effect integrations |
| Auxiliary coordinator | Rust, Tokio, tokio-postgres, serde; logical-feed or patched-ring modes |
| State | PostgreSQL application tables; transient subscription/read-set/result state and queues |
| Security boundary | PostgreSQL login roles, SET ROLE permissions, RLS and function EXECUTE grants; application-owned client transport |

Sources: [`extension/Makefile`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/Makefile), [`extension/kyber.control`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/kyber.control), [`extension/META.json`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/META.json), [`kybersql/package.json`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/package.json), [`proxy/Cargo.toml`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/Cargo.toml).

## Key Features

### Execution-informed invalidation

The observer records actual scan ranges and returned-row replica-identity keys, including scans inside policies/functions. Coarse scans conservatively watch the whole relation; plan changes therefore change cost even when semantics remain correct. The decoder matches WAL commits against those read sets and accounts for snapshot/commit visibility races and streamed transactions. This is meaningfully more precise than a table notification plus full refetch, but depends deeply on PostgreSQL internals. Evidence: [`extension/src/observer.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/observer.c), [`extension/src/decoder.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/decoder.c).

### Incremental results with a repair path

The worker deduplicates identical statement/parameters/role/settings, shares eligible plans, reruns affected statements and emits edits. Delta eligibility and aggregate maintenance can avoid whole-query execution; unsupported shapes fall back to full runs. Delta-built states are delivered before independent full-query verification. Documentation specifies periodic checks (60 seconds by default) plus idle scrubbing for cheap queries; mismatches repair the client, log a warning and disable that statement's delta path until restart. This is useful fault containment, not proof that no incorrect intermediate result can be exposed. Evidence: [`extension/src/delta.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/delta.c), [`extension/src/maintain.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/maintain.c), [`extension/src/worker.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/worker.c), [`docs/design.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/design.md).

### Ordinary SQL transport, explicit resynchronization

subscribe returns an id, epoch and lease; next acknowledges a sequence and blocks for changes on a dedicated connection. The TypeScript driver applies edits, verifies digests, maintains local results and reconnects/resubscribes. A digest detects stream/state disagreement, not a cryptographic authorization guarantee or semantic proof of SQL correctness. Ending one iterator does not close the live query: applications must close the handle. Evidence: [`extension/src/delivery.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/delivery.c), [`kybersql/src/live.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/src/live.ts), [`kybersql/src/digest.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/src/digest.ts).

## Architecture

Normal path: application/driver → SQL subscription → per-database worker → executor observer and logical decoder → affected-query reruns/deltas → shared-memory channel → SQL reader → application state.

The worker runs queries sequentially, with bounded batches and query-specific security/settings context; parallel PostgreSQL plans do not turn this into an unlimited multiworker scheduler. Query state, snapshots, decoder historic catalogs and current executor catalogs coexist in one process, making catalog invalidation and error unwinding unusually important. The reviewed tip itself fixes read-set extension after a probe error. The C implementation is large: worker.c alone exceeds 20,000 lines. Rich comments and dedicated modules help, but this remains a substantial native correctness and maintenance surface, not a small notification wrapper.

The optional proxy uses an executor pool (default eight) and can consume a logical feed or patched commit ring. Its main entry point creates unbounded internal command channels; the client outbound channel is bounded at 512 messages. These are not a demonstrated total byte budget or connection-admission limit. Do not transfer the normal worker's memory guarantees to the proxy. Evidence: [`proxy/src/main.rs`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/src/main.rs), [`proxy/src/server.rs`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/src/server.rs), [`extension/src/worker.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/worker.c).

## Claims and Limitations

- **“Any SELECT” is not literal.** Clocks, randomness, sequences, temporary/foreign/catalog reads, writes and several session-dependent operations are refused. The design also explicitly documents reads that can silently go stale: procedural-language clocks, dynamic date words and some catalog-cache readers. Review the actual application SQL and user-defined functions rather than relying on the slogan. [`docs/design.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/design.md).
- **“No polling” describes commit-driven query updates, not absence of all periodic activity.** SQL clients repeatedly make blocking next calls; catalog maintenance and optional sweepers have their own intervals. There is no promise of one delivered snapshot per committed transaction under load.
- **Performance evidence is useful but workload-specific.** The benchmark repository includes data, environment descriptions, rotated trials and an offline verifier. Its leaderboard comparison reports 1.78 ms median for Kyber, but uses one watching client, excludes cold sync/browser rendering and uses earlier revisions. Hosted comparisons have different network RTTs, service tiers and durability conditions; Supabase configurations include disabled RLS. None establishes tenant-heavy production throughput or a universal speed ranking. We did not run the verifier or benchmarks. [`benchmarks/README.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/benchmarks/README.md).

## Security, Privacy and Authority

**Positive controls.** subscribe checks the caller can SET ROLE to the requested role. Worker execution changes both effective/session identity, uses a restricted security context and read-only execution, then restores state. Delivery channels are keyed by database, caller role and channel number. Settings controlling resource ceilings are superuser-only. These are substantive controls; they are not a completed isolation audit. [`extension/src/worker.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/worker.c), [`extension/src/kyber.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/kyber.c), [`extension/src/delivery.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/delivery.c).

**Concrete documentation/ACL mismatch.** The production guide recommends granting EXECUTE on *all functions* in schema kyber to the application. The install SQL separately revokes PUBLIC access to coordinator/ring/logical-bridge functions because they operate on shared server state or replication slots. A schema-wide grant gives the application those deliberately restricted APIs too. On a patched build, core_enable directly changes the database's ring enabled state; its implementation relies on the grant boundary rather than another superuser check. Use an explicit allowlist for the normal subscription/read/cleanup APIs, with optional monitoring/progress helpers chosen deliberately. Do not apply the broad recipe unchanged. This is a static least-privilege finding, not a demonstrated remote exploit. [`docs/production.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/production.md), [`extension/sql/kyber--0.1.1.sql`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/sql/kyber--0.1.1.sql), [`extension/src/core_bridge.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/core_bridge.c).

**RLS still needs correct identity.** A powerful login, table owner or BYPASSRLS role is not automatically made safe by watching a query. If tenant identity is represented by custom settings, trusted application code must derive it; granting arbitrary SQL/settings to an untrusted browser is not an authentication design. Connection credentials remain server-side. Rerun share is per query rather than a total per-role quota, so many subscriptions can still compete for shared capacity.

**Native failure domain.** Installing this untrusted extension requires administrative privileges. A worker crash/OOM can make PostgreSQL terminate other sessions and recover the cluster, not merely drop one subscription. Standby placement reduces primary crash exposure but adds replication lag and vacuum-retention concerns. Restrict function access and cap WAL retention as well as CPU/memory. [`extension/kyber.control`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/kyber.control), [`docs/production.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/production.md).

**Proxy is not a TLS edge service.** Its executable rejects non-loopback listeners, takes client passwords in cleartext and uses NoTls for its PostgreSQL authentication connection. Keep it within a trusted local boundary; loopback binding alone does not encrypt a remote upstream database connection. It authenticates against PostgreSQL rather than accepting an arbitrary claimed user, but this review did not test authentication or resource exhaustion. [`proxy/src/main.rs`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/src/main.rs), [`proxy/src/auth.rs`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/proxy/src/auth.rs).

**Data exposure remains operational.** Results live in server/driver memory and application delivery. SQL text can appear in mismatch warnings and driver diagnostics; server status redacts statements according to PostgreSQL visibility rules. Do not put secrets into SQL literals or indiscriminately forward traces. No external telemetry service is required by the inspected core path; this is not a network capture or a guarantee about every example/integration. [`kybersql/src/live.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/src/live.ts), [`docs/production.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/production.md).

## Resource Budgets

| Budget | Default / consequence |
|---|---|
| Rerun | 10 seconds; one slow query delays others until timeout |
| Rerun share | 10% per query, not a tenant-wide cumulative quota |
| One result | 100,000 rows and 8 MB; exceeding limits ends the live query |
| Worker memory | 1/16 detected RAM per active database, minimum 16 MB; not a total RSS cap |
| Delivery | 64 MB server-wide; channel backlog normally limited to a quarter; eviction causes resubscription |
| Channels | 4,096 fixed delivery channel slots, not an unlimited client count |
| Driver reader | Estimated 256 MiB unread-change cap per reader; lagging reader errors while live data continues |
| WAL | Operator must configure max_slot_wal_keep_size; lagging logical slots otherwise create disk risk |

The production guide estimates worker RSS around 1.5× accounted memory before shared buffers; an active rerun and output bodies add more. Separate databases multiply worker budgets. Optional coalescing and tracked-unlogged buffers each default to another 64 MB server-wide; sweepers/flushers require extra worker slots. The driver cap is large and per reader, so aggregate process sizing is still the application's job. Evidence: [`docs/production.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/production.md), [`extension/src/kyber.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/kyber.c), [`extension/src/delivery.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/delivery.c), [`kybersql/src/live.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/src/live.ts).

## Persistence and Recovery

Application tables have normal PostgreSQL durability unless explicitly configured otherwise. Subscriptions, read sets, queued deliveries and held client results are not a durable replay log. Restarts change the epoch; expired leases, queue eviction and slot loss require fresh subscriptions and initial snapshots. This recovers the current view, not every intermediate event. Avoid using the stream for exactly-once billing, audit trails or irreversible side effects without a separately durable design.

The logical slot is temporary and drops when the worker exits; clients rebuild state. Upgrades require new extension files, a PostgreSQL restart and ALTER EXTENSION UPDATE. ACLs must be checked after migrations/reinstallation. Optional loss windows intentionally relax commit durability; coalesced writes can acknowledge before flush, and policy/constraint failures at flush can be dropped and logged. Unlogged tables are truncated after crash recovery. These features suit presence/cursors, not important records by default. Evidence: [`docs/design.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/design.md), [`docs/production.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/production.md), [`extension/src/coalesce.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/coalesce.c), [`extension/src/track.c`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/extension/src/track.c).

## Tests, CI and Maturity

The repository has PGXS regression cases, a substantial TypeScript integration suite, cross-language conformance fixtures and a dedicated hostile/fuzz/crash harness. Tests cover tenant competition, role/settings behavior, memory, slot restart, standby and delta correctness. CI defines PostgreSQL 14–19 matrices, preload/no-preload cases, assertion builds, a patched-ring variant and driver typechecking. The manual hunt workflow builds sanitized PostgreSQL with ASan/UBSan. Third-party actions in the inspected workflows are pinned to commit SHAs.

Anonymous metadata showed the reviewed SHA's [matrix run completed successfully](https://github.com/reylosql/kyber/actions/runs/49717108548). That is an observed upstream result, not our execution or evidence that every optional path ran: the script explicitly permits skipping absent Rust-proxy binaries and unavailable patched-core features. The release workflow expresses packaging and approval gates; actual environment protection configuration was not audited. See [`.github/workflows/matrix.yml`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/.github/workflows/matrix.yml), [`.github/workflows/hunt.yml`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/.github/workflows/hunt.yml), [`.github/workflows/release.yml`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/.github/workflows/release.yml), [`.github/scripts/matrix.sh`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/.github/scripts/matrix.sh), [`kybersql/test/tenants.test.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/test/tenants.test.ts), [`kybersql/test/proxy-guards.test.ts`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/kybersql/test/proxy-guards.test.ts).

At retrieval, GitHub reported 493 stars, 6 forks, 9 open issues/PRs combined and last push 2026-12-16T05:47:42Z. These are a mutable activity snapshot, not a safety signal. The source remains explicitly preview/testing. We did not inspect every source line, validate all dependency licenses/advisories, reproduce tests or establish long-term production reliability.

## Comparison

| Need | Better starting point | Tradeoff versus Kyber |
|---|---|---|
| Seconds of staleness acceptable | Ordinary polling/refetch | Minimal adoption and failure-domain change; recurring full-query work |
| Broad change signal inside PostgreSQL | LISTEN/NOTIFY plus application refetch | Simpler semantics; application owns invalidation precision and recovery |
| Browser/offline synchronized store | Electric or Zero | Separate sync architecture and client model, not simply arbitrary server SQL |
| Heavy sustained incremental joins/aggregates | Materialize or Feldera | Dedicated compute/service; not an in-process extension on the primary |
| Existing GraphQL API subscriptions | Hasura | Different API/permission layer; evaluate its query/polling model |

These are architectural alternatives, not freshly benchmarked competitors. Kyber's own [`docs/should-i-use-this.md`](https://github.com/reylosql/kyber/blob/57afb854e19bf804e16a1bd00e59c75474cf68cb/docs/should-i-use-this.md) provides a useful decision map, but competitor feature/version claims were not independently re-audited here. Start with polling unless measured freshness/load requirements justify native extension complexity.

## Self-Hosting Notes

1. Pin a release or exact revision; do not mistake this main snapshot for v0.1.1 packages. Verify provider extension support and a matching PostgreSQL build.
2. Pilot on disposable data or a dedicated PostgreSQL 16+ standby. A standby reduces primary crash risk, not all lag/vacuum/capacity costs.
3. Grant only required functions and use non-bypass application roles. Verify RLS across reconnects, role revocation and settings changes.
4. Bound result sizes, memory, WAL retention and rerun time; observe coarse queries, backlog eviction and delta mismatch counters. Disable delta maintenance if correctness requirements demand whole-run-only evaluation during rollout.
5. Exercise crash/restart, slow readers, DDL, slot loss and failover against an ordinary SQL oracle before production. Build browser authorization/transport separately. Leave loss windows, coalescing and the auxiliary proxy out unless their semantics are explicitly needed.

## Verification Record

- Public eligibility: anonymous GitHub API and credential-disabled HTTPS clone.
- Canonical deduplication: no prior matching source found in the public README, reviews or repository index at drafting.
- Source review: static implementation/document/test/workflow inspection at the exact SHA above; public release and CI metadata checked separately.
- No product tests, benchmarks, installations, source scripts, live probes or paid calls performed.
- Public artifacts: Markdown/HTML citation paths, safe links, template CSS/JS, placeholders, markup, index uniqueness and task-only diff checked before commit.

---

**Attribution:** [reylosql/kyber](https://github.com/reylosql/kyber), Colin McDonnell, MIT. Analysis is independently written; no source code extraction.
