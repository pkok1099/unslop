# Web

The full web playbook: dashboards, landing pages, web apps, Tailwind.
The short version is the SKILL.md overview and the checklist; this is the
one to read when you are working on a website. Rules already in
`checklist.md` are cited as `#n`; universal geometry and scales live in
`formulas.md` (F1–F10); motion in `motion.md`; dark mode in `dark-mode.md`. The
orchestration (passes, concept, jury, critic) is in `process.md`.

A web page is judged in two ways, and both are required: the **scan** of
its source (`slop-scan.py`) and the **audit** of its render
(`web-audit.mjs`). A clean scan with a broken render is broken. A clean
render with off-scale values in the source drifts back the next time
someone edits it. Score both together with `unslop-score.py`.

## 1. The workflow: scan, audit, score

Run the scripts by their full path from the project:

```sh
# 1. Baseline first, before any change (quick mode: .unslop/before.json)
python3 skills/unslop-design/scripts/slop-scan.py src/ --json > .unslop/scan-before.json
node skills/unslop-design/scripts/web-audit.mjs https://example.com/page \
  --out .unslop/audit-before --json > .unslop/audit-before.json

# 2. One number from both, saved to the ledger
python3 skills/unslop-design/scripts/unslop-score.py \
  --scan .unslop/scan-before.json --audit .unslop/audit-before/report.json \
  --save --json > .unslop/before.json

# 3. After the fix, same files, same script version, compare
python3 skills/unslop-design/scripts/unslop-score.py \
  --scan .unslop/scan-after.json --audit .unslop/audit-after/report.json \
  --save --baseline .unslop/before.json
```

Flags that matter:

- `slop-scan.py <paths> [--scale …] [--type-scale …] [--allow rules]
  [--json | --github] [--list-rules]`. Exit 0 clean, 1 findings, 2 usage
  error. Run it with the project's own `--scale` / `--type-scale` from
  its tokens. Pass `--allow` with the rule ids that its written decisions
  cover (`--allow tracked-caps,off-scale`). List allowed rules apart;
  do not score them. Contrast and unverified claims can't be allowed,
  nor can focus or target size. Fix a hit by changing the value,
  never by hiding it from the scanner (a `calc()` that lands on the same
  11 px is still 11 px).
