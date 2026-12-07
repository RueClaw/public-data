# esp32-euicc (cyyself/esp32-euicc)

**Repo:** https://github.com/cyyself/esp32-euicc
**License:** MIT for project code; explicit third-party exceptions, including generated material derived from GPL-2.0-or-later pySim. Do not treat the whole tree as MIT.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `9267e7e42ca471064bc34b35bd32eb49de1e31cb`, default branch master; firmware, core, host harness, tools, documentation and manifests. Optional Java Card submodule not acquired.
**Verification:** Static source review only. No installation, build, source execution, tests, flashing, card/profile operations, account access or hardware probes.
**Stack:** Rust no_std + alloc core; ESP32-S3 / ESP-IDF; NimBLE; TinyUSB CCID; Python host tooling.
**What it is:** A software implementation of a consumer eUICC on an ESP32-S3, aimed at eSIM protocol and private-network research—not merely a reader for an existing eUICC, and not a production operator eSIM.

---

## Verdict

📚 **Study: unusually broad eUICC lab implementation, not a secure production SIM.** The modular card core, multi-interface state handling and host test harness are useful research material. Public test credentials, readable flash, deliberately insecure compatibility transports and an unavailable optional Java Card implementation sharply limit deployment; a valid-looking EID alone does not establish production trust. [E1–E5]

## What It Is

The ESP32 plays the **card**, while the phone, modem or reader supplies the terminal interface. An external local profile assistant (LPA), such as lpac or NekokoLPA2, contacts an SM-DP+ and relays provisioning APDUs to the card. No separate physical eUICC is required to implement the card side. The ESP32 is not a cellular modem and cannot supply a subscription or radio connectivity by itself. [E1, E2, E6]

The default certificates and keys are the public GSMA SGP.26 test identity. Production operator SM-DP+ systems are not expected to accept them. Provisioning an identity from a private test PKI changes that identity, not its acceptance by operators: the server must trust the issuing PKI. Profile credentials must also match the test cellular network. The README's SGP.22 v2.2.2 claim describes the implementation target; the repository description's “SGP.26” describes its test credentials, not certification. [E1, E3]

## Stack

| Layer | Technology and boundary |
|---|---|
| Card core | Rust no_std + alloc; UICC filesystem, USIM/ISIM, ES10, SAIP, crypto, profile storage abstractions |
| Firmware | ESP-IDF via esp-idf-svc; one card task, GPIO T=0, UART console, USB CCID and BLE adapters |
| Persistence | Dedicated 1 MiB eUICC NVS partition, plus system NVS; no database server |
| Crypto | RustCrypto-family P-256/brainpool, ECDSA, AES/CMAC/CCM, SHA/HMAC, DES, X25519 and Keccak dependencies |
| Host tooling | C ABI shared core library; Python ctypes shells, fuzz/E2E suites and lpac bridge |
| Optional runtime | rjcvm git submodule; wrapper becomes empty when runtime sources are absent |
| Authentication | Protocol-specific BLE authentication; physical UART/USB trust; profile PIN/ADM and RSP certificate checks serve different purposes |

Evidence: [E4–E7].

## Key Features

### Supported operations versus advertised breadth

The public implementation dispatches ES10 information, authentication, download, cancellation, profile listing, enable/disable/delete, nickname, memory reset and notification operations. Profile management is substantive code, not just an interface mock. There are implementations for streamed SAIP installation, MILENAGE/TUAK, SUCI, SMS-PP RFM and selected SGP.22 v3.1 Device Change operations. This is implementation evidence, **not independent interoperability or standards-conformance verification**. [E4, E8]

The supported subset matters: documentation excludes MEP, most other SGP.22 v3 features, SGP.32/eIM, CAVE authentication, MBMS/EAP and some SUCI cases. Without the optional Java Card runtime, optional application profile elements are skipped, mandated ones fail installation and RAM commands return an unsupported-instruction result. The README calls that submodule “not public yet”; it was not accessed. One documentation inconsistency remains: features.md first says LoadCRL is answered with an error, then describes support; the ES10 dispatcher and CRL module contain LoadCRL handling. Treat the older sentence as inconsistent, not proof of universal conformance. [E1, E4, E8]

