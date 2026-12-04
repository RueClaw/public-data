# Contrast Flow (contrastdata/flow)

**Repo:** https://github.com/contrastdata/flow
**License:** Apache-2.0; preserve license/NOTICE and third-party distribution notices.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8; default branch main, repository-wide static sampling of daemon, source, coordinator, durability, configuration, tests and documentation. Commit dated 2026-11-20; manifest version 0.1.0, but no tagged release announced in the changelog and the anonymous releases API returned an empty list.
**Verification:** Static source inspection and anonymous GitHub metadata/CI observations only. No builds, installs, source execution, service probes, accounts or paid calls; tests and benchmarks were not independently run.
**Stack:** Rust 2024, Tokio, Arrow/Parquet 58, RocksDB 0.24, vendored Iceberg Rust 0.10.1, PostgreSQL logical replication, Iceberg REST and S3-compatible storage.
**What it is:** A beta PostgreSQL-to-Iceberg CDC service from Contrast Data, not an AI workflow runner or a query-serving database. It copies initial rows and publishes ongoing mutations as ordinary Iceberg tables with integrated compaction. [1][2]

---

## Verdict

⚠️ **Interesting — credible recovery engineering, not yet a production default.** Flow combines standard reader-visible tables with unusually explicit publication/recovery contracts. Pilot it where operating a single ingestion service is attractive, but first resolve the currently failing dependency audit, qualify workload latency and recovery, and harden transport and permissions. Published performance results miss several targets and are not measurements of this exact revision. [3][4][11]

## What It Is

Flow reads a consistent PostgreSQL snapshot with COPY, captures logical replication transactions, and writes Parquet data plus Iceberg v2 position deletes or v3 deletion vectors. Readers use their own compatible engine, catalog and object storage: the Flow row index is not in the query path. Mutable tables require primary keys; keyless tables are append-only. Source support is documented for PostgreSQL 14–18. [1][3][5]

This is a specialized ingestion and maintenance plane, not a general ETL orchestrator. There is no cross-table query atomicity or supported HA/distributed-compaction deployment. The reviewed tree contains no LakeServe reference establishing an integration, shared product identity or dependency; none is claimed here. Keep any LakeServe evaluation separate. The changelog does establish an older executable name, embrasure-flow, renamed to contrast-flow with a compatibility symlink. [1][2]

## Stack

| Layer | Tech |
|-------|------|
| Process | Rust CLI and Tokio daemon; ingest/coordinator/compactor roles |
| Source | PostgreSQL COPY, exported snapshots, pgoutput replication |
| Local persistence | Transaction journal, durable control state, replaceable RocksDB row index |
| Lake publication | Iceberg REST catalog, Parquet, S3-compatible object store |
| Optional remote authority | Object log, checkpoints and owner leases |
| Observability | Local status/Prometheus files; optional unauthenticated HTTP probes |

Dependencies include locally patched Iceberg and tokio-postgres code, increasing maintenance responsibility beyond simply updating crates.io versions. The Dockerfile builds native dependencies and runs the final process as unprivileged UID 10001. [6][7]

## Key Features

### Standard tables without a proprietary read side

Updates and deletes become standard table artifacts; query engines need no Flow process or index. Compaction can reconcile external physical rewrites, but external logical mutations/equality deletes are not a supported multi-writer model: they can block a table and require resync. Validate the exact reader/version, especially v3 deletion-vector support. [1][3]

### Recovery designed around ambiguous commits

The sequence is build → persist prepared operation → validate exact catalog base/CAS → record catalog proof → apply index deltas → complete source ledger. Recovery searches retained snapshot ancestry for operation markers rather than blindly replaying an uncertain commit. Per-table atomic publication does not imply one atomic snapshot across a multi-table PostgreSQL transaction. [3][8]

### Table isolation and explicit operating limits

Incompatible DDL and TRUNCATE block the affected table while other tables can continue. Full-row visibility is required: initial COPY rejects a role subject to row-level security rather than treating filtered visibility as complete. DEFAULT replica identity can reconstruct unchanged TOAST values, but key changes without an old image may block; FULL has higher WAL cost. Documentation is candid about these boundaries. [5]

## Architecture

The CLI dispatches read-only checks/discovery, initialization and continuous run. Source capture owns complete journaled transactions; materializers/compactors build files; the coordinator owns publication; the source ledger gates acknowledgement. Crate boundaries separate model, journal, source, state store, materializer, catalog-watch, compactor, coordinator and remote durability. Inspection of the publication resolver confirms distinct Building/Prepared recovery paths and retained fences for ambiguous outcomes. [3][8][9]

