# Visual quality

What to do, rather than what to avoid. The avoidance list lives in
`anti-slop-patterns.md`.

## Layout

**Give the page a spine.** Most generated layouts are a single centered column of
alternating sections. Choose a structural idea instead and hold it: an asymmetric
grid with a persistent left rail, a two-column editorial split, a full-bleed image
band that recurs, a sidebar index that tracks scroll.

**Use the whole viewport deliberately.** Full-bleed and edge-anchored content is
rare in generated work because centering is safe. One element that breaks the
container does more for character than ten decorations inside it.

**Vary section rhythm.** If every section is `padding: 96px 0` with a centered
heading and three items below, the page has one idea repeated. Alternate density:
a tight technical table after a spacious statement, a single sentence occupying a
whole screen, a wide gallery against a narrow column of text.

**Space is the material.** Space between related items should be visibly smaller
than space between groups. Most generated layouts get this half right and end up
with everything at `gap-6`.

## Colour

- Build from a real source: the product's own UI, a photograph in the hero, an
  industry convention, the founder's material. Not from a hue picker.
- A restrained palette with one committed accent beats a five-colour system. If the
  accent appears more than a few times per screen, it stops being an accent.
- Neutrals carry a temperature. A warm grey ramp and a cool grey ramp produce
  different products; pure `#888` produces neither.
- Check contrast at the point of design: 4.5:1 for body text, 3:1 for large text and
  meaningful UI boundaries. Light grey on white is the most common quality failure in
  generated pages.
- Dark mode is a separate design, not an inverted stylesheet. If you cannot give it
  attention, ship light only.

## Depth and decoration

Every effect should answer "what does this communicate?".

- Shadows model elevation. A menu floating above content casts a shadow; a static
  card in a grid usually does not need one.
- Borders and background shifts separate regions more honestly than shadow walls.
- Blur is for genuine layering: a sheet over content, a sticky bar over scrolled
  text. Blur applied to a static background is texture for its own sake.
- Glow implies emission. A button does not emit light.
- Grain, hairlines, dot grids, and rules are cheap and durable ways to add character
  where glow would be reached for.

## Imagery

- Real product screenshots beat abstract 3D renders, even when the product is ugly.
  Crop into the interesting part instead of showing a whole browser chrome.
- If stock photography is unavoidable, pick one treatment (duotone, heavy crop,
  consistent grain) and apply it to every image so the set looks commissioned.
- Illustration needs a defined system: one line weight, one perspective, one palette.
  Mixed illustration styles read as clip art.
- Set explicit dimensions, serve modern formats, lazy-load below the fold.

## Motion

- Motion clarifies causality. It shows where a panel came from or what changed.
  Decorative entrance animations on every section delay reading.
- Durations of 120–220ms for UI feedback, up to 400ms for larger transitions.
  Standard easing out for entrances, in for exits.
- Scroll-linked reveals: at most one pattern per page, subtle offset, never on
  content the reader needs immediately.
- Honour `prefers-reduced-motion: reduce` with a real fallback, not `animation: none`
  on an element that starts at `opacity: 0`.

## Components

- A card is a container for things that are genuinely peers. Three unrelated items
  wrapped in three identical cards is a layout that gave up. Consider a list, a
  table, a definition list, or one item with real emphasis.
- Badges and pills are for status. When they are used as decoration around the hero
  ("AI-powered", "New", "Beta"), they compete with the headline.
- Icons need a single family and a consistent optical weight. Icons inside rounded
  squares inside cards is the standard generated pattern; usually the icon alone,
  or no icon, is stronger.
- Tables are underrated. Pricing, comparisons, and specs are tabular data and read
  better as a real table than as a card row.
- Forms: label above field, errors below, one column, real autocomplete attributes.

## Craft details

- Focus states must be visible and designed, not the browser default suppressed.
- Hit targets 44px minimum on touch.
- Loading states: skeletons that match the real layout, not a centred spinner.
- Test at 320px, 768px, 1440px, and 2560px. Generated layouts usually break at the
  extremes because only the middle was ever viewed.
- Print stylesheet for anything invoice-like or documentation-like. Rare, cheap,
  and immediately reads as care.
