# Helix Foundry (HelixDB/helix-foundry)

**Repo:** https://github.com/HelixDB/helix-foundry
**License:** Apache-2.0; preserve license and applicable NOTICE attribution when redistributing. Dependencies, model services and external images have their own terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** `fa1d9c133ac87b514891e3caa144bf6a4d1a3698`, tag `local-0.1.10`; repository-wide static survey, with focused inspection of local deployment, web security, Go access/agent/worker code, helper isolation and CI.
**Verification:** Anonymous GitHub metadata, HTTPS source acquisition, tag resolution and public CI job metadata checked. No installs, builds, source execution, accounts, model calls, live service probes or benchmark runs.
**Stack:** TypeScript, Next.js 16.4.6, React 19.3.0, Go 1.26.3, MySQL, S3-compatible storage, HelixDB, gRPC, Docker Compose; optional Ollama and local CLI helper.
**What it is:** An ontology-building and exploration application over company databases, SaaS sources and documents—not the HelixDB database engine itself.

---

## Verdict

⚠️ **Interesting: substantial ontology product, not yet a blanket deployment recommendation.** Foundry combines connectors, reviewed ontology versions, provenance-aware graph loads, question answering and scoped agent access with unusually explicit operational limits. The separation between application, external ontology engine and database matters: this checkout does not independently establish extraction quality or every engine-side access guarantee. Default-on telemetry, optional account-bearing helpers, significant storage/model budgets and a failed backend test job at the reviewed revision warrant a controlled pilot before sensitive multi-user use.

## What It Is

HelixDB describes Foundry as an open-source alternative to Palantir Foundry's ontology. That is a product-positioning claim, not demonstrated enterprise feature parity. The actual workflow is connect sources → sync tables/documents → draft and review an ontology → load it into HelixDB → explore records or ask the Analyst for cited answers. Founder, the conversational assistant, can prepare operations; automations and optional Slack integration add operational surfaces. [1][2]

Foundry is the application/control plane, **HelixDB is the graph storage/query engine**, and the **ontology-agent is a separately supplied sidecar**. The repository contains its Go clients, schemas and contract tests, not that image's complete implementation or build recipe. The README calls that image Apache-2.0, but an image-license claim is not a source audit of its internals. Hosted service behavior is likewise not proven by the existence of local source. [1][3][4]

Public metadata at retrieval reported 2,672 stars, 363 forks, eight open issues/PRs and a last push at 2026-12-15T21:43:41Z. The public release listing contained `local-0.1.10`, published 2026-12-15T17:44:09Z, whose tag resolves to the reviewed commit. These are snapshot metadata, not quality evidence. [15]

## Stack

| Layer | Technology and responsibility |
|---|---|
| Browser/application | Next.js/React, React Query, React Flow, charts and same-origin API proxy |
| Backend | Go service, REST/gRPC contracts, connectors, API authorization and background workers |
| Durable control state | MySQL with embedded migrations, queued jobs, leases and usage accounting |
| Source storage | S3-compatible synced tables and documents; SeaweedFS locally |
| Ontology execution | External ontology-agent over loopback gRPC; contract 4.40.0 in this source |
| Graph | HelixDB, distinct from the Foundry application |
| Optional inference/helper | Commercial APIs, OpenAI-compatible endpoints, Ollama/LM Studio; host-side Claude Code/Codex helper |

Versions come from manifests, not installed-runtime verification. [2][3][5]

## Key Features and Claim Checks

### A coherent data-to-ontology workflow

Connector breadth, versioned drafts, provenance, review decisions, graph browsing and cited Analyst answers form a useful integrated product rather than just a chat box. API/worker implementations, schemas and UI tests substantiate that these are developed surfaces. A citation locates supporting data; it does not prove that a generated ontology, extracted fact, relationship or answer is correct. We did not validate connector correctness against external services or run a representative extraction benchmark. [1][2][4]

### Access follows sources—but depends on the application and engine

The Go access package distinguishes trusted host callers, restricted grantees and readers. Source grants and row-sharing rules are real implementation, including fail-closed behavior for unknown sharing and a 1,000-held-item bound. This is not arbitrary database-level row security: connector-specific rules and load coverage matter. Unmarked internal contexts default to a trusted Host, so correct authentication/actor construction by the embedding host is part of the security boundary. The README explicitly says HelixDB has no per-user permissions of its own. Never expose the underlying graph as an equivalent authorized API. [6]

### Confirmation is implemented, not universal

Founder normally prepares operations for a person to execute; limited grantee turns cannot acquire that authority. There are deliberate exceptions: preapproved automation steps, and creation of an unpublished/unpinned dashboard when a site message contains the word “dashboard” or “dashboards.” The latter is a word-match heuristic, not semantic proof of consent. It does not apply in Slack. This is a bounded exception, not evidence that every tool action always needs a fresh click. Untrusted documents can still influence model behavior and read choices. [7]

## Architecture

