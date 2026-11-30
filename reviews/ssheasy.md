# SSHeasy (hullarb/ssheasy)

**Repo:** https://github.com/hullarb/ssheasy
**License:** MIT, copyright 2025 Bela Hullar; preserve notices. Bundled components and Go-derived code have additional notice obligations.
**Reviewed:** 2026-11-30 (UTC)
**Revision:** `7aebf5d24afed7b25ddf880887f14dd6fc6a76d5`, master; full first-party Go client/proxy, HTML/service worker, deployment/manifests, tests and sampled bundled assets.
**Verification:** Static source review only. No source builds/tests, installations, SSH sessions, accounts or hosted-service probes.
**Stack:** Go/WebAssembly, x/crypto/ssh, pkg/sftp, xterm.js, AngularJS file manager, WebSocket relay, nginx, Docker Compose.
**What it is:** A browser-resident SSH/SFTP client with optional web-over-SSH forwarding, not a conventional server-side terminal gateway or an SSH server.

---

## Verdict

📚 **Study the browser-side SSH design; do not expose the supplied stack as a production gateway.** Keeping SSH cryptography in the browser is useful, and WebAuthn signing is an interesting integration. But unauthenticated relay reachability, URL credential leakage, insufficient host trust persistence, unsafe shell construction and tunneled-origin boundaries need substantial work before sensitive use. These are static findings, not claims of compromise or a completed exploit assessment.

## What It Is

SSHeasy sends an SSH byte stream over a WebSocket-to-TCP relay because normal browser pages cannot open arbitrary TCP sockets. The browser runs Go SSH and SFTP code compiled to Wasm; xterm renders terminal output and a forked Angular file manager calls exposed Wasm functions. The relay ordinarily sees destination/traffic metadata and encrypted SSH traffic, rather than terminating SSH itself. The README identifies an online service, but its current behavior and deployment equivalence were not tested. [E1][E2]

Users get a shell, remote file operations, connection history and an experimental web tunnel through their SSH connection. This is primarily a small self-hostable client/demo, not a multi-user identity-aware bastion: SSH target authentication is separate from authorization to use the relay, and the latter is absent in the reviewed handler. [E2][E3]

## Stack

| Layer | Tech |
|-------|------|
| SSH/SFTP client | Go Wasm; x/crypto v0.26.0; pkg/sftp v1.13.5 |
| Browser bridge | hullarb/dom pinned 2022 pseudo-version; syscall/js |
| Terminal/UI | Bundled xterm 5.5.0 and addons; AngularJS 1.6.7 file manager; CDN jQuery/Bootstrap/Popper |
| Relay | Go; x/net WebSocket; gorilla/mux; Prometheus counters |
| Persistence | Browser localStorage metadata; connection log bind mount; no application database |
| Deployment | Multi-stage Go/nginx images; Compose monitoring and test SSH services |

Manifests pin versions but are not a vulnerability audit. The proxy declares Go 1.15 while the web module declares Go 1.27/toolchain 1.27.3; container builders use 1.27.3. The web manifest has a large indirect graph including etcd-related modules; this does not prove all those packages ship in Wasm. [E7][E8]

## Key Features

### Browser-side SSH and SFTP

Passwords and parsed private keys feed the browser SSH library, with passphrase-protected key parsing supported. A remote PTY/shell and SFTP client share the authenticated SSH connection. SFTP includes upload/download, editing, deletion, rename and permission changes; these carry the full permissions of the remote account. The proxy-bypass option still requires a WebSocket endpoint, not a direct native TCP connection. [E2][E4]

### WebAuthn SSH signing

The client asks a browser authenticator to sign SSH challenge data using the OpenSSH WebAuthn security-key format. localStorage contains credential IDs, public coordinates and relying-party hostname—not an exported authenticator private key. Server authorization remains a public-key entry plus compatible SSH algorithm configuration; this is not login protection for the web application or relay. The documentation asks for OpenSSH 8.4+ and an explicit accepted-algorithm setting; interoperability and recovery were not tested. [E5]

### Browser web tunnel

A service worker forwards page fetches to the owning SSH tab, then Go performs HTTP requests over SSH TCP forwarding. This makes web interfaces reachable through the remote account, but is not equivalent to a general browser VPN, SOCKS proxy or durable tunnel service. It buffers response bodies and text-decodes outgoing request bodies, so large/binary workloads need particular testing. [E6]

## Architecture

Browser UI → Go/Wasm SSH → WebSocket /p → nginx → Go /ws relay → target TCP server. Inside the SSH connection: PTY, SFTP and forwarded TCP channels. Separately, an admin HTTP listener exposes metrics and configuration endpoints. [E2][E3][E8]

The two-module split is easy to follow. It also makes the web origin a high-trust component: code delivered by that origin handles credentials, remote file authority, terminal I/O and forwarding. Browser-side encryption does not remove trust in the operator serving the JavaScript/Wasm, nor in same-origin code or dependencies.

### Authentication, host keys and authority boundaries

