# Seven-Round Cross-Review Protocol

Run this protocol after the first complete report. It is a quality gate, not a request for seven cosmetic rewrites. Use multiple independent sub-agents by default: **at least two independent reviewer agents per round** when the environment supports sub-agents. Assign reviewers the same bounded round scope but keep their findings hidden from one another until the lead agent reconciles the round. If sub-agents are unavailable, the lead agent performs seven independent passes with distinct reviewer roles and records that fallback; it must not present one self-review as multiple agents.

Depth is selected once at planning time per `SKILL.md` ("Review depth"): Deep study runs all seven rounds; Focused topic runs rounds 2, 4, 5, 6, 7; Survey runs rounds 1 and 7. A further reduction requires an explicit `review-lite` request and MUST be logged as a downgrade with its reason, omitted rounds, and confidence limit. Never silently skip a round and never describe an abbreviated review as full.


## Seven-round execution matrix

Each round has a primary role and a second independent challenger. The challenger may use a different emphasis, but must inspect the same relevant artifacts and evidence boundary.

| Round | Primary reviewer | Independent challenger |
|---|---|---|
| 1 | Scope and structure | Repository lifecycle/reachability |
| 2 | Architecture and flow | Dependency and diagram consistency |
| 3 | Learning value | Algorithm/complexity correctness |
| 4 | Performance | Resource and measurement skeptic |
| 5 | Observability and operations | Debuggability and cost-accounting skeptic |
| 6 | Risk, security and quality | Failure-mode and test-coverage reviewer |
| 7 | Evidence and editorial | Final adversarial fact-checker |

The lead agent must collect both reports independently, reconcile conflicts against source evidence, merge accepted corrections, and only then advance to the next row.


1. **Scope and structure reviewer** — verify the repository overview, selected scope, excluded directories, entry points, and task plan. Look for conclusions based only on file existence.
2. **Architecture and flow reviewer** — verify module boundaries, dependency direction, startup and core-flow traces, diagrams, and active versus legacy paths.
3. **Learning-value reviewer** — verify design patterns, programming paradigms, implementation details, data structures, algorithms, complexity, and the recommended reading route.
4. **Performance reviewer** — distinguish measurements from hypotheses; inspect CPU, memory, I/O, network, database, caching, batching, concurrency, retries, and validation experiments.
5. **Observability and operations reviewer** — trace logs, levels, debug switches, IDs, metrics, cost/usage accounting, duration spans, dumps, stack traces, dashboards, redaction, and failure behavior.
6. **Risk reviewer** — inspect pitfalls, correctness, security, configuration, testing, release quality, dependency risks, and missing evidence. Check for secrets or sensitive data in the report.
7. **Evidence and editorial reviewer** — verify every material claim has a resolvable evidence ID, lifecycle status, confidence, and validation note; remove duplication, unsupported certainty, and stale paths.

## Per-round contract

For each round, create a record in `review-log.md` containing:

- round number and role pair (primary reviewer plus independent challenger)
- `reviewed_commit` (git SHA or `unknown`) and the selected review depth, so the review is reproducible
- reviewer identities, model/agent labels when available, and independent-return status
- scope inspected and artifacts reviewed
- findings from each reviewer kept separate before reconciliation
- findings with severity (`blocker`, `major`, `minor`, `accepted`) and evidence
- conflict-resolution decision, the reason for accepting or rejecting each side, and the source evidence used by the lead agent
- accepted corrections and rejected suggestions with reasons
- files changed
- verification performed
- remaining issues and owner for the next round

The lead agent applies accepted corrections before starting the next round. A review may find no issues, but it still needs two independent reports (or an explicit unavailable marker) and evidence of what was checked. A round is complete only when both reviewer outcomes are recorded, conflicts are resolved, corrections are merged or explicitly rejected with a reason, and the lead agent signs off. After round seven, perform a final path/evidence/link/redaction check and record the result.

## Independence and correction rules

- Use bounded assignments and provide the reviewer the relevant report sections plus evidence paths; do not prime it with the expected conclusion.
- Do not allow one sub-agent to silently overwrite another's findings. The lead agent resolves conflicts against repository evidence.
- Never “fix” a report by deleting an inconvenient finding without recording why the evidence no longer supports it.
- Lifecycle disputes must preserve both reachability and deprecation evidence. Dynamic loading, reflection, plugin discovery, external consumers, generated code, and compatibility contracts require an `uncertain` label unless verified.
- Review completion does not prove runtime correctness or performance; it proves that the report's claims, scope, uncertainty, and evidence were cross-checked.
