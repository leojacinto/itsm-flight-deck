import '@servicenow/aiux/aiux-components-record';

import {html, css} from 'lit';
import {customElement} from 'lit/decorators.js';
import {navigate} from '@servicenow/aiux/aiux-client';
import {RecordDataManager} from '@servicenow/aiux/aiux-components-record';
import {AIUXElement, getLogger} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../../../utils/document-title.js';

const log = getLogger('itsm-flight-deck/record-page');

/** One parameterised route serves all three tables. */
const SUPPORTED_TABLES = ['incident', 'change_request', 'problem'];

function recordTitle(table) {
  switch (table) {
    case 'incident':
      return i18n.getMessage('Incident');
    case 'change_request':
      return i18n.getMessage('Change');
    case 'problem':
      return i18n.getMessage('Problem');
    default:
      return i18n.getMessage('Record');
  }
}

function backLabel(table) {
  switch (table) {
    case 'incident':
      return i18n.getMessage('Back to incidents');
    case 'change_request':
      return i18n.getMessage('Back to changes');
    case 'problem':
      return i18n.getMessage('Back to problems');
    default:
      return i18n.getMessage('Back');
  }
}

@customElement('x-snc-itsm-flightd-record-page')
export default class RecordPage extends AIUXElement {
  static styles = css`
    :host {
      display: block;
      height: 100%;
      overflow-y: auto;
      container-type: inline-size;
    }

    /* Visible focus for the only control this page owns itself. */
    .back-link:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: 2px;
      border-radius: 0.25rem;
    }

    @media (forced-colors: active) {
      .back-link {
        forced-color-adjust: auto;
      }

      .back-link:focus-visible {
        outline: 2px solid CanvasText;
      }
    }
  `;

  _prevLoaderData = null;

  static async loader(ctx) {
    const table = ctx?.params?.table ?? '';
    const id = ctx?.params?.id ?? '';
    const basePath = ctx?.basePath ?? '';

    if (!SUPPORTED_TABLES.includes(table)) {
      log.warn({table}, 'Unsupported record table requested');
      return {table, id, basePath, supported: false, rawData: null};
    }

    let rawData = null;
    // sysId "-1" is the new-record form — nothing to prefetch.
    if (id && id !== '-1') {
      try {
        rawData = await RecordDataManager.fetchRecord({table, sysId: id});
      } catch (err) {
        log.error(
          {error: err instanceof Error ? err.message : String(err), table},
          'Failed to fetch record'
        );
      }
    }

    return {table, id, basePath, supported: true, rawData};
  }

  firstUpdated() {
    this._syncDocumentTitle();
  }

  updated() {
    this._syncDocumentTitle();
  }

  _syncDocumentTitle() {
    if (this.loaderData === this._prevLoaderData) return;
    this._prevLoaderData = this.loaderData;
    setDocumentTitle(recordTitle(this.loaderData?.table));
  }

  /**
   * `onOpenRecord` is a property callback, not a DOM event: bind with
   * `.onOpenRecord=${fn}`. It receives (table, sysId) as separate arguments.
   */
  _handleOpenRecord = (table, sysId) => {
    if (!table || !sysId) return;
    // App-relative path — the router prepends basePath.
    navigate(`/record/${table}/${sysId}`);
  };

  /** Lists opened from the record (e.g. a related-list redirect). */
  _handleOpenList = table => {
    if (!table) return;
    navigate(`/list/${table}`);
  };

  render() {
    const {table, id, basePath, supported, rawData} = this.loaderData || {};

    if (!supported) {
      return html`
        <div class="p-3 sm:p-4" role="alert">
          <span class="aiux-alert aiux-alert-error aiux-alert-soft">
            ${i18n.getMessage('This record is not available.')}
          </span>
        </div>
      `;
    }

    return html`
      <article class="flex flex-col gap-4 p-3 sm:p-4 min-w-0">
        <header class="flex flex-col gap-1 min-w-0">
          <a
            class="back-link aiux-link aiux-link-primary text-sm w-fit break-words max-w-full"
            href="${basePath}/list/${table}"
          >
            ${backLabel(table)}
          </a>
          <h1
            class="text-lg font-semibold text-text-primary break-words max-w-full"
          >
            ${recordTitle(table)}
          </h1>
        </header>

        <aiux-record-provider
          table=${table}
          sysId=${id}
          .data=${rawData}
          show-error-details="true"
          .onOpenRecord=${this._handleOpenRecord}
          .onOpenList=${this._handleOpenList}
        >
          <div class="flex flex-col gap-4 min-w-0">
            <section class="min-w-0" aria-labelledby="flightd-form-heading">
              <h2 id="flightd-form-heading" class="sr-only">
                ${i18n.getMessage('Record details')}
              </h2>
              <aiux-record-form></aiux-record-form>
            </section>

            <section
              class="min-w-0"
              aria-labelledby="flightd-attachments-heading"
            >
              <h2 id="flightd-attachments-heading" class="sr-only">
                ${i18n.getMessage('Attachments')}
              </h2>
              <aiux-record-attachments></aiux-record-attachments>
            </section>

            <section class="min-w-0" aria-labelledby="flightd-activity-heading">
              <h2 id="flightd-activity-heading" class="sr-only">
                ${i18n.getMessage('Activity')}
              </h2>
              <aiux-record-activity-stream></aiux-record-activity-stream>
            </section>

            <aiux-record-related-lists
              class="min-w-0"
            ></aiux-record-related-lists>
          </div>
        </aiux-record-provider>
      </article>
    `;
  }
}
