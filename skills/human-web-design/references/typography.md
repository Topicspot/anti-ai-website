# Typography

Type is the fastest way to make a page look chosen or unchosen. It is also the
cheapest fix: two font decisions and a scale change alter the character of a site
more than any amount of gradient work.

## Why the default stack is a problem

Inter, Roboto, Open Sans, Lato, Arial, Helvetica, Poppins, Montserrat and
`system-ui` are not bad typefaces. Inter in particular is excellent, which is why it
is everywhere. The problem is that reaching for them is the *absence* of a decision,
and the reader recognises the result as generic even without naming the font.

Keep a default stack when one of these is true, and say so in the PR:

- the brand's guidelines specify it
- the product is a dense internal tool where a UI-optimised grotesque wins
- an existing codebase already ships it and the task is not a redesign
- performance budget rules out a webfont and the system stack is the honest answer

Otherwise, decide.

## Choosing a pairing

Start from the reference point picked in step 1 of the workflow. Some directions that
are not the SaaS default:

| Direction | Display | Text | Reads as |
| --- | --- | --- | --- |
| Editorial | a high-contrast serif (Playfair, Freight, Source Serif) | a quiet grotesque | magazine, considered, slower |
| Technical | a grotesque with real character (Space Grotesk, Suisse-like, Neue Haas) | same family, tighter tracking | precise, engineered |
| Terminal | a mono (Berkeley, JetBrains, IBM Plex Mono) as display only | a neutral sans for body | developer-native, blunt |
| Swiss | Helvetica-lineage, huge sizes, tight leading | same family | confident, brand-forward |
| Warm | a humanist serif (Lora, Newsreader) | humanist sans | approachable, human services |

Rules of thumb:

- Two families is the working maximum. One family with real weight range often beats
  two, and a superfamily (sans + serif + mono of the same design) is the safe middle.
- Contrast the families on *structure*, not on size. A serif display over a serif body
  from the same designer is a pairing. Two grotesques 10% apart is a mistake.
- Variable fonts give you the weight range without the request count.
- Check the character set before shipping. Cyrillic, Greek, and Central European
  diacritics silently fall back to the system font when unsupported, which undoes the
  decision on exactly the audience that needed it.

## Hierarchy

An intentional scale has *few* steps and *large* jumps. The generic look comes from
six sizes that differ by 2px each.

```css
:root {
  --step--1: clamp(0.83rem, 0.8rem + 0.15vw, 0.9rem);
  --step-0:  clamp(1rem, 0.96rem + 0.2vw, 1.13rem);
  --step-1:  clamp(1.42rem, 1.3rem + 0.6vw, 1.8rem);
  --step-2:  clamp(2.1rem, 1.7rem + 2vw, 3.4rem);
  --step-3:  clamp(3rem, 2rem + 5vw, 6.5rem);
}
```

- Body text sits at 16–20px with a measure of 60–75 characters. Wider is unreadable,
  narrower is a mobile layout on a desktop screen.
- Line height moves inversely to size: ~1.6 for body, ~1.05–1.2 for display.
- Optical tracking: negative for large display (`-0.02em` to `-0.04em`), zero for body,
  positive for small caps and eyebrows.
- Weight carries hierarchy better than size in dense UI. Size carries it better in
  marketing pages.

## Details that separate authored from generated

- Hang the punctuation on pull quotes, use real quotation marks (`"` `"` `'` `'`)
  and a real apostrophe (`'`), never the straight typewriter version in prose.
- Use `text-wrap: balance` on headings and `text-wrap: pretty` on paragraphs to kill
  orphans instead of hand-inserting `<br>`.
- Set `font-variant-numeric: tabular-nums` for anything that changes in place: prices,
  timers, dashboard figures.
- Ligatures and stylistic sets are usually off by default. If you chose the font for
  its alternate `a` or single-storey `g`, turn the set on.
- Do not letterspace lowercase body text. Do letterspace small uppercase labels.
- Headline case should be consistent site-wide: sentence case everywhere, or title
  case everywhere. Mixed case is the most visible sign nobody was directing.

## What the script checks

`audit-text.py` flags default font stacks in CSS, Tailwind config, and font imports,
plus straight quotes in prose. It cannot judge a pairing. It only asks whether a
decision was made.
