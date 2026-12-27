# OpenFactory (AgentlyLabs/OpenFactory)

**Repo:** [AgentlyLabs/OpenFactory](https://github.com/AgentlyLabs/OpenFactory) · [Interactive field guide](openfactory.html) (download and open locally)<br>
**License:** [MIT](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/LICENSE), © 2026 Agently. Retain the copyright and permission notice in copies or substantial portions.<br>
**Reviewed:** 2026-12-27 UTC · **Revision:** [v1.20.0](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/package.json), `adf5f0fdd0b43e636364569642f7188e2004d5cb`, committed the same day.<br>
**Verification:** Static trace of selected CLI, runner, terminal, account, setup, software factory and CI paths. Checked public text against Git blob IDs. No installation, upstream tests, provider sessions, live merges or media playback.<br>
**Stack:** Node.js 18+, ES modules, Git and external agent CLIs. No runtime dependencies declared in the package manifest.<br>
**What it is:** A local terminal for coding agents, a file format for assigning work and a runner that passes a task between sessions.

## Verdict

⚠️ **Interesting for supervised handoffs. Keep merge authority outside the runner.** A reviewer who reports a bug and a reviewer who quietly fixes it produce different outcomes. That distinction is worth trying. Neither a valid handoff nor a clean file comparison proves the software works.

## What it is

For a maintainer switching between coding assistants, the useful unit is the task: a branch, working files and enough history to pick up after interruption. The [CLI](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/cli.mjs#L264-L295) can run a single role or follow a committed workflow. The [terminal](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/good-to-know.md#L136-L155) adds accounts, chat and an approval screen. This is local process orchestration, not a hosted service with an HTTP authentication or CORS boundary.

The [version 1 standard](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/STANDARD.md) describes nine project-readiness checks. Its plain files are inspectable and adaptable. I found a project-maintained specification, not evidence of independent governance or cross-vendor certification. [Agently Rooms](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/agently.md) is a separate offering: the document lists a free tier and a paid Pro tier with cloud compute. Neither cloud execution nor those commercial terms follow from the repository’s MIT license.

## Architecture and key features

| Layer | What happens | What to verify yourself |
|---|---|---|
| Setup | The [base writer](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/base.mjs#L100-L120) creates files exclusively and can partially succeed. [Agent instructions](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/steps/setup.md#L45-L53) ask it to preserve and extend existing rules. | Creation protection is code; careful merging by a later agent is advice. Review the diff, especially CI and who can ship. |
| Task | [Start](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L239-L252) branches from HEAD into a linked worktree. Uncommitted local edits stay behind. | One task shares a worktree across steps. The feature page’s finer per-part branching is an instruction, not something each step automatically creates. |
| Routing | [Follow](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/flow.mjs#L143-L156) reloads history and picks one worker at a time. The [parser](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/flow.mjs#L77-L98) accepts a question or a declared next destination. | It validates the route, not the truth of the condition printed beside it. |
| Review | [Step](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L311-L339) checks termination, output and Git state. A standalone reviewer gives a ready/not-ready verdict; a workflow reviewer chooses a route. | A [fresh session](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/run.md#L60-L65) may use the same account. It can see prior handovers. Use an independent reviewer for consequential changes. |

### Follow one failed export

The stock [feature page](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/factories/software/workflows/feature.md) starts with agreement by a lead. The automatic portion starts at Build, then Try. Suppose a notes exporter passes a one-word example but splits “Milk, bread” into two columns.

- **Finding:** Review ends with `Next: build`. A new builder gets the worktree and the finding. After three successful departures from Build without intervening human input, another return pauses before a fourth attempt. This is a per-step guard, not a total cost ceiling.
- **Reviewer edits the file instead:** A changed or unavailable [Git comparison](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L135-L151) invalidates the review even with a valid final line. The runner stops without reverting. Inspect the edit; ordinary resume retries the failed step in that folder. Missing routing text likewise fails rather than selecting a default.
- **Question:** An explicit `Ask:` pauses. An answer is recorded and routes back to that step. An extension requiring consent can block dispatch; ordinary decision prose relies on the worker asking. A person can also [name a valid step or end](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/flow.mjs#L46-L75), not just the previous worker’s permitted exits. Treat this as operator control, not a mandatory approval chain.
- **Clean report:** `Next: merge` reaches a lead-owned step and stops. The [check instructions](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/factories/software/extensions/check.md) require green CI, but this transition does not query CI. Require a check on the exact proposed commit, including a regression fixture for the comma.

### Who actually merges?

The [setup path](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/steps/setup.md#L128-L136) proposes that the agent merge after checks and review, subject to project rules. The [workflow runner](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/run.md#L22-L32) stops for the lead, who can itself be an agent. The [screen](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/good-to-know.md#L138-L142) can ask an agent to perform the step after user confirmation. A runner stop therefore does not guarantee a human is the final approver in every deployment.

## Operating boundaries

- **Containment:** The [worker prompt](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/flow.mjs#L77-L86) forbids pushes and going live. A worktree separates edits, not process permissions, network access, Git objects or project hooks. Use a trusted disposable project, a minimal environment and a worker without publication rights. [Timeout and cancellation](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L279-L298) signal the process group on Unix or the child on Windows in this path. Detached work and external effects can outlive cancellation. Check them before resuming.
- **Accounts:** The [account guide](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/good-to-know.md#L144-L156) describes CLI-managed sign-in, discovery of existing profiles and filtering of shell keys for added accounts. That is not general secret isolation: [session filtering](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L153) and worker environment overrides are not a clean environment. A discovered sign-in can remain active after removal. Do not put credentials in tasks or worker definitions.
- **Handoffs:** [Run prompts](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L261-L267) include earlier handovers. [Chat switching](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/chats.mjs#L175-L213) can send prior conversation text into another account’s session rather than moving the session itself. Approve the receiving provider for the data first. [Run records](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/run.md#L89-L106) include output, logs and the worktree; recognized-key filtering of handovers does not sanitize raw logs. Plan separate cleanup for records, branch and worktree. Provider-side retention was not checked.
- **Limits:** Account choice is manual. [Exhaustion estimates](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/good-to-know.md#L185-L194) depend on local readings and can be absent with sparse samples. They are neither billing guarantees nor permission to pool accounts. Check each plan’s terms before assigning work.

## Evidence and comparison

[CI](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/.github/workflows/test.yml) specifies Node 18 and 22, tests and the project audit on Linux and Windows, plus macOS for PRs. [Weekly upkeep](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/.github/workflows/upkeep.yml) can open an issue. These workflows are not evidence of live provider compatibility or a passing run of a downstream project. The [authors’ small trials](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/README.md#L269-L270) report more checking without better correctness for Claude Code and a skipped review for Codex. Those setup trials did not validate PRs, CI or merges. [Other integrations](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/docs/good-to-know.md#L151-L152) rely largely on documentation; OpenCode had a stand-in model.

At review time GitHub showed 345 stars, 31 forks, zero open items, a same-day push and a matching [tag](https://github.com/AgentlyLabs/OpenFactory/tags) but no [GitHub Releases](https://github.com/AgentlyLabs/OpenFactory/releases). Those are activity signals, not assurance.

If the only problem is parallel edits, plain Git worktrees and a reviewed PR avoid the extra account and history store. If the problem is deciding when software can ship, keep required CI and branch protections; see [the software factories comparison](five-software-factories.md) for where acceptance belongs. Choose OpenFactory when restarting work across assistants is itself the expensive part.

**First experiment:** Walk the CSV example through the field guide. Before trying real agents, decide who owns the Merge step and which independent test would block a broken export. If neither has a clear answer, stop at Review.

**Attribution:** AgentlyLabs/OpenFactory, MIT. Analysis and illustrative CSV scenario are independent.
