# ODMdata (OpenDroneMap/ODMdata)

**Repo:** https://github.com/OpenDroneMap/ODMdata
**License:** No license specified for this catalogue; linked datasets have separate, nonuniform terms. Public availability is not blanket permission to redistribute imagery.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** 6813fd5e961341468f5cdd76fb2409ea3bb88b93 (master); complete repository tree and README. Latest commit: 2026-08-12, “Add Bürgewald subset” merge.
**Verification:** Static review only. Anonymous repository/API access, Git tree and README inspection, bounded text-only sampling of two linked dataset READMEs/licenses. No imagery downloads, photogrammetry runs, installations, accounts or paid services; no source tests run.
**Stack:** Markdown catalogue; external GitHub repositories, DroneDB Hub and cloud-share links. No processing runtime in this repository.
**What it is:** An OpenDroneMap-maintained discovery index of example photogrammetry datasets, not the ODM reconstruction engine and not a bundled, uniformly licensed benchmark.

---

## Verdict

⚠️ **Interesting — useful sample discovery, not a benchmark you can trust by cloning.** Its 43 catalogue entries make it easy to find small object examples, georeferenced flights, GCP/RTK samples and multispectral collections. Before operational use, independently clear each dataset’s rights, pin its bytes, and define a processing/accuracy protocol; neither a bold “good” label nor a GPS checkbox supplies those guarantees. [1]

## What It Is

The README explicitly points to **OpenDroneMap/ODM** as the separate processing project. At the reviewed commit the entire tracked tree is one 10,837-byte README: there are no images, executable entry points, dependency manifests, CI workflows, tests, downloader or dataset lockfile. Cloning ODMdata therefore acquires a catalogue, not the datasets or software needed to reconstruct them. [1][2]

The intended users are learners, developers testing photogrammetry workflows, and evaluators looking for particular acquisition conditions. Links lead to OpenDroneMap-owned and third-party repositories, DroneDB mirrors and cloud shares. These are distinct custody and availability boundaries; OpenDroneMap’s authorship of the index does not establish ownership of every photograph. [1]

## Stack

| Layer | Technology / role |
|---|---|
| Catalogue | Single Markdown table in Git |
| Discovery metadata | Image count, reported MB, DroneDB link, EXIF coordinates, GCP and RTK flags, free-text notes |
| Data custody | Separate GitHub repositories, DroneDB Hub, Google Drive and OneDrive |
| Processing | External ODM or another compatible photogrammetry engine; not included |
| Validation / auth | No catalogue validation code or authentication implementation in this tree |

## Key Features and Coverage

### Small-to-large examples, not homogeneous samples

There are **43 table entries**, counted statically, not 43 independently verified unique acquisitions. Banana is listed as 16 images / 14 MB and explicitly lacks map placement; Conch is another object-model example. At the other extreme, Ziegeleipark is listed as 7,169 images / 28,434 MB. Bürgewald is expressed as **735 × 6 bands / 33,060 MB**, with a **24 × 6-band / 1,099 MB** subset: band exposures must not be casually compared to single-image counts. All sizes/counts here are catalogue claims, not measured downloads or resource benchmarks. [1]

### Geospatial and sensor selection

The flags help select coordinate-bearing photographs, GCP examples and RTK acquisitions. Helenenschacht combines all three; its separate README describes 176 JPEGs, a nadir Autel Evo II Pro RTK survey, manually collected GCPs and OBS/MRK files. Its estimated 1–2 cm GCP accuracy is a provider statement, **not a verified reconstruction error**. The catalogue also includes NIR/multispectral entries and a pair intended for overlap/sidelap testing. [1][5]

### Useful curation, weak quality contracts

Bold names mean the maintainers report “known success,” without an engine version, command, hardware budget, expected outputs or acceptance tolerances. Coverage spans useful scenarios, but there is no stated sampling methodology, balanced geography/sensor distribution, train/test split, independent checkpoint protocol or systematic failure corpus. This is an example collection, not evidence of general photogrammetric accuracy. [1][2]

