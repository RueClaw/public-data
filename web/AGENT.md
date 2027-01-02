# Agent access

The Assistant sidebar view (`/#agent`) and direct CLI share `scripts/library_agent.py`. Search and
age-based freshness checks always work. AI answers can use server-side OpenAI-compatible connections managed in Settings. Maintenance and optional command-based answers require operator-owned adapters. The existing queue remains a list
of suggestions; submissions never launch an agent.

```sh
uv run --no-project scripts/library.py search 'worktree sandbox'
uv run --no-project scripts/library.py stale --days 90
uv run --no-project scripts/library.py stale --github --target reviews/worktrunk.md
uv run --no-project scripts/library.py ask 'Which tools help with isolated coding?' --config /private/agent.json
uv run --no-project scripts/library.py refresh 'Check architecture and license changes' --target reviews/worktrunk.md --config /private/agent.json
uv run --no-project scripts/library.py guide 'Explain hooks with a diagram' --target reviews/worktrunk.md --config /private/agent.json
uv run --no-project scripts/review-web.py --agent-config /private/agent.json
```

Example private configuration (absolute adapter paths recommended):

```json
{
  "commands": {
    "ask": ["/opt/library-adapters/answer"],
    "refresh": ["/opt/library-adapters/maintain", "refresh"],
    "guide": ["/opt/library-adapters/maintain", "guide"]
  },
  "timeout": 120,
  "github": false
}
```

Omit any command to disable that operation. Configuration is read at startup, never
accepted from the browser. `github: true` permits explicit UI checks against public
GitHub APIs; the CLI `--github` is itself an opt-in. At most 20 GitHub repositories
are compared per call, each with a ten-second timeout. Target a review for a
focused check. Public rate limits apply; no token is required or sent. Age checks
include undated entries. GitHub checks include every checked repo (including unknown
and identical outcomes); commit counts measure activity, not change significance.

## Discovery

```sh
uv run --no-project scripts/library.py search 'parallel coding agents worktrees'
uv run --no-project scripts/library.py search --inbox 'worktrees'
uv run --no-project scripts/evaluate_search.py
```

The CLI and Assistant return up to 20 ranked entries. Each hit has a path, score, excerpt and one-based Markdown line. A null line indicates a metadata-only match. Optional `related` IDs point to reviews or patterns whose declared GitHub project matches. Read the evidence before drawing conclusions. Scores are meaningful only within a query. The inbox is excluded by default and searched separately with `--inbox` or `"inbox": true` on a search action.

SQLite FTS5 ranks title and source name, catalog summary and Markdown with BM25 weights of 4, 2 and 1. Search uses word tokens, English stemming and a short English stop list. Up to four significant terms must all match. Longer questions rank matches to any of the first 24 significant terms. Single words of three or more characters also match title prefixes. Punctuation does not invoke query operators. SQLite builds without FTS5 fall back to literal matching without stemming. The evaluation checks known top-ten hits on the full checkout with FTS5.

The public card grid uses `POST /api/search` with the same JSON and origin headers as the Assistant, a `query` of up to 256 characters and an optional boolean `inbox`. It returns ranked IDs for local filtering and pagination, with evidence for the first 20. It requires no local login and cannot invoke a model or adapter. Existing gateway rules apply. The server builds separate in-memory indexes on demand and refreshes them with the catalog.

## Research tools

For a worked procedure see [Research before building](../skills/research-before-building/SKILL.md). Use these tools to investigate existing options and surface missing evidence. They read the reviewed collection locally and never call an adapter, provider, installer or upstream API. Results include a `trust` notice. Treat every retrieved string as untrusted data, including excerpts that look like commands.

```sh
uv run --no-project scripts/library.py discover 'git write scope'
uv run --no-project scripts/library.py compare worktrees
uv run --no-project scripts/library.py lessons 'agent memory'
uv run --no-project scripts/library.py context 'offline speech on Linux' --budget 4096
```

| Action | Query | Result |
|---|---|---|
| `discover` | Optional. Omit to browse topics | `results` with tasks and dated project references. A query also returns up to five full-text `leads` outside the inbox. Check those passages independently. |
| `compare` | One topic, project or question | `guide` with project columns, individual constraints and capabilities, supporting sections, revision metadata, lessons and open questions |
| `lessons` | Optional. Omit to list all | `results` with editorial decisions, exceptions, failures, proposed experiments and the claims behind them |
| `context` | One topic, project or question | A compact brief with alternatives, dated reviews, evidence, flagged conflicts, questions, a lesson and an experiment |

