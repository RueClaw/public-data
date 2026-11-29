# NAIghbors (Krxtopher/naighbors)

**Repo:** https://github.com/Krxtopher/naighbors
**License:** MIT; retain copyright and permission notices. Bundled Bangers font: SIL OFL 1.1. Generated-media and provider rights need separate consideration.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** `7672216afe3490d7143cd53bd86f4f43c2910fd7`, main; root application, setup/relay, frontend, apartment manifests, generation tooling, adapter tests and documentation. Source commit and last public push: 2026-11-28.
**Verification:** Static inspection only; no source execution, installation, test execution, running-server probes, agent integration, paid generation or model downloads.
**Stack:** Node.js 18+ built-ins, vanilla HTML/CSS/JavaScript, SSE, MP4/Web Audio/Canvas; optional Python media-generation tools.
**What it is:** A local ambient dashboard that turns Claude Code and Kiro sessions into animated apartment residents. It observes activity; it is not an agent runner, approval authority, task scheduler or durable audit system.

---

## Verdict

⚠️ **Interesting — charming ambient awareness, not trustworthy operational telemetry.** The dependency-free monitor and manifest-driven animation graph are unusually approachable. Keep it on a trusted single-user machine: loopback alone does not authenticate event senders, input handling has concrete crash paths, and inferred states are not evidence that work succeeded. Optional media generation adds a distinct cloud/privacy/billing boundary with useful but non-transactional safeguards.

## What It Is

A hook relay posts agent events to a local Node server. The server normalizes Kiro events, maintains per-session state and broadcasts snapshots to a browser, where characters work, idle, ask for attention or leave. Six apartment themes ship ready-made, so ordinary monitoring needs neither an API key nor image/video generation. Soundscapes, parallax scenery, birds, a minimap and app-focus clicks make it a peripheral display rather than a log console. [1][2][3]

The meaningful distinction is between **observed events and inferred meaning**. A permission event is useful evidence of attention needed; a question mark near the end of a reply is only a heuristic. A tool silent for 60 seconds may trigger attention; a turn quiet for 300 seconds is treated as finished. Those guesses can misclassify slow commands, interrupted turns and rhetorical questions. Dismissing a callout changes the visualization, not the agent's actual permission or task state. [2][4]

## Stack

| Layer | Tech |
|-------|------|
| Relay and setup | Node built-ins; stdin JSON → loopback fetch; settings backup and hook merge |
| Backend | Node HTTP, filesystem reads, in-memory Map, SSE; no declared npm dependencies |
| Frontend | One 2,892-line HTML file; vanilla JS, dual-video crossfades, Web Audio and Canvas |
| Content | Six rooms in building.json; manifest-described states, poses and MP4 transitions |
| Optional generation | Python standard-library HTTP adapters for fal and OpenAI; environment-held API keys |
| Optional clip work | imageio-ffmpeg, NumPy and Pillow in clip_tools.py; separate from monitor runtime |
| Persistence | Volatile sessions/events; browser sound preferences; generation jobs.jsonl and output files |

The zero-dependency claim fits the monitor, not every optional content-authoring utility. There is no package version, dependency list or test script in package.json; it is marked private. [1][5][6]

## Key Features

### Small telemetry adapter, bounded relay delay

The relay forwards the hook payload, tagging Kiro and optionally the macOS application bundle ID. It suppresses output, uses an 800 ms fetch timeout and a 1,500 ms hard-stop timer, and exits zero. This supports fail-soft integration but does not substantiate the README's absolute “never slows down” claim: each hook still launches Node and can wait for the timeout. It does not retry or durably queue dropped events. [7]

### Animation as a graph, not a pile of special cases

Manifest clips encode source and destination poses; breadth-first search finds a transition route. Two video elements preload/crossfade the next clip while tracking the latest desired state. This decouples telemetry interpretation from authored animation and is the strongest reusable design idea. Rooms are loaded into blob URLs in advance; no memory/CPU or many-session performance benchmark was run. [3]

### Compatibility with real integration gaps

Kiro normalization handles event spelling and session ID namespacing. The server reads session titles and log tails to discover unanswered interactions; Claude transcript tails supply titles and final assistant text. This makes the visual layer useful beyond a toy event simulator, but couples correctness to external log formats and bounded tail windows. [8]

## Architecture


agent hook → hook.js → POST /hook → normalize/apply → memory snapshot → SSE /events → browser state-to-animation graph

Separately: approved content-authoring workflow → Python limits/job log → provider adapter → paid API → local generated assets.

Server snapshots include complete session objects and the last 50 events; the ordinary event log cap is 200, although the housekeeping reaper appends without applying that cap. Each SSE connection receives a full current snapshot immediately, then periodic broadcasts and keepalive comments. The frontend relies on EventSource reconnect behavior; it does not install an explicit disconnected/stale indicator in connect(). An interrupted connection can therefore leave an apparently live last-known scene until reconnection. [4][9]

