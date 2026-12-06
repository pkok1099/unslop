# Formulas — universal appendix

New appendix for `unslop-design`. It collects the geometry and scale math
that the checklist states as rules but never derives. Every formula here
applies on all four surfaces (universal, web, Android, desktop); the
platform files (`platforms/web.md`, `platforms/android-compose.md`;
`platforms/desktop.md` is planned, not written — see PRD §4.4) add only
platform-specific values on top of these.

## How to read this file

- Each formula is numbered **F1–F10** so reviewers can cite it ("F1") the way
  they cite checklist fixes ("#9").
- **Derivation** is the geometry or the reason. Where there is no derivation,
  only a measurement or a convention, the section says so.
- **[heuristic]** marks a value that is a practitioner rule of thumb, not a
  law of nature. Heuristics are still usable — they are how the checklist
  itself works — but check them by eye (squint test, grayscale
  pass); a measured result may overrule them.
- **Source** names where the number comes from: a checklist fix (`#n`), the
  Gestalt skill, WCAG, or a platform guideline.
- Every worked example shows its arithmetic. Check every result by
  adding the parts back together.

## Units

- **pt** — iOS point. **dp** — Android density-independent pixel.
  Both are density-independent: 44 pt on iOS and 48 dp on Android describe
  the same idea (a finger-sized target) on their own platform. Do not convert
  between them; use the platform's number (F7).
- **px** — CSS pixel on the web, at 1×. On the web the type scale is in
  `rem`, so it follows the reader's text size (#2); the spacing scale uses
  the same unit as the rest of the layout.
- All formulas in this file are unit-agnostic: put pt, dp or px in, get the
  same unit out. Never mix units inside one formula.

---

## F1 — Concentric radii

**Formula**

```
R_inner = R_outer − padding
if R_inner ≤ 0, then R_inner = 0
```

**Derivation.** A rounded corner is an arc of a circle. Two arcs have a
constant gap between them exactly when they share the same center — that is
what "concentric" means. The outer arc's center sits `R_outer` from each
outer edge. The inner element's edges sit `padding` inside the outer edges,
so its arc center sits `padding + R_inner` from each outer edge. Equal
centers require `padding + R_inner = R_outer`, hence
`R_inner = R_outer − padding`. The gap between the arcs is then
`R_outer − R_inner = padding` at every point of the corner.

If the radii are made equal instead (`R_inner = R_outer`), the centers are
`padding` apart in both axes and the gap is no longer constant: it stays
`padding` on the straight edges but grows to `padding × √2 ≈ 1.41 × padding`
on the 45° diagonal. The corner looks pinched on the straights and loose on
the diagonal — the eye reads it as "something is off" without being able to
say why.

**Worked example.** A card with outer radius 24 and padding 16, with a
button inside it:

```
R_inner = 24 − 16 = 8
```

Check: inner center at (16 + 8, 16 + 8) = (24, 24), which is exactly the
outer center (24, 24). Gap everywhere = 24 − 8 = 16 = padding. ✓

Wrong version for comparison — same card, inner radius kept at 24:

```
straight-edge gap = 16
diagonal gap      = 16 × √2 ≈ 22.6   (41% thicker at the corner)
```

Clamp example: outer radius 12, padding 16:

```
R_inner = 12 − 16 = −4  →  0 (square inner corner)
```

**Source.** Checklist #9 ("concentric radii (inner = outer − padding)").
**Watch out.** The formula assumes uniform padding. If horizontal and
vertical padding differ, there is no single concentric radius: use the
smaller padding for the radius and check the corner by eye. A radius of 0
(square) is always acceptable — a square corner inside a round one never
looks wrong; a wrong radius does.

---

## F2 — Switch knob geometry

**Formula**

```
D = H − 2g        knob size (square knob, side D)
T = W − H         knob travel
g + D + T + g = W   verification (must hold exactly)
```

