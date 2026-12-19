# Rattle (anthropics/rattle)

**Repo:** https://github.com/anthropics/rattle
**License:** Apache-2.0 for original code; component licenses and NOTICE files also apply. Preserve attribution, notices and applicable redistribution terms.
**Reviewed:** 2026-12-19 (UTC)
**Revision:** 3237c1496bb7566637d2bacf51c67d8c984d4e56 (main; initial-release commit dated 2026-12-17). Scope: language/compiler, AnTT, x86 model, selected examples, manifests, cache implementation and test infrastructure; not a line-by-line proof audit.
**Verification:** Static review only. No installation, source execution, builds, tests, proof checking, benchmarks, accounts or paid calls.
**Stack:** Self-hosted Rattle, AnTT/Rust 2024, Lean, Bazel 9.3.1, Cargo and Linux/x86-64.
**What it is:** A Rust-like systems language with dependent contracts and a verified compiler-backend research stack—not an agent framework or production compiler distribution.

---

## Verdict

📚 **Study: unusually substantial verification research, explicitly not a deployment candidate.** The valuable contribution is the connection from contracts through MIR and backend refinement to executable behavior under a machine model. That does not remove the trusted frontend, checker, build, caches or environmental assumptions. The authors label this unmaintained, unaudited research with known soundness and frontend issues; do not use it to certify hostile code or production safety. [1–4]

## What It Is

Rattle combines three projects: a Rust-like language and self-hosted compiler; AnTT, a Cartesian cubical dependent type theory/proof assistant; and x86/Linux models in Lean and AnTT. Functions express preconditions and postconditions in AnTT. The compiler generates proof obligations over MIR; checking these establishes the MIR-level claim, while backend refinement connects suitable programs without foreign code to executable bytes under the model. It targets formal-methods researchers and systems programmers willing to own specifications and a sizable trusted base. [1–5]

The key distinction is **a proved backend source versus the actual compiler executable**. Source-to-MIR correctness is trusted. Bootstrapping builds AnTT with Rust, uses an AnTT reference compiler, then self-hosts through four rebuilds with the last two O3 binaries required to match. The resulting executable links unverified AnTT and musl and is built without checking its proofs. Independent AnTT rechecking is offered for backend proofs, not as a magical elimination of the trusted base. [2–4]

## Stack

| Layer | Technology and boundary |
|---|---|
| Source and contracts | Rattle Rust-like syntax; contracts/specifications in AnTT; separate specifications and proofs |
| Compiler | Parsing/resolution/type checking/lowering, borrow checker, proof generation, MIR interpreter, baseline/optimizing backends; CLI and driver own orchestration |
| Proof assistant | Rust 2024 workspace; fast and slow kernels; libc, mimalloc, num-bigint, serde_json; release overflow checks enabled |
| Build | Bazel 9.3.1/Bazelisk; pinned Rust nightly 2026-08-15, Cargo locks, gcc, musl, Bash/GNU tools |
| Machine model | Lean and AnTT x86 plus idealized Linux user process; Lean executable runner is separate |
| Deployment | x86-64 Linux/AVX2; no package registry, hosted service or account prerequisite in the documented core workflow |

Evidence: manifests, CLI and component documentation. [2,4–7,15]

## Key Features

### Contracts travel farther than ordinary source annotations

Unsafe code is verified too; inline assembly can have contracts and refinement proofs. Borrow-checker and proof-generator outputs are rechecked rather than inherently trusted. The backend theorem relates fair executable runs to fair MIR runs, preserving the specified calls and outcomes under its assumptions. Foreign functions instead introduce axioms and lose the executable-level theorem. Read the current program's emitted axioms, not merely a library's successful build. [2,3,5]

### Concrete examples make the architecture inspectable

The expression compiler takes '1 2 add 7 mul neg' and emits an executable whose specified output is -21 followed by a newline. Its reference interpreter supplies the readable meaning; AnTT twins connect that meaning to contracts. This is a clearer starting point than treating the whole compiler as one proved black box. The zlib example compares three implementations against one reference specification; the ray tracer connects real-number optics, approximation and optimized floating-point implementations. These are source claims and artifacts, not independently reproduced results here. [8–10]

### Resource controls exist, but are not resource proofs

AnTT exposes per-task step and memory limits, arena limits, worker counts and a Linux process-memory limit. CLI defaults document 50 million steps and 8 GiB of values per task; parallel tasks multiply live memory. The process limit defaults to nine tenths of machine/container memory and terminates with an inconclusive status when exceeded. These are operational controls, not proofs that the target program stays within a budget. Rattle's CLI selects worker parallelism and accepts an explicit thread count. [7,11]

