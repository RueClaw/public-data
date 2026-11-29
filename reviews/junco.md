# Junco (JagritGumber/junco)

**Repo:** https://github.com/JagritGumber/junco
**License:** GPL-3.0; redistribution of modified covered code carries copyleft/source and notice obligations; branding exceptions below.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** `c2fdce205f69f7e94d22501ed5404300ef5d824a` (`main`, also `v0.1.0`); scope: README, guide, architecture document, launchers, Python engine, QML service/view boundaries, systemd units and test sources.
**Verification:** Static source review only. Anonymous GitHub metadata/source access and tag resolution verified; no installation, source execution, tests, Google sign-in, mailbox operations or live security probes.
**Stack:** Python 3.14+, Qt 6/QML on Quickshell, Hyprland, mbsync/isync, notmuch/notmuch2, msmtp, SQLite, libsecret.
**What it is:** A native Gmail mail client and companion calendar for a Linux/Hyprland desktop—not an AI agent or a shipped cross-platform Rust application.

---

## Verdict

⚠️ **Interesting: thoughtful native mail UX, but not yet a low-risk primary-mail replacement.** Junco combines established mail tools with real image-fetch defenses, keyring-backed OAuth and useful structured notifications. Broad Gmail authority, permanent-delete semantics, mixed persistence and unproven crash recovery warrant a disposable-account trial before important mail; the first release is much younger than its feature list suggests.

## What It Is

Junco presents people as conversations and machine mail/newsletters in separate lanes. Its QML interface talks to Python commands that return JSON; Gmail is mirrored into Maildir and indexed by notmuch, while msmtp sends messages. This is a desktop integration project, not a hosted mail service. Names and files still use the earlier code name `courier`. [S1, S2, S3]

The companion calendar combines Google event reads, local events, reminders and SQLite-backed daily actionables. Structured mail notifications use built-in and user-taught field templates; these are deterministic layout/fingerprint extraction, not LLM calls. The v0.1.0 release mentions a future Rust/Iced cross-platform rewrite, but the inspected product is Python/QML and Linux-oriented. [S4, S5, M2]

## Stack

| Layer | Tech |
|-------|------|
| UI | Qt 6/QML, Quickshell; Hyprland blur; optional Caelestia wallpaper palette |
| Mail transport/index | mbsync, Gmail IMAP/XOAUTH2, notmuch and its Python binding, msmtp SMTP |
| Backend | Python CLI processes; JSON responses; systemd user timers and IMAP IDLE |
| State | Maildir, notmuch index, JSON caches/queues, SQLite expiry and actionables |
| Auth | Google desktop OAuth, PKCE/state, loopback callback, libsecret/secret-tool |
| Media/tooling | Pillow, markdown-it-py, librsvg, kdialog, desktop notifications and packaged fonts |

There is no dependency lockfile, Python package manifest or GitHub Actions workflow in the inspected tree. Installation relies on distribution packages, AUR packages and manual command/service symlinks. Version compatibility and reproducible deployment are therefore operator responsibilities. [S1, S12]

## Key Features

### Native conversation-first UI
The main QML singleton manages accounts, lanes, selected conversations and engine jobs. Commands are passed as argument arrays rather than assembling shell snippets for each message action. Native rich text avoids an embedded scripting browser, though an explicit original-message browser view remains available. Runtime responsiveness, accessibility and compositor compatibility were not tested. [S3, S6]

### Structured notifications without model costs
Templates identify sender/layout fingerprints and extract taught fields; notification profiles prioritize security, failed CI and review requests. This is a useful alternative to generic “new mail” alerts, but sender/template classification is not sender authentication or a guarantee that a linked action is trustworthy. Desktop notification contents and cached extracted values are additional sensitive surfaces. [S5, S13]

### Expiry with meaningful safeguards—and an irreversible option
SQLite expiry rules support previews, audit entries, disabled defaults, trash by default and a fresh starred-thread check for rule-driven expiries. Manual per-thread schedules do not inherit every rule safety condition. Crucially, `delete` is a separate permanent operation: it moves selected mail to Trash, marks it deleted and calls ordinary IMAP `EXPUNGE`. That expunges all messages already marked deleted in the selected mailbox, not a UID-scoped subset. This is a static protocol-level risk, not a demonstrated Gmail incident; avoid permanent deletion until this path is tightened and tested. Broad documentation wording that deletion is always recoverable is incomplete. [S7, S8, S2]

### Calendar is local-first, not universally read-only
Default OAuth requests read-only calendar access, and new local events stay on the computer. An explicit `--calendar-write` sign-in adds `calendar.events`; invitation responses then PATCH Google events with `sendUpdates=all`. The handler checks account/event timing and organizer correspondence, but this remains an outbound change that can notify participants. [S4, S9]

