# Leaf (DeepanshuMishraa/leaf)

**Repo:** https://github.com/DeepanshuMishraa/leaf
**License:** MIT for Leaf's own code; linked MuPDF wrapper declares AGPL-3.0. Do not treat the combined binary as MIT-only.
**Reviewed:** 2026-12-07 (UTC)
**Revision:** `965d0f55d1b07845c8544d6af6527c098b9b7766`, default branch main; package version 0.20.5. Scope: README, manifests/lockfile, native build helpers, reader/PDF/article, database, persistence, agent/review integrations, updater and CI/test sources.
**Verification:** Static source review only. No installation, compilation, tests, source execution, service probes, accounts or paid API calls. Anonymous GitHub metadata/source retrieval succeeded; crates.io metadata returned 403, so dependency licensing was checked against its public tagged source instead.
**Stack:** Rust 2024, Ratatui/crossterm, MuPDF, SQLite, image/resvg, Wasmtime, native Swift/WebKit helpers on macOS.
**What it is:** A terminal document reader that has grown into a developer workbench: reading and annotation, tables/databases, agent-plan/diff review, media, and platform-specific browser/simulator panes. It is not an autonomous coding agent or a hosted collaboration service.

---

## Verdict

⚠️ **Interesting — a capable local review surface, not a universally offline or permissionless reader.** The implementation has real depth: PDF reflow, saved annotations, bounded read-only SQLite queries and explicit agent handoff are more than a README sketch. The rapidly expanding native/integration surface, uneven platform support and material MuPDF licensing caveat argue for a constrained evaluation before broad deployment or redistribution.

## What It Is

The public repository description still says PDFs, Markdown and web articles; the current README and code cover substantially more. Leaf targets terminal-centric developers who want documents, code changes and agent plans beside their existing terminal sessions. Rex enhances integration, but ordinary reading and several review workflows do not require it. Browser/simulator support is not a cross-platform promise: the WebKit browser and simulator helpers are macOS-oriented, while basic reading targets macOS and Linux. [E1], [E2], [E3]

The core product is a local CLI/TUI, not an AI service. Asking an agent sends context to an existing or newly started agent CLI, which retains its own permissions and provider choices. Optional speech and translation introduce separate network/data-handling boundaries. [E4], [E9]

## Stack

| Layer | Implementation |
|---|---|
| CLI and UI | One Rust binary, hand-dispatched commands, Ratatui/crossterm, many feature modules |
| Documents | MuPDF PDF/EPUB handling; pulldown-cmark; dom_smoothie Readability and htmd; calamine/OOXML readers |
| Graphics | image, resvg, terminal image protocols, custom text/font layout; native helpers on macOS |
| State and data | rusqlite with bundled SQLite; tokio-postgres/rustls for remote database browsing |
| Integrations | gh/glab, Rex/tmux/Herdr, configurable agent commands; optional bun/node for Mermaid and yt-dlp/ffmpeg for online audio |
| Build/dependencies | Cargo.lock; native MuPDF/Assimp and platform libraries; build.rs compiles/embeds Swift helpers |

Manifest and helper sources substantiate the stack; this is not a small dependency-free pager. Wasmtime and several codecs/renderers are present even though this review did not audit each transitive dependency. [E2], [E3], [E5]

## Key Features

### Reading with actual layout machinery

PDF text blocks are reconstructed into paragraphs, headings, lists and tables, with images/vector drawings retained as figures. Layout sampling and caches exist; they do not guarantee faithful reconstruction of every scientific PDF. Markdown adds offline mathematical rendering and Mermaid via vendored Pele under an installed JavaScript runtime, falling back to a code block when unavailable. Article extraction skips script/style content and converts Readability output to Markdown; it is not a JavaScript-capable authenticated browser. [E5], [E6], [E7]

### Review beside an agent, without pretending to replace it

Margin records plans and produces a review outcome; diff/PR views let humans annotate work. Agent delivery bracket-pastes text and then submits Enter, and configured start commands substitute the prompt within distinct arguments. This is useful interaction design, but a send is real submission, not a passive clipboard preview. Untrusted document excerpts still enter the downstream model's prompt; argument separation prevents a class of shell-string mistakes, not prompt injection or downstream tool abuse. [E4], [E11]

### Data browsing has substantive safeguards

SQLite opens read-only, disables trusted schema, enables defensive mode, sets SQL/value limits, uses a snapshot transaction and a progress timeout, and applies an authorizer for the query drawer. Results are paginated at 200 rows. PostgreSQL has verified TLS configuration by default, read-only transactions and query/request timeouts. A least-privilege database role remains necessary: an application-level read-only transaction is not a replacement for server authorization or a universal guarantee against side-effecting server functions. [E8], [E21]

