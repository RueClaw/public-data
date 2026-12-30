# three-mesh-bvh (gkjohnson/three-mesh-bvh)

**Repo:** https://github.com/gkjohnson/three-mesh-bvh · [Offline guide source](three-mesh-bvh.html)<br>
**License:** [MIT](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/LICENSE) — retain the copyright and permission notice in copies or substantial portions.<br>
**Reviewed:** 2026-12-30 UTC<br>
**Revision:** [v0.10.1](https://github.com/gkjohnson/three-mesh-bvh/releases/tag/v0.10.1), released December 9, 2026; `3db180e5d24e44036b88a76fbdb6579278b80730`, also the [npm latest](https://registry.npmjs.org/three-mesh-bvh/latest) gitHead at review. Scope: CPU mesh and object queries, build ranges, pose and worker helpers, package, selected tests, benchmarks and CI.<br>
**Verification:** Static source review. No upstream install, build, tests, demos or benchmarks run. The interactive guide models the geometry independently.<br>
**Stack:** JavaScript, Three.js, TypeScript declarations, optional Web Workers.<br>
**What it is:** A spatial index for Three.js applications that repeatedly pick faces, check intersections or find nearby geometry.

## Verdict

✅ **Deploy candidate for repeated queries on dense, mostly stable geometry.** Try it where profiling shows triangle tests dominate. If the real cost is visiting thousands of small objects, a faster triangle search inside each one leaves that problem intact. Keep native picking as a correctness baseline.

## What it is

A bounding volume hierarchy (BVH) stores nested boxes around sets of primitives. A ray that misses a box can skip every triangle beneath it. A ray that enters still needs an exact face test. That distinction matters to an editor: moving a vertex can make the box lie, even if the displayed mesh looks right.

The [public entry point](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/index.js) exposes more than picking: mesh queries include closest-point tests and custom shape traversal. The useful design choice is that applications can keep Three.js hit conventions or work directly in geometry coordinates.

## Stack and architecture

| Layer | Responsibility |
|---|---|
| [Package](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/package.json) | ESM source, CommonJS build and declarations. No regular runtime dependencies listed; peer `three >= 0.159.0`, development range `^0.185.0`. Pin and check the actual pair. |
| [Mesh adapter](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/utils/ExtensionUtilities.js#L46) | Dispatches to the geometry’s tree when present. A shared geometry can serve differently positioned meshes. |
| [Traversal](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/cast/raycast.template.js) | Rejects the root or children by box, then tests leaf ranges using direct or indirect triangle lookup. |
| [ObjectBVH](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/ObjectBVH.js#L171) | Narrows the objects or instances considered before calling their raycasts. Refresh bounds for relative motion; rebuild when membership changes. |

## Key features and failure cases

### A nearest hit has a scope

[Three.js Raycaster](https://github.com/mrdoob/three.js/blob/r185/src/core/Raycaster.js#L214) visits objects and sorts results. With two accelerated meshes at distances 3 and 8, `firstHitOnly` can still yield **two** hits: the [mesh path](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/MeshBVH.js#L450) requests the closest on each. In contrast, an explicit [ObjectBVH raycast](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/ObjectBVH.js#L295) with that flag keeps one closest result across its indexed set. The [README](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/README.md#L180) flags the object and skinned APIs as newer and subject to change.

### A distance has a coordinate system

Direct `MeshBVH.raycastFirst` expects a local ray, local clipping distances and returns a local hit. Update world matrices, inverse-transform the ray and normalize the direction. For ordinary rotation and nonuniform scale, divide world near/far by the world length of one unit along that local direction. Transform the hit point back and measure from the original world origin before comparing objects. The [adapter](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/MeshBVH.js#L439) and [result conversion](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/utils/GeometryRayIntersectUtilities.js) do this for ordinary mesh picking.

With scale (2, 1, 1), a hit three units along local +X is six world units away. World far = 5 means local far = 2.5, not 5. Along +Y the limit remains 5. Do not generalize this example to sheared transforms without a separate parity check.

### A moved face is not a new face

Consider one double-sided triangle A at z = 0 with XY corners (0, 0), (2, 0), (1, 2). Cast from (5, 1, 3) down −Z with unrestricted distance. Assume one leaf and no excluded faces.

| Edit | Stored X extent (idealized) | Predicted result |
|---|---|---|
| Initial build | 0–2 | Correct miss. |
| Add 4 to every vertex X, leave tree untouched | 0–2 | False miss: traversal rejects the root before testing A. |
| [Refit](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/MeshBVH.js#L488) | 4–6 | Hit A at distance 3. |
| Append a second indexed triangle B four units farther right; refit the old leaf and aim at x = 9 | 4–6 | B has no entry in that leaf. |
| Rebuild over both faces | 4–10 | Hit B at distance 3. |

Moving the whole object leaves local vertices unchanged. Editing positions requires fresh bounds; update separate geometry bounds used by other consumers too. Refit preserves the partition, so large deformations can leave overlapping boxes that prune poorly. Rebuild for changed topology, index layout or coverage, and consider rebuilding when measured traversal cost grows.

For animation, [SkinnedMeshBVH](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/SkinnedMeshBVH.js#L37) reads posed vertices; update the skeleton before refitting. Alternatively [StaticGeometryGenerator](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/utils/StaticGeometryGenerator.js#L554) can bake skinning and morphs into a snapshot. Regenerate into the same target before refitting if layout stays stable. World transforms apply by default: avoid applying them twice.

### Preserve identity and check coverage separately

The [default build](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/GeometryBVH.js#L157) ensures an index and can reorder it. That matters if triangle 42 keys a painted label. Use `indirect: true` to keep the original layout at the cost of a lookup buffer. Use [resolveTriangleIndex](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/MeshBVH.js#L247) for a tree slot, not to remap an already resolved geometry ID.

[Range construction](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/build/geometryUtils.js#L60) uses an explicit build range **instead of** drawRange, otherwise drawRange. With groups, only covered intervals survive. For three triangles spanning nine indices, groups covering [0,3) and [6,9) leave the middle face out even in indirect mode. Direct builds split at group boundaries; indirect mode can pack covered entries into one root. Audit gaps before diagnosing a missing hit as a precision problem.

## Comparison and operating costs

- **Native Three.js:** start here for occasional picks or small meshes. No extra tree to maintain.
- **MeshBVH:** compare [CENTER, AVERAGE and SAH](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/Constants.js) on the same rays. CENTER splits mid-axis; AVERAGE uses centroid averages; SAH spends more build work scoring candidate splits. Measure peak bytes, retained nodes, build and refit time, and tail query latency. A slower build pays off only if query savings before the next rebuild cover the difference. The [benchmark](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/benchmark/run-benchmark.js) includes synthetic torus and plane workloads, not evidence of 60 FPS in a supplied scene.
- **[Jolt Physics](https://github.com/jrouwe/JoltPhysics):** choose a physics engine when bodies need simulated motion and collision response. An intersection query alone does not advance a world or solve contacts.

## Integration and lifecycle

No hosted backend, accounts or credentials are required for local geometry queries. Keep input size limits and cache validation in the application. [GenerateMeshBVHWorker](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/workers/GenerateMeshBVHWorker.js#L95) copies by default; opting into buffer transfer can detach ordinary position and index storage until completion. Range or interleaved position builds fall back to copying. [ParallelMeshBVHWorker](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/workers/ParallelMeshBVHWorker.js#L167) needs shared memory and a cross-origin isolated browser context for parallel work; otherwise expect the single-worker fallback. Reuse workers and dispose them when finished.

Cache [serialized trees](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/core/MeshBVH.js#L156) with matching positions, index ordering, ranges, options and library version. Deserialization can set the index by default; it cannot turn unrelated vertex data into the indexed surface. [disposeBoundsTree](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/src/utils/ExtensionUtilities.js#L196) clears the geometry reference, not other holders or renderer resources. Coordinate ownership for shared geometry.

## Evidence and limits

The default branch is `master`, not `main`. Its [December 16 tip](https://github.com/gkjohnson/three-mesh-bvh/commit/37ea8d772c9260e73df9f9731a4935d6b015836d) was [eight commits beyond the release](https://github.com/gkjohnson/three-mesh-bvh/compare/v0.10.1...37ea8d772c9260e73df9f9731a4935d6b015836d), including GPU code and test changes. The [repository metadata](https://api.github.com/repos/gkjohnson/three-mesh-bvh) snapshot showed 3,693 stars, 386 forks, 117 open items including PRs and a December 30 push. Those are activity signals, not correctness evidence.

[CI](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/.github/workflows/node.js.yml) specifies Node 24 with Three.js 0.159.0, 0.168.0 and latest, including build, benchmark, lint and tests. [Seeded ray comparisons](https://github.com/gkjohnson/three-mesh-bvh/blob/3db180e5d24e44036b88a76fbdb6579278b80730/test/RandomRaycasts.test.js#L182) check native and accelerated hits, including nearest results. This is evidence of test design, not a verified green run or coverage of every peer version. GPU behavior, worker performance and browser compatibility were not tested.

**First experiment:** replay a fixed set of hits and misses on independent geometry copies, matching groups, side, clipping and transforms. Compare world points, distances and original face labels before timing. Include the moved face and nonuniform scale examples above. Reject a faster configuration if it changes which surface is selected.

---

**Attribution:** Garrett Johnson, [gkjohnson/three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh), MIT.
