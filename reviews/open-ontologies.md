# Open Ontologies (fabio-rovai/open-ontologies)

**Repo:** https://github.com/fabio-rovai/open-ontologies
**License:** MIT engine (Copyright 2026 Fabio Rovai); third-party data/fixture terms apply.
**Reviewed:** 2026-11-30 (UTC)
**Revision:** `ef583f5ed26d73bce447d0c659d783d3a74e4925` (main; committed 2026-11-24). Scope: Rust CLI/MCP, graph/lifecycle/validation boundary, Lean certificate sources, representative data/tests, Python and Studio manifests, CI/documentation. Not an exhaustive audit.
**Verification:** Static inspection and anonymous GitHub metadata only. No installs, source execution, builds, reasoner runs, model downloads, paid services or live deployment probes. Committed measurements were not reproduced.
**Stack:** Rust 2024, Oxigraph/SQLite, rmcp/Axum, Lean 4; optional ONNX/WASM/SQL; Python; Tauri 2/React 19 Studio.
**What it is:** An ontology engineering and change-control engine with machine-checkable reasoning certificates, not simply a catalog of ready-to-use ontologies.

---

## Verdict

⚠️ **Interesting — unusually explicit proof boundaries, but not a universal ontology validator or autonomous production gate.** The certificate design and refusal vocabulary deserve serious evaluation. Partial standards coverage, powerful mutation/network tools, sample clinical mappings and a failing scheduled audit prevent a blanket deploy recommendation. Pilot a pinned, non-sensitive corpus with independent validation and approval before apply.

## What It Is

Fabio Rovai’s project combines RDF ingestion, SPARQL, rule reasoning, SHIQ-style tableaux, SHACL, alignment, lifecycle planning and MCP. A marketplace points at 33 ontology sources; the main deliverable is the engine around them. CLI, HTTP, Python and desktop interfaces have different dependencies and authority surfaces. [S1, S2]

Its strongest idea separates an untrusted producer from a small checker: archive assertions and derivations, then check those bytes with Lean. Entailment under built-in rules, entailment under supplied assumptions, engine opinion and undetermined are different results. The theorem proves consequences of its encoded input/model, not that the input describes reality or a clinical mapping is appropriate. [S3, S4]

## Stack

| Layer | Technology / consequence |
|---|---|
| Engine | Rust CLI; rmcp MCP; Axum HTTP |
| Graph | Oxigraph 0.5 fork pinned to `37db8e1522585ed2f9aa994be6c5c716859af5c8`; snapshot/literal-preservation patches add maintenance responsibility |
| State | SQLite plans, versions, lineage and feedback; RDF persistence explicitly configured |
| Proof | Core Lean 4; additional Isabelle/Rocq/Dafny/Aeneas work not independently verified here |
| Optional | tract-onnx/tokenizers, wasmi, PostgreSQL/DuckDB; empty default Cargo feature set |
| Interfaces | Python companion; Tauri 2, React 19, Vite and Tailwind Studio |

Manifest version is 2.1.0, Rust minimum 1.89. Latest release observed: **v2.1.0**, published 2026-10-23, annotated tag resolving to **ef6e781c71aaccaa35c2a1cd06169f0c862d5769**. Released binaries are not the reviewed main snapshot. Anonymous API snapshot: 3,128 stars, 347 forks, 6 open issues/PRs combined; last push 2026-11-24. Popularity is not validation. [S2, M1–M3]

## Key Features

### Certificates with a bounded claim

The inspected `certificate_sound` theorem consumes a successful `checkCert` and establishes entailment of each conclusion; its source includes an axiom-footprint guard. The emitter, serialized input, graph selection, compiler/runtime and checker invocation still matter. This is not verification of the entire Rust application. A digest binds bytes, not world truth, authorship or temporal history. Scope records are useful evidence, but Lean does not validate the chosen store scope. [S3, S4]

Current tool documentation derives **29 fixpoint rules out of 78 OWL RL rules**, plus 10 detected clash rules; 7 false-concluding rules are not detected. No clash is not a consistency proof. The DL path lacks nominals and approximates/skips some datatype constructs. Neither successful parsing nor a green certificate establishes complete OWL 2 DL/RL conformance. [S5]

### SHACL has two evaluators

Committed baselines pin W3C suite revision `94d8bc2bd4fc4fdc6f2964d1ec4a892329e05f06`:

| Committed baseline (120 cases) | Pass | Fail | Undetermined |
|---|---:|---:|---:|
| Rust: focus/shape/component set | 73 | 13 | 34 |
| Rust: full report tuple multiset | 65 | 21 | 34 |
| Lean evaluator | 91 | 0 | 29 |

