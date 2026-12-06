# Unslop

Two skills for stripping the "slop" out of UI — decorative accent color,
gradients, glows, noisy badges, emoji as icons, eyeballed spacing, greetings
as titles, Title Case, flat hierarchy, repeated numbers — and replacing it
with a system: spacing, type, color roles, elevation.

- **`unslop-design`** — review and redesign an app or website UI. A
  checklist of 80 numbered fixes with reasons (`checklist.md`), an
  orchestrated review process (`process.md`), the math behind the rules
  (`formulas.md`), motion (`motion.md`), and dark mode (`dark-mode.md`),
  per-platform notes for web and Android Compose (`platforms/`), scripts
  that scan source, measure the rendered page, and score it 0–100
  (`scripts/`), and real measured references (`references/`).
- **`unslop-ui`** — the companion UI skill (rules U1–U37 and writing rules),
  with taste and before/after references under `references/`.

Status: work in progress, local-first. The desktop platform section is
plan-only and `platforms/desktop.md` is deliberately not written yet.

## Install / usage

These are plain skill files — copy a skill folder into your agent's skills
directory (for example `~/.config/claude/skills/` or your project's
`.claude/skills/`), or point your agent at this repo and let it read the
`SKILL.md` directly.

With the skill loaded, say one of:

| Say | What happens |
| --- | --- |
| *unslop* / *review* + a screen | Quick mode: five fixes, before/after, wait for "yes" |
| *unslop init* | Write `.unslop/context.md`: three questions at most |
| *unslop score* | Run the scripts, `--save` the run, report "score X → Y" and the top rows |
| *unslop audit* | `slop-scan.py` + `web-audit.mjs`, findings ranked by fix number |
| *unslop critique* | The second critic in `process.md` §4 |
| *unslop apply* | The next accepted fixes from `.unslop/review.md`, one at a time |
| *unslop full* | The full orchestrated flow |

The scripts live in `skills/unslop-design/scripts/` and measure instead of
guessing:

```sh
# Scan source for statically detectable slop (web, SwiftUI, Compose)
python3 skills/unslop-design/scripts/slop-scan.py <paths> [--scale …] [--allow rules]

# Score a page or codebase 0–100 (combines the scan with a web audit)
python3 skills/unslop-design/scripts/unslop-score.py <paths> [--audit report.json]

# Audit the rendered page at 390/768/1280 px (needs Playwright + node)
node skills/unslop-design/scripts/web-audit.mjs <url>

# Check a single color-contrast pair (WCAG)
python3 skills/unslop-design/scripts/contrast.py <fg> <bg>
```

`unslop-score.py` accepts `--min-score N` (exit 1 below N, for CI) and
`slop-scan.py` accepts `--github` to print findings as GitHub Actions
annotations. See `action.yml` for a minimal CI wiring.

## Repo layout

```
unslop/
  README.md               (this file)
  ATTRIBUTION.md          (credits: what is borrowed, what was rewritten)
  LICENSE                 (MIT)
  action.yml              (minimal GitHub Action: scan + score)
  skills/
    unslop-design/
      SKILL.md            (entry point: commands, quick mode, full flow)
      checklist.md        (80 fixes, numbered, stable)
      formulas.md         (universal formulas: radii, switch travel, centering, …)
      motion.md           (durations, springs, reduced motion)
      dark-mode.md        (dark token system)
      process.md          (rounds, reviewers, second critic, revision pass)
      spec-card.md        (the card every reviewer fills in)
      platforms/
        web.md
        android-compose.md
        # desktop.md — plan only, not written yet
      scripts/
        slop-scan.py      (static scanner, stdlib only)
        web-audit.mjs     (rendered-page audit, Playwright)
        unslop-score.py   (0–100 score combining scan + audit)
        contrast.py       (WCAG contrast check)
      references/
        README.md         (reference ledger)
        ref-mfw.md        (motherfuckingwebsite.com, score 90 — the floor)
    unslop-ui/
      SKILL.md            (entry point)
      checklist.md        (37 UI rules, U1–U37)
      references/
        taste.md
        examples.md
```

Project docs (PRD, benchmark plan/results, harness) are kept in the
local project archive, not in this repo.

## Benchmark summary

Measured, not claimed. Method:
DeepSeek `deepseek-v4.1-flash-1017-free` through TokenRouter, direct API,
streaming; the same dashboard brief each rung; one arm generates with no
skill (0-context), one revises that output with Unslop, one generates with
Unslop from the start (baseline). Scores come from the repo's own scripts
(`unslop-score.py`, 0–100).

| Rung | Skill | Gen (0-context) | Revision mean | Baseline mean |
| --- | --- | --- | --- | --- |
| Pilot | v1 (original) | 0 | — | 66 |
| 5 | v1 | 0 (5/5) | 50 | 56.4 |
| 10 | v1 | 0 (10/10) | 47.1 | 60.0 |
| 15 | v1 | 0 (15/15) | 48.4 | 64.3 |
| 6 | round 1 fixes | 0 (5/5) | 46.4 | 67.4 |
| 7 | round 2 fixes | 0 (5/5) | 65.5 | 76.2 |
| 8 | round 3 fixes + new scanner | 0 (5/5) | 71.0 | 83.5 |

- Generate with no context scores ~0 almost every time (45 of 46 scored
  generations across rungs 5/6/7/8/10/15 were 0).
- Revising with Unslop lifts the same output to ~47–71; generating with
  Unslop from the start scores higher still, and the gap grows with sample
  size.
- The pilot dashboard scored 66 by script and 8/10 by the human reviewer —
  two different measures, do not mix them.
- Known limits: the single-score weights in `unslop-score.py` are the
  script author's judgment calls; title-case revision
  and fixed-width baseline remained the weakest rules at rung 8.

## License

MIT — see `LICENSE`. See `ATTRIBUTION.md` for the sources this repo builds on.
