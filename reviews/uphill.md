# Uphill (wevm/uphill)

**Repo:** https://github.com/wevm/uphill
**License:** MIT; retain copyright and permission notices in copies or substantial portions. Copyright 2026-present weth, LLC.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** `86db4167606025a07deff65b3059a3f284b2fc7b`, tag `v0.0.14`; CLI, engine, pack framework, installer, npm wrapper, docs and CI/tests.
**Verification:** Static only; no installs, source execution, tests, accounts, paid calls or live behavioral probes.
**Stack:** Rust 2024, incur CLI, YAML/TOML, Git, shell scripts; TypeScript/Bun packs and npm launcher.
**What it is:** A repository-local measurement runner that turns project-defined targets into scores, reports and ranked improvement opportunities—not an autonomous optimizer.

---

## Verdict

⚠️ **Interesting — useful measurement infrastructure for trusted repositories, not a sandbox or objective quality certificate.** The pure engine, paired comparisons and pinned packs are valuable. Trial it with isolated runners, explicit gates and independent metric review: scores and capability scans do not establish safety or real-world benefit.

## What It Is

The README calls this “Continuous metrics and hill climbing.” Users supply scripts that append metric lines to `UPHILL_METRICS`; Uphill parses units, scores targets and generates terminal, JSON, Markdown and HTML reports. A person or external coding agent still decides and makes changes. No model provider or inference subscription is required by the core. [README](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/README.md), [engine](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/lib.rs).

