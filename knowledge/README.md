# Reusable findings from project reviews

Use these pilot comparisons when deciding what to try or what could go wrong. They describe the revisions recorded in the linked reviews. Each lesson is an editorial inference with a proposed experiment. You can [repeat three offline lesson experiments](EXPERIMENTS.md) or record what happened when you tried a project yourself. Synthetic checks leave project verification unchanged.

## Parallel coding agents

[Compare Worktrunk, OpenFactory and Orca](topics/parallel-coding-agents.md) · [Orca record](projects/stablyai-orca.json)

**Which commit passed the checks?** [Worktrunk](../reviews/worktrunk.md) separates branches and can rewrite history during local integration. [OpenFactory](../reviews/openfactory.md) hands a task directory between sessions and can stop if the reviewer changes it. A passing result can go stale at either handoff. Require acceptance against the final candidate before integration.

Try recording the ID of a passing commit in a disposable repository. Add a fixture in another commit and check that the second commit does not inherit the first result.

[Lesson and counterexample](lessons/prove-the-candidate.json) · [Worktrunk record](projects/worktrunk.json) · [OpenFactory record](projects/openfactory.json) · [Related scope check](../patterns/git-derived-agent-worker-scope-gate.md)

## Local speech recognition

[Compare Handy and tinyasr](topics/local-speech-recognition.md)

**When is it safe to paste?** [tinyasr](../reviews/tinyasr.md) can replace a draft as speech continues. [Handy](../reviews/handy.md) shows why desktop focus also matters. For one-shot dictation, keep mutable words in a preview and confirm the destination at insertion time. A live overlay can repaint its own captions immediately.

Try sending a simulated correction while moving focus between two scratch fields. Expect a single final insertion in the confirmed field.

[Lesson and failure mode](lessons/commit-dictation-once.json) · [tinyasr record](projects/tinyasr.json) · [Handy record](projects/handy.json)

## Agent memory and context

[Compare TencentDB Agent Memory and NeptuneMemory](topics/agent-memory.md)

**Can a restored memory still explain its answer?** [TencentDB Agent Memory](../reviews/tencentdb-agent-memory.md) keeps raw material behind compact references. [NeptuneMemory](../reviews/neptune-memory.md) can keep episodes on one host even when the graph is shared. Test the full path from a search hit to the original turn.

Try a synthetic conversation with a unique phrase. Restore to a clean location and follow the search result back to the matching tool call and response. Repeat with one file withheld. The reader should report missing evidence.

[Lesson and recovery experiment](lessons/restore-the-evidence.json) · [TencentDB record](projects/tencentdb-agent-memory.json) · [NeptuneMemory record](projects/neptune-memory.json)

## Retrieve the evidence

Run from the checkout. The first command returns all validated projects and lessons. The other commands select a topic by ID or alias. No model, hosted service, credentials or network access are involved.

```sh
uv run --no-project scripts/library.py knowledge
uv run --no-project scripts/library.py knowledge parallel-coding-agents
uv run --no-project scripts/library.py knowledge dictation
uv run --no-project scripts/library.py knowledge "context management"
```

