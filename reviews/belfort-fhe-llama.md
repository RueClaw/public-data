# Homomorphically Encrypted Llama3-8B at 2 tokens/sec

**Source:** https://www.jeremykun.com/2026/11/30/belfort-fhe-llama/
**Author:** Jeremy Kun / Math ∩ Programming (corroborated by the site's [About page](https://www.jeremykun.com/about/); article author metadata is empty).
**Date:** 2026-11-30. HTML publication and modification metadata both report 2026-11-30T09:00:00-08:00; no separately dated revision identified.
**Reviewed:** 2026-11-30 (UTC)
**Retrieved:** 2026-11-30 UTC; initial article fetch 18:15:49 UTC. SHA-256 of independently downloaded raw HTML: 4a1c913d37fa91fc2a6a858e3ab9487afad0b832e331ad74ae38f2078a55378d.
**Verification:** Static public-source review: full article and linked Belfort technical sections read; Sylph v2 abstract and targeted full-HTML methodology/table inspected. Anonymous access and canonical URL checked. No inference, accounts, installation, model downloads, source execution, security audit, or benchmark reproduction.
**Topic:** Fully homomorphic encrypted LLM inference; cryptographic deployment boundaries and performance evidence.

---

## Verdict

⚠️ **Interesting milestone, not a private production service.** Kun's report is worth reading for its explanation of encrypted server-side token selection and the shift toward key-management and memory bottlenecks. Belfort's methodology adds substance, but the public demo uses a shared, publicly reproducible secret key, and performance and fidelity remain vendor-reported rather than independently reproduced here. Never submit sensitive data to this preview.

---

## Summary

Kun celebrates nearly two generated tokens per second for an encrypted eight-billion-parameter Llama model on eight NVIDIA B200 GPUs. His most consequential observation is that the server can select the next token under encryption and feed it back into generation without a client decrypt/select/re-encrypt round trip. This is a systems milestone if implemented as described, not simply a faster encrypted matrix multiplication. [1, 2]

The article reports approximately 45 GiB of key material, one concurrent user, single-turn conversations, and roughly 500 combined prompt/answer tokens. Kun says Belfort separately let him try his own keys and that corrupting his decryption key produced gibberish. This is useful first-person testimony, not an independently inspectable audit or proof that every computation stayed encrypted. [1]

The primary technical pages specify Llama 3.1 8B Instruct with original weights, 32 transformer layers, CKKS approximate arithmetic, polynomial approximations for nonlinear operations, and encrypted server-side token selection. They report 4.8 seconds to first token and 1.7 tokens/second thereafter on eight B200 GPUs at an estimated 128-bit cryptographic security level. The implementation narrative is more detailed than the blog, but not a reproducible implementation package. [2–5]

The vendor explicitly documents a shared preview secret key, 128 prompt tokens and 513 total tokens, no proof of correct computation, and metadata leakage. These qualify broad claims that only the user can read the answer. The prospective individual-key architecture and the public demonstration must not be conflated. The article's rounded 500-token and 45-GiB statements also should not silently replace the vendor's 513-token and approximately 45-GB specifications. [6, 7]

## Key Claims

- **Nearly 2 tokens/sec.** Supported as a vendor-reported 1.7 tok/s, not measured for this review. The appendix says five consecutive 128-token-prompt requests, reporting means; client encryption/decryption adds about 50 ms and is excluded. No confidence intervals, tail latency, queue delay, or key-provisioning benchmark is provided there. Its end-to-end terminology refers to the encrypted request/response interval, not a fresh user's complete onboarding experience. [4, 5]
- **Generation without per-token client feedback.** Both Kun and Belfort describe output embedding and token selection under HE, followed by encrypted feedback. The client still tokenizes and encrypts the prompt, receives and decrypts streamed tokens, and stops the request. This removes the sequential client sampling dependency, not client work, streaming traffic, or evaluation-key setup. The performance significance is plausible; implementation was not inspected. [1–3, 5]
- **Only the user can read the answer.** Conditional on a trusted client and genuinely private secret key. The preview's shared key is disclosed by Belfort, so anyone obtaining preview ciphertext can decrypt it. The advertised confidentiality boundary is not delivered by the public demo against a party possessing that key. [6, 7]
- **128-bit, post-quantum security.** Belfort identifies CKKS and says it ran a lattice estimator on actual ring dimensions, secret distributions and total modulus including key switching, with enforced modulus caps. These are security-estimation claims, not certification. The reviewed pages do not supply complete numerical parameter sets, estimator version/results, or an implementation audit to recompute the estimate. CKKS relies on ring-lattice/RLWE-style hardness and scheme-specific assumptions; bootstrapping/evaluation-key security also needs its key-dependent/circular-security model specified. A mathematical family shared with NIST lattice standards does not make Bel-0 a NIST-standardized or certified FHE implementation. [5, 8]
- **Nearly identical model output.** Belfort reports 85 different next-token choices among 304,061 tokens (85 / 304,061 ≈ 0.02795%), using 1,000 test prompts, greedy decoding, up to 350 output tokens, and a float64 plaintext reference. Near ties differed by at most 0.015 logits. This measures numerical fidelity on a selected corpus, not factual correctness, task competence, worst-case behavior, or equivalent stochastic sampling distributions. The exact corpus, raw traces and treatment of diverging token histories are not supplied in the inspected methodology. [3–5]
- **Dramatic improvement over prior art.** Kun's approximately 30-seconds/token historical comparison lacks a named benchmark in the article. Belfort compares Sylph's 12 seconds/token to its own roughly 0.588 seconds/token: about 20.4× faster decode, not a controlled 60× same-hardware result. Sylph v2 Table I independently confirms 12 seconds on four B200 GPUs and 20-second prefill on eight RTX PRO 6000 GPUs. Its abstract's 18-second decode concerns eight RTX PRO 6000s, so is not a contradiction. Bel-0 uses eight B200s; model versions, circuits, hardware counts and measurement boundaries differ. [1, 4, 9]

## Strengths

- **The key-management catch is explicit.** Kun says the public key arrangement defeats HE's purpose within the demo's scope. The personal-key experiment is clearly his reported experience rather than a public reproducibility claim. [1]
- **Concrete engineering insight.** Moving token selection to the encrypted server removes a latency-sensitive feedback loop. Belfort describes GPU partitioning, packing to reduce rotations, layer-specific polynomial ranges, selective bootstrapping, and encrypted KV-cache pressure. These are architectural explanations, not independently measured attribution of speedup. [2, 3]
- **Linked limitations improve the article.** They distinguish confidentiality from correctness, disclose the shared key, document metadata leakage and identify client trust. The appendix supplies sample counts and pricing assumptions, enabling arithmetic and methodological checks without code. [5, 6]
- **Specialist perspective, appropriately bounded.** Kun publicly describes work on FHE tools and openly vouches for Belfort's engineers. That is useful context and personal endorsement, not independent validation; no broader conflict-of-interest conclusion is inferred. [1, 10]

## Gaps & Limitations

### Threat model: privacy is not integrity

With individual secret keys, a correctly implemented FHE scheme can hide plaintext from the evaluator while leaving model weights plaintext on the server. The prompt, activations, KV cache, logits and generated tokens are described as encrypted; this is inference, not encrypted training. The server still observes network address, timing and size. Endpoint compromise, malicious client delivery, key theft, ciphertext-handling bugs and application-level leakage remain outside a simple ciphertext-confidentiality claim. [2, 3, 6]

FHE is deliberately malleable. An evaluator can return an encryption of the wrong computation; the vendor explicitly offers no proof that the claimed model ran. Confidentiality does not authenticate output, guarantee availability or make an answer true. Deployment needs an explicit malicious-server protocol, authenticated transport, error/decryption-oracle analysis, trusted client distribution and reviewed key lifecycle. None is established by a corrupted-key screenshot. Kun's experiment is consistent with key-dependent decryption, but does not prove correct parameters, absence of plaintext paths, or adversarial security.

### Provisioning and serving economics

The vendor describes about 45 GB of evaluation keys per distinct secret key—not a 45-GB secret key. Client generation, upload, storage, GPU residency and tenant switching are operational costs. The preview amortizes these through one shared key and one request at a time; it does not demonstrate multi-tenant isolation or per-user-key service at advertised latency. Belfort reports about 0.5 MB network traffic per request, rising to about 1.4 MB for streaming 100 answer tokens, excluding one-time key upload. [6]

At the appendix's assumed $1.73 per B200-hour, eight GPUs cost $13.84/hour; 1.7 × 3,600 / 13.84 ≈ 442 output tokens/dollar, consistent with its roughly 440 preview figure. This arithmetic is checked independently, but the inputs are vendor assumptions, not a rental quote or measured bill. That is approximately $2,260 per million output tokens on a decode-only, continuously occupied basis; prefill, idle time, provisioning and other service costs can worsen realized economics. [4, 5]

The headline 2,800 tokens/dollar point is an estimate for eight users sharing one B200, derived from single-user measurements—not observed preview concurrency and not the eight-B200 1.7-tok/s configuration. The plaintext cost curve uses BF16 vLLM, 1,000 input/128 output tokens, decode-only measurements and an envelope over different deployments. On-premise cost assumes three-year write-off and four hours/day use. Thus the claimed 2,000× cost gap and 52× speed gap describe selected operating points, not controlled identical-service comparisons. [4, 5]

### Fidelity, reproducibility and scope

Original weights do not mean exact arithmetic: CKKS and range-fitted nonlinear approximations can behave differently outside calibration ranges. A low per-token disagreement rate does not imply 99.972% of whole answers are identical, nor prove absence of long-generation drift. Greedy-decoding measurements do not fully validate the broader sampling claim. The blog's hallucination anecdotes illustrate model fallibility, not a quality benchmark or proof that encryption caused errors. [1, 3, 5]

The reviewed material does not provide a runnable Bel-0 source release, checkpoint/revision manifest, complete cryptographic parameter bundle, public accuracy corpus, benchmark harness or raw timing traces sufficient to reproduce the results. No live inference was attempted. Sylph was checked as a paper, not run; its long-input result includes a large public prefix and only 128 encrypted tokens, so is not a fully encrypted 4,096-token comparison. Universal world's-first priority claims are not established by this bounded review. [5, 9]

The 2027/2029 production and larger-model ambitions are projections, not delivered results. Short context and single-turn usage constrain suggested document-processing applications. Local plaintext inference offers a different operational trust boundary; TEEs rely on hardware/attestation and MPC adds interaction and its own party assumptions. None is universally interchangeable with Bel-0. Read this as a research milestone to monitor, not a reason to move sensitive workloads into the preview.

## Evidence & Verification

All citations below were anonymously accessible on 2026-11-30 UTC. Article canonical metadata matched the requested URL. README, public reviews and the research-repository index were searched before creating this review; no existing canonical review was found. This review summarizes public material without copying source implementations or the preview key. Article reuse license was not identified; analysis and limited paraphrase only. Belfort's appendix attributes the underlying model to Meta's Llama 3.1 Community License; that does not establish a license for Belfort's implementation or this article.

1. [Jeremy Kun, full article](https://www.jeremykun.com/2026/11/30/belfort-fhe-llama/) — review subject; author-reported personal experiment and caveats.
2. [Belfort: How Bel-0 works](https://bel.belfortlabs.com/about/how-bel-0-works) — model, client/server flow and token selection claims.
3. [Belfort: Five challenges](https://bel.belfortlabs.com/about/five-challenges) — approximations, packing, bootstrapping, weights and GPU layout.
4. [Belfort: Results](https://bel.belfortlabs.com/about/results) — latency, hardware, fidelity and cost claims.
5. [Belfort: Appendix](https://bel.belfortlabs.com/about/appendix) — measurement scope, accuracy corpus description, pricing and security-estimation method.
6. [Belfort: Limitations](https://bel.belfortlabs.com/about/limitations) — shared key, context, metadata, integrity and bandwidth.
7. [Belfort: FAQ](https://bel.belfortlabs.com/about/faq) — broad confidentiality and fidelity claims, qualified by limitations.
8. [Belfort: FHE background](https://bel.belfortlabs.com/about/fhe) — CKKS and lattice-security context; explanation, not parameter audit.
9. [Park et al., Sylph, arXiv:2601.18511v2](https://arxiv.org/abs/2601.18511v2), [full HTML](https://arxiv.org/html/2601.18511v2) — v2 dated 2026-06-17; Table I and input/hardware scope checked against Belfort's comparison. Abstract and targeted full text inspected, not a separate full paper review.
10. [Jeremy Kun: About](https://www.jeremykun.com/about/) — attribution and publicly stated FHE background.

**Verification results:** public access and canonical identity confirmed; article raw-response hash recorded; performance and quality arithmetic checked; Sylph hardware/timing distinction corroborated from Table I. No independent evidence of deployed cryptographic correctness, measured latency, model quality or tenant-key isolation was obtained. HTML uses the trusted template with no source scripts or external assets.

---

**Attribution:** Jeremy Kun, Math ∩ Programming, [original article](https://www.jeremykun.com/2026/11/30/belfort-fhe-llama/). Supporting technical claims attributed to Belfort Team and the cited Sylph authors.