### Hardware is a real engineering constraint

An ESP32-S3, its own power supply, compatible wiring/adapter and suitable terminal voltage are necessary for physical SIM use; PSRAM is optional according to the project. The default SIM pins are I/O GPIO4, CLK GPIO5 and RST GPIO6, with common ground. Native USB provides a virtual inserted-card CCID reader; UART remains a separate console. [E2]

Do not connect SIM VCC as the board supply. GPIOs are 3.3 V and not 5 V tolerant; 1.8 V signaling is unreliable without translation. The class-B ATR and reports of specific phones working are not universal compatibility evidence. Correct open-drain-compatible level translation, power sequencing and short wires matter. The ISO7816 pin driver lacks parity-error signaling, and QEMU cannot validate its electrical timing. No wiring or hardware was tested here. [E2, E9]

## Architecture

The central Euicc state composes protocol-specific modules and a platform interface for storage, random numbers, time and logging. Firmware adapters serialize work through a card task. ISO7816, USB and BLE have separate channel/response/PIN-session state; the ES10 admission logic associates RSP session steps with the owning interface and restricts takeover during an active download. This is a valuable separation between transport mechanics and card behavior. [E5, E8]

The host library exposes the same core through a C ABI, allowing Python to drive protocol tests without emulating GPIO hardware. That reduces duplicated implementations, but tests against the shared core are not an independent proof of every firmware transport. Firmware explicitly confines unsafe wrappers to its idf module; the project still depends on FFI and complex binary parsers. This was a targeted review, not exhaustive memory-safety or cryptographic auditing. [E5, E9]

## Security and Data Handling

### No web admin server—but substantial local and radio exposure

The reviewed firmware entry point starts the card, UART console, USB CCID and BLE; it does not start a Wi-Fi/HTTP management service. HTTP/ES9+ is handled by an external LPA or optional host bridge, so web-session authentication and CORS are not the primary control boundary. USB and UART access should be treated as administrative access. A malicious or untrusted attached terminal is not neutral. [E5, E10]

BLE-eSIM is the default compatibility protocol, using HMAC-SHA256 authentication and AES-CCM. However, it encrypts the reply under the request's nonce, explicitly retaining vendor-protocol nonce reuse. Its default six-digit password and three attempts **per connection** are not robust protection for a sensitive card; the latter is not a persistent global lockout. 9eSIM has no transport encryption and its default password follows from its advertised name. Optional ESTKme, ESTKme RED and BeeSIM provide neither password protection nor encryption, allowing nearby users to manage profiles when advertised. They are not advertised by default. SDK configuration disables NimBLE security, so pairing does not add a hidden protection layer. [E3, E4, E11]

Android ARA-M defaults are broad: wildcard OMAPI access plus community signing keys. Published community keys are not a trustworthy identification boundary for arbitrary apps. Narrowing those rules and disabling unnecessary BLE protocols is necessary even for a lab, but does not turn the board into tamper-resistant hardware. [E4]

### Secrets are not secure-element-protected

The project explicitly stores profiles, subscription keys and provisioned eUICC private keys unencrypted in NVS, without flash encryption or secure boot. On-card key generation avoids exporting the key during issuance, but cannot prevent physical flash extraction or hostile firmware. Public SGP.26 keys and default TS.48 OTA keys are test material, not production secrets; using them does not create private trust. [E3, E4, E7]

The provisioning helper creates private files with owner-only mode 0600, a useful protection for local test PKI and board records. The flash helper nevertheless prints BLE passwords and saves them in its private board JSON. Console commands can display passwords; optional bridge debug logs include raw APDU requests/replies. Treat terminal capture, logs, profile packages and backups as sensitive. Activation/matching/confirmation data belongs to the LPA/server workflow; this review did not establish end-to-end redaction across those external clients. The bridge's optional HTTP-forward mode can send provisioning traffic over plain HTTP; its documented local-test use is not a production TLS design. No actual credentials or profile payloads are reproduced here. [E3, E10, E12]

