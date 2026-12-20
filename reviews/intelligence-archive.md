# Intelligence Archive (empero-org/intelligence-archive)

**Repo:** https://github.com/empero-org/intelligence-archive
**Author / attribution:** empero-org and archive contributors; linked research retains its own authorship.
**License:** Custom MITNC-1.0 (LicenseRef-MITNC-1.0), not ordinary MIT; third-party terms remain separate.
**Reviewed / retrieved:** 2026-12-20 (UTC)
**Revision:** 124b653a2f84495d8a0f58dc4a9707856666239f; full tracked-file inventory, with substantive sampling below. Commit timestamp: 2026-12-20T21:53:21+01:00.
**Verification:** Static inspection only. No repository code, tests, installations, training, model downloads or dataset downloads performed.
**Stack:** Markdown research notes, Python educational examples, one CSV; NumPy in the latent-feedback example.
**What it is:** A young, topic-organized ML reading collection with provenance ledgers and small demonstrations, not a training framework or packaged model platform.

## Verdict

📚 **Study — a useful map to research, not a reproduced benchmark suite.** The strongest feature is the separation of source claims, exact paper/code pins, and unresolved evidence. Use it to locate and compare research; return to the cited primary artifact before implementing, redistributing, or budgeting compute. The custom license and source-specific rights require more care than the README's broad library framing suggests. [Index][index] · [provenance example][prov] · [license][license]

## Inventory and coverage

The pinned Git tree contains **70 tracked files across 24 top-level topic folders**: 55 Markdown files, 12 Python files (including one test module), one requirements file, one CSV and LICENSE. There are **26 PROVENANCE.md files**: 23 at topic roots, plus three under the language-model-training umbrella, which instead has shared third-party notices. This qualifies the root README's blanket statement that each topic has README and PROVENANCE files. No notebooks, weights, datasets, package manifest or CI workflow are present in this tree. The README's list of things welcome in future contributions is not the current artifact inventory. [Pinned tree][tree] · [training umbrella][training]

Coverage spans training/optimization, data processing, architectures, vision/generation, inference/quantization/serving, agentic environments and behavioral research taxonomy. Refusal and steering folders were inventoried only; this review does not evaluate or reproduce their operational methods. Detailed reading sampled YOCO, latent-feedback, diffusion, optimization, quantization and training-record documentation, not every topic or every linked paper. [Index][index]

The speedrun CSV contains **94 data rows**, not 94 distinct numbered records: its accompanying note describes 92 records with two extra re-timings of record 21. The archive preserves timing-rule changes and separates the record-specific reproduction pin from a later upstream refactor. This is useful evidence curation, not independent validation of the records. [CSV][csv] · [speedrun notes][speedrun]

## What the samples actually implement

| Sample | Static finding | Practical boundary |
|---|---|---|
| YOCO cache demo | Computes cache storage for standard layers, local-plus-shared storage, and consecutive sharing groups; includes arithmetic assertions. | No attention model, allocator, kernels or throughput experiment. Cache arithmetic cannot establish measured latency. |
| Latent-feedback | NumPy fusion with explicit shape checks, a stateful tanh proxy, and four unittest methods covering algebra, zero state, two-step recurrence and invalid shapes. | Not a transformer. Default zero state stays zero in this multiplicative toy; the supplied demo deliberately initializes nonzero state. |
| DDPM noise demo | Synthetic vectors, seeded standard-library randomness, forward/noise-inversion and reverse-mean calculations, and assertions. | Oracle noise is supplied rather than learned; this does not demonstrate trained image quality. |

Sources: [YOCO implementation][yoco-code], [latent implementation][latent-code], [test module][tests], [diffusion implementation][diffusion]. These files describe themselves as original archive contributions; this review confirms their content, not originality through exhaustive similarity analysis. The latent example pins NumPy in its [requirements file][requirements]; dependency availability and execution were not tested.

**Concrete failure case:** a reader can trace an embedding and previous hidden state through the latent toy's fusion into a tanh state update. With the default all-zero state, the value pathway is zero, so each successive state remains zero. This is explicitly documented and tested in the sample, not a newly discovered defect in the cited research. Treating this toy as a complete pretrained-model retrofit would be the error. [Implementation][latent-code] · [tests][tests]

## Provenance, rights and claims

The sampled provenance ledgers retain contribution refs, paper versions, implementation commits, stated license checks and unresolved items. YOCO's ledger distinguishes a historical path-specific implementation commit from a repository HEAD. Quantization distinguishes code, model and paper terms and warns that its vLLM v0.6.6 documentation pin is historical, not a current support matrix. These are unusually useful boundaries for a collection. They remain archive-authored audit records unless independently checked here. [YOCO provenance][prov] · [quantization provenance][quant]

