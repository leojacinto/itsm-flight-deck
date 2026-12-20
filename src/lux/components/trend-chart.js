import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import * as d3 from 'd3';

/**
 * 14-day assigned-vs-closed trend: filled area + line for "assigned to me",
 * dashed line for "closed by me".
 *
 * The reveal is an animated path draw — the solid series uses a
 * `stroke-dasharray`/`stroke-dashoffset` reveal, and the whole plot is wiped
 * in behind an animated `clipPath` rect so the dashed series (whose own dash
 * pattern rules out a dash-offset reveal) and the point markers come in with
 * it. The fixed 14-point series is rebuilt per draw; the enter/update/exit
 * join semantics live in the bar chart, where the key set actually changes.
 *
 * SSR contract: `render()` emits an empty `<svg>` shell plus the legend and
 * the text equivalent. d3 is dynamically imported in `firstUpdated`, so the
 * isolate bundler stubs it and nothing touches `document` on the server.
 *
 * Series are distinguished by stroke pattern (solid vs dashed) and marker
 * shape (filled dot vs hollow square) as well as by the legend text, so no
 * information depends on colour. All ink is `currentColor`, so light and dark
 * themes both inherit a correct foreground from the page.
 */
@customElement('x-snc-itsm-flightd-trend-chart')
export default class TrendChart extends AIUXElement {
  static properties = {
    /** `[{date: 'YYYY-MM-DD', assigned: Number, closed: Number}]` */
    days: {type: Array},
    label: {type: String},
    assignedHref: {type: String},
    closedHref: {type: String}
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
      /* Reserve the drawn height before #draw() sets width/height, so the
         first paint cannot stretch the SVG to its intrinsic default. */
      height: 170px;
    }
    .grid {
      stroke: currentColor;
      opacity: 0.18;
      stroke-width: 1;
    }
    .axis-label {
      fill: currentColor;
      font-size: 0.625rem;
      opacity: 0.7;
    }
    .area {
      fill: currentColor;
      opacity: 0.12;
    }
    .line-assigned {
      fill: none;
      stroke: currentColor;
      stroke-width: 2;
    }
    .line-closed {
      fill: none;
      stroke: currentColor;
      stroke-width: 2;
      stroke-dasharray: 5 4;
      opacity: 0.7;
    }
    .dot-assigned {
      fill: currentColor;
    }
    .dot-closed {
      fill: none;
      stroke: currentColor;
      stroke-width: 1.5;
      opacity: 0.8;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-top: 0.25rem;
      font-size: 0.75rem;
    }
    .legend a {
      display: inline-flex;
      align-items: center;
      gap: 0.375rem;
      color: inherit;
      text-decoration: underline;
    }
    .swatch {
      flex: none;
    }
    details {
      margin-top: 0.5rem;
      font-size: 0.75rem;
    }
    summary {
      cursor: pointer;
      opacity: 0.8;
    }
    summary:focus-visible,
    a:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: 2px;
      border-radius: 2px;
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
  #clipId = '';

  constructor() {
    super();
    this.days = [];
    this.label = '';
    this.assignedHref = '';
    this.closedHref = '';
  }

