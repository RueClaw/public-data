# workerd (cloudflare/workerd)


**Source:** https://workerd.dev/

**Repo:** https://github.com/cloudflare/workerd

**Author:** Cloudflare and workerd contributors

**License:** Apache-2.0; commercial use and modification permitted subject to notice, attribution and other terms; dependency licenses still apply.

**Reviewed / retrieved:** 2026-12-04 UTC

**Revision:** 2358d16361402f5f378d05940fdda4a46e5e8df7, also public tag v1.20261202.1. Scope: README, LICENSE, build manifests, Docker/Kubernetes guidance, CLI translation, sampled cluster storage/leadership/authentication code and tests, CI and linked site documentation.

**Verification:** Static only. No installs, source execution, accounts, paid calls, cluster probes, failover tests or benchmarks.

**Stack:** C++, Rust, V8, KJ/Cap’n Proto, SQLite, JavaScript/TypeScript, Bazel; Tokio in cluster code.

---

## Verdict

⚠️ **Interesting: credible self-hosted Durable Objects, not a turnkey private Cloudflare.** This is the actual Cloudflare workerd repository, not an unrelated product inferred from its name. Distributed mode has concrete bucket-backed leadership, persistence and recovery code, but is explicitly experimental, shares one trust domain, and puts object-store latency on the write path. Pilot trusted applications; do not treat the runtime alone as a hostile-code sandbox or assume every Workers service migrates unchanged.

## What It Is

The canonical site links to cloudflare/workerd, whose pinned README independently describes the same self-hosted distributed Durable Objects product. It runs JavaScript/WebAssembly Workers and named single-threaded objects with per-object SQLite state. Suitable domains include collaborative rooms, per-user state and agent memory/schedules—not a built-in AI model service. It is also the runtime underlying Wrangler local development. [README][readme]

One instance persists locally. Several instances can share a bucket and forward calls to each object’s leader. Removing a separately operated consensus service does not remove coordination: correctness now depends on the bucket’s conditional writes, consistency and availability. A cluster is an application trust domain, not an account platform, multi-tenant scheduler or managed ingress. [Guarantees][guarantees] [Limitations][limits]

## Stack

| Layer | Technology / responsibility |
|---|---|
| Execution | V8; C++ API/JSG and I/O layers; JavaScript/WebAssembly |
| Server/control | Rust CLI/server modules; Cap’n Proto configuration/RPC; Tokio |
| State | Per-object SQLite; local disk or bucket-backed frames and snapshots |
| Coordination | Conditional writes, instance leases, per-object fencing epochs |
| Packaging | npm binaries; non-root distroless Docker; Kubernetes/systemd samples |
| Build | Bazel with V8, Rust, Node and Python dependency/toolchain definitions |

Evidence: [source layout][layout], [build modules][build], [cluster entry point][cluster-code], [Docker][docker].

## Key Features

### Stateful actors

Each named object owns state and can handle HTTP/RPC, alarms and WebSockets with synchronous SQL/KV access. Idle objects can leave memory while data persists. Hibernation can retain sockets while an object sleeps, but migration between leaders closes them: clients reconnect. Single-threaded execution does not eliminate interleaving across awaits or make client retries exactly once. [Overview][overview] [Compatibility][compat]

### Qualified Workers compatibility

Workers, Durable Objects and Facets are listed as supported. KV, Queues, D1, R2, Workflows, cron, assets, cache, secrets, rate limits and dynamic/Python Workers have experimental qualifications. At this revision the Wrangler cluster path rejects kv_namespaces and queues, with an explicit test. Lower-level cluster KV tests do not establish support for this deployment frontend. [Translator][wrangler] [Translator tests][wrangler-tests]

Workers AI, Vectorize, Browser Rendering and other managed services are absent. Secrets Store reads environment values at startup; rate-limit counters are per-instance memory, not global quotas. Unsupported Wrangler fields currently fail startup. The announced move toward worker.config.json is future work, not delivered functionality in these docs. Cap’n Proto exposes capabilities unavailable through the Wrangler frontend. [Compatibility][compat] [Limitations][limits]

### Concrete distributed implementation

Rust modules separate bucket adapters, lease keeping, leadership, capture/log/snapshots, deployment and alarms. LeaderRecord tracks node, epoch and last opened epoch; interrupted recovery can resume from the last opened state. Each epoch writes a separate prefix. Acknowledgement requires upload and a fresh leader-record ownership check. [Leadership][leadership] [Leader persistence][leader]

## Architecture, Persistence and Recovery

1. Requests run locally or forward to the object’s leader.
2. Conditional create/compare-and-swap selects an owner. Instance leases default to roughly 20 seconds; documented clock skew against the bucket must remain within two seconds.
3. SQLite page frames upload to epoch-specific logs, compacted into snapshots. Output gates hold responses and externally visible effects until durability proof exists.
4. Takeover restores the last opened epoch from the bucket. Stale leaders write into old prefixes and must not acknowledge after losing ownership.
5. SIGTERM drains and hands off objects (eight-second default); SIGINT/crash waits for lease expiry. Supervision must restart self-fenced processes. Alarms move with durable state, with bucket hints for discovery. [Guarantees][guarantees] [Cluster code][cluster-code] [Leader persistence][leader]

