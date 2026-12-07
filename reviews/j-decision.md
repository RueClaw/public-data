# J-Decision (J-Tech-sa/J-Decision)

**Repo:** https://github.com/J-Tech-sa/J-Decision
**License:** Apache-2.0 source; preserve LICENSE/NOTICE and check separate model, dataset and trademark terms.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `1f802cf1e3ae5f0d99119001a52c03dd43bb89a4` — repository-wide static sampling of runtime, CLI, SDK manifests, deployment, benchmark receipts and CI.
**Verification:** Static review only; no installation, source execution, model downloads, inference or live service probes. Independently checked the three sealed benchmark dataset SHA-256 hashes: all matched. Upstream CI status is reported separately, not a locally reproduced result.
**Stack:** TypeScript / Node.js ≥22.18; Python ≥3.10 client; optional patched llama.cpp C++, vLLM or Ollama inference.
**What it is:** A local finite-choice model-scoring and abstention service with English/Arabic calibration, out-of-distribution detection and optional risk gates—not a general decision planner, autonomous agent or legal compliance certification.

---

## Verdict

⚠️ **Interesting — substantial local decision infrastructure, but risk guarantees remain workload- and configuration-specific.** This is real implementation, not just a model card: bounded scoring, calibration, abstention, local transport validation and signed audit options are present. Its own out-of-domain results sharply limit the headline accuracy story, while optional enforcement and hard-coded zero-egress receipt fields require careful operational interpretation. Pilot on representative labeled traffic before permitting consequential actions.

## What It Is

J-Tech's project scores caller-defined boolean, choice and ordinal questions against a supplied context. The engine compiles constrained candidate-token prompts, obtains backend scores, calibrates probabilities, constructs conformal sets and can abstain. Optional deterministic rules, a small embedding pre-router and a policy layer surround that pipeline. The daemon exposes a SystemOne API; the Python package is a client, not a separate inference engine. [S1] [S2] [S3] [S4]

The separate J-Decision-4B weights and benchmark artifacts are part of its product story, but this review did not acquire weights or verify their provenance against external model publishers. The repository's version is 1.0.0. Anonymous GitHub metadata observed on the review date showed 5 stars, 0 forks, 3 open issues/PRs, last push 2026-12-07T00:54:21Z and no published GitHub releases in the queried endpoint; a Release workflow was in progress. These are a time-limited maturity snapshot, not adoption or safety evidence. [M1] [M2] [M3]

## Stack

| Layer | Technology / role |
|---|---|
| Core | TypeScript schema validation, prompt compiler, calibration, conformal sets, OOD and engine |
| Inference | Patched llama.cpp native decisions endpoint; stock backend adapters for vLLM/Ollama |
| Service / CLI | Node HTTP(S)/Unix sockets, calibration/evaluation/serve/audit commands |
| Policy | TAAC deterministic rules, risk gate, drift monitor, shadow logger |
| SDK | Synchronous/asynchronous Python standard-library client |
| Persistence | JSON calibration bundles and JSONL audit files; no application database |
| Build | pnpm workspace, TypeScript, lockfile; no external runtime npm dependencies, but sibling workspace dependencies exist |

The zero-third-party-runtime-dependency claim is supported by the npm manifests and Python dependency list; it does not mean zero inference, compiler, GPU-driver, model or operating-system dependencies. [S1] [S5]

## Key Features

### Constrained decisions with explicit abstention

Core modules implement temperature scaling, LAC/RAPS prediction sets, selective thresholds and OOD scoring rather than merely asking a chat model to output confidence. The selective fitter uses a fixed threshold grid and multiplicity-adjusted Clopper–Pearson bounds, returning Infinity when sample budget is insufficient. That is a useful fail-closed mechanism. Coverage and error control still depend on calibration design, representative/exchangeable data and the deployed model/prompt/quantization; a small conformal set does not establish factual truth or immunity to adaptive adversaries. [S2] [S6]

### Multiple scoring paths, not a universal single-pass promise

