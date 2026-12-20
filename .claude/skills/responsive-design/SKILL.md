---
name: responsive-design
description: "Mobile-foundation rules for ServiceNow pages viewed in phone, tablet, and desktop browsers. Use when the task involves viewport height, breakpoints and reflow, touch target size, or safe-area insets (notch, home indicator, landscape)."
metadata:
  author: servicenow
  version: '2.0.0'
compatibility: Works with Claude Code, Cursor, VS Code Copilot, Windsurf, Gemini CLI, and other Agent Skills-compatible tools
license: MIT
---

# Responsive Design

Router for the mobile-foundation patterns. ServiceNow web pages are opened in both mobile browsers (Safari on iOS, Chrome on Android) and desktop browsers — every page MUST adapt across viewport widths from 320px to 1280px+. This skill carries no rules of its own; it delegates to four pattern files that own the rules.

---

## When to use this skill

Load this skill when the task touches one of the four pattern domains below. It is a specialist under `aiux-build` and `design-knowledge`, which decide when a page or layout is being built and load this skill when it applies. Triggers include:

- The prompt mentions **mobile, tablet, responsive, viewport, breakpoint, reflow, touch target, safe area, 320px, screen anatomy,** or **landscape**.
- A composition or component spec references mobile responsive behavior.
- The user asks about viewport height, breakpoints, touch target size, one-handed reach, or system-UI safe areas.

The triggers above govern standalone discovery only. Building a page, screen, or layout is not by itself a standalone trigger.

**When a parent skill loads this one — for example `aiux-build`, which loads it before writing any HTML or CSS on every BUILD/EDIT task — the triggers are already satisfied. Load all four pattern files, then apply each by level:**

- **Everywhere (widgets, regions, pages):** `target-size.md`, mobile-first breakpoints from `reflow.md`, and `native-like-mobile.md`. Apply `safe-areas.md` insets only on containers that touch a screen edge.
- **Top-level screen/page that owns the viewport only:** the `.screen` shell, the `100dvh` lock, the single `.screen-body` scroll container, the collapsible bottom bar, and the landscape shell rules from `reflow.md`.
- **Widgets (e.g. `AIUXWidgetElement`) and pages rendered inside the app shell:** do not lock to `100dvh`, and add no inner scroll region except an overflowing list wrapped in `<fade-scroll>` (`reflow.md` § Nested scroll exception). Otherwise size to content and let the host scroll, so there is no other nested scroll (`@accessibility/references/reflow-guide.md` §3) and no overflow by the shell header height.

---

## MANDATORY: load all four pattern files

This skill owns and loads its four pattern files directly — not trigger-gated like the general pattern index in `@patterns/SKILL.md`.

| Pattern file                       | One-line rule                                                                                                             |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `references/target-size.md`         | Minimum 48×48px tap area on any touch-capable device (`any-pointer: coarse`), padding-based hit expansion, exemption for fine-pointer-only desktops |
| `references/reflow.md`              | `100dvh` viewport height, flex-column screen shell, mobile-first breakpoints, collapsible bottom bar |
| `references/safe-areas.md`          | `env(safe-area-inset-*)` insets on screen-edge containers — notch / Dynamic Island / home indicator / gesture nav          |
| `references/native-like-mobile.md`  | Above-the-fold priority, one-handed reach zones, image gallery interactions, iOS Safari cautions                           |

`@patterns/SKILL.md` points here from its "Mobile-foundation patterns" section for discoverability from that index; this table is the source of truth.

NEVER skip a pattern because the prompt does not explicitly request it. The four together define the mobile-foundation surface; partial application produces broken layouts.

---

## Scope boundary

This router covers the mobile-foundation surface only. It does NOT cover:

- **WCAG 1.4.10 Reflow at 320px / 400% zoom** — owned by `@accessibility/SKILL.md` and its `references/reflow-guide.md` (required for every output).
- **Component-specific responsive rules** — each component sheet's `§ Responsive` section, e.g., `@components/references/button.md`.
- **Composition assembly rules** — each composition spec, e.g., `@compositions/references/dialog-spec.md`.
- **AIUX widget exceptions** (fixed-size icon and avatar containers) — owned by `@aiux-build/references/widget/component-patterns.md` (separate `skills/aiux/` plugin).
- **Animations and transitions** — owned by `@motion/SKILL.md`.
- **Hover-dependent interaction behavior** (state feedback, supplemental reveal, disclosure triggers on touch/hybrid devices) — owned by `@patterns/references/hover-touch.md`, trigger-gated in `@patterns/SKILL.md`'s Trigger Index.
- **Scroll lock** — deferred until a device-detection mechanism exists.

---

## Conflict resolution

If the user's prompt contradicts a rule in any of the four patterns, follow the rule and explain why. The pattern rules encode platform-level constraints (iOS Safari behavior, WCAG, Material / Apple HIG minimums, ServiceNow mobile UX standards) that a single prompt cannot override. State the conflict, name the pattern file, and propose an alternative that satisfies both intents.
