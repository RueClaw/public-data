# XERJ (xerj-org/xerj)

**Repo:** https://github.com/xerj-org/xerj
**License:** Apache-2.0 engine; Unicode v3 notice; proprietary Query model components in releases have separate terms.
**Reviewed:** 2026-12-18 (UTC)
**Revision:** 4206aa77642eb823dd0dcada40050191ffd403b6; repository overview and targeted engine, API, storage, MCP, config and CI inspection. Latest observed release: [v1.0.0-rc.107](https://github.com/xerj-org/xerj/releases/tag/v1.0.0-rc.107), published 2026-12-13, metadata target aaaebb6d45e61eed8086aac099945d7e6f276c65, not reviewed HEAD.
**Verification:** Static only; anonymous public metadata and HTTPS acquisition. No installation, source execution, tests, accounts, devices, paid calls or service probes.
**Stack:** Rust 2021, Tokio/Axum, custom full-text/vector/storage crates, tonic gRPC, MCP bridge and embedded Console.
**What it is:** An integrated local-first search and agent-memory engine with folder ingestion and BM25/vector/hybrid retrieval. Its headline Query-1.5 facts model is a separate closed release capability, not reproducible from this public source.

## Verdict

⚠️ **Interesting: evaluate the open engine separately from the proprietary facts product.** Integrated ingestion/search/MCP and explicit security documentation are useful. Do not assume a complete Elasticsearch security replacement, an entirely open release binary, or power-loss durability for every acknowledged default-mode write.

## What It Is

XERJ serves coding agents, documents, logs and long-term memory. Autoindex converts supported files into searchable records; CLI/MCP return passages and code locations. Memory namespaces use reserved indices; Corpus Hub supplies reference corpora. It is a search service/tool bridge, not an autonomous general-purpose agent. [Product documentation][readme]

Query-1/1.5 turns questions into constrained programs over stored facts. Upstream explicitly says /_facts, --facts-model-dir and xerj_facts_ask are absent from public builds: release binaries from rc.101 add proprietary crates from a private tree. Training/evaluation data are not public yet. Auditing this engine does not audit those executors or establish model redistribution rights. [Release boundary][model]

## Stack

| Layer | Technology and consequence |
|---|---|
| Server | Rust xerj-server, Tokio/Axum REST and ES compatibility, tonic gRPC; one binary still has a broad surface. |
| Retrieval | Own BM25/postings, HNSW/quantization, query and rerank crates; not Lucene. |
| Persistence | WAL, version maps, memtables, immutable segments, flush/merge, snapshots, optional S3. |
| Agents | MCP bridge, source ingestion, namespace memory and Hub client; configured credentials and OS permissions define authority. |
| Intelligence | Neural embeddings or external proxy/reranking; proprietary facts bundle is distinct. |

Evidence: [workspace][manifest], [binary wiring][server], [engine coordination][engine].

## Key Features

- Unified text/vector/hybrid retrieval and memory reduce integration work; actual query semantics need workload-specific acceptance tests.
- Automatic ingestion is convenient but not a filesystem sandbox. Keep the data directory outside indexed roots: upstream warns an enclosing tree can index the service’s own storage.
- Hub corpora avoid rebuilding common indices. Signed provenance does not make retrieved content trusted instructions or license every code reuse.
- Explicit security stubs and transport caveats make evaluation easier, but disclosure is not proof of runtime enforcement.

Evidence: [workflow and caveats][readme], [security model][security].

## Architecture

A coding question goes from MCP client to authentication/index authorization, then retrieval over indexed files, returning passages to the agent. The agent still decides what to execute or copy. Ingestion separately passes through parsing, WAL append, in-memory publication and segment flush/merge. Retrieval success proves neither answer correctness nor durable ingestion.

API middleware classifies paths and body-named indices. An engine task-local visibility guard checks index resolution too. An absent guard allows internal work; detached tasks must explicitly propagate it, and other surfaces must authorize separately. This is defense in depth with a maintenance-sensitive boundary, not an isolation primitive. [Index guard][guard]

## Security, Privacy and Authority

1. **Safer defaults, dangerous convenience flag.** Fresh binds are loopback, auth is enabled and startup generates a local admin key. --insecure disables auth/TLS and makes reachable callers superusers. Off-loopback cleartext requires explicit opt-out. Restrictive CORS is not network isolation. [Authentication][auth], [configuration][config], [CORS][router].
2. **Scoped keys are not full Elasticsearch RBAC.** Per-key index grants are enforced, including reserved memory indices. Named-role storage is inert; field/document-level restrictions are not implemented. Unusable role descriptors can yield unscoped keys with broad ordinary-index access, not universal denial. Wildcard * explicitly reaches memory too. The documented _has_privileges stub answers true: do not use it as an authorization oracle. [Roles][rbac], [security details][security].
3. **TLS is listener-specific.** REST/ES 8080/9200 can terminate TLS; gRPC 8081 remains plaintext h2c, with startup guards requiring acceptance when exposed. Cluster control 9300 uses shared-secret authenticated plaintext, not per-node identity/mTLS. Use a separately verified encrypted boundary. [Transport][security].
4. **Local-first is conditional.** Auto-mode semantic indices may download an approximately 90 MB neural model; pin lexical mode to avoid this attempt. Configured embedding proxies, reranking, S3 and WAL forwarding can move content off-node. Console HTML references Google Fonts. No server telemetry does not mean no product egress. [Air-gap matrix][privacy].
5. **Feedback is separate outbound authority.** The air-gap table describes automatic Hub reviews as on, but inspected implementation requires stored opt-in for automatic sends. Explicit reports also recognize user-requested/YOLO modes. Disable feedback for strict policy; source instructions are not user consent to publish reports. No feedback was sent here. [Feedback gate][feedback].

Index contents, memories, snapshots, credentials and session imports are sensitive persisted data. Grant concrete index scopes, restrict file roots and egress, and treat returned passages as untrusted. This is not a comprehensive vulnerability audit.

## Resource and Cost Limits

Defaults include 64 concurrent searches, 512 MiB per-query accounting, 100 MiB HTTP bodies, 50,000 bulk actions, 10,000 result-window/mget entries and 65,536 aggregation buckets. The governor adds global memtable/cache budgets, memory admission and a 95% disk flood stage. These are meaningful controls, not hard total RSS or tenant quotas: cache accounting excludes scratch, mmaps, fragmentation and unrelated allocations; sampling is not instantaneous. Use OS/container limits and leave merge/WAL/snapshot headroom. [LimitsConfig][config], [governor][governor].

Lexical/local retrieval requires no paid API. CPU, RAM, disk, backups and optional object storage remain costs; external embedding/reranking has separate pricing and data policies. MCP result/token budgets do not cap an upstream agent’s total spend. No universal minimum RAM, throughput or cost guarantee was established.

## Persistence and Recovery

WAL precedes in-memory application; replay and per-entry verification protect against unsafe pruning, with corruption/torn-tail tests present. Default batched sync schedules fsync at 100 ms: acknowledgement can precede durable media. Process-crash recovery differs from sudden-power-loss recovery. Sync mode requests fsync before acknowledgement; async leaves writeback to the OS. Hardware/filesystem behavior still matters. [WAL][wal], [sync policy][config].

Snapshots build a sibling directory and commit after a durable manifest, rather than destructively overwriting the old snapshot. Paths are validated against data-dir/allowlisted roots, with a constrained Hub cache restore exception. Restore runs in a spawned task and is not simply cancelled by caller disconnect. This does not establish all-indices atomic rollback or a complete system/credential backup. Preserve the actual data directory and verify recovery before upgrades. Upstream warns rc.101 first writes upgrade format 4, unreadable by rc.100. [Snapshot implementation][engine], [format/directory caveats][readme].

## Tests, CI and Performance Evidence

CI defines format/Clippy, lockfile resolution, dependency audit, fuzz smoke, workspace tests, optimized release builds, ONNX coverage, ES-YAML, MCP/autoindex smoke and idle-budget checks. Source includes authorization, bounded-resource and WAL regression tests. None were run here. [Workflow][ci]

Anonymous exact-SHA metadata reported [CI run 49193804992](https://github.com/xerj-org/xerj/actions/runs/49193804992) completed/failure. Job metadata showed mostly null conclusions and one skipped job; it did not establish a failing test or diagnostic cause. Neither passing tests nor a particular source defect follows from that incomplete response.

Upstream advertises 2.7× fewer output tokens at 16/16 solved on a controlled reference-coding study, and 1,448/1,458 ES-YAML cases with zero failures—not universal API equivalence. Query-1’s 220 ms p50 and $42 CPU/million questions are workload/hardware/accounting-specific; its 160-question test is development-set-derived and gives the facts model each question’s records. Query-1.5 has different results, including 52 s first-question latency near 115,000 facts and weaker areas. These are author measurements, not reproduced findings; private model/data limits independent verification. [Claims and denominators][readme], [benchmark report][bench], [model limits][model].

[Public metadata](https://api.github.com/repos/xerj-org/xerj) on review date: 27,776 stars, 1,401 forks, 39 open issues/PRs (GitHub aggregate), last push 2026-12-18. These describe activity, not safety. Reviewed HEAD commit time was 2026-12-14 UTC.

## Comparison

| Need | XERJ | Alternative and tradeoff |
|---|---|---|
| Local code lookup | Ranked retrieval plus memory | [ripgrep](https://github.com/BurntSushi/ripgrep): simpler regex/literal lookup, no persistent semantic service. |
| Production search estate | ES-shaped bridge with gaps | [OpenSearch](https://github.com/opensearch-project/OpenSearch): established distributed-search ecosystem, JVM/operations overhead; still test migrations. |
| Vector-first app | HNSW alongside lexical ingestion | [Qdrant](https://github.com/qdrant/qdrant): focused vector service; code parsing/memory integration remain application concerns. |
| Small embedded text index | Full service/API/MCP stack | [SQLite FTS5](https://www.sqlite.org/fts5.html): less service surface; application owns ingestion and integrations. |

These are workload comparisons, not head-to-head benchmarks. Prefer simpler existing options when retrieval quality suffices.

## Self-Hosting Notes

Release workflow targets x86-64/AArch64 Linux GNU/musl, macOS and Windows. Source builds require Rust and platform build prerequisites; lexical retrieval requires neither JVM nor GPU. The release facts bundle cannot be rebuilt from this checkout. Verify checksums and component terms rather than blindly running a downloaded installer. [Targets][release], [build documentation][readme].

For a later authorized pilot, use non-sensitive representative data, explicit lexical mode or staged approved models, auth-on scoped credentials, loopback/private encrypted transport, OS resource limits and a separate data volume. Test the actual API subset, egress, permission refusals, restart and restore. No such pilot was performed here.

## License and Reuse

Public engine Apache-2.0 permits reuse subject to license/NOTICE, attribution and change-notice obligations. NOTICE identifies Unicode v3 data. Dependencies, models and Hub corpora need their own rights checks. Do not extend the root Apache badge to proprietary facts crates or assume rights to weights/training data. No upstream code was extracted. [License][license], [NOTICE][notice], [closed-component disclosure][model].

---
**Attribution:** xerj-org/xerj and The XERJ Authors; Apache-2.0 public engine with additional notices and proprietary release components as described.

[readme]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/README.md
[manifest]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/Cargo.toml
[server]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-server/Cargo.toml
[license]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/LICENSE
[notice]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/NOTICE
[model]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/docs/XERJ_QUERY_1_5.md
[security]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/docs/SECURITY_MODEL.md
[auth]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-api/src/auth.rs
[rbac]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-engine/src/rbac.rs
[guard]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-engine/src/index_guard.rs
[config]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-common/src/config.rs
[governor]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-engine/src/governor.rs
[wal]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-storage/src/wal.rs
[engine]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-engine/src/engine.rs
[privacy]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/docs/recipes/air-gapped-deployment.md
[feedback]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-hub/src/feedback.rs
[ci]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/.github/workflows/ci.yml
[release]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/.github/workflows/release.yml
[bench]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/benchmarks/query-1-2026-11/README.md
[router]: https://github.com/xerj-org/xerj/blob/4206aa77642eb823dd0dcada40050191ffd403b6/engine/crates/xerj-api/src/router.rs
