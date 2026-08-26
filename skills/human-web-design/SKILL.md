---
name: human-web-design
description: >-
  Art-direct web interfaces and marketing copy so they read as authored rather than
  generated, and strip the machine-default tells out of work that already exists. Use
  when building, reviewing, or rewriting a website, landing page, UI section, or product
  copy, and when the user asks to kill AI slop, de-slop a page, or make something stop
  looking AI-generated (violet gradients, gradient-clipped headlines, pastel icon tiles,
  card walls, stock font stacks, invented stat rows, kickers, emoji as icons, em-dash
  marketing prose).
license: MIT
---

# Human Web Design

Most AI-built websites fail in the same way. They are not broken, they are *average*:
the layout is a stack of centered sections, the font is Inter, the hero says "elevate
your workflow", the accent is a violet gradient, and every third element is a rounded
card with an icon in a square. Nothing is wrong. Nothing is chosen either.

This skill exists to force choices.

Two ways in:

- **Direct** new work: start at the workflow below, step 1.
- **De-slop** work that already exists (the usual request: "make this not look
  AI-generated"): jump to *Retrofit an existing project*, then come back to step 4.

## The one rule

**Specificity over statistical defaults.**

Every visual and verbal decision must be traceable to something true about *this*
product, audience, or brand. If the only reason a decision exists is "this is what
gets produced by default", it is the wrong decision, even when it looks fine.

The inverse also holds: a violet gradient, a rounded card, a centered hero, and a
terminal period are all legitimate when there is a reason. This skill does not ban
patterns. It bans unexamined ones.

## Workflow

Work in this order. Do not skip step 1. Art direction decided after the code is
written turns into a repaint job.

### 1. Establish direction before writing code

Write down (in the PR description, a design note in the repository, or a comment)
short answers to:

- Who reads this, in what mood, on what device?
- What is the single claim the first screen must land?
- What is the reference point? A magazine, a terminal, a catalogue, a poster,
  an industrial spec sheet, a bank statement? Pick something outside the SaaS-landing
  genre so the layout has somewhere to go.
- What are the three type/colour/space decisions that make it recognisable?
- What is deliberately absent? (No testimonials until real ones exist. No metrics
  until they are measured.)

Five bullets are enough. If you cannot answer them, you are not ready to design.

### 2. Build with the reference material open

Load the reference that matches what you are doing. Do not load all of them.

| Task | Read |
| --- | --- |
| Choosing fonts, sizes, spacing, hierarchy | `references/typography.md` |
| Writing or rewriting any user-facing text | `references/copywriting.md` |
| Punctuation and micro-copy mechanics | `references/copywriting.md` (punctuation section) |
| Layout, colour, depth, decoration, component patterns | `references/visual-quality.md` |
| Recognising and repairing the standard AI patterns | `references/anti-slop-patterns.md` |
| Final pass before shipping or opening a PR | `references/qa-checklist.md` |

### 3. Run the deterministic audits

The scripts find the mechanical problems so your attention goes to the ones that
need judgement. They report; they never rewrite.

```bash
python skills/human-web-design/scripts/audit-punctuation.py src/
python skills/human-web-design/scripts/audit-text.py src/
python skills/human-web-design/scripts/audit-ai-slop.py src/
```

Each exits `0` when clean, `1` when it has findings, `2` on a usage error, so they
compose in CI and pre-commit hooks. Findings print as `path:line:col  code  message`.

A finding is a question, not a verdict. When a hit is justified, keep it and silence
it with an inline `human-web-design: allow <code> — <reason>` comment on the line or
the line above. The reason is required; the scripts ignore bare suppressions. See
`references/qa-checklist.md` for the suppression rules.

### 4. Rewrite, do not substitute

The failure mode when fixing this class of problem is mechanical replacement:
swapping every `—` for a comma, every banned word for a synonym, Inter for a
different grotesque. That produces the same page with a different texture.

Fix at the level above the finding:

- An em dash usually marks a sentence carrying two ideas. Split it, or cut the
  weaker half.
- A banned phrase usually marks a claim the writer could not make concrete.
  Replace it with the specific fact, or delete the line.
- A default font usually marks a skipped decision, not a bad font. Decide.

Subtraction is the cheapest repair and usually the right one. Before adding a
component, a wrapper, an animation, or a dependency to fix a section, delete the
decoration and see whether the section still needs help.

## Retrofit an existing project

Cleaning up a page someone already shipped is a different job from designing one.
Report before you edit, and keep the diff small.

1. **Scope.** Agree what is in scope. Application and site source only: skip
   `node_modules`, `dist`, `build`, `vendor`, lockfiles, and minified bundles (the
   audits already exclude these). Ask if the repository holds several apps.
2. **Scan.** Run all three audits over the scope, in JSON when you want to triage
   mechanically, and with `--html` when a person needs to read the result:

   ```bash
   python skills/human-web-design/scripts/audit-ai-slop.py src/ --html reports/slop.html
   ```

3. **Triage.** Open every file and decide *default* or *decision*. This is the step
   a linter cannot do. Brand tokens, a chosen typeface, a logo, an illustration
   somebody drew: keep them, even when they match a pattern in the catalogue. Flag
   only what nobody chose.
4. **Report first.** Give the owner a grouped summary before touching anything:
   pattern, confirmed `file:line` hits, one sentence of why, and the proposed repair.

   ```text
   slop.gradient      src/Hero.tsx:12   violet-to-blue hero          -> one solid accent
   slop.gradient-text src/Hero.tsx:31   gradient-clipped headline    -> solid ink, larger
   slop.left-border   src/Note.tsx:8    3 coloured callouts          -> 1 aside, rest body
   slop.metric        copy/home.md:24   "10,000+ teams"              -> real number or cut
   ```

   Then ask which groups to apply, or whether to go ahead with all of them.
5. **Fix the smallest thing that removes the tell.** Edit shared tokens and
   components before call sites. Never invent brand colours: propose neutrals plus
   the accent the project already owns and let the owner confirm. Keep the meaning of
   copy, make it specific, do not just delete it. Re-run the audits and report what
   you deliberately left, with the reason.

**Guardrails.** Small reviewable diffs, no reformatting of untouched code, no
`git add -A`, no new dependencies for this work, and no rewrite of a file you did not
read. A clean audit is not the same as a better page: look at the rendered result
when a dev server exists.

## Blocking gate: no terminal periods in display copy

This one is not judgement, it is a gate. A heading, subheading, button, link, label,
badge, card title, nav item, price, tooltip, placeholder, alt text, or any other short
piece of screen copy ends without a full stop. Body paragraphs and multi-sentence text
keep their punctuation as normal.

```text
Ми вже вміємо AI.   ->  Ми вже вміємо AI
Ідея.               ->  Ідея
Built for teams.    ->  Built for teams
```

A headline split across visual lines takes no period on any line either, and neither
does the last one.

Before you call the work finished:

1. Scan every source of visible strings, recursively: components and pages, layouts,
   content and locale files (`.json`, `.md`, `.mdx`, `.ts` data files), metadata,
   `alt`, `aria-label`, `title`, `placeholder`, form labels, error and empty states,
   modals, footers, and anything rendered only on mobile.

   ```bash
   python skills/human-web-design/scripts/audit-punctuation.py . --code punct.ui-period
   ```

2. Fix the source text. Never hide a period with CSS, a pseudo-element, a clipped
   overflow, or a coloured overlay. If it renders, it exists.
3. Re-run the audit and open the rendered page. The gate passes when the audit exits
   `0` on this code and the rendered screen shows no unwanted final periods.

Keep the period when it genuinely belongs: inside a real sentence, in an abbreviation,
in a decimal, in quoted prose, in legal text. When a display string keeps one on
purpose, say why with an inline suppression rather than leaving it unexplained.

## Non-negotiables

These are the few hard rules. Everything else is judgement.

1. **No invented evidence.** No fabricated testimonials, logos, customer counts,
   star ratings, uptime figures, or benchmark numbers. Ship the empty state instead.
2. **No decoration that survives a "what does this communicate?" question.** If the
   glow, the blur, the floating orb, or the noise layer has no answer, delete it.
3. **Accessibility is part of the design, not a later audit.** Real text contrast,
   visible focus states, keyboard order, alt text, motion that respects
   `prefers-reduced-motion`.
4. **Content first, then layout.** Write the real words before choosing the grid.
   Lorem ipsum hides the fact that the section has nothing to say.
5. **Emoji are not an icon system.** They are inconsistent across platforms and read
   as filler. Use a real icon set, or nothing.

## When the skill does not apply

- Rebuilding an existing brand's site: the brand's fonts, colour, and voice win,
  even when they overlap this document's warning list. Document the constraint and
  apply the rest.
- Internal tools and admin panels: clarity and density beat art direction. Use
  `references/visual-quality.md` selectively and skip the editorial parts.
- Prototypes thrown away within a day.

## Repository layout

```text
skills/human-web-design/
├── SKILL.md
├── references/
│   ├── typography.md
│   ├── copywriting.md
│   ├── anti-slop-patterns.md
│   ├── visual-quality.md
│   └── qa-checklist.md
└── scripts/
    ├── audit-punctuation.py
    ├── audit-text.py
    └── audit-ai-slop.py
```
