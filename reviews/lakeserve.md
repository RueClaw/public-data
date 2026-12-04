# Lakeserve (contrastdata/lakeserve)

**Repo:** https://github.com/contrastdata/lakeserve
**License:** Apache-2.0; preserve license, notices and modification attribution when redistributing. Dependencies and benchmark workloads have separate terms.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** 598b4aa6f64d7a0a35b08901b87c02390057b1a3 (main; source commit dated 2026-12-03). Scope: manifests, entry points, query/authentication paths, object stores, scoped Iceberg reads, metadata commits, deployment/consistency docs, CI and benchmark methodology. Latest public release observed: v0.2.0, published 2026-12-03.
**Verification:** Static source inspection and anonymous public metadata retrieval only. No installation, source execution, tests, live service probes, cloud accounts or benchmark runs.
**Stack:** Rust 2024, Tokio, DataFusion/Arrow forks, Iceberg/Parquet, Spark Connect gRPC, HTTP, local NVMe cache.
**What it is:** A SQL serving engine for Iceberg, from a single-machine file-query CLI to a coordinator/worker cluster. It targets teams wanting Spark-compatible analytics without running a JVM execution engine.

---

## Verdict

⚠️ **Interesting — a credible Iceberg serving preview for one trusted domain, not a turnkey multi-tenant database.** The implementation has substantial execution, credential-isolation and commit-recovery work, with unusually candid operational documentation. Pilot it behind strict host/network boundaries; establish correctness and recovery on your own tables before trusting the vendor's performance rankings.

## What It Is

Contrast's Lakeserve began as a Sail fork and layers Spark SQL and Spark Connect compatibility onto DataFusion. It reads and writes standard Iceberg tables through Glue, REST or local catalogs, and can query files directly. The public README explicitly calls it preview software: configuration and on-disk state can change, Structured Streaming is unsupported, and client-supplied Python/pandas/JVM UDF code is rejected. “Spark clients work unchanged” should therefore be read as protocol/workload compatibility, not complete Spark feature parity. [1][2]

The same binary runs local queries, a local persistent database, a coordinator or workers. HTTP is a convenience API: it returns text-formatted values, caps results at 10,000 rows and signals truncation. Spark Connect streams Arrow batches. That distinction matters for typed clients and large exports. [3]

## Stack

| Layer | Technology / responsibility |
|---|---|
| Front end | Spark Connect protobuf/gRPC, Spark SQL parser/analyzer, HTTP query endpoint and web UI |
| Planning | DataFusion logical/physical plans plus Lakeserve optimizer and extension nodes |
| Execution | Tokio, memory governor, admission/CPU sharing, spill and distributed stage execution |
| Storage | Iceberg snapshots, Parquet, S3/local stores, Glue/REST/local catalogs, NVMe block cache |
| Dependencies | Tagged DataFusion and arrow-rs forks, resolved through Cargo.lock; Rust 1.99.0 declared |
| Access | One server password, OS/cloud storage permissions; shared-secret mesh handshake |

The manifest pins fork tags rather than using stock crates alone. This improves reproducibility through the lockfile but gives adopters two additional upstream forks to track. [2]

## Key Features

### Shared local and distributed execution

The coordinator translates Spark relations or SQL into spec plans, resolves DataFusion plans and either executes locally or splits work into stages. Distributed placement uses rendezvous hashing of file byte ranges to retain worker cache locality; workers exchange partitions directly. Storage caches and custom physical operators make this more than a protocol proxy. The code map, entry points and stage-planning implementation align on this design. [2][4]

### Explicit capacity and failure semantics

Admission queues, CPU sharing, a memory governor and spill are first-class features. Documentation distinguishes overload refusals from timeouts and describes retry delays. These are useful design signals, not independently measured latency or OOM guarantees. Cluster sizing defaults to 80% of available memory; local start defaults to half. [5]

### Scoped credentials are real, but not general tenant authorization

