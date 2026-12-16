# ReFlex (reflex-prover/reflex)

**Repo:** https://github.com/reflex-prover/reflex
**License:** MIT at root (2024 tla-rs contributors); imported files retain separate notices and applicable upstream terms.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** c7f6215aba402981b3d754dd486fe4e33db06de3, main; committed 2026-12-15T19:36:01Z. Scope: current documentation, shared ghost-log framework, selected OpenRaft and raft-rs boundaries, legacy RSL axioms, manifests, measurement/negative-control scripts and CI. Not a line-by-line audit of all case proofs.
**Verification:** Static review only. No installation, source execution, compilation, Verus invocation, model download, benchmark or live-system probing. Public GitHub metadata and source were accessed anonymously.
**Stack:** Rust/Verus, vstd, Z3, Python, SCons; inherited Rust transpiler/model checker and native runtime; .NET 6 for the documented full build.
**What it is:** A refinement framework and substantial proof corpus connecting selected distributed-system implementations to formal specifications, with an AI-assisted proof-engineering workflow.

---

## Verdict

⚠️ **Interesting — serious proof-engineering artifacts, not an unconditional certificate for upstream systems.** Ghost-log permissions, explicit I/O correspondence and indexed audit surfaces are valuable. However, the OpenRaft case explicitly retains six unproved protocol facts, while port/upstream equivalence and host/storage/network contracts remain outside the machine-checked guarantee. Use it for a bounded verification pilot with an expert assumption audit, not as evidence that an entire production deployment is correct.

## What It Is

This is ReFlex, not the unrelated Python UI framework named Reflex. The former stonysystems/tla-rs URL resolves to this repository; the root Cargo manifest still calls the package tla-rs 0.1.0. That historical identity explains the large inherited specifications, transpiler and runtime alongside the newer refinement work. The public API reported 95 stars, 12 forks and last push 2026-12-15T19:36:03Z at retrieval; the releases endpoint returned no releases. These are discovery metadata, not quality evidence. [S1][S2]

The README reports 72 bugs in nine original projects, 53 previously unknown, 8–42 hours per system using one Claude subscription, and only 2.2% of the proof requiring human review. Its current table also includes the separately contributed PQSee case. These are author-reported results, not independently reproduced findings here. “Without rewriting” means a documented port into Verus's supported Rust subset, with fixes and transformations—not verification of unchanged arbitrary upstream binaries. [S1][S3]

## Stack and Architecture

| Layer | Role |
|---|---|
| Protocol specifications | Raft/RaftOR, TiKV, TCP, Kademlia, Timely, QUIC, Delta and Qdrant models and safety proofs |
| Shared framework | Ghost logs, permissions, tickets, I/O records, composition and restart/run models |
| Ports | Selected upstream components, coupling predicates, trusted shims, host interfaces and top theorems |
| Toolchain | Verus/vstd/rustc/Z3; Python generators, lints, controls and metrics; SCons full build |
| Inherited tooling | syn/quote parsing, serde/TOML configuration, clap CLI, rayon/dashmap, libloading native model-check evaluation |

The architecture is concrete: ported executable effects are recorded under a permission chosen before the effect; StateMatch ties replay to concrete state, IOMatch ties real messages to records, and per-node segments compose into a distributed specification run. This helps separate local implementation bookkeeping from global safety reasoning. OpenRaft's bridge contains actual proof functions, predicates and crash variants, rather than only an agent prompt or success narrative. [S2][S4][S5]

## Key Features and Proof Claims

### 1. Inspectable audit surfaces are the strongest contribution

The raft-rs surface indexes entry-point preconditions, storage traits, views, scope and trusted contracts. Its trusted manifest names external bodies, uninterpreted readings and admitted hash/key-model facts with reasons. CI checks manifests, I/O wrappers, ghost fields and port-change rules. This makes review more tractable, but a complete manifest proves inventory discipline, not that each listed assumption is true. [S6][S7][S8]

### 2. OpenRaft's argument is explicitly not closed

The pinned OpenRaft verification summary identifies six remaining protocol-level assumptions (rows 5, 8, 25, 39, 47 and 59), distinct from legitimate contracts owed by an outside storage or network implementation. It explains that these should follow from cluster safety but are assumed by the per-node proof before composition establishes that safety. Its own wording is that the argument is not closed at these six places. [S9]

The implementation supports that warning: the trusted proof function boundary_row(row, b) has an external body, no precondition establishing b, and an ensures b postcondition. This is an axiom-like escape hatch, not a checked proof of the asserted proposition. The summary reports 19 live calls: 13 external-contract calls and six protocol-fact calls. Those counts are the project's documented inventory, not a newly executed census. A successful verifier run is therefore compatible with this unresolved trust boundary. This finding does not imply every other case uses the same assumptions. [S10]

The OpenRaft summary also lists unverified quorum arithmetic and a leader-clock update, and notes that the Node host wrapper is outside the verified region and does not mechanically check callers against the step preconditions. These are material qualifications to the README's broad correctness language. [S9]