The site proxies allowed API routes after session/local-mode and CSRF checks. Go workers sync sources into object storage, coordinate ontology generation and graph loads, and persist task state in MySQL. The sidecar receives structured requests, source files under a shared work root and per-call provider keys via gRPC metadata. Its transport is deliberately plaintext within a shared loopback network namespace; moving it across hosts requires a new secure boundary. The client caps messages at 32 MiB and checks the versioned engine contract. [3][4][8]

Local Compose is more than two containers: site, backend, namespace holder, ontology sidecar, object store, MySQL, HelixDB, secret initializer and sample PostgreSQL, plus optional Ollama. At this revision the pinned application images are site **0.1.11**, backend **0.1.10**, ontology-agent **0.1.7** and HelixDB **v0.0.22**, each with a digest. The release tag is not a uniform version for every service. Default Compose runs these released images, not necessarily every behavior of the latest checkout; source findings and deployed-image findings must not be conflated. [3]

## Security, Privacy and Authority

- **Local mode is owner mode, not team authentication.** The site publishes on loopback and accepts its configured host. Its local proxy supplies the owner's token after host/origin/CSRF checks. These are useful browser defenses, not authentication for people sharing a computer or a tunnel. The MCP/HTTP Ask listener also publishes on loopback; use scoped service credentials rather than the unrestricted owner token for agents. Do not reverse-proxy the personal install into a multi-user service. [3][8][9]
- **Secrets are sealed, not all data encrypted.** The keyring uses AES-256-GCM, random nonces and context/key-ID-associated data. Local secret files live in a dedicated volume. This protects stored credentials against some database-only disclosures, not a compromised running backend or theft of both data and key volumes; it does not imply graph/documents are encrypted at rest. [10]
- **Outbound network controls are credible but deployment-specific.** The connector guard vets DNS results, dials the vetted IP, disables proxies and refuses redirects in its standard HTTP client. Local configuration permits private model/source reachability intentionally. Hosted SSRF protections should not be assumed to constrain the personal deployment's access to its own network. [11][3]
- **Self-hosted is not automatically offline.** Data selected for drafting, extraction and answers goes to the chosen model endpoint. Site usage reporting is enabled unless disabled; the forwarder sends validated events, anonymous/session IDs and browser User-Agent to Databuddy. The docs also disclose HelixDB query-shape telemetry. Disable reporting explicitly if required; telemetry opt-out does not disable provider traffic or Slack relay. [12]
- **Ambient credentials broaden the container boundary.** Compose forwards shell AI keys for discovery and also GH_TOKEN/GITHUB_TOKEN to the site for its optional star action. The star is click-gated, but possession of a broadly scoped token by a container is still additional exposure. Launch with only intentionally selected credentials; the star feature does not need access to an unrelated operator account. [3][12]
- **Host helpers are a separate trust decision.** Claude's helper configuration excludes built-in tools and other MCP/settings sources. Codex merges the user's own setup; its read-back checks and denied approvals are valuable, but existing MCP/plugin/app tools that do not ask can still read or send data. An injected document could steer those tools. CLI transcripts also retain graph/document content outside Docker. Subscription limits/terms still apply, and Claude environment keys may switch billing to an API account. [13]
- **Slack adds a relay and audience boundary.** Linked local installs send replies derived from data through Helix to Slack; the relay attests click identity. “Approve changes from Slack” changes that authority. Local documentation says other allowed people read and ask as the owner, so do not assume per-source person-level isolation for that mode. [9]

No exploit was attempted and these observations are not a complete security audit.

## Provider Costs and Resource Budgets

Local defaults include $20 per load, $10 per draft, $100/month for loads/drafts, $0.50 per question and $30/month for questions, $30/month for Founder turns, $20/month for workflow assistant steps and a separate $10/month review-advice budget. These are separate accounting lanes, **not one $100 global bill ceiling**. The docs say local UI does not show spend. Provider-console controls remain necessary: custom compatible endpoints configured through environment can be counted at zero cost, and those spending caps then cannot stop paid use. Manual continuation can obtain fresh draft caps. Helper subscription turns are outside the install's provider budget. [3][9][13]

The defaults allow three concurrent loads with 12 documents each, 36 model calls in flight, three syncs, six-hour load/sync attempts, 100 GiB work limits, 4 GiB retained caches per load/draft subsystem and 4 GiB per synced table. These are application caps—not an aggregate disk or container-memory reservation. Source files, graph, MySQL and concurrent work add up. Analyst defaults allow 12 graph reads/20 steps, up to one million matches per read and 150-second read/Helix timeouts; more permissive settings increase memory and latency exposure. [3][9]

The optional Ollama guide reports 5.7 GB for its 4B candidate with a 65,536-token window and recommends at least 10 GB for Docker; it also warns that small models may pass a capability check yet stop drafts early. Those are upstream sizing claims, not our measurements. Local inference avoids per-token provider invoices but not hardware, power or quality costs. Source vendors can charge for warehouse reads, API quotas, storage and egress independently. [9]

