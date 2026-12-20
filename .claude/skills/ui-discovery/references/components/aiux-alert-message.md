# Alert message

> Source: `@servicenow/aiux-components-alert@3.1.2` · `components/external/alert/docs/usage/aiux-alert-message.md`

`<aiux-alert-message>` shows a title, a message, and optional slotted content
with a type-specific color and icon, and announces them to screen readers.
When `dismissible`, it can close itself (button or timer) and reports it with
`alert-dismiss`. A dismissed alert only fades out; removing it is the host's
job. The event fires as the fade starts, not when it ends.

Built in: close button, auto-dismiss with a progress bar and a pause/resume
button, optional initial focus (`autofocusControls`, off by default), and reduced-motion handling that
follows the user's animation preference. `message` is plain text; links and
other HTML go in the default slot.

## Import

```js
import '@servicenow/aiux-components-alert';
```

## Usage

### Minimal complete example

```ts
import {html} from 'lit';
import {customElement, state} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux-components-core';
import '@servicenow/aiux-components-alert';

@customElement('my-save-status')
export class MySaveStatus extends AIUXElement {
  @state() private _showAlert = true;

  render() {
    return this._showAlert
      ? html`
          <aiux-alert-message
            type="success"
            alert-title="Saved"
            message="Changes saved."
            dismissible
            duration="8000"
            @alert-dismiss=${() => (this._showAlert = false)}
          >
            <a class="aiux-link" href="/now/history">View history</a>
          </aiux-alert-message>
        `
      : null;
  }
}
```

**What happens:** on first render, the alert announces "Saved" and "Changes
saved." to screen readers and leaves focus where it is; the slotted "View
history" link is not announced. After 8 seconds (unless paused), the alert
starts hiding and fires `alert-dismiss` immediately; this host removes it at
once, so no fade shows.

### Additional patterns