  get #series() {
    return Array.isArray(this.days) ? this.days : [];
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
    if (changed.has('days')) this.#draw(true);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.#disposed = true;
    this.#resizeObserver?.disconnect();
    this.#resizeObserver = null;
    const svg = this.renderRoot?.querySelector('svg');
    if (svg) d3.select(svg).selectAll('*').interrupt();
  }

  get #totals() {
    return this.#series.reduce(
      (acc, day) => ({
        assigned: acc.assigned + (day.assigned || 0),
        closed: acc.closed + (day.closed || 0)
      }),
      {assigned: 0, closed: 0}
    );
  }

  #summary() {
    const {assigned, closed} = this.#totals;
    return i18n.getMessage(
      '{label}: {assigned} assigned and {closed} closed over {days} days',
      {
        label: this.label,
        assigned: String(assigned),
        closed: String(closed),
        days: String(this.#series.length)
      }
    );
  }

  #draw(animate) {
    if (this.#disposed) return;
    const svg = this.renderRoot?.querySelector('svg');
    const wrap = this.renderRoot?.querySelector('.chart');
    const days = this.#series;
    if (!svg || !wrap || days.length === 0) return;

    const width = Math.max(wrap.clientWidth || 0, 240);
    const height = 170;
    const margin = {top: 10, right: 8, bottom: 22, left: 30};
    const innerWidth = Math.max(width - margin.left - margin.right, 60);
    const innerHeight = height - margin.top - margin.bottom;

    svg.setAttribute('width', String(width));
    svg.setAttribute('height', String(height));

    const peak = days.reduce(
      (max, day) => Math.max(max, day.assigned || 0, day.closed || 0),
      1
    );
    const x = d3
      .scaleLinear()
      .domain([0, Math.max(days.length - 1, 1)])
      .range([0, innerWidth]);
    const y = d3
      .scaleLinear()
      .domain([0, peak])
      .nice()
      .range([innerHeight, 0]);

    const motion = animate && !this.#reducedMotion;
    const root = d3.select(svg);

    // Full rebuild: interrupt everything first so no transition outlives it.
    root.selectAll('*').interrupt();
    const defs = root.select('defs');
    const axes = root
      .select('g.axes')
      .attr('transform', `translate(${margin.left},${margin.top})`);
    const plot = root
      .select('g.plot')
      .attr('transform', `translate(${margin.left},${margin.top})`);
    defs.selectAll('*').remove();
    axes.selectAll('*').remove();
    plot.selectAll('*').remove();

    // Gridlines and tick labels sit outside the clip so they never get wiped.
    for (const tick of y.ticks(3)) {
      axes
        .append('line')
        .attr('class', 'grid')
        .attr('x1', 0)
        .attr('x2', innerWidth)
        .attr('y1', y(tick))
        .attr('y2', y(tick));
      axes
        .append('text')
        .attr('class', 'axis-label')
        .attr('x', -6)
        .attr('y', y(tick) + 3)
        .attr('text-anchor', 'end')
        .text(String(tick));
    }

    const tickIndexes =
      innerWidth > 360
        ? [0, Math.floor((days.length - 1) / 2), days.length - 1]
        : [0, days.length - 1];
    for (const index of [...new Set(tickIndexes)]) {
      const day = days[index];
      if (!day) continue;
      axes
        .append('text')
        .attr('class', 'axis-label')
        .attr('x', x(index))
        .attr('y', innerHeight + 14)
        .attr(
          'text-anchor',
          index === 0 ? 'start' : index === days.length - 1 ? 'end' : 'middle'
        )
        .text(String(day.date).slice(5));
    }

    this.#clipId =
      this.#clipId || `trend-clip-${Math.random().toString(36).slice(2, 8)}`;
    const clipRect = defs
      .append('clipPath')
      .attr('id', this.#clipId)
      .append('rect')
      .attr('x', -4)
      .attr('y', -margin.top)
      .attr('height', height)
      .attr('width', motion ? 0 : innerWidth + 8);
    plot.attr('clip-path', `url(#${this.#clipId})`);

    const area = d3
      .area()
      .x((_day, index) => x(index))
      .y0(innerHeight)
      .y1(day => y(day.assigned || 0))
      .curve(d3.curveMonotoneX);
    const assignedLine = d3
      .line()
      .x((_day, index) => x(index))
      .y(day => y(day.assigned || 0))
      .curve(d3.curveMonotoneX);
    const closedLine = d3
      .line()
      .x((_day, index) => x(index))
      .y(day => y(day.closed || 0))
      .curve(d3.curveMonotoneX);

    // Series groups are anchors: clicking either series drills into the list.
    const assignedGroup = plot
      .append('a')
      .attr('href', this.assignedHref || null)
      .attr('tabindex', '-1')
      .attr('aria-label', i18n.getMessage('Incidents assigned to me'));
    assignedGroup.append('path').attr('class', 'area').attr('d', area(days));
    const assignedPath = assignedGroup
      .append('path')
      .attr('class', 'line-assigned')
      .attr('d', assignedLine(days));
    assignedGroup
      .selectAll('circle')
      .data(days)
      .join('circle')
      .attr('class', 'dot-assigned')
      .attr('r', 2.5)
      .attr('cx', (_day, index) => x(index))
      .attr('cy', day => y(day.assigned || 0));

    const closedGroup = plot
      .append('a')
      .attr('href', this.closedHref || null)
      .attr('tabindex', '-1')
      .attr('aria-label', i18n.getMessage('Incidents closed by me'));
    closedGroup
      .append('path')
      .attr('class', 'line-closed')
      .attr('d', closedLine(days));
    closedGroup
      .selectAll('rect')
      .data(days)
      .join('rect')
      .attr('class', 'dot-closed')
      .attr('width', 5)
      .attr('height', 5)
      .attr('x', (_day, index) => x(index) - 2.5)
      .attr('y', day => y(day.closed || 0) - 2.5);

    if (!motion) return;

    const node = assignedPath.node();
    const length =
      node && typeof node.getTotalLength === 'function'
        ? node.getTotalLength()
        : 0;
    if (length > 0) {
      assignedPath
        .attr('stroke-dasharray', String(length))
        .attr('stroke-dashoffset', length)
        .transition()
        .duration(900)
        .ease(d3.easeCubicOut)
        .attr('stroke-dashoffset', 0)
        .on('end', () => {
          if (!this.#disposed) assignedPath.attr('stroke-dasharray', null);
        });
    }
    clipRect
      .transition()
      .duration(900)
      .ease(d3.easeCubicOut)
      .attr('width', innerWidth + 8);
  }

  #renderLegend() {
    return html`
      <p class="legend">
        <a href=${this.assignedHref || '#'}>
          <svg
            class="swatch"
            width="22"
            height="8"
            viewBox="0 0 22 8"
            aria-hidden="true"
            focusable="false"
          >
            <line
              x1="0"
              y1="4"
              x2="22"
              y2="4"
              stroke="currentColor"
              stroke-width="2"
            ></line>
            <circle cx="11" cy="4" r="2.5" fill="currentColor"></circle>
          </svg>
          ${i18n.getMessage('Assigned to me')}
        </a>
        <a href=${this.closedHref || '#'}>
          <svg
            class="swatch"
            width="22"
            height="8"
            viewBox="0 0 22 8"
            aria-hidden="true"
            focusable="false"
          >
            <line
              x1="0"
              y1="4"
              x2="22"
              y2="4"
              stroke="currentColor"
              stroke-width="2"
              stroke-dasharray="5 4"
            ></line>
            <rect
              x="8.5"
              y="1.5"
              width="5"
              height="5"
              fill="none"
              stroke="currentColor"
              stroke-width="1.5"
            ></rect>
          </svg>
          ${i18n.getMessage('Closed by me')}
        </a>
      </p>
    `;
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
              <th scope="col">${i18n.getMessage('Date')}</th>
              <th scope="col">${i18n.getMessage('Assigned to me')}</th>
              <th scope="col">${i18n.getMessage('Closed by me')}</th>
            </tr>
          </thead>
          <tbody>
            ${this.#series.map(
              day => html`
                <tr>
                  <th scope="row">${day.date}</th>
                  <td class="num">${day.assigned}</td>
                  <td class="num">${day.closed}</td>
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
        ${this.#series.length > 0
          ? html`<svg
              role="img"
              aria-label=${this.#summary()}
              focusable="false"
            >
              <defs></defs>
              <g class="axes"></g>
              <g class="plot"></g>
            </svg>`
          : nothing}
      </div>
      ${this.#renderLegend()} ${this.#renderTable()}
    `;
  }
}
