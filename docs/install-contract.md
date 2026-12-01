# Installation Contract

`scripts/install.sh` (bash) and `scripts/install.ps1` (PowerShell) MUST implement the same observable behavior. This document is the shared contract; change both scripts together and re-run the smoke tests.

## Arguments

| Meaning | bash | PowerShell |
|---|---|---|
| Local source | `--source PATH` | `-Source PATH` |
| Remote source | `--repo URL --ref REF` | `-Repo URL -Ref REF` |
| Agent layout | `--agent codex\|claude\|shared` | `-Agent codex\|claude\|shared` |
| Scope | `--project` / `--user` | `-Scope Project` / `-Scope User` |
| Explicit destination | `--dest PATH` | `-Dest PATH` |
| Overwrite existing | `--force` | `-Force` |

- Remote installation requires an explicit ref. Ref may be a tag, branch, or commit SHA.
- `--source` and `--repo` are mutually exclusive; `--ref` requires `--repo`.
- Argument errors exit with code 2 (bash) or a terminating error (PowerShell).

## Resolution order

1. Validate argument combinations before touching the filesystem.
2. Remote: `git init` → `git remote add origin` → `git fetch --depth 1 origin REF` → `git checkout FETCH_HEAD`. `git clone --branch` is NOT used because it rejects commit SHAs.
3. Local: accept either the repository root (auto-detect `.agents/skills/codebase-learning-analyzer`) or the Skill directory itself.
4. Verify the four required files exist and the manifest has `name: codebase-learning-analyzer` plus a SemVer `metadata.version` (prerelease allowed).
5. Default destination: project = `<cwd>/.agents|claude/skills`, user = `$HOME/.agents|claude/skills`. `claude` maps to `.claude/skills`; `codex` and `shared` map to `.agents/skills`.
6. If no explicit destination was supplied, scope is Project, and the resolved source equals the default target, fall back to the user-scope destination and print a notice. This makes the documented local-source command usable.
7. Refuse if destination or target is a symbolic link / reparse point.
8. Refuse if source and target overlap in either direction (equal, or one is a prefix path of the other).
9. If the target exists and overwrite was not requested, refuse with a non-zero exit and leave the target unchanged.

## Install / upgrade

1. Stage a full copy under the destination as `.codebase-stage.<id>`.
2. If replacing, move the existing target to `.codebase-backup.<id>`.
3. Move the staged copy into place. If this fails, restore the backup and exit non-zero.
4. Print the preserved backup path when one exists.

## Exit codes (bash)

- `0` — success (install or upgrade completed)
- `1` — validation/runtime failure; destination unchanged
- `2` — argument error

PowerShell throws terminating errors on failure and returns naturally on success; `$LASTEXITCODE` from git is checked after every git call.

**Critical:** EXIT traps / `finally` cleanup must never change the process exit status. In bash, cleanup functions end with `return 0` and the trap ends with `true`.

## Verification

Run from the repository root:

```bash
python scripts/validate_skill.py --smoke --smoke-shell bash
python scripts/validate_skill.py --smoke --smoke-shell powershell
```

The smoke test asserts: successful first install (exit 0), installed `SKILL.md` present, no stage/backup residue, and rejection of a second install without `--force`.