Ambient alert that must not take focus, with an action button (`_retry` is
your application's handler):

```js
html`
  <aiux-alert-message
    type="warning"
    alert-title="Connection lost"
    message="Changes will sync when you are back online."
  >
    <button class="aiux-btn aiux-btn-sm mt-2" @click=${this._retry}>
      Retry
    </button>
  </aiux-alert-message>
`;
```

Re-show a dismissed alert, or restart its timer when the same event repeats:

```js
html`<aiux-alert-message .resetKey=${this._resetKey} ...></aiux-alert-message>`;
this._resetKey += 1; // when the event repeats; not a method on the element
```

## API

### Properties and attributes

`icon` and `duration` are admin-overridable per placement; an admin value takes precedence over the host binding. A changed duration still requires `resetKey` to take effect on an active alert.

| Property            | Attribute            | Type                 | Default  | Update behavior                                                          | Description                                                                                                                                                                                                                                                                                                                                                     |
| ------------------- | -------------------- | -------------------- | -------- | ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`              | `type`               | `AlertType`          | `'info'` | Updates immediately                                                      | Color and default icon. Unknown values render as `info`.                                                                                                                                                                                                                                                                                                        |
| `alertTitle`        | `alert-title`        | `string`             | `''`     | Updates immediately                                                      | Bold title above the message.                                                                                                                                                                                                                                                                                                                                   |
| `message`           | `message`            | `string`             | `''`     | Updates immediately                                                      | Plain text. Any markup, `<a>` and `<br />` included, shows as literal text. Put HTML in the default slot (see below).                                                                                                                                                                                                                                           |
| `icon`              | `icon`               | `string` (icon name) | `''`     | Updates immediately                                                      | Replaces the type's default icon.                                                                                                                                                                                                                                                                                                                               |
| `dismissible`       | `dismissible`        | `boolean`            | `false`  | Read at first render and on `resetKey` change; mid-alert changes ignored | Shows the close button. Required for auto-dismiss. Any mid-alert change logs a warning (once per page) and has no effect until `resetKey` changes.                                                                                                                                                                                                              |
| `duration`          | `duration`           | `number` (ms)        | `0`      | Read at first render and on `resetKey` change; mid-alert changes ignored | With `dismissible`, dismisses after this time and shows the pause button and progress bar. `0` disables. Values below `5000` log a warning, since the user may not reach pause in time. Changing it mid-alert logs a warning (once per page) and has no effect on the timer, progress bar or pause button; set `duration`, then change `resetKey`, to apply it. |
| `resetKey`          | `reset-key`          | `number`             | `0`      | On change                                                                | Changing it to a new value > 0 re-shows a dismissed alert, clears the paused state, restarts the timer and progress bar with the current `dismissible` and `duration`, and, when `autofocusControls` is set, re-applies initial focus. The value present at first render does not trigger this.                                                                 |
| `autofocusControls` | `autofocus-controls` | `boolean`            | `false`  | First render and `resetKey` changes                                      | When `true`, moves focus to the first focusable slotted element, else the pause or close button. Setting it `true` logs a warning, since autofocusing an alert is discouraged; use dialog messages instead when autofocus is actually needed.                                                                                                                   |

HTML content (links, line breaks, lists) goes in the default slot. The host
owns it, and the alert does not announce slotted text by default (add your own live region inside the slotted content to opt in):

- Sanitize HTML from a server, script, or user input before rendering it;
  never pass an unsanitized string to `unsafeHTML()` or `innerHTML`.
- Style it: slotted content uses the host's CSS, not the alert's.

### Events

| Event           | `detail`                             | Delivery                          | Fires when                                                             | Notes                                                                    |
| --------------- | ------------------------------------ | --------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `alert-dismiss` | `{type}`: the `type` property as set | Bubbles, composed, not cancelable | The close button is clicked, the timer ends, or `dismiss()` is called. | Fires again on each later `dismiss()` call, even when already dismissed. |

### Slots

- Default: extra content below the message, such as action buttons, links, or
  other HTML (see the host's responsibilities above).

### Methods

| Method      | Effect                                                                                                       |
| ----------- | ------------------------------------------------------------------------------------------------------------ |
| `dismiss()` | Starts the fade-out, stops the timer, and fires `alert-dismiss` synchronously. Works when not `dismissible`. |

### Data shapes

```ts
type AlertType =
  | 'info'
  | 'success'
  | 'warning'
  | 'error'
  | 'critical'
  | 'high'
  | 'moderate'
  | 'positive'
  | 'low'
  | 'ai'
  | 'primary'
  | 'accent';
```

`AlertType` and `AlertDismissDetail` (the `alert-dismiss` detail shape) are exported as types from the package entry; use a separate `import type` line.

## Integration details

### SSR

The alert renders on the server. The timer and initial
focus start in the browser.

### Lifecycle

Removing the element stops the timer, and an element that is detached when its first update runs arms nothing until it is re-attached. Re-attaching a visible alert restarts the
timer from zero, unpaused (elapsed time and pause state are not saved across a
detach), so the pause button reads "Pause auto-dismiss" again. The alert keeps
the `duration` and `dismissible` it started with; a change made while detached
is not applied until `resetKey` changes. A dismissed alert stays dismissed;
change `resetKey` to re-show it.

### Timer configuration

`duration` and `dismissible` are captured when the alert first renders and
when `resetKey` changes to a new value greater than zero. Changes made during
an alert, including while detached, take effect only after that reset. Set the
new values before changing `resetKey`.

Auto-dismiss requires a visible alert, a positive duration and `dismissible`.
Changing `duration` to zero or `dismissible` to false does not stop an active
countdown until reset; use `dismiss()` to end it immediately. Reattaching a
visible alert restarts the full captured duration. Durations above
`2147483647` ms (about 24.8 days), including `Infinity`, use that maximum.

### Sizing and layout

- `display: block`; the alert fills its container's width and wraps long
  text.
- A dismissed alert fades out, then is `display: none` and inert, so it takes
  no space. It stays in the DOM until the host removes it.

## Accessibility, localization, and customization

- **Accessibility:** `role="alert"` on a wrapper around the title and
  message announces them assertively on render and when they change. Slotted
  content is outside this region and is not announced by default; add your
  own live region inside it to opt in. The pause and close buttons render outside this region, so they
  are not part of the announcement; they're reachable via normal focus/Tab
  navigation, each with its own `aria-label`. Pausing and resuming are
  announced separately and politely. Pause is available only through the
  pause button. Alerts do not take focus by default; `autofocusControls`
  logs a warning when set `true`, since autofocusing an alert is
  discouraged, use dialog messages instead when autofocus is actually
  needed.
- **Localization:** control labels and announcements are localized.
  `alertTitle` and `message` are the caller's to translate.
- **Customization:** CSS parts `alert` (container), `content` (title,
  message, and slot), and `dismiss-button`. The pause button has no part.
  Colors come from the DaisyUI theme. With the `staggered` attribute on the
  host, the entry transition is delayed by `--stagger-tight` ×
  `--stagger-index`.
