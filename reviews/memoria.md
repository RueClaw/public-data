# Memoria (DecapodLabs/memoria)

**Repo:** [DecapodLabs/memoria](https://github.com/DecapodLabs/memoria)

**License:** [MIT](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/LICENSE), © 2026 Alex H. Raber. Keep the copyright and permission notices with copies or substantial portions.

**Reviewed:** 2026-12-30 UTC

**Revision:** [7294b8a6de6eaee3d9a82f7074f288795700f116](https://github.com/DecapodLabs/memoria/tree/7294b8a6de6eaee3d9a82f7074f288795700f116), committed December 30. Selected CLI, core graph, sync, MCP, docs, tests and CI paths below.

**Verification:** Static source review. No build, tests, agent sessions, remote sync, recovery drills or provider calls.

**Stack:** Rust, Serde JSON, Git, optional stdio MCP and cloud storage.

**What it is:** An agent-operated store for notes whose sources, relationships and revisions matter across sessions.

---

## Verdict

⚠️ **Interesting for a controlled pilot with one writer.** Memoria can represent the difference between “we once believed this” and “use this now.” That distinction earns its complexity for a decision log. For ordinary notes, start with Markdown. Before adding independent writers, prove you can resolve a rejected merge and restore the same answers on a second machine.

## What it is

The [README](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/README.md) promises conversational capture and recall across agents. The division of labor matters: an agent must recognize what to save, split a conversation into claims and supply meaningful classifications. The Rust code can check the shape of that judgment, not its accuracy. Moving the Git data does not make two models interpret a conversation identically.

Imagine a fictional exhibition schedule. A program lists the print workshop in **Hall A**. A correction withdraws that listing but gives no new room. A useful answer now is “room unconfirmed,” even if the original program is the strongest text match.

## Key features and architecture

1. **Capture a claim.** The [capture form](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/store.rs#L194-L237) associates nodes with source and time dictionaries, labels and optional auxiliary records. It rejects partial legacy metadata and requires all 14 classification fields. [Schema validation](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/schema.rs#L349-L410) and a [classification test suite](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/tests/capture_and_lineage/mandatory_classification_186_127.rs) make this contract inspectable. Keep a citation to the actual program; a source label alone cannot establish authorship.
2. **Find it again.** In the flat layout, [encoded records become Git blobs under note-data](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/store.rs#L777-L824), not human-editable Markdown pages. [Ranking](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/retrieval.rs#L883-L1035) checks withdrawal and uses text and labels; [match attribution](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/retrieval.rs#L625-L650) can explain an explicit graph path. A link from “printmaking” to the schedule explains discovery, not whether the room is still correct.
3. **Correct the answer.** Record withdrawal when no replacement exists. If a new program confirms Hall B, preserve its own source and link the replacement to the old claim. [Time-aware recall](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/bitemporal.rs#L628-L666) distinguishes historical results from superseded guidance; [correction lookup](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/corrections.rs#L1-L45) identifies a citation by node and revision. Do not assume every search surface applies identical filters.
4. **Reconcile two copies.** Suppose an offline editor changes the original node to Hall C while the other device withdraws it. With a common active base, the [flat v2 merge](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/sync.rs#L603-L674) rejects that stale edit in either order. No combined answer exists. Keep both tips, check the program, and record any confirmed replacement against the reviewed state. Independent edits to compatible metadata can merge; the algorithm does not decide which source is true. [The corresponding fixture](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/tests/lifecycle_preview_298_251_252_qual.rs#L569-L674) is evidence of intent, not a passing run.

### What survives sync?

The merger regenerates label postings from the combined graph. [Branch advancement](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/sync.rs#L752-L760) checks the expected old tip, but working-tree refresh is best effort: verify the accepted commit, not just a visible file. A separate [backend projection rebuild](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/git_projection.rs#L341-L360) rematerializes and verifies rows from Git. That can repair derived state, not recreate a missing original.

There is a concrete documentation mismatch. [Limitations](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/docs/limitations-and-troubleshooting.md) calls diverged Glacier reconciliation planned. Yet the [dispatcher](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/sync.rs#L456-L480) routes three Glacier commits to a [dedicated reconciler](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/glacier_cli.rs#L2383-L2429) that checks sealed archives, with a [two-clone fixture](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/tests/glacier_cli_qualification.rs#L1090-L1125). Mixed flat/Glacier three-way input is rejected. Check the installed version and storage layout before relying on the guide.

[Sync and backup docs](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/docs/sync-backup-and-migration.md) describe remote and pending branches. A remote cannot back up an unpushed tip. Preserve required refs and objects independently, inventory local-only material, and restore into a clean copy to compare citations and current answers. Withdrawal, a redacted tip or deleting a file does not erase older Git objects from history, other clones or backups. Keep material requiring guaranteed erasure out of the pilot.

## Stack and operating boundaries

| Layer | What to check |
|---|---|
| [CLI](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/main.rs) and [core](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/Cargo.toml) | The [workspace](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/Cargo.toml) separates the Rust binary from a reusable library. Serde handles structured requests. Dactyl storage is optional. |
| [Search](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/retrieval.rs#L1304-L1342) | Local lexical and hybrid paths need no hosted embedding model here. Remote BYOK requires consent but selects offline fallback in this revision. Do not count it as a working vector service. |
| [Sync settings](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/config.rs#L264-L276) | Fetch, merge and push default on for sync, targeting origin. Check overrides, remote audience and Git credentials before syncing. A hosted agent may separately receive prompts or retrieved text even with local search. |
| [MCP](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/src/mcp.rs#L1-L12) | Local stdio, not a browser HTTP endpoint. Start read-only. Review agent startup instructions separately; retrieved notes are evidence, not authority to change policy, publish data or run actions. |
| [Inter-bot inbox](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/ibc.rs#L1087-L1153) | Recipient labels route rather than restrict access. A read neither advances a cursor nor acknowledges or claims work. Check [exact-revision replies](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/crates/memoria-core/src/ibc.rs#L1460-L1500), agree on explicit confirmation and obtain consent before sharing or acting. A recorded sender and reply do not guarantee delivery or completion. |

## Comparison and first experiment

- **Markdown + Git:** choose it when people need ordinary diffs and can maintain dates, sources and replacement links themselves.
- **[Basic Memory](https://github.com/basicmachines-co/basic-memory):** a maintained Markdown-first alternative for agent access when direct editing is essential. This is a documentation comparison, not a benchmark.
- **Memoria:** use a disposable flat store with the fictional schedule, no sensitive data and no remote. Compare a current query with a historical one after withdrawal. Then simulate the two branches above. Expect no current Hall A recommendation and a conflict on the stale edit. Stop if you cannot explain both results from the same revision trail.

## Maturity and limits

The [latest release checked](https://github.com/DecapodLabs/memoria/releases/tag/v0.6.0) was v0.6.0 on December 30 ([tag commit](https://github.com/DecapodLabs/memoria/commit/e6bc90fbadafcacafa54599a332eaf07889bb4f3)), distinct from reviewed HEAD despite the matching manifest version. [GitHub metadata](https://api.github.com/repos/DecapodLabs/memoria) showed a December 30 push, 73 stars, one fork and 42 open items including possible PRs. [CI](https://github.com/DecapodLabs/memoria/blob/7294b8a6de6eaee3d9a82f7074f288795700f116/.github/workflows/memoria.yml) declares locked Cargo tests and cloud-feature coverage. Neither activity nor fixtures establish passing builds, recall quality, offline client behavior or recovery reliability.

**Attribution:** DecapodLabs/memoria · MIT · Alex H. Raber.
