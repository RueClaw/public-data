# Go Magnetar (wmentor/go-magnetar)

**Repo:** https://github.com/wmentor/go-magnetar
**License:** MIT; preserve the copyright and permission notice when redistributing substantial code. Dependency and model/service terms remain separate.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** 1a0276e4b6859665fa39444a7f2e5dc15496610b (master; commit dated 2026-12-06). Scope: CLI wiring, agent/tool dispatch, guard, HTTP/MCP, file reader/indexer, both RAG stores, history/session persistence, configuration, documentation, manifests and CI; not an exhaustive audit of every integration or codec.
**Verification:** Static source review only. No source execution, installation, tests, benchmarks, model calls, accounts or live security probes. Public GitHub metadata and source were accessible anonymously.
**Stack:** Go 1.27.4 as declared; Bubble Tea TUI; OpenAI-compatible client; Chromem or Qdrant; official Go MCP SDK.
**What it is:** A terminal AI assistant and tool harness with optional document retrieval, reusable skills, subagents, business-service integrations and MCP export. It is not a high-performance task queue, database engine or distributed agent runtime.

---

## Verdict

📚 **Study — useful integration architecture, unsafe defaults for sensitive use.** The single-binary assistant combines a substantial document/tool surface with a readable plugin system. However, its shared HTTP client disables TLS certificate verification, security documentation overstates several guarantees, and indexing can silently lose chunks or reject codec-backed documents. Study or harden a constrained fork; do not deploy it against confidential documents or expose its MCP endpoint as-is.

## What It Is

