# Omabird (Semper-Nix/Omabird)

**Repo:** [Semper-Nix/Omabird](https://github.com/Semper-Nix/Omabird)\
**License:** [MIT](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/LICENSE), © 2026 Noah Infante and contributors. Retain the copyright and permission notices in copies or substantial portions.\
**Reviewed:** 2026-12-27 UTC\
**Revision:** [229ebd91acace81f2e2ad1f51a6a0497d655754c](https://github.com/Semper-Nix/Omabird/tree/229ebd91acace81f2e2ad1f51a6a0497d655754c) · [v1.1.1](https://github.com/Semper-Nix/Omabird/releases/tag/v1.1.1), released December 27. Scope: README, license, bin/omabird, addon, test sources and development harness structure.\
**Verification:** Static review only. No build, install, upstream tests, Thunderbird session, package inspection or mail access.\
**Stack:** Thunderbird Manifest V3, JavaScript experiment and CSS, Python 3 standard library, Linux inotify, Omarchy CLI.\
**What it is:** Desktop palette synchronization and keyboard navigation for Thunderbird. [Try the illustrated failure case](omabird.html) in a local browser.

## Verdict

⚠️ **Interesting if you want both features on native Arch Thunderbird.** The helper can keep a working theme when parsing fails, and the keyboard code distinguishes navigating a list from expanding a conversation. If you only want a matching color scheme, prefer a regular Thunderbird theme: you give up automatic desktop tracking but avoid a privileged experiment and a separately maintained helper.

## What it is

The [documented target](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/README.md) is Omarchy 4 with the regular Arch package of Thunderbird 140 or newer, not Flatpak or Snap. The [manifest](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/manifest.json) sets a 140.0 minimum. That is not a compatibility matrix: the [stylesheet](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/experiment.css) targets different generations of Thunderbird variables, and the keyboard layer depends on internal pane objects.

## Key features

### Right is not always “next pane”

The [key handler](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/keys.js) captures unmodified arrows in the main three-pane mail tab. From an expanded, non-account folder, Right focuses the message list. With one ordinary row selected and a visible message, another Right focuses the reader. A closed thread instead gets Thunderbird’s native Right; Left within an expanded thread also stays native. From no focus, even Up or Down can establish focus. Moving to the list can select a row if none was selected.

Menus, overlays, composition events and modified arrows are guarded. Search and toolbar focus normally fall outside the recognized lists. In the reader, caret browsing and focused input, textarea or select elements prevent the message-to-list shortcut. There is no general contenteditable check there. The separate Alt+Up/Down commands wrap through account inboxes, with no equivalent editable-field check in moveAccount itself. Actual shortcut dispatch remains unverified. Startup can also open the first inbox from an account root; the code does more than move focus.

### Styling is a document decision

The [document script](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/body.js) checks design mode, plain/flowed markers and signs of authored styling such as a style element or background attributes. It sends a classification flag internally, not body text. Compose and marked plain mail qualify for recoloring; unmarked HTML without recognized styling can qualify too. A newsletter with a style tag normally skips Omabird’s CSS, not necessarily Thunderbird’s own darkening.

The [background script](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/background.js) inserts and removes user-origin [CSS](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/theme.js) rather than adding elements or attributes to outgoing mail. That supports the author’s intent, not a verified guarantee about serialized messages. Per-tab CSS is tracked in session storage; a queue orders updates, but a one-second wait limit lets it continue without proof a styling operation completed.

### Permissions versus observed use

Both [options](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/options.js) default on. Turning off mail coloring removes tracked styles but does not unregister the classifier or revoke messagesRead, compose or scripting. The privileged keyboard experiment inspects focus, selection, folder and account state, including enumerating inboxes. The native host registration restricts the extension ID; its outbound data is theme name and palette. I found no message-text extraction, credential handling or direct network client in the reviewed runtime code. Thunderbird’s GitHub update check is separate. This local integration has no web service or CORS boundary to configure.

## Architecture: when “OK” still means yesterday’s theme

1. The [theme-set hook and helper](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/bin/omabird) delegate current theme/colors.toml parsing to omarchy-theme-color. Sync reads tab-separated output, requires nine six-digit hex colors and treats only an explicit light mode as light. It writes a temporary sibling and replaces theme.json atomically.
2. The host reads the initial snapshot, watches its directory for completed writes or moves, and sends changed, parseable JSON with a four-byte length prefix. Identical bytes stay silent. Closing stdin ends the host.
3. The extension restores a cached palette, then connects. It [validates colors and mode](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/theme.js), chooses text candidates using a 4.5:1 contrast threshold and maps colors to Thunderbird and experimental properties. Disconnects trigger [reconnects](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/addon/background.js) starting at one second and doubling to 30 seconds; receiving a message resets the delay.
4. Suppose the parser returns no accent. Sync exits before replacement. The previous file still exists, so status can report success and reconnecting can replay the old palette. Check the sync error and correct the palette before expecting a repaint. A connection retry does not rerun the parser.

## Installation and updates

[Setup](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/bin/omabird) replaces the named theme-set.d/omabird hook and org.omarchy.omabird.json host registration before initial sync. Other hook names are left alone, but same-name files are not merged or backed up. Preserve custom files first. These are individual replacements, not one transaction: a failed initial sync can leave registrations in place. Both reference the resolved checkout path. Keep the checkout and repeat setup after moving it. Removal unlinks those two files and the saved palette, not the checkout, directories or extension; remove the extension separately.

The [v1.1.1 release](https://github.com/Semper-Nix/Omabird/releases/tag/v1.1.1) lists an XPI and updates.json. Users of 1.0 or 1.1 need a manual extension upgrade to enter that update stream. The manifest points Thunderbird to GitHub’s latest release feed. The helper still follows the local Git checkout; review release notes and repeat setup for helper changes. There is no version negotiation in the palette exchange. A valid old palette cannot establish that both components are current or compatible.

## Evidence and limits

[Helper tests](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/tests/test_helper.py) cover bad-input retention, neighboring hooks, repeated messages and shutdown. [Key tests](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/tests/keys.test.js) exercise routing decisions, not real window focus. [Theme tests](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/tests/theme.test.js) check mappings and contrast with installed themes. The [development harness](https://github.com/Semper-Nix/Omabird/blob/229ebd91acace81f2e2ad1f51a6a0497d655754c/dev/testbird) supplies sample mail; README screenshots illustrate appearance, not delivery integrity or cross-version behavior. No GitHub Actions workflow appeared in the reviewed tree.

[Public metadata](https://api.github.com/repos/Semper-Nix/Omabird) at review: last push December 27, 2026; zero stars, forks and open issues. The [release history](https://github.com/Semper-Nix/Omabird/releases) spans December 24–27, 2026. That short record says little about reliability. No release-to-source equivalence or automatic update was verified.

**Attribution:** Semper-Nix/Omabird · Noah Infante and contributors · MIT.
