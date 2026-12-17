# Rocq4All (MetaRocq/Rocq4All)

**Repo:** https://github.com/MetaRocq/Rocq4All
**License:** MIT; preserve copyright and permission notices when reusing substantial source portions. Dependencies have their own terms. [S1]
**Reviewed:** 2026-12-17 (UTC)
**Revision:** `5a7e2c017a41666c6ecc6e737de90dec853f730f`, main snapshot; commit dated 2026-12-17T13:45:32Z. No tag at this shallow snapshot; public releases endpoint returned no releases.
**Verification:** Static source and public GitHub metadata only. No installation, source execution, Rocq proof checking, extraction, compilation, tests, benchmarks or security probes performed.
**Stack:** Rocq, Equations, OCaml 4.14, Zarith, Make, Python/shell test tooling.
**What it is:** A research type checker and metatheory for a shared Lean/Rocq-style calculus, with exported-proof ingestion and OCaml executables—not a replacement proof assistant or an unconditional, end-to-end verified binary.

---

## Verdict

📚 **Study — unusually valuable verification architecture, with important unfinished trust boundaries.** The strongest contribution is connecting a specified calculus, checking algorithms, file-level import/export theorems and a relative set-theoretic consistency model. Use it for kernel research and independent experimental rechecking, not as the sole authority that an arbitrary Lean/Rocq artifact is correct: theorem certificates, guard obligations, dialect admissibility, the model's supported fragment and an unverified executable toolchain all matter. The fast checker adds explicitly unproved native optimizations. [S2] [S3] [S4] [S5] [S6] [S7] [S8]

## What It Is

Rocq4All forks MetaRocq to give Lean and Rocq developments a common checking framework. Annotated PCUIC syntax supports the metatheory; less annotated Template syntax supports practical checking. Lean exports are parsed and translated, including recursors into fix/match terms; Rocq exports use the project's NDJSON dialect. The normal checker can emit a checked environment, while incremental and template-first paths target large exports. This is a local batch compiler/checker workflow, not a network service. [S2] [S3] [S6]

The README describes a sound and complete checker. The source makes that claim more precise: the central acceptance theorem takes a kernel certificate; full source read-back is conditional on dialect admissibility; one environment-completeness theorem explicitly covers an ordinary-positivity fragment. Neither successful parsing nor a generic ACCEPT alone establishes every advertised source-level or model-theoretic property. [S3] [S4] [S5]

## Stack

| Layer | Technology and role |
|---|---|
| Formal core | Rocq PCUIC syntax, typing, conversion, normalization/injectivity interfaces |
| Checker | Typed, Template, almost-untyped and locally nameless algorithms; environment/nested positivity checks |
| Model | Relative consistency over intuitionistic set theory with universes; core, mutual and nested layers |
| Interchange | Rocq-defined NDJSON parser/printer, Lean translation and back-translation |
| Executable | Standard Rocq extraction to OCaml, trusted primitive realizations and shell; Zarith and Rocq runtime |
| Build | Rocq development version 9.4+alpha, Equations main, OCaml 4.14; Make and source-coverage tooling |
| Service infrastructure | No database, web authentication or CORS layer in the reviewed checker entry points; not applicable to its batch interface |

## Key Features

### File-level specifications, not just abstract syntax

`run_unified_main_sound` connects acceptance to an imported and kernel-checked environment. `run_unified_roundtrip` additionally states canonical printing and read-back relations. Crucially, the latter's source reconstruction clauses sit behind `admitted d f = true`: this is an input-admissibility predicate, **not** Rocq's `Admitted.` escape hatch. The runtime reports admissibility separately from its verdict, and incremental Lean checking explicitly says source read-back is not claimed. [S3] [S6]

### A visible assumption boundary

`direct_kernel_assumptions` requires deep type-constructor injectivity, deep normalization and declarative comparison injectivity for well-formed environments. Its enclosing certificate also packages checker flags, PCUIC guard correctness, Template guard coincidence and guard obligations. These are theorem premises, not values the executable obtains or checks at runtime. The README distinguishes injectivity for soundness from normalization for completeness/termination, but the concrete unified theorem inspected takes the stronger bundled certificate. [S4]

A literal static search of tracked Rocq source found no `Admitted.` or `admit.` strings. This is not an assumption audit or evidence that all proofs compiled: hypotheses, abstract module signatures and extraction realizations still carry trust. The CI grep gate itself explicitly excludes the `MRUtils.todo` extraction stub. No `Print Assumptions`, `coqchk` or equivalent was run. [S4] [S9]

### Consistency is relative and fragment-specific

The set model is parameterized by `IZFU`, a module signature for intuitionistic set theory with countably many Grothendieck universes and W-type closure. Its `Axiom` declarations specify the assumed model rather than silently establishing an absolute consistency proof. Separate variants add excluded middle and choice. [S7]

