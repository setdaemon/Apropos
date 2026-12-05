#!/usr/bin/env bash
# Insert today's essay into apropos.html, commit, and push to main.
# Usage: scripts/publish.sh path/to/article.json
set -euo pipefail

if [[ "${1:-}" == "" || "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: scripts/publish.sh path/to/article.json" >&2
  exit 2
fi

ARTICLE=$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$1")
if [[ ! -f "$ARTICLE" ]]; then
  echo "publish: article file not found: $ARTICLE" >&2
  exit 1
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$ROOT"

if [[ ! -f "$ROOT/apropos.html" ]]; then
  echo "publish: apropos.html not found in $ROOT" >&2
  exit 1
fi

if ! git -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "publish: $ROOT is not a git repository" >&2
  exit 1
fi

BRANCH=$(git -C "$ROOT" rev-parse --abbrev-ref HEAD)
if [[ "$BRANCH" != "main" ]]; then
  echo "publish: must run on main (current branch is $BRANCH)" >&2
  exit 1
fi

if [[ -n "$(git -C "$ROOT" status --porcelain -- apropos.html)" ]]; then
  echo "publish: apropos.html already has uncommitted changes" >&2
  exit 1
fi

MAPFILE -t META < <(python3 "$SCRIPT_DIR/add-article.py" --print-message --dry-run "$ARTICLE")
MESSAGE=${META[0]}

python3 "$SCRIPT_DIR/add-article.py" --print-message "$ARTICLE" >/dev/null

git -C "$ROOT" add -- apropos.html
if git -C "$ROOT" diff --cached --quiet -- apropos.html; then
  echo "publish: nothing to commit" >&2
  exit 1
fi

if [[ -z "$(git -C "$ROOT" config user.name || true)" ]]; then
  git -C "$ROOT" config user.name "Vincent"
fi
if [[ -z "$(git -C "$ROOT" config user.email || true)" ]]; then
  git -C "$ROOT" config user.email "38806604+setdaemon@users.noreply.github.com"
fi

git -C "$ROOT" commit -m "$MESSAGE"

if [[ -n "${GH_TOKEN:-${APROPOS_GITHUB_TOKEN:-}}" ]]; then
  TOKEN=${GH_TOKEN:-$APROPOS_GITHUB_TOKEN}
  AUTH_REMOTE="https://x-access-token:${TOKEN}@github.com/setdaemon/Apropos.git"
  git -C "$ROOT" push "$AUTH_REMOTE" HEAD:main
else
  git -C "$ROOT" push origin main
fi

echo "publish: pushed $MESSAGE"
