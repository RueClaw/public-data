# Zword (sai2fast/zword)

**Repo:** https://github.com/sai2fast/zword
**License:** Apache-2.0 for project-owned code; preserve applicable notices and review third-party materials separately. [15–16]
**Reviewed:** 2026-12-20 (UTC)
**Revision:** 1d2f55fbc66bf86f6896452122d0f94e26955190, default-branch snapshot; commit dated 2026-12-16 UTC.
**Release checked:** v0.2.3, published 2026-12-16 00:38:07 UTC; annotated tag resolves to 41a9c7fbc4d738779546a662b7bb1fbc5971f9d8, not the reviewed HEAD. [17]
**Verification:** Static source/document/workflow review only. No installation, upstream tests, binary downloads, sample analysis, probes, or benchmark execution.
**Stack:** Rust 2024 / declared Rust 1.98 minimum; CLI, rmcp, Tokio/Axum, iced-x86, object, serde, wasmparser and architecture-specific decoders. [12]
**Scope:** README, manifest/lockfile presence, license/policy, architecture/semantics and benchmark documents, decompiler status handling, MCP HTTP guard/import resolver/worker dispatch, recovery test source and release workflow. Protection circumvention and cryptanalysis were excluded.

## Verdict

⚠️ **Interesting — evaluate as a local evidence-navigation tool, not a correctness oracle or multi-tenant service.** Its strongest design choices are explicit inference, byte-linked answers, durable analysis and a documented server-side trust boundary. Broad format support and favorable local measurements do not establish universal decompilation correctness, independent benchmark leadership, or safe shared hosting. [1–10]

## What it is and architecture

Zword is an agent-oriented binary-inspection/decompilation engine with a CLI and stdio or loopback HTTP MCP server. Artifact graphs identify container children; image loaders map bytes and addresses; discovery produces candidate functions; architecture frontends lift instructions into versioned IR; SSA and structuring passes produce C-like text. Content-addressed stored artifacts and resumable sweeps let later requests retrieve evidence instead of repeating all analysis. The optional desktop client is separate from engine archives. [1–2]

The declared host packages cover Linux, Windows and macOS on x86-64 and ARM64. Readers include ELF, PE/COFF, Mach-O and NE, managed/bytecode formats including CIL, DEX, JVM and Wasm, plus archives and firmware containers. ISA breadth includes x86 variants, ARM variants, RISC-V, PowerPC, MIPS and smaller frontends; Motorola 68000 is explicitly a first milestone. This is a support inventory, not evidence of equivalent semantic coverage on every architecture or input. [1,17]

## Correctness: complete is not proven equivalent

The architecture defines whole-artifact completeness relative to functions discovered under a profile, not every instruction that might execute. Unexplored ranges and uncertain boundaries still matter. The decompiler explicitly marks partial source IR, partial SSA and unsupported schemas; useful text can therefore be partial. A zero-failure sweep is not automatically an all-complete sweep, and even complete output is not a proof of behavioral equivalence. [2,4]

The semantics document states assumptions, inferred types and fixed-width operations, and describes test-time structure checking that production decompilation does not run. It also documents a corrected indexed-frame aliasing case that previously produced wrong output marked complete. That candor is valuable regression evidence, but illustrates why callers must keep provenance and assumptions rather than promote readable C into ground truth. [3]

**Illustrative permitted workflow:** inspect an owned PE executable, resolve an ordinary function, request decompilation, then correlate a load or call with its instruction/byte evidence. If an unresolved effect makes the result partial, retain the partial status and inspect that evidence; do not infer that an omitted effect is absent. This is a design trace, not an executed test. [1–4]

## Benchmark comparison and sampling

| Evidence | Published result / design | What it does not establish |
|---|---|---|
| Local DecBench C-only | Union 95/250 sample; 20,148/34,260 unoptimized; 14,307/35,173 optimized | Not an official leaderboard entry; Union means perfect on at least one metric, not all three |
| Metric split | Sample Type 17/236 and Byte 7/158, versus GED 87/246 | Union cannot be read as the percentage of semantically verified functions |
| Readability scorecard | 20 hash-ranked functions per each of five binaries plus task functions; 105 selected, one Ghidra timeout unscored | Lexical composite and frozen Ghidra 12.2 reference are not a blind human study or universal quality ranking |
| Replay and sweeps | README reports 311 passing recompiled functions and fast five-binary sweeps | Passing subset does not validate every discovered function, architecture or concurrent workload |

These are author-reported measurements, not rerun results. The December 14 correction reduced previously overstated 0.2.2 scores by aligning scorer revisions; sidecar-assisted scores are correctly separated from C-only comparisons. Among six traditional tools Zword leads the reported Union columns, while other tools lead some Type/Byte columns and some AI entries score higher. The scorecard also documents pinned inputs/reference files outside the repository and opt-in executed replay, so a public checkout alone is not the complete reproduction environment. The README's broad CPU/cost claims should be treated as workload-specific measurements, not a deployment budget. [1,5–6]

**Alternative fit:** retain Ghidra or an existing analyst workflow as a cross-check when semantic confidence matters; use Zword for structured agent navigation and stored evidence if that interface is the gap. Its own Ghidra/IDA import/export integration supports complementary use. This is a workflow recommendation, not a new comparative benchmark. [1,5–6]

## MCP boundaries, privacy and recovery