These are checked-in results, not this review’s runs. Zero failures in the Lean subset is not full support. The verified bridge refuses to invent a Boolean when the checker is absent/unreadable; ordinary validation exposes skipped constraints and null verdicts. Documentation admits double-counting a node selected by multiple target declarations. Gate on completeness and skipped constraints, not only a headline pass. [S6–S8, S22]

### Planning does not authorize a change

Plans compare structure, consequences and logical defects, persist IDs, and retain the latest 100 plans. Proposed content is the **complete desired state**: omitted individuals can be deleted. Apply does not refuse a high-risk/inconsistent plan merely because analysis found a problem. Monitor policy is separate and force can bypass it; plan exit zero does not mean safe. Latest-plan defaults are session-scoped, but explicit IDs can deliberately cross that boundary. Put approval and caller isolation above the interface. [S9]

### Data and ontology validity require judgment

HQDM provenance distinguishes RDFS from OWL, recorded HermiT opinions and incomplete datatype modeling. This is better than presenting every count as a proof. Missing explicit class declarations are lint findings, not automatically invalid RDF/RDFS: class status can be inferred from use, and class/property categories need not be disjoint. Domain semantics still need experts. [S10]

The clinical builder is a literal `SEED_DATA` list with broad source comments, not a downloader of versioned official mappings. Samples marked equivalent/related lack per-row release/provenance/validation evidence. A tracked Parquet file exists at this revision despite the CI guide saying the data is ignored/absent. Do not use it as clinical decision support or infer exact semantic equivalence from matching labels. [S11, S12, S23]

## Architecture

CLI/MCP operations reach shared graph and state services. Oxigraph holds RDF, SQLite holds metadata/saved versions, and portable certificates go to separate checkers. Default graph storage is in-memory: separate load/reason processes can otherwise certify an empty graph. Multi-invocation work needs persistent mode and a deliberate data directory. [S1, S13]

Named versions serialize **N-Quads**, preserving graph names. Rollback reads the saved format and calls replacement after parsing; graph writes use transactional machinery rather than naive clear-then-parse. This is a meaningful recovery foundation, not proof of crash-safe consistency across RDF, SQLite, external endpoints and certificates. Back up related artifacts together and test restores; a certificate is not a full database backup. [S13, S14]

Documentation can drift: the trusted-base page contains two TCB-8 accounts with different inferred-graph leakage descriptions, and known limitations retain older scope wording. Prefer pinned code/tests over a single paragraph when determining what a proof covers. [S4, S8]

## Security, Privacy, Authority and Cost

- **Prefer local transport initially.** HTTP defaults to loopback, supports optional bearer auth, checks Host and caps MCP bodies at 4 MiB by default. No built-in TLS; permissive CORS. A token grants broad access, not per-user graph authorization. Do not expose it as an unauthenticated multi-tenant service. [S15, S16]
- **MCP is an operator interface.** Pull/push, file loads, apply and rollback read or mutate data. `onto_pull` passes caller URLs to `reqwest::get`; the inspected helper has no private-address filter, response-size ceiling or explicitly configured timeout. This is an egress/server-side request and resource risk with untrusted callers, not a live-tested exploit. Restrict filesystem/network access outside the process. [S5, S13]
- **Local-first is not always offline.** Marketplace downloads and remote SPARQL are explicit network paths; optional remote embeddings POST text with an optional bearer key to a configured provider. Graph content and errors may be sensitive. Default local reasoning needs no paid model API; providers, compute, storage and proof toolchains can cost money. No calls/spend occurred here. [S13, S17, S18]
- **Plugins/checkers need operational trust.** WASM fuel does not make malicious intent safe to grant graph authority. Pin dependencies/checkers, use least privilege, protect archives, and never let source text or model output authorize apply silently. [S15]

## Licensing and Reuse

Root MIT permits engine reuse with copyright/permission notices. It does **not** relicense imported ontologies or terminology. Built-in marketplace entries contain URLs/formats but no license field; many follow mutable main/latest or HTTP URLs. Record independently verified versions, digests and licenses for each import. [S17, S19]

W3C fixtures carry the W3C Software and Document License; HQDM provenance names Apache-2.0/Crown Copyright. Clinical seed comments do not establish a complete SNOMED CT/WHO/NHS redistribution grant or clinical validity. Check supplier terms and geographic/use restrictions before distributing derived packs. No source code, ontology data or mappings were extracted. [S10, S11, S20]

## Tests, CI and Evidence Quality

Static inventory found 265 top-level Rust integration-test files, certificate fixtures, property tests, W3C baselines and a CI-gate coverage convention. `OO_REQUIRE_FIXTURES=1` makes missing toolchains fail selected jobs rather than silently skip. Optional embedding tests need model files; some corpus/clinical tests can skip. File counts are not coverage. [S12]

