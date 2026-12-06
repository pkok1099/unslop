# Before / after pairs

> All copy, names, numbers, and markup below are invented for illustration
> only. None of it comes from a real product, screen, or codebase. Treat
> every pair as an example, not as a claim about any existing UI.

How to read a pair: **Before** is the slop, **After** is the fix,
**Why** is one line. Markup is illustrative (Tailwind-style classes are
examples, not a requirement). Each rule opens with the misjudgment it
attracts: the way agents most often cut too much, or too little, on that
rule.

## U1 — Eyebrow labels

The misjudgment: deleting a label that is the only way to tell sections
apart, or keeping an eyebrow because "it looks designed".

**Pair 1**

- Before:

```html
<p class="text-xs uppercase tracking-widest text-gray-500">FEATURES</p>
<h2>Everything in one place</h2>
```

- After:

```html
<h2>Everything in one place</h2>
```

- Why: the heading already says what the section is.

**Pair 2**

- Before:

```html
<span class="pill">● POLAR EXPEDITIONS</span>
<h1>Sail the Arctic</h1>
```

- After:

```html
<h1>Sail the Arctic</h1>
```

- Why: a dot plus tracked capitals adds a label the heading does not need.

## U3 — Subtitle reflex

The misjudgment: cutting a subtitle that states a fact, or keeping a blurb
under items whose names already distinguish them.

**Pair 1**

- Before:

```html
<h2>Analytics</h2>
<p>Understand your data better</p>
```

- After:

```html
<h2>Analytics</h2>
```

- Why: the second line restates the heading.

**Pair 2 (keep)**

- Before:

```html
<h2>Export</h2>
<p>CSV, last 30 days</p>
```

- After: unchanged.

- Why: the subtitle states a fact (format and range) the heading does not show.

## U4 — Botsplaining

The misjudgment: deleting error and empty-state guidance (which must be
edited, not deleted), or keeping narration of actions that are already
visible.

**Pair 1**

- Before:

```html
<button>Get started</button>
<p class="help">Click the button below to get started</p>
```

- After:

```html
<button>Get started</button>
```

- Why: the helper text narrates what the button visibly does.

**Pair 2 (edit, do not delete)**

- Before:

```html
<p>No trips yet! Oops!</p>
```

- After:

```html
<p>No trips yet. Create your first trip.</p>
```

- Why: an empty state is edited, not deleted — one plain sentence plus the
  next step, without "Oops!".

## U9 — Badges and pills without real state

The misjudgment: treating every badge as decoration, or keeping a flavor
badge because it "looks like brand".

**Pair 1**

- Before:

```html
<div class="card">
  <span class="badge">🔥 Popular</span>
  <h3>Pro plan</h3>
</div>
```

- After:

```html
<div class="card">
  <h3>Pro plan</h3>
</div>
```

- Why: the badge is fixed markup with no data behind it.

**Pair 2 (keep)**

- Before:

```jsx
{isLive && <span className="badge">LIVE</span>}
```

- After: unchanged.

- Why: the badge renders from a real condition, so it passes the real-state test.

## U11 — Decorative emojis and icons

The misjudgment: stripping icons that are the control itself, or keeping
pictographs that only decorate a heading.

**Pair 1**

- Before:

```html
<div class="feature">
  <div class="icon-box">🚀</div>
  <h3>Fast deploys</h3>
</div>
<div class="feature">
  <div class="icon-box">⚡</div>
  <h3>Instant previews</h3>
</div>
```

- After:

```html
<div class="feature">
  <h3>Fast deploys</h3>
</div>
<div class="feature">
  <h3>Instant previews</h3>
</div>
```

- Why: the icons repeat the headings, and the tinted boxes go with them.

**Pair 2 (keep)**

- Before:

```html
<button aria-label="Edit"><IconEdit /></button>
<button aria-label="Copy"><IconCopy /></button>
<button aria-label="Delete"><IconDelete /></button>
```

- After: unchanged.

- Why: the icons are the controls, in a toolbar where every item has one.

## U24 — Edge accent stripe

The misjudgment: cutting a stripe that marks real state, or keeping a
decorative one because "the brand uses blue".

**Pair 1**

- Before:

```html
<div class="border-l-4 border-blue-500 rounded-lg p-4">
  <p>"The best tool we tried this year."</p>
</div>
```

- After:

```html
<div class="border rounded-lg p-4">
  <p>"The best tool we tried this year."</p>
</div>
```

- Why: the blue means nothing, so readers look for meaning that is not there.

**Pair 2 (keep)**

- Before:

```html
<div role="alert" class="border-l-4 border-red-500 rounded-lg p-4">
  <p>Payment failed. Check the card number and try again.</p>
</div>
```

- After: unchanged.

- Why: the stripe encodes real state, and the role announces it.

## U14 — Saying it twice

The misjudgment: deleting the printed value (the number the reader needs)
instead of the redundant encodings, or keeping all encodings "for clarity".

**Pair 1**

- Before:

```html
<div class="kpi">
  <span>▲ 12% up</span>
  <p>Revenue grew 12% compared to last month</p>
</div>
```

- After:

```html
<div class="kpi">
  <span>▲ 12% vs last month</span>
</div>
```

- Why: one quantity gets one encoding.

**Pair 2**

- Before: a bar chart with the value printed on every bar, a gridline at
  each value, and axis ticks at the same values.

- After: the value printed on the last bar only; axis and gridlines kept
  for shape.

- Why: the number that matters is printed once, and the rest is shape.

## U22 — Generic link and button names

The misjudgment: renaming a label that already names its result, or
leaving "Click here" because "everyone writes that".

**Pair 1**

- Before:

```html
<a href="/pricing">Learn more →</a>
```

- After:

```html
<a href="/pricing">Read the pricing guide</a>
```

- Why: name the destination, using what the `href` shows.

**Pair 2 (leave)**

- Before:

```html
<button>Begin your journey</button>
```

- After: unchanged.

- Why: the label already says what it does, so it is not a U22.
