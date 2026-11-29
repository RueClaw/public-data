# Paddock (paduction/paddock)

**Repo:** https://github.com/paduction/paddock
**License:** MIT; retain the copyright and permission notice when reusing code. Bundled fonts/icons and dependencies retain their own terms.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** a23052b427a81722b55d3996f27f56d4305aaed1, main; tablet, core/UI packages, Home Assistant integration, desktop shell, optional Plex service, deployment tooling, tests and CI.
**Verification:** Static source review; anonymous GitHub metadata and exact-revision CI results checked. No installation, source execution, build, tests, accounts, live home/device probes or paid calls performed.
**Stack:** TypeScript, React 19, Zustand, Vite, Home Assistant WebSocket; Python integration; optional Rust/Tauri 2 shell and Python Plex proxy.
**What it is:** A configurable Home Assistant control interface for wall tablets, phones and desktops—not an AI agent runtime or a replacement home-automation server.

---

## Verdict

⚠️ **Interesting: a coherent household interface, not yet a default recommendation for unattended control.** The domain/controller/UI split is substantive, the configuration is separated from public assets, and backend schedules keep running without a tablet. Broad household authority, long-lived device credentials, an unauthenticated optional media proxy and a time-range scheduling edge case deserve attention before deployment.

## What It Is

Paduction's Paddock brings lights, covers, heating, cameras, music, cinema, energy, cleaning and schedules into a consistent touch interface. Screens are driven by a home-specific YAML configuration rather than hardcoded entities. English and French interfaces and a Tauri wrapper reuse the same tablet application. The README's screenshots describe a fictional home; they are presentation evidence, not independent proof of device compatibility. [S1]

The actual backend is a Home Assistant custom integration. It supplies resolved configuration to authenticated clients and implements its own schedule/mode storage and runner. Those schedules are **not native Home Assistant automations** and do not appear in Home Assistant's Automations page. The optional Plex service is a separate deployment, not a requirement for basic control. [S2], [S3], [S11]

## Stack

| Layer | Tech |
|---|---|
| Domain and connection | Framework-independent TypeScript rules; home-assistant-js-websocket |
| Interface | React, Zustand controllers, touch UI package, locally packaged fonts/icons, hls.js |
| Configuration | YAML plus hand-maintained TypeScript schema/validator; authenticated WebSocket delivery |
| Backend | Home Assistant Python integration; voluptuous command schemas; HA Store and event/timer helpers |
| Desktop | Tauri 2/Rust, reqwest sign-in bridge, opener and window-state plugins |
| Optional media | Python standard-library HTTP service; Docker Compose |
| Build/test | pnpm lockfile, Vite, TypeScript, Vitest; pytest with Home Assistant fixture package; Cargo.lock |

Manifest declarations are source evidence, not proof that a fresh dependency installation succeeds. [S4]

## Key Features

### A real separation of concerns

Core light rules transform HA entities and describe service calls without React. Zustand controllers manage optimistic UI state; widgets attach controllers to reusable components. For example, lighting holds a touched value briefly while HA catches up. That is a useful UX pattern, but a visually updated tile is not confirmation of device execution: the connection wrapper returns false on failure and the light controller does not await that result. [S5]

### Configuration outside the public bundle

The integration reads YAML outside HA's public static folder, resolves secrets, and sends it over an authenticated WebSocket. Frontend validation rejects malformed live configuration and can retain the previous configuration. This supports the narrow claim that the **build** need not contain house details—not a claim that details never leave the server. Every signed-in HA user can request the full resolved document, and the client caches it in localStorage. [S2], [S6]

### Schedules with bounded actions

The backend limits automation actions to configured entities, checks action count, clocks, offsets and positions, strips unknown fields, and rechecks the current allowlist on execution. The specifically configured gate is close-only even if also listed elsewhere. However, allowed scenes can have their own downstream effects; this is not a transitive guarantee that every configured scene is incapable of opening something. [S7]

## Architecture

Startup loads saved credentials, connects to HA, fetches/validates configuration, then imports the screens so modules see populated configuration. A shared connection subscribes to entities and exposes commands/services. Stores assemble domain views; the UI remains separate. The same frontend is bundled into the desktop shell. [S5], [S6]

The Python integration registers authenticated WebSocket commands for configuration and schedule CRUD/run/subscribe. It owns HA Store data, HA timers, presence listeners and service dispatch. Configuration schemas exist separately in TypeScript and Python automation models; this is approachable but creates synchronization work when extending actions or settings. [S2], [S3], [S7]

### Authority, security and privacy

