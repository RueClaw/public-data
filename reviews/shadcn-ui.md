# shadcn/ui (shadcn-ui/ui)

**Repo:** https://github.com/shadcn-ui/ui
**License:** MIT, copyright 2023 shadcn; retain copyright and permission notices in copies or substantial portions. Dependencies and third-party registry items require their own license checks.
**Reviewed:** 2026-12-03 (UTC)
**Revision:** `4057453399be6b9737a1645da46a78acc415c93a` (main, committed 2026-12-03). Scope: root metadata, apps/v4 documentation and representative Radix/Base UI dialog sources, packages/shadcn CLI/MCP, packages/registry fetch/config/path/dependency/file-update logic, packages/react manifests and representative tests, CI.
**Release:** Latest GitHub release observed: `shadcn@4.24.0`, published 2026-12-03 09:36:57 UTC; annotated tag resolves to `70f5a2d7de97b6ecaa73e3450cfb16ca67cb39dc`, not the reviewed main SHA. CLI manifest also declares 4.24.0.
**Verification:** Static source review only. No installation, build, upstream test execution, application access, private-account access or paid calls. Public Git clone and unauthenticated GitHub metadata checked.
**Stack:** TypeScript, React, Tailwind CSS, headless UI primitives; Node CLI with Commander, Zod, AST/CSS transforms; pnpm/Turborepo monorepo.
**What it is:** A source-distribution platform for building your own component library, with reusable UI, themes, blocks, registries and tooling rather than a single opaque runtime dependency.

---

## Verdict

✅ **Deploy candidate for teams willing to own their UI source.** The strongest feature is editable, composable components plus a real distribution pipeline. Adopt it as a maintained internal design-system foundation, not a promise of automatic upgrades, universal accessibility or safe execution of arbitrary registries. Pin the installer and source inputs, review generated diffs and maintain application-level accessibility tests.

## What It Is

The project explicitly distinguishes itself from a conventional component package: you receive the top-layer source and customize it. Headless dependencies can receive fixes through package upgrades, while edits and fixes in copied wrappers remain your responsibility. The documentation explains that split directly; “own the code” does not mean dependency-free or maintenance-free. [S1]

This snapshot is broader than the familiar React/Radix/Tailwind recipe. Registry bases include Radix, Base UI, Aria and UI SDK; the latter variants were inventoried, not behaviorally reviewed. There are blocks, charts, styles and framework templates, plus separately versioned packages for registry operations and React primitives. A registry item can distribute arbitrary project files, not just a visual component. [S2–S4]

## Stack

| Layer | Tech |
|---|---|
| Component sources | React/TypeScript; sampled Radix and Base UI dialogs; Tailwind styling |
| Documentation/creation app | Next.js 16.4.5, React 19.2.3, Tailwind 4.3 range; these are site versions, not universal consumer requirements |
| CLI | shadcn 4.24.0; Node >=20.18.1; Commander, Zod, execa |
| Distribution engine | @shadcn/registry 0.3.0; JSON schemas, dependency resolution, import/JSX/CSS transforms |
| Additional primitives | @shadcn/react 0.3.1 exports message-scroller and questionnaire; React >=19 peer range |
| Tooling | pnpm 10.33.4, Turborepo, Vitest, Chromium browser tests |
| Application backend/auth | Not provided by adopting the component collection; consumer responsibility |

Manifest evidence: [S2–S4, S15].

## Key Features

### Editable components with reusable behavior

The sampled dialog wrappers compose upstream roots, triggers, portals, content/popups, title and description primitives. Both provide screen-reader-only “Close” text and delegate core interaction behavior to their respective dependencies. That is concrete accessibility-oriented implementation evidence, not proof that every dialog composition or every registry base is equivalent. [S5]

### Registry as a distribution protocol

The schema describes files and targets, dependency lists, CSS variables/styles, environment entries and several item kinds. The CLI resolves inputs and transforms source to match aliases, JSX/TSX, framework, icons and styling. This is useful for distributing an organization’s design-system patterns consistently; schema validity proves shape, not trustworthiness of code or dependencies. [S6–S8]