Per-read Iceberg credentials create separately registered stores and private metadata/cache contexts; scoped reads reject unsupported write uses and avoid shared footer/page caches. Tests specifically cover shared-cache rejection. This is a valuable defense against cache-based credential crossover, but it does not make ordinary password-authenticated sessions independent security principals. [6]

## Architecture and Security

**Authentication is a server gate, not fine-grained data authorization.** HTTP uses a common user identity; Basic accepts any username and Bearer carries the same password. The inspected gRPC middleware admits requests based on that shared password. Password storage uses salted PBKDF2-HMAC-SHA256 with 600,000 iterations, bounded concurrent checks, rate limits and an HMAC fast path after acceptance. Host and same-origin checks precede HTTP execution; the API emits no CORS headers. These are meaningful defenses, but no per-user table/row ACL layer was established in the inspected paths. [3][7]

**Every admitted SQL client must be trusted with the service account's files.** The documentation explicitly says local-file reads and writes use the server process's permissions, including destructive overwrite of target directories. The registry constructs a local filesystem store rather than a restricted warehouse-only root. Keep service-readable credentials and unrelated files outside its accessible filesystem; a password is not a SQL sandbox. [8]

**URL reads are a deliberate network-authority switch.** Arbitrary HTTP(S) reads are disabled on coordinators by default, enabled for local CLI and loopback local start, and the registry enforces the switch. Enabling it lets clients request any reachable URL, including private services or metadata endpoints. Do not confuse HTTP Host/origin defenses on incoming requests with egress restrictions. Storage/catalog endpoints and server IAM also need least privilege. [8][9]

**Transport isolation is mandatory.** HTTP and Spark Connect listeners are plaintext; terminate TLS before remote clients. The mesh proves shared-secret possession using HMAC over fresh nonces, but subsequent frames are neither encrypted nor authenticated. A network-path attacker can read or modify plans and rows. Use a genuinely isolated network or protected transport, not merely a hard-to-guess mesh password. The metrics endpoint is unauthenticated and should remain private. [3][10]

**Credentials and privacy need operational care.** AWS uses the default credential chain; REST bearer-token files are reread for rotation. REST-catalog vended credentials and remote signing are explicitly not implemented: normal reads/writes use server credentials. Credential-option redaction exists in HTTP errors and scoped-read plumbing, but this was not an exhaustive leakage audit. Query errors, execution metadata, caches, spill files and logs can contain sensitive data; restrict their access and retention. OTLP trace/log export is opt-in with a configured endpoint, not evidence of mandatory hosted telemetry. [6][11]

## Persistence and Recovery

Tables persist in Iceberg data/manifest/metadata files and their catalog, not in worker caches. The default unconfigured memory catalog is lost on restart; local start instead uses a persistent local warehouse. Sessions do not migrate across coordinator restarts. A persistent warehouse is not a replicated coordinator or a backup strategy. [11][12]

The local-store wrapper syncs file contents and directories, and metadata commits use create-if-absent plus read-back to distinguish conflicts from their own already-applied writes. Unknown commit outcomes are surfaced rather than blindly retried; documentation tells clients to inspect the table before repeating the write. This is good implementation evidence, not a crash-tested durability result. The docs qualify macOS fsync against power-loss guarantees. [12][13]

Freshness is bounded rather than universally immediate: catalog state has a default 10-second revalidation interval and 600-second maximum staleness, with background revalidation. Worker-loss retries are limited once results have reached a client; writes may already have taken effect. Test client retry policies against these semantics. [10][11][12]

Compaction, snapshot expiry and orphan cleanup are left to Spark or catalog optimizers. Graceful cancellation attempts cleanup; SIGKILL/OOM can leave orphan files and multipart uploads. Plan lifecycle cleanup, backups of the authoritative catalog/warehouse, restore drills and upgrade rollback with compatible state—not just process restarts. [10]

## Benchmarks: Useful Disclosure, Not Independent Validation

The separate public benchmark repository was inspected at **43e224774aa8688e0928db59f94e5f297a1dfcf3**, specifically REPRODUCE.md and site/methodology.html. Results were produced by the Lakeserve team on December 2–3, not by this review. The reproduction guide identifies Lakeserve **0.1.10**, whereas this review covers a 0.2.0-era source revision; do not silently transfer those numbers to the reviewed build. [14]

