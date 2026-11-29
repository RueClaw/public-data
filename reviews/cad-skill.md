# CAD Skill (flowful-ai/cad-skill)

**Repo:** https://github.com/flowful-ai/cad-skill
**Author:** Nicolas Chourrout / Flowful.ai
**License:** PolyForm Noncommercial 1.0.0; source-available, not a permissive commercial-use license. Preserve license and required notices when redistributing covered material.
**Reviewed:** 2026-11-29 (UTC)
**Revision:** ebc80490a67b566b30c4a22407acd9f569650958 (main); root documentation, all helper modules, example designs and tests. No tags or published releases returned at review time.
**Verification:** Static source and public metadata review only. No installation, source/test execution, model generation, slicing or physical printing.
**Stack:** Python 3.10–3.12 as documented; CadQuery/OpenCASCADE, trimesh, pyrender/OpenGL, Pillow, NumPy, lxml; Shapely for scan outlines.
**What it is:** A Claude Code skill plus local Python tools for turning descriptions into editable parametric FDM parts, mesh exports and visual feedback—not a hosted CAD product or autonomous manufacturing system.

---

## Verdict

⚠️ **Interesting — a useful hobby CAD workbench, not a printability certificate.** The practical value is the combination of parameter-first scripts, staged user feedback, reusable Gridfinity geometry and structured failure reports. Its checks are narrower than some documentation claims, generated Python runs with host authority, and the noncommercial license rules out assuming unrestricted business reuse. Use it for supervised, noncritical prototyping with slicer inspection and test fits.

## What It Is

The agent is the orchestrator: it gathers measurements, researches dimensions, writes CadQuery Python, invokes a subprocess wrapper, examines six-view previews and iterates with the user. The repository contains neither an LLM client nor a web backend. Installation instructions place the skill in Claude Code's skill directory, but the helpers are ordinary local command-line programs. The source skill was inspected as data, not adopted or executed. [S1]

Four shipped example scripts cover two Gridfinity bins, a cat-flap cover and a segmented cable tray. The README also shows preview images for other designs; those images are not evidence that all corresponding source models ship or that this reviewer reproduced the prints. The scan-derived mouse cradle and MakerWorld claims are upstream demonstrations, not independently verified dimensional or manufacturing results. [S1], [S7]

## Stack

| Layer | Tech |
|-------|------|
| Orchestration | Claude Code skill prose; host agent supplies model/tool permissions |
| CAD geometry | CadQuery Python over OpenCASCADE/OCP |
| Mesh checks | trimesh + NumPy; separate lightweight mesh_io module |
| Preview | pyrender offscreen OpenGL, Pillow; Linux defaults to EGL |
| Scan outline | trimesh sections, Shapely polygon union and simplification |
| Outputs | Python sources, STL, optional STEP/3MF, PNG; no database |
| Tests | pytest functions and generated temporary geometry fixtures |

## Key Features

### Structured repair loop without mandatory rendering

The wrapper captures stdout, stderr, return code and output paths as JSON. Strict mesh checks do not require importing pyrender; previewing is optional. It measures every loadable STL and accumulates mesh/bed errors rather than abandoning the remaining parts after one failure. This separation is a good dependency and repair-loop design. [S2], [S3]

However, a bare successful process can report success without creating a model. Only strict or bed mode requires an STL, and mesh checking occurs only for preview, strict or bed mode. STEP and 3MF files are discovered, not geometrically validated. A preview alone does not make non-watertightness fatal. [S2]

### Parametric Gridfinity builder

GridfinityBin centralizes 42 mm grid pitch, 7 mm height units, the base profile, stacking lip, magnet/screw bores, pockets, compartments and finger notches. It batches boolean cutters and checks outer-wall bounds, maximum pocket depth and screw-floor clearance. Tests assert dimensions, watertightness and invalid configurations. This is substantially more useful than repeatedly prompting an agent to invent the base profile. [S4], [S8]

