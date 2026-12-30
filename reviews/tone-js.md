# Tone.js (Tonejs/Tone.js)

**Repo:** [Repo](https://github.com/Tonejs/Tone.js) · Yotam Mann and contributors<br>
**License:** MIT — retain the copyright and permission notice in copies or substantial portions. See [License](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/LICENSE.md).<br>
**Reviewed:** 2026-12-30 UTC<br>
**Revision:** [Latest](https://registry.npmjs.org/tone/15.1.22) 15.1.22, `d2d52ffa8803b35debd9f19f2da08ad1c3540de0` (2025-04-27); [Next](https://registry.npmjs.org/tone/15.5.115) 15.5.115, `1c08fdaf778c36cdacca45cbabd145a36750bc72` (dev, 2026-12-29). Scope: entry point, selected core timing, context, loading and instrument modules, metadata and workflows.<br>
**Verification:** Static public text only. No upstream install, execution, tests, examples, media or device measurements. The [silent guide](tone-js.html) uses illustrative values.<br>
**Stack:** TypeScript, Web Audio, standardized-audio-context and tslib.<br>
**What it is:** A browser audio framework for applications that need multiple components to follow one changing timeline.

## Verdict

✅ **Deploy candidate for a shared browser timeline, not a guarantee of real-time execution.** The strongest feature is the handoff from an irregular JavaScript callback to a precise requested time. Choose it if the application can own scheduling, resource readiness and teardown. For ordinary file playback, start smaller.

## What It Is

Tone.js puts a transport and reusable processing graph above Web Audio. An editor can register work by timeline position rather than maintaining a separate wall-clock timer for every component. The transport converts that position into a timestamp the receiving component can use.

That distinction matters most when the interface and the graph react to the same event. JavaScript may receive advance notice. Treating notice as presentation time can make a perfectly scheduled change look early.

## Stack

| Layer | Evidence | Consequence |
|---|---|---|
| Package | [Package](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/package.json) and [Entry](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/index.ts) | ESM entry, typed wrappers and context accessors; the two runtime dependencies above are separate from build tools. |
| Scheduler | [Clock](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/clock/Clock.ts#L260-L292) → [Transport](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/clock/Transport.ts#L236-L270) → [Event](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/clock/TransportEvent.ts#L88-L97) | Tick traversal, dispatch and fractional timing adjustment are separate steps. |
| Presentation | [Draw](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/util/Draw.ts#L38-L115) | A frame queue, not a precise display clock. |

## Key Features

### One target, three different times

At a hypothetical context time of **0.920 s**, a callback carries **1.000 s**. Acting immediately is 80 ms early. Replacing that argument with a fresh Tone.now() at the default lookahead instead requests **1.020 s**, 20 ms late. Pass the supplied time through. These are illustrative context seconds, not wall-clock readings or measured speaker latency.

[Context](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/context/Context.ts#L458-L477) distinguishes immediate() from now(). The latter adds lookahead. [Defaults](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/context/Context.ts#L138-L154) give 100 ms ahead and a 50 ms update interval; the [Interval](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/context/Context.ts#L421-L427) setter normally derives half the horizon, with 10 ms at zero. Clock scans from its prior boundary to now(), so lead time varies. A stall until 1.030 s consumes all remaining margin. No timestamp can restore elapsed time. Decide which obsolete work to skip.

For a visual indicator, schedule against the same target with getDraw(). The [Draw](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/util/Draw.ts#L38-L115) loop checks raw context time on animation frames, allowing 8 ms anticipation and expiring events more than 250 ms old by default. A delayed frame can miss an update altogether. Restore the view from authoritative state rather than counting callbacks.

### Two gates before use

Follow the [Guide](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/README.md#starting-audio): initiate Tone.start() directly during a user action, before awaiting unrelated work. Await its result and check the context is running. [Global](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/Global.ts#L30-L76) resumes the context; it does not establish that required resources exist. [Entry](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/index.ts) delegates loaded() to the shared [Buffer](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/context/ToneAudioBuffer.ts#L367-L420) download list. That list can drain before a later request starts. Track success and failure of each required load through decoding, and expose retry separately from the resume control.

## Architecture

### Who owns the next callback?

Suppose a panel registers a persistent handler, stops the shared transport on exit, then registers again on return. On revisiting the same position both registrations can run. The [IDs](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/clock/Transport.ts#L334-L456) implementation separates four operations:

- **Stop** controls the clock, not the registry. Avoid stopping another panel’s timeline.
- **Clear** a retained event ID on the original transport. **Cancel** sweeps a range from a transport position (default zero), potentially removing other owners’ events. Keep repeat IDs rather than assuming a cutoff removes every earlier series.
- **Release** currently active PolySynth voices to begin their release phase. Removing a callback cannot retract work already submitted to the graph or a separate Draw queue. Guard stale UI callbacks with a view generation.
- **Dispose** owned instruments when finished. [Cleanup](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/instrument/PolySynth.ts#L460-L477) also tears down voices and a maintenance interval. Immediate disposal is not a promise that release tails finish.

[Global](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/Global.ts#L30-L76) defaults to keeping the old context when replacing it. In [Entry](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/index.ts) the deprecated Transport constant captures an instance; getTransport() looks up the current one. Clean up old registrations before swapping and reacquire services afterward. Only the context owner should dispose it: [Close](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/context/Context.ts#L538-L548) shuts down timing resources and initiates closure.

### Capacity is local

[Voice](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/instrument/PolySynth.ts#L158-L228) reuses available voices, allocates up to maxPolyphony (default 32) and warns and drops a request if exhausted. This is not a graph-wide CPU budget. Several instances plus processing nodes can exceed a device’s capacity before any one reaches its cap. Profile the busiest graph on target hardware and bound concurrency before increasing limits.

## Comparison

| Need | Starting point | Cost |
|---|---|---|
| Shared editable timeline and coordinated UI | Tone.js | Manage the context and outstanding work. |
| Grouped playback and independent playback IDs | [Howler](https://github.com/RueClaw/public-data/blob/main/reviews/howler-js.md) | Supply timeline semantics separately. |
| Small custom graph, no shared transport | Direct Web Audio | Own time conversion and scheduling yourself. |

## Self-Hosting Notes

Bundle a pinned package with the client. No Tone.js application server is required for this path. The application owns resource URLs, cross-origin permissions and load failures; keep private credentials out of browser code. This is a deployment boundary, not a security audit.

### Which version did you read?

The npm [Tags](https://registry.npmjs.org/-/package/tone/dist-tags) and version records above distinguish the stable package from the default development branch. The [Stable](https://github.com/Tonejs/Tone.js/releases/tag/15.1.22) GitHub release was published **2026-07-12**, not the commit date. The stable source manifest says 15.1.0; its [CI](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/.github/workflows/test.yml) increments before publishing. Use the package gitHead and tag rather than guessing from that manifest.

On next, Clock can flush a pending range before a rapid [Restart](https://github.com/Tonejs/Tone.js/blob/1c08fdaf778c36cdacca45cbabd145a36750bc72/Tone/core/clock/Clock.ts#L137-L156); compare [stable start](https://github.com/Tonejs/Tone.js/blob/d2d52ffa8803b35debd9f19f2da08ad1c3540de0/Tone/core/clock/Clock.ts#L126-L143). Transport [Cancel](https://github.com/Tonejs/Tone.js/blob/1c08fdaf778c36cdacca45cbabd145a36750bc72/Tone/core/clock/Transport.ts#L419-L447) explicitly protects buffered occurrences of surviving repeats, unlike the stable two-list sweep. Regression-check both paths on the exact build being shipped.

[Repository metadata](https://api.github.com/repos/Tonejs/Tone.js) showed a December 29 push, 15,218 stars, 1,149 forks and 58 open items including pull requests. These moving counts say little about reliability. Development [Tests](https://github.com/Tonejs/Tone.js/blob/1c08fdaf778c36cdacca45cbabd145a36750bc72/.github/workflows/test.yml) configure Chrome, lint, examples and integration checks; [Release](https://github.com/Tonejs/Tone.js/blob/1c08fdaf778c36cdacca45cbabd145a36750bc72/.github/workflows/release.yml) separates dev and main publishing. Workflow definitions are not passing results.

**First experiment:** In the silent guide, delay dispatch by 60 ms, then 110 ms. Only the arrival moves; the second case misses the fixed target. This checks the timing model, not browser performance.

---

**Attribution:** Tonejs/Tone.js, Yotam Mann and contributors · MIT. Independent analysis and diagram.
