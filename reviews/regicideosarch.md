# RegicideOSArch (awdemos/RegicideOSArch)

**Repo:** https://github.com/awdemos/RegicideOSArch
**License:** README declares GNU GPL v3.0; no tracked LICENSE/COPYING text or package license field was found. Confirm intended terms and notices before redistribution; bundled packages have their own licenses.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** 4f0bf5c1451c55a93573c7d01f941f0f611bf159; main, whole-repository static scope with focus on Python updater, Dagger pipelines, image builders, post-install scripts and tests. Asterinas submodule was not fetched or audited.
**Verification:** Anonymous HTTPS source/metadata retrieval and static inspection only. No source execution, installation, tests, image builds/boots, live service probes or hardware changes.
**Stack:** Python 3.12+, Bash, Dagger, Arch/pacman, Btrfs/OverlayFS, COSMIC, QEMU, systemd/GRUB.
**What it is:** An experimental Arch desktop image build system and root-privileged update/rollback toolkit, not a finished AI operating system or generally certified installer.

---

## Verdict

📚 **Study the image/update design; do not rely on its recovery promises for a primary machine.** The repository contains real build plumbing, archive hardening and regression tests, and candidly reports its runtime gaps. However, permissive default access, a TLS-verification bypass in a build dependency path, and mismatches between boot construction and A/B update code need resolution before deployment. Treat its “immutable,” “encrypted” and “AI-native” descriptions as qualified goals rather than comprehensive guarantees.

## What It Is

RegicideOSArch is awdemos’s Arch-based side project alongside the Gentoo RegicideOS. It assembles COSMIC desktop images with container tooling and NVIDIA support, plus x86_64, ARM64, WSL and experimental ARM64 ext4/unkernel output paths. The normal distribution uses Linux; Asterinas is a separate research harness, not its production kernel. [S1, S2]

Its substantive custom runtime is a small Python package exposing package transactions, snapshot rollback and root-image installation. The AI CLI installation is real, but the optional workforce installer explicitly skips absent source assets; those assets are not present in this checkout. README discussion of regicideDB/Turso is not evidence of a shipped, audited agent runtime. [S3, S4]

The anonymous metadata snapshot reported 3 stars, 1 fork, no open issues, and last push at 2026-12-02T22:28:03Z. The issues endpoint returned six closed pull requests and no ordinary issues. These are activity observations, not safety evidence. Latest published release was **v0.0.4**, source-only with zero uploaded assets; tag object 9ef93d4c7977c1a2e37066b905cd9318880f6d17 resolves to commit bc44f8941f2aec6fe336223d33991f8ec995e369, not the reviewed HEAD. Its publication timestamp is 2026-09-13T00:36:12Z. README separately points to an older ISO hosted in the sibling Gentoo repository; that artifact was not downloaded or verified. [S1, M1–M3]

## Stack

| Layer | Tech |
|-------|------|
| Image assembly | Python Dagger SDK; common package/cache helpers and per-target pipelines |
| Provisioning | Bash post-install stages; Arch package lists; optional npm and Flatpak downloads |
| Desktop/runtime | COSMIC, Linux, Podman, Distrobox; optional NVIDIA drivers |
| Storage | ROOTS, OVERLAY and HOME layouts; Btrfs subvolumes plus writable OverlayFS |
| Boot | QEMU/UEFI; x86 builder installs GRUB, A/B manager assumes systemd-boot |
| Management | Standard-library Python CLI; pacman, Btrfs, mkinitcpio subprocesses |
| Validation | pytest sources, archive regressions, privileged loop-device integration and VM smoke scripts |

## Key Features

### Useful decomposition, not an appliance

Dagger separates package assembly and exports from shell disk builders; post-install work is split into domain stages. Base containers have digest pins, and Python dependencies have a lockfile. This makes the intent inspectable, but rolling pacman packages, current npm installs and first-boot Flatpaks still make output time-dependent. The repository is more useful to distribution engineers than users seeking an install-and-forget desktop. [S3–S6]

### Archive defenses are substantive

Image installation requires a caller-supplied SHA256 or an explicit development bypass, copies the input into a private staging file before verification, validates archive paths/link interactions, rejects special files and duplicate symlink conflicts, and stages extraction before handoff. Error handling attempts restoration and retains a backup when handoff recovery is incomplete. These are valuable controls, not proof of a complete privileged parser audit; the image’s reseed script is subsequently executed as root, so accepting an image still means trusting its publisher. [S7, S8]

### Snapshots and A/B roots are separate mechanisms

Package updates snapshot the writable etc/var/usr subvolumes. Root-image A/B mode is opt-in via --ab; the documented default image install instead replaces the target root’s entries. Snapshot storage is actually on OVERLAY, correcting a cross-filesystem problem, while README still describes storage under ROOTS. Neither mechanism is an off-device backup. [S7, S9–S12]

## Architecture

The build graph is roughly: pinned container base → current packages → post-install stages → rootfs archive → SquashFS/live ISO or host/VM disk builder. Runtime package changes go through pacman and snapshot bookkeeping; image changes go through staged archive extraction, optional slot activation, and boot entry rewriting. There is no web-service authentication/CORS boundary here: the important boundaries are host root, image publisher, package registries, guest access and boot/recovery state. [S3, S5–S12]

