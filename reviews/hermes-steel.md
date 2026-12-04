# Hermes Steel (marcho78/hermes-steel)

**Repo:** https://github.com/marcho78/hermes-steel
**License:** MIT; retain copyright and permission notices when reusing substantial code. Dependencies and the separately supplied Steel browser have their own terms.
**Reviewed:** 2026-12-04 (UTC)
**Revision:** `674303623793716e51f64145e3b7e25067ab074c` (main); repository-wide static review with emphasis on gateway, Quadlet topology, Hermes providers, control backend, settings and tests. Plugin and gateway manifests say 1.1.0; the anonymous releases API returned no releases.
**Verification:** Static only. No installation, source execution, tests, containers, accounts, paid calls or live proxy/IP probes. Public GitHub metadata and source were retrieved anonymously.
**Stack:** Python 3.10+, Node.js / proxy-chain 2.5.9, rootless Podman / systemd Quadlet, Steel browser, Hermes FastAPI and React plugin interfaces.
**What it is:** An independent Hermes Agent integration that sends selected web tools through a locally hosted Steel browser and an upstream proxy gateway—not the Steel browser project itself, a general VPN, or a whole-agent sandbox.

---

## Verdict

⚠️ **Interesting — credible browser-egress isolation, not agent-wide privacy.** The internal-network topology and mandatory upstream selection are substantive controls, and the documentation unusually clearly describes bypasses. Evaluate for a trusted single-user Linux Hermes installation, but do not rely on it for hostile-agent containment, tenant isolation or guaranteed anonymity. Mutable browser images, host-runtime coupling and recovery edge cases need independent validation before sensitive use.

## What It Is

Hermes web search and extraction load pages through Steel; browser sessions attach over CDP. A Node gateway chooses configured HTTP/SOCKS upstreams, maintains sticky or per-connection identities, retries failed tunnels and exposes a small control API. A Python CLI and Hermes desktop page manage services, proxies, provider profiles and Hermes routing settings. The README explicitly disclaims affiliation with Steel and Nous Research. [README](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/README.md)

The intended user already operates Hermes and has a proxy provider. This is integration and routing machinery, not a proxy subscription. An upstream proxy need not actually be residential: the gateway accepts configured endpoints; checking that an exit differs from the local address is not proof of residential provenance or anonymity.

## Stack

| Layer | Tech |
|---|---|
| Browser | Unmodified Steel image; Chromium/CDP and scrape/session APIs |
| Egress | Node 22 Alpine image, proxy-chain 2.5.9, custom selection/retry logic |
| Host integration | Python CLI and providers; shell installer; systemd user services |
| UI | Hermes desktop JavaScript/React page; FastAPI backend delegating to CLI |
| State | Local env files, proxy files and JSON records; no database |
| Authentication | Hermes-owned dashboard login; unauthenticated loopback browser/proxy ports |

Evidence: [gateway/package.json](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/package.json), [gateway/Containerfile](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/Containerfile), [hermes/plugins/steel/plugin.yaml](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/plugin.yaml), [hermes/plugins/steel/dashboard/plugin_api.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/dashboard/plugin_api.py).

## Key Features

### Real topology enforcement, within a narrow boundary

The browser Quadlet joins only `steel-int`, whose network sets `Internal=true`. Only the gateway joins the egress network as well. The gateway's `prepareRequest` rejects missing upstreams with 503 and returns an upstream URL rather than a direct route; its HTTP CONNECT retry path likewise contacts the configured upstream. Gateway hardening includes dropped capabilities, no-new-privileges, a read-only root filesystem and a read-only config mount. These are implementational controls, not just a skill telling the agent to behave. Actual Podman networking, IPv6/DNS behavior and runtime escape resistance were not tested. [quadlet/steel-int.network](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/quadlet/steel-int.network), [quadlet/steel-browser.container](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/quadlet/steel-browser.container), [quadlet/steel-proxy.container](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/quadlet/steel-proxy.container), [gateway selection](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/gateway.mjs#L818-L840).

### Terminal proxying is advisory; browser selection still matters

Terminal support supplies proxy environment variables, not a network namespace or firewall for host commands. A program can ignore them, clear them or use an unsupported transport. The terminal hook even sources the generated local shell file: that file and the plugin execute with the host user's authority. There is no new command-approval or action-authorization boundary here. [hermes/plugins/steel/terminal_env.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/terminal_env.py).

