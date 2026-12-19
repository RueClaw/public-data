# AWS Agent Skills (jhkchan/aws-agent-skills)


**Repo:** https://github.com/jhkchan/aws-agent-skills

**Author:** Jacky Chan; independent community project, not AWS official or endorsed.

**License:** Apache-2.0; retain applicable license and NOTICE attribution when redistributing.

**Reviewed:** 2026-12-19 (UTC)

**Revision:** eeace51bd5dd1db2030729d83eeab988861553aa (commit dated 2026-09-24 UTC). Scope: repository inventory; CLI, evaluation runner/workflow, scorecard corpus, packaging/governance; sampled S3 auditor, orchestrator, catalog and RDS deployer instructions/references.

**Verification:** Static review only. Independently counted committed files and JSON results; no upstream installation, execution, tests, model calls or AWS resources.

**Stack:** Markdown/YAML skill instructions; dependency-free Node.js discovery CLI (Node >=20); Python/PyYAML evaluation harness invoking AWS CLI/Bedrock.

**What it is:** A broad library of AWS CloudOps procedures and routing metadata for skill-aware agents, not a cloud execution sandbox. [README](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/README.md), [package](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/package.json), [license](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/LICENSE), [NOTICE](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/NOTICE).

## Verdict

⚠️ **Interesting — selectively useful reference material, not production-ready autonomous CloudOps.** The breadth and inspectable scorecards are worthwhile. But 250 of 407 committed scorecards have failed assertions, including 126 Grade-A cards; the badges describe rubric scores, not successful workflows. Permission manifests describe the instruction package rather than enforce what an agent does. Use a small, pinned, reviewed subset with external IAM and approval controls; verify service facts against AWS documentation.

## What It Is and Architecture

The catalog routes a natural-language task to a named skill, whose SKILL.md specifies prerequisites, a procedure and literal output labels; deeper material sits in references. The orchestrator tracks Assess → Audit → Prioritize → Remediate and asks the agent to maintain cloudops_state.md. The host runtime supplies file access, CLI tools, AWS credentials and execution policy. This repository does not implement that enforcement layer. [Catalog](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/skill-catalog/SKILL.md), [orchestrator](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/aws-orchestrator/SKILL.md).

The CLI performs local discovery, keyword routing and lightweight metadata validation. Its npm package ships the CLI and compact index, not the skill corpus; list/route/status can therefore work from catalog metadata without downloading or installing a skill. validate checks selected fields rather than applying the full JSON schema or verifying manifests. The reviewed entry point has no network-fetch, shell-execution or install operation. No package dependencies or lifecycle scripts are declared. [CLI](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/cli/bin/cli.js), [package](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/package.json).

## Evidence: Grades Are Not Pass Rates

