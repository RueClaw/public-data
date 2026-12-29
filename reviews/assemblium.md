# Assemblium (abedelez/assemblium)

**Repo:** [abedelez/assemblium](https://github.com/abedelez/assemblium) · [Interactive guide](assemblium.html)\
**License:** [MIT](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/LICENSE) — retain copyright and permission notices in copies or substantial portions.\
**Reviewed:** 2026-12-29 UTC · [v0.10.1](https://github.com/abedelez/assemblium/releases/tag/v0.10.1), published December 28\
**Revision:** [67c98aa08a0b9a313a447895b96bc55201c1e301](https://github.com/abedelez/assemblium/commit/67c98aa08a0b9a313a447895b96bc55201c1e301), committed December 28. Scope: build and release definitions, selected DOM, CSS, layout and CDP paths, automation fixtures, README and benchmark harness/results.\
**Verification:** Static review and independent arithmetic on reported values. No upstream builds, binaries, tests, live browsing, benchmark reruns or security evaluation.\
**Stack:** x86-64 NASM; native platform interfaces; Python and Node for selected tests.\
**What it is:** A small browser engine with desktop, headless and agent interfaces for rendering pages and extracting structured results.

## Verdict

⚠️ **Interesting for controlled extraction. Keep Chromium as the reference for interactive tests.** The strongest result is a warm, single-worker comparison on 1,000 generated pages. It checks every page, but only two values per page. If you need the destination of each link, even a perfect score leaves your main requirement untested.

## What gets compared?

The [generator](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L685-L703) gives page 0000 twelve anchors, the first pointing to page 0001. The [worker](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L988-L1006) asks for the title and number of anchors. The [assertions](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L1033-L1042) compare the resulting maps between engines and worker counts. Change that first destination to 0099 without touching the title or count: the comparison still passes. This is a counterexample to the metric, not an observed rendering bug.

The [navigation helper](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L518-L534) additionally waits for Chrome’s load event; Assemblium proceeds on the navigation reply. That may suit a synchronous implementation, but neither signal proves that a delayed application update has finished. The [local HTTP server](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L752-L812) removes much of the variability of remote sites.

### Different finish lines, different winners

These are the authors’ [saved summaries](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/results.json), not independent observations or a complete per-run trace. They identify Linux, Ryzen 9 9955HX, 59.5 GB RAM and Google Chrome 158.0.8127.88. Ratios below use the stored figures.

| Workload | Assemblium | Chrome | Interpretation |
|---|---:|---:|---|
| Fresh process to local 1280×800 PNG, 15 runs, median | 10.598 ms | 409.731 ms | 38.7× lower elapsed time for Assemblium; not a cold OS cache test |
| Warm CDP crawl, one worker, 1,000 pages averaging 14.7 KB | 1.275 s | 23.53 s | 18.45× on this extraction task, not a speedup for arbitrary sites |
| Live Hacker News screenshot, three runs, median | 2,095.3 ms | 1,252.4 ms | Chrome finished first here; content and network can change |
| Warm WASM Mandelbrot, 480×300 | 20.519 ms | 3.3 ms | V8 took about one sixth as long (6.2×) |

The [cold](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L886-L922) and [live](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L1392-L1432) paths use a [PNG check](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L603-L616) for dimensions and at least four color buckets after resizing. A missing button could pass. The [compute harness](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L1573-L1580) parses an Assemblium timing from test output, with a 20 ms fallback, versus a 15-run V8 median. The stored 20.519 is not that fallback. Preserve raw timings for both before treating this as a matched distribution.

### Disk size, resident memory and capacity

The reported Linux executable is 918,408 bytes (896.9 KiB), versus 309,624,136 bytes for Chrome’s executable (337×) or 480,569,503 for its directory (523×). Only the first ratio compares executables. The [scratch image](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/Dockerfile) copies the binary. Neither its size nor zero reported Linux shared libraries includes the host, controller or running page.

The [concurrency test](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L1288-L1327) checks a hydrated badge and holds the group another 250 ms. Its [peak RSS accessor](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L275-L277) actually returns sampled process-tree PSS, which apportions shared pages. At the largest samples, 100 Assemblium instances used 449.8 MiB and 15 Chrome instances 2,738 MiB. The [projection](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/benchmarks/run_chromium_bench.py#L1360-L1373) divides 16,384 MiB by the rounded per-instance figures, 4.50 and 182.54, then floors to **3,640 and 89**. Neither population ran. Even Chrome’s reported per-instance figure changes from 360.15 at one to 182.54 at fifteen. Budget for the OS, CPU contention, controllers and sustained page churn before sizing a fleet.

## Architecture and compatibility

- **Rendering.** The [HTML parser](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/dom/html.asm#L2400-L2420) handles void elements separately. The [CSS parser](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/dom/css.asm#L9727-L9748) takes the column side of the grid shorthand; [layout](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/render/layout.asm#L4729-L4755) divides available width plus gap by minimum width plus gap and clamps to 1–16 columns. With 1,700 px, 100 px minimum and no gap, 17 becomes 16. That is a specific reason to check wide dashboards, even when the DOM matches.
- **Playwright.** The [interactive fixture](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/tests/test_agent_cdp.py#L337-L369) fills a field, types, clicks and checks the resulting greeting and a second tab. But the [CDP dispatcher](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/net/cdp.asm#L5684-L5695) recognizes Playwright helper strings, routing checkElementStates to an [undefined result](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/net/cdp.asm#L5897-L5903). The [attachment reply](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/src/net/cdp.asm#L6094-L6102) selects paired visible/attached flags by object ID parsing. Test a button that becomes visible later before relying on equivalent auto-waits. See also the [Bloodwright review](bloodwright.md) for the separate question of changing the controller.
- **MCP.** The [ten-tool interface](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/README.md#L105) exposes stateful operations. The [action fixture](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/tests/test_mcp_actions.py#L147-L255) checks navigation and history within a session. Useful for a short extraction sequence; it does not establish full browser API coverage.
- **Language coverage.** The [reported scores](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/README.md#L315-L316) are 173/200 Test262 tests across 22 categories (86.5%, 27 not passed) and 14,499/14,518 WASM assertions across 45 suites (99.87%, 19 not passed). Tests and assertions are different units. Neither denominator represents the whole platform. The [limitations](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/README.md#L385) include partial generators, Intl and subgrid, and exclude WASM SIMD128 and threads. I did not independently verify selection or results.

## Operating fit and maturity

The [Makefile](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/Makefile#L1-L18) starts with NASM and platform-specific object formats. The [platform links](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/Makefile#L105-L109) include Windows system libraries and macOS AppKit; [Apple Silicon uses Rosetta 2](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/README.md#L128-L132), not a native arm64 build. A Playwright client remains a separate dependency. Prefer a plain HTML parser if all required fields already exist in the response. Prefer Chromium with Playwright when action timing or visual fidelity determines correctness.

At review, [GitHub](https://github.com/abedelez/assemblium) showed 215 stars, 10 forks, four open items in the issues counter (may include pull requests), and a December 28 push. The [release workflow](https://github.com/abedelez/assemblium/blob/67c98aa08a0b9a313a447895b96bc55201c1e301/.github/workflows/release.yml#L1-L54) includes size gates and smoke tests; [two](https://github.com/abedelez/assemblium/actions/runs/52405537277) [runs](https://github.com/abedelez/assemblium/actions/runs/52405532912) succeeded for this SHA. That does not independently reproduce the conformance figures or the benchmark.

**First comparison:** Use one fixed page with a known link list and a delayed button. Compare ordered destinations, final text and the time to the same visible result. Reject mismatches before ranking latency.

**Attribution:** abedelez/assemblium · Assemblium Contributors · MIT.
