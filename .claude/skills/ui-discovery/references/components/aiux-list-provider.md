# List provider

> Source: `@servicenow/aiux-components-list@24.5.7` · `components/list/docs/usage/aiux-list-provider.md`

`<aiux-list-provider>` fetches records for a ServiceNow table (or hydrates from
pre-fetched loader data) and owns all list state: paging, sorting, filtering,
grouping, selection, layout, split view, and live updates. It renders only a
default slot; the visible list is built from descendant companion elements and
custom components that read that state through context.

- [Properties and attributes](#properties-and-attributes)
  - [`listOptions`](#baselistoptions)
  - [`pinnedColumns`](#pinnedcolumns)
  - [`liveUpdates`](#liveupdatesmode)
- [Events](#events)
  - [`SplitViewChangedDetail`](#splitviewchangeddetail)
  - [`CellEditSavedDetail`](#celleditsaveddetail)
  - [`NewRowCreatedDetail`](#newrowcreateddetail)
  - [`ListNotificationDetail`](#listnotificationdetail)
    - [`SessionNotification`](#sessionnotification)
  - [`UIActionClickedDetail`](#uiactionclickeddetail)
    - [`UIActionItem`](#uiactionitem)
  - [`RedirectDetail`](#redirectdetail)
- [Slots](#slots)
- [Methods](#methods)
- [Companion elements](#companion-elements)
- [Exported helpers](#exported-helpers)
  - [`ListContext`](#listcontext)
    - [`state`](#listcontextvaluestate)
    - [`api`](#listcontextvalueapi)
      - [`embedded`](#listembeddedapi)
        - [`EmbeddedListSaveResponse`](#embeddedlistsaveresponse)
          - [`ListSaveResult`](#listsaveresult)
  - [`AIUXListElement`](#aiuxlistelement)
  - [`withListContext`](#withlistcontext)

## Import

```js
import '@servicenow/aiux-components-list';
```

## Usage

### Minimal complete example

```ts
import {html} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux-components-core';
import {ListDataManager} from '@servicenow/aiux-components-list';
import '@servicenow/aiux-components-list';

@customElement('my-incident-page')
export class MyIncidentPage extends AIUXElement {
  static async loader() {
    const data = await ListDataManager.fetch({
      table: 'incident',
      query: 'active=true'
    }).catch(() => null);
    return {data};
  }

  render() {
    return html`
      <h2 class="font-semibold">Active incidents</h2>
      <aiux-list-provider
        style="height: 600px"
        table="incident"
        query="active=true"
        .data=${this.loaderData?.data ?? null}
      >
        <aiux-list-header></aiux-list-header>
        <aiux-list-body></aiux-list-body>
        <aiux-list-pagination></aiux-list-pagination>
      </aiux-list-provider>
    `;
  }
}
```

## API

### Properties and attributes

Attributes are lowercased property names unless an explicit name is shown; `—`
means the property is set only through a property binding.

| Property            | Attribute              | Type                                                                        | Default                 | Update behavior                                                 | Description                                                                                                                                  |
| ------------------- | ---------------------- | --------------------------------------------------------------------------- | ----------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `table`             | `table`                | `string`                                                                    | `''`                    | Refetches                                                       | Table to list (required); nothing loads until it is non-empty.                                                                               |
| `view`              | `view`                 | `string`                                                                    | `''`                    | Refetches                                                       | View name; `''` uses the user's saved view or the default view.                                                                              |
| `viewForced`        | `view-forced`          | `boolean`                                                                   | `false`                 | Refetches                                                       | Makes `view` win over the user's saved view preference for this request only; never saved as the user's own choice.                          |
| `query`             | `query`                | `string`                                                                    | `''`                    | Refetches                                                       | User-editable encoded query; a `GROUPBY` clause sets the grouping column.                                                                    |
| `fixedQuery`        | `fixed-query`          | `string`                                                                    | `''`                    | Refetches                                                       | Encoded query always ANDed with `query` and not editable by the user.                                                                        |
| `columns`           | `columns`              | `string`                                                                    | `''`                    | Refetches                                                       | Comma-separated column keys that replace the view's columns; pair with `preferenceKey` to persist column personalization.                    |
| `preferenceKey`     | `preference-key`       | `string`                                                                    | `''`                    | Set once, when the list starts                                  | Namespace for saved column order and widths; must be 24–32 lowercase alphanumeric characters.                                                |
| `pageSize`          | —                      | `number`                                                                    | `undefined`             | Refetches from page 1                                           | Rows per page; when unset, the user's `rowcount` preference, then the first `glide.ui.per_page` option.                                     |
| `recordCountLimit`  | `record-count-limit`   | `number`                                                                    | `0`                     | Refetches                                                       | Caps the record count, shown as "N+" when exceeded; fractions are floored, and negative or `0` leaves the count server-driven.                |
| `firstRow`          | `first-row`            | `number`                                                                    | `undefined`             | Set once, when the list starts                                  | 1-based first row to show; opens the page containing it.                                                                                     |
| `enableFieldStyles` | `enable-field-styles`  | `boolean`                                                                   | `false`                 | Refetches                                                       | Renders field style (`sys_ui_style`) colors as a dot before the cell value.                                                                  |
| `enableCoreAiTools` | `enable-core-ai-tools` | `boolean`                                                                   | `false`                 | Updates immediately                                             | Registers the list's filter, sort, and read tools and its context with chat; the list's UI actions reach chat independently of this flag.   |
| `liveUpdates`       | `live-updates`         | [`LiveUpdatesMode`](#liveupdatesmode)                                       | `'off'`                 | Updates immediately                                             | Whether live record updates are available at all; it does not pick the mode that runs.                                                      |
| `data`              | —                      | `object \| null`                                                            | `null`                  | Set once, when the list starts                                  | Opaque pre-fetched loader payload (from `ListDataManager.fetch`); when set, the first client fetch is skipped.                               |
| `listOptions`       | —                      | [`BaseListOptions`](#baselistoptions)                                       | `{}`                    | Updates immediately; data-shaping fields apply on the next load | Behavior options. Display toggles are set on the companion elements directly.                                                                 |
| `layouts`           | `layouts`              | `'list' \| 'gallery' \| 'kanban' \| Array<'list' \| 'gallery' \| 'kanban'>` | `undefined` (list only) | Set once, when the list starts                                  | Available layouts; with more than one the list layout starts active, and an array needs a property binding.                                 |
| `parentTable`       | —                      | `string`                                                                    | `undefined`             | Set once, when the list starts                                  | Table of the parent record when the list is a related list.                                                                                  |
| `parentRecordSysId` | —                      | `string`                                                                    | `undefined`             | Set once, when the list starts                                  | `sys_id` of the parent record when the list is a related list.                                                                               |
| `parentField`       | —                      | `string`                                                                    | `undefined`             | Set once, when the list starts                                  | Field on `table` that references the parent record; scopes embedded inserts and deletes to it.                                               |
| `relatedListName`   | `related-list-name`    | `string`                                                                    | `undefined`             | Set once, when the list starts                                  | Related list to load for the parent record.                                                                                                  |
| `pinnedColumns`     | —                      | [`PinnedColumns`](#pinnedcolumns)                                           | `undefined`             | Updates immediately                                             | Pins columns to the start edge of the grid. Read by `<aiux-list-body>`; grid layout only, ignored for embedded and hierarchical lists. See [column pinning](../../src/components/list-layouts/list/docs/column-pinning.md). |

The list starts on the first update with a non-empty `table`.

### Data shapes

#### BaseListOptions

Parent: `listOptions`

When `isEmbeddedList` is `true`, several features default to off unless set
explicitly.

**Behavior**

| Field                     | Type      | Default                     | Description                                                                                                                                      |
| ------------------------- | --------- | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `showSplitViewButton`     | `boolean` | `false`                     | Adds the row split-view action; requires `<aiux-list-split-view>` in the composition.                                                            |
| `showSplitViewOnLoad`     | `boolean` | `false`                     | Opens split view once on load, client-side, on the `highlightedSysId` row or else the first row; requires `<aiux-list-split-view>`.              |
| `highlightedSysId`        | `string`  | `undefined`                 | Row to show when `showSplitViewOnLoad` opens split view; ignored without it.                                                                     |
| `expandGroups`            | `boolean` | `false`                     | Expands all groups after each load until the user toggles one.                                                                                   |
| `showEditRowAction`       | `boolean` | `true`                      | Shows the edit action in row actions.                                                                                                            |
| `infiniteScroll`          | `boolean` | `false`                     | Loads the next page as the user scrolls and hides `<aiux-list-pagination>`; grouped lists keep pagination.                                       |
| `useUIActions`            | `boolean` | `false`                     | Loads UI actions from the modern actions API.                                                                                                    |
| `isEmbeddedList`          | `boolean` | `false`                     | Buffers row edits, inserts, and deletes until `api.embedded.save()`, and disables split view, layout switching, infinite scroll, and aggregates. |
| `enableHierarchicalLists` | `boolean` | list control                | Adds a row chevron that expands the row's related lists inline; ignored while grouped.                                                           |

#### PinnedColumns

Parent: `pinnedColumns`

| Field   | Type       | Default | Description                                                                  |
| ------- | ---------- | ------- | ---------------------------------------------------------------------------- |
| `start` | `string[]` | `[]`    | `ColumnDefinition.key`s pinned to the inline-start edge, in render order.    |
| `end`   | `string[]` | `[]`    | Reserved and ignored. Do not use.                                            |

#### LiveUpdatesMode

Parent: `liveUpdates`

`'off' | 'manual_refresh' | 'automatic_update'`

- The value only gates availability; it never picks the mode that runs.
- `'off'` — no subscription; the header's live-updates control is hidden and no saved choice can re-enable it.
- `'manual_refresh'` / `'automatic_update'` — makes the header control available when the instance allows live lists for the table; first-time users start at off, and each user's choice is saved per list and wins on later visits.
- With a mode on, `'manual_refresh'` shows a pending-change count on the refresh button, and `'automatic_update'` patches inserted, updated, and deleted rows in place.

### Events

Unless noted, events are dispatched on the provider, bubble, are composed, and
are not cancelable. `aiux-list:*` events from the inner grid also bubble out
through the provider; companion elements emit their own events (see their
READMEs).

| Event                                      | `detail`                                            | Delivery                                     | Fires when                                                    | Notes                                                                       |
| ------------------------------------------ | --------------------------------------------------- | -------------------------------------------- | ------------------------------------------------------------- | --------------------------------------------------------------------------- |
| `aiux-list-connected:data-load-start`      | `{table: string}`                                   | Bubbles, composed                            | A client fetch starts                                         | Not fired when hydrating from `data`.                                       |
| `aiux-list-connected:data-load-error`      | `{table: string; error: unknown}`                   | Bubbles, composed                            | A client fetch fails                                          |                                                                             |
| `aiux-list-connected:query-updated`        | `{query: string}`                                   | Bubbles, composed                            | The resolved query (conditions, sort, group) changes          | Covers filters, sort, grouping, view switches, and scripts.                 |
| `aiux-list-connected:group-sort-updated`   | `{groupSort: string}`                               | Bubbles, composed                            | The user changes the group-by sort order                      |                                                                             |
| `aiux-list-connected:group-expand-updated` | `{expandedGroups: string[]}`                        | Bubbles, composed                            | A group, or all groups, expand or collapse                    |                                                                             |
| `aiux-list-connected:page-updated`         | `{firstRow: number}`                                | Bubbles, composed                            | The user changes the page or page size                        | `firstRow` is 1-based.                                                      |
| `aiux-list-connected:view-updated`         | `{view: string; table: string}`                     | Bubbles, composed                            | The user switches views from the view menu                    |                                                                             |
| `aiux-list-connected:split-view-changed`   | [`SplitViewChangedDetail`](#splitviewchangeddetail) | Bubbles, composed                            | Split view opens, closes, or shows a different row            |                                                                             |
| `aiux-list-connected:cell-edit-saved`      | [`CellEditSavedDetail`](#celleditsaveddetail)       | Bubbles, composed                            | An inline cell edit is written and the row refreshed          |                                                                             |
| `aiux-list-connected:new-row-created`      | [`NewRowCreatedDetail`](#newrowcreateddetail)       | Bubbles, composed                            | An insert row is created on the server                        |                                                                             |
| `aiux-list-connected:notification`         | [`ListNotificationDetail`](#listnotificationdetail) | Bubbles, composed                            | A load or edit returns session notifications                  | The provider also shows each one as a page alert.                           |
| `aiux-list-connected:ui-action-clicked`    | [`UIActionClickedDetail`](#uiactionclickeddetail)   | On the provider only (no bubble), cancelable | A UI action is chosen                                         | Listen on the provider; call `preventDefault()` to run it yourself.         |
| `aiux-list-connected:redirect`             | [`RedirectDetail`](#redirectdetail)                 | Bubbles, composed                            | A server UI action asks to navigate                           | Navigate yourself.                                                          |
| `aiux-embedded-list:save-error`            | `{table: string; rowKey: string; message: string}`  | Bubbles, composed                            | A buffered row fails to save during `api.embedded.save()`     | Fires once per failed row.                                                  |

#### SplitViewChangedDetail

Parent: `aiux-list-connected:split-view-changed` `detail`

| Field              | Type             | Description                                          |
| ------------------ | ---------------- | ---------------------------------------------------- |
| `show`             | `boolean`        | Whether split view is open.                          |
| `highlightedSysId` | `string \| null` | Row shown in split view, or `null`.                  |
| `firstRow`         | `number`         | 1-based first row of the current page; `undefined` on page 1. |

#### CellEditSavedDetail

Parent: `aiux-list-connected:cell-edit-saved` `detail`

| Field               | Type                  | Description                                          |
| ------------------- | --------------------- | ---------------------------------------------------- |
| `rowKey`            | `string`              | Edited record sys_id.                                |
| `columnKey`         | `string`              | Edited column.                                       |
| `groupKey`          | `string`              | Group of the edited row, when grouped.               |
| `oldValue`          | `string \| undefined` | Value before the edit.                               |
| `oldDisplayValue`   | `string \| undefined` | Display value before the edit.                       |
| `newValue`          | `string`              | Value after the edit.                                |
| `newDisplayValue`   | `string`              | Display value after the edit.                        |
| `additionalRowKeys` | `string[]`            | Other rows written by a multi-row edit, when any.    |

#### NewRowCreatedDetail

Parent: `aiux-list-connected:new-row-created` `detail`

| Field     | Type     | Description                                |
| --------- | -------- | ------------------------------------------ |
| `rowKey`  | `string` | Server-assigned sys_id of the new record.  |
| `table`   | `string` | Table the record was created in.           |
| `rowData` | `object` | Refreshed row as rendered in the grid.     |

#### ListNotificationDetail

Parent: `aiux-list-connected:notification` `detail`

| Field           | Type                                               | Description               |
| --------------- | -------------------------------------------------- | ------------------------- |
| `notifications` | [`SessionNotification[]`](#sessionnotification)    | Notifications to surface. |

#### SessionNotification

Parent: `aiux-list-connected:notification` `detail.notifications[]`

| Field  | Type                                                                                                              | Description        |
| ------ | ----------------------------------------------------------------------------------------------------------------- | ------------------ |
| `type` | `'info' \| 'warning' \| 'error' \| 'success' \| 'critical' \| 'low' \| 'moderate' \| 'high' \| 'positive' \| 'ai'` | Severity.          |
| `text` | `string`                                                                                                          | Message text.      |

#### UIActionClickedDetail

Parent: `aiux-list-connected:ui-action-clicked` `detail`

| Field             | Type                            | Description                                                         |
| ----------------- | ------------------------------- | ------------------------------------------------------------------- |
| `uiAction`        | [`UIActionItem`](#uiactionitem) | The chosen action.                                                  |
| `table`           | `string`                        | List table.                                                         |
| `rowSysId`        | `string`                        | Row the action was invoked on, for row and context-menu actions.    |
| `source`          | `string`                        | Where the action was invoked from, when known.                      |
| `placement`       | `string`                        | Context-menu placement, when invoked from a menu.                   |
| `triggerElement`  | `HTMLElement`                   | Clicked element, for returning focus.                               |
| `extensionPoints` | `Record<string, unknown>`       | This list's own `g_list` and the page's `GlideList2` registry, for running the script against this list. |

#### UIActionItem

Parent: `aiux-list-connected:ui-action-clicked` `detail.uiAction`

| Field               | Type                                            | Description                                         |
| ------------------- | ----------------------------------------------- | --------------------------------------------------- |
| `sysId`             | `string`                                        | Action sys_id.                                      |
| `label`             | `string`                                        | Display label.                                      |
| `name`              | `string`                                        | Action name.                                        |
| `order`             | `number`                                        | Sort order.                                         |
| `script`            | `string \| null`                                | Script body.                                        |
| `onClick`           | `string \| null`                                | Client function name to call.                       |
| `client`            | `boolean`                                       | Whether the action runs client-side.                |
| `listStyle`         | `'primary' \| 'unstyled' \| 'destructive' \| null` | Button style.                                    |
| `isConditional`     | `boolean`                                       | Whether availability is evaluated per row.          |
| `requireSelectedRow`| `boolean`                                       | Whether the action operates on selected rows.       |

#### RedirectDetail

Parent: `aiux-list-connected:redirect` `detail`

| Field                         | Type                               | Description                              |
| ----------------------------- | ---------------------------------- | ---------------------------------------- |
| `redirect.type`               | `'TABLE' \| 'LIST' \| 'UIPAGE'`    | Destination kind.                        |
| `redirect.url`                | `string`                           | Target URL, when given.                  |
| `redirect.query_params`       | `Record<string, string>`           | Query parameters for the target.         |
| `redirect.type_metadata`      | `{sys_id?: string; table?: string; query?: string; view?: string}` | Target record, table, query, or view. |

### Slots

| Slot      | Content                                                                 |
| --------- | ----------------------------------------------------------------------- |
| (default) | Companion elements and custom components that read the list's context. |

### Methods

None.

### Companion elements

Each must be a descendant of an `<aiux-list-provider>`, reads the nearest
provider's state, and throws when rendered outside one.

- [`<aiux-list-header>`](../../src/components/list-connected/list-provider/header/README.md) — renders the title, count, actions, filter, and view controls for the list.
- [`<aiux-list-body>`](../../src/components/list-connected/list-provider/body/README.md) — renders the active list, gallery, or kanban layout with the loaded rows.
- [`<aiux-list-pagination>`](../../src/components/list-connected/list-provider/pagination/README.md) — renders page navigation and page-size controls, or nothing during infinite scroll.
- [`<aiux-list-split-view>`](../../src/components/list-connected/list-provider/split-view/README.md) — renders the resizable record preview panel beside `<aiux-list-body>` while split view is open.

### Exported helpers

All are exported from `@servicenow/aiux-components-list`.

#### ListContext

Context that each provider publishes to its descendants. Its value is a
`ListContextValue` (`{state, api}`), or `null` when no provider is found.

| Member                  | Type                                              | Description                                                                                               |
| ----------------------- | ------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `ListContext.get(host)` | `(host: HTMLElement) => ListContextValue \| null` | Value of the nearest ancestor provider; declare `static contexts = [ListContext]` to re-render on change. |

#### ListContextValue.state

Parent: `ListContextValue.state`

Read-only getters that always return current values.

| Field                      | Type                                                    | Description                                                            |
| -------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------- |
| `table`                    | `string`                                                | Table name.                                                            |
| `view`                     | `string`                                                | Active view.                                                           |
| `query`                    | `string`                                                | User query conditions, without sort or group clauses.                  |
| `fixedQuery`               | `string`                                                | Fixed query.                                                           |
| `resolvedQuery`            | `string`                                                | `query` plus the active sort and group clauses.                        |
| `sortColumns`              | `{column: string; direction: 'asc' \| 'desc'}[]`        | Active sorts, primary first.                                           |
| `groupBy`                  | `string`                                                | Grouping column, or `''`.                                              |
| `columnDefinitions`        | `object[]`                                              | Columns as rendered in the grid.                                       |
| `rowDefinitions`           | `object[]`                                              | Rows as rendered in the grid.                                          |
| `currentPage`              | `number`                                                | 0-based page index.                                                    |
| `pageSize`                 | `number`                                                | Rows per page.                                                         |
| `selectedRecords`          | `string[]`                                              | Selected record sys_ids.                                               |
| `loadingState`             | `'idle' \| 'loading' \| 'success' \| 'error'`           | Load status.                                                           |
| `errorMessage`             | `string`                                                | Message for the last failed load.                                      |
| `resolvedFixedQuery`       | `string \| null`                                        | Server-resolved parent-binding filter for a related list, or `null`.   |

#### ListContextValue.api

Parent: `ListContextValue.api`

| Method                      | Signature                                               | Description                                                                                   |
| --------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `reload`                    | `() => Promise<unknown>`                                | Refetches the current page; resolves when the load settles.                                   |
| `setPage`                   | `(page: number) => void`                                | Loads a 0-based page.                                                                         |
| `setPageSize`               | `(size: number) => void`                                | Changes rows per page, saves it as the user's preference, and reloads.                        |
| `setQuery`                  | `(query: string) => void`                               | Replaces the query (conditions, `ORDERBY`, `GROUPBY`) and reloads; no-op when unchanged.     |
| `sort`                      | `(columnKey: string, direction?: 'asc' \| 'desc') => void` | Sorts by one column; without `direction`, toggles an existing sort or starts ascending.    |
| `groupBy`                   | `(columnKey: string) => void`                           | Groups by a column (`''` ungroups) and reloads.                                               |
| `embedded`                  | [`ListEmbeddedAPI`](#listembeddedapi)                   | Buffered-edit controls for an embedded list.                                                  |

#### ListEmbeddedAPI

Parent: `ListContextValue.api.embedded`

Inert unless `listOptions.isEmbeddedList` is `true`.

| Method              | Signature                                                                      | Description                                                     |
| ------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| `save`              | `() => Promise<`[`EmbeddedListSaveResponse`](#embeddedlistsaveresponse)` \| null>` | Writes all buffered changes in one batch; `null` when nothing is buffered. |
| `hasPendingChanges` | `() => boolean`                                                                | Whether unsaved changes are buffered.                           |

#### EmbeddedListSaveResponse

Parent: `ListContextValue.api.embedded.save()` result

| Field               | Type                                  | Description                       |
| ------------------- | ------------------------------------- | --------------------------------- |
| `parentTable`       | `string`                              | Parent record's table.            |
| `parentRecordSysId` | `string`                              | Parent record's sys_id.           |
| `lists`             | [`ListSaveResult[]`](#listsaveresult) | Outcome per saved list.           |

#### ListSaveResult

Parent: `ListContextValue.api.embedded.save()` result `lists[]`

Each error is `{key: string; message: string}`, where `key` is the sys_id, or the placeholder row key for inserts.

| Field          | Type                                 | Description                               |
| -------------- | ------------------------------------ | ----------------------------------------- |
| `table`        | `string`                             | List table.                               |
| `deleted`      | `string[]`                           | Deleted sys_ids.                          |
| `deleteErrors` | `{key: string; message: string}[]`   | Failed deletes.                           |
| `updated`      | `string[]`                           | Updated sys_ids.                          |
| `updateErrors` | `{key: string; message: string}[]`   | Failed updates.                           |
| `inserted`     | `string[]`                           | Placeholder row keys that were inserted.  |
| `insertErrors` | `{key: string; message: string}[]`   | Failed inserts.                           |

#### AIUXListElement

Base class (extends `AIUXElement`) for custom components placed inside a
provider. Its protected `_list` getter returns the nearest provider's
`ListContextValue`, the component re-renders when list state changes, and
reading `_list` outside a provider throws
`AIUXListElement must be used within <aiux-list-provider>`.

#### withListContext

`withListContext(Base)` mixes the same protected `_list` getter and re-render
behavior into any `AIUXElement` subclass, but `_list` returns `null` outside a
provider instead of throwing.

## Integration details

### SSR

- The provider has no loader of its own; the page's loader fetches with
  `ListDataManager.fetch` and the page binds the result to `.data`.
- With `data`, the server renders the rows and the client hydrates without a
  first fetch; without it, the client fetches after upgrade.
- Set `pageSize` and `firstRow` to the values the loader fetched with so the
  server HTML and the hydrated client agree on the initial page.

### Lifecycle

- The provider starts once `table` is non-empty; `preferenceKey`, `firstRow`,
  `data`, and `layouts` are read at that moment and later changes are ignored.
- Set `parentTable`, `parentRecordSysId`, `parentField`, and `relatedListName`
  once; changing them after the list starts isn't supported.
- Changing a refetching property reloads from page 1; changing `table` also
  resets the kanban board.
- Live-update subscriptions follow `table`, `query`, and `fixedQuery` changes.
- On disconnect the provider withdraws its context, so companions see `null`.

### Context scoping

- Companions and `AIUXListElement` / `withListContext` components bind to the
  nearest ancestor provider, so nested or side-by-side providers stay isolated.

## Accessibility, localization, and customization

- **Accessibility:** the provider renders no UI of its own; accessible
  structure, keyboard support, and announcements come from the companion
  elements.
- **Localization:** record labels, display values, and server notifications
  arrive localized from the instance.
- **Customization:** the host is a flex column (`flex: 1; min-height: 0;
  height: 100%; overflow: hidden`), so give it or its flex parent a bounded
  height; arrange, omit, or interleave companions and custom components freely
  within the default slot.
