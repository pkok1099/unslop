# Process

> **Reconstruction note.** This file rebuilds `process.md` from every reference
> to it in `SKILL.md` (unslop-design v1.14.2). Nothing here is copied from the
> upstream repository; it is rewritten in the skill's own words. Where `SKILL.md`
> names a step without describing it, this file says so and marks it
> `[unspecified]` instead of inventing the detail. Those gaps are collected in
> the appendix.

## How this file is used

- **Quick mode** uses §2 (the passes), §4 (the second critic), and §5
  (the revision pass, when applying fixes to existing markup).
- **Full flow** uses §1–§4 in order.
- Checklist numbers (`#n`) are cited where a step applies a fix; the fixes
  themselves live in `checklist.md`. Principles are cited as "principle n".

---

## §1 Inventory

Purpose: know exactly what is being reviewed before any judgment is made.

1. **Collect the material.** Every video the user supplied (frames), every
   screenshot, every screen, and every state. States include empty, loading,
   error, no permission, and free vs. paid (checklist, "States"). Minimum:
   one frame per distinct screen or state; a video that shows a flow
   contributes one frame per step of the flow.
   `[unspecified: SKILL.md does not say how frames are extracted from a video
   or how many per video. One frame per distinct screen/state is this
   reconstruction's minimum.]`
2. **Locate each screen in the code.** File and component for every
   screen/state. A screen that cannot be located is listed as *unlocated*,
   not skipped: it is still reviewed from the render, and the report says so
   (principle 9 — what can't be compiled in your environment gets audited by
   reading, and the PR says so).
3. **Measure.** Run `scripts/slop-scan.py` on the UI code and, for the web,
   `scripts/web-audit.mjs` on each key page. Save the outputs as the baseline
   (quick mode: `--save --json > .unslop/before.json`). The scan gives
   findings by fix number; the audit gives the rendered census (every
   size, color, radius, shadow and spacing in use), computed contrast, focus
   states, overflow, and a grayscale screenshot.
4. **Name the surface mode of each screen** — Operate, Persuade, Read, or
   Experience (SKILL.md, "Surface modes") — before judging it. The mode sets
   the expression budget for everything after.
5. **Record the project's own decisions first.** Read `.unslop/context.md`
   if it exists and follow its **Keeps**. Run the scripts with the project's
   own `--scale`, `--type-scale`, and `--allow` for rules its written
   decisions cover. Contrast and unverified claims can't be allowed, nor can
   focus or target size.

**Output of §1:** a list of screens × states, each with its code location
(or "unlocated"), its surface mode, and its baseline scan + audit.

---

## §2 The passes

Run on the render (screenshot, mock, or live page), not on the code. Six
passes, in order. Each pass answers one question; write down what you see
before moving to the next. A pass that finds nothing is a result, not a
skipped step.

### 2.0 The six passes

