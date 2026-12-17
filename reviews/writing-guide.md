# Writing Guide — Zhuang Liu Lab

**Source:** https://github.com/zlab-princeton-internal/writing-guide
**Author:** Zhuang Liu; Zhuang Liu Lab at Princeton University
**Date:** No publication date stated in the guide; repository created 2026-04-05; reviewed commit dated 2026-12-16.
**Reviewed:** 2026-12-17 (UTC)
**Retrieved:** 2026-12-17 (UTC); English README SHA-256: `5efdb60d83250fef6679a3733b4b54cdd8aad17d6c6148a8c4f385e4603e193b`
**Revision:** `9216597b3b7d542db455af96fed345bd7e59dcfa`; complete repository scope: README.md and README_CN.md.
**License:** No LICENSE file or standard license declaration. The opening explicitly welcomes adoption/adaptation; this is an informal permission statement, not a comprehensive redistribution license.
**Verification:** Anonymous GitHub page, API and raw-file access succeeded; API reports public. Both guide files read in full; two cited paper PDFs inspected for the specific layout examples; official arXiv scheduling documentation checked. Static document review only: no source execution, LaTeX compilation, model calls, installations or accounts.
**Topic:** ML/computer-vision paper writing, submission hygiene and dissemination.

---

## Verdict

📚 **Good reference: adopt the evidence discipline, not every house rule.** This is a practical laboratory checklist for researchers drafting short ML/CV conference papers, especially students who need explicit revision criteria. Its strongest advice concerns clear contributions, claim-matched experiments, failure cases and accurate citations; numeric quotas, tool prescriptions and submission timing need independent judgment and current venue rules.

---

## Summary

The guide starts with readers, core contributions and evidence, rather than grammar. It asks authors to state the contribution in a few sentences, spend experiments on substantiating that contribution, avoid exaggerated conclusions and allocate enough detail to the central method or analysis. These are useful editorial checks, not a substitute for sound research design. [1]

It then mixes narrative advice with a detailed house style: related work near the end by default, short descriptive headings, one point per paragraph, concise abstracts, careful citation syntax, consistent terminology and restrained precision. Later sections cover collaborative LaTeX projects, appendices, model-assisted proofreading, conference/arXiv submission, code release and outreach. Figures are delegated to a separate guide rather than taught here. [1]

The intended audience is explicitly the author's own group, though outsiders are invited to adapt it. The reliance on Overleaf, LaTeX, OpenReview, 8/9-page submissions, ML model names and CV examples makes that scope concrete. It is not a general style manual for humanities, clinical reporting, long dissertations or journal-specific reporting standards. The Chinese companion provides the same broad checklist and workflow, rather than an independent validation of the recommendations. [1,2]

Evidence is mostly author experience and selected examples. The opening's estimate of at least five full-time days to polish a draft is attributed to past students, not a measured study. The guide links ConvNeXt for late related work and a dataset-bias paper for compact abstract/citation formatting; these are examples of successful papers using a style, not experiments showing the style caused success. [1,3,4]

## Key Claims

- **Clarity and evidence should organize the paper.** Focus G.2–G.4, S.10 and L.10 make a coherent case for explicit contributions, representative baselines, visible failures and qualified claims. These are actionable checks, but the guide gives no controlled evaluation of comprehension or acceptance outcomes. Experiments must also challenge the claim, not merely support it. [1]
- **A late related-work section can preserve narrative flow.** S.1 includes a sensible exception when background is necessary. ConvNeXt v2 actually has section 5, Related Work, followed by section 6, Conclusions. That verifies the example, not a universal optimum: theory papers and unfamiliar problem settings may require early positioning. [1,3]
- **Concrete length targets improve readability.** S.2/S.3 specify paragraph and abstract line budgets; S.3's cited dataset-bias paper v2 has a ten-line abstract in its PDF text layout. Line counts depend on font, column width and template. Single-point paragraphs are the transferable principle; mandatory merging of every short paragraph is not. [1,4]
- **References must be relevant and real.** C.1 and C.11–C.13 offer strong checks for syntax, duplicates, mistaken identities and fabricated bibliography entries. C.10's 60-plus-reference floor is a lab preference with no evidence given; a narrow paper can be complete with fewer, while a survey can need far more. C.4's removal of page/volume metadata must yield to the target venue's bibliography requirements. [1]
- **Several LLM proofreading passes can help.** The LLM Use section insists on judgment and discourages copying whole paragraphs, but provides no measured error-recall rate, stopping rule or cost comparison. Agreement among models is not independent verification. Uploading full PDFs and source files requires collaborator consent, confidentiality checks and an approved provider policy. [1]

## Strengths

**The best rules protect scientific meaning.** Avoid overclaiming, make unsupported conventional-wisdom statements explicit, present failures and verify that cited papers exist. Together these are more valuable than simply making prose sound polished. The conclusion rule also asks for implications or interpretation rather than a second abstract. [1: Focus, S.8, S.10, C.13, L.10]

**It catches real final-mile mistakes.** Recheck captions after last-minute edits; synchronize OpenReview/arXiv abstracts with the PDF; remove private author comments and irrelevant source files before public release; make the active manuscript obvious to collaborators. These checklist items can prevent avoidable submission and disclosure errors. They still require a backup and a reviewed release bundle, rather than indiscriminate deletion. [1: P.5–P.6, SUB.1, SUB.6–SUB.8, A.2, A.6]

**Some examples are small and usable.** The grammatical deletion test for choosing citation commands, specific-versus-generic section titles, and the rewrite of an unsupported “commonly assumed” claim show how to apply a rule. The two paper exemplars are publicly identifiable and the particular abstract/section-order claims checked here match their v2 PDFs. [1,3,4]