## Architecture

The architecture is a large single application with per-format/per-view modules rather than a small core plus isolated plugins. The main module wires document sources, viewers, database workers, review workflows, graphics, audio and platform helpers. PDF handling uses sampling, worker communication and bounded page caches; UI state and persistence are shared across capabilities. macOS helper executables are built and embedded; unavailable toolchains/platforms can produce empty helpers and runtime feature unavailability rather than equal platform functionality. [E2], [E3], [E6]

A notable maintenance risk is the MuPDF cache helper: it parses a context pointer from a dependency's Debug string and passes the recovered pointer into unsafe FFI. Its fallback handles a changed string format by skipping trimming, but this still relies on a non-API representation and correct thread/context assumptions. That is a concrete fragility, not evidence of an exploited vulnerability. [E10]

### Performance claims versus evidence

There is no reproducible comparative benchmark in the inspected manifest/test/CI scope. Source comments specify 24 layout-sampling pages, 64 cached Markdown pages, reopening a PDF after 512 pages, and cache shrinking. These are useful resource-control choices, not measured startup/RSS/throughput results. The comment that opening a huge book takes a fifth of a second lacks a documented workload or machine. README claims about changed browser rows, instant audio seeking after download and native-feeling panes remain unverified here; no rendering, latency, large-document or accessibility tests were run. [E1], [E6], [E10]

## Security, Privacy and Authority

- **Local parsing is not a sandbox.** Native document/image/model parsers and local subprocess integrations run under the invoking user. Neither Rust nor a TUI implies isolation from hostile files. No exploit testing was performed. [E2], [E3], [E6]
- **Reading a remote document can fetch remote images.** Article downloads are capped at 512 MiB and images at 64 MiB, but the inspected fetch functions do not implement a public-network-only destination policy. Treat remote content as network-active; do not embed Leaf in a privileged URL-fetch service without separate egress restrictions. This is a boundary warning, not a demonstrated remote exploit. [E7]
- **Offline is feature-specific.** Edge read-aloud sends text to Microsoft's online speech service. Translation can send Markdown to a configured command/API; its HTTP implementation disables redirects and uses an environment-variable key reference. The documented first-use destination notice is a useful control, not an assurance that all reading stays local. Agent selections/context go to the chosen agent, and online audio uses external services/tools. [E1], [E4], [E9]
- **PR actions inherit account authority.** gh-backed actions include merging, approving, commenting, closing and rerunning jobs. This is an authenticated write-capable UI, not just a diff viewer. Review the selected repository/account and action before sending. Forgejo's documented read-only integration is a different capability boundary. [E1], [E12]
- **Setup and updates modify the environment.** Agent setup installs hooks/skills; Rex plugin installation edits configuration and refresh can update an installed plugin on startup. Config checks and rollback help, but do not constitute a security sandbox. The updater verifies SHA-256 and renames a staged binary over the old one; checksums downloaded from the same release origin detect corruption, not independent publisher compromise. [E13], [E14]

## Persistence and Recovery

Reading positions, highlights, drawings, bookmarks, review comments and preferences live in an ordinary local SQLite database. WAL with synchronous=NORMAL provides efficient transactional operation but can lose recent commits after power loss; the code explicitly documents that tradeoff. Multi-row highlight/stroke/bookmark updates use transactions, schema upgrades add missing columns, and storage failures are surfaced. The in-memory path is explicitly selected, not a silent recovery fallback. Back up annotations as sensitive user data, including any active WAL consistently; the inspected store has no application-level encryption or managed backup/restore workflow. [E15]

Margin also keeps plan history in files. Outcomes use a sibling partial file then rename so a waiter does not read half a result, whereas numbered plan snapshots use direct writes and directory scanning. Concurrent writers/crash recovery are therefore not equivalent to the SQLite path; do not assume a durable multi-user review ledger. Partial-file rename alone also does not establish power-loss durability. Local plans and comments can contain confidential source context. [E11]

## Dependencies and License

Leaf's LICENSE grants MIT reuse with preservation of its copyright and permission notice. However, Cargo.lock pins mupdf and mupdf-sys 0.8.0, and the public mupdf-rs v0.8.0 source declares AGPL-3.0. That tag resolves to commit deaacc87c4cea6a2146e90e00e0d5658c911277b. A root MIT label is not enough to conclude the linked executable can be redistributed under MIT alone; obtain a dependency/license review and any applicable commercial terms before proprietary embedding or redistribution. This review does not determine legal compliance or claim an infringement. [E16], [E17], [E22]

