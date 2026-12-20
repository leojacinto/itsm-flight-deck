/**
 * ITSM Flight Deck — demo data seeder.
 *
 * HOW TO RUN
 *   Paste into a background script (or Build Agent `run_script`) and run it in
 *   the **global** scope. Not `x_snc_itsm_flightd`: `incident` is a Global
 *   table, and `setWorkflow(false)` is refused cross-scope with
 *   "setWorkflow can only be called from within the same Scope as the Table
 *   on which it is called."
 *
 * WHY TWO PASSES
 *   Pass 1 inserts with business rules ON so `number` is allocated and
 *   `priority` is derived from impact/urgency the way the platform intends.
 *   Pass 2 re-opens each row with `setWorkflow(false)` + `autoSysFields(false)`
 *   to force the fields the rules fight us on:
 *     - assignment / ML-prediction rules blank or reassign `assigned_to`
 *     - `state` is normalised, collapsing every row into one bucket
 *     - `opened_at` / `closed_at` cannot otherwise be backdated
 *
 * IDEMPOTENT
 *   Every row is tagged `correlation_id = itsm_flight_deck_demo` and the script
 *   deletes existing tagged rows before inserting, so re-running does not
 *   accumulate duplicates. See scripts/teardown-flight-deck-demo.js to remove.
 */
var TAG = 'itsm_flight_deck_demo';
var TREND_DAYS = 14;
var MS_PER_DAY = 86400000;
var ASSIGNEE = gs.getUserID(); // resolves to whoever runs this

function daysAgo(n) {
  var gdt = new GlideDateTime();
  gdt.setNumericValue(gdt.getNumericValue() - n * MS_PER_DAY);
  return gdt;
}

// impact/urgency are set, NOT priority — priority is derived by the platform.
// 1/1 -> P1, 1/2 -> P2, 2/2 -> P3, 2/3 -> P4
var OPEN_ROWS = [
  {impact: '1', urgency: '1', state: '1', day: 0,  desc: 'Core payment gateway unreachable'},
  {impact: '1', urgency: '1', state: '2', day: 2,  desc: 'Primary DB cluster failover loop'},
  {impact: '1', urgency: '2', state: '2', day: 1,  desc: 'SSO intermittently rejecting logins'},
  {impact: '1', urgency: '2', state: '3', day: 3,  desc: 'Email relay backlog growing'},
  {impact: '1', urgency: '2', state: '1', day: 5,  desc: 'VPN concentrator dropping sessions'},
  {impact: '2', urgency: '2', state: '2', day: 4,  desc: 'Shared drive slow in Berlin office'},
  {impact: '2', urgency: '2', state: '1', day: 6,  desc: 'Printer queue stuck on 3rd floor'},
  {impact: '2', urgency: '2', state: '2', day: 7,  desc: 'Expense tool rejecting attachments'},
  {impact: '2', urgency: '3', state: '3', day: 9,  desc: 'Laptop battery replacement request'},
  {impact: '2', urgency: '3', state: '1', day: 11, desc: 'Monitor flickering in meeting room 2'},
  {impact: '2', urgency: '3', state: '2', day: 12, desc: 'Keyboard layout wrong after reimage'}
];

var CLOSED_ROWS = [
  {impact: '2', urgency: '2', day: 1,  desc: 'Password reset for contractor account'},
  {impact: '2', urgency: '2', day: 2,  desc: 'Mailbox quota raised for finance team'},
  {impact: '1', urgency: '2', day: 3,  desc: 'Restored access to reporting dashboard'},
  {impact: '2', urgency: '3', day: 5,  desc: 'Replaced faulty dock on desk 14'},
  {impact: '2', urgency: '2', day: 6,  desc: 'Cleared stuck print job'},
  {impact: '1', urgency: '1', day: 8,  desc: 'Mitigated DNS resolution outage'},
  {impact: '2', urgency: '3', day: 10, desc: 'Reissued MFA token'},
  {impact: '2', urgency: '2', day: 12, desc: 'Fixed calendar sync for sales team'}
];

var log = [];

// ---------------------------------------------------------------- clean slate
var purge = new GlideRecord('incident');
purge.addQuery('correlation_id', TAG);
purge.query();
var removed = 0;
while (purge.next()) {
  purge.setWorkflow(false);
  purge.deleteRecord();
  removed++;
}
log.push('removed ' + removed + ' existing demo rows');

