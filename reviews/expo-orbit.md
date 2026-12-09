# Expo Orbit (expo/orbit)

**Repo:** https://github.com/expo/orbit
**License:** MIT; retain notices. Dependencies and services have separate terms.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** f7fbdd617cb752f01b3374a46e069f32a7a56784 (main). Latest release expo-orbit-v2.10.0: bcf1b338535939a27be38cc5df5a2e6dd791addc, published 2026-12-08T19:02:23Z.
**Scope:** Desktop hosts, CLI, shared download/device/auth/state code, manifests and CI.
**Verification:** Static only; no source execution, tests, installs, account flows, paid services or device access.
**Stack:** TypeScript, React Native macOS, Electron/React Native Web, Expo, Swift/native tooling.
**What it is:** Desktop build installer, launcher and simulator/device manager for mobile developers.

## Verdict

⚠️ **Interesting — useful developer convenience, not an isolation boundary.** The shared UI/CLI design and EAS/local-build integration are compelling. Pilot with trusted builds and disposable test devices: device authority, account delegation, Electron helper exposure and uneven update verification merit explicit controls before broad rollout.

## What It Is

Orbit connects local app files, EAS builds/updates and Snack with development devices. It is not a build service, mobile operating system or general-purpose remote-control agent. Local-file workflows are distinct from Expo-account-backed project discovery and paid cloud simulator sessions. Current features include Apple-ID re-signing, free-account renewal, wireless iPhone pairing, development-build sign-in and an experimental macOS simulator camera. These are source/release capabilities, not hardware-verified findings. [1][2]

## Stack

| Layer | Technology |
|---|---|
| UI | React 19.2, Expo SDK 58, React Native/macOS 0.83, TypeScript |
| macOS | Native modules/Swift, Xcode/CocoaPods, current Hermes CLI configuration |
| Windows/Linux | Electron 34.5.8, React Native Web, Vite/Electron Forge |
| Commands | Commander CLI, child processes, shared Android/Apple adapters |
| Accounts | Apollo GraphQL, Expo sessions, ipa-resign Apple authentication/signing |
| State | MMKV/web localStorage, JSON, filesystem caches |
| Updates | Sparkle, Electron/Squirrel, custom Linux package updater |

Manifests establish this stack; dependencies were not installed. [3]

## Key Features and Platform Support

- Local APK and Apple app/archive installation; EAS project/build discovery and update/Snack launch. Android still needs SDK/ADB and emulator prerequisites. Provisioning, device trust and compatible builds remain necessary. [1][4]
- Local Apple simulators require macOS/Xcode. Windows/Linux do not acquire local iOS simulators by installing Orbit. Physical-iPhone USB/wireless paths are separate; 2.10.0 notes include Windows/Linux wireless fixes, but device/OS combinations were not tested. [2][4]
- The install command supports native macOS apps when no device ID is supplied. Artifacts are executable software, not passive previews. Simulator/device checks prevent obvious mismatches, not malicious publishers. [4]
- Release assets include macOS ZIP, x64 Windows installer/update package, amd64 DEB and x86_64 RPM; no Windows/Linux ARM packages were established. **Source macOS deployment target is 14.0, but the appcast advertises 10.15.** Do not rely on feed metadata alone. [2][5]
- Experimental simulator camera sources include real camera, image/video and QR content: another media/permission boundary. [2]

## Architecture

React calls native/menu-bar modules, which invoke the CLI and stream output into task state. CLI dispatch covers downloads, install, boot, pairing, re-signing and cloud sessions. eas-shared implements ADB/emulator, simctl/devicectl, USB and wireless pairing. The split is reusable, but UI/IPC-to-command boundaries are security-critical. [6]

macOS currently enables its Hermes-backed CLI. Electron serves bundled local web assets and forks a CLI. Main and auxiliary Electron windows explicitly set **webSecurity: false**: a concrete hardening concern, not proof of an exploitable renderer-to-host chain. [7]

## Device and Install Authority

Installation mutates devices and launches code. Android INSTALL_FAILED_UPDATE_INCOMPATIBLE triggers **automatic uninstall followed by reinstall**, potentially destroying app data. This is not a read-only dashboard. [4]