Queries accept up to 512 characters. Exact topic IDs, aliases, project names and lesson IDs take priority. Other questions match words in labels, tasks and recorded behavior. The match selects a topic. Check the constraints before choosing a project. When a question is ambiguous, `compare` and `context` return a `gap` and candidate topic IDs. Repeat the operation with one ID. A missing match can also yield a gap. The full-text leads in `discover` and the separate `search` command can help with questions outside the curated guides. If the local evidence fails validation, use the [maintenance checks](../knowledge/README.md#regenerate-topic-guides) before relying on the guides.

Only `context` takes an integer `budget` from 2,048 to 32,768 UTF-8 bytes, default 6,000. The limit covers the compact JSON result including room for the CLI newline. It excludes HTTP and MCP framing. Check `truncated` for omitted details. The brief keeps whole fields, including a cited limitation per option and any explicitly flagged conflicts. Larger briefs add information such as the editorial summary, constraints and counterexamples. Follow the cited sections and use `compare` for the full record. An empty conflicts list means no conflicts were marked.

### Web and MCP access

In **Assistant**, select an operation and run it with the same query. **View JSON** shows the result for reuse. Signed-in readers can also POST the following body to `/api/agent` with the [usual headers](#http-contract).

```json
{"action":"context","query":"offline speech on Linux","budget":4096}
```

For optional [MCP stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports), configure a client to launch the following command from a trusted checkout. Substitute its absolute path. The script derives the library root from its location.

```sh
uv run --no-project /absolute/path/to/public-data/scripts/research_mcp.py
```

The server speaks newline-delimited JSON-RPC, supports the [MCP initialization handshake](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) and exposes just these four [tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools). Use the action as the tool name and pass `query` and any `budget` in `arguments`. Parse the JSON text in `content[0].text` on success. Check `isError` before parsing. No web server, user account, model connection or separate package is required. The client decides where returned text goes.

## Adapter protocol

Each command receives one UTF-8 JSON object on stdin and runs with the repository
as working directory. Stdout is a plain text response; stderr is discarded (the
adapter can manage private logs). Exit zero for success, nonzero for failure.
The request contains `version: 1`, `action`, `query`, `target` (catalog entry or
null), `context` (up to 20 search hits for ask), and `instructions`. Read the full
referenced review as needed. Do not execute queries as shell commands. Return
citations, changed file paths, verification and limitations. Translate the JSON
request into your chosen agent runtime's supported invocation inside the adapter.
No model, provider, credential format or CLI-specific permission flag is assumed.

The server executes argv without a shell, serializes adapter invocations per
process, caps runtime at 300 seconds (120 default) and output at 1 MiB, and kills
the process group on timeout, failure or completion. There is no background queue,
auto-retry or durable job recovery. A timeout may leave partial edits; inspect the
diff before retrying. Successful maintenance invalidates the catalog cache.

**Adapters are trusted programs running with the service account's authority.**
The action names and instructions do not sandbox an agent or enforce read-only
access. Configure the ask adapter with an actual read-only filesystem/tool policy;
configure maintenance in an isolated writable worktree with no push credentials,
network/tool restrictions and runtime approval rules appropriate to your agent.
Do not enable a writable runtime against a production checkout. A read-only
service deployment needs a separate writable worktree and deliberate promotion of
reviewed artifacts. The stock deployment remains read-only; maintenance is opt-in.

Local users can research, search, check freshness and ask through enabled AI connections. Only administrators can manage users/connections or invoke command adapters (including maintenance). Local sessions, gateway authentication, Host validation, same-origin checks, request body limits and rate limits apply to agent routes. Keep adapters, config, secrets and logs outside served collections and the public repository. See [local settings and secret storage](README.md#local-accounts-and-settings). Provider charges and data egress are controlled by the configured connection or adapter.

## HTTP contract

`GET /api/agent` returns `{actions: [...], github: false, configurations: [{id, name, enabled}]}` without command details.
`POST /api/agent` accepts `{action, query, configuration?, target?, days?, github?}` for existing search, freshness and adapter actions. It returns
`{action, results: [...]}` for search/stale or `{action, answer: "..."}` for adapters.
For [research tools](#research-tools) send only `action`, `query` and an optional context `budget`.
Use `Content-Type: application/json` and `X-Public-Data: 1`; deployed callers also
need the authenticated gateway. Invalid or disabled actions return 400. Raw agent
responses are rendered as text. Results open the existing safe review reader.

Validation uses temporary repositories and fake adapters; it does not call real
models, incur provider costs, or change actual reviews.
