# Nanocode (nanocodexyz/nanocode)

**Repo:** https://github.com/nanocodexyz/nanocode
**License:** MIT OR Apache-2.0 for the workspace; derived and bundled components retain additional notices.
**Reviewed:** 2026-12-16 (UTC)
**Revision:** `217e037f7f57de4a8bcc052fb97a5f1bec06b101` on `master`; root workspace, CLI, selected runtime, persistence, process, sandbox, auth, telemetry and payment paths. Not an exhaustive audit of every crate.
**Release:** Latest stable release observed: [v1.0.0](https://github.com/nanocodexyz/nanocode/releases/tag/v1.0.0), published 2026-12-13, target `861875010af41e2a7c92ffddaa5c763fac154547`. Reviewed HEAD is newer, not that release binary.
**Verification:** Static source inspection and anonymous GitHub metadata only. No installation, source execution, compilation, tests, account login, payments, device access or live service probes.
**Stack:** Rust 1.97 workspace; QuickJS Code Mode; native CLI/TUI; SQLite/Postgres storage adapters; WASM embedding; provider clients and optional host integrations.
**What it is:** A substantial multi-provider durable agent runtime and coding CLI, not a tiny educational coding-agent script. Public attribution: Nanocode Contributors and nanocodexyz.

---

## Verdict

⚠️ **Interesting — strong durability architecture, but deployment safety remains a host integration job.** GateLog, effect recovery and code-based tool composition are worth serious evaluation. Do not interpret the sandbox, payment-cap or “never run twice” claims as universal guarantees for arbitrary native tools, deployments or credentials. This is a promising platform to evaluate in a deliberately constrained environment, not an unattended install on a sensitive workstation.

## What It Is

The README calls Nanocode 1.0 a “frontier harness for durable agents”: Codex, Claude, Antigravity and Pi share orchestration, tool dispatch, subagents and session persistence. It offers a native `nanocode`/`nc` binary, provider subscriptions or API credentials, remote Hands, browser/computer interfaces and Tempo Machine Payments. The reviewed workspace contains 10,758 tracked files including vendored material; the name does not imply a minimal implementation. [S1][S2]

The useful distinction is between a reusable runtime and a fully secured service. SQLite-backed native sessions, a virtual workspace, a native process host and a cloud embedding have different authority and durability properties. Cloudflare, Vercel, TypeScript bindings and evaluation results are linked companion repositories, not independently validated parts of this review. [S1][S2]

## Stack

| Layer | Technology and boundary |
|---|---|
| Public API and CLI | `crates/nanocode` facade and `bin/nanocode`; workspace version 1.0.0, Rust 1.97 |
| Provider layer | Separate backend/client trees for Codex, Claude, Antigravity and Pi |
| Orchestration | Agent runtime, subagent task tree, tool host and QuickJS Code Mode |
| Persistence | GateLog, snapshots/content-addressed payloads, native SQLite, Postgres adapters |
| Execution | Virtual filesystem and shell; separate native process, sandbox, MCP and Hand adapters |
| Payments and telemetry | Tempo MPP charge/session implementation; OpenTelemetry integrations |

The crate map describes dependency-layer enforcement, but also still labels GateLog “unreleased, opt-in” while its durability section and native host implementation use it by default. Treat this as documentation drift rather than proof that the current native runtime lacks GateLog. [S2][S3][S5]

## Key Features and Claim Checks

### Durable sessions with explicit uncertainty

GateLog records session facts and effect boundaries; the native policy uses compressed storage, session thinking retention and a one-turn resent/deduplication window. The tool wrapper persists an external-effect intent before dispatch and refuses dispatch if that save fails. On recovery, the implementation distinguishes recovered output, not dispatched and unknown outcomes. This is real implementation, not just a diagram. [S4][S5][S6]

However, the default recovery callback returns `Unknown`, and the native built-in adapter supplies effect classification without a tool-specific recovery override. Unknown is not a receipt proving success. The README says external effects “never run twice”; the code supports fencing uncertain dispatch, but arbitrary shell commands or remote services still need correct effect classification, idempotency keys and reconciliation. Avoiding automatic redispatch is not exactly-once external completion, nor does it prevent a model from issuing a new equivalent action. Read-only calls and partial streams may replay after a crash, as the README acknowledges. [S1][S4][S5][S6]

### Code Mode and clean-context subagents

The architecture composes async tools inside embedded JavaScript, reduces results before returning them to model context and gives subagents typed output contracts. The code separates backend, runtime and host interfaces, making this an attractive embedding design. Clean context is not a separate OS identity or tenant boundary. A root-authority guard exists for selected root operations; it is not a general filesystem permission system. [S2][S7]

### Lazy sandboxing versus native authority

There is a substantive Unix sandbox integration: Bubblewrap/Landlock confinement, an allowlisting egress proxy, output/network bounds and optional cgroup limits. Those are host-selectable facilities. The native default services construct `NativeProcessExecutors`; the ordinary process path starts the selected shell in the workspace with a supplied environment. Clearing and repopulating an environment is useful hygiene, not filesystem or network isolation. Do not infer that every CLI command runs inside the dedicated sandbox merely because the workspace includes it. [S8][S9]

### Hands and payment routing

The Hand attachment server authenticates WebSocket upgrades with a bearer token or a browser-compatible subprotocol credential. The README recommends loopback for local pairing and WSS behind a TLS proxy for remote pairing. Outbound connectivity avoids opening ports on the Hand, but an authenticated brain still gains the Hand’s configured execution authority. The inspected upgrade callback is token-based; it does not establish a separate browser-Origin allowlist or multi-tenant authorization model. This is a deployment requirement, not a demonstrated token bypass. [S1][S10]

MPP contains real payer, charge, session, receipt/accounting and recovery code. Session deposits are capped against optional configuration and key limits, and spending is tracked per channel. A deposit ceiling is not a lifetime task/fleet budget; top-ups, other providers and separate credentials need their own limits. Do not fund an agent based only on the README’s “strict policy caps” wording. [S11]

## Architecture

The flow is CLI/facade → provider-specific driver → shared agent/tool/subagent runtime → selected host adapters. GateLog supplies durable session facts and effect keys, while Code Mode handles orchestration and result reduction. Native SQLite is the documented local default; WASM memory storage is explicitly not durable unless an embedder installs an appropriate store. The host determines tools, persistence, network transport and execution authority. [S2][S4][S5][S8]

The design deliberately favors a linear session log and periodic snapshots over in-place branching. Forking starts another session from a snapshot. Lower write amplification is plausible from the architecture, but millisecond resume, flat per-turn costs, benchmark superiority and production adoption remain author claims: no external benchmark suite, production deployment or artifact was reproduced here. [S1]

## Security, Privacy and Operational Limits

- **Secrets:** Claude and ChatGPT credential writers use restrictive `0600` permissions on Unix paths. This is a useful control, not encryption at rest or proof that native tools cannot reach credential files. Protect the whole user/home boundary and backups. [S12]
- **Data egress:** Model prompts and tool results cross the configured provider boundary. MCP, remote Hands, shell commands and payments add destinations. The GenAI telemetry exporter can map prompts, model messages, tool arguments and tool results into exported attributes; enable it only with a reviewed collector and retention/redaction policy. This establishes capability, not default telemetry transmission. [S13]
- **Auth and terms:** Provider subscriptions are accessed by an independent client. The README explicitly warns that protocol compatibility does not prevent account restrictions; use supported API credentials when appropriate. No subscription was tested. [S1]
- **Prompt injection:** Retrieved files, web content and MCP responses can influence an agent with real tools. Neither Code Mode nor clean-room prompts alone constrain its authority. Install policy below the model: tool allowlists, isolated identities, limited mounts and egress, and approval for sensitive effects. [S7][S8][S9]
- **Budgets:** `SpawnPolicy::default()` has `budgets: false`, no model allowlist and no parent-thinking bound. This is the library default, not proof that every caller leaves budgets disabled. CPU/memory/pid/io limits are optional sandbox configuration; wallet limits and inference/task limits are separate controls. [S7][S8][S11]
- **Recovery:** Back up and restore the actual durable store and blobs together, preserve effect identities, and require reconciliation for unknown effects. The README documents managed-process cleanup for ordinary termination but not SIGKILL; detached processes can survive. A cgroup supervisor is recommended for Linux process-tree shutdown. [S1][S4][S6]
- **Exposure:** This is primarily a CLI/SDK, not one universal HTTP application. There is no single CORS policy that secures every embedding; token handling, TLS, tenant authorization, Origin policy and reverse-proxy configuration must be assessed in the selected deployment. [S2][S10]

## Maturity and Verification Evidence

Anonymous GitHub metadata on 2026-12-16 reported 1,126 stars, 135 forks, four open issues/PRs combined and last push at 2026-12-16T04:57:15Z. These are time-sensitive activity indicators, not safety evidence. The reviewed commit has that same timestamp. The source was publicly accessible without an account and canonical URL deduplication found no prior review. [M1]

The inspected `.github/workflows/cli-artifacts.yml` is a manually dispatched, exact-master-SHA artifact build across six platform lanes. It pins action revisions, disables persisted checkout credentials and includes signing/receipt work. It is not by itself proof of a passing regression suite. The five most recent Actions records returned included two successful older runs, two failed older runs and one with no conclusion; none used the reviewed SHA. No passing CI result for this revision was established. [S14][M2]

The local check script describes native/WASM checks, simulator scenarios, mutation canaries and a full gate. Its unit-test stage explicitly selects eight crates; its comment warns that many crates disable library test targets, so a bare `cargo test` is not a meaningful universal gate. Gate recovery simulations and parity tests are present. These are valuable test mechanisms inspected as source, not tests run or certified in this review. [S15]

## Comparison

| Option | Best reason to choose it | Tradeoff versus Nanocode |
|---|---|---|
| [OpenAI Codex](https://github.com/openai/codex) | Official OpenAI coding-agent integration and its own documented permission workflow | Narrower provider focus; do not assume equivalent cross-provider durability/composition |
| [Pi](https://github.com/badlogic/pi-mono) | Prefer a smaller extensible agent surface and simpler ownership | Nanocode targets a broader durable runtime/remote-device/payment stack; verify needed features rather than benchmark rhetoric |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Explicit application graph and checkpoint-driven workflows | More application assembly; not a substitute for shell isolation or native coding-tool policy |

These are architectural selection alternatives, not fresh security audits or reproduced performance comparisons. Nanocode is most compelling when durable cross-model orchestration and embedding matter more than a minimal operator surface.

## Self-Hosting Notes

Evaluate first in an isolated, disposable environment with no personal credentials or paid wallet, then deliberately provision the minimum tools and provider access. Decide whether you need native processes or virtual workspace execution; test the selected sandbox fail-closed behavior, network policy and resource limits before trusting it. Do not treat a remote Hand as less sensitive than an SSH-capable worker.

Pin a source revision or verify a release’s artifact chain rather than piping an unreviewed moving installer into a shell. The project’s `nc` alias shadows netcat; the README documents opting out. A source build requires the declared Rust 1.97 toolchain and a large workspace, while cloud/WASM operation requires companion bindings and explicit durable storage. This review executed neither installer nor build. [S1][S2][S3][S14]

Before unattended use, prove recovery at the external-effect boundary, restore from backup, bound subagent/model spend separately from payment deposits, and audit credential access plus telemetry. Those are acceptance gates, not claims of defects already exploited.

## Evidence

All source citations below are pinned to the reviewed commit. Companion projects and benchmark links were not acquired or executed.

- **S1:** [README.md](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/README.md).
[S1]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/README.md
- **S2:** [crates/README.md](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/README.md).
[S2]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/README.md
- **S3:** [Cargo.toml](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/Cargo.toml).
[S3]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/Cargo.toml
- **S4:** [crates/runtime/tool-host/src/effects.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/tool-host/src/effects.rs); [crates/runtime/gates/src/effects.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/gates/src/effects.rs).
[S4]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/tool-host/src/effects.rs
- **S5:** [crates/integrations/agent-host/src/gate_sessions.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/agent-host/src/gate_sessions.rs).
[S5]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/agent-host/src/gate_sessions.rs
- **S6:** [crates/runtime/gates/src/open.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/gates/src/open.rs).
[S6]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/gates/src/open.rs
- **S7:** [crates/runtime/subagents/src/authority.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/subagents/src/authority.rs); [crates/runtime/subagents/src/policy.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/subagents/src/policy.rs).
[S7]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/subagents/src/authority.rs
- **S8:** [crates/integrations/sandbox/src/run.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/sandbox/src/run.rs); [crates/integrations/agent-host/src/lib.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/agent-host/src/lib.rs).
[S8]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/sandbox/src/run.rs
- **S9:** [crates/integrations/process/src/process.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/process/src/process.rs).
[S9]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/process/src/process.rs
- **S10:** [crates/integrations/tool-runtime/src/attachment/pool.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/tool-runtime/src/attachment/pool.rs).
[S10]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/tool-runtime/src/attachment/pool.rs
- **S11:** [crates/integrations/mpp/src/payer.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/mpp/src/payer.rs); [crates/integrations/mpp/src/session.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/mpp/src/session.rs).
[S11]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/mpp/src/payer.rs
- **S12:** [crates/backends/claude/client/src/claude_code.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/backends/claude/client/src/claude_code.rs); [crates/backends/codex/client/src/auth/chatgpt.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/backends/codex/client/src/auth/chatgpt.rs).
[S12]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/backends/claude/client/src/claude_code.rs
- **S13:** [crates/integrations/telemetry/src/genai.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/telemetry/src/genai.rs).
[S13]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/integrations/telemetry/src/genai.rs
- **S14:** [.github/workflows/cli-artifacts.yml](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/.github/workflows/cli-artifacts.yml).
[S14]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/.github/workflows/cli-artifacts.yml
- **S15:** [scripts/check](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/scripts/check); [bin/nc-build/src/check.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/bin/nc-build/src/check.rs); [crates/runtime/gates/tests/cells_parity.rs](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/runtime/gates/tests/cells_parity.rs).
[S15]: https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/scripts/check
- **M1:** [Anonymous repository metadata](https://api.github.com/repos/nanocodexyz/nanocode); [releases](https://api.github.com/repos/nanocodexyz/nanocode/releases?per_page=5), observed 2026-12-16.
[M1]: https://api.github.com/repos/nanocodexyz/nanocode
- **M2:** [Actions records](https://api.github.com/repos/nanocodexyz/nanocode/actions/runs?per_page=5), observed 2026-12-16; [latest returned run](https://github.com/nanocodexyz/nanocode/actions/runs/45000275424), without a conclusion at retrieval.
[M2]: https://api.github.com/repos/nanocodexyz/nanocode/actions/runs?per_page=5

## Licensing and Attribution

The workspace declares `MIT OR Apache-2.0`, matching the two root license files; GitHub’s single Apache label is incomplete. MIT requires retaining the copyright and permission notice; Apache adds its own notice and patent terms. The CLI notice identifies Apache-licensed Tact-derived portions and Oniguruma/rust-onig terms, so the top-level dual license does not erase bundled obligations. No upstream code was extracted into this review.

**Attribution:** Nanocode Contributors, nanocodexyz/nanocode. [LICENSE-MIT](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/LICENSE-MIT) · [LICENSE-APACHE](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/LICENSE-APACHE) · [bin/nanocode/NOTICE.md](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/bin/nanocode/NOTICE.md) · [crates/tui/NOTICE.md](https://github.com/nanocodexyz/nanocode/blob/217e037f7f57de4a8bcc052fb97a5f1bec06b101/crates/tui/NOTICE.md).
