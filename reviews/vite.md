# Vite (vitejs/vite)

**Repo:** [vitejs/vite](https://github.com/vitejs/vite) · [Interactive guide source](vite.html)\
**License:** [MIT](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/LICENSE) — retain copyright and permission notices in copies or substantial portions. Check plugins and shipped dependencies separately.\
**Reviewed:** 2026-12-30 UTC\
**Revision:** [v8.4.6](https://github.com/vitejs/vite/releases/tag/v8.4.6), released 2026-12-24, `b7d48ab6fa701064221b49f1fb1c4bd653b5af9b`. Scope: core CLI, dev server, optimizer, plugins and build in packages/vite; selected docs, playground tests and CI.\
**Verification:** Static review only. No upstream install, execution, tests, benchmarks or deployment.\
**Stack:** TypeScript, Node.js, Rolldown, Oxc, PostCSS and Lightning CSS.\
**What it is:** A development server and production build tool for web apps, libraries and frameworks.

---

## Verdict

✅ **Deploy candidate for modern client apps with an independent type check and a production host.** Vite lets teams work on one screen without bundling the entire app on every edit. The main migration risk is assuming that a working dev screen proves that plugins, imports and lazy routes behave the same way in the emitted files.

## What It Is

Start with a cart that imports a currency formatter and loads a receipt viewer only on demand. In development the browser can request the cart before anyone needs the receipt code. In production a bundler can put the cart and formatter in one file and leave the viewer for later. Understanding that difference is more useful than a startup speed claim.

The [CLI](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/cli.ts) separates serve, build and preview. This review follows ordinary unbundled development: [experimental.bundledDev defaults to false](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/config.ts#L927). It covers the [stable release](https://registry.npmjs.org/vite/latest), not [main at 744c1c3](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/packages/vite/package.json), whose manifest already says [8.5.0-beta.0](https://github.com/vitejs/vite/releases/tag/v8.5.0-beta.0).

## Stack

| Layer | Contract | Consequence |
|---|---|---|
| [Node package](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/package.json) | Node `^20.19.0 \|\| >=22.12.0`, Rolldown `~1.6.0` | Check templates and plugins for stricter engines. |
| [Transforms](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/migration.md) | Oxc for JS transforms and default client JS minification; Lightning CSS for default CSS minification | Revisit old esbuild-specific tuning. |
| [Default production target](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/build.md) | Chrome and Edge 111+, Firefox 114+, Safari 16.4+ | This is a syntax target, not automatic API polyfills. Test the actual browser matrix. |

## Key Features

### Pre-bundle packages, not every screen

The [optimizer](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/optimizer/index.ts#L836) uses Rolldown to turn dependencies such as CommonJS packages into browser-consumable modules and consolidate packages with many internal imports. [Discovery and caching](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/dep-pre-bundling.md) mean a new bare import can cause another optimization and sometimes a reload. Application source follows a different path: the [request transformer](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/server/transformRequest.ts#L268) loads and transforms modules as requested.

### Follow the edit back to its owner

In the illustrated chain `main.ts → Cart.ts → money.ts`, [import analysis](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/plugins/importAnalysis.ts#L887) records edges and accepted dependencies. On an edit Vite [walks importers and invalidates cached work](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/server/hmr.ts#L700). If Cart explicitly [accepts the changed formatter](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/api-hmr.md), its callback can redraw using the replacement. Remove the handler and, assuming no other boundary, the walk reaches a root with no importer: [a dead end](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/server/hmr.ts#L857) can force a full reload. State preservation is not guaranteed.

### A change that looks successful but fails CI

Suppose `format(amount: number)` receives `"12"`. The [TypeScript transform](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/features.md) can still emit JavaScript; a separate `tsc --noEmit` covering that call rejects the string. This is an illustrative counterexample, not a test result. Keep type checking beside the production build, not inside the edit loop.

## Architecture

For a normal static app, [build.ts](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/build.ts#L631) starts from HTML and [invokes Rolldown](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/packages/vite/src/node/build.ts#L926) to write or generate output. Static imports can share an entry chunk. A literal dynamic import of the receipt can create a lazy chunk; if it needs a shared chunk, [Vite can preload that dependency in parallel](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/features.md#async-chunk-loading-optimization). Verify emitted requests rather than budgeting one chunk per module.

Two migration checks matter:

- **Hook coverage.** [resolveId, load and transform](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/api-plugin.md) participate in ordinary dev requests. Do not depend on moduleParsed or generateBundle there. Exercise a real production build for plugins that generate output.
- **Output and interop.** The [v7 migration notes](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/migration.md) rename build.rollupOptions to build.rolldownOptions. Object-form output.manualChunks is gone; the function form is deprecated. Evaluate output.codeSplitting instead. Check CommonJS default imports too: for an .mts importer the default is module.exports, not necessarily its .default property.

## Comparison

| Starting point | Choice | Why |
|---|---|---|
| Modern browser app with a lazy route | Vite directly | Inspect the import graph and own the build settings. |
| Existing [webpack loaders](https://webpack.js.org/concepts/loaders/) | Keep webpack until parity is demonstrated | Loader chains do not translate automatically to Vite hooks. |
| Asset-heavy site with few custom rules | Trial [Parcel](https://parceljs.org/) | Its zero-configuration approach may already cover the inputs. |
| Server-rendered routes | Framework-managed Vite | [Low-level SSR](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/ssr.md) leaves client/server coordination to the integrator. |

These are selection criteria, not head-to-head measurements. The [Environment API](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/api-environment.md) models separate client and server graphs and additional runtimes. It is a release candidate with some experimental APIs, distinct from both stable client builds and the environment variables below.

## Self-Hosting Notes

- Serve the default [dist output](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/static-deploy.md) on a production static host. Preview is a local inspection tool. For SSR, deploy the appropriate server runtime as well.
- For a site under `/shop/`, set [base](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/build.md#public-base-path) accordingly and request a lazy route there. Imported assets and CSS URLs can be rewritten; [arbitrary runtime URL strings](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/assets.md) may escape analysis.
- Treat [VITE_ variables](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/guide/env-and-mode.md) as public client configuration, usually strings. Keep credentials and authorization decisions on the backend. Keep development local; restrict [allowed hosts and CORS](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/docs/config/server-options.md) explicitly when sharing. Neither replaces authentication or server-side input validation.

## Evidence and limits

The [CI definition](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/.github/workflows/ci.yml) includes unit, serve, bundled-serve and build jobs, with Node 20, 22, 24 and 26 in the matrix. The [HMR](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/playground/hmr/__tests__/hmr.spec.ts), [CommonJS optimization](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/playground/optimize-deps/__tests__/optimize-deps.spec.ts) and [dynamic import](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/playground/dynamic-import/__tests__/dynamic-import.spec.ts) fixtures target meaningful boundaries. Their presence is evidence of coverage intent, not a passing run. [Repository metadata](https://api.github.com/repos/vitejs/vite) showed a December 30 push; popularity and issue counts do not establish reliability.

To check the [README’s performance claims](https://github.com/vitejs/vite/blob/b7d48ab6fa701064221b49f1fb1c4bd653b5af9b/README.md), pin the same machine, app, runtime, lockfile and plugins. Separate cold optimization from warm reloads, record navigation-to-render and edit-to-paint over repeated runs, and count full reloads separately. Report median and tail times alongside browser cache settings. No timing or compatibility guarantee follows from this review.

**Attribution:** VoidZero Inc. and Vite contributors · vitejs/vite · MIT
