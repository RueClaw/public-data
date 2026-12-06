# MicroMDM ecosystem (micromdm)

**Repo / canonical scope:** https://github.com/micromdm — organization ecosystem, not a review of one repository.
**License:** Component-specific; all nine selected code repositories have MIT LICENSE files. No organization-wide license is implied.
**Reviewed / retrieved:** 2026-12-06 (UTC).
**Revision:** Exact default-branch commits and separately observed latest releases below. A reviewed HEAD is not a promise that its features ship in the latest release.
**Verification:** Static source, documentation and anonymous public metadata inspection only. No source execution, builds, tests, accounts, certificates, enrollment, device commands, installation or live service probes.
**Stack:** Go libraries and reference HTTP servers; plist/CMS/X.509; APNs HTTP/2; filesystem key-value, MySQL and selected PostgreSQL backends.
**What it is:** A toolkit for engineers building Apple device-management infrastructure, not a turnkey organization-wide fleet-management product.

---

## Verdict

⚠️ **Interesting: a credible component ecosystem, not a blanket deploy recommendation.** NanoMDM and the Nano suite are the maintained direction; MicroMDM v1 is explicitly deprecated and unsupported after 2025 despite its repository remaining unarchived. Choose these building blocks when you can own PKI, enrollment, authorization, persistence and recovery. Do not start a new deployment on v1 or treat the old SCEP quickstart as a production security baseline.

## What It Is

The organization spans protocol servers, enrollment API clients, certificate tooling, workflow engines, support libraries and historical experiments. Its strongest design choice is explicit decomposition: a device checks in to an MDM protocol service, a durable queue supplies commands, and APNs asks the device to reconnect. APNs acceptance is not command completion; results arrive through later MDM exchanges.

The current official migration recommendation is NanoMDM and/or the Nano suite. NanoHUB is an available integration layer, not evidence that everything is now a complete product. NanoCMD itself explicitly says it is not a fleet orchestrator or complete MDM solution. GitHub archival status, recent dependency pushes and project support policy answer different questions.

## Scope and provenance

Included deeply: NanoMDM README, operations/quickstart guides, go.mod, cmd/nanomdm/main.go, HTTP certificate middleware, service/certauth, push/nanopush, storage schemas, Makefile and CI. Included at component-boundary depth: MicroMDM v1 status and dependency/CI baseline; NanoDEP README, operations guide, depserver entry point, storage/CI; SCEP warning, configuration and dependencies; NanoHUB, NanoCMD, NanoAXM, MDM Util and micro2nano READMEs, manifests, guides, licenses and CI. Official website source supplies the maintenance and certificate-transition context.

Excluded from code audit: the other organization repositories, complete dependency graphs, KMFDDM internals (outside the organization), all third-party service implementations, deployed configurations and Apple server behavior. The inventory below covers all 29 public repositories returned by the anonymous organization API; its under-100 result fits one page. No private repositories or authenticated-only sources were used. No prior review with this canonical organization scope was found in the public index or review collection.

### Pinned component evidence

