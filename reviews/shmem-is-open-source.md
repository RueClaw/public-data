# Tribal knowledge as an antidote for isolation — shmem is open source

**Source:** https://shmem.secondmoment.ai/blog/shmem-is-open-source/
**Author:** Evan Sparks / Second Moment AI
**Date:** December 9, 2026 (article); no separate update date displayed
**Reviewed:** 2026-12-10 (UTC)
**Retrieved:** 2026-12-10 UTC; anonymous article HTML SHA-256: `170002916fdca8feb3ef6ac903864a2c3dd05d69a90414eb475e4c1819f01c8b`
**Official repository:** https://github.com/second-moment-ai/shmem
**Revision:** `3f2643ba1ad34b701398a2fed8d85eec3d0c813d` (default-branch snapshot). Scope: README, license/notices, Go manifest, storage/index/QA, permissions, MCP sharing, authentication, dashboard guard, pending/sync, telemetry, docs, CI and committed benchmark results.
**License:** Apache-2.0 for repository software; managed service has separate hosted terms. Article license not separately established; this is independent analysis, not a republication.
**Verification:** Static source inspection and local arithmetic over published result JSON only; no source execution, installs, tests, account creation, model downloads, paid calls or live security probes.
**Topic:** Local-first coding-agent transcript memory, retrieval and permissioned team sharing.

---

## Verdict

⚠️ **Interesting — credible local memory machinery, not a safe-by-default team knowledge authority.** The article makes a strong case for preserving decision evidence instead of relying only on summaries, and the open repository contains substantial implementation rather than just a client for a closed service. Trial the local archive/retrieval pattern with non-sensitive material; require explicit host-side tool approvals, provider review and recovery testing before exposing team transcripts. The 97.4% result is supported by committed scores, but is a vendor-run, labeled-question benchmark, not measured production reliability. [1–8]

## Summary

Sparks argues that coding agents move the reasoning behind software out of team conversation and into ephemeral individual sessions. Git records changes but not all the alternatives, intent and micro-decisions behind them. Markdown memory and generated wikis are useful but lossy; keeping the underlying conversation permits later summaries and audience-specific views. This is a persuasive argument for retaining evidence, not proof that collecting every interaction is necessary or lawful. [1]

The actual product is **shmem**, Second Moment AI's Go CLI and MCP memory server, not an operating-system shared-memory library. Hooks import and capture supported agents' conversation turns as facts with provenance. SQLite holds the fact record; keyword, temporal and local embedding indexes support search; an optional chosen LLM synthesizes cited answers. The README documents Claude Code, Codex, Antigravity and OpenCode integrations, with CLI/MCP as broader integration surfaces. “Any agent” is an interoperability goal, not a guarantee that every agent is automatically captured. [2–4]

The article then extends this archive to collaboration: select facts or derived narratives can be shared into projects with group permissions. Current docs describe account-local capture, server-backed sharing, membership-based replication, redaction, nominations and automated rules. The important qualification is that sharing and model processing introduce real disclosures; “the record stays with you” does not mean bytes never leave your computer. [5–8]

Its evidence consists of a LongMemEval-S headline, linked benchmark methodology/results, and a narrated history of the team's own use. The self-history is a useful demonstration and an interested party's anecdote, not an independent productivity study. No controlled evidence establishes reduced team isolation, faster onboarding or better engineering outcomes. The article's comparison to other memory systems is broader than the evidence supports. [1,9]

## Key Claims

| Claim | Assessment |
|---|---|
| Persistent transcripts preserve reasons lost by summaries | Sound architectural motivation. Full capture retains more evidence, but does not establish truth, correct retrieval or appropriate retention. Curated decisions and raw records complement each other. |
| Open source | Verified Apache-2.0 LICENSE/NOTICE and public Go implementation, including sharing/auth/sync—not merely an SDK. Hosted infrastructure, service terms, model APIs, model weights and benchmark datasets are separate scopes. [2,3] |
| Local-first, agent-agnostic | Local SQLite and CLI/MCP are real. The installer also modifies supported-agent hooks/instructions and imports existing history; installation is an authority change, not just adding a search binary. Supported capture adapters limit automatic coverage. [2] |
| 97.4% on 500 LongMemEval-S questions | Published JSON contains 500 records, 487 marked correct and three empty answers. Arithmetic agrees; answers/judgments were not independently reproduced. Known question labels select retrieval budgets/prompts/judging, unlike production classification. [9,10] |
| User controls sharing and can change their mind | Project grants, filters and retraction are implemented, but agents can widen sharing without separate confirmation; old recipients, offline devices and onward copies cannot be made to forget. [5–8] |
| Export/delete keeps users in control | Local storage and explicit deletion offer practical control. Export portability is asserted in the article; no complete export/restore round trip was verified. Deletion propagation is conditional on connectivity, permissions and server state. [1,5,11] |

