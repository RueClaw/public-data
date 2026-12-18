# Agent Trace (Siddhant-K-code/agent-trace)

**Repo:** https://github.com/Siddhant-K-code/agent-trace
**License:** MIT, copyright 2026 Siddhant Khare; retain the copyright and permission notice when reusing substantial code.
**Reviewed:** 2026-12-18 (UTC)
**Revision:** b4afc17fa9c129c32c945ddd9f940e4dd1021b5d; main snapshot, package version 0.140.0. Latest public release: [v0.140.0](https://github.com/Siddhant-K-code/agent-trace/releases/tag/v0.140.0), published 2026-12-17.
**Scope:** README, license, packaging, capture matrix, selected capture/storage/review/export/collector modules, security and tenancy docs, tests inventory and CI definitions. Not an exhaustive audit of every command or integration.
**Verification:** Static source inspection and anonymous GitHub metadata only. No installation, source execution, tests, model calls, account access, collector probes or provider capture runs.
**Stack:** Python 3.10+, standard-library core, NDJSON/JSON files; optional framework, OIDC and PDF dependencies; TypeScript VS Code extension.
**What it is:** A local coding-agent session recorder and deterministic evidence-review toolkit, distributed as `agent-strace`—not the similarly named Cursor/Cognition Agent Trace specification.

---

## Verdict

⚠️ **Interesting: useful evidence triage, not independent attestation or a production collector boundary.** Its strongest feature is explicitly separating missing, partial and inconclusive evidence, with provider-specific capture gaps. Try it for local review and carefully minimized evidence packets; do not equate a passing gate, a valid hash chain or an unsigned review note with correct code, authentic human approval or complete agent activity.

The most consequential operational findings are an unauthenticated, all-interface default for the collector without its dashboard, unbounded request-body reads, and default-on product telemetry after notice. These are distinct from the safer loopback dashboard and privacy-minimized share defaults. [S1, S4, S6, S7]

## What It Is

Hooks, transcript imports, Python instrumentation and MCP proxies feed a flat event stream. The CLI can replay recorded events, inspect capture health, grade a change's rationale/scope/validation/stewardship/evidence health, create a standalone review packet, and report agent-written code that merged without review. “Replay” is an inspection view, not proof of deterministic re-execution. There is no universal interception of every agent action or hidden model decision. [S1–S3]

The project has expanded far beyond a tracing wrapper: collector/dashboard, review notes, GitHub Action, external provenance imports, tenant export/erasure, reports and editor integration all increase the maintenance and trust surface. The hosted collector is explicitly **planned**, not an available service established by this review. README customer logos and adoption claims were not independently verified. [S1, S6]

## Stack

| Layer | Technology and consequence |
|---|---|
| CLI/core | Python standard library, entry point `agent_trace.entry:main`; no mandatory runtime dependencies in the manifest |
| Capture | Separate hook processes; decorators/framework adapters; stdio/HTTP MCP proxies; transcript/checkpoint imports |
| Storage | `meta.json` plus `events.ndjson` per session; optional workspace directories; no database |
| Review | Deterministic heuristics and confidence/status labels; optional GitHub CI cross-check |
| Presentation/export | HTML packets, dashboard, JSON/OTLP and other export paths; VS Code extension |
| Network collector | Python `HTTPServer`; optional shared bearer key; deployment must supply TLS and perimeter controls |

Packaging and version: [S2]. Core flow: [S3–S8].

## Key Features

### Capture coverage is concrete, not universal

The packaged matrix names upstream-tested provider versions: Claude Code 2.1.325, Codex 0.167.0-alpha.3.2 and Copilot CLI 1.0.107. Those are **upstream fixture claims**, not runs performed for this review. Claude hooks capture prompts/final response and tool outcomes but not model/token counters; Copilot CLI hooks lack response text/model/tokens, with separate transcript enrichment available. Codex model responses/tokens require the newer hook surface (0.164.0+) and trusted hook registration. A failed Codex shell command can arrive as an ordinary result without an exit code. [S3]

Copilot cloud, OpenCode, Entire and Claude Action import entries are unverified/partial as documented. Gemini/Cursor setup support is not equivalent to a verified capture-matrix entry. Claude tool results are clipped to 1,000 characters and failed-tool text to 500 after redaction. Missing fields and truncation limit downstream inference; absence of a record is not evidence that an action never happened. [S3, S4]

### Review knows some uncertainty—but defaults are permissive

Five findings carry status and confidence. With no linked session, findings are inconclusive/low; the default failure threshold is missing at medium confidence or higher, so **no evidence can still pass**. Session selection by commit time or latest session is weaker than explicit/branch association. Keep code tests and human review as separate required checks; choose stricter evidence thresholds deliberately. [S1, S5]

The README's simple “does not read CI” framing needs qualification at this revision: `review --ci-checks` can read GitHub checks/statuses on the PR head and compare them with session test claims. Without that opt-in, validation is in-session. Other forge pipelines are not read by this option. Independent approvals can be included in change records, but the approval-record feature does not itself change the gate. [S5]

### Attribution and integrity are evidence labels, not proof of origin

SHA-256 links detect inconsistent event chains, not a malicious writer who rewrites and rehashes the whole log. They do not authenticate the operator, prove complete capture or establish which person authored each line. Cognitive-debt reporting separates unknown from reviewed; that remains a workflow/attribution estimate, not a code-quality score. [S1, S8, S9]

Git notes avoid committing raw traces: findings plus event digests can travel in `refs/notes/agent-strace`. But version-1 notes are **unsigned, author-reported findings** that CI cannot rederive without traces. A forged present finding can affect the gate. Disable `review-note` in the Action if the policy requires independent evidence; do not merely tighten the threshold and retain untrusted note fallback. The parser has real defenses: strict schema and JSON checks, a 64-KiB note limit, at most 2,000 scanned notes/16 MiB and bounded object/session counts. These contain input abuse; they do not authenticate assertions. [S9]

## Architecture

`provider hook/import/proxy → normalize + redact → session metadata/event stream → health + session linking → deterministic findings → packet, note, CI report or dashboard`

The file-based design makes inspection and portability easy. `TraceStore` checks session/workspace identifiers and tenant consistency, uses a write lock, redacts at the storage boundary, and creates a store-level gitignore. Tenant tagging rewrites events and rebuilds the chain with a durable intent journal and audit hashes. Atomic-file helpers flush/fsync temporary files and rename them. [S7, S8]

These protections should not be generalized to “all writes are crash-safe.” The inspected `create_session` path writes metadata directly; `append_event` flushes but does not fsync its event append. It reads the existing stream to find the last line while locked; repeated single-event appends can therefore incur growing full-file reads. Batch append amortizes that read. Power-loss recovery and large-session performance were not exercised. No cross-host transactional store or measured throughput guarantee was established. [S8]

## Sensitive Data, Retention and Export

- **Redaction is heuristic.** Capture-time pattern/key filtering is enabled by default, but can be disabled. It is not encryption or complete secret/PII detection. The documented decorator caveat matters: a dict represented as text is not processed like structured sensitive-key fields. Long lowercase hex redaction can also remove useful commit hashes. [S4]
- **PII and content are separate.** PII masking is not on by default in `record`/`record-http`; export anonymization is explicit and leaves originals unchanged. Metadata-only hooks reduce exposure at collection time. Default `share` omits prompts, responses, commands, paths and tool values; `--include-content` restores content-bearing disclosure. Inspect the dry-run preview and the actual artifact before sharing. Raw tenant exports intentionally include much more. [S4, S7, S10]
- **Telemetry is another outbound path.** Configured CLI/editor builds enable PostHog product telemetry after a one-time notice or explicit enabling, with separate installation/analytics identifiers and fixed schemas rather than trace contents. CLI and extension preferences are separate; inherited `DO_NOT_TRACK=1` or `AGENT_STRACE_TELEMETRY=0` disable both. “Local trace storage” does not mean “no network activity.” Claims about payload exclusions were checked against documentation and selected code, not wire captures. [S4, S11]
- **Retention is configurable, not a hard default quota.** Age/count/size limits default to unset. Open sessions are excluded until considered abandoned after seven idle days; unrelated datasets/approvals/logs are not included in session-size accounting. Configure and actually invoke cleanup; its limits are not a whole-store disk cap. Tenant erasure has scoped discovery/journaling, but cannot delete already-exported packets, Git history, backups or downstream collector copies. [S7, S12]

## Authentication, Authority and Resource Boundaries

The dashboard defaults to loopback and refuses a non-loopback bind without a key. In contrast, the collector **without** `--dashboard` defaults to `0.0.0.0` and permits an empty authentication key. All API requests are then unauthenticated. When configured, bearer comparison is constant-time, but it is a collector-wide key—not per-tenant authorization. Tenant/workspace labels and filesystem organization do not provide hostile multi-user isolation. Use separate authenticated collectors for separate trust domains. [S4, S6, S7]

POSTs carrying an Origin header are refused; loopback unauthenticated GETs check Host. These browser-origin defenses are useful but do not secure the unauthenticated LAN collector, replace TLS, or stop arbitrary non-browser clients. The reviewed handler reads `Content-Length` bytes without an application body cap; it uses single-threaded `HTTPServer` without a handler-level read timeout visible in this path. Oversized or stalled requests can consume memory or hold service work. Several responses materialize whole event collections. These are static risk findings, not tested exploits. [S6]

For network use, put explicit body/read/rate limits, TLS and authentication in front, bind deliberately, isolate storage, and restrict callers. For GitHub integration, a PR-writing token is an external authority; keep untrusted head content away from privileged execution and use pinned Action revisions. A session trace is untrusted input, not permission to run commands it contains. [S1, S6, S9]

## Maturity and Verification Evidence

At anonymous retrieval on 2026-12-18, GitHub reported 154 stars, 16 forks and 7 open issues (GitHub's aggregate can include PRs); last push 2026-12-17. These are time-sensitive metadata, not quality evidence. The manifest still labels development status Alpha, and the README explicitly calls the project experimental. [S1, S2]

Static inventory found 197 `test_*.py` files, including storage, retention, capture fixtures, redaction, notes, collector auth and telemetry tests. CI defines Linux unittest runs on Python 3.10–3.13, lint, an Action-install check and extension tests/package creation. Windows runs selected suites only; the workflow explicitly says the full suite does not yet pass there. Test files/CI configuration are stronger signals than badges, but neither proves exhaustive coverage. [S13]

The anonymous Actions API reported the [Tests run for this SHA](https://github.com/Siddhant-K-code/agent-trace/actions/runs/49978212861) completed successfully, along with release/docs/CodeQL workflows. We checked run metadata, not every job log or artifact. No source tests or live integrations were run for this review; performance, concurrency, crash recovery, provider compatibility and end-to-end redaction remain unverified.

## Review Artifact Checks

The companion guide passed offline browser checks in 24 combinations of desktop/phone width, Paper/Catppuccin, normal/reduced motion, standalone scripts on/off and scriptless sanitized rendering. Keyboard disclosure controls, visible headings and overflow checks passed; desktop screenshots were inspected. Shared template CSS/JavaScript remained unchanged. Pinned citation paths, HTML nesting, safe link schemes, one index row and public-only content were checked. These validate the review artifacts, not the reviewed software.

## Comparison

These are use-case alternatives, not like-for-like benchmark results:

| Need | Agent Trace fit | Alternative |
|---|---|---|
| Local session evidence and deterministic merge-review findings | Strongest use case; explicit confidence/gaps, but heuristic and author-controlled evidence | [Entire](https://github.com/entireio/cli) for session/checkpoint-centric workflows; validate its separate trust model |
| Line-level AI authorship/provenance | Reads external provenance and adds review-coverage analysis; not the Agent Trace spec itself | [git-ai](https://github.com/git-ai-project/git-ai), or the [Agent Trace specification](https://agent-trace.dev/) when interoperability is the actual requirement |
| Production application LLM tracing/evaluation | Offers export paths, but file storage and basic collector need operational controls | [Langfuse](https://github.com/langfuse/langfuse) or [Phoenix](https://github.com/Arize-ai/phoenix); more service infrastructure, different app-observability focus |
| Proving code correctness and approval | Supplemental evidence only | Required CI tests, protected branches and independent review remain necessary |

## Self-Hosting Notes

Start with a narrowly scoped local pilot rather than global hooks. Verify capture for the exact installed provider version; compare a known prompt/tool/failure with the stored trace. Choose content/telemetry policy first, protect files as sensitive logs, and budget storage. Do not commit raw traces merely to satisfy the Action: they can permanently expose session content in Git history. Prefer minimized packets or explicitly accepted self-reported notes, without overstating their assurance. No deployment was attempted here.

## Evidence

All source-file citations below are pinned to the reviewed SHA.

- **S1:** [README](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/README.md).
- **S2:** [Manifest](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/pyproject.toml), [version](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/__init__.py), [MIT license](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/LICENSE).
- **S3:** [Capture matrix](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/capture-matrix.md), [packaged entries](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/capture_matrix.json), [hooks](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/hooks.py).
- **S4:** [Security](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/security.md), [redaction](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/redact.py), [masking](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/masking.py).
- **S5:** [Review reference](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/review.md), [reviewability](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/reviewability.py), [CI cross-check](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/ci_crosscheck.py), [gate records](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/review_gate.py).
- **S6:** [Collector documentation](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/server.md), [server implementation](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/server.py#L338-L376), [server construction](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/server.py#L827-L852).
- **S7:** [Tenancy](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/tenancy.md), [store](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/store.py).
- **S8:** [Create/append paths](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/store.py#L1266-L1430), [atomic-file utilities](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/fileutil.py), [chain verifier](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/audit.py).
- **S9:** [Review-note trust model](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/ADRs/0017-review-evidence-git-notes.md), [bounded reader](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/review_note.py).
- **S10:** [Share disclosure](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/share-disclosure-preview.md), [share renderer](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/share.py), [evidence packet](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/evidence_packet.py).
- **S11:** [Telemetry policy](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/docs/telemetry.md), [CLI implementation](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/telemetry.py).
- **S12:** [Retention implementation](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/src/agent_trace/retention.py).
- **S13:** [Tests directory](https://github.com/Siddhant-K-code/agent-trace/tree/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/tests), [CI workflow](https://github.com/Siddhant-K-code/agent-trace/blob/b4afc17fa9c129c32c945ddd9f940e4dd1021b5d/.github/workflows/test.yml).

---

**Attribution:** Siddhant Khare / Siddhant-K-code, Agent Trace, MIT. This is independent analysis, not an endorsement or a security certification.
