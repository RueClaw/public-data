# Omadive (webmatze/omadive)

**Repo:** https://github.com/webmatze/omadive
**License:** MIT; retain copyright and permission notices when reusing substantial code.
**Reviewed:** 2026-12-24 (UTC)
**Revision:** `57f6b9e4bd447b3b34d2359eac3e3510c6f2d328` (default-branch checkout; source commit dated 2026-12-20). Scope: README, license, manifests/lockfile, CLI/config, agent/daemon/live, providers/audio, registry and desktop/vision/pointer/motor/coding tools, tests and CI.
**Release:** latest published release observed: `v0.2.0`, published 2026-12-20, peeled tag `86e06ccc59108ad220201165c5fbe1ca6671101a`; not the reviewed HEAD.
**Verification:** static source review only; no upstream install, execution, tests, device access, model downloads, service probes or inference calls. Public GitHub metadata and CI status checked anonymously.
**Stack:** Python ≥3.11, asyncio, Pydantic, Google GenAI, MCP/Starlette/Uvicorn, provider HTTP/WebSocket adapters; Hyprland Lua IPC, Omarchy CLI, Quickshell QML, PipeWire, AT-SPI, grim and Wayland virtual pointer.
**What it is:** voice/text desktop automation and an MCP desktop-tool server for an Omarchy/Hyprland session.

## Verdict

⚠️ **Interesting — a thoughtful native desktop control plane, not a uniform permission sandbox.** The local phrase router, shared tool registry, explicit HTTP authorization and pinned handoff targets are useful engineering. Adopt only in a low-sensitivity test desktop after choosing data destinations and action permissions explicitly: read-only and dry-run still permit observation, ordinary input is not confirmation-gated by default, and abort cannot undo completed actions. [1][1] [2][2] [3][3] [4][4] [5][5] [6][6] [7][7]

## What it does well

- **Fast path without a second safety implementation.** Recognized text and custom macro actions skip the snapshot/LLM round trip but pass through the same `_gate_and_execute_tool` used by model-planned actions and live tool batches. Macros stop on the first failed tool and obey the step cap. STT-produced text can use this route; native Gemini audio does not. This supports a zero-planner-call claim for matched text, not a measured end-to-end voice latency claim. [1][1] [2][2] [8][8]
- **Native controls before pixel coordinates.** Hyprland state and Lua dispatch handle windows/workspaces; AT-SPI and screen capture supply in-app context. A successful dispatch is not evidence that a model chose the correct window or that an app completed the intended task. Accessibility-first is a prompt instruction, not a mandatory precondition for every click. [1][1] [5][5] [9][9]
- **Meaningful HTTP admission controls.** CLI HTTP defaults to loopback and read scope, requires a Bearer token, rejects browser Origin headers, applies a loopback Host policy, and requires TLS certificate/key arguments for non-loopback listeners. Control scope and destructive authorization are explicit; HTTP does not inherit permissive-mode destructive access. This is stronger than an unauthenticated desktop endpoint, but read scope includes screenshots and accessibility content. [3][3] [4][4] [5][5]

## Permission boundaries by entry point

| Entry point | Enforced behavior | Important boundary |
|---|---|---|
| Text CLI / daemon / transcribed voice | Shared confirmation gate; destructive tools prompt in standard mode; no handler means refusal | Pointer confirmation defaults false; typing/keys are ordinary actions even when the target application makes them consequential |
| Local phrases / macros | Same gate, step cap, stop on failed action | A macro is sequential, not atomic; earlier successful effects remain |
| Native audio / live | Native audio uses model planning; live calls the same gate and has cancellation/step limits | Microphone/provider transmission is separate from desktop-action confirmation |
| MCP stdio | Registry dry-run/destructive checks; CLI blocks configured confirmation tools unless explicitly authorized/permissive | No interactive local approval callback; launching client is a powerful local principal |
| MCP HTTP | Bearer authentication, read/control risk scope, explicit destructive flag, configured blocked tools | Authorization is server-level, not per-tool human approval; read is not confidential |
| Coding handoff | Destructive classification; resolve agent and directory before approval; reject ambiguous project detection | Launched interactive child is detached; its permissions, provider use and later effects are outside the originating loop |

