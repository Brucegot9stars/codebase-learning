# Cross-Review Protocol

Use the review depth selected in [SKILL.md](../SKILL.md). Deep study covers all seven perspectives by default. Survey verifies material claims and uses perspectives 1 and 7 for requested independent review. For Focused topic, choose the perspectives that cover the questions and material risks. An explicit `review-lite` request permits reduced depth. Record omitted coverage and the uncertainties it leaves.

## Review rounds

| Round | Primary reviewer | Independent challenger |
|---|---|---|
| 1 | Scope and structure | Lifecycle and reachability |
| 2 | Architecture and call flows | Dependency and diagram consistency |
| 3 | Learning value and design patterns | Algorithms and complexity |
| 4 | Performance hypotheses | Resource use and measurement evidence |
| 5 | Observability and operations | Debugging and cost accounting |
| 6 | Correctness, security, and quality | Failure modes and testing |
| 7 | Evidence and editorial quality | Final factual cross-check |

## Run a review

1. Give each reviewer a bounded question, the target revision, relevant report sections, and source paths. Ask for findings with evidence, severity, impact, and proposed corrections. Keep initial returns independent.
2. Group perspectives that need the same evidence, for example architecture with structural reachability. When available and permitted, use an independent reviewer for material disputes, hard-to-confirm dynamic paths, or high-impact conclusions. Honor an explicit request for independent review. Use bounded self-review for routine checks and when delegation is unavailable. Label the actual method and reviewer identity. Record a perspective as inapplicable only with the reason.
3. Resolve disagreements against source or recorded runtime evidence before delivering. Seek an additional challenger when independent findings still conflict on a material issue or when the user requested one.
4. For saved reports, record the revision, review depth, round, roles, reviewer returns or unavailability, findings, accepted or rejected corrections and rationale, verification, and unresolved items in `review-log.md`. In chat, mention meaningful unresolved points and any review limitation that affects the conclusion. List review coverage when the user requests it.
5. Finish by checking source paths, evidence IDs when applicable, lifecycle and reachability, version and worktree scope, and sensitive data redaction. Include the method and coverage for each perspective in a saved review log.

Review verifies the report against the inspected evidence. Claims about runtime behavior still require relevant runtime observations.