## Destructive Operations, Persistence and Recovery

Normal DeleteProfile rejects an enabled profile and checks its delete policy; enable/disable also enforce relevant state/policy checks. Identity provisioning validates certificate chains, roles, matching key and EID consistency and requires no profiles or pending notifications. Those are real safeguards, but not a user-presence check for every management operation. [E3, E8]

The separate eUICCMemoryReset handler removes profiles selected by class, including an enabled profile, without using normal DeleteProfile's disabled-state/policy path. UART factory-reset queues immediately without an interactive confirmation. The flash helper validates images and partition size, yet erases card/system NVS by default unless keep-data is selected. Treat these as distinct destructive workflows, not safe aliases for routine firmware updates. [E8, E12, E13]

Persistence has thoughtful design: an AKA journal stores accepted sequence/counter state before replies; PIN/OTA counters are documented as immediate; ordinary filesystem updates wait roughly three seconds. Failed filesystem flushes remain dirty for retry. NVS startup failure stops rather than automatically erasing identity/profile data. These reduce rollback/data-loss risk, but ordinary buffered updates can still be lost on sudden power failure. [E4, E7, E13, E14]

There is also a concrete error-propagation limitation: erase_profile logs filesystem erase failures and discards metadata-erase errors, while DeleteProfile can still return success. Factory reset similarly ignores multiple storage-erase results. Successful protocol replies therefore are not a proof of durable erasure under flash failure, nor is logical NVS deletion a secure wipe. This is static control-flow evidence, not a reproduced fault-injection result. Reboot/readback and power-loss testing remain needed. The partition table has a single factory application, not an A/B rollback scheme; migration documentation notes legacy Java Card toolkit/access-domain losses requiring profile re-download. [E4, E7, E8, E13]

## Dependencies, License and Maturity

The workspace declares Rust 1.85; firmware uses the esp Xtensa toolchain, esp-idf-svc 0.54 and TinyUSB 3.0.1 constraints. Cargo lockfiles and an ESP-IDF component lock exist; the latter records IDF 6.1.1. An unversioned esp toolchain channel and external SDK setup mean lockfiles alone do not freeze the whole build environment. No build or dependency advisory scan was performed. [E6]

MIT covers original project code with attribution/notice requirements. THIRD_PARTY.md explicitly excludes GSMA/TCA artifacts and generated SAIP material derived from GPL-2.0-or-later pySim; NekokoLPA2 ports retain separate MIT notices. Redistribution, especially of firmware containing generated tables and test artifacts, needs a component-level terms check rather than a blanket MIT assumption. No code was extracted for reuse in this review. [E15]

Anonymous GitHub metadata on the review date reported 152 stars, 9 forks, zero open issues, a last push on 2026-11-29, no releases and an empty all-state issue listing. The reviewed commit is dated 2026-11-29 UTC. These are mutable metadata snapshots, not evidence of security, maintenance depth or conformance. A shallow checkout cannot establish historical development quality. [E16]

There are substantial unit/vector tests and Python E2E, provisioning, low-memory, BLE, STK, fuzz and interoperability suites. docs/testing.md reports hardware, QEMU, lpac and osmo-smdpp results, including a warning about an osmo-smdpp notification-verification quirk. Those results are **author-reported**, not reproduced here. No tracked GitHub Actions workflow was found at the reviewed revision. Java Card-dependent claims cannot be validated from the acquired public tree alone. [E9]

## Comparison