“Spec-compatible” remains an upstream claim: this review did not compare manufactured specimens against a reference baseplate. Validation is also not complete input sanitization: compartment counts are divided without a positivity check, pocket depth checks only an upper bound, and arbitrary polygon shape validity is not comprehensively checked. Axis-aligned clearance checks do not measure minimum wall thickness everywhere around curved corners or intersecting features. [S4]

### Bed fit and mating checks are real—but bounded

Bed fit compares each STL's axis-aligned extents against a named/custom volume, reserves 5 mm on each XY side and allows an XY swap. It does not search arbitrary rotations, nest a whole plate, account for every printer exclusion zone, check adhesion or verify a usable print orientation. Each part is treated as its own print. [S3]

Mating checks intersect CadQuery solids at the assembled position, then probe positive/negative translations of clearance + 0.1 mm along selected axes, requiring a minimum overlap volume for capture. This catches obvious collisions and loose alignment. It is not continuous collision analysis, rotational restraint, insertion-path planning, tolerance-stack analysis, friction/strength simulation or a guarantee against physical rattling. The cable-tray example intentionally checks Y only because screws hold the other directions. [S5], [S7]

### Scan-to-pocket and presentation tools

The scan helper PCA-aligns XY, optionally rescales to known dimensions, samples horizontal sections, unions polygons, simplifies the outline and optionally searches rotations in 0.1-degree steps for a smaller bounding square. Its defaults discard loops with fewer than ten points or area at most 500 square mm and retain only the largest polygon in a MultiPolygon. Those choices suit some large object scans but can lose small features/disconnected regions; missing usable sections and malformed dimensions are not comprehensively guarded. Shapely is imported but absent as an explicit direct requirement. [S6], [S9]

The renderer provides useful exterior views and estimated PLA mass. The mass formula is a skin-area/volume approximation with assumed shell and infill, not slicer toolpath mass or print time. Offscreen rendering still needs a working OpenGL backend; “headless” does not mean dependency-free. [S3], [S10]

## Architecture

The dependency flow is: agent-authored Python → wrapper subprocess → CadQuery exports → mesh_io checks → optional preview PNG → agent/user inspection. Gridfinity and mating helpers are intended to be copied alongside generated scripts, making projects portable at the expense of manual version tracking and license-notice obligations. [S1], [S2], [S3], [S4], [S5]

There is no enforced state machine for feedback phases, no independently enforced approval gate, no task scheduler, and no durable agent memory inside this repository. Instructions to wait for user feedback, validate dimensions and inspect previews depend on the host agent following them. The executable validation is the narrower set described above, not every checklist item in SKILL.md.

### Geometry and printability claim audit

- **Watertight is not certified valid:** mesh loading rejects missing geometry and non-finite vertices, removes degenerate faces and merges vertices before checking watertightness. It does not establish mechanical strength, correct winding/volume in every case, absence of self-intersection, intended units, feature correctness or printability. There is no second nonempty-face guard after degenerate-face removal. [S3]
- **Positive volume is insufficient:** design-review.md says volume greater than zero confirms a valid solid. A positive scalar volume alone is not a complete B-rep validity check. The wrapper does not call a comprehensive CAD-kernel validity test. [S2], [S11]
- **Overhang snippet contradicts its own bed assumption:** the documentation calls a downward-facing flat bottom safe, but its formula gives that normal approximately 90 degrees and flags it above the 45-degree threshold. It has no bed-contact exclusion and counts faces rather than surface area. This is a static algebraic finding, not a runtime reproduction. [S11]
- **“Thin wall detection” is a global fill ratio:** volume divided by bounding-box volume cannot establish minimum local wall thickness. An otherwise solid model can still contain a fragile thin feature. The helper appears only in documentation, not as an enforced wrapper gate. [S11]
- **3MF caveat is documented, not enforced:** the converter warns that trimesh export can mishandle enclosed cavities and recommends native CadQuery export, but convert() still exports any loaded mesh without detecting that case. Its tests check file existence/missing input, not cavity-preserving round trips. Treat the cavity behavior as an upstream warning, not an independently reproduced defect. [S12], [S8]