Strengths: scripts and per-statement CSVs are linked; data generation, sorting, 256 MB files, 1M-row groups, Bloom filters, Puffin statistics, hardware and engine versions are disclosed. Cold runs restart processes/drop caches; warm figures are medians of three passes (two at SF1000). Results-cache disabling is stated, while plan/join/condition reuse remains enabled. These disclosures make a reproduction attempt possible. [14]

Important limits:

- Tables were rewritten by Lakeserve's own writer with its preferred layout. Iceberg competitors share those files, but the workload is not representative of every existing lake layout.
- Single-node hardware is a 64-vCPU, 256-GiB Graviton machine with local NVMe; multi-node Lakeserve adds a coordinator to four workers. Managed warehouse hardware is estimated, not controlled. This is not a demonstrated dollars-per-query comparison.
- Timing differs: Lakeserve/ClickHouse include client result fetch, DuckDB is in-process, and Databricks uses query-history timings. These are not identical end-to-end measurement boundaries.
- Totals use the intersection of statements answered by all engines in a class; failed/timed-out queries are excluded from every engine's total. Some ClickHouse configurations did not finish, and the methodology describes special rewrites and fallback single-node execution.
- Most importantly, the methodology says some normalized DuckDB result hashes differ—**2/22 TPC-H SF1000 statements and 11/43 cold ClickBench statements**—and returned-value review is pending. Matching row counts are not proof of equivalent results; those timings remain in the totals.

No speedup or correctness ranking was independently reproduced. Treat the published leaderboard as a hypothesis for a workload-specific evaluation, not a deployment guarantee or audited TPC result. [14]

## Maturity, Tests and Licensing

Anonymous GitHub metadata on the review date reported 68 stars, 3 forks, four open issues/PRs and last push 2026-12-04T01:44:06Z. The latest release returned was v0.2.0. These are activity snapshots, not quality metrics. The source and security policy explicitly retain preview status and say older releases are not patched. [1][15]

The Check workflow uses pinned actions, read-only contents permissions and checkout without persisted credentials. ci/check.sh runs formatting, Clippy with warnings denied, and workspace tests. Nightly documentation describes Spark-reference correctness suites on single-node and two-worker configurations. Anonymous check-run metadata for the reviewed SHA returned successful “check” and Analyze (actions/python/rust) jobs. That is observed upstream CI status, not tests run by this review, nor proof every documented nightly suite passed on this SHA. [16]

LICENSE is Apache-2.0. NOTICE attributes Contrast, Sail v0.7.3-derived crates and Apache components. Commercial use and modification are permitted subject to Apache terms; retain applicable notices and identify modifications on redistribution. Benchmark ClickBench queries are separately CC BY-NC-SA 4.0 and are fetched rather than bundled by the main benchmark helper. Do not assume the engine's Apache license covers every benchmark asset. [17]

## Comparison

| Option | Prefer it when | Tradeoff relative to Lakeserve |
|---|---|---|
| DuckDB | Embedded or single-machine analytics is enough | Smaller operational footprint; not a like-for-like distributed Spark Connect server |
| Trino | Shared federated SQL access and a mature connector/access-control ecosystem matter | Different protocol and operational model; benchmark your Iceberg serving workload |
| Spark + Iceberg | Broad Spark features, maintenance and batch/streaming ecosystem are required | Heavier runtime; Lakeserve may be attractive for a narrower serving path |
| Sail / DataFusion | Studying or building a Rust analytics engine | Closest architectural lineage; Lakeserve adds its own storage, caching and distributed execution choices |
| ClickHouse | Serving performance and native MergeTree storage fit the workload | Copying into native storage versus querying Iceberg is a material architecture/cost choice |

These are architectural selection criteria, not additional performance measurements. Start with an existing engine that fits; adopt Lakeserve only where Spark Connect plus Iceberg serving provides a specific advantage.

## Self-Hosting Notes

