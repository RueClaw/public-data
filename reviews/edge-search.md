# Edge Search (renruyi/edge-search)

**Repo:** https://github.com/renruyi/edge-search
**License:** MIT; preserve copyright and permission notices; bundled third-party notices also apply.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `43f4ab8143b676da31bb87051f0246893f668bea` (v0.4.0 release commit; default branch `master`). Scope: core, memory/SQLite/sharded/segments backends, Worker HTTP/RPC/ingest, hybrid, manifests, tests, workflows and benchmark evidence.
**Verification:** Static source review only. Anonymous GitHub metadata and HTTPS clone succeeded. No installation, source execution, tests, benchmarks, deployments, service probes, accounts, paid calls or model downloads.
**Stack:** TypeScript; SQLite FTS5/D1/Durable Objects; R2 immutable segments; browser HTTP/CDN; optional Vectorize and Workers AI.
**What it is:** An embeddable full-text search family and deployable Cloudflare Worker, not Microsoft Edge browser search or a general web-search API.

---

## Verdict

⚠️ **Interesting — strong storage-aware engineering, not a blanket production or scale endorsement.** A shared search API, explicit approximation flags and immutable object-store indexes are valuable. Public-CDN exposure is correctly documented, but benchmark headlines mix local measurements, simulations and cost projections; v2 garbage collection, cache lifetime and authorization boundaries need deployment-specific work.

## What It Is

Edge Search targets catalog/job-board developers who want lexical search without an always-on search cluster. The same SearchIndex contract spans an in-memory index, SQLite FTS5, scatter-gather shards and two generations of R2 segments. Format v2 packs indexes and documents into immutable objects and runs queries either inside a Worker or in the browser against public HTTP objects. The latter removes search Worker invocations, not computation, downloads or storage operations. [S1–S3]

The repository owner is **renruyi**. The public API reported 115 stars, six forks, zero open issues and a last push of 2026-12-06T12:47:05Z at retrieval. Releases v0.3.0 and v0.4.0 were published December 3 and 6. These are activity observations, not correctness evidence; no npm installation or consumer deployment was verified. [M1–M3]

## Stack

| Layer | Implementation |
|---|---|
| Contract/analyzer | TypeScript schema, parser, BM25 helpers, filters, highlighting, cursors |
| Small indexes | Memory engine and versioned gzip snapshots |
| Database indexes | SQLite FTS5 through D1, Durable Object and node:sqlite drivers |
| Scale/read-heavy | Sharded scatter-gather; v1/v2 immutable R2 segments |
| Service | HTTP API, scoped bearer keys, service-binding RPC, Queues and cron |
| Optional semantics | Vectorize/Workers AI or supplied vectors, reciprocal-rank fusion |
| Tooling | pnpm lockfile; TypeScript, Vitest, Miniflare/workerd, Wrangler |

## Key Features

### One contract, deliberately different semantics
Weighted lexical ranking, typo expansion, prefix completion, filters, facets, geo, boosts and cursors are implemented, but backend interchangeability is not identical ranking or exactness. SQLite can extrapolate counts/facets and bound sorted candidate scans; sharded scores normally use per-shard statistics. Sharded failures may return `partial: true` by default. Callers must inspect exactness/partial flags rather than treating totals as authoritative. [S2, S4, S5]

### Format v2 is substantive engineering
The implementation combines compressed postings/columns, precomputed sort orders, hot headers, batched range reads, page caching and an inline CURRENT manifest. Small writes create immutable deltas, tombstone superseded IDs and conditionally publish a manifest. This is a plausible fit for read-heavy public catalogs with batched updates, not merely an R2 wrapper. [S3, S6, S7]

### Hybrid search is optional, not local-only
The hybrid layer combines keyword/vector candidates and rechecks fetched documents against filters and the configured tenant. Workers AI receives query/document text; Vectorize stores vectors and selected metadata. Supplied embeddings avoid that particular AI call, not the configured vector-store boundary. Keyword and vector writes are not atomic: keyword data is authoritative, vector mutations propagate asynchronously, and retry/reconciliation is necessary after partial failure. [S8, S9]

