# TASK — 工具完善任务拆解

> 依赖 `docs/improvement/DESIGN.md`。状态标记：`[ ]` 待办 / `[x]` 完成。
> 开发前置：用户对 DESIGN.md 第 8 节三项确认。

## T0 基线（开发前）

- [ ] T0.1 记录当前基线：所有文件未跟踪、无 commit；确认工作区干净
- [ ] T0.2 创建分支 `feat/skill-tooling-hardening`（用户确认后）

## T1 校验脚本（P0，阻塞 B-3）

- [ ] T1.1 新增 `scripts/validate_skill.py`：结构校验（frontmatter 必填字段、name/description 规范、version SemVer、4 个必需文件存在、reference 链接可解析、CHANGELOG 版本章节存在）
- [ ] T1.2 实现证据 ID 一致性校验（报告中 `E-xxx` 必须在 evidence-index.md 有对应行）
- [ ] T1.3 实现 `--smoke` 子命令：临时目录本地安装，断言退出码 0、目录结构、无残留
- [ ] T1.4 实现退出码语义（0 通过 / 1 失败 / 2 参数错误）
- [ ] T1.5 自测：正确输入通过；注入 4 类缺陷均失败

## T2 安装脚本修复（P0/P1，阻塞 B-1/B-2）

- [ ] T2.1 `install.sh`：EXIT trap 清理函数末尾显式 `return 0`，修复成功退出码 1
- [ ] T2.2 `install.sh`：`--source .` 未给 `--dest` 时不与默认目标重叠（自动外部目标或明确报错指引）
- [ ] T2.3 `install.sh`：补 symlink 目标目录/source 拒绝检查
- [ ] T2.4 `install.sh`：补源/目标双向前缀重叠检查（对齐 PowerShell）
- [ ] T2.5 `install.sh`：版本正则统一为含 prerelease；commit ref 改用 `git init + fetch + checkout`
- [ ] T2.6 `install.ps1`：对齐上述契约（commit ref、版本正则、name 校验）
- [ ] T2.7 新增 `docs/install-contract.md` 固化两端行为矩阵
- [ ] T2.8 隔离实测：本地/重复拒绝/强制升级/远程 tag/远程 commit/参数错误，两端退出码一致

## T3 报告证据契约（P0，阻塞 B-4）

- [ ] T3.1 `references/report-template.md`：topic 表格加 `Evidence ID` 列；evidence-index 加 `Reachability` 列与生命周期/可达性分离说明；证据锚点列（路径#Lx-Ly）
- [ ] T3.2 `SKILL.md`：补充证据 ID 强制规则与校验脚本引用；报告 front matter 增加 `analyzed_commit` / `skill_version` / `generated_at` 元数据规则
- [ ] T3.3 `docs/output-example.md`：示例同步新字段
- [ ] T3.4 产出一份示例报告片段，人工逐条回溯证据 ID

## T4 CI 与文档（P0/P1，阻塞 B-3/M-1/M-7）

- [ ] T4.1 `validate.yml`：替换为调用 `validate_skill.py`（结构 + `--smoke`）
- [ ] T4.2 修版本一致性断言（不再被 `## Unreleased` 短路）
- [ ] T4.3 修敏感文件名正则（覆盖 `.env.production`、`id_rsa`、`secrets.*`）
- [ ] T4.4 `CONTRIBUTING.md`：移除个人绝对路径，指向新校验命令
- [ ] T4.5 `README.md`：修仓库结构树、usage 断裂、安装命令、校验入口
- [ ] T4.6 `docs/installation.md`：同步安装命令、校验入口、commit ref 支持

## T5 方法论增强（P1，依用户范围确认）

- [ ] T5.1 `references/lifecycle-decision.md`：生命周期 8 分类信号矩阵 + 裁定规则 + uncertain 触发条件
- [ ] T5.2 `SKILL.md`：补 token/上下文预算、阶段检查点、失败恢复与显式降级规则；计划校验门控、Mermaid 图节点路径校验、置信度判定条件；`review-log.md` 每轮记 `reviewed_commit` 与冲突裁决理由
- [ ] T5.3 B-5 审阅深度：按用户决策（A/B/C）修改 `SKILL.md` + `seven-round-review.md` + `versioning.md` + `CONTRIBUTING.md` 相应条款

## T6 发布收尾（M）

- [ ] T6.1 版本升级（默认 1.1.0）与 `CHANGELOG.md`
- [ ] T6.2 全量回归：T1.5 + T2.8 + T4 CI + 链接扫描
- [ ] T6.3 自审对照 DESIGN.md 逐项核对；检查无个人路径/密钥/临时残留
- [ ] T6.4 Conventional Commits 提交（不自动打 tag / 不发布）

## 验收门禁

- 所有 P0 任务完成且 T6.2 全绿 → 可交付
- 任一 P0 未完成 → 不得宣称完成
- 外部借鉴条目（C）不阻塞交付
