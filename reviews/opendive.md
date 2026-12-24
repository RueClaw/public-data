# OpenDive (elreco/opendive)

**Repo:** https://github.com/elreco/opendive

**License:** MIT; retain the copyright and permission notice when reusing substantial code. The license credits Saad Kamal and Opensky contributors; dependencies, models and services have separate terms.

**Reviewed:** 2026-12-24 (UTC)

**Revision:** 085b5f22dc96d67f51d094c4ba2211859b2b8ef4, main; release v1.11.14 targets this revision, published 2026-12-24 at 18:00:06 UTC. Scope: application control/provider paths, security documentation, tests, packaging and CI.

**Verification:** Independent static source review. No upstream code, tests, installers, models, media or live desktop/provider sessions executed. Public CI status checked separately; original guide rendering checked separately.

**Stack:** JavaScript, Electron, Cua Driver/MCP, OS accessibility and capture integrations, provider adapters.

**What it is:** A desktop companion that turns text or voice requests into local commands, model-planned desktop actions or visual guidance.

## Verdict

⚠️ **Interesting: unusually explicit action accounting, but supervised use only.** The strongest design is not voice control: it is the separation between an action being sent, an observed predicate passing and a task actually being complete. Shared local checks, observation-bound MCP permissions and partial-batch reporting deserve study. They do not make a signed-in desktop safe for unattended model control. Dry run is an input boundary, not a privacy boundary; a reviewed batch is not a transaction. See the [interactive field guide](opendive.html).

## What It Is

The Electron main process owns dispatch and approval; provider adapters produce plans, and Cua supplies standard desktop input and native window tools. Built-in commands can avoid a model entirely. Drive targets foreground work; Background binds a selected window; Dry run previews proposed actions; Guide uses a separately validated annotation actuator. These modes have different boundaries, not just different UI labels. [[dispatcher](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js); [adapter selection](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/agent.js); [Guide validator](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/guide.js)]

The source offers cloud/API, local-vision, live voice and Codex-mediated paths. This review verifies OpenDive's integration code, not provider availability, account eligibility, model quality or the README's competitor comparisons. The optional live-video path delegates transcribed tasks back into the existing agent. [[app/agent.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/agent.js); [app/live-video.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/live-video.js); [live task dispatch](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L2948-L3015)]

## Stack and architecture

| Layer | Implementation and consequence |
|---|---|
| UI | Electron renderer/preload; main-created windows enable sandbox and context isolation, deny navigation and new windows. This is not a sandbox around the controlled desktop. |
| Planning | Provider adapters selected in agent.js; local models do not receive the expanded native catalog there. |
| Execution | main.js → shared Guard and dispatcher → cua-actions validators → Cua Driver 0.85.0. |
| State | In-memory Journal, pending-plan and recovery records; “sent,” “verified,” “unconfirmed” and remaining work are distinct. |
| Integration | Separate stdio MCP server; no HTTP listener in that module. |

Evidence: [package.json](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/package.json), [window construction](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L3428-L3455), [app/agent.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/agent.js), [app/tasks.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/tasks.js), [app/mcp-server.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/mcp-server.js).

## Key findings

### 1. Approval is enforced locally—but its scope is configurable

