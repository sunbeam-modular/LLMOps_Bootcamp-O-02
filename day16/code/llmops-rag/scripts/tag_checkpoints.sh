#!/usr/bin/env bash
# Instructor tool: create (or list) the checkpoint tags described in docs/WHICH_CODE.md.
#
# Usage:
#   scripts/tag_checkpoints.sh day-04          # tag the current commit as day-04
#   scripts/tag_checkpoints.sh --list          # show existing day-* tags
#   scripts/tag_checkpoints.sh --push          # push all day-* tags to origin
#
# Tag when the code for that checkpoint is final. Tags are not meant to move: if you must fix
# something, add a new commit on main and tell students to `git checkout main`.
set -euo pipefail

VALID="day-04 day-10 day-13 day-20 day-26 day-30"

case "${1:-}" in
  ""|-h|--help) sed -n '2,10p' "$0"; exit 0 ;;
  --list) git tag --list 'day-*' --sort=version:refname; exit 0 ;;
  --push) git push origin --tags; exit 0 ;;
esac

TAG="$1"
case " $VALID " in
  *" $TAG "*) ;;
  *) echo "Unknown tag '$TAG'. Valid: $VALID" >&2; exit 1 ;;
esac

if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Working tree has uncommitted changes. Commit first so the tag matches what students get." >&2
  exit 1
fi

git tag -a "$TAG" -m "Course checkpoint $TAG"
echo "Created $TAG at $(git rev-parse --short HEAD). Push with: scripts/tag_checkpoints.sh --push"
