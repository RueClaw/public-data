# Sophon-Realtime (adventists-ai/sophon-realtime)

**Repo:** https://github.com/adventists-ai/sophon-realtime
**License:** Apache-2.0 code; publisher labels weights Apache-2.0, but upstream research-weight/training-data provenance needs commercial diligence.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** `90a20f20c82b7f5ab2f526989d16acb66cd16241` (main, committed 2026-11-29T13:45:28Z). Scope: README/changelog/notices, Tag/Flash/E2E plugin structure and manifests, Tag duplex/voice/bridge implementation, Live gateway/Realtime/backend/grounding, Mac serving documentation and entrypoint, installers, and test inventory. Not every model kernel was audited.
**Release:** Latest public release observed: v1.6.3, published 2026-11-26T10:59:27Z, tag commit `f0fe89c52f7112e4b7779c75d9713c31ab82b354`. Reviewed main includes unreleased work beyond that release.
**Verification:** Static source review only; no source execution, installs, model or separate media downloads, microphone/camera access, inference, account creation, paid calls, or service probes. Anonymous GitHub API/HTTPS access and source clone succeeded.
**Stack:** Python, PyTorch, vLLM/vLLM-Omni, DuplexJev, CosyVoice/Qwen speech components; optional MLX, WebSockets/aiohttp, LiveKit and Pipecat.
**What it is:** An open full-duplex speech-model serving stack with expressive synthesis, interruption handling, voice cloning, and optional delegation to application tools—not a complete secure business agent.

---

## Verdict

⚠️ **Interesting: credible voice-system engineering, not a drop-in trusted action layer.** The split between listening/turn decisions, expressive speech, and client-owned tools is useful, and the source contains substantive implementations rather than just API wrappers. Before deployment, independently validate audio completion and latency, put deterministic authorization outside the model, harden network admission, and resolve the weight-provenance question for commercial use. Small-machine and benchmark claims carry important qualifications.

## What It Is

Sophon combines a continuously listening DuplexJev-derived “brain” with three speech-generation paths: Tag for expressive CosyVoice-derived speech, Flash for lighter Qwen3-TTS-derived streaming, and E2E for continuous voice-vector generation plus a decoder/vocoder. Its intended users are voice-agent researchers, character/companion builders, and teams prepared to operate GPU inference. A 4B family trades knowledge and tool capability for lower memory use; it is not equivalent to the 32B product. [1][2]

The repository also includes a local Apple-silicon implementation, fine-tuning guidance, and a Live gateway exposing Realtime-style function calls and GPT-Live-style delegation. “Compatible” describes implemented interfaces, not an independently certified complete replacement: for example, the Realtime face ignores certain text/other conversation items and emits zero-valued usage counters. Budgeting cannot rely on those counters. [3][4]

## Stack

| Layer | Technology and significance |
|---|---|
| Listening and turn policy | DuplexJev-derived audio model; speculative replies and model-native turn decisions |
| GPU serving | vLLM 0.30.0, vLLM-Omni 0.30.0, duplexjev-vllm 0.4.0 in Tag installer; optional TensorRT |
| Speech | Tag: CosyVoice-derived talker/flow/HiFT; Flash: Qwen3-TTS-derived talker; E2E: continuous-vector talker/decoder |
| Protocol gateway | Python asyncio, websockets, aiohttp; separate ASR for transcripts/argument grounding |
| Local Mac | MLX inference, audio device integration and echo cancellation; optional network server |
| Integrations | LiveKit plugin depends on livekit-agents and livekit-plugins-openai >=1.9.0; Pipecat examples |
| Persistence | In-memory sessions/history/bridge queues; model files, voice clips, caches and logs on disk; no durable application transaction store identified in inspected paths |

Evidence: [2]–[8].

## Key Features

### Real duplex behavior rather than a simple ASR–LLM–TTS chain
The Tag plugin maintains audio/history buffers, checks turn completion, releases or drops speculative replies, handles interruption, and resumes after backchannels. Its capability declaration includes session leases/resume but explicitly not core resumable requests. These are valuable design hooks, not proof of crash recovery. The same package namespace is used by the three build plugins; separate environments are the sensible deployment boundary. [5][8]

