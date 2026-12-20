# AGENTS.md

Guidance for AI coding agents working in **ITSM Flight Deck** — a **standalone** AIUX (Lux) application.

## Start Here

Use `AGENTS.md` as the canonical guidance file for coding agents such as Claude Code, Gemini CLI, Codex, Cascade, and other repository-aware assistants. Tool-specific files such as `CLAUDE.md` and `GEMINI.md` should point back here instead of duplicating project rules.

## Mandatory UI Edit Checklist

For any request that involves building or updating UI:

1. Invoke the `ui-discovery` skill first — before writing code or making a plan.
2. Evaluate reusable components and instance widgets together. If a candidate exists, use the best match and proceed without asking for confirmation.

Use the ServiceNow AIUX skills before changing app code:

- `ui-discovery` — see Mandatory UI Edit Checklist above
- `aiux:aiux-build` for pages, routes, layouts, widgets, server scripts, `AIUXElement` lifecycle/decorators/loaders/context patterns, and deploy pipeline work
- `horizon-design-knowledge:design-knowledge` for UI generation and design standards
- `accessibility:accessibility` for accessibility audits and fixes

The ServiceNow agent packs are declared in `package.json` dev dependencies, so they install with the project. A `postinstall` script copies the packs' skills from `node_modules/@servicenow/agent-pack-*` into `.claude/skills` automatically on every `pnpm install`. Run `pnpm agent:skills` to force a re-copy.

Keep `.claude/skills/` and the `.agents/skills` link out of `.gitignore`: some coding agents block reads of Git-ignored files, including skill references.

---

## Hard-Won Gotchas — Read Before Building

These cost real debugging time in this project. They are not in the skill docs.

### 1. An import that builds clean can still break the page at runtime

`aiux-components-*` subpaths are **externalised** by the SSR isolate bundler (mapped to `globalThis.__aiuxCore` et al), not inlined. The build therefore **never validates that the subpath exists**. A typo or a non-existent component resolves to nothing in the browser, the page module fails to load, and you get a blank page with a clean build.

This happened here with `@servicenow/aiux/aiux-components-empty-state-content` — there is no `components/empty-state-content` in the package.

**Rule:** before importing `@servicenow/aiux/aiux-components-<x>`, verify `node_modules/@servicenow/aiux/components/<x>/package.json` exists.

```bash
ls node_modules/@servicenow/aiux/components/
```

The real list is: ai-filter-assist, ainh-gateway, angular, announcement-banner, attachment, catalog, chat, code-editor, condition-builder, config-editor, config-editor-iframe-modal, config-editor-props-pane, controls, core, dashboard-config, dashboard-layout, document-viewer, glide-widgets, guidance-modal, guided-tour, help-assistant, help-panel, home, icon, layout, layout-renderer, list, live-region, nacm, nav, notification-container, page-alert, pagination, playbook, record, score, search-combobox, stepper, visual-board, widget-loader.

There is **no** `empty-state`, `now-greeting`, or `info-badge` package. Write plain markup instead.

### 2. `Could not resolve import "#context"` — the cause is the `aiux-services` barrel

Symptom:

```
isolate bundle failed for page "home/page":
Could not resolve import "#context" from node_modules/@servicenow/aiux/core/observability/logger.js
```

**The cause is not `getLogger`.** Avoiding `getLogger` does not fix it, and patching `node_modules` is undone by the next install.

Actual chain:

```
import {i18n} from '@servicenow/aiux/aiux-services'   ← barrel
  └─ services/src/index.js re-exports locationService
       └─ location-service.js imports createLogger from '@servicenow/aiux/aiux-observability'
            └─ core/observability/logger.js imports '#context' / '#processor'
```

Why it fails: `#context` and `#processor` are Node `imports`-field **private subpath aliases** declared in `core/observability/package.json`. The isolate bundler resolves non-package dirs with `@rollup/plugin-node-resolve`, which has **no `imports`-field support at all**. `SN_PACKAGE_DIRS` (in `core/commons/build-isolate-bundle.js`) is `['components','directives','controllers','mixins','libraries']` — `core/` and `services/` are **not** in it, so `services/` source gets inlined and drags observability in. `aiux-components-core` is externalised, so importing `AIUXElement` is safe.

**Fix — import the leaf module, not the barrel:**

```js
// Breaks the SSR build:
import {i18n} from '@servicenow/aiux/aiux-services';

// Works — services/src/i18n.js has zero imports:
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
```

Tradeoff to accept knowingly: the build's translation extractor matches the specifier `@servicenow/aiux-services`, so a leaf import may skip string extraction. `getMessage()` still returns the English fallback via the shared `__WIDGET_MESSAGES__` global, so this degrades translations rather than breaking UI.

### 3. Import d3 statically, never with `await import('d3')`

A dynamic `import('d3')` inside a client-only lifecycle hook looks like the
SSR-safe choice, and it **builds clean** — but it leaves a bare `'d3'`
specifier in the browser bundle that the platform module loader cannot
resolve. The promise rejects inside `firstUpdated`, the chart never draws, and
there is no visible error: the page renders, the surrounding tiles populate,
and only the charts are missing. That is exactly what happened here to all
three D3 charts at once while the non-d3 count-up component worked fine.

```js
// Builds, then silently never draws in the browser:
this.#d3 = await import('d3');

// Correct — Rollup bundles d3 into the page chunk:
import * as d3 from 'd3';
```

Static import is SSR-safe because d3 touches no DOM at module scope
(`d3-timer` guards `window`/`performance` with `typeof` checks). The real SSR
rule is narrower than "never import d3 at module scope": **never *use* d3
during `render()`/`loader()`**. Keep drawing in `firstUpdated`/`updated`
behind `if (isServer) return;` and emit a static `<svg>` shell from `render()`.

