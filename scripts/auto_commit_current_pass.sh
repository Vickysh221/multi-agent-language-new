#!/bin/zsh

set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/auto_commit_current_pass.sh --check "<command>" --message "<commit message>" [--all | --files <path> ...] [--dry-run]

Examples:
  scripts/auto_commit_current_pass.sh \
    --check ".venv/bin/python -m pytest tests/test_contracts.py" \
    --message "docs(migration): tighten current stage commit gate" \
    --files AGENTS.md docs/review_packet.md docs/revision_prompt.md

  scripts/auto_commit_current_pass.sh \
    --check "backend/.venv/bin/python scripts/run_real_chat_round.py" \
    --message "fix(daycapture): align frontier contract wording" \
    --all

Rules:
  - A verification command is required.
  - A commit message is required.
  - The script refuses to commit directly on protected branches.
  - Use --files for a narrow commit scope; use --all only when the whole diff belongs to one logical unit.
EOF
}

die() {
  print -u2 -- "Error: $1"
  exit 1
}

path_in_scope() {
  local candidate="$1"
  local scoped_path

  for scoped_path in "${FILES[@]}"; do
    if [[ "$candidate" == "$scoped_path" || "$candidate" == "$scoped_path/"* ]]; then
      return 0
    fi
  done

  return 1
}

ensure_files_scope_is_clean() {
  local changed_path

  if [[ -n "$(git diff --cached --name-only)" ]]; then
    die "--files mode requires an empty index before staging; unstage existing changes first"
  fi

  while IFS= read -r changed_path; do
    [[ -z "$changed_path" ]] && continue
    path_in_scope "$changed_path" || die "--files mode found unstaged change outside scope: $changed_path"
  done < <(git diff --name-only)

  while IFS= read -r changed_path; do
    [[ -z "$changed_path" ]] && continue
    path_in_scope "$changed_path" || die "--files mode found untracked path outside scope: $changed_path"
  done < <(git ls-files --others --exclude-standard)
}

ensure_snapshot_unchanged_after_check() {
  local expected_tree="$1"
  local current_tree

  current_tree="$(git write-tree)"
  if [[ "$current_tree" != "$expected_tree" ]]; then
    die "verification changed the staged snapshot; review and restage before committing"
  fi

  if ! git diff --quiet; then
    die "verification left tracked files modified outside the staged snapshot; clean or restage before committing"
  fi

  if [[ -n "$(git ls-files --others --exclude-standard)" ]]; then
    die "verification created untracked files; review and clean them before committing"
  fi
}

CHECK_CMD=""
COMMIT_MESSAGE=""
DRY_RUN=0
USE_ALL=0
FILES=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check)
      [[ $# -ge 2 ]] || die "--check requires a command"
      CHECK_CMD="$2"
      shift 2
      ;;
    --message)
      [[ $# -ge 2 ]] || die "--message requires a value"
      COMMIT_MESSAGE="$2"
      shift 2
      ;;
    --all)
      USE_ALL=1
      shift
      ;;
    --files)
      shift
      while [[ $# -gt 0 && "$1" != --* ]]; do
        FILES+=("$1")
        shift
      done
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown argument: $1"
      ;;
  esac
done

[[ -n "$CHECK_CMD" ]] || die "verification command is required"
[[ -n "$COMMIT_MESSAGE" ]] || die "commit message is required"

if [[ "$USE_ALL" -eq 1 && "${#FILES[@]}" -gt 0 ]]; then
  die "use either --all or --files, not both"
fi

if [[ "$USE_ALL" -eq 0 && "${#FILES[@]}" -eq 0 ]]; then
  die "provide --files for a narrow commit scope or --all for the full diff"
fi

git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "not inside a git repository"

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
case "$CURRENT_BRANCH" in
  main|trunk|release/*|prod/*)
    die "refusing to commit directly on protected branch '$CURRENT_BRANCH'"
    ;;
esac

if ! git diff --quiet || ! git diff --cached --quiet || [[ -n "$(git ls-files --others --exclude-standard)" ]]; then
  :
else
  die "working tree is clean; nothing to commit"
fi

if [[ "$USE_ALL" -eq 1 ]]; then
  print -- "==> Staging full diff with git add -A"
  git add -A
else
  ensure_files_scope_is_clean
  print -- "==> Staging selected files"
  git add -- "${FILES[@]}"
fi

if git diff --cached --quiet; then
  die "no staged changes found after staging step"
fi

if ! git diff --quiet; then
  die "verification must run against the exact staged snapshot; clean or stage remaining unstaged changes first"
fi

EXPECTED_TREE="$(git write-tree)"

print -- "==> Staged files:"
git diff --cached --name-only

print -- "==> Current branch: $CURRENT_BRANCH"
print -- "==> Verification command:"
print -- "    $CHECK_CMD"
print -- "==> Running verification against the staged snapshot..."
/bin/zsh -lc "$CHECK_CMD"
ensure_snapshot_unchanged_after_check "$EXPECTED_TREE"

print -- "==> Commit message:"
print -- "    $COMMIT_MESSAGE"

if [[ "$DRY_RUN" -eq 1 ]]; then
  print -- "==> Dry run enabled; skipping git commit"
  exit 0
fi

git commit -m "$COMMIT_MESSAGE"

print -- "==> Created commit:"
git log -1 --oneline