### Expressive and replaceable voices
Tag voice loading restricts client voice names with a pattern, uses `torch.load(..., weights_only=True)` for precomputed prompts, limits processed reference duration, caches conditioning by file modification time, and falls back on invalid voices. Those are useful defenses. Reference audio is read before trimming, so the duration cap is not a file-size admission control. Voice consent remains an operator obligation, not an enforced identity/consent workflow; the README explicitly requests permission before cloning. [1][6]

### Voice front office, client-controlled actions
Live can delegate tasks while continuing to speak. The optional back-office model receives relayed context (or ASR context when configured), instructions, schemas, and prior tool results, then emits function calls for the client to execute. That separation makes a narrow, audited tool executor possible. It does not supply one: confirmation language in prompts is not a transaction authorization mechanism. [3][9]

## Architecture

Audio enters a model-specific duplex state machine; silence and model decisions determine when a draft becomes a response. Text and expressive tags stream into the selected talker and then audio decoder. A separate loopback HTTP bridge associates tool events/results and exact-text `say` requests with session keys. The Live gateway connects to the engine and bridge and translates events for application frameworks. Optional ASR supports transcripts/grounding; optional remote text-model delegation adds another data and billing boundary. [3][5][7][9]

The separation is a strength, but version coupling is significant. Registration touches vLLM and vLLM-Omni model registries and pipeline internals; plugin manifests permit dependency ranges while scripts pin several key packages. Model downloads are not pinned to an immutable revision in the inspected Tag installer, and serving enables trusted remote model code. Reproducible production images should pin code, dependencies and weight revisions together rather than assume a source SHA fixes the whole runtime. [8]

### Security, authority and privacy

- **Do not expose defaults directly.** Live binds all interfaces by default, permits non-browser clients without credentials when key settings are empty, and disables the WebSocket message-size limit. Origin rejection is useful against unwanted browser connections but not authentication for arbitrary clients. Configure keys, TLS termination, network restrictions, message limits, connection quotas and rate limits. The Mac network server explicitly has no authentication and requires an interface address. [3][4]
- **Keep the bridge private.** It binds loopback, a positive boundary; it has no independent authentication layer beyond knowing/using the session key and trusts local callers to submit results or speech. It reads the declared POST body length without its own explicit cap. Do not proxy it publicly or share its host with untrusted tenants. [7]
- **Grounding guards fail open.** Realtime rejects unknown tool names only for the first three occurrences (when a declared tool set exists), and lets a repeatedly ungrounded argument set through after two rejections. The back-office callback emits calls directly through `_call`, not this guard. These are model-repair heuristics, not an allowlist or permission boundary. Enforce schema validation, tenant ownership, allowed operations and explicit confirmations in the client executor; use idempotency keys for writes. [4][9]
- **“Local” depends on mode.** Self-hosted inference can keep audio local after acquisition, but optional back-office requests default to a remote compatible endpoint and include potentially sensitive relayed details, instructions and previous results. INFO logs include ASR snippets, tool arguments, spoken text and delegation results. Set retention/access controls and obtain recording/voice-cloning consent. Optional Mac audio dumps are another retention path. Hosted trial retention and service policies were not audited. [4][9][10]
- **Supply-chain review is still necessary.** The Tag bootstrap can fall back to a remote shell installer; serving uses `--trust-remote-code`. These were inspected, never executed. No vulnerability scan or transitive dependency audit was performed. [8]

### Persistence, failure and recovery
Session histories, backend dialogue/actions and bridge event queues are process memory. Gateway disconnect cleanup cancels tasks and closes the engine; engine connection loss closes the Realtime session rather than reconstructing it. Some waits/retries are bounded: engine session acknowledgement has a timeout, tool-result waiting is 90 seconds, and backend requests have timeout/retry/step bounds. These improve responsiveness but do not provide durable exactly-once execution, reconnect replay, or recovery of an in-flight external mutation. [4][7][9][11]

