#!/bin/bash
source "$(dirname $0)/run_in_root.sh"

mypy --explicit-package-bases puzzle_solver/
