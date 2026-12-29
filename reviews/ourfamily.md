# OurFamily.md (idogoldd/ourfamily.md)

**Repo:** [idogoldd/ourfamily.md](https://github.com/idogoldd/ourfamily.md) · **License:** [MIT](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/LICENSE) — retain copyright and permission notices when redistributing substantial portions. That grant does not clear family documents for publication.

**Reviewed:** 2026-12-29 UTC · **Revision:** [5833b53bd026e83262704dbf52d9b5cb291ae251](https://github.com/idogoldd/ourfamily.md/tree/5833b53bd026e83262704dbf52d9b5cb291ae251), committed December 28. Scope: CLI, graph, research, import, publishing, selected viewer/server paths, tests and packaging.

**Verification:** Static inspection only. No upstream installation, builds, tests, services, searches or real family data. No accessibility certification, deployment audit or restore trial.

**Stack:** Node 24+, TypeScript, Zod, Hono, React, Vite, read-gedcom and Sharp.

**What it is:** A file-based genealogy notebook with a separate publishing step for relatives.

## Verdict

⚠️ **Interesting for one editor and many readers.** Try a fictional branch before migrating. Its best feature is that the next researcher can see where a search stopped. Its biggest editorial risk is that a fact can reach readers without the citation that supported it. Keep the source archive and review the generated files, not just the tree on screen.

## What crosses the publication boundary?

The [CLI](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/cli.ts) loads local records into a graph. The [projection](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/graph.ts#L379-L481) selects explicitly published records unless vetoed by a private flag. It does not just hide rows in the browser. The [file layer](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/files.ts#L221-L238) checks selected attachments and the [static builder](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/static.ts#L45-L91) writes a new tree.json and copies files. Publication is independent of life status: living people trigger a warning, not automatic exclusion.

Consider fictional Lark, child Pip, a parent link, a portrait tagged with both people and a register cited by Lark. Approve everything except Pip and the register:

- **Required references:** the link and portrait disappear because Pip is missing. An event can similarly disappear for a withheld participant or place.
- **Optional references:** Lark stays. The register ID drops out of the sources list with a warning if it was the last citation. The research log does not accompany the profile. Explain uncertainty in the reader-facing text or withhold the claim.
- **Unstructured content:** a mention of Pip in Lark’s prose can remain. Approving Pip can also bring back the entire portrait file, not just a preview. Inspect titles, captions, scans, embedded metadata, site settings and consent before distribution. See the [publication test cases](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/test/publication.test.ts#L93-L165).

## Research and handoff

A [negative search](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/study.ts#L225-L283) needs coverage and a control; blocked work needs a resumption note. A disputed claim needs supporting and opposing readings. Readings can point to sources and regions of documents. The [resume view](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/navigate.ts#L172-L247) makes that trail useful across sessions. Validation cannot tell whether two records refer to the same person or one witness copied another. Keep contradictory readings and check originals. The [agent handoff file](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/starter/AGENTS.md) is a workflow aid, neither independent corroboration nor permission to share records with a model.

The [directory command](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/archives.ts#L147-L194) downloads a pinned external directory from GitHub on request; subsequent matching uses the local cache. That lookup is different from [optional hosted Q&A](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/chat.ts#L83-L122), which sends a question, history and selected record context to OpenAI. Web mode instead sends the current question, which can itself identify someone. Leave both off absent consent and a cost plan.

## Portability and recovery

The [GEDCOM importer](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/gedcom.ts) handles a subset of 5.5, 5.5.1 and 7.0. It creates reported partner and parent links from family records; a parent link alone does not establish biological lineage. Repeated relationships can halt import. The [import command](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/cli.ts#L123-L155) keeps the original and an unmapped-tag report. A short report is not proof of fidelity. Compare ambiguous parentage, repeated unions, date wording, source details and linked media against the originals in a fresh folder. [Fixture assertions](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/test/study.test.ts#L129-L149) illustrate the distinction.

**Three different copies:** the [JSON export](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/cli.ts#L239-L255) includes private research but omits document bytes and site settings. The published edition deliberately omits private material. Only a [full directory backup](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/README.md#start-your-own), plus any external originals, is a sensible recovery starting point. Test restoring it separately. Prefer keeping a GEDCOM-oriented editor such as Gramps as the master if interchange is essential: this CLI exports its own JSON, not a reciprocal GEDCOM file.

## Hosting and reader fit

- Local preview uses the private graph. Keep it local. Upload only the generated static site for read-only distribution; it includes neither a password gate nor a submission service.
- For feedback, use a separate filtered edition. The [host server](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/server.ts#L50-L155) uses a shared password, checks Host and write origins and limits API bodies. [Compose](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/compose.yaml) maps to loopback with a read-only edition and writable inbox. Follow the [HTTPS and origin guidance](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/docs/sharing.md), keep credentials server-side and assume every reader can copy the edition. This is not per-relative access control.
- A relative suggests text. The editor’s [accept step](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/src/cli.ts#L275-L294) saves a private reported note, not a fact correction. For peer editing, use reviewed changes in a separate private repository only if collaborators may read its history.
- The [tree viewport](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/web/tree.tsx#L287-L310) has keyboard pan, zoom and reset; [Hebrew mode](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/web/language.ts#L320-L336) sets right-to-left direction. Try mixed-script labels, focus order and screen-reader traversal with intended readers before relying on the graphical tree.

## Maturity and evidence

[Manifest](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/package.json) version 0.1.0 is marked private. [CI](https://github.com/idogoldd/ourfamily.md/blob/5833b53bd026e83262704dbf52d9b5cb291ae251/.github/workflows/verify.yml) specifies Node 24, a locked install and verification including type checking, viewer build and Node tests. This is evidence of intended coverage, not a passing run. At inspection [GitHub metadata](https://api.github.com/repos/idogoldd/ourfamily.md) showed creation December 27, last push December 28, 18 stars, 8 forks and 4 open items (issues count can include PRs), with [no published releases](https://github.com/idogoldd/ourfamily.md/releases). That is very little operating history for an archive meant to last generations.

**Attribution:** idogoldd/ourfamily.md · OurFamily.md contributors · MIT. The family example is invented.