`W` = track width, `H` = track height, `g` = gap between knob and track edge
(same on all four sides, at both ends), `D` = knob side, `T` = travel.

**Derivation.** Vertically the knob must fit with gap `g` above and below:
`g + D + g = H`, so `D = H − 2g`. Horizontally the knob at rest spans
`[g, g + D]`; fully on it spans `[W − g − D, W − g]`. Travel is the distance
between those two positions: `T = (W − g − D) − g = W − D − 2g`. Substituting
`D = H − 2g` gives `T = W − (H − 2g) − 2g = W − H`. The travel depends only
on the track's width and height, never on the gap. The verification line is
the whole track read left to right: left gap + knob + travel + right gap.

**Worked example.** Track 40 × 22, gap 2 (the switch in this skill's own
history: 40 × 22 dp, knob 18 dp):

```
D = 22 − 2×2 = 18
T = 40 − 22 = 18
check: 2 + 18 + 18 + 2 = 40 = W  ✓
```

Knob positions: off spans x = 2…20, on spans x = 20…38. Right gap when on:
40 − 38 = 2 = g. Top gap: y = 2, knob bottom at 2 + 18 = 20, bottom gap
22 − 20 = 2 = g. The gap is 2 on all four sides at both ends. ✓

Second example, track 48 × 28, gap 3:

```
D = 28 − 2×3 = 22
T = 48 − 28 = 20
check: 3 + 22 + 20 + 3 = 48 = W  ✓
```

**Source.** Checklist #5 (radii) and the switch formula recorded in this
project's own history; the geometry is exact, not a heuristic.
**Watch out.** If `D ≤ 0` the gap is too big for the track — reduce `g` or
enlarge the track. If the knob is circular rather than square, `D` is its
diameter and the same formulas hold. The rule "put a circle at the end of
the track and the knob must sit centered in it, equidistant top, bottom and
side" is exactly `g` being equal on all sides — it is pure geometry, and
this formula is how you check it.

---

## F3 — Centering an element inside a container

**Formula**

```
offset = (H − D) / 2
```

`H` = container height, `D` = element height (or diameter for a circle).
The same formula centers horizontally with `W` and the element's width.

**Derivation.** The leftover space is `H − D`. Splitting it equally above
and below centers the element. That is all the formula is: exact
arithmetic, not a heuristic.

**Worked example.** Send button in a chat input bar: bar height 56,
button diameter 40:

```
offset = (56 − 40) / 2 = 8
```

Check: 8 + 40 + 8 = 56. Top gap 8, bottom gap 8. ✓

For the button to sit "most fittingly" inside the pill, make the side gap
the same 8: then the gap is uniform on all four sides and the button reads
as nested in the capsule, the same "equal at every point" idea as F1.

Second example: bar height 48, button diameter 32:

```
offset = (48 − 32) / 2 = 8
```

Check: 8 + 32 + 8 = 48. ✓

**Do not compute by hand when the platform does it.** In CSS,
`align-items: center` on a flex row centers the button however the bar's
height changes; in Compose, `Row(verticalAlignment = Alignment.CenterVertically)`
does the same. Use the formula to *check* a layout (or to set the one
margin that makes the gaps uniform), not to hard-code offsets that break
when the container grows.

**Growing containers.** If the container can grow taller (a multi-line text
field), a centered element drifts to the middle of the grown box. Bottom-align
it instead (`align-items: flex-end` / `Alignment.Bottom`) so it stays next
to the last line of text, where the action belongs.

**Source.** Exact geometry. Related: checklist #43 (rails), #9 (uniform gaps).

---

## F4 — Optical centering

**The problem.** The geometric center of a shape's bounding box is not
always where the eye sees its center. For shapes whose visual mass is not
symmetric, centering by bounding box makes the shape read as shifted. Fix
it with a small nudge toward the missing mass. This section
derives the nudge from the shape's centroid (its center of mass for a
uniformly filled shape) and then states the practical rule of thumb.

