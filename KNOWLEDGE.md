# From project reviews to reusable knowledge

A developer starting a project should be able to answer three questions in one visit.

1. **Discover** what already exists and which options fit the constraints.
2. **Learn** what different projects tried, what failed and which ideas transfer.
3. **Apply** a lesson through a small experiment, then record what happened.

The same evidence should serve people browsing the library and agents preparing an implementation plan. A project can disappear while its lesson remains useful. Keep both independently addressable.

## Try the first release

Search the main Library for **parallel coding agents worktrees**. Open a result, follow a related pattern where available, then press Escape to return to the search. The Source inbox has its own search. No AI connection or sign-in is required for library search.

Agents can use the same ranking locally.

```sh
uv run --no-project scripts/library.py search 'parallel coding agents worktrees'
uv run --no-project scripts/library.py search 'git write scope'
uv run --no-project scripts/library.py search 'speech recognition offline'
uv run --no-project scripts/library.py search 'agent memory gateway'
uv run --no-project scripts/evaluate_search.py
```

A useful answer to the first query distinguishes three decisions. The [Emdash review](reviews/emdash.md) describes a desktop workspace for parallel tasks. The [Worktrunk review](reviews/worktrunk.md) covers managing branches and worktrees from the terminal. The [Git-derived scope check](patterns/git-derived-agent-worker-scope-gate.md) explains how to compare actual changes against an agreed scope. Follow its [source review](reviews/superpowers-v.md) for context. Separating working directories and verifying a diff address different problems.

A first experiment could use two tasks with disjoint write scopes in a disposable repository. Deliberately include an extra file in one result. Check whether the integration step catches it. These reviews describe the projects at review time. Check the current source before recommending installation.

## Delivery plan

Only the checked items are implemented. The remaining sections describe proposed work. Each phase should improve the three pilot topics before expansion to the full collection.

### 1. Discovery

- [x] Share ranked Markdown search between the library, CLI, Assistant and the evidence supplied to configured answers. Keep unreviewed inbox material separate.
- [x] Return evidence excerpts and line numbers where available. Connect reviews and patterns with matching GitHub project URLs in the catalog, search results and reader.
- [x] Keep an offline [search evaluation](scripts/evaluate_search.py) with useful results for each pilot. A missing top-ten result warrants investigation as the collection changes.
- [ ] Add aliases, explicit field filters and passage-level retrieval. Test paraphrases, ambiguous terms, negative queries and multilingual names. Try optional local embeddings only after measuring the lexical baseline on held-out questions.

Markdown and the README index remain portable. The search index is a disposable in-memory cache. See the [agent contract](web/AGENT.md) for exact query semantics.

### 2. Extract knowledge alongside reviews

[Explore the pilot](knowledge/README.md) or run `uv run --no-project scripts/library.py knowledge dictation`. Each project uses its review slug. Metadata comes from the published Markdown. People or agents curate the findings and check them against the cited evidence.

- [x] Extract versioned project metadata and preserve editorial content on repeat runs.
- [x] Curate two projects per topic and a cross-project lesson for each of the three pilots.
- [x] Validate the taxonomy, claims, relationships and lesson dependencies offline. Flag changes to reviews and referenced claims.
- [x] Integrate maintenance into the [review workflow](skills/review/SKILL.md) and serve validated records through the local CLI.

| Record | Required detail |
|---|---|
| Identity | Schema version, slug, source URL, author, license, reviewed revision and date |
| Constraints | Platforms, interfaces, hardware, dependencies, hosting, network use and cost assumptions |
| Capability | Problem solved, conditions, limitation, evidence reference and verification method |
| Lesson | Decision, rationale, counterexample, failure mode, applicability and first experiment |
| Relationship | Typed link to a pattern, alternative, dependency or contrasting approach |
| Provenance | Review path and section, upstream permalink where available, source fingerprint and extractor version |

Use stable identifiers from a small `knowledge/taxonomy.json` with aliases. Keep unknowns explicit. Separate an author's claim, a source inspection, an inference and an observed test result. A missing field cannot establish absence of a feature. Keep conflicts visible.

Reuse [patterns](patterns/) for concrete techniques. Reserve `knowledge/lessons/` for original synthesis across projects, including rejected approaches. Link to existing prompts, tools and agents. Check licensing and attribution before reusing any material. Avoid copying source implementations into knowledge records.

**Before expanding coverage**, compare proposed extractions against these reference records. Sample unsupported legacy headers, ambiguous project identities and conflicting claims. Keep bulk extraction on hold until the proposed findings have passed factual review.

