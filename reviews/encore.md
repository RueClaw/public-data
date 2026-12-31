# Encore (cgranier/encore)

**Repo:** https://github.com/cgranier/encore
**License:** MIT; copyright 2026 Carlos Granier. Preserve the copyright and permission notice when reusing code.
**Reviewed:** 2026-12-31 UTC · [v0.9.5](https://github.com/cgranier/encore/releases/tag/v0.9.5), published 02:25 UTC
**Revision:** [ecd4951120a614e51352440c16bc31dd11e6702d](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/Cargo.toml) (main and peeled release tag). Scope: Rust workspace and lockfile, capture, switch, restore and watch paths, GPUI entry point, Omarchy scripts/widget, Arch packaging and workflows.
**Verification:** Static review. No builds, application tests, installs, desktop access, profile changes or agent execution. The guide models control flow; rendering checks are separate.
**Stack:** Rust 2021, Serde, JSON/TOML, GPUI 0.2.2, Hyprland IPC/Lua, systemd user service, Bash and optional QML widget.

## Verdict

⚠️ **Interesting for rebuilding a Hyprland desktop, not for saving unsaved work.** Encore can put a terminal back beside your editor. It cannot bring a build back halfway through compilation. Try named layouts before enabling automatic recovery. A successful switch can leave old and new windows side by side.

## Update Notes

Checked 2026-12-31 UTC against the [2026-12-22 baseline](https://github.com/cgranier/encore/commit/b1c6bf38b2a8feac9cb5822904600f296c020e1f) (v0.1.0). [78 commits later](https://github.com/cgranier/encore/compare/v0.1.0...v0.9.5), rollback capture and write errors now stop a default switch before close requests. Busy Guard adds a separate check for active work. Gecko sessions, agent prompt handling, an uninstall path and CI change the assessment. The MIT license and the distinction between relaunch and checkpointing remain unchanged.

## What comes back

[Capture](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/capture.rs) joins compositor windows and monitors to process arguments, working directories and selected environment values. The [JSON model](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/model.rs) stores launch instructions and placement hints. The CLI and [GPUI manager](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore-ui/src/main.rs) share a Rust core; the [Omarchy widget](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/omarchy/cgranier.encore/EncoreWidget.qml) can preview a switch. Keep layouts private: paths, titles and arguments can disclose work, and command overrides and layout hooks run programs. Review them like scripts, not screenshots.

[Restore](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs) matches existing windows, checks launch candidates, starts missing apps and revisits placement as windows appear. A [preflight](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/preflight.rs) can identify a missing executable, but cannot promise a window will appear. Similar titles and classes make duplicates hard to distinguish. Monitor-name profiles let [reflow](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs#L2333-L2392) move existing windows on topology changes without closing or launching apps. Floating rectangles are clamped; dwindle splits, master selection and scrolling columns get [different treatments](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs#L4315-L4506). A renamed display or a different scale is reason to inspect the result, not expect identical pixels.

## A switch has two gates, then a best-effort handoff

Imagine switching from a build terminal and an editor to a browser layout.

1. **Busy Guard.** With warnings enabled, a detected active build in a window slated to close stops a normal switch. A dry run reports it; forcing the switch bypasses that check. [Detection](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/busy.rs) uses selected local agent states and foreground commands, not a universal test for dirty buffers, remote jobs or background work. The [switch check](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs#L2138-L2186) targets closing clients, unlike the broader session check.
2. **Rollback.** Once the build finishes, [capture or write failure](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs#L2208-L2233) stops the default switch before closing windows. A snapshot with no launchable windows is not written, and `--no-save-previous` skips this step. Do not assume that an existing `previous` is fresh. Nor does a layout undo side effects of hooks.
3. **Worked failure.** The editor accepts a close request but waits at a save dialog. Encore records the request in `closed`, waits up to three seconds, notes a surviving window and proceeds. The browser can open beside the old editor. The [CLI report](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/main.rs#L657-L725) exits 1 for a nonempty `failed` list; notes, pending windows and arrangement misses alone need not change exit 0. Compare the report with the desktop before switching again. [Close loop](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/restore.rs#L2234-L2292)

## Recovery and shutdown

The [watcher](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/watch.rs) debounces events for two seconds by default and checks periodically at 60 seconds. It rejects empty launchable sets, holds a shrinking session for 120 seconds and allows 20 seconds to settle after restore. A persistent partial session can eventually replace `last`. [Rolling generations](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/store.rs) are spaced at 15 minutes, four hours and one day, not guaranteed points in time or off-device backups. [Locks](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/guard.rs) exclude a second watcher but allow concurrent restores. Run one restore at a time.

[Prepare-exit](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/main.rs#L778-L1010) can preserve the prior snapshot during restore, mark shutdown, park Herdr and request selective termination. With warnings enabled, plain preparation warns but proceeds; `--check-busy` can block with status 2. [Omarchy’s menu](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/omarchy/encore-menu#L66-L100) offers cancellation on detected work but, once proceeding, runs forced preparation with a 20-second timeout and continues to the power action even on failure. Save documents first. The [login hook](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/omarchy/post-boot-restore.sh) keeps `last-skipped` after two unstable attempts instead of looping; its minute-long threshold is a heuristic.

## Which program owns the state?

| Window | What Encore attempts | What still belongs to the app |
|---|---|---|
| Chromium | With [default settings](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/config.rs) it can [rewrite the exit marker](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/profile.rs) to Normal for an unused profile configured to continue the session. | Tabs need intact browser session files. Disable `mark_browser_clean_exit` initially if you want no such edit. |
| Firefox / Zen | [Gecko handling](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/gecko.rs) detects previous-window startup and avoids launching each secondary window separately. | The browser must actually reopen those windows before Encore can place them. |
| Terminal | [Terminal handling](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/terminal.rs) recovers a working directory, selected programs and named tmux/zellij targets. | A new session with the same name is not the old process. |
| Coding agent | [Recognized launches](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/model.rs#L400-L440) strip one-off prompts even in older layouts. [Herdr](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/herdr.rs) can use a conversation ID, including Cursor, or fall back to commands such as Codex resume-last. | The latest chat may be the wrong chat. Resume runs a program, not a transcript viewer. Custom commands are explicit exceptions. Disable `restore_herdr_sessions` if unwanted; review direct terminal launches separately. |

## Fit and maintenance

The [documented target](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/README.md) is Hyprland 0.56+ with Lua; Omarchy 4 supplies optional integration. The [Arch package](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/pkgbuild/PKGBUILD) lists Hyprland without enforcing that minimum. The [x86-64 installer](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/install.sh) installs a release through pacman and normally runs [setup](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/omarchy/encore-setup) as the desktop user. That can enable the watcher, add a login hook, widget, Lua rule, menu entries and agent skill links, and take an initial snapshot. Power hooks can be declined. Setup now has an uninstall mode separate from package removal; layouts remain. Inventory these changes before opting in.

The [workspace](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/Cargo.toml) separates GPUI from CLI/watch but documents a libc 0.2.188 compatibility pin in [Cargo.lock](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/Cargo.lock). Restore and the UI entry point each exceed 6,000 lines including tests. Changes to launch matching warrant checks in both preview and live paths. [CI](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/.github/workflows/ci.yml) specifies locked workspace tests and Bash syntax checks. GitHub reported successful [CI](https://github.com/cgranier/encore/actions/runs/52885070753) and [release](https://github.com/cgranier/encore/actions/runs/52885070633) runs at this SHA. Neither establishes real reboot recovery. No package was downloaded or tested.

## Comparison

| Option | Choose it for | Boundary |
|---|---|---|
| Encore | Hyprland-wide named layout switching, tiling reconstruction and native manager | Broad desktop authority; fast-moving integrations |
| [omarchy-last-session](https://github.com/asmyshlyaev177/omarchy-last-session) | Omarchy-focused automatic window/session reopening | Compare a narrower recovery workflow; Encore explicitly credits its inspiration |
| [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect) | Saving/restoring a tmux-oriented terminal environment | Does not place GUI windows across Hyprland monitors |
| App-native session recovery | An application's own tabs/documents/session data | Complementary to layout restoration, not a whole-desktop replacement |

Alternative descriptions are scope comparisons from their public project documentation, not comparative runtime tests. [Encore acknowledgments](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/README.md#acknowledgments)

## Bounded first experiment

On a disposable supported desktop, use two throwaway windows, no agents and a named layout. Inspect `encore switch NAME --dry-run --json` before making changes. Expect a plan distinguishing closures from launches, not proof of successful placement. Check windows and report notes separately if you proceed. This is a proposed experiment, not an observed result. [CLI](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/crates/encore/src/main.rs)

**Attribution:** Carlos Granier / [cgranier/encore](https://github.com/cgranier/encore), [MIT](https://github.com/cgranier/encore/blob/ecd4951120a614e51352440c16bc31dd11e6702d/LICENSE). Independent review; no upstream code extracted.