The native candidate scorer supports compact token coding and radix decomposition for larger schemas. High-assurance permutations, prior/complement passes, multiple questions and optional CoT add work. Stock adapters have backend-specific capabilities; the project's Ollama results explicitly disclose missing top-logprob tokens. “Zero output tokens” is a System-1 product convention, not zero prompt processing, zero backend computation or proof that every adapter performs the native zero-generation operation. CoT is marked experimental/non-production and is off by default. [S2] [S7] [S10]

### Real defensive operations, mostly opt-in policy

The server supports bearer authentication, mTLS, actor binding, bounded requests, cancellation and audit hooks. The CLI refuses an uncalibrated active RiskGate unless explicitly overridden. However, the gate itself is enabled by flags/policy configuration, and audit persistence becomes response-blocking only with `--audit-fail-closed`. A generic server integration can omit the policy hook entirely. These are composable tools, not an unavoidable system-wide safety boundary. [S3] [S4]

## Architecture

1. The CLI loads backend, calibration/conformal/OOD artifacts and optional rules/pre-router.
2. The HTTP/UDS server validates and bounds incoming work, authenticates when configured and passes cancellation to the engine.
3. The engine applies deterministic shortcuts or routes candidate scoring to the backend, then calibration, conformal/OOD/coherence logic.
4. An optional risk-gate callback maps the result to allow, stepUp or deny; an optional audit hook persists it before response.
5. The consuming application must enforce that result at its actual tool, retrieval, write or approval boundary. A returned allow is not independently granted execution authority. [S2] [S3] [S4] [S8]

**Positive design:** separation of inference, mathematical postprocessing and business policy makes replacement and testing possible. Signed all-or-nothing artifact reloads validate hashes and hooks before replacing the active snapshot. **Cost:** several core modules exceed 2,000 lines, and substantial bespoke statistics, transport and audit machinery create a large assurance surface despite a small dependency list. This was targeted static review, not exhaustive mathematical or security auditing. [S2] [S6] [S9]

## Decision Quality: Evidence Versus Claims

| Source-reported result | What it supports / does not support |
|---|---|
| Sealed benchmark Q4_0 93.14% accuracy; Q8_0/F16 94.00% | Encouraging in-domain EN/AR performance on 700 test items; not a universal accuracy guarantee |
| Extended v2 Q4_0/Q8_0 98.08% | A second author-reported holdout, not independent replication |
| JEVal-EN 66.53% on 5,231 items | Material generalization drop; the stored receipt includes 22 truncated prompts at 32K context |
| DecisionPivot 45.67% single-pass accuracy, 8.35% pair accuracy | Strong warning against raw System-1 for multistep state reconciliation |
| Cascade 75.83% locally handled, 93.99% local auto accuracy | Selective local subset accuracy—not accuracy of all incoming requests; 4B→32B zero-token total decision accuracy is reported as 89.11% |
| Q4_0 shipped singleton threshold 0.80 versus sealed SAC@5% operating threshold 0.98 | Loading defaults does not reproduce the headline selective-risk operating point |

These figures come from project documentation and checked-in receipts, not our experiments. The core dataset lockfile was independently matched with a standard checksum utility; that proves bytes agree with the project's lockfile, not that labels are correct, data were prospectively sealed or evaluation was independent. The repository supplies contamination receipts and disclosed limitations, which is better than unsupported headline numbers, but hashes do not prove training-data independence, runtime isolation or measurement provenance. The full training/model pipeline and statistical validity of every benchmark were not reproduced. [S10] [S11] [S12]

The documentation itself is not fully synchronized: the architecture page emphasizes Layer-23 whitened features while the newer cascade evidence describes Layer-38 64D PCA-residual features. Bind any deployment claim to an exact model and artifact bundle rather than relying on a generic diagram. [S13] [S10]

## Security, Privacy and Authority