- **Relay egress is not safely constrained.** The public WebSocket handshake returns success without application authentication or explicit Origin validation. The destination check rejects only three literal loopback spellings; it neither resolves-and-filters addresses nor blocks private/link-local ranges or restricts ports. Consequently callers can request TCP access from the relay's network position. Exploitability against any particular infrastructure was not tested. Use authenticated ingress plus an explicit egress allowlist/firewall, not this string blacklist. [E3]
- **Host-key checking is interactive, not persistent pinning.** Normal UI calls request a displayed MD5 fingerprint and wait for acceptance. No known-hosts store or changed-key comparison was found; verify independently every time. A callable bypass flag also exists, though inspected normal UI paths pass false. This is not a finding that all connections automatically accept host keys. [E2]
- **Command construction crosses file/host-data boundaries.** The file-manager copy function concatenates unquoted paths into a remote shell command; remote name resolution similarly interpolates a hostname into a shell command. Metacharacters/whitespace can change command meaning. The user already has SSH authority, but file names and tunneled URLs should not implicitly acquire that authority. Replace shell copy with safe file operations and quote/validate unavoidable remote command arguments. No payload was executed. [E4][E6]
- **HTML sinks handle untrusted text.** Connection status interpolates user/host strings and reaches jQuery .html(); error/reconnect messages also use .html(). This is an injection surface in the credential-bearing origin, requiring text-only rendering and browser regression tests; no XSS proof-of-concept was run. [E2][E9]
- **The web tunnel weakens separation.** HTTP responses are presented under the SSHeasy origin via a service worker without a separate isolation origin; arbitrary active tunneled content can share origin storage/authority. Its Go HTTP transport explicitly disables TLS certificate verification. SSH protects the browser-to-SSH-server leg, not HTTPS authenticity from that server onward. Do not use it for untrusted sites or treat its HTTPS URLs as verified end-to-end HTTPS. [E6]

### Privacy and credential handling

The normal connection-history object saves user, host, port, proxy preference and WebAuthn selection, not passwords/private keys. Secrets remain in input fields for reconnect; there is no demonstrated secure memory erasure. More importantly, the documented /connect route accepts password and private-key query parameters. Those become URL/history data, and the supplied nginx access format logs the request (including its query). This defeats a blanket claim that credentials never reach the web server, even though SSH authentication normally occurs inside Wasm. Do not use secret-bearing connection URLs. [E1][E9][E8]

The relay logs request headers, source/destination information, timestamps and transferred-byte counts; audit logs are created with mode 0600. Header logging may capture other credentials introduced by an external authentication proxy. CDN-loaded assets create third-party requests; the inspected Bootstrap/jQuery/Popper tags have integrity attributes, which helps integrity but does not eliminate availability, privacy or origin-delivery trust. No external analytics were identified in the inspected first-party entry page; this was not an exhaustive bundled-code audit. [E3][E9]

### Persistence, recovery and robustness

Connection/WebAuthn metadata persists in origin localStorage; clearing storage or changing origin can break saved credential selection. No export/import or recovery ceremony for WebAuthn metadata was found. Terminal history can be manually exported as a local download. Reconnect creates a new SSH session; no server-side session resumption, command replay safety or transfer checkpointing is established. A terminal multiplexer on the target would be a separate operational choice. [E2][E5][E9]

The service worker's client mappings are in memory, with a visible `vent.replacesClientId` typo in a replacement-client branch and no durable reconstruction. Proxy blacklists/rate configuration are also in memory. The Compose log bind mount persists audit data, but no log rotation or comprehensive state backup procedure is supplied. [E3][E6][E8]

Static code-quality concerns include writing the source-rate map while holding only an RLock, returning from a blocked-target check without releasing its RLock, and admin routes containing a duplicate blacklist GET and a tab-prefixed source-blacklist POST while the target setter is not registered. These undermine concurrent safety and operator recovery; race/deadlock behavior was not exercised. The audit-log disable flag also checks the flag pointer rather than an empty value, so the advertised empty-string disable path appears to attempt opening an empty filename. [E3]

## Comparison

| Aspect | SSHeasy | Native OpenSSH | Apache Guacamole / WebSSH |
|--------|---------|----------------|--------------------------|
| SSH endpoint | Browser Wasm | Local native client | Server-side gateway/client approach |
| Installation tradeoff | Browser plus TCP relay/server assets | Local SSH installation; no web relay required | Managed web gateway stack |
| Host trust | Manual fingerprint acceptance; no persisted pinning found | Established known_hosts workflow | Evaluate each gateway's trust policy |
| Operational fit | Architecture study or tightly restricted experiment | Preferred baseline for routine administration | Evaluate when centralized browser access is required |