The main executable imports built-in plugins, refuses root execution and hands off to CLI/TUI setup. A shared state supplies tool registration, codecs, masking, a rooted filesystem, HTTP clients and optional vector storage. The model selects tools through an OpenAI-compatible conversation loop. Skills and project context influence prompts; integrations can read or modify external services when configured. [Entry point](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/cmd/go-magnetar/main.go); [state construction](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/cmd/cmd.go#L129-L195).

The appeal is a compact operator-facing shell rather than a hosted platform: chat, shell commands, file conversion and retrieval in one program. “Single binary” describes packaging, not autonomous offline operation: inference and embeddings still require configured services (local or remote), and optional integrations require their own infrastructure. The README correctly calls RAG optional and Qdrant optional. [Product claims](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/README.md#L13-L46).

## Stack

| Layer | Technology / boundary |
|---|---|
| CLI and UI | Kong, Bubble Tea, Bubbles, Glamour and Lip Gloss |
| Model access | go-openai; independently configurable chat and embedding endpoints |
| Retrieval | Chromem embedded store or external Qdrant; overlapping text chunks |
| Extensibility | Go plugin registry, typed tool schemas, Markdown agent/skill definitions |
| Protocol | MCP SDK, stdio or streamable HTTP |
| Documents | Multiple office/archive/HTML codecs; broad parser dependency surface |

Versions are pinned in [go.mod](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/go.mod) with a go.sum lockfile. The manifest declares Go 1.27.4; toolchain availability and dependency advisories were not independently validated. There are numerous direct and transitive dependencies, including older pseudo-versioned mail packages: inspect their maintenance and license obligations before redistributing. The [MIT license](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/LICENSE) belongs to Mikhail Kirillov; this review redistributes analysis, not upstream implementation.

## Key Features

### Plugin-backed assistant and retrieval

Tool definitions and shared services separate the interactive interface from execution. Subagents clone a selected tool set and can choose profiles; optional project context is appended to the system prompt. Treat project files and skills as trusted configuration, not harmless retrieved data: the code explicitly promotes their contents into system-level context. [Agent construction](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/agent.go#L93-L151); [context loader](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/context.go).

Chromem saves both text and vectors, supports in-memory or persistent operation, and retrieves threshold-filtered results. Qdrant adds query expansion and embedding-based near-duplicate suppression; these capabilities are not implemented equivalently in Chromem. [Chromem](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/chromem/store.go); [Qdrant](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/qdrant/store.go#L166-L279).

### Real safeguards, but not a sandbox

Read-only mode rejects the model exec tool; rooted file operations use Go's os.Root; the command interceptor rejects selected dangerous patterns; environment names resembling credentials are filtered. These are useful defenses. But exec ultimately runs sh -c as the current user with a working directory, not a chroot or container. A directory assignment does not limit filesystem or network authority. Root-user refusal also does not protect everything the ordinary user owns. [Exec](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/exec/exec.go#L81-L159); [interceptor](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/command/interceptor/interceptor.go); [file open](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/file/read/read.go#L226-L241).

## Architecture and Correctness

### 1. TLS verification is disabled in the shared client — high priority

NewFactory sets InsecureSkipVerify to true unconditionally, then disables HTTP keep-alives. Both chat and embedding client construction use this factory. An attacker able to intercept traffic can impersonate an HTTPS model/service endpoint; HTTPS URLs alone do not protect credentials or content here. Restore normal certificate validation, add explicit custom-CA support if needed, and regression-test rejection of untrusted certificates. This is a direct static code finding, not an observed compromise. [Client](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/http/requester/client.go#L75-L105); [chat wiring](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/agent.go#L130-L134); [embedding wiring](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/tools.go#L44-L54).

### 2. Guard documentation does not match default or fast-path behavior

The shipped guard configuration disables the LLM guard. If enabled, the guard has an early allow path based on the first whitespace-delimited word and a short pattern list; it is not a complete shell parser or a check of every command segment. The security guide says the allowlist does not bypass the guard, but code does skip the LLM for this path. The outer interceptor still applies, so this is not a claim that every blocked command becomes executable. Nevertheless, the combined denylist/LLM design is not a reliable authority boundary. Prefer an OS sandbox and explicit capability/approval policy. [Defaults](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/configs/plugins/guard.yml); [fast path](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/guard/agent.go#L75-L90); [first-word check](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/guard/agent.go#L135-L195); [documented claims](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/docs/security.md).

### 3. Cloud embeddings transmit document text, not just vectors

The data-residency guide's hybrid example says only embedding vectors leave the computer, although its later table correctly says document chunks. Embed explicitly sends Input: []string{text} to the configured embedding endpoint; Chromem calls it with document content. Local storage does not imply local processing or zero exfiltration risk. All relevant model endpoints and tools must be local/disabled, with network controls, before making an offline claim. Compliance cannot be inferred from the choice of vector database. [Conflicting guide](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/docs/data_residency.md); [embedding request](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/tools.go#L23-L40); [document save](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/chromem/store.go#L145-L180).

Masking is also not a complete data-loss prevention layer. Normal TUI input is added to input history before sending, while history writes raw record strings to JSON. Thus “original values are never stored” is too broad even if model conversation messages are masked. Restrict storage permissions and retention, and do not paste secrets. [TUI input](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tui/input.go#L191-L207); [history storage](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/history/storage.go#L57-L64); [history write](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/history/storage.go#L90-L100).

### 4. Ingestion has two concrete failure-reporting gaps

The indexer accepts only *tools.Response from file_read. The codec-backed reader path returns a raw string instead, so supported codec formats can be readable interactively yet fail indexing with “invalid result type.” Normalize the reader's result contract and cover PDF/DOCX and other codec paths with indexer integration tests. [Indexer type assertion](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/indexer/indexer.go#L82-L100); [codec return](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/file/read/read.go#L273-L293).

Separately, chunkAndSave counts successful RagSave calls but returns nil error even if every call returns false. IndexFile discards the count, and IndexURL likewise returns only that nil error. A failed embedding service can therefore leave an apparently completed ingestion with missing content. Propagate partial/full failure, record failed chunk identities and test retry behavior. Content-derived UUIDs aid repeatability but are not a document-level transaction or rollback mechanism. [Ingestion](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/indexer/indexer.go#L76-L135); [content IDs](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/tools.go#L16-L21). Both findings are static control-flow conclusions; not reproduced by execution.

### 5. MCP and web retrieval require an external trust boundary

MCP defaults to stdio; HTTP defaults to localhost. The application's HTTP MCP wiring adds no authentication middleware and exports the registered MCP tool set through a shared server. TLS is optional and is not client authorization. Keep it local or place it behind authenticated access controls; do not treat this as a multi-tenant service. The separate server mode only wires health and model-list routes at this revision, not a complete chat-completions API. [MCP implementation](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/cmd/mcp.go); [defaults](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/configs/plugins/mcp.yml); [server routes](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/cmd/server.go).

Web fetching accepts caller-selected URLs and follows the shared HTTP client's behavior; the inspected path has no private-address/redirect destination policy and reads the full response with io.ReadAll. Untrusted model-suggested URLs therefore exercise host network reachability and can consume substantial memory. This is an architectural SSRF/resource concern, not a live-tested exploit. Add destination validation at dialing and redirects, response/decompression limits and network isolation. [Fetch](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/web/webfetch/fetch.go#L155-L195); [client](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/http/requester/client.go#L75-L105).

The MCP file allowlist uses a string-prefix test, not canonical path containment. The subsequent os.Root check is an additional constraint, so the prefix weakness alone does not establish an arbitrary host-file escape; both layers and codec reopening paths need targeted tests. [Allowlist and open](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/file/read/read.go#L187-L241); [state root](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/cmd/cmd.go#L131-L168).

## Concurrency, Resource Bounds and Performance

- **Finite turns, not a total resource budget:** each ask loop allows 75 iterations and a four-hour context. Per-tool counts suppress repetition. Ordinary accepted calls launch one goroutine each; there is no fixed worker pool at that dispatch site. Model output size thus affects simultaneous work and queued memory. [Loop](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/agent.go#L378-L558).
- **Mutations serialize, but ordering is not promised:** sequential tools take a global write lock and other tools a read lock. All are still launched as goroutines, so mutual exclusion does not guarantee model-listed execution order. The subagent counter belongs to each ask loop and WaitCanRun(false) admits one sibling subagent at a time; it is not a global recursion, cost or concurrency quota. [Dispatch](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/agent.go#L450-L558); [admission](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/tools.go#L10-L32).
- **Qdrant costs can multiply:** expansion accepts all nonempty lines returned by the model, while dedup re-embeds results concurrently and compares pairs. The configured number of query variants is not enforced by truncating parsed output here. No global embedding worker limit is visible in these paths. [Expansion/dedup](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/qdrant/store.go#L317-L385).
- **Cancellation is uneven:** the guard and RAG operations start fresh Background contexts with timeouts; canceling a parent need not interrupt them immediately. Exec has a one-minute timeout and 64-KiB output buffer, but its writer returns a short count with nil error when full, which violates the usual io.Writer contract and can turn truncation into an execution/copy error. It also uses CommandContext without explicit process-group cleanup in this tool path; do not generalize separate interactive-shell cancellation tests to it. [Exec](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/exec/exec.go#L20-L45); [run](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/exec/exec.go#L99-L127); [guard context](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/agent/guard/agent.go#L75-L79).
- **No verified speed claim:** the reviewed README does not present a comparative throughput benchmark. The cancellation guide claims TUI tests fell from roughly 77 seconds to 1.5 seconds; that is an upstream test-suite timing claim, not independently measured end-user speed. Parallel tools can reduce latency, while disabled keep-alives, repeated embeddings and model calls can increase it. No benchmark functions were found in the checked-out Go tests; no timings were reproduced. [Timing claim](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/docs/cancellation.md).

## Persistence and Recovery

Chromem uses NewPersistentDB when data_dir is nonempty and an in-memory database otherwise; the shipped RAG config supplies a persistence directory even though the README's shorthand describes the default store as in-memory. Do not confuse the empty-value code path with the bundled configuration. Durability and crash recovery inside chromem-go were not audited. [Store creation](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/tools/rag/chromem/store.go#L27-L64); [configuration](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/configs/plugins/rag.yml).

History and explicit session saves use direct os.WriteFile with mode 0644, not temp-file/fsync/rename transactions. History ignores save errors and silently starts empty on unreadable or invalid JSON. Effective access also depends on parent directory permissions and umask; 0644 is not by itself proof of exposure to another user. Back up data, restrict directories, and assume interrupted writes may lose history. There is no durable tool-execution journal or exactly-once recovery demonstrated by these paths. [History](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/history/storage.go); [session save](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/internal/plugins/chatcmd/session/plugin.go).

## Maturity and Verification

Anonymous GitHub metadata retrieved 2026-12-07 reported 31 stars, 51 forks, four open issues and a last push on 2026-12-06. Latest listed release was v1.13.0, published 2026-12-06; the reviewed SHA is a later master commit, not a claim to have audited release binaries. Open issues included backup/restore support (#381), JIRA URL queries (#509), a messaging integration (#535) and YouTrack (#615). These are activity signals, not quality guarantees. [Metadata](https://api.github.com/repos/wmentor/go-magnetar); [releases](https://github.com/wmentor/go-magnetar/releases); [issues](https://github.com/wmentor/go-magnetar/issues).

The tree contains 200 *_test.go files. PR CI declares build, lint and make test; Makefile runs race detection and coverage. Tests include guard, path security, store, cancellation and codec cases. This is meaningful investment, but file counts are not coverage percentages and workflow definitions are not proof that this SHA passed. CI jobs, external dependencies, live integrations, release provenance, model quality, restoration and exploitability were not executed or independently verified. [PR workflow](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/.github/workflows/pr.yml); [test target](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/Makefile#L53-L57); [release workflow](https://github.com/wmentor/go-magnetar/blob/1a0276e4b6859665fa39444a7f2e5dc15496610b/.github/workflows/release.yml).

## Comparison

These are role-based alternatives, not benchmarked substitutes or fresh security audits:

| Need | Go Magnetar | Alternative / tradeoff |
|---|---|---|
| Terminal code changes | Broad assistant, document conversion and integrations | [Aider](https://github.com/Aider-AI/aider): a more code-editing-centered workflow; evaluate separately |
| Local retrieval/chat UI | Embedded Chromem plus terminal workflow | [Open WebUI](https://github.com/open-webui/open-webui): browser-oriented model/chat and retrieval interface, with a different deployment surface |
| Build a constrained retrieval application | Ready-made assistant with bundled authority | [LlamaIndex](https://github.com/run-llama/llama_index): composable retrieval framework; more application work, more control over selected capabilities |

Choose Magnetar's architecture when a Go-native terminal integration shell is the actual requirement. Choose narrower components when retrieval alone is sufficient; avoid inheriting shell and service-write authority unnecessarily.

## Self-Hosting Notes

Not a deployment recommendation at this revision. Before a pilot: restore TLS verification; run as a dedicated unprivileged user/container with only disposable data; restrict network egress; keep MCP stdio/local; disable writes and unnecessary integrations; configure both chat and embedding locality explicitly; fix ingestion result/error handling; add total concurrency, byte and cost limits; and test crash recovery with backups. Model/service costs and terms are separate from the MIT code license. No accounts, paid calls or installations were used for this review.

---

**Attribution:** [wmentor/go-magnetar](https://github.com/wmentor/go-magnetar), Mikhail Kirillov, MIT. All implementation citations are pinned to the reviewed SHA; metadata and alternative links are explicitly mutable.