### Previewable changes, not automatic source maintenance

`add --dry-run`, `--diff` and `--view` support inspection; the older `diff` command is deprecated in favor of `add [component] --diff`. Existing-file handling defaults to no forced overwrite, can prompt interactively, and skips in noninteractive mode unless overwrite is enabled. Environment files have special merge behavior rather than the ordinary overwrite prompt. Keep a clean baseline and inspect the entire resulting diff, including configuration and lockfiles. [S7, S9]

## Architecture

1. **Catalog/source:** apps/v4 holds the documentation/creation app and source registries. Registry building is a real build pipeline, not merely copying a directory.
2. **CLI interface:** packages/shadcn registers init, add, apply, migrate, eject, build, search/view/docs, preset, registry and MCP commands.
3. **Shared engine:** packages/registry resolves registries, validates inputs, transforms source, updates files/CSS/dependencies and handles framework/project configuration.
4. **Consumer runtime:** checked-in local components plus their installed dependencies run inside the consuming application; the CLI is development tooling, not an obligatory hosted runtime.
5. **Agent discovery:** MCP returns registry information/examples and an add-command string. The sampled get_add_command_for_items handler formats text; it does not itself install components. A host agent executing that text is a separate authority boundary. Registry descriptions/code remain untrusted input to the agent. [S2–S4, S6–S10]

## Source Ownership and Upgrades

Maintain three distinct update tracks: the CLI/distribution engine, headless/runtime dependencies, and your copied component source. Updating npm dependencies can fix the primitive implementation without incorporating upstream wrapper changes; overwriting wrappers can lose local customizations. Record original registry input and base revision, then review a three-way comparison against your local version. [S1, S7, S9]

The dependency updater avoids replacing an already declared bare dependency request, while explicit version specifications can still update it. This is a welcome idempotency measure, not a promise of immutable resolution: protocol/alias specifications are retained, registry URLs may change, and the reviewed Git SHA does not prove npm tarball or hosted-registry byte equivalence. Lock the consumer dependency graph and archive reviewed registry inputs when reproducibility matters. [S8]

## Accessibility: Evidence Versus Guarantees

The dialog source provides semantic primitives, named close controls and title/description composition hooks. The caller can still omit a meaningful title, compose invalid triggers, override styles or introduce poor focus/contrast behavior. Different bases delegate behavior to different libraries; do not infer identical support from similar wrapper names. [S5]

The repository contains real browser interaction tests, including questionnaire choice/label activation, and CI installs Chromium for the @shadcn/react test target. That browser workflow is path-filtered to packages/react and its workflow file, not a blanket browser audit of every registry component. No screen-reader run, keyboard traversal, contrast audit, axe scan or WCAG certification was performed in this review. Test your actual composition with keyboard, screen reader, zoom/reflow, reduced motion, dark mode and localized labels. [S15–S17]

## Security, Privacy and Trust Boundaries

