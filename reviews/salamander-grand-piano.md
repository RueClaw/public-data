# Salamander Grand Piano (sfzinstruments/SalamanderGrandPiano)

**Repo:** https://github.com/sfzinstruments/SalamanderGrandPiano
**License:** checked-in CC BY 3.0 Unported; original-author public-domain announcement requires a separate provenance distinction below.
**Reviewed:** 2026-12-23 (UTC)
**Revision:** 3382bf9496bba2486f5ab0de55a264d1dfc38404 (commit dated 2022-01-03); root SFZ, all 23 Data text files, README, LICENSE, .gitattributes and complete Git tree metadata.
**Verification:** static text and sample-path inspection only. No sampler installation, upstream execution, audio download, playback or performance tests.
**Stack:** SFZ v2 + ARIA extensions; FLAC sampled instrument, not an application or synthesis engine.

## Verdict

⚠️ **Interesting — an editable piano library with a specific player contract.** Worth evaluating in an ARIA-based player if you want accessible sample mapping and configurable mechanical/release layers. Do not equate “loads SFZ” with faithful playback: this remap uses extension curves, release logic and voice rules that need player-specific checking. No listening-quality or latency endorsement is implied.

## What it is and whose work it is

Alexander Holm recorded the piano; the SFZ header identifies a Yamaha C5. The README describes 48 kHz/24-bit recordings, 16 velocity layers, minor-third sampling and an AB pair of AKG C414 microphones. Those recording specifications are author claims, not measurements from decoded audio. kinwie reconstructed this FLAC/SFZ mapping, combining Natural and Retuned modes; the header credits Markus Fiedler for retuning. This review concerns that remap, not every Salamander download, SoundFont or other port. [README](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/README.md), [root SFZ](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Salamander%20Grand%20Piano%20V3.sfz).

## Mapping architecture

The root file declares controller macros, defaults, two keyswitched note masters, separate release masters and pedal-noise regions. Each tuning master includes the same notes file, which selects 16 velocity groups; each group includes 30 pitch regions. That means 960 expanded main-note regions sharing 480 distinct attack samples, not 960 independent recordings. The two tunings change cents offsets, not the sample set. [notes](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/notes.txt), [regions](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/region.txt), [natural](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/tune_nat.txt), [retuned](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/tune_ret.txt).

- **Keyboard:** contiguous MIDI 21–108 (88 keys). Thirty sample roots run 21, 24, …, 108. Most regions cover root ±1 semitone; edge regions cover 21–22 and 107–108. Note names in filenames use A0–C8; prefer MIDI numbers when a host labels octaves differently.
- **Velocity:** hard selection, not a programmed velocity crossfade: 1–26, 27–34, 35–36, 37–43, 44–46, 47–50, 51–56, 57–64, 65–72, 73–80, 81–88, 89–96, 97–104, 105–112, 113–120, 121–127. These cover 1–127 without gaps or overlaps. Narrow early bands make controller response important.
- **Tuning switches:** source tokens C0 and C#0, Natural default. Natural uses zero correction; Retuned applies root-dependent corrections from +13 to −38 cents. For MIDI 61, velocity 64, the selected attack is C4v8.flac, rooted at MIDI 60 and transposed +1 semitone; Retuned also applies −6 cents.
- **No attack round robin:** no sequence or random selector in attack groups. The only explicit random selection is two variants each for pedal down/up. Repeated strikes in one pitch/velocity region reuse the same recording.
- **High notes:** MIDI 89–94 override base release to 3 seconds and 95–108 to 4 seconds, alongside global release modulation. They are not mapped as one-shot notes. These are envelope settings, not measured audible sustain durations.

## Release, pedal and voice behavior

Hammer release noise has 88 chromatic samples. String-release resonance uses 69 samples: 23 roots in each of harmL, harmS and harmV3. It is **not three mutually exclusive velocity layers** in this mapping: harmS covers velocities through 44, harmL starts at 45, and harmV3 can layer with either. Resonance covers MIDI 21–88; hammer noise continues to 108. Release masters use trigger=release and rt_decay, so they are release samples, not a demonstrated real-time sympathetic-string model. [hammer](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/hammer.txt), [resonance](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/str_res.txt).

CC64 supplies sustain; pedal-action samples trigger only at exact values 127 and 0. Intermediate values alone do not trigger those noises. This endpoint design reduces continuous-pedal chatter but is not proof of half-pedal damping support. Pedal samples disable keyboard triggering with lokey/hikey −1 and use group=1, polyphony=1, off_time=0.1. [pedal](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/pedal.txt).

The note and release globals set note_polyphony=1 and off_time=0.5. That is a same-note voice-management instruction, **not a one-voice instrument or a global RAM cap**. Chords, release layers and fade tails still matter. CC20/21/22 at zero fail the corresponding locc=1 gate, disabling those layers. The README's lower CPU/RAM and smoother voice-use claims are plausible intent, not benchmark results. RAM reclamation is especially engine-dependent. [root SFZ](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Salamander%20Grand%20Piano%20V3.sfz), [README](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/README.md).

## Controller contract

| CC | Purpose | Source default / boundary |
|---|---|---|
| 7 / 10 | Volume / pan | 100 / normalized 0.5 |
| 20 / 21 / 22 | String release / hammer / pedal noise | normalized 0.5 each; zero gates layers off |
| 64 | Sustain / pedal events | noises only at 0 and 127 |
| 72 | Release modulation | normalized 0.5; ampeg_release_oncc=2 |
| 98 | Sample-start offset | zero; per-sample offsets plus attack curve 7 |
| 99 | Velocity-to-volume response | normalized 0.73; curve-controlled amp_veltrack |

