# Hono (honojs/hono)

**Repo:** https://github.com/honojs/hono
**License:** MIT; retain the copyright and permission notice in copies or substantial portions. Dependencies and adapters have their own terms.
**Reviewed:** 2026-12-08 (UTC)
**Revision:** f2d18687692ee6300620f80f392f9eaea2c1ab29 — main at retrieval and peeled release tag v5.0.0. Scope: core dispatch, routers, selected middleware/helpers, adapter manifests and AWS Lambda conversion, tests, CI, benchmark harnesses and migration documentation.
**Verification:** Static review only. No source execution, dependency installation, application probes, tests or benchmarks run.
**Stack:** TypeScript, ESM, Fetch API, Web Streams and Web Crypto; no production dependencies declared in the core package.
**What it is:** A compact HTTP framework for typed APIs and server-rendered applications across edge and server JavaScript runtimes.

---

## Verdict

✅ **Deploy candidate—with explicit application security and a tested v5 migration.** Hono has a coherent standards-based boundary, useful middleware and substantial cross-runtime test infrastructure. The just-released v5 changes runtime packaging, Node requirements, routing semantics and signed cookies: it is not a drop-in upgrade. Recent routing and parsing advisories make patch discipline and negative authorization tests mandatory; a sound framework does not make an application secure.

## What It Is

Hono maps a Web-standard Request to a Response through a router and ordered middleware. It suits teams wanting one HTTP programming model across Workers, Bun, Deno and Node, without adopting a database or full application platform. Typed environment bindings and context variables connect the portable request layer to platform services. The project also includes JSX, a typed client and streaming helpers; these are optional capabilities, not a promise of identical hosting behavior. [1][2]

The anonymous GitHub API reported a public repository, 33,450 stars, 1,551 forks, 385 open issues/PRs combined, and last push 2026-12-08T02:38:43Z. These are a dated activity snapshot, not quality or safety evidence. The latest release endpoint returned v5.0.0, published 2026-12-08T02:22:51Z; its annotated tag peels to the reviewed SHA. The commit is dated 2026-12-08T02:13:50Z. [3]

## Stack

| Layer | Technology / responsibility |
|---|---|
| HTTP core | TypeScript; Fetch Request/Response and per-request Context |
| Routing | SmartRouter selecting RegExpRouter or TrieRouter; alternate presets available |
| Middleware | Ordered async composition; auth, CORS, CSRF, headers, validation and limits are opt-in |
| Runtime | v5 ESM; Node >=22.12.0; separately versioned runtime adapter packages |
| UI / client | Optional JSX, streaming and typed client; experimental handler/schema and signal APIs |
| Database / jobs | Application-selected storage, queues, transactions and recovery |
| Dependencies | Core manifest has devDependencies but no runtime dependencies; adapters and applications expand the graph |

## Key Features

### Portable boundary, not portable infrastructure

The Request/Response contract is the strongest design choice. Hono itself is not an HTTP socket server, TLS terminator or durable execution engine. Node needs its serving integration (notably the separate node-server project); Workers can accept the fetch entry point. Lambda adapters translate event variants, headers, cookies and binary bodies. WebSockets, static files, bindings, connection information and streaming flush behavior remain runtime-specific. AWS Lambda and Bun manifests inspected here declare independent versions 1.0.2 and 1.0.1, respectively; their older Node engine floors do not override the v5 core requirement. [2][4]

### Small core with useful typed composition

Default Hono constructs SmartRouter with RegExpRouter first and TrieRouter second. On first match SmartRouter tries the registered route set, falls back on UnsupportedPathError, then binds the selected matcher. It is not benchmarking alternatives on every request. Routes should be registered before serving. Composition preserves registration order and request route index across next(), rejects multiple next() calls, and routes thrown values through error handling. This is a readable, efficient foundation, but middleware scope and ordering form part of the authorization boundary. [5]

### Validation is executable policy, not a TypeScript assertion

The base validator extracts a target and invokes application validation. JSON/form extraction is media-type dependent; an unsupported type yields an empty object, so required fields and explicit media-type policy matter. Consume validated values rather than subsequently reparsing untrusted raw input. v5 makes req.json() return unknown by default, but supplying a generic type still does not validate it. The experimental defineHandler API supports Standard Schema request/response validation without adding a schema library to core. Optional response validation is not a universal response filter, particularly for raw Response paths. [6]

