# Bloodwright (raihankhan-rk/bloodwright)

**Repo:** [Raihan Khan / Bloodwright](https://github.com/raihankhan-rk/bloodwright) · [Interactive guide source](bloodwright.html)

**License:** [Apache-2.0, §4](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/LICENSE#L89-L119). Redistributors should include the license, mark modified files, preserve applicable source notices and carry forward relevant NOTICE attribution if supplied. No separate NOTICE file found in this tree.

**Reviewed:** 2026-12-28 UTC · source commit dated 2026-12-27

**Revision:** [1f3120137a020431123b47c5eae353f536d551cd](https://github.com/raihankhan-rk/bloodwright/tree/1f3120137a020431123b47c5eae353f536d551cd) — application integration in packages/bloodwright and python/bloodwright, benchmark harness, selected tests, parity fixtures, CI and docs.

**Verification:** Static source and public metadata only. No upstream installs, builds, tests, browser sessions or benchmark runs. No package contents, optional browser internals, native driver or external services evaluated.

**Stack:** Node ≥22.4, ES modules with TS declarations, Playwright ^1.66.1, optional Playwright Test peer; Python ≥3.10 with optional Playwright adapter.

**What it is:** A browser launcher and attachment layer for teams choosing among Chrome DevTools Protocol (CDP) browsers, with a separate low-level client.

## Verdict

⚠️ **Interesting for browser selection. Keep stock Playwright for ordinary Chrome tests.** The adapter preserves familiar APIs but costs time and memory in the authors’ same-Chrome comparison. The faster path changes what the caller has to implement. If you only need one custom Chrome binary, try stock Playwright’s executable override first.

## What changes when you swap the import?

The [JS entry point](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/index.js) re-exports Playwright and wraps Chromium. The [Test entry](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/test.js) extends the runner’s browser fixture; assertions still come from Playwright Test. This is not a replacement test engine. CDP fidelity depends on the chosen browser, and a CDP address is not a Playwright Test server address.

| Decision | Code path | Consequence |
|---|---|---|
| Local launch | [Discovery](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/launcher.js#L79-L99) tries Blood Browser before Chromium in unconstrained auto mode. A channel without an explicit path takes precedence over environment discovery. | Installing another browser can change the result. Set engine to chromium and pin a matching executable; the engine label alone does not validate an override. |
| Managed JS options | [Launch](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/launch.js) rejects unknown keys such as tracesDir before spawning or attaching. Timeout, slowMo and headers reach CDP attachment; downloadsPath maps to artifactsDir. | Accepted does not mean forwarded unchanged. With cdpUrl, local arguments cannot reconfigure the existing process. |
| Other launchers | Only Chromium launch is intercepted. Firefox, WebKit and persistent contexts use stock Playwright. The [runner’s connectOptions branch](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/test.js#L17-L30) uses stock connect. | Test the actual entry point, not just the import. |
| Python | [Sync](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/python/bloodwright/sync_api.py) and [async](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/python/bloodwright/async_api.py) wrap Chromium launch. The [extra](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/python/pyproject.toml) adds Playwright; managed launch lacks proxy and downloads_path. | Do not translate JS options mechanically. [Direct clients](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/docs/MIGRATION.md#L114-L133) lack custom request headers; Python’s synchronous event queue can drop older events. |

### Process ownership is not context ownership

The [local launcher](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/launcher.js#L190-L269) creates a temporary profile and has a shared close path for process termination and profile removal. The adapter attempts cleanup on connection failure, disconnect and close, even if Playwright close throws. The [direct client](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/direct.js#L177-L203) also distinguishes a locally owned launch from attachment. With an existing browser, disconnecting leaves shutdown to its owner. Use only private, trusted connections. Follow the [project’s restriction](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/README.md#L27) for optional Blood Browser: trusted fixtures only, no credentials.

Create and close a fresh context per case, as in the [parity harness](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/evals/parity/run.mjs#L42-L48). Do not assume an attached default context is clean. The JS launch proxy default wraps both newContext and the private _newContextForReuse hook; explicit context settings win. Retest reuse on Playwright upgrades. A raw client must manage its own targets and contexts, especially when the browser outlives the client.

## Which comparison answers your question?

[Upstream results](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/README.md#L85-L101), relative to Playwright 1.66.1 on Chrome 156.0.8078.47. The source figures are Linux/Node 22 five-run medians across workloads, not independent measurements or a guarantee for a particular task.

| Input | Time | Memory |
|---|---|---|
| Source adapter | 6–26% longer | 5–7% more total peak PSS |
| Source direct | 6–47% less | 17–19% less total peak PSS |
| npm alpha.0 adapter | 19–50% longer | 47–58% more PSS |
| npm alpha.0 direct | 29% faster on blank tab only as reported | 26–30% more PSS |

The separate **8.7× speed / 5.4× RAM** claim switches to Blood Browser as well. It cannot isolate the client. Even on Chrome, stock defaults differ from Bloodwright’s low-memory flags. The [harness imports local JS files](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/benchmarks/browser.mjs), not an installed Bloodwright package. It matches executable and launch flags within the Bloodwright pair, but an accessibility tree and a Playwright ARIA snapshot are different work.

- **Time:** The [worker](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/benchmarks/worker.mjs#L13-L55) times browser and page startup for blank tabs, but starts a new timer after setup for synthetic form navigation and a five-round snapshot/screenshot/click loop. No model runs. The [runner](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/benchmarks/run.mjs) summarizes successful trials; inspect failures separately.
- **Memory:** [Linux proportional set size](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/benchmarks/memory.mjs) divides shared pages among processes. Browser startup is separate from total PSS, which includes the fresh Node worker and browser descendants, not the parent or fixture server. [Sampling](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/benchmarks/README.md) roughly every 50 ms during work can miss spikes. Blank uses one sample for startup, peak and steady.
- **Correctness:** A disabled Save button illustrates the cost. A [locator click](https://playwright.dev/docs/actionability) waits for actionability up to timeout. The raw benchmark helper dispatches mouse events at coordinates. The command may finish without saving anything. Prefer direct CDP only for narrow workflows where you can own selection, readiness, timeout and outcome assertions. Compare the same saved value before comparing latency.

## What shipped, and what was checked?

The [manifest](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/package.json) and [npm alpha.1 metadata](https://registry.npmjs.org/bloodwright-core/0.1.0-alpha.1) agree: bloodwright-core 0.1.0-alpha.1 lists this revision as gitHead. [Alpha.0](https://registry.npmjs.org/bloodwright-core/0.1.0-alpha.0) points to [the older tag](https://github.com/raihankhan-rk/bloodwright/tree/v0.1.0-alpha.0). Neither the older package results nor the source run establish installed alpha.1 performance. [PyPI](https://pypi.org/project/bloodwright/0.1.0a0/) lists bloodwright 0.1.0a0 separately.

[GitHub metadata](https://api.github.com/repos/raihankhan-rk/bloodwright) at review: 49 stars, zero forks, one open issue/PR item, last push December 27, no [GitHub releases](https://github.com/raihankhan-rk/bloodwright/releases). More useful: [CI succeeded](https://github.com/raihankhan-rk/bloodwright/actions/runs/52088080940) at this revision. The [workflow](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/.github/workflows/ci.yml) includes type checking, JS and Python tests, strict Chromium parity and a benchmark smoke run. [Launch tests](https://github.com/raihankhan-rk/bloodwright/blob/1f3120137a020431123b47c5eae353f536d551cd/packages/bloodwright/test/launch-options.test.js) include conditional browser cases. A green run does not prove every browser was present, full API parity or the published performance ranges.

**Attribution:** raihankhan-rk/bloodwright · Apache-2.0. Analysis and guide are original.
