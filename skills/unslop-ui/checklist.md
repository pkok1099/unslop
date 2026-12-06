# Fix checklist (one at a time)

Each rule: what looks wrong → what to do → how to check it. Apply them one
at a time and look at the screen in between: several at once hide which one
helped and which one broke something. Numbers are stable so reviewers can
cite them ("U9") in their reports. U1–U25 keep the numbering of unslop-ui
v1.0.1; U26–U37 are new in v1.1.0. The writing rules keep the numbers of
the unslop skill in pstack by Lauren Tan (MIT), so gaps are expected.

The test for real state, in U6, U9 and U10: the element renders from a
condition or a value (`{isLive && ...}`, `status === "online"`, a prop, a
query result). Markup that always renders with fixed text is decoration.

**Length:** a section heading, card title or short caption inside an app
screen stays at 5 words or fewer (or equivalent length in scripts without
spaces; cite length-only trims as `length`). Hero headings, empty
states, errors and form constraints are excluded.

## Interface copy

**U1. Eyebrow labels.** Small uppercase or letter-spaced text above a
heading ("PASSPORT", "FEATURES", "HOW IT WORKS"). It also comes as a pill
or chip, often with a dot ("● POLAR EXPEDITIONS"), and as a caption over a
menu or dropdown list ("POPULAR DESTINATIONS"). Delete it. The heading
already says what the section is. Check: no all-caps or tracked line sits
directly above a heading that says the same thing; a label that is the
only way to tell two sections apart stays; cite it as kept.

**U2. Decorative numbering.** "01 02 03", "01 // Features", "§", "//"
prefixes. Delete the numbers, not the text they label. Ask whether someone
following the screen would lose their place without them: three feature
cards, no; install steps, yes. A list of real steps (a checkout, an
install guide, commands to run in order) stays whole, hand-written numbers
included. Check: every remaining number is a step the reader must follow
in order, or a value the code computes.