These are documented guarantees supported by implementation, **not independently established fault-tolerance results**. Required storage semantics include conditional create/overwrite and read/list-after-write consistency. Startup tests conditional behavior and refuses unsuitable stores. S3/R2 use conditional headers; GCS requires the gs:// adapter and generation preconditions. “S3-compatible” alone is insufficient. [Guarantees][guarantees]

A bucket outage affects both durability and coordination; adding runtime replicas does not repair it. New instances do not rebalance existing hot objects, and one object remains a serial bottleneck. Standalone local state is not automatically imported into cluster mode. Recovery is not a backup policy: separately protect against deletion/corruption and test restoration. The Kubernetes sample warns its single RustFS demo bucket has no redundancy and losing its volume loses cluster state. [Limitations][limits] [Kubernetes][kubernetes]

Requests that might have executed are not blindly replayed after leader failure. Known-safe/moved calls can be retried; streamed bodies cannot simply be resent. Use stable operation IDs and application deduplication for retryable mutations. [Guarantees][guarantees] [Compatibility][compat] [Integration tests][integration]

## Deployment, Authentication and Trust

- **Not a hostile-tenant sandbox.** Bindings restrict normal access, but the project explicitly disclaims hardened isolation. Put malicious/untrusted code in a VM or another secure outer sandbox; do not mix mutually distrustful tenants in one cluster. [Security][security]
- **Separate ingress and peer RPC.** Wrangler HTTP is plaintext; terminate TLS and implement user authentication/authorization in a proxy or Worker. There is no supplied user-account system. Unauthenticated /ready lives on the cluster port, not the Worker listener. [Security][security]
- **Authentication is not encryption.** A shared-key MAC covers destination instance/address, timestamp and nonce with replay checks. It authenticates connection setup, not subsequent messages’ confidentiality/integrity. Key holders have cluster-wide authority. Use a protected private network or encrypted overlay and firewall the port. Rejection of literal public IPs does not protect wildcard listeners or arbitrary hostname routing. Key rotation requires stopping all instances. [Security][security] [RPC implementation][rpc-auth]
- **Bucket credentials are code-execution authority.** They can read/change state and publish Worker code used on startup. Scope credentials to one cluster bucket/prefix and deliberately configure supported short-lived credentials and rotation. [Security][security]
- **Application checks remain necessary.** Never use client-controlled Host as unchecked authorization identity. Trust forwarded-protocol headers only behind a replacing proxy. Wrangler outbound fetch/TCP defaults to public addresses, but Cap’n Proto network bindings can expand that boundary. No blanket CORS policy or comprehensive application-validation audit was established. [Security][security] [Compatibility][compat]

## Privacy and Cost

Self-hosting controls runtime/state placement, but bucket providers, collectors and outbound services remain data recipients. Telemetry can contain URLs, object IDs, console payloads and exception stacks. Opt-in NDJSON export writes local/bucket files; OTLP sends to a configured collector. Restrict destinations and retention; files are not automatically deleted. Trace sampling does not suppress untraced invocation logs. Overflow/failure drops telemetry without retries, and shutdown does not flush it, so it is not a lossless audit trail. [Telemetry][telemetry]

Apache-2.0 is not a hosted-service fee schedule. Budget compute, storage/operations, networking, load balancing, backups, observability and operations. Acknowledged mutations require bucket interaction; idle agents save runtime memory, not all infrastructure expense. The overview’s roughly half-second write observation from Los Angeles VMs and telemetry throughput-loss examples are author measurements with limited workload detail—not reproducible performance or price guarantees. No live cost estimate was obtained. [Overview][overview] [Telemetry][telemetry]

## Maturity and Verification

