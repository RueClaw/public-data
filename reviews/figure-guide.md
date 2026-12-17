# Figure & Table Guide

**Source:** https://github.com/zlab-princeton-internal/figure-guide
**Author:** [Zhuang Liu](https://liuzhuang13.github.io/)
**Date:** No publication date stated; reviewed commit dated 2026-12-16 22:37:49 UTC.
**Reviewed:** 2026-12-17 (UTC)
**Retrieved:** 2026-12-17 (UTC); English README SHA-256: f88f868f4acd30f294ba0f2542a3343e4ec7f8c15e26b68830576c0fe1f1a75f.
**Revision:** 26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd; complete README.md, README_CN.md, and all 11 PNGs in examples/ (the complete tracked file inventory).
**Verification:** Static document review and visual inspection of every supplied image; anonymous GitHub page/API/raw access confirmed public. Primary paper landing pages and relevant official tool documentation checked. No source commands, installations, accounts, paid calls, or rendering/export experiments run.
**Topic:** Scientific figures, tables, and paper layout, especially machine-learning research.
**License:** No LICENSE file or standard license detected. The introduction explicitly welcomes adoption/adaptation for others' own use; that is not a comprehensive redistribution license, particularly for third-party paper images. This review reproduces no images or source code.

---

## Verdict

📚 **Good reference: adopt the clarity checks, not the aesthetic absolutes.** This is a compact, illustrated lab style guide for researchers preparing ML papers, with excellent reminders about final-size labels, focused comparisons, and keeping editable figure sources. It is not an evidence-based visualization standard: accessibility, statistical integrity, venue constraints, and export exceptions need a separate checklist.

---

## Summary

The guide asks figures and tables to carry a paper's central story before a reader studies the prose. It pairs that ambitious goal with detailed captions, legible fonts, vector-oriented export, and deliberate page composition. Its explicitly stated audience is Zhuang Liu's group; the computer-vision/ML examples make it most useful for students and collaborators in that community, rather than every scientific discipline. [1]

Its practical strengths are inspection habits: check the compiled PDF at 100%, keep labels near caption size, simplify the central diagram, compare methods side by side, include actual samples, and place figures near their discussion. The MoCo comparison and Wanda numerical illustration demonstrate concrete alternatives to a sprawling pipeline diagram. [1, 3, 4]

The workflow favors matplotlib for plots and editable HTML/CSS or Python for diagrams, with manual slide tools as a fallback. Keeping source files with exports is a useful reproducibility habit. The repository itself, however, contains only the bilingual guide and screenshots—not the editable sources, data, plotting environment, or export tests needed to reproduce those examples. [1, 2]

The evidence is expert editorial judgment plus selected research-paper examples, not controlled reader studies or comparative tool benchmarks. The guide's claims that bold text looks worse, gray arrows look insufficiently academic, or Google Slides output is generally poor are preferences/assertions, not demonstrated general results. Its popularity (612 stars, 56 forks at retrieval), zero open issues reported by the API, and absence of published releases describe reach/state, not validation. [8]

## Key Claims

- **Make the main claim visible and comparisons explicit.** Strong practical advice. MoCo's repeated encoder structure and Wanda's weights/activations comparison make the distinction inspectable. However, an image cannot replace assumptions, uncertainty, or experimental conditions in the caption and text. [1, 3, 4]
- **Use readable labels and a disciplined visual hierarchy.** The final-PDF check is actionable. Arial/Helvetica, no bold category labels, black borders, and black arrows are house-style defaults rather than universal necessities. The guide's own MoCo figures use gray arrows and borderless colored boxes: useful examples need not obey every listed rule. [1, 3]
- **Prefer vector output.** Correct for text and ordinary line geometry, but PDF is a container, not proof of vector-only content or selectable text. Embedded images/canvas remain raster; dense plots may intentionally combine raster data layers and vector labels. Matplotlib explicitly supports this tradeoff. Chrome print-to-PDF does not magically vectorize source pixels. [1, 6]
- **Use simple, round tick marks.** Readable intervals are helpful; integers are not intrinsically better. Probability axes with 0.2 increments and measurements below one are obvious counterexamples. The Chinese version says ticks must be integers more explicitly than the English wording about round values. Choose units and precision based on the data, not cosmetic integer conversion. [1, 2]
- **Vary layout and visual content.** Useful for an empirical vision paper, but a rule against two figure-free pages is unsuitable for many proofs, derivations, or methodological discussions. Do not invent filler panels just to fill a row or obey a visual quota. The guide itself qualifies variety with “do not force variety for its own sake.” [1]

## Strengths

1. **Concrete exemplars, not just adjectives.** DyT shows a before/after block replacement; MoCo illustrates a queue and repeated comparison structure; Wanda shows actual matrix values and a compact algorithm. WorldBench supplies qualitative sample cards and a labeled heatmap. All 11 local examples were inspected, including split-box boundaries, sparse page layout, and awkward decimal ticks. [1, 3, 4, 5]
2. **Good separation of overview and detail.** A simple teaser, detailed caption, numerical results, and qualitative samples have complementary roles. The guide does not suggest replacing empirical results with generated artwork. [1]
3. **Useful authoring habits.** Compare several layouts early, inspect the assembled paper rather than isolated assets, reference every figure/table, and retain editable sources. These are easy to adopt without changing tools or purchasing services. [1]
4. **Bilingual access and explicit audience.** Both language versions cover the same main themes. They are not perfectly identical: besides the tick wording, the English tools section more strongly prioritizes code-based diagrams and explains when to fall back to manual arrangement. [1, 2]

## Gaps & Limitations

### Accessibility and measurement integrity need more attention

The red-yellow-green heatmap is offered as a palette reference, not assessed for color-vision deficiencies or perceptual uniformity. Its numeric annotations help, but do not eliminate the need to test contrast and grayscale behavior. Matplotlib's colormap documentation instead ties map choice to data semantics and lightness behavior. Use sequential maps for ordered magnitudes; use diverging maps when a meaningful midpoint exists, and never encode essential categories solely by color. [1, 7]

There is no systematic treatment of uncertainty intervals, repeated trials, sample sizes, axis truncation, log scales, consistent comparison scales, or representative versus cherry-picked samples. Beautiful figures can still mislead. Captions should state units, population, aggregation, uncertainty, and selection criteria where applicable. These are reviewer recommendations, not claims that the guide supplies them.

### Shape and layout rules have valid counterexamples

Equal-aspect spatial plots or predicted-versus-observed comparisons can need square axes; a landscape-only preference can distort geometry. Fonts must cover mathematical notation and languages as well as match a style. Caption position, font size, full-width figures, wrapfigures, and manual spacing must defer to the publication template; the guide explicitly acknowledges venue overrides for caption placement, but not every layout instruction carries that qualifier. [1]

MoCo's gray arrows are a direct counterexample inside the guide to a rigid black-arrow rule. Likewise, simple figures still need enough labeling to explain the scientific claim: removing complexity is beneficial only if it does not remove essential conditions. [3]

### Workflow has costs and untested assumptions

The recommended Overleaf–Dropbox integration is a **premium feature**, per Overleaf's documentation, and involves linking accounts and synchronizing project content. It is not a universally free prerequisite. Use it only when entitlement and the project's sharing/data policy allow; an ordinary local export/upload workflow remains viable. No accounts were linked in this review. [9]

Cropping can clip labels if padding is inadequate; font substitution, embedded raster content, and print/export differences still require inspection. The guide provides no pinned Chrome, matplotlib, font, or TeX versions and no reproducible export fixture. Its PNG examples are appropriate documentation screenshots, but cannot verify the vector quality of original paper assets. [1, 2, 6]

### Evidence and reuse are bounded

The cited research papers establish the identity and scientific context of the examples, not that a font, border, or page rhythm causally improves comprehension. DyT, MoCo, Wanda, WorldBench, and Cambrian-1 landing pages were checked; this review does **not** audit their scientific results or independently validate every screenshot against every original PDF. Cambrian-1 is recommended by the guide for whole-paper arrangement; its full layout was not independently assessed here. [3, 4, 5, 10]

The full tree contains no license file, source plotting scripts, package manifests, or CI. The invitation to adopt/adapt is meaningful but limited in specificity; ask for clearer terms before redistributing a derivative guide or its third-party images. No reusable image/code extraction accompanies this review. [1, 2]

## Practical Use

Use this as a final visual-edit pass after scientific content is correct:

1. Identify the claim each figure must support; remove unrelated panels, not necessary caveats.
2. Inspect the final-size PDF for labels, captions, clipping, and consistent comparisons.
3. Check units, scales, uncertainty, sample-selection policy, grayscale, and color accessibility separately.
4. Retain editable sources and data provenance; inspect actual PDF content rather than trusting the extension.
5. Follow the venue's template and permissions; treat aesthetic prescriptions as defaults you may justify overriding.

For detailed color selection and mixed raster/vector output, the official matplotlib documentation is a better technical reference than the guide's short rules. For paper-specific formatting, the target venue's author instructions take precedence. These complement the guide rather than replace its concise editorial checklist. [6, 7]

## Sources & Verification

1. [Pinned English guide](https://github.com/zlab-princeton-internal/figure-guide/blob/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd/README.md): all sections, including Font, Format, Layout, Plots, Tools, and AI Usage.
2. [Pinned complete tree](https://github.com/zlab-princeton-internal/figure-guide/tree/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd) and [Chinese guide](https://github.com/zlab-princeton-internal/figure-guide/blob/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd/README_CN.md). Chinese README SHA-256: c4b24345413220a29a27e5293bf4a43e504b58c5a3942a4210ffa967a3a7dac8.
3. [MoCo paper](https://arxiv.org/abs/1911.05722); inspected [overview](https://github.com/zlab-princeton-internal/figure-guide/blob/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd/examples/moco_fig1.png) and [comparison](https://github.com/zlab-princeton-internal/figure-guide/blob/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd/examples/moco_fig2.png) images.
4. [Wanda paper](https://arxiv.org/abs/2306.11695); guide examples wanda_fig1.png and wanda_algo.png.
5. [DyT paper](https://arxiv.org/abs/2503.10622) and [WorldBench paper](https://arxiv.org/abs/2606.06538); guide examples dyt_diagram.png, colorbox_example.png, and heatmap_example.png.
6. [Matplotlib rasterization documentation](https://matplotlib.org/stable/gallery/misc/rasterization_demo.html).
7. [Matplotlib colormap selection documentation](https://matplotlib.org/stable/users/explain/colors/colormaps.html).
8. [Public repository metadata](https://api.github.com/repos/zlab-princeton-internal/figure-guide) and [releases](https://api.github.com/repos/zlab-princeton-internal/figure-guide/releases), observed 2026-12-17; mutable counts are not quality evidence.
9. [Overleaf Dropbox synchronization documentation](https://www.overleaf.com/learn/how-to/Dropbox_Synchronization), checked for entitlement and data-sharing constraints only.
10. [Cambrian-1 paper](https://arxiv.org/abs/2406.16860), landing-page identity checked; whole-paper layout not assessed.

**Verification result:** Complete relevant repository content inspected statically. No chart-generation code, HTML-to-PDF command, TeX build, AI service, or scientific experiment was executed; no measured readability/accessibility test was performed.

---

**Attribution:** Zhuang Liu, Figure & Table Guide, https://github.com/zlab-princeton-internal/figure-guide. No standard license specified; own-use adoption/adaptation invited, third-party image rights separate.