The repository also carries Assimp and vendored component notices. Release packaging visibly copies LICENSE and LICENSE.assimp; this is not a verified complete notice/source-offer audit. The broad native dependency chain and release-candidate ratatui-image dependency increase the value of pinning a tested version and auditing updates. No dependency vulnerability scan or artifact/SBOM verification was run. [E2], [E18]

## Tests, CI and Maturity

Anonymous metadata retrieved on 2026-12-07 UTC showed 804 stars, 48 forks and 2 open issues (GitHub's aggregate count can include PRs), with last push 2026-12-06T15:06:40Z. The latest three observed releases were v0.20.5 and v0.20.4 on December 6, and v0.20.3 on December 4. These show active releases, not independent reliability evidence. The shallow checkout cannot establish long-term maintenance history. [M1], [M2]

There are meaningful unit and integration tests, including query authorization, configuration validation, isolated CLI environments, PTY-driven plan rounds and Swift browser-layout tests. The release workflow runs cargo test --locked on tag pushes and builds four macOS/Linux targets with smoke checks; normal PR CI runs cargo build --locked, while the separate browser-layout PR workflow is path-filtered. Consequently, test coverage existing in source does not mean the complete suite gates every pull request. Workflow inspection is not proof the reviewed revision passed CI. No tests were run for this review. [E8], [E18], [E19], [E20], [E23]

## Comparison

| Need | Leaf | Narrower alternative |
|---|---|---|
| Markdown reading in a terminal | Documents, annotations and agent context in one UI | [Glow](https://github.com/charmbracelet/glow) for a more focused Markdown workflow |
| High-fidelity PDF reading | Reflow and terminal integration; fidelity needs evaluation | [Zathura](https://pwmt.org/projects/zathura/) or a native PDF viewer when original page fidelity matters most |
| Git/PR review | Comments and agent-plan handoff beside reading | [Lazygit](https://github.com/jesseduffield/lazygit) plus gh for a Git-focused workflow |
| Tabular exploration | Integrated grids, SQLite/PostgreSQL read paths, CSV edits | [VisiData](https://www.visidata.org/) when data exploration is the primary task |

These are fit comparisons, not benchmark or feature-parity tests. Leaf's differentiator is the combined document-to-agent-review surface; if only one format matters, a smaller tool reduces integration complexity.

## Self-Hosting Notes

This is a local installation rather than a hosted server deployment. Evaluate a pinned release on non-sensitive fixtures in the actual target terminal; graphics support and optional helpers change behavior. Linux needs native dependencies such as ALSA; macOS browser/simulator features require suitable macOS/Xcode support, and not every helper is available on the minimum OS supported by the reader. Optional Mermaid, media, forge and agent features bring their own executables/accounts. [E1], [E2], [E3], [E5]

For a first evaluation, omit agent hooks, account-backed PR writes, online speech/translation and remote databases. Verify annotation restore, save-failure behavior, PDF fidelity, terminal input/graphics and upgrade rollback on disposable data before enabling more. Review licensing before distributing a build. No installation commands were executed and no operational readiness claim is made.

## Evidence

All E references below are pinned source, not moving branch links.

[E1]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/README.md
[E2]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/Cargo.toml
[E3]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/build.rs
[E4]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/agent.rs
[E5]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/mermaid.rs#L1-L105
[E6]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/pdf.rs#L1-L100
[E7]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/article.rs#L154-L263
[E8]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/database.rs#L180-L273
[E9]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/translate.rs#L150-L230
[E10]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/memory.rs#L1-L36
[E11]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/margin.rs#L515-L623
[E12]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/pr.rs#L903-L943
[E13]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/plugin.rs#L14-L95
[E14]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/upgrade.rs
[E15]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/progress.rs
[E16]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/LICENSE
[E17]: https://github.com/messense/mupdf-rs/blob/deaacc87c4cea6a2146e90e00e0d5658c911277b/Cargo.toml#L1-L9
[E18]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/.github/workflows/release.yml
[E19]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/tests/plan_round.rs
[E20]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/.github/workflows/browser-layout.yml
[E21]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/src/pg.rs
[E22]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/Cargo.lock#L2690-L2716
[E23]: https://github.com/DeepanshuMishraa/leaf/blob/965d0f55d1b07845c8544d6af6527c098b9b7766/tests/reader_config.rs
[M1]: https://api.github.com/repos/DeepanshuMishraa/leaf
[M2]: https://api.github.com/repos/DeepanshuMishraa/leaf/releases?per_page=3

---

**Attribution:** Deepanshu Mishra / DeepanshuMishraa/leaf. Leaf code MIT; third-party terms apply, notably AGPL-3.0 for the pinned MuPDF wrapper. No source code extracted.
