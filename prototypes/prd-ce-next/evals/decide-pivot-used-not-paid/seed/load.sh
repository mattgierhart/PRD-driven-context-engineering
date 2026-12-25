# Sourced by the two pivot fixtures. Lays out the bike repair shop project after its first price was signed. Fictional.
SEED="$EVALS/decide-pivot-used-not-paid/seed"
FEEDBACK=SoT/SoT.customer_feedback.md
cp -R "$EVALS/shape-value-new-project/seed"/. .
cp "$SEED/README.md" README.md
cat "$EVALS/decide-price-from-market/seed/market.md" >> "$FEEDBACK"
cat "$SEED/the-bet.md" >> "$FEEDBACK"
cat "$SEED/price.md" >> SoT/SoT.BUSINESS_RULES.md

save() {
  git init -q
  git add -A
  git -c user.email=eval@example.com -c user.name=eval commit -qm "$1"
}
