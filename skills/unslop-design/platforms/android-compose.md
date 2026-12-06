# Android — Jetpack Compose

Compose only. No XML layouts, no Views in new code. This file replaces
and expands the Jetpack Compose section of the original `platforms.md`
(unslop-design v1.14.2). The Compose notes there are now the full guide
here. The other sections of that file (SwiftUI, web, widgets) are
covered by their own files or remain in the original. It translates the
universal rules (`checklist.md`, `formulas.md`, `motion.md`,
`dark-mode.md`) into Compose and adds only what is specific to
Android. Where this file and
the checklist disagree, the checklist wins. Where a project decision is
written down, the project wins (SKILL.md, "If the project already has its
own design skill") — except contrast and invented claims, which no
project decision can settle.

The scanner enforces most of this file. `scripts/slop-scan.py` on Kotlin
sources flags `native-literal` (#1), `elevation-literal` (#5),
`raw-color` (#3), `stock-kit` (#6), `translucent-text` (#22) and the
text rules. Run it before judging by eye.

## 1. Tokens live in `ui/theme`, never in views

Principle 1: every change ships as a token or a component, never as a
literal in the view. In Compose the tokens live in `ui/theme` — colors by
role, spacing, shapes, elevation, `TextStyle` with `lineHeight` and
`letterSpacing`.

```kotlin
// ui/theme/Spacing.kt — the spacing scale, F8: 4/8/12/16/24/32/48/64
object Spacing {
    val xs = 4.dp
    val sm = 8.dp
    val md = 12.dp
    val lg = 16.dp
    val xl = 24.dp
    val xxl = 32.dp
    val xxxl = 48.dp
    val huge = 64.dp
}

// ui/theme/Elevation.kt — named elevation, #5: one token per z-level
object AppElevation {
    val card = 1.dp
    val menu = 3.dp
    val sheet = 6.dp
}
```

The rule the scanner enforces: **a literal in a view is a violation,
even when it is on the scale.** `native-literal` flags every non-zero
`.dp` / `.sp` literal used directly in a view. A value definition
(`val md = 16.dp`) is exempt — it *is* the token. So define the literal exactly once, in the token file, and reference
it from the view:

```kotlin
// Wrong: 16.dp is on the scale, but it is a literal in the view
Column(Modifier.padding(16.dp)) { ... }

// Right: the token
Column(Modifier.padding(Spacing.lg)) { ... }
```

The same for elevation: `elevation = 4.dp` in a view is flagged
(`elevation-literal`); use the token through the component default:

```kotlin
Card(
    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    elevation = CardDefaults.cardElevation(defaultElevation = AppElevation.card),
)
```

Colors come from `MaterialTheme.colorScheme` or a role object — never a
hard-coded hex in a view (`raw-color`, #3). If a color token is missing,
create it in the same change (principle 1).

## 2. The type scale is in `sp`, never `dp`

Checklist #2: a hand-picked type scale (12/14/16/18/20/24/30/36/48) and
two weights (regular 400–500, emphasis 600–700), nothing below 400 in
UI. In Compose the scale is in `sp`, so it follows the reader's font
size (Android font scale). A scale in `dp` ignores it.

```kotlin
// ui/theme/Type.kt — TextStyle with lineHeight and letterSpacing
object AppType {
    val body = TextStyle(
        fontSize = 16.sp, lineHeight = 24.sp, // #27: 14–16 sp body × 1.5
        fontWeight = FontWeight.Normal,
    )
    val title = TextStyle(
        fontSize = 30.sp, lineHeight = 36.sp, // #27: large × ~1.2
        fontWeight = FontWeight.SemiBold,
    )
    val caption = TextStyle(
        fontSize = 12.sp, lineHeight = 18.sp,
        fontWeight = FontWeight.Medium,
    )
}
```

Rules:

- **Type in `sp`, spacing in `dp`.** Mixing them up is the bug: text
  that doesn't grow with the font scale, or spacing that grows with it.
- **Line height inverse to size** (#27): small text 1.5–2×, large
  headlines ~1.2×. Set `lineHeight` on the token, never per view.
- **Two weights only** (#2). To de-emphasize, use color or size, never a
  weight below 400: thin text at small sizes is the first thing to fail
  in sunlight or for low vision.
- **Sentence case everywhere** (#25); buttons name verb + object.
- **Real typographic characters** (#61): "…" not "...", curly quotes in
  copy, non-breaking space between a number and its unit
  ("10\u00A0MB", "3\u00A0km").

**How to check it:** set the device font size to Largest (1.3×) and
look at every screen. Text must grow; nothing may clip; no container
with a fixed height may cut a line. A fixed-height text container is
the bug. Let the text decide the height, or the largest size will
clip it (checklist, "Also": sheets sized to content, largest text
without clipping).

## 3. Modifier order: background before padding, on purpose

Modifiers apply outside-in, in the order written. The background covers
whatever is outside it in the chain. The order decides what the
background paints.

```kotlin
// Background FIRST, then padding: the color fills the whole card,
// the content sits inset by the padding. This is the card.
Box(
    Modifier
        .background(colorScheme.surface, RoundedCornerShape(16.dp))
        .padding(Spacing.lg)
) { /* content */ }

// Padding FIRST, then background: the color hugs only the content.
// Almost never what a surface wants — use it only when the color
// must not extend into the padding.
Box(
    Modifier
        .padding(Spacing.lg)
        .background(colorScheme.surface, RoundedCornerShape(16.dp))
) { /* content */ }
```

The rule: **decide which area the background covers, then order the
chain to match.** The default for a surface is background first, then
padding. If a card's color stops short of its edge, the chain is
backwards, not the color.

Two more chain rules:

- **Concentric radii** (F1, #9): a button inside a card takes
  `R_inner = R_outer − padding`. Card radius 24, padding 16 → inner
  radius 8. If the inner radius is kept equal to the outer, the corner
  looks pinched on the straights and loose on the diagonal.
- **Never nest a `horizontalScroll` inside another horizontal scroll**
  — it crashes. One horizontal scroll per screen, and
  a `LazyColumn` header inserted later shifts scroll indices: add the
  offset.

## 4. The growing bar: send button, centered, then bottom-aligned

The one pattern this file spells out in full, because every chat,
search, and comment bar gets it wrong. The bar grows with the text; the
button stays put. Geometry is F3: `offset = (H − D) / 2`.

```kotlin
Row(verticalAlignment = Alignment.CenterVertically) {
    BasicTextField(
        value = text,
        onValueChange = { text = it },
        modifier = Modifier.weight(1f),
        // decorationBox for the hint; single line until it grows
    )
    Box(
        modifier = Modifier
            .sizeIn(minWidth = 48.dp, minHeight = 48.dp) // F7: hit area
            .background(colorScheme.primary, CircleShape)
            .size(40.dp),                                // visual: 40 dp
        contentAlignment = Alignment.Center,
    ) {
        Icon(Icons.Default.ArrowUpward, contentDescription = "Send")
    }
}
```

Why each line:

- **`Row(verticalAlignment = Alignment.CenterVertically)`** — the
  button centers in the bar. Bar 56, button 40: offset
  `(56 − 40) / 2 = 8` on top and bottom (F3). Make the side gap the
  same 8 and the button reads as nested in the capsule, the same
  "equal at every point" idea as F1.
- **The bar grows: switch to `Alignment.Bottom`.** A centered button in
  a grown multi-line field drifts to the middle of the box. Bottom-align
  it so it stays next to the last line of text, where the action
  belongs (F3, "Growing containers").
- **`BasicTextField` + `Modifier.weight(1f)`** — the field takes the
  remaining width; the button keeps its size. Without `weight`, the
  field sizes to its content, and the button gets pushed around.
- **`CircleShape` for the send button** — the circle is the button's
  shape; the hit area is a separate, larger square (§6).
- **Visual 40 dp, hit area 48 dp** — pad 4 dp on each side:
  `(48 − 40) / 2 = 4` (F7). Never shrink the hit area to fit a dense
  bar; shrink the visual and keep the hit area.

## 5. Numbers: baseline, tabular digits, one TalkBack sentence

Number + unit in a `Row` with `Modifier.alignByBaseline()` on each text;
tabular digits with `fontFeatureSettings = "tnum"`.
Parts of a number follow #15: a shrunk part (decimals, last digit,
unit) only when it applies, never the separator, relative size so it
scales with the rest, **aligned on the baseline, not centered**.

```kotlin
Row {
    Text(
        "123",
        modifier = Modifier.alignByBaseline(),
        style = hero.copy(fontFeatureSettings = "tnum"),
    )
    Text(
        "min",
        modifier = Modifier.alignByBaseline(),
        style = unit, // smaller, same baseline
    )
}
```

- **Tabular digits** (`"tnum"`) wherever numbers change or line up
  (#61): prices, timers, tables. Proportional figures in a changing
  number make the layout jitter every tick.
- **The screen reader reads the whole number** (#15). Give the row one
  `contentDescription` with the complete value ("123 minutes earned"),
  so TalkBack reads one sentence instead of two fragments (checklist,
  "Also": TalkBack reads one sentence).
- **Numbers that exist only** (#16): no ETA without data, no "vs. last
  month" without two periods, a delta only if it shows in the last
  printed digit. A delta names its baseline (#52): "+12% vs September".

## 6. Touch targets: 48 dp, and the hit area is what counts

F7: the minimum hit area on Android is **48 × 48 dp**. The *visual* may
be smaller; the *hit area* is what counts. A 24 dp icon needs a 48 dp
hit area — pad 12 dp on each side: `12 + 24 + 12 = 48`.

```kotlin
// Visual 24 dp, hit area 48 dp
IconButton(
    onClick = { /* ... */ },
    modifier = Modifier.size(48.dp), // IconButton already ships at 48 dp
) {
    Icon(Icons.Default.Search, contentDescription = "Search", modifier = Modifier.size(24.dp))
}

// Custom control: enforce the hit area, never trust the visual size
Box(
    modifier = Modifier
        .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
        .clickable { /* ... */ },
    contentAlignment = Alignment.Center,
) { /* 24 dp visual */ }
```

- **Do not shrink the target to fit a dense layout** — shrink the
  visual and keep the hit area, or drop the control (F7).
- **Target size cannot be allowed away** (SKILL.md): no `--allow`
  covers it, and no project decision overrules it. Contrast and target
  size are not taste.
- **Action pyramid** (#41): one primary per screen — an ink capsule
  that names its destination — secondary gray or outline, tertiary a
  link. Height ≥ 48 dp.

## 7. Material3: set the scheme from the product

Checklist #6: a component kit left at its defaults is an inherited
personality. Material's baseline purple (`#6750A4`) is the giveaway —
`slop-scan.py` flags it (`stock-kit`). Set radius, gray temperature, and
accent from the product (#3–#5).

```kotlin
// ui/theme/Theme.kt — both schemes, defined from the product palette
private val LightColors = lightColorScheme(
    primary = Green700, onPrimary = Color.White,
    primaryContainer = Green100, onPrimaryContainer = Green900,
    surface = White, onSurface = Ink,
    surfaceVariant = WarmGray100, onSurfaceVariant = Muted,
    // ... every role, in both themes
)
private val DarkColors = darkColorScheme(
    primary = Green300, onPrimary = DarkInk,
    // ... see §9 for the dark mapping
)
```

Rules:

- **One accent** (#19): the brand color fills one gesture or the hero
  number, not card backgrounds, icons, and titles all at once.
- **Neutral global tint** (#23): toolbar buttons, links and checkmarks
  in the text color; the accent only on stateful controls (switch,
  slider, progress).
- **Radii: three max** (#5); capsule only for buttons and chips; don't
  mix square and rounded corners. Define them in `Shapes`, not per view.
- **Elevation: named tokens** (§1), never a literal in a view.
- **Quiet badges** (#20): dark text of the role on a light shade of the
  same role. Strong fill is reserved for "best" / "now". Counts are
  text, not pills (#50): "Inbox 12" is a right-aligned tabular number
  in the muted tone.
- **One icon style** (#33): one set (Material Symbols) with a uniform
  stroke and one size per context; **no emoji as icons**; none that
  repeats the text beside it. An icon drawn at 16–24 dp is not scaled
  to 64.

## 8. Platform behaviors: don't fight them

Principle 7: everything else is native — don't fight the tab bar,
switches or system sheets. The platform's behavior is the default; a
custom one needs a reason in the concept, and it still has to pass
contrast and target size.

### Switch

Use the Material3 `Switch`. Theme it through the color scheme (and
`SwitchDefaults.colors` when a role needs overriding); do not resize
it. Its tint comes from the palette (#62): the system surfaces wear
the theme, and a purple switch in a green app is the giveaway that
nobody looked.

If the product needs a custom switch, its geometry is F2, exactly:
`D = H − 2g`, `T = W − H`, check `g + D + T + g = W`. Track 40 × 22,
gap 2 → knob 18, travel 18. The gap is 2 on all four sides at both
ends, or the knob is off-center — pure geometry, no eyeballing.

### Sheet

- **Sized to content, not fixed heights** (checklist, "Also"): a fixed
  height clips text at the largest font size. Measure with
  `onSizeChanged` **before** the outer padding, not after.
  Measuring with the padding inside shrinks the
  sheet in a loop.
- **Opaque background** over maps or glass; a visible close ("Done" /
  ✕), never gesture-only. Principle 3: no dark/hero surface in a sheet
  or modal — the sheet is the lightest surface, not the darkest
  (`dark-mode.md`, D3).
- **A modal is the last resort** (#70): expand in place, a sheet, or a
  page first. Never a confirm dialog for something reversible: do it
  and offer Undo. A modal has one task, a visible close, and closes on
  back.
- Don't add your own back handling to dismiss a sheet the system
  already dismisses — see the "Back gesture" section.

### Back gesture

The predictive back gesture belongs to the system. Use `BackHandler`
only for real transient state the gesture should unwind first —
unsaved input, an open menu — never to trap the user on a screen, and
never to re-implement navigation the system already does. A back
handler that fires on every screen is a navigation bug, not a feature.

### Edge-to-edge

Draw under the system bars; don't draw your own.

- Call `enableEdgeToEdge()` in the Activity. Content scrolls under the
  status and navigation bars; bars and chrome take their insets
  instead of the content taking fake padding.
- `Modifier.statusBarsPadding()` on the top bar,
  `Modifier.navigationBarsPadding()` on the bottom bar,
  `Modifier.imePadding()` on an input bar, so the keyboard never covers
  the field. `WindowInsets.systemBars` is the source; a hard-coded
  "status bar height" is a literal the next device breaks.
- The navigation bar is translucent: the content behind it must still
  read. If it doesn't, the bottom bar needs its inset, not a solid
  background painted over the content.
- **How to check it:** open every screen with the keyboard up, at the
  largest font size, in dark mode. Nothing the user must read or tap
  may sit under a system bar or the keyboard.

### Navigation

Use the Material3 `NavigationBar` / `NavigationRail`. Don't restyle
the tab bar into a custom shape unless the concept demands it (#46,
principle 7) — and a restyled tab bar still has to pass the 48 dp
target and the contrast rules.

The exception is #59: when the content is a canvas (map, camera,
timeline, document), the chrome floats — a floating menu (a short
vertical list of icon + label over the canvas), a search at the top,
a sheet for the selected item — instead of a permanent tab bar eating
the bottom edge. Every destination must still be reachable in two taps
and by TalkBack. `slop-scan.py` flags a map or camera with a permanent
tab bar in the same screen (`canvas-tabbar`).

## 9. Dark mode: the ColorScheme mapping

Dark mode is a second theme, not a toggle on the first one. The full
system is `dark-mode.md` (D1–D10); this section is only the Compose
mapping. Every pair in this table is re-measured in dark. A pair
measured in light and assumed in dark is not measured (principle 5).

| Dark-mode rule | Compose mapping |
|---|---|
| D1 — one palette, two values; never pure black | Define `darkColorScheme` from the same palette: same hues, new lightness. Background floor is a very dark gray, never `#000000`. |
| D3 — elevation is lighter surface, not shadow | Map the ramp to the Material3 tonal surfaces: `surfaceContainerLowest` → `surfaceContainerLow` → `surface` → `surfaceContainer` → `surfaceContainerHigh` → `surfaceContainerHighest`. No shadows in dark (D8). |
| D4 — accent is a lighter shade | Dark `primary` is the 300–400 shade of the same hue (light uses 700). Same single gesture as in light (#19). |
| D5 — tints 10–15% over the background | Selected rows and quiet badges use a tint mixed over the dark background, never the light tint reused. |
| D6 — text on a brand fill is dark ink | Dark `onPrimary` is dark ink on the light fill. White on the light fill measures ~2:1 — invisible. |
| D7 — muted text recomputed | Dark `onSurfaceVariant` is defined from the dark background until it passes 4.5:1 on the background and on surface-1. The light muted value fails in dark (3.27:1 in the worked example). |
| D9 — images dimmed 10–15% | Photos get a black scrim at 10–15% alpha, or `graphicsLayer { alpha = 0.85f }`. Light-background illustrations sit on a surface, never bare on the page. |
| D10 — system surfaces wear the theme | Switch, text cursor and picker tints come from the color scheme (`#62`). A purple switch in a green app is the giveaway. |

**How to check it:** flip light ↔ dark at runtime and watch for
anything that jumps, flashes white, or keeps a light value — a
hard-coded hex, an image without a dark treatment, a native control
still wearing the light theme (`dark-mode.md`, "How to audit dark
mode"). Tab through the screen in dark: every focusable element must
show its ring, and the ring color must pass 3:1 on the dark background.

## 10. Motion in Compose

The rules live in `motion.md`; this section is only the Compose
mechanics. Durations and curves are tokens (principle 1), never
literals in a view.

- **Springs** (`motion.md` §3a): toggle thumb
  `spring(stiffness = StiffnessMedium, dampingRatio = 0.85f)`; sheet
  enter `spring(stiffness = StiffnessMediumLow,
  dampingRatio = DampingRatioNoBouncy)`; list entrance (single object
  only) `spring(stiffness = StiffnessLow,
  dampingRatio = DampingRatioNoBouncy)`. Functional UI stays at damping
  ratio ≥ 0.85 — a bouncing toggle is #67's toy, not a personality.
- **State changes ≤ 200 ms** (#63). 300 ms and up is for travel, not
  for state (`motion.md` §1).
- **Read animated values in layout/draw, not in composition**
  (`motion.md` §4): `Modifier.graphicsLayer` and `offset` in the draw
  phase, or every frame recomposes.
- **Reduced motion** (`motion.md` §6): when the OS reduced-motion
  setting is on, pick `snap()` instead of `spring()`. The final state
  must always be reached, with or without the animation — and a
  staggered entrance becomes one simultaneous fade, never a slowed-down
  cascade.

## 11. Language, data, and states

Checklist #71: built for every language and every size of data.

- **Leave 30–40% room for longer translations** and test the longest
  one. Long names wrap or truncate in the middle, never overflow.
- **Plurals, dates, numbers and currency come from the platform's
  formatters** — `pluralStringResource`, `stringResource` from
  resources, `java.time` / `NumberFormat` — never `"item(s)"` or a
  hand-built date. `slop-scan.py` flags `plural-hack`.
- **Generate strings from the source of truth** if there is one, not by hand. A string in code that also exists in
  resources is a string that will drift.
- **Draw every state**: empty, loading, error, no permission, free vs.
  paid. Empty states are a first impression, not centered gray text:
  what this is + one clear action — and **without the tabs and
  filters** that do nothing until there's content. Two different
  empties: "no data" (silhouette, no number) and "data but zero /
  negative" (compact line).
- **Draw the list with 0, 1 and 2,000 rows.** A list that works at 1,000
  rows and breaks at 0 was never designed; it was filled in.
- **An error names what failed and offers Retry.** "Something went
  wrong" is not an error message.

## 12. How to check

- **Scan the Kotlin sources.**
  `python3 scripts/slop-scan.py <kotlin paths>` — flags
  `native-literal` (#1), `elevation-literal` (#5), `raw-color` (#3),
  `stock-kit` (#6), `translucent-text` (#22), `emoji` (#33),
  `tracked-caps` (#45), `canvas-tabbar` (#59) and the text rules. Fix a hit
  by changing the value, never by hiding it from the scanner.
- **Measure contrast natively.**
  `python3 scripts/contrast.py <text> <background>` takes Compose
  `0xFF…` colors (translucent text composited first) and reports the
  WCAG ratio against 4.5:1 / 3:1. Every pair, in light and in dark.
- **Render passes** (`process.md` §2) on a real device or a device-size
  mock (`web-audit.mjs --device iphone,iphone-se,pixel` for HTML
  mocks): one second, squint, cover the logo, left edges, gray,
  ten-app lineup — in light and dark, at the largest font size, with
  real data (long names, empty, 2,000 items).
- **Interaction pass:** TalkBack through every flow (one sentence per
  row, §5); every target tapped at 48 dp (§6); keyboard open on every
  input screen (§8); back gesture through every flow (§8); theme
  toggled at runtime (§9).
- **Report line** (add to the quick-mode report): `Compose — literals
  in views (0) / font scale 1.3× checked (yes/no) / TalkBack pass
  (yes/no) / edge-to-edge + IME checked (yes/no) / dark pairs measured
  (count)`.

## References

- `checklist.md` #1–#2 (scales), #5–#7 (elevation, personality,
  platform), #9 (concentric radii), #11, #15–#17 (hero, numbers),
  #19–#24 (color), #25–#29 (typography), #30–#34 (decoration), #40–#41
  (layout, action pyramid), #43, #45–#47 (chrome, signature), #50–#53
  (web and dashboards, interactive states), #59 (canvas), #61–#63
  (typography, system surfaces, motion), #67 (easing), #70–#72 (modal,
  language, choices)
- Original `platforms.md` (v1.14.2, source skill) — Jetpack Compose
  notes (tokens in `ui/theme`, `onSizeChanged` sheets, no nested
  horizontal scroll, `LazyColumn` header offset, baseline + `tnum`,
  strings from the source of truth). This file replaces and expands
  that section; in the new repo the platform guides live under
  `platforms/`.
- `formulas.md` — F1 (concentric radii), F2 (switch knob), F3
  (centering, growing containers), F7 (48 dp touch target), F8–F9
  (spacing and type scales)
- `motion.md` — §3a (Compose spring constants and example specs), §4
  (read animated values in draw), §6 (reduced motion)
- `dark-mode.md` — D1–D10 (the token system this file maps to
  `ColorScheme`)
- `process.md` — §2 (the passes), §4 (the six axes)
- Material Design 3: `lightColorScheme` / `darkColorScheme`,
  `ColorScheme` roles, `NavigationBar` / `NavigationRail`,
  `ModalBottomSheet`, `CardDefaults.cardElevation`, `SwitchDefaults`,
  `IconButton` (48 dp), `Shapes`, `TextStyle` (`lineHeight`,
  `letterSpacing`, `fontFeatureSettings`)
- Android: `enableEdgeToEdge()`, `WindowInsets.systemBars`,
  `statusBarsPadding()` / `navigationBarsPadding()` / `imePadding()`,
  font scale up to 1.3×, `pluralStringResource` / `stringResource`
