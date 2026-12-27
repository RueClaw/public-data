# BloodDB (0xkernveil/BloodDB)

**Repo:** [0xkernveil/BloodDB](https://github.com/0xkernveil/BloodDB) · [Interactive guide source](blooddb.html)<br>
**License:** [MIT](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/LICENSE) — retain copyright and permission notices in copies or substantial portions.<br>
**Reviewed:** 2026-12-27 UTC · [v0.7.0](https://github.com/0xkernveil/BloodDB/releases/tag/v0.7.0), released the same day<br>
**Revision:** [809feab239cf4e5713c80909504f40f3a844f316](https://github.com/0xkernveil/BloodDB/tree/809feab239cf4e5713c80909504f40f3a844f316) · native format 2, selected bindings, MCP, documentation, benchmarks, tests and CI<br>
**Verification:** Static source review and arithmetic checks only. No upstream build, tests, benchmark rerun, model calls, live tools or crash experiments.<br>
**Stack:** Blood 0.0.23, native CLI and C ABI, Python, Node and WebAssembly.<br>
**What it is:** An experimental embedded database for reviewing changes to documents, supplied vectors and directed edges in one versioned file.

## Verdict

⚠️ **Interesting for reproducible local experiments, not the only copy of important state.** Its strongest feature is the ability to ask which edit displaced a search result and then inspect both histories before accepting a fix. A successful merge proves neither that the embedding describes the merged document nor that a snapshot could survive loss of the file.

## What it is good at

Suppose a search for winter clothing should return a guide. Pin a snapshot, fork a draft and change its title from Rain to Snow. On main, change the owner from Jo to Bo. These are independent editorial decisions, but they touch the **same key**.

1. [Review](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/review.blood#L106-L119) can report both a default conflict and a stale embedding: main has a live vector and the draft never rewrote it relative to the base. A conflict takes precedence in the verdict. Even a rewrite says nothing about the model or input text.
2. [Preview](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/merge.blood#L113-L181) with the intended options. Default merge conflicts; opt-in `--json-fields` combines these top-level properties. Put them under one nested object and both sides edited the same unit. Arrays and number spellings also matter. Unresolved conflicts abort the entire merge; explicit ours/theirs choices can discard edits.
3. If only title feeds the model, update the draft document and vector together with `batch --atomic`. If owner matters too, prepare the final combined content first. Repeat review and preview after changes. Apply with **both** `--if-head` (ours) and `--if-source` (theirs). A dry run reserves nothing; if either moved, inspect again rather than blindly refreshing numbers. The [guard tests](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/tests/test_merge.py) exercise that distinction.

The [branch contract](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/branches.md) distinguishes full two-parent merges from filtered first-parent copies. Selecting one logical ID can include its vector and edges touching either endpoint, without copying the other document. Check the actual selected changes. A review prefix warning is not access control.

## Architecture and operations

| Boundary | Practical consequence |
|---|---|
| [CLI entry](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/package.blood) and [file locks](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/files.blood#L31-L58) | Cooperating local readers share locks; writers need exclusive access. Immediate contention failure by default, optional bounded wait. Name the branch per call: switching the active branch affects other clients. |
| [Native publication](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/transaction.blood#L241-L261) | Header, rows, copy-on-write pages and seal precede a requested Stable sync, then the alternate root slot and a second Stable sync. The writer is marked unusable until successful advance. One atomic batch publishes one group; ordinary batch can leave earlier successes and import can span groups. |
| [Recovery](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/durability.md) and [fallback](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/recovery2.blood#L37-L73) | A failed reply can hide a committed group. Reopen and inspect history before retrying. Normal open is not full replay. Preserve the original, recover to new output and verify; a sealed unacknowledged group may survive. Explicit older-slot fallback can discard published commits. |
| [Compaction](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/compact.blood#L51-L83) and [retention](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/branches.md#compaction-and-retention) | Full repacking preserves named views but changes file and commit identity. Trimming with other branches or snapshots pinned fails. The revision window keeps older per-key anchors, including tombstones. Neither pruning nor dropping a name securely erases old files. |

**Keep buffered experiments in a separate file.** Skipping both barriers can let a root reach storage before its children. The project warns that a power cut can make even previous durable work unreadable. A snapshot inside that file is not a backup. These are requested filesystem semantics, not a guarantee about hardware.

### Search: two different correctness questions

[Exact cosine](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/vector.blood) reads every matching candidate, skips and counts incompatible dimensions, and keeps a bounded top-K heap. Scoring scales with candidate count times dimension; metadata and reads still cost memory and I/O. [Floating-point reductions](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/memory.md) can affect close scores; equal dimensions do not establish model compatibility. Namespace by model and coordinate deletions: a vector can outlive its document.

[Hybrid search and eval](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/query-engine.md#retrieval-regression) combine BM25 and cosine ranks for hybrid queries and compare views using caller-labeled binary relevance, recall, reciprocal rank and NDCG. Use representative queries and inspect individual regressions. Agreement with a numeric reference on synthetic vectors cannot establish relevance.

### What the headline numbers measure

The [README](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/README.md) mixes generations. The [v0.4.1 report](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/benchmarks/results/v041.md) describes synthetic Apple M4 runs, not v0.7.0 performance.

- [Large-file get](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/benchmarks/results/v041-storage.json): 321.697292 / 2.008792 ≈ **160×** p95 speedup over v0.1. Fresh CLI processes, warm file cache, five legacy samples versus 31 newer ones. The legacy reader replayed history; the new one checked selected paths. Full verification separately took about 1.60 s. The legacy file was 1,000 MiB, not exactly 1 GiB; the first snapshot added 4,548 bytes (4.44 KiB).
- [100k edits](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/benchmarks/results/v041-history.json): 875.82 ms for ten durable 10k groups versus [427 ms](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/benchmarks/results/native_summary.md) for C SQLite JSONB with sync OFF, about **2.05× longer**. The 248k rows/s figure belongs to buffered v0.1. Different sync policies, grouping and process costs preclude a durability-matched ranking.
- [Vector search](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/benchmarks/results/v041-memory.json): 14.08 ms p95 for 31 warm CLI launches over 10k × 768, versus 1.61 ms for isolated math. Three queries matched Python’s top ten in the report. Neither timing includes embedding generation.

## Integration and comparison

[Native C and Python](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/docs/embedding.md) support reusable sessions with per-call locking. The [Node package](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/bindings/node/package.json) is checkout-local: CLI subprocess for native files or an in-process WASM image. [Studio](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/bindings/wasm/volume.mjs) works on a memory copy: download changes before closing. The adapter limits images to 64 MiB, offers no cross-instance locking or disk sync, and leaves multi-file operations such as compact and repair to native tools.

[Python MCP](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/mcp/README.md#scope-and-limits) uses local stdio, not a browser HTTP service. Its [defaults](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/mcp/blooddb_mcp.py#L312-L318) allow eligible database names in the launch directory, with automatic native/CLI selection. Pin one file with `--db` in a trusted private directory, require approval for writes and keep secrets out of plaintext history and tool logs. Filename checks and request limits do not separate users. Use separate files and OS permissions for separate trust domains.

Prefer SQLite with explicit history tables for ordinary relational queries, or an indexed vector engine when exhaustive scans exceed the latency budget. Choose BloodDB when testing several histories of related data is the point.

## Evidence limits

GitHub reported 125 stars, eight forks and zero open issues at review, with a push on December 27 after the December 24 v0.6.0 release. More useful: the [CI run at this commit](https://github.com/0xkernveil/BloodDB/actions/runs/52109941287) reported success. Its [workflow](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/.github/workflows/ci.yml) invokes [test-all](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/Makefile) across macOS and Linux plus Linux sanitizer runs. The inventory includes [simulated publication faults](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/src/publication_tests.blood), [buffered process termination and slot fallback](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/tests/test_v2.py) and [selective merge cases](https://github.com/0xkernveil/BloodDB/blob/809feab239cf4e5713c80909504f40f3a844f316/tests/test_analysis.py). That is upstream evidence, not independent execution or physical power-loss validation.

**Attribution:** 0xkernveil / BloodDB · MIT.
