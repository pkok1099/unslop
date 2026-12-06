# Reference: motherfuckingwebsite.com — the floor

- **Screen:** homepage (the whole site is one page),
  https://motherfuckingwebsite.com/
- **Measured:** 2026-12-04T23:59:51Z (2026-12-05 06:59 WIB) — re-measured
  with the fixed scripts; the first measurement was 2026-12-04T23:17:06Z
  (score 86, see "Tool artifact").
- **Tools:** web-audit.mjs 1.0.0, unslop-score.py 1.0.0, Playwright
  Chromium 1255, viewports 390 / 768 / 1280 px, all three succeeded.
- **Score:** 90 (audit-only). 8 findings, all warn, 0 fail.
- **Files:** `ref-mfw-audit.json` (raw audit), `ref-mfw-score.json`
  (scored), `ref-mfw-{390px,768px,1280px}{,-gray}.png` (screenshots).

## Why it is good

It is the floor: a page with no CSS at all that still scores 90. One
ink (`#000000`), one paper (`#ffffff`), one type family (Times New Roman,
browser defaults), radii all 0, no shadows, no gradients, no emoji, no
overflow at any width (0 px), type grows with the reader's text size, and
the hierarchy survives in gray (see the `-gray` screenshots) because
spacing, size, and weight do the work. That is principle 2, demonstrated
by doing nothing. Contrast: 5 sampled pairs checked, 0 failures, at every width.
The ink/paper pair measures 21.00:1 with `scripts/contrast.py` (AA 4.5:1
PASS).

## The one borrowed mechanism

**Start from nothing.** When a screen is drowning in decoration, delete
until it looks like this, then add back only what earns its place. Borrow
the deletion, not the look.

## Measured numbers

- Score 90; findings 8 (warn 8, fail 0); viewports 3/3 ok.
- By rule: `line-length` 2 (real: paragraphs run to 186 chars/line at
  1280 px, 114 at 768 px — #27), `no-color-scheme` 3 (absence: no CSS at
  all), `no-reduced-motion` 3 (absence, vacuous: no animations exist).
- Census (identical at all three widths): font sizes 16 px ×21, 24 px ×5,
  18.72 px ×2, 32 px ×1 (browser defaults: body / h2 / h3 / h1); weights
  400 ×20, 700 ×9; one family, Times New Roman; fg `#000000` ×29, bg
  `#ffffff` ×29; border radii 0 px ×58; box shadows none; text shadows
  none.
- Contrast: 5 pairs checked, 0 failures (all widths). Ink/paper 21.00:1
  (`contrast.py`).

## Tool artifact (fixed — old score kept as history)

The first measurement (2026-12-04T23:17:06Z) scored 86 and included a
`transition-all` false positive. The pre-fix `web-audit.mjs` flagged
computed `transition-property == 'all'`, which is the CSS initial value.
On this CSS-less page, all 29 elements matched, though nothing transitions
(duration 0 s). It cost the page 4 points (capped). The fixed script only
flags an `all` transition when its duration is > 0 s, so the re-measured
score is 90. Both measurements are in the ledger (`.unslop/history.json`,
kept in the local project archive: 86, 86, 90). The 86 entries are history of the buggy script, not
corrections of this card.

## What it is not

Not an exemplar of craft. Unstyled browser defaults are not a design, and
this page's line length fails #27 at desktop widths. Do not copy its look;
borrow only the mechanism. Its job in this folder is to calibrate the
scale: decoration usually costs points, and "nothing added" scores 90.

## Method

Live audit with `scripts/web-audit.mjs` through the sandbox egress proxy
(local CONNECT forwarder). The proxy MITMs TLS, so the browser ran with
certificate errors ignored. This measures the rendered UI, not TLS. No
`slop-scan`: the page has no accessible source, and the scanner reads
source, not downloaded HTML.
