# DESIGN — Codebase Learning Analyzer 工具完善

> 阶段：设计方案（待用户确认后进入开发）
> 分析依据：`01-analysis-lead.md`、`02-analysis-consensus.md`
> 版本策略：当前 v1.0.3。按 `docs/versioning.md`，本次改动**至少是 MINOR（1.1.0）**：新增校验脚本、报告字段（Evidence ID / Reachability）属对外接口增量。若 B-5 采纳模式绑定审阅，则涉及"输出契约/调用行为"变化，需评估是否 MAJOR。

---

## 1. 需求确认（M-S-C）

| 优先级 | 需求 | 验收标准 |
|---|---|---|
| **M（Must）** | 消除 4 个 blocker：安装退出码、本地安装命令、校验脚本缺失、证据链断裂 | 隔离实测通过；CI 能拦截回归 |
| **M（Must）** | CI 与文档给出唯一、可执行、可移植的校验入口 | 单条命令在任何平台可运行，不依赖个人路径 |
| **S（Should）** | 两端安装脚本行为对齐 + 版本正则统一 + commit ref 支持 | Windows/Linux 同命令同结果；tag/branch/commit 均可安装 |
| **S（Should）** | 生命周期判定操作化、预算与检查点规则、安全扫描修正 | 有可查的决策表与 CI 检测 |
| **C（Could）** | 外部借鉴条目落地（调研完成后补充） | 不引入新 blocker |
| **明确不做** | 见 `02-analysis-consensus.md` 第六节 YAGNI | — |

**待用户确认的关键项**（见文末"人工确认点"）：修复范围、版本策略、B-5 审阅深度方案。

---

## 2. 技术选型与备选方案

### 2.1 校验脚本的语言与形态

| 方案 | 描述 | 优点 | 缺点 |
|---|---|---|---|
| **A. 纯 Python 单文件（推荐）** | `scripts/validate_skill.py`，仅用标准库，无依赖 | 跨平台、CI 已有 Python 环境、可移植、易测 | 需维护解析逻辑 |
| B. Shell + PowerShell 双脚本 | 沿用现有安装脚本模式 | 无新语言依赖 | 双份逻辑必然漂移（正是 M-3 的成因）；Windows 需额外处理 |
| C. GitHub Action 内联脚本 | 继续写在 `validate.yml` | 零文件 | 本地不可运行 → 重蹈 B-3 覆辙 |

**裁决：A。** 理由：B 会复制 M-3 的不对称问题；C 会复制 B-3 的"只有 CI 能跑"问题。Python 标准库无需依赖锁定，符合专家规范。

### 2.2 校验脚本的职责边界

| 方案 | 描述 | 取舍 |
|---|---|---|
| A. 只校验静态结构 | frontmatter、文件存在、链接、版本一致性 | 简单，但无法拦截 B-1/B-2 |
| **B. 结构 + 安装冒烟（推荐）** | 结构校验 + 在临时目录跑 install（sh 或 ps1）+ 断言退出码 0 | 能拦截 B-1/B-2/B-3/M-1，代价是脚本稍复杂 |
| C. 全链路报告校验 | 再跑一次完整分析并核对证据 ID | 成本过高，且属目标仓库行为，越界 |

**裁决：B。** 分层：`validate_skill.py` 主命令做静态校验；`--smoke` 子命令做安装冒烟；CI 两者都跑。

### 2.3 安装脚本修复策略

| 方案 | 描述 | 取舍 |
|---|---|---|
| A. 逐处打补丁 | 分别修 exit code、`--source .`、symlink、前缀检查 | 改动小，但两端仍可能再次漂移 |
| **B. 抽取共享契约文档 + 逐处对齐（推荐）** | 新增 `docs/install-contract.md` 定义两端必须一致的行为矩阵，逐项对齐并加冒烟测试 | 新增一份文档，但把 M-3 的根因（无契约）固化解决 |

**裁决：B。** commit ref 支持采用 `git init + git fetch --depth 1 origin <ref> + git checkout FETCH_HEAD`（实测 `git clone --branch <sha>` rc=128，见 `01-analysis-lead.md`）。

### 2.4 B-5 审阅深度（**需用户决策**）

