# Keystone (seeARMS/keystone)

**Repo:** https://github.com/seeARMS/keystone
**License:** Apache-2.0 code; retain LICENSE/NOTICE. Optional model terms differ, notably research-only InsightFace weights.
**Reviewed:** 2026-12-05 (UTC)
**Revision:** `d8a687aadcca646118b194ba61e5e7ba4c2f8e5c` (main snapshot; repository-wide architectural review with targeted implementation inspection). Latest release observed: v0.1.8, published 2026-12-05, peeled tag commit `7e7889b0ca7b6ef2ab8fb4d157a1af5a21465429`; this review is not limited to that release.
**Verification:** Static only. Anonymous GitHub metadata and HTTPS source access verified; no source execution, dependency installation, model downloads, accounts, paid inference, or device probes.
**Stack:** Python 3.12+, asyncio/aiohttp, ONNX Runtime, CLIP/YOLOX, PostgreSQL/pgvector, SQLite, React/TypeScript/Vite.
**What it is:** An unofficial virtual AI Key and AI Port for UniFi Protect, not OpenStack Keystone or the Keystone CMS.

---

## Verdict

⚠️ **Interesting — a credible local-AI integration to pilot, not a verified appliance replacement.** Keystone implements substantial native Protect integration rather than merely forwarding captions to a separate dashboard. Stronger-than-usual credential rotation, certificate pinning, model hashes and recovery tests justify a controlled trial, but network trust, optional cloud disclosure, model licensing and undocumented future Protect compatibility remain operator responsibilities.

## What It Is

Keystone presents itself to Protect as adoptable virtual hardware. The AI Key path handles natural-language/photo search and event enrichment; the optional AI Port path adds detections for paired ONVIF cameras. The README claims compatibility with Protect 7.3.74, 7.4.112 and 7.4.114 and up to ten HD cameras for its virtual AI Port. These are upstream claims, not capacity or interoperability results reproduced here. Hardware-price comparisons in the README are not an independently verified cost estimate. [README.md](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/README.md)

The source implements CLIP search, caption/tag processing, optional faces, plates and speech, and webhook/MQTT notification. Not every feature is enabled or free of additional terms merely because the code is Apache-2.0. This is a community interoperability layer, explicitly unaffiliated with Ubiquiti. [NOTICE](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/NOTICE)

## Stack

| Layer | Technology / role |
|-------|-------------------|
| Runtime | Python CLI, asyncio services, aiohttp HTTP/WebSocket |
| Models | ONNX Runtime; CLIP embeddings, YOLOX detection; optional specialized models |
| Caption backend | Ollama, OpenAI-compatible, OpenAI or Anthropic |
| Storage | PostgreSQL with vector support for Protect search; SQLite dashboard history; JSON adoption state |
| UI | React/TypeScript, Vite single-file bundle served by Python |
| Deployment | Linux Compose/containers, Home Assistant, native macOS; optional hardware acceleration |

Evidence: [pyproject.toml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/pyproject.toml), [web/package.json](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/web/package.json), [docker-compose.yml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/docker-compose.yml), [src/keystone/app.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/app.py).

## Key Features

### Native search rather than a parallel camera UI

`SearchService` connects to Protect's search WebSocket, handling NL_PARSE and IMAGE_SEARCH. CLIP embeddings and the semantic tag index map queries to Protect vocabulary, while temporal parsing adds time constraints. This is useful integration engineering; semantic accuracy, identities and motion descriptions are still probabilistic, not forensic evidence. [src/keystone/search.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/search.py), [src/keystone/semantic_search.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/semantic_search.py)

### Separate live and retroactive work

The worker creates bounded live and retroactive queues, prioritizing live activity so a historical indexing burst cannot consume every live slot. It also contains cross-camera context, caption processing and specialized inference paths. This is valuable scheduling discipline, but not a durable job ledger or proof of exactly-once execution after a crash. [src/keystone/worker.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/worker.py) (queue construction around lines 1273–1282).

### Integrity checks and meaningful security tests

Default CLIP downloads use expected hashes; NOTICE records immutable sources and hashes for multiple optional models. Custom CLIP repositories do not inherit the default repository's known hashes. Tests explicitly cover credential rotation during database sync failure, adoption peer rejection/rate limiting and model pinning. These are inspected mechanisms/test cases, not a claim that all artifacts or deployments are verified. [src/keystone/embedder.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/embedder.py), [tests/test_security_hardening.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/tests/test_security_hardening.py)

## Architecture

