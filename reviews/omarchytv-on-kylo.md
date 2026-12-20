# OmarchyTV-on-kylo (ekollof/OmarchyTV-on-kylo)

**Repo:** https://github.com/ekollof/OmarchyTV-on-kylo
**License:** No repository-wide license found; third-party components carry separate notices. Public visibility is not a general reuse grant.
**Reviewed:** 2026-12-20 (UTC)
**Revision:** c0671f72fb363dedffceaaa06d2e5363f734dc4d — sampled native core, frontend, source/display boundaries, supervisor, build/test definitions and public documentation.
**Verification:** Static review only. No upstream builds, tests, installers, firmware downloads, binary execution, device access or deployment.
**Stack:** C11, dynamically loaded modules, Unix-domain IPC, SQLite, embedded Lua, ARM/glibc vendor HAL; a separate HTML/JavaScript launcher reference.
**What it is:** A hardware-specific effort to replace the Aurora TV userspace on Vestel MB230 / Telefunken D65U546A firmware 0.51.52.3, with a native OmarchyTV-style interface.

---

## Verdict

📚 **Study the modular implementation; do not treat it as a deployable TV replacement.** There is substantial native code, including an actual Omarchy frontend, not merely a concept or web skin. But loader success, submitted frames and component regressions do not establish independent cold startup, working recovery on real hardware, or complete television behavior. The missing project-wide license and dependence on fixed vendor binaries are additional adoption gates. [README](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/README.md), [native UI](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/modules/ui_omarchy/ui_omarchy.c), [build](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/Makefile).

## What It Is

The project targets a particular board, model and firmware, not arbitrary Telefunken televisions, Android TV devices or a general-purpose Linux desktop. Its goal is vendor-behavior compatibility without telemetry/advertising, then a native Omarchy-style experience. This is a stated goal, not an independently verified privacy or parity result. [Scope](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/README.md).

The latest code is ahead of parts of its overview documentation: the native frontend already defines home, sources, apps, settings and other screens and draws through the UI engine. Conversely, historical documentation includes smaller module inventories and older ABI snapshots. Treat dated reports as evidence of the specific build and test they describe, not an acceptance certificate for current HEAD. [UI implementation](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/modules/ui_omarchy/ui_omarchy.c), [architecture](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/docs/ARCHITECTURE.md), [runtime check](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/docs/RUNTIME-CHECK.md).

## Stack and Architecture

| Layer | Implementation and boundary |
|---|---|
| Host | C event loop, service registry and owned module lifecycle |
| Extensibility | Shared-object modules with ABI validation, service holds and state handoff |
| Control | Local Unix socket and stdin commands; bounded nonblocking client queues |
| UI | Native canvas/UI-engine frontend; browser launcher retained separately as a reference |
| State and scripting | SQLite-backed services; embedded Lua with restricted libraries |
| Hardware | ARM/glibc target linked to a fixed vendor HAL; host/ARM-stub builds are different test environments |
| Recovery | Separate supervisor observing heartbeat and initial presentation receipts |

Evidence: [openaurora/Makefile](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/Makefile), [openaurora/core/module.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/module.c), [openaurora/core/control.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/control.c), [openaurora/modules/ui_omarchy/ui_omarchy.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/modules/ui_omarchy/ui_omarchy.c), [openaurora/third_party/lua/ORIGIN.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/third_party/lua/ORIGIN.md), [openaurora/tools/boot/oa-supervise.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tools/boot/oa-supervise.c).

### Native UI is real; hardware acceptance remains separate