### High-priority security and privacy findings

1. **Development access defaults are unsafe on a reachable machine.** The image creates a known-password default user, grants wheel passwordless unrestricted sudo, deletes the root password rather than locking it, and enables sshd. README’s description of the root password disagrees with the script. A separate recovery password hash is baked into recovery files. Exact empty-password login behavior depends on PAM/SSH configuration, but changing only the user password does not remove the broad sudo policy or fix root/recovery access. No network login was attempted. [S13, S14]
2. **One builder dependency path bypasses TLS verification.** The VM-image wrapper fetches gptfdisk metadata and its package with curl -k, extracts the archive without a visible signature/checksum gate in that path, and stages its binaries; the guest builder copies these into /usr. This permits network substitution where the attacker can intercept that connection. Pacman’s usual trust checks elsewhere do not protect this direct extraction path. Remove the bypass and verify authenticated package signatures before using downloaded tools. [S15, S16]
3. **“Encrypted” does not mean user-data encryption here.** The x86 builder encrypts ROOTS with LUKS2/PBKDF2 for GRUB compatibility, while it formats OVERLAY and HOME separately without encryption. User files and mutable application/configuration data therefore are not covered by that ROOTS option. Protect those partitions separately if confidentiality is required. [S17]
4. **Checksums are not publisher authentication.** Installation’s mandatory digest is a good integrity control, but source authenticity depends on where the expected digest comes from. Fetch allows HTTP as well as HTTPS, follows urllib transport behavior, and has no explicit total-size quota. No signed release-manifest verification, anti-rollback version policy or reproducible-build attestation was found in the examined updater/release path. Prefer independently authenticated release metadata; do not use the development bypass. [S7, S8, S18]
5. **AI and first-boot networking widen the trust surface.** OpenCode is installed globally through an unversioned npm request that permits its install scripts, and installation failure is ignored. Flatpaks can be fetched on first boot; failures can still be followed by a completion marker. No application-level telemetry conclusion can be drawn from these install hooks. Model-provider prompts/files, accounts, retention and costs depend on later configuration and upstream software, not an audited local-only promise. [S4, S6, S23]

### Recovery and data-loss limitations

**A/B boot integration is incomplete in the inspected paths.** The x86 builder installs GRUB using /boot/efi, whereas boot_entry.py writes systemd-boot entries under /boot/loader. The latter discovers kernel names inside each slot but emits ESP-root filenames without copying slot kernels/initramfs to the ESP or giving each slot separate boot assets. It writes the active marker before entry synchronization and has no overall transaction rollback if synchronization fails. This is a static integration mismatch, not a reproduced boot failure. File-existence “verification” and the loop-device integration test’s empty kernel files cannot establish bootability. Encrypted GRUB compatibility is not supplied by those systemd-boot entries. [S10, S11, S17, S19]

**Overlay rollback is neither a whole-system transaction nor application-consistent backup.** Creation/restoration iterates etc, var and usr separately; there is no application quiescing. Rolling back var can discard newer database or application state while HOME stays newer. Boot revert checks the snapshot path before its helper mounts OVERLAY, so startup depends on mount ordering; the unit does not explicitly require the snapshot filesystem mount. Missing targets cancel the revert; missing component snapshots are skipped. Recovery needs actual cold-boot and interrupted-write validation, not only mocked sequencing. [S9, S12, S20, S24]

**Failure handling does not cover every transaction stage.** A nonzero pacman result schedules rollback, but a later post-snapshot, retention or mkinitcpio failure is outside that branch. The snapshots exclude boot assets. Sync invokes pacman -Sy separately from upgrade’s -Su, making sync-then-install a partial-upgrade hazard on Arch. Direct-root image handoff renames individual entries and handles exceptions, not a power-loss-atomic filesystem transaction; it deletes its backup before running the image-provided reseed helper. Existing overlay files are not a versioned counterpart of the new root merely because directory trees were reseeded. [S8–S12, S21, S25]

**Operational precautions:** preserve external backups of HOME, configuration, application data and boot/encryption material; rehearse recovery on disposable disks; verify the exact bootloader, ESP, mount layout and rollback target before use. USB-writing instructions destroy the selected device, and host loop-mount/chroot builders are privileged operations. A container build engine is not a blanket host-isolation guarantee. No install commands were run for this review. [S1, S17]

## Claims, Tests and Maturity

The project deserves credit for its explicit limitations. STATUS.md says final security review is pending and records a source-test result of **174 passed, 2 skipped out of 176 collected**, while stating that container/runtime blockers prevented fresh end-to-end builds, disposable-VM update/rollback checks and bare-metal certification. Those are **author-reported historical results**, not tests run by this review or proof of current HEAD. The status document’s symbolic HEAD description is weaker provenance than a fixed tested SHA. [S2]