| 方案 | 描述 | 影响 |
|---|---|---|
| A. 模式绑定矩阵 | Survey 显式跳过七轮；Focused 跑相关轮次；Deep 全量七轮 | 破坏 `versioning.md`「不降低七轮审阅要求」与 `CONTRIBUTING.md:26`；需升 MAJOR 或同步改契约 |
| B. 自适应 + 降级标记 | 保留七轮默认；小仓库允许显式 `--review-lite` 并在报告标注降级 | 向后兼容（MINOR），但七轮仍是默认成本 |
| C. 不动流程，仅补文档说明 | 明确七轮适用于 Deep，Survey 不需要 | 零代码改动，但规则仍模糊 |

**架构师倾向 B；红队与 Lead 认为 A 更诚实。裁决权交用户。**

---

## 3. 数据模型 / 契约变更

### 3.1 证据链契约（B-4）

`references/report-template.md` 的 topic 表格新增 `Evidence ID` 列；`evidence-index.md` 新增 `Reachability` 列并明确 `Lifecycle` 与 `Reachability` 是两个维度。

```
topic 表格：| 结论 | Evidence ID | 证据 | 为什么值得学习/关注 | 置信度 | 如何验证 |
evidence-index：| ID | Report section | Claim | Repository evidence | Symbol/section | Lifecycle | Reachability | Confidence | Validation needed |
```

`validate_skill.py` 校验：报告中出现的每个 `E-xxx` 必须在 `evidence-index.md` 有对应行；反向不强制（索引可含未引用证据）。

### 3.2 校验脚本接口

```text
validate_skill.py [--skill PATH] [--smoke] [--smoke-shell bash|powershell]
  退出码 0 = 通过；1 = 校验失败；2 = 参数/环境错误
  输出：人类可读的 PASS/FAIL 列表 + 失败项的文件:行号
```

默认 `--skill` 为 `.agents/skills/codebase-learning-analyzer`；`--smoke` 在临时目录安装并断言退出码 0、目录结构正确、无残留。

### 3.3 安装脚本契约（新增 `docs/install-contract.md`）

统一两端必须一致的行为矩阵：参数校验顺序、source/dest 重叠判定（双向前缀）、symlink 拒绝、backup 命名与回滚、退出码 0/1/2 语义、版本正则（含 prerelease 与 commit ref）。

---

## 4. 改动文件清单（预测）

| 文件 | 改动 | 优先级 |
|---|---|---|
| `scripts/validate_skill.py` | 新增 | M |
| `scripts/install.sh` | 修 EXIT trap 退出码、`--source .`、symlink/前缀检查、commit ref、版本正则 | M/S |
| `scripts/install.ps1` | 对齐契约、commit ref、版本正则 | S |
| `.github/workflows/validate.yml` | 调用校验脚本（结构 + 冒烟）、修版本断言、修敏感文件名正则 | M |
| `references/report-template.md` | 加 Evidence ID / Reachability 列与规则 | M |
| `SKILL.md` | 证据契约、预算与检查点；B-5 决策后调整审阅规则 | M/S |
| `README.md` | 修结构树、usage 断裂、安装命令、校验入口 | M |
| `CONTRIBUTING.md` | 移除个人路径，指向新校验脚本 | M |
| `docs/installation.md` | 安装命令、校验入口、commit ref 说明 | M |
| `docs/install-contract.md` | 新增 | S |
| `docs/versioning.md` | 按最终版本策略更新 | M |
| `CHANGELOG.md` | Unreleased → 新版本条目 | M |
| `references/lifecycle-decision.md` | 新增（信号矩阵 + 裁定规则） | S |

---

## 5. 验收标准（Definition of Done）

1. `python scripts/validate_skill.py` 在当前仓库退出码 0。
2. `python scripts/validate_skill.py --smoke` 在 Windows（bash + powershell）与 Linux 退出码 0。
3. 隔离副本执行 README 的每条安装命令（本地/远程/tag/commit/升级）均按预期退出码与目录结果。
4. CI 全绿，且**故意注入**以下缺陷时 CI 变红：版本号不匹配、Evidence ID 悬空、删除 reference 文件、`.env.production` 被跟踪。
5. 报告模板产出的示例能通过证据 ID 人工逐条回溯。
6. 无个人路径、无密钥、无临时残留。

---

## 6. 风险预演