Independent parsing of all committed eval/scorecards/*.json at the pinned revision produced:

| Evidence | Count | Interpretation |
|---|---:|---|
| SKILL.md files / USF manifests | 410 / 410 | Inventory agrees with headline coverage |
| Committed scorecards | 407 | Not all 410 skills have scorecards |
| Rubric grades | 240 A / 167 B | Agrees with README |
| Cards with assertions_passed=false | 250 / 407 | At least one test case failed |
| Grade-A cards with failed assertions | 126 / 240 | A grade is not an assertion-pass gate |
| Passing / failing cases | 1,441 / 650 (2,091 total) | Counts are test cases, not individual keyword checks |
| Committed impact-report JSON files | 0 | No committed with/without-skill delta results found |

Sources: [scorecard corpus](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/scorecards), [scorecard construction](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L194-L224), [impact harness](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/impact_eval.py). These are artifact observations, not reproduced model outcomes; keyword failures do not by themselves establish dangerous AWS behavior.

The runner sends skill text plus references and fixture input to Bedrock Converse, reads text, checks case-sensitive required/forbidden substrings, and asks a separate model to grade eight dimensions. It is a text-response evaluation, not an AWS tool-use loop: no tool configuration or infrastructure execution is supplied in this request. Loading all first-level reference files also differs from testing a host's actual progressive-disclosure behavior. [Runner](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L291-L370), [assertions](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L107-L149), [judge rubric](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/judge_prompt.txt).

Three judge calls and per-dimension medians are implemented, but unsuccessful judge calls can be skipped and remaining results used. The 407 cards do not record judge_runs; the common schema also lacks source commit/hash, evaluation timestamp and individual raw target outputs. Consequently, committed grades do not establish three successful judge runs per card or bind those outcomes to the exact current instruction bytes. The rubric's Knowledge Delta score is a judge opinion, not a measured no-skill baseline. [Median path](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L567-L638), [scorecard schema](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L194-L224).


**Concrete example:** rds-instance-deployer scores 108/120, Grade A, while assertions_passed is false: four passing cases and one failing case. This is candid evidence worth inspecting, but not a deployment acceptance certificate. [RDS scorecard](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/scorecards/rds-instance-deployer.json).

## CI and Maturity

The checked workflow's assertion-only mode validates fixture structure and required assertion fields without executing the target model or checking current model outputs. Its coverage job only warns about missing eval directories; it also warns when an evals directory exists, even alongside eval. The workflow does not run the repository's Python test suite, manifest verification or the full judge. Tests exist and were read selectively, but were not run for this review. [Workflow](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/.github/workflows/eval.yml), [CI-mode implementation](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L493-L565), [test example](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/tests/test_eval_workflow.py).

Public GitHub metadata retrieved 2026-12-19 showed 4 stars, 0 forks, 0 open issues, creation on 2026-08-04, last push 2026-09-24, and release v0.1.0 on 2026-09-08. These are maturity context, not quality measurements. npm metadata declares 0.1.0 while plugin metadata declares 1.0.0; a plugin version is not independent proof of operational maturity. The maintenance document proposes quarterly freshness and impact reviews, but its visible freshness log has one initial entry. [Metadata](https://api.github.com/repos/jhkchan/aws-agent-skills), [releases](https://github.com/jhkchan/aws-agent-skills/releases), [maintenance](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/MAINTENANCE.md), [plugin](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/.claude-plugin/plugin.json).

## Permissions, Destructive Actions and Cost

The manifests uniformly declare no writes, no network egress, no shell and read_file only. Governance explicitly treats these as package capabilities and AWS CLI operations as runtime-mediated effects; deployers receive elevated risk tiers. That distinction is honest in the detailed docs but easy to miss in a security badge. The orchestrator's instruction to create a state file illustrates why a read-only package declaration is not a read-only agent guarantee. No corresponding runtime policy enforcement appears in the reviewed CLI. [Governance](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/SKILL_GOVERNANCE.md), [orchestrator manifest](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/aws-orchestrator/skill.usf.yaml), [orchestrator instructions](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/aws-orchestrator/SKILL.md).

S3 remediation includes account/resource checks and policy/ACL backups, a useful pattern. However its write-open emergency branch instructs immediate Block Public Access changes before full forensic capture. Such a change can interrupt intended access and should not override the operator's approval policy. RDS guidance includes deletion protection, backups, maintenance-window warnings and cost/capacity discussion, but there is no repository-wide executable approval gate, spend ceiling, rollback transaction or resource cleanup controller. These must live in the host/IAM/workflow, not in a prompt's NEVER list. [S3 preflight](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/s3-public-access-auditor/SKILL.md#pre-flight-safety-checks-run-before-any-remediation-cli), [RDS procedure](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/rds-instance-deployer/SKILL.md).


**Verified freshness counterexample:** the RDS skill says Serverless v2 does not pause to zero. AWS's current documentation explicitly supports zero-ACU automatic pause/resume for supported engine versions. This can change a low-usage database cost recommendation. It is one checked discrepancy, not an exhaustive audit of 410 skills. [Pinned skill](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/rds-instance-deployer/SKILL.md#step-8--aurora-specific-features-serverless-v2-global-database-backtrack), [AWS documentation](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html).

## Credentials, Privacy and Provenance

The discovery CLI reads local metadata, not AWS credentials. Live operation is delegated to the host AWS CLI identity; full evaluation uses an AWS profile and sends skill/fixture text to Bedrock, incurring model usage. Production account inventories, policy documents, logs and the orchestrator state file may contain sensitive operational information. Use short-lived scoped credentials and approved model/data handling; do not paste secrets into prompts or treat a network-deny package declaration as a guarantee against host-mediated disclosure. These are deployment precautions, not a claim of observed credential theft. [CLI](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/cli/bin/cli.js), [Bedrock invocation](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/eval/run_eval.py#L329-L370), [state instructions](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/aws-orchestrator/SKILL.md).

410 manifests contain signature fields; governance explains publisher identity attribution and explicitly says signature verification is not a safety verdict. This review did not execute verification, independently reproduce AST10 scanning, inspect cryptographic weaknesses, or establish runtime enforcement from the signed metadata. The cited scanner is another project under the same owner, not evidence of an external third-party audit. [Manifest example](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/skills/rds-instance-deployer/skill.usf.yaml), [governance](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/SKILL_GOVERNANCE.md).

## Installation and Operational Fit

There is no server to self-host. Options include per-skill copying, external @skills tooling, and a Claude marketplace with a two-skill router or full library. The README warns against installing the full corpus because of context cost; its token estimates are upstream measurements, not independently reproduced here. The router is discovery, not a guarantee that every host automatically fetches and correctly loads referenced skills. External installer behavior was not executed or audited. Prefer a pinned small subset with its reference files, compare upgrades, and review generated changes before execution. [Install documentation](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/README.md#install), [marketplace](https://github.com/jhkchan/aws-agent-skills/blob/eeace51bd5dd1db2030729d83eeab988861553aa/.claude-plugin/marketplace.json).

## Comparison

| Need | Better starting point | Tradeoff |
|---|---|---|
| Portable, inspectable AWS procedure prompts | This library, selectively | Broad coverage; correctness and enforcement remain operator responsibilities |
| AWS documentation/tool access through MCP | [AWS Labs MCP](https://github.com/awslabs/mcp) | Tool-server integration rather than a prompt catalog; evaluate each server's permissions and execution surface |
| Repeatable policy-as-code filtering/actions | [Cloud Custodian](https://github.com/cloud-custodian/cloud-custodian) | Explicit YAML policies and executable resource actions rather than LLM rubric grades; still requires scoped credentials and change controls |
| Current service limits and feature support | [Official Aurora documentation](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html) | Authoritative service-specific reference, not a cross-service agent workflow |

## Verification and Limitations

Public source accessibility, canonical deduplication, exact revision, inventory counts and all committed JSON scorecards were checked independently. Representative code and instructions were read, not every service claim. No upstream code, tests, installers, cloud commands, accounts or paid providers were used. No model outcomes, signature verification, scanner results or multi-runtime integration were reproduced. No private source material is included. The accompanying guide is a decision aid, not executable cloud automation. Publication checks covered standalone and sanitized rendering in Paper and Catppuccin at 390px and 1440px, normal/reduced motion, standalone scripts on/off and sanitized scripts off (24 combinations). Keyboard-operated scenario controls, theme changes, actual colors, visible Key points and lack of horizontal overflow were checked; phone screenshots were inspected. The guide uses only the trusted template JavaScript.


**Attribution:** Jacky Chan / jhkchan/aws-agent-skills, Apache-2.0. Original review and analysis; no upstream implementation extracted.
