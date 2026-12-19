# Omarchy Nap (itscallssh/omarchy-nap)

**Repo:** https://github.com/itscallssh/omarchy-nap
**Author:** Saman Shirdel / itscallssh
**License:** MIT; preserve copyright and permission notices when redistributing substantial source.
**Reviewed:** 2026-12-19 (UTC)
**Revision:** 258f2610bc16a270be57aed9f99a75712fd6d40a; manifest/daemon version **1.5.4**, commit dated 2026-12-05. Whole-repository static scope, focused on daemon, CLI, policy modules, QML/model, service and test sources. No published GitHub release or tag was listed.
**Verification:** Static inspection only. No installation, source execution, tests, benchmarks, device actions, desktop configuration inspection or service changes.
**Stack:** Python standard library; Qt Quick / Quickshell QML and JavaScript; Hyprland, systemd user units, cgroup v2, procfs/sysfs.
**What it is:** An Omarchy bar plugin and user daemon that freezes hidden application cgroups, periodically thaws them, and wakes them on visibility/activity signals. Application scheduling, not laptop suspend or a locker.

## Verdict

⚠️ **Interesting — unusually thoughtful recovery, but not set-and-forget power policy.** Write-ahead records, inode-bound operations, stale-desktop fail-open behavior and guarded uninstall are substantial strengths. Freezing still depends on best-effort activity detection and changes application timing. Consider controlled evaluation on supported Omarchy sessions, not blanket deployment for critical calls, unknown background work or unattended machines.

## What It Is

The control unit is an application cgroup, not a tab or window. All windows must be hidden before ordinary napping; one visible window keeps its shared application awake. Split browser helpers are included only if their unit appears exclusive to that app; mixed units stay awake. Apps outside recognized systemd app units are skipped. [Grouping/freezing](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L1561-L1756).

The five-minute base wait is adaptive by default: return history, CPU, battery and fullscreen focus alter it, with a 60-second floor. Messengers use a separate thaw schedule. The panel exposes reasons, instances/workspaces, wake/pause controls, settings and savings. [Smart policy](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/smart.py).

## Stack and Architecture

| Layer | Implementation and boundary |
|---|---|
| Presentation | QML/components/Model.js; imports Omarchy qs.Commons and qs.Ui, not a generic standalone Qt widget |
| Control | bin/nap sends JSON over an owner-only Unix socket; QML launches it with argument arrays |
| Decision loop | napd.py combines events, periodic snapshots, grouping, activity checks, breathing, accounting and recovery |
| Policy | away.py speaks Wayland idle protocol directly; terminals.py classifies process trees; smart.py learns return gaps; energy.py estimates watts |
| Actuation | Inode-bound directory-handle writes to cgroup.freeze and optional memory.reclaim; Linux permissions enforce authority |
| Lifetime | systemd user service in background.slice, graphical-session lifetime, restart-on-failure after 3 seconds and ExecStopPost recovery |