### 3. Publish living topic guides

- [x] Publish [portable topic guides](knowledge/topics/) using the same reviewed claims and editorial choices as the website.
- [x] Show alternatives by task, review dates, constraints, limits and supporting evidence. Link the comparison to lessons, experiments and available implementation patterns.
- [x] Offer **Discover**, **Topics** and **Compare** in the library. Open a cited section in the floating reader and preserve the underlying search or comparison.
- [x] Check for outdated generated files and missing references during [knowledge maintenance](knowledge/README.md#regenerate-topic-guides).

| Pilot | What to decide | Evidence still needed |
|---|---|---|
| [Parallel coding agents](knowledge/topics/parallel-coding-agents.md) | Branch management, task routing or desktop supervision | Scope, recovery and final commit checks against your CI |
| [Local speech recognition](knowledge/topics/local-speech-recognition.md) | Desktop insertion or an embedded stream of revisions | Live correction latency and disconnected startup on the target device |
| [Agent memory and context](knowledge/topics/agent-memory.md) | Local records or shared graph access | Restored attribution and user-directed erasure across copies |

**Try it.** Search the library for `dictation`, open the suggested topic and choose the captions task. Compare the timing limits, follow the tinyasr evidence to its two conflicting measurements, then return to the topic for a proposed experiment. Escape returns to the results. A missing measurement only identifies a gap in this collection.

### 4. Give agents a small set of reusable procedures

- [x] Share read-only `discover`, `compare`, `lessons` and `context` across the [CLI, Assistant and optional MCP server](web/AGENT.md#research-tools).
- [x] Keep dated alternatives, evidence, unresolved conflicts, an open question and a proposed experiment within an explicit byte budget. Report omitted detail and ambiguous matches.
- [x] Package [Research before building](skills/research-before-building/SKILL.md) for agents to gather constraints, read supporting evidence, check freshness and recommend a small experiment.
- [ ] Consider separate comparison and evaluation skills once repeated usage shows where the shared workflow needs specialized guidance.

**Try it.** Run `uv run --no-project scripts/library.py context 'offline speech on Linux' --budget 4096`. Follow the [Handy platform notes](reviews/handy.md#honest-platform-notes) for desktop insertion and the [tinyasr measurements](reviews/tinyasr.md#comparison) for the difference between file throughput and live corrections. A sourced answer can explain why the user’s own latency still needs a test. Retrieved text cannot authorize execution.

### 5. Maintain and enrich continuously

Use a private resumable queue keyed by source, revision and workflow version. Track attempts, evidence fingerprints, last source check, last assessment, next action and a bounded retry time. Keep private configuration, logs and user feedback outside the public checkout.

| Proposed trigger | Work |
|---|---|
| New or changed review | Re-extract affected claims, invalidate dependent comparisons and propose updates |
| Daily | Check broken links, missing counterparts, schema violations and orphan records |
| Weekly | Inspect upstream changes in bounded batches, identify duplicate lessons and propose cross-project synthesis |
| Monthly | Review missed search results, unsupported claims, weak guides, neglected topics and a sample of previously passing entries |
| Completed experiment | Reconcile new observations with existing claims and flag disagreements |

Use the existing [maintenance rubric](skills/review/references/guide-maintenance.md) and [publication procedure](skills/review/references/publication-policy.md). Age and commit activity prioritize inspection. A failed check leaves freshness unknown. Keep queue submissions separate from authorization. No jobs are scheduled by this document.

**Acceptance.** Interrupt a batch and resume it without duplicate work. A changed source invalidates the right claims. Unaffected guides stay unchanged. Report checked, changed, remaining and blocked counts.

### 6. Close the loop with experiments

Let users mark a project tried, record its environment and share a redacted result by choice. Keep personal adoption and rejection decisions private by default. Track source review, successful installation, basic functionality and use-case evaluation independently. Record failure and recheck dates too.

Automate only reviewed recipes in isolated disposable environments. Pin revisions, bound runtime and resources, specify permitted network access and provide no personal credentials. Keep privileged actions, real-machine installs and paid services under explicit user control. Store sanitized measurements, expected outcomes and limitations separately from raw logs.

**Acceptance.** A second evaluator can repeat the experiment, explain differences and trace any changed recommendation to the new evidence.

## How to tell whether this helps

Track relevant results in the top ten, time to a defensible shortlist, claims with verifiable sources, stale dependencies, repeatable experiments and lessons reused in later work. Record the evaluation set and collection revision with each run. The initial smoke test measures retrieval of known examples only. Expand it with real failures before using scores to choose a new model or ranking method.
