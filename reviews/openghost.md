# OpenGhost (xanderchinxyz/OpenGhost)

**Repo:** https://github.com/xanderchinxyz/OpenGhost
**License:** MIT; copyright 2025 Alexander Chin. Preserve copyright and permission notices when redistributing substantial portions; dependencies retain their own terms.
**Reviewed:** 2026-12-11 (UTC)
**Revision:** `5d09dc2dff24ab2a5be5d05766a03d06897dd136`, main; commit dated 2026-02-06. Whole tracked tree inventoried; all three Python programs, README, LICENSE and ignore file read. STL/photo assets inventoried, not mechanically or visually validated.
**Verification:** Static review only. No source execution, dependency installation, camera/display access, hardware build, performance benchmark or live application probing.
**Stack:** Python, py5/Java/Processing rendering, MediaPipe, OpenCV, Picamera2/libcamera, Raspberry Pi OS.
**What it is:** A Raspberry Pi Pepper’s Ghost display build with three generative-art sketches and printable enclosure parts—not an AI-agent framework, hosted service or volumetric hologram engine.

---

## Verdict

⚠️ **Interesting — appealing maker project, not a turnkey appliance.** The implementation genuinely supplies flocking, a Lorenz attractor and local camera-driven interaction, with a compact, understandable design. Missing dependency specifications, a repeated flocking defect and weak camera-thread recovery make it a starting point for a supervised build rather than an unattended installation.

## What It Is

OpenGhost reflects a square display through a 50 mm or 70 mm beam-splitter cube. The README targets a Raspberry Pi 5, optional Camera Module 3 and 3D-printed enclosure. This is the Pepper’s Ghost optical illusion: the physical reflector is the product’s distinguishing feature, while its software is ordinary desktop graphics. Other boards and displays are suggested by the author, not validated compatibility guarantees. [S1]

The tracked implementation consists of three independent scripts, two reference photographs, four STL files, README, LICENSE and .gitignore. There is no application launcher, plugin host, API server, conversation agent, speech pipeline or device-management layer. Microphones and speakers are proposed expansion peripherals, not implemented features. [S1, S2]

## Stack

| Layer | Technology and boundary |
|-------|-------------------------|
| Graphics | py5 with Java-backed P2D for boids and P3D for Lorenz |
| Simulation | Python objects, spatial hash, speed-color lookup; Euler integration for Lorenz |
| Optional vision | Picamera2 capture → OpenCV color conversion → MediaPipe Hands |
| Concurrency | One daemon tracking thread; locked latest finger position and visibility |
| Hardware | Pi 5, square screen, beam-splitter cube, printed enclosure; camera optional |
| Configuration | Constants in source; README installation commands, no manifest/lockfile |
| Storage / auth | In-memory simulation; no application database, login or network listener found |

## Key Features and Claims Versus Implementation

### A real physical-build starting point

The repository supplies enclosure, stand and two lid STL files alongside a hardware list and photographs. It is enough to understand the intended assembly, but this review did not inspect mesh integrity, tolerances, optical coatings, thermal behavior, electrical safety or supplier availability. The bill of materials is not a tested compatibility matrix. [S1, S2]

### Flocking and bounded visual history

Both boid programs instantiate 100 objects, rebuild a grid with cell size equal to the 50-pixel visual range, and search nine neighboring cells. Squared-distance checks and a 256-entry speed-color lookup avoid some repeated work. The Lorenz sketch integrates a fixed step of 0.01 and retains at most 3,000 points after trimming. These are useful small-demo implementation choices, not measured frame-rate claims. [S3, S4, S5]

### Pinch-gated interaction, not general gesture control

The camera variant tracks one hand, compares thumb/index tip distance to 0.1 in normalized image coordinates, applies sensitivity and smoothing, and attracts or repels boids around the cursor. It clamps mapped coordinates and rejects cursors near the display edge. It does not implement identity recognition, calibration profiles, multi-user selection or arbitrary gesture commands. [S4]

## Architecture

Each script defines py5 lifecycle callbacks and invokes run_sketch at module scope; importing it is not a safe, side-effect-free unit-test entry point. Boid simulation and rendering are coupled. The camera variant duplicates much of the non-camera flocking implementation rather than sharing a tested core. [S3, S4, S5]

