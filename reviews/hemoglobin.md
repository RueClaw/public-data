# Hemoglobin (G-man3207/Hemoglobin)

**Repo:** [G-man3207/Hemoglobin](https://github.com/G-man3207/Hemoglobin)

**Reviewed:** 2026-12-27 UTC · [commit 2dc971fe0df879a1ce6220e5293ef1a716e384d8](https://github.com/G-man3207/Hemoglobin/commit/2dc971fe0df879a1ce6220e5293ef1a716e384d8), dated December 27 · latest release observed [v0.4.5](https://github.com/G-man3207/Hemoglobin/releases/tag/v0.4.5)

**License:** [GNU GPL v3](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/LICENSE) per the [project declaration](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L204-L208). For redistribution plan for notices, corresponding source for binaries and GPL terms for covered derivatives. Keep separate Unicode and hyphenation notices.

**Stack:** Blood 0.0.24, native window backends, custom web engine, CLI/MCP and WebDriver.

**Scope:** Static reading of selected browser, agent, driver, profile, updater, benchmark and CI text at this revision. No installation, execution, compatibility suite, benchmark rerun or isolation audit.

## Verdict

⚠️ **Interesting for supervised QA with disposable profiles.** Hemoglobin makes it unusually easy to inspect what an agent is doing without moving the page to another browser. The same convenience can turn “check my holds” into permission to change them. Keep production accounts out of the first trial, and keep a target-browser suite for release decisions.

## What actually changes when a tab is shared?

The [entry point](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/main.blood) dispatches different process roles from one executable. The [manifest](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/package.blood) combines the engine with native desktop code, HTTP and Brotli. The design puts document execution behind a [page message interface](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/engine/page/protocol.blood), with network, profile, origin and CORS decisions assigned to the browser. The [architecture notes](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L169-L188) describe separate cross-site frames and shared same-site frames. This is the intended division of work, not proof of containment.

| Where the agent works | Which login? | What ends or changes access? |
|---|---|---|
| Existing human tab | The member already signed in there, after approval for this tab and site. | End sharing or close the tab. A different unapproved site requires another decision. |
| Private tabs behind the window | A temporary jar for the agent session. Show and Put behind move the same state, not a copy of the human profile. | Named CLI session: quit or 30 idle minutes. MCP: client ends. Unused jars are reclaimed after remaining users and departing pages are done. |
| New background tab as user | The member’s site session. A named CLI agent requests it; approval precedes loading. No direct cookie or saved-login command there. | Consent attaches to this agent, tab and site, not a second tab. Close it to end the loan. Keeping a shown tab yourself clears its grants. |

See the [agent guide](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/docs/agents.md#L33-L37), [membership checks](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/joins.blood#L39-L81), [handoff](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/behind.blood#L458-L482) and [cleanup](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/behind.blood#L535-L548). A shown private tab can acquire a login if someone signs in there. Input masking in reports does not make page fields unreadable to an agent script.

**Who can reuse approval?** The [session transport](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/session.blood#L54-L63) uses a user-local socket or Windows pipe. The [front-tab warning](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L42-L44) explicitly includes other programs running as that OS user. Behind the window, [unnamed clients are connection-bound, named clients self-identify](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/behind.blood#L17-L19). A session name separates cooperative tasks; it does not authenticate an application.

**End is not undo.** Suppose an agent sends “cancel hold” just before the user takes back the tab. The [handoff code](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/behind.blood#L470-L482) refuses the outstanding step; [tests](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/joins_tests.blood#L76-L95) also exercise ignoring a late answer after navigation. Neither establishes rollback of a request already dispatched. Check the library record before repeating an action.

## What survives?

- The [normal profile](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/profile.blood) can retain cookies, local storage, form data and history. The [window documentation](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L93) describes a 256 MB response cache and private-window exceptions for downloads and bookmarks. A private window and a background agent session are different modes.
- [Saved logins](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/logins.blood#L1-L3) live in a sealed profile file. Unlike the README shorthand, the source describes a fallback key beside it when there is no desktop keyring, and system protection on Windows. Check deployment assumptions before saving anything.
- [Tab messages](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/tab.blood#L49) are held in memory; [site changes in lent tabs](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/joins.blood#L243-L250) clear logs and traces. This says nothing about retention by an MCP client that already received output.

## Compatibility and operation

[Playwright and Puppeteer](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/docs/agents.md#L44-L67) launch through their Firefox-style WebDriver BiDi path; [driver sessions](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/driver/front.blood) also serve WebDriver clients. That is not a promise of Chromium CDP compatibility. A Playwright assertion using request postData or Puppeteer metrics needs another path. Use Chromium for CDP instrumentation. The [listed gaps](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L183-L193) include CPU WebGL, other browsers’ extensions and WebRTC audio/video.

[Release requirements](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L15-L27): Linux glibc 2.34+, arm64 or AVX2 x86-64; Apple silicon macOS 15+; Windows 10/11 AVX2 x86-64. The author describes the Mac and Windows interfaces as new. Source builds pin [Blood](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/workspace.blood), with [additional platform tools](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L195-L202). The [installer](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/install.sh) follows latest, so pin an artifact for comparisons. The [updater](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/newer.blood) checks periodically, offers replacement and attempts to resume tabs with the profile; Linux stages and checks a new executable before rename. Do not assume unsaved forms or running agent commands survive restart.

[GitHub CI reported success](https://github.com/G-man3207/Hemoglobin/actions/runs/52153438660) at this 2dc971fe0df879a1ce6220e5293ef1a716e384d8. The [main workflow](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/.github/workflows/ci.yml) checks and tests on Ubuntu x64 and Arm; [agent tests](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/agent/behind_tests.blood) cover ownership, expiry and handoff. That is better evidence for intended lifecycle than for cross-platform web compatibility.

## Read the workloads separately

All figures below are the project’s, not measurements from this review.

- **Browser cost.** The [0.4.1 vs Chrome 158 comparison](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/README.md#L58-L71) reports the middle of three sequential headless runs: 30 vs 481 MB on disk, 38 vs 337 MB with one page, but Speedometer 3.1 scores of 15.1 vs 23.8. The [Linux harness](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/bench/browsers.mjs) sums proportional process memory and samples peak use during a documentation crawl. In a separate 12-news-tab comparison with Chrome 159, Hemoglobin’s 2.6 GB becomes 7.5 GB with ads, versus Chrome’s 4.6 GB. Match content policy before sizing machines.
- **First snapshots.** The [December 26 report](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/bench/README.md#L34-L82) compares build b2775df6 with Playwright MCP 0.0.88 and Chrome 159.0.8154.112. Its headline 77,336 vs 190,582 tokens excludes three truncated answers. Across all 20 admitted pages it reports 116,075 vs 437,867 and 90% vs 100% coverage of distinct visible words, down from 94% for Hemoglobin on the subset. Wait policies differ. Word overlap cannot tell you whether the missing text was the due date.
- **Whole tasks.** [Nine agents per side](https://github.com/G-man3207/Hemoglobin/blob/2dc971fe0df879a1ce6220e5293ef1a716e384d8/bench/README.md#L8-L32), three apps, ten planted bugs each, build 7281a97a against the same MCP/Chrome baseline. The reported 88 vs 89 of 90 are repeated opportunities, not 90 unique bugs. Mean time fell from 27.8 to 17.8 minutes while text read rose from 118k to 177k tokens. Blinded judging helps, but a late scoring clarification, different wait behavior and near-perfect scores limit conclusions.

**First trial:** Use a synthetic library fixture. Compare a fresh private tab, a shown private tab and an approved test-member tab. Expect only the last to inherit the member’s holds. Compare the exact status text against your usual browser before trusting the compact answer.