- **Installation is privileged development work.** Registry data influences files, dependencies, CSS and environment entries. Copied code executes when your application builds or runs; package-manager installation can execute lifecycle scripts according to the manager/project policy. The updater uses execa argument arrays and rejects leading-dash dependency arguments for common install paths, with end-of-options separators. These are useful argument-injection defenses, not a package sandbox. No universal ignore-scripts policy is applied by that updater. [S6–S8]
- **Path validation is meaningful but not filesystem isolation.** validateFilesTarget checks the registry-controlled target, or path when no target is provided. isSafeTarget rejects traversal/control-character/encoded-path cases; alias target resolution also checks containment. The sampled checks are lexical, not realpath/symlink confinement, and explicit user paths/configured aliases are separate inputs. Use a trusted project tree without attacker-controlled symlinks and an OS/container boundary for unfamiliar sources. This is a static limitation, not a demonstrated exploit or a claim that all write paths are vulnerable. [S11]
- **Credentials can be used implicitly after an anonymous failure.** GitHub-source authentication coordinates anonymous reads, locks successful anonymous sources to anonymous mode, and otherwise selects an environment token or gh credentials with a notice. A notice is not a consent prompt. Avoid running unfamiliar registry workflows in an environment carrying broad GH_TOKEN/GITHUB_TOKEN or logged-in gh authority. This review did not invoke those paths. [S12]
- **Registry requests are not offline.** The fetcher sends requested URLs, an Accept header and a shadcn User-Agent, plus configured headers. Header context is keyed by exact URL and the in-memory cache incorporates a hash of headers, useful separation measures. Registry operators still receive requests and any deliberately configured credentials/query data; audit destination and redirect behavior before supplying secrets. No comprehensive network/privacy audit was performed. [S13]
- **Separate library, site and agent privacy.** No telemetry client was found in the reviewed CLI/registry source search; that is a bounded observation, not a no-telemetry guarantee for dependencies or all execution paths. The documentation app explicitly mounts Vercel Analytics. Copying a dialog does not imply copying site analytics. Optional coding-agent/model use has its own data handling; no model service is required merely to use copied UI. [S14]
- **UI does not authorize business actions.** Authentication, server authorization, input validation, safe URL handling and storage policies remain application concerns. A polished confirmation dialog is not a security boundary.

## Tests, CI, Licensing and Maturity

The tree contains extensive Vitest tests around registry fetching/resolution, configuration, path validation, source transforms and CLI commands. Sampled path tests cover plain/encoded traversal and controls; sampled browser tests assert real interaction outcomes. Workflows define general tests, separate React/helpers tests, lint/format/typecheck, export compatibility checks, and the path-filtered Chromium suite. A pnpm lockfile is committed. These are positive engineering signals, not evidence that this exact SHA passed CI: no workflow run results or coverage reports were verified and no upstream tests were run. Actions referenced by major tags are not immutable commit pins. [S11, S15–S17]

Unauthenticated GitHub metadata on 2026-12-03 reported 129,884 stars, 11,469 forks, 1,744 open issues/PRs combined and last push 2026-12-03 16:24:24 UTC. A three-entry open-issue endpoint sample contained dependency-update PRs, so it cannot establish issue-resolution quality. The latest-release endpoint and tag resolution were checked independently of the main checkout. Popularity and release activity are not security or accessibility assurance. [M1–M3]

MIT permits commercial use, modification and redistribution subject to preserving notices, and disclaims warranty. Review additional dependency, icon/font and third-party registry licenses separately. No upstream code was extracted into this review. [S18]

## Comparison

| Option | Prefer when | Tradeoff versus shadcn/ui |
|---|---|---|
| MUI | A managed, styled React component package and Material-oriented conventions suit the product | Less local wrapper ownership; deeper visual deviations can require more adaptation |
| Mantine | A broad styled component/hook package suits the team | Package-level upgrades are more centralized; the source-copy workflow is less central |
| Base UI or React Aria Components directly | You want behavior primitives and will design the visual layer yourself | More design/assembly effort, less generated wrapper surface |
| shadcn/ui | You want control of source, styles and internal distribution | You own wrapper drift, composition tests and registry trust decisions |