Camera data flow is capture_array → color conversion → Hands.process → locked position/visibility → draw. Full frames are not queued into the rendering thread: only the latest small state is shared. This is a good latency/backlog pattern, but no timestamp accompanies that state, so a stopped producer is indistinguishable from a stationary hand. [S4]

### Concrete correctness findings

1. **Vertical alignment is missing in both boid implementations.** They accumulate and average both velocity components but apply the alignment correction only to dx, never dy. This makes the nominal two-dimensional alignment asymmetric. It is directly visible in source, not a measured visual failure. [S6]
2. **Updates are order-dependent.** The grid is constructed once, then each boid mutates velocity and position before later boids read it. Neighbor bucket membership reflects the start of the frame while object coordinates can reflect later state. A snapshot/two-phase update would produce more consistent simulation semantics. [S3, S4]
3. **Speed limiting is not a strict final bound.** Boundary steering is added after limit_speed, so the final velocity can exceed SPEED_LIMIT. This is a small simulation-control issue, not a security boundary. [S3, S4]

## Permissions, Isolation, Privacy and Network

The scripts run with the launching OS user’s authority and require access to the graphical session; the camera variant additionally opens the camera during setup. There is no sandbox or privilege separation. The recommended system-site-packages virtual environment aids access to distro camera bindings but is dependency sharing, not a security isolation mechanism. Installation includes privileged system package commands; the application itself does not explicitly invoke sudo or a subprocess. [S1, S3, S4, S5]

Across all three inspected scripts, no application HTTP client/server, socket listener, cloud inference call, credential handling, telemetry, frame-saving or file-writing path was found. No accounts or paid APIs are specified. Camera processing is locally wired in the application code. This is a source-level observation, **not** proof that every dependency/version is network-silent or that the running OS cannot record data. Dependencies were neither installed nor audited. [S3, S4, S5]

There is consequently no application authentication or CORS configuration to evaluate; lack of web auth is not itself a flaw in this local display model. Anyone in view may influence the pinch-controlled sketch, and OS camera permission is the primary access boundary. Use an explicitly consented camera area; avoiding persistent recording does not eliminate privacy concerns. No application secret is required by the reviewed code.

## Resource Budgets and Recovery

- **Compute:** The spatial hash reduces typical neighbor searches, but clustered boids still approach quadratic pair work. Counts are fixed in source, not enforced per-user quotas. Neither boid sketch sets an explicit frame_rate or CPU/GPU cap. Camera capture resolution/frame rate is left to create_video_configuration defaults; inference has no deadline. [S3, S4]
- **Memory:** Boid count and Lorenz history are bounded at their defaults. Lorenz still shifts a Python list with pop(0), rebuilds coordinate tuples and traverses the retained path each frame. Camera frames/model/native/JVM memory have no explicit total budget. No measured RAM, FPS, latency, power or temperature figures are provided here. [S3, S4, S5]
- **Producer failure:** tracking_loop uses try/finally to close MediaPipe but does not catch capture/inference errors, reset finger_visible on failure, supervise/restart the thread, or expire stale coordinates. If a failure occurs after a visible pinch, rendering can continue using stale active input. Model initialization also occurs before that try block. [S7]
- **Shutdown:** dispose sets an event, joins for at most one second, then resets stop_tracking to None and stops/closes the camera. The loop condition treats None as permission to continue. If the join times out, the code loses its thread reference without proving termination and can race camera closure. This is a conditional source-level shutdown hazard; device behavior was not tested. [S7]
- **Persistence:** Simulation state is memory-only and resets on launch; there are no checkpoints, durable job queues, migrations, transactional writes or automatic crash recovery. No service/watchdog/autostart configuration is supplied. For an art sketch that simplicity is reasonable; for an unattended exhibit it requires additional engineering. [S2–S5]

## Setup and Self-Hosting Notes

This is a local hardware build, not a server to self-host. The author’s baseline is Raspberry Pi OS Bookworm/Python 3.11, Java, py5, a configured square display and an optional camera stack. The README calls for NumPy below 2 for camera use, showing an important compatibility constraint, but supplies no requirements file, lockfile or tested version matrix. It also omits explicit installation steps for the imported cv2 and mediapipe modules. A clean machine following only those instructions may therefore lack required imports. [S1, S4]

Before deploying, pin a proven dependency set, document display/camera permissions, correct both alignment sites, add timestamped tracking state and robust thread termination, and test camera removal/failure plus long-running thermal behavior. Prefer the non-camera sketches when interaction is unnecessary. No installation was attempted for this review, and these are recommendations rather than verified fixes.

