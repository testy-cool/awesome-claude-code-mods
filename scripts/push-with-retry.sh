#!/usr/bin/env bash
# Push the current branch, first rebasing onto whatever someone else pushed in
# the meantime (the review server pushes too). Tries a few times, then fails.
# Usage: push-with-retry.sh [remote] [branch]
set -u
remote="${1:-origin}"
branch="${2:-$(git rev-parse --abbrev-ref HEAD)}"
for attempt in 1 2 3 4 5; do
  if git pull --rebase "$remote" "$branch"; then
    git push "$remote" "HEAD:$branch" && exit 0
  else
    git rebase --abort 2>/dev/null
    echo "rebase onto $remote/$branch failed; not pushing" >&2
    exit 1
  fi
  echo "push attempt $attempt failed; retrying" >&2
  sleep "${PUSH_RETRY_WAIT:-$((attempt * 3))}"
done
echo "push failed after 5 attempts" >&2
exit 1
