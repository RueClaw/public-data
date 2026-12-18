# Jev and System One Decision Models

**Source:** https://typesafe.ai/blog/introducing-system-one-models-and-jev
**Author:** TypeSafe AI (founded by Diogo Almeida, co-creator of ChatGPT) for Jev. The open-weight models are from Convai Innovations, fastino, Strands Labs, Jared Palmer, H2O.ai, Perplexity, Cloudflare, NVIDIA and the OpenJev community.
**Date:** Jev launched in early access on 2026-09-15. Jev 1.16 was released on 2026-12-16.
**Reviewed:** 2026-12-18 (UTC).
**Retrieved:** Facts and URLs were checked on 2026-12-17. No model was downloaded, installed or called for this review.
**Evidence revision:** Public launch posts, model cards and provider documentation listed under Sources. Hosted catalogs for xAI and Anthropic were checked as of 2026-12-17.
**Verification:** Desk research from the listed public sources only. No benchmarks were reproduced, and no latency, accuracy or calibration figures are claimed here beyond what the sources state.
**Topic:** Decision models that return typed probabilities instead of generated text, the open-weight models that implement the same `/v1/systemone` API locally, and what OpenAI, xAI, Anthropic and OpenRouter offer.
**Rights:** Sources are quoted only in short excerpts and otherwise paraphrased. Model licenses are listed per model below.

---

## Verdict

📚 **Good reference: a real new model category with a growing open-weight ecosystem, but mostly vendor-reported and still young.** Jev itself is closed and API-only. If you want local AI, twelve public open-weight models implement the same `/v1/systemone` API, from a 0.84 GB CPU model (Laya) up to a 35B-A3B mixture of experts (Clef-2). Of the services you may already pay for, only OpenAI has a native decision API (Decisions API, GA 2026-10-22). xAI and Anthropic had none as of 2026-12-17.

An interactive visual guide is in the matching [HTML page](jev-decision-models.html).

---

## Summary

A System One model takes a **state** (text, JSON, or PNG/JPEG images) plus **typed questions** and returns calibrated probabilities directly, instead of generating text tokens one at a time. The typed question primitives are:

- `choice`: pick one option, with a probability distribution over the options
- `score`: a level on a numeric scale
- `noul`: a yes/no (boolean) probability
- `box`: bounding box coordinates in an image

That design targets fast routing, classification, triage and agent guardrails, where the answer is a label, a level or a yes/no rather than prose. Your code reads the probabilities and applies its own confidence threshold.

Jev is closed: its weights, architecture and parameter count are not public. The current release is **Jev 1.16** (2026-12-16), the first 24-month LTS release, supported through at least 2028-12-16. Context is 64K by default and 262K opt-in. Pricing is $0.021 per 1M input tokens through 2026-12-31, then $0.042 per 1M; output is free. `jev-latest` points to 1.14 and `jev-preview` points to 1.16.

## Open-weight local models

All of these implement `/v1/systemone` and are public and ungated on Hugging Face. Weight sizes are as published.

