# CM Draconis: two predicted dips and one stubborn miss

**Source:** Krishiv Thakuria (Codex assistance disclosed), [CM-Draconis](https://github.com/Krishiv-Thakuria/CM-Draconis) · [report](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/CM-Draconis-review.pdf) dated 2026-12-16\
**Reviewed and retrieved:** 2026-12-27 UTC · [revision 9c061b6ce251fe619a1e80061106e355ba35a3ab](https://github.com/Krishiv-Thakuria/CM-Draconis/tree/9c061b6ce251fe619a1e80061106e355ba35a3ab) dated 2026-12-17\
**Scope:** TESS photometry of TIC 199574208. README, report, selected analysis and checks scripts and tables, plus the linked [wonder investigation](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMGUIDE.md) through fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7.\
**License:** No explicit reuse grant identified for the reviewed code. Public access does not imply permission to redistribute it. Archive data have separate terms.\
**Verification:** Static scientific review and independent arithmetic on published tables, not an independent observation or orbital fit.

## Verdict

⚠️ **Interesting — follow up the timing, not a claimed planet.** Two predicted windows in September 2022 really do average below their local baselines in the supplied data. But a long crossing expected in 2020 goes the wrong way under six related fits. The record supports testing a roughly 27.93-day circumbinary hypothesis, not assigning planet odds, claiming priority or treating 1.55 Earth radii as measured.

## What was predicted?

A planet can meet one moving red dwarf and then the other. The spacing need not be constant. Predicting both windows without sliding each dip into place is more informative than finding a low point somewhere in a month. The stars are unresolved: which star crossed is a model assignment.

The [initial search](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMDRA.md) used 14 training sectors and 137,903 periods from 4.1 to 35 days, exploring phase and direction. Some brightenings scored higher. The author [corrected reversed direction labels](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMORIENTATION.md) between search and test and reports four surviving passes among 216 trials, not four discoveries. Cleaning and coverage matter: [wider windows](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMWINDOW.md) give 13/14 dimmings rather than the cleaned 13/13, with a spike in Sector 76. Neither tally is the **13 pairs** selected for the later short-event physical fit.

The [saved forecast](https://github.com/Krishiv-Thakuria/wonder/blob/04f898b725f1dad7ae17e217b8854ad124d0023e/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/cmforecast.csv) at 04f898b725f1dad7ae17e217b8854ad124d0023e matches the [packaged CSV](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmforecast.csv) byte for byte. The [rule](https://github.com/Krishiv-Thakuria/wonder/blob/04f898b725f1dad7ae17e217b8854ad124d0023e/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMORBIT.md) specifies the forward aperture solution, coverage cuts, improvement in both flux products at both crossings and first place among at least eight complete dates. Git records that snapshot at 02:07 UTC on December 16, before the [result commit](https://github.com/Krishiv-Thakuria/wonder/blob/16203fd64e590b99a4db371c8a2e139e6cab01ed/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMRESERVE.md) at 02:42. This supports the documented sequence. It cannot establish first access to already public 2022 data, public posting time or independent blinding. It is not an independently administered preregistration.

## Sector 56: what the arithmetic verifies

I read the [829-row extract](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewdata.csv) with a separate standard-library calculation. Cycle 19 forward SAP peaks at BTJD 2849.255025 and 2849.614747 differ by 518 minutes. These are predicted times, not independently timed minima. BTJD here is BJD (TDB) minus 2,457,000 days.

| Predicted crossing | Samples above 800 ppm model loss | Mean forecast | Mean observed loss | Shortfall before rounding |
|---|---:|---:|---:|---:|
| Star 2 | 21 | 1,554 ppm | 1,275 ppm | 278 ppm |
| Star 1 | 26 | 1,591 ppm | 1,010 ppm | 580 ppm |

Following the [estimator](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreview.py), I fit separate straight lines where predicted loss is below 1 ppm and distance from center exceeds 41 minutes. Three fits with 4.5-scale clipping using successive-difference scatter reproduce the rounded means. Keeping all 88 later reference samples instead of 87 gives **1,092 ppm**, with the same 26 event samples. A bright point outside transit can lift the baseline. The [wider median comparison](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMREVIEW.md) reports 1,461 ppm there. These are different estimators, not independent confirmations or error bars. Neighboring residuals can move together; 26 exposures are not 26 independent tests.

The author reports first of 17 usable dates shifted by whole binary periods. [Pixel extraction](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewraw.csv) retains that rank even dropping the strongest eclipse pixel. This challenges a single bad pixel, not activity on the target. The rank includes the forecast, not 17 independent control stars. Similar phase helps control recurring structure, but 27.93 days is near 22 binary cycles and evolving spots need not repeat exactly.

## Sector 26: try to break the explanation

This visit contributed to early exploration. The short-event fit excluded long events; the six later fits omit this sector retrospectively. They share data. The [score](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMNOISE.md) compares a line against a line plus a fixed dimming with correlated noise. The implementation uses white noise plus 4- and 360-minute covariance scales. A negative gain favors the line, not a proof that no object crossed.

I grouped the published [mask rows](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewmask.csv) by crossing and cut, not a new covariance fit:

| Cut around flare peak | Early gain range | Later gain range | Later high-loss samples |
|---|---:|---:|---:|
| None | −20.77 to −15.49 | −16.20 to −10.91 | 36–41 |
| ±20 min | unchanged | −3.62 to −0.23 | 18–21 |
| ±40 min | unchanged | +2.46 to +3.68 | 6–8 |

The [reported match](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewhits.csv) to the [Seli et al. catalog](https://doi.org/10.5281/zenodo.14179313) places a flare at BTJD 2011.697766, not in the earlier roughly six-hour crossing. Wider cuts remove information along with contamination. Choosing the favorable cut after inspection cannot rescue the early miss. Catalog silence does not rule out activity. This is evidence against the specific predictions, not all possible orbits.

## What the controls leave open

- **Search breadth.** The [shift tests](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMREVIEW.md) maximize over 216 comparison predictions. I counted [1,607 two-block matches](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewexact.csv) in the stated 268,435,456 schedules; even the least overlap is 63.16% with original samples. Summing [three-block winners](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmreviewthree.csv) gives 468,084 brightenings versus 221,643 dimmings. Changing grouping changes the noise preserved. These are rearrangements, not fresh surveys covering target selection, periods, window choices, cleaning and subsequent model variants. Neither their fractions nor multiplied ranks give planet odds.
- **Source confusion.** [Spike and coverage screening](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/checks/README.md) leaves four complete pairs from eight visits; stricter cuts leave two. In the [joint ranks](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/checks/joint.csv) the binary leads in Sectors 78, 79 and 82 but ranks third of eight in 84, where the white dwarf leads. Shifting an eclipse-derived image to a different source is approximate. Neither a blend nor stellar variability is settled. [Martin et al.](https://arxiv.org/abs/2301.10858) document spots and flares in this binary.
- **Model uncertainty.** The [replay](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmrevieworbit.py) evolves a massless body around a prescribed eccentric binary from a [saved state](https://github.com/Krishiv-Thakuria/CM-Draconis/blob/9c061b6ce251fe619a1e80061106e355ba35a3ab/analysis/cmshape.csv). It does not infer a unique trajectory, mass or long-term stability. Light loss depends on radius ratio squared weighted by the crossed star's flux, chord and limb brightness. Dilution, inclination and stellar radii matter. The [fit notes](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMORBIT.md) describe sensitivity to omitting Sector 16; omission ranges are not uncertainty intervals. Propagate competing trajectories to future windows rather than trusting a single precise timestamp.
- **Prior work.** The [TEP survey](https://research.iac.es/proyecto/tep/papers1999/tdapaper_html/apjpaper99final.html) reported 1,014 hours and strong sensitivity to coplanar bodies significantly larger than three Earth radii at periods up to 60 days. That is not an exclusion at 1.55 Earth radii, nor evidence for this signal.

## What would change the verdict?

[MAST](https://archive.stsci.edu/missions-and-data/tess) hosts TESS products. [NASA explains](https://heasarc.gsfc.nasa.gov/docs/tess/LightCurveFile-Object-Tutorial.html) why SAP and corrected PDCSAP share observations. The Python/NumPy/SciPy kit lists two FITS filenames and hashes, filters quality-zero finite samples and normalizes aperture flux by sector median. I did not fetch FITS, verify archive hashes or catalog rows, execute upstream code, rerun the search, integrate or refit orbits, or independently recover the ranks. No CI suite was evident in the snapshot.

First re-extract both sectors with independent apertures, frozen masks and an activity model. Inject transits and activity-only controls through the **whole** search. Then publish competing timing ranges, exclusions, detection power and failure rules before fresh observations. Independent photometry covering both crossings and baseline on both sides would test the spacing. A clean null where all viable paths predict detectable losses would weigh much more than a gap or an isolated dip.

**Attribution:** Krishiv Thakuria, [CM-Draconis](https://github.com/Krishiv-Thakuria/CM-Draconis) and the linked wonder notes; scientific interpretations above are review judgments.
