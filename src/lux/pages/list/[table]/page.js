import '@servicenow/aiux/aiux-components-list';

import {html, css} from 'lit';
import {customElement} from 'lit/decorators.js';
import {navigate} from '@servicenow/aiux/aiux-client';
import {ListDataManager} from '@servicenow/aiux/aiux-components-list';
import {AIUXElement, getLogger} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../../utils/document-title.js';

const log = getLogger('itsm-flight-deck/list-page');

/** Routes are parameterised on `[table]`; only these three are served. */
const SUPPORTED_TABLES = ['incident', 'change_request', 'problem'];

/**
 * Literal `i18n.getMessage()` calls per table — never a computed key, so the
 * strings stay extractable.
 */
function listTitle(table) {
  switch (table) {
    case 'incident':
      return i18n.getMessage('Incidents');
    case 'change_request':
      return i18n.getMessage('Changes');
    case 'problem':
      return i18n.getMessage('Problems');
    default:
      return i18n.getMessage('Records');
  }
}

@customElement('x-snc-itsm-flightd-list-page')
export default class ListPage extends AIUXElement {
  /**
   * REQUIRED: `display: contents` so <aiux-list-connected>'s internal flex
   * layout inherits the nav layout's height chain. `display: block` collapses
   * the list and detaches the row affordances.
   */
  static styles = css`
    :host {
      display: contents;
    }

    .unsupported {
      display: block;
      padding: 0.75rem;
      overflow-wrap: break-word;
      word-break: break-word;
      max-width: 100%;
    }
  `;

  _prevLoaderData = null;

  static async loader(ctx) {
    const table = ctx?.params?.table ?? '';
    const supported = SUPPORTED_TABLES.includes(table);
    if (!supported) {
      log.warn({table}, 'Unsupported list table requested');
      return {table, supported: false, query: '', data: null};
    }

    const query = ctx?.query?.sysparm_query || '';
    // Static SSR prefetch; returns null (already logged) on failure, and
    // <aiux-list-connected> then loads client-side.
    const data = await ListDataManager.fetch({table, query});
    return {table, supported: true, query, data};
  }

  firstUpdated() {
    this._syncDocumentTitle();
  }

  updated() {
    this._syncDocumentTitle();
  }

  /** Re-titles on client-side navigation between /list/<table> routes. */
  _syncDocumentTitle() {
    if (this.loaderData === this._prevLoaderData) return;
    this._prevLoaderData = this.loaderData;
    setDocumentTitle(listTitle(this.loaderData?.table));
  }

  /**
   * `aiux-list-connected:reference-link-clicked` is the stable public row/link
   * click event. Reference cells carry the referenced record; the row's own
   * number cell carries the list record.
   */
  _handleReferenceLinkClicked = e => {
    const {referenceTable, referenceSysId, listTable, listSysId} =
      e.detail ?? {};
    const table = referenceTable || listTable;
    const sysId = referenceSysId || listSysId;
    if (!table || !sysId) return;
    // App-relative path — the router prepends basePath.
    navigate(`/record/${table}/${sysId}`);
  };

  _handleUiActionClicked = e => {
    const {uiAction, table} = e.detail ?? {};
    if (uiAction?.name === 'new_record' && table) {
      navigate(`/record/${table}/-1`);
    }
  };

  render() {
    const {table, supported, query, data} = this.loaderData || {};

    if (!supported) {
      return html`
        <div class="unsupported" role="alert">
          <span class="aiux-alert aiux-alert-error aiux-alert-soft">
            ${i18n.getMessage('This list is not available.')}
          </span>
        </div>
      `;
    }

    return html`
      <aiux-list-connected
        table=${table}
        .query=${query || ''}
        .data=${data}
        .listOptions=${{heading: listTitle(table)}}
        @aiux-list-connected:reference-link-clicked=${this
          ._handleReferenceLinkClicked}
        @aiux-list-connected:ui-action-clicked=${this._handleUiActionClicked}
      ></aiux-list-connected>
    `;
  }
}