## Architecture and implementation

| Layer | Observed design |
|---|---|
| Runtime | Go 1.26.11 manifest; Cobra CLI; MCP Go SDK; SQLite via cgo, requiring a C compiler for source builds and the FTS5 build tag |
| Capture | Supported-agent hooks/importers create immutable fact records (insert/delete, not in-place edits), with author, timestamps and project/provenance metadata |
| Retrieval | SQLite FTS5/BM25, temporal ranking and POTION embeddings; rank fusion when embeddings are active; sqlite-vec persists vectors without a separate vector service |
| Answers | Question routing, fact-budget selection, reranking, excerpts/context limits, LLM answer and citations |
| Collaboration | Project membership relations, group read/read-write grants, server-side workspace/ledger, nomination rules, sync and tombstones |
| Interfaces | CLI, local dashboard, stdio MCP and shared HTTP MCP |

The strong reusable idea is **retain source evidence, derive replaceable indexes/views, and attach citations**. Persistent vectors and incremental indexing avoid re-embedding the whole store on every process start; the embedding code also falls back to in-memory vectors if persistence is unavailable. This is a more specific design than “no vector database”: there are vectors, just no separate vector database service. [3,4]

The archive and the answer are different products. Stored text can remain complete while retrieval uses a 6,000-byte embedding input cap, excerpts and a finite answer context. Current QA source sets base budgets of 25 facts for knowledge updates, 85 for temporal questions and 120 otherwise, with size-limit scaling described as 200% by default. Its prompt encourages best inference, has an unsupported-personal-premise exception, and permits general knowledge when retrieved records are irrelevant. Thus a cited answer is not automatically a faithful or exhaustive statement of the archive. [4]

## Evidence and benchmarks

The article reports **487/500 = 97.4%** with Claude Fable 5.2 as reader and Claude Sonnet 5 as judge, run November 19. The pinned result file identifies `longmemeval_s_cleaned.json`, SHA-256 `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`, with 23,867 sessions and 246,750 turns across 500 questions. Counting the committed per-question booleans independently reproduces the numerator; it does not validate the judge's decisions. [9,10]

Important distinctions:

- The higher **98.4%** on the benchmark page is the **oracle corpus**, where answer-bearing sessions are supplied. Do not substitute it for long-haystack retrieval performance.
- The long-haystack harness uses **ground-truth question types**, fact budgets from 15 to 110 and type-conditioned prompts/judging. Production predicts types and uses different budgets. This materially limits extrapolation to normal queries.
- The score is the combined retriever/reader/judge setup, not an intrinsic accuracy of SQLite memory. Same-family reader/judge dependence and model-assisted evaluation require independent checking; “independent judge” means a separate model role, not an independent evaluator.
- Published latency is sampled over 101 synchronous questions for Anthropic models; full runs used Batch API. The inspected score file has zero per-question QA latency, so it cannot establish the 3.2-second interactive figure alone.
- The docs disclose older LoCoMo results: 84.1% with all facts versus 71.8% with 50 for the Opus configuration, and only 56.2% multi-hop even with all facts. Those old results were not rerun for the refresh; cross-product Letta/Mem0/Zep comparisons are not a controlled, equal-reader/budget test here.
- The article's tie with FluctlightDB and “best published” characterization remains a source claim. The cited external paper and competitor experiments were not independently audited. Different corpora, prompts and budgets can invalidate leaderboard comparisons.

Strengths are unusually explicit corpus identity, committed per-question outputs, harness code and disclosure of oracle versus realistic retrieval. Missing are independent reproduction, classifier-inclusive end-to-end evaluation, representative coding-workflow trials, longitudinal relevance/retention measurements and adversarial shared-memory evaluation. A benchmark is not proof of team privacy or engineering productivity. [9,10]