## Architecture

Source + contracts → trusted frontend → MIR + proof obligations → AnTT check → backend refinement → x86/Linux executable model.

Three boundaries matter:

1. **Statement boundary:** a proof of the lowered MIR is not proof that the frontend captured what the human read. The threat model reports silent frontend miscompilations and misleading-contract cases.
2. **Checker/build boundary:** AnTT's fast kernel, elaborator, serialization, native extensions, interfaces, caches, Rust bootstrap, build rules and compiler executable remain relevant trust dependencies. The slow kernel's claimed verification is narrower than the entire checker; its proof is not published in this release.
3. **World boundary:** model-to-hardware correspondence is tested, not proved. The theorem assumes a covered processor, Linux behavior, permitted signals, suitable resource limits and no debugger or unexpected memory modification. These assumptions are not runtime-enforced. [3–5]

### Authority, security and privacy

This is local compiler tooling, not a multi-tenant authenticated service: CORS/session controls are not the relevant boundary. Build files, source dependencies, native extensions and scripts must be trusted; verifying something is not permission to execute it with host credentials. Bazel disables network access for sandboxed actions by default, but dependency acquisition still needs network and this is not a whole-toolchain security boundary. The x86 runner forwards many guest system calls to the host: its file-box option is **not a security sandbox**. [1,3,6,12]

The reviewed core workflow needs no model subscription or hosted inference. Optional AI assistance is separate; sending source/contracts to an assistant has that assistant's data-handling and billing terms. Source, elaborated terms, build outputs, reports and proof caches remain local artifacts whose filesystem permissions and backups matter. This was not an exhaustive telemetry or network audit; no blanket no-egress guarantee is made.

### Persistence and recovery

AnTT persists checked artifacts and declaration records in its cache. The inspected atomic-write helper creates a unique adjacent temporary, writes it, and renames it; failed writes are cleaned up and later checks can sweep stale temporaries. This protects readers from partial writes, but the helper does not fsync files/directories, so it is not a demonstrated power-loss durability protocol. Recomputable caches are not a substitute for source/proof backups. [11,13]

More importantly, a valid cache entry can be admitted without rechecking its proof. Cache writers therefore share proof authority. Checksums address accidental damage, not an untrusted writer. The authors report stale-cache soundness faults and advise clean rebuilds after relevant library changes; edits during verification can leave a verdict about earlier text. For important results, freeze source, record the toolchain and assumptions, isolate caches and follow the documented fresh-cache/slow-kernel recheck procedure. No crash/restart experiment was performed. [3,4,11]

## Evidence, maturity and benchmark claims

| Claim or signal | Evidence and qualification |
|---|---|
| 10× faster debug builds; sub-100 ms incremental edit-to-binary | Root README presents these as goals. No independent measurement here; not a build-time SLA. |
| zlib around 1.5× libdeflate decompression | Preliminary author claim. Scripts/data instructions exist; tuned on AMD Zen 5, held-out 42-file set, raw-deflate comparisons. No streaming or preset dictionaries; not a general zlib replacement. |
| Ray tracer competitive with Embree | Author reports 0.9–1.0× Embree time for large scenes, 1.2–1.6× for small scenes; BVH construction 4–5× slower. At least three runs, 12 shared Ice Lake vCPUs, roughly 10% ratio variation. Earlier compiler; benchmark absent from release. |
| Testing breadth | Bazel tests/proof targets, frontend comparisons, backend fuzzing, cache/rerun tests and model validation are documented/present. None run here. |
| CI evidence | No checked-in GitHub workflow files found; public check-runs query for reviewed SHA returned zero. This does not establish that no private CI exists. |
| Maintenance/release | Explicitly not maintained and not accepting contributions. Public releases and tags APIs returned empty arrays. Commit message “Initial release” is not a tagged release. |
| Popularity snapshot | Anonymous API: 8,595 stars, 418 forks, 55 open issues/PRs combined; last push 2026-12-17. Counts are volatile and are not quality evidence. |

Sources: [1–4,9,10,14]. Public accessibility was checked anonymously. The shallow snapshot does not establish long-term maintenance history or validate all proof terms.

## Comparison

