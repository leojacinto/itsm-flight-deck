# Date range picker

> Source: `@servicenow/aiux-components-date-range-picker@3.0.5` · `components/external/date-range-picker/docs/usage/aiux-date-range-picker.md`

`<aiux-date-range-picker>` opens a popup with presets, date inputs and a
calendar. Selections are pending until Apply; the host handles the applied
range to filter or reload its own data. The picker does not fetch records.
Clear immediately clears the applied range and leaves the popup open.
Cancel, Escape and an outside click discard unapplied edits.

## Import

```js
import '@servicenow/aiux-components-date-range-picker';
```

## Usage

### Minimal complete example

```ts
import {html} from 'lit';
import {customElement, state} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux-components-core';
import '@servicenow/aiux-components-date-range-picker';

interface AppliedRange {
  start: string;
  end: string;
  dynamicTimeRange: string;
}

@customElement('my-report-date-filter')
export class MyReportDateFilter extends AIUXElement {
  @state() private _range: AppliedRange = {
    start: '',
    end: '',
    dynamicTimeRange: ''
  };

  private _onApply(e: CustomEvent<AppliedRange>) {
    this._range = e.detail;
    // Use this range when requesting the report's data.
  }

  private _onClear() {
    this._range = {start: '', end: '', dynamicTimeRange: ''};
    // Reload the report without a date filter.
  }

  render() {
    return html`
      <aiux-date-range-picker
        default-label="Report dates"
        .start=${this._range.start}
        .end=${this._range.end}
        .dynamicTimeRange=${this._range.dynamicTimeRange}
        @date-filter-apply=${this._onApply}
        @date-filter-clear=${this._onClear}
      ></aiux-date-range-picker>
      <p>${this._range.start} ${this._range.end}</p>
    `;
  }
}
```

**What happens:** Apply updates the trigger label, closes the popup, and
reports the selected dates. The example retains them in host state. Clear
resets both the picker and that state. Updating `start`, `end` or
`dynamicTimeRange` programmatically updates the applied selection without
firing `date-filter-apply`; reopening starts from that selection.

### Additional patterns

Custom presets, including a labelled group. Set arrays with property bindings:

```js
html`<aiux-date-range-picker
  date-filter-view="reldates-only"
  .dateRangePresets=${[
    {
      id: 'q1',
      label: 'Q1 2026',
      payload: {start: '2026-01-01', end: '2026-03-31'}
    },
    {
      label: 'Fiscal',
      items: [
        {
          id: 'fy26',
          label: 'FY26',
          payload: {start: '2025-07-01', end: '2026-06-30'}
        }
      ]
    }
  ]}
  @date-filter-apply=${onApply}
></aiux-date-range-picker>`;
```

When controlling `open`, reset the host's boolean on
`aiux-date-range-picker:close`. User dismissal does not write back to the
public `open` property; leaving it `true` prevents a later assignment of
`true` from reopening the popup. Use `.open=${booleanValue}`, not
`open="false"`.

## API

### Properties and attributes

No attributes reflect. `dateFormat`, `dateFilterView`, `presetsLabel` and
`defaultLabel` are admin-overridable per placement; an admin value takes
precedence over the value supplied by the host.