| 风险 | 触发条件 | 影响 | 缓解 |
|---|---|---|---|
| 校验脚本误报 | 报告用自定义证据格式 | 阻塞正常分析 | 只校验 `E-xxx` 形式的显式 ID，宽松匹配 |
| 安装冒烟在 CI 无 git 凭据 | 远程 ref 冒烟需网络 | CI 偶发失败 | 冒烟只用 `--source .` 本地路径；远程 ref 用单元级参数校验 |
| 报告 schema 变更破坏旧消费者 | Evidence ID 为新增列 | 旧报告仍有效（新增字段） | MINOR 而非 MAJOR；CHANGELOG 明确 additive |
| B-5 选 A 引发契约争议 | 降低七轮要求 | 质量门槛被质疑 | 报告中显式标注审阅深度与降级理由，可审计 |

---

## 7. 外部借鉴

> 来源：Anthropic 官方 Agent Skills 最佳实践（HTTP 200 已验证）、GitHub `glincker/stacklit` 维护的工具对比页（2026-04-10，第三方测量）、联网调研 Agent 的生态调研（多数链接 curl 200 验证；失效链接已标注）。

### 7.1 相似项目对比（按借鉴价值排序）

| 项目 | 链接 | 解决什么 | 可借鉴点 | 与本 Skill 差异 |
|---|---|---|---|---|
| **OpenWiki (LangChain)** | `github.com/langchain-ai/openwiki` | Agent 维护仓库 wiki，代码变了只重写受影响页面 | **Grounded Claims + 证据版本失效检测**：每条 claim 带 `repo://path#Lx-Ly` 与证据版本；更新前校验，stale 强制复核；sidecar 与正文分离 | 常驻 CLI，本项目一次性 Skill；**证据失效能力本项目缺失** |
| Agent Skills 官方规范 | `platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices` | 规定 frontmatter、渐进式披露、工作流 | `analyze → plan → validate plan → execute → verify` 门控；正文 <500 行；一层引用 | 宿主规范，应直接对齐 |
| Aider repo-map | `aider.chat/docs/repomap.html` | 极小 token 预算掌握仓库骨架 | Tree-sitter + PageRank + 预算内二分选符号；提及符号权重 ×10 | 绑定 Aider；对元编程盲区 |
| Graphify | `github.com/Graphify-Labs/graphify` | Tree-sitter 知识图谱 + Skill/CLI | 边标记 `EXTRACTED` / `INFERRED`（与 confirmed/inferred 同构）；**路径校验** | 侧重符号图 |
| GitDiagram | `gitdiagram.com` | 仓库转交互架构图 | 生成后**校验节点/路径/连通性**再编译 Mermaid | 只产一张图 |
| Knip / vulture | `github.com/webpro-nl/knip` | 死代码检测 | 判 dead 前的固定 guardrails 清单；按置信度分档 | 语言特定；**只抄 checklist 不抄删除** |
| Repomix | `repomix.com` | 仓库打包成 LLM 友好文件 | 输出当一等工件 + Secretlint 密钥检测 + token 计数 | 全量 dump 50k-500k token |
| Stacklit | `github.com/glincker/stacklit/blob/master/docs/COMPARISON.md` | 分类框架 + token 成本量化 | 可提交 artifact + git hook 保鲜优于常驻服务 | 评测文档非方法论 |
| Structurizr / ADR / AGENTS.md | 见调研报告 | 建模 / 决策记录 / agent 入口 | 多视图派生、状态机、跨工具入口 | 目标不同，见 7.4 |

### 7.2 纳入本次改动的实践（已裁决）