Diagnostic: if a chart is missing but its sibling non-d3 component works, the
d3 module specifier is the first thing to check — not the data.

### 4. Do not fetch from a page `loader()` on this pairing

`loader()` runs inside the SSR isolate. Absolute-URL `fetch` with `getHeaders(ctx)` is fragile there, and because loaders wrap failures in `Promise.allSettled`, a total failure looks identical to "no data" — you get an empty state and no error. That is a silent-wrong-answer failure mode.

**Rule:** keep `loader()` to cheap, non-network values (e.g. `{basePath: ctx.basePath}`). Fetch client-side in `firstUpdated()` behind `if (isServer) return;` using `aiuxFetch` on relative URLs, with explicit loading/error/empty states.

### 5. Prefer `/api/now/table` over `/api/now/stats`

`/api/now/stats` (GlideAggregate REST) adds cross-scope and ACL surface for little gain at dashboard scale. Fetch rows with `sysparm_fields` + `sysparm_display_value=all` and aggregate in JS. `display_value` keeps choice labels translated by the platform.

### 6. Seeding demo ITSM data: business rules fight you

Creating `incident` records assigned to a specific user does **not** stick:

- Assignment/ML-prediction business rules **blank or reassign `assigned_to`** on insert.
- `state` gets normalised, so every record lands in one bucket.
- `setWorkflow(false)` is **refused cross-scope** — `incident` is Global, so a script running in `x_snc_*` scope cannot call it ("setWorkflow can only be called from within the same Scope as the Table").

**Rule:** insert first, then do a **second pass in `global` scope** with `setWorkflow(false)` + `autoSysFields(false)` to force `assigned_to`, `state`, `active`, and backdated `opened_at`/`closed_at`. Tag demo rows (`correlation_id`) so they can be found and removed. Always verify with the dashboard's own encoded query afterwards, not with the values you intended to write.

`priority` is derived from `impact`/`urgency` — set those, not `priority` (1/1→P1, 1/2→P2, 2/2→P3, 2/3→P4).

### 7. `run_script` returns logs, not the final expression

The tool surfaces the log stream. To read values back, `gs.info(JSON.stringify(...))` — do not rely on the trailing expression.

---

## Standalone App Model

This app owns its own experience; it does **not** extend a host. Routes come from file-based routing under `<srcDir>/pages/` (`srcDir` is `src/lux`, per `aiux.json`).

```
src/lux/application.js                        # lifecycle: setup/navigate/teardown, theme, nav
src/lux/theme.js
src/lux/pages/home/page.js                    # /home
src/lux/pages/list/[table]/page.js            # /list/:table
src/lux/pages/record/[table]/[id]/page.js     # /record/:table/:id
src/lux/components/                           # shared components (D3 charts)
src/lux/loaders/                              # shared data fetching
src/lux/utils/
```

Config that must stay in agreement:

| Field | File | Value |
| --- | --- | --- |
| `projectId` | `aiux.json` | `x_snc_itsm_flightd` |
| `basename` | `aiux.json` + `package.json#aiux.basename` | `itsm-flight-deck` |
| `landing` | `aiux.json` | `/home` |
| `srcDir` | `aiux.json` | `src/lux` |
| `scope` | `now.config.json` | `x_snc_itsm_flightd` |

Live URL: `/aiux/itsm-flight-deck/home` (from `sys_aix_experience.url_suffix`).

`application.js` must set `applicationLayout: 'aiux-nav-layout'` or the app renders with no shell.

## Do Not

- Do **not** add a `<srcDir>/extensions/` tree. Mixing a project's own pages with extension pages in one project is unsafe, not merely unsupported (STRY64103259) — the own pages get silently wired into another app's experience. An app that both extends another app and has its own pages must be a **separate** app. This app was converted *from* the extension template; the extension tree was removed deliberately.
- Do **not** use React or UI Pages anywhere. Lux = Lit + `@servicenow/aiux` only.
- Do **not** create tables, ACLs or REST endpoints by script. Write them as Fluent `*.now.ts` alongside the Lux code.
- Do **not** patch `node_modules` to work around a resolution error — the next install reverts it.

## Project Rules

- Components extend `AIUXElement` from `@servicenow/aiux/aiux-components-core`, never `LitElement`
- Guard browser globals with `isServer` from `lit`
- Use Tailwind + DaisyUI (`aiux-` prefix) for styling; no `--now-*` CSS tokens
- Custom element tags are prefixed `x-snc-itsm-flightd-`
- All user-visible strings through `i18n.getMessage()`
- Pin third-party deps to exact versions (`d3` is `7.9.0`) — no ranges, no `latest`
- List pages need `:host { display: contents }`; bind `@aiux-list-connected:*` events, never the internal `aiux-list:*`
- Record pages use `.onOpenRecord=${fn}` dot-binding — the callback receives `(table, sysId)`, and `@onOpenRecord` silently does nothing
- Honour `prefers-reduced-motion`; charts need an accessible name and a text equivalent
- Clean up in `disconnectedCallback`: cancel D3 transitions (`.interrupt()`), `cancelAnimationFrame`, disconnect `ResizeObserver`

### D3 + SSR

- Never import `d3` at module scope and never touch the DOM there.
- `import('d3')` dynamically inside `firstUpdated()` (client-only), then draw.
- `render()` must emit a static placeholder (`<svg>` shell) and touch no browser API.
- Guard against teardown during the dynamic import — check a disposed flag after `await`.

## Commands

```bash
pnpm build
pnpm lint
pnpm deploy
pnpm dev
```