| Component | Reviewed commit | Latest release observed (publication UTC) | License / static Go test files |
|---|---|---|---|
| [micromdm](https://github.com/micromdm/micromdm/blob/9e10d348630f6e2846fd77a3a53e5ea623a272d7/README.md) | [9e10d348630f6e2846fd77a3a53e5ea623a272d7](https://github.com/micromdm/micromdm/commit/9e10d348630f6e2846fd77a3a53e5ea623a272d7) | [v1.13.1](https://github.com/micromdm/micromdm/releases/tag/v1.13.1) (2025-10-17) | [MIT](https://github.com/micromdm/micromdm/blob/9e10d348630f6e2846fd77a3a53e5ea623a272d7/LICENSE); 18 |
| [nanomdm](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/README.md) | [349bac525da16f898365b71a64577875dcabe1ea](https://github.com/micromdm/nanomdm/commit/349bac525da16f898365b71a64577875dcabe1ea) | [v0.9.0](https://github.com/micromdm/nanomdm/releases/tag/v0.9.0) (2025-12-25) | [MIT](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/LICENSE); 24 |
| [nanodep](https://github.com/micromdm/nanodep/blob/a40e6977cbe11973536c21a02671215694e8f6ab/README.md) | [a40e6977cbe11973536c21a02671215694e8f6ab](https://github.com/micromdm/nanodep/commit/a40e6977cbe11973536c21a02671215694e8f6ab) | [v0.7.0](https://github.com/micromdm/nanodep/releases/tag/v0.7.0) (2025-12-25) | [MIT](https://github.com/micromdm/nanodep/blob/a40e6977cbe11973536c21a02671215694e8f6ab/LICENSE); 8 |
| [scep](https://github.com/micromdm/scep/blob/9902c1a3549891d080e9b4d476e37fb2f8ae22ff/README.md) | [9902c1a3549891d080e9b4d476e37fb2f8ae22ff](https://github.com/micromdm/scep/commit/9902c1a3549891d080e9b4d476e37fb2f8ae22ff) | [v2.3.0](https://github.com/micromdm/scep/releases/tag/v2.3.0) (2025-01-23) | [MIT](https://github.com/micromdm/scep/blob/9902c1a3549891d080e9b4d476e37fb2f8ae22ff/LICENSE); 7 |
| [nanohub](https://github.com/micromdm/nanohub/blob/f923019979e27219b3dbe584daad217757d95742/README.md) | [f923019979e27219b3dbe584daad217757d95742](https://github.com/micromdm/nanohub/commit/f923019979e27219b3dbe584daad217757d95742) | [v0.2.0](https://github.com/micromdm/nanohub/releases/tag/v0.2.0) (2025-12-25) | [MIT](https://github.com/micromdm/nanohub/blob/f923019979e27219b3dbe584daad217757d95742/LICENSE); 2 |
| [nanocmd](https://github.com/micromdm/nanocmd/blob/c571ad2907d68b9f01175d7f7105e3d366b1e0cc/README.md) | [c571ad2907d68b9f01175d7f7105e3d366b1e0cc](https://github.com/micromdm/nanocmd/commit/c571ad2907d68b9f01175d7f7105e3d366b1e0cc) | [v0.7.1](https://github.com/micromdm/nanocmd/releases/tag/v0.7.1) (2026-11-02) | [MIT](https://github.com/micromdm/nanocmd/blob/c571ad2907d68b9f01175d7f7105e3d366b1e0cc/LICENSE); 22 |
| [nanoaxm](https://github.com/micromdm/nanoaxm/blob/874fa362788ab67eff3a8e809f2cac9c8ef6ec2e/README.md) | [874fa362788ab67eff3a8e809f2cac9c8ef6ec2e](https://github.com/micromdm/nanoaxm/commit/874fa362788ab67eff3a8e809f2cac9c8ef6ec2e) | [v0.2.0](https://github.com/micromdm/nanoaxm/releases/tag/v0.2.0) (2025-12-24) | [MIT](https://github.com/micromdm/nanoaxm/blob/874fa362788ab67eff3a8e809f2cac9c8ef6ec2e/LICENSE); 5 |
| [mdmutil](https://github.com/micromdm/mdmutil/blob/238b22d895230f46dea5811e6563f088e7b5d614/README.md) | [238b22d895230f46dea5811e6563f088e7b5d614](https://github.com/micromdm/mdmutil/commit/238b22d895230f46dea5811e6563f088e7b5d614) | [v0.3.1](https://github.com/micromdm/mdmutil/releases/tag/v0.3.1) (2026-09-23) | [MIT](https://github.com/micromdm/mdmutil/blob/238b22d895230f46dea5811e6563f088e7b5d614/LICENSE); 3 |
| [micro2nano](https://github.com/micromdm/micro2nano/blob/b0a069736cd2df2be486631bbed9f26350b8a1dc/README.md) | [b0a069736cd2df2be486631bbed9f26350b8a1dc](https://github.com/micromdm/micro2nano/commit/b0a069736cd2df2be486631bbed9f26350b8a1dc) | [v0.4.0](https://github.com/micromdm/micro2nano/releases/tag/v0.4.0) (2026-08-18) | [MIT](https://github.com/micromdm/micro2nano/blob/b0a069736cd2df2be486631bbed9f26350b8a1dc/LICENSE); 0 |

Official website source: [2a0cf86799618e0930a5306d94779ecb70d19df2](https://github.com/micromdm/website/tree/2a0cf86799618e0930a5306d94779ecb70d19df2). Test-file counts are inventory, not coverage or passed tests. Releases were read from each repository's anonymous GitHub latest-release endpoint; release artifacts were not executed or verified.

### Organization inventory

Source: [anonymous GitHub organization repository listing](https://api.github.com/orgs/micromdm/repos?per_page=100&type=public), retrieved 2026-12-06 UTC. “Open” means not archived, **not** supported. Push dates may reflect automation. License metadata below is GitHub's detection only outside the selected core; unknown/other is not permission to redistribute.

| Public repository | Archived? | Last push UTC | Reported license |
|---|---|---|---|
| [plist](https://github.com/micromdm/plist) | no | 2026-11-18 | NOASSERTION |
| [mdm](https://github.com/micromdm/mdm) | yes | 2018-03-08 | MIT |
| [micromdm](https://github.com/micromdm/micromdm) | no | 2026-11-16 | MIT |
| [dep](https://github.com/micromdm/dep) | yes | 2018-05-12 | MIT |
| [tools](https://github.com/micromdm/tools) | yes | 2017-12-04 | MIT |
| [scep](https://github.com/micromdm/scep) | no | 2026-01-22 | MIT |
| [squirrel](https://github.com/micromdm/squirrel) | no | 2021-06-16 | MIT |
| [micromdm-ui](https://github.com/micromdm/micromdm-ui) | yes | 2016-08-04 | MIT |
| [checkin](https://github.com/micromdm/checkin) | yes | 2016-11-30 | not detected |
| [command](https://github.com/micromdm/command) | yes | 2016-11-30 | not detected |
| [website](https://github.com/micromdm/website) | no | 2026-11-13 | MIT |
| [depmon](https://github.com/micromdm/depmon) | no | 2017-04-16 | not detected |
| [pkcs7](https://github.com/micromdm/pkcs7) | yes | 2017-07-04 | MIT |
| [go4](https://github.com/micromdm/go4) | no | 2024-02-15 | MIT |
| [absinthe](https://github.com/micromdm/absinthe) | no | 2017-08-28 | not detected |
| [docs](https://github.com/micromdm/docs) | yes | 2018-02-12 | MIT |
| [ulog](https://github.com/micromdm/ulog) | no | 2018-02-25 | not detected |
| [flow](https://github.com/micromdm/flow) | yes | 2018-07-24 | not detected |
| [nanomdm](https://github.com/micromdm/nanomdm) | no | 2026-12-01 | MIT |
| [micro2nano](https://github.com/micromdm/micro2nano) | no | 2026-08-18 | MIT |
| [nanodep](https://github.com/micromdm/nanodep) | no | 2026-12-03 | MIT |
| [nanocmd](https://github.com/micromdm/nanocmd) | no | 2026-12-01 | MIT |
| [nanolib](https://github.com/micromdm/nanolib) | no | 2026-12-01 | MIT |
| [nanohub](https://github.com/micromdm/nanohub) | no | 2026-12-01 | MIT |
| [nanoaxm](https://github.com/micromdm/nanoaxm) | no | 2026-12-01 | MIT |
| [apple-device-services](https://github.com/micromdm/apple-device-services) | no | 2026-11-16 | MIT |
| [.github](https://github.com/micromdm/.github) | no | 2026-09-12 | not detected |
| [mdmutil](https://github.com/micromdm/mdmutil) | no | 2026-12-04 | MIT |
| [github-actions](https://github.com/micromdm/github-actions) | no | 2026-11-18 | MIT |

The 9 archived repositories are historical, including the old UI, DEP client, MDM command/check-in splits and docs. Among unarchived projects, depmon, absinthe and ulog last pushed in 2017–2018, squirrel in 2021 and go4 in 2024; no current support guarantee was established. The Nano family, mdmutil, plist and shared CI have recent 2026 pushes. SCEP remains unarchived but carries a security/support warning. This mixed state is why an organization-wide maturity score would mislead.

For orientation only, GitHub reported MicroMDM v1 at 2,713 stars / 404 forks / 104 open issues-and-PRs, and NanoMDM at 737 / 122 / 24. Those counters are neither adoption verification nor a security assessment; issue triage and maintainer response times were not audited.

## Stack and product boundaries

| Layer | Component and responsibility | What it does not buy you |
|---|---|---|
| Legacy integrated server | MicroMDM v1: API-first MDM, embedded SCEP/DEP pieces, Bolt dependency | Ongoing support; its README explicitly ends it |
| Protocol and push | NanoMDM: enrollment check-ins, certificate association, command queue, APNs; HTTP/service/storage interfaces | UI, native TLS termination, SCEP, profile hosting, ADE API client, automatic blueprints or VPP |
| Enrollment service APIs | NanoDEP: DEP/ADE configuration, token handling, reverse proxy, device sync/assignment | Device command delivery or a full enrollment portal |
| Newer organization API | NanoAXM: ABM/ASM OAuth 2 API configuration and proxy/client libraries | A general replacement for every DEP endpoint or MDM server |
| Workflow | NanoCMD: sequences, response matching, NotNow/timeouts, domain subsystems | Complete fleet inventory, all commands, policy orchestration |
| Composition | NanoHUB: NanoMDM + NanoCMD + external KMFDDM reference server/library | Proven universal backend parity or turnkey administrator console |
| Identity issuance | micromdm/scep: basic client/server; smallstep/scep dependency | Production-grade CA assurance; README recommends a more robust CA |
| Certificate / migration tools | mdmutil: MDM certificate and related helpers; micro2nano: migration and API translation | Apple account approval, lossless backup, automatic operational migration |

Each boundary is stated in the pinned component README or operations guide above. NanoMDM's APNs provider is inside its repository under push/nanopush, not a separate public “nanopush” repository in this inventory. Shared nanolib/plist and external libraries are dependencies, not an audited expansion of the core scope.

## Key Features

### Composition rather than a monolith

NanoMDM's entry point wires standard HTTP handlers to composable services and storage. Certificate validation and enrollment-to-certificate association are separate controls; webhook and declarative-management forwarding are optional integrations. NanoHUB reduces inter-process wiring by combining NanoMDM, NanoCMD and KMFDDM, while adding their combined version/schema obligations. In its reviewed manifest, NanoHUB pins NanoMDM v0.9.0, NanoCMD v0.7.1 and KMFDDM v0.8.3: it does not automatically use the separately reviewed latest NanoMDM HEAD.

### Current direction is not the old quickstart

The v1 README says deprecated and unsupported as of end-2025, and the 2025 maintenance post says migrate. The SCEP README now warns its included CA/server lacks critical security-related features and may not be supported in future. Its core protocol library moved to Smallstep. For new PKI design, evaluate a maintained CA such as step-ca and Apple-recommended ACME/device attestation where the device and enrollment integration support it; do not assume NanoMDM alone implements that provisioning flow.

### API-first is powerful—and privileged

NanoMDM exposes raw plist command enqueue and push APIs, not the old JSON command API. micro2nano offers a translation path. Multi-topic push support can help composition, but “potentially multi-tenant” in a README is not tenant-isolated authorization. A broad API key remains a broad API key.

## Architecture, authority and privacy

1. **Authority starts before a device connects.** Only manage legitimately owned or explicitly authorized devices. Enrollment method, OS, supervision and payload rights constrain actual capabilities. Profile-based/device enrollment and ADE generally give more organizational control; User Enrollment has stronger privacy separation. NanoMDM supporting protocol identifiers does not prove a complete account-driven enrollment UX for every Apple method.
2. **Separate device ingress from administration.** NanoMDM authenticates its API with HTTP Basic username plus one configured key; absent key disables API routes. NanoDEP and NanoHUB likewise document Basic/API-key interfaces. Treat keys as fleet-control credentials, put administrator access behind TLS and a private/strongly authenticated boundary, and add least-privilege policy, approval for destructive commands, audit logs and rate limits outside these reference APIs. No per-human RBAC guarantee was established.
3. **Protect the certificate trust path.** The NanoMDM code verifies identity chains and associates certificate hashes with enrollments. Its certificate-header mode assumes a trusted proxy has authenticated the client. Strip externally supplied identity headers, overwrite them at that proxy and block direct backend access; certificate text alone is not proof of private-key possession. The default Mdm-Signature path verifies signed message bodies. These are design checks, not a penetration-test result.
4. **Migration deliberately relaxes a boundary.** The optional migration endpoint bypasses device certificate checks while retaining API authentication; retroactive association can allow spoofing of previously unassociated migrated devices. Enable these only in a constrained migration window with known source data; remove the exception afterward.
5. **Limit privacy exposure.** Inventory, serials, user identifiers, command responses, bootstrap/unlock tokens and certificate material can reside in databases or event consumers. The PostgreSQL schema explicitly includes several of these. Dump mode writes complete MDM bodies to stdout. Minimize collection, restrict debug logs and backup access, define retention and use webhook/DDM HMAC options with TLS and receiver verification. HMAC is not an operator authorization system or a retention policy.
6. **Capability is not unlimited surveillance.** Depending on platform and enrollment, commands can change security configuration, install managed content, lock or erase devices. Apple constrains personal-data access; do not equate MDM with reading personal messages. Avoid assuming every command works on every enrollment. OS/device testing is still required.

Evidence: [nanomdm/cmd/nanomdm/main.go](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/cmd/nanomdm/main.go), [nanomdm/http/mdm/mdm_cert.go](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/http/mdm/mdm_cert.go), [nanomdm/service/certauth/certauth.go](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/service/certauth/certauth.go), [nanomdm/docs/operations-guide.md](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/docs/operations-guide.md), [nanomdm/storage/pgsql/schema.sql](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/storage/pgsql/schema.sql).

## Self-Hosting Notes

### Apple and certificate obligations

You need reachable HTTPS with a stable enrollment/server URL, a trusted TLS chain, unique device identity certificates, an appropriate enrollment profile, and an MDM-specific APNs push certificate/private key. APNs is an Apple dependency even when every server component is self-hosted; it is a wakeup path, not the command transport. A normal app push credential is not a substitute.

Keep four concerns distinct: TLS server identity; device identity/issuing CA; the vendor “MDM CSR” certificate used to sign push requests; and the resulting Apple-issued APNs push certificate. ADE additionally requires appropriate Apple Business/School Manager organization/device assignment and server tokens; it is not granted merely by installing NanoDEP. NanoAXM uses its separate OAuth 2 credentials for the newer APIs.

MDM Util's current guide says a standard Apple Developer account can obtain MDM CSR capability, that only its Account Holder can do so, and that Developer Support may need to enable the option. Both the vendor certificate and APNs certificate expire yearly. Renew the existing push certificate/topic, rather than creating an unrelated certificate, and maintain institutional access to the responsible Apple account and MFA. Plan ADE token renewals, TLS/CA-chain and device-certificate renewal independently.

The November 2026 official blog supersedes older Enterprise-only and Profile Manager-era advice: it identifies owning a developer account as the supported route. It describes mdmcert.download v2 as a separately operated, unofficial service requiring GitHub/GitLab sign-in—not a MicroMDM organization project or guaranteed support dependency. No account creation or service use was performed for this review.

### Persistence, backups and recovery

At reviewed HEAD, NanoMDM defaults to filekv; its older file backend is deprecated and gated. MySQL and PostgreSQL need the schemas/migrations for the selected version. In-memory mode is explicitly volatile. NanoHUB has file/MySQL/in-memory options in its own guide; do not infer PostgreSQL composition support just because NanoMDM supports it. NanoHUB's MySQL setup requires schemas for all three constituent projects matching its manifest versions.

Back up more than the binary: consistent enrollment/certificate associations, command and response state, APNs certificates and private keys, CA keys/state where locally hosted, ADE/OAuth credentials and configuration, profiles, workflow/DDM stores, proxy trust configuration and operational account recovery records. Encrypt backups, separate recovery authority from routine API access, and test restoration into an isolated environment before production approval. These are reviewer recommendations, not a verified turnkey backup feature.

NanoMDM's multi-storage adapter is not a backup replication system: only the first store supplies results and there is no backfill/synchronization. nano2nano/micro2nano migration is lossy, not a full restore: history/inventory and some unlock-token data may be omitted, and the documented NanoMDM migration requires exactly the same server URL. Preserve APNs topic identity and trust continuity. Losing these can require device re-enrollment; a fresh database cannot reconstruct trust and queues from the server executable.

### Cost and operational fit

The selected MIT components do not impose per-device software license fees. That does not make the system free to operate. Budget for domain/DNS, reliable HTTPS ingress, storage and database operations, encrypted off-site backups, monitoring, upgrades, PKI custody, Apple renewal administration and on-call engineering. The November 2026 maintainer post quotes US$99/year for a standard Apple Developer account; this is a dated source quote, not an independently verified account-specific price or approval guarantee. No purchases are recommended or authorized here. Third-party signing availability and hosted-MDM pricing were not tested.

The hardest cost is lifecycle ownership: asynchronous commands, offline devices, expired identity chains, restore rehearsals, privacy access requests and migration planning. A small executable does not imply a small operational burden.

Operational sources: [mdmutil/docs/operations-guide.md](https://github.com/micromdm/mdmutil/blob/238b22d895230f46dea5811e6563f088e7b5d614/docs/operations-guide.md), [nanodep/docs/operations-guide.md](https://github.com/micromdm/nanodep/blob/a40e6977cbe11973536c21a02671215694e8f6ab/docs/operations-guide.md), [nanoaxm/docs/operations-guide.md](https://github.com/micromdm/nanoaxm/blob/874fa362788ab67eff3a8e809f2cac9c8ef6ec2e/docs/operations-guide.md), [nanohub/docs/operations-guide.md](https://github.com/micromdm/nanohub/blob/f923019979e27219b3dbe584daad217757d95742/docs/operations-guide.md), [micro2nano/docs/operations-guide.md](https://github.com/micromdm/micro2nano/blob/b0a069736cd2df2be486631bbed9f26350b8a1dc/docs/operations-guide.md), [website/content/blog/mdmcert-download-10-years.md](https://github.com/micromdm/website/blob/2a0cf86799618e0930a5306d94779ecb70d19df2/content/blog/mdmcert-download-10-years.md).

## Maturity, tests and limitations

All nine selected repositories have CI definitions and Go test commands; presence is not success. NanoMDM's Makefile invokes go test with race and coverage flags, and its CI declares Linux/macOS/Windows matrices. NanoDEP additionally declares MySQL and PostgreSQL service-backed test jobs. MicroMDM v1 still declares a Go 1.20.x CI matrix; SCEP declares 1.19.x, whereas the Nano projects use newer matrices. These differences reinforce the need for component-specific assessment.

Static test-file counts range from zero in micro2nano to 24 in NanoMDM. They do not measure assertions, meaningful scenario coverage or fleet compatibility. No tests, builds, dependency vulnerability scanner, real Apple protocol exchanges, benchmark, restore, migration or enrollment were run. GitHub Actions results and unresolved issue content were not audited. Recent pushes can be dependency/CI work, not a support commitment. Published tags often lag reviewed HEAD; select and qualify exact release combinations rather than deploying moving main/latest tags.

The source inspection found useful security boundaries and explicit warnings, not proof of absence of vulnerabilities. CORS, request-size limits, replay defenses, availability under malicious traffic, tenant separation and certificate revocation behavior were not comprehensively audited. The operating environment must supply missing controls. No guarantee of compliance, uptime, Apple account eligibility or current device compatibility follows from this review.

## Comparison

| Option | Better fit | Tradeoff |
|---|---|---|
| NanoMDM + selected components | Building a custom MDM control plane; protocol/library reuse | You supply UI, policy, enrollment integration, operations and support |
| NanoHUB | Integrating NanoMDM, command workflows and DDM in one reference server | Still component engineering; combined storage/version/security responsibilities |
| Fleet | Product-level MDM plus broader device inventory/management | Fleet's README says it uses NanoMDM; free MIT and commercial portions need separate feature/license evaluation |
| Zentral | Apple MDM plus integrated inventory and open-source agent orchestration | More integrated operations; README flags ZPEL-1.0-licensed features, so do not assume all capabilities are permissively free |
| step-ca | Replacing the basic SCEP CA with a dedicated identity service | A PKI component, not an MDM alternative; integration still required |

Alternatives are orientation, not comparative deployment tests or purchasing recommendations. Public READMEs for [Fleet](https://github.com/fleetdm/fleet) and [Zentral](https://github.com/zentralopensource/zentral) were retrieved 2026-12-06; feature and licensing statements above are their descriptions. The SCEP project's own warning points to [smallstep/certificates](https://github.com/smallstep/certificates).

## License and reuse

The actual LICENSE files of MicroMDM, NanoMDM, NanoDEP, SCEP, NanoHUB, NanoCMD, NanoAXM, MDM Util and micro2nano contain MIT terms: preserve the copyright and permission notice in copies/substantial portions; software is provided without warranty. Victor Vrantchan and Jesse Peterson are among the named copyright holders. Dependencies and outside projects retain their own terms. Inventory entries marked NOASSERTION or not detected are unresolved, not MIT by association; no code was extracted from them. This review is analysis, not a source-code redistribution bundle.

## Official documentation and evidence map

- [Apple: enrollment methods](https://support.apple.com/guide/deployment/enrollment-methods-for-apple-devices-dep08f54fcf6/web): enrollment, supervision and privacy boundaries. Its prose was read; extracted icon-only table cells were not used to infer command-by-command support.
- [Apple: certificates for device management services and devices](https://developer.apple.com/documentation/devicemanagement/managing-certificates-for-device-management-services-and-devices): valid TLS chain, unique identities, recommended ACME, SCEP option, identity association and signed messages. The current canonical documentation JSON was read after legacy paths redirected/returned 404.
- [website/content/blog/micromdm-v1-maintenance-mode.md](https://github.com/micromdm/website/blob/2a0cf86799618e0930a5306d94779ecb70d19df2/content/blog/micromdm-v1-maintenance-mode.md).
- [website/content/blog/scepping-stone.md](https://github.com/micromdm/website/blob/2a0cf86799618e0930a5306d94779ecb70d19df2/content/blog/scepping-stone.md).
- [website/content/blog/mdmcert-download-10-years.md](https://github.com/micromdm/website/blob/2a0cf86799618e0930a5306d94779ecb70d19df2/content/blog/mdmcert-download-10-years.md).
- [nanomdm/push/nanopush/nanopush.go](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/push/nanopush/nanopush.go).
- [nanomdm/Makefile](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/Makefile).
- [nanomdm/.github/workflows/on-push-pr.yml](https://github.com/micromdm/nanomdm/blob/349bac525da16f898365b71a64577875dcabe1ea/.github/workflows/on-push-pr.yml).
- [nanodep/.github/workflows/on-push-pr.yml](https://github.com/micromdm/nanodep/blob/a40e6977cbe11973536c21a02671215694e8f6ab/.github/workflows/on-push-pr.yml).
- [nanohub/go.mod](https://github.com/micromdm/nanohub/blob/f923019979e27219b3dbe584daad217757d95742/go.mod).

**Attribution:** MicroMDM organization and component contributors; selected core code under MIT as individually linked. Apple documentation © Apple; alternative descriptions attributed to their publishers.
