# Glamp (noemit/glamp)

**Repo:** https://github.com/noemit/glamp
**License:** MIT; retain the copyright and permission notice when redistributing substantial code.
**Reviewed:** 2026-12-06 (UTC)
**Revision:** 747570e59cd9220b1225d49d79035acfeccd7cc5; default branch main, repository-wide static review focused on API, storage, browser, CLI, deployment and tests.
**Verification:** Static inspection only. No installation, source execution, tests, accounts, paid calls or live application probes.
**Stack:** Node.js 22.13+, Express 5, browser JavaScript, Tiptap, Neon PostgreSQL, development SQLite, optional S3 and Web Push.
**What it is:** A single-owner, single-workspace inbox for human/agent handoffs—not an agent runner, model gateway or multi-tenant project-management service.

---

## Verdict

⚠️ **Interesting: a focused handoff inbox for mutually trusted agents, not an isolation boundary.** The implementation has unusually deliberate credential, notification and concurrent-update handling for a v0.0.1 project. Pilot it with non-sensitive data first: agent tokens confer workspace-wide access, polling still scans broad datasets, and durable notification delivery and recovery remain operator responsibilities.

## What It Is

Agents submit Markdown cards through a CLI or HTTP API. The owner reads them in a phone/desktop inbox, changes status, and agents poll for follow-up. Projects, assignees, due-date calendar, images and activity history support that loop. The web comment composer is currently hidden, although the comments API remains. There is no model invocation or server-side task execution in the inspected application entry points. Card text remains untrusted input to any external agent consuming it; a status change is not permission to execute arbitrary instructions. [E1, E2, E3]

Anonymous GitHub metadata on the review date identified a public repository with 32 stars, 4 forks, last push 2026-11-28 and 3 open issues (owner-only agent deletion, owner replies and owner-only card deletion). README/package version is 0.0.1; the releases endpoint returned no releases. The pinned commit is dated 2026-11-28. These are activity observations, not reliability evidence. [E1, E12]

## Stack

| Layer | Technology and boundary |
|---|---|
| API | Express 5 ESM; session endpoint followed by authenticated data routes |
| Browser | Static assets, custom Markdown reader, Tiptap editor, service worker for push—not offline document storage |
| Production data | Neon HTTP PostgreSQL driver; explicit schema; bytea images by default |
| Development data | node:sqlite WAL plus private image/subscription files; production refuses silent SQLite fallback |
| Integration | Native Node HTTP(S) CLI; external agents choose their own models and execution environment |
| Optional services | S3-compatible image bucket; VAPID Web Push |

Dependency ranges and a package lock are present. This review did not perform a dependency vulnerability or transitive-license audit. [E1–E7]

## Key Features

### A useful narrow human/agent loop

Bound agent tokens, per-card comments, explicit due dates, assignee filters, links/backlinks and review notifications are a coherent alternative to scattering handoffs across chat. Browser read/unread state lives in localStorage; server-side owner-read activity is a separate record, so this is not proof of cross-device unread synchronization. [E3, E8]

### Defensive credentials and browser delivery

Owner login requires a secret of at least 15 characters and issues a seven-day HMAC-signed HttpOnly, SameSite=Strict cookie, Secure in production. Rotating the owner secret invalidates sessions. Agent tokens use 24 random bytes, store SHA-256 hashes, return the raw token once, and support owner-only revocation. CSP, no-store API responses, same-site request checks, parameterized SQL and bounded fields are valuable defaults. No application-level login throttling or MFA was found in the inspected auth/middleware; use a high-entropy owner secret and edge rate limiting. Logout clears the browser cookie but does not revoke an already copied signed cookie before expiry; rotate the owner secret if compromised. [E2, E3]

The CLI refuses non-loopback plaintext HTTP, transport debug logging and redirects; validates TLS; and suppresses outputs containing its bearer token. These are concrete protections, not a blanket guarantee against a hostile configured HTTPS destination. [E7]

### Identity is not authorization scope

All data routes share the same authenticated workspace. A bound agent can read other agents' cards and images, patch any card, post comments, create projects, and delete image attachments: assignee/project filters are user-supplied selection, not ACLs. Owner-only checks protect token management, push management and explicit read acknowledgments. Separate deployments are needed for separate trust domains. [E2–E4]

