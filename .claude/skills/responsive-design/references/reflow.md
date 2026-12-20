# Reflow — Viewport, Screen Anatomy, and Breakpoints

Foundational layout rules for ServiceNow pages opened in mobile browsers (Safari on iOS, Chrome on Android). Covers: viewport configuration, the flex-column screen shell, landscape orientation, mobile-first breakpoints, and collapsible bottom bar behavior.

---

## Viewport height

**Viewport meta tag:** don't add a second `<meta name="viewport">` tag from a page or component — the SSR document template owns it.

**Viewport height — always `100dvh`:**

```css
.screen {
  height: 100dvh;   /* CORRECT — exact viewport height in all browsers */
}
```

| Value              | Status | Problem                                                                      |
| ------------------ | ------ | ---------------------------------------------------------------------------- |
| `100dvh`           | ✓ Use  | Exact height — accounts for browser chrome in all browsers                   |
| `100vh`            | ✗ Ban  | Overflows in Safari — does not subtract the browser toolbar                  |
| `min-height: 100dvh` | ✗ Ban  | Allows shell to grow taller than the viewport — breaks scroll containment |

---

## Screen anatomy — flex-column layout

Structure every mobile screen as a flex column with a single scroll container. Nothing inside `.screen` may be wider than it at 320px — fix the overflowing element (`min-width: 0`, `overflow-wrap: anywhere`, `max-width: 100%`), not a `body`-level `overflow-x: hidden` catch-all: that clips the content instead of letting the user reach it, and pages/widgets render inside shadow roots, where `body` usually isn't stylable anyway. `overflow-x: auto` is allowed only for the exceptions in `@accessibility/references/reflow-guide.md` §3, e.g. a data-table wrapper.


