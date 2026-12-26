# Jaywalk (nuwandavek/jaywalk)

**Repo:** https://github.com/nuwandavek/jaywalk<br>
**License:** [MIT](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/LICENSE) for original code; separate city and asset rights.<br>
**Reviewed:** 2026-12-26 UTC<br>
**Revision:** [0a780e2120b574b2888c014c384b4b667bfb6449](https://github.com/nuwandavek/jaywalk/commit/0a780e2120b574b2888c014c384b4b667bfb6449), main, 2026-12-25.<br>
**Verification:** Static review of the public tree and selected pinned text: manifests, docs, city adapters and notices, NYC crossing scene, shared JS, Python runtime and four test scripts. No install, upstream execution, tests, GPU measurements or media inspection.<br>
**Stack:** Python 3.10+, NumPy, Pillow, PyYAML, websockets, JavaScript, three.js, Chrome/Vulkan and optional FFmpeg recording.<br>
**What it is:** A browser driving game and a Python-controlled simulator for comparing how agents react to scripted street events.

## Verdict

⚠️ **Interesting for controlled agent regressions, not a safety benchmark or a ready-to-redistribute simulator.** The useful experiment is to hold a crossing fixed and change only when the brake command takes effect. Jaywalk lets you do that without tying simulation time to inference speed. But a passing drive can include pedestrian contact, and the rights to both bundled games remain unresolved.

## What it is

The [NYC crossing](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/cities/nyc/scenes/person_crosses.yaml) starts at 6 m/s on West 12th Street. A person 50 m ahead steps from the right at 1.6 m/s when the car comes within 24 m. That gives a developer a concrete regression question: did a new planner start braking later under the same inputs?

The [bench guide](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/BENCH.md#traffic) also describes ordinary traffic and city differences. San Francisco lacks moving cyclists and streetcars, treats parked cars as fixed obstacles and lacks bus-lane metadata. Averages across these worlds do not estimate exposure to real hazards. Report per-scene outcomes, held-out seeds, misses and near misses separately. The [Jetpack City review](jetpack-city.md) covers another browser street game, not evidence of common code: Jaywalk credits Bike NYC and Ride Around SF.

## Architecture and key features

| Layer | Mechanism | Consequence |
|---|---|---|
| [CLI](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/pyproject.toml) and [runner](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/run.py#L134-L211) | Expand scene × seed jobs; default four workers, one agent instance per worker. | Setup is amortized; reset must clear episode state. |
| [World](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/world.py) and [Seat](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/agents.py#L74-L131) | World rate divides 120 Hz; agent rate divides world rate. Seat queues answers by rounded latency in ticks. | Measure wall-clock cost separately from simulated delay. |
| [Browser bridge](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/engine.py#L78-L162) | WebSocket commands and metadata, packed frames read from a browser profile file or a simpler inline image path. | Profile layout and renderer are part of the experiment. |
| [Bench](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L364-L383) and [judge](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/score.py) | Fine motion and event collection inside a tick; termination and summary after it. | Inspect substeps and events, not just final pose. |

### Which image caused this command?

At the default 20 Hz the agent sees state at time zero, chooses a control and the world advances six 1/120 s steps. The [runner](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/run.py#L105-L127) records the resulting image and state at 50 ms with the applied control. Training on that image as the cause of the command leaks the future. Save the initial observation, decision time and application time separately. At 10 Hz with 50 ms configured delay, the first answer applies at 50 ms even though the next decision is at 100 ms. Repeating the last direct control is different from following a returned path, which is adjusted each tick.

The [camera pass](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L27-L59) draws views for one simulated instant. [Depth packing](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L128-L153) rounds to centimetres; [Python](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/road.py#L10-L30) exposes metres with infinity for missing or out-of-range values beyond 655 m. Do not treat a depth video as the numeric array. The [README](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/README.md#under-the-hood) describes WebGL 2 fallback, but the [bench setup](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L447-L458) requires WebGPU for depth and multiple cameras. No model of real sensor noise, lidar or radar is claimed.

Publish the [subscriptions](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/agents.py#L12-L26) with every score. The [rules baseline](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/agents.py#L190-L202) gets exact light and object data, not just visible pixels. Depth, nearby objects within 80 m, pose and lanes are privileged streams. Even route and speed are idealized. Compare perception policies on matched inputs and keep an oracle track separate.

### Repeatability has a boundary

[NYC](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/cities/nyc/city.js#L119) and [SF](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/cities/sf/city.js#L290) pass a seed to traffic. The [authors report](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/BENCH.md#speed) identical logs but small image differences averaging below one level in 255. A pixel-sensitive policy can diverge even if fixed controls replay perfectly. Pin assets, browser, driver, renderer, policy RNG and tick rates. Repeat one control tape with one and then multiple workers; compare event times and poses before comparing images. Worker assignment can change what a stateful agent saw previously. Interactive play uses a different clock.

### What a pass misses

[Progress](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L367-L379) uses the furthest route position, not necessarily the final position. The judge caps progress against route length less 0.5 m (minimum denominator 1 m), discounts the off-road share of distance, then multiplies by 100 and by event factors: red light 0.7, vehicle 0.6, object 0.65, person or cyclist 0.5. Crash takes priority over goal; lost, stuck and timeout are other endings. Peak braking, lateral acceleration and jerk are reported at judge cadence, not priced into the score.

**Counterexample:** [pre-contact longitudinal speed](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/physics.js#L176) and [impact](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/bench.js#L381-L384) are separate. The [judge](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/score.py#L15-L47) counts collision fault only above 0.5 m/s absolute ego speed. Assume a pedestrian contact on the goal tick with full on-road progress and no other events. At 0.50 the result is 100 and pass; at 0.51 it is 50 and crash. These are calculated cases, not measured runs. Even off-road distance can lower points without revoking a fault-free goal. Track all contacts, minimum clearance and comfort separately.

## Evidence and maturity

- [Physics parameters](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/shared/physics.js#L14-L28) were tuned to track behavior. [Physics tests](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/tests/physics.py) set ±7% tolerances for selected acceleration, stopping and cornering targets across four vehicle classes, including a police-car proxy for the cab. They also check relationships such as stopping-distance ratios on a flat road. Useful calibration checks, not independent validation of tire behavior on hills, crash injury or pedestrian response. Original measurements were not independently checked.
- [Agent tests](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/tests/agents.py) use a fake world; [lights](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/tests/lights.py) watches signal timing. [Depth tests](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/tests/depth.py) compare final pose and object coordinates after 40 ticks with depth on/off and check broad depth plausibility, not every pixel or long-run determinism. No GitHub Actions workflows in the inspected tree; no independent passing run established.
- [Repository](https://github.com/nuwandavek/jaywalk) snapshot: 1 star, 0 forks, 0 open issues/PRs, last push December 25, 2026. Package version 0.1.0; no [releases](https://github.com/nuwandavek/jaywalk/releases) or tags observed. These counts say little about reliability.

## Self-hosting notes

1. **Provision deliberately.** The [setup check](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/doctor.py) can offer a missing Chromium shell download in a terminal (blank accepts), invoke Playwright through uv and launch a local graphics probe. Review the lockfile, pin browser/tool provenance separately and record which [browser selection](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/engine.py#L30-L44) actually won.
2. **Run only trusted code in isolation.** [Agent loading](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/agents.py#L245-L265) imports Python, including during runner preflight. Subscription checks are not a sandbox. [Chrome](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/engine.py#L45-L106) launches without its sandbox. Use a disposable, unprivileged environment without credentials or unrelated workloads. Keep the city service and loopback engine IPC private; the latter has no explicit peer authentication or message size cap in the inspected call. [Play](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/play.py#L73-L115) and [live viewing](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/live.py#L23-L91) can also use a Tailscale address. Viewer origin checks are not user authentication. Restrict network access and check for lingering city servers.
3. **Budget failures and storage.** [Reported DGX Spark runs](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/BENCH.md#memory) of up to a minute peaked at 9 GB main and 7.3 GB graphics memory for four drives. At 1928×1208 the reported single-camera rate is roughly 50 steps/s for one instance; six surround instances did not beat one in aggregate. Start with one worker. [Engine waits and cleanup](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/jaywalk/engine.py#L100-L177) and a second episode attempt on exceptions do not bound arbitrary agent runtime. Set an external deadline, memory and disk quotas, preserve failed attempts separately and expire results. Disabling video still leaves location, motion and object logs.

## Comparison

| Choose | When | Check first |
|---|---|---|
| Jaywalk | A short Python loop with scripted street actors and explicit decision delay | Compare raw events and timestamps on one pinned stack. |
| [CARLA synchronous mode](https://carla.readthedocs.io/en/latest/adv_synchrony_timestep/) | You want explicit client/server synchronization and configurable physics substeps | Coordinate one ticking client and account for GPU sensor delivery lag. Scores are not interchangeable. |

## Reuse

[NYC](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/cities/nyc/LICENSE.md) and [SF](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/cities/sf/LICENSE.md) notices say no license was found for either underlying game, including the modified bundles. Obtain permission or substitute cleared assets before sharing. The [inventory](https://github.com/nuwandavek/jaywalk/blob/0a780e2120b574b2888c014c384b4b667bfb6449/ASSETS.md) separately flags bike-station reuse, captured media, marks and font notices. Track ODbL map obligations, CC BY model credits and individual audio terms separately. No blanket redistribution clearance follows from the root license.

**Attribution:** nuwandavek/jaywalk, MIT for original code; retain copyright and permission notices. City games credited to Anmol Tukrel and Asadbek Noyibjonov.
