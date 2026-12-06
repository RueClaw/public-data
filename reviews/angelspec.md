# AngelSpec (Tencent/AngelSpec)

**Repo:** https://github.com/Tencent/AngelSpec
**License:** Apache-2.0 for AngelSpec; MIT/Apache third-party components and separate model/data terms.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** 9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee, main; package version 0.2.0; repository-wide static sampling of training, models, inference, transfer, checkpointing, configs, tests and docs.
**Verification:** Static inspection only. No installs, source execution, model/data downloads beyond repository contents, GPU tests, accounts or service probes.
**Stack:** Python 3.11+, PyTorch/FSDP2, Ray, Mooncake, vLLM; optional SGLang/Hugging Face and TileLang.
**What it is:** Tencent Hunyuan AI Infra's distributed framework for training speculative-decoding draft models—not a specification language, coding agent, or standalone production inference server.

---

## Verdict

⚠️ **Interesting — serious training infrastructure, not a drop-in acceleration guarantee.** Target KV/index reuse is a compelling long-context design and the repository includes meaningful correctness and recovery tests. Deployment remains model- and engine-specific: published GLM drafter/config differences, unfinished serving integrations, permissive execution paths and lint-only CI make a pinned, isolated qualification run essential before adoption.

## What It Is

AngelSpec trains seven named draft families, including autoregressive MTP/Eagle3 and block-parallel DFlash/DFly/DFly2. A frozen target supplies hidden states and attention information while separate GPU workers optimize a smaller drafter. Draft quality improves the chance of accepting a token prefix; final output correctness still depends on the serving engine's verifier. [1][2]

DFly2's distinctive proposal is to reuse both a sparse target's existing KV latents and its selected context indices rather than maintain and scan a separate draft cache. The advertised constant cost concerns bounded **draft context attention**; it does not make target verification, prefill, training, total memory, or wall-clock latency constant. “Zero extra KV” is not zero draft weights, activations, temporary buffers or infrastructure. [1][3]

## Stack

| Layer | Tech / boundary |
|---|---|
| Training | PyTorch FSDP2/DCP, configurable losses and optimizers, Ulysses sequence parallelism |
| Orchestration | Ray actors, inference manager, separate inference/training GPU groups |
| Transfer | Mooncake tensor store over TCP or RDMA |
| Target engines | vLLM first-class; SGLang and Hugging Face documented as community tiers |
| Kernels | FlexAttention/SDPA and optional TileLang sparse-attention kernels |
| State / observability | Filesystem checkpoints, caches/dumps, optional W&B and SwanLab |

## Key Features

### Sparse target reuse, not seven independent engines

The DFly2 class is a thin DSpark subclass with changed defaults; capabilities live in shared draft attention, target adapters, configuration and trainers. This is useful reuse, not evidence that every advertised model has an equally complete serving path. The GLM recipe at this SHA is five layers, while the released model card describes three. An open PR reports the released MoE/mHC checkpoint cannot be loaded correctly without additional changes; its claimed fixes are not part of this review's SHA. The mismatch is independently visible; the full loading failure remains an upstream report, not a reproduced result. [3][4][5]

### Correctness-oriented masking and objectives

The MTP mask combines causality, key validity and document identity; sparse-index range construction rejects holes in a supposedly contiguous valid document span. Tests check forbidden-input gradients, packed-document parity, padding and backend agreement—better evidence of intent than shape tests alone. None were executed here. [6]

Acceptance-oriented training is still a surrogate. The greedy OPD loss uses student probability at the teacher argmax and prefix products, alongside separate hard argmax-hit metrics. That is not itself stochastic rejection sampling or a proof of output-distribution equivalence. Inference evaluation obtains vLLM counters and computes mean accepted length as **1 + accepted tokens / draft rounds**, including the bonus token. Per-dataset means are averaged equally, and evaluation can return an empty result on failure; missing metrics must not be read as success. Lossless serving requires correct proposal probabilities, rejection/residual sampling, cache rollback, positions and masks in the actual engine. This static review does not certify those invariants end to end. [7]

### Recoverable training, with explicit limits

Checkpointing saves model, optimizer and LR scheduler separately through DCP, then rank-zero Torch/CUDA RNG state and metadata; the latest-step pointer and metadata use temporary-file replacement. Frozen target embeddings are deliberately omitted and reloaded from the current target. This makes exact target pinning part of reproducible recovery. [8]

There are useful optimizer-remapping and resume tests, but recovery is not a fully transactional snapshot of a distributed job. Files are written into the final iteration directory, “complete” enumeration checks for a model directory rather than a validated manifest, and missing/incompatible optimizer state can fall back to fresh optimizer state with warnings. A missing root tracker starts from scratch; an explicitly selected iteration without model data raises. The shown save path records rank-zero RNG rather than a per-rank Python/NumPy/Torch state bundle. Do not infer bitwise replay or power-loss durability from the atomic pointer alone. The inference manager also quarantines/requeues failed work, but no fault injection was performed. [8][9]

## Architecture