## Architecture and Reproducibility

The design is an inexpensive human-maintained link directory. Git pins the **index**, while many dataset links point to moving master/main branches or mutable cloud folders. The index SHA does not freeze those datasets, their licenses or their mirrors. There are no checksums or machine-readable manifests in this repository. [1][2]

A concrete curation defect is visible without downloading anything: the **sheffield_park_3** row links its DroneDB cell to **sheffield-park-2**, the same target as the preceding row. That proves a table-link mismatch, not that the underlying third dataset is corrupt or unavailable. [1, lines 42–43]

For reproducible evaluation, create a separate rights-cleared manifest containing dataset commit/version, retrieved file hashes, acquisition provenance and license evidence. Pin the engine/container digest, processing options, camera/calibration metadata, coordinate reference system and vertical datum; record hardware, runtime, peak memory and output checksums. Separate GCPs used in adjustment from independent checkpoints and report their errors. These are recommended additions, **not features ODMdata currently implements**.

## Provenance and Licensing

The catalogue has no LICENSE file and no per-row license column. GitHub’s null license metadata is consistent with the inspected one-file tree, but neither proves that every linked dataset is unlicensed. An open issue, **#16, “No Licensing Information,”** independently records the longstanding concern; its broad historical claim should not be treated as a current audit of all datasets. [2][3][6]

Two bounded, text-only spot checks show why licensing must be dataset-specific:

| Sample | Pinned revision | Observed terms and limits |
|---|---|---|
| pierotofy/dataset_banana | 2778294e4a73aec8f37747e0d2edfc4cb38b23a6 | LICENSE contains MIT terms, copyright Piero Toffanin (2019); preserve applicable notices. Software-worded terms are not a substitute for checking image ownership and scope. [4] |
| OpenDroneMap/odm_data_helenenschacht | eece33e9ece2ff358a7bdc02e1db6f67925e00c4 | LICENSE contains GPL version 3 text; do not assume permissive or uniform reuse, or infer a later-version grant merely from this file. Confirm scope and distribution obligations for intended data/derived-product use. [5] |

These are repository-level observations, not legal clearance of each asset. The ODM engine’s license does **not** automatically license the catalogue, third-party photos, survey files or output products. For unlicensed or ambiguous material, obtain permission or choose a clearly licensed alternative before redistribution. No source dataset material was copied into this review.

## Privacy and Security

There is no service here to audit for CORS, authentication or credential storage. Relevant risks arise at acquisition and processing boundaries: third-party destinations, untrusted archives and image parsers, potentially large downloads, and geospatially revealing data. EXIF-coordinate and RTK/GCP flags advertise location-bearing inputs; aerial imagery can also reveal property, people or sensitive sites. No media was inspected, so the presence or absence of identifiable people, plates or private details remains unknown. [1][5]

Public hosting does not establish subject consent, survey authorization, or permission to upload the same imagery to another processor. Review provenance and intended disclosure, minimize retained metadata where compatible with the task, and use isolated, bounded local processing when sensitive. Stripping EXIF may harm reconstruction and does not remove visual location clues. Treat downloads as untrusted data, cap archive expansion/storage and inspect links before acquisition; this review did not test cloud shares, mirrors, redirects or archive integrity.

## Maturity and Maintenance

