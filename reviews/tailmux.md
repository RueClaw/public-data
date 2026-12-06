# Tailmux (GrowlyX/tailmux)

**Repo:** https://github.com/GrowlyX/tailmux
**License:** BSD-3-Clause; retain copyright, conditions and disclaimer; no endorsement rights.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** ee9c95971b239b6fb0bce3c715aef7be0a047542 (v1.9.5); daemon, routing, local API, TUN, updater, desktop bridge, documentation and CI.
**Verification:** Static source review only. No installation, builds, source execution, accounts, paid calls or live network-service probes. Public GitHub metadata and published CI results inspected anonymously.
**Stack:** Go 1.27.4, Tailscale tsnet v1.106.3, WireGuard/gVisor; Swift macOS UI; Svelte 5 / Tauri 2 desktop UI.
**What it is:** A multi-tailnet Tailscale client and local network multiplexer—not tmux, a terminal multiplexer, or a remote-shell session service.

---

## Verdict

⚠️ **Interesting — useful multi-tailnet routing, but not a security isolation boundary.** Tailmux solves a genuine one-client/one-tailnet constraint with explicit routing, collision handling and substantial recovery tests. Consider a controlled single-user pilot; do not expose its unauthenticated proxy/control ports or mistake routing pins for fail-closed tenant isolation. Root-level network changes, inbound service exposure and automatic updates deserve deliberate approval before deployment.

## What It Is

One process hosts a separate userspace Tailscale node for every configured tailnet, including custom Headscale control URLs. SOCKS5/HTTP clients use a common router; optional privileged TUN integration makes routes and split DNS available to normal applications. Each tailnet sees a new device, not a reuse of the official client's current login. The README's simultaneous-tailnet claim is supported by the per-tailnet tsnet construction and shared router. Performance and real-world coexistence were not measured. [README](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/README.md), [tailnet implementation](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/tailnet.go).

Despite the name, there is no terminal workspace/session persistence product here. SSH is an application carried through the proxy or TUN; its server still performs authentication and authorizes shell execution. Shell survival/reconnect requires SSH/application tooling such as tmux separately. [Proxy documentation](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/proxy.md).

## Stack

| Layer | Technology / role |
|---|---|
| Daemon and CLI | Go; Bubble Tea/Huh setup UI; embedded Tailscale CLI |
| Tailnet transport | tsnet nodes, WireGuard and userspace network stack |
| Routing | Names, subnet prefixes, pins, split DNS and exit-node selection |
| Host integration | OS-specific TUN, route and resolver changes |
| Desktop | Swift macOS app; Svelte/TypeScript with Rust/Tauri bridge for Linux/Windows |
| State | JSON configuration, per-tailnet tsnet state directories, persisted fake-IP mapping; no application database |

Evidence: [Go manifest](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/go.mod), [desktop manifest](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/desktop/package.json), [Rust manifest](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/desktop/src-tauri/Cargo.toml).

## Key Features

### Name-aware routing and collision management

Pins take precedence; explicit tailnet suffixes, MagicDNS and split-DNS ownership precede bare-name fallbacks. IP selection uses longest-prefix match, online availability and configuration order. TUN allocates fake addresses for ambiguous names so identical real IPs can remain distinguishable. This is useful operational engineering, not a guarantee that every arbitrary IP identifies the intended tenant. A pin to a stopped tailnet falls back to normal routing; another active tailnet can win a contested subnet. Prefer explicit names and test failure cases before sending sensitive traffic. [Routing specification](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/routing.md), [router](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/router.go), [fake-IP mapping](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/tun/fakeip.go).

### Proxy and TUN modes have different authority

Proxy mode can run without root and only affects applications using it. TUN mode changes machine-level routes/DNS and requires elevated privileges. The local control API can change settings, manage tailnets, restart/update the daemon and forward requests into each node's Tailscale LocalAPI. This is a broad administrative surface, not merely a status dashboard. [HTTP routes](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/http.go), [LocalAPI bridge](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/localapi.go), [TUN system](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/tun/system.go).

### Recovery is real state management, not durable TCP sessions