The entry/config layer selects trainers and engines; Ray coordinates frozen-target inference and FSDP training actors. Captured tensors pass through Mooncake rather than repeatedly serializing all features through the controller. Model wrappers implement training objectives, shared draft modules implement architectures, target adapters recover model-specific attention state, and exporters turn sharded checkpoints into serving formats. [2][10]

This buys scaling independence at the cost of more failure domains: CUDA/driver compatibility, engine internals, Ray placement, network buffers, target tensor layouts and export naming. The package registers a vLLM runtime-patch plugin, so installing it affects engine startup behavior; it is not merely a passive weight file. Many dependencies are unpinned, and the declared vLLM lower bound is much broader than the recent sparse-model recipes actually require. [11]

## Benchmarks: claims and evidence

The README reports both acceptance and speedup, which should not be conflated. For Hy4 flash's long-context average, it claims **3.06× decoding but 2.12× end-to-end**; GLM MemAgent is **2.20× decoding but 0.98× end-to-end**. Thus even the authors' results do not support universal application speedup. [1]

The DFly2 paper's §5.1 improves the methodological picture: NVIDIA **H20** GPUs unless noted, matched three-layer MoE baselines within 2% of model size, the same data/steps and three-epoch, batch-256, 32K-sequence training recipe. All methods draft five tokens; accepted length is measured on TP8 and averaged over the last three runs. Speedups use concurrency one, separate TP8 prefill/decode instances for DeepSeek/GLM and one TP8 instance for Hy4 flash. The higher-concurrency DeepSeek sweep is a different DP8×TP1/EP8 setup; its 64K workloads use eight prefill instances per decode instance. Those are material resources, not a single-device benchmark. [12]

Strengths: matched retraining, a windowed DFlash control, two temperatures, long/agentic workloads and explicit separation of decoding from end-to-end speed. Limits: author-run results, hardware/engine sensitivity, no independently reproduced runs here, and no confidence intervals or complete immutable environment/raw-run bundle established by this review. The public source's GLM config/released-weight mismatch further complicates reproducing the paper directly from main. Treat acceptance as workload-specific, not throughput or quality assurance. [1][5][12]

## Supported Hardware, Models and Integration Limits

- Documented host target: Linux, CUDA 12.4+, NVIDIA GPUs; the quickstart uses eight GPUs (four inference/four training). TCP is available on a single node, RDMA is expected for the multi-node examples. This is not documented as a CPU, Apple Metal or ROCm deployment path. [13]
- Configs cover Qwen3/3.5 and additional Qwen variants, Hy3/Hy4, DeepSeek-V4.1-Flash and GLM-5.3-Flash. Presence of a recipe is not independent validation of every architecture/backend combination. [1][3]
- Sparse recipes need TileLang and recent model-capable vLLM. Documentation names vLLM 0.34.0 for several targets and a later build for Hy4 flash, with tested commit prefix 5790aa815; pyproject merely says vllm>=0.18.0. Match CUDA wheels, driver, compiler and engine deliberately. Installation docs recommend a SGLang extra that is absent from this pyproject's extras—a documentation/package mismatch. [11][13]
- Docs describe Hy4 target-checkpoint packing and explicitly call DeepSeek/GLM DFly2 serving “coming soon.” Public PR #25 proposes a separate Hy4 MoE vLLM plugin and says end-to-end serving is unverified; that proposal is not included support. [3][14]

## Security, Execution and Privacy Boundaries

**Use only trusted model code and checkpoints.** Although configuration includes false defaults for remote-code trust, config/tokenizer helper paths explicitly pass trust_remote_code=True. A global “false means no third-party Python” assumption is unsafe. Trainer/cache/debug paths also use torch.load(weights_only=False), so malicious pickle-capable artifacts are an execution risk. No exploit was attempted. [15]

**Treat the cluster as privileged infrastructure.** Mooncake helper defaults bind its HTTP service on all interfaces, and Ray launches executable workers. The inspected application paths do not establish an authenticated, encrypted multi-tenant boundary. Keep control/store ports on a restricted network, apply host/network access controls and avoid presenting the training stack as a public inference API. This is a deployment-boundary assessment, not a claim that every dependency lacks security features. [16]

**Local inference is not automatically private.** Hidden states, token IDs, datasets, training dumps and caches can contain sensitive information. Optional W&B/SwanLab integrations send configuration/metrics when enabled; inspect logging options, model/data fetches, retention and egress before using confidential training material. No outbound telemetry or data leakage was observed because the source was not run. [17]

## Licensing and Reuse

The actual LICENSE grants Apache-2.0 to AngelSpec with third-party exceptions: EAGLE/Transformers are listed under Apache-2.0 and SpecForge/DeepSpec/TorchSpec under MIT; TorchSpec points to further third-party notices. Preserve licenses, attribution, notices and change notices where required. GitHub labels this combined file “Other,” which is not proof of a proprietary core license. [18]

The inspected GLM DFly2 model card declares Apache-2.0 but requires the GLM target. That card does not establish blanket permission for all Tencent/DeepSeek/GLM/Qwen targets, other checkpoints, bundled evaluation prompts or external training datasets. Audit the exact model revisions and dataset provenance separately; no complete transitive dependency/model/data license audit was performed. No source code or model assets were extracted into this review. [5][11][18]

