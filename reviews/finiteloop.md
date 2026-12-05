# FiniteLoop (wrong-nebula/finiteloop)

**Repo:** https://github.com/wrong-nebula/finiteloop
**License:** No project-wide license specified; public visibility is not a general grant to reuse or redistribute the code. Bundled third-party licenses cover their respective components only.
**Reviewed:** 2026-12-05 (UTC)
**Revision:** `acaf8fe5131dca1b6030a8e1fe533e57b8320342`, tag v0.2.0; repository-wide static inspection with emphasis on CLI, verifier, object rewriter, MCP, bridge, Studio, tests and CI.
**Verification:** Static source and public metadata inspection only. No installation, source execution, tests, builds, hardware benchmarks, accounts, paid calls or live service probes.
**Stack:** Python, C, Z3, Capstone, optional MLX; React/TypeScript/Vite and Z3-Wasm.
**What it is:** An experimental ARM64 synthesis, equivalence-checking and constant-time object-repair toolkit, with an offline-model path and a browser verifier—not a general autonomous-agent loop framework.

---

## Verdict

📚 **Study: unusually concrete verification machinery, but not a production crypto safety gate.** Separating untrusted synthesis from object rechecking is the right architecture. Missing project licensing, permissive build-wrapper defaults, cache trust and an incomplete Code Mode confidentiality boundary make direct deployment premature. The formal claims apply to modeled instruction/ABI assumptions, not arbitrary software or all side channels.

## What It Is

FiniteLoop proposes ARM64 machine-code candidates from specifications or x86/C references, checks supported kernels, and can patch Mach-O and Linux AArch64 ELF64 object slots. Deterministic optimization and verification do not require an LLM; neural synthesis uses MLX adapters. Studio implements local browser-side object inspection and Z3 proofs; an optional local bridge adds native execution. ANE/Ozaki arithmetic verification and research training harnesses broaden the scope beyond compilation. [S1][S2]

The public repository API reported creation on 2026-11-30, last push on 2026-12-02, 11 stars, zero forks and zero open issues at retrieval. The release list exposes v0.2.0, published 2026-12-02, targeting the reviewed SHA, without binary assets. A v1.0.0 tag also exists at a different commit; this review deliberately identifies the reviewed release rather than inferring chronology from version numbers. These are freshness signals, not validation. [M1][M2]

## Stack

| Layer | Tech |
|-------|------|
| CLI / integration | Python >=3.10; anc, anc-opt, anc-cc, anc-mcp, anc-cryptogate |
| Verification | Z3 bitvectors/memory/FP models, Capstone decoding; optional Bitwuzla/cvc5 replay |
| Native measurement | C MAP_JIT runners and dudect-style statistical timing on Apple Silicon |
| Synthesis | Optional MLX/mlx-lm and separately available adapters/model assets |
| Studio | React 18, TypeScript, Vite 6, z3-solver Wasm |
| Services / state | stdio MCP, loopback HTTP bridge, optional FastAPI verifier; files, cache and in-memory request ledger |

Python dependencies largely use minimum-version ranges; Studio has a lockfile and CI uses npm ci. The Python package is version 0.2.0 while Studio's manifest remains 0.1.0. [S2][S20]

## Key Features

### Real verification separation, with a shared semantic trust base

The independent object parser compares layout, symbol sets and bytes outside modified slots before proving changed code. It does not import the optimizer. This is stronger than trusting a generated manifest, but still trusts the same handwritten instruction lifters; replaying the same SMT formula with another solver cannot validate that the formula accurately models silicon. SMT2 files are replayable obligations, not independently checked machine-code proof derivations. [S3][S4]

Scalar UNSAT checks, bounded-memory safety checks, resource limits and rejection of truncated exploration are implemented controls—not merely README promises. Nevertheless, the departure ledger explicitly excludes speculative execution, DMP/GoFetch, power and EM leakage, and documents NaN/ABI restrictions. Timing experiments are evidence, not proofs. Alias handling has evolved: current rechecking defaults to partitions and supports region/loop paths, so the older disjoint-buffer and leaf-only descriptions in SPEC_LIMITS should not substitute for reading the actual selected mode. [S3][S5][S6]

