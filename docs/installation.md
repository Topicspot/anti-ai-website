# Installation

The skill is a directory of plain files. Installing it means putting
`skills/human-web-design/` somewhere the agent looks for skills, and making sure the
scripts can run with a system Python.

## Requirements

- Python 3.9 or newer for the audit scripts (standard library only, no packages)
- An agent runtime that reads Agent Skills, or any workflow where you paste
  `SKILL.md` into the system prompt

## The one-command install

The [`skills` CLI](https://github.com/vercel-labs/skills) reads this repository
directly, finds the skill under `skills/`, and installs it for the agents you pick:

```bash
npx skills add Topicspot/anti-ai-website
```

Non-interactive, for a personal install into Claude Code and Codex:

```bash
npx skills add Topicspot/anti-ai-website --agent claude-code --agent codex --global --yes
```

What that produces, as of the run this was written from: the canonical copy at
`~/.agents/skills/human-web-design` (the location Codex reads for user-level skills)
and a symlink at `~/.claude/skills/human-web-design`. Without `--global` the same
layout is created inside the current project. `--copy` replaces the symlinks with
independent copies. `--list` shows what the repository offers without installing it.

## Get the files manually

```bash
git clone https://github.com/Topicspot/anti-ai-website.git
cp -r anti-ai-website/skills/human-web-design ~/.your-agent/skills/
```

Or add the repository as a submodule when you want updates to stay tracked:

```bash
git submodule add https://github.com/Topicspot/anti-ai-website.git vendor/human-web-design
ln -s ../vendor/human-web-design/skills/human-web-design .agent/skills/human-web-design
```

## Where the skill goes

Skill discovery differs between clients, and this repository does not claim support
for clients it has not been tested against. The layout below is what every Agent
Skills implementation expects; the parent directory is the part that varies.

```text
<skills root>/
└── human-web-design/
    ├── SKILL.md          <- the only mandatory file
    ├── references/
    └── scripts/
```

Common skills roots:

| Environment | Skills root |
| --- | --- |
| Claude Code (project) | `.claude/skills/` |
| Claude Code (personal) | `~/.claude/skills/` |
| Codex (repository) | `.agents/skills/` |
| Codex (personal) | `~/.agents/skills/` |
| Agents exposing a plugin or skills folder | the folder that runtime documents |
| Anything else | wherever your runtime loads skill directories from |

Check your client documentation for the exact path. If a runtime supports skills but
uses a different root, the directory contents do not change.

## Using it without a skills runtime

`SKILL.md` is readable on its own. Paste it into the system prompt, or reference it
in a task:

```text
Follow skills/human-web-design/SKILL.md. Redesign the hero in src/app/page.tsx,
then run the three audit scripts and report what you kept and why.
```

## Running the audits directly

The scripts are useful outside any agent, as a lint pass on a frontend repository:

```bash
python skills/human-web-design/scripts/audit-punctuation.py src/
python skills/human-web-design/scripts/audit-text.py src/ --format json
python skills/human-web-design/scripts/audit-ai-slop.py . --exclude storybook
```

Exit codes: `0` clean, `1` findings, `2` usage error.

### As a pre-commit hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: human-web-design
        name: human web design audits
        entry: python skills/human-web-design/scripts/audit-ai-slop.py
        language: system
        types: [text]
        pass_filenames: true
```

### In CI

```yaml
- name: Design audits
  run: |
    python skills/human-web-design/scripts/audit-punctuation.py src/
    python skills/human-web-design/scripts/audit-text.py src/
    python skills/human-web-design/scripts/audit-ai-slop.py src/
```

Start with the audits as a non-blocking report on an existing codebase. Turning them
into a hard gate before the backlog of findings is triaged only teaches the team to
suppress them.