`cli.py` starts the application orchestration in `app.py`: discovery and management/adoption, authenticated controller control, worker services, search, optional AI Port and status UI. `control.py` implements UCP4 command dispatch over the controller connection; `aiport.py` provides the virtual-camera integration, with detection/audio/motion components split into separate modules. PostgreSQL is a companion service exposed to Protect; it is not a modification of the controller's own database. [src/keystone/cli.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/cli.py), [src/keystone/app.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/app.py), [src/keystone/control.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/control.py), [src/keystone/aiport.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/aiport.py)

The system has no general model-directed shell tool loop in the inspected control dispatch. Controller commands can alter persistent device settings, rotate credentials, reset adoption and schedule inference; supported actions are enumerated and unknown actions rejected. `sshService` is a no-op, not an SSH server. The service does invoke local processes such as psql for password synchronization, using argv and PGPASSWORD rather than embedding the password in command-line URLs. This still gives the service meaningful database and camera authority. [src/keystone/control.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/control.py) (dispatch at lines 868–1059, database subprocess at 1187 onward).

Maintainability is mixed: focused feature modules and many regression tests coexist with a roughly 4,900-line worker and 3,300-line AI Port implementation. A large compatibility surface needs review on upgrades, not just a successful container restart.

## Security, Credentials and Privacy

- **Adoption is restricted, not universally authenticated by network location alone.** AI Key adoption checks the actual TCP peer against the configured controller/explicit trusted networks, then verifies credentials and validates the destination controller host and WSS protocol. Rotated management credentials use salted PBKDF2-SHA256 or supported SHA-512-crypt verification; adopted HTTP management does not fall back to factory credentials. The first controller-driven password rotation has an explicit bootstrap exception before a rotated credential exists. [src/keystone/auth.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/auth.py), [src/keystone/control.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/control.py)
- **TLS is pinned, with a first-contact caveat.** Automatic first-use pinning defaults on. Subsequent connections enforce the exact leaf fingerprint despite the underlying self-signed-certificate context using CERT_NONE. This is not equivalent to unconditionally disabling TLS verification, but first contact still needs a trusted network or independently supplied fingerprint. Protect certificate replacement requires deliberate pin maintenance. [src/keystone/tls.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/tls.py), [src/keystone/config.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/config.py)
- **The dashboard is not a multi-user authenticated application.** The sample binds to loopback, with an empty allowed-client list. The status app has optional IP/CIDR middleware, not login sessions; empty means any reachable client. GET endpoints expose status/activity/history, while healthz bypasses the optional IP gate. Binding to all interfaces therefore needs firewall/proxy authentication and TLS; a trusted LAN label is not privacy isolation. No permissive CORS middleware was apparent in this app, but CORS is not an authentication substitute. [config.example.yaml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/config.example.yaml), [src/keystone/web_ui.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/web_ui.py) (lines 235–345).
- **Local-first is conditional.** OpenAI/Anthropic or a remote compatible vision URL receives inference payloads including images. API keys are resolved by configuration and sent in provider headers. Webhooks/MQTT can export descriptions, tags, camera/event identifiers and identities. Biometric matches, plates and transcripts are sensitive even when stored locally. Keep endpoints and logs within the intended trust domain, review retention and consent, and do not treat generated names/captions as reliable identification. [src/keystone/vlm.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/vlm.py), [src/keystone/notifier.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/notifier.py)
- **Host networking expands the deployment boundary.** Compose uses host networking for both services, drops Keystone capabilities except NET_BIND_SERVICE and mounts config read-only. PostgreSQL's initializer limits network admin login to loopback, uses controller-specific TLS/SCRAM rules and rejects other remote clients, but local Unix socket access uses trust. NAT trusted-peer allowances broaden which machines can satisfy the source check; restrict before NAT. Existing PostgreSQL data directories do not automatically rerun first-initialization rules. [docker-compose.yml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/docker-compose.yml), [docker/init-protect-ssl.sh](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/docker/init-protect-ssl.sh), [README.md](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/README.md)

These are static boundary observations, not a penetration test or an exhaustive vulnerability assessment.

## Persistence and Recovery

Device identity, adoption and credentials are written as JSON using a mode-0600 temporary file, file fsync and atomic replacement. This reduces torn writes; it is not a tested backup/restore or a full power-loss durability guarantee. Control reset/rotation paths include locking and generation/epoch checks to reject stale mutations. [src/keystone/control.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/control.py) (lines 117–165 and reset/dispatch paths).

