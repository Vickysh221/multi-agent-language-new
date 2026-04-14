#!/bin/zsh

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG_FILE="$ROOT_DIR/.codex/auto_commit_current_pass.env"
MESSAGE_FILE="$ROOT_DIR/.codex/auto_commit_message.txt"

usage() {
  cat <<'EOF'
Usage:
  scripts/run_auto_commit_current_pass.sh [--dry-run]

Behavior:
  - Loads the current-pass auto-commit defaults from `.codex/auto_commit_current_pass.env`
  - Loads the commit message from `.codex/auto_commit_message.txt`
  - Delegates to `scripts/auto_commit_current_pass.sh`

This wrapper keeps the escalated command prefix stable. Update the config or message file instead of varying the command line.
EOF
}

die() {
  print -u2 -- "Error: $1"
  exit 1
}

DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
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

[[ -f "$CONFIG_FILE" ]] || die "missing config file: $CONFIG_FILE"
[[ -f "$MESSAGE_FILE" ]] || die "missing commit message file: $MESSAGE_FILE"

source "$CONFIG_FILE"

[[ -n "${CHECK_CMD:-}" ]] || die "CHECK_CMD must be set in $CONFIG_FILE"
[[ -n "${SCOPE_MODE:-}" ]] || die "SCOPE_MODE must be set in $CONFIG_FILE"

COMMIT_MESSAGE="$(<"$MESSAGE_FILE")"
[[ -n "$COMMIT_MESSAGE" ]] || die "commit message file is empty: $MESSAGE_FILE"

cmd=("$ROOT_DIR/scripts/auto_commit_current_pass.sh" --check "$CHECK_CMD" --message "$COMMIT_MESSAGE")

case "$SCOPE_MODE" in
  all)
    cmd+=(--all)
    ;;
  files)
    if (( ${#FILES[@]:-0} == 0 )); then
      die "FILES must be set in $CONFIG_FILE when SCOPE_MODE=files"
    fi
    cmd+=(--files "${FILES[@]}")
    ;;
  *)
    die "unsupported SCOPE_MODE in $CONFIG_FILE: $SCOPE_MODE"
    ;;
esac

if [[ "$DRY_RUN" -eq 1 ]]; then
  cmd+=(--dry-run)
fi

print -- "==> Using config: $CONFIG_FILE"
print -- "==> Using message file: $MESSAGE_FILE"
exec "${cmd[@]}"