[OpenSSH](https://www.openssh.com/), [Apache Guacamole](https://guacamole.apache.org/) and [huashengdun/webssh](https://github.com/huashengdun/webssh) are alternatives, not tested substitutes in this review. Guacamole adds broader remote-desktop/gateway concerns; WebSSH places SSH client execution on the server. Do not assume either has safe defaults without a separate review.

## Self-Hosting Notes

The README's Compose command is a development stack, not a production-hardening recipe. It builds Wasm and a relay, serves HTTP, publishes web 8080, admin 6666, Prometheus 9090, Grafana 3000 and test WebSocket forwarding 2222 without loopback-only binding. It additionally starts two test SSH containers. The proxy admin key has a fixed source default, config authorization compares a literal Basic-prefixed value, and metrics sits outside that auth middleware. The compose file supplies no key override or TLS termination. Never publish these defaults to an untrusted network. [E1][E3][E8]

Running the stack would pull/build several images, create containers/networks, write bind-mounted log/config data and establish restart policies. No host package manager, systemd or SSH configuration changes were performed for this review. The WebAuthn documentation separately proposes modifying the target server's authorized_keys and accepted algorithms; review that change with the target administrator. Image tags are not digest-pinned, some are floating, and the included Prometheus tag is old. Build reproducibility and image availability were not verified. [E5][E8]

Before any deployment: remove demo/monitoring port exposure; require authenticated ingress and strict origins; constrain relay egress; provision a unique admin secret and private management network; serve all assets over trusted HTTPS; remove URL credentials and HTML sinks; add persistent SHA-256 host-key pinning; isolate or disable the web tunnel; fix shell construction, concurrency and admin routing; update/audit dependencies; then test reconnect, key rejection, binary transfers and resource limits in an isolated environment. The forked file manager is bundled but README also documents a separate manual build/copy workflow, so asset provenance deserves attention. [E1][E7][E8]

## Maturity, License and Verification

Anonymous GitHub metadata on 2026-11-30 reported 425 stars, 94 forks and 3 open issues, with last push 2026-11-08T20:30:56Z. The reviewed commit is dated 2026-11-08 and titled “Merge pull request #33 from hullarb/go1.27”. The releases endpoint returned an empty list and git tag enumeration returned none. These are point-in-time observations, not quality guarantees. Open issues include UI layout, React conversion and Cloudflare Workers compatibility; issue reports are not independently reproduced results. [E10]

Only one first-party test file was found: a timing-based relay rate-limiter test. No tracked GitHub Actions workflow was found. There are no observed host-key, browser credential, SFTP, WebAuthn, egress or recovery regression suites. Tests and builds were not run because this review intentionally did not execute source or install dependencies. Neither CVE reachability nor browser/SSH interoperability has been audited. [E11]

The root MIT license permits reuse with its copyright/permission notice and warranty disclaimer. proxy/fileserver.go carries a Go Authors BSD-style provenance header, so do not assume the root MIT text replaces upstream notice requirements. Bundled xterm licenses and the AngularJS MIT header must also be respected; a complete third-party licensing/SBOM audit was not performed. No source code was extracted into this review library. [E12]

## Evidence and Provenance

All source links below are pinned to the reviewed SHA; metadata links are mutable and were checked on the review date. The canonical source was anonymously accessible and no prior same-source review was found in the public library/index.

- **E1:** [README](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/README.md#L7-L51).
- **E2:** [SSH authentication, host-key callback and transport](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/main.go#L32-L109), [fingerprint display and WebSocket transport](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/main.go#L220-L330).
- **E3:** [relay, logging and destination policy](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/main.go#L27-L329), [admin API](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/admin.go#L47-L154).
- **E4:** [file operations and unquoted copy command](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/browser.go#L147-L247), [remaining SFTP operations](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/browser.go#L249-L626).
- **E5:** [WebAuthn signer](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/webauth.go#L48-L103), [browser credential storage](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/index.html#L304-L396), [server requirements](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/webauthn.html).
- **E6:** [HTTP tunnel and TLS policy](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/proxy.go#L26-L208), [service-worker routing and recovery](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/sw.js#L1-L136).
- **E7:** [web manifest](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/go.mod), [proxy manifest](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/go.mod), [bundled npm lock](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/node_modules/.package-lock.json).
- **E8:** [Compose](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/docker-compose.yaml), [nginx request logging](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/nginx/nginx.conf#L10-L49), [web image build](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/nginx/Dockerfile), [relay image build](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/Dockerfile).
- **E9:** [assets, history and URL credentials](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/index.html#L7-L235), [HTML sinks and terminal export](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/index.html#L399-L469), [tunnel launch](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/index.html#L492-L582).
- **E10:** [repository metadata](https://api.github.com/repos/hullarb/ssheasy), [releases](https://api.github.com/repos/hullarb/ssheasy/releases), [open issues](https://github.com/hullarb/ssheasy/issues), [exact commit](https://github.com/hullarb/ssheasy/commit/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5).
- **E11:** [rate test](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/main_test.go), [tracked tree](https://github.com/hullarb/ssheasy/tree/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5).
- **E12:** [MIT license](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/LICENSE), [Go-derived file header](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/proxy/fileserver.go#L1-L3), [bundled xterm license](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/node_modules/@xterm/xterm/LICENSE), [AngularJS header](https://github.com/hullarb/ssheasy/blob/7aebf5d24afed7b25ddf880887f14dd6fc6a76d5/web/html/node_modules/angular/angular.min.js).

---

**Attribution:** Bela Hullar / hullarb/ssheasy, MIT with third-party notice obligations. Independent static analysis; no affiliation or hosted-service assurance.
