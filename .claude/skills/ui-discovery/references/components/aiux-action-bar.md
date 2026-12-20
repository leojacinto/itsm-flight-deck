# Action bar

> Source: `@servicenow/aiux-components-action@3.1.6` · `components/external/actions/docs/usage/aiux-action-bar.md`

`<aiux-action-bar>` renders the action nodes you pass in `columns` and
dispatches a `CustomEvent` named after a node's `action` string when the user
activates it. It performs no actions itself; the host listens for those event
names and does the work. It never changes `columns`: the host owns `active`,
`disabled`, `selected`, and badges. Menu-open and interaction feedback
(e.g. active styling on a button chosen from a menu) are internal.

Built in: measured overflow into a per-column "More actions" menu, pinned
items, dropdown and split-button flyout menus (with submenus when collapsed
into overflow), roving-tabindex keyboard navigation, tooltips, badges, and
status dots.

## Import

```js
import '@servicenow/aiux-components-action';
```

## Usage

### Minimal complete example

```ts
import {html} from 'lit';
import {customElement, state} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux-components-core';
import '@servicenow/aiux-components-action';

@customElement('my-list-toolbar')
export class MyListToolbar extends AIUXElement {
  @state() private _compact = false;
  @state() private _sort: 'asc' | 'desc' = 'asc';

  private get _columns() {
    return [
      {
        id: 'view-actions',
        overflow: true,
        items: [
          {
            id: 'compact',
            type: 'button',
            label: 'Compact',
            icon: 'menu-outline',
            action: 'my-compact',
            active: this._compact,
            displayOption: 'pinned'
          },
          {id: 'div-1', type: 'divider'},
          {
            id: 'sort',
            type: 'dropdown',
            label: 'Sort',
            items: [
              {
                id: 'asc',
                label: 'Ascending',
                action: 'my-sort',
                selected: this._sort === 'asc'
              },
              {
                id: 'desc',
                label: 'Descending',
                action: 'my-sort',
                selected: this._sort === 'desc'
              }
            ]
          }
        ]
      }
    ];
  }

  render() {
    return html`
      <aiux-action-bar
        aria-label="View options"
        .columns=${this._columns}
        @my-compact=${() => (this._compact = !this._compact)}
        @my-sort=${(e: CustomEvent) => (this._sort = e.detail.id)}
      ></aiux-action-bar>
    `;
  }
}
```

**What happens:** overflow is calculated in the browser; items that do not fit
move into the "More actions" menu (Compact is pinned and never moves). The
Compact pressed state and the Sort checkmark follow `active` and `selected`,
so the handlers must update them.

### Additional patterns

Host content in the bar (e.g. a search input) with a slot node:

```js
html`
  <aiux-action-bar
    .columns=${[{id: 'main', items: [{id: 'search', type: 'slot', focusable: true}]}]}
  >
    <input slot="search" type="search" placeholder="Search" />
  </aiux-action-bar>
`;
```

## API

### Properties and attributes

Set `columns` and `hostRoot` with property bindings.

| Property        | Attribute        | Type                         | Default        | Update behavior                                                                                                                                                                  | Description                                                                                                                                               |
| --------------- | ---------------- | ---------------------------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `columns`       | `columns`        | `Column[]`                   | `[]`           | Re-measures when any column or item `id` is added, removed, or reordered; other changes (labels, icons, `disabled`, `active`, `selected`, badges) re-render without re-measuring | Content of the bar. Each column takes an equal share of the main axis and overflows independently.                                                        |
| `size`          | `size`           | `'sm' \| 'md' \| 'lg'`       | `'sm'`         | Updates immediately and re-measures                                                                                                                                              | Button, icon, and badge size. Menus use small size for `sm`, medium otherwise.                                                                            |
| `orientation`   | `orientation`    | `'horizontal' \| 'vertical'` | `'horizontal'` | Updates immediately and re-measures                                                                                                                                              | `vertical` stacks items top to bottom and measures overflow on height.                                                                                    |
| `tabNavigation` | `tab-navigation` | `boolean`                    | `false`        | Updates immediately                                                                                                                                                              | `false`: one Tab stop, arrow keys move between items, container has `role="toolbar"`. `true`: every item is its own Tab stop; no `toolbar` role or label. |
| `ariaLabel`     | `aria-label`     | `string`                     | `''`           | Updates immediately                                                                                                                                                              | Toolbar label; falls back to localized "Action bar". Ignored when `tabNavigation` is `true`.                                                              |
| `hostRoot`      | property only    | `HTMLElement`                | `undefined`    | Applied on next render                                                                                                                                                           | A wrapper element that receives the same inline `max-width`/`min-width` (vertical: height) the bar sets on itself.                                        |

### Events

Action events have no fixed name: each is named by the activated node's
`action` string.

| Event                             | `detail`            | Delivery                          | Fires when                                                                                                                                                 | Notes                                                                                                                                                                                            |
| --------------------------------- | ------------------- | --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `<node.action>`                   | `ActionEventDetail` | Bubbles, composed, not cancelable | The user clicks (or presses Enter/Space on) an enabled `button`, a split button's primary part, the custom overflow button, or an item in any flyout menu. | Not fired for dropdown triggers, disabled nodes, or nodes with an empty `action`. A split button collapsed into overflow opens a submenu whose first item fires the split button's own `action`. |
| `aiux-action-bar:dropdown-opened` | `{id: string}`      | Bubbles, composed, not cancelable | A `dropdown` trigger receives pointerdown, Enter, or Space while its menu is closed, before the menu paints.                                               | Use it to refresh the dropdown's items (e.g. `disabled`) before they show. Not fired for split-button carets, the overflow button, or dropdowns collapsed into overflow.                         |
| `actionbar-dropdown-opened`       | `{id: string}`      | Bubbles, composed, not cancelable | Same moment, just before `aiux-action-bar:dropdown-opened`.                                                                                                | Legacy name, marked deprecated in the source.                                                                                                                                                    |