Per-tailnet state identifiers keep authentication associated with a tailnet across renaming; configuration validation rejects shared state directories. Configuration saves use a temporary file and rename, requesting mode 0600 and retaining ownership. Fake-IP mappings persist so cached DNS answers can continue to map correctly after restart; malformed or mismatched state is ignored. These mechanisms do not promise crash-durable fsync semantics or restore established TCP/SSH connections.

The TUN system recreates a failed device and reconciles routes/resolver state; regression tests cover stale device handles, repair serialization and route restoration. The updater deliberately shuts down and re-executes. Expect application reconnects across daemon replacement, not uninterrupted sessions. [Config](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/config.go), [state management](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/manage.go), [fake-IP persistence](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/tun/fakeip.go), [lifecycle tests](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/tun/system_lifecycle_test.go), [updates](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/updates.md).

## Architecture

Application → local SOCKS5/HTTP or OS TUN → destination router → selected tsnet node → tailnet peer/subnet; unclaimed traffic can instead use direct networking or the selected exit node. Tailnet snapshots drive a refreshed routing view. Desktop clients call the same HTTP API rather than maintaining a second networking implementation. The Rust bridge disables system proxy use, and the Tauri app has a restrictive baseline CSP; its API URL remains configurable, not hard-enforced to loopback. [Mux](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/mux.go), [desktop API](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/desktop/src-tauri/src/api.rs), [Tauri configuration](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/desktop/src-tauri/tauri.conf.json).

### Network and authentication boundaries

- **Loopback is the primary local boundary.** Defaults are 127.0.0.1:1055 and :1056. SOCKS5 explicitly uses no authentication, and HTTP proxying has no per-user authentication. The mutation guard accepts any nonempty X-Tailmux header; it is a browser cross-origin friction mechanism, not a credential or OS-user authorization check. No authenticated principal, peer-UID check or Host/Origin allowlist appears in that guard. Ordinary cross-origin custom-header fetches are constrained by browser CORS, but that is not proof against every browser/rebinding scenario. Any local process able to reach the ports can use the proxy and issue administrative requests. This is unsuitable as-is for mutually untrusted local users. [Defaults](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/config.go), [SOCKS](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/socks.go), [guard](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/manage.go), [HTTP handler](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/http.go).
- **Inbound access exists by default.** Unless shields_up is enabled, tsnet registers a fallback TCP handler forwarding authorized incoming tailnet connections to the same port on the machine's LAN addresses. Loopback-only services stay private unless explicitly shared through serve. LAN-bound services become reachable according to tailnet ACLs, and see the local LAN source rather than the originating peer address. Set shields_up for outbound-only employer/client tailnets; do not assume joining is egress-only. [Inbound implementation](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/inbound.go), [registration](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/tailnet.go), [serve configuration](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/setup.md).
- **Pins are availability policy, not strict isolation.** Direct networking defaults on, and stopped-tailnet pins can fall back. Conversely, the selected exit-node path returns an error when the exit tailnet is unavailable rather than intentionally falling back to direct. These are different policies. The documentation's broad “nothing leaks” claim needs platform qualification: it documents LAN bypass, macOS LAN-resolver DNS exposure and Windows IPv6 not entering its IPv4-only TUN. No packet captures or failure-injection tests were run here. [Dial path](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/mux.go), [exit-node limits](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/exit-nodes.md).

### Credentials, privacy and execution authority

Auth keys may be literal JSON values or env: references; node state is sensitive login material, not harmless cache. The config API hides literal keys while preserving environment variable references. Read-only status/config/log endpoints are not authenticated: topology, paths, diagnostics and login URLs can be visible to local callers; tailnet watch explicitly logs login URLs. Protect logs and state backups, and do not bind the API to a shared network. These are source-level observations, not an exploited credential leak. [Configuration view and logs](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/manage.go), [tailnet watch](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/tailnet.go).

A single process is not complete per-tailnet isolation: the code explicitly documents process-wide no-logs mode, where one control server disabling log uploads can stop another tailnet that requires audit logging. This is an unusually candid compatibility limit and a reason to separate incompatible trust/policy domains. Control-plane and release-check contacts also mean “self-hosted” does not mean offline or zero metadata disclosure. [No-logs interaction](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/nologs.go).

