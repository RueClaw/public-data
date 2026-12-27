# Arbor I: Specialisation

**Source:** [Callosum technical blog](https://www.callosum.com/blog/arbor-specialisation) · [Interactive guide source](arbor-specialisation.html)<br>
**Author:** Callosum (no individual byline found)<br>
**Date:** 2026-12-16, confirmed by the [publication index](https://www.callosum.com/blog); no separate update date shown<br>
**Reviewed / retrieved:** 2026-12-27 UTC · article HTML SHA-256 `a582fd7f312dd7e4208595d49b4f86e60dce0b1decfaf787955f8df07975060a`<br>
**Verification:** Static reading of the article, captions and linked notes; arithmetic checked independently. No Arbor execution, workload replay, hardware testing or quality evaluation.<br>
**Topic:** Choosing inference engines, accelerator pools and speculative decoding policies under latency and power limits

## Verdict

📚 **Study the selection method before sizing a fleet.** Callosum makes a strong case for filtering configurations by service targets before comparing output. Its best evidence is where a faster component loses in a replay. The headline mixed-vendor result depends on a network path the authors had yet to run.

## Summary

An inference operator has two different latency problems: getting the first token to the user and sustaining the rest of the response. On a shared node, maximising total output can leave individual users waiting. Arbor treats engine, parallel layout and load as a single choice.

Splitting the work lets one accelerator process the prompt (prefill) and another generate tokens (decode). The decoder needs the prompt’s key-value cache. A bridge converts the layout and can send finished layers while the sender computes later ones. Faster prefill can actually expose more network delay by shortening that overlap.

The same accounting applies within decode. A small model proposes tokens and a larger one checks them. Saving time on proposals matters only if the complete round commits enough tokens to justify the work. A wider tree of alternatives can help one user but consume too many verification slots in a crowded batch.

## Key claims

### A stricter target changes the winner

- **Engine sweep, reported measurements.** In the [GLM-5.3 comparison](https://www.callosum.com/blog/arbor-specialisation), one eight-GPU HGX B200 node had a three-second p90 first-token ceiling. At a 25 tokens/s user minimum, vLLM delivered 998 output tokens/s across the node versus SGLang’s 550. At 100, the best qualifying vLLM result fell to 192; SGLang still reached 550. This used live verification, unlike the broader one-hour AgentX comparison fixing acceptance at 2.94 tokens/step. It ranks tested configurations, not engines in isolation.
- **Pipeline, reported replay.** On TPU v7x, timing the slowest of four stages suggested a 57.4% prefill advantage for an 8,192-token chunk after roughly 65K tokens. In 20 minutes of Kimi K3.1 Pro traffic at 128 sessions it lost 7.5% in total throughput to single-stage prefill. Checkpoints every 16,384 rather than 512 tokens and no host cache hits meant more repeated work. That is a reason to replay real prefix patterns, not a controlled estimate of the penalty for pipelining.

### What the bridge proves

[Bridge trials](https://www.callosum.com/blog/arbor-specialisation/notes/bridge-optimisations) report byte checks in both directions. In one MI350X → RNGD trace, 16-token blocks became 32-token blocks. For 12 serial uncached Qwen3-32B requests with 4,096 input tokens, median first token took 1,015 ms; the handoff took 711 ms including 591 ms on the network. These are not the Qwen3.8-27B fleet trials below.

[Network note](https://www.callosum.com/blog/arbor-specialisation/notes/bridge-network): the lab achieved 17 Gb/s over 25 GbE TCP. The projection assumes 231 Gb/s over 400 GbE RoCE and retains 33 ms of non-wire overhead. That is 13.6× the effective bandwidth, not 13.6× faster service. Do not substitute 33 ms for all non-network work in the separate 32B trace.

| Qwen3.8-27B decision | Comparison reported by Callosum | Independent reading |
|---|---|---|
| Output per provisioned accelerator kW, p90 limits of 2 s to first token and 50 ms per output token | One MI350X plus four RNGD cards projects 445 output tokens/s/kW at 8K input and 1K output. Best measured single-vendor reference: 145, with same-vendor splits eligible. | 445/145 = 3.07×. At 1.72 rated kW that implies about 765 output tokens/s for the split. At 1K/1K the reported result is **64% worse** than that shape’s reference. |
| Shapes gaining at least 5% | Counting active accelerator power, measured options win on 3/25; allowing the projected split raises that to 21/25. Using provisioned power gives 9/25, all prompts at least 4K. | The split uses 0.75 active versus 1.72 rated kW. Each reference needs its own denominator too. The grid is not weighted by production traffic; neither view measures facility energy. |
| Paced streaming, 3 requests/s, 4,096 in and 1,024 out | **Different pool:** one MI350X plus eight RNGD cards. At 400 ms to first display and 30 tokens/s thereafter, rated power projects at 2.44 vs 3.00 kW for MI350X alone. | 1 − 2.44/3 = 18.7% less installed accelerator power. Unbuffered p90 completion instead rises from 19.4 to 31.7 s (+63%). Above about 32.6 displayed tokens/s only MI350X alone qualifies at that deadline. |

The [article’s fleet simulation](https://www.callosum.com/blog/arbor-specialisation) uses another denominator. Near 109 tokens/s per user on a 900-second GLM-5.3 trace, 77,100/42,200 = 1.83× output per **all-in utility MW** against an interpolated measured stock frontier. That comparison does not isolate mixing vendors from tuning. The [validation note](https://www.callosum.com/blog/arbor-specialisation/notes/simulator-validation) reports group median absolute percentage errors of 1.1–3.8% for throughput and 1.8–5.0% for p90 first-token latency. Those medians do not bound errors on the separately modelled link.

### A cheaper draft can lose

In the [drafting comparison](https://www.callosum.com/blog/arbor-specialisation/notes/kv-at-load), eight H200 requests with half as much selected history took 3.39 instead of 3.65 ms to draft, but acceptance fell from 5.18 to 5.05 tokens/round. **Illustrative break-even:** if all other work costs the same V milliseconds, compare 5.05/(3.39 + V) with 5.18/(3.65 + V). Above V ≈ 6.71 ms, the shorter draft loses on accepted tokens per unit time. This is arithmetic, not an observed verification time.

The [verification profile](https://www.callosum.com/blog/arbor-specialisation/notes/verification-floor) explains why that matters. Callosum reports 5–18% decode gains for specialist GPU drafters; its four-card RNGD comparison combines separate stage timings. On GLM-5.3-744B, adaptive depth improved single-user median greedy decode from 352 to 385 tokens/s (+9.4%, five runs per arm, prefill excluded). Acceptance and speed do not establish equivalent sampled outputs or task success.

## Strengths

Callosum reports losses, gives latency thresholds and distinguishes the physical link from the proposed one. The engine reversal and the failed pipeline make useful checks for anyone designing a serving benchmark.

## Gaps & limitations

The developer is evaluating its own system. The linked notes expand the same article, not independent replication. The reviewed material did not provide a complete rerunnable bundle of custom kernels, exact configurations, traces and raw trials. A fixed acceptance rate, a cost proxy for MI350X based on MI355X and bundled scheduler/cache changes further limit attribution.

Before procurement, compare the split with a tuned single vendor at both prompt lengths under identical arrivals, cache warmth and output checks. Record per-request transfer stalls, p90 first token, token spacing, unbuffered completion and wall energy separately. Reject any setup that misses the service target before ranking the rest by the budget that actually binds.

---

**Attribution:** [Callosum Technologies Ltd.](https://www.callosum.com/blog/arbor-specialisation), all rights reserved. No open reuse license identified. The guide is an original timing illustration, not a reproduction of the figures.
