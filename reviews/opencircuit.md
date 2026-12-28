# OpenCircuit (perezjuanj/OpenCircuit)

**Repo:** https://github.com/perezjuanj/OpenCircuit<br>
**License:** [PolyForm Noncommercial 1.0.0](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/LICENSE) · source available, not open source<br>
**Reviewed:** 2026-12-28 UTC<br>
**Revision:** [16eca3558160b7b68fe859d27f7f181ae3351d36](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/README.md) (master, 2026-12-28). Scope: iOS app, selected OpenCircuitKit data models, analytics and ownership tests, project metadata and public documentation.<br>
**Verification:** Static only. No build, upstream tests, installation, device, account, network trace, personal data or clinical comparison. Device communications and sign-in internals excluded.<br>
**Stack:** Swift, SwiftUI, SwiftData, HealthKit, BackgroundTasks, local Swift package, Liveline charts<br>
**What it is:** An iPhone companion for RingConn rings and the Amazfit Helio Strap that keeps a local history and can write selected records to Apple Health.

## Verdict

📚 **Study the handoff logic before trusting a combined trend.** OpenCircuit explicitly decides who owns overlapping observations and how to repair a changed night. That solves a different problem from making two devices’ estimates comparable. In particular, an HRV chart can look continuous while silently mixing statistics.

## What it is

The [README](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/README.md) advertises RingConn Gen 2/3 and Air plus the Helio Strap. It gives a Gen 3 field example and identifies the Helio Ring as untested. That is not a compatibility matrix. The strap requires an account for initial setup. For someone choosing between this and the vendor apps (RingConn or Zepp), the attraction is one local timeline across families. Keep the vendor display as a comparison point if matching its sleep scores matters; neither display establishes accuracy.

## Architecture: which device gets the night?

The [SwiftUI app](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/App.swift) opens a SwiftData store. A [family switch log](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuitKit/Sources/OpenCircuitKit/DeviceOwnership.swift#L47-L97) selects the latest switch at or before a reading; the ring is the default before the first entry. A backwards clock is clamped to the last switch. This is family ownership, not individual sensor identity.

- **22:00 bedtime, 22:01 switch to strap:** the ring keeps the night. A point reading at 22:01 belongs to the strap. Move the switch to 22:00 exactly and the strap owns both. A strap nap needs ownership throughout its half-open interval instead.
- **Different start estimates:** suppose the ring says 21:59 and the strap says 22:02. Both can pass their own start test. The [store](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Store/LocalStore.swift#L1867-L1886) rejects an overlapping contender from the other family once a row exists. Sync order can therefore matter; the more complete recording does not necessarily win.
- **A later correction:** the [sleep writer](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter.swift#L3110-L3245) protects manual edits and refuses a thinner partial replacement. It writes a revised night before removing old app samples, preserving naps. Failed cleanup can leave both copies until a retry. This is not atomic deduplication across apps.

## Key features: read the labels twice

| Input | What leaves the app | What to preserve |
|---|---|---|
| Wearable heart rate and oxygen saturation | [Health quantities](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter.swift#L77-L131): counts/minute and a fraction (0.97 for 97%) | [HKDevice attribution](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter+Device.swift) follows the row timeline or falls back to ownership for untagged rows. A device label alone does not prove a direct measurement. |
| HRV treated as RMSSD | Milliseconds in [the SDNN field with an RMSSD tag](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter.swift#L1430-L1439); a [separate Recovery HRV path](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter+RecoveryHRV.swift) depends on type availability and settings, documented for iOS 27+ | [Apple defines SDNN as a standard deviation](https://developer.apple.com/documentation/healthkit/hkquantitytypeidentifier/heartratevariabilitysdnn). RMSSD uses successive differences. No conversion occurs. A type-only reader loses the distinction; do not count parallel copies as independent observations. |
| Sleep | [Ring classifier](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuitKit/Sources/OpenCircuitKit/Analytics/SleepStaging.swift) estimates stages; [strap mapping](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/docs/HEALTHKIT_MAPPING.md#L60-L64) uses wearable stages and can add an estimated lead-in. Health receives sleep categories. | In-bed time is not all asleep. Similar Deep/REM bars can come from different estimators. The ring classifier explicitly lacks epoch-level validation. |
| Energy and stress | [Active energy](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuitKit/Sources/OpenCircuitKit/Analytics/Calories.swift) is estimated using heart rate and steps, expressed in kcal. The strap stress score stays local in the [Health writer](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Health/HealthKitWriter.swift#L77-L131). | A missing Health series does not mean zero stress. Neither label is a clinical result. |

The [energy ledger](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuitKit/Sources/OpenCircuitKit/ActiveEnergyLedger.swift#L163-L179) illustrates a limit of replay protection. If the saved total is 100 kcal and a revised estimate is 90, the available amount for new writes is zero, not −10. This guard prevents counting the same estimate twice; it does not by itself retract the excess.

## History, consent and copies

[Background requests](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Background/BackgroundRefreshScheduler.swift) set earliest dates, not appointments. A delayed sync is not proof of inactivity. [Daily step keys](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Store/LocalStore+DayKeys.swift) reconcile to phone-local midnight on time-zone identifier changes; a daylight-saving change within the same zone does not itself trigger that repair. Check date boundaries before interpreting a travel-day gap.

[Raw pruning](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Store/LocalStore.swift#L1198-L1215) defaults to 30 days and leaves rollups intact. You cannot assume a summary can always be reconstructed. [CSV/JSON exports](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuit/Export/ExportBuilder.swift#L780-L796) can include sleep segments and coverage. The [privacy statement](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/docs/PRIVACY.md#L75-L91) describes permissioned Apple Health writes, device backups, user-directed files and diagnostics that can contain readings. It describes a setup sign-in rather than routine health uploads; this is a policy claim, not a traffic audit. Review local history, Health copies, backups and shared files separately when deleting data.

## Build and reuse

The [project configuration](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/project.yml) targets iOS 17, version 1.0.11 build 120. GitHub’s [release list](https://github.com/perezjuanj/OpenCircuit/releases) showed [v1.0-b56](https://github.com/perezjuanj/OpenCircuit/releases/tag/v1.0-b56) (2026-09-29) as a prerelease, not the reviewed head. [Ownership tests](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/ios/OpenCircuitKit/Tests/OpenCircuitKitTests/DeviceOwnershipTests.swift) cover ties, clock rollback and whole windows. No GitHub Actions workflow was present in the reviewed tree. Test source is evidence of intent, not a passing build.

The [license](https://github.com/perezjuanj/OpenCircuit/blob/16eca3558160b7b68fe859d27f7f181ae3351d36/LICENSE) permits noncommercial use and changes, and specifies additional permitted organizational uses. Distribution requires the terms or their URL and the supplied Required Notice lines. Do not assume permission for commercial product reuse. The most transferable idea is to test timestamp ownership separately from provenance and destination permissions.

**Attribution:** Juan Perez · [perezjuanj/OpenCircuit](https://github.com/perezjuanj/OpenCircuit) · PolyForm Noncommercial 1.0.0