| Option | Best fit | Important difference |
|---|---|---|
| esp32-euicc | Inspecting/modifying the card side in an isolated lab | Software eUICC; readable secrets and test trust roots |
| [lpac](https://github.com/estkme-group/lpac) with a compatible real eUICC | Managing profiles on existing hardware | LPA rather than a card implementation; hardware/certificate acceptance remains separate |
| [OpenEUICC/EasyEUICC](https://github.com/estkme-group/openeuicc) | Android-side management of supported eUICCs | Phone permissions and compatible card required; not an ESP32 replacement |
| Host core harness plus osmo-smdpp | Protocol experiments before hardware work | Avoids wiring; cannot validate analog signaling or actual BLE/USB firmware behavior |

lpac's public README independently identifies it as an SGP.22 LPA and lists the Android alternative. The host-harness comparison follows this project's own testing documentation. Alternatives were not installed or benchmarked. For operator service, use appropriately certified/trusted hardware and an accepted subscription workflow; do not expect a test certificate or custom EID to substitute for those requirements. [E1, E9, E17]

## Self-Hosting Notes

This is embedded firmware, not a web service to deploy. A reasonable evaluation boundary is a disposable lab board, dedicated test PKI/network, non-production profiles, restricted physical access and no unauthenticated BLE advertisements. Preserve sensitive backups and distinguish app-only updates from erase/reprovision workflows. Before serious use, independently reproduce host tests, hardware timing/interoperability, power-loss and storage-failure behavior, and audit credential/protocol exposure. None of these operations was performed for this review.

## Evidence and Verification Limits

All source citations below are pinned to the exact reviewed SHA. Public accessibility was verified anonymously through GitHub's API and public HTTPS source acquisition. Scope was bounded static inspection of documentation, manifests and selected security/operation paths, not every line or every dependency. No production SM-DP+, SIM, radio, account or private submodule was accessed; no exploit, conformance test or operational result is claimed.

- **E1:** [README.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/README.md)
- **E2:** [docs/hardware.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/docs/hardware.md)
- **E3:** [docs/provisioning.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/docs/provisioning.md)
- **E4:** [docs/features.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/docs/features.md)
- **E5:** [docs/development.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/docs/development.md)
- **E6:** [firmware/Cargo.toml](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/Cargo.toml)
- **E7:** [firmware/src/platform.rs](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/src/platform.rs)
- **E8:** [crates/euicc/src/rsp/profiles.rs](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/src/rsp/profiles.rs)
- **E9:** [docs/testing.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/docs/testing.md)
- **E10:** [tools/lpac_bridge.py](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/tools/lpac_bridge.py)
- **E11:** [crates/euicc/src/ble/linklan.rs](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/src/ble/linklan.rs)
- **E12:** [tools/flash_euicc.py](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/tools/flash_euicc.py)
- **E13:** [crates/euicc/src/card/mod.rs](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/src/card/mod.rs)
- **E14:** [crates/euicc/src/uicc/naa/journal.rs](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/src/uicc/naa/journal.rs)
- **E15:** [THIRD_PARTY.md](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/THIRD_PARTY.md)
- **E16:** [Public repository metadata](https://api.github.com/repos/cyyself/esp32-euicc), [releases](https://api.github.com/repos/cyyself/esp32-euicc/releases), [issues](https://api.github.com/repos/cyyself/esp32-euicc/issues?state=all) (mutable; retrieved 2026-12-07 UTC).
- **E17:** [lpac public README](https://github.com/estkme-group/lpac) (retrieved 2026-12-07; comparison only, not revision-audited).
- Additional pinned checks: [ES10 dispatch](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/src/es10/mod.rs), [firmware startup](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/src/main.rs), [UART console](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/src/console.rs), [SDK configuration](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/sdkconfig.defaults), [partition layout](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/partitions.csv), [private-file creation](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/tools/euicc_prov.py), [optional-runtime gate](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/rjcvm/build.rs), [core dependencies](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/crates/euicc/Cargo.toml), [component lock](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/components_esp32s3.lock), [toolchain](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/firmware/rust-toolchain.toml), [license](https://github.com/cyyself/esp32-euicc/blob/9267e7e42ca471064bc34b35bd32eb49de1e31cb/LICENSE).

---

**Attribution:** Yangyu Chen / cyyself, esp32-euicc. Original project code MIT; third-party material retains its respective terms. Independent static analysis; no affiliation or certification implied.
