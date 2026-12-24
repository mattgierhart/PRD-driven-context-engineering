#!/usr/bin/env bash
# Seed the workspace with the example project after Explore, as a git repo.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../examples/signage/after" && pwd)"
cp -R "$SRC"/. .
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before decide"
