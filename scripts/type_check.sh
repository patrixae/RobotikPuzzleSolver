#!/bin/bash
set -e
CURRENT_DIR=$(pwd)
cleanup() {
    cd "$CURRENT_DIR"
}
trap cleanup EXIT

GIT_ROOT=$(git rev-parse --show-toplevel)
if [ -z "$GIT_ROOT" ]; then
  echo "Not in a Git repository"
  exit 1
fi
cd "$GIT_ROOT"

mypy --explicit-package-bases puzzle_solver/
