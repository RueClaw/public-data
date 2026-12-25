# cleverNet (cleverlang/clevernet)

**Repo:** [cleverlang/clevernet](https://github.com/cleverlang/clevernet) · [Interactive guide source](clevernet.html)

**License:** [Apache-2.0 WITH LLVM-exception](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/LICENSE). For ordinary source redistribution, include the license, retain applicable notices and mark modified files. Read the specific embedded-object and GPLv2 exceptions before relying on them.

**Reviewed:** 2026-12-25 UTC · **Revision:** [bda8c2930b57f1a42e8fdaf62607e6efc0c6f977](https://github.com/cleverlang/clevernet/commit/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977), committed 2026-12-24.

**Verification:** Static application review of CLI, routing, file and proxy modules, bindings, manifests, bootstrap, benchmark harness and published results. Checked selected arithmetic. No install, build, server execution, probes, tests or benchmark runs. No assessment of cryptography, protocol internals or proofs.

**Stack:** CleverLang server, sibling [path dependencies](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/clever.toml), optional [Node](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/package.json), [Python](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/pyproject.toml) or [Go](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bindings/go/go.mod) adapters.

**What it is:** An experimental HTTP server and reverse proxy for systems programmers exploring HTTP/1.1, HTTP/2 and HTTP/3 or putting a separate network process in front of an existing handler.

## Verdict

📚 **Study the request path; don’t choose a production gateway from the leaderboard.** The startup snapshot makes file serving unusually easy to reason about. But a wrapped application has a second server, a different shutdown path and a build history that pinning the wrapper alone won’t capture. The [project itself advises against production use](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L3-L11).

## What it is and how it works

Native code can bind a method and pattern to a handler using [route constructors](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/route.clvr#L70-L158) and the [Call API example](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L121-L140). The [CLI](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/cmd/clever-serve.clvr#L6-L22) instead registers a catch-all file handler for root zero. Its heap annotation is 2,048 MiB, not a measured working set.

### A file can exist and still not answer

1. At startup [serve](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/serve.clvr#L143-L160) loads the static directory and registers proxy groups. With a matching /api rule and [strip_prefix](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/proxy.clvr#L609-L627), GET /api/report goes upstream as /report before the file handler gets a turn.
2. Without that rule the CLI looks in its [shared immutable snapshot](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/files.clvr#L3-L29). Workers read stored bytes and metadata; replacing a file on disk does not update the running image.
3. The [walk](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/files.clvr#L263-L293) skips dot names, aliases directory indexes and admits at most 64 MiB per file and 1 GiB of file bodies per root. A lone 65 MiB report misses the snapshot rather than streaming from disk. Check an expected asset list after restart, not just the logged byte total.

### Configuration and trust boundaries

[Listener defaults](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/serve.clvr#L5-L16) are loopback port 8080 and four workers; a bare colon plus port selects all IPv4 addresses. Match the thread count to the [1–16 worker range](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/serve.clvr#L176-L181). The [proxy configuration](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/src/proxy.clvr#L27-L38) documents up to eight upstreams, a pause of ten seconds after three consecutive failures, and 64 idle connections per worker per upstream by default. Four workers and two backends therefore allow 512 idle slots, not a cap on active requests.

The documented defaults preserve Host but do not trust incoming forwarded headers. Decide which hostnames the application accepts and where authentication and CORS policy live; the CLI routing example does not establish those policies. The [documented compatibility limits](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L188-L197) include HTTP/1.1-only upstreams, no CONNECT and a certificate restriction the authors say prevents browser HTTPS use.

### Bindings are two processes

- [Node](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bindings/node/index.js#L21-L43) opens a local app listener and polls for a TCP connection to the front end. That is not a successful handler request. Its close method signals the child and closes app connections, not a coordinated drain.
- [Python](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bindings/python/clevernet/__init__.py#L54-L77) starts WSGI in a thread, waits on a child with stderr discarded and terminates it in cleanup. Preserve independent diagnostics during evaluation.
- [Go](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bindings/go/clevernet.go#L51-L82) runs the child under a context and defers closing the inner HTTP server. Test cancellation with in-flight work before assuming graceful completion.

## Reading the race

The [authors’ method](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/BENCHMARKS.md#L3-L15) uses one EPYC 9B45 core, same-host loopback and eight repeating requests with changing response headers. For cleartext HTTP/1.1 the [two epoll medians](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bench/rivals/results.txt#L1-L19) average to (393,014 + 392,723) / 2 = **392,868.5 requests/s**, versus 377,329 for uWebSockets, about 4.1% ahead. That supports the rounded headline, not a prediction for [a wrapped handler](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L67-L71).

The [runner](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bench/rivals/race.py#L71-L97) reverses order on alternating rounds and checks bodies and variant headers before timing. It samples the first three of [eight paths](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bench/rivals/uris/vary), not every response. Process launch precedes the round loop: don’t infer five independent cold starts from five rounds. The results file gives medians and ranges, not every observation.

The [method notes](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/BENCHMARKS.md#L51-L78) disclose modified h2load, author-configured competitors, variable HTTP/2 starts and a newer compiler requirement for the HTTP/3 result. The [fixed-response pipeline race](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/BENCHMARKS.md#L32-L49) puts may-minihttp ahead, 5.03M to 4.62M/s. Both batching and response work changed. For a useful comparison hold handler, response size, concurrency and CPU budget constant across both processes; report errors and tail latency alongside throughput.

## Comparison and self-hosting notes

Prefer [Caddy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy#active-health-checks) when scheduled active health checks are a requirement, or [nginx](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_read_timeout) for explicit control over gaps between upstream reads. Neither decision needs a synthetic speed ranking.

The [quick start](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L32-L44) targets Apple silicon macOS and x86-64 Linux. [Node’s builder](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/bindings/node/index.js#L7-L18) reuses an existing executable or can shallow-clone a separate checkout. [try.sh](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/try.sh#L18-L26) can pipe a remote installer to a shell and shallow-clone clever-libs without a revision. For a lab build, record the compiler, library and actual server revisions independently and isolate the build cache.

At review, [GitHub metadata](https://api.github.com/repos/cleverlang/clevernet) showed 34 stars, one fork, zero open issues and a December 24 push. No tags, [releases](https://github.com/cleverlang/clevernet/releases), workflow directory or [Actions runs](https://github.com/cleverlang/clevernet/actions) were evident. This does not exclude external CI. The [reported laws and conformance counts](https://github.com/cleverlang/clevernet/blob/bda8c2930b57f1a42e8fdaf62607e6efc0c6f977/README.md#L177-L205) are project claims, not a whole-server proof or independently verified passing CI. The authors explicitly exclude the event loop from proof coverage.

**Attribution:** cleverlang/clevernet · Apache-2.0 WITH LLVM-exception.
