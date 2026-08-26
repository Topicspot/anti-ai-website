# Examples

Short before and after pairs. The full page versions live in
[`examples/generated/hero.tsx`](../examples/generated/hero.tsx) and
[`examples/human-directed/hero.tsx`](../examples/human-directed/hero.tsx).

Every example follows the same move: replace the statistical default with something
true about the product.

## Punctuation

```diff
- Build faster — without sacrificing quality
+ Build faster without sacrificing quality

- Ship weekly — with confidence
+ Ship weekly. Roll back in one command

- Built for modern teams.
+ Built for modern teams

- Save changes.
+ Save changes

- Our "smart" scheduling engine
+ Our scheduling engine reads the roster and the union rules
```

The em dash usually hides two sentences. Split them, or cut the weaker half.

## Typography

```diff
- font-family: Inter, system-ui, sans-serif;
- font-size: 14px / 16px / 18px / 20px / 24px / 32px
+ --font-display: "Bitter", Georgia, serif;   /* slab, reads like printed paperwork */
+ --font-text: "IBM Plex Sans", ui-sans-serif, sans-serif;
+ --step-0: 1.0625rem;
+ --step-1: 1.5rem;
+ --step-3: clamp(2.6rem, 1.9rem + 3.4vw, 4.75rem);
```

Few steps, large jumps, and a family chosen for a reason you can say out loud.

## Copywriting

| Generated | Rewritten |
| --- | --- |
| Unlock your potential with our next generation platform | Cover a load in four keystrokes instead of nine phone calls |
| Seamlessly integrates with your existing stack | Reads from Postgres, Stripe, and Segment. Others via webhook |
| Everything you need to scale your business | Billing, dunning, and tax handling for 34 countries |
| Empower your team to do their best work | Reviewers see the diff and the failing test on one screen |
| Blazing fast performance | p95 under 120ms on the free tier |

## Cards

```diff
- <div className="grid grid-cols-3 gap-6">
-   <div className="rounded-2xl border bg-white/5 p-6 backdrop-blur">
-     <div className="size-12 rounded-xl bg-violet-500/20" />
-     <h3>Lightning Fast</h3>
-     <p>Blazing fast performance that scales effortlessly.</p>
-   </div>
-   ... two more identical cards
- </div>
+ <table className="specs">
+   <tbody>
+     <tr><th scope="row">Median dispatch time</th><td>41 seconds</td></tr>
+     <tr><th scope="row">Carrier packet checks</th><td>Insurance, authority, factoring</td></tr>
+     <tr><th scope="row">Systems read</th><td>McLeod, Turvo, IMAP</td></tr>
+   </tbody>
+ </table>
```

Three identical cards say the three items are equally important. Usually they are not,
and usually the content is tabular.

## Hero composition

```diff
- centered eyebrow pill with an emoji
- centered gradient headline
- centered grey subhead
- two centered buttons
- floating screenshot with a glow behind it
+ left column: eyebrow, one specific headline, a lede that names the mechanism
+ right column: live data from the product, as a real table
+ one accent colour taken from the industry, used on figures and the primary action
+ a plain note under the buttons that answers the next objection
```

## Calls to action

```diff
- Get started        (on every button on the page)
- Learn more
+ Start a 14 day trial
+ Read how rate confirmations are generated
```

Name the outcome. Two buttons with the same label mean nobody decided what the second
one is for.

## Feature descriptions

```diff
- Enterprise Ready
- World-class security built for the future of work.
+ SOC 2 report on request, SSO on every plan, audit log exports as CSV
```

Adjectives are cheap. Mechanisms, numbers, and constraints are the actual claim.

## Decoration adopted from the de-slop catalogue

```diff
- <h1 className="bg-gradient-to-r from-violet-400 to-blue-400 bg-clip-text text-transparent">
-   Unlock your potential
- </h1>
+ <h1 className="text-ink text-6xl">Route a load in four keystrokes</h1>
```

A gradient across a headline is a way to avoid rewriting it.

```diff
- <div className="size-12 rounded-xl bg-violet-100">
-   <TruckIcon className="text-violet-600" />
- </div>
+ <TruckIcon className="size-6 text-ink" />
```

The tinted tile carries no information. The icon already did the work.

```diff
- <span className="h-2 w-2 animate-pulse rounded-full bg-green-500" />
- <span>All systems operational</span>
+ <span>No incidents since 14 August</span>
```

Animation implies live state. If the fact is static, write the fact.

```diff
- <p className="text-xs uppercase tracking-widest">02</p>
- <h3>Enterprise Ready</h3>
+ <h3>Access control</h3>
```

Numbering unordered sections implies a sequence the reader is not following.