| Property                              | Rule                                                                              |
| ------------------------------------- | --------------------------------------------------------------------------------- |
| `overscroll-behavior: none`           | Suppresses rubber-band bounce at scroll boundaries — native app feel              |
| `position: fixed` on top nav         | NEVER — misaligns when the iOS virtual keyboard appears                           |
| `position: sticky`                    | Works at any depth inside the `overflow-y: auto` element, but breaks silently if an ancestor in between clips overflow, or if its parent is no taller than the sticky element itself — leaving it no room to move |
| Nested scroll containers              | NEVER, except as documented in [Nested scroll exception](#nested-scroll-exception) below |
| `overflow: hidden` on `.screen`       | NEVER — clips content below the fold; scroll is handled by `.screen-body` only    |
| `position: fixed` on bottom tab bar  | Allowed only for the **collapsible** (hide-on-scroll) pattern — must pair with a matching `padding-bottom` reservation on whichever element is last in the flex column. See [Collapsible bottom bar](#collapsible-bottom-bar) below. A tab bar that stays visible at all times does not qualify for this exception. |

**Inner children must fill the shell:**

```css
/* All direct children of .screen-body must fill the available width */
.screen-body > * {
  width: 100%;   /* never use fixed widths on inner containers */
}
```

**Inner content grids — always single column at mobile base:**

```css
.content-grid {
  display: grid;
  grid-template-columns: 1fr;   /* single column — no media query needed at mobile */
}

@media (min-width: 640px) {
  .content-grid { grid-template-columns: repeat(2, 1fr); }
}
```

Never write `grid-template-columns: repeat(2, 1fr)` without a `min-width` breakpoint guard.

---

## Nested scroll exception

The "no nested scroll containers" rule above has the same exceptions as `@accessibility/references/reflow-guide.md` §3 (canvas tools, large list views, timelines, WYSIWYG/spreadsheets, data tables). The one specific to AIUX widgets: a widget's overflowing list wrapped in `<fade-scroll>`, also listed in reflow-guide.md §3. The 24px surrounding-content constraint below is shared across all of them.

**Constraint (same as the accessibility guide):** a permitted nested scroll region must NOT fill the full viewport height — at least 24px of surrounding page content must remain visible above and below it, so the user can see there is more page and is never trapped inside the widget's scroll region.

```css
/* fade-scroll fills available space within its own flex layout —
   it does not, and must not, consume the full .screen-body height */
fade-scroll {
  flex: 1;
  min-height: 0;
}
```

Do not use plain `overflow-y: auto` for widget lists — `<fade-scroll>` is the required pattern (it also provides the fade gradient affordance that signals more content below). See `@accessibility/references/reflow-guide.md` §3 for the full exception rationale and the 24px constraint's WCAG basis.

---

## Desktop layout switch

At ≥640px, release the viewport-height lock so the browser scrolls the page (expected desktop behavior):

```css
@media (min-width: 640px) {
  .screen      { height: auto; }          /* releases 100dvh lock */
  .screen-body { overflow-y: visible; }   /* browser scroll takes over */
}
```

This switch is required. Desktop users expect the browser's scroll bar, not an inner scroll container.

---

## Collapsible bottom bar

A bottom bar that hides when the user scrolls down and reappears when they scroll up. Applies **only at < 640px** — at desktop the bar returns to normal document flow.

The bar uses `position: fixed` (a documented exception to the screen anatomy rules) and must always be paired with a matching `padding-bottom` reservation on whichever element is last in the flex column — `.screen-body`, or `.screen-actions` if present — so content is never hidden behind it.

**Three constraints on how this is wired**, all easy to get wrong here: scroll listeners must not run during SSR (`constructor` and `connectedCallback` both do), and the hidden state must be reactive rather than an imperative class toggle, which Lit discards on the next render. If the bar and the scroll container are separate components, the state has to cross that boundary explicitly — `document.querySelector` won't reach into a shadow root.

**Keyboard focus must also clear the hidden state.** `transform: translateY(100%)` moves the bar out of view but its controls stay in the tab order — a keyboard or switch user who tabs to a hidden bar lands on something they can't see, which fails WCAG 2.2 SC 2.4.11. Add a `focusin` listener on the bar that clears `.is-hidden` the same way scrolling up does.

| Rule | Constraint |
| ---- | ---------- |
| `padding-bottom` reservation | Must equal bar height + `env(safe-area-inset-bottom)` — never omit. On `.screen-body`, unless `.screen-actions` is present, in which case it owns this instead |
| Scroll threshold | 4px delta before toggling — prevents flickering on micro-movements |
| `{ passive: true }` on scroll listener | Required — tells the browser the handler will not call `preventDefault()` |
| Desktop reset | At ≥640px the bar reverts to `position: relative` with no inline insets, and whichever element held the reservation releases the bar's share of its `padding-bottom` — `.screen-body` has none of its own and goes to `0`, `.screen-actions` returns to its base padding |
| `prefers-reduced-motion` | Transition must be set to `none` — the hide/show state change still occurs, just instantly |

**Accessibility note:** `@accessibility/references/reflow-guide.md` includes a rule "No Sticky Headers or Footers Below 640px." The collapsible bottom bar is a documented exception to that rule, recorded in reflow-guide.md's own "Exception: Collapsible bottom bar" block, which points back here for the implementation pattern.

This exception covers only a bar that **hides on scroll** (`.is-hidden` above) — it does not extend to a tab bar that stays visible at all times. A statically `position: fixed` bottom tab bar still falls under reflow-guide's general rule against sticky/fixed footers below 640px; see [Screen anatomy](#screen-anatomy--flex-column-layout) above, which limits the `position: fixed` allowance to this collapsible pattern.

> See also: `@motion/SKILL.md` — duration and easing tokens (`--duration-lg`, `--duration-md`, `--ease-enter`, `--ease-exit`).

---

## Landscape mode

Always include a landscape media query, scoped to short viewports — not `orientation: landscape` alone. Omitting it entirely means landscape orientation is untested and unstyled.

Most phones in landscape are also wider than 640px, so they match the wider tiers below as well. At equal specificity the later rule wins, so whichever block comes last in the stylesheet decides the shell's `max-width` — keep that in mind when assembling the two.

```css
@media (orientation: landscape) and (max-height: 500px) and (any-pointer: coarse) {
  .screen     { max-width: 640px; }          /* wider cap in landscape */
  .screen-nav { padding-top: calc(env(safe-area-inset-top) + 8px); }   /* reduce nav height, keep the inset */
}
```

| Rule                              | Constraint                                                 |
| --------------------------------- | ---------------------------------------------------------- |
| Hide content in landscape         | NEVER — adjust dimensions only                             |
| Layout type consistency           | A grid stays a grid; only column count changes in landscape |
| Left/right safe area insets       | Already handled by `.screen`'s `padding-inline` (see `@responsive-design/references/safe-areas.md`) — on iPhone these become non-zero only in landscape |

---

## Breakpoints

Use **mobile-first** breakpoints — `min-width`, never `max-width`. Start from the narrowest layout and add complexity at wider sizes. Never write `@media (max-width: ...)` — that is desktop-first and produces the wrong layout cascade. The `sm` (640px) tier matches the accessibility reflow guide's primary breakpoint; the wider tiers are this spec's own.

```css
/* Default: xs (< 640px) — no media query needed */

@media (min-width: 640px) {
  .screen      { max-width: 640px; height: auto; }   /* sm — search bar moves inline, releases 100dvh lock */
  .screen-body { overflow-y: visible; }              /* scroll-responsive behaviors activate */
}

@media (min-width: 840px) {
  .screen { max-width: 840px; }   /* md — two-pane layout */
}

@media (min-width: 1024px) {
  .screen { max-width: 1024px; }   /* lg — full content area, denser data views */
}

@media (min-width: 1280px) {
  .screen { max-width: 1280px; }   /* xl — maximum content width, 12-column grid available */
}
```

| Token | Range    | Layout behavior                                                                                     |
| ----- | -------- | ---------------------------------------------------------------------------------------------------- |
| `xs`  | < 640px  | Single column, compact. Default — no media query needed.                                            |
| `sm`  | ≥ 640px  | Search bar moves inline; releases the 100dvh lock — browser scroll takes over.                       |
| `md`  | ≥ 840px  | Two-pane layout. **Differs from Tailwind's default `md:` screen** (768px) — this tier is a layout-spec threshold expressed in plain CSS media queries, not the Tailwind screen. Don't mix `md:` utility classes with this table assuming they share a breakpoint. |
| `lg`  | ≥ 1024px | Full content area; denser data views available. Width-driven — applies to tablets at this width too. |
| `xl`  | ≥ 1280px | Maximum content width; 12-column grid available.                                                     |

The shell MUST expand at every tier. `max-width: 430px` must never be the only max-width on the page.

---

## Anatomy

### Screen shell structure

```
┌─────────────────────────────────────────┐  ← .screen
│  .screen-nav  (flex-shrink: 0)          │  ← fixed height, never scrolls
├─────────────────────────────────────────┤
│                                         │
│  .screen-body  (flex: 1,               │  ← the ONLY scroll container
│                overflow-y: auto)        │    overscroll-behavior: none
│                                         │
│  [all children: width: 100%]            │
│                                         │
├─────────────────────────────────────────┤
│  .screen-actions  (flex-shrink: 0)      │  ← fixed at bottom, never scrolls
└─────────────────────────────────────────┘
max-width: 430px → 640px → 840px → 1024px → 1280px
```

---

## Validation Checks

**Scope.** The viewport, screen-anatomy, collapsible-bar and landscape checks (RV, RS, RC, RL) and RB-02 / RB-03 apply only to a top-level screen or page that owns the viewport. Widgets and pages rendered inside the app shell skip them: they size to content and let the host scroll (see `@responsive-design/SKILL.md`). RB-01 and RB-04 apply everywhere.

### Viewport checks

| #     | Check                                       | Description                                                                          |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------ |
| RV-01 | `height: 100dvh` on screen shell            | `.screen` (or equivalent) uses `100dvh`, not `100vh` or `min-height: 100dvh`        |

### Screen anatomy checks

| #     | Check                                       | Description                                                                          |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------ |
| RS-01 | Flex column on screen shell                 | `.screen` has `display: flex; flex-direction: column`                                |
| RS-02 | Only `.screen-body` scrolls                 | No nested `overflow-y: auto` scroll containers, except as documented in [Nested scroll exception](#nested-scroll-exception) |
| RS-03 | `overscroll-behavior: none` on body         | `.screen-body` suppresses rubber-band bounce                                         |
| RS-04 | No `overflow: hidden` on `.screen`          | Scroll containment handled by `.screen-body` only                                    |
| RS-05 | No `position: fixed` on top nav             | Top nav is `flex-shrink: 0`, not `position: fixed`                                   |
| RS-06 | Inner children are `width: 100%`            | Direct children of `.screen-body` fill the shell width                               |
| RS-07 | No element wider than `.screen` at 320px   | The overflowing element is fixed directly (`min-width: 0`, `overflow-wrap: anywhere`, `max-width: 100%`) — not clipped with `overflow-x: hidden` on `body` or `.screen` |

### Breakpoint checks

| #     | Check                                       | Description                                                                          |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------ |
| RB-01 | Mobile-first direction                      | All media queries use `min-width`, never `max-width`                                 |
| RB-02 | Shell expands beyond 430px                  | `@media (min-width: ...)` breakpoints widen the shell up to desktop                  |
| RB-03 | Desktop layout switch at ≥640px            | `height: auto` on `.screen` and `overflow-y: visible` on `.screen-body` at ≥640px  |
| RB-04 | Inner grids single-column at mobile         | `grid-template-columns: 1fr` as default; multi-column only inside a `min-width` query |

### Collapsible bottom bar checks

| #     | Check                                       | Description                                                                          |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------ |
| RC-01 | Bar hides on scroll down                    | `.screen-bottom-bar` receives `.is-hidden` (translateY 100%) when scrolling down     |
| RC-02 | Bar reappears on scroll up or keyboard focus | `.screen-bottom-bar` has `.is-hidden` removed when scrolling up, and also when focus enters the bar while hidden |
| RC-03 | Bar height reserved by the actual last element | Whichever element is last in the flex column (`.screen-actions` if present, else `.screen-body`) has `padding-bottom` equal to bar height + safe area inset |
| RC-04 | Bar resets at ≥640px, including while hidden | At desktop: `position: relative` and `transform: none` apply to both `.screen-bottom-bar` and `.screen-bottom-bar.is-hidden` — bar in normal flow even if it crossed the breakpoint while hidden, and `padding-inline` resets to `0` so `.screen` owns the inline insets again |
| RC-05 | `prefers-reduced-motion` disables transition | `transition: none` applied to `.screen-bottom-bar` when reduced motion is preferred  |

### Landscape checks

| #     | Check                                       | Description                                                                          |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------ |
| RL-01 | Landscape query exists and scoped to short, touch viewports | `@media (orientation: landscape) and (max-height: 500px) and (any-pointer: coarse)` block is present — not `orientation: landscape` alone |
| RL-02 | No content hidden in landscape              | No `display: none` applied to content sections in landscape                          |

---

## Resolution Guidance

### RV-01: Using `100vh` instead of `100dvh`

```css
/* Before — overflows in Safari (browser toolbar not subtracted) */
.screen { height: 100vh; }

/* After */
.screen { height: 100dvh; }
```

### RS-04: `overflow: hidden` on `.screen` clips content

```css
/* Before — clips content below the fold */
.screen {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  overflow: hidden;   /* WRONG */
}

/* After — scroll containment belongs on .screen-body */
.screen {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  /* no overflow — .screen-body handles scroll */
}
.screen-body { flex: 1; overflow-y: auto; }
```

### RB-01: Desktop-first media query

```css
/* Before — wrong direction, breaks mobile-first */
@media (max-width: 640px) {
  .screen { flex-direction: column; }
}

/* After — mobile is the default, tablet+ gets wider */
/* (no media query needed for the mobile layout) */
@media (min-width: 640px) {
  .screen { max-width: 640px; }
}
```

### RC-03: Content hidden behind collapsible bottom bar

Whichever element is actually last in the flex column must reserve space equal to the bar height plus the safe area inset — `.screen-body` below, assuming no `.screen-actions`; otherwise `.screen-actions` reserves it instead (see `native-like-mobile.md`). Without it the last items slide under the bar.

```css
/* Before — last content item hidden behind the bar */
.screen-body {
  flex: 1;
  overflow-y: auto;
}

/* After — space reserved for bar + safe area */
.screen-body {
  flex: 1;
  overflow-y: auto;
  padding-bottom: calc(56px + env(safe-area-inset-bottom));
}

@media (min-width: 640px) {
  .screen-body { padding-bottom: 0; }
}
```

Replace `56px` with the actual rendered height of your `.screen-bottom-bar`.

---

### RB-03: Missing desktop layout switch

```css
/* Before — users on desktop see an internal scroll box, not page scroll */
.screen      { height: 100dvh; }
.screen-body { overflow-y: auto; }

/* After — at desktop, release the lock */
.screen      { height: 100dvh; }
.screen-body { overflow-y: auto; }

@media (min-width: 640px) {
  .screen      { height: auto; }
  .screen-body { overflow-y: visible; }
}
```
