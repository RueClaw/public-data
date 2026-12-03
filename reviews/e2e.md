# e2e (e2e-inc/e2e)

**Repo:** https://github.com/e2e-inc/e2e
**License:** Apache-2.0; commercial reuse permitted subject to license/NOTICE obligations and patent terms.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** `02191ce4dce82e0d5ad72201fb5321a1a5e9897b` (main snapshot); scope: runner, core agent/cache/session machinery, MCP, web credentials, ACP, telemetry, manifests, selected tests and CI. Mobile/desktop/cloud integrations were surveyed, not exhaustively audited.
**Release:** e2e@0.26.1, published 2026-12-02; tag points to 26eb3231f29b0015bdc1725f648b30086868677d. The reviewed main revision is not that release.
**Verification:** Static source inspection only. No dependency installation, source execution, test runs, accounts, model calls, or live security probes.
**Stack:** TypeScript/Node.js, Playwright, agent-device, optional AI SDK, MCP/ACP, Rust/N-API desktop driver.
**What it is:** An end-to-end test framework combining exact locators with natural-language agent steps, across web and mobile, with experimental desktop/Electron engines.

---

## Verdict

⚠️ **Interesting — pilot on isolated test infrastructure, not as a blanket deterministic or sandboxed release gate.** The strongest idea is a common runner for deterministic assertions, agent exploration and assertion-backed action replay. There is substantial implementation and test investment, but strict cache is not a universal no-model switch; MCP exposes full Node execution, and credential/network boundaries need deliberate containment.

## What It Is

The project targets developers who want an agent to traverse changing interfaces while retaining conventional assertions for important outcomes. Its README explicitly separates model-free locator tests from live semantic judgments and recorded action replay. The MCP server lets an external coding agent operate an app and collect repeatable test lines without the server needing its own model. These are different authority paths, not interchangeable safety modes. [1][2]

Anonymous GitHub metadata on the review date reported 14,703 stars, 825 forks, 140 open issues/PRs combined, and a last push at 2026-12-03T17:28:22Z. The latest three open items sampled were PRs, not a representative defect survey. Popularity and recency establish attention, not reliability. The README explicitly calls the project pre-1.0 with possible minor-release API/config changes. [1][13]

## Stack

| Layer | Technology / responsibility |
|---|---|
| Runner and CLI | TypeScript; e2e package 0.26.1; fixtures, workers, reporting, MCP |
| Shared core | Engine contracts, agent execution, cache, secrets, session persistence; Zod and optional AI SDK peer |
| Web | Playwright-backed Chromium, Firefox and WebKit |
| Mobile / desktop | agent-device for iOS/Android; experimental native macOS Rust/N-API and Electron engines |
| Tooling | pnpm monorepo, TypeScript, Vitest, Cargo; lockfiles committed |
| Runtime floor | Core manifest: Node ^22.22.3 or >=24.8.0 |

## Key Features

### 1. Replay is useful, but “strict” is narrower than “offline”

The core checks recording completeness and start-route context, relocates targets, replays actions and verifies an end-state delta. Non-strict divergence can hand the already-executed prefix to the live executor. Strict mode throws REPLAY_STALE for selected stale-recording reasons, including changed recorded keys, rather than silently healing them. However, missing/truncated recordings and an unavailable store can still dispatch live execution; the README warns about unrecorded/gapped steps. Built-in agent.assert, waitFor and extract still call a model. Deterministic locator assertions are the clearest model-free gate. Review reports and cache coverage rather than treating the flag as a spending or network firewall. [1][3]

### 2. Host-side secret authorization is real, but not destination authorization

Secret-fill code checks configured handles, editable/enabled fields and password purpose before resolving plaintext. This is meaningfully safer than asking the model to type a password string. It does not establish an origin allowlist: a model can navigate to another site and use an available step secret there. Text redaction does not cover arbitrary transformed values, screenshots of secrets outside secure fields, raw app logs or video. Treat app content as prompt-injection exposure and give tests disposable, least-privilege accounts. [4][5]