**Derivation, play triangle.** A right-pointing triangle with vertices
(0, 2), (0, 22), (16, 12): base on the left, apex on the right. Its
centroid is the average of its vertices:

```
centroid x = (0 + 0 + 16) / 3 ≈ 5.33
bounding-box centre x = 16 / 2 = 8
```

The visual mass sits 8 − 5.33 ≈ 2.67 left of the geometric center. To make
the triangle *look* centered, shift it right by that amount. In general, for
a triangle, the centroid sits 1/3 of the altitude from the base, so the
nudge is `width / 6` toward the apex.

**Worked example.** Play triangle 16 wide in a 24-unit icon grid:

```
nudge right = 16 / 6 ≈ 2.67 units
```

**Derivation, up arrow.** An arrow is a triangular head plus a rectangular
shaft, and the head carries more area, so the mass sits above the geometric
center. Take a head 20 wide × 8 tall and a shaft 4 wide × 12 tall (total
height 20):

```
head area   = ½ × 20 × 8 = 80,   centroid y = (0 + 8 + 8) / 3 ≈ 5.33
shaft area  = 4 × 12 = 48,       centroid y = 14
combined centroid y = (80 × 5.33 + 48 × 14) / (80 + 48) ≈ 8.58
bounding-box centre y = 20 / 2 = 10
nudge down = 10 − 8.58 ≈ 1.42  (≈ 7% of the height)
```

**Rule of thumb [heuristic].** Nudge a triangle or arrow toward its apex /
against its heavy end by roughly 5–10% of the icon's size (1–2 units on a
24-unit grid for typical icons), then verify by eye — the squint test from
the Gestalt skill is the judge, not the arithmetic. The centroid is the
theory; the eye is the verdict. Symmetric shapes (circle, square, plus)
need no correction: their centroid *is* their geometric center.

**Text.** The same effect applies to a single-line label: centering by the
full line box (which includes descender space and half-leading) makes the
text read as sitting low. Center by cap height instead — in modern CSS,
`text-box-trim` does this; otherwise nudge the text up by roughly half the
descender depth and check by eye. **[heuristic]**.

**Source.** Geometry (centroid of a triangle / composite shape); the
5–10% nudge is a practitioner heuristic — no measured constant exists, and
none is claimed here. Related: checklist #33 (one icon style, drawn at its
size). Note: most icon sets (Material Symbols, SF Symbols) already bake
optical corrections into their glyphs — apply F4 to custom-drawn shapes,
not to a system icon that is already corrected.

---

## F5 — Grouping gap ratio (Gestalt)

**Formula [heuristic]**

```
between-group gap ≥ 1.5 × within-group gap
(prefer 2×; the checklist's own numbers give 2–4×)
```

**Derivation.** Grouping follows *relative* distance ratios (Kubovy's Pure
Distance Law: grouping strength decays exponentially with relative
distance), not absolute pixels. What the eye reads is "these are closer to
each other than to those." The ratio between the gaps is what matters,
so make it large enough to survive at a glance. The 1.5–2× floor
is a practitioner heuristic, not a scientific constant: the Gestalt skill
states this explicitly, and the check is the squint test, not the number.

**Worked example.** Within-group gap 8:

```
between-group gap ≥ 8 × 1.5 = 12   (floor)
prefer              8 × 2   = 16
```

Cross-check against checklist #8, which prescribes 8–12 inside a group and
24–32 between groups:

```
smallest ratio in #8 = 24 / 12 = 2.0
largest  ratio in #8 = 32 / 8  = 4.0
```

So #8's own numbers (2–4×) sit above the 1.5–2× floor. The two rules agree;
F5 is the floor, #8 is the worked prescription. ✓

