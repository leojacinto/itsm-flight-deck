import {aiuxFetch} from '@servicenow/aiux/aiux-components-core';

/** Length of the trend series, in days. */
export const TREND_DAYS = 14;

/**
 * "Assigned to me" is never a hardcoded sys_id — the platform evaluates
 * `javascript:gs.getUserID()` inside the calling session, so the filter always
 * resolves to whoever is looking at the page. The identical string is handed
 * to /list/<table>?sysparm_query=... so each drill-down matches its chart.
 */
const MINE = 'assigned_to=javascript:gs.getUserID()';
const SINCE = `javascript:gs.daysAgoStart(${TREND_DAYS - 1})`;

export const MY_OPEN = `${MINE}^active=true`;
const MY_CLOSED_IN_WINDOW = `${MINE}^active=false^closed_at>=${SINCE}`;
const MY_OPENED_IN_WINDOW = `${MINE}^opened_at>=${SINCE}`;

const MS_PER_DAY = 86400000;

/** Anchors carry basePath; navigate() would take the app-relative form. */
function listHref(basePath, table, query) {
  const qs = new URLSearchParams({sysparm_query: query}).toString();
  return `${basePath || ''}/list/${table}?${qs}`;
}

/**
 * Client-side only. `sysparm_display_value=all` returns each field as
 * {value, display_value} so raw codes drive the grouping while labels stay
 * translated by the platform.
 */
async function fetchRows(table, query, fields) {
  const qs = new URLSearchParams({
    sysparm_query: query,
    sysparm_fields: fields,
    sysparm_display_value: 'all',
    sysparm_exclude_reference_link: 'true',
    sysparm_limit: '1000'
  }).toString();

  const resp = await aiuxFetch(`/api/now/table/${table}?${qs}`, {
    headers: {Accept: 'application/json'}
  });
  if (!resp.ok) throw new Error(`${resp.status} ${resp.statusText}`);
  const json = await resp.json();
  return Array.isArray(json?.result) ? json.result : [];
}

function raw(cell) {
  if (cell == null) return '';
  return typeof cell === 'object' ? (cell.value ?? '') : cell;
}

function display(cell) {
  if (cell == null) return '';
  if (typeof cell === 'object') return cell.display_value || cell.value || '';
  return cell;
}

/** TREND_DAYS day keys (YYYY-MM-DD), oldest first, ending today. */
function dayKeys() {
  const midnight = new Date();
  midnight.setHours(0, 0, 0, 0);
  const keys = [];
  for (let offset = TREND_DAYS - 1; offset >= 0; offset -= 1) {
    const day = new Date(midnight.getTime() - offset * MS_PER_DAY);
    const month = String(day.getMonth() + 1).padStart(2, '0');
    const date = String(day.getDate()).padStart(2, '0');
    keys.push(`${day.getFullYear()}-${month}-${date}`);
  }
  return keys;
}

function tally(rows, field, buckets) {
  for (const row of rows) {
    const key = String(raw(row?.[field])).slice(0, 10);
    if (Object.hasOwn(buckets, key)) buckets[key] += 1;
  }
}

/**
 * Loads everything the flight deck renders. Each request is independent, so
 * one failure degrades a single panel instead of emptying the dashboard.
 */
export async function loadFlightDeck(basePath) {
  const [openRes, openedRes, closedRes, changeRes, problemRes] =
    await Promise.allSettled([
      fetchRows('incident', MY_OPEN, 'sys_id,priority,state'),
      fetchRows('incident', MY_OPENED_IN_WINDOW, 'sys_id,opened_at'),
      fetchRows('incident', MY_CLOSED_IN_WINDOW, 'sys_id,closed_at'),
      fetchRows('change_request', MY_OPEN, 'sys_id'),
      fetchRows('problem', MY_OPEN, 'sys_id')
    ]);

  const rowsOf = result => (result.status === 'fulfilled' ? result.value : []);

  const openRows = rowsOf(openRes);
  const openedRows = rowsOf(openedRes);
  const closedRows = rowsOf(closedRes);
  const changeCount = rowsOf(changeRes).length;
  const problemCount = rowsOf(problemRes).length;

  // Priority bands
  const counts = {p1: 0, p2: 0, p3plus: 0};
  for (const row of openRows) {
    const priority = String(raw(row.priority));
    if (priority === '1') counts.p1 += 1;
    else if (priority === '2') counts.p2 += 1;
    else counts.p3plus += 1;
  }
  const bandTotal = openRows.length;

  const bands = [
    {
      key: 'p1',
      count: counts.p1,
      href: listHref(basePath, 'incident', `${MY_OPEN}^priority=1`)
    },
    {
      key: 'p2',
      count: counts.p2,
      href: listHref(basePath, 'incident', `${MY_OPEN}^priority=2`)
    },
    {
      key: 'p3plus',
      count: counts.p3plus,
      href: listHref(basePath, 'incident', `${MY_OPEN}^priority>=3`)
    }
  ];

  // State breakdown
  const stateMap = new Map();
  for (const row of openRows) {
    const key = String(raw(row.state)) || 'unknown';
    const entry = stateMap.get(key) || {
      key,
      label: display(row.state) || key,
      value: 0,
      href: listHref(basePath, 'incident', `${MY_OPEN}^state=${key}`)
    };
    entry.value += 1;
    stateMap.set(key, entry);
  }
  const states = [...stateMap.values()].sort((a, b) => b.value - a.value);

  // 14-day trend
  const keys = dayKeys();
  const openedBuckets = {};
  const closedBuckets = {};
  for (const key of keys) {
    openedBuckets[key] = 0;
    closedBuckets[key] = 0;
  }
  tally(openedRows, 'opened_at', openedBuckets);
  tally(closedRows, 'closed_at', closedBuckets);

  const trend = keys.map(key => ({
    date: key,
    assigned: openedBuckets[key],
    closed: closedBuckets[key]
  }));

  const tiles = [
    {
      key: 'incidents',
      count: bandTotal,
      href: listHref(basePath, 'incident', MY_OPEN)
    },
    {
      key: 'changes',
      count: changeCount,
      href: listHref(basePath, 'change_request', MY_OPEN)
    },
    {
      key: 'problems',
      count: problemCount,
      href: listHref(basePath, 'problem', MY_OPEN)
    },
    {
      key: 'closed',
      count: closedRows.length,
      href: listHref(basePath, 'incident', MY_CLOSED_IN_WINDOW)
    }
  ];

  return {
    bands,
    bandTotal,
    states,
    tiles,
    trend,
    trendHrefs: {
      assigned: listHref(basePath, 'incident', MY_OPENED_IN_WINDOW),
      closed: listHref(basePath, 'incident', MY_CLOSED_IN_WINDOW)
    },
    hasData:
      bandTotal > 0 ||
      changeCount > 0 ||
      problemCount > 0 ||
      openedRows.length > 0 ||
      closedRows.length > 0
  };
}