## Gaps & Limitations

### House style is not venue policy

A fixed reference minimum, 1–4-word headings, a ban on subsubsections, an almost-total dash ban and exactly filling 8/9 pages should not become universal acceptance criteria. A short paper should not be padded; a long technical appendix may need deeper hierarchy; a meaningful compound modifier may need a hyphen. Match precision to uncertainty and meaningful differences, not merely N.1's one-decimal example. The guide does not supply a statistical reporting checklist covering uncertainty intervals, variability across runs or multiple comparisons. [1: S.4, C.10, L.9, N.1, SUB.5]

Deferring page-limit concerns until the last 24 hours (S.5), then submitting only 30 minutes before deadline (SUB.9), leaves little room for collaborator review or upload failures. Prefer early compliant drafts and a checked submission well before the deadline. This is a practical counterproposal, not an experimentally established optimum. [1]

### One scheduling claim is stale or incomplete

A.5 says arXiv has a daily 2 pm Eastern deadline and appearance around 9 pm. The official availability page checked on 2026-12-17 specifies 14:00 cutoffs with scheduled announcements at **20:00 Eastern**, Sunday–Thursday, not every day. It also warns of moderation checks taking one to four days or longer and holiday deferrals. Do not schedule dissemination assuming the guide guarantees same-day publication. [1,5]

### Tool convenience is not a prerequisite for good writing

The single-file LaTeX prescription suits some teams, but modular files and version control can be more maintainable for long or concurrently edited manuscripts. Dropbox synchronization, browser proofreading extensions and multiple commercial models add service, privacy and potentially subscription dependencies. These integrations were not tested, and no paid tool is needed to apply the guide's central ideas. The linked Colab plotting template and related repositories were not audited in this review. [1: P.1–P.6, L.8, LLM Use]

### Examples and instructional packaging remain unfinished

The TODO explicitly asks for more bad/good examples, split compound rules and dissemination examples; that limits its value as a self-contained writing course. Rule identifiers repeat across sections (G.* and C.*), so cite both section and rule when giving feedback. The final LaTeX snippets are prose fragments, including an apparently incomplete paragraph redefinition; they are not a tested, compilable template. No compilation was attempted. [1,2]

### Reuse permission is informal

The repository contains only two Markdown files and no formal license. Its invitation to adopt/adapt is meaningful and should not be erased by saying there is no permission at all; however, it does not spell out broad redistribution, sublicensing or attribution terms. Link to the guide and write an original, attributed checklist; seek clarification before repackaging the full text as a distributable product. This review reproduces no guide files or reusable code. [1,2,6]

## How to Use It

1. **Start with scientific integrity:** write the contribution and scope, map each claim to evidence, add counterevidence/failure cases and verify references against primary publications.
2. **Revise for a specific reader:** check section flow, paragraph purpose, introductions, captions and terminology; treat line counts as warning signals rather than correctness tests.
3. **Apply the actual venue requirements:** use its current template, page limit, citation format, disclosure rules and submission schedule before applying local preferences.
4. **Run a human-owned release check:** obtain coauthor approval, inspect both PDF and source bundle, verify metadata and links, and use only approved proofreading services. Keep a versioned backup.

This guide complements—not replaces—the venue's author instructions and official arXiv documentation. Its distinct value is concrete lab workflow advice, not authoritative formatting or empirical evidence that its exact thresholds improve outcomes.

## Provenance & Verification Limits

At retrieval the public GitHub API reported 1,158 stars, 81 forks, zero open issues and no releases; last push was 2026-12-16. These are mutable metadata, not quality evidence. Canonical source deduplication found no prior review for this repository/scope. The complete pinned tree contains only the English and Chinese guides, with no application, dependency manifest, test suite or CI to assess. [6]

Both guide files were read in full. Primary-reference checks were narrowly scoped to the cited papers' abstract/layout examples, not reproduction of their research results. Official arXiv availability documentation was checked; a supplementary Overleaf search-help URL returned 404, so no current Overleaf search-functionality conclusion is asserted. No user study, proofreading benchmark, third-party account workflow, figure template execution or LaTeX build was run. The Chinese README SHA-256 is `dee660d36d8ed646a2959f378e0791719350175b8f2cc8f7ee1a0027785191a3`.

## Sources

1. [English guide, pinned revision](https://github.com/zlab-princeton-internal/writing-guide/blob/9216597b3b7d542db455af96fed345bd7e59dcfa/README.md). Section names and rule IDs above refer to this file.
2. [Chinese companion, same revision](https://github.com/zlab-princeton-internal/writing-guide/blob/9216597b3b7d542db455af96fed345bd7e59dcfa/README_CN.md).
3. [Liu et al., A ConvNet for the 2020s, v2 PDF](https://arxiv.org/pdf/2201.03545v2), sections 5–6; [record](https://arxiv.org/abs/2201.03545v2).
4. [Liu and He, A Decade's Battle on Dataset Bias: Are We There Yet?, v2 PDF](https://arxiv.org/pdf/2403.08632v2), abstract on page 1; [record](https://arxiv.org/abs/2403.08632v2), ICLR 2025.
5. [arXiv: Availability of submissions](https://info.arxiv.org/help/availability.html), checked 2026-12-17.
6. [Public repository metadata](https://api.github.com/repos/zlab-princeton-internal/writing-guide) and [pinned complete tree](https://github.com/zlab-princeton-internal/writing-guide/tree/9216597b3b7d542db455af96fed345bd7e59dcfa).

---

**Attribution:** Zhuang Liu, Zhuang Liu Lab at Princeton University, [writing-guide](https://github.com/zlab-princeton-internal/writing-guide). No formal license specified; informal adoption/adaptation invitation noted above.