Use a dedicated non-root service account and narrow filesystem/IAM scope. Keep metrics/mesh private, protect client transport with TLS and leave arbitrary URL reads off unless intentional. Pin one identical build across nodes. Budget local NVMe for both cache and spill, RAM, object-store requests/egress, catalog calls, an external table-maintenance engine and operational recovery work. The docs discourage network volumes for cache/spill and recommend same-zone placement. Open source removes license fees, not infrastructure or maintenance costs; no price or TCO was independently measured. [5][10]

A sensible pilot uses disposable copied tables and checks result equivalence, unsupported Spark operations, mixed reader/writer behavior, stale catalog handling, ambiguous commits, worker/coordinator loss, storage denial and restore/upgrade behavior. None of those runtime experiments were performed here.

## Evidence and Limitations

Sources below are pinned to the reviewed commit unless explicitly metadata. Static inspection supports the architectural/security observations; it cannot certify absence of vulnerabilities, data corruption or dependency issues. No full dependency audit, binary verification, penetration test or performance run was performed. Anonymous public source access and canonical review deduplication were checked; this is a new review.

1. [README.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/README.md)
2. [docs/architecture.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/architecture.md); [Cargo.toml](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/Cargo.toml); [Cargo.lock](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/Cargo.lock)
3. [docs/http-api.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/http-api.md); [crates/lakeserve-spark-connect/src/http.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-spark-connect/src/http.rs)
4. [crates/lakeserve/src/main.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve/src/main.rs); [crates/lakeserve-distributed/src/planner/split.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-distributed/src/planner/split.rs)
5. [docs/capacity.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/capacity.md); [docs/local-database.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/local-database.md)
6. [docs/iceberg.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/iceberg.md); [crates/lakeserve-iceberg/src/scoped.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-iceberg/src/scoped.rs)
7. [crates/lakeserve-spark-connect/src/auth.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-spark-connect/src/auth.rs); [crates/lakeserve-spark-connect/src/entrypoint.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-spark-connect/src/entrypoint.rs)
8. [docs/sql-data-sources.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/sql-data-sources.md); [crates/lakeserve-object-store/src/registry.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-object-store/src/registry.rs); [crates/lakeserve-object-store/src/layers/local.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-object-store/src/layers/local.rs)
9. [docs/configuration.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/configuration.md)
10. [docs/deploying.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/deploying.md); [crates/lakeserve-mesh/src/connection.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-mesh/src/connection.rs)
11. [docs/catalogs.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/catalogs.md); [docs/monitoring.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/monitoring.md)
12. [docs/consistency.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/docs/consistency.md)
13. [crates/lakeserve-iceberg/src/operations/metadata_commit.rs](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/crates/lakeserve-iceberg/src/operations/metadata_commit.rs)
14. Benchmark source: [reproduction](https://github.com/contrastdata/lakeserve-benchmarks/blob/43e224774aa8688e0928db59f94e5f297a1dfcf3/REPRODUCE.md); [methodology](https://github.com/contrastdata/lakeserve-benchmarks/blob/43e224774aa8688e0928db59f94e5f297a1dfcf3/site/methodology.html).
15. [SECURITY.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/SECURITY.md); [public repository metadata](https://api.github.com/repos/contrastdata/lakeserve); [releases](https://github.com/contrastdata/lakeserve/releases).
16. [.github/workflows/check.yml](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/.github/workflows/check.yml); [ci/check.sh](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/ci/check.sh); [ci/README.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/ci/README.md); [check-run metadata](https://api.github.com/repos/contrastdata/lakeserve/commits/598b4aa6f64d7a0a35b08901b87c02390057b1a3/check-runs).
17. [LICENSE](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/LICENSE); [NOTICE](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/NOTICE); [bench/README.md](https://github.com/contrastdata/lakeserve/blob/598b4aa6f64d7a0a35b08901b87c02390057b1a3/bench/README.md)

---

**Attribution:** Contrast / contrastdata/lakeserve, Apache-2.0; Sail and upstream Apache attribution recorded in the project NOTICE. Benchmark claims belong to the Lakeserve team.
