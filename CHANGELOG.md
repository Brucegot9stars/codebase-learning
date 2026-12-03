# Changelog

## Unreleased

## 1.2.0-rc.1 - 2026-12-03

- Add task-adapted guided reading, self-checks, and evidence-driven continuation across revisions.
- Make discovery robust to stale graphs, conditional dispatch, and limited host tooling.
- Preserve all seven Deep study review perspectives and allocate independent review to material uncertainties and impact.
- Validate report evidence paths and line ranges against the selected source checkout.

- Route quick and focused requests to an evidence-linked answer by default. Preserve the complete report and seven-round review in Deep study.
- Provide project and user installation profiles for Claude Code, Codex, Pi, and WorkBuddy from one portable Skill package.
- Fix Bash destination resolution for missing parent directories, report the effective installation scope, and guard shared destinations against concurrent installs.
- Validate evidence definitions and duplicate IDs in report tables. Support explicit report directories and Windows-safe subprocess output and Git paths.
- Exercise the installers and validator across Linux, macOS, and Windows in CI.

## 1.1.0 - 2026-12-01

- Add `scripts/validate_skill.py`: standard-library validation of frontmatter, required files, reference links, evidence contract, version consistency and sensitive filenames, plus an isolated install smoke test (`--smoke`).
- Fix `install.sh` exit status (successful installs no longer return 1) and make the documented local-source command usable by falling back to user scope when source overlaps the project target.
- Support tag, branch, and commit refs in both installers via `git fetch REF`; align version parsing, symlink guards, and overlap checks across bash and PowerShell.
- Add `docs/install-contract.md` as the shared behavior matrix for both installers.
- Add the evidence contract: `Evidence ID` column, `Reachability` dimension, stable evidence anchors, and report front matter (`analyzed_commit`, `skill_version`, `generated_at`).
- Add adaptive review depth with explicit `review-lite` degradation logging; lifecycle decision guide, plan validation gate, diagram path checks, and budget/checkpoint/failure-recovery rules.
- Replace the CI structure checks with the validator and fix the version assertion that was always true via `## Unreleased`.
- Remove the machine-specific validator path from contributor docs; fix README structure and installation commands.

## 1.0.3 - 2026-11-21

- Make multi-agent cross-review mandatory when sub-agents are available.
- Require at least two independent reviewers per round.
- Add a seven-round review matrix and conflict-reconciliation rules.

## 1.0.2

- Add repository-first planning and bounded sub-agent coordination.
- Add lifecycle and reachability classification for active, legacy, deprecated, generated, dead, and uncertain code.
- Add `analysis-plan.md`, `code-lifecycle.md`, and `review-log.md` outputs.

## 1.0.1

- Initial public SkillHub upload.
- Add evidence-backed report templates and observability analysis guidance.
