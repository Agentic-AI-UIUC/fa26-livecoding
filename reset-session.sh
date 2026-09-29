#!/usr/bin/env bash
# Reset the workspace between interview candidates.
#
#   ./reset-session.sh <candidate-id> [--yes] [--verify]
#
# 1. Archives the candidate's work to _interviewer/sessions/<id>-<timestamp>/:
#    full diff vs. the baseline (untracked files included), commit log, and the
#    Copilot CLI sessions and prompt history.
# 2. Restores the repo to the `interview-baseline` tag and removes untracked
#    files. Ignored paths (_interviewer/, .venv/) are kept.
# 3. Clears Copilot CLI sessions and prompt history, so the next candidate
#    can't --resume or recall the previous session.
# 4. Stops any running dev server and clears Python caches.
#
# One-time setup: commit AGENTS.md, .github/copilot-instructions.md,
# .github/hooks/ and everything else the candidate should start from, then run:
#     git tag -f interview-baseline
# Re-run that command whenever you change the baseline on purpose.

set -euo pipefail

BASELINE="interview-baseline"

usage() { echo "usage: $0 <candidate-id> [--yes] [--verify]" >&2; exit 2; }

CANDIDATE=""
ASSUME_YES=0
VERIFY=0
for arg in "$@"; do
  case "$arg" in
    --yes|-y) ASSUME_YES=1 ;;
    --verify) VERIFY=1 ;;
    -*) usage ;;
    *) [[ -z "$CANDIDATE" ]] && CANDIDATE="$arg" || usage ;;
  esac
done
[[ -n "$CANDIDATE" ]] || usage
[[ "$CANDIDATE" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "candidate-id: letters, digits, . _ - only" >&2; exit 2; }

ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
cd "$ROOT"

if ! git rev-parse -q --verify "refs/tags/$BASELINE" >/dev/null; then
  echo "No '$BASELINE' tag. Commit the starting state, then: git tag $BASELINE" >&2
  exit 1
fi
for must in AGENTS.md .github/copilot-instructions.md .github/hooks/interview.json .github/hooks/interview_hook.py; do
  if ! git cat-file -e "$BASELINE:$must" 2>/dev/null; then
    echo "Baseline is missing $must; resetting would delete it. Commit it and re-tag." >&2
    exit 1
  fi
done

STAMP="$(date +%Y%m%d-%H%M%S)"
ARCHIVE="$ROOT/_interviewer/sessions/$CANDIDATE-$STAMP"
COPILOT_DIR="${COPILOT_HOME:-$HOME/.copilot}"

echo "Candidate:   $CANDIDATE"
echo "Archive to:  $ARCHIVE"
echo "Reset to:    $BASELINE ($(git rev-parse --short "$BASELINE"))"
echo "Clear:       Copilot CLI sessions and history in $COPILOT_DIR"
if [[ $ASSUME_YES -eq 0 ]]; then
  read -r -p "Proceed? [y/N] " reply
  [[ "$reply" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 1; }
fi

# --- 1. Archive ---------------------------------------------------------------
mkdir -p "$ARCHIVE"

# Diff against the baseline including untracked files, using a throwaway index
# so the real index is untouched.
TMP_INDEX="$(mktemp)"
trap 'rm -f "$TMP_INDEX"' EXIT
cp "$(git rev-parse --git-path index)" "$TMP_INDEX"
GIT_INDEX_FILE="$TMP_INDEX" git add -A
GIT_INDEX_FILE="$TMP_INDEX" git diff --cached --binary "$BASELINE" > "$ARCHIVE/changes.patch"
GIT_INDEX_FILE="$TMP_INDEX" git diff --cached --stat "$BASELINE" > "$ARCHIVE/changes.stat"

git log --oneline "$BASELINE..HEAD" > "$ARCHIVE/commits.txt" 2>/dev/null || true
git branch --list > "$ARCHIVE/branches.txt"

# --- 2. Restore the repo ------------------------------------------------------
pkill -f "manage.py runserver" 2>/dev/null || true

git checkout -q -f -B main "$BASELINE"
git clean -q -fd          # untracked files only; ignored paths are kept
git stash clear
chmod 444 README.md AGENTS.md .github/copilot-instructions.md \
  tests/test_acceptance.py tests/test_voiding.py tests/test_performance.py   # as in .devcontainer/setup.sh

for b in $(git for-each-ref --format='%(refname:short)' refs/heads/); do
  [[ "$b" == "main" ]] || git branch -q -D "$b"
done

find "$ROOT" -path "$ROOT/.venv" -prune -o -type d -name __pycache__ -print0 \
  | xargs -0 rm -rf
rm -rf "$ROOT/.pytest_cache" "$ROOT/.ruff_cache"

# --- 3. Clear Copilot CLI state ------------------------------------------------
# Saved sessions (--resume/--continue), prompt history (up-arrow recall) and
# logs. Config and login are left alone. This Codespace is interview-only, so
# clearing these global files is safe.
for p in session-state history-session-state command-history-state.json logs; do
  if [[ -e "$COPILOT_DIR/$p" ]]; then
    cp -R "$COPILOT_DIR/$p" "$ARCHIVE/copilot-$p" 2>/dev/null || true
    rm -rf "${COPILOT_DIR:?}/$p"
  fi
done

# --- 4. Environment ------------------------------------------------------------
uv sync -q

echo
echo "Archived: $ARCHIVE"
cat "$ARCHIVE/changes.stat"
echo "Workspace reset to $BASELINE."

if [[ $VERIFY -eq 1 ]]; then
  echo
  echo "Baseline test run (some failures are expected):"
  uv run pytest -q --ignore=tests/test_performance.py | tail -n 3 || true
fi

cat <<'EOF'

Manual steps:
  - Close Copilot CLI terminals and delete the previous candidate's sessions
    from the Copilot Chat history in VS Code.
  - Sign the previous candidate out of Copilot (VS Code Accounts menu, and
    /logout in Copilot CLI).
  - Close any open editor tabs from the previous candidate.
EOF
