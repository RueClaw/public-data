# CellGemma E4B

**Source:** https://huggingface.co/google/cellgemma-e4b
**Author:** Google DeepMind; accompanying report by Eric Wang, Parsa Mahmoudieh and collaborators at Google DeepMind, Google Research, University of Pennsylvania and University of Michigan.
**Date:** Launch and report: 2026-12-01. Hub last modified: 2026-12-01T13:21:17Z.
**Reviewed:** 2026-12-03 (UTC)
**Retrieved:** 2026-12-03 (UTC). Raw model-card SHA-256: `e78ea820377cfb6546257212ff3fbdad346fdb17fe35ede575d5e2573e489663`.
**Revision:** `6212145e0131d3744171739ea5232afc6aaa7c76`; scope: public README/model card, config.json and anonymous Hub metadata/file listing; linked public report and license. No weights or datasets inspected.
**License:** Apache-2.0 per card and metadata; linked full license checked. Anonymous API reports private=false and gated=false; no terms accepted or account used.
**Verification:** Static primary-source review and arithmetic only. No installs, source execution, model loading, inference, dataset downloads, benchmark replication or biological experiments.
**Topic:** Text-serialized transcriptomic perturbation prediction for research.

---

## Verdict

⚠️ **Interesting research candidate, not a clinical or turnkey virtual-cell system.** Residual prediction against a strong empirical baseline is a useful design, and the report supplies unusually explicit holdout and comparator protocols. Its authors report gains and a narrow prospective laboratory proof-of-concept; neither establishes general biological validity, patient benefit or safe autonomous use. New assays require matched calibration and independent experimental validation. [1–5]

---

## Summary

CellGemma is not a chatbot, image model, sequence-design tool or medical adviser. It consumes a fixed text prompt describing a perturbation, ranked baseline gene expression and a mean-shift prediction, then generates ranked signed residual gene symbols. Researchers can use those predictions to prioritize hypotheses for compound screening, target research and mechanism exploration. The model card explicitly excludes diagnosis, patient care and medical decision-making. [1]

The two-stage system matters more than the E4B label. A shared decoder-only language model predicts residual changes, while dataset-specific ExpressionDecoder MLPs reconstruct continuous expression. The card instructs users to pseudobulk counts, restrict to protein-coding genes, library-size normalize and log1p-transform, then rank the top 1,000 expressed genes. Assay-specific baseline priors and decoders are essential; a single backbone does not mean a universal calibrated output model. [1]

Google reports training on more than 564 million profiles/500 billion tokens and fine-tuning across ten perturbation datasets. The report evaluates 32 holdout settings across drug, genetic, cytokine and clinical-cohort contexts. Its 48.9% normalized signal recovery versus 32.7% for mean shift is a benchmark-specific, noise-ceiling-normalized quantity—not “49% accuracy,” a measure of treatment efficacy, or a guarantee on a new sample. [4, §§2.1–2.2, M.3.3]

The announcement also reports prospective laboratory follow-up in selected thyroid tumor cell lines involving antigen expression and CAR T activity. The report explicitly leaves more complex tumor/immune environments unresolved. This is author-reported preclinical evidence, not independent replication, an animal/clinical efficacy result or permission to translate outputs into patient interventions. [4, §3–4; 5]

## Key Claims and Evidence

| Claim | Evidence assessment |
|---|---|
| One model spans perturbation types | One LLM checkpoint plus multiple dataset-specific decoders is documented; general-purpose assay transfer is not. [1–2] |
| Better than mean shift in all 32 settings | Reported Pearson Δ point estimates support that claim within the authors’ protocol. Effect size varies; this review did not rerun it. [1,4] |
| Nearly 50% more biological signal | 48.9/32.7 − 1 is about 49.5% relative improvement in normalized recovery. It is not a universal biological success rate. [4–5] |
| Lightweight enough for a workstation GPU | Launch claim, not a measured hardware guarantee here. Total stored parameters and long generation still consume substantial memory/time. [2–5] |
| Filtering protects privacy | The card describes sensitive-data filtering, not a differential-privacy guarantee or a verified resistance to memorization/re-identification. [1] |

## Architecture and Modalities