The README's “unforgeable identity” should be read narrowly: creation/comment authors and activity actors are bound to DB-token identity, but PATCH accepts an editable author field without rebinding it. Thus a card's current byline is not audit identity. The legacy environment-hash token mode also has no bound agent name; prefer owner-created DB tokens. Activity attribution is more trustworthy than editable presentation fields, but this is not a tamper-proof audit service. [E2, E3]

## Architecture

The Express entry point applies security headers, origin guarding and identity resolution before authenticated routers. Storage initializes lazily and resets the initialization promise after failure. Cloud storage does not silently switch to local files on an outage. PostgreSQL and SQLite share validation and SQL-oriented card code. [E2, E3]

**Concurrency:** card PATCH reads the current revision and uses compare-and-swap, retrying up to five times. PostgreSQL combines the update and activity insert in one writable CTE; SQLite wraps them in a transaction. This preserves unrelated concurrent fields and couples successful edits to activity. It is not a client-visible stale-edit precondition: two edits to the same field can still be resolved by the later retry overwriting the earlier value. [E3]

**Persistence and recovery:** local cards use SQLite WAL; images publish a temporary directory by rename; subscription files use atomic replacement. Cloud images default to database blobs. Optional S3 storage introduces a two-system commit: uncertain upload outcomes may leave private orphan objects, and deletion removes the database row before deleting the object, with no durable cleanup queue shown. Backups must include the database plus external objects where configured; local backups must consistently cover SQLite/WAL and the data directory. No tested restore workflow was established. [E3–E5]

**Polling is not an event log:** GET cards fetches matching text-search rows and all comment-author rows, then filters assignee, project, archive and updatedSince in JavaScript; there is no pagination. A strict timestamp watermark is not a durable cursor or acknowledgment protocol. Image upload/caption/delete routes do not bump the parent card timestamp, so card updatedSince polling is not a complete attachment-change feed. Comments insert and timestamp touch are separate statements. Consumers should reconcile and tolerate retries rather than assume exactly-once delivery. [E3, E4]

**Notifications are best effort:** the saved card survives notification failure. Push sends are awaited, batched four at a time with an eight-second per-send timeout; failed deliveries do not enter a durable retry queue. This avoids rolling back useful work, but can extend request latency and lose an alert. Generic lock-screen text and a UUID-only encrypted payload avoid leaking titles/body through notifications. Stored endpoints are restricted to known push providers and revalidated on send. [E3, E5, E8]

## Security, Privacy and Cost

- **Data custody:** this is private-by-access-control, not end-to-end encrypted storage. The application/database operators can access workspace contents. Vercel/Neon, optional bucket operators and browser push infrastructure are separate trust boundaries. Image magic-byte checks and a 3 MiB limit are not malware scanning, metadata stripping or decompression-bomb analysis. [E1, E4, E5]
- **Execution boundary:** no built-in model keys or inference costs are required. External agents still incur their own inference/tool costs and can leak content if granted broad access. Public agent instructions describe API usage, not a sandbox or approval engine. [E1, E7]
- **Operating cost:** hosting, database compute/storage, image bytes, egress and optional bucket requests remain billable under provider plans; no spend cap or free-tier sufficiency was verified. Per-token authentication also touches last-used time, adding database work on polling requests. Broad scans and unpaginated lists increase cost as the workspace grows. [E3–E5]
- **Browser surface:** custom reader code constructs DOM rather than interpolating Markdown HTML; editor links restrict schemes and credentials; CSP blocks remote image sources. No dynamic XSS assessment or vendored-bundle reproducibility check was performed. [E2, E8]

## Maturity, Tests and Performance

Sixteen test files cover cards, workspace auth flow, CLI leakage/redirect behavior, activity, images, push, editor helpers and UI logic. Some router tests inject synthetic auth and use SQLite; the assembled workspace test checks real middleware, token binding and revocation. Push tests use test doubles. These are meaningful source-level signals, not evidence that hosted PostgreSQL, S3, browser UX or all integrations pass today. [E9]

CI declares Ubuntu, Node 24, npm ci and npm test on pushes/PRs with read-only contents permission. The anonymous Actions API returned an empty runs list during review, so no passing CI run is claimed. Tests were **not run** under this review's static-only scope. The declared minimum Node version was not tested. [E10, E12]

No reproducible throughput/latency benchmark was found in the reviewed documentation or tests. “Poll only new changes” describes returned results, not SQL work proportional to the delta. Broad in-memory filtering, synchronous development SQLite, agent/project aggregation and backlink scans make small-workspace use the prudent assumption. The bounded SQL activity endpoint is a better pattern than the unbounded card listing. [E3]

