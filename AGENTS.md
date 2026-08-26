# human-web-design

An Agent Skill that directs web interface work away from generated defaults, plus three
audits that report the mechanical tells. Python 3.9 or newer, standard library only.

## Commands

- `bash scripts/check.sh` is the full gate and must pass before a commit.
- `python3 -m unittest discover -s tests` for the tests alone.
- `python3 tools/validate-skill.py skills/human-web-design` for the skill structure.

## Conventions

- No third-party packages, in the skill or in the audits. Standard library only, so the
  scripts run wherever the agent already runs.
- `SKILL.md` stays short and routes to one reference; detail belongs in
  `skills/human-web-design/references/`.
- Every pattern in the catalogue carries the case where it is the right answer. A new
  prohibition without that case is not an improvement.
- Audits report with file, line and column, and never rewrite files. Exit codes: `0` clean,
  `1` findings, `2` usage error.
- Add a test in `tests/test_audits.py` for every new rule, both a finding and a clean case.
- English text takes no em dashes, and display copy takes no terminal period. The repository
  is checked by its own rules.