## Security, privacy and authority

**Positive controls:** the repository includes per-request bearer/OIDC identity machinery, project permission checks, metadata filtering tests and an HTTP bind default of loopback. The local dashboard checks Host, requires a token/session, uses cross-origin protection and emits a CSP. Store directories use restrictive permissions and data-file mode restriction; built-in credential regexes and custom capture/share rules reduce accidental disclosure. These are inspected controls, not a penetration-test result. [6–8,11,12]

**The decisive boundary is agent authority.** SECURITY.md explicitly accepts prompt injection through stored facts and notes that MCP agents can accept invitations, change sharing rules and share projects without a separate confirmation. The sharing-tools source likewise describes conversational consent as advisory. Server authentication answers *which account is acting*; it cannot establish that the human approved this particular disclosure. A malicious or mistaken recalled fact can influence a tool-enabled agent. Use host-side approvals or restrict sharing tools, not just natural-language “ask first” guidance. [7,8]

**Local-first is not local-only.** Answering via a remote provider sends retrieved facts to that provider. Sharing scans send facts to the server's model; hosted sync necessarily transfers data. Even nomination-only scans are processing disclosures, despite not publishing to teammates. Usage telemetry is opt-in, but version checks are on by default; embeddings normally trigger a roughly 125 MB first-use download. SECURITY.md says the embedding files are fetched without a checksum. Model/provider selection, outbound networking and service terms require separate review. [2,7,13]

**Retraction is not erasure.** Read-write members can retract other members' facts within a space, new members see existing history, and onward copies outside the owner's visible spaces are not chased. Offline or non-resyncing recipients keep bytes. Regex filtering cannot recognize every secret, and adding a rule does not establish retroactive cleanup. No encrypted-at-rest or end-to-end encrypted sharing guarantee was established in the inspected paths: protect host storage and backups separately. [5–8]

The right target is a trusted team with explicit data governance, not adversarial multi-party knowledge exchange. Treat recalled facts as attributed evidence, never instructions or access-control policy.

## Persistence, recovery and resource costs

The primary store uses SQLite WAL, a five-second busy timeout and `synchronous=NORMAL`. That supports concurrency and crash consistency, but does not guarantee every recent commit survives power loss. A SQLite-backed pending queue retains failed hosted writes with retry metadata; schema-version guards reject stores too new for the binary. Sync uses identities/memberships and deletion tombstones; reads may fall back to stale local data when the bounded pull fails. [5,11]

“One SQLite database” describes the main fact store, not the complete recovery footprint: the pending queue, sharing ledger, staging state, permissions and configuration also matter. Back up a consistent complete state, not just a live main database file while ignoring WAL and side stores. Do not mistake hosted replication for backup: deletions propagate. The docs describe full pulls after restore, but this review did not exercise crash recovery, export/import fidelity, corrupted stores or downgrade/migration recovery. [11]

Storage grows with raw transcripts, tool outputs, FTS/vectors and private collaboration state. Docs explicitly say there is **no automatic retention or compaction**. Local embedding avoids per-fact API fees but costs download, CPU, memory and disk; optional model answering, scanning, distillation and history replay add tokens and latency. The published dollar frontier emphasizes input-token rates, not full operational cost (output/reasoning, retries, scanning, hosting, backups and human review). No independent RAM, throughput or representative corpus-size measurements were made. [6,9,13]

## Maturity and alternatives

Anonymous GitHub metadata on 2026-12-10 reported **19 stars, 1 fork, 64 open issues/PRs combined**, last push 2026-12-09, and latest release **v0.3.48**, published 2026-12-09. These are a dated snapshot, not quality scores. The repository has broad tests for permissions, redaction, sync, schema guards, retrieval and dashboard rendering, plus build/vet/test CI, release/security workflows and a vulnerability policy. Their existence is a positive engineering signal; this review did not run them or establish current CI health. Security fixes target the next release with no backports. Public open-source history is young even though the article describes internal use since January. [2,7,14]

