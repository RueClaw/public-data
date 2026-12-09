# Violetto by Degrees (sadasant/violetto-by-degrees)

**Repo:** https://github.com/sadasant/violetto-by-degrees
**License:** MIT original code/docs/research; Apache-2.0 model bundles; separate MIT runtime and SIL OFL font notices.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** b8ded665003540e9a6b27d1c3abfb78f1daa1f48 (main); static site, assembly/inference, preparation and check tools, workflows, recipe/catalog data, evidence and selected research documentation. Not an exhaustive audit of every research script.
**Verification:** Static only; no source execution, installation, model download, account use, live application probe or inference. Independent catalog arithmetic and all 533 reference digests checked with reviewer-written standard-library code.
**Stack:** Vanilla JavaScript, WebGL, Web Workers, wllama/llama.cpp WebAssembly, Cache Storage, OPFS and Web Locks; Python preparation/research and C++ research bench.
**What it is:** An interactive browser research exhibit that progressively downloads eight nested slices of Paradigma’s Limite-1B-Violetto, reconstructs a zero-masked GGUF and generates selected answers locally. It is not a general-purpose assistant that gains reliable skills incrementally.

---

## Verdict

📚 **Study — unusually well-evidenced progressive-weight experiment, not a production inference platform.** The strongest contributions are explicit download consent, exact-mask replay, hash-checked bundles and unusually candid negative results. The small first download still requires a full-sized working image, early degrees are highly question-specific, and the visual activity replay must not be mistaken for live mechanistic explanation.

## What It Is

The “quarry” represents compressed model packs as stones, adds them when verified downloads finish, and offers questions supported by each degree. Only the complete model permits arbitrary text. Listed answers are generated, not replayed: the inference result is checked against a digest of prompt IDs, output IDs and text, including termination. A separate prerecorded native activity trace is fetched after an exact answer to animate the quarry. [1][1] [2][2] [3][3] [4][4]

The central experimental result is non-monotonicity: downloading more weights can break an earlier answer. Consequently, the app keeps the cumulative bundles but executes a selected question with its original degree’s mask. This is a collection of tested paths through one model, not eight progressively better general chatbots. [2][2] [5][5]

## Stack

| Layer | Tech |
|---|---|
| Presentation | Handwritten HTML/CSS/JS, custom WebGL treemap/quarry renderer |
| Inference | wllama 4.0.0 / llama.cpp WASM, CPU, one thread, no GPU layers |
| Assembly | Dedicated worker, gzip streams, zero-initialized GGUF image |
| Persistence | Verified compressed bundles in Cache Storage; disposable GGUF in OPFS; one localStorage diagnostic |
| Coordination | Origin-wide named Web Lock for the working image |
| Hosting | Static site; pinned Hugging Face bundle revision |
| Development | Python standard-library preparation; optional Bun preview; Playwright checks |
| Research | Python/PyTorch/Transformers and native C++ bench, separate from visitor runtime |

## Key Features

### Real byte accounting, not an install-size illusion

Independent parsing of the committed catalogs found **2,531 packs in 137 bundles**, **581,895,302 compressed bytes**, **669,623,744 bytes per working image**, and **533 questions**. New-question counts are 1, 23, 56, 105, 177, 111, 30 and 30. This agrees with the README’s eight-degree table. Runtime, UI, trace downloads and HTTP overhead are additional. The first 65.8 MB buys one tested question, not general reasoning. [1][1] [6][6]

### Exact replay is meaningful but narrow

All **533 committed question digests** matched an independent recomputation from the committed trajectories and reference text. That proves internal agreement between these files, not that the model generated them correctly or that the references are mathematically sound. The browser additionally requires a normal stop and final token 151643 before accepting a digest. Free input has no reference digest and is not certified. [3][3] [6][6]

### Research records include failure rather than only a success reel

The evidence documentation records zero successes on 800 discovery prompts for three sub-200 MB masks and zero on 200 held-out prompts for the selected finalist in an earlier experiment. The later ladder selects from a pool already answered by the full model and repeatedly uses that pool during development; its 533 displayed questions are not an untouched accuracy benchmark. The research documents constant-answer bias, browser/native rounding differences, broken joins, and corrections to initially wrong reference digests. These disclosures are a major strength. They do not establish generalized mathematical skills or a minimum model size. [5][5] [7][7]

## Architecture

1. **Catalog and consent:** the UI reads the index/questions and inventory of cached bundle keys. A chosen question or “Continue” determines the missing hashes the worker is allowed to fetch; opening the page is designed not to load weights or the WASM runtime. [2][2] [8][8]
2. **Assembly:** three concurrent download lanes within one assembly worker fetch groups from one pinned HTTPS release. Each new response is fully buffered, checked for SHA-256 and size, then cached. Members are gzip-decompressed into segment descriptors and scattered into a full, initially zeroed image. The worker writes OPFS in 4 MiB blocks and exits before inference. [4]
3. **Inference lifetime:** a Web Lock protects the fixed working-file name. Lock acquisition times out after 1.5 seconds rather than waiting indefinitely for another live model. Changing degrees closes the previous model and recreates the mask; questions at the same loaded degree can reuse that model. [2][2] [3][3]
4. **Generation and display:** context is 1,024 tokens, batch/microbatch 64, deterministic sampling settings, and a 16-token or 384-token output ceiling. Display uses textContent rather than treating generated text as HTML. There are no model tools, shell actions, accounts or server-side answer generation in the reviewed application path. [2][2] [3][3]
5. **Visualization:** stone volume tracks compressed bytes. Live token IDs locate vocabulary rows; silver-band activity comes from native prerecorded traces fetched after exact matching. It is neither a live activation capture nor proof that a highlighted pack caused the answer. [2][2] [9][9]