| Model | Maker (date) | Size | Weights on disk | License | Inputs | Runs on |
|---|---|---|---|---|---|---|
| [Laya](https://huggingface.co/convaiinnovations/laya) | Convai Innovations (2026-09-18) | 421M encoder (ModernBERT-large; multilingual 322M) | 0.84 GB; [GGUF](https://huggingface.co/ggml-org/Laya-GGUF) | Apache 2.0 | Text (newer versions add images/audio/video) | CPU, ~193–464 ms/request; `pip install laya` |
| [GLiNER2.5-Decide](https://huggingface.co/fastino/GLiNER2.5-Decide) | fastino | ~486M | Not stated | Apache 2.0 | Not stated | Ultra-light CPU option |
| [Strands-Decider 2B](https://huggingface.co/StrandsAgents/strands-decider-2B-qwen3.5-v1-2610) | Strands Labs, AWS-linked (2026-10-09) | 2B LoRA on Qwen3.5-2B | Not stated | Apache 2.0 | Text + optional vision | `cuda`, `mps` or `cpu`; `pip install strands-decider` |
| [Kev-4B](https://huggingface.co/jaredpalmer/kev-4b) (also 0.8B, 9B, 27B) | Jared Palmer (2026-09) | 4B LoRA on Qwen3.5-4B | ~8.4 GB bf16 / 3.0 GB GGUF Q4 ([GGUF](https://huggingface.co/ggml-org/Kev-4B-GGUF)) | Apache 2.0 | English text/JSON | [kev](https://github.com/jaredpalmer/kev) (`kev.serve`) auto-uses Apple Silicon MLX (~10–13 GB peak RAM) or CUDA |
| [H2O-Lightning-4B](https://huggingface.co/h2oai/h2o-lightning-4b) | H2O.ai (2026-10-02) | 4.66B | ~9 GB bf16 | Apache 2.0 | Text + images | H2O vLLM build; GGUF/MLX quantizations |
| [Perplexity Decider Flash v1.3](https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3) | Perplexity (2026-11-09) | 4.5B (Qwen3.5-4B) | 9.6 GB | Apache 2.0 | Text/images/span extraction | CUDA (~8.5 GiB weights + overhead) |
| [Clef-Flash](https://huggingface.co/Cloudflare/clef-flash) | Cloudflare (2026-09-30) | 9.4B (Qwen3.5-9B) | 19.1 GB bf16 / 6.7 GB GGUF Q4 / 9.7 GB Q8 | Apache 2.0 | Text/JSON/images/video | `transformers`, or `llama serve -hf ggml-org/Clef-Flash-GGUF` |
| [NVIDIA Nemotron 3.5 Decision 8B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16) | NVIDIA (HF 2026-11-06; 2026-12 release) | 8.49B | 17 GB bf16 | OpenMDW 1.1 (commercial-friendly) | Text/JSON | `transformers` 5.23+ / vLLM / SGLang on Ampere+ GPU; community GGUF/MLX |
| [Clef](https://huggingface.co/Cloudflare/clef) | Cloudflare (2026-09-30) | 27.4B (Qwen3.8-27B) | 55 GB bf16 / 19.5 GB GGUF Q4 | Apache 2.0 | Text/JSON/images/video | `transformers` or `llama.cpp` |
| [Perplexity Decider v1.3](https://huggingface.co/perplexity-ai/pplx-decider-v1.3) | Perplexity (2026-11-09) | 26.1B | 54 GB | Apache 2.0 | Text + images | CUDA (~49 GiB + overhead) |
| [Clef-2](https://huggingface.co/Cloudflare/clef-2) | Cloudflare (2026-12-08) | Qwen4-35B-A3B MoE | 114 GB bf16 / 33 GB GGUF Q4 | Apache 2.0 | Text/JSON/images/video | `llama serve -hf ggml-org/Clef-2-GGUF` |
| [OpenJev 1.1](https://huggingface.co/openjev/OpenJev-1.1) | Community (2026-11-23) | 27B | 55 GB bf16 / 15 GB MLX 4-bit | **CC BY-NC 4.0 (non-commercial)** | Text | vLLM / MLX / GGUF |

A broader catalog is at [systemonemodels.org/models](https://systemonemodels.org/models/).

**Runtime support:** `llama.cpp` (v1.2.0) supports `/v1/systemone` natively (PR #29818 merged 2026-10-02; PR #34533 for Clef-2 merged 2026-12-14). Ollama has no confirmed support yet.

## Hosted services

| Service | Native decision model? | Details |
|---|---|---|
| OpenAI | Yes. Decisions API, GA 2026-10-22 | `POST /v1/decisions`, model `gpt-6-luna`. Text, JSON and images; predicate (yes/no), choice and score questions; up to 400 questions per request; ~10x faster than the Responses API; $0.10 per 1M input tokens, output free, ~1.05M context. Billed on the OpenAI API platform, separate from a consumer ChatGPT subscription. |
| TypeSafe AI | Yes. Jev 1.16 | Closed, API-only. $0.021 per 1M input through 2026-12-31, then $0.042; output free. |
| xAI | None as of 2026-12-17 | The [Grok models catalog](https://docs.x.ai/docs/models) lists Grok 4.7 plus voice, image and video models only. |
| Anthropic | None as of 2026-12-17 | The [Claude models overview](https://docs.anthropic.com/en/docs/about-claude/models/overview) lists Fable 5.2 and Opus/Sonnet/Haiku 5.5, all text-generation models. Haiku 5.5 can classify through JSON prompts, but that is slower and costlier than a native decision model. |
| OpenRouter | Catalog | A 58-model decisions catalog (`output_modalities=decisions`) including TypeSafe, OpenAI, Google (Gemini Decision 1/2), Cloudflare, Perplexity, NVIDIA, Microsoft, Liquid and Kev-4B. |

## Gaps and caveats

- Performance, latency and calibration statements come from the model makers. None were reproduced for this review.
- "Calibrated" is a claim about probabilities matching real frequencies on average. Check it on your own data before trusting a threshold.
- Hardware fit in the visual guide is grouped from published weight sizes and stated runtimes. It is a guide, not a measurement; leave headroom for context and overhead.
- OpenJev 1.1 is non-commercial (CC BY-NC 4.0). Every other listed open-weight model is Apache 2.0 or OpenMDW 1.1.

## Related

- [Jev Ecosystem Roundup](jev-ecosystem-roundup.md): ten projects built on TypeSafe's Jev (reviewed 2026-09-28).

## Sources

- https://typesafe.ai/blog/introducing-system-one-models-and-jev
- https://www.marktechpost.com/2026/12/17/typesafe-ai-jev-1-16-decision-model-long-term-support/
- https://openrouter.ai/typesafe/jev-1.16
- https://platform.openai.com/docs/guides/decisions
- https://techcrunch.com/2026/10/22/openai-makes-its-jev-competitor-widely-available-as-decision-model-competition-heats-up/
- https://docs.x.ai/docs/models
- https://docs.anthropic.com/en/docs/about-claude/models/overview
- https://systemonemodels.org/models/
