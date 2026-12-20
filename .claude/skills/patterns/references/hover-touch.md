# Hover + Touch

Cross-cutting interaction pattern governing how hover-dependent UI behaves on touch and hybrid devices. Every component or composition that gates visibility, state feedback, or disclosure behind hover must reference this pattern to define what happens when hover is unavailable.

For truncation-specific tooltip triggering, see `@patterns/references/truncation-tooltip.md`. For minimum touch target sizes, see `@responsive-design/references/target-size.md`. For tooltip anatomy, placement, and ARIA, see `@components/references/tooltip.md`. For popover triggering, see `@components/references/popover.md`.

---

## 1. Input classification

Four CSS media features map physical devices to design decisions. Use them precisely — they report different things.

| Feature       | What it detects                        | Values                        |
| ------------- | -------------------------------------- | ----------------------------- |
| `hover`       | Primary input's hover capability       | `none` \| `hover`             |
| `any-hover`   | Any connected input's hover capability | `none` \| `hover`             |
| `pointer`     | Primary input's pointing accuracy      | `none` \| `coarse` \| `fine`  |
| `any-pointer` | Any connected input's pointing accuracy| `none` \| `coarse` \| `fine`  |

**Device mapping (primary input):**

| Device                          | `hover`  | `pointer` | `any-hover` | `any-pointer`         |
| ------------------------------- | -------- | --------- | ----------- | --------------------- |
| Touchscreen only (phone/tablet) | `none`   | `coarse`  | `none`      | `coarse`              |
| Touchscreen + mouse             | `none`   | `coarse`  | `hover`     | `coarse` + `fine`     |
| Desktop / laptop                | `hover`  | `fine`    | `hover`     | `fine`                |
| iPad + trackpad / Surface       | `hover`  | `fine`    | `hover`     | `coarse` + `fine`     |

**Rule of thumb:**
- `@media (hover: hover)` — matches any hover-capable device (desktop/laptop, iPad + trackpad, Surface); with smart TV/game controller out of scope, this is equivalent to the old `and (pointer: fine)` qualifier. Used alone for cosmetic state feedback (§2a / HT-04), accepting that hybrids still match it. For anything that *hides* content or controls (supplemental reveal, §2b), pair it with `and (not (any-pointer: coarse))` per HT-D5 below — otherwise hybrid devices with a touchscreen lose access to whatever got hidden.
- `@media (any-pointer: coarse)` — a touchscreen is present; size targets accordingly.

**Hybrid device treatment (HT-D5):** When `any-pointer: coarse` is true (touchscreen present), treat the device as touch regardless of whether `hover: hover` also holds. Apply always-visible baseline for supplemental controls and coarse target sizes. On a Surface or iPad + trackpad, the touch screen is equally reachable and the user switches freely — do not assume the pointer is always active.

---

## 2. Behavioral categories

Hover-dependent behaviors fall into three categories with different touch strategies.

### 2a. State feedback

**Definition:** Hover changes visual appearance without revealing new content — button background lightens, card shadow elevates, link underlines, tab background shifts.

**Touch strategy:** Do nothing. On touch devices the transition is enabled → pressed, skipping hover entirely. State-feedback hover is cosmetic and does not require a touch equivalent.

**CSS:** Restrict cosmetic hover to `@media (hover: hover)` so it never applies on a touch-only device. On a hybrid (iPad + trackpad, Surface) it still applies, since those report `hover: hover` — tap-state residue remains possible there.

Do not wrap every hover rule in a media query. Use it only when hover feedback would leave tap-state residue (e.g., `:hover` lingering after a tap on mobile).

### 2b. Supplemental reveal

**Definition:** Hover reveals action controls that are hidden by default — delete buttons on list items, overflow menus on list rows, dismiss controls. If the user never hovers, these controls are invisible.

**Touch strategy:** Hover-gated reveal has no equivalent on touch, so every hidden action needs an alternate path — but which path is a design decision, not a fixed default. Choose per surface based on action count, frequency, and product context.

**Reveal options — 3 categories, by whether the action lives on the row and whether it needs a gesture:**

**1. Always visible** — no trigger needed, action(s) render inline by default.

