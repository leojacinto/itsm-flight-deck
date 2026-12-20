# Touch Target Size

Minimum tap area requirements for interactive elements on mobile and tablet viewports. Applies to all interactive elements when the output will be opened in a mobile browser.

---

## Minimum size

The minimum applies by **input type**, not viewport width: any device with a touchscreen (`any-pointer: coarse`) must meet it, including tablets at viewports wider than 639px. Width alone under-covers touch tablets (768–1366px) and over-covers small desktop windows on machines with no touchscreen at all. See [Desktop exemption](#desktop-exemption) below for the exact media query.

Every interactive element on a touch-capable device must satisfy:

```css
min-height: 48px;   /* always — vertical tap area */
min-width:  48px;   /* default — horizontal tap area */
```

48px satisfies both Apple HIG (44px minimum) and Material Design 3 (48px minimum). Use 48px — never 44px. **Height is non-negotiable. Width has a permitted exception for paired narrow targets — see the next section.**

The 48px `min-height`/`min-width` declarations in this file are shown bare except under [Desktop exemption](#desktop-exemption) below; in generated code they go inside that `@media (any-pointer: coarse)` wrapper. Everything else here — pill shape, spacing, `user-select` — applies at every pointer type.

**Units:** Use `px` for touch target minimums, and for spacing/padding/dimensions near them (gaps, chip padding, bar heights) — same physical-measurement rationale. Typography and layout widths that must scale with the user's font size or zoom still use relative units (`rem`, `%`, `clamp()`).

**Expand via padding, not visual size.** The tap area must be 48px — the visual element can be smaller. Use padding to extend the hit area:

```css
/* 48px tap area; the icon inside can be smaller */
.icon-button {
  min-height: 48px;
  min-width: 48px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
```

---

## Narrow-width exception for paired small targets

When two or more narrow icon-only buttons sit adjacent in a tight horizontal cluster (toolbar icon row, stepper `+`/`−`, chip dismiss, tab close), the **width** minimum may relax to `24px`. The **48px height** floor still applies.

```css
.icon-button--paired {
  min-height: 48px;
  min-width:  24px;   /* narrow tap area, vertical room preserved */
}
```

This exception is permitted only when **all** of the following hold:

1. The visible shape is narrow — a small, icon-only circular or square button with no text label
2. The adjacent-target spacing from §TS-03 is maintained (≥ 4px gap)
3. The button is part of a paired cluster — not a standalone primary action

Buttons with text labels remain at 48px width minimum — the label needs the horizontal room.

**Why asymmetric?** In horizontal icon-button rows, two 48×48 tap areas with the 4px gap take 100px (48 + 4 + 48). At narrow viewports this dominates the toolbar. Reducing width to 24px brings the cluster to 52px (24 + 4 + 24) — about half — while preserving the vertical room a thumb needs for accurate tapping. A 24×48 target still clears WCAG 2.5.8 (Target Size (Minimum), Level AA), whose baseline is 24×24 CSS pixels.

---

## Spacing between targets

Adjacent touch targets must have at least 4px of space between them. Touching targets can cause accidental taps.

```css
.action-row {
  display: flex;
  gap: 4px;   /* minimum between interactive elements */
}
```

---

## Pill and chip shapes

Filter chips, tags, and badges are pill-shaped. The radius must always adapt to content width.

The 48px minimum applies only to **interactive** chips (filter, input, dismissible) — they are touch targets. Non-interactive badges and tags keep the `9999px` shape rule but not the 48px minimum height.

```css
/* CORRECT — interactive chip: pill adapts to content, 48px touch target */
.chip {
  min-height: 48px;
  padding-inline: 16px;
  border-radius: 9999px;    /* always a pill, never a fixed circle */
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
}
```

**Never use a fixed `border-radius` equal to half the height.** On an element exactly as wide as it is tall (48×48px), `border-radius: 24px` renders a circle — fine for an icon-only button, wrong for anything with a text label. On a wider pill the same radius renders the same rounded shape as `9999px` would, so the real risk isn't "always a circle" — it's that a fixed half-height radius stops adapting if the element's width ever does shrink to match its height (e.g. the label is later removed or the content changes). Use `9999px` so the shape is correct regardless of what the width ends up being.

```css
/* WRONG — stops adapting if width ever matches height */
.chip {
  min-height: 48px;
  border-radius: 24px;   /* fixed radius — only correct if width also ends up 48px */
}
```

**Width must be content-driven.** Set `padding-inline` for the tap area, not a fixed `width` or `min-width` as the only width constraint.

---

## Text selection prevention

On mobile, long-press triggers text selection. controls (buttons and tabs) must suppress this behavior:

```css
button,
[role="tab"],
[role="button"] {
  -webkit-user-select: none;
  user-select: none;
}
```

Apply to real controls only. Never put `user-select: none` on `label`, `nav`, or any other ancestor of an `<input>`, `<textarea>`, or `[contenteditable]` — WebKit inherits it, and iOS Safari inputs under it can fail to take focus or allow caret and selection. Leaving containers selectable also keeps nav and label text copyable on desktop. Where a long press is also a gesture (see `@patterns/references/hover-touch.md` HT-08), pair this with `-webkit-touch-callout: none` — iOS fires no `contextmenu` for touch, so JS cannot suppress its callout.

---

## Desktop exemption

The 48px minimum applies only under `@media (any-pointer: coarse)` — the same gate `@patterns/references/hover-touch.md` §1 (HT-D5) uses for supplemental controls. Nothing outside that query sets it, so no release step is needed:

```css
/* Enforce minimum on any touch-capable device, at any viewport width */
@media (any-pointer: coarse) {
  .action-button {
    min-height: 48px;
    min-width: 48px;
  }
}
```

A mouse-and-trackpad-only desktop has pointer precision touch lacks, so it's never gated to begin with. A touch tablet in a wide viewport does not get an exemption just because it crosses 640px — the query is about pointer type, not viewport width.

---

## Anatomy

```
┌────────────────────────────┐  ← tap area: min 48px tall
│   ┌──────────────────┐     │
│   │  [icon / label]  │     │  ← visual element (may be smaller)
│   └──────────────────┘     │
└────────────────────────────┘
     ↑ padding fills the gap between visual and tap area
```

For pill-shaped controls:

```
      ←── padding-inline ──→
┌─────────────────────────────┐  ← min-height: 48px
│    Filter label              │  ← border-radius: 9999px
└─────────────────────────────┘
  width driven by content — not fixed
```

---

## Validation Checks

### Size checks

| #     | Check                                   | Description                                                                                       |
| ----- | --------------------------------------- | ------------------------------------------------------------------------------------------------- |
| TS-01 | Minimum 48px height on touch devices    | Interactive elements have `min-height: 48px` under `(any-pointer: coarse)`. Height is non-negotiable. |
| TS-02 | Default 48px width on touch devices     | Interactive elements have `min-width: 48px` under `(any-pointer: coarse)` unless TS-05 applies     |
| TS-03 | At least 4px between adjacent targets   | Adjacent interactive elements have `gap: 4px` or equivalent spacing                               |
| TS-04 | Tap area via padding, not visual size   | Hit area expanded with `padding` or `min-height/min-width`, not by enlarging the visual element   |
| TS-05 | Narrow-width for paired icon-only       | `min-width: 24px` permitted when (1) button is icon-only narrow shape, (2) part of an adjacent cluster of ≥2 narrow targets, (3) §TS-03 spacing maintained |
| TS-06 | Minimum not applied outside touch devices | In generated code, `min-height`/`min-width: 48px` sits inside `@media (any-pointer: coarse)` — no separate release rule outside it |

### Unit checks

| #     | Check                                   | Description                                                                                       |
| ----- | --------------------------------------- | ------------------------------------------------------------------------------------------------- |
| TU-01 | `px` for touch target minimums         | `min-height` and `min-width` for touch targets use `px`, not `rem` or `%`                        |
| TU-02 | Relative units for typography and fluid widths | Typography and layout widths that must scale with the user's font size or zoom use `rem`, `%`, or `clamp()` — not `px`. Fixed `px` spacing near touch targets (gaps, padding, bar heights) is fine, same physical-measurement rationale as TU-01. **Exception:** AIUX widget icon/avatar containers may use fixed `px` dimensions by design — see `@aiux-build/references/widget/component-patterns.md`. |

### Pill / chip checks

| #     | Check                                   | Description                                                                                       |
| ----- | --------------------------------------- | ------------------------------------------------------------------------------------------------- |
| TP-01 | `border-radius: 9999px` on pills        | Pill-shaped elements use `9999px`, not a fixed value equal to half the element height             |
| TP-02 | Width is content-driven on pills        | Width set via `padding-inline`, not a fixed `width` that prevents the shape from adapting        |
| TP-03 | Long-press selection suppressed on controls | Buttons and tabs (`button`, `[role="tab"]`, `[role="button"]`) use `-webkit-user-select: none` + `user-select: none` (iOS Safari honors only the prefixed property), plus `-webkit-touch-callout: none` where a long press is also a gesture — iOS fires no `contextmenu` for touch, so JS alone cannot suppress its callout. Never on `label`, `nav`, or an ancestor of an editable field |

---

## Resolution Guidance

### TS-01 / TS-02: Interactive element below 48px

```css
/* Before — too small for touch */
.icon-btn {
  width: 24px;
  height: 24px;
}

/* After — tap area is 48px; the icon inside stays visually 24px.
   Note: `min-width`/`min-height` win over a smaller `width`/`height` on the
   same element, so don't set both to different values here — size the icon
   child instead, or pad an icon sized naturally for 24px up to 48px. */
.icon-btn {
  min-height: 48px;
  min-width: 48px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.icon-btn svg {
  width: 24px;   /* visual icon size lives on the child */
  height: 24px;
}
```

### TS-05: Two adjacent icon buttons each 48px wide collide visually

```css
/* Before — toolbar of 3 icon buttons consumes 48*3 + 4*2 = 152px */
.toolbar-icon-btn {
  min-height: 48px;
  min-width:  48px;
}

/* After — narrow-width exception, 24*3 + 4*2 = 80px */
.toolbar-icon-btn {
  min-height: 48px;
  min-width:  24px;
}
.toolbar { display: flex; gap: 4px; }  /* §TS-03 spacing preserved */
```

### TP-01: Fixed circle radius on pill

```css
/* Before — stops adapting if width ever matches height */
.chip {
  height: 48px;
  border-radius: 24px;   /* fixed radius — only correct if width also ends up 48px */
}

/* After — always a pill regardless of content */
.chip {
  min-height: 48px;
  padding-inline: 16px;
  border-radius: 9999px;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
}
```

### TP-03: Long-press selects UI text

```css
/* Before — long-press selects button label as text */
button { /* no user-select */ }

/* After — long-press triggers the action, not text selection.
   Add -webkit-touch-callout: none too where the long press is itself
   a gesture; iOS fires no contextmenu for touch, so JS can't stop its callout */
button,
[role="tab"],
[role="button"] {
  -webkit-user-select: none;
  user-select: none;
}
```
