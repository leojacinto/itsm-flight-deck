import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../utils/document-title.js';
import {loadFlightDeck, TREND_DAYS} from '../../loaders/flight-deck-loader.js';
import '../../components/radial-gauge.js';
import '../../components/count-up.js';
import '../../components/state-bar-chart.js';
import '../../components/trend-chart.js';

/** Literal getMessage() per key — never a computed key, so strings extract. */
function tileLabel(key) {
  switch (key) {
    case 'incidents':
      return i18n.getMessage('Open incidents');
    case 'changes':
      return i18n.getMessage('Open changes');
    case 'problems':
      return i18n.getMessage('Open problems');
    case 'closed':
      return i18n.getMessage('Closed in 14 days');
    default:
      return i18n.getMessage('Open records');
  }
}

function bandCaption(key) {
  switch (key) {
    case 'p1':
      return i18n.getMessage('P1');
    case 'p2':
      return i18n.getMessage('P2');
    case 'p3plus':
      return i18n.getMessage('P3+');
    default:
      return '';
  }
}

function bandLabel(key) {
  switch (key) {
    case 'p1':
      return i18n.getMessage('Priority 1 incidents assigned to me');
    case 'p2':
      return i18n.getMessage('Priority 2 incidents assigned to me');
    case 'p3plus':
      return i18n.getMessage('Priority 3 and lower incidents assigned to me');
    default:
      return i18n.getMessage('Incidents assigned to me');
  }
}

@customElement('x-snc-itsm-flightd-home-page')
export default class HomePage extends AIUXElement {
  static properties = {
    _data: {type: Object, state: true},
    _loading: {type: Boolean, state: true},
    _error: {type: String, state: true}
  };

  static styles = css`
    :host {
      display: block;
      min-height: 100%;
      container-type: inline-size;
      min-width: 0;
    }
    a {
      color: inherit;
      text-decoration: none;
    }
    a:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: 2px;
      border-radius: 4px;
    }
    .panel {
      border: 1px solid currentColor;
      border-color: color-mix(in srgb, currentColor 18%, transparent);
      border-radius: 0.5rem;
      padding: 0.75rem;
      min-width: 0;
    }
    .tile {
      display: block;
      border: 1px solid currentColor;
      border-color: color-mix(in srgb, currentColor 18%, transparent);
      border-radius: 0.5rem;
      padding: 0.75rem;
      min-width: 0;
    }
    .tile-value {
      font-size: 1.5rem;
      font-weight: 600;
      line-height: 1.2;
    }
    .empty {
      min-height: 12rem;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .gauge-link {
      display: block;
      max-width: 9rem;
      margin-inline: auto;
    }
    .skeleton {
      height: 7rem;
      border-radius: 0.5rem;
      background: currentColor;
      opacity: 0.08;
    }
  `;

  constructor() {
    super();
    this._data = null;
    this._loading = true;
    this._error = '';
  }

  /** basePath only — no fetching here, so SSR never blocks on REST. */
  static async loader(ctx) {
    return {basePath: ctx?.basePath ?? ''};
  }

  async firstUpdated() {
    setDocumentTitle(i18n.getMessage('Flight deck'));
    if (isServer) return;
    try {
      this._data = await loadFlightDeck(this.loaderData?.basePath ?? '');
      this._error = '';
    } catch {
      this._error = i18n.getMessage('Could not load your ITSM work.');
    } finally {
      this._loading = false;
    }
  }

  _renderTiles(tiles) {
    return html`
      <ul
        class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3 list-none p-0 m-0"
      >
        ${tiles.map(
          tile => html`
            <li class="min-w-0">
              <a class="tile" href=${tile.href}>
                <span class="block text-xs text-text-secondary break-words">
                  ${tileLabel(tile.key)}
                </span>
                <span class="tile-value text-text-primary">
                  <x-snc-itsm-flightd-count-up
                    .value=${tile.count}
                  ></x-snc-itsm-flightd-count-up>
                </span>
              </a>
            </li>
          `
        )}
      </ul>
    `;
  }