The frontend owns native screens and key semantics and uses UI-engine drawing rather than running HTML inside a browser. Its source-event subscriber updates external-source state and requests an on-screen source overlay. A concrete path is therefore: source event → frontend state/overlay → native UI rendering. That establishes code wiring, not visible HDMI video or audible sound. The source module also contains readiness/mute state handling; the reviewed commit specifically changes HDMI hidden-plane recovery. That is evidence of ongoing integration work, not a demonstrated fix on every unit. [openaurora/modules/ui_omarchy/ui_omarchy.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/modules/ui_omarchy/ui_omarchy.c), [openaurora/modules/source/source.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/modules/source/source.c), [reviewed commit](https://github.com/ekollof/OmarchyTV-on-kylo/commit/c0671f72fb363dedffceaaa06d2e5363f734dc4d).

### Reload safety is not binary rollback

The loader checks module identity/ABI; the lifecycle tracks dependencies and service holds. Reload saves a bounded state blob, unloads the old module, loads the replacement, restores state and resumes the appropriate lifecycle. If loading or restoring the replacement fails after unload, the old executable is not automatically reinstated. Cleanup of a rejected candidate is useful, but is not a transaction that restores the previous binary. This distinction matters for privileged, device-owning modules. [openaurora/core/module.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/module.c).

### Local control is an administrative trust boundary

The control implementation bounds queues, handles partial output and avoids unlinking a live listener or unrelated regular file. However, its socket setup does not itself set explicit socket permissions or check peer credentials, and the inspected main entry point does not set a dedicated umask. Effective access therefore depends on the launching environment and filesystem permissions. Keep this administrative interface restricted; do not infer remote-service authentication or expose it through a generic network bridge. Modules execute inside the host process rather than a security sandbox. This is a static deployment-boundary observation, not an exploit validation. [openaurora/core/control.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/control.c), [openaurora/core/main.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/main.c), [openaurora/core/module.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/core/module.c).

## Evidence Versus Claims

| Evidence | What it supports | What it does not establish |
|---|---|---|
| Runtime preflight | Metadata, ABI and loader dependency compatibility for the checked files | Module initialization, working drivers or screen output |
| Heartbeat | Dispatch loop is making progress | Responsive controls, audio, correct image or full UI health |
| First-presentation receipt | Initial presentation path acknowledged a frame | Physical panel scanout or continued correct rendering |
| Host/stub and recorded ARM regressions | Coverage for particular contracts and environments | Current complete firmware/hardware acceptance |
| Native frontend source | Screens, drawing and event wiring exist | Complete feature parity or daily-use stability |

Sources: [openaurora/docs/RUNTIME-CHECK.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/docs/RUNTIME-CHECK.md), [openaurora/docs/RECOVERY.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/docs/RECOVERY.md), [openaurora/README.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/README.md), [openaurora/tests/recovery.py](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tests/recovery.py). The project itself makes several of these distinctions unusually clearly; the review preserves them rather than converting historical pass reports into fresh results.

## Recovery and Deployment Risks

The separate supervisor is a sensible failure-containment choice: a blocked module callback cannot keep its independent deadline from advancing. Default source constants allow 75 seconds for startup, use a 5-second heartbeat timeout and clear the failure streak after 30 healthy seconds. The fallback path terminates the child process group, reaps the child and attempts to return control to the vendor UI. Failure counting can disable repeated native attempts. These are source-level properties, not live recovery results. [openaurora/tools/boot/oa-supervise.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tools/boot/oa-supervise.c).

Recovery is conditional. Current code has both an externally fed watchdog mode and a mode that refuses vendor fallback; the older recovery overview does not describe all of these branches. The normal path disables the watchdog during the native run. A healthy heartbeat cannot diagnose a wrong image, unusable controls or missing audio; a userspace supervisor cannot guarantee recovery from a kernel hang or its own failure. Stub watchdog/fallback tests cannot certify actual MCU behavior. [openaurora/docs/RECOVERY.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/docs/RECOVERY.md), [openaurora/tools/boot/oa-supervise.c](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tools/boot/oa-supervise.c), [openaurora/tests/recovery.py](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tests/recovery.py).

No installation recipe is provided here. Before any separately authorized hardware evaluation, require an exact model/firmware match, a verified recovery plan independent of the experimental UI, consistent core/module ABI, known provenance for every binary and explicit acceptance criteria covering cold boot, standby/resume, input, source switching, audio and rollback. These are review gates, not a claim that this repository currently satisfies them.

## Licensing and Binary Provenance

No root LICENSE/COPYING or general project grant was found in the reviewed tree; GitHub metadata likewise returned no detected license. Lua has an origin record and MIT notices; stb_truetype embeds its own MIT/public-domain alternatives. Those component terms do not license the surrounding project, copied assets or vendor firmware. The build explicitly distinguishes host stubs from the TV's fixed ARM/glibc vendor libraries. Binary artifacts and media are present in the tree, but payload provenance and redistribution rights were not audited and no firmware payloads were downloaded. Resolve these rights before packaging or redistributing; no source or binary extraction accompanies this review. [Tree](https://github.com/ekollof/OmarchyTV-on-kylo/tree/c0671f72fb363dedffceaaa06d2e5363f734dc4d), [openaurora/third_party/lua/ORIGIN.md](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/third_party/lua/ORIGIN.md), [openaurora/common/third_party/stb_truetype.h](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/common/third_party/stb_truetype.h), [openaurora/Makefile](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/Makefile).

## Tests and Maturity

The tree contains 452 paths under openaurora/tests, including helpers and fixtures, not 452 independently passing test cases. The Makefile uses strict C warnings by default and defines host, ARM-stub and TV build modes. Recovery tests explicitly use fake display/watchdog/fallback implementations; module and UI lifecycle tests are also present. These are meaningful engineering signals, but none were executed for this review. No GitHub Actions workflow was present; .github contained FUNDING.yml only. [openaurora/Makefile](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/Makefile), [tests tree](https://github.com/ekollof/OmarchyTV-on-kylo/tree/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tests), [openaurora/tests/recovery.py](https://github.com/ekollof/OmarchyTV-on-kylo/blob/c0671f72fb363dedffceaaa06d2e5363f734dc4d/openaurora/tests/recovery.py), [GitHub directory](https://github.com/ekollof/OmarchyTV-on-kylo/tree/c0671f72fb363dedffceaaa06d2e5363f734dc4d/.github).

Anonymous GitHub metadata retrieved on 2026-12-20: public main branch, 5 stars, 0 forks, 0 open issues/PRs in the combined counter, last push 2026-12-20 01:50:33 UTC; the releases endpoint returned no releases. These describe the hosting snapshot, not quality or maintenance guarantees. [Repository metadata](https://api.github.com/repos/ekollof/OmarchyTV-on-kylo), [releases](https://api.github.com/repos/ekollof/OmarchyTV-on-kylo/releases).

## Comparison

| Choice | Best fit | Tradeoff |
|---|---|---|
| This project | Studying native modular TV userspace on this exact target | Incomplete hardware acceptance, vendor ABI dependency and unclear project-wide reuse rights |
| Original piermark/omarchytv | An Omarchy-style launcher on a platform it supports | Different platform/application model; not a drop-in MB230 Aurora replacement |
| Stock TV UI | Preserving the existing integrated TV behavior | Does not achieve the replacement project's customization goals |
| External HDMI computer/player | Custom interface without replacing TV userspace | Leaves input switching and some television functions with the stock TV |

The original [OmarchyTV upstream](https://github.com/piermark/omarchytv) describes Android TV, webOS and Tizen variants. Its [earlier public review](https://github.com/RueClaw/public-data/blob/main/reviews/omarchytv.md) covers a different repository and older snapshot; do not confuse their licenses or compatibility. The final two rows are architectural alternatives, not tested product recommendations.

## Scope and Limits

Public-source-only, sampled static implementation review. No upstream commands/tests/installers were run; no device, account, network-probing or deployment access was used. Device-access bootstrap, cryptographic protections, key extraction and protection-circumvention research were excluded. No exploit or bootstrap procedures are reproduced. Historical reports were not independently reproduced; binaries, dependency advisories, complete frontend behavior and actual rollback remain unverified.

---

**Attribution:** ekollof/OmarchyTV-on-kylo and the separately credited third-party components. Independent analysis; no general project license inferred.