Operationally, persist accepted tool requests and outcomes in the application, reconcile uncertain writes after reconnect, and supervise processes independently. Keep model/voice files and logs backed up under an explicit retention policy. A model reporting a full transcript is not evidence that the full audio reached a listener.

## Claims and Evidence

| Claim | Evidence and qualification |
|---|---|
| Flash first audio ~0.22 s; 40 users per 80 GB GPU | README self-reports H100 measurements with users arriving within 10 seconds. Not reproduced here; hardware, arrival pattern and end-of-turn measurement matter. |
| Leading turn-taking and reasoning scores | README reports VoiceBench 82.8, Big Bench Audio 81.8%, and high Full-Duplex-Bench scores. It discloses judge models, changed scoring windows and best-of-several-run tool results. These are author evaluations, not independent certification. |
| 4B on 24 GB GPU / 16 GB Mac | Some headline lower-memory configurations were tested by capping memory on larger hardware, not the physical target machines. The README explicitly says 4B does not support tool calling and has substantially weaker knowledge/reasoning. |
| Long replies are spoken completely | Changelog records fixes, but open issue #24 reports complete text with missing ending audio on stock 1.6.2 Flash. No comments were returned at review time; its results were not reproduced and do not establish failure on every build or on this main revision. Require an audio-level acceptance test. |
| Benchmark client validation establishes speed | The checked-in validation JSON explicitly calls itself an HTTP-client smoke validation, not a hardware comparison, and says server configuration was not recorded. Do not use it as independent proof of headline performance. |

Sources: [1][12][13][14]. README news and an unreleased changelog heading include 2026-11-30 while the reviewed commit is dated November 29 UTC; these are source labels, not evidence of a later independently verified release.

## Maturity, Tests and Licensing

Anonymous GitHub metadata on the review date reported 588 stars, 54 forks, 19 open issues, creation on 2026-11-04, and last push 2026-11-29T13:45:29Z. This is a young, active project; popularity is not a safety signal. Public issues include hardware compatibility, tool support, licensing and audio correctness. Open status alone does not prove an issue remains unfixed. Latest observed release is v1.6.3, not the unreleased main additions. [12][15]

Tests exist: Flash HTTP streaming/bounds/timeouts/load-summary tests, Mac adaptive buffering/gain tests, and LiveKit configuration tests plus a live-gateway test gated by an environment variable. Benchmark and regression scripts also exist. No `.github` workflow directory was present at the reviewed SHA. This is not evidence of comprehensive CI or end-to-end voice/action assurance. **No source tests were run** under this static review. [16]

The repository LICENSE is Apache-2.0: reuse requires the applicable license/notice and modification notices; it is not a warranty or a trademark grant. Root/build NOTICE files attribute Qwen, CosyVoice and other components, and identify Silero VAD as MIT. The optional Mac WeSpeaker model is documented as CC BY 4.0. [2][10][17]

**Commercial weight provenance needs a separate decision.** The public DuplexJev-32B-Para model card currently labels that research release CC BY-NC 4.0 and describes restricted training data. Issue #3 questions the Sophon lineage; the maintainer explicitly states Sophon weights are released under Apache-2.0, declines to publish full training composition, and offers discussion of contractual commercial assurance. We verified those public statements, not the issue reporter’s weight-hash comparison. This is an unresolved provenance/legal-assurance question, not a finding that Sophon’s code license is non-commercial or that infringement occurred. Do not equate an Apache label with independently verified rights to every training input. No source code or weights were extracted into this review. [18]

## Comparison

| Aspect | Sophon-Realtime | Managed OpenAI Realtime | Pipecat / LiveKit with modular speech components |
|---|---|---|---|
| Primary value | Model-native listening/turn policy and expressive self-hosted voice | Managed speech-model service | Application orchestration and interchangeable speech/model services |
| Operator burden | GPU/MLX models, version coupling, admission and recovery | Service credentials, network/data policy and metered usage | Component selection, wiring, latency and tool authorization |
| Best fit | Research or controlled deployments needing voice ownership | Teams prioritizing managed inference | Teams needing replaceable components and explicit action workflows |
| Relationship | Can plug into frameworks | Alternative inference boundary | Often complementary, not a competing voice model |

