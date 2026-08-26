# Contributing

Thanks for looking. This repository is small on purpose, so contributions are easy to
review when they arrive with a clear reason.

## What maintainers care about

1. **Specificity beats prohibition.** The philosophy of the skill is specificity over
   statistical defaults. A pull request that adds `never use purple` will be closed. A
   pull request that explains when a purple gradient is the right answer and when it is
   a reflex will be merged.
2. **Every rule carries its exception.** If a pattern is worth naming, it is worth
   saying where it is correct.
3. **Deterministic beats advisory.** If a rule can be checked by a script, it belongs
   in a script.
4. **The skill stays short.** `SKILL.md` is the entry point, not the manual. Detail
   goes into `references/`.
5. **The repository takes its own advice.** Docs and examples pass the audits, or carry
   a justified suppression.

## Setup

Nothing to install. Python 3.9 or newer, standard library only.

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd human-web-design
python -m unittest discover -s tests -v
python tools/validate-skill.py skills/human-web-design
```

## Changing the skill

`skills/human-web-design/SKILL.md` is the file an agent always loads, so it stays
focused: the rule, the workflow, the routing table, the non-negotiables. Before adding
to it, ask whether the material belongs in a reference instead.

Frontmatter rules the validator enforces:

- `name` is lowercase kebab-case and matches the directory name
- `description` is one paragraph, under 1024 characters, and says when to use the skill
- both fields are required

## Adding a reference

References are loaded on demand, one per task type. Add a new file only when the
material does not fit an existing one, and register it in the routing table in
`SKILL.md`, otherwise nothing will ever load it.

Keep the shape of the existing files: what to do, when the opposite is correct, and
concrete before and after pairs rather than prose.

## Adding or changing a script

The three audits are self-contained by design. Each is generated from the same core
plus its own checks, but ships as one file so it can be copied into any repository and
run with no packages.

Requirements for a check:

- deterministic, no network, no writes to the scanned tree
- reports `path:line:col  code  message`, never rewrites source
- has a stable code in the `area.check` form, for example `punct.em-dash`
- respects inline suppressions through the shared `suppressed()` helper
- exits `0` clean, `1` findings, `2` usage error
- comes with a test in `tests/test_audits.py` covering a hit and a legitimate miss

A check that fires on well-designed code is a bug. Prefer a narrow rule with a low false
positive rate over a broad one that teams learn to suppress.

## Adding an example

Examples earn their place by being scanned in CI. A generated sample belongs in
`examples/generated/` and must be reported by the audits; the rewrite belongs in
`examples/human-directed/` and must be clean. Keep both realistic and short.

## Pull requests

- Branch from `main`, one topic per pull request
- Run `bash scripts/check.sh` before pushing, the same list CI runs
- Describe the design reasoning, not only the diff
- Update `CHANGELOG.md` under `Unreleased` for anything user visible
- If you change terminal output, regenerate the demo with `python scripts/demo_gif.py`
  (needs Pillow). The GIF is recorded from real runs, never drawn by hand.

The pull request template asks for the reasoning behind a rule change. It is the part
reviewers read first.

## Reporting a pattern

Found a generated pattern the skill misses, or a check that fires on good work? Open an
issue with the smallest snippet that shows it. Both directions are useful; false
positives are treated as bugs.

## Code of conduct

Participation is covered by [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
