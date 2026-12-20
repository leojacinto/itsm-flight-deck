# Connected list

> Source: `@servicenow/aiux-components-list@24.5.7` · `components/list/docs/usage/aiux-list-connected.md`

`<aiux-list-connected>` fetches a ServiceNow table through the list GraphQL API and renders it with a header, filters, pagination, UI actions, inline editing, and optional gallery or kanban layouts. It owns all data loading and persistence; the host configures it and reacts to its events.

- [Properties and attributes](#properties-and-attributes)
  - [`liveUpdates`](#liveupdatesmode)
  - [`listOptions`](#listoptions)
  - [`pinnedColumns`](#pinnedcolumns)
- [Events](#events)
  - [`SelectionChangeDetail`](#selectionchangedetail), [`ReferenceLinkClickedDetail`](#referencelinkclickeddetail), [`CellEditSavedDetail`](#celleditsaveddetail), [`NewRowCreatedDetail`](#newrowcreateddetail), [`SplitViewChangedDetail`](#splitviewchangeddetail), [`NotificationDetail`](#notificationdetail), [`ExportActionClickedDetail`](#exportactionclickeddetail), [`UiActionClickedDetail`](#uiactionclickeddetail)
- [Slots](#slots)
- [Methods](#methods)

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
import '@servicenow/aiux-components-list';

@customElement('my-incident-list')
export class MyIncidentList extends AIUXElement {
  render() {
    return html`
      <div style="height: 600px; display: flex; flex-direction: column">
        <aiux-list-connected
          table="incident"
          query="active=true"
        ></aiux-list-connected>
      </div>
    `;
  }
}
```

## API

### Properties and attributes

Attributes are lowercased property names unless an explicit name is shown; `—` means the property is set only through a property binding.

| Property           | Attribute            | Type                                                                                  | Default                                                                          | Update behavior                           | Description                                                                                                                                                 |
| ------------------ | -------------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `table`            | `table`              | `string`                                                                              | `''`                                                                             | Refetches                                 | Table to list; while empty the element renders "No table specified" and fetches nothing.                                                                    |
| `view`             | `view`               | `string`                                                                              | `''`                                                                             | Refetches                                 | List view; `''` uses the user's saved view or the default view.                                                                                             |
| `viewForced`       | `view-forced`        | `boolean`                                                                             | `false`                                                                          | Refetches                                 | Makes `view` win over the user's saved view preference for this request only; never saved as the user's own choice.                                         |
| `columns`          | `columns`            | `string`                                                                              | `''`                                                                             | Refetches                                 | Comma-separated column keys used instead of the view's columns; column personalization then needs a valid `preferenceKey`.                                  |
| `preferenceKey`    | `preference-key`     | `string`                                                                              | `''`                                                                             | First update only                         | 24–32 lowercase alphanumeric characters that namespace saved column order and widths in user preferences.                                                   |
| `query`            | `query`              | `string`                                                                              | `''`                                                                             | Refetches                                 | Encoded query; a `GROUPBY` clause groups the list, and a change clears selection.                                                                           |
| `fixedQuery`       | `fixed-query`        | `string`                                                                              | `''`                                                                             | Refetches                                 | Encoded query always ANDed with `query` that users cannot remove.                                                                                           |
| `pageSize`         | —                    | `number`                                                                              | `undefined` (saved `rowcount` preference, else first `glide.ui.per_page` option) | Refetches                                 | Rows per page (rows per group when grouped); a positive value is used even when it is not a configured option.                                              |
| `firstRow`         | `first-row`          | `number`                                                                              | `undefined`                                                                      | First update only                         | 1-based first row to show; selects the page containing it and is ignored when `query` contains `GROUPBY`.                                                   |
| `recordCountLimit` | `record-count-limit` | `number`                                                                              | `0`                                                                              | Refetches                                 | Caps the record count, showing "N+" once exceeded; `0` uses the table's server default, and negative or fractional values are floored to 0 or an integer. |
| `liveUpdates`      | `live-updates`       | [`LiveUpdatesMode`](#liveupdatesmode)                                                 | `'off'`                                                                          | Updates immediately                       | Whether live record updates are available at all; it does not pick the mode that runs.                                                                     |
| `enableFieldStyles`| `enable-field-styles`| `boolean`                                                                             | `false`                                                                          | Refetches                                 | Renders field styles as a colored dot before the cell value.                                                                                                |
| `data`             | —                    | `GqlListResponse \| null`                                                             | `null`                                                                           | First update only                         | Opaque pre-fetched loader payload; when set, the first render uses it instead of fetching (see [SSR](#ssr)).                                                |
| `listOptions`      | —                    | [`ListOptions`](#listoptions)                                                         | `{}`                                                                             | Updates immediately                       | Header, grid, feature, and data-loading toggles; data-loading fields apply from the next fetch.                                                             |
| `layouts`          | `layouts`            | `'list' \| 'gallery' \| 'kanban' \| Array<'list' \| 'gallery' \| 'kanban'>`           | `undefined` (list only)                                                          | First update only for the starting layout | Layouts the user can switch between; one layout starts in it with no toggle, several start in `list`, and an array needs a property binding.               |
| `parentTable` | — | `string` | `undefined` | Refetches | Table of the parent record when the list is a related list. |
| `parentRecordSysId` | — | `string` | `undefined` | Refetches | `sys_id` of the parent record when the list is a related list. |
| `relatedListName` | `related-list-name` | `string` | `undefined` | Refetches | Related list to load for the parent record. |
| `pinnedColumns` | — | [`PinnedColumns`](#pinnedcolumns) | `undefined` | Updates immediately | Pins columns to the start edge of the grid so they stay visible while scrolling horizontally. Grid layout only; ignored for embedded and hierarchical lists. See [column pinning](../../src/components/list-layouts/list/docs/column-pinning.md). |

### Data shapes

#### LiveUpdatesMode

Parent: `liveUpdates`

The value only gates availability: any value other than `'off'` makes the header's live-updates control available when the instance allows live lists for the table, users start at `'off'` until they pick a mode, and their choice is saved per list.

| Value                | Description                                                                                  |
| -------------------- | -------------------------------------------------------------------------------------------- |
| `'off'`              | No live updates and no header control, regardless of the user's saved choice.                |
| `'manual_refresh'`   | Available; in this mode changes are counted on the refresh button until the user refreshes. |
| `'automatic_update'` | Available; in this mode changed rows are patched in place and removed rows are grayed out.  |

Only the flat table layout patches rows; grouped, gallery, and kanban views do a full refresh on a change.

#### ListOptions

Parent: `listOptions`

Fields marked "list control" default to the table's `sys_ui_list_control` record when one exists; a value set here wins.

**Header**

| Field                        | Type                   | Default                                                            | Description                                                                                             |
| ---------------------------- | ---------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| `showHeader`                 | `boolean`              | `true` (`false` when the list is empty and list control hides empty columns) | Renders the header.                                                                           |
| `heading`                    | `string`               | list control label, then table label, then `table`                 | Header title.                                                                                           |
| `headerSize`                 | `'sm' \| 'md' \| 'lg'` | `'sm'`                                                             | Header spacing and title size; the title is an `h5`, `h3`, or `h1`.                                     |
| `subtitle`                   | `string`               | `''`                                                               | Text under the title.                                                                                   |
| `showSubtitle`               | `boolean`              | `true`                                                             | Shows `subtitle`.                                                                                       |
| `showCount`                  | `boolean`              | `true` when the total is known (list control)                      | Record count badge; always hidden for guests and when the count is omitted.                             |
| `showRefreshButton`          | `boolean`              | `true`                                                             | Refresh button.                                                                                         |
| `showEditColumnsButton`      | `boolean`              | `true`                                                             | Personalize-columns button; hidden for guests and when personalization is not allowed.                  |
| `showConditionBuilderButton` | `boolean`              | `true` (list control)                                              | Filter button that opens the condition builder.                                                         |
| `showFilterOverview`         | `boolean`              | `true`                                                             | Row of filter pills under the header.                                                                   |
| `showFilterModeButton` | `boolean` | `false` | Shows "Advanced filters" in the simple filter panel footer and "Basic filters" under the advanced filter; each asks the host to switch through `aiux-list-connected:filter-mode-change`. "Basic filters" first asks for confirmation, then clears and applies the filters. While the advanced filter is open, an info banner (with "Clear and apply" and a dismiss button) warns when the filters can't be shown in basic filters; with a `filterOptions.simpleFilter.encodedQuery` template, the list sends one extra request to decode it, so keep `simpleFilter` in the advanced `filterOptions` too. It is hidden in Kanban. |
| `showReadableFixedQuery`     | `boolean`              | `false`                                                            | Shows `fixedQuery` as readable text in the header.                                                      |
| `showActivityPanelButton`    | `boolean`              | `true`                                                             | Activity panel button.                                                                                  |
| `showActivityPanelOnLoad`    | `boolean`              | `false`                                                            | Opens the activity panel after hydration.                                                               |
| `showZingSearch`             | `boolean`              | `true`                                                             | Text search; shown only when the table has a text index.                                                |
| `showAiFilterAssist`         | `boolean`              | `true`                                                             | AI filter assist in search; shown only when enabled on the instance.                                    |
| `showViewSwitcher`           | `boolean`              | `true`                                                             | View menu; `false` also drops `sysparm_view` from record-open links.                                    |
| `showGroupSortButton`        | `boolean`              | `true`                                                             | "Sort groups by" control while grouped.                                                                 |
| `enableExportAction`         | `boolean`              | `false`                                                            | Shows the Export action even when the server's header menu has no Export entry; never shown to guests. |
| `showBatchActionsCloseButton` | `boolean`             | `true`                                                             | `✕ N selected` button in the batch actions bar; `false` replaces it with a pinned Clear selection button, for a list that sits next to its own close control. |

**Grid**

| Field                     | Type      | Default | Description                                                                                        |
| ------------------------- | --------- | ------- | -------------------------------------------------------------------------------------------------- |
| `enableColumnFiltering`   | `boolean` | `true`  | Column filter-row toggle.                                                                          |
| `enableColumnReordering`  | `boolean` | `true`  | Column drag handles; off for guests.                                                               |
| `columnResizingEnabled`   | `boolean` | `true`  | Column resize handles; off for guests.                                                             |
| `wrapLineCount`           | `number`  | `2`     | Line clamp when cell text wraps.                                                                   |
| `maxCharacters`           | `number`  | `50`    | Characters shown before `...` when cell text does not wrap.                                        |
| `showEditRowAction`       | `boolean` | `true`  | Edit button in row actions; replaced by the record-info action when `showSplitViewButton` is on.   |
| `enableColumnCalculation` | `boolean` | `false` | Column-header "Calculate" action and the aggregate footer row.                                     |

**Features and data**

| Field                     | Type      | Default                     | Description                                                                                                            |
| ------------------------- | --------- | --------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `showPagination`          | `boolean` | `true` (`false` when empty) | Renders the pagination footer.                                                                                         |
| `infiniteScroll`          | `boolean` | `false`                     | Replaces the footer with automatic next-page loading and virtual scroll; grouped lists keep the footer.               |
| `expandGroups`            | `boolean` | `false`                     | Expands every group after each load until the user toggles one.                                                       |
| `showSplitViewButton`     | `boolean` | `false`                     | Adds a split-view action to the first column and Alt+Shift+G to open the record form beside the list; not for guests. |
| `showSplitViewOnLoad`     | `boolean` | `false`                     | Opens split view once on load, client-side, on the `highlightedSysId` row or else the first row.                      |
| `highlightedSysId`        | `string`  | `undefined`                 | Row to show when `showSplitViewOnLoad` opens split view; ignored without it.                                           |
| `enableHierarchicalLists` | `boolean` | list control                | Adds a row chevron that expands the row's related lists inline; ignored while grouped.                                |
| `useUIActions`            | `boolean` | `false`                     | Loads UI actions through the newer actions API.                                                                        |
| `isEmbeddedList`          | `boolean` | `false`                     | Treats the list as embedded in a form: buffers edits and requests embedded-list UI actions.                            |

#### PinnedColumns

Parent: `pinnedColumns`

| Field   | Type       | Default | Description                                                                  |
| ------- | ---------- | ------- | ---------------------------------------------------------------------------- |
| `start` | `string[]` | `[]`    | `ColumnDefinition.key`s pinned to the inline-start edge, in render order.    |
| `end`   | `string[]` | `[]`    | Reserved and ignored. Do not use.                                            |

#### SelectionChangeDetail

Parent: `aiux-list-connected:selection-changed` `detail`

| Field       | Type       | Description                                              |
| ----------- | ---------- | -------------------------------------------------------- |
| `items`     | `string[]` | Selected row keys.                                       |
| `selectAll` | `boolean`  | Whether select-all is active.                            |
| `rowKey`    | `string`   | Toggled row; set only for a single-row checkbox.         |
| `checked`   | `boolean`  | Whether `rowKey` is now checked; set only with `rowKey`. |

#### ReferenceLinkClickedDetail

Parent: `aiux-list-connected:reference-link-clicked` `detail`

Fields are present depending on the source.

| Field            | Type      | Description                                                       |
| ---------------- | --------- | ----------------------------------------------------------------- |
| `listTable`      | `string`  | The list's table.                                                 |
| `listSysId`      | `string`  | sys_id of the row; `'-1'` requests a new record.                  |
| `referenceTable` | `string`  | Table of the referenced record, for reference cells and previews. |
| `referenceSysId` | `string`  | sys_id of the referenced record.                                  |
| `href`           | `string`  | The cell's link URL.                                              |
| `title`          | `string`  | The list's title.                                                 |
| `isPrimaryClick` | `boolean` | `false` for modifier-key or middle clicks.                        |
| `metadata`       | `unknown` | The originating click detail.                                     |

#### CellEditSavedDetail

Parent: `aiux-list-connected:cell-edit-saved` `detail`

| Field               | Type                  | Description                           |
| ------------------- | --------------------- | ------------------------------------- |
| `rowKey`            | `string`              | Edited row.                           |
| `columnKey`         | `string`              | Edited column.                        |
| `groupKey`          | `string`              | Group of the row, when grouped.       |
| `oldValue`          | `string \| undefined` | Value before the edit.                |
| `oldDisplayValue`   | `string \| undefined` | Display value before the edit.        |
| `newValue`          | `string`              | Saved value.                          |
| `newDisplayValue`   | `string`              | Saved display value.                  |
| `additionalRowKeys` | `string[]`            | Other rows saved by a multi-row edit. |

#### NewRowCreatedDetail

Parent: `aiux-list-connected:new-row-created` `detail`

| Field     | Type     | Description                                  |
| --------- | -------- | -------------------------------------------- |
| `rowKey`  | `string` | sys_id of the new record.                    |
| `table`   | `string` | Table the record was created in.             |
| `rowData` | `object` | The created row as reloaded from the server. |

#### SplitViewChangedDetail

Parent: `aiux-list-connected:split-view-changed` `detail`

| Field              | Type             | Description                                              |
| ------------------ | ---------------- | -------------------------------------------------------- |
| `show`             | `boolean`        | Whether split view is open.                              |
| `highlightedSysId` | `string \| null` | Row shown in split view.                                 |
| `firstRow`         | `number`         | 1-based first row of the current page; absent on page 1. |

#### NotificationDetail

Parent: `aiux-list-connected:notification` `detail`

| Field           | Type                                  | Description                                                                                                                                              |
| --------------- | ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `notifications` | `Array<{type: string; text: string}>` | Server notifications; `type` is `'info'`, `'warning'`, `'error'`, `'success'`, `'critical'`, `'low'`, `'moderate'`, `'high'`, `'positive'`, or `'ai'`. |

#### ExportActionClickedDetail

Parent: `aiux-list-connected:export-action-clicked` `detail`

| Field         | Type     | Description                      |
| ------------- | -------- | -------------------------------- |
| `table`       | `string` | Table being exported.            |
| `view`        | `string` | Current view.                    |
| `query`       | `string` | Encoded query being exported.    |
| `columns`     | `string` | Comma-separated column keys.     |
| `recordCount` | `number` | Records the export will include. |

#### UiActionClickedDetail

Parent: `aiux-list-connected:ui-action-clicked` `detail`

| Field             | Type          | Description                                                         |
| ----------------- | ------------- | ------------------------------------------------------------------- |
| `uiAction`        | `object`      | The UI action record (`sysId`, `name`, `label`, and script fields). |
| `table`           | `string`      | The list's table.                                                   |
| `rowSysId`        | `string`      | Row the action targets, when row-scoped.                            |
| `source`          | `string`      | Where the action was chosen, when known.                            |
| `placement`       | `string`      | Menu placement, when chosen from a menu.                            |
| `triggerElement`  | `HTMLElement` | Element that opened the menu, when known.                           |
| `extensionPoints` | `object`      | Opaque scripting context for running the action against this list. |

### Events

Unless noted, events bubble, are composed, and are not cancelable. Events of the inner `aiux-list`, `aiux-gallery-list`, and batch actions bar (`aiux-list:*`, `aiux-gallery-list:*`, `aiux-batch-actions-bar:*`) also bubble out of this element.

| Event                                        | `detail`                                                    | Delivery                                    | Fires when                                                                                          | Notes                                                                                   |
| -------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `aiux-list-connected:data-load-start`        | `{table: string}`                                           | Bubbles, composed                           | A browser fetch starts                                                                              | Not fired for SSR-hydrated data.                                                        |
| `aiux-list-connected:data-load-error`        | `{table: string; error: unknown}`                           | Bubbles, composed                           | A browser fetch fails                                                                               | The list shows an error overlay with Retry.                                             |
| `aiux-list-connected:query-updated`          | `{query: string}`                                           | Bubbles, composed                           | The resolved query (filters, sort, grouping) changes                                                | Write it back to `query` to persist it.                                                 |
| `aiux-list-connected:view-updated`           | `{view: string; table: string}`                             | Bubbles, composed                           | The user picks a view                                                                               | The pick is saved as the user's view preference.                                        |
| `aiux-list-connected:page-updated`           | `{firstRow: number}`                                        | Bubbles, composed                           | The page or page size changes                                                                       | `firstRow` is 1-based.                                                                  |
| `aiux-list-connected:group-sort-updated`     | `{groupSort: string}`                                       | Bubbles, composed                           | The user changes the group sort                                                                     |                                                                                         |
| `aiux-list-connected:group-expand-updated`   | `{expandedGroups: string[]}`                                | Bubbles, composed                           | The set of expanded groups changes                                                                  |                                                                                         |
| `aiux-list-connected:selection-changed`      | [`SelectionChangeDetail`](#selectionchangedetail)           | Bubbles, composed                           | Selection changes in either layout or from the batch actions bar                                    | Also closes split view.                                                                 |
| `aiux-list-connected:reference-link-clicked` | [`ReferenceLinkClickedDetail`](#referencelinkclickeddetail) | Bubbles, composed                           | A link cell, record preview, activity entry, split-view expand, or New action asks to open a record | The list does not navigate; the host opens the record.                                  |
| `aiux-list-connected:cell-edit-saved`        | [`CellEditSavedDetail`](#celleditsaveddetail)               | Bubbles, composed                           | An inline edit is written and the row reloaded                                                      |                                                                                         |
| `aiux-list-connected:new-row-created`        | [`NewRowCreatedDetail`](#newrowcreateddetail)               | Bubbles, composed                           | An insert row is saved and reloaded                                                                 |                                                                                         |
| `aiux-list-connected:split-view-changed`     | [`SplitViewChangedDetail`](#splitviewchangeddetail)         | Bubbles, composed                           | Split view opens, closes, or shows another row                                                      |                                                                                         |
| `aiux-list-connected:notification`           | [`NotificationDetail`](#notificationdetail)                 | Bubbles, composed                           | A load or edit response carries notifications                                                       | The list also shows each one as a page alert.                                           |
| `aiux-list-connected:export-action-clicked`  | [`ExportActionClickedDetail`](#exportactionclickeddetail)   | Bubbles, composed                           | The Export action is chosen                                                                         | The list opens its export dialog.                                                       |
| `aiux-list-connected:redirect`               | `{redirect: ServerActionRedirect}`                          | Bubbles, composed                           | A server UI action returns a redirect                                                               | The host navigates; `ServerActionRedirect` is from `@servicenow/aiux-client-scripting`. |
| `aiux-list-connected:filter-mode-change` | `{mode: 'simple' \| 'advanced'}` (`FilterModeChangeDetail`) | Bubbles, composed | The user clicks "Advanced filters" in the simple filter panel footer (`mode: 'advanced'`), or clicks "Basic filters" under the advanced filter and chooses Continue in the confirm dialog (`mode: 'simple'`) | Both buttons are shown only when `listOptions.showFilterModeButton` is `true`. "Basic filters" is hidden in the Kanban layout, which has no simple panel. The list does not change its own mode; the host decides. "Advanced filters" fires with no confirmation and leaves the applied query alone. Continue on "Basic filters" clears every condition and applies the empty query (`aiux-list-connected:query-updated`) before the event, so the filters stay cleared even if the host doesn't switch. Switching modes discards unapplied edits in both directions: each panel starts from the applied query, and the event does not carry the draft. Listen by event name. |
| `aiux-list-connected:ui-action-clicked`      | [`UiActionClickedDetail`](#uiactionclickeddetail)           | On the element only (no bubble), cancelable | A UI action is chosen                                                                               | Listen on the element; `preventDefault()` stops the list from running the action.       |

### Slots

None.

### Methods

| Method    | Signature  | Description                                                       |
| --------- | ---------- | ----------------------------------------------------------------- |
| `refresh` | `(): void` | Refetches the current data in place; no-op before `table` is set. |

## Integration details

### SSR

- The element renders on the server but never fetches there. Bind `.data` to a pre-fetched payload so the server and first client render show rows.
- `<aiux-list-page>` does this for you: its built-in loader fetches from the route and URL parameters and passes `.data`.
- In your own host's `static async loader(ctx)`, return `{data: await ListDataManager.fetch({table, query, view, columns, limit, offset})}` (`ListDataManager` is exported by this package) and bind `.data=${this.loaderData?.data}`; use the same `table`, `view`, `query`, and page size on the element.
- Without `.data`, the browser fetches after the first update. Panels, keyboard shortcuts, filter preferences, and the activity panel start in the browser.

### Lifecycle

- The list initializes on the first update with a non-empty `table`; `.data` is read only then.
- Changing a "Refetches" property returns to page 1; changing `query` or the filter clears selection, while paging keeps it.
- The first browser load shows a skeleton; later loads keep the header and show a body skeleton; a failed load shows an error with Retry.
- Opening split view cancels an open inline editor and blocks new ones; any selection change closes split view.
- The host is a flex column with `height: 100%`; give it a bounded height so the body scrolls with the header and footer pinned, or leave it unbounded so the page scrolls.

## Accessibility, localization, and customization

- **Accessibility:** the table, gallery, and header follow the inner `aiux-list` and `aiux-gallery-list` keyboard models. The header title level follows `headerSize`. The split-view panel is an `aside` labeled "Record preview" with a keyboard-resizable separator whose width is announced; Alt+Shift+G opens split view on the first row when `showSplitViewButton` is on. The narrow-width filter panel is a modal dialog closed with Escape.
- **Localization:** built-in strings are localized; headings, labels, and cell text come from the server.
- **Customization:** configure through `listOptions` and `layouts`. There are no slots or parts; colors follow the page's theme tokens.