Dashboard history uses SQLite WAL, synchronous=NORMAL, restrictive file/sidecar permissions and 30-day retention. Failed writes enter a bounded, in-memory retry queue of 100 records; dropped data is tracked as gaps, and history endpoints can report incomplete history rather than silently claiming completeness. Persistent history is real, but pending retries can be lost in a hard crash. Live inference queues are also memory-resident. [src/keystone/history.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/history.py), [src/keystone/history_query.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/history_query.py), [src/keystone/web_ui.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/src/keystone/web_ui.py)

Back up configuration, adoption state/certificates and PostgreSQL data coherently. Preserve volume ownership; test restore and re-adoption separately. A controller credential rotation can succeed while PostgreSQL synchronization fails, with retry scheduled: monitor database/search health, not merely process liveness. [tests/test_security_hardening.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/tests/test_security_hardening.py), [docker-compose.yml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/docker-compose.yml)

## Maturity and Verification

Anonymous GitHub metadata observed on 2026-12-05 reported 1,029 stars, 112 forks and 43 open issues (the repository counter can include PRs), with last push at 19:10:45 UTC. These are transient interest/activity signals, not evidence of reliability. The pinned commit was committed at 19:10:44 UTC; latest-release metadata identified v0.1.8. The Actions API for the exact reviewed SHA reported completed/success for CI, Docker and Release when checked. This is remote status metadata, not a local test result or an audit of every log.

The CI definition covers Python 3.12/3.13 Linux and macOS tests/lint, Compose setup and file permissions, ARM/x86 Home Assistant smoke builds, and dashboard typecheck/lint/tests/build plus bundle freshness. Regression suites include mock Protect integration, security, history/recovery, AI Port scenarios and inference paths. [.github/workflows/ci.yml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/.github/workflows/ci.yml), [tests/test_e2e_mock_protect.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/tests/test_e2e_mock_protect.py), [tests/test_history_store.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/tests/test_history_store.py), [tests/test_worker_job_health.py](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/tests/test_worker_job_health.py)

**Not verified:** real camera adoption, throughput/accuracy, GPU behavior, upgrade/restore outcomes, full dependency/model licensing chain, container provenance, or all test logs. No tests were run here. Dependency ranges and latest-tag defaults mean a fresh deployment need not reproduce this source snapshot without explicit version/image pinning.

Metadata sources: [repository API](https://api.github.com/repos/seeARMS/keystone), [latest release](https://github.com/seeARMS/keystone/releases/tag/v0.1.8), [exact-SHA workflow metadata](https://api.github.com/repos/seeARMS/keystone/actions/runs?head_sha=d8a687aadcca646118b194ba61e5e7ba4c2f8e5c).

## Comparison

| Option | Best fit | Tradeoff versus Keystone |
|--------|----------|-------------------------|
| Ubiquiti AI Key / AI Port | Official Protect integration and vendor lifecycle | Paid hardware; avoids owning this community compatibility layer. Pricing/features were not independently checked. |
| [Frigate](https://github.com/blakeblackshear/frigate) | A local NVR/detection stack under your own control | A different camera/NVR workflow rather than this virtual Protect device interface. |
| [unifi-protect-local-ai](https://github.com/Olli0103/unifi-protect-local-ai) | Study the upstream interoperability foundation | Keystone acknowledges adapting its control/adoption/TLS/worker code; compare current maintenance and scope before choosing. |

These are architectural alternatives, not benchmarked or freshly audited substitutes. For existing Protect users, Keystone is the most directly relevant of these community approaches; for a new surveillance stack, first decide whether Protect integration is actually required.

## Self-Hosting Notes

Pilot on an isolated camera network with a fixed address and only the controller allowed to reach device/database ports. Keep the dashboard loopback-only or behind authenticated TLS. Pin a release/image rather than silently following latest; review installation scripts instead of blindly executing network-delivered root installers. Select the smallest feature set, measure actual camera load, then enable optional models individually.

Local inference still costs RAM, storage, power and potentially GPU capacity; cloud caption providers add per-request/token costs and data disclosure. No deployment or spend is required by this review. Source Apache-2.0 permission does not override separately downloaded model terms: NOTICE specifically identifies InsightFace weights as non-commercial research only, while alternative face backends have different terms. Verify chosen weights before commercial deployment. [NOTICE](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/NOTICE), [config.example.yaml](https://github.com/seeARMS/keystone/blob/d8a687aadcca646118b194ba61e5e7ba4c2f8e5c/config.example.yaml)

---

**Attribution:** seeARMS/keystone and Keystone Contributors; Apache-2.0. Upstream interoperability attribution: Olli0103/unifi-protect-local-ai. No source code or model weights extracted.
