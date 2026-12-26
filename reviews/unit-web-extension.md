# Unit Web Extension (io-unit/web-extension)

**Repo:** [io-unit/web-extension](https://github.com/io-unit/web-extension) · [Interactive guide](unit-web-extension.html)

**License:** [MIT](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/LICENSE), copyright 2026 UNIT IO, Inc. Keep the copyright and permission notice with copies or substantial portions; check bundled dependencies separately.

**Reviewed:** 2026-12-26 UTC · [Revision](https://github.com/io-unit/web-extension/tree/dbd36fa63a240292abddb08ce2a5ac94282ea063) `dbd36fa63a240292abddb08ce2a5ac94282ea063` (2026-12-25), repository root: README, license, manifest, package and lock metadata, build configuration and src/.

**Verification:** Static review of public text files against the Git tree and Chrome documentation. No install, build, upstream tests, extension execution or dependency audit. Examples below are predictions, not browser observations.

**Stack:** TypeScript, Manifest V3, esbuild, @_unit/unit 1.0.160.

**What it is:** A visual editor for people building recurring browser automations. Each eligible document gets a Unit graph; the popup edits it remotely.

## Verdict

📚 **Study the live editor; keep it out of a daily browser profile for now.** Separating the editor from the running graph is elegant. It also means closing the popup does not stop playback. Before adoption, I would want explicit site enablement, a visible pause and reset, and evidence that edits survive failures and competing tabs.

## Which graph starts?

The [manifest](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/manifest.json) requests both host access and a static content script on `<all_urls>` at document idle. Browser restrictions and site grants still apply. [activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) is temporary access after invocation, not a click requirement for that independently declared script.

| Owner | What it does | What that means |
|---|---|---|
| [Content script](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/content.ts) | Adds a hidden root, requests the bundle, boots Unit and calls graph.play() after setup. Edits send a bundle specification. | The running instance belongs to this document, not to the popup. Startup requests playback without a separate run dialog; that does not mean every node fires. |
| [Service worker](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/background.ts#L19-L85) | Looks up and replaces a chrome.storage.local entry by the sender tab URL’s origin. Returns an empty object for a missing bundle. | Scheme, host and port select saved data. Neither path nor signed-in account selects a separate graph. Empty-bundle initialization depends on Unit. |
| [Popup](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/popup.ts) | Renders its own [UI graph](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/popup.json) and connects a remote client. The worker queries the active tab when forwarding commands. | Treat the editor as a remote control, not a permanent binding to a particular document. |

**Worked failure:** Two shop tabs load the same saved graph. One edits a title counter; the other saves a different version from its older copy. The worker writes full bundles without a revision check or merge, and does not wait for write completion before returning. The next page can receive only the last stored version. A successful edit in the UI is not proof of durable storage. Separate origin keys organize one extension store; they are not independent permission boundaries.

## What crosses the boundary?

- **Graph trust.** The content script reconstructs saved specifications using Unit. The [execution branch](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/background.ts#L87-L132) can run requested code in the page’s MAIN world and return a serialized result. This is distinct from ordinary graph playback. Treat any externally supplied bundle as executable automation; review its actions and destinations before reuse. I could not establish an import approval flow or signed provenance from the wrapper.
- **Messaging.** Popup commands, graph responses and save requests cross extension contexts. The worker uses browser sender information for tab and origin selection. That routing is not a per-action consent policy. The popup logs incoming messages; avoid sensitive graph values even during debugging. No separate account login or credential vault is apparent here.
- **Data movement.** The [README](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/README.md) advertises clipboard, downloads and network features. Permissions include clipboardRead, clipboardWrite, downloads, webRequest, declarativeNetRequest, scripting, userScripts, storage and activeTab. The wrapper does not demonstrate automatic clipboard collection, file saves or rule installation. Its internal Unit request handler is not evidence of an external upload. The [popup connection policy](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/src/popup.html#L15-L16) lists schemes, not actual destinations. Node behavior, browser restrictions, CORS outcomes and external retention remain unverified.
- **Recovery and deletion.** Chrome [discards worker globals](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle) on shutdown. A fresh document can request the saved bundle again, but the popup port is in memory and I found no explicit reconnect or replay. No timed expiry or per-origin erase handler appears in the worker. [Local data](https://developer.chrome.com/docs/extensions/reference/api/storage) survives cache clearing and is cleared on uninstall. That cannot recall files, clipboard copies or data already sent elsewhere.

## Compatibility and provenance

The [build scripts](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/package.json) target Chrome 114 syntax. Chrome documents [userScripts](https://developer.chrome.com/docs/extensions/reference/api/userScripts) from 120, **execute() from 135**, Developer mode for 135–137 and the extension-specific Allow User Scripts toggle from 138. Checking the namespace alone does not establish method availability. No minimum Chrome version is declared. Other browsers and actual first-run behavior were not tested.

The [lockfile](https://github.com/io-unit/web-extension/blob/dbd36fa63a240292abddb08ce2a5ac94282ea063/package-lock.json) pins the runtime to 1.0.160. Its integrity value matches [npm version metadata](https://registry.npmjs.org/@_unit%2funit/1.0.160), which lists MIT and samuelmtimbo/unit but no gitHead. This checks metadata agreement, not tarball contents or correspondence to a source commit.

The [tree](https://github.com/io-unit/web-extension/tree/dbd36fa63a240292abddb08ce2a5ac94282ea063) contains no test suite or CI workflows. Package scripts bundle three entry points; there is no test command or advertised watch script. Manifest 1.0 and package 1.0.0 are not release evidence. At review, [GitHub metadata](https://api.github.com/repos/io-unit/web-extension) showed a December 25 push, zero stars, forks and open issues/PRs, and [no published releases](https://github.com/io-unit/web-extension/releases). These counts say little about reliability.

## When to choose something else

For an occasional DOM transformation, [Chrome DevTools Snippets](https://developer.chrome.com/docs/devtools/javascript/snippets) give explicit manual execution without an always-present extension. For an extension that should touch only the page a user chooses, prefer an activeTab design. Unit’s distinctive payoff is editing a live visual graph and reusing it across visits. The documented route is an unpacked local build, not a server deployment. If evaluating later, start with a disposable profile, synthetic pages and self-authored graphs; verify stop, save and recovery before considering broader access.

**Attribution:** [io-unit/web-extension](https://github.com/io-unit/web-extension), UNIT IO, Inc · MIT.
