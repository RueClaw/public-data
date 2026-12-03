# Game Dev Cheat Sheet

**Source:** https://gamedev-cheatsheet.com/
**Author:** Nicolas Zullo, identified by the [About page](https://gamedev-cheatsheet.com/about/) and homepage structured data.
**Date:** No publication or update date found in the inspected pages; retrieval is not a publication date.
**Reviewed:** 2026-12-03 (UTC)
**Retrieved:** 2026-12-03 UTC. Anonymous homepage HTML SHA-256: 5b204a93285d24689ce2a3b6818cf6b3347d330aa43fc70cf939aea757c96af7
**Verification:** Static public HTML and JavaScript inspection; homepage inventory, five full concept guides, About and Privacy; four external technical references checked. No source execution, animation testing, engine integration, accounts, signup, or performance benchmarks.
**Topic:** Interactive game-development glossary and AI-prompt companion, not a game engine or comprehensive textbook.
**License:** No explicit reuse license found in the inspected pages. Public availability does not grant permission to redistribute the site, code, animations, or prompt collection; seek permission or applicable terms before reuse beyond ordinary linking and independent analysis.

---

## Verdict

📚 **Good reference for vocabulary; read the detailed caveats before copying prompts.** The 34-concept collection gives beginners and AI-assisted game builders a useful map of rendering, game feel, systems, and performance. The sampled deeper guides are more careful than their short cards, but pseudocode and demonstration numbers are not production implementations or validated performance promises.

---

## Summary

The homepage groups 34 concepts into 3D & rendering (8), game feel (10), systems (9), and performance (7). Each pairs an explanation with an advertised interactive example and a copyable “prompt bit.” Dedicated pages add use cases, engine-neutral pseudocode, common mistakes, and sometimes further reading. This is a visual reference website, not a downloadable library or repository review. The interactive behavior was not executed or visually verified.

The educational approach is concrete: describe an observable effect, name the technique, then suggest a change to a game. Coyote time and input buffering cover opposite sides of jump timing; pooling, fixed timesteps, instancing, and spatial partitioning introduce common implementation vocabulary. These are useful starting points for discussion with a developer or coding assistant, not specifications sufficient to guarantee correct output.

The [About page](https://gamedev-cheatsheet.com/about/) explicitly says examples teach techniques rather than complete engine implementations, timings and distances need testing, and optimization must be measured in a representative scene. That qualification matters: the homepage's concise copy sometimes sounds more universal than the longer material supports.

The five-page sample deliberately spans all four categories: [delta time](https://gamedev-cheatsheet.com/concepts/delta-time/), [fixed timestep](https://gamedev-cheatsheet.com/concepts/fixed-timestep/), [frustum culling](https://gamedev-cheatsheet.com/concepts/frustum-culling/), [A* pathfinding](https://gamedev-cheatsheet.com/concepts/pathfinding/), and [draw calls](https://gamedev-cheatsheet.com/concepts/draw-calls/). Full HTML was inspected because reader-mode extraction omitted the guides' implementation and common-mistake sections. This is a bounded sample, not an audit of every concept or linked reference.

## Key Claims

- **Delta time makes movement frame-rate independent — useful, but conditional.** Units-per-second multiplied by elapsed seconds is correct for constant-velocity displacement. The prompt also clamps elapsed time to 0.05 seconds, which discards time on slower frames; the detailed guide acknowledges this explicitly. For physics, variable-step numerical integration can change behavior even with delta time. [Glenn Fiedler's linked explanation](https://gafferongames.com/post/fix_your_timestep/) supports the distinction and the fixed-step alternative. Treat “all movement” as shorthand, not a proof of equivalent simulations at every frame rate.
- **Fixed-step accumulation plus interpolation — sound outline, incomplete overload policy.** The guide tracks an accumulator and interpolates previous/current states, consistent with Fiedler. Its prompt describes an accumulator capped at 0.25 seconds, while the pseudocode caps the incoming frame duration before adding it: those are not identical operations. The common-mistakes section correctly calls for a catch-up budget and warns that a fixed timestep alone does not guarantee cross-machine determinism. Supply an explicit step limit/overload policy rather than copying the loop as a complete solution.
- **Frustum culling saves render work — do not equate visibility with gameplay inactivity.** Conservative world bounds and the distinction from occlusion culling are correctly described. However, the prompt tells readers to skip both drawing and animation updates outside the view. That is unsafe as a universal rule when animation drives gameplay, collision, root motion, or events; other cameras and shadow passes also need consideration. The guide's pseudocode only gates drawing, which is a narrower and safer claim. [Three.js Object3D documentation](https://threejs.org/docs/pages/Object3D.html#frustumCulled) identifies view-frustum culling as an object rendering property, not an application-wide simulation rule.
- **A* uses cost-so-far plus heuristic — correct concept, not complete algorithm.** Manhattan for four-way movement and octile for appropriate eight-way costs are reasonable defaults. The guide hides initialization, edge-cost accumulation, improved-path handling, and parent updates behind an undefined relaxation helper. Its linked [Red Blob Games introduction](https://www.redblobgames.com/pathfinding/a-star/introduction.html) makes cost tracking and improved-route updates explicit and is the better implementation starting point. The claimed roughly 40% fewer expansions is scoped to the site's maze, not a general speedup; it was not independently reproduced.
- **Instancing reduces compatible draw submissions — not every rendering cost.** The 400-to-1 example is a demonstration claim, not a measured end-to-end speedup. The detailed guide correctly warns about material splits, overdraw, shader cost, and lost visibility granularity. [Three.js InstancedMesh documentation](https://threejs.org/docs/pages/InstancedMesh.html) confirms shared geometry/material plus instance transforms and notes that bounds may need recomputation after transforms change. Real draw counts depend on passes, material groups, and visibility; benchmark the target scene.

## Strengths

- Consistent explanation → prompt → use case → pseudocode → pitfalls structure makes unfamiliar terms easy to discover and revisit.
- The sampled guides include meaningful caveats rather than just slogans: discarded elapsed time, physics overload, conservative bounds, diagonal corner cutting, and optimization bottlenecks.
- Links to Fiedler and Red Blob provide substantially deeper explanations; engine-neutral framing avoids pretending one engine API fits all projects.
- Core explanations and examples are present in anonymous HTML, without requiring an account or newsletter subscription.

## Gaps & Limitations

**Coverage:** The 34-item inventory is selective. It is not a sequenced course and does not provide comprehensive coverage of networking/rollback, save formats, audio systems, asset pipelines, accessibility, testing, or shipping/platform requirements. Numerical defaults such as jump windows, shake amplitudes, and camera distances need playtesting and accessibility controls. No learning-outcome study or comparative methodology was found in the inspected material.

**Precision and reproducibility:** Short prompts lose conditions present in the full guides. Bounds, units, coordinate conventions, movement costs, and engine-managed update loops must be specified when adapting them. No tests or benchmark harness were run, and no claim is made that the examples work across engines, browsers, input devices, or frame rates. The selected references were read, not all outgoing links.

**Maintenance:** The site names a maintainer and offers corrections through a public X profile. No dated changelog, version identifier, publication/update date, or linked source repository was found in the inspected pages. This does not establish inactivity; maintenance cadence and historical correctness remain unknown. The homepage content hash identifies this retrieval, not all scripts or every guide.

**Privacy:** The [Privacy page](https://gamedev-cheatsheet.com/privacy/) discloses first-party aggregate analytics, OVHcloud hosting, and newsletter data storage. It says analytics have no cookies, local storage, persistent visitor IDs, or fingerprinting, respect Do Not Track/Global Privacy Control, and expire raw measurements after 90 days. A static check of the homepage's linked JavaScript found DNT/GPC gating and a same-origin analytics POST with credentials omitted, supporting part of that disclosure. This is not proof of server retention, logging, or overall compliance. The policy also describes Cloudflare Turnstile on signup, email/consent/unsubscribe-token storage, deletion from live records on unsubscribe, and encrypted backups retained for 30 days. No form was submitted and no server controls were tested. Reading without subscribing avoids providing an email, but does not mean there is no analytics processing.

**Reuse:** No license grant was found in the inspected homepage, About, Privacy, or sampled guides. This review links and analyzes rather than republishes the source assets or prompt collection. Do not infer an open-source or Creative Commons license from public access or a copy button.

## Recommended Use and Alternatives

Use the site to identify a technique and formulate a question; then read the full concept page, follow its primary reference, translate to your engine's APIs, and test the result. For physics-loop decisions, prefer Fiedler's full treatment. For pathfinding implementation, prefer Red Blob's algorithm walkthrough and implementation material. For actual renderer behavior, consult the relevant engine documentation, such as Three.js. Those references are deeper complements, not replacements for the site's quick discovery format.

---

**Attribution:** Nicolas Zullo, Game Dev Cheat Sheet, https://gamedev-cheatsheet.com/. Independent review; no affiliation implied.
