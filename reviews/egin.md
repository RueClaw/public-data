# Egin (zaidmukaddam/egin)

**Repo:** https://github.com/zaidmukaddam/egin

**License:** [MIT][license]; preserve Zaid Mukaddam's copyright and permission notice in substantial copies. Dependencies and hosted services retain separate terms.

**Reviewed:** 2026-11-29 (UTC)

**Revision:** `35976b180ff69d6c07285bd4a0569324dce51a7b`, main and tag v0.1.6; root Rust runtime, npm client/proxy, tests, packaging and selected benchmark documentation.

**Verification:** Static source review only; no installation, build, source execution, model calls, sandbox downloads, hardware tests or live security probes.

**Stack:** Rust, Tokio, Axum, SQLite/libSQL, reqwest/rustls, microsandbox; TypeScript clients and framework bindings.

**What it is:** A filesystem-first agent runtime: describe an agent in a directory, then run, chat with, serve, evaluate or benchmark it through one Rust binary.

---

## Verdict

⚠️ **Interesting — substantive durability engineering, not a secure-by-default agent appliance.** Egin combines an unusually coherent folder interface with stored-message recovery, durable approvals and multiple execution backends. Pilot it with an explicitly selected sandbox and trusted agent files; local fallback, host-side integrations, soft spending limits and a broken-looking container build recipe prevent an unqualified deployment recommendation.

## What It Is

An agent folder contains TOML configuration, instructions, memory, skills, executable tools, middleware, hooks, connections, schedules and nested subagents. This is an actual runtime, not merely a prompt collection: the CLI drives a model/tool loop, HTTP sessions and replayable SSE, while the npm package exposes browser clients, React/Vue/Svelte bindings and a server-side proxy. [README][readme] [CLI][cli] [npm manifest][npm]

Its natural user is a developer building a small backend agent or comparing harness behavior without introducing an entire orchestration platform. The attractive abstraction is portable configuration plus a common runtime; it does not make arbitrary tool scripts portable, remove provider accounts, or turn all execution into a microVM. Agent directories are trusted executable packages, not passive documents.

## Stack

| Layer | Tech |
|-------|------|
| Runtime and API | Rust 2021, Tokio, Clap, Axum; reqwest with rustls |
| Durable state | SQLite through bundled rusqlite; optional libSQL HTTP pipeline |
| Models and retrieval | Chat Completions, Responses, Claude adapters; configurable model/search providers |
| Tool execution | microsandbox pinned to 0.7.15; local host, E2B, Vercel, Daytona and Docker adapters |
| UI and clients | Ratatui/Crossterm terminal; TypeScript clients and framework adapters |
| Retrieval and documents | SQLite FTS5, PDF/XML/spreadsheet/archive parsers |

The Cargo lockfile is committed. Pinning the beta microVM dependency is sensible, but this is a sizeable native/network/parser dependency surface, not a dependency-free binary. No vulnerability or transitive-license audit was performed. [Manifest][cargo] [Lockfile][lock]

## Key Features

### Folder-first composition with real extension points

Profiles, tools, skills, MCP connections and nested agents share one loader and execution path. Middleware can block calls; a done hook can send the model back to continue its work. Hooks and middleware execute on the **host**, including when ordinary tools use a VM. A failed done hook lets the answer stand, so it is not a fail-closed verification gate. Review these files before loading an unfamiliar agent. [Loader][loader] [Tools][tools] [Hooks][hooks]

### Recovery that acknowledges uncertain effects

The loop replays persisted messages rather than simply restarting the prompt. Before unsafe calls it records a started event; a non-durable call found interrupted is reported as having unknown effects rather than automatically repeated. Approval decisions are retained. This is much better than blind retries, but reconciliation is then delegated to the model/operator, not an exactly-once guarantee. Tools marked durable are allowed to replay, increasing the importance of their own journal/idempotency contract. [Loop][loop] [Recovery tests][looptests]

### A usable application boundary

The API provides session creation, uploads, approvals, cancellation and event replay. Non-loopback serving requires a token; session routes are bearer-protected when configured. The TypeScript proxy builds fresh upstream headers, keeps the token server-side and can derive a user ID from application authentication. These are thoughtful primitives rather than a complete identity system. [Server][server] [Proxy][proxy]

### Evaluation is part of the product

Eval, bench, evolve and report commands are shipped alongside serving. The results document reports GAIA and FrontierHarness wins, discloses contamination filtering and small-sample variation, and explains that final-answer-at-budget behavior affects comparison scores. Those are **author-reported results**, not measurements reproduced here. Altered environments, different stop behavior, selected model subsets and task-specific audits preclude reading the headline as universal superiority. [Results][results] [README benchmark caveats][readme]

## Architecture

The entry point loads environment settings, selects a TLS provider and starts Tokio. The agent loader resolves profiles/config and execution mode. Shared App state holds the store, event bus, provider clients and runtime bookkeeping. The agent loop reconstructs context from stored messages, calls a model, authorizes tools, applies middleware, executes them, and records results. HTTP and terminal interfaces drive that same core. [Entry point][main] [App][app] [Loader][loader] [Loop][loop]