- `web-audit.mjs <url> [--widths 390,768,1280] [--device
  iphone,iphone-se,pixel] [--out <dir>] [--json] [--no-screenshot]
  [--timeout <ms>]`. Exit 0 audit done (findings do not change it), 1
  fatal error, 2 usage error. The default widths are 390/768/1280 (#57);
  `--device` replaces them with real phone size, density, touch and safe
  areas. Slow pages time out at the 30 s default — use `--timeout 60000`.
- `unslop-score.py [paths] [--scan scan.json] [--audit report.json]
  [--json] [--markdown] [--save] [--baseline main.json] [--min-score N]
  [--badge]`. `--save` appends the run to `.unslop/history.json` and
  prints the trend; `--markdown` gives the table for a PR; `--min-score`
  exits 1 below N (for CI). Weights are judgment calls (documented in the
  script's header); the reference comparison in `references/README.md` is
  what makes a bare number mean something.

### Viewports: check them before trusting a score

**A score is valid only when every viewport succeeded.** An audit whose
viewports errored, or whose page returned a non-2xx HTTP status, carries
`valid: false` and `invalidReasons` — and `unslop-score.py` refuses to
score it. Before you trust a score, check the `valid` flag in the audit JSON.
A 100 with errored viewports is invalid, not a pass. (Before the
fix, errored viewports reported 0 findings and a vacuous 100, and a
mid-run viewport error crashed the audit with `TypeError: Cannot read
properties of undefined (reading 'horizontal')` — seen once on hey.com.
Both are fixed: a failed viewport is now recorded as an error entry and
the run completes.)

### Mocks of native screens

Judge mocks (HTML boards, the winning proposal) at device size, not
in a desktop tab: `web-audit.mjs <mock.html> --device
iphone,iphone-se,pixel`. Declare `viewport-fit=cover` and pad with
`env(safe-area-inset-*)` so the status bar and home indicator land where
they will. The fonts are stand-ins off a Mac (the report names them).
Judge size, weight, and wrapping there; judge the face itself on a device.
Dynamic Type and Android font scale aren't emulated. Draw the largest
size in the mock. Audit each state as its own page with its own `--out`,
not the side-by-side board, or the census mixes before and after.

### Public pages: audit only, never scan

Measure public pages with the **rendered audit only**.
`slop-scan.py` scans source; a downloaded HTML file is compiled output,
not source — running the scanner on it produces noise (one measured case:
1.2 MB of minified HTML produced 537 hits). Do not score public pages
from a scan. See `references/README.md` for the measured evidence and the
reference bar (audit-only score ≥ 80, zero fail-severity findings).

### Known tool limits — read findings through these

The team measured these limits while building `references/`. They
affect the numbers, so you need to know them. Two of them are fixed in the shipped scripts —
they affected scores measured before the fix, and the ledger keeps those
scores as history.

- **`transition-all` — fixed, no longer a false positive.** The audit
  used to flag any element whose computed `transition-property` is `all`,
  which is the CSS initial value. On a page with no transitions
  at all, every element matched (one measured page: 29/29 elements, 4
  points). The script now only counts an element when its `all`
  transition actually animates (`transition-duration > 0`); a finding
  today means a real transition.
- **Strict CSP blocks the grayscale screenshot.** The audit injects an
  inline style; pages with `style-src 'self'` fail those viewports.
  `--no-screenshot` avoids it, at the cost of the gray pass.
- **Contrast counts fully transparent (gradient) text as 1:1.** Gradient
  text is covered by the `gradient-text` rule (#55), not by contrast; a
  1:1 contrast finding on gradient text is the same artifact, not a
  second failure.
- **Cross-origin stylesheets cannot be read.** The focus check may miss a
  `:focus-visible` rule that lives in one; where it applies, the audit
  reports "could not be inspected".
- **Title-case still flags any two capitalized words in a row.**
  `check_title_case` now skips `<style>` content and date ranges (rung 8
  scanner fix), but the check cannot tell a proper noun from Title Case.
  Two-word data names keep their natural capitals and are the
  allow-listed residual — with real two-word data names present,
  `title-case` cannot read zero (checklist #25).

## 2. Tokens in `:root`

- Tokens in `:root` with a dark version; no loose colors in components
  (#3). Contrast checked with the same script (`web-audit.mjs` computes
  it from the render; `contrast.py` for a pair by hand).
- Think of shades in HSL/OKLCH (hue, saturation, lightness), not hex
  (#3). Away from 50% lightness, raise saturation so shades don't wash
  out.
- Grays: 8–10 shades from the darkest text (never pure black) to an
  almost-white background, one temperature across the app (#3, #4).
  Accent and roles: 5–10 shades each (100–900; 500 works as a button
  background, 900 for text, 100 for tinted backgrounds).
- Elevation: 3–5 named shadows max, each with a meaning on the z-axis
  (button < menu < sheet/modal) (#5). Radii: three max (row, panel,
  card); capsule only for buttons and chips; don't mix square and rounded
  corners (#5). Concentric radii: inner = outer − padding (F1).
- A component kit left at its defaults (shadcn's zinc neutrals and
  0.5rem radius, Material's baseline purple) is an inherited
  personality: set radius, gray temperature and accent from the product
  (#6). `slop-scan.py` flags those defaults (`stock-kit`).

## 3. Type on the web

- The type scale is in `rem`, so type follows the reader's text size
  (browser text-only zoom, Dynamic Type, Android font scale). A scale in
  `px` ignores it (#2). `web-audit.mjs` doubles the root size and reports
  text that doesn't grow — that is the `px` check.
- Use `px`/`rem` for the type scale, never `em`: nested em gives
  17.5 px (#2).
- Hand-picked scale, 6–8 sizes (e.g. 12/14/16/18/20/24/30/36/48) and two
  weights (regular 400–500, emphasis 600–700). Nothing below 400 in UI
  (F9).
- Paragraphs at roughly `max-width: 65ch` — 45–75 characters per line
  (F6, #27). Line height inverse to size: small text or long lines
  1.5–2, large headlines ~1–1.2 (#27).
- Text left-aligned; centered only for headlines and blocks of ≤ 2–3
  lines (#28). Numbers in tables right-aligned, with tabular digits
  (`font-variant-numeric: tabular-nums`, #61).
- `align-items: baseline` when mixing sizes on one line; `text-wrap:
  balance` on short headlines (#61). Real typographic characters: "…"
  not "...", curly quotes, a non-breaking space between a number and its
  unit ("10&nbsp;MB") (#61).
- Monospace on headings or the whole page is a costume for "technical"
  (#69). Keep it for code, IDs, keys and values you compare character by
  character; numbers that line up want the text face's tabular figures.

## 4. Fluid layout: `clamp()`, `minmax()`, collapse

- **Type and spacing are fluid with `clamp()`.** One expression per
  size: a minimum, a preferred value that scales with the viewport, a
  maximum. Never a breakpoint per size, never a fixed `px` that strands
  the small screen.

  ```css
  /* headline: 24 px at a 390 px phone, 36 px at 1280 px, smooth between */
  h1 { font-size: clamp(1.5rem, 1rem + 2vw, 2.25rem); }
  /* section padding: 16 px → 32 px over the same range */
  section { padding: clamp(1rem, 0.5rem + 2vw, 2rem); }
  ```

  Check the arithmetic (1 rem = 16 px). At 390 px, `2vw` = 7.8 px =
  0.49 rem, so the headline computes `1 + 0.49 = 1.49 rem` and clamps to
  the 1.5 rem minimum; at 800 px, `2vw` = 16 px = 1 rem, so 2 rem, inside
  the range; at 1280 px, `2vw` = 25.6 px = 1.6 rem, so 2.6 rem and
  clamps to the 2.25 rem maximum. If the preferred value never reaches
  the min or the max inside your widths, the `clamp()` is decoration —
  widen the viewport term or drop it.
- **Grids reflow with `minmax()`.** Cards reflow; they never force a
  horizontal scroll (#57):

  ```css
  .cards { display: grid; gap: 16px;
           grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); }
  ```

  At 390 px with 16 px margins the content width is 358 px: one column
  of 358 px (the 240 px minimum holds, `1fr` expands). At 768 px: two
  columns. No breakpoint, no overflow.
- **Blocks get the width they need** (`max-width`, not percentages).
  What works narrow gets split into columns instead of stretched. Design
  at ~400 px first (#10).
- **Sidebar collapses behind a toggle** (#57). That toggle earns the
  top-left slot, not a bell. When nav links hide below a breakpoint, add a
  menu button that brings them back; `slop-scan.py` flags a nav with
  links hidden on phones and no `aria-expanded` toggle (`hidden-nav`).
- **Tables scroll inside their own container** (#57). The page never
  scrolls sideways for a table.
- **Fixed widths of 400 px or more are a bug** (`fixed-width`, #57):
  they scroll sideways on a phone. `max-width` and fluid, always.
- **Rails: one left edge, one right edge** (#43). Every block starts on
  the same left line and ends on the same right one. Draw the rails over
  a screenshot: whatever pokes out is a bug.

## 5. Dashboards (Operate) and landing pages (Persuade)

Name the surface mode before judging (SKILL.md, "Surface modes"). The
checklist applies to both; the mode sets the ambition.

### Dashboards — Operate

- **One icon slot** (#49). Nav icons sit in a fixed-width column (e.g.
  20 px) so every label starts on the same line, with or without an
  icon.
- **Counts are text, not pills** (#50). "Inbox 12" is a right-aligned
  tabular number in the muted tone; a filled pill only for what needs
  action now (unread mentions, a failure).
- **One category, one color, everywhere** (#51). Each plan or series
  gets one hue used as a small dot in the nav, the line in the chart and
  the legend — the same token. Series that are parts of one measure
  (revenue, expenses, profit) are one hue in light and dark plus a dash
  or a direct label (#24).
- **A delta names its baseline** (#52). "+12% vs September", "3 fewer
  than last week" — never "+12%!!" or an emoji. Up/down in the role
  color and a word or arrow; the color follows the meaning, not the
  direction (churn going up is worse, in the warning role, with the
  word).
- **A data voice, if it's a tool** (#56). Deltas, axes, counts and
  timestamps can share one secondary face (a mono or tabular face) so
  data reads as data. One family more at most, only for numbers and
  metadata.
- **Charts without noise** (#39). Remove gridlines and axes nobody
  reads; write values above bars when they fit; current period saturated,
  the rest in a tint of the same hue; an axis only if its numbers get
  used. On a phone, labels stay at 11 px or more as drawn: an SVG whose
  viewBox shrinks to fit shrinks its text too, so set the viewBox to the
  drawn width or size the labels in CSS px.

### Landing pages — Persuade

- One message, one action, a real product shot. The checklist's
  Persuade budget: one bold idea, not a fill.
- **No gradient text, no page glow** (#55). Headline in the ink color,
  page on a neutral canvas, colored `box-shadow` glows and translucent
  cards over a purple gradient gone. The default AI palette (purple →
  blue, fuchsia accents) is a decision only if someone made it (#19,
  #55).
- **Nothing invented, nothing inflated** (#64, principle 6). No made-up
  metrics ("10,000+ teams"), testimonials, client logos, or ratings; no
  hype verbs ("Supercharge", "Seamless", "Unleash") — say what it does,
  with a real number if there is one. `slop-scan.py` flags hype copy,
  pressure copy and unverified claims.
- Decoration allowed, with conditions (#34): if the screen still feels
  flat after fixing hierarchy and spacing, a section background color, a
  two-hue gradient ≤ 30° apart or a low-contrast pattern, once per
  screen and never behind small text. Never on the text itself: gradient
  text is not this allowance, it's #55.

## 6. Forms

> **[Not yet connected.]** A `form-design` system skill exists, but it is
> not yet connected to Unslop (PRD §4.2). Until it is, web forms follow
> the checklist rules in this section; do not invent form rules this skill does not
> state.

- **Action pyramid** (#41). One primary per screen/sheet: an ink capsule
  that names its destination ("Continue · Full Body Strength") and, if it
  helps, its state ("● GPS ready"); secondary = gray or outline; tertiary
  = link. Height ≥ 44 pt / 48 dp. "Cancel" is always secondary.
- **Shortcuts as keys, placeholders as verbs** (#54). `⌘` `K` as two
  quiet key caps (`<kbd>`); the field says "Search", not "Search
  anything…".
- **Labels are a last resort** (#12). "12 left in stock" beats "Stock:
  12". If the format already says it (price, email, date), no label. If
  one is needed it's secondary (smaller, lighter).
- **Interactive states are drawn** (#53). Hover, `:focus-visible` (a
  visible ring, never `outline: none` alone), active, disabled and
  selected. The selected nav row is a quiet filled row, not a gradient
  pill with a glow. Keyboard users see where they are.
- **A modal is the last resort** (#70). Before one: expand in place, a
  sheet on phones, or a page. Never a confirm dialog for something
  reversible: do it and offer Undo. A modal has one task, a visible close
  and closes on Escape.
- **States are drawn.** Empty, loading, error, no permission, free vs.
  paid — each one drawn. Empty states as a first impression: what this
  is + one clear action, without the tabs and filters that do nothing
  until there's content.
- **Build for every language and every size of data** (#71). Leave
  30–40% room for longer translations; use logical properties
  (`margin-inline-start`) so a right-to-left language mirrors; plurals,
  dates, numbers, and currency from the platform's formatters (`Intl`),
  never "item(s)" or a hand-built "MM/DD"; long names wrap or truncate
  in the middle, never overflow; an error names what failed and offers
  Retry.

## 7. Interactive states, motion, reduced motion

- **Interactive states are drawn** (#53). See §6. A control whose action
  is empty implies a feature that doesn't exist (principle 6,
  `empty-action`).
- **Motion is named, short and optional** (#63). Animate `transform` and
  `opacity`, listing the properties — never `transition: all`, which
  animates layout and color you didn't mean. ≤ 200 ms for state changes.
  See `motion.md` §1–§4 for the duration scale, the easing tokens and
  the spring rules. The audit only flags `transition-all` when the
  transition actually animates (`transition-duration > 0`).
- **Ease out, don't bounce** (#67). State changes decelerate (ease-out,
  or a curve whose y stays between 0 and 1). Overshoot, `bounce`,
  `elastic` and wobble read as a toy. The platform's own springs are
  fine; a custom bounce isn't. `slop-scan.py` flags overshooting
  `cubic-bezier`, `animate-bounce` and bounce keyframes.
- **Reduced motion** (#63, `motion.md` §6). A still alternative under
  `prefers-reduced-motion`:

  ```css
  /* Author motion inside no-preference; the safe static default ships */
  @media (prefers-reduced-motion: no-preference) {
    .card { transition: transform 200ms ease-standard, opacity 200ms linear; }
  }
  @media (prefers-reduced-motion: reduce) {
    .card { transition: opacity 150ms linear; }
  }
  ```

  Substitute, don't delete. Parallax and large slides become static
  layouts, and staggered entrances become one simultaneous fade (or
  instant). Never use `animation: none !important` on everything: it
  breaks components waiting for `animationend` and removes useful feedback. The
  final state must always be reached, with or without the animation.
  Never exceed 3 flashes per second (WCAG 2.3.1).

## 8. System surfaces and `color-scheme`

- **`color-scheme` set** (#62, `dark-mode.md` D10), so native controls
  and scrollbars follow dark mode. `::selection`, `caret-color` and
  `accent-color` from the palette, the focus ring in a role color. On a
  page with a dark theme and no `color-scheme`, form controls and
  scrollbars stay light — `slop-scan.py` flags it (`no-color-scheme`).
- Dark mode is a second theme, not a toggle on the first one. Keep the
  same hues and gray temperature, assign new lightness values, and
  re-measure every contrast pair (`dark-mode.md`). Elevation in dark comes from lighter
  surfaces, not shadows (D3); colored glows go entirely (D8).
- Toggle the theme at runtime and tab through the screen: every
  focusable element must show its ring in dark; every native control
  must be dark (D10).

## 9. Images and media

- **Good images or none** (#35). Generic clip art, template
  illustrations or filler phone photos = slop. A quality photo or render
  from the domain, or nothing. Use an illustration only when it is an object of the concept, drawn
  with its rules, and earns its height: it carries data or stays under
  about a quarter of the screen and gives way first at the largest text
  size.
- **Text over images with consistent contrast** (#36): dark/light
  overlay, lower the image contrast, colorize it with one hue, or a text
  glow with no offset. Never text straight on a photo with light and dark
  areas.
- **User content in a fixed frame** (#37): fixed aspect ratio with
  centered crop; against background bleed, a soft inner shadow or
  semi-transparent border, not a solid border. In CSS: `object-fit:
  cover` in a fixed frame and `box-shadow: inset 0 0 0 1px rgb(0 0 0 /
  .1)` against bleed.
- **Screenshots inside the UI** (#38): don't shrink them to 30%; crop
  partially, capture at a smaller size, or draw a simplified UI.
- In dark mode, photos dim 10–15% and light-background illustrations sit
  on a surface, never bare on the page background (`dark-mode.md` D9).

## 10. Common web failure modes

What the scripts actually catch on real pages (measured in
`references/`). Famous does not mean passing: rich marketing pages fail
on gradients, glows, px type, and `transition: all`. The audit is
working as designed, not a reason to lower the bar.

| Failure | Rule | What it usually means | Fix |
|---|---|---|---|
| Gradient text | #55 `gradient-text` | Headline trying to be the decoration | Ink color; gradient, if any, behind the text, never on it |
| Colored glow / neon shadow | #32 `glow` | A shadow doing the job of color | Elevation token, or nothing |
| Page glow, purple gradient canvas | #55, #19 `ai-palette` | The default AI palette, undecided | Neutral canvas; one accent, decided on purpose |
| Type in `px` | #2 | Type that ignores the reader's text size | Scale in `rem`; audit doubles the root size to catch it |
| `transition: all` | #63 `transition-all` | Layout and color animated by accident | Name the properties: `transform`, `opacity` |
| Small tracked caps over every section | #45 `tracked-caps` | The commonest AI tell | Sentence-case labels; tracked caps only as a deliberate signature, once per screen |
| Ghost card: 1 px border + soft shadow | #68 `ghost-card` | One separator doing the job twice | Border or shadow, not both |
| Targets under 24 px | — (audit) | WCAG 2.5.8 minimum missed; touch targets ≥ 44 pt / 48 dp (F7) | Pad the hit area, keep the visual |
| No visible focus | #53 `no-focus` | Keyboard users can't see where they are | A `:focus-visible` ring in a role color |
| No viewport meta | #57 `no-viewport-meta` | Phone lays the page out at 980 px and hides real overflow | `<meta name="viewport" content="width=device-width, initial-scale=1">` |
| Horizontal scroll | #57 | Fixed width or content wider than the viewport | `max-width`, fluid layout (§4), tables in their own container |
| Text contrast under AA | principle 5 | Assumed, not measured | Measure the pair; a darker shade of the same hue, or dark ink on the fill |
| Icon contrast under 3:1 | principle 5, WCAG 1.4.11 | Small SVG icons in muted gray | Darken the icon or enlarge it; the audit checks small SVG |
| Hard offset shadow | #66 `hard-shadow` | Neobrutalism by accident | Elevation tokens, unless the brand is neobrutalist |
| Counts in filled pills | #50 `count-pill` | "New ✨" badges, pills on every count | Muted tabular text; a pill only for what needs action now |
| Delta with no baseline | #52 `bare-delta` | "+12%" vs what? | Name the baseline: "+12% vs September" |
| Monospace on headings / whole page | #69 `mono-disguise` | Code face as a costume for "technical" | Text face for headings; mono for code and data only |
| Backdrop blur behind content | #46 `blur-content` | Glass on content cards or long text | Blur is chrome only; content is solid |
| Colored side stripe on a card | #60 `side-stripe` | A stripe encoding nothing | Remove it, or make it encode a real status |
| Sections numbered 01 / 02 / 03 | #60 `section-numbers` | Order that carries no information | Number only a real sequence |
| Same card repeated with a number | #40, #65 `card-sameness` | The default AI skeleton (greeting → hero stat → 2×2 tiles → list) | Write the screen's one job first; blocks from the domain |
| Nav hidden on phones, no menu button | #57 `hidden-nav` | Navigation that disappears | A menu button with `aria-expanded` that brings it back |

## 11. How to check

- Scanner: `--list-rules` prints every rule id; run it on the page's own
  files (a shared stylesheet's code score is reported apart — see SKILL.md
  quick mode step 1).
- Render: audit at 390/768/1280 (or `--device`), light and dark, largest
  text size, real data (long names, empty, 2,000 items). Read the
  grayscale screenshots: the hierarchy must survive with no color
  (principle 2, `process.md` §2 pass 5).
- Report line (add to the quick-mode report in SKILL.md):

```text
Web audit          widths 390/768/1280 (or --device …), viewports all ok / which errored
Score              X → Y (same files, same script version, --allow if any)
Fluid              clamp() checked at 390 and 1280 (values computed, not assumed)
Motion             durations named (tokens) / reduced-motion path checked (yes/no)
Color scheme       color-scheme set (light/dark) / system surfaces checked
Not checked        largest text, dark, long data, … (say which)
```

## References

- `checklist.md` #1–#6 (system), #10, #12, #27–#29, #32, #34–#39, #41,
  #43, #45, #49–#57, #60–#64, #66–#71; the automatic-checks table for
  rule ids
- `SKILL.md` principles 2, 3, 5, 6, 7, 9; surface modes; quick mode
  step 1 (screen's own files vs. shared stylesheet)
- `formulas.md` F1 (concentric radii), F6 (line length), F7 (touch
  target), F8 (spacing scale), F9 (type scale), F10 (fluid width)
- `motion.md` §1–§2 (durations, easing), §6 (reduced motion)
- `dark-mode.md` D1–D10, especially D10 (system surfaces)
- `process.md` §2 (the six passes), §4 (second critic)
- `references/README.md` — the reference bar, the audit-only rule for
  public pages, known tool limits, measured evidence
- `SKILL.md` — the entry point: commands, principles, quick mode and the full flow