- **Authentication is not per-user isolation.** Any authenticated HA user may read resolved configuration and create, replace, delete or run the shared schedules. The runner calls HA services without forwarding the requesting user's context or checking per-user entity permissions. Its configuration allowlist is the operative boundary; do not assume a restricted dashboard or non-admin account provides per-device isolation through this integration. This is a documented household model, not an unauthenticated-access finding. [S2], [S3], [S8]
- **Device tokens last ten years.** Sign-in requests a 3,650-day token and stores it in browser localStorage, not an OS keychain. Passwords are not persisted by the inspected flow; temporary refresh credentials are revoked best-effort. An unlocked/lost device or same-origin script compromise can expose account authority and cached configuration. Revocation in HA is the recovery path; revoking a token does not erase cached house details from the device. Use dedicated non-admin accounts, HTTPS and device locks. [S6], [S8], [S9]
- **Remote account reassignment is deliberately privileged.** Claiming a pending non-admin account token requires admin WebSocket authority and expires after ten minutes, with one claim. The assignment service accepts system-context calls as well as an explicitly checked admin caller. The pending slot is global rather than bound to a particular tablet; with multiple admin tablets, the first claimant wins. The old admin token must be revoked separately. [S2], [S8]
- **Desktop hardening is incomplete.** External links accept HTTP(S); the sign-in bridge validates authentication endpoint paths, disables redirects and sets a timeout. It does not bind requests to a separately trusted HA hostname, and the configured CSP is null. These are review/hardening points, not a demonstrated exploit. [S10]
- **Optional Plex proxy needs a private boundary.** It keeps the Plex token server-side and checks image paths, but exposes library/watch-progress metadata without client authentication, binds all interfaces and sends wildcard CORS. Compose publishes the port without a loopback restriction. Image dimensions are not bounded and there is no visible rate limiter. Keep it on a trusted segmented network or add authenticated access; do not expose it to the internet. [S11]
- **Local-first is not zero egress.** Optional game information fetches RAWG, Wikipedia and Wikidata directly; RAWG keys appear in API query strings and client configuration. External images/links also introduce service privacy and availability considerations. The privacy scanner is a useful pattern-based publication check, explicitly not a guarantee that real names/entities cannot leak. [S12]

### Persistence, failure and recovery

Schedules persist under HA Store's `paddock.automations` key and timers are reconstructed at startup. Saves are delayed by one second; acceptance is not proof that a sudden power loss cannot lose the latest edit. The restart test explicitly flushes storage before reloading, so it does not establish crash durability. Missed schedules are skipped, as documented; there is no durable work queue, catch-up or exactly-once claim. [S3], [S13]

**Time-range edge case:** the end timer is registered daily and checks only whether the schedule is enabled—not its day filter or whether its start actually ran. Thus a weekday-only range can still dispatch its inverse on weekends; an “off then on” range can switch a device on even when no corresponding start occurred. This follows directly from `_schedule` and `_fire`; it was not reproduced on a live system. Track active ranges across restart and test inactive-day endings before using this for consequential loads. [S3] (lines 116–153)

Dispatch uses nonblocking HA service calls and records `last_run` after dispatch attempts; that is not an all-devices-success receipt. Cached configuration can keep a familiar screen available when the backend is unreachable, but cannot make offline controls work. [S3], [S6]

Deployment uploads a next asset directory and retains a previous one, but the two renames are not one transactional exchange. The loader is replaced separately, the integration directory is deleted before being recopied, and YAML is copied independently. There is no complete automatic rollback across assets, integration, configuration and secrets. Back up HA configuration and storage first and retain a tested restore procedure. Treat the local deploy environment file as executable shell configuration. [S14]

## Maturity, License and Evidence

At retrieval, anonymous GitHub metadata reported **31 stars, 3 forks, 0 open issues**, with last push **2026-11-28T16:00:16Z**. These are discovery signals, not a safety score. No published GitHub releases or remote tags were returned. The integration declares **0.4.0**, while app/desktop manifests declare **0.1.0**; these are component versions, not a verified release tag. Only latest main is maintained according to SECURITY.md. [S4], [S15]

The exact reviewed commit's public CI run **46162798979** reports success for both app and integration jobs. The workflow includes frozen pnpm installation, privacy self-check, typecheck, Vitest, example config validation/export comparison, build, pytest, hassfest and HACS validation. There are 12 core TypeScript test files and Python model/integration tests, including schedule filtering and persistence across reload. This is meaningful evidence, but it does not cover tablet UX, physical-device outcomes, crash recovery, the optional proxy, or every desktop platform. CI installs the Python test dependency without a version pin and uses moving action refs, including main/master; neither the Rust test module nor desktop builds are invoked by the inspected workflow. [S13], [S16]