| Component | Public evidence |
|---|---|
| Backbone | Gemma4ForCausalLM, gemma4_text, dense (enable_moe_block=false), BF16; metadata names google/gemma-4-E4B-it as base. [2–3] |
| Size | Card rounds to 8B total/4.5B effective; Hub safetensors metadata lists 7,730,531,370 parameters. Effective parameters are not resident weight count. [1–2] |
| Attention | 42 layers; repeated five sliding-attention layers then one full-attention layer; window 512; per-layer embedding dimensions and proportional RoPE appear in config. [3] |
| Vocabulary | 282,240 configured tokens; report adds 19,881 human protein-coding gene tokens. [3–4] |
| Modalities | Text gene/condition serialization; audio/image token IDs are null. Base-family capabilities should not be attributed to this checkpoint. [1,3] |
| Reconstruction | Dataset-specific MLP, baseline profile and training-derived mean deltas; ranked signed outputs retain order. [1] |

**Documentation discrepancy:** the card advertises 16K context; config.json sets max_position_embeddings=131072. The report describes 16,384-token training packing. Treat 16K as the documented task context, not proof that useful 128K inference has been validated. The card also describes unified keys/values while config has attention_k_eq_v=false; without inspecting the implementing library, that prose/config relationship is unresolved. [1,3–4]

A subtle output-label issue deserves attention: the card calls reconstructed differences “LFC,” but its example returns predicted_expr − ctrl_expr after log1p preprocessing. That transformed-expression difference is not automatically a conventional raw-expression log2 fold change; preserve the exact preprocessing and metric definition. The parser drops unknown genes; absent residuals fall back to baseline. Sparse generation therefore constrains ranking over ungenerated genes, a limitation acknowledged in the report. [1; 4, §4]

## Training Data and Provenance

The card lists CZ CELLxGENE/Human Cell Atlas and scBaseCount (including 24 species) for transcriptomic pretraining, plus WikiCrow gene descriptions. Its fine-tuning inventory is Tahoe-100M, SciPlex 3, EmeraldBay, LINCS L1000; Norman CRISPRa, Nadig/Replogle CRISPRi and Virtual Cell Challenge; Parse PBMC, Dong PBMC and TISCH2 clinical cohorts. Bulk L1000 and single-cell assays are not interchangeable. STRING-based gene context is described in the report. [1; 4, M.1–M.2]

These are creator disclosures, not an independent audit of corpus counts, consent, quality, demographic coverage or dataset licensing. The report gives original dataset accessions and sources, but this review did not retrieve data. Public availability does not erase patient-data governance or transfer dataset rights through the model’s Apache license. Training coverage is concentrated in cancer cell lines and immune cells; broader tissue and disease generalization remains insufficiently characterized by the authors’ own account. [4, §4, Data availability]

## Evaluation Methodology and Generalization

The report distinguishes unseen perturbation/context pairs from unseen perturbations, mechanisms, cell contexts, donors and gene combinations. It harmonizes chemical identities, gene targets and contexts across co-trained datasets to reduce cross-dataset leakage. It discloses three cross-screen gene-symbol exceptions involving different perturbation modalities and an exclusion sensitivity check (0.495 versus 0.493 in the affected Norman setting). An author-run n-gram/edit-similarity overlap check reports zero overlap with Gemma 4 pretraining; that is not an independently audited proof against every kind of biological or semantic overlap. [4, M.2.3]

The precise M.3.3 definition of Pearson Δ is correlation across measured genes between predicted and observed population-mean shifts from control. Earlier report prose loosely associates it with DEGs, so the methods equation is the better reference. Correlation alone does not establish calibrated absolute effects, causal mechanism, functional activity or utility in a different assay. The report also includes DEG R², rank/direction metrics, overlap and distributional metrics. [4, §§2.2, M.3.3]

Representative card values (CellGemma versus mean shift): Tahoe unseen perturbation 0.56 ± 0.02 versus 0.26 ± 0.02; L1000 unseen cell line 0.15 ± 0.01 versus 0.13 ± 0.01; TISCH cross-study 0.28 ± 0.02 versus 0.05 ± 0.01. Appendix tables describe means and standard errors over held-out perturbation/context pairs; these are not patient confidence intervals or proof every small difference is significant. [1; 4, Appendix benchmark tables]

Comparators include C2S-Scale 27B, scGPT, STATE/Tx1 encoders with prediction heads, TxPert, GEARS, MLP, Rhaister and mean shift. The authors retrain applicable methods on common partitions and a shared gene vocabulary, freezing designated upstream encoders. Their Benchmark Score assigns zero to unsupported settings, blending capability coverage with accuracy; Normalized Recovery uses empirical split-half ceilings on supported tasks. Prefer shared-split comparisons over sweeping aggregate rankings. [4, §§2.1–2.2, M.3]

Clinical-cohort benchmarks are also limited: within-study TISCH reserves 30% of cells in 11 training cohorts, whereas cross-study holds out nine cohorts. A within-study cell split is not equivalent to independent unseen-patient prospective evaluation. Neither split constitutes a diagnostic or therapeutic trial. [4, M.2.3]

