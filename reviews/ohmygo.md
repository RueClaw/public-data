# ohmyGO (boracomet/ohmyGO)

**Repo:** https://github.com/boracomet/ohmyGO
**License:** MIT; retain both boracomet and ohmyrust-contributor notices when reusing substantial material.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** 18ab27c80afc58619a7e4537f7eaba40d3e783f7; CLI, internal packages, embedded skill/assets/references, tests, workflows and documentation.
**Verification:** Static source review only. No source execution, installation, tests, builds, live product probes, accounts or model downloads. Public GitHub metadata and CI status were read anonymously.
**Stack:** Go 1.22 module, standard library AST/parser, embedded Markdown/YAML assets, external Go/lint/vulnerability tools.
**What it is:** A Go engineering skill plus seven-command local CLI for coding agents and humans—not an AI model, Go game engine, autonomous coding agent, or new build-cache implementation.

---

## Verdict

⚠️ **Interesting — useful workflow glue, not an enforcement boundary.** The small dependency-free CLI and explicit degraded-gate reporting are sensible. Its syntax-only audit, permissive default exit status, workspace mismatch and incomplete resource bounds mean it should supplement existing CI rather than certify that an agent's code is safe or fully verified.

## What It Is

The actual product combines an embedded agent instruction pack with commands for scaffolding, toolchain inspection, configuration, AST auditing, cache clearing, verification and skill installation. It does not call an LLM itself. The seven reference guides provide workflow advice; references to fast iteration, shared caching and verified porting should not be mistaken for corresponding implemented subsystems. The roadmap explicitly defers watch mode, a size-bounded LRU cache, type-aware analysis and a parity-recording port command. [E1][E2]

Anonymous repository metadata at retrieval reported 35 stars, 3 forks, zero open issues and last push 2026-12-07T00:19:42Z. The releases endpoint returned no releases. These are mutable observations, not quality evidence; the roadmap's “Shipped (v0.1)” is not evidence of a published v0.1.0 release. No matching canonical source was found in the existing public review/index corpus.

## Stack

| Layer | Tech |
|---|---|
| CLI | Standard-library flag parsing; human and JSON reports; 0/2 exits |
| Audit | go/parser, go/ast, token positions; no type checker |
| Verification | Sequential external gofmt, Go, golangci-lint and govulncheck processes |
| Packaging | go:embed skill, reference guides and starter assets |
| Persistence | Ordinary project/config files; no database, daemon or durable job queue |
| Dependencies | No third-party module requirements in go.mod; external tools remain necessary for full gates |

[E3][E4][E5]

## Key Features

### Cheap, explainable audit heuristics

Fifteen named rules cover selected panic, context, lock-copy, discard, formatting and goroutine patterns. Parsing without compiling avoids module-resolution overhead. The score is a formula—100 minus eight per error and two per warning, floored at zero—not a calibrated quality or security metric. Generated files are skipped, test bodies bypass the AST rules but still receive suppression-comment checks, and directory exclusions reduce scope. The root .gitignore handling is a simplified plain-name filter, not Git's full matching semantics. [E4]

### Honest statuses, but exit zero is not full verification

The gate explicitly distinguishes pass/fail/degraded. Missing optional linters or vulnerability tools degrade; only strict mode makes degradation fail. Consequently an agent or CI job that checks only the default exit code can accept incomplete verification. The embedded skill simultaneously says “Exit 0 means done” and warns against calling degraded gates passed; consumers should inspect the report and require strict mode. If cgo is unavailable the test step omits -race without itself becoming degraded. [E5][E6]

### Practical scaffolds with a workspace integration hole

CLI, library, HTTP-service and two-module workspace templates are implemented. New-project names are restricted and a nonempty destination is refused. However, the workspace template has a root go.work and child go.mod files, while gate immediately requires a root go.mod. Thus the README's claim that every blueprint passes its own gate is contradicted by the static control flow for the workspace root. The scaffold test handles workspace children separately and runs audit plus go test, not every full gate. [E7][E8]

## Architecture

The command dispatcher constructs options and routes to small internal packages. Audit walks the tree, parses each Go file, applies visitor rules, filters project waivers, sorts findings and emits a score. Gate invokes audit in-process, then runs subprocess checks sequentially. Scaffold and init share direct file-writing helpers; install walks the embedded filesystem and copies it into selected agent directories. There is no background controller or transactional service. [E3][E4][E5][E7][E9][E10]