The published consistency interfaces require supported environments and either an axiom-free condition (with designated quotient exceptions) or explicitly permitted axiom shapes. The documented limits include cofixpoints, primitive values, mixed Prop/Type mutual blocks, and incomplete acceptance of real nested environments. This is not a claim that every environment accepted by every runtime mode has a discharged model certificate, nor that arbitrary source axioms become true. [S7]

## Architecture

1. **Specification:** `common/` and `pcuic/` define universes, environments, annotated typing and conversion.
2. **Algorithms:** `safechecker/` develops conversion, type/declaration checking, positivity and whole-environment checking, with soundness/completeness statements under explicit resources.
3. **Interchange:** `export/` parses each dialect, translates Lean, normalizes representations and provides round-trip statements.
4. **Pipeline:** Rocq-level `pipeline/Driver.v` selects guards and modes; OCaml `main.ml` forces extracted partial computations and handles files/verdicts.
5. **Semantics:** `setmodel/` separately connects supported typing judgments to an interpretation, including nested-to-mutual compilation.
6. **Acceleration:** `prototype/fast-checker/` and native runtime helpers optimize conversion, indices, sharing and replay. [S2] [S3] [S4] [S5] [S6] [S7] [S8]

### Guard and extraction boundaries

Both executables select a structural Lean guard from the detected dialect even without `--lean`. The extra constructor-path/list-eliminator cases still need a general typing certificate. Detected Rocq input instead uses a shape-only compatibility guard for self-checking; the README calls that self-check unsafe. Consequently, “the checker checked its own proofs” is not a closed bootstrap argument. [S2] [S6] [S8]

Standard Rocq extraction is unverified here; the README explicitly says MetaRocq's verified erasure/extraction has not been ported. The OCaml compiler/runtime, Rocq proof checker used to validate the development, extraction mappings, primitive representations, shell and sharing/index implementations belong in the practical trust story. `Driver.v` names these boundaries, and the Makefile also transforms generated OCaml before compiling it. A verified parser in Rocq is valuable, but does not certify every native parser shortcut or the resulting machine code. [S2] [S6] [S10]

The fast-checker guide explicitly says its experimental native LN worker and carried index have no correctness proof; the current benchmark notes also leave end-to-end native optimization correctness open. Do not transfer a safe-path theorem to the fast executable by name alone. [S8]

## Security, Resources and Recovery

- **Input consistency:** `Byte_string.with_snapshot` copies input to a private temporary file, unlinks it after opening, and uses protected descriptor cleanup; mapping/buffered access then share stable bytes. This prevents later edits from changing the already captured input between validation and diagnostics. It does not guarantee that a concurrently changing original was copied atomically. [S11]
- **Availability is not proved:** the pipeline is a partial computation; divergence produces no verdict. The shell maps stack exhaustion, out-of-memory and file errors to DECLINED, not ACCEPT. No top-level CPU deadline or input-size quota is visible in the inspected CLI. Use external CPU/RAM/disk limits and an unprivileged sandbox for adversarial exports; a host OOM kill can bypass language-level handling. [S3] [S6]
- **Filesystem authority:** caller-selected output and diagnostic paths are opened directly. Output publication is not an atomic rename/transaction, so interruption can leave a partial file. Keep output separate and promote it only after a successful checking verdict. `--reprint` exits successfully without type checking; exit code zero alone is insufficient if a wrapper permits this mode. [S6]
- **Recovery:** bisection and mismatch explanations are useful diagnostics. Incremental checking and phase “checkpoints” describe prefix processing/progress, not a demonstrated durable restart protocol. The inspected entry points expose no resume operation. After interruption, rerun the same immutable export and pinned binary; do not treat progress logs as acceptance certificates. [S6] [S8]
- **Scale:** project-reported December 17 fast runs use 12.98 GiB for CSLib, 34.58 GiB for Mathlib and 26.10 GiB for GRH, with roughly 20, 50 and 36 minutes wall time. These are upstream measurements of a different commit, `ec85116ee98fdc598ef0c402cb8a6654a24efbda`, not measurements reproduced at this review SHA. Input hashes, tool versions and declaration counts improve traceability, but do not close the proof gaps. [S8]

## Maturity and Verification Evidence

Public metadata observed on 2026-12-17 reported 28 stars, 2 forks and 17 open issues/PRs combined; last push 2026-12-17T17:46:09Z. These are activity counters, not quality guarantees. The public releases API returned an empty list. Review scope is the exact snapshot above, not later main changes. [M1] [M2]