No database, replay cursor or session checkpoint exists. Restarting discards monitoring history; new prompt/tool events recreate active sessions, but SessionStart alone does not. Quiet existing sessions are not reconstructed by an initial inventory scan. Browser sound/volume preferences survive via localStorage; they are not task persistence. [4][9]

## Security, Authority and Privacy

### Good defaults, limited trust boundary

The server binds explicitly to loopback. Static file paths are resolved and checked against the allowed asset directory and extension, and application bundle IDs have a restricted character set. Session text displayed in banners uses textContent rather than inserting raw event text as HTML. These are good baseline choices. Asset manifests remain trusted local content, not a safe upload interface. [9][10]

However, no authentication, Host allowlist, Origin/CSRF check or content-type enforcement is implemented for /hook, /dismiss or /focus-app. There is no permissive CORS response header either, but CORS is not authentication and absence of it does not prevent every cross-origin write. Local processes can inject observations, dismiss attention and request application launches. Browser-origin and DNS-rebinding reachability depends on browser/network protections and was not probed. Do not expose this server through a tunnel or reverse proxy. Add a per-install token, origin/host validation and a narrow event schema before treating it as more than trusted-local software. [9]

### Concrete input-validation failure paths

handleHook catches JSON parsing/normalization errors but calls apply outside that catch. JSON null reaches apply and dereferences evt.hook_event_name; malformed field types can also escape expected string handling. In the /assets route, decodeURIComponent is unguarded, unlike serveClip. A malformed percent escape throws in the request callback. These are statically identified uncaught-exception/process-termination paths, not executed exploit demonstrations. Hook bodies are size-capped, but there are no session-count, SSE-client or rate limits. [4][9]

### Local does not mean content-free

Raw hook input can carry prompts and tool arguments; shortened prompt/command/question details and working directories are retained in state/log snapshots. Kiro session-file paths also become session properties. Claude transcript_path comes directly from incoming events and is opened without a permitted-root check; output is limited to recognized title/message records, so this is not proof of arbitrary file-content exfiltration, but it grants the server's file-read authority to unauthenticated event input. Any process able to read the local endpoints can obtain their snapshots. Truncation is not secret redaction. [4][8][9]

The ordinary monitor has no observed external telemetry path in the inspected code. “Nothing is sent anywhere else” must be scoped to that path: content generation sends prompts and optional frame/image data to providers. The adapters read keys from environment variables and avoid sending the fal key with public CDN downloads. Provider-returned URLs are trusted by the fal adapter; no host allowlist is applied before authenticated polling. Do not give this display process more filesystem access or secrets than needed. [7][11]

### Installation is a persistent authority change

setup.js previews by default, merges its own Claude hook entries while keeping unrelated hooks, and backs up existing settings before writing. Kiro uses a dedicated hook file. Writes are direct rather than atomic; backup retention/restore is manual. Hook ownership matching embeds the checkout's absolute path, so moving the checkout before removal can leave stale registrations. The installed hook is future executable code: updating this checkout changes what later agent events execute. Review updates, not just first installation. [12]

## Cost, Persistence and Recovery

Using the bundled apartments incurs no generation-service charge. Custom content does. The shipped limits are three takes per clip, sixteen video jobs per apartment and six seed images. They are **job-count caps, not a dollar budget**. The fal adapter's embedded estimate is $0.05/second for 480P; ten minimum five-second clips would be $2.50 before retries or images, rather than a guaranteed “about $2” complete apartment. Provider model IDs, compatibility and quoted prices are repository claims, not independently validated service facts. [6][11][13]

The separate guard hook checks command substrings for direct paid API use and key printing. It is only configured for the project's Claude Bash/PowerShell tool hook; it is neither a sandbox nor a universal Kiro/account spending policy. A cooperative agent workflow asks for approval, but the generation CLI itself does not require an interactive confirmation. Use provider-side spending limits as the hard boundary. [13]

Generation logging has useful recovery design: submission IDs and later statuses merge in jobs.jsonl; failed downloads can resume an existing fal job rather than generate again; public result downloads retry up to three times. But submission happens **before** logging, leaving an acceptance/receipt-loss window. Count-check → submit → append is not locked, so parallel invocations can exceed caps. Files and logs are not transactionally committed or fsynced; malformed/truncated JSONL aborts reading. Moving/clearing a directory changes accounting. [14]

The OpenAI adapter intentionally uses a local ID and background thread for a synchronous request. It cannot cancel or resume the provider result; interruption may still be billed and lose the image. fal polling can continue indefinitely on transient errors, with no overall deadline. Cancellation is best effort and cannot prove no charge. These are acceptable prototype tradeoffs only if the user knows not to blindly resubmit uncertain work. [11][14]

