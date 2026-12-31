# Hadrian Gateway (hadriangateway/hadrian)

**Repo:** [hadriangateway/hadrian](https://github.com/hadriangateway/hadrian) · [Interactive ledger (standalone HTML source)](hadrian.html)<br>
**License:** Apache-2.0 OR MIT<br>
**Reviewed:** 2026-12-31 UTC<br>
**Revision:** [40a33e0762d23828cdf1da9913fb5234bd9a3d76](https://github.com/hadriangateway/hadrian/commit/40a33e0762d23828cdf1da9913fb5234bd9a3d76), main, committed 2026-07-27. Scope: server chat path, budget middleware, streaming, caches, selected configuration, docs, manifests and CI.<br>
**Verification:** Static reading of public text at that revision. No upstream builds, tests, deployments, provider calls, billing reconciliation, performance measurements or security audit.<br>
**Stack:** Rust, Axum, Tokio, React, Vite.<br>
**What it is:** A self-hosted gateway and chat UI for teams sharing model access across providers.

## Verdict

📚 **Study the accounting design; keep the alpha out of production.** Hadrian gives a good answer to “who settles a reservation when a response keeps streaming?” It cannot tell you the final provider bill when admitting the request. The [README warning](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/README.md) outweighs its contradictory production-readiness bullet: the maintainers anticipate breaking API, config and schema changes with data loss, report no security audit and advise against sensitive data or exposure to untrusted networks.

## What it is

An application can submit an OpenAI-style request with a provider/model name instead of integrating every vendor separately. The same project offers a comparison UI, organizational administration and document retrieval. This combination makes sense for a platform team evaluating how shared inference works. A client that only needs a single model has less reason to operate the rest.

## Stack and architecture

| Layer | Role |
|---|---|
| [CLI](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/main.rs) and [Rust dependencies](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/Cargo.toml) | Tokio dispatch, Axum HTTP handling, reqwest upstream calls |
| [Chat handler](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/routes/api/chat.rs#L889-L1159) | Coordinates input checks, cache lookup and provider execution |
| [Storage options](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/README.md) and [budget backends](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/features/budgets.mdx#L199-L210) | SQLite for a local setup; PostgreSQL option; memory or Redis for counters |
| [UI manifest](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/ui/package.json) | React 19 and Vite 7; UI behavior not exercised |

### Which request gets the last 10¢?

The [budget guide](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/features/budgets.mdx#L23-L46) describes atomic reservation as preventing overspend. That holds for competing **estimates** on the same counter. The [API layer](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/middleware/layers/api.rs#L172-L197) caps the estimate at the key’s full limit. The [memory implementation](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/cache/memory.rs#L244-L280) uses compare-and-swap and allows equality. Two simultaneous 10¢ estimates cannot both claim the same remaining 10¢. Separate process-local counters are not one shared ledger.

Afterward, [settlement](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/middleware/util/budget.rs#L125-L175) adds the difference between resolved cost and reservation, without repeating that admission test. Consider **invented values**, one key, successful updates and no other traffic:

| Event | Counter | Would another 10¢ fit? |
|---|---:|---|
| Prior usage | 80¢ of 100¢ | Yes |
| A and B each reserve 10¢ | 100¢ | No |
| A finishes at 18¢ | 108¢ | No |
| B fails and its reservation is refunded | 98¢ | No |

Reverse the last two events and the intermediate counter is **90¢**. A third call could then qualify even though A will still cost 18¢. The example does not submit it. This is why both the order of updates and the quality of the estimate matter.

A [one-shot handoff](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/middleware/util/settlement.rs#L74-L88) lets a stream claim settlement instead of leaving it to [middleware](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/middleware/layers/api.rs#L1225-L1245), which normally uses response headers or refunds a failed request. The [stream logger](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/streaming/mod.rs#L802-L829) resolves provider-reported versus calculated cost, using zero if absent. [Dropping a stream](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/streaming/mod.rs#L1025-L1054) attempts to queue partial usage, not a guaranteed final receipt. The [budget guide](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/features/budgets.mdx#L379-L390) says durable usage records and the enforcement counter are never reconciled automatically. Check [cache and pricing prerequisites](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/features/budgets.mdx#L379-L390) and compare usage records with provider statements. A local refund says nothing about upstream charges.

### When can a provider change?

The [executor](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/routes/execution.rs#L749-L823) selects among configured targets. Its [HTTP status rule](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/providers/fallback.rs#L127-L169) retries 5xx, not 4xx, so even 429 is not a fallback trigger on that path. A 503 before selection and an interrupted 200 stream are different events. Once the executor returns a response, [stream wrapping](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/providers/mod.rs#L842-L880) happens downstream. I found no continuation on another model in this path. Mark partial text incomplete; a fresh generation could repeat it. Check tool formats, event sequences and finish reasons per model rather than assuming a compatible endpoint means interchangeable results.

### What can a check still stop?

[Blocking input evaluation](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/routes/api/chat.rs#L889-L932) can stop the chat before model dispatch. [Concurrent evaluation](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/routes/api/chat.rs#L1059-L1104) starts model work alongside the check, so rejecting a result need not prevent upstream processing. On output, the [non-streaming handler](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/routes/api/chat.rs#L61-L138) can withhold a completed answer. The [final-only stream mode](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/guardrails/streaming.rs#L204-L216) passes chunks immediately and [evaluates at the end](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/guardrails/streaming.rs#L323-L340). That result is too late to retract visible text.

### When is a cached answer still correct?

The [simple cache](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/cache/response_cache.rs#L105-L125) skips streams and can restrict reuse to temperature zero. [Semantic lookup](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/cache/semantic_cache.rs#L206-L338) tries exact matching first, then an embedding similarity threshold. “Before June” and “after June” might be close in vector space yet require opposite filters. Even an exact repeat can become stale after a policy change. Match expiry to how quickly the answer changes and test near-neighbors with opposite meanings before enabling approximate reuse.

## Self-hosting notes

- Start with disposable, synthetic data in isolation. The [project overview](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/README.md) describes API keys, OIDC/SSO, scoped providers and organization, team and project roles. Define identities, ownership and permitted providers explicitly. Server-side shell and MCP tools extend the gateway’s authority to running work and calling other services; they are unnecessary for a routing evaluation.
- [Knowledge bases](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/features/knowledge-bases.mdx#L8-L138) add extraction, chunking, an embedding provider and pgvector or Qdrant. The documented embedding model and dimensions are fixed per knowledge base. Plan for re-indexing if they change. Local hosting does not imply local processing: document chunks may go to an embedding service and retrieved context to a generation provider.
- [Database purging](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/config/retention.rs#L25-L40) is opt-in. Account separately for files, vectors, cache entries and [OTLP traces and usage exports](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/docs/content/docs/configuration/observability.mdx). A database retention period does not establish how long a collector or external provider retains data.

## Comparison

For Python applications, compare [LiteLLM](https://github.com/BerriAI/litellm) if direct SDK integration could replace a central service. For a shared OpenAI-compatible endpoint with visual configuration, compare [Bifrost](https://github.com/maximhq/bifrost). Hadrian merits closer study if integrated chat comparison and retrieval matter together. These are fit criteria from project descriptions, not parity or throughput tests.

## Maturity and reuse

The [latest release observed](https://github.com/hadriangateway/hadrian/releases/tag/v0.0.1-alpha.14) was v0.0.1-alpha.14 (2026-06-12); the later [manifest](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/Cargo.toml#L1-L5) says 0.0.0-alpha.14. Use the SHA to reproduce this reading. [GitHub metadata](https://api.github.com/repos/hadriangateway/hadrian) showed 7 stars, 2 forks, an open-issue counter of 1 and last push July 27. These are activity signals only. [CI](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/.github/workflows/ci.yml) defines formatting, Clippy and nextest jobs; the [memory cache tests](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/src/cache/memory.rs#L859-L904) include concurrent reservations. Neither is evidence here of a passing run or provider-level accuracy.

**Attribution:** hadriangateway/hadrian, Adam Smith & Collaborators. Under [MIT](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/LICENSE-MIT), preserve copyright and permission notices in copies or substantial portions. Under [Apache 2.0](https://github.com/hadriangateway/hadrian/blob/40a33e0762d23828cdf1da9913fb5234bd9a3d76/LICENSE-APACHE#L89-L119), include the license, mark modified files and preserve applicable attribution and NOTICE material. Check dependency terms separately.