The build workflow configures Rocq `dev`, OCaml `4.14-flambda` and Equations `main`, then invokes `make ci`. Root CI includes tooling unit tests, `all-local` and build-artifact coverage verification. The separate `make -C pipeline test` target contains additional runtime/differential/negative fixtures; it is not explicitly invoked by root `ci`. Mutable toolchain branches and action tags weaken exact reproducibility; pin them for a controlled experiment. [S9] [S10]

**Observed GitHub results:** the exact reviewed SHA had zero public check runs at inspection. The latest five runs returned by the build-workflow endpoint were all failures dated 2026-10-23, not this revision. Latest returned build run 39925030428 lists failed `checktodos` and `build` jobs with empty step arrays; that metadata does not establish the failure cause. Recent successful Website runs are publication jobs, not proof validation. No current green proof build was observed. [M3] [M4] [M5]

Static inspection covered README/license/build configuration, key theorem signatures and certificates, consistency interfaces, extraction driver, CLI/snapshot handling and the fast-checker guide/benchmark. It did not audit every proof, generated OCaml module, dependency, native optimization or exporter. No source code was executed; local work was limited to reading/searching source and validating the review artifacts.

## Comparison

| Option | When to prefer it | Tradeoff against Rocq4All |
|---|---|---|
| [MetaRocq](https://github.com/MetaRocq/metarocq) | Rocq metaprogramming and existing certified-erasure research | Rocq4All adds a shared typed/extensional Lean/Rocq theory; its inherited certified extraction is not yet ported |
| [Lean4Lean](https://github.com/digama0/lean4lean) | Lean-focused independent kernel research | Less cross-system translation surface; verify that project's current proof coverage separately |
| [con-leche](https://github.com/leanprover/con-leche) | Lean-only model-based checking | Compare consistency, specification soundness and completeness as distinct guarantees, not a single “verified” checkbox |
| Native Lean/Rocq kernels | Normal proof development and ecosystem compatibility | Independent Rocq4All rechecking can add diversity, but its supported features and trust boundary differ |

These are fit comparisons, not fresh audits of the alternatives. Rocq4All's own related-work claims and timings are source claims; this review does not independently endorse its complete ranking of other kernels. [S2]

## Self-Hosting Notes

This is a source-built local checker, not a turnkey hosted service. A controlled trial should pin the repository and exact Rocq/Equations/OCaml dependencies, start with a small supported export, select the required dialect and Prop/SProp configuration, record input hashes and full verdicts, and separate safe versus experimental fast results. The documented development toolchain is a maintenance commitment. [S2] [S6] [S10]

For higher-assurance use, first require a reproducible green proof build at the chosen commit, inspect the instantiated kernel/guard certificate and theorem assumptions, establish input admissibility and allowed source axioms, then determine whether the desired consistency fragment applies. Keep standard extraction and native optimization trust explicitly in the acceptance policy. No deployment or proof-validation commands were run for this review.

## Evidence and Attribution

All source citations below are pinned to the reviewed commit. Ranges identify the central evidence; links without ranges cover the named document.

[S1]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/LICENSE
[S2]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/README.md
[S3]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/safechecker/theories/pipeline/TemplateNestedExportPipeline.v#L1-L157
[S4]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/safechecker/theories/template-typechecker/TemplateDirectInductiveCorrectness.v#L272-L297
[S5]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/safechecker/theories/environment-checker/TemplateDirectKernelCompleteness.v#L1-L57
[S6]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/pipeline/main.ml
[S7]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/setmodel/README.md
[S8]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/tools/benchmarks/unified-fast-20261217/README.md
[S9]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/.github/workflows/build.yml
[S10]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/pipeline/Makefile
[S11]: https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/pipeline/byte_string.ml#L242-L273
[M1]: https://api.github.com/repos/MetaRocq/Rocq4All
[M2]: https://api.github.com/repos/MetaRocq/Rocq4All/releases
[M3]: https://api.github.com/repos/MetaRocq/Rocq4All/commits/5a7e2c017a41666c6ecc6e737de90dec853f730f/check-runs
[M4]: https://github.com/MetaRocq/Rocq4All/actions/runs/39925030428
[M5]: https://github.com/MetaRocq/Rocq4All/actions/workflows/build.yml

Additional directly inspected sources: [extraction driver](https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/pipeline/Driver.v), [set-theory signature](https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/setmodel/theories/Core/SetTheory.v#L1-L110), [fast-checker guide](https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/prototype/fast-checker/README.md), [root build](https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/Makefile#L167-L174), [admission gate](https://github.com/MetaRocq/Rocq4All/blob/5a7e2c017a41666c6ecc6e737de90dec853f730f/checktodos.sh).

**Attribution:** MetaRocq/Rocq4All contributors; coordinated by Nicolas Tabareau. MIT-licensed project. This review is independent analysis, not an endorsement or a reproduced proof-validation result.
