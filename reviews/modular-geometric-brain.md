# The Modular Geometric Brain & Weights-Only Frontier MRI

**Source:** https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/modular-geometric-brain.html
**Author:** James Jackson, CORTEX Open Research Laboratory (author's affiliation)
**Date:** December 16, 2026; Paper III, v45–v49 / v49.0.0
**Reviewed:** 2026-12-18 (UTC)
**Retrieved:** 2026-12-18 UTC; anonymous HTTP 200; raw HTML SHA-256 `30c04b0dbf513b2146cfe70fad72d4bad9b5f49e71227548c77d5a68afe19594`
**Supporting revision:** [33112efc35b1026057636f8686c673ec8af4b292](https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/tree/33112efc35b1026057636f8686c673ec8af4b292). The repository is already version 65.0.0; this review concerns Paper III and its v45–v49 evidence, not later papers or their benchmark claims. The pinned article file matches the fetched page byte-for-byte.
**Verification:** Complete article read; targeted static implementation, experiment-script, receipt, license and test inspection; two receipt digests independently recomputed with standard-library JSON/hash operations. No source code executed, packages installed, models loaded, remote weight probes performed, or experiments rerun.
**Topic:** Neuro-symbolic modular reasoning, residual-stream adapters, weight forensics.

## Verdict

⚠️ **Interesting implemented research prototype; not evidence of a universal artificial brain.** The strongest idea is separating a reusable structured reasoning core from learned model-specific reading/writing interfaces. The public code and saved results make this substantially more than a conceptual design. But its impressive numbers describe small synthetic sign/compass tasks; retention evaluation overlaps training anchors, and mathematical exactness is conditional rather than end-to-end guaranteed. Read for architectural ideas and a replication agenda, not as a deployment or neuroscience validation.

## Summary

Paper III combines two distinct projects: lightweight geometric reasoning modules grafted into frozen language models, and CPU-based inspection of selected checkpoint bytes. The first maps hidden features into entity relations, composes small matrices, detects routing anomalies and injects an answer-relevant residual. The second samples weight geometry and quantization differences without loading entire models. Their combination is an engineering program, not a demonstrated unified theory of cognition.

The organ architecture encodes a strong task prior: a fixed eight-element dihedral matrix basis, learned pointers and clause roles, iterative routing, halting and a gated readout. This is a legitimate neuro-symbolic strategy. Learning how language expresses a supplied algebra can be useful even when the algebra itself is not discovered from scratch.

The author reports transfer of a 43,031-parameter frozen core from Qwen to two recipient families, with newly trained 274,528-parameter sockets per recipient. Reported held-out lengths and nouns are therefore zero-shot relative to those task axes, not training-free installation onto a new model. The negative results on outcome-only learning and unseen guards help identify where the system still needs supervision.

The title's brain, organ, PCIe and MRI terminology is metaphorical. No biological measurements, neural tissue model, cognitive-task validation in humans or clinical imaging method appears in this article. An antisymmetric score is real mathematics, but calling it fermionic or invoking Pauli exclusion adds no evidence of quantum or biological computation.

## Key claims and evidence

| Claim | Public evidence | Assessment |
|---|---|---|
| Universal frozen-core transplant | [v47 receipt][r47]: 96/96 length-extrapolation examples per recipient; 48/48 unseen-noun examples; core and base mutation reported zero | Promising transfer within a designed sign-tracking task, across two receiving models. New sockets are trained; this is not a universal interface standard. |
| Wild Python reasoning | [v49 receipt][r49]: 92/96 generated examples, versus 55/96 matched-adapter examples; 38 fixes and 1 break; paired p ≈ 1.46e-10 | A strong within-generator comparison, not a production-code benchmark. [Generator][s49] emits bullet-prefixed, period-terminated assignments and natural-language terminal facts; these are Python-like puzzles, not arbitrary executable Python programs. |
| Weak supervision boundary | v49: outcome-only scratch 49/96; frozen-core outcome-only 40/96; step-grounded 92/96 | Valuable negative result. The observed training setup fails; this does not prove outcome-only learning is impossible or identify the only bottleneck. |
| Zero forgetting / negligible collateral KL | v47 reports 0.000000 and 0.000005 bits; v49 0.000005 bits, on 32 prompts | Not a disjoint general-capability retention benchmark; see overlap below. Rounded single-position distribution agreement is not preserved behavior on all tasks. |
| Impossibility alarms | v49: AUROC 1.0 for 48 generated traps versus 48 valid dead-poison cases | Shows separation on that construction, not soundness/completeness for program analysis. A fork in a relation puzzle is not automatically an invalid Python program. |
| 56/60 pre-registered hits | Displayed v45–v49 counts sum to 56/60 | This counts heterogeneous threshold predictions, not 60 independent benchmark trials. Receipt integrity does not prove registration occurred before experimentation. |
| Zero-download frontier MRI | [GGUF reader][gguf] has explicit HTTP-byte accounting and range reads | Avoids full-checkpoint downloads, not all data transfer. Static weight differences and unembedding projections do not independently establish live behavioral or safety changes. |

## Mathematics: useful structure, narrower guarantees

- **D4 really is a subgroup of O(2).** The [core][core] supplies eight exact rotation/reflection matrices, so discrete selections can represent reversible, order-sensitive transitions. But convex mixtures need not be orthogonal: half identity plus half negative identity is the zero matrix, which is not invertible. Inference sharpens only operator probabilities above 0.65; role probabilities, routing and halt gates still mix states. Exact basis elements do not imply exact reversible execution for every input.
- **Antisymmetry is implemented.** The pair score subtracts its transpose and masks equal token positions. This supplies a useful directional bias, but softmax probabilities are not themselves an antisymmetric tensor. Excluding a token position is not a guarantee against semantically identical entities or all self-loops.
- **The identity projection is an inductive bias, not a universal identity theorem.** Orthogonal random projection plus normalization makes repeated token vectors match, but dimensionality reduction does not guarantee every entity is distinct. The scripts deliberately select single-token nouns; multi-token entities, aliases and coreference remain separate challenges.
- **The dual-number recurrence uses the product rule**, but its perturbation is constructed from routing dispersion and its tangent is clipped. Treat the alarm as an engineered uncertainty feature, not a calibrated proof that an input is impossible.
- **RMSNorm compensation has a sensible motivation.** [Zhang and Sennrich's RMSNorm paper][rms] establishes rescaling invariance, not exact additive composability of arbitrary injected branches. The implementation scales by residual norm divided by 300 and clamps the result to 0.5–4. Changes in residual direction and interactions between branches can still matter. Three tested modules do not establish a general bus law.
- **Depth-independent transition parameters do not mean unbounded execution.** The core defaults to 10 steps; experiment calls supply finite horizons (including 12). Clause splitting also has default caps of 44 clauses and 20 tokens per clause. Those are practical limitations, even when the learned transition itself does not depend on depth.
- **A weak adapter result is not an impossibility theorem.** The “linear subspace ceiling” claim exceeds the evidence: the baseline has different inductive bias and supervision, and recorded v47 training uses 450 adapter steps versus 700 socket steps. Parameter matching alone does not equalize optimization, information or compute.

## Methodological findings worth addressing

### Retention prompts are not wholly unseen

The [v47 runner][s47] constructs training chat anchors from the first 16 entries of `UNSEEN_KL_32P` with chat formatting and the first 12 in raw format, then evaluates KL over all 32 in raw format. The [v49 runner][s49] likewise uses the first 16 for training anchors and all 32 for final KL. Thus at least half the prompt texts overlap training; v47 also includes exact raw-format overlap. This does not invalidate the reasoning accuracy results, but materially weakens “zero forgetting” and “unseen KL” interpretations. KL is measured at the extracted answer position, not across complete generated conversations; six-decimal reporting also hides small nonzero effects.

### One concrete article/receipt mismatch

Section 9 calls the 58.3% unseen-guard failure an `L18` result. Both the saved panel name and generator identify lengths 4 and 6, with 48 examples. Interpret 58.3% as 28/48 on that panel, not as independently verified depth-18 performance. This is a provenance inconsistency, not evidence that the entire study is false.

### Statistics support a local comparison, not a universal claim

Paired counts, confidence intervals, sham interventions, donor/core freezing checks and explicit failures are strengths. However, single seeded runs and templated examples do not capture training-seed variance or independent task-family generalization. A small p-value against one baseline cannot compensate for limited benchmark coverage. The 32/32 noncommutative pair result also uses a different scoring unit from ordinary single-answer accuracy; a 0% pair baseline should not be conflated with 0% general reasoning ability.

### Integrity versus reproducibility

Independent canonical JSON hashing reproduced the v47 digest `1920b314727c281b96608701ea278895c808cc6503e479cce05a99e7d1c6ba80` and v49B digest `2b4bfd3fd7b498b76ec05ed48c0fe1d94dc1953c7b8f3abbbb85d8b2644356b1`. These checks establish internal file consistency, not truth of the metrics, historical timestamp priority or independent replication.

The v47 base fingerprint hashes only slices of selected tensors, whereas the core fingerprint iterates its non-socket parameters. Reported whole-base immutability should therefore be distinguished from complete-byte verification; freezing weights is still a sensible mechanism. The inspected runners load locally cached models without immutable model revisions. The donor and two recipient checkpoint paths named in the v47 run are absent from the pinned checkout. A clean reproduction consequently requires obtaining or rebuilding those dependencies and recording model revisions, environment, seeds and data. The article's CPU verification command must not be mistaken for repeating GPU model experiments; receipt tests can pass without reproducing predictions. No such command was run here.

## Strengths

- Actual PyTorch implementation, generator scripts, structured result files and tests enable inspection beyond promotional prose.
- Separating perception sockets from a structured core makes the transfer hypothesis experimentally tractable.
- Dead-branch controls, matched adapters, causal sign interventions and negative findings are better evidence than cherry-picked demonstrations alone.
- Range-based model inspection is a useful operational pattern when full checkpoints are too large, provided bandwidth and sampling limits are stated accurately.

## Literature, alternatives and counterarguments

The complete article has no conventional bibliography for RMSNorm, Johnson–Lindenstrauss projection, exterior algebra or neuro-symbolic program execution; it primarily links its own repository and companion pages. The repository's “Canonical References” adds tools and inspiration links rather than a focused argument against relevant primary research. The RMSNorm primary source linked here is reviewer-added context, not an article citation. No peer-review status was established.

The fair counterargument is that a deliberately narrow task can still isolate a meaningful capability: transferring a learned language interface to a fixed algorithmic core is a valid research contribution, and built-in algebra is not cheating if disclosed. The missing step is establishing how much advantage survives stronger controls. Compare against a symbolic interpreter on parsed relations (an explicit upper bound), a learned parser plus interpreter, supervised recurrent/graph executors, stronger tuned adapters and tool-assisted LLM execution. Use equal supervision and compute budgets, independent generators, multiple seeds and disjoint retention prompts. These are proposed controls, not results obtained here.

For the brain analogy, biological modularity is motivation rather than validation. For weight forensics, a direction with suggestive vocabulary under an unembedding is a hypothesis about function; causal activation interventions and measured behavior are needed before calling it an excised safety circuit. These caveats narrow the claims without dismissing the engineering idea.

## Recommendation and verification limits

Study or independently replicate the **socket/core boundary**, particularly on tasks where a finite algebra is known. Do not use the current evidence to promise arbitrary Python reasoning, general retention, universal model portability or safety guarantees. The most decision-changing next result would combine independent task generators, fully disjoint retention, released checkpoints and a supervised symbolic-executor baseline.

This review checked the full HTML text and relevant static supporting files, not every later repository component, every figure's visual rendering, every receipt or every external model claim. It did not validate named frontier checkpoint sizes, timing, decoding correctness or causal safety claims through execution. No independent behavioral replication is claimed. HTML guide validation is an artifact check, not a source experiment.

**Attribution and reuse:** James Jackson / CORTEX. The repository [MIT license][license] covers its software and documentation subject to its notice requirements; its anatomical atlas has separately documented CC BY-SA terms. This review contains original analysis and no copied atlas assets or source implementation.

[core]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/cortex_lab/cortex_graft_o2.py
[s47]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/scripts/run_v47_cross_arch_organ_transfer.py
[s49]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/scripts/run_v49_wild_branch_and_weak_sup_7b.py
[r47]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/data/v47_cross_arch_organ_transfer.json
[r49]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/data/v49_wild_branch_and_weak_sup_7b.json
[gguf]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/cortex_lab/gguf_xray.py
[rms]: https://arxiv.org/abs/1910.07467
[license]: https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/33112efc35b1026057636f8686c673ec8af4b292/LICENSE
