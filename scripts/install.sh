#!/usr/bin/env bash
# Install or upgrade the codebase-learning-analyzer Skill.
# See docs/install-contract.md for the behavior matrix shared with install.ps1.
set -euo pipefail

REPO=""
REF=""
SOURCE=""
AGENT="codex"
SCOPE="project"
DEST=""
DEST_EXPLICIT=0
FORCE=0

usage(){ cat <<'EOF'
Usage: bash scripts/install.sh [--source PATH | --repo URL --ref REF] [--agent codex|claude|pi|workbuddy|shared] [--project|--user] [--dest PATH] [--force]

Examples:
  bash scripts/install.sh --source . --agent codex --user
  bash scripts/install.sh --repo https://github.com/owner/repo.git --ref v1.1.0 --agent claude --user
  bash scripts/install.sh --source . --agent codex --project --dest /path/to/other-project
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo|--ref|--source|--agent|--dest)
      if [[ $# -lt 2 || -z "$2" || "$2" == --* ]]; then
        echo "Missing value for $1" >&2
        exit 2
      fi;;
  esac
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

case "$AGENT" in
  codex|pi|shared) FOLDER=.agents;;
  claude) FOLDER=.claude;;
  workbuddy) FOLDER=.workbuddy;;
  *) echo "Invalid --agent" >&2; exit 2;;
esac
[[ -z "$SOURCE" || -z "$REPO" ]] || { echo "Use --source or --repo, not both" >&2; exit 2; }
if [[ -z "$SOURCE" && -z "$REPO" ]]; then REPO="${CODEBASE_LEARNING_REPO_URL:-}"; fi
[[ -n "$REPO" && -z "$REF" ]] && { echo "Remote installation requires explicit --ref" >&2; exit 2; }
[[ -n "$REF" && -z "$REPO" ]] && { echo "--ref requires --repo" >&2; exit 2; }
if [[ "$REF" == -* || "$REPO" == -* ]]; then echo "Invalid repository or ref" >&2; exit 2; fi

TMP=""
STAGE=""
LOCK=""
LOCK_OWNED=0
cleanup(){
  if [[ -n "$STAGE" && -d "$STAGE" ]]; then
    rm -rf -- "$STAGE" || echo "Could not clear staging directory: $STAGE" >&2
  fi
  if [[ "$LOCK_OWNED" -eq 1 ]]; then
    rmdir -- "$LOCK" || echo "Could not release install lock: $LOCK" >&2
  fi
  if [[ -n "$TMP" && -d "$TMP" ]]; then
    rm -rf -- "$TMP" || echo "Could not clear temporary repository: $TMP" >&2
  fi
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

SOURCE="${SOURCE:-$(CDPATH= cd "$(dirname "$0")/.." && pwd)}"
if [[ -f "$SOURCE/SKILL.md" ]]; then
  SOURCE="$(CDPATH= cd -P -- "$SOURCE" && pwd -P)"
else
  SOURCE="$(CDPATH= cd -P -- "$SOURCE/.agents/skills/codebase-learning-analyzer" 2>/dev/null && pwd -P)" || { echo "Skill source not found" >&2; exit 1; }
fi

for f in SKILL.md references/report-template.md references/seven-round-review.md agents/openai.yaml; do
  [[ -f "$SOURCE/$f" ]] || { echo "Missing source file: $f" >&2; exit 1; }
done

MANIFEST="$(tr -d '\r' < "$SOURCE/SKILL.md")"
VERSION="$(sed -nE 's/^  version: ([0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?)$/\1/p' <<<"$MANIFEST" | head -n 1)"
[[ -n "$VERSION" ]] || { echo "Invalid Skill version" >&2; exit 1; }
grep -Eq '^name: codebase-learning-analyzer$' <<<"$MANIFEST" || { echo "Invalid Skill identity" >&2; exit 1; }

# Resolve existing ancestors physically, then append missing components. Preserve
# the requested final component so a linked destination can still be rejected.
resolve_path() {
  local path="$1" preserve_leaf="${2:-0}" parent leaf
  if [[ "$preserve_leaf" -eq 0 && ( -e "$path" || -L "$path" ) ]] || [[ "$path" =~ ^[[:alpha:]]:/+$ && -d "$path" ]]; then
    (CDPATH= cd -P -- "$path" && pwd -P)
    return
  fi
  parent="$(resolve_path "$(dirname -- "$path")")" || return
  leaf="$(basename -- "$path")"
  case "$leaf" in
    /|.) printf '%s\n' "$parent";;
    ..) dirname -- "$parent";;
    *) printf '%s/%s\n' "${parent%/}" "$leaf";;
  esac
}

if [[ -z "$DEST" ]]; then
  if [[ "$SCOPE" == user ]]; then
    DEST="$HOME/$FOLDER/skills"
  else
    DEST="$(pwd)/$FOLDER/skills"
  fi
fi
DEST="$(resolve_path "$DEST" 1)" || { echo "Cannot resolve destination directory" >&2; exit 1; }
TARGET="${DEST%/}/codebase-learning-analyzer"

# If the source IS the default project target and no --dest was given, the
# documented local-source command would always fail. Fall back to user scope
# so the command is usable, and say so explicitly.
if [[ "$DEST_EXPLICIT" -eq 0 && "$SCOPE" == project && "$SOURCE" == "$TARGET" ]]; then
  SCOPE=user
  DEST="$(resolve_path "$HOME/$FOLDER/skills" 1)" || { echo "Cannot resolve user destination directory" >&2; exit 1; }
  TARGET="${DEST%/}/codebase-learning-analyzer"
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

mkdir -p -- "$DEST"
LOCK="${DEST%/}/.codebase-install.lock"
if ! mkdir -- "$LOCK"; then
  echo "Could not acquire install lock: $LOCK. Another install may be active. Confirm it has stopped before removing an empty stale lock." >&2
  exit 1
fi
LOCK_OWNED=1

[[ -L "$TARGET" ]] && { echo "Refusing to replace a linked Skill" >&2; exit 1; }
if [[ -e "$TARGET" && "$FORCE" -ne 1 ]]; then
  echo "Skill already exists; use --force after reviewing local changes" >&2
  exit 1
fi

STAGE="$(mktemp -d "${DEST%/}/.codebase-stage.XXXXXXXX")"
BACKUP=""

cp -R "$SOURCE" "$STAGE/skill"
if [[ -e "$TARGET" ]]; then
  BACKUP="${DEST%/}/.codebase-backup.${STAGE##*.}"
  mv "$TARGET" "$BACKUP"
fi
if ! mv "$STAGE/skill" "$TARGET"; then
  [[ -n "$BACKUP" ]] && mv "$BACKUP" "$TARGET"
  exit 1
fi
[[ -n "$BACKUP" ]] && echo "Previous installation preserved at: $BACKUP"
echo "Installed codebase-learning-analyzer v$VERSION"
echo "Agent: $AGENT | Scope: $SCOPE | Location: $TARGET"
echo "Restart the Agent or start a new session."

exit 0
