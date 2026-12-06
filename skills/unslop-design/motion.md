# Motion

Motion explains a change; it is not decoration. A screen must read correctly
with motion removed entirely. If the meaning disappears when the animation
is gone, the layout is wrong, not the animation. Motion is part of the
concept (principle 7): the surface mode caps it. Operate and Read get a
signature at most; Persuade gets one bold motion idea; Experience may build
a world from it. Everything in this file is a token (principle 1). Name durations
and curves once, never as literals in a view.

Rules already in `checklist.md` are cited as #63 / #67. Rules marked
`[PROPOSED]` are new here; they are not checklist rules yet and need a
number at integration time.

## 1. Duration scale

Duration scales with how much moves and how far it travels, not with how
important the change feels. Small thing, short time; large surface, longer
time. Enter slower than exit: arriving deserves more time than leaving.

| Duration | Use |
|---|---|
| 50 ms | Instant feedback: ripples, state layers, pressed states |
| 100 ms | Micro: icon state, checkbox, switch thumb, small fades |
| 150 ms | Small in-place changes: selection, chip state, inline reveal |
| 200 ms | **The default for state changes** — the ceiling in #63 |
| 300 ms | Standard transitions: cards, menus, tabs, expand/collapse, snackbars |
| 400 ms | Large surfaces entering: dialogs, bottom sheets, full-screen transitions |
| 500 ms+ | Only for large spatial transitions and shared-element morphs |

- **#63.** State changes take **≤ 200 ms**. A toggle, a checkbox, a
  pressed state, a selection: 100–200 ms, never more. Slower reads as lag,
  not as care.
