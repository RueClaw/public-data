# Pinpoint (multipletwigs/pinpoint)

**Repo:** https://github.com/multipletwigs/pinpoint
**License:** MIT, copyright 2026 multipletwigs; preserve copyright and permission notices for substantial reuse.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** `172a626d38e6a19a00623065bd4557437187fbae`, main, committed 2026-12-21 UTC. Scope: Node recorder/CLI/view modules, Go runtime/compiler hooks, viewer, manifests, documentation and checked-in tests.
**Verification:** Static source review only; no upstream installation, builds, tests, traced applications, viewer probes or performance measurements. Guide rendering is separate from product verification.
**Stack:** TypeScript/Node load hooks and diagnostics channels; Go AST/compiler hooks; React/Vite; local JSONL.
**What it is:** Local execution evidence for coding agents: arguments, results, timing, errors and HTTP activity without adding tracing calls to application source.

## Verdict

⚠️ **Interesting — useful for a disposable development reproduction, not yet a production flight recorder.** Compact call trees, drill-down commands and accounting for hidden calls are well targeted. Sensitive capture defaults, incomplete historical values, invasive Go instrumentation and unverified package/source equivalence make unrestricted use premature. No source edits does not mean no behavioral effects.

## What It Is and Architecture

`pinpoint run` instruments an existing command. Node modules under configured roots are rewritten as they load; typed-array columns and AsyncLocalStorage track calls. Go uses a PATH shim and `-toolexec`, rewrites application functions, and patches copies of runtime, os and net/http sources in the build pipeline. Both emit JSONL for `list`, `show`, `call`, `find`, `top`, `diff` and the browser viewer. Go leaves application source and go.mod untouched but substantially changes the compiled program. [E1–E4]

### Provenance snapshot

The source package says **usepinpoint 1.2.0**, while anonymous npm `latest` returned **2.0.0**, without a `gitHead`, on the review date. This review does **not** certify the npm tarball as equivalent to this commit. GitHub releases returned an empty list. The remote tag `packages/pinpoint-go/v0.1.0` peeled to `60f916d9a381f6f4f62cbfc4aa80c0064e66d5da`, not reviewed HEAD. Public metadata showed 20 stars, 0 forks, 0 open issues and last push 2026-12-21T17:27:59Z: activity, not quality evidence. [E11]

## Key Findings

### 1. Compact evidence is intentionally incomplete

Default spine mode keeps calls with HTTP edges, errors, at least 5 ms duration, or still-open work, plus necessary ancestry. Quick calls become counts and first/last samples; deeper hidden work is summarized by the five most frequent functions. Full detail applies to future traces: it cannot restore discarded historical arguments. Node defaults to holding object references and previewing them later, so an argument mutated after entry can appear with its later state. `[long-lived]` suppresses repeated object identities, not proven-unchanged values. [E1, E2]

The default 2^20-slot Node ring bounds call slots, not the entire process or disk. An overwritten root increments `stats.overwritten` and drops that trace. Quiet periods and lifetime rules split traces; late work and downstream services do not form a complete distributed history. Worker threads, constructors, accessors and async generators are omitted, as are node_modules function bodies and require-loaded files under tsx. Node http edges omit bodies; fetch/undici edges can capture them. Inspect metadata and omissions before treating absence as evidence. [E1, E2, E4]

### 2. Local does not mean redacted or private-by-permission

No configurable redaction/allowlist layer was found in the reviewed capture paths. Arguments, results, error messages, URLs including queries, and outgoing bodies may contain secrets; the README explicitly warns of this. Node previews avoid getters/proxies and limit depth/items, but these are not redaction. Go avoids unsafe mutable-container inspection, yet `safeErrorString` calls application `Error()` methods: recovering panics cannot prevent side effects or blocking. The blanket documentation claim that describing values never runs app code should not be generalized to Go. [E1, E2, E6]

Node writes with default filesystem permissions; Go requests 0644 files and 0755 directories, subject to umask. Neither enforces owner-only storage. Files grow until manually cleared; size warnings are not rotation or quotas. Clear removes traces and human annotations, not all metadata/control sidecars or transform/build caches, and is not secure erasure. `clear --keep` explicitly acknowledges losing concurrent appends during replacement. Stop recording before retention operations when completeness matters. [E4, E7]