## Architecture

The important boundaries are router → composed middleware → Context/handler → Response, with the adapter outside that core. HTTPException can supply an explicit response; other errors default to logging and a generic 500. v5 wraps non-Error throws for onError rather than allowing them to escape app.fetch(). Production applications should install structured, redacted error logging and avoid returning sensitive custom exception messages. [5][7]

Strict trailing-slash handling and v5 wildcard changes deserve route regression tests. The migration guide also removes app.mount() in favor of middleware, moves runtime imports to @hono/* packages, removes Cloudflare Pages support, and changes signed-cookie signatures to bind the name as well as the value. Existing v4 signed cookies fail v5 verification and must be reissued; plan for authentication/session disruption and rollback compatibility. The release describes v4 as security-fixes-only through the end of April 2027. [4][8]

## Security and Operational Boundaries

### Defaults and authentication

A new Hono application does not automatically install authentication, authorization, CSRF protection, secure headers, request size limits or timeouts. Basic/Bearer helpers use timing-safe comparison paths, and Bearer supports an application verifier; they do not provide account lifecycle, session revocation, rate limiting or object-level access control. JWT middleware requires a configured algorithm and key and checks signature validity. Its verifier checks exp/nbf/iat when present; it does not require every token to contain an expiry. Configure expected issuer/audience and enforce required claims, tenant scope, revocation and key rotation in application policy. Keep secrets in the hosting platform's secret/binding facility and out of source and logs. [9]

cors() defaults to wildcard origin when explicitly installed, with credentials not enabled by default; absent an explicit allowed-header list, it can reflect requested preflight headers. For credentialed browser APIs configure exact allowed origins and minimal methods/headers. CORS is a browser read-access policy, not server-side authentication or a CSRF solution. csrf() checks unsafe methods with form/plain/ping media types (missing Content-Type treated as text/plain); either allowed Origin or allowed Sec-Fetch-Site suffices, with same-origin defaults. It is not a general token-based CSRF mechanism or protection for unsafe GET handlers. Validate the proxy-derived origin and application content-type rules. [10]

secureHeaders() is also opt-in. Once installed it supplies headers including HSTS, nosniff and SAMEORIGIN framing, but does not invent an application CSP. Design CSP and cookie Secure/HttpOnly/SameSite policy deliberately; ensure HTTPS and proxy/header trust are correctly configured. Signed cookies are integrity protection, not encryption or a session store. [11]

### Body and time limits are narrower than resource isolation

bodyLimit({maxSize}) returns 413 by default. For a Content-Length without Transfer-Encoding, it trusts the declared length; for unknown/chunked length it reads the body before the handler into a growing bounded buffer. This fixes retained-per-chunk overhead, but parsing and concurrent requests still require additional memory and admission limits. The trusted-length fast path depends on the runtime/adapter enforcing HTTP framing. Apply limits before parsers, and set server/proxy header, body, connection and upload deadlines too. [12]

timeout() races next() against a timer and returns a default 504 on expiry. It does not cancel losing work, abort a database operation, undo a side effect, or enforce a streaming lifetime after the response has returned. Propagate AbortSignals to cooperative upstream calls, bound queues/concurrency, set database deadlines, and make writes idempotent. CPU-bound JavaScript can also delay the timer. These are application/runtime responsibilities, not guarantees supplied by this middleware. [12]

### Streaming, cancellation and failures

Streaming uses TransformStream and awaited writer writes, allowing backpressure rather than unlimited eager output. Cancellation triggers abort subscribers; applications should use onAbort to release subscriptions and cancel upstream producers. The helpers swallow write/close failures, and callback errors are handled by a stream-specific error callback or logging. After headers are sent, normal onError cannot replace the response with a new status. Define an in-band error protocol, cleanup in finally, heartbeat/deadline policy and reconnect semantics for SSE. Whether a disconnected client reaches the cancellation hook promptly depends on the serving adapter/proxy. [13]

### Recent advisories: patching is essential

The public advisory endpoint was sampled for its first 20 entries, not exhaustively audited. Particularly relevant examples:

| Advisory | Reported affected versions / fix | Deployment significance |
|---|---|---|
| [GHSA-586x-c76g-h528](https://github.com/honojs/hono/security/advisories/GHSA-586x-c76g-h528), Nov 26 | >=4.5.0, <4.13.23; fixed 4.13.23; v5 rc.0–rc.1 separately listed affected | Constrained-parameter alternation could make except() skip middleware; except() uses TrieRouter even when the main router differs. |
| [GHSA-656w-x92q-369m](https://github.com/honojs/hono/security/advisories/GHSA-656w-x92q-369m), Nov 26 | >=4.8.0, <4.13.23 fixed 4.13.23; older >=3.11.7, <4.1.2 fixed 4.1.2; v5 rc.0–rc.1 affected | Inherited method names could pollute Object.prototype and cause later request failures when arbitrary methods reach TrieRouter. |
| [GHSA-mhwf-w6q6-q58w](https://github.com/honojs/hono/security/advisories/GHSA-mhwf-w6q6-q58w), Nov 26 | <4.13.23 fixed 4.13.23; v5 rc.0–rc.1 affected | Bun requests lacking usable host information could disagree with a front proxy's path rules; Hono-internal middleware remained consistent. |
| [GHSA-39q9-qp46-w8xg](https://github.com/honojs/hono/security/advisories/GHSA-39q9-qp46-w8xg), Nov 11 | >=4.12.16, <=4.13.17; fixed 4.13.18 | Tiny transfer chunks could exhaust memory despite a body-size limit. |
| [GHSA-92p4-j3wq-jmqx](https://github.com/honojs/hono/security/advisories/GHSA-92p4-j3wq-jmqx), Nov 11 | >=4.5.1, <=4.13.17; fixed 4.13.18 | Content-Type formatting bypass; explicitly an incomplete earlier validation fix. |
| [GHSA-46wx-v44x-9hh2](https://github.com/honojs/hono/security/advisories/GHSA-46wx-v44x-9hh2), Nov 1 | <4.13.16; fixed 4.13.16 | CSRF middleware omitted text/ping. |
| [GHSA-74fm-fwc7-3fwp](https://github.com/honojs/hono/security/advisories/GHSA-74fm-fwc7-3fwp), Nov 11 | >=4.13.11, <=4.13.17; fixed 4.13.18 | Repeated static-path decoding could bypass path-scoped middleware even after an earlier fix. |

At the reviewed final v5 source, constrained regexes are grouped, TrieRouter method maps use null-prototype objects, and targeted regression tests cover alternation and inherited method names. getPath handles a leading path-only URL; bodyLimit uses one growing buffer, validator normalizes media types, and csrf includes text/ping. This corroborates specific fixes statically; it is not a claim that every historical advisory or every adapter is fixed or that v5 is vulnerability-free. The newest advisory records leave patched_versions empty for the affected v5 prerelease range, so do not present their metadata as explicit certification of final v5. [6][10][12][14]

### Persistence and recovery belong to the application

Hono does not supply transactions, durable queues, backups, migrations or exactly-once execution. Context is request state, not persistent storage. In-memory module state may be shared between requests or lost on restart and must not become cross-user storage. Bind database/object storage/queue services explicitly; implement durable idempotency keys, retries with bounded backoff, transaction/outbox boundaries, graceful draining and restore tests. A 504 or disconnected stream does not prove a write was rolled back. Runtime background-execution facilities are not automatically durable jobs. [2][12][13]

## Maturity, Tests and Performance Evidence

The inspected tree contains 111 src test files matching *test.ts*, alongside runtime and adapter tests. CI definitions cover build/type/lint checks, Deno, Bun (including Windows), Fastly, workerd and Node 22/24/26; adapter CI builds and tests the separate packages. Actions are SHA-pinned in the sampled workflows. This is good maintenance infrastructure, not evidence that this review ran those tests or that the latest CI is green. No coverage percentage or production compatibility claim was independently established. [15]

The fetch microbenchmark compares app.fetch() overhead in fresh processes, reverses variant order and reports medians/raw rounds—useful methodology for regressions. The HTTP harness compares Hono refs with a small RegExpRouter app; defaults include one run, ten seconds and concurrency 500. That does not model authenticated APIs with databases, TLS, large uploads or slow streaming consumers. Its README says every PR is benchmarked, but the workflow actually gates performance jobs on a perf label. No throughput numbers were reproduced, and neither the README's “ultrafast” nor release package-size/agent-productivity claims are independent measurements here. [16]

## Comparison

| Aspect | Hono | Alternatives |
|---|---|---|
| Fetch-first edge/server portability | Main strength, with adapter caveats | itty-router for a smaller routing-only abstraction; fewer built-in facilities |
| Node-specific API services | Good when portability is valuable | Fastify for Node-focused plugins and schema-oriented request/response lifecycle |
| Existing Node middleware investment | Different Request/Response model | Express avoids migrating a mature Express middleware estate |
| Bun-first typed application | Supports Bun without making it the sole design target | Elysia is worth evaluating for Bun-centered ergonomics and schema integration |

These are architectural selection criteria, not measured rankings or fresh audits of the alternatives. Avoid switching an adequate existing service solely on router microbenchmarks. A related [workerd review](workerd.md) discusses runtime-level boundaries that an HTTP framework cannot replace.

## Self-Hosting Notes

1. Pin compatible core and adapter versions; review the v5 migration and choose a supported runtime. Test signed-cookie reissuance and rollback before deployment.
2. Put TLS, trusted host/proxy handling, request framing, aggregate limits and connection deadlines at the serving boundary. Do not rely solely on an edge path allowlist.
3. Install authentication/authorization, validation, security headers and CSRF controls deliberately. Test malformed paths, encoded separators, wildcard exclusions, content-type variants and unauthorized object access through the actual adapter.
4. Define streaming cleanup, abort propagation and bounded concurrency. Use transactional persistence and idempotent operations for work that may outlive a request.
5. Recheck core and adapter advisories on upgrades; verify CI and run application/runtime integration, load and disconnect tests. Static source review cannot replace these deployment gates.

## Evidence and Limitations

Anonymous public metadata and HTTPS source acquisition established public eligibility. Canonical-source deduplication found no existing review to refresh. Source links below are pinned to the reviewed commit; release/advisory/API pages are mutable. This is a bounded static sample, not a penetration test, complete dependency audit, npm tarball comparison, full adapter audit or certification. No accounts, paid calls, upstream code execution or deployment probes were used. No upstream code was extracted for reuse.

[1]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/README.md
[2]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/package.json
[3]: https://api.github.com/repos/honojs/hono
[4]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/docs/MIGRATION.md
[5]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/compose.ts
[6]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/validator/validator.ts
[7]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/hono-base.ts
[8]: https://github.com/honojs/hono/releases/tag/v5.0.0
[9]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/utils/jwt/jwt.ts
[10]: https://github.com/honojs/hono/tree/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/middleware
[11]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/middleware/secure-headers/secure-headers.ts
[12]: https://github.com/honojs/hono/tree/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/middleware/body-limit
[13]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/utils/stream.ts
[14]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/router/trie-router/router.test.ts
[15]: https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/.github/workflows/ci.yml
[16]: https://github.com/honojs/hono/tree/f2d18687692ee6300620f80f392f9eaea2c1ab29/benchmarks

Additional exact-source evidence: [SmartRouter](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/router/smart-router/router.ts), [default Hono](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/hono.ts), [timeout](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/middleware/timeout/index.ts), [stream helper](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/helper/streaming/stream.ts), [handler schemas](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/helper/handler/define-handler.ts), [URL fixes](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/src/utils/url.ts), [Lambda adapter](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/adapters/aws-lambda/src/handler.ts), [adapter CI](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/.github/workflows/ci-adapters.yml), [performance workflow](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/.github/workflows/perf.yml), [license](https://github.com/honojs/hono/blob/f2d18687692ee6300620f80f392f9eaea2c1ab29/LICENSE).

---

**Attribution:** Yusuke Wada and Hono contributors, honojs/hono, MIT. Analysis is independent of the project.