## Maturity, Licensing and Evidence

Anonymous GitHub metadata on 2026-12-11 reported **664 stars, 47 forks**, last push **2026-02-06T19:51:31Z**, and two open issues (camera identification and an ESP32 port request). Public releases and tags were empty, and the Actions runs API returned total_count 0. The tracked tree has no tests, CI workflows, dependency manifest or packaging configuration. These are bounded observations at the reviewed revision, not proof that the author never tested a physical build; popularity and demo links are not reproducibility evidence. [M1–M4, S2]

The actual LICENSE is MIT, copyright Alexander Chin (2025), allowing modification and redistribution subject to retaining the notice, with an as-is/no-warranty disclaimer. No separate STL license was found in the tracked tree; the root license is the repository’s declared grant, but it should not be read as a hardware safety certification or blanket coverage of third-party dependencies, supplier products or linked media. No source code or STL assets are redistributed in this review. [S8]

## Comparison

These are architectural alternatives, not benchmarked replacements:

| Option | Best fit | Tradeoff against OpenGhost |
|--------|----------|--------------------------|
| [py5](https://py5coding.org/) / [Processing](https://processing.org/) sketches | Similar generative art with direct control of the renderer | OpenGhost adds a concrete enclosure/reflector build and ready-made examples; the frameworks are not complete optical builds |
| [p5.js](https://p5js.org/) in a browser kiosk | Browser-oriented interactive graphics | Different deployment and camera permission model; would require porting sketches and adapting hardware integration |
| Pre-rendered video on a local player | Low-complexity looping display | Loses live flocking/hand interaction, but removes the vision pipeline and its failure modes |

**Recommendation:** Choose OpenGhost for a supervised maker experiment where the physical illusion is the goal. Start with a non-camera sketch and treat the gesture variant as a prototype. Do not choose it expecting an AI companion, general automation platform or reliable unattended kiosk.

## Verification and Limitations

All three tracked Python files and setup/license text were read; the complete tracked inventory and anonymous repository/release/tag/issue/Actions metadata were inspected. No project tests were present or run. No scripts were imported, compiled or executed; no packages, accounts, devices or paid services were used. Static reasoning identifies the code paths above but does not establish real-world optics, tracking accuracy, shutdown timing, compatibility, performance or dependency security. Review-artifact validation is separate from testing OpenGhost.

## Evidence

All S-links are pinned to reviewed commit 5d09dc2dff24ab2a5be5d05766a03d06897dd136; metadata links are mutable observations retrieved 2026-12-11 UTC.

- **S1:** [README: physical identity, bill of materials and setup](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/README.md#L1-L48).
- **S2:** [Complete tracked tree](https://github.com/xanderchinxyz/OpenGhost/tree/5d09dc2dff24ab2a5be5d05766a03d06897dd136).
- **S3:** [Non-camera boids implementation](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids.py).
- **S4:** [Camera boids implementation](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids_finger_tracking.py).
- **S5:** [Lorenz integration and bounded history](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/lorenz_attractor.py#L13-L79).
- **S6:** [Missing vertical alignment, boids](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids.py#L162-L165) and [camera variant](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids_finger_tracking.py#L178-L181).
- **S7:** [Tracking lifecycle](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids_finger_tracking.py#L215-L281) and [shutdown](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/boids_finger_tracking.py#L312-L324).
- **S8:** [MIT license](https://github.com/xanderchinxyz/OpenGhost/blob/5d09dc2dff24ab2a5be5d05766a03d06897dd136/LICENSE).
- **M1:** [Repository metadata](https://api.github.com/repos/xanderchinxyz/OpenGhost).
- **M2:** [Releases](https://api.github.com/repos/xanderchinxyz/OpenGhost/releases) and [tags](https://api.github.com/repos/xanderchinxyz/OpenGhost/tags).
- **M3:** [Open issues](https://github.com/xanderchinxyz/OpenGhost/issues).
- **M4:** [Actions run metadata](https://api.github.com/repos/xanderchinxyz/OpenGhost/actions/runs).

---

**Attribution:** [xanderchinxyz/OpenGhost](https://github.com/xanderchinxyz/OpenGhost), Alexander Chin; MIT. Independent static review.
