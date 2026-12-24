#!/usr/bin/env bash
# Seed the workspace with the example project after Explore. There is no product
# type, target or feature yet, so Build is three moves away and Decide comes first.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../examples/signage/after" && pwd)"
cp -R "$SRC"/. .
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the check"
