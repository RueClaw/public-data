<!-- Generated from ../editorial/parallel-coding-agents.json with scripts/knowledge.py topics --write -->
# Parallel coding agents

## Who checks the code that actually lands?

Decide whether you need branch management, a handoff between agents or a desktop view of remote work. A clean handoff, a worker report and a local merge all leave one question open. Did CI pass on the final commit?

**Edit two branches independently** → [Worktrunk](../../reviews/worktrunk.md) (2026-10-31). Give each branch a working directory. OpenFactory shares one directory between steps of a task, so those steps can see each other’s edits.

**Hand a task to a reviewer** → [OpenFactory](../../reviews/openfactory.md) (2026-12-27). The runner pauses when the reviewer changes the candidate. A Worktrunk merge can rewrite the candidate and needs its own acceptance check.

**Review workers across hosts** → [Orca](../../reviews/stablyai-orca.md) (2026-12-23). Use the desktop to follow attempts on local or remote hosts. A local branch comparison alone cannot tell you whether a disconnected worker is still running.

## Comparison and evidence

Dates refer to the reviewed revisions. Unknown means the review did not establish an answer.

| Decision | [Worktrunk](../../reviews/worktrunk.md) | [OpenFactory](../../reviews/openfactory.md) | [Orca](../../reviews/stablyai-orca.md) |
|---|---|---|---|
| **Workspace** | Each branch can have its own directory and index. Use linked worktrees for distinct branches in a trusted Git repository. **Limit** The worktrees still share refs, objects and the permissions of the invoking user. (source inspection) [§1](../../reviews/worktrunk.md#what-it-is) [§2](../../reviews/worktrunk.md#branch-first-worktree-lifecycle) [§3](../../reviews/worktrunk.md#parallel-working-copies-are-not-isolation) [Original](https://github.com/max-sixty/worktrunk/blob/2c04fb3704275aab69237db0bc322e33b3775b6a/src/commands/worktree/switch.rs) | The runner creates a linked worktree from HEAD and shares it across steps in the task. Commit any prerequisite changes before starting a new task. **Limit** Uncommitted changes stay in the starting checkout. Individual steps do not automatically get separate branches. (source inspection) [§1](../../reviews/openfactory.md#architecture-and-key-features) [Original](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L239-L252) | The desktop combines worktree management with agent sessions and diff review. Choose the execution host and inspect the worker’s report and changes before merging. **Limit** The host owns the running agents and their permissions. A worktree only separates edits. (source inspection) [§1](../../reviews/stablyai-orca.md#what-it-is) [§2](../../reviews/stablyai-orca.md#key-findings) [Original](https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/README.md) |
| **At handoff** | The default merge stages changes, squashes, rebases and advances the local target. Inspect the working tree and choose staging and history options before integration. **Limit** Ordinary untracked files can enter the commit. Success establishes neither remote publication nor passing CI. (source inspection) [§1](../../reviews/worktrunk.md#merge-is-an-opinionated-local-pipeline) [Original](https://github.com/max-sixty/worktrunk/blob/2c04fb3704275aab69237db0bc322e33b3775b6a/src/commands/merge.rs) | A changed or unavailable Git comparison invalidates the review and pauses the runner. Use the workflow review step and inspect the retained worktree before retrying. **Limit** A clean route to the lead still does not query CI. The runner leaves reviewer edits in place. (source inspection) [§1](../../reviews/openfactory.md#follow-one-failed-export) [§2](../../reviews/openfactory.md#who-actually-merges) [Original](https://github.com/AgentlyLabs/OpenFactory/blob/adf5f0fdd0b43e636364569642f7188e2004d5cb/src/run.mjs#L135-L151) | A dispatch records the worker session and process identity for a particular attempt. Inspect the active dispatch and check the host before retrying. **Limit** Losing the connection does not establish that the old worker stopped. A retry can duplicate work and cost. (source inspection) [§1](../../reviews/stablyai-orca.md#architecture) [§2](../../reviews/stablyai-orca.md#worked-failure-the-worker-vanishes-from-view) [Original](https://github.com/stablyai/orca/blob/480409e5a8e24fee30dedb6ceacf846728cbb1ad/src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-authority.ts) |
| **Platforms** | Linux, macOS and Windows appear in CI. [§1](../../reviews/worktrunk.md#maturity-tests-and-platform-constraints) | Unknown in this review | Unknown in this review |
| **Interfaces** | Command line and optional shell integration [§1](../../reviews/worktrunk.md#stack) [§2](../../reviews/worktrunk.md#maturity-tests-and-platform-constraints) | Terminal and task runner [§1](../../reviews/openfactory.md#what-it-is) | Desktop editor, terminals, structured chat and bots [§1](../../reviews/stablyai-orca.md#architecture) |
| **Dependencies** | Git 2.43 or later [§1](../../reviews/worktrunk.md#stack) | Node.js 18+, Git and external agent CLIs [§1](../../reviews/openfactory.md) | Electron desktop and a running Orca runtime for orchestration [§1](../../reviews/stablyai-orca.md#worked-failure-the-worker-vanishes-from-view) [§2](../../reviews/stablyai-orca.md#architecture) |
| **Hosting** | Local developer machine [§1](../../reviews/worktrunk.md#privacy-providers-and-credentials) | Local worktrees and task history [§1](../../reviews/openfactory.md#what-it-is) | Local desktop, SSH target, paired server or a provisioned environment [§1](../../reviews/stablyai-orca.md#architecture) |
| **Network** | Optional forge lookups and external generation commands can contact services. [§1](../../reviews/worktrunk.md#privacy-providers-and-credentials) | A handoff can share earlier output with another provider. [§1](../../reviews/openfactory.md#operating-boundaries) | Agent context can reach model providers. External requests can pass through Orca Cloud. [§1](../../reviews/stablyai-orca.md#authority-privacy-and-operations) |
| **Cost** | Optional model costs depend on the configured provider. [§1](../../reviews/worktrunk.md#privacy-providers-and-credentials) | Account limits and billing depend on the provider. [§1](../../reviews/openfactory.md#operating-boundaries) | The operator pays for providers and any cloud hosts. Recipe timeouts do not cap spending. [§1](../../reviews/stablyai-orca.md#authority-privacy-and-operations) |

## Which commit passed the checks?

Give independent tasks their own working directories and require the acceptance check to name the final candidate commit.

A reviewer can change a shared task directory. A later integration step can also stage extra files or rewrite history. The earlier result applies to the earlier candidate.

**Where it applies** Multiple workers or a reviewer can change files before the final handoff.

**Failure** A green result from before a squash gets attached to a new commit containing an unreviewed fixture.

**Exception** For two read-only analyses of one frozen revision, copying a workspace per reader adds little.

**Proposed experiment** In a throwaway repository, record the commit that passed a small test. Add a fixture in a second commit. Verify that the second commit cannot inherit the first result, then rerun the check.

[Lesson and supporting claims](../lessons/prove-the-candidate.json)

[Implementation pattern](../../patterns/git-derived-agent-worker-scope-gate.md) · Independently compare the actual changes with each worker’s assignment before integrating.

## Open questions

- Can your integration step catch an untracked fixture and show which worker owned the change?
- After a pause, can the lead recover the reviewer’s edits and rerun CI on the final commit?
- After a disconnect, which host can confirm whether the old process stopped before you retry?

## Reviewed sources

- [Worktrunk](../projects/worktrunk.json) · 2026-10-31 · [max-sixty @ 2c04fb3704](https://github.com/max-sixty/worktrunk/tree/2c04fb3704275aab69237db0bc322e33b3775b6a) · Maximilian Roos (max-sixty) and contributors · MIT OR Apache-2.0; choose either, retaining the applicable notices and conditions. The combined LICENSE is authoritative despite GitHub's generic “Other” classification.

- [OpenFactory](../projects/openfactory.json) · 2026-12-27 · [AgentlyLabs @ adf5f0fdd0](https://github.com/AgentlyLabs/OpenFactory/tree/adf5f0fdd0b43e636364569642f7188e2004d5cb) · AgentlyLabs · MIT, © 2026 Agently. Retain the copyright and permission notice in copies or substantial portions.

- [Orca](../projects/stablyai-orca.json) · 2026-12-23 · [stablyai @ 480409e5a8](https://github.com/stablyai/orca/tree/480409e5a8e24fee30dedb6ceacf846728cbb1ad) · stablyai · MIT; retain notices; dependencies and external services have separate terms.
