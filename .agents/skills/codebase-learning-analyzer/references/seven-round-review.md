# Cross-Review Protocol

Use the review depth selected in [SKILL.md](../SKILL.md). Deep study uses all seven rounds by default. Survey uses rounds 1 and 7 for requested independent review. For Focused topic, choose the rounds that cover the questions and material risks. An explicit `review-lite` request permits reduced depth. Record omitted rounds and the uncertainties they leave.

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
2. In Deep study, assign two independent reviewers per round when the host provides and permits delegation. For lighter work, use reviewer count proportional to scope. If a reviewer cannot be assigned or finish, log the unavailable slot and perform that perspective as lead self-review. Label the actual method and reviewer identity.
3. Compare findings and let reviewers challenge disputed assumptions where it can settle a material issue. Resolve disagreements against source or recorded runtime evidence. Apply accepted corrections before advancing to the next round.
4. For saved reports, record the revision, review depth, round, roles, reviewer returns or unavailability, findings, accepted or rejected corrections and rationale, verification, and unresolved items in `review-log.md`. For a chat answer, summarize review coverage and meaningful unresolved points.
5. Finish by checking source paths, evidence IDs, lifecycle and reachability, version and worktree scope, and sensitive data redaction. Describe which rounds were performed and how each was reviewed.

Review verifies the report against the inspected evidence. Claims about runtime behavior still require relevant runtime observations.
