# imsg (ehmo/imsg): scoped operational review

**Repo:** https://github.com/ehmo/imsg

**License:** Custom MITNC-1.0 (LicenseRef-MITNC-1.0), not ordinary MIT; separate third-party notices.

**Reviewed:** 2026-12-23 (UTC)

**Revision:** 2c7ceb08d1b92a948482287bc84cfdd64715e891; v0.1.0 resolves to this commit.

**Verification:** Static public-file review only; no installation, builds, upstream tests, account access or messages.

**Stack:** Rust 2021; manifest minimum Rust 1.88; CLI and library; Serde JSON local storage.

**What it is:** A public Rust iMessage client project. This review covers only distribution, licensing, ordinary message-record storage and filesystem persistence—not the protocol implementation.

---

## Verdict

⚠️ **Interesting operational engineering, not a deployment recommendation.** The inspected Unix save path uses exclusive temporary files, restrictive file modes, file synchronization and rename. Its directory-permission repair nevertheless discards errors, and file replacement is not a complete power-loss durability guarantee. A successful CI run and published binaries do not establish account safety or reliable messaging.

**Scope boundary:** Cryptographic and attestation functionality was not assessed. No bypass, protection-disabling setup, signing/key extraction or protocol-reconstruction procedures are included. This is not a full security audit, interoperability assessment or endorsement of operating the client. Do not weaken platform protections to evaluate it.

## What was reviewed

Anonymous GitHub metadata, the revision/tag association, LICENSE, NOTICE, Cargo.toml, the two build workflows, the Homebrew formula, and selected non-cryptographic portions of src/store.rs: message/conversation record fields, open/save, and filesystem helpers. Mixed protocol-state portions were excluded. CLI retry/idempotency, attachment path validation, actual receipt handling, deletion/retention behavior and account lifecycle remain unassessed; storage fields alone cannot prove those behaviors.

## Findings

### 1. Permission intent is stronger than permission-error handling

The store reads JSON records containing message text, subjects, sender identifiers, edit text and local attachment paths. Treat its files, backups and diagnostics as sensitive message data. The Unix helper requests a 0700 directory, and save creates a new temporary file with 0600 permissions before synchronizing and renaming it. These are useful defensive choices. However, the helper explicitly ignores the result of changing directory permissions. A failed repair can therefore return success; whether later I/O succeeds depends on the filesystem and caller permissions. This is a conditional error-handling defect, not a demonstrated disclosure. Existing file permissions are not explicitly repaired on the read path. [record fields](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/src/store.rs#L24-L88), [open/save](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/src/store.rs#L209-L240), [helpers](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/src/store.rs#L643-L697).

**Defensive priority:** surface permission-repair failures, verify the intended directory policy, and test failure cases with synthetic data. Do not infer message-file privacy merely from a successful open.

### 2. Atomic replacement is not the same as complete crash durability

On Unix, the helper synchronizes the temporary file and then renames it. No subsequent parent-directory synchronization appears in that helper, so persistence of the directory-entry update after abrupt power loss is not established by this code alone. Write/sync/rename errors also return without explicit temporary-file cleanup in the helper. The non-Unix branch directly writes the destination and does not implement the same atomic replacement or Unix modes. These are static observations, not reproduced crash or resource-exhaustion results. [save helper](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/src/store.rs#L665-L697).

**Defensive priority:** specify supported filesystem/platform guarantees, check error cleanup and power-loss behavior, and separately define backup and retention policy. Nothing here establishes message deletion or remote unsend semantics.

### 3. Release provenance needs a precise distinction between tag and branch

The public v0.1.0 release lists Linux x86_64 and macOS arm64 archives plus a checksum manifest. The manifest version and release tag agree, and the tag resolves to the reviewed commit. Assets were not downloaded or independently rebuilt. The formula is HEAD-only on main: its installed source can move independently of v0.1.0. The release workflow's manual tag input names the archive/release but is not passed to checkout as a ref, so a manual run requires explicit source/ref checking rather than assuming its label proves the source revision. This observation is not a claim that the published release is mismatched. [release](https://github.com/ehmo/imsg/releases/tag/v0.1.0), [manifest](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/Cargo.toml), [formula](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/Formula/imsg.rb), [workflow](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/.github/workflows/release.yml).

### 4. CI evidence exists, but it is not live-service evidence

The workflow defines Linux/macOS checking and a locked offline test suite; it triggers on main pushes or manual dispatch, not pull requests. GitHub reports successful CI and Release runs for the pinned commit. No upstream code or tests were run for this review, and test internals involving excluded functionality were not inspected. These green statuses do not verify live delivery, duplicate-send prevention, receipts, account restrictions or protection-preserving setup. [CI definition](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/.github/workflows/ci.yml), [CI run](https://github.com/ehmo/imsg/actions/runs/51399612468), [Release run](https://github.com/ehmo/imsg/actions/runs/51399617310).

## License and reuse

The actual license is a custom MIT-derived text with an excluded-party restriction and notice/flow-down conditions; calling it simply “MIT” would omit material terms. GitHub reports NOASSERTION rather than a standard SPDX license. NOTICE identifies separately licensed components. This review reproduces no upstream implementation and makes no conclusion about legal enforceability or overall license compatibility. Check the actual terms before reuse. [LICENSE](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/LICENSE), [NOTICE](https://github.com/ehmo/imsg/blob/2c7ceb08d1b92a948482287bc84cfdd64715e891/NOTICE).

## Operational fit and alternatives

For everyday messaging, prefer a supported first-party client rather than treating this limited review as approval to connect a primary account. For engineers comparing automation approaches, the existing [Blip review](https://github.com/RueClaw/public-data/blob/main/reviews/nixfred-blip.md) discusses a different Mac-bridge architecture; it is a comparison reference, not a newly verified alternative or migration recommendation. The useful takeaway here is defensive filesystem and release-evidence review, not deployment instructions.

## Safe first experiment

Use the companion guide's illustrative permission-failure switch. Observe that the helper can report success while a failed permission change leaves the prior directory mode unchanged; then reset the switch. It is a synthetic explanation, not an executed imsg test. A real fix would need independently isolated filesystem tests using invented message data, without accounts, protocol setup or private files.

## Evidence limits and freshness

GitHub metadata at retrieval on 2026-12-23 reported 102 stars, 18 forks and zero open issues; the repository was public and unarchived. These are a dated snapshot, not quality evidence. The reported last push was 2026-12-23T17:52:49Z; v0.1.0 was published at 17:56:37Z that day. Source and release association were checked anonymously via GitHub's public API. No binary integrity, reproducibility, runtime resource use, private-data redaction, retention guarantee, end-to-end delivery, cryptographic correctness or attestation behavior was verified. The limited storage inspection does not establish the behavior of every caller or platform.

**Attribution:** ehmo/imsg; copyright notice names Rasty Turek (2026). Custom MITNC-1.0 and separate third-party terms. Analysis and illustrative guide are original; no source implementation is extracted.