  _renderGauges(bands, bandTotal) {
    return html`
      <section class="panel" aria-labelledby="bands-heading">
        <h2
          id="bands-heading"
          class="text-sm font-semibold text-text-primary m-0 break-words"
        >
          ${i18n.getMessage('My open incidents by priority')}
        </h2>
        <p class="text-xs text-text-secondary mt-1 mb-2 break-words">
          ${i18n.getMessage('Each arc is that band’s share of my open queue.')}
        </p>
        <ul
          class="grid grid-cols-1 sm:grid-cols-3 gap-3 list-none p-0 m-0 text-text-primary"
        >
          ${bands.map(
            band => html`
              <li class="min-w-0 text-center">
                <x-snc-itsm-flightd-radial-gauge
                  class="gauge-link"
                  .value=${band.count}
                  .max=${bandTotal}
                  label=${bandLabel(band.key)}
                  caption=${bandCaption(band.key)}
                  href=${band.href}
                ></x-snc-itsm-flightd-radial-gauge>
              </li>
            `
          )}
        </ul>
      </section>
    `;
  }

  _renderSkeleton() {
    return html`
      <div class="flex flex-col gap-3 text-text-primary" aria-hidden="true">
        <div class="skeleton"></div>
        <div class="skeleton"></div>
      </div>
    `;
  }

  _renderEmpty() {
    return html`
      <section class="panel empty">
        <div class="text-center">
          <p class="text-sm font-medium text-text-primary m-0 break-words">
            ${i18n.getMessage('Nothing assigned to you right now')}
          </p>
          <p class="text-xs text-text-secondary mt-1 mb-0 break-words">
            ${i18n.getMessage(
              'When incidents, changes or problems are assigned to you, they appear here.'
            )}
          </p>
        </div>
      </section>
    `;
  }

  _renderBody() {
    if (this._loading) return this._renderSkeleton();
    if (this._error) {
      return html`<section class="panel">
        <p class="text-sm text-text-primary m-0 break-words">${this._error}</p>
      </section>`;
    }

    const data = this._data;
    if (!data?.hasData) return this._renderEmpty();

    return html`
      ${this._renderTiles(data.tiles || [])}
      ${this._renderGauges(data.bands || [], data.bandTotal || 0)}
      <section class="panel" aria-labelledby="states-heading">
        <h2
          id="states-heading"
          class="text-sm font-semibold text-text-primary m-0 mb-2 break-words"
        >
          ${i18n.getMessage('My open incidents by state')}
        </h2>
        <x-snc-itsm-flightd-state-bar-chart
          class="block text-text-primary"
          .items=${data.states || []}
          label=${i18n.getMessage('My open incidents by state')}
        ></x-snc-itsm-flightd-state-bar-chart>
      </section>
      <section class="panel" aria-labelledby="trend-heading">
        <h2
          id="trend-heading"
          class="text-sm font-semibold text-text-primary m-0 mb-2 break-words"
        >
          ${i18n.getMessage('Assigned vs closed, last 14 days')}
        </h2>
        <x-snc-itsm-flightd-trend-chart
          class="block text-text-primary"
          .days=${data.trend || []}
          label=${i18n.getMessage('Assigned vs closed, last 14 days')}
          assignedHref=${data.trendHrefs?.assigned || ''}
          closedHref=${data.trendHrefs?.closed || ''}
        ></x-snc-itsm-flightd-trend-chart>
        <p class="text-xs text-text-tertiary mt-2 mb-0 break-words">
          ${TREND_DAYS} ${i18n.getMessage('day daily counts.')}
        </p>
      </section>
    `;
  }

  render() {
    return html`
      <section class="p-4 flex flex-col gap-4 min-w-0">
        <header class="min-w-0">
          <h1
            class="text-lg font-semibold text-text-primary break-words max-w-full m-0"
          >
            ${i18n.getMessage('Flight deck')}
          </h1>
          <p class="text-xs text-text-secondary mt-1 mb-0 break-words">
            ${i18n.getMessage('My open ITSM work, resolved for my user.')}
          </p>
        </header>
        <div
          class="flex flex-col gap-4 min-w-0"
          role="status"
          aria-live="polite"
        >
          ${this._renderBody()}
        </div>
      </section>
    `;
  }
}