Automatic checking/installing defaults on. Binary updates validate SHA-256 against checksums downloaded from the same GitHub release, then replace the executable; the inspected updater does not independently verify a publisher signature. This catches mismatched downloads, not a compromised release publisher. Homebrew updates invoke the package manager as its owner; supported Linux package/source installations notify rather than self-replace. A privileged daemon's updater is privileged code-distribution authority. Prefer a reviewed package-manager update policy where change control matters. [Updater](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/update/update.go), [update manager](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/update/manager.go), [update policy](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/updates.md).

## Maturity and Verification

Anonymous GitHub metadata on 2026-12-06 showed 302 stars, 11 forks, zero open issues, and last push 2026-12-04T19:03:10Z. Latest release v1.9.5 was published 2026-12-04T19:16:28Z and matches the reviewed checkout tag. These are activity snapshots, not proof of security or support capacity. [Repository metadata](https://api.github.com/repos/GrowlyX/tailmux), [release](https://github.com/GrowlyX/tailmux/releases/tag/v1.9.5).

The tree contains 31 Go test files. CI declares lint/vulnerability checks, Linux race tests, cross-platform tests, real privileged TUN cleanup checks, service install/uninstall, desktop API tests/screenshots, distro package checks and Homebrew validation. The public [CI run for this SHA](https://github.com/GrowlyX/tailmux/actions/runs/47404041965) reported completed/success; that is observed upstream evidence, not a locally reproduced pass. Tests were inspected, not executed. No dependency audit, binary provenance verification, exhaustive platform audit, performance benchmark or live authentication/network test was performed. [Workflow](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/.github/workflows/ci.yml), [in-process E2E](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/internal/mux/e2e_test.go).

Only the latest release is supported under the published security policy, which provides private vulnerability reporting and response targets. Those targets are maintainer commitments, not independently established response history. [Security policy](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/SECURITY.md).

## Comparison

| Option | Better fit | Tradeoff |
|---|---|---|
| Tailmux | Concurrent tailnets with one application-facing routing layer | Shared process, broad local control surface and route/DNS complexity |
| Official Tailscale client | One active tailnet with a smaller integration surface | Does not provide this simultaneous multi-tailnet routing model |
| Separate VMs/network namespaces and clients | Stronger separation of incompatible tenants/policies | More resource cost and explicit application/network placement |
| SSH ProxyJump plus tmux | Remote-shell access and persistent terminal work | Not a general multi-tailnet network client; complementary, not a replacement |

These are architectural comparisons, not head-to-head benchmarks. Tailmux's own [README](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/README.md) states the official-client constraint; [Tailscale documentation](https://tailscale.com/kb) and [tmux](https://github.com/tmux/tmux) are alternative starting points.

## Self-Hosting Notes

Start with an isolated single-user proxy-mode evaluation, keep all listeners on loopback, minimize tailnet ACL grants and enable shields_up on outbound-only tailnets. Audit host services before allowing inbound forwarding. Review overlapping routes, disabled-tailnet behavior, exit-node DNS/IPv6 limits and update settings before enabling root TUN integration. Do not treat direct:false or pins as a complete host firewall. Validate sleep/wake, process crash and resolver cleanup on each target OS before relying on it.

There is no Tailmux software license fee or required model/API spend shown in the reviewed project. Actual cost includes host resources, maintenance, any applicable Tailscale plan, self-hosted Headscale operations and an optional paid Mullvad add-on. No current vendor prices were verified. BSD-3-Clause allows modification and redistribution with notices/disclaimer retained and no implied endorsement; dependencies retain their own terms. [License](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/LICENSE), [installation](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/install.md), [exit-node options](https://github.com/GrowlyX/tailmux/blob/ee9c95971b239b6fb0bce3c715aef7be0a047542/docs/exit-nodes.md).

---

**Attribution:** GrowlyX/tailmux; copyright (c) 2026 Subham K.; BSD-3-Clause. Independent analysis; no upstream code extracted.