### Analysis fidelity and authority

This is syntactic analysis, not type/data-flow reasoning. Package names are matched literally, so aliases and shadowed names can change results. Copied-lock detection recognizes direct sync selector types, not arbitrary structs containing locks. Multi-result error discards depend on a short callee-name list; any comment on the same or previous line suppresses a discard warning. Goroutine scanning examines function literals and treats any select, receive, range, break or return encountered in the loop subtree as potential termination—not proof that the goroutine stops. These mechanisms can yield false positives and false negatives. [E11]

Waivers are repository-controlled JSON; a reason is optional and not enforced, and path matching is a raw prefix. A project's own policy file therefore cannot serve as an independently protected approval record. Generated markers and exclusions also reduce coverage. Review waivers and scanned scope alongside the score. [E4]

### Resource limits and performance evidence

- External gate steps default to five-minute deadlines, but the in-process audit has no timeout, file-count/size cap or findings cap. There is no overall gate deadline. [E4][E5]
- Subprocess output accumulates in an unbounded bytes.Buffer and is truncated to 2,000 bytes only after completion. That is a report-size limit, not a memory bound. CommandContext is not a process-tree sandbox or guaranteed descendant cleanup; no process-group management or WaitDelay is configured here. [E5]
- The cgo probe, doctor go-env calls, scaffold version query and clean commands use background contexts without deadlines. [E5][E7][E12][E13]
- Cache traversal checks a four-second budget per directory; this is best-effort measurement, not a hard filesystem-call timeout. Partial totals can be lower bounds. Clean uses the measured build-cache size as its threshold, then clears whole caches; it does not enforce quotas, perform LRU eviction or maintain a shared-cache server. Measurement uses the caller's working directory while the cleaning process uses the supplied CWD, which can matter when Go environment selection differs. [E12][E13]

The README's “milliseconds” audit claim has no benchmark harness or reproducible corpus/timing results in the inspected tree. No independent latency, speedup, memory, disk-bound or accuracy measurements were made. Faster iteration and bounded caches are workflow goals, not demonstrated end-to-end performance guarantees. [E1][E2]

## Security, Privacy and Recovery

**Local does not mean sandboxed.** The CLI has no network listener, authentication layer or CORS surface of its own. Audit reads local source, but gate executes project tests and PATH-resolved tools with inherited process environment and normal user authority. Those tests and Go/tooling dependencies can access files, credentials and the network. govulncheck and Go module/toolchain behavior introduce external-service dependencies; zero Go module dependencies in this wrapper is not zero network or supply-chain exposure. Do not run gate against untrusted code on a credential-bearing host. [E3][E5]

**Mutation is unevenly guarded.** Init and clean default to no mutation and require apply. Init skips existing files unless force is set. New and install write immediately; install can overwrite existing skill files in detected global agent directories, and all widens that scope. These plain file operations do not implement symlink containment, atomic replacement, locking, backups, rollback or crash recovery. Interrupted multi-file writes can leave a partial install/project; a partial scaffold can then hit the nonempty-directory refusal on retry. Keep versioned configuration/backups and review destinations before applying. [E7][E9][E10][E13]

**Persistence is configuration, not durable agent memory.** .ohmygo/project.json stores version/kind and waivers; audit only loads the waivers subset. No gate-run history, signed attestation or resumable execution ledger is persisted. Malformed waiver JSON becomes an empty config; despite the nearby comment claiming doctor reports configuration problems, doctor checks file presence rather than parsing that JSON. Force-init replaces project JSON with a fresh waiver list. [E4][E9][E12]

**Reports need redaction.** JSON includes absolute working directories; doctor includes selected Go environment values; gate captures arbitrary tool output. No report redaction is implemented. No telemetry client or model API call was found in the reviewed CLI packages, but copying reports to a coding agent/provider can disclose paths, code diagnostics or secrets printed by tests. The skill changes an agent's instructions, not its operating-system authority. [E3][E5][E6][E12]

The service blueprint is an example, not a secure hosted product: it includes header-read and shutdown deadlines, but no complete authentication/TLS/application authorization layer. Those belong to the generated application's deployment design. [E7]

## Tests, CI, License and Dependencies