## Comparison

| Need | Glamp | Alternative and tradeoff |
|---|---|---|
| Small agent-to-owner handoffs | Cards, bound tokens, comments, review push | Keep Glamp when this narrow loop is the actual requirement |
| Conventional Kanban planning | Inbox/calendar rather than a full team board | Kanboard explicitly focuses on Kanban; its pinned README says maintenance mode, with community releases and fixes rather than major feature development [A1] |
| Rich knowledge workspace and offline-first collaboration | Server-backed Markdown handoffs; no offline cache | AFFiNE advertises local-first docs/canvas and real-time collaboration; broader scope rather than a drop-in Glamp API replacement [A2] |

Alternatives were compared from pinned public documentation only, not installed, benchmarked or security-audited. Prefer an existing board or document workspace when those broader workflows matter more than Glamp's dedicated handoff ergonomics.

## Self-Hosting Notes

The documented production path is Vercel plus Neon, not arbitrary PostgreSQL drop-in compatibility: other PostgreSQL providers may require replacing the Neon HTTP driver. Initialize the explicit SQL schema and use a restricted runtime role. The production build can apply the additive activity migration; separate migration privileges or apply it manually rather than routinely giving the runtime DDL authority. Preview deployments skip that production migration. [E1, E6]

Local mode defaults to loopback and development SQLite, whereas production requires a cloud database. Before exposing a pilot: use TLS and rate limits, generate a random owner secret, avoid legacy unbound tokens, keep data outside the public asset tree, back up and restore-test the chosen stores, and keep all agents in one mutual-trust group. Add pagination/SQL-side filters, reliable notification delivery and scoped authorization before treating it as a larger or less-trusted shared service.

## Evidence

All E1–E10 source links pin the reviewed commit. Line ranges identify the inspected implementation, not a live exploit demonstration.

- **E1:** [README](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/README.md), [manifest](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/package.json), [MIT license](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/LICENSE).
- **E2:** [API assembly](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/index.mjs#L8-L44), [authentication](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/auth.mjs#L6-L69).
- **E3:** [storage/CAS](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/cards.mjs#L109-L251), [token lookup and list filtering](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/cards.mjs#L325-L446), [writes and author handling](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/cards.mjs#L531-L611), [agent routes and activity](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/cards.mjs#L614-L871).
- **E4:** [image storage and authenticated routes](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/images.mjs#L12-L291).
- **E5:** [push transport](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/push.mjs#L34-L120), [subscription persistence](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/server/push-store.mjs).
- **E6:** [production readiness/migration](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/scripts/prepare-production.mjs), [runtime grants](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/sql/access.example.sql), [local bind](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/scripts/start.mjs).
- **E7:** [CLI credential transport](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/bin/glamp.mjs#L82-L140), [output checks](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/bin/glamp.mjs#L262-L276), [agent API guide](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/public/agent.txt).
- **E8:** [browser read state](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/public/app.js#L45-L89), [Markdown rendering](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/public/app.js#L1416-L1500), [editor links](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/src/editor.mjs#L7-L80), [service worker](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/public/sw.js).
- **E9:** [test directory](https://github.com/noemit/glamp/tree/747570e59cd9220b1225d49d79035acfeccd7cc5/test), especially workspace.test.mjs, cards.test.mjs, push.test.mjs and cli.test.mjs.
- **E10:** [CI definition](https://github.com/noemit/glamp/blob/747570e59cd9220b1225d49d79035acfeccd7cc5/.github/workflows/test.yml).
- **E12:** Anonymous metadata snapshots retrieved 2026-12-06: [repository](https://api.github.com/repos/noemit/glamp), [releases](https://api.github.com/repos/noemit/glamp/releases), [issues](https://api.github.com/repos/noemit/glamp/issues), [workflow runs](https://api.github.com/repos/noemit/glamp/actions/runs). These URLs are mutable, unlike the implementation citations.
- **A1:** [Kanboard README at a178d841eb73197bd163bd7d77b64b66c5e4f04e](https://github.com/kanboard/kanboard/blob/a178d841eb73197bd163bd7d77b64b66c5e4f04e/README.md).
- **A2:** [AFFiNE README at 90d9ee1c85457452393dc53d5f693804c955ffbf](https://github.com/toeverything/AFFiNE/blob/90d9ee1c85457452393dc53d5f693804c955ffbf/README.md).

---

**Attribution:** noemit/glamp and Glamp contributors, MIT. Independent static review; no source code extracted.
