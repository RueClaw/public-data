# Pixelogy (jameshyojaelee/Pixelogy)

**Repo:** [jameshyojaelee/Pixelogy](https://github.com/jameshyojaelee/Pixelogy)\
**License:** [MIT](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/LICENSE). Preserve copyright and permission notices in copies or substantial portions. Check [third-party notices](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/NOTICE) and separate terms for external converters, models and data.\
**Reviewed:** 2026-12-30 UTC\
**Revision:** [cd488d87960969f5936b4e3d752cc1f99cf28123](https://github.com/jameshyojaelee/Pixelogy/commit/cd488d87960969f5936b4e3d752cc1f99cf28123), main, committed 2026-12-30. Sampled root manifests, Rust CLI, codecs and engine, web and assistant paths, recipe schema, translators, benchmark reports, tests and CI.\
**Verification:** Static review and arithmetic on published summaries. No upstream build, tests, model inference, file decoding, cloud calls or independent scoring. Not a validation of the advertised 35+ assays.\
**Stack:** Rust, Tauri, WebAssembly, React, TypeScript and Node.\
**What it is:** A research image workbench with a desktop interface, browser tools and headless batch analysis. Not for clinical diagnosis.

## Verdict

⚠️ **Interesting for a local research pilot. Keep the label maps, not just the spreadsheet.** Pixelogy reports enough detail to see where a strong count correlation hides an undercount. Its export warnings are equally useful: they tell you which parts of an analysis to compare before switching tools.

[Interactive field guide (HTML source; download to open offline)](pixelogy.html)

## What it is

Pixelogy connects image inspection, measurements, figure checks and script export. Its [README](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/README.md) describes desktop builds for macOS, Windows and Linux, browser use, and Slurm jobs. The attraction for a team moving between interactive and batch work is the ability to take regions and recipes along.

Those are different kinds of portability. Fiji ROI files and QuPath GeoJSON can carry regions; neither proves that another engine will produce the same segmentation. Even a perfect match between two foreground masks can hide two touching objects becoming one.

## Stack

| Layer | Evidence and role |
|---|---|
| Native | [Rust workspace](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/Cargo.toml) separates codecs, engine, export, WASM and CLI. The [desktop shell](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/NOTICE) uses Tauri. |
| Browser | [React 19 and Vite](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/apps/web/package.json) with WebAssembly. |
| Automation | [Node 20+ CLI](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/cli/package.json) and [MCP server](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/README.md#L70-L89) are distinct from the native pixelogy-hpc batch executable. |

## Key features

### A strong trend with a measurable shortfall

The [0.2.4 results](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/docs/benchmarks/PUBLIC_VERIFICATION_VERDICT.json#L87-L119) and [method report](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/docs/PUBLIC_DATASET_VERIFICATION.md#L70-L102) give two denominators for BBBC039v1. The [count routine](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/scripts/verify_public_datasets.py#L637-L674) requires a successful result and positive reference count. Three blank fields drop out of the count comparison.

| Published measure | What it answers |
|---|---|
| Pearson r = 0.9491 over 197 nonblank fields | Do counts rise together? This is not 94.91% accuracy. |
| 21,436 predicted vs 23,617 reference; mean absolute error 11.13 per field | Subtraction gives 2,181 fewer overall, or 9.23% below the reference total and a mean signed error of −11.07 per field. Net error cannot distinguish misses from extras. |
| 200 mask fields; mean binary Dice 0.9330; mean instance F1 at IoU 0.5 of 0.8823 | Foreground overlap ignores internal boundaries. The separate instance score uses one-to-one matching based on intersection over union. |

The authors attribute some undercount to merged neighbors. They also disclose that examining this dataset informed an outlier fix for threshold estimation. Treat the result as development evidence rather than a blind test. The summary supports the arithmetic above, not independent reconstruction of the correlation or matches.

### Reader coverage varies by format

The [format list](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/README.md#L60-L64) reports 21 instrument files from 13 Zenodo records across CZI, ND2 and LIF. The [Issue 7 regressions](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-codecs/tests/issue7_real_formats.rs) construct examples of observed layouts, including channel and scale checks. Those fixtures are not another 21 independent captures.

The README lists QPTIFF, MRXS and others as synthetic-only. It also puts OIR there, but the [verification report](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/docs/PUBLIC_DATASET_VERIFICATION.md#L3) documents a real tiled Olympus OIR requiring an external bridge. That is real-file evidence of a limit, not native support for that layout. Compare dimensions, plane ordering, scale and sample values with a trusted reader before migrating an archive.

### An integrity flag needs a human

[Panel similarity checks](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-engine/src/integrity.rs#L6-L10) and splice screening are leads for reviewing originals. Repeated design elements or legitimate boundaries can look suspicious. The [reported trial](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/docs/PUBLIC_DATASET_VERIFICATION.md#L28) found no flags on 120 unmodified images but missed a heavily compressed splice case. Neither a clean screen nor a match establishes intent or misconduct.

## Architecture

**Pixels to measurements.** The [CLI conversion](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-cli/src/quantify.rs#L395-L417) retains single-sample values as floating point but combines RGB samples into weighted gray. The [segment branch](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-cli/src/quantify.rs#L779-L831) passes that plane to [watershed](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-engine/src/microscopy.rs#L2773-L2816), counts labels and computes area from nonzero pixels times the square of a scalar pitch. Without calibration it refuses physical area. Verify that square pixels are appropriate. A display lookup table is not a detector measurement; neither normalized values nor an RGB composite substitute for original channel intensities. The [Python export](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/transpiler.ts#L433-L448) should be read alongside its [separate raw and working arrays](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/transpiler.ts#L160-L168).

**Recipe to replay.** The [v1 schema](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-data/src/schemas/recipe.ts#L222-L240) records engine version, steps and determinism settings, with an optional input contract. The [HPC reader](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-cli/src/quantify.rs#L115-L207) checks a subset of operations and maps parameters into options. Acceptance is not evidence of arbitrary graph replay. Both [Python](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/transpiler.ts#L433-L448) and [ImageJ](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/transpiler.ts#L958-L969) mark watershed approximate; [some model steps](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/transpiler.ts#L1065-L1080) require manual work. Save input identity, plane, scale, versions, parameters, model identity if applicable, and the resulting labels. Compare overlaps as well as totals after translation.

**Local computation versus disclosure.** The [web request path](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/apps/web/src/lib/ai.ts#L398-L405) rejects PNGs in Metrics only mode; the [MCP preview tool](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/mcp-server/src/tools.ts#L592-L610) also documents a preview block. The [context filter and prompt summary](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/packages/pixelogy-core/src/ai/client.ts#L1874-L1950) scrub selected metadata but can still include dimensions, pixel size, region information and results. Those can be sensitive or linkable. Authorizing results is separate from allowing previews. For restricted work, leave external assistants disconnected rather than treating metrics-only as anonymization. This is a source reading, not a traffic audit.

## Comparison

| If the deciding factor is… | Start with | Tradeoff |
|---|---|---|
| One workbench spanning interactive review and batch summaries | Pixelogy | Check each recipe and format against a reference. |
| Established ImageJ macros or plugins | [Fiji](https://imagej.net/software/fiji/) | Keep the original implementation instead of translating. |
| Whole-slide annotation projects | [QuPath](https://qupath.github.io/) | Region exchange alone does not transfer an entire project. |
| Custom multidimensional Python views | [napari](https://napari.org/stable/) | Compose the analysis in Python rather than accepting a preset. |

## Self-hosting notes

The README's 27.3 MiB macOS app figure is not a memory budget. The [v0.2.4 release](https://github.com/jameshyojaelee/Pixelogy/releases/tag/v0.2.4) lists a 30,972,257-byte universal DMG, a different packaging measure. A hypothetical 50,000 × 50,000 single-channel 16-bit plane alone needs 5 GB uncompressed. The [path-based pyramid reader](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-codecs/src/pyramid.rs#L724-L763) can decode intersecting tiles; that does not bound memory for all downstream arrays. The [SVS safeguard](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/crates/pixelogy-cli/src/quantify.rs#L545-L574) rejects certain overview analyses above 2× fallback downsampling. Confirm resolution and account for objects crossing tile edges.

The [ONNX guide](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/docs/BYO_ONNX_EXPORT_GUIDE.md#L3-L31) calls for separate weights and distinguishes native CPU support from browser-only Tier B execution. Do not assume desktop GPU parity. The [CI configuration](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/.github/workflows/ci.yml) schedules Rust tests, browser WASM tests, type checks and Vitest; this is not a verified green run. The [public metadata](https://api.github.com/repos/jameshyojaelee/Pixelogy) showed a December 30 push, 24 stars, six forks and one open issue/PR entry. These are activity signals only.

**Attribution:** J. H. Lee and Pixelogy Contributors, [jameshyojaelee/Pixelogy](https://github.com/jameshyojaelee/Pixelogy/blob/cd488d87960969f5936b4e3d752cc1f99cf28123/README.md), MIT.
