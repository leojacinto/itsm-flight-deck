# Safe Areas

System UI (iOS notch / Dynamic Island / home indicator, Android display cutout / gesture navigation bar) overlaps the visible viewport. Interactive content placed under those regions is unreachable. Use `env(safe-area-inset-*)` to inset content away from system chrome.

**Dependency:** `env(safe-area-inset-*)` only returns non-zero values once the viewport meta tag carries `viewport-fit=cover`.

---

## The four insets

| Inset                          | Non-zero when                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------ |
| `env(safe-area-inset-top)`     | iOS portrait (notch / Dynamic Island)                                          |
| `env(safe-area-inset-bottom)`  | iOS (home indicator) and Android 9+ in Chrome (gesture navigation bar)         |
| `env(safe-area-inset-left)`    | iOS landscape (left edge clears the notch)                                     |
| `env(safe-area-inset-right)`   | iOS landscape (right edge clears the notch)                                    |

Left and right insets are zero in portrait on iPhone but non-zero in landscape — don't assume they're always zero just because portrait looks fine.

---

## Apply to screen-edge containers

Any container that touches a viewport edge MUST inset toward the safe area.

Each edge has exactly one owner — never pad the same edge on both `.screen` and one of its children, or the system-chrome gap doubles.

When a `position: fixed` bottom tab bar is used, whichever element is last in the flex column (`.screen-actions` if present, else `.screen-body`) MUST also reserve room — `padding-bottom: calc(env(safe-area-inset-bottom) + var(--tab-bar-height))` — or the last content item is clipped. This isn't a double inset: it's reserving space behind a sibling that's escaped normal flow, not re-padding an edge `.screen` already owns.

For pinned actions inside the body that sit above the keyboard or tab bar, see `@responsive-design/references/native-like-mobile.md`.

---

## Cross-platform

iOS devices may include a notch, Dynamic Island, and/or home indicator. Android devices may include a display cutout and gesture navigation bar (Android 9+ in Chrome). `env(safe-area-inset-*)` handles all variants — NEVER branch by user agent.

---

## NEVER apply insets to

| Element                                | Why                                                                                |
| -------------------------------------- | ---------------------------------------------------------------------------------- |
| Decorative backgrounds                 | The background should bleed under the system bar — insetting leaves a visible gap |
| Full-bleed images / hero banners       | The image is the canvas, not the content; clipping it under the bar is intentional |
| Hardcoded values (`padding-top: 44px`) | Inset values vary by device and orientation — only `env()` adapts                  |

The rule: inset **interactive content**, not the visual surface behind it.

---

## Validation Checks

**Scope.** SA-01 to SA-04 apply only to a top-level screen or page that owns the viewport and its `.screen` shell. A widget or a page inside the app shell insets only a container that itself touches a screen edge. SA-05 and SA-06 apply everywhere.

### Inset application checks

| #     | Check                                       | Description                                                                                                |
| ----- | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| SA-01 | Top inset owned once, by `.screen-nav`      | `.screen-nav` applies `env(safe-area-inset-top)` to its `padding-top` — alone, or inside `calc()` when it has its own base padding to preserve; `.screen` does NOT also pad its own top |
| SA-02 | Bottom inset owned once, by the bottom container | The container actually at the bottom of the flex column (`.screen-actions` if present, else `.screen-body`) uses `padding-bottom: env(safe-area-inset-bottom)`; `.screen` does NOT also pad its own bottom. A fixed `.tab-bar`/`.screen-bottom-bar` adds its own bottom and inline insets separately, per § Apply to screen-edge containers above, and can coexist with `.screen-actions` (see `@responsive-design/references/native-like-mobile.md`) |
| SA-03 | Left/right insets owned once, by `.screen`  | `.screen` uses `padding-inline: env(safe-area-inset-left) env(safe-area-inset-right)`; normal-flow children don't repeat it. A `position: fixed` tab bar is the exception — it sets its own, since fixed positioning escapes `.screen`'s padding. At ≥640px the collapsible bar returns to normal flow and resets `padding-inline: 0`, handing the inline insets back to `.screen` |
| SA-04 | Fixed tab bar pairs with reserved space     | Whichever element is last in the flex column (`.screen-actions` if present, else `.screen-body`) has `padding-bottom: calc(env(safe-area-inset-bottom) + Xpx)` matching the tab-bar height — reserving space behind a fixed sibling, not re-padding an edge `.screen` already owns |

### Forbidden patterns

| #     | Check                                       | Description                                                                            |
| ----- | ------------------------------------------- | -------------------------------------------------------------------------------------- |
| SA-05 | No hardcoded inset values                   | No `padding-top: 44px` or similar — MUST use `env(safe-area-inset-*)`                  |
| SA-06 | No insets on decorative backgrounds         | Background images and full-bleed surfaces do NOT receive `env(safe-area-inset-*)`      |

---

## Resolution Guidance

### SA-01: Missing top inset on `.screen-nav`

```css
/* Before — content clips behind the iPhone notch */
.screen-nav {
  padding: 12px 16px;
}

/* After — top inset is .screen-nav's own job; left/right come from
   .screen's padding-inline already, not duplicated here */
.screen-nav {
  padding-top: calc(env(safe-area-inset-top) + 12px);
  padding-inline: 16px;
  padding-bottom: 12px;
}
```

### SA-05: Hardcoded inset value

```css
/* Before — fixed value does not adapt to device or orientation */
.screen-nav {
  padding-top: 44px;   /* iOS-only assumption; fails on Android and in landscape */
}

/* After */
.screen-nav {
  padding-top: env(safe-area-inset-top);
}
```

### SA-06: Insets applied to a decorative background

```css
/* Before — leaves a visible gap above the image */
.hero-banner {
  background-image: url('/hero.jpg');
  padding-top: env(safe-area-inset-top);   /* WRONG — pushes the canvas down */
}

/* After — background bleeds under the bar; inner content is inset */
.hero-banner {
  background-image: url('/hero.jpg');
  /* no inset on the surface itself */
}
.hero-banner__content {
  padding-top: env(safe-area-inset-top);   /* inset the text/buttons, not the canvas */
}
```
