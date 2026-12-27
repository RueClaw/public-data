# Flectar Mail (flectar/mail)

**Repo:** [Flectar’s mail client](https://github.com/flectar/mail) · [Interactive outbox guide](flectar-mail.html)\
**Reviewed:** 2026-12-27 UTC · [43a2ceb2dcdfe3b89c20414773ed451960ff536c](https://github.com/flectar/mail/tree/43a2ceb2dcdfe3b89c20414773ed451960ff536c), committed December 27. Whole repository, sampled paths below; not the [December 24 beta.2 release](https://github.com/flectar/mail/releases/tag/v0.1.0-beta.2).\
**License:** [AGPL-3.0-only](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/LICENSE) for Flectar-authored code unless marked otherwise.\
**Stack:** Rust, Slint, Blitz, Tokio and SQLite.\
**Verification:** Static source, test and documentation review. No build, upstream tests, client launch, account access, service use or benchmark reproduction.

## Verdict

⚠️ **Interesting — try a secondary inbox before migrating.** Flectar makes a useful distinction between a message that never reached a relay and one that might already be on its way. That matters more to an offline user than a startup chart. Keep your established client for deadline-sensitive work until you know who owns scheduled sends, how your provider files Sent and whether your important HTML messages display correctly.

## What it is

A native mail, calendar and contacts application for people who want to work from a local copy across several accounts. The [feature list](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/README.md#L149-L155) spans IMAP, POP3, SMTP, JMAP, CalDAV and CardDAV. Those names describe different jobs, not equivalent service across providers. For example, a POP3 folder can exist only on one machine.

Ordinary mailbox access does not require a Flectar subscription. The [optional paid Sync service](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L2458-L2502) shares settings and work such as snoozes and scheduled messages between devices. The provider still handles mail, contacts and calendars. The guide describes a recovery code for encrypted Sync; desktop [OpenPGP/MIME](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L1464-L1473) uses installed GnuPG 2.x and pinentry. These are workflow descriptions only.

## Stack and architecture

| Layer | What the source shows |
|---|---|
| Application | The [application entry module](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/src/main.rs) ties together account, composer and reader state. The [workspace](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/Cargo.toml) uses local versions of Slint and Blitz components, a maintenance commitment alongside the benefit of native rendering. |
| Local state | The [core manifest](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/Cargo.toml) includes bundled SQLite via rusqlite. [Pending actions](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/db/repo/actions.rs#L217-L399) have due times and a separate claim step for sending. |
| Provider work | The [queue](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L149-L254) separates ordinary work from due sends. [JMAP scheduling](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/jmap/sync/sends.rs) and [Graph test cases](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/graph_send_tests.rs#L397-L498) show why treating every provider like SMTP plus IMAP would be misleading. |

### An offline action is a promise, not a receipt

In the [restart test](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/tests/offline.rs#L142-L255), marking read and archiving change the visible folder immediately. A send joins those actions. All three remain pending with zero attempts offline and survive reopening. That is evidence of intended local durability, not proof of convergence after conflicting edits elsewhere.

Consider a floor plan due at 09:00. [Cancel send](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L1884-L1907) returns a waiting message to Drafts. The worker [checks its claim](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L240-L254) before proceeding; this is not recall after submission. With no handoff, a closed app sends late on restart. A JMAP server that actually holds the message can take responsibility, or another running Sync device can take a turn. The [scheduled tests](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/tests/scheduled_send.rs#L849) model the former. [Snooze](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L1870-L1879) instead changes when an incoming conversation returns to the Inbox.

| What happens next | Correct response |
|---|---|
| No connection to SMTP | [Defer the send](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L341-L370) without exhausting the retry budget. |
| The final answer is missing | [Record uncertainty and check for an arrived copy](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L314-L335). If unresolved, inspect Sent before deciding. An empty folder is inconclusive when the server does not file outgoing mail itself. A manual retry can duplicate delivery. |
| SMTP accepts but IMAP filing lags | [Queue a separate Sent copy](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L2519-L2533) where needed. Retry filing, not delivery. Even a subsequent local disk error has a [test expecting a prompt to check Sent](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/sent_tests.rs#L1249-L1266). |

Acceptance is not proof of recipient delivery. Even filing has uncertainty: after an interrupted append the [IMAP path](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/queue/mod.rs#L1658-L1685) can stop rather than create a second copy. These safeguards are more informative than a blanket promise of exactly-once behavior.

### What stays on the device

- **Rendering:** [Blitz compatibility is experimental](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/README.md#L437-L449). The [reader policy](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/src/remote_images.rs#L1-L25) checks build support, global permission, a one-time choice and sender rules. [Default blocking](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L2081-L2102) also covers images referenced by styles. “Always load” can affect multiple accounts; use the one-message option if that scope is too broad. This is not a network trace.
- **Recovery:** [Account backup parsing](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/accounts/backup.rs#L1-L30) handles two format generations. It is not a mailbox archive. [Storage documentation](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L2521-L2535) puts passwords and OAuth tokens in the system keyring and requires sign-in after restore. Snapshots include local POP3 mail; keep a separate per-folder mbox export before removing an account, especially if server deletion is enabled.
- **Migration:** [Import](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L2616-L2630) can preserve folders and read/starred states, but Trash and Junk are opt-in. [mbox tests](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/crates/flectar-mail-core/src/mbox.rs#L504-L580) check body preservation and skipping oversized entries. Compare counts and sample attachments and flags; a successful import alone does not prove completeness.
- **Diagnostics:** The [desktop log policy](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/features.md#L2543-L2575) describes current and previous logs and user-initiated copying of system details and recent entries. It says addresses and message content are omitted. Review before sharing; this was not a redaction audit.

## Comparison: what the memory numbers buy you

The [author’s December 23 measurements](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L7-L32) used earlier revision `0a3bafbff`. Two runs sampled a newsletter after 60 seconds. The [Linux counter script](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/scripts/memory-snapshot.py#L96-L105) distinguishes three very different readings:

| Flectar, decimal MB | Meaning |
|---|---|
| 13.8–13.9 private | Anonymous resident pages (RssAnon), not the whole application. |
| 52.8–52.9 PSS | Includes code and apportions shared pages among users. |
| 60.5–60.7 RSS | Counts resident mappings; sums across processes can double-count shared pages. |

The [20/60 MB headline](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L236-L242) allows headroom. It is not a ceiling. The [test setup](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L332-L344) was Debian on a virtual display, with 860 generated messages on local Dovecot. The separate [Windows example](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L263-L275) reports 39.6 MB private with seven accounts. Neither predicts a busy JMAP or Graph workload.

The reported [82 ms median to list text](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L66-L112) covers five launches with mail synced and executable pages warm, not cold startup or first download. The [normal-startup script](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/scripts/benchmark-normal-startup.py#L266-L315) also distinguishes optional profile cache from profile data. Against Thunderbird, the Linux report favors Flectar on private memory, but [transport, software rendering and cache coverage](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/docs/performance.md#L39-L60) complicate comparisons across clients. If Thunderbird already handles your messages well, compare the same folders, graphics setup, cold and warm launches and a difficult newsletter before switching.

## Deployment and maturity

This is a client, not a self-hosted mail server. [Installation notes](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/README.md#L462-L496) require Linux Secret Service, describe unsigned Windows previews and iOS sideloading, and flag a funding and CASA verification dependency for stable default Gmail OAuth. Check the sign-in route your organization permits rather than assuming Gmail compatibility means built-in OAuth.

[Quality CI](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/.github/workflows/quality.yml) specifies Linux workspace nextest and separate component tests. [Native workflows](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/.github/workflows/native-platforms.yml) include platform builds, not proof of equivalent behavior. The [public repository metadata](https://api.github.com/repos/flectar/mail) snapshot showed 5,662 stars, 359 forks, 217 open issues including pull requests and a December 27 push. Activity is not reliability evidence. I did not verify CI results, live interoperability, restore fidelity or multi-device delivery.

**Attribution:** [flectar/mail](https://github.com/flectar/mail). Follow [licensing guidance](https://github.com/flectar/mail/blob/43a2ceb2dcdfe3b89c20414773ed451960ff536c/LICENSING.md) on notices, corresponding source on distribution and source offers for modified network-facing versions; check third-party terms separately.
