# QA checklist

Run before opening a PR or shipping. Roughly ten minutes on a small page.

## 1. Automated pass

```bash
python skills/human-web-design/scripts/audit-punctuation.py src/
python skills/human-web-design/scripts/audit-text.py src/
python skills/human-web-design/scripts/audit-ai-slop.py src/
```

Exit codes: `0` clean, `1` findings, `2` usage error.
Useful flags on all three: `--format json`, `--ext .tsx,.mdx`, `--exclude dist,build`,
`--max-findings N`.

### Suppressions

When a finding is correct behaviour, keep the code and justify it inline:

```tsx
// human-web-design: allow slop.gradient — brand gradient from the 2024 identity
<div className="bg-gradient-to-r from-violet-500 to-blue-500" />

<h1 className="font-inter"> {/* human-web-design: allow type.default-font — client brand font */}
```

Rules:

- the comment sits on the flagged line or the line directly above it
- `allow <code>` where the code is the one reported, or `allow *` for the whole line
- the reason after the dash is required; bare suppressions are ignored and still report
- suppressing more than a handful of findings in one file means the rule is wrong for
  this project. Open an issue instead of scattering comments

## 2. Copy pass

- [ ] Every headline says something a competitor could not say
- [ ] No aspiration filler, category inflation, or hedged contrast (`references/copywriting.md`)
- [ ] Em dashes: none, or deliberate and rare
- [ ] En dashes only in ranges
- [ ] Short UI copy has no terminal periods, consistently across the site. This is the
      blocking gate: `audit-punctuation.py . --code punct.ui-period` exits `0`, and the
      rendered page shows none either, including split headline lines, content files,
      `alt`, and `aria-label`
- [ ] Buttons name outcomes, not `Submit` and `Get started` everywhere
- [ ] Errors and empty states say what to do next
- [ ] No claim on the page is unverified: no invented metrics, quotes, or logos

## 3. Type pass

- [ ] The font choice is written down somewhere with a reason
- [ ] Two families maximum, contrasting by structure
- [ ] Scale has few steps and large jumps
- [ ] Body measure 60–75 characters, 16px or larger
- [ ] Display sizes have negative tracking and tight leading
- [ ] Required character sets (Cyrillic, diacritics) are present in the loaded weights
- [ ] Heading case is consistent site-wide

## 4. Visual pass

- [ ] The page has a structural idea beyond "centered sections"
- [ ] Section rhythm varies; not the same title/subtitle/grid four times
- [ ] Every decorative element answers "what does this communicate?"
- [ ] Colour comes from a real source; one accent, used sparingly
- [ ] Card use is justified, or the content became a list or table
- [ ] Icons: one family, consistent weight; no emoji as UI
- [ ] Imagery is real or consistently treated

## 5. Craft pass

- [ ] Contrast: 4.5:1 body, 3:1 large text and meaningful boundaries
- [ ] Visible, designed focus states; full keyboard path through the page
- [ ] Alt text on meaningful images, empty alt on decorative ones
- [ ] `prefers-reduced-motion` honoured with a real fallback
- [ ] Layout holds at 320px, 768px, 1440px, 2560px
- [ ] Loading and empty states designed, not spinners
- [ ] Title, description, and social image set per page

## 6. The final question

Look at the first screen for five seconds. Could this be any other product?

If yes, go back to typography and the hero composition. Everything else is detail.