The Electron HTTP helper exposes status, device enumeration and open-link routes on four fallback ports. Express listen supplies no host, so it is **not explicitly loopback-bound**; actual reachability depends on host/firewall behavior. Its gate uses an Origin-derived domain allowlist including Expo domains and localhost, not a per-install token. Non-browser clients can forge Origin. Harden this boundary on shared/exposed networks; downstream URL checks remain, so this is not a claim of unrestricted remote command execution. [8]

CLI download/update/Expo Go paths validate initial URLs against picomatch trusted-source patterns, including Expo production/test defaults and custom additions. The download wrapper does not revalidate each redirect against the allowlist. A trusted hosting domain is not independent artifact identity or approval of every hosted app; avoid broad custom globs. [9][10]

## Download, Archive and Update Trust

The main build downloader streams to disk with a requested five-minute timeout, removes failed partial downloads and moves direct APKs after completion. SHA-256 names the URL cache directory; it **does not authenticate downloaded contents**. Cache checks largely use app discovery/Info.plist presence. [10]

Extraction tries system tar, then extract-zip or JS tar. No wrapper-level unpacked-byte, entry-count, nesting or expansion-ratio quota was found. Traversal/symlink behavior depends on native tools and libraries; no hostile archive was executed and no traversal exploit is asserted. Native-first fallback creates platform differences. [10]

Orbit application updates form a separate supply chain:

- macOS uses Sparkle with a GitHub-main appcast; CI configures notarization, but the current enclosure lacks edSignature and Info.plist lacks SUPublicEDKey. Configuration is not independent verification of released signatures. [5][11]
- Windows CI configures Azure signing of binaries/installers and Squirrel distribution. Released signatures were not downloaded or verified. [11]
- Linux downloads DEB/RPM and invokes pkexec with dpkg -i or rpm -i --force. SHA-256 checking is conditional on feed metadata; **2.10.0 Linux entries supply no hash**. HTTPS/GitHub and maintainer control remain essential; optional same-feed hashes are not an independent signed trust root. [12]

No reproducible-build or binary/source equivalence was established.

## Accounts and Privacy

Local installation does not inherently require EAS authentication. Expo features use browser login returning a session secret through an Orbit callback, followed by an expo-session GraphQL header. UI storage and CLI JSON persist sessions; the MMKV constructor has no encryption key. Do not describe these stores as universally OS-keychain-protected. Apollo project data is persisted too. No state/PKCE check is visible in the callback parser; the complete server-side flow was not audited. [13]

**Development-build sign-in defaults on.** For compatible expo-dev-launcher 58.1.0+ builds, Orbit approves a device authorization using its account and appends that code to a simulator/emulator launch URL. This deliberately delegates account authority to a build. Dedicated redaction and failure fallback exist; disable it for less-trusted builds. [14]

Apple re-signing is a separate Apple-ID/2FA relationship. Passwords pass through transient child-process environment variables; “keep me signed in” delegates persistence to ipa-resign. That dependency’s credential storage and Apple service behavior were not audited. Re-signing can strip entitlements/extensions and remains subject to Apple provisioning/free-account quotas. [15]

Wireless pairing persists long-term private keys as base64 JSON with atomic rename and requested POSIX modes 0700/0600: access-controlled plaintext, not encryption. Windows ACL equivalence was not verified. Protect backups as credentials. [16]

Production analytics loads Rudder at cdp.expo.dev, enabled by the reviewed initializer whenever not in development, with app/workflow events. Local desktop does not mean offline/no telemetry. Remote Expo Simulators require an eligible paid plan and pass build URLs to cloud sessions. Controller tokens are deliberately omitted from CLI output; cloud billing, retention and isolation were not verified. [17]

## Resource Limits, Persistence and Recovery

No global cache/download budget or extraction quota was established. Archives, retained original/resigned IPAs, simulator runtimes and concurrent emulators can dominate disk, memory and CPU. Streaming reduces full-file buffering, not total resource use. The alternate Expo Go downloader has a one-hour timeout and stall callback, but its stream promise resolves on source end without explicit destination-finish/error handling in that function; interrupted-write behavior deserves testing. [10][18]