## Architecture

`QML → Python JSON CLI → Maildir/notmuch + Gmail IMAP/SMTP` is the main path. Push keeps an IDLE connection per account; timers provide fallback sync, reminders and delayed actions. The sync process uses a file lock and generates configs that pull new/changed/deleted mail and synchronize flags; remote moves/deletes happen separately through the Gmail action adapter. Local retag operations can be queued while the index is busy. This separation makes components inspectable, but creates multiple failure boundaries between server action, local index and UI state. [S2, S3, S8, S10]

### Authority, security and privacy

- **Mailbox-wide access:** Gmail IMAP/SMTP uses the full `https://mail.google.com/` scope. PKCE, random state, a loopback-only temporary listener and keyring-backed client/access/refresh secrets are good implementation choices; they do not narrow what a compromised desktop process can do. User services are ordinary same-user processes, not an application sandbox. There is no public multi-user web server or CORS boundary to configure here. [S9, S12]
- **Remote-media defenses are substantial:** `public_get` rejects credentials in URLs and non-web schemes/ports, checks every resolved address, connects to the checked address with hostname-verified TLS, and rechecks redirects. The renderer has byte, dimension/pixel and aggregate image budgets plus allowlisted rich text. This is stronger than simply stripping script tags, but was not fuzzed or penetration-tested. [S6, S14]
- **Local rendering does not mean offline/privacy-neutral:** designed mail can download remote images; avatar lookup contacts sender sites/BIMI/Gravatar, including an email-derived hash. Public-IP filtering blocks internal-address requests, not sender tracking. The explicit original-message view permits external images, styles, fonts and media in its CSP, bypassing the native fetcher’s mediation for those resources. Blocking scripts is not a no-network guarantee. [S6, S11]
- **Local data is still sensitive:** Maildir, search indexes, scheduled bodies, calendar caches, notifications and template values are not encrypted by the application. Private-file helpers and keyring custody help, but disk encryption, session access control, backups and notification privacy remain operator concerns. [S2, S4, S5, S10]
- **Cost boundary:** no model API or mandatory paid Junco backend appears in the reviewed implementation. Google account/storage limits, API quotas, network use and local disk are still external constraints; this review did not verify current provider pricing or organizational consent policy. User-created Google OAuth setup is a substantial onboarding dependency, not proof of third-party verification. [S1, S9]

### Persistence and recovery

The repository mixes stores: expiry/audit and actionables use SQLite with migrations/WAL, while Google/local calendar events remain JSON. The README’s broad “SQLite … calendar cache” description overstates that migration. Atomic replacement protects many JSON writes from partial-file reads; it does not make a read-modify-write sequence transactional across multiple processes. [S4, S7, S10]

Scheduled sending illustrates the remaining recovery gap: `send_scheduled` invokes msmtp, then removes the message file; callers subsequently remove the JSON queue item. A crash after server acceptance but before deletion can leave retry ambiguity; a crash after file deletion but before queue update leaves a stale item. No durable provider receipt/claim state is present in that sequence, so exactly-once delivery must not be assumed. This was inferred from ordering, not reproduced. [S15]

Expiry similarly performs the remote action before committing `executed_at`; interruption can leave an ambiguous retry. It treats any non-raising action callback as success without checking the returned matched-message count, while the Gmail adapter can legitimately return zero. An audit row therefore records local completion logic, not independent proof that every requested message changed remotely. Multi-account actions can also partially complete before a later account fails. [S7, S8, S16]

Back up local events, actionables, templates, schedules and account configuration separately from server mail. The configured 10,000-message history limit and local mirroring/expiry behavior mean Maildir should not be treated as a full immutable mailbox archive. Plan keyring recovery or reauthorization, and inspect queue state before restarting delayed actions after a failure. No restore exercise was performed. [S4, S10, S15]

## Maturity, Tests and Evidence

Anonymous metadata on 2026-11-29 reported 10 stars, 0 forks and 0 open issues; the all-state issue listing was empty. Repository creation was 2026-11-25; last push was 2026-11-29T00:05:32Z. The reviewed commit was authored/committed at 2026-11-28T11:56:50Z. Release `v0.1.0`, published 2026-11-29T00:05:32Z, resolves to this exact commit and has no uploaded binary assets. These are timestamped observations, not quality indicators. [M1, M2, M3]

There are 20 `test_*.py` files, including OAuth, mail, expiry, calendar, rendering, image limits, notification and UI-source regression checks. Image tests explicitly cover decompression bombs and aggregate pixel budgets. That is useful evidence of engineering intent, not a passing result. The OAuth tests say they use the real desktop keyring under a self-test namespace; blindly running the suite on a normal desktop is not a pure no-side-effect check. No CI workflow was found, and no tests, benchmarks or graphical session were run for this review. [S12, S14, S17]