## Security, Privacy and Cost

**Authority:** subprocess.run uses the current Python interpreter, the model's directory and the inherited environment. It avoids shell-string invocation but is not a sandbox: generated Python can access files, credentials, processes and network resources available to that user. The 180-second default timeout bounds the model subprocess wait, not all rendering or descendant-process behavior; output capture has no explicit size limit. Use a restricted disposable environment without secrets, deny unnecessary network access and review generated code before running it. [S2]

**Privacy:** no explicit telemetry client, hosted account system, credential store, network API or authentication/CORS surface was found in the inspected helper modules. That is not an offline guarantee for the full workflow. Claude Code and any research tools may send descriptions, product measurements, photos, scans, model source, previews and tracebacks to their configured providers. The skill offers no redaction or data-retention enforcement. Treat scans/photos of proprietary parts as sensitive. [S1], [S2]

**Cost:** no repository service fee, model billing implementation or hard spend cap is present. Agent subscriptions/API usage, repeated repair attempts, local geometry/render compute, storage and failed physical prints remain real costs. There is no price or usage benchmark here; no paid calls or runtime/model downloads were performed for this review.

## Persistence and Recovery

The durable unit is the local script plus copied helper versions and generated artifacts. The wrapper finds recent files by modification time in the script directory; it has no manifest of expected output hashes, atomic transaction, run-specific directory or concurrency lock. A concurrent writer can contaminate discovery; subdirectory exports are not discovered. On nonzero process exit, outputs are not enumerated even if partially written. A timeout returns structured failure but does not roll back side effects. [S2]

Preview paths and converter destinations may overwrite existing files. JSON is printed to stdout rather than saved as a journal. On a load failure, bboxes contains only successfully measured entries, so it need not remain positionally aligned with stls; callers should not zip those arrays blindly. Overall success can be false even when watertight is true for the subset loaded. [S2], [S12]

Keep one run directory per attempt, preserve inputs and exact helper/dependency revisions, save the JSON receipt, explicitly enumerate expected exports, and inspect partial outputs before retrying. The supplied .gitignore excludes STL/3MF/STEP and most generated preview images, so ordinary source commits are not backups of final print artifacts. [S13]

## License, Dependencies and Maturity

The actual LICENSE is **PolyForm Noncommercial 1.0.0**, including a Required Notice naming Nicolas Chourrout. GitHub metadata reports “Other / NOASSERTION”; that is not an absence of license. Hobby/research use fits the stated scope more naturally than commercial product design. Do not assume copying the helpers into a deliverable removes their license restrictions, or that all generated-output licensing questions are settled by this review. The mouse-bin example attributes its scan-derived outline to robomo on Printables; the original scan’s licensing was not independently checked, so do not assume the root license resolves third-party scan rights. No upstream code is extracted here. [S14]

requirements.txt describes versions as pinned, but uses ranges such as cadquery >=2.6.1,<3 and NumPy >=1.24,<3, with no lockfile or hashes. Python 3.12 is selected in .python-version. pytest and the directly imported Shapely are not declared in that requirements file; transitive availability is not a reproducible dependency contract. Native OCP/OpenGL libraries and each dependency's license/security terms still matter. No package vulnerability or complete transitive license audit was performed. [S9]

Public metadata on the review date: created 2026-02-10; last push 2026-11-09; 742 stars, 53 forks, zero open issues/PRs as counted by GitHub. The reviewed commit adds bed/mating checks and two examples. No tags or releases were returned; the tree contains no GitHub Actions workflow, and the reviewed SHA's check-runs endpoint returned zero. Closed PRs show practical iteration, not demonstrated continuous validation. Popularity and closed issues do not prove reliability. [M1], [M2], [M3], [M4]

