# Spool (matt-quant-heads-io/spool)

**Repo:** <https://github.com/matt-quant-heads-io/spool>

**License:** [MIT](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/LICENSE) — retain the copyright and permission notices in copies or substantial portions. Model terms are separate.

**Reviewed:** 2026-12-30 UTC

**Revision:** [7ca885a56ba408444b84cdc7463a742425912a55](https://github.com/matt-quant-heads-io/spool/tree/7ca885a56ba408444b84cdc7463a742425912a55), committed 2026-12-30 UTC. Scope: default chat protocols, router, research CLI, replay, selected tests, CI and published GPU results.

**Verification:** Static source review and arithmetic on the published CSV. No upstream builds, tests, model runs, live market requests or provider calls.

**Stack:** Python 3.12+, aiohttp, HTTPX, PyYAML, Rust 2024, Tokio, Serde, reqwest, llama.cpp or vLLM.

**What it is:** A local lab for studying how groups of language models exchange evidence and revise probability estimates.

## Verdict

📚 **Study the message log; don't treat consensus as validation.** Spool makes it unusually easy to ask who saw which argument before voting. Its most useful experiment is the paired solo review, not the largest swarm. Neither the delivery checks nor the published throughput measurements establish better forecasts.

## What it is

The [chat host](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/chat.py#L117-L146) captures a timestamped Polymarket snapshot for each new turn. The agents share quotes, depth and price history; a [recorded replay](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/docs/research.md) lets researchers hold that evidence fixed. Later events cannot update a running discussion. A follow-up captures again, so two live turns need not be comparable. Save the snapshot, question, notes and cutoff together.

The [demo](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/docs/guide.md#L36-L41) neither browses nor submits orders. Extra links in notes are text, not independently retrieved sources. Sixteen readings of one stale quote still provide one stale quote.

## Stack and architecture

| Layer | Responsibility |
|---|---|
| [Python host](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/__main__.py) and [catalog](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/runner.py) | Validate text and population, select a configured protocol and dispatch stages. |
| [Python harness](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/harness.py#L45-L104) | Send numbered JSON requests to a Rust child over standard streams and await matching replies. |
| [Rust router](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/src/protocol.rs#L101-L166) and [gateway](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/src/main.rs#L80-L116) | Route inbox and board traffic, log deliveries and share inference slots by endpoint URL. |
| [Replay](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/runner.py#L38-L70) | Load snapshot and metadata, reconstruct protocol results from the log and compare saved statistics. No new inference required. |

### What a verified vote means

[Board](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/board.py#L31-L73) expects exactly one final answer per designated sender, delivered to the answers board or privately to the user as configured. It requires an integer from 0 to 100 and a nonblank reason. [Debate](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/debate.py#L152-L176) also checks the exchange and computes team distributions. This attributes answers to participants in the log. It does not establish truth, independent observations or calibration.

For example, two advocates who both misread a strict threshold can each submit 90% with a reason. Both count. Remove one required post and the board rejects the result rather than reporting the survivor's 90%. A [neutral final instruction](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/debate.py#L213-L248) asks both sides for YES, but each still sees the exchange.

## Comparison: what changed besides the route?

These are derived successful model calls before retries from the [default YAML](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/swarm.yaml) and [protocol schedules](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/docs/protocols.md), not measured costs.

| Protocol | Work per question | Reported result |
|---|---|---|
| Peer-to-peer | 16 × 5 = 80; with DMs off, 16 × 3 = 48 | One estimate per peer after groups of eight share evidence. Disabling DMs drops the question and reply stages too. |
| Debate | 8 × (2 + 2 × 1 round) = 32 | Four pairs argue, challenge and rebut. Overall and side means summarize final YES estimates. |
| Hierarchical | 1 plan + 2 assignments + 8 reports + 2 summaries + 1 decision = 14 | A 9B lead decides via 2B managers and 0.6B workers. The [worker distribution](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/hierarchical.py#L86-L122) is separate. |

Matching Debate to 16 agents still gives 64 calls against 80. The prompts and information paths differ even with the same 2B model. A comparison of defaults evaluates complete systems, not the effect of topology alone.

**A better control:** The [research CLI](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/research.py#L647-L693) gives each peer a separate reassessment using its own initial estimate and the same base review seed, without peer context. At 16 peers that adds 16 calls, for 96 rather than 80. The [CLI default](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/research.py#L744-L759) is actually 10,000 peers, or 60,000 calls before retries. [Chat disables it](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/protocols.py#L179-L194). The peer version also appends a publication instruction absent from solo: match that wording before attributing a shift solely to peers.

For a quality study, compare against both solo and a simple mean of unconnected estimates. Freeze the same pre-outcome inputs, model, sampling settings and aggregation rule. Match total token budgets, repeat seeds and report failures and elapsed time. Score paired predictions against many held-out resolutions using mean squared probability error and calibration by probability band. Count questions, not agents, as the unit of comparison.

## Capacity, failures and saved history

The [360-second table](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/bench/vast/360s/confirmed.csv) reports three confirmations for Qwen3-0.6B on eight H200s. The median implies 109,925 × 2 ÷ 328.6138 ≈ **669.02 calls/s**; the slowest cycle took 348.5223 seconds. That is whole-swarm time, not individual request latency. The [workload](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/bench/vast/README.md) includes routing and logging but excludes discovery, startup and warmup. It uses two short generations per agent on one recording. The [109,000-peer replay](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/README.md#L172-L186) is a different five-call exercise. Neither measures outcome accuracy.

- **Three different limits:** Rust counts sends per sender and limits concurrent inference per endpoint. [Generation](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/research.py#L289-L323) requests up to 198 output tokens per attempt and allows three attempts on bad output or selected errors. None is a run-wide token or cost ceiling. Track inputs, retries and all endpoints separately.
- **Stopping:** The Rust HTTP timeout is 420 seconds; the harness waits up to 600 seconds for a reply. These are not a whole-run deadline. [Shutdown](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/__main__.py#L74-L84) cancels the active job and the harness cleans up the child. The [chat routes](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/chat.py#L223-L235) show no per-run stop operation. Local cancellation does not demonstrate remote work stopped.
- **Selection bias:** [History](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/spool/chat.py#L139-L187) lists up to 30 metadata entries; reopening can require fresh log validation. A failed run may leave a snapshot or partial log without a completed entry. Record attempts separately. A list limit is not a deletion policy.

## Self-hosting and extension

Use the [documented Linux toolchain](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/README.md#L18-L30), a C compiler and the [Python](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/requirements.txt) and [Rust](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/Cargo.toml) dependencies. Keep the [single-user UI](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/README.md#L85-L110) on loopback: it has no built-in login. Use local llama.cpp or trusted vLLM endpoints serving the configured roles. Remote inference receives prompt content. The optional [OpenRouter reader](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/docs/research.md#L60-L63) can inspect public peer posts that echo notes even though its tools exclude raw requests and DMs. Use non-sensitive inputs and plan retention for saved runs.

The [Relay example](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/docs/protocols.md#extend-the-protocol) is a good starting point for changing who votes. YAML selects registered classes; a new schedule needs Python execution and replay logic, registration and potentially UI changes for a new result shape. Keep old implementations available for history.

## Maturity and limits

The [crate](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/Cargo.toml) says 0.1.0. At review, GitHub showed 28 stars, three forks, zero open items and no published releases or tags; last push was 2026-12-30 UTC. These are adoption signals only. [CI](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/.github/workflows/ci.yml) specifies locked Rust checks, Python discovery, a scripted example and a recomputed GPU table diff. [Debate](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/tests/test_debate.py) and [Relay](https://github.com/matt-quant-heads-io/spool/blob/7ca885a56ba408444b84cdc7463a742425912a55/tests/test_relay.py) include routing and replay cases. I inspected definitions, not CI outcomes, and did not reproduce the benchmark or assess forecast quality.

**Attribution:** [matt-quant-heads-io/spool](https://github.com/matt-quant-heads-io/spool), MIT.