Renewal retains original IPAs so expiring download URLs do not break later signing. Renewals serialize, check at six-hour intervals and UI/device events, and implement backoff plus a 30-day stale-device stop. Auto-renew defaults on after account setup. Orphan cleanup only removes immediate managed directories outside a one-hour grace period. These are useful recovery mechanisms, not a transaction spanning signing, installation and state persistence: crashes can leave partial copies or require retry. Renewal is app-driven, not guaranteed while Orbit is closed. [19]

Pairing records use atomic replacement; general state uses different stores. Remote-session quit/logout handling is explicit, but local process exit must not be equated with cloud termination. Remote boot wait is bounded at 30 minutes; session duration follows the account plan, not a fixed 30-minute spending cap. [16][17][20]

Launch-on-login defaults off. Optional shell-command setup creates a macOS system-path symlink to a user-writable shim with admin fallback, Linux user shim, or Windows user PATH entry. Launchers repair on later app starts. Do not execute another user’s writable shim with elevated authority. [13][21]

## Maturity, CI and Verification

Anonymous metadata on 2026-12-09 reported 917 stars, 84 forks and 23 open issues/PRs combined, last push 2026-12-08T20:43:06Z. Activity is not safety. Main is newer than 2.10.0: the static tag-to-head comparison changes 14 files, including login-item/onboarding behavior, update metadata and Windows release-runner/native-certificate checks. HEAD findings are not necessarily byte-identical to shipped release code.

CI defines lint/typechecking, platform E2E and release builds/signing. Unit-test files cover downloads, pairing, login redaction and renewal logic among other paths; their presence is not a passing result. Electron E2E jobs skip main-push events while warming dependencies, so a green main workflow can cover less than all-platform UI tests. [11][22]

