# Searchable (withoneai/forkable-searchable)

**Repo:** https://github.com/withoneai/forkable-searchable
**License:** MIT code; preserve copyright and permission notices. Bundled software and brand marks have separate terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** `4ca391fcb52c470485dc596ba959c6b00d060ddc`, root template; package version 0.3.0. Commit dated 2026-12-10, “Sync from withoneai/forkable@2648e07”.
**Verification:** Static source review only. No installation, source execution, accounts, paid calls, live application probes or benchmarks.
**Stack:** TypeScript, Hono, React/Vite, Drizzle, PostgreSQL/pgvector, optional PGlite, One Connect, MCP.
**What it is:** A forkable personal/work-tool search application that copies connected records into your database and exposes hybrid search and cited answers through a UI, CLI, REST and MCP.

---

## Verdict

⚠️ **Interesting — unusually complete local search engineering, not independent offline search or a proven hosted business.** The ingestion, freshness, identity consolidation, OAuth and recovery work is substantial. But real connectors and much of the intelligence depend on One and external model providers; broad consent, sensitive indexed content, no verified mirror CI and unmeasured operational costs keep this below deploy-candidate status. Pilot with a narrow account set before trusting confidential workloads.

## Identity and provenance

Anonymous GitHub API and HTTPS clone confirmed the public repository as **withoneai/forkable-searchable**, owned publicly by withoneai; the code copyright names **One Systems, Inc.** It is explicitly a rewritten mirror of the Searchable template in [withoneai/forkable](https://github.com/withoneai/forkable/tree/main/create-forkable/templates/searchable), not an independent product history. Contributions and issues are directed upstream. This review pins the mirror commit, not a moving upstream tree or the current npm CLI. Canonical URL and upstream-template searches in the public review/index material found no existing same-scope review. [readme] [license]

At retrieval on 2026-12-16, public metadata reported **70 stars, 8 forks**, last push **2026-12-10T18:10:59Z**. The mirror releases and open-issues endpoints returned empty arrays; Actions returned zero workflow runs. These describe the mirror only, not upstream activity or quality. The changelog associates its latest fixes with **create-forkable 0.7.4**, while this template's manifests remain **0.3.0**; those are different version surfaces, not a verified mirror release tag. [changes] [manifest]

## What It Is

Searchable addresses fragmented email, calendars, documents, chat and CRM context. JSON source profiles define list/hydration calls, paging, normalization and incremental strategies. Background jobs create searchable items, chunks and entity links; one database serves all interfaces. A useful distinction is that it owns an **index copy**, not the original tools, their authorization services or model inference. [readme] [engine]

The small MCP surface is intentionally attractive: a virtual index shell named `sh` and an `ask` tool, rather than a host shell. The UI adds explicit query chips, source freshness, person/company pages and reviewable consolidation. The no-key CLI sample is fixture-backed; the interactive sample can invoke an installed coding assistant for unrecorded questions. Do not generalize the scripted demo's no-egress claim to the interactive application. [readme] [chat] [local]

## Stack

| Layer | Technology and implications |
|---|---|
| Application | TypeScript pnpm workspace; Hono server; React/Vite UI; local CLI and MCP bridge |
| Persistence | Drizzle on embedded PostgreSQL 18.4 via pinned embedded-postgres 18.4.0-beta.17; external PostgreSQL supported |
| Retrieval | Full text, pg_trgm and pgvector; reciprocal-rank fusion and optional Jev reranking |
| Optional database | PGlite 0.6.3 plus pgvector; custom serialized wire-protocol bridge |
| Identity/access | One Connect upstream; own OAuth server for CLI/REST/MCP |
| Intelligence | Embeddings through One; TypeSafe/Jev; Claude through One or installed Claude Code/Codex |

Sources: [manifest] [core] [server] [hybrid] [pglite].

## Key Features: implementation versus claims

### Hybrid search is real; subsecond service is unverified

The implementation fuses keyword, vector and title rankings (RRF constant 60), filters by owner and deletion state, and applies recency/importance/entity boosts. It has relevance floors and keyword fallback, rather than merely relaying queries to an LLM. No benchmark was run to substantiate “usually in under a second”; provider latency, budget waits, corpus size and PGlite writer contention all affect this. [hybrid] [budget]

### Cited answers are helpful, not proof of correctness

Answer code bounds retrieved context, fences source text, extracts numbered citations and strips unknown citation numbers. Quote selection uses word overlap. This establishes a reference back to retrieved material, not semantic entailment for every sentence or resistance to all prompt injection. The hosted model path can retry uncited responses and has a five-round loop; local reasoning is limited to three rounds. Review evidence before acting on an answer. [chat]

### Search across tools, not literally every tool

Built-in profile packs cover a useful set of CRM, mail, calendars, documents and chat services, and the mapper can propose additional profiles. Availability still depends on One's catalog, granted accounts, provider pagination and source-specific semantics. “Every tool” is product positioning, not a demonstrated exhaustive connector guarantee. Matching and manual consolidation are implemented, but precision/recall on real identities was not measured. [readme] [engine] [guard]

## Architecture

1. A browser signs in through One, using either the shared default Connect app/broker or an operator-owned app.
2. The scheduler starts bounded source work. Profiles become requests through the centralized One call path; records are normalized, checkpointed, chunked and reconciled.
3. Postgres stores raw records, items, entities, embeddings, chats, settings and activity. Searches apply user-scoped filters before returning results.
4. UI, CLI, REST and MCP share the engine. Model answers receive retrieved excerpts, not blanket host-shell authority. [tokens] [scheduler] [engine] [hybrid] [chat]

This is a substantial monorepo, not a tiny connector wrapper. Its strengths are explicit state and failure handling; its costs are a large application/security surface and custom database/OAuth machinery requiring maintenance. The mirror is rewritten on sync, so preserve your own source history and track the pinned template/upstream relationship when upgrading. [readme] [oauth] [pglite]

## Security, Privacy and Authority

**Good controls in source.** The normal Node entry binds loopback. Request middleware checks Host/Origin and adds anti-framing, no-referrer and MIME protections. OAuth includes S256/resource handling and refresh-family revocation. Default One token pairs are AES-256-GCM sealed, with a separate key in Keychain or a restricted file; uncertain refresh outcomes are tracked rather than blindly replayed. URL imports have public-address checks and DNS-pinned connections. These are inspected controls, not a penetration-test result. [node] [security] [oauth] [tokens] [net]

**Read-only code is not narrow consent.** The Connect definition explicitly requests `ask: "everything"`; users can narrow access. Runtime guards deny known writes and unknown actions, using a manifest or catalog HTTP-method/title classification, with a GraphQL mutation check. That is meaningful defense in depth, but heuristic classification and trusted catalog metadata are not a provider-enforced read-only grant. Minimize actual upstream permissions and review imported profiles; a compromised server may inherit more authority than its normal search behavior needs. [ask] [guard]

**The local model boundary is deliberate but version-dependent.** Claude is invoked without tools and with strict MCP configuration. Codex is invoked with read-only sandbox, ignored user configuration/rules, disabled capabilities and no MCP servers; incompatible versions are refused. Temporary working directories, a 120-second process timeout and an 8 MB output cap reduce exposure. These flags do not make the CLI an offline model, and this static review did not verify installed CLI behavior. [local]

**Local storage is not local-only processing.** One sees connector and routed AI requests/responses. Embedders receive item chunks and queries; Jev receives priority/ranking/entity excerpts; answer models receive questions and search results. Installed Claude Code/Codex send prompts to their providers under the user's account. Browser logos and source-provided avatars add network requests. The default token broker also handles code-exchange/refresh payloads: it is a trust and availability dependency even though its implementation avoids storage and body logging. No telemetry does not mean no third-party disclosure. [privacy] [broker]

The indexed database and exported archive contain sensitive readable content; token sealing is not full database encryption. Same-user processes and machine compromise remain outside the protection offered by local file permissions. Do not expose the development server as a general multi-tenant service merely because it has OAuth and owner filters. No complete tenant-isolation audit, dependency-vulnerability audit or deployed-broker verification was performed. [portable] [pglite] [tokens]

## Data, Provider Costs and Resource Budgets

The MIT license removes a code-license fee, not One plan limits, model charges, provider terms, database storage or hosting costs. The default shared Connect app charges usage against its operator's plan; production forks are told to create their own app. Local coding-agent subscriptions are another inference entitlement, not free computation. Exact current pricing and commercial terms were not verified. [readme] [privacy]

The budget code models plan rates of 20/100/500 requests per minute, paces at 90%, reserves 25% capacity for foreground work, honors upstream throttling and persists quota-related state. Those constants are **implementation assumptions, not a current price quote**. Rate limiting is not a dollar/token spend cap, and retries, initial backfill, embeddings, classification and reranking all consume resources. [budget]

| Control | Observed boundary |
|---|---|
| Source concurrency | Default 4; configurable, not a machine-wide CPU/RAM quota |
| MCP/REST | Per-client in-memory buckets: nominal 600/minute, burst 200; browser session excluded |
| Embedding inputs | Provider batches, each text clipped to 24,000 characters; hash-based reuse; 1,536 dimensions |
| Answers | Context limits, bounded rounds, hosted request max_tokens 1,500; not a global daily spending cap |
| Local processes | 120-second timeout and 8 MB output cap per invocation |

Sources: [config] [rate] [embed] [providers] [chat] [local].

A float32 1,536-dimensional vector alone is 6,144 bytes: **100,000 vectors are about 614 MB decimal before index, tuple, text and duplicate-cache overhead**. This is arithmetic, not measured storage. Raw records, chunks, chats and activity add growth. No universal supported corpus-size, RAM or disk ceiling was established. Prefer ordinary PostgreSQL for concurrent workloads; PGlite serializes sessions and its documentation reports checks only up to 20,000 items, not an independently established capacity limit. [providers] [portable] [pglite]

## Persistence and Recovery

The indexer uses leases, per-page processing/checkpoints, stored cursors and reconciliation; resume behavior considers profile/fetch version hashes. Refused source access backs off at 1 hour, 6 hours, then daily, with connection changes and re-sign-in enabling earlier recovery. This is materially better than restarting every sync from scratch, but not proof that every provider delta token or deletion edge case is lossless. [engine] [recover]

Portable gzip JSONL export streams database rows and excludes sign-in material; per-person export applies ownership filters. Import targets empty storage, and users must sign in again. An archive is compressed, **not encrypted**. Engine switching does not migrate data by itself. Back up, protect archives and rehearse restore before upgrades; major embedded-Postgres changes need explicit export/migration planning. [portable] [readme]

PGlite has explicit single-process folder locks and a custom transaction-serializing wire adapter. This avoids known interleaving problems but introduces a maintenance burden: queries wait behind writes, cancellation/statement-timeout behavior differs, and lock/restart correctness deserves workload testing. The docs disclose these constraints rather than presenting WASM as a drop-in performance win. [pglite] [hybrid]

## Maturity, Tests and CI Evidence

The pinned tree contains **63 tracked files matching *test.ts**, plus many named server/CLI smoke scripts, fixtures, query-plan checks and recovery/security-oriented cases. The core package has a test script with ambient-database guards; the server package lists smoke commands but no generic `test` script. Consequently, a root recursive test command is not evidence that every server smoke runs. [core] [server]

No .github workflow directory was present in this mirror, and its anonymous Actions endpoint reported zero runs. Upstream CI was not assessed. Documentation reports successful PGlite tests and small-scale checks; these remain author-reported results. Nothing was installed or executed, so this review claims no passing build, tests, end-to-end sign-in, connector freshness, retrieval quality or measured latency. Source inspection is not certification.

## Comparison

| Option | Better fit | Tradeoff relative to Searchable |
|---|---|---|
| [Onyx](https://github.com/onyx-dot-app/onyx) | Evaluate for organization-wide search/assistant deployment | More enterprise-oriented operations and connector/permission questions; assess its current license/features separately |
| [Recoll](https://www.recoll.org/) | Local file/email keyword retrieval without this One/AI pipeline | Different ingestion scope; not a replacement for Searchable's CRM/identity/MCP assistant experience |
| Direct provider MCP integrations | Small number of tools where fresh remote reads matter more than a unified index | Less duplicated local data, but inconsistent cross-tool search and provider-specific latency/permissions |
| PostgreSQL full text + pgvector in an existing app | Teams that already own ingestion/auth and need a search component | Avoids adopting Searchable's opinionated One stack, but requires building the application plumbing |

These are architectural alternatives, not benchmark or feature-parity claims. For an offline-first requirement choose a genuinely local indexing/inference design; for a narrow personal pilot Searchable is more immediately coherent than assembling every layer yourself.

## Self-Hosting Notes

- Preserve the pinned source and lockfile; follow the documented Node/pnpm requirements. Installation includes platform database binaries and build hooks, which were not executed or supply-chain audited here. [manifest] [core]
- Start with the sample, then a small explicitly narrowed account set. Decide whether the default broker/operator dependency is acceptable; otherwise configure an owned Connect app. [readme] [ask]
- The default callback is pinned to localhost:52289. README explicitly says default One sign-in does not yet work on Replit and Bolt cannot run this database design. Do not read “forkable” as universal hosted compatibility. [readme]
- The Dockerfile is a One cloud-pod image that starts nothing by itself, not a turnkey production compose deployment. Own the TLS/proxy, authorization, backup and operational design before hosting it. [docker]
- Verify revocation, cross-user isolation, provider-cost ceilings, deletion propagation, corrupted/expired cursors and restore under your workload before production. Those are remaining acceptance tests, not completed checks.

---

**Attribution:** withoneai/forkable-searchable; One Systems, Inc.; MIT. Preserve MIT notices for reused code, PostgreSQL/other dependency notices and applicable font licenses. Brand marks are not granted as your own brand; replace them for a renamed fork. No source code was extracted. [license] [notices]

## Evidence

All source citations below are pinned to the reviewed commit. Public repository metadata was read anonymously from GitHub's repository, releases, issues and Actions APIs on 2026-12-16; counts can change.


[readme]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/README.md
[manifest]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/package.json
[license]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/LICENSE
[notices]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/THIRD_PARTY_NOTICES.md
[changes]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/CHANGELOG.md
[hybrid]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/search/hybrid.ts
[engine]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/engine/run.ts
[chat]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/chat/run.ts
[local]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/local-agent.ts
[privacy]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/docs/privacy.md
[ask]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/one.connect.ts
[guard]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/read-guard.ts
[security]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/security.ts
[oauth]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/oauth.ts
[tokens]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/default-connect.ts
[broker]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/connect-broker/src/broker.ts
[budget]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/one-budget.ts
[rate]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/rate-limit.ts
[config]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/config.ts
[scheduler]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/scheduler.ts
[embed]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/embed/index.ts
[providers]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/embed/providers.ts
[portable]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/data/portable.ts
[recover]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/engine/recover.ts
[pglite]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/docs/PGLITE.md
[core]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/package.json
[server]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/package.json
[net]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/packages/core/src/net-guard.ts
[node]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/server/src/node.ts
[docker]: https://github.com/withoneai/forkable-searchable/blob/4ca391fcb52c470485dc596ba959c6b00d060ddc/Dockerfile
