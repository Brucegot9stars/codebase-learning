# Codebase Learning Report Template

Use this as a structure, not as a reason to invent content. Remove sections that have no relevance and explicitly say when a requested area has no implementation evidence.

## Report sets

A saved Survey or Focused topic can be a single document. Cite evidence inline and include the scope there. Use evidence IDs and a separate index when delivering a report set. For a Deep study report set, use `00-summary.md`, the applicable numbered topic reports, `analysis-plan.md`, `evidence-index.md`, `code-lifecycle.md`, and `review-log.md`. Add diagrams where relevant. Use `docs/codebase-learning/` unless a different path was requested. If working-tree changes were included, note this in the scope so the analyzed commit is not mistaken for an exact snapshot.

## `00-summary.md`

Start the file with this front matter so a reader can tell whether the report is stale:

```yaml
---
analyzed_commit: <git commit SHA or "unknown">
skill_version: <version from SKILL.md>
generated_at: <ISO 8601 timestamp>
worktree: <clean | changes included | changes excluded | unknown>
---
```

1. **一句话结论**
2. **项目做什么**
3. **最值得学习的 3–7 个点**
4. **最值得警惕的 3–7 个风险**
5. **架构速览**
6. **关键运行链路**
7. **可观测性速览**（与学习目标相关时）
8. **推荐阅读顺序与下一步**（入口、要看的现象和自测）
9. **需要运行验证的假设**
10. **报告范围和限制**

## Topic document structure

For each topic document, adapt the structure below. Omit the Evidence ID column for a standalone brief.

```markdown
# 标题

## 结论先行

## 关键发现

| 结论 | Evidence ID | 证据 | 为什么值得学习/关注 | 置信度 | 如何验证 |
|---|---|---|---|---|---|

In a report set, give every material finding an `Evidence ID` (for example `E-012`) that resolves to a row in `evidence-index.md`. In a standalone brief, use an inline source anchor.

## 逐项分析

### 发现：...
- **代码证据**：`path/to/file:Symbol` (line/range if available)
- **机制**：
- **设计动机或推断**：
- **优点**：
- **代价/边界**：
- **学习要点**：
- **验证或改进实验**：

## 未发现或待确认

## 小结
```

## Topic-specific prompts

### Architecture
Include module map, dependency direction, startup flow, core flow, persistence/external boundaries, and architecture diagrams.

### Design patterns
Name the pattern only when the structure supports it. Show participants, concrete symbols, intent, trade-offs, and alternatives.

### Data structures and algorithms
For each item give operation, invariant, complexity, memory behavior, and why this structure fits the workload.

### Performance
Distinguish static risk from measured fact. Cover hot path, likely bottleneck, resource lifecycle, expected impact, metric/profile needed, and safe experiment.

### Pitfalls
State triggering condition, failure mode, blast radius, evidence, mitigation, and regression test or reproduction plan.

### Observability
Trace signal creation from code to sink/panel: event or metric name, level, fields, IDs, timing/cost formula, storage/transport, dashboard consumer, redaction, and failure behavior.

### Testing and quality
Map important behavior to test layers, fixtures/mocks, coverage gaps, CI gates, release checks, and reproducibility.

### Security
Describe trust boundary, input, sensitive asset, control, evidence, exploitability, and validation—not generic security advice.

### Learning roadmap
Group by beginner/intermediate/deep dive. For each item list files, prerequisite concept, exercise, expected observation, and completion signal.

## `evidence-index.md`

Use one row per material claim:

| ID | Report section | Claim | Repository evidence | Evidence anchor | Symbol/section | Lifecycle | Reachability | Confidence | Validation needed |
|---|---|---|---|---|---|---|---|---|---|
| E-001 | `01-architecture.md` | ... | `src/...` | `src/...#L10-L25` | `...` | active/deprecated/uncertain | active/test-only/generated/unresolved | confirmed/inferred/needs validation | ... |

`Lifecycle` and `Reachability` are independent dimensions. Lifecycle records deprecation state; reachability records whether current code paths can reach the symbol. Deprecated code can be reachable, and code with no static callers can still be loaded through reflection, plugins, configuration, or external consumers. Use `unresolved` for reachability when dynamic paths cannot be ruled out.

Rules:

- Evidence paths must be repository-relative and reproducible. Use a single literal file path in the `Evidence anchor` cell, optionally followed by `#Lx` or `#Lx-Ly`. Put the stable symbol or config key in its own cell. Cite additional supporting files in the finding or index them separately. For runtime observations, anchor to the relevant source, test, config, or saved observation and describe the execution conditions separately.
- Use a Markdown table whose first column is `ID` or `Evidence ID`. Give each `E-xxx` one row. Every ID referenced by a report section must resolve to that row. The index may contain rows not referenced by a section.
- Prefer symbols, tests, config keys, route names, metric names, and log messages as anchors.
- Never paste secrets or whole sensitive files.
- If a claim is based on absence, record the search scope and tools used; absence is not proof unless the scope is bounded.
- For generated or runtime-derived facts, record the command/tool, environment assumptions, timestamp or commit, and whether the result is reproducible.
- Keep report language portable: use the repository's terminology and explain framework-specific terms on first use.
