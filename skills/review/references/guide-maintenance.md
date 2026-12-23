# Field guide maintenance

Read the [publication policy](publication-policy.md) for trust and redaction.
Publish authorized guide repairs under the [publication policy](publication-policy.md#4-commit-publish-and-report). Verify inclusion on GitHub before reporting completion. Honor explicit publication holds. A private audit pass alone requires no push.

Read the matching Markdown, HTML and [template](review-page-template.html). Preserve source links,
attribution, dates, revision, qualifications and verdict on a guide-only pass.
Route misleading or unsupported factual claims to a source refresh.

## Design a demonstration

Ask what someone could understand in ten seconds by playing with this subject
that would take ten paragraphs to explain. Build that first. Choose a distinctive
composition grounded in the actual artifact. A mechanical system could become
a cutaway with synchronized measurements. A parser could transform an editable
example into a branching tree. A historical argument could unfold on a map.
Use the subject to decide. Never start by copying the last guide's layout.

The template is a theme shell. Fill EXPLANATION_HTML and SUBJECT_CSS freely.
Keep the palette, type family, focus visibility and picker. Vary scale, density,
composition and pacing. Use the full available width when detail needs it.
Keep 3–5 findings visible inside #key-points, each marked with class step.
Show evidence in a captioned table. Distinguish measured results from illustrative
models. End with a bounded first experiment, expected observation and caveat.

The web reader is the primary experience. Give it a working visual interaction
using native HTML and CSS, e.g. named details with :has() to update a drawing,
trace and readout together. The sanitizer supports inline svg with viewBox,
g, path, rect, circle, ellipse, line, polyline, polygon and text. Set paint
and typography through CSS classes. Provide a caption and accessible text.
Client-side JavaScript is allowed for standalone features such as dragging or
simulation. Keep it inline and self-contained in the single HTML file. License-compatible
code needs its notice.
Keep a useful native interaction when scripts are removed.

Inspect actual screenshots before and after interaction, narrow and wide.
What moved, what changed in the explanation, and what can a reader now predict?
Test an edge case and revise any flat, generic or illegible result. Record the
observed result with the audit. A structural scan cannot certify design quality.

## Reader test

- Can a reader decide when to use or avoid this subject from the first screen?
  Each Key point should connect one specific finding to evidence and a consequence.
- Can they follow the mechanism? Trace one concrete input through a labeled
  figure to its outcome. For alternatives, use a captioned matrix with decision
  criteria. For a paper, map a claim to its method, result and limit. State what
  the visual teaches. Avoid invented measurements and decorative charts.
- Can they anticipate a failure? Walk through a change of state, a counterexample
  or a boundary where the recommendation changes. Let readers explore an
  optional branch with native details/summary when useful. Keep the essential
  conclusion visible. Keep the main result readable even if no control is used.
- Can they verify the conclusion? Link public evidence near the relevant finding.
  Distinguish author claims, static analysis and actual tests. Preserve caveats.

## Rendering checks

Inspect the standalone file and the output of scripts/safe_guide.py at phone
and desktop widths, normal and reduced motion. Use an isolated browser without
credentials or network access for untrusted files. Check with scripts off and,
for trusted standalone behavior, on. Confirm visible text, readable contrast,
no page overflow, meaningful headings, correct fragment targets, keyboard and
focus behavior and a working path to sources. Check the actual rendered styles.
The sanitizer removes scripts, unsupported SVG, forms and inline style attributes. A class
or text match alone cannot prove visibility. Never relax the sandbox to repair a
guide. Only original pages in explainers/ run scripts in the library. Report untested modes and defer a pass if essential checks are missing.

## Rolling assessments

From the checkout run `uv run --no-project scripts/guide_audit.py --limit 20`.
Use `--limit 0` for totals, `--slug NAME` for one record or `--focus source`,
`--focus skill` or `--focus quality` for a filtered batch. Counts follow filters.
Use `--model NAME` to compare prior assessments with a candidate model or rubric.
Inspect a varied sample before wider changes. Keep strong existing guides.
A new model alone does not establish a quality improvement.

The structural scan includes indexes and custom layouts. Inspect flags manually.
Compare upstream using the library stale command and the skill's delta procedure.
Never mark a source current from the scan. A guide check does not reset the
source clock. Both default to 90 days for triage. A rules fingerprint covers the
skill, template, sanitizer and auditor. Missing history starts unassessed.

After each assessment append these arguments to the audit command, substituting
the actual values. Use `--record guide` or `--record source`, `--slug NAME`,
`--status pass`, `--status repair` or `--status blocked`, and `--note "findings and next action"`.
Include the assessed model or rubric with `--model` when known. Record scoped
exemptions such as a repository index with a reason. Recheck blocked records
when the dependency clears. Latest results persist separately by slug and kind
in ~/.local/state/public-data/guide-audit.sqlite3. Never publish this file.
Report batch results, outstanding work and blockers separately.