Sources: agent, config, CLI, live, MCP and coding implementation. The registry itself is a lower-level API and defaults `allow_destructive=True`; callers, not the registry alone, supply the full policy. JSON schemas describe tools, while execution calls handlers directly rather than performing universal JSON-schema validation. [1][1] [2][2] [3][3] [4][4] [6][6] [7][7]

The daemon socket is mode 0600. Its confirmation command can approve the pending request without an ID; the ID, when supplied, is checked. The documentation calls this hardware-gated, but the inspected mechanism is a local UI/CLI approval channel, not proof of a physically present human or isolation from other same-user software. Treat the whole user session as the trust boundary. [6][6]

## Worked failure: dry-run is not a privacy mode

Ask a model to inspect the screen while dry-run is enabled. The registry suppresses non-READ tools, but `capture_screen` and `get_ui_elements` are READ and execute normally. Screenshots can be returned to the model or MCP client; the default active-window capture falls back to the focused monitor when no usable active-window geometry exists. Therefore “no click happened” does not imply “no information left the machine.” [1][1] [3][3] [5][5] [7][7]

`--show` is different again: pointer tools get preview flags and can display overlays; a vision-motor preview still starts a worker session and sends captured frames for proposed actions. It avoids actuation, not observation or networking. Also, the model loop can send an optional completion notification outside the guarded tool path when `notify_on_action` is enabled, including after simulated actions. It is false by default. [1][1] [10][10]

## Data movement and retention

- PTT is the default activation mode; VAD/wake-word and live modes change microphone behavior. Local transcription followed by a matched phrase can avoid LLM planning. Gemini native-audio mode sends audio plus desktop context to the configured provider; model-planned text includes live window/workspace metadata and recent session memory. Live mode streams audio and can accept on-demand screen frames. [1][1] [2][2] [6][6] [8][8]
- Screenshot bytes are captured through temporary files and returned as transient media; AT-SPI text is model/client-readable context. This is not a guarantee against provider retention. External provider and motor-worker retention policies were not audited. [3][3] [5][5] [10][10]
- Audit logging is on by default: command, reply, errors and per-action status are retained. File mode is tightened to 0600; rotation defaults to 5 MiB with three backups, not a time-based deletion policy. MCP redacts text arguments for typing and clipboard commands, but this is not general sensitive-data scrubbing; normal agent command/reply text remains. Session memory defaults to six turns. [2][2] [11][11]
- “100% offline” is a configuration possibility, not the default or an enforced network prohibition. Provider, STT, live audio, optional spoken replies, coding agents and motor endpoints must all be local and already provisioned. Auto-discovery can select network endpoints; a Tailnet worker is remote even if privately reachable. Outbound motor HTTP/WebSocket settings do not inherit the inbound MCP server TLS requirement. [8][8] [10][10]

## Cancellation, shell and target handling

The shared subprocess helper uses argv execution and terminates process groups on cancellation/timeouts. Pointer/motor code checks takeover and releases held buttons; daemon abort cancels active work. These are containment mechanisms for unfinished work, not transaction rollback. A submitted keystroke, completed click or already launched detached coding session can outlive the point at which the controlling turn stops. [6][6] [7][7] [10][10] [12][12]

App launching uses an XDG desktop-entry index, rejects shell-like requests and quotes parsed launch arguments; Lua strings are escaped. Coding handoff uses allowlisted CLI names and argv, resolves explicit directories and rejects ambiguous detected repositories. These reduce accidental shell/path reinterpretation, but installed desktop entries and PATH-resolved programs remain trusted local inputs. Handoff approval pins the directory/name, not an immutable executable image. The implementation warns that the Omarchy agent launcher enables auto-approval; direct CLIs are preferred but Omarchy remains an auto-mode last-resort fallback. No handoff was executed. [9][9] [12][12]