### 3. Tool and legacy-axiom soundness remain relevant

The trusted computing base includes Verus, Z3, rustc, vstd axioms and the correctness of contracts assigned to unverified code. Semantic review must also establish that the specification, property and message readings express the intended requirement. Port ledgers and differential tests support—but do not prove—equivalence with the pinned upstream implementation. Safety is covered within scope; liveness and arbitrary concurrent Rust are explicitly not. [S2][S9]

Open issue #18 reports unjustified view-injectivity axioms for legacy RSL values containing hash tables, potentially conflicting with vstd's richer well-formedness model. The named axiom definitions remain in the pinned source. This is a specific unresolved legacy proof concern, not an independently demonstrated exploit and not evidence that every ReFlex theorem depends on those axioms. It reinforces why whole-crate verification counts alone are inadequate assurance. [S11][S12]

## Benchmarks, Cost and Reproducibility

The quickstart pins Verus 0.2026.12.11.db8bdff with Rust 1.100.1 and the vstd_hash_wf configuration. It reports 35 verified obligations for the toy, 39 for the OpenRaft module, and 13,259 for the full crate; approximately six minutes for OpenRaft and twelve minutes for the full crate on a 64-core server. CI comments instead describe roughly four CPU-hours and hours on hosted runners. These are different resource/time measures, not laptop promises. No peak-memory budget or independently verified dollar cost is established by this review. [S13][S14]

The 2.2% claim is not a measured human-review-time reduction or a statement that the entire trusted computing base is 2.2%. The metrics distinguish specifications, safety proofs, implementation proof, trusted bodies, contracts and I/O review. OpenRaft's I/O count explicitly excludes the top theorem and whether any entrance/exit lacks a wrapper; shared tools and library definitions are additional review obligations. The locality scripts also describe their classifications as approximate. A subscription and elapsed hours are not a reproducible token ledger, model pin or spending cap. [S9][S15]

There is useful reproducibility infrastructure: upstream lock files, component ledgers, verification summaries, benchmark scripts and mutation-style negative controls. The OpenRaft lock pins upstream 49488dd5b4d3024867dacd31cf5593b8e4c31aa6 plus checksummed dependency archives. Delta-rs performance documentation separates unmodified pin, fixed pin and verified-port fork, a sensible way to distinguish bug-fix cost from verification transformations. It also openly records 1,253 passing and 122 failing library tests in both fork and fixed baseline, explaining fixture-path failures and two behavior-change tests. That is not a clean all-tests-pass benchmark claim. Historical logs and case measurements must be matched to their recorded revisions, not silently treated as this HEAD. [S16][S17]

Negative controls deliberately undo fixes or remove recording/view obligations and require verification rejection; some modes mutate the working tree and restore it. Their presence is useful anti-vacuity evidence, but this review did not execute them and rejection of selected mutants cannot establish completeness. [S18]

## Tests, CI and Maturity

Anonymous GitHub Actions metadata showed completed successful CI and Verus runs for the exact reviewed SHA. This is observed hosted status, not a local reproduction or proof that every optional benchmark ran. Push/PR CI runs transpiler tests, lint/format and structural evidence guards; full Verus verification is nightly/manual, not an automatic per-PR job. The Verus workflow follows the latest rolling toolchain and has a 330-minute timeout. TLAPS-Bench is manual-only; its workflow comment says the weekly schedule was disabled after weeks of failures. [S8][S14][S19][S20]

This is a large active research artifact with unusually candid case boundaries, not a stable released verification product. Keep source/toolchain/output hashes together, rerun the selected theorem and its dependencies, inspect assumptions, and retain raw verifier output before promoting any claim. Neither a badge nor an agent's “done” summary replaces those checks.

## Authority, Security and Privacy

ReFlex's proof workflow is local tooling, not a hosted multi-tenant application; web authentication and CORS are not its principal boundary. A coding agent still receives the shell/file/network authority of its host. Repository prompts and the supplied agent permissions configuration are not a sandbox, spending control or authorization policy. Do not inherit another repository's broad permissions automatically. [S13][S21]

The inherited native model checker invokes compilers and loads generated shared libraries in-process with libloading. Treat code/models and build scripts as executable inputs, not harmless theorem text. Run them in an isolated environment without production credentials, with bounded CPU/RAM/disk/network and explicit approval for external services. CI downloads verifier/solver tooling; moving action/toolchain references add supply-chain and reproduction dependencies. No vulnerability scan or exploit test was performed. [S22][S14]

Checking an existing proof does not require a paid LLM account. Using a hosted coding agent may disclose proprietary code, specifications, logs and bug reports to that provider; privacy then depends on the chosen service and configuration, not ReFlex. Source artifacts and diagnostic logs persist on disk and in commits. Review and redact before sharing them; there is no basis here to promise automatic retention limits or zero egress.