The flyout menus' cancelable `aiux-sn-popover:open-request` and
`aiux-sn-popover:close-request` events bubble out of the bar; a page-level
listener that calls `preventDefault()` on them also keeps this bar's menus
from opening or closing.

### Slots

- Named slots, one per `slot` node: the slot name is the node's `id`. Put
  content in the light DOM with `slot="<id>"`.

### Methods

None.

### Data shapes

```ts
interface Column {
  id: string;
  items: Array<
    ButtonNode | DropdownNode | SplitButtonNode | DividerNode | SlotNode
  >;
  overflow?: boolean; // default false: nothing moves to a menu, `displayOption: 'overflow'` items are not rendered, and items that do not fit are not hidden
  overflowButtonConfig?: ButtonNode; // replaces the default ellipsis "More actions" trigger; clicking it opens the menu and fires its `action`
  styles?: Record<string, string>; // inline CSS applied to the column's flex container
}

interface BaseNode {
  id: string; // unique across all columns; used for events, measurement, and focus
  displayOption?: 'default' | 'pinned' | 'overflow';
  // default: moves to overflow when it does not fit; once one item does not fit, all later default items move too
  // pinned: never moves to overflow
  // overflow: always in the overflow menu (after items moved there by fit)
  disabled?: boolean;
  tooltip?: string; // hover tooltip on the inline button and the overflow menu item
  ariaConfiguration?: Record<string, string>; // set as attributes on the button, e.g. {'aria-label': 'Save'}
  label?: string; // no label renders a square icon-only button
  icon?: string; // icon name, e.g. 'save-outline'
  variant?: 'primary' | 'secondary' | 'destructive' | 'tertiary' | 'bare'; // no variant: default button style
}

interface ButtonNode extends BaseNode {
  type: 'button';
  action: string; // event name dispatched on activation
  active?: boolean; // active styling; also sets aria-pressed when defined
  badgeValue?: string; // badge at the top-right corner (aria-hidden)
  statusIndicator?: boolean; // dot at the top-right corner; ignored when badgeValue is set
}

interface DropdownNode extends BaseNode {
  type: 'dropdown'; // trigger with a chevron; opens a menu, fires no action itself
  items: MenuItem[];
  heading?: {label: string; icon?: string}; // title at the top of the menu; not shown once collapsed into overflow
}

interface SplitButtonNode extends BaseNode {
  type: 'split-button'; // primary button fires `action`; the caret opens `items`
  action: string;
  active?: boolean; // active styling on the primary part
  items: MenuItem[];
}

interface DividerNode extends BaseNode {
  type: 'divider'; // separator; in the overflow menu it starts a new group
}

interface SlotNode {
  id: string; // slot name
  type: 'slot';
  focusable: boolean; // true: joins arrow-key navigation (focus goes to the first focusable slotted element). false: slotted content is inert (not clickable or focusable)
  // always visible; never moves to overflow
}

type MenuItem = MenuButtonNode | {type: 'divider'; id?: string};

interface MenuButtonNode {
  id: string;
  label: string;
  action: string;
  icon?: string;
  disabled?: boolean;
  tooltip?: string;
  ariaConfiguration?: Record<string, string>;
  selected?: boolean; // a divider-separated group with any selected item becomes single-select: checkmark, and `-outline` icons swap to `-fill`. Not shown inside the overflow menu.
}

interface ActionEventDetail {
  id: string; // id of the activated node or menu item
  action: ButtonNode | SplitButtonNode | MenuButtonNode; // the object from `columns`
  target: HTMLElement; // the clicked button, or the menu's trigger button for menu items (inside the bar's shadow root)
}
```

## Integration details

### SSR

The server renders every non-`overflow` item; dropdown and split-button
triggers render without their menus. Overflow, menus, and tooltips are
calculated in the browser.

### Lifecycle

- Recomputes which items fit whenever the host element is resized.
- Disconnecting stops resize tracking; reconnecting restarts it.

### Sizing and layout

- `display: block`. After measuring, the bar sets inline `max-width` (all
  items) and `min-width` (pinned items plus the overflow button) on itself
  and `hostRoot`; `vertical` sets `max-height`/`min-height` instead.
- Horizontal items are right-aligned in each column and never wrap.
- `vertical` needs a bounded height on the host for overflow to work.
- When pinned items plus the overflow button do not fit, that column flips
  axis and stacks them.
- Menus render in a layer appended to `document.body`, so ancestor
  `overflow: hidden` does not clip them.

## Accessibility, localization, and customization

- **Accessibility:** icon-only nodes need `ariaConfiguration: {'aria-label': ...}`;
  `tooltip` is not the accessible name. Badges are `aria-hidden`, so put a
  count in the label. With `tabNavigation` off, ArrowLeft/ArrowRight move and
  wrap (also in `vertical`); a split button is two stops; Escape in a slotted
  input returns focus to the slot. Menus support ArrowUp/ArrowDown, Home/End,
  type-ahead, Enter/Space, ArrowRight/ArrowLeft for submenus, and close on
  Escape, Tab, or outside click, returning focus to the trigger.
- **Localization:** "More actions", "More options" (split caret), "Action bar",
  and "Menu" are localized. The " group" suffix on a collapsed split button's
  overflow label is hard-coded English. Translate all node labels, tooltips,
  and ARIA values yourself.
- **Customization:** `variant`, `size`, and `Column.styles` only. The toolbar
  focus ring uses `--color-primary` and `--radius-field`. No CSS parts or
  component custom properties.
