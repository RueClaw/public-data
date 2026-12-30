# Adaptation of Agentic AI: A Survey of Post-Training, Memory, and Skills

- **Source:** [Pengcheng Jiang et al., arXiv:2512.16301v3](https://arxiv.org/abs/2512.16301v3), 2026-03-09
- **License:** CC BY 4.0
- **Reviewed:** 2026-04-03 · **Updated:** 2026-12-30
- **Rating:** 🔥🔥🔥🔥🔥 — foundational framework for agent architecture
- [Interactive field guide](adaptation-agentic-ai.html)

## Verdict

Use this survey when an agent fails and the team needs to decide which component to train. Its strongest contribution is a vocabulary for specifying an experiment. A paradigm label alone gives no estimate of the improvement or cost on your workload.

## One wrong answer, four experiments

Suppose a support agent retrieves an expired policy and says customers have 30 days to return an item. The current policy says 14. Start with the parameter or artifact that will change. The second question depends on that choice, as [section 3](https://arxiv.org/html/2512.16301v3#S3) makes clear.

| Target | Training signal | Illustrative intervention |
|---|---|---|
| A1 · agent | Result of executing a tool call | Reward queries that retrieve the current policy. |
| A2 · agent | Quality of the agent’s output | Score the answer against the 14-day reference and train the agent on that score. |
| T1 · tool | Data independent of this agent | Train a retriever on editor-labeled question and document pairs. |
| T2 · tool | Supervision from agent outputs | Freeze the agent and tune a reranker using which passages led it to correct answers. |

[Section 4](https://arxiv.org/html/2512.16301v3#S4) distinguishes A1 and A2 by the object being evaluated. Both can use automatic checks. A1 can reward a good search even when the agent misreads the result. A2 can reward a lucky guess. Record the retrieved revision alongside the answer to catch both errors.

[Section 5](https://arxiv.org/html/2512.16301v3#S5) distinguishes T1 and T2 by where supervision comes from. A retriever can occupy either role. Simply logging a transcript establishes neither a learning objective nor a useful memory update. If the correct policy is absent from the index, fix coverage before training a reranker.

## What the evidence supports

The authors compare published approaches and evaluation practices across domains. [Section 7](https://arxiv.org/html/2512.16301v3#S7) separates signal quality, changes over time and system performance. That distinction matters when comparing studies with different task sets and tool budgets. [Section 9](https://arxiv.org/html/2512.16301v3#S9) treats joint adaptation as an open problem. Changing both components together makes attribution difficult.

For a first test, hold the questions and model fixed. Replay each question with the original passage and with the current policy supplied directly. If the answer improves only with the replacement, inspect retrieval. If it stays wrong, inspect how the model uses the passage. Repeat on unseen policies to detect memorization. This diagnostic cannot establish a training gain.

## Update notes · 2026-12-30

Checked the public v3 abstract, license and full-text framework against the April review. The earlier review did not pin a revision, so a change in the paper cannot be inferred. Retained the rating, corrected the signal distinction and removed the unsupported claim that verifiable rewards universally outperform other approaches. Added the worked example and field guide. This is a reading of the survey. No training runs or cited benchmarks were reproduced.