Local disk is authoritative by default. The row index can be rebuilt from durable control authority plus Iceberg; losing control state is not equivalent to losing a disposable cache. Keep journal/control backups consistent and retain sufficient snapshot history. Default materialized acknowledgement waits for publication; journaled acknowledgement requires independently durable storage or configured remote durability. [3][10]

Optional remote durability replicates ordered log records and checkpoints to object storage. Barriers precede catalog mutations, object deletion and source acknowledgement; lease/epoch fencing prevents a replaced owner from continuing normally. This is a recovery mechanism, not a claim of general HA. It depends on conditional writes, bounded clock rates and request deadlines. Lost bootstrap staging is recopied; index restoration can fall back to a table-sized scan. Object-store outages hold external effects and acknowledgement while local capture continues only within budgets, so PostgreSQL WAL still needs protection. [10]

## Data Access, Execution Authority and Security

- **PostgreSQL authority:** REPLICATION, CONNECT, schema USAGE, table SELECT and logical-message heartbeat execution. Administrators create the publication; Flow validates it rather than creating/altering it. Initialization creates a replication slot; a stalled slot can retain enough WAL to fill the source disk. Setting a WAL cap trades disk protection for slot invalidation/resync risk. This is not a read-only analytics client. [5]
- **Destination authority:** Catalog table creation and snapshot/schema/maintenance commits; object read/write/list/delete. Compaction, expiry and garbage collection are real mutations. Restrict permissions to dedicated namespaces, buckets/prefixes and source incarnation state. [5][10]
- **Credential handling:** Named environment variables for the PostgreSQL URL and catalog token/OAuth credentials; standard AWS chain or catalog-vended storage credentials. Literal catalog secrets are also accepted, so configuration may be sensitive. OAuth tokens can refresh; changed environment/static tokens require restart. Ambient profiles, workload roles and instance metadata widen the process credential boundary. [5][12]
- **Transport is not secure by default:** PostgreSQL's default prefer mode permits plaintext fallback and does not authenticate the server. The inspected TLS code warns, not rejects; choose verify-full. Catalog credentials over non-loopback HTTP also produce a warning rather than a hard stop. Use verified HTTPS for catalog/OAuth/object storage; mutual TLS client identities are not supported in the documented source/catalog setup. [5][13]
- **Privacy:** Journals, spool, index, snapshots and remote checkpoints contain replicated data. Unix umask 0077 and owner-only state permissions are implemented; encryption, backup access and retention remain operator responsibilities. A log filter suppresses reqsign debug/trace records, but other dependency debug output can expose request details. [12][14]
- **HTTP boundary:** Optional probes/metrics are unauthenticated, not an administrative UI. The implementation restricts methods to GET/HEAD and bounds request size, connection count and timeouts. Keep it private; no application authentication or tenant isolation should be inferred. [15]

## Persistence, Recovery and Cost

One process owns each state directory/prefix. A supervisor, tested persistent storage or validated remote durability, capacity alerts, backup/restore exercises and explicit upgrade procedures are necessary. Format changes on main can require row-index rebuilds; rollback may require a saved state copy. Avoid generic concurrent Iceberg writers and uncoordinated snapshot expiration. [2][3][10]

No mandatory model API, SaaS account or subscription appears in the reviewed execution path. Costs instead come from source WAL/CPU, local SSD/RAM, catalog commits, object requests/storage/egress, compaction and query engines. Remote durability adds conditional PUTs, lease HEADs, checkpoints and retention deletes; the documented default busy-source estimate is about four batches per second plus publication-triggered work, not a billing guarantee. Request counters are not provider invoices. [3][10]

## Tests, CI and Benchmark Evidence

The Rust workflow specifies formatting, strict Clippy, workspace tests, MSRV checks, Python fixture tests, independent v3 reading and license checks. Service CI uses real PostgreSQL 14–18, MinIO/catalog fixtures and reader/recovery scenarios. This is stronger evidence than a README badge alone, but workflow configuration is not proof every failure mode is covered. Power-loss/page-cache-loss simulation and completed 24-hour endurance qualification are explicitly absent. [4][11][16]

