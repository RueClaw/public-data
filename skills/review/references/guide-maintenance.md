# Field guide maintenance

Read the [publication policy](publication-policy.md) for trust and redaction.
Publish authorized guide repairs under the [publication policy](publication-policy.md#4-commit-publish-and-report). Verify inclusion on GitHub before reporting completion. Honor explicit publication holds. A private audit pass alone requires no push.

Read the matching Markdown, HTML and [template](review-page-template.html). Preserve source links,
attribution, dates, revision, qualifications and verdict on a guide-only pass.
Route misleading or unsupported factual claims to a source refresh.

## Design the explanation before filling the shell

Use [12-Factor Agents](../../../reviews/12-factor-agents.html) as a quality
reference. Its cutaway, decision simulator and audit chart answer three
different questions. Choose equally specific visuals for the next topic.
Sketch the parts and the relationship each visual must teach. A reader who
skips the prose should still see the central mechanism and its consequence.

- Keep the template header, type scale, color roles, focus styles and offline
  picker. Use the template's SUBJECT_CSS slot for original illustration and
  responsive layout. The reader uses the library palette from web/styles.css.
  Use semantic variables for strokes, labels, fills and state. Include labels
  as well as color. Check Paper and Catppuccin at minimum.
- Put a representative illustration next to the opening question. Draw real
  relationships such as branching dependencies, a spatial layout or a timeline.
  Avoid repeating the same three boxes across unrelated subjects.
- Let the reader change an input, compare alternatives or trace a failure.
  Show the changed outcome in the diagram or table. Native named details groups
  with CSS :has() work in both modes. Keep the explanation inside each choice
  for readers without selector support. Theme selection alone does not count.
- Include a captioned evidence table. Use meaningful units, denominators and
  labels for charts. If the source has no numbers, compare conditions, evidence
  and consequences qualitatively. Keep invented examples explicitly labeled.
- Inspect the rendered composition, test each state with a keyboard and record
  any unresolved limitations. Structural audit flags only identify candidates.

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
The sanitizer removes scripts, SVG, forms and inline style attributes. A class
or text match alone cannot prove visibility. Never relax the sandbox to repair a
guide. Report untested modes and defer a pass if essential checks are missing.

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