1. **One second.** Look at the screen for one second, then look away. What
   do you remember? The answer must be the screen's job: the hero number, the
   one action, and the one message (principle 3, #11). If you remember the chrome,
   the badge, or the decoration instead, the hierarchy is wrong.
2. **Squint.** Blur the screen (squint, or scale it down). The visible clumps
   must match the functional groups: one clump per group, the hero clump
   biggest. A clump that mixes two groups, or a group split across two
   clumps, is a grouping failure (#8, #40).
3. **Cover the logo.** Hide the logo or wordmark. The screen must still read
   as this product and no other: the signature, the palette, and the voice
   (#6, #47). If it could be any app, the personality is inherited, not
   chosen.
4. **Left edges.** Draw the rails (#43): one left edge, one right edge. Every
   block starts on the same left line and ends on the same right one.
   Whatever pokes out is a bug. A row that bleeds off the right edge must do
   so deliberately, to say "there's more".
5. **Gray.** Look at the grayscale version (the audit's grayscale screenshot,
   or desaturate the render). The hierarchy must survive with no color at
   all: spacing, size, weight, and contrast do the work (principle 2). If the
   primary action or the hero number disappears in gray, color was doing the
   job — fix the structure, not the color.
6. **Ten-app lineup.** Put the screen beside ten comparable apps. It must
   read as its own product, not as the template they all share (#65: the
   default AI screen is greeting → hero stat card → 2×2 tile grid → list →
   five-tab bar).
   `[unspecified: SKILL.md does not describe the lineup procedure — which ten
   apps, or what counts as passing. This reconstruction's minimum:
   same-category apps; pass means a stranger could tell this screen apart
   from the other ten without reading the logo.]`

Run the passes in light and dark, at the largest text size, and with real
data (long names, empty, and 2,000 items) — principle 9. For a phone mock, render
at device size and density.

### 2b Concept

**Definition** (principle 7, SKILL.md): a concept is one sentence from the
domain that decides type, layout, color, and motion, scaled to the surface
mode.

How to find it:

1. Write the screen's one job and what the user does in ten seconds (#65).
   The concept must serve that job; a concept the product's content doesn't
   ask for stays a signature.
2. Write the concept as one sentence, in the domain's words — not a style
   ("modern", "clean") and not a font or effect. The concept decides: the
   display face for the hero (#6), the blocks themselves, the palette's hue
   and value (not only the accent), the shape language, and the tab labels
   in the domain's words (#65).
3. **Scale it to the surface mode.** Operate and Read get a signature, never
   a fill; Persuade gets one bold idea; Experience gets a whole world
   (SKILL.md, "Surface modes"). An Operate app with an established signature
   skips this step entirely (full flow, step 3).
4. **Write the "stops at" line.** List explicitly what stays plain — the
   surfaces the concept does not touch. The concept never buys lower
   contrast, invented data, or decoration (principle 7). At most one
   dark/hero surface per screen, and none in sheets or modals (principle 3).
   The signature family (#47) degrades gracefully where it doesn't apply.
5. Use an illustration only when it is an object of the concept,
   drawn with its rules, and it earns its height: it carries data (a fill level,
   a state, and progress) or stays under about a quarter of the screen and gives
   way first at the largest text size (#35).

Refine vs. redesign: a refine keeps the skeleton and skips the concept; a
redesign replaces it. Most requests are refinements (SKILL.md, "Refine or
redesign").

### 2c Three directions

Only for a redesign, and only on one key screen. A refine skips this.

1. Explore three directions as parallel agents (or one after another, keeping
   the outputs separate, if there are no subagents), each on the same key
   screen.
2. In quick mode, for a Persuade or Experience redesign only: write three
   one-line concepts and pick one.
3. The user picks one direction. The other two are kept, not deleted — they
   are the record of what was not chosen.

`[unspecified: SKILL.md does not say how the three directions must differ
from each other or what a direction must contain. This reconstruction's
minimum: each direction states its concept sentence, its hero treatment, and
its palette — enough for the user to choose between them.]`

---

## §3 Jury, then redraw

1. **Jury.** The reviewers (3–4, one per area, from full-flow step 4) form
   the jury.
   `[unspecified: SKILL.md does not describe the jury's composition beyond the
   reviewers, nor how it decides — vote, consensus, or the orchestrator's
   call. This reconstruction: the jury's output is a single list of values
   (what matters most, what must not change), agreed by the reviewers; the
   orchestrator records it and breaks ties. The mechanics are a gap to be
   decided, not a step to improvise per round.]`
2. **Redraw.** The boards, the spec cards, and the decisions take the jury's
   values. Every board is redrawn against those values — not patched,
   redrawn — so the jury's decision is visible in the work, not only in the
   notes.
3. **Winning proposal.** One HTML page with: before/after at the same width,
   the filled spec card (`spec-card.md`), and the list of decisions. The second critic (§4)
   checks it before the user sees it.
4. **The user chooses.** Publish the before/after and wait for the user's
   "yes" before implementing (working agreement). No project file changes
   before the "yes".

---

## §4 The second critic

The second critic is a fresh read of the proposal, done from the image alone
before rereading any notes. It scores the proposal on six axes and gives one
verdict: pass or revise.

### The six axes

> **Note on the letters.** SKILL.md names the axes only as "H R S E Honesty
> Fit" and does not expand H, R, S, or E. The expansions in this section are this
> reconstruction's reading, chosen from the skill's own vocabulary (checklist
> section names and principles). If the upstream defines the letters
> differently, the upstream wins and this section must be corrected.

| Axis | What it measures | Grounded in |
|---|---|---|
| **H — Hierarchy** | One thing to read first; the answer leads; everything else steps back by de-emphasizing the competition, not by inflating the hero. | Principles 2–3; #11, #13, #41 |
| **R — Readability** | Running text reads without effort: hand-picked type scale and two weights, line height inverse to size, 45–75 characters per line, left-aligned, real typographic characters, tabular figures where numbers line up. | #2, #25–#29, #61 |
| **S — Spacing & system** | Values come from the scales, not from eyeballing: one spacing scale, one type scale, one palette with shades, named elevation, uniform padding, concentric radii; groups separated by space before rules or borders. | #1–#10, #31, #68 |
| **E — Expression** | The signature and the concept, scaled to the surface mode; decoration earns its place or goes; the screen reads as this product, not the template. | Principle 7; #30, #34, #47, #58, #65 |
| **Honesty** | Nothing invented, nothing inflated: every number exists, every delta names its baseline, every claim is sourced, no implied feature, no lying empty state. | Principle 6; #16, #17, #64 |
| **Fit** | The screen fits its surface mode and its platform: the right job, the right expression budget, platform conventions respected, states drawn (empty, loading, error, no permission, free vs. paid). | Surface modes table; #65; principles 7–8; checklist "States" |

### The 1–5 scale

Score each axis from the image alone. **3 is the bar:** the axis is
acceptable and needs no change.

- **5 — Exemplary.** The axis is the reason the screen works; it could be
  shown as the example for the rule.
- **4 — Good.** No fix needed; at most a polish note.
- **3 — Acceptable.** The axis holds up; minor weaknesses exist, but none
  that mislead or slow the reader. This is the pass mark.
- **2 — Weak.** The axis fails in a specific, nameable way (cite the
  checklist number). The proposal needs a fix on this axis before showing.
- **1 — Broken.** The axis misleads: the wrong thing leads, text is
  unreadable, numbers are invented, or the screen cannot do its job. The
  proposal needs rework, not a tweak.

**Under 3 on any axis, revise before showing.** A "revise" verdict means one
more pass; if it still holds after that pass, show it with the verdict stated
(SKILL.md, quick mode step 3).

### Procedure

1. **Image alone.** For Persuade and Experience screens, run the critic once
   from the image alone, before rereading your own notes. For Operate and
   Read, answer the critic's questions yourself (SKILL.md, quick mode
   step 3).
2. **The three questions.**
   `[unspecified: SKILL.md says the critic answers "its questions 1–3" but
   never lists them. This file does not invent them. Until they are supplied,
   the critic's questions are an open gap — see appendix. The usable minimum
   until then: score the six axes from the image alone, then read the notes
   and check whether any axis score changes.]`
3. **Score.** Fill the six axes (`H _  R _  S _  E _  Honesty _  Fit _`) and
   write one line per axis under 4, naming the checklist fix.
4. **Verdict.** Pass (all axes ≥ 3) or revise (any axis < 3). A revise verdict
   lists the fixes, in checklist order, one at a time.

### Report

End every proposal with the report from SKILL.md quick mode, filled honestly,
so a skipped step shows:

```text
Render looked at   yes / no (which widths, light/dark)
Passes             one second · squint · logo · edges · gray · lineup
Six axes           H _  R _  S _  E _  Honesty _  Fit _
Spec card rows     the rows the after uses
Contrast           pairs measured (web-audit, or scripts/contrast.py for native)
Score              X → Y (same files, same script version, --allow if any)
Context            .unslop/context.md read / none (offer init once)
Not checked        largest text, dark, long data, … (say which)
```

## §5 Revision pass

> **Note.** This section is new in this repo (added 2026-12-05), not a
> reconstruction of the upstream `process.md`. It exists because a
> revision that only changes values leaves four rules untouched: they live
> in the markup, not in the values, so only a structural change fixes
> them.

When the job is revising an existing page against the checklist — quick
mode step 4, or a revise pass on generated markup — "keep the same
content" means keep the same **information**, not the same markup. The
facts, numbers, labels' meaning, and destinations stay; the buttons,
headings, and widths that carry them may change, and for four rules they
must change.

**The four rules that need structure, not values.** A revision that only
recolors and respaces cannot fix these:

| Rule | What is wrong | What the revision changes |
|---|---|---|
| #41 small-target | an interactive element under the 44 pt / 48 dp hit area (F7) | enlarge the control, or pad its hit area to the floor — never shrink the target to fit a dense layout; audit every `<a>` (brand, nav, card, and skip links) and replace visually-hidden radio/checkbox inputs with `<button>` controls |
| #25 title-case | headings or labels in Title Case | rewrite the text in sentence case ("Your subscriptions") — including the `<title>` tag and date ranges (join with "to"); data names keep natural capitals and are the allowed exception |
| #64 empty-action | a control with an empty action, or a link with an empty href | remove the control, or wire it to a real destination; a dead control never ships |
| #57 fixed-width | a fixed width of 400 px or more | replace it with `max-width` and a fluid layout (`minmax()`, percentages) |

The mechanical specs for the four live in the checklist — #41 (target
size, formulas.md F7), #25 (sentence case), #64 (real action), #57
(fluid width, formulas.md F10) — and this section only says when
structure must change.

**Check.** After revising, all four must read zero: `slop-scan.py`
covers title-case, empty-action, and fixed-width; `web-audit.mjs` covers
small-target (rendered hit areas). The one exception is #25 data names:
two-word person/company names in tables, feeds, and aria-labels keep
natural capitals and are allowed by category — everything else must
read zero. A revision that leaves any of the four above zero outside
that exception is not finished — say so in the report instead of
showing it as done.

**Scope.** This section is about a revision pass against the checklist. A
user-requested *refine* (SKILL.md, "Refine or redesign") is a different
job: the user has asked to preserve the layout, and the refine keeps it.
If a refine is also asked to satisfy the checklist and one of the four
rules cannot be fixed without changing structure, report it as "cannot
fix without changing structure" — do not silently leave it, and do not
quietly redraw the screen the user asked to keep.

---

## Appendix — what SKILL.md does not say

1. **The expansions of H, R, S, E** (§4). Only the letters are given.
2. **The critic's questions 1–3** (§4). Referenced but never listed.
3. **The ten-app lineup procedure** (§2). Named, not described.
4. **Frame extraction** (§1). "Frames from the videos" — no count or method.
5. **Jury mechanics** (§3). Who decides and how.
6. **What a "direction" contains** (§2c). No required contents.
7. **The six-axes scale anchors.** SKILL.md gives only the threshold
   ("under 3, revise"); the 1–5 meanings in §4 are this reconstruction's.

These are open questions for the integrator, not details to improvise per
round. If the upstream defines any of them, the upstream definition replaces
the reconstruction.
