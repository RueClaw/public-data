# bpython (jgarzik/bpython)

**Repo:** [Jeff Garzik’s Python interpreter](https://github.com/jgarzik/bpython), not the unrelated bpython REPL\
**License:** [MIT](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/LICENSE) for the project; retain copyright and permission notices. Review CPython and library terms separately before redistributing a bundle.\
**Reviewed:** 2026-12-27 UTC\
**Revision:** [b407bf244924a1b77218bb18d25f3f8984133cd9](https://github.com/jgarzik/bpython/commit/b407bf244924a1b77218bb18d25f3f8984133cd9), committed 2026-12-27. Scope: CLI, compiler driver, selected VM, object, thread and GC paths, manifest, CI, test and timing tools.\
**Verification:** Static source review and independent arithmetic only. No build, upstream tests, benchmarks or runtime checks.\
**Stack:** Blood 0.0.25, C11 shims, Python 3.12 library sources and test tooling.\
**What it is:** A port of apython for people exploring parallel Python execution without a global interpreter lock.

## Verdict

📚 **Study the interpreter; keep CPython for extension-dependent applications.** The most instructive part is how bpython changes the cost of managing shared objects when workers appear. Its strongest threaded timing measures independent work, and even perfect source compilation would not supply the missing extension interface.

## What it runs

A script containing `import ctypes` illustrates three separate questions: can the compiler accept the statement, can the VM execute the resulting code, and can the importer supply that module? Success at the first two does not answer the third. The [non-goals](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/README.md#L97-L101) explicitly exclude ctypes, the CPython C API and arbitrary CPython native extensions.

| Layer | Path through the implementation |
|---|---|
| Source | The [CLI](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/main.blood#L561-L700) can reuse a current cache or call the [Blood compiler](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/comp/driver.blood) on source bytes. |
| Bytecode | The [.pyc loader](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/vm/marshal.blood#L500-L512) checks a 3.12 header (magic 3531) and expects a code object. A different minor version’s cache is not a portable distribution format. |
| Execution | The [evaluation loop](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/vm/eval.blood) switches Python frames for Python calls rather than recursing through native calls. |
| Imports | The [vendor tool](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/vendor_stdlib.py) targets CPython v3.12.12 Lib. Pure Python files still depend on native modules and host libraries. |

The [manifest](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/package.blood) exposes filesystem, environment, process and network capabilities. Treat scripts as trusted local programs, not sandboxed input. The [FFI inventory](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/README.md#L6-L11) includes linked SQLite, OpenSSL and compression libraries, with optional database and line-editing libraries loaded at runtime. These specific bindings do not make an arbitrary compiled wheel usable. Check actual imports on the target Linux image.

## Architecture: who owns the update?

Each [OS worker](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/modules/thread_mod.blood) owns [thread state](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/core/thread.blood) but shares heap objects. [Reference increments](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/core/object.blood#L87-L96) switch from load/store to atomic addition in threaded mode. [List operations](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/pyo/listobj.blood) use object locks. The [cycle collector](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/vm/gcmod.blood) still coordinates pauses via [safepoints](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/src/core/sync.blood#L216) in the [three-generation design](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/DESIGN.md#L135-L149). Parallel bytecode does not imply pause-free execution.

If A and B each read zero from the same slot, both may then store one. Even perfectly serialized stores lose an increment. Use one shared lock around the read and write together, or reduce independent partial sums after joining. The [offline guide](bpython.html) traces both schedules.

## What the tests count

- **Compilation:** The [probe](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/check_stdlib_compile.py) walks non-test files and calls compile, not exec. The [reported](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/README.md#L51-L58) 755/755 files and 451 Blood unit tests are different populations.
- **Agreement:** [difftest](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/difftest.py) compares stdout and exit status, not stderr equality. It excludes unusable references such as traceback failures. Its default path precompiles with CPython; [CI](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/.github/workflows/ci.yml#L126-L140) separately selects six no-cache smoke cases. I counted 1,320 lines in the [passing baseline](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tests/passing.txt). A previously listed failure triggers a regression; the reported 1,320/1,408 leaves 88 nonpasses even with zero regressions.
- **Library behavior:** The [curated runner](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/run_cpython_tests.py#L339-L401) derives passes by subtracting failures, errors and skips from tests run. It does not separately subtract expected failures. Suite OK follows exit status, so it can include skips. Treat 22,670 as the project’s count, not independently verified assertions. The [roadmap](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/doc/roadmap.md#L7-L24) identifies test_sqlite3 and test_ssl as the two exceptions among 313 suites. The [workflow](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/.github/workflows/ci.yml) targets Ubuntu x86-64 and ARM64; it does not gate on that entire curated report.

## Comparison: faster than what?

The [published table](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/README.md#L43-L78) uses Linux x86-64 and CPython 3.12.3. The [harness](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/bench.py#L148-L172) warms both executables, then times whole processes in fixed bpython-first pairs. Seven-run medians include startup. I found summary timings, not individual samples in the reviewed evidence.

- Recomputing the geometric mean of the seven serial compute ratios from displayed milliseconds gives **1.009×**. The [script](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/bench.py#L226-L242) rounds ratios first. Either way, roughly 1.01× masks recursion at 0.72× and an integer loop at 1.42×.
- [Four workers](https://github.com/jgarzik/bpython/blob/b407bf244924a1b77218bb18d25f3f8984133cd9/tools/bench.py#L45-L58) each sum 300,000 masked integers locally and write separate slots. Both interpreters run the same script with an asserted total of 4,200,000. **32.46 / 22.01 = 1.4748×**, close to the reported 1.48×; rounded times cannot establish the last digit. This compares runtimes against GIL-enabled CPython, not four workers against one in bpython.

For a pilot, hold 1.2 million iterations constant, compare one versus four workers in each runtime, verify totals and record both cold and steady-state times. Include [free-threaded CPython](https://docs.python.org/3/howto/free-threading-python.html) if dependencies allow, checking GIL state after imports because extensions can re-enable it. No result here establishes a lead against that alternative.

**Maturity:** At review, [GitHub](https://api.github.com/repos/jgarzik/bpython) showed a December 27 push, two stars, zero forks and zero open issues; [no GitHub releases](https://github.com/jgarzik/bpython/releases) were listed. The manifest’s 0.1.0 is a version declaration, not release evidence.

**Attribution:** Jeff Garzik, jgarzik/bpython, MIT.
