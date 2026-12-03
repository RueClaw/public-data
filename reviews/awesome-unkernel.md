# Awesome Unkernel (jauntsh/awesome-unkernel)

**Repo:** https://github.com/jauntsh/awesome-unkernel
**License:** CC0-1.0 for the list; linked projects retain separate terms.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** a4961bfb6003fec343c0f767e488487f08105a61, main, committed 2026-12-02T17:43:26Z. Scope: all four tracked files and sampled primary documentation.
**Verification:** Static review. Anonymous HTTPS clone and metadata retrieval succeeded; nine representative pinned repository READMEs retrieved successfully. No installs, builds, source execution, accounts, paid calls, model downloads, demos, live service probes or upstream tests.
**Stack:** Markdown; GitHub Actions and Lychee. No application runtime, package manifest or lockfile.
**What it is:** A discovery catalog of Unkernel projects, not the underlying Linux/WebAssembly runtime or a security certification program.

---

## Verdict

📚 **Study — useful ecosystem map, not a vetted sandbox shortlist.** Broad categories and concrete descriptions make this a good starting point for browser Linux experiments, teaching and embedded guest runtimes. Its acceptance bar is light, and link-check success does not establish capability, maintenance or hostile-code containment. Read each candidate’s primary documentation before adopting it.

## What It Is

The README contains **173 entries across 16 catalog sections**, from Official through Related, excluding contents and discovery instructions. It covers agents, containers, desktops, applications, interactive documentation, learning, networking, edge services, mobile, libraries, kernels, forks and articles. It credits pi0x’s original survey in pithings/unkernel issue #63. These are heterogeneous projects, not 173 interchangeable or independently verified runtimes. [1]

Canonical-source search across the public repository and README found no existing review of this list. The [existing public Unkernel review](unkernel.md), dated 2026-11-25 at 96e4bd7ebb54b93ad5ec68feab4eda94b3073927, provided historical context only. Selected runtime documentation and boundary files were fetched afresh at 2a585ee1b15a55e90da691eca9f71b908ad911bc; this is not a full refresh of that separate runtime review. [5][6][7]

## Stack

| Layer | Implementation |
|---|---|
| Catalog / entry point | README.md, one-line descriptions and source/demo links |
| Editorial policy | CONTRIBUTING.md |
| Automation | One workflow checking README and CONTRIBUTING with Lychee |
| License | Full CC0 1.0 legal text |
| Runtime / auth / database | None here; properties of separately linked projects |

## Key Features

### Useful taxonomy and restrained descriptions
Category breadth makes unusual applications discoverable without sifting through search results. Contribution rules require alphabetical placement, one project per PR, descriptive rather than promotional language, and repository links with optional demos. They reject mirrors and README translations. Separate Forks and Related sections distinguish ecosystem projects from official components. [1][2]

### Repeatable discovery, weak qualification
The README documents searches for repository mentions, code links, package dependencies and issues. These discover candidates; a mention or dependency does not prove working integration. The policy accepts a live demo **or a README explaining how to run it** as enough for “public and works,” welcomes self-submissions, and asks for removal of archived, dead or no-longer-relevant entries. It requires no independent reproduction, license disclosure, version pins, threat models or support guarantees. [1][2]

### Visible upkeep, permissive link checks
Recent commits add projects, update SDK/package descriptions and remove a project whose repository and demo reportedly returned 404. The reviewed head adds 35 projects. Metadata observed on 2026-12-03 reported 54 stars, 3 forks, 0 open issues/PRs combined and last push 2026-12-02T17:43:53Z. Releases and tags endpoints returned empty arrays: pin the commit, not an invented release version. Popularity is not a security measure. [15][16][17][20]

The workflow runs on main pushes, PRs, a weekly schedule and manual dispatch, with read-only contents permission and failure enabled. It explicitly accepts **403 and 429 alongside 200 and 206**. That tolerates blocking/rate limits but green does not establish every target is accessible. Actions use major tags rather than immutable commit pins. A successful upstream run was observed at the exact reviewed SHA; it is not testing performed here. [4][18]

## Architecture and Selection Quality