The default browser provider deliberately returns a short-lived failed Steel session rather than raising an exception that could trigger local fallback; explicitly enabling `STEEL_FALLBACK_TO_LOCAL` relaxes that behavior. This mitigation requires a loaded provider. The README warns that disabled/broken plugins, private-URL local browsing, real-browser profiles, manual browser attachments and other Hermes tools can bypass it. Model calls, messaging, arbitrary Python and local DNS lookups are not comprehensively routed. Those host-Hermes behaviors are documented upstream claims, not independently verified against a Hermes checkout here. [provider fallback](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/browser_provider.py#L185-L230), [limits](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/README.md#what-still-leaves-from-your-own-address).

### Useful operational control, not multiple isolated browsers

Sticky sessions, rotation, per-search alternative exits, provider profiles and error explanations are practical features. Extraction returns completed pages before Hermes's overall deadline rather than losing the entire batch. Search relies on DuckDuckGo/Yahoo page layouts and challenge detection; it is not a stable search API or a guarantee of access to blocked sites. [hermes/plugins/steel/web_provider.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/web_provider.py), [hermes/plugins/steel/serp.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/serp.py), [lib/steelctl/providers.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/lib/steelctl/providers.py).

## Architecture

`Hermes web/browser provider → Steel API/CDP → gateway → configured proxy → destination` is the data path. `Hermes page → FastAPI router → steelctl → config files/systemd/Hermes settings` is the control path. UI requests use structured models and validated names; CLI execution uses an argument list without a shell, and proxy lines travel over stdin. The router relies on the surrounding Hermes login rather than defining its own authentication dependency; that host authentication was not audited. [hermes/plugins/steel/dashboard/plugin_api.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/dashboard/plugin_api.py).

The integration has substantial host authority: installation creates user services and installs/links plugins across profiles; enable/disable changes routing settings; control operations restart services and write credential-bearing configuration. The client can autostart services on connection failure. None of this should be confused with a read-only browser add-on. [install.sh](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/install.sh), [bin/steelctl](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/bin/steelctl), [hermes/plugins/steel/client.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/client.py).

### Security, credentials, privacy and cost

- **Local is not authenticated.** Browser/API/CDP and proxy/control ports publish on loopback. The gateway control handler rejects Origin-bearing requests and unexpected Host headers, requires a fixed custom header for POST, and limits proxy-validation body size. These are useful browser-origin defenses, not authentication against another local process. Do not expose/forward these ports or treat this as a multi-user service. [control handler](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/gateway.mjs#L1040-L1109).
- **Credentials are protected by permissions, not encryption.** Settings writes use mode 0600; provider directories use 0700; user names are masked and passwords omitted from normal control output. Saved provider profiles duplicate secrets on disk, and the gateway mounts the whole configuration directory read-only. A compromise of the host user or gateway can read those files. [lib/steelctl/settings.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/lib/steelctl/settings.py), [lib/steelctl/providers.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/lib/steelctl/providers.py), [quadlet/steel-proxy.container](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/quadlet/steel-proxy.container).
- **Proxy transport matters.** HTTP upstream CONNECT authentication uses Basic credentials; on a plain HTTP proxy hop those are not transport-encrypted even when the destination tunnel carries HTTPS. The parser supports HTTPS upstream URLs too. Proxy providers see the client connection and destination metadata; destination logins can still identify the user. [CONNECT transport](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/gateway.mjs#L686-L703).
- **Privacy is selective.** Request-host logging is off by default but can be enabled. The documented verification workflow contacts direct IP-check services, and proxy-side IP/geolocation services. Shared browser cookies span tasks and Hermes profiles; these are not separate trust domains. [README](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/README.md#other-limits-you-should-know), [hermes/plugins/steel/browser_provider.py](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/browser_provider.py).
- **No billing cap found in the reviewed routing/control paths.** Residential traffic commonly incurs bandwidth charges; full-page loads, retry attempts and terminal downloads consume that allowance. Media-blocking settings apply to browser-session behavior, not independently to every scrape. Hermes model costs remain separate. Local hosting removes neither bandwidth costs nor provider trust. [web provider](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/web_provider.py#L1-L31).

### Persistence and recovery

Single-file settings writes are thoughtfully implemented with a same-directory temporary file, fsync, chmod, rename and a best-effort directory fsync. Provider switching backs up touched files and rolls them back on caught failures. However, sequential per-file replacement is not a multi-file atomic transaction: abrupt termination/power loss can leave a mixed provider/config state, and rollback write errors are suppressed. Do not read the function's “atomically” wording as crash-transactional guarantees. [atomic writer](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/lib/steelctl/settings.py#L339-L365), [provider switching](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/lib/steelctl/providers.py#L382-L424).

Browser holders are recorded in JSON and dead processes pruned. A registry lock is attempted, but after timeout the code explicitly continues **without the lock**, writes a fixed temporary filename and replaces the state file. That is a concrete contention/recovery weakness: concurrent writers or releases may race; its runtime frequency was not measured. All users share one browser, and the last release can reset it. Restart and rotation can terminate sessions/connections rather than resume downloads or preserve exactly-once actions. [registry](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/hermes/plugins/steel/browser_provider.py#L89-L124), [gateway/gateway.mjs](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/gateway.mjs).

The installer preserves configuration and records unapplied service changes; uninstall first tries to restore Hermes routing before removing the plugin. These are useful operational safeguards, not a backup/restore system. [install.sh](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/install.sh), [bin/steelctl](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/bin/steelctl).

## Maturity, Tests and Supply Chain

At retrieval, anonymous GitHub metadata showed 0 stars, 0 forks and 0 open issues, with last push 2026-12-04T04:35:09Z. The reviewed commit is dated 2026-12-04T04:31:34Z. These are snapshots, not quality signals. [Repository metadata](https://api.github.com/repos/marcho78/hermes-steel), [releases](https://api.github.com/repos/marcho78/hermes-steel/releases).

There are Python suites for CLI/settings/providers/install/profile wiring and backend behavior, JavaScript gateway/tunnel/page suites, and a container-based mock-upstream end-to-end topology test. The runner explicitly reports skipped dependencies; a green command can therefore mean incomplete coverage. No tracked GitHub Actions workflow or dependency lockfile was found at this revision. Tests were inspected, **not run**, and no CI pass is asserted. [tests/run-all.sh](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/tests/run-all.sh), [tests/run-unit.sh](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/tests/run-unit.sh), [tests/e2e.sh](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/tests/e2e.sh), [CONTRIBUTING.md](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/CONTRIBUTING.md).

Reproducibility is weaker than the exact source pin suggests: Steel uses `:latest`, the Node base image is a mutable tag and the gateway image builds with `npm install` without a lockfile. The direct proxy-chain dependency is pinned, but the complete image/dependency graph is not. Hermes compatibility depends on evolving provider/session hooks; the README reports testing with 0.23.6, which this review did not reproduce. [quadlet/steel-browser.container](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/quadlet/steel-browser.container), [gateway/Containerfile](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/Containerfile), [gateway/package.json](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/gateway/package.json).

## Comparison

| Option | Best fit | Tradeoff |
|---|---|---|
| Hermes Steel | Hermes-specific local proxy/browser control and shared provider settings | Broad integration convenience; narrow enforced egress boundary and shared browser identity |
| [Steel browser directly](https://github.com/steel-dev/steel-browser) | Building an independent browser automation stack | Avoids Hermes coupling; operator must supply routing topology and control integration |
| [Playwright](https://github.com/microsoft/playwright) with explicit proxy configuration | Application-owned browser contexts and lifecycle | More implementation work; a browser proxy setting alone is not a network kill switch |
| OS/container network isolation around the entire agent | A requirement that all agent-originated traffic follow policy | Wider enforcement scope, but substantially more routing, credential and service integration work |

These are architectural alternatives, not benchmarked replacements. No alternative was installed or exercised.

## Self-Hosting Notes

Requires Linux, a systemd user session, rootless Podman 4.4+, Python 3.10+, curl, compatible Hermes and configured upstream proxies. Budget for the large Steel image and browser resources. Keep the four published ports loopback-only; use a dedicated trusted user, explicitly review all fallback paths and profile settings, pin images/digests, and validate the supplied isolation tests in a disposable environment before sensitive deployment. Back up credential-bearing settings securely; expect restarts and rotation to disrupt sessions. This review provides no installation or deployment verification.

---

**Attribution:** [marcho78/hermes-steel](https://github.com/marcho78/hermes-steel), MIT, copyright 2026 the hermes-steel authors. Independent analysis; no source code extracted. [License](https://github.com/marcho78/hermes-steel/blob/674303623793716e51f64145e3b7e25067ab074c/LICENSE).
