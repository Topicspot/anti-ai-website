#!/usr/bin/env bash
# Local quality gate. It is a superset of the CI workflow: the skill validator, the test
# suite and the audits against both examples are the steps CI also runs, the rest catch
# problems before the push. Requires: python3; npx (markdownlint) and ruff optional.
set -uo pipefail

SKILL="skills/human-web-design"
FAILED=0
step() {
  local name="$1"
  shift
  echo "==> $name"
  if "$@"; then echo "OK"; else echo "FAILED: $name"; FAILED=1; fi
}

step "skill structure" python3 tools/validate-skill.py "$SKILL"
step "unittest" python3 -m unittest discover -s tests

audits_report_generated() {
  local status=0
  for script in "$SKILL"/scripts/audit-*.py; do
    python3 "$script" examples/generated --quiet
    [ $? -eq 1 ] || status=1
  done
  return $status
}
step "audits report the generated example" audits_report_generated

audits_clean_on_directed() {
  for script in "$SKILL"/scripts/audit-*.py; do
    python3 "$script" examples/human-directed || return 1
  done
}
step "audits are clean on the art-directed example" audits_clean_on_directed

usable_interface() {
  for script in "$SKILL"/scripts/audit-*.py; do
    python3 "$script" --help > /dev/null || return 1
  done
}
step "scripts expose a usable interface" usable_interface

if command -v ruff >/dev/null 2>&1; then
  step "ruff format --check" ruff format --check .
  step "ruff check" ruff check .
else
  echo "==> ruff: SKIPPED (not installed)"
fi

if command -v npx >/dev/null 2>&1; then
  step "markdownlint" npx -y markdownlint-cli2 "**/*.md"
else
  echo "==> markdownlint: SKIPPED (npx not installed)"
fi

exit $FAILED
