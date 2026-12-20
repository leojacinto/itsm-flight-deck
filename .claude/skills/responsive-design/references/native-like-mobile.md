# Native-Like Mobile Behavior

Patterns that make ServiceNow pages feel like native mobile apps rather than desktop web pages scaled down. Covers: above-the-fold content priority, one-handed reach zones, image gallery interactions, and iOS Safari–specific cautions.

---

## Above-the-fold priority

The primary CTA (call to action) must be visible without scrolling. On mobile, the viewport is short — anything below the fold requires a conscious decision to scroll.

**Rule:** Place the primary action in the **lower half** of the visible screen.

```
┌──────────────────────┐  ← top of viewport
│  Header / nav        │
│                      │
│  Supporting content  │  ← upper half: context, data, summary
│                      │
├──────────────────────┤  ← midpoint
│                      │
│  Primary CTA         │  ← lower half: the most important action
│                      │
└──────────────────────┘  ← bottom of viewport
```

If the primary action requires scrolling to reach, restructure the layout — move it up, or pin it to the bottom with `flex-shrink: 0` in the `.screen-actions` slot.


A `position: fixed` collapsible bottom bar (see `@responsive-design/references/reflow.md`) sits on the same edge, so `.screen-actions` — the last element in the flex column — has to reserve room for it, and release that room again at ≥640px once the bar is back in normal flow.

---

## One-handed reach zones

Most users hold their phone with one hand and operate it with their thumb. The thumb's comfortable reach covers the bottom ~60% of the screen. The top corners are the hardest to reach.

**Rule:** Place primary interactive elements in the bottom 60% of the screen.

```
┌──────────────────────┐
│ ✗  Hard to reach     │  ← top 40%: secondary info, back buttons, status
│    (top corners      │
│    especially)       │
├──────────────────────┤  ← 40% mark
│                      │
│ ✓  Comfortable       │  ← bottom 60%: primary actions, tabs, main input
│    thumb zone        │
│                      │
└──────────────────────┘
```

Do not place the most important action at the top of the page for visual hierarchy reasons — on mobile, vertical position also communicates reachability. A prominent action at the top is hard to tap.

---

## Image gallery behavior

When a page includes multiple images that function as a gallery:

| Interaction         | Required behavior                                                        |
| ------------------- | ------------------------------------------------------------------------ |
| Swipe               | Swipe gesture moves to the previous or next image                        |
| Tap to expand       | Tapping an image opens it full-screen with a visible close button        |
| Navigate full-screen | While in full-screen, the user can navigate to the previous/next image   |
| Close              | A clearly visible close button exits full-screen                          |
| Keyboard / non-gesture | Each image is a focusable control that opens full-screen, and previous/next are reachable without swiping — swipe is an enhancement, never the only path (WCAG 2.5.1) |

**Swipe implementation:** follow `@patterns/references/hover-touch.md` — Pointer Events (§4) and the `touch-action: pan-y` requirement (HT-09), without which the browser cancels the gesture before the swipe can be recognised.

**Full-screen overlay:** use `<aiux-modal>` (see `@components/references/modal.md`) rather than a hand-built `<div role="dialog" aria-modal="true">`. `aria-modal` on a plain `div` only tells assistive tech the rest of the page is inert — it does not trap `Tab` focus inside the overlay, close on Escape, or return focus to the image that opened it, all of which `<aiux-modal>` (or a native `<dialog>` opened with `showModal()`) handles. The overlay needs a close control and previous/next navigation, each meeting the 48×48px minimum (see `@responsive-design/references/target-size.md`).

---

## iOS-specific cautions

iOS Safari can visually compress certain form controls in ways that are not obvious from desktop testing. Explicitly check these elements on an iPhone:

| Control type            | What to test                                              |
| ----------------------- | --------------------------------------------------------- |
| `<select>` inputs       | Verify the element maintains its intended height           |
| Quantity controls       | Increment/decrement buttons must not be vertically squashed |
| Variant controls        | Size pickers and color swatches must show at intended size |

When these elements appear squashed on iOS, add `min-height: 48px` under `@media (any-pointer: coarse)` to the control's own class — not to the element type, which would hit every such control on the page.

