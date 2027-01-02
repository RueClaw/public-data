<!-- Generated from ../editorial/agent-memory.json with scripts/knowledge.py topics --write -->
# Agent memory and context

## What must survive a restore?

Start from a turn you need to recover. Locate the original evidence as well as the searchable summary. A successful lookup can hide missing files, and deleting a summary can leave the original conversation behind.

**Equip agents with team memory** → [TencentDB Agent Memory](../../reviews/tencentdb-agent-memory.md) (2027-01-02). Trace the profile back to the turn and retain any offload files. Local SQLite does not imply local inference.

**Share an AWS graph across hosts** → [NeptuneMemory](../../reviews/neptune-memory.md) (2026-12-17). Use the managed graph and check episode placement on every host. TencentDB instead offers a team hub and model proxy.

## Comparison and evidence

Dates refer to the reviewed revisions. Unknown means the review did not establish an answer.

| Decision | [TencentDB Agent Memory](../../reviews/tencentdb-agent-memory.md) | [NeptuneMemory](../../reviews/neptune-memory.md) |
|---|---|---|
| **Storage** | Raw turns feed extracted facts, scenes and persona summaries. Check the message IDs on the extracted fact. **Limit** The extractor can accept an empty source list. (source inspection) [§1](../../reviews/tencentdb-agent-memory.md#architecture) [§2](../../reviews/tencentdb-agent-memory.md#security-notes) [Original](https://github.com/TencentCloud/TencentDB-Agent-Memory/blob/d481cc0e55bdca96a1bdbdbbd49a9520d5be074e/MemoryCore/src/core/record/l1-extractor.ts#L230-L250) | EpisodeCreate defaults to a locally indexed JSONL record. Graph storage requires a different mode. Check the episode storage mode on each host. **Limit** A successful local capture need not be visible from a second machine. (source inspection) [§1](../../reviews/neptune-memory.md#what-it-is) [Original](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/neptune_memory/server.py#L4241-L4340) |
| **Recovery** | Offload storage tracks session files and references. The server compressor can discard older tool pairs together. Identify which path the client actually uses and retain original evidence. **Limit** A compressed prompt alone need not contain the pair. (source inspection) [§1](../../reviews/tencentdb-agent-memory.md#architecture) [§2](../../reviews/tencentdb-agent-memory.md#reusable-patterns) [§3](../../reviews/tencentdb-agent-memory.md#security-notes) [Original](https://github.com/TencentCloud/TencentDB-Agent-Memory/blob/d481cc0e55bdca96a1bdbdbbd49a9520d5be074e/MemoryCore/src/offload_server/compact/compressor.ts#L373-L425) | The deployment guide describes retaining a content bucket while restoring the graph under a new ID. Cold-tier vector naming follows the graph ID. **Limit** Restored content can lose its old vector lookup. A graph snapshot also omits local-only episodes. (author claim) [§1](../../reviews/neptune-memory.md#persistence-and-recovery) [Original](https://github.com/aws/neptune-memory/blob/90eb6b39bb328af80beae78d3ffc66675fe1e18a/docs/getting-a-graph.md) |
| **Deletion** | SQLite separates raw-turn deletion from fact deletion. Inspect each layer and any provider copies. **Limit** A record deletion does not demonstrate a profile refresh. (source inspection) [§1](../../reviews/tencentdb-agent-memory.md#security-notes) [§2](../../reviews/tencentdb-agent-memory.md#architecture) [Original](https://github.com/TencentCloud/TencentDB-Agent-Memory/blob/d481cc0e55bdca96a1bdbdbbd49a9520d5be074e/MemoryCore/src/core/store/sqlite/memory-store.ts) | Uninstall leaves local episodes and cloud resources in place. Inventory graph, local, audit, backup and optional S3 copies. **Limit** The review found no verified procedure to erase one person’s data from every copy. (source inspection) [§1](../../reviews/neptune-memory.md#trust-security-and-privacy) |
| **Platforms** | Proxy-compatible clients, OpenClaw and Hermes [§1](../../reviews/tencentdb-agent-memory.md#what-it-is) | Unknown in this review |
| **Interfaces** | HTTP model proxy, Hub and Core [§1](../../reviews/tencentdb-agent-memory.md#what-it-is) | MCP tools and local hooks [§1](../../reviews/neptune-memory.md#what-it-is) |
| **Dependencies** | Core: Node.js ≥22.16, SQLite FTS5 and sqlite-vec on the local path [§1](../../reviews/tencentdb-agent-memory.md#caveats) [§2](../../reviews/tencentdb-agent-memory.md#architecture) | Neptune Analytics, local episode files and optional S3 storage [§1](../../reviews/neptune-memory.md#stack) |
| **Hosting** | Self-hosted Core, Hub and Proxy with Knowledge bundled in the Hub image [§1](../../reviews/tencentdb-agent-memory.md#what-it-is) | Local episode capture alongside an AWS graph [§1](../../reviews/neptune-memory.md#stack) |
| **Network** | Configured inference, extraction and embedding providers can process context off device. [§1](../../reviews/tencentdb-agent-memory.md#security-notes) | Graph access requires AWS services even when embeddings run locally. [§1](../../reviews/neptune-memory.md#stack) |
| **Cost** | Unknown in this review | Budget for graph capacity, storage and model use separately. The review did not verify current prices. [§1](../../reviews/neptune-memory.md#budgets-dependencies-and-ongoing-costs) |

## Can a restored memory still explain its answer?

Inventory each durable store and test a restored lookup all the way back to the original evidence.

A search index, a summary and the underlying interaction can live in different places. Restoring one can leave the other two unreachable.

**Where it applies** A compact memory or search result must support later verification.

**Failure** A graph query returns an entity after restore, but the original turn was local to a retired host or the referenced log was omitted.

**Exception** A disposable cache rebuilt entirely from an independently preserved source can be discarded and regenerated.

**Proposed experiment** Create a synthetic turn containing a unique phrase and a tool result. Restore to a clean location. Find the phrase through search and follow the reference to the matching tool pair. Repeat with the evidence file withheld and require an explicit missing-source result.

[Lesson and supporting claims](../lessons/restore-the-evidence.json)

## Open questions

- Can a second host trace a search result to the same original interaction?
- Can a user inspect, correct and remove a specific turn across summaries, raw files, indexes and backups?
- After a restore, which copies need reindexing before a missing result can be trusted?

## Reviewed sources

- [TencentDB Agent Memory](../projects/tencentdb-agent-memory.json) · 2027-01-02 · [TencentCloud @ d481cc0e55](https://github.com/TencentCloud/TencentDB-Agent-Memory/tree/d481cc0e55bdca96a1bdbdbbd49a9520d5be074e) · TencentCloud · MIT — retain Tencent’s copyright and permission notice in copies or substantial portions.

- [NeptuneMemory](../projects/neptune-memory.json) · 2026-12-17 · [aws @ 90eb6b39bb](https://github.com/aws/neptune-memory/tree/90eb6b39bb328af80beae78d3ffc66675fe1e18a) · aws · Apache-2.0; retain license/NOTICE and applicable third-party notices when redistributing. AWS services and model access are separate commercial dependencies.