The shipped tests cover wrapper success/failure, strict empty output, mesh and bed checks, STEP discovery, preview file production, Gridfinity dimensions/invalid parameters, mating collisions/capture and basic 3MF export. Important missing evidence includes scan-outline tests, physical-fit/strength tests, cavity-preserving conversion checks, robust timeout/process-tree tests and a cross-platform render matrix. **None of the upstream tests were run in this review.** [S8]

## Comparison

| Aspect | CAD Skill | Direct CadQuery / CQ-editor | OpenSCAD |
|--------|-----------|----------------------------|----------|
| Main value | Agent workflow plus FDM helpers | Underlying Python CAD library and interactive inspection | Script-based solid CAD compiler |
| Human role | Prompt, inspect code/previews, validate prints | Write/control geometry explicitly | Write/control declarative model explicitly |
| Repair support | JSON subprocess results and checklist | Build your own automation | Build your own automation |
| Tradeoff | Convenient, but agent and noncommercial-license constraints | More manual; no need to adopt this skill | Different language/kernel workflow; no bundled agent loop |

[CadQuery](https://github.com/CadQuery/cadquery) and [OpenSCAD](https://github.com/openscad/openscad) are established source-first alternatives; their public README descriptions were checked, not their current full implementations. For a broader agentic CAD/robotics stack, see the existing [text-to-cad review](text-to-cad.md): its historical assessment emphasizes explicit targets and geometry inspection. That review is not a fresh verification of the alternative's current revision.

## Self-Hosting Notes

There is no server to self-host. For an authorized evaluation, first establish license fit, review the skill/helpers, choose an isolated Python 3.12 environment, resolve and lock direct/transitive dependencies, and validate an offscreen renderer independently. Run noncritical test geometry with strict and bed checks, inspect STEP/STL/3MF in an independent CAD viewer/slicer, measure critical dimensions and print small fit coupons before a full part. Do not treat a green JSON result or attractive PNG as engineering signoff.

## Verification and Limits

Anonymous GitHub metadata, source clone, release/tag queries and check-run metadata were accessible. Canonical URL deduplication found no earlier review of this source; the related text-to-cad review is a different repository. Static inspection covered root helpers, skill/design prose, four example scripts at varying depth and all five test modules plus fixtures. Evidence is pinned below. Artifact markup, citations, template integrity and task-only changes were checked separately from source functionality.

No dependencies were installed; no source commands/tests were executed; no accounts, model calls, CAD application probes, hardware actions or model downloads were used. Actual installation, native rendering, model correctness, slicer behavior, print outcomes, provider privacy and runtime security remain unverified.

## Evidence

All S citations refer to the exact reviewed commit, not moving main.

[S1]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/SKILL.md
[S2]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/run_cadquery_model.py#L61-L289
[S3]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/mesh_io.py#L13-L128
[S4]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/gridfinity.py#L321-L467
[S5]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/mating.py#L23-L54
[S6]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/outline_from_scan.py#L28-L119
[S7]: https://github.com/flowful-ai/cad-skill/tree/ebc80490a67b566b30c4a22407acd9f569650958/examples
[S8]: https://github.com/flowful-ai/cad-skill/tree/ebc80490a67b566b30c4a22407acd9f569650958/tests
[S9]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/requirements.txt
[S10]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/preview.py
[S11]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/design-review.md#L115-L210
[S12]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/stl_to_3mf.py#L1-L36
[S13]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/.gitignore
[S14]: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/LICENSE
[M1]: https://api.github.com/repos/flowful-ai/cad-skill
[M2]: https://api.github.com/repos/flowful-ai/cad-skill/releases
[M3]: https://api.github.com/repos/flowful-ai/cad-skill/commits/ebc80490a67b566b30c4a22407acd9f569650958/check-runs
[M4]: https://github.com/flowful-ai/cad-skill/commit/ebc80490a67b566b30c4a22407acd9f569650958

---

**Attribution:** flowful-ai/cad-skill, Nicolas Chourrout / Flowful.ai; PolyForm Noncommercial License 1.0.0. Independent review, not an endorsement or engineering certification.