### 3. Viewer isolation is thoughtful, but trusts local processes

The viewer binds **127.0.0.1**, checks Host and Sec-Fetch-Site, rejects Origin-bearing worktree registration, requires matching Origin and JSON for mutations, and sends no-store/nosniff on API responses. These are meaningful browser-origin defenses, not a broadly exposed unauthenticated server by default. There is no user authentication: local processes can register absolute trace-file paths and use the API under the viewer account. Do not publicly tunnel it or treat it as a multi-user service. [E8]

Static robustness concerns remain: URI decoding occurs outside a catch; JSON parsing inside fulfilled promise callbacks has no trailing rejection handler; the body reader rejects above 64 KiB but keeps appending rather than stopping consumption. These are code-level findings, not reproduced availability failures. [E8]

### 4. Instrumentation can change the diagnosed program

Node async functions gain wrappers/frames and additional promise handling. Inserted identifiers (`__t`, `__tc`, `__te`) are fixed rather than hygienically selected: colliding application bindings can affect compilation or resolution. Tests do not establish equivalence for all JavaScript. [E3, E10]

Go correlation inherits scalar goroutine state through patched `newproc1`, with context fallback for workers; it is not cross-service propagation. Functions gain named results and deferred recover/re-panic machinery. HTTP wrappers preserve Flusher and Hijacker but not every optional interface, such as Pusher, so type-assertion behavior can differ. The Go signal handler calls `signal.Reset(sig)` and re-sends the signal without checking other application handlers, despite its non-intrusive comment. Graceful shutdown and toolchain compatibility therefore need explicit validation. [E6, E9]

### 5. Bounded previews are not fail-safe recording

Node trace appends are synchronous, outside guarded record-building, so filesystem failures can escape rather than just disable tracing. Go ignores append errors, risking silent missing evidence. Neither provides a durable retry/backpressure contract. Node synchronously decompresses captured HTTP bytes before truncating decoded text, with no output cap on that decompression call: 64 KiB retained input does not bound transient output memory. Go uses LimitReader for gzip/deflate. [E4, E6]

Exit/signal flushes help ordinary termination but cannot guarantee recovery after forced termination or machine failure. The reader ignores an unterminated last line; malformed complete lines can still fail JSON parsing. Its index/header arrays grow with trace count despite caching only one full parsed trace. No reproducible recorder-overhead benchmark suite was found in the inspected tree. The documentation's roughly 5 MB/minute on one project is a storage anecdote, not a performance guarantee. [E1, E7, E10]

## Agent and File-Edit Boundaries

Run creates default pinpoint.json when absent, and updates the nearest existing AGENTS.md or CLAUDE.md unless `"agentRules": false` is configured. It prefers AGENTS.md at the same directory level. Marker replacement preserves surrounding content; appending trims trailing whitespace; unmatched markers cause a new appended block rather than repair. Writes are direct, not atomic compare-and-swap: inspect diffs and avoid concurrent editing. No agent file is created where none exists. [E3, E12]

Trace values and URLs are application-controlled data. Clipboard prompts direct an agent to inspect traces; injected rules encourage recording and clearing. Neither makes observed text trusted instructions. HTTP responses, errors and arguments must not authorize commands, uploads or deletion. The reviewed viewer uses React text rendering rather than an observed raw-HTML injection path; agent prompt injection is a separate issue, not evidence of browser XSS. Pasting evidence into a remote assistant also changes the local-only boundary. [E12]

## Tests, Dependencies and Limits

Node tests cover inbound grouping, returned promises, source-map shifts, prompt locations, search/list, ring wrap, agent-file edits, human spans and aggregate commands. Go tests cover AST syntax/line preservation, stdlib patch patterns against current GOROOT, grouping, previews, body capture and worker context linking. Runtime tests can use a fallback goroutine-ID implementation, not the patched runtime; this is not a compatibility matrix. No GitHub Actions workflow was present in the inspected tree. **None of the upstream tests were run.** [E10]