The anonymous [HEAD check-runs endpoint](https://api.github.com/repos/expo/orbit/commits/f7fbdd617cb752f01b3374a46e069f32a7a56784/check-runs) returned **zero checks**. Recent public [E2E](https://github.com/expo/orbit/actions/runs/48156793295) and [lint](https://github.com/expo/orbit/actions/runs/48156793273) runs reported success on another revision, 5f9b33c1cd90049e22f87584494bc2c250ddff1b. This is narrower than “HEAD passes”; logs/release artifacts were not audited.

Performed: anonymous source/release/CI retrieval, exact tag resolution, targeted diff, static inspection and review citation/markup/template/link/redaction checks. **No upstream source, tests, builds, installers, accounts or device operations ran.** Live exploitability/network exposure, performance, release signatures, dependency vulnerabilities and full third-party licensing remain unverified.

## Comparison

| Option | Best fit | Tradeoff |
|---|---|---|
| Orbit | Repeated EAS/local-build workflows across targets | Combines download, account, updater and device authority |
| Android Studio / adb | Android emulator/device work and scripts | Manual coordination; no unified Apple/EAS menu |
| Xcode / Simulator | Native Apple build/sign/debug | macOS only; broader IDE/toolchain footprint |
| EAS CLI / dashboard | Build-service/distribution workflows | Complements rather than replaces local device tools |

Official references checked: [ADB](https://developer.android.com/tools/adb), [Xcode](https://developer.apple.com/xcode/), [EAS Build](https://docs.expo.dev/build/introduction/). Prefer first-party tools for one-platform or occasional installs; Orbit earns its complexity through frequent multi-target work. No alternatives were benchmarked.

## Self-Hosting Notes

Orbit is a desktop app, not a self-hosted server deployment. Compiling it does not self-host Expo/Apple services. Use trusted releases and development devices, validate SDK compatibility, constrain helper exposure, keep trusted-source rules narrow and disable automatic account handoff/renewal when inappropriate. No installation was performed.

## License and Reuse

MIT copyright 2023–present 650 Industries, Inc. (Expo) permits commercial modification/redistribution with retained notice and no warranty. It does not grant rights to every dependency, SDK, signing identity, cloud service or installed app. README notes differently licensed dependencies; remote-pairing code attributes an MIT port. No complete transitive/binary notice audit was performed and no upstream code was extracted. [1][16][23]

## Evidence

Source citations below are pinned to reviewed HEAD; release/service references are separate.

1. [README.md](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/README.md)

2. [https://github.com/expo/orbit/releases/tag/expo-orbit-v2.10.0](https://github.com/expo/orbit/releases/tag/expo-orbit-v2.10.0)

3. [apps/menu-bar/package.json](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/package.json); [apps/menu-bar/electron/package.json](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/electron/package.json); [apps/cli/package.json](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/package.json)

4. [apps/cli/src/commands/InstallAndLaunchApp.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/InstallAndLaunchApp.ts); [packages/eas-shared/src/run/android/systemRequirements.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/packages/eas-shared/src/run/android/systemRequirements.ts)

5. [apps/menu-bar/macos/ExpoMenuBar.xcodeproj/project.pbxproj](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/macos/ExpoMenuBar.xcodeproj/project.pbxproj); [appcast.xml](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/appcast.xml); [apps/menu-bar/macos/ExpoMenuBar-macOS/Info.plist](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/macos/ExpoMenuBar-macOS/Info.plist)

6. [apps/cli/src/index.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/index.ts); [apps/menu-bar/modules/menu-bar/electron/spawnCliAsync.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/modules/menu-bar/electron/spawnCliAsync.ts)

7. [apps/menu-bar/electron/src/main.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/electron/src/main.ts); [apps/menu-bar/electron/modules/WindowManager/main.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/electron/modules/WindowManager/main.ts); [apps/menu-bar/macos/Podfile.properties.json](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/macos/Podfile.properties.json)

8. [apps/menu-bar/electron/src/LocalServer.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/electron/src/LocalServer.ts)

9. [apps/cli/src/commands/TrustedSources.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/TrustedSources.ts); [apps/cli/src/index.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/index.ts)

10. [packages/eas-shared/src/download.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/packages/eas-shared/src/download.ts)

11. [.github/workflows/build.yml](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/.github/workflows/build.yml)

12. [apps/menu-bar/modules/auto-updater/electron/platform/Linux.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/modules/auto-updater/electron/platform/Linux.ts); [electron-updates.json](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/electron-updates.json)

13. [apps/menu-bar/src/utils/auth.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/utils/auth.ts); [apps/menu-bar/src/utils/parseUrl.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/utils/parseUrl.ts); [apps/menu-bar/src/modules/Storage.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/modules/Storage.ts); [apps/cli/src/storage.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/storage.ts); [apps/menu-bar/src/api/ApolloClient.tsx](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/api/ApolloClient.tsx)

14. [apps/cli/src/deviceLogin.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/deviceLogin.ts); [packages/eas-shared/src/utils/redactDeviceLoginParams.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/packages/eas-shared/src/utils/redactDeviceLoginParams.ts)

15. [apps/cli/src/commands/AppleIdAuth.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/AppleIdAuth.ts); [apps/menu-bar/src/commands/resignAndRetryAsync.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/commands/resignAndRetryAsync.ts)

16. [packages/eas-shared/src/run/ios/remotePairing/store.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/packages/eas-shared/src/run/ios/remotePairing/store.ts)

17. [apps/menu-bar/src/analytics/index.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/analytics/index.ts); [apps/cli/src/commands/RemoteSimulator.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/RemoteSimulator.ts)

18. [packages/eas-shared/src/downloadAppAsync.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/packages/eas-shared/src/downloadAppAsync.ts)

19. [apps/cli/src/commands/ResignIpa.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/ResignIpa.ts); [apps/menu-bar/src/hooks/useResignedAppRenewals.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/hooks/useResignedAppRenewals.ts); [apps/menu-bar/src/modules/ResignedApps.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/modules/ResignedApps.ts); [apps/cli/src/commands/CleanupResignedApps.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/CleanupResignedApps.ts)

20. [apps/menu-bar/src/utils/leaveRemoteSessions.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/menu-bar/src/utils/leaveRemoteSessions.ts)

21. [apps/cli/src/commands/ShellCommand.ts](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/apps/cli/src/commands/ShellCommand.ts)

22. [.github/workflows/lint-and-tsc.yml](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/.github/workflows/lint-and-tsc.yml); [.github/workflows/e2e-tests.yml](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/.github/workflows/e2e-tests.yml)

23. [LICENSE](https://github.com/expo/orbit/blob/f7fbdd617cb752f01b3374a46e069f32a7a56784/LICENSE)

---

**Attribution:** Expo / 650 Industries, Inc., [expo/orbit](https://github.com/expo/orbit), MIT.