## Correctness, Security, Privacy and Authority

**Good boundaries.** New bundle downloads require membership in the per-operation consent list. Fetches omit credentials and referrers. Hashes and immutable release URLs resist accidental corruption and remote bundle replacement relative to the trusted index. Runtime preparation pins version 4.0.0 and verifies the extracted JS/WASM files against hard-coded hashes. Generated/user text is rendered as text. The model has no action authority beyond producing output. [2][2] [3][3] [4][4] [10][10]

**Trust still starts with the page.** The index and script are served together; a compromised origin can change both hashes and code. Cache hits are reused without rehashing, so the scheme is not a defense against same-origin script tampering or corrupted cached entries. The assembly decoder trusts segment counts, offsets and decompressed data from the release rather than validating a hostile arbitrary format. Hash checks make the normal pinned distribution a narrower trust boundary, but do not make this a general untrusted-GGUF loader. [4]

**Privacy is local inference, not network invisibility.** No prompt-upload path was found in the reviewed application modules. Hugging Face/CDN still sees IP addresses and requested bundles, revealing degree selection. Additionally, after an exact listed answer the site fetches `traces/<question-id>.u8`: that question-specific filename can reveal the selected canned question to the static host. Free answers have no such recording fetch. This distinction matters more than the broad phrase “runs locally.” No telemetry service or chat-history persistence was found in the reviewed path; third-party runtime internals were not independently audited. [2][2] [3][3] [4][4]

**Hardening priorities.** Revalidate cached bytes when corruption is suspected; bounds-check descriptor expansion and output writes; cap incoming and decompressed data before allocating; provide an explicit cache-management interface; document the question-trace request leakage. Do not present these static concerns as demonstrated exploits.

## Resource Bounds, Persistence and Recovery

- **Download saving is not memory saving:** even degree I allocates the full 669.6 MB Uint8Array and reserves a similarly sized temporary file. Concurrent compressed responses and decompressed members add transient memory; later WASM loading adds its own allocation needs. At full download, bundle bytes plus the temporary file alone total roughly **1.25 GB** of site storage before overhead/runtime. No independently measured peak RAM is available. [3][3] [4][4] [6][6]
- **Some bounds are explicit:** three download lanes, one active working model per origin, fixed context/output limits and a busy UI guard. Fetch/assembly/model loading do not have a global wall-clock budget; model-opening temporarily hides cancellation. The token-context rejection occurs after tokenization, so it is not a general input-byte allocation cap. [2][2] [3][3] [4][4]
- **Resume is per complete bundle:** successful cache writes survive pause/reload, subject to eviction. Interrupted fetches are not range-resumed; incomplete bundles are downloaded again. Pending Cache.put operations are drained before reporting pause, preventing a misleading immediate resume inventory. No automatic retry loop was found. [4]
- **Crash recovery is deliberately limited:** reopening queues cleanup behind the Web Lock, removes an idle temporary image and marks an in-progress diagnostic interrupted. Diagnostic state stores degree/phase/outcome, not prompts. A reload is indistinguishable from a crash. Cache Storage is evictable, and the app is not an offline-installable PWA: an already open page can answer from saved weights, but a cold offline visit is not guaranteed. [2][2] [3][3] [11][11]
- **Origin coupling:** bundle caches are path-namespaced, but working-file lock/name and diagnostic key are origin-wide. Separate deployments sharing one origin can therefore contend for the working image and diagnostic. A dedicated origin is simpler operationally. [2][2] [3][3]

## Tests, CI and Maturity

The repository contains substantive checks rather than only screenshots. The data checker validates pack/stage correspondence, vocabulary mappings, trace lengths and reference digests. Load checks reject unsolicited runtime/weight/trace requests and enforce 299,500 decoded bytes for the static entry or 104,100 compressed bytes for the bundled preview, plus layout checks. Acceptance drives Chromium through all degrees, pause/resume, offline answers, free input, earlier-mask replay and display edge cases. Normal acceptance samples up to three questions per degree; `ALL=1` expands to the full question set. [8][8] [12][12]

Anonymous GitHub metadata observed on 2026-12-09 reported **0 stars, 0 forks, 0 open issues and no releases**, with last push 2026-12-07. The reviewed commit is dated 2026-12-07 UTC. Public Actions metadata reported Checks and Pages success on this exact SHA; Acceptance success was observed on PR head `4cf21fd280975d6848b29c3a419a3e68bc88d141`, **not independently rerun or established on the merge SHA**. Popularity and workflow status are not safety certificates. [13]