These are root-file declarations, not validated host UI readouts. CC98 changes sample start; it does not reduce an audio interface's buffer latency. Offsets vary by note and velocity, e.g. C4v8 has its own value in the layer file. [root SFZ](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Salamander%20Grand%20Piano%20V3.sfz), [velocity files](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/vel_08.txt).

## Player compatibility and alternatives

| Choice | Fit | Boundary |
|---|---|---|
| This remap in sforzando / ARIA | Upstream's intended target | Still audition exact player version; not tested here |
| This remap in sfizz | Relevant alternative with documented opcode support | Official table marks set_hdccN, note_polyphony and amplitude_curveccN supported, but amp_veltrack_curveccN and ampeg_attack_curveccN unsupported; both unsupported opcodes occur here |
| Original Salamander distribution / another port | Useful when your player needs a different mapping | Inspect that port's files, license and controls; this review does not transfer automatically |

The [repository compatibility warning](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/README.md) explicitly targets SFZ v2 plus ARIA extensions. The [sfizz team's opcode status table](https://sfz.tools/sfizz/development/status/opcodes/) was inspected on the review date; support flags are documentation, not an end-to-end test. Missing curve support can change velocity response and offset-related attack behavior even if samples load. A Plogue product-page request returned HTTP 410 in this review, so no current Plogue version/platform claim is made.

**Worked failure:** a controller sends CC64=100 and later 10, never the endpoints. The pedal-noise regions do not match either event. Conversely, an engine ignoring an extension curve can still play the correct note file while producing a different response. “I hear a piano” is insufficient interoperability evidence. [pedal mapping](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/Data/pedal.txt), [sfizz support table](https://sfz.tools/sfizz/development/status/opcodes/).

## Distribution, completeness and trust boundary

Static expansion of attack filename macros plus literal noise references found **641 unique FLAC references and 641 tree entries, zero missing paths and zero unreferenced FLAC paths**: 480 attacks + 88 hammer + 69 resonance + 4 pedal. Includes resolve to existing text paths. Git tree metadata totals 748,397,030 bytes for audio (about 714 MiB); this is stored-blob size, not decoded RAM, download overhead or installed-player footprint. The smallest audio entry is 55,686 bytes; .gitattributes marks FLAC binary and has no LFS filter. The tree therefore shows ordinary substantial blobs rather than conventional tiny LFS pointers. No audio bytes were downloaded, decoded or hashed independently, so corruption, actual audio format and sonic completeness remain unverified. [pinned tree](https://github.com/sfzinstruments/SalamanderGrandPiano/tree/3382bf9496bba2486f5ab0de55a264d1dfc38404), [attributes](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/.gitattributes).

Keep the root SFZ, Data/ and Samples/ hierarchy together, including exact filenames such as D# notes. A root-file-only download is incomplete. This is data interpreted by a separate sampler: no server, authentication, CORS or credential workflow is part of the reviewed instrument. Parser/decoder safety belongs to the chosen player; static inspection is not a security certification.

## License and attribution

The actual [LICENSE](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/3382bf9496bba2486f5ab0de55a264d1dfc38404/LICENSE) is CC BY 3.0 Unported. Its sections 3–4 provide conditional copying/adaptation/distribution permissions and require retaining applicable notices, license copy/URI and appropriate author/title/source credit; adaptations must identify changes. The README also asks distributed derivatives of this mapping to identify their derivation from this repository. Preserve Alexander Holm, Markus Fiedler and kinwie credits rather than replacing third-party notices with the review collection's license. No samples or upstream source files are republished by this review.

There is an important later development: [issue #11](https://github.com/sfzinstruments/SalamanderGrandPiano/issues/11) links Holm's [March 4, 2022 announcement](https://rytmenpinne.wordpress.com/2022/03/04/good-news-everyone/) declaring his sampled instruments public domain. That is first-party evidence about his original work, but it does **not establish that every contributor's later remap or every port has been relicensed**. The reviewed revision still contains CC BY 3.0. Keep the remap's supplied terms and attribution unless its contributors clarify otherwise; no blanket claim about every musical output's legal status is made here.

## Maintenance and verification limits

GitHub metadata on 2026-12-23 showed last push 2022-01-09, 317 stars, 31 forks, four open issue/PR items and no GitHub Releases. The pinned commit is dated 2022-01-03. Popularity is not playback evidence. The [issue list](https://github.com/sfzinstruments/SalamanderGrandPiano/issues) includes open abrupt-decay and licensing discussions; historical closed topics include LinuxSampler compatibility, sustain behavior and sfzlint. No CI or test suite appears in the reviewed tree. Issue reports are user evidence, not reproduced failures.

Checks performed: complete public tree inventory; all text files acquired at the pinned revision; manual include/macro routing inspection; independent filename/reference count; range/velocity coverage inspection; official sfizz support-table comparison; license and public-domain provenance comparison. Not performed: sfzlint, sampler load, audio integrity/metadata decoding, listening, MIDI routing, half-pedal testing, voice count, CPU, RAM, loading time or latency measurement.

**Bounded first experiment (for a later authorized playback session):** in the intended player, compare MIDI 61 at velocities 64 and 65, Natural versus Retuned, then CC64 endpoint versus non-endpoint messages. Expect C4v8 versus C4v9 selection, −6-cent Retuned correction and endpoint-only pedal samples. Observe rather than assume audibility, timings or engine parity.

---
**Attribution:** Alexander Holm (recordings), Markus Fiedler (retuning), kinwie (remap), sfzinstruments/SalamanderGrandPiano. Checked-in CC BY 3.0; original-recording announcement distinguished above. Diagram and analysis are original review material.
