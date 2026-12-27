# Jolt (isthisben/jolt)

**Repo:** [Ben Bykovski’s Jolt](https://github.com/isthisben/jolt)<br>
**License:** [MIT](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/LICENSE) · retain copyright and permission notices in copies or substantial portions.<br>
**Reviewed:** 2026-12-27 UTC<br>
**Revision:** [v0.3.0](https://github.com/isthisben/jolt/releases/tag/v0.3.0) · ea44825e3f37b68f1b93fc108af6e8478f0ea55e · released 2026-12-26. Scope: compiler, seed and build drivers, bootstrap, language and architecture docs, selected tests and M5 Pro benchmarks.<br>
**Verification:** Static review and independent arithmetic on published samples. No installation, builds, tests, demos or benchmarks run.<br>
**Stack:** Jolt, C11 seed, Darwin ARM64, Mach-O, Python tooling.<br>
**What it is:** A single-file language and native compiler for Apple Silicon developers who want short rebuilds or a readable route from typed expressions to an executable.

## Verdict

📚 **Study the compiler; measure the whole edit loop before adopting it.** In the first recorded raycaster edit the build took 0.692 ms. The new process reported a frame at 234.790 ms. Even eliminating compilation entirely would barely change that wait. The interesting design choice is how Jolt keeps the previous window alive during it.

## What it is

Jolt accepts one UTF-8 source file with functions, structs, arrays, pointers and foreign declarations. It trades cross-platform reach for direct control of the output. The [release target](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/README.md#L49-L59) is Apple Silicon on macOS 12 or later; the author describes the binary as ad hoc signed and not notarized.

## Stack and architecture

| Layer | Mechanism | Consequence |
|---|---|---|
| [Front end](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L1267-L1293) | Read declarations before checking every non-external body. | Forward calls work. Even an unused helper can block a build if a result path falls through. The entry point is exempt. |
| [Local allocation](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L2169-L2220) | Rank eligible scalar locals by use count, with special priority for a tail accumulator. Leaf functions get extra volatile registers. | Adding a call removes that extra pool. Pinned or unallocated locals get frame locations rather than competing for registers. |
| [Darwin calling convention](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/docs/architecture.md#L66-L82) | Separate eight-register integer and floating-point banks. Up to four homogeneous doubles can travel together; larger non-homogeneous aggregates pass indirectly. | Eight integer arguments need not displace a named double. Unnamed C variadic arguments instead go on the stack with integer promotions. |
| [Output](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L2790-L2804) | Lex, parse, emit ARM64, lay out Mach-O and [rename the finished file](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L2731-L2762). | No external assembler or linker on the normal build path. This says nothing about the tools needed to produce the compiler itself. |

The [call checker](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L870-L905) enforces the declared parameter types and arity. It cannot tell whether a programmer’s declaration matches the actual library. The [language contract](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/docs/language.md#L81-L85) rejects literal out-of-range array indices but leaves computed indices and pointer lifetimes to the programmer. Use trusted source: run and watch start native programs with the caller’s environment, not an isolated interpreter.

## Key features

### What survives a failed edit?

The [watch loop](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L3014-L3048) tracks both file and directory changes, including editor saves that replace the file. Suppose A is ready. A call with an extra argument to a fixed-arity function fails checking, so no replacement starts. Correct it and the watcher spawns B. If spawning fails or B exits before readiness while A survives, the [handoff code](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/selfhost/jolt.jt#L2956-L3012) restores A as current.

A readiness byte retires A. If B stays alive without signaling, the two-second deadline from build start also retires A. This is bounded overlap, not guaranteed rollback. The [probe](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/tests/vault.py#L61-L104) checks process turnover and window geometry, not preservation of heap objects. Persist application state separately or choose in-process reload when identity matters.

### What self-hosting establishes

The [Makefile](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/Makefile) builds the C seed with a host compiler. [Python bootstrap tooling](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/scripts/bootstrap.py) feeds the same Jolt source through seed → stage 1 → stage 2 → stage 3 with an empty search path for the builds, then compares the final two files byte for byte. [Packaging](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/scripts/package.py#L34-L45) takes stage 2. A fixed point supports repeatability for that input, not semantic correctness: the same lowering mistake can reproduce itself.

The bootstrap checks for libSystem alone on the compiler. That constraint does not carry over to applications: [foreign declarations](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/docs/language.md#L145-L156) can require Objective-C, frameworks or other dynamic libraries resolved at launch. The benchmark runner and source bootstrap are distinct from ordinary compilation.

## Comparison: which clock?

Medians recalculated from the author’s Apple M5 Pro samples on macOS 26.5.2. Times rounded to milliseconds with three decimal places.

| Workload | Trials | Median | Measurement boundary |
|---|---:|---:|---|
| [Stage 2 rebuilding itself](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/bench/results/m5-pro-selfhost.json) | 21 | 3.409 ms | CLI wall time, warm OS caches, comparison afterward |
| [Fresh raycaster build](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/bench/results/m5-pro-vault.json) | 11 | 2.514 ms | CLI including startup; internal median 0.577 ms |
| [Raycaster theme edits](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/bench/results/m5-pro-vault.json) | 11 | 0.683 / 0.843 / 227.901 ms | Build complete / spawn returned / first-frame signal, each from build start |

Do not add those watch medians or subtract the fresh CLI result. [The harness](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/tests/vault.py#L65-L87) separately times save to launch log. The signal ranged from 217.696 to 301.792 ms; it is not display scanout. For the first edit, 234.790 − 0.890 = **233.900 ms after spawn**. The data do not isolate the cost of each startup component.

The [compute samples](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/bench/results/m5-pro.json) tell a different story. Across 11 trials each, Jolt built in 2.284 ms versus Clang’s 47.866 ms, yet their timed runs took 165.710 and 161.275 ms respectively. [The method](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/bench/README.md#L74-L89) rotates order and uses fresh project directories with warm OS caches. Go rebuilds its standard library; Swift/Clang module and Blood project caches start fresh. A correctness run precedes timed execution. These are neither typical incremental builds nor proof of a runtime advantage. For a multi-target C project, keep Clang as the baseline and compare representative warm edits.

## Maturity and first experiment

[Three releases](https://github.com/isthisben/jolt/releases) landed on December 26. At review the public repository showed 68 stars, one fork, a December 26 last push and zero open issues. That short history matters more than the counts. The tree has no GitHub Actions workflow and the [public runs endpoint](https://api.github.com/repos/isthisben/jolt/actions/runs) returned zero runs. The [seed suite](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/tests/run.py), [self-hosted checks](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/tests/selfhost.py) and [typed expression oracle](https://github.com/isthisben/jolt/blob/ea44825e3f37b68f1b93fc108af6e8478f0ea55e/tests/differential.py) are useful test designs, not observed passes.

Start with the first save in the raycaster data. Budget 16.7 ms for a 60 Hz frame and mark which events meet it: build and launch do, readiness does not. For an adoption trial, repeat that split on the intended Mac and application before spending time on compiler optimization.

**Attribution:** Ben Bykovski · [isthisben/jolt](https://github.com/isthisben/jolt) · MIT. [Interactive timing guide source](jolt.html).