The latest reviewed commit is dated **2026-08-12**. Anonymous GitHub metadata retrieved on **2026-12-09** reported **223 stars, 73 forks and 7 open issues**; the releases endpoint returned an empty list. These are time-sensitive metadata, not quality evidence. The issue list includes licensing (#16), multispectral schema (#21), larger datasets (#22) and synthetic test data (#8), useful signs of unresolved catalogue needs rather than verified current defects in every dataset. [3][6][7]

With only a README, the absence of CI is unsurprising, but link integrity, schema consistency, license coverage and regression success are not automatically enforced. No successful processing, numeric accuracy, availability of all 43 entries, or compatibility with a current ODM release was demonstrated.

## Comparison

| Option | Best fit | Tradeoff |
|---|---|---|
| ODMdata | Quickly discover diverse community examples | Unpinned external data and incomplete rights/benchmark metadata |
| Linked DroneDB Hub collection | Browse the listed subset through a data-oriented interface | Separate host and availability boundary; not all rows have mirrors, and interface behavior was not tested |
| Individual dataset repository | Inspect a selected dataset’s own documentation, history and terms | More manual selection; still requires asset-level provenance checks |
| A purpose-built, rights-cleared evaluation corpus | Repeatable regression or accuracy acceptance | Requires manifest maintenance, ground truth and documented protocols |

The latter is a workflow alternative, not a claim that another named dataset was comprehensively evaluated. ODM is the consumer/engine, **not a competing dataset catalogue**.

## Operational Notes

Nothing in ODMdata needs deployment. Use it as a shortlist: start with a small, documented and rights-cleared example; choose georeferencing/GCP/RTK or spectral properties to match the question; verify storage and compute budgets independently. A 14 MB object set cannot validate aerial map accuracy, while a 33,060 MB multispectral listing is not a RAM estimate. Do not bulk-clone every link or treat the README’s success flags as an automated regression suite.

**Adopt:** discovery and teaching, with explicit selection and licensing gates. **Do not adopt unchanged:** production QA, accuracy certification, a redistribution bundle, or an automatically trusted ingest feed.

## Evidence and Verification

All retrievals were anonymous and text/metadata-only on 2026-12-09 UTC. Canonical identity was normalized from the submitted .git URL; no matching prior review was found in the public library README, review corpus or research repository index. Inspection covered the complete pinned ODMdata tree and README, metadata/releases/open issues, and the two pinned README/LICENSE samples above. No source execution, image decoding, processing, installs, external uploads or large media downloads occurred. HTML/template and index checks concern the review artifacts, not source functionality.

1. [Pinned catalogue README](https://github.com/OpenDroneMap/ODMdata/blob/6813fd5e961341468f5cdd76fb2409ea3bb88b93/README.md) — identity and “known success” definition (lines 4–5), schema (8), all 43 entries (10–52), mirror mismatch (42–43).
2. [Pinned repository tree](https://github.com/OpenDroneMap/ODMdata/tree/6813fd5e961341468f5cdd76fb2409ea3bb88b93) and [commit](https://github.com/OpenDroneMap/ODMdata/commit/6813fd5e961341468f5cdd76fb2409ea3bb88b93) — one README, no code/license/CI, revision date.
3. [Public repository metadata](https://api.github.com/repos/OpenDroneMap/ODMdata) — snapshot metrics, public status and last push.
4. Banana [LICENSE](https://github.com/pierotofy/dataset_banana/blob/2778294e4a73aec8f37747e0d2edfc4cb38b23a6/LICENSE) and [README](https://github.com/pierotofy/dataset_banana/blob/2778294e4a73aec8f37747e0d2edfc4cb38b23a6/README.md).
5. Helenenschacht [LICENSE](https://github.com/OpenDroneMap/odm_data_helenenschacht/blob/eece33e9ece2ff358a7bdc02e1db6f67925e00c4/LICENSE) and [README](https://github.com/OpenDroneMap/odm_data_helenenschacht/blob/eece33e9ece2ff358a7bdc02e1db6f67925e00c4/README.md).
6. [Licensing issue #16](https://github.com/OpenDroneMap/ODMdata/issues/16) and [open issue metadata](https://api.github.com/repos/OpenDroneMap/ODMdata/issues?state=open&per_page=15) — community reports, not independent dataset validation.
7. [Releases endpoint](https://api.github.com/repos/OpenDroneMap/ODMdata/releases?per_page=5) — no releases returned at review time.

---

**Attribution:** OpenDroneMap/ODMdata and its dataset contributors. Catalogue license unspecified; sampled datasets have separate terms. This review is independent analysis, not a redistribution of the imagery.
