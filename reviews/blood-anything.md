# Blood Anything (vincentkoc/blood-anything)

**Repo:** [Vincent Koc / Blood Anything](https://github.com/vincentkoc/blood-anything)\
**License:** [MIT](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/LICENSE) · retain copyright and permission notices in copies or substantial portions.\
**Reviewed:** 2026-12-27 UTC · source updated the same day\
**Revision:** [871d667af956ad2218eb874723146358ea52ea58](https://github.com/vincentkoc/blood-anything/commit/871d667af956ad2218eb874723146358ea52ea58) · Node CLI, selected translators, verifier, agents, docs, tests, CI and packaging.\
**Verification:** Static source and tag comparison only. No install, builds, upstream tests, recordings, profiling, services or generated programs run.\
**Stack:** Node 24+, JavaScript modules, Tree-sitter WASM, Blood and Clang.\
**What it is:** A local CLI for developers moving selected functions or small commands to editable Blood while keeping the original as a reference.

---

## Verdict

⚠️ **Interesting for a trial on one pure function.** The strongest reason to try it is the ability to go back from a failed comparison to the exact call, repair the port and check it again. I would keep the original in production until the team has tested its own boundaries and measured the actual calling path. Even an impeccable match can preserve a bug in the original.

## What It Is

The [README](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/README.md) lists Python, JavaScript, TypeScript, Ruby, Go, Rust, C and Bash. That means eight starting points, not eight complete language implementations. [Plan](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/plan.mjs) reads syntax and tries a translation without running the source, invoking a model or needing a Blood compiler. Recording, in contrast, runs trusted originals. You can edit the proposed port or supply one by hand.

Consider a JavaScript label counter. Recording “A” and “OK” gives 1 and 2. A hand port counting UTF-8 bytes passes both. Add “🍎”: JavaScript expects 2 UTF-16 units, the port gives 4 bytes, and counting code points would give 1. This is an illustrative missed case for recorded-only comparison, **not** a measured translator bug. The [automatic translator](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/translate.mjs#L196-L204) explicitly distinguishes these length conventions. Keep that third input and test the repaired implementation again.

## Stack

| Layer | Implementation and limit |
|---|---|
| Entry | [Executable](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/bin/blood-anything.mjs) delegates to the CLI. The [manifest](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/package.json) pins Tree-sitter WASM 0.3.1, MCP server 2.6.0 and Zod 4.6.7. |
| Front end | [Extension-selected grammars](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/syntax.mjs), typed expressions and [loop patterns](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/translate-loops.mjs), not a whole-program type checker. |
| Execution | Source-specific observers and a [native runner](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/native.mjs); private filesystem workspaces hold evidence. |

## Key Features

### Where the semantics stop

The [conversion guide](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/conversion.md) covers local assignments, selected loops and helpers. Python floor division and remainder have dedicated lowering; integer arithmetic still needs review for intermediate overflow and JS precision. The ordinary integer input contract is signed 32-bit even when carried as Blood i64. The [wire validator](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/contract.mjs) rejects malformed strings and NUL inputs and also has explicit paths for collections and finite doubles. Do not assume every frontend translates every wire type.

[Inference](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/contract.mjs#L246-L265) from known calls cannot discover unseen types. Empty maps alone cannot establish a value type; a lone ok/err key can be ambiguous. Supply an explicit signature compatible with declarations. A thrown source exception blocks verification rather than becoming a matched error. Declared [Rust Option and Result](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/rust-results.md) are data instead. Local mutation inside a loop is different from changing a caller’s object: matching returns cannot establish identical visible mutations.

### What a pass buys

[Diff versus gate](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/gate.md) is the important distinction. Diff checks recorded examples. Gate adds disjoint fresh and one-argument mutations, with hints from thresholds, strings and length checks. [Defaults](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/probes.mjs) request up to 50 per group with a replayable seed; small domains can exhaust sooner. Check actual group counts. Reordered repeats can expose state dependence but do not add distinct cases. A pair of unusual inputs needed together can still be missed.

[Comparison](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/compare.mjs) validates result types and uses deep strict equality on decoded values, not JSON formatting, approximate numbers or Unicode normalization. It counts matches by group and retains the first discrepancy with arguments and expected/actual values. A trap can cut replay short. [Frozen predicates](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/properties.mjs) check the original first and can reject two equally wrong implementations. A rule like “length is nonnegative” would accept both 2 and 4. Use independent domain rules and keep concrete regressions.

[App fixtures](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/apps.md) have a different contract: exit code and exact stdout/stderr bytes, or HTTP status, selected headers (Content-Type and Location by default) and body bytes. A newline matters; an unselected header or database write can escape comparison. Reset mutable fixtures yourself.

## Architecture

The [gate](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/gate.mjs) ties approval to recorded inputs, probe answers, code and runner. Runtime and supported dependency snapshots are [rechecked](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/compare.mjs#L12-L35); the [baseline](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/gate.md) preserves successful probe and test minimums. Failed or interrupted rechecks invalidate the old pass. A [saved sample](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/contracts.md) can travel privately with a separately trusted digest, but it cannot learn about later edits or authorize rollout. File checks cannot establish the integrity of a changed verifier or cover every environmental input.

The [test workflow](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/.github/workflows/test.yml) specifies Ubuntu and macOS with Node 24; [gate tests](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/tests/node/gate.test.mjs) exercise approval binding. This is evidence of test design, not a green run. The README reports 406 matching calls for a hand-written HTML escape port, not an automatic conversion success rate. GitHub showed 91 stars, four forks and zero open issues at review time; none measures correctness.

## Comparison

| Decision | Choose |
|---|---|
| Need a small native Blood candidate with replayable evidence | Blood Anything, if the function fits its supported contract. |
| Need to discover a better specification first | Keep the original and use Hypothesis or fast-check with independent invariants; avoid a second compiler for now. |
| Need effects, exceptions or whole-service compatibility | Hand-port behind an adapter with integration tests for state changes, failures and rollback. |

[Profile](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/profile.mjs) estimates an ideal ceiling: if 20% of elapsed time disappeared, the limit would be 1.25×. Inclusive times overlap. [Bench](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/rollout.md) alternates paired batches after warm-up and includes startup and serialization. A native batch win does not predict single-call latency. Measure representative traffic before adopting a wrapper.

## Self-Hosting Notes

- **Separate inspection from execution.** The [stdio MCP server](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/agent/server.mjs) offers [read-only inventory and inspection](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/agents.md), not a browser endpoint needing CORS. Restrict its root and client: names and relative paths can be sensitive. Profiling, recording and verification are unsandboxed. Use a disposable environment without credentials, synthetic inputs, private ignored workspaces and restricted logs. Raw calls, responses, samples and diagnostics can expose secrets.
- **Pin the actual build.** [v0.3.0](https://github.com/vincentkoc/blood-anything/releases/tag/v0.3.0) at 8119453d9958005fea70ecec985a385c58dfc80b matches the reviewed tree except for the [Homebrew formula](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/Formula/blood-anything.rb) and smoke workflow. The [installer defaults](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/toolchain/release.mjs) pin Blood 0.0.19 with [size and SHA-256 checks](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/cli/toolchain/archive.mjs); PATH also accepts 0.0.20, .21, .22 and .25. Use [matching std-store and Clang 16+](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/install.md). Registry, archive and installed binary parity were not verified.
- **Keep a human switch.** [JS/TS shadow mode](https://github.com/vincentkoc/blood-anything/blob/871d667af956ad2218eb874723146358ea52ea58/docs/rollout.md) preserves the original answer or exception but may execute both paths. Never double a real write. Native mode fails closed; disable the wrapper before re-gating. Exported copies require separate rollback. Keep the old deployment available.

---

**Attribution:** Vincent Koc, [Blood Anything](https://github.com/vincentkoc/blood-anything), MIT. Related: [BloodKit](bloodkit.md).
