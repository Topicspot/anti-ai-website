# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `scripts/check.sh`, the local quality gate, a superset of CI: skill structure, tests,
  both example directories, `--help` on every audit, ruff and markdownlint when present.
- `scripts/demo_gif.py`, which renders `assets/demo.gif` from real audit runs, so the
  README recording cannot drift away from the output the audits produce.
- `AGENTS.md` and `CLAUDE.md`, so the repository is worked on by the same conventions it
  documents, plus `.pre-commit-config.yaml`, `.ruff.toml` and `.markdownlint-cli2.jsonc`.

### Changed

- README and the four translations follow the house layout: package name as the title, one
  language switcher line, four badges, no tagline blockquote.
- Issue templates and the pull request template moved under `.github/`, where GitHub reads
  them from a single place.
- Sources formatted with ruff and cleaned of lint findings, behaviour unchanged, tests and
  audit exit codes verified before and after.

## [0.3.0] - 2026-08-26

### Added

- Terminal periods are now a blocking gate in `SKILL.md`, with the full list of visible
  surfaces to sweep and the rule that the source text is rewritten, never hidden with CSS.
- `--code` on all three audits, so a run can be narrowed to one rule such as
  `punct.ui-period` for the gate.
- Markdown headings are checked for terminal periods; fenced examples are ignored.

### Changed

- `punct.ui-period` rewritten. It now reads three ways: display elements (`h1`-`h6`,
  `button`, `a`, and components named `*Title`, `*Heading`, `*Label`, `*Badge`, `*Cta`),
  every visual line inside them so split headlines are caught line by line, and labelled
  strings in attributes and content files including JSON and locale files. Length no
  longer excuses a heading, while body elements keep the short-string rule so real
  sentences are left alone.
- Repository references point at `Topicspot/anti-ai-website`.

## [0.2.0] - 2026-08-26

### Added

- A retrofit mode in `SKILL.md`: scope, scan, triage, report, fix, with guardrails for
  working in someone else's repository. Merged from the `kill-ai-slop` skill.
- Eleven pattern checks adopted from the same catalogue: `slop.gradient-text`,
  `slop.pastel-tile`, `slop.left-border`, `slop.status-dot`, `slop.over-round`,
  `slop.big-shadow`, `slop.kicker`, `slop.section-number`, `type.serif-italic`, plus
  Space Grotesk, Manrope, DM Sans, Plus Jakarta Sans and Outfit in the default-family
  list and twenty more phrases in the copy check.
- `--html PATH` on all three audits: a self-contained report with no scripts and no
  external requests.
- `action.yml`, a composite GitHub Action wrapping the audits, with `audits`,
  `html-report` and `fail-on-findings` inputs and a `findings` output.
- A code index in `references/anti-slop-patterns.md` mapping every finding code to its
  pattern entry.
- Russian, Ukrainian, Spanish and Simplified Chinese translations of the README.
- An animated demo of a real audit run in the README.

### Changed

- The longest matching phrase wins in the copy check, so one line no longer reports
  twice for nested phrases.
- A card shell needs three class tokens before it counts toward `slop.card-wall`, which
  stops icon tiles being counted as cards.
- `examples/generated/hero.tsx` carries the new tells, so the fixtures still cover
  every check.

## [0.1.0] - 2026-08-26

First public version.

### Added

- `skills/human-web-design/SKILL.md`, an Agent Skill built on one rule: specificity
  over statistical defaults. Workflow, routing table, and non-negotiables.
- Five references loaded on demand: typography, copywriting including the punctuation
  policy, the anti-slop pattern catalogue, visual quality, and a pre-ship QA checklist.
- Three self-contained audit scripts with stable finding codes, JSON output, and
  justified inline suppressions: `audit-punctuation.py`, `audit-text.py`,
  `audit-ai-slop.py`.
- `tools/validate-skill.py`, which validates frontmatter and skill structure and defers
  to the upstream `skills-ref` CLI when it is installed.
- A generated hero and its art-directed rewrite in `examples/`, used as CI fixtures.
- Installation guide and a before and after example set in `docs/`.
- A unittest suite covering the checks, the suppression contract, the output format,
  and the skill structure.
- Continuous integration running the validator, the tests, and the audits against both
  example directories.

[Unreleased]: https://github.com/Topicspot/anti-ai-website/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/Topicspot/anti-ai-website/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Topicspot/anti-ai-website/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Topicspot/anti-ai-website/releases/tag/v0.1.0