Screenshots and demo media are upstream demonstrations using fictional mail, not independent verification. “Within seconds” push and lightweight/low-resource implications were not benchmarked. Documentation lags implementation in calendar storage, optional calendar-write access and permanent deletion; use the pinned implementation when deciding authority and backup policy. [S1, S2, S4, S8, S9]

## Comparison

| Aspect | Junco | Thunderbird | Evolution / aerc |
|--------|-------|-------------|------------------|
| Best fit | Hyprland-native Gmail experience, custom lanes and field cards | Broad desktop mail/calendar workflows | Evolution: integrated Linux mail/calendar; aerc: terminal-oriented mail |
| Setup | Own Google OAuth client, distro/AUR tools, manual services | Conventional packaged desktop onboarding | Distribution packages; account/backend setup varies |
| Tradeoff | Tight visual integration, very early release and recovery caveats | Broader ecosystem, less shell-specific visual integration | Less Junco-style frosted-glass/template UX; different interaction model |

For an important primary inbox, evaluate [Thunderbird](https://www.thunderbird.net/) or [Evolution](https://gitlab.gnome.org/GNOME/evolution) first. If the attraction is transparent Unix mail plumbing rather than glass UI, compare [aerc](https://aerc-mail.org/) with the existing notmuch/mbsync ecosystem. These are fit comparisons, not fresh security audits or performance measurements.

## Self-Hosting Notes

This is a local desktop installation, not a Docker web stack. The documented target is Arch/CachyOS with Python 3.14+, Quickshell, Gmail and systemd user services. Caelestia colors are optional with a fallback palette; equivalent behavior on other compositors/distributions is unverified. Google OAuth client creation and desktop keyring availability are required practical dependencies. No accounts or packages were created here. [S1, S2]

Start with a disposable mailbox, disable automatic expiry/scheduled sends until tested, avoid the permanent-delete option, verify remote-image expectations and confirm which calendar scope was granted. Exercise interrupted sync, token revocation, duplicate-send ambiguity and restoring local-only state before relying on it. Prefer an explicit pinned revision over unreviewed updates.

## License and Reuse

The repository ships the full GPL v3 license and identifies itself as GPL-3.0. Preserve attribution/notices and comply with corresponding-source obligations when conveying modified covered software; do not assume permissive component extraction. README credits identify Caelestia GPL-3.0 influences, Quickshell LGPL-3.0, Simple Icons CC0 marks, separately licensed packaged fonts, and the Google Calendar logo as a trademark not covered by the project license. Dependency and trademark terms remain separate. This review extracts no code or artwork. [S1, S18]

## Evidence

All S citations are pinned to the reviewed commit; metadata endpoints are mutable observations retrieved on the review date.

- **S1:** [README.md](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/README.md)
- **S2:** [HOW-IT-WORKS.md](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/HOW-IT-WORKS.md)
- **S3:** [shell/services/Inbox.qml](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/shell/services/Inbox.qml)
- **S4:** [engine/courier_calendar.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_calendar.py)
- **S5:** [engine/courier_templates.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_templates.py)
- **S6:** [engine/courier_html.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_html.py)
- **S7:** [engine/courier_expiry.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_expiry.py)
- **S8:** [engine/courier_gmail.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_gmail.py)
- **S9:** [engine/courier_auth.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_auth.py)
- **S10:** [engine/courier_sync.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_sync.py)
- **S11:** [engine/courier_avatars.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_avatars.py)
- **S12:** [engine/systemd](https://github.com/JagritGumber/junco/tree/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/systemd)
- **S13:** [engine/courier_notify.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_notify.py)
- **S14:** [engine/tests/test_image_limits.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/tests/test_image_limits.py)
- **S15:** [engine/courier_later.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_later.py)
- **S16:** [engine/courier_mail.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/courier_mail.py)
- **S17:** [engine/tests/test_courier_auth.py](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/engine/tests/test_courier_auth.py)
- **S18:** [LICENSE](https://github.com/JagritGumber/junco/blob/c2fdce205f69f7e94d22501ed5404300ef5d824a/LICENSE)
- **M1:** [Repository metadata](https://api.github.com/repos/JagritGumber/junco)
- **M2:** [v0.1.0 release](https://github.com/JagritGumber/junco/releases/tag/v0.1.0) and [release metadata](https://api.github.com/repos/JagritGumber/junco/releases)
- **M3:** [Issues](https://github.com/JagritGumber/junco/issues)

---

**Attribution:** JagritGumber/junco, GPL-3.0; independent static review of public source.