- **Local transport is meaningful defense.** Outbound target validation rejects public/WAN and metadata-like targets, requires explicit LAN exceptions, and validates all DNS answers. Inbound auth compares digests with timingSafeEqual; mTLS and Unix socket permissions provide additional boundaries. This is not a substitute for isolation of the model process, host, allowed private services or arbitrary user-supplied backend callbacks. [S3] [S14]
- **Zero egress is asserted in receipts, not measured there.** Engine receipt construction sets `wanEgressBytes: 0 as const`; health/status paths also report literal zero. In particular, a custom DecisionBackend is an interface, not an OS sandbox. Use network namespaces/firewall measurement if zero-WAN is a requirement. The supplied air-gap Compose config uses network_mode none, read-only root, dropped capabilities and UDS, but a host-supervised model backend needs its own isolation. [S2] (lines 2630–2710) [S15]
- **Technical rules are not legal compliance.** PDPL/PII handling, ZATCA structure checks and injection signatures cover explicit categories/patterns. Scanning includes sibling question instructions and labels, which closes a useful input-surface gap, but pattern matching cannot establish lawful basis, complete invoice authenticity, all injection resistance or NCA organizational compliance. The correct deny option and guard semantics must match the caller's schema. [S8]
- **Audit integrity is configurable.** Canonical SHA-256 receipts alone are not keyed authentication. The logger separately supports HMAC/Ed25519 signed chains, PII tokenization, private file modes and datasync; use those plus externally retained anchors for tamper evidence. Hashes of context and redacted snippets may still be sensitive or linkable. Retention, access control and lawful processing remain operator responsibilities. [S16]
- **Failure policy needs deliberate choice.** The server catches an audit-hook failure and can still return the decision unless fail-closed is enabled. The air-gap Compose example enables shadow logging but does not set the fail-closed flag. Regulated consumers should explicitly decide whether an unaudited decision is acceptable. [S3] (lines 2136–2158) [S15]

No exploit or live attack was attempted. These are implementation observations and trust-boundary limitations, not a claim that every defense is bypassable.

## Resource Budgets, Persistence and Recovery

Server defaults include 1 MiB request bodies, 32 concurrent evaluations, 128 connections, 15-second headers and 120-second request deadlines. Schema/server defaults cap 16 questions, 16 second-pass buckets and 64 estimated LLM subcalls; the engine checks the estimate before inference when those limits are supplied. Rate limiting is optional. Direct library users must supply appropriate limits rather than assuming daemon defaults apply automatically. [S2] [S3] [S17]

The prefix cache is a bounded in-memory LRU (256 entries by default), not a byte-level global memory budget. Model context, KV cache, artifact size, training data and concurrent inference dominate actual RAM/VRAM. Source-reported Q4_0 deployment figures are roughly 3.1–3.5 GiB process VRAM in selected configurations; the 32B cascade requires a pooled deployment rather than simultaneous 4B+32B residency on the cited 24 GB device. TCO claims depend on assumed schema churn and staffing, not measured universal savings. [S10] [S18]

Artifact reload is transactional in process: validation failure leaves the previous snapshot active. That is not a durable rollout database or automatic rollback across restarts; retain complete signed bundles, keys and deployment versions. Audit appends serialize and datasync, support rotation and graceful drain, but rotation is optional and not a total retention budget. A crash can interrupt requests; this is not an exactly-once durable job queue or transactional coupling between a logged decision and an external side effect. Keep downstream operations idempotent, independently authorized and recoverable. [S9] [S16]

## License, Dependencies and Maturity

The actual LICENSE contains Apache-2.0 terms even though the GitHub API classifier returned NOASSERTION. NOTICE adds brand/trademark language; preserve required notices and do not assume source permission grants model/data or branding rights. Gate-J provenance filtering is a project policy mechanism, not independent proof that downloaded weights have the asserted upstream license. We did not inspect or download external weights. [S19]

The repository has broad tests covering calibration/conformal, transport/DNS, mTLS, audit, cancellation, CLI and SDK behavior. CI defines Node 22/24 and Python 3.10/3.12 jobs, frozen-lockfile installs with scripts disabled, packaging consumer checks, a pinned llama.cpp patch compile, hardened-container mock E2E and vulnerability scanning. The normal suite explicitly skips live model smoke tests. Anonymous Actions metadata showed CI and CodeQL success at the reviewed SHA; we did not inspect every job log or repeat execution. Good automation breadth is not evidence that model accuracy or production reliability was independently certified. [S20] [M3]