All four tracked files are text: README, CONTRIBUTING, LICENSE and the link workflow. There is no backend, agent, Linux image, emulator or deployment to audit. The architecture is editorial taxonomy plus link maintenance. Categories mix applications, teaching exercises, experimental extensions and forks. The owning organization also appears through Jaunt; self-submission is expressly allowed. This is an ecosystem directory, not an independent comparative ranking. [1][2]

Most entries link source repositories, but Flatfish links only a hosted application, and some demo URLs use plain HTTP. The list lacks per-entry license, last-reviewed date, stability tier and evidence of a successful run. These are documentation and transport gaps, not proof of maliciousness. Before procurement use, add those fields and distinguish upstream, derivative, tutorial and production-oriented projects. [1]

## Representative Link and Claim Checks

Anonymous GitHub commit metadata and pinned raw README retrieval succeeded with HTTP 200 for the nine repositories below on 2026-12-03. The purposive sample spans official runtime, security tools, containers, embedding, checkpointing, a related directory and two alternatives. This establishes reachable documentation, not working demos or verified security. The initial uppercase README path for v86 returned 404; checking its actual Readme.md resolved that filename mismatch, not a dead repository.

| Sample | Evidence and assessment |
|---|---|
| Unkernel [5] | Confirms compiled Linux kernel, emulated userspace and host integrations. Subsecond boot remains an upstream performance claim, not a reproduced measurement. |
| Airlock [8] | Confirms temporary guests, fake secrets, package scanning and network policy. Its Limits section says clean does not prove safe and documents evasion, architecture and coverage gaps. |
| rs-agent-sandbox [9] | Seven-lesson Rust/Node exercise covering DNS policy, limits, audits and approval before applying patches. Educational evidence, not containment assurance. |
| tabc [10] | OCI runtime with Chromium/Unkernel and host volume/network integration. “The tab is the sandbox” is author framing, not a tested escape-resistance result. |
| Roomette [11] | Linux in a Go process without cgo/hypervisor/helper process. Current docs describe its own maintained kernel port and experimental x86-64 guests; the list hides compatibility distinctions. |
| Jaunt [12] | Memory/disk/terminal checkpoints, matching-build and CPU constraints, reset TCP connections and host mounts staying on their original host. Full share links contain secret key material. |
| awesome-sandbox [13] | Wider directory of cloud sandboxes, microVM runtimes and development environments. |
| v86 [14] | PC/x86 emulation with omissions including 64-bit extensions and multicore; not a drop-in arm64 substitute. |
| Firecracker [19] | Hardware-backed microVMs; overall security explicitly depends on proper host configuration. An alternative, not an equivalent list entry. |

## Security and Isolation

**The list itself grants no runtime isolation.** “Sandbox,” “private,” “isolated” and “disposable” summarize different host capabilities and threat models. Temporary storage alone does not constrain egress, protect credentials, authenticate users or impose resource limits. An Awesome badge is not a certification.

Fresh upstream evidence supports two concrete cautions: current Unkernel preview source explicitly calls guest pages **same-origin, trusted content only**. Current Node direct networking grants the guest the process’s reachability and implements both TCP and UDP with the host resolver. The README separately documents networking choices and host mounts. These are deliberate capabilities, not demonstrated wasm escapes; wrappers must restrict what they expose. The findings concern the selected upstream revision, not every project in this catalog. [5][6][7]

Airlock documents restricted destinations, a sink, fake secrets and signed shared verdicts, but also HTTPS visibility limitations, environment-sensitive malware, uncovered dependency types and bypassable shims. Its own docs say it helps rather than enforces policy. rs-agent-sandbox implements policy/review outside the guest and documents a host-execution mode. Neither project name nor catalog category describes all execution paths. [8][9]

Before running untrusted agents, inspect the version’s DNS/IP/redirect egress controls, mounts, secret handling, preview origins, resource limits, authentication and patch/export approval. For hostile multitenancy consider an independently configured outer isolation boundary. No exploits were attempted and no project was certified safe.

## Licensing and Reuse

The actual license is CC0 1.0, with copyright/database-rights waiver and fallback license. It disclaims warranties and does not grant patent or trademark rights. Reusing the catalog does not relicense linked source, binaries, distributions, models or services. Audit their terms separately before redistribution. The historical runtime review describes mixed component licenses; this review does not re-audit the current runtime’s complete license tree. No upstream code was extracted. [3]

