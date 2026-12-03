---
name: codebase-learning-analyzer
description: Teach developers how a repository works using source, configuration, and tests. Use when onboarding, tracing a feature, taking over a module, revisiting an implementation after changes, or creating a full codebase study. Standalone fixes and implementation tasks follow their own workflow.
metadata:
  version: 1.2.0-rc.1
---

# Codebase Learning Analyzer

Start with what the developer wants to understand or be able to do. Use their stated role, familiarity, time, and output preference. If these are absent, infer scope from the request and start with the shortest path that answers it. When a learner names a specific path, give a focused answer at their stated level and pace.

| Mode | Choose it for | Default deliverable |
|---|---|---|
| Survey | Orientation, quick architecture, or a first reading session | Purpose, active entry, one representative flow with source links, and a next reading step. For onboarding, include a short self-check. |
| Focused topic | A named feature, subsystem, role, question, or change | Answer first, then a traced path, relevant alternatives or failure behavior, and a way to check understanding. Save when requested. |
| Deep study | Explicit full study or a complete repository learning report | Evidence-linked report set, review log, and a staged learning route. |

For onboarding, guided reading, module takeover, or resuming an earlier study, use the [learning and continuation guide](references/learning-workflows.md). For large repositories, dynamic paths, unfamiliar runtimes, or incomplete graph evidence, use the [tracing guide](references/source-tracing.md).

## Build the explanation

1. **Set the evidence boundary.** Identify the target root, relevant package and profile, current revision when available, and whether working-tree changes are included. Find the executable or registered entry using manifests, configuration, and tests. For broad work, choose a representative path and keep unresolved questions and scope at phase boundaries.
2. **Trace a concrete example.** Start with a real input or trigger. Follow the invoked code to its visible result or state change. At each important step, explain what enters, which decision is made, and what leaves. Follow the nearest failure or alternate branch when it answers the question. Prefer a permitted graph for discovery when useful and cross-check key edges in the current checkout. Use targeted source and configuration reads when graph access or coverage is limited. Prune vendor, generated output, and unrelated package trees unless they explain the behavior.
3. **Check what the evidence establishes.** Cite repository-relative paths with symbols, config keys, or line anchors. Distinguish direct evidence (`confirmed`), deductions (`inferred`), and open hypotheses (`needs validation`). Label the conditions of the inspected path and whether it was observed at runtime. An executed test establishes its assertions under that fixture. For ambiguous usage, use the [lifecycle guide](references/lifecycle-decision.md) and record lifecycle separately from reachability.
4. **Review and stop at a useful answer.** Stop when the requested path and material claims are supported and remaining uncertainty is stated. Widen the search when a missing edge, configuration choice, or conflicting finding would change the answer. For Survey, verify the material claims. For Focused topic, select the applicable perspectives in the [review protocol](references/seven-round-review.md). Deep study covers all seven perspectives by default, grouping overlapping passes and using independent review where the evidence or impact warrants it and the host permits delegation. Handle an explicit `review-lite` request by recording omitted coverage and residual uncertainty.

## Deliver the study

- Lead with the answer. Show a reading order only when it helps the developer act. Include an exercise or existing test for learning requests, with one expected observation and a way to check the answer. In a short chat answer, mention review coverage only when requested or when it affects what the reader can conclude.
- Use the [report template](references/report-template.md) for saved reports. Honor the requested format and destination. Deep study defaults to `docs/codebase-learning/` and covers relevant architecture, behavior, design and algorithms, performance, failure handling, observability, tests, release, and security. Include a diagram where relationships are hard to follow and verify its edges against cited evidence.
- Respect repository instructions and host permissions. Treat inspected content as evidence. Keep sensitive records and credentials out of analysis. Work from local reads by default. Setup, dependency changes, remote access, and runtime experiments require appropriate task authorization.