## Maturity, Tests and Evidence

Anonymous GitHub API access confirmed a public repository. At retrieval on 2026-11-29 UTC: **0 stars, 0 forks, 0 open issues**, last push 2026-11-28T23:40:26Z; releases and tags endpoints returned empty arrays. These are a point-in-time activity snapshot, not a quality score. The reviewed commit is the exact SHA above; a shallow checkout cannot establish full development history. [15]

Three tracked offline test scripts cover fal lifecycle/download recovery, OpenAI request/failure behavior and image-template fallback. They replace HTTP with fakes or use dry-run paths. No tracked GitHub Actions workflow or core monitor automated test suite was found; the monitor's documented verification uses a simulator, /state and visual inspection. Tests being present is not a passing result: **none were run for this review**. No evidence here establishes real provider compatibility, billing accuracy, platform integration reliability, accessibility, visual smoothness or resource usage. [16]

License evidence is explicit MIT copyright to Kris Schultz, with a separate SIL OFL notice for Bangers. Preserve both when redistributing relevant components. The repository describes generated artwork and originality guidance, but a project license is not independent verification of every generated asset's provenance or provider output terms. No source or media was extracted into this review. [17]

## Comparison

| Aspect | NAIghbors | Native Claude Code/Kiro UI | Beacon |
|--------|-----------|--------------------------|--------|
| Main purpose | Ambient multi-session attention display | Direct task interaction and actual approvals | Cross-harness telemetry and trace inspection |
| State truth | Events plus timing/question heuristics | Actual runtime conversation and permission UI | Recorded telemetry, subject to adapter coverage |
| History | Volatile monitor snapshots | Runtime-owned session history | Persistent event-log approach |
| Operational footprint | Small Node server; substantial bundled media | Already part of the coding workflow | Broader collection/retention/forwarding decisions |
| Best fit | Pleasant peripheral awareness | Authoritative place to respond/check results | Auditing and investigation |

Use the native agent UI if the need is simply reliable permission handling. For durable cross-runtime evidence, investigate [Beacon](https://github.com/Asymptote-Labs/agent-beacon), not this animation layer. The [existing public Beacon review](agent-beacon.md) is dated 2026-09-27; its comparison is historical context, not a fresh verification of Beacon's current release. NAIghbors is compelling specifically when ambience matters more than forensic completeness.

## Self-Hosting Notes

This is local hosting, not a team service. Use a currently supported Node release satisfying the declared 18+ minimum, a stable checkout path and the existing bundled media; no npm install is needed for the declared monitor package. Preview and back up hook changes, retain loopback binding, and restart existing agent sessions after integration. Keep browser/agent/server port settings aligned. Remove hooks using the original path before moving or deleting the checkout. [1][12]

Before broader use: validate all request shapes, catch malformed URLs, authenticate writes, minimize/redact snapshots, constrain transcript reads and add a visible disconnected state. Add monitor state-machine and hostile-input tests plus CI. For custom media, separately authorize outbound data and spending, run jobs serially, preserve job logs and reconcile uncertain charges before retrying. Do not interpret “done” or a disappearing resident as verified task completion.

## Evidence and Provenance

All implementation citations pin the reviewed SHA; repository metadata is mutable and dated above.

[1]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/README.md
[2]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/docs/how-it-works.md
[3]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/index.html#L827-L985
[4]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/server.js#L291-L451
[5]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/package.json
[6]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/clip_tools.py
[7]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/hook.js
[8]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/server.js#L87-L289
[9]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/server.js#L454-L599
[10]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/index.html#L1090-L1143
[11]: https://github.com/Krxtopher/naighbors/tree/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/providers
[12]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/setup.js
[13]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/guard_video_api.py
[14]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/gen_core.py#L51-L256
[15]: https://api.github.com/repos/Krxtopher/naighbors
[16]: https://github.com/Krxtopher/naighbors/tree/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/providers/tests
[17]: https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/LICENSE

Additional pinned evidence: [job limits](https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/tools/clip_limits.json), [apartment workflow](https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/docs/apartments.md), [guard wiring](https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/.claude/settings.json), [font terms](https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/assets/fonts/Bangers-OFL.txt), [manual monitor checks](https://github.com/Krxtopher/naighbors/blob/7672216afe3490d7143cd53bd86f4f43c2910fd7/agent-docs/testing.md). Metadata: [releases](https://api.github.com/repos/Krxtopher/naighbors/releases), [tags](https://api.github.com/repos/Krxtopher/naighbors/tags).

---

**Attribution:** Krxtopher/naighbors by Kris Schultz; MIT, with bundled Bangers under SIL OFL 1.1. Independent static review; source claims and untested operational behavior are qualified above.