Independent spot-check: the [YOCO v2 abstract](https://arxiv.org/abs/2405.05254v2) matches the cited title, authorship and May 9, 2024 version date and describes shared global KV storage. The pinned [Microsoft YOCO README](https://github.com/microsoft/unilm/blob/f4f7b27aa08932ade248ab7a33aba7d444d3319e/YOCO/README.md) and [repository LICENSE](https://github.com/microsoft/unilm/blob/f4f7b27aa08932ade248ab7a33aba7d444d3319e/LICENSE) were anonymously readable; the latter contains MIT terms. This verifies that sampled reference and license text, not every upstream pin or YOCO performance result.

The archive's [LICENSE][license] grants broad permissions subject to named-party exclusions for Anthropic, affiliates, agents acting on their behalf and their operated systems. It also contains notice/flow-down provisions and a text/data-mining reservation, with a separate independent-user clause. This review describes the text, not enforceability or whether a particular use is permitted. Do not label the whole collection ordinary MIT or assume its umbrella terms replace upstream paper/code/model/data terms. The [training notices][notices] and sampled ledgers explicitly preserve that distinction. No upstream source code or paper excerpts are extracted into this review.

The root README's explanation involving another company's research policies is **the maintainers' motivation, not an independently established finding of this review**. It does not affect the technical verdict. [README][index]

## Benchmark reproducibility and evidence limits

The training notes distinguish reported table values, individual logs, pooled statistics and missing evidence. The optimization ledger says it recomputed selected upstream log statistics without retraining. Those archive-reported checks must not be mistaken for checks performed by this review. A table of changing record bundles is also not a controlled estimate of each technique's benefit. [Speedrun][speedrun] · [optimization provenance][optimization]

Before relying on any result, verify the exact upstream run revision, data/tokenizer, hardware, timing boundary, evaluation rules, seed pool and artifact access. A link and a license note improve traceability; they do not guarantee an accessible environment or reproducibility. This review did not fetch the underlying benchmark logs or reproduce their statistics. [Speedrun evidence distinctions][speedrun]

## Maintainability and operational fit

- **Strength:** consolidated topical notes and explicit unresolved-source sections reduce duplication and misleading certainty. [YOCO ledger][prov] · [optimization ledger][optimization]
- **Gap:** no checked-in automated link validator, collection-wide test runner or CI workflow appears in the 70-file tree. Four inspected unittest methods are not collection-wide coverage. A review-side scan of Markdown relative path targets found no missing paths; anchors and all external links were not exhaustively validated. [Tree][tree] · [tests][tests]
- **Navigation:** the root index lists many topics but omits direct entries for the existing vision-foundations, generative-diffusion, jepa and sadl folders. Directory browsing is more complete than the landing page. [Index][index] · [tree][tree]
- **Maturity snapshot:** anonymous GitHub API metadata on the review date showed creation on December 20, 2026, 38 stars, 0 forks, 0 open issues/PRs combined and no releases in the release-list response. Last push was 2026-12-20T22:02:42Z. These volatile counts are not quality or adoption evidence; long-term maintenance is unproven. [Repository API](https://api.github.com/repos/empero-org/intelligence-archive)
- **Security scope:** no service deployment, authentication layer or database is being reviewed. The three implementation samples are local teaching code; this is not a whole-repository security audit. Follow upstream download/execution instructions only after separate environment and artifact review. [Sample code][latent-code] · [tree][tree]

Useful next improvements: complete the root topic index; add a machine-readable source manifest and automated relative-link/pin checks; document a consistent example environment and optional test command; track which citations were independently rechecked versus inherited from prior submissions. These are review recommendations, not features already present.

## Useful alternatives

| Need | Better starting point | Tradeoff |
|---|---|---|
| Structured deep-learning curriculum | [Dive into Deep Learning](https://github.com/d2l-ai/d2l-en) | A textbook with code and mathematical progression rather than this archive's topical evidence ledgers. |
| Framework-oriented working examples | [pytorch/examples](https://github.com/pytorch/examples) | Examples across vision, text and reinforcement learning; narrower framework focus, not a cross-paper provenance archive. |
| Implement a specific architecture | [Pinned original YOCO implementation](https://github.com/microsoft/unilm/tree/f4f7b27aa08932ade248ab7a33aba7d444d3319e/YOCO) | Primary implementation context; requires its own dependency, artifact and performance review. |

These are complementary starting points, not claims that their results or dependencies were tested here.

## Verification record

Completed: public anonymous acquisition; exact SHA pin; tracked inventory/type counts; canonical duplicate search in the review collection; named static samples; 94-row CSV count; relative-path target scan; limited primary-source/license spot-checks. Not completed: source execution, installation, tests, model/data acquisition, training, exhaustive citation or authorship audit, benchmark reproduction, full security assessment or legal analysis. No cryptographic research was analyzed. Presentation checks are separate from source verification: 32 offline browser combinations covered standalone/sanitized HTML, scripts on/off, Paper/Catppuccin, 390/1440-pixel widths and normal/reduced motion. All disclosure controls responded to keyboard input with no page overflow; standalone desktop and sanitized mobile screenshots were visually inspected. The trusted template script and theme controls were preserved.

**Attribution:** empero-org/intelligence-archive contributors, custom MITNC-1.0; each linked research artifact retains its own authors and terms.

[index]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/README.md
[tree]: https://github.com/empero-org/intelligence-archive/tree/124b653a2f84495d8a0f58dc4a9707856666239f
[license]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/LICENSE
[training]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/language-model-training/README.md
[notices]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/language-model-training/THIRD_PARTY_NOTICES.md
[speedrun]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/language-model-training/nanogpt-speedrun/README.md
[csv]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/language-model-training/nanogpt-speedrun/records.csv
[optimization]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/optimization/PROVENANCE.md
[quant]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/quantization/PROVENANCE.md
[prov]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/yoco/PROVENANCE.md
[yoco-code]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/yoco/examples/yoco_cache_demo.py
[latent-code]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/latent-feedback/examples/latent_feedback.py
[tests]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/latent-feedback/examples/test_latent_feedback.py
[requirements]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/latent-feedback/examples/requirements.txt
[diffusion]: https://github.com/empero-org/intelligence-archive/blob/124b653a2f84495d8a0f58dc4a9707856666239f/generative-diffusion/examples/ddpm_noise_demo.py