The two test files contain four audit tests and two CLI tests, including scaffold/audit/test checks across four blueprints. These are useful smoke/regression checks, but do not establish semantic analyzer completeness or failure recovery. Dedicated doctor/gate/init/clean/install tests are explicitly on the roadmap; no benchmark or fuzz harness was located. [E2][E8][E14]

The pinned revision's public test workflow run [47721556380](https://github.com/boracomet/ohmyGO/actions/runs/47721556380) was reported completed/success by GitHub. That is upstream CI evidence, not a locally reproduced result. Its workflow runs vet, race tests and a non-strict gate without installing optional gate tools, so green does not establish full lint/vulnerability coverage. The generated CI asset is different: it installs golangci-lint and govulncheck, but the latter uses @latest and action references are mutable version tags rather than commit pins. The project's workflow is Ubuntu-only. [E15][E16]

The MIT license explicitly credits boracomet and ohmyrust contributors for derived structure/concept. Preserve both notices and the permission text for substantial reuse. No extractions are included in this review. go.mod declares Go 1.22 and no external modules; the full tidy gate needs Go 1.23+ and deliberately degrades on older Go. External tools and Actions have separate versions/licenses/security lifecycles. [E5][E17]

## Comparison

| Need | ohmyGO | Existing alternative |
|---|---|---|
| Agent-oriented onboarding | Unified skill, templates and JSON workflow | A reviewed repository guide plus explicit CI commands has less wrapper policy to maintain |
| Broad lint analysis | Fifteen syntax heuristics plus optional delegated lint | golangci-lint documents parallel/cached execution, YAML configuration and over 100 linters; prefer it as the lint foundation, not as a substitute for tests [A1] |
| Cache maintenance | Measures sizes and conditionally invokes full clearing | Go's own clean command already provides cache/testcache/modcache controls; ohmyGO adds reporting and threshold policy, not a new cache [A2] |
| Verified migration | Profile/parity-testing guidance | Explicit golden/differential tests and measured profiles remain necessary; no automated port-verification command is shipped [E2] |

The alternative comparison is feature/documentation based, not a head-to-head benchmark. A team with mature Go CI likely needs only selected guidance rather than another mandatory wrapper. A small agent-heavy Go project may benefit from the unified interface after tightening its gates.

## Self-Hosting Notes

There is no service to host. For a future evaluation, use an isolated disposable checkout and pinned toolchain/tools; inspect audit scope and waivers; require strict gate status and an explicit race requirement; run modules individually where needed; control process memory/CPU/network externally. Review init plans and back up agent skill directories before installation. Do not automatically clear a shared cache after every task: cold rebuilds and module re-downloads can erase the desired iteration savings. No installation or product execution was performed for this review.

## Evidence (exact revision)

All E-links below pin 18ab27c80afc58619a7e4537f7eaba40d3e783f7. Public metadata was retrieved 2026-12-07 UTC; its counts and CI status can change.

[E1]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/README.md
[E2]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/ROADMAP.md
[E3]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/cmd/ohmygo/main.go
[E4]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/audit/audit.go#L76-L323
[E5]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/gate/gate.go
[E6]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/skills/ohmygo/SKILL.md
[E7]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/scaffold/scaffold.go
[E8]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/cmd/ohmygo/main_test.go
[E9]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/initcmd/init.go
[E10]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/install/install.go
[E11]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/audit/audit.go#L448-L716
[E12]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/doctor/doctor.go
[E13]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/clean/clean.go
[E14]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/internal/audit/audit_test.go
[E15]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/.github/workflows/test.yml
[E16]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/skills/ohmygo/assets/ci.yml
[E17]: https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/LICENSE

[A1]: https://github.com/golangci/golangci-lint/blob/3dc0cffd70682e19c0a893336babb47e931f9b5a/README.md#L9-L12
[A2]: https://github.com/golang/go/blob/6885bad7dd86880be6929c02085e5c7a67ff2887/src/cmd/go/internal/clean/clean.go#L30-L86

Additional provenance: [module manifest](https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/go.mod), [embedded filesystem](https://github.com/boracomet/ohmyGO/blob/18ab27c80afc58619a7e4537f7eaba40d3e783f7/skills/embed.go), [public metadata](https://api.github.com/repos/boracomet/ohmyGO), [releases](https://api.github.com/repos/boracomet/ohmyGO/releases).

---

**Attribution:** boracomet/ohmyGO, MIT; original structure/concept credited upstream to agnogad/ohmyrust and its contributors.