## Persistence and Recovery

The ghost log is logical proof state, not an operational write-ahead log or a backup service. The shared crash model tracks which old records survive restart and requires exposure of relevant earlier sends in the final log. OpenRaft's crash theorem depends on host/storage duties including ordered execution, truthful durable flush acknowledgement, recovery from persisted state and durability of claims already sent. It does not prove a filesystem, storage engine or arbitrary host implements those duties. [S5][S9]

The agent playbook's phase commits provide manual project checkpoints, not a durable job supervisor, automatic budget cap or guaranteed resume after a failed tool call. Preserve the source pin, toolchain pin, generated evidence and raw logs; restart failed verification with the same inputs rather than relying on conversational memory. [S13]

## Comparison

| Option | When it fits | Tradeoff against ReFlex |
|---|---|---|
| [Verus](verus.md) directly | A bounded Rust algorithm or API with explicit contracts | Smaller conceptual scope; distributed refinement/composition must be designed separately |
| TLA+ with TLC/TLAPS | Protocol models, bounded state exploration or deductive model proofs | Strong modeling workflow; implementation correspondence remains separate |
| IronFleet / Ironclad | Studying integrated verified-system methodology | Important ancestor, not a drop-in proof service for arbitrary existing Rust |
| Differential tests, property tests and fault injection | Checking real integration behavior and port/upstream differences | No universal proof, but exercises host/port boundaries that formal premises may exclude |

ReFlex's strongest fit is a systems team that can pin one component, review its property/specification and audit every remaining assumption. Combine proof with integration tests; do not replace deployment validation with a theorem whose host obligations have not been established. [S2]

## Self-Hosting and Adoption Notes

Start with the small example and one selected case in a disposable x86-64 Linux environment using the documented pinned toolchain. Budget separately for solver resources, a complete-crate run, negative controls and human review. Avoid installing rolling tooling into a production environment. Before adoption, close or explicitly accept case-specific proof gaps, verify host contracts, reproduce the relevant negative controls, and compare the port against the exact upstream revision.

Root MIT permits reuse with its copyright/permission notice; it does not erase imported licenses. README explicitly preserves imported notices, and the tree includes separate Apache-2.0, MIT and BSD-2-Clause material under docs/licenses/tlaps-bench. Audit the precise files/dependencies being extracted. This review copies no source implementation. [S23]

## Evidence and Verification Limits

Citations below refer to the exact reviewed source unless explicitly marked as live metadata. Public canonical/legacy identity and duplicate checks found no earlier review of this source. Static inspection validates the described mechanisms and disclosures, not solver soundness, benchmark performance, all bug classifications, all 53 novelty claims, or the linked paper's evaluation. The paper PDF was not independently assessed. No source-provided scripts or tests were executed.

[S1]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/README.md
[S2]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/overview.md
[S3]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/verified-systems.md
[S4]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/ports/openraft/exec_bridge.rs
[S5]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/protocol/ghost_log_crash.rs
[S6]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/ghost-log/raftrs/audit-surface.md
[S7]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/ports/raftrs/surface/trusted.txt
[S8]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/.github/workflows/ci.yml
[S9]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/ghost-log/openraft/verification-summary.md
[S10]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/ports/openraft/shims/verus_glue.rs#L782-L795
[S11]: https://github.com/reflex-prover/reflex/issues/18
[S12]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/implementation/RSL/cmessage.rs#L260-L270
[S13]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/quickstart.md
[S14]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/.github/workflows/verus.yml
[S15]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/scripts/locality/README.md
[S16]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/third_party/openraft.lock
[S17]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/ghost-log/delta-rs/perf.md
[S18]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/scripts/deltars/negative_controls.py
[S19]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/.github/workflows/tlaps-bench.yml
[S20]: https://github.com/reflex-prover/reflex/actions/runs/49680771540
[S21]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/.claude/settings.json
[S22]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/transpiler/src/modelcheck/native_compile.rs
[S23]: https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/LICENSE

Additional evidence: [CI run](https://github.com/reflex-prover/reflex/actions/runs/49629193676), [RSL tuple axiom](https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/src/implementation/RSL/types_i.rs#L640-L660), [line-count method](https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/scripts/locality/paper_table.py), [dependencies](https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/transpiler/Cargo.toml), [root manifest](https://github.com/reflex-prover/reflex/blob/c7f6215aba402981b3d754dd486fe4e33db06de3/Cargo.toml), [imported notices](https://github.com/reflex-prover/reflex/tree/c7f6215aba402981b3d754dd486fe4e33db06de3/docs/licenses/tlaps-bench). Live metadata: [repository](https://api.github.com/repos/reflex-prover/reflex), [releases](https://api.github.com/repos/reflex-prover/reflex/releases).

---

**Attribution:** ReFlex / reflex-prover contributors; historical tla-rs contributors; MIT root license and applicable imported notices. Analysis of public artifacts only.