Tests include real archive payload regressions, mocked command orchestration, privileged Btrfs integration and separate smoke scripts. No tracked GitHub Actions workflow was found. The A/B integration test checks generated configuration and fake boot files, not an actual boot. The Rust badge and Asterinas harness do not turn the Python/Bash/Linux distribution into a Rust kernel product. Performance modes and metric-generation code exist; comparative performance, hardware compatibility and recovery reliability were not measured here. [S1–S3, S19, S22]

## Comparison

| Aspect | RegicideOSArch | Alternative |
|--------|---------------|-------------|
| COSMIC on Arch | Custom images, overlays and updater | [Arch + COSMIC](https://wiki.archlinux.org/title/COSMIC): fewer custom recovery layers, but ordinary rolling-system maintenance remains the operator’s responsibility |
| Transactional desktop | Experimental A/B and overlay logic | [Fedora Silverblue](https://docs.fedoraproject.org/en-US/fedora-silverblue/): documented deployment/rollback model, different desktop/package workflow |
| Btrfs recovery | Custom snapshot naming and boot revert | [openSUSE Snapper](https://doc.opensuse.org/documentation/tumbleweed/snapper/): established snapshot administration; still not an external backup |

These are architectural alternatives, not side-by-side benchmarks or a certification of any installation. Prefer an established distribution for a primary workstation; choose this repository when the purpose is studying or improving its specific image pipeline.

## Self-Hosting Notes

This is an OS build/deployment project, not a hosted SaaS. Dagger needs a container engine; the documented nested build does not work through rootless Podman and suggests a rootful socket. Disk builders can partition, format, mount and chroot, while encrypted builds additionally handle passphrases. Start only in an isolated disposable build environment with no personal secrets or valuable attached disks, after auditing scripts and dependency authentication. Do not expose default accounts, VNC or forwarded SSH to untrusted networks. A working greeter would not validate package updates, encryption scope, A/B switching, rollback or power-failure recovery. [S1, S15–S17]

## Evidence and Limitations

All S-links below are pinned to the reviewed commit. Metadata endpoints and release pages are mutable, observed 2026-12-03 UTC. Only public source facts and independent static analysis are included. The source submodule, sibling release binaries, package internals, model-provider behavior and real machine execution were outside scope. No vulnerabilities were actively exploited; identified failures are code-path observations requiring isolated runtime confirmation. License declaration is present in README, but the full project license text was absent from the tracked tree and GitHub’s license field was null; no code was extracted for reuse.

- **S1:** [README.md](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/README.md)
- **S2:** [STATUS.md](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/STATUS.md)
- **S3:** [pyproject.toml](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/pyproject.toml)
- **S4:** [build-system/arch/post-install.d/56-ai-workforce.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/post-install.d/56-ai-workforce.sh)
- **S5:** [build-system/dagger_common.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/dagger_common.py)
- **S6:** [build-system/arch/post-install.d/70-flatpak-apps.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/post-install.d/70-flatpak-apps.sh)
- **S7:** [src/regicide_update/cli_image.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/cli_image.py)
- **S8:** [src/regicide_update/image.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/image.py)
- **S9:** [src/regicide_update/common.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/common.py)
- **S10:** [src/regicide_update/root_ab.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/root_ab.py)
- **S11:** [src/regicide_update/boot_entry.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/boot_entry.py)
- **S12:** [src/regicide_update/snapshots.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/snapshots.py)
- **S13:** [build-system/arch/post-install.d/10-users-sudo.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/post-install.d/10-users-sudo.sh)
- **S14:** [build-system/arch/post-install.d/40-services.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/post-install.d/40-services.sh)
- **S15:** [build-system/arch/build-vm-image.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/build-vm-image.sh)
- **S16:** [build-system/arch/vm-builder.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/vm-builder.sh)
- **S17:** [build-system/arch/build-qemu-image.sh](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/build-qemu-image.sh)
- **S18:** [src/regicide_update/validation.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/validation.py)
- **S19:** [tests/test_ab_root_integration.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/tests/test_ab_root_integration.py)
- **S20:** [src/regicide_update/boot_revert.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/boot_revert.py)
- **S21:** [src/regicide_update/cli_update.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/src/regicide_update/cli_update.py)
- **S22:** [tests/test_image.py](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/tests/test_image.py)
- **S23:** [AI CLI installation](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/post-install.d/55-ai-cli.sh)
- **S24:** [Boot revert service](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/data/regicide-rollback-apply.service)
- **S25:** [Overlay reseeding](https://github.com/awdemos/RegicideOSArch/blob/4f0bf5c1451c55a93573c7d01f941f0f611bf159/build-system/arch/seed-overlays.sh)
- **M1:** [Repository metadata](https://api.github.com/repos/awdemos/RegicideOSArch)
- **M2:** [v0.0.4 release](https://github.com/awdemos/RegicideOSArch/releases/tag/v0.0.4) and [release listing](https://api.github.com/repos/awdemos/RegicideOSArch/releases)
- **M3:** [Issues/PR metadata](https://api.github.com/repos/awdemos/RegicideOSArch/issues?state=all&per_page=100)

---

**Attribution:** awdemos/RegicideOSArch; README credits Andrew White and declares GNU GPL v3.0. Review is independent analysis; no source code redistributed.
