# Omari (yamz8/omari)

**Repo:** [yamz8/omari](https://github.com/yamz8/omari) · [Interactive geometry guide](omari.html)\
**License:** [MIT](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/LICENSE); retain copyright and permission notices, including the Omarchy template credit.\
**Reviewed:** 2026-12-30 UTC · [v0.6.2](https://github.com/yamz8/omari/releases/tag/v0.6.2), released and last pushed 2026-12-29\
**Revision:** `c1cc37e31491f5555f7d8244cd8c29dcb1d933e8` (master and release tag). Scope: README, license, CMake, selected src/ desktop, import, geometry, measurement, comparison and export paths, tests and workflow.\
**Verification:** Static source review and public CI metadata only. No installation, build, upstream tests, scans, media or clinical validation.\
**Stack:** C++17, Qt 6 Quick/QML, Qt Concurrent, zlib, CMake and external FFmpeg for some DICOM paths.\
**What it is:** A local MRI viewer for Omarchy with linked slice planes, a cutaway 3D view, time curves, measurement tools and two-scan comparison.

## Verdict

⚠️ **Interesting for exploring scans, not for diagnosis.** The most useful feature is measuring the same region against two volumes. The catch: the ruler, the region boundary and the second scan’s placement can each be wrong independently. Check all three before interpreting a difference. The [author explicitly excludes diagnosis](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/README.md#L7).

## What it is and how it works

The [desktop entry point](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/main.cpp) connects a Qt Quick window to a C++ backend; the [CLI](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/cli.cpp) offers inspection, rendering, export and registration without navigating that window. The [build](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/CMakeLists.txt) shares core code with Qt Test. This is a desktop tool, not a multi-user image archive with a server login or browser API.

### From a folder to a grid

- [NIfTI-1](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/nifti.cpp#L171-L244): single-file .nii or .nii.gz, either byte order, supported scalar types. Values use slope and intercept; an invalid scale falls back to identity. Unknown length units default to millimeters. A meter tag paired with an absolute first spacing of at least 0.1 is treated as mislabeled millimeters. Missing spacing can come from the sform axis length. These are conventions and heuristics, not independent calibration.
- [DICOM grouping](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/dicom.cpp#L1218-L1456): opening a folder searches recursively up to 50,000 readable files and defaults to the largest series; opening a file looks beside it. Copies with the same nonempty SOP instance ID and frame number count once, not a pixel-by-pixel comparison. A series can split by image kind, orientation or gaps. [Stack assembly](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/dicom.cpp#L1507-L1654) can retain whole volumes and report omitted frames for a recognized incomplete final volume; other uneven stacks can fail. Check series, parts and time counts, not just the opening slice.
- [Decoding](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/dicom.cpp#L851-L953) applies per-placement scaling. For 8/16-bit monochrome data, plain, RLE and lossless JPEG have internal handling; lossy JPEG, JPEG-LS and JPEG 2000 use FFmpeg. Despite internal lossless decoding, the [executable check](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/dicom.cpp#L1496-L1505) runs for JPEG transfer syntaxes mapped to FFmpeg before inspecting individual images. Keep FFmpeg available. [Documented exclusions](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/README.md#L29-L40) include color, NIfTI-2 and big-endian or deflated DICOM.

### From a grid to a number

[Reorientation](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/volume.cpp#L139-L218) permutes and flips axes rather than interpolating the original into a new orthogonal grid. In an oriented axial view, patient right appears on screen left. Without orientation, file axes alone do not establish laterality. [Comparison placement](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measure.cpp#L173-L204) uses origins and true axis directions, including obliquity, to resample B onto A. Without usable locations it can center the grids and assume parallel axes. A centered overlay is not evidence of correspondence.

[Ellipse area](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measure.cpp#L104-L135) uses π times the two scaled radii, while intensity statistics include sampled centers inside the outline. A small change can alter area continuously but add a whole sample at once. Missing in-plane calibration means pixels and px²; a grown region needs all three spacings for physical volume ([export units](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measurements.cpp#L854-L909)).

[Seed growth](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/grow.cpp#L170-L294) follows local intensity changes after smoothing and looks for a stable threshold. Weak edges can let it spill. Its default search budget is one third of the spatial grid, rounded down, capped at 1,500,000 voxels and floored at one. This is a bounded estimate, not a validated segmentation. Growth starts on the [first volume](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measurements.cpp#L266-L278), not independently in both scans.

**Synthetic example:** four 1 × 1 × 3 mm cells give 12 mm³. Let two adjacent cells through a weak edge and the estimate becomes 18 mm³. Now move only B one column: the estimate stays 18 mm³ but [B’s sampled intensities](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measurements.cpp#L123-L153) can change. Outside B’s coverage even the sample count can shrink. Compare counts alongside means.

### What a successful fit means

The [rigid optimizer](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/register.cpp#L502-L587) seeks higher normalized mutual information using translation and rotation, rejecting solutions near search bounds, with insufficient samples, overlap or shared information, or negligible gain. These checks cannot establish local agreement or undo deformation. [The backend](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/backend.cpp#L346-L396) resamples the second scan, not the first; only the first time point of a second series is compared. Toggle the fit and inspect multiple separated landmarks. The author’s [synthetic accuracy figures](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/README.md#L129-L130) are not a guarantee for a new pair.

## Local operation and persistence

The [500 million voxel guard](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/nifti.cpp#L199-L210) applies to multi-volume NIfTI, not every input or the whole process. At that count floats alone take 2 GB decimal. [The memory check](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/volume.cpp#L260-L264) compares against physical RAM, not available headroom. Decoded series, input buffers, comparison grids and rendering can coexist.

Measurements are edits to [adjacent JSON sidecars](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/sidecar.cpp#L140-L173), not changes to source pixels. NIfTI uses a filename suffix; DICOM uses a series-derived name. The grid records dimensions, spacings and time count, not proof of identical image contents. [Reload](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/measurementsaving.cpp#L43-L89) recomputes measurements; grown regions additionally check voxel count and shape. A replacement on the same grid is still a reason to revisit ordinary marks. Undo/redo is not a permanent history; reopening clears the undo stack.

[Plain and annotated PNGs](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/README.md#L123-L126) are separate outputs. The [export path](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/src/backend.cpp#L558-L600) can derive filenames from the input; annotations add measurements and side labels. Review filenames, visible pixels, overlays, sidecars and metadata before sharing. Scan details can expose identifying information. Neither local operation nor a newly rendered picture guarantees anonymization.

## Maturity and alternatives

The [Qt suite](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/tests/omari_tests.cpp) includes DICOM ordering, oblique resampling, region growth and per-series persistence. The [Arch workflow](https://github.com/yamz8/omari/blob/c1cc37e31491f5555f7d8244cd8c29dcb1d933e8/.github/workflows/test.yml) reads dependencies from a separate moving package recipe. On this exact revision [dependency installation failed](https://github.com/yamz8/omari/actions/runs/52445597301/job/162238944788); build and test were skipped. That is neither a passing run nor evidence of a failed application assertion. The GitHub snapshot showed 13 stars, two forks and zero open issues; none measure accuracy.

Choose Omari for a focused local viewer. Compare [3D Slicer](https://github.com/Slicer/Slicer) for broader image computing or [ITK-SNAP](https://github.com/pyushkevich/itksnap) for dedicated segmentation work. For a first evaluation use a synthetic grid with known spacing, a marked right side and a known translation. Check the units, left/right labels and paired sample counts before relying on a more complex comparison.

**Attribution:** yamz8/omari · z8 and credited Omarchy template authors · MIT.
