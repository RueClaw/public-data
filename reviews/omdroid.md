# Omdroid (zweck/omdroid)

**Repo:** https://github.com/zweck/omdroid
**License:** MIT for repository code; bundled Termux, guest packages and other components retain GPL/LGPL and other licenses. Not an MIT-only APK.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** `8f1d2633296054ca39988c0c4c3ce6e55d1341aa`, main and `v0.0.25-alpha`; scope: Android host, guest overlay/packager, manifests, tests, CI and public documentation. Submodule pointers inspected; their full source and release binaries were not audited.
**Verification:** Static review only. Anonymous public GitHub metadata and source retrieval succeeded. No source execution, builds, installs, device probes, account login or model downloads; no upstream tests run locally.
**Stack:** Kotlin/Android, embedded Termux:X11, PRoot, Arch Linux ARM, cage/wlroots, patched Hyprland/aquamarine/Mesa, Quickshell/QML, Bash/Python.
**What it is:** A single-APK experimental Omarchy desktop for unrooted ARM64 Android, with mobile UI, external-display adaptation and Android integration. It is neither a VM nor an isolated coding-agent appliance.

---

## Verdict

⚠️ **Interesting — unusually well-instrumented desktop integration, not a safe daily-driver sandbox.** The nested compositor and host/guest lifecycle work is substantive, and the project documents failed and unproven paths unusually candidly. Broad phone-storage access, unsandboxed browser/optional agent execution, fragile guest upgrades and narrow hardware evidence make a spare-device experiment the appropriate fit.

## What It Is

Omdroid packages a Linux userspace and desktop inside an Android app, avoiding bootloader unlocking and Android root. Its current path is Android surface → embedded Xlorie → cage/wlroots → Hyprland → Omarchy shell/apps. The older Phoshdroid identity survives in the package ID, and the architecture proposal still describes Weston; current startup scripts, not that historical proposal, establish the cage path. [S1, S2]

Mobile mode vendors five Omamobile plugin trees: bar, quick settings, launcher/dock, back gesture and recent apps. Docking moves the display surface and switches the shell presentation while trying to preserve applications. This is aimed at technically comfortable users wanting the same Linux workspace on a phone/tablet and monitor, not general Android application compatibility. [S1, S2]

The latest release observed was **v0.0.25-alpha**, published **2026-11-29 13:07:47 UTC**, on the reviewed SHA. GitHub marks it `prerelease=false` despite its alpha name; that is metadata, not a stability endorsement. Its sole APK is **1,125,144,038 bytes**; GitHub reports SHA-256 `223252365c09b90372306bb87fc1d6acd3fa9df458e41f2389c3850ddef3117d`. We did not download or hash it. The README still calls v0.0.23-alpha current. At retrieval the repository had 217 stars, 8 forks, last push 2026-11-29 13:05:40 UTC and two open issue/PR entries; these are mutable context, not quality evidence. [S1, S3]

## Stack

| Layer | Tech |
|---|---|
| Android host | Kotlin 2.1.0, Java 17, SDK 35; minimum SDK 31 (Android 12) |
| Build | Gradle 8.11.1, AGP 8.7.3; native ARM64 libraries and embedded Termux submodules |
| Desktop | Arch Linux ARM, cage/wlroots, patched Hyprland, aquamarine/Mesa, Quickshell |
| Integration | Kotlin foreground service, file mailboxes, Unix socket fake-root broker, Bash/Python overlays |
| Persistence | App-private extracted filesystem, preferences, guest configuration and completion markers; no database server |
| Tests | JUnit 5, MockK, Robolectric, Python/Node/shell checks |

Build manifests and source tree support this inventory. [S4]

## Key Features

### A genuine nested desktop, with mobile affordances
The compositor chain is implemented rather than a remote-streaming placeholder. Session scripts launch cage and Hyprland; host geometry and guest watchers fit outputs and relay focus/keyboard changes. Android-to-guest radio/settings bridges report observed state and expire stale data rather than inventing successful changes. The settings mailbox accepts named actions, rejects old/oversized requests and opens files without following symlinks. These are useful integration patterns, although the guest remains within the same app authority. [S2, S5]

