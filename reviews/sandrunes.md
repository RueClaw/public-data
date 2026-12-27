# SandRunes (KyaniteLabs/SandRunes)

**Repo:** [KyaniteLabs/SandRunes](https://github.com/KyaniteLabs/SandRunes) · [Interactive guide source](sandrunes.html)<br>
**Reviewed and retrieved:** 2026-12-27 UTC · **Revision:** [1cca6d5e4820a75f3544685b6ab3140bdba17a08](https://github.com/KyaniteLabs/SandRunes/commit/1cca6d5e4820a75f3544685b6ab3140bdba17a08), committed 2026-12-27 UTC, after [v0.10.3](https://github.com/KyaniteLabs/SandRunes/releases/tag/v0.10.3) (Dec 25, tag target 540326214b3bd4de79a4ff16ba31af9e77c367fd).<br>
**Stack:** C/C++, ggml, CMake, Vulkan shaders, Python tooling.<br>
**License:** [MIT](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/LICENSE) — retain the ggml authors’ and KyaniteLabs’ notices and permission text. Check [NOTICE](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/NOTICE) separately for FITQ and Apache-2.0 contributions; model rights are separate.<br>
**Verification:** Static inspection of the linked paths only. No builds, tests, model loads, hardware measurements, optimization campaigns or network serving. All performance results below are reported by the project.

## Verdict

⚠️ **Interesting for a controlled trial on matching hardware. Keep upstream llama.cpp as the reference.** The strongest reason to try SandRunes is that its tuning decisions can be isolated and tested. The strongest reason not to switch blindly is in its own results: an apparent 67% kernel win turned into a substantial slowdown in the backend.

## What it is

SandRunes targets local GGUF users who want more throughput on a particular GPU without changing model formats. The [README](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/README.md#L16-L20) describes a llama.cpp fork; the [build](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/CMakeLists.txt#L2) retains that project identity and [bundles ggml](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/CMakeLists.txt#L245). GitHub [metadata](https://api.github.com/repos/KyaniteLabs/SandRunes) lists a standalone repository, not a platform fork. The reviewed commit claims parity through [upstream a08d6ab7](https://github.com/ggml-org/llama.cpp/commit/a08d6ab729313aececdd998b2c803edce9600b87); that identifies a comparison target, not a verified merge base or equivalence result.

The [Python front end](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/sandrune#L2555-L2585) selects a benchmark executable, probes Vulkan and estimates memory pressure. The backend, not the wrapper, decides which specialized layouts are eligible. The optional router changes where requests run.

## Architecture: when eight blocks matter

Follow the [Q3_K Vulkan checks](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/ggml/src/ggml-vulkan/ggml-vulkan.cpp#L3582-L3611). By default, this eight-block structure-of-arrays layout needs Honeykrisp with AGX tuning, FP16, no integer dot product and no coopmat2. The base tensor also has to satisfy type, stride, alignment and buffer limits.

A tightly packed 256 × 8 plane gives 2,048 weights and 880 bytes. Drop one row and the 1,792 weights and 770 bytes fail both multiples. The [selector](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/ggml/src/ggml-vulkan/ggml-vulkan.cpp#L3679-L3685) returns NONE instead of Q3_K_SB8. That means no such repack, not CPU fallback or an unsupported model. Conversely, eligibility does not prove use or acceleration. This is one path, not a rule for every vendor.

## Comparison: three different questions

| Question | Evidence | What it establishes |
|---|---|---|
| Do the selected knobs help? | [Benchmark arms](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/sandrune#L2645-L2667) | `--compare-stock` uses the **same binary** with selected tuning disabled. The Apple arm also disables cooperative matrices; the other arm retains native support. It is not pristine llama.cpp. |
| Should I replace upstream? | [Separate baseline directory](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/sandrune#L2555-L2565) | Supply a pinned upstream llama-bench build via `--baseline-bin`. The executable check does not establish origin or matching build settings. |
| Will a faster shader improve inference? | [Evolve campaign](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/evolve/README.md#L106-L115) | Q4_K 4096 × 4 × 14336: +67.14% in the isolated runner, −46.35% in test-backend-ops. Rejected below the 5% gate. Even passing that operation test would not establish request latency or answer quality. |

The [v0.8.0 M1 Pro scorecard](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/BENCHMARKS.md#L43-L52) reports Qwen3-4B-Instruct Q4_K_M at 161.12 → 390.37 tokens/s for a 512-token prompt but 26.18 → 31.00 for 64-token generation. The 2.42× headline concerns prompt processing with cooperative matrices against AGX disabled, not a 2.42× chat speedup. The [same document](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/BENCHMARKS.md#L1-L42) mixes release labels including v1.0.0. Do not assign all rows to the reviewed SHA.

## Correctness and memory

The README claims 185 architectures and 29 data types. The M1 scorecard reports 1,360 successful indexed matrix multiplication cases. [CI](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/.github/workflows/sandrune-silicon-ci.yml#L62-L81) specifies targeted software Vulkan checks on Mesa lavapipe; the [partial-transfer loop](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tests/test-vk-soa-integrity.cpp#L973-L976) covers six types, not Q3_K. These are meaningful regression checks, not coverage of every model, driver and cache combination. No workflow outcome was independently verified.

[Cache allocation](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/src/llama-kv-cache.cpp#L692-L693) depends on layer widths, allocated context and streams. At fixed widths and precision, doubling context doubles that tensor payload, not weight memory. The [M4 result](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/BENCHMARKS.md#L82) reports 79.30 vs 79.35 tokens/s for Q4_0 vs F16 cache at depth 2,048. Similar speed says nothing about long-context recall. And “one quarter” is approximate: [Q4_0](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/ggml/src/ggml-common.h#L232-L237) packs 32 values into 16 bytes plus a two-byte scale, or 18/64 of the F16 payload before padding. Budget scratch buffers and concurrent requests too.

## Self-hosting and first test

Start with one local llama-server. The [wrapper](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/sandrune#L565-L580) distinguishes loopback browser origins; CORS is not client authentication. [Fleet Mesh](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/mesh_router.py#L1-L15) uses prefix affinity and supports failover before response bytes arrive. [Chat routing](https://github.com/KyaniteLabs/SandRunes/blob/1cca6d5e4820a75f3544685b6ab3140bdba17a08/tools/sandrune/mesh_router.py#L2248-L2256) passes request content, not just a cache identifier. Treat every eligible peer as a prompt recipient. Require trusted peers, authenticated protected links, explicit model placement, compatible versions and a log retention policy. Leave routing off for single-host privacy.

Compare one fixed GGUF, prompt set and driver with matching build options, offload, cache type, context and batch size. Alternate warmed runs; record variability, first-token latency, decode rate and peak memory. Check logits within a declared tolerance and score representative long-context tasks before trading cache precision for capacity. Keep upstream if gains disappear under sustained load or outputs degrade.

**Activity snapshot:** [Repository](https://github.com/KyaniteLabs/SandRunes) last pushed Dec 27 UTC; 9 stars, 1 fork, [one open non-PR issue](https://github.com/KyaniteLabs/SandRunes/issues) at retrieval. Activity is not validation.<br>
**Attribution:** KyaniteLabs/SandRunes and the ggml authors, MIT; see third-party notices above.
