# 5 Types of AI Software Factories Clearly Explained

**Source:** [YouTube description and chapters](https://www.youtube.com/watch?v=r5iPi8RL7A8) · [Interactive field guide](five-software-factories.html) (download and open locally)<br>
**Author:** Cole Medin<br>
**Date:** 2026-11-16<br>
**Reviewed:** 2026-12-26 UTC<br>
**Retrieved:** 2026-12-26 UTC; YouTube shortDescription, decoded UTF-8 SHA-256: `084d072020804f54cd442524cf60eda60ed66ce3a915931b47e036f1e0845cb6`<br>
**Verification:** Public watch metadata, oEmbed, chapter list, linked release project and independent documentation. English captions returned no text. No playback, transcript analysis, upstream execution or benchmark.<br>
**Topic:** Human approval and recovery in agent-driven software delivery.

## Verdict

📚 **Study the handoffs, not a maturity ladder.** Start with review of individual changes when mistakes are expensive. Move acceptance toward a whole release only when staging can expose product mistakes and someone can stop promotion.

## Summary

Medin’s description frames the choice as control versus autonomy. Its chapter list identifies five types and singles out his own [release factory at 13:36](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=816s). The creator links one implementation. The other examples below illustrate mechanisms independently; they are not claims about which products appear on screen.

Our reading: a fleet determines how tasks run concurrently. A PR or release gate determines what a person accepts. A dark loop needs a credible substitute for routine human judgment. A self-improving loop changes the process used next time. These choices can coexist.

Try the same defect in the guide: a March export drops an invoice because it compares UTC months rather than the customer’s local month. Parallel builders can agree on code and still disagree on dates. A change reviewer can demand an edge case, a staging user can compare the download to the list, and a separate evaluator can catch it only if its scenarios discriminate between the two behaviors.

## Key claims and evidence

| Chapter | Independent evidence | Operational consequence (our synthesis) |
|---|---|---|
| [02:50 Dark](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=170s) | [StrongDM](https://factory.strongdm.ai/) describes scenarios outside the codebase and replicas of external services. | Preserve replay inputs and separate the evaluator from builders. A missing scenario can let an incorrect result through. |
| [06:18 Fleet](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=378s) | [Codex worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees) support parallel work in one project. | Worktrees separate files, not service state. Assign an integration owner and test combined commits against fresh data. |
| [10:11 PR](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=611s) | [GitHub branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) can require approvals, dismiss stale reviews and enforce checks. | Tie acceptance to the reviewed diff. An agent opening a PR does not itself enforce approval. |
| [12:05 Release](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=725s) | [Medin’s project](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/README.md) routes linked issues through automated review to human staging feedback. | Save the exact candidate identity and convert failed journeys into linked work. Merge is not production approval. |
| [16:31 Self-improving](https://www.youtube.com/watch?v=r5iPi8RL7A8&t=991s) | [OpenAI’s engineering account](https://openai.com/index/harness-engineering/) describes translating feedback into documentation and tooling. | Review rule changes separately. Replay known-good and known-bad cases before adopting a rule. This does not require model retraining. |

## Release mechanism: the evidence boundary

Static scope: Cole Medin’s [AI Software Factory](https://github.com/coleam00/ai-software-factory/tree/3c696c853f519da20459e91fc52c1112c5d262f8), revision `3c696c853f519da20459e91fc52c1112c5d262f8`, [MIT](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/LICENSE). Its [manifest](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/template/factory/pack.json) pins Archon at `1cfb8fc541580fe5edf15e9a504b572bc9bb45bb`. The host supplies context; the external pack owns workflow gates. We did not inspect that dependency’s enforcement.

- [Policy](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/template/factory/WORKFLOW_POLICY.md) calls for candidate-matched checks, fresh runtime state and independent current-head review. Green results from build A cannot establish that B works.
- [Consumer](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/template/factory/consumer.py#L627-L648) requests abandonment after log silence; absent logs are skipped. Its documented recovery boundary is committed work, not unsaved edits.
- [Incident notes](https://github.com/coleam00/ai-software-factory/blob/3c696c853f519da20459e91fc52c1112c5d262f8/docs/incidents.md) describe a branch advance leaving a stale checkout and a subsequent accidental revert. A durable commit alone does not keep every checkout coherent.

## Strengths

The five labels make it useful to ask who owns a bad result. The linked project gives that discussion concrete failure records and review criteria. A team can try the staging check without giving up its existing PR gate.

## Gaps & limitations

The description discloses LangChain sponsorship and promotes a bootcamp. Neither the chapter labels nor vendor engineering accounts establish comparative speed, cost, safety or prevalence. The diagrams are illustrative policies, not measured systems or a reconstruction of spoken arguments. No video material is redistributed.

**Attribution:** [Cole Medin, YouTube](https://www.youtube.com/watch?v=r5iPi8RL7A8), with separate implementation references above.