### Object optimization is not a mandatory end-to-end gate

The optimizer checks candidate transformations, writes a patched object and produces a hash manifest; its main path does not automatically call the independent whole-object rechecker. The compiler wrapper catches optimizer errors and returns success unless ANC_CC_STRICT=1. Strict mode handles errors; it does not mean every input function was supported or certified. Native dudect, backup and sidecar manifest flags are off by default. [S7][S8]

Even explicit rechecking with --require-ct checks **modified symbols**, not unchanged potentially leaky functions. A successful equivalence report must not be presented as a whole-object constant-time audit. Keep the original, independently recheck changes, and separately audit the intended complete function set. [S3]

### Local-first does not mean untrusted-code isolation

Code Mode refuses execution when Seatbelt is unavailable, scrubs the child environment, denies network, file writes and process forks, and allows only listed parent RPC handlers. But its profile starts with allow default and never denies file reads. Arbitrary Python can therefore attempt to read files accessible to the process and return their contents via its result channel. This is a static confidentiality concern, not an executed exploit. Environment scrubbing alone does not protect credentials stored on disk. Parent RPCs intentionally retain native execution and selected file-write authority; output directories are restricted for Code Mode wrappers, not a universal policy for all CLI/MCP entry points. [S9][S10]

Its advertised wall timeout kills the child, while handler work runs synchronously in a parent daemon thread and is only joined for two seconds. That does not cancel an already running parent handler. Output limits truncate after StringIO capture, JSON serialization and receipt; they are not hard pre-allocation memory limits. RPC/sample counts constrain portions of the workload, not total host memory or a durable spending budget. [S9]

## Architecture

1. CLI/MCP/Studio accepts a specification, raw words or object.
2. A synthesis/repair/search layer proposes a replacement.
3. ABI-specific lifters, Z3 and optionally native runners assess it.
4. Object patchers preserve slot sizing and emit artifacts/manifests.
5. A separately invoked object rechecker verifies changes; optional secondary solvers replay the generated obligations.

The implementation is substantial and modular, with dedicated scalar, NEON, memory, relational-CT, region and loop modules. The main risk is boundary composition: a locally checked transformation, a whole-object integrity check, a timing experiment and a complete-application security claim are four different things. [S1][S3][S7]

### Authentication, credentials and privacy

The bridge enforces loopback host checks, origin filtering, constant-time token comparison, protocol/catalog admission and request-size limits. Tokens are supplied explicitly, through the environment, or randomly generated; Studio persists its token in localStorage. The allowlist includes the author's GitHub Pages origin plus localhost origins and configurable additions. These are useful controls, but an allowed frontend origin and its scripts become trusted with the token and native-work capability. Hashes provide integrity, not authorization. Keep the bridge private, and do not equate CORS with user isolation. [S11][S12]

The separate FastAPI verifier also has bearer authentication and rate limiting; it is not the Studio bridge. Neither component establishes multi-tenant isolation. Browser-only work avoids requiring a remote inference service, while connecting the bridge deliberately transfers code/object payloads to that local service. Model loading calls mlx_lm.load with a repository identifier, so offline use assumes the required assets are already present; no offline cold-start guarantee was demonstrated. No paid API is necessary for the inspected deterministic path, but Apple hardware, local memory/compute and optional remote training have real costs. [S2][S13][S14]

### Persistence and recovery

The bridge ledger contains at most 512 IDs in memory, evicts the oldest, and only deduplicates when a caller supplies an ID. Restart or eviction loses that protection; it is not durable exactly-once execution or resumable job storage. [S11][S15]

The compiler-wrapper cache key includes input bytes and selected flags but not compiler/verifier implementation revisions. Cache hits load cached object bytes and manifest without verifying their relationship or rerunning proofs. Treat the cache as trusted mutable state, isolate it, and invalidate it on verifier changes. This is a source-level integrity risk, not evidence of an observed compromised cache. [S8]

Cache writes use replacement, but the object patchers themselves write output bytes directly. The wrapper can optimize in place, and original backups are opt-in. A crash during write is not transactional recovery; retain originals outside the overwritten destination and make publication of a checked artifact a separate build step. [S8][S16]

