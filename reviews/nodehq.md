# NodeHQ (tylerscott-scott/nodehq)

**Repo:** [Tyler Scott’s NodeHQ](https://github.com/tylerscott-scott/nodehq)\
**License:** [MIT](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/LICENSE) — include the copyright and permission notices with copies or substantial portions.\
**Reviewed:** 2026-12-29 UTC\
**Revision:** [aaa2c7fbaec0d3fff8c15c71c48183e4841cc491](https://github.com/tylerscott-scott/nodehq/commit/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491), committed 2026-12-29 UTC. Scope: root docs, package and launchers, selected dashboard routes, services, browser code, Compose, tests and CI.\
**Verification:** Static inspection of public source and GitHub metadata. No upstream installation, builds, tests, demo visits, device or service access. Not a security audit or deployment validation.\
**Stack:** Python 3.11+, FastAPI, Uvicorn, HTTPX, WebSockets, Pillow, SQLite and browser JavaScript.\
**What it is:** A self-hosted, phone-friendly Tailscale dashboard combining peer status with a shared workspace, local model statistics and optional control of the machine running NodeHQ.

## Verdict

⚠️ **Interesting for a personal tailnet; keep a shared status board separate.** A single operator can check a connection, inspect a model and move a file without changing apps. Someone who only needs to see which peers are online has little reason to share clipboard history or interact with a host terminal. Decide who can use the most powerful enabled action before inviting viewers.

## What it is

NodeHQ puts direct and relayed connections alongside local tools. A peer card identifies a device; it does not establish a management session. The [platform notes](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#prerequisites) describe full hosting on macOS, partial Linux hosting including files and tmux, and Windows peer monitoring. Adding the web app to a phone’s home screen does not install a monitoring agent on each peer.

The distinction matters for a slow laptop: a path via relay tells you something about connectivity, not whether its CPU is saturated. Even the Windows-labelled telemetry endpoint [samples the NodeHQ machine](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#host-and-model-telemetry). Optional psutil adds host readings. Treat missing measurements as unknown, not zero.

## Architecture and stack

| Layer | Responsibility |
| --- | --- |
| [Package](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/pyproject.toml) | Setuptools entry point and bundled static UI. Runtime dependencies use minimum versions, not an exact environment. Record resolved versions for repeatable deployments. |
| [Application](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/main.py) | FastAPI connects browser requests and terminal WebSockets to services. Startup selects storage and schedules cleanup; a clipboard sweep runs every minute. |
| [Browser](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/static/app.js#L1996) | The active view determines periodic screen, model and topology requests. A browser refresh interval is not a collection guarantee. |
| [Live state](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#configuration) | SQLite token data, JSON clipboard history, a dedicated shared directory and JSON-lines audit events have different lifetimes. |

### Three modes that look similar

- **Local preview:** simulated devices, sandbox terminal and temporary file changes. A clip can be sent in memory, but the [demo contract tests](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/tests/test_clipboard_sync.py#L151-L170) expect pin, edit and delete requests to be refused. Mutable does not mean equivalent to live.
- **Hosted demo:** simulated, read-only data. The root [app.py](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/app.py) selects this mode; [main.py](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/main.py) imports it. Neither is the documented live launcher. In demo configuration, a platform port can also [select hosted mode](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/config.py#L158).
- **Live:** the [package launcher](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/__main__.py) starts the configured application. Here the file share and clipboard persist, and optional controls can affect the host.

## Key features and limits

### Which computer receives the action?

On desktop, [Copy SSH](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/static/app.js#L1535-L1550) puts command text on the browser device’s clipboard, not in the shared clip history. It does not connect. The default live terminal offers a limited set of host checks. With tmux installed, explicitly configured and an allowed login, the [terminal service](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/terminal.py#L239-L276) sends input to a pane on the **dashboard host**. Selecting a laptop card does not redirect that input to the laptop.

Optional macOS snapshots need Screen Recording permission; pointer input also needs Accessibility. Get the host user’s consent for both. The [screen UI](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/static/app.js#L1973-L1998) can request frames every three seconds while Screen is active and Auto is on. Leaving that tab stops that periodic trigger, not the [configured capability](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/screen.py). Agree when to stop, close out host sessions, disable unused controls and review OS permissions afterward.

### A five-minute clip that survives the afternoon

Suppose someone sends “blue folder” as Sensitive at noon. The [default timer](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/clipboard.py#L159-L175) is five minutes. Without a pin, a read at 12:06 removes the expired entry. Pin at 12:02 and unpin at 12:04 instead: [both transitions clear the deadline](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/clipboard.py#L179-L210). At 12:06 the clip is still revealable at the front of history if nothing else was sent. The [reload test](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/tests/test_clipboard_sync.py#L104-L127) explicitly expects no timer after unpinning.

Up to five recent items and 50 pins are distinct limits. **Sensitive masks a preview, not access.** Dashboard users can reveal the content; [live storage](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#clipboard-and-pinned-snippets) is plain text in `state/clipboard.json` beside the database directory’s other state. Use disposable text, delete deliberately and remember that expiry does not recall copies or backups.

### Model activity, not a billing ledger

The [UI timer](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/static/app.js#L2002-L2005) requests Local AI every 2.5 seconds on Connections or Local AI when the feature is visible. The [model service](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/local_ai.py#L356-L389) reads available llama.cpp counters. The [SQLite store](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/token_store.py#L90-L124) separates prompt and generation baselines by source and mode, skips overlapping stale reads and counts a lower reading as a reset. Live baselines can survive a restart with the same database.

For example, successive generated totals of 100, 130 and 8 within the window contribute 0, 30 and 8. Work between the last observation and a reset can be lost; a gap longer than 24 hours starts a fresh baseline. The [rolling sum](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/token_store.py#L162-L183) filters by event time, not a promise of physical deletion. The [speed test](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/nodehq/services/local_ai.py#L797-L807) books Ollama benchmark results separately but relies on cumulative counters for llama.cpp to avoid double counting. A probe runs real generation; its result is not a record of all Ollama usage.

## Self-hosting notes

- Follow the [documented launchers](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#L47): installed `nodehq` or `python -m nodehq` from the configuration directory, not raw Uvicorn. Live use assumes working Tailscale on host and clients, host CLI access, MagicDNS, HTTPS and Serve over loopback. Use explicit allowed logins. The [deployment notes](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#deploy-on-your-tailnet) distinguish browser identity and origin checks from optional header-based API credentials. Keep configuration private.
- [Compose](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/docker-compose.yml) binds the published port to host loopback and persists the data volume. The [Docker notes](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#docker) still assume access to host Tailscale and Serve on the host. Do not assume container access to native host tools or macOS controls. The Compose comment calls the two-flag preview read-only; the README and demo tests distinguish it from hosted mode.
- Choose a dedicated [file root](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/README.md#shared-files), separate from state, configuration, audit logs and backups. Allow capacity for staging as well as finished files. The documented 256 MiB per-file and 1 GiB staging limits constrain concurrent uploads. Define backup exclusions, restore tests, log rotation and deletion schedules separately for files, clips, counters and activity records.

## Maturity and comparison

At review time [GitHub metadata](https://api.github.com/repos/tylerscott-scott/nodehq) showed 64 stars, 9 forks, 15 open items (issues and pull requests combined) and a December 29 UTC push. The latest [v1.1.0 release](https://github.com/tylerscott-scott/nodehq/releases/tag/v1.1.0) was published December 28 at [86fdf31](https://github.com/tylerscott-scott/nodehq/commit/86fdf31d293014cf7cbf48b5cc1bfdcfc23b0eee), not the reviewed commit. The package still reports 1.1.0.

[CI](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/.github/workflows/ci.yml) defines Ubuntu and macOS jobs on Python 3.11 and 3.12, installed-wheel smoke checks, a Linux browser/tmux lane and a macOS Swift companion check. [Counter tests](https://github.com/tylerscott-scott/nodehq/blob/aaa2c7fbaec0d3fff8c15c71c48183e4841cc491/tests/test_token_store.py) cover resets, gaps and benchmark accounting. These are useful specifications, not verified passing results or Windows host coverage.

For inventory alone, start with the [Tailscale](https://github.com/tailscale/tailscale) admin UI. For historical machine metrics, consider Prometheus with [node_exporter](https://github.com/prometheus/node_exporter) on supported hosts; for ongoing folder replication, consider [Syncthing](https://github.com/syncthing/syncthing). Those projects showed recent public activity at review time. Separate tools mean more setup but let a monitoring audience stay separate from file and shell operators. NodeHQ makes the most sense when those operators are the same person.

**Attribution:** Tyler Scott, tylerscott-scott/nodehq, MIT. [Standalone field guide source](nodehq.html).
