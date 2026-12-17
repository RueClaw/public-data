# NeptuneMemory (aws/neptune-memory)

**Repo:** https://github.com/aws/neptune-memory
**License:** Apache-2.0; retain license/NOTICE and applicable third-party notices when redistributing. AWS services and model access are separate commercial dependencies.
**Reviewed:** 2026-12-17 (UTC)
**Revision:** 90eb6b39bb328af80beae78d3ffc66675fe1e18a — main; package version 2.45.2. No tags or GitHub releases returned by the public APIs at review time.
**Scope:** README, architecture, deployment/embedding documentation, manifest, MCP/search/resource/episode paths, graph/storage helpers, backfill construal and budgets, steering, audit/replay, representative tests and workflows.
**Verification:** Static source review only. Anonymous public GitHub metadata and exact-commit CI status checked. No installation, source execution, tests, cloud/model calls, account creation or live security probes.
**Stack:** Python 3.10–3.13, FastMCP, boto3, Neptune Analytics/openCypher, S3/S3 Vectors, Bedrock, Tantivy, optional FastAPI UI, Kiro/Claude Code hooks.
**What it is:** A graph-backed MCP memory and work-coordination system for agent teams, not just a vector-memory SDK or standalone local database.

## Verdict

⚠️ **Interesting — credible engineering, but a high-trust AWS team system rather than a drop-in memory service.** Explicit decision provenance, versioned procedures, local episode capture and constrained historical extraction are useful. Adopt only after proving retrieval on your corpus, restricting host/cloud authority, pricing the always-on graph, and rehearsing multi-store recovery and erasure. Scope filters are not tenant authorization; documented recovery and raw-resource privacy gaps matter.

## What It Is

NeptuneMemory combines episodic records, decisions, IBIS arguments/evidence, procedures, constraints, resources and tasks. Agents use typed MCP tools; hooks capture turns and inject relevant context; background workers execute delegated work. The control center installs harness bindings and background services, changing the host rather than merely adding a library. [1]

An important documentation/implementation distinction: although the README broadly describes exchanges stored in the graph and overflowed to S3, EpisodeCreate defaults to **local** storage. It writes full redacted turns to JSONL, indexes them locally, and defaults the abstract to the first 300 characters of human input. Graph/S3/model-summary behavior applies to graph/both modes. Local episode memory does not automatically become cross-machine shared memory. [2]

## Stack

| Layer | Technology and boundary |
|---|---|
| Interface | FastMCP stdio; typed tools plus raw GraphQuery/CreateEntity escape hatches |
| Knowledge | Neptune Analytics property graph; JSON-LD, PROV-O, SKOS, IBIS/Toulmin |
| Retrieval | Graph vectors/filtering plus local Tantivy episodes; optional S3 Vectors cold tier |
| Content | Local JSONL episodes/audit; S3 overflow/resources; separate local index |
| Models | Titan V2/Nova embeddings; optional pinned Ollama/plugin embeddings; Bedrock summaries, PDFs and backfill |
| Host/runtime | Python control center, hooks, daemon, worker supervisor; optional read-only FastAPI browser |
| Authority | Host permissions and AWS IAM; no demonstrated per-user tenant policy in MCP search |

Dependencies have bounded ranges, a committed lockfile and hashed hosted-test dependencies, but ordinary installation resolves declared package constraints. Graph/vector dimensions are fixed at 1024; changing embedding space requires coordinated migration. Local embeddings do **not** replace Neptune Analytics. [1][3]

## Key Features and Evidence

### Extraction is real, but structure is not truth

Typed decisions can require an IBIS rationale chain; versioned procedures and provenance make memory inspectable. Backfill v2 separates model judgment from validation/writing. Its construal design prohibits tool/MCP/user-context channels, rejects extra output keys, excludes control-plane types such as Tasks and Constraints, redacts harvested text fail-closed, strips delimiter stems, wraps units in nonce delimiters and checks that quotes occur in corresponding source text. These are substantive containment measures. Representative tests use fake documents, a stub model and an in-memory store. [4][5]

Quotation matching establishes traceability, **not** factual correctness, authorship, entailment or complete recall. The visible evaluation runner asks models to propose skill plans and an LLM judge to score them; it is not an end-to-end memory accuracy benchmark. No independently reproduced extraction precision/recall, long-horizon correction benchmark or retrieval quality/cost curve was established here. [6]

### Retrieval has imperfectly aligned stores

GraphSearch supports type, scope hierarchy, tags, time and audience filters, vector search, keyword/list fallback and merging with the local episode daemon. Entities without embeddings can be invisible to semantic retrieval. The implementation explicitly notes that later graph scope membership changes are not reflected in immutable episode JSONL, so local-arm scope semantics can diverge. Default result limit is 100 and default text length is untruncated; set explicit limits rather than assuming a safe prompt budget. [7]