**U3. Subtitle reflex.** A subtitle under every heading, a line above the
H1, or a boilerplate reassurance footnote under a CTA or form ("No credit
card required", "Cancel anytime", "No spam, unsubscribe anytime"). Keep a
subtitle or footnote when it states a concrete fact the heading or screen
doesn't already show. "Analytics / Understand your data better" loses the
second line. The same goes for a blurb under every item of a menu, dropdown
or card list ("Greenland / Discover majestic ice fjords"): keep it only
when the names alone can't tell the items apart (plan tiers, settings),
and then only for the items that need it. Check: every subtitle left on the
screen states a fact — a format, a range, a price, a date — that nothing
else on the screen shows.

**U4. Botsplaining.** Captions, helper text and descriptions that narrate
what the element visibly does ("Click the button below to get started",
"This chart shows revenue over time"). Delete. Empty states, error
messages, and confirmations of destructive actions are not deleted, but
they are edited: one or two plain sentences that say what happened (or
will happen) and what to do next, without "Oops!" or an exclamation mark.
One that already does that stays exactly as it is. The next step comes
from what the code shows (the field, the retry, the setting). With nothing
to point to, state the failure plainly and list the missing next step as a
task. Check: no helper text restates what its control visibly does; every
empty state and error that remains has a next step (see also U28, U29).

**U5. Leaked design notes.** Text about how the screen works or why it was
designed that way, long parentheticals, "(updates in real time)",
"(powered by AI)". Delete it. If a user would genuinely look for it, put
it inline next to the control it explains, not behind a tooltip. Check:
no visible string explains the implementation; anything moved inline sits
next to the control it explains.

**U6. Status strings.** Facts chained with "·" or "|" ("12 items · Updated
2m ago · Synced · v2.1"). Keep the one fact the user acts on. Put others
where they're needed, or drop them. A fact that claims live state
("Synced", "All systems operational") has to pass the real-state test
above, or it goes. Check: at most one chained fact remains per row, and
any live-state claim renders from a condition or value in the code.

**U7. Labeling everything.** A label that repeats the placeholder, the
icon, the button text, or the section heading. Pick one cue. In a form the
cue that stays is the visible label: cut a placeholder that repeats it
(one that shows a format, "name@company.com", can stay) and helper text
that restates it or says what the field is obviously for ("We'll use this
email to contact you"). A constraint the user can't guess ("At least 12
characters") stays. A search field with a magnifier icon takes a
placeholder or a label, not both. Check: each field shows one cue plus at
most one format example or one unguessable constraint; every input still
has its visible label (see the guardrails in SKILL.md).

**U8. Staccato and empty slogans.** "One. Big. Thing.", "Built
different.", "Ship faster. Think less." Rewrite as one sentence that
names the thing and what it does, in words the page already uses, or
delete. Check: the replacement names a thing and an action, and every word
in it appears elsewhere on the page or in the code.

## Decoration

**U9. Badges and pills without real state.** "LIVE", "NEW", "AI", "Beta",
"Pro", "🔥 Popular" added for flavor. Keep a badge only if it reflects
data the app actually tracks (a real stream is live, an item is actually
new since the last visit). Check: every badge left on the screen renders
from a condition or value — search the code for the condition; fixed
markup with fixed text fails.

**U10. Status dots.** Pulsing or colored dots (`animate-pulse`, small
`rounded-full` dots) next to text. Keep only if bound to a real live
status. A loading skeleton that pulses is not a status dot. Check: every
dot left on the screen is bound to a live value; a dot next to static text
fails.

**U11. Decorative emojis and icons.** In headings, buttons, KPI labels
and feature lists, including the icon in a tinted square above each
feature card. Delete. An icon stays if it is the control itself (icon
button with an accessible name: `aria-label` or `sr-only` text), if it
carries meaning the text does not, or if it sits in a toolbar or in a menu
of actions (edit, copy, delete) where every item has one. A menu of
destinations whose icons are generic pictographs (a mountain for Svalbard,
a compass for Greenland) is decoration. An icon in a tinted, rounded box
is removed with its box. Check: every icon left on the screen is either the
control, carries meaning the text lacks, or sits in a uniform action
menu; no icon repeats its own heading or label.

**U24. Edge accent stripe.** A thick colored bar on the edge of a card,
panel, quote, list item or row, for emphasis: `border-l-4`,
`border-t-[3px]` or `border-r-4` in a non-neutral color while the other
sides are hairline or none; a colored `::before` or `::after` strip, or an
absolute-positioned div, pinned to the edge; an inset shadow stripe
(`shadow-[inset_4px_0_0_...]`); stripes on several edges at once. It is
the most recognized AI tell: the stripe looks semantic, so readers look
for what the color means, and it encodes nothing; its straight edge also
clashes with the rounded corners. Delete it — the strip element, its wrapper,
the unused color class — or give the container a 1px border all around, a
neutral tint, or a 1px neutral bar on list items. A stripe that encodes
real state stays: an alert with `role="alert"`, an error or warning
callout, or the product's established way to mark a state (check sibling
components before cutting one). Check: no colored edge bar remains unless
its color is tied to a state the code sets and a sibling component uses
the same encoding.

## Charts and dashboards

**U12. Chart titles that name the chart type.** "Bar chart of monthly
revenue" becomes "Monthly revenue". If a sibling heading already names the
metric, delete the chart title. When the data is fixed (a report, a static
figure) the title can be the finding instead: "Revenue doubled since
March". A chart fed by live data keeps the neutral title, because a
finding goes stale. Check: no title names a chart type; a finding as a
title appears only on fixed data.

**U13. Reading instructions.** Subtitles or captions that explain how to
read the chart ("Each bar represents one month", "Hover for details").
Delete. Check: no caption explains the encoding; the axes and labels do
that job.

**U14. Saying it twice.** Each quantity gets one encoding. A bar, a number
on the bar, a gridline at its height and an axis tick all saying the same
value is three too many; a KPI with arrow plus percent plus the word "up"
plus a sentence under it ("Revenue grew 12% compared to last month") is
the same mistake in text. Keep the encoding the reader needs: axis and
gridlines for shape, a printed value for the number that matters (often
only the last point or the max). A KPI card keeps its label, its figure,
and at most one line of context ("▲ 12% vs last month"): cut extra stacked
captions, derived percentages or remainders that restate the same figure
("1,482 / 1,501" + "98.7%" + "19 left"), and redundant progress bars.
Check: each quantity on the screen appears once; a KPI card has at most
label + figure + one context line.

**U15. Chart scaffolding that competes with the data.** A frame box around
the plot area, dark or dense gridlines, minor ticks, thick axis borders,
3D, drop shadows and glows on marks, background fills behind the plot.
Delete them, or make what must stay (a few gridlines, one baseline) a
hairline in a light gray. Do not redesign the chart: same type, same data,
same series colors. Check: the plot area has no frame, gridlines are
hairlines in light gray, marks carry no shadow or glow.

**U16. Legend where a direct label works.** A legend box that makes the
reader match colors to names, when the name could sit at the end of the
line or next to the bar. Label the series directly, ideally with its
latest value ("This year 1,150"), and remove the legend. Keep a legend for
more than four series, when the marks are too close to label, or when the
chart library cannot label that series type directly. Check: every legend
left on the screen has more than four series, marks too close to label,
or a library that cannot label directly — and cite the reason.

**U23. Equal stat cards.** A row of identical cards that each hold a big
number and a small label ("1,204 Users", "$8.1k Revenue", "3.2% Churn"),
so every figure is equally loud. Report only: never edit the layout. Add a
task that names the figure the screen exists to show, when the code or the
page makes it clear, and suggests giving that one more weight and the rest
less. (The visual fix is design #11: data first, one hero number.)
Check: the report names the screen's one figure; no card was resized by
this rule.

## Links

**U21. Arrow on links and buttons.** A `→` glyph (`←` in a right-to-left
script) or an arrow icon after the text of a link or button ("Learn more
→", "Get started" followed by `<ArrowRight />`). Delete it: the text
already says where it goes, and a screen reader reads the glyph aloud. An
arrow stays when it carries meaning: `↗` on a link that leaves the site,
an icon-only Next or Previous button with an accessible name
(`aria-label` or `sr-only` text), a breadcrumb or step separator. Check:
no trailing arrow remains on a link or button unless it means "leaves the
site", "next/previous" on an icon-only control, or a separator.

**U22. Generic link and button names.** "Click here", "Learn more", "Read
more", "Submit", and their equivalents in other languages. Replace them
with the destination or the result ("Read the pricing guide", "Save API
key"), using only what the code shows: the `href`, the page it opens, the
form's purpose. With nothing to go on, leave it and list it as a task. A
label that already says what it does ("Begin your journey", "Explore
voyages", "Save changes") is not U22: leave it as written. Check: every
link and button names its destination or its result; no "Learn more",
"Click here", or bare "Submit" remains without a task citing it.

## Surface (only with `--surface`)

Apply these only when the user asks for visual cleanup or passes
`--surface`. If the project already has tokens (Tailwind theme, CSS
variables, a design-system package), fix toward those. Surface rules never
change the palette, the type family, the type sizes, the radii, the layout
structure or the order of sections. They replace a value with a better
value; they don't redesign.

**U17. Gradients and glows.** A gradient from one hue to another on a
surface, button or active item, gradient text (`bg-clip-text`), colored
glows (`shadow-[0_0_20px_...]`, `shadow-purple-500/50`), blurred color
blobs behind content. Fix: a solid neutral surface, solid text color, a
neutral shadow no stronger than `0 1px 2px rgb(0 0 0 / 0.05)`, or a
hairline border. A gradient that is only a tone shift inside one neutral
can stay. (See also design #55: no gradient text, no page glow.) Check:
no multi-hue gradient and no colored glow remains; any gradient left is a
tone shift inside one neutral.

**U18. Off-scale spacing.** One-off values such as `mt-[13px]`,
`py-[11px]`, `gap: 7px`. Fix: the nearest step of 4, 8, 12, 16, 20, 24,
32, 40, 48, 64. Inside a control, 2, 6, 10 and 14 are also steps.
Siblings that do the same job get the same value. Keep an odd value that
exactly centers something. (The scale itself is design #1.) Check: every
spacing value in the target sits on the scale, or cite it as the one
value that exactly centers something.

**U19. Extra-heavy weights.** `font-extrabold`, `font-black`,
`font-weight: 800` or `900`. Fix: 500 or 600, and let size and color carry
the hierarchy. (The weight system is design #2: two weights.) Check: no
weight above 700 remains in UI text.

**U20. Decorative motion.** `transition-all`, `hover:scale-*` on cards,
`animate-bounce`, springs and overshoot on simple UI, a fade or slide
entrance on every section as it scrolls into view (`whileInView`,
`data-aos`), numbers that count up on page load ("10,000+" ticking from 0)
and charts that redraw from zero on every mount. Fix: transition only the
properties the element animates (such as `transition-colors`, plus
`transform` when keeping a press scale) at 150 ms ease-out, keep a press
scale of 0.97 to 0.98 if the control has one, render scroll-revealed
content in place, and show numbers and charts at their value. Motion that
answers something the user did stays (if you shorten its duration to
150 ms, update any paired timeout), and so does a number that animates from
its old value to a new one. On a marketing page one hero entrance can
stay; a reveal on every section cannot. When you remove a decorative
animation, remove what depended on it: the hidden starting state
(`opacity: 0`, `initial`), and code that waited only for that removed
animation (`onAnimationEnd`, `onExitComplete`, a `setTimeout` sized to its
duration). Pulsing dots are U10. Under `prefers-reduced-motion` (or with the
system animator off), every animation has a still alternative — the
durations and springs are design #63 and #67. Check: no `transition-all`,
no scroll reveal except at most one hero entrance, no count-up from zero,
and no animation runs when reduced motion is on.

**U25. Edges that don't agree.** In one container, items that should share
an edge don't: labels starting at different offsets, icons on different
columns, trailing counts and buttons ending at different right edges,
toolbar items centered on different lines. The line is where most items
already sit: move the minority, never the majority. Fix in the container's
padding, gap, or a shared spacing variable the rows read, never a one-off
margin on a single item (`ml-[3px]`), because the next row added there
will miss again. What to align:
- *Text line and box line.* Labels, values and bare icons share one leading
  text line. A boxed control (button, input, select, chip) gets its own
  box line, set back so its label lands on the text line: with a 16px text
  line and 8px of horizontal padding, the box sits at 8px and nests in the
  corner while its label continues the text column.
- *Icon column.* Leading icons sit on one column: all left-aligned on the
  box line, or all centered on one vertical line when their widths differ.
  Pick one per container. Labels start on one text line after the icon and
  its gap. Section headers start on the icon column's leading edge, not on
  the label line. A nested item indents exactly one column: the child's
  icon where the parent's label starts; a child with no icon starts its
  label on the child text line.
- *Trailing line.* Trailing items (counts, badges, buttons, menus) share
  one trailing edge, or one center line when their widths differ.
- *Bars.* Every item in a toolbar, tab strip or header row centers on one
  horizontal line. Compare centers, not tops: a 24px button and a 16px
  icon share a center. The first item starts on the container's line and
  the last ends on the trailing line.
- *Edge or center, never between.* A row is either edge-positioned or
  centered; an item a few px off-center reads as a mistake. Align the
  content, not the affordance: a select's chevron is an affordance, so
  place it so the label ends on the line. A transparent 1px border counts
  as ink, so take it back with a -1px margin on that side. An icon's
  viewBox padding counts too: a 24px glyph drawn in a 20px box sits 2px
  in, so correct the column or the icon size, not each row.
- *Shapes.* Buttons and fields in one container are all rounded rectangles
  or all pills. Mix only for one special control.

Move edges only: same components, same order, same sizes. When the project
records its lines (a design policy, tokens, a comment that explains a
padding), those values are the target: use them, don't re-derive them.
When you can render the screen, check it at desktop and narrow widths
with overlays open (menus, selects, dialogs); when you can't, read the
layout code. (The rail rule behind this is design #43.) Check: in each
container, labels share one leading line, icons share one column, trailing
items share one edge, bars share one center line — and every fix landed on
the container, not on one item.

## Interaction & behavior (U26–U37)

New in v1.1.0. These are the UI half of behavior: what the control does
when the user touches it. The visual half — sizes, rings, durations —
lives in unslop-design and is cited, not repeated. Touch-target size is
design #41 (44 × 44, both dimensions); do not re-derive it here.

**U26. Every press answers within 100 ms.** A button, link, or control
that does nothing visible for more than 100 ms after a press reads as
dead — even when the work behind it is still running. Show a pressed
state at once (opacity or ink change, or a 0.97–0.98 press scale), then
the loading state (U27). The pressed look itself is design #53. Check:
press every control you touched and watch: something changes within
100 ms, every time, including on a slow network.

**U27. Loading keeps the layout.** A control that loads shows a spinner
inside itself and keeps its width — no layout shift, no label that jumps.
A screen that loads shows a skeleton matching the final layout (the
skeleton rule is design #65); stale content stays visible with an
"Updating…" mark instead of a blank screen. Never a full-screen spinner
for content that has partial data. Check: trigger the slow path and watch
the layout — nothing moves, nothing reflows, and the skeleton has the
same sizes and positions as the content that replaces it.

**U28. Empty states name the next step.** One plain sentence stating the
state, plus one action (button or link) that fixes it. No "Oops!", no
exclamation mark, no decorative illustration that pushes the action below
the fold. The next step comes from what the code shows (the field, the
create action, the setting). Check: every empty state on the screen has
exactly one sentence and one action, and the action does what the
sentence promises.

**U29. Errors name the problem and the fix.** One or two plain sentences:
what happened, and what to do next. An inline error sits next to the
field it belongs to and is announced (`role="alert"` or `aria-live`); on
submit with errors, focus moves to the first error; the error text never
blames the user ("Invalid input" names nothing — "Enter a date after
today" does). Check: every error on the screen names the fix, sits next
to its field, and moves focus to the first error on submit.

**U30. Forms validate after touch, and keep the input.** Validate on
submit, and on blur only after the field was touched — never error a field
the user hasn't reached. Never clear what the user typed when an error
appears. A constraint the user can't guess ("At least 12 characters")
stays visible (see U7). A submit button stays enabled unless the reason
it can't run is shown next to it. Check: tab through the form untouched —
no error appears; submit with a bad value — the input is still there and
the error names the fix (U29).

**U31. Destructive actions name the object.** A confirm names the object
and the consequence ("Delete 'Q3 report'? This removes it for everyone."),
not "Are you sure?". Where the action is reversible, do it and offer Undo
instead of a confirm — a toast with Undo, visible for at least 5 seconds
(U33). (The modal rule behind this is design #70: a modal is the last
resort.) Check: every confirm names its object and its consequence, and
every reversible destructive action offers Undo instead of a dialog.

**U32. Dialogs and sheets close cleanly.** A modal traps focus, closes on
Escape or back, and returns focus to the element that opened it. A sheet
has a visible dismiss affordance and is sized to its content. Only one
modal at a time. Check: open the dialog, press Tab past the last control —
focus stays inside; press Escape — it closes and focus is back on the
trigger.

**U33. Toasts are short, and never the only error.** One toast at a time,
at most 2 lines, auto-dismiss in 4–10 seconds, action optional. An error
is never toast-only: it persists until dismissed (U29). Check: trigger two
toasts at once — only one shows; trigger an error — it stays until the
user dismisses it.

**U34. Navigation shows where you are.** The current location is always
visible (selected nav item, title, or breadcrumb). Back — system back,
browser back, in-app back — returns to the previous screen, never to home.
A deep link lands on the named screen, not on a parent that happens to
contain it. Check: from any screen, back goes one step back; the selected
nav item matches the screen shown.

**U35. Keyboard: everything reachable, in order.** Every action is
reachable by Tab in visual order; no keyboard trap anywhere; focus is
always visible — the ring itself is design #53. Pages with navigation
offer a skip link. Check: Tab from the top of the page to the bottom —
every action is reached once, in the order it appears, focus is visible
at each stop, and Tab never gets stuck.

**U36. Hover is enhancement only.** Nothing is available only on hover —
touch has none. Every hover state has a focus equivalent, and hover never
hides content the user needs (a tooltip that appears on hover must also
appear on focus, and must not cover the control it explains). Check: with
hover disabled, every action and every piece of information is still
reachable; every hover style has a matching focus style.

**U37. Retry in place.** A failed load offers Retry where the content
belongs — not on a different screen, not behind a dialog. Retry keeps
scroll position and user input. After two failed retries, offer an
alternative (try again later, contact, an offline copy) instead of a
third identical button. Check: fail a load, press Retry — the same content
area reloads, scroll and input unchanged; fail it twice — the screen offers an alternative.

## Writing

Apply these to every sentence you keep or write. Cite them as "unslop 13",
so they don't read as U rules. They come from the unslop skill in pstack
by Lauren Tan (MIT), and keep its numbers, so gaps are expected. For copy
in another language, apply their intent and skip what only makes sense in
English. Labels, buttons, tabs, table headers, KPI captions and badges are
fragments by design ("Last 30 days", "+12% vs last month"). Rules 28, 29
and 32 apply to full sentences only (hero copy, descriptions, empty
states, errors), not short button or link labels.

- **3. Superficial -ing phrases.** "showing strong momentum", "ensuring a
  smooth experience". Delete the phrase.
- **5. Vague attributions.** "Experts believe", "Loved by industry
  leaders". Name a real source or cut (specific unverified numbers or
  named quotes still become tasks).
- **7. AI vocabulary.** Crucial, delve, enhance, seamless, showcase,
  pivotal, vibrant, landscape, testament, elevate, unlock, empower. Use
  the plain word or cut.
- **8. Fancy ways to say "is".** "serves as", "stands as", "boasts",
  "features". Say "is" or "has".
- **9. "Not just X, but Y."** State the point directly.
- **10. Rule of three.** Don't force ideas into groups of three.
- **11. Synonym cycling.** Workspace, project and space for the same thing.
  Pick one name and repeat it.
- **12. False ranges.** "From startups to enterprises". Name who it is for.
- **13. Em dashes.** No em dashes, or spaced hyphens (" - ") used as
  dashes. End the sentence or use a comma. A lone "—" that stands for an
  empty value and an en dash in a range ("Jan–Mar") are fine.
- **14. Mid-sentence colons.** A colon introduces a list, an example or a
  UI label ("Status: Active"), never two joined clauses ("Fast deploys:
  your code goes live"). Use a period.
- **16. Bold lead-in that repeats its line.** "**Smart sync:** Smart sync
  keeps..." Cut the repeated lead-in; a bold lead-in that adds new detail
  is fine.
- **17. Title case.** Use sentence case. (See also design #25.)
- **23. Filler phrases.** "In order to" becomes "To". Delete "It is
  important to note that".
- **25. Generic conclusions.** "The future of finance is here." State a
  fact or cut.
- **26. Abstract metaphor nouns.** Substrate, primitive, harness,
  paradigm, nexus, flywheel, north star. Use the concrete word.
- **27. Say what it does, not how it feels.** If the sentence could sit
  unchanged on another product's page, cut it.
- **28. Shorten or split dense sentences.** One idea per sentence.
- **29. Active voice.** "Your changes are saved by the editor" becomes
  "The editor saves your changes".
- **30. Cut adverbs.** Seamlessly, effortlessly, quickly, significantly.
  Cut them or give the number.
- **31. Prefer the plain word.** "Utilize" and "leverage" become "use".
- **32. Mannered prose.** Aphorisms, rhetorical fragments and figurative
  verbs. Say the literal thing.
