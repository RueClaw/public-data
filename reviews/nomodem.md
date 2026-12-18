# NoModem (jonathanmuller/NoModem)

**Repo:** https://github.com/jonathanmuller/NoModem
**License:** AGPL-3.0-or-later for project code/combined firmware; GPL, Apache-2.0 and BSD third-party notices remain applicable.
**Reviewed:** 2026-12-18 (UTC)
**Revision:** `c47d28d62d4e1b0a96826e987c8fd857d81acecb` (main; commit dated 2026-12-17). Whole-repository static inspection, focused on application entry points, network interface, provisioning, persistence, build guards and CI; not a line-by-line PHY audit.
**Verification:** Public anonymous source/API retrieval and static review only. No source execution, builds, tests, installations, flashing, device/radio access, accounts, or paid calls. No releases returned by the public releases API on the review date.
**Stack:** C, Xtensa assembly, ESP-IDF 6.1.1, FreeRTOS, lwIP, vendored SDR/DSP/LTE/SoftSIM components; Python/C host utilities.
**What it is:** Experimental LTE firmware that repurposes the ESP32-S3 Wi-Fi radio as an SDR, plus a receive-only LTE cell scanner. It is not an acoustic modem, ordinary Wi-Fi client, free cellular subscription, or production replacement for a certified modem.

## Verdict

📚 **Study: compelling constrained-radio engineering, not deployable general-purpose cellular connectivity.** The real contribution is the path from raw I/Q through an LTE stack to ordinary ESP-IDF sockets on a small MCU. The supported transmitting use is an authorized shielded/cabled lab, with one configured cell, a provisioned SoftSIM and severe packet/session limits. The scanner is the lower-risk entry point, but field reception and board compatibility remain less established than the headline suggests. [1] [2] [3] [4]

## What It Is

The scanner identifies broadcast LTE information without a SIM; connecting additionally needs subscriber credentials and a compatible test cell/core. “No SIM card” means software-held SIM identity and keys, not absence of authentication or service costs. The author's reported 24/24 successful attach/DNS/UDP/TCP runs used a lab radio cell connected to an operator core, not direct access to a public tower. The README explicitly says an antenna receive-only run is next; “any ESP32-S3” is an expectation beyond the tested WROOM-1U board. [1] [2]

The 10 MHz path offers IPv4 sockets. The separate 20 MHz path is experimental, not a second proven socket backend: reliable DNS and socket support remain roadmap work. Scanner cell details currently require 10 MHz and two ports; TDD and extended cyclic prefix support are limited. [1] [2] [3] [4]

## Stack

| Layer | Technology and constraint |
|---|---|
| Hardware | ESP32-S3, at least 4 MB flash; 240 MHz dual core; tested WROOM-1U; flash-mode differences may matter |
| Radio / PHY | Direct-register esp-sdr derivative, raw I/Q, FFT/turbo decoding, hand-tuned assembly; internal-RAM timing constraints |
| Protocol | MAC/RLC/PDCP/RRC/NAS, Milenage SoftSIM authentication; 10 MHz PHY and separate experimental 20 MHz PHY |
| App boundary | Single global esp_netif driver, bounded FreeRTOS transmit queue, lwIP IPv4 UDP/TCP |
| Build | ESP-IDF 6.1.1 and CMake; vendored components; Linux/macOS Python serial loader |
| Optional regeneration | numpy 2.5.5 / scipy 1.18.1 pins; per-cell table generator requires a separately built srsRAN 4G |

The vendored upstream records identify esp-dsp `3c8ac0fdfec83740b783e200862c8d0c056de0ad`, esp-sdr `1fe55351036337359bcac1ccca6db04c32fde4f8`, onomondo-uicc `74886dcd73e3b0a3a5431cf1def06006e854de1c` and srsRAN `cc8f48a78464c4f1ac70201073279296caa827fd`. Those are provenance records, not an independent byte-equivalence or vulnerability audit. [5]

## Key Features and Architecture

**Timing-aware separation.** Application sockets feed lwIP on core 0; a nonblocking transmit callback copies packets into a queue; the radio task owns core 1, with a PHY helper on core 0. The source enforces 240 MHz, 1000 Hz ticks, dual-core mode, core-0 lwIP affinity and disabled core-1 idle watchdog checking. It is not a background peripheral you can add without budgeting the CPU. The radio task has a 16 KB stack. [3] [6]

