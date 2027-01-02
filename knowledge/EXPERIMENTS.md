# Try a lesson or record a project trial

Use [the local notebook](../scripts/experiments.py) for two different questions. A **lesson** run tests an idea on synthetic inputs. A **project** trial records what you personally tested at a reviewed revision. Only a project trial can mark a project tried or flag a claim for reconsideration.

## Repeat an experiment

From a local checkout, inspect the recipes, then run one by name. The command prints a local ID. Replace `1` below with that ID.

```sh
uv run --no-project scripts/experiments.py recipes
uv run --no-project scripts/experiments.py run commit-dictation-once
uv run --no-project scripts/experiments.py compare 1 < knowledge/experiments/commit-dictation-once.json
```

| Recipe and reference result | What to reproduce | What remains unknown |
|---|---|---|
| [commit-dictation-once](experiments/commit-dictation-once.json) | Revise a draft and switch focus. Appending drafts produces duplicates. Waiting for confirmation produces one correct insertion and zero writes to the other field. | Recognition quality and actual shortcut behavior |
| [prove-the-candidate](experiments/prove-the-candidate.json) | Make two local Git commits. The first passes a file check. The second adds an unexpected file, inherits no pass and fails on retest. | How a particular runner or CI service handles handoff |
| [restore-the-evidence](experiments/restore-the-evidence.json) | Restore a file index and a synthetic turn. Verify the original tool pair. Restore the index alone and detect the missing source. | Whether a production backup covers every store |

The reference files contain measurements from the [fixtures](../scripts/experiment_fixtures.py). Each records the protocol, expected values, limits, runtime versions, exact reviewed revisions and fingerprints of the lesson, evidence and worker. Two isolated runs on the same machine produced matching results. No reviewed product was installed or exercised.

Compare the dates separately. Check `sameEvidence` and inspect `differences` for changes in inputs, environment, runtime, measurements and outcomes. Each pair lists the local result first. A different Python version alone need not change the conclusion. A changed source or protocol warrants another check before drawing conclusions. Matching results on a single machine leave cross-platform behavior unverified.

### Execution boundary

The [runner](../scripts/experiment_runner.py) requires Linux, Bubblewrap with user namespaces and `--disable-userns`, system Python 3.10+ and system Git for the commit check. Manual recording and comparison use only Python 3.10+. No package installation is automatic.

- The launcher accepts only reviewed names. It validates the knowledge collection, pinned lesson and fixture bytes before execution. A changed lesson or worker requires review and an explicit pin update. Check the source revisions, steps, expected counts and limitations before regenerating reference results.
- Each run gets a new offline namespace, an empty inherited environment, read-only system libraries and runtime binaries, and an 8 MiB disposable workspace. The checkout, user home and private state are outside the sandbox. The worker has 3 CPU seconds per process, 256 MiB of address space per process, 1 MiB per file and 64 file descriptors. The launcher imposes a 10-second wall limit.
- Missing isolation or a runtime error produces a blocked result. A measurement mismatch produces a failed result. Both exit nonzero. There is no host execution fallback. The launcher discards diagnostics and stores structured results only.
- Commands, credentials, downloads, privileged actions and paid service calls cannot be supplied through a trial. Installing software on a real machine or using a service remains a separate user decision.

## Record a project you tried

In **Topics** or **Compare**, expand **Try the experiment locally** and download a blank project form. Or create one below for any repository review with a recognized header and exact commit. Store the file outside the checkout and edit it privately.

```sh
umask 077
uv run --no-project scripts/experiments.py template tinyasr > "$HOME/tinyasr-trial.json"
```

1. Verify `project`, `revision` and `tested` against your actual run. Dates use YYYY-MM-DD. Leave unrelated stages `unknown`. Set each of `sourceReview`, `installation`, `basicFunction` and `useCase` independently to `pass`, `fail`, `blocked` or `unknown`. A pass or failure beyond source review counts as tried. A blocked attempt alone does not.
2. Choose a system (`linux`, `macos`, `windows`, `other`), architecture (`x86_64`, `arm64`, `other`) and network (`offline`, `local`, `internet`). Each permits `unknown`. Keep exact versions, hardware and configuration in private `environmentNotes`.
3. Fill in `procedure`, `expected` and `limitations`. Include the input, the steps, what would count as success and what you actually saw. Optional numeric measurements are `attempts`, `successes`, `errors`, `latencyMs`, `durationMs` and `peakMemoryMiB`. Supply attempts with successes. Explain a failed or blocked stage under `failure`. Keep raw logs elsewhere.
4. Optionally set `recheck` to a date. Set `decision` to `undecided`, `defer`, `adopt` or `reject`. Give a private `reason` for any decision beyond undecided. Each note accepts up to 2,000 characters. Never include secrets.
5. If a functional or use-case test directly addresses a curated claim, set both `claim` and `finding`. For example, a draft-revision test can address `tinyasr/revise-drafts`. Choose `supports`, `contradicts` or `inconclusive`. Otherwise leave both null. A failed installation alone says nothing about the claim.

```sh
uv run --no-project scripts/experiments.py record < "$HOME/tinyasr-trial.json"
uv run --no-project scripts/experiments.py history tinyasr
uv run --no-project scripts/experiments.py history --due
uv run --no-project scripts/experiments.py show 2
```

Each record is a new trial. Use the returned ID in place of `2`. The most recently recorded trial for each project controls the due list. No reminder is scheduled. **Show prints private notes and decisions.** Follow `previous` to inspect the earlier decision. Compare two local IDs with `compare 2 3` to see how the measurements or evidence changed.

A linked trial and its [maintenance observation](MAINTENANCE.md#record-an-experiment-privately) are saved together. The observation references the trial ID and fingerprint. Disagreements appear first in the maintenance listing. Inspect the trial, compare environments and check the cited sections and affected lessons before changing a recommendation. Follow [knowledge maintenance](README.md#maintain-the-collection) for a verified correction. No command changes a review, approves a verdict or publishes a result.

## Share by choice

```sh
uv run --no-project scripts/experiments.py export 2
```

Inspect the output before sharing. A project export contains the public project and revision, review fingerprint, test date, coarse environment, stages, numeric measurements and optional claim, finding and lesson references. It excludes all user-written text, local IDs, personal decisions, recheck dates and file paths. Share a separately redacted manual protocol if another evaluator needs your exact steps. A lesson export includes the public procedure and runtime versions. Treat a received export as unverified data. Comparison never executes it.

State lives in the [maintenance database](MAINTENANCE.md) outside the checkout. For an independent notebook, place `--state-dir /private/path` before the command and use it consistently. Keep the original form and database private. No web endpoint reads, writes or runs experiments.