The open issue requesting hybrid BM25/vector search and improved embedding coverage for Resources is another reason not to describe this as uniform hybrid retrieval across every content class. Filter regression tests exist, but do not supply a representative relevance benchmark. [8]

### Provenance and transactions are useful, not universal

The architecture documents compare-and-swap version changes, atomic multi-statement mutations, conflict retries and snapshot-isolation limits. Typed tools preserve useful provenance. Raw GraphQuery intentionally bypasses schema and GraphVersion validation. S3 uploads, vector updates, graph mutations and local files are separate effects, not one distributed transaction. [9][10]

## Trust, Security and Privacy

- **Shared graph is a trust domain.** Optional scope/audience filters are caller-controlled parameters, not authenticated per-tenant authorization. Raw Cypher can query outside them. Use separate IAM roles/accounts/graphs and host identities for mutually untrusted tenants, or enforce a separate authorization service and remove escape hatches. Actor provenance is attribution, not proof of human identity. [7][9]
- **Prompt injection remains relevant.** Retrieved resources/procedures influence future agents; steering deliberately matches graph resources into context. MCA has task-provenance/time gates and file-drop opt-in, while local state checks reject repository-tracked state. These controls do not make arbitrary graph writers or stored instructions safe. Restrict steering/procedure publishers, treat retrieved text as evidence and keep action approval outside memory. No exploit was attempted. [11]
- **Redaction is not blanket data-loss prevention.** The main scanner has a legacy regex fallback if detect-secrets is missing; harvested backfill text fails closed. ResourceCreate with copy_to_s3 streams local files or copies/downloads raw S3/HTTPS bytes to S3. The inline content_body branch explicitly redacts text, but the raw-copy branch does not. The README's “all content” wording is too broad for these paths. Redact source files before copying; do not rely on this to remove PII or business-sensitive content. [12][13]
- **Acquisition inherits process authority.** File fetching checks for a regular file but is not confined to a workspace root. HTTPS rejects redirects and plain HTTP and imposes size/time limits, but the inspected helper does not reject private-network HTTPS destinations. S3 uses the runtime identity. Restrict filesystem, outbound network and bucket access. This is a static capability observation, not a verified SSRF exploit. [21]
- **IAM and web exposure need configuration.** The guide suggests broad neptune-graph:* and s3vectors:* permissions while recommending a narrower daily role. Separate provisioning from runtime roles and scope resources/actions. The sample graph enables public connectivity but still requires SigV4; it is not anonymous. The browser has security headers and localhost binding by default, but no authentication: do not expose it directly to untrusted network users. [14][15]
- **Deletion spans multiple stores.** Conversations can exist in local JSONL/index files, graph nodes, S3 content/vectors, audit files, backups/snapshots and optional CloudWatch delivery. Uninstall explicitly leaves cloud resources and local episodes. Cloud teardown is documented, but this review did not establish one per-subject erasure workflow covering every copy/version/backup. Set retention, encryption/KMS requirements and deletion verification before sensitive capture. S3 upload helpers do not specify customer-managed KMS encryption; bucket configuration must supply the intended policy. [1][14][16][21]

## Budgets, Dependencies and Ongoing Costs

The repository's dated us-east-1 estimate is **$0.48/hour (~$350.40 per 730-hour month)** for the minimum 16 m-NCU running graph, and **$0.048/hour (~$35.04/month)** while stopped. Snapshots, S3/S3 Vectors, Bedrock, logging, local compute and agent-host usage are additional. These are source estimates, **not current prices independently verified here**. They are not a workload-wide ceiling, particularly for model-intensive backfill. No paid service was provisioned by this review. [14]

Backfill implements meaningful bounds: at most 12 units and 120,000 characters per batch, 16,000-character unit parts, two validation retries, split-depth/concurrency limits, 24,576 default output tokens per call, per-unit output allowance of 8 × 24,576, batch allowance of 24 × 24,576 and 64 calls. The illustrative ~$8.85 batch-output figure in source assumes $15/million output tokens; it excludes input tokens/other services and is not a price quote. Graph request rate limiting is per attempt/task (default 10 requests/second), not an account-wide dollar cap. Startup/daemon-restart budgets solve different problems. [4][17]

Budget graph capacity, model input/output and retries, worker concurrency, result context, storage/retention and aggregate account spend separately. Add quotas, billing alerts and an independently enforced stop policy where necessary; alerts are not hard caps. AWS/Bedrock region/model availability, agent-host compatibility and the 1024-dimensional embedding space remain dependencies. [1][3][14]

## Persistence and Recovery