**Source.** Gestalt skill (local-gestalt-ui): escalation ladder step 1,
"practitioner floor: between ≥ 1.5–2× within (heuristic, NOT a scientific
constant — verify with the squint test)". Checklist #8.
**Watch out.** A ratio is not a substitute for the squint test: blur the
screen and check that the visible clumps match the functional groups. If
they don't, widen the ratio — never add a box to force it (the ladder says:
proximity first, similarity second, connectedness third, common region
last).

---

## F6 — Line length

**Formula [heuristic]**

```
45–75 characters per line (measure in ch units: max-width: 45ch–75ch)
```

**Reason.** Too short and the eye jumps to the next line too often, breaking
reading rhythm; too long and the eye loses the start of the next line on the
return sweep. The 45–75 range is the typographic consensus (Bringhurst,
*The Elements of Typographic Style*, puts the ideal near 66 characters);
the checklist adopts it as #27.

**Worked example.** Body text at 16 px, average character width ≈ 0.5 em
= 8 px:

```
45 characters × 8 px = 360 px
75 characters × 8 px = 600 px
```

So a text column of roughly 360–600 px at 16 px body type. On a 390 px
phone with 16 px margins the content width is 390 − 2 × 16 = 358 px, which
holds about 358 / 8 ≈ 45 characters — the low end of the range, and fine.

**Source.** Checklist #27 ("Paragraphs at 45–75 characters per line").
**Watch out.** Count characters, not pixels: the same pixel width holds
fewer characters in a wide language or a wide face. In CSS, set
`max-width: 65ch` on the text block and let the face decide the pixels.
Headlines and captions are exempt — the rule is for running text.

---

## F7 — Touch target

**Formula**

```
minimum hit area ≥ 44 pt (iOS) / 48 dp (Android)
```

The *visual* may be smaller than the target; the *hit area* is what counts.

**Reason.** A fingertip is roughly 8–10 mm wide. Apple's Human Interface
Guidelines set 44 × 44 pt as the minimum tappable area; Material Design
sets 48 × 48 dp. These are platform guidelines, measured against real
hands — not taste, and not overrulable by a project decision (the skill
says contrast and target size cannot be allowed away).

**Worked example.** A 24 dp icon on Android must still offer a 48 dp hit
area. Pad it equally on all sides:

```
padding each side = (48 − 24) / 2 = 12 dp
check: 12 + 24 + 12 = 48  ✓
```

iOS equivalent: a 20 pt icon in a 44 pt target:

```
padding each side = (44 − 20) / 2 = 12 pt
check: 12 + 20 + 12 = 44  ✓
```