## Comparison

| Option | Better fit | Tradeoff versus J-Decision |
|---|---|---|
| [MAPIE](https://github.com/scikit-learn-contrib/MAPIE) + task classifier | Stable supervised labels and existing Python evaluation pipeline | Focused uncertainty tooling; assemble local service, dynamic schema scoring and policy integration yourself |
| [Outlines](https://github.com/dottxt-ai/outlines) | Schema-constrained generated output | Output shape is not calibrated decision correctness; add calibration and operational policy |
| [Open Policy Agent](https://github.com/open-policy-agent/opa) | Deterministic authorization from trustworthy structured facts | Does not infer uncertain semantic facts; safer final authority boundary alongside a model scorer |
| Existing local model server + explicit application thresholds | Small, low-risk workload already served locally | Less custom infrastructure, but thresholds/abstention need real labeled evaluation |

These are architectural alternatives, not a newly run performance comparison. J-Decision is most distinctive where dynamic finite-choice EN/AR scoring, local-only operations and explicit uncertainty are all required. For simple stable classifications, its large bespoke stack may be unnecessary.

## Self-Hosting Notes

Use a pinned model/backend and signed matching calibration, conformal and OOD artifacts; calibrate on representative held-out data and verify class/language/slice behavior. Enable actual guard policy, authentication, explicit resource limits and audit-fail-closed if required. Keep CoT off until separately validated. Prefer UDS plus OS-level isolation for strict egress requirements, independently isolating every backend. Do not treat Docker's control-plane memory limit as a model GPU budget. [S4] [S15]

Before production: reproduce critical tests and inference on target hardware; measure false allows, abstentions and subgroup coverage under realistic drift; verify key rotation/restart/ENOSPC recovery; confirm consumers cannot bypass the final gate; obtain legal review rather than equating technical rule names with certification. No deployment was performed for this review.

## Evidence and Verification

All S-links below are pinned to the reviewed commit. Public anonymous acquisition and canonical deduplication found no prior review of this source/scope. Static inspection and three checksum comparisons are the only local source-verification operations; no source test runner, build script or application was executed.

[S1]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/package.json
[S2]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/core/src/engine.ts
[S3]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/llama-cpp/src/systemone-server.ts
[S4]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/cli/src/serve-cmd.ts
[S5]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/sdks/python/pyproject.toml
[S6]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/core/src/conformal.ts
[S7]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/llama-cpp/src/ollama-adapter.ts
[S8]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/taac/src/layer0-rules.ts
[S9]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/core/src/hot-reloader.ts
[S10]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/docs/BENCHMARKS.md
[S11]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/benchmarks/market-eval/results/wave10/w10-b1-jeval-dp-q4_0.json
[S12]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/benchmarks/j-decision-bench-ar-en/LOCKFILE.sha256
[S13]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/docs/ARCHITECTURE.md
[S14]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/llama-cpp/src/uds-http-client.ts
[S15]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/docker-compose.airgap-uds.yml
[S16]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/taac/src/shadow-logger.ts
[S17]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/core/src/schema.ts
[S18]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/packages/core/src/prefix-cache.ts
[S19]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/LICENSE
[S20]: https://github.com/J-Tech-sa/J-Decision/blob/1f802cf1e3ae5f0d99119001a52c03dd43bb89a4/.github/workflows/ci.yml
[M1]: https://api.github.com/repos/J-Tech-sa/J-Decision
[M2]: https://api.github.com/repos/J-Tech-sa/J-Decision/releases
[M3]: https://github.com/J-Tech-sa/J-Decision/actions

---

**Attribution:** J-Tech (Saudi Arabia), J-Tech-sa/J-Decision. Apache-2.0 source with NOTICE/trademark provisions; external weights and data require separate verification. Review text is independent analysis, not certification or endorsement.