### Hardware evidence is detailed, but narrow
The README separates measured claims from unverified behavior: tablet cold starts, injected touch/key events, dock trials and newer soft-keyboard measurements on a foldable phone. Most touchscreen evidence is synthetic input, not measured human gestures. New monitor-relayout changes lack rotation/fold/docked regression coverage; X11 focus detection remains unproven. Reported startup/CPU improvements span different builds and modes, so they are not a reproducible cross-device benchmark. The open Mali/VirGL discussion is a user report, not broad GPU certification. [S1, S3]

### Optional coding-agent integration is explicitly full-access
The desktop agents panel can launch separately installed/signed-in Codex. The launcher asks for local consent, refuses a first noninteractive launch without consent, and runs `--no-daemon --sandbox danger-full-access --ask-for-approval on-request`. The consent file is a user convention, writable by guest processes, not isolation. Revoking it affects future launches only. The project correctly says on-request approval is not an approval for every command. No model runtime or subscription is included. [S6]

## Architecture

`LauncherActivity` and `ProotService` own extraction, foreground lifecycle, display routing, broker/audio processes and exit handling. Pure decision objects isolate launch readiness, UI mode, geometry and sharing policy for testing. Readiness uses a guest marker, a 25-second-aged Hyprland-instance fallback, or a 120-second hard timeout; a fallback is weaker evidence than a drawn desktop. The service uses `START_NOT_STICKY` and deliberately avoids silently resurrecting a session from a null restart intent. [S7]

PRoot maps the desktop to fake UID 1000 and runs a second fake-root PRoot for `sudo`. That broker uses a private Unix socket, same-app peer-UID validation, bounded frame sizes and a restricted default environment. It grants compatibility with package tooling, not Android root. This is not a multi-user authorization system: guest workloads share the app UID and its permitted resources. [S8]

The guest packager verifies a pinned upstream omarchy-android v0.1.1 bundle and separate cage/wlroots/libliftoff package hashes. The latter URLs use HTTP, but the committed SHA-256 checks reject altered bytes; this still does not prove the artifacts or pinned source are trustworthy. Some packages are extracted outside the pacman database. Submodules are pinned to Termux app `3e3b93a5b004dc366a5496926474221e1147f634` and X11 `ccc30348f6aec00d250baa7ed0927c536a7bf313`. No recursive source audit or binary-to-source reproducibility check was performed. [S4, S9]

## Security, Authority, Privacy and Cost

- **Storage sharing is now opt-out by default.** `ShareRule` makes absent/unknown preferences `on`; explicit `off`/`auto` survive. The installer attempts all-files access, secure-settings, system-settings and notification grants. With broad storage permission, both desktop and fake-root broker bind phone storage into the guest. Android still protects other apps’ private directories; this is not unrestricted Android root. Without the grant, the bind exists but visibility is restricted. The release notes expressly leave a never-before-granted fresh-install path unverified. [S3, S10]
- **Browsers/agents are not safely contained by PRoot.** The README documents Chromium-family `--no-sandbox` and Brave `--password-store=basic`; do not treat guest browser credentials as protected by a normal desktop keyring. Optional Codex can access the same permitted files/services, including shared storage; provider data handling and paid usage remain separate user decisions. No enforced token/spend budget was identified in the launcher. [S1, S6]
- **Local IPC is not automatically private.** NativeAudio starts PulseAudio TCP on loopback port 4715 with a loopback IP ACL, not a per-client credential boundary. This is not a public-network listener, but another local app able to connect may reach the audio service. Device/SELinux reachability and consequences were not tested. The main X11 activity is actually exported, contrary to a neighboring comment claiming otherwise; merged-manifest and intent-handler audit remains necessary before asserting a concrete cross-app exploit. [S11]
- **Archive extraction trusts packaged input.** `AssetExtractor` uses archive member/link names to create files without an explicit root-containment check. It is consuming bundled assets, not an exposed arbitrary-upload service; the risk is a malicious/replaced payload or future reuse with untrusted archives, not a demonstrated remote attack. Containment and symlink-safe writes would harden this trust boundary. [S12]
- **The document provider has useful but incomplete defenses.** It is protected by Android `MANAGE_DOCUMENTS` and URI grants, and its resolver restricts guest paths and link hops. However, link targets containing nested symlink components deserve further scrutiny: `follow()` normalizes a target and checks that resulting full path rather than rewalking every target component; file opens also follow a separate resolution step. Do not claim race-proof containment. The provider logs document paths/names, so debug logs can disclose metadata. No exploit was run. [S10]
- **Costs are primarily local resources.** There is no required hosted backend shown in the core launch path. Budget for the ~1.13 GB APK, extracted guest storage, several GB of build space, CPU/battery overhead and network package downloads. Optional coding services have their own account/pricing and network disclosures. “Local desktop” does not mean every guest app stays offline. [S1, S6, S9]

