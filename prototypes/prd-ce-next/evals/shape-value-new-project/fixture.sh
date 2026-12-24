#!/usr/bin/env bash
# A small project of its own, as a git repo: bike repair shops that phone customers when a bike is ready. The
# playbooks' examples are about screens in cafés, so nothing here can be copied from them.
set -euo pipefail
cp -R "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/seed"/. .
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before shape"