Anonymous GitHub metadata reported 9,444 stars, 853 forks and 571 open issues/PRs combined; activity is not a quality score. Latest release v1.20261202.1 was published 2026-12-03 and its public tag resolves to the reviewed SHA. Commit date: 2026-12-02. [Metadata](https://api.github.com/repos/cloudflare/workerd) [Release](https://github.com/cloudflare/workerd/releases/tag/v1.20261202.1)

The repository has cross-platform Bazel CI with debug/ASAN configurations and separate WPT, coverage and scanning workflows. Static inspection found 23 test-named files under the cluster directory, not 23 executed tests. Sampled tests handle unknown conditional-write outcomes; the integration harness uses fake S3 and multiple processes for forwarding, takeover, rollout and recovery. It explicitly distinguishes cases covered only by simulation from real binary/SQLite cases. This is useful coverage evidence, not proof against real provider faults. [CI][ci] [Bucket tests][bucket-tests] [Integration tests][integration]

No CI result for this SHA was independently verified. No suite, benchmark, vulnerability audit, image signature verification or recovery drill was run. Mature Workers runtime lineage must not erase the explicit experimental status of self-hosted clustering/services. Documentation guarantees exceed what this static review can independently validate.

## Comparison

| Option | Best fit | Tradeoff |
|---|---|---|
| Self-hosted workerd | Trusted Workers/DO apps needing infrastructure control and native runtime behavior | Own ingress, isolation, bucket correctness, latency and recovery; experimental clusters |
| [Managed Cloudflare Durable Objects](https://developers.cloudflare.com/durable-objects/) | Managed placement, operations and integrated services | Provider dependency and managed pricing; not self-hosted |
| [Open Orange](https://github.com/rivet-dev/open-orange) | Workers compatibility atop Node/Rivet Actors | Different runtime/compatibility/isolation boundaries; [existing review](open-orange.md) |
| Single-instance workerd | Local development or bounded trusted stateful services | Simpler, but local process/disk availability rather than distributed failover |

Conceptual comparison, not a benchmark. Prefer managed DOs for lowest distributed-systems operating burden; pilot workerd when self-hosting justifies owning these responsibilities.

## Self-Hosting Notes

Pin release/image versions. Docker is non-root and distroless without shell/package manager or esbuild: prebundle and set no_bundle true. Persist the data directory explicitly; naming /data alone is not a host-volume mount. Apply resource limits and outer isolation independently of capability bindings. [Docker][docker]

A pilot needs a consistent bucket, protected peer network, scoped credentials, TLS/auth ingress, restart supervision, health checks, graceful termination and compatible configurations. Test bucket outage, clock skew, failed uploads, leader death, duplicate retries, reconnects and backup restore before production acceptance. Do not treat the sample’s single-volume storage as HA. These are recommendations, not performed actions. [Cluster guide][cluster-guide] [Kubernetes][kubernetes]

## Source Provenance

Anonymous HTTPS succeeded for the site, docs, repository/metadata and release. The landing page is a JavaScript shell; its bundle was read as text, not executed. Its canonical URL is https://workerd.dev/ and bundle/docs identify cloudflare/workerd. No publication/update date was displayed in sampled site pages; retrieval date is 2026-12-04 UTC. Public reviews and repository index contained no prior canonical-source review.

SHA-256 of raw retrieved bytes:

| Document | SHA-256 |
|---|---|
| https://workerd.dev/ | de959663c6a2efb402b714db95fabcc6e8dd4369724426ebc853b747f68b037b |
| https://workerd.dev/assets/landing-BdWOdlRK.js | c85da0b74b503cdd41547aebf29a0d370c2674a6222d1cac8b22c34717da6674 |
| Security | 788edaa3fb0655a3215cf04daa3ba8a766785303ace5bf348ed67ee164476c2d |
| Guarantees | bdf2ba964003597114e686b47f765cebb400183cac0eb7aff05b7b1e58c22a20 |
| Limitations | a5efcb4dfce76d470b22ec826fed9d55875e98723661520f943be7a2624ae507 |
| Cluster guide | b5c2c42690caad4893acc018d1fca7e4b9fdb6f01ec9ad145d8d8b0100f42b41 |
| Compatibility | 06454be1a91471bbe0f1e093d6c4904708f4b2b70046e15d9dc7f578d7f72033 |
| Telemetry | ef991302d311b04005307d233cde3af83b9d80daa15e81fce4b20f0add343354 |

---


**Attribution:** Cloudflare and workerd contributors, cloudflare/workerd, Apache-2.0. Independent analysis, not a runtime reproduction or Cloudflare endorsement.

[readme]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/README.md
[layout]: https://github.com/cloudflare/workerd/tree/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd
[build]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/MODULE.bazel
[cluster-code]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cluster/cluster.rs
[leadership]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cluster/leadership.rs
[leader]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cluster/leader.rs
[wrangler]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cli/wrangler.rs
[wrangler-tests]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cli/wrangler-test.rs
[rpc-auth]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/server/cluster.rs
[bucket-tests]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/cluster/bucket-test.rs
[integration]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/src/workerd/server/tests/cluster/cluster-test.mjs
[ci]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/.github/workflows/test.yml
[docker]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/docker/README.md
[kubernetes]: https://github.com/cloudflare/workerd/blob/2358d16361402f5f378d05940fdda4a46e5e8df7/samples/kubernetes/README.md
[overview]: https://workerd.dev/docs/
[security]: https://workerd.dev/docs/security/
[guarantees]: https://workerd.dev/docs/guarantees/
[limits]: https://workerd.dev/docs/limitations/
[compat]: https://workerd.dev/docs/cloudflare-compat/
[telemetry]: https://workerd.dev/docs/telemetry/
[cluster-guide]: https://workerd.dev/docs/cluster/
