# Copywriting

The visual layer is usually the second thing that gives an AI-built site away. The
first is the text.

## The test

For every sentence on the page, ask: **could a competitor put their logo on this
without changing a word?** If yes, the sentence carries no information. Rewrite it
with the specific fact, or cut it.

"Streamline your workflow with our powerful platform" survives any logo swap.
"Import a Figma file and get a React component tree you can actually read" does not.

## Phrases that mark generated text

Not a banned-word list to search and replace. Each of these is a symptom: the writer
reached for scale-language because the concrete claim was missing.

*Aspiration filler*: unlock your potential, elevate your workflow, empower your team,
transform the way you work, take it to the next level, supercharge.

*Category inflation*: next generation, cutting edge, game changing, revolutionary,
world class, industry leading, built for the future, reimagined.

*Empty completeness*: everything you need, all-in-one, the only tool you'll ever need,
one platform for all your needs.

*Hedged contrast*: more than just a X, it's not just a X but a Y, powerful yet
simple, simple yet powerful.

*Effort erasure*: seamlessly, effortlessly, with just one click, in seconds (unless
timed), automagically.

*Vague mechanism*: leveraging AI, powered by advanced algorithms, smart technology,
intelligent automation.

The repair is always the same move: replace the adjective with the mechanism, the
number, or the constraint.

| Generated | Rewritten |
| --- | --- |
| Seamlessly integrate with your existing stack | Reads from Postgres, Stripe, and Segment. Others via webhook |
| Powerful analytics at your fingertips | Query 90 days of events without a data team |
| Empower your team to do their best work | Reviewers see the diff and the failing test on the same screen |
| Everything you need to grow | Billing, dunning, and tax handling for 34 countries |
| Next-generation AI-powered search | Search that understands `error 500 checkout` the way your support team does |

## Voice

- Second person for instructions, first person plural only when the company is
  genuinely speaking ("We answer support in under an hour", not "We are passionate").
- Verbs over nominalisations: "deploy in one command", not "the deployment process
  is simplified".
- Concrete nouns over abstractions: "invoice", "pull request", "shift roster", never
  "solution", "offering", "experience".
- Admit limits. "No mobile app yet" builds more trust than any testimonial.
- Match the reader's vocabulary, not the founder's. Developers read `stderr`;
  restaurant owners read "table turnover".

## Punctuation policy

The goal is prose that sounds spoken, not prose with characters removed.

**Em dashes** are the strongest tell, because models use them where a writer
would use a full stop. Fix by splitting or cutting, not by swapping in a comma.

```text
Bad     Build faster — without sacrificing quality
Better  Build faster without sacrificing quality

Bad     We handle billing — so you can focus on the product
Better  We handle billing so you can focus on the product
Better  We handle billing. You focus on the product
```

An em dash is fine when it marks a real interruption in a sentence you would say out
loud, at most once or twice per page.

**En dashes (–)** belong in ranges (`2019–2024`, `Mon–Fri`) and nowhere else. As a
separator between clauses they are simply wrong.

**Decorative separators** (`|`, `•`, `/`, `→`) strung through a headline are layout
work disguised as punctuation. Use two elements and real spacing.

**Terminal periods in short UI copy.** Buttons, labels, nav items, badges, single-line
card titles, tooltips of a few words, and form hints of a fragment take no period.
Full sentences in body copy, paragraphs, and multi-sentence tooltips do.

```text
Bad     Built for modern teams.        Bad     Save changes.
Better  Built for modern teams         Better  Save changes
```

One-line subheads under a hero are the grey area. Decide once, apply site-wide, and
note the choice in the PR.

This is the rule agents break most often, and they break it by fixing only the strings
they happen to look at. Sweep every surface: headings and hero lines, each visual line
of a split headline, buttons and CTAs, nav and footer links, card titles, prices, form
labels and placeholders, tooltips, empty and error states, modal copy, mobile-only
text, `alt` and `aria-label`, page metadata, and content or locale files. Rewrite the
text itself. Hiding a period with CSS, a pseudo-element, or an overlay is not a fix.

```text
Ми вже вміємо AI.   ->  Ми вже вміємо AI
Ідея.               ->  Ідея
```

```bash
python skills/human-web-design/scripts/audit-punctuation.py . --code punct.ui-period
```

**Quotation marks** around ordinary words ("smart" features, our "secret sauce") read
as apologetic. Delete them or commit to the word. Real quotes only for real quotation.

**Exclamation marks**: at most one per page, and only in something a person actually
says. "Welcome back!" in a dashboard is fine. "Powerful features!" is not.

**Ellipses** in marketing copy signal a sentence the writer did not finish. Keep them
for genuinely truncated strings and loading states.

## Micro-copy

- Buttons name the outcome: `Create workspace`, not `Submit`, not `Get started` on
  every button on the page.
- Empty states explain the next action and why the space is empty.
- Errors say what happened, what it means, and what to do. Never "Something went wrong".
- Placeholders are examples (`acme-production`), not repeats of the label.
- Prices show the currency and the period on the same line as the number.

## What the scripts check

`audit-punctuation.py` finds em dashes, misused en dashes, decorative separator runs,
straight quotes in prose, multiple exclamation marks, and terminal periods on display
copy. The period pass runs three ways over each file: inside display elements
(`h1`-`h6`, `button`, `a`, and components named `*Title`, `*Heading`, `*Label`,
`*Badge`, `*Cta`, and similar), across each visual line inside those elements, and over
labelled strings and content files (`title`, `heading`, `subtitle`, `eyebrow`, `cta`,
`alt`, `aria-label`, `placeholder`, and the rest), including JSON and locale files.
Body elements such as `<p>` and `<li>` are held to the short-string rule only, so real
sentences keep their punctuation. `audit-ai-slop.py` carries the phrase list above.
Both report only.
