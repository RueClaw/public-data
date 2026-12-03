# Program Resume Protocol (OSC 7577)

**Source:** https://www.superlogical.com/rex/docs/build/program-resume
**Author:** Superlogical / Rex documentation; no individual byline on the reviewed page.
**Date:** First draft 2026-11-18; latest listed revision 0.5, 2026-11-25.
**Reviewed:** 2026-12-03 (UTC)
**Retrieved:** 2026-12-03T07:06:35.441Z, anonymous HTTP 200, full Markdown representation. SHA-256: `6d98401b3c0eadbaa8bb4dbd12bcb07953edc0d1d2421949dbc7e9fd89bd9678`
**Verification:** Static public-document review; full protocol and linked primary documentation inspected. No installation, source execution, accounts, paid calls, service probes, crash tests, or implementation audit.
**Topic:** Terminal restart declarations, session restoration, execution trust.

---

## Verdict

⚠️ **Interesting but verify: a careful restart contract, not durable execution.** Read this if you build terminals, editors, TUIs, or agent session integrations. Its strongest ideas are explicit argument boundaries, authenticated reports, and a candid trust model. Treat it as a specification to implement and test—not evidence that application state, external effects, or arbitrary commands survive a crash safely.

---

## Summary

The actual document is **Program Resume Protocol (OSC 7577)**, not a workflow checkpointing API. A program sends a terminal escape sequence describing a future launch: an argument vector, owning PID, timestamp, token-derived hash, and optionally a working directory. The terminal can retain that report and later launch a new process. The protocol explicitly permits zero resumptions and repeated resumptions. It neither keeps the original process alive nor restores its memory, open connections, shell variables, or terminal modes. [1]

The application must know how to recover itself: an editor session file or an agent conversation ID can be named in the arguments. State files belong to the application; the terminal does not track, read, or delete them. The application should use separate private files per instance, tolerate missing files, make loading repeatable, and age out unused files. Saving a resume command is therefore not the same as saving the state the command needs. [1, Guidance for programs]

The report format is deliberately limited. Arguments are individually base64-encoded UTF-8, not a shell command string; control characters and relative executable paths are forbidden. Environment variables cannot be saved by the protocol. A new shell's startup environment and PATH can differ from the old one, so target/profile/context-sensitive applications should encode resolved nonsecret choices explicitly or decline to report. [1, Keys; Restoring]

Rex adds a product policy above this generic protocol. Its docs distinguish reconnecting a client to a still-running server from restarting the server. Server restart restores session structure and then either uses a trusted reported command, a detection rule, or an ordinary shell. Reporting support and a trust rule are separate requirements: built-in rules for Codex and several other agents do not mean those agents currently report. The Pi support table and prose disagree on whether support begins at 1.6.1 or the first release after it; verify the actual supported release before relying on it. [2]

## Key Claims