The web engine scopes configured headers to the request's starting origin, but redirects retain them. Its WebKit workaround explicitly returns an unscoped basic-auth credential when an allowed origin uses a default port or IPv6 host. This is a concrete implementation-backed exception, not an untested claim that all credentials are origin-confined. Avoid sensitive preview credentials across redirects and avoid this WebKit basic-auth configuration when visiting untrusted origins. [6]

### 3. MCP is a trusted local execution interface

The server uses stdio, not a public authenticated HTTP service; the launching process and MCP client's approval policy are the access boundary. The session call catalog includes run_code, which compiles ordinary JavaScript with AsyncFunction in the Node process. Dynamic imports, process and fetch are available; a test explicitly checks these capabilities. The security reference says it is on by default with no CLI disable flag and that approving the generic call tool includes it. This is intentional functionality, not a claimed exploit: connecting this MCP server grants substantially more authority than a browser-only action list. Never rely on a client-side shell restriction to sandbox a separately launched server. [2][7]

### 4. Better persistence safeguards than a plain auth-state dump

Per-run app sessions use AES-256-GCM, a random in-memory key transferred to workers via IPC, identity/expiry checks, atomic writes and restrictive creation modes. This is distinct from provider OAuth credentials, which are stored as permission-restricted JSON with atomic replacement and advisory refresh locks, not encrypted by this store. Cache recordings are unsigned executable action inputs; non-secret typed values may remain in them. Review committed recordings like test code and do not mistake file permissions for protection from the same user or a compromised runner. [8][9]

## Architecture

The e2e runner coordinates config loading, fixture/worker lifecycles and artifacts. The core package separates engine contracts from agent observation, tool dispatch, replay and recording. Engines translate that common surface into Playwright, device or desktop operations; optional providers allocate hosted infrastructure. The internal agent consumes app observations through bounded action interfaces, whereas project tools/config/tests execute with host permissions. ACP launches a separate coding-agent process; its environment helper removes designated secret variables and NODE_DEBUG but otherwise derives from the runner environment. Permission mediation is not OS isolation. [1][4][10]

Recovery is deliberately layered: per-phase fixture budgets preserve a separate teardown window after body timeout; MCP disconnect handling closes sessions and logs teardown failures; replay can continue from partial progress. None of this proves rollback of app-side effects. A payment, message or account mutation already performed is not undone by a failed end-state check or a retry. Seed isolated fixtures, make cleanup idempotent, and reconcile external effects before retrying sensitive flows. run_code timeout uses asynchronous cancellation/racing, not a separate process kill boundary. [3][7][11]

## Privacy, cost and operational fit

- Model-backed steps send instructions and observed app content to the selected provider; hosted browser/device integrations add another data processor. Local execution is not automatically local-only inference. No provider pricing, retention policy or subscription entitlement was independently verified.
- Telemetry is enabled by default. The implementation collects bounded events, random machine/session identifiers and a hashed project identifier, with opt-outs including E2E_TELEMETRY_DISABLED=1 and DO_NOT_TRACK. “Anonymous” is the project's description; persistent pseudonymous identifiers still deserve a policy decision. This review inspected construction/opt-out logic, not captured network traffic. [12]
- Screenshots, video, downloads, app stdout/stderr and saved cache values need artifact retention/access rules. The security docs are unusually explicit about redaction exceptions, including model-visible pixels. [5]
- Bounds on steps/model calls and fixture timeouts help contain work, not guarantee a dollar ceiling. Cache misses, semantic judgments, retries and hosted-device duration still cost resources. The default maxSteps is 25; it is not a cost estimate. [14]

## Tests, CI and maturity

The repository contains concrete integration tests for MCP ordinary-Node behavior, disconnects, secrets, cache replay, changed-key strict failures and encrypted session handling. The spec workflow defines lint/type checks, package tests across Node versions, browser testbed shards, fresh-install smoke tests, Bun checks and macOS Rust jobs. Actions inspected in that workflow use commit-pinned references and top-level contents: read. A PR testbed path uses model-assisted filtering when a key exists; other paths include full suites. These are workflow definitions and test assertions, not proof that this SHA passed all jobs. No test pass rate, coverage percentage, benchmark speedup or model reliability claim was reproduced. [15]