**Real attachment, narrow operating envelope.** Synchronize → decode broadcast settings → random access → RRC setup → SIM authentication/security → IP bearer → packet scheduling. Connecting is one cell per build with precomputed tables. The 10 MHz path reads SIB settings and creates its preamble; 20 MHz relies more heavily on configured settings. [2] [4]

**Receive-only check is useful but bounded.** The scanner post-link CMake check rejects linked symbols matching the driver's DAC/TX entry points. Its own comment permits an uncalled vendor `force_txon_mode` symbol. This is static build hygiene, not measured RF silence, a comprehensive binary security proof, or regulatory certification. Transmitting builds default to disallowed, but `allow_tx` is application-controlled policy, not a hardware interlock or proof of operator permission. [7] [6]

## Resource Limits and Application Semantics

| Constraint | Evidence and consequence |
|---|---|
| Uplink MTU 80 bytes | 52-byte ordinary IPv4 UDP payload; TCP sends 40-byte data pieces. Not normal Internet packet capacity. |
| Queue defaults to four packets | Full queue returns a memory error; no-link/oversized packets increment drop counters and return success to the stack. A successful call is not delivery. |
| Duplicate suppression | Four recent transport hashes; identical UDP transport data can be suppressed for 6 seconds. Application retries/repeated samples need sequencing, not blind identical retransmission. |
| Sessions about 60 s or 20 uplink packets | Reattachment is normal; application continuity must survive packet loss and possibly changed IP. |
| Small packet uplink 0.4–2 s | Author-reported, not measured here; no sustained-throughput or latency-distribution benchmark established. |
| Memory | Documentation reports about 37 KB minimum internal free heap in its example; configuration/workload-specific, not a guarantee. |
| Scope | IPv4 only; no roaming, SMS, power saving or general cell discovery for attachment. Docs say web/TLS traffic is impractically slow. |

The interface also rewrites outgoing TCP SYN MSS to advertise 1400-byte downlink segments: the small MTU is specifically an uplink constraint, not symmetric evidence that all receives are limited to 80 bytes. [3] [6]

## Security, Privacy and Authority Boundaries

- **Licensed RF is the primary authority boundary.** A board, SoftSIM or reachable cell does not grant permission to transmit. The supported path requires authorized test infrastructure and RF containment. Even receive-only operation needs applicable local-law review. No transmission or radio probing was performed. [1] [2]
- **SoftSIM removes the tamper-resistant-card boundary.** Profiles contain subscriber identity and authentication keys; they travel through the local USB console and live in MCU RAM. The console caps profile input, suppresses profile echo and clears its input buffer; the loader avoids printing the profile. These mitigate accidental exposure but do not authenticate the USB operator or secure a compromised host/device. [8]
- **The tracked “private” examples are a footgun.** The docs ask users to replace tracked example files with real lab/profile values and mention Git skip-worktree. That flag is not secret storage or a reliable publication barrier. Keep credentials outside publishable trees and independently audit artifacts/logs. No profile contents are reproduced here. [2]
- **“Secured like a phone” is too broad as an assurance claim.** NAS code checks integrity and capabilities, but explicitly permits EEA0 (null ciphering) as well as AES-based EEA2, with EIA2 integrity. Link-layer authentication/encryption is not end-to-end application protection. No fuzzing, cryptographic validation, malformed-radio-input testing or complete protocol audit was done. [9]
- **Scan reports can locate the operator.** Cell identity, TAC and PLMN combinations reveal surrounding towers; redact before sharing. Relative signal figures are not calibrated absolute RF measurements. [1] [2]
- **No web-service security model applies.** This is firmware and a local provisioning console, not a hosted multi-user service; CORS/login controls are not relevant substitutes for RF, physical, firmware and subscriber-credential boundaries.

## Persistence and Recovery

The loaded SoftSIM profile is ordinary RAM and must be reloaded after reset. Sequence/session structures use RTC no-init memory, with a checksum on sequence state; a new profile load resets sequence/session state and each attachment starts a fresh security context. This is not durable secure-element storage or a proven power-loss anti-replay guarantee. [8]

Crystal calibration is saved in NVS. The helper can erase the entire default NVS partition on no-free-pages/new-version errors when storing or clearing calibration: important if integrating it into an app with unrelated NVS data. Full-flash erase loses calibration. The 10 MHz PRACH cache is a separate flash partition, with version/settings key written last, CRC and read-back verification; write failure prevents another erase attempt until reset. These are useful recovery mechanisms, not transactional durability for application packets. [10]

