import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import * as d3 from 'd3';

/**
 * Horizontal bar chart of my open work by state, with keyed enter/update/exit
 * transitions.
 *
 * d3 is imported statically on purpose. A dynamic `import('d3')` leaves a bare
 * specifier in the browser bundle that the platform's module loader cannot
 * resolve, so the chart silently never drew. A static import is bundled by
 * Rollup into the page chunk, and d3 touches no DOM at module scope, so SSR
 * stays safe as long as drawing happens behind an `isServer` guard.
 *
 * Accessibility: the <svg> carries role="img" and an accessible name, and the
 * same numbers are available in a <details> data table so the information is
 * reachable without sight. Reduced motion jumps to the final layout.
 */
@customElement('x-snc-itsm-flightd-state-bar-chart')
export default class StateBarChart extends AIUXElement {
  static properties = {
    /** `[{key, label, value, href}]` */
    items: {type: Array},
    label: {type: String}
  };

  static styles = css`
    :host {
      display: block;
      min-width: 0;
      color: inherit;
    }
    .chart {
      display: block;
      width: 100%;
      min-width: 0;
      overflow: hidden;
    }
    svg {
      display: block;
      max-width: 100%;
      /* 30px per row — reserved before #draw() sets the real height. */
      height: auto;
    }
    .bar {
      fill: currentColor;
      opacity: 0.75;
    }
    .bar:hover {
      opacity: 1;
    }
    .bar-label,
    .bar-value {
      fill: currentColor;
      font-size: 0.6875rem;
    }
    .bar-value {
      font-variant-numeric: tabular-nums;
    }
    a:focus-visible,
    summary:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: 2px;
      border-radius: 2px;
    }
    details {
      margin-top: 0.5rem;
      font-size: 0.75rem;
    }
    summary {
      cursor: pointer;
      opacity: 0.8;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 0.25rem;
    }
    caption {
      text-align: start;
      opacity: 0.7;
      padding-block: 0.25rem;
    }
    th,
    td {
      text-align: start;
      padding: 0.25rem;
      border-bottom: 1px solid currentColor;
      border-color: color-mix(in srgb, currentColor 20%, transparent);
    }
    td.num {
      text-align: end;
      font-variant-numeric: tabular-nums;
    }
  `;

  /** @type {ResizeObserver | null} */
  #resizeObserver = null;
  #disposed = false;

  constructor() {
    super();
    this.items = [];
    this.label = '';
  }

  get #rows() {
    return Array.isArray(this.items) ? this.items : [];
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
    this.#draw(true);
    if (typeof ResizeObserver !== 'undefined') {
      this.#resizeObserver = new ResizeObserver(() => this.#draw(false));
      this.#resizeObserver.observe(this);
    }
  }

  updated(changed) {
    if (isServer) return;
    if (changed.has('items')) this.#draw(true);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.#disposed = true;
    this.#resizeObserver?.disconnect();
    this.#resizeObserver = null;
    const svg = this.renderRoot?.querySelector('svg');
    if (svg) d3.select(svg).selectAll('*').interrupt();
  }

  #summary() {
    const total = this.#rows.reduce((sum, row) => sum + (row.value || 0), 0);
    return `${this.label}: ${total} ${i18n.getMessage('open records')}`;
  }

  #draw(animate) {
    if (this.#disposed) return;
    const svg = this.renderRoot?.querySelector('svg');
    const wrap = this.renderRoot?.querySelector('.chart');
    const rows = this.#rows;
    if (!svg || !wrap || rows.length === 0) return;

    const width = Math.max(wrap.clientWidth || 0, 240);
    const rowHeight = 30;
    const height = rows.length * rowHeight;
    const labelWidth = Math.min(Math.max(width * 0.34, 72), 130);
    const valueWidth = 28;
    const trackWidth = Math.max(width - labelWidth - valueWidth, 40);

    svg.setAttribute('width', String(width));
    svg.setAttribute('height', String(height));

    const peak = rows.reduce((max, row) => Math.max(max, row.value || 0), 1);
    const x = d3.scaleLinear().domain([0, peak]).range([0, trackWidth]);
    const y = d3
      .scaleBand()
      .domain(rows.map(row => row.key))
      .range([0, height])
      .padding(0.22);

    const motion = animate && !this.#reducedMotion;
    const duration = motion ? 600 : 0;
    const root = d3.select(svg);

    // Keyed join on state key: states appear and disappear as work moves, so
    // enter/update/exit all need to be handled rather than rebuilt.
    root
      .selectAll('a.row')
      .data(rows, row => row.key)
      .join(
        enter => {
          const group = enter
            .append('a')
            .attr('class', 'row')
            .attr('href', row => row.href || null)
            .attr('aria-label', row =>
              `${row.label}: ${row.value}`
            );
          group.style('opacity', 0).transition().duration(duration).style('opacity', 1);

          group
            .append('text')
            .attr('class', 'bar-label')
            .attr('x', 0)
            .attr('y', row => (y(row.key) || 0) + y.bandwidth() / 2 + 4)
            .text(row => row.label);

          group
            .append('rect')
            .attr('class', 'bar')
            .attr('x', labelWidth)
            .attr('y', row => y(row.key) || 0)
            .attr('height', y.bandwidth())
            .attr('rx', 3)
            .attr('width', 0)
            .transition()
            .duration(duration)
            .ease(d3.easeCubicOut)
            .attr('width', row => Math.max(x(row.value || 0), 2));

          group
            .append('text')
            .attr('class', 'bar-value')
            .attr('text-anchor', 'end')
            .attr('x', width)
            .attr('y', row => (y(row.key) || 0) + y.bandwidth() / 2 + 4)
            .text(row => row.value);

          return group;
        },
        update => {
          update.attr('href', row => row.href || null);
          update
            .select('text.bar-label')
            .transition()
            .duration(duration)
            .attr('y', row => (y(row.key) || 0) + y.bandwidth() / 2 + 4)
            .text(row => row.label);
          update
            .select('rect.bar')
            .transition()
            .duration(duration)
            .ease(d3.easeCubicOut)
            .attr('x', labelWidth)
            .attr('y', row => y(row.key) || 0)
            .attr('height', y.bandwidth())
            .attr('width', row => Math.max(x(row.value || 0), 2));
          update
            .select('text.bar-value')
            .transition()
            .duration(duration)
            .attr('x', width)
            .attr('y', row => (y(row.key) || 0) + y.bandwidth() / 2 + 4)
            .text(row => row.value);
          return update;
        },
        exit =>
          exit
            .transition()
            .duration(duration)
            .style('opacity', 0)
            .remove()
      );
  }

  #renderTable() {
    return html`
      <details>
        <summary>${i18n.getMessage('Show data table')}</summary>
        <table>
          <caption>
            ${this.label}
          </caption>
          <thead>
            <tr>
              <th scope="col">${i18n.getMessage('State')}</th>
              <th scope="col">${i18n.getMessage('Open records')}</th>
            </tr>
          </thead>
          <tbody>
            ${this.#rows.map(
              row => html`
                <tr>
                  <th scope="row">${row.label}</th>
                  <td class="num">${row.value}</td>
                </tr>
              `
            )}
          </tbody>
        </table>
      </details>
    `;
  }

  render() {
    return html`
      <div class="chart">
        ${this.#rows.length > 0
          ? html`<svg
              role="img"
              aria-label=${this.#summary()}
              focusable="false"
            ></svg>`
          : nothing}
      </div>
      ${this.#renderTable()}
    `;
  }
}
