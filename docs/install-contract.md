# Installation Contract

`scripts/install.sh` (bash) and `scripts/install.ps1` (PowerShell) MUST implement the same observable behavior. This document is the shared contract; change both scripts together and re-run the smoke tests.

## Arguments

| Meaning | bash | PowerShell |
|---|---|---|
| Local source | `--source PATH` | `-Source PATH` |
| Remote source | `--repo URL --ref REF` | `-Repo URL -Ref REF` |
| Agent layout | `--agent codex\|claude\|pi\|workbuddy\|shared` | `-Agent codex\|claude\|pi\|workbuddy\|shared` |
| Scope | `--project` / `--user` | `-Scope Project` / `-Scope User` |
| Explicit destination | `--dest PATH` | `-Dest PATH` |
| Overwrite existing | `--force` | `-Force` |

- Remote installation requires an explicit ref. Ref may be a tag, branch, or commit SHA.
- `--source` and `--repo` are mutually exclusive; `--ref` requires `--repo`.
- `CODEBASE_LEARNING_REPO_URL` can supply the repository when neither source argument is given. An explicit local source takes precedence over this environment default.
- Argument errors exit with code 2 (bash) or a terminating error (PowerShell).

## Agent layouts

The installer appends `codebase-learning-analyzer/` to the selected skills directory. An explicit destination overrides the default layout.

| Agent | Project | User |
|---|---|---|
| `codex`, `pi`, `shared` | `<cwd>/.agents/skills` | `~/.agents/skills` |
| `claude` | `<cwd>/.claude/skills` | `~/.claude/skills` |
| `workbuddy` | `<cwd>/.workbuddy/skills` | `~/.workbuddy/skills` |

Pi discovers the shared Agent Skills layout. WorkBuddy clients that manage skills through the UI can import the complete skill directory as a local package. [Pi skill discovery](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md#add-it-to-pi) · [WorkBuddy local skill import](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) · [WorkBuddy directory layouts](https://developer.cloud.tencent.com/article/2736484)

## Resolution order

1. Validate argument combinations before touching the filesystem.
2. Remote: `git init` → `git remote add origin` → `git fetch --depth 1 origin REF` → `git checkout FETCH_HEAD`. `git clone --branch` is NOT used because it rejects commit SHAs.
3. Local: accept either the repository root (auto-detect `.agents/skills/codebase-learning-analyzer`) or the Skill directory itself.
4. Verify the four required files exist and the manifest has `name: codebase-learning-analyzer` plus a SemVer `metadata.version` (prerelease allowed).
5. Resolve the explicit destination or the default from the layout table. Missing parent directories are supported and created after destination checks.
6. If no explicit destination was supplied, scope is Project, and the resolved source equals the default target, fall back to the user-scope destination and report the effective scope.
7. Refuse if destination or target is a symbolic link / reparse point.
8. Refuse if source and target overlap in either direction (equal, or one is a prefix path of the other).
9. Acquire the installation lock for the destination and check the target again. If the target exists and overwrite was not requested, refuse with a non-zero exit and leave the target unchanged.

## Install / upgrade

1. Acquire the shared lock directory `.codebase-install.lock` under the selected skills directory. A held lock blocks both installers, including forced upgrades.
2. Stage a full copy under the destination in a temporary directory with the prefix `.codebase-stage`.
3. If replacing, move the existing target to a sibling with the prefix `.codebase-backup`.
4. Move the staged copy into place. If this fails, restore the backup and exit non-zero.
5. Print the preserved backup path when one exists and release the lock.

An interrupted process can leave the lock directory behind. Check that no installer is active, then remove the empty lock directory and try again.

## Exit codes (bash)

- `0` — success (install or upgrade completed)
- `1` — validation/runtime failure
- `2` — argument error

PowerShell throws terminating errors on failure and returns naturally on success; `$LASTEXITCODE` from git is checked after every git call.

**Critical:** EXIT traps / `finally` cleanup must never change the process exit status. In bash, cleanup functions end with `return 0` and the trap ends with `true`.

## Verification

Run from the repository root:

```bash
python scripts/validate_skill.py --smoke --smoke-shell bash
python scripts/validate_skill.py --smoke --smoke-shell powershell
```

The smoke test checks first installation into an isolated nested destination, rejection of a second install without force, and a forced upgrade that preserves the previous installation as a backup. It also checks that the installed manifest is present and temporary staging directories are removed.

Run `python -m unittest discover -s tests -p test_install_profiles.py` to verify the project layouts and held lock handling for each available shell, plus the user-scope fallback in an isolated Bash home directory.
