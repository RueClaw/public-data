# Bombadil (antithesishq/bombadil)

**Repo:** [Antithesis / Bombadil](https://github.com/antithesishq/bombadil)
**License:** [MIT](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/LICENCE); include copyright and permission notices with copies or substantial portions. Dependencies have their own terms.
**Reviewed:** 2027-01-01 UTC · original review 2026-11-19
**Revision:** [v0.9.0](https://github.com/antithesishq/bombadil/releases/tag/v0.9.0), 9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a, published 2026-12-17. Scope: workspace manifest, release notes, specification manual, temporal evaluator, runner, replay, shrinker, browser strategy, BiDi and terminal CLI, CI.
**Verification:** Static source and public metadata only. No install, build, upstream tests, target execution, service calls or benchmarks. The draft example is illustrative.
**Stack:** Rust 2024, TypeScript, Boa, Oxc, CDP, WebDriver BiDi and Ghostty VT.
**What it is:** Property-based UI testing for developers who want to check rules across varying sequences of browser or terminal actions.

## Verdict

⚠️ **Interesting.** Worth a pilot alongside scripted regression tests when you can restore a known fixture and specify what a timely response looks like. The useful output is a sequence that repeatedly breaks a named rule. A finite run without violations cannot establish that a particular interaction happened, let alone prove all future responses correct.

## Update Notes — 2027-01-01 UTC

The 2026-11-21 review covered v0.8.0 (a56bfa7af69fcb51fc2f99cd7e04d9c9073324f0) plus the CI change on main (c7bd61f3ec83761634804c50845cd96c521a45f0). Since then, v0.8.1 changed browser behavior including page-crash reporting and click hit-testing. [v0.9.0](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/CHANGELOG.md#090) adds BiDi, third-party driver RPC and learned action weights, changes browser action shapes, and revises replay timing. The old description of action selection as only random or swarm is no longer sufficient. The changelog describes Quest as pending; availability and performance were not assessed.

[Main](https://github.com/antithesishq/bombadil/compare/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a...7e3056c32f31b85a186230ad52d779778df79b29) at 7e3056c32f31b85a186230ad52d779778df79b29 was three commits ahead: release-profile tuning, DOM sibling traversal and instrumentation response handling. This comparison used file lists and commit summaries, not a runtime comparison. Findings below are pinned to the release. The earlier operational assessment is historical: this refresh covers functional behavior, not a security reassessment. In particular the release notes describe changed URL handling; do not apply old implementation details to this version.

## What gets checked

The [workspace](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/Cargo.toml) separates drivers, specifications, temporal logic, trace handling and inspection. In the [runner](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil/src/runner.rs#L260-L282), the verifier receives snapshots and a state timestamp. A property acts as an oracle: it tells the runner which observations count as failures. The result depends on the application data the specification actually extracts. A responsive button tells you little about whether a draft survived a reload.

### One Save, three different answers

Suppose a fresh draft shows “Saving” at 0 and 1 seconds. At 0, start one [bounded eventuality](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/docs/manual/src/03-specification-language.md#L760-L777): observe “Saved” within two seconds. Only the next observation changes.

| Next observation | Result for this obligation | Reason |
|---|---|---|
| None; stop at 1 s | Residual at last check | The deadline has not passed and there is no witness. |
| Saved at 2 s | True | Equality is still in bounds. |
| Saved at 3 s | False | The first later sample arrives after the deadline. |

The [evaluator](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil-ltl/src/eval.rs#L534-L575) checks whether the deadline is strictly earlier than the sample time **before** testing the predicate. A late observation does not tell you precisely when the UI changed. The runner records false as a violation and treats both true and residual as nonviolations at that step. These are evaluation states, not three promised CLI exit codes. An unbounded eventuality can stay pending throughout a finite trace. Even a true response to one Save does not settle a rule about every future Save.

For a useful report, count triggers, observed responses and still-open obligations separately. Check a specific draft revision rather than a stale success badge. If persistence matters, compare the reloaded contents in a separate assertion.

## Replay and shrinking

[Replay](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil/src/replay.rs#L34-L99) prefers the original action template when it still accepts the action, otherwise it can credit another accepting template. Consecutive waits are grouped around recorded duration because the number of observed states can vary. The [browser strategy](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil-browser/src/strategy.rs#L201-L215) returns a reproduction stop reason and a separate violation count. Finishing the sequence alone does not establish recurrence.

Reset the draft, storage and simulated clock before each comparison. Pin the application, specification, driver and browser builds; record the starting fixture and response schedule with the trace. Otherwise a pre-existing Saved badge could satisfy the rule immediately. Compare the failed property **and** the observed draft revision, not just the action list.

The [shrinker settings](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil/src/shrink/mod.rs#L39-L57) default to three calibration runs, at most five confirmation runs and a minimum confirmation ratio of 0.25. The [candidate check](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil/src/shrink/mod.rs#L418-L448) looks for the target property's name. Two causes can violate the same property. Retain the original and shorter traces with actual hits per attempt; intermittent reproduction is evidence of variability, not proof of a single cause or a globally shortest sequence.

## Compatibility and maturity

- **Browser:** Replace ScrollUp and ScrollDown with Scroll and review lastAction checks against the TypeScript Action shape. [Release notes](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/CHANGELOG.md#090)
- **BiDi:** The [CLI](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil-cli/src/bidi.rs#L37-L78) marks this path experimental. [CI](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/.github/workflows/ci.yml#L138-L212) defines Linux jobs for Chromium, Firefox and Ladybird, alongside Linux/macOS unit, browser and exit-code jobs. Job definitions do not establish passing results or equivalent observations across engines.
- **Terminal:** The changelog removes the experimental label from terminal mode, adds Wait and reports a scrollback fix. A line in history need not describe the current screen. Check which one the property reads. The release also drops experimental labels for fuzz and chrome-headless-shell; these labels are not compatibility guarantees. [Terminal CLI](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/lib/bombadil-cli/src/terminal.rs) · [Changes](https://github.com/antithesishq/bombadil/blob/9332fc4fdf07f5ad93e98d9ba52f81a9f0227b9a/CHANGELOG.md)
- **Activity:** [GitHub metadata](https://api.github.com/repos/antithesishq/bombadil) on the review date showed 4,905 stars, 167 forks, 36 open issues and PRs combined, and a last push on 2026-12-30. Breaking specification changes matter more for adoption than popularity.

## Practical fit

Prefer a scripted Playwright test for a known workflow with exact setup and persistence assertions. Choose a custom state-machine harness when you need precise control of transitions and reset semantics. Bombadil is the better complement when the question is which unexpected sequence breaks a rule that should hold across many paths.

Use disposable, isolated fixtures, keep traces private and suppress external side effects. Start with the two controlled timing cases above and verify repeatability before interpreting a longer run. No runtime compatibility, hosted-service behavior or deployment safety was established here.

**Attribution:** Antithesis / Bombadil, MIT. Independent analysis and illustrative example.