| # | 实践 | 来源 | 落地任务 |
|---|---|---|---|
| 1 | 报告 front matter 记 `analyzed_commit` / `skill_version` / `generated_at`；`evidence-index.md` 增加「证据锚点（路径#Lx-Ly）」列（纯记录，不做自动失效闭环） | OpenWiki / 调研 #1/#5/#10 | T3.1 / T3.2（低成本，使报告可判断过期） |
| 2 | 置信度写清判定条件（confirmed=直接源码/运行日志；inferred=有调用链无运行时；needs validation=仅命名/注释推测） | 调研 #5 | T5.2 |
| 3 | dead/unreferenced 固定 guardrails 清单（字符串引用、反射、DI/路由、插件、序列化、测试、配置、CI、外部消费者、feature flag 退役；任一无法排除降 uncertain） | Knip / 调研 #4 | T5.1（合入 lifecycle-decision.md） |
| 4 | Mermaid 图节点路径校验（图中路径/符号必须真实存在，不过不出图；过大按引用次数裁剪） | GitDiagram / Aider / 调研 #3 | T5.2（final consistency pass 规则） |
| 5 | `analysis-plan.md` 生成后加计划校验门控（路径存在、任务有输出与完成条件、依赖不成环） | Anthropic / 调研 #2 | T5.2（SKILL.md 规则文字） |
| 6 | 报告表格列补生命周期维度 + 每节分「已证实事实 / 推断 / 待验证」 | 调研 #8 | T3.1 |
| 7 | `agents/openai.yaml`：description 保持第三人称；`default_prompt` 显式含 `$codebase-learning-analyzer`；`short_description` 收敛到 25–64 字符 | 调研 #9 | T6 |
| 8 | 密钥扫描前置（CI 敏感文件检测 + 报告 redaction） | Repomix / 调研 #4 | T1 / T4.3 |
| 9 | 证据锚点用稳定路径+符号，行号可用时带 `#Lx-Ly` | OpenWiki | T3.1 |
| 10 | 确定性操作用脚本；一层引用；>100 行加 TOC；正斜杠 | 官方规范 | T1 / T5.1 |
| 11 | `review-log.md` 每轮记 `reviewed_commit` 与冲突裁决理由，使审阅可复现 | 调研 #7 | T5.2 |

### 7.3 记录但不做（YAGNI / 目标冲突）

1. **OpenWiki 式证据版本失效检测的完整机制**（sidecar、断点续传、stale 强制复核闭环）——本质是增量重分析能力，与本项目"一次性分析"定位冲突；仅采纳 7.2#1 的元数据记录，不做自动失效检测。
2. **全量 dump**（Repomix/Gitingest/code2prompt）——无跨文件语义、token 成本高。
3. **常驻 MCP / 知识图谱**（Codebase-Memory、Axon、Sourcegraph）——需服务端、不可提交工件。
4. **死代码工具默认"未引用即删除"**——本项目明确不删代码、保留 uncertain。
5. **Structurizr/C4 建模流程**——它不读代码、由人写 DSL，现有 Mermaid 已够。
6. **安装后写 AGENTS.md 入口指针**——需修改目标仓库，越出 Skill 只读边界。
7. **绑定单一语言 Tree-sitter 解析**——破坏语言无关约束（`CONTRIBUTING.md:24`）。

### 7.4 关键生态结论（影响设计决策）

- **`metadata.version` 各宿主支持不一**（Claude Code 静默忽略未知字段）。它可作为本项目**自检/CI 的唯一真源**，但不能依赖宿主读取 → 版本策略不因此改变，但需在 `docs/versioning.md` 注明。来源：`github.com/caojin111/everything-to-skill/raw/refs/heads/main/references/host-compatibility.md`（200）。
- **`references/` 目录名非官方强规范**，官方只强制"一层深引用 + >100 行 TOC + 正斜杠"；本项目结构合理。
- **`agents/openai.yaml` 是 Codex 可选惯例，非强制**。
- **安装脚本格式是生态空白**，本项目已是自定义最佳实践；补 frontmatter 校验即可（T1）。
- **链接验证缺口**：`deepwiki.com`（000）、`developers.openai.com/...`（403）、code2prompt 官方 URL（未确认）——均标注未验证，不计入事实依据。

---

## 8. 人工确认点（必须用户拍板）

1. **修复范围**：仅 P0（4 个 blocker）/ P0+P1（推荐）/ 全部含外部借鉴？
2. **版本策略**：1.1.0（MINOR，推荐）/ 1.0.4（PATCH，不推荐，因报告字段是接口增量）/ 2.0.0（仅当 B-5 选 A 且视为破坏性）？
3. **B-5 审阅深度**：方案 A 模式绑定 / 方案 B 自适应+降级标记（架构师推荐）/ 方案 C 仅文档说明？

确认后我将开 `feat/skill-tooling-hardening` 分支实施，跑全量校验与冒烟测试，并按 Conventional Commits 提交。