## Installation and operational fit

The README targets Omarchy with Hyprland 0.55+ Lua API and several external desktop executables. This is not a generic Linux, X11 or cross-platform control service. Python CI is not compositor compatibility certification. The project has a committed lockfile and a checksummed release-install path; we did not download release binaries/models or validate installation on a desktop. [8][8] [13][13]

Setup preserves an existing `.env` and an existing plugin path, and prints keybind instructions rather than rewriting Hyprland config. But explicit `install-plugin` replaces its target directory, and `setup --install-service` overwrites the service unit rather than merging customizations. Back those up first. Removal is a documented manual sequence: plugin, service, CLI/source, optional config/log deletion and manual keybind removal—not a tested reversible installer. [4][4] [8][8]

## Maturity and evidence

As observed 2026-12-24, public API metadata reported creation on 2026-12-15, last push on 2026-12-22, 3 stars, 0 forks and 1 open issue/PR combined. These are a young-project snapshot, not quality scores. GitHub marks the repository as non-fork. No OpenDive attribution/reference was found in the inspected source; this establishes neither shared lineage nor absence of copied ideas. Treat Omadive and OpenDive as separately reviewed projects, not assumed relatives. The README’s third-party commercial-product comparison is not independently substantiated here and is not used as evidence. [8][8] [14][14]

The CI workflow runs pytest and CLI/manifest smoke checks on Python 3.11–3.13. The public run for the exact reviewed SHA reports success. Tests include deterministic phrase positives/fallthroughs, safety/MCP, provider, pointer, audio/live and coding-handoff fixtures. These are valuable regression evidence, not our own execution, hardware trials, adversarial assurance or a desktop success-rate benchmark. The inspected fast-path evaluation file tests routing behavior; it does not independently establish the README’s under-30-ms real-world voice/action latency. [13][13] [15][15]

## Comparison and first experiment

For one fixed action, keep an ordinary Hyprland keybind: fewer moving parts, no model interpretation. Omadive becomes interesting for multi-step native workflows and exposing an existing desktop session to a trusted MCP client. For coding, direct agent CLI use retains clearer ownership of the task lifecycle; Omadive adds convenience and target detection, not a stronger sandbox. These are operational tradeoffs inferred from the implementation, not comparative performance measurements. [1][1] [9][9] [12][12]

A bounded first experiment, **not performed in this review**: in a disposable desktop with no sensitive windows, configure a harmless custom phrase mapping only to workspace switching, inspect its dry-run result, then verify the real workspace change. Expect no planner call for the matched phrase. Separately test an unmatched phrase with outbound networking disabled to reveal fallback dependencies; do not interpret dry-run as blocking capture or egress.

## Evidence

All source links below are pinned to the reviewed SHA unless explicitly metadata/release/CI.

[1]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/agent.py
[2]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/config.py
[3]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/mcp_server.py
[4]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/cli.py
[5]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/tools/vision.py
[6]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/daemon.py
[7]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/tools/registry.py
[8]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/README.md
[9]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/tools/hyprland.py
[10]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/motor.py
[11]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/audit.py
[12]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/tools/coding.py
[13]: https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/.github/workflows/ci.yml
[14]: https://api.github.com/repos/webmatze/omadive
[15]: https://github.com/webmatze/omadive/actions/runs/50667973454

- [Release v0.2.0](https://github.com/webmatze/omadive/releases/tag/v0.2.0)
- [Routing evaluation source](https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/tests/test_fast_path_and_evals.py)
- [Provider selection](https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/providers/factory.py)
- [Live execution](https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/src/omadive/live.py)
- [License](https://github.com/webmatze/omadive/blob/57f6b9e4bd447b3b34d2359eac3e3510c6f2d328/LICENSE)

**Attribution:** webmatze/omadive, MIT. This review and its illustrative guide are independent analysis, not an upstream endorsement.