At retrieval, the exact reviewed SHA’s **CI succeeded**, while the latest observed scheduled **Audit failed** in the step that installs cargo-audit and audits Cargo.lock. Public annotations give only exit code 1; no specific advisory diagnosis was obtained. Audit workflow comments explain that existing advisories can be warnings in ordinary CI. Successful CI therefore does not establish a clean dependency audit. [M4, M5, S21]

No project tests or formal proof builds ran here. Reasoner completeness, published performance, checker binaries, model accuracy, production recovery and dependency exploitability remain unverified. This is a source-grounded evaluation, not security or ontology certification.

## Comparison

| Need | Open Ontologies | Existing alternative / tradeoff |
|---|---|---|
| Human authoring | Broad lifecycle/agent integration | [Protégé](https://protege.stanford.edu/): purpose-built interactive editor; retain expert review |
| OWL DL oracle | Native bounded tableaux with unknowns | [HermiT](https://www.hermit-reasoner.com/): independent reasoner comparison; JVM and different integration |
| SHACL | Rust path plus checked Lean subset | [pySHACL](https://github.com/RDFLib/pySHACL): focused independent implementation; compare actual constraints/full reports |
| RDF service | Oxigraph plus governance/proofs | [Apache Jena](https://jena.apache.org/): established RDF/SPARQL/SHACL components; more assembly for this workflow |

These are complementary baselines, not feature-equivalence claims. Prefer an existing editor/validator when certificate artifacts and lifecycle integration are unnecessary.

## Self-Hosting Notes

Pilot a pinned release/source in isolation; verify optional features in the actual binary. Use stdio or loopback, explicit persistence, non-sensitive inputs, restricted egress and bounded reasoning. Separate original assertions from materialized inferences; record temporal scope and rule-table identity with certificates. Require review of unknown/skipped results and high-risk plans before mutation. Archive checker versions and test restore before production. One engine binary does not mean every Lean checker, model or external solver is included. [S1–S5, S9, S15]

## Evidence and Provenance

Source links below pin the reviewed SHA. Public metadata retrieved anonymously on 2026-11-30 UTC. Source claims were inspected, not executed.

- **S1:** [README.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/README.md)
- **S2:** [Cargo.toml](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/Cargo.toml)
- **S3:** [lean/OOCert/Soundness.lean](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/lean/OOCert/Soundness.lean)
- **S4:** [docs/trusted-computing-base.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/docs/trusted-computing-base.md)
- **S5:** [src/server.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/server.rs)
- **S6:** [tests/w3c_shacl_baseline.json](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/tests/w3c_shacl_baseline.json)
- **S7:** [tests/fixtures/shaclcore/baseline.json](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/tests/fixtures/shaclcore/baseline.json)
- **S8:** [docs/lean-certificates.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/docs/lean-certificates.md)
- **S9:** [docs/lifecycle.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/docs/lifecycle.md)
- **S10:** [docs/assets/hqdm/PROVENANCE.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/docs/assets/hqdm/PROVENANCE.md)
- **S11:** [scripts/build_crosswalks.py](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/scripts/build_crosswalks.py)
- **S12:** [docs/ci-gates.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/docs/ci-gates.md)
- **S13:** [src/graph.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/graph.rs)
- **S14:** [src/ontology.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/ontology.rs)
- **S15:** [SECURITY.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/SECURITY.md)
- **S16:** [src/main.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/main.rs)
- **S17:** [src/marketplace.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/marketplace.rs)
- **S18:** [src/embed_remote.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/embed_remote.rs)
- **S19:** [LICENSE](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/LICENSE)
- **S20:** [tests/w3c-shacl/LICENSE.md](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/tests/w3c-shacl/LICENSE.md)
- **S21:** [.github/workflows/audit.yml](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/.github/workflows/audit.yml)
- **S22:** [src/shacl_verified.rs](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/src/shacl_verified.rs)
- **S23:** [data/crosswalks.parquet](https://github.com/fabio-rovai/open-ontologies/blob/ef583f5ed26d73bce447d0c659d783d3a74e4925/data/crosswalks.parquet)
- **M1:** [Public metadata / workflow run](https://api.github.com/repos/fabio-rovai/open-ontologies)
- **M2:** [Public metadata / workflow run](https://github.com/fabio-rovai/open-ontologies/releases/tag/v2.1.0)
- **M3:** [Public metadata / workflow run](https://api.github.com/repos/fabio-rovai/open-ontologies/git/tags/65da21d2fd16b99200917550897b37064110737f)
- **M4:** [Public metadata / workflow run](https://github.com/fabio-rovai/open-ontologies/actions/runs/45318967222)
- **M5:** [Public metadata / workflow run](https://github.com/fabio-rovai/open-ontologies/actions/runs/46272807259)

---

**Attribution:** Fabio Rovai / [fabio-rovai/open-ontologies](https://github.com/fabio-rovai/open-ontologies), MIT engine; third-party data and fixture terms apply. Independent static review.