Evidence: [daemon](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py), [CLI](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/nap), [service](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/systemd/omarchy-nap.service), [panel transport](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/BarWidget.qml#L225-L266).

## Key Features and Findings

### Recovery is a protocol, not just a shutdown handler

Every member path/inode is recorded before a group freeze; record-write failure blocks freezing. Operations open and verify the directory inode, then write relative to that handle, avoiding stale-path operations on replacement units. Failed thaws remain recorded and are retried. Recovery runs at startup and post-stop. Legacy path-only entries require explicit recovery rather than guessing. A failed Hyprland snapshot wakes apps and blocks new freezes. [Bound operations](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L516-L663), [record/recovery](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L1156-L1320), [stale view](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L1842-L1866).

This is not proof of “never leaves anything frozen.” Recovery needs a readable runtime record, working executable/service manager and usable cgroup permissions. The record is session-runtime state, not a cross-reboot database; kernel cgroups also do not survive reboot. No independent watchdog can thaw apps while the daemon hangs but remains alive; the unit has no WatchdogSec or explicit CPU/memory cap. [Service](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/systemd/omarchy-nap.service).

### Missing activity signals are not conservative holds

Protection covers audio, microphone, camera, screen sharing, clipboard, downloads, local servers/VPNs, terminal jobs and known agents. However, missing/failed pactl, pw-dump or ss queries commonly become empty results, not “unknown; keep awake.” A GUI with broken detectors can therefore freeze during important work. Diagnostics warn about absent tools but setup treats them as optional. Terminal recognition is names/process-tree heuristics, not knowledge of every task. [Helpers](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L1039-L1119), [policy gates](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2041-L2206), [terminal classifier](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/terminals.py).

Explicitly exempt timing-sensitive calls, transfers, background jobs and unfamiliar applications until validated. Clipboard ownership is inferred from the focused app when a change occurs, not an authoritative owner identifier.

### “Zero CPU” and “exact savings” require qualification

Frozen cgroups consume no application CPU, but Nap intentionally thaws them. Normal breaths default to 250 ms; the interval follows Hyprland ANR settings (2.5 seconds at threshold 3; 20 seconds with ANR disabled). Messengers default to 200 ms every second with a bounded busy-burst extension. This reduces duty cycle, not all CPU; notification deadlines under load are not guaranteed. [Interval](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2006-L2018), [doze scheduler](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2231-L2335).

Actual usage comes from cpu.stat, but **CPU saved is a counterfactual estimate**: smoothed pre-nap background rate multiplied by time, minus observed usage. It cannot exactly measure what an unfrozen app would have done. Energy fits RAPL/battery readings, defaulting to 3 W per busy core before calibration. Dashboard totals are estimates despite README exactness wording. [Accounting](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2208-L2229), [energy](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/energy.py).

The author reports 29.11 → 18.63 W with one deliberately busy hidden Chromium tab. Separate 12-second VM results report 99.89% → 7.96% of one core for the busy app, 0.24% daemon CPU, and maximum message round trips of 2504 ms napping / 1001 ms dozing. These are author-reported workloads, not independent measurements or ordinary battery-life forecasts. [README](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/README.md), [benchmark conditions](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/tests/bench/RESULTS.md).

### Away mode observes lock/idle; it does not implement suspend

Session lock, Omarchy screensaver or all enabled displays DPMS-off makes otherwise visible apps eligible after the default 60-second away wait, with activity holds preserved. With the screen lit, idle notification after 120 seconds accelerates only hidden apps. Unlock/visibility refresh thaws visible apps. Older Hyprland can use a running-hyprlock fallback; unsupported idle protocol removes the idle-only signal. [Away implementation](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/away.py).

Nap does not lock, switch DPMS, suspend or hibernate the host, or install idle hooks. No explicit system-suspend/resume handler or logind sleep-inhibitor policy was found. That lifecycle and wake latency remain unverified. Known desktop processes and 1Password are protected, but name lists do not cover every possible locker/password manager.

## Installation, Preservation and Removal

This is footprint analysis, **not an installation performed**. Documentation adds/enables the Omarchy plugin, then runs nap setup. The external plugin manager is outside this source; its writes/rollback were not audited.

Setup checks prerequisites, **overwrites** the same-name systemd user unit, reloads units, enables/starts it, then restarts it. There is no backup/merge of customized unit contents or transaction restoring prior state. Restart failure is not propagated like the initial enable result. The unit references live plugin code, so deleting/updating the plugin affects startup and post-stop recovery. [Setup](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/nap#L219-L258).

Nap writes its own XDG config-home omarchy/nap/config.json (default ~/.config/omarchy/nap/config.json), not Hyprland/hypridle configuration. Unknown keys survive subject to shape/length normalization. Pre-1.5 migration backs up to config.json.pre-1.5 if absent and removes legacy terminal/editor exclusions only if the entire old default list is present; additions remain. This still changes formerly always-awake terminals to heuristic policy. Malformed existing config falls back to defaults in memory rather than disabling Nap. [Config](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L262-L407).

Uninstall in 1.5.4 stops the service, requires systemd inactive/failed with zero MainPID and no stray daemon, then checks recovery before disabling/removing the unit. Unknown/unresolved recovery leaves it installed. Settings and persistent habits/statistics are **not erased**; plugin removal is separate. Remove code only after successful uninstall/recovery so its recovery executable remains available. [Uninstall](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/nap#L318-L386), [changelog](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/CHANGELOG.md#L3-L16).

## Authority, Security and Privacy

- Runtime needs no root under the documented delegated-cgroup model; ordinary CLI commands reject root. QML/Python still execute with user authority, not in a plugin sandbox. The cgroup parser validates app-unit structure but does not compare embedded UIDs itself; filesystem permissions enforce cross-user access. [Cgroups](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L424-L480).
- The control socket is Unix-only, created under umask 0177 in a directory requested as 0700; no TCP service or additional peer-credential authorization was found. Same-user processes share its trust domain. [Socket](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2738-L2782).
- Runtime state includes titles/classes/workspaces; XDG state stores per-class habits and stats. State/stats writers request 0600; habits are chmodded 0600. Journald receives application names/events. No telemetry/outbound HTTP client was found in reviewed runtime modules. Clipboard monitoring pipes actual content to cat and discards it: not “never accesses clipboard content.” [Paths](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L43-L57), [clipboard](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2500-L2529), [state writer](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2916-L2940).
- Local command lines, socket metadata and media activity are meaningful observation authority. No cloud dependency does not mean no sensitive data.

## Resource Bounds and Persistence

Base tick: 0.5 seconds; evaluation normally every 5 seconds. Events are coalesced; covered-screen checks can reach 10 Hz. Hyprland replies are capped at 8 MiB, event lines at 64 KiB and control requests at about 64 KiB with a 2-second socket timeout. Helpers have individual timeouts, but captured stdout and proc/cgroup traversal are not globally bounded; sequential detector delays can stretch scheduling. No whole-cycle deadline or hard resource quota exists. [IPC](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L847-L945), [loop](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2951-L3027).

Habits retain 24 gaps per class and load up to 500 classes, but new in-session classes are not globally capped by that load limit. Energy retains 240 samples. Stats/habits normally save each minute and on orderly shutdown; a crash can lose recent counters independently of the write-ahead freeze record. [Habits](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/smart.py), [energy](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/energy.py).

Memory reclaim defaults to pressure-only after 30 minutes asleep, at most once per 10 minutes per app. Each member-cgroup request is bounded by 256 MiB, roughly 10% of current usage, and room above half its nap-start footprint or 64 MiB. These are request bounds, not guarantees of preserved working sets or zero wake-up I/O. Reclaim needs Linux 5.19+ and a memory controller; unsupported operation disables further attempts. [Reclaim](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/bin/napd.py#L2338-L2418).

## Compatibility, Maturity and Tests

README targets Omarchy 4.5 or 4.6+, Hyprland and uwsm-managed app units. Python uses no third-party runtime packages; shell/compositor APIs and utilities are the real dependency surface. Optional pactl, pw-dump, ss and wl-paste enable important protections, not cosmetic features. Generic GNOME/KDE/X11, macOS and Windows do not fit this design. No live desktop compatibility was verified.

Anonymous metadata on 2026-12-19 showed public/non-archived status, creation 2026-12-03, last source push 2026-12-05, 21 stars, 2 forks and zero open issues/PRs counted by the repository endpoint. The all-issues sample held one closed special-workspace PR. Releases/tags and Actions runs were empty; no .github/workflows exists at this revision. Popularity is not a safety score. [Metadata](https://api.github.com/repos/itscallssh/omarchy-nap), [releases](https://github.com/itscallssh/omarchy-nap/releases), [PR #1](https://github.com/itscallssh/omarchy-nap/pull/1).

Tests cover failed thaws, replacement units, malformed snapshots, uninstall confirmation, terminal rules, messenger scheduling and seeded fuzzing. Real-kernel/benchmark tooling can require privileged cgroup setup; the runner includes recursive ownership changes in its test user-cgroup tree, inappropriate for a casual desktop check. The changelog reports 167 Python/17 model passes at 1.5.0: not this review’s execution or an independently verified 1.5.4 result. [Runner](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/tests/run.sh), [recovery tests](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/tests/test_recovery.py), [latest regressions](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/tests/test_review5.py), [kernel tests](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/tests/test_real15.py), [changelog](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/CHANGELOG.md).

**Not verified:** app continuity, real call/notification latency, live grouping correctness, energy savings, Wayland compatibility, suspend/resume, crash recovery under real faults and installer rollback. Source tests were read, never run.

## Comparison and Operational Fit

| Option | Prefer when | Tradeoff versus Nap |
|---|---|---|
| [Chrome Memory/Energy Saver](https://support.google.com/chrome/answer/12929150) | Browser is the main offender | App-native policy/site exceptions; narrower scope, may deactivate/reload tabs |
| [systemd resource controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) | Known services need CPUWeight/CPUQuota/MemoryHigh budgets | Explicit limits without inferred visibility; throttles rather than automatic hidden-app freezing |
| [hypridle](https://github.com/hyprwm/hypridle) or existing desktop idle policy | Goal is lock, display-off and suspend | Lifecycle controls, not per-app naps; avoid a second idle owner where Omarchy shell already handles it |
| Nap | Many known safely pausable GUI apps remain hidden | Cross-app visibility policy/recovery UX, with heuristic and timing risks |

Alternative documentation was publicly reachable; hypridle/systemd were non-archived with December 2026 source pushes. None was installed or benchmarked. These solve overlapping, not identical, problems.

## Bottom Line

The standout pattern is **write-ahead, identity-bound recovery with explicit unresolved state**, not “freeze everything hidden.” Worth study and controlled evaluation on its exact session model. Keep savings conditional, exempt timing-critical work, and verify recovery before removing its executable.

---

**Attribution:** itscallssh/omarchy-nap, Saman Shirdel, [MIT](https://github.com/itscallssh/omarchy-nap/blob/258f2610bc16a270be57aed9f99a75712fd6d40a/LICENSE). Independent analysis; no upstream code executed or redistributed as a component.