| Need | Better comparison point | Decision |
|---|---|---|
| Production Rust with a mature ecosystem | [Rust](https://www.rust-lang.org/) | Prefer it for deployment/tooling portability; ordinary Rust does not provide Rattle's end-to-end functional contracts. |
| Verified compilation of C | [CompCert](https://compcert.org/) | Evaluate its defined language, target and licensing envelope; not a Rust-like dependent language replacement. |
| Rust-oriented program verification | [Verus](https://github.com/verus-lang/verus) | Compare proof ergonomics and exact trusted compilation boundary rather than assuming identical executable theorems. |
| Language/compiler proof research | Rattle | Strong study material for contracts, proof-carrying compiler stages and readable specifications; accept unsupported research tooling and known holes. |

These are fit comparisons, not benchmarked alternatives or an audit of those projects. Related public reading: [Rocq4All review](https://github.com/RueClaw/public-data/blob/main/reviews/rocq4all.md) for the separate question of checker implementation versus theorem scope.

## Self-Hosting Notes

There is no server to deploy in the basic workflow. The documented compiler prerequisites are x86-64 Linux with AVX2, gcc, Bazelisk, Rustup, Bash 4.4+ and GNU tools. General use calls for 16 GiB RAM and about 10 GB disk; bootstrapping is estimated at four to six hours on 12 cores and 32 GiB RAM. The documented test runs request 32 GiB RAM and 100 GB disk. These are author estimates, not measurements in this review. Test timeouts exist, but target-program time, peak memory, absence of stack/heap exhaustion and external spending are not proved. [2,6,11]

Use only trusted inputs in an isolated disposable environment without personal credentials; preserve source/proofs and build provenance, not an assumption that caches are always valid. An unproved build has **no guarantees, even for safe-looking code**. A proved program may immediately exhaust its stack while satisfying the stated refinement theorem, and an IO contract describes calls—not durable filesystem results. Do not infer crash consistency, operational progress, constant-time behavior or general distributed-system correctness. [2,3,5]

## Verification and limits

Reviewed documentation, manifests, selected entrypoint/cache code, test paths and public repository metadata. No source toolchain, test, demo, proof, model runner or benchmark was executed. No external accounts, services or paid calls were used. Findings are a bounded static assessment, not a security audit, independent proof verification or certification of benchmark claims. No source code was extracted for reuse. The review guide (not the source project) passed 16 isolated browser combinations across 390/1440-pixel widths, normal/reduced motion, standalone scripts on/off and scriptless sanitized Paper/Catppuccin modes; keyboard disclosures and theme selection were exercised. Desktop standalone and phone sanitized screenshots were visually inspected. Template CSS/JavaScript were preserved exactly.

## Sources

All repository citations below are pinned to the reviewed commit.

1. [README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/README.md)
2. [rattle/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md)
3. [rattle/docs/THREAT_MODEL.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)
4. [antt/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/README.md)
5. [rattle/compiler/backend/refinement/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/backend/refinement/README.md)
6. [rattle/MODULE.bazel](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/MODULE.bazel)
7. [rattle/compiler/cli/rattle/src/main.rt](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/cli/rattle/src/main.rt)
8. [rattle/examples/exprc/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc/README.md)
9. [rattle/examples/zlib/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/zlib/README.md)
10. [rattle/examples/ray_tracer/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md)
11. [antt/crates/antt-cli/src/lib.rs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/crates/antt-cli/src/lib.rs)
12. [x86-model/README.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/README.md)
13. [antt/crates/antt-elab/src/atomic_write.rs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/crates/antt-elab/src/atomic_write.rs)
14. Public metadata: [repository](https://api.github.com/repos/anthropics/rattle), [releases](https://api.github.com/repos/anthropics/rattle/releases), [tags](https://api.github.com/repos/anthropics/rattle/tags), [check runs](https://api.github.com/repos/anthropics/rattle/commits/3237c1496bb7566637d2bacf51c67d8c984d4e56/check-runs). Retrieved 2026-12-19 UTC.
15. Licensing/build details: [LICENSE](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/LICENSE), [NOTICE](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/NOTICE), [rattle/NOTICE](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/NOTICE), [antt/NOTICE.md](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/NOTICE.md), [antt/Cargo.toml](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/Cargo.toml), [antt/rust-toolchain.toml](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/rust-toolchain.toml), [rattle/.bazelversion](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/.bazelversion), [rattle/.bazelrc](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/.bazelrc).

**Attribution:** Anthropic PBC, anthropics/rattle; Apache-2.0 with component exceptions and third-party notices.