- **#73.** Match the duration to the area traversed: 300–400 ms is M3's
  range for transitions that traverse a medium area of the screen, not
  for state changes — state changes stay ≤ 200 ms (#63). A 300 ms toggle
  is still a bug because it breaks #63, not because 300 ms belongs
  only to travel.
- **[PROPOSED] Never exceed 700 ms for a single animation.** Beyond that
  the user has already moved on; split the change or make it instant.
- **[PROPOSED] Enter slower than exit.** Pair every entrance with an exit
  about half its length (e.g. sheet enters at 400 ms, exits at 200 ms).
  Exits are interruptions; make them short.
- **[PROPOSED] Scale duration per platform.** Desktop/web baseline
  150–200 ms for standard transitions; mobile ~300 ms for the same move;
  wearables −30%. The same token set, different values per platform —
  never one hardcoded duration for all of them.

## 2. Easing: ease out, don't bounce

- **#67.** State changes decelerate: ease-out, or a curve whose y stays
  between 0 and 1. Overshoot, `bounce`, `elastic` and wobble read as a toy
  and delay the answer. The platform's own springs are fine; a custom
  bounce isn't.
- **#67.** Name the curve. Use one of the named tokens below, never an
  ad-hoc `cubic-bezier` in a view. If the token is missing, create it in
  the same change (principle 1).

| Token | cubic-bezier | Use |
|---|---|---|
| `ease-standard` | `0.2, 0, 0, 1` | Default for most transitions: begins and ends on screen |
| `ease-enter` (decelerate) | `0, 0, 0, 1` | Element entering the screen: arrives fast, settles gently |
| `ease-exit` (accelerate) | `0.3, 0, 1, 1` | Element leaving the screen |
| `ease-emphasized` | `0.2, 0, 0, 1` | Focal transitions: container transforms, hero moves |
| `ease-emphasized-enter` | `0.05, 0.7, 0.1, 1` | Emphasized element entering |
| `ease-emphasized-exit` | `0.3, 0, 0.8, 0.15` | Emphasized element exiting |

(Curves are the Material Design 3 easing tokens; `ease-emphasized` is the
spec's two-part curve, `0.2, 0, 0, 1` is its recommended single-bezier
approximation.)

- **#67.** `linear` is wrong for anything that moves position or size:
  real objects have mass, so they accelerate and decelerate. Linear is
  correct only for continuous or looping motion (spinners, progress) and
  for non-spatial changes (color, opacity).
- **[PROPOSED] One curve per direction.** An element that enters with
  `ease-enter` exits with `ease-exit`. A transition that uses the same
  curve both ways looks mechanical; direction is part of the meaning.
- **#74.** Prefer `linear` for opacity and color changes. An eased fade
  is not a bug on its own — Compose's own guidance animates opacity with
  `tween(300, FastOutSlowInEasing)` — but it is the exception, and it
  must use a named token, never an ad-hoc curve in a view (#67).

## 3. Springs: stiffness and damping

A spring has no fixed duration: it has **stiffness** (how fast it moves
toward the target — higher is faster) and **damping ratio** (how much it
oscillates before settling — 1 settles without overshoot, below 1
overshoots, above 1 is sluggish). Springs carry velocity, so reversing
mid-flight stays smooth. That is their whole argument over `tween`. Use a
spring when the motion must respond to input or be interrupted (toggles,
sheets, drags). Use `tween` when the timing is specified (a 300 ms spec,
a motion that must coordinate with a fixed-duration transition).

### 3a. Jetpack Compose — `spring(stiffness, dampingRatio)`

Constants from `androidx.compose.animation.core.Spring`:

| Constant | Value | |
|---|---|---|
| `StiffnessVeryLow` | 50 | Very slow settle |
| `StiffnessLow` | 200 | Slow, soft |
| `StiffnessMediumLow` | 400 | Default for enter/exit transitions |
| `StiffnessMedium` | 1500 | Default stiffness for `spring()` |
| `StiffnessHigh` | 10000 | Near-instant, for drag follow |

| Damping ratio | Value | Feel |
|---|---|---|
| `DampingRatioHighBouncy` | 0.2 | Very bouncy |
| `DampingRatioMediumBouncy` | 0.5 | Visible bounce |
| `DampingRatioLowBouncy` | 0.75 | Slight overshoot |
| `DampingRatioNoBouncy` | 1.0 | Settles without overshoot |

- **#67.** Functional UI uses **damping ratio ≥ 0.85** (effectively no
  overshoot). Below 1.0 the spring overshoots; the lower the ratio, the
  more it bounces. A bouncing toggle is #67's toy, not a personality.
- **[PROPOSED] Three example specs.** Pick these before inventing new ones:
  - Toggle / switch thumb: `spring(stiffness = StiffnessMedium, dampingRatio = 0.85f)` —
    fast, tactile, no visible overshoot.
  - Bottom sheet / modal enter: `spring(stiffness = StiffnessMediumLow, dampingRatio = DampingRatioNoBouncy)` —
    calm, settles once, matches the enter/exit default.
  - List entrance (single object only, see §5): `spring(stiffness = StiffnessLow, dampingRatio = DampingRatioNoBouncy)` —
    soft arrival; never bouncy on a list.
- **#75.** Springs ignore `durationMillis`. If the design specifies
  a duration, use `tween(durationMillis, easing)`, not a spring. Do not
  wrap a spring in a duration and hope.

### 3b. iOS / SwiftUI — `spring(response, dampingFraction)`

Response is how long the spring takes (seconds); damping fraction is how
much it overshoots (1 settles without overshoot, lower is bouncier).

| Spring | Response | Damping fraction | Use |
|---|---|---|---|
| `.spring` (explicit params) | 0.55 | 0.825 | Default; general smooth motion |
| `.smooth` (iOS 17+) | 0.5 | 1.0 | No overshoot; the safe default |
| `.snappy` (iOS 17+) | 0.5 | 0.85 | Quick, almost no overshoot |
| `.bouncy` (iOS 17+) | 0.5 | 0.7 | Visible overshoot; celebrations only |
| `.interactiveSpring` | 0.15 | 0.86 | Follows a finger; drags and gestures |

- **#67.** Same rule as Compose: functional motion stays at damping
  fraction ≥ 0.85. `.bouncy` (0.7) is the signature gesture's budget,
  not a default.
- **[PROPOSED] Three example specs.** Toggle: `.snappy` (0.5 / 0.85).
  Sheet: `.smooth` (0.5 / 1.0). List entrance: `.spring(response: 0.4,
  dampingFraction: 1.0)`.

### 3c. Web (CSS) — no true springs

CSS has no spring primitive. Approximate with the easing tokens in §2:
`ease-emphasized` for the default, `ease-enter` / `ease-exit` for
direction. Do not fake a spring with an overshooting `cubic-bezier`
(y > 1) — that is #67's custom bounce by another name. If the product
needs real spring physics on the web, use the platform's animation
library (e.g. Framer Motion `spring`, which takes stiffness/damping like
Compose) and name the spec as a token, as in §3a and §3b.

## 4. What to animate

- **#63.** Animate `transform` and `opacity`, listing the properties —
  never `transition: all`, which animates layout and color you didn't
  mean. `transition: transform 200ms ease-standard, opacity 200ms linear`
  is a transition; `transition: all 200ms` is a bug waiting for a new
  property to be added.
- **#63.** Never animate layout: `width`, `height`, `top`, `left`,
  `margin`, `padding`. Layout animation forces reflow every frame and
  janks on low-end devices. Move with `transform: translate/scale`
  instead; size with `transform: scale` and let the layout snap at the
  end, or use a dedicated layout animation (FLIP) that measures first.
- **#76.** Only `transform` and `opacity` are cheap; color is not free.
  Animating `color` triggers style recalculation and repaint (MDN), so a
  color change is a state change (≤ 200 ms, #63), never the motion
  itself — movement comes from `transform`/`opacity` only.
- **#77.** Prefer animation values out of composition. In Compose, read
  animated values in a modifier lambda where possible, otherwise in
  `Modifier.graphicsLayer` (draw phase), so frames don't recompose. On
  the web, prefer `transform`/`opacity`, the compositor properties —
  anything else costs style recalculation and repaint.

## 5. Stagger

Stagger is a grouping cue (Gestalt common fate): things that start
together read as one thing; things that start apart read as separate
events. That is exactly why it is dangerous.

- **[PROPOSED] Stagger only single-object entrances.** A hero, a card
  appearing alone, a sheet's contents arriving as one object: stagger is
  fine. The delay says "this is one thing arriving", not "these are
  separate things".
- **[PROPOSED] Never stagger content the user must compare.** Lists,
  tables, option rows, search results, prices: staggering them groups
  early items together and makes late items a separate event, so the user
  reads a sequence that isn't there. One fade for the whole list, or
  nothing.
- **[PROPOSED] Never stagger to imply order.** If the items have no real
  order (a grid of settings, a row of actions), stagger invents one.
  Order is information; don't fabricate it (principle 6).
- **#78.** Cap the stagger budget at 20 ms between starts. Begin each
  item's staggered entrance no more than 20 ms after the previous one
  (Material choreography). No per-item range, no total cap — the 20–50 ms
  range and the 150 ms cap were invented and are dropped.
- **[PROPOSED] Stagger is the first thing reduced motion removes.** See
  §6: under reduced motion, staggered entrances become one simultaneous
  fade (or instant), never a slowed-down cascade.

## 6. Reduced motion

Reduced motion is a setting the user chose, not a preference to debate.
Honor it on every platform. Reach the final state, with
or without the animation. The rule from #63: a still alternative under
`prefers-reduced-motion` (Reduce Motion on iOS/Android).

### 6a. Detect it per platform

| Platform | Check |
|---|---|
| Web (CSS) | `@media (prefers-reduced-motion: reduce)` |
| Web (JS) | `matchMedia('(prefers-reduced-motion: reduce)').matches` (subscribe to changes) |
| iOS (SwiftUI) | `@Environment(\.accessibilityReduceMotion)` |
| iOS (UIKit) | `UIAccessibility.isReduceMotionEnabled` (+ `reduceMotionStatusDidChangeNotification`) |
| Android | `ValueAnimator.areAnimatorsEnabled()` — false when the user removed animations; equivalently `Settings.Global.ANIMATOR_DURATION_SCALE == 0` |
| Jetpack Compose | `LocalAccessibilityManager` — pick `snap()` instead of `spring()` when reduced |

### 6b. Substitute, don't delete

Sort every animation into three tiers and replace, not remove:

| Tier | Full motion | Reduced-motion equivalent |
|---|---|---|
| 1 — Remove | Parallax, large slides, zooms, 3D rotation, marquees, smooth-scroll hijacking | Static layout at final positions; no movement at all |
| 2 — Soften | Slide/rise-in reveal, scale transitions, staggered entrances | Short opacity fade ≤ 150 ms, or instant; stagger becomes one simultaneous fade |
| 3 — Keep | Opacity fades, color changes, focus-ring transitions, loading indicators, motion essential to meaning | Keep as-is (shorten if over 200 ms) |

- **#63.** `animation: none !important` on everything is not a solution:
  it breaks components that wait for `animationend`/`transitionend` and
  removes useful feedback (a spinner that says "working"). Use
  `0.01ms` durations instead of `0s` so end states still fire, and layer
  intentional per-component overrides on top of the global net.
- **#79.** Gate motion on `no-preference`, not only by turning it off for
  `reduce`. Author motion inside `@media (prefers-reduced-motion:
  no-preference)`. Browsers that don't understand the query then behave
  like opted-out users, and the safe static default is what ships.
- **[PROPOSED] Replace motion cues with static cues.** Motion carries
  grouping information (Gestalt common fate: what moves together is one
  thing). When you remove motion, that information must come from
  somewhere else: a shared region, a position, a redundant color or a
  label. A sheet that slides in from the bottom says "I belong to this
  screen"; with motion off, the scrim and the sheet's position must say
  the same thing, or the user loses the relationship.
- **[PROPOSED] Never teleport.** An instant state change with no
  transition can be more disorienting than a short fade: elements appear
  in a new place with no trace of how they got there. Under reduced
  motion, prefer a ≤ 150 ms cross-fade over a hard cut whenever the
  element moves.
- **#80.** No more than 3 flashes per second — unless below the flash
  thresholds (WCAG 2.3.1). To exceed 3 flashes per second, the flash must stay below the
  general flash and red flash thresholds (small area, dim flash). This
  applies with reduced motion or without it.

## 7. Motion tokens (proposed)

Name these once per project (principle 1). Values are the defaults from
§1–§2; a project overrides them as tokens, never per view.

| Token | Value | Use |
|---|---|---|
| `motion-dur-micro` | 100 ms | Press, icon state, checkbox |
| `motion-dur-state` | 200 ms | Every state change (#63 ceiling) |
| `motion-dur-standard` | 300 ms | Cards, menus, tabs, expand |
| `motion-dur-spatial` | 400 ms | Sheets, dialogs, screen transitions |
| `motion-ease-standard` | `cubic-bezier(0.2, 0, 0, 1)` | Default |
| `motion-ease-enter` | `cubic-bezier(0, 0, 0, 1)` | Entering |
| `motion-ease-exit` | `cubic-bezier(0.3, 0, 1, 1)` | Exiting |
| `motion-spring-toggle` | §3a / §3b toggle spec | Toggle, switch, press release |
| `motion-spring-sheet` | §3a / §3b sheet spec | Sheet, modal, drawer |

On a project that uses springs as its default (Compose, SwiftUI), the
duration tokens still exist for the cases that need a fixed time
(coordination with a system transition, a timed sequence) — springs and
durations are two tools, not two religions.

## 8. How to check

- Scanner: `#63` flags `transition-all` and animations with no
  reduced-motion alternative; `#67` flags overshooting `cubic-bezier`,
  `animate-bounce` and bounce keyframes.
- Render: run the one-second and squint passes (`process.md` §2) with
  motion on, then again with reduced motion on. Both must show the same
  hierarchy; if the reduced-motion render loses a grouping, a static cue
  is missing (§6b).
- Run every flow once with the OS reduced-motion setting on. Confirm
  no view animates its position or scale, and every state still reaches
  its end state.
- Report line (add to the quick-mode report): `Motion — durations
  named (tokens) / reduced-motion path checked (yes/no) / stagger used
  (where, why)`.

## Sources

- Material Design 3 motion: easing tokens (`standard 0.2, 0, 0, 1`;
  `standard-accelerate 0.3, 0, 1, 1`; `standard-decelerate 0, 0, 0, 1`;
  `emphasized 0.2, 0, 0, 1` single-bezier approximation;
  `emphasized-decelerate 0.05, 0.7, 0.1, 1`;
  `emphasized-accelerate 0.3, 0, 0.8, 0.15`) and duration tokens
  (short 50/100/150/200; medium 250/300/350/400; long 450/500/550/600;
  extra-long 700/800/900/1000). Pairings: state layer 100 ms +
  standard; switch 200 ms + emphasized; card expand 300 ms +
  emphasized; dialog enter 400 ms + emphasized-decelerate, exit
  200 ms + emphasized-accelerate.
- `androidx.compose.animation.core.Spring` constants (API reference):
  stiffness VeryLow 50, Low 200, MediumLow 400, Medium 1500 (default),
  High 10000; damping HighBouncy 0.2, MediumBouncy 0.5, LowBouncy 0.75,
  NoBouncy 1.0.
- SwiftUI `spring(response:dampingFraction:blendDuration:)` defaults
  0.55 / 0.825 / 0; `interactiveSpring` 0.15 / 0.86 / 0.25; iOS 17+
  named springs `.smooth` (0.5 / 1.0), `.snappy` (0.5 / 0.85),
  `.bouncy` (0.5 / 0.7).
- Reduced motion: `prefers-reduced-motion` (Media Queries 5);
  `UIAccessibility.isReduceMotionEnabled`;
  `ValueAnimator.areAnimatorsEnabled()`; WCAG 2.3.1 (≤ 3 flashes/second)
  and 2.3.3 (interaction-triggered motion can be disabled unless
  essential).
- Gestalt common fate (local-gestalt-ui skill): what moves or changes
  together is one thing; motion cues dominate static ones while present,
  so compensate for removed motion with static cues.