- **“Resume” is a hint, not a guarantee.** Terminals may decline reports and choose zero, one, or multiple unrelated records, with at most one foreground job per pseudo-terminal. Failure retry is discouraged, not guaranteed recovery. Rex further documents that it never tries the same saved program twice, falling back to a shell. This is not an exactly-once external-effect guarantee. [1, Restoring; 2, When a Program Doesn't Resume]
- **Durable storage is recommended, not fully specified.** Terminals saving records SHOULD save each change/removal immediately. The protocol supplies no fsync, atomic-update, transactional checkpoint, corruption recovery, or recovery-point objective. Rex documents snapshot locations and permissions, but the checked pages do not establish power-loss durability or an atomic relationship with application state files. [1, Command execution; 2, Where State Is Kept]
- **No exactly-once claim is made.** A command may run more than once or not at all. A repeat-safe resume command is the application's responsibility. Restarting an agent conversation does not prove a payment, deployment, file mutation, or tool call completed only once. Such applications need their own durable operation IDs, idempotency keys and outcome reconciliation; these are recommendations from this review, not protocol features. [1, The resume command]
- **Authentication protects against untrusted output, not all local code.** The per-pane token prevents arbitrary file or remote output from creating a valid report when the token is secret. The MAC is explicitly SHA-256(body + colon + token), not HMAC; the document motivates this for shell portability. No cryptographic audit is established here. The recommended 60-second acceptance window limits replay rather than eliminating replay within the window. PID validation is not sender authentication. [1, mac; time; Threat model]
- **Argument fidelity is a substantive safety requirement.** Elements MUST reach the program unchanged and MUST NOT become shell source. This blocks accidental evaluation of metacharacters by the terminal; it does not make the executable or its options harmless. Reporting a wrapper around an arbitrary command does not transform that command into resumable state. [1, Command execution; Examples]

## Strengths

The specification distinguishes **ignore** from **reject** usefully: an unauthenticated or stale report cannot delete an existing record, while a verified but unacceptable changed command removes its owner's old records. This avoids silently resuming obsolete arguments. Oversized incomplete reports are ignored; applications should clear first when a replacement exceeds supported limits. [1, Records; Limits]

Lifecycle handling is unusually explicit: re-report when the session or directory changes, clear on deliberate exit but not terminal-loss signals, consider PID reuse, and allow a short exit grace period during shutdown. These details matter more than a generic “session persistence” label. [1, pid; Guidance for programs]

The threat model openly names the dangerous boundary: a restricted child with the token and terminal access can register code that later runs with the user's full rights. Reporting parents should strip the token from children; even non-reporting launchers should strip it from restricted children and not forward it over SSH or into containers. Rex additionally documents rule filtering, checks against wrapped programs, and disabling resume as root or Windows SYSTEM. These are documented defenses, not independently verified implementation properties. [1, Security; 2; 3]

## Gaps & Limitations

### Recovery and versioning

This is application-directed relaunch, not process checkpoint/restore or a durable workflow engine. There is no report acknowledgement, acceptance receipt, transactional effect ledger, checkpoint schema, or guaranteed retention interval. A terminal may discard records; a missing application state file may yield an ordinary fresh start. Unsaved application work remains outside the contract. [1]

Protocol evolution uses unknown-key tolerance and the `need` list for keys an implementation must understand; there is no negotiated wire-version handshake. Revision 0.5 is the document revision, not a pinned Rex build. Bare executable names resolve against the *new* PATH; absolute paths reduce ambiguity but do not pin binary contents. State-format migrations, changed flags, and application downgrade compatibility remain application concerns. Rex documents refusing an unknown newer saved source, but this is not a general compatibility guarantee. [1, Syntax; Keys; 2, Debugging]

### Permissions, privacy, and cost

Records MUST be resumed as the same user, and persisted records must not be readable or writable by other users. That does not recreate a sandbox, prior reduced privileges, or revoked authorization. Rex's built-in Claude rule retains permission-affecting flags including `--dangerously-skip-permissions`; some other agent rules retain analogous bypass flags. Operators can deny these commands or explicitly drop such flags. Automatic resume deserves explicit policy, not blanket trust in an inherited session ID. [1, Command execution; 2; 3, Built-in Rules]

No environment export reduces one leak surface, but arguments can contain secrets. Rex documents **plaintext saved commands**, with 0600 files and 0700 directories on Linux/macOS/FreeBSD; encryption is future work, not a current guarantee. A shared server's account owns that state. The protocol token is a launch capability and must not be logged or forwarded. Base64 is encoding, not encryption. [1; 2]

Rex's privacy page says it has no telemetry or account/license checks, while documenting mandatory Mac update checks, optional remote/Tailscale traffic, and Apple/TestFlight reporting. Those are vendor disclosures, not traffic measurements, and exclude programs run inside Rex. Neither the protocol nor the reviewed pages establish permanent free pricing or an open-source license for Rex. The protocol itself specifies no paid API, but resumed applications can incur compute, model/API, network and external-action costs. No billing controls or cost benchmarks are supplied. [4]

### Evidence and maturity

The full public specification provides normative rules and examples, not a conformance report, benchmark, fault-injection study, or proof of deployment-wide interoperability. No implementation source or pinned build was established through the checked protocol/product pages; this review makes no claim about uninspected source availability. Public access to documentation is not permission to redistribute implementation code. No document license was identified on the reviewed specification; this review paraphrases and cites rather than extracts code.

POSIX concepts dominate the protocol and Windows mapping is left partly unspecified. Rex's actual shell/OS support must be checked separately. Runtime validation would need malformed reports, token leakage, restricted children, PATH changes, trust-rule changes, crash-between-save-and-launch, missing state, and uncertain external effects; none was performed. [1, Conventions; 2]

## Comparison

| Approach | What it offers | Important distinction |
|---|---|---|
| OSC 7577 | Application-declared argv, token-authenticated report, terminal-chosen resume | Portable proposal/contract, not a verified universal implementation or state engine. [1] |
| OSC 88 | Related vendor-neutral resume proposal, process-identity verification gate, command plus argument-tail string | The checked primary README specifies a gate, not no security; 7577 adds token knowledge and explicit argument boundaries. Neither proves effect idempotency. [5] |
| tmux-resurrect | Saved tmux layouts/directories and conservative program list; optional Vim/Neovim sessions; tmux-continuum for continuous saving | Useful existing option for tmux users. Its claimed idempotency concerns not recreating existing panes/windows, not arbitrary external operations. [6] |
| Zellij resurrection | Serialized layouts/commands, optional scrollback, explicit per-pane resurrection-command CLI | Existing integrated option. Commands are gated by “Press ENTER to run” unless forced; app-specific CLI coupling differs from a generic escape-sequence contract. [7] |

Prefer existing tmux/Zellij recovery if it already meets the user's needs; study OSC 7577 when implementing cross-terminal app cooperation. For reliable business operations, choose an application/workflow design with durable state and effect reconciliation rather than treating terminal relaunch as that layer.

## Verification & Provenance

- Anonymous full text returned HTTP 200 and supplied canonical URL/title in Markdown frontmatter. The full document through Revision history was read, including material beyond the fetch display limit.
- Hash above is SHA-256 of the returned Markdown content, excluding the fetch wrapper, with trailing whitespace normalized to one final LF; it is not an HTML/network-response hash. No source author was inferred from URL alone: the page identifies Rex/Superlogical, and the documentation index provides publication context. [1, 8]
- Checked linked sources below anonymously on 2026-12-03; these are living pages, not pinned implementation revisions. No source commands were run.
- Artifact checks cover citations, public-only content, template CSS/JS preservation, safe links, placeholder removal, HTML structure and task-only diff. They do not validate Rex behavior.

## Sources

1. [Program Resume Protocol](https://www.superlogical.com/rex/docs/build/program-resume), full text, revision 0.5. Sections cited above.
2. [Session Restore](https://www.superlogical.com/rex/docs/features/session-restore), product behavior, support table, storage and failure handling.
3. [Resume Rules](https://www.superlogical.com/rex/docs/customize/resume-rules), How Rex Decides and Built-in Rules; targeted sections checked.
4. [Privacy & Telemetry](https://www.superlogical.com/rex/docs/reference/privacy), vendor disclosures.
5. [OSC 88 primary README](https://github.com/otty-sh/osc-88), proposal and verification requirements.
6. [tmux-resurrect primary README](https://github.com/tmux-plugins/tmux-resurrect), scope, conservative defaults and pane/window idempotency.
7. [Zellij Session Resurrection](https://zellij.dev/documentation/session-resurrection.html), saved state, command override and confirmation gate.
8. [Rex documentation index](https://www.superlogical.com/rex/docs/), publication context and primary-doc links.

---

**Attribution:** Superlogical, Rex documentation, [Program Resume Protocol](https://www.superlogical.com/rex/docs/build/program-resume). Documentation license not identified; independent commentary, no implementation-code extraction.
