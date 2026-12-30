# Jolt Physics (jrouwe/JoltPhysics)

**Repo:** [Jorrit Rouwe · Jolt Physics](https://github.com/jrouwe/JoltPhysics)<br>
**License:** [MIT](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/LICENSE). Include copyright and permission notices in copies or substantial portions.<br>
**Reviewed:** 2026-12-30 UTC<br>
**Revision:** [294d99a680c085d9afcd398a8e38c84854e249eb](https://github.com/jrouwe/JoltPhysics/commit/294d99a680c085d9afcd398a8e38c84854e249eb), master, committed 2026-12-30. Representative native paths: HelloWorld, Build, Jolt/Core and Physics, Docs, UnitTests/Physics and workflows.<br>
**Verification:** Static reading and independent timestep arithmetic. No engine builds, tests, benchmarks or runtime verification. The [interactive guide](jolt-physics.html) models decisions, not trajectories.<br>
**Stack:** C++17, CMake, standard library, host or bundled job system.<br>
**What it is:** In-process 3D collision detection and physics for games and VR. The separate [WebAssembly binding](https://github.com/jrouwe/JoltPhysics.js) is outside this review.

## Verdict

✅ **Deploy candidate for teams that control their simulation loop.** Jolt lets you prepare a chunk of a world in parallel and decide exactly which neighbors to wake when it leaves. That control is valuable for streamed levels, but the same policy can leave a crate suspended over a missing floor. Require a wake policy, capacity tests and, if applicable, cross-build replay checks before shipping. The [authors describe approximate physics](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/README.md#L21-L31), not engineering validation.

## What it is

Jolt handles body storage, collision queries, constraints and stepping. The host decides what collides, when updates run and how results become gameplay events. Consider it when physics shares CPU time with streaming, navigation and rendering.

A ray query illustrates the division. The broad phase shortlists bodies using bounds and layers. In the [narrow-phase ray path](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Collision/NarrowPhaseQuery.cpp#L40-L63), Jolt locks a candidate, checks that it still belongs to the broad phase, copies a transformed shape, then releases the lock before testing the ray. The expensive shape test need not hold the body lock.

## Stack and architecture

| Layer | Integration consequence |
|---|---|
| [Build](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Build/CMakeLists.txt#L1-L24) and [targets](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/README.md#L99-L132) | Upstream lists Windows, Linux, macOS, FreeBSD, iOS and Android among others. Match SIMD options to the minimum CPU, not the build machine. |
| [Scheduler](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/HelloWorld/HelloWorld.cpp#L230-L242) | Use the example thread pool or implement JobSystem to share workers with the host. |
| [Update](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/PhysicsSystem.cpp#L222-L279) and [completion](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/PhysicsSystem.cpp#L642-L686) | The main path locks bodies, dispatches work and waits at a barrier before unlocking. Parallel jobs do not make Update an asynchronous return. |
| [Solver](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L922-L1034) | Collision jobs find contacts; connected bodies form islands for solving. A single connected pile can behave differently under load than separated stacks. |

The [visibility contract](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/README.md#L25-L29) describes immediate same-thread changes and a consistent before-or-after view of a concurrent body edit. Do not infer an atomic snapshot of the whole world or a guarantee that a locking query never waits during Update. For long work, capture candidates and transformed shapes at a planned boundary and decide how stale results may be.

Keep IDs rather than borrowed pointers. Check lock success and membership separately; use [multi-body locks](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L126-L151) for groups and no-lock interfaces only with access already coordinated. [Contact callbacks](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Collision/ContactListener.h#L97-L103) can overlap on worker threads while bodies are locked. Collect events without taking locking interfaces; apply gameplay edits after the step.

## Key features and failure cases

### Stream the floor out, not the crate

1. [Prepare a batch](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Body/BodyInterface.h#L116-L144) off the critical path. Keep the resulting ID array intact for finalize or abort. Select activation explicitly on insertion.
2. Let a dynamic crate sleep on a static floor. [RemoveBody](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Body/BodyInterface.cpp#L139-L153) removes the floor from collision consideration; it does not destroy the body or wake its neighbors. With no other wake event the crate can stay asleep, unsupported.
3. Activate affected IDs or use [ActivateBodiesInAABox](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Body/BodyInterface.cpp#L230-L235) with filters and a box extending into the affected space. This collects broad-phase candidates, not a precise list of supported bodies. [Destroy only after removal](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Body/BodyInterface.h#L87-L103) if the floor is truly retired.

### A smaller step is not continuous collision detection

Start with a fixed 1/60 s tick. [Two collision steps](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L733-L744) mean two collision/integration passes of 1/120 s each, not twice the elapsed time. At constant 12 m/s, travel per pass drops from 20 cm to 10 cm. A small object can still cross a thin wall between samples. These are distances, not measured hit rates.

[LinearCast](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L673-L681) adds a translation sweep and can sacrifice remaining travel for that step after a hit. A long spinning bar can still miss a contact because the cast uses the rotated orientation rather than tracing the full arc.

### Deterministic stepping is not rollback netcode

The [documented baseline](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L789-L813) assumes the same binary, identical starting state and ordered mutations. Replay identical inputs and step sizes. For different platforms enable CROSS_PLATFORM_DETERMINISTIC (off by default), use the same source and matching defines including precision, then compare your actual compiler, CPU and OS combinations. Broad-phase candidate sets can vary with bounds maintenance; recheck actual bounds and sort. Even narrow-phase hits, callbacks and active IDs can arrive in different orders.

[SaveState](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L850-L854) covers simulation-modified state. If the host removed the floor or changed friction after the snapshot, restore membership, IDs and application-owned changes before replaying them. Input history, transport and reconciliation remain application work.

## Integration notes

- **Size for peaks.** [CreateBody](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/Body/BodyInterface.h#L41-L45) can return null. Inspect every [Update error bit](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Physics/EPhysicsUpdateError.h#L8-L16): pair cache, manifold cache or contact constraint exhaustion can discard contacts. Record the offending scene and adjust the corresponding Init budget. Separately, [fixed scratch allocation](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Core/TempAllocator.h#L61-L76) aborts on exhaustion; a [malloc fallback](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Jolt/Core/TempAllocator.h#L170-L190) trades that fixed limit for variable allocation cost.
- **Check content before committing.** [Dynamic meshes](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L213-L221) need supplied mass and inertia and cannot collide with meshes or heightfields. [Soft bodies](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L457-L465) lack soft–soft collision and ordinary constraints. [Double precision](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L754-L765) improves distant positions, but many query results are still floats relative to a chosen nearby offset.
- **Keep rebuildable originals.** Treat [cooked shape binaries](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L250-L255) as versioned caches, not portable archives. Uncooked ObjectStream data offers better compatibility prospects, not a guarantee. Follow the [trusted-data guidance](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/Architecture.md#L309); this library is not an authentication or network service.

## Maturity and performance

[Latest release v5.7.0](https://github.com/jrouwe/JoltPhysics/releases/tag/v5.7.0) was published November 14, 2026. This review covers later master, not that release. [Repository metadata](https://api.github.com/repos/jrouwe/JoltPhysics) at review: December 30 push, 13,940 stars, 1,268 forks and 16 open items including PRs. More useful evidence: GitHub reported successful [Build](https://github.com/jrouwe/JoltPhysics/actions/runs/52774955686) and [Determinism Check](https://github.com/jrouwe/JoltPhysics/actions/runs/52774955522) runs for the reviewed SHA. [Box grid tests](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/UnitTests/Physics/PhysicsDeterminismTests.cpp#L100-L185) and [selected scene checks](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/.github/workflows/determinism_check.yml#L35-L94) show what upstream exercises, not proof for arbitrary gameplay.

Use the [benchmark controls](https://github.com/jrouwe/JoltPhysics/blob/294d99a680c085d9afcd398a8e38c84854e249eb/Docs/PerformanceTest.md#L5-L22) to hold scene, iterations, motion quality and sleep policy constant while varying workers. Pin hardware, build, timestep and precision. Compare a dense pile with a streamed level; record tail tick times, active counts and error flags. No speed ranking follows from this review.

## Comparison

Shortlist by integration fit, not an assumed performance lead. Prefer evaluating [Bullet](https://github.com/bulletphysics/bullet3) first for an existing Bullet content pipeline, [PhysX](https://github.com/NVIDIA-Omniverse/PhysX) for a PhysX-based toolchain, or [Rapier](https://github.com/dimforge/rapier) for a Rust-native host. Jolt earns a trial where a C++ team wants explicit batch insertion and activation control.

**Attribution:** Jorrit Rouwe · jrouwe/JoltPhysics · MIT.