## Architecture

`core → backend → optional hybrid → Worker HTTP/RPC` is the main layering. `openConfigured` selects bindings and backend settings; clients can also embed libraries directly. Memory snapshots recover by rebuilding from the supplied source when missing/unusable. SQLite delegates durability to its backing service. Shards route IDs deterministically and merge results. Format v2 loads CURRENT, reads immutable segment ranges, executes a typed-array kernel, then hydrates document payloads. CDN mode wraps this same engine in a read-only HTTP store. [S2–S7, S10]

### Search quality: accuracy against an oracle is not human relevance
The older hand-judged evaluation is explicitly small: 60 job documents, 24 main queries and six first-letter-typo queries. Reported main NDCG@10 is 0.918–0.933 for memory/SQLite/sharded; Porter stemming lowers several scores. This is useful regression evidence, not multilingual or domain-general validation. Tokenization loses symbols in C++, C# and .NET; single-word synonyms and phrase/candidate limitations deserve corpus-specific evaluation. [S4, S11]

The v2 report claims 0.993 oracle NDCG@10, zero total/facet MAPE and exact sorts on a 198,646-job workload. The oracle is a programmed full-corpus ranking/reference evaluator: agreement measures implementation fidelity to that reference, not independent user satisfaction. The harness includes held-out and generated unseen queries, hashes and raw reports, which is better than latency-only marketing. However, the real corpus is gitignored and extraction requires an external source dataset; the checked-in suite alone does not reproduce those results. [S12–S14]

“Exact results” is not unconditional. V2 divides default 50,000 count/facet budgets across segments (minimum 1,000 each), can mark totals/facets approximate, and phrase verification filters a candidate list rather than proving exhaustive phrase recall. Read response flags and test broad queries, selective filters, adversarial phrases and deep pagination. [S3, S6]

### Performance: separate measured, calibrated and simulated
The source reports 2.36/7.15 ms local Zipf p50/p95 versus 5.49/53.24 ms Cloudflare-calibrated values, and roughly 232 ms calibrated strict-cold p50. These are not interchangeable with the 0.21–0.47 ms warm microbenchmarks. The browser CDN hit rate comes from a multi-user cache simulation; the very low per-million-query prices model traffic, fills, compaction and Cloudflare prices, not an independently observed production invoice. The 198k v2 real-corpus report does not demonstrate 100M-document v2 production service. [S1, S12–S14]

The reported Node memory test caps old-space at 96 MB and sums measured heap/ArrayBuffers. That is useful evidence for one workload, not equivalent to proving a Workers 128 MB isolate under concurrent requests, churn and all runtime overhead. No latency, cost or memory result was reproduced in this review. [S12–S14]

## Privacy, Auth and Authority

- **CDN mode is public-data publication.** Tokens, dictionary terms, filter/sort/geo columns and stored document fields can be downloaded. Removing fields only from returned search cards is insufficient. There is no Worker API-key gate on those object downloads. Private data needs private storage plus an authenticated server-side path. The README states this clearly. [S1, S3]
- **HTTP permissions are index/operation scopes, not row-level authorization.** SHA-256 key digests, scope checks and optional rate-limit bindings are present; no configured limiter means no rate limit. CORS is allowlist-configurable and is not authentication. Hybrid requiring one tenant value prevents a missing filter, but does not prove that a bearer-key holder owns the caller-selected value. Applications must derive tenant filters from trusted identity, not trust client JSON. [S8, S15, S16]
- **Service bindings are privileged capabilities.** RPC trusts the bound caller without API keys and exposes reads, writes, deletes, vector work and shard movement. Grant only to trusted Workers, not a generic untrusted plugin host. [S17]
- **Ingest has broader storage authority than the index scope suggests.** A write-authorized `/ingest` request supplies keys/prefix into the globally configured ingestion bucket; `listObjects` accepts supplied keys or lists an arbitrary prefix without an index-to-prefix policy. A scoped writer can import readable NDJSON from other staging prefixes into its own index. Separate buckets/services or enforce prefix policy before delegating keys. This is a static authority finding, not a tested exploit. [S16, S18]
- **Do not cache confidential HTTP searches as public.** With `cacheTtl > 0`, GET search uses a URL-only Cache API key and emits `Cache-Control: public`; authorization is checked before internal cache access, so this is not evidence of an unauthenticated internal-cache bypass. Nevertheless, private indexes should disable it or use an explicitly private, identity-aware cache policy. GET queries and request/object metadata also cross ordinary provider logging boundaries. [S16]