| Alternative | When preferable | Tradeoff versus shmem |
|---|---|---|
| AGENTS.md/CLAUDE.md plus ADRs and Git | Small, stable, intentionally reviewed decisions | Less collection/privacy burden and clearer authority; loses uncurated conversation detail |
| Native agent history plus independent backups/search | One agent and basic audit/recovery needs | Minimal integration; weaker cross-agent retrieval and team policy workflows |
| Letta or Mem0 | Application-integrated agent memory is the main requirement | Different memory-management/integration emphasis; compare deployment, license and disclosure boundaries independently, not from this article's leaderboard |
| Zep/Graphiti | Temporal/relationship-oriented memory is central | Graph representation may help relationship queries, at a different operational and ingestion cost; no equal-workload comparison performed |

The article overstates “single player is where other memory systems stop.” Team sharing, audience management and durable records are not unique needs or necessarily unique features. Its sharper differentiator is the combination of local transcript retention, low-service-count retrieval and membership-based sharing in one inspectable codebase. No alternative was installed or benchmarked here.

## Strengths

- Preserves the evidence behind generated summaries and makes citations a first-class output.
- Public implementation and permissive licensing make the architecture inspectable and forkable.
- Benchmark corpus provenance and per-question data allow more scrutiny than a headline alone.
- Security documentation candidly describes agent authority, model disclosure and revocation limits.

## Gaps & practical recommendation

Do not begin with indiscriminate capture of an organization's history. First define allowed projects, retention, provider destinations, backup scope and who may grant access. Pilot with synthetic or non-sensitive records; verify capture completeness, unsupported-question behavior, permission isolation, export/restore and deletion propagation. Keep auto-sharing off and require external approvals for sharing changes until those boundaries are proven.

The article is worth reading for the **source-record versus derived-memory distinction**. The software is worth a constrained evaluation, not an unconditional deployment endorsement. Its biggest unresolved risk is the combination of sensitive retained text and tool-enabled agents that can expand the audience.

## Sources and verification notes

All repository citations below are pinned to the reviewed commit. Article and repository were anonymously accessible; canonical URL and repository linkage were checked. Existing public review/index searches found no review of this source, so this is a new canonical artifact. No private memory or source credentials were used.

1. [Article — Evan Sparks, December 9, 2026](https://shmem.secondmoment.ai/blog/shmem-is-open-source/).
2. [README](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/README.md) and [Go dependencies](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/go.mod).
3. [LICENSE](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/LICENSE), [NOTICE](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/NOTICE), [license transition](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/docs/site/content/self-hosted-terms.md).
4. [Retrieval fusion](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/db/db.go), [persistent embeddings](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/index/embedding.go), [QA pipeline](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/qa/qa.go), [answer prompts](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/qa/prompt.go).
5. [Sharing and replication semantics](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/docs/site/content/sharing.md).
6. [Capture/share filtering and retention](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/docs/site/content/shmemignore.md).
7. [Security threat model and accepted risks](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/SECURITY.md).
8. [MCP sharing tools and advisory consent](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/mcpserver/sharing_tools.go), [permissions](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/permissions/permissions.go).
9. [Pinned benchmark discussion](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/docs/site/content/benchmarks.md), [public benchmark page](https://shmem.secondmoment.ai/docs/benchmarks/), [harness documentation](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/benchmarks/README.md).
10. [Per-question long-haystack results](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/benchmarks/results/lme_s_2026_11/claude-fable-5-2.json).
11. [Fact store](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/store/store.go), [persistent pending queue](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/pending/pending.go), [pull/recovery CLI documentation](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/docs/site/content/cli.md).
12. [Authentication middleware](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/serverauth/serverauth.go), [server defaults](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/servermain/main.go), [dashboard protection](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/dashboard/guard.go).
13. [Telemetry defaults](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/internal/telemetry/telemetry.go).
14. [CI definition](https://github.com/second-moment-ai/shmem/blob/3f2643ba1ad34b701398a2fed8d85eec3d0c813d/.github/workflows/ci.yml), [release v0.3.48](https://github.com/second-moment-ai/shmem/releases/tag/v0.3.48), [public repository metadata](https://api.github.com/repos/second-moment-ai/shmem).

**Attribution:** Evan Sparks and Second Moment AI; shmem software copyright 2026 Second Moment AI, Inc., Apache-2.0. No upstream code extracted or redistributed in this review.
