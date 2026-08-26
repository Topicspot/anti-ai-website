# Anti-slop patterns

A catalogue of the patterns that recur in AI-generated web work. None of them is
forbidden. Each entry names the pattern, says when it is actually justified, and
gives the repair when it is not.

Read this as a diagnostic list, not a rulebook.

---

## The patterns

### Violet-to-blue gradient

*Why it recurs*: it is the statistical centre of "modern tech" in training data.

*Justified when*: the brand owns that colour, the gradient encodes something (a
progress ramp, a data scale), or the page is genuinely about a violet product.

*Repair*: pick a palette from a real source (photo, product UI, industry
convention). If a gradient is wanted, make it unusual: one hue with a value shift,
a duotone from the hero image, a gradient across a large type block rather than a
background.

---

### Glow behind everything

*Why it recurs*: fills empty space without a layout decision.

*Justified when*: something emits light in the fiction of the design, such as a screen, a
flame, a laser, an active state that must read at a glance.

*Repair*: delete it and look at the composition underneath. If the section collapses
without the glow, the section had no structure. Add contrast, scale, or an image
instead.

---

### Glassmorphism on static surfaces

*Justified when*: a real layer floats over real content and the blur communicates
depth, such as a sticky nav over an image, a sheet over a map.

*Repair*: solid surfaces with a considered border and background shift.

---

### The card wall

Rows of identical rounded cards, each with an icon in a rounded square, a three-word
title, and two lines of grey text.

*Justified when*: the items are true peers, of similar weight, and the reader will
scan rather than read.

*Repair*: ask what the items actually are. Sequential steps want numbers and a line.
Comparable specs want a table. One important item and three minor ones want emphasis,
not equality. Long descriptions want a list.

---

### Three of everything

Three features, three tiers, three testimonials, three steps.

*Justified when*: there are three.

*Repair*: say the true number. Two strong features beat three where the last one was
invented to complete the row.

---

### Badge spam

`New` `AI-powered` `Beta` `#1` stacked around a headline.

*Justified when*: the badge carries status the reader acts on.

*Repair*: keep at most one, above the headline, small, and only if it is true.

---

### The generic SaaS hero

Centered eyebrow pill, centered headline with a gradient word, centered subhead,
two buttons, a floating dashboard screenshot with a glow under it.

*Justified when*: essentially never as a whole; individual parts are fine.

*Repair*: change one structural thing. Left-align and let an image take the right
half. Put the product screenshot full-bleed and the words over it. Lead with a
sentence of real copy at display size and no image at all. Make the first screen
answer "what is it" in the reader's words.

---

### Emoji as an icon system

*Justified when*: the product's own content is emoji (a reactions feature), or a
single emoji in a genuinely conversational line.

*Repair*: one icon family, consistent weight. Or nothing, since most lists do not need
icons.

---

### Fake evidence

Invented testimonials with generated avatars, logo walls of companies that are not
customers, "10,000+ teams", "99.99% uptime", star ratings.

*Justified when*: never. This is the hard rule in the skill.

*Repair*: design the honest state. A single real quote, a link to a public case, a
"we launched last month" line. Empty is better than false, and reads better too.

---

### Bento grid by default

*Justified when*: the items genuinely differ in importance and the varied cell sizes
encode that difference.

*Repair*: if every cell holds the same kind of thing, it is a card wall with extra
steps. Use a straightforward grid or a list.

---

### Centered everything

*Justified when*: short, poster-like pages; a single statement; a form.

*Repair*: centre the exception, not the rule. Long text is unreadable centered.

---

### Icon-in-rounded-square

*Repair*: try the icon alone at a larger size, or a number, or drop it. If the
container stays, vary it (a rule above the title, a hairline box, a coloured letter).

---

### Section title, subtitle, grid, repeated

Every section with a centered eyebrow, an H2, a grey subtitle, and a grid below.

*Repair*: change the shape of at least every other section. One section as a full
table, one as a single quote, one as a wide image with a caption.

---

### Grey-on-white body text

`text-gray-400` on white for anything the reader must read.

*Repair*: body text at full contrast. Use size and weight for hierarchy, not opacity.

---

### Decorative AI language

"Powered by AI", "AI-driven insights", floating "AI" chips.

*Justified when*: the reader chooses the product because of the model, and the copy
says what the model actually does.

*Repair*: describe the behaviour. "Drafts the reply from the last three tickets"
tells the reader more than "AI-powered support".

---

### Feature list of adjectives

"Fast. Secure. Scalable."

*Repair*: numbers and mechanisms. "p95 under 120ms", "SOC 2 report on request",
"runs on one box until 50k users".