## Resource Bounds, Persistence and Recovery

Good local bounds include 10 MiB HTTP bodies counted from streamed bytes, paging limit 1,000, batched ingestion, a default 32 MiB shared page LRU, bounded dictionary cache and eight default manifest CAS attempts. These do not establish a global memory/CPU/request budget. V2 `upsert` materializes its iterable; concurrent index instances/calls multiply working sets; large facet cardinality and shard fan-out cost more. [S3, S6, S7, S15–S18]

Two v2 lifecycle details warrant attention:

1. **Parsed-segment cache is not visibly size/age-evicted.** `EngineCacheV2.segments` is a Map populated by segment ID; the inspected engine has explicit clear but no removal of superseded segments. Long-lived isolates observing repeated delta/compaction generations can retain parsed headers beyond the page-LRU budget. Size/evict it and test churn before relying on the bounded-memory headline. [S6]
2. **GC defaults to no retention grace.** `gcV2` snapshots one CURRENT manifest, lists unreferenced objects and deletes them with default `minAgeMs = 0`. Writers upload immutable objects before publishing CURRENT; readers may retain old manifests (default 2 seconds server-side, 60 seconds CDN client, plus external cache policy). Running GC concurrently can remove unpublished writer objects or objects still needed by old readers. Serialize lifecycle work and use a conservative grace/retention scheme; test race recovery. CAS protects manifest publication, not every lifecycle race. [S3, S7]

Keep the original ingest source and retained snapshots/generations. Stored-document export is useful but cannot recreate omitted indexed fields; compaction/migration likewise depends on retained source information. Queue retries converge for idempotent IDs but are not a global transaction or guaranteed point-in-time backup. Hybrid derived vectors require separate reconciliation. Neither restoration nor crash/race behavior was exercised. [S4, S9, S10, S18]

## License, Dependencies, Tests and Maturity

MIT permits commercial reuse/modification with notices and warranty disclaimer retained. THIRD_PARTY_NOTICES includes MiniSearch adaptation, SymSpell algorithm attribution, cyrb53 and ISC tinyqueue; inspect those notices when extracting code. No source code is copied into this review. [S19]

The “zero required runtime dependencies” phrasing is loose: `core/package.json` declares `stemmer` as a normal dependency and `text.ts` imports it statically, although choosing Porter analysis is optional. Workspace packages depend on core. A pnpm lockfile and release pack smoke tests are positives; this review is not a transitive vulnerability or registry provenance audit. [S20]

The checkout has 42 `*.test.ts` files across packages and bench, including contracts, v2 codecs/builders/store/relevance, sharded deadlines and Worker tests. CI describes Node 22/24 typecheck, lint, formatting, tests, Workers tests, build, relevance and tarball smoke checks. Its push branch filter is `main` while the public default branch is `master`, so default-branch pushes are not covered by that trigger; PR events still are. The separate tag release workflow runs checks, Workers tests and build. Anonymous Actions metadata reports a successful v0.4.0 Release run at the reviewed SHA; this is observed upstream status, not locally run verification or proof that every possible CI job ran. [S21, M3]

## Comparison

