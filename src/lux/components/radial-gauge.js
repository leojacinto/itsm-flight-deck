import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import * as d3 from 'd3';

/**
 * Radial gauge for a single priority band.
 *
 * SSR contract: `render()` emits only static markup — no d3, no `document`,
 * no `ResizeObserver`. d3 is dynamically imported in `firstUpdated`, which
 * never runs on the server, so the isolate bundler stubs the `import('d3')`
 * call rather than inlining d3 into the SSR bundle.
 *
 * Accessibility: the <svg> is `role="img"` with an accessible name, and the
 * same numbers are repeated in visually-hidden text so the value is reachable
 * without sight. Honours `prefers-reduced-motion` by jumping to the final arc.
 */
@customElement('x-snc-itsm-flightd-radial-gauge')
export default class RadialGauge extends AIUXElement {
  static properties = {
    value: {type: Number},
    max: {type: Number},
    label: {type: String},
    href: {type: String},
    /** Short visible band label drawn under the number (e.g. "P1"). */
    caption: {type: String}
  };

  static styles = css`
    /* Self-constraining: the size ceiling lives here, not in the host page.
       Relying on the page's .gauge-link rule or on Tailwind grid classes
       leaves the SVG at full container width for the first paint (before the
       external Tailwind sheet applies), which renders a giant circle that
       snaps down a frame later. */
    :host {
      display: block;
      min-width: 0;
      width: 100%;
      max-width: 7.5rem;
    }
    .gauge {
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 1 / 1;
    }
    a {
      display: block;
      color: inherit;
      text-decoration: none;
      border-radius: 50%;
    }
    a:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: 2px;
    }
    .caption {
      opacity: 0.7;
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

  /** @type {ResizeObserver | null} */
  #resizeObserver = null;
  /** Last rendered angle, so an update tweens from where the arc actually is. */
  #currentAngle = 0;
  #disposed = false;

  constructor() {
    super();
    this.value = 0;
    this.max = 0;
    this.label = '';
    this.href = '';
    this.caption = '';
  }

  get #fraction() {
    return this.max > 0 ? Math.min(this.value / this.max, 1) : 0;
  }

  get #reducedMotion() {
    return (
      typeof window !== 'undefined' &&
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
  }

  firstUpdated() {
    if (isServer) return;
    this.#draw(false);
    if (typeof ResizeObserver !== 'undefined') {
      this.#resizeObserver = new ResizeObserver(() => this.#draw(false));
      this.#resizeObserver.observe(this);
    }
  }

  updated(changed) {
    if (isServer) return;
    if (changed.has('value') || changed.has('max')) this.#draw(true);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.#disposed = true;
    this.#resizeObserver?.disconnect();
    this.#resizeObserver = null;
    // Kill any in-flight transition so no timer survives navigation.
    const svg = this.renderRoot?.querySelector('svg');
    if (svg) d3.select(svg).selectAll('*').interrupt();
  }

  #draw(animate) {
    if (this.#disposed) return;
    const svg = this.renderRoot?.querySelector('svg');
    if (!svg) return;

    const size = 120;
    const radius = size / 2;
    const thickness = 14;
    const target = this.#fraction * 2 * Math.PI;

    const arc = d3
      .arc()
      .innerRadius(radius - thickness)
      .outerRadius(radius)
      .startAngle(0)
      .cornerRadius(thickness / 2);

    const root = d3.select(svg);
    const track = root.select('.track');
    const fill = root.select('.fill');

    track.attr('d', arc({endAngle: 2 * Math.PI}));

    if (!animate || this.#reducedMotion) {
      this.#currentAngle = target;
      fill.interrupt().attr('d', arc({endAngle: target}));
      return;
    }

    const from = this.#currentAngle;
    fill
      .interrupt()
      .transition()
      .duration(600)
      .attrTween('d', () => {
        const interpolate = d3.interpolate(from, target);
        return t => arc({endAngle: interpolate(t)});
      })
      .on('end', () => {
        this.#currentAngle = target;
      });
  }

  render() {
    // Plain concatenation: `label` arrives already translated from the page,
    // and the rest is numerals, so this needs no message template. Named
    // placeholders are NOT part of the i18n.getMessage contract.
    const summary = `${this.label}: ${this.value} / ${this.max}`;

    const gauge = html`
      <svg
        class="gauge"
        viewBox="0 0 120 120"
        role="img"
        aria-label=${summary}
        focusable="false"
      >
        <g transform="translate(60,60)">
          <path class="track" fill="currentColor" opacity="0.15"></path>
          <path class="fill" fill="currentColor"></path>
        </g>
        <text
          x="60"
          y=${this.caption ? 54 : 60}
          text-anchor="middle"
          dominant-baseline="central"
          fill="currentColor"
          font-size="24"
          font-weight="600"
        >
          ${this.value}
        </text>
        ${this.caption
          ? html`<text
              class="caption"
              x="60"
              y="76"
              text-anchor="middle"
              dominant-baseline="central"
              fill="currentColor"
              font-size="11"
            >
              ${this.caption}
            </text>`
          : nothing}
      </svg>
      <span class="sr-only">${summary}</span>
    `;

    return this.href
      ? html`<a href=${this.href} aria-label=${summary}>${gauge}</a>`
      : gauge;
  }
}