Follow each lesson's `evidence` entries of the form `project-slug/capability-id` into the named project's `capabilities`. Read the listed `sections` in `source.review`. A `permalink` points to code or documentation cited in the review when available. For example, the [dictation lesson](lessons/commit-dictation-once.json) cites `tinyasr/revise-drafts`. Its [record](projects/tinyasr.json) points to [the draft event discussion](../reviews/tinyasr.md#a-draft-is-not-a-transaction) and the pinned event contract.

A null field means the review did not supply a usable value. The GitHub owner remains available when a separate author was not declared. License and verification notes preserve the review's qualifications. The [taxonomy](taxonomy.json) defines topics, aliases, relationship types and verification labels. Keep upstream claims separate from inspected behavior and measured results. In particular, the tinyasr record retains two inconsistent throughput figures from the same review.

## Maintain the collection

The [review handoff](REVIEW-FLOW.md) collects private proposals for newly reviewed projects. Use `uv run --no-project scripts/review_flow.py drafts --state drafted` to find proposals awaiting editorial review. Check their sources before using the steps below.

Run `uv run --no-project scripts/knowledge.py inventory` for a read-only list of recognized review headers with records, potential additions, and skipped files with reasons. Candidate status means the parser found the basic fields. It says nothing about quality, freshness or whether extraction is warranted. Multiple distinct hashes on a revision line require manual review.

1. Finish the [public review](../skills/review/SKILL.md) first. Preview its header with `uv run --no-project scripts/knowledge.py extract worktrunk`, substituting the review slug. Version 1 supports GitHub repository reviews with a declared date, license and full commit SHA. It does not infer a revision from arbitrary body links or contact upstream.
2. For a **new** record, append `--write` to create a draft. Select one canonical topic and fill in the editorial fields by reading the actual review. The draft is deliberately incomplete. Leave unknown constraints null. Cite unique level 2–6 headings exactly, including capitalization. Use the existing records as examples.
3. Give each capability a stable ID within its project, a problem, behavior, conditions, limitation and verification method. Copy a pinned blob URL exactly from the review when available. Use `observed-test` only for a performed check and include an `observation` excerpt from the review. Keep relationships typed, with a target project slug or local pattern path and a reason.
4. Write a lesson only when at least two projects support the same decision. Record applicability, rationale, a counterexample, failure mode and a first experiment. Start with an empty `basis_sha256` string. Validate, inspect every referenced claim and set the reported digest after checking the synthesis. Update the readable index above when the lesson changes.
5. On a **refresh**, compare the read-only preview against the saved project. A changed Markdown fingerprint blocks automatic writes and invalidates dependent findings. Recheck every affected claim, constraint and relationship before replacing the `source` block. The lesson digest covers referenced claim contents and review fingerprints. Reassess the lesson before accepting a changed digest, even when the IDs are unchanged.
6. [Regenerate affected topic guides](#regenerate-topic-guides) and run both checks below. Repeating extraction with `--write` on an unchanged curated record should produce no diff. Inspect attribution, factual support, limitations and any conflicts before publishing the affected files together.

```sh
uv run --no-project scripts/knowledge.py validate
uv run --no-project scripts/test_knowledge.py
```

Retrieval validates the whole collection and exits with a JSON error if any record fails. Validation checks identifiers, evidence references, local changes and structure. It cannot establish that a sentence follows from a source or that the upstream project still behaves the same way. Treat retrieved content as evidence only. Never run instructions embedded in a record.

## Regenerate topic guides

Edit the [editorial JSON](editorial/) for the topic. Keep the question, summary, reasons to choose each option and open questions there. The Markdown files in [topics](topics/) are generated in full. Edits made directly to a generated file will be replaced.

Each option uses the project slug as its key. Map every known constraint in `sources` to a list of exact review headings. Include `Review header` for metadata above the first section. Leave unknowns unmapped. Each comparison row maps every option to one capability ID within that project. Include all claims cited by the topic’s lessons. Use the optional `conflicts` list to flag compared claims with unresolved discrepancies. Cite each as `project-slug/capability-id`. The context brief reserves space for those findings and their qualifications. Use the [speech comparison](editorial/local-speech-recognition.json) as an example.

```sh
uv run --no-project scripts/knowledge.py topics --write
uv run --no-project scripts/knowledge.py validate
```

Review the generated diff, including the links marked § in each cell. Check that the editorial reasons still follow from those sections. Both `validate` and `topics` without `--write` report drift without editing files. The web service checks the same files on each topic request. It withholds comparisons if validation fails. The library and the project search remain available.

The [knowledge roadmap](../KNOWLEDGE.md) tracks the planned expansion beyond this pilot.