---

### Gradient-clipped headline

`bg-clip-text text-transparent` across an `h1`.

*Why it recurs*: it makes a weak headline look designed without changing the words.

*Justified when*: the gradient is the brand mark itself, on one element, once.

*Repair*: solid ink, one step larger, and better words. If the headline needs a
gradient to hold attention, the sentence is the problem.

---

### Pastel icon tile

A 48px `rounded-xl` block tinted `bg-violet-100` with an icon centred in it, repeated
down the page.

*Justified when*: the tint encodes a category the reader has learned, and the legend
exists somewhere.

*Repair*: the icon alone on the page surface, or a number, or nothing. A tint that
means nothing is noise with rounded corners.

---

### Coloured left-border callout

`border-l-4 border-blue-500 bg-blue-50`, three or four per page.

*Justified when*: one aside genuinely sits outside the flow, such as a warning that
changes what the reader should do.

*Repair*: keep at most one per page. Everything else is body text or a real component
(a warning, a code block, a table).

---

### Pulsing status dot

`animate-pulse rounded-full bg-green-500` next to "Live" or "Available".

*Justified when*: it reflects state that actually changes and the reader acts on it.

*Repair*: a static dot, or the state in words. Animation on a static fact is a lie
about liveness.

---

### Over-rounding and oversized shadows

`rounded-3xl` on everything, `shadow-2xl` on cards that sit flat on the page.

*Justified when*: one hero surface should read as lifted, in a design where elevation
carries meaning.

*Repair*: one radius scale and one elevation scale, applied by role. Depth is
information: how far a surface floats should say something about what it is.

---

### Kicker over every heading

Small uppercase tracked text above each section: "FEATURES", "HOW IT WORKS".

*Justified when*: the page is long and the kicker names a real section the reader
navigates by.

*Repair*: delete it and set the heading properly. Two levels of type do the work of
three when the sizes are far enough apart.

---

### 01 / 02 / 03 section markers

*Justified when*: the items are steps in an order the reader follows.

*Repair*: for non-sequential sections, drop the numbers. Numbering unordered things
implies a process that does not exist.

---

### Serif italic as emphasis

A grotesque body face with one word in serif italic, usually in the hero.

*Justified when*: an editorial design owns two families on purpose, and the pairing is
recorded.

*Repair*: emphasis through size, weight, colour, or position. A second family for one
word is a costume.

---

### Highlighted keyword

`<span class="text-violet-600">` around one word in a headline, once per section.

*Justified when*: the colour marks a term used consistently as a product concept.

*Repair*: let the sentence carry the emphasis. If one word matters most, it usually
belongs at the start or the end of the line.

---

### Cards inside cards

A bordered card holding bordered cards, both with shadows.

*Repair*: one container owns the border. Inner items get spacing and a divider, not a
second frame.

---

## Code index

The audits report these codes; each maps to an entry above or in
`copywriting.md` / `typography.md`.

| Code | Pattern |
| --- | --- |
| `slop.gradient` | violet-to-blue gradient |
| `slop.gradient-text` | gradient-clipped headline |
| `slop.glow` | glow behind everything |
| `slop.glass` | glassmorphism on static surfaces |
| `slop.card-wall` | repeated identical card shells |
| `slop.icon-square` | icon in a rounded square |
| `slop.pastel-tile` | pastel icon tile |
| `slop.left-border` | coloured left-border callout |
| `slop.status-dot` | pulsing status dot |
| `slop.over-round` | very large corner radius |
| `slop.big-shadow` | oversized shadow |
| `slop.kicker` | uppercase tracked kicker |
| `slop.section-number` | 01 / 02 / 03 markers |
| `slop.badge` | badge spam |
| `slop.emoji` | emoji as an icon system |
| `slop.metric` | invented or unverifiable evidence |
| `slop.phrase` | decorative marketing language |
| `slop.placeholder` | placeholder copy left in the page |
| `type.default-font` | stock font stack |
| `type.system-stack` | bare system stack with no decision |
| `type.font-import` | default family loaded as a webfont |
| `type.serif-italic` | serif italic as emphasis |
| `type.too-many-families` | more than two families |
| `type.no-decision` | no type decision recorded anywhere |
| `type.low-contrast` | grey-on-white body text |
| `punct.*` | see the punctuation section of `copywriting.md` |

---

## Using the catalogue in review

For each pattern present in the work, answer one question in the PR: *what made this
the right choice here?* Patterns with an answer stay. Patterns without one get the
repair. That single question is the whole method; the rest of this file is a memory
aid.