Guard defaults to the all/sensitive-action policy and explicitly keeps MCP and permission-only requests outside automatic approval. “Never ask” maps to automatic mode and deliberately skips built-in action review. Click-only and consequential-action modes are weaker than the default; consequential classification relies on local labels and context, not proof of intent. Exact local commands also have a different, less-interactive path. A model cannot simply attach a confirmed flag to confer permission. [[Guard policy](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/controls/guard.js#L25-L133); [app/controls/cost.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/controls/cost.js); [SECURITY.md](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/SECURITY.md)]

The native tool wrapper calls the review callback before dispatch, including reads whose text can expose application content. Advanced/manual-only tools are filtered. Model paths converge on the main dispatcher rather than each provider implementing its own approval UI. The Codex adapter requests an ephemeral read-only thread, disables shell/apps/web search flags and rejects unsupported server requests; its internal approvalPolicy is “never,” so OpenDive's own tool gate—not that string—is the relevant desktop control boundary. These are code-level configurations, not an independently verified guarantee about the external CLI. [[native dispatch](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L2014-L2080); [shared callbacks](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L2700-L2745); [tool restriction and review](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/cua-actions.js#L728-L828); [process and request restrictions](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/codex.js#L50-L111); [thread setup](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/codex.js#L236-L263)]

### 2. One approved sequence can contain 64 steps; failure does not roll it back

run_steps validates a single named target or exact PID/window pair, rejects mixed selectors, coordinates and drags in native sequences, and bounds the sequence at 64 actions. Delivery mode is set according to foreground/background context; a final accessibility observation is requested without a screenshot. Approval covers the whole call, not a fresh dialog for every internal step. [[batch validation](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/cua-actions.js#L518-L622); [declared schema](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/driver-tools.js)]

**Worked failure:** approve “type a draft, click Save, check Saved.” Typing can succeed and Save can fail or produce an ambiguous observation. Stop prevents pending work where possible, but cannot erase the draft or undo an already dispatched Save. OpenDive preserves uncertainty and discourages replay instead of reporting the whole batch as safely cancelled. The direct stdio run_steps path explicitly terminates its own driver process on abort/timeout to reduce delayed-input risk; embedded-host behavior differs. This is careful cancellation engineering, not atomic execution. [[abort handling](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/cua.js#L420-L447); [batch report checks](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/cua-actions.js#L848-L928); [uncertain outcomes](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/turn-result.js)]

### 3. Dry run and Guide block action paths, not observation egress

The dispatcher returns a simulation result before execution; manual tools are also disabled in simulation. Guide replaces the actuator with a renderer-only annotation validator and rejects desktop mutation. Neither mode means that screenshots, prompts or speech stay on the machine: planning/capture can precede dispatch. Do not use Dry run as a confidential-data test with a hosted connection. [[manual boundary](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L240-L260); [simulation boundary](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L1818-L1833); [app/guide.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/guide.js); [sharing disclosure](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/SECURITY.md)]

### 4. A local model is only one part of the privacy configuration

| Surface | Static finding | Operational consequence |
|---|---|---|
| Screen and speech | Live renderer mute disables audio tracks; screen capture has its own lifetime. Stop closes tracks/session. The optional live offer requests store:false. | Muting is not stopping screen sharing; store:false is a request, not an audit of provider retention. |
| Model routes | Local vision, Codex, gateway and live adapters receive different mixtures of text, frames, audio and tool results. | Review the selected route; do not infer offline operation from a local speech recognizer. |
| Spoken replies | Optional cloud reader sends reply text for speech synthesis, including text a local model may have derived from the screen. | Local inference plus cloud reading is not all-local processing. |
| Browser | Opt-in connection to an existing browser can expose its signed-in profile through debugging; text and field values can reach the model. | Prefer a disposable browser/profile with sample data. Stop is not proof remote debugging was disabled. |
| Local retention | Journal caps at 50 entries and records action types/timings rather than raw arguments. Preferences/custom notes are persistent; keys use safeStorage and refuse Linux basic_text. | Minimal activity history is not a complete record of all data held by connected programs, clipboard managers or providers. |

Evidence: [mute](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/bar.js#L129-L135), [stop cleanup](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/bar.js#L360-L385), [app/live-offer.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/live-offer.js), [app/reader.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/reader.js), [app/browser.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/browser.js), [journal](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/tasks.js#L1-L135), [app/providers.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/providers.js), [browser, retention and sharing disclosures](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/SECURITY.md). Temporary MiniCPM media and external Codex/provider logging are disclosed by the author; their cleanup/retention was not independently tested.

### 5. MCP has a stronger review boundary, not stronger client identity

The separate stdio server serializes requests, issues an observation token with a 30-second expiry, consumes it before an action, pauses on Stop and requires reviewed resume. main.js explicitly requests consent to share the full primary screen with a client that might forward it remotely. Guard's automatic mode excludes MCP. This is useful least-authority design, but the client and same-user environment remain trusted: stdio is not an authenticated remote service, nor does it constrain what the client does with an approved image. [[app/mcp-server.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/mcp-server.js); [MCP desktop adapter](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L3456-L3569); [mandatory approval exception](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/controls/guard.js#L107-L117)]

### 6. Freshness checks reduce mistakes; they cannot prove semantic success

The foreground path binds focus before opening approval and rechecks it before input. Guard compares observed controls/fields and images, refuses stale targets and asks for another observation. Named window tools avoid relying solely on whichever window happens to have focus. There is still a changing external application between observation and actuation; these checks are not an OS transaction. [[focus binding](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/main.js#L2249-L2324); [observation and field checks](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/controls/guard.js); [window binding](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/workspace.js)]

verify_state requires stable, complete, satisfied predicates; run_steps checks missing/truncated reports and expected observations. turnOutcome intentionally uses “Reply received” rather than inferring task success from model prose. A predicate proving “Saved” is visible still proves only that predicate, not every goal or downstream effect. Source tests cover stale MCP observations, interruption, uncertain results and completion gaps; these tests were read, not executed here. [[verification](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/cua-actions.js#L828-L928); [app/turn-result.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/turn-result.js); [test/turn-outcome.test.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/test/turn-outcome.test.js); [test/mcp-server.test.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/test/mcp-server.test.js); [test/control-guard.test.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/test/control-guard.test.js)]

## Maturity, packaging and platform reality

Public metadata at review time showed 147 stars, 22 forks and six open issues; these are discovery signals, not assurance. [Release v1.11.14](https://github.com/elreco/opendive/releases/tag/v1.11.14) targets the pinned commit. Source package.json still says 1.11.6: the release workflow applies the selected version during packaging. Do not mistake that mismatch for proof the release is unrelated. [[package.json](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/package.json); [release version injection](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/.github/workflows/desktop-downloads.yml#L80-L89)]

[CI run 51636519106](https://github.com/elreco/opendive/actions/runs/51636519106) reports success for this SHA. Its workflow includes dependency/signature audits, source tests, fixture benchmarks, Electron smoke, MCP checks, packaging and native input checks across Windows/macOS/Linux jobs. The job API reports all three desktop jobs and all six package targets successful, plus checksum verification; the separate verify/windows and verify/mac jobs were skipped. Release configuration covers six OS/architecture targets. This is public CI evidence, not tests performed by this reviewer, and synthetic fixtures are not a measured success rate on arbitrary applications. [[.github/workflows/ci.yml](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/.github/workflows/ci.yml); [.github/workflows/desktop-downloads.yml](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/.github/workflows/desktop-downloads.yml)]

Platform support is qualified: macOS needs accessibility/capture grants; Windows protects elevated windows; Linux has X11, Hyprland and GNOME-specific paths. The niri/Sway experiment disables models and voice and permits only a small local-command subset. Linux CI's virtual X11 and package checks do not establish parity across every Wayland compositor or multi-monitor layout. [[app/permissions.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/permissions.js); [app/wayland.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/wayland.js); [docs/linux.md](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/docs/linux.md)]

Cua runtime packaging pins a version and checks recorded archive hashes; updater logic restricts expected release assets and validates manifest version/names/digests. These protect integrity relative to trusted metadata, not independence from a compromised publishing account. The author discloses unsigned Windows GitHub installers and ad-hoc signed, non-notarized macOS downloads. This review did not download or attest a release binary or verify Store provenance. [[scripts/cua-package.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/scripts/cua-package.js); [app/updates.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/updates.js); [download disclosures](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/README.md); [update trust limits](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/SECURITY.md)]

## Comparison and fit

This is a comparison of mechanisms, not a third-party product benchmark:

| Need | Better fit within the reviewed design | Tradeoff |
|---|---|---|
| Explain where to click | Guide | Annotations still depend on fresh observations and model accuracy. |
| Preview proposed edits | Dry run | No action dispatch, but not zero data egress. |
| Predictable repeated workflow | Explicit local commands/workflows | Less model ambiguity; still inspect trusted templates and target effects. |
| Adaptive work in one app | Background, default approval, short native batches | Requires supported background controls; accessibility text may leave the host. |
| Coding-client desktop access | Separate MCP | Explicit observation/action consent; client can retain or forward approved data. |
| Unattended work on sensitive accounts | Avoid | Review policy, desktop privilege, external model trust and incomplete verification compound. |

Evidence: [app/guide.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/guide.js), [app/workflows.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/workflows.js), [app/workspace.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/workspace.js), [app/mcp-server.js](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/app/mcp-server.js). No claims about OpenAI Skydive or competing products were adopted from the README.

## First experiment and limits

A future operator-controlled experiment should use a disposable desktop, a blank local editor, the default approval policy and no sensitive accounts. Preview a draft edit, then separately approve a short real edit; interrupt after the first change and inspect the document before continuing. Expected observation: an already sent edit remains, and uncertain completion calls for inspection rather than blind replay. This experiment was **not performed**; the field guide is an illustrative state model, not an OpenDive emulator.

The independent verification here is static source tracing and original guide testing. No upstream installation, test suite, model call, audio playback, account access, browser-profile connection or desktop-control probe was performed. Public CI is reported separately. No exhaustive security audit or guarantee of cross-platform behavior is implied.

---

**Attribution:** elreco/OpenDive contributors; derived from Opensky. MIT license copyright: Saad Kamal and Opensky contributors. [Pinned license](https://github.com/elreco/opendive/blob/085b5f22dc96d67f51d094c4ba2211859b2b8ef4/LICENSE). Original review and diagram; no upstream media embedded.