MIT permits modification and redistribution with notices and no warranty. The README credits Material Symbols under Apache-2.0 and Manrope under SIL OFL; dependency and service terms remain separate. No Figma asset-license audit, dependency vulnerability audit, hardware validation or independent Windows build was performed. The README itself says Windows has not been tried and no downloadable desktop installers are provided. [S1], [S17]

## Comparison

| Aspect | Paddock | Home Assistant dashboards | Mushroom cards |
|---|---|---|---|
| Scope | Opinionated whole-home interface and own schedule editor | Built-in configurable HA presentation | Custom cards inside HA dashboards |
| Backend changes | Custom integration, plus optional Plex service | Existing HA stack | Card frontend, not Paddock's schedule backend |
| Customization | YAML plus TypeScript/React work | Dashboard views/cards | Compose a dashboard with Mushroom cards |
| Best fit | A curated wall appliance with consistent screens | Lower-maintenance default starting point | Better visual controls without replacing the whole frontend |

Start with [native dashboards](https://www.home-assistant.io/dashboards/) if the goal is simply a household panel. Consider [Mushroom](https://github.com/piitaya/lovelace-mushroom) for card-level presentation changes. Choose Paddock when its coherent multi-screen design and wall-side schedule editing justify a separate frontend and integration lifecycle. Alternatives were compared at documented scope, not installed or benchmarked.

## Self-Hosting Notes

A functioning HA instance is required. Source instructions call for Node 22+, pnpm, entity discovery and manual YAML review, validation, building, copying assets/integration and restarting HA. Desktop adds Rust and platform libraries; the optional Plex service adds Docker or a Python process and a Plex credential. There is no required AI model, GPU or model download; coding-assistant setup is optional, not product runtime functionality. [S1], [S14]

No software purchase is required by the MIT source. Existing hardware, electricity, maintenance, optional media/provider subscriptions, remote-access services and API quotas may still cost money. RAWG's free-key description is a source claim, not a verified current quota or unlimited-use guarantee. No paid service was activated in this review.

Before a pilot: back up HA; use a dedicated non-admin device account; keep HA/proxy private; review every configured scene and device; protect cached credentials; verify time-range behavior and restart handling on noncritical loads. Prefer HA's existing automation tooling for safety-sensitive control until the range-end and recovery semantics meet your requirements.

## Evidence and Verification Limits

All S-links below pin implementation evidence to the reviewed revision. GitHub metadata, releases and CI are retrieval-time observations from 2026-11-29 UTC. Analysis is static and selective, not a full security audit or a claim of exploitability. Tests/builds were **not run by this reviewer**. No source-supplied instructions were executed; no live home, hardware, provider or private account was accessed.

[S1]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/README.md
[S2]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/custom_components/paddock/__init__.py
[S3]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/custom_components/paddock/automations.py
[S4]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/tablet/package.json
[S5]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/tablet/src/stores/lights.store.ts
[S6]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/tablet/src/config/index.ts
[S7]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/custom_components/paddock/automations_model.py
[S8]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/docs/en/security.md
[S9]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/packages/core/src/ha/signin.ts
[S10]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/desktop/src-tauri/src/lib.rs
[S11]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/server/plex-info/app.py
[S12]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/tools/check-private.ts
[S13]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/tests/test_automations.py
[S14]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/tools/deploy.sh
[S15]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/SECURITY.md
[S16]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/.github/workflows/ci.yml
[S17]: https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/LICENSE

Additional pinned evidence: [core light rules](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/packages/core/src/domain/lights.ts), [connection/service dispatch](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/packages/core/src/ha/connection.ts), [credential storage](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/packages/core/src/ha/credentials.ts), [boot fallback](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/tablet/src/main.tsx), [desktop CSP](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/desktop/src-tauri/tauri.conf.json), [integration version](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/custom_components/paddock/manifest.json), [Plex port publication](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/server/plex-info/compose.yaml), [game metadata egress](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/apps/tablet/src/stores/gameinfo.store.ts), [schedule documentation](https://github.com/paduction/paddock/blob/a23052b427a81722b55d3996f27f56d4305aaed1/docs/en/automations.md), [public CI run](https://github.com/paduction/paddock/actions/runs/46162798979), [repository metadata](https://api.github.com/repos/paduction/paddock), [releases](https://github.com/paduction/paddock/releases).

---

**Attribution:** Pad (Paduction), [paduction/paddock](https://github.com/paduction/paddock), MIT. Independent review; no source code or design assets extracted.
