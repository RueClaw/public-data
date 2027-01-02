# Maintain the library

Use [the queue](../scripts/maintenance.py) to decide what needs attention. It reads the checkout, records findings privately and leaves public files alone. Scheduling is configured separately. Follow [the review handoff](REVIEW-FLOW.md) to pass findings to a review worker and collect private drafts from new or changed reviews. Run the commands below from the checkout to process due work.

## Start with local checks

```sh
uv run --no-project scripts/maintenance.py run daily --limit 1000 --show 0
uv run --no-project scripts/maintenance.py status daily --outcome flagged
uv run --no-project scripts/maintenance.py status daily --subject tinyasr
uv run --no-project scripts/maintenance.py status daily --subject @knowledge
```

The first command checks up to 1,000 due jobs. Repeat it to finish a larger queue or resume after interruption. Each completed job is committed independently. An interrupted read can run again. Use `--limit 0` to update the inventory without processing jobs. By default a run processes at most 20 jobs and displays five. The `--show`, `--subject` and `--outcome` flags affect displayed results only. `status` shows the last inventory without running checks.

- **After editing a review**, run the daily command again. The queue checks for changed inputs on each run. A new eligible review gets a metadata preview. Changed evidence on an existing record returns the new header, prior findings, current heading line numbers and exact lesson and comparison references. Missing or ambiguous headings need inspection. Read the cited sections and follow [the refresh procedure](README.md#maintain-the-collection) before accepting changes.
- **Daily** jobs combine the README review rows, Markdown and HTML by slug. They flag missing counterparts and check relative inline Markdown links. `@links` covers the main index, roadmap, knowledge and other public collections. Review links appear on individual jobs. External URLs, absolute paths, anchors, reference links and HTML links are outside this check. Check examples and index exemptions by hand.
- **Daily** `@knowledge` validates projects, lessons, relationships and generated topic guides. It also lists projects without comparisons. A validation failure blocks the job. Correct the evidence and rerun. No failed check can approve a finding.

## Inspect suggestions and freshness

```sh
uv run --no-project scripts/maintenance.py run weekly
uv run --no-project scripts/maintenance.py run monthly
uv run --no-project scripts/maintenance.py status monthly --subject @guides
```

Weekly `@candidates` matches complete review headers against topic names and aliases in titles and summaries. Read the review to confirm the use case. `@synthesis` flags lessons with matching normalized decisions or evidence sets and pairs comparable claims outside existing lessons. Consider both limitations before drafting a decision, exception and first experiment.

Monthly `@search` checks [known results](../scripts/evaluate_search.py) in the top ten. `@coverage` orders topics by their latest review and lists author claims, conflicts, unknowns and open questions. `@guides` selects up to 14 potential visibility or content problems, four other pending assessments and two rotating prior passes where available. Pass `--model` with a model or rubric identifier to check for changes. Inspect the pages and record assessments separately using the [guide rubric](../skills/review/references/guide-maintenance.md).

Only the following command requests public GitHub comparisons. It sends the public repository name and exact recorded revision to GitHub without credentials. The weekly limit is **20 per invocation**. Use smaller batches to conserve requests.

```sh
uv run --no-project scripts/maintenance.py run upstream --github --limit 2
uv run --no-project scripts/maintenance.py status upstream --outcome blocked
```

The queue checks curated projects first among newly queued reviews. Missing or ambiguous sources and revisions count under `audit.unknownRevisionOrSource`. A failed comparison leaves activity unknown. Inspect material diffs and releases before changing a review. Neither age nor commit activity proves a claim has changed.

## Interpret a run

| Field | Meaning |
|---|---|
| `checked` | Jobs attempted in this invocation, including failures |
| `changed` | First non-clear results or differences from the previous result, including recoveries |
| `remaining` | Due jobs awaiting a check, excluding blocked jobs |
| `blocked` | Failed checks, including those waiting for retry |
| `flagged` | Completed checks with a suggested next action |
| `candidate` | Potential extraction with no other flag |
| `clear` | No action identified by this check |
| `eligible` / `incompleteHeaders` | Daily counts of potential extractions, including flagged ones, and headers requiring manual interpretation |
| `audit` | Separate human review coverage and structural signals across the full guide inventory |

A clean automated run can still leave manual work. Inspect `blocked` and `flagged` even when the command succeeds. The last human source check and guide assessment come from the existing private audit history. The queue never records a human pass.

Each queue tracks its own subject, source, revision, evidence fingerprint, workflow version, attempts and due time. Inputs or workflow changes reset matching jobs on the next run. Successful jobs become due after 1, 7 or 30 days. Errors retry on a subsequent run after 15 minutes, doubling to at most one day.

## Record an experiment privately

Use [project trials](EXPERIMENTS.md#record-a-project-you-tried) to retain the environment, measurements and decision alongside an observation. For a short observation alone, pipe a brief redacted observation with its environment and result to the relevant claim. Choose `supports`, `contradicts` or `inconclusive`. For example, use the following command only when a result disagrees with the draft revision claim.

```sh
uv run --no-project scripts/maintenance.py observe tinyasr/revise-drafts contradicts < "$HOME/private/observation.txt"
uv run --no-project scripts/maintenance.py observations
```

The note is limited to 2,000 characters. Identical submissions against the same evidence are deduplicated. The listing **prints private notes**, puts disagreements first, shows affected lessons and reports when the claim or review fingerprint has changed. Reconcile the result with the reviewed revision and conditions before proposing an editorial change.

State defaults to `~/.local/state/public-data/maintenance.sqlite3` with mode 0600. To isolate a checkout, put `--state-dir /private/path` before the command and use that directory consistently. Keep it outside the checkout. The optional `guide-audit.sqlite3` in that directory is read only. Keep observations, logs and configuration private. Jobs never grant permission to run projects, publish or deploy. Follow the [publication procedure](../skills/review/references/publication-policy.md) separately for authorized changes.