## Maturity, Tests and Verification

At retrieval the anonymous GitHub API reported 491 stars, 44 forks, 10 open issues/PRs combined, and last push 2026-11-27. The releases endpoint returned no GitHub releases despite README/package v0.2.0 naming. Popularity is not a quality gate. [19]

The repository contains a substantial targeted test suite: masks/gradient parity, checkpoint resume, exports, sequence packing, sparse kernels and inference fault handling. GPU parity tests have environment-dependent skips. The only checked-in GitHub Actions workflow is pre-commit lint/format/static checks, not pytest or distributed GPU integration. Test presence is positive; passing CI is not evidence that these algorithms or released weights work end to end. [20]

Review verification was limited to public acquisition, revision pinning, static source/doc/manifest inspection, public paper/model-card comparison and artifact checks. No package install, import, source test, training, serving, model/dataset download or benchmark execution occurred. The technical paper and public issue/model pages are supplemental retrieval-date evidence, not part of the pinned repository revision.

## Comparison

| Option | Better fit / tradeoff |
|---|---|
| AngelSpec | Researchers/operators training several draft families, especially sparse-target reuse; highest model/engine qualification burden |
| [TorchSpec](https://github.com/lightseekorg/TorchSpec) | Compare the upstream disaggregated training foundation when AngelSpec-specific architectures are unnecessary; do not assume fork compatibility |
| [SpecForge](https://github.com/sgl-project/SpecForge) | Compare a draft-training toolkit centered on its own supported model/serving matrix rather than assume interchangeable recipes |
| [vLLM](https://github.com/vllm-project/vllm) / [SGLang](https://github.com/sgl-project/sglang) | Prefer already-supported speculative serving with compatible existing weights when the goal is deployment, not training new drafters |

These are architectural alternatives, not freshly benchmarked substitutes.

## Self-Hosting Notes

Before spending GPU time, pin source, target/draft revisions, drivers and the exact serving-engine build; reconcile recipe/weight architectures and export keys. Use an isolated environment with no unrelated credentials, restrict cluster ingress, disable unneeded trackers and define cache/checkpoint retention. Qualify the smallest supported training/export/serve path, then compare output parity, accepted length, time-to-first-token, inter-token latency, end-to-end throughput and memory under the intended concurrency. Exercise interruption/resume and inspect fallback warnings before trusting long jobs. None of those operational checks was performed for this static review.

## Evidence

[1]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/README.md "README, product and benchmark tables"
[2]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/docs/concepts/disaggregated_architecture.md "Architecture"
[3]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/docs/concepts/dfly2.md "DFly2 design and serving limits"
[4]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/models/draft/dfly2.py "DFly2 shared implementation"
[5]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/config/dfly2_glm53_flash_draft_config.json "GLM recipe"
[6]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/tests/test_attention_mask_correctness.py "Mask correctness tests"
[7]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/inference/engine/eval_engine.py "Engine-native acceptance"
[8]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/training/checkpoint.py "Checkpoint implementation"
[9]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/controller/inference_manager.py "Inference recovery"
[10]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/docs/basic_usage/checkpoint_conversion.md "Checkpoint conversion"
[11]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/pyproject.toml "Package dependencies/plugin"
[12]: https://arxiv.org/html/2611.34776v1#S5 "DFly2 paper §5"
[13]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/docs/get_started/installation.md "Installation requirements"
[14]: https://github.com/Tencent/AngelSpec/pull/25 "Proposed Hy4 serving plugin"
[15]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/config/utils.py "Remote-code helpers"
[16]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/transfer/mooncake/utils.py "Mooncake service setup"
[17]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/utils/wandb.py "W&B integration"
[18]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/LICENSE "Actual license"
[19]: https://api.github.com/repos/Tencent/AngelSpec "Public metadata"
[20]: https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/.github/workflows/lint.yml "CI workflow"

Additional direct evidence: [GLM model card](https://huggingface.co/AngelSlim/GLM-5.3-Flash-DFly2-B6), [open GLM compatibility PR #24](https://github.com/Tencent/AngelSpec/pull/24), [greedy OPD objective](https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/models/ops/dfly_opd_loss.py), [sparse-index validation](https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/models/ops/sparse_indices.py), [unsafe checkpoint loading](https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/angelspec/training/trainer.py#L550), [resume tests](https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/tests/test_checkpoint_resume.py), [GPU parity tests](https://github.com/Tencent/AngelSpec/blob/9f11dd0450c44ec5a0a7c18eb35f8a8565fb52ee/tests/test_tilelang_dsa_parity.py), [releases endpoint](https://api.github.com/repos/Tencent/AngelSpec/releases). Supplemental public pages retrieved 2026-12-06 UTC.

---

**Attribution:** Tencent Hunyuan AI Infra team / Tencent/AngelSpec; Apache-2.0 with documented third-party licenses. Analysis is independent; benchmark claims belong to the authors.