## Persistence and Recovery

The rootfs survives APK updates in app-private storage; uninstalling or clearing app data deletes it, and Android backup is disabled. Copy important guest work elsewhere before experiments. The Android document provider offers a transfer route, not a tested backup/restore system. [S1, S10]

Extraction marks completion at the end and skips already-marked trees. Missing hard-link targets can be counted/skipped while still producing the completion marker; partial extraction retries are not transactional rollback. APK overlays update changed files before startup using temporary-file rename, with an in-place fallback; they never remove obsolete files and overwrite edited packaged overlay files. This is a practical update path, not versioned filesystem migration or rollback. [S7, S12]

Full Arch upgrades are specifically discouraged because pinned Hyprland/Mesa/library ABIs can break. Wrapper checks block common `yay`/`pacman` upgrade forms, but direct binaries/other routes bypass them; the documented repair is a fresh guest. Desktop session continuity during resizing is not crash recovery, and neither service restarts nor overlay synchronization recovers unsaved app work. [S1, S8]

## Quality, Tests, CI and Licensing

There are **42 Kotlin test files** in the reviewed tree, plus guest/tool tests. GitHub reported [CI run 46265631265](https://github.com/zweck/omdroid/actions/runs/46265631265) successful for the exact reviewed SHA. The workflow runs lint, app unit tests and Python/Node/shell integration checks; it does not assemble the distributable APK or test hardware. Lint is configured not to abort on errors, release lint checks are disabled, and the large real-image extraction test is opt-in through `OMDROID_IMAGE`. A green job therefore does not prove a complete installable image, permission grants, device compatibility or security. We ran none of these tests ourselves. [S4, S12, S13]

The build signs release with the debug configuration, and the README says only debug builds are currently usable because release asset compression runs out of memory. Release digest metadata is useful, but we did not independently verify the APK signature, payload or provenance. README statements about a nonexistent audio bridge are stale relative to the current NativeAudio implementation; implementation presence still does not prove audible output on hardware. These inconsistencies warrant reading revision-pinned code and release notes together. [S1, S4, S11]

The top-level MIT license credits Phil Hauser (2026), and vendored Omamobile has attribution/license files. Termux and Termux:X11 introduce GPL obligations, Quickshell/Qt LGPL/GPL terms, and the guest distribution contains many separately licensed packages. Preserve notices and review corresponding-source/relinking/distribution obligations for any shipped derivative; the MIT top-level file is not blanket permission to redistribute the entire APK under MIT alone. No complete license-compliance audit was conducted. [S1, S14]

## Comparison

| Aspect | Omdroid | omarchy-android | Termux + PRoot-Distro + Termux:X11 |
|---|---|---|---|
| Delivery | Single integrated APK and mobile/dock glue | Script/bundle-based rootless Omarchy stack | Modular terminal, distro management and X server |
| Best fit | Spare-device Omarchy UX experiments | Users wanting the underlying Omarchy port | Users preferring a smaller, more manually composed Linux environment |
| Trust boundary | Android app UID; phone sharing defaults on | PRoot is explicitly not a security boundary; sharing documented off by default | PRoot still is not a VM; configuration and app permissions matter |
| Main tradeoff | Convenient integration, pinned image and broad permission surface | More manual setup; same patched-stack constraints | Less Omdroid-specific mobile/dock automation; more assembly work |

Alternative project pages were checked publicly on the review date; their full implementations were not audited: [omarchy-android](https://github.com/BlackFireAlex/omarchy-android), [PRoot-Distro](https://github.com/termux/proot-distro), [Termux:X11](https://github.com/termux/termux-x11). For isolated coding-agent work, a separately secured remote development host is a more appropriate boundary than any local PRoot desktop.

## Self-Hosting Notes

This is local Android deployment, not a web service: no reverse proxy, CORS configuration or server account system is needed for the core desktop. Use a spare ARM64 Android 12+ device, preserve guest files externally and review every special permission before installation. Consider disabling phone sharing and keeping browser/account secrets out of the guest. Do not disable Android protections merely to make a benchmark pass.

Before daily use, require fresh-install verification on the actual device, tested backup/restore, predictable signing/update provenance, sandbox-aware browsing/agent policy and regression coverage for rotation/docking/keyboard changes. This review intentionally installed nothing and provides no claim that those gates pass.

## Evidence and Provenance

All source links below are pinned to the reviewed commit. Public repository, release, issue and CI metadata were retrieved anonymously on 2026-11-29 UTC; they can change. No private context, device data or credentials were used.

- **S1:** [README.md](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/README.md).
- **S2:** [start.sh](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/start.sh), [session-child.sh](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/session-child.sh), [ARCHITECTURE.md](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/docs/omarchy/ARCHITECTURE.md).
- **S3:** [release](https://github.com/zweck/omdroid/releases/tag/v0.0.25-alpha), [public metadata](https://api.github.com/repos/zweck/omdroid), [Mali issue](https://github.com/zweck/omdroid/issues/25), [Chromium PR](https://github.com/zweck/omdroid/pull/24).
- **S4:** [build.gradle.kts](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/build.gradle.kts), [libs.versions.toml](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/gradle/libs.versions.toml), [settings.gradle.kts](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/settings.gradle.kts), [.gitmodules](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/.gitmodules).
- **S5:** [AndroidControls.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/settings/AndroidControls.kt), [AndroidControlRequests.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/settings/AndroidControlRequests.kt).
- **S6:** [agents.md](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/docs/omarchy/agents.md), [omdroid-codex](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/complete/bin/omdroid-codex).
- **S7:** [ProotService.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/proot/ProotService.kt), [LaunchReadiness.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/launch/LaunchReadiness.kt), [GuestOverlay.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/launch/GuestOverlay.kt).
- **S8:** [ProotCommandBuilder.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/proot/ProotCommandBuilder.kt), [omdroid-rootd.py](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/omdroid-rootd.py).
- **S9:** [package-omarchy-rootfs.sh](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/package-omarchy-rootfs.sh).
- **S10:** [ShareRule.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/storage/ShareRule.kt), [GuestTree.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/storage/GuestTree.kt), [OmdroidDocumentsProvider.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/storage/OmdroidDocumentsProvider.kt), [AndroidManifest.xml](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/AndroidManifest.xml), [install.sh](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/docs/omarchy/tools/install.sh).
- **S11:** [NativeAudio.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/proot/NativeAudio.kt), [AndroidManifest.xml](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/AndroidManifest.xml).
- **S12:** [AssetExtractor.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/main/kotlin/com/phoshdroid/app/extraction/AssetExtractor.kt), [AssetExtractorTest.kt](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/app/src/test/kotlin/com/phoshdroid/app/extraction/AssetExtractorTest.kt).
- **S13:** [ci.yml](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/.github/workflows/ci.yml).
- **S14:** [LICENSE](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/LICENSE), [LICENSE](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/omamobile/LICENSE), [SOURCE.md](https://github.com/zweck/omdroid/blob/8f1d2633296054ca39988c0c4c3ce6e55d1341aa/rootfs/overlay/etc/phoshdroid/omamobile/SOURCE.md).

---

**Attribution:** zweck/omdroid, Phil Hauser; MIT repository code, separately licensed bundled components. Analysis only; no source extraction.
