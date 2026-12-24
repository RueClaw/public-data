# Enclave: library and desktop, reviewed together

**Sources:** [AxxzyWasTaken/enclave-imsg](https://github.com/AxxzyWasTaken/enclave-imsg) + [AxxzyWasTaken/enclave-messages](https://github.com/AxxzyWasTaken/enclave-messages)
**Reviewed:** 2026-12-24 (UTC)
**Revisions:** library 11330c25c0a75826d08e02bcce78151960e5d870; desktop 49d46c41574a0f532ac127da457bf7ff396fdab8. Desktop actually pins library 72867dfad8a235301bb757ea9935ea7e54c8dc5c.
**License:** library custom MITNC-1.0 plus notices; desktop MIT OR Apache-2.0.
**Verification:** static public-source review. No upstream execution, installation, tests, accounts, devices, binaries or media. Only this review's original HTML was rendered. Twelve standalone/sanitized desktop/mobile combinations passed keyboard toggling, normal/reduced motion and applicable scripts-on/off checks with no overflow or browser errors. Representative before/after screenshots were inspected.
**Stack:** Rust library/CLI; Rust desktop workspace, rust-glass, channels, JSON persistence, Linux user service.

## Verdict

⚠️ **Interesting application engineering; not a deployment or security endorsement.** A real dependency pair with useful source pins and resource ownership, but unequal diagnostic redaction, configuration replacement and incomplete CI evidence. Cryptographic, PQ3, Secure Enclave and attestation claims are **unassessed**. This is not security validation.

## Relationship and provenance

The desktop manifest pins enclave-imsg and AxxzyWasTaken/rust-glass; its README links MasterKPG/rust-glass instead. Follow the manifest for actual dependency identity. Library version is 0.1.1 and desktop version 0.1.0. Neither repository listed a GitHub release at retrieval. [Desktop manifest][manifest], [library manifest][libmanifest], [desktop README][readme], [library releases](https://github.com/AxxzyWasTaken/enclave-imsg/releases), [desktop releases](https://github.com/AxxzyWasTaken/enclave-messages/releases).

The library README calls itself a fork of ehmo/imsg, and the desktop credits that upstream. GitHub metadata reports fork=false for both; README lineage is not a GitHub fork-network or compatibility guarantee. The inherited Homebrew formula still fetches **ehmo/imsg main**, not enclave-imsg. Do not treat it as an interchangeable install path. The separate [ehmo/imsg review](ehmo-imsg.md) does not validate this pair. [Library README][libreadme], [formula][formula], [library metadata](https://api.github.com/repos/AxxzyWasTaken/enclave-imsg), [desktop metadata](https://api.github.com/repos/AxxzyWasTaken/enclave-messages).

## Application flow and failure boundaries

### Sending is local state, not delivery

The composer inserts an optimistic Sending bubble with a temporary GUID, dispatches a backend command, then clears the draft. Attachment metadata errors become size zero at this handoff. This is evidence of responsive local state, not delivery or data loss; later validation, reconciliation, receipt accuracy and retries were not assessed. [Composer handoff][composer].

### Redacted file does not mean redacted stderr

The tee logger forwards the original record to env_logger **before** redacting the file/error-ring copy. A sensitive value in an enabled record can therefore reach stderr even when masked in the file. The user service may route stderr to its journal, with separate access and retention. This is a static sink-order finding, not proof that actual secrets were logged. Redact before fan-out or explicitly constrain and document the raw sink. [Logger][logger], [service][service].

The file logger rotates at a 2 MiB pre-write threshold, but ignores rename errors; failed rotation can leave it growing, and one record can exceed the threshold. New files request 0600 without repairing existing file modes. Directory permission repair is best-effort and only attempted for new directories. These are not strict retention or universal privacy guarantees. [Rotation and permissions][rotation].

### Store permissions and durability are separate

JSON persistence uses a new 0600 temporary file, file sync and rename. The directory helper requests 0700 but discards permission-change errors. There is no parent-directory sync after rename or explicit temporary-file cleanup on error in this helper. No disclosure or crash loss was reproduced. The store file is byte-identical at desktop's library pin and reviewed library HEAD, so this specific observation applies to both. Retention, backup deletion and attachment cleanup are not established. [Store open/save][store], [filesystem helpers][helpers], [dependency snapshot][pinstore].

### Resource ownership helps; installation still replaces configuration

The media helper owns child processes and attempts kill-and-wait cleanup on drop; private-file creation is exclusive and requests 0600. The fallback scratch-directory creation error is discarded. These are useful lifecycle patterns with a failure-reporting gap, not proof that all attachment paths are safe. No media was opened or played. [Process helper][process].

The user service specifies NoNewPrivileges and memory thresholds, not a complete filesystem sandbox. The installer rewrites executable paths for a custom prefix, but also overwrites the desktop entry/user unit and deletes a legacy unit without a backup/merge path. Existing customizations can be lost. Its build is not locked, and the desktop tree has no committed Cargo.lock: Git pins do not freeze all registry dependencies. Preserve configuration and establish a locked dependency snapshot before relying on repeatable builds. [Installer][installer], [service][service], [desktop tree][tree].

## Actual CI and release evidence

Library HEAD CI was **failure overall**: Ubuntu's job and offline-test step succeeded; macOS was cancelled with no listed steps. This is neither proof that tests failed nor a green platform matrix; no cause is inferred. Desktop Actions returned no runs and its pinned tree has no workflows. Test source presence is not execution evidence. No upstream tests were run here. [CI run][ci], [job metadata][jobs], [workflow][workflow], [desktop Actions](https://github.com/AxxzyWasTaken/enclave-messages/actions).

The library release workflow lists macOS arm64 and Linux x86_64, not Linux arm64. Its manual tag label is not passed as checkout's source ref. Workflow presence does not prove published binaries or reproducibility; neither repository had a release when checked. [Release workflow][release].

## License and fit

Desktop's MIT/Apache choice does not replace the library's custom excluded-party and notice/flow-down terms or third-party notices. No implementation is extracted; no legal enforceability or complete license-compatibility conclusion is made. [Library license][license], [NOTICE][notice], [desktop MIT][mit], [desktop Apache][apache].

Useful for studying UI handoff, diagnostic fan-out and subprocess ownership. Routine messaging should not rely on this review as deployment approval. Supported first-party clients are a different operational choice, not benchmarked here. No setup, authentication or protection-bypass procedure is supplied.

## Reviewed paths and exclusions

Read both package manifests/licenses; library NOTICE, CI/release workflows and formula; desktop installer, user service, backend manifest and media process helper. READMEs were inspected for identity, attribution and dependency claims. Targeted application excerpts: store open/save/filesystem helpers, composer send handoff and clipboard limit declarations, diagnostics sinks/rotation. Public listings and metadata were checked. Other acquired application files were not treated as reviewed implementation evidence.

Excluded: cryptographic/attestation implementation or weakness assessment, authentication reconstruction, protocol reverse engineering, key extraction, platform-protection bypass, account lifecycle, live network behavior, backend reconciliation, CLI execution, attachment parsing/end-to-end limits, actual retention/backup policies and comprehensive service confinement. Render checks concern this original guide only, not Enclave.

**Attribution:** AxxzyWasTaken; library license credits Rasty Turek (2026); upstream relationship credited by public READMEs. Original analysis and illustration; no upstream implementation reproduction.

[manifest]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/Cargo.toml
[libmanifest]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/Cargo.toml
[readme]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/README.md
[libreadme]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/README.md
[formula]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/Formula/imsg.rb
[composer]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/crates/messages-timeline-composer/src/composer.rs#L1783-L1903
[logger]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/crates/messages-backend/src/diagnostics.rs#L110-L145
[rotation]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/crates/messages-backend/src/diagnostics.rs#L299-L335
[service]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/contrib/enclave-messages.service
[store]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/src/store.rs#L282-L325
[helpers]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/src/store.rs#L1598-L1653
[pinstore]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/72867dfad8a235301bb757ea9935ea7e54c8dc5c/src/store.rs#L1598-L1653
[process]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/crates/enclave-media/src/process.rs
[installer]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/install.sh
[tree]: https://github.com/AxxzyWasTaken/enclave-messages/tree/49d46c41574a0f532ac127da457bf7ff396fdab8
[ci]: https://github.com/AxxzyWasTaken/enclave-imsg/actions/runs/51669122096
[jobs]: https://api.github.com/repos/AxxzyWasTaken/enclave-imsg/actions/runs/51669122096/jobs
[workflow]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/.github/workflows/ci.yml
[release]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/.github/workflows/release.yml
[license]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/LICENSE
[notice]: https://github.com/AxxzyWasTaken/enclave-imsg/blob/11330c25c0a75826d08e02bcce78151960e5d870/NOTICE
[mit]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/LICENSE-MIT
[apache]: https://github.com/AxxzyWasTaken/enclave-messages/blob/49d46c41574a0f532ac127da457bf7ff396fdab8/LICENSE-APACHE