## Comparison

| Option | Prefer when | Tradeoff relative to e2e |
|---|---|---|
| Playwright Test | Deterministic web CI and browser-specific control are primary | Avoids the extra agent/replay abstraction; does not by itself provide this cross-engine natural-language layer |
| Maestro | Mobile-first declarative UI flows are enough | Simpler mobile-oriented flow model; different extensibility and semantic-agent tradeoffs |
| Appium | Broad device/platform automation and an established driver ecosystem matter | More driver/infrastructure assembly; no equivalent built-in assertion-backed agent replay implied |
| e2e | A shared developer workflow across locator tests, agent steps and MCP is valuable | More policy surfaces, evolving APIs and provider-dependent behavior to qualify |

Alternatives are fit comparisons, not head-to-head performance tests. Public upstreams: [Playwright](https://github.com/microsoft/playwright), [Maestro](https://github.com/mobile-dev-inc/maestro), [Appium](https://github.com/appium/appium).

## Self-Hosting Notes

This is primarily a local/CI runner, not a multi-tenant service to expose. Pin package and engine versions; validate against the exact browser/device combination. Put untrusted PR code and MCP in a separate least-privilege environment without production secrets or write tokens. On Linux, Chromium's sandbox is opt-in in the inspected implementation; enable it where supported, but retain an external isolation boundary. Restrict egress independently when no model/network use is permitted. Use exact locator assertions for release-critical invariants; audit replay coverage, retained artifacts and cloud cleanup behavior before broader deployment. No deployment was attempted. [6][16]

## Evidence and limits

Source-file citations below are pinned to the inspected main commit; repository metadata and release listings are mutable. Anonymous public access and canonical repository identity were checked; existing public reviews/index were searched and no matching review was found. This is a bounded architectural/security review, not a dependency audit, penetration test or assurance of every adapter. External service behavior, credentials, published package equivalence and CI results remain unverified.

1. [README and package surface](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/README.md)
2. [MCP stdio server](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/src/mcp/server.ts)
3. [Replay decisions and handoff](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/src/agent/step-cache.ts)
4. [Secret fill authorization](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/src/agent/secrets.ts)
5. [Security reference and documented exceptions](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/docs/reference/security.mdx)
6. [Configured browser credential routing](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/web/src/protected-app.ts)
7. [Ordinary Node MCP execution](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/src/session-tools/run-code.ts)
8. [Encrypted app session store](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/src/run/sessions.ts)
9. [Provider OAuth credential store](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/src/oauth/store.ts)
10. [ACP process and permission mediation](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/acp/src/session.ts)
11. [Per-phase recovery budgets](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/src/run/budget.ts)
12. [Telemetry construction and opt-outs](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/src/telemetry/telemetry.ts)
13. [Public GitHub repository metadata](https://api.github.com/repos/e2e-inc/e2e)
14. [Agent limits](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/src/config/agent.ts)
15. [Spec CI definition](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/.github/workflows/spec.yml)
16. [Chromium sandbox default](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/web/src/browser-connection.ts)

Additional checks: [MCP tests](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/tests/integration/mcp-run-code.test.ts), [Replay tests](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/tests/integration/trace-cache-replay.test.ts), [Core manifest](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/core/package.json), [Runner manifest](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/packages/e2e/package.json), [License](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/LICENSE), [NOTICE](https://github.com/e2e-inc/e2e/blob/02191ce4dce82e0d5ad72201fb5321a1a5e9897b/NOTICE). [Release](https://github.com/e2e-inc/e2e/releases/tag/e2e%400.26.1).

**Attribution:** e2e-inc/e2e; NOTICE credits TesterArmy, Inc., copyright 2026. Apache-2.0. No source code extracted.