**Web.** The same math in CSS px, measured on the rendered hit area: a
20 × 20 px icon in a 44 × 44 px target needs (44 − 20) / 2 = 12 px
padding on each side; check 12 + 20 + 12 = 44 ✓. Or set the floor
directly on the control: `min-width: 44px; min-height: 44px` (padding
centers the visual). Either way the *rendered* size is what counts —
`web-audit.mjs` measures `getBoundingClientRect()` on mobile viewports
(390 px) and reports under 24 px as a fail, 24–43 px as a warn; both
must read zero (checklist #41).

**Web links.** Measure a text link by its rendered box. An
unpadded link is exactly its line-height tall: a 21 px line is a
21 px target. Pad it like the icon in the worked example — vertical padding each side
= (44 − line-height) / 2; a 21 px line needs 12 px top and bottom
(check: 12 + 21 + 12 = 45 ✓). The same math covers the brand link
(24 px tall → 10 px each side is exact, but 10 px is off the spacing
scale, so round up to 12 px: 48 px total) and nav links. A link
narrower than 44 px needs `min-width: 44px`. Visually-hidden inputs
(1 × 1 px radios/checkboxes) measure 1 × 1 px: build the control as
a `<button>` instead, or size the input itself to the floor.

**Source.** Apple Human Interface Guidelines (44 pt); Material Design
(48 dp). Checklist #41 ("Height ≥ 44 pt / 48 dp") and the accessibility
note ("touch targets ≥ 44").
**Watch out.** Do not shrink the target to fit a dense layout — shrink the
visual and keep the hit area, or drop the control. A 24 dp icon with a
48 dp hit area is correct; a 24 dp icon with a 24 dp hit area is a miss
waiting to happen.

---

## F8 — Spacing scale

**Formula**

```
4 / 8 / 12 / 16 / 24 / 32 / 48 / 64
neighbours ≥ ~25% apart
```

**Derivation.** The scale is hand-picked and non-linear: values spread
further apart as they grow, so that any two neighboring steps are visibly
different decisions. The "≥ ~25%" floor is the test: if two steps are
closer than that, the eye cannot tell them apart and there is no decision
to make between them — one of them is noise.

**Worked example.** Check every neighbor of the scale:

```
 8 /  4 = 2.000  (+100%)
12 /  8 = 1.500  (+50%)
16 / 12 = 1.333  (+33%)
24 / 16 = 1.500  (+50%)
32 / 24 = 1.333  (+33%)
48 / 32 = 1.500  (+50%)
64 / 48 = 1.333  (+33%)
```

Smallest step is +33%, above the +25% floor. ✓

Violation example — stray values 13, 15, 18:

```
15 / 13 ≈ 1.154  (+15% — below the floor)
18 / 15 = 1.200  (+20% — below the floor)
```

Both fail; that is why a stray 13, 15 or 18 is noise. A value of 20 is
allowed only if the project already has it (#1).

**Source.** Checklist #1.
**Watch out.** The 25% floor applies to *spacing*, not to type: the type
scale (F9) deliberately uses smaller steps. Do not "fix" a type scale by
applying this rule to it.

---

## F9 — Type scale

**Formula**

```
12 / 14 / 16 / 18 / 20 / 24 / 30 / 36 / 48
two weights only: regular 400–500, emphasis 600–700
nothing below 400 in UI
```

**Derivation.** The scale is hand-picked, not modular or relative (#2):
each size is chosen for a job (caption, body, title, hero), not computed
from a ratio. That is why its steps are smaller than the spacing scale's —
at small sizes a 2-unit step is already a visible change, and the scale is
tuned by eye, size by size.

**Worked example.** Check the steps:

```
14 / 12 = 1.167  (+17%)
16 / 14 = 1.143  (+14%)
18 / 16 = 1.125  (+13%)
20 / 18 = 1.111  (+11%)
24 / 20 = 1.200  (+20%)
30 / 24 = 1.250  (+25%)
36 / 30 = 1.200  (+20%)
48 / 36 = 1.333  (+33%)
```

Companion rule — line height is inverse to size (#27):

```
14 px body  × 1.5 = 21 px line height
30 px title × 1.2 = 36 px line height
```

To de-emphasize, use color or size, never a weight below 400: thin text
at small sizes is the first thing to fail in sunlight, at a distance, or
for low vision.

**The scale in rem (web).** At the default 16 px root, the nine steps are:

```
12 px = 0.75rem     14 px = 0.875rem    16 px = 1rem
18 px = 1.125rem    20 px = 1.25rem     24 px = 1.5rem
30 px = 1.875rem    36 px = 2.25rem     48 px = 3rem
```

**Growth rule.** Every step is at least 1.10× the previous step. The
smallest step in the table is 18→20 at 20/18 ≈ 1.11×; every other step is
1.14× or more. A size that is not on the scale — a stray 17, say — is the
type equivalent of the off-scale spacing in F8: pick the nearest step on
the scale instead. Checklist #2 says which step each element uses.

**Why rem, mechanically.** `web-audit.mjs` doubles the root font size
(16 px → 32 px) and re-reads every sampled text element. A size written
in `rem` doubles with it (1rem: 16 px → 32 px); a size written in `px`
does not move at all (16px stays 16px) and is reported as
`type-not-growing` (fix #2) — even when its value sits on the scale. That
is why the unit is part of the rule, not a preference: the check measures
growth, and only `rem` grows. (`em` counts only under a `rem`-sized
parent, where it inherits the growth.) `slop-scan.py` checks the other
half: any `font-size` whose value is off the scale is reported as
`off-scale`. Both checks must read zero (checklist #2).

**Source.** Checklist #2 (scale and weights), #27 (line height).
**Watch out.** On the web the scale is in `rem`, so type follows the
reader's text size (Dynamic Type, Android font scale, browser text-only
zoom); a scale in `px` ignores it. A size that is not on the scale — a
stray 17, say — is the type equivalent of the off-scale spacing in F8:
pick the nearest step on the scale instead.

---

## F10 — Fluid width

**Formula**

```
container width = min(100%, max-width)
grid track      = minmax(min, 1fr)
clamp(value)    = clamp(min, preferred, max)
```

**Derivation.** A fixed px width is a promise the viewport cannot keep: a
600 px panel on a 390 px phone scrolls sideways (checklist #57). A fluid
container keeps the promise by construction: `width: 100%` fills the
viewport, `max-width` caps it on wide screens, so the rendered width is
`min(100%, max-width)` at every viewport. For grids,
`minmax(240px, 1fr)` lets tracks shrink to their minimum and then share
the leftover space, so cards reflow instead of overflowing.
`clamp(16px, 4vw, 32px)` does the same for a single value: never below
the min, never above the max, fluid in between.

**Worked example.** A 600 px panel on a 390 px phone:

```
width: 600px                  → rendered 600 px, overflows by 210 px
width: 100%; max-width: 600px → rendered min(390, 600) = 390 px ✓
```

A three-column grid at a 390 px viewport:

```
grid-template-columns: repeat(3, 300px)              → 900 px, overflows
grid-template-columns: repeat(auto-fit, minmax(240px, 1fr))
  → one 390 px track at a 390 px viewport ✓
```

**Source.** Checklist #57.
**Watch out.** On a block container `max-width` alone is enough (width:
auto already fills the parent); add `width: 100%` when the element is
inline-block, a flex item, or otherwise sized by its content. And
`min-width` on a grid child defeats `minmax()`: a child with
`min-width: 500px` forces its track to 500 px whatever the viewport —
grid children that must shrink need `min-width: 0`.

---

## Quick reference

| # | Formula | Source | Kind |
|---|---------|--------|------|
| F1 | `R_inner = R_outer − padding` (clamp ≥ 0) | #9 | exact |
| F2 | `D = H − 2g`, `T = W − H`, check `g + D + T + g = W` | #5 | exact |
| F3 | `offset = (H − D) / 2` | geometry | exact |
| F4 | triangle nudge ≈ `width / 6` toward apex; arrow nudge ≈ 7% of height | geometry + eye | heuristic |
| F5 | `between-group gap ≥ 1.5–2 × within-group gap` | Gestalt, #8 | heuristic |
| F6 | 45–75 characters per line | #27 | heuristic |
| F7 | hit area ≥ 44 pt (iOS) / 48 dp (Android) | HIG, Material, #41 | guideline |
| F8 | spacing `4/8/12/16/24/32/48/64`, neighbours ≥ ~25% apart | #1 | rule |
| F9 | type `12/14/16/18/20/24/30/36/48`, weights 400–500 / 600–700 | #2, #27 | rule |
| F10 | container `min(100%, max-width)`; grid `minmax(min, 1fr)` | #57 | rule |

## What this file does not cover

Motion durations and spring parameters, dark-mode token math, and contrast
ratios belong to their own appendices (`motion.md`, `dark-mode.md`) and to
`scripts/contrast.py` — this file is geometry and scale only. Anything
marked **[heuristic]** here is a starting value: measure the render, run the
squint test, and let the eye overrule the number.
