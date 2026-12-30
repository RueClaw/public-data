# JoltPhysics.js (jrouwe/JoltPhysics.js)

**Repo:** [Jorrit Rouwe / JoltPhysics.js](https://github.com/jrouwe/JoltPhysics.js)<br>
**License:** [MIT](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/LICENSE). Retain the copyright and permission notice in copies or substantial portions; check bundled components separately.<br>
**Reviewed:** 2026-12-30 UTC<br>
**Revision:** [9ff0665b2fd97a53f929cd3b0e479c86a84bdce2](https://github.com/jrouwe/JoltPhysics.js/commit/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2), 2026-12-23. Scope: binding, package, build, selected example source, CI and the matching native interface declaration.<br>
**Verification:** Static review and independent timing arithmetic. No upstream install, build, tests, demos, profiling or browser integration run. [Interactive timing guide](jolt-physics-js.html) (HTML source; open standalone).<br>
**Stack:** C++, Emscripten WebIDL Binder, WebAssembly, JavaScript ES modules, generated TypeScript declarations.<br>
**What it is:** A way to call Jolt's rigid-body physics from JavaScript while retaining much of its native object model.

## Verdict

⚠️ **Interesting — a good fit if you want Jolt specifically and can own its lifecycle.** Start with the embedded single-thread build. Before adopting it, prove that a scene can be created, stepped and torn down repeatedly in your target browser. The examples teach calls more reliably than they teach resource management.

## What it is

The binding gives a browser application control over bodies, collision filters, constraints and callbacks without requiring a particular renderer. It does not decide how a delayed render frame should affect the game clock. That distinction matters even before choosing a faster build.

### A 100 ms hitch becomes 33.33 ms

The [shared example loop](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/Examples/js/example.js#L120-L181) caps the delta at 1/30 second, advances its own clock by that capped value and requests two collision steps only when the result exceeds 1/55 second. The [native declaration](https://github.com/jrouwe/JoltPhysics/blob/1a14e5e68d25c425a70fd1f04dcad21339176615/Jolt/Physics/PhysicsSystem.h#L155-L162) defines the delta as **total** time, divided between collision steps.

| Input interval | Time passed to Step | Collision intervals | Discarded |
|---|---:|---:|---:|
| Exactly 1/55 s | 18.18 ms | 1 × 18.18 ms | 0 |
| 20 ms | 20 ms | 2 × 10 ms | 0 |
| 100 ms | 33.33 ms | 2 × 16.67 ms | 66.67 ms |

Rounded arithmetic, not measurements. Three such hitches request only 100 ms of simulation over 300 ms of wall time. Extra subdivisions cannot recover discarded time. If replay or synchronization matters, own the fixed tick, backlog limit and policy for missed ticks outside the sample.

## Stack and architecture

| Layer | Evidence | Integration consequence |
|---|---|---|
| Native dependency | [CMake FetchContent](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L103-L111) pins [1a14e5e68d25c425a70fd1f04dcad21339176615](https://github.com/jrouwe/JoltPhysics/commit/1a14e5e68d25c425a70fd1f04dcad21339176615), not a submodule. | The pin is [18 commits ahead](https://github.com/jrouwe/JoltPhysics/compare/v5.7.0...1a14e5e68d25c425a70fd1f04dcad21339176615) of the latest native release, [v5.7.0](https://github.com/jrouwe/JoltPhysics/releases/tag/v5.7.0). Match headers to the pin. |
| Glue | [CMake](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L194-L248) combines IDL by build type, invokes the WebIDL binder and generates declarations with webidl-dts-gen. | Treat the selected IDL as the callable surface. Debug renderer exposure varies by build. |
| World | [JoltInterface](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/JoltJS.h#L425-L476) retains layer filters, allocator, jobs and physics system. | The wrapper deletes those subsystems. Do not separately dispose the borrowed system or [body interface](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/JoltJS.idl#L2677-L2683). |

The README describes [near-complete native coverage](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/README.md#L27-L31), not a measured parity result. A concrete difference: [IDL Step](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/JoltJS.idl#L4076-L4077) takes two arguments and returns void. The wrapper supplies the allocator and job system to the four-argument native Update and drops its **EPhysicsUpdateError** result. A caller expecting to branch on that return value needs a different binding or a native integration.

## Key features and integration traps

### Seven builds, one easily missed import

The [manifest](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/package.json) has seven implementation choices. The package root aliases the first; the two exported binary asset paths are not additional builds.

| Delivery | Single thread | Multithread |
|---|---|---|
| Embedded WASM | wasm-compat | wasm-compat-multithread |
| Embedded with debug checks | debug-wasm-compat | debug-wasm-compat-multithread |
| Separate WASM | wasm | wasm-multithread |
| JavaScript fallback | asm | — |

The [Vite example](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/README.md#L81-L96) describes the split loader but imports the root. That resolves to the [single-file build](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L173-L179). Passing a URL does not change the selected implementation. For a split build, the intended pairing from the exports is:

```js
import initialize from "jolt-physics/wasm";
import binary from "jolt-physics/jolt-physics.wasm.wasm?url";

const Jolt = await initialize({ locateFile: (name, prefix) =>
  name.endsWith(".wasm") ? binary : prefix + name });
```

Static suggestion, not a tested Vite recipe. Alternatively serve the matching binary beside its loader. Check the emitted production URLs and actual requests before claiming a caching benefit. The threaded split loader has its own **jolt-physics.multithread.wasm.wasm** asset.

### Four lifetime rules

Upstream [warns that most samples omit cleanup](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/README.md#L130-L160). Follow the [explicit cleanup example](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/Examples/proper_cleanup.html#L40-L92) instead:

1. **Owned temporaries:** destroy copied input vectors and spent creation settings with Jolt.destroy. A JavaScript variable falling out of scope is not the release operation.
2. **Shared objects:** reference-counted objects start at zero. The example takes a shape reference with AddRef before destroying the compound settings, then calls Release once body creation settings retain the shape. Do not directly destroy a shared shape still in use.
3. **Registered bodies:** remove an added body, then DestroyBody by ID, before destroying the world. Do not also destroy the body wrapper as an owned temporary.
4. **Borrowed data:** the [mesh conversion](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/Examples/js/example.js#L245-L254) clones vertex data before freeing the triangle context. A typed view aliases native storage. If enabling [optional heap growth](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L33-L40), reacquire views from the current heap after possible growth; that does not prolong the underlying object's lifetime. See [Emscripten memory views](https://emscripten.org/docs/porting/connecting_cpp_and_javascript/Interacting-with-code.html#access-memory-from-javascript).

## Self-hosting and workers

The [example server](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/serveexamples/serveexamples.cjs#L1-L12) uses COOP same-origin and COEP require-corp. For [browser pthreads](https://emscripten.org/docs/porting/pthreads.html), check a secure context, crossOriginIsolated, SharedArrayBuffer, compatible embedded resources and reachable worker modules. The [build script](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/build.sh#L17-L32) enables SIMD for threaded targets. Check WebAssembly SIMD support too; keep a separate single-thread choice when prerequisites fail.

[Pool capacity](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L68-L78) is 16, not a promise of 16 active physics workers. The wrapper also considers CPU count and the configured maximum. Native Update waits for its jobs. Calling Step on the UI thread still occupies that caller; moving world ownership into an application worker is a separate design.

A [CMake warning](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L24-L28) cautions against threaded JS callbacks, yet the [threaded conveyor example](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/Examples/conveyor_belt_threaded.html#L90-L106) explicitly configures a module, listener pointer and shared arrays, then [registers the listener](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/Examples/conveyor_belt_threaded.html#L165-L171). The [worker hook](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/multi-threaded.js) imports setup code per worker. Do not assume closures transfer. Keep the listener alive while registered, copy any callback data needed later and finish pending work before disposal. This is a pattern to validate, not evidence of universal callback support.

[DOUBLE_PRECISION and CROSS_PLATFORM_DETERMINISTIC](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/CMakeLists.txt#L18-L34) default off. Precision, SIMD and determinism are distinct build decisions. For native replay compare matching engine revisions, flags, inputs and tick schedules rather than assuming equality from a shared codebase.

## Release evidence and comparison

[GitHub release 1.1.2](https://github.com/jrouwe/JoltPhysics.js/releases/tag/1.1.2) (2026-11-21) and [npm metadata](https://registry.npmjs.org/jolt-physics/1.1.2) point to 4a180925b90660a19b75ae576bd8abca6673bf71. The [release pin](https://github.com/jrouwe/JoltPhysics.js/blob/1.1.2/CMakeLists.txt#L103-L111) matches, but reviewed main is [two commits newer](https://github.com/jrouwe/JoltPhysics.js/compare/1.1.2...9ff0665b2fd97a53f929cd3b0e479c86a84bdce2) despite the same manifest version. [Repository metadata](https://api.github.com/repos/jrouwe/JoltPhysics.js) showed 618 stars, 61 forks, two open items including possible PRs and a December 23 push. These are activity signals only.

GitHub reports [success at this SHA](https://github.com/jrouwe/JoltPhysics.js/actions/runs/52245997147). The [main workflow](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/.github/workflows/build-and-deploy.yml) uses Node 24, [builds examples](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/ci/build-examples.sh) with [emsdk 6.0.13](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/ci/install-emsdk.sh), deploys examples and [skips already published versions](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/ci/npm-publish.sh). No separate behavioral test step appears there or in the package scripts. A green run does not establish teardown correctness, browser coverage or binary parity.

Choose **native Jolt** when direct update status and allocator control matter more than browser delivery. Choose **JoltPhysics.js** when the browser is the target and the application can manage ownership. If the application already uses a rendering framework, evaluate an [upstream-listed adapter](https://github.com/jrouwe/JoltPhysics.js/blob/9ff0665b2fd97a53f929cd3b0e479c86a84bdce2/README.md#L162-L168) before writing scene synchronization yourself; its cleanup and version compatibility remain separate checks.

---

**Attribution:** Jorrit Rouwe, JoltPhysics.js and Jolt Physics. Binding licensed under MIT.
