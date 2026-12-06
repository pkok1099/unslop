# Dark mode — the token system

Dark mode is not the light theme inverted. It is the same palette, re-valued:
same hues, same gray temperature, and new lightness assignments. Re-measure
every contrast pair, because no light value carries over. This file is
the companion to `checklist.md` #3–#5 (palette, temperature, elevation),
#19–#24 (color roles), #30–#32 (decoration, depth), #62 (system surfaces),
and principles 2 (hierarchy before color), 5 (measured contrast, not
assumed) and 7 (one signature gesture). Rules here are numbered D1–D10 so
reviewers can cite them ("D4") in their boards.

This file computes all ratios with the WCAG formula in the formula
box, from the hex values shown. Recompute them with
`scripts/contrast.py` when the tokens change; never quote a ratio from
memory.

## D1. One palette, two values

**What looks wrong:** a dark theme built by darkening every light token by
the same amount, or by picking a second, unrelated palette.

**What to do:** keep the hue and the gray temperature from the light theme
(#3, #4, D2). Change only lightness: backgrounds go near-black, text goes
near-white, the accent moves to a lighter shade of the same hue (D4). The
accent hue never changes between themes — a green brand is green in both,
or the user has two brands.

**How to check it:** put the light and dark token tables side by side
(see the worked example). Every row must share a hue family. A hue that
appears in only one theme is a second brand: delete it or name it a role.

**Never pure black.** The background floor is a very dark gray
(#121110 in the example, lightness 6.7%), never #000000. Pure black turns
the surface ramp into nothing — the first step has nowhere to come from —
kills the gray temperature (black has no temperature), and makes text
halate on OLED. Dark is a value, not the absence of light.

## D2. Gray temperature: the same in both themes

**What looks wrong:** warm grays in light, cool grays in dark (or the
reverse). Mixing temperatures reads as carelessness in light (#4); in dark
it reads as two different apps.

**What to do:** pick the temperature once and keep it. Test it on the
channel values: in a warm gray, red > blue in every shade; in a cool gray,
blue > red. The gap is small at the bottom of the ramp and grows toward
text. That is correct, because the eye reads temperature from the lighter
shades.

In the worked example (warm): background #121110 (r−b = 2), surface
#1E1C19 (5), #262320 (6), #2E2A26 (8), ink #F2EEE8 (10), muted #A8A198
(16). Every gray leans the same way.

**How to check it:** list the r−b (warm) or b−r (cool) difference for
every gray token. One sign flip is a bug.

## D3. The surface ramp: elevation is lighter surface, not shadow

**What looks wrong:** a dark card with a black shadow. A shadow is
darkness on darkness: on a near-black background it is invisible, so the
card reads as flat — and the designer, seeing no elevation, adds a border,
then a glow, and the screen fills with separators doing one job three
times (#68).

**What to do:** elevation in dark comes from lighter surfaces. Define
3–5 steps (#5), each roughly +3–4 points of HSL lightness over the one
below. The table lists the worked example's ramp. Yours will differ,
but the step size should not.

| Token | Hex | Lightness | ≈ white overlay on bg | Use |
|---|---|---|---|---|
| background | `#121110` | 6.7% | 0% | page |
| surface-1 | `#1E1C19` | 10.8% | ≈ 5% | cards, list rows |
| surface-2 | `#262320` | 13.7% | ≈ 8% | menus, raised cards |
| surface-3 | `#2E2A26` | 16.5% | ≈ 11% | sheets, modals |

The "≈ white overlay" column is a construction aid, not the token: the
ramp in this table is hand-warmed (blue channel pulled down a few units)
so the temperature holds. Build the ramp by overlay, then warm it — or build it
by hand and check the temperature (D2). Either way, the tokens are the
hex values, not the overlay percentages.

**Surface separation is not a WCAG ratio.** The steps measure 1.11:1,
1.09:1 and 1.10:1 against each other — far below 4.5:1, and that is fine.
4.5:1 is a text rule. Surfaces separate by a visible lightness step, and
the check is the eye: at arm's length, can you tell the card from the
page? If not, widen the step; do not add a border to compensate (#31:
space → second background → shadow → border, in that order, and in dark
the shadow step is skipped).

**How to check it:** screenshot the screen, convert to grayscale, and
squint (principle 2). Every elevation level must still read as a distinct
band. If two levels merge, the step is too small; if the top level glares,
it is too big.

**Sheets and modals.** Principle 3 allows at most one dark/hero surface
per screen and none in sheets or modals. In dark mode the sheet is
surface-3 — the lightest step — and it carries no hero color at all. A
dark hero inside a modal is two darks fighting; the modal wins by being
the lightest surface, not by being the darkest.

## D4. The accent in dark: a lighter shade, not the same one

**What looks wrong:** the light accent (500/600/700) reused as text on a
dark background. It is too dark to read, so the designer brightens it
on the fly — and the palette gains a 35th nearly-identical blue (#3).

**What to do:** the dark accent is a lighter shade of the same hue,
typically the 300–400 step of the scale defined in #3. It is used for
exactly the same single gesture as in light (#19): the action, or the
hero number — never both, never the card backgrounds.

| Accent use | Light | Dark |
|---|---|---|
| As text / hero number | 700 `#2E7D32` on bg, 4.87:1 | 300 `#81C784` on bg, 9.37:1 |
| As button fill | 700 `#2E7D32` + white text, 5.13:1 | 300 `#81C784` + dark ink text, 8.14:1 |
| As tinted background | 100 shade | 10–15% tint over bg (D5) |

Note the direction: in light, the accent text is a dark shade; in dark,
it is a light shade. The shade number flips; the hue does not.

**How to check it:** the dark accent as text must pass 4.5:1 on the
background and on surface-1 (here 9.37:1 and 8.45:1). If the 300 shade
fails, go lighter (200), never add a glow behind it (#30) to fake the
contrast.

## D5. Accent tints: 10–15% over the background

**What looks wrong:** a tinted background made by lightening the accent
in the abstract — a mint that belongs to no background and floats off the
ramp.

**What to do:** a tint is the accent mixed over the theme background at
10–15%. Formula: `tint = accent × t + background × (1 − t)`, `t` in
[0.10, 0.15]. Pick one `t` per product and use it everywhere; 12% is the
default. Tints are for selected rows, quiet badges, and tinted
backgrounds — never behind small text that isn't the role's own color.

Worked values (accent `#81C784` over background `#121110`):

| Tint | Hex | Accent text on it | Ink text on it | Use |
|---|---|---|---|---|
| 10% | `#1D231C` | 7.97:1 | 13.88:1 | selected row |
| 12% | `#1F271E` | 7.63:1 | 13.29:1 | selected row, badge tint |
| 15% | `#232C21` | 7.18:1 | 12.50:1 | tinted background |

**How to check it:** accent text on the tint must pass 4.5:1 (it does at
all three levels here). If it fails, the tint is too strong: lower `t`,
don't darken the text — the text color is the role, the tint is the
background.

## D6. Text on a brand fill: the rule inverts in dark

**What looks wrong:** white text carried from the light button onto the
dark button. In light, white on the 700 fill passes; in dark the fill is
a light shade, and white on it is invisible.

**What to do:** text on a brand fill is dark ink in dark mode (checklist
#21, applied to both themes). The table is the whole rule — measure both
directions, keep the passing one:

| Pair | Ratio | Verdict |
|---|---|---|
| White on green 700 `#2E7D32` (light fill) | 5.13:1 | Pass — the 700 shade earns white |
| White on green 600 `#43A047` (light fill) | 3.30:1 | Fail — one step lighter and white is gone |
| White on gold `#F5B301` (light fill) | 1.85:1 | Fail |
| Dark ink `#171310` on gold `#F5B301` | 9.97:1 | Pass — dark ink is the fix in light too |
| White on light-green fill `#81C784` (dark fill) | 2.01:1 | Fail — the dark-mode version of the same mistake |
| Dark ink `#10240F` on light-green fill `#81C784` | 8.14:1 | Pass — dark ink is the fix in dark |

The lesson is not "white fails" or "dark ink wins". It is that the
passing combination flips with the fill's lightness, and the only way to
know which side of the flip you are on is to measure the pair you
actually ship. A fill and its label are one token pair: define, review, and change
them together, never separately.

**Secondary text on a fill** (#22) is the same rule, stricter: gray text
on a colored fill washes out. Muted `#6B655B` on the green 700 fill
measures 1.13:1; even a same-hue light shade, `#C8E6C9`, measures
3.81:1 — it passes large text only. On a saturated fill, secondary text
is white (5.13:1 here) or the fill gets lighter. If neither is possible,
rotate the hue ≤ 20–30° toward a brighter one (#22) and re-measure.

## D7. Muted text: recompute every pair, never carry light values over

**What looks wrong:** the light muted gray reused in dark because "it is
the same token". It is the same role, not the same value — and in dark it
fails.

**What to do:** define the dark muted from the dark background upward
until it passes 4.5:1 on the background and on surface-1. Then stop:
muted text that passes by 8:1 is not muted; it is ink competing with ink
(#11: hierarchy by weight and color before size).

| Pair | Ratio | Verdict |
|---|---|---|
| Light muted `#6B655B` on light bg `#FAF9F6` | 5.48:1 | Pass in light |
| Light muted `#6B655B` on dark bg `#121110` | 3.27:1 | **Fail — the carry-over mistake** |
| Dark muted `#A8A198` on dark bg `#121110` | 7.38:1 | Pass in dark |
| Dark muted `#A8A198` on surface-1 `#1E1C19` | 6.65:1 | Pass in dark |

**Disabled text** is the one exception: it may sit below 4.5:1, because
it is meant to read as unavailable — but it must still read as text, not
disappear. Floor it at ~3:1, the non-text minimum. `#75706A` on the dark
background measures 3.85:1: visibly disabled, still legible. Anything
below 3:1 is not "disabled", it is missing.

**How to check it:** list every text/background pair in both themes and
measure all of them. A pair measured in one theme and assumed in the
other is an unverified claim (principle 6).

## D8. No colored glows; shadows barely exist in dark

**What looks wrong:** a card with a colored `box-shadow` glow, or a
shadow stack copied from the light theme. On a dark background a black
shadow is invisible and a colored glow is decoration doing the job color
was supposed to do (#30, #32, #55).

**What to do:** elevation is the surface ramp (D3). Delete the shadows
from dark tokens; if a shadow token must exist for the system, set it to
none in dark and let the surface step carry the height. Colored glows go
entirely — there is no dark-mode version of a glow. The single light
effect #30 allows ("one light effect at most, and only where there's
data") is even more restrained in dark: it must be data, it must be
small, and it must pass the grayscale test.

**How to check it:** `slop-scan.py` flags `glow` and `elevation-literal`
the same way in both themes. In dark, a shadow that changes nothing on
the render is dead code in the design: remove the token, not the render.

## D9. Images and illustrations in dark

**What looks wrong:** a bright photo at full brightness in a dark screen
(it glares — the one element that does not belong to the theme), or a
light-background illustration floating bare on a dark background.

**What to do:**

- **Photos:** dim 10–15% (`filter: brightness(0.85–0.9)`, or a black
  overlay at 10–15% on the same background). The photo keeps its colors;
  only its top end comes down so it stops being the brightest thing on
  the screen. Never invert a photo.
- **Illustrations and art with a light background:** they sit on a
  surface (surface-1 or a card), never bare on the page background. The
  surface is the frame (#37: fixed frame, centered crop).
- **Logos and marks:** keep the transparent-background version. A logo
  drawn for light that needs a white box behind it in dark is a logo that
  needs a dark variant — ask for one; a white box is a card that means
  nothing (#40).
- **Text over images (#36)** still needs its overlay in dark — a
  dark/light scrim, lowered image contrast, or a one-hue colorize. Dark
  mode does not fix text over a busy photo; it makes the busy parts
  brighter by contrast. Multistability (text flipping between figure and
  image) is a failure, not a style.
- **Charts (#39):** current period saturated, the rest in a tint of the
  same hue — and the tint is a D5 tint over the dark background, not the
  light tint reused. No glow on the bar to highlight (#39, D8).

**How to check it:** the squint test in dark (D10): the photo must read
as content, not as a light source. If the eye goes to the photo before
the hero number, dim it further.

## D10. The system surfaces wear the theme (#62)

**What looks wrong:** a perfect dark theme with light scrollbars, a white
text-selection flash, a black caret, and a purple switch.

**What to do:** set `color-scheme: dark` so native controls and
scrollbars follow the theme; `::selection`, `caret-color` and
`accent-color` from the palette; the focus ring in a role color (the
accent `#81C784` on the dark background measures 9.37:1 — it passes
the 3:1 non-text minimum with room to spare). On iOS/Android: the tint
of switches, text cursors and pickers. Leaving them default is the
giveaway that nobody looked at dark mode (#62). A focus ring that
is invisible in dark is a keyboard trap, not a cosmetic miss (#53).

**How to check it:** toggle the theme at runtime and tab through the
screen. Every focusable element must show its ring in dark; every native
control must be dark. Screenshot both themes side by side (principle 9).

## Worked example: one token set, light → dark

One warm-neutral product, green accent. Every ratio in this table was measured
from the hex values shown; nothing is carried over between themes.

| Token | Light | Dark | Notes |
|---|---|---|---|
| background | `#FAF9F6` | `#121110` | D1, never `#000000` |
| surface | `#FFFFFF` | `#1E1C19` (surface-1) | D3; light separation 1.05:1, dark 1.11:1 — lightness steps, not text ratios |
| ink (primary text) | `#1A1714` | `#F2EEE8` | 16.95:1 light, 16.32:1 dark |
| muted (secondary text) | `#6B655B` | `#A8A198` | 5.48:1 light; the light value fails in dark at 3.27:1 (D7) |
| accent (text / hero) | `#2E7D32` (700) | `#81C784` (300) | 4.87:1 light, 9.37:1 dark (D4) |
| accent (button fill) | `#2E7D32` + white text | `#81C784` + dark ink `#10240F` | 5.13:1 light, 8.14:1 dark (D6) |
| accent tint (selected row) | 100 shade | 12% tint `#1F271E` | accent text on it 7.63:1, ink 13.29:1 (D5) |
| danger (text) | `#B3261E` | `#EF9A9A` | dark danger 8.77:1 on bg; a light danger red is too dark to read in dark |
| disabled text | — | `#75706A` | 3.85:1; below 4.5:1 on purpose, above the 3:1 floor (D7) |
| focus ring | accent | accent `#81C784` | 9.37:1 on bg, passes 3:1 non-text (D10) |

Measured pairs, light theme:

| Pair | Ratio | Verdict |
|---|---|---|
| Ink `#1A1714` on background `#FAF9F6` | 16.95:1 | Pass |
| Muted `#6B655B` on background | 5.48:1 | Pass |
| Ink on surface `#FFFFFF` | 17.85:1 | Pass |
| Muted on surface | 5.77:1 | Pass |
| White on accent fill `#2E7D32` | 5.13:1 | Pass |
| Accent `#2E7D32` as text on background | 4.87:1 | Pass |

Measured pairs, dark theme:

| Pair | Ratio | Verdict |
|---|---|---|
| Ink `#F2EEE8` on background `#121110` | 16.32:1 | Pass |
| Ink on surface-1 `#1E1C19` | 14.71:1 | Pass |
| Ink on surface-2 `#262320` | 13.52:1 | Pass |
| Muted `#A8A198` on background | 7.38:1 | Pass |
| Muted on surface-1 | 6.65:1 | Pass |
| Accent `#81C784` as text on background | 9.37:1 | Pass |
| Accent on surface-1 | 8.45:1 | Pass |
| Dark ink `#10240F` on accent fill `#81C784` | 8.14:1 | Pass |
| Accent on 12% tint `#1F271E` | 7.63:1 | Pass |
| Danger `#EF9A9A` on background | 8.77:1 | Pass |
| Light muted `#6B655B` on dark background | 3.27:1 | **Fail — do not carry over** |
| White on accent fill `#81C784` | 2.01:1 | **Fail — use dark ink** |

## How to audit dark mode

Run this after every change to the dark tokens, and again before a
release. Dark mode is a second theme, not a toggle on the first one.

1. **Re-run contrast on every pair, in dark.** Every text/background,
   icon/background (3:1), and focus-ring/background pair, on every
   surface step the text can sit on. `scripts/contrast.py <text>
   <background>` for native colors; `scripts/web-audit.mjs` for the
   rendered page. A pair measured in light and assumed in dark is not
   measured.
2. **Squint test in dark.** Blur or squint at the dark render: the visible
   clumps must match the functional groups, and every elevation level
   must read as a distinct band (D3). Then repeat in grayscale — the
   hierarchy must survive without hue (principle 2).
3. **Largest text size, in dark.** Dark surfaces grow with the text;
   a surface-3 sheet that clips at the largest size is a bug dark mode
   did not cause and will not excuse (#71).
4. **Toggle at runtime.** Flip light ↔ dark on the real screen and watch
   for anything that jumps, flashes white, or keeps a light value: a
   hard-coded hex, an image without a dark treatment (D9), a native
   control still wearing the light theme (D10).
5. **Check the images.** Every photo dimmed (D9), every light-background
   illustration on a surface, every text-over-image overlay in place.
6. **Check the signature.** Principle 7's one gesture must degrade
   gracefully in dark: if the signature is a color, it needs its dark
   shade (D4); if it is a shape or a number, it needs its dark surface
   (D3). A signature that only works in light is a light-only feature —
   say so in the proposal, or fix it.

## Common failures

| What was done | What goes wrong | Fix |
|---|---|---|
| Inverted the light theme | Muted text fails (3.27:1); accent too dark to read | D7, D4: re-value, don't invert |
| Kept the shadows | Cards read as flat; borders and glows get added to compensate | D3, D8: lighter surfaces, no shadows |
| Kept white text on the button | 2.01:1 on the light fill — invisible label | D6: dark ink on the fill |
| Reused the light tints | Tints float off the ramp; selected rows look dirty | D5: mix over the dark background |
| Pure black background | Ramp has no floor; grays lose temperature; text halates | D1: floor at a very dark gray |
| Forgot `color-scheme` | Light scrollbars and white selection flash in a dark page | D10: system surfaces wear the theme |
| Photos at full brightness | The photo is the brightest thing on the screen | D9: dim 10–15% |

## Formula box

WCAG relative luminance for a hex color, per channel
`c = R/255` (and likewise G, B):

```
c_lin = c / 12.92              if c <= 0.04045
c_lin = ((c + 0.055) / 1.055)^2.4   otherwise
L = 0.2126 * R_lin + 0.7152 * G_lin + 0.0722 * B_lin
```

Contrast ratio of two colors with luminances `L1` (lighter) and `L2`
(darker):

```
ratio = (L1 + 0.05) / (L2 + 0.05)
```

Thresholds (principle 5): normal text 4.5:1, large text and icons 3:1.
Translucent text must be composited over its background before measuring
— a 60% white on dark is not white, it is the composite, and the composite
is what gets the ratio. Accent tint mix (D5): `tint = accent × t +
background × (1 − t)`.

## References

- `checklist.md` #3 (palette), #4 (temperature), #5 (elevation), #11
  (hierarchy), #19 (one accent), #20 (quiet badges), #21 (text on brand
  fill), #22 (no gray on color), #30 (decoration), #31–#32 (borders,
  shadows), #36 (text over images), #39 (charts), #53 (interactive
  states), #62 (system surfaces), #68 (one separator per surface)
- `SKILL.md` principles 2, 5, 7, 9
- `formulas.md` — the shared formula appendix (radius, knob travel,
  centering, grouping ratios)