| Property            | Attribute                   | Type                                                        | Default               | Description                                                                                                                                    |
| ------------------- | --------------------------- | ----------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `dateRangePresets`  | `date-range-presets` (JSON) | `PresetOption[]`                                            | `[]`                  | Presets or groups. Empty uses the eight built-in ranges. Assign a new array to update.                                                         |
| `dynamicTimeRange`  | `dynamic-time-range`        | `string`                                                    | `''`                  | Applied preset ID, or `'custom'` for calendar or typed dates.                                                                                  |
| `start`             | `start`                     | `string`                                                    | `''`                  | Applied start date as `YYYY-MM-DD`.                                                                                                            |
| `end`               | `end`                       | `string`                                                    | `''`                  | Applied end date as `YYYY-MM-DD`.                                                                                                              |
| `dateFormat`        | `date-format`               | `string`                                                    | `'DD Mon YYYY'`       | Display pattern for the trigger and date inputs; parsing limits below.                                                                         |
| `dateFilterView`    | `date-filter-view`          | `'calendar-reldates' \| 'calendar-only' \| 'reldates-only'` | `'calendar-reldates'` | Calendar with presets, calendar only, or presets only.                                                                                         |
| `presetsLabel`      | `presets-label`             | `string`                                                    | `''`                  | Preset list heading. Empty uses localized "Active during".                                                                                     |
| `defaultLabel`      | `default-label`             | `string`                                                    | `''`                  | Trigger label with no range. Empty uses localized "Date range".                                                                                |
| `enableFutureDates` | `enable-future-dates`       | `boolean`                                                   | `false`               | Enables future days in the calendar and changes the end of built-in Last 3/6 months presets. This is not a validator for host-supplied ranges. |
| `popupDirection`    | `popup-direction`           | `'auto' \| 'left' \| 'right'`                               | `'auto'`              | Alignment chosen when opening. Auto fits the popup to the available viewport space; left/right anchor that edge to the trigger.                |
| `open`              | `open`                      | `boolean`                                                   | `false`               | Opens or closes the popup when changed. Synchronize on the close event when controlling it.                                                    |

The built-in ranges are Last 7 days, Last week, Last 30 days, Last month,
Last 3 months, Last 6 months, Last year and Year-to-date. Their dates are
recomputed when opening. Last week is Monday through Sunday. Last 3/6 months
start on the first of the month three/six months back and end today, or at
the end of the current month when `enableFutureDates` is true.

`dateFormat` supports `YYYY`, `MM`, `DD`, `Mon` (localized short month),
`HH` and `mm`. Other text is literal. Typed input accepts `DD Mon YYYY`,
`YYYY-MM-DD` and slash dates. Slash order is month/day/year only when
`dateFormat` is exactly `MM/DD/YYYY`, otherwise day/month/year. Invalid dates
show a field error and disable Apply. Events always report `YYYY-MM-DD`,
independent of the display pattern.

### Events

All events bubble, cross shadow boundaries and are not cancelable.

| Event                          | `detail`       | Fires when                                                                                              |
| ------------------------------ | -------------- | ------------------------------------------------------------------------------------------------------- |
| `date-filter-apply`            | `AppliedRange` | Apply commits the selection, after the popup closes.                                                    |
| `date-filter-clear`            | `null`         | Clear immediately empties the applied and pending selection. The popup stays open.                      |
| `aiux-date-range-picker:close` | `null`         | An open popup closes: trigger toggle, Apply, Cancel, Escape, outside click, or setting `open` to false. |

### Slots and methods

No public slots or component-specific methods. Use properties and events.

### Data shapes

These are structural shapes for host code, not named exports from the package.

```ts
interface PresetOption {
  id?: string; // unique ID for a selectable preset
  label: string;
  payload?: {start: string; end: string}; // YYYY-MM-DD
  items?: PresetOption[]; // grouped presets
}

interface AppliedRange {
  start: string;
  end: string;
  dynamicTimeRange: string;
}
```

## Integration details

The host is `inline-block`. The popup is positioned below the trigger inside
its shadow root, so an ancestor's overflow clipping can hide it. Allow room
for the popup rather than putting the picker inside a clipped container.

## Accessibility, localization, and customization

The trigger exposes its expanded state and opens a labelled dialog. Opening
moves focus into it; Apply, Cancel and Escape return focus to the trigger.
The calendar supports keyboard date navigation. Supply a meaningful
`defaultLabel` and translate custom preset labels in the host.

Calendar month/day names and typed month names follow the platform session
locale, falling back to `en-US`. Built-in labels and validation messages are
localized. Colors use the page theme; there are no public CSS parts.
