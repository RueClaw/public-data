# HorizonKV (ashhart/HKV)

**Repo:** [ashhart/HKV](https://github.com/ashhart/HKV) · [Interactive guide source](horizonkv.html) (save and open offline)<br>
**License:** [MIT](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/LICENSE) — retain copyright and permission notices in copies or substantial portions. Models and dependencies have their own terms.<br>
**Reviewed:** 2026-12-27 UTC · source updated 2026-12-26<br>
**Revision:** [d710a7cc35360f8bf12a35a313c41e9d834de11a](https://github.com/ashhart/HKV/tree/d710a7cc35360f8bf12a35a313c41e9d834de11a) · package 0.2.1<br>
**Verification:** Static sample of README, packaging, adapters, core MLX paths, tests, benchmark drivers and selected JSON results. Checked public configuration and dependency source, not weights. No upstream installs, tests, inference, performance runs or server probes.<br>
**Stack:** Python, MLX/Metal, NumPy, Transformers, optional PyTorch and experimental vLLM integration.<br>
**What it is:** A cache for running frozen language models when the weights fit but attention history does not.

## Verdict

⚠️ **Interesting for controlled long-context experiments on memory-constrained Macs.** The best reason to try it is to fit a longer working session, not to make an already-fitting model faster. The strongest example trades about half the prompt-processing speed for a large reduction in peak memory. Keeping a fact on disk doesn't mean the next token can attend to it. Avoid relying on this for exact recall, transparent model substitution or unattended shared serving.

## What It Is

A transformer keeps keys and values (KV) from earlier tokens so later queries can use them. HorizonKV keeps recent state nearby and stores selected older history in an archive called L4. An index helps choose what to read back rather than transferring the entire prefix. No retraining is required.

The key distinction is **storage, selection and reuse**. A record may never enter L4. Even if it does, a fixed candidate budget may exclude it. Even if the new query would rank it first, decode may reuse the last selection. Those failures call for different fixes: increase coverage, revisit ranking, or shorten the refresh interval.

## Stack

| Layer | What to verify |
|---|---|
| [Package](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/pyproject.toml) | Python ≥3.10. MLX and mlx-lm are conditional on Darwin arm64. NumPy, Transformers, Datasets and Hub are base requirements. The CUDA extra adds Torch, not a vLLM deployment. |
| [Apple constraints](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/constraints-apple-silicon.txt) | Much narrower than the package floors: MLX 0.33.0, Transformers 5.27.1 and a development mlx-lm commit. Not a full environment lock. |
| [Entry points](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/__init__.py) | Optional imports gate available APIs. Check the actual family, wrapped layers and cache types rather than treating a successful import as support. |

## Key Features

### What 501.9× measures

The [public model configuration](https://huggingface.co/mlx-community/Qwen4-35B-A3B-4bit-text/blob/a273992c21ffb7ce7fdfd67c360a6497d5bb364f/config.json) specifies 1,048,576 positions, ten full-attention layers among forty, compression ratio four and indexer budget 2,048. This is a native-length example, not a context extension. The [stock counter](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/42_eval_qwen4_35b_1m.py#L129-L138) includes KV and indexer subcache state. The [HKV counter](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1546-L1576) adds hot and live decode arrays, then counts linear state separately.

Author's [stock result](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase8_qwen4_35b_stock_1m_receipt.json) and [HKV result](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase8_qwen4_35b_1m_receipt.json), described as M5 Max, 128 GiB unified memory:

| At 1,048,576 tokens | Stock | HKV | Reading |
|---|---:|---:|---|
| Full-attention cache | 25 GiB | 51.01 MiB | 25 × 1,024 / 51.01 ≈ 501.9. Stock after prefill versus HKV at first probe, not synchronized peaks. |
| Peak MLX memory | 57.595 GiB | 30.971 GiB | About 46.2% lower, not 502× lower. |
| Prefill | 554.3 tok/s | 276.1 tok/s | About 0.50×; HKV took 3,797 seconds. |
| Planted answers | 8/8 | 8/8 | One repeated-text document, substring hits. Not a distribution of real tasks. |

HKV's rounded 10.07 + 40.95 MiB components differ from the separately rounded sum by 0.01 MiB. Add 61.55 MiB linear state for roughly 112.56 MiB cache, not counting weights or workspace. The receipt also reports 10.713 GiB SSD and 35.38 GiB post-probe process footprint. Don't add unified-memory counters together or substitute stock RSS for footprint.

### Faster only under a different schedule

The [HKV loop](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/42_eval_qwen4_35b_1m.py#L555-L598) warms up, resets refresh counts and starts from token ID 42. At every-step refresh, 64 / 5.05 s ≈ **12.7 tok/s**. At intervals 16 and 32, 256 steps take 5.01 and 4.53 s (**51.1 and 56.5 tok/s**), with 16 and 8 refreshes per layer. Active KV barely moves (50.14 to 50.05 MiB); at interval 32 median latency is 14.9 ms but p99 is about 82 ms.

The [stock loop](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/42_eval_qwen4_35b_1m.py#L824-L851) reports **36.4 tok/s** across answers of at most 15 timed steps each, extracting scalar tokens. Even the closest cadence comparison is not a matched sustained run. The 60.5 HKV short-probe number is also not sustained throughput. None of these timings measures quality at each cadence.

[Session replay](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/42_eval_qwen4_35b_1m.py#L650-L678) took 5.81 s to save, 17 ms to open and 623.4 ms to first token after open (640.5 ms total including intervening work). Weights stayed resident. The [table's](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/README.md#L104-L113) 31m45s stock re-prefill is not a timed stock cache reload; dividing tokens by the reported rate gives about 31m32s. Compare equivalent saved prefixes before pricing a restart.

### What quality testing actually says

- [Strict scoring](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/44_eval_groundbreaking_proofs.py#L107-L174) at interval 16 uses just 256 evaluation tokens per length. At 65,536 the [result](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase9_groundbreaking_receipt.json) gives PPL 5.357 → 5.278 (about −1.47%), yet KL 0.04458 nats and 90.23% top-1 agreement: roughly 25 changed choices. Not evidence of better quality or million-token parity.
- [Code lookup](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase9_coding_agent_qwen4_64k_receipt.json) targeted 65,536 tokens but records 65,606 per mode. Stock/HKV/rotating scored 10/9/0 of 12; HKV matched all six single-file cases but got three rather than four multi-hop. [Grading](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/45_eval_coding_agent.py#L396-L414) requires regex matches, not compiling, patching or running a test suite.
- [Legacy Qwen3 MoE](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/README.md#L187-L204) reports 0/8 streaming versus 8/8 layerwise at 256K. The [saved layerwise row](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase9_groundbreaking_receipt.json) records 298.4 tok/s. Don't transplant its recall to streaming or combine it with GPU-only speed. Earlier [dense GQA results](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/README.md#L205-L210) used profiles and a learned gate, not today's uncalibrated defaults.

## Architecture

**Patch before allocating caches.** [MLX attach](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/attach.py#L169-L367) mutates attention modules and replaces the instance cache factory. GQA detection skips marked local/sliding, non-attention and softcapped layers; skipped slots use original or fallback caches. Check their memory separately. Qwen4 wraps full layers, leaves linear state intact and [asserts batch one](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1221-L1236). [Torch MLA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/torch_mla.py#L3592-L3717) separately wraps matching DeepSeek-style projections and model forward, returning a session. Closing a cache is not unpatching. Use a fresh model for the baseline.

**Load order matters.** The [Python example](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/README.md#L32-L50) loads before attaching. The model declares qwen4_moe, while the pinned [mlx-lm mapping](https://github.com/ml-explore/mlx-lm/blob/bd0c171d51c5791b9640688ae23b915cf3fdf4b5/mlx_lm/models/__init__.py#L19-L49) lacks that alias and the [indexer](https://github.com/ml-explore/mlx-lm/blob/bd0c171d51c5791b9640688ae23b915cf3fdf4b5/mlx_lm/models/qwen4_exp/layers.py#L170-L211) lives under qwen4_exp. Unlike the snippet, the [benchmark](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/42_eval_qwen4_35b_1m.py#L43-L52) calls [registration](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1472-L1482) first. Verify resolution before counting on the snippet; this is a static compatibility concern, not an observed load failure.

**Coverage is not automatic.** With no disk directory L4 uses RAM. The [default mask](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/attach.py#L149-L177) selects roughly half of GQA layer/group pairs around 55% depth; [the CLI agrees](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/cli.py#L551-L558). The [engine](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/engine.py#L1294-L1316) spills only where an archive exists. A missing group cannot retrieve discarded entries. Compare full coverage explicitly; expect more storage and reads. Byte counters alone don't show what was lost.

**Ingestion changes later keys.** [Streaming GQA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/gqa_cache.py#L440-L469) can consult cold history, but a missed token changes hidden states passed to deeper layers. [Layerwise GQA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/engine.py#L1603-L1650) and [MLA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/mla.py#L1965-L2015) instead process full causal context one layer at a time before spilling. This trades growing transient state for less accumulated drift; it's not the ordinary attach path, nor a guarantee of exact later decode. The [older MLA timing](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/README.md#L140-L153) predates a long-chunk behavior change.

**Quantization and ranking are separate approximations.** The [GQA archive](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/l4_archive.py#L1198-L1306) ranks int8 blocks using extrema and midpoint signals, then expands hits by document position. A bound on quantized keys doesn't preserve original precision or guarantee a fixed shortlist. Optional branch-and-bound reports certification status, not exact dense attention. The [single-group simulation](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase9_groundbreaking_receipt.json) found 85.99% top-32 recall and 34.33% attention mass; 2,369,384 bytes × 256 ≈ 578.5 MiB. That's extrapolation, not an end-to-end comparison with the real ShadowKV runtime.

Qwen4 uses its own [four-token index and super-box path](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1156-L1220). Multi-token prompts score causally per query, not losslessly: archived KV is still int8. Single-token refresh beyond 400 super-boxes (about 102K tokens) shortlists up to 256; [reuse](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1296-L1336) adds recent tokens without reranking old ones. Every-step refresh removes staleness, not candidate misses.

**Bounded active KV is not bounded total memory.** At fixed budgets, model and batch, cold files grow with token count T and refresh scans with block count T/B. [Chronological disk GQA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/l4_archive.py#L1816-L1843) can report zero live cold host bytes at block boundaries, excluding staging. Unordered L2 evictions add 8 bytes per archived token **per affected group** for position-to-row mapping, before spare capacity. [Linux cache advice](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/l4_archive.py#L72-L101) is not proof of zero OS caching or direct device traffic.

## Comparison

| Need | Prefer | Tradeoff |
|---|---|---|
| Exact stock behavior or repeated shared prefixes that fit | [MLX-LM prompt files](https://github.com/ml-explore/mlx-lm/blob/bd0c171d51c5791b9640688ae23b915cf3fdf4b5/README.md#L201-L235) | Avoid sparse selection; budget restored state. |
| Only recent context matters | MLX-LM rotating cache | Simpler fixed window; discarded history is gone. |
| Old facts sometimes matter and full KV won't fit | HKV with measured coverage and cadence | SSD capacity, refresh tails and possible misses. |

The [in-tree Torch receipt](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/reports/phase9_torch_mla_610k_cpu_receipt.json) is one CPU layer, 610K synthetic latent positions, no transformer compute. Its selected payload excludes index scans. [Issue 11](https://github.com/ashhart/HKV/issues/11) adds a public GB10 CUDA report at this revision: 480/480 planted hits across 60 layers, synthetic restore checks and two reported Torch test failures with Transformers 5.15.1. This is real-hardware testimony, not independent replication here or a serving benchmark. The [vLLM connector](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/vllm_connector.py#L12-L48) has a standalone contract fallback; default full restore fills the external slice of paged KV, not a permanently sparse GPU cache. Demand reads require explicit opt-in and a compatible attention consumer. No live multi-GPU result established.

## Self-Hosting Notes

- [Generic MLX persistence](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/attach.py#L438-L488) handles disk Qwen4 and MLA, not GQA. [Qwen4](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L1578-L1710) copies cold prefixes, syncs and replaces files individually, then publishes metadata. Use a new directory per snapshot: file replacement isn't a transaction across an overwritten set. Reload uses a read-only base with a [growing RAM overlay](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/palimpsest/mlx_x0/qwen4_hkv.py#L556-L565). [MLX MLA](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/mla.py#L2242-L2317) checks lengths but reopens files read/write. Don't share a writable continuation between workers. [Torch persistence](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/torch_mla.py#L2834-L2899) is separate.
- Lower-level model ID or fingerprint comparisons are optional; generic load doesn't supply expected identity. Bind model revision, tokenizer, adapters, geometry, prefix and owner externally. Treat saved state as private prompt-derived data: trusted directories only, restricted access, encrypted storage, quotas and expiration. Close scratch caches in cleanup paths; empty-directory pruning is best effort and saved copies need separate deletion.
- [Serve](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/cli.py#L397-L423) delegates to mlx-lm.server with [loopback default](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/cli.py#L588-L593). The [load hook](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/horizonkv/sitehook/sitecustomize.py#L76-L110) can warn and continue without attaching. Verify coverage before accepting work. Keep local; the pinned [server origin default](https://github.com/ml-explore/mlx-lm/blob/bd0c171d51c5791b9640688ae23b915cf3fdf4b5/mlx_lm/server.py#L1951-L1955) is wildcard. Restrict origins, authenticate separately, isolate tenants and cap prompt size, concurrency and disk use before any shared access.

## Evidence limits

[GitHub metadata](https://api.github.com/repos/ashhart/HKV) at review: 363 stars, 37 forks, ten open items including pull requests; [tags](https://api.github.com/repos/ashhart/HKV/tags) and [releases](https://api.github.com/repos/ashhart/HKV/releases) returned empty lists. Version from the manifest, not a release tag. No Actions workflow in this tree. [Tests](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/tests/test_horizonkv_universal.py) address causality, snapshots and unordered eviction; their presence is not a pass result.

The [receipt checker](https://github.com/ashhart/HKV/blob/d710a7cc35360f8bf12a35a313c41e9d834de11a/scripts/verify_receipts.py#L35-L101) includes arithmetic and README substring checks, not universal cell validation or reruns. I matched the recorded source integrity prefixes for the KL and coding drivers and their listed modules. The 1M HKV provenance says unknown Git SHA; stock lacks equivalent provenance. The pin identifies the evidence reviewed, not necessarily the exact code run. I did not audit every legacy row, kernel or platform.

**Decision test:** compare equal-length stock and HKV runs on the same forced tokens, then free responses after topic switches. Record misses, p99, process footprint, disk traffic and restart time against saved stock state. Prefer stock if it fits and those tradeoffs don't pay.

**Attribution:** Ash Hart, [ashhart/HKV](https://github.com/ashhart/HKV), MIT.
