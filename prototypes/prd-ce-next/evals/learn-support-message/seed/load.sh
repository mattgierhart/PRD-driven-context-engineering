# Sourced by the Learn fixtures. Lays out the example project as it stands when the pilot starts: the
# research, two rules, two values, two metrics, two built features and the finished epic. Fictional.
SEED="$EVALS/learn-support-message/seed"
FEEDBACK=SoT/SoT.customer_feedback.md
cp -R "$EVALS/../examples/signage/after"/. .
cat "$SEED/values.md" >> "$FEEDBACK"
cat "$SEED/features.md" >> PRD.md
cp "$SEED/rules.md" SoT/SoT.BUSINESS_RULES.md
cp "$SEED/metrics.md" README.md
cp "$SEED/tests.md" SoT/SoT.TESTING.md
mkdir -p epics
cp "$SEED/epic.md" epics/EPIC-01-phone-to-every-screen.md

save() {  # commit what the fixture laid out, so `delta --since HEAD` shows only the session's work
  git init -q
  git add -A
  git -c user.email=eval@example.com -c user.name=eval commit -qm "$1"
}
