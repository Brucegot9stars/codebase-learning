#!/usr/bin/env bash
# Install or upgrade the codebase-learning-analyzer Skill.
# See docs/install-contract.md for the behavior matrix shared with install.ps1.
set -euo pipefail

REPO="${CODEBASE_LEARNING_REPO_URL:-}"
REF=""
SOURCE=""
AGENT="codex"
SCOPE="project"
DEST=""
DEST_EXPLICIT=0
FORCE=0

usage(){ cat <<'EOF'
Usage: install.sh [--source PATH | --repo URL --ref REF] [--agent codex|claude|shared] [--project|--user] [--dest PATH] [--force]

Examples:
  ./scripts/install.sh --source . --agent codex --user
  ./scripts/install.sh --repo https://github.com/owner/repo.git --ref v1.1.0 --agent claude --user
  ./scripts/install.sh --source . --agent codex --project --dest /path/to/other-project
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo) REPO="$2"; shift 2;;
    --ref) REF="$2"; shift 2;;
    --source) SOURCE="$2"; shift 2;;
    --agent) AGENT="$2"; shift 2;;
    --project) SCOPE=project; shift;;
    --user) SCOPE=user; shift;;
    --dest) DEST="$2"; DEST_EXPLICIT=1; shift 2;;
    --force) FORCE=1; shift;;
    -h|--help) usage; exit 0;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2;;
  esac
done

[[ "$AGENT" == codex || "$AGENT" == claude || "$AGENT" == shared ]] || { echo "Invalid --agent" >&2; exit 2; }
[[ -z "$SOURCE" || -z "$REPO" ]] || { echo "Use --source or --repo, not both" >&2; exit 2; }
[[ -n "$REPO" && -z "$REF" ]] && { echo "Remote installation requires explicit --ref" >&2; exit 2; }
[[ -n "$REF" && -z "$REPO" ]] && { echo "--ref requires --repo" >&2; exit 2; }
if [[ "$REF" == -* || "$REPO" == -* ]]; then echo "Invalid repository or ref" >&2; exit 2; fi

TMP=""
cleanup(){
  if [[ -n "$TMP" && -d "$TMP" ]]; then rm -rf "$TMP"; fi
  return 0
}
trap 'cleanup; true' EXIT

if [[ -n "$REPO" ]]; then
  command -v git >/dev/null || { echo "git is required" >&2; exit 1; }
  TMP="$(mktemp -d)"
  # git clone --branch does not accept a commit SHA. Fetch by ref supports
  # tags, branches and commit hashes uniformly.
  git init -q "$TMP/repository"
  git -C "$TMP/repository" remote add origin -- "$REPO"
  if ! git -C "$TMP/repository" fetch -q --depth 1 origin "$REF"; then
    echo "Git fetch failed for ref: $REF" >&2
    exit 1
  fi
  git -C "$TMP/repository" checkout -q FETCH_HEAD
  SOURCE="$TMP/repository"
fi

SOURCE="${SOURCE:-$(cd "$(dirname "$0")/.." && pwd)}"
if [[ -f "$SOURCE/SKILL.md" ]]; then
  SOURCE="$(cd "$SOURCE" && pwd)"
else
  SOURCE="$(cd "$SOURCE/.agents/skills/codebase-learning-analyzer" 2>/dev/null && pwd)" || { echo "Skill source not found" >&2; exit 1; }
fi

for f in SKILL.md references/report-template.md references/seven-round-review.md agents/openai.yaml; do
  [[ -f "$SOURCE/$f" ]] || { echo "Missing source file: $f" >&2; exit 1; }
done

MANIFEST="$(cat "$SOURCE/SKILL.md")"
VERSION="$(sed -nE 's/^  version: ([0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?)$/\1/p' <<<"$MANIFEST" | head -n 1)"
[[ -n "$VERSION" ]] || { echo "Invalid Skill version" >&2; exit 1; }
grep -Eq '^name: codebase-learning-analyzer$' <<<"$MANIFEST" || { echo "Invalid Skill identity" >&2; exit 1; }

# Resolve destination. Project scope defaults to <cwd>/.agents|claude/skills.
if [[ -z "$DEST" ]]; then
  FOLDER="agents"
  [[ "$AGENT" == claude ]] && FOLDER="claude"
  if [[ "$SCOPE" == user ]]; then
    DEST="$HOME/.$FOLDER/skills"
  else
    DEST="$(pwd)/.$FOLDER/skills"
  fi
fi
DEST="$(cd "$(dirname "$DEST")" 2>/dev/null && pwd)/$(basename "$DEST")"
TARGET="$DEST/codebase-learning-analyzer"

# If the source IS the default project target and no --dest was given, the
# documented local-source command would always fail. Fall back to user scope
# so the command is usable, and say so explicitly.
if [[ "$DEST_EXPLICIT" -eq 0 && "$SCOPE" == project && "$SOURCE" == "$TARGET" ]]; then
  FOLDER="agents"
  [[ "$AGENT" == claude ]] && FOLDER="claude"
  DEST="$HOME/.$FOLDER/skills"
  TARGET="$DEST/codebase-learning-analyzer"
  echo "Notice: source overlaps the project destination; using user scope instead." >&2
  echo "        Pass --dest <path> to install into a specific project." >&2
fi

[[ -L "$DEST" ]] && { echo "Refusing a linked destination directory" >&2; exit 1; }
[[ -L "$TARGET" ]] && { echo "Refusing to replace a linked Skill" >&2; exit 1; }

# Both-direction overlap guard (mirrors install.ps1).
if [[ "$SOURCE" == "$TARGET" || "$SOURCE" == "$TARGET"/* || "$TARGET" == "$SOURCE"/* ]]; then
  echo "Source and destination must not overlap" >&2
  exit 1
fi

if [[ -e "$TARGET" && "$FORCE" -ne 1 ]]; then
  echo "Skill already exists; use --force after reviewing local changes" >&2
  exit 1
fi

mkdir -p "$DEST"
STAGE="$DEST/.codebase-stage.$$"
BACKUP=""
cleanup_stage(){
  if [[ -e "$STAGE" ]]; then rm -rf "$STAGE"; fi
  return 0
}
trap 'cleanup_stage; cleanup; true' EXIT

cp -R "$SOURCE" "$STAGE"
if [[ -e "$TARGET" ]]; then
  BACKUP="$DEST/.codebase-backup.$$"
  mv "$TARGET" "$BACKUP"
fi
if ! mv "$STAGE" "$TARGET"; then
  [[ -n "$BACKUP" ]] && mv "$BACKUP" "$TARGET"
  exit 1
fi
[[ -n "$BACKUP" ]] && echo "Previous installation preserved at: $BACKUP"
echo "Installed codebase-learning-analyzer v$VERSION"
echo "Agent: $AGENT | Scope: $SCOPE | Location: $TARGET"
echo "Restart the Agent or start a new session."

exit 0
