import {html, css, isServer} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';

/**
 * RAF-driven count-up number for the summary tiles.
 *
 * SSR contract: `willUpdate` seeds the displayed value with the final value on
 * the server, so the pre-hydration HTML already shows the real number and no
 * browser global is touched during `render()`.
 *
 * Accessibility: the tweening number is `aria-hidden`; the final value is
 * exposed once in visually-hidden text, so assistive tech never reads a
 * stream of intermediate numbers.
 */
@customElement('x-snc-itsm-flightd-count-up')
export default class CountUp extends AIUXElement {
  static properties = {
    value: {type: Number},
    duration: {type: Number},
    _display: {type: Number, state: true}
  };

  static styles = css`
    :host {
      display: inline-block;
      font-variant-numeric: tabular-nums;
    }
    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border-width: 0;
    }
  `;

  /** Handle of the in-flight RAF loop, 0 when idle. */
  #frame = 0;
  #disposed = false;

  constructor() {
    super();
    this.value = 0;
    this.duration = 900;
    this._display = 0;
  }

  get #reducedMotion() {
    return (
      typeof window !== 'undefined' &&
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
  }

  willUpdate(changed) {
    if (!this.hasUpdated && changed.has('value')) {
      // SSR and reduced motion both render the final number immediately.
      if (isServer || this.#reducedMotion) this._display = this.value;
    }
  }

  updated(changed) {
    if (isServer || !changed.has('value')) return;
    this.#animate(this._display, this.value);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.#disposed = true;
    // No RAF loop survives navigation.
    if (this.#frame) cancelAnimationFrame(this.#frame);
    this.#frame = 0;
  }

  #animate(from, to) {
    if (this.#frame) cancelAnimationFrame(this.#frame);
    this.#frame = 0;

    if (this.#reducedMotion || from === to) {
      this._display = to;
      return;
    }

    const started = performance.now();
    const step = now => {
      if (this.#disposed) return;
      const t = Math.min((now - started) / Math.max(this.duration, 1), 1);
      const eased = 1 - Math.pow(1 - t, 3);
      this._display = Math.round(from + (to - from) * eased);
      this.#frame = t < 1 ? requestAnimationFrame(step) : 0;
    };
    this.#frame = requestAnimationFrame(step);
  }

  render() {
    return html`<span aria-hidden="true">${this._display}</span
      ><span class="sr-only">${this.value}</span>`;
  }
}