The store separates messages, events, statistics, ownership and queued input. Local writers wait up to 60 seconds for SQLite locks; remote libSQL requests use one worker and deliberately retry connection failures rather than ambiguous writes. The server uses runner leases (10-second renewal, 30-second stale threshold) to adopt interrupted runs. Cross-instance streams catch up from stored events; token deltas themselves are not durable. An additional step interface passes complete state into and out of bounded work for serverless hosts. [Store][store] [Server][server] [Step][step]

### Persistence and recovery limits

- Back up the agent directory, database consistently (including SQLite WAL considerations), workspace, memory, OAuth files and any separately hosted store. Session durability does not imply workspace durability: cloud sandbox workspaces are seeded once and are not automatically synchronized back, according to the README. [README][readme]
- Egin's App event emitter discards event-insert errors with `.ok()` and still broadcasts. The unsafe-call marker is emitted through that path, so loss of a marker under database failure weakens the interrupted-effect defense. This is a static failure-path observation, not a reproduced fault injection. [App][app] [Loop][loop]
- A completed model response is reusable **after persistence**; death between provider completion and storing it can still require another paid call. Do not interpret “completed model calls are never repeated” as a distributed transaction with the model provider.
- Schedules are in-process sleeping tasks started by each server. The inspected scheduling path has no durable missed-tick ledger or distributed schedule claim; multiple serving processes can each start scheduled sessions. Session leases do not automatically deduplicate schedule creation. [Server][server]

## Security, Privacy and Cost

### Isolation is explicit, not automatic assurance

`sandbox = "auto"` chooses microsandbox only when supported; otherwise it warns and selects local execution. Local tools run with the process user's filesystem authority. `read_file` is classified safe and invokes `cat -- <path>` without a workspace-confinement check: in local mode even default approvals do not prevent reading arbitrary user-readable files. The process working directory is not a sandbox. Default VM egress is unrestricted. Subagents use their parent's sandbox, and session VMs mount the same agent workspace; separate sessions are not necessarily isolated data tenants. [Loader][loader] [Tools][tools] [Sandbox][sandbox] [README][readme]

The local command helper removes a fixed credential-name list, not the entire inherited environment. That list omits `EGIN_STORE_TOKEN` and arbitrary custom provider-key environment names, while the store explicitly consumes the former. Stdio MCP children inherit the environment and configured additions without that helper. Treat local tools, hooks and MCP servers as trusted code; secret removal is defense-in-depth, not containment. OAuth files do receive Unix 0700/0600 directory/file protection. [Sandbox][sandbox] [Store][store] [MCP][mcp] [OAuth][oauth]

### Network and tenant boundaries need an application

`X-Egin-User` is a trusted backend assertion, not a signed user credential. Omission grants operator-wide access. Use the proxy with an actual user resolver, do not expose the operator token to browsers, and enforce access/TLS at the deployment boundary. No permissive CORS middleware was found in the inspected router; lack of CORS is not authentication. [Server][server] [Proxy][proxy]

Web fetches execute through the host HTTP client, not the tool VM. Direct/raw fetch paths accept URLs without a private-address/redirect destination guard in the inspected code. Domain exclusions are content-selection controls, not a general SSRF defense. Restrict host egress independently; do not assume VM network rules protect internal host services from model-directed fetches. This is a static risk finding, not a live exploit test. [Web][web] [Tools][tools] [App][app]

### Durable data and spending are broader than the binary

Prompts, retrieved content, attachments and tool output may be sent to configured model/search/MCP providers; cloud sandbox providers receive workspace data. Persistent transcripts, outputs, uploads, memory and optional JSON event logs need retention and access controls. OTLP is configurable, not proof that all operational data stays local. [README][readme] [App][app]

`max_cost` defaults to zero (disabled). When enabled, the loop checks recorded cost between calls and allows one final tools-off answer after reaching the limit. Missing pricing information contributes zero in the inspected accounting path. Therefore this is a soft model-cost guard, not an all-in prepaid ceiling: search, sandbox, storage and other service charges need separate budgets, and even model cost can overshoot. [Loader][loader] [Loop][loop]

## Maturity, Packaging and Verification

Anonymous GitHub metadata on 2026-11-29 showed 39 stars, 2 forks and 0 open issues; the repository was created November 24 and last pushed November 26. These are an early-publication snapshot, not quality evidence. Seven releases v0.1.0–v0.1.6 were listed. Latest v0.1.6 was published 2026-11-26T17:42:17Z, has no attached release assets, and its tag resolves to the reviewed SHA. Cargo and npm manifests both declare 0.1.6. npm platform packaging exists, but published registry binaries were not downloaded or matched to source. [Public metadata][metadata] [Releases][releases] [Tag][tag]