| Pattern | How it works | Best fit | Watch for |
| --- | --- | --- | --- |
| Always visible | Actions render inline at full size/opacity by default | 1–2 low-clutter actions used often enough to justify permanent screen space | Costs visual real estate on every row whether used or not |
| Subset + overflow | 1 highest-frequency action inline (e.g., pin); the rest behind a single always-visible `⋮` | One dominant action, several rare ones | The `⋮` itself must not be hover-gated; keyboard-safe since `⋮` is a normal tappable/focusable control |

**2. Gesture-revealed** — a gesture surfaces the hidden action(s). Long press and swipe produce different things (a menu of options vs. inline buttons), so pick based on what's being revealed, not just "needs a trigger". **Scope: this is a list-row pattern** — it fits a dense row in a list screen (record list, activity feed, inbox) where row-level chrome competes with content for space.

| Pattern | How it works | Best fit | Watch for |
| --- | --- | --- | --- |
| Long press → menu / context menu | Long press opens a list of options — either an app-built sheet or the OS/browser's native context menu | Dense lists, many low-frequency actions | No visible fallback by default — see accessibility floor. Native context menu also varies by OS/browser — verify on-device. Timing/cancellation correctness: HT-08 |
| Swipe to reveal | Swipe exposes 1–3 inline action buttons | Row with a small set of frequent actions | Can conflict with vertical scroll if not tuned; also needs a fallback per the floor below. Scroll-conflict correctness: HT-09 |

**3. Defer to detail view** — no inline actions at all; open the item, act from there. Best fit: actions used rarely enough that row-level access isn't worth building. Watch for: adds a navigation step to every action — confirm that cost is acceptable for the frequency.