// ------------------------------------------------------- pass 1: insert rows
function insertRow(row, isClosed) {
  var gr = new GlideRecord('incident');
  gr.initialize();
  gr.setValue('short_description', row.desc);
  gr.setValue('description', row.desc + ' (ITSM Flight Deck demo record)');
  gr.setValue('assigned_to', ASSIGNEE);
  gr.setValue('impact', row.impact);
  gr.setValue('urgency', row.urgency);
  gr.setValue('category', 'inquiry');
  gr.setValue('contact_type', 'self-service');
  gr.setValue('correlation_id', TAG);
  if (isClosed) {
    gr.setValue('state', '7');
    gr.setValue('close_code', 'Solved (Permanently)');
    gr.setValue('close_notes', 'Demo record closed to populate the trend chart.');
  } else {
    gr.setValue('state', row.state);
  }
  return gr.insert();
}

var created = [];
OPEN_ROWS.forEach(function (row) {
  var id = insertRow(row, false);
  if (id) created.push({sysId: id, row: row, closed: false});
});
CLOSED_ROWS.forEach(function (row) {
  var id = insertRow(row, true);
  if (id) created.push({sysId: id, row: row, closed: true});
});
log.push('inserted ' + created.length + ' rows');

// --------------------------------- pass 2: force what the business rules ate
var repaired = 0;
created.forEach(function (entry) {
  var gr = new GlideRecord('incident');
  if (!gr.get(entry.sysId)) return;
  gr.setWorkflow(false);
  gr.autoSysFields(false);
  gr.setValue('assigned_to', ASSIGNEE);
  if (entry.closed) {
    gr.setValue('state', '7');
    gr.setValue('incident_state', '7');
    gr.setValue('active', false);
    gr.setValue('opened_at', daysAgo(entry.row.day + 1));
    gr.setValue('closed_at', daysAgo(entry.row.day));
    gr.setValue('resolved_at', daysAgo(entry.row.day));
  } else {
    gr.setValue('state', entry.row.state);
    gr.setValue('incident_state', entry.row.state);
    if (entry.row.state === '3') gr.setValue('hold_reason', '1');
    gr.setValue('active', true);
    gr.setValue('opened_at', daysAgo(entry.row.day));
  }
  gr.update();
  repaired++;
});
log.push('repaired ' + repaired + ' rows');

// ------------------- verify through the dashboard's own encoded queries only
function countQuery(table, encodedQuery) {
  var ga = new GlideAggregate(table);
  ga.addEncodedQuery(encodedQuery);
  ga.addAggregate('COUNT');
  ga.query();
  return ga.next() ? parseInt(ga.getAggregate('COUNT'), 10) : 0;
}

var MINE = 'assigned_to=javascript:gs.getUserID()';
var MY_OPEN = MINE + '^active=true';
var SINCE = 'javascript:gs.daysAgoStart(' + (TREND_DAYS - 1) + ')';

var verify = {
  openIncidents: countQuery('incident', MY_OPEN),
  p1: countQuery('incident', MY_OPEN + '^priority=1'),
  p2: countQuery('incident', MY_OPEN + '^priority=2'),
  p3plus: countQuery('incident', MY_OPEN + '^priority>=3'),
  closedInWindow: countQuery('incident', MINE + '^active=false^closed_at>=' + SINCE),
  openedInWindow: countQuery('incident', MINE + '^opened_at>=' + SINCE)
};

var states = [];
var sa = new GlideAggregate('incident');
sa.addEncodedQuery(MY_OPEN);
sa.groupBy('state');
sa.addAggregate('COUNT');
sa.query();
while (sa.next()) {
  states.push(sa.getDisplayValue('state') + '=' + sa.getAggregate('COUNT'));
}
verify.byState = states.join(', ');

// run_script surfaces the log stream, not the trailing expression.
gs.info('FLIGHT_DECK_SEED ' + log.join(' | '));
gs.info('FLIGHT_DECK_VERIFY ' + JSON.stringify(verify));
'see system log: FLIGHT_DECK_SEED / FLIGHT_DECK_VERIFY';