Anonymous GitHub observations on 2026-12-04 found successful [Rust](https://github.com/contrastdata/flow/actions/runs/44789679043) and [Service integration](https://github.com/contrastdata/flow/actions/runs/44789679019) runs for the pinned SHA, plus successful [Nightly endurance](https://github.com/contrastdata/flow/actions/runs/47060691255). However, the later [Audit run](https://github.com/contrastdata/flow/actions/runs/47057157388) failed specifically at “Run cargo-audit audit”; public annotations only said exit code 1. The precise cause was not established, so this is an unresolved audit gate, not a confirmed exploitable vulnerability. Existing audit exceptions for quick-xml and zstd carry upstream rationales but were not independently validated. A historical green build does not cancel a later red audit. [17]

The performance report separates targets from measurements: 50,000 mixed mutations/s, p95 below 1 s, p99 below 2 s and reader time ≤1.25× compacted are targets. Its expanded matrix reports 46,102/s including drain at 50k offered and p99 6.02 s; the v3 high-load example reports 26,939/s and p95 44.46 s. These are different finite workloads, not directly comparable product guarantees. Reports disclose reader workarounds/layout differences and explicitly say pre-release measurements were not repeated on the current release. No throughput, durability or cost claim was independently reproduced here. [4]

Public repository metadata at retrieval: 103 stars, eight forks, seven open issues/PRs in the combined GitHub count, last push 2026-12-03. These indicate activity, not quality; the reviewed commit itself is dated November 20. No release asset was installed. [18]

## Comparison

| Approach | Fit relative to Flow | Tradeoff |
|----------|----------------------|----------|
| [Debezium PostgreSQL connector](https://debezium.io/documentation/reference/stable/connectors/postgresql.html) plus an Iceberg sink | Broader event-driven CDC architecture | More components and a sink-specific mutation/recovery contract to validate; not a drop-in equivalent |
| [Apache Flink CDC](https://nightlies.apache.org/flink/flink-cdc-docs-stable/) with an Iceberg pipeline | Distributed streaming and transformation needs | Greater operational surface; verify the chosen connector/sink's exact semantics |
| [Apache Iceberg Spark writes](https://iceberg.apache.org/docs/latest/spark-writes/) on scheduled extracts | Batch freshness and existing Spark operations | Simpler continuous-ingestion requirements, but extraction, merge correctness and scheduling are separate responsibilities |

These are architectural alternatives, not head-to-head benchmark winners or independently reviewed deployments. Flow is attractive when the narrow PostgreSQL→Iceberg path matters more than connector breadth or distributed transforms.

## Self-Hosting Notes

Treat the bundled Compose stack as a demo, not a hardened deployment. For a pilot: pin a revision, resolve the audit failure, use scoped service identities and verified transport, keep probes private, size journal/spool/index plus rebuild space, bound source WAL, and test slot loss, volume loss, catalog ambiguity, reader compatibility and upgrade/rollback with representative data. Establish an observed latency/cost budget before production adoption. Static review cannot certify those gates. [5][7][10][12]

One documentation inconsistency deserves clarification before planning partitions: the README both describes declared Iceberg partition specs as supported and lists “Iceberg partition specs” as unsupported. The dedicated partitioning guide and example configuration describe implemented target partitioning; do not conflate it with unsupported partitioned source tables. [1][19]

## Evidence and Limitations

All numbered repository citations below are pinned to the reviewed commit. Scope was targeted static inspection, not a full security audit or exhaustive line-by-line validation. No source code was executed. Anonymous public API access established repository eligibility; no private account access was used. LakeServe integration, audit root cause, current performance, actual cloud bills and production recovery guarantees remain unverified.

[1]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/README.md "README.md"
[2]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/CHANGELOG.md "CHANGELOG.md"
[3]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/docs/architecture.md "docs/architecture.md"
[4]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/docs/performance.md "docs/performance.md"
[5]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/docs/getting-started.md "docs/getting-started.md"
[6]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/vendor/README.md "vendor/README.md"
[7]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/Dockerfile "Dockerfile"
[8]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/crates/coordinator/src/publication.rs "crates/coordinator/src/publication.rs"
[9]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/crates/daemon/src/main.rs "crates/daemon/src/main.rs"
[10]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/docs/remote-durability.md "docs/remote-durability.md"
[11]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/.github/workflows/services.yml ".github/workflows/services.yml"
[12]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/SECURITY.md "SECURITY.md"
[13]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/crates/daemon/src/source_tls.rs "crates/daemon/src/source_tls.rs"
[14]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/crates/daemon/src/hardening.rs "crates/daemon/src/hardening.rs"
[15]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/crates/daemon/src/http.rs "crates/daemon/src/http.rs"
[16]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/.github/workflows/ci.yml ".github/workflows/ci.yml"
[17]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/.cargo/audit.toml ".cargo/audit.toml"
[18]: https://api.github.com/repos/contrastdata/flow "Anonymous repository metadata"
[19]: https://github.com/contrastdata/flow/blob/fcc0817b63f2a37c7db576fe9b81dfae78c5c4c8/docs/partitioning.md "docs/partitioning.md"

---

**Attribution:** Contrast Data, contrastdata/flow; Apache-2.0. Analysis only; no source implementation extracted. Vendored components retain their upstream notices and license obligations.
