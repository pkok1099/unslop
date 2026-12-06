# Spec card

The reviewer fills one card per screen. Attach it to the proposal board
(`.unslop/proposal/`) next to the before/after — the board is not complete
without it. Copy the blank template, fill every row, leave nothing blank:
write `n/a` with a one-word reason, or `not checked` and say what is missing.
Never invent a number: measure every value on the card (by script or audit)
or copy it from the code.

## Blank template

```text
Screen:          <name — what it is, not a greeting>
Surface mode:    Operate / Persuade / Read / Experience
Concept:         <one line, from the domain — or "refine, no concept">
Board:           <path to the before/after in .unslop/proposal/>
Six axes:        H _  R _  S _  E _  Honesty _  Fit _   (process.md § 4; under 3 on any axis, revise first)

Fixes applied — one line each: #<n>  old → new  — why
  #__  ________ → ________  — ________
  #__  ________ → ________  — ________
  #__  ________ → ________  — ________
  #__  ________ → ________  — ________
  #__  ________ → ________  — ________

Not changed:     <what you deliberately left alone, one line>

Tokens used
  Spacing:       <scale steps actually used, e.g. 4 / 8 / 12 / 16 / 24 / 32>
  Type:          <sizes + weights, e.g. 14 / 16 / 20, 400 / 600>
  Color:         <roles + hex, e.g. ink #1A1A1A, muted #6B7280, accent #2563EB>
  Elevation:     <named shadows used, or "none — flat">
  Radii:         <row / panel / card, e.g. 12 / 16 / 24; capsule only for buttons>

Contrast measured — pair + ratio (scripts/contrast.py, or web-audit)
  <text> on <background>  __.__:1  (AA / AAA / fail)
  <text> on <background>  __.__:1  (AA / AAA / fail)

Score:           __ → __  (scripts/unslop-score.py, same files, same version)

States checked
  Light:         yes / no
  Dark:          yes / no
  Largest text:  yes / no  (what size, any clipping?)
  Long data:     yes / no  (longest value tested)
  Empty:         yes / no / n-a — <why>
  Loading:       yes / no / n-a — <why>
  Error:         yes / no / n-a — <why>

Verdict:         accept — show / revise — <one line> / reject — <one line>
```

## Filled example — Settings, Notifications (Operate)

```text
Screen:          Settings — Notifications
Surface mode:    Operate
Concept:         One quiet list: every row reads the same way, only the control differs.
Board:           .unslop/proposal/settings-notifications/
Six axes:        H 4  R 4  S 4  E 3  Honesty 5  Fit 4

Fixes applied
  #45  "NOTIFICATIONS" tracked caps → "Notifications", 14px muted sentence case
       — tracked caps over every section is the commonest AI tell; the header is a label
  #33  emoji in tinted circles on every row → one Material line-icon set, 20px, ink, no circles
       — one icon style; no emoji as icons; the circle adds nothing the icon doesn't say
  #25  Title Case row labels ("Push Notifications") → sentence case ("Push notifications")
       — sentence case everywhere
  #68  every row a ghost card (1px border + soft shadow) → flat rows, one hairline between them
       — one separator per surface; border + shadow do one job twice
  #41  "Save changes" primary next to red "Reset to defaults" button → one ink primary;
       reset becomes a tertiary link below
       — one primary per screen; destructive red only in the confirmation step

Not changed:     the sections and their order; the switch control itself; the app's accent

Tokens used
  Spacing:       4 / 8 / 12 / 16 / 24 / 32 (section gap 24, within-group 12, row padding 16)
  Type:          14 / 16 / 20, weights 400 / 600; system font
  Color:         ink #1A1A1A, muted #6B7280, background #FFFFFF, surface #F7F7F5,
                 accent #2563EB (switches only)
  Elevation:     none on rows (flat); one menu shadow token for the overflow menu
  Radii:         row 12, card 16; capsule only for the primary button (inner = outer − padding)

Contrast measured
  ink #1A1A1A on #FFFFFF      17.40:1  (AAA)
  muted #6B7280 on #FFFFFF     4.83:1  (AA)
  accent #2563EB on #FFFFFF    5.17:1  (AA)
  white #FFFFFF on #2563EB     5.17:1  (AA)
  ink #F5F5F4 on #171717 (dark) 16.43:1  (AAA)

Score:           52 → 81  (illustrative — run scripts/unslop-score.py for the real number)

States checked
  Light:         yes
  Dark:          yes (pairs measured above)
  Largest text:  yes (200%, no clipping; rows grow, hairlines stay)
  Long data:     yes (longest label 42 chars, wraps, no overflow)
  Empty:         n-a — settings always has rows
  Loading:       n-a — local settings, no fetch
  Error:         not drawn — no error state exists on this screen; flag as a gap

Verdict:         accept — show
```

## Filling rules

- **One card per screen.** A proposal covering three screens ships three cards.
- **Fixes cite the checklist number.** `#45`, never "headers". Old → new values,
  not adjectives: `13px → 12px`, not "smaller".
- **Tokens, not literals.** If a value on the card is not a token, that is a
  finding, not a fill: create the token first (principle 1).
- **Measure contrast; never assume it.** Light and dark separately; a pair
  that fails AA is a blocker, not a verdict to argue with (principle 5).
- **Rerun the score; don't remember it.** Same files, same script version,
  same `--allow`; name the baseline file on the card when you use one.
- **"Not checked" is a result.** An honest `not checked` beats a guessed `yes`;
  the jury reads it as a task, not a pass.