These are architectural fit comparisons, not version-specific benchmarks or a claim that alternatives guarantee accessibility. Base UI and Aria are also present as shadcn registry bases, so direct use is not a mutually exclusive ecosystem choice. Public references: [MUI](https://mui.com/material-ui/), [Mantine](https://mantine.dev/), [Base UI](https://base-ui.com/), [React Aria](https://react-spectrum.adobe.com/react-aria/).

## Self-Hosting Notes and Adoption Gate

There is no mandatory service to deploy merely to use copied components. A team registry can distribute JSON and source from controlled hosting; running the entire Next.js documentation/creation site is a separate, larger operational surface, not necessary for component consumption. Do not assume that site’s analytics, demos and AI dependencies are required application dependencies. [S3, S6, S14]

Recommended rollout: select one base and a small component set; pin reviewed CLI/source inputs; preview changes in a clean, credential-minimal environment; approve the complete dependency/configuration/source diff; preserve license notices; add integration and accessibility tests; then establish an upstream-patch owner and upgrade cadence. Keep component source and lockfiles in version control. Rollback of Git files does not undo outbound requests or installation side effects.

## Evidence

All S citations are pinned to the reviewed SHA; directory links indicate inventories, not exhaustive code review.

- **S1:** [apps/v4/content/docs/(root)/index.mdx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/content/docs/%28root%29/index.mdx)
- **S2:** [package.json](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/package.json); [packages/shadcn/package.json](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/shadcn/package.json); [packages/shadcn/src/index.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/shadcn/src/index.ts)
- **S3:** [apps/v4/package.json](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/package.json); [apps/v4/registry/bases](https://github.com/shadcn-ui/ui/tree/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/registry/bases)
- **S4:** [packages/registry/package.json](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/package.json)
- **S5:** [apps/v4/registry/bases/radix/ui/dialog.tsx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/registry/bases/radix/ui/dialog.tsx); [apps/v4/registry/bases/base/ui/dialog.tsx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/registry/bases/base/ui/dialog.tsx)
- **S6:** [packages/registry/src/registry/schema.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/registry/schema.ts)
- **S7:** [packages/registry/src/updaters/update-files.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/updaters/update-files.ts)
- **S8:** [packages/registry/src/updaters/update-dependencies.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/updaters/update-dependencies.ts)
- **S9:** [packages/shadcn/src/commands/add.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/shadcn/src/commands/add.ts); [packages/shadcn/src/commands/diff.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/shadcn/src/commands/diff.ts)
- **S10:** [packages/shadcn/src/mcp/index.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/shadcn/src/mcp/index.ts)
- **S11:** [packages/registry/src/is-safe-target.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/is-safe-target.ts); [packages/registry/src/is-safe-target.test.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/is-safe-target.test.ts); [packages/registry/src/add-components.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/add-components.ts); [packages/registry/src/resolve-file-path.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/resolve-file-path.ts)
- **S12:** [packages/registry/src/registry/github-auth.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/registry/github-auth.ts); [packages/registry/src/registry/github-cli.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/registry/github-cli.ts)
- **S13:** [packages/registry/src/registry/fetcher.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/registry/fetcher.ts); [packages/registry/src/registry/context.ts](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/registry/src/registry/context.ts)
- **S14:** [apps/v4/components/analytics.tsx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/components/analytics.tsx); [apps/v4/app/layout.tsx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/apps/v4/app/layout.tsx)
- **S15:** [packages/react/package.json](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/react/package.json); [packages/react/src/questionnaire/questionnaire.browser.test.tsx](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/packages/react/src/questionnaire/questionnaire.browser.test.tsx)
- **S16:** [.github/workflows/browser-tests.yml](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/.github/workflows/browser-tests.yml)
- **S17:** [.github/workflows/test.yml](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/.github/workflows/test.yml); [.github/workflows/code-check.yml](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/.github/workflows/code-check.yml); [pnpm-lock.yaml](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/pnpm-lock.yaml)
- **S18:** [LICENSE.md](https://github.com/shadcn-ui/ui/blob/4057453399be6b9737a1645da46a78acc415c93a/LICENSE.md)
- **M1:** [Repository metadata](https://api.github.com/repos/shadcn-ui/ui) (mutable snapshot).
- **M2:** [Release](https://github.com/shadcn-ui/ui/releases/tag/shadcn%404.24.0) and public Git tag resolution.
- **M3:** [Open issues/PRs endpoint](https://api.github.com/repos/shadcn-ui/ui/issues?state=open&per_page=3) (bounded, mutable sample).

---

**Attribution:** shadcn and contributors, [shadcn-ui/ui](https://github.com/shadcn-ui/ui), MIT. Public-source analysis; no source code redistributed.