---

## Validation Checks

### Above-the-fold checks

| #     | Check                                    | Description                                                                         |
| ----- | ---------------------------------------- | ----------------------------------------------------------------------------------- |
| NF-01 | Primary CTA visible without scrolling    | The most important action is in the viewport without any scroll on a 375×667px screen |
| NF-02 | Primary CTA in lower half of screen     | CTA sits below the midpoint of the visible viewport                                 |
| NF-03 | Pinned action has safe area padding      | `.screen-actions` uses `padding-bottom: calc(env(safe-area-inset-bottom) + Xpx)` — or, when a fixed bottom bar is also present, that same value plus the bar's height, so its own base padding isn't lost. At ≥640px it drops the bar-height portion, per `@responsive-design/references/reflow.md` |

### Reach zone checks

| #     | Check                                    | Description                                                                         |
| ----- | ---------------------------------------- | ----------------------------------------------------------------------------------- |
| NR-01 | Primary actions in bottom 60%            | Most important interactive elements are NOT in the top 40% of the screen            |
| NR-02 | No primary action in top corners         | Destructive or primary actions are not placed in top-left or top-right corners      |

### Gallery checks

| #     | Check                                    | Description                                                                         |
| ----- | ---------------------------------------- | ----------------------------------------------------------------------------------- |
| NG-01 | Swipe navigation present                 | Multi-image gallery supports swipe to advance between images                        |
| NG-02 | Tap opens full-screen                    | Tapping an image opens a full-screen view                                           |
| NG-03 | Full-screen has close button             | Full-screen overlay has a clearly visible close control                             |
| NG-04 | Full-screen has prev/next navigation     | While full-screen, the user can navigate to adjacent images                         |
| NG-05 | Gallery controls are tappable           | Close, prev, next controls meet the 48×48px minimum (see `@responsive-design/references/target-size.md`) |
| NG-06 | Gallery works without a gesture          | Each image is a focusable control that opens full-screen, and previous/next are operable by click and by keyboard — swipe is additive only (WCAG 2.5.1, 2.1.1) |

### iOS caution checks

| #     | Check                                    | Description                                                                         |
| ----- | ---------------------------------------- | ----------------------------------------------------------------------------------- |
| NI-01 | `<select>` not squashed on iOS           | `min-height: 48px` under `@media (any-pointer: coarse)` is scoped to the control's own class, not to a bare `select` selector |
| NI-02 | Quantity controls not squashed on iOS    | Increment/decrement controls have explicit `min-height: 48px` under `@media (any-pointer: coarse)` |
| NI-03 | Variant controls not squashed on iOS     | Size/color pickers have explicit `min-height: 48px` under `@media (any-pointer: coarse)` |

---

## Resolution Guidance

### NF-01 / NF-02: Primary action below the fold or in the upper half

Move the primary action to the `.screen-actions` slot at the bottom of the flex column, or restructure so the action appears in the lower half of the initial viewport:

```html
<div class="screen">
  <nav class="screen-nav">...</nav>
  <main class="screen-body">
    <!-- supporting content -->
  </main>
  <div class="screen-actions">
    <!-- primary CTA here — always visible, never scrolled to -->
    <button class="aiux-btn aiux-btn-primary">Confirm</button>
  </div>
</div>
```

```css
.screen-actions {
  flex-shrink: 0;
  padding: 16px;
  padding-bottom: calc(env(safe-area-inset-bottom) + 16px);
}
```

### NG-01: No swipe support on gallery

Add swipe **on top of** the existing controls, never as a replacement. Swipe is a path-based gesture, so WCAG 2.5.1 requires a single-pointer alternative — keep visible previous/next controls, and keep the thumbnail a focusable control rather than a bare image with a click handler, or keyboard users lose the gallery entirely.

### NI-01: `<select>` squashed on iOS Safari

iOS's default styling can compress a `select`'s height below 48px. Add `min-height: 48px` under `@media (any-pointer: coarse)` to the control's own class (see `@components/references/select.md`) — not a bare `select` selector, which would hit every select on the page.