| Option | Better fit | Tradeoff relative to Edge Search |
|---|---|---|
| [MiniSearch](https://github.com/lucaong/minisearch) | Small in-memory browser/Node catalogs | Simpler scope; not this R2 segment/Worker lifecycle stack |
| SQLite FTS5 directly | Database-local search with modest feature needs | Less abstraction and custom index maintenance; application supplies ranking UX/facets/sharding |
| [Meilisearch](https://github.com/meilisearch/meilisearch) / [Typesense](https://github.com/typesense/typesense) | Dedicated search-service operations | Broader service-centric choice, but server capacity/operations rather than object-storage-only idle economics |
| [Pagefind](https://github.com/Pagefind/pagefind) | Static-site search | Simpler static publishing workflow; not a mutable catalog/database service |

These are architectural alternatives, not head-to-head benchmarks or license-equivalent substitutes. Recheck their current licenses and required features before adoption.

## Self-Hosting Notes

For a pilot, choose one backend explicitly and label results with exactness/partial flags. Public catalogs can evaluate CDN mode after field-level publication review; confidential catalogs should keep R2 private and wrap queries in trusted tenant authorization. Configure separate ingest storage boundaries, rate limits, cache policy and operation-specific keys; restrict service bindings. Start with bounded batch sizes and conservative GC retention, then exercise broad-query load, sustained churn, stale-client reads, concurrent writers and recovery. Judge relevance on your own corpus and measure cold/warm tail latency plus total provider costs. Do not select it solely from the “100M+” or “10,000× cheaper” headlines.

## Evidence

All S citations are pinned to the reviewed revision; metadata is a retrieval-time observation.

- **S1:** [README.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/README.md)
- **S2:** [packages/core/src/types.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/core/src/types.ts); [packages/worker/src/open.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/worker/src/open.ts)
- **S3:** [packages/backend-segments/src/v2/index.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/src/v2/index.ts); [packages/backend-segments/src/v2/client.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/src/v2/client.ts); [packages/backend-segments/src/v2/store.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/src/v2/store.ts)
- **S4:** [docs/limitations.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/docs/limitations.md)
- **S5:** [packages/backend-sharded/src/sharded.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-sharded/src/sharded.ts)
- **S6:** [packages/backend-segments/src/v2/engine.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/src/v2/engine.ts)
- **S7:** [packages/backend-segments/src/v2/builder.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/src/v2/builder.ts)
- **S8:** [packages/hybrid/src/hybrid.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/hybrid/src/hybrid.ts)
- **S9:** [packages/hybrid/src/embedder.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/hybrid/src/embedder.ts); [docs/hybrid.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/docs/hybrid.md)
- **S10:** [packages/backend-memory/src/open.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-memory/src/open.ts)
- **S11:** [docs/relevance.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/docs/relevance.md)
- **S12:** [bench/visajobs/README.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/README.md); [bench/visajobs/oracle.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/oracle.ts)
- **S13:** [bench/visajobs/run-v2.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/run-v2.ts); [bench/visajobs/verify-memory.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/verify-memory.ts); [bench/visajobs/cost-model.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/cost-model.ts)
- **S14:** [bench/visajobs/results/v2-wave2-comparison.json](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/bench/visajobs/results/v2-wave2-comparison.json)
- **S15:** [packages/worker/src/auth.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/worker/src/auth.ts); [packages/core/src/request.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/core/src/request.ts)
- **S16:** [packages/worker/src/http.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/worker/src/http.ts)
- **S17:** [packages/worker/src/index.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/worker/src/index.ts)
- **S18:** [packages/worker/src/ingest.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/worker/src/ingest.ts)
- **S19:** [LICENSE](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/LICENSE); [THIRD_PARTY_NOTICES.md](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/THIRD_PARTY_NOTICES.md)
- **S20:** [packages/core/package.json](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/core/package.json); [packages/core/src/text.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/core/src/text.ts); [pnpm-lock.yaml](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/pnpm-lock.yaml)
- **S21:** [.github/workflows/ci.yml](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/.github/workflows/ci.yml); [.github/workflows/release.yml](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/.github/workflows/release.yml); [packages/backend-segments/test/v2-builder.test.ts](https://github.com/renruyi/edge-search/blob/43f4ab8143b676da31bb87051f0246893f668bea/packages/backend-segments/test/v2-builder.test.ts)
- **M1:** [Repository metadata](https://api.github.com/repos/renruyi/edge-search).
- **M2:** [Releases](https://github.com/renruyi/edge-search/releases).
- **M3:** [v0.4.0 Release run](https://github.com/renruyi/edge-search/actions/runs/47651198019).

---

**Attribution:** renruyi/edge-search and edge-search contributors; MIT, with third-party notices.
