# References

> Huashu-style references for unslop-design: real screens, verified to
> exist, measured with the skill's own scripts. A reference earns its place
> by measurement, not by reputation. One mechanism may be borrowed from each
> reference — never the whole screen.

This folder replaces the `references.md` that SKILL.md names ("cases and
sources: the before/afters that shaped this skill") with measured entries. The
*Refactoring UI* map SKILL.md also mentions is out of scope for this folder.

## What a reference is

- **One real screen**: named app/site, source URL, screenshots, date
  measured.
- **Measured** with `scripts/web-audit.mjs` and `scripts/unslop-score.py`.
  The raw audit JSON and the scored JSON sit next to the card.
- **Exactly one borrowed mechanism**, named in the card. Everything else
  about the screen is context, not to be copied.
- **A calibration point, not a template.** It shows what a score means:
  "this screen scores 90; yours scores 63; the gap is these findings."

## The bar

A page becomes a reference only when its audit-only score is **>= 80**
**and** it has **zero fail-severity findings on blocker rules**: contrast,
focus, target size, and viewport meta. (Revised 2026-12-05, user-approved:
a fail-severity finding on a *non-blocker* rule may be allowed only if the
card discloses it and justifies why it does not disqualify the page.)
The bar is never lowered silently. Contrast, focus, and target size are
blockers (SKILL.md: a project decision can't settle them) — a reference
failing any of those is not a reference. The score is the one the scripts
produce, as shipped: tool artifacts are noted in the card, never silently
corrected.

A score is valid only when **every viewport succeeded** and the page
itself is real. An audit whose viewports all errored reports 0 findings
and a vacuous 100. Check `viewports` in the JSON before trusting a score.
Also check that the page is not an error page. `web-audit.mjs` does not
detect HTTP error statuses: a 404 stub audits as if it were the page
(this round, a "Not found" stub scored 86). Before you trust a score, confirm the screenshot shows the intended
content.

## Entry format

Each reference is `ref-<name>.md` plus:

- `ref-<name>-audit.json` — the raw `web-audit.mjs` report (`--out`).
- `ref-<name>-score.json` — `unslop-score.py --audit ... --json` output.
- `ref-<name>-<width>.png` / `ref-<name>-<width>-gray.png` — color and
  grayscale screenshots per viewport, when the audit could produce them.

The card states: the screen, source URL, date measured, tool versions, why
it is good, the **one** borrowed mechanism, the measured numbers (score,
findings by rule with severity, census, contrast), known tool artifacts
affecting the numbers, and what it is not.

## How to add a reference

1. Pick a real public page.
2. Audit it: `node scripts/web-audit.mjs <url> --out <dir> --timeout 60000`
   (60 s: slow pages time out at the 30 s default).
3. Score it: `python3 scripts/unslop-score.py --audit <dir>/report.json
   --json`.
4. Check the bar (score, fails, all viewports ok).
5. If it passes, write the card and copy the JSON and screenshots here.
6. Record it from the repo root:
   `python3 scripts/unslop-score.py --audit
   skills/unslop-design/references/ref-<name>-audit.json --save`
   (appends to the ledger; see "The ledger").
7. If it fails the bar, list it under Rejected instead. A rejected
   measurement is still evidence that the bar is real.

## How scoring reports use references

A score report (SKILL.md quick mode, `process.md` §4) gives: the score, the
per-rule breakdown, the **nearest reference's score as the comparison**
("this screen: 63; nearest reference: 90; the gap is …"), and the trend
from the ledger. Weights in `unslop-score.py` are judgment calls (its
header says so); the reference comparison is what makes a bare number mean
something. Do not compare scores across different script versions — record
the version with the score.

## The ledger

The measurement ledger (`.unslop/history.json`, kept in the local project
archive, not in this repo). Every accepted reference
measurement is appended with `--save`; the run prints the trend (last runs
+ delta). The ledger holds accepted references only. Rejected candidates are
listed in the Rejected section, not in the ledger, so the ledger stays a
list of things that passed.

Seed: two runs of the mfw audit (2026-12-04T23:23:53Z), both 86 (0).
The score is stable across runs. Re-measured 2026-12-04T23:59:51Z with the
fixed scripts (transition-all false positive removed): 90, 0 fail. The
two 86 entries in the ledger used the pre-fix script and are kept as
history.

## Seed entries

| Ref | Screen | Score | Fails | Measured |
| --- | --- | --- | --- | --- |
| [ref-mfw](ref-mfw.md) | motherfuckingwebsite.com (homepage) | 90 | 0 | 2026-12-04T23:59:51Z |

## Rejected — measured, did not pass

| Page | Audit-only score | Why rejected (fail-severity findings by rule) |
| --- | --- | --- |
| developer.mozilla.org/en-US/ | 81 | 2 fail, both `small-target` (10 elements under the 24 px WCAG minimum per viewport) — target size is a blocker |
| example.com | 74 | 2 fail, both `small-target`; below the bar |
| sive.rs | 70 | 5 fail (`contrast-text` ×3, `small-target` ×2) |
| go.dev | 67 | 2 fail, both `small-target` |
| basecamp.com | 67 | 2 fail, both `small-target` |
| w3.org | 66 | 5 fail (`no-focus` ×3, `small-target` ×2) |
| paulgraham.com/articles.html | 64 | 5 fail (`no-viewport-meta` ×2, `small-target` ×2, `overflow-x` ×1) |
| wikipedia.org | 63 | 3 fail (`no-focus` ×2, `small-target` ×1); 390 px viewport timed out (partial measurement) |
| gov.uk | 60 | 5 fail (`contrast-text` ×3, `small-target` ×2); the with-screenshots run failed on all viewports (CSP, see "Known tool limits") and its vacuous 100 is invalid |
| hey.com | 46 (partial) | 6 fail (`contrast-text` ×2, `gradient-text` ×2, `small-target` ×2); incomplete: audit crashed, see "Known tool limits" |
| linear.app | 38 | 8 fail (`contrast-text` ×3, `contrast-icon` ×3, `small-target` ×2) |
| daringfireball.net | 34 | 8 fail (`contrast-text` ×3, `no-viewport-meta` ×2, `small-target` ×2, `overflow-x` ×1) |
| stripe.com | 16 | 13 fail (`contrast-text` ×3, `no-focus` ×3, `gradient-text` ×3, `small-target` ×2, `contrast-icon` ×2) |
| developer.mozilla.org/en-US/docs/Web/CSS/color-scheme (article page; homepage already listed above) | 76 | 3 fail (`contrast-icon` ×1, `small-target` ×2) — blockers |
| john-doe.neocities.org | 64 | 4 fail (`no-focus` ×3, `small-target` ×1) |
| pudl.online | 66 | 5 fail (`no-focus` ×3, `small-target` ×2) |
| kmsgarden.com | 52 | 5 fail (`contrast-text` ×3, `small-target` ×2) |
| jasonheppler.org | 40 | 8 fail (`contrast-text` ×3, `no-focus` ×3, `small-target` ×2) |
| vladimirtaikov.com | 54 | 5 fail (`contrast-text` ×3, `small-target` ×2) |
| kangminsuk.com/blog/my-blog/ | 86 (invalid) | Page is a 404 stub ("Not found") — the 86 measures the stub, not the post; the homepage is a 404 too. Not a pass. |
| portable.fyi | — (no measurement) | All viewports `ERR_EMPTY_RESPONSE`; site unreachable at audit time. No score. |

Famous does not mean passing. Rich marketing pages fail this audit on
gradients, glows, px type, and `transition: all`. The audit is working
as designed, not a reason to lower the bar.

## How public pages are measured

Measure public pages with the **rendered audit only**.
`slop-scan.py` scans source; a downloaded HTML file is compiled output,
not source — running the scanner on it produces noise (Linear's 1.2 MB of
minified HTML: 537 hits). Do not score public pages from a scan.

Audits here were run live through Playwright (Chromium 1255). The sandbox
egress proxy MITMs TLS, so the browser ran with certificate errors ignored.
That measures the rendered UI, not TLS. Method, date, and tool versions
are recorded on each card.

Sandbox plumbing (so a rerun works): the shipped script passes no proxy
or cert flags. Live audits here used a throwaway copy
(`/tmp/web-audit-run.mjs`, repo script untouched) that adds
`--ignore-certificate-errors` at launch and `ignoreHTTPSErrors: true` on
the context — same checks, only browser launch config differs. Chromium
reads the *lowercase* proxy vars. Override `https_proxy`/`http_proxy`
(which carry embedded credentials and make Chromium's tunnel fail) to
the local CONNECT forwarder (`127.0.0.1:18080`, credentials read from
`$HTTPS_PROXY` at proxy startup, never stored) in upper AND lowercase,
with `NO_PROXY`/`no_proxy`/`ALL_PROXY`/`all_proxy` unset.

## Known tool limits (affect these numbers)

Fixed limits are listed as fixed — they affected scores measured before
the fix, and the ledger keeps those scores as history. Current limits
still apply to every new measurement.

### Fixed — no longer affect new measurements

- **`transition-all` false positive — fixed.** `web-audit.mjs` used to
  flag any element whose computed `transition-property` is `all` — which
  is the CSS initial value, so on a page with no transitions at all every
  element matched (mfw: 29/29 elements, 4 points). The script now only
  counts an element when its `all` transition actually animates
  (`transition-duration > 0`). Evidence: mfw re-measured 86 → 90 with
  the fixed scripts (BENCHMARK-RESULTS.md, rung 6); the two 86 ledger
  entries predate the fix and are kept as history.
- **HTTP error statuses not detected — fixed.** `page.goto` used to
  succeed on a 404 (Playwright only fails on network errors), so a dead
  page audited as if it were the intended screen — a "Not found" stub
  scored 86 (kangminsuk.com, listed under Rejected). The audit now
  records a non-2xx HTTP status per viewport and the report carries
  `valid: false` with `invalidReasons`; `unslop-score.py` refuses to
  score such a report. Always check `valid` before trusting a score.
- **Mid-run viewport crash — fixed.** The audit used to crash
  (`TypeError: Cannot read properties of undefined (reading
  'horizontal')`) when a viewport errored mid-run (seen on hey.com when
  the 1280 px goto timed out); the crashed run's partial score was
  invalid. A failed viewport is now caught per viewport, recorded as an
  error entry, and the run completes with `valid: false`.

### Current limits

- **Strict CSP blocks the grayscale screenshot.** The audit injects an
  inline style; pages with `style-src 'self'` (gov.uk) fail those
  viewports. `--no-screenshot` avoids it, at the cost of the gray pass.
- **Slow pages time out** at the 30 s default goto timeout; use
  `--timeout 60000`.
- **Contrast counts fully transparent (gradient) text as 1:1.** Gradient
  text is covered by the `gradient-text` rule, not by contrast; a 1:1
  contrast finding on gradient text is the same artifact, not a second
  failure.
- **Cross-origin stylesheets cannot be read.** The focus check may miss a
  `:focus-visible` rule that lives in one (reported as "could not be
  inspected" where it applies).
- **Title-case still flags any two capitalized words in a row.**
  `check_title_case` now skips `<style>` content and date ranges (rung 8
  scanner fix). The rung 7 vs 8 title-case comparison is not purely skill:
  the scanner change lowered the numbers too. The check still cannot tell
  a proper noun from Title Case. Two-word data names
  (person/company names in tables, feeds, aria-labels) keep their
  natural capitals and are the allow-listed residual — with real
  two-word data names present, `title-case` cannot read zero
  (checklist #25). Evidence: BENCHMARK-RESULTS.md, rung 7 (title-case
  "almost unmoved — a scanner limitation", translated from the
  Indonesian benchmark note) and rung 8
  (baseline 8,8 → 2,8; revision 9,0 → 7,8, with one outlier file at 10).