## Comparison

| Option | Best use | Tradeoff |
|---|---|---|
| This list | Discover Unkernel projects by use case | Wide coverage, shallow evidence |
| Official Unkernel docs [5] | SDK contracts and host capabilities | Runtime authority, not ecosystem ranking |
| awesome-sandbox [13] | Widen sandbox discovery | Still requires project verification |
| v86 [14] | Browser PC/x86 compatibility experiments | Different target and missing features |
| Firecracker [19] | Server hardware-backed microVM designs | Infrastructure and host discipline; not in-browser |

These are fit comparisons, not performance measurements or fresh security audits.

## Self-Hosting Notes

Nothing here needs deployment: read or mirror the Markdown with useful attribution. Before trying a linked project, read its pinned docs, license and security model; keep valuable credentials and data out, and expose only needed capabilities. Do not run discovery commands or demos merely because they appear here. No deployment was performed.

## Verification and Limitations

Reviewed all four files, counted entries, checked anonymous metadata/releases/tags and upstream link CI, and sampled nine pinned READMEs plus two current runtime boundary files. No exhaustive link crawl, source audit of all 173 entries, demo interaction, package installation, benchmark or runtime test. HTTP success means retrieval only. Unpinned links and metadata can change. Independent analysis, not maintainer endorsement.

## Evidence

Catalog citations use the reviewed revision; sampled documents have separately resolved revisions. Metadata and Actions observations are time-dependent, observed 2026-12-03 UTC.

[1]: https://github.com/jauntsh/awesome-unkernel/blob/a4961bfb6003fec343c0f767e488487f08105a61/README.md
[2]: https://github.com/jauntsh/awesome-unkernel/blob/a4961bfb6003fec343c0f767e488487f08105a61/CONTRIBUTING.md
[3]: https://github.com/jauntsh/awesome-unkernel/blob/a4961bfb6003fec343c0f767e488487f08105a61/LICENSE
[4]: https://github.com/jauntsh/awesome-unkernel/blob/a4961bfb6003fec343c0f767e488487f08105a61/.github/workflows/links.yml
[5]: https://github.com/pithings/unkernel/blob/2a585ee1b15a55e90da691eca9f71b908ad911bc/README.md
[6]: https://github.com/pithings/unkernel/blob/2a585ee1b15a55e90da691eca9f71b908ad911bc/web/src/preview.ts
[7]: https://github.com/pithings/unkernel/blob/2a585ee1b15a55e90da691eca9f71b908ad911bc/js/node/net.ts
[8]: https://github.com/onequbitaway/airlock/blob/c78f7defcd4e5be5cd6278a6fbe9a2ab00b889c6/README.md
[9]: https://github.com/edgflow/rs-agent-sandbox/blob/ff875a83b465b92b5a603b829ef1b8af8ff5f1d8/README.md
[10]: https://github.com/fzakaria/tabc/blob/5bb5fe1f0c7b9f0c04666e740cb86fa323807eca/README.md
[11]: https://github.com/adrianliechti/roomette/blob/939346840a802299e57e9513500c667818f640b6/README.md
[12]: https://github.com/jauntsh/jaunt/blob/c9cc92ad93ce044acfa03309bf0f89414a26cfd1/README.md
[13]: https://github.com/tonguesking/awesome-sandbox/blob/939dc49c7985f4ee6f0ed44a01a076e55a478051/README.md
[14]: https://github.com/copy/v86/blob/3d290f2fcdde31e41a70374fc87fc6ba19bc6849/Readme.md
[15]: https://api.github.com/repos/jauntsh/awesome-unkernel
[16]: https://api.github.com/repos/jauntsh/awesome-unkernel/commits?per_page=5
[17]: https://api.github.com/repos/jauntsh/awesome-unkernel/releases
[18]: https://github.com/jauntsh/awesome-unkernel/actions/runs/46934390517
[19]: https://github.com/firecracker-microvm/firecracker/blob/965ce68f75bf7e2ebeca8f710efbe922ccec14c2/README.md
[20]: https://api.github.com/repos/jauntsh/awesome-unkernel/tags

**Attribution:** jauntsh/awesome-unkernel and contributors, CC0-1.0. The list credits pi0x’s public survey; linked projects retain their separate licenses.
