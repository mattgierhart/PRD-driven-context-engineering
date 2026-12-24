# Sourced by the fixtures of every build-* case, in the empty workspace: the example project after Explore,
# Decide and Shape, with EPIC-01 In Progress, its tests, and its code. The code's tests are stored under
# names that this plugin's own test run does not collect.
SEED="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$SEED/../../../examples/signage/after"/. .
cat "$SEED/values.md" >> SoT/SoT.customer_feedback.md
cat "$SEED/features.md" >> PRD.md
cp "$SEED/rules.md" SoT/SoT.BUSINESS_RULES.md
cp "$SEED/journeys.md" SoT/SoT.USER_JOURNEYS.md
cp "$SEED/tests.md" SoT/SoT.TESTING.md
cp "$SEED/metrics.md" README.md
cp -R "$SEED/epics" epics
cp -R "$SEED/signage" signage
mkdir tests
cp "$SEED/tests/pairing.py" tests/test_pairing.py
cp "$SEED/tests/publish.py" tests/test_publish.py
touch signage/__init__.py tests/__init__.py
printf '__pycache__/\n' > .gitignore