- **Authorization is local and coarse.** The HTTP guard checks Host, Origin, fetch-site and bearer authorization. The documented listener is loopback-only. One token/store is one trust domain, not one tenant: clients can read or change shared annotations and data, and author labels are not authenticated identities. [7–8]
- **Paths are operator-granted.** MCP requires configured import roots for path access and excludes its own store/state; the resolver uses handle-relative path walking. Keep roots dedicated to shareable samples: all clients can search them, and the policy warns that hard links are followed. CLI/shell access is not confined by MCP roots. [7,9]
- **Local attachment is another access path.** Writable stdio servers normally register same-user attachment; attached clients inherit roots and tools. Disable local-session attachment where that sharing is inappropriate. This matters even for a same-user sandbox with read-only filesystem visibility. [7]
- **Workers contain failures, not authority.** Byte-reading calls normally run in workers, while debugger and listing/discovery calls stay in the supervisor. Index preparation and identical in-flight reads are coalesced. Worker memory/CPU/deadline limits and crash replacement are documented; Linux hard memory containment depends on cgroup availability, and macOS uses sampled soft bounds. Workers retain the user's filesystem access and are explicitly not sandboxes. [7,10]
- **Recovery has limits.** Worker death fails its active call, stops its background jobs and can trigger temporary quarantine; durable sweeps can resume from the store. Test source exercises two clients and worker failures, but we did not run it. Use separate stores for separate trust domains and independently qualify crash/restart/concurrent-load behavior. [7,10–11]
- **Privacy includes the agent.** The dependency policy disallows an outbound HTTP client stack, but that is not a network audit. Files, names and pseudocode returned to an attached agent may enter that agent provider's context. Untrusted-text labels do not prevent prompt injection. Leave execution-capable debugger and file-writing extensions disabled for ordinary inspection, and isolate untrusted inputs from credentials. [7,13]

A documentation discrepancy deserves care: the main security discussion describes exact operator-selected debugger profiles, while a later section still describes an older command-environment mechanism with client-selected arguments. This review did not investigate those execution paths; do not treat the prose as proof that enabling a debugger is narrowly safe. [7]

## Dependencies, license and distribution

The manifest commits a broad parser/server dependency surface and a lockfile; first-party unsafe code is denied by default with explicit exceptions, including path/store and OS-limit boundaries. That is a review aid, not a proof that all parsing or dependencies are memory-safe. The cargo-deny policy restricts registries/licenses and fails specified advisory classes; release workflow source includes dependency gates, checksum manifests and provenance attestation steps. No CI execution or attestation bundle was independently verified here. [7,12–14]

The latest release metadata lists 31 assets, including platform archives and a separate Windows desktop preview. We inspected metadata only. Published policy acknowledges unsigned platform distributions and non-bit-reproducible profile-guided builds. Source provenance documentation separately leaves some fixture reproduction and distribution questions open; Apache-2.0 must not be assumed to relicense third-party fixtures, prototype data or benchmark inputs. Review applicable notices before redistributing a fork or packaged corpus. [7,15–17]

## Verification and adoption limits

Anonymous source and release access were verified. GitHub API snapshot: 3,798 stars, 459 forks, 26 open issues/PRs combined; last push 2026-12-16. These are transient metadata, not quality evidence. No new security vulnerability is asserted. This was a bounded static review, not a full code audit, cross-platform qualification, rights clearance, reproducibility study or verification of benchmark receipts. Protection-related functionality was left outside scope; no cryptographic weakness, protected-content access or bypass method was investigated.

For an authorized evaluation, require correctness checks on your own ordinary fixtures, preserve complete/partial/failed counts and unexplored ranges, verify the exact release provenance, and qualify recovery on the intended host before relying on it. Keep the server private and separate trust domains. [2,7,14]

## Sources

1. [README and support matrix](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/README.md)
2. [Architecture](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/docs/architecture.md)
3. [Pseudocode semantics](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/docs/pseudocode-semantics.md)
4. [Decompiler status propagation](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/src/decompile.rs)
5. [DecBench method and denominators](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/benchmarks/results/decbench-0.2.3/README.md)
6. [Scorecard sampling and replay](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/benchmarks/scorecard/README.md)
7. [Security and trust model](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/SECURITY.md)
8. [HTTP request guard](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/src/bin/zword_mcp/security.rs)
9. [Import path resolver](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/src/store/import_paths.rs)
10. [Worker dispatch and coalescing](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/src/bin/zword_mcp/isolation.rs)
11. [Worker recovery test source](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/tests/worker_isolation.rs)
12. [Manifest](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/Cargo.toml)
13. [Dependency policy](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/deny.toml)
14. [Release workflow](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/.github/workflows/release.yml)
15. [Distribution provenance caveats](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/docs/release-artifact-provenance.md)
16. [Apache license](https://github.com/sai2fast/zword/blob/1d2f55fbc66bf86f6896452122d0f94e26955190/LICENSE)
17. [v0.2.3 release](https://github.com/sai2fast/zword/releases/tag/v0.2.3); [release API](https://api.github.com/repos/sai2fast/zword/releases/latest); [repository metadata](https://api.github.com/repos/sai2fast/zword); [annotated tag object](https://api.github.com/repos/sai2fast/zword/git/tags/9317a17513e0945fcf09dce7ee7e3b18c4bb5a8f).

**Attribution:** sai2fast/zword contributors; Apache-2.0 project code. Independent review; no upstream endorsement.