There are substantial Rust integration tests for recovery, approval persistence, HTTP ownership, channels, sandboxing, rate limits, shared stores and step execution, plus TypeScript proxy/client tests. Their presence is valuable evidence of intended contracts, **not a passing result**. No GitHub Actions workflows were present in the tracked tree; anonymous Actions runs and reviewed-commit check-runs APIs each returned total_count 0. No tests, clippy, formatting check or build were run during this review. [Tests][tests] [Client tests][clienttests] [Actions metadata][actions] [Checks metadata][checks]

The checked-in Dockerfile copies source and templates but omits `catalog/` and `site/src/content/docs/`, both required by compile-time `include_dir!` macros. That is a concrete static packaging inconsistency: expect the documented image build to fail until those inputs are included. The runtime image also declares no non-root user. Neither issue was tested by building or running the image. [Dockerfile][docker] [Catalog embedding][catalog] [Docs embedding][cli]

## Comparison

These are architectural fit comparisons, not new head-to-head tests or current feature audits of the alternatives.

| Aspect | Egin | LangGraph | Temporal |
|--------|------|-----------|----------|
| Primary abstraction | Agent folder and common executable | Explicit application graph/state | Durable workflows and activities |
| Best fit | Small agent backends and harness experiments | Custom branching agent applications | Long-lived business processes with explicit effect contracts |
| Tradeoff | Low ceremony, host/config trust remains substantial | More application code and integration work | More infrastructure and workflow modeling; not a turnkey model agent |

Consider [LangGraph](https://github.com/langchain-ai/langgraph) when explicit graph topology matters more than folder convention; consider [Temporal](https://github.com/temporalio/temporal) when durable effect orchestration is the primary problem. Neither removes tool sandboxing or application authorization responsibilities. Egin's useful differentiator is packaging execution, serving, clients and evaluation together, not a demonstrated replacement for either system.

## Self-Hosting Notes

1. Pin the reviewed release/source and audit executable agent files. Do not start by trusting an arbitrary template directory or MCP command.
2. Select the intended sandbox explicitly; fail closed rather than relying on auto fallback. Use a dedicated low-privilege account, minimal environment, narrow mounts and independent host/network controls.
3. Keep serving behind authenticated application routing and TLS. Configure the proxy's user resolver for multi-user access; protect the operator token.
4. Retain the full agent state and export cloud workspace artifacts deliberately. Test crash recovery, interrupted external effects, approval replay and restore under your actual backend.
5. Set provider-side budgets as well as Egin limits; establish log/transcript retention and data-processing policy before supplying sensitive files.
6. Correct and validate the container packaging inputs and non-root runtime before relying on the Docker recipe. Run the project's mock tests in a secret-free environment, then separately authorize real sandbox/provider acceptance tests.

## Evidence and Limits

Anonymous source/API access, canonical review deduplication, exact tag/SHA, source paths, release metadata and CI metadata were checked. Analysis is selective static inspection, not a comprehensive audit of all adapters or third-party dependencies. Benchmarks, crash behavior, networking findings, deployment success and provider billing were not independently exercised. No source code was extracted into separate reusable artifacts.

---

**Attribution:** Zaid Mukaddam / [zaidmukaddam/egin](https://github.com/zaidmukaddam/egin), MIT.

[readme]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/README.md
[cli]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/cli.rs
[npm]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/npm/egin/package.json
[cargo]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/Cargo.toml
[lock]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/Cargo.lock
[loader]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/agent/mod.rs
[tools]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/tools/mod.rs
[hooks]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/agent/hooks.rs
[loop]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/agent/run.rs
[looptests]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/tests/agent_loop.rs
[server]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/server/mod.rs
[proxy]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/npm/egin/src/proxy.ts
[results]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/site/src/content/docs/results.md
[main]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/main.rs
[app]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/app.rs
[store]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/store.rs
[step]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/agent/step.rs
[sandbox]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/sandbox/mod.rs
[mcp]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/tools/mcp.rs
[oauth]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/tools/oauth.rs
[web]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/tools/web.rs
[tests]: https://github.com/zaidmukaddam/egin/tree/35976b180ff69d6c07285bd4a0569324dce51a7b/tests
[clienttests]: https://github.com/zaidmukaddam/egin/tree/35976b180ff69d6c07285bd4a0569324dce51a7b/npm/egin/test
[docker]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/Dockerfile
[catalog]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/src/catalog.rs
[license]: https://github.com/zaidmukaddam/egin/blob/35976b180ff69d6c07285bd4a0569324dce51a7b/LICENSE
[metadata]: https://api.github.com/repos/zaidmukaddam/egin
[releases]: https://github.com/zaidmukaddam/egin/releases
[tag]: https://github.com/zaidmukaddam/egin/releases/tag/v0.1.6
[actions]: https://api.github.com/repos/zaidmukaddam/egin/actions/runs?per_page=1
[checks]: https://api.github.com/repos/zaidmukaddam/egin/commits/35976b180ff69d6c07285bd4a0569324dce51a7b/check-runs