Radio reconnects automatically: defaults are a pause after every ten failures, three consecutive SIM/network refusals stop, and unsupported-cell/no-SIM errors stop. The silent-link watchdog acts after at least three outgoing packets and no response for 15 s, doubles its threshold up to 16× and can misclassify intentionally silent peers. Queues are cleared on link changes, not persisted; UDP must retry after the next address event, TCP must reconnect. Nonblocking event posts can themselves be dropped when the event queue is full. [3] [6]

## Tests, CI and Performance Evidence

The scanner includes synthetic PSS/SSS self-tests with varied noise/frequency offsets and noise-only cases; lab scripts exercise board flows. The README's 30-cell/zero-error example is not a result reproduced by this review, nor proof of real-world reception. No general host unit-test suite or PR test workflow was found in the inspected tree. [11]

The sole checked workflow builds the receive-only scanner on manual dispatch or version tags using an ESP-IDF container, runs its post-link guard, creates checksum files and can publish releases/Pages. It does not test the transmitting stack on hardware. Actions are version-tagged rather than SHA-pinned. On 2026-12-18 the public API returned no releases and two workflow runs, both failed; the latest corresponds exactly to the reviewed SHA. Its jobs endpoint returned an empty list, so the failure cause is unresolved: do not call this a proven compile failure or passing CI. [12]

Repository metadata at retrieval: 2,056 stars, 176 forks, two open issues, last push 2026-12-17. This is attention/activity, not independent replication. No throughput, RF compliance, energy-use, long-duration reliability, supply-chain or cross-board claims were verified. The advertised $5 is a board-level claim, excluding authorized lab radio/core, RF accessories and subscriber/service arrangements. [1] [2] [13]

## Comparison

| Option | Choose it when | Tradeoff |
|---|---|---|
| NoModem | Studying an LTE UE and SDR under severe MCU constraints | Unusual hardware reuse, but tiny uplink, short sessions and restricted lab operation |
| [ESPARGOS esp-sdr](https://github.com/ESPARGOS/esp-sdr) | Studying raw ESP32-S3 radio capture itself | Lower-level foundation, not this complete LTE/socket path |
| [srsRAN 4G](https://github.com/srsran/srsRAN_4G) with suitable SDR hardware | Building a more conventional LTE research lab | Greater host/RF hardware requirements; not a $5 standalone MCU design; spectrum authorization still required |
| Supported, certified cellular module | Shipping an Internet-connected product | Added hardware/provider integration; practical deployment recommendation, not a measured benchmark against a specific module |

## Self-Hosting / Integration Notes

Not a server deployment. Start with documentation and static study. For eventual permitted hardware evaluation, separate scanner-only firmware from transmitting lab builds, protect provisioning material, budget both cores/internal RAM, reserve the required flash partitions (app at least 1.5 MB), and design explicit delivery acknowledgments/reconnect handling. Verify hardware compatibility and CI/build reproducibility before trusting a released image. No setup instructions here enable or authorize radio operation. [2] [3] [7]

## Evidence

All source links below are pinned to the reviewed revision; public API/run pages are time-dependent observations.

[1]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/README.md
[2]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/docs/getting-started.md
[3]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/docs/sockets.md
[4]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/docs/how-it-works.md
[5]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/third_party/README.md
[6]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/lte_netif/lte_netif.c
[7]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/apps/cell_scan/no_tx.cmake
[8]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/lte_ue/s3_softsim_provision.c
[9]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/lte_ue/s3_lte_nas.c
[10]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/phy10/phy10_prach.c
[11]: https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/apps/cell_scan/main/scan.c
[12]: https://github.com/jonathanmuller/NoModem/actions/runs/50022827410
[13]: https://api.github.com/repos/jonathanmuller/NoModem

Additional inspectable evidence: [USB shell](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/apps/lab_shell.c), [profile loader](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/scripts/load_sim.py), [NVS helper](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/board_xtal/board_xtal.c), [interface header](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/components/lte_netif/include/lte_netif.h), [workflow](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/.github/workflows/release.yml), [roadmap](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/docs/roadmap.md), [requirements](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/requirements.txt), [upstream pins](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/third_party), [release inventory](https://api.github.com/repos/jonathanmuller/NoModem/releases), [license](https://github.com/jonathanmuller/NoModem/blob/c47d28d62d4e1b0a96826e987c8fd857d81acecb/LICENSE).

**Attribution:** Jonathan Muller / jonathanmuller/NoModem and credited upstream contributors. Original review prose; no firmware code extracted. AGPL obligations concern covered software, including source availability obligations for modified network-interactive versions; the README's broad licensing summary is not a substitute for the license text.
