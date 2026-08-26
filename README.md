# human-web-design

<!-- human-web-design: allow punct.separator - language switcher, one line by repository convention -->
**English** · [Русский](docs/README.ru.md) · [Українська](docs/README.uk.md) · [简体中文](docs/README.zh-CN.md) · [Español](docs/README.es.md)

[![Agent Skill](https://img.shields.io/badge/agent%20skill-human--web--design-d8501a?style=flat-square)](skills/human-web-design/SKILL.md)
[![Python](https://img.shields.io/badge/python-3.9%2B-4B8BBE?style=flat-square)](https://www.python.org/)
[![CI](https://github.com/Topicspot/anti-ai-website/actions/workflows/ci.yml/badge.svg)](https://github.com/Topicspot/anti-ai-website/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](https://github.com/Topicspot/anti-ai-website/blob/main/LICENSE)

`human-web-design` is an Agent Skill for building web interfaces that read as authored
instead of generated, and for stripping the machine-default tells out of pages that
already exist. Deterministic audits, standard library only.

![audit-ai-slop reporting the generated hero and passing the art-directed one](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/demo.gif)

The recording is generated from real runs by `scripts/demo_gif.py`, so it cannot drift
away from what the audits actually print.

The skill gives an agent four things it does not have by default: art direction it has
to commit to in writing, a typographic system with reasons behind it, copy rules that
force specifics, and three scripts that find the mechanical tells. It works in both
directions: directing new work, and de-slopping work that already shipped.

## Install

One command, for any agent that reads Agent Skills:

```bash
npx skills add Topicspot/anti-ai-website
```

Pick the agents in the prompt, or name them directly:

```bash
# personal install for Claude Code and Codex, no prompts
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

The canonical copy lands in `~/.agents/skills/human-web-design`, which Codex reads, and
Claude Code gets a symlink at `~/.claude/skills/human-web-design`. Drop `--global` to
install into the current project instead. Manual install, submodules, other runtimes,
pre-commit, and CI: [`docs/installation.md`](docs/installation.md).

Requirements: Python 3.9 or newer for the audits. No packages, ever.

## Quickstart

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cd anti-ai-website

# the same hero, before and after art direction
python skills/human-web-design/scripts/audit-ai-slop.py examples/generated/       # exit 1
python skills/human-web-design/scripts/audit-ai-slop.py examples/human-directed/  # exit 0

# a report a person can read
python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
```

## Why this exists

AI-generated sites fail in a recognisable way. Not broken, average: centered sections,
Inter, a violet gradient, three rounded cards with icons in squares, and a headline
that says `elevate your workflow`. Every individual choice is defensible. Together they
say that nobody decided anything.

The single rule in this skill is **specificity over statistical defaults**. A violet
gradient is fine when the brand owns violet. A card is fine when the items are peers.
A terminal period is fine in a sentence. The problem is reaching for them because they
are what gets produced by default.

This repository deliberately avoids becoming its own list of prohibitions. Every
pattern in the catalogue carries the case where it is the right answer.

## Two ways in

| Situation | What the skill does |
| --- | --- |
| New page, new section, new site | Forces five art-direction answers before code, then routes the agent to the reference it needs for the task in hand |
| "Make this stop looking AI-generated" | Scope, scan, triage, report, then the smallest fix that removes the tell. Report before edit, never a mass rewrite |

## What it changes

| Before the skill | After |
| --- | --- |
| `font-family: Inter, system-ui` | a family chosen for the product, recorded with the reason |
| "Unlock your potential — seamlessly." | "Cover a load in four keystrokes instead of nine phone calls" |
| Three identical feature cards | a table, a list, or one item with real emphasis |
| Violet gradient plus ambient glow | colour taken from the product, the industry, or the photography |
| "Trusted by 10,000+ teams" | a claim that can be verified, or an honest empty state |
| `Get started` on every button | button labels that name the outcome |

Side by side, as running code: [`examples/generated/hero.tsx`](examples/generated/hero.tsx)
against [`examples/human-directed/hero.tsx`](examples/human-directed/hero.tsx). The first
is reported by all three audits. The second is clean.

## Examples

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Built for modern teams.
+ Built for modern teams

- Seamlessly integrates with your existing stack
+ Reads from Postgres, Stripe, and Segment. Others via webhook
```

More pairs, covering typography, cards, hero composition, calls to action, and feature
copy: [`docs/examples.md`](docs/examples.md).

## What the skill checks

Three self-contained scripts, standard library only. They report with file, line, and
column. They never rewrite your files.

| Script | Looks for |
| --- | --- |
| [`audit-punctuation.py`](skills/human-web-design/scripts/audit-punctuation.py) | em dashes, en dashes used as separators, decorative separators, scare quotes, exclamation pile-ups, terminal periods on short UI strings |
| [`audit-text.py`](skills/human-web-design/scripts/audit-text.py) | default font stacks and imports, bare system stacks, missing type decisions, too many families, low-contrast body text |
| [`audit-ai-slop.py`](skills/human-web-design/scripts/audit-ai-slop.py) | violet gradients and gradient-clipped headlines, ambient glow, glassmorphism, pastel icon tiles, coloured left-border callouts, pulsing status dots, oversized radii and shadows, kickers, 01/02/03 markers, badge and card repetition, emoji as UI, unverifiable metrics, generic marketing phrasing |

```console
$ python skills/human-web-design/scripts/audit-punctuation.py examples/generated/
examples/generated/hero.tsx:15:31  punct.em-dash  em dash: split the sentence or cut the weaker half instead of swapping the character
    Unlock your potential — seamlessly.
examples/generated/hero.tsx:26:20  punct.ui-period  <button> copy ends with a period: display and short UI copy take none
    Get started.
```

Exit codes: `0` clean, `1` findings, `2` usage error. Flags: `--format json`, `--html`,
`--ext`, `--exclude`, `--code`, `--max-findings`, `--quiet`.

`--code punct.ui-period` narrows a run to one rule, which is how the terminal-period
gate is enforced: headings, buttons, labels, and other display copy take no full stop,
in JSX, in HTML, and in JSON or locale content files.

`--html reports/slop.html` writes a self-contained report, grouped by file, with no
scripts and no external requests. It is the artefact to hand to whoever owns the page:

![the HTML report grouped by file, with rule codes and source excerpts](https://raw.githubusercontent.com/Topicspot/anti-ai-website/main/assets/html-report.png)

The full rule index lives in
[`references/anti-slop-patterns.md`](skills/human-web-design/references/anti-slop-patterns.md#code-index).

A finding is a question, not a verdict. When the pattern is the right answer, keep it
and say why on the line:

```tsx
{/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
```

Suppressions without a reason are ignored and still report.

## Repository structure

```text
skills/human-web-design/
├── SKILL.md                    entry point, workflow, non-negotiables
├── references/
│   ├── typography.md           font choice, scale, hierarchy, details
│   ├── copywriting.md          voice, phrase repairs, punctuation policy
│   ├── anti-slop-patterns.md   the pattern catalogue with repairs
│   ├── visual-quality.md       layout, colour, depth, motion, components
│   └── qa-checklist.md         pre-ship pass and suppression rules
└── scripts/                    the three audits

docs/                           installation, examples
examples/                       generated and human-directed versions of one hero
tests/                          unittest suite for the scripts and the skill structure
tools/validate-skill.py         Agent Skill structure and frontmatter validator
```

Progressive disclosure is the point: `SKILL.md` stays short and tells the agent which
reference to load for the task in front of it.

## Validation

```bash
python tools/validate-skill.py skills/human-web-design
python -m unittest discover -s tests -v
```

The validator checks the frontmatter, the kebab-case name against the directory name,
referenced paths, and that every script compiles. If the upstream `skills-ref` CLI is
on PATH it also runs `skills-ref validate`; when it is absent the validator says so
rather than implying the official check ran.

CI runs both on every push and pull request, plus the audits against the two example
directories, so a regression in a rule shows up as a failing test.

## Use it in CI

The repository ships its own composite action:

```yaml
- uses: actions/checkout@v4
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
```

Report without blocking the build, and keep the HTML reports as artefacts:

```yaml
- uses: Topicspot/anti-ai-website@main
  with:
    path: src
    audits: ai-slop,punctuation
    html-report: reports
    fail-on-findings: "false"
- uses: actions/upload-artifact@v4
  with:
    name: human-web-design
    path: reports
```

The action outputs `findings`, the total across the audits that ran.

## Contributing

Issues and pull requests are welcome, particularly rewrites that make the guidance more
specific. [`CONTRIBUTING.md`](CONTRIBUTING.md) has the details. One thing to know before
opening a PR: a new prohibition is not automatically an improvement. Rules here have to
carry the case where the pattern is correct.

## License

MIT. See [`LICENSE`](LICENSE).