## Persistence and Recovery

Durability is more thoughtful than an in-memory queue: ontology tasks renew leases, cancel on lost ownership, bound attempts and retry recording a paid result. Graceful shutdown has explicit settling time. However, the request contract notes that Foundry's sidecar runs **without a response store**: a stable request ID alone does not guarantee a failed/retried model turn will avoid another bill. This is bounded at-least-once work, not end-to-end exactly-once paid execution. [4][14]

Recovery requires a consistent set of five volumes: MySQL, object storage, HelixDB, work and secrets, copied with the stack stopped and restored with the corresponding images. Losing the secret volume loses the ability to open connector credentials. The documented HelixDB storage upgrade is one-way for older binaries; migrations are forward-only, so changing back an image tag is not rollback. The guide provides backup/restore instructions, but we did not perform a restore drill or verify availability guarantees. Protect and encrypt backups, test restoration, and budget upgrade downtime. [9]

## Maturity, Tests and CI

The checkout has broad Go unit/integration tests, frontend Vitest/Playwright tests, helper fake/real-CLI isolation tests and engine-contract checks. CI declares frozen JS installs, type/lint checks, browser shards, Go build/vet/lint/generated-code checks, database-backed backend tests and image builds. Some actions are commit-pinned, while cache actions still use major tags. Mocks and contract checks do not establish real provider quality or production connector behavior. [16]

Public Actions metadata for this exact commit showed successful CI, Backend check, Agent host, Chart and Zapier runs, **but Backend failed**: its image job passed and its test job failed at `go test -timeout 80m ./...`. The job metadata does not establish the failing assertion or root cause; do not turn the successful image build into a clean-test claim. No repository tests were run for this review. [17]

## Comparison

| Option | Prefer it when | Tradeoff against Foundry |
|---|---|---|
| [Palantir Foundry](https://www.palantir.com/platforms/foundry/) | Procurement, enterprise integration and operational governance dominate | Commercial platform; no parity or cost comparison established here |
| [Neo4j GraphRAG](https://github.com/neo4j/neo4j-graphrag-python) | You want to compose graph retrieval in an existing Neo4j application | A library is not Foundry's ready ontology-review/UI/control-plane workflow |
| [Microsoft GraphRAG](https://github.com/microsoft/graphrag) | Document-centric graph indexing and retrieval experiments are the goal | Different scope from operational connectors, grants, versioned loads and user workflows |
| HelixDB directly | You already own schema, ingestion and application authorization | Avoids the Foundry product layer but leaves its UI, provenance and operations to you |

These are scope-based alternatives, not tested head-to-head performance or pricing rankings.

## Self-Hosting Notes

Start with synthetic data and a dedicated least-privilege source account. Pin the release and image digests together, set explicit provider/telemetry choices, remove unrelated ambient credentials, lower concurrency to fit the machine, and isolate the personal listener. Before team use, validate the team/host identity integration, source revocation, mixed-source answers, public sharing and helper/Slack boundaries. Reproduce and resolve the backend test failure; run connector and model-quality evaluations plus a full backup/restore drill. The Apache license makes a fork feasible, but this is a multi-service data product to operate—not a tiny embedded graph utility.

## Evidence and Attribution

All source links below are pinned to the reviewed commit. Public API/CI links are retrieval-time observations and may change.

[1]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/README.md
[2]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/README.md
[3]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/local/compose.yaml
[4]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/ontologyagent/contract.go
[5]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/package.json
[6]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/access/access.go
[7]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/agent/sink.go
[8]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/src/server/local.ts
[9]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/local/README.md
[10]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/pkg/secretbox/secretbox.go
[11]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/connector/guard.go
[12]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/src/server/telemetry.ts
[13]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/agent-host/README.md
[14]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/workers/foundry-ontology-worker/task.go
[15]: https://api.github.com/repos/HelixDB/helix-foundry/releases
[16]: https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/.github/workflows/ci.yml
[17]: https://github.com/HelixDB/helix-foundry/actions/runs/49606097315

Additional inspected implementation: [row grants](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/access/rows.go), [CSRF](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/src/server/csrf.ts), [agent transport](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/ontologyagent/client.go), [Claude helper](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/agent-host/src/claude.ts), [Codex helper](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/agent-host/src/codex.ts), [backend tests workflow](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/.github/workflows/backend.yml), [backend checks](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/.github/workflows/backend-check.yml), [Go manifest](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/backend/go.mod), [LICENSE](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/LICENSE), [NOTICE](https://github.com/HelixDB/helix-foundry/blob/fa1d9c133ac87b514891e3caa144bf6a4d1a3698/NOTICE), [metadata](https://api.github.com/repos/HelixDB/helix-foundry).

**Attribution:** HelixDB and contributors, HelixDB/helix-foundry, Apache-2.0; NOTICE credits Copyright 2026 HelixDB. This review is independent analysis, not a reproduction of the implementation.