These are architectural alternatives, not a fresh benchmark or pricing comparison. Moshi is also relevant for open full-duplex research; compare language, expressiveness, hardware and licensing on the exact intended model revision. See [19] for public starting points.

## Self-Hosting Notes

Start with a restricted experiment, not a public endpoint. The documented 32B GPU configurations target one 80 GB device; smaller builds change capability and memory requirements. Mac 32B documentation recommends 36 GB unified memory and about 30 GB free disk; its model is roughly 24 GB. Tag setup downloads roughly 42 GB of weights and may spend minutes compiling kernels/TensorRT on first launch. These are source estimates, not measured requirements from this review. [1][8][10]

Budget for GPU capacity/idle time, electricity, storage, warm-up and engineering support. A hosted free trial does not make ongoing use free. Optional back-office calls add provider charges: step bounds and failed-lookup caps do not constitute a currency budget, and thinking has no token cap when its configured budget is zero. Rate limits, usage accounting and spend caps belong outside the model. [9]

Deployment gates: pin artifacts and component licenses; verify physical target hardware; test interruption, long read-backs, multilingual fidelity and concurrent load with recorded audio; enforce deterministic tool permissions; constrain network ingress; test process loss and uncertain tool outcomes; define logs/audio retention. Until those pass, use Sophon for controlled voice research rather than consequential unattended transactions.

## Evidence and Verification Record

All source-file links below are pinned to the reviewed commit. Issue/API/model-card pages are mutable public observations retrieved 2026-11-29 UTC. Release ref was checked through anonymous GitHub API and Git transport. No earlier matching review was found by canonical repository identity in the public review collection, README or repository index. Artifact validation covers template integrity, markup, links and public-only content; it is not runtime validation of Sophon.

[1]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/README.md
[2]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/NOTICE
[3]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/live/sophon_live/gateway.py#L607-L699
[4]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/live/sophon_live/realtime.py
[5]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/tag/plugin/sophon_realtime/duplex.py#L694-L752
[6]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/tag/plugin/sophon_realtime/voices.py
[7]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/tag/plugin/sophon_realtime/bridge.py
[8]: https://github.com/adventists-ai/sophon-realtime/tree/90a20f20c82b7f5ab2f526989d16acb66cd16241/tag
[9]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/live/sophon_live/backend.py
[10]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/mac/README.md
[11]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/live/sophon_live/adapters.py
[12]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/CHANGELOG.md
[13]: https://github.com/adventists-ai/sophon-realtime/issues/24
[14]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/flash/docs/benchmark_http_validation.json
[15]: https://api.github.com/repos/adventists-ai/sophon-realtime
[16]: https://github.com/adventists-ai/sophon-realtime/tree/90a20f20c82b7f5ab2f526989d16acb66cd16241/integrations/livekit-plugins-sophon/tests
[17]: https://github.com/adventists-ai/sophon-realtime/blob/90a20f20c82b7f5ab2f526989d16acb66cd16241/LICENSE
[18]: https://github.com/adventists-ai/sophon-realtime/issues/3
[19]: https://github.com/pipecat-ai/pipecat

Additional primary references: [DuplexJev research model card](https://huggingface.co/adventists-ai/DuplexJev-32B-Para/blob/main/README.md), [v1.6.3 release](https://github.com/adventists-ai/sophon-realtime/releases/tag/v1.6.3), [Flash tests](https://github.com/adventists-ai/sophon-realtime/tree/90a20f20c82b7f5ab2f526989d16acb66cd16241/flash/tests), [Mac tests](https://github.com/adventists-ai/sophon-realtime/tree/90a20f20c82b7f5ab2f526989d16acb66cd16241/mac/tests), [LiveKit Agents](https://github.com/livekit/agents), [OpenAI Realtime documentation](https://platform.openai.com/docs/guides/realtime), [Moshi](https://github.com/kyutai-labs/moshi).

---

**Attribution:** Adventists.ai / adventists-ai/sophon-realtime; Apache-2.0 code, component notices and weight-provenance caveats above. Independent static analysis; author measurements and issue reports are attributed, not independently reproduced.