Core npm depends on TypeScript; React and build tooling support the viewer. A pnpm lockfile is present; the Go module has no third-party requirements. CLI selection can use an explicit, locally built or PATH-provided Go binary, otherwise build bundled source: pin and verify the selected binary too. The package/source version mismatch remains unresolved. No package payload review, dependency advisory scan, registry-signature verification or release-attestation check was performed. [E3, E11]

## Comparison

| Need | Candidate | Trade-off |
|---|---|---|
| Development call arguments/results | Pinpoint on synthetic data | Rich local values, partial history and instrumentation effects |
| Cross-service context and telemetry | OpenTelemetry | Distributed instrumentation, not automatic full argument/result history |
| CPU hot spots rather than values | Node Inspector CPU profiler | Different question; no value-level call transcript |

These are established alternatives, not head-to-head benchmarks. See [OpenTelemetry instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/) and [Node Inspector](https://nodejs.org/api/inspector.html).

## Bounded First Experiment

Use a disposable project with synthetic inputs, a pinned inspected version/toolchain, private output directory, restrictive umask and version-control exclusions for traces/sidecars. Disable agent-file edits if unwanted. Compare normal and instrumented output, status, shutdown and timing. Repeat a short request in spine and full modes: expect quick-call samples to expand only on the new recording. Include a mutated argument and asynchronous child. Keep the viewer local; stop recording before cleanup and verify intended artifacts are removed. This is proposed, **not executed verification**.

## Evidence

Code evidence is pinned; metadata endpoints are mutable and checked on the review date.

- **E1:** [README.md](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/README.md), [docs/reference.md](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/docs/reference.md).
- **E2:** [packages/pinpoint/src/config.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/config.ts), [packages/pinpoint/src/runtime.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/runtime.ts), [packages/pinpoint/src/preview.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/preview.ts).
- **E3:** [packages/pinpoint/src/transform.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/transform.ts), [packages/pinpoint-go/README.md](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/README.md), [packages/pinpoint/src/cli.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/cli.ts).
- **E4:** [packages/pinpoint/src/register.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/register.ts), [packages/pinpoint/src/edges.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/edges.ts).
- **E5:** [packages/pinpoint/src/types.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/types.ts).
- **E6:** [packages/pinpoint-go/rt/runtime.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/rt/runtime.go), [packages/pinpoint-go/rt/preview.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/rt/preview.go), [packages/pinpoint-go/rt/edges.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/rt/edges.go).
- **E7:** [packages/pinpoint/src/view/file.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/view/file.ts), [packages/pinpoint/src/cache.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/cache.ts), [packages/pinpoint/src/cli.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/cli.ts).
- **E8:** [packages/pinpoint/src/serve.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/serve.ts).
- **E9:** [packages/pinpoint-go/internal/astwrap/user.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/internal/astwrap/user.go), [packages/pinpoint-go/internal/astwrap/stdlib.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/internal/astwrap/stdlib.go).
- **E10:** [packages/pinpoint/test/accuracy.test.mjs](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/test/accuracy.test.mjs), [packages/pinpoint/test/agents.test.mjs](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/test/agents.test.mjs), [packages/pinpoint-go/rt/runtime_test.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/rt/runtime_test.go), [packages/pinpoint-go/internal/astwrap/astwrap_test.go](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/internal/astwrap/astwrap_test.go).
- **E11:** [packages/pinpoint/package.json](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/package.json), [packages/pinpoint-go/go.mod](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint-go/go.mod), [apps/viewer/package.json](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/apps/viewer/package.json).
- **E12:** [packages/pinpoint/src/agents.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/agents.ts), [packages/pinpoint/src/view/ask.ts](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/packages/pinpoint/src/view/ask.ts), [apps/viewer/src/App.tsx](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/apps/viewer/src/App.tsx).

Metadata: [npm latest](https://registry.npmjs.org/usepinpoint/latest), [GitHub releases](https://api.github.com/repos/multipletwigs/pinpoint/releases), [repository metadata](https://api.github.com/repos/multipletwigs/pinpoint), [Go tag](https://github.com/multipletwigs/pinpoint/tree/packages/pinpoint-go/v0.1.0).

**Attribution:** multipletwigs/pinpoint, [MIT](https://github.com/multipletwigs/pinpoint/blob/172a626d38e6a19a00623065bd4557437187fbae/LICENSE). Independent analysis; not an upstream endorsement.