Local episode writes use fsync, whereas audit logging is explicitly best-effort and can omit content on redaction failure or swallow write errors. Audit logs are useful recovery evidence, not an atomic write-ahead log guaranteed to match every committed graph change. Replay has an explicit handler table; do not assume arbitrary raw Cypher writes are reconstructible. Rehearse restore with representative resource/version/edge changes and compare counts and content. [16][18][22]

The deployment guide documents a concrete limitation: snapshot restoration under a new graph ID can retain the old S3 content bucket, but S3 Vectors naming follows the new graph ID, so old cold-tier search is lost without additional repair. Stop rather than delete/restore if this continuity is required. Hosted-account setup/restore commands are explicitly not CI-tested at this revision. Back up local-only episodes separately: a graph snapshot cannot contain them. [2][14][21]

## Maturity, Tests and Verification

Anonymous GitHub metadata reported 43 stars, 1 fork, creation on 2026-10-28 and last push on 2026-12-16. These are activity snapshots, not safety evidence. The reviewed commit is dated 2026-12-16. The manifest says 2.45.2, but release/tag endpoints returned empty lists: do not mistake the package version for a verified release artifact. [19]

Public GitHub Actions reports success for ci, gitleaks, public-lint and test-roots at this exact SHA. The inspected workflow uses SHA-pinned actions, read-only checkout permissions, disabled credential persistence and hash-locked dependency installation. Test sources cover scope filtering, redaction, construal schema/grounding, destructive-query checks and crash budgets. These are good engineering signals. [5][20][23]

Graph tests require a Neptune Analytics container that is not publicly available; the README says they run only in project CI, not against a hosted production graph. A green hosted run is not a reproduced AWS deployment or adversarial quality benchmark. **No project tests were run here**; review was targeted, not exhaustive across the large server and graph modules. No claims of current CVE cleanliness, performance, penetration testing or successful disaster recovery are made.

## Comparison

| Option | Better fit | Tradeoff relative to NeptuneMemory |
|---|---|---|
| [Graphiti](https://github.com/getzep/graphiti) | Applications seeking temporal knowledge-graph memory | Compare temporal extraction/retrieval and supported stores; NeptuneMemory adds opinionated work/procedure and host orchestration |
| [Mem0](https://github.com/mem0ai/mem0) | Applications seeking a focused memory API/library | Narrower integration surface; verify backend, tenancy and deletion semantics independently |
| [Letta](https://github.com/letta-ai/letta) | Stateful agents where the runtime is the desired abstraction | Different ownership boundary from adding an MCP graph to existing Kiro/Claude hosts |
| Plain files or SQLite/FTS | One-user memory and bounded local search | Simpler cost/backup model; no equivalent shared decision graph/worker coordination out of the box |

These are architectural alternatives, not head-to-head performance results or fresh security audits. Prefer the smallest system meeting actual retrieval and sharing requirements.

## Self-Hosting Notes

Locally run software with managed AWS storage is not a fully self-contained offline deployment. A safe pilot uses non-sensitive fixtures and least-privilege infrastructure; explicitly chooses episode storage; locks embeddings; keeps the browser loopback-only; disables unnecessary workers/steering; and tests relevance, poisoning resistance, cost and erasure/restore before real conversations. The non-public graph-test image limits independent all-local validation. [1][3][14]

## Evidence

Source-code links are pinned; metadata, issue and CI links are retrieval-time observations.

[1]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/README.md
[2]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/server.py#L4241-L4340
[3]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/docs/embedding-providers.md
[4]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/backfill/construal.py
[5]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/test/test_bf2_construal.py
[6]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/skills/eval/run_eval.py
[7]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/server.py#L2320-L2525
[8]: https://github.com/aws/neptune-memory/issues/85
[9]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/server.py#L2001-L2050
[10]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/ARCHITECTURE.md#concurrency--transaction-model
[11]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/steering.py
[12]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/graph.py#L4565-L4610
[13]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/server.py#L7618-L7685
[14]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/docs/getting-a-graph.md
[15]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/web.py
[16]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/audit.py
[17]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/backfill/executor.py
[18]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/bin/replay-audit.py
[19]: https://api.github.com/repos/aws/neptune-memory
[20]: https://github.com/aws/neptune-memory/actions/runs/49845563338
[21]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/graph.py#L4644-L4855
[22]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/episodes.py
[23]: https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/.github/workflows/ci.yml

Additional evidence: [scope regression tests](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/test/test_graphsearch_scope_fix.py), [local state trust](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/state_trust.py), [Bedrock call bounds](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/backfill/construer_bedrock.py), [manifest](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/pyproject.toml), [release API](https://api.github.com/repos/aws/neptune-memory/releases), [tag API](https://api.github.com/repos/aws/neptune-memory/tags).

---

**Attribution:** aws/neptune-memory, Amazon.com, Inc. or its affiliates; [Apache-2.0](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/LICENSE) and [NOTICE](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/NOTICE). This independent review does not imply AWS endorsement.