## Resources and Operational Fit

The published example uses Transformers, PyTorch, Accelerate, safetensors and huggingface_hub (also importing NumPy). It samples at temperature 0.7 with up to 8,192 new tokens, so reproducible evaluation needs pinned software/revision, controlled seeds and repeated-sampling analysis. Config records transformers_version=5.18.0.dev0; compatibility with any particular installed release was not tested. [1,3]

Arithmetic from the API parameter count gives approximately 15.46 GB (14.40 GiB) for BF16 parameter storage alone. This excludes caches, activations, allocation overhead, tokenizer, decoders and potentially additional stored tensors; it is not a minimum-VRAM recommendation. Quantized memory/accuracy, CPU throughput and workstation latency were not measured. The report’s inference-cost analysis uses a standardized FLOP estimate at 1,000 generated gene slots, not wall-clock deployment benchmarks; reported training used 512 TPU v5p chips. Do not confuse inference affordability with affordable reproduction of training. [2; 4, M.1, A.3.1]

For an eventual research pilot, compare against matched mean shift and simpler models first, keep baseline/decoder/preprocessing paired, and validate on a genuinely held-out assay with uncertainty and laboratory follow-up. The card explicitly says new assays with different technology or normalization require decoder retraining. No installation or pilot was performed in this review. [1,4]

## Licensing, Privacy and Misuse

Apache-2.0 permits reuse and modification subject to license, notice and change-marking obligations, with patent provisions and warranty disclaimers. The public file listing contains no standalone LICENSE entry; the card and metadata link the full Apache text. Gated=false describes current Hub metadata, not proof of every possible download path or downstream dataset permission. The model card’s research-only/no-clinical-use guidance is a safety boundary; do not misdescribe it as a custom Apache field-of-use restriction. [1–2,6]

Local inference can avoid sending profiles to a hosted service, but does not itself anonymize transcriptomic data or secure logs, backups and collaborators. Do not upload sensitive patient profiles to public demos; assess consent, access controls, retention, re-identification risk and applicable regulation separately. No sensitive input was used here. The card says no conversational alignment or dialogue moderation was applied. Gene-only output is not a biological misuse safeguard: downstream interpretation and experimental access still need institutional oversight and application-specific safety review. [1,5]

## Strengths

- Strong empirical baseline is part of the architecture, not merely a weak comparator.
- Report documents holdout harmonization, coverage penalties, noise ceilings and important failure boundaries.
- Public pinned card/config and ungated metadata make the documented release inspectable without account access.
- Narrow prospective laboratory evidence is more informative than benchmarks alone, while still remaining preclinical and creator-reported. [1–5]

## Gaps & Limitations

No independent performance, privacy, safety or biological replication was conducted. The report is a launch preprint, not independently verified peer review. Source code, complete training artifacts, weights and datasets were outside scope; the released example does not itself reproduce the full paper pipeline. Model/card configuration discrepancies, cross-assay calibration, sparse-output ranking, stochastic generation and limited biological coverage all matter before deployment. No benchmark should be converted into a claim of clinical validity. [1–5]

## Sources and Verification Record

1. [Pinned model card](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md), including example, benchmark, intended-use and safety sections. Anonymous page and raw card returned HTTP 200.
2. [Anonymous model metadata](https://huggingface.co/api/models/google/cellgemma-e4b): exact SHA, timestamps, gating, parameter count and file listing. Mutable snapshot retrieved 2026-12-03.
3. [Pinned configuration](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/config.json), inspected as text, not executed.
4. [Predicting Transcriptional Responses to Diverse Perturbations with CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf), Wang, Mahmoudieh et al., 2026-12-01. Targeted reading of methods, evaluation, limitations and laboratory-results sections; not a full independent experimental audit. PDF SHA-256: `2f2e085527f7a0a925aa0cc0222b9aecd1cfa3628cf0afda2b332fe3b2c801ff`.
5. [Google launch announcement](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/), Shekoofeh Azizi and Joelle Barral, 2026-12-01. Creator commentary, not independent corroboration.
6. [Linked Apache-2.0 text](https://gemma.ai/resources/apache-2/); [official model-card documentation](https://gemma.ai/models/cellgemma/model-card/).

Canonical source deduplication found no existing matching review in the public review collection, README or repository research index. Artifact checks cover citation destinations, public-only content, HTML structure/template integrity and a task-only diff; no model tests were run.

---

**Attribution:** Google DeepMind, CellGemma E4B model card and release (Apache-2.0 as declared); report authors credited above. This review is independent analysis, not endorsement or medical advice.