**Selection mode is a separate, list-level case** (not row-level, so it doesn't fit the 3 above): tap/long-press enters multi-select and one toolbar of actions appears for the whole list. Fits bulk actions across many rows; a poor fit for "just this one row."

**Accessibility floor (applies to gesture-revealed and selection-mode patterns):** Long press, swipe, and tap-to-select-mode have no keyboard equivalent. Whichever is chosen, every action must still be reachable via a non-gesture path, and `:focus-within` must reveal that same path for keyboard users on desktop. A gesture-only reveal with no fallback fails this floor regardless of how well it tests on touch. (Always-visible and subset+overflow don't need this — a rendered/focusable element already satisfies it.)


### 2c. Disclosure trigger

**Definition:** Hover opens a floating element containing content — tooltip showing a label, popover with supplemental information.

**Popover trigger note:** Popovers (`@components/references/popover.md`) are triggered by click/tap or Enter key only — not hover. Do not gate popover visibility behind hover.

**Disclosure sub-types and touch strategies:**

| Sub-type | Desktop trigger | Touch strategy |
| --- | --- | --- |
| **Tooltip on interactive trigger** (icon button, link, interactive control) | Hover + keyboard focus | Long press (500ms) triggers tooltip; short tap performs the control's or link's primary action instead. Dismisses on outside tap or Escape. On `<a>` links, the OS's own long-press preview (iOS) or context menu (Android) can pre-empt this — see note below. |
| **Tooltip on non-interactive element** (plain text, static label, icon) | Hover + keyboard focus | Tap opens it; dismisses on outside tap or Escape |
| **Truncation tooltip** (full text of clipped label) | Hover + keyboard focus | Keyboard-only (focus trigger via AT); see §3 for full rationale |
| **Required-field indicator** (`*`) | Hover | First field on page: inline helper text above the label; subsequent fields: asterisk only — no tooltip needed |

**Dropdown-on-hover is prohibited.** Menus must open on click/tap only. There is no accessible touch equivalent for a hover-triggered dropdown.

**Long press on links can be pre-empted by the OS (HT-07):** On `<a>` elements, the same long-press-to-tooltip pattern applies, but iOS's link-preview/callout sheet or Android's context menu may intercept the gesture first — which platform wins is not something the app controls. Suppress `contextmenu` per §4 as usual, but don't rely on the custom tooltip actually showing on a link; treat it as a best-effort enhancement, not the only path to the information.

If a link needs information beyond its visible label that the OS preview won't show (e.g., app-specific metadata like "last synced 2 hours ago"), also surface it through the visible label itself or a separate, adjacent tappable control (e.g., an info icon next to the link) — don't make the long-press tooltip the sole path to it.

---

## 3. Truncation tooltip on touch

Truncated text (`@patterns/references/truncation-tooltip.md`) shows a tooltip on hover and keyboard focus. On touch, no tooltip is triggered. The accepted position is:

**The full text is assumed to be available elsewhere in the flow.** Touch users are not blocked from the information — they access it via a detail view, record page, or full-screen context on tap.

**Where the assumption holds:**
- List item labels — tapping the row opens a detail view with the untruncated title
- Table cells — the record detail shows the full field value
- Breadcrumb items — navigating to that level shows the full page title
- Tab labels — the tab panel content reflects the full label in a heading

**Where the assumption may fail — examine these cases before shipping:**

| Element | Risk | Mitigation |
| --- | --- | --- |
| Pill / chip label (filter, compound select) | No detail view; pill IS the only representation | Do not truncate pills — shorten the copy instead |
| Column header in data table | Column header has no drill-down | Shorten column header copy; headers should not truncate |
| Card title with no clickable drill-through | Summary card with no tap target | Make the card interactive to expose detail, or shorten the copy |
| Standalone metadata label (e.g., a field on a summary panel) | Field has no other surface | If the field is part of a form or detail section, the full value is visible on focus; if not, shorten the copy |

If a truncated element cannot link to a surface showing the full text, **do not truncate it** — shorten the copy instead. This is the same principle as the never-truncate list in `@patterns/references/truncation-tooltip.md §3`. Shortened copy must stay short once translated — strings commonly expand by 30–40% or more, so validate against the longest target locale, not the source; see `@internationalization`/`@localization`.

---

## 4. Event binding

Use the [Pointer Events API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events) — not separate `mouseenter`/`touchstart` listeners — for consistent handling across mouse, touch, and stylus.

| Desired behavior | Pointer Events API event | Notes |
| --- | --- | --- |
| Enter trigger | `pointerenter` | Replaces `mouseenter`. Fires for all input types, so the hover path runs only when `pointerType === 'mouse'` — on touch it fires just before `pointerdown`, so an unfiltered handler flashes the tooltip on every tap |
| Leave trigger | `pointerleave` | Replaces `mouseleave`. Same `pointerType === 'mouse'` filter — on touch it fires just after `pointerup`, so an unfiltered handler closes a long-press tooltip (§2c) the moment the finger lifts |
| Tap / click | `pointerup` or `click` | `click` is safe and synthetic-event-friendly |
| Long press | `pointerdown` + 500ms timer | Start only for non-mouse pointers. Clear on `pointerup`, `pointercancel`, or `pointermove` > 8px, and suppress the `click` that follows a fired long press. Suppress `contextmenu` only for the touch pointer that triggered it, and block iOS's callout/selection with `-webkit-touch-callout: none` + `-webkit-user-select: none` + `user-select: none` in CSS, since iOS never fires `contextmenu` for a touch long press. On `<a>` elements the OS may pre-empt this before it fires; see §2c HT-07. |
| Hover vs. touch detection | Check `pointerType === 'mouse'` on `pointerenter` and `pointerleave` | Required on every hover-path handler, not only on hybrid devices — touch and pen fire both events around every tap |

**Truncation detection:** `@patterns/references/truncation-tooltip.md §4` checks on `pointerenter` (mouse only) / `focusin`, consistent with this section — a tap must not open a truncation tooltip (§3). The overflow comparison (`scrollWidth > clientWidth`) is unchanged.

---

## 5. Required-field indicator on touch

The `*` required-field indicator shows explanatory tooltip text on hover (desktop). Touch strategy:

- **First required field on the page:** Display the explanation inline, positioned above the field label. This ensures first-time users on touch understand the convention without needing hover.
- **All subsequent required fields:** Show `*` only. The convention is established; inline text on every field would be visually noisy.

---

## 6. Touch target sizing under hover-gated layouts

When a supplemental control is always visible on touch (§2b), its tap target requirements apply in full. A control that is hidden on desktop and revealed on hover is not exempt from target-size rules when it becomes always-visible on mobile.

Apply `@media (any-pointer: coarse)` target-size wrappers per `@responsive-design/references/target-size.md` to all supplemental controls. Row-level action buttons (delete, overflow) that are hover-gated on desktop become tappable inline buttons on mobile and must meet the minimums in `@responsive-design/references/target-size.md`.

---

## Validation checks

| # | Check | Description |
| --- | --- | --- |
| HT-01 | Supplemental-reveal has both a non-hover (touch) path and keyboard/AT parity | Controls hidden behind hover have an equivalent access path on `@media (any-pointer: coarse)` via one of the §2b reveal patterns, **and** every hidden action is also reachable by keyboard/AT — via `:focus-within` for the always-visible pattern, or a visible non-gesture entry point for gesture-based patterns. One check because in practice both land on the same implementation — the always-visible baseline (§2b) satisfies touch and keyboard together — but a gesture-based pattern must satisfy both halves separately; see the accessibility floor in §2b. |
| HT-02 | No dropdown-on-hover | All menu/dropdown triggers are click/tap only |
| HT-03 | Pointer Events API used | No `mouseenter`/`mouseleave` in production interaction code; use `pointerenter`/`pointerleave` |
| HT-04 | State-feedback hover gated | Cosmetic hover styles that would linger as tap state on mobile are wrapped in `@media (hover: hover)` — which still matches hybrids, see §2a |
| HT-05 | No hover-only content without alternative | Every piece of content revealed exclusively by hover has a keyboard (focus) alternative at minimum |
| HT-06 | Truncation assumption verified | Any truncated element without a hover-triggered tooltip has a reachable surface showing the full text; if not, copy is shortened instead — and verified still short in the longest target locale, not just the source |
| HT-07 | Link tooltip treated as best-effort | On `<a>` elements, the long-press tooltip isn't relied on as the only path to supplemental info — it's also reachable via the visible label or an adjacent non-link control, since the OS preview/menu can pre-empt the custom tooltip |
| HT-08 | Long-press timing and cancellation correct | Long press uses `pointerdown` + ~500ms timer per §4, started only for non-mouse pointers and cleared on `pointerup`, `pointercancel`, or `pointermove` > 8px; the `click` that follows a fired long press is suppressed so the row's primary action doesn't also run; `contextmenu` is suppressed only for the touch pointer that triggered it, and `-webkit-touch-callout: none` + `-webkit-user-select: none` + `user-select: none` block iOS's own callout/selection — applies wherever a long press is used, whether §2b's long-press → menu or §2c's long-press tooltip |
| HT-09 | Swipe doesn't break vertical scroll | The swiping element has `touch-action: pan-y` *and* a directional threshold before the gesture takes effect — neither alone is reliable. Applies wherever a horizontal swipe is used, whether §2b's swipe-to-reveal or a gallery swipe |

---

## Resolution Guidance

### HT-04: Cosmetic hover not gated to hover-capable devices

Move the `:hover` selector inside `@media (hover: hover)`, per §2a. The fix is the same regardless of which element or class carries the rule.

### HT-06: Truncated element with no reachable full text

Per §3's never-truncate list: shorten the source copy so the full label fits. There is no CSS or markup fix that keeps the truncation on a pill or badge.

### HT-07: Long-press tooltip applied to a link

The fix per §2c is structural, not just a different attribute: give the link a **sibling** info control, not a child of it. An interactive element nested inside an `<a>` is invalid HTML regardless of the long-press issue — tap and keyboard activation become ambiguous, and assistive tech announces the nesting inconsistently. Attach the tooltip through this skill's shared mechanism (`@components/references/tooltip.md`), not a bespoke `data-tooltip` attribute, so placement and ARIA stay consistent with every other tooltip.

### HT-08: Long press with no cancellation or `contextmenu` suppression

A long press should open the menu without the gesture also doing anything else: scrolling or dragging shouldn't trigger it, the row's primary action shouldn't fire underneath it, and the OS context menu or iOS text-selection callout shouldn't compete with it. Mouse input shouldn't reach it at all — this is a touch pattern.

Keep any suppression scoped to that one gesture. Suppression that outlives it is the common failure: it swallows a later tap or keyboard activation, which breaks keyboard operability (WCAG 2.1.1). Note that iOS emits no trailing click, and fires no `contextmenu` for a touch long press — its callout is blocked in CSS instead.

### HT-09: Swipe-to-reveal captures vertical scroll

Set `touch-action: pan-y` on the swiping element. Without it the browser decides for itself whether the touch is a page scroll, and cancels the gesture before any JS can tell a swipe from a scroll — so direction-detection logic alone can't fix this.

The gesture should take effect only once the movement is clearly horizontal, and vertical scrolling must still work normally when it isn't.