## Tests, CI and maturity

The workflow defines Linux ELF/security tests, macOS verification with a larger nightly/manual subset, and Studio build plus a 48-case Wasm harness. Tests cover malformed object inputs, bridge auth/origin/host/size controls, verifier rate limits, alias soundness and wrapper caching. This is meaningful test intent and concrete regression material. It is not evidence that this revision's CI passed: run results were not verified and no tests were executed for this review. The workflow does not run every test file on every push; Python dependencies and action major tags are not immutable supply-chain pins. [S17][S18]

Reported benchmark/fuzz totals and ANE speedups remain author claims. No model availability, packaging completeness, native correctness, browser behavior or performance was reproduced. The handwritten lifter and binary-parser trust base needs deeper expert audit than this static review can provide.

## Comparison

| Need | FiniteLoop | Better-scoped alternative |
|------|------------|---------------------------|
| Validate LLVM optimization semantics | Works at supported ARM64/object boundaries | Alive2 checks LLVM IR transformations; it does not replace final-binary timing review |
| Detect target timing leakage | Integrates native timing with formal checks and repair | Standalone dudect is a smaller empirical timing harness, not an equivalence prover or auto-patcher |
| Study synthesis guarded by verification | Strong candidate/rechecker separation | Combine a conventional compiler with explicit validation gates rather than silently replacing the build pipeline |

The comparison is grounded in pinned upstream READMEs: [Alive2 at ef980329](https://github.com/AliveToolkit/alive2/blob/ef98032924fe151d45c32427fd46b2ad3da176a6/README.md) describes LLVM translation validation and its interprocedural limitation; [dudect at dc269651](https://github.com/oreparaz/dudect/blob/dc269651fb2567e46755cfb2a13d3875592968b5/README.md) describes statistical timing measurement. Neither was installed or benchmarked. They are complementary, not drop-in replacements for the full suite.

## Self-Hosting Notes

For evaluation, prefer disposable Apple Silicon environments without personal secrets, immutable input objects and explicit output paths. Start with deterministic verification; do not enable MCP Code Mode for untrusted authors on a credential-bearing workstation. Keep HTTP services loopback-only and use a trusted local frontend. Studio deployment requires cross-origin isolation for Wasm/SharedArrayBuffer. [S9][S11][S19]

Before production consideration: obtain a project license; close the Code Mode file-read boundary; enforce independent recheck and complete-scope CT audit; bind caches to verifier versions and validate outputs; add durable request tracking if needed; and reproduce hardware tests with explicit assumptions. No source code was extracted into this review.

---

## Evidence

All S-links pin the reviewed commit. Metadata links are mutable snapshots retrieved 2026-12-05 UTC.

[S1]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/README.md
[S2]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/pyproject.toml
[S3]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/verifier/recheck_obj.py#L873-L1180
[S4]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/verifier/smt_cert.py
[S5]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/SPEC_LIMITS.md
[S6]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/verifier/mem_lifter.py#L2280-L2387
[S7]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/anc_opt/optimizer.py#L752-L956
[S8]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/anc_opt/cc_wrapper.py#L75-L202
[S9]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/mlx_compiler/code_mode.py
[S10]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/mlx_compiler/mcp_server.py#L785-L1125
[S11]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/anc_opt/bridge_server.py
[S12]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/studio/src/engine/localBridge.ts
[S13]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/verifier/server.py
[S14]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/mlx_compiler/anc_cli.py#L123-L147
[S15]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/anc_opt/bridge_protocol.py
[S16]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/anc_opt/macho_rewriter.py#L255-L314
[S17]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/.github/workflows/ci.yml
[S18]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/tests/test_security_and_hardening.py
[S19]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/studio/README.md
[S20]: https://github.com/wrong-nebula/finiteloop/blob/acaf8fe5131dca1b6030a8e1fe533e57b8320342/studio/package.json
[M1]: https://api.github.com/repos/wrong-nebula/finiteloop
[M2]: https://github.com/wrong-nebula/finiteloop/releases/tag/v0.2.0

**Attribution:** wrong-nebula/finiteloop; no project-wide license specified. This document is independent analysis, not an endorsement or reproduced source distribution.