Anonymous GitHub metadata and an unauthenticated HTTPS clone identified public `wevm/uphill`, without a repository redirect. The latest release observed was v0.0.14, published 2026-12-04 03:49:06 UTC; its tag resolves to the reviewed SHA. Metadata reported 28 stars, 0 forks, 0 open issues and last push 2026-12-04 03:49:05 UTC. These transient counts are not quality evidence. [Metadata](https://api.github.com/repos/wevm/uphill), [release](https://github.com/wevm/uphill/releases/tag/v0.0.14).

## Stack

| Layer | Tech |
|---|---|
| Orchestration | Rust CLI, incur, rustix and tempfile |
| Pure engine | Parsing, scoring, comparisons, baselines and report rendering |
| Measurements | User shell commands; packs may use Bun and other tools |
| State | YAML/TOML baselines, generated files, Git notes and pack cache |
| Distribution | macOS/Linux arm64/x64 binaries, npm wrapper and Cargo source build |
| Authentication | Host permissions, Git credentials and optional workflow token; no application login |

The manifest specifies Rust 1.97.0 and workspace version 0.0.14. npm launches a bundled platform binary. [Cargo](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/Cargo.toml), [npm](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/npm/package.json), [launcher](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/npm/src/bin.ts).

## Key Features

### Targets and opportunities—not objective quality

Targets score 90 on a Lighthouse-style log-normal curve, with the default poor value at twice the target scoring 50. Metrics support weights and list rollups; opportunities estimate category-point gains from reaching targets. Authors choose targets and weights. Failed/unscored categories are excluded from the project mean, so a high badge must not replace failure inspection and explicit gates. [Scoring](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/score.rs), [aggregation](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/report.rs#L1239-L1250), [reference](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/docs/reference/scoring.md).

### Paired timing has a missing-sample caveat

Ordinary timing/varying runs use five rounds; comparisons use eight interleaved pairs with alternating order. Documentation describes a minimum 5% median difference and “7 of 8” directional agreement. Implementation accepts the same fraction of fewer available pairs: one remaining matched pair can satisfy agreement at 1/1. Missing values are filtered, and items absent from the first head round are not discovered by this loop. This is a static algorithm finding, not a reproduced failure. Require complete samples before treating the result as statistically persuasive. Comparison alone does not fail CI; explicit target/baseline gates are needed. [Implementation](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/compare.rs#L94-L167), [guide](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/docs/guides/comparing.md).

### Commit-pinned packs with review controls

Packs are pinned to full commits, checked for repository reachability and constrained to bounded regular-file trees. Add/update present capabilities and confirmation; updates reject non-descendant commits and normally require one day of age. Bare-Git fetching disables hooks. These reduce supply-chain ambiguity, but the scanner is line-pattern matching, not a security proof. `--yes` and `--allow-fresh` reduce human/freshness friction. [Pack commands](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/packs.rs), [tree validation](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/pack.rs), [fetch](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/fetch.rs), [scanner](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/scan.rs).

## Architecture

The engine separates deterministic parsing/scoring/rendering from CLI filesystem, Git and process orchestration. Commands shared across categories can share measurements. Compare/blame use temporary detached Git worktrees and optional setup; comparison uses current-checkout categories and commands in both revisions. The worktree wrapper uses ordinary host Git configuration, unlike the hardened pack-fetch path. [Engine](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/lib.rs), [measurements](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/measure.rs), [setup](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/score.rs), [worktrees](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/worktree.rs).

### Execution and trust boundaries

Scripts run via `sh -c`, inheriting the caller environment, filesystem and network authority. Fresh metric files, null stdin, file-backed output, timeout and process-group kill improve lifecycle handling, not isolation. Output can grow until timeout and metrics are read fully into memory. Processes escaping the group are not a demonstrated containment guarantee. Treat configuration, setup, historical code, project inputs and dependencies as executable trust. [Runner](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/script.rs).

Pack installs use frozen lockfiles and `--ignore-scripts`, but dependencies execute when measurement tools run. Existing cache directories return without rehashing; existing `node_modules` skips installation. Commit-addressed naming is therefore not cache integrity against same-user writes. An interrupted install may leave a directory later mistaken for readiness. Separate caches by trust domain and rebuild suspect task-owned caches. These package-manager subprocesses have no explicit runner-style timeout. [Cache reuse](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/fetch.rs#L43-L67), [installation](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/project.rs#L375-L430).

No HTTP listener, CORS or multi-user auth layer was identified in the inspected CLI; those are inapplicable substitutes for host isolation. Git can use existing credentials and configured URL rewrites. The action supplies tokens to comment/publication steps, skips Pages publication for fork PRs and tolerates reporting failures. Never run untrusted PR code with privileged credentials or switch to `pull_request_target` merely to bypass fork write restrictions. [Action](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/action.yml), [PR workflow](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/.github/workflows/pull-request.yml).

### Credentials, privacy and cost

Core scoring needs no API key. Costs come from builds, dependency downloads, CI minutes/storage and services the scripts call. Five-round measurements, eight comparison pairs and additional historical blame evaluations can multiply cost; no budget policy confines arbitrary script spending.

Reports can include metric notes and failure stderr, whose retained tail is bounded to 20 lines within 64 KiB. HTML escapes text, which is not secret redaction. The action uploads HTML, writes summaries/comments and optionally publishes HTML plus JSON to Pages. Review outputs for proprietary measurements, paths and credentials. `publish` defaults false, but artifacts and summaries are separate disclosure paths. [Runner](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/script.rs), [renderer](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/src/html.rs), [action](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/action.yml).

### Persistence and recovery

Reports under `.uphill/` are regenerated; `--update` writes accepted baselines. `--note` records runs under `refs/notes/uphill` and `refs/notes/uphill-report`, replacing the prior note on that commit. Its clean-state check ignores untracked files. This is Git-linked history, not a transactional experiment database or complete environment provenance. Back up/synchronize note refs explicitly. Reports and baseline/config migration use sequential direct writes: interruption can leave partial state. Keep baselines in Git and inspect acceptance diffs. [Writes](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/score.rs#L333-L384), [notes](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/history.rs#L302-L398).

Pack population uses temporary-directory rename. Worktrees clean up on normal Rust drop with fallback pruning, but abrupt termination is not a proven crash-recovery path. Pages publishing retries collisions up to five times and then warns/falls back to artifact links; successful measurement is not proof of publication. [Cache](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/fetch.rs), [cleanup](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/src/worktree.rs), [publication](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/action.yml).

## Tests, CI and Maturity

Engine tests cover parsing/scoring; CLI integration tests include timeouts and hostile pack-path cases. TypeScript pack tests also exist. CI declares formatting, Clippy with warnings denied, Rust tests, pack measurements, type checking and same-commit comparison. Binary workflows build six platform/libc variants and smoke-check versions. These are meaningful test assets, not evidence this review ran them or that hosted checks passed. [CLI tests](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/crates/cli/tests/cli.rs), [engine tests](https://github.com/wevm/uphill/tree/86db4167606025a07deff65b3059a3f284b2fc7b/crates/engine/tests), [pack tests](https://github.com/wevm/uphill/tree/86db4167606025a07deff65b3059a3f284b2fc7b/tests/packs), [Verify](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/.github/workflows/verify.yml), [binaries](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/.github/workflows/binaries.yml).

The installer verifies SHA-256 against checksums downloaded from the same release, not an independent signer. Mutable main/latest examples and build-container tags are reproducibility decisions. Pin approved releases/action commits and inspect provenance. Early 0.0.14 versioning warrants expecting interface change. [Installer](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/install.sh), [release workflow](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/.github/workflows/main.yml).

## Comparison

Fit comparisons, not benchmarks or exhaustive alternative audits:

| Need | Uphill | Alternative |
|---|---|---|
| Arbitrary metrics and agent-readable priorities | Common scoring/report layer | Plain CI scripts are simpler for a few hard gates |
| Browser performance/accessibility | Can aggregate web measurements | [Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci) is browser-focused |
| Command timing | Revision comparisons plus project scoring | [hyperfine](https://github.com/sharkdp/hyperfine) is a focused benchmarking tool |
| Rust microbenchmarks | Invokes scripts and normalizes results | [Criterion.rs](https://github.com/bheisler/criterion.rs) targets Rust benchmark methodology |

## Self-Hosting Notes

No server or database is required. Use disposable macOS/Linux runners with minimal credentials, pinned reviewed packs, locked dependencies and separate caches by trust domain. Begin with publishing disabled, inspect measurements/failures, then add explicit gates. A temporary Git worktree is not a sandbox. No deployment was performed.

## Verification and Limitations

Anonymous repository/release metadata and tag identity were checked. Source, docs, manifests, core modules and test/workflow definitions were inspected. This is not an exhaustive pack/dependency audit, benchmark, binary attestation or live CI/security test. No source code or installer was executed. Artifact checks are separate from upstream test execution.

---

**Attribution:** [wevm/uphill](https://github.com/wevm/uphill), [MIT](https://github.com/wevm/uphill/blob/86db4167606025a07deff65b3059a3f284b2fc7b/LICENSE); copyright 2026-present weth, LLC. Analysis only; no source components extracted.