Research logs describe broader browser tests, but phone simulator results are not real low-memory phone validation, and the documentation preserves unexplained false “fits” fields. Research scripts are historical artifacts with machine-specific paths and older pack assumptions, not a turnkey reproducible research environment. No dependencies were installed, no upstream tests were executed and no actual live inference, mobile compatibility, model authenticity or runtime vulnerabilities were independently tested. [5]

## Licenses and Dependencies

The root MIT license credits Daniel Rodríguez. The repository separately ships Apache-2.0 model terms and a notice naming Paradigma’s checkpoint, mradermacher’s quantization, pinned upstream revisions, original model hash and lossless packaging changes. wllama and llama.cpp retain their MIT notices; Nothing You Could Do retains SIL OFL terms. Do not describe the entire distribution as MIT or discard model/font notices when repackaging. The upstream license chain was read from shipped notices, not independently legally verified against every upstream artifact. [14]

The browser has a small first-party dependency surface and no npm build requirement for the ordinary static path. Preparation still downloads trusted executable runtime files. CI installs pinned Playwright 1.62.1 without a lockfile; Actions are version-tagged rather than commit-pinned, and optional preview CI uses setup-bun without a Bun version shown. Research dependencies are explicitly versioned in a separate requirements file, but full environment reproducibility and transitive dependency safety were not established. [10][10] [12][12] [15][15]

## Comparison

| Goal | Violetto by Degrees | Better-fit alternative |
|---|---|---|
| Teach progressive weight selection and its limits | Strong: inspectable packs, exact masks, failure records | No generic chat UI directly replaces this experiment |
| Embed browser GGUF inference | Bespoke single-model exhibit | [wllama](https://github.com/ngxson/wllama): use the underlying library directly without quarry/research coupling |
| Build a general browser assistant | Limited context, fixed model, no early free input | [WebLLM](https://github.com/mlc-ai/web-llm): investigate its WebGPU-oriented application stack and supported models |
| Run local GGUF models outside a browser | OPFS/quota/browser constraints | [llama.cpp](https://github.com/ggml-org/llama.cpp): native inference tooling, trading browser-only delivery for installation |
| Investigate PyTorch activations/interventions | Historical specialized mask-learning scripts | [NNsight](https://github.com/ndif-team/nnsight): intervention tooling, not a substitute for byte-bank packaging |

These are architectural fit comparisons, not current-version benchmarks or security audits. Prefer the existing inference library for an application; study this project when the experimental interaction itself is the goal.

## Self-Hosting Notes

The documented ordinary path is Python 3.10+ preparation followed by static hosting; preparation obtains only runtime assets unless bank reconstruction is explicitly requested. Production requires a secure context, browser storage support, Web Locks/OPFS and substantial quota/RAM. The bundle URL is hard-coded to the pinned Hugging Face release: hosting the HTML yourself does **not** make the model supply chain self-contained. A full mirror needs deliberate URL/index/runtime management and license preservation. The optional Bun preview server binds loopback and is a development convenience, not an authenticated production service. [4][4] [10][10] [11][11] [16][16]

Before treating it as a deployment candidate, independently run all 533 browser cases, test real constrained devices and eviction/recovery, verify cache corruption behavior, and measure actual peak RAM. For sensitive use, inspect all runtime/network behavior and eliminate or explicitly consent to question-identifying trace requests.

## Evidence

All repository links below are pinned to the reviewed SHA; public API observations are mutable snapshots.

[1]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/README.md
[2]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/quarry.js
[3]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/inference.js
[4]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assemble.js
[5]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/research/ladder/README.md
[6]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/bank/index.json
[7]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/evidence/README.md
[8]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/tools/load-check.mjs
[9]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/docs/quarry.md
[10]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/tools/prepare.py
[11]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/docs/degrees.md
[12]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/tools/browser-check.mjs
[13]: https://api.github.com/repos/sadasant/violetto-by-degrees/actions/runs?per_page=5
[14]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assets/MODEL-NOTICE
[15]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/.github/workflows/checks.yml
[16]: https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/tools/preview.py

Additional exact-revision evidence: [question catalog](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/questions.json), [reference text](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/evidence/ladder-questions.csv), [trajectories](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/recipe/trajectories.json), [data checker](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/tools/data-check.py), [acceptance workflow](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/.github/workflows/acceptance.yml), [Pages workflow](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/.github/workflows/pages.yml), [root MIT license](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/LICENSE), [model Apache license](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assets/MODEL-LICENSE), [runtime notices](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assets/WLLAMA-LICENSE), [llama.cpp notice](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assets/LLAMA-CPP-LICENSE), [font license](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/site/assets/OFL-Nothing-You-Could-Do.txt), [research dependencies](https://github.com/sadasant/violetto-by-degrees/blob/b8ded665003540e9a6b27d1c3abfb78f1daa1f48/research/transfer/requirements.txt).

---

**Attribution:** Daniel Rodríguez / sadasant, Violetto by Degrees; MIT original materials, with separately licensed model/runtime/font components. No source code or model weights redistributed in this review.
