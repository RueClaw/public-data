# kjq (kovalang-org/kjq)

**Repo:** [kovalang-org/kjq](https://github.com/kovalang-org/kjq) · [Interactive guide source](kjq.html)<br>
**License:** [MIT](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/LICENSE) — retain copyright and permission text; ship [NOTICES](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/NOTICES) with binaries and libraries.<br>
**Reviewed:** 2026-12-27 UTC · [v0.2.0](https://github.com/kovalang-org/kjq/releases/tag/v0.2.0) published the same day<br>
**Revision:** `b1b6c7a372fe1db983377f1563d92520aab245d1` — repository root, selected CLI, query, evaluator, value, C ABI, test and CI paths.<br>
**Verification:** Static source review and independent arithmetic on published data. No upstream build, executable, tests, library calls or benchmark runs.<br>
**Stack:** [Kova 0.3.0](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/kova-version), native CLI and separate C ABI.<br>
**What it is:** A jq-language implementation for processing JSON in a shell or reusing a compiled filter inside an application.

## Verdict

⚠️ **Interesting — pilot it on trusted records; keep jq as the reference for scripts.** The clearest advantage for an integrator is being able to stop at the first useful result. That requires choosing the callback API. The performance headline survives a stricter scoring check, but the recorded build predates the release and the compatibility score omits behavior that shell scripts can depend on.

## What it is

kjq follows Blood’s bjq design and draws on jq’s tests, definitions and behavior, as credited in its license. It implements the filter language in Kova rather than linking libjq. A host that already uses libjq would need an adapter: kjq accepts text, keeps state on an opaque handle and hands back serialized results.

## Stack and architecture

| Layer | What the source shows |
|---|---|
| [Parser](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/query/parser.kova) | Recursive descent with loops for chains; bracketed expressions and definitions still nest. |
| [Machine](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/eval/machine.kova) | A result-count pass distinguishes nodes with at most one result. `one` loops over tail steps. For generators, `run` passes each value to `emit`, then continues. |
| [Continuation](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/eval/rest.kova) | The pending steps live in indexed data. A pipe can feed its right side for each left-side result without first creating a list of all results. |
| [Storage](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/value/heap.kova) | Arrays and objects use runs of cells. The evaluator tracks retained values across temporary work; releasing a mark is not a promise that process RSS falls. |
| [Distribution](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/c/README.md) | Generated header, static and shared libraries. The Linux shared library requires glibc 2.34+. Notices distinguish command-only runtime code from shared dependencies such as mimalloc and Go-derived regex code. |

## Key features: three different meanings of streaming

**Reading.** The [reader](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/value/reader.kova) can span chunks, with a token buffer distinct from the parsed value. The [command loop](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/cmd/kjq/command.kova#L180-L216) releases work after each top-level input. A file of small records can benefit; one giant array is still one parsed value. Slurp collects inputs, and [stream mode](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/cmd/kjq/command.kova#L69-L76) changes what the filter receives to events. Neither is a transparent memory fix for an existing array filter.

**Supplying input.** [kjq_input](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/c_api/c_api.kova#L128-L140) replaces pending input and copies the supplied bytes via [Inputs.over](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/eval/input.kova#L33-L35) and Reader.over. Parsing is deferred, copying is not. Text of 4 GiB or more is rejected. Feed bounded complete records when the filter does not need to read across them.

**Delivering results.** Consider `[4,7,8] [12,14]` and `.[] | select(. % 2 == 0)`. The first [kjq_next](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/c_api/c_api.kova#L150-L180) returns the byte length of 4 only after both 4 and 8 have been serialized. The [emitter](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/c_api/c_api.kova#L335-L397) records end offsets in a shared buffer. With kjq_run, returning a positive number at 4 discards 8; a subsequent run can start at 12. Wrap both arrays in one outer array and use `.[][]` instead: stopping at 4 now discards all three later matches. These are source-derived predictions, not measured traces.

### Embedding contract

- [Create and reuse](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/c_api/c_api.kova#L67-L140) one handle per concurrent worker. Check for unsupported options, bind variables before compilation, check each status and free the handle once. Successful recompilation drops input; failed compilation preserves the previous program and input. Never run on a failed replacement expecting the new policy.
- [kjq_text](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/src/c_api/c_api.kova#L210-L220) reports the full length even on a short copy. Neither this copy nor callback text includes a trailing NUL. Copy borrowed callback bytes before returning; do not reenter the handle or unwind across the callback.
- Distinguish end (−1) from errors. A raised filter error can be followed by another input; malformed JSON and halt errors end iteration. Read the message before advancing. Callback status carries errors; kjq_run’s return indicates completion or the callback’s stop code, not shell success.
- The [stack policy](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/c/README.md) can move execution, including callbacks, to another thread while the caller waits. Compilation also takes that route above 32 filter bytes. Up to 64 additional 8 MiB stacks per chain are documented, not guaranteed available. Avoid thread-affine callback assumptions.

## Comparison with jq

The [879/879 result](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/README.md#L174-L191) is for **kjq 0.1.1**, measured December 25 against jq 1.8.2. [Values mode](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/tools/conformance) decodes numbers as floats, compares typed values and accepts refusal of rejected filters. It forgives differences in formatting, messages and exit status and excludes shell tests. The stricter default checks those dimensions against jq and tracks expected failures: [shtest](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/tools/known-failures) remains listed; upstream reports utf8test passes.

- **Selection:** on `{"id":7,"amount":1e-400}`, expect `select(.amount == 0) | .id` to emit 7 in kjq but nothing in jq. [Underflow changes equality](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/PORTING.md), not just printing.
- **Patterns and dates:** the linear-time engine admits trailing lookahead but not general lookaround or backreferences. Date parsing lacks fields such as ISO week %V. The command can use local zones; the library uses UTC. Depth limits, malformed-line recovery and some math results also differ. See the [porting notes](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/PORTING.md).
- **Shell contracts:** test exact bytes, stderr and status separately. The CLI implements `-e` logic for false/null and absent results; the C default is compact JSON, and plain halt ends input without returning a shell status.

## What the speed claim measures

I recomputed the geometric mean of per-case jq / kjq median **wall_seconds** from the [published samples](https://github.com/kovalang-org/kova/blob/78de608bc9120b4d82f1531c232bbee7b3609cf4/bench/results/build-vs-run/kjq.json.gz), using the [scoring rule](https://github.com/kovalang-org/kova/blob/78de608bc9120b4d82f1531c232bbee7b3609cf4/bench/build_vs_run/measure.py#L113-L143). These are the authors’ three repeats on one Ryzen 5 8600G, not independent performance measurements.

| Selection | Ratio | Interpretation |
|---|---:|---|
| All 38 | 7.442× | Matches the headline. A wrong answer costs at least the slowest correct time. |
| 37 where both jq and kjq passed | 7.211× | Removes jq’s failed defs case entirely. |
| 31 where all five passed | 7.187× | The advantage survives removing every disputed case. |
| Eight zq/Blood file queries | 6.278× | On this subset bjq / kjq is 0.748×: bjq took less time overall. |

For defs, jq’s incorrect 9.39 ms becomes 414.10 ms, versus kjq’s 17.34 ms. The score therefore depends partly on competitors. The other 30 workloads outside the file subset come from jaq; even the empty case totals 512 invocations per repeat. These numbers include process startup, not just evaluation. bjq and gojq each hit the 120-second CPU cap on reduce. The [published table](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/README.md#L101-L170) also shows jq winning pyramid.

**Revision matters.** The README labels the comparison 0.2.0, but the [machine record](https://github.com/kovalang-org/kova/blob/78de608bc9120b4d82f1531c232bbee7b3609cf4/bench/results/build-vs-run/machine.json) pins jq 1.8.2 and kjq [c1f2f185, manifest 0.1.1](https://github.com/kovalang-org/kjq/blob/c1f2f1859c15979fc8193bcdf9fef9bfb0025665/kova.toml). The [delta to the tag](https://github.com/kovalang-org/kjq/compare/c1f2f1859c15979fc8193bcdf9fef9bfb0025665...b1b6c7a372fe1db983377f1563d92520aab245d1) includes C API and evaluator output changes. The samples substantiate the recorded command build, not the exact release or embedded performance.

The [build comparison](https://github.com/kovalang-org/kova/blob/78de608bc9120b4d82f1531c232bbee7b3609cf4/bench/build_vs_run/README.md) allows four CPUs versus one for runs. Clean release builds took roughly 0.185 s vs 12.2 s for jq, excluding jq configure. The 146 vs 96 MB numbers are largest-process **build** peaks, not filter memory. Measure peak RSS and first-result latency on the intended workload.

## Operational notes

The [embedded interface](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/c/README.md) rejects imports, starts with an empty environment unless supplied, suppresses diagnostic output from filters and still exposes time. Those limits do not sandbox computation. A callback cannot interrupt work that never emits. Use a separate process with time and memory limits for untrusted filters. The CLI has different file and environment access.

[CI](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/.github/workflows/ci.yml) covers Linux x86 and Arm plus Apple Silicon, development and release tests and a [C harness](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/c/test/run) covering C11, C++, Python and sanitizers. [Project checks](https://github.com/kovalang-org/kjq/blob/b1b6c7a372fe1db983377f1563d92520aab245d1/.github/project) include conformance and a C comparison. GitHub reports [CI success](https://github.com/kovalang-org/kjq/actions/runs/52114441220) but a [failed tag workflow](https://github.com/kovalang-org/kjq/actions/runs/52114441358) with cancelled macOS jobs. Release assets are listed; their provenance and contents were not verified here. Three releases in four days show a young project, not a long compatibility record.

**First pilot:** compare a small set of trusted filters against pinned jq, including empty output, errors and the tiny-number example. Check each output and status before timing either tool. Keep jq wherever a mismatch would change the decision.

**Attribution:** [kovalang-org/kjq](https://github.com/kovalang-org/kjq), MIT plus notices; benchmark data from [kovalang-org/kova](https://github.com/kovalang-org/kova).
